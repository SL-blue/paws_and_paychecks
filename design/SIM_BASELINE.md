# Paws & Paychecks — Economy baseline & simulation spec (v0.9, frozen economy; targets restated after round 8)

> Purpose: the starting numbers for the v2 financial system (money, time, stress, effects), the ending rules the economy is balanced toward, and the spec for the simulation that tests them. Written so a coding agent can build and run the simulation and write a report without further input. Companion to `STORY_CONCEPT_V2.md` and `DECISIONS.md`.
>
> All numbers are **placeholders anchored in real-world data** (US dollars, US national averages, since the city is unspecified). They are meant to be tuned by the simulation, not treated as final. Anything marked **(tune)** is expected to move.
>
> **v0.9: the frozen economy.** Round 7 (spec v0.8) was the last tuning round. v0.9 adds the owner's final changes (below). **Round 8 is a verification run, not a tuning round** (§10.9): it applies the changes, re-runs the main tables and checks the targets. After it, the economy is frozen. Its numbers change only by owner decision, normally after playtesting. Work moves on to the remaining systems questions.
>
> **Since round 8 (2026-12-17):** living costs are taken as weekly purchases, schedule A, with the runway read at the daily average (§4). The totals are unchanged ($48 a day on average); only the timing within each week moves.
>
> **Changes in v0.9** (after round 7; see `DECISIONS.md`, 2026-11-30):
> - **Support is earned more strictly** (§7.9): "she notices" needs no missed relationship week in the last **3** weeks and no tense evening in the last **5** days. The creature's comfort needs **≤ 1** weighted deficit day. **Both need at least 2 completed weeks** (not before day 15): in round 7 the grinder got "she notices" on day 4 because no week had closed yet.
> - **Reading nook: $125** (round 7: a sure buy at $100, never bought at $150) (§8.4).
> - **Accepted within noise:** the urgent commission's moving-in gain (+4.6 vs. ≥ 5), the stress-goal misses (9.7% vs. 10–15%) and tense evenings (0.2975 vs. 0.3) (§10.5).
> - **Accepted as designed:**
>   - the creature's comfort at −4 L (comfort, not a fix);
>   - money worry as the strongest daily load (runway-low +4; the game must show the runway);
>   - the early warning as information, not a rescue lever.
> - Round-7 tuned values in `data/economy.yaml` are the frozen values, plus these changes. See `SIM_REPORT_round7.md` §18 for the full table.
>
> **After round 8 (the verification run, 2026-11-30): the economy is frozen.** No numbers changed. The grinder's three targets are restated: they had been met only because of the week-1 support that v0.9 removed (§7.6, §9.3). The final freeze summary is `sim/reports/SIM_REPORT.md` §7.
>
> **Changes in v0.8** (after round 6, `sim/reports/SIM_REPORT.md`; see `DECISIONS.md`, 2026-11-29):
> - **Support shouldn't carry week 5:**
>   - her crunch load is **+3 L/day**, tuned only within 2–3 (round 6 pushed it to +4);
>   - new targets: "she notices" fires in **50–75%** of imperfect careful's runs, and with support switched off it still reaches good or better in **≥ 45%** (§7.6).
> - **Conversion threshold fixed at 40** and left out of the search. **Noise rule:** a searched number moves only if the score gain is clearly larger than seed noise (§7.4, §10.3).
> - **Urgent commission:** fixed at 6,000 words. Its forced cost to the best ending may be **up to 15 points** (was 10); the moving-in gain stays ≥ 5 (§3.8, §10.5).
> - **Small comforts work at the floor:** Sunday brunch also gives **−3 S**; the reading nook costs **$100** and also gives **−2 S** on leisure days (§8.4).
> - **The early warning follows the trend:** it fires when L has **risen by ≥ 8 over 5 days** (at most once a week), not at a fixed level (§7.9).
> - **Targets relaxed:**
>   - S above 30 on **≥ 2** days of week 5 (was 3);
>   - ideal careful's week-5 peak **50–75**;
>   - the grinder's plateau **≤ 16** days (§7.6).
> - **The §7.10 experiment is retired.** Halving S and the "held together" period were tested in round 6 and not adopted.
>
> **Changes in v0.7** (after round 5, `sim/reports/SIM_REPORT.md`; see `DECISIONS.md`, 2026-11-29):
> - **The L floor (owner decision):** everyday reliefs never take long-term stress below its day-1 value (25) before the end of week 5 (day 35). **Real events** (a book milestone, the day-21 good day, support, …) can dip it to **15**; then it drifts back toward 25. From day 36, everyday reliefs stop at 10, and event reliefs can go to 0 (§7.3).
> - **Day 21, the good day**, becomes a fixed event relief (§3.10).
> - **Smaller everyday reliefs:** a payment −1 (was −2). Round 5's recommended L changes are applied: her good week −1.5, runway +2, crunch +2 (§7.3).
> - **Conversion reaches balanced players:** threshold 40 (was 60), share 0.35, daily cap 3. The cap still protects the grinder (§7.4).
> - **New L-arc and stress targets** for the floor. The week-5 peak target is **55–75**. The early warning moves to L > 35. Average-stress targets return (§7.6, §7.9).
> - **Experiment (not the default):** routine reliefs **halve** S instead of lowering L, and the **"held together" period** replaces "she notices": earned through her, once per run, it suspends short-term stress's penalties for 3–4 days (§7.10).
> - **Urgent commission:** client C pays it within 5 days of delivery, before the day-40 move-in decision. Its forced-cost target is restated as a trade-off (§3.8, §10.5).
> - **Moving in:** the cost is tuned between $650 and $1,000 to reach the 40–60% target. The $750 margin stays (§3.9).
> - **Grinder plateau target** relaxed to ≤ 15 days at T = 100 (§7.6).
> - **Effects:**
>   - the 7–9 target counts picked effects only (shop items separate);
>   - reading nook $150;
>   - long walk 1 h;
>   - the top-decile check covers value-based policies only;
>   - late-game boost target +7–15% (§8, §10.5).
>
> **Changes in v0.6** (after round 4, `sim/reports/SIM_REPORT.md`; see `DECISIONS.md`, 2026-11-29):
> - **Starting long-term stress L = 25**, matching how the character feels right after the move. A target **L arc** replaces the average-stress targets: settling in over weeks 1–3, the peak in week 5, and resolution in week 6 (§5, §7.6).
> - **Reliefs restored** to the spec values: a good week with her −3, a book milestone −8.
> - **Search guardrails:** every number stays within ½–2× its spec value, and reliefs never reach 0. The stress search also scores the ending targets (§10.3).
> - **Support events** (new, earned): once per run she steps in, and once per run the creature comforts him, but only if he looked after them earlier (§7.9).
> - **Early warning:** when L passes 30, careful policies get a chance to plan a lighter day (§7.9, §10.2).
> - **Exhausted sleep:** extra overnight recovery when S is very high, against the grinder's plateau (§7.2).
> - **Money above the bar matters:** **moving in together** on day 40 costs $1,000, so savings now count in week 6 (§3.9, §9).
> - **Week 5:**
>   - her deadline evening is **day 32** (Thursday; logged in round 4), with a small **relief evening on day 33**;
>   - illness care is **2 h/day**, and imperfect careful **doesn't slip on illness care**;
>   - a **rent reminder** on day 26 (story only) (§3.8).
> - **Effects:**
>   - nap habit and standing desk are replaced by two long-term-stress effects (long walk, reading nook);
>   - specialist niche +10%;
>   - the round-4 overlay is applied (§8.4).
> - **Process:**
>   - a tie-break rule ends the cash ↔ stress swapping;
>   - the trap cut-off moves to day 36;
>   - the slip trigger stays fixed at 13 h (§10).

