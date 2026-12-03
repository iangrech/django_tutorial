#!/usr/bin/env python3
"""Read a rendered PDF and map tutorial heading IDs to printed page numbers.

Usage:
    python extract_page_map.py source/build/pass1.pdf \
        source/build/headings.json source/build/page_map.json
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from pypdf import PdfReader


def norm(value: str) -> str:
    value = value.replace("\u00a0", " ").replace("\u2019", "'")
    value = value.replace("`", "").replace("*", "")
    value = value.replace("\u2014", "-").replace("\u2013", "-")
    value = re.sub(r"\s+", " ", value).strip().lower()
    return value


def flatten_outline(reader: PdfReader):
    out = []

    def walk(items):
        for item in items:
            if isinstance(item, list):
                walk(item)
            else:
                try:
                    page = reader.get_destination_page_number(item)
                except Exception:
                    page = None
                if page is not None:
                    out.append((item.title, page))

    walk(reader.outline)
    return out


def main() -> int:
    if len(sys.argv) != 4:
        print(__doc__)
        return 2
    pdf_path, headings_path, out_path = map(Path, sys.argv[1:])
    reader = PdfReader(str(pdf_path))
    headings = json.loads(headings_path.read_text())

    pages_text = []
    first_tutorial = None
    for idx, page in enumerate(reader.pages):
        text = page.extract_text() or ""
        pages_text.append(text)
        lead = text.lstrip()[:140]
        if first_tutorial is None and lead.startswith("Guided Hands-on Django Tutorial"):
            first_tutorial = idx

    if first_tutorial is None:
        print("ERROR: could not find the tutorial header in the PDF", file=sys.stderr)
        return 3

    outline = flatten_outline(reader)
    outline_lookup = {}
    for title, page in outline:
        outline_lookup.setdefault(norm(title), page)

    result = {}
    unresolved = []
    last_page = first_tutorial
    for h in headings:
        key = norm(h["text"])
        page = outline_lookup.get(key)
        if page is None:
            # Text fallback: search from the previously matched page onward.
            needle = re.sub(r"\s+", "", norm(h["text"]))
            page = None
            for idx in range(last_page, len(pages_text)):
                hay = re.sub(r"\s+", "", pages_text[idx]).lower()
                if needle in hay:
                    page = idx
                    break
        if page is None or page < first_tutorial:
            unresolved.append(h["text"])
            continue
        last_page = page
        result[h["id"]] = page - first_tutorial + 1

    data = {
        "tutorial_start_pdf_page": first_tutorial + 1,
        "total_pdf_pages": len(reader.pages),
        "tutorial_pages": len(reader.pages) - first_tutorial,
        "pages": result,
        "unresolved": unresolved,
    }
    out_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(
        f"Mapped {len(result)}/{len(headings)} headings; "
        f"tutorial starts on PDF page {first_tutorial + 1}; "
        f"{len(reader.pages)} pages total."
    )
    if unresolved:
        print("UNRESOLVED:", unresolved, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
