"""Write sim/reports/SIM_REPORT.md (SIM_BASELINE.md §10.6 and §10.8, v0.8) from saved results.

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
         "grinder": "Grinder", "careless": "Careless", "greedy_optimal": "Greedy-optimal*", "effects": "Effects",
         analysis.SUPPORT_OFF: "Imperfect careful, support off"}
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


def support_off_runs(results, matrix):
    """Imperfect careful's support-off runs (v0.8) that belong to `matrix` (main or recommended), or None."""
    if matrix is results["matrix"]:
        return results.get("support_off")
    rec = results.get("recommended", {})
    return rec.get("support_off") if matrix is rec.get("matrix") else None


def with_support_off(results, matrix, a, variant=MAIN):
    """`a` plus the support-off aggregate (main variant only), so the §7.6 support row can be checked."""
    runs = support_off_runs(results, matrix)
    if runs and variant == MAIN:
        a = dict(a, **{analysis.SUPPORT_OFF: aggregate(runs)})
    return a


def runs_of(matrix, variant=MAIN, names=POLICIES):
    return {p: matrix[(p, *variant)] for p in names}


def note(notes, key):
    return [notes.get(key, "").strip(), ""] if notes.get(key) else []


def met_text(rows):
    met, _, total = analysis.score(rows)
    return f"{met}/{total}"


# --- 1. tuning ---------------------------------------------------------------------------------

def stress_search_table(steps, threshold):
    rows = []
    for st in steps:
        a = st["points"][st["chosen"]]
        met, dist, total = analysis.stress_score(a)
        s_met = analysis.score(analysis.stress_rows(a))
        tried = ", ".join(f"{v:g}" for v in st["points"])
        mark = "" if st["chosen"] == st["was"] else " (moved)"
        best = st.get("best", st["chosen"])
        gain = st.get("gain", 0.0)
        verdict = "-" if best == st["was"] else (f"{best:g}: moved" if st["chosen"] != st["was"] else f"{best:g}: kept (within noise)")
        rows.append([f"`{st['path']}`", f"{st['was']:g}", f"**{st['chosen']:g}**{mark}", tried, verdict,
                     f"{gain:.3f}", f"{s_met[0]}/{s_met[2]}", f"{met}/{total}", f"{dist:.3f}"])
    return table(["Parameter", "Before", "Chosen", "Values tried", f"Best value (gain needed > {threshold:.3f})",
                  "Gain of best", "§7.6 met", "§7.6 + endings met", "Distance"], rows)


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
    return [p for p, _, _ in STRESS_SEARCH] + ["start.cash", "book.remaining_hours", "moving_in.cost",
                                               "effects.pool.cat_tool.price_per_week"]


def guardrail_text(path):
    from sim.run import GUARDRAIL_RANGES, STRESS_SEARCH
    spec = {p: s for p, s, _ in STRESS_SEARCH}.get(path)
    if spec is None:
        return "$650 to $1,000" if path == "moving_in.cost" else "-"
    lo, hi = GUARDRAIL_RANGES.get(path, sorted((spec / 2, spec * 2)))
    return f"{lo:g} to {hi:g}"


def previous_values(out_dir):
    path = Path(out_dir) / "round6_headline.yaml"
    return yaml.safe_load(path.read_text()) if path.exists() else {}


def spec_value(path):
    from sim.run import FIXED, STRESS_SEARCH
    spec = {p: s for p, s, _ in STRESS_SEARCH}
    return spec.get(path, FIXED.get(path))


def round6_values(r6):
    return dict(r6.get("tuned_stress", {}), **{"start.cash": r6.get("chosen_cash"), "book.remaining_hours": r6.get("h"),
                                               "moving_in.cost": r6.get("moving_in_cost"),
                                               "effects.pool.cat_tool.price_per_week": r6.get("cat_price")})


def moved_table(results, r6):
    """Every searched number: the start of the search (round 6's tuned value, or the v0.8 reset), its v0.8 spec value,
    the guardrail range, the round-7 value, and round 6's."""
    old = round6_values(r6)
    rows = []
    for path in searched_paths():
        before, after = get_path(results["config_file"], path), get_path(results["config"], path)
        spec, r6v = spec_value(path), old.get(path)
        rows.append([f"`{path}`", f"{before:g}", "-" if spec is None else f"{spec:g}", guardrail_text(path),
                     f"**{after:g}**" if after != before else f"{after:g}", "-" if r6v is None else f"{r6v:g}"])
    return table(["Config key", "Start of search", "Spec (v0.8)", "Guardrail", "Round 7", "Round 6 tuned"], rows)


