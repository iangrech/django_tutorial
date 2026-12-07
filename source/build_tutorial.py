#!/usr/bin/env python3
"""Build the tutorial in Markdown, HTML and DOCX from the section sources.

The DOCX is the source for the PDF (converted with the Office kit).  Run this
script without --page-map first, convert to PDF, run extract_page_map.py, then
run again with the resulting JSON so the table of contents and index can show
real page numbers.
"""
from __future__ import annotations

import argparse
import base64
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from types import SimpleNamespace

from markdown_it import MarkdownIt
from markdown_it.token import Token
import pygments
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name
from pygments.util import ClassNotFound

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "source"
CONTENT = SOURCE / "content"
IMAGES = ROOT / "images"
BUILD = SOURCE / "build"

TITLE = "Django by the Numbers"
SUBTITLE = "A guided, hands-on Django tutorial for stock-market data"
TAGLINE = "From the first request to a public HTTPS observatory"
AUTHOR = "The DjangoFinSim Project"
EDITION = "First edition · 2026"

TOC_ID = "toc"
TOC_BOOKMARK = "toc_top"
INDEX_BOOKMARK = "index_top"

SECTION_FILES = [f"section_{i:02d}.md" for i in range(0, 11)]

# The index is deliberately curated: a term is only useful if the reader can
# land on a section that actually explains it.  Keys are heading numbers
# ("1.8") or section numbers ("1").
INDEX_ENTRIES: dict[str, list[str]] = {
    "ACME protocol": ["10.2", "10.3", "10.4", "10.5"],
    "Age calculation": ["1.8", "2.5", "2.1"],
    "API (Application Programming Interface)": ["2.1", "2.2", "3.9"],
    "API keys": ["2.7", "8.3", "9.2"],
    "Authentication": ["4.2", "4.3"],
    "Authorisation": ["4.1", "4.5", "7.4"],
    "Backups": ["9.8"],
    "Blocking users": ["4.5", "4.6"],
    "Certbot": ["9.7", "10.2", "10.3", "10.4"],
    "Certificates, signed": ["9.7", "10.1", "10.2"],
    "Charts": ["6.1", "6.3"],
    "CI/CD": ["9.9"],
    "Code blocks": ["1.5"],
    "CORS": ["2.6"],
    "CSRF protection": ["1.5", "2.6", "4.7"],
    "Database indexes": ["3.3", "3.10"],
    "Decimal vs float": ["3.10"],
    "Demo fallback": ["2.7", "3.7", "7.5"],
    "Django admin": ["4.6"],
    "Django project structure": ["0.8", "1.2"],
    "Docker": ["3.2", "9.5"],
    "Email alerts": ["7.3", "7.5"],
    "Email deliverability": ["7.7"],
    "Environment variables": ["9.2"],
    "Exact age": ["1.8", "2.5"],
    "Foreign keys": ["3.4"],
    "Forms and validation": ["1.6", "1.7"],
    "GET and POST": ["1.7", "2.2"],
    "Google Maps": ["8.3", "8.4"],
    "Gunicorn": ["9.3"],
    "Health checks": ["9.8"],
    "HSTS": ["4.7", "9.4"],
    "HTTP status codes": ["2.2"],
    "HTTPS": ["9.7", "10.1"],
    "Idempotency": ["3.10", "7.5"],
    "Indexes (database)": ["3.3", "3.10"],
    "Installation": ["0.4", "1.2"],
    "JSON": ["2.2", "2.3"],
    "Let's Encrypt": ["9.7", "10.2"],
    "Accept-Language": ["5.7"],
    "Currency conversion": ["5.5"],
    "Daylight saving time": ["5.6"],
    "gettext": ["5.4"],
    "Internationalization (i18n)": ["5.2", "5.3"],
    "Languages and language switching": ["5.3", "5.4"],
    "LocalePreference": ["5.5"],
    "Localization (l10n)": ["5.2", "5.6"],
    "Locale-aware API": ["5.7"],
    "Number formatting": ["5.6"],
    "Regions and currencies": ["5.5"],
    "Time zones": ["5.6"],
    "Translation catalogues": ["5.4"],
    "Logging": ["9.8"],
    "Management commands": ["3.7", "7.5"],
    "Matplotlib": ["6.2", "6.3"],
    "Migrations": ["3.5"],
    "mkcert": ["9.7", "10.6"],
    "Models": ["3.4"],
    "Nginx": ["9.4"],
    "ORM": ["3.6", "3.9"],
    "Passwords": ["4.2", "4.4"],
    "PostgreSQL": ["3.2", "3.3"],
    "Price snapshots": ["3.3", "3.4"],
    "PriceAlert": ["7.3"],
    "QuerySets": ["3.6", "3.8"],
    "Rate limiting": ["2.9", "4.7"],
    "Registration": ["4.4"],
    "REST": ["2.1", "2.2"],
    "Sessions": ["1.10", "1.11"],
    "Skeletons": ["0.2", "0.10"],
    "SMTP": ["7.2"],
    "SQL injection": ["4.7"],
    "Static files": ["9.8"],
    "Swagger": ["2.3", "2.8"],
    "Systemd": ["9.3"],
    "Tables": ["1.5", "3.3"],
    "Templates": ["1.5"],
    "Tests": ["1.12", "2.10", "3.11", "4.8", "5.8", "6.7", "7.8", "8.8"],
    "TLS": ["9.7", "10.1", "10.2"],
    "Tokens and sessions": ["1.10", "4.7"],
    "Troubleshooting": ["1.13", "2.11", "3.12", "4.9", "5.9", "6.8", "7.9", "8.9", "9.10", "10.9"],
    "URL routing": ["1.3"],
    "View functions": ["1.4"],
    "Virtual environments": ["0.4"],
    "Win-acme": ["9.7", "10.5"],
    "Yahoo Finance": ["2.7", "3.7"],
}

# ---------------------------------------------------------------------------
# Markdown source helpers
# ---------------------------------------------------------------------------

@dataclass
class Heading:
    id: str
    level: int
    text: str
    key: str
    page: int | None = None


def md_parser() -> MarkdownIt:
    md = MarkdownIt("commonmark", {"html": True, "linkify": False, "typographer": False})
    md.enable("table")
    md.enable("strikethrough")
    return md


def load_raw_body() -> str:
    parts = []
    for name in SECTION_FILES:
        path = CONTENT / name
        if not path.exists():
            print(f"  (missing {name}; skipped)")
            continue
        parts.append(path.read_text(encoding="utf-8").strip())
    return "\n\n".join(parts) + "\n"


