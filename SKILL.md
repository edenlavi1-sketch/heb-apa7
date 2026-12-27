---
name: heb-apa7
description: >
  Write, format, check and fix academic papers in APA 7 style, in Hebrew (right-to-left) or English,
  and deliver them as a Word (.docx) file with correct indents, double spacing, headings, title page,
  table of contents and hanging-indent reference list. Default rules: Tel Aviv University School of
  Social Work APA 7 guide (switchable profiles). Use for any request to write or edit a seminar paper,
  עבודה סמינריונית, מטלה, תת-פרק, עבודה אקדמית, סקירת ספרות, הצעת מחקר, תקציר, or to format citations,
  הפניות, ציטוט, רשימת מקורות, ביבליוגרפיה, APA, APA 7, "עשה לי APA", "תבדוק לי את המקורות",
  or to turn text into an APA Word document. Reviews return the paper as a Word file with layout fixed and
  every text change as a tracked change with a comment, colored by category, plus a score.
---

# heb-apa7: APA 7 papers in Hebrew or English, delivered as Word

Paths below are relative to this skill's folder. The scripts need Python 3.9+ and `python-docx`
(`pip install python-docx`); `extract_pdf.py` and `check_render.py` also need PyMuPDF (`pip install pymupdf`).

## 1. Choose the profile

| Profile | When |
|---|---|
| `tau-social-work` (**default**) | **TAU guide as written**: Tel Aviv University, School of Social Work (updated 30.10.2025). TAU title page, table of contents, "מבוא"/"סיכום", `ושות'`, and the guide's own reference forms ("Retrieved from", `Author` as publisher, thesis and conference formats, hyphenated page ranges). |
| `apa7-student` | **Official APA 7** student paper: APA title page, no table of contents, repeated title, no "Introduction" heading, `ואחרים`, APA 7 reference forms. |

The two profiles are kept separate: TAU never "corrects" the guide toward APA 7, and APA 7 never
adopts TAU conventions. `profiles/apa7-student.md` lists every difference between them.

Resolution order: the user's explicit request → `profile:` in the draft's front matter → `--profile` →
env `HEB_APA7_PROFILE` → `config.json` (`default_profile`). If the user names another
institution, ask for its guide and create `profiles/<id>.json` + `.md` by copying the closest profile.

**Read before writing:** the active profile's `.md` (e.g. `profiles/tau-social-work.md`). Then, as needed,
`references/reference-templates.md` (every reference you write), `references/apa7-core.md` (style, numbers,
statistics, tables), `references/hebrew-style.md` (Hebrew papers), and `references/source-fidelity.md`
(writing from sources the user supplied, and the grading loop).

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
   file opens (or Ctrl+A, F9). For Hebrew papers, run `python scripts/check_render.py paper.pdf` on the
   exported PDF; it flags citations broken across lines (`LTR-WRAP`), English spans displayed out of order
   (`BIDI-ORDER`: `(2000 ,Courtenay)`, `(12 .Pereira, 2026, p)`) and other bidi problems Word introduced.
   - Drive Word only through `update_fields.ps1` (it turns alerts off). It saves the file, so run it on a
     copy, never on the user's original. If it doesn't return within a minute or two, Word is waiting on a
     hidden dialog: stop the `WINWORD` process that has no window title and run it again.
6. Hand over the `.docx` path, plus any `[חסר]` gaps and judgment calls.

### B. Check or fix an existing paper → return a **review file** (default)
Don't silently rewrite the paper. Return the paper rebuilt with correct layout, and every text change visible
for the user to accept or reject.

