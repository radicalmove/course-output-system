#!/usr/bin/env python3
"""
Export project-scope YAML files to styled DOCX documents that match the UC template.

Usage
=====
python3 tools/export_scope_to_docx.py Additional_documents/CRJU101_MAOR108_Project_scope.yaml -o exports
"""

from __future__ import annotations

import argparse
from pathlib import Path
import re
from typing import Any, Dict, Iterable, List, Tuple

import yaml  # type: ignore
from docx import Document  # type: ignore
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import RGBColor, Cm, Pt

INTRO_PARAGRAPH = (
    "The purpose of this document is to gather key information about the course to be developed. "
    "Ensure:"
)

INTRO_BULLETS = [
    "key roles for the project are completed",
    "information on timing and resources required has been worked out before proceeding.",
]

BLUE_NOTE = "[DELETE everything in blue prior to finalisation]"

SECTION_METADATA = {
    "key_course_information": {
        "title": "Key course information",
        "description": (
            "General information required to understand the foundations of what the course is, "
            "and what it is trying to achieve."
        ),
        "completed_by": "Project Initiator/Co-ordinator",
    },
    "administrative_information": {
        "title": "Administrative information",
        "description": "Additional information related to the administration of the course.",
        "completed_by": "Project Initiator/Co-ordinator",
    },
    "project_personnel": {
        "title": "Project personnel",
        "description": "Key contacts and support roles involved in delivering the project.",
        "completed_by": "Instructional Design Team",
    },
    "scheduling_and_resource_estimates": {
        "title": "Scheduling and resource estimates",
        "description": "Initial estimates that help scope the ID/SME effort required.",
        "completed_by": "Instructional Designer",
    },
    "content_development_requirements": {
        "title": "Content development requirements",
        "description": "High-level expectations about content, media, and supporting material.",
        "completed_by": "Instructional Designer",
    },
    "course_maintenance_requirements": {
        "title": "Course maintenance requirements",
        "description": "Information about how and when course updates are expected to occur.",
        "completed_by": "Instructional Designer",
    },
}

HEADER_FILL = "C33927"
LABEL_FILL = "C7C7C7"
VALUE_FILL = "F2F2F2"
HEADING_STYLES = ("Heading 2", "Heading 3", "Heading 4")
MARGIN_CM = 1.44
BLACK = RGBColor(0, 0, 0)
BORDER_STYLE = {"val": "single", "sz": "12", "color": "FFFFFF"}
DEFAULT_PROPER_NOUNS = [
    "UC",
    "UC Online",
    "University of Canterbury",
    "Criminal Justice",
    "Treaty of Waitangi",
    "Tikanga Māori",
    "Aotearoa",
    "Māori",
    "Kaiārahi",
]


def load_yaml(path: Path) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return yaml.safe_load(handle) or {}


def format_label(label: str) -> str:
    special = {
        "sme": "SME",
        "id": "ID",
        "uc": "UC",
        "nzqa": "NZQA",
        "emp": "EMP",
        "hof": "HoF",
        "hos": "HoS",
    }
    clean = label.replace("-", " ").replace("_", " ").split()
    words = []
    for part in clean:
        lower = part.lower()
        words.append(special.get(lower, part.capitalize()))
    return " ".join(words)


def format_value(value: Any) -> str:
    if value in (None, ""):
        return ""
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        parts = []
        for item in value:
            if isinstance(item, dict):
                inner = [f"{format_label(str(k))}: {format_value(v)}" for k, v in item.items() if format_value(v)]
                if inner:
                    parts.append("; ".join(inner))
            else:
                parts.append(str(item))
        return "\n".join(parts)
    if isinstance(value, dict):
        lines = []
        for key, val in value.items():
            formatted = format_value(val)
            if formatted:
                lines.append(f"{format_label(str(key))}: {formatted}")
        return "\n".join(lines)
    return str(value)


def dict_entries(block: Dict[str, Any]) -> List[Tuple[str, str]]:
    entries: List[Tuple[str, str]] = []
    for key, val in block.items():
        formatted = format_value(val)
        if formatted:
            entries.append((format_label(str(key)), formatted))
    return entries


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
    run = paragraph.add_run(lines[0])
    run.bold = bold
    set_run_font(run, font_name, size=font_size, bold=None, color=color)
    if space_after is not None:
        paragraph.paragraph_format.space_after = space_after
    for line in lines[1:]:
        p = cell.add_paragraph()
        run = p.add_run(line)
        run.bold = bold
        set_run_font(run, font_name, size=font_size, bold=None, color=color)


