# PRD: automated job application system ("the Machine")

Operator: Claude Code · v1.0

## 1. Goal

Land a signed offer for an office-based sales/BD/account role, by maximising
the number of high-quality, fully-truthful applications per week while minimising
the operator's manual effort to: **review each packet, then one submit action.**

The search runs against a fixed runway with a kill criterion: if a set volume of
applications over a set window produces zero interviews, the cold-application
channel is judged dead and effort pivots to direct outreach.

## 2. Non-negotiable principles

1. **Truth over polish.** Every fact traceable to `profile/master_cv.md`; a ground
   truth table of the operator's employment history lives in `CLAUDE.md`.
   Missing fact → ask the operator, never infer.
2. **Written like a 20-year expert, read like a human.** Every CV/letter follows
   `TAILORING.md` (CAR bullets, weak-verb ban, banned AI-phrases, keyword weaving
   only-where-true) and must pass BOTH gates on every update: `veteran-recruiter`
   + `ai-slop-detector`, plus `scripts/ats_check.py` when ad text exists.
3. **The operator approves every submission.** No application leaves without a
   human look at CV + letter + the submit action. (Also Claude's hard rule.)
4. **Never:** CAPTCHA bypass, credential handling by Claude, bots on the
   operator's LinkedIn/Indeed accounts.

## 3. The pipeline (stages and owners)

| # | Stage | Owner | Status |
|---|---|---|---|
| 1 | Scan boards (Indeed/LinkedIn/Glassdoor via JobSpy) | auto (`scan_jobs.py`) | ✅ live |
| 2 | Rank & pick weekly targets (fit + salary + speed-to-decision) | Claude + operator | ✅ manual, works |
| 3 | Tailor CV + cover letter per job | Claude (writer persona) | ✅ live |
| 4 | Quality gates (recruiter + humanizer + ATS coverage) | auto agents | ✅ live |
| 5 | **Review packet** → operator approves | operator (~2 min/app) | ✅ via chat; dashboard queue = Next |
| 6 | Submit via channel lane (see §4) | Claude drives, operator clicks submit | 🔶 partial |
| 7 | Follow-up 7 days later (hiring-manager lookup) | Claude drafts, operator sends | 🔜 Next |
| 8 | Track everything (tracker.csv → dashboard.html) | auto | ✅ live |

## 4. Submission lanes (the honest automation map)

| Lane | Automation level | How |
|---|---|---|
| **Email applications** | ~95% — Claude pre-creates a ready draft in Mail via AppleScript (attachment + body); operator presses Send | Planned, not yet built |
| **Company ATS portals — Greenhouse / Lever / Workable / Ashby / Phenom** (no login needed, no anti-bot ToS) | ~90% — Claude fills the whole form; **CV upload = operator's click** (browser extension sandbox blocks Claude-side file uploads); operator reviews + clicks Submit | Live via browser control; scanner to start flagging direct-ATS domains |
| **Indeed Apply** | Assisted — Claude fills everything; operator: file-pick + Submit | Live |
| **LinkedIn Easy Apply** | Manual by design (ToS; account-ban risk) — Claude preps files + exact steps; operator clicks through (~3 clicks) | Policy, not a gap |
| **Quick-apply boards — Wellfound (startups), Otta, Workable job board** | High — native one-click applies designed for it; profile set up once | Next |
| **Third-party auto-apply tools (LazyApply, Sonara, etc.)** | ❌ Not used | Spray-and-pray + ToS violations + they'd bypass the truth gates |

**Target state:** the operator's total effort per application = read the packet
(2 min) + one submit click. Everything else automatic.

## 5. Review packet (what the operator sees per application)

One message/dashboard card per job: company + role + salary ·
tailored CV (docx) · cover letter · ATS coverage % · both gate verdicts ·
the submit lane and what the one human action is. Approve = it ships.

## 6. Cadence & metrics

- **5 applications/week minimum** (push to 10 once email drafts land), same
  calendar block, treated like a shift.
- Dashboard tracks per channel: sent → response → interview. Weekly review.
- Follow-up on day 7 per application, always.
- Fixed checkpoint date for the kill criterion in §1.

## 7. Roadmap

**Next**
- [ ] `make_email_draft.sh` (AppleScript Mail drafts)
- [ ] Scanner flags direct-ATS jobs (greenhouse.io/lever.co/workable/ashby URLs) —
      these become the preferred high-automation lane
- [ ] Wellfound profile for startup quick-applies
- [ ] Follow-up engine: day-7 nudges + hiring-manager lookup
- [ ] Dashboard "review queue" view (approve from the page)

**Later**
- [ ] Interview-prep packet per interview (company research + likely questions)
- [ ] Salary/offer negotiation brief
- [ ] Weekly auto-scan on a schedule with a Monday summary message

## 8. Out of scope / red lines

CAPTCHA solving, password/credential entry by Claude, LinkedIn/Indeed botting,
fabricated experience, or paying for "guaranteed job" services.
