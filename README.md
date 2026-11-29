# heb-apa7

A Claude skill for writing, checking and formatting academic papers in **APA 7**, in **Hebrew
(right-to-left) or English**. It delivers a **Word file** with APA layout: indents, double spacing,
heading levels, title page, table of contents and a hanging-indent reference list.

The default rules follow the Tel Aviv University School of Social Work guide *כללי ציטוט ועריכת
רשימת מקורות על-פי APA, מהדורה שביעית* (updated 30.10.2025). A standard APA 7 profile is included,
and switching takes one setting.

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
  - Flags APA 6 leftovers in references: "Retrieved from", publisher city, `doi:`, thesis and conference formats.
- **Reviews existing Word files** (`scripts/extract_docx.py --format-report`). It converts the file to a draft and
  checks margins, fonts, spacing, indents, justification, hanging indents and page numbers.

## Install

**Claude Code:** copy or link this folder into your skills directory:

```bash
# macOS / Linux
ln -s "$(pwd)" ~/.claude/skills/heb-apa7
# Windows (PowerShell, as admin or with developer mode)
New-Item -ItemType SymbolicLink -Path "$env:USERPROFILE\.claude\skills\heb-apa7" -Target (Get-Location)
```

**claude.ai:** zip the folder and upload it under *Settings → Capabilities → Skills*.

Requirements: Python 3.9+ and `pip install python-docx`. Optional on Windows: Microsoft Word for
`scripts/update_fields.ps1`, which refreshes the table of contents and exports a PDF.

## Use

Ask Claude in Hebrew or English, for example:
- "כתוב לי מבוא לעבודה סמינריונית על עבריינות נוער לפי APA, הנה המקורות: ..."
- "תבדוק את העבודה המצורפת לפי כללי APA ותחזיר קובץ Word מתוקן"
- "Format these references in APA 7 and give me the in-text citations"

Or run the scripts directly:

```bash
python scripts/lint_apa.py examples/sample-he.md
python scripts/build_docx.py examples/sample-he.md -o paper.docx
python scripts/build_docx.py examples/sample-en.md -o paper-en.docx --profile apa7-student
python scripts/extract_docx.py my-paper.docx -o draft.md --format-report
```

## Profiles

| Profile | Description |
|---|---|
| `tau-social-work` (default) | TAU School of Social Work guide: TAU title page, table of contents, "מבוא"/"סיכום" headings, `ושות'`. The guide's APA 6 leftovers are corrected and documented in `profiles/tau-social-work.md`. |
| `apa7-student` | Standard APA 7 student paper (APA title page, repeated title, no Introduction heading, `ואחרים`). |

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
scripts/build_docx.py         Markdown → APA .docx (RTL/LTR)
scripts/lint_apa.py           APA / citation checker
scripts/extract_docx.py       .docx → draft + layout report
scripts/update_fields.ps1     refresh TOC/page fields in Word (Windows)
examples/                     sample drafts and their built .docx files
```

## Credits

- The TAU School of Social Work guide is the source of the default profile's rules. The guide itself is not
  redistributed here.
- `references/apa7-core.md` is adapted from [saulmcphd/apa-style](https://github.com/saulmcphd/apa-style) (CC0-1.0).
- For deep Hebrew-language proofreading, use this skill alongside
  [mckova/hebrew-proofreading-academic-writing](https://github.com/mckova/hebrew-proofreading-academic-writing).
