# Paws & Paychecks: economy simulation report — round 8 (spec v0.9, the verification run)

Round 8 is the **verification run** for the frozen economy (`design/SIM_BASELINE.md` §10.9, v0.9). It is not a
tuning round: no searches, no sensitivity sweep, no overlay.
- **What changed:** the owner's v0.9 changes only (§1): stricter earned support, both support events only from
  day 15, and the reading nook at $125. Everything else in `data/economy.yaml` is round 7's tuned value (checked:
  the config differs from round 7's in exactly these five keys). Round 7's overlay is deleted.
- **What ran** (2,000 seeds each): six policies × {with effects, no effects} × {story job declinable, always taken};
  client C's urgent commission always taken; imperfect careful with support off; the trap analysis for imperfect
  careful.
- **Result:** **47 of 51 targets met, 1 accepted within noise, 3 missed beyond noise** (round 7: 47 met).
  - The support target is now met ("she notices" 71%, was 77%).
  - The stress-goal misses (11.6%) and tense evenings (0.36) are back inside their own bands.
  - The urgent commission's moving-in gain (+4.4) is accepted within noise.
  - **The three misses are all the grinder's** (§5): parents' ending 9.4% (≤ 5%), average T 91.6 (60–85),
    days at T = 100: 29 (≤ 16).
- **Cause:** the day-15 start. In round 7, all of the grinder's support fired before day 15 (on day 4, before
  any week had closed). That early relief held its stress down. Without it, the grinder now gets no support at
  all (0% / 1%).
- **Not tuned,** as §10.9 asks. The smallest fix is an owner decision (§7.2, §8).

Reproduce with `python -m sim.run --verify` (2,000 seeds per policy and variant; deterministic per (config, policy, seed)); `python -m sim.run --report` rebuilds this file from the saved results. Round 7, the last tuning round, is `SIM_REPORT_round7.md`.

## 1. Changes applied

| Config key | Round 7 | Round 8 (v0.9) |
|---|---|---|
| `support.she_notices.no_missed_weeks` | 2 | **3** |
| `support.she_notices.no_tense_days` | 3 | **5** |
| `support.creature_comforts.max_deficit_days` | 2 | **1** |
| `support.earliest_day` | - | **15** |
| `effects.pool.reading_nook.price` | 100 | **125** |

Support is checked at the end of a day with L ≥ 40 or T ≥ 70, as before; each event fires at most once per run.
- **"She notices"** needs no missed relationship week among the last 3 closed weeks, and no tense evening in the
  last 5 days.
- **The creature's comfort** needs at most 1 weighted pet-care deficit day so far.
- **Neither fires before day 15** (`support.earliest_day`). From day 15, two weeks have closed, so "the last 3 weeks"
  reads the 2 closed weeks until week 3 closes on day 21.

Round 7's overlay (§16 of `SIM_REPORT_round7.md`) had the first two changes. The day-15 start and the nook price
are new in v0.9.

## 2. Endings and money