def add_intro(doc: Document, scope: Dict[str, Any], proper_nouns: Dict[str, str]) -> None:
    title = scope.get("title") or "[Course code – course name]"
    title_para = doc.add_heading(sentence_case_heading(title, proper_nouns), level=0)
    style_title_paragraph(title_para)
    remove_paragraph_border(title_para)
    heading = doc.add_heading(sentence_case_heading("Course Project Scope", proper_nouns), level=1)
    style_heading_paragraph(heading, level=1)
    doc.add_paragraph(INTRO_PARAGRAPH)
    for bullet in INTRO_BULLETS:
        doc.add_paragraph(bullet, style="List Bullet")
    classification = scope.get("classification")
    developed_by = scope.get("developed_by")
    if classification:
        doc.add_paragraph(f"Classification: {classification}")
    if developed_by:
        doc.add_paragraph(f"Developed by: {developed_by}")


def add_signoff_table(
    doc: Document, items: Iterable[Dict[str, Any]], proper_nouns: Dict[str, str]
) -> None:
    entries = list(items or [])
    if not entries:
        return
    add_sentence_heading(doc, "Project Scope Sign-off", 1, proper_nouns)
    doc.add_paragraph(
        "Enter your name and date to indicate you have read and approve it to continue. "
        "Comments may be added to the document for specific issues or concerns that may be raised. "
        "The SME provides an initial sign off but should also review at the end after all feedback "
        "has been sought and potentially changes have been made."
    )
    table = doc.add_table(rows=len(entries) + 1, cols=3)
    configure_table(table)
    headers = ["Item", "Description", "Reviewed by"]
    for idx, title in enumerate(headers):
        cell = table.cell(0, idx)
        write_cell(
            cell,
            title,
            bold=False,
            color=RGBColor(255, 255, 255),
            font_name="Poppins",
            font_size=Pt(11),
            space_after=Pt(4),
        )
        shade_cell(cell, HEADER_FILL)
    for row_idx, entry in enumerate(entries, start=1):
        label = entry.get("item", "Signatory")
        description = entry.get("description", "")
        reviewed = entry.get("reviewed_by", "")
        write_cell(table.cell(row_idx, 0), label, bold=True)
        shade_cell(table.cell(row_idx, 0), LABEL_FILL)
        write_cell(table.cell(row_idx, 1), description)
        shade_value_cell(table.cell(row_idx, 1))
        write_cell(table.cell(row_idx, 2), reviewed)
        shade_value_cell(table.cell(row_idx, 2))
    apply_white_borders(table)


def add_table_section(
    doc: Document, section_key: str, data: Dict[str, Any], proper_nouns: Dict[str, str]
) -> None:
    if not data:
        return
    meta = SECTION_METADATA.get(section_key, {})
    title = sentence_case_heading(meta.get("title", format_label(section_key)), proper_nouns)
    add_sentence_heading(doc, title, 1, proper_nouns)
    description = meta.get("description")
    if description:
        doc.add_paragraph(description)
    completed_by = meta.get("completed_by")
    if completed_by:
        para = doc.add_paragraph()
        run = para.add_run("To be initially completed by: ")
        run.bold = True
        para.add_run(completed_by)

    entries = dict_entries(data)
    if not entries:
        return
    table = doc.add_table(rows=len(entries) + 1, cols=2)
    configure_table(table)
    header_titles = [meta.get("label_header", "Attribute"), meta.get("value_header", "Description")]
    for idx, title_text in enumerate(header_titles):
        cell = table.cell(0, idx)
        write_cell(
            cell,
            title_text,
            bold=False,
            color=RGBColor(255, 255, 255),
            font_name="Poppins",
            font_size=Pt(11),
            space_after=Pt(4),
        )
        shade_cell(cell, HEADER_FILL)

    for row_idx, (label, value) in enumerate(entries, start=1):
        left = table.cell(row_idx, 0)
        write_cell(left, label, bold=True)
        shade_cell(left, LABEL_FILL)
        right = table.cell(row_idx, 1)
        write_cell(right, value)
        shade_value_cell(right)
    apply_white_borders(table)


