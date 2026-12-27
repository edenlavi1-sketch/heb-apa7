# Source fidelity and the grading loop

Use this when a paper or section is written **from sources the user supplied** (workflow D in `SKILL.md`),
and whenever the user asks you to make sure the sources say what the text says they say.

## 1. Read the sources as text, with pages

```bash
python scripts/extract_pdf.py a.pdf b.pdf c.pdf -d sources/
python scripts/extract_pdf.py sources/a.pdf --find "19,453" --find "self-reliance"
```

Every page starts with `=====PAGE n=====`. That is the PDF page index. Before you write "p. n", check the
journal page number printed in the page header (article numbers like `16(9), 136` often restart at 1).
Keep the `.txt` files beside the draft, outside the repo, and quote from them, not from memory.

## 2. Claim-by-claim checklist

For every sentence that carries a citation, find the passage and check:

| Check | Typical failure | Fix |
|---|---|---|
| **Whose finding is it?** | The source reports *other* studies (intro, literature review, discussion) and the text presents it as the source's own finding. | Say where it comes from: "בהסתמך על מחקרים קודמים...", "בסקירת הספרות שבמבוא למחקרו ציין...". For data from a named study: **TAU profile**: credit the source you read, "על פי נתוני משרד הבריאות האמריקאי שהביא קורטני (Courtenay, 2000)" (no `as cited in`: the guide lists every source named). **apa7-student**: `(Author, year, as cited in Source, year)`. Either way only the source you read goes in the reference list. |
| **Same author, unpublished work** | "(Courtenay, in press)" cited directly when only Courtenay (2000) was read. | **TAU**: "לדבריו, בסקירה מקיפה שערך נמצא כי..." with Courtenay (2000) as the citation. **apa7-student**: `(Courtenay, in press-a, as cited in Courtenay, 2000)`; keep the letter the source uses. |
| **Hedges** | "tend to", "may", "warrant", "important contributors", "associated with" turned into "always", "cause", "the main reason". | Keep the source's strength: נוטים, עשויים, קשורים, מצדיקים, תורמים במידה ניכרת. |
| **Connectives** | Two separate statements in the source joined with "משום ש" / "שכן" / "ולכן", which invents a causal link. "X, coupled with Y, highlights Z" reduced to "X highlights Z". | Keep separate statements separate ("הוא ציין גם כי..."). Keep both halves of a joint claim ("ממצא זה, יחד עם..."). |
| **Words added or dropped** | A qualifier dropped ("age-adjusted" death rate, "most samples"), or a word added that the source doesn't have ("hopelessness" → "חוסר תקווה וייאוש"; "quality of life" → "פגיעה כללית באיכות החיים"). | Translate the source's terms one for one; read each list item against the source. |
| **Scope** | A claim about a subgroup ("especially young men", "older men in Lisbon") applied to everyone, or a comparison ("more than women") stretched to clauses it doesn't cover. The author's analysis of **one participant's** account ("Irritability and withdrawal formed a self-reinforcing sequence", after P12's quote) written as true of the group. A qualitative study written as showing something about a population when it warns its findings "should not be read as prevalence claims". | Repeat the scope in the sentence ("אצל משתתף זה", "בקרב המשתתפים"); "מחקר איכותני ... מלמד כי ... עשויה"; split the sentence if one half is broader. |
| **Unit** | Sample counts written as participant counts ("19,453 משתתפים, רובם גברים מארצות הברית" when the source says 65 of 78 *samples* were from the US). | Attach each number to the unit the source counts: "78 מדגמים, רובם מארצות הברית". |
| **What the source studies** | A topic sentence that promises more than the sources deliver ("נבחן הקשר ... לבין בדידות והשלכותיה" when the studies measured mental health, with loneliness as one item), or a symptom the source frames as a way of *voicing* distress written as a *consequence*. | Name what was measured ("בריאות נפשית, תפקוד חברתי ובדידות"); use the source's framing ("מצוקה ... עשויה להתבטא בדרכים עקיפות"). |
| **Design** | Correlational or qualitative findings written as causal or as prevalence. | "קשר", "נמצא מתאם", "המשתתפים תיארו"; add the source's own caveat when it gives one. |
| **Numbers** | Sample size, ages, percentages, effect sizes, number of studies copied wrong or rounded differently. | Copy from the `.txt`; use `--find` to confirm. Statistics in APA form: `*r* = .27`. |
| **Quotations** | A translated quote presented as verbatim, or a quote without a page. | A translated quote is a paraphrase in quotation marks; it still gets the page: `(Pereira, 2026, p. 12)`. |
| **Section of the source** | Something from the discussion presented as a result; a clinical recommendation ("Implications for practice") presented as a finding. | "בדיון בממצאים הוסיפו החוקרים...", "בהמלצותיו לאנשי מקצוע הוסיף...". |
| **Missing link** | The paragraph's topic (e.g., loneliness) isn't in the cited source at all. | Say what the source does show and make the link yourself, as your own inference ("מכאן ש..."), not as the source's claim. |