def append_subsection_toc_links(text: str) -> str:
    """Place one [TOC](#toc) link at the end of every H2 subsection.

    The link is inserted immediately before the next H1/H2 heading, so it sits
    after the last paragraph, list, table or code block in the subsection.
    """
    md = md_parser()
    tokens = md.parse(text)
    lines = text.splitlines()
    h2_positions = []
    all_headings = []
    for tok in tokens:
        if tok.type == "heading_open" and tok.map is not None:
            level = int(tok.tag[1])
            all_headings.append((level, tok.map[0]))
            if level == 2:
                h2_positions.append(tok.map[0])

    inserts = []
    for pos in h2_positions:
        next_heading = len(lines)
        for level, start in all_headings:
            if start > pos and level <= 2:
                next_heading = start
                break
        inserts.append(next_heading)

    # Process bottom-up so earlier line numbers remain valid.
    for idx in sorted(set(inserts), reverse=True):
        block = ["[TOC](#toc)", ""]
        if idx >= len(lines):
            if lines and lines[-1].strip():
                lines.extend([""] + block)
            else:
                lines.extend(block)
        else:
            lines[idx:idx] = block
    return "\n".join(lines) + ("\n" if text.endswith("\n") else "")


def inline_plain_text(children) -> str:
    """Plain heading text for TOCs/bookmarks, without inline code markers."""
    parts = []
    for child in children:
        if child.type in ("text", "code_inline"):
            parts.append(child.content)
        elif child.type in ("softbreak", "hardbreak"):
            parts.append(" ")
    return "".join(parts).strip()


def heading_key(level: int, text: str) -> str:
    if level == 1:
        m = re.match(r"Section\s+(\d+)", text)
        return m.group(1) if m else ""
    m = re.match(r"(\d+(?:\.\d+)?)\b", text)
    return m.group(1) if m else ""


def analyse(text: str) -> tuple[list[Heading], list[Token]]:
    md = md_parser()
    tokens = md.parse(text)
    headings: list[Heading] = []
    heading_no = 0
    i = 0
    while i < len(tokens):
        tok = tokens[i]
        if tok.type == "heading_open":
            inline = tokens[i + 1]
            heading_no += 1
            level = int(tok.tag[1])
            text = inline_plain_text(inline.children)
            headings.append(
                Heading(
                    id=f"h_{heading_no}",
                    level=level,
                    text=text,
                    key=heading_key(level, text),
                )
            )
        i += 1
    return headings, tokens


def toc_headings(headings: list[Heading]) -> list[Heading]:
    return [h for h in headings if h.level in (1, 2)]


def build_toc_markdown(headings: list[Heading]) -> str:
    lines = [
        f'<a id="{TOC_ID}"></a>',
        "",
        "## Table of Contents",
        "",
        "*Page numbers appear in the Word and PDF editions. Every entry is a clickable link.*",
        "",
    ]
    for h in toc_headings(headings):
        indent = "" if h.level == 1 else "  "
        text = h.text.replace("[", "\\[").replace("]", "\\]")
        lines.append(f"{indent}- [{text}](#{h.id})")
    lines.append("")
    return "\n".join(lines)


def inject_heading_anchors(text: str, headings: list[Heading]) -> str:
    """Insert explicit <a id=...> anchors before each heading."""
    md = md_parser()
    tokens = md.parse(text)
    lines = text.splitlines()
    edits: list[tuple[int, str]] = []
    heading_no = 0
    for tok in tokens:
        if tok.type == "heading_open" and tok.map is not None:
            heading_no += 1
            anchor = f'<a id="h_{heading_no}"></a>'
            edits.append((tok.map[0], anchor + "\n\n" + lines[tok.map[0]]))
    for idx, replacement in sorted(edits, key=lambda pair: pair[0], reverse=True):
        lines[idx] = replacement
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Markdown edition
# ---------------------------------------------------------------------------

def build_markdown(body: str, headings: list[Heading], index_md: str) -> str:
    front = (
        f"# {TITLE}\n\n"
        f"*{SUBTITLE}*\n\n"
        f"**{TAGLINE}**\n\n"
        f"{AUTHOR} · {EDITION}\n\n"
        "---\n\n"
    )
    body_anchored = inject_heading_anchors(body, headings)
    return (
        front
        + build_toc_markdown(headings)
        + "\n---\n\n"
        + body_anchored.strip()
        + "\n\n---\n\n# Index\n\n"
        + index_md.strip()
        + "\n"
    )


# ---------------------------------------------------------------------------
# HTML edition
# ---------------------------------------------------------------------------

def pygments_css() -> str:
    return HtmlFormatter(style="friendly").get_style_defs(".content pre code")


def highlight_code(code: str, lang: str, attrs: str) -> str:
    try:
        lexer = get_lexer_by_name(lang or "text", stripall=False)
    except ClassNotFound:
        return ""
    return pygments.highlight(code, lexer, HtmlFormatter(nowrap=True))


def inline_images_as_data_uri(html: str) -> str:
    def repl(match: re.Match) -> str:
        src = match.group(1)
        if src.startswith("data:"):
            return match.group(0)
        path = (ROOT / src).resolve()
        try:
            data = path.read_bytes()
        except OSError:
            return match.group(0)
        mime = "image/png" if path.suffix.lower() == ".png" else "image/jpeg"
        encoded = base64.b64encode(data).decode("ascii")
        return f'src="data:{mime};base64,{encoded}"'

    return re.sub(r'src="([^"]+)"', repl, html)


def build_toc_html(headings: list[Heading]) -> str:
    out = ['<nav id="toc" class="toc" aria-labelledby="toc-title">']
    out.append('<div class="toc-kicker">Contents</div>')
    out.append('<h2 id="toc-title">Table of Contents</h2>')
    out.append('<p class="toc-note">Every entry is a link. Each subsection ends with a small '
               '<span class="toc-sample">TOC</span> link to return here.</p>')
    out.append('<ol class="toc-list">')
    for h in toc_headings(headings):
        cls = "toc-section" if h.level == 1 else "toc-chapter"
        number = h.key
        label = h.text
        if h.level == 1:
            m = re.match(r"Section\s+(\d+)\s+[—-]\s+(.*)", label)
            if m:
                label = m.group(2)
                number = m.group(1)
        else:
            label = re.sub(r"^\d+(?:\.\d+)?\s+", "", label)
        out.append(
            f'<li class="{cls}"><a href="#{h.id}">'
            f'<span class="toc-num">{number}</span><span>{label}</span>'
            f'</a></li>'
        )
    out.append("</ol></nav>")
    return "\n".join(out)


def build_index_html(headings: list[Heading]) -> str:
    key_to_heading = {h.key: h for h in headings if h.key and h.level in (1, 2)}
    grouped: dict[str, list[str]] = {}
    for term, keys in INDEX_ENTRIES.items():
        refs = []
        for key in keys:
            h = key_to_heading.get(key)
            if h:
                refs.append(f'<a href="#{h.id}">{key}</a>')
        if not refs:
            continue
        letter = term[0].upper()
        if not letter.isalpha():
            letter = "#"
        grouped.setdefault(letter, []).append(
            f'<li><span class="idx-term">{term}</span> '
            f'<span class="idx-refs">{", ".join(refs)}</span></li>'
        )
    out = ['<section id="index" class="index" aria-labelledby="index-title">',
           '<div class="toc-kicker">Reference</div>',
           '<h2 id="index-title">Index</h2>',
           '<p class="toc-note">Section numbers are clickable. In the Word and PDF editions '
           'the same links carry page numbers.</p>',
           '<div class="index-columns">']
    for letter in sorted(grouped):
        out.append(f'<div class="index-group"><h3>{letter}</h3><ul>')
        out.extend(grouped[letter])
        out.append("</ul></div>")
    out.append("</div></section>")
    return "\n".join(out)