def add_risk_section(
    doc: Document, risks: Iterable[Dict[str, Any]], proper_nouns: Dict[str, str]
) -> None:
    items = list(risks or [])
    if not items:
        return
    add_sentence_heading(doc, "Risks and mitigation", 1, proper_nouns)
    table = doc.add_table(rows=len(items) + 1, cols=2)
    configure_table(table)
    for idx, header in enumerate(["Risk", "Mitigation"]):
        cell = table.cell(0, idx)
        write_cell(
            cell,
            header,
            bold=False,
            color=RGBColor(255, 255, 255),
            font_name="Poppins",
            font_size=Pt(11),
            space_after=Pt(4),
        )
        shade_cell(cell, HEADER_FILL)

    for row_idx, entry in enumerate(items, start=1):
        risk = entry.get("risk", "")
        mitigation = entry.get("mitigation", "")
        left = table.cell(row_idx, 0)
        write_cell(left, risk, bold=True)
        shade_cell(left, LABEL_FILL)
        right = table.cell(row_idx, 1)
        write_cell(right, mitigation)
        shade_value_cell(right)
    apply_white_borders(table)


def build_document(scope: Dict[str, Any]) -> Document:
    doc = Document()
    configure_fonts(doc)
    configure_margins(doc)
    proper_nouns = collect_proper_nouns(scope)
    add_intro(doc, scope, proper_nouns)
    add_signoff_table(doc, scope.get("signoff"), proper_nouns)
    for key in (
        "key_course_information",
        "administrative_information",
        "project_personnel",
        "scheduling_and_resource_estimates",
    ):
        add_table_section(doc, key, scope.get(key) or {}, proper_nouns)
    add_risk_section(doc, scope.get("risks_and_mitigation"), proper_nouns)
    for key in ("content_development_requirements", "course_maintenance_requirements"):
        add_table_section(doc, key, scope.get(key) or {}, proper_nouns)
    return doc


def build_modern_document(data: Dict[str, Any]) -> Document:
    doc = Document()
    configure_fonts(doc)
    configure_margins(doc)
    proper_nouns = collect_proper_nouns(data)
    add_modern_intro(doc, data, proper_nouns)
    add_modern_scope_section(doc, data.get("scope"), proper_nouns)
    add_courses_section(doc, data.get("courses"), proper_nouns)
    add_task_detail_section(doc, data.get("task_detail"), proper_nouns)
    add_weekly_workload_section(doc, data.get("weekly_workload_plan"), proper_nouns)
    add_resource_summary_section(doc, data.get("resource_summary"), proper_nouns)
    add_sme_involvement_section(doc, data.get("sme_involvement"), proper_nouns)
    add_modern_risks_section(doc, data.get("risks"), proper_nouns)
    add_deliverables_section(doc, data.get("deliverables"), proper_nouns)
    return doc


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


def add_sentence_heading(doc: Document, text: str, level: int, proper_nouns: Dict[str, str]):
    paragraph = doc.add_heading(sentence_case_heading(text, proper_nouns), level=level)
    style_heading_paragraph(paragraph, level=level)
    return paragraph


def add_modern_intro(doc: Document, data: Dict[str, Any], proper_nouns: Dict[str, str]) -> None:
    project = data.get("project") or {}
    title = project.get("title") or data.get("title") or "[Project title]"
    title_para = doc.add_heading(sentence_case_heading(title, proper_nouns), level=0)
    style_title_paragraph(title_para)
    remove_paragraph_border(title_para)
    add_sentence_heading(doc, "Course project scope", 1, proper_nouns)
    doc.add_paragraph(INTRO_PARAGRAPH)
    for bullet in INTRO_BULLETS:
        doc.add_paragraph(bullet, style="List Bullet")
    purpose = project.get("purpose")
    if purpose:
        doc.add_paragraph(purpose)