def section_tuning(results, notes, out_dir):
    t, cfg = results["tuning"], results["config"]
    h = t["h"]
    lo, hi = h * (1 - cfg["book"]["remaining_hours_variation"]), h * (1 + cfg["book"]["remaining_hours_variation"])
    from sim.run import MAX_CYCLES, NOISE_SEEDS, STRESS_SEEDS
    cycles, alt = t["cycles"], t["alternation"]
    stop = {"stable": "the cash choice and every stress number repeated (stable; no tie-break needed)",
            "repeat": "a cycle repeated a cash value seen before (tie-break applied)",
            "max_cycles": f"{MAX_CYCLES} cycles passed, the spec's maximum (tie-break applied)"}[alt["stop"]]
    if not t["stable"]:
        stop += "; the stress numbers are the last cycle's"
    seen = ", ".join(f"${money(c)}" for c in alt["seen"])
    noise = alt.get("noise", {})
    lines = ["## 1. Tuning: stress and cash (alternating), H, moving-in cost, cash re-check, CAT price", "",
             f"- **Starting cash (after day-1 rent): ${money(t['cash_2'])}** (after the cycles and the tie-break: "
             f"${money(t['cash_1'])}).",
             f"- **Book: H = {h:g} hours** of hard chapters left (±5% per run: {lo:.1f}–{hi:.1f} h). With a whole "
             f"book of {cfg['book']['total_hours_reference']} h (sim choice), the implied starting progress is "
             f"**{implied_start_progress(cfg):.0%}**.",
             f"- **Moving-in cost: ${money(t['moving_cost'])}** (searched $650–1,000, step $50).",
             f"- **CAT tool: ${t['cat_price']}/week.**",
             f"- **Stress/cash cycles: {len(cycles)}**; stopped because {stop}. Cash values seen: {seen}. "
             f"**Tie-break** (§10.3: more §9.3 ending targets met in the last cash search; tied, the lower cash): "
             f"**${money(alt['tie_break'])}**.", "",
             "Order (§10.3): noise estimate → stress search ↔ starting-cash search (at most 3 cycles, tie-break) → H → "
             "moving-in cost → starting cash again → CAT price. v0.8: the stress numbers start from round 6's tuned values "
             "(all inside the guardrails), except the ones v0.8 fixes or resets: her crunch load starts at 3 and is searched "
             "only within 2–3; the conversion threshold (40) and the urgent commission (6,000 words) are fixed and not searched.", "",
             f"**Noise rule (§10.3, v0.8).** At the starting config, the stress-search score (total distance) on seeds "
             f"0–{NOISE_SEEDS - 1:,} is **{noise.get('distance_a', float('nan')):.3f}** and on seeds "
             f"{NOISE_SEEDS:,}–{2 * NOISE_SEEDS - 1:,} **{noise.get('distance_b', float('nan')):.3f}**: seed noise "
             f"**{noise.get('noise', float('nan')):.3f}**. A searched number moves only if its best value lowers the distance by more than "
             f"max(2 × noise, 0.05) = **{noise.get('threshold', float('nan')):.3f}**; otherwise it keeps its current value. Every "
             "search point is run on the first set's seeds, so the comparison between points uses common random numbers "
             "(their differences are less noisy than the independent-set estimate, so the rule is conservative).", "",
             "**Stress search.** One coordinate pass per cycle: each parameter in turn, in §7.6's suggested order, over "
             "the values listed, with the others fixed, at the cycle's current starting cash. **Guardrails:** every value "
             "tried is within ½×–2× its spec value (the week-5 event sizes within their listed ranges), and no relief is 0 "
             "(checked by a unit test). Each point runs imperfect careful, ideal careful, book-heavy, grinder and (v0.8, for the "
             "support target) imperfect careful with support off, with "
             f"effects and the story job declinable, {STRESS_SEEDS:,} seeds. A value is chosen by the smallest total "
             "distance to the §7.6 targets **plus the §9.3 ending rows of imperfect careful, ideal careful and "
             "book-heavy** (shares in points of 100%, stress levels in points of 100, days at T = 100 in points of 42), "
             "then by targets met, then by closeness to the current value, and then the noise rule decides whether it moves. "
             "The trap check (§7.6) needs the rescue runs and is checked only in §9.", "",
             "**Cash search.** 800–2,400 in steps of 100; each point runs the five player policies, "
             f"{results['seeds']:,} seeds. Scored on the §9.3 rows except book-finish (H sets those), plus imperfect "
             "careful's low-point target: most met, then smallest distance, then lower cash.", ""]
    for c in cycles:
        moved = ", ".join(f"`{m.split('.')[-1]}`" for m in c["moved"]) or "none"
        lines += [f"### Cycle {c['cycle']}: stress pass at ${money(c['cash_before'])}, then cash → ${money(c['cash'])}", "",
                  f"Stress parameters moved in this pass: {moved}.", "", stress_search_table(c["steps"], noise.get("threshold", 0.0)), "",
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
              ]
    rows = [[f"${money(c)}" + (" **(chosen)**" if c == t["moving_cost"] else ""),
             pct(a["imperfect_careful"]["moved_in_of_good"]), pct(a["imperfect_careful"]["move_open"]),
             pct(a["imperfect_careful"]["tiers"]["best"]), pct(a["imperfect_careful"]["good_or_better"]),
             pct(a["imperfect_careful"]["finance_good"]), pct(a["careful"]["moved_in_of_good"]),
             pct(a["book_heavy"]["moved_in_of_good"])] for c, a in t["moving_search"].items()]
    lines += [f"### Moving-in cost (H = {h:g}); target: imperfect careful moves in in 40–60% of its good-or-better runs", "",
              "The current cost is kept if it meets the target; otherwise the cost closest to 50% (ties: the higher).", "",
              table(["Cost", "Imp. careful moves in (of good+)", "Imp. careful option open", "Imp. careful best",
                     "Imp. careful good+", "Imp. careful finances good", "Ideal careful moves in (of good+)",
                     "Book-heavy moves in (of good+)"], rows), "",
              f"### Starting cash, re-check (H = {h:g}, moving-in cost ${money(t['moving_cost'])})", "",
              cash_table(t["cash_search_2"], t["cash_2"]), ""]
    rows = [[f"${p}" + (" **(chosen)**" if p == t["cat_price"] else ""), pct(r)] for p, r in t["cat_rates"].items()]
    lines += ["### CAT-tool price; target: imperfect careful picks it 40–60% of the time when offered", "",
              table(["Price/week", "Imp. careful pick rate"], rows), "",
              "### All searched values: start, spec, guardrail, round 7 and round 6", "",
              "Bold = moved by the round-7 tuning. \"Start of search\" = economy.yaml before the search: round 6's tuned "
              "value, or the v0.8 reset (her crunch load 3). The fixed numbers (conversion threshold 40, commission 6,000 "
              "words) are in §18.", "",
              moved_table(results, previous_values(out_dir)), ""]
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
    target = [[NAMES[p], label, v, "yes" if ok else "**no**"]
              for p, label, v, ok, _ in analysis.stress_rows(with_support_off(results, matrix, a))]
    lines = ["## 3. Stress (two layers)", "",
             "S = short-term, L = long-term, T = min(100, S + L), all at the end of the day before the night's sleep. "
             "\"Peak T d29-35\" = each run's highest T in the convergence week; the table shows the median over runs. "
             "\"Conversion days\" = days on which S above the threshold moved into L.", "",
             "![Stress over time](charts/stress_over_time.png)", "",
             "### Per policy (with effects, story job declinable)", "",
             table(STRESS_HEADER, stress_rows_table(a, matrix, MAIN)), "",
             f"### §7.6 stress targets: {met_text(analysis.stress_rows(with_support_off(results, matrix, a)))} met", "",
             "v0.8: S above 30 on ≥ 2 days of week 5 (was 3), ideal careful's peak 50–75, the grinder's plateau ≤ 16 days, "
             "and two support rows (§5). The trap check is in §9 (it needs the rescue runs).", "",
             table(["Policy", "Target", "Result", "Met"], target), "",
             "### What moves L: events per run", "",
             "Situation drivers (runway, rent due, crunch, loan open, pet deficit, sustained S, calm days) are not "
             "events and are not in this table.", "", long_event_rows(matrix), "",
             "### S events: sum per run", "", "Borrowing's +10 S is applied directly and not listed.", "",
             short_event_rows(matrix), ""]
    return lines + note(notes, "stress")


# --- 4. per-policy summary ---------------------------------------------------------------------

SUMMARY_HEADER = ["Policy", "Parents' ending (day, median)", "via loan / floor", "Crisis", "Loan taken (repaid on time)",
                  "Lowest cash (median)", "Low in d28-35", "End value median (p10 / p90)", "Money good / okay / poor",
                  "Average T", "Rel. weeks missed", "Pet deficit days (weighted)", "Book milestones", "Book hours",
                  "Effects held (picked + bought)", "Paid hours", "Jobs done", "Jobs late", "Story job taken"]


