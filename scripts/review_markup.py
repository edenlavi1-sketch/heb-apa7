"""
review_markup.py - change marks for review mode (CriticMarkup syntax).

    {--deleted--}                 remove text
    {++inserted++}                add text
    {~~old~>new~~}                replace text
    {==highlighted==}             point at text without changing it
    {>>[category:severity] why<<} comment; attaches to the mark right before it,
                                  or stands alone as a note at that position

Categories: citations, format, language, style, stats, tables
Severities: critical (-3), major (-2), minor (-1)   -> score out of 100

Inside a comment, " || " starts a new line, e.g.
    {~~(1998)~>(Corey & Corey, 1998)~~}{>>[citations:critical] שם מחבר זר בתעתיק || כלל: יש להוסיף את השם במקור<<}

Keep *italic*/**bold** markers inside a change, not around it.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

CATEGORIES = {
    "citations": {"he": "ציטוטים והפניות", "en": "Citations & References", "color": "7B1FA2", "default": "major"},
    "format": {"he": "עיצוב APA", "en": "APA Format", "color": "1565C0", "default": "major"},
    "language": {"he": "לשון", "en": "Language", "color": "C62828", "default": "minor"},
    "style": {"he": "סגנון", "en": "Style", "color": "EF6C00", "default": "minor"},
    "stats": {"he": "סטטיסטיקה", "en": "Statistics", "color": "2E7D32", "default": "major"},
    "tables": {"he": "טבלאות ואיורים", "en": "Tables & Figures", "color": "00838F", "default": "major"},
}
ALIASES = {
    "cite": "citations", "citation": "citations", "references": "citations", "reference": "citations",
    "refs": "citations", "fmt": "format", "apa": "format", "lang": "language", "grammar": "language",
    "stat": "stats", "statistics": "stats", "table": "tables", "figure": "tables", "figures": "tables",
}
SEVERITY = {
    "critical": {"he": "קריטי", "en": "Critical", "weight": 3},
    "major": {"he": "מהותי", "en": "Major", "weight": 2},
    "minor": {"he": "קל", "en": "Minor", "weight": 1},
}

TOKEN = re.compile(
    r"\{--(.*?)--\}|\{\+\+(.*?)\+\+\}|\{~~(.*?)~>(.*?)~~\}|\{==(.*?)==\}|\{>>(.*?)<<\}", re.S)
TAG = re.compile(r"^\s*\[([A-Za-z]+)(?::([A-Za-z]+))?\]\s*")


@dataclass
class Chunk:
    kind: str  # same | del | ins | sub | mark | note
    old: str = ""
    new: str = ""
    comment: str | None = None
    category: str = "format"
    severity: str = "major"

    @property
    def is_change(self) -> bool:
        return self.kind in ("del", "ins", "sub")


def has_marks(text: str) -> bool:
    return bool(TOKEN.search(text))


def _attach(chunk: Chunk, raw: str) -> None:
    m = TAG.match(raw)
    cat, sev = "format", None
    if m:
        cat = ALIASES.get(m.group(1).lower(), m.group(1).lower())
        sev = (m.group(2) or "").lower() or None
        raw = raw[m.end():]
    if cat not in CATEGORIES:
        cat = "format"
    chunk.category = cat
    chunk.severity = sev if sev in SEVERITY else CATEGORIES[cat]["default"]
    chunk.comment = raw.strip()


def parse(text: str) -> list[Chunk]:
    chunks: list[Chunk] = []
    pos = 0
    for m in TOKEN.finditer(text):
        if m.start() > pos:
            chunks.append(Chunk("same", old=text[pos:m.start()]))
        d, i, so, sn, mk, cm = m.groups()
        if cm is not None:
            prev = chunks[-1] if chunks else None
            if prev is not None and prev.kind in ("del", "ins", "sub", "mark") and prev.comment is None \
                    and m.start() == pos:
                _attach(prev, cm)
            else:
                note = Chunk("note")
                _attach(note, cm)
                chunks.append(note)
        elif d is not None:
            chunks.append(Chunk("del", old=d))
        elif i is not None:
            chunks.append(Chunk("ins", new=i))
        elif so is not None:
            chunks.append(Chunk("sub", old=so, new=sn))
        else:
            chunks.append(Chunk("mark", old=mk))
        pos = m.end()
    if pos < len(text):
        chunks.append(Chunk("same", old=text[pos:]))
    # changes without a comment still get a category default
    for c in chunks:
        if c.kind != "same" and c.comment is None:
            c.severity = CATEGORIES[c.category]["default"]
    return chunks


def resolve(text: str, mode: str = "accept") -> str:
    """Text with all marks accepted (the corrected version) or rejected (the original)."""
    if not has_marks(text):
        return text
    out = []
    for c in parse(text):
        if c.kind in ("same", "mark"):
            out.append(c.old)
        elif c.kind == "del":
            out.append("" if mode == "accept" else c.old)
        elif c.kind == "ins":
            out.append(c.new if mode == "accept" else "")
        elif c.kind == "sub":
            out.append(c.new if mode == "accept" else c.old)
    s = "".join(out)
    return re.sub(r"(?<=\S)  +(?=\S)", " ", s)


def label(category: str, lang: str) -> str:
    return CATEGORIES[category][lang]


def score(items: list[tuple[str, str]]) -> int:
    """items: [(category, severity)] -> 0..100"""
    return max(0, 100 - sum(SEVERITY[s]["weight"] for _, s in items))
