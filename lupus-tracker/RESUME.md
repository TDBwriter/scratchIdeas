# Resume here

A handoff note so a new Claude session, or a new account, can pick up this project. Start a new session in this repo and say: "Read `lupus-tracker/RESUME.md` and `lupus-tracker/LUPUS_SECOND_BRAIN.md`, then continue."

## The project
A parent and their 13-year-old daughter, newly diagnosed with **childhood-onset systemic lupus erythematosus (cSLE)**, want to understand it, help her day to day, and contribute toward a cure. She is detailed and scientifically minded, so the tone is warm, plain-spoken and evidence-based. The project is never a substitute for her rheumatologist.

## Files
| File | What it is |
|---|---|
| `LUPUS_SECOND_BRAIN.md` | The main reference ("second brain"): understanding lupus, care team, medicines, labs, daily life, school, emotional health, tracking system, research track, glossary, question and decision logs, 38 numbered journal references |
| `createLupusTracker.gs` | Google Apps Script. Paste it into script.google.com and run `createLupusTracker`. It builds a **Daily Check-in** form and a **Lab Results** form feeding one Google Sheet (tabs: Daily Log, Labs, Trends, Experiments) |
| `RESUME.md` | This file |

## The plan: two tracks, each in two phases
- **Track A: Tracking → Correlating.** Phase A1: log daily for 8–12 weeks or more. Phase A2: lagged correlations, leading indicators, n-of-1 experiments (never on medicines).
- **Track B: Researching → Curing.** Phase B1: learn the biology, treatment pipeline and research landscape. Phase B2: contribute through registries (CARRA), trials, advocacy, science projects.

## Decisions so far
- Tracking tool: a Google Form feeding a Google Sheet (quick, free, parents can collaborate, she owns the data).
- Daily form has three parts: **Core** (evidence-based fields), **Feel-goods** (for her wellbeing, 10 = best), and a **Brain dump** (free text plus optional tags, reviewed weekly).
- Hydroxychloroquine adherence is tracked separately, because it's the strongest known modifiable flare risk.
- No medicine experiments, ever.

## Status (as of 2026-12-28)
- [x] Form/Sheet script written (v2). **Not yet confirmed run** in Google; ask whether it worked.
- [x] Second brain written, with citations.
- [ ] Fill in her profile, medicines, contacts and form links (second brain, Sections 1, 2, 4, 10.1). Never guess these.
- [ ] Verify the 11 references marked † (volume and page numbers taken from memory) on PubMed.
- [ ] Find journal citations for: monogenic lupus; CRP for infection vs. flare; CAR-T in adolescents; medicine side effects; the practical advice in Sections 7–9.
- [ ] Offered but not done: evidence review of specific triggers (sun, infection, stress, menstrual cycle, vitamin D).
- [ ] Track B, Phase B1: build the reading list, and walk the family through review papers.
- [ ] After about 4 weeks of logging: review the brain dumps and adjust the form (log changes in second brain Section 10.9).
- [ ] Ideas floated: a teen-focused lupus tracking app (gaps found in existing iOS apps: nothing for teens, weak lab-vs-symptom trends, little hypothesis testing).

## Where the work lives
Branch `claude/keen-faraday-odbm0a` in `tdbwriter/scratchideas`. It hasn't been merged into the default branch. Check out that branch, or merge it, to see these files.
