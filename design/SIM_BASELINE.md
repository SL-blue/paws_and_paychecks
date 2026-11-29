# Paws & Paychecks — Economy baseline & simulation spec (v0.5)

> Purpose: the starting numbers for the v2 financial system (money, time, stress, effects), the ending rules the economy is balanced toward, and the spec for the simulation that tests them. Written so a coding agent can build and run the simulation and write a report without further input. Companion to `STORY_CONCEPT_V2.md` and `DECISIONS.md`.
>
> All numbers are **placeholders anchored in real-world data** (US dollars, US national averages, since the city is unspecified). They are meant to be tuned by the simulation, not treated as final. Anything marked **(tune)** is expected to move.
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
| **Client C's urgent commission** | Offered day 29; deadline end of day 32 | 4,000 words (~13 h; round 4 searched it to 6,000; keep within guardrails); rate +25% over C's; pays 10 days after delivery | Counts as a rush job (§7.2) | Declinable: C's offers stop for the rest of the run, and **+4 L** (a regular client lost) |
| **The creature's illness** (the week-5 transformation/illness) | Starts day 30 | Vet visit **3 h on day 30**; extra care **+2 h/day on days 30–33** (round-4 overlay; was searched up to 3); the night of day 30 is broken (**−2 h sleep**, counted as cut sleep; tune within guardrails) | **+6 S** worry when it starts (plus +8 L as before) | Missing the extra care counts as deficit days (weighted ×2 while ill) |
| **Her deadline evening** | **Day 32** (Thursday), the same day the urgent commission is due | She asks him to be there that evening (**≥ 2 h**) | Time with her that evening relieves S normally | Missing it counts as **a missed week** for the relationship goal, plus **+4 L** |

