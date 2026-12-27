#!/usr/bin/env python3
"""Build the ontology-filtered cardiovascular evidence table."""

from __future__ import annotations

import argparse
import csv
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from cardiozfin.evidence import build_evidence_records


OUTPUT_COLUMNS = [
    "source_row", "record_id", "gene_symbol", "gene_id", "anatomy_subterm_id",
    "anatomy_subterm_name", "anatomy_term_name", "anatomy_superterm_id",
    "anatomy_superterm_name", "phenotype_keyword_id", "phenotype_keyword_name",
    "phenotype_tag", "fish_id", "fish_display_name", "start_stage_id",
    "end_stage_id", "fish_environment_id", "publication_id", "figure_id",
    "source_url", "gene_url", "fish_url", "publication_url", "figure_url",
    "has_crispr_context", "has_fish_figure_relation", "has_disease_model_context",
    "source_context_count", "evidence_text", "record_sha256",
]


def git_commit() -> str:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phenotype", type=Path, required=True)
    parser.add_argument("--anatomy-items", type=Path, required=True)
    parser.add_argument("--anatomy-relationships", type=Path, required=True)
    parser.add_argument("--ontology", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--summary", type=Path, required=True)
    parser.add_argument("--crispr", type=Path)
    parser.add_argument("--fish-figure", type=Path)
    parser.add_argument("--disease-model", type=Path)
    arguments = parser.parse_args()

    ontology = json.loads(arguments.ontology.read_text(encoding="utf-8"))
    roots = [root["id"] for root in ontology["roots"]]
    records, included_terms = build_evidence_records(
        phenotype_path=arguments.phenotype,
        anatomy_terms_path=arguments.anatomy_items,
        anatomy_relationships_path=arguments.anatomy_relationships,
        roots=roots,
        traversal_relations=ontology["traversal_relations"],
        crispr_path=arguments.crispr,
        fish_figure_path=arguments.fish_figure,
        disease_model_path=arguments.disease_model,
    )
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    with arguments.output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=OUTPUT_COLUMNS, delimiter="\t")
        writer.writeheader()
        writer.writerows({column: record.get(column, "") for column in OUTPUT_COLUMNS} for record in records)

    summary = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "code_commit": git_commit(), "ontology": ontology,
        "included_anatomy_term_count": len(included_terms),
        "evidence_row_count": len(records),
        "gene_count": len({record["gene_id"] for record in records if record["gene_id"]}),
        "publication_count": len({record["publication_id"] for record in records if record["publication_id"]}),
        "output": str(arguments.output),
        "inputs": {key: str(value) if value else None for key, value in {
            "phenotype": arguments.phenotype, "anatomy_items": arguments.anatomy_items,
            "anatomy_relationships": arguments.anatomy_relationships, "crispr": arguments.crispr,
            "fish_figure": arguments.fish_figure, "disease_model": arguments.disease_model,
        }.items()},
    }
    arguments.summary.parent.mkdir(parents=True, exist_ok=True)
    arguments.summary.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