def add_modern_scope_section(doc: Document, scope_block: Any, proper_nouns: Dict[str, str]) -> None:
    if not isinstance(scope_block, dict):
        return
    add_sentence_heading(doc, "Scope summary", 1, proper_nouns)
    included = _as_string_list(scope_block.get("included"))
    excluded = _as_string_list(scope_block.get("excluded"))
    if included:
        para = doc.add_paragraph()
        run = para.add_run("Included work:")
        run.bold = True
        for item in included:
            doc.add_paragraph(item, style="List Bullet")
    if excluded:
        para = doc.add_paragraph()
        run = para.add_run("Out of scope:")
        run.bold = True
        for item in excluded:
            doc.add_paragraph(item, style="List Bullet")


def add_courses_section(doc: Document, courses: Any, proper_nouns: Dict[str, str]) -> None:
    items = [item for item in (courses or []) if isinstance(item, dict)]
    if not items:
        return
    add_sentence_heading(doc, "Course breakdown", 1, proper_nouns)
    table = doc.add_table(rows=len(items) + 1, cols=4)
    configure_table(table)
    set_column_widths(table, [4.5, 2.5, 2.5, 7.5])
    headers = ["Course", "Current modules", "Target modules", "Notes"]
    for idx, header in enumerate(headers):
        cell = table.cell(0, idx)
        write_cell(
            cell,
            header,
            bold=False,
            color=RGBColor(255, 255, 255),
            font_name="Poppins",
            font_size=Pt(11),
            space_after=Pt(4),
        )
        shade_cell(cell, HEADER_FILL)
    for row_idx, entry in enumerate(items, start=1):
        code = entry.get("code", "")
        current_modules = entry.get("current_modules", "")
        target_modules = entry.get("target_modules", "")
        reason = (
            entry.get("reason_for_hours")
            or entry.get("reason_for_lower_hours")
            or entry.get("reason_for_higher_hours")
            or ""
        )
        write_cell(table.cell(row_idx, 0), str(code), bold=True)
        shade_cell(table.cell(row_idx, 0), LABEL_FILL)
        c1 = table.cell(row_idx, 1)
        write_cell(c1, str(current_modules))
        shade_value_cell(c1)
        c2 = table.cell(row_idx, 2)
        write_cell(c2, str(target_modules))
        shade_value_cell(c2)
        c3 = table.cell(row_idx, 3)
        write_cell(c3, reason)
        shade_value_cell(c3)
    apply_white_borders(table)


def add_task_detail_section(doc: Document, tasks: Any, proper_nouns: Dict[str, str]) -> None:
    items = [item for item in (tasks or []) if isinstance(item, dict)]
    if not items:
        return
    add_sentence_heading(doc, "Task detail", 1, proper_nouns)
    table = doc.add_table(rows=len(items) + 1, cols=4)
    configure_table(table)
    set_column_widths(table, [6, 2.5, 2.5, 6])
    headers = ["Task", "CRJU101 hours", "MAOR108 hours", "Notes"]
    for idx, header in enumerate(headers):
        cell = table.cell(0, idx)
        write_cell(
            cell,
            header,
            bold=False,
            color=RGBColor(255, 255, 255),
            font_name="Poppins",
            font_size=Pt(11),
            space_after=Pt(4),
        )
        shade_cell(cell, HEADER_FILL)
    for row_idx, entry in enumerate(items, start=1):
        label = entry.get("name") or entry.get("id") or "Task"
        if entry.get("id"):
            label = f"{entry['id']}: {label}"
        notes_parts = []
        if entry.get("description"):
            notes_parts.append(entry["description"])
        if entry.get("justification"):
            notes_parts.append(f"Justification: {entry['justification']}")
        notes = "\n\n".join(notes_parts)
        write_cell(table.cell(row_idx, 0), label, bold=True)
        shade_cell(table.cell(row_idx, 0), LABEL_FILL)
        c1 = table.cell(row_idx, 1)
        write_cell(c1, str(entry.get("hours_crju101") or entry.get("crju101_hours", "")))
        shade_value_cell(c1)
        c2 = table.cell(row_idx, 2)
        write_cell(c2, str(entry.get("hours_maor108") or entry.get("maor108_hours", "")))
        shade_value_cell(c2)
        c3 = table.cell(row_idx, 3)
        write_cell(c3, notes)
        shade_value_cell(c3)
    apply_white_borders(table)


