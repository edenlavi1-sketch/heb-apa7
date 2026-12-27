#!/usr/bin/env python3
"""
lint_apa.py - check a Markdown draft (Hebrew or English) against APA 7 and
the active profile, and cross-match in-text citations with the reference list.

Usage
    python lint_apa.py draft.md [--profile tau-social-work] [--lang he|en] [--json]

Exit code is 1 when critical findings exist, so it can gate a build.
Findings are heuristics: confirm each one in context before changing text.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import review_markup as rm  # noqa: E402
from build_docx import (  # noqa: E402
    FINALS, HEB, default_profile_id, detect_lang, load_profile, split_front_matter, strip_markup,
)

HE_LETTERS = "א-ת"
YEAR = r"(?:\d{4}(?:\s?[a-z]\b|\s?[א-ת]'?(?![א-ת]))?|n\.d\.|in press(?:-[a-z])?|בדפוס|ללא תאריך)"
YEAR_RE = re.compile(YEAR)
HE_PREFIXES = "ובלמשהכ"


class Finding(dict):
    def __str__(self):
        return f"L{self['line']:<4} [{self['severity']}] {self['rule']}: {self['message']}"


def norm_name(s: str) -> str:
    s = strip_markup(s).strip().strip("\"'״׳").lower().translate(FINALS)
    return re.sub(r"\s+", " ", s)


def norm_year(y: str) -> str:
    return re.sub(r"[\s']", "", y.lower())


# ----------------------------------------------------------------------------
# Split the draft into body lines and reference entries
# ----------------------------------------------------------------------------
def split_sections(body: str, labels: dict, line_offset: int):
    body_lines, refs, headings = [], [], []
    in_refs = False
    for idx, raw in enumerate(body.splitlines(), start=1 + line_offset):
        s = raw.strip()
        m = re.match(r"^(#{1,5})\s+(.*)$", s)
        if m:
            name = strip_markup(m.group(2)).strip().rstrip(".:")
            headings.append((idx, len(m.group(1)), name))
            if len(m.group(1)) == 1:
                in_refs = name in labels["references"]
            continue
        if not s:
            continue
        if in_refs:
            refs.append((idx, re.sub(r"^\s*(?:[-•]|\d+[.)])\s+", "", s)))
        else:
            body_lines.append((idx, raw))
    return body_lines, refs, headings


# ----------------------------------------------------------------------------
# Citation extraction
# ----------------------------------------------------------------------------
SKIP_PARTS = re.compile(r"personal communication|קומוניקציה אישית|תקשורת אישית", re.I)
LEADS = re.compile(r"^(?:see also|see|e\.g\.,?|cf\.|ראו גם|ראו|למשל|לדוגמה)\s+", re.I)
CITED_IN = re.compile(r"\bas cited in\b|כפי שצוטט (?:אצל|ב)|מצוטט (?:אצל|ב)", re.I)


def first_author(author_part: str) -> str:
    a = LEADS.sub("", author_part.strip())
    a = re.split(r"\s+(?:&|and)\s+|\s+et al\.?|,", a)[0]
    a = re.split(r"\s+ושות'|\s+ואחרים|\s+ועמיתיו", a)[0]
    if HEB.search(a):
        # "פסטרנק ופרס" -> "פסטרנק"; keep hyphenated / multi-word surnames otherwise
        a = re.split(r"\s+ו(?=[" + HE_LETTERS + "])", a)[0]
        a = re.sub(r"^[" + HE_LETTERS + r"]\.\s*", "", a)  # initial like "ע. פלד"
    else:
        a = re.sub(r"^(?:[A-Z]\.\s*)+", "", a)  # initials like "G. R. Smith"
    return a.strip()


def parenthetical_citations(text: str):
    for m in re.finditer(r"\(([^()]*?\d{4}[^()]*?|[^()]*?(?:n\.d\.|in press|בדפוס|ללא תאריך)[^()]*?)\)", text):
        inner = m.group(1)
        for part in inner.split(";"):
            part = part.strip()
            if not part or SKIP_PARTS.search(part):
                continue
            cited = CITED_IN.split(part)
            part = cited[-1].strip(" ,")
            years = YEAR_RE.findall(part)
            if not years:
                continue
            author = part[: part.find(years[0])].strip(" ,")
            if not author or re.fullmatch(r"[\d\s,]*", author):
                continue
            if re.search(r"\b(?:p|pp|para)\.|עמ'", author):
                continue
            for y in years:
                yield first_author(author), y, m.group(0)


NARR_EN = re.compile(
    r"([A-Z][\w'’\-]+(?:\s[A-Z][\w'’\-]+)?)(?:\s(?:and|&)\s[A-Z][\w'’\-]+|\set al\.)?\s\((" + YEAR + r")[),]")
NARR_HE = re.compile(
    r"([" + HE_LETTERS + r"][" + HE_LETTERS + r"'\"\-]+)(?:\s(?:ושות'|ואחרים|ו[" + HE_LETTERS + r"'\-]+))?\s\((" + YEAR + r")[),]")


def narrative_citations(text: str):
    for rx in (NARR_EN, NARR_HE):
        for m in rx.finditer(text):
            yield m.group(1), m.group(2), m.group(0)


def reference_key(entry: str):
    t = strip_markup(entry)
    # "(2001, January 18)" and the TAU guide's newspaper form "(ינואר 18, 2001)"
    ym = re.search(r"\((?:[^()\d]{2,12}\s\d{1,2},\s)?(" + YEAR + r")", t)
    if not ym:
        return None
    author = t[: ym.start()].strip()
    if author.endswith("."):
        author = author[:-1]
    if "," in author and not re.match(r"^[^,]+(?:\.|\s)$", author):
        surname = author.split(",")[0]
    else:
        surname = author.split(".")[0]
    return surname.strip(), ym.group(1)


def name_matches(cite: str, ref: str) -> bool:
    c, r = norm_name(cite), norm_name(ref)
    if not c or not r:
        return False
    if c == r or c.startswith(r + " ") or r.startswith(c):
        return True
    raw = strip_markup(cite).strip()
    # group author abbreviated after first use: (NGBSA, 2005) -> National Gambling Board of South Africa
    if re.fullmatch(r"[A-Z]{2,}", raw) and acronym(strip_markup(ref)) == raw:
        return True
    # TAU guide: the DSM is cited by edition after the first mention: DSM-5 (2013)
    if raw.upper().startswith("DSM") and r == "american psychiatric association":
        return True
    # Hebrew prefix letters: "ולאופר" / "שלאופר"
    return c[0] in HE_PREFIXES and c[1:] == r


# ----------------------------------------------------------------------------
# Rule checks
# ----------------------------------------------------------------------------
def body_rules(lang: str, cit: dict):
    he_et_al = cit.get("he_et_al", "ושות'")
    wrong_he = [w for w in cit.get("he_et_al_wrong", []) if HEB.search(w)]
    rules = [
        ("ET_AL_FORMAT", "major", re.compile(r"\bet\.\s?al\b|\bet al(?![.\w])|\bet al\.,\.|\bet al,"),
         "write \"et al.\" (period after al only)"),
        ("P_ZERO", "critical", re.compile(r"\bp\*?\s*=\s*0?\.000\b"), "report p < .001, never p = .000"),
        ("LEADING_ZERO", "major", re.compile(r"\b(?:p|r|β|α)\*?\s*[<=>≤≥]\s*-?0\.\d"),
         "no leading zero for values that cannot exceed 1 (p, r, alpha): .05 not 0.05"),
        ("STAT_ITALIC", "minor", re.compile(r"(?<![*\w])(?:p|M|SD|N|n|t|F|r|d)(?=\s*(?:\(\d|[<=>≤≥]\s*[\d.\-]))"),
         "italicize statistical symbols: *p*, *M*, *SD*, *t*, *F*, *r*, *N*"),
        ("SPACE_BEFORE_PUNCT", "minor", re.compile(r"\S\s+[,;:](?=\s|$)|[" + HE_LETTERS + r"A-Za-z]\s+\.(?!\d)"),
         "no space before punctuation"),
        ("DOUBLE_SPACE", "minor", re.compile(r"\S {2,}\S"), "single space between words"),
        ("SENTENCE_STARTS_WITH_NUMERAL", "minor", re.compile(r"(?:^|[.!?]\s+)\d+\s+[A-Za-z" + HE_LETTERS + "]"),
         "do not start a sentence with a numeral; spell it out or rephrase"),
    ]
    if lang == "en":
        rules += [
            ("AMP_IN_NARRATIVE", "major", re.compile(r"\b[A-Z][\w'’\-]+ & [A-Z][\w'’\-]+ \(\d{4}"),
             "narrative citations use \"and\": Smith and Jones (2020)"),
            ("AND_IN_PARENTHETICAL", "major", re.compile(r"\([A-Z][\w'’\-]+ and [A-Z][\w'’\-]+, \d{4}"),
             "parenthetical citations use \"&\": (Smith & Jones, 2020)"),
            ("MISSING_COMMA_BEFORE_YEAR", "major", re.compile(r"(?:\(|;\s)(?:[A-Z][\w'’\-]+(?: et al\.)?|[A-Z][\w'’\-]+ & [A-Z][\w'’\-]+) \d{4}[);]"),
             "comma between author and year: (Smith, 2020)"),
            ("SUBJECTS", "minor", re.compile(r"\bsubjects\b", re.I), "APA prefers \"participants\""),
        ]
    else:
        rules += [
            ("HE_AMPERSAND", "major", re.compile(r"[" + HE_LETTERS + r"]+ & [" + HE_LETTERS + r"]+"),
             "בעברית מחברים בין שמות באות ו׳ ולא ב־&: (פסטרנק ופרס, 1985)"),
            ("HE_MISSING_COMMA_BEFORE_YEAR", "major", re.compile(r"(?:\(|;\s)[" + HE_LETTERS + r"'\-]+(?: ושות'| ואחרים)? \d{4}[);]"),
             "פסיק בין שם המחבר לשנה: (לאופר, 1980)"),
            ("HE_PAGE", "minor", re.compile(r"\([" + HE_LETTERS + r"][^()]*\b(?:p|pp)\.\s?\d"),
             "בציטוט עברי מציינים עמוד כ־עמ' (לוין, 1995, עמ' 56)"),
        ]
        if wrong_he:
            rules.append(("HE_ET_AL", "major",
                          re.compile(r"(?:" + "|".join(map(re.escape, wrong_he)) + r")\s*(?:,\s*\d{4}|\(\d{4})"),
                          f"לפי הפרופיל הפעיל, 3 מחברים ומעלה מקוצרים ל־\"{he_et_al}\""))
        rules.append(("HE_ET_AL_LATIN", "major", re.compile(r"[" + HE_LETTERS + r"]+ et al\."),
                      f"מחבר עברי: \"{he_et_al}\" ולא et al."))
    return rules


# Spelling variants that must not be mixed in one paper (both are accepted, consistency is not optional).
HE_SPELLING_PAIRS = [("לעיתים", "לעתים"), ("היעדר", "העדר"), ("אמיתי", "אמתי"), ("תכנית", "תוכנית")]
CONCESSIVE_START = re.compile(r"^[\"'„“]?(?:אף על פי ש|אף ש|על אף ש|למרות ש|הגם ש)")


def he_document_rules(body_lines, add):
    """Hebrew checks that need the whole paper or whole sentences."""
    text_by_line = [(ln, strip_markup(t)) for ln, t in body_lines]
    for a, b in HE_SPELLING_PAIRS:
        rx = {w: re.compile(r"(?<![" + HE_LETTERS + r"])[" + HE_PREFIXES + r"]{0,2}" + w) for w in (a, b)}
        hits = {w: [ln for ln, t in text_by_line if rx[w].search(t)] for w in (a, b)}
        if hits[a] and hits[b]:
            minority = a if len(hits[a]) < len(hits[b]) else b
            add(hits[minority][0], "minor", "HE_SPELLING_MIX",
                f"both \"{a}\" and \"{b}\" appear in the paper; pick one spelling and keep it")
    for ln, t in text_by_line:
        for sent in re.split(r"(?<=[.!?])\s+(?=\S)", t):
            s = sent.strip()
            if CONCESSIVE_START.match(s) and "," not in s and len(s.split()) > 4:
                add(ln, "minor", "HE_FRAGMENT",
                    f"a sentence that opens with a concessive clause (אף ש / למרות ש) needs a main clause after a comma  →  “{s[:60]}”")


def ref_rules(cit: dict, lang: str):
    """Reference-list rules. Where the TAU guide and APA 7 disagree, the profile's
    `citation.style` ("tau-guide" or "apa7") decides which form is flagged."""
    tau = cit.get("style") == "tau-guide"
    rules = [
        ("DOI_FORMAT", "major", re.compile(r"\bdoi:\s*\S|dx\.doi\.org|\bDOI\s*:", re.I), "write DOIs as https://doi.org/..."),
        ("URL_TRAILING_PERIOD", "minor", re.compile(r"https?://\S+\.\s*$"), "no period after a DOI or URL"),
        ("PUBLISHER_LOCATION", "major",
         re.compile(r"\b(?:New York|London|Washington|Thousand Oaks|Hillsdale|Mahwah|Oxford|Cambridge|Boston|Chicago|Philadelphia|San Francisco|Los Angeles|Baltimore|Hoboken)(?:,\s*[A-Z]{2})?\s*:\s|(?:תל[ \-]אביב|ירושלים|חיפה|רמת[ \-]גן|באר[ \-]שבע|רעננה|בני ברק|ישראל)\s*:\s"),
         "omit the publisher location: Publisher only" + (" (TAU guide p. 16)" if tau else " (APA 7)")),
        ("HE_AMPERSAND_REF", "major", re.compile(r"[" + HE_LETTERS + r"]\.\s*,?\s*&\s*[" + HE_LETTERS + r"]"),
         "ברשימת מקורות בעברית: ו׳ לפני המחבר האחרון, בלי & ובלי פסיק"),
    ]
    if tau:
        rules += [
            ("TAU_ISSUE_NUMBER", "minor",
             re.compile(r"^[^\u0590-\u05ff]*\*[^*]+,\s*\d+\*\s*\(\d+[^)]*\)"),
             "TAU guide p. 14: no issue number unless each issue of the volume restarts its page numbering at 1. "
             "Continuously paginated journals (e.g. 50(10), 1385–1401) and journals with article numbers "
             "(Article 136): drop the issue: *Journal, 50*, 1385-1401"),
            ("TAU_THESIS_FORMAT", "major",
             re.compile(r"\[(?:Unpublished )?(?:master'?s thesis|doctoral dissertation)|\[עבודת (?:תזה|דוקטורט|גמר)", re.I),
             "TAU guide: *Title* (Unpublished master's thesis). Institution, City, Country. · *כותרת* (עבודת תזה שלא פורסמה). מוסד, עיר, ישראל."),
            ("TAU_CONFERENCE_FORMAT", "major", re.compile(r"\[(?:Paper|Poster) presentation\]|\[(?:הרצאה|פוסטר)\]", re.I),
             "TAU guide: Title. Paper presented at the meeting of Organization, Location. · כותרת. הרצאה מ<שם הכנס>, עיר, מדינה."),
            ("TAU_RETRIEVED_FROM", "minor",
             re.compile(r"^(?!.*(?:Retrieved|נדלה|doi\.org)).*\.\s+https?://\S+\s*$", re.I),
             "TAU guide: online sources end with \"Retrieved from URL\" / \"נדלה מתוך URL\""),
        ]
    else:
        rules += [
            ("RETRIEVED_FROM", "major", re.compile(r"Retrieved from|נדלה מתוך|אוחזר מ", re.I),
             "APA 7 drops \"Retrieved from\"; give the URL alone (a retrieval date only for pages that change over time: Retrieved Month Day, Year, from URL)"),
            ("AUTHOR_AS_PUBLISHER", "major", re.compile(r"[.:]\s*(?:Author|המחבר|המחברים)\.?\s*$"),
             "APA 7: when the author is also the publisher, omit the publisher"),
            ("THESIS_FORMAT", "major", re.compile(r"\(Unpublished (?:master'?s thesis|doctoral dissertation)\)|\((?:עבודת (?:תזה|דוקטורט|גמר)) שלא פורסמה\)", re.I),
             "APA 7: *Title* [Unpublished master's thesis / Doctoral dissertation, Institution] (square brackets, institution inside)"),
            ("PAPER_PRESENTED", "major", re.compile(r"Paper presented at|Poster (?:session )?presented at|הרצאה שהוצגה ב|הרצאה מ", re.I),
             "APA 7: *Title* [Paper presentation]. Conference Name, City, Country."),
            ("ANONYMOUS_AUTHOR", "minor", re.compile(r"^(?:Anonymous|אנונימי)\.\s*\("),
             "APA 7: with no author, move the title to the author position; use Anonymous only when the work is signed that way"),
            ("PAGE_RANGE_HYPHEN", "minor", re.compile(r"(?<![/\w.])\d{1,5}-\d{1,5}(?![\w/])(?![^\s]*\))"),
             "page ranges take an en dash: 239–256"),
        ]
        if lang == "en" and cit.get("transliterate_in_english_papers"):
            rules.append(("NON_LATIN_TITLE", "minor", re.compile(r"^(?=.*[" + HE_LETTERS + r"])(?!.*\[[A-Za-z][^\]]*\]).*$"),
                          "APA 7 §9.38: in an English paper, transliterate a Hebrew reference and add an English "
                          "translation of the title in [square brackets] (keeping the Hebrew script is allowed, the translation is not optional)"))
    return rules


# 'of', 'the', ... are skipped when an acronym is built from a group author's name: NGBSA
ACRONYM_SKIP = {"of", "the", "and", "for", "on", "in", "&"}


def acronym(name: str) -> str:
    return "".join(w[0] for w in re.split(r"[\s,\-]+", name) if w and w.lower() not in ACRONYM_SKIP).upper()


def lint(path: Path, profile_ref: str | None, lang: str | None):
    raw = path.read_text(encoding="utf-8").replace("\u00a0", " ")
    meta, body = split_front_matter(raw)
    body = rm.resolve(body, "accept")  # check the corrected text, not the review marks
    offset = raw[: len(raw) - len(body)].count("\n")
    # <!-- toc 1: ... --> lines list planned sections; other comments are notes. Drop them,
    # keeping the line count so line numbers still match the draft.
    planned = [m.group(2).strip() for m in re.finditer(r"<!--\s*toc\s*([1-3])\s*:\s*(.+?)\s*-->", body, re.I)
               if m.group(1) == "1"]
    body = re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"), body, flags=re.S)
    profile = load_profile(profile_ref or meta.get("profile") or default_profile_id())
    lang = lang or meta.get("lang") or detect_lang(body)
    labels = profile["labels"][lang]
    cit = profile.get("citation", {})
    body_lines, refs, headings = split_sections(body, labels, offset)
    out: list[Finding] = []

    def add(line, sev, rule, msg):
        out.append(Finding(line=line, severity=sev, rule=rule, message=msg))

    # --- headings -------------------------------------------------------------
    prev = 0
    for ln, lvl, name in headings:
        if prev and lvl > prev + 1:
            add(ln, "major", "HEADING_SKIP", f"heading jumps from level {prev} to {lvl}")
        prev = lvl
    names = [h[2] for h in headings if h[1] == 1] + planned
    intro = {"he": "מבוא", "en": "Introduction"}[lang]
    if profile.get("introduction_heading"):
        for want in ({"he": ["מבוא", "סיכום"], "en": ["Introduction", "Conclusion"]}[lang]):
            if not any(n.startswith(want) for n in names):
                add(1, "minor", "TAU_REQUIRED_SECTION", f"the {profile['id']} profile expects a \"{want}\" section")
    else:
        for ln, lvl, name in headings:
            if name == intro:
                add(ln, "minor", "INTRO_HEADING", "APA 7 does not use an \"Introduction\" heading; the repeated title opens the body")
    if not refs:
        add(1, "major", "NO_REFERENCES", f"no reference section found (expected a level-1 heading: {', '.join(labels['references'])})")

    rh = str(meta.get("running_head", "") or "").strip()
    rh_max = profile.get("running_head", {}).get("max_chars")
    if rh and rh_max and len(rh) > rh_max:
        add(1, "major", "RUNNING_HEAD_LENGTH", f"running head has {len(rh)} characters; the profile allows {rh_max}")

    # --- body text --------------------------------------------------------------
    rules = body_rules(lang, cit)
    if lang == "he":
        he_document_rules(body_lines, add)
    if cit.get("style") == "tau-guide":
        for ln, text in body_lines:
            for m in CITED_IN.finditer(text):
                add(ln, "major", "TAU_SECONDARY_CITATION",
                    "TAU guide: every source named in the text must appear in the reference list, so a secondary "
                    "citation leaves the original unlisted. Credit the source you read and say it reports the data: "
                    "\"על פי נתוני ... שהביא קורטני (Courtenay, 2000)\" · \"לדבריו, בסקירה שערך...\" "
                    "(see references/source-fidelity.md)")
    for ln, text in body_lines:
        plain = text
        for rule, sev, rx, msg in rules:
            for m in rx.finditer(plain):
                add(ln, sev, rule, f"{msg}  →  “{m.group(0).strip()}”")
        # gershayim inside Hebrew abbreviations (עו"ס, ד"ר) are not quotation marks
        quoted = re.sub(r"(?<=[א-ת])[\"״](?=[א-ת])", "״", text)
        for q in re.finditer(r"[\"“”]([^\"“”]+)[\"“”]", quoted):
            if len(q.group(1).split()) >= 40 and not text.lstrip().startswith(">"):
                add(ln, "major", "LONG_QUOTE_INLINE", "quotation of 40+ words must be a block quote (> ...), without quotation marks")
        for q in re.finditer(r"[\"“”]([^\"“”]{3,})[\"“”]\s*\(([^)]*)\)", quoted):
            if YEAR_RE.search(q.group(2)) and not re.search(r"\b(?:p|pp|para)\.|עמ'|פסקה", q.group(2)):
                add(ln, "major", "QUOTE_WITHOUT_PAGE", "direct quotation needs a page number: (Author, Year, p. X) / (מחבר, שנה, עמ' X)")

    # --- references ---------------------------------------------------------------
    ref_keys = []
    for ln, entry in refs:
        for rule, sev, rx, msg in ref_rules(cit, lang):
            if rule == "PAGE_RANGE_HYPHEN":
                if rx.search(re.sub(r"https?://\S+", "", entry)):
                    add(ln, sev, rule, msg)
                continue
            if rx.search(entry):
                add(ln, sev, rule, msg)
        is_he = bool(HEB.search(entry[:40]))
        plain = strip_markup(entry)
        if not is_he:
            authors = plain.split("(")[0]
            if authors.count(".,") >= 1 and "&" not in authors and "..." not in authors and ". . ." not in authors:
                add(ln, "major", "REF_MISSING_AMPERSAND", "use \", &\" before the last author")
        if cit.get("issue_number") == "always" and (
                re.search(r"\*[^*]+,\s*\d+\*\s*,\s*\d", entry) or re.search(r",\s*\*\d+\*\s*,\s*\d", entry)):
            add(ln, "minor", "ISSUE_NUMBER", "APA 7: include the issue number when available: *Journal, 35*(9), 848–852")
        k = reference_key(entry)
        if not k:
            add(ln, "major", "REF_NO_DATE", "could not find the (Year) element")
        else:
            ref_keys.append((ln, k[0], k[1]))
    if profile.get("hebrew_references_first"):
        seen_en = False
        for ln, entry in refs:
            he = bool(HEB.search(strip_markup(entry)[:30]))
            if not he:
                seen_en = True
            elif seen_en:
                add(ln, "minor", "REF_ORDER", "Hebrew sources come before English ones (build_docx.py sorts automatically)")
                break

    # --- cross-check citations <-> references ---------------------------------------
    cited = []
    for ln, text in body_lines:
        for a, y, ctx in list(parenthetical_citations(text)) + list(narrative_citations(text)):
            cited.append((ln, a, y, ctx))
    used = set()
    for ln, a, y, ctx in cited:
        hits = [k for k in ref_keys if name_matches(a, k[1]) and norm_year(k[2]) == norm_year(y)]
        if hits:
            used.update(h[0] for h in hits)
            continue
        loose = [k for k in ref_keys if name_matches(a, k[1]) and norm_year(k[2])[:4] == norm_year(y)[:4]]
        if loose:
            used.update(h[0] for h in loose)
            add(ln, "major", "CITE_YEAR_SUFFIX", f"{a}, {y}: reference list has {loose[0][2]}; make the year suffix match")
        else:
            hint = ""
            if HEB.search(a) and any(not HEB.search(k[1]) and norm_year(k[2]) == norm_year(y) for k in ref_keys):
                hint = ("  [a transliterated foreign author needs the original in parentheses, "
                        "e.g. קורי וקורי (Corey & Corey, 1998)]")
            add(ln, "critical", "CITE_NOT_IN_REFERENCES",
                f"\"{a}, {y}\" has no matching reference entry  →  {ctx.strip()}{hint}")
    for ln, surname, year in ref_keys:
        if ln not in used:
            add(ln, "critical", "REF_NOT_CITED", f"\"{surname} ({year})\" is never cited in the text")

    # dedupe identical findings on the same line
    uniq, seen = [], set()
    for f in sorted(out, key=lambda f: (f["line"], f["rule"])):
        key = (f["line"], f["rule"], f["message"])
        if key not in seen:
            seen.add(key); uniq.append(f)
    return profile, lang, uniq


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input")
    ap.add_argument("--profile")
    ap.add_argument("--lang", choices=["he", "en"])
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    profile, lang, findings = lint(Path(args.input), args.profile, args.lang)
    if args.json:
        print(json.dumps({"profile": profile["id"], "lang": lang, "findings": findings}, ensure_ascii=False, indent=2))
    else:
        print(f"profile={profile['id']} lang={lang}  {len(findings)} finding(s)")
        for f in findings:
            print(f)
    sys.exit(1 if any(f["severity"] == "critical" for f in findings) else 0)


if __name__ == "__main__":
    main()
