#!/usr/bin/env python3
"""Compare transparent retrieval methods on a publication-disjoint split."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from cardiozfin.evaluation import evaluate_ablation
from cardiozfin.retrieval import HYBRID_WEIGHTS, RETRIEVAL_METHODS


def read_records(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=20261227)
    parser.add_argument("--limit", type=int, default=50)
    arguments = parser.parse_args()
    records = read_records(arguments.evidence)
    report = evaluate_ablation(records, arguments.seed, RETRIEVAL_METHODS, arguments.limit)
    report["generated_at_utc"] = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    report["input"] = {
        "path": str(arguments.evidence),
        "sha256": hashlib.sha256(arguments.evidence.read_bytes()).hexdigest(),
        "rows": len(records),
    }
    report["method_definitions"] = {
        "bm25": "BM25 over evidence_text with k1=1.2 and b=0.75; gene score is top-three row-score sum",
        "structured": "exact token overlap against anatomy and phenotype fields; gene score is top-three row-score sum",
        "hybrid": "min-max normalized BM25 + structured overlap + source diversity",
        "hybrid_weights": HYBRID_WEIGHTS,
        "source_diversity": "publication presence, figure presence, and capped source_context_count",
    }
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    arguments.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