Also check the reference entries against the PDF's first page: authors and their order, year, title (sentence
case), journal, volume(issue), pages or article number, DOI.

## 3. Grading rubric (100 points)

| Area | Weight | What earns full marks |
|---|---|---|
| Source fidelity | 30 | Every claim passes the checklist above; nothing attributed to a source that it doesn't say. |
| APA / profile | 25 | Citations and references follow the active profile exactly; the linter is clean except judged minors. |
| Assignment compliance | 15 | Everything the assignment brief asks for: structure, length, number and language of sources, title page, TOC, outline. |
| Coherence and argument | 15 | Each paragraph has one job; the paragraphs follow the order the brief asks for (e.g., general → specific, chronological); transitions are explicit. |
| Academic language | 10 | Formal, precise Hebrew (or English); no colloquialisms, no overclaiming, consistent terms. |
| Formatting (rendered) | 5 | The rendered PDF passes `check_render.py`: no wrapped citations, no split prefixes, TOC filled. |

## 4. The loop

1. Write or revise the draft. Run `lint_apa.py`, then **rebuild** (build → `update_fields.ps1 -Pdf` →
   `check_render.py`). Grading a stale PDF wastes a round.
   - When the paper came as the user's `.docx`, run the deterministic checks on **their file first**
     (`extract_docx.py --format-report`, `lint_apa.py` on the extracted draft, and `check_render.py` on a PDF of a
     *copy* of their file). Their file can carry problems no text edit fixes: a Hebrew font that falls back to
     Times New Roman, leftover shading, a 60-character running head, a TOC entry that matches no heading,
     citations displayed out of order (Google Docs exports put citation punctuation in right-to-left runs).
     Each one costs a grading round if the grader finds it first.
   - Fix by rebuilding from the draft with `build_docx.py`, not by patching the user's runs in place: a patched
     citation copies the file's broken direction flags and keeps its fonts and colours.
2. Grade with an **independent grader subagent**, not your own judgment of your own text. Give it: the draft
   (`.md`), the rendered PDF, the extracted source `.txt` files, the assignment brief, the profile `.md`, and
   this rubric. Ask for a score per area, every deduction with the quoted sentence and the source passage, and
   a fix for each. Reuse the same grader (SendMessage) across rounds so its standard stays fixed.
3. Fix every deduction you agree with. Check each fix against the source yourself; graders also make mistakes.
   A grader's later suggestion can contradict its earlier deduction (e.g. proposing "שכן" between two statements
   after penalizing an invented causal link there). Keep the earlier, source-based ruling and tell the grader why.
   Before the next round, run `lint_apa.py` and `check_render.py` again: the language and order checks catch the
   common regressions (`HE_FRAGMENT`, `HE_SPELLING_MIX`, `BIDI-ORDER`).
4. Repeat until the target score (e.g., 98) or the round limit the user set. Report the score per round.
5. Hand over: the `.docx`, the final score, placeholders still open (`[חסר: ...]`), and any judgment calls.
