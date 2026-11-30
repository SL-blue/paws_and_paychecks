# Paws & Paychecks: economy simulation report — round 5 (spec v0.6)

This report covers round 5 of the economy simulation, specified in `design/SIM_BASELINE.md` §10 (v0.6).
- **What ran:** six policies × {with effects, no effects} × {story job declinable, always taken}, plus client C's
  urgent commission always taken. Also:
  - stress ↔ starting-cash cycles (from the v0.6 spec stress values), then the H, cash re-check and CAT-price searches;
  - the failure and trap analysis with five rescue actions, plus re-runs with the support events and the early
    warning switched off;
  - a 44-row sensitivity sweep (plus the fixed NET reference row);
  - a re-run with the recommended overlay.
- **What's new in v0.6:**
  - starting L 25 and a target L arc in place of the average-T targets;
  - exhausted sleep and the day-33 relief evening;
  - illness care at 2 h, which imperfect careful never drops;
  - the support events and the early warning;
  - moving in together on day 40, and savings valued toward it;
  - the long walk and the reading nook; specialist niche at +10%;
  - search guardrails, endings scored in the stress search, a tie-break, and the trap cut-off at day 36.
- **Where things live:** economy numbers in `data/economy.yaml` (tuned values carry "[tuned round 5; spec X]"),
  player behaviour in `data/policies.yaml`, the recommended overlay in `data/economy.recommended.yaml`. Owner
  questions and interpretation choices are in §16.

**Headlines**
- **Tuned values:** starting cash **$1,400**, **H = 57.5 h**, CAT tool **$50**. Two cycles; the second repeated the
  first cycle's cash. The search moved 19 of 28 stress numbers, 12 of them to a guardrail edge (§1). The main
  variant meets **31 of 46** targets.
- **The L arc isn't reached.** Careful players' L falls from 25 to about 0 by day 14 and stays there until week 5.
  Their week-5 peak T is 47–48 (target 55–75), and day 42 ends at L 0 (target 12–28). Payments (−36 L per run) and
  her good weeks (−15) outweigh every load. Even the most L-loading corner of the guardrails (tried, §16 issue 1)
  misses days 21 and 42. This is the main owner question.
- **Endings are a little too good for imperfect careful:** best 47% (target 35–45%), good or better 83% (70–80%),
  book 49%, parents 0%. Its stress goal never fails (0.1%; target misses 10–15%), so the only goals it loses are the
  book (51%), the relationship (12%) and the pet (7%).
- **Support and the early warning rarely fire for careful players** (5% and 3% of runs), because their L seldom gets
  near 40. They matter for the grinder: switching the support events off cuts its L ≥ 40 recovery from 19% to 14%.
- **Moving in:** imperfect careful moves in in 25% of its good-or-better runs (target 40–60%). Its median cash on
  day 40 is $1,368, below the $1,750 threshold. The overlay's $650 cost gives 46%.
- **Traps:** only careless's L ≥ 40 is a trap (10% recover, 12% with the best rescue). The grinder's L ≥ 40 recovers
  in 19%, and 31% with a day off. Imperfect careful almost never gets there (4 runs).
- **Overlay:** moving-in cost $650 and a joint L move (payments −1.5, her good week −1.5, runway and crunch +2):
  **32 of 44** comparable targets, against 30 of the same 44 (§15).

Reproduce with `python -m sim.run --all` (2,000 seeds per policy and variant; deterministic per (config, policy, seed)). Earlier rounds: `SIM_REPORT_round1.md`, `SIM_REPORT_round2.md`, `SIM_REPORT_round3.md`, `SIM_REPORT_round4.md`.

Sections: 1 Tuning · 2 Endings and money tiers · 3 Stress · 4 The L arc, support and the early warning · 5 Week 5 ·
6 Moving in · 7 Money, stress, time · 8 Acceptance targets · 9 Cash charts · 10 Effects · 11 Clients, story job,
slips · 12 Failure and traps · 13 Sensitivity · 14 Comparison with round 4 · 15 Recommended changes and re-run ·
16 Open issues

## 1. Tuning: stress and cash (alternating), H, cash re-check, CAT price

- **Starting cash (after day-1 rent): $1,400** (after the cycles and the tie-break: $1,400).
- **Book: H = 57.5 hours** of hard chapters left (±5% per run: 54.6–60.4 h). With a whole book of 215 h (sim choice), the implied starting progress is **73%**.
- **CAT tool: $50/week.**
- **Stress/cash cycles: 2**; stopped because a cycle repeated a cash value seen before (tie-break applied); the stress numbers are the last cycle's. Cash values seen: $1,400, $1,400, $1,400. **Tie-break** (§10.3: more §9.3 ending targets met in the last cash search; tied, the lower cash): **$1,400**.

Order (§10.3): stress search ↔ starting-cash search (at most 3 cycles, tie-break) → H → starting cash again → CAT price. Stress numbers start from the v0.6 spec values (§7.1), not round 4's.

**Stress search.** One coordinate pass per cycle: each parameter in turn, in §7.6's suggested order, over the values listed, with the others fixed, at the cycle's current starting cash. **Guardrails:** every value tried is within ½×–2× its spec value (the week-5 event sizes within their listed ranges), and no relief is 0 (checked by a unit test). Each point runs imperfect careful, ideal careful, book-heavy and grinder, with effects and the story job declinable, 600 seeds. A value is chosen by the smallest total distance to the §7.6 targets **plus the §9.3 ending rows of imperfect careful, ideal careful and book-heavy** (shares in points of 100%, stress levels in points of 100, days at T = 100 in points of 42), then by targets met, then by closeness to the current value. The trap check (§7.6, last row) needs the rescue runs and is checked only in §8.

**Cash search.** 800–2,400 in steps of 100; each point runs the five player policies, 2,000 seeds. Scored on the §9.3 rows except book-finish (H sets those), plus imperfect careful's low-point target: most met, then smallest distance, then lower cash.

### Cycle 1: stress pass at $1,400, then cash → $1,400

Stress parameters moved in this pass: `words`, `extra_care_hours`, `broken_night_hours`, `busy_day_threshold`, `busy_day_hour`, `threshold`, `share`, `daily_cap`, `sleep_recovery_full`, `sleep_recovery_short`, `exhausted_sleep_extra`, `runway_very_low`, `rent_due`, `book_milestone`, `long_relief`, `long_relief`.

| Parameter | Before | Chosen | Values tried | §7.6 met | §7.6 + endings met | Distance |
|---|---|---|---|---|---|---|
| `week5.urgent_commission.words` | 4000 | **6000** (moved) | 3000, 4000, 5000, 6000 | 5/13 | 11/23 | 1.968 |
| `week5.illness.extra_care_hours` | 2 | **3** (moved) | 1, 1.5, 2, 2.5, 3 | 5/13 | 11/23 | 1.755 |
| `week5.illness.broken_night_hours` | 2 | **4** (moved) | 1, 2, 3, 4 | 5/13 | 12/23 | 1.431 |
| `stress.short.busy_day_threshold` | 13 | **11** (moved) | 11, 12, 13, 14, 15 | 5/13 | 12/23 | 1.375 |
| `stress.short.busy_day_hour` | 1 | **2** (moved) | 0.5, 1, 1.5, 2 | 5/13 | 12/23 | 1.206 |
| `stress.conversion.threshold` | 60 | **70** (moved) | 45, 50, 55, 60, 70 | 6/13 | 13/23 | 1.129 |
| `stress.conversion.share` | 0.25 | **0.15** (moved) | 0.15, 0.25, 0.35, 0.5 | 6/13 | 13/23 | 1.117 |
| `stress.conversion.daily_cap` | 4 | **2** (moved) | 2, 3, 4, 6, 8 | 6/13 | 13/23 | 1.081 |
| `stress.short.sleep_recovery_full` | 0.3 | **0.15** (moved) | 0.15, 0.2, 0.3, 0.4, 0.5 | 6/13 | 13/23 | 1.078 |
| `stress.short.sleep_recovery_short` | 0.15 | **0.2** (moved) | 0.1, 0.15, 0.2, 0.25, 0.3 | 5/13 | 12/23 | 0.949 |
| `stress.short.exhausted_sleep_extra` | 0.15 | **0.2** (moved) | 0.075, 0.1, 0.15, 0.2, 0.3 | 5/13 | 12/23 | 0.926 |
| `stress.long.runway_low` | 1 | **1** | 0.5, 1, 1.5, 2 | 5/13 | 12/23 | 0.926 |
| `stress.long.runway_very_low` | 2 | **4** (moved) | 1, 2, 3, 4 | 5/13 | 12/23 | 0.907 |
| `stress.long.rent_due` | 2 | **4** (moved) | 1, 2, 3, 4 | 5/13 | 12/23 | 0.887 |
| `stress.long.her_crunch_day` | 1 | **1** | 0.5, 1, 1.5, 2 | 5/13 | 12/23 | 0.887 |
| `stress.long.payment_arrives` | -2 | **-2** | -4, -3, -2, -1.5, -1 | 5/13 | 12/23 | 0.887 |
| `stress.long.book_milestone` | -8 | **-4** (moved) | -16, -12, -8, -6, -4 | 5/13 | 12/23 | 0.883 |
| `stress.long.her_good_week` | -3 | **-3** | -6, -4.5, -3, -2, -1.5 | 5/13 | 12/23 | 0.883 |
| `stress.long.calm_day` | -1 | **-1** | -2, -1.5, -1, -0.5 | 5/13 | 12/23 | 0.883 |
| `stress.long.relief_evening` | -3 | **-3** | -6, -4.5, -3, -1.5 | 5/13 | 12/23 | 0.883 |
| `support.she_notices.long_relief` | 12 | **18** (moved) | 6, 9, 12, 18, 24 | 5/13 | 12/23 | 0.881 |
| `support.she_notices.short_relief` | 10 | **10** | 5, 10, 15, 20 | 5/13 | 12/23 | 0.881 |
| `support.creature_comforts.long_relief` | 8 | **6** (moved) | 4, 6, 8, 12, 16 | 5/13 | 12/23 | 0.869 |
| `support.creature_comforts.short_relief` | 5 | **5** | 2.5, 5, 7.5, 10 | 5/13 | 12/23 | 0.869 |
| `strain.tiers.0.tense_chance` | 0.25 | **0.25** | 0.15, 0.25, 0.35, 0.5 | 5/13 | 12/23 | 0.869 |
| `strain.tiers.1.tense_chance` | 0.4 | **0.4** | 0.25, 0.4, 0.55, 0.7 | 5/13 | 12/23 | 0.869 |
| `strain.tiers.0.pet_extra_hours` | 0.25 | **0.25** | 0.125, 0.25, 0.5 | 5/13 | 12/23 | 0.869 |
| `strain.tiers.1.pet_extra_hours` | 0.5 | **0.5** | 0.25, 0.5, 0.75, 1 | 5/13 | 12/23 | 0.869 |

<details><summary>Cash search, cycle 1</summary>

| Start cash | Imp. careful parents (<=8%) | Imp. careful best (35-45%) | Imp. careful good+ (70-80%) | Imp. careful low d28-35 (>=60%) | Ideal careful parents (<=2%) | Book-heavy best (45-55%) | Book-heavy good (<=2%) | Book-heavy parents/poor (15-30%) | Grinder parents (<=5%) | Careless parents/poor (>=60%) | Met | Distance |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 800 | 2% | 40% | 78% | 70% | 1% | 9% | 0% | 70% | 48% | 94% | 11/15 | 1.514 |
| 900 | 1% | 43% | 80% | 63% | 1% | 15% | 0% | 59% | 29% | 91% | 11/15 | 1.132 |
| 1,000 | 0% | 45% | 81% | 64% | 0% | 21% | 0% | 49% | 16% | 88% | 10/15 | 0.818 |
| 1,100 | 0% | 45% | 82% | 65% | 0% | 28% | 0% | 39% | 8% | 86% | 10/15 | 0.536 |
| 1,200 | 0% | 45% | 82% | 65% | 0% | 35% | 0% | 32% | 4% | 82% | 10/15 | 0.353 |
| 1,300 | 0% | 45% | 82% | 64% | 0% | 44% | 0% | 26% | 2% | 77% | 11/15 | 0.217 |
| 1,400 **(chosen)** | 0% | 47% | 83% | 62% | 0% | 53% | 0% | 19% | 1% | 71% | 12/15 | 0.204 |
| 1,500 | 0% | 47% | 83% | 63% | 0% | 61% | 0% | 14% | 0% | 66% | 10/15 | 0.233 |
| 1,600 | 0% | 47% | 84% | 63% | 0% | 69% | 0% | 10% | 0% | 60% | 9/15 | 0.323 |
| 1,700 | 0% | 47% | 83% | 62% | 0% | 76% | 0% | 7% | 0% | 52% | 9/15 | 0.440 |
| 1,800 | 0% | 48% | 84% | 62% | 0% | 81% | 0% | 5% | 0% | 46% | 10/15 | 0.568 |
| 1,900 | 0% | 48% | 84% | 62% | 0% | 86% | 0% | 3% | 0% | 38% | 10/15 | 0.721 |
| 2,000 | 0% | 48% | 84% | 61% | 0% | 91% | 0% | 2% | 0% | 32% | 10/15 | 0.828 |
| 2,100 | 0% | 48% | 84% | 60% | 0% | 93% | 0% | 1% | 0% | 26% | 9/15 | 0.924 |
| 2,200 | 0% | 48% | 84% | 58% | 0% | 95% | 0% | 1% | 0% | 22% | 8/15 | 1.025 |
| 2,300 | 0% | 48% | 84% | 55% | 0% | 97% | 0% | 1% | 0% | 17% | 8/15 | 1.167 |
| 2,400 | 0% | 48% | 84% | 53% | 0% | 98% | 0% | 0% | 0% | 13% | 8/15 | 1.296 |

</details>

### Cycle 2: stress pass at $1,400, then cash → $1,400

Stress parameters moved in this pass: `share`, `calm_day`, `short_relief`, `long_relief`, `short_relief`.

| Parameter | Before | Chosen | Values tried | §7.6 met | §7.6 + endings met | Distance |
|---|---|---|---|---|---|---|
| `week5.urgent_commission.words` | 6000 | **6000** | 3000, 4000, 5000, 6000 | 5/13 | 12/23 | 0.869 |
| `week5.illness.extra_care_hours` | 3 | **3** | 1, 1.5, 2, 2.5, 3 | 5/13 | 12/23 | 0.869 |
| `week5.illness.broken_night_hours` | 4 | **4** | 1, 2, 3, 4 | 5/13 | 12/23 | 0.869 |
| `stress.short.busy_day_threshold` | 11 | **11** | 11, 12, 13, 14, 15 | 5/13 | 12/23 | 0.869 |
| `stress.short.busy_day_hour` | 2 | **2** | 0.5, 1, 1.5, 2 | 5/13 | 12/23 | 0.869 |
| `stress.conversion.threshold` | 70 | **70** | 45, 50, 55, 60, 70 | 5/13 | 12/23 | 0.869 |
| `stress.conversion.share` | 0.15 | **0.35** (moved) | 0.15, 0.25, 0.35, 0.5 | 5/13 | 12/23 | 0.862 |
| `stress.conversion.daily_cap` | 2 | **2** | 2, 3, 4, 6, 8 | 5/13 | 12/23 | 0.862 |
| `stress.short.sleep_recovery_full` | 0.15 | **0.15** | 0.15, 0.2, 0.3, 0.4, 0.5 | 5/13 | 12/23 | 0.862 |
| `stress.short.sleep_recovery_short` | 0.2 | **0.2** | 0.1, 0.15, 0.2, 0.25, 0.3 | 5/13 | 12/23 | 0.862 |
| `stress.short.exhausted_sleep_extra` | 0.2 | **0.2** | 0.075, 0.1, 0.15, 0.2, 0.3 | 5/13 | 12/23 | 0.862 |
| `stress.long.runway_low` | 1 | **1** | 0.5, 1, 1.5, 2 | 5/13 | 12/23 | 0.862 |
| `stress.long.runway_very_low` | 4 | **4** | 1, 2, 3, 4 | 5/13 | 12/23 | 0.862 |
| `stress.long.rent_due` | 4 | **4** | 1, 2, 3, 4 | 5/13 | 12/23 | 0.862 |
| `stress.long.her_crunch_day` | 1 | **1** | 0.5, 1, 1.5, 2 | 5/13 | 12/23 | 0.862 |
| `stress.long.payment_arrives` | -2 | **-2** | -4, -3, -2, -1.5, -1 | 5/13 | 12/23 | 0.862 |
| `stress.long.book_milestone` | -4 | **-4** | -16, -12, -8, -6, -4 | 5/13 | 12/23 | 0.862 |
| `stress.long.her_good_week` | -3 | **-3** | -6, -4.5, -3, -2, -1.5 | 5/13 | 12/23 | 0.862 |
| `stress.long.calm_day` | -1 | **-0.5** (moved) | -2, -1.5, -1, -0.5 | 5/13 | 12/23 | 0.842 |
| `stress.long.relief_evening` | -3 | **-3** | -6, -4.5, -3, -1.5 | 5/13 | 12/23 | 0.842 |
| `support.she_notices.long_relief` | 18 | **18** | 6, 9, 12, 18, 24 | 5/13 | 12/23 | 0.842 |
| `support.she_notices.short_relief` | 10 | **20** (moved) | 5, 10, 15, 20 | 5/13 | 12/23 | 0.837 |
| `support.creature_comforts.long_relief` | 6 | **12** (moved) | 4, 6, 8, 12, 16 | 5/13 | 12/23 | 0.836 |
| `support.creature_comforts.short_relief` | 5 | **2.5** (moved) | 2.5, 5, 7.5, 10 | 5/13 | 12/23 | 0.833 |
| `strain.tiers.0.tense_chance` | 0.25 | **0.25** | 0.15, 0.25, 0.35, 0.5 | 5/13 | 12/23 | 0.833 |
| `strain.tiers.1.tense_chance` | 0.4 | **0.4** | 0.25, 0.4, 0.55, 0.7 | 5/13 | 12/23 | 0.833 |
| `strain.tiers.0.pet_extra_hours` | 0.25 | **0.25** | 0.125, 0.25, 0.5 | 5/13 | 12/23 | 0.833 |
| `strain.tiers.1.pet_extra_hours` | 0.5 | **0.5** | 0.25, 0.5, 0.75, 1 | 5/13 | 12/23 | 0.833 |

