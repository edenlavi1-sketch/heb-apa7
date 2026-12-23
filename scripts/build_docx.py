#!/usr/bin/env python3
"""
build_docx.py - turn a Markdown draft into an APA 7 Word document.

Hebrew drafts become right-to-left documents (Hebrew font, right-aligned,
Hebrew references listed before English ones). English drafts become standard
left-to-right APA papers. Every layout decision (fonts, spacing, indents,
title page, table of contents, labels) comes from a profile JSON in
../profiles/<id>.json, so switching institution rules is one flag.

Usage
    python build_docx.py draft.md -o paper.docx
    python build_docx.py draft.md -o paper.docx --profile apa7-student --lang en

Draft syntax (see SKILL.md for the full reference)
    ---                         front matter: title-page fields + options
    title: ...
    ---
    # Level 1 ... ##### Level 5 headings (levels 4-5 are run-in)
    Plain paragraphs separated by blank lines (*italic*, **bold**)
    > block quotation (40+ words)
    - list item / 1. list item
    **Table 1** / *Title* / pipe table / *Note.* ...
    ![alt](image.png)
    \\pagebreak
    # References   (one entry per line; sorted automatically)

Requires: python-docx  (pip install python-docx)
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

from collections import defaultdict
from copy import deepcopy
from datetime import datetime, timezone

sys.path.insert(0, str(Path(__file__).resolve().parent))
import review_markup as rm  # noqa: E402

try:
    from docx import Document
    from docx.enum.section import WD_ORIENT  # noqa: F401  (import check)
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_COLOR_INDEX, WD_TAB_ALIGNMENT
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor
except ImportError:  # pragma: no cover
    sys.exit("python-docx is required: pip install python-docx")

SKILL_DIR = Path(__file__).resolve().parent.parent
PROFILES_DIR = SKILL_DIR / "profiles"

# Logical alignment. Word treats left/right in a right-to-left (bidi)
# paragraph as start/end, so the same values work for Hebrew and English.
START = WD_ALIGN_PARAGRAPH.LEFT
END = WD_ALIGN_PARAGRAPH.RIGHT
CENTER = WD_ALIGN_PARAGRAPH.CENTER

HEB = re.compile(r"[֐-׿יִ-ﭏ]")
LTR_LETTER = re.compile(r"[A-Za-zÀ-ɏͰ-Ͽ]")
STRONG = re.compile(r"[A-Za-zÀ-ɏͰ-Ͽ֐-׿יִ-ﭏ]")
ABBREV_END = re.compile(
    r"(?:\b(?:al|ed|eds|Ed|Eds|p|pp|Vol|Vols|No|Rev|Trans|Suppl|Pt|ca|n\.d)|\b[A-Z])\.$"
)
FINALS = str.maketrans("ךםןףץ", "כמנפצ")
# <!-- toc 2: Planned section --> : a table-of-contents line for a section not written yet
TOC_ENTRY = re.compile(r"^<!--\s*toc\s*([1-3])\s*:\s*(.+?)\s*-->$", re.I)
# ה-90, מ-30: a Hebrew prefix glued to a number by a hyphen
PREFIX_HYPHEN = re.compile(r"([\u05d0-\u05ea])-(?=\d)")
# LTR spans (citations, names) up to this length are kept on one line inside Hebrew text,
# so a line wrap can't leave the closing parenthesis beside the wrong word.
NOWRAP_LTR_MAX = 80
NBSP = "\u00a0"
NBHY = "\u2011"  # written to Word as <w:noBreakHyphen/>


# --------------------------------------------------------------------------
# Profile / config
# --------------------------------------------------------------------------
def default_profile_id() -> str:
    env = os.environ.get("HEB_APA7_PROFILE")
    if env:
        return env
    cfg = SKILL_DIR / "config.json"
    if cfg.exists():
        return json.loads(cfg.read_text(encoding="utf-8")).get("default_profile", "tau-social-work")
    return "tau-social-work"


def load_profile(ref: str) -> dict:
    p = Path(ref)
    if not p.suffix:
        p = PROFILES_DIR / f"{ref}.json"
    if not p.exists():
        avail = ", ".join(sorted(x.stem for x in PROFILES_DIR.glob("*.json")))
        sys.exit(f"Profile not found: {ref}. Available: {avail}")
    return json.loads(p.read_text(encoding="utf-8"))


# --------------------------------------------------------------------------
# Markdown parsing
# --------------------------------------------------------------------------
def split_front_matter(text: str) -> tuple[dict, str]:
    meta: dict = {}
    if text.startswith("﻿"):
        text = text[1:]
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            for line in text[3:end].splitlines():
                if ":" in line and not line.strip().startswith("#"):
                    k, v = line.split(":", 1)
                    meta[k.strip().lower()] = v.strip().strip('"').strip("'") if v.strip()[:1] in "\"'" and v.strip()[-1:] in "\"'" else v.strip()
            text = text[end + 4:]
    return meta, text


TABLE_ROW = re.compile(r"^\s*\|.*\|\s*$")
TABLE_SEP = re.compile(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$")
LIST_ITEM = re.compile(r"^\s*(?:[-•]|\d+[.)])\s+")
IMAGE = re.compile(r"^!\[(.*?)\]\((.+?)\)\s*$")


def parse_blocks(body: str) -> list[tuple]:
    """Split the draft into blocks: heading, para, quote, list, table, image, pagebreak."""
    blocks: list[tuple] = []
    lines = body.splitlines()
    i, n = 0, len(lines)
    para: list[str] = []

    def flush():
        if para:
            blocks.append(("para", " ".join(s.strip() for s in para)))
            para.clear()

    while i < n:
        line = lines[i]
        s = line.strip()
        if not s:
            flush(); i += 1; continue
        if s in ("\\pagebreak", "\\newpage", "<!-- pagebreak -->"):
            flush(); blocks.append(("pagebreak",)); i += 1; continue
        m = TOC_ENTRY.match(s)
        if m:
            flush(); blocks.append(("toc_entry", int(m.group(1)), m.group(2).strip())); i += 1; continue
        if s.startswith("<!--"):
            # a note to the writer: not printed
            flush()
            while i < n and "-->" not in lines[i]:
                i += 1
            i += 1
            continue
        m = re.match(r"^(#{1,5})\s+(.*)$", s)
        if m:
            flush(); blocks.append(("heading", len(m.group(1)), m.group(2).strip())); i += 1; continue
        if s.startswith(">"):
            flush()
            q = []
            while i < n and lines[i].strip().startswith(">"):
                q.append(lines[i].strip()[1:].strip()); i += 1
            blocks.append(("quote", " ".join(x for x in q if x)))
            continue
        if TABLE_ROW.match(line):
            flush()
            rows = []
            while i < n and TABLE_ROW.match(lines[i]):
                if not TABLE_SEP.match(lines[i]):
                    cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                    rows.append(cells)
                i += 1
            blocks.append(("table", rows))
            continue
        m = IMAGE.match(s)
        if m:
            flush(); blocks.append(("image", m.group(1), m.group(2))); i += 1; continue
        if LIST_ITEM.match(line) and not s.startswith("**") and not re.match(r"^\*[^ ]", s):
            flush()
            items = []
            while i < n and lines[i].strip() and (LIST_ITEM.match(lines[i]) or (items and lines[i].startswith("  "))):
                if LIST_ITEM.match(lines[i]):
                    items.append(lines[i].strip())
                else:
                    items[-1] += " " + lines[i].strip()
                i += 1
            blocks.append(("list", items))
            continue
        para.append(line); i += 1
    flush()
    return blocks


INLINE = re.compile(r"\*\*\*(.+?)\*\*\*|\*\*(.+?)\*\*|\*(.+?)\*")


def parse_inline(text: str) -> list[tuple[str, bool, bool]]:
    """Return [(text, bold, italic)] from *italic*, **bold**, ***both***. Use \\* for a literal star."""
    text = text.replace("\\*", "")
    out, pos = [], 0
    for m in INLINE.finditer(text):
        if m.start() > pos:
            out.append((text[pos:m.start()], False, False))
        if m.group(1) is not None:
            out.append((m.group(1), True, True))
        elif m.group(2) is not None:
            out.append((m.group(2), True, False))
        else:
            out.append((m.group(3), False, True))
        pos = m.end()
    if pos < len(text):
        out.append((text[pos:], False, False))
    return [(t.replace("", "*"), b, it) for t, b, it in out if t]


def strip_markup(text: str) -> str:
    """Plain text of the corrected version: review marks accepted, emphasis removed."""
    return "".join(t for t, _, _ in parse_inline(rm.resolve(text, "accept")))


def first_strong_is_hebrew(text: str) -> bool:
    m = STRONG.search(text)
    return bool(m and HEB.match(m.group(0)))


# --------------------------------------------------------------------------
# Bidi: find left-to-right spans (English names, citations, stats, URLs)
# inside a Hebrew paragraph so they get their own LTR runs.
# --------------------------------------------------------------------------
def ltr_mask(s: str) -> list[bool]:
    n = len(s)
    mask = [False] * n
    i = 0
    while i < n:
        if not LTR_LETTER.match(s[i]):
            i += 1
            continue
        last, k = i, i
        while k < n:
            c = s[k]
            if HEB.match(c):
                break
            if c in "([":
                prev = s[k - 1] if k else ""
                close = s.find(")" if c == "(" else "]", k)
                # statistics like t(34) or F(1, 120): bracket glued to a letter/digit
                if prev and (LTR_LETTER.match(prev) or prev.isdigit() or prev in "²³") and close != -1 \
                        and not HEB.search(s[k:close]):
                    k = close
                    last = k
                    k += 1
                    continue
                break
            if c in ")]":
                break
            if LTR_LETTER.match(c) or c.isdigit() or c in "%²³":
                last = k
            k += 1
        end = last
        if end + 1 < n and s[end + 1] == "." and ABBREV_END.search(s[i:end + 2]):
            # A lone capital is an initial ("J. Smith") only when English text follows;
            # otherwise it ends a Hebrew sentence ("בציר ה-Y.") and the period stays RTL.
            nxt = s[end + 2:].lstrip()[:1]
            if not re.search(r"\b[A-Z]\.$", s[i:end + 2]) or (nxt and LTR_LETTER.match(nxt)):
                end += 1
        for t in range(i, end + 1):
            mask[t] = True
        i = end + 1
    return mask


def segments(text: str, rtl_paragraph: bool) -> list[tuple[str, bool, bool, bool]]:
    """[(text, bold, italic, rtl)] with LTR spans split out of RTL paragraphs."""
    chars = []
    for t, b, it in parse_inline(text):
        chars.extend((c, b, it) for c in t)
    plain = "".join(c for c, _, _ in chars)
    mask = ltr_mask(plain) if rtl_paragraph else [True] * len(plain)
    if rtl_paragraph:
        # short LTR spans: spaces become no-break spaces (see NOWRAP_LTR_MAX)
        i, n = 0, len(plain)
        while i < n:
            if not mask[i]:
                i += 1; continue
            j = i
            while j < n and mask[j]:
                j += 1
            if j - i <= NOWRAP_LTR_MAX:
                for k in range(i, j):
                    if chars[k][0] in " -":
                        chars[k] = (NBSP if chars[k][0] == " " else NBHY,) + chars[k][1:]
            i = j
    out: list[list] = []
    for (c, b, it), ltr in zip(chars, mask):
        rtl = rtl_paragraph and not ltr
        if out and out[-1][1:] == [b, it, rtl]:
            out[-1][0] += c
        else:
            out.append([c, b, it, rtl])
    return [tuple(x) for x in out]


# --------------------------------------------------------------------------
# Word helpers
# --------------------------------------------------------------------------
def set_rfonts(rpr, en_font: str, he_font: str):
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for attr in list(rfonts.attrib):
        if attr.endswith("Theme"):
            del rfonts.attrib[attr]
    rfonts.set(qn("w:ascii"), en_font)
    rfonts.set(qn("w:hAnsi"), en_font)
    rfonts.set(qn("w:eastAsia"), en_font)
    rfonts.set(qn("w:cs"), he_font)


def set_bidi(paragraph, on: bool):
    ppr = paragraph._p.get_or_add_pPr()
    existing = ppr.find(qn("w:bidi"))
    if on and existing is None:
        el = OxmlElement("w:bidi")
        ppr.insert_element_before(
            el, "w:adjustRightInd", "w:snapToGrid", "w:spacing", "w:ind", "w:contextualSpacing",
            "w:mirrorIndents", "w:suppressOverlap", "w:jc", "w:textDirection", "w:textAlignment",
            "w:textboxTightWrap", "w:outlineLvl", "w:divId", "w:cnfStyle", "w:rPr", "w:sectPr",
            "w:pPrChange")
    elif not on and existing is not None:
        ppr.remove(existing)


def add_field(paragraph, instr: str, placeholder: str = "", rtl: bool = False):
    def run_with(el):
        r = paragraph.add_run()
        if rtl:
            r.font.rtl = True
        r._r.append(el)
        return r

    b = OxmlElement("w:fldChar"); b.set(qn("w:fldCharType"), "begin"); run_with(b)
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = f" {instr} "; run_with(it)
    s = OxmlElement("w:fldChar"); s.set(qn("w:fldCharType"), "separate"); run_with(s)
    if placeholder:
        r = paragraph.add_run(placeholder)
        if rtl:
            r.font.rtl = True
    e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "end"); run_with(e)


def add_toc_entry(paragraph, level: int, text: str, rtl: bool = False):
    """Hidden TC field: a TOC line without a page number (for sections not written yet).
    The TOC field needs the \\f switch to collect it."""
    text = text.replace('"', "''")
    for kind in ("begin", "instr", "end"):
        r = paragraph.add_run()
        if rtl:
            r.font.rtl = True
        if kind == "instr":
            el = OxmlElement("w:instrText"); el.set(qn("xml:space"), "preserve")
            el.text = f' TC "{text}" \\l {level} \\n '
        else:
            el = OxmlElement("w:fldChar"); el.set(qn("w:fldCharType"), kind)
        r._r.append(el)


def nobreak_hyphens(body):
    """Hyphens that must not break a line become Word non-breaking hyphens: those
    marked NBHY inside short LTR spans ("in press-a") and ה-90 / מ-30, where a Hebrew
    prefix is glued to a number."""
    for r in list(body.iter(qn("w:r"))):
        ts = r.findall(qn("w:t"))
        if len(ts) != 1 or not ts[0].text:
            continue
        text = PREFIX_HYPHEN.sub(r"\1" + NBHY, ts[0].text)
        if NBHY not in text:
            continue
        chunks = text.split(NBHY)
        parent, idx = r.getparent(), r.getparent().index(r)
        new = []
        for j, text in enumerate(chunks):
            if text:
                nr = deepcopy(r)
                for t in nr.findall(qn("w:t")):
                    nr.remove(t)
                t = OxmlElement("w:t"); t.set(qn("xml:space"), "preserve"); t.text = text
                nr.append(t)
                new.append(nr)
            if j < len(chunks) - 1:
                hr = deepcopy(r)
                for t in hr.findall(qn("w:t")):
                    hr.remove(t)
                hr.append(OxmlElement("w:noBreakHyphen"))
                new.append(hr)
        parent.remove(r)
        for k, nr in enumerate(new):
            parent.insert(idx + k, nr)


def set_cell_borders(cell, **edges):
    tcpr = cell._tc.get_or_add_tcPr()
    borders = tcpr.find(qn("w:tcBorders"))
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tcpr.append(borders)
    for edge, on in edges.items():
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single" if on else "nil")
        if on:
            el.set(qn("w:sz"), "6"); el.set(qn("w:space"), "0"); el.set(qn("w:color"), "000000")
        borders.append(el)


# --------------------------------------------------------------------------
# Builder
# --------------------------------------------------------------------------
class Builder:
    def __init__(self, profile: dict, lang: str, meta: dict, base_dir: Path, sort_refs: bool,
                 changes: str = "accept"):
        self.changes = changes  # track | color | accept | reject
        self.review_items: list[tuple[str, str]] = []  # (category, severity) per change
        self.rev_id = 1000
        self.date = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        self.anchor_par = None  # paragraph that carries the review summary comment
        self.p = profile
        self.lang = lang
        self.meta = meta
        self.base_dir = base_dir
        self.sort_refs = sort_refs
        self.labels = profile["labels"][lang]
        self.doc = Document()
        self.rtl_doc = lang == "he"
        self.runin: list | None = None  # pending level-4/5 heading
        self.mode = "body"  # body | abstract | references
        self.refs: list[str] = []
        self.first_body_seen = False
        self.after_label = False  # just wrote a **Table N** label
        self.after_table = False
        self._setup()

    # ---- setup ---------------------------------------------------------
    def _setup(self):
        p, doc = self.p, self.doc
        en, he = p["fonts"]["en"], p["fonts"]["he"]
        body_font = he if self.rtl_doc else en
        for st_name in ["Normal"] + [f"Heading {i}" for i in range(1, 6)] + ["Header", "Footer"]:
            try:
                st = doc.styles[st_name]
            except KeyError:
                continue
            rpr = st.element.get_or_add_rPr()
            set_rfonts(rpr, en["name"], he["name"])
            st.font.size = Pt(body_font["size"] if not st_name.startswith("Heading") else body_font["size"])
            st.font.color.rgb = RGBColor(0, 0, 0)
            szcs = rpr.find(qn("w:szCs"))
            if szcs is None:
                szcs = OxmlElement("w:szCs"); rpr.append(szcs)
            szcs.set(qn("w:val"), str(int(he["size"] * 2)))
            lang_el = rpr.find(qn("w:lang"))
            if lang_el is None:
                lang_el = OxmlElement("w:lang"); rpr.append(lang_el)
            lang_el.set(qn("w:val"), "en-US"); lang_el.set(qn("w:bidi"), "he-IL")
            pf = st.paragraph_format
            pf.space_before = Pt(0); pf.space_after = Pt(0)
            if not st_name.startswith(("Header", "Footer")):
                pf.line_spacing = p["line_spacing"]
            if st_name.startswith("Heading"):
                lvl = int(st_name[-1])
                st.font.bold = True
                st.font.italic = lvl in (3, 5)
                st.font.all_caps = False
                pf.keep_with_next = True
                pf.alignment = CENTER if lvl == 1 else START
        sec = doc.sections[0]
        size = p.get("page_size", "A4").upper()
        sec.page_width, sec.page_height = (Cm(21.0), Cm(29.7)) if size == "A4" else (Cm(21.59), Cm(27.94))
        m = Cm(p["margins_cm"])
        sec.left_margin = sec.right_margin = sec.top_margin = sec.bottom_margin = m
        sec.header_distance = Cm(1.27)
        if self.rtl_doc:
            el = OxmlElement("w:bidi")
            sec._sectPr.insert_element_before(el, "w:rtlGutter", "w:docGrid", "w:printerSettings", "w:sectPrChange")
        self.text_width = sec.page_width - sec.left_margin - sec.right_margin
        self._toc_styles(en["name"], he["name"], body_font["size"], he["size"])
        self._header()
        # ask Word to refresh fields (TOC, page numbers) on open
        settings = doc.settings.element
        uf = OxmlElement("w:updateFields"); uf.set(qn("w:val"), "true")
        settings.append(uf)
        doc.core_properties.title = strip_markup(self.meta.get("title", ""))
        doc.core_properties.author = self.meta.get("author", "")

    def _toc_styles(self, en_font: str, he_font: str, size: float, cs_size: float):
        """Define "toc 1-3" up front; otherwise Word creates them with theme fonts
        and the table of contents doesn't match the body text."""
        from docx.oxml import parse_xml
        styles = self.doc.styles.element
        normal_id = self.doc.styles["Normal"].style_id
        have = {st.get(qn("w:styleId")) for st in styles.findall(qn("w:style"))}
        bidi = "<w:bidi/>" if self.rtl_doc else ""
        for lvl in (1, 2, 3):
            sid = f"TOC{lvl}"
            if sid in have:
                continue
            styles.append(parse_xml(
                f'<w:style xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
                f'w:type="paragraph" w:styleId="{sid}"><w:name w:val="toc {lvl}"/>'
                f'<w:basedOn w:val="{normal_id}"/><w:next w:val="{normal_id}"/><w:uiPriority w:val="39"/>'
                f'<w:unhideWhenUsed/><w:pPr>{bidi}<w:spacing w:after="0"/><w:ind w:start="{360 * (lvl - 1)}"/></w:pPr>'
                f'<w:rPr><w:rFonts w:ascii="{en_font}" w:hAnsi="{en_font}" w:eastAsia="{en_font}" w:cs="{he_font}"/>'
                f'<w:sz w:val="{int(size * 2)}"/><w:szCs w:val="{int(cs_size * 2)}"/></w:rPr></w:style>'))

    def _header(self):
        pn = self.p["page_numbers"]
        if not pn.get("show", True):
            return
        sec = self.doc.sections[0]
        hp = sec.header.paragraphs[0]
        set_bidi(hp, self.rtl_doc)
        rh = self.meta.get("running_head", "").strip()
        if rh:
            if self.p.get("running_head", {}).get("case") == "upper" and self.lang == "en":
                rh = rh.upper()
            self._runs(hp, rh, self.rtl_doc)
            hp.paragraph_format.tab_stops.add_tab_stop(self.text_width, WD_TAB_ALIGNMENT.RIGHT)
            r = hp.add_run("\t")
            if self.rtl_doc:
                r.font.rtl = True
        else:
            hp.alignment = END
        add_field(hp, "PAGE", "1", rtl=self.rtl_doc)
        if not pn.get("on_title_page", True):
            sec.different_first_page_header_footer = True

    # ---- paragraph primitives -----------------------------------------
    def _runs(self, par, text: str, rtl_par: bool, bold=None, italic=None):
        if self.changes in ("track", "color") and rm.has_marks(text):
            self._review_runs(par, text, rtl_par, bold, italic)
            return
        mode = "reject" if self.changes == "reject" else "accept"
        self._plain_runs(par, rm.resolve(text, mode), rtl_par, bold, italic)

    def _plain_runs(self, par, text: str, rtl_par: bool, bold=None, italic=None):
        for t, b, it, rtl in segments(text, rtl_par):
            self._mk_run(par, t, b, it, rtl, bold, italic)

    def _mk_run(self, par, t, b, it, rtl, bold=None, italic=None, color=None, strike=False):
        r = par.add_run(t)
        bb = b if bold is None else (bold or b)
        ii = it if italic is None else (italic or it)
        if bb:
            r.bold = True; r.font.cs_bold = True
        if ii:
            r.italic = True; r.font.cs_italic = True
        if rtl:
            r.font.rtl = True
        if color:
            r.font.color.rgb = RGBColor.from_string(color)
        if strike:
            r.font.strike = True
        return r

    # ---- review mode: tracked changes / colored markup + comments ---------
    def _comment(self, lines: list[str], author: str) -> int:
        c = self.doc.comments.add_comment(text="", author=author, initials="APA")
        for i, line in enumerate(lines):
            p = c.paragraphs[0] if i == 0 and c.paragraphs else c.add_paragraph()
            rtl = self.rtl_doc and bool(HEB.search(line))
            set_bidi(p, rtl)
            self._plain_runs(p, line, rtl, bold=True if i == 0 else None)
        return c.comment_id

    @staticmethod
    def _range_start(par, cid: int):
        el = OxmlElement("w:commentRangeStart"); el.set(qn("w:id"), str(cid))
        par._p.append(el)

    @staticmethod
    def _range_end(par, cid: int):
        el = OxmlElement("w:commentRangeEnd"); el.set(qn("w:id"), str(cid))
        par._p.append(el)
        ref = OxmlElement("w:commentReference"); ref.set(qn("w:id"), str(cid))
        par.add_run()._r.append(ref)

    def _author(self, cat: str) -> str:
        return f"APA · {rm.label(cat, self.lang)}"

    def _review_runs(self, par, text: str, rtl_par: bool, bold=None, italic=None):
        chunks = rm.parse(text)
        stream = []  # (char, bold, italic, part, chunk index)
        for ci, ch in enumerate(chunks):
            pieces = {"same": [("same", ch.old)], "mark": [("mark", ch.old)], "del": [("del", ch.old)],
                      "ins": [("ins", ch.new)], "sub": [("del", ch.old), ("ins", ch.new)]}.get(ch.kind, [])
            for part, t in pieces:
                for s, b, it in parse_inline(t):
                    stream.extend((c, b, it, part, ci) for c in s)
        plain = "".join(x[0] for x in stream)
        mask = ltr_mask(plain) if rtl_par else [True] * len(plain)
        groups: dict[int, list[list]] = defaultdict(list)
        for (c, b, it, part, ci), ltr in zip(stream, mask):
            rtl = rtl_par and not ltr
            g = groups[ci]
            if g and g[-1][1:] == [b, it, part, rtl]:
                g[-1][0] += c
            else:
                g.append([c, b, it, part, rtl])

        he = self.lang == "he"
        for ci, ch in enumerate(chunks):
            gs = groups.get(ci, [])
            if ch.kind == "same":
                for t, b, it, _, rtl in gs:
                    self._mk_run(par, t, b, it, rtl, bold, italic)
                continue
            cat, sev = ch.category, ch.severity
            no = None
            if ch.is_change:
                self.review_items.append((cat, sev))
                no = len(self.review_items)
            cid = None
            if ch.comment or (no and self.changes == "color"):
                head = (f"#{no} · " if no else ("הערה · " if he else "Note · ")) + \
                    f"{rm.label(cat, self.lang)} · {rm.SEVERITY[sev][self.lang]}"
                body = [x.strip() for x in (ch.comment or "").split("||") if x.strip()]
                cid = self._comment([head] + body, self._author(cat))
            if cid is not None:
                self._range_start(par, cid)
            if ch.kind == "mark":
                for t, b, it, _, rtl in gs:
                    r = self._mk_run(par, t, b, it, rtl, bold, italic)
                    if self.changes == "color":
                        r.font.highlight_color = WD_COLOR_INDEX.YELLOW
            for part in ("del", "ins"):
                pg = [g for g in gs if g[3] == part]
                if not pg:
                    continue
                if self.changes == "track":
                    w = OxmlElement("w:del" if part == "del" else "w:ins")
                    self.rev_id += 1
                    w.set(qn("w:id"), str(self.rev_id))
                    w.set(qn("w:author"), self._author(cat))
                    w.set(qn("w:date"), self.date)
                    par._p.append(w)
                    for t, b, it, _, rtl in pg:
                        r = self._mk_run(par, t, b, it, rtl, bold, italic)
                        w.append(r._r)
                        if part == "del":
                            for el in r._r.findall(qn("w:t")):
                                el.tag = qn("w:delText")
                else:  # color: red strikethrough for removed text, green for the correction
                    for t, b, it, _, rtl in pg:
                        self._mk_run(par, t, b, it, rtl, bold, italic,
                                     color="C62828" if part == "del" else "2E7D32", strike=part == "del")
            if self.changes == "color" and no:
                badge = self._mk_run(par, f"[{no}]", True, False, False, color=rm.CATEGORIES[cat]["color"])
                badge.font.superscript = True
            if cid is not None:
                self._range_end(par, cid)

    def review_summary(self) -> list[str]:
        items = self.review_items
        he = self.lang == "he"
        n = len(items)
        sev = {s: sum(1 for _, x in items if x == s) for s in rm.SEVERITY}
        cats = {c: sum(1 for x, _ in items if x == c) for c in rm.CATEGORIES}
        by_cat = " · ".join(f"{rm.label(c, self.lang)} {k}" for c, k in cats.items() if k)
        s = rm.score(items)
        lines = [
            f"סיכום בדיקת APA · ציון {s}/100" if he else f"APA review summary · score {s}/100",
            (f"{n} שינויים: {sev['critical']} קריטיים, {sev['major']} מהותיים, {sev['minor']} קלים" if he
             else f"{n} changes: {sev['critical']} critical, {sev['major']} major, {sev['minor']} minor"),
        ]
        if by_cat:
            lines.append(("לפי קטגוריה: " if he else "By category: ") + by_cat)
        applied = self.meta.get("review_applied", "").strip()
        if applied:
            lines.append(("תוקן ישירות (עיצוב): " if he else "Fixed directly (layout): ") + applied)
        if self.changes == "track":
            lines.append("מעבר בין השינויים: סקירה ← הבא; קבל/דחה כל שינוי, או 'קבל את כל השינויים'." if he else
                         "Review → Next to step through; accept/reject each change, or Accept All Changes.")
        else:
            lines.append("אדום מחוק = להסרה, ירוק = התיקון, [מספר] = ההערה המתאימה." if he else
                         "Red strikethrough = remove, green = correction, [n] = matching comment.")
        return lines

    def finalize_review(self):
        if self.changes not in ("track", "color") or not self.review_items:
            return
        lines = self.review_summary()
        par = self.anchor_par
        if par is None or not par.runs:
            return
        cid = self._comment(lines, "APA · " + ("סיכום" if self.lang == "he" else "Summary"))
        par.runs[0].mark_comment_range(par.runs[-1], cid)

    def para(self, text: str = "", *, align=START, first_line=None, left=None, hanging=None,
             bold=None, italic=None, keep_next=False, style=None, page_break_before=False, line_spacing=None):
        par = self.doc.add_paragraph(style=style)
        probe = rm.resolve(text, "accept")
        rtl_par = self.rtl_doc and (bool(HEB.search(probe)) or not STRONG.search(probe))
        if self.anchor_par is None and probe.strip():
            self.anchor_par = par
        set_bidi(par, rtl_par)
        pf = par.paragraph_format
        par.alignment = align
        if first_line is not None:
            pf.first_line_indent = Cm(first_line)
        if left is not None:
            pf.left_indent = Cm(left)
        if hanging is not None:
            pf.left_indent = Cm(hanging); pf.first_line_indent = Cm(-hanging)
        if keep_next:
            pf.keep_with_next = True
        if page_break_before:
            pf.page_break_before = True
        if line_spacing is not None:
            pf.line_spacing = line_spacing
        if text:
            self._runs(par, text, rtl_par, bold, italic)
        return par, rtl_par

    def page_break(self):
        par = self.doc.add_paragraph()
        par.add_run().add_break(WD_BREAK.PAGE)

    # ---- title page -----------------------------------------------------
    def title_page(self):
        m, L = self.meta, self.labels
        defaults = self.p.get("defaults", {}).get(self.lang, {})
        g = lambda k: m.get(k) or defaults.get(k, "")  # noqa: E731
        blank = lambda k=1: [self.para("") for _ in range(k)]  # noqa: E731
        kind = self.p.get("title_page", "apa-student")
        if kind == "tau":
            for k in ("institution", "department", "course"):
                if g(k):
                    self.para(g(k), align=CENTER)
            blank(4)
            self.anchor_par, _ = self.para(g("title"), align=CENTER, bold=True)
            blank(4)
            if g("instructor"):
                self.para(f"{L['submitted_to']} {g('instructor')}", align=CENTER)
            who = ", ".join(x for x in (g("author"), g("student_id")) if x)
            if who:
                self.para(f"{L['submitted_by']} {who}", align=CENTER)
            blank(5)
            if g("date"):
                self.para(g("date"), align=CENTER)
        else:  # APA 7 student / professional
            blank(3)
            self.anchor_par, _ = self.para(g("title"), align=CENTER, bold=True)
            blank(1)
            for k in ("author", "affiliation"):
                if g(k):
                    self.para(g(k), align=CENTER)
            if not g("affiliation"):
                aff = ", ".join(x for x in (g("department"), g("institution")) if x)
                if aff:
                    self.para(aff, align=CENTER)
            for k in ("course", "instructor", "date"):
                if g(k):
                    self.para(g(k), align=CENTER)
            if g("author_note"):
                blank(2)
                self.para(L.get("author_note", "Author Note"), align=CENTER, bold=True)
                self.para(g("author_note"), first_line=self.p["first_line_indent_cm"])
        self.page_break()

    def toc(self):
        self.para(self.labels["toc"], align=CENTER, bold=True)
        par, _ = self.para("")
        add_field(par, 'TOC \\o "1-3" \\h \\z \\u \\f', self.labels.get("toc_placeholder", "Update field (F9)"), rtl=self.rtl_doc)
        self.page_break()

    # ---- blocks -----------------------------------------------------------
    def is_label(self, names: list[str], text: str) -> bool:
        t = strip_markup(text).strip().rstrip(".:").strip()
        return any(t == x or t.startswith((x + " ", x + "\u00a0", x + ":")) for x in names)

    def heading(self, level: int, text: str):
        self.flush_refs()
        self.flush_runin()
        L = self.labels
        clean = strip_markup(text).strip()
        if level == 1 and self.is_label(L["abstract"], clean):
            self.mode = "abstract"
            self.para(clean, align=CENTER, bold=True, keep_next=True, style="Heading 1")
            return
        leaving_abstract = self.mode == "abstract"
        if level == 1 and self.is_label(L["references"], clean):
            self.mode = "references"
            self.para(clean, align=CENTER, bold=True, keep_next=True, style="Heading 1", page_break_before=True)
            return
        self.mode = "body"
        is_appendix = level == 1 and self.is_label(L["appendix"], clean)
        self.ensure_body_start(heading_text=clean if level == 1 else None)
        pb = leaving_abstract or is_appendix
        if level == 1:
            self.para(text, align=CENTER, bold=True, keep_next=True, style="Heading 1", page_break_before=pb)
        elif level == 2:
            self.para(text, align=START, bold=True, keep_next=True, style="Heading 2", page_break_before=pb)
        elif level == 3:
            self.para(text, align=START, bold=True, italic=True, keep_next=True, style="Heading 3", page_break_before=pb)
        else:
            t = text.strip()
            if not strip_markup(t).rstrip().endswith((".", "?", "!")):
                t += "."
            self.runin = [level, t]

    def flush_runin(self):
        if self.runin:
            level, t = self.runin
            self.runin = None
            self._body_para("", runin=(level, t))

    def ensure_body_start(self, heading_text: str | None = None):
        if self.first_body_seen or self.mode != "body":
            return
        self.first_body_seen = True
        if self.p.get("repeat_title_on_first_body_page") and self.meta.get("title"):
            if heading_text and heading_text == strip_markup(self.meta["title"]).strip():
                return
            self.para(self.meta["title"], align=CENTER, bold=True, keep_next=True, style="Heading 1")

    def _body_para(self, text: str, runin=None):
        ind = self.p["first_line_indent_cm"]
        if runin:
            level, t = runin
            rtl_src = t + " " + text
            par = self.doc.add_paragraph()
            rtl_par = self.rtl_doc and bool(HEB.search(rtl_src))
            set_bidi(par, rtl_par)
            par.alignment = START
            par.paragraph_format.first_line_indent = Cm(ind)
            self._runs(par, t, rtl_par, bold=True, italic=(level == 5))
            if text:
                sp = par.add_run(" ")
                if rtl_par:
                    sp.font.rtl = True
                self._runs(par, text, rtl_par)
            return
        self.para(text, first_line=ind)

    def paragraph(self, text: str):
        L = self.labels
        if self.mode == "references":
            self.refs.append(text)
            return
        if self.mode == "abstract":
            kw = L["keywords"]
            if strip_markup(text).lstrip().startswith(kw):
                self.para(text, first_line=self.p["first_line_indent_cm"])
            else:
                self.para(text)
            return
        self.ensure_body_start()
        if self.runin:
            level, t = self.runin
            self.runin = None
            self._body_para(text, runin=(level, t))
            return
        stripped = text.strip()
        # Table / figure label, title and note
        if re.fullmatch(r"\*\*[^*]+\*\*", stripped) and self.is_label([L["table"], L["figure"], "Table", "Figure"], stripped):
            self.para(stripped, keep_next=True)
            self.after_label = True
            return
        if self.after_label and re.fullmatch(r"\*[^*]+\*", stripped):
            self.para(stripped, keep_next=True)
            self.after_label = False
            return
        self.after_label = False
        is_note = re.match(r"^\*(Note|" + re.escape(L["note"].rstrip(".")) + r")\.?\*", stripped)
        if self.after_table:
            self.after_table = False
            if not is_note:
                self.para("")
        if is_note:
            self.para(stripped)
            return
        self._body_para(text)

    def quote(self, text: str):
        self.flush_runin()
        self.ensure_body_start()
        self.para(text, left=self.p["block_quote_indent_cm"])

    def list_block(self, items: list[str]):
        self.flush_runin()
        if self.mode == "references":
            for it in items:
                self.refs.append(LIST_ITEM.sub("", it, count=1))
            return
        self.ensure_body_start()
        for it in items:
            m = re.match(r"^\s*(\d+[.)])\s+", it)
            marker = m.group(1) if m else "•"
            body = LIST_ITEM.sub("", it, count=1)
            self.para(f"{marker}\t{body}", hanging=0.63)

    def table(self, rows: list[list[str]]):
        self.flush_runin()
        self.ensure_body_start()
        self.after_label = False
        if not rows:
            return
        ncols = max(len(r) for r in rows)
        tbl = self.doc.add_table(rows=len(rows), cols=ncols)
        if self.rtl_doc:
            tblpr = tbl._tbl.tblPr
            el = OxmlElement("w:bidiVisual")
            tblpr.insert_element_before(
                el, "w:tblStyleRowBandSize", "w:tblStyleColBandSize", "w:tblW", "w:jc", "w:tblCellSpacing",
                "w:tblInd", "w:tblBorders", "w:shd", "w:tblLayout", "w:tblCellMar", "w:tblLook",
                "w:tblCaption", "w:tblDescription", "w:tblPrChange")
        ls = self.p.get("table_line_spacing", 1.0)
        last = len(rows) - 1
        for ri, row in enumerate(rows):
            for ci in range(ncols):
                cell = tbl.cell(ri, ci)
                txt = row[ci] if ci < len(row) else ""
                par = cell.paragraphs[0]
                rtl_par = self.rtl_doc and (bool(HEB.search(txt)) or not STRONG.search(txt))
                set_bidi(par, rtl_par)
                par.alignment = START if ci == 0 else CENTER
                par.paragraph_format.line_spacing = ls
                self._runs(par, txt, rtl_par)
                set_cell_borders(cell, top=(ri == 0), bottom=(ri == 0 or ri == last),
                                 left=False, right=False)
        self.after_table = True  # a blank line follows unless a table note comes next

    def image(self, alt: str, path: str):
        self.flush_runin()
        self.ensure_body_start()
        img = (self.base_dir / path) if not Path(path).is_absolute() else Path(path)
        if not img.exists():
            print(f"warning: image not found: {img}", file=sys.stderr)
            self.para(f"[{alt or path}]")
            return
        pic = self.doc.add_picture(str(img), width=min(self.text_width, Cm(15)))
        # Tall images (screenshots of graphs) would overflow the page and leave the
        # figure label and title alone on the previous page: cap the height.
        max_h = Cm(16)
        if pic.height > max_h:
            pic.width, pic.height = int(pic.width * max_h / pic.height), max_h
        pic_par = self.doc.paragraphs[-1]
        set_bidi(pic_par, self.rtl_doc)
        pic_par.alignment = START

    # ---- references --------------------------------------------------------
    def ref_key(self, entry: str):
        t = strip_markup(entry).strip().lower().translate(FINALS)
        is_he = first_strong_is_hebrew(t)
        t = re.sub(r"\((n\.d\.|ללא תאריך|ת\.ת\.|ח\.ת\.)", "(0000", t)
        t = re.sub(r"\((in press|בדפוס)", "(9999", t)
        t = t.replace("& ", "").replace(". . .", "").replace("...", "").replace("…", "")
        t = re.sub(r"(?<=\.) ו(?=\S)", " ", t)
        t = re.sub(r"^(the|a|an) ", "", t)
        t = re.sub(r"[\"'׳״`]", "", t)
        group = 0
        if self.p.get("hebrew_references_first", True):
            group = 0 if is_he else 1
        return (group, t)

    def flush_refs(self):
        if not self.refs:
            return
        entries = [e.strip() for e in self.refs if e.strip()]
        self.refs = []
        if self.sort_refs and self.p.get("sort_references", True):
            entries.sort(key=self.ref_key)
        h = self.p["hanging_indent_cm"]
        for e in entries:
            self.para(e, hanging=h)

    # ---- driver --------------------------------------------------------------
    def build(self, blocks: list[tuple], title_page: bool = True, toc: bool = True):
        off = ("false", "no", "0", "none")
        if title_page and self.p.get("title_page") and str(self.meta.get("title_page", "")).lower() not in off:
            self.title_page()
        toc_flag = str(self.meta.get("toc", "")).lower()
        if toc and ((self.p.get("toc") and toc_flag not in off) or toc_flag in ("true", "yes", "1")):
            self.toc()
        for b in blocks:
            kind = b[0]
            # A heading or paragraph deleted in full disappears in the accepted / rejected
            # version instead of leaving an empty line behind.
            if kind in ("heading", "para") and self.changes in ("accept", "reject") \
                    and rm.has_marks(b[-1]) and not strip_markup(rm.resolve(b[-1], self.changes)).strip():
                continue
            if kind == "heading":
                self.heading(b[1], b[2])
            elif kind == "para":
                self.paragraph(b[1])
            elif kind == "quote":
                self.quote(b[1])
            elif kind == "list":
                self.list_block(b[1])
            elif kind == "table":
                self.table(b[1])
            elif kind == "image":
                self.image(b[1], b[2])
            elif kind == "pagebreak":
                self.flush_runin(); self.page_break()
            elif kind == "toc_entry":
                self.toc_entry(b[1], b[2])
        self.flush_runin()
        self.flush_refs()
        self.finalize_review()
        nobreak_hyphens(self.doc.element.body)

    def toc_entry(self, level: int, text: str):
        """A planned section: listed in the TOC (no page number), not printed in the body.
        The entry rides on the last paragraph written, so it sits where the line appears."""
        self.flush_runin()
        self.flush_refs()
        pars = self.doc.paragraphs
        par = pars[-1] if pars else self.doc.add_paragraph()
        add_toc_entry(par, level, strip_markup(text), rtl=self.rtl_doc)


