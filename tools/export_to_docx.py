#!/usr/bin/env python3
"""
Export CRJU150 module YAML files to .docx with Heading styles.

Requirements (install in your environment):
  pip install pyyaml python-docx

Usage:
  python tools/export_to_docx.py CRJU150_Module_8_Output.yaml CRJU150_Module_9_Output.yaml -o exports

This script follows the formatting conventions supplied by the SME:
  - H1: "<Course Code> — Module <number>: <title>"
  - H2/H3/H4 for sections, topics, lessons, and sub-sections
  - Bulleted/numbered lists for activities
  - Preserves verbatim text (including macrons and punctuation)
"""

import argparse
import os
from typing import Any, Dict, List, Optional

import yaml  # type: ignore
import re
from docx import Document  # type: ignore
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_BREAK


def add_heading(doc: Document, text: str, level: int):
    return doc.add_heading(text, level=level)


def add_para(doc: Document, text: str, italic: bool = False, bold: bool = False, size_pt: int | None = None, font_name: str | None = None) -> None:
    # Normalise punctuation: replace spaced hyphens with commas
    norm = re.sub(r"\s-\s", ", ", text)
    p = doc.add_paragraph()
    run = p.add_run(norm)
    run.italic = italic
    run.bold = bold
    if size_pt is not None:
        run.font.size = Pt(size_pt)
    if font_name is not None:
        run.font.name = font_name


def _is_lms_activity_lesson(item: Dict[str, Any]) -> bool:
    """Heuristic: treat lessons with certain titles as LMS activities.
    Looks for 'Major activity' marker or platform cues (AISLA, Moodle, H5P).
    """
    title = str(item.get("lesson_title", "")).lower()
    cues = ("major activity", "aisla:", "moodle", "h5p")
    return any(c in title for c in cues)


def _clean_lms_title(title: str) -> str:
    """Remove '(Major activity)' or similar markers from display titles."""
    return re.sub(r"\s*\(.*?major activity.*?\)", "", title, flags=re.IGNORECASE)


def to_sentence_case(text: str) -> str:
    if not text:
        return text
    # Lowercase all, then restore known proper nouns to preserve their capitalisation
    t = text.lower()
    proper_nouns = {
        "aotearoa": "Aotearoa",
        "new zealand": "New Zealand",
    }
    for key, value in proper_nouns.items():
        t = t.replace(key, value)
    return t[0].upper() + t[1:]


def add_bullets(doc: Document, items: List[str]) -> None:
    for it in items:
        norm = re.sub(r"\s-\s", ", ", it)
        doc.add_paragraph(norm, style="List Bullet")


def add_numbered(doc: Document, items: List[str]) -> None:
    for it in items:
        norm = re.sub(r"\s-\s", ", ", it)
        doc.add_paragraph(norm, style="List Number")


def bullet_pair(doc: Document, front: str, back: str) -> None:
    f_norm = re.sub(r"\s-\s", ", ", front)
    b_norm = re.sub(r"\s-\s", ", ", back)
    doc.add_paragraph(f"Front: {f_norm}", style="List Bullet")
    doc.add_paragraph(f"Back: {b_norm}", style="List Bullet 2")


def render_assessments(doc: Document, assessments: List[Dict[str, Any]]) -> None:
    for a in assessments:
        name = a.get("name", "Assessment")
        notes = a.get("notes", "")
        p = doc.add_paragraph(style="List Bullet")
        run = p.add_run(f"{name} — ")
        run.bold = True
        p.add_run(str(notes))


def render_content_blocks(doc: Document, blocks: List[Dict[str, Any]]) -> None:
    for b in blocks:
        btype = b.get("type")
        if btype == "subheading":
            add_heading(doc, b.get("text", ""), level=4)
        elif btype == "paragraph":
            add_para(doc, b.get("text", ""))
        else:
            # Unknown block: render text if present
            t = b.get("text")
            if t:
                add_para(doc, t)


def render_reading_block(doc: Document, r: Dict[str, Any]) -> None:
    label = (r.get("label") or "").strip().lower()
    if label.startswith("required"):
        heading = "Required reading"
    elif label.startswith("optional"):
        heading = "Optional reading"
    else:
        heading = "Reading"
    add_heading(doc, heading, level=4)
    citation = r.get("citation")
    if citation:
        add_para(doc, str(citation))
    instr = r.get("learner_instructions") or []
    if instr:
        add_bullets(doc, [str(x) for x in instr])