HTML_CSS = r"""
:root {
  --navy:#0B2545; --teal:#134074; --blue:#2F6690; --sky:#D9E7F2;
  --ice:#F3F7FA; --sand:#F4EBD0; --gold:#C9862B; --coral:#D95D39;
  --green:#2A7F73; --ink:#1B2733; --muted:#5C6773; --line:#DCE5EC;
}
* { box-sizing:border-box; }
html { scroll-behavior:smooth; }
body { margin:0; background:#EDF2F6; color:var(--ink);
  font-family:Georgia, "Iowan Old Style", "Times New Roman", serif;
  font-size:17px; line-height:1.65; }
.book { max-width:1060px; margin:0 auto; background:#fff;
  box-shadow:0 16px 60px rgba(11,37,69,.12); }
.cover { padding:64px 72px 38px; background:linear-gradient(135deg,#0B2545,#134074 62%,#1D4F7A);
  color:#fff; position:relative; overflow:hidden; }
.cover:after { content:""; position:absolute; right:-90px; top:-90px; width:360px; height:360px;
  border:2px solid rgba(255,255,255,.16); border-radius:50%; }
.cover .kicker { text-transform:uppercase; letter-spacing:.22em; font-size:12px;
  font-family:"Helvetica Neue",Arial,sans-serif; color:#BFD6E8; margin:0 0 20px; }
.cover h1 { font-family:"Helvetica Neue",Arial,sans-serif; font-size:58px; line-height:1.03;
  margin:0 0 18px; letter-spacing:-.03em; font-weight:800; max-width:800px; }
.cover .sub { font-size:21px; color:#D9E7F2; margin:0 0 12px; max-width:760px; }
.cover .tag { font-family:"Helvetica Neue",Arial,sans-serif; font-size:13px; letter-spacing:.05em;
  color:#A9C4DA; margin:0; }
.cover .meta { display:flex; gap:28px; margin-top:38px; padding-top:18px;
  border-top:1px solid rgba(255,255,255,.25); font-family:"Helvetica Neue",Arial,sans-serif;
  font-size:12px; color:#BFD6E8; }
.cover .meta span strong { color:#fff; display:block; font-size:13px; letter-spacing:.04em; }
.content-wrap { padding:0 72px 80px; }
.toc { padding:46px 0 14px; }
.toc-kicker { font-family:"Helvetica Neue",Arial,sans-serif; text-transform:uppercase;
  letter-spacing:.2em; color:var(--gold); font-size:11px; font-weight:700; margin-bottom:4px; }
.toc h2, .index h2 { font-family:"Helvetica Neue",Arial,sans-serif; font-size:34px;
  color:var(--navy); margin:0 0 8px; letter-spacing:-.02em; }
.toc-note { color:var(--muted); font-size:14px; margin:0 0 24px; }
.toc-list { list-style:none; margin:0; padding:0; border-top:1px solid var(--line); }
.toc-list li { border-bottom:1px solid #EEF2F6; }
.toc-list a { display:flex; gap:14px; text-decoration:none; color:var(--ink);
  padding:6px 2px; align-items:baseline; }
.toc-list a:hover { color:var(--blue); background:#F7FAFC; }
.toc-section > a { font-family:"Helvetica Neue",Arial,sans-serif; font-weight:700;
  color:var(--navy) !important; padding-top:14px !important; font-size:17px; }
.toc-section { margin-top:6px; border-top:2px solid var(--navy) !important; }
.toc-chapter { padding-left:26px; }
.toc-chapter > a { font-size:14.5px; color:#34495B; }
.toc-num { font-family:"Helvetica Neue",Arial,sans-serif; color:var(--gold);
  min-width:38px; font-size:12px; font-weight:700; letter-spacing:.04em; }
.toc-section .toc-num { color:var(--navy); }
main.content { padding-top:18px; }
.content h1, .content h2, .content h3, .content h4 {
  font-family:"Helvetica Neue",Arial,sans-serif; color:var(--navy); scroll-margin-top:24px; }
.content h1 { font-size:40px; line-height:1.12; letter-spacing:-.025em; margin:64px 0 10px;
  padding:22px 26px; background:linear-gradient(90deg,#F3F7FA,#fff);
  border-left:7px solid var(--gold); }
.content h1:first-child { margin-top:12px; }
.content h2 { font-size:26px; margin:44px 0 10px; letter-spacing:-.015em; color:var(--teal); }
.content h3 { font-size:19px; margin:30px 0 8px; color:var(--blue); }
.content p { margin:0 0 15px; }
.content a { color:#1F5FAF; text-decoration-thickness:.06em; text-underline-offset:.15em; }
.content a[href="#toc"] { font-family:"Helvetica Neue",Arial,sans-serif; font-size:10px;
  letter-spacing:.12em; font-weight:700; color:#5C6773 !important; text-decoration:none;
  padding:3px 9px; border:1px solid #D6E0E8; border-radius:20px;
  background:#F8FAFC; vertical-align:1px; }
.content p.subsection-toc { text-align:right; margin:14px 0 8px; padding-top:8px;
  border-top:1px solid #E8EDF2; }
.content p.subsection-toc a[href="#toc"] { font-size:9.5px; color:#6B7C8F !important;
  background:#fff; }
.content p.subsection-toc a[href="#toc"]::before { content:"↑ "; }
.toc-sample { border:1px solid #E1E8EE; border-radius:20px; padding:1px 6px;
  font-size:10px; letter-spacing:.1em; color:#8A97A6; font-family:"Helvetica Neue",sans-serif; }
.content blockquote { margin:20px 0; padding:17px 22px; background:#FFF8E7;
  border-left:5px solid var(--gold); color:#26323D; border-radius:0 8px 8px 0; }
.content blockquote strong:first-child { color:var(--navy); }
.content blockquote p:last-child { margin-bottom:0; }
.content blockquote a[href="#toc"] { background:#fff; }
.content ul, .content ol { padding-left:28px; margin:0 0 18px; }
.content li { margin:5px 0; }
.content code { font-family:"SFMono-Regular",Consolas,"Liberation Mono",Menlo,monospace;
  font-size:.84em; background:#EEF3F7; padding:2px 5px; border-radius:4px; color:#243B53; }
.content pre { background:#F7F9FB; color:#1B2733; padding:18px 20px; border-radius:8px;
  border:1px solid #DCE5EC; border-left:5px solid var(--blue);
  overflow:auto; line-height:1.55; margin:20px 0; box-shadow:0 4px 14px rgba(11,37,69,.06);
  tab-size:4; }
.content pre code { background:transparent !important; color:#1B2733 !important; padding:0;
  font-size:12.8px; }
.content table { width:100%; border-collapse:collapse; margin:20px 0; font-size:14px;
  font-family:"Helvetica Neue",Arial,sans-serif; }
.content th { background:var(--navy); color:#fff; text-align:left; padding:9px 10px; }
.content td { border-bottom:1px solid #E4EBF1; padding:8px 10px; vertical-align:top; }
.content tr:nth-child(even) td { background:#F8FAFC; }
.content img { max-width:100%; height:auto; display:block; margin:24px auto 8px;
  border:1px solid #DCE5EC; border-radius:6px; box-shadow:0 8px 24px rgba(11,37,69,.08); }
.content p > em:only-child { display:block; text-align:center; color:var(--muted);
  font-size:13px; margin-top:-2px; }
.content hr { border:none; border-top:1px solid var(--line); margin:36px 0; }
.index { margin-top:64px; padding-top:28px; border-top:5px solid var(--navy); }
.index-columns { column-count:2; column-gap:46px; margin-top:16px; }
.index-group { break-inside:avoid; margin-bottom:12px; }
.index-group h3 { font-family:"Helvetica Neue",Arial,sans-serif; color:var(--gold);
  font-size:20px; margin:12px 0 4px; border-bottom:1px solid var(--line); }
.index-group ul { list-style:none; padding:0; margin:0; }
.index-group li { font-family:"Helvetica Neue",Arial,sans-serif; font-size:13px;
  padding:2px 0; display:flex; justify-content:space-between; gap:10px; }
.idx-term { color:var(--ink); }
.idx-refs { white-space:nowrap; color:var(--muted); font-size:12px; }
.idx-refs a { color:var(--blue); text-decoration:none; }
.colophon { padding:34px 72px 50px; border-top:1px solid var(--line); color:var(--muted);
  font-family:"Helvetica Neue",Arial,sans-serif; font-size:12px; background:#F8FAFC; }
.topbar { position:sticky; top:0; z-index:20; background:rgba(11,37,69,.96);
  color:#D9E7F2; display:flex; justify-content:space-between; align-items:center;
  padding:9px 22px; font-family:"Helvetica Neue",Arial,sans-serif; font-size:12px;
  letter-spacing:.06em; backdrop-filter:blur(8px); }
.topbar a { color:#fff; text-decoration:none; border:1px solid rgba(255,255,255,.35);
  padding:4px 12px; border-radius:20px; }
.backtop { position:fixed; right:22px; bottom:22px; background:var(--navy); color:#fff;
  text-decoration:none; font-family:"Helvetica Neue",Arial,sans-serif; font-size:11px;
  letter-spacing:.14em; padding:10px 14px; border-radius:24px; box-shadow:0 8px 20px rgba(0,0,0,.2);
  opacity:0; pointer-events:none; transition:opacity .2s; }
.backtop.show { opacity:1; pointer-events:auto; }
@media (max-width:820px) {
  .cover { padding:44px 26px 30px; } .cover h1 { font-size:40px; }
  .content-wrap { padding:0 24px 60px; } .index-columns { column-count:1; }
  .colophon { padding:26px; } .toc-chapter { padding-left:14px; }
  body { font-size:16px; } .content h1 { font-size:31px; padding:16px; }
}
@media print {
  body { background:#fff; font-size:11pt; } .book { box-shadow:none; max-width:none; }
  .topbar, .backtop { display:none; } .cover { break-after:page; }
  .content h1 { break-before:page; } .content a[href="#toc"] { display:none; }
  a { color:inherit; text-decoration:none; }
}
"""


