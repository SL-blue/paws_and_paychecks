"""Write sim/reports/SIM_REPORT.md (SIM_BASELINE.md §10.6, v0.5) from saved results.

Tables and target checks are generated from the numbers; the written commentary lives in
sim/reports/commentary.yaml (keyed by section) so it is reviewed like any other text.
"""
from pathlib import Path

import numpy as np
import yaml

from . import analysis, charts, failure
from .book import implied_start_progress
from .config import get_path
from .metrics import GOALS, MONEY_TIERS, TIERS, aggregate

POLICIES = ["imperfect_careful", "careful", "book_heavy", "grinder", "careless", "greedy_optimal"]
PLAYERS = POLICIES[:5]
NAMES = {"imperfect_careful": "Imperfect careful", "careful": "Ideal careful", "book_heavy": "Book-heavy",
         "grinder": "Grinder", "careless": "Careless", "greedy_optimal": "Greedy-optimal*", "effects": "Effects"}
MAIN = (True, False)          # with effects, story job declinable
FORCED = (True, True)         # with effects, story job always taken
VARIANT_NAMES = {(True, False): "With effects, story job declinable (main)",
                 (True, True): "With effects, story job always taken",
                 (False, False): "No effects (control), story job declinable",
                 (False, True): "No effects (control), story job always taken"}


def pct(x):
    return f"{x:.0%}" if x == x else "-"


def money(x):
    return f"{x:,.0f}" if x == x else "-"


def table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return "\n".join(out)


def aggs(matrix, variant=MAIN, names=POLICIES):
    return {p: aggregate(matrix[(p, *variant)]) for p in names}


def runs_of(matrix, variant=MAIN, names=POLICIES):
    return {p: matrix[(p, *variant)] for p in names}


def note(notes, key):
    return [notes.get(key, "").strip(), ""] if notes.get(key) else []


def met_text(rows):
    met, _, total = analysis.score(rows)
    return f"{met}/{total}"


# --- 1. tuning ---------------------------------------------------------------------------------

def stress_search_table(steps):
    rows = []
    for st in steps:
        a = st["points"][st["chosen"]]
        met, dist, total = analysis.stress_score(a)
        tried = ", ".join(f"{v:g}" for v in st["points"])
        mark = "" if st["chosen"] == st["was"] else " (moved)"
        rows.append([f"`{st['path']}`", f"{st['was']:g}", f"**{st['chosen']:g}**{mark}", tried, f"{met}/{total}", f"{dist:.3f}"])
    return table(["Parameter", "Before", "Chosen", "Values tried", "§7.6 met", "Distance"], rows)


def cash_table(search, chosen):
    rows = []
    for cash, a in search.items():
        met, dist, total = analysis.cash_score(a)
        mark = " **(chosen)**" if cash == chosen else ""
        ic, bh = a["imperfect_careful"], a["book_heavy"]
        rows.append([f"{money(cash)}{mark}", pct(ic["parents"]), pct(ic["tiers"]["best"]), pct(ic["good_or_better"]),
                     pct(ic["low_day_28_35"]), pct(a["careful"]["parents"]), pct(bh["tiers"]["best"]),
                     pct(bh["tiers"]["good"]), pct(bh["parents_or_poor"]), pct(a["grinder"]["parents"]),
                     pct(a["careless"]["parents_or_poor"]), f"{met}/{total}", f"{dist:.3f}"])
    return table(["Start cash", "Imp. careful parents (<=8%)", "Imp. careful best (35-45%)", "Imp. careful good+ (70-80%)",
                  "Imp. careful low d28-35 (>=60%)", "Ideal careful parents (<=2%)", "Book-heavy best (45-55%)",
                  "Book-heavy good (<=2%)", "Book-heavy parents/poor (15-30%)", "Grinder parents (<=5%)",
                  "Careless parents/poor (>=60%)", "Met", "Distance"], rows)


def searched_paths():
    from sim.run import STRESS_SEARCH   # local import: run.py imports this module's package
    return [p for p, _ in STRESS_SEARCH] + ["start.cash", "book.remaining_hours", "effects.pool.cat_tool.price_per_week"]


def round3_values(out_dir):
    path = Path(out_dir) / "round3_headline.yaml"
    return yaml.safe_load(path.read_text()) if path.exists() else {}


def moved_table(results, r3):
    """Every searched number: its starting value (v0.4 spec or v0.5), the tuned value, and round 3's."""
    old = dict(r3.get("tuned_stress", {}), **{"start.cash": r3.get("chosen_cash"), "book.remaining_hours": r3.get("h"),
                                              "effects.pool.cat_tool.price_per_week": r3.get("cat_price")})
    rows = []
    for path in searched_paths():
        before, after = get_path(results["config_file"], path), get_path(results["config"], path)
        r3v = old.get(path)
        rows.append([f"`{path}`", f"{before:g}", f"**{after:g}**" if after != before else f"{after:g}",
                     "-" if r3v is None else f"{r3v:g}"])
    return table(["Config key", "Start of search (v0.4 spec / v0.5)", "Tuned (round 4)", "Round 3 tuned"], rows)