def render_rise_activities(doc: Document, acts: List[Dict[str, Any]]) -> None:
    add_heading(doc, "Rise activities", level=4)
    for a in acts:
        atype = a.get("type")
        # Add explicit activity type label before rendering
        type_labels = {
            "accordion": "Accordion",
            "reflection_block": "Reflection",
            "flip_cards": "Flip cards",
            "process_block": "Process",
            "timeline": "Timeline",
            "matching_activity": "Matching",
            "sorting_activity": "Sorting",
            "drag_and_drop": "Drag and drop",
            "checklist": "Checklist",
            "scenario_block": "Scenario",
            "knowledge_check": "Knowledge check",
            "knowledge_check_true_false": "True/False check",
        }
        label = type_labels.get(atype, f"Activity: {atype}")
        add_para(doc, label, bold=True)
        if atype == "accordion":
            panels = a.get("panels", [])
            for p in panels:
                title = p.get("title", "Panel")
                content = p.get("content") or p.get("content_source") or ""
                para = doc.add_paragraph(style="List Bullet")
                run = para.add_run(title)
                run.bold = True
                if content:
                    add_para(doc, content)
        elif atype == "reflection_block":
            prompt = a.get("prompt", "")
            graded = a.get("graded")
            if prompt:
                add_para(doc, prompt)
            if graded:
                add_para(doc, "(graded)", italic=True)
        elif atype == "flip_cards":
            cards = a.get("cards") or []
            for c in cards:
                bullet_pair(doc, c.get("front", ""), c.get("back", ""))
        elif atype in ("process_block", "timeline"):
            title = a.get("title") or a.get("description")
            if title:
                add_para(doc, title, bold=True)
            steps = a.get("steps") or []
            add_numbered(doc, steps)
        elif atype in ("matching_activity", "sorting_activity", "drag_and_drop", "checklist"):
            items = []
            if a.get("pairs"):
                for pair in a["pairs"]:
                    term = pair.get("term", "")
                    phrase = pair.get("phrase", "")
                    items.append(f"{term} — {phrase}")
            elif a.get("items"):
                items = [str(x) if isinstance(x, str) else str(x.get("label", "")) for x in a["items"]]
            else:
                items = []

            # For reading checklists, label as Required/Optional/Reading instead of "Checklist"
            if atype == "checklist":
                title = (a.get("title") or "").strip()
                t_lower = title.lower()
                if t_lower.startswith("required reading"):
                    add_para(doc, "Required reading", bold=True)
                elif t_lower.startswith("optional reading"):
                    add_para(doc, "Optional reading", bold=True)
                elif t_lower.startswith("reading") or t_lower.startswith("readings"):
                    add_para(doc, "Reading", bold=True)
                elif title:
                    # Fall back to the provided title if present
                    add_para(doc, title, bold=True)
                else:
                    add_para(doc, "Checklist", bold=True)

            if items:
                add_bullets(doc, items)
        elif atype == "scenario_block":
            prompt = a.get("prompt", "")
            graded = a.get("graded") or a.get("graded:")
            if prompt:
                add_para(doc, prompt)
            if graded:
                add_para(doc, "(graded)", italic=True)
        elif atype in ("knowledge_check", "knowledge_check_true_false"):
            items = a.get("items", [])
            for it in items:
                q = it.get("prompt", "")
                ans = it.get("correct_answer", "")
                doc.add_paragraph(f"Q: {q}", style="List Bullet")
                doc.add_paragraph(f"A: {ans}", style="List Bullet 2")
        else:
            # Fallback
            add_para(doc, f"[Activity: {atype}]")


def _parse_lesson_seq(lesson_id: str) -> Optional[int]:
    try:
        parts = lesson_id.split(".")
        if len(parts) >= 3:
            return int(parts[2])
    except Exception:
        return None
    return None


