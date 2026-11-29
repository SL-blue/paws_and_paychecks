# Paws & Paychecks: economy simulation report — round 4 (spec v0.5)

Reproduce with `python -m sim.run --all` (2,000 seeds per policy and variant; deterministic per (config, policy, seed)). Earlier rounds: `SIM_REPORT_round1.md`, `SIM_REPORT_round2.md`, `SIM_REPORT_round3.md`.

## 1. Tuning: stress and cash (alternating), H, cash re-check, CAT price

- **Starting cash (after day-1 rent): $1,500** (after the cycles: $1,500).
- **Book: H = 57.5 hours** of hard chapters left (±5% per run: 54.6–60.4 h). With a whole book of 215 h (sim choice), the implied starting progress is **73%**.
- **CAT tool: $55/week.**
- **Stress/cash cycles: 3**; stopped because not stable after 3 cycles (the spec's maximum); the last cycle's values are used.

Order (§10.3): stress search ↔ starting-cash search until stable (at most 3 cycles) → H → starting cash again → CAT price. Stress numbers start from the v0.4 spec values (§7.1), not round 3's.

**Stress search.** One coordinate pass per cycle: each parameter in turn, in §7.6's suggested order, over the values listed, with the others fixed, at the cycle's current starting cash. Each point runs imperfect careful, ideal careful, book-heavy and grinder, with effects and the story job declinable, 600 seeds. A value is chosen by the smallest total distance to the eleven §7.6 targets (shares in points of 100%, stress levels in points of 100, days at T = 100 in points of 42), then by targets met, then by closeness to the current value.

**Cash search.** 800–2,400 in steps of 100; each point runs the five player policies, 2,000 seeds. Scored on the §9.3 rows except book-finish (H sets those), plus imperfect careful's low-point target: most met, then smallest distance, then lower cash.

### Cycle 1: stress pass at $1,500, then cash → $1,300

Stress parameters moved in this pass: `words`, `extra_care_hours`, `broken_night_hours`, `busy_day_threshold`, `busy_day_hour`, `threshold`, `share`, `daily_cap`, `sleep_recovery_full`, `sleep_recovery_short`, `runway_low`, `runway_very_low`, `rent_due`, `her_crunch_day`, `payment_arrives`, `book_milestone`, `tense_chance`, `tense_chance`, `pet_extra_hours`.

| Parameter | Before | Chosen | Values tried | §7.6 met | Distance |
|---|---|---|---|---|---|
| `week5.urgent_commission.words` | 4000 | **6000** (moved) | 3000, 4000, 5000, 6000, 7000 | 4/11 | 1.541 |
| `week5.illness.extra_care_hours` | 1.5 | **3** (moved) | 1, 1.5, 2, 2.5, 3 | 4/11 | 1.355 |
| `week5.illness.broken_night_hours` | 2 | **4** (moved) | 1, 2, 3, 4 | 4/11 | 1.087 |
| `stress.short.busy_day_threshold` | 13 | **10** (moved) | 10, 11, 12, 13, 14 | 4/11 | 1.070 |
| `stress.short.busy_day_hour` | 1 | **2** (moved) | 1, 2, 3, 4 | 5/11 | 1.053 |
| `stress.conversion.threshold` | 60 | **40** (moved) | 40, 45, 50, 55, 60 | 5/11 | 1.044 |
| `stress.conversion.share` | 0.25 | **0.5** (moved) | 0.1, 0.25, 0.4, 0.5 | 5/11 | 1.039 |
| `stress.conversion.daily_cap` | 4 | **8** (moved) | 1, 2, 3, 4, 6, 8 | 6/11 | 1.022 |
| `stress.short.sleep_recovery_full` | 0.3 | **0.15** (moved) | 0.15, 0.2, 0.25, 0.3, 0.4 | 6/11 | 1.016 |
| `stress.short.sleep_recovery_short` | 0.15 | **0.25** (moved) | 0.05, 0.1, 0.15, 0.2, 0.25 | 5/11 | 0.912 |
| `stress.long.runway_low` | 1 | **0.5** (moved) | 0.5, 1, 2, 3 | 5/11 | 0.891 |
| `stress.long.runway_very_low` | 2 | **3** (moved) | 1, 2, 3, 4 | 5/11 | 0.885 |
| `stress.long.rent_due` | 2 | **8** (moved) | 1, 2, 4, 6, 8 | 6/11 | 0.804 |
| `stress.long.her_crunch_day` | 1 | **3** (moved) | 0.5, 1, 2, 3, 4 | 6/11 | 0.705 |
| `stress.long.payment_arrives` | -2 | **-3** (moved) | -3, -2, -1, -0.5 | 6/11 | 0.603 |
| `stress.long.book_milestone` | -8 | **-10** (moved) | -10, -8, -6, -4, -2 | 6/11 | 0.595 |
| `stress.long.her_good_week` | -3 | **-3** | -4, -3, -2, -1, 0 | 6/11 | 0.595 |
| `stress.long.calm_day` | -1 | **-1** | -1, -0.5, 0 | 6/11 | 0.595 |
| `strain.tiers.0.tense_chance` | 0.25 | **0.15** (moved) | 0.15, 0.25, 0.35, 0.45 | 6/11 | 0.592 |
| `strain.tiers.1.tense_chance` | 0.4 | **0.3** (moved) | 0.3, 0.4, 0.5, 0.6 | 6/11 | 0.591 |
| `strain.tiers.0.pet_extra_hours` | 0.25 | **0.25** | 0.25, 0.5 | 6/11 | 0.591 |
| `strain.tiers.1.pet_extra_hours` | 0.5 | **0.75** (moved) | 0.5, 0.75, 1, 1.25 | 6/11 | 0.591 |

<details><summary>Cash search, cycle 1</summary>

| Start cash | Imp. careful parents (<=8%) | Imp. careful best (35-45%) | Imp. careful good+ (70-80%) | Imp. careful low d28-35 (>=60%) | Ideal careful parents (<=2%) | Book-heavy best (45-55%) | Book-heavy good (<=2%) | Book-heavy parents/poor (15-30%) | Grinder parents (<=5%) | Careless parents/poor (>=60%) | Met | Distance |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 800 | 5% | 2% | 4% | 71% | 1% | 7% | 0% | 68% | 61% | 95% | 9/14 | 2.300 |
| 900 | 4% | 2% | 5% | 66% | 1% | 14% | 0% | 57% | 41% | 92% | 9/14 | 1.906 |
| 1,000 | 2% | 2% | 6% | 68% | 1% | 20% | 0% | 45% | 24% | 91% | 9/14 | 1.557 |
| 1,100 | 1% | 3% | 6% | 69% | 0% | 28% | 0% | 37% | 11% | 89% | 9/14 | 1.267 |
| 1,200 | 1% | 2% | 6% | 70% | 0% | 37% | 0% | 30% | 5% | 86% | 11/14 | 1.044 |
| 1,300 **(chosen)** | 0% | 3% | 6% | 67% | 0% | 47% | 0% | 23% | 2% | 82% | 12/14 | 0.958 |
| 1,400 | 0% | 3% | 7% | 67% | 0% | 56% | 0% | 16% | 1% | 77% | 11/14 | 0.958 |
| 1,500 | 0% | 3% | 7% | 67% | 0% | 65% | 0% | 10% | 0% | 72% | 10/14 | 1.090 |
| 1,600 | 0% | 3% | 7% | 68% | 0% | 73% | 0% | 7% | 0% | 66% | 10/14 | 1.204 |
| 1,700 | 0% | 3% | 7% | 68% | 0% | 79% | 0% | 5% | 0% | 58% | 9/14 | 1.307 |
| 1,800 | 0% | 3% | 7% | 69% | 0% | 85% | 0% | 4% | 0% | 53% | 9/14 | 1.431 |
| 1,900 | 0% | 3% | 7% | 70% | 0% | 90% | 0% | 3% | 0% | 45% | 9/14 | 1.574 |
| 2,000 | 0% | 3% | 7% | 70% | 0% | 93% | 0% | 2% | 0% | 38% | 9/14 | 1.683 |
| 2,100 | 0% | 3% | 7% | 70% | 0% | 96% | 0% | 1% | 0% | 31% | 9/14 | 1.780 |
| 2,200 | 0% | 3% | 7% | 70% | 0% | 97% | 0% | 1% | 0% | 27% | 9/14 | 1.842 |
| 2,300 | 0% | 3% | 8% | 71% | 0% | 98% | 0% | 0% | 0% | 21% | 9/14 | 1.913 |
| 2,400 | 0% | 3% | 7% | 71% | 0% | 99% | 0% | 0% | 0% | 16% | 9/14 | 1.975 |

</details>

### Cycle 2: stress pass at $1,300, then cash → $1,400

Stress parameters moved in this pass: `words`, `busy_day_threshold`, `daily_cap`, `runway_low`, `runway_very_low`, `book_milestone`, `her_good_week`, `tense_chance`.

| Parameter | Before | Chosen | Values tried | §7.6 met | Distance |
|---|---|---|---|---|---|
| `week5.urgent_commission.words` | 6000 | **3000** (moved) | 3000, 4000, 5000, 6000, 7000 | 6/11 | 0.675 |
| `week5.illness.extra_care_hours` | 3 | **3** | 1, 1.5, 2, 2.5, 3 | 6/11 | 0.675 |
| `week5.illness.broken_night_hours` | 4 | **4** | 1, 2, 3, 4 | 6/11 | 0.675 |
| `stress.short.busy_day_threshold` | 10 | **11** (moved) | 10, 11, 12, 13, 14 | 7/11 | 0.441 |
| `stress.short.busy_day_hour` | 2 | **2** | 1, 2, 3, 4 | 7/11 | 0.441 |
| `stress.conversion.threshold` | 40 | **40** | 40, 45, 50, 55, 60 | 7/11 | 0.441 |
| `stress.conversion.share` | 0.5 | **0.5** | 0.1, 0.25, 0.4, 0.5 | 7/11 | 0.441 |
| `stress.conversion.daily_cap` | 8 | **1** (moved) | 1, 2, 3, 4, 6, 8 | 6/11 | 0.418 |
| `stress.short.sleep_recovery_full` | 0.15 | **0.15** | 0.15, 0.2, 0.25, 0.3, 0.4 | 6/11 | 0.418 |
| `stress.short.sleep_recovery_short` | 0.25 | **0.25** | 0.05, 0.1, 0.15, 0.2, 0.25 | 6/11 | 0.418 |
| `stress.long.runway_low` | 0.5 | **3** (moved) | 0.5, 1, 2, 3 | 7/11 | 0.403 |
| `stress.long.runway_very_low` | 3 | **4** (moved) | 1, 2, 3, 4 | 7/11 | 0.395 |
| `stress.long.rent_due` | 8 | **8** | 1, 2, 4, 6, 8 | 7/11 | 0.395 |
| `stress.long.her_crunch_day` | 3 | **3** | 0.5, 1, 2, 3, 4 | 7/11 | 0.395 |
| `stress.long.payment_arrives` | -3 | **-3** | -3, -2, -1, -0.5 | 7/11 | 0.395 |
| `stress.long.book_milestone` | -10 | **-4** (moved) | -10, -8, -6, -4, -2 | 6/11 | 0.383 |
| `stress.long.her_good_week` | -3 | **-2** (moved) | -4, -3, -2, -1, 0 | 6/11 | 0.376 |
| `stress.long.calm_day` | -1 | **-1** | -1, -0.5, 0 | 6/11 | 0.376 |
| `strain.tiers.0.tense_chance` | 0.15 | **0.15** | 0.15, 0.25, 0.35, 0.45 | 6/11 | 0.376 |
| `strain.tiers.1.tense_chance` | 0.3 | **0.5** (moved) | 0.3, 0.4, 0.5, 0.6 | 6/11 | 0.376 |
| `strain.tiers.0.pet_extra_hours` | 0.25 | **0.25** | 0.25, 0.5 | 6/11 | 0.376 |
| `strain.tiers.1.pet_extra_hours` | 0.75 | **0.75** | 0.5, 0.75, 1, 1.25 | 6/11 | 0.376 |

<details><summary>Cash search, cycle 2</summary>

| Start cash | Imp. careful parents (<=8%) | Imp. careful best (35-45%) | Imp. careful good+ (70-80%) | Imp. careful low d28-35 (>=60%) | Ideal careful parents (<=2%) | Book-heavy best (45-55%) | Book-heavy good (<=2%) | Book-heavy parents/poor (15-30%) | Grinder parents (<=5%) | Careless parents/poor (>=60%) | Met | Distance |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 800 | 6% | 2% | 6% | 70% | 2% | 5% | 0% | 70% | 49% | 96% | 9/14 | 2.204 |
| 900 | 4% | 3% | 7% | 67% | 1% | 11% | 0% | 57% | 29% | 94% | 9/14 | 1.792 |
| 1,000 | 2% | 4% | 9% | 67% | 0% | 17% | 0% | 47% | 16% | 92% | 9/14 | 1.488 |
| 1,100 | 1% | 4% | 9% | 69% | 0% | 25% | 0% | 37% | 7% | 90% | 9/14 | 1.216 |
| 1,200 | 1% | 4% | 10% | 69% | 0% | 35% | 0% | 29% | 3% | 86% | 11/14 | 1.013 |
| 1,300 | 0% | 4% | 10% | 67% | 0% | 44% | 0% | 22% | 1% | 83% | 11/14 | 0.915 |
| 1,400 **(chosen)** | 0% | 4% | 11% | 67% | 0% | 55% | 0% | 16% | 0% | 78% | 12/14 | 0.898 |
| 1,500 | 0% | 4% | 11% | 68% | 0% | 63% | 0% | 12% | 0% | 72% | 10/14 | 1.003 |
| 1,600 | 0% | 4% | 12% | 68% | 0% | 72% | 0% | 8% | 0% | 66% | 10/14 | 1.121 |
| 1,700 | 0% | 5% | 12% | 68% | 0% | 80% | 0% | 6% | 0% | 58% | 9/14 | 1.243 |
| 1,800 | 0% | 5% | 12% | 69% | 0% | 85% | 0% | 4% | 0% | 52% | 9/14 | 1.370 |
| 1,900 | 0% | 5% | 12% | 69% | 0% | 90% | 0% | 2% | 0% | 45% | 9/14 | 1.519 |
| 2,000 | 0% | 5% | 12% | 69% | 0% | 94% | 0% | 2% | 0% | 38% | 9/14 | 1.625 |
| 2,100 | 0% | 5% | 12% | 69% | 0% | 96% | 0% | 1% | 0% | 31% | 9/14 | 1.717 |
| 2,200 | 0% | 5% | 12% | 69% | 0% | 98% | 0% | 1% | 0% | 27% | 9/14 | 1.787 |
| 2,300 | 0% | 5% | 12% | 70% | 0% | 99% | 0% | 1% | 0% | 21% | 9/14 | 1.847 |
| 2,400 | 0% | 5% | 12% | 70% | 0% | 100% | 0% | 0% | 0% | 16% | 9/14 | 1.912 |

</details>

### Cycle 3: stress pass at $1,400, then cash → $1,500

Stress parameters moved in this pass: `words`, `threshold`, `book_milestone`, `tense_chance`.

| Parameter | Before | Chosen | Values tried | §7.6 met | Distance |
|---|---|---|---|---|---|
| `week5.urgent_commission.words` | 3000 | **7000** (moved) | 3000, 4000, 5000, 6000, 7000 | 7/11 | 0.383 |
| `week5.illness.extra_care_hours` | 3 | **3** | 1, 1.5, 2, 2.5, 3 | 7/11 | 0.383 |
| `week5.illness.broken_night_hours` | 4 | **4** | 1, 2, 3, 4 | 7/11 | 0.383 |
| `stress.short.busy_day_threshold` | 11 | **11** | 10, 11, 12, 13, 14 | 7/11 | 0.383 |
| `stress.short.busy_day_hour` | 2 | **2** | 1, 2, 3, 4 | 7/11 | 0.383 |
| `stress.conversion.threshold` | 40 | **60** (moved) | 40, 45, 50, 55, 60 | 7/11 | 0.363 |
| `stress.conversion.share` | 0.5 | **0.5** | 0.1, 0.25, 0.4, 0.5 | 7/11 | 0.363 |
| `stress.conversion.daily_cap` | 1 | **1** | 1, 2, 3, 4, 6, 8 | 7/11 | 0.363 |
| `stress.short.sleep_recovery_full` | 0.15 | **0.15** | 0.15, 0.2, 0.25, 0.3, 0.4 | 7/11 | 0.363 |
| `stress.short.sleep_recovery_short` | 0.25 | **0.25** | 0.05, 0.1, 0.15, 0.2, 0.25 | 7/11 | 0.363 |
| `stress.long.runway_low` | 3 | **3** | 0.5, 1, 2, 3 | 7/11 | 0.363 |
| `stress.long.runway_very_low` | 4 | **4** | 1, 2, 3, 4 | 7/11 | 0.363 |
| `stress.long.rent_due` | 8 | **8** | 1, 2, 4, 6, 8 | 7/11 | 0.363 |
| `stress.long.her_crunch_day` | 3 | **3** | 0.5, 1, 2, 3, 4 | 7/11 | 0.363 |
| `stress.long.payment_arrives` | -3 | **-3** | -3, -2, -1, -0.5 | 7/11 | 0.363 |
| `stress.long.book_milestone` | -4 | **-2** (moved) | -10, -8, -6, -4, -2 | 6/11 | 0.356 |
| `stress.long.her_good_week` | -2 | **-2** | -4, -3, -2, -1, 0 | 6/11 | 0.356 |
| `stress.long.calm_day` | -1 | **-1** | -1, -0.5, 0 | 6/11 | 0.356 |
| `strain.tiers.0.tense_chance` | 0.15 | **0.15** | 0.15, 0.25, 0.35, 0.45 | 6/11 | 0.356 |
| `strain.tiers.1.tense_chance` | 0.5 | **0.3** (moved) | 0.3, 0.4, 0.5, 0.6 | 6/11 | 0.354 |
| `strain.tiers.0.pet_extra_hours` | 0.25 | **0.25** | 0.25, 0.5 | 6/11 | 0.354 |
| `strain.tiers.1.pet_extra_hours` | 0.75 | **0.75** | 0.5, 0.75, 1, 1.25 | 6/11 | 0.354 |

<details><summary>Cash search, cycle 3</summary>

| Start cash | Imp. careful parents (<=8%) | Imp. careful best (35-45%) | Imp. careful good+ (70-80%) | Imp. careful low d28-35 (>=60%) | Ideal careful parents (<=2%) | Book-heavy best (45-55%) | Book-heavy good (<=2%) | Book-heavy parents/poor (15-30%) | Grinder parents (<=5%) | Careless parents/poor (>=60%) | Met | Distance |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 800 | 6% | 2% | 5% | 69% | 2% | 3% | 0% | 75% | 45% | 95% | 9/14 | 2.249 |
| 900 | 4% | 3% | 7% | 65% | 1% | 7% | 0% | 64% | 26% | 93% | 9/14 | 1.870 |
| 1,000 | 2% | 4% | 8% | 66% | 1% | 11% | 0% | 52% | 14% | 91% | 9/14 | 1.575 |
| 1,100 | 1% | 4% | 9% | 68% | 0% | 17% | 0% | 42% | 7% | 89% | 9/14 | 1.340 |
| 1,200 | 1% | 4% | 10% | 69% | 0% | 25% | 0% | 34% | 3% | 86% | 10/14 | 1.157 |
| 1,300 | 1% | 4% | 10% | 66% | 0% | 33% | 0% | 26% | 1% | 82% | 11/14 | 1.030 |
| 1,400 | 0% | 4% | 11% | 66% | 0% | 42% | 0% | 20% | 0% | 77% | 11/14 | 0.927 |
| 1,500 **(chosen)** | 0% | 4% | 11% | 66% | 0% | 52% | 0% | 14% | 0% | 72% | 11/14 | 0.907 |
| 1,600 | 0% | 4% | 11% | 66% | 0% | 62% | 0% | 10% | 0% | 65% | 10/14 | 1.012 |
| 1,700 | 0% | 5% | 11% | 67% | 0% | 70% | 0% | 7% | 0% | 58% | 9/14 | 1.143 |
| 1,800 | 0% | 5% | 12% | 68% | 0% | 78% | 0% | 4% | 0% | 52% | 9/14 | 1.303 |
| 1,900 | 0% | 5% | 12% | 68% | 0% | 84% | 0% | 3% | 0% | 44% | 9/14 | 1.454 |
| 2,000 | 0% | 5% | 12% | 68% | 0% | 89% | 0% | 2% | 0% | 37% | 9/14 | 1.584 |
| 2,100 | 0% | 5% | 12% | 69% | 0% | 93% | 0% | 1% | 0% | 31% | 9/14 | 1.689 |
| 2,200 | 0% | 5% | 12% | 69% | 0% | 95% | 0% | 1% | 0% | 27% | 9/14 | 1.755 |
| 2,300 | 0% | 5% | 12% | 69% | 0% | 97% | 0% | 0% | 0% | 21% | 9/14 | 1.839 |
| 2,400 | 0% | 5% | 12% | 69% | 0% | 98% | 0% | 0% | 0% | 16% | 9/14 | 1.904 |

</details>

### H (starting cash $1,500); target: imperfect careful finishes ~40–50% (aim 45%)

| H (hours) | Imp. careful finishes | Imp. careful near-finished | Imp. careful best | Imp. careful good+ | Ideal careful finishes | Book-heavy finishes | Book-heavy best |
|---|---|---|---|---|---|---|---|
| 50 | 71% | 18% | 10% | 12% | 88% | 100% | 53% |
| 52.5 | 63% | 23% | 10% | 12% | 82% | 100% | 53% |
| 55 | 54% | 28% | 8% | 11% | 74% | 100% | 53% |
| 57.5 **(chosen)** | 45% | 32% | 7% | 11% | 63% | 100% | 53% |
| 60 | 37% | 35% | 6% | 11% | 54% | 100% | 52% |
| 62.5 | 29% | 36% | 4% | 11% | 45% | 100% | 52% |
| 65 | 19% | 37% | 3% | 11% | 32% | 100% | 52% |
| 67.5 | 11% | 38% | 2% | 11% | 19% | 100% | 52% |
| 70 | 5% | 37% | 1% | 11% | 9% | 100% | 52% |
| 72.5 | 2% | 33% | 0% | 11% | 4% | 100% | 51% |
| 75 | 0% | 27% | 0% | 11% | 1% | 100% | 50% |
| 77.5 | 0% | 19% | 0% | 11% | 0% | 100% | 48% |
| 80 | 0% | 12% | 0% | 11% | 0% | 100% | 47% |

### Starting cash, re-check (H = 57.5)

| Start cash | Imp. careful parents (<=8%) | Imp. careful best (35-45%) | Imp. careful good+ (70-80%) | Imp. careful low d28-35 (>=60%) | Ideal careful parents (<=2%) | Book-heavy best (45-55%) | Book-heavy good (<=2%) | Book-heavy parents/poor (15-30%) | Grinder parents (<=5%) | Careless parents/poor (>=60%) | Met | Distance |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 800 | 6% | 3% | 6% | 69% | 2% | 3% | 0% | 75% | 45% | 95% | 9/14 | 2.223 |
| 900 | 4% | 4% | 7% | 65% | 1% | 8% | 0% | 63% | 26% | 93% | 9/14 | 1.847 |
| 1,000 | 2% | 6% | 8% | 67% | 0% | 11% | 0% | 52% | 14% | 91% | 9/14 | 1.558 |
| 1,100 | 1% | 6% | 9% | 68% | 0% | 17% | 0% | 42% | 7% | 89% | 9/14 | 1.312 |
| 1,200 | 1% | 6% | 10% | 69% | 0% | 25% | 0% | 34% | 3% | 86% | 10/14 | 1.129 |
| 1,300 | 1% | 6% | 10% | 66% | 0% | 34% | 0% | 25% | 1% | 82% | 11/14 | 1.000 |
| 1,400 | 0% | 7% | 11% | 66% | 0% | 43% | 0% | 20% | 0% | 77% | 11/14 | 0.899 |
| 1,500 **(chosen)** | 0% | 7% | 11% | 66% | 0% | 53% | 0% | 14% | 0% | 72% | 11/14 | 0.878 |
| 1,600 | 0% | 7% | 11% | 66% | 0% | 62% | 0% | 10% | 0% | 65% | 10/14 | 0.986 |
| 1,700 | 0% | 8% | 12% | 67% | 0% | 71% | 0% | 7% | 0% | 58% | 9/14 | 1.114 |
| 1,800 | 0% | 8% | 12% | 67% | 0% | 79% | 0% | 4% | 0% | 52% | 9/14 | 1.275 |
| 1,900 | 0% | 8% | 12% | 68% | 0% | 84% | 0% | 3% | 0% | 44% | 9/14 | 1.423 |
| 2,000 | 0% | 8% | 12% | 68% | 0% | 89% | 0% | 2% | 0% | 37% | 9/14 | 1.547 |
| 2,100 | 0% | 8% | 12% | 68% | 0% | 93% | 0% | 1% | 0% | 31% | 9/14 | 1.659 |
| 2,200 | 0% | 8% | 12% | 68% | 0% | 95% | 0% | 1% | 0% | 27% | 9/14 | 1.728 |
| 2,300 | 0% | 8% | 12% | 69% | 0% | 97% | 0% | 0% | 0% | 21% | 9/14 | 1.811 |
| 2,400 | 0% | 8% | 12% | 69% | 0% | 98% | 0% | 0% | 0% | 16% | 9/14 | 1.873 |

### CAT-tool price; target: imperfect careful picks it 40–60% of the time when offered

| Price/week | Imp. careful pick rate |
|---|---|
| $30 | 89% |
| $35 | 80% |
| $40 | 77% |
| $45 | 71% |
| $50 | 63% |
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
| `week5.urgent_commission.words` | 4000 | **7000** | - |
| `week5.illness.extra_care_hours` | 1.5 | **3** | - |
| `week5.illness.broken_night_hours` | 2 | **4** | - |
| `stress.short.busy_day_threshold` | 13 | **11** | - |
| `stress.short.busy_day_hour` | 1 | **2** | - |
| `stress.conversion.threshold` | 60 | 60 | 40 |
| `stress.conversion.share` | 0.25 | **0.5** | 0.5 |
| `stress.conversion.daily_cap` | 4 | **1** | - |
| `stress.short.sleep_recovery_full` | 0.3 | **0.15** | 0.4 |
| `stress.short.sleep_recovery_short` | 0.15 | **0.25** | 0.1 |
| `stress.long.runway_low` | 1 | **3** | 2 |
| `stress.long.runway_very_low` | 2 | **4** | 3 |
| `stress.long.rent_due` | 2 | **8** | 6 |
| `stress.long.her_crunch_day` | 1 | **3** | 4 |
| `stress.long.payment_arrives` | -2 | **-3** | -0.5 |
| `stress.long.book_milestone` | -8 | **-2** | -10 |
| `stress.long.her_good_week` | -3 | **-2** | -3 |
| `stress.long.calm_day` | -1 | -1 | -1 |
| `strain.tiers.0.tense_chance` | 0.25 | **0.15** | - |
| `strain.tiers.1.tense_chance` | 0.4 | **0.3** | - |
| `strain.tiers.0.pet_extra_hours` | 0.25 | 0.25 | - |
| `strain.tiers.1.pet_extra_hours` | 0.5 | **0.75** | - |
| `start.cash` | 1500 | 1500 | 1500 |
| `book.remaining_hours` | 62.5 | **57.5** | 62.5 |
| `effects.pool.cat_tool.price_per_week` | 55 | 55 | 55 |

## 2. Endings and money tiers

Tier shares of all runs; goal rates over all runs (a parents' run is measured up to its last day). "Most missed" counts runs that did not end with the parents. *Greedy-optimal is search-based and reads the run's future offers.

### With effects, story job declinable (main)

| Policy | Best | Good | Mixed | Hard | Parents | Good or better | Goal: pet | Goal: relationship | Goal: book | Goal: stress | Goal: finances | Most missed goal (share of all runs) | Book near-finished |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 7% | 4% | 55% | 34% | 0% | 11% | 38% | 28% | 45% | 86% | 98% | relationship (72%) | 32% |
| Ideal careful | 63% | 34% | 3% | 0% | 0% | 97% | 100% | 100% | 63% | 97% | 100% | book (36%) | 28% |
| Book-heavy | 53% | 0% | 44% | 0% | 3% | 53% | 100% | 100% | 100% | 76% | 57% | finances (40%) | 0% |
| Grinder | 0% | 0% | 0% | 100% | 0% | 0% | 0% | 0% | 0% | 2% | 99% | book (100%) | 0% |
| Careless | 0% | 0% | 0% | 47% | 53% | 0% | 0% | 0% | 0% | 2% | 10% | book (47%) | 0% |
| Greedy-optimal* | 0% | 0% | 0% | 99% | 1% | 0% | 0% | 0% | 0% | 2% | 99% | book (99%) | 0% |

Money tiers (with effects, story job declinable): good = no debt and end value ≥ $750; okay = no debt, less; poor = a loan or deferred rent still open on day 42.

| Policy | Money: good | Money: okay | Money: poor | Money: parents | Parents or poor | Loan taken | Loan after day 35 | Loan open on day 42 |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 98% | 1% | 1% | 0% | 1% | 1% | 1% | 1% |
| Ideal careful | 100% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| Book-heavy | 57% | 29% | 11% | 3% | 14% | 16% | 16% | 11% |
| Grinder | 99% | 0% | 0% | 0% | 1% | 1% | 1% | 0% |
| Careless | 10% | 18% | 19% | 53% | 72% | 75% | 70% | 19% |
| Greedy-optimal* | 99% | 0% | 0% | 1% | 1% | 2% | 1% | 0% |

### With effects, story job always taken

| Policy | Best | Good | Mixed | Hard | Parents | Good or better | Goal: pet | Goal: relationship | Goal: book | Goal: stress | Goal: finances | Most missed goal (share of all runs) | Book near-finished |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 6% | 4% | 53% | 37% | 0% | 11% | 37% | 27% | 40% | 86% | 99% | relationship (72%) | 32% |
| Ideal careful | 57% | 40% | 3% | 0% | 0% | 97% | 100% | 100% | 58% | 97% | 100% | book (42%) | 31% |
| Book-heavy | 55% | 0% | 41% | 0% | 3% | 55% | 100% | 100% | 100% | 77% | 59% | finances (38%) | 0% |
| Grinder | 0% | 0% | 0% | 100% | 0% | 0% | 0% | 0% | 0% | 2% | 99% | book (100%) | 0% |
| Careless | 0% | 0% | 0% | 48% | 52% | 0% | 0% | 0% | 0% | 3% | 10% | book (48%) | 0% |
| Greedy-optimal* | 0% | 0% | 0% | 100% | 0% | 0% | 0% | 0% | 0% | 5% | 99% | book (100%) | 0% |

Money tiers (with effects, story job always taken): good = no debt and end value ≥ $750; okay = no debt, less; poor = a loan or deferred rent still open on day 42.

| Policy | Money: good | Money: okay | Money: poor | Money: parents | Parents or poor | Loan taken | Loan after day 35 | Loan open on day 42 |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 99% | 1% | 0% | 0% | 1% | 1% | 1% | 0% |
| Ideal careful | 100% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| Book-heavy | 59% | 27% | 10% | 3% | 13% | 15% | 15% | 10% |
| Grinder | 99% | 0% | 0% | 0% | 1% | 1% | 1% | 0% |
| Careless | 10% | 18% | 20% | 52% | 72% | 75% | 71% | 20% |
| Greedy-optimal* | 99% | 0% | 0% | 0% | 1% | 1% | 1% | 0% |

## 3. Stress (two layers)

S = short-term, L = long-term, T = min(100, S + L), all at the end of the day before the night's sleep. "Peak T d29-35" = each run's highest T in the convergence week; the table shows the median over runs. "Conversion days" = days on which S above the threshold moved into L.

![Stress over time](charts/stress_over_time.png)

### Per policy (with effects, story job declinable)

| Policy | Average T | Peak T d29-35 (median) | L on day 42 (median) | L >= 40 on day 42 | Days T > 70 | Days at T = 100 (median) | Avg T d36-42 | Conversion days | Conversion-cap days | S moved into L | Illness days | Stress goal met |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 15.8 | 63 | 14 | 14% | 1.5 | 0 | 28 | 0.1 | 0.4 | 0.1 | 0.06 | 86% |
| Ideal careful | 11.3 | 56 | 1 | 3% | 0.6 | 0 | 15 | 0.1 | 0.5 | 0.1 | 0.02 | 97% |
| Book-heavy | 10.7 | 42 | 21 | 25% | 0.9 | 0 | 27 | 0.0 | 0.0 | 0.0 | 0.03 | 76% |
| Grinder | 66.4 | 100 | 56 | 85% | 17.4 | 11 | 92 | 10.9 | 15.5 | 10.5 | 1.80 | 2% |
| Careless | 30.4 | 89 | 98 | 98% | 8.2 | 1 | 87 | 0.1 | 0.1 | 0.1 | 0.56 | 2% |

### §7.6 stress targets: 7/11 met

| Policy | Target | Result | Met |
|---|---|---|---|
| Imperfect careful | Average T over the run 25-40 | 15.8 | **no** |
| Imperfect careful | Median peak T in days 29-35 55-75 | 63.2 | yes |
| Imperfect careful | Misses the stress goal in 10-15% of runs | 14.1% | yes |
| Imperfect careful | S above 30 on >= 3 days of week 5 in >= 60% of runs | 60.7% | yes |
| Ideal careful | Average T 15-35 | 11.3 | **no** |
| Ideal careful | Meets the stress goal in >= 90% of runs | 96.9% | yes |
| Book-heavy | Average T 20-40 | 10.7 | **no** |
| Grinder | Average T 60-85 | 66.4 | yes |
| Grinder | L >= 40 on day 42 in >= 80% of runs | 85.1% | yes |
| Grinder | Fails the stress goal in >= 80% of runs | 98.0% | yes |
| Grinder | Median days at T = 100 <= 5 (no plateau) | 11 days | **no** |

### What moves L: events per run

Situation drivers (runway, rent due, crunch, loan open, pet deficit, sustained S, calm days) are not events and are not in this table.

| L event (sum per run, mean) | Imperfect careful | Ideal careful | Book-heavy | Grinder | Careless |
|---|---|---|---|---|---|
| book_milestone | -4.7 | -5.3 | -6.0 | +0.0 | -0.2 |
| brunch | +0.0 | +0.0 | +0.0 | +0.0 | -0.4 |
| her_deadline_missed | +1.2 | +0.0 | +0.0 | +0.0 | +2.6 |
| her_good_week | -7.8 | -10.2 | -11.9 | -1.1 | -2.7 |
| her_week_missed | +12.5 | +5.5 | +0.2 | +32.8 | +25.1 |
| loan_repaid | -0.1 | -0.0 | -0.2 | -0.0 | -0.5 |
| payment | -54.0 | -55.0 | -46.4 | -72.3 | -41.8 |
| payment_late | +8.1 | +8.4 | +6.6 | +11.7 | +5.9 |
| pe_switch | +5.0 | +5.0 | +5.0 | +5.0 | +5.0 |
| pet_bill_paid | -4.0 | -4.0 | -4.0 | -4.0 | -4.0 |
| pet_event_start | +8.0 | +8.0 | +8.0 | +8.0 | +8.0 |
| rent_paid | -5.0 | -5.0 | -5.0 | -5.0 | -5.0 |
| skip | -6.3 | -6.9 | -8.9 | -16.0 | +0.0 |
| tense_evening | +0.1 | +0.0 | +0.1 | +0.9 | +0.6 |
| urgent_declined | +2.0 | +1.9 | +4.0 | +1.8 | +1.2 |

### New S events (v0.5): sum per run

Borrowing's +10 S is applied directly and not listed.

| S event (sum per run, mean) | Imperfect careful | Ideal careful | Book-heavy | Grinder | Careless |
|---|---|---|---|---|---|
| payment_late | +8.1 | +8.4 | +6.6 | +11.7 | +5.9 |
| pet_ill | +6.0 | +6.0 | +6.0 | +6.0 | +6.0 |
| tense_evening | +0.4 | +0.1 | +0.4 | +2.7 | +1.7 |

## 4. Week 5: the convergence week

### The fixed events: met / refused / missed (share of all runs)

The urgent commission is "met" when it is delivered by the end of day 32 and "missed" when it is late or never delivered. The illness care is "missed" if any day of 30–33 is a pet-care deficit day. Her deadline evening is "missed" when he spends less than 2 h with her that evening. A run that ended with the parents before the event counts in none of the three.

| Policy | Client C's urgent commission (met / refused / missed) | The creature's illness care (days 30-33) (met / refused / missed) | Her deadline evening (day 32) (met / refused / missed) |
|---|---|---|---|
| Imperfect careful | 38% / 49% / 13% | 44% / 0% / 56% | 70% / 0% / 30% |
| Ideal careful | 41% / 47% / 11% | 100% / 0% / 0% | 100% / 0% / 0% |
| Book-heavy | 0% / 100% / 0% | 100% / 0% / 0% | 100% / 0% / 0% |
| Grinder | 16% / 46% / 38% | 12% / 0% / 88% | 100% / 0% / 0% |
| Careless | 0% / 30% / 70% | 16% / 0% / 84% | 35% / 0% / 65% |
| Greedy-optimal* | 62% / 22% / 16% | 0% / 0% / 100% | 0% / 0% / 100% |

### Declinable vs. always taken (client C's urgent commission)

| Policy | Accepts it (declinable) | Best | Good or better | Parents' ending | Stress goal met | Peak T d29-35 (median) |
|---|---|---|---|---|---|---|
| Imperfect careful | 51% | 7% → 4% | 11% → 9% | 0% → 0% | 86% → 81% | 63 → 77 |
| Ideal careful | 53% | 63% → 42% | 97% → 95% | 0% → 0% | 97% → 96% | 56 → 69 |
| Book-heavy | 0% | 53% → 67% | 53% → 67% | 3% → 2% | 76% → 78% | 42 → 51 |
| Grinder | 54% | 0% → 0% | 0% → 0% | 0% → 0% | 2% → 2% | 100 → 100 |
| Careless | 70% | 0% → 0% | 0% → 0% | 53% → 53% | 2% → 3% | 89 → 91 |
| Greedy-optimal* | 78% | 0% → 0% | 0% → 0% | 1% → 1% | 2% → 3% | 100 → 100 |

### Short-term stress S on each day of week 5 (median / 90th percentile)

End of day, before the night's sleep. Target (§7.6): imperfect careful has S above 30 on at least 3 days of week 5 in ≥ 60% of runs (last column).

| Policy | d29 | d30 | d31 | d32 | d33 | d34 | d35 | S > 30 on >= 3 days |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 3 / 8 | 36 / 47 | 40 / 58 | 39 / 58 | 28 / 55 | 3 / 37 | 0 / 26 | 61% |
| Ideal careful | 2 / 8 | 36 / 47 | 40 / 59 | 39 / 58 | 29 / 56 | 3 / 35 | 0 / 24 | 62% |
| Book-heavy | 0 / 0 | 23 / 29 | 10 / 18 | 1 / 11 | 0 / 3 | 0 / 0 | 0 / 0 | 0% |
| Grinder | 38 / 56 | 76 / 90 | 88 / 99 | 89 / 99 | 88 / 99 | 73 / 86 | 60 / 73 | 100% |
| Careless | 1 / 12 | 34 / 46 | 35 / 52 | 32 / 49 | 26 / 42 | 12 / 28 | 4 / 21 | 51% |
| Greedy-optimal* | 13 / 47 | 49 / 79 | 46 / 83 | 44 / 89 | 42 / 90 | 34 / 73 | 25 / 60 | 86% |

### Strain on her and the creature (§7.7), per run

"Weeks lost to tense evenings" = relationship weeks that would have been met if tense evenings had counted in full. "Busy days" = days with planned obligations over the busy-day threshold.

| Policy | Tense evenings | ...per week (wk1-6) | Weeks lost to tense evenings | Unsettled-creature days | Busy days | Relationship weeks missed |
|---|---|---|---|---|---|---|
| Imperfect careful | 0.13 | 0.00 / 0.00 / 0.00 / 0.00 / 0.07 / 0.06 | 0.02 | 1.6 | 12.2 | 2.09 |
| Ideal careful | 0.04 | 0.00 / 0.00 / 0.00 / 0.00 / 0.03 / 0.01 | 0.00 | 0.5 | 15.7 | 0.92 |
| Book-heavy | 0.12 | 0.00 / 0.00 / 0.00 / 0.00 / 0.03 / 0.10 | 0.03 | 1.2 | 7.4 | 0.04 |
| Grinder | 0.89 | 0.00 / 0.02 / 0.04 / 0.04 / 0.45 / 0.34 | 0.02 | 16.1 | 30.0 | 5.46 |
| Careless | 0.56 | 0.00 / 0.00 / 0.00 / 0.00 / 0.14 / 0.42 | 0.08 | 8.4 | 2.5 | 4.19 |
| Greedy-optimal* | 0.00 | 0.00 / 0.00 / 0.00 / 0.00 / 0.00 / 0.00 | 0.00 | 14.9 | 7.4 | 5.99 |

## 5. Money, stress, time: summary per policy

Means or shares over runs unless marked median. "End value" = cash + 0.9 × receivables − debts.

### With effects, story job declinable (main)

| Policy | Parents' ending (day, median) | via loan / floor | Crisis | Loan taken (repaid on time) | Lowest cash (median) | Low in d28-35 | End value median (p10 / p90) | Money good / okay / poor | Average T | Rel. weeks missed | Pet deficit days (weighted) | Book milestones | Book hours | Effects held | Paid hours | Jobs done | Jobs late | Story job taken |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 0% (40) | 0% / 0% | 27% | 1% (39%) | 360 | 66% | 2,502 (1,664 / 3,309) | 98% / 1% / 1% | 16 | 2.1 | 6.0 | 2.37 | 52 | 9.0 | 198 | 18.1 | 0.3 | 91% |
| Ideal careful | 0% (41) | 0% / 0% | 17% | 0% (40%) | 488 | 59% | 2,703 (1,977 / 3,513) | 100% / 0% / 0% | 11 | 0.9 | 0.0 | 2.63 | 55 | 9.1 | 191 | 18.5 | 0.2 | 92% |
| Book-heavy | 3% (41) | 0% / 3% | 73% | 16% (13%) | -200 | 93% | 844 (207 / 1,453) | 57% / 29% / 11% | 11 | 0.0 | 0.0 | 3.00 | 58 | 9.1 | 124 | 15.3 | 0.1 | 93% |
| Grinder | 0% (41) | 0% / 0% | 5% | 1% (27%) | 481 | 11% | 3,927 (2,467 / 5,082) | 99% / 0% / 0% | 66 | 5.5 | 18.5 | 0.00 | 0 | 7.3 | 348 | 23.6 | 1.4 | 96% |
| Careless | 53% (38) | 0% / 53% | 87% | 75% (7%) | -523 | 45% | -253 (-882 / 787) | 10% / 18% / 19% | 30 | 4.2 | 18.8 | 0.12 | 16 | 7.6 | 156 | 12.5 | 7.4 | 69% |
| Greedy-optimal* | 1% (38) | 0% / 1% | 11% | 2% (59%) | 407 | 19% | 3,711 (2,316 / 4,890) | 99% / 0% / 0% | 53 | 6.0 | 46.0 | 0.00 | 0 | 7.3 | 305 | 22.9 | 1.2 | 52% |

### With effects, story job always taken

| Policy | Parents' ending (day, median) | via loan / floor | Crisis | Loan taken (repaid on time) | Lowest cash (median) | Low in d28-35 | End value median (p10 / p90) | Money good / okay / poor | Average T | Rel. weeks missed | Pet deficit days (weighted) | Book milestones | Book hours | Effects held | Paid hours | Jobs done | Jobs late | Story job taken |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 0% (41) | 0% / 0% | 27% | 1% (41%) | 355 | 69% | 2,514 (1,681 / 3,334) | 99% / 1% / 0% | 16 | 2.1 | 6.1 | 2.31 | 51 | 8.9 | 200 | 18.1 | 0.4 | 100% |
| Ideal careful | 0% (42) | 0% / 0% | 17% | 0% (44%) | 485 | 61% | 2,728 (1,992 / 3,537) | 100% / 0% / 0% | 12 | 0.9 | 0.0 | 2.56 | 55 | 9.1 | 192 | 18.4 | 0.2 | 100% |
| Book-heavy | 3% (41) | 0% / 3% | 73% | 15% (12%) | -204 | 97% | 871 (230 / 1,493) | 59% / 27% / 10% | 11 | 0.0 | 0.0 | 3.00 | 58 | 9.1 | 125 | 15.2 | 0.1 | 100% |
| Grinder | 0% (41) | 0% / 0% | 5% | 1% (27%) | 480 | 12% | 3,893 (2,401 / 5,055) | 99% / 0% / 0% | 67 | 5.5 | 18.5 | 0.00 | 0 | 7.3 | 348 | 23.4 | 1.5 | 100% |
| Careless | 52% (38) | 0% / 52% | 88% | 75% (6%) | -525 | 51% | -249 (-841 / 784) | 10% / 18% / 20% | 31 | 4.2 | 18.8 | 0.12 | 16 | 7.6 | 156 | 12.2 | 7.4 | 100% |
| Greedy-optimal* | 0% (38) | 0% / 0% | 11% | 1% (52%) | 406 | 20% | 4,091 (2,603 / 5,452) | 99% / 0% / 0% | 50 | 6.0 | 46.0 | 0.00 | 0 | 7.2 | 310 | 23.4 | 1.0 | 100% |

### No effects (control), story job declinable

| Policy | Parents' ending (day, median) | via loan / floor | Crisis | Loan taken (repaid on time) | Lowest cash (median) | Low in d28-35 | End value median (p10 / p90) | Money good / okay / poor | Average T | Rel. weeks missed | Pet deficit days (weighted) | Book milestones | Book hours | Effects held | Paid hours | Jobs done | Jobs late | Story job taken |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 0% (40) | 0% / 0% | 34% | 4% (28%) | 245 | 76% | 1,929 (1,135 / 2,696) | 94% / 3% / 2% | 19 | 2.2 | 5.3 | 2.05 | 48 | 0.0 | 203 | 16.0 | 0.9 | 88% |
| Ideal careful | 0% (40) | 0% / 0% | 23% | 2% (29%) | 412 | 74% | 2,168 (1,499 / 2,860) | 98% / 0% / 1% | 14 | 1.0 | 0.0 | 2.40 | 53 | 0.0 | 194 | 16.3 | 0.7 | 89% |
| Book-heavy | 6% (41) | 0% / 6% | 79% | 27% (12%) | -251 | 92% | 676 (20 / 1,243) | 41% / 35% / 18% | 15 | 0.1 | 0.0 | 3.00 | 59 | 0.0 | 125 | 14.0 | 0.6 | 93% |
| Grinder | 0% (-) | 0% / 0% | 2% | 0% (-) | 825 | 22% | 3,142 (2,223 / 4,010) | 100% / 0% / 0% | 62 | 5.3 | 18.5 | 0.00 | 0 | 0.0 | 356 | 19.5 | 2.2 | 93% |
| Careless | 55% (39) | 0% / 55% | 93% | 81% (6%) | -486 | 43% | -273 (-730 / 489) | 4% / 20% / 21% | 31 | 4.2 | 17.8 | 0.08 | 16 | 0.0 | 156 | 12.0 | 7.1 | 69% |
| Greedy-optimal* | 0% (40) | 0% / 0% | 7% | 1% (37%) | 748 | 23% | 3,522 (2,388 / 4,602) | 99% / 0% / 0% | 46 | 6.0 | 46.0 | 0.00 | 0 | 0.0 | 329 | 21.2 | 1.5 | 50% |

### No effects (control), story job always taken

| Policy | Parents' ending (day, median) | via loan / floor | Crisis | Loan taken (repaid on time) | Lowest cash (median) | Low in d28-35 | End value median (p10 / p90) | Money good / okay / poor | Average T | Rel. weeks missed | Pet deficit days (weighted) | Book milestones | Book hours | Effects held | Paid hours | Jobs done | Jobs late | Story job taken |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 0% (42) | 0% / 0% | 34% | 4% (21%) | 251 | 81% | 1,964 (1,149 / 2,718) | 95% / 3% / 2% | 19 | 2.2 | 5.4 | 1.95 | 46 | 0.0 | 206 | 15.9 | 1.0 | 100% |
| Ideal careful | 0% (41) | 0% / 0% | 23% | 2% (27%) | 430 | 78% | 2,211 (1,528 / 2,916) | 98% / 0% / 1% | 14 | 0.9 | 0.0 | 2.29 | 51 | 0.0 | 197 | 16.3 | 0.8 | 100% |
| Book-heavy | 5% (41) | 0% / 5% | 78% | 26% (11%) | -253 | 96% | 702 (42 / 1,308) | 44% / 33% / 17% | 14 | 0.1 | 0.0 | 3.00 | 59 | 0.0 | 127 | 13.9 | 0.7 | 100% |
| Grinder | 0% (-) | 0% / 0% | 3% | 0% (-) | 823 | 23% | 3,119 (2,199 / 3,991) | 100% / 0% / 0% | 63 | 5.3 | 18.5 | 0.00 | 0 | 0.0 | 356 | 19.4 | 2.2 | 100% |
| Careless | 54% (39) | 0% / 53% | 93% | 80% (6%) | -475 | 50% | -262 (-710 / 497) | 3% / 20% / 23% | 31 | 4.2 | 17.9 | 0.08 | 16 | 0.0 | 157 | 11.8 | 7.1 | 100% |
| Greedy-optimal* | 0% (41) | 0% / 0% | 7% | 0% (22%) | 740 | 28% | 3,661 (2,545 / 4,666) | 100% / 0% / 0% | 46 | 6.0 | 46.0 | 0.00 | 0 | 0.0 | 337 | 21.3 | 2.2 | 100% |

### With effects, story job declinable, client C's urgent commission always taken (main policy table)

| Policy | Best | Good | Mixed | Hard | Parents | Good or better | Goal: pet | Goal: relationship | Goal: book | Goal: stress | Goal: finances | Most missed goal (share of all runs) | Book near-finished |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 4% | 6% | 44% | 47% | 0% | 9% | 33% | 26% | 25% | 81% | 98% | book (74%) | 39% |
| Ideal careful | 42% | 53% | 4% | 0% | 0% | 95% | 100% | 100% | 43% | 96% | 100% | book (57%) | 42% |
| Book-heavy | 67% | 0% | 30% | 0% | 2% | 67% | 100% | 99% | 100% | 78% | 74% | finances (24%) | 0% |
| Grinder | 0% | 0% | 0% | 100% | 0% | 0% | 0% | 0% | 0% | 2% | 99% | book (100%) | 0% |
| Careless | 0% | 0% | 0% | 47% | 53% | 0% | 0% | 0% | 0% | 3% | 11% | book (47%) | 0% |
| Greedy-optimal* | 0% | 0% | 0% | 99% | 1% | 0% | 0% | 0% | 0% | 3% | 99% | book (99%) | 0% |

| Policy | Money: good | Money: okay | Money: poor | Money: parents | Parents or poor | Loan taken | Loan after day 35 | Loan open on day 42 |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 98% | 0% | 1% | 0% | 1% | 2% | 2% | 1% |
| Ideal careful | 100% | 0% | 0% | 0% | 0% | 1% | 1% | 0% |
| Book-heavy | 74% | 12% | 12% | 2% | 14% | 16% | 16% | 12% |
| Grinder | 99% | 0% | 0% | 0% | 0% | 1% | 1% | 0% |
| Careless | 11% | 18% | 18% | 53% | 71% | 75% | 69% | 18% |
| Greedy-optimal* | 99% | 0% | 0% | 1% | 1% | 2% | 1% | 0% |

### Feedback: the longest gap without a job payment (with effects)

v0.5 measure (§10.4): per run, the longest gap in days between job payments (the day-1 job and deposits included, pre-move invoices excluded), counting from day 1 and up to day 42. Target: imperfect careful ≤ 10 days in ≥ 80% of runs; the others are reported. Round 3's weekly measure is kept on the right for comparison.

| Policy | Median days delivery→payment | Longest gap (median) | Longest gap (p90) | Gap ≤ 10 days | Job payments wk1 | wk2 | wk3 | wk4 | wk5 | wk6 | Job payment every week (round-3 measure) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 7 | 8 | 12 | 82% | 1.8 | 2.3 | 2.3 | 2.6 | 3.7 | 3.0 | 75% |
| Ideal careful | 7 | 8 | 12 | 82% | 1.9 | 2.3 | 2.4 | 2.7 | 3.7 | 3.1 | 74% |
| Book-heavy | 6 | 9 | 15 | 65% | 1.6 | 1.5 | 1.5 | 2.1 | 3.7 | 3.3 | 57% |
| Grinder | 7 | 6 | 9 | 96% | 2.2 | 3.8 | 4.2 | 4.0 | 4.4 | 2.5 | 86% |
| Careless | 7 | 9 | 13 | 74% | 1.5 | 1.9 | 2.5 | 2.3 | 2.4 | 1.9 | 59% |
| Imperfect careful (story forced) | 7 | 8 | 12 | 81% | 1.8 | 2.3 | 2.3 | 2.6 | 3.8 | 3.0 | 74% |
| Ideal careful (story forced) | 7 | 8 | 12 | 81% | 1.9 | 2.3 | 2.3 | 2.6 | 3.7 | 3.1 | 73% |
| Book-heavy (story forced) | 6 | 9 | 15 | 64% | 1.6 | 1.4 | 1.5 | 2.1 | 3.8 | 3.3 | 56% |
| Grinder (story forced) | 7 | 6 | 9 | 95% | 2.2 | 3.8 | 4.2 | 4.0 | 4.4 | 2.5 | 86% |
| Careless (story forced) | 7 | 9 | 13 | 73% | 1.5 | 1.9 | 2.5 | 2.2 | 2.4 | 1.9 | 59% |

## 6. Acceptance targets (§10.5)

Main variant (with effects, story job declinable): **31 of 41 met.** The right-hand columns repeat the check with the story job always taken.

| Policy | Target | Result (declinable) | Met | Result (always taken) | Met |
|---|---|---|---|---|---|
| Imperfect careful | Finishes book ~40-50% | 44.7% | yes | 40.1% | yes |
| Imperfect careful | Best ~35-45% | 7.1% | **no** | 6.5% | **no** |
| Imperfect careful | Good or better ~70-80% | 10.9% | **no** | 10.6% | **no** |
| Imperfect careful | Parents' ending <= 8% | 0.3% | yes | 0.1% | yes |
| Ideal careful | Parents' ending <= 2% | 0.1% | yes | 0.1% | yes |
| Book-heavy | Finishes book >= 95% | 100.0% | yes | 100.0% | yes |
| Book-heavy | Best ~45-55% | 52.6% | yes | 55.2% | **no** |
| Book-heavy | Good or better = best (good ending <= 2%) | 0.0% | yes | 0.0% | yes |
| Book-heavy | Parents' ending or poor finances 15-30% | 14.1% | **no** | 13.2% | **no** |
| Grinder | Finishes book ~0% (<= 2%) | 0.0% | yes | 0.0% | yes |
| Grinder | Best 0% | 0.0% | yes | 0.0% | yes |
| Grinder | Good or better <= 10% | 0.0% | yes | 0.0% | yes |
| Grinder | Parents' ending <= 5% | 0.1% | yes | 0.1% | yes |
| Careless | Finishes book ~0-5% | 0.0% | yes | 0.0% | yes |
| Careless | Best ~0% (<= 2%) | 0.0% | yes | 0.0% | yes |
| Careless | Good or better <= 10% | 0.0% | yes | 0.0% | yes |
| Careless | Parents' ending or poor finances >= 60% | 71.6% | yes | 71.5% | yes |
| Greedy-optimal* | Best 0% | 0.0% | yes | 0.0% | yes |
| Greedy-optimal* | Good or better 0% | 0.0% | yes | 0.0% | yes |
| Imperfect careful | Average T over the run 25-40 | 15.8 | **no** | 16.1 | **no** |
| Imperfect careful | Median peak T in days 29-35 55-75 | 63.2 | yes | 63.7 | yes |
| Imperfect careful | Misses the stress goal in 10-15% of runs | 14.1% | yes | 13.8% | yes |
| Imperfect careful | S above 30 on >= 3 days of week 5 in >= 60% of runs | 60.7% | yes | 61.9% | yes |
| Ideal careful | Average T 15-35 | 11.3 | **no** | 11.5 | **no** |
| Ideal careful | Meets the stress goal in >= 90% of runs | 96.9% | yes | 96.8% | yes |
| Book-heavy | Average T 20-40 | 10.7 | **no** | 10.6 | **no** |
| Grinder | Average T 60-85 | 66.4 | yes | 66.8 | yes |
| Grinder | L >= 40 on day 42 in >= 80% of runs | 85.1% | yes | 85.5% | yes |
| Grinder | Fails the stress goal in >= 80% of runs | 98.0% | yes | 98.1% | yes |
| Grinder | Median days at T = 100 <= 5 (no plateau) | 11 days | **no** | 11 days | **no** |
| Imperfect careful | Lowest cash in days 28-35 in >= 60% of runs | 66.2% | yes | 69.4% | yes |
| Imperfect careful | Holds 7-9 effects at the end | 9.0 | yes | 8.9 | yes |
| Effects | No single offered effect in > 70% of top-decile runs (any policy) | highest: deposit_terms for careless, 73% | **no** | highest: deposit_terms for careless, 76% | **no** |
| Imperfect careful | CAT tool picked 40-60% of the time when offered | 44% | yes | 45% | yes |
| Effects | No dead effects | nap_habit, sunday_brunch | **no** | nap_habit, night_owl, sunday_brunch | **no** |
| Effects | Every shop item bought by a value-based policy in >= 10% of runs | standing_desk below 10% | **no** | standing_desk below 10% | **no** |
| Imperfect careful | Effect boost: average +5-12% | +9.3% | yes | +9.2% | yes |
| Imperfect careful | Effect boost: last 5 workdays +10-20% | +10.7% | yes | +10.7% | yes |
| Imperfect careful | Feedback: longest gap without a job payment <= 10 days in >= 80% of runs | 82% | yes | 81% | yes |
| Imperfect careful | Story job accepted in >= 70% of runs (declinable) | 91% | yes | 100% | yes |
| Imperfect careful | Accepts client C's urgent commission in 50-80% of runs | 51% | yes | 51% | yes |

## 7. Cash charts

![Cash over time](charts/cash_over_time.png)

![Day of lowest cash](charts/lowest_cash_day.png)

## 8. Effects

### Offers by source, skips and effects held (per run, mean)

| Policy | Weekly | Work milestone | Book milestone | Shop buys | Skip rate | Skip rate: weekly / work / book | Held at end | Effect boost avg / last 5 workdays |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 5.0 | 1.04 | 2.37 | 1.83 | 15% | 11% / 18% / 22% | 9.0 | +9.3% / +10.7% |
| Ideal careful | 5.0 | 1.06 | 2.63 | 1.82 | 16% | 11% / 19% / 23% | 9.1 | +9.6% / +10.8% |
| Book-heavy | 5.0 | 0.90 | 3.00 | 2.00 | 20% | 21% / 50% / 9% | 9.1 | +2.0% / +0.5% |
| Grinder | 5.0 | 1.51 | 0.00 | 4.00 | 49% | 48% / 53% / - | 7.3 | +15.4% / +18.6% |
| Careless | 5.0 | 0.62 | 0.12 | 1.91 | 0% | 0% / 0% / 0% | 7.6 | +4.5% / +8.4% |
| Greedy-optimal* | 5.0 | 1.42 | 0.00 | 3.00 | 33% | 32% / 39% / - | 7.3 | +15.2% / +20.9% |

Targets: imperfect careful holds 7–9 (§8.1); its boost is +5–12% on average and +10–20% in the last 5 workdays (§8.2). "Effect boost" = the effects' multiplier on pay per paid hour (efficiency × throughput × rate effects), averaged over the hours worked. Careless never skips (it picks at random).

### Offered effects: pick rate when offered, and share of runs holding each

Left block: pick rate when the effect is one of the three offered. Right block: share of all runs holding it at the end / share of top-decile runs (by end value) that picked it from an offer.

| Effect | Category | pick: Imperfect careful | pick: Ideal careful | pick: Book-heavy | pick: Grinder | pick: Careless | pick: Greedy-optimal* | held all / top10: Imperfect careful | held all / top10: Ideal careful | held all / top10: Book-heavy | held all / top10: Grinder | held all / top10: Careless | held all / top10: Greedy-optimal* |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| deep_focus | efficiency 📖 | 29% | 27% | 45% | 38% | 33% | 58% | 21% / 24% | 19% / 23% | 31% / 30% | 20% / 22% | 16% / 13% | 29% / 30% |
| context_switcher | efficiency | 47% | 50% | 25% | 55% | 35% | 15% | 30% / 24% | 33% / 30% | 19% / 24% | 27% / 27% | 16% / 15% | 8% / 10% |
| morning_person | efficiency | 74% | 74% | 34% | 77% | 33% | 57% | 43% / 54% | 45% / 50% | 24% / 28% | 37% / 42% | 16% / 17% | 29% / 36% |
| night_owl | efficiency | 0% | 0% | 0% | 0% | 31% | 14% | 0% / 0% | 0% / 0% | 0% / 0% | 0% / 0% | 15% / 11% | 8% / 2% |
| pomodoro | efficiency | 91% | 92% | 45% | 0% | 32% | 0% | 53% / 54% | 53% / 53% | 32% / 32% | 0% / 0% | 15% / 14% | 0% / 0% |
| sunday_planning | efficiency | 40% | 40% | 12% | 77% | 33% | 66% | 25% / 24% | 26% / 28% | 9% / 10% | 37% / 46% | 16% / 22% | 33% / 37% |
| cat_tool | throughput | 44% | 45% | 0% | 96% | 35% | 93% | 30% / 26% | 31% / 28% | 0% / 0% | 44% / 53% | 17% / 14% | 42% / 42% |
| termbase | throughput | 3% | 3% | 1% | 38% | 33% | 37% | 2% / 2% | 2% / 2% | 0% / 2% | 19% / 12% | 15% / 10% | 18% / 14% |
| pe_veteran | throughput 📖 | 4% | 4% | 0% | 30% | 34% | 31% | 3% / 3% | 3% / 2% | 0% / 0% | 16% / 10% | 17% / 10% | 17% / 12% |
| direct_network | rate | 14% | 17% | 27% | 31% | 32% | 60% | 14% / 4% | 17% / 4% | 27% / 11% | 20% / 14% | 19% / 22% | 37% / 32% |
| specialist_niche | rate | 83% | 83% | 44% | 91% | 33% | 88% | 60% / 64% | 62% / 70% | 38% / 42% | 52% / 52% | 21% / 24% | 49% / 48% |
| rush_specialist | rate | 14% | 16% | 12% | 80% | 34% | 81% | 14% / 5% | 17% / 5% | 13% / 6% | 46% / 46% | 21% / 21% | 47% / 54% |
| loyal_client | rate | 10% | 11% | 21% | 18% | 33% | 32% | 10% / 5% | 12% / 4% | 21% / 10% | 13% / 8% | 20% / 14% | 21% / 12% |
| fast_invoicer | cash_flow | 31% | 27% | 54% | 0% | 33% | 0% | 28% / 13% | 25% / 11% | 51% / 44% | 0% / 0% | 20% / 16% | 0% / 0% |
| invoice_reminders | cash_flow | 15% | 13% | 18% | 0% | 32% | 0% | 15% / 8% | 13% / 7% | 18% / 13% | 0% / 0% | 20% / 20% | 0% / 0% |
| deposit_terms | cash_flow | 28% | 23% | 50% | 0% | 35% | 0% | 24% / 10% | 21% / 10% | 42% / 36% | 0% / 0% | 20% / 73% | 0% / 0% |
| side_class | cash_flow | 80% | 81% | 29% | 0% | 33% | 83% | 59% / 63% | 60% / 66% | 27% / 34% | 0% / 0% | 20% / 24% | 47% / 44% |
| frugal_cooking | cash_flow | 71% | 71% | 57% | 0% | 32% | 69% | 52% / 52% | 54% / 50% | 47% / 54% | 0% / 0% | 20% / 30% | 42% / 45% |
| morning_pages | stress | 40% | 38% | 83% | 0% | 33% | 0% | 35% / 38% | 34% / 32% | 61% / 64% | 0% / 0% | 19% / 19% | 0% / 0% |
| nap_habit | stress | 0% | 0% | 0% | 0% | 33% | 0% | 0% / 0% | 0% / 0% | 0% / 0% | 0% / 0% | 21% / 18% | 0% / 0% |
| boundaries | stress | 0% | 0% | 89% | 0% | 32% | 0% | 0% / 0% | 0% / 0% | 66% / 64% | 0% / 0% | 20% / 22% | 0% / 0% |
| shared_calendar | her | 12% | 13% | 0% | 0% | 35% | 0% | 12% / 10% | 14% / 11% | 0% / 0% | 0% / 0% | 22% / 16% | 0% / 0% |
| sunday_brunch | her | 0% | 0% | 0% | 0% | 34% | 0% | 0% / 0% | 0% / 0% | 0% / 0% | 0% / 0% | 21% / 18% | 0% / 0% |
| quiet_company | her 📖 | 15% | 15% | 0% | 0% | 35% | 0% | 15% / 11% | 15% / 14% | 0% / 0% | 0% / 0% | 21% / 19% | 0% / 0% |
| evening_walks | her | 19% | 19% | 7% | 0% | 33% | 0% | 17% / 19% | 18% / 20% | 7% / 6% | 0% / 0% | 20% / 18% | 0% / 0% |
| walk_routine | pet | 64% | 65% | 84% | 0% | 36% | 0% | 47% / 41% | 50% / 47% | 63% / 58% | 0% / 0% | 21% / 20% | 0% / 0% |
| reading_aloud | pet 📖 | 58% | 56% | 36% | 0% | 32% | 0% | 47% / 47% | 47% / 50% | 31% / 28% | 0% / 0% | 20% / 23% | 0% / 0% |
| neighbor_sitter | pet | 15% | 15% | 16% | 0% | 33% | 0% | 14% / 14% | 15% / 13% | 16% / 15% | 0% / 0% | 21% / 22% | 0% / 0% |
| margin_notes | book 📖 | 3% | 3% | 29% | 0% | 33% | 0% | 3% / 2% | 3% / 2% | 25% / 26% | 0% / 0% | 21% / 16% | 0% / 0% |
| writing_group | book 📖 | 51% | 50% | 56% | 0% | 35% | 0% | 42% / 40% | 42% / 35% | 42% / 40% | 0% / 0% | 21% / 20% | 0% / 0% |

### Shop items: share of runs that bought each

Value-based policies buy when the item's estimated value exceeds its price (§8.5), keeping a cash reserve. Careless buys at random.

| Item | Category | Price | Imperfect careful | Ideal careful | Book-heavy | Grinder | Careless | Greedy-optimal* |
|---|---|---|---|---|---|---|---|---|
| coworking | efficiency | $0 + $60/wk | 0% | 0% | 0% | 100% | 33% | 100% |
| headphones | efficiency | $120 | 100% | 100% | 100% | 100% | 31% | 100% |
| second_monitor | throughput | $180 | 83% | 82% | 0% | 100% | 31% | 100% |
| standing_desk | stress | $150 | 0% | 0% | 0% | 0% | 33% | 0% |
| puppy_class | pet | $60 | 0% | 0% | 100% | 0% | 32% | 0% |
| sturdy_toys | pet | $40 | 0% | 0% | 0% | 100% | 31% | 0% |

**Dead effects** (held by no run of any policy, or picked < 10% of the time when offered by every value-based policy): nap_habit, sunday_brunch.

**Shop items no value-based policy buys in ≥ 10% of runs:** standing_desk.

### Synergies: share of runs holding both effects

| Policy | quiet_house | first_audience | steady_hands |
|---|---|---|---|
| Imperfect careful | 21% | 21% | 0% |
| Ideal careful | 19% | 23% | 0% |
| Book-heavy | 31% | 18% | 0% |
| Grinder | 20% | 0% | 2% |
| Careless | 5% | 3% | 3% |
| Greedy-optimal* | 29% | 0% | 4% |

### Cap hits: share of runs where a category's summed bonus went over its cap at least once

| Policy | efficiency (cap +40%) | throughput (cap +15%) | rate (cap +25%) | stress_relief (cap +30%) | book (cap +20%) |
|---|---|---|---|---|---|
| Imperfect careful | 0% | 1% | 0% | 61% | 0% |
| Ideal careful | 0% | 1% | 0% | 61% | 0% |
| Book-heavy | 0% | 0% | 0% | 74% | 1% |
| Grinder | 0% | 9% | 0% | 0% | 0% |
| Careless | 0% | 4% | 0% | 34% | 0% |
| Greedy-optimal* | 0% | 8% | 0% | 0% | 0% |

### Combos over-represented in the top decile (lift = share in top 10% / share overall)

| Policy | Top combos |
|---|---|
| Imperfect careful | deep_focus+morning_person (×1.67), evening_walks+morning_person (×1.55), morning_pages+morning_person (×1.49) |
| Ideal careful | evening_walks+morning_person (×1.61), context_switcher+sunday_planning (×1.54), deep_focus+morning_person (×1.40) |
| Book-heavy | context_switcher+side_class (×1.63), context_switcher+morning_pages (×1.60), context_switcher+specialist_niche (×1.57) |
| Grinder | cat_tool+morning_person (×1.53), cat_tool+sunday_planning (×1.50), morning_person+sunday_planning (×1.46) |
| Careless | deposit_terms+sturdy_toys (×4.08), deposit_terms+puppy_class (×3.62), deposit_terms+second_monitor (×3.59) |
| Greedy-optimal* | morning_person+rush_specialist (×1.67), deep_focus+morning_person (×1.41), frugal_cooking+rush_specialist (×1.41) |

## 9. Regular clients, the story job and imperfect careful's slips

Jobs accepted per run from each regular client (B includes the day-1 job; A includes the story job).

| Policy | Client A jobs | Client B jobs | Client C jobs | Story job taken | Story job declined |
|---|---|---|---|---|---|
| Imperfect careful | 3.2 | 3.8 | 1.2 | 91% | 9% |
| Ideal careful | 3.1 | 4.1 | 1.2 | 92% | 8% |
| Book-heavy | 2.7 | 3.9 | 0.4 | 93% | 7% |
| Grinder | 4.1 | 3.9 | 1.9 | 96% | 4% |
| Careless | 3.4 | 3.6 | 2.1 | 69% | 31% |
| Greedy-optimal* | 3.1 | 5.8 | 2.7 | 52% | 48% |
| Imperfect careful (story forced) | 3.4 | 3.8 | 1.2 | 100% | 0% |
| Ideal careful (story forced) | 3.2 | 4.1 | 1.2 | 100% | 0% |
| Book-heavy (story forced) | 2.8 | 3.8 | 0.4 | 100% | 0% |
| Grinder (story forced) | 4.2 | 3.9 | 1.8 | 100% | 0% |
| Careless (story forced) | 3.9 | 3.6 | 2.1 | 100% | 0% |
| Greedy-optimal* (story forced) | 3.9 | 5.8 | 2.6 | 100% | 0% |

**Imperfect careful's slips per run (main variant):** 4.31 skipped evenings with her, 4.07 days with 0.5 h less pet care, 0.80 jobs accepted that didn't fit.

## 10. Failure and trap analysis (§10.7)

Main variant (with effects, story job declinable). Every player policy; greedy-optimal is left out.

### 10.1 Why parents' endings happen

**Imperfect careful:** 6 parents' endings (0% of runs). First-crisis causes: running costs, no income 50%, rent day 33%, late payment 17%. Median cash on the first 8 days from the first crisis: -52, 320, 213, 139, 76, -43, -41, 70.

| Most common chains (median days) | Share of parents' runs | Share of all runs |
|---|---|---|
| first crisis: running costs, no income (d33) → early_payment (d33) → borrow (d37) → parents: floor (d41) | 50% | 0% |
| first crisis: rent day (d31) → rent_late (d31) → early_payment (d36) → borrow (d37) → parents: floor (d41) | 33% | 0% |
| first crisis: late payment (d34) → early_payment (d34) → borrow (d35) → parents: floor (d40) | 17% | 0% |

**Ideal careful:** 2 parents' endings (0% of runs). First-crisis causes: late payment 50%, rent day 50%. Median cash on the first 8 days from the first crisis: -155, 498, 981, 178, 102, 41, -7, 105.

| Most common chains (median days) | Share of parents' runs | Share of all runs |
|---|---|---|
| first crisis: late payment (d34) → early_payment (d34) → borrow (d35) → parents: floor (d40) | 50% | 0% |
| first crisis: rent day (d31) → rent_late (d31) → early_payment (d39) → borrow (d40) → parents: floor (d42) | 50% | 0% |

**Book-heavy:** 68 parents' endings (3% of runs). First-crisis causes: rent day 90%, running costs, no income 6%, late payment 4%. Median cash on the first 8 days from the first crisis: -762, 587, 1,223, 1,177, 1,185, 1,141, 1,143, -326.

| Most common chains (median days) | Share of parents' runs | Share of all runs |
|---|---|---|
| first crisis: rent day (d31) → rent_late (d31) → early_payment (d38) → borrow (d38) → parents: floor (d41) | 88% | 3% |
| first crisis: running costs, no income (d33) → early_payment (d33) → borrow (d35) → parents: floor (d40) | 6% | 0% |
| first crisis: late payment (d33) → early_payment (d33) → borrow (d35) → parents: floor (d39) | 4% | 0% |
| first crisis: rent day (d31) → rent_late (d31) → borrow (d38) → parents: floor (d38) | 1% | 0% |

**Grinder:** 2 parents' endings (0% of runs). First-crisis causes: rent day 50%, running costs, no income 50%. Median cash on the first 8 days from the first crisis: -186, 791, 987, 936, 920, 783, 778, -125.

| Most common chains (median days) | Share of parents' runs | Share of all runs |
|---|---|---|
| first crisis: rent day (d31) → rent_late (d31) → early_payment (d38) → borrow (d39) → parents: floor (d42) | 50% | 0% |
| first crisis: running costs, no income (d32) → early_payment (d32) → borrow (d37) → parents: floor (d40) | 50% | 0% |

**Careless:** 1061 parents' endings (53% of runs). First-crisis causes: rent day 88%, urgent commission late 7%, running costs, no income 3%, late payment 1%, pet illness bill 1%, illness day 0%. Median cash on the first 8 days from the first crisis: -593, 716, 882, 848, 801, 803, 788, -765.

| Most common chains (median days) | Share of parents' runs | Share of all runs |
|---|---|---|
| first crisis: rent day (d31) → rent_late (d31) → early_payment (d38) → borrow (d38) → parents: floor (d38) | 63% | 33% |
| first crisis: rent day (d31) → rent_late (d31) → borrow (d38) → parents: floor (d38) | 25% | 13% |
| first crisis: urgent commission late (d33) → early_payment (d33) → borrow (d36) → parents: floor (d40) | 4% | 2% |
| first crisis: running costs, no income (d34) → early_payment (d34) → borrow (d37) → parents: floor (d41) | 2% | 1% |
| first crisis: pet illness bill (d30) → early_payment (d30) → rent_late (d31) → borrow (d33) → parents: floor (d38) | 1% | 1% |

### 10.2 Where the game is hardest: the week each goal is lost for good

Share of all runs that lose each goal for good in each week. Lost for good: pet = the deficit day that takes the weighted count above 4; relationship = the second missed week, or a second missed week in a row (or the loan coming due unpaid); book = the day the remaining work no longer fits the policy's own book hours at base speed (or day 42); stress = the 7th day with T > 70, or the first day of the final stretch with L > 40 (or day 42 if only the day-36–42 average fails); finances = the parents' day, the day the debt still open on day 42 was taken, or the first day of the final stretch below the $750 money value.

**Imperfect careful.** Hardest days: day 35 (0.50 goals per run); day 28 (0.19 goals per run); day 30 (0.14 goals per run).

| Goal lost in | wk1 | wk2 | wk3 | wk4 | wk5 | wk6 | Total |
|---|---|---|---|---|---|---|---|
| pet | 0% | 2% | 6% | 8% | 38% | 9% | 62% |
| relationship | 0% | 4% | 6% | 18% | 42% | 3% | 72% |
| book | 0% | 3% | 11% | 6% | 25% | 11% | 55% |
| stress | 0% | 0% | 0% | 0% | 10% | 3% | 14% |
| finances | 0% | 0% | 0% | 0% | 0% | 1% | 2% |

**Ideal careful.** Hardest days: day 35 (0.06 goals per run); day 31 (0.04 goals per run); day 32 (0.04 goals per run).

| Goal lost in | wk1 | wk2 | wk3 | wk4 | wk5 | wk6 | Total |
|---|---|---|---|---|---|---|---|
| pet | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| relationship | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| book | 0% | 0% | 5% | 3% | 22% | 7% | 37% |
| stress | 0% | 0% | 0% | 0% | 2% | 1% | 3% |
| finances | 0% | 0% | 0% | 0% | 0% | 0% | 0% |

**Book-heavy.** Hardest days: day 31 (0.12 goals per run); day 42 (0.09 goals per run); day 41 (0.08 goals per run).

| Goal lost in | wk1 | wk2 | wk3 | wk4 | wk5 | wk6 | Total |
|---|---|---|---|---|---|---|---|
| pet | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| relationship | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| book | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| stress | 0% | 0% | 0% | 0% | 17% | 7% | 24% |
| finances | 0% | 0% | 0% | 0% | 15% | 28% | 43% |

**Grinder.** Hardest days: day 1 (1.00 goals per run); day 14 (0.81 goals per run); day 36 (0.22 goals per run).

| Goal lost in | wk1 | wk2 | wk3 | wk4 | wk5 | wk6 | Total |
|---|---|---|---|---|---|---|---|
| pet | 10% | 61% | 25% | 3% | 0% | 0% | 100% |
| relationship | 0% | 73% | 19% | 8% | 0% | 0% | 100% |
| book | 100% | 0% | 0% | 0% | 0% | 0% | 100% |
| stress | 0% | 4% | 15% | 8% | 47% | 24% | 98% |
| finances | 0% | 0% | 0% | 0% | 0% | 1% | 1% |

**Careless.** Hardest days: day 1 (1.00 goals per run); day 14 (0.45 goals per run); day 28 (0.35 goals per run).

| Goal lost in | wk1 | wk2 | wk3 | wk4 | wk5 | wk6 | Total |
|---|---|---|---|---|---|---|---|
| pet | 10% | 62% | 24% | 3% | 1% | 0% | 100% |
| relationship | 0% | 37% | 30% | 26% | 6% | 0% | 100% |
| book | 100% | 0% | 0% | 0% | 0% | 0% | 100% |
| stress | 0% | 0% | 0% | 10% | 85% | 3% | 98% |
| finances | 0% | 0% | 0% | 0% | 11% | 79% | 90% |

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
| `high_T_high_L` | 12% | 9% | 32 | 65% / 1% | 72% / 1% | 68% / 1% | 65% / 2% | 65% / 1% | 65% / 1% | day_off |
| `broke_with_loan` | 1% | 0% | 40 | - / - | - | - | - | - | - | - |
| `tense_two_weeks` | 1% | 0% | 42 | - / - | - | - | - | - | - | - |
| `two_deadlines_behind` | 1% | 0% | 33 | 100% / 0% | - | - | - | - | - | - |
| `spiral` | 6% | 0% | 35 | - / - | - | - | - | - | - | - |
| `long_high` | 27% | 13% | 35 | 25% / 2% | 32% / 3% | 26% / 2% | 28% / 3% | 25% / 2% | 23% / 2% | day_off |
| `rent_deferred` | 23% | 23% | 31 | 100% / 8% | 100% / 7% | 100% / 9% | 100% / 8% | 100% / 8% | 100% / 8% | skip_book |
| `cash_low` | 36% | 29% | 31 | 99% / 10% | 99% / 9% | 99% / 11% | 100% / 10% | 99% / 10% | 99% / 9% | early_payment |

**Ideal careful** (each cell: recovered within 7 days / good-or-better ending)

| State | Entered | Entered before d35 | Entry day (median) | No rescue | day off | decline jobs | early payment | her evening | skip book | Best action |
|---|---|---|---|---|---|---|---|---|---|---|
| `high_T_high_L` | 4% | 3% | 30 | 66% / 42% | 69% / 42% | 66% / 42% | 61% / 39% | 64% / 42% | 66% / 39% | day_off |
| `broke_with_loan` | 0% | 0% | 40 | - / - | - | - | - | - | - | - |
| `tense_two_weeks` | 0% | 0% | 42 | - / - | - | - | - | - | - | - |
| `two_deadlines_behind` | 0% | 0% | 30 | 100% / 67% | - | - | - | - | - | - |
| `spiral` | 2% | 0% | 35 | - / - | - | - | - | - | - | - |
| `long_high` | 8% | 4% | 35 | 20% / 40% | 30% / 46% | 20% / 43% | 21% / 41% | 20% / 40% | 20% / 41% | day_off |
| `rent_deferred` | 15% | 15% | 31 | 100% / 83% | 100% / 81% | 100% / 82% | 100% / 82% | 100% / 83% | 100% / 84% | skip_book |
| `cash_low` | 27% | 23% | 31 | 99% / 96% | 99% / 96% | 99% / 96% | 100% / 96% | 99% / 96% | 99% / 96% | early_payment |

**Book-heavy** (each cell: recovered within 7 days / good-or-better ending)

| State | Entered | Entered before d35 | Entry day (median) | No rescue | day off | decline jobs | early payment | her evening | skip book | Best action |
|---|---|---|---|---|---|---|---|---|---|---|
| `high_T_high_L` | 14% | 10% | 30 | 75% / 10% | 81% / 7% | 78% / 6% | 75% / 10% | 75% / 10% | 75% / 10% | day_off |
| `broke_with_loan` | 14% | 0% | 39 | 0% / 0% | - | - | - | - | - | - |
| `tense_two_weeks` | 1% | 0% | 42 | - / - | - | - | - | - | - | - |
| `two_deadlines_behind` | 0% | 0% | - | - / - | - | - | - | - | - | - |
| `spiral` | 3% | 0% | 35 | - / - | - | - | - | - | - | - |
| `long_high` | 30% | 20% | 32 | 19% / 13% | 16% / 12% | 15% / 7% | 20% / 13% | 19% / 13% | 19% / 13% | early_payment |
| `rent_deferred` | 68% | 68% | 31 | 100% / 38% | 100% / 30% | 100% / 22% | 100% / 35% | 100% / 38% | 100% / 38% | skip_book |
| `cash_low` | 68% | 34% | 35 | 92% / 67% | 92% / 63% | 92% / 51% | 96% / 65% | 92% / 67% | 92% / 67% | early_payment |

**Grinder** (each cell: recovered within 7 days / good-or-better ending)

| State | Entered | Entered before d35 | Entry day (median) | No rescue | day off | decline jobs | early payment | her evening | skip book | Best action |
|---|---|---|---|---|---|---|---|---|---|---|
| `high_T_high_L` | 88% | 58% | 32 | 15% / 0% | 22% / 0% | 24% / 0% | 13% / 0% | 15% / 0% | 15% / 0% | decline_jobs |
| `broke_with_loan` | 1% | 0% | 40 | - / - | - | - | - | - | - | - |
| `tense_two_weeks` | 14% | 1% | 42 | 73% / 0% | - | - | - | - | - | - |
| `two_deadlines_behind` | 10% | 8% | 33 | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | skip_book |
| `spiral` | 61% | 8% | 35 | 72% / 0% | 74% / 0% | 74% / 0% | 72% / 0% | 71% / 0% | 72% / 0% | decline_jobs |
| `long_high` **TRAP** | 88% | 58% | 32 | 12% / 0% | 14% / 0% | 12% / 0% | 10% / 0% | 11% / 0% | 12% / 0% | day_off |
| `rent_deferred` | 4% | 4% | 31 | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | skip_book |
| `cash_low` | 17% | 16% | 5 | 100% / 0% | 99% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | skip_book |

**Careless** (each cell: recovered within 7 days / good-or-better ending)

| State | Entered | Entered before d35 | Entry day (median) | No rescue | day off | decline jobs | early payment | her evening | skip book | Best action |
|---|---|---|---|---|---|---|---|---|---|---|
| `high_T_high_L` | 92% | 72% | 32 | 24% / 0% | 34% / 0% | 26% / 0% | 25% / 0% | 27% / 0% | 23% / 0% | day_off |
| `broke_with_loan` | 71% | 2% | 38 | 40% / 0% | 37% / 0% | 40% / 0% | 40% / 0% | 40% / 0% | 40% / 0% | skip_book |
| `tense_two_weeks` | 2% | 0% | 42 | - / - | - | - | - | - | - | - |
| `two_deadlines_behind` | 100% | 100% | 12 | 36% / 0% | 24% / 0% | 46% / 0% | 36% / 0% | 36% / 0% | 36% / 0% | decline_jobs |
| `spiral` | 27% | 0% | 42 | - / - | - | - | - | - | - | - |
| `long_high` **TRAP** | 99% | 90% | 32 | 2% / 0% | 2% / 0% | 2% / 0% | 2% / 0% | 2% / 0% | 2% / 0% | her_evening |
| `rent_deferred` | 72% | 72% | 31 | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | skip_book |
| `cash_low` | 58% | 33% | 33 | 93% / 0% | 94% / 0% | 94% / 0% | 97% / 0% | 93% / 0% | 93% / 0% | early_payment |

### 10.4 Traps found

| Policy | State | Entered before d35 | Entry day (median) | Recovery: none / best rescue | Best action | Good+ with best action |
|---|---|---|---|---|---|---|
| Grinder | `long_high` | 58% | 32 | 12% / 14% | day_off | 0% |
| Careless | `long_high` | 90% | 32 | 2% / 2% | her_evening | 0% |

## 11. Sensitivity

Each parameter at its low / baseline / high value (±25% unless stated), all else at the tuned config, with effects and the story job declinable, 2,000 seeds per point. Sorted by the largest change in any player policy's parents' / best / good-or-better / stress-goal-missed share. NET is fixed (§4) and shown as a reference row only. "Stress missed" = share of runs missing the stress goal.

| Parameter | Max swing | Imp. careful best | Imp. careful good+ | Imp. careful stress missed | Imp. careful finishes book | Ideal careful stress missed | Book-heavy best | Book-heavy parents/poor | Grinder stress missed | Careless parents/poor |
|---|---|---|---|---|---|---|---|---|---|---|
| book remaining hours H (-25% / +25%) | 58 pp | 16% / 7% / 0% | 17% / 11% / 11% | 12% / 14% / 15% | 88% / 45% / 2% | 2% / 3% / 4% | 54% / 53% / 51% | 13% / 14% / 16% | 98% / 98% / 98% | 71% / 72% / 72% |
| busy-day threshold (-25% / +25%) | 53 pp | 2% / 7% / 41% | 3% / 11% / 64% | 29% / 14% / 5% | 40% / 45% / 48% | 7% / 3% / 3% | 53% / 53% / 53% | 14% / 14% / 14% | 100% / 98% / 85% | 74% / 72% / 71% |
| starting cash (-25% / +25%) | 37 pp | 6% / 7% / 8% | 10% / 11% / 12% | 33% / 14% / 5% | 40% / 45% / 48% | 15% / 3% / 0% | 19% / 53% / 83% | 40% / 14% / 3% | 99% / 98% / 97% | 88% / 72% / 47% |
| rent (-25% / +25%) | 36 pp | 8% / 7% / 6% | 12% / 11% / 9% | 5% / 14% / 31% | 48% / 45% / 41% | 1% / 3% / 13% | 82% / 53% / 20% | 3% / 14% / 39% | 98% / 98% / 98% | 47% / 72% / 88% |
| effect sizes (-25% / +25%) | 19 pp | 7% / 7% / 9% | 11% / 11% / 12% | 16% / 14% / 10% | 42% / 45% / 65% | 4% / 3% / 2% | 46% / 53% / 61% | 17% / 14% / 11% | 99% / 98% / 98% | 76% / 72% / 67% |
| S sleep-recovery shares (-25% / +25%) | 18 pp | 7% / 7% / 7% | 11% / 11% / 11% | 19% / 14% / 12% | 43% / 45% / 46% | 5% / 3% / 3% | 53% / 53% / 53% | 14% / 14% / 14% | 100% / 98% / 80% | 73% / 72% / 71% |
| finance-good bar (-25% / +25%) | 14 pp | 7% / 7% / 7% | 11% / 11% / 11% | 14% / 14% / 14% | 45% / 45% / 45% | 3% / 3% / 3% | 63% / 53% / 39% | 14% / 14% / 14% | 98% / 98% / 98% | 72% / 72% / 72% |
| week 5: commission words (-25% / +25%) | 12 pp | 7% / 7% / 8% | 10% / 11% / 12% | 13% / 14% / 14% | 44% / 45% / 53% | 3% / 3% / 3% | 65% / 53% / 53% | 11% / 14% / 14% | 98% / 98% / 98% | 72% / 72% / 71% |
| L load: her crunch (-25% / +25%) | 11 pp | 7% / 7% / 6% | 11% / 11% / 10% | 8% / 14% / 25% | 46% / 45% / 42% | 2% / 3% / 8% | 55% / 53% / 48% | 14% / 14% / 15% | 94% / 98% / 100% | 70% / 72% / 75% |
| regular-client job rate (-25% / +25%) | 9 pp | 8% / 7% / 7% | 12% / 11% / 11% | 16% / 14% / 12% | 48% / 45% / 45% | 5% / 3% / 2% | 44% / 53% / 60% | 19% / 14% / 12% | 97% / 98% / 98% | 74% / 72% / 70% |
| L load: runway (-25% / +25%) | 9 pp | 7% / 7% / 7% | 11% / 11% / 11% | 11% / 14% / 17% | 45% / 45% / 44% | 2% / 3% / 5% | 54% / 53% / 50% | 14% / 14% / 14% | 97% / 98% / 98% | 71% / 72% / 72% |
| random offer rate (-25% / +25%) | 8 pp | 9% / 7% / 6% | 13% / 11% / 10% | 15% / 14% / 12% | 51% / 45% / 41% | 4% / 3% / 3% | 44% / 53% / 59% | 18% / 14% / 12% | 96% / 98% / 99% | 72% / 72% / 71% |
| L load: rent (-25% / +25%) | 5 pp | 7% / 7% / 7% | 11% / 11% / 11% | 13% / 14% / 16% | 45% / 45% / 44% | 2% / 3% / 4% | 55% / 53% / 51% | 14% / 14% / 15% | 98% / 98% / 98% | 71% / 72% / 72% |
| transformation-bill odds (-25% / +25%) | 5 pp | 7% / 7% / 7% | 11% / 11% / 11% | 12% / 14% / 15% | 45% / 45% / 45% | 3% / 3% / 3% | 56% / 53% / 50% | 12% / 14% / 16% | 98% / 98% / 98% | 66% / 72% / 74% |
| payment delays (client types) (-25% / +25%) | 5 pp | 7% / 7% / 7% | 11% / 11% / 10% | 10% / 14% / 17% | 46% / 45% / 44% | 2% / 3% / 5% | 56% / 53% / 50% | 11% / 14% / 17% | 98% / 98% / 98% | 68% / 72% / 74% |
| L relief: payment (-25% / +25%) | 4 pp | 7% / 7% / 7% | 11% / 11% / 11% | 18% / 14% / 11% | 44% / 45% / 45% | 5% / 3% / 2% | 51% / 53% / 54% | 14% / 14% / 14% | 99% / 98% / 96% | 73% / 72% / 71% |
| story job size (-25% / +25%) | 4 pp | 7% / 7% / 7% | 11% / 11% / 11% | 14% / 14% / 13% | 47% / 45% / 43% | 3% / 3% / 3% | 51% / 53% / 55% | 15% / 14% / 12% | 98% / 98% / 98% | 71% / 72% / 72% |
| regular-client rate bonus (-25% / +25%) | 3 pp | 7% / 7% / 7% | 11% / 11% / 11% | 14% / 14% / 13% | 45% / 45% / 45% | 4% / 3% / 3% | 49% / 53% / 55% | 16% / 14% / 13% | 98% / 98% / 98% | 73% / 72% / 70% |
| week 5: illness care hours (-25% / +25%) | 3 pp | 9% / 7% / 6% | 14% / 11% / 10% | 12% / 14% / 16% | 47% / 45% / 42% | 3% / 3% / 4% | 53% / 53% / 51% | 14% / 14% / 15% | 97% / 98% / 98% | 71% / 72% / 72% |
| PE share (-25% / +25%) | 3 pp | 7% / 7% / 7% | 11% / 11% / 11% | 14% / 14% / 14% | 46% / 45% / 47% | 3% / 3% / 4% | 54% / 53% / 49% | 15% / 14% / 15% | 99% / 98% / 97% | 70% / 72% / 73% |
| parents'-ending cash floor (-25% / +25%) | 3 pp | 7% / 7% / 7% | 11% / 11% / 11% | 14% / 14% / 14% | 45% / 45% / 45% | 3% / 3% / 3% | 53% / 53% / 53% | 14% / 14% / 14% | 98% / 98% / 98% | 72% / 72% / 71% |
| late-payment share (-25% / +25%) | 3 pp | 7% / 7% / 7% | 11% / 11% / 11% | 12% / 14% / 16% | 45% / 45% / 44% | 2% / 3% / 4% | 54% / 53% / 51% | 14% / 14% / 15% | 97% / 98% / 99% | 71% / 72% / 72% |
| loan cap (-25% / +25%) | 2 pp | 7% / 7% / 7% | 11% / 11% / 11% | 14% / 14% / 14% | 45% / 45% / 45% | 3% / 3% / 3% | 53% / 53% / 53% | 14% / 14% / 14% | 98% / 98% / 98% | 72% / 72% / 72% |
| skip reward (-25% / +25%) | 2 pp | 7% / 7% / 7% | 11% / 11% / 11% | 15% / 14% / 12% | 45% / 45% / 45% | 3% / 3% / 3% | 52% / 53% / 53% | 14% / 14% / 14% | 99% / 98% / 97% | 72% / 72% / 72% |
| regular-client payment days (-25% / +25%) | 2 pp | 7% / 7% / 7% | 11% / 11% / 11% | 12% / 14% / 16% | 45% / 45% / 45% | 3% / 3% / 4% | 54% / 53% / 52% | 13% / 14% / 15% | 98% / 98% / 98% | 70% / 72% / 72% |
| L relief: good week (-25% / +25%) | 2 pp | 7% / 7% / 7% | 11% / 11% / 11% | 15% / 14% / 14% | 45% / 45% / 45% | 4% / 3% / 3% | 52% / 53% / 53% | 14% / 14% / 14% | 98% / 98% / 98% | 72% / 72% / 72% |
| week 5: broken-night hours (-25% / +25%) | 1 pp | 7% / 7% / 7% | 11% / 11% / 11% | 13% / 14% / 15% | 46% / 45% / 44% | 3% / 3% / 3% | 53% / 53% / 52% | 14% / 14% / 15% | 98% / 98% / 98% | 71% / 72% / 72% |
| L relief: book milestone (-25% / +25%) | 1 pp | 7% / 7% / 7% | 11% / 11% / 11% | 15% / 14% / 14% | 45% / 45% / 45% | 3% / 3% / 3% | 53% / 53% / 53% | 14% / 14% / 14% | 98% / 98% / 98% | 72% / 72% / 72% |
| leisure cap (-25% / +25%) | 1 pp | 7% / 7% / 7% | 11% / 11% / 11% | 14% / 14% / 14% | 45% / 45% / 45% | 3% / 3% / 3% | 53% / 53% / 53% | 14% / 14% / 14% | 99% / 98% / 98% | 72% / 72% / 71% |
| conversion threshold (-25% / +25%) | 0 pp | 7% / 7% / 7% | 11% / 11% / 11% | 15% / 14% / 14% | 45% / 45% / 45% | 3% / 3% / 3% | 53% / 53% / 53% | 14% / 14% / 14% | 98% / 98% / 98% | 72% / 72% / 72% |
| L load: loan (-25% / +25%) | 0 pp | 7% / 7% / 7% | 11% / 11% / 11% | 14% / 14% / 14% | 45% / 45% / 45% | 3% / 3% / 3% | 53% / 53% / 53% | 14% / 14% / 14% | 98% / 98% / 98% | 72% / 72% / 72% |
| sustained-S days (2 days / 4 days) | 0 pp | 7% / 7% / 7% | 11% / 11% / 11% | 14% / 14% / 14% | 44% / 45% / 45% | 3% / 3% / 3% | 53% / 53% / 53% | 14% / 14% / 14% | 98% / 98% / 98% | 72% / 72% / 72% |
| conversion daily cap (-25% / +25%) | 0 pp | 7% / 7% / 7% | 11% / 11% / 11% | 14% / 14% / 14% | 45% / 45% / 45% | 3% / 3% / 3% | 53% / 53% / 53% | 14% / 14% / 14% | 98% / 98% / 98% | 72% / 72% / 72% |
| loan repayment window (5 days / 9 days) | 0 pp | 7% / 7% / 7% | 11% / 11% / 11% | 14% / 14% / 14% | 45% / 45% / 45% | 3% / 3% / 3% | 53% / 53% / 53% | 14% / 14% / 14% | 98% / 98% / 98% | 72% / 72% / 72% |
| unsettled-creature care (-25% / +25%) | 0 pp | 7% / 7% / 7% | 11% / 11% / 11% | 14% / 14% / 14% | 45% / 45% / 45% | 3% / 3% / 3% | 53% / 53% / 53% | 14% / 14% / 14% | 98% / 98% / 98% | 72% / 72% / 72% |
| tense-evening chances (-25% / +25%) | 0 pp | 7% / 7% / 7% | 11% / 11% / 11% | 14% / 14% / 14% | 45% / 45% / 45% | 3% / 3% / 3% | 53% / 53% / 53% | 14% / 14% / 14% | 98% / 98% / 98% | 72% / 72% / 72% |
| conversion rate (-25% / +25%) | 0 pp | 7% / 7% / 7% | 11% / 11% / 11% | 14% / 14% / 14% | 45% / 45% / 45% | 3% / 3% / 3% | 53% / 53% / 53% | 14% / 14% / 14% | 98% / 98% / 98% | 72% / 72% / 72% |
| NET factor (fixed; reference only) (-25% / +25%) | (reference) | 5% / 7% / 8% | 8% / 11% / 11% | 43% / 14% / 4% | 43% / 45% / 57% | 16% / 3% / 1% | 5% / 53% / 89% | 63% / 14% / 2% | 99% / 98% / 98% | 95% / 72% / 34% |

## 12. Comparison with round 3

Round 3 (spec v0.4, `SIM_REPORT_round3.md`): starting cash $1,500, H = 62.5 h, stress numbers tuned far from the spec, no week-5 events. Round 4: the tuned v0.5 config. Both: with effects, story job declinable, 2,000 seeds. Round 3's tuned stress numbers are in §1 (last table).

| Policy | Parents' ending | Best | Good or better | Book finished | Finances good | Stress goal met | Average T | Peak T d29-35 | L day 42 (median) | End value (median) | Effects held | Effect boost (avg) | Story job taken |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 0% → 0% | 49% → 7% | 90% → 11% | 50% → 45% | 99% → 98% | 95% → 86% | 17 → 16 | 30 → 63 | 10 → 14 | 2,716 → 2,502 | 9.4 → 9.0 | +10% → +9% | 91% → 91% |
| Ideal careful | 0% → 0% | 72% → 63% | 98% → 97% | 73% → 63% | 100% → 100% | 98% → 97% | 15 → 11 | 28 → 56 | 6 → 1 | 2,714 → 2,703 | 9.6 → 9.1 | +10% → +10% | 92% → 92% |
| Book-heavy | 3% → 3% | 53% → 53% | 53% → 53% | 100% → 100% | 62% → 57% | 68% → 76% | 16 → 11 | 32 → 42 | 31 → 21 | 899 → 844 | 7.9 → 9.1 | +4% → +2% | 93% → 93% |
| Grinder | 6% → 0% | 0% → 0% | 0% → 0% | 0% → 0% | 72% → 99% | 0% → 2% | 91 → 66 | 100 → 100 | 99 → 56 | 1,314 → 3,927 | 7.2 → 7.3 | +14% → +15% | 77% → 96% |
| Careless | 57% → 53% | 0% → 0% | 0% → 0% | 0% → 0% | 7% → 10% | 0% → 2% | 48 → 30 | 99 → 89 | 99 → 98 | -312 → -253 | 7.5 → 7.6 | +5% → +4% | 69% → 69% |
| Greedy-optimal* | 0% → 1% | 0% → 0% | 0% → 0% | 0% → 0% | 99% → 99% | 0% → 2% | 73 → 53 | 100 → 100 | 99 → 70 | 3,469 → 3,711 | 7.4 → 7.3 | +16% → +15% | 62% → 52% |

## 13. Recommended changes

(No `data/economy.recommended.yaml` found.)

## 14. Open issues
