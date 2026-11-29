# Progress

The GitHub board (https://github.com/users/SL-blue/projects/2) and the wiki are **paused** since 2026-11-27 and frozen as of that date (see `.claude/PROJECT_OPS.md` §0). Until they're back, this file is where progress and new to-dos are recorded. Existing issues keep their numbers; the board's Roadmap page shows how things stood at the pause.

Format:
- **Now**: tasks in progress, with branch and issue
- **Waiting on Nancy**: PRs to open or review, and questions only Nancy can answer
- **To-dos**: new since the pause (no issue numbers yet)
- **Log**: one heading per task (newest first) with one dated update per session; the heading ends in the task's status (`In progress` · `In review` · `Done`)

## Now

- (nothing yet)

## Waiting on Nancy

- Open decisions from before the pause are on the board: M0 #13–#21, M1 #30–#34, M2 #43, M3 #45.
- **Open the PR for `feat/econ-sim-round4`** (round 4, spec v0.5) and review it.
- **Round 4 decisions** (`sim/reports/SIM_REPORT.md` §14):
  - confirm imperfect careful's fixed 13 h busy-day slip trigger;
  - the average-T targets look out of reach (lower them, or add everyday S outside week 5?);
  - should the stress search also score the ending targets?
  - the grinder's plateau at T = 100;
  - L ≥ 40 is a trap, and book-heavy's stress goal is 57%: intended?
  - should the trap cut-off move to day 36 so weekly states can be tested?
  - apply the recommended overlay (illness care 2 h, brunch $10 / −3 L)?

## To-dos

- [x] Re-run the stress search at the final starting cash (or alternate stress and cash searches) · sim · ? · added 2026-11-28 (done in round 4)
- [x] Model a convergence-week job for careful players and measure its short-term stress · sim · ? · added 2026-11-28 (done in round 4: client C's urgent commission)
- [ ] Test the weekly trap states (tense two weeks, spiral) with a day-36 cut-off, if Nancy agrees · sim · ? · added 2026-11-28
- [ ] Let the stress search also score the ending targets, if Nancy agrees · sim · ? · added 2026-11-28

<!-- Format: - [ ] <short imperative title> · <label> · <milestone or "?"> · added YYYY-MM-DD -->

## Log

### Economy simulation round 4 (spec v0.5) · issue none · In review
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