<details><summary>Cash search, cycle 2</summary>

| Start cash | Imp. careful parents (<=8%) | Imp. careful best (35-45%) | Imp. careful good+ (70-80%) | Imp. careful low d28-35 (>=60%) | Ideal careful parents (<=2%) | Book-heavy best (45-55%) | Book-heavy good (<=2%) | Book-heavy parents/poor (15-30%) | Grinder parents (<=5%) | Careless parents/poor (>=60%) | Met | Distance |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 800 | 1% | 40% | 78% | 70% | 1% | 9% | 0% | 70% | 41% | 95% | 11/15 | 1.448 |
| 900 | 1% | 43% | 79% | 63% | 1% | 15% | 0% | 59% | 24% | 93% | 11/15 | 1.080 |
| 1,000 | 0% | 45% | 82% | 65% | 0% | 21% | 0% | 49% | 12% | 90% | 9/15 | 0.790 |
| 1,100 | 0% | 45% | 82% | 65% | 0% | 28% | 0% | 39% | 6% | 88% | 10/15 | 0.521 |
| 1,200 | 0% | 45% | 82% | 65% | 0% | 35% | 0% | 32% | 3% | 84% | 10/15 | 0.353 |
| 1,300 | 0% | 45% | 82% | 64% | 0% | 44% | 0% | 26% | 2% | 79% | 11/15 | 0.216 |
| 1,400 **(chosen)** | 0% | 47% | 83% | 62% | 0% | 53% | 0% | 19% | 1% | 74% | 12/15 | 0.204 |
| 1,500 | 0% | 47% | 83% | 63% | 0% | 61% | 0% | 14% | 1% | 69% | 10/15 | 0.232 |
| 1,600 | 0% | 47% | 84% | 63% | 0% | 69% | 0% | 10% | 0% | 62% | 10/15 | 0.318 |
| 1,700 | 0% | 47% | 83% | 62% | 0% | 76% | 0% | 7% | 0% | 55% | 9/15 | 0.412 |
| 1,800 | 0% | 48% | 84% | 62% | 0% | 81% | 0% | 5% | 0% | 49% | 10/15 | 0.530 |
| 1,900 | 0% | 48% | 84% | 62% | 0% | 86% | 0% | 3% | 0% | 41% | 10/15 | 0.684 |
| 2,000 | 0% | 47% | 84% | 61% | 0% | 91% | 0% | 2% | 0% | 36% | 10/15 | 0.794 |
| 2,100 | 0% | 48% | 84% | 60% | 0% | 93% | 0% | 1% | 0% | 29% | 9/15 | 0.892 |
| 2,200 | 0% | 48% | 84% | 58% | 0% | 95% | 0% | 1% | 0% | 25% | 8/15 | 0.991 |
| 2,300 | 0% | 48% | 84% | 55% | 0% | 97% | 0% | 1% | 0% | 19% | 8/15 | 1.149 |
| 2,400 | 0% | 48% | 84% | 53% | 0% | 98% | 0% | 0% | 0% | 15% | 8/15 | 1.282 |

</details>

**Reading the cycles.**
- **Cycle 1 moved 16 numbers; cycle 2 moved 5, by small score gains** (0.869 → 0.833 in total distance). The cash
  stayed at $1,400 in both, so the second cycle repeated a previous cash value and the loop stopped (§10.3). The
  tie-break had one value to choose from.
- **12 values sit at a guardrail edge.** These are the commission words 6,000, illness care 3 h, the broken night 4 h,
  the busy-day S 2 per hour, conversion cap 2, the full-night recovery 0.15, runway-very-low and rent-due +4 L, the
  book milestone −4, the calm day −0.5, she-notices S −20 and creature-comfort S −2.5. As in round 4, the search adds load wherever it
  can, because the L-arc rows are far from their bands. It stops where the ending rows start to suffer.
- **The new ending rows in the score stop the round-4 problem** (week-5 sizes that broke the endings). Illness care
  at 3 h costs imperfect careful little now (±25% moves its best by ≤ 2 points), because it never drops care on ill
  days (v0.6).
- **The support sizes moved up** (she: −18 L / −20 S, the creature: −12 L), but only grinder runs fire them often, so
  the score barely changes with them.

### H (starting cash $1,400); target: imperfect careful finishes ~40–50% (aim 45%)

| H (hours) | Imp. careful finishes | Imp. careful near-finished | Imp. careful best | Imp. careful good+ | Ideal careful finishes | Book-heavy finishes | Book-heavy best |
|---|---|---|---|---|---|---|---|
| 50 | 75% | 17% | 68% | 83% | 90% | 100% | 55% |
| 52.5 | 69% | 19% | 64% | 84% | 85% | 100% | 55% |
| 55 | 59% | 25% | 55% | 83% | 76% | 100% | 54% |
| 57.5 **(chosen)** | 50% | 30% | 47% | 83% | 66% | 100% | 53% |
| 60 | 39% | 36% | 38% | 83% | 56% | 100% | 53% |
| 62.5 | 30% | 39% | 30% | 83% | 46% | 100% | 53% |
| 65 | 21% | 41% | 21% | 83% | 34% | 100% | 53% |
| 67.5 | 12% | 42% | 11% | 83% | 21% | 100% | 53% |
| 70 | 6% | 39% | 6% | 83% | 11% | 100% | 53% |
| 72.5 | 2% | 34% | 2% | 83% | 5% | 100% | 51% |
| 75 | 1% | 29% | 1% | 83% | 2% | 100% | 50% |
| 77.5 | 0% | 23% | 0% | 83% | 0% | 100% | 48% |
| 80 | 0% | 15% | 0% | 83% | 0% | 100% | 46% |

### Starting cash, re-check (H = 57.5)

| Start cash | Imp. careful parents (<=8%) | Imp. careful best (35-45%) | Imp. careful good+ (70-80%) | Imp. careful low d28-35 (>=60%) | Ideal careful parents (<=2%) | Book-heavy best (45-55%) | Book-heavy good (<=2%) | Book-heavy parents/poor (15-30%) | Grinder parents (<=5%) | Careless parents/poor (>=60%) | Met | Distance |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 800 | 1% | 40% | 78% | 70% | 1% | 9% | 0% | 70% | 41% | 95% | 11/15 | 1.448 |
| 900 | 1% | 43% | 79% | 63% | 1% | 15% | 0% | 59% | 24% | 93% | 11/15 | 1.080 |
| 1,000 | 0% | 45% | 82% | 65% | 0% | 21% | 0% | 49% | 12% | 90% | 9/15 | 0.790 |
| 1,100 | 0% | 45% | 82% | 65% | 0% | 28% | 0% | 39% | 6% | 88% | 10/15 | 0.521 |
| 1,200 | 0% | 45% | 82% | 65% | 0% | 35% | 0% | 32% | 3% | 84% | 10/15 | 0.353 |
| 1,300 | 0% | 45% | 82% | 64% | 0% | 44% | 0% | 26% | 2% | 79% | 11/15 | 0.216 |
| 1,400 **(chosen)** | 0% | 47% | 83% | 62% | 0% | 53% | 0% | 19% | 1% | 74% | 12/15 | 0.204 |
| 1,500 | 0% | 47% | 83% | 63% | 0% | 61% | 0% | 14% | 1% | 69% | 10/15 | 0.232 |
| 1,600 | 0% | 47% | 84% | 63% | 0% | 69% | 0% | 10% | 0% | 62% | 10/15 | 0.318 |
| 1,700 | 0% | 47% | 83% | 62% | 0% | 76% | 0% | 7% | 0% | 55% | 9/15 | 0.412 |
| 1,800 | 0% | 48% | 84% | 62% | 0% | 81% | 0% | 5% | 0% | 49% | 10/15 | 0.530 |
| 1,900 | 0% | 48% | 84% | 62% | 0% | 86% | 0% | 3% | 0% | 41% | 10/15 | 0.684 |
| 2,000 | 0% | 47% | 84% | 61% | 0% | 91% | 0% | 2% | 0% | 36% | 10/15 | 0.794 |
| 2,100 | 0% | 48% | 84% | 60% | 0% | 93% | 0% | 1% | 0% | 29% | 9/15 | 0.892 |
| 2,200 | 0% | 48% | 84% | 58% | 0% | 95% | 0% | 1% | 0% | 25% | 8/15 | 0.991 |
| 2,300 | 0% | 48% | 84% | 55% | 0% | 97% | 0% | 1% | 0% | 19% | 8/15 | 1.149 |
| 2,400 | 0% | 48% | 84% | 53% | 0% | 98% | 0% | 0% | 0% | 15% | 8/15 | 1.282 |

### CAT-tool price; target: imperfect careful picks it 40–60% of the time when offered

| Price/week | Imp. careful pick rate |
|---|---|
| $30 | 78% |
| $35 | 71% |
| $40 | 66% |
| $45 | 60% |
| $50 **(chosen)** | 50% |
| $55 | 35% |
| $60 | 31% |
| $65 | 26% |
| $70 | 16% |
| $75 | 5% |
| $80 | 0% |
| $85 | 0% |
| $90 | 0% |
| $95 | 0% |
| $100 | 0% |

### All searched values: spec, guardrail, tuned, and round 4

Bold = moved by the round-5 tuning. Round 4's tuned values are for comparison only (v0.6 restarts from the spec values). New in v0.6, so no round-4 value: exhausted sleep, the relief evening, the support sizes.

| Config key | Start of search (v0.6 spec) | Guardrail | Tuned (round 5) | Round 4 tuned |
|---|---|---|---|---|
| `week5.urgent_commission.words` | 4000 | 3000 to 6000 | **6000** | 6000 |
| `week5.illness.extra_care_hours` | 2 | 1 to 3 | **3** | 3 |
| `week5.illness.broken_night_hours` | 2 | 1 to 4 | **4** | 4 |
| `stress.short.busy_day_threshold` | 13 | 6.5 to 26 | **11** | 14 |
| `stress.short.busy_day_hour` | 1 | 0.5 to 2 | **2** | 4 |
| `stress.conversion.threshold` | 60 | 30 to 120 | **70** | 45 |
| `stress.conversion.share` | 0.25 | 0.125 to 0.5 | **0.35** | 0.5 |
| `stress.conversion.daily_cap` | 4 | 2 to 8 | **2** | 1 |
| `stress.short.sleep_recovery_full` | 0.3 | 0.15 to 0.6 | **0.15** | 0.15 |
| `stress.short.sleep_recovery_short` | 0.15 | 0.075 to 0.3 | **0.2** | 0.2 |
| `stress.short.exhausted_sleep_extra` | 0.15 | 0.075 to 0.3 | **0.2** | - |
| `stress.long.runway_low` | 1 | 0.5 to 2 | 1 | 3 |
| `stress.long.runway_very_low` | 2 | 1 to 4 | **4** | 4 |
| `stress.long.rent_due` | 2 | 1 to 4 | **4** | 8 |
| `stress.long.her_crunch_day` | 1 | 0.5 to 2 | 1 | 3 |
| `stress.long.payment_arrives` | -2 | -4 to -1 | -2 | -2 |
| `stress.long.book_milestone` | -8 | -16 to -4 | **-4** | -2 |
| `stress.long.her_good_week` | -3 | -6 to -1.5 | -3 | 0 |
| `stress.long.calm_day` | -1 | -2 to -0.5 | **-0.5** | -1 |
| `stress.long.relief_evening` | -3 | -6 to -1.5 | -3 | - |
| `support.she_notices.long_relief` | 12 | 6 to 24 | **18** | - |
| `support.she_notices.short_relief` | 10 | 5 to 20 | **20** | - |
| `support.creature_comforts.long_relief` | 8 | 4 to 16 | **12** | - |
| `support.creature_comforts.short_relief` | 5 | 2.5 to 10 | **2.5** | - |
| `strain.tiers.0.tense_chance` | 0.25 | 0.125 to 0.5 | 0.25 | 0.45 |
| `strain.tiers.1.tense_chance` | 0.4 | 0.2 to 0.8 | 0.4 | 0.6 |
| `strain.tiers.0.pet_extra_hours` | 0.25 | 0.125 to 0.5 | 0.25 | 0.5 |
| `strain.tiers.1.pet_extra_hours` | 0.5 | 0.25 to 1 | 0.5 | 1.25 |
| `start.cash` | 1400 | - | 1400 | 1400 |
| `book.remaining_hours` | 57.5 | - | 57.5 | 57.5 |
| `effects.pool.cat_tool.price_per_week` | 55 | - | **50** | 55 |

- **Starting cash $1,400** meets 12 of 15 cash rows, the most of any value. Book-heavy's best ending is the balance:
  53% at $1,400, 61% at $1,500 (band 45–55%).
- **H = 57.5 h** gives imperfect careful a 49% book finish (target 40–50%). Ideal careful finishes in 66%.
- **CAT tool $50** gives a 50% pick rate (target 40–60%; $55 gave 35%).

## 2. Endings and money tiers

