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


def is_toc_sdt(sdt) -> bool:
    gal = sdt.find(f"{qn('w:sdtPr')}/{qn('w:docPartObj')}/{qn('w:docPartGallery')}")
    return gal is not None and "content" in (gal.get(qn("w:val")) or "").lower()


def iter_block_items(doc, parent=None, in_toc=False):
    """Paragraphs and tables in document order, including those inside content controls
    (w:sdt). Word and Google Docs put a table of contents in one; python-docx's
    doc.paragraphs skips them. Yields (block, in_toc)."""
    parent = doc.element.body if parent is None else parent
    for child in parent.iterchildren():
        if child.tag == qn("w:p"):
            yield Paragraph(child, doc), in_toc
        elif child.tag == qn("w:tbl"):
            yield Table(child, doc), in_toc
        elif child.tag == qn("w:sdt"):
            content = child.find(qn("w:sdtContent"))
            if content is not None:
                yield from iter_block_items(doc, content, in_toc or is_toc_sdt(child))


def toc_entry(par):
    """(level, text, page or None) for a static table-of-contents line."""
    name = (par.style.name or "").lower() if par.style is not None else ""
    m = re.match(r"toc\s*(\d)", name)
    if m:
        level = int(m.group(1))
    else:
        ind = par._p.find(f"{qn('w:pPr')}/{qn('w:ind')}")
        start = 0
        if ind is not None:
            start = int(ind.get(qn("w:start")) or ind.get(qn("w:left")) or 0)
        level = 1 + round(start / 360)
    parts = [p.strip() for p in par.text.split("\t") if p.strip()]
    if not parts:
        return None
    page = None
    if len(parts) > 1 and re.fullmatch(r"\d+", parts[-1]):
        page = parts.pop()
    text = re.sub(r"[.\u2026\s]+$", "", " ".join(parts)).strip()
    return (level, text, page) if text else None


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


def to_markdown(doc, toc_out: list | None = None, headings_out: list | None = None) -> str:
    """toc_out / headings_out, when given, collect the static TOC lines and the headings
    for format_report's comparison."""
    lines, toc, toc_at, heads = [], [], None, []
    for block, in_toc in iter_block_items(doc):
        if in_toc and isinstance(block, Paragraph):
            e = toc_entry(block)
            if e and e[1] not in ("תוכן עניינים", "Table of Contents", "Contents"):
                if toc_at is None:
                    toc_at = len(lines)
                toc.append(e)
            continue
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
            heads.append((1, text.rstrip(":.").strip(), toc_at is not None))
        elif lvl:
            lines.append("#" * lvl + " " + text)
            heads.append((lvl, text, toc_at is not None))
        else:
            pf = block.paragraph_format
            left = pf.left_indent or 0
            first = pf.first_line_indent or 0
            md = run_md(block).strip()
            if left and left > 0 and not first and len(text.split()) >= 40:
                md = "> " + md
            lines.append(md)
        lines.append("")
    if toc:
        # The static TOC as a note (the builder makes its own TOC). Turn the entries that
        # aren't written into planned lines, <!-- toc N: ... -->, where they belong.
        note = " | ".join(f"{lv} {t}" + (f" (p. {pg})" if pg else "") for lv, t, pg in toc)
        lines[toc_at:toc_at] = [f"<!-- original TOC: {note} -->", ""]
    if toc_out is not None:
        toc_out.extend(toc)
    if headings_out is not None:
        headings_out.extend(heads)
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


A_NS = "{http://schemas.openxmlformats.org/drawingml/2006/main}"


def theme_bidi_fonts(doc) -> dict:
    """{'minorBidi': name, 'majorBidi': name} from the theme: the Hebrew script font, else the cs font."""
    out = {}
    try:
        from docx.opc.constants import RELATIONSHIP_TYPE as RT
        from lxml import etree
        root = etree.fromstring(doc.part.part_related_by(RT.THEME).blob)
    except Exception:  # no theme part
        return out
    for kind in ("minor", "major"):
        el = root.find(f".//{A_NS}{kind}Font")
        if el is None:
            continue
        hebr = el.find(f"{A_NS}font[@script='Hebr']")
        cs = el.find(f"{A_NS}cs")
        name = (hebr.get("typeface") if hebr is not None else "") or (cs.get("typeface") if cs is not None else "")
        if name:
            out[f"{kind}Bidi"] = name
    return out


def _cs_from_rpr(rpr, theme: dict):
    if rpr is None:
        return None
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        return None
    if rf.get(qn("w:cs")):
        return rf.get(qn("w:cs"))
    th = rf.get(qn("w:cstheme"))
    if th:
        return theme.get(th, f"theme:{th}")
    return None


