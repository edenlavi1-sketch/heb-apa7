# heb-apa7

A Claude skill for writing, checking and formatting academic papers in **APA 7**, in **Hebrew
(right-to-left) or English**. It delivers a **Word file** with APA layout: indents, double spacing,
heading levels, title page, table of contents and a hanging-indent reference list.

It has two separate rule sets. The default follows the Tel Aviv University School of Social Work
guide *כללי ציטוט ועריכת רשימת מקורות על-פי APA, מהדורה שביעית* (updated 30.10.2025) as written.
The other follows official APA 7. Switching takes one setting.

## What it does

- **Writes** papers and sections that follow the active profile's citation, reference and heading rules.
- **Builds `.docx`** from a Markdown draft (`scripts/build_docx.py`):
  - Hebrew papers are right-to-left in David 12, with English citations, statistics and URLs kept as correct left-to-right runs.
  - Every paper gets 2.54 cm margins, double spacing, a 1.27 cm first-line indent and no paragraph spacing.
  - Headings use the 5 APA levels, mapped to Word Heading styles.
  - The title page, table of contents and APA tables follow the profile.
  - The reference list is sorted (Hebrew first) with a hanging indent.
- **Checks** drafts (`scripts/lint_apa.py`):
  - Matches in-text citations against the reference list.
  - Flags et al. / `ושות'` misuse, `&` vs `ו`, and quotations without page numbers.
  - Flags *p*-value and leading-zero mistakes.
  - Checks reference forms against the active profile: TAU ("Retrieved from", thesis and conference formats as in the guide, no issue number for continuously paginated or article-numbered journals, no `as cited in`) or APA 7 (URL only, `[Unpublished master's thesis]`, en dashes, transliterated Hebrew titles in English papers), plus publisher city and `doi:` in both.
  - Hebrew: concessive-clause fragments ("אף ש..." with no main clause) and mixed spellings (לעיתים / לעתים).
- **Reviews existing Word files** (`scripts/extract_docx.py --format-report`). It converts the file to a draft and
  checks margins, fonts (including the Hebrew font Word falls back to when none is set), spacing, indents,
  justification, hanging indents, page numbers, the running head's length, leftover shading, and static
  table-of-contents entries (Google Docs / Word content controls) that match no heading.