def summary_rows(matrix, variant):
    a = aggs(matrix, variant)
    return [[NAMES[p], f"{pct(a[p]['parents'])} ({money(a[p]['parents_day_median'])})",
             f"{pct(a[p]['parents_loan'])} / {pct(a[p]['parents_floor'])}", pct(a[p]["crisis"]),
             f"{pct(a[p]['loan_taken'])} ({pct(a[p]['loan_on_time'])})", money(a[p]["min_cash_p50"]),
             pct(a[p]["low_day_28_35"]),
             f"{money(a[p]['end_value_p50'])} ({money(a[p]['end_value_p10'])} / {money(a[p]['end_value_p90'])})",
             " / ".join(pct(a[p]["money_tiers"][t]) for t in ("good", "okay", "poor")),
             f"{a[p]['mean_stress']:.0f}", f"{a[p]['rel_weeks_missed']:.1f}", f"{a[p]['pet_deficit_days']:.1f}",
             f"{a[p]['book_milestones']:.2f}", f"{a[p]['book_hours']:.0f}",
             f"{a[p]['picked_count']:.1f} + {a[p]['shop_count']:.1f}",
             f"{a[p]['paid_hours']:.0f}", f"{a[p]['jobs_completed']:.1f}", f"{a[p]['jobs_late']:.1f}",
             pct(a[p]["story_job_taken"])] for p in POLICIES]


def section_summary(results, notes, matrix):
    lines = ["## 8. Money, stress, time: summary per policy", "",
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

def target_rows(results, matrix, variant, urgent=None, traps=None):
    a = with_support_off(results, matrix, aggs(matrix, variant), variant)
    eff = analysis.effects_summary(runs_of(matrix, variant), results["config"])
    urgent_agg = {p: aggregate(runs) for p, runs in urgent.items()} if urgent else None
    trap = analysis.trap_check(traps) if traps else None
    return [[NAMES.get(p, p), t, v, "yes" if ok else "**no**"]
            for p, t, v, ok in analysis.check_targets(a, eff, urgent_agg, trap)]


def main_extras(results, matrix):
    """The urgent-forced runs and the trap analysis belong to the main matrix; the recommended re-run has its own
    urgent-forced runs (imperfect careful only) and no trap analysis."""
    if matrix is results["matrix"]:
        return results.get("urgent_forced"), results.get("traps")
    rec = results.get("recommended", {})
    if matrix is rec.get("matrix"):
        return rec.get("urgent_forced"), None
    return None, None


def targets_met(results, matrix, variant=MAIN, extras=True, traps_row=True):
    """(met, total) over the comparable rows: without the urgent-forced and trap-check rows when extras=False,
    without only the trap-check row when traps_row=False (the recommended re-run has no trap analysis)."""
    urgent, traps = main_extras(results, matrix) if extras else (None, None)
    traps = traps if traps_row else None
    rows = target_rows(results, matrix, variant, urgent, traps)
    return sum(1 for r in rows if r[3] == "yes"), len(rows)


def section_targets(results, notes, matrix, heading="## 9. Acceptance targets (§10.5)"):
    urgent, traps = main_extras(results, matrix)
    main = target_rows(results, matrix, MAIN, urgent, traps)
    forced = {r[1]: r for r in target_rows(results, matrix, FORCED)}
    rows = [m + ([forced[m[1]][2], forced[m[1]][3]] if m[1] in forced else ["-", "-"]) for m in main]
    met = sum(1 for r in main if r[3] == "yes")
    extra = ("" if urgent and traps else " (The trap-check row needs the trap analysis, which this re-run doesn't have.)"
             if urgent else " (The urgent-commission-forced and trap-check rows need runs this re-run doesn't have.)")
    lines = [heading, "",
             f"Main variant (with effects, story job declinable): **{met} of {len(main)} met.** "
             "The right-hand columns repeat the check with the story job always taken." + extra, "",
             table(["Policy", "Target", "Result (declinable)", "Met", "Result (always taken)", "Met"], rows), ""]
    return lines + note(notes, "targets")


# --- 6. charts ---------------------------------------------------------------------------------

def section_charts(results, notes, out_dir):
    charts_dir = out_dir / "charts"
    charts_dir.mkdir(parents=True, exist_ok=True)
    runs = runs_of(results["matrix"])
    charts.cash_over_time(runs, charts_dir / "cash_over_time.png", "Cash over time (with effects, story job declinable)")
    charts.lowest_cash_day(runs, charts_dir / "lowest_cash_day.png", "Day of lowest cash (with effects, story job declinable)")
    lines = ["## 10. Cash charts", "", "![Cash over time](charts/cash_over_time.png)", "",
             "![Day of lowest cash](charts/lowest_cash_day.png)", ""]
    if "recommended" in results:
        rruns = runs_of(results["recommended"]["matrix"])
        charts.cash_over_time(rruns, charts_dir / "cash_over_time_recommended.png", "Cash over time, recommended config")
        charts.stress_over_time(runs_of(results["recommended"]["matrix"], MAIN, PLAYERS),
                                charts_dir / "stress_over_time_recommended.png", "Stress over time, recommended config")
    return lines + note(notes, "charts")


# --- 7. effects --------------------------------------------------------------------------------

SOURCES = ("weekly_reflection", "work_milestone", "book_milestone")


def section_effects(results, notes, matrix, heading="## 11. Effects"):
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
                         f"{a[p]['picked_count']:.1f} + {a[p]['shop_count']:.1f}",
                         f"{a[p]['avg_effect_boost']:+.1%} / {a[p]['end_effect_boost']:+.1%}"])
    lines = [heading, ""] + note(notes, "effects_method") + [
        "### Offers by source, skips and effects held (per run, mean)", "",
        table(["Policy", "Weekly", "Work milestone", "Book milestone", "Shop buys", "Skip rate",
               "Skip rate: weekly / work / book", "Held at end: picked + bought", "Effect boost avg / last 5 workdays"],
              src_rows), "",
        "Targets: imperfect careful holds 7–9 **picked** effects (§8.1, v0.7: shop items counted separately); its boost "
        "is +5–12% on average and +7–15% in the last 5 workdays (§8.2). \"Effect boost\" = the effects' multiplier on pay per paid hour (efficiency × throughput × "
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
    lines += l_effects_table(results, reports, matrix)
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


L_EFFECTS = ("morning_pages", "long_walk", "sunday_brunch")


def l_effects_table(results, reports, matrix):
    """§8.4 (v0.8): the L-relieving effects' pick rates (reading nook: buy rate), round 6 → round 7, and how much of
    their L relief the floor wasted (imperfect careful)."""
    r5 = previous_values(Path(__file__).resolve().parents[1] / "reports").get("l_effects", {})
    rows = []
    for p in PLAYERS:
        old, rep = r5.get(p, {}), reports[p]
        cells = [f"{pct(old.get('pick_rate', {}).get(e, float('nan')))} → {pct(rep['pick_rate'].get(e, float('nan')))}"
                 for e in L_EFFECTS]
        cells.append(f"{pct(old.get('buy_rate', {}).get('reading_nook', float('nan')))} → {pct(rep['buy_rate']['reading_nook'])}")
        cells.append(f"{pct(old.get('skip_rate', float('nan')))} → {pct(rep['skip_rate'])}")
        rows.append([NAMES[p]] + cells)
    waste = aggs(matrix, MAIN, ["imperfect_careful"])["imperfect_careful"]["relief_waste"]
    wrow = [f"{pct(waste[e][1])}" if e in waste else "-" for e in L_EFFECTS + ("reading_nook", "skip")]
    return ["### The L-relieving effects: round 6 → round 7 (§8.4)", "",
            "Pick rate when offered (reading nook: share of runs that bought it) and skip rate. v0.8: Sunday brunch also "
            "gives −3 S that day; the reading nook costs $100 (was $150) and also gives −2 S on days with ≥ 1 h of "
            "leisure. L reliefs are still valued only above the floor (§8.5); the S reliefs count in full.", "",
            table(["Policy"] + [f"{e} pick" for e in L_EFFECTS] + ["reading_nook bought", "Skip rate"], rows), "",
            "Share of the L relief the floor wasted, imperfect careful: "
            + ", ".join(f"{e} {w}" for e, w in zip(L_EFFECTS + ("reading_nook", "skip"), wrow)) + ".", ""]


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
    return ["## 12. Regular clients, the story job and imperfect careful's slips", "",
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



def cfg_of(results):
    return results["config"]


def minus(x):
    return f"−{abs(x):g}" if x < 0 else f"+{x:g}"


def relief_l(results):
    return minus(cfg_of(results)["stress"]["long"]["relief_evening"])


def section_week5(results, notes, matrix):
    a = aggs(matrix, MAIN)
    rows_s = [[NAMES[p]] + short_by_day(matrix[(p, *MAIN)]) + [pct(a[p]["s30_w5_2days"]), pct(a[p]["s30_w5_3days"])]
              for p in POLICIES]
    strain = [[NAMES[p], f"{a[p]['tense_count']:.2f}", " / ".join(f"{x:.2f}" for x in a[p]["tense_per_week"]),
               f"{a[p]['her_weeks_lost_to_tense']:.2f}", f"{a[p]['unsettled_days']:.1f}", f"{a[p]['busy_days']:.1f}",
               f"{a[p]['rel_weeks_missed']:.2f}"] for p in POLICIES]
    lines = ["## 6. Week 5: the convergence week", "",
             "### The fixed events: met / refused / missed (share of all runs)", "",
             "The urgent commission is \"met\" when it is delivered by the end of day 32 and \"missed\" when it is "
             "late or never delivered. The illness care is \"missed\" if any day of 30–33 is a pet-care deficit day. "
             "Her deadline evening is \"missed\" when he spends less than 2 h with her that evening. A run that ended "
             "with the parents before the event counts in none of the three. v0.6: illness care is 2 h a day and imperfect "
             f"careful never drops it; the day-33 relief evening ({relief_l(results)} L) follows a met deadline evening; the "
             "day-26 rent reminder is story only (no mechanic).", "",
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
                         "Peak T d29-35 (median)"], rows), "",
                  f"Target (§10.5, v0.8): taking it always costs imperfect careful's best ending no more than "
                  f"{analysis.URGENT_COST_MAX * 100:.0f} points "
                  f"(here it costs {analysis.urgent_cost(a, f) * 100:.1f} points).", ""]
    rel = [[NAMES[p], pct(a[p]["relief_evening"])] for p in POLICIES]
    lines += ["### The day-33 relief evening: share of runs", "", table(["Policy", f"Relief evening ({relief_l(results)} L)"], rel), ""]
    lines += ["### Short-term stress S on each day of week 5 (median / 90th percentile)", "",
              "End of day, before the night's sleep. Target (§7.6, v0.8): imperfect careful has S above 30 on at least 2 "
              "days of week 5 in ≥ 60% of runs (round 6's 3-day measure is the last column, for comparison).", "",
              table(["Policy"] + [f"d{d}" for d in range(29, 36)] + ["S > 30 on >= 2 days", "...on >= 3 days"], rows_s), "",
              "### Strain on her and the creature (§7.7), per run", "",
              "\"Weeks lost to tense evenings\" = relationship weeks that would have been met if tense evenings had "
              "counted in full. \"Busy days\" = days with planned obligations over the busy-day threshold.", "",
              table(["Policy", "Tense evenings", "...per week (wk1-6)", "Weeks lost to tense evenings",
                     "Unsettled-creature days", "Busy days", "Relationship weeks missed"], strain), ""]
    return lines + note(notes, "week5")