def section_tuning(results, notes, out_dir):
    t, cfg = results["tuning"], results["config"]
    h = t["h"]
    lo, hi = h * (1 - cfg["book"]["remaining_hours_variation"]), h * (1 + cfg["book"]["remaining_hours_variation"])
    from sim.run import MAX_CYCLES, STRESS_SEEDS
    cycles = t["cycles"]
    stop = ("the cash choice and every stress parameter repeated" if t["stable"]
            else f"not stable after {MAX_CYCLES} cycles (the spec's maximum); the last cycle's values are used")
    lines = ["## 1. Tuning: stress and cash (alternating), H, cash re-check, CAT price", "",
             f"- **Starting cash (after day-1 rent): ${money(t['cash_2'])}** (after the cycles: ${money(t['cash_1'])}).",
             f"- **Book: H = {h:g} hours** of hard chapters left (±5% per run: {lo:.1f}–{hi:.1f} h). With a whole "
             f"book of {cfg['book']['total_hours_reference']} h (sim choice), the implied starting progress is "
             f"**{implied_start_progress(cfg):.0%}**.",
             f"- **CAT tool: ${t['cat_price']}/week.**",
             f"- **Stress/cash cycles: {len(cycles)}**; stopped because {stop}.", "",
             "Order (§10.3): stress search ↔ starting-cash search until stable (at most 3 cycles) → H → starting cash "
             "again → CAT price. Stress numbers start from the v0.4 spec values (§7.1), not round 3's.", "",
             "**Stress search.** One coordinate pass per cycle: each parameter in turn, in §7.6's suggested order, over "
             "the values listed, with the others fixed, at the cycle's current starting cash. Each point runs imperfect "
             f"careful, ideal careful, book-heavy and grinder, with effects and the story job declinable, "
             f"{STRESS_SEEDS:,} seeds. A value is chosen by the smallest total distance to the eleven §7.6 targets "
             "(shares in points of 100%, stress levels in points of 100, days at T = 100 in points of 42), then by "
             "targets met, then by closeness to the current value.", "",
             "**Cash search.** 800–2,400 in steps of 100; each point runs the five player policies, "
             f"{results['seeds']:,} seeds. Scored on the §9.3 rows except book-finish (H sets those), plus imperfect "
             "careful's low-point target: most met, then smallest distance, then lower cash.", ""]
    for c in cycles:
        moved = ", ".join(f"`{m.split('.')[-1]}`" for m in c["moved"]) or "none"
        lines += [f"### Cycle {c['cycle']}: stress pass at ${money(c['cash_before'])}, then cash → ${money(c['cash'])}", "",
                  f"Stress parameters moved in this pass: {moved}.", "", stress_search_table(c["steps"]), "",
                  f"<details><summary>Cash search, cycle {c['cycle']}</summary>", "", cash_table(c["cash_search"], c["cash"]),
                  "", "</details>", ""]
    lines += note(notes, "tuning_stress")
    rows = [[f"{hh:g}" + (" **(chosen)**" if hh == h else ""), pct(a["imperfect_careful"]["book_finished"]),
             pct(a["imperfect_careful"]["book_near_finished"]), pct(a["imperfect_careful"]["tiers"]["best"]),
             pct(a["imperfect_careful"]["good_or_better"]), pct(a["careful"]["book_finished"]),
             pct(a["book_heavy"]["book_finished"]), pct(a["book_heavy"]["tiers"]["best"])]
            for hh, a in t["h_search"].items()]
    lines += [f"### H (starting cash ${money(t['cash_1'])}); target: imperfect careful finishes ~40–50% (aim 45%)", "",
              table(["H (hours)", "Imp. careful finishes", "Imp. careful near-finished", "Imp. careful best",
                     "Imp. careful good+", "Ideal careful finishes", "Book-heavy finishes", "Book-heavy best"], rows), "",
              f"### Starting cash, re-check (H = {h:g})", "", cash_table(t["cash_search_2"], t["cash_2"]), ""]
    rows = [[f"${p}" + (" **(chosen)**" if p == t["cat_price"] else ""), pct(r)] for p, r in t["cat_rates"].items()]
    lines += ["### CAT-tool price; target: imperfect careful picks it 40–60% of the time when offered", "",
              table(["Price/week", "Imp. careful pick rate"], rows), "",
              "### All searched values: start, tuned, and round 3", "",
              "Bold = moved by the round-4 tuning. Round 3's tuned values are for comparison only (v0.5 restarts from the "
              "spec values).", "", moved_table(results, round3_values(out_dir)), ""]
    lines += note(notes, "tuning")
    return lines


# --- 2. endings --------------------------------------------------------------------------------

TIER_HEADER = (["Policy"] + [t.capitalize() for t in TIERS] + ["Good or better"]
               + [f"Goal: {g}" for g in GOALS] + ["Most missed goal (share of all runs)", "Book near-finished"])
MONEY_HEADER = ["Policy"] + [f"Money: {t}" for t in MONEY_TIERS] + ["Parents or poor", "Loan taken", "Loan after day 35",
                                                                    "Loan open on day 42"]


def tier_rows(a):
    return [[NAMES[p]] + [pct(a[p]["tiers"][t]) for t in TIERS] + [pct(a[p]["good_or_better"])]
            + [pct(a[p]["goals"][g]) for g in GOALS]
            + [f"{a[p]['most_missed']} ({pct(a[p]['most_missed_share'])})", pct(a[p]["book_near_finished"])]
            for p in a]


def money_rows(a):
    return [[NAMES[p]] + [pct(a[p]["money_tiers"][t]) for t in MONEY_TIERS] + [pct(a[p]["parents_or_poor"]),
            pct(a[p]["loan_taken"]), pct(a[p]["loan_after_35"]), pct(a[p]["loan_open_at_end"])] for p in a]


def section_endings(results, notes, matrix, heading="## 2. Endings and money tiers"):
    lines = [heading, "",
             "Tier shares of all runs; goal rates over all runs (a parents' run is measured up to its last day). "
             "\"Most missed\" counts runs that did not end with the parents. *Greedy-optimal is search-based and "
             "reads the run's future offers.", ""]
    for variant in (MAIN, FORCED):
        a = aggs(matrix, variant)
        lines += [f"### {VARIANT_NAMES[variant]}", "", table(TIER_HEADER, tier_rows(a)), "",
                  f"Money tiers ({VARIANT_NAMES[variant].split(' (')[0].lower()}): good = no debt and end value ≥ "
                  f"${money(results['config']['endings']['finance_good_min_value'])}; okay = no debt, less; poor = a loan "
                  "or deferred rent still open on day 42.", "", table(MONEY_HEADER, money_rows(a)), ""]
    return lines + note(notes, "endings")