- **Returns a review file instead of silently rewriting** (inspired by
  [saulmcphd/apa-style](https://github.com/saulmcphd/apa-style)). Layout is fixed directly. Every text change is a
  Word **tracked change**, with one color per category (citations, APA format, language, style, statistics,
  tables) and a comment explaining the rule. A summary comment on the title gives a score out of 100.
  Accept or reject each change in Word. `--changes color` gives the same content as fixed red/green markup
  with numbered badges, and `--changes accept` gives the clean corrected file.
  See `examples/review-en.md` and `SKILL.md` §4b.
- **Writes from your sources and grades the result** (`SKILL.md` workflow D, `references/source-fidelity.md`):
  - `scripts/extract_pdf.py` turns the articles into text with page markers and finds phrases and numbers, so each claim
    can be checked against its source.
  - A claim-by-claim checklist covers whose finding it is, hedges, scope, design and numbers. A weighted rubric and an
    independent grader loop run until a target score.
  - Planned chapters of a course outline go in the table of contents without page numbers (`<!-- toc 2: ... -->`).
  - `scripts/check_render.py` reads the PDF Word exports and flags Hebrew bidi problems: citations broken across lines,
    citations and statistics displayed out of order (`(2000 ,Courtenay)`, common in Google Docs exports),
    "מ-" split from its number, an empty TOC.

## Install

**Claude Code:** copy or link this folder into your skills directory:

```bash
# macOS / Linux
ln -s "$(pwd)" ~/.claude/skills/heb-apa7
# Windows (PowerShell, as admin or with developer mode)
New-Item -ItemType SymbolicLink -Path "$env:USERPROFILE\.claude\skills\heb-apa7" -Target (Get-Location)
```

**claude.ai:** zip the folder and upload it under *Settings → Capabilities → Skills*.

Requirements: Python 3.9+ and `pip install python-docx`. For PDF sources and render checks:
`pip install pymupdf`. Optional on Windows: Microsoft Word for
`scripts/update_fields.ps1`, which refreshes the table of contents and exports a PDF.

## Use

Ask Claude in Hebrew or English, for example:
- "כתוב לי מבוא לעבודה סמינריונית על עבריינות נוער לפי APA, הנה המקורות: ..."
- "תבדוק את העבודה המצורפת לפי כללי APA ותחזיר קובץ Word מתוקן"
- "Format these references in APA 7 and give me the in-text citations"
- "כתוב תת-פרק על סמך ארבעת המאמרים המצורפים ותיאור המטלה, ודרג עד ציון 98"

Or run the scripts directly:

```bash
python scripts/lint_apa.py examples/sample-he.md
python scripts/build_docx.py examples/sample-he.md -o paper.docx
python scripts/build_docx.py examples/sample-en.md -o paper-en.docx --profile apa7-student
python scripts/extract_docx.py my-paper.docx -o draft.md --format-report
python scripts/build_docx.py examples/review-en.md                    # tracked changes + comments
python scripts/build_docx.py examples/review-en.md --changes color    # red/green markup + badges
python scripts/build_docx.py examples/subchapter-he.md                # sub-chapter + planned TOC outline
python scripts/extract_pdf.py article.pdf --find "self-reliance"      # source text with page markers
powershell -NoProfile -File scripts/update_fields.ps1 -Docx paper.docx -Pdf paper.pdf
python scripts/check_render.py paper.pdf                              # bidi / layout check of Word's output
```

## Profiles

| Profile | Description |
|---|---|
| `tau-social-work` (default) | The TAU School of Social Work guide as written: TAU title page, table of contents, "מבוא"/"סיכום" headings, `ושות'`, and the guide's reference forms where they differ from APA 7. Where the guide contradicts itself, the choice is documented in `profiles/tau-social-work.md`. |
| `apa7-student` | Official APA 7 student paper (APA title page, repeated title, no Introduction heading, `ואחרים`, APA 7 reference forms). `profiles/apa7-student.md` lists every difference from TAU. |

Switch the default in `config.json`, per paper with `profile:` in the draft's front matter, or with
`--profile`. To add an institution, copy a profile `.json` + `.md` pair and edit it.

## Layout

```
SKILL.md                      skill instructions (workflows, draft syntax)
config.json                   default profile
profiles/*.json|md            layout settings + rules per institution
references/apa7-core.md       APA 7 style, numbers, statistics, tables, citations
references/reference-templates.md   Hebrew + English templates per source type
references/hebrew-style.md    academic Hebrew and bidi notes
references/source-fidelity.md checking claims against sources; grading rubric and loop
scripts/build_docx.py         Markdown → APA .docx (RTL/LTR), review modes
scripts/review_markup.py      review marks (CriticMarkup), categories, scoring
scripts/lint_apa.py           APA / citation checker
scripts/extract_docx.py       .docx → draft + layout report
scripts/extract_pdf.py        source PDFs → text with page markers, phrase finder
scripts/check_render.py       bidi / layout check of the PDF Word exports
scripts/update_fields.ps1     refresh TOC/page fields in Word (Windows)
examples/                     sample drafts and their built .docx files
```

## Credits

- The TAU School of Social Work guide is the source of the default profile's rules. The guide itself is not
  redistributed here.
- `references/apa7-core.md` is adapted from [saulmcphd/apa-style](https://github.com/saulmcphd/apa-style) (CC0-1.0).
- For deep Hebrew-language proofreading, use this skill alongside
  [mckova/hebrew-proofreading-academic-writing](https://github.com/mckova/hebrew-proofreading-academic-writing).
