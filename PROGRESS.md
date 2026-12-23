# Progress

This file is the place for work status, progress and to-dos (Claude Code keeps it up to date). The GitHub Project board is **retired** (2026-11-29) and the wiki is **frozen** as of 2026-11-27: neither is maintained. Nancy's dashboard in her Claude project is built from this file and `design/`. Old issue numbers (#12, #36–#47 and so on) stay in the text as references only; new to-dos get no numbers. See `.claude/PROJECT_OPS.md`.

Format:
- **Now**: tasks in progress, with branch
- **Waiting on Nancy**: PRs to open or review, and questions only Nancy can answer
- **To-dos**: open and done to-dos (no issue numbers)
- **Log**: one heading per task (newest first) with one dated update per session; the heading ends in the task's status (`In progress` · `In review` · `Done`)

## Now

- M1, systems spec (Normal difficulty first): design decisions; no game code yet.
- Story map: the story view and the event data format · branch `feat/story-map` · In review.

## Waiting on Nancy

Round 8's questions are answered (`design/DECISIONS.md` → "The economy is frozen — after round 8"). Open decisions:
- PR to review: `feat/story-map` (#58: the event data format, 143 story entries, the story view `tools/story_map/story_map.html`), updated 2026-12-23 with the answers to the format questions and the view fixes.
- M1 · Decide: the docs' unclear timings listed in PR #58, and the certainty reclassifications it lists (which possible entries became certain).
- M1 · Optional: the grocery run on Sunday instead of Saturday (to confirm, per the 2026-12-17 decision). Results differ only slightly (no row more than 1.4 points; 24 of 120 rows beyond the tight paired noise), so the default stays Saturday.
- M1 · Prototype: one week of her messages with topics (the direction to try, 2026-12-16).
- M1 · Decide: Gentle and Hard presets, including stress visibility (after Normal).
- M3 · Decide: platform and engine (old #45).

## To-dos

- [x] Re-run the stress search at the final starting cash (or alternate stress and cash searches) · sim · ? · added 2026-11-28 (done in round 4)
- [x] Model a convergence-week job for careful players and measure its short-term stress · sim · ? · added 2026-11-28 (done in round 4: client C's urgent commission)
- [x] Test the weekly trap states (tense two weeks, spiral) with a day-36 cut-off, if Nancy agrees · sim · ? · added 2026-11-28 (done in round 5)
- [x] Let the stress search also score the ending targets, if Nancy agrees · sim · ? · added 2026-11-28 (done in round 5)

- [x] Design: how each must-see item is shown: the bill calendar and rent reminder, cash runway, money owed with expected dates, her crunch weeks, the warning sign, planned hours against the busy-day line, the book's remaining work, the moving-in threshold, and his own care record (missed weeks with her, tense evenings, days the creature was neglected) · design · M1 (Nancy) · added 2026-11-30 (decided 2026-12-15: calendar, money app, her messages, journal, planner, his savings moment, the phone)
- [x] Decide: arrange the day in hours or larger blocks (the unit is the hour) · design · M1 (Nancy) · added 2026-11-30 (decided)
- [x] Decide: an earned way back from overwork (e.g. a forced rest day); must not reopen the economy · design · M1 (Nancy) · added 2026-11-30 (decided 2026-12-16: no new mechanic; the illness day is presented as the forced stop)
- [x] Decide: how interruptions are answered · design · M1 (Nancy) · added 2026-11-30 (decided)
- [x] Decide: what the auto-arrangement puts first · design · M1 (Nancy) · added 2026-11-30 (decided)
- [x] Decide: the remaining event-system details · design · M1 (Nancy) · added 2026-11-30 (decided 2026-12-16: events dress the existing rolls; state-triggered events story-only; stages = the five phases; tags and weights)
- [ ] Decide: Gentle and Hard presets, including stress visibility (after Normal) · design · M1 (Nancy) · added 2026-11-30
- [x] Design: the regular clients' habits and further story commissions · design · M1 · added 2026-11-30 (draft: `design/REGULAR_CLIENTS_DRAFT.md`)
- [x] Decide: the regular clients' draft (people, habits as written, which story commissions to keep, the four open questions) · design · M1 (Nancy) · added 2026-12-16 (decided 2026-12-17: "Work and clients" in `design/DECISIONS.md`)
- [x] Revise the clients draft with the 2026-12-17 decisions (work app, one-off work, C in publishing, Teodor a friend, story pools) · design · M1 · added 2026-12-17 (done: #57 merged)
- [x] Decide: the revised clients draft's open questions (Ines's workplace, reader's reports on a card, stories per run, Teodor's moment, "taken by another translator") · design · M1 (Nancy) · added 2026-12-17 (decided 2026-12-18)
- [x] Build the story map's story view and propose the event data format it reads · design · M1 · added 2026-12-18 (in review: `feat/story-map`)
- [x] Decide: the event data format's five questions · design · M1 (Nancy) · added 2026-12-18 (decided 2026-12-23: plain-text conditions, a lane "him", placeholder stage names, one entry per beat with `also_forms`, three certainties)
- [ ] Decide: PR #58's unclear timings and its certainty reclassifications · design · M1 (Nancy) · added 2026-12-23
- [ ] Build the story map's monitoring view (likelihoods, crowded days) from the same data, after the format is settled · design · M1 · added 2026-12-18
- [ ] Story: give the placeholders in `story/events/` their days, forms and texts as the beats are written · story · M2 · added 2026-12-18
- [ ] Prototype: one week of her messages with topics (rough text prototype) · design · M1 · added 2026-12-16
- [x] Check: living costs as period purchases (lumps) vs daily, in the frozen simulator · sim · M1 · added 2026-12-16 (done: `sim/reports/LIVING_COSTS_CHECK.md`)
- [x] Decide: living costs taken daily or as purchases, and how the money app reads the runway · design · M1 (Nancy) · added 2026-12-16 (decided 2026-12-17: weekly purchases, schedule A; runway at the daily average)
- [x] Adopt schedule A in `data/economy.yaml`, update SIM_BASELINE §4, check a Sunday grocery run · sim · M1 · added 2026-12-17 (done; default stays Saturday)
- [ ] Decide (optional): grocery run on Saturday (default) or Sunday · design · M1 (Nancy) · added 2026-12-17
- [ ] Idea for later: going grocery shopping with her on the weekend (from the 2026-12-17 decision) · story · M2 · added 2026-12-17
- [ ] Re-run schedule A with week 5's Thursday bill share moved to days 33–35 (optional: fewer day-32 crises) · sim · M1 · added 2026-12-16
- [x] Story: why she and the character live apart · story · M2 (Nancy) · added 2026-11-30 (decided)
- [ ] Story: the 42-day beat sheet (old #36, #37–#42); characters; first random-event pools by stage · story · M2 · added 2026-11-30
- [ ] Write: the text descriptions for the stress bars, and the early-warning lines · story · M2 · added 2026-11-30
- [ ] Decide: platform and engine (old #45) · code · M3 (Nancy) · added 2026-11-30
- [ ] Playtest: do players forget things without their own plans or reminders, especially in week 5 (left out for now, 2026-12-16) · code · M3 · added 2026-12-17
- [ ] Calibrate event weights (old #46); build a playable week-1 prototype (old #47); playtest first the book pacing, first-month cash and rent · code · M3 · added 2026-11-30

<!-- Format: - [ ] <short imperative title> · <label> · <milestone or "?">[ (Nancy)] · added YYYY-MM-DD; "(Nancy)" marks a decision only Nancy can make -->

## Log

### Story map: the story view and the event data format (M1) · issue none · In review
- **2026-12-18:** Proposed the event data format (`design/EVENT_DATA_FORMAT.md`: YAML under `story/events/`, one file
  per lane, entries that point to their text; timing as a set day, window, phase, habit job, state or callback) and
  seeded it with every beat in the design docs: 145 entries (70 decided, 51 proposal, 24 placeholder), each citing its
  source section. Built `tools/story_map/build.py`, which validates the data and writes the self-contained
  `tools/story_map/story_map.html` (lanes by day, zoom phase/week/day, filters, callback links, a "whenever" strip, a
  detail panel); habit days come from `data/economy.yaml` (read only). Tests in `tests/test_story_map.py`; 169 pass
  (129 + 40). No economy or sim changes. Five format questions and the docs' unclear timings are in the PR.
- **2026-12-23:** Applied Nancy's answers on the same branch: a lane "him" after "Her" (8 entries moved from money
  and home, ids and the savings-goal callback updated); one entry per beat with an optional `also_forms` that the form
  filter matches (her crunch announcement absorbs its calendar line, the illness vet visit its bill: 143 entries);
  certainty `fixed` / `certain` / `possible`, with the validator's rule per timing, a distinct look and filter value,
  and 20 entries reclassified as certain where the docs support it (listed in the PR). Fixed the view: labels of short
  entries run after the box with room reserved, long bars keep their label in view while scrolling, the detail panel
  stays hidden until a selection and has a close button (and Esc), phase names fit in Phase zoom, day ticks sit below
  labels. Fixed the glued DECISIONS.md line. Format doc, README, tests updated; 186 pass (129 + 57).

### Regular clients: a draft to react to (M1) · issue none · Done
- **2026-12-18:** #57 merged; Nancy answered the five questions (`design/DECISIONS.md` → "Story structure, clients and
  the phone — M1 (2026-12-18)").
- **2026-12-17 (revision):** #56 merged; Nancy decided "Work and clients" (2026-12-17). Revised
  `design/REGULAR_CLIENTS_DRAFT.md` (design only, frozen numbers unchanged): the work app (cards, the inbox split,
  regular clients' threads; calls stay on the phone) with sample threads and cards (net pay from the frozen rates); a
  section on impersonal one-off work; C rewritten as Ines in a literary agency's rights department (samples,
  synopses, reader's reports; day 29 is a sample due for a book fair; news from publishing pointing beyond the run,
  replacing the publisher's-note idea); Teodor's friendship at a distance; per-client story pools of four habit-job
  replacements (drawn per run, preferring unseen), with story-only extras apart; answered questions removed, five new
  ones.
- **2026-12-17:** Rebased onto main after the living-cost PR (#55) was merged; PROGRESS.md keeps both sides and is
  refreshed with the 2026-12-15 to 12-17 decisions: the must-see items, the way back from overwork and the event-system
  details are decided (off "Waiting on Nancy"); living costs are weekly purchases (schedule A); new to-dos for the
  week-5 forgetting playtest and the grocery-shopping-with-her idea.
- **2026-12-16:** Wrote `design/REGULAR_CLIENTS_DRAFT.md` (design only, no code or runs): for A (Marit, the agency
  PM), B (Teodor, a small shop owner) and C (Ines, a publishing coordinator), who they are, their voice with sample
  messages, their habits expressed inside the frozen numbers and how a player learns them, their existing story
  beats as scenes, and 1–2 further story commissions each (habit-job replacements or story only). Ideas that need a
  number change or a sim check are listed separately; a story-only note on his book from C's side is marked as an
  idea. Everything is a proposal.

### Living costs as period purchases (M1 check) · issue none · Done
- **2026-12-17:** Nancy adopted schedule A. `data/economy.yaml`: `living_schedule.enabled: true`, `variant: weekly`
  (groceries on Saturday), `runway: average` (cash ÷ $50 a day); SIM_BASELINE §4 describes it. Added the Sunday variant
  `weekly_sunday` (groceries Sunday, household Saturday) and re-ran the check (2,000 seeds, ~8 min; the earlier variants
  reproduce exactly). Sunday vs Saturday: no row moves more than 1.4 points, mostly slightly in the player's favour, but
  24 of 120 rows are beyond the tight paired noise (one against: careless parents' ending +0.9), so the default stays
  Saturday. Tests: daily-mode rule tests use a `daily_cfg` fixture; new tests for the adopted default and the Sunday swap
  (129 pass). `--verify` now runs with schedule A (not re-run). Repo rules: the agent opens PRs itself with
  `gh pr create` (CLAUDE.md, PROJECT_OPS.md; `gh pr create`/`gh pr edit` allowed in `.claude/settings.json`, every deny
  rule kept); Nancy merges. Merged as #55.
- **2026-12-16:** Added an optional `costs.living_schedule` to `data/economy.yaml` (off by default; no default number
  changed) with three named variants, each totalling exactly $2,016: A "weekly" (every week $336), B "weekly +
  monthly" with the run's $588 of bills on day 15 or on day 30. When on, the day's costs, `scheduled_costs`, the
  policies' projections and reserves, and the runway (L load and trap states) follow it; frugal cooking takes its
  $252 off the grocery runs. Daily mode reproduces round 8 bit for bit. Ran the five player policies at 2,000 seeds
  (`python -m sim.run --living-costs`, ~6 min), compared with round 8's paired-bootstrap noise, plus a diagnostic with
  the runway read at the daily average. Wrote `sim/reports/LIVING_COSTS_CHECK.md`.
  - **A is safe:** no ending row moves; fewer rent-day crises (imperfect careful 32.5% → 30.6%).
  - **B is not:** day 15 lowers imperfect careful's good or better (76.1% → 70.0%) and pushes its stress-goal misses
    to 19.9%; day 30 adds rent-day crises (32.5% → 38.0%) and swings the grinder.
  - Most of the stress change comes from walking the runway through single big bills; with the runway at the daily
    average, the changes shrink. No schedule adopted: Nancy decides.

### Tooling: retire the board, update PROGRESS.md for the frozen economy · issue none · In review
- **2026-11-30:** PROGRESS.md now records the frozen economy and M1 (Now, Waiting on Nancy, the M1–M3 to-dos). Retired
  the GitHub board from the repo setup: `.claude/PROJECT_OPS.md` rewritten as a short page; `project-scribe` and
  `/board-setup` removed; `/sync` and `/todo` write only PROGRESS.md; `.claude/settings.json` drops the board and wiki
  allow rules and denies GitHub issue, project and label writes; `CLAUDE.md` updated (current phase M1, progress
  tracking, PR template). No GitHub calls were made.

### Economy simulation round 8 (spec v0.9, verification run) · issue none · Done
- **2026-11-30:** PR #53 merged. Nancy restated the grinder's targets (parents ≤ 10%, average T 60–95, about ≤ 30 days
  at T = 100), kept the nook at $125 and kept the creature's comfort condition (≤ 1 deficit day). The economy is
  frozen (`design/DECISIONS.md` → "The economy is frozen — after round 8").
- **2026-11-30:** Applied v0.9 only:
  - support: she notices 3 weeks / 5 days, the creature ≤ 1 deficit day, both from day 15;
  - the reading nook $125;
  - round 7's overlay deleted.

  Ran `python -m sim.run --verify` at 2,000 seeds (~5 min, no searches, no sweep). Archived round 7 as
  `SIM_REPORT_round7.md` (with `round7_headline.yaml`); wrote the short `SIM_REPORT.md` with the updated freeze summary.
  - **47/51 met, 1 accepted within noise** (urgent move-in gain +4.4). "She notices" 71% (now in band); stress-goal
    misses 11.6% and tense evenings 0.36 are back in their bands.
  - **3 grinder rows missed beyond noise:** parents 9.4%, average T 91.6, 29 days at T = 100. Cause: the day-15 start
    removed its day-4 support. Not tuned; owner decides.

### Economy simulation round 7 (spec v0.8) · issue none · Done
- **2026-11-29:** Built the v0.8 rules:
  - her crunch +3 L (searched within 2–3); the conversion threshold (40) and the commission (6,000 words) fixed;
  - the noise rule (a move needs a gain > max(2 × noise, 0.05)); the trend-based early warning;
  - brunch −3 S, the nook $100 with −2 S on leisure days; the support targets and a support-off run;
  - the relaxed targets; the §7.10 variant retired and round 6's overlay deleted.

  Archived round 6 as `SIM_REPORT_round6.md` (with `round6_headline.yaml`).
- **2026-11-30:** Full run at 2,000 seeds (~140 min). **47/51 targets met** (round 6: 43/49):
  - cash back to $1,400; H 57.5, moving-in $1,000 and CAT $50 kept;
  - three stress moves: busy-day 11, runway-low +4, creature comfort −4 L. Noise was 0.005, so the 0.05 floor applied;
  - support-off good or better 60% (target ≥ 45%): support no longer carries week 5;
  - misses: stress goal 9.7% and tense evenings 0.2975 (both within noise), "she notices" 77% (≤ 75%), move-in
    gain +4.6 (≥ 5).

  Wrote the freeze summary (§18). Overlay (stricter earned support conditions): 49/50 comparable.

### Economy simulation round 6 (spec v0.7) · issue none · Done
- **2026-11-29:** Built the v0.7 rules:
  - the L floor (everyday 25 / event 15 until day 35, drift back to 25; 10 from day 36), with labelled reliefs;
  - the day-21 good day, payment relief −1, conversion 40 / 0.35 / cap 3, the early warning at L > 35;
  - client C paying the urgent commission within 5 days; the moving-in cost search ($650–1,000);
  - the reading nook at $150, the long walk at 1 h, L reliefs valued against the floor, the new targets;
  - the §7.10 variant (`experiment` in economy.yaml, off by default): her only, both required, period off, levers.

  Applied only the stress part of the round-5 overlay, deleted it, reset stress to the v0.7 spec values, and archived
  round 5 as `SIM_REPORT_round5.md` (with `round5_headline.yaml`).

  Result at 2,000 seeds: **43/49 targets** (round 5: 31/46). Cash $1,300, H 57.5, moving-in $1,000, CAT $50. All
  four L-arc checkpoints met; endings in band. Main findings: the week-5 resolution depends on the support events,
  the search undid the v0.7 conversion threshold, and the §7.10 variant is worse than the default (period fires too
  often; dependence check failed). With the overlay (threshold 40): 42 of 48 comparable, same as tuned. The full run
  took ~126 min (three cycles).

### Economy simulation round 5 (spec v0.6) · issue none · Done
- **2026-11-29:** Built the v0.6 rules:
  - starting L 25 and the target L arc;
  - exhausted sleep and the day-33 relief evening;
  - illness care at 2 h with no imperfect-careful slips on it;
  - the support events and the early warning;
  - moving in together on day 40, with savings valued toward it;
  - the long walk, the reading nook and specialist niche at +10%;
  - search guardrails, ending rows in the stress-search score, the tie-break, and the trap cut-off at day 36.

  Merged and deleted the round-4 overlay, reset stress to the v0.6 spec values, and archived round 4 as
  `SIM_REPORT_round4.md` (with `round4_headline.yaml`).

  Result at 2,000 seeds: 31/46 targets. Cash $1,400, H 57.5, CAT $50. With the overlay: 32 of 44 comparable targets.
  Main finding: careful players' L reaches 0 by day 14, so the arc checkpoints can't be met inside the guardrails.
  Imperfect careful's best is 47% and good or better 83% (slightly above band). The full run takes ~80 min.

### Economy simulation round 4 (spec v0.5) · issue none · Done
- **2026-11-28:** Built the v0.5 rules:
  - the week-5 events (client C's urgent commission, the creature's illness, her deadline evening on day 32 by
    Nancy's decision);
  - the new S drivers, the busy-day rule and the conversion daily cap;
  - tense evenings and the unsettled creature;
  - busy-day slips, the effect reworks and crisis-risk valuation;
  - the failure and trap analysis with rescue runs.

  Applied and deleted the round-3 overlay, reset stress to the v0.4 spec values, and archived round 3 as
  `SIM_REPORT_round3.md`. Fixed two issues found in the first full runs: overflow cut a planned deadline evening, and
  the slip trigger followed the tunable S threshold.

  Result at 2,000 seeds: 30/41 targets (31/41 with the overlay). Imperfect careful's best is 34% and good or better
  55%. Week 5 now peaks around T 60 for careful players. L ≥ 40 is the one trap.

### Economy simulation round 3 (spec v0.4) · issue none · Done
- **2026-11-28:** Built the v0.4 rules (two-layer stress, money tiers with "poor", $400 loan and −$100 floor, skip,
  value-based shop, changed effects, imperfect careful, 9,000-word story job) and a stress-parameter search. Archived
  round 2 as `SIM_REPORT_round2.md`. Ran 2,000 seeds: 23/39 targets met (25/39 with the recommended overlay). Money
  targets now mostly met; the stress targets conflict because careful players' short-term stress stays at 0.

### Tooling: pause the board and wiki, ready-made PR links, PROGRESS.md · issue none · Done
- **2026-11-27:** Paused `project-scribe` (the GitHub account it uses was restricted). The main session now pushes the branch and gives a ready-made PR link instead of opening the PR, and tracks progress here. Added rate limits and a `catch-up` mode for when the board comes back.

Everything finished before 2026-11-27 (PRs #1–#5) is in the frozen wiki's Dev-Log.
