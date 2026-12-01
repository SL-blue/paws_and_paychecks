# Paws & Paychecks: economy simulation report — round 7 (spec v0.8, final economy tuning round)

> Archived in round 8 (spec v0.9, the verification run). The owner adopted §16's stricter support conditions, plus "not before day 15" and the reading nook at $125, as v0.9; the overlay `data/economy.recommended.yaml` was deleted in round 8 (§10.9). Charts are the `_round7` files. Rebuilding this report needs the round-7 code (commit 8394864) and `sim/reports/raw/results_round7.pkl`.

This report covers round 7 of the economy simulation, the last tuning round, specified in
`design/SIM_BASELINE.md` §10 (v0.8).
- **What ran:**
  - six policies × {with effects, no effects} × {story job declinable, always taken}, plus client C's urgent
    commission always taken, plus imperfect careful with the support events off (all 2,000 seeds);
  - a seed-noise estimate, then stress ↔ starting-cash cycles from round 6's tuned values, then the H, moving-in
    cost, cash re-check and CAT-price searches;
  - the failure and trap analysis with five rescue actions, plus re-runs with support and the warning off;
  - a 49-row sensitivity sweep (plus the fixed NET reference row);
  - a re-run with the recommended overlay.
- **What's new in v0.8:**
  - her crunch +3 L a day (searched within 2–3 only);
  - the conversion threshold fixed at 40, the urgent commission fixed at 6,000 words;
  - the noise rule: a number moves only for a gain > max(2 × noise, 0.05);
  - Sunday brunch also −3 S; the reading nook $100 and −2 S on leisure days;
  - the early warning follows the trend (L up ≥ 8 over 5 days, at most once a week);
  - two support targets; a few relaxed targets.
  - The §7.10 variant and round 6's overlay are gone.
- **Where things live:**
  - economy numbers: `data/economy.yaml` (round-7 moves carry "[tuned round 7; spec X]");
  - the recommended overlay: `data/economy.recommended.yaml`;
  - owner questions and interpretation choices: §17;
  - the frozen economy: §18.

**Headlines**
- **47 of 51 targets met** (round 6: 43 of 49). Two of the four misses are within seed noise: the stress goal
  missed in 9.7% of runs (band 10–15%) and 0.2975 tense evenings per run (band 0.3–1.5). The urgent commission's
  moving-in gain is +4.6 points (≥ 5). "She notices" fires in 77% of runs (50–75%).
- **Support no longer carries week 5.** With both support events off, imperfect careful still reaches good or better
  in 60% of runs (target ≥ 45%; round 6's comparable test gave 22%). "She notices" fires in 77% of its runs (round 6:
  95%).
