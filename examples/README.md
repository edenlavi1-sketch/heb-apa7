# Examples

| File | What it shows |
|---|---|
| `sample-he.md` → `sample-he.docx` | Hebrew paper, TAU profile: title page, table of contents, all 5 heading levels, mixed Hebrew/English citations, statistics, block quote, APA table, unsorted reference list that the builder sorts. |
| `sample-en.md` → `sample-en.docx` | English paper, `apa7-student` profile: APA title page, abstract with keywords, repeated title, table. |
| `review-en.md` → `review-en.docx` | Review mode: tracked changes colored by category, with a comment per change and a summary comment on the title. Rebuild with `--changes color` for red/green markup. |
| `subchapter-he.md` → `subchapter-he.docx` | A course assignment: one written sub-chapter of three paragraphs, the rest of the paper outlined in the table of contents with `<!-- toc N: ... -->` lines (no page numbers), data a source reports from another study credited to the source that was read (the TAU form; no `as cited in`), a translated quotation with a page number, and an appendix. |
| `errors-he.md` | A deliberately broken Hebrew draft. Run `python ../scripts/lint_apa.py errors-he.md` to see the checker's findings. |

The sources in these samples are for illustration only. Several Hebrew entries are invented, and
none were checked against the publications. Don't cite them.

Rebuild:

```bash
python ../scripts/build_docx.py sample-he.md
python ../scripts/build_docx.py sample-en.md
python ../scripts/build_docx.py subchapter-he.md
```

Open the `.docx` and accept Word's prompt to update fields, so the table of contents fills in. On Windows,
`../scripts/update_fields.ps1 -Docx sample-he.docx` does it for you.
