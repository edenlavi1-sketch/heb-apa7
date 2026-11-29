# Profile: `apa7-student`

A standard APA 7 **student paper** (Publication Manual, 7th ed., 2020), in Hebrew or English.
Use it when the lecturer asks for "plain APA 7" or the institution has no guide of its own.
All rules are in `references/apa7-core.md` and `references/reference-templates.md`. This file
lists only what differs from the default `tau-social-work` profile.

| Topic | `apa7-student` | `tau-social-work` |
|---|---|---|
| Title page | Title (bold) 3–4 lines from the top; author; department, university; course; instructor; due date. All centered. | Institution at the top; title in the middle; מוגש לידי / מוגש על ידי; month and year at the bottom |
| Table of contents | None | Required |
| First body page | Paper title repeated (bold, centered); **no** "Introduction"/"מבוא" heading | "מבוא" heading; no repeated title |
| Summary section | Optional ("Discussion"/"דיון") | "סיכום" required |
| Hebrew 3+ authors | `ואחרים` (common Israeli practice for generic APA) | `ושות'` |
| Same-year suffix (Hebrew) | `1977א` | `1977 א'` |
| Running head | Not for student papers; if requested: the short title in ALL CAPS, flush left (English) | Not required; if requested: the short title + page number |
| Abstract | Only if requested: its own page; *Keywords:* line indented | Same |

Everything else (font, double spacing, 2.54 cm margins, 1.27 cm first-line indent, no extra
paragraph spacing, page numbers from page 1, hanging-indent references, Hebrew sources before
English ones) is identical.

To make this the default: set `"default_profile": "apa7-student"` in `config.json`, or set the
environment variable `HEB_APA7_PROFILE=apa7-student`. For a single paper: `profile: apa7-student`
in its front matter, or `--profile apa7-student`.