- **Day 33: the relief evening.** If he met her deadline evening, day 33 brings a quiet evening together after both deadlines (the story-job payment also lands that day): **−3 L** (tune). It's a story beat and needs no extra hours beyond a normal evening with her.
- **Day 26: rent reminder** (story only: the landlord's note, or her asking). It needs no mechanic; it makes the day-31 rent visible in advance.
- These replace nothing; the bill tiers of the illness stay as in §4.
- The urgent commission is **hard to refuse**: in the game it's framed as a favor for a client who has been patient. Policies decide with their normal rules. Imperfect careful and ideal careful accept it if their schedule check passes with their "extra hours" allowance.
- Report how often each event is met, refused or missed, per policy.

### 3.9 Week 6: moving in together (new)

- **Day 40, the lease decision:** she suggests moving in together. Moving costs his share of a deposit plus the move: **$1,000** (tune).
- **The option is open** only if the relationship goal is still met on day 40 **and** cash ≥ $1,000 + $750, so that finances stay "good" after paying.
- **If he moves in:** pay $1,000 on day 40, and the ending gets the **"moved in together"** variant (a best or good ending with their shared home).
- **If he can't afford it, or declines:** the ending notes they'll wait. The tier itself doesn't change.
- **Why:** money above the $750 bar had no value in round 4, so client C's urgent commission was always a loss for careful players. Savings now buy something the story cares about.
- **Policies:** all value-based policies move in when they can. Their money valuation should count savings toward $1,750 by day 40 (§8.5).

## 4. Costs and taxes

| Item | Amount | When |
|---|---|---|
| Rent (1-bedroom, ~US national average) | 1,500 | Day 1 (paid before start), **day 31** |
| Living costs (groceries, utilities, phone/internet, transport, insurance, misc.) | 48/day | Daily |
| Pet food | 2/day | Daily; +50% after the first growth stage |
| Pet starter supplies | 250 | Day 1 |
| Vet: first exam + vaccines | 150 | Day 3 |
| Vet: booster visits | 100 each | Days 17 and 31 |
| Pet transformation/illness (week 5) | 300 / 500 / 800 (odds depend on pet care; round-1 odds) | ~Day 30 |
| Random small costs | 20–150 | From events (~1 per 4 days) |

**Taxes: fixed at 22%** (NET = 0.78). Not a tuning lever; reference row only in the sweep. Presentation still open.

## 5. Starting state

- **Cash after day-1 rent: re-search** (§10.3). Round 4 swapped between 1,400 and 1,500; see the tie-break rule.
- **Book:** H ± 5% hours remaining (round 4: H = 57.5; re-tune).
- **Stress:** S = 5, **L = 25** (fixed; not tuned). He has just moved, money is tight, the creature is new and he isn't sure about any of it. That's real but manageable, about a quarter of the way up. It should ease through weeks 1–3 as payments arrive and he settles in (§7.6).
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

**Starting values for the search:** every stress number in this section is its **spec value** (as written here), not round 4's tuned value. Round 4 pushed 20 of 22 numbers to the edges of their grids and cut two reliefs nearly to zero, against the design. The search now has **guardrails** (§10.3).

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

From the spec values: loads (runway +1/+2, rent due +2, loan +2/day, missed week +6, crunch +1/day, pet deficit +1, illness +8/−4, PE switch +5, late payment +3); reliefs (payment −2 (max −4/day), rent paid −5, loan repaid −10, **good week −3**, **book milestone −8**, calm day −1, skip −5). The two bold reliefs were cut to 0 and −2 in round 4; they are how resolving causes lowers L, so they stay meaningful (§10.3 guardrails). Also: **the day-33 relief evening −3** (§3.8), and the **support events** (§7.9). New from v0.5:
- Refusing client C's urgent commission: **+4 L**.
- Missing her deadline evening: **+4 L**.
- Each **tense evening** (§7.7): **+1 L**.

### 7.4 Conversion: S becomes L

- **Too much:** at the end of a day, if S > **60**, **25%** of the excess moves from S to L.
- **For too long:** if S > **45** for **3+ days in a row**, L gains **+2/day** from the third day.
- **New cap:** L gained from conversion (both rules together) is **at most +4 per day** (tune). Overwork should leave the grinder clearly strained without pinning T at 100.

### 7.5 Effects of stress on work

- Efficiency: 1.0 while T ≤ 50, then −1% per point of T above 50.
- Illness: T > 85 for 2+ days → 15%/day chance of an illness day (no work; cost 0–80).

### 7.6 Stress targets

The average-stress targets are replaced by a **target L arc**. A balanced life outside the crunch is fairly calm, so the arc matters more than the average.

| Policy | Target |
|---|---|
| Imperfect careful | **L arc:** median L on day 14 between 12 and 20 (settling in); on day 21 between 8 and 16 (the good day); median peak T in days 29–35 between **55 and 75**; median L on day 42 between 12 and 28. S above 30 on at least 3 days of week 5 in ≥ 60% of runs. Misses the stress goal in **10–15%** of runs. Average T: report (expected ~18–28) |
| Ideal careful (reference) | Meets the stress goal in ≥ 90% of runs; median peak T in days 29–35 between 50 and 70; average T: report |
| Book-heavy | Meets the stress goal in **≥ 60%** of runs (writing has a price in money worry, but it shouldn't usually ruin the ending) |
| Grinder | Average T 60–85; L ≥ 40 on day 42 in ≥ 80% of runs; fails the stress goal in ≥ 80% of runs; median days at T = 100 **≤ 5** |
| Trap check | L ≥ 40 entered before day 36: with the best rescue **or** the early-warning response, ≥ 25% of imperfect careful's runs recover within 7 days (§10.7) |

**Tunable stress parameters**, all within guardrails (§10.3), in suggested order:
1. the week-5 event sizes;
2. the busy-day threshold;
3. the conversion threshold, rate and daily cap;
4. the sleep recovery shares and the exhausted-sleep bonus;
5. the L load and relief sizes;
6. the support-event sizes;
7. the strain on her and the creature.

**Not tuned:** the starting L of 25, and the structure.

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
| **She notices** | At the end of a day with L ≥ 40 or T ≥ 70 | No missed relationship week in the last 2 weeks, and no tense evening in the last 3 days | The next evening is spent together (counts as an evening with her). Then **−12 L, −10 S** (tune) |
| **The creature comforts him** | At the end of a day with L ≥ 40 or T ≥ 70 | ≤ 2 weighted pet deficit days so far | **−8 L, −5 S** (tune); no time cost |

- Both can happen in the same run, but each only once. In the game, these are scenes: she brings dinner and makes him stop; the creature curls up next to him while he works.
- Report how often each fires, per policy, and its effect on recovery from L ≥ 40.

**Early warning.** When L first passes **30**, the game shows a warning sign: his body language, a line from her, a diary note. The visibility depends on difficulty; in the simulation it's just the event. Careful policies can respond by planning ahead (§10.2).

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

**Target:** careful (imperfect) holds **7–9** effects at the end; neglectful or narrow policies, report their natural count.

### 8.2 Sizing
Efficiency effects are deliberately small (mostly +5–8%). **Effect-boost targets** (restated for the smaller effects), for the imperfect careful policy: average **+5–12%** over the run, **+10–20%** in the last 5 workdays.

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
| Grinder | ~0% | 0% | ≤ 10% | ≤ 5% (6% in round 3; accept if ≤ 7%) | — |
| Careless | ~0–5% | ~0% | ≤ 10% | — | Parents' ending or poor finances: ≥ 60% |
| Greedy-optimal | — | 0% | 0% | — | — |

Planned difficulty spread (not simulated yet): imperfect careful's best rate ~50% on Gentle, ~40% on Normal, ~25% on Hard.

## 10. Simulation spec (for the coding agent)


### 10.1 Build
- Extend the existing simulator. Keep it seeded and deterministic; all numbers stay in `data/economy.yaml` and `data/policies.yaml`.
- **New or changed:**
  - starting L 25;
  - restored reliefs;
  - exhausted sleep;
  - the day-33 relief evening;
  - illness care 2 h and no slips on illness care;
  - moving in together (§3.9) and its valuation;
  - the support events and the early warning (§7.9);
  - the long walk and reading nook (replacing nap habit and standing desk);
  - specialist niche +10%;
  - search guardrails;
  - the tie-break rule;
  - the trap cut-off at day 36.
- **Apply all of round 4's `data/economy.recommended.yaml`** (illness care 2 h, Sunday brunch 10 / −3 L), then delete the overlay file.
- **Reset the stress numbers** to the spec values in §7 before tuning (round 4's tuned values go in the report for comparison).

### 10.2 Player strategies (policies)

- **Imperfect careful:** as in v0.4, but slips trigger on **busy days** too. On a day starting with T > 55, **or** a day whose planned obligations exceed 13 h (§7.2), **or** with a deadline at risk:
  - it skips a planned evening with her (30%);
  - it drops 0.5 h of pet care (20%);
  - it accepts one job that doesn't fit, with 15% chance per week.
- **Keep** imperfect careful's busy-day slip trigger fixed at **13 h** (`slip_busy_hours: 13`), separate from the tunable S busy-day threshold (owner-confirmed).
- **No slips on the creature's illness care** (days 30–33): imperfect careful always gives it. A real player puts a sick creature first. Other slips still apply.
- **Early-warning response** (new): when L first passes 30, ideal careful always plans a lighter next day. That means declining new offers that day, at most 6 paid hours, and an evening with her if one is possible. Imperfect careful does the same with a **50%** chance. Book-heavy, grinder and careless ignore it.
- Policies must handle the week-5 events with their normal rules (accept or refuse the urgent commission, give the creature's extra care, plan her deadline evening), and the **moving-in decision** (§3.9).
- All other policies as in v0.4.
- Don't change policies' book hours to hit book targets; tune H.

### 10.3 Runs

**Guardrails for every search** (new):
- Each number stays within **½× to 2×** its spec value, or within the listed range for event sizes: commission 3,000–6,000 words, illness care 1–3 h, broken night 1–4 h.
- **Reliefs never go to 0.**
- The starting L (25) and the drivers' structure are fixed.
- **The stress search also scores the ending targets** (§9.3 rows for imperfect careful, ideal careful and book-heavy), alongside §7.6, so it can't buy stress targets with endings.

**Tie-break for the cash ↔ stress alternation:** if a cycle repeats a previous cash value, or 3 cycles pass, stop. Among the values seen, choose the one that meets more §9.3 ending targets. If tied, choose the lower cash.

**Tuning, in this order:**
1. **Alternate the stress search and the starting-cash search until stable:** stress (§7.6) at the current cash → cash (800–2,400, step 100) → stress again → … at most 3 cycles. Stop when the cash choice and every stress parameter repeat. Report each cycle.
2. **H** for imperfect careful's book target (~40–50%).
3. Re-check starting cash once.
4. CAT price re-check (imperfect careful picks it 40–60% when offered).

**Main runs:** 2,000 seeds × policies × {effects, no effects}, story job declinable. Also run the story job **always taken** and **client C's urgent commission always taken**, for the main policy table only.

**Sensitivity sweep** (±25% unless noted):
- **New in v0.6:** the support-event sizes and conditions; the early-warning response (on/off); the exhausted-sleep bonus; the moving-in cost; the relief-evening size.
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

| Area | Target |
|---|---|
| Endings | The §9.3 table |
| Stress | The §7.6 table (L arc, stress-goal rates, the grinder, the trap check) |
| Imperfect careful | Lowest cash in days 28–35 in ≥ 60% of runs |
| Effects | Imperfect careful holds 7–9 at the end; no single offered effect in > 70% of any policy's top decile; CAT tool picked 40–60% by imperfect careful when offered; no dead effects; every shop item bought by at least one value-based policy in ≥ 10% of runs |
| Effect boost | Imperfect careful: average +5–12%, last 5 workdays +10–20% |
| **Feedback** (new measure) | Imperfect careful: the longest gap without a job payment is **≤ 10 days** in ≥ 80% of runs. Report the same for the others (no target) |
| Story job | Accepted by imperfect careful in ≥ 70% of runs |
| Week 5 | Imperfect careful accepts client C's urgent commission in 50–80% of runs (a real choice, not automatic either way). Taking it always (the forced variant) should cost imperfect careful's best ending **no more than 5 points**: moving in now gives the extra money a use |
| Moving in | Imperfect careful moves in together in 40–60% of its good-or-better runs |

### 10.6 Report

- Rename the round-4 report to `sim/reports/SIM_REPORT_round4.md` (with its charts and headline data) before writing the new `SIM_REPORT.md`.
- Same structure as round 3. Add:
  - a **week-5 section** (the fixed events, S by day, strain);
  - an **L-arc section** (the arc chart, support events, early warning);
  - a **moving-in section**;
  - the **failure and trap analysis** (§10.7);
  - a **comparison with round 4**.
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

## 11. Open items this spec does not settle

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