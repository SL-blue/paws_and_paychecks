# Progress

The GitHub board (https://github.com/users/SL-blue/projects/2) and the wiki are **paused** since 2026-11-27 and frozen as of that date (see `.claude/PROJECT_OPS.md` §0). Until they're back, this file is where progress and new to-dos are recorded. Existing issues keep their numbers; the board's Roadmap page shows how things stood at the pause.

Format:
- **Now**: tasks in progress, with branch and issue
- **Waiting on Nancy**: PRs to open or review, and questions only Nancy can answer
- **To-dos**: new since the pause (no issue numbers yet)
- **Log**: one heading per task (newest first) with one dated update per session; the heading ends in the task's status (`In progress` · `In review` · `Done`)

## Now

- (nothing yet; round 5 is in review)

## Waiting on Nancy

- Open decisions from before the pause are on the board: M0 #13–#21, M1 #30–#34, M2 #43, M3 #45.
- **Open the PR for `feat/econ-sim-round5`** (round 5, spec v0.6) and review it.
- **Round 5 decisions** (`sim/reports/SIM_REPORT.md` §16):
  - the L arc can't be reached inside the guardrails (careful players' L is ~0 from day 14): floor or slower L decay,
    an L source in weeks 3 and 6, lower checkpoints, or wider guardrails?
  - moving in: lower the $1,000 cost (overlay: $650) or the $750 margin?
  - the grinder's L ≥ 40 and plateau rows conflict: which gives way?
  - the urgent commission's acceptance (50–80%) and cost (≤ 5 points) targets conflict: which gives way?
  - should shop items count toward the 7–9 effects held? The reading nook is bought in every careful run;
  - the long walk (unused by careful players), deposit terms in careless's top decile, the late-game boost target;
  - apply the recommended overlay (moving-in cost $650, joint L move)?

## To-dos

- [x] Re-run the stress search at the final starting cash (or alternate stress and cash searches) · sim · ? · added 2026-11-28 (done in round 4)
- [x] Model a convergence-week job for careful players and measure its short-term stress · sim · ? · added 2026-11-28 (done in round 4: client C's urgent commission)
- [x] Test the weekly trap states (tense two weeks, spiral) with a day-36 cut-off, if Nancy agrees · sim · ? · added 2026-11-28 (done in round 5)
- [x] Let the stress search also score the ending targets, if Nancy agrees · sim · ? · added 2026-11-28 (done in round 5)

<!-- Format: - [ ] <short imperative title> · <label> · <milestone or "?"> · added YYYY-MM-DD -->

## Log

### Economy simulation round 5 (spec v0.6) · issue none · In review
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
