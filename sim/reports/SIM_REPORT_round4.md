# Paws & Paychecks: economy simulation report — round 4 (spec v0.5)

This report covers round 4 of the economy simulation, specified in `design/SIM_BASELINE.md` §10 (v0.5).
- **What ran:** six policies × {with effects, no effects} × {story job declinable, always taken}, plus client C's
  urgent commission always taken. Also:
  - three stress ↔ starting-cash cycles, then the H, cash re-check and CAT-price searches;
  - the failure and trap analysis with five rescue actions (§10);
  - a 38-row sensitivity sweep;
  - a re-run with the recommended overlay.
- **What's new in v0.5:**
  - three fixed week-5 events (client C's urgent commission, the creature's illness, her deadline evening);
  - new S drivers and the busy-day rule, and a daily cap on conversion into L;
  - tense evenings and an unsettled creature at high stress;
  - imperfect careful slips on busy days;
  - the reworked brunch, night owl and neighbor;
  - cash-safety valuation of effects.
- **Where things live:** economy numbers in `data/economy.yaml` (tuned values carry "[tuned round 4; spec X]"),
  player behaviour in `data/policies.yaml`, the recommended overlay in `data/economy.recommended.yaml`. Owner
  questions and interpretation choices are in §14.

**Headlines**
- **Tuned values:** starting cash **$1,400** (spec $1,500), **H = 57.5 h** (round 3: 62.5), CAT tool $55. The stress
  search moved 20 of 22 stress numbers, most of them to the edge of their grids (§1). The main variant meets
  **30 of 41** targets; with the recommended overlay, **31 of 41**.
- **Week 5 now bites everyone.** Imperfect and ideal careful have S above 30 on at least 3 days of week 5 in 64% and
  69% of runs (target ≥ 60%). Their median week-5 peak T is 62 and 61 (round 3: 30 and 28). The goal-loss table
  (§10.2) puts most of imperfect careful's lost pet, relationship and stress goals in week 5.
- **Imperfect careful is close to its targets:** best 34% (target 35–45%; 38% with the overlay), good or better 55%
  (70–80%; 61%), book finished 43%, parents 0%. Its weakest goal after the book is the pet (70%): it misses the
  illness care in 49% of runs, because a 0.5 h pet-care slip on an ill day counts double.
- **Average stress is still low for careful players:** T averages 15–17 (targets 25–40 and 15–35). Outside week 5
  their days have almost no S. The search pushed every load to its limit and still could not lift the average
  without breaking the stress-goal rows (§3, §14 issue 3).
- **Traps (§10.4):** high long-term stress (L ≥ 40) is the one real trap. Fewer than 20% of runs recover within a
  week, with or without a rescue action, for every policy that gets there: imperfect careful (13% of runs enter
  it before day 35), book-heavy (30%), grinder and careless. Cash states are not traps: low cash and deferred
  rent recover in 91–100% of runs.
- **Parents' endings** come from rent day (day 31) in almost every case. The usual chain is rent paid late →
  early payment → her loan → the floor on day 38–42 (§10.1).

Archived round-4 report (the current report is `SIM_REPORT.md`). It was produced by the round-4 code with `python -m sim.run --all` (2,000 seeds per policy and variant; deterministic per (config, policy, seed)). Earlier rounds: `SIM_REPORT_round1.md`, `SIM_REPORT_round2.md`, `SIM_REPORT_round3.md`.

Sections: 1 Tuning · 2 Endings and money tiers · 3 Stress · 4 Week 5 · 5 Money, stress, time · 6 Acceptance
targets · 7 Cash charts · 8 Effects · 9 Clients, story job, slips · 10 Failure and traps · 11 Sensitivity ·
12 Comparison with round 3 · 13 Recommended changes and re-run · 14 Open issues

## 1. Tuning: stress and cash (alternating), H, cash re-check, CAT price

