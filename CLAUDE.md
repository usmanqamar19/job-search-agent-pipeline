# Project instructions — job application pipeline

These rules apply to every session in this folder, before anything else.

## Employment ground truth (do not deviate, do not blend)

This section is the operator's own employment history, and it is the fact
boundary the writing agents are not allowed to cross. The real table is kept in
this file locally and is **not** published; what follows is the schema plus one
row of dummy data so the format is clear.

The point of the table is disambiguation. When one era contains several
concurrent engagements (an agency, an end client, a side contract), an agent
left to its own devices will blend them into a single tidy job. The table exists
to make blending impossible: every product, metric and client is nailed to
exactly one era.

| Period | Employer/route | What the operator sold | Era label |
|---|---|---|---|
| Jan 2020 – present | EXAMPLE Ltd, London (£00k, contract to Month Year) | **Example Product A and Product B** — main focus; sites include EXAMPLE RETAILER. **The +00% example result belongs to this era** | Example era |

Fill one row per era, most recent first. Where a metric has ever been
misattributed, record the correction and its date inline, so the fix survives
into future sessions.

**Product–era rule: a product belongs ONLY to the era in its row. Never stretch
a short contract's length, and never attach a product, metric or client to the
wrong era or employer.** Headline quota numbers belong only to the era that
earned them.

**Other ground truth:** record here anything an agent would otherwise guess —
which country an internship was in, whether a qualification is completed and
whether its end date is known, the exact job title to use on a CV where it
differs from the contractual one, and which local file is the voice and
structure reference. Where an existing document contains a known error, say so
explicitly, so the error is never copied forward.

## Working rules

1. **Single source of truth:** every fact in any CV, cover letter, or application
   answer must be traceable to `profile/master_cv.md`. If a fact you need is not
   in that file, or is ambiguous, **STOP and ask the operator** (AskUserQuestion or
   plain question). Never fill a gap by inference, however plausible.
2. **When the operator corrects a fact:** in the same turn, update (a) this file if
   it's employment ground truth, (b) `profile/master_cv.md`, (c) auto-memory, and
   (d) every already-written application document that contains the old fact.
   Then list which documents were fixed.
3. **Before writing any new application document**, re-read the ground-truth
   table above and `profile/master_cv.md`.
4. Follow `TAILORING.md` for all CV/cover-letter writing; `README.md` documents
   the pipeline commands.
5. Never claim a qualification, licence, or tool proficiency that is not stated
   in the profile file, and never upgrade one that is (a "working knowledge" of
   a tool never becomes "proficient"). Never claim any product/era combination
   not in the table above.
6. **Quality gate on EVERY update:** after ANY change to a CV, cover note, or
   application answers — however small — run BOTH project agents on the changed
   documents before presenting them as final: `veteran-recruiter` (expert CV
   review) and `ai-slop-detector` (humanize check), plus `scripts/ats_check.py`
   when the job ad is available. Apply honest fixes; skip fixes that would trade
   truth for polish. No exceptions for "it was only a small edit."