Tier shares of all runs; goal rates over all runs (a parents' run is measured up to its last day). "Most missed" counts runs that did not end with the parents. *Greedy-optimal is search-based and reads the run's future offers.

### With effects, story job declinable (main)

| Policy | Best | Good | Mixed | Hard | Parents | Good or better | Goal: pet | Goal: relationship | Goal: book | Goal: stress | Goal: finances | Most missed goal (share of all runs) | Book near-finished |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 47% | 36% | 14% | 2% | 0% | 83% | 93% | 88% | 49% | 100% | 100% | book (51%) | 30% |
| Ideal careful | 66% | 33% | 1% | 0% | 0% | 99% | 100% | 100% | 67% | 100% | 99% | book (33%) | 27% |
| Book-heavy | 53% | 0% | 43% | 0% | 4% | 53% | 100% | 100% | 100% | 100% | 53% | finances (43%) | 0% |
| Grinder | 0% | 0% | 0% | 99% | 1% | 0% | 0% | 0% | 0% | 6% | 96% | book (99%) | 0% |
| Careless | 0% | 0% | 0% | 45% | 55% | 0% | 0% | 0% | 0% | 6% | 9% | book (45%) | 0% |
| Greedy-optimal* | 0% | 0% | 0% | 99% | 1% | 0% | 0% | 0% | 0% | 0% | 98% | book (99%) | 0% |

Money tiers (with effects, story job declinable): good = no debt and end value ≥ $750; okay = no debt, less; poor = a loan or deferred rent still open on day 42.

| Policy | Money: good | Money: okay | Money: poor | Money: parents | Parents or poor | Loan taken | Loan after day 35 | Loan open on day 42 |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 100% | 0% | 0% | 0% | 0% | 1% | 1% | 0% |
| Ideal careful | 99% | 0% | 0% | 0% | 0% | 1% | 1% | 0% |
| Book-heavy | 53% | 28% | 16% | 4% | 19% | 23% | 23% | 16% |
| Grinder | 96% | 2% | 1% | 1% | 2% | 3% | 3% | 1% |
| Careless | 9% | 17% | 19% | 55% | 74% | 77% | 72% | 19% |
| Greedy-optimal* | 98% | 0% | 0% | 1% | 2% | 3% | 2% | 0% |

### With effects, story job always taken

| Policy | Best | Good | Mixed | Hard | Parents | Good or better | Goal: pet | Goal: relationship | Goal: book | Goal: stress | Goal: finances | Most missed goal (share of all runs) | Book near-finished |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 41% | 40% | 16% | 3% | 0% | 81% | 92% | 86% | 43% | 100% | 100% | book (57%) | 32% |
| Ideal careful | 59% | 41% | 0% | 0% | 0% | 100% | 100% | 100% | 59% | 100% | 100% | book (41%) | 31% |
| Book-heavy | 55% | 0% | 42% | 0% | 3% | 55% | 100% | 100% | 100% | 100% | 55% | finances (42%) | 0% |
| Grinder | 0% | 0% | 0% | 99% | 1% | 0% | 0% | 0% | 0% | 6% | 96% | book (99%) | 0% |
| Careless | 0% | 0% | 0% | 46% | 54% | 0% | 0% | 0% | 0% | 5% | 9% | book (46%) | 0% |
| Greedy-optimal* | 0% | 0% | 0% | 99% | 1% | 0% | 0% | 0% | 0% | 0% | 98% | book (99%) | 0% |

Money tiers (with effects, story job always taken): good = no debt and end value ≥ $750; okay = no debt, less; poor = a loan or deferred rent still open on day 42.

| Policy | Money: good | Money: okay | Money: poor | Money: parents | Parents or poor | Loan taken | Loan after day 35 | Loan open on day 42 |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 100% | 0% | 0% | 0% | 0% | 1% | 1% | 0% |
| Ideal careful | 100% | 0% | 0% | 0% | 0% | 1% | 1% | 0% |
| Book-heavy | 55% | 27% | 15% | 3% | 18% | 22% | 22% | 15% |
| Grinder | 96% | 2% | 1% | 1% | 2% | 3% | 3% | 1% |
| Careless | 9% | 17% | 20% | 54% | 74% | 78% | 72% | 20% |
| Greedy-optimal* | 98% | 0% | 0% | 1% | 1% | 3% | 2% | 0% |

- **Imperfect careful** is above its bands: best 47%, good or better 83%. Two v0.6 changes help it: it no longer
  drops illness care (pet goal 70% → 93%), and stress never costs it the stress goal.
- **Ideal careful** reaches good or better in 99% of runs. It misses only the book (33%).
- **Book-heavy** is at 53% best (band 45–55%). It loses finances (43%) and almost never stress (0.2%). Round 4's
  stress cost for writing (57% stress goal) is gone.
- **Grinder and greedy-optimal** end "hard" in 99% of runs, with money good in 96–98%, as designed.
- **Careless** ends with the parents in 55% of runs (round 4: 62%).

## 3. Stress (two layers)

S = short-term, L = long-term, T = min(100, S + L), all at the end of the day before the night's sleep. "Peak T d29-35" = each run's highest T in the convergence week; the table shows the median over runs. "Conversion days" = days on which S above the threshold moved into L.

![Stress over time](charts/stress_over_time_round5.png)

### Per policy (with effects, story job declinable)

| Policy | Average T | Peak T d29-35 (median) | L on day 42 (median) | L >= 40 on day 42 | Days T > 70 | Days at T = 100 (median) | Avg T d36-42 | Conversion days | Conversion-cap days | S moved into L | Illness days | Stress goal met |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 12.4 | 48 | 0 | 0% | 0.1 | 0 | 5 | 0.0 | 0.0 | 0.0 | 0.00 | 100% |
| Ideal careful | 11.2 | 47 | 0 | 0% | 0.0 | 0 | 3 | 0.0 | 0.0 | 0.0 | 0.00 | 100% |
| Book-heavy | 8.6 | 40 | 2 | 0% | 0.0 | 0 | 7 | 0.0 | 0.0 | 0.0 | 0.00 | 100% |
| Grinder | 72.1 | 100 | 63 | 77% | 22.1 | 10 | 87 | 4.3 | 4.0 | 6.6 | 1.97 | 6% |
| Careless | 40.1 | 85 | 81 | 95% | 6.9 | 0 | 78 | 0.0 | 0.0 | 0.0 | 0.36 | 6% |

### §7.6 stress targets: 5/13 met

Not a target: imperfect careful's average T is **12.4** (§7.6 expects about 18–28). The trap check is in §8 (it needs the rescue runs).

| Policy | Target | Result | Met |
|---|---|---|---|
| Imperfect careful | L arc: median L on day 14 12-20 (settling in) | 1.5 | **no** |
| Imperfect careful | L arc: median L on day 21 8-16 (the good day) | 0.0 | **no** |
| Imperfect careful | L arc: median peak T in days 29-35 55-75 | 47.6 | **no** |
| Imperfect careful | L arc: median L on day 42 12-28 | 0.0 | **no** |
| Imperfect careful | S above 30 on >= 3 days of week 5 in >= 60% of runs | 60.9% | yes |
| Imperfect careful | Misses the stress goal in 10-15% of runs | 0.1% | **no** |
| Ideal careful | Meets the stress goal in >= 90% of runs | 100.0% | yes |
| Ideal careful | Median peak T in days 29-35 50-70 | 46.7 | **no** |
| Book-heavy | Meets the stress goal in >= 60% of runs | 99.8% | yes |
| Grinder | Average T 60-85 | 72.1 | yes |
| Grinder | L >= 40 on day 42 in >= 80% of runs | 77.2% | **no** |
| Grinder | Fails the stress goal in >= 80% of runs | 93.6% | yes |
| Grinder | Median days at T = 100 <= 5 (no plateau) | 10 days | **no** |

### What moves L: events per run

Situation drivers (runway, rent due, crunch, loan open, pet deficit, sustained S, calm days) are not events and are not in this table.

| L event (sum per run, mean) | Imperfect careful | Ideal careful | Book-heavy | Grinder | Careless |
|---|---|---|---|---|---|
| book_milestone | -9.8 | -10.7 | -12.0 | +0.0 | -0.5 |
| brunch | -0.8 | -0.8 | -1.1 | +0.0 | -0.6 |
| her_deadline_missed | +1.1 | +0.0 | +0.0 | +0.0 | +2.6 |
| her_good_week | -15.1 | -16.1 | -17.9 | -1.9 | -4.1 |
| her_week_missed | +5.8 | +3.9 | +0.0 | +32.1 | +25.1 |
| loan_repaid | -0.1 | -0.1 | -0.4 | -0.1 | -0.5 |
| payment | -35.7 | -36.2 | -29.7 | -45.4 | -27.9 |
| payment_late | +8.0 | +8.2 | +6.2 | +10.9 | +5.9 |
| pe_switch | +5.0 | +5.0 | +5.0 | +5.0 | +5.0 |
| pet_bill_paid | -4.0 | -4.0 | -4.0 | -4.0 | -4.0 |
| pet_event_start | +8.0 | +8.0 | +8.0 | +8.0 | +8.0 |
| relief_evening | -2.1 | -3.0 | -3.0 | -3.0 | -1.1 |
| rent_paid | -5.0 | -5.0 | -5.0 | -5.0 | -5.0 |
| skip | -6.9 | -7.1 | -7.9 | -15.9 | +0.0 |
| support_creature | -0.6 | -0.6 | -0.2 | -7.2 | -0.0 |
| support_she | -1.0 | -0.8 | -0.3 | -13.4 | -0.4 |
| tense_evening | +0.0 | +0.0 | +0.0 | +1.6 | +0.6 |
| urgent_declined | +1.4 | +1.4 | +2.1 | +2.0 | +1.2 |

### S events: sum per run

Borrowing's +10 S is applied directly and not listed.

| S event (sum per run, mean) | Imperfect careful | Ideal careful | Book-heavy | Grinder | Careless |
|---|---|---|---|---|---|
| payment_late | +8.0 | +8.2 | +6.2 | +10.9 | +5.9 |
| pet_ill | +6.0 | +6.0 | +6.0 | +6.0 | +6.0 |
| support_creature | -0.1 | -0.1 | -0.0 | -1.5 | -0.0 |
| support_she | -1.1 | -0.9 | -0.3 | -14.9 | -0.4 |
| tense_evening | +0.0 | +0.0 | +0.0 | +4.9 | +1.9 |

- **Careful players are calm most of the game.** Their average T is 11–12 (§7.6 expects ~18–28). Outside days 30–33,
  S is near 0, and L is near 0 from day 14 on. The week-5 peak (47–48) is all S: the illness, the broken night and
  the commission.
- **The grinder** averages T 72, ends with L ≥ 40 in 77% of runs (target ≥ 80%) and spends 10 days at T = 100
  (target ≤ 5). Within the guardrails these two rows pull against each other: more L load lengthens the plateau.
- **Conversion never happens for careful players.** At the tuned threshold of 70, their S doesn't get there.
- **What moves L for imperfect careful:** payments −36, her good weeks −15, book milestones −10 and skips −7 on the
  relief side, against late payments +8, the illness start +8, missed weeks +6 and the PE switch +5. The situation
  loads (runway, rent due) are small for players who keep cash.

## 4. The L arc, support events and the early warning (v0.6)

v0.6 starts L at 25 (just moved, money tight, the creature new). The design arc (§7.6): L eases through weeks 1–3, peaks with T in week 5 and resolves in week 6. The chart shows L at the end of each day (median, 10th–90th percentile); dark bars on the imperfect-careful panel are the §7.6 checkpoints.

![L over time](charts/long_arc_round5.png)

### L at the end of selected days: median (10th–90th percentile)

| Policy | d1 | d7 | d14 | d21 | d28 | d35 | d42 | Peak T d29-35 (median) |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 24 (24–24) | 14 (10–18) | 2 (0–11) | 0 (0–2) | 0 (0–3) | 6 (0–14) | 0 (0–3) | 48 |
| Ideal careful | 24 (24–24) | 14 (10–18) | 0 (0–8) | 0 (0–0) | 0 (0–1) | 3 (0–10) | 0 (0–0) | 47 |
| Book-heavy | 24 (24–24) | 13 (10–16) | 0 (0–4) | 0 (0–0) | 0 (0–6) | 0 (0–16) | 2 (0–22) | 40 |
| Grinder | 26 (26–26) | 6 (0–32) | 15 (2–39) | 24 (5–53) | 36 (10–69) | 53 (23–95) | 62 (27–100) | 100 |
| Careless | 24 (24–26) | 24 (16–28) | 22 (12–33) | 22 (10–36) | 30 (15–46) | 62 (38–90) | 75 (41–100) | 85 |

### The arc checkpoints (imperfect careful, §7.6)

| Policy | Target | Result | Met |
|---|---|---|---|
| Imperfect careful | L arc: median L on day 14 12-20 (settling in) | 1.5 | **no** |
| Imperfect careful | L arc: median L on day 21 8-16 (the good day) | 0.0 | **no** |
| Imperfect careful | L arc: median peak T in days 29-35 55-75 | 47.6 | **no** |
| Imperfect careful | L arc: median L on day 42 12-28 | 0.0 | **no** |

### Support events and the early warning (§7.9)

Share of runs in which each fires (median day). "Warning answered" = the policy planned the lighter day (ideal careful always, imperfect careful half the time, the others never). The last two columns split the runs that enter L ≥ 40 before day 36 by whether a support event had fired by the entry day, and give the share that leaves L ≥ 40 within 7 days (observational, not a controlled test; the controlled on/off test is the next table).

| Policy | She notices | The creature comforts him | Early warning | Warning answered | L ≥ 40 recovery: support fired | ...no support yet |
|---|---|---|---|---|---|---|
| Imperfect careful | 5% (d32) | 5% (d32) | 3% (d35) | 1% | 100% (n = 2) | 100% (n = 2) |
| Ideal careful | 5% (d32) | 5% (d32) | 1% (d35) | 1% | - (n = 0) | - (n = 0) |
| Book-heavy | 2% (d40) | 2% (d40) | 8% (d39) | 0% | 100% (n = 3) | - (n = 0) |
| Grinder | 74% (d4) | 60% (d4) | 93% (d14) | 0% | 20% (n = 935) | 19% (n = 410) |
| Careless | 2% (d30) | 0% (d14) | 98% (d28) | 0% | 86% (n = 21) | 11% (n = 1736) |

### Recovery from L ≥ 40 with support and the warning on and off (controlled re-runs)

Same seeds (those entering L ≥ 40 before day 36 in the plain runs), re-run with the support events off, then with the early warning off. Each cell: recovered within 7 days / good-or-better ending.

| Policy | Seeds | Both on (plain) | Support off | Warning off |
|---|---|---|---|---|
| Grinder | 1000 | 19% / 0% | 14% / 0% | 19% / 0% |
| Careless | 1000 | 10% / 0% | 10% / 0% | 10% / 0% |

- **The arc's shape is right for the first week only.** L eases from 25 to 14 by day 7 (the design's settling in).
  Then it keeps falling to 0 by day 14–21, where §7.6 wants 12–20 and 8–16.
- **Week 5 adds S, not L.** The careful players' L on day 35 is 3–6, and the day-42 median is 0 (target 12–28). The
  convergence week resolves before week 6 begins.
- **The grinder and careless have the opposite arc:** L climbs from week 2 (grinder) or week 4 (careless) and ends
  at 62 and 81.
- **Support events fire where L is high:** in 74% of grinder runs ("she notices", median day 4, on T > 70) and in
  2–5% of the others. The creature's comfort needs at most 2 weighted pet-deficit days so far, so careless rarely
  earns it.
- **The early warning** (L > 30) fires in 93% of grinder and 98% of careless runs, which never answer it (by design).
  It fires in 3% of imperfect careful runs (median day 35), so its response can't be measured on that policy.
- **On/off test (same seeds):** switching the support events off lowers the grinder's 7-day recovery from L ≥ 40
  from 19% to 14%. Switching the warning off changes nothing for the grinder and careless (they don't answer it).

## 5. Week 5: the convergence week

### The fixed events: met / refused / missed (share of all runs)

The urgent commission is "met" when it is delivered by the end of day 32 and "missed" when it is late or never delivered. The illness care is "missed" if any day of 30–33 is a pet-care deficit day. Her deadline evening is "missed" when he spends less than 2 h with her that evening. A run that ended with the parents before the event counts in none of the three. v0.6: illness care is 2 h a day and imperfect careful never drops it; the day-33 relief evening (−3 L) follows a met deadline evening; the day-26 rent reminder is story only (no mechanic).

| Policy | Client C's urgent commission (met / refused / missed) | The creature's illness care (days 30-33) (met / refused / missed) | Her deadline evening (day 32) (met / refused / missed) |
|---|---|---|---|
| Imperfect careful | 55% / 36% / 9% | 100% / 0% / 0% | 71% / 0% / 29% |
| Ideal careful | 57% / 34% / 8% | 100% / 0% / 0% | 100% / 0% / 0% |
| Book-heavy | 39% / 53% / 7% | 100% / 0% / 0% | 100% / 0% / 0% |
| Grinder | 24% / 49% / 27% | 12% / 0% / 88% | 100% / 0% / 0% |
| Careless | 0% / 30% / 70% | 16% / 0% / 84% | 35% / 0% / 65% |
| Greedy-optimal* | 63% / 15% / 22% | 0% / 0% / 100% | 0% / 0% / 100% |

### Declinable vs. always taken (client C's urgent commission)

| Policy | Accepts it (declinable) | Best | Good or better | Parents' ending | Stress goal met | Peak T d29-35 (median) |
|---|---|---|---|---|---|---|
| Imperfect careful | 64% | 47% → 36% | 83% → 82% | 0% → 0% | 100% → 100% | 48 → 57 |
| Ideal careful | 66% | 66% → 54% | 99% → 99% | 0% → 0% | 100% → 100% | 47 → 56 |
| Book-heavy | 47% | 53% → 64% | 53% → 64% | 4% → 3% | 100% → 100% | 40 → 44 |
| Grinder | 51% | 0% → 0% | 0% → 0% | 1% → 1% | 6% → 6% | 100 → 100 |
| Careless | 70% | 0% → 0% | 0% → 0% | 55% → 55% | 6% → 6% | 85 → 86 |
| Greedy-optimal* | 85% | 0% → 0% | 0% → 0% | 1% → 1% | 0% → 0% | 100 → 100 |

Target (§10.5): taking it always costs imperfect careful's best ending no more than 5 points (here it costs 11.5 points).

### The day-33 relief evening: share of runs

| Policy | Relief evening (−3 L) |
|---|---|
| Imperfect careful | 71% |
| Ideal careful | 100% |
| Book-heavy | 100% |
| Grinder | 100% |
| Careless | 35% |
| Greedy-optimal* | 0% |

### Short-term stress S on each day of week 5 (median / 90th percentile)

End of day, before the night's sleep. Target (§7.6): imperfect careful has S above 30 on at least 3 days of week 5 in ≥ 60% of runs (last column).

| Policy | d29 | d30 | d31 | d32 | d33 | d34 | d35 | S > 30 on >= 3 days |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 3 / 8 | 36 / 47 | 39 / 57 | 37 / 57 | 27 / 52 | 1 / 34 | 0 / 24 | 61% |
| Ideal careful | 0 / 8 | 35 / 47 | 39 / 57 | 39 / 57 | 28 / 52 | 2 / 35 | 0 / 25 | 61% |
| Book-heavy | 0 / 2 | 30 / 37 | 22 / 39 | 13 / 32 | 1 / 19 | 0 / 0 | 0 / 0 | 14% |
| Grinder | 44 / 61 | 80 / 95 | 77 / 88 | 71 / 81 | 69 / 77 | 51 / 62 | 45 / 56 | 100% |
| Careless | 1 / 12 | 34 / 47 | 37 / 54 | 34 / 52 | 28 / 45 | 14 / 31 | 6 / 24 | 57% |
| Greedy-optimal* | 22 / 52 | 58 / 88 | 59 / 81 | 58 / 75 | 53 / 72 | 40 / 56 | 30 / 47 | 90% |

### Strain on her and the creature (§7.7), per run

"Weeks lost to tense evenings" = relationship weeks that would have been met if tense evenings had counted in full. "Busy days" = days with planned obligations over the busy-day threshold.

| Policy | Tense evenings | ...per week (wk1-6) | Weeks lost to tense evenings | Unsettled-creature days | Busy days | Relationship weeks missed |
|---|---|---|---|---|---|---|
| Imperfect careful | 0.00 | 0.00 / 0.00 / 0.00 / 0.00 / 0.00 / 0.00 | 0.00 | 0.1 | 14.0 | 0.96 |
| Ideal careful | 0.00 | 0.00 / 0.00 / 0.00 / 0.00 / 0.00 / 0.00 | 0.00 | 0.0 | 14.5 | 0.65 |
| Book-heavy | 0.00 | 0.00 / 0.00 / 0.00 / 0.00 / 0.00 / 0.00 | 0.00 | 0.0 | 7.8 | 0.00 |
| Grinder | 1.64 | 0.02 / 0.08 / 0.22 / 0.22 / 0.52 / 0.57 | 0.09 | 21.4 | 28.0 | 5.34 |
| Careless | 0.65 | 0.00 / 0.00 / 0.00 / 0.00 / 0.20 / 0.45 | 0.08 | 7.5 | 2.3 | 4.17 |
| Greedy-optimal* | 0.00 | 0.00 / 0.00 / 0.00 / 0.00 / 0.00 / 0.00 | 0.00 | 22.1 | 13.1 | 5.98 |

- **Urgent commission:** imperfect careful accepts it in 64% of runs (target 50–80%). Taking it always costs its best
  ending 11.5 points (target ≤ 5). Fewer words lower the cost but raise acceptance. At 4,500 words: accepted 81%,
  cost 4.5 points. At 5,000: 76%, 5.9 points (1,000-seed checks). No word count meets both targets (§16 issue 4).
- **Illness care** is met in 100% of careful-type runs. The grinder and careless miss it in 84–88% of runs.
- **Her deadline evening:** imperfect careful misses it in 29% of runs. Its 30% evening slip under pressure still
  applies that day. The relief evening then follows in 71%.
- **S in week 5:** imperfect careful's median S is 36–39 on days 30–32 and S > 30 on ≥ 3 days in 61% of runs
  (target ≥ 60%). Strain is zero for careful players: no tense evenings, because their T stays below 60.

## 6. Moving in together (v0.6, §3.9)

Day 40: the option is open when the relationship goal is still met and cash ≥ $1,000 + $750. Moving in costs $1,000 that day. Every value-based policy moves in when it can; careless decides at random (70%). "Finances lost after moving" = share of the runs that moved in whose money goal still failed on day 42 (end value below the bar after two more days of costs). Cash on day 40 is measured in the morning, after the day's payments.

| Policy | Option open | Moved in | Moved in, of good-or-better runs (target 40-60%) | Finances lost after moving | Cash on day 40 (p10 / median / p90) |
|---|---|---|---|---|---|
| Imperfect careful | 23% | 23% | 25% | 0% | 579 / 1,368 / 2,157 |
| Ideal careful | 26% | 26% | 26% | 1% | 637 / 1,372 / 2,115 |
| Book-heavy | 0% | 0% | 0% | 0% | 84 / 392 / 988 |
| Grinder | 0% | 0% | - | - | 767 / 2,355 / 3,713 |
| Careless | 0% | 0% | - | - | 11 / 136 / 747 |
| Greedy-optimal* | 0% | 0% | - | - | 818 / 2,116 / 3,431 |
| Imperfect careful (story forced) | 23% | 23% | 27% | 0% | 611 / 1,392 / 2,167 |
| Ideal careful (story forced) | 27% | 27% | 27% | 0% | 686 / 1,404 / 2,137 |
| Book-heavy (story forced) | 0% | 0% | 1% | 0% | 90 / 415 / 1,017 |
| Grinder (story forced) | 0% | 0% | - | - | 764 / 2,343 / 3,695 |
| Careless (story forced) | 0% | 0% | - | - | 10 / 132 / 764 |
| Greedy-optimal* (story forced) | 0% | 0% | - | - | 980 / 2,320 / 3,678 |

### Client C's urgent commission: declinable → always taken

| Policy | Moved in | Moved in, of good-or-better | Cash on day 40 (median) |
|---|---|---|---|
| Imperfect careful | 23% → 20% | 25% → 22% | 1,368 → 1,338 |
| Ideal careful | 26% → 23% | 26% → 24% | 1,372 → 1,351 |
| Book-heavy | 0% → 0% | 0% → 0% | 392 → 396 |
| Grinder | 0% → 0% | - → - | 2,355 → 2,315 |
| Careless | 0% → 0% | - → - | 136 → 139 |

- **The threshold is too high for the money careful players have on day 40.** Imperfect careful's median day-40
  cash is $1,368 (p90 $2,157) against a threshold of $1,750, so the option opens in 23% of runs. Every value-based
  policy moves in whenever it can, and almost no run that moved in lost its money goal (≤ 1%).
- **The savings valuation doesn't change behaviour much.** Careful players already keep cash. Book-heavy (median
  $392) and careless ($136) never reach the threshold. The grinder and greedy-optimal have the money, but they never
  meet the relationship goal.
