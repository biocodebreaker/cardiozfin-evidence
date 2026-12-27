#!/usr/bin/env python3
"""Build a rights-aware, metadata-only ZFIN figure manifest.

This script never downloads image bytes. It records identifiers and source links
for later review, so visual experiments cannot silently redistribute protected
ZFIN or publisher content.
"""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from pathlib import Path


def read_tsv(path: Path):
    with path.open(encoding="utf-8", errors="replace", newline="") as handle:
        yield from csv.reader(handle, delimiter="\t")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--edges", type=Path, required=True)
    parser.add_argument("--fish-figure", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args()

    fish_figures: dict[str, set[str]] = defaultdict(set)
    for row in read_tsv(arguments.fish_figure):
        if len(row) >= 2 and row[0] and row[1]:
            fish_figures[row[0]].add(row[1])
    rows: set[tuple[str, ...]] = set()
    with arguments.edges.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        for edge in reader:
            for figure_id in sorted(fish_figures.get(edge.get("fish_id", ""), ())):
                rows.add((
                    figure_id,
                    edge.get("fish_id", ""),
                    edge.get("gene_id", ""),
                    edge.get("publication_id", ""),
                    f"https://zfin.org/{figure_id}",
                    "unverified",
                    "not_downloaded",
                    "",
                ))
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    columns = [
        "figure_id", "fish_id", "gene_id", "publication_id", "source_url",
        "rights_status", "retrieval_status", "content_sha256",
    ]
    with arguments.output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t")
        writer.writerow(columns)
        writer.writerows(sorted(rows))
    print(f"metadata_rows: {len(rows)}")
    print(f"output: {arguments.output}")
    print("image_bytes_downloaded: 0")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
