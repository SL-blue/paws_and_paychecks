# Paws & Paychecks: economy simulation report — round 4 (spec v0.5)

Reproduce with `python -m sim.run --all` (2,000 seeds per policy and variant; deterministic per (config, policy, seed)). Earlier rounds: `SIM_REPORT_round1.md`, `SIM_REPORT_round2.md`, `SIM_REPORT_round3.md`.

## 1. Tuning: stress and cash (alternating), H, cash re-check, CAT price

- **Starting cash (after day-1 rent): $1,400** (after the cycles: $1,400).
- **Book: H = 57.5 hours** of hard chapters left (±5% per run: 54.6–60.4 h). With a whole book of 215 h (sim choice), the implied starting progress is **73%**.
- **CAT tool: $55/week.**
- **Stress/cash cycles: 3**; stopped because not stable after 3 cycles (the spec's maximum); the last cycle's values are used.

Order (§10.3): stress search ↔ starting-cash search until stable (at most 3 cycles) → H → starting cash again → CAT price. Stress numbers start from the v0.4 spec values (§7.1), not round 3's.

**Stress search.** One coordinate pass per cycle: each parameter in turn, in §7.6's suggested order, over the values listed, with the others fixed, at the cycle's current starting cash. Each point runs imperfect careful, ideal careful, book-heavy and grinder, with effects and the story job declinable, 600 seeds. A value is chosen by the smallest total distance to the eleven §7.6 targets (shares in points of 100%, stress levels in points of 100, days at T = 100 in points of 42), then by targets met, then by closeness to the current value.

**Cash search.** 800–2,400 in steps of 100; each point runs the five player policies, 2,000 seeds. Scored on the §9.3 rows except book-finish (H sets those), plus imperfect careful's low-point target: most met, then smallest distance, then lower cash.

### Cycle 1: stress pass at $1,500, then cash → $1,400

Stress parameters moved in this pass: `words`, `extra_care_hours`, `broken_night_hours`, `busy_day_threshold`, `busy_day_hour`, `threshold`, `share`, `daily_cap`, `sleep_recovery_full`, `sleep_recovery_short`, `runway_very_low`, `rent_due`, `her_crunch_day`, `tense_chance`, `tense_chance`.

| Parameter | Before | Chosen | Values tried | §7.6 met | Distance |
|---|---|---|---|---|---|
| `week5.urgent_commission.words` | 4000 | **6000** (moved) | 3000, 4000, 5000, 6000, 7000 | 4/11 | 1.541 |
| `week5.illness.extra_care_hours` | 1.5 | **3** (moved) | 1, 1.5, 2, 2.5, 3 | 4/11 | 1.338 |
| `week5.illness.broken_night_hours` | 2 | **4** (moved) | 1, 2, 3, 4 | 4/11 | 1.062 |
| `stress.short.busy_day_threshold` | 13 | **10** (moved) | 10, 11, 12, 13, 14 | 4/11 | 1.041 |
| `stress.short.busy_day_hour` | 1 | **2** (moved) | 1, 2, 3, 4 | 5/11 | 1.027 |
| `stress.conversion.threshold` | 60 | **40** (moved) | 40, 45, 50, 55, 60 | 5/11 | 1.011 |
| `stress.conversion.share` | 0.25 | **0.5** (moved) | 0.1, 0.25, 0.4, 0.5 | 5/11 | 1.006 |
| `stress.conversion.daily_cap` | 4 | **1** (moved) | 1, 2, 3, 4, 6, 8 | 5/11 | 1.001 |
| `stress.short.sleep_recovery_full` | 0.3 | **0.15** (moved) | 0.15, 0.2, 0.25, 0.3, 0.4 | 5/11 | 0.994 |
| `stress.short.sleep_recovery_short` | 0.15 | **0.25** (moved) | 0.05, 0.1, 0.15, 0.2, 0.25 | 5/11 | 0.653 |
| `stress.long.runway_low` | 1 | **1** | 0.5, 1, 2, 3 | 5/11 | 0.653 |
| `stress.long.runway_very_low` | 2 | **4** (moved) | 1, 2, 3, 4 | 5/11 | 0.631 |
| `stress.long.rent_due` | 2 | **8** (moved) | 1, 2, 4, 6, 8 | 5/11 | 0.559 |
| `stress.long.her_crunch_day` | 1 | **3** (moved) | 0.5, 1, 2, 3, 4 | 6/11 | 0.409 |
| `stress.long.payment_arrives` | -2 | **-2** | -3, -2, -1, -0.5 | 6/11 | 0.409 |
| `stress.long.book_milestone` | -8 | **-8** | -10, -8, -6, -4, -2 | 6/11 | 0.409 |
| `stress.long.her_good_week` | -3 | **-3** | -4, -3, -2, -1, 0 | 6/11 | 0.409 |
| `stress.long.calm_day` | -1 | **-1** | -1, -0.5, 0 | 6/11 | 0.409 |
| `strain.tiers.0.tense_chance` | 0.25 | **0.15** (moved) | 0.15, 0.25, 0.35, 0.45 | 7/11 | 0.405 |
| `strain.tiers.1.tense_chance` | 0.4 | **0.6** (moved) | 0.3, 0.4, 0.5, 0.6 | 7/11 | 0.404 |
| `strain.tiers.0.pet_extra_hours` | 0.25 | **0.25** | 0.25, 0.5 | 7/11 | 0.404 |
| `strain.tiers.1.pet_extra_hours` | 0.5 | **0.5** | 0.5, 0.75, 1, 1.25 | 7/11 | 0.404 |

<details><summary>Cash search, cycle 1</summary>

| Start cash | Imp. careful parents (<=8%) | Imp. careful best (35-45%) | Imp. careful good+ (70-80%) | Imp. careful low d28-35 (>=60%) | Ideal careful parents (<=2%) | Book-heavy best (45-55%) | Book-heavy good (<=2%) | Book-heavy parents/poor (15-30%) | Grinder parents (<=5%) | Careless parents/poor (>=60%) | Met | Distance |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 800 | 6% | 2% | 4% | 70% | 1% | 7% | 0% | 70% | 60% | 95% | 9/14 | 2.322 |
| 900 | 4% | 2% | 5% | 66% | 1% | 12% | 0% | 58% | 41% | 93% | 9/14 | 1.952 |
| 1,000 | 2% | 2% | 5% | 68% | 0% | 18% | 0% | 47% | 22% | 91% | 9/14 | 1.583 |
| 1,100 | 1% | 2% | 6% | 69% | 0% | 26% | 0% | 38% | 10% | 89% | 9/14 | 1.284 |
| 1,200 | 1% | 2% | 6% | 70% | 0% | 34% | 0% | 31% | 3% | 87% | 10/14 | 1.084 |
| 1,300 | 0% | 3% | 6% | 67% | 0% | 45% | 0% | 23% | 1% | 83% | 12/14 | 0.959 |
| 1,400 **(chosen)** | 0% | 3% | 7% | 67% | 0% | 54% | 0% | 16% | 1% | 78% | 12/14 | 0.951 |
| 1,500 | 0% | 3% | 7% | 68% | 0% | 62% | 0% | 11% | 0% | 74% | 10/14 | 1.065 |
| 1,600 | 0% | 3% | 7% | 68% | 0% | 71% | 0% | 8% | 0% | 67% | 10/14 | 1.182 |
| 1,700 | 0% | 3% | 7% | 68% | 0% | 78% | 0% | 5% | 0% | 59% | 9/14 | 1.282 |
| 1,800 | 0% | 3% | 7% | 69% | 0% | 84% | 0% | 4% | 0% | 54% | 9/14 | 1.409 |
| 1,900 | 0% | 3% | 8% | 69% | 0% | 90% | 0% | 3% | 0% | 46% | 9/14 | 1.552 |
| 2,000 | 0% | 3% | 8% | 70% | 0% | 93% | 0% | 2% | 0% | 39% | 9/14 | 1.668 |
| 2,100 | 0% | 3% | 8% | 70% | 0% | 95% | 0% | 1% | 0% | 33% | 9/14 | 1.760 |
| 2,200 | 0% | 3% | 8% | 70% | 0% | 97% | 0% | 1% | 0% | 28% | 9/14 | 1.826 |
| 2,300 | 0% | 3% | 8% | 71% | 0% | 98% | 0% | 0% | 0% | 22% | 9/14 | 1.901 |
| 2,400 | 0% | 3% | 8% | 71% | 0% | 99% | 0% | 0% | 0% | 17% | 9/14 | 1.963 |

</details>

### Cycle 2: stress pass at $1,400, then cash → $1,400

Stress parameters moved in this pass: `busy_day_threshold`, `runway_low`, `runway_very_low`, `her_good_week`, `tense_chance`.

| Parameter | Before | Chosen | Values tried | §7.6 met | Distance |
|---|---|---|---|---|---|
| `week5.urgent_commission.words` | 6000 | **6000** | 3000, 4000, 5000, 6000, 7000 | 6/11 | 0.451 |
| `week5.illness.extra_care_hours` | 3 | **3** | 1, 1.5, 2, 2.5, 3 | 6/11 | 0.451 |
| `week5.illness.broken_night_hours` | 4 | **4** | 1, 2, 3, 4 | 6/11 | 0.451 |
| `stress.short.busy_day_threshold` | 10 | **11** (moved) | 10, 11, 12, 13, 14 | 7/11 | 0.385 |
| `stress.short.busy_day_hour` | 2 | **2** | 1, 2, 3, 4 | 7/11 | 0.385 |
| `stress.conversion.threshold` | 40 | **40** | 40, 45, 50, 55, 60 | 7/11 | 0.385 |
| `stress.conversion.share` | 0.5 | **0.5** | 0.1, 0.25, 0.4, 0.5 | 7/11 | 0.385 |
| `stress.conversion.daily_cap` | 1 | **1** | 1, 2, 3, 4, 6, 8 | 7/11 | 0.385 |
| `stress.short.sleep_recovery_full` | 0.15 | **0.15** | 0.15, 0.2, 0.25, 0.3, 0.4 | 7/11 | 0.385 |
| `stress.short.sleep_recovery_short` | 0.25 | **0.25** | 0.05, 0.1, 0.15, 0.2, 0.25 | 7/11 | 0.385 |
| `stress.long.runway_low` | 1 | **2** (moved) | 0.5, 1, 2, 3 | 6/11 | 0.384 |
| `stress.long.runway_very_low` | 4 | **3** (moved) | 1, 2, 3, 4 | 6/11 | 0.381 |
| `stress.long.rent_due` | 8 | **8** | 1, 2, 4, 6, 8 | 6/11 | 0.381 |
| `stress.long.her_crunch_day` | 3 | **3** | 0.5, 1, 2, 3, 4 | 6/11 | 0.381 |
| `stress.long.payment_arrives` | -2 | **-2** | -3, -2, -1, -0.5 | 6/11 | 0.381 |
| `stress.long.book_milestone` | -8 | **-8** | -10, -8, -6, -4, -2 | 6/11 | 0.381 |
| `stress.long.her_good_week` | -3 | **-1** (moved) | -4, -3, -2, -1, 0 | 6/11 | 0.372 |
| `stress.long.calm_day` | -1 | **-1** | -1, -0.5, 0 | 6/11 | 0.372 |
| `strain.tiers.0.tense_chance` | 0.15 | **0.45** (moved) | 0.15, 0.25, 0.35, 0.45 | 6/11 | 0.371 |
| `strain.tiers.1.tense_chance` | 0.6 | **0.6** | 0.3, 0.4, 0.5, 0.6 | 6/11 | 0.371 |
| `strain.tiers.0.pet_extra_hours` | 0.25 | **0.25** | 0.25, 0.5 | 6/11 | 0.371 |
| `strain.tiers.1.pet_extra_hours` | 0.5 | **0.5** | 0.5, 0.75, 1, 1.25 | 6/11 | 0.371 |

<details><summary>Cash search, cycle 2</summary>

| Start cash | Imp. careful parents (<=8%) | Imp. careful best (35-45%) | Imp. careful good+ (70-80%) | Imp. careful low d28-35 (>=60%) | Ideal careful parents (<=2%) | Book-heavy best (45-55%) | Book-heavy good (<=2%) | Book-heavy parents/poor (15-30%) | Grinder parents (<=5%) | Careless parents/poor (>=60%) | Met | Distance |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 800 | 5% | 2% | 6% | 69% | 1% | 6% | 0% | 71% | 37% | 96% | 9/14 | 2.085 |
| 900 | 3% | 3% | 7% | 65% | 1% | 11% | 0% | 59% | 21% | 93% | 9/14 | 1.737 |
| 1,000 | 2% | 3% | 8% | 66% | 1% | 17% | 0% | 48% | 11% | 91% | 9/14 | 1.452 |
| 1,100 | 1% | 4% | 9% | 68% | 0% | 24% | 0% | 38% | 4% | 90% | 10/14 | 1.216 |
| 1,200 | 1% | 4% | 9% | 68% | 0% | 33% | 0% | 31% | 1% | 87% | 10/14 | 1.058 |
| 1,300 | 0% | 4% | 9% | 66% | 0% | 44% | 0% | 24% | 1% | 83% | 11/14 | 0.929 |
| 1,400 **(chosen)** | 0% | 5% | 10% | 66% | 0% | 52% | 0% | 17% | 0% | 78% | 12/14 | 0.900 |
| 1,500 | 0% | 4% | 10% | 66% | 0% | 61% | 0% | 11% | 0% | 73% | 10/14 | 1.001 |
| 1,600 | 0% | 4% | 11% | 66% | 0% | 70% | 0% | 8% | 0% | 67% | 10/14 | 1.123 |
| 1,700 | 0% | 4% | 11% | 67% | 0% | 77% | 0% | 5% | 0% | 59% | 9/14 | 1.228 |
| 1,800 | 0% | 4% | 11% | 68% | 0% | 83% | 0% | 4% | 0% | 53% | 9/14 | 1.356 |
| 1,900 | 0% | 4% | 11% | 68% | 0% | 89% | 0% | 2% | 0% | 46% | 9/14 | 1.500 |
| 2,000 | 0% | 4% | 11% | 68% | 0% | 93% | 0% | 2% | 0% | 38% | 9/14 | 1.622 |
| 2,100 | 0% | 4% | 11% | 69% | 0% | 95% | 0% | 1% | 0% | 32% | 9/14 | 1.717 |
| 2,200 | 0% | 4% | 11% | 69% | 0% | 97% | 0% | 1% | 0% | 27% | 9/14 | 1.783 |
| 2,300 | 0% | 4% | 11% | 69% | 0% | 98% | 0% | 0% | 0% | 22% | 9/14 | 1.858 |
| 2,400 | 0% | 4% | 11% | 69% | 0% | 99% | 0% | 0% | 0% | 16% | 9/14 | 1.918 |

</details>

### Cycle 3: stress pass at $1,400, then cash → $1,400

Stress parameters moved in this pass: `threshold`, `runway_low`, `book_milestone`, `tense_chance`, `tense_chance`.

| Parameter | Before | Chosen | Values tried | §7.6 met | Distance |
|---|---|---|---|---|---|
| `week5.urgent_commission.words` | 6000 | **6000** | 3000, 4000, 5000, 6000, 7000 | 6/11 | 0.371 |
| `week5.illness.extra_care_hours` | 3 | **3** | 1, 1.5, 2, 2.5, 3 | 6/11 | 0.371 |
| `week5.illness.broken_night_hours` | 4 | **4** | 1, 2, 3, 4 | 6/11 | 0.371 |
| `stress.short.busy_day_threshold` | 11 | **11** | 10, 11, 12, 13, 14 | 6/11 | 0.371 |
| `stress.short.busy_day_hour` | 2 | **2** | 1, 2, 3, 4 | 6/11 | 0.371 |
| `stress.conversion.threshold` | 40 | **55** (moved) | 40, 45, 50, 55, 60 | 6/11 | 0.367 |
| `stress.conversion.share` | 0.5 | **0.5** | 0.1, 0.25, 0.4, 0.5 | 6/11 | 0.367 |
| `stress.conversion.daily_cap` | 1 | **1** | 1, 2, 3, 4, 6, 8 | 6/11 | 0.367 |
| `stress.short.sleep_recovery_full` | 0.15 | **0.15** | 0.15, 0.2, 0.25, 0.3, 0.4 | 6/11 | 0.367 |
| `stress.short.sleep_recovery_short` | 0.25 | **0.25** | 0.05, 0.1, 0.15, 0.2, 0.25 | 6/11 | 0.367 |
| `stress.long.runway_low` | 2 | **0.5** (moved) | 0.5, 1, 2, 3 | 7/11 | 0.358 |
| `stress.long.runway_very_low` | 3 | **3** | 1, 2, 3, 4 | 7/11 | 0.358 |
| `stress.long.rent_due` | 8 | **8** | 1, 2, 4, 6, 8 | 7/11 | 0.358 |
| `stress.long.her_crunch_day` | 3 | **3** | 0.5, 1, 2, 3, 4 | 7/11 | 0.358 |
| `stress.long.payment_arrives` | -2 | **-2** | -3, -2, -1, -0.5 | 7/11 | 0.358 |
| `stress.long.book_milestone` | -8 | **-4** (moved) | -10, -8, -6, -4, -2 | 6/11 | 0.350 |
| `stress.long.her_good_week` | -1 | **-1** | -4, -3, -2, -1, 0 | 6/11 | 0.350 |
| `stress.long.calm_day` | -1 | **-1** | -1, -0.5, 0 | 6/11 | 0.350 |
| `strain.tiers.0.tense_chance` | 0.45 | **0.15** (moved) | 0.15, 0.25, 0.35, 0.45 | 6/11 | 0.346 |
| `strain.tiers.1.tense_chance` | 0.6 | **0.4** (moved) | 0.3, 0.4, 0.5, 0.6 | 6/11 | 0.342 |
| `strain.tiers.0.pet_extra_hours` | 0.25 | **0.25** | 0.25, 0.5 | 6/11 | 0.342 |
| `strain.tiers.1.pet_extra_hours` | 0.5 | **0.5** | 0.5, 0.75, 1, 1.25 | 6/11 | 0.342 |

<details><summary>Cash search, cycle 3</summary>

| Start cash | Imp. careful parents (<=8%) | Imp. careful best (35-45%) | Imp. careful good+ (70-80%) | Imp. careful low d28-35 (>=60%) | Ideal careful parents (<=2%) | Book-heavy best (45-55%) | Book-heavy good (<=2%) | Book-heavy parents/poor (15-30%) | Grinder parents (<=5%) | Careless parents/poor (>=60%) | Met | Distance |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 800 | 5% | 2% | 6% | 69% | 1% | 6% | 0% | 70% | 26% | 95% | 9/14 | 1.967 |
| 900 | 3% | 3% | 8% | 65% | 1% | 12% | 0% | 58% | 12% | 93% | 9/14 | 1.630 |
| 1,000 | 2% | 3% | 8% | 66% | 0% | 18% | 0% | 47% | 6% | 91% | 9/14 | 1.387 |
| 1,100 | 1% | 4% | 9% | 68% | 0% | 25% | 0% | 38% | 2% | 89% | 10/14 | 1.202 |
| 1,200 | 1% | 4% | 9% | 68% | 0% | 34% | 0% | 32% | 0% | 86% | 10/14 | 1.051 |
| 1,300 | 0% | 4% | 9% | 66% | 0% | 45% | 0% | 24% | 0% | 82% | 11/14 | 0.920 |
| 1,400 **(chosen)** | 0% | 4% | 10% | 66% | 0% | 53% | 0% | 17% | 0% | 78% | 12/14 | 0.901 |
| 1,500 | 0% | 4% | 10% | 66% | 0% | 62% | 0% | 11% | 0% | 73% | 10/14 | 1.015 |
| 1,600 | 0% | 4% | 11% | 66% | 0% | 71% | 0% | 8% | 0% | 66% | 10/14 | 1.136 |
| 1,700 | 0% | 4% | 11% | 67% | 0% | 78% | 0% | 5% | 0% | 58% | 9/14 | 1.240 |
| 1,800 | 0% | 4% | 11% | 68% | 0% | 84% | 0% | 4% | 0% | 53% | 9/14 | 1.364 |
| 1,900 | 0% | 4% | 11% | 68% | 0% | 89% | 0% | 2% | 0% | 45% | 9/14 | 1.506 |
| 2,000 | 0% | 4% | 11% | 68% | 0% | 93% | 0% | 2% | 0% | 38% | 9/14 | 1.628 |
| 2,100 | 0% | 4% | 11% | 69% | 0% | 95% | 0% | 1% | 0% | 32% | 9/14 | 1.719 |
| 2,200 | 0% | 4% | 11% | 69% | 0% | 97% | 0% | 1% | 0% | 27% | 9/14 | 1.788 |
| 2,300 | 0% | 4% | 11% | 69% | 0% | 98% | 0% | 0% | 0% | 21% | 9/14 | 1.862 |
| 2,400 | 0% | 4% | 11% | 69% | 0% | 99% | 0% | 0% | 0% | 16% | 9/14 | 1.919 |

</details>

### H (starting cash $1,400); target: imperfect careful finishes ~40–50% (aim 45%)

| H (hours) | Imp. careful finishes | Imp. careful near-finished | Imp. careful best | Imp. careful good+ | Ideal careful finishes | Book-heavy finishes | Book-heavy best |
|---|---|---|---|---|---|---|---|
| 50 | 69% | 20% | 10% | 11% | 88% | 100% | 54% |
| 52.5 | 61% | 24% | 9% | 11% | 81% | 100% | 54% |
| 55 | 51% | 29% | 7% | 11% | 73% | 100% | 53% |
| 57.5 **(chosen)** | 43% | 32% | 7% | 11% | 62% | 100% | 53% |
| 60 | 34% | 35% | 5% | 10% | 51% | 100% | 53% |
| 62.5 | 26% | 36% | 4% | 10% | 41% | 100% | 53% |
| 65 | 17% | 36% | 3% | 10% | 30% | 100% | 53% |
| 67.5 | 10% | 36% | 1% | 10% | 18% | 100% | 53% |
| 70 | 5% | 33% | 1% | 10% | 9% | 100% | 52% |
| 72.5 | 2% | 29% | 0% | 10% | 4% | 100% | 51% |
| 75 | 0% | 24% | 0% | 10% | 1% | 100% | 50% |
| 77.5 | 0% | 18% | 0% | 10% | 0% | 100% | 48% |
| 80 | 0% | 12% | 0% | 10% | 0% | 100% | 47% |

### Starting cash, re-check (H = 57.5)

| Start cash | Imp. careful parents (<=8%) | Imp. careful best (35-45%) | Imp. careful good+ (70-80%) | Imp. careful low d28-35 (>=60%) | Ideal careful parents (<=2%) | Book-heavy best (45-55%) | Book-heavy good (<=2%) | Book-heavy parents/poor (15-30%) | Grinder parents (<=5%) | Careless parents/poor (>=60%) | Met | Distance |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 800 | 5% | 4% | 7% | 70% | 1% | 6% | 0% | 70% | 26% | 95% | 9/14 | 1.944 |
| 900 | 3% | 5% | 8% | 65% | 1% | 12% | 0% | 59% | 12% | 93% | 9/14 | 1.621 |
| 1,000 | 2% | 5% | 9% | 66% | 0% | 17% | 0% | 47% | 6% | 91% | 9/14 | 1.375 |
| 1,100 | 1% | 5% | 9% | 68% | 0% | 25% | 0% | 37% | 2% | 89% | 10/14 | 1.177 |
| 1,200 | 1% | 6% | 9% | 68% | 0% | 35% | 0% | 31% | 0% | 86% | 10/14 | 1.016 |
| 1,300 | 0% | 6% | 10% | 66% | 0% | 45% | 0% | 24% | 0% | 82% | 11/14 | 0.895 |
| 1,400 **(chosen)** | 0% | 7% | 11% | 65% | 0% | 53% | 0% | 17% | 0% | 78% | 12/14 | 0.879 |
| 1,500 | 0% | 7% | 11% | 66% | 0% | 63% | 0% | 11% | 0% | 73% | 10/14 | 0.990 |
| 1,600 | 0% | 7% | 11% | 66% | 0% | 72% | 0% | 8% | 0% | 66% | 10/14 | 1.120 |
| 1,700 | 0% | 7% | 11% | 67% | 0% | 78% | 0% | 5% | 0% | 58% | 9/14 | 1.219 |
| 1,800 | 0% | 7% | 11% | 67% | 0% | 83% | 0% | 4% | 0% | 53% | 9/14 | 1.337 |
| 1,900 | 0% | 7% | 11% | 68% | 0% | 89% | 0% | 2% | 0% | 45% | 9/14 | 1.481 |
| 2,000 | 0% | 7% | 11% | 68% | 0% | 93% | 0% | 2% | 0% | 38% | 9/14 | 1.598 |
| 2,100 | 0% | 7% | 11% | 68% | 0% | 95% | 0% | 1% | 0% | 32% | 9/14 | 1.693 |
| 2,200 | 0% | 7% | 11% | 69% | 0% | 97% | 0% | 1% | 0% | 27% | 9/14 | 1.766 |
| 2,300 | 0% | 7% | 11% | 69% | 0% | 98% | 0% | 0% | 0% | 21% | 9/14 | 1.835 |
| 2,400 | 0% | 7% | 11% | 69% | 0% | 99% | 0% | 0% | 0% | 16% | 9/14 | 1.891 |

### CAT-tool price; target: imperfect careful picks it 40–60% of the time when offered

| Price/week | Imp. careful pick rate |
|---|---|
| $30 | 88% |
| $35 | 79% |
| $40 | 76% |
| $45 | 71% |
| $50 | 61% |
| $55 **(chosen)** | 43% |
| $60 | 39% |
| $65 | 32% |
| $70 | 20% |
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
| `stress.short.busy_day_threshold` | 13 | **11** | - |
| `stress.short.busy_day_hour` | 1 | **2** | - |
| `stress.conversion.threshold` | 60 | **55** | 40 |
| `stress.conversion.share` | 0.25 | **0.5** | 0.5 |
| `stress.conversion.daily_cap` | 4 | **1** | - |
| `stress.short.sleep_recovery_full` | 0.3 | **0.15** | 0.4 |
| `stress.short.sleep_recovery_short` | 0.15 | **0.25** | 0.1 |
| `stress.long.runway_low` | 1 | **0.5** | 2 |
| `stress.long.runway_very_low` | 2 | **3** | 3 |
| `stress.long.rent_due` | 2 | **8** | 6 |
| `stress.long.her_crunch_day` | 1 | **3** | 4 |
| `stress.long.payment_arrives` | -2 | -2 | -0.5 |
| `stress.long.book_milestone` | -8 | **-4** | -10 |
| `stress.long.her_good_week` | -3 | **-1** | -3 |
| `stress.long.calm_day` | -1 | -1 | -1 |
| `strain.tiers.0.tense_chance` | 0.25 | **0.15** | - |
| `strain.tiers.1.tense_chance` | 0.4 | 0.4 | - |
| `strain.tiers.0.pet_extra_hours` | 0.25 | 0.25 | - |
| `strain.tiers.1.pet_extra_hours` | 0.5 | 0.5 | - |
| `start.cash` | 1500 | **1400** | 1500 |
| `book.remaining_hours` | 62.5 | **57.5** | 62.5 |
| `effects.pool.cat_tool.price_per_week` | 55 | 55 | 55 |

## 2. Endings and money tiers

Tier shares of all runs; goal rates over all runs (a parents' run is measured up to its last day). "Most missed" counts runs that did not end with the parents. *Greedy-optimal is search-based and reads the run's future offers.

### With effects, story job declinable (main)

| Policy | Best | Good | Mixed | Hard | Parents | Good or better | Goal: pet | Goal: relationship | Goal: book | Goal: stress | Goal: finances | Most missed goal (share of all runs) | Book near-finished |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 7% | 4% | 53% | 37% | 0% | 11% | 38% | 26% | 43% | 84% | 98% | relationship (74%) | 32% |
| Ideal careful | 61% | 34% | 4% | 1% | 0% | 95% | 100% | 99% | 62% | 95% | 100% | book (38%) | 29% |
| Book-heavy | 53% | 0% | 42% | 1% | 4% | 53% | 100% | 99% | 100% | 72% | 58% | finances (38%) | 0% |
| Grinder | 0% | 0% | 0% | 100% | 0% | 0% | 0% | 0% | 0% | 1% | 100% | book (100%) | 0% |
| Careless | 0% | 0% | 0% | 39% | 61% | 0% | 0% | 0% | 0% | 2% | 8% | book (39%) | 0% |
| Greedy-optimal* | 0% | 0% | 0% | 99% | 1% | 0% | 0% | 0% | 0% | 1% | 99% | book (99%) | 0% |

Money tiers (with effects, story job declinable): good = no debt and end value ≥ $750; okay = no debt, less; poor = a loan or deferred rent still open on day 42.

| Policy | Money: good | Money: okay | Money: poor | Money: parents | Parents or poor | Loan taken | Loan after day 35 | Loan open on day 42 |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 98% | 1% | 1% | 0% | 1% | 2% | 2% | 1% |
| Ideal careful | 100% | 0% | 0% | 0% | 0% | 1% | 1% | 0% |
| Book-heavy | 58% | 25% | 13% | 4% | 17% | 20% | 20% | 13% |
| Grinder | 100% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| Careless | 8% | 14% | 17% | 61% | 78% | 80% | 74% | 17% |
| Greedy-optimal* | 99% | 0% | 0% | 1% | 1% | 2% | 1% | 0% |

### With effects, story job always taken

| Policy | Best | Good | Mixed | Hard | Parents | Good or better | Goal: pet | Goal: relationship | Goal: book | Goal: stress | Goal: finances | Most missed goal (share of all runs) | Book near-finished |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 6% | 4% | 51% | 39% | 0% | 10% | 36% | 26% | 38% | 84% | 98% | relationship (74%) | 33% |
| Ideal careful | 55% | 40% | 4% | 1% | 0% | 95% | 100% | 99% | 56% | 95% | 100% | book (44%) | 31% |
| Book-heavy | 55% | 0% | 41% | 1% | 3% | 55% | 100% | 99% | 100% | 73% | 60% | finances (37%) | 0% |
| Grinder | 0% | 0% | 0% | 100% | 0% | 0% | 0% | 0% | 0% | 1% | 100% | book (100%) | 0% |
| Careless | 0% | 0% | 0% | 40% | 60% | 0% | 0% | 0% | 0% | 2% | 8% | book (40%) | 0% |
| Greedy-optimal* | 0% | 0% | 0% | 99% | 1% | 0% | 0% | 0% | 0% | 1% | 99% | book (99%) | 0% |

Money tiers (with effects, story job always taken): good = no debt and end value ≥ $750; okay = no debt, less; poor = a loan or deferred rent still open on day 42.

| Policy | Money: good | Money: okay | Money: poor | Money: parents | Parents or poor | Loan taken | Loan after day 35 | Loan open on day 42 |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 98% | 1% | 1% | 0% | 1% | 2% | 2% | 1% |
| Ideal careful | 100% | 0% | 0% | 0% | 0% | 1% | 1% | 0% |
| Book-heavy | 60% | 24% | 13% | 3% | 16% | 19% | 19% | 13% |
| Grinder | 100% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| Careless | 8% | 14% | 18% | 60% | 78% | 81% | 75% | 18% |
| Greedy-optimal* | 99% | 0% | 0% | 1% | 1% | 2% | 1% | 0% |

## 3. Stress (two layers)

S = short-term, L = long-term, T = min(100, S + L), all at the end of the day before the night's sleep. "Peak T d29-35" = each run's highest T in the convergence week; the table shows the median over runs. "Conversion days" = days on which S above the threshold moved into L.

![Stress over time](charts/stress_over_time.png)

### Per policy (with effects, story job declinable)

| Policy | Average T | Peak T d29-35 (median) | L on day 42 (median) | L >= 40 on day 42 | Days T > 70 | Days at T = 100 (median) | Avg T d36-42 | Conversion days | Conversion-cap days | S moved into L | Illness days | Stress goal met |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 17.2 | 69 | 18 | 16% | 2.1 | 0 | 32 | 0.5 | 0.7 | 0.4 | 0.09 | 84% |
| Ideal careful | 13.0 | 62 | 7 | 4% | 1.0 | 0 | 20 | 0.5 | 0.7 | 0.4 | 0.04 | 95% |
| Book-heavy | 12.5 | 50 | 18 | 28% | 1.6 | 0 | 30 | 0.0 | 0.0 | 0.0 | 0.06 | 72% |
| Grinder | 65.3 | 100 | 66 | 96% | 16.8 | 12 | 95 | 12.2 | 15.1 | 11.8 | 1.78 | 1% |
| Careless | 31.5 | 94 | 98 | 98% | 8.5 | 2 | 89 | 0.1 | 0.2 | 0.1 | 0.62 | 2% |

### §7.6 stress targets: 6/11 met

| Policy | Target | Result | Met |
|---|---|---|---|
| Imperfect careful | Average T over the run 25-40 | 17.2 | **no** |
| Imperfect careful | Median peak T in days 29-35 55-75 | 68.8 | yes |
| Imperfect careful | Misses the stress goal in 10-15% of runs | 16.3% | **no** |
| Imperfect careful | S above 30 on >= 3 days of week 5 in >= 60% of runs | 69.7% | yes |
| Ideal careful | Average T 15-35 | 13.0 | **no** |
| Ideal careful | Meets the stress goal in >= 90% of runs | 95.2% | yes |
| Book-heavy | Average T 20-40 | 12.5 | **no** |
| Grinder | Average T 60-85 | 65.3 | yes |
| Grinder | L >= 40 on day 42 in >= 80% of runs | 95.8% | yes |
| Grinder | Fails the stress goal in >= 80% of runs | 99.4% | yes |
| Grinder | Median days at T = 100 <= 5 (no plateau) | 12 days | **no** |

### What moves L: events per run

Situation drivers (runway, rent due, crunch, loan open, pet deficit, sustained S, calm days) are not events and are not in this table.

| L event (sum per run, mean) | Imperfect careful | Ideal careful | Book-heavy | Grinder | Careless |
|---|---|---|---|---|---|
| book_milestone | -9.4 | -10.4 | -12.0 | +0.0 | -0.4 |
| brunch | +0.0 | +0.0 | +0.0 | +0.0 | -0.4 |
| her_deadline_missed | +3.3 | +3.1 | +0.0 | +4.0 | +2.7 |
| her_good_week | -3.9 | -5.0 | -5.9 | -0.5 | -1.3 |
| her_week_missed | +12.8 | +5.8 | +0.5 | +32.7 | +24.9 |
| loan_repaid | -0.1 | -0.0 | -0.3 | -0.0 | -0.4 |
| payment | -35.8 | -36.5 | -29.5 | -48.9 | -27.7 |
| payment_late | +8.0 | +8.3 | +6.1 | +11.9 | +5.8 |
| pe_switch | +5.0 | +5.0 | +5.0 | +5.0 | +5.0 |
| pet_bill_paid | -4.0 | -4.0 | -4.0 | -4.0 | -4.0 |
| pet_event_start | +8.0 | +8.0 | +8.0 | +8.0 | +8.0 |
| rent_paid | -5.0 | -5.0 | -5.0 | -5.0 | -5.0 |
| skip | -6.1 | -6.7 | -8.9 | -16.2 | +0.0 |
| tense_evening | +0.2 | +0.1 | +0.2 | +0.8 | +0.7 |
| urgent_declined | +1.3 | +1.2 | +2.1 | +1.6 | +1.2 |

### New S events (v0.5): sum per run

Borrowing's +10 S is applied directly and not listed.

| S event (sum per run, mean) | Imperfect careful | Ideal careful | Book-heavy | Grinder | Careless |
|---|---|---|---|---|---|
| payment_late | +8.0 | +8.3 | +6.1 | +11.9 | +5.8 |
| pet_ill | +6.0 | +6.0 | +6.0 | +6.0 | +6.0 |
| tense_evening | +0.6 | +0.2 | +0.7 | +2.5 | +2.2 |

## 4. Week 5: the convergence week

### The fixed events: met / refused / missed (share of all runs)

The urgent commission is "met" when it is delivered by the end of day 32 and "missed" when it is late or never delivered. The illness care is "missed" if any day of 30–33 is a pet-care deficit day. Her deadline evening is "missed" when he spends less than 2 h with her that evening. A run that ended with the parents before the event counts in none of the three.

| Policy | Client C's urgent commission (met / refused / missed) | The creature's illness care (days 30-33) (met / refused / missed) | Her deadline evening (day 33) (met / refused / missed) |
|---|---|---|---|
| Imperfect careful | 55% / 33% / 12% | 44% / 0% / 56% | 16% / 0% / 84% |
| Ideal careful | 59% / 30% / 10% | 100% / 0% / 0% | 23% / 0% / 77% |
| Book-heavy | 34% / 52% / 13% | 100% / 0% / 0% | 100% / 0% / 0% |
| Grinder | 27% / 39% / 34% | 12% / 0% / 88% | 1% / 0% / 99% |
| Careless | 0% / 30% / 70% | 16% / 0% / 84% | 33% / 0% / 67% |
| Greedy-optimal* | 70% / 16% / 13% | 0% / 0% / 100% | 0% / 0% / 100% |

### Declinable vs. always taken (client C's urgent commission)

| Policy | Accepts it (declinable) | Best | Good or better | Parents' ending | Stress goal met | Peak T d29-35 (median) |
|---|---|---|---|---|---|---|
| Imperfect careful | 67% | 7% → 4% | 11% → 9% | 0% → 0% | 84% → 80% | 69 → 80 |
| Ideal careful | 70% | 61% → 50% | 95% → 94% | 0% → 0% | 95% → 94% | 62 → 72 |
| Book-heavy | 48% | 53% → 62% | 53% → 62% | 4% → 4% | 72% → 73% | 50 → 54 |
| Grinder | 61% | 0% → 0% | 0% → 0% | 0% → 0% | 1% → 1% | 100 → 100 |
| Careless | 70% | 0% → 0% | 0% → 0% | 61% → 60% | 2% → 2% | 94 → 95 |
| Greedy-optimal* | 84% | 0% → 0% | 0% → 0% | 1% → 1% | 1% → 1% | 100 → 100 |

### Short-term stress S on each day of week 5 (median / 90th percentile)

End of day, before the night's sleep. Target (§7.6): imperfect careful has S above 30 on at least 3 days of week 5 in ≥ 60% of runs (last column).

| Policy | d29 | d30 | d31 | d32 | d33 | d34 | d35 | S > 30 on >= 3 days |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 4 / 8 | 38 / 48 | 42 / 57 | 42 / 58 | 34 / 55 | 8 / 38 | 0 / 27 | 70% |
| Ideal careful | 4 / 8 | 39 / 48 | 43 / 58 | 43 / 58 | 33 / 55 | 7 / 36 | 0 / 26 | 71% |
| Book-heavy | 0 / 2 | 30 / 37 | 22 / 38 | 13 / 31 | 0 / 17 | 0 / 0 | 0 / 0 | 12% |
| Grinder | 39 / 55 | 76 / 90 | 87 / 99 | 93 / 99 | 90 / 99 | 74 / 87 | 60 / 73 | 100% |
| Careless | 1 / 12 | 34 / 47 | 35 / 52 | 33 / 49 | 26 / 42 | 12 / 28 | 5 / 21 | 51% |
| Greedy-optimal* | 14 / 49 | 48 / 81 | 44 / 84 | 44 / 90 | 42 / 90 | 34 / 74 | 25 / 58 | 83% |

### Strain on her and the creature (§7.7), per run

"Weeks lost to tense evenings" = relationship weeks that would have been met if tense evenings had counted in full. "Busy days" = days with planned obligations over the busy-day threshold.

| Policy | Tense evenings | ...per week (wk1-6) | Weeks lost to tense evenings | Unsettled-creature days | Busy days | Relationship weeks missed |
|---|---|---|---|---|---|---|
| Imperfect careful | 0.20 | 0.00 / 0.00 / 0.00 / 0.00 / 0.09 / 0.10 | 0.03 | 2.2 | 12.2 | 2.14 |
| Ideal careful | 0.08 | 0.00 / 0.00 / 0.00 / 0.00 / 0.04 / 0.04 | 0.01 | 1.0 | 15.7 | 0.96 |
| Book-heavy | 0.25 | 0.00 / 0.00 / 0.00 / 0.00 / 0.07 / 0.18 | 0.08 | 1.9 | 7.9 | 0.09 |
| Grinder | 0.83 | 0.00 / 0.01 / 0.04 / 0.07 / 0.22 / 0.48 | 0.03 | 15.5 | 29.5 | 5.45 |
| Careless | 0.73 | 0.00 / 0.00 / 0.00 / 0.00 / 0.20 / 0.53 | 0.08 | 8.6 | 2.3 | 4.14 |
| Greedy-optimal* | 0.00 | 0.00 / 0.00 / 0.00 / 0.00 / 0.00 / 0.00 | 0.00 | 15.6 | 8.4 | 5.99 |

## 5. Money, stress, time: summary per policy

Means or shares over runs unless marked median. "End value" = cash + 0.9 × receivables − debts.

### With effects, story job declinable (main)

| Policy | Parents' ending (day, median) | via loan / floor | Crisis | Loan taken (repaid on time) | Lowest cash (median) | Low in d28-35 | End value median (p10 / p90) | Money good / okay / poor | Average T | Rel. weeks missed | Pet deficit days (weighted) | Book milestones | Book hours | Effects held | Paid hours | Jobs done | Jobs late | Story job taken |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 0% (41) | 0% / 0% | 32% | 2% (48%) | 277 | 65% | 2,412 (1,546 / 3,241) | 98% / 1% / 1% | 17 | 2.1 | 6.1 | 2.35 | 52 | 9.0 | 200 | 18.0 | 0.3 | 91% |
| Ideal careful | 0% (42) | 0% / 0% | 21% | 1% (57%) | 402 | 59% | 2,648 (1,897 / 3,426) | 100% / 0% / 0% | 13 | 1.0 | 0.0 | 2.61 | 55 | 9.1 | 192 | 18.5 | 0.2 | 92% |
| Book-heavy | 4% (41) | 0% / 4% | 78% | 20% (17%) | -276 | 92% | 885 (139 / 1,544) | 58% / 25% / 13% | 13 | 0.1 | 0.0 | 3.00 | 58 | 9.1 | 128 | 14.7 | 0.2 | 93% |
| Grinder | 0% (-) | 0% / 0% | 4% | 0% (50%) | 383 | 9% | 3,842 (2,643 / 4,928) | 100% / 0% / 0% | 65 | 5.5 | 18.5 | 0.00 | 0 | 7.3 | 351 | 23.8 | 1.3 | 96% |
| Careless | 61% (38) | 0% / 61% | 90% | 80% (5%) | -643 | 44% | -366 (-999 / 631) | 8% / 14% / 17% | 32 | 4.1 | 18.6 | 0.11 | 16 | 7.6 | 154 | 12.4 | 7.3 | 69% |
| Greedy-optimal* | 1% (38) | 0% / 1% | 13% | 2% (71%) | 308 | 18% | 3,562 (2,309 / 4,706) | 99% / 0% / 0% | 54 | 6.0 | 46.0 | 0.00 | 0 | 7.3 | 309 | 22.9 | 1.2 | 53% |

### With effects, story job always taken

| Policy | Parents' ending (day, median) | via loan / floor | Crisis | Loan taken (repaid on time) | Lowest cash (median) | Low in d28-35 | End value median (p10 / p90) | Money good / okay / poor | Average T | Rel. weeks missed | Pet deficit days (weighted) | Book milestones | Book hours | Effects held | Paid hours | Jobs done | Jobs late | Story job taken |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 0% (42) | 0% / 0% | 32% | 2% (44%) | 275 | 69% | 2,421 (1,557 / 3,266) | 98% / 1% / 1% | 17 | 2.1 | 6.1 | 2.28 | 51 | 8.9 | 201 | 17.9 | 0.4 | 100% |
| Ideal careful | 0% (42) | 0% / 0% | 20% | 1% (54%) | 401 | 61% | 2,664 (1,911 / 3,438) | 100% / 0% / 0% | 13 | 1.0 | 0.0 | 2.54 | 55 | 9.1 | 193 | 18.4 | 0.2 | 100% |
| Book-heavy | 3% (42) | 0% / 3% | 78% | 19% (17%) | -280 | 96% | 917 (170 / 1,590) | 60% / 24% / 13% | 12 | 0.1 | 0.0 | 3.00 | 58 | 9.1 | 130 | 14.6 | 0.2 | 100% |
| Grinder | 0% (-) | 0% / 0% | 4% | 0% (40%) | 382 | 10% | 3,809 (2,598 / 4,897) | 100% / 0% / 0% | 66 | 5.5 | 18.5 | 0.00 | 0 | 7.3 | 351 | 23.6 | 1.3 | 100% |
| Careless | 60% (38) | 0% / 59% | 91% | 81% (5%) | -640 | 51% | -362 (-968 / 630) | 8% / 14% / 18% | 32 | 4.2 | 18.7 | 0.10 | 16 | 7.6 | 155 | 12.1 | 7.2 | 100% |
| Greedy-optimal* | 1% (38) | 0% / 1% | 14% | 2% (67%) | 306 | 20% | 3,964 (2,561 / 5,194) | 99% / 0% / 0% | 49 | 6.0 | 46.0 | 0.00 | 0 | 7.2 | 311 | 23.5 | 1.0 | 100% |

### No effects (control), story job declinable

| Policy | Parents' ending (day, median) | via loan / floor | Crisis | Loan taken (repaid on time) | Lowest cash (median) | Low in d28-35 | End value median (p10 / p90) | Money good / okay / poor | Average T | Rel. weeks missed | Pet deficit days (weighted) | Book milestones | Book hours | Effects held | Paid hours | Jobs done | Jobs late | Story job taken |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 1% (41) | 0% / 1% | 40% | 5% (22%) | 144 | 75% | 1,853 (1,004 / 2,625) | 92% / 4% / 3% | 21 | 2.3 | 5.4 | 2.00 | 47 | 0.0 | 205 | 15.8 | 0.8 | 88% |
| Ideal careful | 0% (42) | 0% / 0% | 28% | 2% (27%) | 314 | 75% | 2,104 (1,404 / 2,826) | 98% / 1% / 2% | 16 | 1.0 | 0.0 | 2.33 | 52 | 0.0 | 196 | 16.2 | 0.7 | 89% |
| Book-heavy | 8% (41) | 0% / 8% | 86% | 36% (10%) | -354 | 92% | 631 (-110 / 1,239) | 38% / 29% / 24% | 17 | 0.2 | 0.0 | 3.00 | 59 | 0.0 | 130 | 13.4 | 1.0 | 93% |
| Grinder | 0% (-) | 0% / 0% | 4% | 0% (67%) | 722 | 23% | 2,946 (2,021 / 3,833) | 100% / 0% / 0% | 65 | 5.3 | 18.5 | 0.00 | 0 | 0.0 | 358 | 19.4 | 2.1 | 93% |
| Careless | 64% (38) | 1% / 63% | 95% | 86% (5%) | -604 | 42% | -381 (-842 / 380) | 2% / 15% / 19% | 32 | 4.2 | 17.7 | 0.07 | 16 | 0.0 | 155 | 11.9 | 7.0 | 69% |
| Greedy-optimal* | 0% (40) | 0% / 0% | 9% | 1% (32%) | 648 | 23% | 3,258 (2,159 / 4,281) | 99% / 0% / 1% | 50 | 6.0 | 46.0 | 0.00 | 0 | 0.0 | 328 | 21.0 | 1.5 | 50% |

### No effects (control), story job always taken

| Policy | Parents' ending (day, median) | via loan / floor | Crisis | Loan taken (repaid on time) | Lowest cash (median) | Low in d28-35 | End value median (p10 / p90) | Money good / okay / poor | Average T | Rel. weeks missed | Pet deficit days (weighted) | Book milestones | Book hours | Effects held | Paid hours | Jobs done | Jobs late | Story job taken |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 1% (42) | 0% / 1% | 40% | 4% (19%) | 145 | 80% | 1,888 (1,032 / 2,645) | 92% / 4% / 3% | 21 | 2.3 | 5.5 | 1.91 | 46 | 0.0 | 208 | 15.8 | 1.0 | 100% |
| Ideal careful | 0% (42) | 0% / 0% | 28% | 2% (30%) | 330 | 78% | 2,143 (1,419 / 2,868) | 98% / 1% / 1% | 17 | 1.0 | 0.0 | 2.22 | 50 | 0.0 | 199 | 16.2 | 0.7 | 100% |
| Book-heavy | 7% (41) | 0% / 7% | 85% | 33% (10%) | -354 | 96% | 659 (-73 / 1,282) | 41% / 29% / 23% | 17 | 0.2 | 0.0 | 3.00 | 59 | 0.0 | 132 | 13.3 | 1.0 | 100% |
| Grinder | 0% (-) | 0% / 0% | 4% | 0% (0%) | 718 | 24% | 2,911 (1,985 / 3,796) | 100% / 0% / 0% | 66 | 5.3 | 18.5 | 0.00 | 0 | 0.0 | 358 | 19.2 | 2.1 | 100% |
| Careless | 63% (39) | 0% / 62% | 95% | 86% (5%) | -592 | 49% | -378 (-828 / 384) | 2% / 15% / 20% | 33 | 4.2 | 17.7 | 0.07 | 16 | 0.0 | 155 | 11.6 | 6.9 | 100% |
| Greedy-optimal* | 0% (41) | 0% / 0% | 10% | 1% (36%) | 638 | 29% | 3,380 (2,309 / 4,328) | 100% / 0% / 0% | 50 | 6.0 | 46.0 | 0.00 | 0 | 0.0 | 336 | 21.0 | 2.3 | 100% |

### With effects, story job declinable, client C's urgent commission always taken (main policy table)

| Policy | Best | Good | Mixed | Hard | Parents | Good or better | Goal: pet | Goal: relationship | Goal: book | Goal: stress | Goal: finances | Most missed goal (share of all runs) | Book near-finished |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 4% | 5% | 46% | 44% | 0% | 9% | 34% | 26% | 30% | 80% | 98% | relationship (74%) | 38% |
| Ideal careful | 50% | 44% | 5% | 1% | 0% | 94% | 100% | 99% | 50% | 94% | 99% | book (50%) | 36% |
| Book-heavy | 62% | 0% | 34% | 1% | 4% | 62% | 100% | 99% | 100% | 73% | 68% | finances (28%) | 0% |
| Grinder | 0% | 0% | 0% | 100% | 0% | 0% | 0% | 0% | 0% | 1% | 100% | book (100%) | 0% |
| Careless | 0% | 0% | 0% | 40% | 60% | 0% | 0% | 0% | 0% | 2% | 9% | book (40%) | 0% |
| Greedy-optimal* | 0% | 0% | 0% | 99% | 1% | 0% | 0% | 0% | 0% | 1% | 99% | book (99%) | 0% |

| Policy | Money: good | Money: okay | Money: poor | Money: parents | Parents or poor | Loan taken | Loan after day 35 | Loan open on day 42 |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 98% | 1% | 1% | 0% | 1% | 2% | 2% | 1% |
| Ideal careful | 99% | 0% | 0% | 0% | 0% | 1% | 1% | 0% |
| Book-heavy | 68% | 16% | 12% | 4% | 16% | 21% | 20% | 12% |
| Grinder | 100% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| Careless | 9% | 13% | 17% | 60% | 78% | 80% | 74% | 17% |
| Greedy-optimal* | 99% | 0% | 0% | 1% | 1% | 2% | 1% | 0% |

### Feedback: the longest gap without a job payment (with effects)

v0.5 measure (§10.4): per run, the longest gap in days between job payments (the day-1 job and deposits included, pre-move invoices excluded), counting from day 1 and up to day 42. Target: imperfect careful ≤ 10 days in ≥ 80% of runs; the others are reported. Round 3's weekly measure is kept on the right for comparison.

| Policy | Median days delivery→payment | Longest gap (median) | Longest gap (p90) | Gap ≤ 10 days | Job payments wk1 | wk2 | wk3 | wk4 | wk5 | wk6 | Job payment every week (round-3 measure) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 7 | 8 | 12 | 82% | 1.8 | 2.3 | 2.3 | 2.6 | 3.7 | 3.0 | 76% |
| Ideal careful | 7 | 8 | 12 | 82% | 1.9 | 2.3 | 2.4 | 2.7 | 3.7 | 3.1 | 75% |
| Book-heavy | 7 | 9 | 15 | 65% | 1.6 | 1.5 | 1.5 | 2.1 | 3.5 | 3.0 | 58% |
| Grinder | 7 | 6 | 9 | 97% | 2.2 | 3.8 | 4.3 | 4.1 | 4.5 | 2.6 | 88% |
| Careless | 7 | 9 | 13 | 74% | 1.5 | 1.9 | 2.5 | 2.3 | 2.4 | 1.8 | 58% |
| Imperfect careful (story forced) | 7 | 8 | 12 | 81% | 1.8 | 2.2 | 2.3 | 2.6 | 3.8 | 3.0 | 75% |
| Ideal careful (story forced) | 7 | 8 | 12 | 81% | 1.9 | 2.3 | 2.3 | 2.6 | 3.7 | 3.1 | 73% |
| Book-heavy (story forced) | 7 | 9 | 15 | 64% | 1.6 | 1.4 | 1.5 | 2.1 | 3.6 | 3.0 | 56% |
| Grinder (story forced) | 7 | 6 | 9 | 96% | 2.2 | 3.8 | 4.2 | 4.1 | 4.5 | 2.5 | 87% |
| Careless (story forced) | 7 | 9 | 12 | 73% | 1.5 | 1.9 | 2.5 | 2.2 | 2.4 | 1.8 | 57% |

## 6. Acceptance targets (§10.5)

Main variant (with effects, story job declinable): **31 of 41 met.** The right-hand columns repeat the check with the story job always taken.

| Policy | Target | Result (declinable) | Met | Result (always taken) | Met |
|---|---|---|---|---|---|
| Imperfect careful | Finishes book ~40-50% | 42.8% | yes | 38.0% | **no** |
| Imperfect careful | Best ~35-45% | 6.6% | **no** | 5.8% | **no** |
| Imperfect careful | Good or better ~70-80% | 10.5% | **no** | 10.1% | **no** |
| Imperfect careful | Parents' ending <= 8% | 0.3% | yes | 0.2% | yes |
| Ideal careful | Parents' ending <= 2% | 0.1% | yes | 0.1% | yes |
| Book-heavy | Finishes book >= 95% | 100.0% | yes | 100.0% | yes |
| Book-heavy | Best ~45-55% | 53.3% | yes | 55.0% | **no** |
| Book-heavy | Good or better = best (good ending <= 2%) | 0.0% | yes | 0.0% | yes |
| Book-heavy | Parents' ending or poor finances 15-30% | 17.0% | yes | 15.7% | yes |
| Grinder | Finishes book ~0% (<= 2%) | 0.0% | yes | 0.0% | yes |
| Grinder | Best 0% | 0.0% | yes | 0.0% | yes |
| Grinder | Good or better <= 10% | 0.0% | yes | 0.0% | yes |
| Grinder | Parents' ending <= 5% | 0.0% | yes | 0.0% | yes |
| Careless | Finishes book ~0-5% | 0.0% | yes | 0.0% | yes |
| Careless | Best ~0% (<= 2%) | 0.0% | yes | 0.0% | yes |
| Careless | Good or better <= 10% | 0.0% | yes | 0.0% | yes |
| Careless | Parents' ending or poor finances >= 60% | 77.8% | yes | 77.9% | yes |
| Greedy-optimal* | Best 0% | 0.0% | yes | 0.0% | yes |
| Greedy-optimal* | Good or better 0% | 0.0% | yes | 0.0% | yes |
| Imperfect careful | Average T over the run 25-40 | 17.2 | **no** | 17.4 | **no** |
| Imperfect careful | Median peak T in days 29-35 55-75 | 68.8 | yes | 69.1 | yes |
| Imperfect careful | Misses the stress goal in 10-15% of runs | 16.3% | **no** | 16.4% | **no** |
| Imperfect careful | S above 30 on >= 3 days of week 5 in >= 60% of runs | 69.7% | yes | 70.0% | yes |
| Ideal careful | Average T 15-35 | 13.0 | **no** | 13.3 | **no** |
| Ideal careful | Meets the stress goal in >= 90% of runs | 95.2% | yes | 95.0% | yes |
| Book-heavy | Average T 20-40 | 12.5 | **no** | 12.4 | **no** |
| Grinder | Average T 60-85 | 65.3 | yes | 65.8 | yes |
| Grinder | L >= 40 on day 42 in >= 80% of runs | 95.8% | yes | 96.0% | yes |
| Grinder | Fails the stress goal in >= 80% of runs | 99.4% | yes | 99.4% | yes |
| Grinder | Median days at T = 100 <= 5 (no plateau) | 12 days | **no** | 12 days | **no** |
| Imperfect careful | Lowest cash in days 28-35 in >= 60% of runs | 65.3% | yes | 68.8% | yes |
| Imperfect careful | Holds 7-9 effects at the end | 9.0 | yes | 8.9 | yes |
| Effects | No single offered effect in > 70% of top-decile runs (any policy) | highest: specialist_niche for careful, 72% | **no** | highest: deposit_terms for careless, 74% | **no** |
| Imperfect careful | CAT tool picked 40-60% of the time when offered | 43% | yes | 43% | yes |
| Effects | No dead effects | nap_habit, sunday_brunch | **no** | nap_habit, night_owl, sunday_brunch | **no** |
| Effects | Every shop item bought by a value-based policy in >= 10% of runs | standing_desk below 10% | **no** | standing_desk below 10% | **no** |
| Imperfect careful | Effect boost: average +5-12% | +9.1% | yes | +9.0% | yes |
| Imperfect careful | Effect boost: last 5 workdays +10-20% | +10.5% | yes | +10.5% | yes |
| Imperfect careful | Feedback: longest gap without a job payment <= 10 days in >= 80% of runs | 82% | yes | 81% | yes |
| Imperfect careful | Story job accepted in >= 70% of runs (declinable) | 91% | yes | 100% | yes |
| Imperfect careful | Accepts client C's urgent commission in 50-80% of runs | 67% | yes | 67% | yes |

## 7. Cash charts

![Cash over time](charts/cash_over_time.png)

![Day of lowest cash](charts/lowest_cash_day.png)

## 8. Effects

### Offers by source, skips and effects held (per run, mean)

| Policy | Weekly | Work milestone | Book milestone | Shop buys | Skip rate | Skip rate: weekly / work / book | Held at end | Effect boost avg / last 5 workdays |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 5.0 | 1.04 | 2.35 | 1.79 | 15% | 10% / 18% / 22% | 9.0 | +9.1% / +10.5% |
| Ideal careful | 5.0 | 1.06 | 2.61 | 1.79 | 15% | 11% / 19% / 23% | 9.1 | +9.4% / +10.8% |
| Book-heavy | 5.0 | 0.86 | 3.00 | 2.00 | 20% | 21% / 51% / 9% | 9.1 | +2.3% / +0.9% |
| Grinder | 5.0 | 1.53 | 0.00 | 4.00 | 50% | 49% / 52% / - | 7.3 | +15.4% / +18.8% |
| Careless | 5.0 | 0.60 | 0.11 | 1.89 | 0% | 0% / 0% / 0% | 7.6 | +4.4% / +8.3% |
| Greedy-optimal* | 5.0 | 1.43 | 0.00 | 3.00 | 33% | 32% / 38% / - | 7.3 | +15.2% / +20.9% |

Targets: imperfect careful holds 7–9 (§8.1); its boost is +5–12% on average and +10–20% in the last 5 workdays (§8.2). "Effect boost" = the effects' multiplier on pay per paid hour (efficiency × throughput × rate effects), averaged over the hours worked. Careless never skips (it picks at random).

### Offered effects: pick rate when offered, and share of runs holding each

Left block: pick rate when the effect is one of the three offered. Right block: share of all runs holding it at the end / share of top-decile runs (by end value) that picked it from an offer.

| Effect | Category | pick: Imperfect careful | pick: Ideal careful | pick: Book-heavy | pick: Grinder | pick: Careless | pick: Greedy-optimal* | held all / top10: Imperfect careful | held all / top10: Ideal careful | held all / top10: Book-heavy | held all / top10: Grinder | held all / top10: Careless | held all / top10: Greedy-optimal* |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| deep_focus | efficiency 📖 | 30% | 27% | 45% | 37% | 33% | 58% | 21% / 29% | 19% / 25% | 31% / 30% | 20% / 24% | 16% / 14% | 29% / 28% |
| context_switcher | efficiency | 46% | 51% | 25% | 56% | 35% | 14% | 29% / 26% | 33% / 33% | 19% / 19% | 28% / 28% | 16% / 14% | 7% / 8% |
| morning_person | efficiency | 72% | 72% | 33% | 77% | 33% | 57% | 43% / 48% | 44% / 47% | 24% / 30% | 38% / 44% | 16% / 18% | 29% / 35% |
| night_owl | efficiency | 0% | 0% | 0% | 0% | 31% | 17% | 0% / 0% | 0% / 0% | 0% / 0% | 0% / 0% | 15% / 10% | 9% / 4% |
| pomodoro | efficiency | 90% | 91% | 44% | 0% | 33% | 0% | 52% / 50% | 53% / 54% | 31% / 30% | 0% / 0% | 15% / 15% | 0% / 0% |
| sunday_planning | efficiency | 40% | 39% | 11% | 77% | 33% | 66% | 25% / 26% | 25% / 24% | 9% / 14% | 37% / 49% | 16% / 20% | 32% / 34% |
| cat_tool | throughput | 43% | 44% | 0% | 97% | 35% | 93% | 29% / 28% | 30% / 28% | 0% / 0% | 44% / 54% | 17% / 14% | 42% / 40% |
| termbase | throughput | 3% | 3% | 0% | 38% | 33% | 37% | 2% / 2% | 2% / 2% | 0% / 1% | 19% / 12% | 15% / 12% | 18% / 16% |
| pe_veteran | throughput 📖 | 4% | 5% | 0% | 28% | 34% | 31% | 3% / 2% | 4% / 2% | 0% / 0% | 15% / 9% | 17% / 10% | 17% / 11% |
| direct_network | rate | 14% | 16% | 23% | 29% | 32% | 59% | 14% / 4% | 17% / 4% | 24% / 10% | 19% / 12% | 19% / 20% | 37% / 30% |
| specialist_niche | rate | 82% | 83% | 44% | 92% | 33% | 88% | 59% / 64% | 61% / 72% | 39% / 39% | 53% / 56% | 21% / 21% | 49% / 43% |
| rush_specialist | rate | 14% | 15% | 10% | 80% | 34% | 82% | 14% / 6% | 16% / 4% | 11% / 6% | 46% / 40% | 21% / 20% | 47% / 52% |
| loyal_client | rate | 9% | 10% | 17% | 14% | 33% | 31% | 9% / 6% | 11% / 4% | 17% / 8% | 10% / 6% | 20% / 14% | 20% / 10% |
| fast_invoicer | cash_flow | 36% | 31% | 58% | 0% | 33% | 0% | 32% / 15% | 29% / 12% | 54% / 52% | 0% / 0% | 20% / 16% | 0% / 0% |
| invoice_reminders | cash_flow | 17% | 14% | 19% | 0% | 32% | 0% | 16% / 10% | 15% / 9% | 19% / 14% | 0% / 0% | 20% / 22% | 0% / 0% |
| deposit_terms | cash_flow | 33% | 27% | 54% | 0% | 35% | 0% | 27% / 8% | 24% / 12% | 44% / 41% | 0% / 0% | 20% / 71% | 0% / 0% |
| side_class | cash_flow | 81% | 82% | 33% | 0% | 32% | 83% | 59% / 62% | 60% / 66% | 30% / 34% | 0% / 0% | 20% / 24% | 47% / 46% |
| frugal_cooking | cash_flow | 73% | 72% | 60% | 0% | 31% | 70% | 54% / 53% | 55% / 55% | 48% / 55% | 0% / 0% | 20% / 28% | 43% / 46% |
| morning_pages | stress | 39% | 38% | 82% | 0% | 33% | 0% | 34% / 34% | 34% / 30% | 60% / 60% | 0% / 0% | 19% / 20% | 0% / 0% |
| nap_habit | stress | 0% | 0% | 0% | 0% | 33% | 0% | 0% / 0% | 0% / 0% | 0% / 0% | 0% / 0% | 20% / 19% | 0% / 0% |
| boundaries | stress | 0% | 0% | 89% | 0% | 32% | 0% | 0% / 0% | 0% / 0% | 65% / 59% | 0% / 0% | 20% / 22% | 0% / 0% |
| shared_calendar | her | 12% | 13% | 0% | 0% | 36% | 0% | 12% / 10% | 13% / 11% | 0% / 0% | 0% / 0% | 22% / 18% | 0% / 0% |
| sunday_brunch | her | 0% | 0% | 0% | 0% | 35% | 0% | 0% / 0% | 0% / 0% | 0% / 0% | 0% / 0% | 21% / 19% | 0% / 0% |
| quiet_company | her 📖 | 15% | 15% | 0% | 0% | 35% | 0% | 15% / 16% | 15% / 17% | 0% / 0% | 0% / 0% | 21% / 21% | 0% / 0% |
| evening_walks | her | 18% | 18% | 6% | 0% | 33% | 0% | 17% / 18% | 17% / 19% | 7% / 6% | 0% / 0% | 20% / 20% | 0% / 0% |
| walk_routine | pet | 61% | 64% | 84% | 0% | 36% | 0% | 46% / 41% | 49% / 47% | 63% / 58% | 0% / 0% | 21% / 20% | 0% / 0% |
| reading_aloud | pet 📖 | 57% | 55% | 36% | 0% | 32% | 0% | 47% / 50% | 47% / 52% | 31% / 28% | 0% / 0% | 20% / 22% | 0% / 0% |
| neighbor_sitter | pet | 15% | 15% | 15% | 0% | 34% | 0% | 14% / 16% | 14% / 14% | 16% / 16% | 0% / 0% | 21% / 23% | 0% / 0% |
| margin_notes | book 📖 | 2% | 2% | 28% | 0% | 34% | 0% | 2% / 0% | 2% / 2% | 25% / 24% | 0% / 0% | 21% / 17% | 0% / 0% |
| writing_group | book 📖 | 52% | 50% | 57% | 0% | 34% | 0% | 42% / 41% | 42% / 35% | 42% / 41% | 0% / 0% | 20% / 19% | 0% / 0% |

### Shop items: share of runs that bought each

Value-based policies buy when the item's estimated value exceeds its price (§8.5), keeping a cash reserve. Careless buys at random.

| Item | Category | Price | Imperfect careful | Ideal careful | Book-heavy | Grinder | Careless | Greedy-optimal* |
|---|---|---|---|---|---|---|---|---|
| coworking | efficiency | $0 + $60/wk | 0% | 0% | 0% | 100% | 33% | 100% |
| headphones | efficiency | $120 | 100% | 100% | 100% | 100% | 31% | 100% |
| second_monitor | throughput | $180 | 80% | 79% | 0% | 100% | 31% | 100% |
| standing_desk | stress | $150 | 0% | 0% | 0% | 0% | 32% | 0% |
| puppy_class | pet | $60 | 0% | 0% | 100% | 0% | 32% | 0% |
| sturdy_toys | pet | $40 | 0% | 0% | 0% | 100% | 31% | 0% |

**Dead effects** (held by no run of any policy, or picked < 10% of the time when offered by every value-based policy): nap_habit, sunday_brunch.

**Shop items no value-based policy buys in ≥ 10% of runs:** standing_desk.

### Synergies: share of runs holding both effects

| Policy | quiet_house | first_audience | steady_hands |
|---|---|---|---|
| Imperfect careful | 21% | 21% | 0% |
| Ideal careful | 19% | 22% | 0% |
| Book-heavy | 31% | 18% | 0% |
| Grinder | 20% | 0% | 2% |
| Careless | 5% | 4% | 3% |
| Greedy-optimal* | 29% | 0% | 3% |

### Cap hits: share of runs where a category's summed bonus went over its cap at least once

| Policy | efficiency (cap +40%) | throughput (cap +15%) | rate (cap +25%) | stress_relief (cap +30%) | book (cap +20%) |
|---|---|---|---|---|---|
| Imperfect careful | 0% | 1% | 0% | 61% | 0% |
| Ideal careful | 0% | 1% | 0% | 61% | 0% |
| Book-heavy | 0% | 0% | 0% | 74% | 1% |
| Grinder | 0% | 9% | 0% | 0% | 0% |
| Careless | 0% | 4% | 0% | 33% | 0% |
| Greedy-optimal* | 0% | 8% | 0% | 0% | 0% |

### Combos over-represented in the top decile (lift = share in top 10% / share overall)

| Policy | Top combos |
|---|---|
| Imperfect careful | deep_focus+morning_person (×1.79), deep_focus+morning_pages (×1.68), neighbor_sitter+writing_group (×1.62) |
| Ideal careful | deep_focus+pomodoro (×1.63), deep_focus+specialist_niche (×1.57), evening_walks+morning_person (×1.52) |
| Book-heavy | morning_person+side_class (×1.69), morning_person+pomodoro (×1.50), headphones+sunday_planning (×1.50) |
| Grinder | cat_tool+morning_person (×1.68), deep_focus+sunday_planning (×1.63), context_switcher+sunday_planning (×1.54) |
| Careless | deposit_terms+sturdy_toys (×3.85), deposit_terms+second_monitor (×3.73), deposit_terms+puppy_class (×3.65) |
| Greedy-optimal* | morning_person+rush_specialist (×1.44), rush_specialist+sunday_planning (×1.39), direct_network+morning_person (×1.39) |

## 9. Regular clients, the story job and imperfect careful's slips

Jobs accepted per run from each regular client (B includes the day-1 job; A includes the story job).

| Policy | Client A jobs | Client B jobs | Client C jobs | Story job taken | Story job declined |
|---|---|---|---|---|---|
| Imperfect careful | 3.2 | 3.8 | 1.4 | 91% | 9% |
| Ideal careful | 3.0 | 4.1 | 1.4 | 92% | 8% |
| Book-heavy | 2.4 | 3.7 | 0.9 | 93% | 7% |
| Grinder | 4.1 | 3.9 | 1.9 | 96% | 4% |
| Careless | 3.4 | 3.6 | 2.1 | 69% | 31% |
| Greedy-optimal* | 3.1 | 5.8 | 2.8 | 53% | 47% |
| Imperfect careful (story forced) | 3.3 | 3.7 | 1.4 | 100% | 0% |
| Ideal careful (story forced) | 3.1 | 4.0 | 1.4 | 100% | 0% |
| Book-heavy (story forced) | 2.5 | 3.7 | 0.9 | 100% | 0% |
| Grinder (story forced) | 4.2 | 3.9 | 1.9 | 100% | 0% |
| Careless (story forced) | 3.9 | 3.6 | 2.1 | 100% | 0% |
| Greedy-optimal* (story forced) | 3.9 | 5.8 | 2.7 | 100% | 0% |

**Imperfect careful's slips per run (main variant):** 4.32 skipped evenings with her, 4.13 days with 0.5 h less pet care, 0.80 jobs accepted that didn't fit.

## 10. Failure and trap analysis (§10.7)

Main variant (with effects, story job declinable). Every player policy; greedy-optimal is left out.

### 10.1 Why parents' endings happen

**Imperfect careful:** 6 parents' endings (0% of runs). First-crisis causes: rent day 67%, running costs, no income 17%, late payment 17%. Median cash on the first 8 days from the first crisis: -256, 231, 521, 714, 612, 482, 508, -249.

| Most common chains (median days) | Share of parents' runs | Share of all runs |
|---|---|---|
| first crisis: rent day (d31) → rent_late (d31) → early_payment (d38) → borrow (d38) → parents: floor (d42) | 67% | 0% |
| first crisis: late payment (d32) → early_payment (d32) → borrow (d33) → parents: floor (d41) | 17% | 0% |
| first crisis: running costs, no income (d33) → early_payment (d33) → borrow (d35) → parents: floor (d39) | 17% | 0% |

**Ideal careful:** 1 parents' endings (0% of runs). First-crisis causes: rent day 100%. Median cash on the first 8 days from the first crisis: -420, 1,133, 1,777, 1,726, 1,675, 1,624, 1,573, -53.

| Most common chains (median days) | Share of parents' runs | Share of all runs |
|---|---|---|
| first crisis: rent day (d31) → rent_late (d31) → early_payment (d38) → borrow (d39) → parents: floor (d42) | 100% | 0% |

**Book-heavy:** 72 parents' endings (4% of runs). First-crisis causes: rent day 93%, running costs, no income 4%, late payment 3%. Median cash on the first 8 days from the first crisis: -884, 508, 1,139, 1,118, 1,074, 1,027, 1,006, -540.

| Most common chains (median days) | Share of parents' runs | Share of all runs |
|---|---|---|
| first crisis: rent day (d31) → rent_late (d31) → early_payment (d38) → borrow (d38) → parents: floor (d42) | 93% | 3% |
| first crisis: running costs, no income (d33) → early_payment (d33) → borrow (d33) → parents: floor (d39) | 4% | 0% |
| first crisis: late payment (d33) → early_payment (d33) → borrow (d35) → parents: floor (d40) | 1% | 0% |
| first crisis: late payment (d32) → early_payment (d32) → borrow (d34) → parents: loan (d41) | 1% | 0% |

**Grinder:** no parents' endings.

**Careless:** 1220 parents' endings (61% of runs). First-crisis causes: rent day 89%, urgent commission late 5%, pet illness bill 2%, running costs, no income 2%, late payment 1%, illness day 0%. Median cash on the first 8 days from the first crisis: -644, 688, 877, 825, 767, 757, 741, -811.

| Most common chains (median days) | Share of parents' runs | Share of all runs |
|---|---|---|
| first crisis: rent day (d31) → rent_late (d31) → early_payment (d38) → borrow (d38) → parents: floor (d38) | 64% | 39% |
| first crisis: rent day (d31) → rent_late (d31) → borrow (d38) → parents: floor (d38) | 25% | 15% |
| first crisis: urgent commission late (d32) → early_payment (d32) → borrow (d35) → parents: floor (d39) | 4% | 2% |
| first crisis: pet illness bill (d30) → early_payment (d30) → rent_late (d31) → borrow (d32) → parents: floor (d38) | 2% | 1% |
| first crisis: urgent commission late (d33) → borrow (d33) → parents: floor (d37) | 1% | 1% |

### 10.2 Where the game is hardest: the week each goal is lost for good

Share of all runs that lose each goal for good in each week. Lost for good: pet = the deficit day that takes the weighted count above 4; relationship = the second missed week, or a second missed week in a row (or the loan coming due unpaid); book = the day the remaining work no longer fits the policy's own book hours at base speed (or day 42); stress = the 7th day with T > 70, or the first day of the final stretch with L > 40 (or day 42 if only the day-36–42 average fails); finances = the parents' day, the day the debt still open on day 42 was taken, or the first day of the final stretch below the $750 money value.

**Imperfect careful.** Hardest days: day 35 (0.52 goals per run); day 28 (0.20 goals per run); day 30 (0.14 goals per run).

| Goal lost in | wk1 | wk2 | wk3 | wk4 | wk5 | wk6 | Total |
|---|---|---|---|---|---|---|---|
| pet | 0% | 2% | 6% | 8% | 37% | 9% | 62% |
| relationship | 0% | 4% | 6% | 18% | 43% | 3% | 74% |
| book | 0% | 3% | 11% | 6% | 27% | 11% | 57% |
| stress | 0% | 0% | 0% | 1% | 12% | 3% | 16% |
| finances | 0% | 0% | 0% | 0% | 0% | 2% | 2% |

**Ideal careful.** Hardest days: day 35 (0.06 goals per run); day 30 (0.04 goals per run); day 31 (0.04 goals per run).

| Goal lost in | wk1 | wk2 | wk3 | wk4 | wk5 | wk6 | Total |
|---|---|---|---|---|---|---|---|
| pet | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| relationship | 0% | 0% | 0% | 0% | 0% | 1% | 1% |
| book | 0% | 0% | 5% | 2% | 23% | 8% | 38% |
| stress | 0% | 0% | 0% | 0% | 4% | 1% | 5% |
| finances | 0% | 0% | 0% | 0% | 0% | 0% | 0% |

**Book-heavy.** Hardest days: day 42 (0.11 goals per run); day 31 (0.10 goals per run); day 30 (0.10 goals per run).

| Goal lost in | wk1 | wk2 | wk3 | wk4 | wk5 | wk6 | Total |
|---|---|---|---|---|---|---|---|
| pet | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| relationship | 0% | 0% | 0% | 0% | 0% | 1% | 1% |
| book | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| stress | 0% | 0% | 0% | 0% | 24% | 5% | 28% |
| finances | 0% | 0% | 0% | 0% | 12% | 29% | 42% |

**Grinder.** Hardest days: day 1 (1.00 goals per run); day 14 (0.79 goals per run); day 21 (0.22 goals per run).

| Goal lost in | wk1 | wk2 | wk3 | wk4 | wk5 | wk6 | Total |
|---|---|---|---|---|---|---|---|
| pet | 10% | 61% | 25% | 3% | 0% | 0% | 100% |
| relationship | 0% | 72% | 20% | 8% | 0% | 0% | 100% |
| book | 100% | 0% | 0% | 0% | 0% | 0% | 100% |
| stress | 0% | 1% | 11% | 10% | 66% | 10% | 99% |
| finances | 0% | 0% | 0% | 0% | 0% | 0% | 0% |

**Careless.** Hardest days: day 1 (1.00 goals per run); day 14 (0.45 goals per run); day 28 (0.40 goals per run).

| Goal lost in | wk1 | wk2 | wk3 | wk4 | wk5 | wk6 | Total |
|---|---|---|---|---|---|---|---|
| pet | 10% | 62% | 24% | 3% | 1% | 0% | 100% |
| relationship | 0% | 37% | 30% | 26% | 6% | 0% | 100% |
| book | 100% | 0% | 0% | 0% | 0% | 0% | 100% |
| stress | 0% | 0% | 0% | 16% | 80% | 2% | 98% |
| finances | 0% | 0% | 0% | 0% | 9% | 83% | 92% |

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
| `high_T_high_L` | 19% | 16% | 32 | 64% / 2% | 74% / 2% | 66% / 2% | 65% / 2% | 63% / 2% | 63% / 2% | day_off |
| `broke_with_loan` | 1% | 0% | 40 | 100% / 0% | - | - | - | - | - | - |
| `tense_two_weeks` | 2% | 0% | 42 | - / - | - | - | - | - | - | - |
| `two_deadlines_behind` | 1% | 1% | 36 | 100% / 0% | - | - | - | - | - | - |
| `spiral` | 9% | 0% | 35 | - / - | - | - | - | - | - | - |
| `long_high` | 33% | 19% | 33 | 27% / 3% | 30% / 2% | 27% / 3% | 27% / 3% | 27% / 3% | 23% / 2% | day_off |
| `rent_deferred` | 28% | 28% | 31 | 100% / 8% | 100% / 6% | 100% / 8% | 100% / 8% | 100% / 8% | 100% / 8% | skip_book |
| `cash_low` | 40% | 31% | 31 | 99% / 11% | 99% / 11% | 99% / 12% | 100% / 11% | 99% / 11% | 99% / 11% | early_payment |

**Ideal careful** (each cell: recovered within 7 days / good-or-better ending)

| State | Entered | Entered before d35 | Entry day (median) | No rescue | day off | decline jobs | early payment | her evening | skip book | Best action |
|---|---|---|---|---|---|---|---|---|---|---|
| `high_T_high_L` | 7% | 6% | 30 | 64% / 35% | 73% / 39% | 64% / 35% | 65% / 34% | 62% / 34% | 63% / 34% | day_off |
| `broke_with_loan` | 0% | 0% | 40 | - / - | - | - | - | - | - | - |
| `tense_two_weeks` | 1% | 0% | 42 | - / - | - | - | - | - | - | - |
| `two_deadlines_behind` | 0% | 0% | 32 | 100% / 50% | - | - | - | - | - | - |
| `spiral` | 3% | 0% | 35 | - / - | - | - | - | - | - | - |
| `long_high` | 12% | 7% | 34 | 26% / 38% | 30% / 41% | 24% / 40% | 26% / 38% | 26% / 38% | 21% / 36% | day_off |
| `rent_deferred` | 18% | 18% | 31 | 100% / 79% | 100% / 80% | 100% / 76% | 100% / 79% | 100% / 79% | 100% / 78% | skip_book |
| `cash_low` | 32% | 27% | 31 | 99% / 95% | 99% / 95% | 99% / 94% | 100% / 96% | 99% / 95% | 99% / 95% | early_payment |

**Book-heavy** (each cell: recovered within 7 days / good-or-better ending)

| State | Entered | Entered before d35 | Entry day (median) | No rescue | day off | decline jobs | early payment | her evening | skip book | Best action |
|---|---|---|---|---|---|---|---|---|---|---|
| `high_T_high_L` | 21% | 18% | 30 | 73% / 11% | 76% / 10% | 75% / 8% | 74% / 9% | 72% / 11% | 73% / 11% | day_off |
| `broke_with_loan` | 16% | 0% | 40 | 0% / 0% | - | - | - | - | - | - |
| `tense_two_weeks` | 3% | 0% | 42 | - / - | - | - | - | - | - | - |
| `two_deadlines_behind` | 0% | 0% | - | - / - | - | - | - | - | - | - |
| `spiral` | 7% | 0% | 35 | - / - | - | - | - | - | - | - |
| `long_high` **TRAP** | 35% | 28% | 30 | 12% / 13% | 12% / 12% | 11% / 8% | 14% / 11% | 12% / 13% | 12% / 13% | early_payment |
| `rent_deferred` | 73% | 73% | 31 | 100% / 40% | 100% / 30% | 100% / 27% | 100% / 38% | 100% / 40% | 100% / 40% | skip_book |
| `cash_low` | 74% | 31% | 36 | 91% / 66% | 91% / 63% | 92% / 55% | 96% / 65% | 91% / 66% | 91% / 66% | early_payment |

**Grinder** (each cell: recovered within 7 days / good-or-better ending)

| State | Entered | Entered before d35 | Entry day (median) | No rescue | day off | decline jobs | early payment | her evening | skip book | Best action |
|---|---|---|---|---|---|---|---|---|---|---|
| `high_T_high_L` | 98% | 81% | 32 | 11% / 0% | 15% / 0% | 20% / 0% | 10% / 0% | 11% / 0% | 11% / 0% | decline_jobs |
| `broke_with_loan` | 0% | 0% | 41 | - / - | - | - | - | - | - | - |
| `tense_two_weeks` | 11% | 1% | 42 | 82% / 0% | 77% / 0% | 77% / 0% | 82% / 0% | 82% / 0% | 82% / 0% | skip_book |
| `two_deadlines_behind` | 9% | 6% | 33 | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | skip_book |
| `spiral` | 56% | 10% | 35 | 79% / 0% | 81% / 0% | 82% / 0% | 79% / 0% | 76% / 0% | 79% / 0% | decline_jobs |
| `long_high` **TRAP** | 98% | 81% | 32 | 7% / 0% | 8% / 0% | 7% / 0% | 6% / 0% | 6% / 0% | 7% / 0% | day_off |
| `rent_deferred` | 3% | 3% | 31 | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | skip_book |
| `cash_low` | 36% | 36% | 5 | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | 100% / 0% | skip_book |

**Careless** (each cell: recovered within 7 days / good-or-better ending)

| State | Entered | Entered before d35 | Entry day (median) | No rescue | day off | decline jobs | early payment | her evening | skip book | Best action |
|---|---|---|---|---|---|---|---|---|---|---|
| `high_T_high_L` | 92% | 81% | 30 | 23% / 0% | 33% / 0% | 25% / 0% | 24% / 0% | 25% / 0% | 20% / 0% | day_off |
| `broke_with_loan` | 77% | 3% | 38 | 29% / 0% | 29% / 0% | 31% / 0% | 28% / 0% | 29% / 0% | 31% / 0% | skip_book |
| `tense_two_weeks` | 3% | 0% | 42 | - / - | - | - | - | - | - | - |
| `two_deadlines_behind` | 100% | 100% | 12 | 36% / 0% | 24% / 0% | 47% / 0% | 36% / 0% | 36% / 0% | 36% / 0% | decline_jobs |
| `spiral` | 32% | 0% | 35 | - / - | - | - | - | - | - | - |
| `long_high` **TRAP** | 99% | 93% | 30 | 2% / 0% | 2% / 0% | 2% / 0% | 2% / 0% | 2% / 0% | 2% / 0% | her_evening |
| `rent_deferred` | 76% | 76% | 31 | 99% / 0% | 99% / 0% | 99% / 0% | 99% / 0% | 99% / 0% | 99% / 0% | skip_book |
| `cash_low` | 56% | 34% | 32 | 94% / 0% | 95% / 0% | 94% / 0% | 97% / 0% | 95% / 0% | 94% / 0% | early_payment |

### 10.4 Traps found

| Policy | State | Entered before d35 | Entry day (median) | Recovery: none / best rescue | Best action | Good+ with best action |
|---|---|---|---|---|---|---|
| Book-heavy | `long_high` | 28% | 30 | 12% / 14% | early_payment | 11% |
| Grinder | `long_high` | 81% | 32 | 7% / 8% | day_off | 0% |
| Careless | `long_high` | 93% | 30 | 2% / 2% | her_evening | 0% |

## 11. Sensitivity

Each parameter at its low / baseline / high value (±25% unless stated), all else at the tuned config, with effects and the story job declinable, 2,000 seeds per point. Sorted by the largest change in any player policy's parents' / best / good-or-better / stress-goal-missed share. NET is fixed (§4) and shown as a reference row only. "Stress missed" = share of runs missing the stress goal.

| Parameter | Max swing | Imp. careful best | Imp. careful good+ | Imp. careful stress missed | Imp. careful finishes book | Ideal careful stress missed | Book-heavy best | Book-heavy parents/poor | Grinder stress missed | Careless parents/poor |
|---|---|---|---|---|---|---|---|---|---|---|
| book remaining hours H (-25% / +25%) | 55 pp | 14% / 7% / 0% | 15% / 11% / 10% | 13% / 16% / 19% | 87% / 43% / 3% | 4% / 5% / 6% | 55% / 53% / 52% | 17% / 17% / 17% | 99% / 99% / 99% | 77% / 78% / 78% |
| busy-day threshold (-25% / +25%) | 52 pp | 1% / 7% / 40% | 2% / 11% / 63% | 36% / 16% / 7% | 36% / 43% / 48% | 13% / 5% / 4% | 52% / 53% / 54% | 18% / 17% / 17% | 100% / 99% / 95% | 79% / 78% / 77% |
| rent (-25% / +25%) | 38 pp | 7% / 7% / 5% | 11% / 11% / 8% | 6% / 16% / 34% | 46% / 43% / 38% | 1% / 5% / 18% | 82% / 53% / 20% | 5% / 17% / 44% | 99% / 99% / 99% | 55% / 78% / 91% |
| starting cash (-25% / +25%) | 36 pp | 5% / 7% / 7% | 9% / 11% / 11% | 32% / 16% / 6% | 39% / 43% / 46% | 17% / 5% / 1% | 21% / 53% / 82% | 42% / 17% / 5% | 100% / 99% / 99% | 90% / 78% / 57% |
| effect sizes (-25% / +25%) | 22 pp | 6% / 7% / 8% | 11% / 11% / 11% | 17% / 16% / 11% | 38% / 43% / 66% | 6% / 5% / 4% | 47% / 53% / 62% | 23% / 17% / 13% | 100% / 99% / 99% | 82% / 78% / 74% |
| L load: her crunch (-25% / +25%) | 15 pp | 7% / 7% / 6% | 11% / 11% / 9% | 9% / 16% / 31% | 45% / 43% / 39% | 3% / 5% / 11% | 55% / 53% / 50% | 16% / 17% / 18% | 98% / 99% / 100% | 76% / 78% / 80% |
| finance-good bar (-25% / +25%) | 11 pp | 7% / 7% / 7% | 11% / 11% / 11% | 16% / 16% / 16% | 43% / 43% / 43% | 5% / 5% / 5% | 63% / 53% / 42% | 17% / 17% / 17% | 99% / 99% / 99% | 78% / 78% / 78% |
| week 5: commission words (-25% / +25%) | 10 pp | 7% / 7% / 7% | 11% / 11% / 11% | 15% / 16% / 17% | 46% / 43% / 46% | 5% / 5% / 5% | 56% / 53% / 44% | 16% / 17% / 19% | 99% / 99% / 100% | 78% / 78% / 78% |
| S sleep-recovery shares (-25% / +25%) | 7 pp | 6% / 7% / 7% | 9% / 11% / 11% | 23% / 16% / 13% | 40% / 43% / 45% | 9% / 5% / 4% | 53% / 53% / 54% | 17% / 17% / 17% | 100% / 99% / 93% | 78% / 78% / 77% |
| L load: rent (-25% / +25%) | 6 pp | 7% / 7% / 6% | 11% / 11% / 10% | 14% / 16% / 18% | 44% / 43% / 42% | 3% / 5% / 7% | 56% / 53% / 51% | 16% / 17% / 19% | 99% / 99% / 99% | 77% / 78% / 78% |
| regular-client job rate (-25% / +25%) | 6 pp | 6% / 7% / 6% | 10% / 11% / 10% | 19% / 16% / 15% | 45% / 43% / 43% | 7% / 5% / 4% | 47% / 53% / 59% | 21% / 17% / 14% | 99% / 99% / 100% | 79% / 78% / 76% |
| random offer rate (-25% / +25%) | 6 pp | 8% / 7% / 5% | 12% / 11% / 10% | 17% / 16% / 16% | 48% / 43% / 38% | 6% / 5% / 5% | 48% / 53% / 58% | 20% / 17% / 16% | 98% / 99% / 100% | 78% / 78% / 77% |
| transformation-bill odds (-25% / +25%) | 5 pp | 7% / 7% / 6% | 11% / 11% / 10% | 15% / 16% / 17% | 43% / 43% / 43% | 4% / 5% / 5% | 56% / 53% / 51% | 15% / 17% / 18% | 99% / 99% / 99% | 73% / 78% / 80% |
| payment delays (client types) (-25% / +25%) | 4 pp | 6% / 7% / 6% | 11% / 11% / 10% | 14% / 16% / 20% | 44% / 43% / 43% | 4% / 5% / 8% | 57% / 53% / 50% | 14% / 17% / 21% | 99% / 99% / 99% | 75% / 78% / 80% |
| L relief: payment (-25% / +25%) | 4 pp | 6% / 7% / 7% | 10% / 11% / 11% | 20% / 16% / 14% | 42% / 43% / 44% | 6% / 5% / 4% | 52% / 53% / 54% | 17% / 17% / 17% | 100% / 99% / 99% | 78% / 78% / 77% |
| regular-client rate bonus (-25% / +25%) | 4 pp | 6% / 7% / 7% | 10% / 11% / 11% | 18% / 16% / 15% | 43% / 43% / 43% | 6% / 5% / 5% | 50% / 53% / 57% | 19% / 17% / 15% | 99% / 99% / 99% | 79% / 78% / 76% |
| story job size (-25% / +25%) | 3 pp | 6% / 7% / 6% | 11% / 11% / 10% | 16% / 16% / 15% | 44% / 43% / 40% | 5% / 5% / 5% | 52% / 53% / 56% | 18% / 17% / 16% | 100% / 99% / 100% | 78% / 78% / 77% |
| week 5: illness care hours (-25% / +25%) | 3 pp | 8% / 7% / 5% | 13% / 11% / 10% | 13% / 16% / 19% | 45% / 43% / 40% | 4% / 5% / 6% | 54% / 53% / 52% | 16% / 17% / 18% | 99% / 99% / 99% | 77% / 78% / 78% |
| L load: runway (-25% / +25%) | 2 pp | 7% / 7% / 6% | 11% / 11% / 10% | 15% / 16% / 18% | 43% / 43% / 42% | 5% / 5% / 6% | 54% / 53% / 53% | 17% / 17% / 17% | 99% / 99% / 99% | 78% / 78% / 78% |
| parents'-ending cash floor (-25% / +25%) | 2 pp | 7% / 7% / 7% | 11% / 11% / 11% | 16% / 16% / 16% | 43% / 43% / 43% | 5% / 5% / 5% | 53% / 53% / 53% | 17% / 17% / 17% | 99% / 99% / 99% | 78% / 78% / 78% |
| loan cap (-25% / +25%) | 2 pp | 7% / 7% / 7% | 11% / 11% / 11% | 16% / 16% / 16% | 43% / 43% / 43% | 5% / 5% / 5% | 53% / 53% / 53% | 17% / 17% / 17% | 99% / 99% / 99% | 78% / 78% / 78% |
| late-payment share (-25% / +25%) | 2 pp | 7% / 7% / 6% | 11% / 11% / 10% | 14% / 16% / 18% | 43% / 43% / 42% | 4% / 5% / 6% | 54% / 53% / 52% | 16% / 17% / 18% | 99% / 99% / 100% | 77% / 78% / 78% |
| PE share (-25% / +25%) | 2 pp | 6% / 7% / 6% | 9% / 11% / 10% | 16% / 16% / 16% | 43% / 43% / 42% | 6% / 5% / 6% | 55% / 53% / 51% | 17% / 17% / 18% | 100% / 99% / 99% | 76% / 78% / 79% |
| week 5: broken-night hours (-25% / +25%) | 2 pp | 7% / 7% / 6% | 11% / 11% / 10% | 15% / 16% / 18% | 45% / 43% / 41% | 5% / 5% / 6% | 54% / 53% / 52% | 16% / 17% / 18% | 99% / 99% / 99% | 77% / 78% / 78% |
| skip reward (-25% / +25%) | 2 pp | 7% / 7% / 7% | 10% / 11% / 11% | 18% / 16% / 15% | 43% / 43% / 43% | 5% / 5% / 5% | 53% / 53% / 53% | 17% / 17% / 17% | 100% / 99% / 99% | 78% / 78% / 78% |
| regular-client payment days (-25% / +25%) | 2 pp | 7% / 7% / 6% | 11% / 11% / 10% | 15% / 16% / 18% | 43% / 43% / 43% | 4% / 5% / 6% | 55% / 53% / 52% | 16% / 17% / 19% | 100% / 99% / 99% | 77% / 78% / 78% |
| L relief: book milestone (-25% / +25%) | 1 pp | 6% / 7% / 7% | 10% / 11% / 11% | 17% / 16% / 15% | 42% / 43% / 43% | 5% / 5% / 5% | 53% / 53% / 53% | 17% / 17% / 17% | 99% / 99% / 99% | 78% / 78% / 78% |
| conversion threshold (-25% / +25%) | 1 pp | 7% / 7% / 7% | 10% / 11% / 11% | 17% / 16% / 16% | 43% / 43% / 43% | 5% / 5% / 5% | 53% / 53% / 53% | 17% / 17% / 17% | 100% / 99% / 99% | 78% / 78% / 78% |
| L relief: good week (-25% / +25%) | 1 pp | 7% / 7% / 7% | 10% / 11% / 11% | 17% / 16% / 16% | 43% / 43% / 43% | 5% / 5% / 5% | 53% / 53% / 53% | 17% / 17% / 17% | 99% / 99% / 99% | 78% / 78% / 78% |
| leisure cap (-25% / +25%) | 0 pp | 6% / 7% / 7% | 10% / 11% / 11% | 17% / 16% / 16% | 42% / 43% / 43% | 5% / 5% / 5% | 53% / 53% / 53% | 17% / 17% / 17% | 100% / 99% / 99% | 78% / 78% / 77% |
| L load: loan (-25% / +25%) | 0 pp | 7% / 7% / 7% | 11% / 11% / 11% | 16% / 16% / 16% | 43% / 43% / 43% | 5% / 5% / 5% | 53% / 53% / 53% | 17% / 17% / 17% | 99% / 99% / 99% | 78% / 78% / 78% |
| conversion daily cap (-25% / +25%) | 0 pp | 7% / 7% / 7% | 11% / 11% / 10% | 16% / 16% / 17% | 43% / 43% / 43% | 5% / 5% / 5% | 53% / 53% / 53% | 17% / 17% / 17% | 99% / 99% / 99% | 78% / 78% / 78% |
| sustained-S days (2 days / 4 days) | 0 pp | 7% / 7% / 7% | 10% / 11% / 11% | 17% / 16% / 16% | 43% / 43% / 43% | 5% / 5% / 5% | 53% / 53% / 53% | 17% / 17% / 17% | 99% / 99% / 99% | 78% / 78% / 78% |
| loan repayment window (5 days / 9 days) | 0 pp | 7% / 7% / 7% | 11% / 11% / 11% | 16% / 16% / 16% | 43% / 43% / 43% | 5% / 5% / 5% | 53% / 53% / 53% | 17% / 17% / 17% | 99% / 99% / 99% | 78% / 78% / 78% |
| tense-evening chances (-25% / +25%) | 0 pp | 7% / 7% / 6% | 11% / 11% / 10% | 16% / 16% / 16% | 43% / 43% / 43% | 5% / 5% / 5% | 53% / 53% / 53% | 17% / 17% / 17% | 99% / 99% / 99% | 78% / 78% / 78% |
| unsettled-creature care (-25% / +25%) | 0 pp | 7% / 7% / 7% | 11% / 11% / 11% | 16% / 16% / 16% | 43% / 43% / 43% | 5% / 5% / 5% | 53% / 53% / 53% | 17% / 17% / 17% | 99% / 99% / 99% | 78% / 78% / 78% |
| conversion rate (-25% / +25%) | 0 pp | 7% / 7% / 7% | 11% / 11% / 11% | 16% / 16% / 16% | 43% / 43% / 43% | 5% / 5% / 5% | 53% / 53% / 53% | 17% / 17% / 17% | 99% / 99% / 99% | 78% / 78% / 78% |
| NET factor (fixed; reference only) (-25% / +25%) | (reference) | 4% / 7% / 7% | 7% / 11% / 10% | 43% / 16% / 6% | 39% / 43% / 56% | 19% / 5% / 2% | 6% / 53% / 89% | 68% / 17% / 2% | 99% / 99% / 99% | 96% / 78% / 40% |

## 12. Comparison with round 3

Round 3 (spec v0.4, `SIM_REPORT_round3.md`): starting cash $1,500, H = 62.5 h, stress numbers tuned far from the spec, no week-5 events. Round 4: the tuned v0.5 config. Both: with effects, story job declinable, 2,000 seeds. Round 3's tuned stress numbers are in §1 (last table).

| Policy | Parents' ending | Best | Good or better | Book finished | Finances good | Stress goal met | Average T | Peak T d29-35 | L day 42 (median) | End value (median) | Effects held | Effect boost (avg) | Story job taken |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 0% → 0% | 49% → 7% | 90% → 11% | 50% → 43% | 99% → 98% | 95% → 84% | 17 → 17 | 30 → 69 | 10 → 18 | 2,716 → 2,412 | 9.4 → 9.0 | +10% → +9% | 91% → 91% |
| Ideal careful | 0% → 0% | 72% → 61% | 98% → 95% | 73% → 62% | 100% → 100% | 98% → 95% | 15 → 13 | 28 → 62 | 6 → 7 | 2,714 → 2,648 | 9.6 → 9.1 | +10% → +9% | 92% → 92% |
| Book-heavy | 3% → 4% | 53% → 53% | 53% → 53% | 100% → 100% | 62% → 58% | 68% → 72% | 16 → 13 | 32 → 50 | 31 → 18 | 899 → 885 | 7.9 → 9.1 | +4% → +2% | 93% → 93% |
| Grinder | 6% → 0% | 0% → 0% | 0% → 0% | 0% → 0% | 72% → 100% | 0% → 1% | 91 → 65 | 100 → 100 | 99 → 66 | 1,314 → 3,842 | 7.2 → 7.3 | +14% → +15% | 77% → 96% |
| Careless | 57% → 61% | 0% → 0% | 0% → 0% | 0% → 0% | 7% → 8% | 0% → 2% | 48 → 32 | 99 → 94 | 99 → 98 | -312 → -366 | 7.5 → 7.6 | +5% → +4% | 69% → 69% |
| Greedy-optimal* | 0% → 1% | 0% → 0% | 0% → 0% | 0% → 0% | 99% → 99% | 0% → 1% | 73 → 54 | 100 → 100 | 99 → 76 | 3,469 → 3,562 | 7.4 → 7.3 | +16% → +15% | 62% → 53% |

## 13. Recommended changes

(No `data/economy.recommended.yaml` found.)

## 14. Open issues
