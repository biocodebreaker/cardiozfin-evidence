"""Build ontology-filtered, citation-complete ZFIN evidence records."""

from __future__ import annotations

import csv
import hashlib
import re
from collections import defaultdict, deque
from pathlib import Path
from typing import Iterable


PHENOTYPE_COLUMNS = (
    "record_id", "gene_symbol", "gene_id", "anatomy_subterm_id",
    "anatomy_subterm_name", "post_composed_relationship_id",
    "post_composed_relationship_name", "anatomy_superterm_id",
    "anatomy_superterm_name", "phenotype_keyword_id", "phenotype_keyword_name",
    "phenotype_tag", "anatomy_2_subterm_id", "anatomy_2_subterm_name",
    "post_composed_relationship_2_id", "post_composed_relationship_2_name",
    "anatomy_2_superterm_id", "anatomy_2_superterm_name", "fish_id",
    "fish_display_name", "start_stage_id", "end_stage_id", "fish_environment_id",
    "publication_id", "figure_id",
)

TOKEN_PATTERN = re.compile(r"[a-z0-9]+")


def tokenize(text: str) -> list[str]:
    return TOKEN_PATTERN.findall(text.lower())


def read_tsv(path: Path, width: int) -> Iterable[tuple[int, list[str]]]:
    with path.open(encoding="utf-8", errors="replace", newline="") as handle:
        for row_number, row in enumerate(csv.reader(handle, delimiter="\t"), start=1):
            if not row or not any(row):
                continue
            if len(row) < width:
                row.extend([""] * (width - len(row)))
            yield row_number, row


def load_anatomy_terms(path: Path) -> dict[str, str]:
    return {row[0]: row[1] for _, row in read_tsv(path, 4)}


def load_anatomy_edges(path: Path) -> list[tuple[str, str, str]]:
    return [(row[0], row[1], row[2]) for _, row in read_tsv(path, 3)]


def ontology_closure(
    roots: Iterable[str],
    edges: Iterable[tuple[str, str, str]],
    traversal_relations: Iterable[str],
) -> set[str]:
    children: dict[str, set[str]] = defaultdict(set)
    for parent, child, relation in edges:
        if relation in set(traversal_relations):
            children[parent].add(child)
    included = set(roots)
    queue = deque(roots)
    while queue:
        for child in sorted(children.get(queue.popleft(), ())):
            if child not in included:
                included.add(child)
                queue.append(child)
    return included


def load_first_column(path: Path | None) -> set[str]:
    return {row[0] for _, row in read_tsv(path, 1)} if path else set()


def load_fish_figure_pairs(path: Path | None) -> set[tuple[str, str]]:
    return {(row[0], row[1]) for _, row in read_tsv(path, 2)} if path else set()


def zfin_url(identifier: str) -> str:
    return f"https://zfin.org/{identifier}" if identifier else ""


def evidence_text(record: dict[str, str]) -> str:
    return " ".join(value for value in (
        record["gene_symbol"], record["anatomy_subterm_name"],
        record["anatomy_superterm_name"], record["phenotype_keyword_name"],
        record["phenotype_tag"],
    ) if value)


def build_evidence_records(
    phenotype_path: Path,
    anatomy_terms_path: Path,
    anatomy_relationships_path: Path,
    roots: Iterable[str],
    traversal_relations: Iterable[str],
    crispr_path: Path | None = None,
    fish_figure_path: Path | None = None,
    disease_model_path: Path | None = None,
) -> tuple[list[dict[str, str]], set[str]]:
    anatomy_terms = load_anatomy_terms(anatomy_terms_path)
    included_terms = ontology_closure(
        roots, load_anatomy_edges(anatomy_relationships_path), traversal_relations
    )
    crispr_genes = load_first_column(crispr_path)
    fish_figure_pairs = load_fish_figure_pairs(fish_figure_path)
    disease_fish = load_first_column(disease_model_path)
    records: list[dict[str, str]] = []
    for row_number, row in read_tsv(phenotype_path, len(PHENOTYPE_COLUMNS)):
        raw = dict(zip(PHENOTYPE_COLUMNS, row[:len(PHENOTYPE_COLUMNS)]))
        if raw["anatomy_subterm_id"] not in included_terms:
            continue
        record = {
            "source_row": str(row_number), **raw,
            "anatomy_term_name": anatomy_terms.get(raw["anatomy_subterm_id"], raw["anatomy_subterm_name"]),
            "anatomy_closure_root": ",".join(roots),
            "source_url": zfin_url(raw["record_id"]), "gene_url": zfin_url(raw["gene_id"]),
            "fish_url": zfin_url(raw["fish_id"]), "publication_url": zfin_url(raw["publication_id"]),
            "figure_url": zfin_url(raw["figure_id"]),
            "has_crispr_context": "1" if raw["gene_id"] in crispr_genes else "0",
            "has_fish_figure_relation": "1" if (raw["fish_id"], raw["figure_id"]) in fish_figure_pairs else "0",
            "has_disease_model_context": "1" if raw["fish_id"] in disease_fish else "0",
        }
        record["source_context_count"] = str(sum(record[key] == "1" for key in (
            "has_crispr_context", "has_fish_figure_relation", "has_disease_model_context"
        )))
        record["evidence_text"] = evidence_text(record)
        record["record_sha256"] = hashlib.sha256(
            "\t".join(row[:len(PHENOTYPE_COLUMNS)]).encode("utf-8")
        ).hexdigest()
        records.append(record)
    return records, included_terms
