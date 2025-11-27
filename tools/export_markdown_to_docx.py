#!/usr/bin/env python3
"""
Export simple Markdown files to DOCX using the same styling as the scope exporter.

Usage:
  python tools/export_markdown_to_docx.py path/to/file.md -o exports
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Dict, List

from docx import Document  # type: ignore
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HEADER_FILL = "C33927"
LABEL_FILL = "C7C7C7"
VALUE_FILL = "F2F2F2"
HEADING_STYLES = ("Heading 2", "Heading 3", "Heading 4")
MARGIN_CM = 1.44
BLACK = RGBColor(0, 0, 0)
BORDER_STYLE = {"val": "single", "sz": "12", "color": "FFFFFF"}


def configure_fonts(doc: Document) -> None:
    def set_style_font(
        style_name: str,
        font_name: str,
        *,
        size: Pt | None = None,
        bold: bool | None = None,
    ) -> None:
        try:
            style = doc.styles[style_name]
        except KeyError:
            return
        font = style.font
        font.name = font_name
        font.color.rgb = BLACK
        if size is not None:
            font.size = size
        if bold is not None:
            font.bold = bold
        rpr = style._element.rPr
        if rpr is None:
            rpr = OxmlElement("w:rPr")
            style._element.append(rpr)
        rfonts = rpr.rFonts
        if rfonts is None:
            rfonts = OxmlElement("w:rFonts")
            rpr.append(rfonts)
        for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            rfonts.set(qn(attr), font_name)

    set_style_font("Normal", "Calibri")
    set_style_font("Title", "Poppins", size=Pt(20), bold=True)
    set_style_font("Heading 1", "Poppins", size=Pt(14), bold=True)
    for style_name in HEADING_STYLES:
        set_style_font(style_name, "Poppins")
    for style_name in ("Heading 1", "Title"):
        remove_heading_border(doc, style_name)


def configure_margins(doc: Document) -> None:
    margin = Cm(MARGIN_CM)
    for section in doc.sections:
        section.top_margin = margin
        section.bottom_margin = margin
        section.left_margin = margin
        section.right_margin = margin


def remove_heading_border(doc: Document, style_name: str) -> None:
    try:
        style = doc.styles[style_name]
    except KeyError:
        return
    pPr = style._element.find(qn("w:pPr"))
    if pPr is None:
        return
    pBdr = pPr.find(qn("w:pBdr"))
    if pBdr is not None:
        pPr.remove(pBdr)


def remove_paragraph_border(paragraph) -> None:
    pPr = paragraph._element.pPr
    if pPr is None:
        return
    pBdr = pPr.find(qn("w:pBdr"))
    if pBdr is not None:
        pPr.remove(pBdr)


def shade_cell(cell, color: str) -> None:
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = tcPr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tcPr.append(shd)
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color)


def shade_value_cell(cell) -> None:
    shade_cell(cell, VALUE_FILL)


def apply_white_borders(table) -> None:
    for row in table.rows:
        for cell in row.cells:
            set_cell_border(cell, top=BORDER_STYLE, bottom=BORDER_STYLE, left=BORDER_STYLE, right=BORDER_STYLE)


def configure_table(table) -> None:
    table.style = None
    table.autofit = False
    tblPr = table._tbl.tblPr
    tblBorders = tblPr.find(qn("w:tblBorders")) if tblPr is not None else None
    if tblBorders is None:
        tblBorders = OxmlElement("w:tblBorders")
        tblPr.append(tblBorders)
    for edge in ("top", "bottom", "left", "right", "insideH", "insideV"):
        element = tblBorders.find(qn(f"w:{edge}"))
        if element is None:
            element = OxmlElement(f"w:{edge}")
            tblBorders.append(element)
        for key, value in BORDER_STYLE.items():
            element.set(qn(f"w:{key}") if key not in ("val",) else qn(f"w:{key}"), str(value))


def set_column_widths(table, widths: List[float]) -> None:
    for row in table.rows:
        for idx, width in enumerate(widths):
            if idx < len(row.cells):
                row.cells[idx].width = Cm(width)


def set_cell_border(cell, **kwargs) -> None:
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = tcPr.find(qn("w:tcBorders"))
    if tcBorders is None:
        tcBorders = OxmlElement("w:tcBorders")
        tcPr.append(tcBorders)
    for edge, attrs in kwargs.items():
        if attrs is None:
            continue
        tag = qn(f"w:{edge}")
        element = tcBorders.find(tag)
        if element is None:
            element = OxmlElement(f"w:{edge}")
            tcBorders.append(element)
        for key, value in attrs.items():
            element.set(qn(f"w:{key}") if key not in ("val",) else qn(f"w:{key}"), str(value))


def set_run_font(
    run,
    font_name: str | None = None,
    *,
    size: Pt | None = None,
    bold: bool | None = None,
    color: RGBColor | None = BLACK,
) -> None:
    font = run.font
    if font_name:
        font.name = font_name
    if color is not None:
        font.color.rgb = color
    if size is not None:
        font.size = size
    if bold is not None:
        font.bold = bold
    rpr = run._element.rPr
    if rpr is None:
        rpr = OxmlElement("w:rPr")
        run._element.append(rpr)
    rfonts = rpr.rFonts
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    if font_name:
        for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            rfonts.set(qn(attr), font_name)


def write_cell(
    cell,
    text: str,
    *,
    bold: bool = False,
    color: RGBColor | None = None,
    font_name: str | None = None,
    font_size: Pt | None = None,
    space_after: Pt | None = None,
) -> None:
    text = text or ""
    lines = text.splitlines() or [""]
    cell.text = ""
    paragraph = cell.paragraphs[0]
    add_text_with_format(paragraph, lines[0], base_bold=bold)
    if space_after is not None:
        paragraph.paragraph_format.space_after = space_after
    for run in paragraph.runs:
        set_run_font(run, font_name, size=font_size, bold=None, color=color)
    for line in lines[1:]:
        p = cell.add_paragraph()
        add_text_with_format(p, line, base_bold=bold)
        for run in p.runs:
            set_run_font(run, font_name, size=font_size, bold=None, color=color)


def add_text_with_format(paragraph, text: str, *, base_bold: bool = False) -> None:
    """Render inline bold markers (**text**) into runs, optionally applying base bold."""
    tokens = re.split(r"(\*\*)", text)
    bold = False
    for token in tokens:
        if token == "**":
            bold = not bold
            continue
        if not token:
            continue
        run = paragraph.add_run(token)
        run.bold = bool(base_bold or bold)


def parse_markdown_lines(lines: List[str]) -> List[Dict[str, str | int]]:
    """Minimal Markdown parser for headings, bullets, and paragraphs.

    Supports line-wrapped bullets by treating indented non-empty lines that
    follow a bullet as a continuation of that bullet.
    """
    elements: List[Dict[str, str | int]] = []
    buffer: List[str] = []
    last_element: Dict[str, str | int] | None = None

    def flush_paragraph() -> None:
        nonlocal last_element
        if not buffer:
            return
        text = " ".join(buffer).strip()
        if text:
            para = {"type": "paragraph", "text": text}
            elements.append(para)
            last_element = para
        buffer.clear()

    idx = 0
    total = len(lines)
    while idx < total:
        raw = lines[idx]
        line = raw.rstrip("\n")
        stripped = line.strip()
        if not stripped:
            flush_paragraph()
            idx += 1
            continue

        # Table detection: header row with pipes followed by a separator row of dashes/colons.
        if "|" in line and idx + 1 < total:
            separator = lines[idx + 1].strip()
            if _looks_like_table_separator(separator):
                flush_paragraph()
                headers = _split_table_row(line)
                rows: List[List[str]] = []
                idx += 2
                while idx < total and "|" in lines[idx]:
                    rows.append(_split_table_row(lines[idx]))
                    idx += 1
                table = {"type": "table", "headers": headers, "rows": rows}
                elements.append(table)
                last_element = table
                continue

        heading_match = re.match(r"^(#{1,6})\s+(.*)", line)
        if heading_match:
            flush_paragraph()
            level = len(heading_match.group(1))
            heading = {"type": "heading", "level": level, "text": heading_match.group(2).strip()}
            elements.append(heading)
            last_element = heading
            idx += 1
            continue
        bullet_match = re.match(r"^(\s*)[-*]\s+(.*)", line)
        if bullet_match:
            flush_paragraph()
            indent = len(bullet_match.group(1))
            level = min(indent // 4, 2)
            bullet = {"type": "bullet", "level": level, "text": bullet_match.group(2).strip()}
            elements.append(bullet)
            last_element = bullet
            idx += 1
            continue

        # Continuation of the previous bullet (hard-wrapped line)
        indent_len = len(line) - len(line.lstrip(" "))
        if last_element and last_element.get("type") == "bullet" and indent_len > 0:
            last_element["text"] = f"{last_element['text']} {stripped}"
            idx += 1
            continue

        buffer.append(stripped)
        idx += 1
    flush_paragraph()
    return elements


def _looks_like_table_separator(line: str) -> bool:
    # Accept forms like | --- | --- | or ---|:---|---:
    if not line:
        return False
    cleaned = line.strip().strip("|")
    parts = [part.strip() for part in cleaned.split("|")]
    if not parts:
        return False
    return all(re.match(r"^:?-{2,}:?$", part) for part in parts if part)


def _split_table_row(line: str) -> List[str]:
    cleaned = line.strip().strip("|")
    cells = [cell.strip() for cell in cleaned.split("|")]
    return cells


def _clean_header_text(text: str) -> str:
    """Remove Markdown bold markers from header text."""
    return re.sub(r"\*\*", "", text).strip()


def render_table(doc: Document, headers: List[str], rows: List[List[str]]) -> None:
    clean_headers = [_clean_header_text(h) for h in headers]
    columns = max(len(clean_headers), *(len(r) for r in rows)) if rows else len(clean_headers)
    table = doc.add_table(rows=len(rows) + 1, cols=columns)
    configure_table(table)
    # Set simple column widths (~18 cm total spread across columns)
    total_cm = 18.0
    widths: List[float]
    # Prefer a wider Scenario and Discussers column when detected
    lower_headers = [h.lower() for h in clean_headers]
    if columns == 3 and lower_headers[:3] == ["scenario", "discussers", "decision maker"]:
        widths = [10.5, 4.5, 3.0]
    else:
        per_col = total_cm / columns if columns else total_cm
        widths = [per_col] * columns
    set_column_widths(table, widths)

    for idx, header in enumerate(clean_headers):
        cell = table.cell(0, idx)
        write_cell(
            cell,
            header,
            bold=False,
            color=RGBColor(255, 255, 255),
            font_name="Poppins",
            font_size=Pt(11),
        )
        shade_cell(cell, HEADER_FILL)
    for row_idx, row in enumerate(rows, start=1):
        for col_idx in range(columns):
            text = row[col_idx] if col_idx < len(row) else ""
            cell = table.cell(row_idx, col_idx)
            write_cell(cell, text)
            shade_value_cell(cell)
    apply_white_borders(table)


def export_markdown(input_path: Path, output_dir: Path) -> Path:
    lines = input_path.read_text(encoding="utf-8").splitlines()
    elements = parse_markdown_lines(lines)
    doc = Document()
    configure_fonts(doc)
    configure_margins(doc)

    title_added = False
    for el in elements:
        etype = el["type"]
        if etype == "heading":
            level = int(el["level"])
            # Map Markdown heading levels to docx heading levels (cap at 4)
            heading_level = max(1, min(level, 4))
            paragraph = doc.add_heading(str(el["text"]), level=heading_level)
            remove_paragraph_border(paragraph)
            continue
        if etype == "table":
            headers = [str(h) for h in el.get("headers", [])]
            rows = [[str(cell) for cell in row] for row in el.get("rows", [])]
            render_table(doc, headers, rows)
            continue
        if etype == "bullet":
            level = int(el["level"])
            style = "List Bullet"
            if level == 1:
                style = "List Bullet 2"
            elif level >= 2:
                style = "List Bullet 3"
            p = doc.add_paragraph(style=style)
            add_text_with_format(p, str(el["text"]))
            continue
        if etype == "paragraph":
            text = str(el["text"])
            if not title_added:
                title_match = re.match(r"^\*\*(.+?)\*\*$", text)
                if title_match:
                    paragraph = doc.add_heading(title_match.group(1), level=0)
                    remove_paragraph_border(paragraph)
                    title_added = True
                    continue
            p = doc.add_paragraph()
            add_text_with_format(p, text)
            continue
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"{input_path.stem}.docx"
    doc.save(output_path)
    return output_path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Export Markdown files to DOCX.")
    parser.add_argument("inputs", nargs="+", help="Path(s) to Markdown files")
    parser.add_argument("-o", "--output-dir", default="exports", help="Directory to write DOCX files")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    output_root = Path(args.output_dir)
    for input_file in args.inputs:
        path = Path(input_file)
        exported = export_markdown(path, output_root)
        print(f"Exported {path} -> {exported}")


if __name__ == "__main__":
    main()