def add_weekly_workload_section(doc: Document, plan: Any, proper_nouns: Dict[str, str]) -> None:
    weeks = [item for item in (plan or []) if isinstance(item, dict)]
    if not weeks:
        return
    add_sentence_heading(doc, "Weekly workload plan", 1, proper_nouns)
    columns = ["Week", "Dates", "Focus", "Hours", "Tasks", "Rationale"]
    table = doc.add_table(rows=len(weeks) + 1, cols=len(columns))
    configure_table(table)
    set_column_widths(table, [2.5, 3.5, 4.5, 2, 6, 5])
    for idx, header in enumerate(columns):
        cell = table.cell(0, idx)
        write_cell(
            cell,
            header,
            bold=False,
            color=RGBColor(255, 255, 255),
            font_name="Poppins",
            font_size=Pt(11),
            space_after=Pt(4),
        )
        shade_cell(cell, HEADER_FILL)
    for row_idx, week in enumerate(weeks, start=1):
        values = [
            week.get("week", ""),
            week.get("dates", ""),
            week.get("focus", ""),
            week.get("hours", ""),
            "\n".join(str(task) for task in week.get("tasks", []) if task),
            week.get("rationale", ""),
        ]
        for col_idx, value in enumerate(values):
            cell = table.cell(row_idx, col_idx)
            if col_idx == 0:
                write_cell(cell, value, bold=True)
                shade_cell(cell, LABEL_FILL)
            else:
                write_cell(cell, value)
                shade_value_cell(cell)
    apply_white_borders(table)


def add_resource_summary_section(doc: Document, summary: Any, proper_nouns: Dict[str, str]) -> None:
    if not isinstance(summary, dict):
        return
    entries: List[Tuple[str, str]] = []
    instructional = summary.get("instructional_design")
    if isinstance(instructional, dict):
        for label, key in (
            ("CRJU101 total hours", "crju101_total_hours"),
            ("MAOR108 total hours", "maor108_total_hours"),
            ("Combined total hours", "combined_total_hours"),
        ):
            value = instructional.get(key)
            if value:
                entries.append((label, str(value)))
    reason = summary.get("reason_for_difference")
    if reason:
        entries.append(("Reason for difference", str(reason)))
    if not entries:
        return
    add_sentence_heading(doc, "Resource summary", 1, proper_nouns)
    table = doc.add_table(rows=len(entries) + 1, cols=2)
    configure_table(table)
    headers = ["Attribute", "Description"]
    for idx, header in enumerate(headers):
        cell = table.cell(0, idx)
        write_cell(
            cell,
            header,
            bold=False,
            color=RGBColor(255, 255, 255),
            font_name="Poppins",
            font_size=Pt(11),
            space_after=Pt(4),
        )
        shade_cell(cell, HEADER_FILL)
    for row_idx, (label, value) in enumerate(entries, start=1):
        left = table.cell(row_idx, 0)
        write_cell(left, label, bold=True)
        shade_cell(left, LABEL_FILL)
        right = table.cell(row_idx, 1)
        write_cell(right, value)
        shade_value_cell(right)
    apply_white_borders(table)


def add_sme_involvement_section(doc: Document, info: Any, proper_nouns: Dict[str, str]) -> None:
    if not isinstance(info, dict):
        return
    entries = []
    for label, key in (
        ("Expected level", "expected"),
        ("Estimated hours", "estimated_hours"),
        ("Justification", "justification"),
    ):
        value = info.get(key)
        if value:
            entries.append((label, str(value)))
    if not entries:
        return
    add_sentence_heading(doc, "SME involvement", 1, proper_nouns)
    table = doc.add_table(rows=len(entries) + 1, cols=2)
    configure_table(table)
    headers = ["Attribute", "Description"]
    for idx, header in enumerate(headers):
        cell = table.cell(0, idx)
        write_cell(
            cell,
            header,
            bold=False,
            color=RGBColor(255, 255, 255),
            font_name="Poppins",
            font_size=Pt(11),
            space_after=Pt(4),
        )
        shade_cell(cell, HEADER_FILL)
    for row_idx, (label, value) in enumerate(entries, start=1):
        left = table.cell(row_idx, 0)
        write_cell(left, label, bold=True)
        shade_cell(left, LABEL_FILL)
        right = table.cell(row_idx, 1)
        write_cell(right, value)
        shade_value_cell(right)