1. `.docx`: `python scripts/extract_docx.py paper.docx -o draft.md --format-report`. This converts the paper
   to a draft and reports layout problems: margins, fonts (including the Hebrew font Word actually falls back
   to), spacing, indents, justification, hanging indent, page numbers, the running head's length, leftover
   shading or highlight, and static table-of-contents entries that match no heading. The static TOC is kept
   in the draft as an `<!-- original TOC: ... -->` note: turn its unwritten entries into planned
   `<!-- toc N: ... -->` lines and make the written headings use the same wording as the TOC.
   For a Hebrew paper, also export a PDF of a **copy** of the user's file (`update_fields.ps1 -Pdf`) and run
   `check_render.py` on it, so citations their file already displays out of order are found now.
   Pasted text: save it as `draft.md` with front matter.
   **Never patch the user's `.docx` in place** (editing its runs or XML). Files from Google Docs split every
   word into its own run with direction flags; an edited citation inherits broken bidi, and the file keeps its
   wrong fonts, shading and running head. Always rebuild from the draft with `build_docx.py`.
2. `python scripts/lint_apa.py draft.md` for citations, the reference list and statistics.
3. Read the paper yourself as well. The linter misses wrong source-type templates, sentence case vs Title Case,
   missing elements, italics, and tense or voice. Verify reference details (authors, issue, pages, DOI) online
   when you can.
4. Write `review.md`:
   - **Apply layout fixes directly** (title page, heading levels, reference heading, block quotes, table
     structure). The builder adds all indents, spacing, fonts and page numbers. List these fixes in the front
     matter `review_applied:` (`;`-separated) so they appear in the summary comment.
   - **Mark every text change** with review marks (§4b), each with a `[category:severity]` comment that says
     what's wrong and which rule applies. Language and style suggestions are marked too, as `language` /
     `style`, `minor`. Never apply them silently.
   - Missing title-page details: `[חסר: ...]` placeholders, listed in `review_applied`.
5. Build: `python scripts/build_docx.py review.md -o "<name> - סקירה.docx"`. Marks default to `--changes track`:
   Word tracked changes, one reviewer name per category (so Word colors each category differently),
   a comment card per change, and a summary comment on the title with the score (out of 100), counts by
   severity and category, and the fixes applied directly.
   - `--changes color`: the same content as fixed red-strikethrough / green markup with numbered badges in the
     category color (for viewers without track changes). Offer it when the user wants a colored file.
   - `--changes accept`: the clean corrected file, as if every change were accepted.
6. Run `scripts/update_fields.ps1` on the result (table of contents). In the chat, report the score, the critical
   items and anything you couldn't verify. Don't paste the whole review into the chat: the file is the deliverable.

### C. Citations and references only
Format each source with `references/reference-templates.md` (under TAU, §3a of the profile replaces some
source types), in the paper's language conventions, and
give the matching in-text forms (parenthetical and narrative). Sort them as the profile says (TAU:
Hebrew א–ת, then English A–Z). If useful, offer a `.docx` with just the reference list: a draft whose only
section is `# רשימת מקורות` / `# References`, built with `--no-title-page --no-toc`.

### D. Write a section or sub-chapter from the user's sources (with grading)
Typical course assignment: one written sub-chapter from 3–5 attached articles, plus a title page, a table
of contents that outlines the whole paper, and a reference list. Read `references/source-fidelity.md` first.

1. Extract the sources: `python scripts/extract_pdf.py *.pdf -d <work>/sources/`. Read the assignment brief
   (PDF, .docx or .odt) for the required structure, number of paragraphs, sources and their language.