# --- 3. stress ---------------------------------------------------------------------------------

STRESS_HEADER = ["Policy", "Average T", "Peak T d29-35 (median)", "L on day 42 (median)", "L >= 40 on day 42",
                 "Days T > 70", "Days at T = 100 (median)", "Avg T d36-42", "Conversion days", "Conversion-cap days",
                 "S moved into L", "Illness days", "Stress goal met"]


def stress_rows_table(a, matrix, variant):
    rows = []
    for p in a:
        runs = matrix[(p, *variant)]
        rows.append([NAMES[p], f"{a[p]['mean_stress']:.1f}", f"{a[p]['peak_stress_w5_p50']:.0f}",
                     f"{a[p]['long_end_p50']:.0f}", pct(a[p]["long_end_40"]), f"{a[p]['high_stress_days']:.1f}",
                     f"{a[p]['days_at_100_p50']:.0f}", f"{a[p]['stress_end_avg']:.0f}", f"{a[p]['conversion_days']:.1f}",
                     f"{a[p]['conversion_cap_hits']:.1f}",
                     f"{np.mean([r['converted'] for r in runs]):.1f}", f"{a[p]['illness_days']:.2f}",
                     pct(a[p]["goals"]["stress"])])
    return rows


def long_event_rows(matrix):
    labels = sorted({k for p in PLAYERS for r in matrix[(p, *MAIN)] for k in r["long_events"]})
    rows = []
    for label in labels:
        rows.append([label] + [f"{np.mean([r['long_events'].get(label, 0) for r in matrix[(p, *MAIN)]]):+.1f}"
                               for p in PLAYERS])
    return table(["L event (sum per run, mean)"] + [NAMES[p] for p in PLAYERS], rows)


def short_event_rows(matrix):
    labels = sorted({k for p in PLAYERS for r in matrix[(p, *MAIN)] for k in r["short_events"]})
    rows = [[label] + [f"{np.mean([r['short_events'].get(label, 0) for r in matrix[(p, *MAIN)]]):+.1f}" for p in PLAYERS]
            for label in labels]
    return table(["S event (sum per run, mean)"] + [NAMES[p] for p in PLAYERS], rows)


def section_stress(results, notes, out_dir):
    matrix = results["matrix"]
    charts_dir = out_dir / "charts"
    charts_dir.mkdir(parents=True, exist_ok=True)
    charts.stress_over_time(runs_of(matrix, MAIN, PLAYERS), charts_dir / "stress_over_time.png",
                            "Stress over time (with effects, story job declinable)")
    a = aggs(matrix, MAIN, PLAYERS)
    target = [[NAMES[p], label, v, "yes" if ok else "**no**"] for p, label, v, ok, _ in analysis.stress_rows(a)]
    lines = ["## 3. Stress (two layers)", "",
             "S = short-term, L = long-term, T = min(100, S + L), all at the end of the day before the night's sleep. "
             "\"Peak T d29-35\" = each run's highest T in the convergence week; the table shows the median over runs. "
             "\"Conversion days\" = days on which S above the threshold moved into L.", "",
             "![Stress over time](charts/stress_over_time.png)", "",
             "### Per policy (with effects, story job declinable)", "",
             table(STRESS_HEADER, stress_rows_table(a, matrix, MAIN)), "",
             f"### §7.6 stress targets: {met_text(analysis.stress_rows(a))} met", "",
             table(["Policy", "Target", "Result", "Met"], target), "",
             "### What moves L: events per run", "",
             "Situation drivers (runway, rent due, crunch, loan open, pet deficit, sustained S, calm days) are not "
             "events and are not in this table.", "", long_event_rows(matrix), "",
             "### New S events (v0.5): sum per run", "", "Borrowing's +10 S is applied directly and not listed.", "",
             short_event_rows(matrix), ""]
    return lines + note(notes, "stress")


# --- 4. per-policy summary ---------------------------------------------------------------------

SUMMARY_HEADER = ["Policy", "Parents' ending (day, median)", "via loan / floor", "Crisis", "Loan taken (repaid on time)",
                  "Lowest cash (median)", "Low in d28-35", "End value median (p10 / p90)", "Money good / okay / poor",
                  "Average T", "Rel. weeks missed", "Pet deficit days (weighted)", "Book milestones", "Book hours",
                  "Effects held", "Paid hours", "Jobs done", "Jobs late", "Story job taken"]


def summary_rows(matrix, variant):
    a = aggs(matrix, variant)
    return [[NAMES[p], f"{pct(a[p]['parents'])} ({money(a[p]['parents_day_median'])})",
             f"{pct(a[p]['parents_loan'])} / {pct(a[p]['parents_floor'])}", pct(a[p]["crisis"]),
             f"{pct(a[p]['loan_taken'])} ({pct(a[p]['loan_on_time'])})", money(a[p]["min_cash_p50"]),
             pct(a[p]["low_day_28_35"]),
             f"{money(a[p]['end_value_p50'])} ({money(a[p]['end_value_p10'])} / {money(a[p]['end_value_p90'])})",
             " / ".join(pct(a[p]["money_tiers"][t]) for t in ("good", "okay", "poor")),
             f"{a[p]['mean_stress']:.0f}", f"{a[p]['rel_weeks_missed']:.1f}", f"{a[p]['pet_deficit_days']:.1f}",
             f"{a[p]['book_milestones']:.2f}", f"{a[p]['book_hours']:.0f}", f"{a[p]['effects_count']:.1f}",
             f"{a[p]['paid_hours']:.0f}", f"{a[p]['jobs_completed']:.1f}", f"{a[p]['jobs_late']:.1f}",
             pct(a[p]["story_job_taken"])] for p in POLICIES]