def references_one_per_line(body: str, labels: dict) -> str:
    """Inside a references section, treat every non-empty line as its own entry."""
    out, in_refs = [], False
    for line in body.splitlines():
        m = re.match(r"^#\s+(.*)$", line.strip())
        if m:
            name = strip_markup(m.group(1)).strip().rstrip(".:")
            in_refs = any(name == x for x in labels["references"])
            out.append(line)
            continue
        if in_refs and line.strip():
            out.append(line)
            out.append("")
        else:
            out.append(line)
    return "\n".join(out)


def detect_lang(text: str) -> str:
    he = len(HEB.findall(text))
    en = len(re.findall(r"[A-Za-z]", text))
    return "he" if he >= en * 0.5 else "en"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input", help="Markdown draft")
    ap.add_argument("-o", "--output", help="output .docx (default: same name)")
    ap.add_argument("--profile", help="profile id or path (default: config.json / front matter)")
    ap.add_argument("--lang", choices=["he", "en"], help="document language (default: front matter or auto)")
    ap.add_argument("--no-sort-references", action="store_true", help="keep reference order as written")
    ap.add_argument("--no-title-page", action="store_true", help="skip the title page (e.g. a reference list only)")
    ap.add_argument("--no-toc", action="store_true", help="skip the table of contents")
    ap.add_argument("--changes", choices=["track", "color", "accept", "reject"],
                    help="review marks: track = Word tracked changes + comments (default when marks exist); "
                         "color = red/green markup + numbered comments; accept = corrected text; reject = original")
    args = ap.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")  # Hebrew file names on Windows consoles

    src = Path(args.input)
    meta, body = split_front_matter(src.read_text(encoding="utf-8"))
    profile = load_profile(args.profile or meta.get("profile") or default_profile_id())
    lang = args.lang or meta.get("lang") or detect_lang(body)
    if lang not in profile["labels"]:
        sys.exit(f"Profile {profile['id']} has no labels for language '{lang}'")
    body = references_one_per_line(body, profile["labels"][lang])
    blocks = parse_blocks(body)
    changes = args.changes or meta.get("review") or ("track" if rm.has_marks(body) else "accept")
    b = Builder(profile, lang, meta, src.parent, sort_refs=not args.no_sort_references, changes=changes)
    b.build(blocks, title_page=not args.no_title_page, toc=not args.no_toc)
    out = Path(args.output) if args.output else src.with_suffix(".docx")
    b.doc.save(out)
    print(f"wrote {out}  (profile={profile['id']}, lang={lang}, changes={changes})")
    if b.review_items:
        for line in b.review_summary()[:3]:
            print("  " + line)


if __name__ == "__main__":
    main()