- **The overlay's $650 cost** (threshold $1,400) opens it in ~40% of imperfect careful runs. 46% of its
  good-or-better runs then move in (target 40–60%). Endings stay within a point.

## 7. Money, stress, time: summary per policy

Means or shares over runs unless marked median. "End value" = cash + 0.9 × receivables − debts.

### With effects, story job declinable (main)

| Policy | Parents' ending (day, median) | via loan / floor | Crisis | Loan taken (repaid on time) | Lowest cash (median) | Low in d28-35 | End value median (p10 / p90) | Money good / okay / poor | Average T | Rel. weeks missed | Pet deficit days (weighted) | Book milestones | Book hours | Effects held | Paid hours | Jobs done | Jobs late | Story job taken |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 0% (42) | 0% / 0% | 30% | 1% (61%) | 287 | 62% | 2,179 (1,431 / 2,959) | 100% / 0% / 0% | 12 | 1.0 | 1.5 | 2.44 | 53 | 10.5 | 198 | 18.1 | 0.2 | 90% |
| Ideal careful | 0% (41) | 0% / 0% | 28% | 1% (64%) | 319 | 61% | 2,139 (1,385 / 2,943) | 99% / 0% / 0% | 11 | 0.6 | 0.0 | 2.66 | 56 | 10.7 | 191 | 18.4 | 0.1 | 91% |
| Book-heavy | 4% (41) | 0% / 4% | 83% | 23% (18%) | -357 | 92% | 812 (173 / 1,433) | 53% / 28% / 16% | 9 | 0.0 | 0.0 | 3.00 | 58 | 10.3 | 128 | 14.9 | 0.1 | 93% |
| Grinder | 1% (38) | 0% / 1% | 14% | 3% (21%) | 302 | 21% | 3,492 (1,470 / 5,176) | 96% / 2% / 1% | 72 | 5.3 | 18.5 | 0.00 | 0 | 8.3 | 343 | 22.7 | 1.3 | 97% |
| Careless | 55% (38) | 0% / 55% | 89% | 77% (7%) | -609 | 46% | -255 (-882 / 712) | 9% / 17% / 19% | 40 | 4.2 | 18.7 | 0.13 | 16 | 7.7 | 156 | 12.7 | 7.6 | 69% |
| Greedy-optimal* | 1% (38) | 0% / 1% | 17% | 3% (56%) | 303 | 21% | 3,293 (1,942 / 4,463) | 98% / 0% / 0% | 69 | 6.0 | 45.9 | 0.00 | 0 | 7.2 | 324 | 22.3 | 1.7 | 55% |

### With effects, story job always taken

| Policy | Parents' ending (day, median) | via loan / floor | Crisis | Loan taken (repaid on time) | Lowest cash (median) | Low in d28-35 | End value median (p10 / p90) | Money good / okay / poor | Average T | Rel. weeks missed | Pet deficit days (weighted) | Book milestones | Book hours | Effects held | Paid hours | Jobs done | Jobs late | Story job taken |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 0% (42) | 0% / 0% | 30% | 1% (65%) | 276 | 66% | 2,186 (1,444 / 2,986) | 100% / 0% / 0% | 13 | 1.0 | 1.7 | 2.36 | 52 | 10.5 | 200 | 17.9 | 0.3 | 100% |
| Ideal careful | 0% (-) | 0% / 0% | 27% | 1% (67%) | 320 | 64% | 2,143 (1,393 / 2,964) | 100% / 0% / 0% | 11 | 0.7 | 0.0 | 2.59 | 55 | 10.6 | 193 | 18.3 | 0.1 | 100% |
| Book-heavy | 3% (41) | 0% / 3% | 83% | 22% (17%) | -360 | 96% | 838 (199 / 1,495) | 55% / 27% / 15% | 9 | 0.0 | 0.0 | 3.00 | 58 | 10.3 | 130 | 14.8 | 0.1 | 100% |
| Grinder | 1% (38) | 0% / 1% | 15% | 3% (23%) | 301 | 21% | 3,487 (1,463 / 5,147) | 96% / 2% / 1% | 72 | 5.3 | 18.5 | 0.00 | 0 | 8.3 | 343 | 22.6 | 1.4 | 100% |
| Careless | 54% (38) | 0% / 53% | 90% | 78% (6%) | -611 | 52% | -250 (-871 / 719) | 9% / 17% / 20% | 40 | 4.2 | 18.8 | 0.13 | 16 | 7.6 | 157 | 12.4 | 7.5 | 100% |
| Greedy-optimal* | 1% (38) | 0% / 1% | 18% | 3% (51%) | 299 | 25% | 3,560 (2,088 / 4,770) | 98% / 0% / 0% | 68 | 6.0 | 45.9 | 0.00 | 0 | 7.1 | 325 | 22.6 | 1.8 | 100% |

### No effects (control), story job declinable

| Policy | Parents' ending (day, median) | via loan / floor | Crisis | Loan taken (repaid on time) | Lowest cash (median) | Low in d28-35 | End value median (p10 / p90) | Money good / okay / poor | Average T | Rel. weeks missed | Pet deficit days (weighted) | Book milestones | Book hours | Effects held | Paid hours | Jobs done | Jobs late | Story job taken |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 0% (40) | 0% / 0% | 30% | 3% (39%) | 292 | 73% | 1,967 (1,297 / 2,699) | 98% / 0% / 1% | 16 | 1.1 | 1.7 | 2.08 | 48 | 0.0 | 203 | 16.1 | 0.8 | 88% |
| Ideal careful | 0% (42) | 0% / 0% | 28% | 2% (30%) | 314 | 74% | 1,967 (1,316 / 2,640) | 98% / 0% / 1% | 14 | 0.8 | 0.0 | 2.36 | 52 | 0.0 | 195 | 16.3 | 0.7 | 89% |
| Book-heavy | 6% (41) | 0% / 6% | 86% | 34% (15%) | -354 | 92% | 676 (95 / 1,268) | 42% / 30% / 23% | 12 | 0.0 | 0.0 | 3.00 | 59 | 0.0 | 130 | 13.8 | 0.9 | 93% |
| Grinder | 1% (41) | 0% / 1% | 14% | 3% (32%) | 632 | 37% | 2,133 (979 / 3,429) | 93% / 5% / 1% | 79 | 5.4 | 18.5 | 0.00 | 0 | 0.0 | 348 | 17.5 | 2.4 | 92% |
| Careless | 61% (38) | 1% / 60% | 95% | 85% (5%) | -602 | 43% | -328 (-804 / 371) | 2% / 16% / 20% | 43 | 4.2 | 17.7 | 0.08 | 16 | 0.0 | 156 | 12.1 | 7.2 | 69% |
| Greedy-optimal* | 0% (40) | 0% / 0% | 9% | 2% (39%) | 644 | 24% | 3,041 (1,979 / 3,962) | 99% / 0% / 1% | 67 | 6.0 | 46.0 | 0.00 | 0 | 0.0 | 340 | 20.5 | 2.3 | 53% |

### No effects (control), story job always taken

| Policy | Parents' ending (day, median) | via loan / floor | Crisis | Loan taken (repaid on time) | Lowest cash (median) | Low in d28-35 | End value median (p10 / p90) | Money good / okay / poor | Average T | Rel. weeks missed | Pet deficit days (weighted) | Book milestones | Book hours | Effects held | Paid hours | Jobs done | Jobs late | Story job taken |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 0% (42) | 0% / 0% | 30% | 3% (39%) | 281 | 78% | 1,986 (1,308 / 2,707) | 98% / 0% / 1% | 17 | 1.1 | 1.9 | 1.98 | 47 | 0.0 | 206 | 16.1 | 0.9 | 100% |
| Ideal careful | 0% (42) | 0% / 0% | 28% | 2% (35%) | 330 | 78% | 1,991 (1,350 / 2,685) | 99% / 0% / 1% | 14 | 0.8 | 0.0 | 2.25 | 51 | 0.0 | 198 | 16.3 | 0.7 | 100% |
| Book-heavy | 5% (41) | 0% / 5% | 85% | 32% (14%) | -354 | 96% | 702 (108 / 1,307) | 44% / 29% / 22% | 12 | 0.0 | 0.0 | 3.00 | 59 | 0.0 | 132 | 13.7 | 0.9 | 100% |
| Grinder | 1% (41) | 0% / 1% | 15% | 3% (28%) | 628 | 39% | 2,119 (970 / 3,404) | 93% / 5% / 1% | 79 | 5.4 | 18.5 | 0.00 | 0 | 0.0 | 348 | 17.4 | 2.4 | 100% |
| Careless | 60% (39) | 0% / 60% | 96% | 85% (5%) | -588 | 50% | -325 (-795 / 388) | 2% / 16% / 22% | 43 | 4.2 | 17.8 | 0.08 | 16 | 0.0 | 156 | 11.8 | 7.1 | 100% |
| Greedy-optimal* | 0% (41) | 0% / 0% | 10% | 1% (44%) | 632 | 31% | 3,037 (2,037 / 3,993) | 99% / 0% / 1% | 67 | 6.0 | 46.0 | 0.00 | 0 | 0.0 | 343 | 20.2 | 3.0 | 100% |

### With effects, story job declinable, client C's urgent commission always taken (main policy table)

| Policy | Best | Good | Mixed | Hard | Parents | Good or better | Goal: pet | Goal: relationship | Goal: book | Goal: stress | Goal: finances | Most missed goal (share of all runs) | Book near-finished |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 36% | 47% | 15% | 3% | 0% | 82% | 92% | 89% | 37% | 100% | 99% | book (63%) | 35% |
| Ideal careful | 54% | 45% | 1% | 0% | 0% | 99% | 100% | 100% | 54% | 100% | 99% | book (46%) | 35% |
| Book-heavy | 64% | 0% | 33% | 0% | 3% | 64% | 100% | 100% | 100% | 100% | 64% | finances (33%) | 0% |
| Grinder | 0% | 0% | 0% | 99% | 1% | 0% | 0% | 0% | 0% | 6% | 96% | book (99%) | 0% |
| Careless | 0% | 0% | 0% | 45% | 55% | 0% | 0% | 0% | 0% | 6% | 10% | book (45%) | 0% |
| Greedy-optimal* | 0% | 0% | 0% | 99% | 1% | 0% | 0% | 0% | 0% | 0% | 98% | book (99%) | 0% |

| Policy | Money: good | Money: okay | Money: poor | Money: parents | Parents or poor | Loan taken | Loan after day 35 | Loan open on day 42 |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 99% | 0% | 1% | 0% | 1% | 2% | 2% | 1% |
| Ideal careful | 99% | 0% | 1% | 0% | 1% | 2% | 2% | 1% |
| Book-heavy | 64% | 19% | 14% | 3% | 17% | 23% | 22% | 14% |
| Grinder | 96% | 1% | 2% | 1% | 3% | 4% | 4% | 2% |
| Careless | 10% | 16% | 19% | 55% | 74% | 77% | 72% | 19% |
| Greedy-optimal* | 98% | 0% | 0% | 1% | 2% | 4% | 3% | 0% |

Imperfect careful's median end value is $2,179 (round 4: $2,561), after 198 paid hours. The grinder's is $3,492
(round 4: $3,117).

### Feedback: the longest gap without a job payment (with effects)

v0.5 measure (§10.4): per run, the longest gap in days between job payments (the day-1 job and deposits included, pre-move invoices excluded), counting from day 1 and up to day 42. Target: imperfect careful ≤ 10 days in ≥ 80% of runs; the others are reported. Round 3's weekly measure is kept on the right for comparison.

| Policy | Median days delivery→payment | Longest gap (median) | Longest gap (p90) | Gap ≤ 10 days | Job payments wk1 | wk2 | wk3 | wk4 | wk5 | wk6 | Job payment every week (round-3 measure) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 7 | 8 | 12 | 81% | 1.8 | 2.3 | 2.3 | 2.6 | 3.7 | 3.1 | 75% |
| Ideal careful | 7 | 8 | 12 | 82% | 1.8 | 2.3 | 2.3 | 2.7 | 3.7 | 3.2 | 76% |
| Book-heavy | 6 | 9 | 15 | 65% | 1.6 | 1.5 | 1.5 | 2.1 | 3.6 | 3.2 | 58% |
| Grinder | 7 | 7 | 10 | 93% | 2.1 | 3.7 | 4.0 | 3.4 | 3.9 | 2.7 | 83% |
| Careless | 7 | 9 | 13 | 74% | 1.5 | 1.9 | 2.5 | 2.3 | 2.4 | 2.0 | 60% |
| Imperfect careful (story forced) | 7 | 8 | 12 | 79% | 1.8 | 2.2 | 2.2 | 2.6 | 3.8 | 3.1 | 73% |
| Ideal careful (story forced) | 7 | 8 | 12 | 80% | 1.8 | 2.2 | 2.2 | 2.6 | 3.8 | 3.2 | 74% |
| Book-heavy (story forced) | 7 | 9 | 15 | 64% | 1.6 | 1.5 | 1.5 | 2.1 | 3.6 | 3.2 | 56% |
| Grinder (story forced) | 7 | 7 | 10 | 93% | 2.1 | 3.7 | 3.9 | 3.4 | 3.9 | 2.7 | 83% |
| Careless (story forced) | 7 | 9 | 13 | 74% | 1.5 | 1.9 | 2.5 | 2.2 | 2.4 | 1.9 | 59% |

Imperfect careful's longest gap without a job payment is ≤ 10 days in 81% of runs (target ≥ 80%; 79% with the story
job always taken, a near miss). The median gap is 8 days.

## 8. Acceptance targets (§10.5)

Main variant (with effects, story job declinable): **31 of 46 met.** The right-hand columns repeat the check with the story job always taken.

| Policy | Target | Result (declinable) | Met | Result (always taken) | Met |
|---|---|---|---|---|---|
| Imperfect careful | Finishes book ~40-50% | 49.3% | yes | 43.2% | yes |
| Imperfect careful | Best ~35-45% | 47.0% | **no** | 41.2% | yes |
| Imperfect careful | Good or better ~70-80% | 83.5% | **no** | 80.8% | **no** |
| Imperfect careful | Parents' ending <= 8% | 0.1% | yes | 0.1% | yes |
| Imperfect careful | Moves in together in 40-60% of its good-or-better runs | 25.4% | **no** | 26.6% | **no** |
| Ideal careful | Parents' ending <= 2% | 0.1% | yes | 0.0% | yes |
| Book-heavy | Finishes book >= 95% | 100.0% | yes | 100.0% | yes |
| Book-heavy | Best ~45-55% | 53.1% | yes | 54.9% | yes |
| Book-heavy | Good or better = best (good ending <= 2%) | 0.0% | yes | 0.0% | yes |
| Book-heavy | Parents' ending or poor finances 15-30% | 19.4% | yes | 18.2% | yes |
| Grinder | Finishes book ~0% (<= 2%) | 0.0% | yes | 0.0% | yes |
| Grinder | Best 0% | 0.0% | yes | 0.0% | yes |
| Grinder | Good or better <= 10% | 0.0% | yes | 0.0% | yes |
| Grinder | Parents' ending <= 5% | 1.1% | yes | 1.1% | yes |
| Careless | Finishes book ~0-5% | 0.0% | yes | 0.0% | yes |
| Careless | Best ~0% (<= 2%) | 0.0% | yes | 0.0% | yes |
| Careless | Good or better <= 10% | 0.0% | yes | 0.0% | yes |
| Careless | Parents' ending or poor finances >= 60% | 73.8% | yes | 74.0% | yes |
| Greedy-optimal* | Best 0% | 0.0% | yes | 0.0% | yes |
| Greedy-optimal* | Good or better 0% | 0.0% | yes | 0.0% | yes |
| Imperfect careful | L arc: median L on day 14 12-20 (settling in) | 1.5 | **no** | 2.5 | **no** |
| Imperfect careful | L arc: median L on day 21 8-16 (the good day) | 0.0 | **no** | 0.0 | **no** |
| Imperfect careful | L arc: median peak T in days 29-35 55-75 | 47.6 | **no** | 47.9 | **no** |
| Imperfect careful | L arc: median L on day 42 12-28 | 0.0 | **no** | 0.0 | **no** |
| Imperfect careful | S above 30 on >= 3 days of week 5 in >= 60% of runs | 60.9% | yes | 61.0% | yes |
| Imperfect careful | Misses the stress goal in 10-15% of runs | 0.1% | **no** | 0.1% | **no** |
| Ideal careful | Meets the stress goal in >= 90% of runs | 100.0% | yes | 100.0% | yes |
| Ideal careful | Median peak T in days 29-35 50-70 | 46.7 | **no** | 46.6 | **no** |
| Book-heavy | Meets the stress goal in >= 60% of runs | 99.8% | yes | 99.8% | yes |
| Grinder | Average T 60-85 | 72.1 | yes | 72.2 | yes |
| Grinder | L >= 40 on day 42 in >= 80% of runs | 77.2% | **no** | 77.6% | **no** |
| Grinder | Fails the stress goal in >= 80% of runs | 93.6% | yes | 93.8% | yes |
| Grinder | Median days at T = 100 <= 5 (no plateau) | 10 days | **no** | 10 days | **no** |
| Imperfect careful | Trap check: L >= 40 entered before day 36, >= 25% recover within 7 days (best rescue or the early-warning response) | plain 100% | yes | - | - |
| Imperfect careful | Lowest cash in days 28-35 in >= 60% of runs | 61.9% | yes | 65.9% | yes |
| Imperfect careful | Holds 7-9 effects at the end | 10.5 | **no** | 10.5 | **no** |
| Effects | No single offered effect in > 70% of top-decile runs (any policy) | highest: deposit_terms for careless, 72% | **no** | highest: deposit_terms for careless, 75% | **no** |
| Imperfect careful | CAT tool picked 40-60% of the time when offered | 50% | yes | 49% | yes |
| Effects | No dead effects | none | yes | none | yes |
| Effects | Every shop item bought by a value-based policy in >= 10% of runs | all | yes | all | yes |
| Imperfect careful | Effect boost: average +5-12% | +6.6% | yes | +6.5% | yes |
| Imperfect careful | Effect boost: last 5 workdays +10-20% | +7.6% | **no** | +7.5% | **no** |
| Imperfect careful | Feedback: longest gap without a job payment <= 10 days in >= 80% of runs | 81% | yes | 79% | **no** |
| Imperfect careful | Story job accepted in >= 70% of runs (declinable) | 90% | yes | 100% | yes |
| Imperfect careful | Accepts client C's urgent commission in 50-80% of runs | 64% | yes | 65% | yes |
| Imperfect careful | Urgent commission always taken costs best <= 5 points | 11.5 points | **no** | - | - |