def section_summary(results, notes, matrix):
    lines = ["## 5. Money, stress, time: summary per policy", "",
             "Means or shares over runs unless marked median. \"End value\" = cash + 0.9 × receivables − debts.", ""]
    for variant in (MAIN, FORCED, (False, False), (False, True)):
        lines += [f"### {VARIANT_NAMES[variant]}", "", table(SUMMARY_HEADER, summary_rows(matrix, variant)), ""]
    if "urgent_forced" in results and matrix is results["matrix"]:
        a = {p: aggregate(runs) for p, runs in results["urgent_forced"].items()}
        lines += ["### With effects, story job declinable, client C's urgent commission always taken (main policy table)", "",
                  table(TIER_HEADER, tier_rows(a)), "", table(MONEY_HEADER, money_rows(a)), ""]
    return lines + note(notes, "summary")


def section_feedback(results, notes, matrix):
    rows = []
    for variant in (MAIN, FORCED):
        a = aggs(matrix, variant)
        rows += [[NAMES[p] + (" (story forced)" if variant == FORCED else ""), f"{a[p]['pay_delay_median']:.0f}",
                  f"{a[p]['pay_gap_p50']:.0f}", f"{a[p]['pay_gap_p90']:.0f}", pct(a[p]["pay_gap_le_10"])]
                 + [f"{x:.1f}" for x in a[p]["payments_per_week_job"]] + [pct(a[p]["every_week_paid_job"])] for p in PLAYERS]
    return ["### Feedback: the longest gap without a job payment (with effects)", "",
            "v0.5 measure (§10.4): per run, the longest gap in days between job payments (the day-1 job and deposits "
            "included, pre-move invoices excluded), counting from day 1 and up to day 42. Target: imperfect careful ≤ 10 "
            "days in ≥ 80% of runs; the others are reported. Round 3's weekly measure is kept on the right for comparison.", "",
            table(["Policy", "Median days delivery→payment", "Longest gap (median)", "Longest gap (p90)", "Gap ≤ 10 days",
                   "Job payments wk1", "wk2", "wk3", "wk4", "wk5", "wk6", "Job payment every week (round-3 measure)"],
                  rows), ""] + note(notes, "feedback")


# --- 5. targets --------------------------------------------------------------------------------

def target_rows(results, matrix, variant):
    a = aggs(matrix, variant)
    eff = analysis.effects_summary(runs_of(matrix, variant), results["config"])
    return [[NAMES.get(p, p), t, v, "yes" if ok else "**no**"] for p, t, v, ok in analysis.check_targets(a, eff)]


def targets_met(results, matrix, variant=MAIN):
    rows = target_rows(results, matrix, variant)
    return sum(1 for r in rows if r[3] == "yes"), len(rows)


def section_targets(results, notes, matrix, heading="## 6. Acceptance targets (§10.5)"):
    main = target_rows(results, matrix, MAIN)
    forced = target_rows(results, matrix, FORCED)
    rows = [m + [f[2], f[3]] for m, f in zip(main, forced)]
    met = sum(1 for r in main if r[3] == "yes")
    lines = [heading, "",
             f"Main variant (with effects, story job declinable): **{met} of {len(main)} met.** "
             "The right-hand columns repeat the check with the story job always taken.", "",
             table(["Policy", "Target", "Result (declinable)", "Met", "Result (always taken)", "Met"], rows), ""]
    return lines + note(notes, "targets")


# --- 6. charts ---------------------------------------------------------------------------------

def section_charts(results, notes, out_dir):
    charts_dir = out_dir / "charts"
    charts_dir.mkdir(parents=True, exist_ok=True)
    runs = runs_of(results["matrix"])
    charts.cash_over_time(runs, charts_dir / "cash_over_time.png", "Cash over time (with effects, story job declinable)")
    charts.lowest_cash_day(runs, charts_dir / "lowest_cash_day.png", "Day of lowest cash (with effects, story job declinable)")
    lines = ["## 7. Cash charts", "", "![Cash over time](charts/cash_over_time.png)", "",
             "![Day of lowest cash](charts/lowest_cash_day.png)", ""]
    if "recommended" in results:
        rruns = runs_of(results["recommended"]["matrix"])
        charts.cash_over_time(rruns, charts_dir / "cash_over_time_recommended.png", "Cash over time, recommended config")
        charts.stress_over_time(runs_of(results["recommended"]["matrix"], MAIN, PLAYERS),
                                charts_dir / "stress_over_time_recommended.png", "Stress over time, recommended config")
    return lines + note(notes, "charts")


# --- 7. effects --------------------------------------------------------------------------------

SOURCES = ("weekly_reflection", "work_milestone", "book_milestone")


