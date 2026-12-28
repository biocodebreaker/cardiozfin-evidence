#!/usr/bin/env python3
"""Render the manuscript from Markdown to the shared styled Typst PDF format."""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import tempfile
from pathlib import Path


def typst_escape(value: str) -> str:
    escaped = value.replace("\\", "\\\\")
    for character in ("#", "[", "]"):
        escaped = escaped.replace(character, "\\" + character)
    return escaped


def parse_source(source: Path) -> tuple[str, list[tuple[str, str]], str]:
    lines = source.read_text(encoding="utf-8").splitlines()
    title = lines[0].removeprefix("# ").strip()
    metadata: list[tuple[str, str]] = []
    metadata_pattern = re.compile(r"^\*\*(.+?):\*\*\s*(.*?)\s*$")
    for line in lines[1:8]:
        match = metadata_pattern.match(line.rstrip("\\ "))
        if match:
            metadata.append((match.group(1), match.group(2)))
    body_start = next(index for index, line in enumerate(lines) if line == "## Abstract")
    return title, metadata, "\n".join(lines[body_start:]) + "\n"


def build_typst(title: str, metadata: list[tuple[str, str]], body: str) -> str:
    metadata_rows = "\n".join(
        f'#text(size: 9.2pt, weight: "bold", fill: ink)[{typst_escape(label)}] '
        f'#text(size: 9.2pt, fill: ink)[{typst_escape(value)}] #linebreak()'
        for label, value in metadata
    )
    title_size = "22pt" if len(title) > 100 else "27pt"
    return f'''#let accent = rgb("0B6673")
#let accent-dark = rgb("084C57")
#let ink = rgb("24313A")
#let muted = rgb("667781")
#let pale = rgb("EEF7F8")
#let warm = rgb("F7F4EE")

#set page(paper: "a4", margin: (top: 22mm, bottom: 21mm, left: 23mm, right: 21mm))
#set text(font: "Noto Serif", size: 10.3pt, fill: ink, lang: "en")
#set par(justify: true, leading: 0.62em, spacing: 0.72em)
#set heading(numbering: none)
#show link: set text(fill: accent)
#show heading.where(level: 1): set text(font: "Noto Sans", size: 18pt, weight: "bold", fill: accent-dark)
#show heading.where(level: 2): set text(font: "Noto Sans", size: 12.5pt, weight: "bold", fill: accent-dark)
#show heading.where(level: 3): set text(font: "Noto Sans", size: 10.8pt, weight: "bold", fill: accent)
#show heading: set block(above: 1.15em, below: 0.45em)
#show table: set block(above: 1em, below: 1.1em)
#show table.cell: set text(font: "Noto Sans", size: 8.4pt)
#show table.cell.where(y: 0): set text(weight: "bold", fill: accent-dark)

#set page(header: none, footer: none)
#align(center)[
  #v(18mm)
  #text(font: "Noto Sans", size: 9pt, weight: "bold", fill: accent, tracking: 0.08em)[UPPSALA UNIVERSITY  ·  MACHINE LEARNING]
  #v(13mm)
  #box(width: 100%, fill: pale, inset: 20pt, radius: 9pt)[
    #text(font: "Noto Sans", size: {title_size}, weight: "bold", fill: accent-dark)[{typst_escape(title)}]
  ]
  #v(10mm)
  #text(font: "Noto Sans", size: 14pt, weight: "medium", fill: muted)[A provenance-preserving and leakage-aware feasibility pilot]
  #v(8mm)
  #line(length: 35%, stroke: 1.4pt + accent)
  #v(14mm)
  #box(width: 86%, fill: warm, inset: 14pt, radius: 6pt)[
    #align(left)[
      {metadata_rows}
    ]
  ]
  #v(12mm)
  #text(font: "Noto Sans", size: 8.5pt, fill: muted)[Reproducible research manuscript  ·  Prepared for supervisor discussion]
]

#pagebreak()
#set page(
  header: context {{
    grid(columns: (1fr, auto),
      text(font: "Noto Sans", size: 7.5pt, weight: "bold", fill: muted)[CARDIOZFIN EVIDENCE],
      text(font: "Noto Sans", size: 7.5pt, fill: muted)[FEASIBILITY PILOT],
    )
  }},
  footer: context {{
    align(center)[#text(font: "Noto Sans", size: 8pt, fill: muted)[#counter(page).display()]]
  }},
)
#set text(font: "Noto Serif", size: 10.3pt, fill: ink, lang: "en")
#align(left)[#text(font: "Noto Sans", size: 22pt, weight: "bold", fill: accent-dark)[Contents]]
#v(5mm)
#outline(title: none, depth: 2)
#pagebreak()

{body}
'''


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    pandoc = shutil.which("pandoc")
    typst = shutil.which("typst") or str(Path.home() / ".local/bin/typst")
    if pandoc is None or not Path(typst).exists():
        raise SystemExit("Pandoc and Typst are required")
    title, metadata, body_markdown = parse_source(args.source)
    pandoc_result = subprocess.run(
        [pandoc, "--from=markdown", "--to=typst"],
        input=body_markdown,
        text=True,
        capture_output=True,
        check=True,
    )
    body_typst = re.sub(r"#emph\[([^\]]+)\]\(([^)]+)\)", r"#emph[\1] (\2)", pandoc_result.stdout)
    typst_source = build_typst(title, metadata, body_typst)
    args.destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="cardiozfin-typst-") as temporary_directory:
        typst_path = Path(temporary_directory) / "manuscript.typ"
        typst_path.write_text(typst_source, encoding="utf-8")
        subprocess.run([typst, "compile", str(typst_path), str(args.destination)], check=True)


if __name__ == "__main__":
    main()