- **The search barely moved:** three stress numbers in three cycles, each with a clear gain (busy-day threshold
  12 → 11, the runway-low load +1 → +4, the creature's comfort −16 → −4 L). Starting cash went back to **$1,400**.
  H = 57.5 h, moving-in $1,000 and CAT $50 are unchanged. The noise rule kept 28 candidate moves that would have been
  noise.
- **The L arc holds** (all four checkpoints): L 25 on day 14, 22 on day 21, peak T 74 in week 5, L 14 on day 42.
- **The early warning now separates players** (careful ~1.6 warnings per run, first on day 26; the grinder ~4, first
  on day 4), but responding to it changes no ending (≤ 1 point).
- **The brunch and the nook are back:** the nook is bought in 100% of value-based runs (round 6: 0%), and brunch is
  picked 20% (9%). No dead effects.
- **Recommended overlay (owner decision):** stricter *earned* conditions for the support events (a §7.9 design value).
  It meets 49 of the 50 comparable targets (tuned config: 46). Only the moving-in gain stays missed.

Reproduce with `python -m sim.run --all` (2,000 seeds per policy and variant; deterministic per (config, policy, seed)). Earlier rounds: `SIM_REPORT_round1.md`, `SIM_REPORT_round2.md`, `SIM_REPORT_round3.md`, `SIM_REPORT_round4.md`, `SIM_REPORT_round5.md`, `SIM_REPORT_round6.md`.

Sections: 1 Tuning · 2 Endings and money tiers · 3 Stress · 4 The L arc and the early warning · 5 Support ·
6 Week 5 · 7 Moving in · 8 Money, stress, time · 9 Acceptance targets · 10 Cash charts · 11 Effects · 12 Clients,
story job, slips · 13 Failure and traps · 14 Sensitivity · 15 Comparison with round 6 · 16 Recommended changes
and re-run · 17 Open issues · 18 Freeze summary

## 1. Tuning: stress and cash (alternating), H, moving-in cost, cash re-check, CAT price

- **Starting cash (after day-1 rent): $1,400** (after the cycles and the tie-break: $1,400).
- **Book: H = 57.5 hours** of hard chapters left (±5% per run: 54.6–60.4 h). With a whole book of 215 h (sim choice), the implied starting progress is **73%**.
- **Moving-in cost: $1,000** (searched $650–1,000, step $50).
- **CAT tool: $50/week.**
- **Stress/cash cycles: 3**; stopped because the cash choice and every stress number repeated (stable; no tie-break needed). Cash values seen: $1,300, $1,400, $1,400, $1,400. **Tie-break** (§10.3: more §9.3 ending targets met in the last cash search; tied, the lower cash): **$1,400**.

Order (§10.3): noise estimate → stress search ↔ starting-cash search (at most 3 cycles, tie-break) → H → moving-in cost → starting cash again → CAT price. v0.8: the stress numbers start from round 6's tuned values (all inside the guardrails), except the ones v0.8 fixes or resets: her crunch load starts at 3 and is searched only within 2–3; the conversion threshold (40) and the urgent commission (6,000 words) are fixed and not searched.

**Noise rule (§10.3, v0.8).** At the starting config, the stress-search score (total distance) on seeds 0–999 is **0.267** and on seeds 1,000–1,999 **0.272**: seed noise **0.005**. A searched number moves only if its best value lowers the distance by more than max(2 × noise, 0.05) = **0.050**; otherwise it keeps its current value. Every search point is run on the first set's seeds, so the comparison between points uses common random numbers (their differences are less noisy than the independent-set estimate, so the rule is conservative).

**Stress search.** One coordinate pass per cycle: each parameter in turn, in §7.6's suggested order, over the values listed, with the others fixed, at the cycle's current starting cash. **Guardrails:** every value tried is within ½×–2× its spec value (the week-5 event sizes within their listed ranges), and no relief is 0 (checked by a unit test). Each point runs imperfect careful, ideal careful, book-heavy, grinder and (v0.8, for the support target) imperfect careful with support off, with effects and the story job declinable, 1,000 seeds. A value is chosen by the smallest total distance to the §7.6 targets **plus the §9.3 ending rows of imperfect careful, ideal careful and book-heavy** (shares in points of 100%, stress levels in points of 100, days at T = 100 in points of 42), then by targets met, then by closeness to the current value, and then the noise rule decides whether it moves. The trap check (§7.6) needs the rescue runs and is checked only in §9.

**Cash search.** 800–2,400 in steps of 100; each point runs the five player policies, 2,000 seeds. Scored on the §9.3 rows except book-finish (H sets those), plus imperfect careful's low-point target: most met, then smallest distance, then lower cash.

### Cycle 1: stress pass at $1,300, then cash → $1,400

Stress parameters moved in this pass: `busy_day_threshold`, `runway_low`.

| Parameter | Before | Chosen | Values tried | Best value (gain needed > 0.050) | Gain of best | §7.6 met | §7.6 + endings met | Distance |
|---|---|---|---|---|---|---|---|---|
| `stress.long.her_crunch_day` | 3 | **3** | 2, 2.5, 3 | - | 0.000 | 13/17 | 21/27 | 0.267 |
| `week5.illness.extra_care_hours` | 3 | **3** | 1, 1.5, 2, 2.5, 3 | - | 0.000 | 13/17 | 21/27 | 0.267 |
| `week5.illness.broken_night_hours` | 4 | **4** | 1, 2, 3, 4 | - | 0.000 | 13/17 | 21/27 | 0.267 |
| `stress.short.busy_day_threshold` | 12 | **11** (moved) | 11, 12, 13, 14, 15 | 11: moved | 0.089 | 14/17 | 22/27 | 0.178 |
| `stress.short.busy_day_hour` | 2 | **2** | 0.5, 1, 1.5, 2 | - | 0.000 | 14/17 | 22/27 | 0.178 |
| `stress.conversion.share` | 0.35 | **0.35** | 0.2, 0.25, 0.35, 0.5, 0.7 | 0.5: kept (within noise) | 0.001 | 14/17 | 22/27 | 0.178 |
| `stress.conversion.daily_cap` | 1.5 | **1.5** | 1.5, 2, 3, 4, 6 | 6: kept (within noise) | 0.011 | 14/17 | 22/27 | 0.178 |
| `stress.short.sleep_recovery_full` | 0.3 | **0.3** | 0.15, 0.2, 0.3, 0.4, 0.5 | 0.15: kept (within noise) | 0.000 | 14/17 | 22/27 | 0.178 |
| `stress.short.sleep_recovery_short` | 0.25 | **0.25** | 0.1, 0.15, 0.2, 0.25, 0.3 | - | 0.000 | 14/17 | 22/27 | 0.178 |
| `stress.short.exhausted_sleep_extra` | 0.3 | **0.3** | 0.075, 0.1, 0.15, 0.2, 0.3 | - | 0.000 | 14/17 | 22/27 | 0.178 |
| `stress.long.runway_low` | 1 | **4** (moved) | 1, 1.5, 2, 3, 4 | 4: moved | 0.085 | 14/17 | 22/27 | 0.093 |
| `stress.long.runway_very_low` | 2 | **2** | 1, 2, 3, 4 | 1: kept (within noise) | 0.010 | 14/17 | 22/27 | 0.093 |
| `stress.long.rent_due` | 4 | **4** | 1, 2, 3, 4 | - | 0.000 | 14/17 | 22/27 | 0.093 |
| `stress.long.payment_arrives` | -1.5 | **-1.5** | -2, -1.5, -1, -0.75, -0.5 | - | 0.000 | 14/17 | 22/27 | 0.093 |
| `stress.long.book_milestone` | -4 | **-4** | -16, -12, -8, -6, -4 | - | 0.000 | 14/17 | 22/27 | 0.093 |
| `stress.long.good_day` | -3 | **-3** | -12, -9, -6, -4.5, -3 | -6: kept (within noise) | 0.002 | 14/17 | 22/27 | 0.093 |
| `stress.long.her_good_week` | -0.75 | **-0.75** | -3, -2, -1.5, -1, -0.75 | -1.5: kept (within noise) | 0.000 | 14/17 | 22/27 | 0.093 |
| `stress.long.calm_day` | -1 | **-1** | -2, -1.5, -1, -0.5 | - | 0.000 | 14/17 | 22/27 | 0.093 |
| `stress.long.relief_evening` | -4.5 | **-4.5** | -6, -4.5, -3, -1.5 | - | 0.000 | 14/17 | 22/27 | 0.093 |
| `stress.floor.drift_per_day` | 1 | **1** | 0.5, 1, 1.5, 2 | - | 0.000 | 14/17 | 22/27 | 0.093 |
| `support.she_notices.long_relief` | 12 | **12** | 6, 9, 12, 18, 24 | - | 0.000 | 14/17 | 22/27 | 0.093 |
| `support.she_notices.short_relief` | 5 | **5** | 5, 10, 15, 20 | - | 0.000 | 14/17 | 22/27 | 0.093 |
| `support.creature_comforts.long_relief` | 16 | **16** | 4, 6, 8, 12, 16 | 12: kept (within noise) | 0.005 | 14/17 | 22/27 | 0.093 |
| `support.creature_comforts.short_relief` | 2.5 | **2.5** | 2.5, 5, 7.5, 10 | 5: kept (within noise) | 0.001 | 14/17 | 22/27 | 0.093 |
| `strain.tiers.0.tense_chance` | 0.5 | **0.5** | 0.15, 0.25, 0.35, 0.5 | - | 0.000 | 14/17 | 22/27 | 0.093 |
| `strain.tiers.1.tense_chance` | 0.7 | **0.7** | 0.25, 0.4, 0.55, 0.7 | - | 0.000 | 14/17 | 22/27 | 0.093 |
| `strain.tiers.0.pet_extra_hours` | 0.25 | **0.25** | 0.125, 0.25, 0.5 | - | 0.000 | 14/17 | 22/27 | 0.093 |
| `strain.tiers.1.pet_extra_hours` | 0.25 | **0.25** | 0.25, 0.5, 0.75, 1 | - | 0.000 | 14/17 | 22/27 | 0.093 |

<details><summary>Cash search, cycle 1</summary>

| Start cash | Imp. careful parents (<=8%) | Imp. careful best (35-45%) | Imp. careful good+ (70-80%) | Imp. careful low d28-35 (>=60%) | Ideal careful parents (<=2%) | Book-heavy best (45-55%) | Book-heavy good (<=2%) | Book-heavy parents/poor (15-30%) | Grinder parents (<=5%) | Careless parents/poor (>=60%) | Met | Distance |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 800 | 4% | 21% | 44% | 70% | 3% | 5% | 0% | 70% | 42% | 96% | 8/15 | 1.853 |
| 900 | 2% | 24% | 49% | 68% | 1% | 8% | 0% | 59% | 34% | 94% | 9/15 | 1.463 |
| 1,000 | 1% | 31% | 62% | 63% | 1% | 17% | 0% | 47% | 20% | 92% | 9/15 | 0.902 |
| 1,100 | 0% | 36% | 69% | 64% | 0% | 23% | 0% | 38% | 11% | 91% | 10/15 | 0.504 |
| 1,200 | 0% | 39% | 73% | 66% | 0% | 31% | 0% | 29% | 6% | 88% | 12/15 | 0.244 |
| 1,300 | 0% | 41% | 79% | 65% | 0% | 41% | 0% | 23% | 3% | 85% | 13/15 | 0.070 |
| 1,400 **(chosen)** | 0% | 43% | 81% | 63% | 0% | 51% | 0% | 17% | 2% | 81% | 14/15 | 0.012 |
| 1,500 | 0% | 43% | 83% | 64% | 0% | 59% | 0% | 12% | 1% | 77% | 12/15 | 0.095 |
| 1,600 | 0% | 45% | 84% | 64% | 0% | 67% | 0% | 8% | 0% | 72% | 12/15 | 0.224 |
| 1,700 | 0% | 45% | 84% | 63% | 0% | 74% | 0% | 6% | 0% | 64% | 11/15 | 0.324 |
| 1,800 | 0% | 46% | 85% | 63% | 0% | 80% | 0% | 4% | 0% | 58% | 9/15 | 0.475 |
| 1,900 | 0% | 46% | 85% | 62% | 0% | 85% | 0% | 2% | 0% | 51% | 9/15 | 0.658 |
| 2,000 | 0% | 45% | 84% | 61% | 0% | 90% | 0% | 1% | 0% | 43% | 9/15 | 0.837 |
| 2,100 | 0% | 46% | 84% | 60% | 0% | 92% | 0% | 1% | 0% | 36% | 8/15 | 0.971 |
| 2,200 | 0% | 46% | 84% | 59% | 0% | 95% | 0% | 1% | 0% | 31% | 8/15 | 1.096 |
| 2,300 | 0% | 47% | 84% | 58% | 0% | 96% | 0% | 0% | 0% | 25% | 8/15 | 1.218 |
| 2,400 | 0% | 47% | 84% | 56% | 0% | 97% | 0% | 0% | 0% | 20% | 8/15 | 1.340 |

</details>

### Cycle 2: stress pass at $1,400, then cash → $1,400

Stress parameters moved in this pass: `long_relief`.

| Parameter | Before | Chosen | Values tried | Best value (gain needed > 0.050) | Gain of best | §7.6 met | §7.6 + endings met | Distance |
|---|---|---|---|---|---|---|---|---|
| `stress.long.her_crunch_day` | 3 | **3** | 2, 2.5, 3 | - | 0.000 | 13/17 | 22/27 | 0.088 |
| `week5.illness.extra_care_hours` | 3 | **3** | 1, 1.5, 2, 2.5, 3 | - | 0.000 | 13/17 | 22/27 | 0.088 |
| `week5.illness.broken_night_hours` | 4 | **4** | 1, 2, 3, 4 | - | 0.000 | 13/17 | 22/27 | 0.088 |
| `stress.short.busy_day_threshold` | 11 | **11** | 11, 12, 13, 14, 15 | - | 0.000 | 13/17 | 22/27 | 0.088 |
| `stress.short.busy_day_hour` | 2 | **2** | 0.5, 1, 1.5, 2 | - | 0.000 | 13/17 | 22/27 | 0.088 |
| `stress.conversion.share` | 0.35 | **0.35** | 0.2, 0.25, 0.35, 0.5, 0.7 | 0.7: kept (within noise) | 0.001 | 13/17 | 22/27 | 0.088 |
| `stress.conversion.daily_cap` | 1.5 | **1.5** | 1.5, 2, 3, 4, 6 | 3: kept (within noise) | 0.008 | 13/17 | 22/27 | 0.088 |
| `stress.short.sleep_recovery_full` | 0.3 | **0.3** | 0.15, 0.2, 0.3, 0.4, 0.5 | 0.15: kept (within noise) | 0.002 | 13/17 | 22/27 | 0.088 |
| `stress.short.sleep_recovery_short` | 0.25 | **0.25** | 0.1, 0.15, 0.2, 0.25, 0.3 | - | 0.000 | 13/17 | 22/27 | 0.088 |
| `stress.short.exhausted_sleep_extra` | 0.3 | **0.3** | 0.075, 0.1, 0.15, 0.2, 0.3 | - | 0.000 | 13/17 | 22/27 | 0.088 |
| `stress.long.runway_low` | 4 | **4** | 1, 1.5, 2, 3, 4 | - | 0.000 | 13/17 | 22/27 | 0.088 |
| `stress.long.runway_very_low` | 2 | **2** | 1, 2, 3, 4 | 4: kept (within noise) | 0.024 | 13/17 | 22/27 | 0.088 |
| `stress.long.rent_due` | 4 | **4** | 1, 2, 3, 4 | - | 0.000 | 13/17 | 22/27 | 0.088 |
| `stress.long.payment_arrives` | -1.5 | **-1.5** | -2, -1.5, -1, -0.75, -0.5 | -1: kept (within noise) | 0.008 | 13/17 | 22/27 | 0.088 |
| `stress.long.book_milestone` | -4 | **-4** | -16, -12, -8, -6, -4 | - | 0.000 | 13/17 | 22/27 | 0.088 |
| `stress.long.good_day` | -3 | **-3** | -12, -9, -6, -4.5, -3 | -4.5: kept (within noise) | 0.003 | 13/17 | 22/27 | 0.088 |
| `stress.long.her_good_week` | -0.75 | **-0.75** | -3, -2, -1.5, -1, -0.75 | - | 0.000 | 13/17 | 22/27 | 0.088 |
| `stress.long.calm_day` | -1 | **-1** | -2, -1.5, -1, -0.5 | - | 0.000 | 13/17 | 22/27 | 0.088 |
| `stress.long.relief_evening` | -4.5 | **-4.5** | -6, -4.5, -3, -1.5 | -1.5: kept (within noise) | 0.016 | 13/17 | 22/27 | 0.088 |
| `stress.floor.drift_per_day` | 1 | **1** | 0.5, 1, 1.5, 2 | 1.5: kept (within noise) | 0.006 | 13/17 | 22/27 | 0.088 |
| `support.she_notices.long_relief` | 12 | **12** | 6, 9, 12, 18, 24 | 6: kept (within noise) | 0.044 | 13/17 | 22/27 | 0.088 |
| `support.she_notices.short_relief` | 5 | **5** | 5, 10, 15, 20 | - | 0.000 | 13/17 | 22/27 | 0.088 |
| `support.creature_comforts.long_relief` | 16 | **4** (moved) | 4, 6, 8, 12, 16 | 4: moved | 0.071 | 15/17 | 25/27 | 0.017 |
| `support.creature_comforts.short_relief` | 2.5 | **2.5** | 2.5, 5, 7.5, 10 | - | 0.000 | 15/17 | 25/27 | 0.017 |
| `strain.tiers.0.tense_chance` | 0.5 | **0.5** | 0.15, 0.25, 0.35, 0.5 | - | 0.000 | 15/17 | 25/27 | 0.017 |
| `strain.tiers.1.tense_chance` | 0.7 | **0.7** | 0.25, 0.4, 0.55, 0.7 | - | 0.000 | 15/17 | 25/27 | 0.017 |
| `strain.tiers.0.pet_extra_hours` | 0.25 | **0.25** | 0.125, 0.25, 0.5 | 0.5: kept (within noise) | 0.005 | 15/17 | 25/27 | 0.017 |
| `strain.tiers.1.pet_extra_hours` | 0.25 | **0.25** | 0.25, 0.5, 0.75, 1 | 0.75: kept (within noise) | 0.005 | 15/17 | 25/27 | 0.017 |

<details><summary>Cash search, cycle 2</summary>

| Start cash | Imp. careful parents (<=8%) | Imp. careful best (35-45%) | Imp. careful good+ (70-80%) | Imp. careful low d28-35 (>=60%) | Ideal careful parents (<=2%) | Book-heavy best (45-55%) | Book-heavy good (<=2%) | Book-heavy parents/poor (15-30%) | Grinder parents (<=5%) | Careless parents/poor (>=60%) | Met | Distance |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 800 | 4% | 20% | 39% | 70% | 3% | 4% | 0% | 72% | 46% | 96% | 8/15 | 1.960 |
| 900 | 2% | 23% | 47% | 68% | 1% | 7% | 0% | 60% | 35% | 94% | 9/15 | 1.517 |
| 1,000 | 1% | 29% | 59% | 63% | 1% | 14% | 0% | 49% | 21% | 93% | 9/15 | 0.997 |
| 1,100 | 0% | 33% | 65% | 64% | 0% | 20% | 0% | 39% | 12% | 91% | 9/15 | 0.608 |
| 1,200 | 0% | 37% | 71% | 66% | 0% | 29% | 0% | 31% | 6% | 88% | 11/15 | 0.278 |
| 1,300 | 0% | 39% | 75% | 65% | 0% | 38% | 0% | 24% | 3% | 85% | 13/15 | 0.092 |
| 1,400 **(chosen)** | 0% | 41% | 79% | 63% | 0% | 48% | 0% | 17% | 2% | 81% | 15/15 | 0.000 |
| 1,500 | 0% | 41% | 80% | 64% | 0% | 58% | 0% | 12% | 1% | 77% | 12/15 | 0.051 |
| 1,600 | 0% | 43% | 81% | 64% | 0% | 66% | 0% | 8% | 0% | 72% | 12/15 | 0.191 |
| 1,700 | 0% | 44% | 83% | 63% | 0% | 73% | 0% | 6% | 0% | 64% | 12/15 | 0.299 |
| 1,800 | 0% | 45% | 84% | 63% | 0% | 79% | 0% | 4% | 0% | 58% | 10/15 | 0.449 |
| 1,900 | 0% | 45% | 84% | 62% | 0% | 84% | 0% | 2% | 0% | 51% | 9/15 | 0.633 |
| 2,000 | 0% | 45% | 84% | 61% | 0% | 90% | 0% | 1% | 0% | 43% | 10/15 | 0.822 |
| 2,100 | 0% | 46% | 84% | 60% | 0% | 92% | 0% | 1% | 0% | 36% | 8/15 | 0.952 |
| 2,200 | 0% | 46% | 84% | 59% | 0% | 94% | 0% | 1% | 0% | 31% | 8/15 | 1.084 |
| 2,300 | 0% | 46% | 84% | 58% | 0% | 96% | 0% | 0% | 0% | 25% | 8/15 | 1.208 |
| 2,400 | 0% | 46% | 84% | 56% | 0% | 97% | 0% | 0% | 0% | 20% | 8/15 | 1.331 |

</details>

### Cycle 3: stress pass at $1,400, then cash → $1,400

Stress parameters moved in this pass: none.

| Parameter | Before | Chosen | Values tried | Best value (gain needed > 0.050) | Gain of best | §7.6 met | §7.6 + endings met | Distance |
|---|---|---|---|---|---|---|---|---|
| `stress.long.her_crunch_day` | 3 | **3** | 2, 2.5, 3 | - | 0.000 | 15/17 | 25/27 | 0.017 |
| `week5.illness.extra_care_hours` | 3 | **3** | 1, 1.5, 2, 2.5, 3 | - | 0.000 | 15/17 | 25/27 | 0.017 |
| `week5.illness.broken_night_hours` | 4 | **4** | 1, 2, 3, 4 | - | 0.000 | 15/17 | 25/27 | 0.017 |
| `stress.short.busy_day_threshold` | 11 | **11** | 11, 12, 13, 14, 15 | - | 0.000 | 15/17 | 25/27 | 0.017 |
| `stress.short.busy_day_hour` | 2 | **2** | 0.5, 1, 1.5, 2 | - | 0.000 | 15/17 | 25/27 | 0.017 |
| `stress.conversion.share` | 0.35 | **0.35** | 0.2, 0.25, 0.35, 0.5, 0.7 | 0.7: kept (within noise) | 0.002 | 15/17 | 25/27 | 0.017 |
| `stress.conversion.daily_cap` | 1.5 | **1.5** | 1.5, 2, 3, 4, 6 | 2: kept (within noise) | 0.004 | 15/17 | 25/27 | 0.017 |
| `stress.short.sleep_recovery_full` | 0.3 | **0.3** | 0.15, 0.2, 0.3, 0.4, 0.5 | - | 0.000 | 15/17 | 25/27 | 0.017 |
| `stress.short.sleep_recovery_short` | 0.25 | **0.25** | 0.1, 0.15, 0.2, 0.25, 0.3 | - | 0.000 | 15/17 | 25/27 | 0.017 |
| `stress.short.exhausted_sleep_extra` | 0.3 | **0.3** | 0.075, 0.1, 0.15, 0.2, 0.3 | - | 0.000 | 15/17 | 25/27 | 0.017 |
| `stress.long.runway_low` | 4 | **4** | 1, 1.5, 2, 3, 4 | - | 0.000 | 15/17 | 25/27 | 0.017 |
| `stress.long.runway_very_low` | 2 | **2** | 1, 2, 3, 4 | - | 0.000 | 15/17 | 25/27 | 0.017 |
| `stress.long.rent_due` | 4 | **4** | 1, 2, 3, 4 | - | 0.000 | 15/17 | 25/27 | 0.017 |
| `stress.long.payment_arrives` | -1.5 | **-1.5** | -2, -1.5, -1, -0.75, -0.5 | - | 0.000 | 15/17 | 25/27 | 0.017 |
| `stress.long.book_milestone` | -4 | **-4** | -16, -12, -8, -6, -4 | - | 0.000 | 15/17 | 25/27 | 0.017 |
| `stress.long.good_day` | -3 | **-3** | -12, -9, -6, -4.5, -3 | -4.5: kept (within noise) | 0.004 | 15/17 | 25/27 | 0.017 |
| `stress.long.her_good_week` | -0.75 | **-0.75** | -3, -2, -1.5, -1, -0.75 | -1: kept (within noise) | 0.002 | 15/17 | 25/27 | 0.017 |
| `stress.long.calm_day` | -1 | **-1** | -2, -1.5, -1, -0.5 | - | 0.000 | 15/17 | 25/27 | 0.017 |
| `stress.long.relief_evening` | -4.5 | **-4.5** | -6, -4.5, -3, -1.5 | -3: kept (within noise) | 0.003 | 15/17 | 25/27 | 0.017 |
| `stress.floor.drift_per_day` | 1 | **1** | 0.5, 1, 1.5, 2 | 0.5: kept (within noise) | 0.001 | 15/17 | 25/27 | 0.017 |
| `support.she_notices.long_relief` | 12 | **12** | 6, 9, 12, 18, 24 | 9: kept (within noise) | 0.006 | 15/17 | 25/27 | 0.017 |
| `support.she_notices.short_relief` | 5 | **5** | 5, 10, 15, 20 | - | 0.000 | 15/17 | 25/27 | 0.017 |
| `support.creature_comforts.long_relief` | 4 | **4** | 4, 6, 8, 12, 16 | - | 0.000 | 15/17 | 25/27 | 0.017 |
| `support.creature_comforts.short_relief` | 2.5 | **2.5** | 2.5, 5, 7.5, 10 | - | 0.000 | 15/17 | 25/27 | 0.017 |
| `strain.tiers.0.tense_chance` | 0.5 | **0.5** | 0.15, 0.25, 0.35, 0.5 | - | 0.000 | 15/17 | 25/27 | 0.017 |
| `strain.tiers.1.tense_chance` | 0.7 | **0.7** | 0.25, 0.4, 0.55, 0.7 | - | 0.000 | 15/17 | 25/27 | 0.017 |
| `strain.tiers.0.pet_extra_hours` | 0.25 | **0.25** | 0.125, 0.25, 0.5 | 0.5: kept (within noise) | 0.005 | 15/17 | 25/27 | 0.017 |
| `strain.tiers.1.pet_extra_hours` | 0.25 | **0.25** | 0.25, 0.5, 0.75, 1 | 0.75: kept (within noise) | 0.005 | 15/17 | 25/27 | 0.017 |

<details><summary>Cash search, cycle 3</summary>

| Start cash | Imp. careful parents (<=8%) | Imp. careful best (35-45%) | Imp. careful good+ (70-80%) | Imp. careful low d28-35 (>=60%) | Ideal careful parents (<=2%) | Book-heavy best (45-55%) | Book-heavy good (<=2%) | Book-heavy parents/poor (15-30%) | Grinder parents (<=5%) | Careless parents/poor (>=60%) | Met | Distance |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 800 | 4% | 20% | 39% | 70% | 3% | 4% | 0% | 72% | 46% | 96% | 8/15 | 1.960 |
| 900 | 2% | 23% | 47% | 68% | 1% | 7% | 0% | 60% | 35% | 94% | 9/15 | 1.517 |
| 1,000 | 1% | 29% | 59% | 63% | 1% | 14% | 0% | 49% | 21% | 93% | 9/15 | 0.997 |
| 1,100 | 0% | 33% | 65% | 64% | 0% | 20% | 0% | 39% | 12% | 91% | 9/15 | 0.608 |
| 1,200 | 0% | 37% | 71% | 66% | 0% | 29% | 0% | 31% | 6% | 88% | 11/15 | 0.278 |
| 1,300 | 0% | 39% | 75% | 65% | 0% | 38% | 0% | 24% | 3% | 85% | 13/15 | 0.092 |
| 1,400 **(chosen)** | 0% | 41% | 79% | 63% | 0% | 48% | 0% | 17% | 2% | 81% | 15/15 | 0.000 |
| 1,500 | 0% | 41% | 80% | 64% | 0% | 58% | 0% | 12% | 1% | 77% | 12/15 | 0.051 |
| 1,600 | 0% | 43% | 81% | 64% | 0% | 66% | 0% | 8% | 0% | 72% | 12/15 | 0.191 |
| 1,700 | 0% | 44% | 83% | 63% | 0% | 73% | 0% | 6% | 0% | 64% | 12/15 | 0.299 |
| 1,800 | 0% | 45% | 84% | 63% | 0% | 79% | 0% | 4% | 0% | 58% | 10/15 | 0.449 |
| 1,900 | 0% | 45% | 84% | 62% | 0% | 84% | 0% | 2% | 0% | 51% | 9/15 | 0.633 |
| 2,000 | 0% | 45% | 84% | 61% | 0% | 90% | 0% | 1% | 0% | 43% | 10/15 | 0.822 |
| 2,100 | 0% | 46% | 84% | 60% | 0% | 92% | 0% | 1% | 0% | 36% | 8/15 | 0.952 |
| 2,200 | 0% | 46% | 84% | 59% | 0% | 94% | 0% | 1% | 0% | 31% | 8/15 | 1.084 |
| 2,300 | 0% | 46% | 84% | 58% | 0% | 96% | 0% | 0% | 0% | 25% | 8/15 | 1.208 |
| 2,400 | 0% | 46% | 84% | 56% | 0% | 97% | 0% | 0% | 0% | 20% | 8/15 | 1.331 |

</details>

**Reading the cycles.**
- **Seed noise is small:** 0.0055 in total distance between two independent 1,000-seed sets, so the 0.05 floor sets
  the bar. Every move had to cut the distance by more than 0.05.
- **Cycle 1** (at $1,300) moved two numbers:
  - the busy-day threshold 12 → 11 h (gain 0.089);
  - the runway-low load +1 → +4 L a day (gain 0.085, the guardrail's upper edge).
  The distance fell 0.267 → 0.093. Cash then moved to $1,400 (14 of 15 cash rows met; $1,300: 13).
- **Cycle 2** (at $1,400) moved one: the creature's comfort −16 → −4 L (gain 0.071, the lower edge). The distance fell
  to 0.017 (25 of 27 rows met in the search score).
- **Cycle 3** moved nothing; cash repeated $1,400, so the alternation stopped as stable (no tie-break needed).
- **Closest calls under the bar:** "she notices" L −12 → −6 (gain 0.044, cycle 2), runway-very-low (0.024),
  relief evening (0.016). The rule kept 28 such small "best values" in place across the three passes.
- **Her crunch stayed at +3** (2 and 2.5 scored no better): the v0.8 reset holds.
- **16 of the 28 searched stress values sit at a guardrail edge**, most of them carried over from round 6 (e.g.
  rent-due +4 L, book milestone −4, the good day −3, the illness 3 h and the broken night 4 h).

### H (starting cash $1,400); target: imperfect careful finishes ~40–50% (aim 45%)

| H (hours) | Imp. careful finishes | Imp. careful near-finished | Imp. careful best | Imp. careful good+ | Ideal careful finishes | Book-heavy finishes | Book-heavy best |
|---|---|---|---|---|---|---|---|
| 50 | 70% | 18% | 62% | 79% | 87% | 100% | 50% |
| 52.5 | 62% | 22% | 56% | 79% | 81% | 100% | 49% |
| 55 | 53% | 27% | 49% | 79% | 72% | 100% | 48% |
| 57.5 **(chosen)** | 44% | 31% | 41% | 79% | 61% | 100% | 48% |
| 60 | 35% | 34% | 33% | 78% | 52% | 100% | 48% |
| 62.5 | 28% | 35% | 26% | 78% | 42% | 100% | 48% |
| 65 | 18% | 37% | 17% | 78% | 29% | 100% | 48% |
| 67.5 | 10% | 38% | 10% | 77% | 17% | 100% | 48% |
| 70 | 4% | 36% | 4% | 77% | 9% | 100% | 47% |
| 72.5 | 2% | 31% | 2% | 77% | 3% | 100% | 47% |
| 75 | 0% | 26% | 0% | 76% | 1% | 100% | 45% |
| 77.5 | 0% | 19% | 0% | 77% | 0% | 100% | 43% |
| 80 | 0% | 12% | 0% | 76% | 0% | 100% | 41% |

### Moving-in cost (H = 57.5); target: imperfect careful moves in in 40–60% of its good-or-better runs

The current cost is kept if it meets the target; otherwise the cost closest to 50% (ties: the higher).

| Cost | Imp. careful moves in (of good+) | Imp. careful option open | Imp. careful best | Imp. careful good+ | Imp. careful finances good | Ideal careful moves in (of good+) | Book-heavy moves in (of good+) |
|---|---|---|---|---|---|---|---|
| $650 | 65% | 56% | 42% | 78% | 99% | 63% | 6% |
| $700 | 62% | 53% | 42% | 78% | 99% | 60% | 5% |
| $750 | 58% | 50% | 41% | 77% | 99% | 56% | 4% |
| $800 | 55% | 48% | 41% | 78% | 99% | 54% | 3% |
| $850 | 53% | 46% | 41% | 78% | 99% | 51% | 2% |
| $900 | 50% | 43% | 40% | 78% | 99% | 48% | 2% |
| $950 | 46% | 39% | 41% | 78% | 99% | 46% | 1% |
| $1,000 **(chosen)** | 43% | 36% | 41% | 79% | 99% | 43% | 1% |

### Starting cash, re-check (H = 57.5, moving-in cost $1,000)

| Start cash | Imp. careful parents (<=8%) | Imp. careful best (35-45%) | Imp. careful good+ (70-80%) | Imp. careful low d28-35 (>=60%) | Ideal careful parents (<=2%) | Book-heavy best (45-55%) | Book-heavy good (<=2%) | Book-heavy parents/poor (15-30%) | Grinder parents (<=5%) | Careless parents/poor (>=60%) | Met | Distance |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 800 | 4% | 20% | 39% | 70% | 3% | 4% | 0% | 72% | 46% | 96% | 8/15 | 1.960 |
| 900 | 2% | 23% | 47% | 68% | 1% | 7% | 0% | 60% | 35% | 94% | 9/15 | 1.517 |
| 1,000 | 1% | 29% | 59% | 63% | 1% | 14% | 0% | 49% | 21% | 93% | 9/15 | 0.997 |
| 1,100 | 0% | 33% | 65% | 64% | 0% | 20% | 0% | 39% | 12% | 91% | 9/15 | 0.608 |
| 1,200 | 0% | 37% | 71% | 66% | 0% | 29% | 0% | 31% | 6% | 88% | 11/15 | 0.278 |
| 1,300 | 0% | 39% | 75% | 65% | 0% | 38% | 0% | 24% | 3% | 85% | 13/15 | 0.092 |
| 1,400 **(chosen)** | 0% | 41% | 79% | 63% | 0% | 48% | 0% | 17% | 2% | 81% | 15/15 | 0.000 |
| 1,500 | 0% | 41% | 80% | 64% | 0% | 58% | 0% | 12% | 1% | 77% | 12/15 | 0.051 |
| 1,600 | 0% | 43% | 81% | 64% | 0% | 66% | 0% | 8% | 0% | 72% | 12/15 | 0.191 |
| 1,700 | 0% | 44% | 83% | 63% | 0% | 73% | 0% | 6% | 0% | 64% | 12/15 | 0.299 |
| 1,800 | 0% | 45% | 84% | 63% | 0% | 79% | 0% | 4% | 0% | 58% | 10/15 | 0.449 |
| 1,900 | 0% | 45% | 84% | 62% | 0% | 84% | 0% | 2% | 0% | 51% | 9/15 | 0.633 |
| 2,000 | 0% | 45% | 84% | 61% | 0% | 90% | 0% | 1% | 0% | 43% | 10/15 | 0.822 |
| 2,100 | 0% | 46% | 84% | 60% | 0% | 92% | 0% | 1% | 0% | 36% | 8/15 | 0.952 |
| 2,200 | 0% | 46% | 84% | 59% | 0% | 94% | 0% | 1% | 0% | 31% | 8/15 | 1.084 |
| 2,300 | 0% | 46% | 84% | 58% | 0% | 96% | 0% | 0% | 0% | 25% | 8/15 | 1.208 |
| 2,400 | 0% | 46% | 84% | 56% | 0% | 97% | 0% | 0% | 0% | 20% | 8/15 | 1.331 |

### CAT-tool price; target: imperfect careful picks it 40–60% of the time when offered

| Price/week | Imp. careful pick rate |
|---|---|
| $30 | 78% |
| $35 | 70% |
| $40 | 65% |
| $45 | 60% |
| $50 **(chosen)** | 49% |
| $55 | 35% |
| $60 | 31% |
| $65 | 26% |
| $70 | 16% |
| $75 | 4% |
| $80 | 0% |
| $85 | 0% |
| $90 | 0% |
| $95 | 0% |
| $100 | 0% |

### All searched values: start, spec, guardrail, round 7 and round 6

Bold = moved by the round-7 tuning. "Start of search" = economy.yaml before the search: round 6's tuned value, or the v0.8 reset (her crunch load 3). The fixed numbers (conversion threshold 40, commission 6,000 words) are in §18.

| Config key | Start of search | Spec (v0.8) | Guardrail | Round 7 | Round 6 tuned |
|---|---|---|---|---|---|
| `stress.long.her_crunch_day` | 3 | 3 | 2 to 3 | 3 | 4 |
| `week5.illness.extra_care_hours` | 3 | 2 | 1 to 3 | 3 | 3 |
| `week5.illness.broken_night_hours` | 4 | 2 | 1 to 4 | 4 | 4 |
| `stress.short.busy_day_threshold` | 12 | 13 | 6.5 to 26 | **11** | 12 |
| `stress.short.busy_day_hour` | 2 | 1 | 0.5 to 2 | 2 | 2 |
| `stress.conversion.share` | 0.35 | 0.35 | 0.175 to 0.7 | 0.35 | 0.35 |
| `stress.conversion.daily_cap` | 1.5 | 3 | 1.5 to 6 | 1.5 | 1.5 |
| `stress.short.sleep_recovery_full` | 0.3 | 0.3 | 0.15 to 0.6 | 0.3 | 0.3 |
| `stress.short.sleep_recovery_short` | 0.25 | 0.15 | 0.075 to 0.3 | 0.25 | 0.25 |
| `stress.short.exhausted_sleep_extra` | 0.3 | 0.15 | 0.075 to 0.3 | 0.3 | 0.3 |
| `stress.long.runway_low` | 1 | 2 | 1 to 4 | **4** | 1 |
| `stress.long.runway_very_low` | 2 | 2 | 1 to 4 | 2 | 2 |
| `stress.long.rent_due` | 4 | 2 | 1 to 4 | 4 | 4 |
| `stress.long.payment_arrives` | -1.5 | -1 | -2 to -0.5 | -1.5 | -1.5 |
| `stress.long.book_milestone` | -4 | -8 | -16 to -4 | -4 | -4 |
| `stress.long.good_day` | -3 | -6 | -12 to -3 | -3 | -3 |
| `stress.long.her_good_week` | -0.75 | -1.5 | -3 to -0.75 | -0.75 | -0.75 |
| `stress.long.calm_day` | -1 | -1 | -2 to -0.5 | -1 | -1 |
| `stress.long.relief_evening` | -4.5 | -3 | -6 to -1.5 | -4.5 | -4.5 |
| `stress.floor.drift_per_day` | 1 | 1 | 0.5 to 2 | 1 | 1 |
| `support.she_notices.long_relief` | 12 | 12 | 6 to 24 | 12 | 12 |
| `support.she_notices.short_relief` | 5 | 10 | 5 to 20 | 5 | 5 |
| `support.creature_comforts.long_relief` | 16 | 8 | 4 to 16 | **4** | 16 |
| `support.creature_comforts.short_relief` | 2.5 | 5 | 2.5 to 10 | 2.5 | 2.5 |
| `strain.tiers.0.tense_chance` | 0.5 | 0.25 | 0.125 to 0.5 | 0.5 | 0.5 |
| `strain.tiers.1.tense_chance` | 0.7 | 0.4 | 0.2 to 0.8 | 0.7 | 0.7 |
| `strain.tiers.0.pet_extra_hours` | 0.25 | 0.25 | 0.125 to 0.5 | 0.25 | 0.25 |
| `strain.tiers.1.pet_extra_hours` | 0.25 | 0.5 | 0.25 to 1 | 0.25 | 0.25 |
| `start.cash` | 1300 | - | - | **1400** | 1300 |
| `book.remaining_hours` | 57.5 | - | - | 57.5 | 57.5 |
| `moving_in.cost` | 1000 | - | $650 to $1,000 | 1000 | 1000 |
| `effects.pool.cat_tool.price_per_week` | 50 | - | - | 50 | 50 |

- **Cash $1,400** meets all 15 cash rows in cycles 2 and 3 and in the re-check. $1,300 meets 13 (book-heavy's best falls
  to 38%).
- **H stays at 57.5 h** (imperfect careful finishes 44%).
- **Moving-in cost stays at $1,000:** 43% of imperfect careful's good-or-better runs move in (target 40–60%), so the
  rule keeps the current cost. $900 would sit at 50%.
- **CAT stays at $50** (49% pick rate).

## 2. Endings and money tiers

Tier shares of all runs; goal rates over all runs (a parents' run is measured up to its last day). "Most missed" counts runs that did not end with the parents. *Greedy-optimal is search-based and reads the run's future offers.

### With effects, story job declinable (main)

| Policy | Best | Good | Mixed | Hard | Parents | Good or better | Goal: pet | Goal: relationship | Goal: book | Goal: stress | Goal: finances | Most missed goal (share of all runs) | Book near-finished |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 41% | 37% | 14% | 7% | 0% | 79% | 92% | 87% | 44% | 90% | 99% | book (55%) | 31% |
| Ideal careful | 59% | 36% | 4% | 1% | 0% | 95% | 100% | 99% | 61% | 96% | 99% | book (39%) | 29% |
| Book-heavy | 48% | 0% | 47% | 1% | 4% | 48% | 100% | 99% | 100% | 80% | 51% | finances (44%) | 0% |
| Grinder | 0% | 0% | 0% | 98% | 2% | 0% | 0% | 0% | 0% | 0% | 92% | book (98%) | 0% |
| Careless | 0% | 0% | 0% | 35% | 65% | 0% | 0% | 0% | 0% | 0% | 6% | book (35%) | 0% |
| Greedy-optimal* | 0% | 0% | 0% | 99% | 1% | 0% | 0% | 0% | 0% | 0% | 98% | book (99%) | 0% |

Money tiers (with effects, story job declinable): good = no debt and end value ≥ $750; okay = no debt, less; poor = a loan or deferred rent still open on day 42.

| Policy | Money: good | Money: okay | Money: poor | Money: parents | Parents or poor | Loan taken | Loan after day 35 | Loan open on day 42 |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 99% | 1% | 1% | 0% | 1% | 1% | 1% | 1% |
| Ideal careful | 99% | 0% | 0% | 0% | 0% | 1% | 1% | 0% |
| Book-heavy | 51% | 32% | 13% | 4% | 17% | 21% | 20% | 13% |
| Grinder | 92% | 5% | 2% | 2% | 4% | 6% | 5% | 2% |
| Careless | 6% | 13% | 16% | 65% | 81% | 83% | 76% | 16% |
| Greedy-optimal* | 98% | 1% | 0% | 1% | 2% | 3% | 1% | 0% |

### With effects, story job always taken

| Policy | Best | Good | Mixed | Hard | Parents | Good or better | Goal: pet | Goal: relationship | Goal: book | Goal: stress | Goal: finances | Most missed goal (share of all runs) | Book near-finished |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 36% | 41% | 15% | 8% | 0% | 77% | 90% | 86% | 39% | 91% | 99% | book (61%) | 32% |
| Ideal careful | 53% | 43% | 4% | 1% | 0% | 96% | 100% | 99% | 55% | 96% | 99% | book (46%) | 32% |
| Book-heavy | 50% | 0% | 46% | 1% | 4% | 50% | 100% | 99% | 100% | 81% | 53% | finances (43%) | 0% |
| Grinder | 0% | 0% | 0% | 98% | 2% | 0% | 0% | 0% | 0% | 0% | 91% | book (98%) | 0% |
| Careless | 0% | 0% | 0% | 36% | 64% | 0% | 0% | 0% | 0% | 0% | 5% | book (36%) | 0% |
| Greedy-optimal* | 0% | 0% | 0% | 99% | 1% | 0% | 0% | 0% | 0% | 0% | 98% | book (99%) | 0% |

Money tiers (with effects, story job always taken): good = no debt and end value ≥ $750; okay = no debt, less; poor = a loan or deferred rent still open on day 42.

| Policy | Money: good | Money: okay | Money: poor | Money: parents | Parents or poor | Loan taken | Loan after day 35 | Loan open on day 42 |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 99% | 1% | 1% | 0% | 1% | 1% | 1% | 1% |
| Ideal careful | 99% | 0% | 0% | 0% | 0% | 1% | 1% | 0% |
| Book-heavy | 53% | 31% | 12% | 4% | 16% | 20% | 19% | 12% |
| Grinder | 91% | 5% | 2% | 2% | 4% | 6% | 5% | 2% |
| Careless | 5% | 13% | 17% | 64% | 81% | 83% | 77% | 17% |
| Greedy-optimal* | 98% | 0% | 0% | 1% | 1% | 2% | 1% | 0% |

- **Imperfect careful:**
  - best 41%, good or better 79%, parents 0.1%, book finished 44%;
  - the book is still the goal it loses most (55% of runs);
  - the stress goal fails in 9.7% (just under the 10–15% band).
- **Ideal careful:** best 59%, good or better 95%.
- **Book-heavy:** best 48%, parents or poor 17% (in band).
- **Grinder and careless** end hard or with the parents, as intended. Careless's parents' endings fall to 65% (round 6:
  74%) with the extra $100 of starting cash.
- **Always taking the story job** costs imperfect careful 5 points of best and 6 of book (39%, just under 40%; not a
  target).

## 3. Stress (two layers)

S = short-term, L = long-term, T = min(100, S + L), all at the end of the day before the night's sleep. "Peak T d29-35" = each run's highest T in the convergence week; the table shows the median over runs. "Conversion days" = days on which S above the threshold moved into L.

![Stress over time](charts/stress_over_time_round7.png)

### Per policy (with effects, story job declinable)

| Policy | Average T | Peak T d29-35 (median) | L on day 42 (median) | L >= 40 on day 42 | Days T > 70 | Days at T = 100 (median) | Avg T d36-42 | Conversion days | Conversion-cap days | S moved into L | Illness days | Stress goal met |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 31.5 | 74 | 14 | 9% | 1.7 | 0 | 27 | 1.1 | 0.6 | 1.3 | 0.04 | 90% |
| Ideal careful | 29.7 | 73 | 10 | 4% | 1.2 | 0 | 21 | 1.0 | 0.5 | 1.1 | 0.02 | 96% |
| Book-heavy | 29.4 | 67 | 27 | 20% | 0.6 | 0 | 31 | 0.0 | 0.0 | 0.0 | 0.00 | 80% |
| Grinder | 80.4 | 100 | 91 | 100% | 27.4 | 15 | 96 | 16.3 | 12.9 | 21.8 | 2.82 | 0% |
| Careless | 51.4 | 100 | 94 | 100% | 11.0 | 4 | 95 | 0.8 | 0.4 | 0.9 | 1.01 | 0% |

### §7.6 stress targets: 14/17 met

v0.8: S above 30 on ≥ 2 days of week 5 (was 3), ideal careful's peak 50–75, the grinder's plateau ≤ 16 days, and two support rows (§5). The trap check is in §9 (it needs the rescue runs).

| Policy | Target | Result | Met |
|---|---|---|---|
| Imperfect careful | L arc: median L on day 14 25-32 (holding at the floor) | 25.0 | yes |
| Imperfect careful | L arc: median L on day 21 18-28 (the good day) | 22.0 | yes |
| Imperfect careful | L arc: median peak T in days 29-35 55-75 | 73.8 | yes |
| Imperfect careful | L arc: median L on day 42 12-28 | 14.5 | yes |
| Imperfect careful | Average T over the run 28-40 | 31.5 | yes |
| Imperfect careful | S above 30 on >= 2 days of week 5 in >= 60% of runs | 63.4% | yes |
| Imperfect careful | Misses the stress goal in 10-15% of runs | 9.7% | **no** |
| Imperfect careful | Tense evenings 0.3-1.5 per run | 0.30 | **no** |
| Ideal careful | Meets the stress goal in >= 90% of runs | 95.9% | yes |
| Ideal careful | Median peak T in days 29-35 50-75 | 72.8 | yes |
| Book-heavy | Meets the stress goal in >= 60% of runs | 80.4% | yes |
| Grinder | Average T 60-85 | 80.4 | yes |
| Grinder | L >= 40 on day 42 in >= 80% of runs | 99.9% | yes |
| Grinder | Fails the stress goal in >= 80% of runs | 100.0% | yes |
| Grinder | Median days at T = 100 <= 16 | 15 days | yes |
| Imperfect careful | Support: "she notices" fires in 50-75% of runs | 77.4% | **no** |
| Imperfect careful, support off | Support off: good or better in >= 45% of runs | 59.8% | yes |

### What moves L: events per run

Situation drivers (runway, rent due, crunch, loan open, pet deficit, sustained S, calm days) are not events and are not in this table.

| L event (sum per run, mean) | Imperfect careful | Ideal careful | Book-heavy | Grinder | Careless |
|---|---|---|---|---|---|
| book_milestone | -9.5 | -10.4 | -12.0 | +0.0 | -0.3 |
| brunch | -1.0 | -0.9 | -1.2 | +0.0 | -0.5 |
| good_day | -2.9 | -3.0 | -3.0 | -0.2 | -0.1 |
| her_deadline_missed | +1.1 | +0.0 | +0.0 | +0.0 | +2.6 |
| her_good_week | -3.9 | -4.3 | -4.4 | -0.3 | -0.9 |
| her_week_missed | +4.7 | +2.0 | +0.3 | +33.4 | +25.2 |
| loan_repaid | -0.0 | -0.1 | -0.4 | -0.2 | -0.4 |
| long_walk | -0.5 | -0.5 | -2.7 | +0.0 | -1.9 |
| morning_pages | -4.0 | -4.1 | -7.4 | +0.0 | -1.9 |
| payment | -26.9 | -27.2 | -22.6 | -31.9 | -20.5 |
| payment_late | +7.6 | +7.9 | +6.0 | +9.7 | +5.7 |
| pe_switch | +5.0 | +5.0 | +5.0 | +5.0 | +5.0 |
| pet_bill_paid | -4.0 | -4.0 | -4.0 | -4.0 | -4.0 |
| pet_event_start | +8.0 | +8.0 | +8.0 | +8.0 | +8.0 |
| reading_nook | -17.4 | -17.2 | -19.9 | -14.8 | -3.4 |
| relief_evening | -3.3 | -4.5 | -4.5 | -4.5 | -1.6 |
| rent_paid | -5.0 | -5.0 | -5.0 | -5.0 | -5.0 |
| skip | -6.6 | -6.9 | -7.3 | -15.3 | +0.0 |
| support_creature | -3.0 | -3.3 | -3.1 | -2.2 | -0.0 |
| support_she | -9.3 | -9.4 | -9.4 | -7.9 | -1.1 |
| tense_evening | +0.3 | +0.2 | +0.2 | +3.6 | +1.8 |
| urgent_declined | +1.4 | +1.4 | +2.1 | +2.3 | +1.2 |

### S events: sum per run

Borrowing's +10 S is applied directly and not listed.

| S event (sum per run, mean) | Imperfect careful | Ideal careful | Book-heavy | Grinder | Careless |
|---|---|---|---|---|---|
| brunch | -1.0 | -0.9 | -1.2 | +0.0 | -0.5 |
| payment_late | +7.6 | +7.9 | +6.0 | +9.7 | +5.7 |
| pet_ill | +6.0 | +6.0 | +6.0 | +6.0 | +6.0 |
| support_creature | -1.9 | -2.0 | -2.0 | -1.4 | -0.0 |
| support_she | -3.9 | -3.9 | -3.9 | -3.3 | -0.5 |
| tense_evening | +0.9 | +0.6 | +0.5 | +10.8 | +5.3 |

- **Imperfect careful's average T is 31.5** (target 28–40). The floor keeps L at 25 for three weeks.
- **Conversion is back for careful players** at the fixed threshold 40: 1.1 conversion days per run (round 6, at 60:
  0). The grinder converts on 16 days.
- **The grinder sits at T = 100 for a median 15 days** (limit ≤ 16).
- **What moves L** for imperfect careful, per run:
  - reliefs: payments −27, the reading nook −17 (now bought), book milestones −10, "she notices" −9, the skip −7,
    the creature −3;
  - loads (events): late payments +8, the creature's illness +8, the PE switch +5, missed weeks with her +5.
  - Most loads are situations (runway, rent due, her crunch), which this event table leaves out.

## 4. The L arc with the floor and the early warning

L starts at 25. The v0.7 floor (§7.3): until day 35, everyday reliefs stop at 25 and event reliefs at 15, and L below 25 drifts back up by 1 a day; from day 36, everyday reliefs stop at 10 and event reliefs at 0. The design arc (§7.6): hold at or a little above 25, rise in week 5, resolve in week 6. The chart shows L at the end of each day (median, 10th–90th percentile), the floors as step lines, and on the imperfect-careful panel the §7.6 checkpoints as dark bars.

![L over time](charts/long_arc_round7.png)

### L at the end of selected days: median (10th–90th percentile)

| Policy | d1 | d7 | d14 | d21 | d28 | d35 | d42 | Peak T d29-35 (median) |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 25 (25–25) | 26 (25–30) | 25 (21–30) | 22 (19–24) | 28 (25–36) | 32 (21–51) | 14 (7–39) | 74 |
| Ideal careful | 25 (25–25) | 26 (25–30) | 25 (21–27) | 22 (19–23) | 27 (25–34) | 27 (20–42) | 10 (4–30) | 73 |
| Book-heavy | 25 (25–25) | 26 (25–29) | 25 (25–28) | 22 (18–23) | 28 (23–39) | 31 (21–52) | 26 (10–49) | 67 |
| Grinder | 28 (28–28) | 28 (20–39) | 39 (26–58) | 45 (25–70) | 65 (38–94) | 92 (64–98) | 91 (66–98) | 100 |
| Careless | 25 (25–25) | 30 (25–34) | 30 (25–38) | 31 (25–40) | 51 (41–64) | 96 (76–99) | 98 (80–99) | 100 |

### The arc checkpoints (imperfect careful, §7.6)

| Policy | Target | Result | Met |
|---|---|---|---|
| Imperfect careful | L arc: median L on day 14 25-32 (holding at the floor) | 25.0 | yes |
| Imperfect careful | L arc: median L on day 21 18-28 (the good day) | 22.0 | yes |
| Imperfect careful | L arc: median peak T in days 29-35 55-75 | 73.8 | yes |
| Imperfect careful | L arc: median L on day 42 12-28 | 14.5 | yes |

### Reliefs wasted against the floor (§7.3)

Each cell: share of the relief's L that the floor wasted (L offered per run, mean). A relief at the floor does nothing; payments are summed and capped at −2 a day before the floor.

| Relief | Kind | Imperfect careful | Ideal careful | Book-heavy | Grinder | Careless |
|---|---|---|---|---|---|---|
| payment | everyday | 23% (23.8) | 26% (24.1) | 23% (20.5) | 6% (27.1) | 15% (18.4) |
| calm_day | everyday | 33% (40.9) | 37% (41.0) | 37% (41.9) | 8% (25.7) | 16% (39.3) |
| her_good_week | everyday | 33% (3.9) | 36% (4.3) | 27% (4.4) | 44% (0.3) | 27% (0.9) |
| brunch | everyday | 19% (1.0) | 25% (0.9) | 4% (1.2) | - | 6% (0.5) |
| morning_pages | everyday | 20% (4.0) | 25% (4.1) | 23% (7.4) | - | 5% (1.9) |
| long_walk | everyday | 35% (0.5) | 41% (0.5) | 23% (2.7) | - | 7% (1.9) |
| reading_nook | everyday | 29% (17.4) | 34% (17.2) | 34% (19.9) | 5% (14.8) | 6% (3.4) |
| book_milestone | event | 0% (9.5) | 0% (10.4) | 0% (12.0) | - | 0% (0.3) |
| good_day | event | 0% (2.9) | 0% (3.0) | 1% (3.0) | 0% (0.2) | 0% (0.1) |
| rent_paid | event | 0% (5.0) | 0% (5.0) | 0% (5.0) | 0% (5.0) | 0% (5.0) |
| pet_bill_paid | event | 0% (4.0) | 0% (4.0) | 0% (4.0) | 0% (4.0) | 0% (4.0) |
| loan_repaid | event | 0% (0.0) | 0% (0.1) | 0% (0.4) | 2% (0.2) | 0% (0.4) |
| relief_evening | event | 1% (3.3) | 1% (4.5) | 0% (4.5) | 0% (4.5) | 0% (1.6) |
| skip | event | 1% (6.6) | 1% (6.9) | 0% (7.3) | 0% (15.3) | - |
| support_she | event | 0% (9.3) | 1% (9.4) | 0% (9.4) | 1% (7.9) | 0% (1.1) |
| support_creature | event | 0% (3.0) | 0% (3.3) | 0% (3.1) | 0% (2.2) | 0% (0.0) |

### The day-21 good day and the drift

| Policy | Good day (−3 L) earned | L added by the drift per run (mean) |
|---|---|---|
| Imperfect careful | 96% | 4.7 |
| Ideal careful | 100% | 5.7 |
| Book-heavy | 100% | 8.3 |
| Grinder | 7% | 1.7 |
| Careless | 2% | 0.0 |

### The early warning (§7.9, v0.8: follows the trend)

The warning fires at the end of a day when L has risen by ≥ 8 over the last 5 days (at most once in any 7 days); round 6 fired it once, when L first passed 35. "Answered" = the policy planned the lighter next day (ideal careful always, imperfect careful with 50% per warning, the others never).

| Policy | Fires at least once (first day, median) | Warnings per run | Warnings by week (wk1-6, per run) | Lighter days per run | Answered at least once |
|---|---|---|---|---|---|
| Imperfect careful | 94% (d26) | 1.64 | 0.30 / 0.10 / 0.04 / 0.36 / 0.65 / 0.19 | 0.81 | 62% |
| Ideal careful | 93% (d26) | 1.48 | 0.30 / 0.08 / 0.04 / 0.32 / 0.61 / 0.12 | 1.47 | 93% |
| Book-heavy | 97% (d26) | 1.75 | 0.26 / 0.11 / 0.02 / 0.51 / 0.64 / 0.22 | 0.00 | 0% |
| Grinder | 100% (d4) | 3.97 | 0.78 / 0.68 / 0.49 / 0.90 / 0.82 / 0.30 | 0.00 | 0% |
| Careless | 100% (d21) | 3.08 | 0.18 / 0.24 / 0.19 / 0.98 / 0.99 / 0.49 | 0.00 | 0% |

### Recovery from L ≥ 40 with support and the warning on and off (controlled re-runs)

Same seeds (those entering L ≥ 40 before day 36 in the plain runs), re-run with the support events off, then with the early warning off. Each cell: recovered within 7 days / good-or-better ending.

| Policy | Seeds | Both on (plain) | Support off | Warning off |
|---|---|---|---|---|
| Imperfect careful | 1000 | 90% / 68% | 45% / 44% | 90% / 67% |
| Ideal careful | 779 | 98% / 88% | 55% / 65% | 98% / 87% |
| Book-heavy | 1000 | 92% / 33% | 36% / 16% | 92% / 33% |
| Grinder | 1000 | 17% / 0% | 20% / 0% | 17% / 0% |
| Careless | 1000 | 14% / 0% | 7% / 0% | 14% / 0% |

- **The arc is met at every checkpoint.**
  - Careful players sit at 25 through day 14.
  - The good day (earned in 96% of runs) dips L to 22 on day 21.
  - L rises to 28 on day 28 and 32 on day 35 (p90 51), then falls to 14 by day 42 under the late floor (10).
- **The floor wastes about a quarter to a third of the everyday reliefs** (payments 23%, calm days 33%, the nook 29%)
  and almost none of the event reliefs.
- **The early warning follows the trend now.**
  - Careful players get 1.5–1.6 warnings per run, mostly in weeks 4–5 (first on day 26).
  - The grinder gets ~4 from day 4, careless ~3 from day 21. It now tells players apart, which the round-6 level rule
    didn't.
  - Ideal careful answers 1.5 warnings per run; imperfect careful 0.8.
- **The response changes little.** Recovery from L ≥ 40 is 90% with the warning on or off, good or better 68% vs 67%.
  The lighter day (≤ 6 paid hours, an evening with her) is too small to turn the week-5 rise. The warning's value is
  as information. That is a design point, not a tuning one (§17).

## 5. Support: how often it fires, and imperfect careful without it (v0.8)

Share of runs in which each support event fires (median day), and by week. The last two columns split the runs that enter L ≥ 40 before day 36 by whether a support event had fired by the entry day, and give the share that leaves L ≥ 40 within 7 days (observational; the controlled on/off test is in §4).

| Policy | She notices (median day) | She notices by week (wk1-6) | The creature comforts him | L ≥ 40 recovery: support fired | ...no support yet |
|---|---|---|---|---|---|
| Imperfect careful | 77% (d30) | 0% / 5% / 0% / 4% / 69% / 0% | 74% (d30) | 94% (n = 972) | 29% (n = 52) |
| Ideal careful | 78% (d30) | 0% / 4% / 0% / 4% / 70% / 0% | 82% (d30) | 98% (n = 779) | - (n = 0) |
| Book-heavy | 78% (d30) | 0% / 1% / 0% / 10% / 64% / 4% | 78% (d30) | 92% (n = 1285) | - (n = 0) |
| Grinder | 66% (d4) | 62% / 4% / 0% / 0% / 0% / 0% | 56% (d4) | 17% (n = 1433) | 19% (n = 565) |
| Careless | 9% (d27) | 0% / 2% / 0% / 6% / 1% / 0% | 1% (d10) | 85% (n = 171) | 8% (n = 1829) |

### Imperfect careful with the support events off (all seeds)

The same 2,000 seeds as the main runs, with both support events switched off (`support.enabled: false`); everything else unchanged. This is the §7.6 test that support isn't the only way through week 5.

| Imperfect careful | Support on (main) | Support off |
|---|---|---|
| Best | 41% | 32% |
| Good or better | 79% | 60% |
| Mixed / hard | 14% / 7% | 23% / 17% |
| Parents' ending | 0% | 0% |
| Goal: stress | 90% | 71% |
| Goal: relationship | 87% | 76% |
| Goal: pet | 92% | 89% |
| Goal: finances | 99% | 98% |
| Book finished | 44% | 40% |
| Peak T d29-35 (median) | 74 | 80 |
| L on day 42 (median) | 14 | 29 |
| L ≥ 40 on day 42 | 9% | 28% |
| Days T > 70 (mean) | 1.7 | 3.2 |
| Moved in (of good+) | 43% | 46% |

### Support targets (§7.6, v0.8)

| Policy | Target | Result | Met |
|---|---|---|---|
| Imperfect careful | Support: "she notices" fires in 50-75% of runs | 77.4% | **no** |
| Imperfect careful, support off | Support off: good or better in >= 45% of runs | 59.8% | yes |

- **"She notices" fires in 77% of imperfect careful's runs** (target 50–75%), almost all on day 30 (69% in week 5).
  It is earned less often than in round 6 (95%), because the lower crunch load leaves fewer runs at L ≥ 40.
- **The creature's comfort is now small** (−4 L, the guardrail's lower edge; round 6: −16). Imperfect careful's
  support relief per run fell from ~25 L to ~12 L.
- **Without support, imperfect careful still gets through week 5 most of the time:**
  - good or better 60% (target ≥ 45%), best 32%, parents 0%;
  - the stress goal is met in 71% (90% with support), and L ends at a median 29 (14 with support).
  - Support is a real reward, not the only way through: the round-6 concern is resolved.
- **The grinder gets "she notices" on day 4 in 62% of runs.** The earned condition ("no missed week in the last 2
  closed weeks") is true before any week has closed, and the grinder hits T ≥ 70 on day 4 (§17, interpretation).

## 6. Week 5: the convergence week

### The fixed events: met / refused / missed (share of all runs)

The urgent commission is "met" when it is delivered by the end of day 32 and "missed" when it is late or never delivered. The illness care is "missed" if any day of 30–33 is a pet-care deficit day. Her deadline evening is "missed" when he spends less than 2 h with her that evening. A run that ended with the parents before the event counts in none of the three. v0.6: illness care is 2 h a day and imperfect careful never drops it; the day-33 relief evening (−4.5 L) follows a met deadline evening; the day-26 rent reminder is story only (no mechanic).

| Policy | Client C's urgent commission (met / refused / missed) | The creature's illness care (days 30-33) (met / refused / missed) | Her deadline evening (day 32) (met / refused / missed) |
|---|---|---|---|
| Imperfect careful | 47% / 35% / 17% | 100% / 0% / 0% | 74% / 0% / 26% |
| Ideal careful | 48% / 34% / 18% | 100% / 0% / 0% | 100% / 0% / 0% |
| Book-heavy | 31% / 54% / 15% | 100% / 0% / 0% | 100% / 0% / 0% |
| Grinder | 13% / 58% / 29% | 12% / 0% / 87% | 100% / 0% / 0% |
| Careless | 0% / 30% / 70% | 16% / 0% / 84% | 35% / 0% / 65% |
| Greedy-optimal* | 49% / 12% / 38% | 0% / 0% / 100% | 0% / 0% / 100% |

### Declinable vs. always taken (client C's urgent commission)

| Policy | Accepts it (declinable) | Best | Good or better | Parents' ending | Stress goal met | Peak T d29-35 (median) |
|---|---|---|---|---|---|---|
| Imperfect careful | 65% | 41% → 30% | 79% → 77% | 0% → 0% | 90% → 89% | 74 → 78 |
| Ideal careful | 66% | 59% → 46% | 95% → 95% | 0% → 0% | 96% → 96% | 73 → 77 |
| Book-heavy | 46% | 48% → 61% | 48% → 61% | 4% → 2% | 80% → 85% | 67 → 71 |
| Grinder | 42% | 0% → 0% | 0% → 0% | 2% → 1% | 0% → 0% | 100 → 100 |
| Careless | 70% | 0% → 0% | 0% → 0% | 65% → 64% | 0% → 0% | 100 → 100 |
| Greedy-optimal* | 87% | 0% → 0% | 0% → 0% | 1% → 1% | 0% → 0% | 100 → 100 |

Target (§10.5, v0.8): taking it always costs imperfect careful's best ending no more than 15 points (here it costs 11.6 points).

### The day-33 relief evening: share of runs

| Policy | Relief evening (−4.5 L) |
|---|---|
| Imperfect careful | 74% |
| Ideal careful | 100% |
| Book-heavy | 100% |
| Grinder | 100% |
| Careless | 35% |
| Greedy-optimal* | 0% |

### Short-term stress S on each day of week 5 (median / 90th percentile)

End of day, before the night's sleep. Target (§7.6, v0.8): imperfect careful has S above 30 on at least 2 days of week 5 in ≥ 60% of runs (round 6's 3-day measure is the last column, for comparison).

| Policy | d29 | d30 | d31 | d32 | d33 | d34 | d35 | S > 30 on >= 2 days | ...on >= 3 days |
|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 0 / 6 | 35 / 43 | 34 / 47 | 33 / 47 | 22 / 43 | 0 / 26 | 0 / 16 | 63% | 52% |
| Ideal careful | 0 / 6 | 34 / 43 | 32 / 45 | 33 / 46 | 21 / 42 | 0 / 25 | 0 / 14 | 60% | 50% |
| Book-heavy | 0 / 0 | 28 / 36 | 16 / 34 | 6 / 28 | 0 / 12 | 0 / 0 | 0 / 0 | 23% | 7% |
| Grinder | 29 / 43 | 67 / 80 | 66 / 81 | 63 / 75 | 60 / 73 | 42 / 57 | 33 / 46 | 100% | 100% |
| Careless | 0 / 11 | 34 / 44 | 34 / 49 | 27 / 42 | 18 / 33 | 3 / 18 | 0 / 12 | 60% | 34% |
| Greedy-optimal* | 21 / 33 | 53 / 64 | 57 / 76 | 49 / 65 | 45 / 59 | 29 / 42 | 17 / 30 | 98% | 91% |

### Strain on her and the creature (§7.7), per run

"Weeks lost to tense evenings" = relationship weeks that would have been met if tense evenings had counted in full. "Busy days" = days with planned obligations over the busy-day threshold.

| Policy | Tense evenings | ...per week (wk1-6) | Weeks lost to tense evenings | Unsettled-creature days | Busy days | Relationship weeks missed |
|---|---|---|---|---|---|---|
| Imperfect careful | 0.30 | 0.00 / 0.00 / 0.00 / 0.00 / 0.20 / 0.10 | 0.06 | 2.0 | 14.1 | 0.78 |
| Ideal careful | 0.19 | 0.00 / 0.00 / 0.00 / 0.00 / 0.14 / 0.06 | 0.05 | 1.4 | 14.6 | 0.33 |
| Book-heavy | 0.15 | 0.00 / 0.00 / 0.00 / 0.00 / 0.06 / 0.10 | 0.04 | 1.0 | 8.1 | 0.05 |
| Grinder | 3.59 | 0.03 / 0.27 / 0.54 / 0.56 / 1.08 / 1.12 | 0.10 | 27.2 | 29.1 | 5.56 |
| Careless | 1.76 | 0.00 / 0.00 / 0.01 / 0.02 / 0.59 / 1.14 | 0.13 | 10.8 | 2.3 | 4.20 |
| Greedy-optimal* | 0.00 | 0.00 / 0.00 / 0.00 / 0.00 / 0.00 / 0.00 | 0.00 | 25.7 | 18.4 | 5.98 |

- **Imperfect careful and the urgent commission:** it accepts in 65% of runs and meets it in 47%. It misses her
  deadline evening in 26% and never drops the creature's illness care.
- **S above 30 on ≥ 2 days of week 5:** 63% (target ≥ 60%, relaxed from 3 days; the old 3-day measure is 52%,
  round 6: 48%). Median S is 33–35 on days 30–32 and falls to 22 on day 33.
- **Always taking the commission** costs imperfect careful 11.6 points of best (limit now 15; round 6: 13.1).
  Book-heavy *gains* (48% → 61%), because the money keeps it out of the poor tier.
- **Tense evenings** are rare for careful players (0.30 per run for imperfect careful, all in weeks 5–6). Only 0.06
  relationship weeks per run are lost to them.

## 7. Moving in together (§3.9)

Day 40: the option is open when the relationship goal is still met and cash ≥ $1,000 + $750. Moving in costs $1,000 that day. Every value-based policy moves in when it can; careless decides at random (70%). "Finances lost after moving" = share of the runs that moved in whose money goal still failed on day 42 (end value below the bar after two more days of costs). Cash on day 40 is measured in the morning, after the day's payments.

| Policy | Option open | Moved in | Moved in, of good-or-better runs (target 40-60%) | Finances lost after moving | Cash on day 40 (p10 / median / p90) |
|---|---|---|---|---|---|
| Imperfect careful | 36% | 36% | 43% | 1% | 787 / 1,616 / 2,301 |
| Ideal careful | 41% | 41% | 43% | 0% | 850 / 1,629 / 2,298 |
| Book-heavy | 1% | 1% | 1% | 0% | 90 / 526 / 1,134 |
| Grinder | 0% | 0% | - | - | 514 / 1,887 / 3,413 |
| Careless | 0% | 0% | - | - | -1 / 102 / 697 |
| Greedy-optimal* | 0% | 0% | - | - | 1,082 / 2,457 / 3,779 |
| Imperfect careful (story forced) | 37% | 37% | 44% | 1% | 826 / 1,638 / 2,312 |
| Ideal careful (story forced) | 44% | 44% | 45% | 0% | 898 / 1,664 / 2,314 |
| Book-heavy (story forced) | 1% | 1% | 2% | 5% | 90 / 544 / 1,179 |
| Grinder (story forced) | 0% | 0% | - | - | 494 / 1,877 / 3,394 |
| Careless (story forced) | 0% | 0% | - | - | -0 / 102 / 705 |
| Greedy-optimal* (story forced) | 0% | 0% | - | - | 1,230 / 2,661 / 3,985 |

### Client C's urgent commission: declinable → always taken (the trade-off, §10.5)

v0.7: C pays the commission within 5 days of delivery (day 37 for a day-32 delivery), before the day-40 decision. Target (v0.8): always taking it costs imperfect careful's best ending ≤ 15 points (result: 11.6) and raises its moving-in share by ≥ 5 points (result: +4.6).

| Policy | Moved in | Moved in, of good-or-better | Cash on day 40 (median) | Best |
|---|---|---|---|---|
| Imperfect careful | 36% → 40% | 43% → 47% | 1,616 → 1,669 | 41% → 30% |
| Ideal careful | 41% → 46% | 43% → 48% | 1,629 → 1,686 | 59% → 46% |
| Book-heavy | 1% → 1% | 1% → 2% | 526 → 629 | 48% → 61% |
| Grinder | 0% → 0% | - → - | 1,887 → 1,965 | 0% → 0% |
| Careless | 0% → 0% | - → - | 102 → 102 | 0% → 0% |

- **The option opens in 36% of imperfect careful's runs;** 43% of its good-or-better runs move in (target 40–60%).
- **Always taking the commission** lifts imperfect careful's day-40 cash by about $50 (median). Its move-in share
  rises from 43% to 47% (+4.6 points, target ≥ 5; round 6: +5.0).
- Book-heavy almost never moves in (1%), as the spec expects.

## 8. Money, stress, time: summary per policy

Means or shares over runs unless marked median. "End value" = cash + 0.9 × receivables − debts.

### With effects, story job declinable (main)

| Policy | Parents' ending (day, median) | via loan / floor | Crisis | Loan taken (repaid on time) | Lowest cash (median) | Low in d28-35 | End value median (p10 / p90) | Money good / okay / poor | Average T | Rel. weeks missed | Pet deficit days (weighted) | Book milestones | Book hours | Effects held (picked + bought) | Paid hours | Jobs done | Jobs late | Story job taken |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 0% (42) | 0% / 0% | 31% | 1% (38%) | 271 | 63% | 1,919 (1,252 / 2,687) | 99% / 1% / 1% | 32 | 0.8 | 1.7 | 2.37 | 52 | 7.1 + 3.4 | 199 | 17.7 | 0.4 | 90% |
| Ideal careful | 0% (-) | 0% / 0% | 29% | 1% (53%) | 305 | 62% | 1,868 (1,252 / 2,601) | 99% / 0% / 0% | 30 | 0.3 | 0.0 | 2.60 | 55 | 7.3 + 3.4 | 191 | 18.0 | 0.3 | 91% |
| Book-heavy | 4% (41) | 0% / 4% | 84% | 21% (20%) | -375 | 94% | 781 (110 / 1,400) | 51% / 32% / 13% | 29 | 0.0 | 0.0 | 3.00 | 58 | 7.4 + 3.0 | 128 | 14.8 | 0.2 | 93% |
| Grinder | 2% (39) | 0% / 2% | 25% | 6% (37%) | 190 | 28% | 2,464 (991 / 4,076) | 92% / 5% / 2% | 80 | 5.6 | 18.4 | 0.00 | 0 | 3.2 + 6.0 | 340 | 20.6 | 1.7 | 96% |
| Careless | 65% (38) | 0% / 65% | 90% | 83% (5%) | -652 | 40% | -417 (-1,032 / 451) | 6% / 13% / 16% | 51 | 4.2 | 18.6 | 0.07 | 16 | 5.6 + 1.9 | 152 | 12.0 | 6.9 | 69% |
| Greedy-optimal* | 1% (38) | 0% / 1% | 17% | 3% (63%) | 304 | 22% | 3,158 (1,785 / 4,424) | 98% / 1% / 0% | 76 | 6.0 | 45.9 | 0.00 | 0 | 4.3 + 3.0 | 336 | 22.0 | 2.3 | 59% |

### With effects, story job always taken

| Policy | Parents' ending (day, median) | via loan / floor | Crisis | Loan taken (repaid on time) | Lowest cash (median) | Low in d28-35 | End value median (p10 / p90) | Money good / okay / poor | Average T | Rel. weeks missed | Pet deficit days (weighted) | Book milestones | Book hours | Effects held (picked + bought) | Paid hours | Jobs done | Jobs late | Story job taken |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 0% (42) | 0% / 0% | 31% | 1% (37%) | 257 | 67% | 1,917 (1,255 / 2,698) | 99% / 1% / 1% | 32 | 0.8 | 1.9 | 2.29 | 51 | 7.0 + 3.4 | 201 | 17.6 | 0.5 | 100% |
| Ideal careful | 0% (-) | 0% / 0% | 28% | 1% (47%) | 301 | 64% | 1,872 (1,265 / 2,604) | 99% / 0% / 0% | 30 | 0.3 | 0.0 | 2.53 | 54 | 7.2 + 3.4 | 193 | 17.9 | 0.3 | 100% |
| Book-heavy | 4% (41) | 0% / 4% | 84% | 20% (19%) | -380 | 97% | 802 (133 / 1,443) | 53% / 31% / 12% | 29 | 0.0 | 0.0 | 3.00 | 58 | 7.4 + 3.0 | 130 | 14.7 | 0.2 | 100% |
| Grinder | 2% (39) | 0% / 2% | 26% | 6% (35%) | 188 | 29% | 2,439 (991 / 4,045) | 91% / 5% / 2% | 81 | 5.6 | 18.4 | 0.00 | 0 | 3.2 + 6.0 | 340 | 20.5 | 1.7 | 100% |
| Careless | 64% (38) | 0% / 64% | 91% | 83% (5%) | -643 | 47% | -423 (-1,007 / 455) | 5% / 13% / 17% | 52 | 4.2 | 18.6 | 0.07 | 16 | 5.6 + 1.9 | 153 | 11.7 | 6.9 | 100% |
| Greedy-optimal* | 1% (30) | 0% / 1% | 17% | 2% (61%) | 303 | 24% | 3,377 (1,959 / 4,611) | 98% / 0% / 0% | 75 | 6.0 | 45.9 | 0.00 | 0 | 4.2 + 3.0 | 340 | 22.2 | 2.4 | 100% |

### No effects (control), story job declinable

| Policy | Parents' ending (day, median) | via loan / floor | Crisis | Loan taken (repaid on time) | Lowest cash (median) | Low in d28-35 | End value median (p10 / p90) | Money good / okay / poor | Average T | Rel. weeks missed | Pet deficit days (weighted) | Book milestones | Book hours | Effects held (picked + bought) | Paid hours | Jobs done | Jobs late | Story job taken |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 0% (42) | 0% / 0% | 30% | 2% (18%) | 290 | 74% | 1,673 (1,027 / 2,357) | 96% / 3% / 1% | 37 | 1.0 | 2.0 | 1.96 | 46 | 0.0 + 0.0 | 204 | 15.6 | 1.1 | 88% |
| Ideal careful | 0% (42) | 0% / 0% | 28% | 2% (24%) | 320 | 75% | 1,693 (1,075 / 2,326) | 97% / 2% / 1% | 34 | 0.3 | 0.0 | 2.27 | 51 | 0.0 + 0.0 | 195 | 15.9 | 0.9 | 89% |
| Book-heavy | 6% (41) | 0% / 6% | 85% | 26% (14%) | -353 | 94% | 647 (14 / 1,232) | 40% / 38% / 17% | 33 | 0.2 | 0.0 | 3.00 | 59 | 0.0 + 0.0 | 131 | 13.5 | 1.0 | 93% |
| Grinder | 1% (41) | 0% / 1% | 18% | 4% (29%) | 568 | 45% | 1,771 (820 / 2,692) | 90% / 6% / 3% | 84 | 5.5 | 18.5 | 0.00 | 0 | 0.0 + 0.0 | 345 | 16.6 | 2.5 | 91% |
| Careless | 71% (38) | 0% / 70% | 96% | 90% (4%) | -634 | 37% | -459 (-924 / 171) | 0% / 11% / 17% | 52 | 4.2 | 17.6 | 0.04 | 15 | 0.0 + 0.0 | 152 | 11.5 | 6.6 | 69% |
| Greedy-optimal* | 0% (39) | 0% / 0% | 8% | 1% (56%) | 656 | 23% | 3,068 (1,972 / 4,043) | 99% / 1% / 0% | 73 | 6.0 | 46.0 | 0.00 | 0 | 0.0 + 0.0 | 356 | 20.5 | 2.9 | 57% |

### No effects (control), story job always taken

| Policy | Parents' ending (day, median) | via loan / floor | Crisis | Loan taken (repaid on time) | Lowest cash (median) | Low in d28-35 | End value median (p10 / p90) | Money good / okay / poor | Average T | Rel. weeks missed | Pet deficit days (weighted) | Book milestones | Book hours | Effects held (picked + bought) | Paid hours | Jobs done | Jobs late | Story job taken |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 0% (42) | 0% / 0% | 31% | 2% (16%) | 278 | 79% | 1,686 (1,028 / 2,355) | 96% / 3% / 1% | 38 | 1.1 | 2.3 | 1.86 | 45 | 0.0 + 0.0 | 207 | 15.6 | 1.2 | 100% |
| Ideal careful | 0% (42) | 0% / 0% | 28% | 1% (28%) | 326 | 78% | 1,707 (1,091 / 2,334) | 97% / 2% / 1% | 35 | 0.4 | 0.0 | 2.16 | 49 | 0.0 + 0.0 | 198 | 15.8 | 1.0 | 100% |
| Book-heavy | 5% (41) | 0% / 5% | 85% | 24% (13%) | -354 | 98% | 677 (31 / 1,284) | 42% / 37% / 16% | 33 | 0.2 | 0.0 | 3.00 | 59 | 0.0 + 0.0 | 133 | 13.5 | 1.1 | 100% |
| Grinder | 1% (40) | 0% / 1% | 19% | 4% (24%) | 554 | 47% | 1,759 (792 / 2,685) | 90% / 7% / 3% | 84 | 5.5 | 18.5 | 0.00 | 0 | 0.0 + 0.0 | 345 | 16.4 | 2.5 | 100% |
| Careless | 70% (38) | 0% / 70% | 96% | 90% (4%) | -623 | 44% | -455 (-893 / 165) | 0% / 11% / 19% | 53 | 4.2 | 17.6 | 0.04 | 15 | 0.0 + 0.0 | 153 | 11.2 | 6.5 | 100% |
| Greedy-optimal* | 0% (41) | 0% / 0% | 8% | 1% (44%) | 647 | 27% | 3,070 (2,007 / 4,042) | 99% / 0% / 0% | 72 | 6.0 | 46.0 | 0.00 | 0 | 0.0 + 0.0 | 359 | 20.3 | 3.4 | 100% |

### With effects, story job declinable, client C's urgent commission always taken (main policy table)

| Policy | Best | Good | Mixed | Hard | Parents | Good or better | Goal: pet | Goal: relationship | Goal: book | Goal: stress | Goal: finances | Most missed goal (share of all runs) | Book near-finished |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 30% | 48% | 14% | 9% | 0% | 77% | 90% | 87% | 31% | 89% | 99% | book (69%) | 37% |
| Ideal careful | 46% | 50% | 4% | 1% | 0% | 95% | 100% | 99% | 46% | 96% | 99% | book (54%) | 39% |
| Book-heavy | 61% | 0% | 36% | 1% | 2% | 61% | 100% | 99% | 100% | 85% | 64% | finances (34%) | 0% |
| Grinder | 0% | 0% | 0% | 99% | 1% | 0% | 0% | 0% | 0% | 0% | 93% | book (99%) | 0% |
| Careless | 0% | 0% | 0% | 36% | 64% | 0% | 0% | 0% | 0% | 0% | 6% | book (36%) | 0% |
| Greedy-optimal* | 0% | 0% | 0% | 99% | 1% | 0% | 0% | 0% | 0% | 0% | 98% | book (99%) | 0% |

| Policy | Money: good | Money: okay | Money: poor | Money: parents | Parents or poor | Loan taken | Loan after day 35 | Loan open on day 42 |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 99% | 0% | 0% | 0% | 0% | 1% | 1% | 0% |
| Ideal careful | 99% | 0% | 0% | 0% | 0% | 1% | 1% | 0% |
| Book-heavy | 64% | 26% | 7% | 2% | 9% | 14% | 13% | 7% |
| Grinder | 93% | 4% | 2% | 1% | 3% | 5% | 4% | 2% |
| Careless | 6% | 13% | 17% | 64% | 81% | 83% | 76% | 17% |
| Greedy-optimal* | 98% | 1% | 0% | 1% | 2% | 3% | 1% | 0% |

### Feedback: the longest gap without a job payment (with effects)

v0.5 measure (§10.4): per run, the longest gap in days between job payments (the day-1 job and deposits included, pre-move invoices excluded), counting from day 1 and up to day 42. Target: imperfect careful ≤ 10 days in ≥ 80% of runs; the others are reported. Round 3's weekly measure is kept on the right for comparison.

| Policy | Median days delivery→payment | Longest gap (median) | Longest gap (p90) | Gap ≤ 10 days | Job payments wk1 | wk2 | wk3 | wk4 | wk5 | wk6 | Job payment every week (round-3 measure) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 7 | 8 | 12 | 81% | 1.8 | 2.2 | 2.3 | 2.6 | 3.7 | 3.2 | 77% |
| Ideal careful | 7 | 8 | 12 | 82% | 1.8 | 2.3 | 2.3 | 2.7 | 3.7 | 3.3 | 77% |
| Book-heavy | 6 | 9 | 15 | 65% | 1.6 | 1.5 | 1.5 | 2.1 | 3.6 | 3.3 | 58% |
| Grinder | 7 | 7 | 11 | 88% | 2.2 | 3.6 | 3.6 | 3.1 | 3.5 | 2.5 | 81% |
| Careless | 7 | 9 | 13 | 73% | 1.5 | 1.9 | 2.5 | 2.3 | 2.4 | 1.7 | 56% |
| Imperfect careful (story forced) | 7 | 8 | 12 | 79% | 1.8 | 2.2 | 2.2 | 2.6 | 3.7 | 3.2 | 75% |
| Ideal careful (story forced) | 7 | 8 | 12 | 80% | 1.8 | 2.2 | 2.2 | 2.6 | 3.8 | 3.3 | 75% |
| Book-heavy (story forced) | 6 | 9 | 15 | 63% | 1.6 | 1.5 | 1.5 | 2.1 | 3.6 | 3.3 | 56% |
| Grinder (story forced) | 7 | 7 | 11 | 88% | 2.2 | 3.6 | 3.6 | 3.0 | 3.5 | 2.5 | 81% |
| Careless (story forced) | 7 | 9 | 13 | 73% | 1.5 | 1.9 | 2.5 | 2.2 | 2.3 | 1.6 | 55% |

Imperfect careful's longest gap without a job payment is ≤ 10 days in 81% of runs (target ≥ 80%; 79% with the story
job always taken). The median gap is 8 days.

## 9. Acceptance targets (§10.5)

Main variant (with effects, story job declinable): **47 of 51 met.** The right-hand columns repeat the check with the story job always taken.

| Policy | Target | Result (declinable) | Met | Result (always taken) | Met |
|---|---|---|---|---|---|
| Imperfect careful | Finishes book ~40-50% | 44.5% | yes | 38.6% | **no** |
| Imperfect careful | Best ~35-45% | 41.2% | yes | 36.0% | yes |
| Imperfect careful | Good or better ~70-80% | 78.5% | yes | 76.6% | yes |
| Imperfect careful | Parents' ending <= 8% | 0.1% | yes | 0.1% | yes |
| Imperfect careful | Moves in together in 40-60% of its good-or-better runs | 42.6% | yes | 44.1% | yes |
| Ideal careful | Parents' ending <= 2% | 0.0% | yes | 0.0% | yes |
| Book-heavy | Finishes book >= 95% | 100.0% | yes | 100.0% | yes |
| Book-heavy | Best ~45-55% | 48.3% | yes | 50.0% | yes |
| Book-heavy | Good or better = best (good ending <= 2%) | 0.0% | yes | 0.0% | yes |
| Book-heavy | Parents' ending or poor finances 15-30% | 17.1% | yes | 16.0% | yes |
| Grinder | Finishes book ~0% (<= 2%) | 0.0% | yes | 0.0% | yes |
| Grinder | Best 0% | 0.0% | yes | 0.0% | yes |
| Grinder | Good or better <= 10% | 0.0% | yes | 0.0% | yes |
| Grinder | Parents' ending <= 5% | 1.6% | yes | 1.6% | yes |
| Careless | Finishes book ~0-5% | 0.0% | yes | 0.0% | yes |
| Careless | Best ~0% (<= 2%) | 0.0% | yes | 0.0% | yes |
| Careless | Good or better <= 10% | 0.0% | yes | 0.0% | yes |
| Careless | Parents' ending or poor finances >= 60% | 81.2% | yes | 81.2% | yes |
| Greedy-optimal* | Best 0% | 0.0% | yes | 0.0% | yes |
| Greedy-optimal* | Good or better 0% | 0.0% | yes | 0.0% | yes |
| Imperfect careful | L arc: median L on day 14 25-32 (holding at the floor) | 25.0 | yes | 25.0 | yes |
| Imperfect careful | L arc: median L on day 21 18-28 (the good day) | 22.0 | yes | 22.0 | yes |
| Imperfect careful | L arc: median peak T in days 29-35 55-75 | 73.8 | yes | 74.2 | yes |
| Imperfect careful | L arc: median L on day 42 12-28 | 14.5 | yes | 14.3 | yes |
| Imperfect careful | Average T over the run 28-40 | 31.5 | yes | 31.8 | yes |
| Imperfect careful | S above 30 on >= 2 days of week 5 in >= 60% of runs | 63.4% | yes | 65.0% | yes |
| Imperfect careful | Misses the stress goal in 10-15% of runs | 9.7% | **no** | 9.4% | **no** |
| Imperfect careful | Tense evenings 0.3-1.5 per run | 0.30 | **no** | 0.32 | yes |
| Ideal careful | Meets the stress goal in >= 90% of runs | 95.9% | yes | 96.1% | yes |
| Ideal careful | Median peak T in days 29-35 50-75 | 72.8 | yes | 73.0 | yes |
| Book-heavy | Meets the stress goal in >= 60% of runs | 80.4% | yes | 80.7% | yes |
| Grinder | Average T 60-85 | 80.4 | yes | 80.5 | yes |
| Grinder | L >= 40 on day 42 in >= 80% of runs | 99.9% | yes | 99.9% | yes |
| Grinder | Fails the stress goal in >= 80% of runs | 100.0% | yes | 100.0% | yes |
| Grinder | Median days at T = 100 <= 16 | 15 days | yes | 15 days | yes |
| Imperfect careful | Support: "she notices" fires in 50-75% of runs | 77.4% | **no** | 78.4% | **no** |
| Imperfect careful, support off | Support off: good or better in >= 45% of runs | 59.8% | yes | - | - |
| Imperfect careful | Trap check: L >= 40 entered before day 36, >= 25% recover within 7 days (best rescue or the early-warning response) | plain 90%, best rescue 91% | yes | - | - |
| Imperfect careful | Lowest cash in days 28-35 in >= 60% of runs | 63.3% | yes | 67.0% | yes |
| Imperfect careful | Holds 7-9 picked effects at the end (shop items separate) | 7.1 picked (+ 3.4 bought) | yes | 7.0 picked (+ 3.4 bought) | **no** |
| Effects | No single offered effect in > 70% of top-decile runs (value-based policies) | highest: boundaries for book_heavy, 63% | yes | highest: boundaries for book_heavy, 64% | yes |
| Imperfect careful | CAT tool picked 40-60% of the time when offered | 49% | yes | 49% | yes |
| Effects | No dead effects | none | yes | none | yes |
| Effects | Every shop item bought by a value-based policy in >= 10% of runs | all | yes | all | yes |
| Imperfect careful | Effect boost: average +5-12% | +6.5% | yes | +6.4% | yes |
| Imperfect careful | Effect boost: last 5 workdays +7-15% | +7.0% | yes | +7.0% | yes |
| Imperfect careful | Feedback: longest gap without a job payment <= 10 days in >= 80% of runs | 81% | yes | 79% | **no** |
| Imperfect careful | Story job accepted in >= 70% of runs (declinable) | 90% | yes | 100% | yes |
| Imperfect careful | Accepts client C's urgent commission in 50-80% of runs | 65% | yes | 65% | yes |
| Imperfect careful | Urgent commission always taken costs best <= 15 points | 11.6 points | yes | - | - |
| Imperfect careful | Urgent commission always taken raises the moving-in share (of good+) by >= 5 points | +4.6 points | **no** | - | - |

**47 of 51 met** (round 6: 43 of 49 under the v0.7 targets). Misses:
- the stress goal missed in 9.7% of runs (10–15%);
- tense evenings 0.2975 per run (≥ 0.3);
- "she notices" 77% (≤ 75%);
- the urgent commission's moving-in gain +4.6 points (≥ 5).
§18.2 says why each is acceptable or what it would take. The overlay (§16) closes the first three.

## 10. Cash charts

![Cash over time](charts/cash_over_time_round7.png)

![Day of lowest cash](charts/lowest_cash_day_round7.png)

## 11. Effects

Pick rates and holds are over offers each policy saw. L reliefs are valued only above the floor (§8.5). v0.8's S
reliefs (brunch −3 S that day; the nook −2 S on days with ≥ 1 h leisure) count in full.

### Offers by source, skips and effects held (per run, mean)

| Policy | Weekly | Work milestone | Book milestone | Shop buys | Skip rate | Skip rate: weekly / work / book | Held at end: picked + bought | Effect boost avg / last 5 workdays |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 5.0 | 1.02 | 2.37 | 3.40 | 16% | 11% / 20% / 23% | 7.1 + 3.4 | +6.5% / +7.0% |
| Ideal careful | 5.0 | 1.04 | 2.60 | 3.37 | 16% | 11% / 19% / 24% | 7.3 + 3.4 | +6.5% / +6.7% |
| Book-heavy | 5.0 | 0.88 | 3.00 | 3.00 | 17% | 18% / 48% / 5% | 7.4 + 3.0 | +1.6% / -0.3% |
| Grinder | 5.0 | 1.27 | 0.00 | 6.00 | 49% | 48% / 53% / - | 3.2 + 6.0 | +14.5% / +17.3% |
| Careless | 5.0 | 0.55 | 0.07 | 1.89 | 0% | 0% / 0% / 0% | 5.6 + 1.9 | +4.4% / +8.2% |
| Greedy-optimal* | 5.0 | 1.34 | 0.00 | 3.00 | 32% | 31% / 36% / - | 4.3 + 3.0 | +15.3% / +20.3% |

Targets: imperfect careful holds 7–9 **picked** effects (§8.1, v0.7: shop items counted separately); its boost is +5–12% on average and +7–15% in the last 5 workdays (§8.2). "Effect boost" = the effects' multiplier on pay per paid hour (efficiency × throughput × rate effects), averaged over the hours worked. Careless never skips (it picks at random).

### Offered effects: pick rate when offered, and share of runs holding each

Left block: pick rate when the effect is one of the three offered. Right block: share of all runs holding it at the end / share of top-decile runs (by end value) that picked it from an offer.

| Effect | Category | pick: Imperfect careful | pick: Ideal careful | pick: Book-heavy | pick: Grinder | pick: Careless | pick: Greedy-optimal* | held all / top10: Imperfect careful | held all / top10: Ideal careful | held all / top10: Book-heavy | held all / top10: Grinder | held all / top10: Careless | held all / top10: Greedy-optimal* |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| deep_focus | efficiency 📖 | 29% | 26% | 45% | 44% | 33% | 57% | 20% / 21% | 19% / 22% | 32% / 32% | 23% / 23% | 16% / 16% | 29% / 30% |
| context_switcher | efficiency | 34% | 36% | 22% | 42% | 34% | 18% | 22% / 18% | 25% / 26% | 17% / 18% | 20% / 24% | 16% / 14% | 10% / 10% |
| morning_person | efficiency | 59% | 58% | 32% | 76% | 32% | 55% | 37% / 35% | 37% / 41% | 24% / 28% | 36% / 44% | 15% / 16% | 28% / 32% |
| night_owl | efficiency | 0% | 0% | 0% | 0% | 31% | 42% | 0% / 0% | 0% / 0% | 0% / 1% | 0% / 0% | 14% / 12% | 21% / 21% |
| pomodoro | efficiency | 79% | 78% | 43% | 0% | 32% | 0% | 46% / 41% | 48% / 46% | 30% / 32% | 0% / 0% | 14% / 15% | 0% / 0% |
| sunday_planning | efficiency | 26% | 23% | 8% | 75% | 33% | 69% | 17% / 16% | 16% / 16% | 6% / 8% | 35% / 39% | 16% / 20% | 34% / 32% |
| cat_tool | throughput | 49% | 48% | 0% | 97% | 35% | 97% | 32% / 35% | 32% / 36% | 0% / 0% | 42% / 42% | 16% / 12% | 42% / 38% |
| termbase | throughput | 3% | 3% | 0% | 37% | 33% | 40% | 2% / 3% | 2% / 2% | 0% / 0% | 18% / 12% | 15% / 12% | 20% / 19% |
| pe_veteran | throughput 📖 | 4% | 4% | 0% | 28% | 33% | 26% | 3% / 1% | 3% / 2% | 0% / 0% | 14% / 12% | 16% / 10% | 15% / 14% |
| direct_network | rate | 12% | 13% | 23% | 37% | 32% | 49% | 12% / 4% | 13% / 6% | 24% / 10% | 23% / 12% | 19% / 18% | 31% / 18% |
| specialist_niche | rate | 54% | 53% | 31% | 87% | 33% | 84% | 44% / 49% | 44% / 51% | 29% / 32% | 50% / 52% | 21% / 21% | 47% / 48% |
| rush_specialist | rate | 8% | 10% | 9% | 80% | 34% | 82% | 9% / 4% | 11% / 4% | 10% / 3% | 45% / 36% | 20% / 20% | 47% / 54% |
| loyal_client | rate | 9% | 10% | 17% | 19% | 34% | 26% | 9% / 1% | 10% / 4% | 18% / 6% | 13% / 7% | 20% / 15% | 17% / 10% |
| fast_invoicer | cash_flow | 40% | 39% | 58% | 0% | 33% | 0% | 35% / 24% | 35% / 23% | 52% / 42% | 0% / 0% | 20% / 17% | 0% / 0% |
| invoice_reminders | cash_flow | 19% | 19% | 15% | 0% | 33% | 0% | 18% / 18% | 18% / 15% | 16% / 10% | 0% / 0% | 20% / 20% | 0% / 0% |
| deposit_terms | cash_flow | 34% | 35% | 56% | 0% | 35% | 0% | 28% / 22% | 30% / 22% | 45% / 46% | 0% / 0% | 20% / 70% | 0% / 0% |
| side_class | cash_flow | 50% | 49% | 33% | 0% | 33% | 84% | 42% / 46% | 42% / 52% | 30% / 36% | 0% / 0% | 20% / 24% | 48% / 44% |
| frugal_cooking | cash_flow | 50% | 51% | 60% | 0% | 32% | 71% | 40% / 40% | 42% / 42% | 49% / 51% | 0% / 0% | 20% / 30% | 42% / 42% |
| morning_pages | stress | 46% | 44% | 80% | 0% | 33% | 0% | 39% / 37% | 39% / 32% | 60% / 60% | 0% / 0% | 19% / 18% | 0% / 0% |
| long_walk | stress | 3% | 3% | 24% | 0% | 33% | 0% | 3% / 4% | 3% / 4% | 23% / 20% | 0% / 0% | 20% / 18% | 0% / 0% |
| boundaries | stress | 23% | 23% | 90% | 0% | 33% | 0% | 22% / 18% | 23% / 14% | 67% / 63% | 0% / 0% | 20% / 18% | 0% / 0% |
| shared_calendar | her | 12% | 12% | 0% | 0% | 35% | 0% | 12% / 12% | 13% / 14% | 0% / 0% | 0% / 0% | 21% / 18% | 0% / 0% |
| sunday_brunch | her | 20% | 22% | 31% | 0% | 35% | 0% | 19% / 16% | 21% / 22% | 30% / 34% | 0% / 0% | 21% / 16% | 0% / 0% |
| quiet_company | her 📖 | 15% | 14% | 0% | 0% | 34% | 0% | 15% / 13% | 14% / 14% | 0% / 0% | 0% / 0% | 20% / 16% | 0% / 0% |
| evening_walks | her | 18% | 19% | 4% | 0% | 33% | 0% | 17% / 18% | 18% / 18% | 5% / 6% | 0% / 0% | 20% / 14% | 0% / 0% |
| walk_routine | pet | 71% | 71% | 84% | 0% | 36% | 0% | 52% / 59% | 53% / 49% | 62% / 60% | 0% / 0% | 21% / 17% | 0% / 0% |
| reading_aloud | pet 📖 | 64% | 64% | 36% | 0% | 32% | 0% | 50% / 46% | 52% / 50% | 31% / 28% | 0% / 0% | 20% / 26% | 0% / 0% |
| neighbor_sitter | pet | 16% | 16% | 12% | 0% | 35% | 0% | 15% / 19% | 16% / 17% | 12% / 7% | 0% / 0% | 21% / 22% | 0% / 0% |
| margin_notes | book 📖 | 2% | 2% | 28% | 0% | 33% | 0% | 2% / 0% | 2% / 0% | 25% / 25% | 0% / 0% | 20% / 17% | 0% / 0% |
| writing_group | book 📖 | 59% | 57% | 56% | 0% | 34% | 0% | 46% / 47% | 46% / 48% | 42% / 42% | 0% / 0% | 20% / 18% | 0% / 0% |

### Shop items: share of runs that bought each

Value-based policies buy when the item's estimated value exceeds its price (§8.5), keeping a cash reserve. Careless buys at random.

| Item | Category | Price | Imperfect careful | Ideal careful | Book-heavy | Grinder | Careless | Greedy-optimal* |
|---|---|---|---|---|---|---|---|---|
| coworking | efficiency | $0 + $60/wk | 0% | 0% | 0% | 100% | 33% | 100% |
| headphones | efficiency | $120 | 100% | 100% | 100% | 100% | 31% | 100% |
| second_monitor | throughput | $180 | 40% | 37% | 0% | 100% | 30% | 100% |
| reading_nook | stress | $100 | 100% | 100% | 100% | 100% | 32% | 0% |
| puppy_class | pet | $60 | 100% | 100% | 100% | 100% | 32% | 0% |
| sturdy_toys | pet | $40 | 0% | 0% | 0% | 100% | 30% | 0% |

**Dead effects** (held by no run of any policy, or picked < 10% of the time when offered by every value-based policy): none.

**Shop items no value-based policy buys in ≥ 10% of runs:** none.

### The L-relieving effects: round 6 → round 7 (§8.4)

Pick rate when offered (reading nook: share of runs that bought it) and skip rate. v0.8: Sunday brunch also gives −3 S that day; the reading nook costs $100 (was $150) and also gives −2 S on days with ≥ 1 h of leisure. L reliefs are still valued only above the floor (§8.5); the S reliefs count in full.

| Policy | morning_pages pick | long_walk pick | sunday_brunch pick | reading_nook bought | Skip rate |
|---|---|---|---|---|---|
| Imperfect careful | 45% → 46% | 3% → 3% | 9% → 20% | 0% → 100% | 16% → 16% |
| Ideal careful | 44% → 44% | 3% → 3% | 9% → 22% | 0% → 100% | 17% → 16% |
| Book-heavy | 77% → 80% | 23% → 24% | 5% → 31% | 1% → 100% | 18% → 17% |
| Grinder | 0% → 0% | 0% → 0% | 0% → 0% | 0% → 100% | 49% → 49% |
| Careless | 33% → 33% | 33% → 33% | 34% → 35% | 32% → 32% | 0% → 0% |

Share of the L relief the floor wasted, imperfect careful: morning_pages 20%, long_walk 35%, sunday_brunch -, reading_nook 29%, skip 1%.

### Synergies: share of runs holding both effects

| Policy | quiet_house | first_audience | steady_hands |
|---|---|---|---|
| Imperfect careful | 20% | 25% | 0% |
| Ideal careful | 19% | 26% | 0% |
| Book-heavy | 32% | 18% | 0% |
| Grinder | 23% | 0% | 2% |
| Careless | 5% | 3% | 3% |
| Greedy-optimal* | 29% | 0% | 2% |

### Cap hits: share of runs where a category's summed bonus went over its cap at least once

| Policy | efficiency (cap +40%) | throughput (cap +15%) | rate (cap +25%) | stress_relief (cap +30%) | book (cap +20%) |
|---|---|---|---|---|---|
| Imperfect careful | 0% | 1% | 0% | 67% | 0% |
| Ideal careful | 0% | 1% | 0% | 68% | 0% |
| Book-heavy | 0% | 0% | 0% | 74% | 1% |
| Grinder | 0% | 8% | 0% | 0% | 0% |
| Careless | 0% | 3% | 0% | 33% | 0% |
| Greedy-optimal* | 0% | 9% | 0% | 0% | 0% |

### Combos over-represented in the top decile (lift = share in top 10% / share overall)

| Policy | Top combos |
|---|---|
| Imperfect careful | neighbor_sitter+walk_routine (×1.69), neighbor_sitter+second_monitor (×1.51), evening_walks+second_monitor (×1.50) |
| Ideal careful | deep_focus+specialist_niche (×1.67), cat_tool+side_class (×1.63), cat_tool+evening_walks (×1.60) |
| Book-heavy | morning_person+side_class (×1.59), morning_person+sunday_brunch (×1.57), margin_notes+morning_person (×1.50) |
| Grinder | context_switcher+sunday_planning (×1.54), morning_person+sunday_planning (×1.43), morning_person+specialist_niche (×1.34) |
| Careless | deposit_terms+sturdy_toys (×3.95), deposit_terms+puppy_class (×3.50), deposit_terms+reading_nook (×3.41) |
| Greedy-optimal* | deep_focus+morning_person (×1.40), morning_person+rush_specialist (×1.38), morning_person+sunday_planning (×1.30) |

- **Picked effects 7.1** (target 7–9, at the lower edge) plus 3.4 shop items.
- **The reading nook is now a sure buy:** 100% of value-based runs (round 6: 0%). At $100 for −2 S on most days it
  pays for itself; like the headphones and the puppy class, it is no longer a choice.
- **Sunday brunch** is picked 20–31% (round 6: 5–9%). The long walk stays rare (3%; 24% for book-heavy) but isn't dead.
- The stress-relief cap (+30%) is hit in 67% of imperfect careful's runs.
- The boundaries effect is the most concentrated (63% of book-heavy's top decile, limit 70%).

## 12. Regular clients, the story job and imperfect careful's slips

Jobs accepted per run from each regular client (B includes the day-1 job; A includes the story job).

| Policy | Client A jobs | Client B jobs | Client C jobs | Story job taken | Story job declined |
|---|---|---|---|---|---|
| Imperfect careful | 3.1 | 3.7 | 1.3 | 90% | 10% |
| Ideal careful | 3.0 | 4.0 | 1.3 | 91% | 9% |
| Book-heavy | 2.4 | 3.7 | 0.9 | 93% | 7% |
| Grinder | 3.7 | 3.5 | 1.5 | 96% | 4% |
| Careless | 3.4 | 3.6 | 2.1 | 69% | 31% |
| Greedy-optimal* | 3.3 | 5.7 | 2.8 | 59% | 41% |
| Imperfect careful (story forced) | 3.3 | 3.6 | 1.3 | 100% | 0% |
| Ideal careful (story forced) | 3.1 | 3.9 | 1.3 | 100% | 0% |
| Book-heavy (story forced) | 2.5 | 3.7 | 0.9 | 100% | 0% |
| Grinder (story forced) | 3.7 | 3.5 | 1.5 | 100% | 0% |
| Careless (story forced) | 3.9 | 3.6 | 2.1 | 100% | 0% |
| Greedy-optimal* (story forced) | 4.0 | 5.6 | 2.8 | 100% | 0% |

**Imperfect careful's slips per run (main variant):** 1.44 skipped evenings with her, 1.36 days with 0.5 h less pet care, 0.81 jobs accepted that didn't fit.

Client C gives imperfect careful 1.3 jobs per run, as in rounds 4–6. Slips per run:
- 1.44 skipped evenings with her;
- 1.36 short pet-care days;
- 0.81 jobs that didn't fit.

## 13. Failure and trap analysis (§10.7)

Main variant (with effects, story job declinable). Every player policy; greedy-optimal is left out.

### 13.1 Why parents' endings happen

Cut-off at day 36. The two extra columns re-run the same seeds with the support events, then the early warning,
switched off.

**Imperfect careful:** 1 parents' endings (0% of runs). First-crisis causes: rent day 100%. Median cash on the first 8 days from the first crisis: -621, 692, 1,488, 1,361, 1,266, 1,638, 1,593, -63.

| Most common chains (median days) | Share of parents' runs | Share of all runs |
|---|---|---|
| first crisis: rent day (d31) → rent_late (d31) → early_payment (d38) → borrow (d39) → parents: floor (d42) | 100% | 0% |

**Ideal careful:** no parents' endings.

**Book-heavy:** 84 parents' endings (4% of runs). First-crisis causes: rent day 92%, pet illness bill 4%, running costs, no income 4%, late payment 1%. Median cash on the first 8 days from the first crisis: -942, 427, 1,124, 1,079, 1,039, 1,030, 1,076, -503.

| Most common chains (median days) | Share of parents' runs | Share of all runs |
|---|---|---|
| first crisis: rent day (d31) → rent_late (d31) → early_payment (d38) → borrow (d38) → parents: floor (d41) | 92% | 4% |
| first crisis: pet illness bill (d30) → early_payment (d30) → rent_late (d31) → borrow (d31) → parents: floor (d39) | 4% | 0% |
| first crisis: running costs, no income (d34) → early_payment (d34) → borrow (d35) → parents: floor (d40) | 4% | 0% |
| first crisis: late payment (d32) → early_payment (d32) → borrow (d33) → parents: floor (d39) | 1% | 0% |

**Grinder:** 32 parents' endings (2% of runs). First-crisis causes: rent day 59%, running costs, no income 25%, pet illness bill 6%, late payment 6%, illness day 3%. Median cash on the first 8 days from the first crisis: -524, 483, 604, 560, 714, 715, 683, -359.

| Most common chains (median days) | Share of parents' runs | Share of all runs |
|---|---|---|
| first crisis: rent day (d31) → rent_late (d31) → early_payment (d38) → borrow (d38) → parents: floor (d39) | 53% | 1% |
| first crisis: running costs, no income (d5) → early_payment (d5) → rent_late (d31) → borrow (d38) → parents: floor (d38) | 16% | 0% |
| first crisis: running costs, no income (d5) → early_payment (d5) → borrow (d32) → parents: floor (d40) | 9% | 0% |
| first crisis: pet illness bill (d30) → early_payment (d30) → rent_late (d31) → borrow (d32) → parents: floor (d38) | 6% | 0% |
| first crisis: rent day (d31) → rent_late (d31) → borrow (d38) → parents: floor (d40) | 6% | 0% |

**Careless:** 1299 parents' endings (65% of runs). First-crisis causes: rent day 88%, urgent commission late 6%, running costs, no income 2%, pet illness bill 2%, late payment 1%, illness day 1%. Median cash on the first 8 days from the first crisis: -614, 694, 885, 829, 772, 765, 745, -806.

| Most common chains (median days) | Share of parents' runs | Share of all runs |
|---|---|---|
| first crisis: rent day (d31) → rent_late (d31) → early_payment (d38) → borrow (d38) → parents: floor (d38) | 60% | 39% |
| first crisis: rent day (d31) → rent_late (d31) → borrow (d38) → parents: floor (d38) | 27% | 17% |
| first crisis: urgent commission late (d33) → early_payment (d33) → borrow (d36) → parents: floor (d40) | 4% | 2% |
| first crisis: pet illness bill (d30) → early_payment (d30) → rent_late (d31) → borrow (d33) → parents: floor (d38) | 2% | 1% |
| first crisis: urgent commission late (d32) → borrow (d32) → parents: floor (d36) | 1% | 1% |

Parents' endings are book-heavy (4%), the grinder (2%) and careless (65%), plus one imperfect-careful run in 2,000.
For all of them the day-31 rent overdraws the account. The lifelines hold for about a week, and the floor comes on
day 38–41.

### 13.2 Where the game is hardest: the week each goal is lost for good

Share of all runs that lose each goal for good in each week. Lost for good: pet = the deficit day that takes the weighted count above 4; relationship = the second missed week, or a second missed week in a row (or the loan coming due unpaid); book = the day the remaining work no longer fits the policy's own book hours at base speed (or day 42); stress = the 7th day with T > 70, or the first day of the final stretch with L > 40 (or day 42 if only the day-36–42 average fails); finances = the parents' day, the day the debt still open on day 42 was taken, or the first day of the final stretch below the $750 money value.

**Imperfect careful.** Hardest days: day 35 (0.15 goals per run); day 42 (0.06 goals per run); day 34 (0.06 goals per run).

| Goal lost in | wk1 | wk2 | wk3 | wk4 | wk5 | wk6 | Total |
|---|---|---|---|---|---|---|---|
| pet | 0% | 1% | 2% | 1% | 1% | 4% | 8% |
| relationship | 0% | 0% | 0% | 1% | 8% | 3% | 13% |
| book | 0% | 3% | 12% | 5% | 26% | 10% | 56% |
| stress | 0% | 0% | 0% | 1% | 7% | 1% | 10% |
| finances | 0% | 0% | 0% | 0% | 0% | 1% | 1% |

**Ideal careful.** Hardest days: day 35 (0.06 goals per run); day 30 (0.04 goals per run); day 31 (0.04 goals per run).

| Goal lost in | wk1 | wk2 | wk3 | wk4 | wk5 | wk6 | Total |
|---|---|---|---|---|---|---|---|
| pet | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| relationship | 0% | 0% | 0% | 0% | 0% | 1% | 1% |
| book | 0% | 0% | 5% | 3% | 22% | 9% | 39% |
| stress | 0% | 0% | 0% | 0% | 3% | 1% | 4% |
| finances | 0% | 0% | 0% | 0% | 0% | 1% | 1% |

**Book-heavy.** Hardest days: day 31 (0.17 goals per run); day 42 (0.11 goals per run); day 41 (0.07 goals per run).

| Goal lost in | wk1 | wk2 | wk3 | wk4 | wk5 | wk6 | Total |
|---|---|---|---|---|---|---|---|
| pet | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| relationship | 0% | 0% | 0% | 0% | 0% | 1% | 1% |
| book | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| stress | 0% | 0% | 0% | 1% | 14% | 5% | 20% |
| finances | 0% | 0% | 0% | 0% | 18% | 30% | 49% |

**Grinder.** Hardest days: day 1 (1.00 goals per run); day 14 (0.82 goals per run); day 21 (0.31 goals per run).

| Goal lost in | wk1 | wk2 | wk3 | wk4 | wk5 | wk6 | Total |
|---|---|---|---|---|---|---|---|
| pet | 10% | 61% | 25% | 3% | 0% | 0% | 100% |
| relationship | 0% | 68% | 27% | 5% | 0% | 0% | 100% |
| book | 100% | 0% | 0% | 0% | 0% | 0% | 100% |
| stress | 5% | 40% | 22% | 22% | 11% | 0% | 100% |
| finances | 0% | 0% | 0% | 0% | 1% | 7% | 8% |

**Careless.** Hardest days: day 1 (1.00 goals per run); day 28 (0.53 goals per run); day 14 (0.45 goals per run).

| Goal lost in | wk1 | wk2 | wk3 | wk4 | wk5 | wk6 | Total |
|---|---|---|---|---|---|---|---|
| pet | 10% | 62% | 24% | 3% | 1% | 0% | 100% |
| relationship | 0% | 37% | 30% | 25% | 7% | 0% | 100% |
| book | 100% | 0% | 0% | 0% | 0% | 0% | 100% |
| stress | 0% | 3% | 6% | 81% | 9% | 0% | 100% |
| finances | 0% | 0% | 0% | 0% | 9% | 85% | 94% |

Day 35 is imperfect careful's hardest day (0.15 goals lost per run), at the week-5 relationship check and the stress
goal. Its book is lost in week 3 (12%) and week 5 (26%). Week 5 loses the most goals (book 26%,
relationship 8%, stress 7%).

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
| `high_T_high_L` | 29% | 29% | 30 | 92% / 58% | 94% / 59% | 92% / 58% | 92% / 57% | 93% / 60% | 91% / 57% | 76% / 32% | 92% / 56% | day_off |
| `broke_with_loan` | 1% | 0% | 40 | - / - | - | - | - | - | - | - | - | - |
| `tense_two_weeks` | 5% | 0% | 42 | - / - | - | - | - | - | - | - | - | - |
| `two_deadlines_behind` | 1% | 1% | 32 | 100% / 46% | - | - | - | - | - | - | - | - |
| `spiral` | 9% | 9% | 35 | 73% / 27% | 74% / 25% | 75% / 25% | 75% / 27% | 80% / 27% | 72% / 24% | 54% / 4% | 71% / 24% | her_evening |
| `long_high` | 52% | 51% | 30 | 90% / 68% | 91% / 68% | 91% / 67% | 90% / 68% | 91% / 70% | 90% / 68% | 45% / 44% | 90% / 67% | day_off |
| `rent_deferred` | 27% | 27% | 31 | 100% / 66% | 100% / 65% | 100% / 66% | 100% / 65% | 100% / 69% | 100% / 66% | 100% / 39% | 100% / 66% | skip_book |
| `cash_low` | 42% | 38% | 31 | 100% / 77% | 100% / 73% | 99% / 75% | 100% / 76% | 100% / 78% | 100% / 76% | 99% / 56% | 100% / 76% | early_payment |

**Ideal careful** (each cell: recovered within 7 days / good-or-better ending)

| State | Entered | Entered before d36 | Entry day (median) | No rescue | day off | decline jobs | early payment | her evening | skip book | Support off | Warning off | Best action |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `high_T_high_L` | 22% | 22% | 30 | 96% / 84% | 97% / 88% | 96% / 83% | 96% / 84% | 96% / 84% | 96% / 83% | 83% / 55% | 95% / 82% | day_off |
| `broke_with_loan` | 0% | 0% | 40 | - / - | - | - | - | - | - | - | - | - |
| `tense_two_weeks` | 3% | 0% | 42 | - / - | - | - | - | - | - | - | - | - |
| `two_deadlines_behind` | 0% | 0% | 31 | 100% / 100% | - | - | - | - | - | - | - | - |
| `spiral` | 4% | 4% | 35 | 84% / 41% | 83% / 40% | 82% / 40% | 83% / 41% | 93% / 39% | 83% / 39% | 68% / 11% | 80% / 36% | her_evening |
| `long_high` | 40% | 39% | 30 | 98% / 88% | 98% / 88% | 98% / 86% | 98% / 88% | 98% / 88% | 98% / 88% | 55% / 65% | 98% / 87% | skip_book |
| `rent_deferred` | 25% | 25% | 31 | 100% / 86% | 100% / 85% | 100% / 86% | 100% / 85% | 100% / 86% | 100% / 86% | 100% / 58% | 100% / 84% | skip_book |
| `cash_low` | 40% | 36% | 31 | 99% / 94% | 99% / 93% | 100% / 92% | 100% / 93% | 99% / 93% | 99% / 92% | 99% / 79% | 99% / 92% | early_payment |

**Book-heavy** (each cell: recovered within 7 days / good-or-better ending)

| State | Entered | Entered before d36 | Entry day (median) | No rescue | day off | decline jobs | early payment | her evening | skip book | Support off | Warning off | Best action |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `high_T_high_L` | 24% | 23% | 30 | 99% / 36% | 99% / 29% | 99% / 29% | 98% / 33% | 99% / 35% | 99% / 36% | 84% / 16% | 99% / 36% | skip_book |
| `broke_with_loan` | 16% | 0% | 39 | 71% / 14% | - | - | - | - | - | - | - | - |
| `tense_two_weeks` | 2% | 0% | 42 | - / - | - | - | - | - | - | - | - | - |
| `two_deadlines_behind` | 0% | 0% | - | - / - | - | - | - | - | - | - | - | - |
| `spiral` | 3% | 2% | 35 | 40% / 0% | 40% / 0% | 37% / 0% | 37% / 0% | 71% / 0% | 40% / 0% | 17% / 0% | 40% / 0% | her_evening |
| `long_high` | 68% | 64% | 30 | 92% / 33% | 92% / 26% | 92% / 24% | 94% / 32% | 92% / 33% | 92% / 33% | 36% / 16% | 92% / 33% | early_payment |
| `rent_deferred` | 80% | 80% | 31 | 100% / 39% | 100% / 28% | 100% / 24% | 100% / 38% | 100% / 40% | 100% / 39% | 100% / 24% | 100% / 39% | skip_book |
| `cash_low` | 72% | 39% | 35 | 94% / 55% | 94% / 49% | 94% / 40% | 98% / 53% | 94% / 55% | 94% / 55% | 94% / 41% | 94% / 55% | early_payment |

**Grinder** (each cell: recovered within 7 days / good-or-better ending)

| State | Entered | Entered before d36 | Entry day (median) | No rescue | day off | decline jobs | early payment | her evening | skip book | Support off | Warning off | Best action |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `high_T_high_L` | 100% | 100% | 15 | 21% / 0% | 56% / 0% | 26% / 0% | 21% / 0% | 19% / 0% | 21% / 0% | 20% / 0% | 21% / 0% | day_off |
| `broke_with_loan` | 4% | 0% | 39 | 50% / 0% | - | - | - | - | - | - | - | - |
| `tense_two_weeks` | 81% | 48% | 35 | 22% / 0% | 23% / 0% | 26% / 0% | 22% / 0% | 23% / 0% | 22% / 0% | 20% / 0% | 22% / 0% | decline_jobs |
| `two_deadlines_behind` | 7% | 4% | 33 | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | skip_book |
| `spiral` | 99% | 94% | 21 | 34% / 0% | 38% / 0% | 42% / 0% | 35% / 0% | 33% / 0% | 34% / 0% | 39% / 0% | 34% / 0% | decline_jobs |
| `long_high` | 100% | 100% | 14 | 17% / 0% | 28% / 0% | 17% / 0% | 16% / 0% | 16% / 0% | 17% / 0% | 20% / 0% | 17% / 0% | day_off |
| `rent_deferred` | 20% | 20% | 31 | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 99% / 0% | 100% / 0% | skip_book |
| `cash_low` | 93% | 92% | 4 | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | skip_book |

**Careless** (each cell: recovered within 7 days / good-or-better ending)

| State | Entered | Entered before d36 | Entry day (median) | No rescue | day off | decline jobs | early payment | her evening | skip book | Support off | Warning off | Best action |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `high_T_high_L` **TRAP** | 100% | 100% | 30 | 14% / 0% | 17% / 0% | 15% / 0% | 14% / 0% | 20% / 0% | 12% / 0% | 12% / 0% | 14% / 0% | her_evening |
| `broke_with_loan` | 80% | 5% | 38 | 34% / 0% | 33% / 0% | 33% / 0% | 34% / 0% | 34% / 0% | 34% / 0% | 33% / 0% | 34% / 0% | skip_book |
| `tense_two_weeks` | 17% | 1% | 42 | 0% / 0% | - | - | - | - | - | - | - | - |
| `two_deadlines_behind` | 100% | 100% | 12 | 36% / 0% | 24% / 0% | 46% / 0% | 36% / 0% | 36% / 0% | 36% / 0% | 36% / 0% | 36% / 0% | decline_jobs |
| `spiral` **TRAP** | 68% | 49% | 35 | 10% / 0% | 10% / 0% | 10% / 0% | 9% / 0% | 10% / 0% | 10% / 0% | 10% / 0% | 10% / 0% | day_off |
| `long_high` **TRAP** | 100% | 100% | 26 | 14% / 0% | 14% / 0% | 14% / 0% | 14% / 0% | 15% / 0% | 14% / 0% | 7% / 0% | 14% / 0% | her_evening |
| `rent_deferred` | 76% | 76% | 31 | 99% / 0% | 99% / 0% | 99% / 0% | 99% / 0% | 99% / 0% | 99% / 0% | 99% / 0% | 99% / 0% | skip_book |
| `cash_low` | 55% | 38% | 32 | 95% / 0% | 95% / 0% | 95% / 0% | 97% / 0% | 95% / 0% | 95% / 0% | 95% / 0% | 95% / 0% | early_payment |

### 13.4 Traps found

| Policy | State | Entered before d36 | Entry day (median) | Recovery: none / best rescue | Best action | Good+ with best action |
|---|---|---|---|---|---|---|
| Careless | `high_T_high_L` | 100% | 30 | 14% / 20% | her_evening | 0% |
| Careless | `spiral` | 49% | 35 | 10% / 10% | day_off | 0% |
| Careless | `long_high` | 100% | 26 | 14% / 15% | her_evening | 0% |

- **Traps (careless only):** high T with high L, the spiral, and L ≥ 40 (10–20% recover even with the best rescue).
- **The grinder's L ≥ 40 is no longer a trap:** 17% recover unaided, 28% with a day off (round 6: 9% / 16%).
- **Careful players are not trapped, with or without support:**
  - imperfect careful's L ≥ 40 recovers in 90% (45% with support off; round 6: 11%);
  - its high-T-high-L state recovers in 92% (76% with support off).
- Cash states are not traps (94–100% recover).

## 14. Sensitivity

Each parameter at its low / baseline / high value (±25% unless stated; on/off and stricter/looser rows list their two sides), all else at the tuned config, with effects and the story job declinable, 2,000 seeds per point. Sorted by the largest change in any player policy's parents' / best / good-or-better / stress-goal-missed share. NET is fixed (§4) and shown as a reference row only. "Stress missed" = share of runs missing the stress goal.

| Parameter | Max swing | Imp. careful best | Imp. careful good+ | Imp. careful stress missed | Imp. careful finishes book | Ideal careful stress missed | Book-heavy best | Book-heavy parents/poor | Grinder stress missed | Careless parents/poor |
|---|---|---|---|---|---|---|---|---|---|---|
| book remaining hours H (-25% / +25%) | 55 pp | 74% / 41% / 2% | 80% / 79% / 77% | 8% / 10% / 12% | 86% / 44% / 2% | 3% / 4% / 6% | 50% / 48% / 47% | 17% / 17% / 19% | 100% / 100% / 100% | 81% / 81% / 81% |
| starting cash (-25% / +25%) | 36 pp | 32% / 41% / 44% | 61% / 79% / 83% | 30% / 10% / 3% | 38% / 44% / 46% | 19% / 4% / 1% | 17% / 48% / 76% | 43% / 17% / 5% | 98% / 100% / 100% | 92% / 81% / 61% |
| rent (-25% / +25%) | 30 pp | 45% / 41% / 35% | 83% / 79% / 69% | 4% / 10% / 20% | 47% / 44% / 41% | 1% / 4% / 11% | 76% / 48% / 18% | 5% / 17% / 42% | 100% / 100% / 100% | 60% / 81% / 92% |
| support: triggers (L 40, T 70) (-25% / +25%) | 29 pp | 34% / 41% / 37% | 63% / 79% / 73% | 27% / 10% / 14% | 41% / 44% / 42% | 17% / 4% / 8% | 35% / 48% / 41% | 20% / 17% / 18% | 100% / 100% / 100% | 81% / 81% / 81% |
| week 5: commission words (-25% / +25%) | 14 pp | 43% / 41% / 44% | 80% / 79% / 78% | 8% / 10% / 11% | 46% / 44% / 48% | 4% / 4% / 4% | 50% / 48% / 34% | 14% / 17% / 25% | 100% / 100% / 100% | 81% / 81% / 81% |
| effect sizes (-25% / +25%) | 14 pp | 34% / 41% / 53% | 72% / 79% / 83% | 16% / 10% / 6% | 38% / 44% / 57% | 6% / 4% / 2% | 35% / 48% / 58% | 24% / 17% / 13% | 100% / 100% / 100% | 85% / 81% / 77% |
| finance-good bar (-25% / +25%) | 14 pp | 41% / 41% / 40% | 77% / 79% / 78% | 10% / 10% / 10% | 44% / 44% / 43% | 4% / 4% / 4% | 59% / 48% / 35% | 17% / 17% / 17% | 100% / 100% / 100% | 81% / 81% / 81% |
| L load: her crunch (-25% / +25%) | 14 pp | 43% / 41% / 38% | 81% / 79% / 71% | 6% / 10% / 20% | 46% / 44% / 42% | 2% / 4% / 10% | 50% / 48% / 43% | 17% / 17% / 18% | 100% / 100% / 100% | 79% / 81% / 83% |
| L floor: everyday (25) (20 / 30) | 12 pp | 43% / 41% / 38% | 80% / 79% / 73% | 7% / 10% / 17% | 46% / 44% / 43% | 3% / 4% / 9% | 50% / 48% / 43% | 17% / 17% / 18% | 100% / 100% / 100% | 80% / 81% / 82% |
| L load: runway (-25% / +25%) | 12 pp | 43% / 41% / 39% | 81% / 79% / 74% | 7% / 10% / 15% | 45% / 44% / 44% | 3% / 4% / 9% | 50% / 48% / 43% | 17% / 17% / 17% | 100% / 100% / 100% | 81% / 81% / 81% |
| L load: rent (-25% / +25%) | 7 pp | 42% / 41% / 41% | 79% / 79% / 77% | 9% / 10% / 11% | 45% / 44% / 44% | 3% / 4% / 5% | 50% / 48% / 46% | 17% / 17% / 18% | 100% / 100% / 100% | 81% / 81% / 82% |
| busy-day threshold (-25% / +25%) | 7 pp | 38% / 41% / 43% | 72% / 79% / 80% | 17% / 10% / 7% | 41% / 44% / 46% | 9% / 4% / 3% | 47% / 48% / 48% | 18% / 17% / 17% | 100% / 100% / 100% | 82% / 81% / 81% |
| regular-client job rate (-25% / +25%) | 7 pp | 42% / 41% / 40% | 76% / 79% / 79% | 12% / 10% / 9% | 47% / 44% / 42% | 5% / 4% / 3% | 42% / 48% / 53% | 22% / 17% / 14% | 100% / 100% / 100% | 82% / 81% / 80% |
| random offer rate (-25% / +25%) | 6 pp | 46% / 41% / 37% | 80% / 79% / 78% | 10% / 10% / 9% | 50% / 44% / 40% | 4% / 4% / 4% | 42% / 48% / 53% | 19% / 17% / 15% | 100% / 100% / 100% | 82% / 81% / 81% |
| support: relief sizes (-25% / +25%) | 6 pp | 40% / 41% / 42% | 76% / 79% / 80% | 12% / 10% / 8% | 44% / 44% / 45% | 6% / 4% / 4% | 46% / 48% / 50% | 18% / 17% / 17% | 100% / 100% / 100% | 81% / 81% / 81% |
| transformation-bill odds (-25% / +25%) | 5 pp | 41% / 41% / 41% | 79% / 79% / 78% | 9% / 10% / 10% | 44% / 44% / 44% | 4% / 4% / 4% | 50% / 48% / 46% | 15% / 17% / 18% | 100% / 100% / 100% | 77% / 81% / 83% |
| story job size (-25% / +25%) | 4 pp | 41% / 41% / 39% | 78% / 79% / 78% | 10% / 10% / 9% | 45% / 44% / 42% | 4% / 4% / 4% | 46% / 48% / 49% | 20% / 17% / 16% | 100% / 100% / 100% | 81% / 81% / 81% |
| S sleep-recovery shares (-25% / +25%) | 3 pp | 39% / 41% / 42% | 75% / 79% / 80% | 13% / 10% / 8% | 43% / 44% / 46% | 6% / 4% / 4% | 47% / 48% / 49% | 17% / 17% / 17% | 100% / 100% / 100% | 82% / 81% / 81% |
| regular-client rate bonus (-25% / +25%) | 3 pp | 40% / 41% / 42% | 77% / 79% / 79% | 11% / 10% / 10% | 44% / 44% / 45% | 4% / 4% / 4% | 45% / 48% / 52% | 20% / 17% / 16% | 100% / 100% / 100% | 82% / 81% / 80% |
| PE share (-25% / +25%) | 3 pp | 41% / 41% / 41% | 78% / 79% / 78% | 9% / 10% / 9% | 45% / 44% / 45% | 4% / 4% / 4% | 50% / 48% / 45% | 17% / 17% / 18% | 100% / 100% / 100% | 80% / 81% / 82% |
| payment delays (client types) (-25% / +25%) | 3 pp | 42% / 41% / 40% | 80% / 79% / 76% | 7% / 10% / 12% | 45% / 44% / 44% | 3% / 4% / 6% | 51% / 48% / 46% | 14% / 17% / 22% | 100% / 100% / 100% | 79% / 81% / 83% |
| week 5: illness care hours (-25% / +25%) | 3 pp | 44% / 41% / 39% | 81% / 79% / 76% | 8% / 10% / 12% | 47% / 44% / 42% | 3% / 4% / 6% | 49% / 48% / 46% | 17% / 17% / 18% | 100% / 100% / 100% | 81% / 81% / 82% |
| late-payment share (-25% / +25%) | 3 pp | 41% / 41% / 41% | 79% / 79% / 77% | 8% / 10% / 12% | 45% / 44% / 44% | 3% / 4% / 5% | 49% / 48% / 47% | 16% / 17% / 18% | 100% / 100% / 100% | 81% / 81% / 82% |
| parents'-ending cash floor (-25% / +25%) | 3 pp | 41% / 41% / 41% | 79% / 79% / 79% | 10% / 10% / 10% | 44% / 44% / 44% | 4% / 4% / 4% | 48% / 48% / 48% | 17% / 17% / 17% | 100% / 100% / 100% | 81% / 81% / 81% |
| L relief: payment (-25% / +25%) | 3 pp | 41% / 41% / 41% | 77% / 79% / 79% | 12% / 10% / 9% | 44% / 44% / 45% | 5% / 4% / 3% | 48% / 48% / 49% | 17% / 17% / 17% | 100% / 100% / 100% | 81% / 81% / 81% |
| skip reward (-25% / +25%) | 2 pp | 41% / 41% / 41% | 78% / 79% / 79% | 11% / 10% / 9% | 44% / 44% / 44% | 4% / 4% / 4% | 47% / 48% / 48% | 17% / 17% / 17% | 100% / 100% / 100% | 81% / 81% / 81% |
| loan cap (-25% / +25%) | 2 pp | 41% / 41% / 41% | 79% / 79% / 79% | 10% / 10% / 10% | 44% / 44% / 44% | 4% / 4% / 4% | 48% / 48% / 48% | 17% / 17% / 17% | 100% / 100% / 100% | 81% / 81% / 81% |
| support: earned conditions (stricter (3 weeks, 5 days, <= 1 deficit) / looser (1 week, 1 day, <= 4 deficits)) | 2 pp | 41% / 41% / 41% | 76% / 79% / 79% | 12% / 10% / 9% | 44% / 44% / 45% | 4% / 4% / 4% | 48% / 48% / 48% | 17% / 17% / 17% | 100% / 100% / 100% | 81% / 81% / 81% |
| relief-evening size (-25% / +25%) | 2 pp | 41% / 41% / 41% | 78% / 79% / 79% | 10% / 10% / 9% | 44% / 44% / 45% | 4% / 4% / 4% | 48% / 48% / 49% | 17% / 17% / 17% | 100% / 100% / 100% | 81% / 81% / 81% |
| regular-client payment days (-25% / +25%) | 2 pp | 41% / 41% / 41% | 80% / 79% / 77% | 9% / 10% / 11% | 44% / 44% / 44% | 4% / 4% / 5% | 49% / 48% / 48% | 17% / 17% / 18% | 100% / 100% / 100% | 81% / 81% / 81% |
| week 5: broken-night hours (-25% / +25%) | 2 pp | 43% / 41% / 40% | 79% / 79% / 78% | 8% / 10% / 11% | 46% / 44% / 43% | 4% / 4% / 5% | 49% / 48% / 47% | 17% / 17% / 18% | 100% / 100% / 100% | 81% / 81% / 82% |
| conversion threshold (-25% / +25%) | 1 pp | 41% / 41% / 41% | 78% / 79% / 79% | 11% / 10% / 9% | 44% / 44% / 45% | 5% / 4% / 4% | 48% / 48% / 48% | 17% / 17% / 17% | 100% / 100% / 100% | 81% / 81% / 81% |
| moving-in cost (-25% / +25%) | 1 pp | 41% / 41% / 40% | 77% / 79% / 78% | 10% / 10% / 10% | 45% / 44% / 43% | 4% / 4% / 4% | 48% / 48% / 48% | 17% / 17% / 17% | 100% / 100% / 100% | 81% / 81% / 81% |
| early warning (off / rise >= 6 over 5 days) | 1 pp | 41% / 41% / 42% | 78% / 79% / 79% | 10% / 10% / 10% | 44% / 44% / 45% | 5% / 4% / 5% | 48% / 48% / 48% | 17% / 17% / 17% | 100% / 100% / 100% | 81% / 81% / 81% |
| L relief: good week (-25% / +25%) | 1 pp | 41% / 41% / 41% | 78% / 79% / 78% | 10% / 10% / 10% | 44% / 44% / 44% | 4% / 4% / 4% | 48% / 48% / 48% | 17% / 17% / 17% | 100% / 100% / 100% | 81% / 81% / 81% |
| L load: loan (-25% / +25%) | 1 pp | 41% / 41% / 41% | 79% / 79% / 79% | 10% / 10% / 10% | 44% / 44% / 44% | 4% / 4% / 4% | 48% / 48% / 48% | 17% / 17% / 17% | 100% / 100% / 100% | 81% / 81% / 81% |
| L relief: book milestone (-25% / +25%) | 1 pp | 41% / 41% / 41% | 78% / 79% / 79% | 10% / 10% / 9% | 44% / 44% / 44% | 5% / 4% / 4% | 48% / 48% / 48% | 17% / 17% / 17% | 100% / 100% / 100% | 81% / 81% / 81% |
| tense-evening chances (-25% / +25%) | 1 pp | 41% / 41% / 41% | 79% / 79% / 78% | 9% / 10% / 10% | 45% / 44% / 44% | 4% / 4% / 5% | 48% / 48% / 48% | 17% / 17% / 17% | 100% / 100% / 100% | 81% / 81% / 81% |
| L floor: event (15) (10 / 20) | 0 pp | 41% / 41% / 41% | 79% / 79% / 78% | 10% / 10% / 10% | 44% / 44% / 44% | 4% / 4% / 4% | 48% / 48% / 48% | 17% / 17% / 17% | 100% / 100% / 100% | 81% / 81% / 81% |
| leisure cap (-25% / +25%) | 0 pp | 41% / 41% / 41% | 78% / 79% / 79% | 10% / 10% / 10% | 44% / 44% / 45% | 4% / 4% / 4% | 48% / 48% / 48% | 17% / 17% / 17% | 100% / 100% / 100% | 81% / 81% / 81% |
| conversion daily cap (-25% / +25%) | 0 pp | 41% / 41% / 41% | 79% / 79% / 78% | 9% / 10% / 10% | 45% / 44% / 44% | 4% / 4% / 4% | 48% / 48% / 48% | 17% / 17% / 17% | 100% / 100% / 100% | 81% / 81% / 81% |
| exhausted-sleep bonus (-25% / +25%) | 0 pp | 41% / 41% / 41% | 79% / 79% / 79% | 10% / 10% / 10% | 44% / 44% / 44% | 4% / 4% / 4% | 48% / 48% / 48% | 17% / 17% / 17% | 100% / 100% / 100% | 81% / 81% / 81% |
| day-21 good-day relief (-25% / +25%) | 0 pp | 41% / 41% / 41% | 79% / 79% / 79% | 10% / 10% / 10% | 45% / 44% / 44% | 4% / 4% / 4% | 48% / 48% / 48% | 17% / 17% / 17% | 100% / 100% / 100% | 81% / 81% / 81% |
| L floor: drift rate (-25% / +25%) | 0 pp | 41% / 41% / 41% | 78% / 79% / 78% | 10% / 10% / 10% | 44% / 44% / 44% | 4% / 4% / 4% | 48% / 48% / 48% | 17% / 17% / 17% | 100% / 100% / 100% | 81% / 81% / 81% |
| loan repayment window (5 days / 9 days) | 0 pp | 41% / 41% / 41% | 79% / 79% / 79% | 10% / 10% / 10% | 44% / 44% / 44% | 4% / 4% / 4% | 48% / 48% / 48% | 17% / 17% / 17% | 100% / 100% / 100% | 81% / 81% / 81% |
| unsettled-creature care (-25% / +25%) | 0 pp | 41% / 41% / 41% | 79% / 79% / 78% | 10% / 10% / 10% | 45% / 44% / 44% | 4% / 4% / 4% | 48% / 48% / 48% | 17% / 17% / 17% | 100% / 100% / 100% | 81% / 81% / 81% |
| conversion rate (-25% / +25%) | 0 pp | 41% / 41% / 41% | 79% / 79% / 78% | 10% / 10% / 10% | 45% / 44% / 44% | 4% / 4% / 4% | 48% / 48% / 48% | 17% / 17% / 17% | 100% / 100% / 100% | 81% / 81% / 81% |
| L floor: everyday from day 36 (10) (5 / 15) | 0 pp | 41% / 41% / 41% | 79% / 79% / 79% | 10% / 10% / 10% | 44% / 44% / 44% | 4% / 4% / 4% | 48% / 48% / 48% | 17% / 17% / 17% | 100% / 100% / 100% | 81% / 81% / 81% |
| sustained-S days (2 days / 4 days) | 0 pp | 41% / 41% / 41% | 79% / 79% / 79% | 10% / 10% / 10% | 44% / 44% / 44% | 4% / 4% / 4% | 48% / 48% / 48% | 17% / 17% / 17% | 100% / 100% / 100% | 81% / 81% / 81% |
| NET factor (fixed; reference only) (-25% / +25%) | (reference) | 26% / 41% / 48% | 52% / 79% / 83% | 30% / 10% / 4% | 42% / 44% / 50% | 17% / 4% / 2% | 3% / 48% / 87% | 71% / 17% / 2% | 100% / 100% / 100% | 97% / 81% / 46% |

- **H** dominates the book and the best ending (55 points), as in every round. Starting cash (36) and rent (30)
  come next: the money side is the steepest.
- **The support triggers** (L 40 / T 70) swing 29 points, in a surprising direction. At −25%, "she notices" fires in
  99.7% of runs, but early, before week 5, so the stress-goal misses rise to 27%. At +25% it fires in 30% and the
  misses are 14%. The trigger's timing matters more than its frequency.
- **The stress goal is less fragile than in round 6:** her crunch at +25% gives 20% misses (round 6: 40%).
- **Fixing the conversion threshold costs nothing:** ±25% moves every row by ≤ 1 point. The early warning (off /
  rise ≥ 6) is the same.
- **Stricter earned support conditions** (3 weeks, 5 days, ≤ 1 deficit) move every row by ≤ 2 points, and put "she
  notices" (72%), the stress-goal misses (11.5%) and tense evenings (0.36) inside their bands. That is the overlay.

## 15. Comparison with round 6

Round 6 (spec v0.7, `SIM_REPORT_round6.md`): starting cash $1,300, H = 57.5 h, moving-in cost $1,000, CAT $50/week, conversion threshold 60 (tuned), her crunch +4 L/day (tuned), the early warning at L > 35. Round 7: the tuned v0.8 config. Both: with effects, story job declinable, 2,000 seeds. Targets met: round 6 43/49 (v0.7 targets); round 7 47/51 (v0.8 targets; some were relaxed or added). Round 6's tuned stress numbers are in §1 (last table) and §18.

| Policy | Parents' ending | Best | Good or better | Book finished | Pet goal | Relationship goal | Stress goal | Finances good | Average T | L day 14 / 21 (median) | Peak T d29-35 | L day 42 (median) | Days at T = 100 (median) | She notices | Conversion days | End value (median) | Urgent commission taken | Effects: picked + bought | Moved in (of good+) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 0% → 0% | 42% → 41% | 79% → 79% | 45% → 44% | 91% → 92% | 87% → 87% | 87% → 90% | 99% → 99% | 32 → 32 | 25 / 22 → 25 / 22 | 74 → 74 | 18 → 14 | 0 → 0 | 95% → 77% | 0.0 → 1.1 | 1,910 → 1,919 | 64% → 65% | 7.0 + 2.4 → 7.1 + 3.4 | 43% → 43% |
| Ideal careful | 0% → 0% | 60% → 59% | 96% → 95% | 62% → 61% | 100% → 100% | 99% → 99% | 96% → 96% | 99% → 99% | 30 → 30 | 24 / 22 → 25 / 22 | 72 → 73 | 11 → 10 | 0 → 0 | 99% → 78% | 0.0 → 1.0 | 1,894 → 1,868 | 66% → 66% | 7.2 + 2.4 → 7.3 + 3.4 | 44% → 43% |
| Book-heavy | 4% → 4% | 50% → 48% | 50% → 48% | 100% → 100% | 100% → 100% | 99% → 99% | 77% → 80% | 52% → 51% | 29 → 29 | 25 / 22 → 25 / 22 | 65 → 67 | 23 → 27 | 0 → 0 | 99% → 78% | 0.0 → 0.0 | 792 → 781 | 47% → 46% | 7.3 + 2.0 → 7.4 + 3.0 | 2% → 1% |
| Grinder | 1% → 2% | 0% → 0% | 0% → 0% | 0% → 0% | 0% → 0% | 0% → 0% | 0% → 0% | 97% → 92% | 79 → 80 | 32 / 37 → 39 / 45 | 100 → 100 | 97 → 91 | 15 → 15 | 36% → 66% | 4.5 → 16.3 | 2,623 → 2,464 | 36% → 42% | 3.2 + 5.0 → 3.2 + 6.0 | - → - |
| Careless | 74% → 65% | 0% → 0% | 0% → 0% | 0% → 0% | 0% → 0% | 1% → 0% | 0% → 0% | 4% → 6% | 52 → 51 | 30 / 31 → 30 / 31 | 100 → 100 | 94 → 94 | 6 → 4 | 14% → 9% | 0.0 → 0.8 | -518 → -417 | 70% → 70% | 5.6 + 1.9 → 5.6 + 1.9 | - → - |
| Greedy-optimal* | 1% → 1% | 0% → 0% | 0% → 0% | 0% → 0% | 0% → 0% | 0% → 0% | 0% → 0% | 98% → 98% | 72 → 76 | 38 / 44 → 46 / 52 | 100 → 100 | 98 → 98 | 13 → 13 | 20% → 68% | 1.0 → 8.4 | 3,362 → 3,158 | 89% → 87% | 4.4 + 3.0 → 4.3 + 3.0 | - → - |

**Support off, imperfect careful.** Round 6 tested it only on the 1,000 seeds that entered L ≥ 40 before day 36 (95% of runs): good or better 78% with support, 22% without. Round 7 runs all seeds with support off: good or better **60%** (with support 79%).

**Urgent commission always taken (imperfect careful).** Cost to the best ending: round 6 13.1 points → round 7 11.6 (limit now 15); moving-in gain: +5.0 → +4.6 points (target ≥ +5).

- **Same economy, less support.** Endings barely move (imperfect careful best 42% → 41%, good or better 79% → 79%).
  But "she notices" falls 95% → 77% and the creature's comfort −16 → −4 L. Support-off good or better: round 6 22%
  (on its L ≥ 40 seeds only), round 7 60% (all seeds; not the same sample).
- **Conversion is on for careful players** (0 → 1.1 days per run) at the fixed threshold 40, with no cost to the
  endings.
- **The grinder is hit harder by money worry** (runway-low +4): L 39 on day 14 (round 6: 32). It also gets "she
  notices" more often (36% → 66%), all in week 1.
- **Effects held rise to 7.1 + 3.4** (the nook is bought again).

## 16. Recommended changes and re-run

The changes live in `data/economy.recommended.yaml` as an overlay on the tuned config. They are **not** merged into `economy.yaml`, pending the owner's review.

| Config key | Tuned value | Recommended | Why | Expected effect |
|---|---|---|---|---|
| `support.she_notices / support.creature_comforts (earned conditions)` | 2 weeks, 3 days, <= 2 deficit days | 3 weeks, 5 days, <= 1 deficit day | DECISIONS: support is earned and rare. At the frozen config 'she notices' fires in 77% of imperfect careful's runs (target 50-75%). No tunable number fixes it without pushing the stress-goal misses further below 10% (crunch or busy-day threshold), while the stricter conditions are the sensitivity sweep's 'stricter' side (§14). | From the §14 sensitivity row (2,000 seeds): she notices ~72% (in band), stress goal missed ~11.5% (in band), tense evenings ~0.36 per run (in band), good+ ~76%, best ~41%. The re-run in §16 checks every target. |

**Result:** 49 of 50 comparable targets met (tuned config: 46 of the same 50; the trap-check row is not re-run).

One change, for the owner to decide: **stricter earned conditions for the support events** (§7.9).
- "She notices" needs no missed week in the last 3 weeks (spec: 2) and no tense evening in the last 5 days (spec: 3).
- The creature's comfort needs ≤ 1 deficit day (spec: 2).
These are design values, not tuning numbers. No tunable number fixes "she notices" without pushing the stress-goal
misses further below 10%: lower crunch or a higher busy-day threshold fire it less but make week 5 easier.

### Acceptance targets with the recommendations

Main variant (with effects, story job declinable): **49 of 50 met.** The right-hand columns repeat the check with the story job always taken. (The trap-check row needs the trap analysis, which this re-run doesn't have.)

| Policy | Target | Result (declinable) | Met | Result (always taken) | Met |
|---|---|---|---|---|---|
| Imperfect careful | Finishes book ~40-50% | 44.1% | yes | 38.3% | **no** |
| Imperfect careful | Best ~35-45% | 40.7% | yes | 35.5% | yes |
| Imperfect careful | Good or better ~70-80% | 76.3% | yes | 73.7% | yes |
| Imperfect careful | Parents' ending <= 8% | 0.1% | yes | 0.1% | yes |
| Imperfect careful | Moves in together in 40-60% of its good-or-better runs | 43.1% | yes | 44.4% | yes |
| Ideal careful | Parents' ending <= 2% | 0.0% | yes | 0.0% | yes |
| Book-heavy | Finishes book >= 95% | 100.0% | yes | 100.0% | yes |
| Book-heavy | Best ~45-55% | 48.3% | yes | 50.0% | yes |
| Book-heavy | Good or better = best (good ending <= 2%) | 0.0% | yes | 0.0% | yes |
| Book-heavy | Parents' ending or poor finances 15-30% | 17.1% | yes | 16.0% | yes |
| Grinder | Finishes book ~0% (<= 2%) | 0.0% | yes | 0.0% | yes |
| Grinder | Best 0% | 0.0% | yes | 0.0% | yes |
| Grinder | Good or better <= 10% | 0.0% | yes | 0.0% | yes |
| Grinder | Parents' ending <= 5% | 1.8% | yes | 1.8% | yes |
| Careless | Finishes book ~0-5% | 0.0% | yes | 0.0% | yes |
| Careless | Best ~0% (<= 2%) | 0.0% | yes | 0.0% | yes |
| Careless | Good or better <= 10% | 0.0% | yes | 0.0% | yes |
| Careless | Parents' ending or poor finances >= 60% | 81.1% | yes | 81.2% | yes |
| Greedy-optimal* | Best 0% | 0.0% | yes | 0.0% | yes |
| Greedy-optimal* | Good or better 0% | 0.0% | yes | 0.0% | yes |
| Imperfect careful | L arc: median L on day 14 25-32 (holding at the floor) | 25.0 | yes | 25.0 | yes |
| Imperfect careful | L arc: median L on day 21 18-28 (the good day) | 22.0 | yes | 22.0 | yes |
| Imperfect careful | L arc: median peak T in days 29-35 55-75 | 74.0 | yes | 74.4 | yes |
| Imperfect careful | L arc: median L on day 42 12-28 | 15.5 | yes | 15.5 | yes |
| Imperfect careful | Average T over the run 28-40 | 31.9 | yes | 32.2 | yes |
| Imperfect careful | S above 30 on >= 2 days of week 5 in >= 60% of runs | 64.6% | yes | 66.0% | yes |
| Imperfect careful | Misses the stress goal in 10-15% of runs | 11.5% | yes | 11.6% | yes |
| Imperfect careful | Tense evenings 0.3-1.5 per run | 0.36 | yes | 0.39 | yes |
| Ideal careful | Meets the stress goal in >= 90% of runs | 95.9% | yes | 96.1% | yes |
| Ideal careful | Median peak T in days 29-35 50-75 | 72.8 | yes | 73.0 | yes |
| Book-heavy | Meets the stress goal in >= 60% of runs | 80.4% | yes | 80.7% | yes |
| Grinder | Average T 60-85 | 80.7 | yes | 80.9 | yes |
| Grinder | L >= 40 on day 42 in >= 80% of runs | 100.0% | yes | 100.0% | yes |
| Grinder | Fails the stress goal in >= 80% of runs | 100.0% | yes | 100.0% | yes |
| Grinder | Median days at T = 100 <= 16 | 15 days | yes | 16 days | yes |
| Imperfect careful | Support: "she notices" fires in 50-75% of runs | 71.8% | yes | 71.3% | yes |
| Imperfect careful, support off | Support off: good or better in >= 45% of runs | 59.8% | yes | - | - |
| Imperfect careful | Lowest cash in days 28-35 in >= 60% of runs | 63.3% | yes | 67.0% | yes |
| Imperfect careful | Holds 7-9 picked effects at the end (shop items separate) | 7.1 picked (+ 3.4 bought) | yes | 7.0 picked (+ 3.4 bought) | **no** |
| Effects | No single offered effect in > 70% of top-decile runs (value-based policies) | highest: boundaries for book_heavy, 63% | yes | highest: boundaries for book_heavy, 64% | yes |
| Imperfect careful | CAT tool picked 40-60% of the time when offered | 49% | yes | 48% | yes |
| Effects | No dead effects | none | yes | none | yes |
| Effects | Every shop item bought by a value-based policy in >= 10% of runs | all | yes | all | yes |
| Imperfect careful | Effect boost: average +5-12% | +6.5% | yes | +6.4% | yes |
| Imperfect careful | Effect boost: last 5 workdays +7-15% | +7.1% | yes | +7.1% | yes |
| Imperfect careful | Feedback: longest gap without a job payment <= 10 days in >= 80% of runs | 81% | yes | 79% | **no** |
| Imperfect careful | Story job accepted in >= 70% of runs (declinable) | 90% | yes | 100% | yes |
| Imperfect careful | Accepts client C's urgent commission in 50-80% of runs | 65% | yes | 65% | yes |
| Imperfect careful | Urgent commission always taken costs best <= 15 points | 11.6 points | yes | - | - |
| Imperfect careful | Urgent commission always taken raises the moving-in share (of good+) by >= 5 points | +4.4 points | **no** | - | - |

### Endings with the recommendations

Tier shares of all runs; goal rates over all runs (a parents' run is measured up to its last day). "Most missed" counts runs that did not end with the parents. *Greedy-optimal is search-based and reads the run's future offers.

### With effects, story job declinable (main)

| Policy | Best | Good | Mixed | Hard | Parents | Good or better | Goal: pet | Goal: relationship | Goal: book | Goal: stress | Goal: finances | Most missed goal (share of all runs) | Book near-finished |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 41% | 36% | 14% | 9% | 0% | 76% | 91% | 85% | 44% | 88% | 99% | book (56%) | 31% |
| Ideal careful | 59% | 36% | 4% | 1% | 0% | 95% | 100% | 99% | 61% | 96% | 99% | book (39%) | 29% |
| Book-heavy | 48% | 0% | 47% | 1% | 4% | 48% | 100% | 99% | 100% | 80% | 51% | finances (44%) | 0% |
| Grinder | 0% | 0% | 0% | 98% | 2% | 0% | 0% | 0% | 0% | 0% | 91% | book (98%) | 0% |
| Careless | 0% | 0% | 0% | 35% | 65% | 0% | 0% | 0% | 0% | 0% | 6% | book (35%) | 0% |
| Greedy-optimal* | 0% | 0% | 0% | 99% | 1% | 0% | 0% | 0% | 0% | 0% | 98% | book (99%) | 0% |

Money tiers (with effects, story job declinable): good = no debt and end value ≥ $750; okay = no debt, less; poor = a loan or deferred rent still open on day 42.

| Policy | Money: good | Money: okay | Money: poor | Money: parents | Parents or poor | Loan taken | Loan after day 35 | Loan open on day 42 |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 99% | 1% | 1% | 0% | 1% | 1% | 1% | 1% |
| Ideal careful | 99% | 0% | 0% | 0% | 0% | 1% | 1% | 0% |
| Book-heavy | 51% | 32% | 13% | 4% | 17% | 21% | 20% | 13% |
| Grinder | 91% | 5% | 2% | 2% | 4% | 6% | 5% | 2% |
| Careless | 6% | 13% | 16% | 65% | 81% | 83% | 76% | 16% |
| Greedy-optimal* | 98% | 1% | 0% | 1% | 2% | 3% | 1% | 0% |

### With effects, story job always taken

| Policy | Best | Good | Mixed | Hard | Parents | Good or better | Goal: pet | Goal: relationship | Goal: book | Goal: stress | Goal: finances | Most missed goal (share of all runs) | Book near-finished |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 36% | 38% | 16% | 10% | 0% | 74% | 90% | 83% | 38% | 88% | 99% | book (62%) | 32% |
| Ideal careful | 53% | 43% | 4% | 1% | 0% | 96% | 100% | 99% | 55% | 96% | 99% | book (46%) | 32% |
| Book-heavy | 50% | 0% | 46% | 1% | 4% | 50% | 100% | 99% | 100% | 81% | 53% | finances (43%) | 0% |
| Grinder | 0% | 0% | 0% | 98% | 2% | 0% | 0% | 0% | 0% | 0% | 91% | book (98%) | 0% |
| Careless | 0% | 0% | 0% | 36% | 64% | 0% | 0% | 0% | 0% | 0% | 5% | book (36%) | 0% |
| Greedy-optimal* | 0% | 0% | 0% | 99% | 1% | 0% | 0% | 0% | 0% | 0% | 98% | book (99%) | 0% |

Money tiers (with effects, story job always taken): good = no debt and end value ≥ $750; okay = no debt, less; poor = a loan or deferred rent still open on day 42.

| Policy | Money: good | Money: okay | Money: poor | Money: parents | Parents or poor | Loan taken | Loan after day 35 | Loan open on day 42 |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 99% | 1% | 0% | 0% | 1% | 1% | 1% | 0% |
| Ideal careful | 99% | 0% | 0% | 0% | 0% | 1% | 1% | 0% |
| Book-heavy | 53% | 31% | 12% | 4% | 16% | 20% | 19% | 12% |
| Grinder | 91% | 5% | 2% | 2% | 4% | 6% | 5% | 2% |
| Careless | 5% | 13% | 17% | 64% | 81% | 83% | 77% | 17% |
| Greedy-optimal* | 98% | 0% | 0% | 1% | 1% | 2% | 1% | 0% |

### L arc and moving in with the recommendations

| Policy | L d14 (median) | L d21 | Peak T d29-35 | L d42 | Moved in, of good-or-better |
|---|---|---|---|---|---|
| Imperfect careful | 25 | 22 | 74 | 16 | 43% |
| Ideal careful | 25 | 22 | 73 | 10 | 43% |
| Book-heavy | 25 | 22 | 67 | 27 | 1% |
| Grinder | 40 | 46 | 100 | 92 | - |
| Careless | 30 | 31 | 100 | 94 | - |

### Stress with the recommendations

| Policy | Average T | Peak T d29-35 (median) | L on day 42 (median) | L >= 40 on day 42 | Days T > 70 | Days at T = 100 (median) | Avg T d36-42 | Conversion days | Conversion-cap days | S moved into L | Illness days | Stress goal met |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 31.9 | 74 | 16 | 11% | 1.8 | 0 | 28 | 1.1 | 0.6 | 1.4 | 0.05 | 88% |
| Ideal careful | 29.7 | 73 | 10 | 4% | 1.2 | 0 | 21 | 1.0 | 0.5 | 1.1 | 0.02 | 96% |
| Book-heavy | 29.4 | 67 | 27 | 20% | 0.6 | 0 | 31 | 0.0 | 0.0 | 0.0 | 0.00 | 80% |
| Grinder | 80.7 | 100 | 92 | 100% | 27.7 | 15 | 97 | 16.4 | 13.1 | 22.0 | 2.86 | 0% |
| Careless | 51.6 | 100 | 94 | 100% | 11.1 | 4 | 95 | 0.8 | 0.4 | 0.9 | 1.02 | 0% |

![Stress over time, recommended](charts/stress_over_time_recommended_round7.png)

![Cash over time, recommended](charts/cash_over_time_recommended_round7.png)

- **Result:** 49 of 50 comparable targets (tuned config: 46). The rows now inside their bands:
  - "she notices" 71.8%;
  - the stress goal missed 11.5%;
  - tense evenings 0.36.
- **The cost** is 2 points of good or better (79% → 76%) and 2 of the relationship goal (87% → 85%).
- **Still missed:** the urgent commission's moving-in gain (+4.4 points).
- **Considered and not included:**
  - **Her crunch at 2.5** (inside its 2–3 range): she notices ~62%, but the stress-goal misses fall to ~6%.
  - **A higher urgent rate or bigger commission** for the move-in gain: the commission is fixed at 6,000 words by
    v0.8, and the gain has sat at 4.6–5.0 for two rounds. The paired seed noise on it is about ±1 point.

## 17. Open issues

**Owner decisions and questions**
1. **The overlay (stricter support conditions).** It is a §7.9 design change: 3 weeks / 5 days / ≤ 1 deficit day
   instead of 2 / 3 / ≤ 2. Adopt it for the frozen economy, or freeze `economy.yaml` as is (47 of 51, two misses
   within noise)?
2. **The urgent commission's moving-in gain** has been just under 5 points two rounds running (+5.0 rounded down in
   round 6, +4.6 now). Accept it as met within noise, or treat it as a design question (should the commission pay
   more)?
3. **The creature's comfort went to its lower edge (−4 L).** The scene now weighs a third of "she notices" (−12 L).
   Fine for the story, or should the creature's comfort keep a floor (e.g. the spec's −8)?
4. **Money worry is the strongest daily L load now:** runway-low is +4 L a day (2× spec) below 14 days of costs. The
   game must show the runway clearly (§18.4).
5. **The early warning informs but doesn't rescue.** It separates careful from careless play now, but the lighter
   day changes no ending (≤ 1 point). Is that the intent (a sign, not a lever), or should the response be stronger?
6. **The nook is a sure buy at $100** (100% of value-based runs). It meets the shop row but is no longer a choice.
   OK, or raise it back toward $150?
7. **Support in week 1:** the grinder gets "she notices" on day 4 in 62% of runs, because the "last 2 closed weeks"
   condition holds before any week has closed. Should support need at least one closed week? It changes only
   non-careful policies.

**Interpretation choices** (also in DECISIONS, "Implementation")
- The noise rule applies to the stress search only. The cash, H, moving-in and CAT searches have their own rules
  (§10.3). Noise = |distance on seeds 0–999 − distance on seeds 1,000–1,999| at the starting config. Every search
  point then uses seeds 0–999 (common random numbers).
- The support-off run is a pseudo-policy (imperfect careful with `support.enabled: false`), part of the stress-search
  score and the main runs.
- The trend warning compares L at the end of today with L at the end of 5 days before (the starting L before day 1).
  Imperfect careful rolls its 50% response for each warning separately.
- The brunch's −3 S applies the same day. The nook's −2 S applies on days with ≥ 1 h of leisure (v0.8 "leisure
  days"). Both S reliefs count in full in effect values; their L reliefs stay floored.
- Carried over: the skip reward is an event relief (can take L down to 15); payments are summed and capped
  (−2/day), then floored as one everyday relief; the floor drift is applied at the start of the day's update.
- Support's "no missed week in the last N weeks" counts closed weeks only, so it holds in week 1 (issue 7).

## 18. Freeze summary (§10.8): the frozen economy

This is the economy as it stands at the end of the last tuning round. `data/economy.yaml` holds it. The overlay in
§16 is a proposal and is not part of it unless the owner approves it. After round 7, only owner-approved changes are
applied (§10.8).

### 18.1 The final config

Every number the round-7 searches set, the numbers v0.8 fixes, and the v0.8 changes that were not searched. "Spec" = the SIM_BASELINE.md v0.8 value (the stress search's guardrails are ½×–2× of it, or the listed range). The full config, with a comment per value, is `data/economy.yaml`; player behaviour is `data/policies.yaml` (simulator only).

| Config key | Final | Spec (v0.8) | Guardrail / range | Round 6 | How set |
|---|---|---|---|---|---|
| `stress.long.her_crunch_day` | **3** | 3 | 2 to 3 | 4 | searched: kept |
| `week5.illness.extra_care_hours` | **3** | 2 | 1 to 3 | 3 | searched: kept |
| `week5.illness.broken_night_hours` | **4** | 2 | 1 to 4 | 4 | searched: kept |
| `stress.short.busy_day_threshold` | **11** | 13 | 6.5 to 26 | 12 | searched: moved |
| `stress.short.busy_day_hour` | **2** | 1 | 0.5 to 2 | 2 | searched: kept |
| `stress.conversion.share` | **0.35** | 0.35 | 0.175 to 0.7 | 0.35 | searched: kept |
| `stress.conversion.daily_cap` | **1.5** | 3 | 1.5 to 6 | 1.5 | searched: kept |
| `stress.short.sleep_recovery_full` | **0.3** | 0.3 | 0.15 to 0.6 | 0.3 | searched: kept |
| `stress.short.sleep_recovery_short` | **0.25** | 0.15 | 0.075 to 0.3 | 0.25 | searched: kept |
| `stress.short.exhausted_sleep_extra` | **0.3** | 0.15 | 0.075 to 0.3 | 0.3 | searched: kept |
| `stress.long.runway_low` | **4** | 2 | 1 to 4 | 1 | searched: moved |
| `stress.long.runway_very_low` | **2** | 2 | 1 to 4 | 2 | searched: kept |
| `stress.long.rent_due` | **4** | 2 | 1 to 4 | 4 | searched: kept |
| `stress.long.payment_arrives` | **-1.5** | -1 | -2 to -0.5 | -1.5 | searched: kept |
| `stress.long.book_milestone` | **-4** | -8 | -16 to -4 | -4 | searched: kept |
| `stress.long.good_day` | **-3** | -6 | -12 to -3 | -3 | searched: kept |
| `stress.long.her_good_week` | **-0.75** | -1.5 | -3 to -0.75 | -0.75 | searched: kept |
| `stress.long.calm_day` | **-1** | -1 | -2 to -0.5 | -1 | searched: kept |
| `stress.long.relief_evening` | **-4.5** | -3 | -6 to -1.5 | -4.5 | searched: kept |
| `stress.floor.drift_per_day` | **1** | 1 | 0.5 to 2 | 1 | searched: kept |
| `support.she_notices.long_relief` | **12** | 12 | 6 to 24 | 12 | searched: kept |
| `support.she_notices.short_relief` | **5** | 10 | 5 to 20 | 5 | searched: kept |
| `support.creature_comforts.long_relief` | **4** | 8 | 4 to 16 | 16 | searched: moved |
| `support.creature_comforts.short_relief` | **2.5** | 5 | 2.5 to 10 | 2.5 | searched: kept |
| `strain.tiers.0.tense_chance` | **0.5** | 0.25 | 0.125 to 0.5 | 0.5 | searched: kept |
| `strain.tiers.1.tense_chance` | **0.7** | 0.4 | 0.2 to 0.8 | 0.7 | searched: kept |
| `strain.tiers.0.pet_extra_hours` | **0.25** | 0.25 | 0.125 to 0.5 | 0.25 | searched: kept |
| `strain.tiers.1.pet_extra_hours` | **0.25** | 0.5 | 0.25 to 1 | 0.25 | searched: kept |
| `start.cash` | **1400** | - | search 800-2,400 | 1300 | searched: moved |
| `book.remaining_hours` | **57.5** | - | search 50-80 | 57.5 | searched: kept |
| `moving_in.cost` | **1000** | - | $650 to $1,000 | 1000 | searched: kept |
| `effects.pool.cat_tool.price_per_week` | **50** | - | search 30-100 | 50 | searched: kept |
| `stress.conversion.threshold` | **40** | 40 | fixed (v0.8) | 60 | fixed, not searched |
| `week5.urgent_commission.words` | **6000** | 6000 | fixed (v0.8) | 6000 | fixed, not searched |
| `effects.pool.sunday_brunch.short_relief` | **3** | 3 | spec (v0.8) | - | v0.8 change |
| `effects.pool.reading_nook.price` | **100** | 100 | spec (v0.8) | - | v0.8 change |
| `effects.pool.reading_nook.leisure_day_short_relief` | **2** | 2 | spec (v0.8) | - | v0.8 change |
| `early_warning.rise` | **8** | 8 | spec (v0.8) | - | v0.8 change |
| `early_warning.over_days` | **5** | 5 | spec (v0.8) | - | v0.8 change |
| `early_warning.min_gap_days` | **7** | 7 | spec (v0.8) | - | v0.8 change |

### 18.2 Targets: 47 of 51 met

Met: Imperfect careful: Finishes book ~40-50% (44.5%); Imperfect careful: Best ~35-45% (41.2%); Imperfect careful: Good or better ~70-80% (78.5%); Imperfect careful: Parents' ending <= 8% (0.1%); Imperfect careful: Moves in together in 40-60% of its good-or-better runs (42.6%); Ideal careful: Parents' ending <= 2% (0.0%); Book-heavy: Finishes book >= 95% (100.0%); Book-heavy: Best ~45-55% (48.3%); Book-heavy: Good or better = best (good ending <= 2%) (0.0%); Book-heavy: Parents' ending or poor finances 15-30% (17.1%); Grinder: Finishes book ~0% (<= 2%) (0.0%); Grinder: Best 0% (0.0%); Grinder: Good or better <= 10% (0.0%); Grinder: Parents' ending <= 5% (1.6%); Careless: Finishes book ~0-5% (0.0%); Careless: Best ~0% (<= 2%) (0.0%); Careless: Good or better <= 10% (0.0%); Careless: Parents' ending or poor finances >= 60% (81.2%); Greedy-optimal*: Best 0% (0.0%); Greedy-optimal*: Good or better 0% (0.0%); Imperfect careful: L arc: median L on day 14 25-32 (holding at the floor) (25.0); Imperfect careful: L arc: median L on day 21 18-28 (the good day) (22.0); Imperfect careful: L arc: median peak T in days 29-35 55-75 (73.8); Imperfect careful: L arc: median L on day 42 12-28 (14.5); Imperfect careful: Average T over the run 28-40 (31.5); Imperfect careful: S above 30 on >= 2 days of week 5 in >= 60% of runs (63.4%); Ideal careful: Meets the stress goal in >= 90% of runs (95.9%); Ideal careful: Median peak T in days 29-35 50-75 (72.8); Book-heavy: Meets the stress goal in >= 60% of runs (80.4%); Grinder: Average T 60-85 (80.4); Grinder: L >= 40 on day 42 in >= 80% of runs (99.9%); Grinder: Fails the stress goal in >= 80% of runs (100.0%); Grinder: Median days at T = 100 <= 16 (15 days); Imperfect careful, support off: Support off: good or better in >= 45% of runs (59.8%); Imperfect careful: Trap check: L >= 40 entered before day 36, >= 25% recover within 7 days (best rescue or the early-warning response) (plain 90%, best rescue 91%); Imperfect careful: Lowest cash in days 28-35 in >= 60% of runs (63.3%); Imperfect careful: Holds 7-9 picked effects at the end (shop items separate) (7.1 picked (+ 3.4 bought)); Effects: No single offered effect in > 70% of top-decile runs (value-based policies) (highest: boundaries for book_heavy, 63%); Imperfect careful: CAT tool picked 40-60% of the time when offered (49%); Effects: No dead effects (none); Effects: Every shop item bought by a value-based policy in >= 10% of runs (all); Imperfect careful: Effect boost: average +5-12% (+6.5%); Imperfect careful: Effect boost: last 5 workdays +7-15% (+7.0%); Imperfect careful: Feedback: longest gap without a job payment <= 10 days in >= 80% of runs (81%); Imperfect careful: Story job accepted in >= 70% of runs (declinable) (90%); Imperfect careful: Accepts client C's urgent commission in 50-80% of runs (65%); Imperfect careful: Urgent commission always taken costs best <= 15 points (11.6 points).

**Missed**, with why the miss is acceptable or what it would take to fix:

| Policy | Target | Result | Why acceptable / what it would take |
|---|---|---|---|
| Imperfect careful | Misses the stress goal in 10-15% of runs | 9.7% | Acceptable: 0.3 points under the band, within seed noise (±0.7 points at 2,000 seeds). Careful play is slightly safer than intended. The overlay gives 11.5%; within tuning, her crunch at +25% overshoots to 20%. |
| Imperfect careful | Tense evenings 0.3-1.5 per run | 0.30 | Acceptable: 0.2975, which rounds to the band's edge, within noise. The overlay gives 0.36. |
| Imperfect careful | Support: "she notices" fires in 50-75% of runs | 77.4% | A real miss (2.4 points over, about 2.5 standard errors). Fix: the overlay's stricter earned conditions (71.8%), a §7.9 design change. Otherwise accept: still far below round 6's 95%, and the support-off target shows it isn't needed. |
| Imperfect careful | Urgent commission always taken raises the moving-in share (of good+) by >= 5 points | +4.6 points | Acceptable within noise (+4.6; paired noise about ±1 point; round 6 +5.0). A real fix needs a larger or better-paid commission, which v0.8 fixes, or a lower moving-in cost (the $1,000 meets its own target at 43%). |

### 18.3 Known limitations of the simulation

**What the policies can't represent about real players**
- **They don't learn.** A real player replays, sees the day-31 rent coming, and banks for it. The policies play every
  run as a first run, so careful-player outcomes are a floor, and experienced players will do better.
- **Imperfect careful's slips are random coin flips** (30% / 20% / 15% a week) on busy or stressed days. Real slips
  cluster and come with mood. Tense evenings and missed weeks may come in streaks in play.
- **Value-based effect picks are myopic:** a fixed value per effect, L reliefs counted only above the floor. Players
  will value effects by feel, and the "sure buys" (headphones, the puppy class, the nook) may be skipped.
- **No policy reads the story text.** A real player reacts to the warning sign, her crunch and the rent reminder as
  scenes. The simulation treats them as numbers.
- **Normal difficulty only;** no Gentle/Hard presets (§11).
- **Greedy-optimal reads future offers;** it is a bound, not a player.

**Interpretation choices that matter most**
- The stress search's coordinate order and the noise rule: a different order could settle elsewhere. 16 of 28 values
  sit at guardrail edges, so the guardrails, not the targets, set much of the stress config.
- Week-5 S is measured at the end of the day before sleep. A different moment would change the "S above 30" row.
- Support conditions count closed weeks only (true in week 1).
- Goal-loss days (§13.2) use the definitions listed there. The book is "lost" when the remaining work no longer fits
  the policy's own book hours.

### 18.4 What the game must make visible for the balance to hold

The numbers hold only if the player can see these coming:
1. **The bill calendar,** above all **the day-31 rent.** It is the first crisis in 88–100% of the parents' runs
   for every policy. The day-26 rent reminder must be clear and early.
2. **The cash runway** (days of costs left). It costs +4 L a day below 14 days and is now the strongest daily L
   load, so the player must be able to tell when they cross it.
3. **The money-owed list:** who owes what and when it should arrive. Late payments (+3 L, +3 S) and the payment
   delays drive the cash path. Client C's 5-day payment for the commission must show before the day-40 decision.
4. **Her crunch weeks (4–5),** announced in advance: +3 L a day is the week-5 rise.
5. **The early-warning sign** (L rising fast). Its value is as information, since the response itself is weak.
6. **A day's planned hours against the busy-day line (11 h).** S rises 2 per hour over it, so a player must see when
   a plan tips over.
7. **The relationship weeks and the pet-care deficit count.** They decide whether the support events are earned:
   the player needs to know that keeping up with her and the creature pays off later.
8. **The book's remaining hours.** H is the most sensitive number (55 points). A player who can't judge the
   remaining work can't plan the book.
9. **The moving-in threshold** (cash ≥ $1,750 on day 40, cost $1,000), so the choice can be planned from week 5.

### 18.5 Risks to watch in playtesting

The most fragile parameters by the sensitivity sweep (§14; largest change in any player policy's parents' / best / good-or-better / stress-goal-missed share at ±25% or the listed sides):

| Parameter | Max swing |
|---|---|
| book remaining hours H | 55 pp |
| starting cash | 36 pp |
| rent | 30 pp |
| support: triggers (L 40, T 70) | 29 pp |
| week 5: commission words | 14 pp |
| effect sizes | 14 pp |
| finance-good bar | 14 pp |
| L load: her crunch | 14 pp |

- **H** (55 pp), **starting cash** (36 pp) and **rent** (30 pp) dominate: playtest the book pacing and the first
  month's cash first. A 25% error in either moves imperfect careful's good-or-better by 10–20 points.
- **The support triggers** (29 pp): when "she notices" fires matters more than how often. Watch for it firing
  before week 5.
- **Her crunch and the runway load** (14 and 12 pp): the stress goal's slope. Runway-low is at its guardrail edge.
- **The commission's size** (14 pp, for book-heavy): fixed at 6,000 words, but it decides how much week 5 costs a
  book-focused player.