The 15 misses fall into four groups:
- **The L arc (§16 issue 1):** the four checkpoints, imperfect careful's stress-goal misses, ideal careful's peak,
  and imperfect careful's best and good-or-better (careful players lose no stress goal).
- **The grinder (§16 issue 3):** L ≥ 40 on day 42 at 77% and 10 days at T = 100.
- **Week 5 and moving in (§16 issues 2, 4):** the urgent-commission cost and the moving-in share.
- **Effects (§16 issues 6–8):** 10.5 held (target 7–9), the late-game boost (+7.6%, target ≥ 10%), and deposit terms
  in 72% of careless's top decile.
The trap check is met, but on 4 imperfect careful runs that entered L ≥ 40 before day 36 (§16 issue 5).

## 9. Cash charts

![Cash over time](charts/cash_over_time_round5.png)

![Day of lowest cash](charts/lowest_cash_day_round5.png)

## 10. Effects

Pick rates and holds are over offers each policy saw. v0.6: before day 40, effect values and shop prices use the
moving-in money valuation (full value up to the projected $1,750 on day 40, a quarter beyond).

### Offers by source, skips and effects held (per run, mean)

| Policy | Weekly | Work milestone | Book milestone | Shop buys | Skip rate | Skip rate: weekly / work / book | Held at end | Effect boost avg / last 5 workdays |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 5.0 | 1.04 | 2.44 | 3.41 | 16% | 11% / 20% / 24% | 10.5 | +6.6% / +7.6% |
| Ideal careful | 5.0 | 1.05 | 2.66 | 3.39 | 16% | 11% / 20% / 24% | 10.7 | +6.7% / +7.3% |
| Book-heavy | 5.0 | 0.89 | 3.00 | 3.00 | 18% | 20% / 50% / 5% | 10.3 | +1.7% / -0.1% |
| Grinder | 5.0 | 1.43 | 0.00 | 5.00 | 49% | 48% / 53% / - | 8.3 | +14.8% / +17.7% |
| Careless | 5.0 | 0.64 | 0.13 | 1.90 | 0% | 0% / 0% / 0% | 7.7 | +4.4% / +8.3% |
| Greedy-optimal* | 5.0 | 1.36 | 0.00 | 3.00 | 33% | 32% / 38% / - | 7.2 | +15.2% / +20.4% |

Targets: imperfect careful holds 7–9 (§8.1); its boost is +5–12% on average and +10–20% in the last 5 workdays (§8.2). "Effect boost" = the effects' multiplier on pay per paid hour (efficiency × throughput × rate effects), averaged over the hours worked. Careless never skips (it picks at random).

### Offered effects: pick rate when offered, and share of runs holding each

Left block: pick rate when the effect is one of the three offered. Right block: share of all runs holding it at the end / share of top-decile runs (by end value) that picked it from an offer.

| Effect | Category | pick: Imperfect careful | pick: Ideal careful | pick: Book-heavy | pick: Grinder | pick: Careless | pick: Greedy-optimal* | held all / top10: Imperfect careful | held all / top10: Ideal careful | held all / top10: Book-heavy | held all / top10: Grinder | held all / top10: Careless | held all / top10: Greedy-optimal* |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| deep_focus | efficiency 📖 | 29% | 26% | 46% | 42% | 33% | 58% | 20% / 27% | 19% / 22% | 32% / 32% | 23% / 26% | 16% / 15% | 29% / 30% |
| context_switcher | efficiency | 35% | 37% | 23% | 48% | 35% | 15% | 23% / 16% | 25% / 26% | 18% / 18% | 23% / 24% | 16% / 12% | 8% / 8% |
| morning_person | efficiency | 60% | 60% | 34% | 77% | 32% | 56% | 38% / 36% | 38% / 42% | 25% / 30% | 37% / 47% | 16% / 18% | 28% / 29% |
| night_owl | efficiency | 0% | 0% | 0% | 0% | 31% | 27% | 0% / 0% | 0% / 0% | 0% / 1% | 0% / 0% | 15% / 10% | 14% / 13% |
| pomodoro | efficiency | 80% | 77% | 43% | 0% | 32% | 0% | 47% / 41% | 48% / 48% | 31% / 30% | 0% / 0% | 15% / 14% | 0% / 0% |
| sunday_planning | efficiency | 25% | 23% | 8% | 75% | 32% | 68% | 17% / 12% | 16% / 14% | 7% / 9% | 36% / 46% | 16% / 20% | 33% / 38% |
| cat_tool | throughput | 50% | 50% | 0% | 98% | 34% | 96% | 32% / 32% | 33% / 36% | 0% / 0% | 44% / 51% | 17% / 11% | 42% / 41% |
| termbase | throughput | 3% | 3% | 0% | 38% | 33% | 39% | 2% / 2% | 2% / 1% | 0% / 0% | 19% / 14% | 16% / 11% | 19% / 18% |
| pe_veteran | throughput 📖 | 5% | 5% | 1% | 28% | 33% | 27% | 4% / 1% | 4% / 2% | 0% / 0% | 15% / 8% | 17% / 10% | 15% / 12% |
| direct_network | rate | 11% | 14% | 24% | 32% | 32% | 51% | 11% / 3% | 14% / 4% | 24% / 9% | 21% / 10% | 20% / 21% | 32% / 22% |
| specialist_niche | rate | 56% | 55% | 32% | 88% | 33% | 82% | 44% / 50% | 46% / 56% | 30% / 30% | 51% / 52% | 21% / 20% | 46% / 45% |
| rush_specialist | rate | 9% | 11% | 10% | 80% | 34% | 81% | 10% / 4% | 12% / 4% | 10% / 4% | 46% / 42% | 21% / 20% | 47% / 50% |
| loyal_client | rate | 8% | 9% | 17% | 16% | 33% | 28% | 8% / 2% | 10% / 2% | 18% / 5% | 12% / 3% | 20% / 16% | 18% / 10% |
| fast_invoicer | cash_flow | 40% | 40% | 59% | 0% | 34% | 0% | 36% / 18% | 36% / 18% | 54% / 46% | 0% / 0% | 21% / 18% | 0% / 0% |
| invoice_reminders | cash_flow | 19% | 18% | 16% | 0% | 32% | 0% | 18% / 10% | 18% / 12% | 16% / 12% | 0% / 0% | 21% / 21% | 0% / 0% |
| deposit_terms | cash_flow | 34% | 36% | 56% | 0% | 35% | 0% | 29% / 15% | 30% / 15% | 46% / 42% | 0% / 0% | 20% / 72% | 0% / 0% |
| side_class | cash_flow | 52% | 51% | 33% | 0% | 32% | 85% | 43% / 43% | 45% / 55% | 30% / 36% | 0% / 0% | 20% / 24% | 48% / 42% |
| frugal_cooking | cash_flow | 52% | 52% | 60% | 0% | 32% | 70% | 41% / 46% | 43% / 47% | 49% / 56% | 0% / 0% | 21% / 31% | 42% / 46% |
| morning_pages | stress | 45% | 46% | 83% | 0% | 33% | 0% | 38% / 40% | 40% / 40% | 61% / 60% | 0% / 0% | 20% / 20% | 0% / 0% |
| long_walk | stress | 0% | 0% | 19% | 0% | 33% | 0% | 0% / 0% | 0% / 0% | 18% / 18% | 0% / 0% | 21% / 18% | 0% / 0% |
| boundaries | stress | 22% | 22% | 89% | 0% | 33% | 0% | 21% / 18% | 21% / 12% | 66% / 62% | 0% / 0% | 21% / 22% | 0% / 0% |
| shared_calendar | her | 13% | 13% | 0% | 0% | 36% | 0% | 13% / 12% | 13% / 12% | 0% / 0% | 0% / 0% | 22% / 18% | 0% / 0% |
| sunday_brunch | her | 15% | 15% | 18% | 0% | 34% | 0% | 14% / 12% | 15% / 14% | 18% / 22% | 0% / 0% | 21% / 18% | 0% / 0% |
| quiet_company | her 📖 | 16% | 15% | 0% | 0% | 35% | 0% | 15% / 13% | 15% / 14% | 0% / 0% | 0% / 0% | 21% / 17% | 0% / 0% |
| evening_walks | her | 18% | 19% | 4% | 0% | 34% | 0% | 17% / 17% | 18% / 17% | 4% / 6% | 0% / 0% | 21% / 18% | 0% / 0% |
| walk_routine | pet | 71% | 71% | 84% | 0% | 36% | 0% | 52% / 61% | 53% / 60% | 62% / 58% | 0% / 0% | 22% / 20% | 0% / 0% |
| reading_aloud | pet 📖 | 64% | 62% | 35% | 0% | 32% | 0% | 50% / 48% | 50% / 52% | 31% / 26% | 0% / 0% | 20% / 24% | 0% / 0% |
| neighbor_sitter | pet | 16% | 16% | 12% | 0% | 34% | 0% | 16% / 18% | 16% / 18% | 12% / 10% | 0% / 0% | 21% / 23% | 0% / 0% |
| margin_notes | book 📖 | 2% | 2% | 28% | 0% | 33% | 0% | 2% / 2% | 2% / 2% | 25% / 28% | 0% / 0% | 21% / 18% | 0% / 0% |
| writing_group | book 📖 | 59% | 58% | 56% | 0% | 34% | 0% | 46% / 46% | 47% / 42% | 42% / 42% | 0% / 0% | 20% / 17% | 0% / 0% |

### Shop items: share of runs that bought each

Value-based policies buy when the item's estimated value exceeds its price (§8.5), keeping a cash reserve. Careless buys at random.

| Item | Category | Price | Imperfect careful | Ideal careful | Book-heavy | Grinder | Careless | Greedy-optimal* |
|---|---|---|---|---|---|---|---|---|
| coworking | efficiency | $0 + $60/wk | 0% | 0% | 0% | 100% | 33% | 100% |
| headphones | efficiency | $120 | 100% | 100% | 100% | 100% | 32% | 100% |
| second_monitor | throughput | $180 | 41% | 39% | 0% | 100% | 31% | 100% |
| reading_nook | stress | $80 | 100% | 100% | 100% | 0% | 32% | 0% |
| puppy_class | pet | $60 | 100% | 100% | 100% | 100% | 32% | 0% |
| sturdy_toys | pet | $40 | 0% | 0% | 0% | 100% | 31% | 0% |

**Dead effects** (held by no run of any policy, or picked < 10% of the time when offered by every value-based policy): none.

**Shop items no value-based policy buys in ≥ 10% of runs:** none.

### Synergies: share of runs holding both effects

| Policy | quiet_house | first_audience | steady_hands |
|---|---|---|---|
| Imperfect careful | 20% | 25% | 0% |
| Ideal careful | 19% | 26% | 0% |
| Book-heavy | 32% | 18% | 0% |
| Grinder | 23% | 0% | 2% |
| Careless | 5% | 4% | 3% |
| Greedy-optimal* | 29% | 0% | 3% |

### Cap hits: share of runs where a category's summed bonus went over its cap at least once

| Policy | efficiency (cap +40%) | throughput (cap +15%) | rate (cap +25%) | stress_relief (cap +30%) | book (cap +20%) |
|---|---|---|---|---|---|
| Imperfect careful | 0% | 1% | 0% | 67% | 0% |
| Ideal careful | 0% | 1% | 0% | 69% | 0% |
| Book-heavy | 0% | 0% | 0% | 74% | 1% |
| Grinder | 0% | 10% | 0% | 0% | 0% |
| Careless | 0% | 4% | 0% | 33% | 0% |
| Greedy-optimal* | 0% | 8% | 0% | 0% | 0% |

### Combos over-represented in the top decile (lift = share in top 10% / share overall)

| Policy | Top combos |
|---|---|
| Imperfect careful | neighbor_sitter+second_monitor (×1.93), second_monitor+walk_routine (×1.65), deep_focus+second_monitor (×1.55) |
| Ideal careful | neighbor_sitter+second_monitor (×1.83), second_monitor+specialist_niche (×1.70), side_class+specialist_niche (×1.61) |
| Book-heavy | frugal_cooking+sunday_brunch (×1.61), morning_person+side_class (×1.54), context_switcher+frugal_cooking (×1.53) |
| Grinder | morning_person+sunday_planning (×1.71), cat_tool+sunday_planning (×1.57), context_switcher+sunday_planning (×1.47) |
| Careless | deposit_terms+sturdy_toys (×4.03), deposit_terms+puppy_class (×3.89), deposit_terms+reading_nook (×3.58) |
| Greedy-optimal* | cat_tool+termbase (×1.47), frugal_cooking+rush_specialist (×1.44), specialist_niche+sunday_planning (×1.27) |

- **Held 10.5 effects** (target 7–9; round 4: 8.9). The reading nook ($80) is bought in every careful run, and the
  headphones and puppy class are too.
- **Stress relief is over-supplied:** the stress-relief cap is hit in 67–74% of careful-type runs. The nook, morning
  pages and boundaries cover the little stress these players have.
- **The long walk is never picked by careful players** (0% of offers; book-heavy 19%). 2 h every Sunday is worth
  more to them than −3 L at their low L. It doesn't count as dead because book-heavy uses it.
- **Specialist niche at +10%** is picked in 56% of offers and is in 50–56% of the careful players' top deciles (limit
  70%; round 4: 73%).
- **The late-game boost** is +7.6% (target +10–20%; round 4: +10.7%). Careful players take few throughput effects
  (the CAT tool 50%, termbase 3%).

## 11. Regular clients, the story job and imperfect careful's slips

Jobs accepted per run from each regular client (B includes the day-1 job; A includes the story job).

| Policy | Client A jobs | Client B jobs | Client C jobs | Story job taken | Story job declined |
|---|---|---|---|---|---|
| Imperfect careful | 3.2 | 3.8 | 1.3 | 90% | 10% |
| Ideal careful | 3.0 | 4.0 | 1.3 | 91% | 9% |
| Book-heavy | 2.4 | 3.7 | 0.9 | 93% | 7% |
| Grinder | 4.0 | 3.8 | 1.7 | 97% | 3% |
| Careless | 3.4 | 3.6 | 2.1 | 69% | 31% |
| Greedy-optimal* | 3.2 | 5.7 | 2.8 | 55% | 45% |
| Imperfect careful (story forced) | 3.3 | 3.7 | 1.3 | 100% | 0% |
| Ideal careful (story forced) | 3.1 | 4.0 | 1.3 | 100% | 0% |
| Book-heavy (story forced) | 2.5 | 3.7 | 0.9 | 100% | 0% |
| Grinder (story forced) | 4.0 | 3.8 | 1.7 | 100% | 0% |
| Careless (story forced) | 3.9 | 3.6 | 2.1 | 100% | 0% |
| Greedy-optimal* (story forced) | 3.9 | 5.7 | 2.7 | 100% | 0% |

**Imperfect careful's slips per run (main variant):** 1.38 skipped evenings with her, 1.24 days with 0.5 h less pet care, 0.81 jobs accepted that didn't fit.

Client C gives imperfect careful 1.3 jobs per run, the same as round 4. Slips per run: 1.4 skipped evenings with
her, 1.2 short pet-care days, 0.8 jobs that didn't fit. v0.6: no pet-care slips on ill days and no slips at all
on the early-warning light day.

## 12. Failure and trap analysis (§10.7)

Main variant (with effects, story job declinable). Every player policy; greedy-optimal is left out.

### 12.1 Why parents' endings happen

v0.6 moves the cut-off to day 36, so the weekly trap states (tense evenings in two weeks, the spiral) can now be
tested when they first appear on day 35. Careful players don't reach them (their T stays below 60). The two extra
columns re-run the same seeds with the support events, then the early warning, switched off.

**Imperfect careful:** 3 parents' endings (0% of runs). First-crisis causes: running costs, no income 33%, late payment 33%, rent day 33%. Median cash on the first 8 days from the first crisis: -68, 60, 90, 102, 51, 828, 810, -117.

