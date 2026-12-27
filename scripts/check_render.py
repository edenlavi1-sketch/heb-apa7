#!/usr/bin/env python3
"""
check_render.py - check how Word actually laid out a Hebrew paper.

Bidi problems (a citation's parenthesis beside the wrong word, "מ-" and "30" on
different lines, r-values in the wrong order) only show after Word lays out the
lines, and they are easy to miss in a screenshot. This script reads the PDF that
update_fields.ps1 exports and prints the lines as they appear on the page, words
in visual order (right to left for Hebrew lines).

Usage
    powershell -NoProfile -File update_fields.ps1 -Docx paper.docx -Pdf paper.pdf
    python check_render.py paper.pdf                 # Hebrew lines that contain Latin text
    python check_render.py paper.pdf --all           # every line
    python check_render.py paper.pdf --png out/      # also page images (p1.png, p2.png, ...)

Flags printed beside a line:
    LTR-WRAP     an English span (citation, name) breaks across two lines of a Hebrew
                 paragraph, so its parentheses may land beside the wrong words
    SPLIT-PREFIX a line ends with a Hebrew prefix and hyphen ("מ-") or starts with one
    BIDI-ORDER   an English span inside a Hebrew line is displayed out of order: the year
                 before the author ("(2000 ,Courtenay)"), a detached period or comma
                 ("(12 .Pereira, 2026, p)", "r( = . 27"), or a parenthesis glued to the wrong
                 side. Typical of files from Google Docs or hand-edited runs where the
                 citation's punctuation sits in a right-to-left run.
    EMPTY-TOC    a "TOC" placeholder line: the fields were not updated

Requires PyMuPDF (pip install pymupdf).
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

HEB = re.compile(r"[\u0590-\u05ff]")
LAT = re.compile(r"[A-Za-z]")


def visual_lines(page, tol: float = 3.0):
    """[(block, rtl, [words in visual order])] per printed line. A block is a paragraph;
    it reads right to left when it contains any Hebrew."""
    words = page.get_text("words")  # x0, y0, x1, y1, text, block, line, word
    rtl_block = {}
    for w in words:
        rtl_block[w[5]] = rtl_block.get(w[5], False) or bool(HEB.search(w[4]))
    rows: list[list] = []
    for w in sorted(words, key=lambda w: (round(w[3], 1), w[0])):
        if rows and abs(rows[-1][0] - w[3]) <= tol:
            rows[-1][1].append(w)
        else:
            rows.append([w[3], [w]])
    out = []
    for _, ws in rows:
        blk = max({w[5] for w in ws}, key=lambda b: sum(x[5] == b for x in ws))
        rtl = any(rtl_block[w[5]] for w in ws)
        ws.sort(key=lambda w: -w[0] if rtl else w[0])
        out.append((blk, rtl, [w[4] for w in ws]))
    return out


YEAR_TOKEN = re.compile(r"\b(?:1[89]|20)\d\d\b")
CAP_WORD = re.compile(r"[A-Z][a-z]")
# a period or comma standing alone inside a span; not ";" (it separates sources and stands alone at the
# Hebrew/English boundary of a mixed parenthesis, which is displayed correctly)
LONE_PUNCT = re.compile(r"[.,]+")
GLUED_PAREN = re.compile(r"[A-Za-z0-9.]\($|^\)[A-Za-z0-9]")


def bidi_order_problem(toks: list[str]) -> str | None:
    """In a Hebrew line, words come in visual order, right to left. A correctly displayed
    left-to-right span therefore appears reversed; reversing each run of non-Hebrew words gives
    its logical text back. If that text still looks scrambled, Word displayed it out of order."""
    runs, cur = [], []
    for t in toks:
        if HEB.search(t):
            if cur:
                runs.append(cur); cur = []
        else:
            cur.append(t)
    if cur:
        runs.append(cur)
    for run in runs:
        if not any(LAT.search(t) for t in run):
            continue
        logical = [t for t in reversed(run) if t not in ("(", ")")]
        for t in logical:
            if GLUED_PAREN.search(t):
                return f"parenthesis on the wrong side: {' '.join(logical)}"
        for k, t in enumerate(logical):
            if LONE_PUNCT.fullmatch(t) and 0 < k < len(logical) - 1:
                return f"detached punctuation: {' '.join(logical)}"
        first_name = next((k for k, t in enumerate(logical) if CAP_WORD.search(t)), None)
        first_year = next((k for k, t in enumerate(logical) if YEAR_TOKEN.search(t)), None)
        if first_name is not None and first_year is not None and first_year < first_name:
            return f"year before author: {' '.join(logical)}"
    return None


def flags(line, nxt) -> list[str]:
    blk, rtl, toks = line
    f = []
    if rtl and bidi_order_problem(toks):
        f.append("BIDI-ORDER")
    if toks and (re.fullmatch(r"[\u05d0-\u05ea]-", toks[-1]) or re.fullmatch(r"[\u05d0-\u05ea]-", toks[0])):
        f.append("SPLIT-PREFIX")
    # an English span (citation, name) broken over two lines of a Hebrew paragraph
    if rtl and nxt and nxt[0] == blk and toks and nxt[2] and LAT.search(toks[-1]) and LAT.search(nxt[2][0]):
        f.append("LTR-WRAP")
    if any("F9" in t for t in toks):
        f.append("EMPTY-TOC")
    return f


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf", type=Path)
    ap.add_argument("--all", action="store_true", help="print every line, not only mixed Hebrew/Latin ones")
    ap.add_argument("--png", type=Path, help="folder for page images")
    ap.add_argument("--dpi", type=int, default=110)
    args = ap.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    try:
        import pymupdf as fitz
    except ImportError:
        try:
            import fitz
        except ImportError:
            fitz = None
    if fitz is None:
        sys.exit("PyMuPDF is required: pip install pymupdf")

    problems = 0
    with fitz.open(args.pdf) as doc:
        print(f"{args.pdf}: {doc.page_count} pages")
        for pno, page in enumerate(doc, 1):
            print(f"--- page {pno}")
            lines = visual_lines(page)
            for k, ln in enumerate(lines):
                f = flags(ln, lines[k + 1] if k + 1 < len(lines) else None)
                problems += bool(f)
                text = " ".join(ln[2])
                if args.all or (ln[1] and LAT.search(text)) or f:
                    print(f"{'R' if ln[1] else 'L'} {text}" + (f"   <-- {', '.join(f)}" if f else ""))
            if args.png:
                args.png.mkdir(parents=True, exist_ok=True)
                page.get_pixmap(dpi=args.dpi).save(args.png / f"p{pno}.png")
    print(f"{problems} flagged line(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
