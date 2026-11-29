# Academic Hebrew: style notes for APA papers

APA governs citations and layout; it does not cover Hebrew usage. These notes fill that gap
for papers written in Hebrew. For a deep proofread against the Academy of the Hebrew Language
rules, pair this skill with
[mckova/hebrew-proofreading-academic-writing](https://github.com/mckova/hebrew-proofreading-academic-writing) (MIT),
but **ignore its citation and layout rules** (footnotes, 1.5 spacing, justified text, `ואחרים`,
`City: Publisher`). They conflict with APA and with the TAU profile.

## Register
- Formal and impersonal, with **one** consistent voice: either impersonal ("נמצא כי", "ניתן לראות")
  or first-person singular for your own analysis ("בעבודה זו אבחן"). Don't use "אנו" in a single-author paper.
- Attribute every claim to its source: "לוין (1995) טוען", not "הספר אומר" or "המחקר מראה".
- Separate the literature (cited) from your interpretation ("לדעתי", "להבנתי").
- Each paragraph: claim → evidence with a citation → interpretation → link to the next paragraph.

## Common errors (Academy rulings)
| Avoid | Use |
|---|---|
| בכדי | כדי |
| מאחר ו- / היות ו- / מכיוון ו- | מאחר ש- / היות ש- / מכיוון ש- |
| במידה ו- | אם |
| למרות ש- | אף על פי ש- / על אף ש- |
| בגלל ש- | משום ש- / מפני ש- |
| אחד עם השני | זה עם זה |
| יש לי את ה- | יש לי ה- |
| ע"י / ע"פ in running text | על ידי / על פי |
| כמו כן, (at the start of every paragraph) | vary the connective: נוסף על כך, יתרה מזו, לעומת זאת |
| ביחס ל- (for "about") | בנוגע ל- / על |

## Punctuation and typography
- No space **before** `, . ; : ? !`, and one space after.
- Hebrew quotation marks in running text: straight `"..."` (as in the TAU guide) or `„...”`. Pick one and keep it.
  Use gershayim/geresh in abbreviations: ד"ר, עמ', תשפ"ו (the TAU guide types them as `"` and `'`; both are accepted).
- Maqaf/hyphen between a prefix letter and a Latin word or number: `ב-SPSS`, `ה-APA`, `מ-40 מילים`.
- Ranges: en dash (–): `עמ' 14–21`, `2010–2015`.
- Dates in text: `14 במאי 2010`; in references: `(2010, 14 במאי)`.

## Writing English inside Hebrew (bidi)
- Per the TAU guide, a foreign author in a Hebrew sentence is transliterated, followed by the original:
  `ספינר (Spanier, 1976)`.
- Keep each English unit whole: a full citation `(Ray & Ksir, 1987)`, a statistic `*t*(238) = 2.41, *p* = .017`,
  a URL. `build_docx.py` puts each such span in its own left-to-right run so Word displays it correctly.
- Don't type Unicode direction marks by hand; the builder doesn't need them.
- When several sources share one parenthesis, list the Hebrew sources first and the English last, so the closing
  parenthesis comes after left-to-right text and doesn't jump.

## Gender-inclusive phrasing
Use what the lecturer accepts, consistently: plural nouns that avoid gender ("הצוות", "המשתתפים והמשתתפות"),
slash forms ("סטודנט/ית") sparingly, or a stated convention. APA's bias-free principles apply in Hebrew as well.

## Terminology
- Name a measure in Hebrew, followed by the original name and abbreviation at first use:
  `שאלון ההסתגלות הזוגית (Dyadic Adjustment Scale [DAS]; Spanier, 1976)`.
- Keep statistical symbols in Latin letters and italics: *M*, *SD*, *p*. Don't translate them (no "ס"ת").