# --- failure and trap analysis -------------------------------------------------------------------------

def section_failure(results, notes):
    matrix = results["matrix"]
    lines = ["## 13. Failure and trap analysis (§10.7)", "", "Main variant (with effects, story job declinable). Every "
             "player policy; greedy-optimal is left out.", "", "### 13.1 Why parents' endings happen", ""]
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
    lines += ["### 13.2 Where the game is hardest: the week each goal is lost for good", "",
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
    lines += ["### 13.3 Traps: situations that are hard to get out of", "",
              f"Each state is checked at the end of every day. \"Recovers\" = the state lets go on at least one day "
              f"within {failure.RECOVERY_DAYS} days of its first entry. Recovery rates use runs that entered before day "
              f"{failure.ENTRY_BEFORE}. Rescue: from the morning after entry, the policy switches to one simple action "
              "(lengths in `data/policies.yaml` `rescue`), then goes back to its normal rules; the same seeds are re-run. "
              f"A **trap** = fewer than {analysis.TRAP_LIMIT:.0%} recover even with the best rescue action "
              f"(judged only with ≥ {analysis.MIN_TRAP_RUNS} entering runs). v0.6: the same seeds are also re-run with the "
              "support events off and with the early warning off (last two columns; recovery among the seeds that still "
              "enter before the cut-off). The plain runs have both on.", "",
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
            off = t.get("off", {})
            cells += [" / ".join(pct(off[o][k]) for k in ("recovered", "good_or_better")) if o in off else "-"
                      for o in ("support_off", "warning_off")]
            rows.append([f"`{state}`" + (" **TRAP**" if is_trap else ""), pct(b["entered"]), pct(b["entered_early"]),
                         money(b["entry_day_p50"]), f"{pct(b['recovered'])} / {pct(b['good_or_better'])}"] + cells
                        + [best or "-"])
        lines += [f"**{NAMES[p]}** (each cell: recovered within 7 days / good-or-better ending)", "",
                  table(["State", "Entered", f"Entered before d{failure.ENTRY_BEFORE}", "Entry day (median)", "No rescue"]
                        + [a.replace("_", " ") for a in RESCUE_ACTIONS] + ["Support off", "Warning off", "Best action"],
                        rows), ""]
    lines += ["### 13.4 Traps found", ""]
    if found:
        lines += [table(["Policy", "State", f"Entered before d{failure.ENTRY_BEFORE}", "Entry day (median)",
                         "Recovery: none / best rescue",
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
    return ["## 14. Sensitivity", "",
            "Each parameter at its low / baseline / high value (±25% unless stated; on/off and stricter/looser rows "
            "list their two sides), all else at the tuned config, "
            f"with effects and the story job declinable, {results['seeds']:,} seeds per point. Sorted by the largest "
            "change in any player policy's parents' / best / good-or-better / stress-goal-missed share. NET is fixed "
            "(§4) and shown as a reference row only. \"Stress missed\" = share of runs missing the stress goal.", "",
            table(["Parameter", "Max swing", "Imp. careful best", "Imp. careful good+", "Imp. careful stress missed",
                   "Imp. careful finishes book", "Ideal careful stress missed", "Book-heavy best",
                   "Book-heavy parents/poor", "Grinder stress missed", "Careless parents/poor"], rows), ""] \
        + note(notes, "sensitivity")


# --- comparison with round 6 -------------------------------------------------------------------------

def section_round6(results, notes, out_dir):
    r6 = previous_values(out_dir)
    if not r6:
        return []
    a = aggs(results["matrix"])
    rows = []
    for p in POLICIES:
        old, new = r6["policies"][p], a[p]
        rows.append([NAMES[p], f"{pct(old['parents'])} → {pct(new['parents'])}", f"{pct(old['best'])} → {pct(new['tiers']['best'])}",
                     f"{pct(old['good_or_better'])} → {pct(new['good_or_better'])}",
                     f"{pct(old['book_finished'])} → {pct(new['book_finished'])}",
                     f"{pct(old['pet_goal'])} → {pct(new['goals']['pet'])}",
                     f"{pct(old['relationship_goal'])} → {pct(new['goals']['relationship'])}",
                     f"{pct(old['stress_goal'])} → {pct(new['goals']['stress'])}",
                     f"{pct(old['finance_good'])} → {pct(new['finance_good'])}",
                     f"{old['mean_stress']:.0f} → {new['mean_stress']:.0f}",
                     f"{old['long_d14_p50']:.0f} / {old['long_d21_p50']:.0f} → {new['long_d14_p50']:.0f} / {new['long_d21_p50']:.0f}",
                     f"{old['peak_stress_w5_p50']:.0f} → {new['peak_stress_w5_p50']:.0f}",
                     f"{old['long_end_p50']:.0f} → {new['long_end_p50']:.0f}",
                     f"{old['days_at_100_p50']:.0f} → {new['days_at_100_p50']:.0f}",
                     f"{pct(old['support_she'])} → {pct(new['support_she'])}",
                     f"{old['conversion_days']:.1f} → {new['conversion_days']:.1f}",
                     f"{money(old['end_value_p50'])} → {money(new['end_value_p50'])}",
                     f"{pct(old['urgent_taken'])} → {pct(new['urgent_taken'])}",
                     f"{old['picked_count']:.1f} + {old['shop_count']:.1f} → {new['picked_count']:.1f} + {new['shop_count']:.1f}",
                     f"{pct(old['moved_in_of_good'])} → {pct(new['moved_in_of_good'])}"])
    off = r6.get("support_off_long_high", {})
    so = support_off_runs(results, results["matrix"])
    off_line = []
    if off and so:
        o = aggregate(so)
        off_line = [f"**Support off, imperfect careful.** Round 6 tested it only on the {off['seeds']:,} seeds that entered "
                    f"L ≥ 40 before day 36 (95% of runs): good or better {pct(off['good_on'])} with support, "
                    f"{pct(off['good_off'])} without. Round 7 runs all seeds with support off: good or better "
                    f"**{pct(o['good_or_better'])}** (with support {pct(a['imperfect_careful']['good_or_better'])}).", ""]
    urgent = results.get("urgent_forced")
    urg_line = []
    if urgent:
        f = {p: aggregate(r) for p, r in urgent.items()}
        urg_line = [f"**Urgent commission always taken (imperfect careful).** Cost to the best ending: round 6 "
                    f"{r6['urgent_cost'] * 100:.1f} points → round 7 {analysis.urgent_cost(a, f) * 100:.1f} (limit now 15); "
                    f"moving-in gain: {r6['urgent_move_gain'] * 100:+.1f} → {analysis.urgent_move_gain(a, f) * 100:+.1f} points "
                    "(target ≥ +5).", ""]
    met, total = targets_met(results, results["matrix"])
    return ["## 15. Comparison with round 6", "",
            f"Round 6 (spec v0.7, `SIM_REPORT_round6.md`): starting cash ${money(r6['chosen_cash'])}, H = {r6['h']:g} h, "
            f"moving-in cost ${money(r6['moving_in_cost'])}, CAT ${r6['cat_price']}/week, conversion threshold 60 (tuned), "
            "her crunch +4 L/day (tuned), the early warning at L > 35. Round 7: the tuned v0.8 config. Both: with effects, "
            f"story job declinable, 2,000 seeds. Targets met: round 6 {r6['targets_met']} (v0.7 targets); round 7 "
            f"{met}/{total} (v0.8 targets; some were relaxed or added). Round 6's tuned stress numbers are in §1 (last "
            "table) and §18.", "",
            table(["Policy", "Parents' ending", "Best", "Good or better", "Book finished", "Pet goal", "Relationship goal",
                   "Stress goal", "Finances good", "Average T", "L day 14 / 21 (median)", "Peak T d29-35",
                   "L day 42 (median)", "Days at T = 100 (median)", "She notices", "Conversion days", "End value (median)",
                   "Urgent commission taken", "Effects: picked + bought", "Moved in (of good+)"], rows), ""] \
        + off_line + urg_line + note(notes, "round6")


# --- 18. freeze summary (§10.8) --------------------------------------------------------------------------

FREEZE_EXTRA = [   # v0.8 values that are not searched but changed or fixed this round: (path, spec, guardrail text)
    ("effects.pool.sunday_brunch.short_relief", 3, "spec (v0.8)"),
    ("effects.pool.reading_nook.price", 100, "spec (v0.8)"),
    ("effects.pool.reading_nook.leisure_day_short_relief", 2, "spec (v0.8)"),
    ("early_warning.rise", 8, "spec (v0.8)"),
    ("early_warning.over_days", 5, "spec (v0.8)"),
    ("early_warning.min_gap_days", 7, "spec (v0.8)"),
]
SPEC_START = {"start.cash": "search 800-2,400", "book.remaining_hours": "search 50-80",
              "moving_in.cost": "search 650-1,000", "effects.pool.cat_tool.price_per_week": "search 30-100"}


def freeze_config_rows(results, r6):
    from sim.run import FIXED
    old = round6_values(r6)
    rows = []
    for path in searched_paths():
        start, final = get_path(results["config_file"], path), get_path(results["config"], path)
        spec = spec_value(path)
        how = "searched: moved" if final != start else "searched: kept"
        guard = guardrail_text(path) if spec is not None or path == "moving_in.cost" else SPEC_START.get(path, "-")
        r6v = old.get(path)
        rows.append([f"`{path}`", f"**{final:g}**", "-" if spec is None else f"{spec:g}", guard,
                     "-" if r6v is None else f"{r6v:g}", how])
    for path, value in FIXED.items():
        rows.append([f"`{path}`", f"**{get_path(results['config'], path):g}**", f"{value:g}", "fixed (v0.8)",
                     f"{old.get(path, r6.get('tuned_stress', {}).get(path, float('nan'))):g}", "fixed, not searched"])
    for path, spec, guard in FREEZE_EXTRA:
        rows.append([f"`{path}`", f"**{get_path(results['config'], path):g}**", f"{spec:g}", guard, "-", "v0.8 change"])
    return rows


def section_freeze(results, notes, out_dir):
    """§10.8: the frozen economy. 1 the final config; 2 targets met and missed; 3 limitations; 4 what the game must
    make visible; 5 risks to watch (with the most fragile sensitivity rows)."""
    r6 = previous_values(out_dir)
    urgent, traps = main_extras(results, results["matrix"])
    rows = target_rows(results, results["matrix"], MAIN, urgent, traps)
    met = [r for r in rows if r[3] == "yes"]
    missed = [r for r in rows if r[3] != "yes"]
    why = notes.get("freeze_misses", {}) or {}
    # table cells must be one line: collapse the commentary's line breaks
    miss_rows = [[r[0], r[1], r[2], " ".join(why.get(r[1], "(see §17)").split())] for r in missed]
    base = aggs(results["matrix"], MAIN, PLAYERS)
    ranked = analysis.sensitivity_rank(base, results["sensitivity"])[:8]
    risk_rows = [[param, f"{sw * 100:.0f} pp"] for param, sw in ranked]
    lines = ["## 18. Freeze summary (§10.8): the frozen economy", ""] + note(notes, "freeze_intro") + [
        "### 18.1 The final config", "",
        "Every number the round-7 searches set, the numbers v0.8 fixes, and the v0.8 changes that were not searched. "
        "\"Spec\" = the SIM_BASELINE.md v0.8 value (the stress search's guardrails are ½×–2× of it, or the listed range). "
        "The full config, with a comment per value, is `data/economy.yaml`; player behaviour is `data/policies.yaml` "
        "(simulator only).", "",
        table(["Config key", "Final", "Spec (v0.8)", "Guardrail / range", "Round 6", "How set"], freeze_config_rows(results, r6)), "",
        f"### 18.2 Targets: {len(met)} of {len(rows)} met", "",
        "Met: " + "; ".join(f"{NAMES.get(r[0], r[0])}: {r[1]} ({r[2]})" for r in met) + ".", "",
        "**Missed**, with why the miss is acceptable or what it would take to fix:", "",
        table(["Policy", "Target", "Result", "Why acceptable / what it would take"], miss_rows) if miss_rows else "None.", ""]
    lines += ["### 18.3 Known limitations of the simulation", ""] + note(notes, "freeze_limitations")
    lines += ["### 18.4 What the game must make visible for the balance to hold", ""] + note(notes, "freeze_visible")
    lines += ["### 18.5 Risks to watch in playtesting", "",
              "The most fragile parameters by the sensitivity sweep (§14; largest change in any player policy's parents' / "
              "best / good-or-better / stress-goal-missed share at ±25% or the listed sides):", "",
              table(["Parameter", "Max swing"], risk_rows), ""] + note(notes, "freeze_risks")
    return lines


# --- the L arc with the floor, support and the early warning (v0.7) -------------------------------------

def arc_cell(runs, day):
    vals = [r["long_series"][day - 1] for r in runs if len(r["long_series"]) >= day]
    return f"{np.median(vals):.0f} ({np.percentile(vals, 10):.0f}–{np.percentile(vals, 90):.0f})" if vals else "-"


def recovery_with_support(runs):
    """Among runs entering L >= 40 before the cut-off: recovery within 7 days, split by whether a support
    event fired by the entry day (inclusive)."""
    out = {}
    for label, pred in (("with", True), ("without", False)):
        group = [r for r in runs if "long_high" in r["trap_entries"] and r["trap_entries"]["long_high"][0] < failure.ENTRY_BEFORE
                 and (min(r["support"].values(), default=99) <= r["trap_entries"]["long_high"][0]) == pred]
        out[label] = (np.mean([r["trap_entries"]["long_high"][1] for r in group]) if group else float("nan"), len(group))
    return out


def section_larc(results, notes, out_dir):
    matrix = results["matrix"]
    charts_dir = out_dir / "charts"
    charts_dir.mkdir(parents=True, exist_ok=True)
    charts.long_arc(runs_of(matrix, MAIN, PLAYERS), charts_dir / "long_arc.png",
                    "Long-term stress L over time (with effects, story job declinable)", results["config"])
    a = aggs(matrix, MAIN, PLAYERS)
    days = (1, 7, 14, 21, 28, 35, 42)
    arc = [[NAMES[p]] + [arc_cell(matrix[(p, *MAIN)], d) for d in days] + [f"{a[p]['peak_stress_w5_p50']:.0f}"] for p in PLAYERS]
    targets = [[NAMES[p], label, v, "yes" if ok else "**no**"] for p, label, v, ok, _ in analysis.stress_rows(a)
               if label.startswith("L arc")]
    warn = [[NAMES[p], f"{pct(a[p]['warning'])} (d{money(a[p]['warning_day_p50'])})", f"{a[p]['warnings_per_run']:.2f}",
             warning_weeks(a[p]), f"{a[p]['warning_responses_per_run']:.2f}", pct(a[p]["warning_response"])] for p in PLAYERS]
    traps = results.get("traps", {})
    onoff = []
    for p in PLAYERS:
        t_ = traps.get((p, "long_high"))
        if not t_ or not t_.get("off"):
            continue
        b, off = t_["base"], t_["off"]
        onoff.append([NAMES[p], t_["n"], f"{pct(b['recovered'])} / {pct(b['good_or_better'])}",
                      f"{pct(off['support_off']['recovered'])} / {pct(off['support_off']['good_or_better'])}",
                      f"{pct(off['warning_off']['recovered'])} / {pct(off['warning_off']['good_or_better'])}"])
    f = results["config"]["stress"]["floor"]
    lines = ["## 4. The L arc with the floor and the early warning", "",
             f"L starts at 25. The v0.7 floor (§7.3): until day {f['until_day']}, everyday reliefs stop at "
             f"{f['everyday']:g} and event reliefs at {f['event']:g}, and L below {f['everyday']:g} drifts back up by "
             f"{f['drift_per_day']:g} a day; from day {f['until_day'] + 1}, everyday reliefs stop at {f['late_everyday']:g} "
             f"and event reliefs at {f['late_event']:g}. The design arc (§7.6): hold at or a little above 25, rise in "
             "week 5, resolve in week 6. The chart shows L at the end of each day (median, 10th–90th percentile), the "
             "floors as step lines, and on the imperfect-careful panel the §7.6 checkpoints as dark bars.", "",
             "![L over time](charts/long_arc.png)", "",
             "### L at the end of selected days: median (10th–90th percentile)", "",
             table(["Policy"] + [f"d{d}" for d in days] + ["Peak T d29-35 (median)"], arc), "",
             "### The arc checkpoints (imperfect careful, §7.6)", "",
             table(["Policy", "Target", "Result", "Met"], targets), ""]
    lines += relief_waste_lines(results, a)
    w = results["config"]["early_warning"]
    lines += ["### The early warning (§7.9, v0.8: follows the trend)", "",
              f"The warning fires at the end of a day when L has risen by ≥ {w['rise']:g} over the last {w['over_days']} days "
              f"(at most once in any {w['min_gap_days']} days); round 6 fired it once, when L first passed 35. \"Answered\" = "
              "the policy planned the lighter next day (ideal careful always, imperfect careful with 50% per warning, the "
              "others never).", "",
              table(["Policy", "Fires at least once (first day, median)", "Warnings per run", "Warnings by week (wk1-6, per run)",
                     "Lighter days per run", "Answered at least once"], warn), ""]
    if onoff:
        lines += ["### Recovery from L ≥ 40 with support and the warning on and off (controlled re-runs)", "",
                  "Same seeds (those entering L ≥ 40 before day 36 in the plain runs), re-run with the support events off, "
                  "then with the early warning off. Each cell: recovered within 7 days / good-or-better ending.", "",
                  table(["Policy", "Seeds", "Both on (plain)", "Support off", "Warning off"], onoff), ""]
    return lines + note(notes, "larc")


def warning_weeks(a):
    """Warnings per run in each week (wk1-6)."""
    by = [0.0] * 6
    for day, n in a["warning_days"].items():
        by[min(5, (day - 1) // 7)] += n / a["n"]
    return " / ".join(f"{x:.2f}" for x in by)


# --- support (v0.8) -----------------------------------------------------------------------------------------

def support_day_text(runs, who):
    days = [r["support"][who] for r in runs if who in r["support"]]
    by = [sum(1 for d in days if (d - 1) // 7 == w) / len(runs) for w in range(6)]
    return " / ".join(pct(x) for x in by)


def section_support(results, notes, matrix):
    """§7.6 / §10.6 (v0.8): how often each support event fires, and imperfect careful with support off."""
    a = aggs(matrix, MAIN, PLAYERS)
    sup = []
    for p in PLAYERS:
        runs = matrix[(p, *MAIN)]
        rec = recovery_with_support(runs)
        sup.append([NAMES[p], f"{pct(a[p]['support_she'])} (d{money(a[p]['support_she_day_p50'])})",
                    support_day_text(runs, "she"),
                    f"{pct(a[p]['support_creature'])} (d{money(a[p]['support_creature_day_p50'])})",
                    f"{pct(rec['with'][0])} (n = {rec['with'][1]})", f"{pct(rec['without'][0])} (n = {rec['without'][1]})"])
    lines = ["## 5. Support: how often it fires, and imperfect careful without it (v0.8)", "",
             "Share of runs in which each support event fires (median day), and by week. The last two columns split the "
             "runs that enter L ≥ 40 before day 36 by whether a support event had fired by the entry day, and give the "
             "share that leaves L ≥ 40 within 7 days (observational; the controlled on/off test is in §4).", "",
             table(["Policy", "She notices (median day)", "She notices by week (wk1-6)", "The creature comforts him",
                    "L ≥ 40 recovery: support fired", "...no support yet"], sup), ""]
    off = support_off_runs(results, matrix)
    if off:
        o, ic = aggregate(off), a["imperfect_careful"]
        rows = [[label, f(ic), f(o)] for label, f in (
            ("Best", lambda x: pct(x["tiers"]["best"])), ("Good or better", lambda x: pct(x["good_or_better"])),
            ("Mixed / hard", lambda x: f"{pct(x['tiers']['mixed'])} / {pct(x['tiers']['hard'])}"),
            ("Parents' ending", lambda x: pct(x["parents"])),
            ("Goal: stress", lambda x: pct(x["goals"]["stress"])), ("Goal: relationship", lambda x: pct(x["goals"]["relationship"])),
            ("Goal: pet", lambda x: pct(x["goals"]["pet"])), ("Goal: finances", lambda x: pct(x["finance_good"])),
            ("Book finished", lambda x: pct(x["book_finished"])),
            ("Peak T d29-35 (median)", lambda x: f"{x['peak_stress_w5_p50']:.0f}"),
            ("L on day 42 (median)", lambda x: f"{x['long_end_p50']:.0f}"), ("L ≥ 40 on day 42", lambda x: pct(x["long_end_40"])),
            ("Days T > 70 (mean)", lambda x: f"{x['high_stress_days']:.1f}"),
            ("Moved in (of good+)", lambda x: pct(x["moved_in_of_good"])))]
        targets = [[NAMES[p], label, v, "yes" if ok else "**no**"]
                   for p, label, v, ok, _ in analysis.stress_rows(with_support_off(results, matrix, a))
                   if label.startswith("Support")]
        lines += ["### Imperfect careful with the support events off (all seeds)", "",
                  f"The same {len(off):,} seeds as the main runs, with both support events switched off (`support.enabled: "
                  "false`); everything else unchanged. This is the §7.6 test that support isn't the only way through week 5.", "",
                  table(["Imperfect careful", "Support on (main)", "Support off"], rows), "",
                  "### Support targets (§7.6, v0.8)", "", table(["Policy", "Target", "Result", "Met"], targets), ""]
    return lines + note(notes, "support")


RELIEF_ORDER = ("payment", "calm_day", "her_good_week", "brunch", "morning_pages", "long_walk", "reading_nook",
                "book_milestone", "good_day", "rent_paid", "pet_bill_paid", "loan_repaid", "relief_evening", "skip",
                "support_she", "support_creature")


def relief_waste_lines(results, a):
    """§7.3 (v0.7): per relief, the share of its uses that met a floor and the share of its L relief wasted."""
    from .stress import EVERYDAY
    rows = []
    for label in RELIEF_ORDER:
        cells = []
        for p in PLAYERS:
            w = a[p]["relief_waste"].get(label)
            cells.append(f"{pct(w[1])} ({w[2]:.1f})" if w else "-")
        rows.append([label, "everyday" if label in EVERYDAY else "event"] + cells)
    good = [[NAMES[p], pct(a[p]["good_day"]), f"{a[p]['drifted']:.1f}"] for p in PLAYERS]
    return ["### Reliefs wasted against the floor (§7.3)", "",
            "Each cell: share of the relief's L that the floor wasted (L offered per run, mean). A relief at the floor "
            f"does nothing; payments are summed and capped at −{cfg_of(results)['stress']['long']['payment_relief_max']:g} a day "
            "before the floor.", "",
            table(["Relief", "Kind"] + [NAMES[p] for p in PLAYERS], rows), "",
            "### The day-21 good day and the drift", "",
            table(["Policy", f"Good day ({minus(cfg_of(results)['stress']['long']['good_day'])} L) earned", "L added by the drift per run (mean)"], good), ""]


# --- moving in together (v0.6) ------------------------------------------------------------------------------

def section_moving(results, notes, matrix):
    cfg = results["config"]
    m = cfg["moving_in"]
    rows = []
    for variant in (MAIN, FORCED):
        a = aggs(matrix, variant)
        rows += [[NAMES[p] + (" (story forced)" if variant == FORCED else ""), pct(a[p]["move_open"]), pct(a[p]["moved_in"]),
                  pct(a[p]["moved_in_of_good"]), pct(a[p]["moved_finance_lost"]),
                  f"{money(a[p]['cash_d40_p10'])} / {money(a[p]['cash_d40_p50'])} / {money(a[p]['cash_d40_p90'])}"]
                 for p in POLICIES]
    lines = ["## 7. Moving in together (§3.9)", "",
             f"Day {m['day']}: the option is open when the relationship goal is still met and cash ≥ ${money(m['cost'])} + "
             f"${money(cfg['endings']['finance_good_min_value'])}. Moving in costs ${money(m['cost'])} that day. Every "
             "value-based policy moves in when it can; careless decides at random (70%). \"Finances lost after moving\" = "
             "share of the runs that moved in whose money goal still failed on day 42 (end value below the bar after "
             "two more days of costs). Cash on day 40 is measured in the morning, after the day's payments.", "",
             table(["Policy", "Option open", "Moved in", "Moved in, of good-or-better runs (target 40-60%)",
                    "Finances lost after moving", "Cash on day 40 (p10 / median / p90)"], rows), ""]
    if "urgent_forced" in results and matrix is results["matrix"]:
        a = aggs(matrix, MAIN)
        f = {p: aggregate(runs) for p, runs in results["urgent_forced"].items()}
        rows = [[NAMES[p], f"{pct(a[p]['moved_in'])} → {pct(f[p]['moved_in'])}",
                 f"{pct(a[p]['moved_in_of_good'])} → {pct(f[p]['moved_in_of_good'])}",
                 f"{money(a[p]['cash_d40_p50'])} → {money(f[p]['cash_d40_p50'])}"] for p in PLAYERS]
        cost, gain = analysis.urgent_cost(a, f), analysis.urgent_move_gain(a, f)
        rows = [r + [f"{pct(a[p]['tiers']['best'])} → {pct(f[p]['tiers']['best'])}"] for r, p in zip(rows, PLAYERS)]
        lines += ["### Client C's urgent commission: declinable → always taken (the trade-off, §10.5)", "",
                  "v0.7: C pays the commission within 5 days of delivery (day 37 for a day-32 delivery), before the "
                  f"day-40 decision. Target (v0.8): always taking it costs imperfect careful's best ending ≤ 15 points "
                  f"(result: {cost * 100:.1f}) and raises its moving-in share by ≥ 5 points (result: {gain * 100:+.1f}).", "",
                  table(["Policy", "Moved in", "Moved in, of good-or-better", "Cash on day 40 (median)", "Best"], rows), ""]
    return lines + note(notes, "moving")


# --- 11. recommended changes and re-run ------------------------------------------------------------

def section_recommended(results, notes):
    if "recommended" not in results:
        return ["## 16. Recommended changes", "", "No overlay: `data/economy.recommended.yaml` does not exist, so there "
                "is no re-run.", ""] + note(notes, "recommended_none")
    rec = results["recommended"]
    rows = [[f"`{c['key']}`", c["from"], c["to"], c["why"], c["expected"]] for c in rec["overlay"]["rationale"]]
    met, total = targets_met(results, rec["matrix"])
    has_urgent = bool(rec.get("urgent_forced"))
    base_met, _ = targets_met(results, results["matrix"], extras=has_urgent, traps_row=False)
    skipped = "the trap-check row is" if has_urgent else "the urgent-forced and trap-check rows are"
    a = aggs(rec["matrix"], MAIN, PLAYERS)
    lines = ["## 16. Recommended changes and re-run", "",
             "The changes live in `data/economy.recommended.yaml` as an overlay on the tuned config. They are "
             "**not** merged into `economy.yaml`, pending the owner's review.", "",
             table(["Config key", "Tuned value", "Recommended", "Why", "Expected effect"], rows), "",
             f"**Result:** {met} of {total} comparable targets met (tuned config: {base_met} of the same {total}; "
             f"{skipped} not re-run).", ""]
    lines += note(notes, "recommended_intro")
    lines += section_targets(results, {}, rec["matrix"], "### Acceptance targets with the recommendations")
    lines += section_endings(results, {}, rec["matrix"], "### Endings with the recommendations")
    ra = aggs(rec["matrix"], MAIN, PLAYERS)
    lines += ["### L arc and moving in with the recommendations", "",
              table(["Policy", "L d14 (median)", "L d21", "Peak T d29-35", "L d42", "Moved in, of good-or-better"],
                    [[NAMES[p], f"{ra[p]['long_d14_p50']:.0f}", f"{ra[p]['long_d21_p50']:.0f}",
                      f"{ra[p]['peak_stress_w5_p50']:.0f}", f"{ra[p]['long_end_p50']:.0f}", pct(ra[p]["moved_in_of_good"])]
                     for p in PLAYERS]), ""]
    lines += ["### Stress with the recommendations", "", table(STRESS_HEADER, stress_rows_table(a, rec["matrix"], MAIN)), "",
              "![Stress over time, recommended](charts/stress_over_time_recommended.png)", "",
              "![Cash over time, recommended](charts/cash_over_time_recommended.png)", ""]
    return lines + note(notes, "recommended")


def write(results, out_dir):
    out_dir = Path(out_dir)
    notes_path = out_dir / "commentary.yaml"
    notes = yaml.safe_load(notes_path.read_text()) if notes_path.exists() else {}
    lines = ["# Paws & Paychecks: economy simulation report — round 7 (spec v0.8, final economy tuning round)", ""]
    lines += note(notes, "intro")
    lines += [f"Reproduce with `python -m sim.run --all` ({results['seeds']:,} seeds per policy and variant; "
              "deterministic per (config, policy, seed)). Earlier rounds: `SIM_REPORT_round1.md`, `SIM_REPORT_round2.md`, "
              "`SIM_REPORT_round3.md`, `SIM_REPORT_round4.md`, `SIM_REPORT_round5.md`, `SIM_REPORT_round6.md`.", ""]
    lines += note(notes, "toc")
    lines += section_tuning(results, notes, out_dir)
    lines += section_endings(results, notes, results["matrix"])
    lines += section_stress(results, notes, out_dir)
    lines += section_larc(results, notes, out_dir)
    lines += section_support(results, notes, results["matrix"])
    lines += section_week5(results, notes, results["matrix"])
    lines += section_moving(results, notes, results["matrix"])
    lines += section_summary(results, notes, results["matrix"])
    lines += section_feedback(results, notes, results["matrix"])
    lines += section_targets(results, notes, results["matrix"])
    lines += section_charts(results, notes, out_dir)
    lines += section_effects(results, notes, results["matrix"])
    lines += section_clients(results, notes, results["matrix"])
    lines += section_failure(results, notes)
    lines += section_sensitivity(results, notes)
    lines += section_round6(results, notes, out_dir)
    lines += section_recommended(results, notes)
    lines += ["## 17. Open issues", ""] + note(notes, "open_issues")
    lines += section_freeze(results, notes, out_dir)
    text = "\n".join(lines)
    while "\n\n\n" in text:
        text = text.replace("\n\n\n", "\n\n")
    (out_dir / "SIM_REPORT.md").write_text(text)


__all__ = ["write"]
