# Paws & Paychecks: economy simulation report — round 6 (spec v0.7)

> Archived in round 7 (spec v0.8). The overlay this report mentions, `data/economy.recommended.yaml`, was deleted in round 7: v0.8 fixes the conversion threshold at 40 (§10.1). Charts are the `_round6` files.

This report covers round 6 of the economy simulation, specified in `design/SIM_BASELINE.md` §10 (v0.7).
- **What ran:** six policies × {with effects, no effects} × {story job declinable, always taken}, plus client C's
  urgent commission always taken. Also:
  - stress ↔ starting-cash cycles from the v0.7 spec stress values (round 5's tuning is not the start point), then
    the H, moving-in cost, cash re-check and CAT-price searches;
  - the §7.10 variant: "her only", "both required" and "period off", plus four levers of the period;
  - the failure and trap analysis with five rescue actions, plus re-runs with the support events and the early
    warning switched off;
  - a 49-row sensitivity sweep (plus the fixed NET reference row), with new rows for the floor and the good day;
  - a re-run with the recommended overlay.
- **What's new in v0.7:**
  - the L floor: until day 35, everyday reliefs stop at 25 and event reliefs at 15, with a drift back to 25; from
    day 36, everyday reliefs stop at 10;
  - the day-21 good day; payment relief −1; conversion at 40 / 0.35 / cap 3; the early warning at L > 35;
  - client C pays the urgent commission within 5 days; moving-in cost searched in $650–1,000;
  - the reading nook at $150 and the long walk at 1 h; L reliefs valued against the floor; the new targets.
- **Where things live:** economy numbers in `data/economy.yaml` (tuned values carry "[tuned round 6; spec X]"),
  the variant under `experiment` (off by default), the recommended overlay in `data/economy.recommended.yaml`.
  Owner questions and interpretation choices are in §17.

**Headlines**
- **The L arc is reached.** Imperfect careful holds at the floor (median L 25 on day 14), dips to 22 on day 21,
  peaks at T 74 in week 5 and ends at L 18 (all four checkpoints met; round 5 met none). Average T is 32 (round 5:
  12). The floor does the work: it wastes 34% of the payment relief and 38% of the calm-day relief.
- **Endings are in their bands:** imperfect careful best 42%, good or better 79%, book 45%, parents 0%; it misses
  the stress goal in 13% of runs (target 10–15%). The main variant meets **43 of 49** targets (round 5: 31 of 46).
- **The week-5 resolution depends on the support events.** 95% of imperfect careful's runs reach L ≥ 40 before
  day 36 (median day 29); 97% recover, but only 11% with the support events off (good or better 78% → 22%).
  "She notices" fires in 95% of its runs. Support is meant to be earned and rare (DECISIONS); here it is the norm.
- **Tuning:** starting cash **$1,300** (round 5: $1,400), **H = 57.5 h**, moving-in cost **$1,000** (in band at 43%),
  CAT **$50**. 23 of 30 stress numbers moved, 17 of them to a guardrail edge. The search moved the conversion
  threshold back from 40 to 60, where careful players never convert (§17 issue 2; the overlay restores 40).
- **Misses:** S above 30 on ≥ 3 days of week 5 (48%, target ≥ 60%), ideal careful's peak (72, target 50–70), the
  urgent commission's cost (13.1 points, target ≤ 10) and move-in gain (+5.0, just under 5), Sunday brunch (dead)
  and the reading nook (bought in 0–1% of value-based runs).
- **The §7.10 variant is worse than the default** at this config, and the period fires too often (69% of imperfect
  careful's runs, target 20–40%). With the period off, good or better falls to 63% (dependence check failed).
  Not adopted, as the spec says.

Reproduce with `python -m sim.run --all` (2,000 seeds per policy and variant; deterministic per (config, policy, seed)). Earlier rounds: `SIM_REPORT_round1.md`, `SIM_REPORT_round2.md`, `SIM_REPORT_round3.md`, `SIM_REPORT_round4.md`, `SIM_REPORT_round5.md`.

Sections: 1 Tuning · 2 Endings and money tiers · 3 Stress · 4 The L arc with the floor · 5 Week 5 · 6 Moving in ·
7 The §7.10 variant · 8 Money, stress, time · 9 Acceptance targets · 10 Cash charts · 11 Effects · 12 Clients,
story job, slips · 13 Failure and traps · 14 Sensitivity · 15 Comparison with round 5 · 16 Recommended changes
and re-run · 17 Open issues

## 1. Tuning: stress and cash (alternating), H, moving-in cost, cash re-check, CAT price

- **Starting cash (after day-1 rent): $1,300** (after the cycles and the tie-break: $1,300).
- **Book: H = 57.5 hours** of hard chapters left (±5% per run: 54.6–60.4 h). With a whole book of 215 h (sim choice), the implied starting progress is **73%**.
- **Moving-in cost: $1,000** (searched $650–1,000, step $50).
- **CAT tool: $50/week.**
- **Stress/cash cycles: 3**; stopped because a cycle repeated a cash value seen before (tie-break applied); the stress numbers are the last cycle's. Cash values seen: $1,400, $1,300, $1,300, $1,300. **Tie-break** (§10.3: more §9.3 ending targets met in the last cash search; tied, the lower cash): **$1,300**.

Order (§10.3): stress search ↔ starting-cash search (at most 3 cycles, tie-break) → H → moving-in cost → starting cash again → CAT price. Stress numbers start from the v0.7 spec values (§7.1), not round 5's.

**Stress search.** One coordinate pass per cycle: each parameter in turn, in §7.6's suggested order, over the values listed, with the others fixed, at the cycle's current starting cash. **Guardrails:** every value tried is within ½×–2× its spec value (the week-5 event sizes within their listed ranges), and no relief is 0 (checked by a unit test). Each point runs imperfect careful, ideal careful, book-heavy and grinder, with effects and the story job declinable, 600 seeds. A value is chosen by the smallest total distance to the §7.6 targets **plus the §9.3 ending rows of imperfect careful, ideal careful and book-heavy** (shares in points of 100%, stress levels in points of 100, days at T = 100 in points of 42), then by targets met, then by closeness to the current value. The trap check (§7.6, last row) needs the rescue runs and is checked only in §8.

**Cash search.** 800–2,400 in steps of 100; each point runs the five player policies, 2,000 seeds. Scored on the §9.3 rows except book-finish (H sets those), plus imperfect careful's low-point target: most met, then smallest distance, then lower cash.

### Cycle 1: stress pass at $1,400, then cash → $1,300

Stress parameters moved in this pass: `words`, `extra_care_hours`, `broken_night_hours`, `busy_day_threshold`, `busy_day_hour`, `threshold`, `daily_cap`, `sleep_recovery_short`, `exhausted_sleep_extra`, `runway_low`, `runway_very_low`, `rent_due`, `her_crunch_day`, `payment_arrives`, `book_milestone`, `good_day`, `relief_evening`, `short_relief`, `short_relief`, `tense_chance`, `pet_extra_hours`.

| Parameter | Before | Chosen | Values tried | §7.6 met | §7.6 + endings met | Distance |
|---|---|---|---|---|---|---|
| `week5.urgent_commission.words` | 4000 | **6000** (moved) | 3000, 4000, 5000, 6000 | 7/15 | 12/25 | 1.183 |
| `week5.illness.extra_care_hours` | 2 | **3** (moved) | 1, 1.5, 2, 2.5, 3 | 7/15 | 13/25 | 0.995 |
| `week5.illness.broken_night_hours` | 2 | **4** (moved) | 1, 2, 3, 4 | 8/15 | 15/25 | 0.812 |
| `stress.short.busy_day_threshold` | 13 | **11** (moved) | 11, 12, 13, 14, 15 | 8/15 | 15/25 | 0.792 |
| `stress.short.busy_day_hour` | 1 | **2** (moved) | 0.5, 1, 1.5, 2 | 8/15 | 15/25 | 0.658 |
| `stress.conversion.threshold` | 40 | **60** (moved) | 30, 35, 40, 45, 50, 60 | 8/15 | 15/25 | 0.648 |
| `stress.conversion.share` | 0.35 | **0.35** | 0.2, 0.25, 0.35, 0.5, 0.7 | 8/15 | 15/25 | 0.648 |
| `stress.conversion.daily_cap` | 3 | **1.5** (moved) | 1.5, 2, 3, 4, 6 | 8/15 | 15/25 | 0.604 |
| `stress.short.sleep_recovery_full` | 0.3 | **0.3** | 0.15, 0.2, 0.3, 0.4, 0.5 | 8/15 | 15/25 | 0.604 |
| `stress.short.sleep_recovery_short` | 0.15 | **0.25** (moved) | 0.1, 0.15, 0.2, 0.25, 0.3 | 8/15 | 15/25 | 0.445 |
| `stress.short.exhausted_sleep_extra` | 0.15 | **0.3** (moved) | 0.075, 0.1, 0.15, 0.2, 0.3 | 8/15 | 15/25 | 0.421 |
| `stress.long.runway_low` | 2 | **1** (moved) | 1, 1.5, 2, 3, 4 | 9/15 | 16/25 | 0.406 |
| `stress.long.runway_very_low` | 2 | **4** (moved) | 1, 2, 3, 4 | 9/15 | 16/25 | 0.397 |
| `stress.long.rent_due` | 2 | **4** (moved) | 1, 2, 3, 4 | 9/15 | 16/25 | 0.374 |
| `stress.long.her_crunch_day` | 2 | **4** (moved) | 1, 1.5, 2, 3, 4 | 8/15 | 17/25 | 0.343 |
| `stress.long.payment_arrives` | -1 | **-1.5** (moved) | -2, -1.5, -1, -0.75, -0.5 | 9/15 | 17/25 | 0.331 |
| `stress.long.book_milestone` | -8 | **-6** (moved) | -16, -12, -8, -6, -4 | 10/15 | 19/25 | 0.292 |
| `stress.long.good_day` | -6 | **-3** (moved) | -12, -9, -6, -4.5, -3 | 9/15 | 18/25 | 0.279 |
| `stress.long.her_good_week` | -1.5 | **-1.5** | -3, -2, -1.5, -1, -0.75 | 9/15 | 18/25 | 0.279 |
| `stress.long.calm_day` | -1 | **-1** | -2, -1.5, -1, -0.5 | 9/15 | 18/25 | 0.279 |
| `stress.long.relief_evening` | -3 | **-6** (moved) | -6, -4.5, -3, -1.5 | 10/15 | 19/25 | 0.268 |
| `stress.floor.drift_per_day` | 1 | **1** | 0.5, 1, 1.5, 2 | 10/15 | 19/25 | 0.268 |
| `support.she_notices.long_relief` | 12 | **12** | 6, 9, 12, 18, 24 | 10/15 | 19/25 | 0.268 |
| `support.she_notices.short_relief` | 10 | **5** (moved) | 5, 10, 15, 20 | 10/15 | 19/25 | 0.225 |
| `support.creature_comforts.long_relief` | 8 | **8** | 4, 6, 8, 12, 16 | 10/15 | 19/25 | 0.225 |
| `support.creature_comforts.short_relief` | 5 | **2.5** (moved) | 2.5, 5, 7.5, 10 | 10/15 | 19/25 | 0.198 |
| `strain.tiers.0.tense_chance` | 0.25 | **0.35** (moved) | 0.15, 0.25, 0.35, 0.5 | 10/15 | 19/25 | 0.197 |
| `strain.tiers.1.tense_chance` | 0.4 | **0.4** | 0.25, 0.4, 0.55, 0.7 | 10/15 | 19/25 | 0.197 |
| `strain.tiers.0.pet_extra_hours` | 0.25 | **0.25** | 0.125, 0.25, 0.5 | 10/15 | 19/25 | 0.197 |
| `strain.tiers.1.pet_extra_hours` | 0.5 | **0.25** (moved) | 0.25, 0.5, 0.75, 1 | 11/15 | 20/25 | 0.197 |

<details><summary>Cash search, cycle 1</summary>

| Start cash | Imp. careful parents (<=8%) | Imp. careful best (35-45%) | Imp. careful good+ (70-80%) | Imp. careful low d28-35 (>=60%) | Ideal careful parents (<=2%) | Book-heavy best (45-55%) | Book-heavy good (<=2%) | Book-heavy parents/poor (15-30%) | Grinder parents (<=5%) | Careless parents/poor (>=60%) | Met | Distance |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 800 | 2% | 26% | 50% | 70% | 1% | 8% | 0% | 60% | 48% | 96% | 9/15 | 1.634 |
| 900 | 1% | 29% | 57% | 63% | 1% | 14% | 0% | 49% | 28% | 95% | 9/15 | 1.091 |
| 1,000 | 0% | 34% | 64% | 64% | 0% | 19% | 0% | 38% | 16% | 93% | 9/15 | 0.658 |
| 1,100 | 0% | 35% | 68% | 65% | 0% | 27% | 0% | 30% | 7% | 92% | 10/15 | 0.297 |
| 1,200 | 0% | 37% | 71% | 65% | 0% | 37% | 0% | 24% | 3% | 89% | 13/15 | 0.110 |
| 1,300 **(chosen)** | 0% | 38% | 73% | 63% | 0% | 46% | 0% | 18% | 1% | 87% | 15/15 | 0.000 |
| 1,400 | 0% | 40% | 76% | 63% | 0% | 55% | 0% | 12% | 0% | 84% | 13/15 | 0.028 |
| 1,500 | 0% | 41% | 78% | 63% | 0% | 64% | 0% | 9% | 0% | 80% | 13/15 | 0.150 |
| 1,600 | 0% | 42% | 80% | 63% | 0% | 72% | 0% | 6% | 0% | 75% | 13/15 | 0.253 |
| 1,700 | 0% | 43% | 81% | 62% | 0% | 77% | 0% | 4% | 0% | 68% | 11/15 | 0.389 |
| 1,800 | 0% | 44% | 82% | 61% | 0% | 84% | 0% | 2% | 0% | 62% | 11/15 | 0.527 |
| 1,900 | 0% | 44% | 82% | 61% | 0% | 89% | 0% | 1% | 0% | 56% | 10/15 | 0.680 |
| 2,000 | 0% | 45% | 83% | 60% | 0% | 92% | 0% | 1% | 0% | 48% | 8/15 | 0.839 |
| 2,100 | 0% | 46% | 83% | 58% | 0% | 94% | 0% | 1% | 0% | 41% | 8/15 | 0.977 |
| 2,200 | 0% | 46% | 83% | 57% | 0% | 95% | 0% | 1% | 0% | 35% | 8/15 | 1.100 |
| 2,300 | 0% | 46% | 84% | 56% | 0% | 97% | 0% | 0% | 0% | 29% | 8/15 | 1.237 |
| 2,400 | 0% | 46% | 84% | 54% | 0% | 97% | 0% | 0% | 0% | 23% | 8/15 | 1.330 |

</details>

### Cycle 2: stress pass at $1,300, then cash → $1,300

Stress parameters moved in this pass: `words`, `busy_day_threshold`, `sleep_recovery_full`, `book_milestone`, `good_day`, `long_relief`, `tense_chance`.

| Parameter | Before | Chosen | Values tried | §7.6 met | §7.6 + endings met | Distance |
|---|---|---|---|---|---|---|
| `week5.urgent_commission.words` | 6000 | **5000** (moved) | 3000, 4000, 5000, 6000 | 10/15 | 19/25 | 0.238 |
| `week5.illness.extra_care_hours` | 3 | **3** | 1, 1.5, 2, 2.5, 3 | 10/15 | 19/25 | 0.238 |
| `week5.illness.broken_night_hours` | 4 | **4** | 1, 2, 3, 4 | 10/15 | 19/25 | 0.238 |
| `stress.short.busy_day_threshold` | 11 | **12** (moved) | 11, 12, 13, 14, 15 | 11/15 | 20/25 | 0.216 |
| `stress.short.busy_day_hour` | 2 | **2** | 0.5, 1, 1.5, 2 | 11/15 | 20/25 | 0.216 |
| `stress.conversion.threshold` | 60 | **60** | 30, 35, 40, 45, 50, 60 | 11/15 | 20/25 | 0.216 |
| `stress.conversion.share` | 0.35 | **0.35** | 0.2, 0.25, 0.35, 0.5, 0.7 | 11/15 | 20/25 | 0.216 |
| `stress.conversion.daily_cap` | 1.5 | **1.5** | 1.5, 2, 3, 4, 6 | 11/15 | 20/25 | 0.216 |
| `stress.short.sleep_recovery_full` | 0.3 | **0.15** (moved) | 0.15, 0.2, 0.3, 0.4, 0.5 | 11/15 | 20/25 | 0.211 |
| `stress.short.sleep_recovery_short` | 0.25 | **0.25** | 0.1, 0.15, 0.2, 0.25, 0.3 | 11/15 | 20/25 | 0.211 |
| `stress.short.exhausted_sleep_extra` | 0.3 | **0.3** | 0.075, 0.1, 0.15, 0.2, 0.3 | 11/15 | 20/25 | 0.211 |
| `stress.long.runway_low` | 1 | **1** | 1, 1.5, 2, 3, 4 | 11/15 | 20/25 | 0.211 |
| `stress.long.runway_very_low` | 4 | **4** | 1, 2, 3, 4 | 11/15 | 20/25 | 0.211 |
| `stress.long.rent_due` | 4 | **4** | 1, 2, 3, 4 | 11/15 | 20/25 | 0.211 |
| `stress.long.her_crunch_day` | 4 | **4** | 1, 1.5, 2, 3, 4 | 11/15 | 20/25 | 0.211 |
| `stress.long.payment_arrives` | -1.5 | **-1.5** | -2, -1.5, -1, -0.75, -0.5 | 11/15 | 20/25 | 0.211 |
| `stress.long.book_milestone` | -6 | **-4** (moved) | -16, -12, -8, -6, -4 | 10/15 | 19/25 | 0.203 |
| `stress.long.good_day` | -3 | **-4.5** (moved) | -12, -9, -6, -4.5, -3 | 11/15 | 20/25 | 0.203 |
| `stress.long.her_good_week` | -1.5 | **-1.5** | -3, -2, -1.5, -1, -0.75 | 11/15 | 20/25 | 0.203 |
| `stress.long.calm_day` | -1 | **-1** | -2, -1.5, -1, -0.5 | 11/15 | 20/25 | 0.203 |
| `stress.long.relief_evening` | -6 | **-6** | -6, -4.5, -3, -1.5 | 11/15 | 20/25 | 0.203 |
| `stress.floor.drift_per_day` | 1 | **1** | 0.5, 1, 1.5, 2 | 11/15 | 20/25 | 0.203 |
| `support.she_notices.long_relief` | 12 | **12** | 6, 9, 12, 18, 24 | 11/15 | 20/25 | 0.203 |
| `support.she_notices.short_relief` | 5 | **5** | 5, 10, 15, 20 | 11/15 | 20/25 | 0.203 |
| `support.creature_comforts.long_relief` | 8 | **12** (moved) | 4, 6, 8, 12, 16 | 11/15 | 20/25 | 0.202 |
| `support.creature_comforts.short_relief` | 2.5 | **2.5** | 2.5, 5, 7.5, 10 | 11/15 | 20/25 | 0.202 |
| `strain.tiers.0.tense_chance` | 0.35 | **0.35** | 0.15, 0.25, 0.35, 0.5 | 11/15 | 20/25 | 0.202 |
| `strain.tiers.1.tense_chance` | 0.4 | **0.55** (moved) | 0.25, 0.4, 0.55, 0.7 | 11/15 | 20/25 | 0.198 |
| `strain.tiers.0.pet_extra_hours` | 0.25 | **0.25** | 0.125, 0.25, 0.5 | 11/15 | 20/25 | 0.198 |
| `strain.tiers.1.pet_extra_hours` | 0.25 | **0.25** | 0.25, 0.5, 0.75, 1 | 11/15 | 20/25 | 0.198 |

<details><summary>Cash search, cycle 2</summary>

| Start cash | Imp. careful parents (<=8%) | Imp. careful best (35-45%) | Imp. careful good+ (70-80%) | Imp. careful low d28-35 (>=60%) | Ideal careful parents (<=2%) | Book-heavy best (45-55%) | Book-heavy good (<=2%) | Book-heavy parents/poor (15-30%) | Grinder parents (<=5%) | Careless parents/poor (>=60%) | Met | Distance |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 800 | 1% | 29% | 57% | 70% | 1% | 9% | 0% | 55% | 36% | 96% | 9/15 | 1.336 |
| 900 | 1% | 33% | 63% | 63% | 0% | 17% | 0% | 44% | 20% | 95% | 9/15 | 0.844 |
| 1,000 | 0% | 37% | 70% | 64% | 0% | 23% | 0% | 33% | 9% | 93% | 10/15 | 0.427 |
| 1,100 | 0% | 39% | 74% | 65% | 0% | 32% | 0% | 26% | 4% | 92% | 13/15 | 0.204 |
| 1,200 | 0% | 41% | 77% | 64% | 0% | 41% | 0% | 19% | 2% | 90% | 13/15 | 0.064 |
| 1,300 **(chosen)** | 0% | 41% | 78% | 64% | 0% | 51% | 0% | 14% | 1% | 88% | 14/15 | 0.009 |
| 1,400 | 0% | 42% | 80% | 63% | 0% | 60% | 0% | 10% | 0% | 84% | 12/15 | 0.109 |
| 1,500 | 0% | 44% | 81% | 64% | 0% | 69% | 0% | 6% | 0% | 80% | 12/15 | 0.232 |
| 1,600 | 0% | 44% | 82% | 63% | 0% | 77% | 0% | 4% | 0% | 76% | 12/15 | 0.346 |
| 1,700 | 0% | 44% | 84% | 62% | 0% | 82% | 0% | 3% | 0% | 69% | 11/15 | 0.479 |
| 1,800 | 0% | 45% | 85% | 62% | 0% | 87% | 0% | 2% | 0% | 62% | 11/15 | 0.592 |
| 1,900 | 0% | 45% | 85% | 61% | 0% | 91% | 0% | 2% | 0% | 56% | 10/15 | 0.722 |
| 2,000 | 0% | 45% | 85% | 59% | 0% | 94% | 0% | 1% | 0% | 48% | 9/15 | 0.876 |
| 2,100 | 0% | 45% | 85% | 58% | 0% | 95% | 0% | 1% | 0% | 41% | 9/15 | 1.021 |
| 2,200 | 0% | 45% | 85% | 56% | 0% | 97% | 0% | 0% | 0% | 36% | 8/15 | 1.149 |
| 2,300 | 0% | 46% | 86% | 55% | 0% | 98% | 0% | 0% | 0% | 30% | 8/15 | 1.277 |
| 2,400 | 0% | 45% | 86% | 53% | 0% | 98% | 0% | 0% | 0% | 24% | 8/15 | 1.368 |

</details>

### Cycle 3: stress pass at $1,300, then cash → $1,300

Stress parameters moved in this pass: `words`, `sleep_recovery_full`, `runway_very_low`, `good_day`, `her_good_week`, `relief_evening`, `long_relief`, `tense_chance`, `tense_chance`.

| Parameter | Before | Chosen | Values tried | §7.6 met | §7.6 + endings met | Distance |
|---|---|---|---|---|---|---|
| `week5.urgent_commission.words` | 5000 | **6000** (moved) | 3000, 4000, 5000, 6000 | 11/15 | 21/25 | 0.159 |
| `week5.illness.extra_care_hours` | 3 | **3** | 1, 1.5, 2, 2.5, 3 | 11/15 | 21/25 | 0.159 |
| `week5.illness.broken_night_hours` | 4 | **4** | 1, 2, 3, 4 | 11/15 | 21/25 | 0.159 |
| `stress.short.busy_day_threshold` | 12 | **12** | 11, 12, 13, 14, 15 | 11/15 | 21/25 | 0.159 |
| `stress.short.busy_day_hour` | 2 | **2** | 0.5, 1, 1.5, 2 | 11/15 | 21/25 | 0.159 |
| `stress.conversion.threshold` | 60 | **60** | 30, 35, 40, 45, 50, 60 | 11/15 | 21/25 | 0.159 |
| `stress.conversion.share` | 0.35 | **0.35** | 0.2, 0.25, 0.35, 0.5, 0.7 | 11/15 | 21/25 | 0.159 |
| `stress.conversion.daily_cap` | 1.5 | **1.5** | 1.5, 2, 3, 4, 6 | 11/15 | 21/25 | 0.159 |
| `stress.short.sleep_recovery_full` | 0.15 | **0.3** (moved) | 0.15, 0.2, 0.3, 0.4, 0.5 | 11/15 | 21/25 | 0.159 |
| `stress.short.sleep_recovery_short` | 0.25 | **0.25** | 0.1, 0.15, 0.2, 0.25, 0.3 | 11/15 | 21/25 | 0.159 |
| `stress.short.exhausted_sleep_extra` | 0.3 | **0.3** | 0.075, 0.1, 0.15, 0.2, 0.3 | 11/15 | 21/25 | 0.159 |
| `stress.long.runway_low` | 1 | **1** | 1, 1.5, 2, 3, 4 | 11/15 | 21/25 | 0.159 |
| `stress.long.runway_very_low` | 4 | **2** (moved) | 1, 2, 3, 4 | 11/15 | 21/25 | 0.157 |
| `stress.long.rent_due` | 4 | **4** | 1, 2, 3, 4 | 11/15 | 21/25 | 0.157 |
| `stress.long.her_crunch_day` | 4 | **4** | 1, 1.5, 2, 3, 4 | 11/15 | 21/25 | 0.157 |
| `stress.long.payment_arrives` | -1.5 | **-1.5** | -2, -1.5, -1, -0.75, -0.5 | 11/15 | 21/25 | 0.157 |
| `stress.long.book_milestone` | -4 | **-4** | -16, -12, -8, -6, -4 | 11/15 | 21/25 | 0.157 |
| `stress.long.good_day` | -4.5 | **-3** (moved) | -12, -9, -6, -4.5, -3 | 12/15 | 22/25 | 0.140 |
| `stress.long.her_good_week` | -1.5 | **-0.75** (moved) | -3, -2, -1.5, -1, -0.75 | 12/15 | 22/25 | 0.132 |
| `stress.long.calm_day` | -1 | **-1** | -2, -1.5, -1, -0.5 | 12/15 | 22/25 | 0.132 |
| `stress.long.relief_evening` | -6 | **-4.5** (moved) | -6, -4.5, -3, -1.5 | 12/15 | 22/25 | 0.130 |
| `stress.floor.drift_per_day` | 1 | **1** | 0.5, 1, 1.5, 2 | 12/15 | 22/25 | 0.130 |
| `support.she_notices.long_relief` | 12 | **12** | 6, 9, 12, 18, 24 | 12/15 | 22/25 | 0.130 |
| `support.she_notices.short_relief` | 5 | **5** | 5, 10, 15, 20 | 12/15 | 22/25 | 0.130 |
| `support.creature_comforts.long_relief` | 12 | **16** (moved) | 4, 6, 8, 12, 16 | 12/15 | 22/25 | 0.129 |
| `support.creature_comforts.short_relief` | 2.5 | **2.5** | 2.5, 5, 7.5, 10 | 12/15 | 22/25 | 0.129 |
| `strain.tiers.0.tense_chance` | 0.35 | **0.5** (moved) | 0.15, 0.25, 0.35, 0.5 | 12/15 | 22/25 | 0.123 |
| `strain.tiers.1.tense_chance` | 0.55 | **0.7** (moved) | 0.25, 0.4, 0.55, 0.7 | 13/15 | 23/25 | 0.122 |
| `strain.tiers.0.pet_extra_hours` | 0.25 | **0.25** | 0.125, 0.25, 0.5 | 13/15 | 23/25 | 0.122 |
| `strain.tiers.1.pet_extra_hours` | 0.25 | **0.25** | 0.25, 0.5, 0.75, 1 | 13/15 | 23/25 | 0.122 |

<details><summary>Cash search, cycle 3</summary>

| Start cash | Imp. careful parents (<=8%) | Imp. careful best (35-45%) | Imp. careful good+ (70-80%) | Imp. careful low d28-35 (>=60%) | Ideal careful parents (<=2%) | Book-heavy best (45-55%) | Book-heavy good (<=2%) | Book-heavy parents/poor (15-30%) | Grinder parents (<=5%) | Careless parents/poor (>=60%) | Met | Distance |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 800 | 1% | 31% | 62% | 70% | 0% | 10% | 0% | 57% | 30% | 96% | 9/15 | 1.236 |
| 900 | 1% | 35% | 67% | 63% | 1% | 17% | 0% | 45% | 15% | 95% | 9/15 | 0.734 |
| 1,000 | 0% | 38% | 72% | 64% | 0% | 23% | 0% | 36% | 7% | 93% | 11/15 | 0.444 |
| 1,100 | 0% | 39% | 74% | 64% | 0% | 30% | 0% | 29% | 3% | 92% | 13/15 | 0.219 |
| 1,200 | 0% | 41% | 77% | 64% | 0% | 40% | 0% | 23% | 1% | 89% | 13/15 | 0.085 |
| 1,300 **(chosen)** | 0% | 42% | 79% | 63% | 0% | 50% | 0% | 17% | 1% | 87% | 15/15 | 0.000 |
| 1,400 | 0% | 43% | 80% | 63% | 0% | 58% | 0% | 12% | 0% | 84% | 12/15 | 0.059 |
| 1,500 | 0% | 44% | 82% | 63% | 0% | 67% | 0% | 8% | 0% | 80% | 12/15 | 0.203 |
| 1,600 | 0% | 44% | 82% | 62% | 0% | 75% | 0% | 6% | 0% | 75% | 12/15 | 0.311 |
| 1,700 | 0% | 45% | 83% | 62% | 0% | 80% | 0% | 4% | 0% | 68% | 11/15 | 0.439 |
| 1,800 | 0% | 45% | 84% | 62% | 0% | 85% | 0% | 2% | 0% | 62% | 10/15 | 0.569 |
| 1,900 | 0% | 45% | 84% | 61% | 0% | 90% | 0% | 1% | 0% | 56% | 9/15 | 0.711 |
| 2,000 | 0% | 46% | 84% | 59% | 0% | 93% | 0% | 1% | 0% | 47% | 8/15 | 0.876 |
| 2,100 | 0% | 46% | 84% | 58% | 0% | 95% | 0% | 1% | 0% | 40% | 8/15 | 1.012 |
| 2,200 | 0% | 46% | 85% | 57% | 0% | 96% | 0% | 1% | 0% | 35% | 8/15 | 1.133 |
| 2,300 | 0% | 47% | 85% | 56% | 0% | 97% | 0% | 0% | 0% | 29% | 8/15 | 1.262 |
| 2,400 | 0% | 47% | 85% | 54% | 0% | 97% | 0% | 0% | 0% | 23% | 8/15 | 1.362 |

</details>

**Reading the cycles.**
- **Cycle 1 moved 21 numbers, cycle 2 moved 7 and cycle 3 moved 9**; each pass ended at a total distance of 0.197,
  0.198 and 0.122. The cash went $1,400 → $1,300 → $1,300 → $1,300, so cycle 3 repeated a cash value seen before and the
  loop stopped (§10.3); the tie-break had one value.
- **17 values sit at a guardrail edge**: the commission words 6,000, illness care 3 h, the broken night 4 h, the
  busy-day S 2 per hour, the conversion cap 1.5, the exhausted-sleep extra 0.3, runway-low +1, rent-due and
  crunch +4 L, the book milestone −4, the good day −3, her good week −0.75, she-notices S −5, creature-comfort L −16
  and S −2.5, the first strain tier's tense chance 0.5 and the second tier's pet hours 0.25. The search adds week-5
  load (crunch, rent, illness) and trims reliefs to lift the peak, then buys the stress goal back with a larger
  creature comfort.
- **Some moves are noise.** Several late steps change the distance by less than 0.002 (e.g. the creature comfort's L
  in cycles 2 and 3). At 600 seeds per point these are within sampling error; the alternation
  still converges because the cash search is stable at $1,300.
- **The conversion threshold** went 40 → 60 in cycle 1 for a 0.010 gain. At 60, careful players' S never converts
  (0.0 conversion days); see §17 issue 2.

### H (starting cash $1,300); target: imperfect careful finishes ~40–50% (aim 45%)

| H (hours) | Imp. careful finishes | Imp. careful near-finished | Imp. careful best | Imp. careful good+ | Ideal careful finishes | Book-heavy finishes | Book-heavy best |
|---|---|---|---|---|---|---|---|
| 50 | 71% | 17% | 65% | 80% | 87% | 100% | 50% |
| 52.5 | 63% | 21% | 59% | 80% | 81% | 100% | 50% |
| 55 | 53% | 26% | 50% | 79% | 72% | 100% | 50% |
| 57.5 **(chosen)** | 45% | 30% | 42% | 79% | 62% | 100% | 50% |
| 60 | 35% | 34% | 34% | 79% | 52% | 100% | 49% |
| 62.5 | 27% | 36% | 26% | 78% | 42% | 100% | 49% |
| 65 | 18% | 38% | 18% | 77% | 29% | 100% | 48% |
| 67.5 | 10% | 39% | 9% | 77% | 17% | 100% | 48% |
| 70 | 5% | 36% | 5% | 76% | 9% | 100% | 48% |
| 72.5 | 2% | 32% | 2% | 76% | 4% | 100% | 47% |
| 75 | 0% | 26% | 0% | 76% | 1% | 100% | 46% |
| 77.5 | 0% | 19% | 0% | 76% | 0% | 100% | 45% |
| 80 | 0% | 12% | 0% | 76% | 0% | 100% | 43% |

### Moving-in cost (H = 57.5); target: imperfect careful moves in in 40–60% of its good-or-better runs

The current cost is kept if it meets the target; otherwise the cost closest to 50% (ties: the higher).

| Cost | Imp. careful moves in (of good+) | Imp. careful option open | Imp. careful best | Imp. careful good+ | Imp. careful finances good | Ideal careful moves in (of good+) | Book-heavy moves in (of good+) |
|---|---|---|---|---|---|---|---|
| $650 | 65% | 57% | 43% | 78% | 99% | 64% | 6% |
| $700 | 62% | 54% | 42% | 78% | 99% | 60% | 5% |
| $750 | 58% | 51% | 42% | 79% | 99% | 57% | 4% |
| $800 | 55% | 49% | 42% | 79% | 99% | 55% | 3% |
| $850 | 52% | 46% | 43% | 80% | 99% | 51% | 2% |
| $900 | 49% | 43% | 42% | 79% | 99% | 49% | 2% |
| $950 | 46% | 40% | 43% | 79% | 99% | 47% | 2% |
| $1,000 **(chosen)** | 43% | 38% | 42% | 79% | 99% | 44% | 2% |

### Starting cash, re-check (H = 57.5, moving-in cost $1,000)

| Start cash | Imp. careful parents (<=8%) | Imp. careful best (35-45%) | Imp. careful good+ (70-80%) | Imp. careful low d28-35 (>=60%) | Ideal careful parents (<=2%) | Book-heavy best (45-55%) | Book-heavy good (<=2%) | Book-heavy parents/poor (15-30%) | Grinder parents (<=5%) | Careless parents/poor (>=60%) | Met | Distance |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 800 | 1% | 31% | 62% | 70% | 0% | 10% | 0% | 57% | 30% | 96% | 9/15 | 1.236 |
| 900 | 1% | 35% | 67% | 63% | 1% | 17% | 0% | 45% | 15% | 95% | 9/15 | 0.734 |
| 1,000 | 0% | 38% | 72% | 64% | 0% | 23% | 0% | 36% | 7% | 93% | 11/15 | 0.444 |
| 1,100 | 0% | 39% | 74% | 64% | 0% | 30% | 0% | 29% | 3% | 92% | 13/15 | 0.219 |
| 1,200 | 0% | 41% | 77% | 64% | 0% | 40% | 0% | 23% | 1% | 89% | 13/15 | 0.085 |
| 1,300 **(chosen)** | 0% | 42% | 79% | 63% | 0% | 50% | 0% | 17% | 1% | 87% | 15/15 | 0.000 |
| 1,400 | 0% | 43% | 80% | 63% | 0% | 58% | 0% | 12% | 0% | 84% | 12/15 | 0.059 |
| 1,500 | 0% | 44% | 82% | 63% | 0% | 67% | 0% | 8% | 0% | 80% | 12/15 | 0.203 |
| 1,600 | 0% | 44% | 82% | 62% | 0% | 75% | 0% | 6% | 0% | 75% | 12/15 | 0.311 |
| 1,700 | 0% | 45% | 83% | 62% | 0% | 80% | 0% | 4% | 0% | 68% | 11/15 | 0.439 |
| 1,800 | 0% | 45% | 84% | 62% | 0% | 85% | 0% | 2% | 0% | 62% | 10/15 | 0.569 |
| 1,900 | 0% | 45% | 84% | 61% | 0% | 90% | 0% | 1% | 0% | 56% | 9/15 | 0.711 |
| 2,000 | 0% | 46% | 84% | 59% | 0% | 93% | 0% | 1% | 0% | 47% | 8/15 | 0.876 |
| 2,100 | 0% | 46% | 84% | 58% | 0% | 95% | 0% | 1% | 0% | 40% | 8/15 | 1.012 |
| 2,200 | 0% | 46% | 85% | 57% | 0% | 96% | 0% | 1% | 0% | 35% | 8/15 | 1.133 |
| 2,300 | 0% | 47% | 85% | 56% | 0% | 97% | 0% | 0% | 0% | 29% | 8/15 | 1.262 |
| 2,400 | 0% | 47% | 85% | 54% | 0% | 97% | 0% | 0% | 0% | 23% | 8/15 | 1.362 |

### CAT-tool price; target: imperfect careful picks it 40–60% of the time when offered

| Price/week | Imp. careful pick rate |
|---|---|
| $30 | 78% |
| $35 | 71% |
| $40 | 65% |
| $45 | 60% |
| $50 **(chosen)** | 51% |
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

### All searched values: spec, guardrail, tuned, and round 5

Bold = moved by the round-6 tuning. Round 5's tuned values are for comparison only (v0.7 restarts from the spec values). New in v0.7, so no round-5 value: the day-21 good day and the floor's drift rate.

| Config key | Start of search (v0.7 spec) | Guardrail | Tuned (round 6) | Round 5 tuned |
|---|---|---|---|---|
| `week5.urgent_commission.words` | 4000 | 3000 to 6000 | **6000** | 6000 |
| `week5.illness.extra_care_hours` | 2 | 1 to 3 | **3** | 3 |
| `week5.illness.broken_night_hours` | 2 | 1 to 4 | **4** | 4 |
| `stress.short.busy_day_threshold` | 13 | 6.5 to 26 | **12** | 11 |
| `stress.short.busy_day_hour` | 1 | 0.5 to 2 | **2** | 2 |
| `stress.conversion.threshold` | 40 | 20 to 80 | **60** | 70 |
| `stress.conversion.share` | 0.35 | 0.175 to 0.7 | 0.35 | 0.35 |
| `stress.conversion.daily_cap` | 3 | 1.5 to 6 | **1.5** | 2 |
| `stress.short.sleep_recovery_full` | 0.3 | 0.15 to 0.6 | 0.3 | 0.15 |
| `stress.short.sleep_recovery_short` | 0.15 | 0.075 to 0.3 | **0.25** | 0.2 |
| `stress.short.exhausted_sleep_extra` | 0.15 | 0.075 to 0.3 | **0.3** | 0.2 |
| `stress.long.runway_low` | 2 | 1 to 4 | **1** | 1 |
| `stress.long.runway_very_low` | 2 | 1 to 4 | 2 | 4 |
| `stress.long.rent_due` | 2 | 1 to 4 | **4** | 4 |
| `stress.long.her_crunch_day` | 2 | 1 to 4 | **4** | 1 |
| `stress.long.payment_arrives` | -1 | -2 to -0.5 | **-1.5** | -2 |
| `stress.long.book_milestone` | -8 | -16 to -4 | **-4** | -4 |
| `stress.long.good_day` | -6 | -12 to -3 | **-3** | - |
| `stress.long.her_good_week` | -1.5 | -3 to -0.75 | **-0.75** | -3 |
| `stress.long.calm_day` | -1 | -2 to -0.5 | -1 | -0.5 |
| `stress.long.relief_evening` | -3 | -6 to -1.5 | **-4.5** | -3 |
| `stress.floor.drift_per_day` | 1 | 0.5 to 2 | 1 | - |
| `support.she_notices.long_relief` | 12 | 6 to 24 | 12 | 18 |
| `support.she_notices.short_relief` | 10 | 5 to 20 | **5** | 20 |
| `support.creature_comforts.long_relief` | 8 | 4 to 16 | **16** | 12 |
| `support.creature_comforts.short_relief` | 5 | 2.5 to 10 | **2.5** | 2.5 |
| `strain.tiers.0.tense_chance` | 0.25 | 0.125 to 0.5 | **0.5** | 0.25 |
| `strain.tiers.1.tense_chance` | 0.4 | 0.2 to 0.8 | **0.7** | 0.4 |
| `strain.tiers.0.pet_extra_hours` | 0.25 | 0.125 to 0.5 | 0.25 | 0.25 |
| `strain.tiers.1.pet_extra_hours` | 0.5 | 0.25 to 1 | **0.25** | 0.5 |
| `start.cash` | 1400 | - | **1300** | 1400 |
| `book.remaining_hours` | 57.5 | - | 57.5 | 57.5 |
| `moving_in.cost` | 1000 | $650 to $1,000 | 1000 | 1000 |
| `effects.pool.cat_tool.price_per_week` | 50 | - | 50 | 50 |

- **Cash $1,300** meets all 15 cash rows in each cycle; $1,400 meets 12–13 (book-heavy's best goes to 55–58%).
- **H stays at 57.5 h** (imperfect careful finishes 45%).
- **Moving-in cost stays at $1,000:** imperfect careful moves in in 43% of its good-or-better runs (target 40–60%),
  so the rule keeps the current cost. $850–900 would sit nearer 50%.
- **CAT stays at $50** (51% pick rate).

## 2. Endings and money tiers

Tier shares of all runs; goal rates over all runs (a parents' run is measured up to its last day). "Most missed" counts runs that did not end with the parents. *Greedy-optimal is search-based and reads the run's future offers.

### With effects, story job declinable (main)

| Policy | Best | Good | Mixed | Hard | Parents | Good or better | Goal: pet | Goal: relationship | Goal: book | Goal: stress | Goal: finances | Most missed goal (share of all runs) | Book near-finished |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 42% | 37% | 11% | 10% | 0% | 79% | 91% | 87% | 45% | 87% | 99% | book (55%) | 30% |
| Ideal careful | 60% | 36% | 3% | 1% | 0% | 96% | 100% | 99% | 62% | 96% | 99% | book (38%) | 29% |
| Book-heavy | 50% | 0% | 46% | 1% | 4% | 50% | 100% | 99% | 100% | 77% | 52% | finances (44%) | 0% |
| Grinder | 0% | 0% | 0% | 99% | 1% | 0% | 0% | 0% | 0% | 0% | 97% | book (99%) | 0% |
| Careless | 0% | 0% | 0% | 26% | 74% | 0% | 0% | 1% | 0% | 0% | 4% | book (26%) | 0% |
| Greedy-optimal* | 0% | 0% | 0% | 99% | 1% | 0% | 0% | 0% | 0% | 0% | 98% | book (99%) | 0% |

Money tiers (with effects, story job declinable): good = no debt and end value ≥ $750; okay = no debt, less; poor = a loan or deferred rent still open on day 42.

| Policy | Money: good | Money: okay | Money: poor | Money: parents | Parents or poor | Loan taken | Loan after day 35 | Loan open on day 42 |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 99% | 1% | 0% | 0% | 0% | 1% | 1% | 0% |
| Ideal careful | 99% | 0% | 0% | 0% | 0% | 1% | 1% | 0% |
| Book-heavy | 52% | 31% | 14% | 4% | 17% | 21% | 20% | 14% |
| Grinder | 97% | 1% | 1% | 1% | 1% | 2% | 2% | 1% |
| Careless | 4% | 9% | 13% | 74% | 87% | 89% | 81% | 13% |
| Greedy-optimal* | 98% | 0% | 0% | 1% | 1% | 3% | 1% | 0% |

### With effects, story job always taken

| Policy | Best | Good | Mixed | Hard | Parents | Good or better | Goal: pet | Goal: relationship | Goal: book | Goal: stress | Goal: finances | Most missed goal (share of all runs) | Book near-finished |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 37% | 39% | 12% | 11% | 0% | 76% | 89% | 85% | 39% | 86% | 99% | book (61%) | 30% |
| Ideal careful | 54% | 42% | 3% | 1% | 0% | 96% | 100% | 99% | 55% | 96% | 99% | book (45%) | 32% |
| Book-heavy | 52% | 0% | 45% | 1% | 3% | 52% | 100% | 99% | 100% | 78% | 54% | finances (43%) | 0% |
| Grinder | 0% | 0% | 0% | 99% | 1% | 0% | 0% | 0% | 0% | 0% | 97% | book (99%) | 0% |
| Careless | 0% | 0% | 0% | 26% | 74% | 0% | 0% | 0% | 0% | 0% | 4% | book (26%) | 0% |
| Greedy-optimal* | 0% | 0% | 0% | 99% | 1% | 0% | 0% | 0% | 0% | 0% | 99% | book (99%) | 0% |

Money tiers (with effects, story job always taken): good = no debt and end value ≥ $750; okay = no debt, less; poor = a loan or deferred rent still open on day 42.

| Policy | Money: good | Money: okay | Money: poor | Money: parents | Parents or poor | Loan taken | Loan after day 35 | Loan open on day 42 |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 99% | 1% | 0% | 0% | 0% | 1% | 1% | 0% |
| Ideal careful | 99% | 0% | 0% | 0% | 0% | 1% | 1% | 0% |
| Book-heavy | 54% | 30% | 13% | 3% | 16% | 19% | 19% | 13% |
| Grinder | 97% | 1% | 1% | 1% | 1% | 2% | 2% | 1% |
| Careless | 4% | 9% | 13% | 74% | 87% | 88% | 82% | 13% |
| Greedy-optimal* | 99% | 0% | 0% | 1% | 1% | 2% | 0% | 0% |

- **Imperfect careful:** best 42%, good+ 79%, parents 0%. The book is still the goal it loses most (55%). The stress
  goal fails in 13% (round 5: 0%).
- **Ideal careful:** best 60%, good+ 96%. **Book-heavy:** best 50%, parents or poor 17% (in band).
- **Grinder and careless** end hard or with the parents, as intended (careless parents 74%, round 5: 55%: the
  $100 lower starting cash and the higher stress loads both bite).
- **Always taking the story job** costs imperfect careful 5 points of best and 5 of book (39%, just below 40%).

## 3. Stress (two layers)

S = short-term, L = long-term, T = min(100, S + L), all at the end of the day before the night's sleep. "Peak T d29-35" = each run's highest T in the convergence week; the table shows the median over runs. "Conversion days" = days on which S above the threshold moved into L.

![Stress over time](charts/stress_over_time_round6.png)

### Per policy (with effects, story job declinable)

| Policy | Average T | Peak T d29-35 (median) | L on day 42 (median) | L >= 40 on day 42 | Days T > 70 | Days at T = 100 (median) | Avg T d36-42 | Conversion days | Conversion-cap days | S moved into L | Illness days | Stress goal met |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 32.2 | 74 | 18 | 12% | 1.7 | 0 | 30 | 0.0 | 0.1 | 0.0 | 0.05 | 87% |
| Ideal careful | 29.5 | 72 | 11 | 3% | 1.0 | 0 | 22 | 0.0 | 0.1 | 0.0 | 0.01 | 96% |
| Book-heavy | 28.9 | 65 | 23 | 23% | 0.6 | 0 | 31 | 0.0 | 0.0 | 0.0 | 0.00 | 77% |
| Grinder | 79.5 | 100 | 97 | 100% | 26.4 | 15 | 99 | 4.5 | 8.7 | 5.5 | 2.70 | 0% |
| Careless | 52.0 | 100 | 94 | 100% | 11.1 | 6 | 98 | 0.0 | 0.0 | 0.0 | 1.18 | 0% |

### §7.6 stress targets: 13/15 met

Not a target: imperfect careful's average T is **32.2** (§7.6 expects about 18–28). The trap check is in §8 (it needs the rescue runs).

| Policy | Target | Result | Met |
|---|---|---|---|
| Imperfect careful | L arc: median L on day 14 25-32 (holding at the floor) | 25.0 | yes |
| Imperfect careful | L arc: median L on day 21 18-28 (the good day) | 22.0 | yes |
| Imperfect careful | L arc: median peak T in days 29-35 55-75 | 74.2 | yes |
| Imperfect careful | L arc: median L on day 42 12-28 | 18.0 | yes |
| Imperfect careful | Average T over the run 28-40 | 32.2 | yes |
| Imperfect careful | S above 30 on >= 3 days of week 5 in >= 60% of runs | 47.9% | **no** |
| Imperfect careful | Misses the stress goal in 10-15% of runs | 12.8% | yes |
| Imperfect careful | Tense evenings 0.3-1.5 per run | 0.33 | yes |
| Ideal careful | Meets the stress goal in >= 90% of runs | 96.5% | yes |
| Ideal careful | Median peak T in days 29-35 50-70 | 72.1 | **no** |
| Book-heavy | Meets the stress goal in >= 60% of runs | 77.3% | yes |
| Grinder | Average T 60-85 | 79.5 | yes |
| Grinder | L >= 40 on day 42 in >= 80% of runs | 100.0% | yes |
| Grinder | Fails the stress goal in >= 80% of runs | 100.0% | yes |
| Grinder | Median days at T = 100 <= 15 | 15 days | yes |

### What moves L: events per run

Situation drivers (runway, rent due, crunch, loan open, pet deficit, sustained S, calm days) are not events and are not in this table.

| L event (sum per run, mean) | Imperfect careful | Ideal careful | Book-heavy | Grinder | Careless |
|---|---|---|---|---|---|
| book_milestone | -9.4 | -10.4 | -12.0 | +0.0 | -0.2 |
| brunch | -0.5 | -0.4 | -0.2 | +0.0 | -0.5 |
| good_day | -2.9 | -3.0 | -3.0 | -0.3 | -0.1 |
| her_deadline_missed | +1.2 | +0.0 | +0.0 | +0.0 | +2.6 |
| her_good_week | -4.0 | -4.3 | -4.4 | -0.3 | -0.9 |
| her_week_missed | +4.3 | +1.4 | +0.4 | +33.4 | +24.5 |
| loan_repaid | -0.1 | -0.0 | -0.4 | -0.1 | -0.3 |
| long_walk | -0.3 | -0.3 | -2.4 | +0.0 | -1.9 |
| morning_pages | -3.9 | -4.0 | -7.1 | +0.0 | -1.8 |
| payment | -26.8 | -27.3 | -22.6 | -32.7 | -20.3 |
| payment_late | +7.6 | +7.8 | +6.0 | +10.0 | +5.6 |
| pe_switch | +5.0 | +5.0 | +5.0 | +5.0 | +5.0 |
| pet_bill_paid | -4.0 | -4.0 | -4.0 | -4.0 | -4.0 |
| pet_event_start | +8.0 | +8.0 | +8.0 | +8.0 | +8.0 |
| reading_nook | +0.0 | +0.0 | -0.1 | +0.0 | -3.3 |
| relief_evening | -3.2 | -4.5 | -4.5 | -4.5 | -1.6 |
| rent_paid | -5.0 | -5.0 | -5.0 | -5.0 | -5.0 |
| skip | -6.9 | -7.2 | -8.0 | -15.3 | +0.0 |
| support_creature | -13.8 | -15.9 | -15.8 | -4.9 | -0.1 |
| support_she | -11.4 | -11.8 | -11.8 | -4.3 | -1.6 |
| tense_evening | +0.3 | +0.2 | +0.2 | +3.5 | +1.8 |
| urgent_declined | +1.4 | +1.3 | +2.1 | +2.6 | +1.2 |

### S events: sum per run

Borrowing's +10 S is applied directly and not listed.

| S event (sum per run, mean) | Imperfect careful | Ideal careful | Book-heavy | Grinder | Careless |
|---|---|---|---|---|---|
| payment_late | +7.6 | +7.8 | +6.0 | +10.0 | +5.6 |
| pet_ill | +6.0 | +6.0 | +6.0 | +6.0 | +6.0 |
| support_creature | -2.2 | -2.5 | -2.5 | -0.8 | -0.0 |
| support_she | -4.8 | -4.9 | -4.9 | -1.8 | -0.7 |
| tense_evening | +1.0 | +0.5 | +0.6 | +10.5 | +5.3 |

- **Average T for imperfect careful is 32** (§7.6 expects about 18–28 as a note, not a target; the 28–40 target is
  met). The floor keeps L at 25 for three weeks, and 25 is already the bulk of T.
- **Conversion is off for careful players** (0.0 days) at the tuned threshold 60; only the grinder converts
  (4.5 conversion days per run).
- **The grinder sits at T = 100 for a median 15 days** (limit ≤ 15, met at the edge).
- **What moves L** (per run): payments −27, support −25, the skip −7, book milestones −9; loads come mostly from
  situations (crunch, rent, runway), not events. Her missed weeks (+4) and late payments (+8) are the main events.

## 4. The L arc with the floor, support events and the early warning (v0.7)

L starts at 25. The v0.7 floor (§7.3): until day 35, everyday reliefs stop at 25 and event reliefs at 15, and L below 25 drifts back up by 1 a day; from day 36, everyday reliefs stop at 10 and event reliefs at 0. The design arc (§7.6): hold at or a little above 25, rise in week 5, resolve in week 6. The chart shows L at the end of each day (median, 10th–90th percentile), the floors as step lines, and on the imperfect-careful panel the §7.6 checkpoints as dark bars.

![L over time](charts/long_arc_round6.png)

### L at the end of selected days: median (10th–90th percentile)

| Policy | d1 | d7 | d14 | d21 | d28 | d35 | d42 | Peak T d29-35 (median) |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 25 (25–25) | 25 (25–25) | 25 (21–28) | 22 (19–25) | 35 (25–40) | 33 (22–55) | 18 (8–44) | 74 |
| Ideal careful | 25 (25–25) | 25 (25–25) | 24 (21–25) | 22 (18–24) | 34 (22–39) | 27 (21–42) | 11 (6–28) | 72 |
| Book-heavy | 25 (25–25) | 25 (25–25) | 25 (25–26) | 22 (18–23) | 32 (17–40) | 30 (21–55) | 22 (10–52) | 65 |
| Grinder | 25 (25–26) | 28 (18–34) | 32 (24–44) | 37 (24–56) | 66 (48–88) | 94 (81–99) | 98 (85–99) | 100 |
| Careless | 25 (25–25) | 30 (25–31) | 30 (25–36) | 31 (25–38) | 58 (45–70) | 98 (86–99) | 98 (86–99) | 100 |

### The arc checkpoints (imperfect careful, §7.6)

| Policy | Target | Result | Met |
|---|---|---|---|
| Imperfect careful | L arc: median L on day 14 25-32 (holding at the floor) | 25.0 | yes |
| Imperfect careful | L arc: median L on day 21 18-28 (the good day) | 22.0 | yes |
| Imperfect careful | L arc: median peak T in days 29-35 55-75 | 74.2 | yes |
| Imperfect careful | L arc: median L on day 42 12-28 | 18.0 | yes |

### Reliefs wasted against the floor (§7.3)

Each cell: share of the relief's L that the floor wasted (L offered per run, mean). A relief at the floor does nothing; payments are summed and capped at −2 a day before the floor.

| Relief | Kind | Imperfect careful | Ideal careful | Book-heavy | Grinder | Careless |
|---|---|---|---|---|---|---|
| payment | everyday | 34% (23.7) | 38% (24.1) | 35% (20.5) | 9% (27.6) | 16% (18.3) |
| calm_day | everyday | 38% (41.1) | 42% (41.2) | 42% (41.9) | 11% (24.3) | 17% (38.9) |
| her_good_week | everyday | 46% (4.0) | 47% (4.3) | 42% (4.4) | 54% (0.3) | 35% (0.9) |
| brunch | everyday | 15% (0.5) | 21% (0.4) | 4% (0.2) | - | 8% (0.5) |
| morning_pages | everyday | 19% (3.9) | 24% (4.0) | 23% (7.1) | - | 6% (1.8) |
| long_walk | everyday | 21% (0.3) | 29% (0.3) | 23% (2.4) | - | 8% (1.9) |
| reading_nook | everyday | - | - | 13% (0.1) | - | 7% (3.3) |
| book_milestone | event | 0% (9.4) | 0% (10.4) | 0% (12.0) | - | 0% (0.2) |
| good_day | event | 0% (2.9) | 0% (3.0) | 1% (3.0) | 0% (0.3) | 0% (0.1) |
| rent_paid | event | 0% (5.0) | 0% (5.0) | 0% (5.0) | 0% (5.0) | 0% (5.0) |
| pet_bill_paid | event | 0% (4.0) | 0% (4.0) | 0% (4.0) | 0% (4.0) | 0% (4.0) |
| loan_repaid | event | 0% (0.1) | 0% (0.0) | 0% (0.4) | 10% (0.1) | 0% (0.3) |
| relief_evening | event | 1% (3.2) | 1% (4.5) | 3% (4.5) | 0% (4.5) | 0% (1.6) |
| skip | event | 1% (6.9) | 1% (7.2) | 2% (8.0) | 1% (15.3) | - |
| support_she | event | 6% (11.4) | 8% (11.8) | 3% (11.8) | 66% (4.3) | 1% (1.6) |
| support_creature | event | 0% (13.8) | 0% (15.9) | 0% (15.8) | 17% (4.9) | 7% (0.1) |

### The day-21 good day and the drift

| Policy | Good day (−3 L) earned | L added by the drift per run (mean) |
|---|---|---|
| Imperfect careful | 96% | 5.3 |
| Ideal careful | 100% | 6.4 |
| Book-heavy | 100% | 9.6 |
| Grinder | 9% | 2.2 |
| Careless | 2% | 0.0 |

### Support events and the early warning (§7.9)

Share of runs in which each fires (median day). The warning fires when L first passes 35. "Warning answered" = the policy planned the lighter day (ideal careful always, imperfect careful half the time, the others never). The last two columns split the runs that enter L ≥ 40 before day 36 by whether a support event had fired by the entry day, and give the share that leaves L ≥ 40 within 7 days (observational, not a controlled test; the controlled on/off test is the next table).

| Policy | She notices | The creature comforts him | Early warning | Warning answered | L ≥ 40 recovery: support fired | ...no support yet |
|---|---|---|---|---|---|---|
| Imperfect careful | 95% (d29) | 86% (d29) | 100% (d27) | 51% | 99% (n = 1861) | 26% (n = 42) |
| Ideal careful | 99% (d29) | 99% (d29) | 100% (d28) | 100% | 100% (n = 1860) | - (n = 0) |
| Book-heavy | 99% (d29) | 99% (d29) | 100% (d27) | 0% | 100% (n = 1913) | - (n = 0) |
| Grinder | 36% (d5) | 31% (d5) | 100% (d18) | 0% | 7% (n = 865) | 12% (n = 1134) |
| Careless | 14% (d26) | 0% (d18) | 100% (d23) | 0% | 83% (n = 250) | 4% (n = 1750) |

### Recovery from L ≥ 40 with support and the warning on and off (controlled re-runs)

Same seeds (those entering L ≥ 40 before day 36 in the plain runs), re-run with the support events off, then with the early warning off. Each cell: recovered within 7 days / good-or-better ending.

| Policy | Seeds | Both on (plain) | Support off | Warning off |
|---|---|---|---|---|
| Imperfect careful | 1000 | 97% / 78% | 11% / 22% | 97% / 78% |
| Ideal careful | 1000 | 100% / 95% | 16% / 42% | 100% / 95% |
| Book-heavy | 1000 | 100% / 50% | 14% / 20% | 100% / 50% |
| Grinder | 1000 | 9% / 0% | 12% / 0% | 9% / 0% |
| Careless | 1000 | 14% / 0% | 3% / 0% | 14% / 0% |

- **The floor holds the arc.** Careful players sit at 25 (p10–p90 25–25) through day 7 and 21–28 on day 14. The
  good day (−3 L, earned in 96% of runs) and support-free reliefs dip it to 22 on day 21; the drift adds back about
  5 L per run.
- **Week 4 already rises:** median L 35 on day 28 (her crunch weeks 4–5 at +4 L a day, tuned to the guardrail edge).
  The spec's arc has the rise in week 5.
- **Week 6 resolves through support:** "she notices" (95%, day 29) and the creature (86%) relieve about 25 L per run,
  and the late floor (10) lets L fall to 18 by day 42.
- **The early warning fires in all runs** (median day 27–28), because L passes 35 in week 4 for nearly everyone.
  It no longer separates careful from careless play, and switching it off changes nothing (97% / 78% either way).
- **Event reliefs are rarely wasted** (0–8% for careful players): the event floor (15) is seldom reached.

## 5. Week 5: the convergence week

### The fixed events: met / refused / missed (share of all runs)

The urgent commission is "met" when it is delivered by the end of day 32 and "missed" when it is late or never delivered. The illness care is "missed" if any day of 30–33 is a pet-care deficit day. Her deadline evening is "missed" when he spends less than 2 h with her that evening. A run that ended with the parents before the event counts in none of the three. v0.6: illness care is 2 h a day and imperfect careful never drops it; the day-33 relief evening (−4.5 L) follows a met deadline evening; the day-26 rent reminder is story only (no mechanic).

| Policy | Client C's urgent commission (met / refused / missed) | The creature's illness care (days 30-33) (met / refused / missed) | Her deadline evening (day 32) (met / refused / missed) |
|---|---|---|---|
| Imperfect careful | 49% / 36% / 16% | 100% / 0% / 0% | 71% / 0% / 29% |
| Ideal careful | 50% / 34% / 16% | 100% / 0% / 0% | 100% / 0% / 0% |
| Book-heavy | 32% / 53% / 15% | 100% / 0% / 0% | 100% / 0% / 0% |
| Grinder | 9% / 64% / 27% | 12% / 0% / 87% | 100% / 0% / 0% |
| Careless | 0% / 30% / 70% | 16% / 0% / 84% | 35% / 0% / 65% |
| Greedy-optimal* | 57% / 11% / 32% | 0% / 0% / 100% | 0% / 0% / 100% |

### Declinable vs. always taken (client C's urgent commission)

| Policy | Accepts it (declinable) | Best | Good or better | Parents' ending | Stress goal met | Peak T d29-35 (median) |
|---|---|---|---|---|---|---|
| Imperfect careful | 64% | 42% → 29% | 79% → 76% | 0% → 0% | 87% → 86% | 74 → 81 |
| Ideal careful | 66% | 60% → 45% | 96% → 95% | 0% → 0% | 96% → 96% | 72 → 79 |
| Book-heavy | 47% | 50% → 62% | 50% → 62% | 4% → 2% | 77% → 82% | 65 → 73 |
| Grinder | 36% | 0% → 0% | 0% → 0% | 1% → 0% | 0% → 0% | 100 → 100 |
| Careless | 70% | 0% → 0% | 0% → 0% | 74% → 74% | 0% → 0% | 100 → 100 |
| Greedy-optimal* | 89% | 0% → 0% | 0% → 0% | 1% → 1% | 0% → 0% | 100 → 100 |

Target (§10.5, v0.7): taking it always costs imperfect careful's best ending no more than 10 points (here it costs 13.1 points).

### The day-33 relief evening: share of runs

| Policy | Relief evening (−4.5 L) |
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
| Imperfect careful | 0 / 8 | 32 / 43 | 34 / 47 | 32 / 48 | 22 / 43 | 0 / 28 | 0 / 19 | 48% |
| Ideal careful | 0 / 7 | 31 / 42 | 31 / 46 | 30 / 47 | 18 / 42 | 0 / 28 | 0 / 19 | 45% |
| Book-heavy | 0 / 2 | 26 / 34 | 16 / 34 | 7 / 27 | 0 / 13 | 0 / 0 | 0 / 0 | 6% |
| Grinder | 35 / 49 | 69 / 83 | 64 / 79 | 62 / 74 | 61 / 71 | 45 / 58 | 37 / 50 | 100% |
| Careless | 1 / 12 | 33 / 45 | 34 / 50 | 27 / 44 | 18 / 33 | 4 / 19 | 0 / 13 | 34% |
| Greedy-optimal* | 21 / 30 | 53 / 61 | 58 / 73 | 52 / 64 | 48 / 59 | 30 / 44 | 18 / 30 | 94% |

### Strain on her and the creature (§7.7), per run

"Weeks lost to tense evenings" = relationship weeks that would have been met if tense evenings had counted in full. "Busy days" = days with planned obligations over the busy-day threshold.

| Policy | Tense evenings | ...per week (wk1-6) | Weeks lost to tense evenings | Unsettled-creature days | Busy days | Relationship weeks missed |
|---|---|---|---|---|---|---|
| Imperfect careful | 0.33 | 0.00 / 0.00 / 0.00 / 0.00 / 0.20 / 0.14 | 0.07 | 1.9 | 8.4 | 0.71 |
| Ideal careful | 0.18 | 0.00 / 0.00 / 0.00 / 0.00 / 0.12 / 0.05 | 0.03 | 1.1 | 8.9 | 0.23 |
| Book-heavy | 0.19 | 0.00 / 0.00 / 0.00 / 0.00 / 0.07 / 0.12 | 0.07 | 1.1 | 2.8 | 0.07 |
| Grinder | 3.50 | 0.00 / 0.19 / 0.48 / 0.62 / 1.08 / 1.14 | 0.08 | 25.7 | 21.1 | 5.57 |
| Careless | 1.76 | 0.00 / 0.00 / 0.00 / 0.02 / 0.66 / 1.07 | 0.10 | 11.0 | 1.1 | 4.09 |
| Greedy-optimal* | 0.00 | 0.00 / 0.00 / 0.00 / 0.00 / 0.00 / 0.00 | 0.00 | 21.7 | 21.5 | 5.98 |

- Imperfect careful accepts the urgent commission in 64% of runs and meets it in 49%; it misses her deadline evening
  in 29%.
- **S above 30 on ≥ 3 days**: 48% (target ≥ 60%). Its median S is 32–34 on days 30–32 and falls to 22 on day 33,
  so most runs have exactly two or three such days. The faster short-night recovery (0.25) and the exhausted-sleep
  extra (0.3) pull S down overnight.
- **Always taking the commission** costs best 13.1 points (target ≤ 10). Book-heavy *gains* (50% → 62%), because
  the money keeps it out of the poor tier.

## 6. Moving in together (v0.6, §3.9)

Day 40: the option is open when the relationship goal is still met and cash ≥ $1,000 + $750. Moving in costs $1,000 that day. Every value-based policy moves in when it can; careless decides at random (70%). "Finances lost after moving" = share of the runs that moved in whose money goal still failed on day 42 (end value below the bar after two more days of costs). Cash on day 40 is measured in the morning, after the day's payments.

| Policy | Option open | Moved in | Moved in, of good-or-better runs (target 40-60%) | Finances lost after moving | Cash on day 40 (p10 / median / p90) |
|---|---|---|---|---|---|
| Imperfect careful | 38% | 38% | 43% | 1% | 789 / 1,623 / 2,298 |
| Ideal careful | 43% | 43% | 44% | 1% | 857 / 1,648 / 2,303 |
| Book-heavy | 1% | 1% | 2% | 0% | 90 / 535 / 1,132 |
| Grinder | 0% | 0% | - | 0% | 897 / 2,083 / 3,260 |
| Careless | 0% | 0% | - | - | -24 / 102 / 665 |
| Greedy-optimal* | 0% | 0% | - | - | 1,342 / 2,682 / 3,918 |
| Imperfect careful (story forced) | 38% | 38% | 44% | 1% | 820 / 1,643 / 2,304 |
| Ideal careful (story forced) | 45% | 45% | 47% | 1% | 899 / 1,683 / 2,324 |
| Book-heavy (story forced) | 1% | 1% | 2% | 5% | 90 / 554 / 1,181 |
| Grinder (story forced) | 0% | 0% | - | 0% | 873 / 2,079 / 3,244 |
| Careless (story forced) | 0% | 0% | - | - | -26 / 102 / 657 |
| Greedy-optimal* (story forced) | 0% | 0% | - | - | 1,512 / 2,900 / 4,212 |

### Client C's urgent commission: declinable → always taken (the trade-off, §10.5)

v0.7: C pays the commission within 5 days of delivery (day 37 for a day-32 delivery), before the day-40 decision. Target: always taking it costs imperfect careful's best ending ≤ 10 points (result: 13.1) and raises its moving-in share by ≥ 5 points (result: +5.0).

| Policy | Moved in | Moved in, of good-or-better | Cash on day 40 (median) | Best |
|---|---|---|---|---|
| Imperfect careful | 38% → 41% | 43% → 48% | 1,623 → 1,678 | 42% → 29% |
| Ideal careful | 43% → 46% | 44% → 48% | 1,648 → 1,698 | 60% → 45% |
| Book-heavy | 1% → 1% | 2% → 2% | 535 → 634 | 50% → 62% |
| Grinder | 0% → 0% | - → - | 2,083 → 2,172 | 0% → 0% |
| Careless | 0% → 0% | - → - | 102 → 102 | 0% → 0% |

- The option opens in 38% of imperfect careful's runs; 43% of its good-or-better runs move in (target met).
- **C's 5-day payment works as designed:** always taking the commission lifts imperfect careful's day-40 cash by
  about $55 (median) and its move-in share by +5.0 points (43% → 48%). The row fails only by rounding (4.96 points).
- Book-heavy almost never moves in (2%), as the spec expects.

## 7. The §7.10 variant: routine reliefs halve S, and the "held together" period (not adopted)

Run at the tuned config with no separate tuning, with effects and the story job declinable, the five player policies, 2,000 seeds. In all three variant runs, routine reliefs halve S at night instead of lowering L (a day with no paid work, the long walk, Sunday brunch the next night; the day-33 relief evening keeps its −4.5 L and also halves S; at most one halving a night), and "she notices" is replaced by the period. **Her only:** the period needs the relationship kept up and ≥ 2 evenings with her in week 4; the creature looked after adds a day. **Both required:** the creature's condition is required too (always 4 days). **Period off:** the same variant without the period (the dependence check).

### §7.6 stress targets: default vs. variant (✗ = missed)

| Policy | Target | Default (v0.7) | Variant: her only | Variant: both required | Variant: period off |
|---|---|---|---|---|---|
| Imperfect careful | L arc: median L on day 14 25-32 (holding at the floor) | 25.0 | 25.0 | 25.0 | 25.0 |
| Imperfect careful | L arc: median L on day 21 18-28 (the good day) | 22.0 | 22.0 | 22.0 | 22.0 |
| Imperfect careful | L arc: median peak T in days 29-35 55-75 | 74.2 | 78.4 ✗ | 78.5 ✗ | 79.1 ✗ |
| Imperfect careful | L arc: median L on day 42 12-28 | 18.0 | 27.0 | 27.5 | 30.2 ✗ |
| Imperfect careful | Average T over the run 28-40 | 32.2 | 34.7 | 34.8 | 35.6 |
| Imperfect careful | S above 30 on >= 3 days of week 5 in >= 60% of runs | 47.9% ✗ | 51.6% ✗ | 52.1% ✗ | 54.8% ✗ |
| Imperfect careful | Misses the stress goal in 10-15% of runs | 12.8% | 21.6% ✗ | 23.5% ✗ | 29.3% ✗ |
| Imperfect careful | Tense evenings 0.3-1.5 per run | 0.33 | 0.30 ✗ | 0.38 | 0.66 |
| Ideal careful | Meets the stress goal in >= 90% of runs | 96.5% | 93.5% | 93.5% | 88.8% ✗ |
| Ideal careful | Median peak T in days 29-35 50-70 | 72.1 ✗ | 75.8 ✗ | 75.8 ✗ | 76.5 ✗ |
| Book-heavy | Meets the stress goal in >= 60% of runs | 77.3% | 61.8% | 61.8% | 58.8% ✗ |
| Grinder | Average T 60-85 | 79.5 | 79.8 | 79.8 | 79.8 |
| Grinder | L >= 40 on day 42 in >= 80% of runs | 100.0% | 100.0% | 100.0% | 100.0% |
| Grinder | Fails the stress goal in >= 80% of runs | 100.0% | 100.0% | 100.0% | 100.0% |
| Grinder | Median days at T = 100 <= 15 | 15 days | 15 days | 15 days | 15 days |

### Ending tiers per policy

| Policy | Run | Best | Good or better | Mixed | Hard | Parents | Book finished | Stress goal missed | Average T | Peak T d29-35 | Moved in (of good+) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | Default (v0.7) | 42% | 79% | 11% | 10% | 0% | 45% | 13% | 32 | 74 | 43% |
| Imperfect careful | Variant: her only | 41% | 72% | 15% | 13% | 0% | 46% | 22% | 35 | 78 | 46% |
| Imperfect careful | Variant: both required | 41% | 70% | 14% | 16% | 0% | 46% | 24% | 35 | 78 | 46% |
| Imperfect careful | Variant: period off | 36% | 63% | 18% | 19% | 0% | 41% | 29% | 36 | 79 | 46% |
| Ideal careful | Default (v0.7) | 60% | 96% | 3% | 1% | 0% | 62% | 4% | 30 | 72 | 44% |
| Ideal careful | Variant: her only | 61% | 93% | 6% | 1% | 0% | 64% | 7% | 32 | 76 | 47% |
| Ideal careful | Variant: both required | 61% | 93% | 6% | 1% | 0% | 64% | 7% | 32 | 76 | 47% |
| Ideal careful | Variant: period off | 56% | 89% | 10% | 2% | 0% | 59% | 11% | 33 | 77 | 45% |
| Book-heavy | Default (v0.7) | 50% | 50% | 46% | 1% | 4% | 100% | 23% | 29 | 65 | 2% |
| Book-heavy | Variant: her only | 45% | 45% | 51% | 0% | 4% | 100% | 38% | 32 | 71 | 1% |
| Book-heavy | Variant: both required | 45% | 45% | 51% | 0% | 4% | 100% | 38% | 32 | 71 | 1% |
| Book-heavy | Variant: period off | 42% | 42% | 49% | 4% | 4% | 100% | 41% | 32 | 71 | 1% |
| Grinder | Default (v0.7) | 0% | 0% | 0% | 99% | 1% | 0% | 100% | 79 | 100 | - |
| Grinder | Variant: her only | 0% | 0% | 0% | 99% | 1% | 0% | 100% | 80 | 100 | - |
| Grinder | Variant: both required | 0% | 0% | 0% | 99% | 1% | 0% | 100% | 80 | 100 | - |
| Grinder | Variant: period off | 0% | 0% | 0% | 99% | 1% | 0% | 100% | 80 | 100 | - |
| Careless | Default (v0.7) | 0% | 0% | 0% | 26% | 74% | 0% | 100% | 52 | 100 | - |
| Careless | Variant: her only | 0% | 0% | 0% | 25% | 75% | 0% | 100% | 53 | 100 | - |
| Careless | Variant: both required | 0% | 0% | 0% | 25% | 75% | 0% | 100% | 53 | 100 | - |
| Careless | Variant: period off | 0% | 0% | 0% | 25% | 75% | 0% | 100% | 53 | 100 | - |

### How often the period fires (share of runs; median day; mean length)

Imperfect careful, her only, by trigger day: d29: 0.1%, d30: 60.8%, d31: 5.2%, d32: 2.4%, d33: 0.1%.

| Policy | Target (her only) | Her only | Both required | Creature comforts (her only) | S halvings per run (her only) |
|---|---|---|---|---|---|
| Imperfect careful | 20–40% | 69% (d30, 3.8 d) | 58% (d30, 4.0 d) | 86% | 11.0 |
| Ideal careful | ≤ 50% | 70% (d30, 4.0 d) | 70% (d30, 4.0 d) | 99% | 11.8 |
| Book-heavy | - | 56% (d30, 4.0 d) | 56% (d30, 4.0 d) | 99% | 13.1 |
| Grinder | ≤ 3% | 0% | 0% | 31% | 5.4 |
| Careless | ≤ 3% | 1% (d30, 3.0 d) | 0% | 0% | 11.5 |

### Dependence check: imperfect careful with the period off

Target: with the period off, best and good-or-better stay within 5 points of their §9.3 targets (best 30–50%, good or better 65–85%).

| Imperfect careful | §9.3 target | Her only | Period off | Within 5 points |
|---|---|---|---|---|
| Best | 35–45% | 41% | 36% | yes |
| Good or better | 70–80% | 72% | 63% | **no** |

### Changed effects, the S-relief cap and recovery from L ≥ 40

Each cell: Default (v0.7) / Variant: her only / Variant: both required / Variant: period off. Pick rates when offered; cap hits = share of runs where the stress-relief multiplier went over its +30% cap; recovery = share of runs entering L ≥ 40 before day 36 / share of those leaving it within 7 days.

| Policy | long_walk pick | sunday_brunch pick | S-relief cap hit | L ≥ 40: entered / recovered |
|---|---|---|---|---|
| Imperfect careful | 3% / 4% / 3% / 3% | 9% / 6% / 6% / 6% | 67% / 66% / 66% / 66% | 95% / 97% / 96% / 87% / 96% / 86% / 96% / 86% |
| Ideal careful | 3% / 3% / 3% / 2% | 9% / 6% / 6% / 6% | 68% / 68% / 68% / 67% | 93% / 100% / 93% / 99% / 93% / 99% / 93% / 99% |
| Book-heavy | 23% / 3% / 3% / 2% | 5% / 2% / 2% / 2% | 73% / 73% / 73% / 72% | 96% / 100% / 96% / 97% / 96% / 97% / 96% / 96% |
| Grinder | 0% / 0% / 0% / 0% | 0% / 0% / 0% / 0% | 0% / 0% / 0% / 0% | 100% / 10% / 100% / 12% / 100% / 12% / 100% / 12% |
| Careless | 33% / 33% / 33% / 33% | 34% / 35% / 34% / 34% | 32% / 32% / 32% / 32% | 100% / 14% / 100% / 3% / 100% / 3% / 100% / 3% |

### The period's levers (each on top of "her only")

| Lever | Imp. careful period | Ideal careful period | Grinder period | Careless period | Imp. careful best | Imp. careful good+ | Imp. careful stress missed |
|---|---|---|---|---|---|---|---|
| length 2 days | 69% (d30, 2.0 d) | 70% (d30, 2.0 d) | 0% | 1% | 39% | 70% | 23% |
| no illness suspension | 69% (d30, 3.8 d) | 70% (d30, 4.0 d) | 0% | 1% | 41% | 72% | 22% |
| no illness or support suspension | 69% (d30, 3.8 d) | 70% (d30, 4.0 d) | 0% | 1% | 41% | 72% | 22% |
| week 4 needs 1 evening | 69% (d30, 3.8 d) | 70% (d30, 4.0 d) | 0% | 1% | 41% | 72% | 22% |

- **The period fires far more than intended:** 69% of imperfect careful's runs (target 20–40%) and 70% of ideal
  careful's (≤ 50%), almost all on day 30. By then nearly every careful run has T ≥ 70 and has kept up the
  relationship, so the conditions don't select. None of the four levers changes the firing rate; "length 2 days"
  lowers good+ by 2 points.
- **Halving S instead of lowering L costs the careful players L in week 6:** imperfect careful ends at L 27 (default
  18), misses the stress goal in 22% (default 13%), and its good+ falls 79% → 72%.
- **The dependence check fails:** with the period off, imperfect careful's good+ is 63% (needs 65–85%). The variant
  needs the period to stay inside the targets.
- "Both required" fires less (58% for imperfect careful), but the endings differ from "her only" by 2 points at most.

## 8. Money, stress, time: summary per policy

Means or shares over runs unless marked median. "End value" = cash + 0.9 × receivables − debts.

### With effects, story job declinable (main)

| Policy | Parents' ending (day, median) | via loan / floor | Crisis | Loan taken (repaid on time) | Lowest cash (median) | Low in d28-35 | End value median (p10 / p90) | Money good / okay / poor | Average T | Rel. weeks missed | Pet deficit days (weighted) | Book milestones | Book hours | Effects held (picked + bought) | Paid hours | Jobs done | Jobs late | Story job taken |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 0% (-) | 0% / 0% | 30% | 1% (62%) | 268 | 63% | 1,910 (1,265 / 2,664) | 99% / 1% / 0% | 32 | 0.7 | 1.7 | 2.36 | 52 | 7.0 + 2.4 | 199 | 17.7 | 0.4 | 90% |
| Ideal careful | 0% (-) | 0% / 0% | 28% | 1% (64%) | 299 | 64% | 1,894 (1,258 / 2,638) | 99% / 0% / 0% | 30 | 0.2 | 0.0 | 2.61 | 55 | 7.2 + 2.4 | 191 | 18.1 | 0.3 | 91% |
| Book-heavy | 4% (41) | 0% / 4% | 83% | 21% (19%) | -372 | 94% | 792 (133 / 1,398) | 52% / 31% / 14% | 29 | 0.1 | 0.0 | 3.00 | 58 | 7.3 + 2.0 | 128 | 14.8 | 0.2 | 93% |
| Grinder | 1% (40) | 0% / 1% | 17% | 2% (48%) | 205 | 20% | 2,623 (1,509 / 3,805) | 97% / 1% / 1% | 79 | 5.6 | 18.4 | 0.00 | 0 | 3.2 + 5.0 | 341 | 20.9 | 1.5 | 96% |
| Careless | 74% (38) | 0% / 74% | 93% | 89% (4%) | -791 | 39% | -518 (-1,155 / 247) | 4% / 9% / 13% | 52 | 4.1 | 18.4 | 0.06 | 15 | 5.6 + 1.9 | 151 | 11.7 | 6.7 | 69% |
| Greedy-optimal* | 1% (38) | 0% / 1% | 17% | 3% (75%) | 220 | 17% | 3,362 (2,051 / 4,601) | 98% / 0% / 0% | 72 | 6.0 | 45.9 | 0.00 | 0 | 4.4 + 3.0 | 338 | 22.7 | 2.0 | 62% |

### With effects, story job always taken

| Policy | Parents' ending (day, median) | via loan / floor | Crisis | Loan taken (repaid on time) | Lowest cash (median) | Low in d28-35 | End value median (p10 / p90) | Money good / okay / poor | Average T | Rel. weeks missed | Pet deficit days (weighted) | Book milestones | Book hours | Effects held (picked + bought) | Paid hours | Jobs done | Jobs late | Story job taken |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 0% (-) | 0% / 0% | 31% | 1% (53%) | 254 | 67% | 1,900 (1,264 / 2,655) | 99% / 1% / 0% | 33 | 0.8 | 1.9 | 2.28 | 51 | 6.9 + 2.4 | 201 | 17.6 | 0.4 | 100% |
| Ideal careful | 0% (-) | 0% / 0% | 28% | 1% (55%) | 294 | 66% | 1,891 (1,265 / 2,618) | 99% / 0% / 0% | 30 | 0.2 | 0.0 | 2.54 | 54 | 7.1 + 2.4 | 193 | 18.0 | 0.3 | 100% |
| Book-heavy | 3% (41) | 0% / 3% | 84% | 19% (19%) | -376 | 97% | 816 (160 / 1,436) | 54% / 30% / 13% | 29 | 0.1 | 0.0 | 3.00 | 58 | 7.3 + 2.0 | 130 | 14.7 | 0.2 | 100% |
| Grinder | 1% (40) | 0% / 1% | 17% | 2% (41%) | 205 | 21% | 2,605 (1,492 / 3,794) | 97% / 1% / 1% | 80 | 5.6 | 18.4 | 0.00 | 0 | 3.2 + 5.0 | 341 | 20.8 | 1.5 | 100% |
| Careless | 74% (38) | 0% / 74% | 94% | 88% (4%) | -778 | 45% | -519 (-1,136 / 242) | 4% / 9% / 13% | 52 | 4.1 | 18.4 | 0.06 | 15 | 5.5 + 1.9 | 151 | 11.5 | 6.7 | 100% |
| Greedy-optimal* | 1% (30) | 0% / 1% | 17% | 2% (82%) | 219 | 18% | 3,606 (2,259 / 4,887) | 99% / 0% / 0% | 72 | 6.0 | 45.9 | 0.00 | 0 | 4.3 + 3.0 | 346 | 22.9 | 2.1 | 100% |

### No effects (control), story job declinable

| Policy | Parents' ending (day, median) | via loan / floor | Crisis | Loan taken (repaid on time) | Lowest cash (median) | Low in d28-35 | End value median (p10 / p90) | Money good / okay / poor | Average T | Rel. weeks missed | Pet deficit days (weighted) | Book milestones | Book hours | Effects held (picked + bought) | Paid hours | Jobs done | Jobs late | Story job taken |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 0% (42) | 0% / 0% | 36% | 3% (25%) | 195 | 75% | 1,664 (1,014 / 2,320) | 95% / 3% / 2% | 37 | 1.0 | 2.0 | 1.97 | 47 | 0.0 + 0.0 | 204 | 15.8 | 1.0 | 88% |
| Ideal careful | 0% (42) | 0% / 0% | 35% | 2% (19%) | 218 | 76% | 1,713 (1,102 / 2,338) | 97% / 2% / 2% | 33 | 0.3 | 0.0 | 2.29 | 51 | 0.0 + 0.0 | 196 | 16.1 | 0.8 | 89% |
| Book-heavy | 8% (41) | 0% / 8% | 90% | 33% (11%) | -454 | 94% | 547 (-86 / 1,140) | 32% / 39% / 21% | 33 | 0.2 | 0.0 | 3.00 | 59 | 0.0 + 0.0 | 130 | 13.5 | 1.0 | 93% |
| Grinder | 1% (41) | 0% / 1% | 15% | 3% (24%) | 551 | 37% | 1,979 (955 / 2,892) | 93% / 5% / 1% | 81 | 5.5 | 18.5 | 0.00 | 0 | 0.0 + 0.0 | 347 | 17.3 | 2.4 | 92% |
| Careless | 78% (38) | 0% / 78% | 98% | 95% (3%) | -751 | 35% | -521 (-1,030 / -1) | 0% / 6% / 15% | 53 | 4.1 | 17.4 | 0.03 | 15 | 0.0 + 0.0 | 151 | 11.3 | 6.4 | 69% |
| Greedy-optimal* | 0% (38) | 0% / 0% | 8% | 1% (65%) | 564 | 21% | 3,121 (2,040 / 4,097) | 99% / 0% / 0% | 74 | 6.0 | 46.0 | 0.00 | 0 | 0.0 + 0.0 | 367 | 20.9 | 3.0 | 61% |

### No effects (control), story job always taken

| Policy | Parents' ending (day, median) | via loan / floor | Crisis | Loan taken (repaid on time) | Lowest cash (median) | Low in d28-35 | End value median (p10 / p90) | Money good / okay / poor | Average T | Rel. weeks missed | Pet deficit days (weighted) | Book milestones | Book hours | Effects held (picked + bought) | Paid hours | Jobs done | Jobs late | Story job taken |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 0% (42) | 0% / 0% | 37% | 2% (21%) | 185 | 81% | 1,668 (1,006 / 2,339) | 95% / 3% / 2% | 37 | 1.0 | 2.3 | 1.86 | 45 | 0.0 + 0.0 | 207 | 15.7 | 1.1 | 100% |
| Ideal careful | 0% (42) | 0% / 0% | 34% | 2% (17%) | 227 | 80% | 1,723 (1,108 / 2,355) | 97% / 2% / 1% | 33 | 0.3 | 0.0 | 2.18 | 50 | 0.0 + 0.0 | 199 | 16.1 | 0.9 | 100% |
| Book-heavy | 7% (41) | 0% / 7% | 90% | 30% (10%) | -454 | 98% | 576 (-66 / 1,181) | 34% / 38% / 20% | 33 | 0.2 | 0.0 | 3.00 | 59 | 0.0 + 0.0 | 132 | 13.5 | 1.0 | 100% |
| Grinder | 0% (40) | 0% / 0% | 16% | 2% (17%) | 544 | 38% | 1,957 (945 / 2,859) | 93% / 5% / 1% | 81 | 5.5 | 18.5 | 0.00 | 0 | 0.0 + 0.0 | 348 | 17.2 | 2.4 | 100% |
| Careless | 77% (38) | 0% / 77% | 99% | 95% (3%) | -743 | 41% | -521 (-1,017 / 3) | 0% / 6% / 16% | 53 | 4.1 | 17.5 | 0.03 | 15 | 0.0 + 0.0 | 152 | 11.1 | 6.4 | 100% |
| Greedy-optimal* | 0% (40) | 0% / 0% | 9% | 1% (58%) | 557 | 24% | 3,156 (2,106 / 4,108) | 99% / 0% / 0% | 74 | 6.0 | 46.0 | 0.00 | 0 | 0.0 + 0.0 | 372 | 20.7 | 3.3 | 100% |

### With effects, story job declinable, client C's urgent commission always taken (main policy table)

| Policy | Best | Good | Mixed | Hard | Parents | Good or better | Goal: pet | Goal: relationship | Goal: book | Goal: stress | Goal: finances | Most missed goal (share of all runs) | Book near-finished |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 29% | 47% | 12% | 12% | 0% | 76% | 89% | 85% | 30% | 86% | 99% | book (70%) | 38% |
| Ideal careful | 45% | 50% | 4% | 1% | 0% | 95% | 100% | 99% | 46% | 96% | 100% | book (54%) | 40% |
| Book-heavy | 62% | 0% | 35% | 2% | 2% | 62% | 100% | 98% | 100% | 82% | 65% | finances (33%) | 0% |
| Grinder | 0% | 0% | 0% | 100% | 0% | 0% | 0% | 0% | 0% | 0% | 98% | book (100%) | 0% |
| Careless | 0% | 0% | 0% | 26% | 74% | 0% | 0% | 1% | 0% | 0% | 4% | book (26%) | 0% |
| Greedy-optimal* | 0% | 0% | 0% | 99% | 1% | 0% | 0% | 0% | 0% | 0% | 98% | book (99%) | 0% |

| Policy | Money: good | Money: okay | Money: poor | Money: parents | Parents or poor | Loan taken | Loan after day 35 | Loan open on day 42 |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 99% | 1% | 0% | 0% | 0% | 1% | 1% | 0% |
| Ideal careful | 100% | 0% | 0% | 0% | 0% | 1% | 1% | 0% |
| Book-heavy | 65% | 26% | 7% | 2% | 9% | 14% | 13% | 7% |
| Grinder | 98% | 1% | 0% | 0% | 1% | 2% | 2% | 0% |
| Careless | 4% | 9% | 13% | 74% | 87% | 88% | 80% | 13% |
| Greedy-optimal* | 98% | 0% | 0% | 1% | 1% | 3% | 1% | 0% |

### Feedback: the longest gap without a job payment (with effects)

v0.5 measure (§10.4): per run, the longest gap in days between job payments (the day-1 job and deposits included, pre-move invoices excluded), counting from day 1 and up to day 42. Target: imperfect careful ≤ 10 days in ≥ 80% of runs; the others are reported. Round 3's weekly measure is kept on the right for comparison.

| Policy | Median days delivery→payment | Longest gap (median) | Longest gap (p90) | Gap ≤ 10 days | Job payments wk1 | wk2 | wk3 | wk4 | wk5 | wk6 | Job payment every week (round-3 measure) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 7 | 8 | 12 | 81% | 1.8 | 2.2 | 2.3 | 2.6 | 3.7 | 3.2 | 76% |
| Ideal careful | 7 | 8 | 12 | 82% | 1.8 | 2.3 | 2.3 | 2.7 | 3.7 | 3.3 | 76% |
| Book-heavy | 6 | 9 | 15 | 65% | 1.6 | 1.5 | 1.5 | 2.1 | 3.5 | 3.3 | 58% |
| Grinder | 7 | 7 | 10 | 93% | 2.2 | 3.7 | 3.9 | 3.3 | 3.6 | 2.3 | 82% |
| Careless | 7 | 9 | 13 | 72% | 1.5 | 1.9 | 2.5 | 2.3 | 2.4 | 1.6 | 54% |
| Imperfect careful (story forced) | 7 | 8 | 12 | 80% | 1.8 | 2.2 | 2.2 | 2.6 | 3.7 | 3.2 | 74% |
| Ideal careful (story forced) | 7 | 8 | 12 | 80% | 1.8 | 2.2 | 2.2 | 2.6 | 3.8 | 3.3 | 75% |
| Book-heavy (story forced) | 6 | 9 | 15 | 64% | 1.6 | 1.5 | 1.5 | 2.1 | 3.6 | 3.2 | 57% |
| Grinder (story forced) | 7 | 7 | 10 | 92% | 2.2 | 3.6 | 3.8 | 3.2 | 3.6 | 2.3 | 82% |
| Careless (story forced) | 7 | 9 | 13 | 72% | 1.5 | 1.9 | 2.5 | 2.2 | 2.3 | 1.5 | 53% |

Imperfect careful's longest gap without a job payment is ≤ 10 days in 81% of runs (target ≥ 80%; 80% with the story
job always taken, at the edge). The median gap is 8 days.

## 9. Acceptance targets (§10.5)

Main variant (with effects, story job declinable): **43 of 49 met.** The right-hand columns repeat the check with the story job always taken.

| Policy | Target | Result (declinable) | Met | Result (always taken) | Met |
|---|---|---|---|---|---|
| Imperfect careful | Finishes book ~40-50% | 44.5% | yes | 39.2% | **no** |
| Imperfect careful | Best ~35-45% | 42.1% | yes | 37.0% | yes |
| Imperfect careful | Good or better ~70-80% | 78.8% | yes | 76.2% | yes |
| Imperfect careful | Parents' ending <= 8% | 0.0% | yes | 0.0% | yes |
| Imperfect careful | Moves in together in 40-60% of its good-or-better runs | 42.7% | yes | 44.3% | yes |
| Ideal careful | Parents' ending <= 2% | 0.0% | yes | 0.0% | yes |
| Book-heavy | Finishes book >= 95% | 100.0% | yes | 100.0% | yes |
| Book-heavy | Best ~45-55% | 49.6% | yes | 51.5% | yes |
| Book-heavy | Good or better = best (good ending <= 2%) | 0.0% | yes | 0.0% | yes |
| Book-heavy | Parents' ending or poor finances 15-30% | 17.1% | yes | 16.0% | yes |
| Grinder | Finishes book ~0% (<= 2%) | 0.0% | yes | 0.0% | yes |
| Grinder | Best 0% | 0.0% | yes | 0.0% | yes |
| Grinder | Good or better <= 10% | 0.0% | yes | 0.0% | yes |
| Grinder | Parents' ending <= 5% | 0.8% | yes | 0.8% | yes |
| Careless | Finishes book ~0-5% | 0.0% | yes | 0.0% | yes |
| Careless | Best ~0% (<= 2%) | 0.0% | yes | 0.0% | yes |
| Careless | Good or better <= 10% | 0.0% | yes | 0.0% | yes |
| Careless | Parents' ending or poor finances >= 60% | 87.1% | yes | 86.9% | yes |
| Greedy-optimal* | Best 0% | 0.0% | yes | 0.0% | yes |
| Greedy-optimal* | Good or better 0% | 0.0% | yes | 0.0% | yes |
| Imperfect careful | L arc: median L on day 14 25-32 (holding at the floor) | 25.0 | yes | 25.0 | yes |
| Imperfect careful | L arc: median L on day 21 18-28 (the good day) | 22.0 | yes | 22.0 | yes |
| Imperfect careful | L arc: median peak T in days 29-35 55-75 | 74.2 | yes | 74.8 | yes |
| Imperfect careful | L arc: median L on day 42 12-28 | 18.0 | yes | 18.4 | yes |
| Imperfect careful | Average T over the run 28-40 | 32.2 | yes | 32.6 | yes |
| Imperfect careful | S above 30 on >= 3 days of week 5 in >= 60% of runs | 47.9% | **no** | 48.4% | **no** |
| Imperfect careful | Misses the stress goal in 10-15% of runs | 12.8% | yes | 13.6% | yes |
| Imperfect careful | Tense evenings 0.3-1.5 per run | 0.33 | yes | 0.38 | yes |
| Ideal careful | Meets the stress goal in >= 90% of runs | 96.5% | yes | 96.5% | yes |
| Ideal careful | Median peak T in days 29-35 50-70 | 72.1 | **no** | 72.1 | **no** |
| Book-heavy | Meets the stress goal in >= 60% of runs | 77.3% | yes | 78.0% | yes |
| Grinder | Average T 60-85 | 79.5 | yes | 79.6 | yes |
| Grinder | L >= 40 on day 42 in >= 80% of runs | 100.0% | yes | 100.0% | yes |
| Grinder | Fails the stress goal in >= 80% of runs | 100.0% | yes | 100.0% | yes |
| Grinder | Median days at T = 100 <= 15 | 15 days | yes | 15 days | yes |
| Imperfect careful | Trap check: L >= 40 entered before day 36, >= 25% recover within 7 days (best rescue or the early-warning response) | plain 97%, best rescue 97% | yes | - | - |
| Imperfect careful | Lowest cash in days 28-35 in >= 60% of runs | 63.4% | yes | 67.0% | yes |
| Imperfect careful | Holds 7-9 picked effects at the end (shop items separate) | 7.0 picked (+ 2.4 bought) | yes | 6.9 picked (+ 2.4 bought) | **no** |
| Effects | No single offered effect in > 70% of top-decile runs (value-based policies) | highest: boundaries for book_heavy, 64% | yes | highest: boundaries for book_heavy, 66% | yes |
| Imperfect careful | CAT tool picked 40-60% of the time when offered | 51% | yes | 50% | yes |
| Effects | No dead effects | sunday_brunch | **no** | sunday_brunch | **no** |
| Effects | Every shop item bought by a value-based policy in >= 10% of runs | reading_nook below 10% | **no** | reading_nook below 10% | **no** |
| Imperfect careful | Effect boost: average +5-12% | +6.8% | yes | +6.6% | yes |
| Imperfect careful | Effect boost: last 5 workdays +7-15% | +7.5% | yes | +7.4% | yes |
| Imperfect careful | Feedback: longest gap without a job payment <= 10 days in >= 80% of runs | 81% | yes | 80% | **no** |
| Imperfect careful | Story job accepted in >= 70% of runs (declinable) | 90% | yes | 100% | yes |
| Imperfect careful | Accepts client C's urgent commission in 50-80% of runs | 64% | yes | 65% | yes |
| Imperfect careful | Urgent commission always taken costs best <= 10 points | 13.1 points | **no** | - | - |
| Imperfect careful | Urgent commission always taken raises the moving-in share (of good+) by >= 5 points | +5.0 points | **no** | - | - |

**43 of 49 met** (round 5: 31 of 46). The misses: S above 30 in week 5, ideal careful's peak (72 vs 70), Sunday
brunch, the reading nook, and the two urgent-commission rows (cost 13.1 points; gain +5.0, just under).

## 10. Cash charts

![Cash over time](charts/cash_over_time_round6.png)

![Day of lowest cash](charts/lowest_cash_day_round6.png)

## 11. Effects

Pick rates and holds are over offers each policy saw. v0.7: an L relief is valued only for the part above the floor
that applies on the day (§8.5), so L effects are worth little while L sits at 25.

### Offers by source, skips and effects held (per run, mean)

| Policy | Weekly | Work milestone | Book milestone | Shop buys | Skip rate | Skip rate: weekly / work / book | Held at end: picked + bought | Effect boost avg / last 5 workdays |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 5.0 | 1.02 | 2.36 | 2.41 | 16% | 12% / 20% / 24% | 7.0 + 2.4 | +6.8% / +7.5% |
| Ideal careful | 5.0 | 1.04 | 2.61 | 2.39 | 17% | 13% / 19% / 24% | 7.2 + 2.4 | +6.9% / +7.2% |
| Book-heavy | 5.0 | 0.89 | 3.00 | 2.01 | 18% | 20% / 50% / 6% | 7.3 + 2.0 | +1.8% / -0.0% |
| Grinder | 5.0 | 1.28 | 0.00 | 5.00 | 49% | 48% / 51% / - | 3.2 + 5.0 | +14.5% / +17.3% |
| Careless | 5.0 | 0.52 | 0.06 | 1.87 | 0% | 0% / 0% / 0% | 5.6 + 1.9 | +4.3% / +8.1% |
| Greedy-optimal* | 5.0 | 1.40 | 0.00 | 3.00 | 31% | 30% / 34% / - | 4.4 + 3.0 | +15.0% / +20.0% |

Targets: imperfect careful holds 7–9 **picked** effects (§8.1, v0.7: shop items counted separately); its boost is +5–12% on average and +7–15% in the last 5 workdays (§8.2). "Effect boost" = the effects' multiplier on pay per paid hour (efficiency × throughput × rate effects), averaged over the hours worked. Careless never skips (it picks at random).

### Offered effects: pick rate when offered, and share of runs holding each

Left block: pick rate when the effect is one of the three offered. Right block: share of all runs holding it at the end / share of top-decile runs (by end value) that picked it from an offer.

| Effect | Category | pick: Imperfect careful | pick: Ideal careful | pick: Book-heavy | pick: Grinder | pick: Careless | pick: Greedy-optimal* | held all / top10: Imperfect careful | held all / top10: Ideal careful | held all / top10: Book-heavy | held all / top10: Grinder | held all / top10: Careless | held all / top10: Greedy-optimal* |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| deep_focus | efficiency 📖 | 28% | 25% | 45% | 44% | 34% | 56% | 20% / 26% | 18% / 24% | 32% / 31% | 23% / 26% | 16% / 16% | 29% / 32% |
| context_switcher | efficiency | 34% | 38% | 24% | 46% | 34% | 18% | 23% / 22% | 26% / 28% | 19% / 20% | 22% / 18% | 15% / 12% | 10% / 10% |
| morning_person | efficiency | 59% | 59% | 33% | 76% | 32% | 52% | 36% / 34% | 37% / 44% | 24% / 28% | 36% / 43% | 15% / 16% | 27% / 32% |
| night_owl | efficiency | 0% | 0% | 0% | 0% | 31% | 51% | 0% / 0% | 0% / 0% | 0% / 2% | 0% / 0% | 14% / 10% | 26% / 25% |
| pomodoro | efficiency | 80% | 79% | 44% | 0% | 32% | 0% | 47% / 46% | 48% / 50% | 31% / 33% | 0% / 0% | 14% / 14% | 0% / 0% |
| sunday_planning | efficiency | 26% | 24% | 10% | 76% | 32% | 70% | 17% / 17% | 17% / 16% | 8% / 12% | 36% / 48% | 15% / 20% | 34% / 32% |
| cat_tool | throughput | 51% | 50% | 0% | 97% | 35% | 97% | 32% / 33% | 33% / 38% | 0% / 0% | 43% / 46% | 16% / 11% | 44% / 42% |
| termbase | throughput | 3% | 3% | 0% | 37% | 33% | 40% | 2% / 4% | 2% / 2% | 0% / 1% | 18% / 12% | 15% / 13% | 20% / 17% |
| pe_veteran | throughput 📖 | 5% | 5% | 1% | 29% | 33% | 27% | 4% / 2% | 4% / 2% | 0% / 0% | 15% / 9% | 16% / 11% | 15% / 14% |
| direct_network | rate | 12% | 13% | 24% | 34% | 33% | 53% | 12% / 6% | 14% / 4% | 24% / 12% | 22% / 12% | 19% / 17% | 34% / 22% |
| specialist_niche | rate | 56% | 54% | 33% | 88% | 33% | 83% | 44% / 48% | 44% / 56% | 30% / 32% | 50% / 54% | 20% / 20% | 47% / 45% |
| rush_specialist | rate | 10% | 11% | 10% | 80% | 33% | 82% | 10% / 5% | 12% / 5% | 11% / 6% | 45% / 38% | 20% / 17% | 48% / 52% |
| loyal_client | rate | 8% | 9% | 17% | 18% | 34% | 28% | 8% / 2% | 9% / 3% | 18% / 7% | 13% / 5% | 20% / 18% | 19% / 10% |
| fast_invoicer | cash_flow | 41% | 40% | 58% | 0% | 34% | 0% | 35% / 21% | 36% / 22% | 53% / 46% | 0% / 0% | 20% / 18% | 0% / 0% |
| invoice_reminders | cash_flow | 18% | 18% | 17% | 0% | 32% | 0% | 18% / 14% | 18% / 14% | 17% / 12% | 0% / 0% | 20% / 20% | 0% / 0% |
| deposit_terms | cash_flow | 35% | 36% | 55% | 0% | 35% | 0% | 29% / 22% | 30% / 21% | 44% / 42% | 0% / 0% | 20% / 73% | 0% / 0% |
| side_class | cash_flow | 49% | 47% | 34% | 0% | 32% | 85% | 40% / 46% | 41% / 55% | 30% / 40% | 0% / 0% | 19% / 21% | 48% / 50% |
| frugal_cooking | cash_flow | 52% | 51% | 60% | 0% | 31% | 70% | 41% / 43% | 42% / 48% | 49% / 52% | 0% / 0% | 20% / 26% | 41% / 44% |
| morning_pages | stress | 45% | 44% | 77% | 0% | 33% | 0% | 38% / 38% | 39% / 36% | 59% / 56% | 0% / 0% | 19% / 18% | 0% / 0% |
| long_walk | stress | 3% | 3% | 23% | 0% | 33% | 0% | 3% / 3% | 3% / 4% | 23% / 21% | 0% / 0% | 20% / 20% | 0% / 0% |
| boundaries | stress | 22% | 23% | 92% | 0% | 32% | 0% | 21% / 18% | 22% / 11% | 67% / 64% | 0% / 0% | 20% / 20% | 0% / 0% |
| shared_calendar | her | 13% | 14% | 0% | 0% | 36% | 0% | 13% / 14% | 14% / 13% | 0% / 0% | 0% / 0% | 22% / 18% | 0% / 0% |
| sunday_brunch | her | 9% | 9% | 5% | 0% | 34% | 0% | 9% / 8% | 9% / 8% | 5% / 8% | 0% / 0% | 20% / 16% | 0% / 0% |
| quiet_company | her 📖 | 16% | 15% | 0% | 0% | 35% | 0% | 15% / 13% | 15% / 14% | 0% / 0% | 0% / 0% | 20% / 18% | 0% / 0% |
| evening_walks | her | 18% | 19% | 6% | 0% | 33% | 0% | 17% / 18% | 18% / 18% | 6% / 8% | 0% / 0% | 20% / 16% | 0% / 0% |
| walk_routine | pet | 71% | 72% | 86% | 0% | 36% | 0% | 52% / 51% | 54% / 49% | 63% / 62% | 0% / 0% | 21% / 17% | 0% / 0% |
| reading_aloud | pet 📖 | 63% | 62% | 36% | 0% | 31% | 0% | 49% / 48% | 51% / 49% | 31% / 25% | 0% / 0% | 19% / 24% | 0% / 0% |
| neighbor_sitter | pet | 17% | 18% | 14% | 0% | 35% | 0% | 16% / 20% | 17% / 20% | 15% / 10% | 0% / 0% | 21% / 24% | 0% / 0% |
| margin_notes | book 📖 | 2% | 2% | 28% | 0% | 33% | 0% | 2% / 1% | 3% / 2% | 25% / 24% | 0% / 0% | 20% / 16% | 0% / 0% |
| writing_group | book 📖 | 60% | 58% | 56% | 0% | 35% | 0% | 46% / 50% | 47% / 47% | 42% / 42% | 0% / 0% | 20% / 16% | 0% / 0% |

### Shop items: share of runs that bought each

Value-based policies buy when the item's estimated value exceeds its price (§8.5), keeping a cash reserve. Careless buys at random.

| Item | Category | Price | Imperfect careful | Ideal careful | Book-heavy | Grinder | Careless | Greedy-optimal* |
|---|---|---|---|---|---|---|---|---|
| coworking | efficiency | $0 + $60/wk | 0% | 0% | 0% | 100% | 32% | 100% |
| headphones | efficiency | $120 | 100% | 100% | 100% | 100% | 31% | 100% |
| second_monitor | throughput | $180 | 42% | 40% | 0% | 100% | 30% | 100% |
| reading_nook | stress | $150 | 0% | 0% | 1% | 0% | 32% | 0% |
| puppy_class | pet | $60 | 99% | 99% | 100% | 100% | 31% | 0% |
| sturdy_toys | pet | $40 | 0% | 0% | 0% | 100% | 30% | 0% |

**Dead effects** (held by no run of any policy, or picked < 10% of the time when offered by every value-based policy): sunday_brunch.

**Shop items no value-based policy buys in ≥ 10% of runs:** reading_nook.

### The L-relieving effects: round 5 → round 6 (§8.4)

Pick rate when offered (reading nook: share of runs that bought it; it now costs $150) and skip rate. Round 5 had no floor; in round 6, L reliefs are valued only for the part above the floor that applies on the day (§8.5), so these effects are worth little while L sits at 25. Long walk: 1 h (was 2 h).

| Policy | morning_pages pick | long_walk pick | sunday_brunch pick | reading_nook bought | Skip rate |
|---|---|---|---|---|---|
| Imperfect careful | 45% → 45% | 0% → 3% | 15% → 9% | 100% → 0% | 16% → 16% |
| Ideal careful | 46% → 44% | 0% → 3% | 15% → 9% | 100% → 0% | 16% → 17% |
| Book-heavy | 83% → 77% | 19% → 23% | 18% → 5% | 100% → 1% | 18% → 18% |
| Grinder | 0% → 0% | 0% → 0% | 0% → 0% | 0% → 0% | 49% → 49% |
| Careless | 33% → 33% | 33% → 33% | 34% → 34% | 32% → 32% | 0% → 0% |

Share of the L relief the floor wasted, imperfect careful: morning_pages 19%, long_walk 21%, sunday_brunch -, reading_nook -, skip 1%.

### Synergies: share of runs holding both effects

| Policy | quiet_house | first_audience | steady_hands |
|---|---|---|---|
| Imperfect careful | 20% | 24% | 0% |
| Ideal careful | 18% | 26% | 0% |
| Book-heavy | 32% | 18% | 0% |
| Grinder | 23% | 0% | 2% |
| Careless | 5% | 3% | 3% |
| Greedy-optimal* | 29% | 0% | 3% |

### Cap hits: share of runs where a category's summed bonus went over its cap at least once

| Policy | efficiency (cap +40%) | throughput (cap +15%) | rate (cap +25%) | stress_relief (cap +30%) | book (cap +20%) |
|---|---|---|---|---|---|
| Imperfect careful | 0% | 1% | 0% | 67% | 0% |
| Ideal careful | 0% | 1% | 0% | 68% | 0% |
| Book-heavy | 0% | 0% | 0% | 73% | 1% |
| Grinder | 0% | 9% | 0% | 0% | 0% |
| Careless | 0% | 3% | 0% | 32% | 0% |
| Greedy-optimal* | 0% | 9% | 0% | 0% | 0% |

### Combos over-represented in the top decile (lift = share in top 10% / share overall)

| Policy | Top combos |
|---|---|
| Imperfect careful | deep_focus+morning_person (×1.70), deep_focus+second_monitor (×1.58), neighbor_sitter+side_class (×1.57) |
| Ideal careful | deep_focus+specialist_niche (×1.96), deep_focus+side_class (×1.89), shared_calendar+side_class (×1.70) |
| Book-heavy | headphones+sunday_brunch (×1.65), puppy_class+sunday_brunch (×1.65), sunday_planning+walk_routine (×1.60) |
| Grinder | deep_focus+sunday_planning (×1.76), morning_person+sunday_planning (×1.60), cat_tool+sunday_planning (×1.41) |
| Careless | deposit_terms+sturdy_toys (×4.32), deposit_terms+second_monitor (×3.73), deposit_terms+puppy_class (×3.46) |
| Greedy-optimal* | deep_focus+morning_person (×1.32), frugal_cooking+rush_specialist (×1.28), frugal_cooking+morning_person (×1.27) |

- **Picked effects 7.0** (target 7–9, at the lower edge) plus 2.4 shop items.
- **The floored valuation ends the reading nook** (100% → 0% bought): at $150 for −0.5 L on days L is at the floor,
  it is worth almost nothing to a value-based policy. **Sunday brunch** (9%) is dead for the same reason, and the
  long walk is picked 3% (23% by book-heavy).
- Morning pages hold (45%), because their S relief and book-hour relief still count.
- The stress-relief cap is hit in 67% of imperfect careful's runs.

## 12. Regular clients, the story job and imperfect careful's slips

Jobs accepted per run from each regular client (B includes the day-1 job; A includes the story job).

| Policy | Client A jobs | Client B jobs | Client C jobs | Story job taken | Story job declined |
|---|---|---|---|---|---|
| Imperfect careful | 3.1 | 3.7 | 1.3 | 90% | 10% |
| Ideal careful | 2.9 | 4.0 | 1.3 | 91% | 9% |
| Book-heavy | 2.4 | 3.7 | 0.9 | 93% | 7% |
| Grinder | 3.8 | 3.6 | 1.5 | 96% | 4% |
| Careless | 3.4 | 3.6 | 2.1 | 69% | 31% |
| Greedy-optimal* | 3.4 | 5.7 | 2.9 | 62% | 38% |
| Imperfect careful (story forced) | 3.3 | 3.6 | 1.3 | 100% | 0% |
| Ideal careful (story forced) | 3.1 | 3.9 | 1.3 | 100% | 0% |
| Book-heavy (story forced) | 2.5 | 3.7 | 0.9 | 100% | 0% |
| Grinder (story forced) | 3.8 | 3.6 | 1.5 | 100% | 0% |
| Careless (story forced) | 3.9 | 3.5 | 2.1 | 100% | 0% |
| Greedy-optimal* (story forced) | 4.1 | 5.7 | 2.9 | 100% | 0% |

**Imperfect careful's slips per run (main variant):** 1.45 skipped evenings with her, 1.39 days with 0.5 h less pet care, 0.81 jobs accepted that didn't fit.

Client C gives imperfect careful 1.3 jobs per run, the same as rounds 4–5. Slips per run: 1.45 skipped evenings with
her, 1.39 short pet-care days, 0.81 jobs that didn't fit.

## 13. Failure and trap analysis (§10.7)

Main variant (with effects, story job declinable). Every player policy; greedy-optimal is left out.

### 13.1 Why parents' endings happen

Cut-off at day 36. The two extra columns re-run the same seeds with the support events, then the early warning,
switched off.

**Imperfect careful:** no parents' endings.

**Ideal careful:** no parents' endings.

**Book-heavy:** 71 parents' endings (4% of runs). First-crisis causes: rent day 90%, pet illness bill 4%, running costs, no income 4%, late payment 1%. Median cash on the first 8 days from the first crisis: -944, 394, 1,090, 1,044, 1,021, 991, 979, -539.

| Most common chains (median days) | Share of parents' runs | Share of all runs |
|---|---|---|
| first crisis: rent day (d31) → rent_late (d31) → early_payment (d38) → borrow (d38) → parents: floor (d41) | 90% | 3% |
| first crisis: pet illness bill (d30) → early_payment (d30) → rent_late (d31) → borrow (d31) → parents: floor (d40) | 4% | 0% |
| first crisis: running costs, no income (d34) → early_payment (d34) → borrow (d35) → parents: floor (d40) | 4% | 0% |
| first crisis: late payment (d32) → early_payment (d32) → borrow (d33) → parents: floor (d39) | 1% | 0% |

**Grinder:** 15 parents' endings (1% of runs). First-crisis causes: rent day 40%, running costs, no income 40%, pet illness bill 13%, late payment 7%. Median cash on the first 8 days from the first crisis: -148, 488, 519, 503, 452, 461, 617, -60.

| Most common chains (median days) | Share of parents' runs | Share of all runs |
|---|---|---|
| first crisis: rent day (d31) → rent_late (d31) → early_payment (d38) → borrow (d38) → parents: floor (d42) | 33% | 0% |
| first crisis: running costs, no income (d5) → early_payment (d5) → rent_late (d31) → borrow (d38) → parents: floor (d38) | 27% | 0% |
| first crisis: pet illness bill (d30) → early_payment (d30) → rent_late (d31) → borrow (d35) → parents: floor (d38) | 13% | 0% |
| first crisis: running costs, no income (d18) → early_payment (d18) → borrow (d20) → parents: floor (d24) | 13% | 0% |
| first crisis: late payment (d32) → early_payment (d32) → borrow (d36) → parents: floor (d40) | 7% | 0% |

**Careless:** 1487 parents' endings (74% of runs). First-crisis causes: rent day 89%, urgent commission late 3%, pet illness bill 3%, running costs, no income 2%, late payment 1%, illness day 1%. Median cash on the first 8 days from the first crisis: -676, 683, 850, 790, 735, 725, 692, -866.

| Most common chains (median days) | Share of parents' runs | Share of all runs |
|---|---|---|
| first crisis: rent day (d31) → rent_late (d31) → early_payment (d38) → borrow (d38) → parents: floor (d38) | 60% | 45% |
| first crisis: rent day (d31) → rent_late (d31) → borrow (d38) → parents: floor (d38) | 28% | 21% |
| first crisis: pet illness bill (d30) → early_payment (d30) → rent_late (d31) → borrow (d33) → parents: floor (d38) | 3% | 2% |
| first crisis: urgent commission late (d33) → early_payment (d33) → borrow (d35) → parents: floor (d39) | 2% | 2% |
| first crisis: late payment (d33) → early_payment (d33) → borrow (d34) → parents: floor (d38) | 1% | 1% |

Parents' endings are book-heavy (4%), the grinder (1%) and careless (74%). For all three, the day-31 rent overdraws
the account, the lifelines hold for about a week, and the floor comes on day 38–41. Careful players have none.

### 13.2 Where the game is hardest: the week each goal is lost for good

Share of all runs that lose each goal for good in each week. Lost for good: pet = the deficit day that takes the weighted count above 4; relationship = the second missed week, or a second missed week in a row (or the loan coming due unpaid); book = the day the remaining work no longer fits the policy's own book hours at base speed (or day 42); stress = the 7th day with T > 70, or the first day of the final stretch with L > 40 (or day 42 if only the day-36–42 average fails); finances = the parents' day, the day the debt still open on day 42 was taken, or the first day of the final stretch below the $750 money value.

**Imperfect careful.** Hardest days: day 35 (0.15 goals per run); day 30 (0.07 goals per run); day 42 (0.06 goals per run).

| Goal lost in | wk1 | wk2 | wk3 | wk4 | wk5 | wk6 | Total |
|---|---|---|---|---|---|---|---|
| pet | 0% | 1% | 2% | 1% | 2% | 4% | 9% |
| relationship | 0% | 0% | 0% | 1% | 7% | 5% | 13% |
| book | 0% | 3% | 12% | 5% | 26% | 10% | 55% |
| stress | 0% | 0% | 0% | 2% | 10% | 1% | 13% |
| finances | 0% | 0% | 0% | 0% | 0% | 1% | 1% |

**Ideal careful.** Hardest days: day 35 (0.06 goals per run); day 30 (0.05 goals per run); day 31 (0.04 goals per run).

| Goal lost in | wk1 | wk2 | wk3 | wk4 | wk5 | wk6 | Total |
|---|---|---|---|---|---|---|---|
| pet | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| relationship | 0% | 0% | 0% | 0% | 0% | 1% | 1% |
| book | 0% | 0% | 6% | 2% | 22% | 8% | 38% |
| stress | 0% | 0% | 0% | 0% | 3% | 1% | 4% |
| finances | 0% | 0% | 0% | 0% | 0% | 1% | 1% |

**Book-heavy.** Hardest days: day 31 (0.18 goals per run); day 42 (0.10 goals per run); day 30 (0.07 goals per run).

| Goal lost in | wk1 | wk2 | wk3 | wk4 | wk5 | wk6 | Total |
|---|---|---|---|---|---|---|---|
| pet | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| relationship | 0% | 0% | 0% | 0% | 0% | 1% | 1% |
| book | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| stress | 0% | 0% | 0% | 0% | 19% | 4% | 23% |
| finances | 0% | 0% | 0% | 0% | 17% | 31% | 48% |

**Grinder.** Hardest days: day 1 (1.00 goals per run); day 14 (0.87 goals per run); day 21 (0.28 goals per run).

| Goal lost in | wk1 | wk2 | wk3 | wk4 | wk5 | wk6 | Total |
|---|---|---|---|---|---|---|---|
| pet | 10% | 61% | 25% | 3% | 0% | 0% | 100% |
| relationship | 0% | 71% | 23% | 6% | 1% | 0% | 100% |
| book | 100% | 0% | 0% | 0% | 0% | 0% | 100% |
| stress | 0% | 18% | 36% | 45% | 1% | 0% | 100% |
| finances | 0% | 0% | 0% | 0% | 0% | 2% | 3% |

**Careless.** Hardest days: day 1 (1.00 goals per run); day 38 (0.51 goals per run); day 14 (0.45 goals per run).

| Goal lost in | wk1 | wk2 | wk3 | wk4 | wk5 | wk6 | Total |
|---|---|---|---|---|---|---|---|
| pet | 10% | 62% | 24% | 3% | 1% | 0% | 100% |
| relationship | 0% | 37% | 30% | 25% | 7% | 0% | 99% |
| book | 100% | 0% | 0% | 0% | 0% | 0% | 100% |
| stress | 0% | 0% | 4% | 89% | 6% | 0% | 100% |
| finances | 0% | 0% | 0% | 0% | 7% | 89% | 96% |

Day 35 is imperfect careful's hardest day (0.15 goals lost per run): the week-5 relationship check and the stress
goal (10% of runs lose it in week 5). Its book is lost in week 3 (12%) and week 5 (26%).

### 13.3 Traps: situations that are hard to get out of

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
| `high_T_high_L` | 48% | 48% | 30 | 92% / 68% | 94% / 66% | 92% / 68% | 92% / 67% | 92% / 69% | 92% / 66% | 58% / 19% | 91% / 67% | day_off |
| `broke_with_loan` | 0% | 0% | 40 | - / - | - | - | - | - | - | - | - | - |
| `tense_two_weeks` | 6% | 0% | 42 | - / - | - | - | - | - | - | - | - | - |
| `two_deadlines_behind` | 1% | 0% | 34 | 100% / 50% | - | - | - | - | - | - | - | - |
| `spiral` | 11% | 11% | 35 | 69% / 22% | 71% / 19% | 71% / 21% | 69% / 20% | 80% / 19% | 66% / 20% | 25% / 0% | 69% / 22% | her_evening |
| `long_high` | 95% | 95% | 29 | 97% / 78% | 97% / 75% | 97% / 78% | 97% / 78% | 97% / 80% | 97% / 78% | 11% / 22% | 97% / 78% | early_payment |
| `rent_deferred` | 26% | 26% | 31 | 100% / 68% | 100% / 66% | 100% / 68% | 100% / 67% | 100% / 72% | 100% / 66% | 100% / 10% | 100% / 68% | skip_book |
| `cash_low` | 41% | 38% | 31 | 99% / 78% | 99% / 77% | 99% / 78% | 99% / 79% | 99% / 79% | 99% / 77% | 99% / 18% | 99% / 78% | decline_jobs |

**Ideal careful** (each cell: recovered within 7 days / good-or-better ending)

| State | Entered | Entered before d36 | Entry day (median) | No rescue | day off | decline jobs | early payment | her evening | skip book | Support off | Warning off | Best action |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `high_T_high_L` | 43% | 43% | 30 | 98% / 92% | 99% / 93% | 98% / 92% | 98% / 92% | 98% / 92% | 98% / 92% | 70% / 45% | 97% / 92% | day_off |
| `broke_with_loan` | 0% | 0% | 40 | - / - | - | - | - | - | - | - | - | - |
| `tense_two_weeks` | 3% | 0% | 42 | - / - | - | - | - | - | - | - | - | - |
| `two_deadlines_behind` | 0% | 0% | 31 | 100% / 67% | - | - | - | - | - | - | - | - |
| `spiral` | 5% | 5% | 35 | 89% / 55% | 90% / 61% | 88% / 49% | 86% / 52% | 97% / 53% | 88% / 53% | 36% / 0% | 91% / 54% | her_evening |
| `long_high` | 93% | 93% | 29 | 100% / 95% | 100% / 94% | 100% / 94% | 100% / 95% | 100% / 95% | 100% / 95% | 16% / 42% | 100% / 95% | skip_book |
| `rent_deferred` | 25% | 25% | 31 | 100% / 88% | 100% / 88% | 100% / 86% | 100% / 87% | 100% / 88% | 100% / 87% | 100% / 23% | 100% / 89% | skip_book |
| `cash_low` | 39% | 36% | 31 | 99% / 95% | 99% / 96% | 99% / 95% | 99% / 94% | 99% / 95% | 99% / 94% | 99% / 36% | 99% / 95% | skip_book |

**Book-heavy** (each cell: recovered within 7 days / good-or-better ending)

| State | Entered | Entered before d36 | Entry day (median) | No rescue | day off | decline jobs | early payment | her evening | skip book | Support off | Warning off | Best action |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `high_T_high_L` | 33% | 32% | 30 | 99% / 57% | 99% / 46% | 99% / 49% | 99% / 56% | 99% / 57% | 99% / 57% | 77% / 26% | 99% / 57% | her_evening |
| `broke_with_loan` | 16% | 0% | 39 | 71% / 14% | - | - | - | - | - | - | - | - |
| `tense_two_weeks` | 2% | 0% | 42 | - / - | - | - | - | - | - | - | - | - |
| `two_deadlines_behind` | 0% | 0% | - | - / - | - | - | - | - | - | - | - | - |
| `spiral` | 4% | 2% | 35 | 60% / 0% | 56% / 0% | 56% / 0% | 54% / 2% | 83% / 0% | 60% / 0% | 21% / 0% | 60% / 0% | her_evening |
| `long_high` | 96% | 96% | 29 | 100% / 50% | 100% / 42% | 100% / 40% | 100% / 49% | 100% / 50% | 100% / 50% | 14% / 20% | 100% / 50% | skip_book |
| `rent_deferred` | 80% | 80% | 31 | 100% / 42% | 100% / 29% | 100% / 25% | 100% / 40% | 100% / 42% | 100% / 42% | 100% / 13% | 100% / 42% | skip_book |
| `cash_low` | 72% | 39% | 35 | 94% / 56% | 94% / 51% | 94% / 43% | 98% / 56% | 94% / 56% | 94% / 56% | 93% / 26% | 94% / 56% | early_payment |

**Grinder** (each cell: recovered within 7 days / good-or-better ending)

| State | Entered | Entered before d36 | Entry day (median) | No rescue | day off | decline jobs | early payment | her evening | skip book | Support off | Warning off | Best action |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `high_T_high_L` | 100% | 100% | 22 | 15% / 0% | 46% / 0% | 24% / 0% | 15% / 0% | 14% / 0% | 15% / 0% | 17% / 0% | 15% / 0% | day_off |
| `broke_with_loan` | 1% | 0% | 39 | 50% / 0% | - | - | - | - | - | - | - | - |
| `tense_two_weeks` | 82% | 50% | 35 | 20% / 0% | 21% / 0% | 21% / 0% | 20% / 0% | 20% / 0% | 20% / 0% | 20% / 0% | 20% / 0% | day_off |
| `two_deadlines_behind` | 5% | 3% | 33 | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | skip_book |
| `spiral` | 99% | 94% | 28 | 28% / 0% | 30% / 0% | 33% / 0% | 28% / 0% | 27% / 0% | 28% / 0% | 31% / 0% | 28% / 0% | decline_jobs |
| `long_high` **TRAP** | 100% | 100% | 22 | 9% / 0% | 16% / 0% | 9% / 0% | 8% / 0% | 8% / 0% | 9% / 0% | 12% / 0% | 9% / 0% | day_off |
| `rent_deferred` | 12% | 12% | 31 | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | skip_book |
| `cash_low` | 92% | 92% | 4 | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | skip_book |

**Careless** (each cell: recovered within 7 days / good-or-better ending)

| State | Entered | Entered before d36 | Entry day (median) | No rescue | day off | decline jobs | early payment | her evening | skip book | Support off | Warning off | Best action |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `high_T_high_L` **TRAP** | 100% | 100% | 30 | 6% / 0% | 8% / 0% | 7% / 0% | 7% / 0% | 9% / 0% | 6% / 0% | 5% / 0% | 6% / 0% | her_evening |
| `broke_with_loan` | 86% | 5% | 38 | 32% / 0% | 31% / 0% | 31% / 0% | 33% / 0% | 32% / 0% | 32% / 0% | 31% / 0% | 32% / 0% | early_payment |
| `tense_two_weeks` | 15% | 1% | 42 | 0% / 0% | - | - | - | - | - | - | - | - |
| `two_deadlines_behind` | 100% | 100% | 12 | 36% / 0% | 24% / 0% | 46% / 0% | 36% / 0% | 36% / 0% | 36% / 0% | 36% / 0% | 36% / 0% | decline_jobs |
| `spiral` **TRAP** | 67% | 53% | 35 | 8% / 0% | 7% / 0% | 7% / 0% | 7% / 0% | 6% / 0% | 8% / 0% | 8% / 0% | 8% / 0% | skip_book |
| `long_high` **TRAP** | 100% | 100% | 25 | 14% / 0% | 14% / 0% | 14% / 0% | 15% / 0% | 15% / 0% | 14% / 0% | 3% / 0% | 14% / 0% | her_evening |
| `rent_deferred` | 82% | 82% | 31 | 99% / 0% | 99% / 0% | 99% / 0% | 99% / 0% | 99% / 0% | 99% / 0% | 99% / 0% | 99% / 0% | skip_book |
| `cash_low` | 53% | 41% | 31 | 96% / 0% | 95% / 0% | 95% / 0% | 98% / 0% | 96% / 0% | 96% / 0% | 95% / 0% | 96% / 0% | early_payment |

### 13.4 Traps found

| Policy | State | Entered before d36 | Entry day (median) | Recovery: none / best rescue | Best action | Good+ with best action |
|---|---|---|---|---|---|---|
| Grinder | `long_high` | 100% | 22 | 9% / 16% | day_off | 0% |
| Careless | `high_T_high_L` | 100% | 30 | 6% / 9% | her_evening | 0% |
| Careless | `spiral` | 53% | 35 | 8% / 8% | skip_book | 0% |
| Careless | `long_high` | 100% | 25 | 14% / 15% | her_evening | 0% |

- **Traps:** the grinder's L ≥ 40 (9% recover, 16% with a day off) and careless's high T + L, spiral and L ≥ 40.
- **Careful players are not trapped, but only because of support.** Imperfect careful's L ≥ 40 recovers in 97%;
  with support off, 11%. Its high-T-high-L state recovers in 92% (58% with support off).
- **The trap check is now meaningful:** 95% of imperfect careful's runs enter L ≥ 40 before day 36 (round 5: 4 runs).
- Cash states are not traps (94–100% recover).

## 14. Sensitivity

Each parameter at its low / baseline / high value (±25% unless stated; on/off and stricter/looser rows list their two sides), all else at the tuned config, with effects and the story job declinable, 2,000 seeds per point. Sorted by the largest change in any player policy's parents' / best / good-or-better / stress-goal-missed share. NET is fixed (§4) and shown as a reference row only. "Stress missed" = share of runs missing the stress goal.

| Parameter | Max swing | Imp. careful best | Imp. careful good+ | Imp. careful stress missed | Imp. careful finishes book | Ideal careful stress missed | Book-heavy best | Book-heavy parents/poor | Grinder stress missed | Careless parents/poor |
|---|---|---|---|---|---|---|---|---|---|---|
| book remaining hours H (-25% / +25%) | 56 pp | 74% / 42% / 2% | 80% / 79% / 76% | 10% / 13% / 15% | 86% / 45% / 2% | 3% / 4% / 5% | 51% / 50% / 47% | 16% / 17% / 18% | 100% / 100% / 100% | 86% / 87% / 87% |
| rent (-25% / +25%) | 34 pp | 45% / 42% / 35% | 83% / 79% / 67% | 7% / 13% / 25% | 46% / 45% / 40% | 1% / 4% / 12% | 78% / 50% / 19% | 5% / 17% / 41% | 100% / 100% / 100% | 70% / 87% / 94% |
| starting cash (-25% / +25%) | 31 pp | 37% / 42% / 45% | 71% / 79% / 83% | 22% / 13% / 7% | 41% / 45% / 46% | 10% / 4% / 1% | 21% / 50% / 76% | 38% / 17% / 5% | 99% / 100% / 100% | 93% / 87% / 73% |
| L load: her crunch (-25% / +25%) | 27 pp | 44% / 42% / 33% | 83% / 79% / 55% | 4% / 13% / 40% | 46% / 45% / 41% | 1% / 4% / 19% | 53% / 50% / 41% | 16% / 17% / 18% | 100% / 100% / 100% | 85% / 87% / 88% |
| support: triggers (L 40, T 70) (-25% / +25%) | 25 pp | 31% / 42% / 39% | 55% / 79% / 76% | 38% / 13% / 13% | 39% / 45% / 41% | 21% / 4% / 4% | 41% / 50% / 46% | 19% / 17% / 17% | 100% / 100% / 100% | 87% / 87% / 87% |
| finance-good bar (-25% / +25%) | 14 pp | 43% / 42% / 41% | 79% / 79% / 78% | 12% / 13% / 13% | 45% / 45% / 43% | 3% / 4% / 4% | 61% / 50% / 35% | 17% / 17% / 17% | 100% / 100% / 100% | 87% / 87% / 87% |
| effect sizes (-25% / +25%) | 14 pp | 35% / 42% / 54% | 74% / 79% / 83% | 16% / 13% / 8% | 37% / 45% / 57% | 4% / 4% / 3% | 39% / 50% / 54% | 23% / 17% / 14% | 100% / 100% / 100% | 90% / 87% / 84% |
| week 5: commission words (-25% / +25%) | 14 pp | 43% / 42% / 45% | 80% / 79% / 77% | 11% / 13% / 14% | 45% / 45% / 48% | 3% / 4% / 4% | 52% / 50% / 36% | 14% / 17% / 25% | 100% / 100% / 100% | 87% / 87% / 87% |
| L floor: everyday (25) (20 / 30) | 13 pp | 43% / 42% / 37% | 82% / 79% / 67% | 8% / 13% / 25% | 45% / 45% / 42% | 2% / 4% / 11% | 52% / 50% / 46% | 17% / 17% / 17% | 100% / 100% / 100% | 86% / 87% / 88% |
| busy-day threshold (-25% / +25%) | 9 pp | 38% / 42% / 43% | 70% / 79% / 80% | 22% / 13% / 11% | 41% / 45% / 46% | 9% / 4% / 2% | 48% / 50% / 50% | 18% / 17% / 17% | 100% / 100% / 100% | 88% / 87% / 87% |
| support: relief sizes (-25% / +25%) | 8 pp | 40% / 42% / 43% | 73% / 79% / 81% | 19% / 13% / 10% | 43% / 45% / 45% | 7% / 4% / 3% | 47% / 50% / 51% | 18% / 17% / 17% | 100% / 100% / 100% | 87% / 87% / 87% |
| L load: rent (-25% / +25%) | 7 pp | 42% / 42% / 42% | 80% / 79% / 77% | 12% / 13% / 14% | 45% / 45% / 44% | 2% / 4% / 5% | 52% / 50% / 48% | 17% / 17% / 17% | 100% / 100% / 100% | 87% / 87% / 87% |
| regular-client job rate (-25% / +25%) | 7 pp | 44% / 42% / 40% | 78% / 79% / 79% | 13% / 13% / 12% | 47% / 45% / 43% | 4% / 4% / 3% | 43% / 50% / 55% | 21% / 17% / 13% | 100% / 100% / 100% | 88% / 87% / 86% |
| support: earned conditions (stricter (3 weeks, 5 days, <= 1 deficit) / looser (1 week, 1 day, <= 4 deficits)) | 6 pp | 41% / 42% / 42% | 73% / 79% / 81% | 19% / 13% / 10% | 44% / 45% / 45% | 4% / 4% / 4% | 50% / 50% / 50% | 17% / 17% / 17% | 100% / 100% / 100% | 87% / 87% / 87% |
| random offer rate (-25% / +25%) | 6 pp | 46% / 42% / 38% | 80% / 79% / 77% | 12% / 13% / 13% | 49% / 45% / 40% | 4% / 4% / 3% | 44% / 50% / 55% | 18% / 17% / 15% | 100% / 100% / 100% | 87% / 87% / 87% |
| S sleep-recovery shares (-25% / +25%) | 5 pp | 40% / 42% / 43% | 74% / 79% / 80% | 17% / 13% / 11% | 43% / 45% / 46% | 6% / 4% / 3% | 49% / 50% / 50% | 17% / 17% / 17% | 100% / 100% / 100% | 87% / 87% / 87% |
| transformation-bill odds (-25% / +25%) | 5 pp | 42% / 42% / 41% | 80% / 79% / 79% | 12% / 13% / 13% | 45% / 45% / 44% | 3% / 4% / 4% | 52% / 50% / 47% | 15% / 17% / 18% | 100% / 100% / 100% | 84% / 87% / 88% |
| story job size (-25% / +25%) | 4 pp | 42% / 42% / 39% | 79% / 79% / 78% | 13% / 13% / 12% | 44% / 45% / 41% | 4% / 4% / 3% | 48% / 50% / 51% | 19% / 17% / 15% | 100% / 100% / 100% | 87% / 87% / 87% |
| payment delays (client types) (-25% / +25%) | 4 pp | 43% / 42% / 41% | 80% / 79% / 77% | 10% / 13% / 15% | 45% / 45% / 44% | 3% / 4% / 6% | 52% / 50% / 47% | 14% / 17% / 21% | 100% / 100% / 100% | 86% / 87% / 88% |
| PE share (-25% / +25%) | 3 pp | 42% / 42% / 42% | 78% / 79% / 78% | 13% / 13% / 13% | 46% / 45% / 44% | 4% / 4% / 4% | 50% / 50% / 46% | 16% / 17% / 18% | 100% / 100% / 100% | 86% / 87% / 88% |
| regular-client rate bonus (-25% / +25%) | 3 pp | 42% / 42% / 43% | 79% / 79% / 79% | 13% / 13% / 12% | 44% / 45% / 45% | 4% / 4% / 3% | 46% / 50% / 53% | 20% / 17% / 16% | 100% / 100% / 100% | 88% / 87% / 86% |
| skip reward (-25% / +25%) | 3 pp | 42% / 42% / 42% | 78% / 79% / 80% | 14% / 13% / 11% | 44% / 45% / 44% | 4% / 4% / 3% | 49% / 50% / 50% | 17% / 17% / 17% | 100% / 100% / 100% | 87% / 87% / 87% |
| L load: runway (-25% / +25%) | 3 pp | 42% / 42% / 42% | 79% / 79% / 78% | 12% / 13% / 14% | 45% / 45% / 45% | 3% / 4% / 4% | 50% / 50% / 49% | 17% / 17% / 17% | 100% / 100% / 100% | 87% / 87% / 87% |
| week 5: illness care hours (-25% / +25%) | 3 pp | 45% / 42% / 40% | 81% / 79% / 76% | 11% / 13% / 15% | 47% / 45% / 42% | 3% / 4% / 5% | 51% / 50% / 48% | 16% / 17% / 18% | 100% / 100% / 100% | 87% / 87% / 87% |
| parents'-ending cash floor (-25% / +25%) | 2 pp | 42% / 42% / 42% | 79% / 79% / 79% | 13% / 13% / 13% | 45% / 45% / 45% | 4% / 4% / 4% | 50% / 50% / 50% | 17% / 17% / 17% | 100% / 100% / 100% | 87% / 87% / 87% |
| late-payment share (-25% / +25%) | 2 pp | 42% / 42% / 42% | 80% / 79% / 77% | 11% / 13% / 14% | 44% / 45% / 44% | 2% / 4% / 5% | 50% / 50% / 49% | 16% / 17% / 18% | 100% / 100% / 100% | 87% / 87% / 88% |
| week 5: broken-night hours (-25% / +25%) | 2 pp | 44% / 42% / 41% | 79% / 79% / 77% | 12% / 13% / 14% | 46% / 45% / 44% | 3% / 4% / 4% | 51% / 50% / 49% | 16% / 17% / 18% | 100% / 100% / 100% | 87% / 87% / 87% |
| L relief: payment (-25% / +25%) | 2 pp | 42% / 42% / 42% | 77% / 79% / 79% | 15% / 13% / 11% | 44% / 45% / 45% | 5% / 4% / 3% | 49% / 50% / 50% | 17% / 17% / 17% | 100% / 100% / 100% | 87% / 87% / 87% |
| loan cap (-25% / +25%) | 2 pp | 42% / 42% / 42% | 79% / 79% / 79% | 13% / 13% / 13% | 45% / 45% / 45% | 4% / 4% / 4% | 50% / 50% / 50% | 17% / 17% / 17% | 100% / 100% / 100% | 87% / 87% / 87% |
| L floor: event (15) (10 / 20) | 2 pp | 42% / 42% / 41% | 79% / 79% / 77% | 13% / 13% / 14% | 45% / 45% / 44% | 3% / 4% / 4% | 50% / 50% / 49% | 17% / 17% / 17% | 100% / 100% / 100% | 87% / 87% / 87% |
| moving-in cost (-25% / +25%) | 2 pp | 42% / 42% / 41% | 79% / 79% / 78% | 12% / 13% / 13% | 45% / 45% / 43% | 3% / 4% / 3% | 49% / 50% / 50% | 17% / 17% / 17% | 100% / 100% / 100% | 87% / 87% / 87% |
| relief-evening size (-25% / +25%) | 1 pp | 42% / 42% / 42% | 78% / 79% / 79% | 13% / 13% / 12% | 45% / 45% / 45% | 4% / 4% / 3% | 49% / 50% / 50% | 17% / 17% / 17% | 100% / 100% / 100% | 87% / 87% / 87% |
| regular-client payment days (-25% / +25%) | 1 pp | 42% / 42% / 42% | 79% / 79% / 78% | 12% / 13% / 14% | 44% / 45% / 44% | 3% / 4% / 4% | 50% / 50% / 49% | 16% / 17% / 17% | 100% / 100% / 100% | 87% / 87% / 87% |
| L relief: book milestone (-25% / +25%) | 1 pp | 42% / 42% / 42% | 78% / 79% / 79% | 14% / 13% / 12% | 44% / 45% / 45% | 4% / 4% / 3% | 50% / 50% / 50% | 17% / 17% / 17% | 100% / 100% / 100% | 87% / 87% / 87% |
| conversion threshold (-25% / +25%) | 1 pp | 42% / 42% / 42% | 78% / 79% / 79% | 14% / 13% / 13% | 45% / 45% / 45% | 4% / 4% / 4% | 50% / 50% / 50% | 17% / 17% / 17% | 100% / 100% / 100% | 87% / 87% / 87% |
| sustained-S days (2 days / 4 days) | 1 pp | 42% / 42% / 42% | 78% / 79% / 79% | 13% / 13% / 13% | 45% / 45% / 45% | 4% / 4% / 3% | 50% / 50% / 50% | 17% / 17% / 17% | 100% / 100% / 100% | 87% / 87% / 87% |
| early warning (off / at L > 30) | 1 pp | 42% / 42% / 42% | 79% / 79% / 79% | 13% / 13% / 12% | 44% / 45% / 44% | 4% / 4% / 4% | 50% / 50% / 50% | 17% / 17% / 17% | 100% / 100% / 100% | 87% / 87% / 87% |
| leisure cap (-25% / +25%) | 1 pp | 42% / 42% / 42% | 78% / 79% / 79% | 13% / 13% / 13% | 44% / 45% / 45% | 4% / 4% / 4% | 50% / 50% / 50% | 17% / 17% / 17% | 100% / 100% / 100% | 87% / 87% / 87% |
| L load: loan (-25% / +25%) | 1 pp | 42% / 42% / 42% | 79% / 79% / 79% | 13% / 13% / 13% | 45% / 45% / 45% | 4% / 4% / 4% | 50% / 50% / 50% | 17% / 17% / 17% | 100% / 100% / 100% | 87% / 87% / 87% |
| tense-evening chances (-25% / +25%) | 1 pp | 42% / 42% / 42% | 79% / 79% / 78% | 12% / 13% / 13% | 45% / 45% / 45% | 3% / 4% / 4% | 50% / 50% / 49% | 17% / 17% / 17% | 100% / 100% / 100% | 87% / 87% / 87% |
| day-21 good-day relief (-25% / +25%) | 1 pp | 42% / 42% / 42% | 78% / 79% / 79% | 13% / 13% / 12% | 45% / 45% / 44% | 4% / 4% / 3% | 50% / 50% / 50% | 17% / 17% / 17% | 100% / 100% / 100% | 87% / 87% / 87% |
| L floor: drift rate (-25% / +25%) | 1 pp | 42% / 42% / 42% | 79% / 79% / 78% | 12% / 13% / 13% | 45% / 45% / 45% | 3% / 4% / 4% | 50% / 50% / 50% | 17% / 17% / 17% | 100% / 100% / 100% | 87% / 87% / 87% |
| L relief: good week (-25% / +25%) | 0 pp | 42% / 42% / 42% | 78% / 79% / 79% | 13% / 13% / 13% | 45% / 45% / 45% | 4% / 4% / 4% | 50% / 50% / 50% | 17% / 17% / 17% | 100% / 100% / 100% | 87% / 87% / 87% |
| unsettled-creature care (-25% / +25%) | 0 pp | 42% / 42% / 42% | 79% / 79% / 78% | 13% / 13% / 13% | 45% / 45% / 45% | 4% / 4% / 4% | 50% / 50% / 50% | 17% / 17% / 17% | 100% / 100% / 100% | 87% / 87% / 87% |
| conversion daily cap (-25% / +25%) | 0 pp | 42% / 42% / 42% | 79% / 79% / 79% | 13% / 13% / 13% | 45% / 45% / 45% | 3% / 4% / 4% | 50% / 50% / 50% | 17% / 17% / 17% | 100% / 100% / 100% | 87% / 87% / 87% |
| loan repayment window (5 days / 9 days) | 0 pp | 42% / 42% / 42% | 79% / 79% / 79% | 13% / 13% / 13% | 45% / 45% / 45% | 4% / 4% / 4% | 50% / 50% / 50% | 17% / 17% / 17% | 100% / 100% / 100% | 87% / 87% / 87% |
| exhausted-sleep bonus (-25% / +25%) | 0 pp | 42% / 42% / 42% | 79% / 79% / 79% | 13% / 13% / 13% | 45% / 45% / 45% | 4% / 4% / 4% | 50% / 50% / 50% | 17% / 17% / 17% | 100% / 100% / 100% | 87% / 87% / 87% |
| L floor: everyday from day 36 (10) (5 / 15) | 0 pp | 42% / 42% / 42% | 79% / 79% / 79% | 13% / 13% / 13% | 45% / 45% / 45% | 4% / 4% / 4% | 50% / 50% / 50% | 17% / 17% / 17% | 100% / 100% / 100% | 87% / 87% / 87% |
| conversion rate (-25% / +25%) | 0 pp | 42% / 42% / 42% | 79% / 79% / 79% | 13% / 13% / 13% | 45% / 45% / 45% | 4% / 4% / 4% | 50% / 50% / 50% | 17% / 17% / 17% | 100% / 100% / 100% | 87% / 87% / 87% |
| NET factor (fixed; reference only) (-25% / +25%) | (reference) | 28% / 42% / 47% | 54% / 79% / 84% | 31% / 13% / 7% | 42% / 45% / 49% | 14% / 4% / 1% | 4% / 50% / 89% | 70% / 17% / 2% | 100% / 100% / 100% | 98% / 87% / 57% |

- **H** dominates the book and best ending (56 points), as in every round.
- **The stress goal is fragile.** Imperfect careful's stress-goal misses go to 40% with her crunch at +25%, 38%
  with the support triggers 25% stricter, 25% with the everyday floor at 30, and 22% with $325 less starting cash.
  The crunch load sits at its guardrail edge (+4, 2× spec), so this is the tuning's steepest slope.
- **The floor's other numbers barely matter:** event floor ±5, the late floor ±5, the drift ±25% and the good day
  ±25% each move every row by ≤ 2 points.
- **The early warning** (off / at L > 30) changes nothing (≤ 1 point), because it fires for everyone.

## 15. Comparison with round 5

Round 5 (spec v0.6, `SIM_REPORT_round5.md`): starting cash $1,400, H = 57.5 h, moving-in cost $1,000, no L floor (L fell to about 0 by day 14), urgent commission paid in 10 days. Round 6: the tuned v0.7 config. Both: with effects, story job declinable, 2,000 seeds. Round 5's tuned stress numbers are in §1 (last table). "Effects held" counts picked and bought effects together in both rounds.

| Policy | Parents' ending | Best | Good or better | Book finished | Pet goal | Relationship goal | Stress goal | Finances good | Average T | L day 14 / 21 (median) | Peak T d29-35 | L day 42 (median) | Days at T = 100 (median) | End value (median) | Urgent commission taken | Effects held | Moved in (of good+) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 0% → 0% | 47% → 42% | 83% → 79% | 49% → 45% | 93% → 91% | 88% → 87% | 100% → 87% | 100% → 99% | 12 → 32 | 2 / 0 → 25 / 22 | 48 → 74 | 0 → 18 | 0 → 0 | 2,179 → 1,910 | 64% → 64% | 10.5 → 9.4 | 25% → 43% |
| Ideal careful | 0% → 0% | 66% → 60% | 99% → 96% | 67% → 62% | 100% → 100% | 100% → 99% | 100% → 96% | 99% → 99% | 11 → 30 | 0 / 0 → 24 / 22 | 47 → 72 | 0 → 11 | 0 → 0 | 2,139 → 1,894 | 66% → 66% | 10.7 → 9.6 | 26% → 44% |
| Book-heavy | 4% → 4% | 53% → 50% | 53% → 50% | 100% → 100% | 100% → 100% | 100% → 99% | 100% → 77% | 53% → 52% | 9 → 29 | 0 / 0 → 25 / 22 | 40 → 65 | 2 → 23 | 0 → 0 | 812 → 792 | 47% → 47% | 10.3 → 9.3 | 0% → 2% |
| Grinder | 1% → 1% | 0% → 0% | 0% → 0% | 0% → 0% | 0% → 0% | 0% → 0% | 6% → 0% | 96% → 97% | 72 → 79 | 15 / 24 → 32 / 37 | 100 → 100 | 63 → 97 | 10 → 15 | 3,492 → 2,623 | 51% → 36% | 8.3 → 8.2 | - → - |
| Careless | 55% → 74% | 0% → 0% | 0% → 0% | 0% → 0% | 0% → 0% | 0% → 1% | 6% → 0% | 9% → 4% | 40 → 52 | 22 / 22 → 30 / 31 | 85 → 100 | 81 → 94 | 0 → 6 | -255 → -518 | 70% → 70% | 7.7 → 7.4 | - → - |
| Greedy-optimal* | 1% → 1% | 0% → 0% | 0% → 0% | 0% → 0% | 0% → 0% | 0% → 0% | 0% → 0% | 98% → 98% | 69 → 72 | 35 / 42 → 38 / 44 | 100 → 100 | 86 → 98 | 13 → 13 | 3,293 → 3,362 | 85% → 89% | 7.2 → 7.4 | - → - |

- The floor turns round 5's flat L (0 from day 14) into the arc: average T 12 → 32, peak 48 → 74, L on day 42
  0 → 18.
- Endings move into their bands: best 47% → 42%, good+ 83% → 79%, the stress goal 100% → 87%.
- Moving in rises from 25% to 43% of good-or-better runs at the same $1,000, because the cash on day 40 rose.
- Effects held fall from 10.5 to 9.4 (the nook is no longer bought).

## 16. Recommended changes and re-run

The changes live in `data/economy.recommended.yaml` as an overlay on the tuned config. They are **not** merged into `economy.yaml`, pending the owner's review.

| Config key | Tuned value | Recommended | Why | Expected effect |
|---|---|---|---|---|
| `stress.conversion.threshold` | 60 | 40 | v0.7 lowered the threshold to 40 so that S turns into L at a level balanced players actually reach in week 5 (DECISIONS, after round 5). The search moved it back to 60 for a 0.010 gain in total distance (cycle 1), where careful players never convert (0.0 conversion days per run): the search undid the design intent for a score difference within noise. | Imperfect careful converts on ~0.9 days per run; stress goal missed ~14% (target 10-15%), good+ ~78%, best ~42%, median L on day 42 ~18, average T ~32 (all in band). The urgent commission's moving-in gain rises from +5.0 (just under) to ~+5.3 points (met); its cost to the best ending stays ~13 points (missed). Ideal careful's stress goal ~96%. |

**Result:** 42 of 48 comparable targets met (tuned config: 42 of the same 48; the trap-check row is not re-run).

One change: the conversion threshold back to its v0.7 spec value of 40. It restores the v0.7 design intent
(DECISIONS: conversion at a level balanced players reach in week 5) at the same target count: it gains the moving-in
gain row and loses the grinder's T = 100 row by one day (16, "about 15" in DECISIONS).

### Acceptance targets with the recommendations

Main variant (with effects, story job declinable): **42 of 48 met.** The right-hand columns repeat the check with the story job always taken. (The trap-check row needs the trap analysis, which this re-run doesn't have.)

| Policy | Target | Result (declinable) | Met | Result (always taken) | Met |
|---|---|---|---|---|---|
| Imperfect careful | Finishes book ~40-50% | 44.5% | yes | 39.1% | **no** |
| Imperfect careful | Best ~35-45% | 41.9% | yes | 36.9% | yes |
| Imperfect careful | Good or better ~70-80% | 77.5% | yes | 75.0% | yes |
| Imperfect careful | Parents' ending <= 8% | 0.0% | yes | 0.0% | yes |
| Imperfect careful | Moves in together in 40-60% of its good-or-better runs | 43.3% | yes | 44.8% | yes |
| Ideal careful | Parents' ending <= 2% | 0.0% | yes | 0.0% | yes |
| Book-heavy | Finishes book >= 95% | 100.0% | yes | 100.0% | yes |
| Book-heavy | Best ~45-55% | 49.6% | yes | 51.5% | yes |
| Book-heavy | Good or better = best (good ending <= 2%) | 0.0% | yes | 0.0% | yes |
| Book-heavy | Parents' ending or poor finances 15-30% | 17.1% | yes | 16.0% | yes |
| Grinder | Finishes book ~0% (<= 2%) | 0.0% | yes | 0.0% | yes |
| Grinder | Best 0% | 0.0% | yes | 0.0% | yes |
| Grinder | Good or better <= 10% | 0.0% | yes | 0.0% | yes |
| Grinder | Parents' ending <= 5% | 0.8% | yes | 0.8% | yes |
| Careless | Finishes book ~0-5% | 0.0% | yes | 0.0% | yes |
| Careless | Best ~0% (<= 2%) | 0.0% | yes | 0.0% | yes |
| Careless | Good or better <= 10% | 0.0% | yes | 0.0% | yes |
| Careless | Parents' ending or poor finances >= 60% | 87.1% | yes | 86.9% | yes |
| Greedy-optimal* | Best 0% | 0.0% | yes | 0.0% | yes |
| Greedy-optimal* | Good or better 0% | 0.0% | yes | 0.0% | yes |
| Imperfect careful | L arc: median L on day 14 25-32 (holding at the floor) | 25.0 | yes | 25.0 | yes |
| Imperfect careful | L arc: median L on day 21 18-28 (the good day) | 22.0 | yes | 22.0 | yes |
| Imperfect careful | L arc: median peak T in days 29-35 55-75 | 74.2 | yes | 74.8 | yes |
| Imperfect careful | L arc: median L on day 42 12-28 | 18.3 | yes | 18.8 | yes |
| Imperfect careful | Average T over the run 28-40 | 32.3 | yes | 32.8 | yes |
| Imperfect careful | S above 30 on >= 3 days of week 5 in >= 60% of runs | 47.9% | **no** | 48.3% | **no** |
| Imperfect careful | Misses the stress goal in 10-15% of runs | 14.2% | yes | 15.1% | **no** |
| Imperfect careful | Tense evenings 0.3-1.5 per run | 0.36 | yes | 0.40 | yes |
| Ideal careful | Meets the stress goal in >= 90% of runs | 95.6% | yes | 95.6% | yes |
| Ideal careful | Median peak T in days 29-35 50-70 | 72.1 | **no** | 72.1 | **no** |
| Book-heavy | Meets the stress goal in >= 60% of runs | 77.3% | yes | 78.0% | yes |
| Grinder | Average T 60-85 | 79.9 | yes | 80.1 | yes |
| Grinder | L >= 40 on day 42 in >= 80% of runs | 100.0% | yes | 100.0% | yes |
| Grinder | Fails the stress goal in >= 80% of runs | 100.0% | yes | 100.0% | yes |
| Grinder | Median days at T = 100 <= 15 | 16 days | **no** | 17 days | **no** |
| Imperfect careful | Lowest cash in days 28-35 in >= 60% of runs | 63.4% | yes | 67.0% | yes |
| Imperfect careful | Holds 7-9 picked effects at the end (shop items separate) | 7.0 picked (+ 2.4 bought) | yes | 6.9 picked (+ 2.4 bought) | **no** |
| Effects | No single offered effect in > 70% of top-decile runs (value-based policies) | highest: boundaries for book_heavy, 64% | yes | highest: boundaries for book_heavy, 66% | yes |
| Imperfect careful | CAT tool picked 40-60% of the time when offered | 51% | yes | 50% | yes |
| Effects | No dead effects | sunday_brunch | **no** | sunday_brunch | **no** |
| Effects | Every shop item bought by a value-based policy in >= 10% of runs | reading_nook below 10% | **no** | reading_nook below 10% | **no** |
| Imperfect careful | Effect boost: average +5-12% | +6.8% | yes | +6.6% | yes |
| Imperfect careful | Effect boost: last 5 workdays +7-15% | +7.5% | yes | +7.4% | yes |
| Imperfect careful | Feedback: longest gap without a job payment <= 10 days in >= 80% of runs | 81% | yes | 80% | **no** |
| Imperfect careful | Story job accepted in >= 70% of runs (declinable) | 90% | yes | 100% | yes |
| Imperfect careful | Accepts client C's urgent commission in 50-80% of runs | 64% | yes | 65% | yes |
| Imperfect careful | Urgent commission always taken costs best <= 10 points | 13.2 points | **no** | - | - |
| Imperfect careful | Urgent commission always taken raises the moving-in share (of good+) by >= 5 points | +5.3 points | yes | - | - |

### Endings with the recommendations

Tier shares of all runs; goal rates over all runs (a parents' run is measured up to its last day). "Most missed" counts runs that did not end with the parents. *Greedy-optimal is search-based and reads the run's future offers.

### With effects, story job declinable (main)

| Policy | Best | Good | Mixed | Hard | Parents | Good or better | Goal: pet | Goal: relationship | Goal: book | Goal: stress | Goal: finances | Most missed goal (share of all runs) | Book near-finished |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 42% | 36% | 12% | 11% | 0% | 77% | 90% | 86% | 45% | 86% | 99% | book (55%) | 30% |
| Ideal careful | 60% | 35% | 4% | 1% | 0% | 95% | 100% | 99% | 61% | 96% | 99% | book (39%) | 29% |
| Book-heavy | 50% | 0% | 46% | 1% | 4% | 50% | 100% | 99% | 100% | 77% | 52% | finances (44%) | 0% |
| Grinder | 0% | 0% | 0% | 99% | 1% | 0% | 0% | 0% | 0% | 0% | 97% | book (99%) | 0% |
| Careless | 0% | 0% | 0% | 26% | 74% | 0% | 0% | 1% | 0% | 0% | 4% | book (26%) | 0% |
| Greedy-optimal* | 0% | 0% | 0% | 99% | 1% | 0% | 0% | 0% | 0% | 0% | 98% | book (99%) | 0% |

Money tiers (with effects, story job declinable): good = no debt and end value ≥ $750; okay = no debt, less; poor = a loan or deferred rent still open on day 42.

| Policy | Money: good | Money: okay | Money: poor | Money: parents | Parents or poor | Loan taken | Loan after day 35 | Loan open on day 42 |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 99% | 1% | 0% | 0% | 0% | 1% | 1% | 0% |
| Ideal careful | 99% | 0% | 0% | 0% | 0% | 1% | 1% | 0% |
| Book-heavy | 52% | 31% | 13% | 4% | 17% | 21% | 20% | 13% |
| Grinder | 97% | 2% | 1% | 1% | 2% | 3% | 2% | 1% |
| Careless | 4% | 9% | 13% | 74% | 87% | 89% | 81% | 13% |
| Greedy-optimal* | 98% | 0% | 0% | 1% | 1% | 3% | 1% | 0% |

### With effects, story job always taken

| Policy | Best | Good | Mixed | Hard | Parents | Good or better | Goal: pet | Goal: relationship | Goal: book | Goal: stress | Goal: finances | Most missed goal (share of all runs) | Book near-finished |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 37% | 38% | 13% | 12% | 0% | 75% | 88% | 84% | 39% | 85% | 99% | book (61%) | 30% |
| Ideal careful | 54% | 41% | 4% | 1% | 0% | 95% | 100% | 99% | 55% | 96% | 99% | book (45%) | 32% |
| Book-heavy | 52% | 0% | 45% | 1% | 3% | 52% | 100% | 99% | 100% | 78% | 54% | finances (43%) | 0% |
| Grinder | 0% | 0% | 0% | 99% | 1% | 0% | 0% | 0% | 0% | 0% | 96% | book (99%) | 0% |
| Careless | 0% | 0% | 0% | 26% | 74% | 0% | 0% | 0% | 0% | 0% | 4% | book (26%) | 0% |
| Greedy-optimal* | 0% | 0% | 0% | 99% | 1% | 0% | 0% | 0% | 0% | 0% | 99% | book (99%) | 0% |

Money tiers (with effects, story job always taken): good = no debt and end value ≥ $750; okay = no debt, less; poor = a loan or deferred rent still open on day 42.

| Policy | Money: good | Money: okay | Money: poor | Money: parents | Parents or poor | Loan taken | Loan after day 35 | Loan open on day 42 |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 99% | 1% | 0% | 0% | 0% | 1% | 1% | 0% |
| Ideal careful | 99% | 0% | 0% | 0% | 0% | 1% | 1% | 0% |
| Book-heavy | 54% | 30% | 13% | 3% | 16% | 19% | 19% | 13% |
| Grinder | 96% | 2% | 1% | 1% | 2% | 3% | 2% | 1% |
| Careless | 4% | 9% | 13% | 74% | 87% | 88% | 82% | 13% |
| Greedy-optimal* | 99% | 0% | 0% | 1% | 1% | 2% | 0% | 0% |

### L arc and moving in with the recommendations

| Policy | L d14 (median) | L d21 | Peak T d29-35 | L d42 | Moved in, of good-or-better |
|---|---|---|---|---|---|
| Imperfect careful | 25 | 22 | 74 | 18 | 43% |
| Ideal careful | 24 | 22 | 72 | 11 | 44% |
| Book-heavy | 25 | 22 | 65 | 23 | 2% |
| Grinder | 33 | 40 | 100 | 98 | - |
| Careless | 30 | 31 | 100 | 94 | - |

### Stress with the recommendations

| Policy | Average T | Peak T d29-35 (median) | L on day 42 (median) | L >= 40 on day 42 | Days T > 70 | Days at T = 100 (median) | Avg T d36-42 | Conversion days | Conversion-cap days | S moved into L | Illness days | Stress goal met |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 32.3 | 74 | 18 | 14% | 1.7 | 0 | 31 | 0.9 | 0.4 | 1.0 | 0.05 | 86% |
| Ideal careful | 29.6 | 72 | 11 | 4% | 1.0 | 0 | 22 | 0.7 | 0.4 | 0.8 | 0.01 | 96% |
| Book-heavy | 28.9 | 65 | 23 | 23% | 0.6 | 0 | 31 | 0.0 | 0.0 | 0.0 | 0.00 | 77% |
| Grinder | 79.9 | 100 | 98 | 100% | 26.7 | 16 | 99 | 16.8 | 12.9 | 22.3 | 2.80 | 0% |
| Careless | 52.1 | 100 | 94 | 100% | 11.1 | 6 | 98 | 0.7 | 0.4 | 0.8 | 1.18 | 0% |

![Stress over time, recommended](charts/stress_over_time_recommended_round6.png)

![Cash over time, recommended](charts/cash_over_time_recommended_round6.png)

**Considered and not included:**
- **Commission words 5,500** (−1.5 h): its cost to best falls to 9.2 points (met), but its move-in gain falls to +3.5
  and book-heavy's parents-or-poor share to 14% (band 15–30%): 41 of 48. The two urgent rows pull against each
  other (§17 issue 3).
- **A higher urgent rate (+50%)** lifts the gain but pushes book-heavy's best out of band (57%).
- **Starting cash $1,200** with 5,500 words: book-heavy's best 43% and imperfect careful's moving-in 36% (both out).

## 17. Open issues

**Owner decisions and questions**
1. **Support carries week 5.** 95% of imperfect careful's runs reach L ≥ 40 and 95% get "she notices". Without the
   support events only 11% recover and good+ falls to 22%. DECISIONS says support is earned, rare and "when almost
   necessary". The arc is met because the support events fire nearly every time. Options:
   - (a) accept it: careful play is what earns support;
   - (b) less week-4 L load (her crunch +4 is at the guardrail edge; +3, probed with 5,000 words, gives
     stress misses ~4%, below the 10–15% band), so fewer runs
     need support;
   - (c) a stricter support trigger (the sensitivity row: 25% stricter → good+ 55%).
   Design call.
2. **The search moved the conversion threshold back to 60** (v0.7 spec 40), where careful players never convert. The
   score gain was 0.010, within noise. Should the threshold be fixed at 40 and left out of the search? The overlay
   does this.
3. **The urgent commission's two rows conflict inside the guardrails.** Cost ≤ 10 points needs ≤ ~5,500 words;
   a gain ≥ 5 points needs ~6,000 (or the threshold at 40). Which target gives way, or should the commission pay more
   than +25%?
4. **The L-relief effects are worth little against the floor.** The reading nook (0% bought) and Sunday brunch (9%
   picked) fail the "no dead effects" and shop rows. That follows from §8.5's floored valuation. Options: let them
   relieve S as well, a lower nook price, or accept that they matter only for players above the floor.
5. **The early warning fires in every run** (L passes 35 in week 4 for everyone) and has no measurable effect. Raise
   it (e.g. 40), or tie it to the trend rather than the level?
6. **S above 30 on ≥ 3 days of week 5** (48%) and **ideal careful's peak** (72 vs 50–70) remain missed. Raising week-5
   S raises the stress-goal misses past 15% (probed with 5,000 words: the short-night share at 0.2 gives 52% and 15% misses).
7. **The §7.10 variant:** the period's conditions don't select (69% fire); it would need a stricter trigger (e.g.
   T ≥ 80) before it can be judged. Not adopted, as the spec says.

**Interpretation choices** (also in DECISIONS, "Implementation")
- The early warning uses L > 35 for both the event and the response; §10.2's "passes 30" is read as a leftover.
- The skip reward ("keeping life simple") is an event relief, so it can take L below 25 (down to 15).
- "Held together" period: earned on the first day with T ≥ 70 on which the week-4 evenings and the relationship
  conditions hold; week 4 counts once closed (from day 29).
- Dependence check: "within 5 points of the §9.3 targets" read as best 30–50% and good or better 65–85%.
- Floor drift is applied at the start of the day's update, so a dipped day is recorded at its dipped value.
- Payments are summed and capped (−2/day) first, then floored as one everyday relief.
