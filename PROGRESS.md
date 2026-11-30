# Progress

The GitHub board (https://github.com/users/SL-blue/projects/2) and the wiki are **paused** since 2026-11-27 and frozen as of that date (see `.claude/PROJECT_OPS.md` §0). Until they're back, this file is where progress and new to-dos are recorded. Existing issues keep their numbers; the board's Roadmap page shows how things stood at the pause.

Format:
- **Now**: tasks in progress, with branch and issue
- **Waiting on Nancy**: PRs to open or review, and questions only Nancy can answer
- **To-dos**: new since the pause (no issue numbers yet)
- **Log**: one heading per task (newest first) with one dated update per session; the heading ends in the task's status (`In progress` · `In review` · `Done`)

## Now

- (nothing yet; round 6 is in review)

## Waiting on Nancy

- Open decisions from before the pause are on the board: M0 #13–#21, M1 #30–#34, M2 #43, M3 #45.
- **Open the PR for `feat/econ-sim-round6`** (round 6, spec v0.7) and review it.
- **Round 6 decisions** (`sim/reports/SIM_REPORT.md` §17):
  - support carries week 5: 95% of imperfect careful's runs reach L ≥ 40 and get "she notices"; with support off
    only 11% recover. Accept it, cut the week-4 crunch load, or make the trigger stricter?
  - the search moved the conversion threshold back to 60 (spec 40), where careful players never convert: fix it at
    40 and leave it out of the search? (the overlay does this)
  - the urgent commission's cost (≤ 10 points) and move-in gain (≥ 5 points) conflict inside the guardrails:
    which gives way, or should it pay more than +25%?
  - the reading nook (0% bought) and Sunday brunch (dead) are worth little against the floor: S relief too, a lower
    price, or accept?
  - the early warning (L > 35) fires in every run: raise it, or tie it to the trend?
  - the §7.10 period fires in 69% of careful runs (target 20–40%); needs a stricter trigger before it can be judged;
  - apply the recommended overlay (conversion threshold 40)?

## To-dos

- [x] Re-run the stress search at the final starting cash (or alternate stress and cash searches) · sim · ? · added 2026-11-28 (done in round 4)
- [x] Model a convergence-week job for careful players and measure its short-term stress · sim · ? · added 2026-11-28 (done in round 4: client C's urgent commission)
- [x] Test the weekly trap states (tense two weeks, spiral) with a day-36 cut-off, if Nancy agrees · sim · ? · added 2026-11-28 (done in round 5)
- [x] Let the stress search also score the ending targets, if Nancy agrees · sim · ? · added 2026-11-28 (done in round 5)

<!-- Format: - [ ] <short imperative title> · <label> · <milestone or "?"> · added YYYY-MM-DD -->

## Log

### Economy simulation round 6 (spec v0.7) · issue none · In review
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

### Tooling: pause the board and wiki, ready-made PR links, PROGRESS.md · issue none · In review
- **2026-11-27:** Paused `project-scribe` (the GitHub account it uses was restricted). The main session now pushes the branch and gives a ready-made PR link instead of opening the PR, and tracks progress here. Added rate limits and a `catch-up` mode for when the board comes back.

Everything finished before the pause (PRs #1–#5) is in the wiki's Dev-Log.
