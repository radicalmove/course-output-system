#!/usr/bin/env python3
"""
Export CRJU150 PowerPoint slides (.pptx) to YAML with slide headings, text, speaker notes,
hidden-slide flags, and image placeholders.

Requirements (install in your environment):
  pip install pyyaml python-pptx

Usage:
  python tools/pptx_to_yaml.py "CRJU150 2024 L2 Slides.pptx" -o exports \
    --course-code CRJU150 \
    --title "The institutions of government and key features of Aotearoa New Zealand’s legal system"

This script follows the formatting conventions used in the transcript YAMLs:
  - document_type: "lecture_slides_yaml"
  - structure.section_outline lists slide titles in order
  - content_blocks contains, per slide, a Level-2 heading + paragraph blocks
  - speaker notes (if present) are included as `type: speaker_notes`
  - images are listed with `type: images` and items: [{description, filename}]
  - Hidden slides are marked with `type: metadata` and `hidden_slide: true`

Notes
  - SmartArt: python-pptx can’t access the SmartArt model directly, but most SmartArt
    arrives as grouped shapes with text frames; we recurse groups to grab what we can.
  - Tables: table cell text is flattened row-by-row as "cell1 | cell2 | ...".
  - Images: we prefer `alternative_text` as the description; otherwise we use the shape
    name; if neither is available, we emit a placeholder ("[image N – description needed]").
  - No content editing is performed; text is taken verbatim (line breaks preserved).
"""

import argparse
from pathlib import Path
from typing import Any, Dict, List

import yaml  # type: ignore
from pptx import Presentation  # type: ignore
from pptx.enum.shapes import MSO_SHAPE_TYPE  # type: ignore


# ----------------------------
# Helpers (formatting & YAML)
# ----------------------------

def _normalize_newlines(text: str) -> str:
    """Keep content verbatim but normalise CR/LF variants to LF."""
    return text.replace("\r\n", "\n").replace("\r", "\n")


class _NoAliasDumper(yaml.SafeDumper):
    def ignore_aliases(self, data):
        return True


def _dump_yaml(data: Dict[str, Any]) -> str:
    return yaml.dump(
        data,
        Dumper=_NoAliasDumper,
        sort_keys=False,
        allow_unicode=True,
        width=1000,
    )


# ----------------------------
# PowerPoint traversal helpers
# ----------------------------

def _iter_shapes(shape):
    """Yield a shape and all descendants (for groups)."""
    yield shape
    if getattr(shape, "shape_type", None) == MSO_SHAPE_TYPE.GROUP:
        for s in shape.shapes:
            yield from _iter_shapes(s)


def _shape_text_lines(shape) -> List[str]:
    """Extract text lines from a shape (text frames + tables)."""
    lines: List[str] = []
    try:
        if hasattr(shape, "has_text_frame") and shape.has_text_frame and shape.text_frame:
            for p in shape.text_frame.paragraphs:
                txt = "".join(run.text for run in p.runs)
                if txt.strip():
                    lines.append(txt)
        elif getattr(shape, "shape_type", None) == MSO_SHAPE_TYPE.TABLE:
            tbl = shape.table
            for r in tbl.rows:
                row_cells = []
                for c in r.cells:
                    t = (c.text or "").strip()
                    if t:
                        row_cells.append(t)
                if row_cells:
                    lines.append(" | ".join(row_cells))
    except Exception:
        # Be tolerant of odd shapes
        pass
    return lines


def _slide_title(slide) -> str:
    """Choose a title: slide.title if present; otherwise first non-empty text item."""
    try:
        if slide.shapes.title and slide.shapes.title.text:
            return slide.shapes.title.text.strip()
    except Exception:
        pass

    # Fallback: find the first non-empty text line
    for shp in slide.shapes:
        for s in _iter_shapes(shp):
            for line in _shape_text_lines(s):
                if line.strip():
                    return line.strip()
    return "(Untitled slide)"


def _speaker_notes(slide) -> str:
    try:
        notes = slide.notes_slide
        if notes and notes.notes_text_frame:
            chunks = []
            for p in notes.notes_text_frame.paragraphs:
                line = "".join(run.text for run in p.runs)
                if line.strip():
                    chunks.append(line)
            return "\n".join(chunks).strip()
    except Exception:
        pass
    return ""


