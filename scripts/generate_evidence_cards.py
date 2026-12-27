#!/usr/bin/env python3
"""Generate citation-complete evidence cards from ranked candidates and graph records."""

from __future__ import annotations

import argparse
import csv
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from cardiozfin.graph import load_evidence_table


def git_commit() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def candidate_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def citations(row: dict[str, str]) -> list[dict[str, str]]:
    return [
        {"role": "evidence_record", "id": row["record_id"], "url": row["source_url"]},
        {"role": "gene", "id": row["gene_id"], "url": row["gene_url"]},
        {"role": "fish", "id": row["fish_id"], "url": row["fish_url"]},
        {"role": "publication", "id": row["publication_id"], "url": row["publication_url"]},
        {"role": "figure", "id": row["figure_id"], "url": row["figure_url"]},
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidates", type=Path, required=True)
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--graph", type=Path, required=True)
    parser.add_argument("--query", required=True)
    parser.add_argument("--limit", type=int, default=5)
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args()
    candidates = candidate_rows(arguments.candidates)[:arguments.limit]
    evidence = load_evidence_table(arguments.evidence)
    graph = json.loads(arguments.graph.read_text(encoding="utf-8"))
    evidence_by_gene: dict[str, list[dict[str, str]]] = {}
    for row in evidence:
        evidence_by_gene.setdefault(row["gene_id"], []).append(row)
    edges_by_record: dict[str, list[str]] = {}
    edge_by_id = {edge["id"]: edge for edge in graph["edges"]}
    for edge in graph["edges"]:
        for endpoint in (edge["source"], edge["target"]):
            if endpoint.startswith("evidence_record:"):
                edges_by_record.setdefault(endpoint, []).append(edge["id"])

    cards = []
    for candidate in candidates:
        rows = evidence_by_gene.get(candidate["gene_id"], [])
        claims = []
        for row in rows:
            record_node = f"evidence_record:{row['record_id']}:{row['source_row']}"
            claims.append({
                "claim_type": "ZFIN phenotype annotation",
                "record_id": row["record_id"],
                "gene": {"id": row["gene_id"], "symbol": row["gene_symbol"]},
                "phenotype": {"id": row["phenotype_keyword_id"], "name": row["phenotype_keyword_name"], "tag": row["phenotype_tag"]},
                "anatomy": {"id": row["anatomy_subterm_id"], "name": row["anatomy_subterm_name"]},
                "fish": {"id": row["fish_id"], "display_name": row["fish_display_name"], "stage_start": row["start_stage_id"], "stage_end": row["end_stage_id"]},
                "citations": citations(row),
                "provenance": {
                    "source_report": "phenoGeneCleanData_fish.txt",
                    "source_row": row["source_row"],
                    "record_sha256": row["record_sha256"],
                    "graph_node": record_node,
                    "graph_edges": sorted(edges_by_record.get(record_node, [])),
                    "source_report_sha256": sorted({
                        edge_by_id[edge_id]["provenance"]["source_sha256"]
                        for edge_id in edges_by_record.get(record_node, [])
                        if edge_by_id[edge_id]["provenance"]["source_sha256"]
                    }),
                },
            })
        cards.append({
            "rank": int(candidate["rank"]),
            "candidate": {"gene_id": candidate["gene_id"], "gene_symbol": candidate["gene_symbol"]},
            "retrieval": {
                "score": float(candidate["retrieval_score"]),
                "support_score": float(candidate["support_score"]),
                "decision": candidate["decision"],
                "decision_semantics": "uncalibrated evidence-density heuristic; not biological probability",
            },
            "evidence_summary": {
                "record_count": len(rows),
                "publication_count": len({row["publication_id"] for row in rows if row["publication_id"]}),
                "figure_count": len({row["figure_id"] for row in rows if row["figure_id"]}),
                "crispr_context_records": sum(row["has_crispr_context"] == "1" for row in rows),
                "disease_model_context_records": sum(row["has_disease_model_context"] == "1" for row in rows),
            },
            "claims": claims,
        })

    output = {
        "schema_version": "1.0",
        "card_type": "citation_complete_zfin_evidence_cards",
        "generated_at_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "code_commit": git_commit(),
        "query": arguments.query,
        "graph": {
            "path": str(arguments.graph), "summary": graph["summary"],
            "source_report_hashes": graph["source_report_hashes"],
        },
        "cards": cards,
        "interpretation_boundary": "Cards summarize curated ZFIN annotations. They do not establish causality or experimental validation; all retrieval decisions remain heuristic until calibrated per query distribution.",
    }
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    arguments.output.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"card_count": len(cards), "claim_count": sum(len(card["claims"]) for card in cards)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