def section_effects(results, notes, matrix, heading="## 8. Effects"):
    cfg = results["config"]
    summary = analysis.effects_summary(runs_of(matrix), cfg)
    reports = summary["reports"]
    a = aggs(matrix)
    src_rows = []
    for p, rep in reports.items():
        s = rep["sources"]
        src_rows.append([NAMES[p], f"{s.get('weekly_reflection', 0):.1f}", f"{s.get('work_milestone', 0):.2f}",
                         f"{s.get('book_milestone', 0):.2f}", f"{s.get('shop', 0):.2f}", pct(rep["skip_rate"]),
                         " / ".join(pct(rep["skip_by_source"].get(src, float("nan"))) for src in SOURCES),
                         f"{rep['held_mean']:.1f}",
                         f"{a[p]['avg_effect_boost']:+.1%} / {a[p]['end_effect_boost']:+.1%}"])
    lines = [heading, ""] + note(notes, "effects_method") + [
        "### Offers by source, skips and effects held (per run, mean)", "",
        table(["Policy", "Weekly", "Work milestone", "Book milestone", "Shop buys", "Skip rate",
               "Skip rate: weekly / work / book", "Held at end", "Effect boost avg / last 5 workdays"], src_rows), "",
        "Targets: imperfect careful holds 7–9 (§8.1); its boost is +5–12% on average and +10–20% in the last 5 "
        "workdays (§8.2). \"Effect boost\" = the effects' multiplier on pay per paid hour (efficiency × throughput × "
        "rate effects), averaged over the hours worked. Careless never skips (it picks at random).", ""]
    pool = cfg["effects"]["pool"]
    rows = []
    for e in pool:
        if pool[e].get("shop"):
            continue
        row = [e, pool[e]["category"] + (" 📖" if pool[e].get("book_speed") else "")]
        for p in POLICIES:
            rate = reports[p]["pick_rate"].get(e)
            row.append(pct(rate) if rate is not None else "-")
        for p in POLICIES:
            row.append(f"{pct(reports[p]['all_share'].get(e, 0))} / {pct(reports[p]['top_share'].get(e, 0))}")
        rows.append(row)
    lines += ["### Offered effects: pick rate when offered, and share of runs holding each", "",
              "Left block: pick rate when the effect is one of the three offered. Right block: share of all runs holding "
              "it at the end / share of top-decile runs (by end value) that picked it from an offer.", "",
              table(["Effect", "Category"] + [f"pick: {NAMES[p]}" for p in POLICIES]
                    + [f"held all / top10: {NAMES[p]}" for p in POLICIES], rows), ""]
    shop_rows = [[e, pool[e]["category"], f"${pool[e].get('price', 0)}" + (f" + ${pool[e]['price_per_week']}/wk"
                  if pool[e].get("price_per_week") else "")] + [pct(reports[p]["buy_rate"][e]) for p in POLICIES]
                 for e in analysis.effects_shop(cfg)]
    lines += ["### Shop items: share of runs that bought each", "",
              "Value-based policies buy when the item's estimated value exceeds its price (§8.5), keeping a cash reserve. "
              "Careless buys at random.", "",
              table(["Item", "Category", "Price"] + [NAMES[p] for p in POLICIES], shop_rows), ""]
    dead, unsold = summary["dead"], summary["unsold_shop"]
    lines += [f"**Dead effects** (held by no run of any policy, or picked < 10% of the time when offered by every "
              f"value-based policy): {', '.join(dead) if dead else 'none'}.", "",
              f"**Shop items no value-based policy buys in ≥ 10% of runs:** {', '.join(unsold) if unsold else 'none'}.", ""]
    syn_rows = [[NAMES[p]] + [pct(reports[p]["synergy_share"][s]) for s in cfg["effects"]["synergies"]] for p in POLICIES]
    lines += ["### Synergies: share of runs holding both effects", "",
              table(["Policy"] + list(cfg["effects"]["synergies"]), syn_rows), ""]
    cats = ["efficiency", "throughput", "rate", "stress_relief", "book"]
    cap_rows = [[NAMES[p]] + [pct(reports[p]["cap_hit_share"][c]) for c in cats] for p in POLICIES]
    lines += ["### Cap hits: share of runs where a category's summed bonus went over its cap at least once", "",
              table(["Policy"] + [f"{c} (cap +{cfg['effects']['caps'][c]:.0%})" for c in cats], cap_rows), ""]
    pair_rows = [[NAMES[p], ", ".join(f"{x}+{y} (×{lift:.2f})" for (x, y), lift in reports[p]["top_pairs"][:3]) or "-"]
                 for p in POLICIES]
    lines += ["### Combos over-represented in the top decile (lift = share in top 10% / share overall)", "",
              table(["Policy", "Top combos"], pair_rows), ""]
    return lines + note(notes, "effects")


# --- 8. clients, story job, imperfect careful's slips -------------------------------------------

def section_clients(results, notes, matrix):
    rows = []
    for variant in (MAIN, FORCED):
        a = aggs(matrix, variant)
        rows += [[NAMES[p] + (" (story forced)" if variant == FORCED else ""),
                  f"{a[p]['regular_jobs']['A']:.1f}", f"{a[p]['regular_jobs']['B']:.1f}", f"{a[p]['regular_jobs']['C']:.1f}",
                  pct(a[p]["story_job_taken"]), pct(a[p]["story_declined"])] for p in POLICIES]
    ic = matrix[("imperfect_careful", *MAIN)]
    slips = {k: np.mean([r["slips"].get(k, 0) for r in ic]) for k in ("her", "pet", "job")}
    return ["## 9. Regular clients, the story job and imperfect careful's slips", "",
            "Jobs accepted per run from each regular client (B includes the day-1 job; A includes the story job).", "",
            table(["Policy", "Client A jobs", "Client B jobs", "Client C jobs", "Story job taken", "Story job declined"], rows),
            "", f"**Imperfect careful's slips per run (main variant):** {slips['her']:.2f} skipped evenings with her, "
            f"{slips['pet']:.2f} days with 0.5 h less pet care, {slips['job']:.2f} jobs accepted that didn't fit.", ""] \
        + note(notes, "clients")


# --- week 5 ------------------------------------------------------------------------------------------

EVENTS = (("urgent", "Client C's urgent commission"), ("illness", "The creature's illness care (days 30-33)"),
          ("her_evening", "Her deadline evening (day 32)"))