def render_topic(doc: Document, topic: Dict[str, Any]) -> None:
    code = topic.get("topic_code", "")
    title = topic.get("topic_title", "")
    p_topic = add_heading(doc, f"Topic {code}: {title}", level=2)
    # Make topic headings slightly larger and black to stand out
    try:
        r = p_topic.runs[0]
        r.font.size = Pt(16)
        r.font.name = doc.styles["Normal"].font.name
        r.font.color.rgb = RGBColor(0, 0, 0)
    except Exception:
        pass

    lessons = topic.get("lessons", [])

    # Determine next numeric sequence for this topic's lesson IDs
    base_prefix = code  # e.g., '8.1'
    max_seq = 0
    for it in lessons:
        if "lesson_id" in it:
            seq = _parse_lesson_seq(str(it.get("lesson_id")))
            if seq and seq > max_seq:
                max_seq = seq

    def next_numeric_id() -> str:
        nonlocal max_seq
        max_seq += 1
        return f"{base_prefix}.{max_seq}"

    for item in lessons:
        if "lesson_id" in item:
            lid = item.get("lesson_id")
            ltitle = item.get("lesson_title", "Lesson")
            minutes = item.get("minutes_for_learners")
            is_lms = _is_lms_activity_lesson(item)
            display_title = _clean_lms_title(ltitle) if is_lms else ltitle
            heading_text = f"Lesson {lid}: {display_title} ({minutes} min)"
            if is_lms:
                heading_text = f"LMS Activity {lid}: {display_title} ({minutes} min)"
            p_lesson = add_heading(doc, heading_text, level=3)
            # Lessons: medium grey; LMS activities: accent colour
            try:
                r = p_lesson.runs[0]
                r.font.size = Pt(14)
                r.font.name = doc.styles["Normal"].font.name
                if is_lms:
                    r.font.color.rgb = RGBColor(0, 128, 0)  # green accent for LMS activities
                else:
                    r.font.color.rgb = RGBColor(68, 68, 68)
            except Exception:
                pass
            notes = item.get("notes")
            if notes:
                add_heading(doc, "Notes", level=4)
                add_bullets(doc, [str(n) for n in notes])
            blocks = item.get("content_blocks", [])
            # Only add a generic "Content" heading if there are no explicit subheadings
            has_subheadings = any((isinstance(b, dict) and b.get("type") == "subheading") for b in blocks)
            if not has_subheadings and blocks:
                add_heading(doc, "Content", level=4)
            render_content_blocks(doc, blocks)
            # Render lesson-specific readings (non-Rise), if present
            reading = item.get("reading")
            readings = item.get("readings")
            if isinstance(reading, dict):
                render_reading_block(doc, reading)
            if isinstance(readings, list):
                for r in readings:
                    if isinstance(r, dict):
                        render_reading_block(doc, r)

            # Add a short connective line before activities to improve flow
            if item.get("rise_activities"):
                add_para(doc, "The activities below reinforce and apply the content.")
                render_rise_activities(doc, item["rise_activities"])
            # Optional per-lesson placeholder
            if item.get("lesson_summary"):
                add_heading(doc, "Lesson summary", level=4)
                add_para(doc, str(item.get("lesson_summary")))
        elif "lms_activity_id" in item:
            # Treat LMS activities as regular lessons with next numeric ID
            aid_numeric = item.get("lms_activity_id")
            gen_id = next_numeric_id()
            atitle = item.get("lms_activity_title", "Activity")
            minutes = item.get("minutes_for_learners")
            display_title = _clean_lms_title(atitle)
            p_lesson = add_heading(doc, f"LMS Activity {gen_id}: {display_title} ({minutes} min)", level=3)
            try:
                r = p_lesson.runs[0]
                r.font.size = Pt(14)
                r.font.name = doc.styles["Normal"].font.name
                r.font.color.rgb = RGBColor(0, 128, 0)
            except Exception:
                pass
            notes = item.get("notes") or []
            if notes:
                add_heading(doc, "Notes", level=4)
                add_bullets(doc, [str(n) for n in notes])

    # Topic summary and key takeaways
    if topic.get("topic_summary"):
        ts = topic["topic_summary"]
        ts_min = ts.get("minutes_for_learners")
        add_heading(doc, f"Topic Summary ({ts_min} min)", level=4)
        add_heading(doc, ts.get("heading", "Summary"), level=4)
        if topic.get("summary_text"):
            add_para(doc, topic["summary_text"]) 
    if topic.get("key_takeaways"):
        add_heading(doc, "Key takeaways", level=4)
        add_bullets(doc, [str(x) for x in topic["key_takeaways"]])


def configure_document_style(doc: Document, font_name: str, base_size_pt: int, margins_in: float) -> None:
    # Margins
    for section in doc.sections:
        section.top_margin = Inches(margins_in)
        section.bottom_margin = Inches(margins_in)
        section.left_margin = Inches(margins_in)
        section.right_margin = Inches(margins_in)

    # Base font
    try:
        normal = doc.styles["Normal"].font
        normal.name = font_name
        normal.size = Pt(base_size_pt)
    except Exception:
        pass

    # Headings
    # Set heading sizes for subheadings at 14pt; H1 at 18pt
    heading_sizes = {
        "Heading 1": 18,
        "Heading 2": 14,
        "Heading 3": 14,
        "Heading 4": 14,
    }
    for style_name, size in heading_sizes.items():
        try:
            st = doc.styles[style_name].font
            st.name = font_name
            st.size = Pt(size)
        except Exception:
            continue

    # Lists inherit from Normal in most templates; set directly if present
    for list_style in ("List Paragraph", "List Bullet", "List Bullet 2", "List Bullet 3", "List Number", "List Number 2"):
        try:
            lst = doc.styles[list_style].font
            lst.name = font_name
            lst.size = Pt(base_size_pt)
        except Exception:
            continue