def build_html(body: str, headings: list[Heading], index_html: str) -> str:
    md = md_parser()
    md.options["highlight"] = highlight_code
    body_html = md.render(body)
    # Give each heading a stable anchor in the HTML output.
    counter = {"n": 0}

    def heading_repl(match: re.Match) -> str:
        counter["n"] += 1
        return f'<h{match.group(1)} id="h_{counter["n"]}">{match.group(2)}</h{match.group(1)}>'

    body_html = re.sub(
        r'<h([1-6])>(.*?)</h\1>', heading_repl, body_html, flags=re.S
    )
    body_html = inline_images_as_data_uri(body_html)
    body_html = re.sub(
        r'<p>\s*<a href="#toc">TOC</a>\s*</p>',
        '<p class="subsection-toc"><a href="#toc">TOC</a></p>',
        body_html,
    )
    toc = build_toc_html(headings)
    style = pygments_css()
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{TITLE}</title>
<meta name="description" content="{SUBTITLE}. {TAGLINE}.">
<meta name="author" content="{AUTHOR}">
<style>
{style}
{HTML_CSS}
</style>
</head>
<body>
<div class="topbar"><span>{TITLE} · a guided build</span><a href="#toc">Contents</a></div>
<div class="book">
<header class="cover">
  <p class="kicker">A guided hands-on tutorial · Django 5</p>
  <h1>{TITLE}</h1>
  <p class="sub">{SUBTITLE}</p>
  <p class="tag">{TAGLINE}</p>
  <div class="meta">
    <span><strong>Built for</strong>developers with basic Python and SQL</span>
    <span><strong>Project</strong>DjangoFinSim Observatory</span>
    <span><strong>Edition</strong>{EDITION}</span>
  </div>
</header>
<div class="content-wrap">
{toc}
<main class="content">
{body_html}
</main>
{index_html}
</div>
<footer class="colophon">
  <strong>{TITLE}</strong> · {AUTHOR} · {EDITION}.<br>
  Code companions, skeleton projects and certificate scripts live alongside this document
  in the <code>sourcecode/</code> folder. Prices are illustrative and not investment advice.
