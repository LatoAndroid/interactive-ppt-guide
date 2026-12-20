#!/usr/bin/env python3
"""Audit .pptx slides for visual-only blind spots and speaker notes placeholders.

Zero third-party dependencies (Python 3 standard library only).
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
import zipfile
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET


def local_tag(el: ET.Element) -> str:
    return el.tag.rsplit("}", 1)[-1]


def extract_text_len(xml_bytes: bytes) -> int:
    root = ET.fromstring(xml_bytes)
    return sum(
        len(el.text.strip())
        for el in root.iter()
        if local_tag(el) == "t" and el.text and el.text.strip()
    )


def resolve_rel_path(base_dir: str, target: str) -> str:
    raw = target.lstrip("/") if target.startswith("/") else f"{base_dir}/{target}"
    parts: list[str] = []
    for seg in raw.split("/"):
        if not seg or seg == ".":
            continue
        if seg == "..":
            if parts:
                parts.pop()
        else:
            parts.append(seg)
    return "/".join(parts)


def audit_pptx(pptx_path: Path, low_text_threshold: int = 40) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with zipfile.ZipFile(pptx_path) as zf:
        names = set(zf.namelist())
        pres = ET.fromstring(zf.read("ppt/presentation.xml"))
        pres_rels = {
            el.attrib["Id"]: el.attrib["Target"]
            for el in ET.fromstring(zf.read("ppt/_rels/presentation.xml.rels"))
        }
        sld_ids = [el for el in pres.iter() if local_tag(el) == "sldId"]
        for idx, sld_id in enumerate(sld_ids, 1):
            rid = next(v for k, v in sld_id.attrib.items() if k.endswith("}id"))
            slide_path = resolve_rel_path("ppt", pres_rels[rid])
            slide_root = ET.fromstring(zf.read(slide_path))

            text_chars = sum(
                len(el.text.strip())
                for el in slide_root.iter()
                if local_tag(el) == "t" and el.text and el.text.strip()
            )
            image_count = sum(1 for el in slide_root.iter() if local_tag(el) == "blip")
            chart_count = sum(1 for el in slide_root.iter() if local_tag(el) == "chart")

            slide_file = slide_path.rsplit("/", 1)[-1]
            slide_dir = slide_path.rsplit("/", 1)[0]
            rels_path = f"{slide_dir}/_rels/{slide_file}.rels"

            has_notes = False
            notes_chars = 0
            if rels_path in names:
                rels_root = ET.fromstring(zf.read(rels_path))
                for rel in rels_root:
                    if rel.attrib.get("Type", "").endswith("/notesSlide"):
                        has_notes = True
                        notes_path = resolve_rel_path(slide_dir, rel.attrib["Target"])
                        if notes_path in names:
                            notes_chars = extract_text_len(zf.read(notes_path))
                        break

            needs_visual = image_count > 0 or chart_count > 0 or text_chars < low_text_threshold
            rows.append(
                {
                    "slide": idx,
                    "slidePath": slide_path,
                    "textChars": text_chars,
                    "images": image_count,
                    "charts": chart_count,
                    "needsVisualContext": needs_visual,
                    "hasNotesSlide": has_notes,
                    "notesChars": notes_chars,
                }
            )
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Audit .pptx slides for chart/image blind spots and speaker notes status."
    )
    parser.add_argument("pptx", type=Path, help="Path to a .pptx file")
    parser.add_argument(
        "--format",
        choices=("table", "json", "csv"),
        default="table",
        help="Output format (default: table)",
    )
    parser.add_argument(
        "--low-text",
        type=int,
        default=40,
        help="Char threshold below which a slide is flagged as needing visual context (default: 40)",
    )
    args = parser.parse_args()

    if not args.pptx.is_file():
        print(f"Error: file not found: {args.pptx}", file=sys.stderr)
        return 2

    rows = audit_pptx(args.pptx, low_text_threshold=args.low_text)

    if args.format == "json":
        print(json.dumps(rows, ensure_ascii=False, indent=2))
    elif args.format == "csv":
        fieldnames = [
            "slide",
            "textChars",
            "images",
            "charts",
            "needsVisualContext",
            "hasNotesSlide",
            "notesChars",
        ]
        writer = csv.DictWriter(sys.stdout, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    else:
        print(f"File: {args.pptx} ({len(rows)} slides)")
        print(f"{'Slide':>5}  {'Chars':>6}  {'Imgs':>4}  {'Charts':>6}  {'Visual?':<7}  {'Notes?':<6}  {'NotesChars':>10}")
        print("-" * 58)
        for r in rows:
            print(
                f"{r['slide']:>5}  {r['textChars']:>6}  {r['images']:>4}  {r['charts']:>6}  "
                f"{('YES' if r['needsVisualContext'] else 'no'):<7}  "
                f"{('YES' if r['hasNotesSlide'] else 'no'):<6}  {r['notesChars']:>10}"
            )
        visual_pages = sum(1 for r in rows if r["needsVisualContext"])
        print(f"\nSummary: {visual_pages}/{len(rows)} slides need visual/screenshot context for accurate speaker notes.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
