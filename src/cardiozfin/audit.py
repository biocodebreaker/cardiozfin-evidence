"""Audit a CardioZFIN snapshot manifest and its tab-delimited reports."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from .snapshot import sha256_file


def audit_manifest(manifest_path: Path) -> list[dict[str, object]]:
    with manifest_path.open(encoding="utf-8") as handle:
        manifest = json.load(handle)
    root = manifest_path.parent
    results: list[dict[str, object]] = []
    for report in manifest["reports"]:
        path = root / report["filename"]
        if not path.exists():
            raise FileNotFoundError(path)
        actual_bytes = path.stat().st_size
        actual_sha256 = sha256_file(path)
        if actual_bytes != report["bytes"]:
            raise ValueError(f"Byte count mismatch: {path}")
        if actual_sha256 != report["sha256"]:
            raise ValueError(f"SHA-256 mismatch: {path}")
        with path.open("r", encoding="utf-8", errors="replace", newline="") as handle:
            reader = csv.reader(handle, delimiter="\t")
            header = next(reader, [])
            rows = sum(1 for _ in reader)
        if not header:
            raise ValueError(f"Missing header: {path}")
        results.append(
            {
                "filename": report["filename"],
                "bytes": actual_bytes,
                "sha256": actual_sha256,
                "columns": len(header),
                "rows": rows,
            }
        )
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    arguments = parser.parse_args()
    for result in audit_manifest(arguments.manifest):
        print(
            f"ok: {result['filename']} rows={result['rows']} "
            f"columns={result['columns']} bytes={result['bytes']} sha256={result['sha256']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
