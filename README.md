# job-search-agent-pipeline

A multi-agent pipeline that scans UK job boards, researches each employer,
drafts tailored application documents, and puts those drafts through automated
review agents before a human sees them. It is personal tooling: I built it to run my own job
search, and I use it weekly.

Nothing is auto-submitted. The pipeline produces a reviewed packet; a person
still reads it and clicks apply.

## Who it is for

Me, mostly. It may be useful if you are job-hunting in the UK, or if you
want a worked example of a Claude Code project with
custom subagents, a written constitution, and quality gates that actually block
output.

## What works today

- **Multi-board scanning.** Wraps JobSpy across Indeed, LinkedIn and Glassdoor,
  deduplicates by title and company, writes a dated CSV.
- **Two review agents.** `veteran-recruiter` reads a finished packet as a
  sceptical UK recruiter and returns ranked rejection risks. `ai-slop-detector`
  checks whether the writing reads machine-generated, using phrase, rhythm,
  structure and content tells. Both refuse to edit files; they report, a human
  decides.
- **ATS keyword coverage.** Extracts text from a .docx without any Office
  dependency, ranks the job ad's top unigrams and repeated bigrams, and reports
  a coverage percentage with the exact missing terms.
- **Document generation.** A Node script turns a plain-text packet into a
  single-column, table-free .docx that ATS parsers can read.
- **Offline dashboard.** Builds a self-contained HTML page from the latest
  shortlist and the application tracker. No CDN, works offline, respects the
  system light and dark theme.
- **A written constitution.** `CLAUDE.md` and `TAILORING.md` are the real
  engineering here: banned-word lists, a weak-verb ban, a single-source-of-truth
  rule, and a hard stop that makes the agent ask rather than infer a missing
  fact.

## Architecture

```
scan_jobs.py          Indeed + LinkedIn + Glassdoor  ->  data/shortlist_DATE.csv
        |
        v
Claude Code           reads TAILORING.md + a profile file
  (writer)            ->  applications/<Company>/cv.md, cover-letter.md
        |
        +--> veteran-recruiter agent   ranked rejection risks
        +--> ai-slop-detector agent    PASSES / NEEDS EDITS
        +--> ats_check.py              keyword coverage %
        |
        v            (all three must pass; fixes that trade truth
        |             for polish are rejected)
make_docx.js          ->  ATS-safe .docx packet
        |
        v
human review          reads the packet, submits manually
        |
        v
tracker.csv  ->  make_dashboard.py  ->  dashboard.html
```

## Tech stack

Python (pandas, JobSpy), Node (docx), Claude Code subagents defined in
`.claude/agents/`, plain Markdown as the instruction layer. No API keys, no
database, no server.

## What is not here

The pipeline runs against my own CV and profile data. That data is excluded from
this repository, along with every generated application document, the
application tracker, and the cached job scans. What is published is the
architecture: the scripts, the agent definitions, and the writing rules. Run it
against your own profile file and it will work; the profile format is described
in `docs/profile-format.md`.

## Status

Working prototype, used weekly by one person, me. Submission is deliberately
manual. Rough edges: scan volume depends on job boards that rate-limit without
warning, and the follow-up stage is still a plan rather than code.

Built independently with AI-assisted development (Claude Code).