def export_yaml_to_docx(
    yaml_path: str,
    out_dir: str,
    *,
    font_name: str = "Open Sans",
    base_size_pt: int = 12,
    margins_in: float = 0.5,
) -> str:
    with open(yaml_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    module = data.get("module", {})
    course_code = data.get("course_code", "")
    number = module.get("number", "")
    title = module.get("title", "")

    doc = Document()

    # Apply global style first
    configure_document_style(doc, font_name=font_name, base_size_pt=base_size_pt, margins_in=margins_in)

    # Custom title block (Open Sans everywhere) with sentence case + bold
    add_para(doc, "UCO: Module content development", size_pt=24, font_name=font_name, bold=True)
    mod_line = f"Module {number}: {to_sentence_case(str(title))}"
    add_para(doc, mod_line, size_pt=18, font_name=font_name, bold=True)
    add_para(doc, "Material for LMS", font_name=font_name)

    mtrl = module.get("material_for_lms", {})
    # Introduction
    add_heading(doc, "Introduction", level=2)
    intro = mtrl.get("material_for_lms", {}).get("introduction") if isinstance(mtrl.get("material_for_lms"), dict) else mtrl.get("introduction")
    if intro:
        add_para(doc, intro, font_name=font_name)

    # Overview & Objectives
    add_heading(doc, "Overview", level=2)
    overview_text = mtrl.get("overview")
    if overview_text and overview_text != "Overview":
        add_para(doc, overview_text, font_name=font_name)
    p_mlo = add_heading(doc, "Module learning objectives", level=3)
    # Force 12pt Bold Italic for this heading text
    try:
        r = p_mlo.runs[0]
        r.font.size = Pt(12)
        r.font.name = font_name
        r.bold = True
        r.italic = True
    except Exception:
        pass
    if mtrl.get("module_learning_objectives"):
        add_bullets(doc, [str(x) for x in mtrl["module_learning_objectives"]])

    # Timing & Assessment
    if module.get("timing_hours") is not None:
        add_heading(doc, "Timing", level=3)
        add_para(doc, f"This module should take around {module['timing_hours']} hours to complete.", italic=True, font_name=font_name)
    if mtrl.get("assessments"):
        add_heading(doc, "Assessment", level=3)
        render_assessments(doc, mtrl["assessments"]) 

    # Module Content
    # Module Content header (visually distinct): accent colour
    p_mc = add_heading(doc, "Module Content", level=2)
    try:
        r = p_mc.runs[0]
        r.font.name = font_name
        r.font.color.rgb = RGBColor(31, 78, 121)  # dark blue
    except Exception:
        pass
    topics = module.get("module_content", [])
    for t in topics:
        render_topic(doc, t)

    # Module Summary & Key takeaways
    if module.get("module_summary"):
        add_heading(doc, "Module Summary", level=2)
        add_para(doc, module["module_summary"], font_name=font_name)
    if module.get("key_takeaways"):
        add_heading(doc, "Key takeaways", level=2)
        add_bullets(doc, [str(x) for x in module["key_takeaways"]])

    # References & Readings
    if data.get("references"):
        add_heading(doc, "References", level=2)
        add_bullets(doc, [str(x) for x in data["references"]])
    if data.get("readings"):
        add_heading(doc, "Readings", level=2)
        rd = data["readings"]
        if rd.get("required"):
            add_heading(doc, "Required", level=3)
            add_bullets(doc, [str(x) for x in rd.get("required", [])])
        if rd.get("optional"):
            add_heading(doc, "Optional", level=3)
            add_bullets(doc, [str(x) for x in rd.get("optional", [])])

    # Save with requested naming pattern:
    # '<Course Code> Legal Method in the Criminal Justice context - M<number> content development.docx'
    os.makedirs(out_dir, exist_ok=True)
    module_no = str(number)
    safe_code = str(course_code).strip() if course_code else "CRJU150"
    filename = f"{safe_code} Legal Method in the Criminal Justice context - M{module_no} content development.docx"
    out_path = os.path.join(out_dir, filename)
    doc.save(out_path)
    return out_path


def main() -> None:
    ap = argparse.ArgumentParser(description="Export module YAML to .docx")
    ap.add_argument("yaml", nargs="+", help="Path(s) to module YAML file(s)")
    ap.add_argument("-o", "--out", default="exports", help="Output directory (default: exports)")
    ap.add_argument("--font", default="Open Sans", help="Base font family (default: Open Sans)")
    ap.add_argument("--font-size", type=int, default=12, help="Base font size in pt (default: 12)")
    ap.add_argument("--margins", type=float, default=0.5, help="All margins in inches (default: 0.5 — Narrow)")
    args = ap.parse_args()

    for y in args.yaml:
        out = export_yaml_to_docx(
            y,
            args.out,
            font_name=args.font,
            base_size_pt=args.font_size,
            margins_in=args.margins,
        )
        print(f"Wrote: {out}")


if __name__ == "__main__":
    main()