def week5_event_rows(a):
    rows = []
    for p in a:
        ev = a[p]["week5_events"]
        rows.append([NAMES[p]] + [" / ".join(pct(ev[e][k]) for k in ("met", "refused", "missed")) for e, _ in EVENTS])
    return rows


def short_by_day(runs, days=range(29, 36)):
    out = []
    for d in days:
        vals = [r["short_series"][d - 1] for r in runs if len(r["short_series"]) >= d]
        out.append(f"{np.median(vals):.0f} / {np.percentile(vals, 90):.0f}" if vals else "-")
    return out


def section_week5(results, notes, matrix):
    a = aggs(matrix, MAIN)
    rows_s = [[NAMES[p]] + short_by_day(matrix[(p, *MAIN)]) + [pct(a[p]["s30_w5_3days"])] for p in POLICIES]
    strain = [[NAMES[p], f"{a[p]['tense_count']:.2f}", " / ".join(f"{x:.2f}" for x in a[p]["tense_per_week"]),
               f"{a[p]['her_weeks_lost_to_tense']:.2f}", f"{a[p]['unsettled_days']:.1f}", f"{a[p]['busy_days']:.1f}",
               f"{a[p]['rel_weeks_missed']:.2f}"] for p in POLICIES]
    lines = ["## 4. Week 5: the convergence week", "",
             "### The fixed events: met / refused / missed (share of all runs)", "",
             "The urgent commission is \"met\" when it is delivered by the end of day 32 and \"missed\" when it is "
             "late or never delivered. The illness care is \"missed\" if any day of 30–33 is a pet-care deficit day. "
             "Her deadline evening is \"missed\" when he spends less than 2 h with her that evening. A run that ended "
             "with the parents before the event counts in none of the three.", "",
             table(["Policy"] + [f"{name} (met / refused / missed)" for _, name in EVENTS], week5_event_rows(a)), ""]
    if "urgent_forced" in results and matrix is results["matrix"]:
        f = {p: aggregate(runs) for p, runs in results["urgent_forced"].items()}
        rows = [[NAMES[p], pct(a[p]["urgent_taken"]), f"{pct(a[p]['tiers']['best'])} → {pct(f[p]['tiers']['best'])}",
                 f"{pct(a[p]['good_or_better'])} → {pct(f[p]['good_or_better'])}",
                 f"{pct(a[p]['parents'])} → {pct(f[p]['parents'])}",
                 f"{pct(a[p]['goals']['stress'])} → {pct(f[p]['goals']['stress'])}",
                 f"{a[p]['peak_stress_w5_p50']:.0f} → {f[p]['peak_stress_w5_p50']:.0f}"] for p in POLICIES]
        lines += ["### Declinable vs. always taken (client C's urgent commission)", "",
                  table(["Policy", "Accepts it (declinable)", "Best", "Good or better", "Parents' ending", "Stress goal met",
                         "Peak T d29-35 (median)"], rows), ""]
    lines += ["### Short-term stress S on each day of week 5 (median / 90th percentile)", "",
              "End of day, before the night's sleep. Target (§7.6): imperfect careful has S above 30 on at least 3 days "
              "of week 5 in ≥ 60% of runs (last column).", "",
              table(["Policy"] + [f"d{d}" for d in range(29, 36)] + ["S > 30 on >= 3 days"], rows_s), "",
              "### Strain on her and the creature (§7.7), per run", "",
              "\"Weeks lost to tense evenings\" = relationship weeks that would have been met if tense evenings had "
              "counted in full. \"Busy days\" = days with planned obligations over the busy-day threshold.", "",
              table(["Policy", "Tense evenings", "...per week (wk1-6)", "Weeks lost to tense evenings",
                     "Unsettled-creature days", "Busy days", "Relationship weeks missed"], strain), ""]
    return lines + note(notes, "week5")


# --- failure and trap analysis -------------------------------------------------------------------------