2. Write the draft (start from the user's own draft when there is one; keep their argument). Check every cited
   sentence against the source text with the checklist in `references/source-fidelity.md`.
3. Outline sections that aren't written go in the table of contents only, as planned entries, in the order
   they appear (see §4): `<!-- toc 1: מבוא -->` before the first heading, `<!-- toc 2: ... -->` under it,
   remaining chapters before `# רשימת מקורות`.
4. Lint, build, `update_fields.ps1 -Pdf`, then `python scripts/check_render.py paper.pdf` (Hebrew bidi:
   wrapped citations, out-of-order citations and statistics, split "מ-30", empty TOC). If the user's draft
   came as a `.docx`, run workflow B step 1 on it first.
5. If the user asked for a score: run the grading loop in `references/source-fidelity.md` §4 with an
   independent grader subagent, up to the round limit, rebuilding before every round.
6. Hand over the `.docx` (and the score per round, if graded). List the `[חסר: ...]` placeholders the user still has to fill.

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
<!-- toc 2: פרק מתוכנן -->   ← TOC line without a page number for a section not written (levels 1–3);
                                 put it where the section belongs in the outline
<!-- any other comment -->     ← a note to yourself; not printed

# תקציר        ← (optional) own page, no indent; "*מילות מפתח:* ..." line is indented
# נספח א'      ← appendices ("נספח", "נספח:", "Appendix") start on a new page

# רשימת מקורות   ← new page; ONE ENTRY PER LINE; auto-sorted (Hebrew first) + hanging indent
לאופר, ז. (1980). *ילדים במצוקה*. צ'ריקובר.
Ray, O., & Ksir, C. (1987). *Drugs, society, and human behavior* (4th ed.). Mosby.
```

English papers use the same syntax: `# Abstract`, `# References`, `**Table 1**`, `*Note.*`, `# Appendix A`.
Pass `--no-sort-references` to keep the written order. A literal asterisk is `\*`.

### 4b. Review marks (CriticMarkup)

| Mark | Meaning |
|---|---|
| `{~~old~>new~~}` | replace |
| `{--text--}` | delete |
| `{++text++}` | insert |
| `{==text==}` | point at text without changing it (needs a comment) |
| `{>>[category:severity] what's wrong \|\| rule / how to fix<<}` | comment. It attaches to the mark directly before it; anywhere else it's a standalone note. `\|\|` starts a new line. |

Categories (each with its own color): `citations` (ציטוטים והפניות), `format` (עיצוב APA), `language` (לשון),
`style` (סגנון), `stats` (סטטיסטיקה), `tables` (טבלאות ואיורים).
Severities: `critical` (−3), `major` (−2), `minor` (−1); score = 100 − total, floor 0.
Write comments in the paper's language. Keep `*italic*` inside the change, not around it:
`{~~ביטחון סוציאלי, 161-127~>*ביטחון סוציאלי, 97*, 127–162.~~}`.

```markdown
וקורי וקורי ({++Corey & Corey, ++}{>>[citations:critical] מחבר לועזי בטקסט עברי: השם המקורי בסוגריים || מדריך ת"א: ספינר (Spanier) טען כי...<<}1998) מתארים
עבדתי 10{~~-~>–~~}{>>[format:minor] טווח מספרים: קו מפריד בינוני<<}12 שעות
```

`lint_apa.py` checks the accepted text. `--changes accept|reject` gives the corrected or the original version.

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
Hebrew paper are left-to-right paragraphs. English spans of up to 80 characters (citations, names) get
no-break spaces and hyphens, so a line wrap can't strand their parentheses, and "מ-30" / "ה-90" get a
non-breaking hyphen. Don't type no-break spaces into the draft yourself. The table of contents uses
styles in the body font.

## 6. Hard rules
- Don't fabricate references or bibliographic details. Verify unfamiliar sources when you have web access,
  and say when you could not.
- Don't attribute to a source what it doesn't say. When writing from supplied sources, check each claim
  against the source text (`references/source-fidelity.md`): whose finding it is, hedges, scope, design.
- Every in-text citation has a reference entry and vice versa (except personal communications). Under
  `tau-social-work` this rules out `as cited in`: credit the source that was read
  (`נתונים ... שהביא קורטני (Courtenay, 2000)`); see the profile's special cases.
- Keep the user's content; edit form unless asked to rewrite.
- The profile's rules win over the generic APA rules. Under `tau-social-work`, follow the guide as written,
  including where it differs from APA 7 (§3a of `profiles/tau-social-work.md`); where the guide contradicts
  itself, use the "Where the guide contradicts itself" table. If the user asks what official APA 7 says,
  answer from `profiles/apa7-student.md` without changing the TAU forms in their paper.
- Hebrew papers: Hebrew conventions in references (`ו` before the last author, `עמ'`, `בתוך`, `(עורכים)`,
  `בדפוס`, `ללא תאריך`); English sources keep the English conventions (`&`, `pp.`, `In`, `(Eds.)`).