| Most common chains (median days) | Share of parents' runs | Share of all runs |
|---|---|---|
| first crisis: late payment (d37) → early_payment (d37) → borrow (d38) → parents: floor (d41) | 33% | 0% |
| first crisis: rent day (d31) → rent_late (d31) → early_payment (d38) → borrow (d39) → parents: floor (d42) | 33% | 0% |
| first crisis: running costs, no income (d35) → early_payment (d35) → borrow (d37) → parents: floor (d42) | 33% | 0% |

**Ideal careful:** 1 parents' endings (0% of runs). First-crisis causes: late payment 100%. Median cash on the first 8 days from the first crisis: -68, -121, 90, 2, -112.

| Most common chains (median days) | Share of parents' runs | Share of all runs |
|---|---|---|
| first crisis: late payment (d37) → early_payment (d37) → borrow (d38) → parents: floor (d41) | 100% | 0% |

**Book-heavy:** 76 parents' endings (4% of runs). First-crisis causes: rent day 95%, running costs, no income 3%, late payment 1%, pet illness bill 1%. Median cash on the first 8 days from the first crisis: -909, 500, 1,158, 1,118, 1,067, 1,065, 1,061, -505.

| Most common chains (median days) | Share of parents' runs | Share of all runs |
|---|---|---|
| first crisis: rent day (d31) → rent_late (d31) → early_payment (d38) → borrow (d38) → parents: floor (d41) | 95% | 4% |
| first crisis: running costs, no income (d33) → early_payment (d33) → borrow (d34) → parents: floor (d37) | 3% | 0% |
| first crisis: late payment (d32) → early_payment (d32) → borrow (d33) → parents: floor (d39) | 1% | 0% |
| first crisis: pet illness bill (d30) → early_payment (d30) → rent_late (d31) → borrow (d31) → parents: floor (d38) | 1% | 0% |

**Grinder:** 23 parents' endings (1% of runs). First-crisis causes: rent day 83%, running costs, no income 13%, pet illness bill 4%. Median cash on the first 8 days from the first crisis: -941, 443, 862, 939, 868, 746, 663, -873.

| Most common chains (median days) | Share of parents' runs | Share of all runs |
|---|---|---|
| first crisis: rent day (d31) → rent_late (d31) → early_payment (d38) → borrow (d38) → parents: floor (d40) | 78% | 1% |
| first crisis: running costs, no income (d35) → early_payment (d35) → borrow (d39) → parents: floor (d42) | 9% | 0% |
| first crisis: pet illness bill (d30) → early_payment (d30) → rent_late (d31) → borrow (d38) → parents: floor (d38) | 4% | 0% |
| first crisis: rent day (d31) → rent_late (d31) → borrow (d38) → parents: floor (d38) | 4% | 0% |
| first crisis: running costs, no income (d5) → early_payment (d5) → rent_late (d31) → borrow (d38) → parents: floor (d38) | 4% | 0% |

**Careless:** 1098 parents' endings (55% of runs). First-crisis causes: rent day 88%, urgent commission late 6%, pet illness bill 2%, running costs, no income 2%, late payment 1%, illness day 0%. Median cash on the first 8 days from the first crisis: -643, 667, 858, 798, 752, 753, 754, -801.

| Most common chains (median days) | Share of parents' runs | Share of all runs |
|---|---|---|
| first crisis: rent day (d31) → rent_late (d31) → early_payment (d38) → borrow (d38) → parents: floor (d38) | 68% | 37% |
| first crisis: rent day (d31) → rent_late (d31) → borrow (d38) → parents: floor (d38) | 20% | 11% |
| first crisis: urgent commission late (d33) → early_payment (d33) → borrow (d35) → parents: floor (d40) | 5% | 2% |
| first crisis: pet illness bill (d30) → early_payment (d30) → rent_late (d31) → borrow (d33) → parents: floor (d38) | 2% | 1% |
| first crisis: running costs, no income (d33) → early_payment (d33) → borrow (d34) → parents: floor (d38) | 1% | 1% |

Parents' endings are almost entirely book-heavy (4%), the grinder (1%) and careless (55%). For all three, the day-31
rent overdraws the account, the lifelines hold for about a week, and the floor comes on day 38–41. Imperfect careful
has 3 parents' runs in 2,000 and ideal careful 1, all from a late payment, rent or no income in weeks 5–6.

### 12.2 Where the game is hardest: the week each goal is lost for good

Share of all runs that lose each goal for good in each week. Lost for good: pet = the deficit day that takes the weighted count above 4; relationship = the second missed week, or a second missed week in a row (or the loan coming due unpaid); book = the day the remaining work no longer fits the policy's own book hours at base speed (or day 42); stress = the 7th day with T > 70, or the first day of the final stretch with L > 40 (or day 42 if only the day-36–42 average fails); finances = the parents' day, the day the debt still open on day 42 was taken, or the first day of the final stretch below the $750 money value.

**Imperfect careful.** Hardest days: day 35 (0.15 goals per run); day 34 (0.04 goals per run); day 31 (0.03 goals per run).

| Goal lost in | wk1 | wk2 | wk3 | wk4 | wk5 | wk6 | Total |
|---|---|---|---|---|---|---|---|
| pet | 0% | 1% | 2% | 1% | 1% | 2% | 7% |
| relationship | 0% | 0% | 0% | 1% | 9% | 1% | 12% |
| book | 0% | 3% | 11% | 5% | 23% | 8% | 51% |
| stress | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| finances | 0% | 0% | 0% | 0% | 0% | 0% | 0% |

**Ideal careful.** Hardest days: day 35 (0.05 goals per run); day 31 (0.03 goals per run); day 30 (0.03 goals per run).

| Goal lost in | wk1 | wk2 | wk3 | wk4 | wk5 | wk6 | Total |
|---|---|---|---|---|---|---|---|
| pet | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| relationship | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| book | 0% | 0% | 5% | 3% | 20% | 6% | 33% |
| stress | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| finances | 0% | 0% | 0% | 0% | 0% | 1% | 1% |

**Book-heavy.** Hardest days: day 31 (0.11 goals per run); day 42 (0.09 goals per run); day 41 (0.07 goals per run).

| Goal lost in | wk1 | wk2 | wk3 | wk4 | wk5 | wk6 | Total |
|---|---|---|---|---|---|---|---|
| pet | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| relationship | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| book | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| stress | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| finances | 0% | 0% | 0% | 0% | 15% | 32% | 47% |

**Grinder.** Hardest days: day 1 (1.00 goals per run); day 14 (0.73 goals per run); day 21 (0.33 goals per run).

| Goal lost in | wk1 | wk2 | wk3 | wk4 | wk5 | wk6 | Total |
|---|---|---|---|---|---|---|---|
| pet | 10% | 61% | 25% | 3% | 0% | 0% | 100% |
| relationship | 0% | 61% | 28% | 10% | 1% | 0% | 100% |
| book | 100% | 0% | 0% | 0% | 0% | 0% | 100% |
| stress | 0% | 10% | 33% | 16% | 29% | 6% | 94% |
| finances | 0% | 0% | 0% | 0% | 0% | 4% | 4% |

**Careless.** Hardest days: day 1 (1.00 goals per run); day 14 (0.45 goals per run); day 28 (0.38 goals per run).

| Goal lost in | wk1 | wk2 | wk3 | wk4 | wk5 | wk6 | Total |
|---|---|---|---|---|---|---|---|
| pet | 10% | 62% | 24% | 3% | 1% | 0% | 100% |
| relationship | 0% | 37% | 30% | 26% | 6% | 0% | 100% |
| book | 100% | 0% | 0% | 0% | 0% | 0% | 100% |
| stress | 0% | 0% | 2% | 17% | 66% | 10% | 94% |
| finances | 0% | 0% | 0% | 0% | 11% | 80% | 91% |

Day 35 is imperfect careful's hardest day (0.15 goals lost per run): the week-5 relationship check (9% of runs lose
the relationship in week 5). Its book is lost in week 3 (11%) and week 5 (23%), when the commission and the illness
take the book hours. Book-heavy loses finances in weeks 5–6 (47%).

### 12.3 Traps: situations that are hard to get out of

Each state is checked at the end of every day. "Recovers" = the state lets go on at least one day within 7 days of its first entry. Recovery rates use runs that entered before day 36. Rescue: from the morning after entry, the policy switches to one simple action (lengths in `data/policies.yaml` `rescue`), then goes back to its normal rules; the same seeds are re-run. A **trap** = fewer than 20% recover even with the best rescue action (judged only with ≥ 20 entering runs). v0.6: the same seeds are also re-run with the support events off and with the early warning off (last two columns; recovery among the seeds that still enter before the cut-off). The plain runs have both on.

| State | Definition |
|---|---|
| `high_T_high_L` | T >= 70 with L >= 40 |
| `broke_with_loan` | cash runway < 3 days with her loan open |
| `tense_two_weeks` | a tense evening in each of the last two weeks |
| `two_deadlines_behind` | two or more accepted jobs past their deadline at once |
| `spiral` | stress -> tense evening -> missed week: a week missed with a tense evening, T >= 60 at its end |
| `long_high` | L >= 40 (from the data: L above the day-42 stress-goal limit) |
| `rent_deferred` | rent paid late and still owed (from the data) |
| `cash_low` | cash runway < 7 days, no loan open (from the data) |

**Imperfect careful** (each cell: recovered within 7 days / good-or-better ending)

| State | Entered | Entered before d36 | Entry day (median) | No rescue | day off | decline jobs | early payment | her evening | skip book | Support off | Warning off | Best action |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `high_T_high_L` | 0% | 0% | 35 | 100% / 0% | - | - | - | - | - | - | - | - |
| `broke_with_loan` | 1% | 0% | 40 | 100% / 100% | - | - | - | - | - | - | - | - |
| `tense_two_weeks` | 0% | 0% | - | - / - | - | - | - | - | - | - | - | - |
| `two_deadlines_behind` | 0% | 0% | 22 | 100% / 29% | - | - | - | - | - | - | - | - |
| `spiral` | 0% | 0% | - | - / - | - | - | - | - | - | - | - | - |
| `long_high` | 1% | 0% | 37 | 100% / 50% | - | - | - | - | - | - | - | - |
| `rent_deferred` | 26% | 26% | 31 | 100% / 81% | 100% / 77% | 100% / 81% | 100% / 78% | 100% / 82% | 100% / 81% | 100% / 80% | 100% / 81% | skip_book |
| `cash_low` | 42% | 36% | 31 | 99% / 83% | 99% / 82% | 99% / 84% | 100% / 83% | 99% / 84% | 99% / 83% | 99% / 83% | 99% / 83% | early_payment |

**Ideal careful** (each cell: recovered within 7 days / good-or-better ending)

| State | Entered | Entered before d36 | Entry day (median) | No rescue | day off | decline jobs | early payment | her evening | skip book | Support off | Warning off | Best action |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `high_T_high_L` | 0% | 0% | - | - / - | - | - | - | - | - | - | - | - |
| `broke_with_loan` | 1% | 0% | 40 | - / - | - | - | - | - | - | - | - | - |
| `tense_two_weeks` | 0% | 0% | - | - / - | - | - | - | - | - | - | - | - |
| `two_deadlines_behind` | 0% | 0% | - | - / - | - | - | - | - | - | - | - | - |
| `spiral` | 0% | 0% | - | - / - | - | - | - | - | - | - | - | - |
| `long_high` | 0% | 0% | 36 | - / - | - | - | - | - | - | - | - | - |
| `rent_deferred` | 24% | 24% | 31 | 100% / 98% | 100% / 96% | 100% / 97% | 100% / 95% | 100% / 98% | 100% / 98% | 100% / 98% | 100% / 98% | skip_book |
| `cash_low` | 40% | 35% | 31 | 99% / 99% | 99% / 99% | 99% / 98% | 99% / 99% | 99% / 99% | 99% / 99% | 99% / 99% | 99% / 99% | early_payment |

**Book-heavy** (each cell: recovered within 7 days / good-or-better ending)

| State | Entered | Entered before d36 | Entry day (median) | No rescue | day off | decline jobs | early payment | her evening | skip book | Support off | Warning off | Best action |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `high_T_high_L` | 0% | 0% | - | - / - | - | - | - | - | - | - | - | - |
| `broke_with_loan` | 19% | 0% | 40 | 50% / 17% | - | - | - | - | - | - | - | - |
| `tense_two_weeks` | 0% | 0% | - | - / - | - | - | - | - | - | - | - | - |
| `two_deadlines_behind` | 0% | 0% | - | - / - | - | - | - | - | - | - | - | - |
| `spiral` | 0% | 0% | - | - / - | - | - | - | - | - | - | - | - |
| `long_high` | 2% | 0% | 40 | 100% / 0% | - | - | - | - | - | - | - | - |
| `rent_deferred` | 78% | 78% | 31 | 100% / 44% | 100% / 30% | 100% / 28% | 100% / 40% | 100% / 44% | 100% / 44% | 100% / 44% | 100% / 44% | skip_book |
| `cash_low` | 78% | 38% | 36 | 91% / 60% | 91% / 54% | 91% / 46% | 97% / 57% | 91% / 60% | 91% / 59% | 91% / 60% | 91% / 60% | early_payment |

**Grinder** (each cell: recovered within 7 days / good-or-better ending)

| State | Entered | Entered before d36 | Entry day (median) | No rescue | day off | decline jobs | early payment | her evening | skip book | Support off | Warning off | Best action |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `high_T_high_L` | 78% | 67% | 28 | 24% / 0% | 39% / 0% | 35% / 0% | 21% / 0% | 24% / 0% | 24% / 0% | 16% / 0% | 24% / 0% | day_off |
| `broke_with_loan` | 3% | 0% | 40 | - / - | - | - | - | - | - | - | - | - |
| `tense_two_weeks` | 34% | 16% | 42 | 49% / 0% | 50% / 0% | 52% / 0% | 49% / 0% | 45% / 0% | 49% / 0% | 41% / 0% | 49% / 0% | decline_jobs |
| `two_deadlines_behind` | 5% | 4% | 33 | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | skip_book |
| `spiral` | 74% | 61% | 35 | 57% / 0% | 60% / 0% | 66% / 0% | 56% / 0% | 55% / 0% | 57% / 0% | 52% / 0% | 57% / 0% | decline_jobs |
| `long_high` | 79% | 67% | 28 | 19% / 0% | 31% / 0% | 20% / 0% | 17% / 0% | 19% / 0% | 19% / 0% | 14% / 0% | 19% / 0% | day_off |
| `rent_deferred` | 12% | 12% | 31 | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | skip_book |
| `cash_low` | 63% | 62% | 5 | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | early_payment |

**Careless** (each cell: recovered within 7 days / good-or-better ending)

| State | Entered | Entered before d36 | Entry day (median) | No rescue | day off | decline jobs | early payment | her evening | skip book | Support off | Warning off | Best action |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `high_T_high_L` | 81% | 66% | 30 | 38% / 0% | 46% / 0% | 44% / 0% | 37% / 0% | 46% / 0% | 34% / 0% | 38% / 0% | 38% / 0% | her_evening |
| `broke_with_loan` | 73% | 4% | 38 | 34% / 0% | 35% / 0% | 33% / 0% | 33% / 0% | 34% / 0% | 34% / 0% | 34% / 0% | 34% / 0% | day_off |
| `tense_two_weeks` | 4% | 0% | 42 | 0% / 0% | - | - | - | - | - | - | - | - |
| `two_deadlines_behind` | 100% | 100% | 12 | 37% / 0% | 25% / 0% | 47% / 0% | 37% / 0% | 37% / 0% | 36% / 0% | 37% / 0% | 37% / 0% | decline_jobs |
| `spiral` | 29% | 16% | 35 | 23% / 0% | 20% / 0% | 23% / 0% | 18% / 0% | 23% / 0% | 22% / 0% | 23% / 0% | 23% / 0% | decline_jobs |
| `long_high` **TRAP** | 96% | 88% | 30 | 10% / 0% | 10% / 0% | 10% / 0% | 10% / 0% | 12% / 0% | 10% / 0% | 10% / 0% | 10% / 0% | her_evening |
| `rent_deferred` | 76% | 76% | 31 | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | skip_book |
| `cash_low` | 59% | 37% | 33 | 94% / 0% | 94% / 0% | 94% / 0% | 97% / 0% | 94% / 0% | 94% / 0% | 94% / 0% | 94% / 0% | early_payment |

### 12.4 Traps found

| Policy | State | Entered before d36 | Entry day (median) | Recovery: none / best rescue | Best action | Good+ with best action |
|---|---|---|---|---|---|---|
| Careless | `long_high` | 88% | 30 | 10% / 12% | her_evening | 0% |

- **One trap: careless's L ≥ 40** (88% of runs enter it before day 36; 10% recover, 12% with her evening).
- **The grinder's L ≥ 40 is not a trap but close:** 19% recover with no rescue, 31% with a day off, 14% with the
  support events off. Round 4's money-driven L trap for careful players is gone. Their loads are smaller, and they
  seldom get to L 40.
- **Cash states are not traps:** low cash and deferred rent recover in 91–100%. Imperfect careful still reaches good
  or better in 81–84% of those runs; book-heavy in 44–60%.

## 13. Sensitivity

Each parameter at its low / baseline / high value (±25% unless stated; on/off and stricter/looser rows list their two sides), all else at the tuned config, with effects and the story job declinable, 2,000 seeds per point. Sorted by the largest change in any player policy's parents' / best / good-or-better / stress-goal-missed share. NET is fixed (§4) and shown as a reference row only. "Stress missed" = share of runs missing the stress goal.

