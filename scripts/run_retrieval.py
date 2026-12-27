#!/usr/bin/env python3
"""Run a transparent BM25 candidate-gene retrieval query."""

from __future__ import annotations

import argparse
import csv
import json
from datetime import datetime, timezone
from pathlib import Path

from cardiozfin.retrieval import RETRIEVAL_METHODS, rank_candidates


def read_records(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--query", required=True)
    parser.add_argument("--limit", type=int, default=25)
    parser.add_argument("--method", choices=RETRIEVAL_METHODS, default="bm25")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--summary", type=Path, required=True)
    arguments = parser.parse_args()
    candidates = rank_candidates(
        read_records(arguments.evidence), arguments.query, arguments.limit, arguments.method
    )
    columns = [
        "rank", "gene_id", "gene_symbol", "retrieval_score", "support_score", "decision",
        "evidence_row_count", "publication_count", "figure_count", "context_count",
        "evidence_record_urls", "publication_urls", "figure_urls",
    ]
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    with arguments.output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, delimiter="\t")
        writer.writeheader()
        for rank, candidate in enumerate(candidates, start=1):
            evidence_urls = sorted({row["source_url"] for row in candidate.evidence_rows if row["source_url"]})
            publication_urls = sorted({row["publication_url"] for row in candidate.evidence_rows if row["publication_url"]})
            figure_urls = sorted({row["figure_url"] for row in candidate.evidence_rows if row["figure_url"]})
            decision = "supported" if candidate.support_score >= 0.8 and candidate.context_count >= 1 else "suggestive"
            writer.writerow({
                "rank": rank, "gene_id": candidate.gene_id, "gene_symbol": candidate.gene_symbol,
                "retrieval_score": f"{candidate.retrieval_score:.6f}",
                "support_score": f"{candidate.support_score:.6f}", "decision": decision,
                "evidence_row_count": candidate.row_count, "publication_count": candidate.publication_count,
                "figure_count": candidate.figure_count, "context_count": candidate.context_count,
                "evidence_record_urls": ";".join(evidence_urls),
                "publication_urls": ";".join(publication_urls), "figure_urls": ";".join(figure_urls),
            })
    summary = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "query": arguments.query,
        "retriever": arguments.method,
        "retriever_definition": "BM25 over evidence_text, structured exact field overlap, or declared hybrid fusion; gene aggregation is top-three score sum",
        "candidate_count": len(candidates), "output": str(arguments.output),
        "caveat": "support_score is an uncalibrated evidence-support heuristic; it is not a probability of biological truth",
    }
    arguments.summary.parent.mkdir(parents=True, exist_ok=True)
    arguments.summary.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
