#!/usr/bin/env python3
"""
extract_pdf.py - turn source articles (PDF) into plain text with page markers,
so every claim in a draft can be checked against the page it comes from.

Usage
    python extract_pdf.py article.pdf                 # writes article.txt beside it
    python extract_pdf.py a.pdf b.pdf -d sources/     # one .txt per PDF in sources/
    python extract_pdf.py article.pdf --find "19,453" --find "self-reliance"

Each page starts with a line "=====PAGE n=====" (n = the PDF page index, from 1;
the printed journal page number may differ, so check the page header before
citing "p. n"). --find prints every hit with its page and line, which is the
quickest way to confirm a number or a phrase before quoting it.

Requires PyMuPDF (pip install pymupdf) or, as a fallback, pypdf.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


def pages_text(pdf: Path) -> list[str]:
    try:
        try:
            import pymupdf as fitz
        except ImportError:
            import fitz  # older PyMuPDF
        with fitz.open(pdf) as doc:
            return [page.get_text("text") for page in doc]
    except ImportError:
        pass
    try:
        from pypdf import PdfReader
    except ImportError:
        sys.exit("Install PyMuPDF (pip install pymupdf) or pypdf (pip install pypdf)")
    return [p.extract_text() or "" for p in PdfReader(str(pdf)).pages]


def clean(text: str) -> str:
    text = text.replace("\u00ad", "")                   # soft hyphens
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)          # words split at line end
    text = text.replace("\ufb01", "fi").replace("\ufb02", "fl")
    return text


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdfs", nargs="+", type=Path)
    ap.add_argument("-d", "--outdir", type=Path, help="folder for the .txt files (default: beside each PDF)")
    ap.add_argument("--find", action="append", default=[], help="phrase to locate (case-insensitive, repeatable)")
    args = ap.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")

    for pdf in args.pdfs:
        pages = [clean(t) for t in pages_text(pdf)]
        out = (args.outdir / pdf.with_suffix(".txt").name) if args.outdir else pdf.with_suffix(".txt")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text("".join(f"=====PAGE {i}=====\n{t}\n" for i, t in enumerate(pages, 1)), encoding="utf-8")
        words = sum(len(t.split()) for t in pages)
        print(f"wrote {out}  ({len(pages)} pages, {words} words)")
        if words < 50 * max(1, len(pages)):
            print("  warning: little text found - the PDF may be scanned and need OCR")
        for phrase in args.find:
            rx = re.compile(re.escape(phrase).replace(r"\ ", r"\s+"), re.I)
            hits = 0
            for i, t in enumerate(pages, 1):
                for m in rx.finditer(t):
                    hits += 1
                    ctx = " ".join(t[max(0, m.start() - 80): m.end() + 80].split())
                    print(f"  [{phrase}] p.{i}: ...{ctx}...")
            if not hits:
                print(f"  [{phrase}] not found")


if __name__ == "__main__":
    main()