def _slide_images(slide) -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]] = []
    idx = 0
    for shp in slide.shapes:
        for s in _iter_shapes(shp):
            try:
                if getattr(s, "shape_type", None) == MSO_SHAPE_TYPE.PICTURE:
                    idx += 1
                    desc = (getattr(s, "alternative_text", "") or getattr(s, "name", "") or "").strip()
                    if not desc:
                        desc = f"[image {idx} – description needed]"
                    fname = None
                    try:
                        image = s.image
                        fname = getattr(image, "filename", None)
                    except Exception:
                        pass
                    items.append({
                        "description": desc,
                        "filename": fname or f"image_{idx}.png",
                    })
            except Exception:
                continue
    return items


# ----------------------------
# Core extraction
# ----------------------------

def pptx_to_yaml(
    input_path: Path,
    *,
    course_code: str = "CRJU150",
    title_override: str | None = None,
) -> Dict[str, Any]:
    prs = Presentation(str(input_path))

    section_outline: List[str] = []
    content_blocks: List[Dict[str, Any]] = []

    for slide in prs.slides:
        # Title
        title = _slide_title(slide)
        section_outline.append(title)
        content_blocks.append({
            "type": "heading",
            "level": 2,
            "text": title,
        })

        # Body text (titles + bodies may duplicate; drop first line if = title)
        body_lines: List[str] = []
        for shp in slide.shapes:
            for s in _iter_shapes(shp):
                body_lines.extend(_shape_text_lines(s))
        if body_lines and title and body_lines[0].strip() == title.strip():
            body_lines = body_lines[1:]

        body_text = "\n".join(body_lines).strip()
        if body_text:
            content_blocks.append({
                "type": "paragraph",
                "text": _normalize_newlines(body_text),
            })

        # Notes
        notes_text = _speaker_notes(slide)
        if notes_text:
            content_blocks.append({
                "type": "speaker_notes",
                "text": _normalize_newlines(notes_text),
            })

        # Images
        imgs = _slide_images(slide)
        if imgs:
            content_blocks.append({
                "type": "images",
                "items": imgs,
            })

        # Hidden flag (if supported by file)
        hidden = getattr(slide, "hidden", False)
        if hidden:
            content_blocks.append({
                "type": "metadata",
                "hidden_slide": True,
            })

    data: Dict[str, Any] = {
        "document_type": "lecture_slides_yaml",
        "course_code": course_code,
        "source_file": input_path.name,
        "extracted_title": title_override or (section_outline[0] if section_outline else ""),
        "transcript_metadata": {
            "speaker_role": "Lecturer",
            "language": "en-NZ",
            "notes": [
                "Verbatim import from slides including speaker notes and image placeholders; no text edits."
            ],
        },
        "render_hints": {
            "exporter_target": "slides",
            "paragraph_split": "blank_line",
            "subheading_detection": "match-exact-paragraph-start",
        },
        "structure": {
            "section_outline": section_outline,
        },
        "content_blocks": content_blocks,
        # For slides we generally omit the long transcript; keep key field for schema parity.
        "transcript": {
            "format": "raw_text",
            "content": "",
        },
    }
    return data


# ----------------------------
# CLI
# ----------------------------

def main() -> None:
    ap = argparse.ArgumentParser(description="Export CRJU150 PowerPoint slides to YAML.")
    ap.add_argument("pptx", help="Path to PowerPoint (.pptx)")
    ap.add_argument("-o", "--out", default="exports", help="Output directory (default: exports)")
    ap.add_argument("--course-code", default="CRJU150", help="Course code to embed (default: CRJU150)")
    ap.add_argument("--title", default=None, help="Override extracted title for YAML header")
    args = ap.parse_args()

    in_path = Path(args.pptx)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    data = pptx_to_yaml(
        in_path,
        course_code=args.course_code,
        title_override=args.title,
    )

    # Name pattern: '<Course Code> Slides - <stem>.yaml'
    stem = in_path.stem
    safe_code = (args.course_code or "CRJU150").strip()
    out_name = f"{safe_code} Slides - {stem}.yaml"
    out_path = out_dir / out_name

    yaml_text = _dump_yaml(data)
    out_path.write_text(yaml_text, encoding="utf-8")
    print(f"Wrote: {out_path}")


if __name__ == "__main__":
    main()