def section_failure(results, notes):
    matrix = results["matrix"]
    lines = ["## 10. Failure and trap analysis (§10.7)", "", "Main variant (with effects, story job declinable). Every "
             "player policy; greedy-optimal is left out.", "", "### 10.1 Why parents' endings happen", ""]
    lines += note(notes, "failure_method")
    for p in analysis.MAIN_PLAYER, "careful", "book_heavy", "grinder", "careless":
        runs = matrix[(p, *MAIN)]
        chains = analysis.parents_chains(runs)
        n = sum(1 for r in runs if r["parents"])
        if not n:
            lines += [f"**{NAMES[p]}:** no parents' endings.", ""]
            continue
        causes = ", ".join(f"{c} {pct(v)}" for c, v in analysis.first_causes(runs).items())
        path = analysis.cash_path_after_crisis(runs)[:8]
        lines += [f"**{NAMES[p]}:** {n} parents' endings ({pct(n / len(runs))} of runs). First-crisis causes: {causes}. "
                  f"Median cash on the first 8 days from the first crisis: {', '.join(money(x) for x in path)}.", "",
                  table(["Most common chains (median days)", "Share of parents' runs", "Share of all runs"],
                        [[c, pct(sp), pct(sa)] for c, sp, sa in chains]), ""]
    lines += note(notes, "failure_parents")
    lines += ["### 10.2 Where the game is hardest: the week each goal is lost for good", "",
              "Share of all runs that lose each goal for good in each week. Lost for good: pet = the deficit day that "
              "takes the weighted count above 4; relationship = the second missed week, or a second missed week in a "
              "row (or the loan coming due unpaid); book = the day the remaining work no longer fits the policy's own "
              "book hours at base speed (or day 42); stress = the 7th day with T > 70, or the first day of the final "
              "stretch with L > 40 (or day 42 if only the day-36–42 average fails); finances = the parents' day, the "
              "day the debt still open on day 42 was taken, or the first day of the final stretch below the $750 "
              "money value.", ""]
    for p in PLAYERS:
        runs = matrix[(p, *MAIN)]
        by = analysis.goals_lost_by_week(runs)
        rows = [[g] + [pct(x) for x in by[g]] + [pct(sum(by[g]))] for g in GOALS]
        hard = "; ".join(f"day {d} ({n:.2f} goals per run)" for d, n in analysis.hardest_days(runs))
        lines += [f"**{NAMES[p]}.** Hardest days: {hard}.", "",
                  table(["Goal lost in"] + [f"wk{w}" for w in range(1, 7)] + ["Total"], rows), ""]
    lines += note(notes, "failure_hardest")
    traps = results.get("traps", {})
    lines += ["### 10.3 Traps: situations that are hard to get out of", "",
              f"Each state is checked at the end of every day. \"Recovers\" = the state lets go on at least one day "
              f"within {failure.RECOVERY_DAYS} days of its first entry. Recovery rates use runs that entered before day "
              f"{failure.ENTRY_BEFORE}. Rescue: from the morning after entry, the policy switches to one simple action "
              "(lengths in `data/policies.yaml` `rescue`), then goes back to its normal rules; the same seeds are re-run. "
              f"A **trap** = fewer than {analysis.TRAP_LIMIT:.0%} recover even with the best rescue action "
              f"(judged only with ≥ {analysis.MIN_TRAP_RUNS} entering runs).", "",
              table(["State", "Definition"], [[f"`{k}`", v] for k, v in failure.TRAP_STATES.items()]), ""]
    found = []
    for p in PLAYERS:
        rows = []
        for state in failure.TRAP_STATES:
            t = traps.get((p, state))
            if not t:
                continue
            b, res = t["base"], t["rescue"]
            best = max(res, key=lambda k: (res[k]["recovered"], k)) if res else None
            best_rate = res[best]["recovered"] if best else float("nan")
            is_trap = bool(res) and best_rate < analysis.TRAP_LIMIT
            if is_trap:
                found.append((p, state, b, best, res[best]))
            cells = [" / ".join(pct(res[a][k]) for k in ("recovered", "good_or_better")) if a in res else "-"
                     for a in RESCUE_ACTIONS]
            rows.append([f"`{state}`" + (" **TRAP**" if is_trap else ""), pct(b["entered"]), pct(b["entered_early"]),
                         money(b["entry_day_p50"]), f"{pct(b['recovered'])} / {pct(b['good_or_better'])}"] + cells
                        + [best or "-"])
        lines += [f"**{NAMES[p]}** (each cell: recovered within 7 days / good-or-better ending)", "",
                  table(["State", "Entered", "Entered before d35", "Entry day (median)", "No rescue"]
                        + [a.replace("_", " ") for a in RESCUE_ACTIONS] + ["Best action"], rows), ""]
    lines += ["### 10.4 Traps found", ""]
    if found:
        lines += [table(["Policy", "State", "Entered before d35", "Entry day (median)", "Recovery: none / best rescue",
                         "Best action", "Good+ with best action"],
                        [[NAMES[p], f"`{s_}`", pct(b["entered_early"]), money(b["entry_day_p50"]),
                          f"{pct(b['recovered'])} / {pct(r['recovered'])}", best, pct(r["good_or_better"])]
                         for p, s_, b, best, r in found]), ""]
    else:
        lines += ["No state meets the trap definition.", ""]
    return lines + note(notes, "traps")


RESCUE_ACTIONS = ("day_off", "decline_jobs", "early_payment", "her_evening", "skip_book")


# --- 9. sensitivity ----------------------------------------------------------------------------

def sens_rows(base, sweep, ranked):
    rows = []
    for param, sw in ranked:
        (l1, lo), (l2, hi) = sweep[param].items()

        def cell(p, k):
            return f"{pct(analysis.metric(lo[p], k))} / {pct(analysis.metric(base[p], k))} / {pct(analysis.metric(hi[p], k))}"
        rows.append([f"{param} ({l1} / {l2})", f"{sw * 100:.0f} pp" if sw is not None else "(reference)",
                     cell("imperfect_careful", "best"), cell("imperfect_careful", "good_or_better"),
                     cell("imperfect_careful", "stress_goal_missed"), cell("imperfect_careful", "book_finished"),
                     cell("careful", "stress_goal_missed"), cell("book_heavy", "best"), cell("book_heavy", "parents_or_poor"),
                     cell("grinder", "stress_goal_missed"), cell("careless", "parents_or_poor")])
    return rows


def section_sensitivity(results, notes):
    base = aggs(results["matrix"], MAIN, PLAYERS)
    sweep, ref = results["sensitivity"], results["reference_rows"]
    ranked = analysis.sensitivity_rank(base, sweep)
    rows = sens_rows(base, sweep, ranked) + sens_rows(base, ref, [(k, None) for k in ref])
    return ["## 11. Sensitivity", "",
            "Each parameter at its low / baseline / high value (±25% unless stated), all else at the tuned config, "
            f"with effects and the story job declinable, {results['seeds']:,} seeds per point. Sorted by the largest "
            "change in any player policy's parents' / best / good-or-better / stress-goal-missed share. NET is fixed "
            "(§4) and shown as a reference row only. \"Stress missed\" = share of runs missing the stress goal.", "",
            table(["Parameter", "Max swing", "Imp. careful best", "Imp. careful good+", "Imp. careful stress missed",
                   "Imp. careful finishes book", "Ideal careful stress missed", "Book-heavy best",
                   "Book-heavy parents/poor", "Grinder stress missed", "Careless parents/poor"], rows), ""] \
        + note(notes, "sensitivity")


