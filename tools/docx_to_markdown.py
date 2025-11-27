#!/usr/bin/env python3
"""
Convert a Word DOCX file to Markdown with YAML front matter.

Usage:
  python3 tools/docx_to_markdown.py path/to/input.docx -o markdown_exports
"""

from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path
from typing import Iterable, List, Optional, Tuple

from docx import Document  # type: ignore
from docx.table import Table  # type: ignore
from docx.text.paragraph import Paragraph  # type: ignore


def iter_block_items(doc: Document) -> Iterable[Paragraph | Table]:
    """Yield paragraphs and tables in document order."""
    for child in doc.element.body.iterchildren():
        if child.tag.endswith("p"):
            yield Paragraph(child, doc)
        elif child.tag.endswith("tbl"):
            yield Table(child, doc)


def heading_level(style_name: str) -> Optional[int]:
    """Return heading level for style names like 'Heading 1'."""
    if not style_name:
        return None
    if style_name.startswith("Heading"):
        parts = style_name.split()
        if len(parts) == 2 and parts[1].isdigit():
            return max(1, min(6, int(parts[1])))
    return None


def is_bullet(style_name: str) -> bool:
    return "List Bullet" in style_name


def is_numbered(style_name: str) -> bool:
    return "List Number" in style_name


def format_table(table: Table) -> List[str]:
    """Render a table to Markdown. First row is treated as header."""
    rows = [[cell.text.strip() for cell in row.cells] for row in table.rows]
    if not rows:
        return []
    header = rows[0]
    body = rows[1:] if len(rows) > 1 else []
    lines = []
    lines.append("| " + " | ".join(header) + " |")
    lines.append("| " + " | ".join("---" for _ in header) + " |")
    for row in body:
        cells = row + [""] * (len(header) - len(row))
        lines.append("| " + " | ".join(cells[: len(header)]) + " |")
    return lines


def detect_title(doc: Document, fallback: str) -> str:
    """Pick the first heading paragraph as title, else fallback."""
    for para in doc.paragraphs:
        level = heading_level(para.style.name or "")
        if level in (0, 1):
            text = para.text.strip()
            if text:
                return text
    return fallback


def convert_docx_to_markdown(docx_path: Path) -> str:
    doc = Document(docx_path)
    title = detect_title(doc, fallback=docx_path.stem)
    generated = datetime.utcnow().isoformat() + "Z"
    md_lines: List[str] = []

    # YAML front matter
    md_lines.append("---")
    md_lines.append(f"title: \"{title}\"")
    md_lines.append(f"source_file: \"{docx_path.name}\"")
    md_lines.append(f"generated_at: \"{generated}\"")
    md_lines.append("---")
    md_lines.append("")

    list_mode: Optional[str] = None
    num_counter = 1

    for block in iter_block_items(doc):
        if isinstance(block, Table):
            # End any list before table
            if list_mode:
                md_lines.append("")
                list_mode = None
                num_counter = 1
            lines = format_table(block)
            if lines:
                md_lines.extend(lines)
                md_lines.append("")
            continue

        text = block.text.strip()
        if not text:
            continue
        style_name = block.style.name or ""
        level = heading_level(style_name)
        if level:
            if list_mode:
                md_lines.append("")
                list_mode = None
                num_counter = 1
            md_lines.append("#" * level + f" {text}")
            md_lines.append("")
            continue

        if is_bullet(style_name):
            if list_mode not in ("bullet",):
                list_mode = "bullet"
            md_lines.append(f"- {text}")
            continue

        if is_numbered(style_name):
            if list_mode != "number":
                list_mode = "number"
                num_counter = 1
            md_lines.append(f"{num_counter}. {text}")
            num_counter += 1
            continue

        # End any active list before a normal paragraph
        if list_mode:
            md_lines.append("")
            list_mode = None
            num_counter = 1
        md_lines.append(text)
        md_lines.append("")

    # Clean trailing blank lines
    while md_lines and md_lines[-1] == "":
        md_lines.pop()
    return "\n".join(md_lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Convert DOCX to Markdown with YAML front matter.")
    parser.add_argument("docx", nargs="+", help="Path(s) to DOCX file(s)")
    parser.add_argument("-o", "--out", default="markdown_exports", help="Output directory (default: markdown_exports)")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    out_root = Path(args.out)
    out_root.mkdir(parents=True, exist_ok=True)
    for docx_file in args.docx:
        src = Path(docx_file)
        if not src.exists():
            print(f"Skipping missing file: {src}")
            continue
        markdown = convert_docx_to_markdown(src)
        out_path = out_root / f"{src.stem}.md"
        out_path.write_text(markdown, encoding="utf-8")
        print(f"Exported {src} -> {out_path}")


if __name__ == "__main__":
    main()
