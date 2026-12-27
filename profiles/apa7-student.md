# Profile: `apa7-student`

**Official APA 7** for a student paper (*Publication Manual*, 7th ed., 2020, and apastyle.apa.org),
in Hebrew or English. Use it when the lecturer asks for "plain APA 7" or the institution has no
guide of its own. All rules are in `references/apa7-core.md` and `references/reference-templates.md`.

The default profile, `tau-social-work`, follows the TAU School of Social Work guide as written.
The table below is the complete list of differences between the two profiles. Anything not
listed is the same in both.

## Paper format

| Topic | `tau-social-work` (TAU guide) | `apa7-student` (APA 7) |
|---|---|---|
| Title page | Institution at the top; course and year; title in the middle; מוגש לידי / מוגש על ידי; month and year at the bottom | Title (bold) 3–4 lines from the top; author; department, university; course number and name; instructor; full due date. All centered |
| Table of contents | Required | None |
| First body page | "מבוא" / "Introduction" heading; no repeated title | Paper title repeated (bold, centered); **no** "Introduction" heading unless the instructor asks |
| Closing section | "סיכום" required | Optional ("Discussion" / "דיון") |
| Running head | Not required; if requested: short title + page number | Not for student papers; if requested: short title in ALL CAPS, flush left (English) |

## In-text citations

| Topic | `tau-social-work` | `apa7-student` |
|---|---|---|
| Hebrew 3+ authors | `ושות'` | `ואחרים` (common Israeli practice for generic APA) |
| Same-year suffix (Hebrew) | `1977 א'` | `1977א` |
| Group author abbreviation | Full name first, then the accepted abbreviation: `(National Gambling Board of South Africa, 2005)` → `(NGBSA, 2005)` | Abbreviation defined in brackets at first use: `(National Gambling Board of South Africa [NGBSA], 2005)` → `(NGBSA, 2005)` |
| Online source with no author | The organization's site: `(אתר הכנסת, 2018)` | The organization as author (`הכנסת`); the title only when there is no author at all |
| DSM after first mention | By edition: `DSM-5 (2013)` | Still author–date: `(American Psychiatric Association [APA], 2013)` → `(APA, 2013)`; the manual's name may appear in the sentence |
| Personal communication date | `14 מאי, 2010` | `14 במאי 2010` |

## Reference list

| Source / element | `tau-social-work` | `apa7-student` |
|---|---|---|
| Online sources | `Retrieved from URL` / `נדלה מתוך URL` | URL alone. `Retrieved Month Day, Year, from URL` only for changing content |
| Author = publisher | `Author` / `המחבר` in place of the publisher | Publisher omitted |
| Issue number | Only when each issue restarts the page numbering | Always, when it exists |
| Secondary source (data a source reports from another study) | Credit the source read: `נתונים ... שהביא קורטני (Courtenay, 2000)`; no `as cited in` (every source named must be listed) | `(Rabbitt, 1982, as cited in Lyon et al., 2014)`; only Lyon et al. in the reference list (APA 7 §8.6) |
| Page ranges | Hyphen `239-256` (en dash accepted) | En dash `239–256` |
| Online article with no author | `Anonymous` / `אנונימי` | Title in the author position; `Anonymous` only if signed that way |
| Thesis | `*Title* (Unpublished master's thesis). Institution, City, Country.` | `*Title* [Unpublished master's thesis]. Institution.` |
| Conference | `Title. Paper presented at the meeting of Org, Location.` | `*Title* [Paper presentation]. Conference Name, City, Country.` |
| DSM | `... (5th ed.). Author.` | `... (5th ed., text rev.). https://doi.org/10.1176/appi.books.9780890425787` |
| Encyclopedia / dictionary | `Retrieved from URL`; no publisher | Publisher (e.g. `Stanford University`) + URL; dictionary: `Merriam-Webster. (n.d.). Heuristic. In *Merriam-Webster.com dictionary*. Retrieved Month Day, Year, from URL` |
| Newspaper date | `(ינואר 18, 2001)`, `*מעריב*, עמ' 4` | `(2001, 18 בינואר)`, `*מעריב*, 4` |
| Press release label | `(הודעה לעיתונות)` | `[הודעה לעיתונות]` |
| Hebrew sources in an **English** paper | Hebrew script, Hebrew sources first | Transliterate, with an English translation of the title in `[square brackets]` (§9.38); keeping the Hebrew script is an allowed exception, the translation is not optional |
| Hebrew paper | Hebrew sources first, then English | Same (APA 7 has no rule for Hebrew-language papers) |

Both profiles share everything else: fonts, double spacing, 2.54 cm margins, 1.27 cm first-line
indent, no extra paragraph spacing, page numbers from page 1, the five heading levels, et al. /
`ושות'`/`ואחרים` from the first citation, 20/21-author rule, `https://doi.org/` DOIs, no publisher
city, 40-word block quotations, hanging-indent references.

## Switching

TAU is the default (`config.json`: `"default_profile": "tau-social-work"`). To use APA 7 for a
single paper: `profile: apa7-student` in its front matter, or `--profile apa7-student`. To make it
the default: set `"default_profile": "apa7-student"` in `config.json`, or set the environment
variable `HEB_APA7_PROFILE=apa7-student`.
