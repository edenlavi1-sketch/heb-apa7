# Reference templates: Hebrew and English (APA 7)

These are the official APA 7 forms (`apa7-student`). The default `tau-social-work` profile uses
them too, **except** for the source types listed in §3a of `profiles/tau-social-work.md`
(online sources, author = publisher, theses, conferences, DSM, encyclopedias, newspapers),
where the TAU guide's form replaces the one here, and page ranges take a hyphen.

Each row gives the reference-list template, an example, and the in-text form.
Markdown markup is what `build_docx.py` expects: `*italic*`. Write **one entry per line**
under the references heading; the builder sorts entries (Hebrew first) and applies the
hanging indent.

Conventions:
- Hebrew entries use `ו` before the last author with no comma; English entries use `, &`.
- Hebrew journal volumes keep the journal's own numbering (often Hebrew letters: *ל*(2)).
- Italicize the comma between the journal title and the volume together with them: `*חברה ורווחה, ל*(2)`.
- No period after a DOI or URL. Ranges take an en dash (–).
- Never invent a DOI, page range, volume or publisher. If a field is unknown, write
  `[חסר: שדה]` / `[missing: field]` and tell the user.

---

## Journal articles

| | Template | Example |
|---|---|---|
| EN | `Author, A. A., Author, B. B., & Author, C. C. (Year). Title of article. *Journal Name, Volume*(Issue), pages. https://doi.org/xx` | `Danielsson, A. K., Wennberg, P., Tengström, A., & Romelsjö, A. (2010). Adolescent alcohol use trajectories: Predictors and subsequent problems. *Addictive Behaviors, 35*(9), 848–852. https://doi.org/10.1016/j.addbeh.2010.05.001` |
| HE | `שם משפחה, א., שם משפחה, ב. ושם משפחה, ג. (שנה). כותרת המאמר. *שם כתב העת, כרך*(גיליון), עמודים. https://doi.org/xx` | `זיסמן-אילני, י. ורועה, ד. (2010). אימהוּת, זוגיות, אינטימיות ומיניות בקרב נשים המתמודדות עם מחלת נפש קשה: השתמעויות לפרקטיקה ולמחקר. *חברה ורווחה, ל*(2), 239–256.` |
| In-text | | `(Danielsson et al., 2010)` · `(זיסמן-אילני ורועה, 2010)` |

Variants:
- Article number instead of pages: `*Journal, 12*(3), Article e0245. https://doi.org/...`
- Advance online publication: `*Journal Name*. Advance online publication. https://doi.org/...` · `*שם כתב העת*. פרסום מקוון מוקדם. https://doi.org/...`
- In press: `Author, A. A. (in press). Title. *Journal Name*.` · `מחבר, א. (בדפוס). כותרת. *כתב עת*.`
- Abstract only: `... Title of article [Abstract]. *Journal...*` · `... כותרת [תקציר]. *...*`
- Translated title of a non-English article cited in an English paper: `Title in original [English translation]. *Journal*...`

## Books

| | Template | Example |
|---|---|---|
| EN authored | `Author, A. A. (Year). *Title of book: Subtitle* (2nd ed.). Publisher. https://doi.org/xx` | `Hacker Hughes, J. (2017). *Military veteran psychological health and social care: Contemporary approaches*. Routledge.` |
| HE authored | `שם משפחה, א. (שנה). *כותרת הספר* (מהדורה 2). הוצאה.` | `יפה, א. ד. (1982). *ילדים במוסדות*. צ'ריקובר.` |
| EN edited | `Editor, A. A., & Editor, B. B. (Eds.). (Year). *Title*. Publisher.` | `Letheridge, S., & Cannon, C. R. (Eds.). (1980). *Title of book*. Publisher.` |
| HE edited | `שם משפחה, א. (עורך). (שנה). *כותרת*. הוצאה.` | `נדלר, א. (עורך). (1991). *מבוא לפסיכולוגיה*. הוצאת האוניברסיטה הפתוחה.` |
| HE 2 authors | | `רוזמן, מ. ואביעד, י. (1988). *סמים בראש*. רמות.` |
| Translated (EN) | `Author, A. A. (Year). *Title* (T. Translator, Trans.). Publisher. (Original work published Year)` | In text: `(Piaget, 1966/2000)` |
| Translated (HE) | `שם משפחה, א. (שנה). *כותרת* (ת. מתרגם, מתרגם/ת). הוצאה. (פורסם במקור ב-שנה)` | In text: `(פרויד, 1900/2005)` |
| Republished | `... Publisher. (Original work published 1905)` | `(Freud, 1905/1989)` |
| Same author and publisher | Omit the publisher: `American Psychological Association. (2020). *Publication manual of the American Psychological Association* (7th ed.). https://doi.org/10.1037/0000165-000` | |

