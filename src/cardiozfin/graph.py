"""Construct a typed, provenance-preserving graph from ZFIN evidence tables."""

from __future__ import annotations

import csv
import hashlib
from collections import Counter
from pathlib import Path
from typing import Iterable

from .evidence import read_tsv, zfin_url


def node_id(node_type: str, identifier: str) -> str:
    return f"{node_type}:{identifier}"


class EvidenceGraph:
    def __init__(self, report_hashes: dict[str, str] | None = None):
        self.nodes: dict[str, dict[str, str]] = {}
        self.edges: dict[str, dict[str, object]] = {}
        self.report_hashes = report_hashes or {}

    def add_node(self, node_type: str, identifier: str, label: str = "", zfin_id: str = "") -> str:
        identifier = identifier or "unknown"
        identifier_key = node_id(node_type, identifier)
        self.nodes.setdefault(
            identifier_key,
            {"id": identifier_key, "type": node_type, "identifier": identifier, "label": label, "zfin_id": zfin_id},
        )
        return identifier_key

    def add_edge(
        self,
        source: str,
        predicate: str,
        target: str,
        source_report: str,
        source_row: str,
        record_sha256: str = "",
        source_urls: Iterable[str] = (),
    ) -> str:
        edge_key = "|".join((source, predicate, target, source_report, source_row, record_sha256))
        edge_id = f"edge:{hashlib.sha256(edge_key.encode()).hexdigest()}"
        provenance = {
            "source_report": source_report,
            "source_row": source_row,
            "source_sha256": self.report_hashes.get(source_report, ""),
            "record_sha256": record_sha256,
            "source_urls": sorted({url for url in source_urls if url}),
        }
        self.edges.setdefault(
            edge_id,
            {
                "id": edge_id,
                "source": source,
                "predicate": predicate,
                "target": target,
                "provenance": provenance,
            },
        )
        return edge_id

    def as_dict(self) -> dict[str, object]:
        nodes = sorted(self.nodes.values(), key=lambda node: node["id"])
        edges = sorted(self.edges.values(), key=lambda edge: edge["id"])
        return {
            "schema_version": "1.0",
            "graph_type": "typed_zfin_provenance_graph",
            "nodes": nodes,
            "edges": edges,
            "source_report_hashes": dict(sorted(self.report_hashes.items())),
            "summary": {
                "node_count": len(nodes),
                "edge_count": len(edges),
                "node_types": dict(sorted(Counter(node["type"] for node in nodes).items())),
                "predicates": dict(sorted(Counter(edge["predicate"] for edge in edges).items())),
            },
        }


def manifest_hashes(manifest_path: Path) -> dict[str, str]:
    import json

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    return {report["filename"]: report["sha256"] for report in manifest["reports"]}


def evidence_graph(
    evidence_rows: list[dict[str, str]],
    report_hashes: dict[str, str],
    crispr_path: Path | None = None,
    disease_model_path: Path | None = None,
) -> EvidenceGraph:
    graph = EvidenceGraph(report_hashes)
    phenotype_report = "phenoGeneCleanData_fish.txt"
    evidence_gene_ids = {row["gene_id"] for row in evidence_rows}
    evidence_fish_ids = {row["fish_id"] for row in evidence_rows}
    for row in evidence_rows:
        record_identifier = f"{row["record_id"]}:{row["source_row"]}"
        record = graph.add_node("evidence_record", record_identifier, row["evidence_text"], row["record_id"])
        gene = graph.add_node("gene", row["gene_id"], row["gene_symbol"], row["gene_id"])
        phenotype = graph.add_node("phenotype", row["phenotype_keyword_id"], row["phenotype_keyword_name"], row["phenotype_keyword_id"])
        anatomy = graph.add_node("anatomy", row["anatomy_subterm_id"], row["anatomy_subterm_name"], row["anatomy_subterm_id"])
        fish = graph.add_node("fish", row["fish_id"], row["fish_display_name"], row["fish_id"])
        publication = graph.add_node("publication", row["publication_id"], row["publication_id"], row["publication_id"])
        figure = graph.add_node("figure", row["figure_id"], row["figure_id"], row["figure_id"])
        provenance = dict(
            source_report=phenotype_report,
            source_row=row["source_row"],
            record_sha256=row["record_sha256"],
            source_urls=(row["source_url"], row["gene_url"], row["fish_url"], row["publication_url"], row["figure_url"]),
        )
        for source, predicate, target in (
            (record, "records_gene", gene),
            (record, "records_phenotype", phenotype),
            (record, "records_anatomy", anatomy),
            (record, "records_fish", fish),
            (record, "records_publication", publication),
            (record, "records_figure", figure),
            (gene, "has_phenotype_annotation", phenotype),
            (phenotype, "affects_anatomy", anatomy),
            (gene, "observed_in_fish", fish),
            (fish, "reported_in", publication),
            (fish, "illustrated_by", figure),
        ):
            graph.add_edge(source, predicate, target, **provenance)

    if crispr_path:
        for row_number, row in read_tsv(crispr_path, 9):
            if row[0] not in evidence_gene_ids:
                continue
            gene = graph.add_node("gene", row[0], row[2], row[0])
            reagent = graph.add_node("crispr_reagent", row[3], row[5], row[3])
            source_url = zfin_url(row[3])
            graph.add_edge(gene, "has_crispr_reagent", reagent, "CRISPR.txt", str(row_number), source_urls=(source_url,))
            for publication_id in filter(None, row[7].split(";")):
                publication = graph.add_node("publication", publication_id, publication_id, publication_id)
                graph.add_edge(reagent, "reported_in", publication, "CRISPR.txt", str(row_number), source_urls=(source_url, zfin_url(publication_id)))

    if disease_model_path:
        for row_number, row in read_tsv(disease_model_path, 8):
            if row[0] not in evidence_fish_ids:
                continue
            fish = graph.add_node("fish", row[0], row[0], row[0])
            disease = graph.add_node("disease", row[3], row[4], row[3])
            source_url = zfin_url(row[0])
            graph.add_edge(fish, "models_disease", disease, "fish_model_disease.txt", str(row_number), source_urls=(source_url, zfin_url(row[5])))
            if row[5]:
                publication = graph.add_node("publication", row[5], row[5], row[5])
                graph.add_edge(fish, "reported_in", publication, "fish_model_disease.txt", str(row_number), source_urls=(source_url, zfin_url(row[5])))
    return graph


def load_evidence_table(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))