def add_modern_risks_section(doc: Document, risks: Any, proper_nouns: Dict[str, str]) -> None:
    items = []
    for entry in risks or []:
        if isinstance(entry, dict):
            items.append({"risk": entry.get("name", ""), "mitigation": entry.get("explanation", "")})
    if not items:
        return
    add_risk_section(doc, items, proper_nouns)


def add_deliverables_section(doc: Document, deliverables: Any, proper_nouns: Dict[str, str]) -> None:
    items = _as_string_list(deliverables)
    if not items:
        return
    add_sentence_heading(doc, "Deliverables", 1, proper_nouns)
    for item in items:
        doc.add_paragraph(item, style="List Bullet")


def style_title_paragraph(paragraph) -> None:
    for run in paragraph.runs:
        set_run_font(run, "Poppins", size=Pt(20), bold=True)
    remove_paragraph_border(paragraph)


def style_heading_paragraph(paragraph, *, level: int) -> None:
    size = Pt(14) if level == 1 else None
    bold = True if level == 1 else None
    for run in paragraph.runs:
        set_run_font(run, "Poppins", size=size, bold=bold)
    remove_paragraph_border(paragraph)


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


def looks_like_modern_scope(data: Dict[str, Any]) -> bool:
    project = data.get("project")
    scope = data.get("scope")
    return isinstance(project, dict) and isinstance(scope, dict)


def collect_proper_nouns(scope: Dict[str, Any]) -> Dict[str, str]:
    phrases: List[str] = list(DEFAULT_PROPER_NOUNS)
    for key in ("heading_proper_nouns", "proper_nouns"):
        phrases.extend(_as_string_list(scope.get(key)))
    render_hints = scope.get("render_hints")
    if isinstance(render_hints, dict):
        phrases.extend(_as_string_list(render_hints.get("heading_proper_nouns")))
    mapping: Dict[str, str] = {}
    for phrase in phrases:
        if phrase:
            mapping[phrase.lower()] = phrase
    return mapping


def sentence_case_heading(text: str, proper_nouns: Dict[str, str]) -> str:
    if not text:
        return ""
    stripped = text.strip()
    if not stripped:
        return text
    lowered = stripped.lower()
    first_alpha = next((idx for idx, char in enumerate(lowered) if char.isalpha()), None)
    if first_alpha is not None:
        lowered = (
            lowered[:first_alpha]
            + lowered[first_alpha].upper()
            + lowered[first_alpha + 1 :]
        )
    replacements = dict(proper_nouns)
    replacements.update(heading_specific_proper_nouns(stripped))
    for key, value in sorted(replacements.items(), key=lambda item: len(item[0]), reverse=True):
        pattern = re.compile(rf"(?<!\w){re.escape(key)}(?!\w)", flags=re.IGNORECASE)
        lowered = pattern.sub(value, lowered)
    return lowered


def heading_specific_proper_nouns(text: str) -> Dict[str, str]:
    mapping: Dict[str, str] = {}
    for token in re.findall(r"\b[\w&]+\b", text):
        if any(char.isdigit() for char in token):
            mapping[token.lower()] = token
            continue
        uppercase_count = sum(1 for char in token if char.isupper())
        if uppercase_count > 1:
            mapping[token.lower()] = token
    return mapping


def _as_string_list(value: Any) -> List[str]:
    if isinstance(value, list):
        return [str(item) for item in value if item not in ("", None)]
    return []


def export_scope_file(input_path: Path, output_dir: Path) -> Path:
    data = load_yaml(input_path)
    scope = data.get("project_scope")
    if isinstance(scope, dict):
        doc = build_document(scope)
    elif looks_like_modern_scope(data):
        doc = build_modern_document(data)
    else:
        raise ValueError(f"{input_path} does not contain a project_scope block")
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"{input_path.stem}.docx"
    doc.save(output_path)
    return output_path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Export project scope YAML files to DOCX.")
    parser.add_argument("inputs", nargs="+", help="Path(s) to project scope YAML files")
    parser.add_argument("-o", "--output-dir", default="exports", help="Directory to write DOCX files")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    output_root = Path(args.output_dir)
    for input_file in args.inputs:
        path = Path(input_file)
        exported = export_scope_file(path, output_root)
        print(f"Exported {path} -> {exported}")


if __name__ == "__main__":
    main()
