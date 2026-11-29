---
name: heb-apa7
description: >
  Write, format, check and fix academic papers in APA 7 style, in Hebrew (right-to-left) or English,
  and deliver them as a Word (.docx) file with correct indents, double spacing, headings, title page,
  table of contents and hanging-indent reference list. Default rules: Tel Aviv University School of
  Social Work APA 7 guide (switchable profiles). Use for any request to write or edit a seminar paper,
  עבודה סמינריונית, מטלה, עבודה אקדמית, סקירת ספרות, הצעת מחקר, תקציר, or to format citations,
  הפניות, ציטוט, רשימת מקורות, ביבליוגרפיה, APA, APA 7, "עשה לי APA", "תבדוק לי את המקורות",
  or to turn text into an APA Word document.
---

# heb-apa7: APA 7 papers in Hebrew or English, delivered as Word

Paths below are relative to this skill's folder. The scripts need Python 3.9+ and `python-docx`
(`pip install python-docx`).

## 1. Choose the profile

| Profile | When |
|---|---|
| `tau-social-work` (**default**) | Tel Aviv University, School of Social Work guide (updated 30.10.2025). Title page with institution, table of contents, "מבוא"/"סיכום", `ושות'`. |
| `apa7-student` | Plain APA 7 student paper: title page per APA, no table of contents, repeated title, no "Introduction" heading, `ואחרים`. |

Resolution order: the user's explicit request → `profile:` in the draft's front matter → `--profile` →
env `HEB_APA7_PROFILE` → `config.json` (`default_profile`). If the user names another
institution, ask for its guide and create `profiles/<id>.json` + `.md` by copying the closest profile.

**Read before writing:** the active profile's `.md` (e.g. `profiles/tau-social-work.md`). Then, as needed,
`references/reference-templates.md` (every reference you write), `references/apa7-core.md` (style, numbers,
statistics, tables), and `references/hebrew-style.md` (Hebrew papers).

## 2. Language

Each paper is **either Hebrew or English**. Only cited sources may be in the other language:
English references and citations inside a Hebrew paper are expected and handled. Set `lang: he` or
`lang: en` in the front matter (auto-detected otherwise). Hebrew papers are built right-to-left with
David 12; English papers left-to-right with Times New Roman 12 (from the profile).

## 3. Workflows

### A. Write a new paper or section
1. Collect what the title page needs (title, student name/ID, course, lecturer, date) and the sources.
   **Never invent sources, authors, years, pages or DOIs.** Use only what the user gave you or what you
   verified (web search, DOI lookup). Mark gaps as `[חסר: עמודים]` / `[missing: pages]` and list them for the user.
2. Write the draft as Markdown (syntax in §4), following the profile: heading levels, citation forms,
   Hebrew-first ordering inside parentheses, a page number for every direct quotation, block quotes for 40+ words.
3. Check: `python scripts/lint_apa.py draft.md`. Fix every critical finding (citation ↔ reference
   mismatches) and judge the others in context; they are heuristics.
4. Build: `python scripts/build_docx.py draft.md -o paper.docx`.
5. On Windows with Word: `powershell -NoProfile -File scripts/update_fields.ps1 -Docx paper.docx [-Pdf paper.pdf]`
   fills in the table of contents. Otherwise tell the user that Word will offer to update fields when the
   file opens (or Ctrl+A, F9).
6. Hand over the `.docx` path, plus any `[חסר]` gaps and judgment calls.

### B. Check or fix an existing paper
1. `.docx`: `python scripts/extract_docx.py paper.docx -o draft.md --format-report`. This converts the paper
   to a draft and reports layout problems: margins, fonts, spacing, indents, justification, hanging indent,
   page numbers. Pasted text: save it as `draft.md` with front matter.
2. `python scripts/lint_apa.py draft.md` for citations, the reference list and statistics.
3. Read the paper yourself as well. The linter misses wrong source-type templates, sentence case vs Title Case,
   missing elements, italics, and tense or voice.
4. Report findings as a table: **מיקום / בעיה / כלל / תיקון** (location, problem, rule, fix), critical first.
   Don't rewrite the user's argument; fix form, not content, unless asked.
5. If the user wants a corrected file: apply the fixes to `draft.md` and rebuild with `build_docx.py`
   (this restores all indents and spacing from the profile).