## 1. Design approach

- **The financial system is designed first**, with **time as the shared currency**. Stress, the relationship and the pet are not derived *from* money; they are coupled to it through time and efficiency:
  - Relationship and pet need **hours** (evenings with her, walks, play). Every hour they get is an hour not billed.
  - **Stress** has a short-term layer (workload, sleep, deadlines, emotions) and a long-term layer (money situation, debt, relationship, the future). It feeds back into **working efficiency** (§7).
  - Money pressure can **trigger** relationship events (e.g. borrowing from her), but the relationship is not a function of money.
- In the simulation, stress is modeled numerically; relationship and pet are modeled as **time demands with thresholds**, plus a few money-relevant events. Their narrative depth is out of scope here.
- **Game-time scaling:** real-world rates and throughput are kept; **payment delays are compressed** to fit a 42-day run (§3.5).
- **Balance is measured against the endings** (§9): neglect may pay in money, but it must cost in the ending.

## 2. Calendar and time

- 42 days, **day 1 = Monday**. 30 weekdays, 12 weekend days. The character may work weekends.
- **Time unit: 1 hour.**
- Default day: work 9:00–18:00 with a 1 h lunch (**8 work hours**), evening free, **8 h sleep** (23:00–07:00), ~2 h morning/evening routines.
- Default working time over the run ≈ **240 hours** (30 weekdays × 8 h).
- Sleep can be cut (min 4 h) at a cost (see §7).
- Interruptions during work hours remove **0–25%** of planned work time per day (tune); some are pleasant, some neutral, some cost money, add stress or create callbacks.
- Days 41–42: no new paid work starts (wrap-up / ending).

## 3. Work

### 3.1 Work types

| Type | Throughput (finished words/hour, incl. research & checking) | Rate ($/word, gross) | ≈ Gross $/hour | Notes |
|---|---|---|---|---|
| Standard translation (agency) | 310 | 0.10 | ~31 | The default bread-and-butter job |
| Standard translation (direct client) | 310 | 0.14 | ~43 | Rarer offers; fastest payment |
| Post-editing (MTPE) | 470 | 0.055 | ~26 | More words, less per word, lower hourly; share grows over the run ("the weather") |
| Rush job | 310 | base × 1.25 | +25% | ~15% of non-PE random offers; deadline × 0.5; extra stress (§7) |
| Own book (literary) | 150 | — | 0 during the run | Slow, careful work choosing words and phrases; relieves stress. Self-initiated; paid only after the game ends |

Grounding: agencies expect roughly 2,000–3,000 finished words per day (≈310/h over 8 h); standard agency rates sit around $0.10–0.13/word; MTPE roughly $0.05–0.15 vs. $0.15–0.30 for full translation; a working estimate of ~450–500 words/hour post-editing vs. ~300–350 translating. Literary throughput (150 w/h) is a design assumption.

### 3.2 Job offers (random)

- Random offers arrive on weekdays: **Poisson(0.9)/day** (tune). Offers show size, rate, deadline and payment terms.
- Sizes:

| Size | Words | ≈ Hours (standard) | Share of offers |
|---|---|---|---|
| Small | 500–1,500 | 2–5 | 50% |
| Medium | 3,000–6,000 | 10–20 | 35% |
| Large | 10,000–20,000 | 32–65 | 15% |

- Deadline = estimated hours / 6, in working days, × uniform(1.1, 1.8), min 1 day (tune). Rush: × 0.5.
- Missing a deadline: −20% payment and a reputation hit with that client type (offers from that type dropped with 50% chance and paid × 0.9 for 7 days).
- Offers expire after 1 day if not accepted.

### 3.3 Regular clients

Unchanged from v0.3. Most clients are **types**; three **regular clients** have habits, better terms and fixed story commissions.

| Client | Type | Better terms (vs. its type) | Habit (random work) | Fixed story commissions |
|---|---|---|---|---|
| **A — the regular agency** | Standard agency | Pays in 5 days; rate +10% | ~1 job/week, usually Monday (±1 day); mostly medium | The week-2 story job (§3.6); switches to post-editing in week 2–3 |
| **B — the direct client** | Direct | Rate +10% | ~1 small job/week, usually Thursday (±1 day) | The day-1 job (§3.6) |
| **C — the slow publisher-side agency** | Slow agency | Pays in 10 days; rate +10% | ~1 medium or large job every 2 weeks | None |

- Weekly habit chance: A 0.9, B 0.8, C 0.45 (tune). Reputation counts double: a missed deadline drops their offers for 14 days.
- A's offers become PE from a day drawn uniformly in 8–21. The PE share of random offers rises from ~25% to ~50% by day 36.

### 3.4 The book project

- Self-initiated (no contract). If finished, it is paid **after the game ends**; no book money enters the run.
- **What remains are the hard parts.** Remaining work: **H hours ± 5%** per run, at 150 w/h. Round 2 tuned **H = 67.5 h**; **re-tune** for the imperfect careful policy (§10.3).
- **3 milestones** of H/3. Each grants an effect offer (§8), a story beat, and **long-term stress relief** (§7).
- **Finished** = all 3 milestones by day 42. **Near-finished** = milestones 1–2 done and ≥ 50% of milestone 3 ("finished it a month later"; counts toward the good ending, not the best).
- Book hours relieve short-term stress (§7). Only effects marked **📖** in §8.4 change book speed.

### 3.5 Payment terms (compressed to game time)

| Client type | Share of random jobs | Paid … after delivery |
|---|---|---|
| Direct client | 25% | 2–3 days |
| Standard agency | 50% | ~7 days |
| Slow agency | 25% | ~14 days |

- Regular clients pay per §3.3. **20% of payments arrive 3–7 days late** (tune).

### 3.6 Fixed jobs and pre-move receivables

| Job | Client | Offered | Size | Deadline | Paid |
|---|---|---|---|---|---|
| **Day-1 job** (also the tutorial) | B (direct) | Day 1 | 1,200 words (~4 h) | End of day 2 | 2 days after delivery (≈ day 4) |
| **Week-2 story job** | A (regular agency) | Day 8 | **9,000 words** (was 12,500; tune) | Normal formula | Day 33, or 7 days after delivery if later |

- The day-1 job is always taken. The story job is **hard to refuse but declinable**. Declining drops client A's offers by 50% for the rest of the run. The squeeze in weeks 2–4 is intended; the smaller size leaves room for small jobs around it.

**Pre-move receivables** (net): 600 on day 6, 900 on day 13, 500 on day 24 (originally due day 18). Amounts tune.

### 3.7 Feedback on delivery

On delivery: the client's reply, a reputation change, and the invoice in a visible **"money owed" list** with its expected date. The simulation only needs the reputation effect.

### 3.8 Week 5: the convergence week (fixed pressure)

Week 5 (days 29–35) should be stressful **even for a balanced player**. Besides rent (day 31), the vet booster (day 31) and the story-job payment (day 33), three fixed events demand **hours**. Together they overflow a careful schedule's planned hours:

| Event | Day(s) | Demand | Stress | If refused / missed |
|---|---|---|---|---|
| **Client C's urgent commission** | Offered day 29; deadline end of day 32 | **6,000 words (~19 h; fixed in v0.8, not searched)**; rate +25% over C's; **pays within 5 days of delivery** (an urgent favor gets paid fast; was 10 days, which landed after the day-40 move-in decision) | Counts as a rush job (§7.2) | Declinable: C's offers stop for the rest of the run, and **+4 L** (a regular client lost) |
| **The creature's illness** (the week-5 transformation/illness) | Starts day 30 | Vet visit **3 h on day 30**; extra care **+2 h/day on days 30–33** (round-4 overlay; was searched up to 3); the night of day 30 is broken (**−2 h sleep**, counted as cut sleep; tune within guardrails) | **+6 S** worry when it starts (plus +8 L as before) | Missing the extra care counts as deficit days (weighted ×2 while ill) |
| **Her deadline evening** | **Day 32** (Thursday), the same day the urgent commission is due | She asks him to be there that evening (**≥ 2 h**) | Time with her that evening relieves S normally | Missing it counts as **a missed week** for the relationship goal, plus **+4 L** |

- **Day 33: the relief evening.** If he met her deadline evening, day 33 brings a quiet evening together after both deadlines (the story-job payment also lands that day): **−3 L** (tune). It's a story beat and needs no extra hours beyond a normal evening with her.
- **Day 26: rent reminder** (story only: the landlord's note, or her asking). It needs no mechanic; it makes the day-31 rent visible in advance.
- These replace nothing; the bill tiers of the illness stay as in §4.
- The urgent commission is **hard to refuse**: in the game it's framed as a favor for a client who has been patient. Policies decide with their normal rules. Imperfect careful and ideal careful accept it if their schedule check passes with their "extra hours" allowance.
- Report how often each event is met, refused or missed, per policy.

### 3.9 Week 6: moving in together (new)

- **Day 40, the lease decision:** she suggests moving in together. Moving costs his share of a deposit plus the move: **tuned between $650 and $1,000** (start at $1,000; round 5 found $650 reaches the target). The $750 margin stays tied to the finance-good bar.
- **The option is open** only if the relationship goal is still met on day 40 **and** cash ≥ the cost + $750, so that finances stay "good" after paying.
- **If he moves in:** pay $1,000 on day 40, and the ending gets the **"moved in together"** variant (a best or good ending with their shared home).
- **If he can't afford it, or declines:** the ending notes they'll wait. The tier itself doesn't change.
- **Why:** money above the $750 bar had no value in round 4, so client C's urgent commission was always a loss for careful players. Savings now buy something the story cares about.
- **Policies:** all value-based policies move in when they can. Their money valuation should count savings toward $1,750 by day 40 (§8.5).

### 3.10 Day 21: the good day (new event relief)

- The design's breather before the pressure: a day where the lines align (a payment lands, the creature does something new, an evening with her goes well).
- **Mechanic:** on day 21 (Sunday), if the relationship need for week 3 was met and no deadline was missed in week 3: **−6 L** (event relief, tune). It can dip L below the 25 floor (§7.3). In the game it's a scene; in the simulation it's the relief.

## 4. Costs and taxes

| Item | Amount | When |
|---|---|---|
| Rent (1-bedroom, ~US national average) | 1,500 | Day 1 (paid before start), **day 31** |
| Living costs (groceries, utilities, phone/internet, transport, insurance, misc.) | 48/day on average ($2,016 over the run, $336 a week) | As weekly purchases (schedule A, below) |
| Pet food | 2/day | Daily; +50% after the first growth stage |
| Pet starter supplies | 250 | Day 1 |
| Vet: first exam + vaccines | 150 | Day 3 |
| Vet: booster visits | 100 each | Days 17 and 31 |
| Pet transformation/illness (week 5) | 300 / 500 / 800 (odds depend on pet care; round-1 odds) | ~Day 30 |
| Random small costs | 20–150 | From events (~1 per 4 days) |

**Living costs as weekly purchases (schedule A, decided 2026-12-17).** The frozen $48 a day is taken as purchases that cover a period, each week the same $336 (`costs.living_schedule` in `data/economy.yaml`):

| Purchase | When | $ each | $ over the run |
|---|---|---|---|
| Small purchases (transport, coffee, top-ups) | Weekdays (Mon–Fri) | 16 | 480 |
| Weekly groceries | Saturdays (days 6, 13, …, 41) | 130 | 780 |
| Household and pharmacy | Sundays (days 7, 14, …, 42) | 28 | 168 |
| A share of the monthly bills (phone and internet; utilities; insurance) | Thursdays (days 4, 11, 18, 25, 32, 39) | 98 | 588 |
| **Total** | | | **2,016** |

- The grocery run falls on Saturday or Sunday; the simulator's default is Saturday, and the Sunday variant (`weekly_sunday`: groceries Sunday, household Saturday) was checked as well (`sim/reports/LIVING_COSTS_CHECK.md`).
- Frugal cooking (−$6/day when taken daily) takes the same run total, $252, off the six grocery runs ($42 each).
- **Runway** (days of costs left, shown in the money app and used by the L load and the trap states) = cash ÷ $50 a day (living average + pet food), not a walk through the purchases due.
- Rounds 1–8 took $48 every day; `costs.living_schedule.enabled: false` restores that (the check's baseline). The check found schedule A within noise of daily for every player type, with slightly fewer rent-day crises; monthly bills on one day were not safe.

**Taxes: fixed at 22%** (NET = 0.78). Not a tuning lever; reference row only in the sweep. Presentation still open.

## 5. Starting state

- **Cash after day-1 rent: re-search** (§10.3). Round 4 swapped between 1,400 and 1,500; see the tie-break rule.
- **Book:** H ± 5% hours remaining (round 4: H = 57.5; re-tune).
- **Stress:** S = 5, **L = 25** (fixed; not tuned). He has just moved, money is tight, the creature is new and he isn't sure about any of it. That's real but manageable, about a quarter of the way up. **It is also the floor for L until the end of week 5** (§7.3): his situation doesn't really improve before the convergence week is through.
- Relationship: good. Pet: baby, healthy. No effects.

## 6. Money crisis, the loan, and the parents' ending

- **Crisis:** cash < 0 at the end of a day. Lifelines, in this order (each once):
  1. **Pay rent late** (if rent fell due today): +75 fee, due within 7 days.
  2. **Ask a client to pay early:** −10% of the smallest job invoice that covers the gap.
  3. **Borrow from her:** up to **400** (was 800). Shortfall + 200 buffer, within the max. The last lifeline.
- **The loan:**
  - Borrowing: **+10 S** at once (the sting of asking), then **+2 L/day** while it is open (§7).
  - **Repaying it in full: −10 L** (relief).
  - Due **7 days** after borrowing (Normal; 5 on Hard). Policies repay as soon as cash allows, keeping 2 days of costs.
- **The parents' ending** (the run ends that day) happens when:
  - the loan comes due **during the run** and isn't repaid, **or**
  - cash is below **−100** (was −300) at the end of a day with no lifeline left.
- **A loan still open on day 42** (due after the run) does **not** trigger the parents' ending. It puts finances in the **"poor"** tier (§9.1), and the ending text acknowledges that the character still owes her. Deferred rent still unpaid on day 42 counts the same way.
- **End-of-run money value** = cash + 0.9 × outstanding receivables − debts.

## 7. Stress (two layers)


### 7.1 The two layers

| Layer | What it represents | Speed | Range |
|---|---|---|---|
| **Short-term stress (S)** | Exhaustion, late nights, deadlines, temporary emotions | Rises and falls quickly | 0–100 |
| **Long-term stress (L)** | The character's situation: money, debt, the relationship, the creature's health, career, expectations of the future | Changes slowly; reduced mainly by resolving causes | 0–100 |

**Total stress T = min(100, S + L).** Efficiency, illness, the strain on her and the creature (§7.7) and the stress goal use T. The stress goal also checks L (§9.1).

**Starting values for the search:** every stress number in this section is its **spec value** (as written here), not an earlier round's tuned value. The search keeps its **guardrails** (§10.3).

### 7.2 Short-term stress (S)

| Driver | Δ S |
|---|---|
| Each paid work hour beyond 6 in a day | +2 |
| Each hour of sleep cut (including the broken night of day 30) | +4 (and next-day efficiency −5% per hour cut) |
| Each consecutive short night (< 7 h) after the first | +3 extra |
| A job due tomorrow with work remaining | +5 per job (+8 if rush) |
| A rush job in progress (client C's urgent commission counts) | +3/day |
| **A busy day:** planned obligations (paid work + book + pet care + her evening + fixed events) over **13 h** | **+1 per hour over 13** (new; tune) |
| Borrowing from her | +10 once |
| **The creature falls ill** (day 30) | **+6 once** (new) |
| **A payment arrives late** | **+3 once** (new; in addition to +3 L) |
| A bad interruption (one roll per workday, 25%) | +2 |
| **A tense evening with her** (§7.7) | **+3** (new) |
| **Sleep** (each night, after the day's changes) | −30% of S with ≥ 8 h; −15% with a short night; **exhausted sleep: if S > 70, an extra −15%** (new; tune) |
| Leisure | −2/h for the first 2 h, then −1/h (counted up to 4 h/day) |
| Time with her | −2/h; **−1/h on her crunch-week evenings** (she's stressed too; new) |
| Book hours | −2/h |
| A day with no paid work | −6 |

### 7.3 Long-term stress (L)

**Loads:**
- runway < 14 days **+2**/day (was +1; round-5 overlay), runway < 7 days +2 (instead);
- rent due +2/day;
- loan open +2/day;
- missed week +6;
- her crunch **+3**/day (v0.8; tuned only within **2–3**; round 6 searched it to +4, which made support necessary for nearly every careful run);
- pet deficit +1/day;
- the illness +8 at the start;
- the PE switch +5;
- a late payment +3;
- refusing client C's urgent commission +4;
- missing her deadline evening +4;
- each tense evening +1;
- and conversion from S (§7.4).

**Reliefs**, of two kinds:

| Kind | Reliefs |
|---|---|
| **Everyday** | A payment **−1** (was −2; at most −2/day), a calm day −1, her good week **−1.5** (was −3; round-5 overlay), the L-relieving effects (morning pages, Sunday brunch, long walk, reading nook) |
| **Event** | A book milestone −8, **the day-21 good day −6** (§3.10), rent paid −5, the illness bill paid −4, the loan repaid −10, the day-33 relief evening −3, the skip choice −5, the support events (§7.9) |

**The L floor (owner decision):**
- **Days 1–35:**
  - **Everyday reliefs** never take L below its **starting value (25)**. Until the convergence week is through, ordinary good days don't make his situation easier than the day he arrived.
  - **Event reliefs** (real accomplishments and support) can take L **down to 15**. The player then feels a real accomplishment.
  - While L is below 25, it **drifts back up by +1 a day** toward 25 (tune 0.5–2): the situation reasserts itself.
  - Loads and conversion raise L as usual.
- **Days 36–42 (resolution):** everyday reliefs stop at **10** (the steady background of freelancing in a new city); event reliefs can take L down to 0. No drift.
- Report how often each relief is "wasted" against a floor, per policy. A relief at the floor does nothing, so effects that only lower L are worth less while L sits at 25 (see §7.10 and §8.5).
### 7.4 Conversion: S becomes L

- **Too much:** at the end of a day, if S > **40**, **35%** of the excess moves from S to L. **The threshold of 40 is fixed (v0.8) and not searched:** round 6's search moved it to 60, where careful players never convert, for a score gain within noise.
- **For too long:** if S > **45** for **3+ days in a row**, L gains **+2/day** from the third day.
- **Daily cap:** L gained from conversion (both rules together) is at most **+3 per day** (spec; round 5 tuned 2).
- **Why:** round 5's tuned threshold of 70 was above anything a careful player's S reaches (median 36–39, p90 57 in week 5), so week 5 left no lasting mark on them. At 40, the convergence week converts a few points per hard day. The cap keeps the grinder, which is far above any threshold, from being hit harder.

### 7.5 Effects of stress on work

- Efficiency: 1.0 while T ≤ 50, then −1% per point of T above 50.
- Illness: T > 85 for 2+ days → 15%/day chance of an illness day (no work; cost 0–80).

### 7.6 Stress targets

With the floor, L can't ease below 25 in weeks 1–5. The arc is now: **hold at or a little above 25, rise in week 5, resolve in week 6.**

| Policy | Target |
|---|---|
| Imperfect careful | **L arc:** median L on day 14 between 25 and 32; on day 21 between **18 and 28** (the good day can dip below the floor); median peak T in days 29–35 between **55 and 75**; median L on day 42 between 12 and 28 (resolution). **Average T over the run 28–40.** S above 30 on at least **2** days of week 5 in ≥ 60% of runs (was 3; the peak and tense evenings already show week 5 is felt). Misses the stress goal in **10–15%** of runs. **Tense evenings: 0.3–1.5 per run** (stress should start to strain her and the creature in week 5) |
| Ideal careful (reference) | Meets the stress goal in ≥ 90% of runs; median peak T in days 29–35 between 50 and **75**; average T: report |
| Book-heavy | Meets the stress goal in ≥ 60% of runs |
| Grinder | Average T **60–95** (was 60–85); L ≥ 40 on day 42 in ≥ 80% of runs; fails the stress goal in ≥ 80% of runs; median days at T = 100 **≤ 30** (was ≤ 16). Restated after round 8: the old bands were met only through the unearned week-1 support that v0.9 removed. The grinder is meant to end badly; whether overwork should have an earned way back is a systems-phase question (§11) |
| **Support** (new) | "She notices" fires in **50–75%** of imperfect careful's runs. With the support events switched off, imperfect careful still reaches good or better in **≥ 45%** of runs. Support matters a lot, but it isn't the only way through week 5. Report the creature's comfort rate too |
| Trap check | L ≥ 40 entered before day 36: with the best rescue **or** the early-warning response, ≥ 25% of imperfect careful's runs recover within 7 days (§10.7). With the floor at 25, "recover" means L back below 40 |

**Tunable stress parameters**, all within guardrails (§10.3), in suggested order:
1. her crunch load (2–3) and the week-5 event sizes (illness care, broken night; the commission is fixed). Lower them first if support fires too often or the peak runs too high: L adds about 25 to every T;
2. the busy-day threshold;
3. the conversion rate and daily cap (the threshold is fixed at 40);
4. the sleep recovery shares and the exhausted-sleep bonus;
5. the L load and relief sizes;
6. the support-event sizes;
7. the strain on her and the creature.

**Not tuned:** the starting L of 25, the floor rules (25 for everyday and 15 for event reliefs until day 35; 10 for everyday reliefs after), and the structure. The drift rate is tunable (0.5–2).

**Expect side effects of the floor:** with T starting around 25–30, the efficiency penalty (T > 50), the strain tiers (T > 60), the support triggers (T ≥ 70) and the illness risk all come closer for every policy, careful players included. That's intended (stress should strain her and the creature), but the ending and money targets must hold. If they don't, report which threshold causes it rather than raising the thresholds silently.

### 7.7 Stress strains her and the creature

When the character is stressed, relationships get harder to maintain:

| Total stress at the start of the day | Evening with her | Pet care |
|---|---|---|
| T ≤ 60 | Normal | Normal |
| 60 < T ≤ 75 | 25% chance the evening is **tense** | Care need +0.25 h (the creature is unsettled) |
| T > 75 | 40% chance the evening is **tense** | Care need +0.5 h |

- **A tense evening** gives +3 S and +1 L, and **counts as only half an evening** toward the weekly relationship need. The time is still spent.
- These also apply to the weekend half-day (a tense half-day counts as half).
- In the game, a tense evening is a scene (short replies, a small argument, or her noticing); it's a writing task.
- **Watch for spirals** (§10.7): stress → tense evenings → missed weeks → more L. Report whether this loop traps players, and how often.

### 7.8 Relationship and pet (time demands)

- **Her:** ≥ 3 evenings (≥ 2 h) per week, or 2 evenings + a weekend half-day (≥ 4 h). Only evenings and weekends. Crunch weeks 4–5: 2 free evenings a week, plus the fixed deadline evening on day 32 (§3.8). Tense evenings count half (§7.7).
- **Pet care:** 2.5 h/day (days 1–13), 2 h (14–27), 1.5 h (28–42), plus stress (§7.7) and illness (§3.8) additions. A day below need is a deficit day (raises the week-5 bill tier; 25% chance of a $20–150 damage cost).

### 7.9 Support and early warning (new)

**Support events: earned, once each per run.** They reward looking after her and the creature earlier, so they support planning ahead rather than replace it.

| Event | Triggers when | Condition (earned) | Effect |
|---|---|---|---|
| **She notices** | At the end of a day with L ≥ 40 or T ≥ 70, **from day 15** (at least 2 completed weeks) | No missed relationship week in the last **3** completed weeks (or all completed weeks, if fewer), and no tense evening in the last **5** days | The next evening is spent together (counts as an evening with her). Then **−12 L, −10 S** (tune) |
| **The creature comforts him** | At the end of a day with L ≥ 40 or T ≥ 70, **from day 15** | **≤ 1** weighted pet deficit day so far | **−8 L, −5 S** (tune); no time cost |

- Support must be earned through consistent care over time, so neither event can fire before two weeks have been completed (v0.9).
- The frozen sizes are round 7's (`data/economy.yaml`): "she notices" −12 L / −5 S; the creature −4 L / −2.5 S. The creature's comfort is deliberately smaller: it comforts him; it doesn't change his situation.
- Both can happen in the same run, but each only once. In the game, these are scenes: she brings dinner and makes him stop; the creature curls up next to him while he works.
- Report how often each fires, per policy, and its effect on recovery from L ≥ 40.

**Early warning (v0.8: follows the trend).** When L has **risen by 8 or more over the last 5 days** (at the end of a day; at most once in any 7 days), the game shows a warning sign. It fires when things are getting worse fast, which is when planning ahead can still help. Round 6's fixed level (L > 35) fired for every player in week 4 and told no one anything. The sign is his body language, a line from her, a diary note. The visibility depends on difficulty; in the simulation it's just the event. Careful policies can respond by planning ahead (§10.2).

### 7.10 Retired experiment (round 6)

Round 6 tested two owner ideas as a variant: routine reliefs halving S instead of lowering L, and a "held together" period replacing "she notices". **Neither is adopted** (see `DECISIONS.md` and `SIM_REPORT_round6.md` §7):
- Halving S left careful players with more L in week 6 (27 vs. 18), and stress-goal misses rose to 22%.
- The period fired in 69% of careful runs, almost all on day 30. Careful players all met its conditions, so it duplicated the existing support.

Remove the variant's code paths, or leave them switched off. Don't run them in round 7.

## 8. Effects (roguelike layer)

### 8.1 How effects are offered
Each offer = **pick 1 of 3, or skip**.
- **Skip** gives **−5 L** (was −3; round-3 overlay applied; tune). Because every effect has a downside, skipping is a real choice. Report the skip rate per policy.
- Drawn at random from the offerable pool, with no duplicates of held effects. From day 22, efficiency and throughput effects are drawn at half weight.

| Source | When | Expected offers / run (careful) |
|---|---|---|
| Weekly reflection (guaranteed) | End of weeks 1–5 | 5 |
| Work milestone (earned) | **Every 12th completed paid job** (was 8th) | ~1–2 |
| Book milestone (earned) | Each book milestone | 0–3 |
| Shop (bought) | Always available | 0–2 |

**Target:** careful (imperfect) holds **7–9 picked effects** at the end (shop items are counted separately: report them; round 5 counted both and reached 10.5); neglectful or narrow policies, report their natural count.

### 8.2 Sizing
Efficiency effects are deliberately small (mostly +5–8%). **Effect-boost targets**, for the imperfect careful policy: average **+5–12%** over the run, **+7–15%** in the last 5 workdays (was +10–20%; lowered after specialist niche was deliberately weakened).

### 8.3 Categories, caps and synergies

| Category | Cap |
|---|---|
| efficiency | +40% |
| throughput | +15% |
| rate | +25% |
| stress_relief (multipliers on S relief) | **+30%** (was +50%) |
| book (book speed) | +20% |

Synergies (may exceed caps), unchanged: **The quiet house** (deep focus + headphones: +4% efficiency on single-project days), **First audience** (reading aloud + walk routine: pet-care overlap 0.5 → 1 h/day), **Steady hands** (loyal client + termbase: regular clients pay 2 days faster).

### 8.4 The pool (36 effects = 30 offered + 6 shop)

As in v0.4 (`data/economy.yaml`), with the round-3 overlay applied (two effects) and three effects reworked.

**v0.9 changes**

| Id | Change | Why (round 7) |
|---|---|---|
| reading_nook (shop) | Price $100 → **$125** | Bought in 100% of value-based runs at $100, and 0–1% at $150; a sure buy is not a choice |

**v0.8 changes**

| Id | Change | Why (round 6) |
|---|---|---|
| sunday_brunch | Also **−3 S** that day (keeps −3 L, 10 per brunch) | Picked 9%: its L relief was wasted at the floor |
| reading_nook (shop) | Price $150 → **$100**; also **−2 S** on days with ≥ 1 h of leisure (keeps −0.5 L) | Bought in 0–1% of value-based runs |

**v0.7 changes**

| Id | Change | Why (round 5) |
|---|---|---|
| reading_nook (shop) | Price $80 → **$150** | Bought in 100% of careful runs |
| long_walk | **1 h** every Sunday (was 2 h); −3 L, −2 S | Never picked by careful players: 2 h cost more than the relief was worth |

With the L floor (§7.3), effects that only lower L do nothing while L sits at 25. Their value should be judged by the policies' own estimate, not adjusted by hand. Report their pick rates before and after.

**v0.6 changes**

| Id | Change | Why (round 4) |
|---|---|---|
| specialist_niche | Rate bonus +12% → **+10%** | In 73% of careful's top decile (limit 70%) |
| sunday_brunch | **10 per brunch, −3 L** (round-4 overlay) | Dead at 25 / −2 L |
| nap_habit → **long_walk** (replaced) | "Long walk alone": once a week, a 2 h walk on the weekend gives **−3 L** and −2 S | Nap was dead: it needed S above 50, which careful players rarely reach. Long-term stress is what they feel |
| standing_desk → **reading_nook** (shop, replaced) | "Reading nook": $80 once; the first leisure hour each day also gives **−0.5 L** | Never bought: it relieved S from long hours, which careful players don't work |

**v0.5 changes**

| Id | Change | Why (round 3) |
|---|---|---|
| specialist_niche | Rate bonus +15% → **+12%** (overlay) | In 74% of ideal careful's top decile (limit 70%) |
| puppy_class (shop) | Price 120 → **60** (overlay) | No value-based policy bought it |
| neighbor_sitter | Cost: **1 h** of help the following Sunday (was 2 h) | Dead: the 2 h cost cancelled the care it saves |
| sunday_brunch | Also **−2 L** per brunch (shared calm time); 2 h slot counts as a half-day; 25 per brunch | Dead (0% for value-based policies) |
| night_owl | +10% on work hours beyond 8; **rush jobs add 2 S/day less** (min 0) while held; −5% on the first 4 work hours | Never picked by careful, book-heavy or grinder |

Not changed yet, re-check after the stress changes: **nap habit** (needs S above 50) and **standing desk** (needs paid hours beyond 6). **Deposit terms** and **invoice reminders** are re-checked after the valuation fix (§8.5).

**v0.4 changes (kept, except where the v0.5 table above overrides them: the neighbor and Sunday brunch)**

**Changed effects (v0.4)**

| Id | Change | Why (round 2) |
|---|---|---|
| side_class (Saturday class) | +100 → **+60** net per Saturday | Picked ~97%; in 86% of careful's top decile |
| deposit_terms | 30% on acceptance for **medium and large** jobs (was large only); **no offer penalty** (was −25% large offers). New downside: the remaining 70% is paid 3 days later than normal | Dead (picked < 10% by every policy) |
| neighbor_sitter (the neighbor) | No money cost. Cost: **2 h of help the following Sunday** (time), per use | Dead at $25/use |
| sunday_brunch | A **2 h** weekend slot counts as a half-day (was 3 h); 25 per brunch | Nearly dead (10%) |

**Stress effects mapped to the two layers**

| Id | v0.4 mechanic |
|---|---|
| morning_pages | −1 S/day **and −0.5 L/day** ("processing"); book hours relieve S by 3 (not 2); 0.5 h each morning |
| nap_habit | On days starting with S > 50: a 1 h nap gives −5 S |
| boundaries | Leisure S relief × 1.2; −1 S/day; no paid work after 19:00 (max 8 paid h/day) |
| standing_desk (shop) | Paid hours beyond 6 add +1 S each (not +2); 150 once |
| walk_routine | Pet-care hours also relieve S (−1/h); a skipped walk counts as 2 deficit days |
| reading_aloud | Book hours relieve +0.5 S more; up to 0.5 h/day of book time also counts as pet care; book speed −10% during those hours |
| margin_notes | +8% book speed; book hours relieve S by 1.5 (not 2) |
| writing_group | Weekly 2 h evening book session: +10% book speed that week; the session's S relief is doubled (within the cap) |
| quiet_company | Up to 1 h of book per evening with her counts for both; those hours relieve −1 S (not −2) |
| rush_specialist | Downside: rush jobs add +2 S/day more |

Effects that touch **L directly** are deliberately few (morning pages, Sunday brunch, long walk, reading nook, plus the skip choice): long-term stress should mostly move through the situation itself.

**Not in the pool:** her spreadsheet (story/UI only; unlocked by an evening with her).

### 8.5 Implementation notes
- Use the simplest reading where the spec is short; log choices under "Implementation" in `DECISIONS.md` and in the report.
- **Shop buys are judged by value**, like picks: a policy buys an item when its estimated value (the same `effect_value` estimate and weights) exceeds its price. This replaces round 2's fixed cash-threshold rules. Report each shop item's buy rate. Flag items no value-based policy buys.
- **Skip** is valued like any option: a policy skips when no offered effect beats the skip reward.
- **Dead effects:** held by 0% of runs, or picked < 10% of the time when offered by every value-based policy.
- **Value L reliefs against the floor (new in v0.7):** an L relief is worth only the part that takes L down toward the floor that applies on that day (§7.3), not the full amount.
- **Value savings for moving in (new in v0.6).** Policies value money above the $750 bar up to the moving-in threshold ($1,750 by day 40, §3.9) with their normal money weight. Beyond it, money is worth a quarter of that.
- **Value cash safety (v0.5).** Add a "crisis risk" term to the effect-value estimate: the expected reduction in crisis days, lifeline use and parents'-ending risk over the rest of the run, for that policy's cash path, weighted per policy in `data/policies.yaml`. Round 3 valued liquidity at almost nothing, so deposit terms stayed dead even for book-heavy, which ran out of cash in 75% of runs.

## 9. Endings

### 9.1 The five goals (simulation definitions; tune)

| Goal | Met when |
|---|---|
| **Pet kept** | ≤ 4 pet-care deficit days (weighted) over the run |
| **Relationship good** | ≤ 1 week of relationship needs missed, never 2 weeks in a row, and no loan from her that came due unpaid |
| **Book finished** | All 3 milestones by day 42 (near-finished: §3.4) |
| **Stress low/medium** | Average T over days 36–42 ≤ 60, **and** L on day 42 ≤ 40, **and** ≤ 6 days with T > 70 over the run |
| **Finances good** | See the money tiers below |

Week-5 stress reaches the ending in three ways: through conversion into L (checked on day 42), through tense evenings and an unsettled creature (the relationship and pet goals), and through lost efficiency (money).

**Money tiers**

| Tier | Condition |
|---|---|
| **Good** | No debt on day 42 (no open loan, no unpaid deferred rent) and end value ≥ **750** (≈ two weeks of living costs; tune) |
| **Okay** | No debt, end value < 750 |
| **Poor** | Debt still open on day 42 (a loan from her not yet due, or deferred rent) |
| **Parents' ending** | §6 |

Only "good" meets the finance goal.

**Moving in together** (§3.9) is a variant of the best and good endings, not a sixth goal. Report the share of runs that move in, overall and among good-or-better runs.

### 9.2 Ending tiers

| Tier | Condition |
|---|---|
| **Parents' ending** | §6; overrides everything else |
| **Best** | All five goals met |
| **Good** | Pet, relationship, stress and finances met; book not finished (near-finished or not) |
| **Mixed** | At least 3 of the 5 goals met, but not Best or Good |
| **Hard** | 2 or fewer goals met |

### 9.3 Targets (Normal difficulty)

| Policy | Finishes book | Best | Good or better | Parents' ending | Other |
|---|---|---|---|---|---|
| **Imperfect careful** | ~40–50% | ~35–45% | ~70–80% (round 4: 55%; check after the week-5 fixes) | ≤ 8% | Moves in together in **40–60%** of its good-or-better runs |
| Ideal careful (reference) | report | report | report | ≤ 2% | Upper bound for a balanced player |
| Book-heavy | ≥ 95% | ~45–55% | = best | — | Parents' ending or poor finances: 15–30%; moves in: report (expected low) |
| Grinder | ~0% | 0% | ≤ 10% | **≤ 10%** (restated after round 8; was ≤ 5%, met only through the unearned week-1 support) | — |
| Careless | ~0–5% | ~0% | ≤ 10% | — | Parents' ending or poor finances: ≥ 60% |
| Greedy-optimal | — | 0% | 0% | — | — |

Planned difficulty spread (not simulated yet): imperfect careful's best rate ~50% on Gentle, ~40% on Normal, ~25% on Hard.

## 10. Simulation spec (for the coding agent)


> **Note (v0.9):** §10.1–§10.8 describe the tuning process used in rounds 1–7 and stay for reference. Round 8 follows **§10.9** only.

### 10.1 Build
- Extend the existing simulator. Keep it seeded and deterministic; all numbers stay in `data/economy.yaml` and `data/policies.yaml`.
- **New or changed in v0.8:**
  - her crunch L load +3 (searched only within 2–3);
  - the conversion threshold fixed at 40 (out of the search);
  - the urgent commission fixed at 6,000 words;
  - the noise rule for the search (§10.3);
  - brunch and reading-nook changes;
  - the trend-based early warning;
  - the support targets (and a support-off run for imperfect careful in the main runs);
  - the relaxed targets;
  - the §7.10 variant retired.
- **Round 6's `data/economy.recommended.yaml`** (the conversion threshold back to 40) is covered by this spec. Delete the overlay.
- Keep the other round-6 tuned values as the search's start points (they're inside the guardrails), except for the numbers this spec fixes or resets.

### 10.2 Player strategies (policies)

- **Imperfect careful:** as in v0.4, but slips trigger on **busy days** too. On a day starting with T > 55, **or** a day whose planned obligations exceed 13 h (§7.2), **or** with a deadline at risk:
  - it skips a planned evening with her (30%);
  - it drops 0.5 h of pet care (20%);
  - it accepts one job that doesn't fit, with 15% chance per week.
- **Keep** imperfect careful's busy-day slip trigger fixed at **13 h** (`slip_busy_hours: 13`), separate from the tunable S busy-day threshold (owner-confirmed).
- **No slips on the creature's illness care** (days 30–33): imperfect careful always gives it. A real player puts a sick creature first. Other slips still apply.
- **Early-warning response:** when the (trend-based, §7.9) warning fires, ideal careful always plans a lighter next day. That means declining new offers that day, at most 6 paid hours, and an evening with her if one is possible. Imperfect careful does the same with a **50%** chance. Book-heavy, grinder and careless ignore it.
- Policies must handle the week-5 events with their normal rules (accept or refuse the urgent commission, give the creature's extra care, plan her deadline evening), and the **moving-in decision** (§3.9).
- All other policies as in v0.4.
- Don't change policies' book hours to hit book targets; tune H.

### 10.3 Runs

**Guardrails for every search** (new):
- Each number stays within **½× to 2×** its spec value, or within the listed range for event sizes: commission 3,000–6,000 words, illness care 1–3 h, broken night 1–4 h.
- **Reliefs never go to 0.**
- The starting L (25) and the drivers' structure are fixed.
- **The stress search also scores the ending targets** (§9.3 rows for imperfect careful, ideal careful and book-heavy), alongside §7.6, so it can't buy stress targets with endings.

**Noise rule (new in v0.8):**
- Before searching, estimate seed noise: the score difference between two independent 1,000-seed sets at the starting config.
- A searched number moves away from its current value only if the score gain is **more than twice that noise, and at least 0.05**. Otherwise it stays.
- Report the noise estimate and every move that passed it.

**Fixed, not searched:** the conversion threshold (40), the commission's words (6,000), the starting L (25), the floors.

**Tie-break for the cash ↔ stress alternation:** if a cycle repeats a previous cash value, or 3 cycles pass, stop. Among the values seen, choose the one that meets more §9.3 ending targets. If tied, choose the lower cash.

**Tuning, in this order:**
1. **Alternate the stress search and the starting-cash search until stable:** stress (§7.6) at the current cash → cash (800–2,400, step 100) → stress again → … at most 3 cycles. Stop when the cash choice and every stress parameter repeat. Report each cycle.
2. **H** for imperfect careful's book target (~40–50%).
3. **The moving-in cost** ($650–1,000, step $50) for the 40–60% target.
4. Re-check starting cash once.
5. CAT price re-check (imperfect careful picks it 40–60% when offered).

**Main runs:** 2,000 seeds × policies × {effects, no effects}, story job declinable. Also run the story job **always taken** and **client C's urgent commission always taken**, for the main policy table only, and **imperfect careful with the support events off** (for the §7.6 support target).

**Sensitivity sweep** (±25% unless noted):
- **New in v0.7:** the floor values (25 → 20 / 30; event floor 15 → 10 / 20; 10 → 5 / 15); the drift rate; the day-21 relief; the conversion threshold and share (now around 40 / 0.35).
- **From v0.6:** the support-event sizes and conditions; the early-warning response (on/off); the exhausted-sleep bonus; the moving-in cost; the relief-evening size.
- **From v0.5:** week-5 event sizes (the commission's words, the illness care hours, the broken-night hours); the busy-day threshold; the conversion daily cap; the tense-evening chances; the unsettled-creature care increase.
- **Kept from v0.4:** all v0.4 rows.
- **NET:** reference row only.

### 10.4 Metrics

Everything from round 3, plus:
- **Week 5:** per fixed event, the share met / refused / missed; S on each day of week 5 (median and 90th percentile).
- **Strain:** tense evenings per run and per week; unsettled-creature days; how many relationship weeks were missed *because of* tense evenings.
- **Stress:** median days at T = 100; daily conversion-cap hits.
- **Feedback:** the longest gap (days) without a job payment, per run (distribution).
- **L arc:** median L per day (with the 10th/90th percentile) per policy, and the §7.6 arc checkpoints.
- **Support and warning:** how often each support event fires, and on which day; early-warning responses per run; recovery from L ≥ 40 with and without them.
- **Moving in:** the share of runs where the option is open, the share that move in, and cash on day 40 (distribution).
- Everything needed for §10.7.

### 10.5 Acceptance targets (Normal, with effects, story job declinable)

(v0.9: three rows are accepted within noise; see §10.9.)

| Area | Target |
|---|---|
| Endings | The §9.3 table |
| Stress | The §7.6 table (L arc, stress-goal rates, the grinder, the trap check) |
| Imperfect careful | Lowest cash in days 28–35 in ≥ 60% of runs |
| Effects | Imperfect careful holds 7–9 **picked** effects at the end (shop items reported separately); no single offered effect in > 70% of any **value-based** policy's top decile (careless picks at random); CAT tool picked 40–60% by imperfect careful when offered; no dead effects; every shop item bought by at least one value-based policy in ≥ 10% of runs |
| Effect boost | Imperfect careful: average +5–12%, last 5 workdays **+7–15%** |
| **Feedback** (new measure) | Imperfect careful: the longest gap without a job payment is **≤ 10 days** in ≥ 80% of runs. Report the same for the others (no target) |
| Story job | Accepted by imperfect careful in ≥ 70% of runs |
| Week 5 | Imperfect careful accepts client C's urgent commission in 50–80% of runs (a real choice, not automatic either way). Taking it always (the forced variant) is a **trade-off**: it costs imperfect careful's best ending **no more than 15 points** (was 10), and **raises its moving-in share** (of good-or-better runs) by **at least 5 points** |
| Moving in | Imperfect careful moves in together in 40–60% of its good-or-better runs |

### 10.6 Report

- Rename the round-6 report to `sim/reports/SIM_REPORT_round6.md` (with its charts and headline data) before writing the new `SIM_REPORT.md`.
- Same structure as round 3. Add:
  - a **week-5 section** (the fixed events, S by day, strain);
  - an **L-arc section** (the arc chart with the floor, reliefs wasted against the floor, support events, early warning);
  - a **support section**: how often each support event fires, and imperfect careful with support off;
  - a **moving-in section**;
  - the **failure and trap analysis** (§10.7);
  - a **comparison with round 6**;
  - the **freeze summary** (§10.8).
- End with recommended config changes (an overlay, not merged), a re-run with them, and open issues needing owner decisions.

### 10.7 Failure and trap analysis (new)

The owner wants to know **why players fail, where the game is hardest, and which situations are hard to get out of.** For every policy except greedy-optimal:

**1. Why parents' endings happen.** For each parents' run, record:
- the trigger (overdue loan or the cash floor) and its day;
- the day and cause of the **first** crisis (rent day 31, deferred rent due, the vet bill, a late payment, an illness day, client C's deadline, …);
- the lifelines used, in order;
- the cash path from the first crisis to the end.

Report the **3–5 most common causal chains** per policy (e.g. "late payment day 27 → rent deferred day 31 → loan day 38 → floor day 40"), with their shares.

**2. Where the game is hardest.** For each goal, the day it was **lost for good** (e.g. the second missed week, the 5th deficit day, the day L passed 40 and never came back). Give a chart or table by week, per policy. Name the hardest windows: the days where most goals are lost.

**3. Traps: situations that are hard to get out of.** Define candidate trap states, for example:
- T ≥ 70 with L ≥ 40;
- cash runway < 3 days with a loan open;
- two weeks with a tense evening in a row;
- behind on two deadlines at once;
- the stress → tense evening → missed week → L loop (§7.7).

Find others from the data. For each state:
- how often policies enter it, and on which days;
- **recovery rate:** the share of runs that leave it within 7 days, and the share that still reach a good-or-better ending;
- a **rescue test:** from the moment of entry, switch the policy to a simple recovery action for a few days and measure the recovery rate again. Candidate actions: take a day off; decline new jobs; ask a client to pay early; spend an evening with her; skip the book. Name the action that helps most. **Also test the early-warning response and the support events:** recovery with them on and off.

A state is a **trap** if, entered before **day 36** (was 35, so weekly states ending on day 35 are tested), fewer than 20% of runs recover **even with the best rescue action**. List every trap with its entry conditions, frequency, recovery rates, and a suggested design lever (e.g. a relief event, a softer rule, an earlier warning). Traps are **design findings for the owner**: don't remove them by tuning without reporting them first.

### 10.8 Freeze summary (new; round 7 is the last economy tuning round)

End the report with a section the owner can use as the frozen economy:
1. **The final config:** every tuned number with its spec value and guardrail, in one table.
2. **Targets:** which are met and which are missed, with one line each on why a miss is acceptable or what it would take to fix.
3. **Known limitations of the simulation:** what the policies can't represent about real players, and the interpretation choices that matter most.
4. **What the game must make visible** for the balance to hold. For example: the bill calendar, the money-owed list, the warning sign, her crunch. List the places where the numbers only work if the player can see something coming.
5. **Risks to watch in playtesting:** the parameters the sensitivity sweep shows are most fragile.

After round 7, apply only the changes the owner approves. Don't start another tuning round unless asked.

### 10.9 Round 8: the verification run (v0.9; not a tuning round)

**Apply:**
- **Support conditions:**
  - she notices: 3 closed weeks and 5 days;
  - the creature: ≤ 1 deficit day;
  - both from day 15 only (at least 2 completed weeks).
- **The reading nook at $125.**
- Delete round 7's `data/economy.recommended.yaml`; its support change is covered here.
- Change nothing else in `data/economy.yaml`.

**No searches:** starting cash, H, the moving-in cost, the CAT price and every stress number stay at their round-7 values.

**Run** (2,000 seeds each):
- the six policies × {with effects, no effects} × {story job declinable, always taken};
- client C's urgent commission always taken;
- imperfect careful with the support events off;
- the trap analysis (§10.7) for imperfect careful only.

No sensitivity sweep.

**Check:**
- **Every acceptance target** (§9.3, §7.6, §10.5).
- **Accepted within noise:**
  - the commission's moving-in gain at ≥ +4 points;
  - the stress-goal misses at 9–15%;
  - tense evenings at ≥ 0.28 per run.
- **If any other target moves outside its band by more than seed noise,** report it with its likely cause and the smallest fix. **Don't tune:** the owner decides.

**Report:**
- Rename the round-7 report to `sim/reports/SIM_REPORT_round7.md` (with its charts).
- Write a short `SIM_REPORT.md` containing:
  1. the changes applied;
  2. the endings and money tables;
  3. the stress table and the L arc checkpoints;
  4. the support section (fire rates, firing day, support-off result);
  5. the full target table;
  6. a comparison with round 7;
  7. **the final freeze summary**: round 7's §18 updated with the v0.9 changes (the final config table, accepted misses, what the game must make visible, the risks for playtesting).
- End with any owner questions. Then stop: no further economy rounds unless the owner asks.

## 11. Open items this spec does not settle

- **Overwork and a way back (systems phase, not the economy):** a grinder now sits at maximum stress for about four weeks. One idea is a forced rest day after several days at maximum stress: he sleeps through it, loses the day's work and gets some short-term relief. That would be a visible consequence and a way back, not a reward. If adopted, it needs its own check against the frozen economy.

- How taxes are shown (net pay, a tax jar or a tax bill).
- How visible S and L are at each difficulty (idea: Gentle shows both layers, Normal one total level, Hard only body language).
- Exact difficulty presets (Gentle / Hard).
- Individual habits for regular clients beyond the baseline; more fixed story commissions.
- Narrative content of events and endings (the week-5 events, tense evenings, the "poor" ending text); currency and city.
- What to do about any traps the analysis finds (§10.7).
- The moving-in scene and what the "we'll wait" ending says.
- How the early warning looks at each difficulty.

## Sources for the grounding figures

- ATA / ITI / University of Leeds rates surveys and industry summaries (per-word rates, MTPE vs. translation rates)
- ProZ.com forum polls and translator guides (daily output; real-world payment terms of 30/45/60 days and late payment)
- Authors Guild / PEN America (literary translation rates, ~13¢/word average)
- Apartments.com, Zumper, ApartmentAdvisor rent reports 2026 (one-bedroom ~$1,450–1,665)
- Petco, Rover, Pawlicy guides (puppy vet, vaccine and emergency costs)