- **Starting cash (after day-1 rent): $1,400** (after the cycles: $1,400).
- **Book: H = 57.5 hours** of hard chapters left (±5% per run: 54.6–60.4 h). With a whole book of 215 h (sim choice), the implied starting progress is **73%**.
- **CAT tool: $55/week.**
- **Stress/cash cycles: 3**; stopped because not stable after 3 cycles (the spec's maximum); the last cycle's values are used.

Order (§10.3): stress search ↔ starting-cash search until stable (at most 3 cycles) → H → starting cash again → CAT price. Stress numbers start from the v0.4 spec values (§7.1), not round 3's.

**Stress search.** One coordinate pass per cycle: each parameter in turn, in §7.6's suggested order, over the values listed, with the others fixed, at the cycle's current starting cash. Each point runs imperfect careful, ideal careful, book-heavy and grinder, with effects and the story job declinable, 600 seeds. A value is chosen by the smallest total distance to the eleven §7.6 targets (shares in points of 100%, stress levels in points of 100, days at T = 100 in points of 42), then by targets met, then by closeness to the current value.

**Cash search.** 800–2,400 in steps of 100; each point runs the five player policies, 2,000 seeds. Scored on the §9.3 rows except book-finish (H sets those), plus imperfect careful's low-point target: most met, then smallest distance, then lower cash.

### Cycle 1: stress pass at $1,500, then cash → $1,400

Stress parameters moved in this pass: `words`, `extra_care_hours`, `broken_night_hours`, `busy_day_hour`, `threshold`, `daily_cap`, `sleep_recovery_full`, `runway_very_low`, `rent_due`, `her_crunch_day`, `payment_arrives`, `book_milestone`, `her_good_week`, `tense_chance`, `tense_chance`.

| Parameter | Before | Chosen | Values tried | §7.6 met | Distance |
|---|---|---|---|---|---|
| `week5.urgent_commission.words` | 4000 | **6000** (moved) | 3000, 4000, 5000, 6000, 7000 | 4/11 | 1.541 |
| `week5.illness.extra_care_hours` | 1.5 | **3** (moved) | 1, 1.5, 2, 2.5, 3 | 4/11 | 1.355 |
| `week5.illness.broken_night_hours` | 2 | **4** (moved) | 1, 2, 3, 4 | 4/11 | 1.087 |
| `stress.short.busy_day_threshold` | 13 | **13** | 10, 11, 12, 13, 14 | 4/11 | 1.087 |
| `stress.short.busy_day_hour` | 1 | **4** (moved) | 1, 2, 3, 4 | 5/11 | 0.974 |
| `stress.conversion.threshold` | 60 | **45** (moved) | 40, 45, 50, 55, 60 | 5/11 | 0.965 |
| `stress.conversion.share` | 0.25 | **0.25** | 0.1, 0.25, 0.4, 0.5 | 5/11 | 0.965 |
| `stress.conversion.daily_cap` | 4 | **1** (moved) | 1, 2, 3, 4, 6, 8 | 5/11 | 0.821 |
| `stress.short.sleep_recovery_full` | 0.3 | **0.15** (moved) | 0.15, 0.2, 0.25, 0.3, 0.4 | 5/11 | 0.816 |
| `stress.short.sleep_recovery_short` | 0.15 | **0.15** | 0.05, 0.1, 0.15, 0.2, 0.25 | 5/11 | 0.816 |
| `stress.long.runway_low` | 1 | **1** | 0.5, 1, 2, 3 | 5/11 | 0.816 |
| `stress.long.runway_very_low` | 2 | **3** (moved) | 1, 2, 3, 4 | 5/11 | 0.809 |
| `stress.long.rent_due` | 2 | **8** (moved) | 1, 2, 4, 6, 8 | 6/11 | 0.758 |
| `stress.long.her_crunch_day` | 1 | **3** (moved) | 0.5, 1, 2, 3, 4 | 7/11 | 0.587 |
| `stress.long.payment_arrives` | -2 | **-3** (moved) | -3, -2, -1, -0.5 | 6/11 | 0.582 |
| `stress.long.book_milestone` | -8 | **-2** (moved) | -10, -8, -6, -4, -2 | 6/11 | 0.554 |
| `stress.long.her_good_week` | -3 | **0** (moved) | -4, -3, -2, -1, 0 | 6/11 | 0.518 |
| `stress.long.calm_day` | -1 | **-1** | -1, -0.5, 0 | 6/11 | 0.518 |
| `strain.tiers.0.tense_chance` | 0.25 | **0.15** (moved) | 0.15, 0.25, 0.35, 0.45 | 7/11 | 0.515 |
| `strain.tiers.1.tense_chance` | 0.4 | **0.6** (moved) | 0.3, 0.4, 0.5, 0.6 | 7/11 | 0.514 |
| `strain.tiers.0.pet_extra_hours` | 0.25 | **0.25** | 0.25, 0.5 | 7/11 | 0.514 |
| `strain.tiers.1.pet_extra_hours` | 0.5 | **0.5** | 0.5, 0.75, 1, 1.25 | 7/11 | 0.514 |

<details><summary>Cash search, cycle 1</summary>

| Start cash | Imp. careful parents (<=8%) | Imp. careful best (35-45%) | Imp. careful good+ (70-80%) | Imp. careful low d28-35 (>=60%) | Ideal careful parents (<=2%) | Book-heavy best (45-55%) | Book-heavy good (<=2%) | Book-heavy parents/poor (15-30%) | Grinder parents (<=5%) | Careless parents/poor (>=60%) | Met | Distance |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 800 | 3% | 15% | 38% | 66% | 2% | 6% | 0% | 72% | 57% | 95% | 9/14 | 1.845 |
| 900 | 2% | 18% | 42% | 60% | 1% | 11% | 0% | 60% | 38% | 93% | 9/14 | 1.405 |
| 1,000 | 1% | 20% | 46% | 61% | 1% | 17% | 0% | 49% | 21% | 91% | 9/14 | 1.026 |
| 1,100 | 1% | 20% | 49% | 62% | 0% | 24% | 0% | 39% | 10% | 89% | 9/14 | 0.706 |
| 1,200 | 1% | 21% | 51% | 63% | 0% | 32% | 0% | 33% | 4% | 86% | 10/14 | 0.479 |
| 1,300 | 0% | 22% | 53% | 61% | 0% | 44% | 0% | 24% | 1% | 82% | 11/14 | 0.321 |
| 1,400 **(chosen)** | 0% | 22% | 54% | 61% | 0% | 52% | 0% | 18% | 1% | 78% | 12/14 | 0.283 |
| 1,500 | 0% | 23% | 56% | 61% | 0% | 61% | 0% | 11% | 0% | 73% | 10/14 | 0.359 |
| 1,600 | 0% | 23% | 58% | 61% | 0% | 70% | 0% | 8% | 0% | 66% | 10/14 | 0.462 |
| 1,700 | 0% | 24% | 59% | 62% | 0% | 77% | 0% | 5% | 0% | 59% | 9/14 | 0.559 |
| 1,800 | 0% | 24% | 59% | 63% | 0% | 83% | 0% | 4% | 0% | 53% | 9/14 | 0.684 |
| 1,900 | 0% | 24% | 60% | 63% | 0% | 89% | 0% | 3% | 0% | 45% | 9/14 | 0.825 |
| 2,000 | 0% | 24% | 60% | 63% | 0% | 93% | 0% | 2% | 0% | 38% | 9/14 | 0.937 |
| 2,100 | 0% | 24% | 60% | 63% | 0% | 95% | 0% | 1% | 0% | 32% | 9/14 | 1.031 |
| 2,200 | 0% | 24% | 60% | 64% | 0% | 97% | 0% | 1% | 0% | 27% | 9/14 | 1.092 |
| 2,300 | 0% | 24% | 61% | 64% | 0% | 98% | 0% | 0% | 0% | 22% | 9/14 | 1.160 |
| 2,400 | 0% | 24% | 61% | 64% | 0% | 99% | 0% | 0% | 0% | 16% | 9/14 | 1.216 |

</details>

### Cycle 2: stress pass at $1,400, then cash → $1,500

Stress parameters moved in this pass: `words`, `busy_day_threshold`, `threshold`, `share`, `tense_chance`, `pet_extra_hours`.

| Parameter | Before | Chosen | Values tried | §7.6 met | Distance |
|---|---|---|---|---|---|
| `week5.urgent_commission.words` | 6000 | **7000** (moved) | 3000, 4000, 5000, 6000, 7000 | 5/11 | 0.515 |
| `week5.illness.extra_care_hours` | 3 | **3** | 1, 1.5, 2, 2.5, 3 | 5/11 | 0.515 |
| `week5.illness.broken_night_hours` | 4 | **4** | 1, 2, 3, 4 | 5/11 | 0.515 |
| `stress.short.busy_day_threshold` | 13 | **14** (moved) | 10, 11, 12, 13, 14 | 7/11 | 0.449 |
| `stress.short.busy_day_hour` | 4 | **4** | 1, 2, 3, 4 | 7/11 | 0.449 |
| `stress.conversion.threshold` | 45 | **40** (moved) | 40, 45, 50, 55, 60 | 7/11 | 0.448 |
| `stress.conversion.share` | 0.25 | **0.5** (moved) | 0.1, 0.25, 0.4, 0.5 | 7/11 | 0.447 |
| `stress.conversion.daily_cap` | 1 | **1** | 1, 2, 3, 4, 6, 8 | 7/11 | 0.447 |
| `stress.short.sleep_recovery_full` | 0.15 | **0.15** | 0.15, 0.2, 0.25, 0.3, 0.4 | 7/11 | 0.447 |
| `stress.short.sleep_recovery_short` | 0.15 | **0.15** | 0.05, 0.1, 0.15, 0.2, 0.25 | 7/11 | 0.447 |
| `stress.long.runway_low` | 1 | **1** | 0.5, 1, 2, 3 | 7/11 | 0.447 |
| `stress.long.runway_very_low` | 3 | **3** | 1, 2, 3, 4 | 7/11 | 0.447 |
| `stress.long.rent_due` | 8 | **8** | 1, 2, 4, 6, 8 | 7/11 | 0.447 |
| `stress.long.her_crunch_day` | 3 | **3** | 0.5, 1, 2, 3, 4 | 7/11 | 0.447 |
| `stress.long.payment_arrives` | -3 | **-3** | -3, -2, -1, -0.5 | 7/11 | 0.447 |
| `stress.long.book_milestone` | -2 | **-2** | -10, -8, -6, -4, -2 | 7/11 | 0.447 |
| `stress.long.her_good_week` | 0 | **0** | -4, -3, -2, -1, 0 | 7/11 | 0.447 |
| `stress.long.calm_day` | -1 | **-1** | -1, -0.5, 0 | 7/11 | 0.447 |
| `strain.tiers.0.tense_chance` | 0.15 | **0.45** (moved) | 0.15, 0.25, 0.35, 0.45 | 7/11 | 0.445 |
| `strain.tiers.1.tense_chance` | 0.6 | **0.6** | 0.3, 0.4, 0.5, 0.6 | 7/11 | 0.445 |
| `strain.tiers.0.pet_extra_hours` | 0.25 | **0.5** (moved) | 0.25, 0.5 | 7/11 | 0.444 |
| `strain.tiers.1.pet_extra_hours` | 0.5 | **0.5** | 0.5, 0.75, 1, 1.25 | 7/11 | 0.444 |

<details><summary>Cash search, cycle 2</summary>

| Start cash | Imp. careful parents (<=8%) | Imp. careful best (35-45%) | Imp. careful good+ (70-80%) | Imp. careful low d28-35 (>=60%) | Ideal careful parents (<=2%) | Book-heavy best (45-55%) | Book-heavy good (<=2%) | Book-heavy parents/poor (15-30%) | Grinder parents (<=5%) | Careless parents/poor (>=60%) | Met | Distance |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 800 | 3% | 17% | 40% | 66% | 2% | 4% | 0% | 74% | 47% | 95% | 9/14 | 1.750 |
| 900 | 2% | 21% | 45% | 60% | 1% | 8% | 0% | 62% | 28% | 92% | 9/14 | 1.304 |
| 1,000 | 1% | 23% | 49% | 61% | 1% | 12% | 0% | 51% | 14% | 91% | 9/14 | 0.960 |
| 1,100 | 1% | 24% | 52% | 62% | 0% | 18% | 0% | 42% | 6% | 88% | 9/14 | 0.701 |
| 1,200 | 1% | 25% | 54% | 63% | 0% | 25% | 0% | 34% | 2% | 86% | 10/14 | 0.504 |
| 1,300 | 0% | 25% | 55% | 61% | 0% | 34% | 0% | 26% | 1% | 82% | 11/14 | 0.358 |
| 1,400 | 0% | 26% | 57% | 61% | 0% | 43% | 0% | 20% | 0% | 77% | 11/14 | 0.239 |
| 1,500 **(chosen)** | 0% | 26% | 59% | 62% | 0% | 52% | 0% | 14% | 0% | 72% | 11/14 | 0.213 |
| 1,600 | 0% | 26% | 60% | 61% | 0% | 62% | 0% | 10% | 0% | 66% | 10/14 | 0.302 |
| 1,700 | 0% | 26% | 61% | 62% | 0% | 70% | 0% | 7% | 0% | 58% | 9/14 | 0.426 |
| 1,800 | 0% | 27% | 62% | 63% | 0% | 78% | 0% | 4% | 0% | 53% | 9/14 | 0.578 |
| 1,900 | 0% | 27% | 62% | 63% | 0% | 84% | 0% | 3% | 0% | 45% | 9/14 | 0.722 |
| 2,000 | 0% | 27% | 63% | 63% | 0% | 89% | 0% | 2% | 0% | 38% | 9/14 | 0.845 |
| 2,100 | 0% | 27% | 63% | 63% | 0% | 93% | 0% | 1% | 0% | 31% | 9/14 | 0.952 |
| 2,200 | 0% | 27% | 63% | 64% | 0% | 95% | 0% | 1% | 0% | 27% | 9/14 | 1.020 |
| 2,300 | 0% | 27% | 63% | 64% | 0% | 97% | 0% | 0% | 0% | 22% | 9/14 | 1.097 |
| 2,400 | 0% | 28% | 63% | 64% | 0% | 99% | 0% | 0% | 0% | 16% | 9/14 | 1.164 |

</details>

### Cycle 3: stress pass at $1,500, then cash → $1,400

Stress parameters moved in this pass: `words`, `threshold`, `sleep_recovery_short`, `runway_low`, `runway_very_low`, `payment_arrives`, `pet_extra_hours`.

| Parameter | Before | Chosen | Values tried | §7.6 met | Distance |
|---|---|---|---|---|---|
| `week5.urgent_commission.words` | 7000 | **6000** (moved) | 3000, 4000, 5000, 6000, 7000 | 7/11 | 0.465 |
| `week5.illness.extra_care_hours` | 3 | **3** | 1, 1.5, 2, 2.5, 3 | 7/11 | 0.465 |
| `week5.illness.broken_night_hours` | 4 | **4** | 1, 2, 3, 4 | 7/11 | 0.465 |
| `stress.short.busy_day_threshold` | 14 | **14** | 10, 11, 12, 13, 14 | 7/11 | 0.465 |
| `stress.short.busy_day_hour` | 4 | **4** | 1, 2, 3, 4 | 7/11 | 0.465 |
| `stress.conversion.threshold` | 40 | **45** (moved) | 40, 45, 50, 55, 60 | 7/11 | 0.443 |
| `stress.conversion.share` | 0.5 | **0.5** | 0.1, 0.25, 0.4, 0.5 | 7/11 | 0.443 |
| `stress.conversion.daily_cap` | 1 | **1** | 1, 2, 3, 4, 6, 8 | 7/11 | 0.443 |
| `stress.short.sleep_recovery_full` | 0.15 | **0.15** | 0.15, 0.2, 0.25, 0.3, 0.4 | 7/11 | 0.443 |
| `stress.short.sleep_recovery_short` | 0.15 | **0.2** (moved) | 0.05, 0.1, 0.15, 0.2, 0.25 | 6/11 | 0.436 |
| `stress.long.runway_low` | 1 | **3** (moved) | 0.5, 1, 2, 3 | 6/11 | 0.411 |
| `stress.long.runway_very_low` | 3 | **4** (moved) | 1, 2, 3, 4 | 7/11 | 0.390 |
| `stress.long.rent_due` | 8 | **8** | 1, 2, 4, 6, 8 | 7/11 | 0.390 |
| `stress.long.her_crunch_day` | 3 | **3** | 0.5, 1, 2, 3, 4 | 7/11 | 0.390 |
| `stress.long.payment_arrives` | -3 | **-2** (moved) | -3, -2, -1, -0.5 | 7/11 | 0.367 |
| `stress.long.book_milestone` | -2 | **-2** | -10, -8, -6, -4, -2 | 7/11 | 0.367 |
| `stress.long.her_good_week` | 0 | **0** | -4, -3, -2, -1, 0 | 7/11 | 0.367 |
| `stress.long.calm_day` | -1 | **-1** | -1, -0.5, 0 | 7/11 | 0.367 |
| `strain.tiers.0.tense_chance` | 0.45 | **0.45** | 0.15, 0.25, 0.35, 0.45 | 7/11 | 0.367 |
| `strain.tiers.1.tense_chance` | 0.6 | **0.6** | 0.3, 0.4, 0.5, 0.6 | 7/11 | 0.367 |
| `strain.tiers.0.pet_extra_hours` | 0.5 | **0.5** | 0.25, 0.5 | 7/11 | 0.367 |
| `strain.tiers.1.pet_extra_hours` | 0.5 | **1.25** (moved) | 0.5, 0.75, 1, 1.25 | 7/11 | 0.367 |

<details><summary>Cash search, cycle 3</summary>

| Start cash | Imp. careful parents (<=8%) | Imp. careful best (35-45%) | Imp. careful good+ (70-80%) | Imp. careful low d28-35 (>=60%) | Ideal careful parents (<=2%) | Book-heavy best (45-55%) | Book-heavy good (<=2%) | Book-heavy parents/poor (15-30%) | Grinder parents (<=5%) | Careless parents/poor (>=60%) | Met | Distance |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 800 | 4% | 10% | 23% | 65% | 2% | 2% | 0% | 78% | 56% | 96% | 8/14 | 2.136 |
| 900 | 2% | 14% | 30% | 60% | 1% | 5% | 0% | 65% | 37% | 94% | 8/14 | 1.683 |
| 1,000 | 1% | 17% | 38% | 61% | 1% | 11% | 0% | 53% | 20% | 92% | 9/14 | 1.227 |
| 1,100 | 1% | 19% | 44% | 62% | 0% | 17% | 0% | 41% | 10% | 90% | 9/14 | 0.874 |
| 1,200 | 1% | 20% | 49% | 63% | 0% | 27% | 0% | 34% | 5% | 87% | 10/14 | 0.575 |
| 1,300 | 0% | 21% | 52% | 61% | 0% | 37% | 0% | 25% | 2% | 84% | 11/14 | 0.395 |
| 1,400 **(chosen)** | 0% | 23% | 55% | 61% | 0% | 46% | 0% | 18% | 1% | 79% | 12/14 | 0.271 |
| 1,500 | 0% | 23% | 57% | 62% | 0% | 55% | 0% | 11% | 0% | 74% | 11/14 | 0.290 |
| 1,600 | 0% | 23% | 59% | 61% | 0% | 64% | 0% | 8% | 0% | 67% | 10/14 | 0.384 |
| 1,700 | 0% | 24% | 61% | 62% | 0% | 72% | 0% | 6% | 0% | 60% | 10/14 | 0.465 |
| 1,800 | 0% | 24% | 62% | 63% | 0% | 79% | 0% | 4% | 0% | 54% | 9/14 | 0.599 |
| 1,900 | 0% | 24% | 63% | 63% | 0% | 86% | 0% | 2% | 0% | 46% | 9/14 | 0.746 |
| 2,000 | 0% | 24% | 63% | 63% | 0% | 90% | 0% | 2% | 0% | 39% | 9/14 | 0.869 |
| 2,100 | 0% | 24% | 64% | 64% | 0% | 93% | 0% | 1% | 0% | 33% | 9/14 | 0.964 |
| 2,200 | 0% | 25% | 64% | 64% | 0% | 95% | 0% | 1% | 0% | 28% | 9/14 | 1.031 |
| 2,300 | 0% | 25% | 64% | 64% | 0% | 97% | 0% | 0% | 0% | 23% | 9/14 | 1.104 |
| 2,400 | 0% | 25% | 64% | 64% | 0% | 98% | 0% | 0% | 0% | 17% | 9/14 | 1.164 |

</details>

**Reading the cycles.**
- **No cycle was stable.** The starting cash swung 1,400 → 1,500 → 1,400. In each pass a few stress numbers moved
  by small score gains, often at the third decimal: the score surface is flat near the optimum. The last cycle's
  values are used, as §10.3 says.
- **Most chosen values sit at the edge of their grids:** commission words 6,000 (up to 7,000 was tried), illness care
  3 h (top), broken night 4 h (top), busy-day S 4 per hour (top), conversion daily cap 1 (bottom), full-night
  recovery 0.15 (bottom), rent due +8 L (top), runway +3 / +4 L, her good week 0, book milestone −2.
  The search adds load wherever it can, because the average-T rows are far below target. It stops when the
  stress-goal rows start to fail.

### H (starting cash $1,400); target: imperfect careful finishes ~40–50% (aim 45%)

| H (hours) | Imp. careful finishes | Imp. careful near-finished | Imp. careful best | Imp. careful good+ | Ideal careful finishes | Book-heavy finishes | Book-heavy best |
|---|---|---|---|---|---|---|---|
| 50 | 69% | 19% | 46% | 55% | 86% | 100% | 46% |
| 52.5 | 62% | 23% | 44% | 55% | 79% | 100% | 46% |
| 55 | 52% | 28% | 39% | 55% | 69% | 100% | 46% |
| 57.5 **(chosen)** | 43% | 32% | 34% | 55% | 58% | 100% | 46% |
| 60 | 34% | 36% | 28% | 55% | 48% | 100% | 46% |
| 62.5 | 26% | 36% | 23% | 55% | 39% | 100% | 46% |
| 65 | 18% | 36% | 16% | 55% | 28% | 100% | 46% |
| 67.5 | 9% | 37% | 9% | 55% | 17% | 100% | 46% |
| 70 | 5% | 34% | 4% | 54% | 7% | 100% | 46% |
| 72.5 | 2% | 30% | 2% | 54% | 4% | 100% | 45% |
| 75 | 0% | 25% | 0% | 53% | 1% | 100% | 42% |
| 77.5 | 0% | 18% | 0% | 53% | 0% | 100% | 40% |
| 80 | 0% | 12% | 0% | 53% | 0% | 100% | 40% |

### Starting cash, re-check (H = 57.5)

| Start cash | Imp. careful parents (<=8%) | Imp. careful best (35-45%) | Imp. careful good+ (70-80%) | Imp. careful low d28-35 (>=60%) | Ideal careful parents (<=2%) | Book-heavy best (45-55%) | Book-heavy good (<=2%) | Book-heavy parents/poor (15-30%) | Grinder parents (<=5%) | Careless parents/poor (>=60%) | Met | Distance |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 800 | 3% | 15% | 23% | 65% | 2% | 2% | 0% | 78% | 56% | 96% | 9/14 | 2.076 |
| 900 | 2% | 20% | 30% | 59% | 1% | 6% | 0% | 65% | 37% | 94% | 8/14 | 1.620 |
| 1,000 | 2% | 25% | 38% | 60% | 0% | 11% | 0% | 53% | 20% | 92% | 9/14 | 1.140 |
| 1,100 | 1% | 28% | 44% | 62% | 0% | 18% | 0% | 41% | 10% | 90% | 9/14 | 0.770 |
| 1,200 | 0% | 31% | 49% | 62% | 0% | 27% | 0% | 33% | 5% | 87% | 10/14 | 0.460 |
| 1,300 | 0% | 33% | 52% | 61% | 0% | 37% | 0% | 25% | 2% | 83% | 11/14 | 0.278 |
| 1,400 **(chosen)** | 0% | 34% | 55% | 61% | 0% | 46% | 0% | 18% | 1% | 79% | 12/14 | 0.153 |
| 1,500 | 0% | 36% | 57% | 61% | 0% | 55% | 0% | 12% | 0% | 74% | 12/14 | 0.165 |
| 1,600 | 0% | 37% | 59% | 61% | 0% | 65% | 0% | 8% | 0% | 67% | 11/14 | 0.276 |
| 1,700 | 0% | 38% | 61% | 62% | 0% | 72% | 0% | 6% | 0% | 60% | 11/14 | 0.358 |
| 1,800 | 0% | 39% | 62% | 62% | 0% | 79% | 0% | 4% | 0% | 54% | 10/14 | 0.489 |
| 1,900 | 0% | 39% | 63% | 62% | 0% | 86% | 0% | 2% | 0% | 47% | 10/14 | 0.640 |
| 2,000 | 0% | 39% | 63% | 63% | 0% | 91% | 0% | 2% | 0% | 39% | 10/14 | 0.766 |
| 2,100 | 0% | 39% | 64% | 63% | 0% | 93% | 0% | 1% | 0% | 33% | 10/14 | 0.860 |
| 2,200 | 0% | 40% | 64% | 64% | 0% | 95% | 0% | 1% | 0% | 28% | 10/14 | 0.929 |
| 2,300 | 0% | 40% | 64% | 64% | 0% | 97% | 0% | 0% | 0% | 23% | 10/14 | 1.002 |
| 2,400 | 0% | 40% | 64% | 64% | 0% | 98% | 0% | 0% | 0% | 17% | 10/14 | 1.064 |

### CAT-tool price; target: imperfect careful picks it 40–60% of the time when offered

| Price/week | Imp. careful pick rate |
|---|---|
| $30 | 89% |
| $35 | 79% |
| $40 | 76% |
| $45 | 71% |
| $50 | 62% |
| $55 **(chosen)** | 44% |
| $60 | 39% |
| $65 | 33% |
| $70 | 21% |
| $75 | 7% |
| $80 | 0% |
| $85 | 0% |
| $90 | 0% |
| $95 | 0% |
| $100 | 0% |

### All searched values: start, tuned, and round 3

Bold = moved by the round-4 tuning. Round 3's tuned values are for comparison only (v0.5 restarts from the spec values).

| Config key | Start of search (v0.4 spec / v0.5) | Tuned (round 4) | Round 3 tuned |
|---|---|---|---|
| `week5.urgent_commission.words` | 4000 | **6000** | - |
| `week5.illness.extra_care_hours` | 1.5 | **3** | - |
| `week5.illness.broken_night_hours` | 2 | **4** | - |
| `stress.short.busy_day_threshold` | 13 | **14** | - |
| `stress.short.busy_day_hour` | 1 | **4** | - |
| `stress.conversion.threshold` | 60 | **45** | 40 |
| `stress.conversion.share` | 0.25 | **0.5** | 0.5 |
| `stress.conversion.daily_cap` | 4 | **1** | - |
| `stress.short.sleep_recovery_full` | 0.3 | **0.15** | 0.4 |
| `stress.short.sleep_recovery_short` | 0.15 | **0.2** | 0.1 |
| `stress.long.runway_low` | 1 | **3** | 2 |
| `stress.long.runway_very_low` | 2 | **4** | 3 |
| `stress.long.rent_due` | 2 | **8** | 6 |
| `stress.long.her_crunch_day` | 1 | **3** | 4 |
| `stress.long.payment_arrives` | -2 | -2 | -0.5 |
| `stress.long.book_milestone` | -8 | **-2** | -10 |
| `stress.long.her_good_week` | -3 | **0** | -3 |
| `stress.long.calm_day` | -1 | -1 | -1 |
| `strain.tiers.0.tense_chance` | 0.25 | **0.45** | - |
| `strain.tiers.1.tense_chance` | 0.4 | **0.6** | - |
| `strain.tiers.0.pet_extra_hours` | 0.25 | **0.5** | - |
| `strain.tiers.1.pet_extra_hours` | 0.5 | **1.25** | - |
| `start.cash` | 1500 | **1400** | 1500 |
| `book.remaining_hours` | 62.5 | **57.5** | 62.5 |
| `effects.pool.cat_tool.price_per_week` | 55 | 55 | 55 |

- **Starting cash $1,400** is the round-3 trade-off again: book-heavy's best ending (53% at $1,400, 62% at $1,500)
  against its parents-or-poor share (17% / 11%; band 15–30%).
- **H = 57.5 h** gives imperfect careful a 43% book finish (target 40–50%). Ideal careful finishes in 58%.
- **CAT tool:** $55 still gives a 44% pick rate (target 40–60%).

## 2. Endings and money tiers

Tier shares of all runs; goal rates over all runs (a parents' run is measured up to its last day). "Most missed" counts runs that did not end with the parents. *Greedy-optimal is search-based and reads the run's future offers.

### With effects, story job declinable (main)

| Policy | Best | Good | Mixed | Hard | Parents | Good or better | Goal: pet | Goal: relationship | Goal: book | Goal: stress | Goal: finances | Most missed goal (share of all runs) | Book near-finished |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 34% | 21% | 29% | 15% | 0% | 55% | 70% | 80% | 43% | 83% | 99% | book (57%) | 32% |
| Ideal careful | 56% | 34% | 8% | 3% | 0% | 90% | 100% | 97% | 58% | 90% | 99% | book (42%) | 30% |
| Book-heavy | 46% | 0% | 46% | 4% | 4% | 46% | 100% | 94% | 100% | 57% | 57% | stress (39%) | 0% |
| Grinder | 0% | 0% | 0% | 99% | 1% | 0% | 0% | 0% | 0% | 0% | 96% | book (99%) | 0% |
| Careless | 0% | 0% | 0% | 38% | 62% | 0% | 0% | 0% | 0% | 1% | 8% | book (38%) | 0% |
| Greedy-optimal* | 0% | 0% | 0% | 99% | 1% | 0% | 0% | 0% | 0% | 0% | 98% | book (99%) | 0% |

Money tiers (with effects, story job declinable): good = no debt and end value ≥ $750; okay = no debt, less; poor = a loan or deferred rent still open on day 42.

| Policy | Money: good | Money: okay | Money: poor | Money: parents | Parents or poor | Loan taken | Loan after day 35 | Loan open on day 42 |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 99% | 0% | 0% | 0% | 1% | 1% | 1% | 0% |
| Ideal careful | 99% | 0% | 0% | 0% | 0% | 1% | 1% | 0% |
| Book-heavy | 57% | 25% | 14% | 4% | 18% | 21% | 21% | 14% |
| Grinder | 96% | 2% | 1% | 1% | 2% | 2% | 2% | 1% |
| Careless | 8% | 14% | 17% | 62% | 79% | 81% | 74% | 17% |
| Greedy-optimal* | 98% | 0% | 0% | 1% | 1% | 3% | 2% | 0% |

### With effects, story job always taken

| Policy | Best | Good | Mixed | Hard | Parents | Good or better | Goal: pet | Goal: relationship | Goal: book | Goal: stress | Goal: finances | Most missed goal (share of all runs) | Book near-finished |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 31% | 23% | 30% | 16% | 0% | 53% | 68% | 78% | 38% | 83% | 99% | book (62%) | 32% |
| Ideal careful | 50% | 39% | 7% | 3% | 0% | 90% | 100% | 97% | 53% | 90% | 99% | book (47%) | 33% |
| Book-heavy | 48% | 0% | 44% | 4% | 4% | 48% | 100% | 94% | 100% | 59% | 59% | stress (37%) | 0% |
| Grinder | 0% | 0% | 0% | 100% | 0% | 0% | 0% | 0% | 0% | 0% | 96% | book (100%) | 0% |
| Careless | 0% | 0% | 0% | 40% | 60% | 0% | 0% | 0% | 0% | 1% | 7% | book (40%) | 0% |
| Greedy-optimal* | 0% | 0% | 0% | 99% | 1% | 0% | 0% | 0% | 0% | 0% | 99% | book (99%) | 0% |

Money tiers (with effects, story job always taken): good = no debt and end value ≥ $750; okay = no debt, less; poor = a loan or deferred rent still open on day 42.

| Policy | Money: good | Money: okay | Money: poor | Money: parents | Parents or poor | Loan taken | Loan after day 35 | Loan open on day 42 |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 99% | 0% | 0% | 0% | 0% | 1% | 1% | 0% |
| Ideal careful | 99% | 0% | 0% | 0% | 0% | 1% | 1% | 0% |
| Book-heavy | 59% | 24% | 13% | 4% | 17% | 20% | 20% | 13% |
| Grinder | 96% | 2% | 1% | 0% | 2% | 2% | 2% | 1% |
| Careless | 7% | 14% | 19% | 60% | 79% | 81% | 75% | 19% |
| Greedy-optimal* | 99% | 0% | 0% | 1% | 1% | 2% | 1% | 0% |

- **Ideal careful** reaches a good or better ending in 90% of runs. Its book (58%) is the only goal it misses often.
- **Book-heavy** is at 46% best (target 45–55%). It loses the stress goal (57%) as often as money (57% good). The two
  go together: rent and runway now add +8 and +3/+4 L per day, and book-heavy is the one careful-type policy
  whose cash runs low (§10.3: L ≥ 40 is a trap for it).
- **Grinder and greedy-optimal** end "hard" in 99% of runs, with money good in 96–98%. They never reach good or
  better because the book is never written, as designed.
- **Careless** ends with the parents in 62% of runs (round 3: 57%).

## 3. Stress (two layers)

S = short-term, L = long-term, T = min(100, S + L), all at the end of the day before the night's sleep. "Peak T d29-35" = each run's highest T in the convergence week; the table shows the median over runs. "Conversion days" = days on which S above the threshold moved into L.

![Stress over time](charts/stress_over_time_round4.png)

### Per policy (with effects, story job declinable)

| Policy | Average T | Peak T d29-35 (median) | L on day 42 (median) | L >= 40 on day 42 | Days T > 70 | Days at T = 100 (median) | Avg T d36-42 | Conversion days | Conversion-cap days | S moved into L | Illness days | Stress goal met |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 16.7 | 62 | 18 | 16% | 1.8 | 0 | 31 | 1.2 | 1.1 | 1.1 | 0.07 | 83% |
| Ideal careful | 14.6 | 61 | 12 | 10% | 1.3 | 0 | 24 | 1.4 | 1.3 | 1.3 | 0.06 | 90% |
| Book-heavy | 15.3 | 50 | 35 | 44% | 2.0 | 0 | 40 | 0.0 | 0.0 | 0.0 | 0.11 | 57% |
| Grinder | 72.5 | 100 | 83 | 99% | 22.0 | 13 | 99 | 20.9 | 20.0 | 20.2 | 2.50 | 0% |
| Careless | 34.0 | 99 | 99 | 99% | 9.3 | 3 | 93 | 0.6 | 0.5 | 0.5 | 0.73 | 1% |

### §7.6 stress targets: 5/11 met

| Policy | Target | Result | Met |
|---|---|---|---|
| Imperfect careful | Average T over the run 25-40 | 16.7 | **no** |
| Imperfect careful | Median peak T in days 29-35 55-75 | 62.1 | yes |
| Imperfect careful | Misses the stress goal in 10-15% of runs | 16.7% | **no** |
| Imperfect careful | S above 30 on >= 3 days of week 5 in >= 60% of runs | 63.5% | yes |
| Ideal careful | Average T 15-35 | 14.6 | **no** |
| Ideal careful | Meets the stress goal in >= 90% of runs | 89.5% | **no** |
| Book-heavy | Average T 20-40 | 15.3 | **no** |
| Grinder | Average T 60-85 | 72.5 | yes |
| Grinder | L >= 40 on day 42 in >= 80% of runs | 98.8% | yes |
| Grinder | Fails the stress goal in >= 80% of runs | 99.9% | yes |
| Grinder | Median days at T = 100 <= 5 (no plateau) | 13 days | **no** |

### What moves L: events per run

Situation drivers (runway, rent due, crunch, loan open, pet deficit, sustained S, calm days) are not events and are not in this table.

| L event (sum per run, mean) | Imperfect careful | Ideal careful | Book-heavy | Grinder | Careless |
|---|---|---|---|---|---|
| book_milestone | -4.7 | -5.1 | -6.0 | +0.0 | -0.2 |
| brunch | +0.0 | +0.0 | +0.0 | +0.0 | -0.4 |
| her_deadline_missed | +1.2 | +0.0 | +0.0 | +0.0 | +2.6 |
| her_good_week | +0.0 | +0.0 | +0.0 | +0.0 | +0.0 |
| her_week_missed | +7.2 | +5.8 | +1.5 | +33.5 | +25.2 |
| loan_repaid | -0.0 | -0.0 | -0.3 | -0.0 | -0.4 |
| payment | -35.9 | -36.4 | -29.5 | -44.7 | -27.6 |
| payment_late | +8.1 | +8.3 | +6.1 | +10.6 | +5.8 |
| pe_switch | +5.0 | +5.0 | +5.0 | +5.0 | +5.0 |
| pet_bill_paid | -4.0 | -4.0 | -4.0 | -4.0 | -4.0 |
| pet_event_start | +8.0 | +8.0 | +8.0 | +8.0 | +8.0 |
| rent_paid | -5.0 | -5.0 | -5.0 | -5.0 | -5.0 |
| skip | -6.3 | -6.6 | -8.8 | -15.3 | +0.0 |
| tense_evening | +0.4 | +0.4 | +0.6 | +1.7 | +1.3 |
| urgent_declined | +1.3 | +1.2 | +2.1 | +2.1 | +1.2 |

### New S events (v0.5): sum per run

Borrowing's +10 S is applied directly and not listed.

| S event (sum per run, mean) | Imperfect careful | Ideal careful | Book-heavy | Grinder | Careless |
|---|---|---|---|---|---|
| payment_late | +8.1 | +8.3 | +6.1 | +10.6 | +5.8 |
| pet_ill | +6.0 | +6.0 | +6.0 | +6.0 | +6.0 |
| tense_evening | +1.3 | +1.1 | +1.9 | +5.2 | +3.9 |

- **Two different shapes.** Careful players' T is near zero until week 5, peaks around 60 on days 30–33, and
  falls back by day 35. The grinder climbs from week 2 and stays near 100 (13 days at T = 100, median; target ≤ 5).
- **Conversion barely happens for careful players** (1.1–1.4 days per run). With the daily cap at 1, it caps the
  grinder's L gain but doesn't stop its plateau: the grinder's median S alone is 96–99 on days 31–33.
- **What moves L:** payments (−36 per run) and skips (−6) on the relief side; late payments (+8), the illness
  start (+8) and missed weeks with her on the load side. A missed deadline evening adds +1.2 L per imperfect
  careful run on average (it misses the evening in 29% of runs).

## 4. Week 5: the convergence week

### The fixed events: met / refused / missed (share of all runs)

The urgent commission is "met" when it is delivered by the end of day 32 and "missed" when it is late or never delivered. The illness care is "missed" if any day of 30–33 is a pet-care deficit day. Her deadline evening is "missed" when he spends less than 2 h with her that evening. A run that ended with the parents before the event counts in none of the three.

| Policy | Client C's urgent commission (met / refused / missed) | The creature's illness care (days 30-33) (met / refused / missed) | Her deadline evening (day 32) (met / refused / missed) |
|---|---|---|---|
| Imperfect careful | 53% / 33% / 14% | 51% / 0% / 49% | 71% / 0% / 29% |
| Ideal careful | 54% / 30% / 15% | 100% / 0% / 0% | 100% / 0% / 0% |
| Book-heavy | 33% / 52% / 15% | 100% / 0% / 0% | 100% / 0% / 0% |
| Grinder | 12% / 54% / 35% | 12% / 0% / 88% | 100% / 0% / 0% |
| Careless | 0% / 30% / 70% | 16% / 0% / 84% | 35% / 0% / 65% |
| Greedy-optimal* | 65% / 14% / 21% | 0% / 0% / 100% | 0% / 0% / 100% |

### Declinable vs. always taken (client C's urgent commission)

| Policy | Accepts it (declinable) | Best | Good or better | Parents' ending | Stress goal met | Peak T d29-35 (median) |
|---|---|---|---|---|---|---|
| Imperfect careful | 67% | 34% → 24% | 55% → 49% | 0% → 0% | 83% → 78% | 62 → 72 |
| Ideal careful | 70% | 56% → 43% | 90% → 87% | 0% → 0% | 90% → 87% | 61 → 70 |
| Book-heavy | 48% | 46% → 52% | 46% → 52% | 4% → 4% | 57% → 58% | 50 → 54 |
| Grinder | 46% | 0% → 0% | 0% → 0% | 1% → 0% | 0% → 0% | 100 → 100 |
| Careless | 70% | 0% → 0% | 0% → 0% | 62% → 62% | 1% → 1% | 99 → 99 |
| Greedy-optimal* | 86% | 0% → 0% | 0% → 0% | 1% → 1% | 0% → 0% | 100 → 100 |

### Short-term stress S on each day of week 5 (median / 90th percentile)

End of day, before the night's sleep. Target (§7.6): imperfect careful has S above 30 on at least 3 days of week 5 in ≥ 60% of runs (last column).

| Policy | d29 | d30 | d31 | d32 | d33 | d34 | d35 | S > 30 on >= 3 days |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 4 / 8 | 38 / 48 | 40 / 56 | 37 / 55 | 29 / 51 | 6 / 37 | 0 / 28 | 64% |
| Ideal careful | 4 / 8 | 40 / 50 | 43 / 57 | 40 / 56 | 30 / 52 | 5 / 37 | 0 / 28 | 69% |
| Book-heavy | 0 / 2 | 26 / 34 | 20 / 37 | 12 / 31 | 0 / 19 | 0 / 0 | 0 / 0 | 11% |
| Grinder | 44 / 66 | 85 / 99 | 96 / 99 | 99 / 99 | 99 / 99 | 84 / 95 | 70 / 83 | 100% |
| Careless | 1 / 12 | 31 / 44 | 34 / 51 | 32 / 48 | 26 / 43 | 12 / 30 | 5 / 24 | 49% |
| Greedy-optimal* | 20 / 44 | 52 / 75 | 55 / 83 | 56 / 86 | 54 / 84 | 43 / 71 | 33 / 58 | 90% |

### Strain on her and the creature (§7.7), per run

"Weeks lost to tense evenings" = relationship weeks that would have been met if tense evenings had counted in full. "Busy days" = days with planned obligations over the busy-day threshold.

| Policy | Tense evenings | ...per week (wk1-6) | Weeks lost to tense evenings | Unsettled-creature days | Busy days | Relationship weeks missed |
|---|---|---|---|---|---|---|
| Imperfect careful | 0.44 | 0.00 / 0.00 / 0.00 / 0.00 / 0.25 / 0.19 | 0.05 | 2.0 | 1.7 | 1.21 |
| Ideal careful | 0.36 | 0.00 / 0.00 / 0.00 / 0.00 / 0.22 / 0.14 | 0.03 | 1.4 | 2.0 | 0.96 |
| Book-heavy | 0.63 | 0.00 / 0.00 / 0.00 / 0.00 / 0.18 / 0.44 | 0.20 | 2.3 | 0.5 | 0.25 |
| Grinder | 1.72 | 0.01 / 0.07 / 0.15 / 0.18 / 0.75 / 0.56 | 0.04 | 21.4 | 13.1 | 5.58 |
| Careless | 1.31 | 0.00 / 0.00 / 0.00 / 0.00 / 0.39 / 0.92 | 0.11 | 9.3 | 0.4 | 4.20 |
| Greedy-optimal* | 0.00 | 0.00 / 0.00 / 0.00 / 0.00 / 0.00 / 0.00 | 0.00 | 20.1 | 0.6 | 5.99 |

- **Urgent commission:** imperfect careful accepts it in 67% of runs (target 50–80%). Taking it always costs ideal
  careful 13 points of best ending (56% → 43%), and imperfect careful 10 (34% → 24%). The +25% rate doesn't pay
  for the week-5 hours. Book-heavy declines it in 52% of runs and gains when forced (46% → 52%), because the extra
  money helps the goal it misses most.
- **Illness care** is met by every careful-type policy except imperfect careful (51%). Its 20% chance to drop
  0.5 h of care is enough to miss a weighted day.
- **Her deadline evening** (day 32, see §14 issue 1) is met in 100% by ideal careful and book-heavy. Imperfect
  careful misses it in 29%: its 30% chance to skip an evening with her under pressure applies on that day too.
- **Strain is small for careful players** (0.4 tense evenings per run, all in weeks 5–6). It rarely costs a whole week
  (0.05 weeks per run). It's large only for the grinder (1.7 tense evenings, 21 unsettled-creature days).

## 5. Money, stress, time: summary per policy

Means or shares over runs unless marked median. "End value" = cash + 0.9 × receivables − debts.

### With effects, story job declinable (main)

| Policy | Parents' ending (day, median) | via loan / floor | Crisis | Loan taken (repaid on time) | Lowest cash (median) | Low in d28-35 | End value median (p10 / p90) | Money good / okay / poor | Average T | Rel. weeks missed | Pet deficit days (weighted) | Book milestones | Book hours | Effects held | Paid hours | Jobs done | Jobs late | Story job taken |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 0% (41) | 0% / 0% | 24% | 1% (45%) | 371 | 61% | 2,561 (1,736 / 3,350) | 99% / 0% / 0% | 17 | 1.2 | 3.5 | 2.35 | 52 | 8.9 | 199 | 18.0 | 0.4 | 91% |
| Ideal careful | 0% (42) | 0% / 0% | 21% | 1% (53%) | 402 | 59% | 2,611 (1,852 / 3,396) | 99% / 0% / 0% | 15 | 1.0 | 0.0 | 2.57 | 55 | 9.1 | 192 | 18.4 | 0.3 | 92% |
| Book-heavy | 4% (41) | 0% / 4% | 78% | 21% (16%) | -277 | 92% | 865 (80 / 1,541) | 57% / 25% / 14% | 15 | 0.2 | 0.0 | 3.00 | 58 | 9.1 | 128 | 14.6 | 0.2 | 93% |
| Grinder | 1% (40) | 0% / 1% | 11% | 2% (21%) | 372 | 17% | 3,117 (1,473 / 4,429) | 96% / 2% / 1% | 73 | 5.6 | 18.5 | 0.00 | 0 | 7.3 | 341 | 21.7 | 1.6 | 95% |
| Careless | 62% (38) | 0% / 62% | 90% | 81% (5%) | -646 | 44% | -378 (-1,026 / 582) | 8% / 14% / 17% | 34 | 4.2 | 18.6 | 0.09 | 16 | 7.6 | 154 | 12.3 | 7.2 | 69% |
| Greedy-optimal* | 1% (38) | 0% / 1% | 14% | 3% (64%) | 316 | 18% | 3,431 (2,099 / 4,659) | 98% / 0% / 0% | 66 | 6.0 | 45.9 | 0.00 | 0 | 7.3 | 325 | 22.6 | 1.7 | 57% |

### With effects, story job always taken

| Policy | Parents' ending (day, median) | via loan / floor | Crisis | Loan taken (repaid on time) | Lowest cash (median) | Low in d28-35 | End value median (p10 / p90) | Money good / okay / poor | Average T | Rel. weeks missed | Pet deficit days (weighted) | Book milestones | Book hours | Effects held | Paid hours | Jobs done | Jobs late | Story job taken |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 0% (41) | 0% / 0% | 24% | 1% (53%) | 363 | 64% | 2,561 (1,727 / 3,350) | 99% / 0% / 0% | 17 | 1.2 | 3.7 | 2.28 | 51 | 8.9 | 201 | 17.9 | 0.4 | 100% |
| Ideal careful | 0% (42) | 0% / 0% | 21% | 1% (54%) | 401 | 61% | 2,634 (1,863 / 3,414) | 99% / 0% / 0% | 15 | 1.0 | 0.0 | 2.51 | 54 | 9.1 | 193 | 18.3 | 0.3 | 100% |
| Book-heavy | 4% (42) | 0% / 4% | 78% | 20% (16%) | -280 | 96% | 899 (104 / 1,585) | 59% / 24% / 13% | 15 | 0.2 | 0.0 | 3.00 | 58 | 9.1 | 129 | 14.5 | 0.3 | 100% |
| Grinder | 0% (40) | 0% / 0% | 12% | 2% (22%) | 371 | 18% | 3,060 (1,432 / 4,397) | 96% / 2% / 1% | 73 | 5.6 | 18.5 | 0.00 | 0 | 7.3 | 342 | 21.5 | 1.6 | 100% |
| Careless | 60% (38) | 0% / 60% | 91% | 81% (5%) | -643 | 50% | -372 (-996 / 577) | 7% / 14% / 19% | 34 | 4.2 | 18.6 | 0.09 | 16 | 7.5 | 155 | 12.0 | 7.1 | 100% |
| Greedy-optimal* | 1% (30) | 0% / 1% | 14% | 2% (60%) | 312 | 20% | 3,691 (2,292 / 4,972) | 99% / 0% / 0% | 63 | 6.0 | 45.9 | 0.00 | 0 | 7.2 | 326 | 22.9 | 1.6 | 100% |

### No effects (control), story job declinable

| Policy | Parents' ending (day, median) | via loan / floor | Crisis | Loan taken (repaid on time) | Lowest cash (median) | Low in d28-35 | End value median (p10 / p90) | Money good / okay / poor | Average T | Rel. weeks missed | Pet deficit days (weighted) | Book milestones | Book hours | Effects held | Paid hours | Jobs done | Jobs late | Story job taken |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 0% (40) | 0% / 0% | 32% | 3% (27%) | 265 | 73% | 1,943 (1,113 / 2,702) | 95% / 2% / 2% | 20 | 1.4 | 3.4 | 2.00 | 47 | 0.0 | 205 | 15.8 | 0.9 | 88% |
| Ideal careful | 0% (42) | 0% / 0% | 28% | 3% (23%) | 310 | 74% | 2,039 (1,263 / 2,761) | 97% / 1% / 2% | 18 | 1.0 | 0.0 | 2.29 | 51 | 0.0 | 197 | 16.1 | 0.8 | 89% |
| Book-heavy | 9% (41) | 0% / 9% | 86% | 36% (9%) | -354 | 92% | 602 (-164 / 1,220) | 37% / 30% / 24% | 20 | 0.4 | 0.0 | 3.00 | 59 | 0.0 | 130 | 13.3 | 1.0 | 93% |
| Grinder | 0% (42) | 0% / 0% | 5% | 0% (22%) | 718 | 25% | 2,764 (1,740 / 3,656) | 99% / 1% / 0% | 66 | 5.4 | 18.5 | 0.00 | 0 | 0.0 | 352 | 18.8 | 2.2 | 93% |
| Careless | 64% (38) | 1% / 64% | 95% | 87% (5%) | -604 | 41% | -387 (-856 / 322) | 2% / 15% / 19% | 34 | 4.2 | 17.7 | 0.06 | 15 | 0.0 | 154 | 11.8 | 6.9 | 69% |
| Greedy-optimal* | 0% (39) | 0% / 0% | 7% | 0% (50%) | 662 | 20% | 3,391 (2,335 / 4,375) | 100% / 0% / 0% | 58 | 6.0 | 46.0 | 0.00 | 0 | 0.0 | 346 | 21.3 | 2.0 | 56% |

### No effects (control), story job always taken

| Policy | Parents' ending (day, median) | via loan / floor | Crisis | Loan taken (repaid on time) | Lowest cash (median) | Low in d28-35 | End value median (p10 / p90) | Money good / okay / poor | Average T | Rel. weeks missed | Pet deficit days (weighted) | Book milestones | Book hours | Effects held | Paid hours | Jobs done | Jobs late | Story job taken |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 0% (42) | 0% / 0% | 32% | 3% (25%) | 257 | 79% | 1,974 (1,125 / 2,713) | 95% / 2% / 2% | 20 | 1.4 | 3.6 | 1.91 | 46 | 0.0 | 208 | 15.8 | 1.0 | 100% |
| Ideal careful | 0% (42) | 0% / 0% | 28% | 2% (25%) | 330 | 78% | 2,078 (1,300 / 2,798) | 97% / 1% / 2% | 18 | 1.0 | 0.0 | 2.18 | 50 | 0.0 | 200 | 16.0 | 0.8 | 100% |
| Book-heavy | 8% (41) | 0% / 8% | 85% | 34% (8%) | -354 | 96% | 629 (-142 / 1,264) | 39% / 30% / 24% | 20 | 0.4 | 0.0 | 3.00 | 59 | 0.0 | 132 | 13.2 | 1.0 | 100% |
| Grinder | 0% (40) | 0% / 0% | 6% | 0% (20%) | 713 | 26% | 2,725 (1,671 / 3,630) | 99% / 1% / 0% | 67 | 5.4 | 18.5 | 0.00 | 0 | 0.0 | 352 | 18.6 | 2.2 | 100% |
| Careless | 63% (39) | 0% / 63% | 96% | 87% (4%) | -593 | 48% | -383 (-839 / 329) | 2% / 14% / 21% | 34 | 4.2 | 17.7 | 0.06 | 15 | 0.0 | 155 | 11.5 | 6.9 | 100% |
| Greedy-optimal* | 0% (-) | 0% / 0% | 8% | 0% (71%) | 652 | 25% | 3,448 (2,397 / 4,388) | 100% / 0% / 0% | 57 | 6.0 | 46.0 | 0.00 | 0 | 0.0 | 350 | 21.2 | 2.6 | 100% |

### With effects, story job declinable, client C's urgent commission always taken (main policy table)

| Policy | Best | Good | Mixed | Hard | Parents | Good or better | Goal: pet | Goal: relationship | Goal: book | Goal: stress | Goal: finances | Most missed goal (share of all runs) | Book near-finished |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 24% | 25% | 30% | 21% | 0% | 49% | 64% | 77% | 31% | 78% | 99% | book (69%) | 37% |
| Ideal careful | 43% | 44% | 10% | 3% | 0% | 87% | 100% | 97% | 46% | 87% | 99% | book (54%) | 39% |
| Book-heavy | 52% | 0% | 39% | 5% | 4% | 52% | 100% | 92% | 100% | 58% | 67% | stress (37%) | 0% |
| Grinder | 0% | 0% | 0% | 100% | 0% | 0% | 0% | 0% | 0% | 0% | 97% | book (100%) | 0% |
| Careless | 0% | 0% | 0% | 38% | 62% | 0% | 0% | 0% | 0% | 1% | 8% | book (38%) | 0% |
| Greedy-optimal* | 0% | 0% | 0% | 99% | 1% | 0% | 0% | 0% | 0% | 0% | 98% | book (99%) | 0% |

| Policy | Money: good | Money: okay | Money: poor | Money: parents | Parents or poor | Loan taken | Loan after day 35 | Loan open on day 42 |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 99% | 0% | 1% | 0% | 1% | 1% | 1% | 1% |
| Ideal careful | 99% | 0% | 0% | 0% | 1% | 1% | 1% | 0% |
| Book-heavy | 67% | 16% | 13% | 4% | 17% | 21% | 21% | 13% |
| Grinder | 97% | 1% | 1% | 0% | 2% | 2% | 2% | 1% |
| Careless | 8% | 13% | 17% | 62% | 79% | 81% | 75% | 17% |
| Greedy-optimal* | 98% | 0% | 0% | 1% | 1% | 3% | 2% | 0% |

The grinder's median end value is $3,117 (round 3: $1,314). Round 4's lower stress numbers pin it at T = 100 for
fewer days than round 3's tuning did, so it loses less efficiency.

### Feedback: the longest gap without a job payment (with effects)

v0.5 measure (§10.4): per run, the longest gap in days between job payments (the day-1 job and deposits included, pre-move invoices excluded), counting from day 1 and up to day 42. Target: imperfect careful ≤ 10 days in ≥ 80% of runs; the others are reported. Round 3's weekly measure is kept on the right for comparison.

| Policy | Median days delivery→payment | Longest gap (median) | Longest gap (p90) | Gap ≤ 10 days | Job payments wk1 | wk2 | wk3 | wk4 | wk5 | wk6 | Job payment every week (round-3 measure) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 7 | 8 | 12 | 82% | 1.8 | 2.3 | 2.3 | 2.6 | 3.7 | 3.0 | 76% |
| Ideal careful | 7 | 8 | 12 | 82% | 1.9 | 2.3 | 2.4 | 2.7 | 3.7 | 3.0 | 75% |
| Book-heavy | 7 | 9 | 15 | 65% | 1.6 | 1.5 | 1.5 | 2.1 | 3.5 | 3.0 | 58% |
| Grinder | 7 | 7 | 10 | 92% | 2.2 | 3.8 | 4.0 | 3.5 | 3.8 | 2.1 | 81% |
| Careless | 7 | 9 | 13 | 74% | 1.5 | 1.9 | 2.5 | 2.3 | 2.4 | 1.8 | 57% |
| Imperfect careful (story forced) | 7 | 8 | 12 | 81% | 1.8 | 2.2 | 2.3 | 2.6 | 3.8 | 3.0 | 75% |
| Ideal careful (story forced) | 7 | 8 | 12 | 81% | 1.9 | 2.3 | 2.3 | 2.6 | 3.7 | 3.1 | 74% |
| Book-heavy (story forced) | 7 | 9 | 15 | 64% | 1.6 | 1.4 | 1.5 | 2.1 | 3.6 | 3.0 | 56% |
| Grinder (story forced) | 7 | 7 | 10 | 91% | 2.2 | 3.7 | 4.0 | 3.4 | 3.8 | 2.1 | 80% |
| Careless (story forced) | 7 | 9 | 13 | 73% | 1.5 | 1.9 | 2.5 | 2.2 | 2.4 | 1.7 | 57% |

Imperfect careful's longest gap without a job payment is ≤ 10 days in 82% of runs (target ≥ 80%). The median gap is
8 days. Book-heavy, which works the fewest paid hours, is at 65%.

## 6. Acceptance targets (§10.5)

Main variant (with effects, story job declinable): **30 of 41 met.** The right-hand columns repeat the check with the story job always taken.

| Policy | Target | Result (declinable) | Met | Result (always taken) | Met |
|---|---|---|---|---|---|
| Imperfect careful | Finishes book ~40-50% | 42.9% | yes | 38.2% | **no** |
| Imperfect careful | Best ~35-45% | 34.5% | **no** | 30.6% | **no** |
| Imperfect careful | Good or better ~70-80% | 55.2% | **no** | 53.2% | **no** |
| Imperfect careful | Parents' ending <= 8% | 0.1% | yes | 0.1% | yes |
| Ideal careful | Parents' ending <= 2% | 0.1% | yes | 0.1% | yes |
| Book-heavy | Finishes book >= 95% | 100.0% | yes | 100.0% | yes |
| Book-heavy | Best ~45-55% | 46.0% | yes | 48.0% | yes |
| Book-heavy | Good or better = best (good ending <= 2%) | 0.0% | yes | 0.0% | yes |
| Book-heavy | Parents' ending or poor finances 15-30% | 18.1% | yes | 16.8% | yes |
| Grinder | Finishes book ~0% (<= 2%) | 0.0% | yes | 0.0% | yes |
| Grinder | Best 0% | 0.0% | yes | 0.0% | yes |
| Grinder | Good or better <= 10% | 0.0% | yes | 0.0% | yes |
| Grinder | Parents' ending <= 5% | 0.5% | yes | 0.5% | yes |
| Careless | Finishes book ~0-5% | 0.0% | yes | 0.0% | yes |
| Careless | Best ~0% (<= 2%) | 0.0% | yes | 0.0% | yes |
| Careless | Good or better <= 10% | 0.0% | yes | 0.0% | yes |
| Careless | Parents' ending or poor finances >= 60% | 78.8% | yes | 78.9% | yes |
| Greedy-optimal* | Best 0% | 0.0% | yes | 0.0% | yes |
| Greedy-optimal* | Good or better 0% | 0.0% | yes | 0.0% | yes |
| Imperfect careful | Average T over the run 25-40 | 16.7 | **no** | 16.9 | **no** |
| Imperfect careful | Median peak T in days 29-35 55-75 | 62.1 | yes | 62.4 | yes |
| Imperfect careful | Misses the stress goal in 10-15% of runs | 16.7% | **no** | 16.9% | **no** |
| Imperfect careful | S above 30 on >= 3 days of week 5 in >= 60% of runs | 63.5% | yes | 63.5% | yes |
| Ideal careful | Average T 15-35 | 14.6 | **no** | 14.8 | **no** |
| Ideal careful | Meets the stress goal in >= 90% of runs | 89.5% | **no** | 89.8% | **no** |
| Book-heavy | Average T 20-40 | 15.3 | **no** | 15.2 | **no** |
| Grinder | Average T 60-85 | 72.5 | yes | 72.9 | yes |
| Grinder | L >= 40 on day 42 in >= 80% of runs | 98.8% | yes | 98.8% | yes |
| Grinder | Fails the stress goal in >= 80% of runs | 99.9% | yes | 99.9% | yes |
| Grinder | Median days at T = 100 <= 5 (no plateau) | 13 days | **no** | 13 days | **no** |
| Imperfect careful | Lowest cash in days 28-35 in >= 60% of runs | 60.6% | yes | 63.9% | yes |
| Imperfect careful | Holds 7-9 effects at the end | 8.9 | yes | 8.9 | yes |
| Effects | No single offered effect in > 70% of top-decile runs (any policy) | highest: specialist_niche for careful, 73% | **no** | highest: deposit_terms for careless, 72% | **no** |
| Imperfect careful | CAT tool picked 40-60% of the time when offered | 44% | yes | 44% | yes |
| Effects | No dead effects | nap_habit, sunday_brunch | **no** | nap_habit, sunday_brunch | **no** |
| Effects | Every shop item bought by a value-based policy in >= 10% of runs | standing_desk below 10% | **no** | standing_desk below 10% | **no** |
| Imperfect careful | Effect boost: average +5-12% | +9.2% | yes | +9.1% | yes |
| Imperfect careful | Effect boost: last 5 workdays +10-20% | +10.7% | yes | +10.7% | yes |
| Imperfect careful | Feedback: longest gap without a job payment <= 10 days in >= 80% of runs | 82% | yes | 81% | yes |
| Imperfect careful | Story job accepted in >= 70% of runs (declinable) | 91% | yes | 100% | yes |
| Imperfect careful | Accepts client C's urgent commission in 50-80% of runs | 67% | yes | 67% | yes |

Misses: imperfect careful's best and good-or-better (near), the three average-T rows, imperfect careful's
stress-goal misses (16.7%, band 10–15%), ideal careful's stress goal (89.5%, target ≥ 90%), the grinder's plateau,
specialist niche in 73% of careful's top decile (limit 70%), the dead nap habit and Sunday brunch, and the unsold
standing desk.

## 7. Cash charts

![Cash over time](charts/cash_over_time_round4.png)

![Day of lowest cash](charts/lowest_cash_day_round4.png)

## 8. Effects

Pick rates and holds are over offers each policy saw. The crisis-risk valuation (v0.5, `data/policies.yaml`
`crisis`) adds value to cash-flow effects when a policy projects its cash going low; it is why fast invoicer and
deposit terms are picked by careful players (27–31%).

### Offers by source, skips and effects held (per run, mean)

| Policy | Weekly | Work milestone | Book milestone | Shop buys | Skip rate | Skip rate: weekly / work / book | Held at end | Effect boost avg / last 5 workdays |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 5.0 | 1.04 | 2.35 | 1.80 | 15% | 11% / 19% / 23% | 8.9 | +9.2% / +10.7% |
| Ideal careful | 5.0 | 1.05 | 2.57 | 1.79 | 15% | 11% / 18% / 23% | 9.1 | +9.4% / +10.6% |
| Book-heavy | 5.0 | 0.85 | 3.00 | 2.00 | 20% | 21% / 51% / 9% | 9.1 | +2.3% / +0.9% |
| Grinder | 5.0 | 1.35 | 0.00 | 4.00 | 48% | 47% / 51% / - | 7.3 | +15.1% / +18.3% |
| Careless | 5.0 | 0.59 | 0.09 | 1.89 | 0% | 0% / 0% / 0% | 7.6 | +4.4% / +8.3% |
| Greedy-optimal* | 5.0 | 1.40 | 0.00 | 3.00 | 32% | 31% / 37% / - | 7.3 | +15.5% / +21.2% |

Targets: imperfect careful holds 7–9 (§8.1); its boost is +5–12% on average and +10–20% in the last 5 workdays (§8.2). "Effect boost" = the effects' multiplier on pay per paid hour (efficiency × throughput × rate effects), averaged over the hours worked. Careless never skips (it picks at random).

### Offered effects: pick rate when offered, and share of runs holding each

Left block: pick rate when the effect is one of the three offered. Right block: share of all runs holding it at the end / share of top-decile runs (by end value) that picked it from an offer.

| Effect | Category | pick: Imperfect careful | pick: Ideal careful | pick: Book-heavy | pick: Grinder | pick: Careless | pick: Greedy-optimal* | held all / top10: Imperfect careful | held all / top10: Ideal careful | held all / top10: Book-heavy | held all / top10: Grinder | held all / top10: Careless | held all / top10: Greedy-optimal* |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| deep_focus | efficiency 📖 | 30% | 27% | 45% | 41% | 33% | 56% | 21% / 30% | 19% / 25% | 31% / 30% | 22% / 28% | 16% / 12% | 28% / 29% |
| context_switcher | efficiency | 47% | 50% | 25% | 50% | 35% | 15% | 30% / 26% | 33% / 30% | 19% / 20% | 24% / 30% | 16% / 17% | 8% / 8% |
| morning_person | efficiency | 73% | 73% | 33% | 76% | 32% | 54% | 44% / 50% | 44% / 49% | 24% / 30% | 36% / 40% | 15% / 18% | 28% / 32% |
| night_owl | efficiency | 0% | 0% | 0% | 0% | 31% | 33% | 0% / 0% | 0% / 0% | 0% / 0% | 0% / 0% | 15% / 12% | 17% / 14% |
| pomodoro | efficiency | 91% | 91% | 44% | 0% | 32% | 0% | 52% / 50% | 53% / 55% | 31% / 29% | 0% / 0% | 15% / 14% | 0% / 0% |
| sunday_planning | efficiency | 40% | 40% | 11% | 77% | 33% | 68% | 25% / 24% | 25% / 26% | 9% / 14% | 36% / 47% | 16% / 22% | 34% / 36% |
| cat_tool | throughput | 44% | 44% | 0% | 96% | 35% | 94% | 30% / 26% | 30% / 28% | 0% / 0% | 42% / 50% | 17% / 12% | 42% / 46% |
| termbase | throughput | 3% | 3% | 0% | 38% | 33% | 39% | 2% / 2% | 2% / 2% | 0% / 1% | 19% / 11% | 15% / 14% | 19% / 15% |
| pe_veteran | throughput 📖 | 4% | 5% | 0% | 31% | 33% | 30% | 3% / 2% | 4% / 2% | 0% / 0% | 16% / 9% | 16% / 12% | 16% / 14% |
| direct_network | rate | 14% | 17% | 24% | 35% | 32% | 54% | 14% / 6% | 17% / 4% | 24% / 10% | 23% / 13% | 19% / 19% | 35% / 22% |
| specialist_niche | rate | 83% | 83% | 44% | 90% | 33% | 90% | 60% / 68% | 61% / 73% | 39% / 38% | 51% / 56% | 21% / 22% | 50% / 48% |
| rush_specialist | rate | 14% | 15% | 10% | 81% | 33% | 82% | 14% / 4% | 16% / 4% | 11% / 6% | 46% / 46% | 20% / 18% | 47% / 52% |
| loyal_client | rate | 9% | 10% | 17% | 20% | 34% | 27% | 9% / 5% | 11% / 4% | 18% / 8% | 14% / 7% | 20% / 16% | 18% / 8% |
| fast_invoicer | cash_flow | 31% | 31% | 58% | 0% | 33% | 0% | 28% / 16% | 29% / 14% | 53% / 52% | 0% / 0% | 20% / 17% | 0% / 0% |
| invoice_reminders | cash_flow | 15% | 14% | 19% | 0% | 33% | 0% | 14% / 11% | 15% / 8% | 19% / 13% | 0% / 0% | 20% / 21% | 0% / 0% |
| deposit_terms | cash_flow | 28% | 27% | 54% | 0% | 35% | 0% | 24% / 8% | 24% / 12% | 44% / 42% | 0% / 0% | 20% / 70% | 0% / 0% |
| side_class | cash_flow | 81% | 82% | 33% | 0% | 32% | 84% | 58% / 64% | 60% / 66% | 30% / 34% | 0% / 0% | 19% / 22% | 48% / 48% |
| frugal_cooking | cash_flow | 72% | 72% | 60% | 0% | 31% | 70% | 53% / 56% | 55% / 56% | 48% / 54% | 0% / 0% | 20% / 26% | 42% / 41% |
| morning_pages | stress | 40% | 39% | 82% | 0% | 33% | 0% | 34% / 34% | 34% / 32% | 60% / 60% | 0% / 0% | 19% / 20% | 0% / 0% |
| nap_habit | stress | 0% | 0% | 0% | 0% | 33% | 0% | 0% / 0% | 0% / 0% | 0% / 0% | 0% / 0% | 20% / 18% | 0% / 0% |
| boundaries | stress | 0% | 0% | 89% | 0% | 33% | 0% | 0% / 0% | 0% / 0% | 65% / 59% | 0% / 0% | 20% / 23% | 0% / 0% |
| shared_calendar | her | 13% | 13% | 0% | 0% | 36% | 0% | 12% / 8% | 13% / 11% | 0% / 0% | 0% / 0% | 22% / 17% | 0% / 0% |
| sunday_brunch | her | 0% | 0% | 0% | 0% | 35% | 0% | 0% / 0% | 0% / 0% | 0% / 0% | 0% / 0% | 21% / 19% | 0% / 0% |
| quiet_company | her 📖 | 16% | 15% | 0% | 0% | 35% | 0% | 15% / 15% | 15% / 15% | 0% / 0% | 0% / 0% | 20% / 18% | 0% / 0% |
| evening_walks | her | 19% | 18% | 6% | 0% | 33% | 0% | 17% / 20% | 17% / 18% | 7% / 6% | 0% / 0% | 20% / 18% | 0% / 0% |
| walk_routine | pet | 63% | 64% | 84% | 0% | 36% | 0% | 46% / 44% | 48% / 48% | 62% / 58% | 0% / 0% | 21% / 18% | 0% / 0% |
| reading_aloud | pet 📖 | 58% | 56% | 36% | 0% | 31% | 0% | 47% / 50% | 47% / 52% | 31% / 28% | 0% / 0% | 20% / 23% | 0% / 0% |
| neighbor_sitter | pet | 15% | 15% | 15% | 0% | 34% | 0% | 14% / 14% | 14% / 12% | 16% / 15% | 0% / 0% | 21% / 23% | 0% / 0% |
| margin_notes | book 📖 | 2% | 2% | 28% | 0% | 34% | 0% | 2% / 0% | 2% / 2% | 25% / 24% | 0% / 0% | 21% / 16% | 0% / 0% |
| writing_group | book 📖 | 52% | 50% | 57% | 0% | 34% | 0% | 42% / 38% | 42% / 32% | 42% / 40% | 0% / 0% | 20% / 20% | 0% / 0% |

### Shop items: share of runs that bought each

Value-based policies buy when the item's estimated value exceeds its price (§8.5), keeping a cash reserve. Careless buys at random.

| Item | Category | Price | Imperfect careful | Ideal careful | Book-heavy | Grinder | Careless | Greedy-optimal* |
|---|---|---|---|---|---|---|---|---|
| coworking | efficiency | $0 + $60/wk | 0% | 0% | 0% | 100% | 33% | 100% |
| headphones | efficiency | $120 | 100% | 100% | 100% | 100% | 31% | 100% |
| second_monitor | throughput | $180 | 80% | 79% | 0% | 100% | 31% | 100% |
| standing_desk | stress | $150 | 0% | 0% | 0% | 0% | 32% | 0% |
| puppy_class | pet | $60 | 0% | 0% | 100% | 0% | 32% | 0% |
| sturdy_toys | pet | $40 | 0% | 0% | 0% | 100% | 30% | 0% |

**Dead effects** (held by no run of any policy, or picked < 10% of the time when offered by every value-based policy): nap_habit, sunday_brunch.

**Shop items no value-based policy buys in ≥ 10% of runs:** standing_desk.

### Synergies: share of runs holding both effects

| Policy | quiet_house | first_audience | steady_hands |
|---|---|---|---|
| Imperfect careful | 21% | 21% | 0% |
| Ideal careful | 19% | 22% | 0% |
| Book-heavy | 31% | 18% | 0% |
| Grinder | 22% | 0% | 2% |
| Careless | 5% | 3% | 3% |
| Greedy-optimal* | 28% | 0% | 3% |

### Cap hits: share of runs where a category's summed bonus went over its cap at least once

| Policy | efficiency (cap +40%) | throughput (cap +15%) | rate (cap +25%) | stress_relief (cap +30%) | book (cap +20%) |
|---|---|---|---|---|---|
| Imperfect careful | 0% | 1% | 0% | 61% | 0% |
| Ideal careful | 0% | 1% | 0% | 61% | 0% |
| Book-heavy | 0% | 0% | 0% | 74% | 1% |
| Grinder | 0% | 9% | 0% | 0% | 0% |
| Careless | 0% | 4% | 0% | 33% | 0% |
| Greedy-optimal* | 0% | 9% | 0% | 0% | 0% |

### Combos over-represented in the top decile (lift = share in top 10% / share overall)

| Policy | Top combos |
|---|---|
| Imperfect careful | deep_focus+morning_person (×1.82), deep_focus+specialist_niche (×1.77), deep_focus+morning_pages (×1.71) |
| Ideal careful | deep_focus+morning_person (×1.63), deep_focus+specialist_niche (×1.62), deep_focus+pomodoro (×1.56) |
| Book-heavy | morning_person+side_class (×1.61), sunday_planning+walk_routine (×1.56), headphones+sunday_planning (×1.56) |
| Grinder | context_switcher+sunday_planning (×1.76), cat_tool+deep_focus (×1.75), cat_tool+context_switcher (×1.55) |
| Careless | deposit_terms+sturdy_toys (×3.92), deposit_terms+second_monitor (×3.60), deposit_terms+puppy_class (×3.44) |
| Greedy-optimal* | deep_focus+morning_person (×1.45), morning_person+rush_specialist (×1.34), cat_tool+morning_person (×1.33) |

- **Effect counts and boosts are in band** for imperfect careful: 8.9 effects held, +9.2% average boost,
  +10.7% in the last 5 workdays.
- **Dead: nap habit and Sunday brunch.**
  - The nap needs S above 50, which careful players reach on few days.
  - Brunch's −2 L per use doesn't outweigh $25 in any policy's value.
  - The overlay brings brunch back with $10 and −3 L. The nap at 35 stayed dead (tried, not recommended).
- **The night owl** is picked only by greedy-optimal (33% of offers; its rush-stress relief) and at random by
  careless. Careful players rarely take rush jobs, so it is worth little to them.
- **Standing desk** is never bought by a value-based policy, even at $90 (tried).

## 9. Regular clients, the story job and imperfect careful's slips

Jobs accepted per run from each regular client (B includes the day-1 job; A includes the story job).

| Policy | Client A jobs | Client B jobs | Client C jobs | Story job taken | Story job declined |
|---|---|---|---|---|---|
| Imperfect careful | 3.2 | 3.8 | 1.4 | 91% | 9% |
| Ideal careful | 3.0 | 4.1 | 1.4 | 92% | 8% |
| Book-heavy | 2.4 | 3.7 | 0.9 | 93% | 7% |
| Grinder | 3.8 | 3.7 | 1.6 | 95% | 5% |
| Careless | 3.4 | 3.6 | 2.1 | 69% | 31% |
| Greedy-optimal* | 3.3 | 5.8 | 2.8 | 57% | 43% |
| Imperfect careful (story forced) | 3.3 | 3.7 | 1.4 | 100% | 0% |
| Ideal careful (story forced) | 3.1 | 4.0 | 1.4 | 100% | 0% |
| Book-heavy (story forced) | 2.5 | 3.6 | 0.9 | 100% | 0% |
| Grinder (story forced) | 3.9 | 3.7 | 1.6 | 100% | 0% |
| Careless (story forced) | 3.9 | 3.6 | 2.1 | 100% | 0% |
| Greedy-optimal* (story forced) | 3.9 | 5.7 | 2.7 | 100% | 0% |

**Imperfect careful's slips per run (main variant):** 1.49 skipped evenings with her, 2.09 days with 0.5 h less pet care, 0.80 jobs accepted that didn't fit.

Client C loses jobs to refusals of the urgent commission. Imperfect careful still averages 1.4 C jobs, about the
same as round 3. Slips per run: 1.5 skipped evenings with her (round-4 run before the fixed 13 h trigger: 4.3), 2.1
short pet-care days, 0.8 jobs that didn't fit.

## 10. Failure and trap analysis (§10.7)

Main variant (with effects, story job declinable). Every player policy; greedy-optimal is left out.

### 10.1 Why parents' endings happen

Trap states that need a whole week of data (tense evenings in two weeks in a row, the spiral) can first appear at
the end of week 5, on day 35. The §10.7 rule judges rescues only on entries before day 35, so those two states
show a share of runs but no rescue result for careful players. The spiral appears in 15% of imperfect careful
runs, all from day 35 (§14 issue 9). The grinder, whose T is high from week 2, enters it in 86% of runs (29% before
day 35), and 55–59% of those recover within a week, with or without rescue.

**Imperfect careful:** 3 parents' endings (0% of runs). First-crisis causes: rent day 100%. Median cash on the first 8 days from the first crisis: -426, 893, 1,565, 1,654, 1,609, 1,564, 1,519, -222.

| Most common chains (median days) | Share of parents' runs | Share of all runs |
|---|---|---|
| first crisis: rent day (d31) → rent_late (d31) → early_payment (d38) → borrow (d38) → parents: floor (d41) | 100% | 0% |

**Ideal careful:** 1 parents' endings (0% of runs). First-crisis causes: rent day 100%. Median cash on the first 8 days from the first crisis: -420, 1,133, 1,777, 1,726, 1,675, 1,624, 1,573, -53.

| Most common chains (median days) | Share of parents' runs | Share of all runs |
|---|---|---|
| first crisis: rent day (d31) → rent_late (d31) → early_payment (d38) → borrow (d39) → parents: floor (d42) | 100% | 0% |

**Book-heavy:** 84 parents' endings (4% of runs). First-crisis causes: rent day 94%, running costs, no income 4%, late payment 2%. Median cash on the first 8 days from the first crisis: -891, 483, 1,165, 1,118, 1,077, 1,033, 1,013, -496.

| Most common chains (median days) | Share of parents' runs | Share of all runs |
|---|---|---|
| first crisis: rent day (d31) → rent_late (d31) → early_payment (d38) → borrow (d38) → parents: floor (d41) | 94% | 4% |
| first crisis: running costs, no income (d33) → early_payment (d33) → borrow (d33) → parents: floor (d39) | 4% | 0% |
| first crisis: late payment (d33) → early_payment (d33) → borrow (d35) → parents: floor (d40) | 1% | 0% |
| first crisis: late payment (d32) → early_payment (d32) → borrow (d34) → parents: loan (d41) | 1% | 0% |

**Grinder:** 11 parents' endings (1% of runs). First-crisis causes: rent day 45%, pet illness bill 18%, running costs, no income 18%, illness day 9%, urgent commission late 9%. Median cash on the first 8 days from the first crisis: -254, 233, 427, 347, 249, 460, 501, -36.

| Most common chains (median days) | Share of parents' runs | Share of all runs |
|---|---|---|
| first crisis: rent day (d31) → rent_late (d31) → early_payment (d38) → borrow (d38) → parents: floor (d39) | 27% | 0% |
| first crisis: pet illness bill (d30) → early_payment (d30) → rent_late (d31) → borrow (d36) → parents: floor (d39) | 18% | 0% |
| first crisis: rent day (d31) → rent_late (d31) → borrow (d38) → parents: floor (d40) | 18% | 0% |
| first crisis: running costs, no income (d32) → early_payment (d32) → borrow (d34) → parents: floor (d41) | 18% | 0% |
| first crisis: illness day (d35) → early_payment (d35) → borrow (d36) → parents: floor (d39) | 9% | 0% |

**Careless:** 1240 parents' endings (62% of runs). First-crisis causes: rent day 89%, urgent commission late 5%, running costs, no income 2%, pet illness bill 2%, late payment 1%, illness day 0%. Median cash on the first 8 days from the first crisis: -640, 687, 876, 825, 765, 757, 741, -805.

| Most common chains (median days) | Share of parents' runs | Share of all runs |
|---|---|---|
| first crisis: rent day (d31) → rent_late (d31) → early_payment (d38) → borrow (d38) → parents: floor (d38) | 63% | 39% |
| first crisis: rent day (d31) → rent_late (d31) → borrow (d38) → parents: floor (d38) | 25% | 16% |
| first crisis: urgent commission late (d32) → early_payment (d32) → borrow (d35) → parents: floor (d39) | 4% | 2% |
| first crisis: pet illness bill (d30) → early_payment (d30) → rent_late (d31) → borrow (d33) → parents: floor (d38) | 2% | 1% |
| first crisis: running costs, no income (d33) → early_payment (d33) → borrow (d34) → parents: floor (d38) | 1% | 1% |

Every policy's parents' endings start the same way: the day-31 rent overdraws the account. The lifelines then hold
for about a week, and the floor is hit between day 38 and 42. Late payments and running costs without income are
the other first causes for the careful policies (≤ 6%). The week-5 events show up as first causes only for
careless (the urgent commission delivered late 5%, the illness bill 2%) and the grinder (4 of its 11 parents'
runs).

### 10.2 Where the game is hardest: the week each goal is lost for good

Share of all runs that lose each goal for good in each week. Lost for good: pet = the deficit day that takes the weighted count above 4; relationship = the second missed week, or a second missed week in a row (or the loan coming due unpaid); book = the day the remaining work no longer fits the policy's own book hours at base speed (or day 42); stress = the 7th day with T > 70, or the first day of the final stretch with L > 40 (or day 42 if only the day-36–42 average fails); finances = the parents' day, the day the debt still open on day 42 was taken, or the first day of the final stretch below the $750 money value.

**Imperfect careful.** Hardest days: day 35 (0.23 goals per run); day 30 (0.10 goals per run); day 32 (0.10 goals per run).

| Goal lost in | wk1 | wk2 | wk3 | wk4 | wk5 | wk6 | Total |
|---|---|---|---|---|---|---|---|
| pet | 0% | 1% | 2% | 1% | 22% | 5% | 30% |
| relationship | 0% | 0% | 1% | 1% | 12% | 7% | 20% |
| book | 0% | 3% | 11% | 6% | 27% | 10% | 57% |
| stress | 0% | 0% | 0% | 1% | 13% | 3% | 17% |
| finances | 0% | 0% | 0% | 0% | 0% | 1% | 1% |

**Ideal careful.** Hardest days: day 35 (0.09 goals per run); day 36 (0.05 goals per run); day 30 (0.05 goals per run).

| Goal lost in | wk1 | wk2 | wk3 | wk4 | wk5 | wk6 | Total |
|---|---|---|---|---|---|---|---|
| pet | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| relationship | 0% | 0% | 0% | 0% | 0% | 3% | 3% |
| book | 0% | 0% | 5% | 2% | 25% | 9% | 42% |
| stress | 0% | 0% | 0% | 0% | 7% | 3% | 10% |
| finances | 0% | 0% | 0% | 0% | 0% | 1% | 1% |

**Book-heavy.** Hardest days: day 42 (0.19 goals per run); day 31 (0.10 goals per run); day 30 (0.10 goals per run).

| Goal lost in | wk1 | wk2 | wk3 | wk4 | wk5 | wk6 | Total |
|---|---|---|---|---|---|---|---|
| pet | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| relationship | 0% | 0% | 0% | 0% | 0% | 6% | 6% |
| book | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| stress | 0% | 0% | 0% | 0% | 29% | 13% | 43% |
| finances | 0% | 0% | 0% | 0% | 12% | 30% | 43% |

**Grinder.** Hardest days: day 1 (1.00 goals per run); day 14 (0.85 goals per run); day 21 (0.22 goals per run).

| Goal lost in | wk1 | wk2 | wk3 | wk4 | wk5 | wk6 | Total |
|---|---|---|---|---|---|---|---|
| pet | 10% | 61% | 25% | 3% | 0% | 0% | 100% |
| relationship | 0% | 75% | 19% | 6% | 0% | 0% | 100% |
| book | 100% | 0% | 0% | 0% | 0% | 0% | 100% |
| stress | 0% | 9% | 26% | 18% | 41% | 6% | 100% |
| finances | 0% | 0% | 0% | 0% | 0% | 3% | 4% |

**Careless.** Hardest days: day 1 (1.00 goals per run); day 14 (0.45 goals per run); day 38 (0.40 goals per run).

| Goal lost in | wk1 | wk2 | wk3 | wk4 | wk5 | wk6 | Total |
|---|---|---|---|---|---|---|---|
| pet | 10% | 62% | 24% | 3% | 1% | 0% | 100% |
| relationship | 0% | 37% | 30% | 26% | 6% | 0% | 100% |
| book | 100% | 0% | 0% | 0% | 0% | 0% | 100% |
| stress | 0% | 0% | 0% | 19% | 80% | 1% | 99% |
| finances | 0% | 0% | 0% | 0% | 9% | 83% | 92% |

Day 35 is imperfect careful's hardest day (0.23 goals lost per run). The week-5 relationship check and the
"lost for good" pet and stress goals land at the end of the convergence week. Its book is lost earlier: 11% in
week 3, when the remaining work stops fitting its book hours.

### 10.3 Traps: situations that are hard to get out of

Each state is checked at the end of every day. "Recovers" = the state lets go on at least one day within 7 days of its first entry. Recovery rates use runs that entered before day 35. Rescue: from the morning after entry, the policy switches to one simple action (lengths in `data/policies.yaml` `rescue`), then goes back to its normal rules; the same seeds are re-run. A **trap** = fewer than 20% recover even with the best rescue action (judged only with ≥ 20 entering runs).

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

| State | Entered | Entered before d35 | Entry day (median) | No rescue | day off | decline jobs | early payment | her evening | skip book | Best action |
|---|---|---|---|---|---|---|---|---|---|---|
| `high_T_high_L` | 15% | 12% | 32 | 51% / 8% | 60% / 8% | 53% / 8% | 53% / 7% | 51% / 9% | 50% / 7% | day_off |
| `broke_with_loan` | 0% | 0% | 40 | - / - | - | - | - | - | - | - |
| `tense_two_weeks` | 8% | 0% | 42 | - / - | - | - | - | - | - | - |
| `two_deadlines_behind` | 1% | 0% | 36 | 100% / 10% | - | - | - | - | - | - |
| `spiral` | 15% | 0% | 35 | - / - | - | - | - | - | - | - |
| `long_high` **TRAP** | 29% | 13% | 35 | 15% / 10% | 17% / 11% | 14% / 10% | 15% / 10% | 15% / 11% | 14% / 9% | day_off |
| `rent_deferred` | 20% | 20% | 31 | 100% / 36% | 100% / 33% | 100% / 36% | 100% / 36% | 100% / 38% | 100% / 35% | skip_book |
| `cash_low` | 35% | 30% | 31 | 98% / 52% | 99% / 47% | 99% / 51% | 99% / 52% | 98% / 53% | 98% / 51% | early_payment |

**Ideal careful** (each cell: recovered within 7 days / good-or-better ending)

| State | Entered | Entered before d35 | Entry day (median) | No rescue | day off | decline jobs | early payment | her evening | skip book | Best action |
|---|---|---|---|---|---|---|---|---|---|---|
| `high_T_high_L` | 10% | 7% | 31 | 56% / 24% | 64% / 28% | 56% / 23% | 56% / 23% | 54% / 24% | 56% / 23% | day_off |
| `broke_with_loan` | 0% | 0% | 40 | - / - | - | - | - | - | - | - |
| `tense_two_weeks` | 6% | 0% | 42 | - / - | - | - | - | - | - | - |
| `two_deadlines_behind` | 0% | 0% | 31 | 100% / 33% | - | - | - | - | - | - |
| `spiral` | 11% | 0% | 35 | - / - | - | - | - | - | - | - |
| `long_high` | 18% | 8% | 35 | 22% / 27% | 27% / 32% | 21% / 26% | 23% / 26% | 21% / 26% | 18% / 25% | day_off |
| `rent_deferred` | 18% | 18% | 31 | 100% / 65% | 100% / 64% | 100% / 61% | 100% / 64% | 100% / 65% | 100% / 63% | skip_book |
| `cash_low` | 32% | 27% | 31 | 99% / 87% | 99% / 87% | 99% / 84% | 100% / 87% | 99% / 87% | 99% / 86% | early_payment |

**Book-heavy** (each cell: recovered within 7 days / good-or-better ending)

| State | Entered | Entered before d35 | Entry day (median) | No rescue | day off | decline jobs | early payment | her evening | skip book | Best action |
|---|---|---|---|---|---|---|---|---|---|---|
| `high_T_high_L` | 24% | 19% | 30 | 54% / 2% | 59% / 1% | 55% / 1% | 56% / 2% | 54% / 2% | 54% / 2% | day_off |
| `broke_with_loan` | 17% | 0% | 40 | 0% / 0% | - | - | - | - | - | - |
| `tense_two_weeks` | 10% | 0% | 42 | - / - | - | - | - | - | - | - |
| `two_deadlines_behind` | 0% | 0% | - | - / - | - | - | - | - | - | - |
| `spiral` | 17% | 0% | 35 | - / - | - | - | - | - | - | - |
| `long_high` **TRAP** | 47% | 30% | 32 | 8% / 5% | 7% / 4% | 7% / 3% | 9% / 5% | 8% / 5% | 8% / 5% | early_payment |
| `rent_deferred` | 73% | 73% | 31 | 100% / 33% | 100% / 25% | 100% / 22% | 100% / 32% | 100% / 33% | 100% / 33% | skip_book |
| `cash_low` | 74% | 31% | 36 | 91% / 59% | 91% / 55% | 92% / 50% | 96% / 58% | 91% / 59% | 91% / 58% | early_payment |

**Grinder** (each cell: recovered within 7 days / good-or-better ending)

| State | Entered | Entered before d35 | Entry day (median) | No rescue | day off | decline jobs | early payment | her evening | skip book | Best action |
|---|---|---|---|---|---|---|---|---|---|---|
| `high_T_high_L` **TRAP** | 99% | 87% | 28 | 10% / 0% | 15% / 0% | 17% / 0% | 9% / 0% | 10% / 0% | 10% / 0% | decline_jobs |
| `broke_with_loan` | 2% | 0% | 39 | 100% / 0% | - | - | - | - | - | - |
| `tense_two_weeks` | 39% | 6% | 42 | 54% / 0% | 53% / 0% | 52% / 0% | 55% / 0% | 50% / 0% | 54% / 0% | early_payment |
| `two_deadlines_behind` | 11% | 8% | 33 | 100% / 0% | 100% / 0% | 100% / 0% | 99% / 0% | 99% / 0% | 100% / 0% | skip_book |
| `spiral` | 86% | 29% | 35 | 55% / 0% | 58% / 0% | 59% / 0% | 56% / 0% | 54% / 0% | 55% / 0% | decline_jobs |
| `long_high` **TRAP** | 99% | 87% | 28 | 8% / 0% | 10% / 0% | 8% / 0% | 7% / 0% | 8% / 0% | 8% / 0% | day_off |
| `rent_deferred` | 9% | 9% | 31 | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | skip_book |
| `cash_low` | 41% | 39% | 5 | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | early_payment |

**Careless** (each cell: recovered within 7 days / good-or-better ending)

| State | Entered | Entered before d35 | Entry day (median) | No rescue | day off | decline jobs | early payment | her evening | skip book | Best action |
|---|---|---|---|---|---|---|---|---|---|---|
| `high_T_high_L` | 97% | 85% | 30 | 16% / 0% | 28% / 0% | 18% / 0% | 18% / 0% | 19% / 0% | 15% / 0% | day_off |
| `broke_with_loan` | 78% | 3% | 38 | 28% / 0% | 28% / 0% | 28% / 0% | 28% / 0% | 28% / 0% | 28% / 0% | skip_book |
| `tense_two_weeks` | 10% | 0% | 42 | - / - | - | - | - | - | - | - |
| `two_deadlines_behind` | 100% | 100% | 12 | 36% / 0% | 24% / 0% | 46% / 0% | 36% / 0% | 36% / 0% | 36% / 0% | decline_jobs |
| `spiral` | 54% | 0% | 35 | 67% / 0% | - | - | - | - | - | - |
| `long_high` **TRAP** | 100% | 97% | 30 | 1% / 0% | 1% / 0% | 1% / 0% | 0% / 0% | 1% / 0% | 1% / 0% | her_evening |
| `rent_deferred` | 76% | 76% | 31 | 99% / 0% | 99% / 0% | 99% / 0% | 99% / 0% | 99% / 0% | 99% / 0% | skip_book |
| `cash_low` | 56% | 34% | 32 | 95% / 0% | 95% / 0% | 95% / 0% | 97% / 0% | 95% / 0% | 95% / 0% | early_payment |

### 10.4 Traps found

| Policy | State | Entered before d35 | Entry day (median) | Recovery: none / best rescue | Best action | Good+ with best action |
|---|---|---|---|---|---|---|
| Imperfect careful | `long_high` | 13% | 35 | 15% / 17% | day_off | 11% |
| Book-heavy | `long_high` | 30% | 32 | 8% / 9% | early_payment | 5% |
| Grinder | `high_T_high_L` | 87% | 28 | 10% / 17% | decline_jobs | 0% |
| Grinder | `long_high` | 87% | 28 | 8% / 10% | day_off | 0% |
| Careless | `long_high` | 97% | 30 | 1% / 1% | her_evening | 0% |

- **High L is the only state that traps.** For every policy that gets there, L ≥ 40 recovers in ≤ 17% of runs
  within a week, with or without rescue. No rescue action adds more than 2 points.
- The structure explains it:
  - L falls only through payments, milestones, skips and calm days (−1 per day);
  - once it is above 40, the tuned loads (+8 per day before rent, +3/+4 per day at low cash) add more than a calm
    day takes away;
  - this is the "stress → more stress" loop §7.7 asked about, but its driver is money, not tense evenings.
- **High T with high L** recovers more often (51–60% for imperfect careful), because S falls fast at night.
- **Cash states are not traps:** low cash and deferred rent recover in 91–100%. Their endings depend on what
  happens next: imperfect careful still reaches good or better in 33–53% of those runs.

## 11. Sensitivity

Each parameter at its low / baseline / high value (±25% unless stated), all else at the tuned config, with effects and the story job declinable, 2,000 seeds per point. Sorted by the largest change in any player policy's parents' / best / good-or-better / stress-goal-missed share. NET is fixed (§4) and shown as a reference row only. "Stress missed" = share of runs missing the stress goal.

| Parameter | Max swing | Imp. careful best | Imp. careful good+ | Imp. careful stress missed | Imp. careful finishes book | Ideal careful stress missed | Book-heavy best | Book-heavy parents/poor | Grinder stress missed | Careless parents/poor |
|---|---|---|---|---|---|---|---|---|---|---|
| book remaining hours H (-25% / +25%) | 51 pp | 55% / 34% / 2% | 58% / 55% / 54% | 14% / 17% / 19% | 86% / 43% / 2% | 9% / 10% / 14% | 47% / 46% / 45% | 17% / 18% / 18% | 100% / 100% / 100% | 78% / 79% / 79% |
| starting cash (-25% / +25%) | 37 pp | 27% / 34% / 38% | 41% / 55% / 61% | 42% / 17% / 7% | 38% / 43% / 45% | 31% / 10% / 3% | 14% / 46% / 76% | 47% / 18% / 5% | 100% / 100% / 100% | 91% / 79% / 57% |
| rent (-25% / +25%) | 35 pp | 38% / 34% / 28% | 61% / 55% / 44% | 7% / 17% / 35% | 46% / 43% / 39% | 3% / 10% / 28% | 77% / 46% / 15% | 5% / 18% / 46% | 100% / 100% / 100% | 57% / 79% / 91% |
| busy-day threshold (-25% / +25%) | 33 pp | 22% / 34% / 37% | 33% / 55% / 58% | 50% / 17% / 13% | 31% / 43% / 46% | 43% / 10% / 7% | 43% / 46% / 46% | 20% / 18% / 18% | 100% / 100% / 99% | 80% / 79% / 79% |
| effect sizes (-25% / +25%) | 22 pp | 31% / 34% / 51% | 54% / 55% / 64% | 19% / 17% / 14% | 38% / 43% / 65% | 12% / 10% / 9% | 39% / 46% / 55% | 23% / 18% / 14% | 100% / 100% / 100% | 82% / 79% / 75% |
| L load: her crunch (-25% / +25%) | 16 pp | 38% / 34% / 29% | 60% / 55% / 46% | 10% / 17% / 33% | 46% / 43% / 39% | 6% / 10% / 23% | 51% / 46% / 37% | 17% / 18% / 19% | 99% / 100% / 100% | 77% / 79% / 81% |
| L load: runway (-25% / +25%) | 11 pp | 36% / 34% / 33% | 56% / 55% / 53% | 14% / 17% / 20% | 43% / 43% / 42% | 8% / 10% / 14% | 49% / 46% / 40% | 18% / 18% / 18% | 100% / 100% / 100% | 78% / 79% / 80% |
| finance-good bar (-25% / +25%) | 9 pp | 34% / 34% / 34% | 55% / 55% / 55% | 17% / 17% / 17% | 43% / 43% / 43% | 10% / 10% / 10% | 52% / 46% / 37% | 18% / 18% / 18% | 100% / 100% / 100% | 79% / 79% / 79% |
| week 5: commission words (-25% / +25%) | 7 pp | 36% / 34% / 37% | 57% / 55% / 57% | 16% / 17% / 17% | 46% / 43% / 46% | 9% / 10% / 11% | 48% / 46% / 39% | 17% / 18% / 20% | 100% / 100% / 100% | 79% / 79% / 79% |
| regular-client job rate (-25% / +25%) | 7 pp | 35% / 34% / 35% | 54% / 55% / 56% | 20% / 17% / 15% | 46% / 43% / 43% | 14% / 10% / 10% | 39% / 46% / 51% | 22% / 18% / 14% | 100% / 100% / 100% | 80% / 79% / 78% |
| S sleep-recovery shares (-25% / +25%) | 6 pp | 32% / 34% / 36% | 51% / 55% / 57% | 23% / 17% / 14% | 40% / 43% / 45% | 16% / 10% / 8% | 46% / 46% / 46% | 18% / 18% / 18% | 100% / 100% / 99% | 80% / 79% / 78% |
| transformation-bill odds (-25% / +25%) | 6 pp | 35% / 34% / 34% | 56% / 55% / 54% | 16% / 17% / 18% | 43% / 43% / 42% | 10% / 10% / 12% | 48% / 46% / 44% | 16% / 18% / 19% | 100% / 100% / 100% | 74% / 79% / 81% |
| random offer rate (-25% / +25%) | 5 pp | 39% / 34% / 30% | 59% / 55% / 53% | 17% / 17% / 17% | 48% / 43% / 39% | 12% / 10% / 10% | 40% / 46% / 51% | 20% / 18% / 16% | 100% / 100% / 100% | 79% / 79% / 78% |
| L relief: payment (-25% / +25%) | 5 pp | 33% / 34% / 35% | 52% / 55% / 56% | 22% / 17% / 14% | 42% / 43% / 44% | 14% / 10% / 9% | 43% / 46% / 47% | 18% / 18% / 18% | 100% / 100% / 100% | 80% / 79% / 78% |
| L load: rent (-25% / +25%) | 5 pp | 35% / 34% / 34% | 56% / 55% / 54% | 15% / 17% / 18% | 43% / 43% / 43% | 9% / 10% / 12% | 49% / 46% / 44% | 16% / 18% / 19% | 100% / 100% / 100% | 78% / 79% / 79% |
| payment delays (client types) (-25% / +25%) | 5 pp | 35% / 34% / 33% | 57% / 55% / 52% | 13% / 17% / 21% | 43% / 43% / 43% | 8% / 10% / 14% | 50% / 46% / 43% | 14% / 18% / 21% | 100% / 100% / 100% | 76% / 79% / 81% |
| week 5: illness care hours (-25% / +25%) | 5 pp | 37% / 34% / 30% | 58% / 55% / 50% | 14% / 17% / 20% | 46% / 43% / 39% | 9% / 10% / 13% | 46% / 46% / 44% | 17% / 18% / 19% | 100% / 100% / 100% | 78% / 79% / 79% |
| skip reward (-25% / +25%) | 4 pp | 34% / 34% / 35% | 55% / 55% / 55% | 18% / 17% / 15% | 43% / 43% / 43% | 12% / 10% / 9% | 44% / 46% / 47% | 18% / 18% / 18% | 100% / 100% / 100% | 79% / 79% / 79% |
| late-payment share (-25% / +25%) | 4 pp | 36% / 34% / 34% | 57% / 55% / 54% | 14% / 17% / 19% | 44% / 43% / 42% | 9% / 10% / 12% | 48% / 46% / 44% | 17% / 18% / 19% | 100% / 100% / 100% | 78% / 79% / 80% |
| regular-client rate bonus (-25% / +25%) | 3 pp | 34% / 34% / 34% | 54% / 55% / 55% | 18% / 17% / 16% | 43% / 43% / 43% | 12% / 10% / 10% | 43% / 46% / 49% | 20% / 18% / 15% | 100% / 100% / 100% | 80% / 79% / 78% |
| story job size (-25% / +25%) | 3 pp | 34% / 34% / 33% | 55% / 55% / 55% | 18% / 17% / 16% | 44% / 43% / 41% | 11% / 10% / 11% | 45% / 46% / 48% | 19% / 18% / 17% | 100% / 100% / 100% | 79% / 79% / 78% |
| regular-client payment days (-25% / +25%) | 3 pp | 35% / 34% / 34% | 56% / 55% / 54% | 15% / 17% / 18% | 43% / 43% / 43% | 9% / 10% / 12% | 48% / 46% / 44% | 17% / 18% / 20% | 100% / 100% / 100% | 78% / 79% / 79% |
| PE share (-25% / +25%) | 2 pp | 35% / 34% / 34% | 56% / 55% / 56% | 17% / 17% / 17% | 44% / 43% / 43% | 11% / 10% / 10% | 47% / 46% / 44% | 18% / 18% / 18% | 100% / 100% / 100% | 78% / 79% / 80% |
| week 5: broken-night hours (-25% / +25%) | 2 pp | 36% / 34% / 32% | 56% / 55% / 53% | 15% / 17% / 19% | 45% / 43% / 41% | 9% / 10% / 12% | 47% / 46% / 45% | 17% / 18% / 19% | 100% / 100% / 100% | 78% / 79% / 80% |
| parents'-ending cash floor (-25% / +25%) | 2 pp | 34% / 34% / 34% | 55% / 55% / 55% | 17% / 17% / 17% | 43% / 43% / 43% | 10% / 10% / 10% | 46% / 46% / 46% | 18% / 18% / 18% | 100% / 100% / 100% | 79% / 79% / 79% |
| loan cap (-25% / +25%) | 2 pp | 34% / 34% / 34% | 55% / 55% / 55% | 17% / 17% / 17% | 43% / 43% / 43% | 10% / 10% / 10% | 46% / 46% / 46% | 18% / 18% / 18% | 100% / 100% / 100% | 79% / 79% / 79% |
| L relief: book milestone (-25% / +25%) | 1 pp | 34% / 34% / 35% | 55% / 55% / 55% | 18% / 17% / 16% | 43% / 43% / 43% | 11% / 10% / 10% | 46% / 46% / 46% | 18% / 18% / 18% | 100% / 100% / 100% | 79% / 79% / 79% |
| conversion threshold (-25% / +25%) | 1 pp | 34% / 34% / 35% | 55% / 55% / 55% | 18% / 17% / 16% | 43% / 43% / 43% | 11% / 10% / 10% | 46% / 46% / 46% | 18% / 18% / 18% | 100% / 100% / 100% | 79% / 79% / 79% |
| leisure cap (-25% / +25%) | 1 pp | 34% / 34% / 35% | 55% / 55% / 55% | 17% / 17% / 16% | 43% / 43% / 43% | 11% / 10% / 10% | 46% / 46% / 46% | 18% / 18% / 18% | 100% / 100% / 100% | 79% / 79% / 78% |
| conversion daily cap (-25% / +25%) | 0 pp | 35% / 34% / 34% | 55% / 55% / 55% | 16% / 17% / 17% | 43% / 43% / 43% | 10% / 10% / 11% | 46% / 46% / 46% | 18% / 18% / 18% | 100% / 100% / 100% | 79% / 79% / 79% |
| tense-evening chances (-25% / +25%) | 0 pp | 35% / 34% / 34% | 55% / 55% / 55% | 16% / 17% / 17% | 43% / 43% / 43% | 10% / 10% / 11% | 46% / 46% / 46% | 18% / 18% / 18% | 100% / 100% / 100% | 79% / 79% / 79% |
| unsettled-creature care (-25% / +25%) | 0 pp | 35% / 34% / 34% | 55% / 55% / 55% | 16% / 17% / 17% | 43% / 43% / 43% | 10% / 10% / 11% | 46% / 46% / 46% | 18% / 18% / 18% | 100% / 100% / 100% | 79% / 79% / 79% |
| L load: loan (-25% / +25%) | 0 pp | 34% / 34% / 34% | 55% / 55% / 55% | 17% / 17% / 17% | 43% / 43% / 43% | 10% / 10% / 10% | 46% / 46% / 46% | 18% / 18% / 18% | 100% / 100% / 100% | 79% / 79% / 79% |
| loan repayment window (5 days / 9 days) | 0 pp | 34% / 34% / 34% | 55% / 55% / 55% | 17% / 17% / 17% | 43% / 43% / 43% | 10% / 10% / 10% | 46% / 46% / 46% | 18% / 18% / 18% | 100% / 100% / 100% | 79% / 79% / 79% |
| sustained-S days (2 days / 4 days) | 0 pp | 34% / 34% / 34% | 55% / 55% / 55% | 17% / 17% / 17% | 43% / 43% / 43% | 10% / 10% / 10% | 46% / 46% / 46% | 18% / 18% / 18% | 100% / 100% / 100% | 79% / 79% / 79% |
| conversion rate (-25% / +25%) | 0 pp | 34% / 34% / 34% | 55% / 55% / 55% | 17% / 17% / 17% | 43% / 43% / 43% | 10% / 10% / 10% | 46% / 46% / 46% | 18% / 18% / 18% | 100% / 100% / 100% | 79% / 79% / 79% |
| L relief: good week (-25% / +25%) | 0 pp | 34% / 34% / 34% | 55% / 55% / 55% | 17% / 17% / 17% | 43% / 43% / 43% | 10% / 10% / 10% | 46% / 46% / 46% | 18% / 18% / 18% | 100% / 100% / 100% | 79% / 79% / 79% |
| NET factor (fixed; reference only) (-25% / +25%) | (reference) | 23% / 34% / 46% | 36% / 55% / 66% | 47% / 17% / 7% | 40% / 43% / 55% | 35% / 10% / 4% | 5% / 46% / 81% | 69% / 18% / 2% | 100% / 100% / 100% | 97% / 79% / 42% |

- **Strongest levers:** H (as designed), starting cash, rent and the busy-day threshold.
  - At −25% (10.5 h), imperfect careful's best falls to 22% and it misses the stress goal in 50% of runs.
  - At +25%, best is 37%.
- **Her crunch L load** is the strongest stress lever: at +25%, imperfect careful misses the stress goal in 33%.
- **Little effect (≤ 2 points):** the conversion numbers (threshold, rate, daily cap, sustained days), the
  tense-evening chances and the unsettled-creature care. Conversion is rare for careful players, and tense evenings
  are rare at their T.

## 12. Comparison with round 3

Round 3 (spec v0.4, `SIM_REPORT_round3.md`): starting cash $1,500, H = 62.5 h, stress numbers tuned far from the spec, no week-5 events. Round 4: the tuned v0.5 config. Both: with effects, story job declinable, 2,000 seeds. Round 3's tuned stress numbers are in §1 (last table).

| Policy | Parents' ending | Best | Good or better | Book finished | Finances good | Stress goal met | Average T | Peak T d29-35 | L day 42 (median) | End value (median) | Effects held | Effect boost (avg) | Story job taken |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 0% → 0% | 49% → 34% | 90% → 55% | 50% → 43% | 99% → 99% | 95% → 83% | 17 → 17 | 30 → 62 | 10 → 18 | 2,716 → 2,561 | 9.4 → 8.9 | +10% → +9% | 91% → 91% |
| Ideal careful | 0% → 0% | 72% → 56% | 98% → 90% | 73% → 58% | 100% → 99% | 98% → 90% | 15 → 15 | 28 → 61 | 6 → 12 | 2,714 → 2,611 | 9.6 → 9.1 | +10% → +9% | 92% → 92% |
| Book-heavy | 3% → 4% | 53% → 46% | 53% → 46% | 100% → 100% | 62% → 57% | 68% → 57% | 16 → 15 | 32 → 50 | 31 → 35 | 899 → 865 | 7.9 → 9.1 | +4% → +2% | 93% → 93% |
| Grinder | 6% → 1% | 0% → 0% | 0% → 0% | 0% → 0% | 72% → 96% | 0% → 0% | 91 → 73 | 100 → 100 | 99 → 83 | 1,314 → 3,117 | 7.2 → 7.3 | +14% → +15% | 77% → 95% |
| Careless | 57% → 62% | 0% → 0% | 0% → 0% | 0% → 0% | 7% → 8% | 0% → 1% | 48 → 34 | 99 → 99 | 99 → 99 | -312 → -378 | 7.5 → 7.6 | +5% → +4% | 69% → 69% |
| Greedy-optimal* | 0% → 1% | 0% → 0% | 0% → 0% | 0% → 0% | 99% → 98% | 0% → 0% | 73 → 66 | 100 → 100 | 99 → 98 | 3,469 → 3,431 | 7.4 → 7.3 | +16% → +16% | 62% → 57% |

Round 4 is harder for every careful-type policy:
- imperfect careful's best is 49% → 34% and good or better 90% → 55%;
- ideal careful's best is 72% → 56%.
The week-5 peak doubled (30 → 62), which is the v0.5 intent. Most of round 3's gap between imperfect careful and
its targets ("endings too good") is closed. It now sits slightly below them.

## 13. Recommended changes and re-run

The changes live in `data/economy.recommended.yaml` as an overlay on the tuned config. They are **not** merged into `economy.yaml`, pending the owner's review.

| Config key | Tuned value | Recommended | Why | Expected effect |
|---|---|---|---|---|
| `week5.illness.extra_care_hours` | 3 | 2 | The stress search scores only the §7.6 stress rows, so it pushed illness care to the top of its grid. At 3 h imperfect careful misses the illness care in 49% of runs (pet goal 70%) and its best ending is 34% (target 35-45%); ideal careful meets the stress goal in 89.5% (target >= 90%). | Imperfect careful best ~38%, good or better ~61%; ideal careful stress goal ~93%; stress targets 6/11 instead of 5/11 (2,000-seed probe). |
| `effects.pool.sunday_brunch` | price_per_use 25, long_relief 2 | price_per_use 10, long_relief 3 | Dead: no value-based policy picks it. A 2 h half-day only helps players who use weekend half-days, and $25 per use outweighs -2 L in every policy's estimate. | Picked by careful players in some runs; no longer flagged as dead. |

**Result:** 31 of 41 targets met (tuned config: 30).

Two changes, both from the tuning results. Both were tested on 2,000 seeds before being added. Nap-habit and
standing-desk changes were tried and left out (no effect).

### Acceptance targets with the recommendations

Main variant (with effects, story job declinable): **31 of 41 met.** The right-hand columns repeat the check with the story job always taken.

| Policy | Target | Result (declinable) | Met | Result (always taken) | Met |
|---|---|---|---|---|---|
| Imperfect careful | Finishes book ~40-50% | 46.8% | yes | 41.9% | yes |
| Imperfect careful | Best ~35-45% | 38.4% | yes | 34.2% | **no** |
| Imperfect careful | Good or better ~70-80% | 60.7% | **no** | 58.9% | **no** |
| Imperfect careful | Parents' ending <= 8% | 0.1% | yes | 0.1% | yes |
| Ideal careful | Parents' ending <= 2% | 0.1% | yes | 0.1% | yes |
| Book-heavy | Finishes book >= 95% | 100.0% | yes | 100.0% | yes |
| Book-heavy | Best ~45-55% | 46.9% | yes | 49.0% | yes |
| Book-heavy | Good or better = best (good ending <= 2%) | 0.0% | yes | 0.0% | yes |
| Book-heavy | Parents' ending or poor finances 15-30% | 16.8% | yes | 15.6% | yes |
| Grinder | Finishes book ~0% (<= 2%) | 0.0% | yes | 0.0% | yes |
| Grinder | Best 0% | 0.0% | yes | 0.0% | yes |
| Grinder | Good or better <= 10% | 0.0% | yes | 0.0% | yes |
| Grinder | Parents' ending <= 5% | 0.5% | yes | 0.4% | yes |
| Careless | Finishes book ~0-5% | 0.0% | yes | 0.0% | yes |
| Careless | Best ~0% (<= 2%) | 0.0% | yes | 0.0% | yes |
| Careless | Good or better <= 10% | 0.0% | yes | 0.0% | yes |
| Careless | Parents' ending or poor finances >= 60% | 78.0% | yes | 78.1% | yes |
| Greedy-optimal* | Best 0% | 0.0% | yes | 0.0% | yes |
| Greedy-optimal* | Good or better 0% | 0.0% | yes | 0.0% | yes |
| Imperfect careful | Average T over the run 25-40 | 15.0 | **no** | 15.2 | **no** |
| Imperfect careful | Median peak T in days 29-35 55-75 | 56.2 | yes | 56.2 | yes |
| Imperfect careful | Misses the stress goal in 10-15% of runs | 13.2% | yes | 13.3% | yes |
| Imperfect careful | S above 30 on >= 3 days of week 5 in >= 60% of runs | 49.8% | **no** | 49.8% | **no** |
| Ideal careful | Average T 15-35 | 12.5 | **no** | 12.8 | **no** |
| Ideal careful | Meets the stress goal in >= 90% of runs | 92.6% | yes | 92.8% | yes |
| Book-heavy | Average T 20-40 | 14.9 | **no** | 14.7 | **no** |
| Grinder | Average T 60-85 | 72.4 | yes | 72.7 | yes |
| Grinder | L >= 40 on day 42 in >= 80% of runs | 98.4% | yes | 98.4% | yes |
| Grinder | Fails the stress goal in >= 80% of runs | 99.9% | yes | 99.9% | yes |
| Grinder | Median days at T = 100 <= 5 (no plateau) | 13 days | **no** | 13 days | **no** |
| Imperfect careful | Lowest cash in days 28-35 in >= 60% of runs | 60.8% | yes | 64.1% | yes |
| Imperfect careful | Holds 7-9 effects at the end | 9.0 | **no** | 9.0 | yes |
| Effects | No single offered effect in > 70% of top-decile runs (any policy) | highest: specialist_niche for careful, 72% | **no** | highest: deposit_terms for careless, 72% | **no** |
| Imperfect careful | CAT tool picked 40-60% of the time when offered | 44% | yes | 44% | yes |
| Effects | No dead effects | nap_habit | **no** | nap_habit | **no** |
| Effects | Every shop item bought by a value-based policy in >= 10% of runs | standing_desk below 10% | **no** | standing_desk below 10% | **no** |
| Imperfect careful | Effect boost: average +5-12% | +9.2% | yes | +9.1% | yes |
| Imperfect careful | Effect boost: last 5 workdays +10-20% | +10.8% | yes | +10.8% | yes |
| Imperfect careful | Feedback: longest gap without a job payment <= 10 days in >= 80% of runs | 82% | yes | 81% | yes |
| Imperfect careful | Story job accepted in >= 70% of runs (declinable) | 91% | yes | 100% | yes |
| Imperfect careful | Accepts client C's urgent commission in 50-80% of runs | 67% | yes | 67% | yes |

### Endings with the recommendations

Tier shares of all runs; goal rates over all runs (a parents' run is measured up to its last day). "Most missed" counts runs that did not end with the parents. *Greedy-optimal is search-based and reads the run's future offers.

### With effects, story job declinable (main)

| Policy | Best | Good | Mixed | Hard | Parents | Good or better | Goal: pet | Goal: relationship | Goal: book | Goal: stress | Goal: finances | Most missed goal (share of all runs) | Book near-finished |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 38% | 22% | 28% | 11% | 0% | 61% | 72% | 86% | 47% | 87% | 99% | book (53%) | 31% |
| Ideal careful | 61% | 32% | 6% | 2% | 0% | 93% | 100% | 98% | 63% | 93% | 100% | book (37%) | 27% |
| Book-heavy | 47% | 0% | 45% | 4% | 4% | 47% | 100% | 94% | 100% | 58% | 59% | stress (38%) | 0% |
| Grinder | 0% | 0% | 0% | 99% | 1% | 0% | 0% | 0% | 0% | 0% | 96% | book (99%) | 0% |
| Careless | 0% | 0% | 0% | 39% | 61% | 0% | 0% | 0% | 0% | 1% | 8% | book (39%) | 0% |
| Greedy-optimal* | 0% | 0% | 0% | 99% | 1% | 0% | 0% | 0% | 0% | 0% | 98% | book (99%) | 0% |

Money tiers (with effects, story job declinable): good = no debt and end value ≥ $750; okay = no debt, less; poor = a loan or deferred rent still open on day 42.

| Policy | Money: good | Money: okay | Money: poor | Money: parents | Parents or poor | Loan taken | Loan after day 35 | Loan open on day 42 |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 99% | 0% | 0% | 0% | 0% | 1% | 1% | 0% |
| Ideal careful | 100% | 0% | 0% | 0% | 0% | 1% | 1% | 0% |
| Book-heavy | 59% | 25% | 13% | 4% | 17% | 20% | 20% | 13% |
| Grinder | 96% | 2% | 1% | 1% | 2% | 2% | 2% | 1% |
| Careless | 8% | 14% | 17% | 61% | 78% | 81% | 74% | 17% |
| Greedy-optimal* | 98% | 0% | 0% | 1% | 1% | 3% | 2% | 0% |

### With effects, story job always taken

| Policy | Best | Good | Mixed | Hard | Parents | Good or better | Goal: pet | Goal: relationship | Goal: book | Goal: stress | Goal: finances | Most missed goal (share of all runs) | Book near-finished |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 34% | 25% | 29% | 12% | 0% | 59% | 71% | 84% | 42% | 87% | 99% | book (58%) | 31% |
| Ideal careful | 55% | 38% | 5% | 2% | 0% | 93% | 100% | 98% | 57% | 93% | 100% | book (43%) | 30% |
| Book-heavy | 49% | 0% | 44% | 4% | 3% | 49% | 100% | 94% | 100% | 60% | 60% | stress (36%) | 0% |
| Grinder | 0% | 0% | 0% | 100% | 0% | 0% | 0% | 0% | 0% | 0% | 97% | book (100%) | 0% |
| Careless | 0% | 0% | 0% | 41% | 59% | 0% | 0% | 0% | 0% | 1% | 7% | book (41%) | 0% |
| Greedy-optimal* | 0% | 0% | 0% | 99% | 1% | 0% | 0% | 0% | 0% | 0% | 99% | book (99%) | 0% |

Money tiers (with effects, story job always taken): good = no debt and end value ≥ $750; okay = no debt, less; poor = a loan or deferred rent still open on day 42.

| Policy | Money: good | Money: okay | Money: poor | Money: parents | Parents or poor | Loan taken | Loan after day 35 | Loan open on day 42 |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 99% | 0% | 0% | 0% | 0% | 1% | 1% | 0% |
| Ideal careful | 100% | 0% | 0% | 0% | 0% | 1% | 1% | 0% |
| Book-heavy | 60% | 24% | 12% | 3% | 16% | 19% | 19% | 12% |
| Grinder | 97% | 2% | 1% | 0% | 2% | 2% | 2% | 1% |
| Careless | 7% | 14% | 19% | 59% | 78% | 81% | 75% | 19% |
| Greedy-optimal* | 99% | 0% | 0% | 1% | 1% | 2% | 1% | 0% |

### Stress with the recommendations

| Policy | Average T | Peak T d29-35 (median) | L on day 42 (median) | L >= 40 on day 42 | Days T > 70 | Days at T = 100 (median) | Avg T d36-42 | Conversion days | Conversion-cap days | S moved into L | Illness days | Stress goal met |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 15.0 | 56 | 14 | 13% | 1.1 | 0 | 26 | 0.6 | 0.5 | 0.5 | 0.05 | 87% |
| Ideal careful | 12.5 | 55 | 6 | 7% | 0.7 | 0 | 18 | 0.7 | 0.5 | 0.5 | 0.03 | 93% |
| Book-heavy | 14.9 | 47 | 34 | 43% | 1.9 | 0 | 39 | 0.0 | 0.0 | 0.0 | 0.09 | 58% |
| Grinder | 72.4 | 100 | 82 | 98% | 22.0 | 13 | 98 | 20.6 | 19.7 | 19.9 | 2.48 | 0% |
| Careless | 33.7 | 97 | 99 | 99% | 9.0 | 3 | 92 | 0.4 | 0.3 | 0.4 | 0.69 | 1% |

![Stress over time, recommended](charts/stress_over_time_recommended_round4.png)

![Cash over time, recommended](charts/cash_over_time_recommended_round4.png)

- **Illness care 3 h → 2 h** trades one stress target for two ending targets:
  - imperfect careful's best 34% → 38% (in band) and good or better 55% → 61%;
  - ideal careful's stress goal 89.5% → 92.6% (in band);
  - but imperfect careful's "S above 30 on ≥ 3 days of week 5" falls from 64% to 50% (target ≥ 60%).
  Total: 31 of 41 targets.
- **Brunch at $10 and −3 L** is no longer dead.

## 14. Open issues

**Owner decisions and questions**
1. **Her deadline evening is day 32 (Thursday)** (owner decision, 2026-11-28): the spec's "day 33 (Thursday)"
   conflicted with day 1 = Monday. She is available that evening even though Thursday isn't one of her crunch
   evenings.
2. **Imperfect careful's busy-day slip trigger is a fixed 13 h** (`slip_busy_hours` in `data/policies.yaml`), read
   from §10.2's "obligations exceed 13 h". It is kept apart from the tunable S busy-day threshold. In a first full
   run, the slips followed the S threshold, and the search lowered that to 11 h. Imperfect careful then slipped on
   ~12 days per run: best 7%, good or better 11%, relationship goal 28%. Please confirm the fixed reading;
   `slip_busy_hours: null` restores the tie.
3. **Average-T targets look out of reach** with the listed parameters: 15–17 for careful players (targets 25–40,
   15–35, 20–40). Their days outside week 5 have almost no S. Raising L to lift the average makes the stress goal
   fail (book-heavy is already at 57%). Options: lower the targets to 12–25, or add everyday S outside week 5
   (e.g. a weekly admin or client-pressure driver). Design call.
4. **The stress search ignores endings.** It scores only §7.6 rows, so it set week-5 sizes (illness care 3 h,
   commission 6,000 words, broken night 4 h) that cost imperfect careful ending targets. The overlay undoes the
   largest one. Should the stress search also score the §9.3 ending rows?
5. **Grinder plateau:** 13 days at T = 100 (target ≤ 5). The conversion cap limits L, but S alone saturates: the
   grinder's median S is 96–99 on days 31–33. Capping S, or a stronger nightly S recovery at high S, would be a structural change.
6. **L ≥ 40 is a trap** (§10.4), driven by the tuned money loads (rent due +8 L per day, runway +3/+4). Is that
   wanted, or should high L decay faster (e.g. calm days worth more above 40)?
7. **Book-heavy's stress goal is 57%** and its L on day 42 is ≥ 40 in 44% of runs, through the same money loads.
   No target covers book-heavy's stress goal. Is this the intended price of writing?
8. **Unstable alternation:** three cycles without the cash and stress numbers repeating (cash 1,400 ↔ 1,500). The
   score differences between the last values are tiny. A fourth cycle would likely keep swapping.
9. **Weekly trap states start on day 35.** Tense evenings need T > 60, which careful players reach only in week 5.
   So "tense evenings two weeks in a row" and the spiral first appear at day 35 or 42, and §10.7's "entered
   before day 35" rule gives them no rescue test. Moving the cut-off to day 36 would include them.
10. **Dead effects:** nap habit (tried at S > 35: still dead) and Sunday brunch (fixed by the overlay). The standing
    desk is unsold even at $90. Specialist niche is in 73% of careful's top decile (limit 70%).

**Interpretation choices (sim)**
- Client C's urgent commission is a rush job for every rule: the rush specialist's rate, the night owl's relief
  and rush S. Lateness works as for any job (deadline end of day 32; a late delivery still pays).
- A tense deadline evening still counts as met (≥ 2 h spent), but adds its +3 S / +1 L.
- Missing the deadline evening makes the week missed (+6 L) and adds +4 L.
- When a day overflows 24 h, a planned deadline evening is kept, and book and paid work are cut first. Other
  days, her time is cut first (round-3 rule).
- The broken night is not clamped to the minimum sleep. Obligations (busy-day rule) add the hours without netting
  overlaps (reading aloud, quiet company).
- Her crunch week's relief (−1 S per hour with her) counts only on weekday evenings.
- Strain tiers use the morning's T. The unsettled creature's extra care is part of that day's pet-care need.
- Crisis-risk valuation is a proxy: each policy projects its own cash to day 42 from visible data (88% of
  medium/large jobs, 10-day pay lag) and values an effect by how much it lifts the projected low.
- Trap definitions and rescue lengths are sim choices (`sim/src/failure.py`, `data/policies.yaml` `rescue`).
  "Recovers" means one day out of the state within 7 days.
- Book lost for good means the remaining words no longer fit the policy's own book hours at base speed.
