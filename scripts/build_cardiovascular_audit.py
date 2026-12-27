#!/usr/bin/env python3
"""Build a full cardiovascular gene-phenotype audit from a ZFIN snapshot."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import subprocess
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from cardiozfin.evidence import PHENOTYPE_COLUMNS, load_anatomy_edges, load_anatomy_terms, ontology_closure, read_tsv
from cardiozfin.phenotype_benchmark import (
    composite_label,
    evaluate_popularity,
    perturbed_negative_control,
    publication_overlap,
    rarity_deciles,
    rarity_profile,
    stratified_gene_split,
)


EDGE_COLUMNS = [
    "source_row", "record_id", "gene_id", "gene_symbol", "fish_id", "publication_id", "figure_id",
    "anatomy_id", "anatomy_name", "quality_id", "quality_name", "phenotype_label",
    "source_sha256",
]


def git_commit() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_edges(
    phenotype_path: Path,
    anatomy_items_path: Path,
    anatomy_relationships_path: Path,
    ontology_path: Path,
) -> tuple[list[dict[str, str]], set[str], int]:
    ontology = json.loads(ontology_path.read_text(encoding="utf-8"))
    roots = [root["id"] for root in ontology["roots"]]
    included_terms = ontology_closure(
        roots,
        load_anatomy_edges(anatomy_relationships_path),
        ontology["traversal_relations"],
    )
    anatomy_terms = load_anatomy_terms(anatomy_items_path)
    source_sha256 = file_sha256(phenotype_path)
    edges: list[dict[str, str]] = []
    total_rows = 0
    for row_number, row in read_tsv(phenotype_path, len(PHENOTYPE_COLUMNS)):
        total_rows += 1
        raw = dict(zip(PHENOTYPE_COLUMNS, row[:len(PHENOTYPE_COLUMNS)]))
        if not raw["gene_id"] or raw["phenotype_tag"].lower() != "abnormal":
            continue
        anatomy_candidates = [
            (raw["anatomy_subterm_id"], raw["anatomy_subterm_name"]),
            (raw["anatomy_2_subterm_id"], raw["anatomy_2_subterm_name"]),
        ]
        matching = [(identifier, name) for identifier, name in anatomy_candidates if identifier in included_terms]
        if not matching:
            continue
        anatomy_id, anatomy_name = matching[0]
        quality_id = raw["phenotype_keyword_id"]
        if not quality_id:
            continue
        edges.append({
            "source_row": str(row_number),
            "record_id": raw["record_id"],
            "gene_id": raw["gene_id"],
            "gene_symbol": raw["gene_symbol"],
            "fish_id": raw["fish_id"],
            "publication_id": raw["publication_id"],
            "figure_id": raw["figure_id"],
            "anatomy_id": anatomy_id,
            "anatomy_name": anatomy_terms.get(anatomy_id, anatomy_name),
            "quality_id": quality_id,
            "quality_name": raw["phenotype_keyword_name"],
            "phenotype_label": composite_label(anatomy_id, quality_id),
            "source_sha256": source_sha256,
        })
    return edges, included_terms, total_rows


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phenotype", type=Path, required=True)
    parser.add_argument("--anatomy-items", type=Path, required=True)
    parser.add_argument("--anatomy-relationships", type=Path, required=True)
    parser.add_argument("--ontology", type=Path, required=True)
    parser.add_argument("--edges", type=Path, required=True)
    parser.add_argument("--rarity", type=Path, required=True)
    parser.add_argument("--benchmark", type=Path, required=True)
    arguments = parser.parse_args()

    edges, included_terms, total_rows = build_edges(
        arguments.phenotype, arguments.anatomy_items,
        arguments.anatomy_relationships, arguments.ontology,
    )
    profile = rarity_profile(edges)
    deciles = rarity_deciles(profile)
    for label, decile in deciles.items():
        profile[label]["rarity_decile"] = decile
    gene_labels: dict[str, set[str]] = defaultdict(set)
    for edge in edges:
        gene_labels[edge["gene_id"]].add(edge["phenotype_label"])
    assignments = stratified_gene_split(gene_labels, profile)
    benchmark = evaluate_popularity(edges, assignments, profile)
    benchmark["publication_overlap"] = publication_overlap(edges, assignments)
    benchmark["perturbed_negative_control"] = perturbed_negative_control(
        benchmark["ranked_labels"], gene_labels, assignments,
    )
    benchmark.pop("ranked_labels", None)
    benchmark.pop("gene_publications", None)

    arguments.edges.parent.mkdir(parents=True, exist_ok=True)
    with arguments.edges.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=EDGE_COLUMNS, delimiter="\t")
        writer.writeheader()
        writer.writerows(edges)
    with arguments.rarity.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["phenotype_label", "anatomy_id", "quality_id", "n_genes", "n_records", "rarity_decile"],
            delimiter="\t",
        )
        writer.writeheader()
        for label in sorted(profile, key=lambda value: (profile[value]["rarity_decile"], value)):
            anatomy_id, quality_id = label.split("|", 1)
            writer.writerow({"phenotype_label": label, "anatomy_id": anatomy_id, "quality_id": quality_id, **profile[label]})
    summary = {
        "schema_version": "1.0",
        "generated_at_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "code_commit": git_commit(),
        "inputs": {
            "phenotype": str(arguments.phenotype),
            "phenotype_sha256": edges[0]["source_sha256"] if edges else file_sha256(arguments.phenotype),
            "anatomy_items": str(arguments.anatomy_items),
            "anatomy_relationships": str(arguments.anatomy_relationships),
            "ontology": str(arguments.ontology),
        },
        "scope": {
            "source_rows_scanned": total_rows,
            "source_record_count": len(edges),
            "unique_gene_phenotype_edge_count": len({(edge["gene_id"], edge["phenotype_label"]) for edge in edges}),
            "gene_count": len(gene_labels),
            "phenotype_count": len(profile),
            "fish_count": len({edge["fish_id"] for edge in edges if edge["fish_id"]}),
            "publication_count": len({edge["publication_id"] for edge in edges if edge["publication_id"]}),
            "included_anatomy_term_count": len(included_terms),
            "duplicate_edge_count": len(edges) - len({(edge["gene_id"], edge["phenotype_label"], edge["fish_id"], edge["publication_id"]) for edge in edges}),
        },
        "rarity": {
            "definition": "number of distinct supporting genes per anatomy-quality label",
            "decile_definition": "0 is rarest and 9 is most common; deterministic rank by support then label",
            "support_count_distribution": dict(sorted(Counter(item["n_genes"] for item in profile.values()).items())),
            "labels_supported_by_one_gene": sum(item["n_genes"] == 1 for item in profile.values()),
            "labels_supported_by_one_record": sum(item["n_records"] == 1 for item in profile.values()),
        },
        "split": {
            "unit": "gene",
            "seed": 20261228,
            "fractions": {"train": 0.7, "dev": 0.1, "test": 0.2},
            "stratified_by": "minimum rarity decile among labels for each gene",
            "counts": dict(Counter(assignments.values())),
            "train_only_popularity": True,
        },
        "benchmark": benchmark,
        "limitations": [
            "This is a gene-level benchmark from phenoGeneCleanData_fish, not a complete fish-level statement audit.",
            "Gene-disjoint splitting does not remove publication overlap; the overlap rate is reported explicitly.",
            "A popularity prior measures label recoverability, not biological truth or causal effect.",
            "Unseen test labels are reported separately and are not silently scored as failures.",
        ],
        "outputs": {"edges": str(arguments.edges), "rarity": str(arguments.rarity), "benchmark": str(arguments.benchmark)},
    }
    arguments.benchmark.parent.mkdir(parents=True, exist_ok=True)
    arguments.benchmark.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