| Parameter | Max swing | Imp. careful best | Imp. careful good+ | Imp. careful stress missed | Imp. careful finishes book | Ideal careful stress missed | Book-heavy best | Book-heavy parents/poor | Grinder stress missed | Careless parents/poor |
|---|---|---|---|---|---|---|---|---|---|---|
| book remaining hours H (-25% / +25%) | 61 pp | 78% / 47% / 3% | 84% / 83% / 83% | 0% / 0% / 0% | 89% / 49% / 3% | 0% / 0% / 0% | 56% / 53% / 52% | 19% / 19% / 21% | 94% / 94% / 94% | 74% / 74% / 74% |
| rent (-25% / +25%) | 30 pp | 48% / 47% / 44% | 84% / 83% / 81% | 0% / 0% / 1% | 50% / 49% / 47% | 0% / 0% / 0% | 80% / 53% / 24% | 6% / 19% / 45% | 93% / 94% / 94% | 51% / 74% / 89% |
| starting cash (-25% / +25%) | 29 pp | 44% / 47% / 47% | 82% / 83% / 84% | 1% / 0% / 0% | 47% / 49% / 49% | 0% / 0% / 0% | 24% / 53% / 78% | 44% / 19% / 6% | 96% / 94% / 94% | 89% / 74% / 52% |
| S sleep-recovery shares (-25% / +25%) | 26 pp | 47% / 47% / 47% | 84% / 83% / 83% | 0% / 0% / 0% | 49% / 49% / 50% | 0% / 0% / 0% | 53% / 53% / 53% | 19% / 19% / 19% | 100% / 94% / 67% | 75% / 74% / 73% |
| finance-good bar (-25% / +25%) | 15 pp | 47% / 47% / 47% | 83% / 83% / 83% | 0% / 0% / 0% | 49% / 49% / 49% | 0% / 0% / 0% | 66% / 53% / 38% | 19% / 19% / 19% | 94% / 94% / 94% | 74% / 74% / 74% |
| effect sizes (-25% / +25%) | 14 pp | 40% / 47% / 58% | 79% / 83% / 85% | 0% / 0% / 0% | 42% / 49% / 62% | 0% / 0% / 0% | 42% / 53% / 62% | 27% / 19% / 14% | 95% / 94% / 89% | 79% / 74% / 69% |
| week 5: commission words (-25% / +25%) | 13 pp | 48% / 47% / 49% | 84% / 83% / 83% | 0% / 0% / 0% | 51% / 49% / 52% | 0% / 0% / 0% | 55% / 53% / 40% | 19% / 19% / 24% | 93% / 94% / 94% | 74% / 74% / 74% |
| busy-day threshold (-25% / +25%) | 8 pp | 46% / 47% / 47% | 84% / 83% / 83% | 0% / 0% / 0% | 48% / 49% / 50% | 0% / 0% / 0% | 53% / 53% / 53% | 20% / 19% / 19% | 100% / 94% / 86% | 76% / 74% / 73% |
| regular-client job rate (-25% / +25%) | 7 pp | 49% / 47% / 45% | 84% / 83% / 82% | 0% / 0% / 0% | 52% / 49% / 48% | 0% / 0% / 0% | 46% / 53% / 58% | 24% / 19% / 16% | 92% / 94% / 94% | 75% / 74% / 73% |
| random offer rate (-25% / +25%) | 6 pp | 51% / 47% / 41% | 84% / 83% / 80% | 0% / 0% / 0% | 54% / 49% / 44% | 0% / 0% / 0% | 47% / 53% / 58% | 23% / 19% / 18% | 90% / 94% / 95% | 75% / 74% / 74% |
| support: triggers (L 40, T 70) (-25% / +25%) | 6 pp | 47% / 47% / 47% | 84% / 83% / 83% | 0% / 0% / 0% | 49% / 49% / 49% | 0% / 0% / 0% | 53% / 53% / 53% | 19% / 19% / 19% | 91% / 94% / 99% | 74% / 74% / 74% |
| transformation-bill odds (-25% / +25%) | 5 pp | 47% / 47% / 47% | 84% / 83% / 83% | 0% / 0% / 0% | 49% / 49% / 49% | 0% / 0% / 0% | 55% / 53% / 50% | 17% / 19% / 21% | 94% / 94% / 94% | 69% / 74% / 76% |
| story job size (-25% / +25%) | 5 pp | 47% / 47% / 44% | 83% / 83% / 82% | 0% / 0% / 0% | 49% / 49% / 46% | 0% / 0% / 0% | 50% / 53% / 56% | 22% / 19% / 18% | 93% / 94% / 94% | 74% / 74% / 75% |
| regular-client rate bonus (-25% / +25%) | 4 pp | 46% / 47% / 47% | 83% / 83% / 83% | 0% / 0% / 0% | 49% / 49% / 49% | 0% / 0% / 0% | 49% / 53% / 57% | 22% / 19% / 18% | 94% / 94% / 93% | 75% / 74% / 73% |
| conversion daily cap (-25% / +25%) | 4 pp | 47% / 47% / 47% | 83% / 83% / 83% | 0% / 0% / 0% | 49% / 49% / 49% | 0% / 0% / 0% | 53% / 53% / 53% | 19% / 19% / 19% | 90% / 94% / 94% | 74% / 74% / 74% |
| L relief: payment (-25% / +25%) | 4 pp | 47% / 47% / 47% | 84% / 83% / 83% | 0% / 0% / 0% | 49% / 49% / 49% | 0% / 0% / 0% | 53% / 53% / 53% | 19% / 19% / 19% | 97% / 94% / 90% | 76% / 74% / 73% |
| late-payment share (-25% / +25%) | 3 pp | 47% / 47% / 47% | 83% / 83% / 83% | 0% / 0% / 0% | 50% / 49% / 49% | 0% / 0% / 0% | 53% / 53% / 53% | 19% / 19% / 20% | 90% / 94% / 95% | 73% / 74% / 74% |
| payment delays (client types) (-25% / +25%) | 3 pp | 47% / 47% / 47% | 83% / 83% / 84% | 0% / 0% / 0% | 49% / 49% / 49% | 0% / 0% / 0% | 55% / 53% / 51% | 16% / 19% / 23% | 93% / 94% / 94% | 70% / 74% / 76% |
| parents'-ending cash floor (-25% / +25%) | 3 pp | 47% / 47% / 47% | 83% / 83% / 84% | 0% / 0% / 0% | 49% / 49% / 49% | 0% / 0% / 0% | 53% / 53% / 53% | 19% / 19% / 19% | 94% / 94% / 94% | 74% / 74% / 74% |
| PE share (-25% / +25%) | 3 pp | 47% / 47% / 47% | 82% / 83% / 83% | 0% / 0% / 0% | 50% / 49% / 50% | 0% / 0% / 0% | 55% / 53% / 50% | 19% / 19% / 21% | 93% / 94% / 92% | 73% / 74% / 75% |
| L load: her crunch (-25% / +25%) | 3 pp | 47% / 47% / 47% | 83% / 83% / 84% | 0% / 0% / 0% | 49% / 49% / 49% | 0% / 0% / 0% | 53% / 53% / 53% | 19% / 19% / 19% | 91% / 94% / 95% | 73% / 74% / 75% |
| sustained-S days (2 days / 4 days) | 3 pp | 47% / 47% / 47% | 83% / 83% / 83% | 0% / 0% / 0% | 49% / 49% / 49% | 0% / 0% / 0% | 53% / 53% / 53% | 19% / 19% / 19% | 96% / 94% / 91% | 74% / 74% / 74% |
| loan cap (-25% / +25%) | 3 pp | 47% / 47% / 47% | 83% / 83% / 83% | 0% / 0% / 0% | 49% / 49% / 49% | 0% / 0% / 0% | 53% / 53% / 53% | 19% / 19% / 19% | 94% / 94% / 94% | 74% / 74% / 74% |
| leisure cap (-25% / +25%) | 3 pp | 47% / 47% / 47% | 83% / 83% / 83% | 0% / 0% / 0% | 49% / 49% / 49% | 0% / 0% / 0% | 53% / 53% / 53% | 19% / 19% / 19% | 96% / 94% / 91% | 74% / 74% / 74% |
| week 5: illness care hours (-25% / +25%) | 2 pp | 48% / 47% / 45% | 86% / 83% / 82% | 0% / 0% / 0% | 50% / 49% / 47% | 0% / 0% / 0% | 54% / 53% / 52% | 18% / 19% / 20% | 92% / 94% / 94% | 73% / 74% / 75% |
| exhausted-sleep bonus (-25% / +25%) | 2 pp | 47% / 47% / 47% | 83% / 83% / 83% | 0% / 0% / 0% | 49% / 49% / 49% | 0% / 0% / 0% | 53% / 53% / 53% | 19% / 19% / 19% | 95% / 94% / 91% | 74% / 74% / 74% |
| skip reward (-25% / +25%) | 2 pp | 47% / 47% / 47% | 84% / 83% / 83% | 0% / 0% / 0% | 49% / 49% / 49% | 0% / 0% / 0% | 53% / 53% / 53% | 19% / 19% / 19% | 96% / 94% / 91% | 74% / 74% / 74% |
| support: relief sizes (-25% / +25%) | 2 pp | 47% / 47% / 47% | 83% / 83% / 83% | 0% / 0% / 0% | 49% / 49% / 49% | 0% / 0% / 0% | 53% / 53% / 53% | 19% / 19% / 19% | 96% / 94% / 92% | 74% / 74% / 74% |
| L load: runway (-25% / +25%) | 2 pp | 47% / 47% / 47% | 83% / 83% / 84% | 0% / 0% / 0% | 50% / 49% / 49% | 0% / 0% / 0% | 53% / 53% / 53% | 19% / 19% / 19% | 93% / 94% / 94% | 74% / 74% / 74% |
| conversion threshold (-25% / +25%) | 1 pp | 47% / 47% / 47% | 83% / 83% / 83% | 0% / 0% / 0% | 49% / 49% / 49% | 0% / 0% / 0% | 53% / 53% / 53% | 19% / 19% / 19% | 94% / 94% / 92% | 74% / 74% / 74% |
| week 5: broken-night hours (-25% / +25%) | 1 pp | 48% / 47% / 46% | 83% / 83% / 84% | 0% / 0% / 0% | 50% / 49% / 48% | 0% / 0% / 0% | 54% / 53% / 53% | 19% / 19% / 20% | 93% / 94% / 94% | 73% / 74% / 75% |
| L load: rent (-25% / +25%) | 1 pp | 47% / 47% / 47% | 83% / 83% / 84% | 0% / 0% / 0% | 49% / 49% / 49% | 0% / 0% / 0% | 53% / 53% / 53% | 19% / 19% / 19% | 94% / 94% / 94% | 73% / 74% / 74% |
| moving-in cost (-25% / +25%) | 1 pp | 46% / 47% / 46% | 83% / 83% / 83% | 0% / 0% / 0% | 49% / 49% / 48% | 0% / 0% / 0% | 53% / 53% / 53% | 19% / 19% / 19% | 94% / 94% / 94% | 74% / 74% / 74% |
| support: earned conditions (stricter (3 weeks, 5 days, <= 1 deficit) / looser (1 week, 1 day, <= 4 deficits)) | 1 pp | 47% / 47% / 47% | 83% / 83% / 83% | 0% / 0% / 0% | 49% / 49% / 49% | 0% / 0% / 0% | 53% / 53% / 53% | 19% / 19% / 19% | 95% / 94% / 93% | 74% / 74% / 74% |
| regular-client payment days (-25% / +25%) | 1 pp | 47% / 47% / 47% | 84% / 83% / 83% | 0% / 0% / 0% | 49% / 49% / 49% | 0% / 0% / 0% | 54% / 53% / 52% | 18% / 19% / 21% | 93% / 94% / 93% | 73% / 74% / 75% |
| relief-evening size (-25% / +25%) | 1 pp | 47% / 47% / 47% | 83% / 83% / 83% | 0% / 0% / 0% | 49% / 49% / 49% | 0% / 0% / 0% | 53% / 53% / 53% | 19% / 19% / 19% | 94% / 94% / 93% | 74% / 74% / 74% |
| L relief: good week (-25% / +25%) | 1 pp | 47% / 47% / 47% | 84% / 83% / 83% | 0% / 0% / 0% | 49% / 49% / 49% | 0% / 0% / 0% | 53% / 53% / 53% | 19% / 19% / 19% | 94% / 94% / 93% | 74% / 74% / 74% |
| unsettled-creature care (-25% / +25%) | 0 pp | 47% / 47% / 47% | 83% / 83% / 83% | 0% / 0% / 0% | 49% / 49% / 49% | 0% / 0% / 0% | 53% / 53% / 53% | 19% / 19% / 19% | 93% / 94% / 94% | 74% / 74% / 74% |
| L load: loan (-25% / +25%) | 0 pp | 47% / 47% / 47% | 83% / 83% / 83% | 0% / 0% / 0% | 49% / 49% / 49% | 0% / 0% / 0% | 53% / 53% / 53% | 19% / 19% / 19% | 94% / 94% / 94% | 74% / 74% / 74% |
| conversion rate (-25% / +25%) | 0 pp | 47% / 47% / 47% | 83% / 83% / 83% | 0% / 0% / 0% | 49% / 49% / 49% | 0% / 0% / 0% | 53% / 53% / 53% | 19% / 19% / 19% | 93% / 94% / 94% | 74% / 74% / 74% |
| tense-evening chances (-25% / +25%) | 0 pp | 47% / 47% / 47% | 83% / 83% / 83% | 0% / 0% / 0% | 49% / 49% / 49% | 0% / 0% / 0% | 53% / 53% / 53% | 19% / 19% / 19% | 93% / 94% / 94% | 74% / 74% / 74% |
| L relief: book milestone (-25% / +25%) | 0 pp | 47% / 47% / 47% | 84% / 83% / 83% | 0% / 0% / 0% | 49% / 49% / 49% | 0% / 0% / 0% | 53% / 53% / 53% | 19% / 19% / 19% | 94% / 94% / 94% | 74% / 74% / 74% |
| early warning (off / at L > 35) | 0 pp | 47% / 47% / 47% | 83% / 83% / 83% | 0% / 0% / 0% | 49% / 49% / 49% | 0% / 0% / 0% | 53% / 53% / 53% | 19% / 19% / 19% | 94% / 94% / 94% | 74% / 74% / 74% |
| loan repayment window (5 days / 9 days) | 0 pp | 47% / 47% / 47% | 83% / 83% / 83% | 0% / 0% / 0% | 49% / 49% / 49% | 0% / 0% / 0% | 53% / 53% / 53% | 19% / 19% / 19% | 94% / 94% / 94% | 74% / 74% / 74% |
| NET factor (fixed; reference only) (-25% / +25%) | (reference) | 37% / 47% / 50% | 68% / 83% / 84% | 2% / 0% / 0% | 47% / 49% / 53% | 0% / 0% / 0% | 4% / 53% / 93% | 74% / 19% / 2% | 93% / 94% / 93% | 96% / 74% / 36% |

