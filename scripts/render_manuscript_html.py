#!/usr/bin/env python3
"""Render the public manuscript Markdown as a styled, office-friendly HTML file."""

from __future__ import annotations

import argparse
import html
import re
from pathlib import Path


def inline_markup(value: str) -> str:
    escaped = html.escape(value, quote=False)
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", escaped)
    escaped = re.sub(
        r"\[([^\]]+)\]\((https?://[^)]+)\)",
        r'<a href="\2">\1</a>',
        escaped,
    )
    return escaped


def is_table_row(line: str) -> bool:
    return line.strip().startswith("|") and line.strip().endswith("|")


def table_cells(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def is_table_separator(line: str) -> bool:
    cells = table_cells(line)
    return bool(cells) and all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells)


def render(markdown: str) -> str:
    lines = markdown.splitlines()
    output: list[str] = []
    document_title = "Scientific manuscript"
    for candidate in lines:
        title_match = re.match(r"^#\s+(.+)", candidate.strip())
        if title_match:
            document_title = html.escape(title_match.group(1), quote=True)
            break
    index = 0
    in_ul = False
    in_ol = False

    def close_lists() -> None:
        nonlocal in_ul, in_ol
        if in_ul:
            output.append("</ul>")
            in_ul = False
        if in_ol:
            output.append("</ol>")
            in_ol = False

    while index < len(lines):
        line = lines[index]
        stripped = line.strip()

        if not stripped:
            close_lists()
            index += 1
            continue

        heading = re.match(r"^(#{1,6})\s+(.+)$", stripped)
        if heading:
            close_lists()
            level = len(heading.group(1))
            output.append(f"<h{level}>{inline_markup(heading.group(2))}</h{level}>")
            index += 1
            continue

        if stripped in {r"\[", r"\]"}:
            close_lists()
            if stripped == r"\[":
                equation: list[str] = []
                index += 1
                while index < len(lines) and lines[index].strip() != r"\]":
                    equation.append(lines[index].strip())
                    index += 1
                output.append(f'<div class="equation">{html.escape(" ".join(equation))}</div>')
            index += 1
            continue

        if is_table_row(line) and index + 1 < len(lines) and is_table_separator(lines[index + 1]):
            close_lists()
            headers = table_cells(line)
            index += 2
            rows: list[list[str]] = []
            while index < len(lines) and is_table_row(lines[index]):
                rows.append(table_cells(lines[index]))
                index += 1
            output.append('<table><thead><tr>')
            output.extend(f"<th>{inline_markup(cell)}</th>" for cell in headers)
            output.append("</tr></thead><tbody>")
            for row in rows:
                output.append("<tr>")
                output.extend(f"<td>{inline_markup(cell)}</td>" for cell in row)
                output.append("</tr>")
            output.append("</tbody></table>")
            continue

        bullet = re.match(r"^[-*]\s+(.+)$", stripped)
        numbered = re.match(r"^\d+\.\s+(.+)$", stripped)
        if bullet:
            if in_ol:
                output.append("</ol>")
                in_ol = False
            if not in_ul:
                output.append("<ul>")
                in_ul = True
            output.append(f"<li>{inline_markup(bullet.group(1))}</li>")
            index += 1
            continue
        if numbered:
            if in_ul:
                output.append("</ul>")
                in_ul = False
            if not in_ol:
                output.append("<ol>")
                in_ol = True
            output.append(f"<li>{inline_markup(numbered.group(1))}</li>")
            index += 1
            continue

        close_lists()
        paragraph = [stripped]
        index += 1
        while index < len(lines):
            next_line = lines[index].strip()
            if (
                not next_line
                or re.match(r"^(#{1,6})\s+", next_line)
                or re.match(r"^[-*]\s+", next_line)
                or re.match(r"^\d+\.\s+", next_line)
                or is_table_row(next_line)
                or next_line in {r"\[", r"\]"}
            ):
                break
            paragraph.append(next_line)
            index += 1
        output.append(f"<p>{inline_markup(' '.join(paragraph))}</p>")

    close_lists()
    body = "\n".join(output)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{document_title}</title>
<style>
@page {{ size: Letter; margin: 0.8in; }}
body {{ font-family: "Liberation Serif", Georgia, serif; font-size: 11pt; line-height: 1.22; color: #111; }}
h1 {{ font-size: 18pt; text-align: center; margin: 0 0 16pt; }}
h2 {{ font-size: 14pt; margin: 18pt 0 7pt; page-break-after: avoid; }}
h3 {{ font-size: 12pt; margin: 12pt 0 5pt; page-break-after: avoid; }}
p {{ margin: 0 0 7pt; text-align: justify; }}
ul, ol {{ margin-top: 2pt; margin-bottom: 8pt; }}
li {{ margin-bottom: 3pt; }}
table {{ border-collapse: collapse; width: 100%; margin: 8pt 0 10pt; font-size: 9.5pt; page-break-inside: avoid; }}
th, td {{ border: 0.5pt solid #777; padding: 4pt; vertical-align: top; }}
th {{ background: #eeeeee; font-weight: bold; }}
code {{ font-family: "Liberation Mono", monospace; font-size: 9.5pt; }}
.equation {{ font-family: "Liberation Mono", monospace; text-align: center; margin: 8pt 0; }}
a {{ color: #0645ad; }}
</style>
</head>
<body>
{body}
</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    args.destination.write_text(render(args.source.read_text(encoding="utf-8")), encoding="utf-8")


if __name__ == "__main__":
    main()
