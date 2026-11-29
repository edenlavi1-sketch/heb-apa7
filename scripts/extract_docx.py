#!/usr/bin/env python3
"""
extract_docx.py - read an existing Word paper for review.

1. Converts it to the Markdown draft syntax used by build_docx.py / lint_apa.py
   (headings, *italic*, **bold**, pipe tables, one reference per line).
2. With --format-report, checks the Word layout itself against the profile:
   margins, fonts, line spacing, first-line and hanging indents, paragraph
   spacing, justification, page numbers.

Usage
    python extract_docx.py paper.docx -o draft.md [--format-report] [--profile tau-social-work]
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_docx import HEB, default_profile_id, detect_lang, load_profile  # noqa: E402

try:
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    from docx.table import Table
    from docx.text.paragraph import Paragraph
except ImportError:  # pragma: no cover
    sys.exit("python-docx is required: pip install python-docx")

EMU_PER_CM = 360000


def run_md(par) -> str:
    out = []
    for r in par.runs:
        t = r.text.replace("*", "\\*")
        if not t:
            continue
        b, i = bool(r.bold), bool(r.italic)
        lead = t[: len(t) - len(t.lstrip())]
        trail = t[len(t.rstrip()):]
        core = t.strip()
        if core and (b or i):
            mark = "***" if b and i else "**" if b else "*"
            out.append(f"{lead}{mark}{core}{mark}{trail}")
        else:
            out.append(t)
    s = "".join(out)
    return re.sub(r"\*\*\*\*|(?<!\*)\*\*(?!\*)(?=\*\*)", "", s)  # merge adjacent marks


def iter_block_items(doc):
    body = doc.element.body
    for child in body.iterchildren():
        if child.tag == qn("w:p"):
            yield Paragraph(child, doc)
        elif child.tag == qn("w:tbl"):
            yield Table(child, doc)


def heading_level(par) -> int:
    name = (par.style.name or "").lower() if par.style is not None else ""
    m = re.match(r"(?:heading|כותרת)\s*(\d)", name)
    if m:
        return int(m.group(1))
    runs = [r for r in par.runs if r.text.strip()]
    text = par.text.strip()
    if not runs or len(text) > 120 or text.endswith((":",)):
        return 0
    all_bold = all(r.bold for r in runs)
    all_italic = all(r.italic for r in runs)
    if all_bold and par.alignment == WD_ALIGN_PARAGRAPH.CENTER:
        return 1
    if all_bold and not text.endswith("."):
        return 3 if all_italic else 2
    return 0


SECTION_LABELS = {"רשימת מקורות", "מקורות", "ביבליוגרפיה", "References", "Reference", "Bibliography",
                  "תקציר", "Abstract"}


def to_markdown(doc) -> str:
    lines = []
    for block in iter_block_items(doc):
        if isinstance(block, Table):
            rows = [[c.text.strip().replace("|", "/") for c in row.cells] for row in block.rows]
            if rows:
                lines.append("| " + " | ".join(rows[0]) + " |")
                lines.append("|" + "---|" * len(rows[0]))
                for r in rows[1:]:
                    lines.append("| " + " | ".join(r) + " |")
                lines.append("")
            continue
        text = block.text.strip()
        if not text:
            continue
        lvl = heading_level(block)
        if text.rstrip(":.").strip() in SECTION_LABELS:
            lines.append("# " + text.rstrip(":.").strip())
        elif lvl:
            lines.append("#" * lvl + " " + text)
        else:
            pf = block.paragraph_format
            left = pf.left_indent or 0
            first = pf.first_line_indent or 0
            md = run_md(block).strip()
            if left and left > 0 and not first and len(text.split()) >= 40:
                md = "> " + md
            lines.append(md)
        lines.append("")
    return "\n".join(lines).strip() + "\n"


# ----------------------------------------------------------------------------
# Layout report
# ----------------------------------------------------------------------------
def cm(v) -> float:
    return round((v or 0) / EMU_PER_CM, 2)


def effective(par, attr):
    v = getattr(par.paragraph_format, attr)
    st = par.style
    while v is None and st is not None:
        v = getattr(st.paragraph_format, attr)
        st = st.base_style
    return v


def format_report(doc, profile: dict, lang: str) -> list[str]:
    notes = []
    want_m = profile["margins_cm"]
    for i, s in enumerate(doc.sections, 1):
        for side in ("top_margin", "bottom_margin", "left_margin", "right_margin"):
            got = cm(getattr(s, side))
            if abs(got - want_m) > 0.05:
                notes.append(f"section {i}: {side.replace('_', ' ')} is {got} cm (expected {want_m} cm)")
        hdr = s.header
        has_page = any("PAGE" in (el.text or "") for el in hdr._element.iter(qn("w:instrText"))) or \
            any("PAGE" in (el.get(qn("w:instr")) or "") for el in hdr._element.iter(qn("w:fldSimple")))
        if profile["page_numbers"].get("show") and not has_page:
            notes.append(f"section {i}: no page-number field in the header")

    want_font = profile["fonts"][lang]["name"]
    want_size = profile["fonts"][lang]["size"]
    fonts, sizes = {}, {}
    body_pars = []
    justified = 0
    abstract_labels = set(profile["labels"][lang]["abstract"])
    prev_text = ""
    for par in doc.paragraphs:
        if not par.text.strip():
            continue
        after_abstract_heading = prev_text in abstract_labels
        prev_text = par.text.strip()
        for r in par.runs:
            if not r.text.strip():
                continue
            rf = r._r.rPr.rFonts if r._r.rPr is not None and r._r.rPr.rFonts is not None else None
            name = None
            if rf is not None:
                name = rf.get(qn("w:cs")) if HEB.search(r.text) else rf.get(qn("w:ascii"))
            name = name or r.font.name or (par.style.font.name if par.style is not None else None)
            if name:
                fonts[name] = fonts.get(name, 0) + 1
            if r.font.size:
                sizes[r.font.size.pt] = sizes.get(r.font.size.pt, 0) + 1
        if effective(par, "alignment") == WD_ALIGN_PARAGRAPH.JUSTIFY:
            justified += 1
        if len(par.text.split()) > 25 and not after_abstract_heading:  # the abstract is not indented
            body_pars.append(par)
    other = {f: n for f, n in fonts.items() if f != want_font and not (lang == "he" and f == profile["fonts"]["en"]["name"])}
    if other:
        notes.append(f"fonts other than {want_font}: {other}")
    bad_sizes = {s: n for s, n in sizes.items() if s != want_size}
    if bad_sizes:
        notes.append(f"font sizes other than {want_size} pt (explicit run sizes): {bad_sizes}")
    if justified:
        notes.append(f"{justified} paragraph(s) justified on both sides; align to the {'right' if lang == 'he' else 'left'} only")

    want_ls = profile["line_spacing"]
    want_fi = profile["first_line_indent_cm"]
    no_indent = wrong_ls = spaced = 0
    for par in body_pars:
        ls = effective(par, "line_spacing")
        if isinstance(ls, float) and abs(ls - want_ls) > 0.05:
            wrong_ls += 1
        elif ls is not None and not isinstance(ls, float):
            wrong_ls += 1  # exact/at-least spacing in points
        fi = effective(par, "first_line_indent")
        li = effective(par, "left_indent")
        block_quote = li is not None and li > 0 and not fi
        if not block_quote and (fi is None or abs(cm(fi) - want_fi) > 0.15):
            if not (fi is not None and fi < 0):  # hanging indent (references) is fine
                no_indent += 1
        sa = effective(par, "space_after")
        sb = effective(par, "space_before")
        if (sa and sa.pt > 0) or (sb and sb.pt > 0):
            spaced += 1
    if wrong_ls:
        notes.append(f"{wrong_ls} body paragraph(s) not at line spacing {want_ls}")
    if no_indent:
        notes.append(f"{no_indent} body paragraph(s) without a {want_fi} cm first-line indent")
    if spaced:
        notes.append(f"{spaced} body paragraph(s) with space before/after; APA uses none")

    # references: hanging indent
    labels = profile["labels"][lang]["references"]
    in_refs, no_hang = False, 0
    for par in doc.paragraphs:
        t = par.text.strip()
        if t.rstrip(".:") in labels:
            in_refs = True
            continue
        if in_refs and t:
            fi = effective(par, "first_line_indent")
            if fi is None or fi >= 0:
                no_hang += 1
    if no_hang:
        notes.append(f"{no_hang} reference entr(y/ies) without a hanging indent ({profile['hanging_indent_cm']} cm)")
    return notes


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input")
    ap.add_argument("-o", "--output", help="write the Markdown draft here (default: stdout)")
    ap.add_argument("--format-report", action="store_true", help="also check Word layout against the profile")
    ap.add_argument("--profile")
    ap.add_argument("--lang", choices=["he", "en"])
    args = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    doc = Document(args.input)
    md = to_markdown(doc)
    lang = args.lang or detect_lang(md)
    header = f"---\nlang: {lang}\n---\n\n"
    if args.output:
        Path(args.output).write_text(header + md, encoding="utf-8")
        print(f"wrote {args.output}")
    else:
        print(header + md)
    if args.format_report:
        profile = load_profile(args.profile or default_profile_id())
        notes = format_report(doc, profile, lang)
        print(f"\nLayout check (profile={profile['id']}, lang={lang}): {len(notes)} issue(s)")
        for n in notes:
            print(" -", n)


if __name__ == "__main__":
    main()
