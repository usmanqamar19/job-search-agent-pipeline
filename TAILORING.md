# CV Tailoring Playbook

How every tailored CV gets written in this project. Claude follows this for each
shortlisted job; the human-sounding output is the whole point.

## Step 0 — The packet template (the operator's standing instruction — wins any conflict below)

The operator supplied a full tailoring prompt that applies to every job the
pipeline finds. Deliverables are **plain text** (two labelled sections, "CV"
then "Cover Letter") pasted into a personal template docx, which is the voice
and structure reference and is kept outside this repository.
Save copies in `applications/<Company>/` as .md files. Key rules:

**CV structure (exact):** name; one contact line; Professional Summary (one
first-person paragraph, 4–5 sentences); Work Experience most recent first
(company on its own line, then title and dates on the next line, then 3–4
bullets chosen/reordered from the master, roles trimmed but never deleted);
Education most recent first; Skills as bold label, hyphen, one plain sentence,
most relevant first, only job-relevant ones.

**Role order is STRICT reverse-chronological — never reorder jobs for
relevance (added after two packets slipped: most recent role first, always).
Relevance-tailoring happens through bullet selection and the summary only.**

**Quota framing: always the DAILY aggregate — "closed N sales a day against a
daily target of M" — never "per four-hour shift" or any shift language, which
reads as shift work. A monthly aggregate is also fine. Per-shift detail is
interview colour only.**

**Expanded banned list (both docs), on top of Step 2:** cutting-edge,
detail-oriented, team player, go-getter, self-starter, hit the ground running,
wear many hats, think outside the box, best-in-class, world-class, seamlessly,
robust, holistic, crucial, enhance, foster/fostering, key (as filler), showcase,
valuable, vibrant, testament, underscore, pivotal, tapestry, landscape
(abstract), intricate, garner, align with, streamline, facilitate,
"responsible for".

**Also banned:** em/en dashes in prose — use comma, full stop or colon (date
ranges like "Apr 2026 – Present" keep the en dash, matching the template);
"not only... but also"; forcing achievements into groups of three; bolded
inline-label lists inside bullets; repeating the same achievement construction
twice ("...resulting in an X% increase"); boilerplate closers.

**Cover letter (exact):** 3–4 short paragraphs, 250–350 words. Greeting = named
hiring manager if the ad gives one, else "Dear [Company] team" (never "Dear
Hiring Manager"/"To Whom It May Concern"). Open by tying a real requirement
from THIS ad to one concrete CV result in the first two sentences. Name company
and role naturally at least once. Keywords only inside full true sentences.
Close with plain interest + availability. Sign-off "Regards," then the
operator's name.
Banned openers/closers: "I am writing to express my interest", "great fit
because", "ideal candidate", "Please find attached", "Thank you for your time
and consideration", "I look forward to hearing from you", "highly motivated and
driven individual", "would welcome the opportunity", "go above and beyond".

## Inputs
1. `profile/master_cv.md` — the single source of truth. Never invent anything not in it.
2. The full job ad text (from the shortlist CSV `description` column or pasted in).

## Step 1 — Keyword extraction
- Pull the exact job title, required skills, tools, and repeated phrases from the ad.
- The CV headline mirrors the ad's job title (e.g. ad says "Business Development
  Executive" → headline says "Business Development Executive", not "Sales Specialist").
- Weave 8–12 ad keywords into summary/bullets **only where genuinely true**. A keyword
  that doesn't fit honestly gets left out.

## Step 2 — Writing rules (the anti-AI-slop list)
- **Banned words:** dynamic, spearheaded, synergy, leverage(d), passionate, results-driven,
  proven track record, seasoned, utilize(d), engineered (for non-engineering), delve,
  meticulous, esteemed, fast-paced environment.
- Every experience bullet = plain verb + what happened + a real number.
  "Closed 700+ sales a month against a 650 target" beats "Consistently exceeded ambitious KPIs."
- **Weak-verb ban** (they describe proximity, not contribution): responsible for,
  helped with, assisted in, involved in, participated in, supported. Lead with the
  result instead: "Cut cost per click 10% on the campaigns I worked on."
- **The "So what?" test** (CAR): each bullet should answer what changed because of it.
  Where honest context exists in master_cv.md, add the Challenge briefly — but NEVER
  invent context that isn't in the master file.
- Spell out acronyms on first use, then abbreviate: "fast-moving consumer goods (FMCG)".
- Vary bullet length. Three same-length bullets in a row reads machine-generated.
- Max one adjective per bullet. If a sentence couldn't be said aloud to a colleague, rewrite it.
- UK English (organisation, optimise). No em-dashes in the CV body.

## Step 2b — Voice rules (distilled from the operator's own older CVs)
What made those CVs read human, now mandatory flavour in every document:
- **First person is allowed and encouraged** in summaries ("I close 16–18 a day"),
  not the disembodied third-person CV-speak ("A results-focused professional...").
- **Short declarative sentences carry the punch.** One idea per sentence. Let one
  sentence in each summary be under eight words.
- **Name real things**: actual brands, actual venues, actual store settings, actual
  products. A named festival beats "large-scale events" every time. Where the
  master file has a specific, never substitute a category word.
- **One plainspoken opinion per document** ("a product I would be proud to sell") —
  exactly one; two becomes performance.
- **Never open two documents in the same batch with the same sentence shape.**
- The banned-words list in Step 2 still overrides everything here.

## Step 3 — ATS formatting rules
- Single column. No tables, text boxes, images, icons, or graphics.
- Standard headings only: Professional Summary, Experience, Education, Skills.
- Standard font (Calibri/Arial 10.5–11pt), dates as "Dec 2024 – Present".
- Output as .docx (not PDF unless the ad asks). Filename:
  `<Name> - <Role> - <Company>.docx`
- Contact line: name, city, phone, email, LinkedIn URL — plain text.

## Step 4 — Honesty check
Re-read the draft against `master_cv.md`. Everything claimed must be true and traceable.
Emphasis and ordering change per job; facts never do.

## Step 5 — Output
1. Tailored .docx in `applications/<Company>/`
2. A short cover note (~150 words, same writing rules, one specific reason for *this*
   company — no "I am excited to apply for the position of...")
3. A new row in `tracker.csv`: date, company, role, salary,
   URL, status=applied.

## Step 6 — ATS keyword coverage check (automated)
Run the checker against the finished .docx:
```
.venv/bin/python scripts/ats_check.py "applications/<Company>/<file>.docx" --company "<Company>"
```
(Use `--desc-file ad.txt` when the ad text isn't in the jobs CSV, e.g. LinkedIn ads.)
Target: 60%+ coverage of the ad's top terms. Add a missing term ONLY if it is honestly
true per `master_cv.md` — keyword stuffing is worse than a gap. Record the coverage
number in the tracker notes.

**Steps 6–8 are mandatory after EVERY content update to any application document,
not just before first send (the operator's standing instruction).**

## Step 7 — Reviewer pass (fresh eyes)
Before the CV goes to the operator, spawn a fresh-context agent that has NOT seen the
drafting process. Give it: the finished CV + cover note, the job ad, `master_cv.md`, and
this file. Its brief: act as a skeptical recruiter for this exact role at this exact
company (researching the company briefly), and report up to 5 concrete problems —
positioning, credibility, AI-sounding phrasing, rule violations, keyword gaps. Apply
fixes that make sense, ignore critiques that trade honesty for polish.
