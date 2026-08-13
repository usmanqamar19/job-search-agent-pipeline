# Profile and packet file formats

The pipeline reads the operator's facts from two kinds of file, neither of which
is included in this repository. This page describes their shape so you can run
the pipeline against your own data.

## `profile/master_cv.md` (the single source of truth)

A plain Markdown file holding every fact the writer agent is allowed to use.
Nothing may appear in a generated CV or letter that is not traceable to this
file. Suggested structure:

```markdown
# Master CV

## Contact
Name | City | Phone | Email | LinkedIn URL

## Work experience
### <Employer>, <Role> (<Start> to <End>)
- What you sold or delivered, with numbers where true
- One bullet per verifiable achievement

## Education
### <Institution>, <Qualification> (<Year>)

## Skills
<Label> - <tools or evidence>
```

The ground-truth table in `CLAUDE.md` summarises the same history in one table
so the agent can sanity-check era ordering without re-reading the full file.

## `applications/<Company>/cv.md` (the packet format)

Generated per application by the writer agent, consumed by
`generators/make_docx.js`:

- Line 1: full name (becomes the document header)
- Line 2: contact line, fields separated by ` | `
- A `Professional Summary` heading followed by one paragraph
- A `Work Experience` heading, then per role: a company line, a
  `Title | Dates` line, and `- ` bullets
- An `Education` heading, same shape (entries may lack dates)
- A `Skills` heading with `Label - text` lines

`cover-letter.md` in the same folder is plain paragraphs; the generator turns it
into the second .docx of the packet.
