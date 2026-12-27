# Profile: `tau-social-work` (default)

Source: *כללי ציטוט ועריכת רשימת מקורות בעבודות מדעיות על-פי ה-APA, מהדורה שביעית*,
Tel Aviv University, Bob Shapell School of Social Work (updated 30.10.2025).

This profile follows **the TAU guide as written**, including where the guide differs from
official APA 7 (for example "Retrieved from", "Author" as publisher, the thesis and conference
formats). It wins over `references/apa7-core.md` and `references/reference-templates.md`
wherever they differ; the TAU forms are in [§3a](#3a-tau-reference-forms-where-the-guide-differs-from-apa-7).
For official APA 7, use the `apa7-student` profile; `profiles/apa7-student.md` lists every
difference between the two.

Where the guide contradicts **itself**, its stated rule wins over its examples, and obvious
typos are fixed. Each such choice is listed in
[Where the guide contradicts itself](#where-the-guide-contradicts-itself).

Machine-readable layout settings live in `tau-social-work.json` (used by `build_docx.py`).

---

## 1. Paper format (הנחיות כלליות)

| Element | Rule |
|---|---|
| Required parts | עמוד שער, תוכן עניינים, מבוא, סיכום, רשימת מקורות (unless the lecturer says otherwise). Optional: תקציר, נספחים. |
| Submission | Via Moodle; a printed copy to the TA's (or lecturer's) mailbox only if requested. |
| Font | Hebrew: **David 12**. English: Times New Roman 12, Calibri 11, Arial 11 or Georgia 11, one font throughout. |
| Line spacing | Double, everywhere (including references). Tables may be single-spaced. |
| Margins | 2.54 cm on every side. |
| Paragraphs | First line indented (guide: 5–7 spaces / TAB; builder: 1.27 cm). **No** space before or after paragraphs. |
| Alignment | Hebrew: right. English: left. **Never** justified on both sides. |
| Page numbers | Every page, including the title page (page 1). Hebrew: page number at the left of the header; English: right. |
| Running head | Not required for student papers unless the lecturer asks. If used: short title (≤50 characters incl. spaces) + page number. A full title in the header of a user's file usually exceeds 50: remove it or shorten it. `extract_docx.py --format-report` and `lint_apa.py` check the length. |

### Heading levels (ראשי פרקים)

| Level | Format (Hebrew mirrors English: "flush left" becomes flush **right**) | Markdown |
|---|---|---|
| 1 | Centered, bold. Text starts on a new indented paragraph. | `# מבוא` |
| 2 | Flush right, bold. Text starts on a new indented paragraph. | `## עבריינות נוער בישראל` |
| 3 | Flush right, bold italic. Text starts on a new indented paragraph. | `### הבדלי מגדר` |
| 4 | Indented, bold, ends with a period; text continues on the same line. | `#### עבריינות בקרב נערות.` |
| 5 | Indented, bold italic, ends with a period; text continues on the same line. | `##### נערות עד גיל 16.` |

Unlike generic APA 7, this profile **does** use an "מבוא" heading, a "סיכום" heading
and a table of contents.

### Title page (עמוד שער)

Centered elements, in this order (see `examples/sample-he.md`):

1. Organization: אוניברסיטת תל אביב / בית הספר לעבודה סוציאלית ע"ש בוב שאפל
2. Course name, year (e.g. קורס כתיבה מדעית, שנה א', תשפ"ו)
3. Title of the paper (bold), in the middle of the page
4. מוגש לידי: (lecturer) / מוגש על ידי: (student name and/or ID number)
5. Submission month and year (e.g. פברואר, 2026)

---

## 2. In-text citations (הפניה למקורות בגוף העבודה)

### Basic principles
- Every source cited in the text appears in the reference list, and vice versa.
- A Hebrew source is cited in Hebrew; a foreign-language source in its original language.
- Several sources in one parenthesis: alphabetical, separated by `;`. Same author: by year.
- **Hebrew sources first, then English**, in the same parenthesis:
  `(בורקוב, 1983; וייס, 1984; Adler & Kandel, 1982; Kandel et al., 1978)`
- A foreign author named in a Hebrew sentence: Hebrew transliteration, then the original
  in parentheses with the year: `סמית' (Smith, 1983) השווה את זמן התגובה...`

### Placement
| Where | Example |
|---|---|
| After the sentence | `...הם בעיקר צעירים ומעדות המזרח (לאופר, 1980).` |
| Start of sentence (narrative) | `לאופר (1980) טען כי...` / `במחקר על זמן תגובה (Smith, 1983) נמצא כי...` |
| Repeat in the same paragraph | Narrative repeat may drop the year: `סמית' מצא גם כי...` (parenthetical citations always keep the year). |
| Mid-sentence | `מחקר ייחודי בתחום זה (לאופר, 1980) הראה ש...` |
| Several sources | `(לאופר, 1980; מילוא, 2000; נתנאל, 1998)` / `(Klein, 2000; Laufer, 1980; Meri, 1978)` |

### By number of authors
| Authors | Hebrew | English |
|---|---|---|
| 1 | `(לאופר, 1980)` · `לאופר (1980)` | `(Smith, 1983)` · `Smith (1983)` |
| 2 (always both names) | `(פסטרנק ופרס, 1985)` · `פסטרנק ופרס (1985)` | `(Ray & Ksir, 1987)` · `Ray and Ksir (1987)` |
| 3+ (from the first citation) | `(כהן ושות', 1995)` · `כהן ושות' (1995)` | `(Cohen et al., 2025)` · `Cohen et al. (2025)` |

`ושות'` is this profile's form (not `ואחרים`). `lint_apa.py` flags the other forms.

### Special cases
| Case | Example |
|---|---|
| Different authors, same surname: add initials | `ע. פלד (1983) וי. פלד (1980) מצאו...` · `(י. פלד, 1980; ע. פלד, 1983)` |
| Same author, different years: chronological, in press last | `(ברנע, 1978, 1985, 1989, בדפוס)` |
| Same author, same year: letter suffixes, assigned by title order (the same letters in the reference list) | `(ברנע ושות', 1977 א', 1977 ב')` · `(Bruce, 1980a, 1980b)` |
| Organization as author: full name every time, or full name first and an accepted abbreviation afterwards | `(National Gambling Board of South Africa, 2005)` then `(NGBSA, 2005)` |
| Electronic source with no author: the organization's site as author | `(אתר הכנסת, 2018)` |
| Electronic source with no date | `(אתר הכנסת, ללא תאריך)` · `(Knesset, n.d.)` (see [contradictions](#where-the-guide-contradicts-itself), row 4) |
| DSM | First mention: the association, the full name of the edition and the year: `American Psychiatric Association (*Diagnostic and Statistical Manual of Mental Disorders*, 5th ed., 2013)`. Afterwards by edition: `DSM-5 (2013)`, `DSM-IV-TR (2000)`. |
| Personal communication (in text only, never in the reference list) | `(ע. טברסקי, קומוניקציה אישית, 14 מאי, 2010)` · `(O. Reiss, personal communication, April 18, 2010)` |
| Data a source reports from another study (secondary source) | The guide has no rule for it, and its basic principle is that every item presented in the paper appears in the reference list. So **credit the source you read** and say that it reports the data: `על פי נתוני משרד הבריאות האמריקאי שהביא קורטני (Courtenay, 2000), ...` · the author's own unpublished work: `לדבריו, בסקירה מקיפה שערך נמצא כי...`. Don't write `as cited in` / `כפי שצוטט אצל` (the original would be named but unlisted); `lint_apa.py` flags it (`TAU_SECONDARY_CITATION`). Official APA 7 (`apa7-student`) does use `as cited in`. |
| Laws | `(חוק הבטחת הכנסה, 1980)` |
| Court ruling | `(ירוס-חקק נ' היועמ"ש, 2005)` |
| Attorney General notice | `(היועמ"ש, 2015)` |
| תע"ס item | `(הוראת והודעת התע"ס לטיפול באוכלוסיית דרי הרחוב, 2010)` |

### Direct quotations
- **Under 40 words:** in quotation marks, with author, year **and page**:
  `לוין (1995) מציין כי "עבריינות הנוער מהווה נטל חברתי" (עמ' 56).`
  `המחבר ציין כי "עבריינות הנוער מהווה נטל חברתי" (לוין, 1995, עמ' 56).`
  `Levin (1995) says that "juvenile delinquency is a social burden" (p. 56).`
- **40 words or more:** a block quotation. The whole passage is indented (1.27 cm), with no
  quotation marks, and the citation goes after the final punctuation: `... מאשר כיום. (לוין, 1997, עמ' 56)`.
  In Markdown, write it as `> ...`.
- Quotations over 400 words need the publisher's permission.

---

## 3. Reference list (רשימת מקורות)

### General
- Heading: **רשימת מקורות**, on a new page, centered and bold.
- Alphabetical by the first author's surname. **Hebrew sources (א–ת) first, then English (A–Z).**
- Only sources cited in the text; every cited source must be listed.
- Hanging indent: the first line is flush, the following lines are indented (1.27 cm). Double-spaced.
- `build_docx.py` sorts and indents automatically: write one entry per line.

### Authors
- Surname, comma, initials. Commas between authors.
- **Hebrew:** `ו` before the last author with **no comma** before it: `איזיקוביץ, צ. ושגיא, א.`;
  three or more: `כהן, א., לוי, ב. ומזרחי, ג.`
- **English:** `, &` before the last author (the comma stays): `Spetch, M. L., & Wilkie, D. M.`
- Up to 20 authors: list all. 21 or more: the first 19, `...`, then the last author.
- Organization as author: its full name. No author: the title moves to the author position.
- Edited book: `(עורך)` / `(עורכת)` / `(עורכים)` · `(Ed.)` / `(Eds.)` after the last editor:
  `נדלר, א. (עורך). (1991).` · `Letheridge, S., & Cannon, C. R. (Eds.). (1980).`

### Ordering
1. A single-author entry comes before multi-author entries with the same first author.
   `Kandel, D. B. (1980).` before `Kandel, D. B., Kessler, I. E., & Margulis, J. F. (1978).`
2. Same first author, different co-authors: by the second author's surname.
3. Same authors in the same order: by year, ascending.
4. Same authors and year: alphabetical by title, with letter suffixes: `בן-אמנון, ש. (1974 א')`, `Kaufman, J. R. (1980a)`.
5. Different people with the same surname: by first initial: `Eliot, A. L. (1983).` before `Eliot, G. E. (1980).`

### Date
- In press: `(בדפוס)` / `(in press)`.
- Newspapers and magazines: add the month and/or day in the same parentheses, as in the guide's example:
  `בוחבוט, א. (ינואר 18, 2001). תעשיית ההימורים של בני נוער מדרום הארץ. *מעריב*, עמ' 4.` · English: `(January 18, 2001)`.

### Periodicals
- Journal name in full, *italic*; English journal names in Title Case.
- Volume *italic*, without "כרך"/"Vol."; pages without "עמ'"/"pp.".
- **Issue number:** only when each issue of the volume starts its page numbering at 1 (guide p. 14):
  `*Journal, 21*, 93-111` · `*חברה ורווחה, ל*(2), 239-256`.
  - Continuously paginated journals (most English journals: `50(10), 1385–1401`, `64(1), 80–93`): **no issue**.
  - Journals with article numbers (`Article 136`, e-locators): **no issue**; each article, not each issue, starts at 1.
  - Keep the issue only for journals whose issues each start at page 1 (common in Hebrew journals, as in the guide's
    *חברה ורווחה* example). The guide's own `Addictive Behaviors, 35(9)` example breaks its rule (row 2 below).
  - `lint_apa.py` flags every issue number in an English journal entry (`TAU_ISSUE_NUMBER`).
- DOI at the end as `https://doi.org/...`, with no "DOI:" label and no period after it. With no DOI,
  the entry ends with the page numbers.
- Page ranges with a hyphen, as in the guide (`239-256`); an en dash is accepted too.
- Numbers in Arabic numerals (1, 2, 3), not Roman numerals.
- An abstract used as the source: add `[Abstract]` / `[תקציר]` after the title (only if the full text is unavailable).

For templates by source type, use `references/reference-templates.md`, **except** for the source types
in §3a below, where the TAU form replaces the APA 7 one.

### 3a. TAU reference forms (where the guide differs from APA 7)

| Source | TAU form (use this) |
|---|---|
| Online source, stable content | `Levy, A., & Cohen, H. (2000). The juvenile delinquent. *Journal of Youth, 30*, 23-45. Retrieved from http://www.joh.org/juv.html` · Hebrew: `... נדלה מתוך URL` |
| Online source, changing content (or no date) | `GVU's 8th WWW user survey. (n.d.). Retrieved August 8, 2000, from http://...` |
| Online article with no author | `אנונימי. (2015). הוא שוב ניצח. *אתר הארץ*. נדלה מתוך http://...` · `Anonymous. (Year). ...`. In text: `(אנונימי, 2015)` |
| Other work with no author | The title in the author position (as in APA 7). |
| Book or report where author = publisher | Publisher replaced by `Author` / `המחבר` (`המחברים`); no city: `משרד הרווחה והשירותים החברתיים, הוועדה לרפורמה במחלקות לשירותים חברתיים. (2010). *דו"ח הוועדה*. המחבר.` |
| Organization report online | `U.S. Department of Health and Human Services, National Institutes of Health, National Heart, Lung and Blood Institute. (2003). *Managing asthma: A guide for schools* (NIH Publication No. 02-2650). Retrieved from http://www.nhlbi.nih.gov/health/prof/lung/asthma/asth_sch.pdf` |
| Thesis / dissertation | `גרינוולד, ש. (1980). *בעייתיות המשפחה כאחד הגורמים המשפיעים על קליטת ילדיהם בפנימייה חקלאית* (עבודת תזה שלא פורסמה). אוניברסיטת בר-אילן, רמת-גן, ישראל.` · `(עבודת דוקטורט שלא פורסמה)` · `Devins, G. M. (1981). *Helplessness, depression, and mood in endstage renal disease* (Unpublished doctoral dissertation). McGill University, Montreal, Canada.` |
| Conference presentation | `מציג, א. (שנה, חודש). שם הפרזנטציה. הרצאה מ<שם הכנס>, עיר, מדינה.` · `Presenter, A. A. (Year, Month). Title of paper. Paper presented at the meeting of Organization Name, Location.` |
| DSM | `American Psychiatric Association. (2013). *Diagnostic and statistical manual of mental disorders* (5th ed.). Author.` (DSM-5-TR: `(2022)` and `(5th ed., text rev.)`) |
| Encyclopedia entry, author known | `Graham, G. (2005). Behaviorism. In E. N. Zalta (Ed.), *The Stanford encyclopedia of philosophy* (Fall 2007 ed.). Retrieved from http://plato.stanford.edu/entries/behaviorism/` |
| Encyclopedia / dictionary entry, no author | `Heuristic. (n.d.). In *Merriam-Webster's online dictionary* (11th ed.). Retrieved from http://www.m-w.com/dictionary/heuristic` |
| Newspaper article | `בוחבוט, א. (ינואר 18, 2001). כותרת. *מעריב*, עמ' 4.` |
| Attorney General notice | `היועץ המשפטי לממשלה. (2015). כותרת ההודעה (הודעה לעיתונות).` |

A retrieval date ("Retrieved Month Day, Year, from") only for online sources whose content changes;
stable sources (articles, books, official documents) get "Retrieved from" with no date (guide p. 17).
Everything not in this table (journal articles, books, edited books, chapters, translated works, legal
sources) uses the templates in `references/reference-templates.md`, with hyphenated page ranges.

### Israeli legal and administrative sources (from the guide)
| Type | Reference list |
|---|---|
| Law | `חוק הבטחת הכנסה, ספר החוקים § 991 (התשמ"א-1980).` · English: `Name of Act, Volume Source § xxx (Year).` |
| Court ruling | `ירוס-חקק, ט. נגד היועץ המשפטי לממשלה. (2005). ע"א 10280/01.` |
| Attorney General notice | `היועץ המשפטי לממשלה. (2015). היועץ המשפטי לממשלה אינו מתנגד למתן צו הורות פסיקתי על מנת להכיר בבת זוגה של האם (הודעה לעיתונות).` |
| תע"ס item (online only) | `הטיפול באוכלוסיית דרי הרחוב, הוראות והודעות התע"ס § 3.33 (2010).` |

---

## 4. Abbreviations (נספח: קיצורים מקובלים)

| English | Meaning | Hebrew equivalent used by the skill |
|---|---|---|
| ed. / 2nd ed. / Rev. ed. | edition | מהדורה / מהדורה 2 / מהדורה מתוקנת |
| Ed. (Eds.) | editor(s) | עורך/עורכת (עורכים) |
| Trans. | translator(s) | מתרגם/ת (תרגום) |
| n.d. | no date | ללא תאריך |
| p. (pp.) | page(s) | עמ' |
| Vol. / Vols. | volume(s) | כרך / כרכים |
| No. | number | מס' |
| Pt. | part | חלק |
| Tech. Rep. | technical report | דוח טכני |
| Suppl. | supplement | מוסף |

---

## Where the guide contradicts itself

The profile follows the guide as written. Where two parts of the guide disagree, the skill uses
the right-hand column. To pick the other reading, tell the skill (or edit this table and the
matching `lint_apa.py` rule).

| # | Conflict in the guide | What the skill does | Why |
|---|---|---|---|
| 1 | Org report example `ירושלים, ישראל: המחבר` and DSM `Washington, DC: Author`, but p. 16 says never give the publisher's city | `המחבר` / `Author` with no city | The stated rule (p. 16) |
| 2 | "Don't write the issue number" (p. 14), but almost every example includes it | Issue only when each issue restarts the page numbering; continuously paginated and article-numbered journals get none | The stated rule; the template says "(לעיתים גיליון)". Keeping the user's issue numbers cost points with a grader applying the stated rule |
| 3 | "Article with no author: write Anonymous" (p. 14) vs "no known author: the title goes first" (p. 12) | Articles (including online articles): `Anonymous` / `אנונימי`. Other works: the title | Both rules kept, each for the case it names |
| 4 | No-date online source: "give the year it was retrieved" in text (p. 17), but the reference examples use `(n.d.)` | `ללא תאריך` / `n.d.` in both places, so the citation matches the entry | Two examples and the abbreviations appendix use n.d. |
| 5 | Same-year letters "in the order the works appear in the paper" (p. 11) vs "alphabetical by title" (p. 13) | By title, the same letters in text and list | The reference-list rule; the letters must match |
| 6 | `(ברנע, רהב וטייכמן, 1977 א')` and `ז. לומרנץ ואחרים (1984)` | `(ברנע ושות', 1977 א')` · `ז. לומרנץ ושות' (1984)` | The guide's rule for 3+ authors (p. 9) |
| 7 | `ספינר (Spanier) טען כי` (no year) | `ספינר (Spanier, 1976) טען כי` | Every other narrative example has the year |
| 8 | 21-author example: Title Case article title, `Tanzania :`, `25(119), 1-19` | Sentence case, no space before the colon; article numbers as `*Trials, 25*, Article 119` | The guide's other examples use sentence case |
| 9 | Typos: `Kandel et al,. 1978`, `Mirriam-Webster`, `ירוס-חקק, ט נגד`, `Journal of youth` | `Kandel et al., 1978` · `Merriam-Webster` · `ירוס-חקק, ט. נגד` · `Journal of Youth` | Typos |