# --- comparison with round 3 -------------------------------------------------------------------------

def section_round3(results, notes, out_dir):
    r3 = round3_values(out_dir)
    if not r3:
        return []
    a = aggs(results["matrix"])
    rows = []
    for p in POLICIES:
        old, new = r3["policies"][p], a[p]
        rows.append([NAMES[p], f"{pct(old['parents'])} → {pct(new['parents'])}", f"{pct(old['best'])} → {pct(new['tiers']['best'])}",
                     f"{pct(old['good_or_better'])} → {pct(new['good_or_better'])}",
                     f"{pct(old['book_finished'])} → {pct(new['book_finished'])}",
                     f"{pct(old['finance_good'])} → {pct(new['finance_good'])}",
                     f"{pct(old['stress_goal'])} → {pct(new['goals']['stress'])}",
                     f"{old['mean_stress']:.0f} → {new['mean_stress']:.0f}",
                     f"{old['peak_stress_w5_p50']:.0f} → {new['peak_stress_w5_p50']:.0f}",
                     f"{old['long_end_p50']:.0f} → {new['long_end_p50']:.0f}",
                     f"{money(old['end_value_p50'])} → {money(new['end_value_p50'])}",
                     f"{old['effects_count']:.1f} → {new['effects_count']:.1f}",
                     f"{old['avg_effect_boost']:+.0%} → {new['avg_effect_boost']:+.0%}",
                     f"{pct(old['story_job_taken'])} → {pct(new['story_job_taken'])}"])
    return ["## 12. Comparison with round 3", "",
            f"Round 3 (spec v0.4, `SIM_REPORT_round3.md`): starting cash ${money(r3['chosen_cash'])}, H = {r3['h']:g} h, "
            "stress numbers tuned far from the spec, no week-5 events. Round 4: the tuned v0.5 config. Both: with effects, "
            "story job declinable, 2,000 seeds. Round 3's tuned stress numbers are in §1 (last table).", "",
            table(["Policy", "Parents' ending", "Best", "Good or better", "Book finished", "Finances good", "Stress goal met",
                   "Average T", "Peak T d29-35", "L day 42 (median)", "End value (median)", "Effects held",
                   "Effect boost (avg)", "Story job taken"], rows), ""] + note(notes, "round3")


# --- 11. recommended changes and re-run ------------------------------------------------------------

def section_recommended(results, notes):
    if "recommended" not in results:
        return ["## 13. Recommended changes", "", "(No `data/economy.recommended.yaml` found.)", ""]
    rec = results["recommended"]
    rows = [[f"`{c['key']}`", c["from"], c["to"], c["why"], c["expected"]] for c in rec["overlay"]["rationale"]]
    met, total = targets_met(results, rec["matrix"])
    base_met, _ = targets_met(results, results["matrix"])
    a = aggs(rec["matrix"], MAIN, PLAYERS)
    lines = ["## 13. Recommended changes and re-run", "",
             "The changes live in `data/economy.recommended.yaml` as an overlay on the tuned config. They are "
             "**not** merged into `economy.yaml`, pending the owner's review.", "",
             table(["Config key", "Tuned value", "Recommended", "Why", "Expected effect"], rows), "",
             f"**Result:** {met} of {total} targets met (tuned config: {base_met}).", ""]
    lines += note(notes, "recommended_intro")
    lines += section_targets(results, {}, rec["matrix"], "### Acceptance targets with the recommendations")
    lines += section_endings(results, {}, rec["matrix"], "### Endings with the recommendations")
    lines += ["### Stress with the recommendations", "", table(STRESS_HEADER, stress_rows_table(a, rec["matrix"], MAIN)), "",
              "![Stress over time, recommended](charts/stress_over_time_recommended.png)", "",
              "![Cash over time, recommended](charts/cash_over_time_recommended.png)", ""]
    return lines + note(notes, "recommended")


def write(results, out_dir):
    out_dir = Path(out_dir)
    notes_path = out_dir / "commentary.yaml"
    notes = yaml.safe_load(notes_path.read_text()) if notes_path.exists() else {}
    lines = ["# Paws & Paychecks: economy simulation report — round 4 (spec v0.5)", ""]
    lines += note(notes, "intro")
    lines += [f"Reproduce with `python -m sim.run --all` ({results['seeds']:,} seeds per policy and variant; "
              "deterministic per (config, policy, seed)). Earlier rounds: `SIM_REPORT_round1.md`, `SIM_REPORT_round2.md`, "
              "`SIM_REPORT_round3.md`.", ""]
    lines += note(notes, "toc")
    lines += section_tuning(results, notes, out_dir)
    lines += section_endings(results, notes, results["matrix"])
    lines += section_stress(results, notes, out_dir)
    lines += section_week5(results, notes, results["matrix"])
    lines += section_summary(results, notes, results["matrix"])
    lines += section_feedback(results, notes, results["matrix"])
    lines += section_targets(results, notes, results["matrix"])
    lines += section_charts(results, notes, out_dir)
    lines += section_effects(results, notes, results["matrix"])
    lines += section_clients(results, notes, results["matrix"])
    lines += section_failure(results, notes)
    lines += section_sensitivity(results, notes)
    lines += section_round3(results, notes, out_dir)
    lines += section_recommended(results, notes)
    lines += ["## 14. Open issues", ""] + note(notes, "open_issues")
    text = "\n".join(lines)
    while "\n\n\n" in text:
        text = text.replace("\n\n\n", "\n\n")
    (out_dir / "SIM_REPORT.md").write_text(text)


__all__ = ["write"]