### C. Citations and references only
Format each source with `references/reference-templates.md`, in the paper's language conventions, and
give the matching in-text forms (parenthetical and narrative). Sort them as the profile says (TAU:
Hebrew א–ת, then English A–Z). If useful, offer a `.docx` with just the reference list: a draft whose only
section is `# רשימת מקורות` / `# References`, built with `--no-title-page --no-toc`.

## 4. Draft syntax (input for the scripts)

```markdown
---
profile: tau-social-work        # optional; default from config.json
lang: he                        # he | en
title: עבריינות נוער במגזר היהודי והערבי בישראל
course: קורס כתיבה מדעית, שנה א', תשפ"ו
instructor: ד"ר נגה צור
author: ישראלה ישראלי
student_id: 123456789           # TAU title page: "מוגש על ידי"
date: פברואר, 2026
# institution / department default from the profile; apa7-student also uses: affiliation, author_note
# running_head: עבריינות נוער   (only if the lecturer asks)
# toc: false / title_page: false  (override the profile; or --no-toc / --no-title-page)
---

# מבוא                          ← level 1 (centered, bold)
## כותרת                        ← level 2 (flush right, bold)
### כותרת                       ← level 3 (flush right, bold italic)
#### כותרת.                     ← level 4 (indented, bold, run-in: the next paragraph continues the line)
##### כותרת.                    ← level 5 (indented, bold italic, run-in)

Paragraph text with *italic* and **bold**. Blank line = new paragraph (first-line indent added).

> Block quotation of 40+ words, no quotation marks. (לוין, 1997, עמ' 56)

- list item        1. numbered item

**טבלה 1**
*כותרת הטבלה בנטוי*
| עמודה | עמודה |
|---|---|
| ערך | ערך |
*הערה.* הערה לטבלה.

![Figure description](figure1.png)
\pagebreak

# תקציר        ← (optional) own page, no indent; "*מילות מפתח:* ..." line is indented
# נספח א'      ← appendices start on a new page

# רשימת מקורות   ← new page; ONE ENTRY PER LINE; auto-sorted (Hebrew first) + hanging indent
לאופר, ז. (1980). *ילדים במצוקה*. צ'ריקובר.
Ray, O., & Ksir, C. (1987). *Drugs, society, and human behavior* (4th ed.). Mosby.
```

English papers use the same syntax: `# Abstract`, `# References`, `**Table 1**`, `*Note.*`, `# Appendix A`.
Pass `--no-sort-references` to keep the written order. A literal asterisk is `\*`.

## 5. What the Word file gets (from the profile)

A4, 2.54 cm margins · body font and size per language · double spacing everywhere (tables single) ·
1.27 cm first-line indent · no space between paragraphs · right alignment (Hebrew) or left (English), never
justified · page number on every page, including the title page (left in Hebrew, right in English) · 5 APA heading
levels as Word Heading 1–5 styles (navigation pane and table of contents work) · title page per profile ·
table of contents (TAU) · APA tables (horizontal rules only, right-to-left column order in Hebrew) · block quotes
indented 1.27 cm · reference list on a new page, sorted, with a 1.27 cm hanging indent.

**Mixed Hebrew/English text:** in Hebrew paragraphs the builder puts English names, citations, statistics and
URLs in their own left-to-right runs and keeps Hebrew text and punctuation right-to-left, so
`(Ray & Ksir, 1987).` and `*t*(238) = 2.41, *p* = .017` display correctly in Word. English reference entries in a
Hebrew paper are left-to-right paragraphs.

## 6. Hard rules
- Don't fabricate references or bibliographic details. Verify unfamiliar sources when you have web access,
  and say when you could not.
- Every in-text citation has a reference entry and vice versa (except personal communications).
- Keep the user's content; edit form unless asked to rewrite.
- The profile's rules win over the generic APA rules. Where the TAU guide's own examples are outdated (APA 6),
  follow the "Corrections to the guide" table in `profiles/tau-social-work.md` and mention it when it affects the user.
- Hebrew papers: Hebrew conventions in references (`ו` before the last author, `עמ'`, `בתוך`, `(עורכים)`,
  `בדפוס`, `ללא תאריך`); English sources keep the English conventions (`&`, `pp.`, `In`, `(Eds.)`).