- **Strongest levers:** H (as designed), rent and starting cash (through book-heavy and careless), and the S
  sleep-recovery shares (through the grinder's stress goal).
- **Stress numbers barely move careful players' endings.** No stress row changes imperfect careful's best by more
  than 2 points, which is the L-arc finding again: their stress goal isn't at risk.
- **The new v0.6 numbers** (support sizes and conditions, warning, exhausted sleep, moving-in cost, relief evening)
  each move ≤ 6 points, all through the grinder. A ±25% moving-in cost moves endings ≤ 1 point (its share
  effect is in §6 and §15).

## 14. Comparison with round 4

Round 4 (spec v0.5, `SIM_REPORT_round4.md`): starting cash $1,400, H = 57.5 h, starting L 10, stress numbers tuned to the edges of their grids, no support, warning or moving in. Round 5: the tuned v0.6 config. Both: with effects, story job declinable, 2,000 seeds. Round 4's tuned stress numbers are in §1 (last table).

| Policy | Parents' ending | Best | Good or better | Book finished | Pet goal | Relationship goal | Stress goal | Finances good | Average T | L day 14 / 21 (median) | Peak T d29-35 | L day 42 (median) | Days at T = 100 (median) | End value (median) | Urgent commission taken | Effects held |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 0% → 0% | 34% → 47% | 55% → 83% | 43% → 49% | 70% → 93% | 80% → 88% | 83% → 100% | 99% → 100% | 17 → 12 | 0 / 0 → 2 / 0 | 62 → 48 | 18 → 0 | 0 → 0 | 2,561 → 2,179 | 67% → 64% | 8.9 → 10.5 |
| Ideal careful | 0% → 0% | 56% → 66% | 90% → 99% | 58% → 67% | 100% → 100% | 97% → 100% | 90% → 100% | 99% → 99% | 15 → 11 | 0 / 0 → 0 / 0 | 61 → 47 | 12 → 0 | 0 → 0 | 2,611 → 2,139 | 70% → 66% | 9.1 → 10.7 |
| Book-heavy | 4% → 4% | 46% → 53% | 46% → 53% | 100% → 100% | 100% → 100% | 94% → 100% | 57% → 100% | 57% → 53% | 15 → 9 | 0 / 0 → 0 / 0 | 50 → 40 | 35 → 2 | 0 → 0 | 865 → 812 | 48% → 47% | 9.1 → 10.3 |
| Grinder | 1% → 1% | 0% → 0% | 0% → 0% | 0% → 0% | 0% → 0% | 0% → 0% | 0% → 6% | 96% → 96% | 73 → 72 | 19 / 21 → 15 / 24 | 100 → 100 | 83 → 63 | 13 → 10 | 3,117 → 3,492 | 46% → 51% | 7.3 → 8.3 |
| Careless | 62% → 55% | 0% → 0% | 0% → 0% | 0% → 0% | 0% → 0% | 0% → 0% | 1% → 6% | 8% → 9% | 34 → 40 | 6 / 7 → 22 / 22 | 99 → 85 | 99 → 81 | 3 → 0 | -378 → -255 | 70% → 70% | 7.6 → 7.7 |
| Greedy-optimal* | 1% → 1% | 0% → 0% | 0% → 0% | 0% → 0% | 0% → 0% | 0% → 0% | 0% → 0% | 98% → 98% | 66 → 69 | 30 / 34 → 35 / 42 | 100 → 100 | 98 → 86 | 13 → 13 | 3,431 → 3,293 | 86% → 85% | 7.3 → 7.2 |

Round 5 is easier for every careful-type policy:
- imperfect careful's best is 34% → 47% and good or better 55% → 83%;
- ideal careful's best is 56% → 66%.
The reasons: the pet goal (70% → 93%: no more illness-care slips), the stress goal (83% → 100%) and the reset stress
numbers (round 4 tuned them to grid edges; v0.6 restarts from the spec, inside guardrails). The week-5 peak fell
from 62 to 48.

## 15. Recommended changes and re-run

The changes live in `data/economy.recommended.yaml` as an overlay on the tuned config. They are **not** merged into `economy.yaml`, pending the owner's review.

| Config key | Tuned value | Recommended | Why | Expected effect |
|---|---|---|---|---|
| `moving_in.cost` | 1000 | 650 | Imperfect careful moves in in 25% of its good-or-better runs (target 40-60%). Its median cash on day 40 is about $1,370, below the $1,750 threshold (cost + $750). At $650 (threshold $1,400) the option opens in about 40% of runs, and no run that moves in loses its money goal. | Imperfect careful moves in in ~45% of its good-or-better runs; ideal careful ~45%; book-heavy stays near 0-3% (spec: expected low). Endings unchanged (best/good+ within 1 point). |
| `stress.long.payment_arrives, her_good_week, runway_low, her_crunch_day` | -2, -3, 1, 1 | -1.5, -1.5, 2, 2 | Careful players' L falls from 25 to ~0 by day 14 and stays there (median L on day 14 1.5, target 12-20), because the reliefs (payments -36 L per run, her good weeks -15) outweigh the loads. No single parameter in the search moves it far enough, so the one-at-a-time search keeps the current values. Moved together, the four values give a slower settling-in and a higher week-5 peak. | Imperfect careful: median L on day 14 ~10 (target 12-20), week-5 peak T ~54 (target 55-75), average T ~17; endings unchanged. Ideal careful peak ~52 (target 50-70: met). Cost: grinder's median days at T = 100 rise from 10 to ~15 (target <= 5, already missed); its L >= 40 on day 42 rises toward the >= 80% target. Days 21 and 42 stay at L ~0. |

**Result:** 32 of 44 comparable targets met (tuned config: 30 of the same 44; the urgent-forced and trap-check rows are not re-run).

Two changes, both inside the guardrails. Both were tried on 1,000 seeds, then run on 2,000 here. The urgent
commission's word count was also tried (3,000–6,000) and left out, because no value meets both of its targets
(§16 issue 4).

### Acceptance targets with the recommendations

Main variant (with effects, story job declinable): **32 of 44 met.** The right-hand columns repeat the check with the story job always taken. (The urgent-commission-forced and trap-check rows need runs this re-run doesn't have.)

| Policy | Target | Result (declinable) | Met | Result (always taken) | Met |
|---|---|---|---|---|---|
| Imperfect careful | Finishes book ~40-50% | 48.4% | yes | 42.8% | yes |
| Imperfect careful | Best ~35-45% | 45.8% | **no** | 40.5% | yes |
| Imperfect careful | Good or better ~70-80% | 83.5% | **no** | 81.0% | **no** |
| Imperfect careful | Parents' ending <= 8% | 0.2% | yes | 0.1% | yes |
| Imperfect careful | Moves in together in 40-60% of its good-or-better runs | 45.9% | yes | 47.4% | yes |
| Ideal careful | Parents' ending <= 2% | 0.0% | yes | 0.0% | yes |
| Book-heavy | Finishes book >= 95% | 100.0% | yes | 100.0% | yes |
| Book-heavy | Best ~45-55% | 52.8% | yes | 54.6% | yes |
| Book-heavy | Good or better = best (good ending <= 2%) | 0.0% | yes | 0.0% | yes |
| Book-heavy | Parents' ending or poor finances 15-30% | 19.6% | yes | 18.5% | yes |
| Grinder | Finishes book ~0% (<= 2%) | 0.0% | yes | 0.0% | yes |
| Grinder | Best 0% | 0.0% | yes | 0.0% | yes |
| Grinder | Good or better <= 10% | 0.0% | yes | 0.0% | yes |
| Grinder | Parents' ending <= 5% | 1.9% | yes | 1.9% | yes |
| Careless | Finishes book ~0-5% | 0.0% | yes | 0.0% | yes |
| Careless | Best ~0% (<= 2%) | 0.0% | yes | 0.0% | yes |
| Careless | Good or better <= 10% | 0.0% | yes | 0.0% | yes |
| Careless | Parents' ending or poor finances >= 60% | 79.5% | yes | 80.0% | yes |
| Greedy-optimal* | Best 0% | 0.0% | yes | 0.0% | yes |
| Greedy-optimal* | Good or better 0% | 0.0% | yes | 0.0% | yes |
| Imperfect careful | L arc: median L on day 14 12-20 (settling in) | 10.5 | **no** | 11.5 | **no** |
| Imperfect careful | L arc: median L on day 21 8-16 (the good day) | 1.5 | **no** | 2.0 | **no** |
| Imperfect careful | L arc: median peak T in days 29-35 55-75 | 52.8 | **no** | 53.6 | **no** |
| Imperfect careful | L arc: median L on day 42 12-28 | 0.0 | **no** | 0.0 | **no** |
| Imperfect careful | S above 30 on >= 3 days of week 5 in >= 60% of runs | 56.5% | **no** | 56.9% | **no** |
| Imperfect careful | Misses the stress goal in 10-15% of runs | 1.1% | **no** | 1.1% | **no** |
| Ideal careful | Meets the stress goal in >= 90% of runs | 99.9% | yes | 100.0% | yes |
| Ideal careful | Median peak T in days 29-35 50-70 | 51.0 | yes | 51.3 | yes |
| Book-heavy | Meets the stress goal in >= 60% of runs | 98.6% | yes | 98.8% | yes |
| Grinder | Average T 60-85 | 77.2 | yes | 77.3 | yes |
| Grinder | L >= 40 on day 42 in >= 80% of runs | 98.1% | yes | 98.2% | yes |
| Grinder | Fails the stress goal in >= 80% of runs | 99.4% | yes | 99.4% | yes |
| Grinder | Median days at T = 100 <= 5 (no plateau) | 15 days | **no** | 15 days | **no** |
| Imperfect careful | Lowest cash in days 28-35 in >= 60% of runs | 63.4% | yes | 67.0% | yes |
| Imperfect careful | Holds 7-9 effects at the end | 10.6 | **no** | 10.6 | **no** |
| Effects | No single offered effect in > 70% of top-decile runs (any policy) | highest: deposit_terms for careless, 70% | **no** | highest: deposit_terms for careless, 72% | **no** |
| Imperfect careful | CAT tool picked 40-60% of the time when offered | 40% | yes | 39% | **no** |
| Effects | No dead effects | none | yes | none | yes |
| Effects | Every shop item bought by a value-based policy in >= 10% of runs | all | yes | all | yes |
| Imperfect careful | Effect boost: average +5-12% | +6.2% | yes | +6.1% | yes |
| Imperfect careful | Effect boost: last 5 workdays +10-20% | +6.5% | **no** | +6.5% | **no** |
| Imperfect careful | Feedback: longest gap without a job payment <= 10 days in >= 80% of runs | 82% | yes | 81% | yes |
| Imperfect careful | Story job accepted in >= 70% of runs (declinable) | 90% | yes | 100% | yes |
| Imperfect careful | Accepts client C's urgent commission in 50-80% of runs | 62% | yes | 62% | yes |

### Endings with the recommendations

Tier shares of all runs; goal rates over all runs (a parents' run is measured up to its last day). "Most missed" counts runs that did not end with the parents. *Greedy-optimal is search-based and reads the run's future offers.

### With effects, story job declinable (main)

| Policy | Best | Good | Mixed | Hard | Parents | Good or better | Goal: pet | Goal: relationship | Goal: book | Goal: stress | Goal: finances | Most missed goal (share of all runs) | Book near-finished |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 46% | 38% | 14% | 3% | 0% | 84% | 93% | 89% | 48% | 99% | 99% | book (51%) | 32% |
| Ideal careful | 66% | 33% | 1% | 0% | 0% | 99% | 100% | 100% | 67% | 100% | 99% | book (33%) | 26% |
| Book-heavy | 53% | 0% | 43% | 0% | 4% | 53% | 100% | 100% | 100% | 99% | 53% | finances (43%) | 0% |
| Grinder | 0% | 0% | 0% | 98% | 2% | 0% | 0% | 0% | 0% | 1% | 94% | book (98%) | 0% |
| Careless | 0% | 0% | 0% | 37% | 63% | 0% | 0% | 0% | 0% | 0% | 6% | book (37%) | 0% |
| Greedy-optimal* | 0% | 0% | 0% | 98% | 2% | 0% | 0% | 0% | 0% | 0% | 96% | book (98%) | 0% |

Money tiers (with effects, story job declinable): good = no debt and end value ≥ $750; okay = no debt, less; poor = a loan or deferred rent still open on day 42.

| Policy | Money: good | Money: okay | Money: poor | Money: parents | Parents or poor | Loan taken | Loan after day 35 | Loan open on day 42 |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 99% | 0% | 0% | 0% | 1% | 1% | 1% | 0% |
| Ideal careful | 99% | 0% | 1% | 0% | 1% | 2% | 1% | 1% |
| Book-heavy | 53% | 27% | 16% | 4% | 20% | 24% | 23% | 16% |
| Grinder | 94% | 2% | 2% | 2% | 4% | 5% | 4% | 2% |
| Careless | 6% | 14% | 17% | 63% | 80% | 82% | 75% | 17% |
| Greedy-optimal* | 96% | 1% | 2% | 2% | 3% | 5% | 4% | 2% |

### With effects, story job always taken

| Policy | Best | Good | Mixed | Hard | Parents | Good or better | Goal: pet | Goal: relationship | Goal: book | Goal: stress | Goal: finances | Most missed goal (share of all runs) | Book near-finished |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 40% | 41% | 16% | 3% | 0% | 81% | 92% | 87% | 43% | 99% | 99% | book (57%) | 33% |
| Ideal careful | 60% | 40% | 1% | 0% | 0% | 99% | 100% | 100% | 60% | 100% | 100% | book (40%) | 30% |
| Book-heavy | 55% | 0% | 42% | 0% | 3% | 55% | 100% | 100% | 100% | 99% | 55% | finances (42%) | 0% |
| Grinder | 0% | 0% | 0% | 98% | 2% | 0% | 0% | 0% | 0% | 1% | 94% | book (98%) | 0% |
| Careless | 0% | 0% | 0% | 38% | 62% | 0% | 0% | 0% | 0% | 0% | 6% | book (38%) | 0% |
| Greedy-optimal* | 0% | 0% | 0% | 98% | 2% | 0% | 0% | 0% | 0% | 0% | 97% | book (98%) | 0% |

Money tiers (with effects, story job always taken): good = no debt and end value ≥ $750; okay = no debt, less; poor = a loan or deferred rent still open on day 42.

| Policy | Money: good | Money: okay | Money: poor | Money: parents | Parents or poor | Loan taken | Loan after day 35 | Loan open on day 42 |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 99% | 0% | 0% | 0% | 1% | 1% | 1% | 0% |
| Ideal careful | 100% | 0% | 0% | 0% | 0% | 1% | 1% | 0% |
| Book-heavy | 55% | 27% | 15% | 3% | 18% | 22% | 22% | 15% |
| Grinder | 94% | 2% | 2% | 2% | 4% | 5% | 4% | 2% |
| Careless | 6% | 14% | 18% | 62% | 80% | 82% | 76% | 18% |
| Greedy-optimal* | 97% | 0% | 1% | 2% | 2% | 4% | 3% | 1% |

### L arc and moving in with the recommendations

| Policy | L d14 (median) | L d21 | Peak T d29-35 | L d42 | Moved in, of good-or-better |
|---|---|---|---|---|---|
| Imperfect careful | 10 | 2 | 53 | 0 | 46% |
| Ideal careful | 9 | 0 | 51 | 0 | 45% |
| Book-heavy | 6 | 0 | 44 | 11 | 3% |
| Grinder | 19 | 32 | 100 | 92 | - |
| Careless | 27 | 29 | 100 | 100 | - |

### Stress with the recommendations

| Policy | Average T | Peak T d29-35 (median) | L on day 42 (median) | L >= 40 on day 42 | Days T > 70 | Days at T = 100 (median) | Avg T d36-42 | Conversion days | Conversion-cap days | S moved into L | Illness days | Stress goal met |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 17.0 | 53 | 0 | 1% | 0.2 | 0 | 10 | 0.0 | 0.0 | 0.0 | 0.00 | 99% |
| Ideal careful | 14.9 | 51 | 0 | 0% | 0.1 | 0 | 6 | 0.0 | 0.0 | 0.0 | 0.00 | 100% |
| Book-heavy | 12.5 | 44 | 11 | 2% | 0.0 | 0 | 13 | 0.0 | 0.0 | 0.0 | 0.00 | 99% |
| Grinder | 77.2 | 100 | 92 | 98% | 25.8 | 15 | 97 | 4.4 | 4.1 | 6.7 | 2.66 | 1% |
| Careless | 48.4 | 100 | 100 | 100% | 10.4 | 4 | 93 | 0.0 | 0.0 | 0.0 | 0.89 | 0% |

![Stress over time, recommended](charts/stress_over_time_recommended_round5.png)

![Cash over time, recommended](charts/cash_over_time_recommended_round5.png)

- **Moving-in cost $650** meets the moving-in target (25% → 46% of imperfect careful's good-or-better runs). No other
  row changes.
- **The joint L move** is the closest the guardrails get to the arc without breaking the grinder:
  - imperfect careful's L on day 14 1.5 → 10.5 (band 12–20); its week-5 peak 48 → 53 (band 55–75); average T 12 → 17;
  - ideal careful's peak 47 → 51 (in band); the grinder's L ≥ 40 on day 42 77% → 98% (in band);
  - costs: the grinder's plateau 10 → 15 days, imperfect careful's "S > 30 on ≥ 3 days" 61% → 57%, and its CAT pick
    rate 50% → 40% (band edge).
  Days 21 and 42 stay at L 0–2.
The one-at-a-time stress search can't find this point, because no single value improves the score on its own.

## 16. Open issues

**Owner decisions and questions**
1. **The L arc can't be reached inside the guardrails.** For careful players, L reaches 0 by day 14–21 and stays
   there, so the day-21 (8–16) and day-42 (12–28) checkpoints fail. The week-5 peak (55–75) and the stress-goal
   misses (10–15%) fail with them.
   - The most L-loading corner of the guardrails (every relief at its smallest, every load and conversion setting
     at its largest; 1,000 seeds) gives imperfect careful L 13.5 on day 14 (in band), 4.5 on day 21, a peak of 58
     (in band) and 6 on day 42. The grinder then sits at T = 100 for 27 days.
   - The cause: L only rises through money trouble, missed weeks and conversion. Careful players have none of these
     after week 1, while payments (−2 L each) and good weeks keep pulling L down.
   - Options:
     - (a) a floor or slower decay for L, e.g. calm days and payments relieve only above some level;
     - (b) a steady L source in weeks 3 and 6 (story events, the move, her lease talk);
     - (c) lower checkpoints for days 21 and 42;
     - (d) wider guardrails for the payment relief.
   Design call.
2. **Moving-in threshold vs. careful players' savings.** At $1,000 (threshold $1,750), 25% of imperfect careful's
   good-or-better runs move in. $650 gives 46% (overlay). Lowering the $750 margin instead would do the same, but it
   is tied to the finance-good bar here (see DECISIONS). Which lever do you prefer?
3. **The grinder's two stress rows conflict.** L ≥ 40 on day 42 (≥ 80%) and ≤ 5 days at T = 100 pull in opposite
   directions: every move that raises the grinder's L lengthens its plateau, and its median S alone is 71–80 on
   days 30–32.
   Drop or relax the plateau row, or cap S (structural)?
4. **The urgent commission's targets conflict.** Imperfect careful accepts 50–80% and the forced cost to best is
   ≤ 5 points. At 4,500 words: 81% / 4.5 points. At 4,750: 79% / 5.2. At 6,000 (tuned): 64% / 11.5. Which target
   gives way, or should the rate premium rise (+25% now)?
5. **The trap check passes on 4 runs.** Imperfect careful enters L ≥ 40 before day 36 in 4 of 2,000 runs. All of
   them recover, so the row is met, but it says little. The early warning fires in 3% of its runs, so its response
   can't be measured either. Both depend on issue 1.
6. **Effects held 10.5 (target 7–9).** Shop items count as held. The reading nook is bought in 100% of careful runs:
   $80 for −0.5 L a day. Should shop items count toward 7–9, or should the nook cost more (as with round 4's desk)?
7. **The long walk is picked 0% by careful players** (2 h every Sunday). It isn't dead by the rule (book-heavy picks
   it 19%). Shorten it to 1 h, or leave it as a book-heavy choice?
8. **Deposit terms in 72% of careless's top decile** (limit 70%). Careless picks at random. For it, the top decile is
   the runs where cash-flow luck avoided the parents. Should the "no single effect > 70%" row cover only the
   value-based policies?
9. **The late-game effect boost is +7.6%** (target +10–20%; round 4: +10.7%, before the specialist niche fell to
   +10%). Is the target still right?

**Interpretation choices (sim)**
- Exhausted sleep adds 0.15 to the night's share (0.30 + 0.15 with a full night at S > 70).
- The day-33 relief evening is −3 L only, with no hours and no evening credit, if the day-32 evening was met.
- Support events are checked at the end of the day and applied the next day. "She notices" forces a ≥ 2 h evening
  with her that is never tense and counts as an evening with her. Nothing fires on day 42.
- Early warning: the first day with L > 30. The response is a lighter next day: no random offers, ≤ 6 paid hours,
  2 h with her if she is free (or at the weekend), and no imperfect-careful slips. Imperfect careful answers it
  with a 50% roll per (seed, policy).
- Moving in: decided on the morning of day 40 after payments. The relationship check uses closed weeks 1–5. The
  threshold is the moving-in cost plus the finance-good bar. Careless moves in with a 70% chance when it can.
- The savings valuation is a piecewise utility of the policy's projected day-40 cash. It applies before day 40, to
  effect values and shop prices. Greedy-optimal keeps full value.
- The long walk takes 2 h of effect time every Sunday. The reading nook gives −0.5 L on days with ≥ 1 h of leisure.
- Alternation stop: stable, or a cycle's cash equals a value seen before its own starting cash, or 3 cycles. Here
  both cycles chose $1,400, so cycle 2 stopped the loop.
- The stress search scores all §9.3 ending rows of imperfect careful, ideal careful and book-heavy (moving in and
  book rows included).
- The support-off / warning-off trap re-runs judge the seeds that still enter the state before day 36 in that
  variant.
- Round-4 numbers in §1 and §14 come from `sim/reports/round4_headline.yaml` (extracted from the round-4 results).
