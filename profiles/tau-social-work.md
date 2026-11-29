# Profile: `tau-social-work` (default)

Source: *כללי ציטוט ועריכת רשימת מקורות בעבודות מדעיות על-פי ה-APA, מהדורה שביעית*,
Tel Aviv University, Bob Shapell School of Social Work (updated 30.10.2025).

This profile wins over the generic APA 7 rules in `references/apa7-core.md` wherever
they differ. Where the guide's own *examples* still show APA 6 forms that contradict
the guide's stated rules or APA 7, the skill uses the APA 7 form. Every such case is
listed in [Corrections to the guide](#corrections-to-the-guide-apa-6-leftovers) so
the user can override it.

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
| Running head | Not required for student papers unless the lecturer asks. If used: short title (≤50 characters incl. spaces) + page number. |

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
| Same author, same year: letter suffixes (same letters in the reference list) | `(ברנע ושות', 1977 א', 1977 ב')` · `(Bruce, 1980a, 1980b)` |
| Organization as author: full name every time, or full name then an abbreviation | `(National Gambling Board of South Africa [NGBSA], 2005)` then `(NGBSA, 2005)` |
| Electronic source with no author: the organization/site as author | `(אתר הכנסת, 2018)` |
| Electronic source with no date | `(אתר הכנסת, ללא תאריך)` · `(Knesset, n.d.)`. The guide says to give the retrieval year; see the corrections table. |
| Personal communication (in text only, never in the reference list) | `(ע. טברסקי, קומוניקציה אישית, 14 במאי 2010)` · `(O. Reiss, personal communication, April 18, 2010)` |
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
- Newspapers and magazines: add the month and day: `(2001, 18 בינואר)` / `(2001, January 18)`.

### Periodicals
- Journal name in full, *italic*; English journal names in Title Case.
- Volume *italic*, without "כרך"/"Vol."; issue in parentheses, roman; pages without "עמ'"/"pp."
- DOI at the end as `https://doi.org/...`, with no "DOI:" label and no period after it. With no DOI,
  the entry ends with the page numbers.
- Numbers in Arabic numerals (1, 2, 3), not Roman numerals.
- An abstract used as the source: add `[Abstract]` / `[תקציר]` after the title (only if the full text is unavailable).

For full templates by source type in both languages, see `references/reference-templates.md`.

### Israeli legal and administrative sources (from the guide)
| Type | Reference list |
|---|---|
| Law | `חוק הבטחת הכנסה, ספר החוקים § 991 (התשמ"א-1980).` · English: `Name of Act, Volume Source § xxx (Year).` |
| Court ruling | `ירוס-חקק, ט. נגד היועץ המשפטי לממשלה. (2005). ע"א 10280/01.` |
| Attorney General notice | `היועץ המשפטי לממשלה. (2015). היועץ המשפטי לממשלה אינו מתנגד למתן צו הורות פסיקתי על מנת להכיר בבת זוגה של האם [הודעה לעיתונות].` |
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

## Corrections to the guide (APA 6 leftovers)

The guide is titled "APA 7" and states APA 7 rules, but some examples are older.
The skill uses the right-hand column. To keep a guide example verbatim instead, tell
the skill (or edit this table and the matching `lint_apa.py` rule).

| # | Guide example / rule | What the skill does (APA 7) | Why |
|---|---|---|---|
| 1 | `Retrieved from http://...` (electronic sources, org reports, encyclopedia) | URL only. `Retrieved Month Day, Year, from URL` only for pages that change over time. | APA 7 §9.16; the guide's own note (p. 17) agrees |
| 2 | `ירושלים, ישראל: המחבר` · `Washington, DC: Author` | No publisher location. When the author is the publisher, omit the publisher. | APA 7 §9.29; the guide itself says not to give the location (p. 16) |
| 3 | `(Unpublished master's thesis). Clarkson College, Potsdam, NY.` · `(עבודת תזה שלא פורסמה). אוניברסיטת בר-אילן, רמת-גן, ישראל.` | `*Title* [Unpublished master's thesis]. Clarkson College.` · `*כותרת* [עבודת תזה שלא פורסמה]. אוניברסיטת בר-אילן.` | APA 7 §10.6 |
| 4 | `Paper presented at the meeting of Org, Location.` | `*Title* [Paper presentation]. Conference Name, City, Country.` | APA 7 §10.5 |
| 5 | "Do not write the issue number" (p. 14), but the examples include it | Always include the issue number when it exists. | APA 7 §9.25 |
| 6 | "Article with no author: write Anonymous" (p. 14) | Title moves to the author position; `Anonymous` only when the work is signed that way. | APA 7 §9.12; the guide's own rule on p. 12 |
| 7 | `(ינואר 18, 2001)` | `(2001, 18 בינואר)`: year first | APA 7 §9.14 |
| 8 | `(ברנע, רהב וטייכמן, 1977 א')` | `(ברנע ושות', 1977 א')` | The guide's own rule for 3+ authors |
| 9 | No-date web source: "give the year it was retrieved" | `(ללא תאריך)` / `(n.d.)` | APA 7 §9.17 |
| 10 | DSM: `Washington, DC: Author` | `American Psychiatric Association. (2022). *Diagnostic and statistical manual of mental disorders* (5th ed., text rev.). https://doi.org/10.1176/appi.books.9780890425787` | APA 7 §10.2 |
| 11 | Page ranges with a hyphen `239-256` | En dash: `239–256` (a hyphen is accepted by most lecturers) | APA 7 punctuation rules |
| 12 | `Kandel et al,. 1978` | `Kandel et al., 1978` | Typo |
| 13 | Translated-name example `ספינר (Spanier) טען` | `ספינר (Spanier, 1976) טען` | A citation needs the year |