</footer>
</div>
<a class="backtop" href="#toc" id="backtop">↑ TOP</a>
<script>
const backtop = document.getElementById('backtop');
addEventListener('scroll', () => {{
  backtop.classList.toggle('show', scrollY > 900);
}}, {{passive:true}});
</script>
</body>
</html>
"""


# ---------------------------------------------------------------------------
# DOCX edition
# ---------------------------------------------------------------------------

try:
    from docx import Document
    from docx.enum.section import WD_SECTION
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
    from docx.enum.text import WD_LINE_SPACING
    from docx.enum.dml import MSO_THEME_COLOR_INDEX
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor, Emu
    from docx.opc.constants import RELATIONSHIP_TYPE as RT
    from docx.enum.text import WD_BREAK
    from PIL import Image
    DOCX_AVAILABLE = True
except Exception as exc:  # pragma: no cover
    DOCX_AVAILABLE = False
    DOCX_IMPORT_ERROR = exc


NAVY = "0B2545"
TEAL = "134074"
BLUE = "2F6690"
GOLD = "C9862B"
CORAL = "D95D39"
GREEN = "2A7F73"
GREY = "5C6773"
LIGHT_LINE = "DCE5EC"
CODE_BG = "F3F6F9"
CALL_BG = "FBF7EC"


def set_run_font(run, name="Arial", size=None, color=None, bold=None,
                 italic=None, underline=None):
    run.font.name = name
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), name)
    rFonts.set(qn("w:hAnsi"), name)
    rFonts.set(qn("w:eastAsia"), name)
    rFonts.set(qn("w:cs"), name)
    if size is not None:
        run.font.size = Pt(size)
    if color is not None:
        run.font.color.rgb = RGBColor.from_string(color)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if underline is not None:
        run.underline = underline


def add_bookmark(paragraph, name, bookmark_id):
    start = OxmlElement("w:bookmarkStart")
    start.set(qn("w:id"), str(bookmark_id))
    start.set(qn("w:name"), name)
    end = OxmlElement("w:bookmarkEnd")
    end.set(qn("w:id"), str(bookmark_id))
    paragraph._p.insert(0, start)
    paragraph._p.append(end)


def add_external_hyperlink(paragraph, text, url, color=BLUE, size=None,
                           bold=False, underline=True):
    part = paragraph.part
    r_id = part.relate_to(url, RT.HYPERLINK, is_external=True)
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)
    hyperlink.set(qn("w:history"), "1")
    run = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    rStyle = OxmlElement("w:rStyle")
    rStyle.set(qn("w:val"), "Hyperlink")
    rPr.append(rStyle)
    rFonts = OxmlElement("w:rFonts")
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rFonts.set(qn(attr), "Arial")
    rPr.append(rFonts)
    if color:
        c = OxmlElement("w:color")
        c.set(qn("w:val"), color)
        rPr.append(c)
    if size:
        sz = OxmlElement("w:sz")
        sz.set(qn("w:val"), str(int(size * 2)))
        rPr.append(sz)
    if bold:
        rPr.append(OxmlElement("w:b"))
    if underline:
        u = OxmlElement("w:u")
        u.set(qn("w:val"), "single")
        rPr.append(u)
    run.append(rPr)
    t = OxmlElement("w:t")
    t.set(qn("xml:space"), "preserve")
    t.text = text
    run.append(t)
    hyperlink.append(run)
    paragraph._p.append(hyperlink)


def add_internal_hyperlink(paragraph, text, anchor, color=BLUE, size=None,
                           bold=False, underline=False):
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("w:anchor"), anchor)
    hyperlink.set(qn("w:history"), "1")
    run = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    rFonts = OxmlElement("w:rFonts")
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rFonts.set(qn(attr), "Arial")
    rPr.append(rFonts)
    if color:
        c = OxmlElement("w:color")
        c.set(qn("w:val"), color)
        rPr.append(c)
    if size:
        sz = OxmlElement("w:sz")
        sz.set(qn("w:val"), str(int(size * 2)))
        rPr.append(sz)
    if bold:
        rPr.append(OxmlElement("w:b"))
    if underline:
        u = OxmlElement("w:u")
        u.set(qn("w:val"), "single")
        rPr.append(u)
    run.append(rPr)
    t = OxmlElement("w:t")
    t.set(qn("xml:space"), "preserve")
    t.text = text
    run.append(t)
    hyperlink.append(run)
    paragraph._p.append(hyperlink)


def shade_paragraph(paragraph, fill):
    pPr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    pPr.append(shd)


def set_paragraph_border(paragraph, edge="bottom", color=LIGHT_LINE, size=6, space=4):
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = pPr.find(qn("w:pBdr"))
    if pBdr is None:
        pBdr = OxmlElement("w:pBdr")
        pPr.append(pBdr)
    el = OxmlElement(f"w:{edge}")
    el.set(qn("w:val"), "single")
    el.set(qn("w:sz"), str(size))
    el.set(qn("w:space"), str(space))
    el.set(qn("w:color"), color)
    pBdr.append(el)


def shade_cell(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def add_page_field(paragraph):
    run = paragraph.add_run("Page ")
    set_run_font(run, size=8.5, color=GREY)
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), " PAGE ")
    r = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    rFonts = OxmlElement("w:rFonts")
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rFonts.set(qn(attr), "Arial")
    rPr.append(rFonts)
    c = OxmlElement("w:color")
    c.set(qn("w:val"), GREY)
    rPr.append(c)
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), "17")
    rPr.append(sz)
    r.append(rPr)
    t = OxmlElement("w:t")
    t.text = "1"
    r.append(t)
    fld.append(r)
    paragraph._p.append(fld)


def clear_header_footer(part):
    for p in list(part.paragraphs):
        p._p.getparent().remove(p._p)
    if not part.paragraphs:
        part.add_paragraph()


def setup_page(section):
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.2)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(2.2)
    section.header_distance = Cm(0.9)
    section.footer_distance = Cm(0.9)


def set_page_number_start(section, start=1):
    sectPr = section._sectPr
    existing = sectPr.find(qn("w:pgNumType"))
    if existing is not None:
        sectPr.remove(existing)
    pg = OxmlElement("w:pgNumType")
    pg.set(qn("w:start"), str(start))
    sectPr.append(pg)


def remove_page_number_start(section):
    sectPr = section._sectPr
    existing = sectPr.find(qn("w:pgNumType"))
    if existing is not None:
        sectPr.remove(existing)


def setup_tutorial_header_footer(section):
    section.header.is_linked_to_previous = False
    section.footer.is_linked_to_previous = False
    header = section.header
    clear_header_footer(header)
    hp = header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = hp.add_run("Guided Hands-on Django Tutorial")
    set_run_font(run, size=8.3, color="6B7C8F")
    run.font.all_caps = False
    set_paragraph_border(hp, "bottom", "B8C6D3", 6, 6)

    footer = section.footer
    clear_header_footer(footer)
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    set_paragraph_border(fp, "top", "B8C6D3", 6, 6)
    add_page_field(fp)


def setup_blank_header_footer(section):
    section.header.is_linked_to_previous = False
    section.footer.is_linked_to_previous = False
    clear_header_footer(section.header)
    clear_header_footer(section.footer)


def style_document(doc):
    normal = doc.styles["Normal"]
    normal.font.name = "Arial"
    normal.font.size = Pt(10.2)
    normal.font.color.rgb = RGBColor.from_string("1B2733")
    rPr = normal.element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rFonts.set(qn(attr), "Arial")
    pf = normal.paragraph_format
    pf.space_after = Pt(5)
    pf.space_before = Pt(0)
    pf.line_spacing = 1.16

    for name, size, color, before, after in [
        ("Heading 1", 19.5, NAVY, 0, 10),
        ("Heading 2", 13.8, TEAL, 13, 5),
        ("Heading 3", 11.4, BLUE, 9, 3),
        ("Heading 4", 10.4, BLUE, 6, 2),
    ]:
        st = doc.styles[name]
        st.font.name = "Arial"
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = RGBColor.from_string(color)
        st.paragraph_format.space_before = Pt(before)
        st.paragraph_format.space_after = Pt(after)
        st.paragraph_format.keep_with_next = True
        st.paragraph_format.line_spacing = 1.0
        rPr = st.element.get_or_add_rPr()
        rFonts = rPr.find(qn("w:rFonts"))
        if rFonts is None:
            rFonts = OxmlElement("w:rFonts")
            rPr.insert(0, rFonts)
        for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
            rFonts.set(qn(attr), "Arial")


# Inline rendering ---------------------------------------------------------

def add_text_run(paragraph, text, size=10.2, color="1B2733", bold=False,
                 italic=False, font="Arial"):
    run = paragraph.add_run(text)
    set_run_font(run, name=font, size=size, color=color, bold=bold, italic=italic)
    return run


def add_inline_code(paragraph, text, size=8.8):
    run = paragraph.add_run(text)
    set_run_font(run, name="Courier New", size=size, color="1F3A52")
    rPr = run._element.get_or_add_rPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), "EDF2F6")
    rPr.append(shd)
    return run


def render_inline_docx(paragraph, children, base_size=10.2, color="1B2733"):
    bold = False
    italic = False
    i = 0
    while i < len(children):
        tok = children[i]
        t = tok.type
        if t == "text":
            text = tok.content.replace("\n", " ")
            if text:
                add_text_run(paragraph, text, size=base_size, color=color,
                             bold=bold, italic=italic)
        elif t == "code_inline":
            add_inline_code(paragraph, tok.content, size=min(base_size - 1.1, 8.9))
        elif t == "strong_open":
            bold = True
        elif t == "strong_close":
            bold = False
        elif t == "em_open":
            italic = True
        elif t == "em_close":
            italic = False
        elif t == "softbreak":
            paragraph.add_run(" ")
        elif t == "hardbreak":
            paragraph.add_run().add_break()
        elif t == "image":
            src = tok.attrGet("src")
            alt = tok.content or (tok.attrGet("alt") or "")
            add_image(paragraph, src, alt)
        elif t == "link_open":
            href = tok.attrGet("href") or ""
            j = i + 1
            pieces = []
            while j < len(children) and children[j].type != "link_close":
                if children[j].type in ("text", "code_inline"):
                    pieces.append(children[j].content)
                j += 1
            text = "".join(pieces)
            if href.startswith("#"):
                anchor = href[1:]
                is_toc = anchor == TOC_ID
                if is_toc:
                    anchor = TOC_BOOKMARK
                add_internal_hyperlink(
                    paragraph, text, anchor,
                    color="8A97A6" if is_toc else BLUE,
                    size=7.4 if is_toc else base_size,
                    bold=False, underline=False,
                )
            else:
                add_external_hyperlink(paragraph, text, href, color=BLUE,
                                       size=base_size)
            i = j
        i += 1


def add_image(paragraph, src, alt=""):
    path = (ROOT / src).resolve()
    if not path.exists():
        add_text_run(paragraph, f"[missing image: {src}]", color=CORAL)
        return
    try:
        with Image.open(path) as im:
            width_px, height_px = im.size
    except Exception:
        width_px, height_px = 1600, 900
    max_w_cm = 16.2
    max_h_cm = 17.5
    ratio = height_px / width_px if width_px else 0.56
    width_cm = max_w_cm
    height_cm = width_cm * ratio
    if height_cm > max_h_cm:
        height_cm = max_h_cm
        width_cm = height_cm / ratio
    run = paragraph.add_run()
    run.add_picture(str(path), width=Cm(width_cm))
    # Accessibility: give the inline shape a description in the DOCX XML.
    try:
        inline = run._element.find(".//" + qn("wp:inline"))
        if inline is not None:
            docPr = inline.find(qn("wp:docPr"))
            if docPr is not None:
                docPr.set("descr", alt)
                docPr.set("title", alt[:120])
    except Exception:
        pass


# Block rendering ----------------------------------------------------------

class DocxRenderer:
    def __init__(self, doc, headings, page_map=None):
        self.doc = doc
        self.headings = headings
        self.page_map = page_map or {}
        self.heading_no = 0
        self.bookmark_id = 100
        self.list_stack: list[list] = []
        self.fresh_list_item = False
        self.in_blockquote = 0
        self.first_h1_seen = False
        self.table_rows: list[list[list[Token]]] | None = None
        self.table_header = False

    def new_bookmark_id(self):
        self.bookmark_id += 1
        return self.bookmark_id

    def page_label(self, heading_id, placeholder="00"):
        value = self.page_map.get(heading_id)
        return str(value) if value is not None else placeholder

    def render(self, tokens: list[Token]):
        i = 0
        while i < len(tokens):
            tok = tokens[i]
            t = tok.type
            if t == "heading_open":
                inline = tokens[i + 1]
                self.heading_no += 1
                h = self.headings[self.heading_no - 1]
                level = int(tok.tag[1])
                p = self.doc.add_paragraph(style=f"Heading {min(level, 4)}")
                if level == 1:
                    if self.first_h1_seen:
                        p.paragraph_format.page_break_before = True
                    self.first_h1_seen = True
                    shade_paragraph(p, "F3F7FA")
                    set_paragraph_border(p, "left", GOLD, 24, 10)
                    p.paragraph_format.left_indent = Cm(0.25)
                    p.paragraph_format.right_indent = Cm(0.15)
                add_bookmark(p, h.id, self.new_bookmark_id())
                render_inline_docx(p, inline.children, base_size=19.5 if level == 1 else 13.8 if level == 2 else 11.4 if level == 3 else 10.4,
                                   color=NAVY if level <= 2 else BLUE)
                i += 3
                continue
            if t == "paragraph_open":
                inline = tokens[i + 1]
                if self.in_blockquote and not self.list_stack:
                    p = self.doc.add_paragraph()
                    shade_paragraph(p, CALL_BG)
                    set_paragraph_border(p, "left", GOLD, 18, 8)
                    p.paragraph_format.left_indent = Cm(0.45)
                    p.paragraph_format.right_indent = Cm(0.25)
                    p.paragraph_format.space_before = Pt(2)
                    p.paragraph_format.space_after = Pt(2)
                    render_inline_docx(p, inline.children, base_size=9.6, color="33404D")
                elif self.list_stack:
                    kind, depth, counter = self.list_stack[-1]
                    p = self.doc.add_paragraph()
                    indent = Cm(0.55 + 0.55 * (depth - 1))
                    p.paragraph_format.left_indent = indent
                    p.paragraph_format.first_line_indent = Cm(-0.5)
                    p.paragraph_format.space_after = Pt(2)
                    p.paragraph_format.tab_stops.add_tab_stop(indent, WD_TAB_ALIGNMENT.LEFT)
                    if self.fresh_list_item:
                        if kind == "ul":
                            prefix = "•" if depth == 1 else "◦"
                        else:
                            prefix = f"{counter}."
                        r = p.add_run(prefix)
                        set_run_font(r, size=9.8, color=NAVY, bold=(kind == "ol"))
                        p.add_run("\t")
                        self.fresh_list_item = False
                    render_inline_docx(p, inline.children, base_size=10.0)
                else:
                    if self._is_toc_only(inline.children):
                        p = self.doc.add_paragraph()
                        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
                        p.paragraph_format.space_before = Pt(3)
                        p.paragraph_format.space_after = Pt(10)
                        set_paragraph_border(p, "top", LIGHT_LINE, 4, 4)
                        add_internal_hyperlink(
                            p, "TOC", TOC_BOOKMARK, color="6B7C8F",
                            size=8.0, bold=False, underline=False,
                        )
                        i += 3
                        continue
                    caption = self._is_caption(inline.children)
                    p = self.doc.add_paragraph()
                    if caption:
                        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                        p.paragraph_format.space_after = Pt(10)
                        render_inline_docx(p, inline.children, base_size=8.7,
                                           color=GREY)
                    elif self._is_image_only(inline.children):
                        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                        p.paragraph_format.space_before = Pt(4)
                        p.paragraph_format.space_after = Pt(2)
                        render_inline_docx(p, inline.children, base_size=10.2)
                    else:
                        render_inline_docx(p, inline.children)
                i += 3
                continue
            if t == "fence" or t == "code_block":
                self._code_block(tok)
                i += 1
                continue
            if t == "blockquote_open":
                self.in_blockquote += 1
                i += 1
                continue
            if t == "blockquote_close":
                self.in_blockquote = max(0, self.in_blockquote - 1)
                i += 1
                continue
            if t in ("bullet_list_open", "ordered_list_open"):
                kind = "ul" if t == "bullet_list_open" else "ol"
                depth = len(self.list_stack) + 1
                self.list_stack.append([kind, depth, 0])
                i += 1
                continue
            if t == "list_item_open":
                if self.list_stack and self.list_stack[-1][0] == "ol":
                    self.list_stack[-1][2] += 1
                self.fresh_list_item = True
                i += 1
                continue
            if t == "list_item_close":
                self.fresh_list_item = False
                i += 1
                continue
            if t in ("bullet_list_close", "ordered_list_close"):
                if self.list_stack:
                    self.list_stack.pop()
                i += 1
                continue
            if t == "table_open":
                self._table(tokens, i)
                # skip to table_close
                while i < len(tokens) and tokens[i].type != "table_close":
                    i += 1
                i += 1
                continue
            if t == "hr":
                p = self.doc.add_paragraph()
                set_paragraph_border(p, "bottom", LIGHT_LINE, 6, 2)
                p.paragraph_format.space_before = Pt(12)
                p.paragraph_format.space_after = Pt(12)
                i += 1
                continue
            if t == "html_block":
                i += 1
                continue
            i += 1

    @staticmethod
    def _is_toc_only(children):
        meaningful = [t for t in children if t.type not in ("softbreak", "hardbreak")]
        if len(meaningful) != 3:
            return False
        return (
            meaningful[0].type == "link_open"
            and meaningful[0].attrGet("href") == "#toc"
            and meaningful[1].type == "text"
            and meaningful[1].content.strip() == "TOC"
            and meaningful[2].type == "link_close"
        )

    @staticmethod
    def _is_caption(children):
        text = "".join(t.content for t in children if t.type in ("text", "code_inline")).strip()
        return bool(re.match(r"^(Figure|\*?Figure)\b", text)) or text.startswith("Figure")

    @staticmethod
    def _is_image_only(children):
        meaningful = [t for t in children if t.type not in ("softbreak", "hardbreak")]
        return len(meaningful) == 1 and meaningful[0].type == "image"

    def _code_block(self, tok: Token):
        p = self.doc.add_paragraph()
        shade_paragraph(p, CODE_BG)
        set_paragraph_border(p, "left", BLUE, 18, 8)
        p.paragraph_format.left_indent = Cm(0.35)
        p.paragraph_format.right_indent = Cm(0.2)
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(9)
        p.paragraph_format.line_spacing = 1.0
        lines = tok.content.rstrip("\n").split("\n")
        for idx, line in enumerate(lines):
            run = p.add_run(line if line else " ")
            set_run_font(run, name="Courier New", size=7.8, color="23384D")
            if idx < len(lines) - 1:
                run.add_break(WD_BREAK.LINE)

    def _table(self, tokens, start):
        # Collect row/cell inline children.
        rows: list[list[list[Token]]] = []
        current_row = None
        current_cell = None
        header_flags = []
        i = start
        in_header = False
        while i < len(tokens):
            t = tokens[i].type
            if t == "table_close":
                break
            if t == "thead_open":
                in_header = True
            elif t == "thead_close":
                in_header = False
            elif t == "tr_open":
                current_row = []
                rows.append(current_row)
                header_flags.append(in_header)
            elif t == "th_open" or t == "td_open":
                current_cell = []
                current_row.append(current_cell)
            elif t == "inline":
                if current_cell is not None:
                    current_cell.extend(tokens[i].children)
            elif t == "tr_close":
                current_row = None
            i += 1
        if not rows:
            return
        ncols = max(len(r) for r in rows)
        table = self.doc.add_table(rows=len(rows), cols=ncols)
        table.style = "Table Grid"
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = True
        # widths
        max_widths = [1] * ncols
        for r in rows:
            for c_idx, cell in enumerate(r):
                text = "".join(t.content for t in cell if t.type == "text")
                max_widths[c_idx] = max(max_widths[c_idx], min(len(text), 55))
        total = sum(max_widths)
        for r_idx, row_data in enumerate(rows):
            row = table.rows[r_idx]
            if header_flags[r_idx]:
                trPr = row._tr.get_or_add_trPr()
                tblHeader = OxmlElement("w:tblHeader")
                tblHeader.set(qn("w:val"), "true")
                trPr.append(tblHeader)
            for c_idx in range(ncols):
                cell = row.cells[c_idx]
                cell.width = Cm(max(1.5, 16.4 * max_widths[c_idx] / total))
                if header_flags[r_idx]:
                    shade_cell(cell, NAVY)
                elif r_idx % 2 == 0:
                    shade_cell(cell, "F8FAFC")
                p = cell.paragraphs[0]
                p.paragraph_format.space_after = Pt(1)
                p.paragraph_format.line_spacing = 1.0
                if c_idx < len(row_data):
                    render_inline_docx(p, row_data[c_idx], base_size=8.4,
                                       color="FFFFFF" if header_flags[r_idx] else "1B2733")
        # small spacer
        sp = self.doc.add_paragraph()
        sp.paragraph_format.space_after = Pt(0)
        sp.paragraph_format.line_spacing = Pt(4)


def add_toc_entry(doc, heading: Heading, page_label: str):
    p = doc.add_paragraph()
    p.paragraph_format.tab_stops.add_tab_stop(
        Cm(16.3), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS
    )
    p.paragraph_format.space_after = Pt(1)
    if heading.level == 1:
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.left_indent = Cm(0.0)
        add_internal_hyperlink(p, heading.text, heading.id, color=NAVY,
                               size=10.4, bold=True)
    else:
        p.paragraph_format.left_indent = Cm(0.65)
        heading_text = heading.text
        add_internal_hyperlink(p, heading_text, heading.id, color="30485D",
                               size=9.3, bold=False)
    p.add_run("\t")
    add_internal_hyperlink(p, page_label, heading.id, color=NAVY,
                           size=9.2, bold=heading.level == 1)


def add_front_matter(doc):
    # Title block
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(34)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run("A GUIDED HANDS-ON TUTORIAL  ·  DJANGO 5")
    set_run_font(r, size=8.4, color=GOLD, bold=True)
    r.font.all_caps = True

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(10)
    r = p.add_run(TITLE)
    set_run_font(r, size=34, color=NAVY, bold=True)
    p.paragraph_format.line_spacing = 0.98

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(SUBTITLE)
    set_run_font(r, size=15, color=TEAL, italic=False)

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(16)
    r = p.add_run(TAGLINE)
    set_run_font(r, size=10.5, color=GREY)

    p = doc.add_paragraph()
    set_paragraph_border(p, "bottom", "B8C6D3", 8, 8)
    p.paragraph_format.space_after = Pt(14)
    r = p.add_run(f"{AUTHOR}   ·   {EDITION}")
    set_run_font(r, size=8.8, color=GREY)

    # TOC heading (custom, not an outline heading)
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    add_bookmark(p, TOC_BOOKMARK, 1)
    r = p.add_run("Table of Contents")
    set_run_font(r, size=19, color=NAVY, bold=True)

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run(
        "Every entry links to its section. Page numbers refer to the tutorial proper, "
        "which starts at page 1 after this contents."
    )
    set_run_font(r, size=8.4, color=GREY, italic=True)


def add_index(doc, body_tokens, headings, page_map):
    doc.add_section(WD_SECTION.NEW_PAGE)
    section = doc.sections[-1]
    setup_page(section)
    setup_blank_header_footer(section)
    remove_page_number_start(section)
    # Two-column index.
    sectPr = section._sectPr
    cols = sectPr.find(qn("w:cols"))
    if cols is None:
        cols = OxmlElement("w:cols")
        sectPr.append(cols)
    cols.set(qn("w:num"), "2")
    cols.set(qn("w:space"), "425")

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2)
    add_bookmark(p, INDEX_BOOKMARK, 2)
    r = p.add_run("Index")
    set_run_font(r, size=24, color=NAVY, bold=True)
    p2 = doc.add_paragraph()
    set_paragraph_border(p2, "bottom", NAVY, 8, 4)
    p2.paragraph_format.space_after = Pt(8)
    r = p2.add_run("Section numbers and page numbers are clickable.")
    set_run_font(r, size=8.3, color=GREY, italic=True)

    key_to_heading = {h.key: h for h in headings if h.key and h.level in (1, 2)}
    grouped: dict[str, list[tuple[str, list[Heading]]]] = {}
    for term, keys in INDEX_ENTRIES.items():
        targets = []
        for key in keys:
            h = key_to_heading.get(key)
            if h and h not in targets:
                targets.append(h)
        if not targets:
            continue
        letter = term[0].upper()
        if not letter.isalpha():
            letter = "#"
        grouped.setdefault(letter, []).append((term, targets))

    for letter in sorted(grouped):
        lp = doc.add_paragraph()
        lp.paragraph_format.space_before = Pt(8)
        lp.paragraph_format.space_after = Pt(1)
        lp.paragraph_format.keep_with_next = True
        r = lp.add_run(letter)
        set_run_font(r, size=13, color=GOLD, bold=True)
        set_paragraph_border(lp, "bottom", LIGHT_LINE, 4, 2)
        for term, targets in grouped[letter]:
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.left_indent = Cm(0)
            p.paragraph_format.tab_stops.add_tab_stop(
                Cm(7.55), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS
            )
            add_internal_hyperlink(p, term, targets[0].id, color="1B2733",
                                   size=8.5, bold=False)
            p.add_run("\t")
            # Unique page numbers in tutorial order, each linked to a heading.
            page_targets = []
            seen_pages = set()
            for h in targets:
                label = page_map.get(h.id)
                if label is None:
                    label = "00"
                if label not in seen_pages:
                    seen_pages.add(label)
                    page_targets.append((str(label), h.id))
            for idx, (label, anchor) in enumerate(page_targets):
                if idx:
                    add_text_run(p, ", ", size=8.3, color=GREY)
                add_internal_hyperlink(p, label, anchor, color=BLUE,
                                       size=8.3, bold=False)


def build_docx(body: str, headings: list[Heading], page_map: dict[str, int] | None,
               out_path: Path):
    if not DOCX_AVAILABLE:
        raise RuntimeError(f"python-docx unavailable: {DOCX_IMPORT_ERROR}")
    doc = Document()
    style_document(doc)
    for section in doc.sections:
        setup_page(section)
    setup_blank_header_footer(doc.sections[0])

    add_front_matter(doc)
    for h in toc_headings(headings):
        label = str(page_map.get(h.id, "00")) if page_map else "00"
        add_toc_entry(doc, h, label)

    # Tutorial section
    doc.add_section(WD_SECTION.NEW_PAGE)
    tutorial = doc.sections[-1]
    setup_page(tutorial)
    setup_tutorial_header_footer(tutorial)
    set_page_number_start(tutorial, 1)

    md = md_parser()
    tokens = md.parse(body)
    renderer = DocxRenderer(doc, headings, page_map)
    renderer.render(tokens)

    # Index section
    add_index(doc, tokens, headings, page_map or {})

    # Metadata
    props = doc.core_properties
    props.title = TITLE
    props.subject = SUBTITLE
    props.author = AUTHOR
    props.keywords = "Django, PostgreSQL, API, Swagger, Matplotlib, email, Google Maps, TLS"
    props.comments = "Guided hands-on Django tutorial with working solutions and skeletons."
    doc.save(out_path)


# ---------------------------------------------------------------------------
# Index (Markdown / HTML helpers)
# ---------------------------------------------------------------------------

def build_index_markdown(headings: list[Heading]) -> str:
    key_to_heading = {h.key: h for h in headings if h.key and h.level in (1, 2)}
    grouped: dict[str, list[str]] = {}
    for term, keys in INDEX_ENTRIES.items():
        refs = []
        for key in keys:
            h = key_to_heading.get(key)
            if h:
                refs.append(f"[{key}](#{h.id})")
        if not refs:
            continue
        letter = term[0].upper()
        if not letter.isalpha():
            letter = "#"
        grouped.setdefault(letter, []).append(f"- **{term}** — {', '.join(refs)}")
    out = []
    for letter in sorted(grouped):
        out.append(f"### {letter}")
        out.append("")
        out.extend(grouped[letter])
        out.append("")
    return "\n".join(out)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def write_headings_json(headings):
    BUILD.mkdir(exist_ok=True)
    data = [
        {"id": h.id, "level": h.level, "text": h.text, "key": h.key}
        for h in headings
    ]
    (BUILD / "headings.json").write_text(json.dumps(data, indent=2), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--page-map", type=Path, default=None,
                        help="JSON map produced by extract_page_map.py")
    parser.add_argument("--skip-docx", action="store_true")
    args = parser.parse_args()

    raw = load_raw_body()
    body = append_subsection_toc_links(raw)
    headings, tokens = analyse(body)
    write_headings_json(headings)

    page_map = None
    if args.page_map and args.page_map.exists():
        page_map = json.loads(args.page_map.read_text())
        page_map = {k: int(v) for k, v in page_map.get("pages", page_map).items()}
        for h in headings:
            h.page = page_map.get(h.id)
        print(f"Loaded {len(page_map)} page labels")

    index_md = build_index_markdown(headings)
    index_html = build_index_html(headings)

    md_out = build_markdown(body, headings, index_md)
    (ROOT / "Django_Stock_Tutorial.md").write_text(md_out, encoding="utf-8")
    print("Wrote Markdown")

    html_out = build_html(body, headings, index_html)
    (ROOT / "Django_Stock_Tutorial.html").write_text(html_out, encoding="utf-8")
    print(f"Wrote HTML ({len(html_out)/1024/1024:.1f} MB)")

    if not args.skip_docx:
        build_docx(body, headings, page_map, ROOT / "Django_Stock_Tutorial.docx")
        print("Wrote DOCX")


if __name__ == "__main__":
    main()