No city or country for the publisher (APA 7).

## Chapter in an edited book

| | Template | Example |
|---|---|---|
| EN | `Author, A. A. (Year). Title of chapter. In E. E. Editor & F. F. Editor (Eds.), *Title of book* (pp. xx–xx). Publisher. https://doi.org/xx` | `Gurman, A. S., & Kniskern, D. P. (1981). Family therapy outcome research: Knowns and unknowns. In A. S. Gurman & D. P. Kniskern (Eds.), *Handbook of family therapy* (pp. 742–775). Brunner/Mazel.` |
| HE | `שם משפחה, א. (שנה). כותרת הפרק. בתוך ע. עורך וע. עורכת (עורכים), *כותרת הספר* (עמ' xx–xx). הוצאה.` | `לזרספלד, פ. (1987). לבירור מהותה של הגישה הסוציולוגית. בתוך ד. רוט-הלר ונ. נוה (עורכים), *היחיד והסדר החברתי: מקראה בסוציולוגיה* (עמ' 14–21). עם עובד.` |

Editors: initials **before** surname. One editor `(Ed.)` / `(עורך)`; two editors `A & B (Eds.)` / `א ו-ב (עורכים)`;
three or more: `A, B, & C (Eds.)` / `א, ב ו-ג (עורכים)`.
Edition or volume goes in the same parenthesis as the pages: `(2nd ed., Vol. 1, pp. 10–30)` · `(מהדורה 2, כרך 1, עמ' 10–30)`.

## Theses and dissertations

| | Template |
|---|---|
| EN unpublished | `Author, A. A. (Year). *Title* [Unpublished master's thesis / Unpublished doctoral dissertation]. Institution.` |
| EN database | `Author, A. A. (Year). *Title* (Publication No. 123) [Doctoral dissertation, Institution]. ProQuest Dissertations and Theses Global.` |
| HE unpublished | `שם משפחה, א. (שנה). *כותרת* [עבודת תזה שלא פורסמה / עבודת דוקטורט שלא פורסמה]. שם המוסד.` |
| HE repository | `שם משפחה, א. (שנה). *כותרת* [עבודת דוקטורט, שם המוסד]. שם המאגר. URL` |

Examples: `גרינוולד, ש. (1980). *בעייתיות המשפחה כאחד הגורמים המשפיעים על קליטת ילדיהם בפנימייה חקלאית* [עבודת תזה שלא פורסמה]. אוניברסיטת בר-אילן.`
`Devins, G. M. (1981). *Helplessness, depression, and mood in endstage renal disease* [Unpublished doctoral dissertation]. McGill University.`

## Reports and organizational / government authors

| | Template |
|---|---|
| EN | `Organization. (Year). *Title of report* (Report No. 123). Publisher if different. https://...` |
| HE | `שם הארגון. (שנה). *כותרת הדוח*. מו"ל אם שונה מהמחבר. URL` |

Examples:
`משרד הרווחה והשירותים החברתיים, הוועדה לרפורמה במחלקות לשירותים חברתיים. (2010). *דוח הוועדה*.`
`U.S. Department of Health and Human Services, National Institutes of Health, National Heart, Lung, and Blood Institute. (2003). *Managing asthma: A guide for schools* (NIH Publication No. 02-2650). http://www.nhlbi.nih.gov/health/prof/lung/asthma/asth_sch.pdf`
In text: full name each time, or full name with an abbreviation at first use: `(National Gambling Board of South Africa [NGBSA], 2005)` then `(NGBSA, 2005)`.

## Web pages and online sources

| | Template |
|---|---|
| EN page with author | `Author, A. A. (Year, Month Day). *Title of page*. Site Name. https://...` |
| EN org = site | `Organization. (Year). *Title of page*. https://...` |
| EN no date | `Author/Org. (n.d.). *Title*. Site. https://...` |
| EN changing content | `... Retrieved Month Day, Year, from https://...` |
| HE page | `שם משפחה, א. (שנה, יום בחודש). *כותרת הדף*. שם האתר. URL` |
| HE no date | `שם הארגון. (ללא תאריך). *כותרת*. URL` |
| Newspaper article online | `Author, A. A. (Year, Month Day). Title. *Newspaper*. URL` · `בוחבוט, א. (2001, 18 בינואר). תעשיית ההימורים של בני נוער מדרום הארץ. *מעריב*, 4.` |
| No author | Title moves to the author position: `GVU's 8th WWW user survey. (n.d.). ...` In text: `("GVU's 8th WWW User Survey," n.d.)` / `(*כותרת*, שנה)` |