def hebrew_font(doc, par, run, theme: dict):
    """The font Word uses for Hebrew text in this run: run → character style → paragraph style
    chain → document defaults. None when nothing sets it (Word then falls back to its own default,
    usually Times New Roman or Arial, not the profile's font)."""
    rpr = run._r.rPr
    name = _cs_from_rpr(rpr, theme)
    if name:
        return name
    if rpr is not None and rpr.find(qn("w:rStyle")) is not None:
        try:
            st = doc.styles.get_by_id(rpr.find(qn("w:rStyle")).get(qn("w:val")))
        except Exception:
            st = None
        while st is not None and not name:
            name = _cs_from_rpr(st.element.rPr, theme); st = st.base_style
        if name:
            return name
    st = par.style
    while st is not None:
        name = _cs_from_rpr(st.element.rPr, theme)
        if name:
            return name
        st = st.base_style
    dd = doc.styles.element.find(f"{qn('w:docDefaults')}/{qn('w:rPrDefault')}/{qn('w:rPr')}")
    return _cs_from_rpr(dd, theme)


def coloured_runs(doc) -> list[str]:
    """Text of runs with a background shading or highlight (leftover review colours)."""
    hits = []
    for par in doc.paragraphs:
        for r in par.runs:
            rpr = r._r.rPr
            if rpr is None or not r.text.strip():
                continue
            shd = rpr.find(qn("w:shd"))
            fill = (shd.get(qn("w:fill")) or "").lower() if shd is not None else ""
            if rpr.find(qn("w:highlight")) is not None or fill not in ("", "auto", "ffffff"):
                hits.append(r.text.strip())
    return hits


def header_text(section) -> str:
    """Header text without the page-number field result."""
    out = []
    for p in section.header._element.iter(qn("w:p")):
        in_field = False
        for el in p.iter():
            if el.tag == qn("w:fldChar"):
                in_field = el.get(qn("w:fldCharType")) in ("begin", "separate")
            elif el.tag == qn("w:t") and not in_field:
                out.append(el.text or "")
    return re.sub(r"\s+", " ", "".join(out)).strip()


def norm_heading(s: str) -> str:
    return re.sub(r"[\s:.?!,\"'״׳]+", " ", s).strip()


def toc_report(toc: list, heads: list) -> list[str]:
    notes = []
    heads = [(lv, t) for lv, t, after_toc in heads if after_toc]  # the title page comes before the TOC
    head_set = {norm_heading(t) for _, t in heads}
    toc_set = {norm_heading(t) for _, t, _ in toc}
    for lv, t, pg in toc:
        if pg and norm_heading(t) not in head_set:
            notes.append(f"TOC entry \"{t}\" (page {pg}) matches no heading in the body: use one wording in both")
    for lv, t in heads:
        if lv <= 3 and norm_heading(t) not in toc_set and t not in ("תוכן עניינים", "Table of Contents"):
            notes.append(f"heading \"{t}\" (level {lv}) is missing from the table of contents")
    return notes


def format_report(doc, profile: dict, lang: str, toc: list | None = None, heads: list | None = None) -> list[str]:
    notes = []
    theme = theme_bidi_fonts(doc)
    if toc and heads is not None:
        notes += toc_report(toc, heads)
    rh_rule = profile.get("running_head", {})
    for i, s in enumerate(doc.sections, 1):
        rh = header_text(s)
        if rh and not re.fullmatch(r"[\d\s]*", rh):
            limit = rh_rule.get("max_chars")
            if limit and len(rh) > limit:
                notes.append(f"section {i}: running head \"{rh}\" has {len(rh)} characters (the profile allows {limit})")
            elif not rh_rule.get("required", False):
                notes.append(f"section {i}: running head \"{rh}\" in the header; the profile doesn't require one "
                             "(keep it only if the lecturer asked)")
    shaded = coloured_runs(doc)
    if shaded:
        sample = "; ".join(dict.fromkeys(shaded))[:120]
        notes.append(f"{len(shaded)} run(s) with background shading or highlight (leftover review colours?): {sample}")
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
            if HEB.search(r.text):
                name = hebrew_font(doc, par, r, theme) or "(not set: Word's default)"
            else:
                rf = r._r.rPr.rFonts if r._r.rPr is not None and r._r.rPr.rFonts is not None else None
                name = rf.get(qn("w:ascii")) if rf is not None else None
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
        if in_refs and t and (heading_level(par) or t.split(":")[0].split(" ")[0] in profile["labels"][lang]["appendix"]):
            break  # the next section (appendix) ends the reference list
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
    toc, heads = [], []
    md = to_markdown(doc, toc, heads)
    lang = args.lang or detect_lang(md)
    header = f"---\nlang: {lang}\n---\n\n"
    if args.output:
        Path(args.output).write_text(header + md, encoding="utf-8")
        print(f"wrote {args.output}")
    else:
        print(header + md)
    if args.format_report:
        profile = load_profile(args.profile or default_profile_id())
        notes = format_report(doc, profile, lang, toc, heads)
        print(f"\nLayout check (profile={profile['id']}, lang={lang}): {len(notes)} issue(s)")
        for n in notes:
            print(" -", n)


if __name__ == "__main__":
    main()