Tier shares of all runs; goal rates over all runs (a parents' run is measured up to its last day). "Most missed" counts runs that did not end with the parents. *Greedy-optimal is search-based and reads the run's future offers.

### With effects, story job declinable (main)

| Policy | Best | Good | Mixed | Hard | Parents | Good or better | Goal: pet | Goal: relationship | Goal: book | Goal: stress | Goal: finances | Most missed goal (share of all runs) | Book near-finished |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 41% | 36% | 14% | 9% | 0% | 76% | 91% | 85% | 44% | 88% | 99% | book (56%) | 32% |
| Ideal careful | 60% | 35% | 4% | 1% | 0% | 95% | 100% | 99% | 62% | 96% | 99% | book (38%) | 29% |
| Book-heavy | 46% | 0% | 49% | 1% | 5% | 46% | 100% | 99% | 100% | 78% | 49% | finances (46%) | 0% |
| Grinder | 0% | 0% | 0% | 91% | 9% | 0% | 0% | 0% | 0% | 0% | 64% | book (91%) | 0% |
| Careless | 0% | 0% | 0% | 34% | 66% | 0% | 0% | 0% | 0% | 0% | 5% | book (34%) | 0% |
| Greedy-optimal* | 0% | 0% | 0% | 98% | 2% | 0% | 0% | 0% | 0% | 0% | 97% | book (98%) | 0% |

Money tiers (with effects, story job declinable): good = no debt and end value ≥ $750; okay = no debt, less; poor = a loan or deferred rent still open on day 42.

| Policy | Money: good | Money: okay | Money: poor | Money: parents | Parents or poor | Loan taken | Loan after day 35 | Loan open on day 42 |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 99% | 1% | 0% | 0% | 0% | 1% | 1% | 0% |
| Ideal careful | 99% | 0% | 0% | 0% | 0% | 1% | 1% | 0% |
| Book-heavy | 49% | 32% | 14% | 5% | 19% | 22% | 22% | 14% |
| Grinder | 64% | 16% | 11% | 9% | 20% | 24% | 22% | 11% |
| Careless | 5% | 13% | 16% | 66% | 82% | 84% | 76% | 16% |
| Greedy-optimal* | 97% | 1% | 0% | 2% | 2% | 4% | 2% | 0% |

### With effects, story job always taken

| Policy | Best | Good | Mixed | Hard | Parents | Good or better | Goal: pet | Goal: relationship | Goal: book | Goal: stress | Goal: finances | Most missed goal (share of all runs) | Book near-finished |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 35% | 38% | 16% | 10% | 0% | 74% | 89% | 83% | 38% | 88% | 99% | book (62%) | 33% |
| Ideal careful | 54% | 42% | 4% | 1% | 0% | 96% | 100% | 99% | 55% | 96% | 99% | book (45%) | 32% |
| Book-heavy | 48% | 0% | 47% | 1% | 4% | 48% | 100% | 99% | 100% | 79% | 51% | finances (45%) | 0% |
| Grinder | 0% | 0% | 0% | 91% | 9% | 0% | 0% | 0% | 0% | 0% | 64% | book (91%) | 0% |
| Careless | 0% | 0% | 0% | 36% | 64% | 0% | 0% | 0% | 0% | 0% | 5% | book (36%) | 0% |
| Greedy-optimal* | 0% | 0% | 0% | 98% | 2% | 0% | 0% | 0% | 0% | 0% | 98% | book (98%) | 0% |

Money tiers (with effects, story job always taken): good = no debt and end value ≥ $750; okay = no debt, less; poor = a loan or deferred rent still open on day 42.

| Policy | Money: good | Money: okay | Money: poor | Money: parents | Parents or poor | Loan taken | Loan after day 35 | Loan open on day 42 |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 99% | 1% | 0% | 0% | 0% | 1% | 1% | 0% |
| Ideal careful | 99% | 0% | 0% | 0% | 0% | 1% | 1% | 0% |
| Book-heavy | 51% | 32% | 14% | 4% | 18% | 21% | 21% | 14% |
| Grinder | 64% | 16% | 11% | 9% | 20% | 23% | 22% | 11% |
| Careless | 5% | 13% | 17% | 64% | 82% | 84% | 77% | 17% |
| Greedy-optimal* | 98% | 1% | 0% | 2% | 2% | 3% | 2% | 0% |

The careful policies hardly move: imperfect careful's good-or-better ending is 76% (79%), still inside 70–80%;
best 41% and the book 44% are unchanged. The grinder's parents' ending goes from 1.6% to 9.4% and its money "good"
share from 92% to 64% (§5). Careless and greedy-optimal barely change; greedy-optimal's median end value drops
($3,158 → $2,828) for the same reason as the grinder's: it also lost its early support.

## 3. Stress and the L arc

S = short-term, L = long-term, T = min(100, S + L), at the end of the day before sleep. With effects, story job declinable. The §7.6 target rows are in §5.

![Stress over time](charts/stress_over_time.png)

| Policy | Average T | Peak T d29-35 (median) | L on day 42 (median) | L >= 40 on day 42 | Days T > 70 | Days at T = 100 (median) | Avg T d36-42 | Conversion days | Conversion-cap days | S moved into L | Illness days | Stress goal met |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 32.2 | 74 | 15 | 11% | 1.9 | 0 | 28 | 1.2 | 0.6 | 1.4 | 0.05 | 88% |
| Ideal careful | 29.9 | 73 | 10 | 4% | 1.2 | 0 | 21 | 1.0 | 0.5 | 1.1 | 0.01 | 96% |
| Book-heavy | 29.7 | 67 | 27 | 22% | 0.6 | 0 | 32 | 0.0 | 0.0 | 0.0 | 0.00 | 78% |
| Grinder | 91.6 | 100 | 99 | 100% | 37.0 | 29 | 100 | 21.5 | 17.6 | 29.3 | 4.43 | 0% |
| Careless | 51.7 | 100 | 94 | 100% | 11.1 | 4 | 95 | 0.8 | 0.4 | 0.9 | 1.03 | 0% |

### L at the end of selected days: median (10th–90th percentile)

![L over time](charts/long_arc.png)

| Policy | d1 | d7 | d14 | d21 | d28 | d35 | d42 | Peak T d29-35 (median) |
|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 25 (25–28) | 27 (25–31) | 25 (22–32) | 22 (19–25) | 28 (25–36) | 34 (21–54) | 15 (8–42) | 74 |
| Ideal careful | 25 (25–28) | 27 (25–31) | 25 (21–29) | 22 (19–23) | 27 (25–34) | 27 (20–41) | 10 (4–30) | 73 |
| Book-heavy | 25 (25–28) | 26 (25–29) | 25 (25–28) | 22 (18–23) | 29 (23–39) | 31 (21–53) | 27 (10–51) | 67 |
| Grinder | 28 (28–29) | 45 (37–52) | 60 (44–77) | 73 (52–92) | 94 (75–99) | 95 (92–99) | 99 (94–99) | 100 |
| Careless | 25 (25–25) | 30 (25–34) | 30 (25–40) | 31 (25–40) | 51 (42–66) | 96 (77–99) | 98 (81–99) | 100 |

### The L-arc checkpoints (imperfect careful, §7.6)

| Policy | Target | Result | Met |
|---|---|---|---|
| Imperfect careful | L arc: median L on day 14 25-32 (holding at the floor) | 25.0 | yes |
| Imperfect careful | L arc: median L on day 21 18-28 (the good day) | 22.0 | yes |
| Imperfect careful | L arc: median peak T in days 29-35 55-75 | 74.2 | yes |
| Imperfect careful | L arc: median L on day 42 12-28 | 15.3 | yes |

Imperfect careful's L arc is unchanged at every checkpoint (d14 25, d21 22, peak T 74, d42 15). The grinder now
spends a median 29 days at T = 100 (was 15), with L at 60 by day 14 and 4.4 illness days (was 2.8).

## 4. Support: fire rates, firing day, support off

Share of runs in which each support event fires (median day), and by week. The last two columns split the runs that enter L ≥ 40 before day 36 by whether a support event had fired by the entry day, and give the share that leaves L ≥ 40 within 7 days (observational; the controlled on/off test is in §4).

| Policy | She notices (median day) | She notices by week (wk1-6) | The creature comforts him | L ≥ 40 recovery: support fired | ...no support yet |
|---|---|---|---|---|---|
| Imperfect careful | 71% (d30) | 0% / 0% / 1% / 4% / 66% / 0% | 60% (d30) | 91% (n = 819) | 65% (n = 271) |
| Ideal careful | 79% (d30) | 0% / 0% / 1% / 5% / 73% / 0% | 82% (d30) | 97% (n = 702) | 96% (n = 113) |
| Book-heavy | 80% (d30) | 0% / 0% / 0% / 11% / 64% / 4% | 80% (d30) | 92% (n = 1298) | 100% (n = 22) |
| Grinder | 0% (d17) | 0% / 0% / 0% / 0% / 0% / 0% | 1% (d15) | 0% (n = 3) | 24% (n = 1997) |
| Careless | 3% (d27) | 0% / 0% / 1% / 2% / 0% / 0% | 0% (d28) | 80% (n = 55) | 8% (n = 1945) |

### Imperfect careful with the support events off (all seeds)

The same 2,000 seeds as the main runs, with both support events switched off (`support.enabled: false`); everything else unchanged. This is the §7.6 test that support isn't the only way through week 5.

| Imperfect careful | Support on (main) | Support off |
|---|---|---|
| Best | 41% | 32% |
| Good or better | 76% | 58% |
| Mixed / hard | 14% / 9% | 24% / 18% |
| Parents' ending | 0% | 0% |
| Goal: stress | 88% | 70% |
| Goal: relationship | 85% | 76% |
| Goal: pet | 91% | 89% |
| Goal: finances | 99% | 98% |
| Book finished | 44% | 40% |
| Peak T d29-35 (median) | 74 | 81 |
| L on day 42 (median) | 15 | 30 |
| L ≥ 40 on day 42 | 11% | 30% |
| Days T > 70 (mean) | 1.9 | 3.3 |
| Moved in (of good+) | 41% | 44% |

### Support targets (§7.6, v0.8)

| Policy | Target | Result | Met |
|---|---|---|---|
| Imperfect careful | Support: "she notices" fires in 50-75% of runs | 71.1% | yes |
| Imperfect careful, support off | Support off: good or better in >= 45% of runs | 58.3% | yes |

- **Fire rates:**
  - "She notices" for imperfect careful: 71%, inside 50–75% (round 7: 77%).
  - The creature's comfort for imperfect careful: 60% (was 74%); ≤ 1 deficit day is the stricter of the two changes.
  - No event fires before week 3 for any policy, and almost all fire in week 5 (median day 30).
  - The grinder and careless no longer earn support (0–3%). In round 7 they got it in week 1, before any week
    had closed.
- **Support off:** good or better 58% (target ≥ 45%; round 7 60%). Support helps but doesn't carry week 5.

## 5. Every acceptance target (§9.3, §7.6, §10.5)

Main variant (with effects, story job declinable), 2,000 seeds. **47 of 51 met; 1 accepted within noise (§10.9); 0 missed within noise; 3 missed beyond noise.** Round 7 met 47/51.

Noise = ±2 standard deviations of the row's value over 200 paired bootstrap resamples of the seeds, computed for rows outside their band (the support-off, urgent-forced and main runs are resampled together, so the urgent trade-off is a paired difference). A row "moves out beyond noise" if it is outside its band by more than that. The three §10.9 rows are checked against their accepted bands. The last column repeats the check with the story job always taken (rows that need the extra runs are not repeated).

| Policy | Target | Round 8 | Met | Noise (±2 sd) | Round 7 | Round 7 met | Story always taken |
|---|---|---|---|---|---|---|---|
| Imperfect careful | Finishes book ~40-50% | 43.8% | yes | - | 44.5% | yes | 38.0% (no) |
| Imperfect careful | Best ~35-45% | 40.6% | yes | - | 41.2% | yes | 35.4% (yes) |
| Imperfect careful | Good or better ~70-80% | 76.2% | yes | - | 78.5% | yes | 73.7% (yes) |
| Imperfect careful | Parents' ending <= 8% | 0.1% | yes | - | 0.1% | yes | 0.1% (yes) |
| Imperfect careful | Moves in together in 40-60% of its good-or-better runs | 40.8% | yes | - | 42.6% | yes | 42.4% (yes) |
| Ideal careful | Parents' ending <= 2% | 0.0% | yes | - | 0.0% | yes | 0.0% (yes) |
| Book-heavy | Finishes book >= 95% | 100.0% | yes | - | 100.0% | yes | 100.0% (yes) |
| Book-heavy | Best ~45-55% | 46.1% | yes | - | 48.3% | yes | 47.9% (yes) |
| Book-heavy | Good or better = best (good ending <= 2%) | 0.0% | yes | - | 0.0% | yes | 0.0% (yes) |
| Book-heavy | Parents' ending or poor finances 15-30% | 18.8% | yes | - | 17.1% | yes | 17.5% (yes) |
| Grinder | Finishes book ~0% (<= 2%) | 0.0% | yes | - | 0.0% | yes | 0.0% (yes) |
| Grinder | Best 0% | 0.0% | yes | - | 0.0% | yes | 0.0% (yes) |
| Grinder | Good or better <= 10% | 0.0% | yes | - | 0.0% | yes | 0.0% (yes) |
| Grinder | Parents' ending <= 5% | 9.4% | **no, beyond noise** | ±0.013 | 1.6% | yes | 8.8% (no) |
| Careless | Finishes book ~0-5% | 0.0% | yes | - | 0.0% | yes | 0.0% (yes) |
| Careless | Best ~0% (<= 2%) | 0.0% | yes | - | 0.0% | yes | 0.0% (yes) |
| Careless | Good or better <= 10% | 0.0% | yes | - | 0.0% | yes | 0.0% (yes) |
| Careless | Parents' ending or poor finances >= 60% | 81.7% | yes | - | 81.2% | yes | 81.6% (yes) |
| Greedy-optimal* | Best 0% | 0.0% | yes | - | 0.0% | yes | 0.0% (yes) |
| Greedy-optimal* | Good or better 0% | 0.0% | yes | - | 0.0% | yes | 0.0% (yes) |
| Imperfect careful | L arc: median L on day 14 25-32 (holding at the floor) | 25.0 | yes | - | 25.0 | yes | 25.0 (yes) |
| Imperfect careful | L arc: median L on day 21 18-28 (the good day) | 22.0 | yes | - | 22.0 | yes | 22.0 (yes) |
| Imperfect careful | L arc: median peak T in days 29-35 55-75 | 74.2 | yes | - | 73.8 | yes | 74.7 (yes) |
| Imperfect careful | L arc: median L on day 42 12-28 | 15.3 | yes | - | 14.5 | yes | 15.4 (yes) |
| Imperfect careful | Average T over the run 28-40 | 32.2 | yes | - | 31.5 | yes | 32.5 (yes) |
| Imperfect careful | S above 30 on >= 2 days of week 5 in >= 60% of runs | 64.5% | yes | - | 63.4% | yes | 65.7% (yes) |
| Imperfect careful | Misses the stress goal in 10-15% of runs (§10.9: 9-15%) | 11.6% | yes | - | 9.7% | no | 11.6% (yes) |
| Imperfect careful | Tense evenings 0.3-1.5 per run (§10.9: ≥ 0.28 per run) | 0.36 | yes | - | 0.30 | no | 0.39 (yes) |
| Ideal careful | Meets the stress goal in >= 90% of runs | 95.8% | yes | - | 95.9% | yes | 96.2% (yes) |
| Ideal careful | Median peak T in days 29-35 50-75 | 72.9 | yes | - | 72.8 | yes | 73.1 (yes) |
| Book-heavy | Meets the stress goal in >= 60% of runs | 78.5% | yes | - | 80.4% | yes | 78.8% (yes) |
| Grinder | Average T 60-85 | 91.6 | **no, beyond noise** | ±0.200 | 80.4 | yes | 91.7 (no) |
| Grinder | L >= 40 on day 42 in >= 80% of runs | 100.0% | yes | - | 99.9% | yes | 100.0% (yes) |
| Grinder | Fails the stress goal in >= 80% of runs | 100.0% | yes | - | 100.0% | yes | 100.0% (yes) |
| Grinder | Median days at T = 100 <= 16 | 29 days | **no, beyond noise** | ±0.000 | 15 days | yes | 29 days (no) |
| Imperfect careful | Support: "she notices" fires in 50-75% of runs | 71.1% | yes | - | 77.4% | no | 70.5% (yes) |
| Imperfect careful, support off | Support off: good or better in >= 45% of runs | 58.3% | yes | - | 59.8% | yes | - |
| Imperfect careful | Trap check: L >= 40 entered before day 36, >= 25% recover within 7 days (best rescue or the early-warning response) | plain 84%, best rescue 85% | yes | - | plain 90%, best rescue 91% | yes | - |
| Imperfect careful | Lowest cash in days 28-35 in >= 60% of runs | 62.6% | yes | - | 63.3% | yes | 66.0% (yes) |
| Imperfect careful | Holds 7-9 picked effects at the end (shop items separate) | 7.1 picked (+ 3.4 bought) | yes | - | 7.1 picked (+ 3.4 bought) | yes | 7.0 picked (+ 3.4 bought) (no) |
| Effects | No single offered effect in > 70% of top-decile runs (value-based policies) | highest: boundaries for book_heavy, 65% | yes | - | highest: boundaries for book_heavy, 63% | yes | highest: boundaries for book_heavy, 65% (yes) |
| Imperfect careful | CAT tool picked 40-60% of the time when offered | 49% | yes | - | 49% | yes | 49% (yes) |
| Effects | No dead effects | none | yes | - | none | yes | none (yes) |
| Effects | Every shop item bought by a value-based policy in >= 10% of runs | all | yes | - | all | yes | all (yes) |
| Imperfect careful | Effect boost: average +5-12% | +6.5% | yes | - | +6.5% | yes | +6.4% (yes) |
| Imperfect careful | Effect boost: last 5 workdays +7-15% | +7.1% | yes | - | +7.0% | yes | +7.2% (yes) |
| Imperfect careful | Feedback: longest gap without a job payment <= 10 days in >= 80% of runs | 81% | yes | - | 81% | yes | 79% (no) |
| Imperfect careful | Story job accepted in >= 70% of runs (declinable) | 90% | yes | - | 90% | yes | 100% (yes) |
| Imperfect careful | Accepts client C's urgent commission in 50-80% of runs | 64% | yes | - | 65% | yes | 65% (yes) |
| Imperfect careful | Urgent commission always taken costs best <= 15 points | 11.6 points | yes | - | 11.6 points | yes | - |
| Imperfect careful | Urgent commission always taken raises the moving-in share (of good+) by >= 5 points (§10.9: ≥ +4 points) | +4.4 points | accepted (within noise) | ±0.017 | +4.6 points | no | - |

**The three grinder misses come from one cause: the day-15 start removed the support it was never meant to earn.**
- **Evidence:**
  - In round 7, 100% of the grinder's "she notices" and creature events fired before day 15 (day 4).
  - Round 7's overlay had the stricter conditions but no day-15 start. With it, the grinder's numbers were
    unchanged: parents 1.8%, average T 80.7, 15 days at T = 100.
  - Round 8 adds the day-15 start: 9.4%, 91.6 and 29 days.
- **The chain:** no early relief → T stays at 100 → efficiency penalty and illness days → 17.0 jobs done (was 20.6)
  → median end value $1,130 (was $2,464).
- **What follows:** the day-31 rent is the first crisis in 76% of its parents' runs. The usual chain is rent
  deferred on day 31 → early payment and the loan on day 38 → the cash floor on day 41.

**In other words, round 7's grinder targets were met partly through the bug the owner fixed in v0.9.**

### Trap analysis (§10.7, imperfect careful only)

Runs entering each state before day 36; recovered = the state lets go within 7 days. Rescue re-runs and the support-off / warning-off re-runs use the same seeds (round 7's method). A trap = fewer than 20% recover even with the best rescue action.

| State | Entered before d36 | Entry day (median) | Recovered / good+ (no rescue) | Best rescue: recovered | Support off: recovered | Warning off: recovered |
|---|---|---|---|---|---|---|
| `high_T_high_L` | 30% | 30 | 90% / 52% | day off: 92% | 76% | 89% |
| `broke_with_loan` | 0% | 40 | - / - | - | - | - |
| `tense_two_weeks` | 0% | 42 | 50% / 0% | - | - | - |
| `two_deadlines_behind` | 1% | 32 | 100% / 43% | - | - | - |
| `spiral` | 10% | 35 | 69% / 23% | her evening: 81% | 54% | 67% |
| `long_high` | 55% | 30 | 84% / 64% | day off: 85% | 45% | 83% |
| `rent_deferred` | 28% | 31 | 100% / 65% | skip book: 100% | 100% | 100% |
| `cash_low` | 40% | 31 | 100% / 74% | early payment: 100% | 99% | 100% |

No state meets the trap definition, the same as round 7. L ≥ 40 recovery is 84% plain (round 7: 90%), 85% with the
best rescue (a day off), and 45% with support switched off. The trap check (≥ 25%) holds easily. The "spiral"
recovers 69% unaided and 81% with an evening with her.

## 6. Comparison with round 7

Round 7 = the tuned v0.8 config (`SIM_REPORT_round7.md`); round 8 = the same plus the v0.9 changes. Both 2,000 seeds, with effects, story job declinable.

| Policy | Parents' ending | Best | Good or better | Book finished | Pet goal | Relationship goal | Stress goal | Finances good | Average T | Peak T d29-35 | L day 42 | She notices | Creature comforts | Moved in (of good+) | End value (median) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Imperfect careful | 0% → 0% | 41% → 41% | 79% → 76% | 44% → 44% | 92% → 91% | 87% → 85% | 90% → 88% | 99% → 99% | 31.5 → 32.2 | 74 → 74 | 14.5 → 15.3 | 77% → 71% | 74% → 60% | 43% → 41% | 1,919 → 1,909 |
| Ideal careful | 0% → 0% | 59% → 60% | 95% → 95% | 61% → 62% | 100% → 100% | 99% → 99% | 96% → 96% | 99% → 99% | 29.7 → 29.9 | 73 → 73 | 10.0 → 10.0 | 78% → 79% | 82% → 82% | 43% → 41% | 1,868 → 1,863 |
| Book-heavy | 4% → 5% | 48% → 46% | 48% → 46% | 100% → 100% | 100% → 100% | 99% → 99% | 80% → 78% | 51% → 49% | 29.4 → 29.7 | 67 → 67 | 26.8 → 27.2 | 78% → 80% | 78% → 80% | 1% → 1% | 781 → 750 |
| Grinder | 2% → 9% | 0% → 0% | 0% → 0% | 0% → 0% | 0% → 0% | 0% → 0% | 0% → 0% | 92% → 64% | 80.4 → 91.6 | 100 → 100 | 91.1 → 99.0 | 66% → 0% | 56% → 1% | - → - | 2,464 → 1,130 |
| Careless | 65% → 66% | 0% → 0% | 0% → 0% | 0% → 0% | 0% → 0% | 0% → 0% | 0% → 0% | 6% → 5% | 51.4 → 51.7 | 100 → 100 | 94.0 → 94.0 | 9% → 3% | 1% → 0% | - → - | -417 → -425 |
| Greedy-optimal* | 1% → 2% | 0% → 0% | 0% → 0% | 0% → 0% | 0% → 0% | 0% → 0% | 0% → 0% | 98% → 97% | 76.2 → 78.3 | 100 → 100 | 98.5 → 98.0 | 68% → 0% | 0% → 0% | - → - | 3,158 → 2,828 |

### Imperfect careful: round 7, round 7's overlay, round 8

Round 7's overlay (§16 there) had the stricter conditions only (3 weeks, 5 days, ≤ 1 deficit) from day 1 and the nook at $100. The step from the overlay to round 8 is the day-15 start and the $125 nook.

| Imperfect careful | Round 7 | Round 7 overlay | Round 8 |
|---|---|---|---|
| She notices | 77% | 72% | **71%** |
| She notices: day (median) | 30 | 30 | **30** |
| Creature comforts | 74% | 60% | **60%** |
| Creature: day (median) | 30 | 30 | **30** |
| Best | 41% | 41% | **41%** |
| Good or better | 79% | 76% | **76%** |
| Stress goal missed | 9.7% | 11.5% | **11.6%** |
| Tense evenings per run | 0.297 | 0.355 | **0.362** |
| Peak T d29-35 | 73.8 | 74.0 | **74.2** |
| Moved in (of good+) | 43% | 43% | **41%** |
| Effects: bought | 3.40 | 3.40 | **3.38** |
| Support off: good or better | 60% | 60% | **58%** |

### The reading nook: share of runs that buy it

| Policy | Round 7 ($100) | Round 8 ($125) |
|---|---|---|
| Imperfect careful | 100% | 100% |
| Ideal careful | 100% | 100% |
| Book-heavy | 100% | 100% |
| Grinder | 100% | 0% |
| Careless | 32% | 32% |

For imperfect careful, almost the whole round-7 → round-8 change is the stricter conditions: the overlay column
already shows it. The day-15 start and the $125 nook add nothing measurable for careful players. Their support
already fired in week 5, and they still buy the nook. The day-15 start only bites for policies that earned support
early by default: the grinder, careless and greedy-optimal.

**The reading nook at $125 is still a sure buy** for the three careful policies (100% of runs). Only the grinder
stops buying it. The policies' money valuation (§8.5) values the nook's relief above $125. The owner's intent ("a
sure buy isn't a choice") isn't reached at this price (§8).

## 7. Final freeze summary (round 7's §18, updated for v0.9)

This is the frozen economy after the verification run. `data/economy.yaml` holds it: round 7's tuned values plus the
v0.9 changes. Its numbers change only by owner decision, normally after playtesting (v0.9). Round 8 changed nothing
beyond v0.9, and the three grinder misses below are reported, not tuned.

### 7.1 The final config

Every number round 7's searches set, the numbers v0.8 fixed, the v0.8 spec changes, and the v0.9 changes. "Spec" = the SIM_BASELINE.md value the search started from (v0.8; guardrails ½×–2× of it, or the listed range). Round 8 searched nothing. The full config, with a comment per value, is `data/economy.yaml`.

| Config key | Final (frozen) | Spec | Guardrail / range | Round 7 | How set |
|---|---|---|---|---|---|
| `stress.long.her_crunch_day` | **3** | 3 | 2 to 3 | 3 | round 7 searched: kept |
| `week5.illness.extra_care_hours` | **3** | 2 | 1 to 3 | 3 | round 7 searched: kept |
| `week5.illness.broken_night_hours` | **4** | 2 | 1 to 4 | 4 | round 7 searched: kept |
| `stress.short.busy_day_threshold` | **11** | 13 | 6.5 to 26 | 11 | round 7 searched: moved |
| `stress.short.busy_day_hour` | **2** | 1 | 0.5 to 2 | 2 | round 7 searched: kept |
| `stress.conversion.share` | **0.35** | 0.35 | 0.175 to 0.7 | 0.35 | round 7 searched: kept |
| `stress.conversion.daily_cap` | **1.5** | 3 | 1.5 to 6 | 1.5 | round 7 searched: kept |
| `stress.short.sleep_recovery_full` | **0.3** | 0.3 | 0.15 to 0.6 | 0.3 | round 7 searched: kept |
| `stress.short.sleep_recovery_short` | **0.25** | 0.15 | 0.075 to 0.3 | 0.25 | round 7 searched: kept |
| `stress.short.exhausted_sleep_extra` | **0.3** | 0.15 | 0.075 to 0.3 | 0.3 | round 7 searched: kept |
| `stress.long.runway_low` | **4** | 2 | 1 to 4 | 4 | round 7 searched: moved |
| `stress.long.runway_very_low` | **2** | 2 | 1 to 4 | 2 | round 7 searched: kept |
| `stress.long.rent_due` | **4** | 2 | 1 to 4 | 4 | round 7 searched: kept |
| `stress.long.payment_arrives` | **-1.5** | -1 | -2 to -0.5 | -1.5 | round 7 searched: kept |
| `stress.long.book_milestone` | **-4** | -8 | -16 to -4 | -4 | round 7 searched: kept |
| `stress.long.good_day` | **-3** | -6 | -12 to -3 | -3 | round 7 searched: kept |
| `stress.long.her_good_week` | **-0.75** | -1.5 | -3 to -0.75 | -0.75 | round 7 searched: kept |
| `stress.long.calm_day` | **-1** | -1 | -2 to -0.5 | -1 | round 7 searched: kept |
| `stress.long.relief_evening` | **-4.5** | -3 | -6 to -1.5 | -4.5 | round 7 searched: kept |
| `stress.floor.drift_per_day` | **1** | 1 | 0.5 to 2 | 1 | round 7 searched: kept |
| `support.she_notices.long_relief` | **12** | 12 | 6 to 24 | 12 | round 7 searched: kept |
| `support.she_notices.short_relief` | **5** | 10 | 5 to 20 | 5 | round 7 searched: kept |
| `support.creature_comforts.long_relief` | **4** | 8 | 4 to 16 | 4 | round 7 searched: moved |
| `support.creature_comforts.short_relief` | **2.5** | 5 | 2.5 to 10 | 2.5 | round 7 searched: kept |
| `strain.tiers.0.tense_chance` | **0.5** | 0.25 | 0.125 to 0.5 | 0.5 | round 7 searched: kept |
| `strain.tiers.1.tense_chance` | **0.7** | 0.4 | 0.2 to 0.8 | 0.7 | round 7 searched: kept |
| `strain.tiers.0.pet_extra_hours` | **0.25** | 0.25 | 0.125 to 0.5 | 0.25 | round 7 searched: kept |
| `strain.tiers.1.pet_extra_hours` | **0.25** | 0.5 | 0.25 to 1 | 0.25 | round 7 searched: kept |
| `start.cash` | **1400** | - | search 800-2,400 | 1400 | round 7 searched: moved |
| `book.remaining_hours` | **57.5** | - | search 50-80 | 57.5 | round 7 searched: kept |
| `moving_in.cost` | **1000** | - | $650 to $1,000 | 1000 | round 7 searched: kept |
| `effects.pool.cat_tool.price_per_week` | **50** | - | search 30-100 | 50 | round 7 searched: kept |
| `stress.conversion.threshold` | **40** | 40 | fixed | 40 | fixed (v0.8), not searched |
| `week5.urgent_commission.words` | **6000** | 6000 | fixed | 6000 | fixed (v0.8), not searched |
| `effects.pool.sunday_brunch.short_relief` | **3** | 3 | spec (v0.8) | 3 | v0.8 spec value |
| `effects.pool.reading_nook.leisure_day_short_relief` | **2** | 2 | spec (v0.8) | 2 | v0.8 spec value |
| `early_warning.rise` | **8** | 8 | spec (v0.8) | 8 | v0.8 spec value |
| `early_warning.over_days` | **5** | 5 | spec (v0.8) | 5 | v0.8 spec value |
| `early_warning.min_gap_days` | **7** | 7 | spec (v0.8) | 7 | v0.8 spec value |
| `support.she_notices.no_missed_weeks` | **3** | 3 | spec (v0.9) | 2 | v0.9 change (owner) |
| `support.she_notices.no_tense_days` | **5** | 5 | spec (v0.9) | 3 | v0.9 change (owner) |
| `support.creature_comforts.max_deficit_days` | **1** | 1 | spec (v0.9) | 2 | v0.9 change (owner) |
| `support.earliest_day` | **15** | 15 | spec (v0.9) | - | v0.9 change (owner) |
| `effects.pool.reading_nook.price` | **125** | 125 | spec (v0.9) | 100 | v0.9 change (owner) |

### 7.2 Targets: 47 met, 1 accepted within noise, 3 missed (of 51)

Met: Imperfect careful: Finishes book ~40-50% (43.8%); Imperfect careful: Best ~35-45% (40.6%); Imperfect careful: Good or better ~70-80% (76.2%); Imperfect careful: Parents' ending <= 8% (0.1%); Imperfect careful: Moves in together in 40-60% of its good-or-better runs (40.8%); Ideal careful: Parents' ending <= 2% (0.0%); Book-heavy: Finishes book >= 95% (100.0%); Book-heavy: Best ~45-55% (46.1%); Book-heavy: Good or better = best (good ending <= 2%) (0.0%); Book-heavy: Parents' ending or poor finances 15-30% (18.8%); Grinder: Finishes book ~0% (<= 2%) (0.0%); Grinder: Best 0% (0.0%); Grinder: Good or better <= 10% (0.0%); Careless: Finishes book ~0-5% (0.0%); Careless: Best ~0% (<= 2%) (0.0%); Careless: Good or better <= 10% (0.0%); Careless: Parents' ending or poor finances >= 60% (81.7%); Greedy-optimal*: Best 0% (0.0%); Greedy-optimal*: Good or better 0% (0.0%); Imperfect careful: L arc: median L on day 14 25-32 (holding at the floor) (25.0); Imperfect careful: L arc: median L on day 21 18-28 (the good day) (22.0); Imperfect careful: L arc: median peak T in days 29-35 55-75 (74.2); Imperfect careful: L arc: median L on day 42 12-28 (15.3); Imperfect careful: Average T over the run 28-40 (32.2); Imperfect careful: S above 30 on >= 2 days of week 5 in >= 60% of runs (64.5%); Imperfect careful: Misses the stress goal in 10-15% of runs (11.6%); Imperfect careful: Tense evenings 0.3-1.5 per run (0.36); Ideal careful: Meets the stress goal in >= 90% of runs (95.8%); Ideal careful: Median peak T in days 29-35 50-75 (72.9); Book-heavy: Meets the stress goal in >= 60% of runs (78.5%); Grinder: L >= 40 on day 42 in >= 80% of runs (100.0%); Grinder: Fails the stress goal in >= 80% of runs (100.0%); Imperfect careful: Support: "she notices" fires in 50-75% of runs (71.1%); Imperfect careful, support off: Support off: good or better in >= 45% of runs (58.3%); Imperfect careful: Trap check: L >= 40 entered before day 36, >= 25% recover within 7 days (best rescue or the early-warning response) (plain 84%, best rescue 85%); Imperfect careful: Lowest cash in days 28-35 in >= 60% of runs (62.6%); Imperfect careful: Holds 7-9 picked effects at the end (shop items separate) (7.1 picked (+ 3.4 bought)); Effects: No single offered effect in > 70% of top-decile runs (value-based policies) (highest: boundaries for book_heavy, 65%); Imperfect careful: CAT tool picked 40-60% of the time when offered (49%); Effects: No dead effects (none); Effects: Every shop item bought by a value-based policy in >= 10% of runs (all); Imperfect careful: Effect boost: average +5-12% (+6.5%); Imperfect careful: Effect boost: last 5 workdays +7-15% (+7.1%); Imperfect careful: Feedback: longest gap without a job payment <= 10 days in >= 80% of runs (81%); Imperfect careful: Story job accepted in >= 70% of runs (declinable) (90%); Imperfect careful: Accepts client C's urgent commission in 50-80% of runs (64%); Imperfect careful: Urgent commission always taken costs best <= 15 points (11.6 points).

**Accepted within noise (v0.9, §10.9):**

| Policy | Target | Result | Accepted band | Note |
|---|---|---|---|---|
| Imperfect careful | Urgent commission always taken raises the moving-in share (of good+) by >= 5 points | +4.4 points | ≥ +4 points | +4.4 points, inside the accepted ≥ +4 (round 7 +4.6; paired noise ±1.7 points). Accepted by the owner (v0.9). |

**Missed:**

| Policy | Target | Result | Status | Why / smallest fix (owner decides) |
|---|---|---|---|---|
| Grinder | Parents' ending <= 5% | 9.4% | **no, beyond noise** | Cause: the day-15 start removed the grinder's day-4 support (§5). Smallest fix (owner decides): restate the grinder's row to ≤ 10%, since it was met only with the unearned early support. A tuning fix would move a number every policy shares (starting cash, rent), against the freeze. |
| Grinder | Average T 60-85 | 91.6 | **no, beyond noise** | Same cause. Smallest fix: restate the row to 60–95. Within the guardrails no stress number can lower it: the exhausted-sleep bonus (0.3) and the conversion daily cap (1.5) already sit at their guardrail edges in the grinder's favour. |
| Grinder | Median days at T = 100 <= 16 | 29 days | **no, beyond noise** | Same cause. Smallest fix: restate the plateau row to ≤ 30 days. The alternative is a design change: give the grinder a relief it can earn, e.g. a sleep-in day after N days at T = 100. |

### 7.3 Known limitations of the simulation

**What the policies can't represent about real players**
- **They don't learn.** A real player replays, sees the day-31 rent coming, and banks for it. The policies play
  every run as a first run, so careful-player outcomes are a floor, and experienced players will do better.
- **Imperfect careful's slips are random coin flips** (30% / 20% / 15% a week) on busy or stressed days. Real slips
  cluster and come with mood, so tense evenings and missed weeks may come in streaks in play. With the stricter
  support, a streak now also costs "she notices".
- **Value-based effect picks are myopic:** a fixed value per effect, with L reliefs counted only above the floor.
  Players will value effects by feel, so the "sure buys" (headphones, the puppy class, the nook) may be skipped.
- **No policy reads the story text.** A real player reacts to the warning sign, her crunch and the rent reminder
  as scenes. The simulation treats them as numbers.
- **The grinder never adapts.** It works to burnout for 29 days at T = 100. A real player who works too much would
  likely ease off, so the grinder's v0.9 numbers are a worst case.
- **Normal difficulty only;** no Gentle/Hard presets (§11).
- **Greedy-optimal reads future offers;** it is a bound, not a player.

**Interpretation choices that matter most**
- The stress search's coordinate order and the noise rule: a different order could settle elsewhere. 16 of 28
  values sit at guardrail edges, so the guardrails, not the targets, set much of the stress config.
- Week-5 S is measured at the end of the day before sleep. A different moment would change the "S above 30" row.
- Support from day 15: "the last 3 weeks" reads the closed weeks there are (2 on days 15–21). The round-7 reading,
  where support was true before any week had closed, is gone.
- Goal-loss days (round 7 §13.2) use the definitions listed there. The book is "lost" when the remaining work no
  longer fits the policy's own book hours.
- "Beyond noise" in this report = more than 2 bootstrap standard deviations outside the band (`DECISIONS.md`).

### 7.4 What the game must make visible for the balance to hold

The numbers hold only if the player can see these coming (round 7's list, still true; item 7 matters more now):
1. **The bill calendar,** above all **the day-31 rent.** It is the first crisis in most parents' runs (76% of the
   grinder's in round 8; 88–100% for every policy in round 7). The day-26 rent reminder must be clear and early.
2. **The cash runway** (days of costs left). It costs +4 L a day below 14 days, the strongest daily L load, so the
   player must be able to tell when they cross it.
3. **The money-owed list:** who owes what and when it should arrive. Late payments (+3 L, +3 S) and the payment
   delays drive the cash path. Client C's 5-day payment for the commission must show before the day-40 decision.
4. **Her crunch weeks (4–5),** announced in advance: +3 L a day is the week-5 rise.
5. **The early-warning sign** (L rising fast). Its value is as information, since the response itself is weak.
6. **A day's planned hours against the busy-day line (11 h).** S rises 2 per hour over it, so a player must see
   when a plan tips over.
7. **The relationship weeks, tense evenings and the pet-care deficit count.** Support is now earned over 3 weeks
   and 5 days, with ≤ 1 deficit day, so one missed week or a neglected day costs it for weeks. A player must be able
   to see that record, or support will feel random.
8. **The book's remaining hours.** H is the most sensitive number (55 points). A player who can't judge the
   remaining work can't plan the book.
9. **The moving-in threshold** (cash ≥ $1,750 on day 40, cost $1,000), so the choice can be planned from week 5.

### 7.5 Risks to watch in playtesting

Round 8 ran no sensitivity sweep (§10.9). The most fragile parameters from round 7's sweep (largest change in any player policy's parents' / best / good-or-better / stress-goal-missed share at ±25%):

| Parameter | Max swing (round 7) |
|---|---|
| book remaining hours H | 55 pp |
| starting cash | 36 pp |
| rent | 30 pp |
| support: triggers (L 40, T 70) | 29 pp |
| week 5: commission words | 14 pp |
| effect sizes | 14 pp |
| finance-good bar | 14 pp |
| L load: her crunch | 14 pp |

- **H** (55 pp), **starting cash** (36 pp) and **rent** (30 pp) dominate. Playtest the book pacing and the first
  month's cash first: a 25% error in either moves imperfect careful's good-or-better by 10–20 points.
- **The support triggers** (29 pp in round 7). Part of that swing was the grinder's week-1 support, which v0.9
  removes. Watch whether players notice support at all now: it fires in week 5 or not at all.
- **Her crunch and the runway load** (14 and 12 pp): the stress goal's slope. Runway-low is at its guardrail edge.
- **The commission's size** (14 pp, for book-heavy): fixed at 6,000 words, but it decides how much week 5 costs a
  book-focused player.
- **New in round 8: overwork has no floor.** A player who grinds now sits at T = 100 for four weeks with no relief
  event. Watch whether that reads as a deserved consequence or as a dead end.

## 8. Questions for the owner

1. **The grinder's three rows** (parents ≤ 5%, average T 60–85, ≤ 16 days at T = 100) were met in round 7 only
   because support fired on day 4. Options:
   - **(a) restate them** to ≤ 10%, 60–95 and ≤ 30 days. Smallest; the economy stays as is.
   - **(b) keep them and add an earned relief for overwork** (a design change, e.g. a forced rest day after N days
     at T = 100).
   - **(c) accept them as misses** in the freeze summary.

   Tuning can't fix them inside the guardrails without moving shared numbers.
2. **The reading nook at $125 is still a sure buy** for careful players (100%). Accept it (it's cheap comfort, and
   the support conditions were the real change), or try a higher price at playtest?
3. **The creature's comfort now fires in 60% of imperfect careful's runs** (was 74%), mostly because of ≤ 1 deficit
   day. Fine, or allow ≤ 2 again?

After these, no further economy rounds unless asked (§10.9).
