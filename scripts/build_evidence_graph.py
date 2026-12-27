#!/usr/bin/env python3
"""Build the typed ZFIN provenance graph from derived evidence and context reports."""

from __future__ import annotations

import argparse
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from cardiozfin.graph import evidence_graph, load_evidence_table, manifest_hashes


def git_commit() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--crispr", type=Path)
    parser.add_argument("--disease-model", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args()
    graph = evidence_graph(
        load_evidence_table(arguments.evidence),
        manifest_hashes(arguments.manifest),
        crispr_path=arguments.crispr,
        disease_model_path=arguments.disease_model,
    ).as_dict()
    graph["generated_at_utc"] = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    graph["code_commit"] = git_commit()
    graph["inputs"] = {
        "evidence": str(arguments.evidence), "manifest": str(arguments.manifest),
        "crispr": str(arguments.crispr) if arguments.crispr else None,
        "disease_model": str(arguments.disease_model) if arguments.disease_model else None,
    }
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    arguments.output.write_text(json.dumps(graph, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(graph["summary"], indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