The online newspaper title is italic; the article title is roman. An op-ed (`הוא שוב ניצח`) with no
named author: `הוא שוב ניצח. (2015). *הארץ*. URL`. Use `אנונימי` only when the piece is signed that way.

## Reference works

| | Template |
|---|---|
| DSM | `American Psychiatric Association. (2022). *Diagnostic and statistical manual of mental disorders* (5th ed., text rev.). https://doi.org/10.1176/appi.books.9780890425787` · in text: `(American Psychiatric Association [APA], 2022)` then `(APA, 2022)`; the manual itself may be named *DSM-5-TR*. DSM-5 (2013): `https://doi.org/10.1176/appi.books.9780890425596` |
| Encyclopedia entry with author | `Author, A. A. (Year). Title of entry. In E. E. Editor (Ed.), *Title of encyclopedia* (Edition). Publisher. URL` (TAU example: Graham, *Behaviorism*, *The Stanford encyclopedia of philosophy*; take the year and edition from the archived version you read) |
| Dictionary, no author | `Merriam-Webster. (n.d.). Heuristic. In *Merriam-Webster.com dictionary*. Retrieved November 29, 2026, from https://www.merriam-webster.com/dictionary/heuristic` |
| HE encyclopedia | `שם משפחה, א. (שנה). שם הערך. בתוך ע. עורך (עורך), *שם האנציקלופדיה*. הוצאה. URL` |

## Conference presentations

| | Template |
|---|---|
| EN | `Presenter, A. A. (Year, Month Day–Day). *Title* [Paper presentation / Poster presentation]. Conference Name, City, Country. URL` |
| HE | `שם משפחה, א. (שנה, ימים בחודש). *כותרת* [הרצאה / פוסטר]. שם הכנס, עיר, מדינה.` |

## Israeli legal and administrative sources (TAU guide)

| Type | Reference list | In text |
|---|---|---|
| Law | `חוק הבטחת הכנסה, ספר החוקים § 991 (התשמ"א-1980).` | `(חוק הבטחת הכנסה, 1980)` |
| English law template | `Name of Act, Volume Source § xxx (Year).` | `(Name of Act, Year)` |
| Court ruling | `ירוס-חקק, ט. נגד היועץ המשפטי לממשלה. (2005). ע"א 10280/01.` | `(ירוס-חקק נ' היועמ"ש, 2005)` |
| AG notice | `היועץ המשפטי לממשלה. (2015). כותרת ההודעה [הודעה לעיתונות].` | `(היועמ"ש, 2015)` |
| תע"ס item | `כותרת, הוראות והודעות התע"ס § 3.33 (2010).` | `(הוראת והודעת התע"ס ל..., 2010)` |

## Not in the reference list

- Personal communications (interviews, emails, conversations): in-text only:
  `(ע. טברסקי, קומוניקציה אישית, 14 במאי 2010)` · `(T. J. Adeyemi, personal communication, September 3, 2014)`.
- Secondary sources (`apa7-student`): list only the source you read: `(Rabbitt, 1982, as cited in Lyon et al., 2014)` ·
  `(רביט, 1982, כפי שצוטט אצל ליון ושות', 2014)`. Under `tau-social-work`, credit the source you read instead
  (`נתונים ... שהביא קורטני (Courtenay, 2000)`); see the profile's special cases.

## Audiovisual, data and software (English templates; mirror them in Hebrew)

- Film: `Director, A. A. (Director). (Year). *Title* [Film]. Production Company.`
- YouTube: `Creator, A. A. [Channel]. (Year, Month Day). *Title* [Video]. YouTube. URL`
- Podcast episode: `Host, A. A. (Host). (Year, Month Day). Title (No. #) [Audio podcast episode]. In *Podcast*. Company. URL`
- Data set: `Author, A. A. (Year). *Title* (Version) [Data set]. Publisher. https://doi.org/...`
- Software: `Developer. (Year). *Title* (Version x.x) [Computer software]. URL`
- Generative AI (APA guidance, 2023): `OpenAI. (2023). *ChatGPT* (Mar 14 version) [Large language model]. https://chat.openai.com/chat`.
  Check whether the course allows AI use before citing it.
