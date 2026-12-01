"""Write the short round-8 report (SIM_BASELINE.md §10.9, v0.9: the verification run, not a tuning round).

Round 8 re-runs the main tables at the frozen config (round 7's tuned values plus the v0.9 changes), checks every
acceptance target, and updates round 7's freeze summary. Tables and target checks come from the numbers; the
written commentary lives in sim/reports/commentary.yaml (keyed by section). Round 7's numbers come from
sim/reports/round7_headline.yaml, extracted once from the round-7 raw results with `headline()`.
"""
from pathlib import Path

import numpy as np
import yaml

from . import analysis, charts
from .config import get_path
from .metrics import aggregate
from .report import (FORCED, MAIN, NAMES, PLAYERS, POLICIES, STRESS_HEADER, aggs, arc_cell, money, note, pct,
                     runs_of, searched_paths, section_endings, section_support, spec_value, guardrail_text,
                     stress_rows_table, table, with_support_off)

BOOT = 200           # bootstrap resamples for the seed-noise estimate of a target row
NOISE_Z = 2          # "beyond seed noise" = outside the band by more than 2 bootstrap standard deviations
SEED = 20261130      # the bootstrap's own seed (the report is deterministic)

# §10.9: three rows accepted within noise, each with the band it is checked against instead
ACCEPTED = {
    ("imperfect_careful", "Urgent commission always taken raises the moving-in share (of good+) by >= 5 points"):
        (0.04, float("inf"), "≥ +4 points"),
    ("imperfect_careful", "Misses the stress goal in 10-15% of runs"): (0.09, 0.15, "9-15%"),
    ("imperfect_careful", "Tense evenings 0.3-1.5 per run"): (0.28, 1.5, "≥ 0.28 per run"),
}

# v0.9 (§7.9, §8.4): the owner's changes; (path, v0.9 value, round-7 value)
V09_CHANGES = [
    ("support.she_notices.no_missed_weeks", 3, 2),
    ("support.she_notices.no_tense_days", 5, 3),
    ("support.creature_comforts.max_deficit_days", 1, 2),
    ("support.earliest_day", 15, None),
    ("effects.pool.reading_nook.price", 125, 100),
]
V08_EXTRA = ["effects.pool.sunday_brunch.short_relief", "effects.pool.reading_nook.leisure_day_short_relief",
             "early_warning.rise", "early_warning.over_days", "early_warning.min_gap_days"]


# --- numeric target values (for the noise check and the round-7 comparison) ------------------------------------

def _extra_rows():
    """§10.5 rows beyond the §9.3 / §7.6 tables: label -> (value function, lo, hi). None = not numeric."""
    ic = analysis.MAIN_PLAYER
    return {
        "Lowest cash in days 28-35 in >= 60% of runs": (lambda a, e, u: a[ic]["low_day_28_35"], 0.60, 1.0),
        "Holds 7-9 picked effects at the end (shop items separate)": (lambda a, e, u: a[ic]["picked_count"], 7, 9),
        "No single offered effect in > 70% of top-decile runs (value-based policies)":
            (lambda a, e, u: e["worst_top_share"][2], 0.0, 0.70),
        "CAT tool picked 40-60% of the time when offered": (lambda a, e, u: e["cat_pick"], 0.40, 0.60),
        "Effect boost: average +5-12%": (lambda a, e, u: a[ic]["avg_effect_boost"], 0.05, 0.12),
        "Effect boost: last 5 workdays +7-15%": (lambda a, e, u: a[ic]["end_effect_boost"], 0.07, 0.15),
        "Feedback: longest gap without a job payment <= 10 days in >= 80% of runs":
            (lambda a, e, u: a[ic]["pay_gap_le_10"], 0.80, 1.0),
        "Story job accepted in >= 70% of runs (declinable)": (lambda a, e, u: a[ic]["story_job_taken"], 0.70, 1.0),
        "Accepts client C's urgent commission in 50-80% of runs": (lambda a, e, u: a[ic]["urgent_taken"], 0.50, 0.80),
        "Urgent commission always taken costs best <= 15 points":
            (lambda a, e, u: analysis.urgent_cost(a, u), float("-inf"), analysis.URGENT_COST_MAX),
        "Urgent commission always taken raises the moving-in share (of good+) by >= 5 points":
            (lambda a, e, u: analysis.urgent_move_gain(a, u), analysis.URGENT_MOVE_GAIN, float("inf")),
    }


def row_spec(policy, label):
    """(value function, lo, hi) for one §10.5 row, or None for the categorical rows (dead effects, unsold shop
    items, the trap check)."""
    for p, lab, key, lo, hi, *_ in analysis.ENDING_TARGETS + analysis.STRESS_TARGETS:
        if (p, lab) == (policy, label):
            return (lambda a, e, u, p=p, key=key: analysis.metric(a[p], key)), lo, hi
    return _extra_rows().get(label)


def inputs(results):
    """(aggregates incl. support off, effects summary, urgent-forced aggregates, trap check) of the main variant."""
    matrix = results["matrix"]
    a = with_support_off(results, matrix, aggs(matrix, MAIN), MAIN)
    eff = analysis.effects_summary(runs_of(matrix, MAIN), results["config"])
    urgent = {p: aggregate(r) for p, r in results["urgent_forced"].items()}
    return a, eff, urgent, analysis.trap_check(results["traps"])


def target_table(results):
    """Every §10.5 row: dicts with policy, target, text, met, value (float or None), lo, hi."""
    a, eff, urgent, trap = inputs(results)
    rows = []
    for policy, label, text, met in analysis.check_targets(a, eff, urgent, trap):
        spec = row_spec(policy, label)
        value = float(spec[0](a, eff, urgent)) if spec else None
        rows.append({"policy": policy, "target": label, "text": text, "met": bool(met), "value": value,
                     "lo": spec[1] if spec else None, "hi": spec[2] if spec else None})
    return rows


def _run_sets(results):
    """The paired run lists (same seeds, same order) a row's value can depend on."""
    sets = {p: results["matrix"][(p, *MAIN)] for p in POLICIES}
    sets[analysis.SUPPORT_OFF] = results["support_off"]
    sets.update({("urgent", p): r for p, r in results["urgent_forced"].items()})
    return sets


def bootstrap_sd(results, policy, label):
    """Seed noise of one row: the standard deviation of its value over BOOT paired bootstrap resamples of the seeds
    (every policy's runs, support off and the urgent-forced runs resampled with the same seed indices). The two
    effect rows read an effects summary of all policies and are not resampled (None)."""
    spec = row_spec(policy, label)
    if spec is None or label in ("No single offered effect in > 70% of top-decile runs (value-based policies)",
                                 "CAT tool picked 40-60% of the time when offered"):
        return None
    urgent_row = label.startswith("Urgent commission always taken")
    keys = [analysis.MAIN_PLAYER, ("urgent", analysis.MAIN_PLAYER)] if urgent_row else [policy]
    sets = _run_sets(results)
    n = len(sets[keys[0]])
    rng = np.random.default_rng(SEED)
    values = []
    for _ in range(BOOT):
        idx = rng.integers(0, n, n)
        sample = {k: aggregate([sets[k][i] for i in idx]) for k in keys}
        a = {k: v for k, v in sample.items() if not isinstance(k, tuple)}
        u = {k[1]: v for k, v in sample.items() if isinstance(k, tuple)}
        values.append(spec[0](a, None, u))
    return float(np.std(values))


def judge(results, row):
    """Adds 'band' (the band checked: the spec's, or §10.9's accepted band), 'sd', 'outside' and 'status':
    met / accepted within noise / missed within noise / missed beyond noise."""
    key = (row["policy"], row["target"])
    lo, hi = row["lo"], row["hi"]
    row["band_note"] = None
    if key in ACCEPTED:
        lo, hi, row["band_note"] = ACCEPTED[key]
    if row["met"]:
        row.update(status="met", sd=None, outside=0.0)
        return row
    v = row["value"]
    if v is None:
        row.update(status="missed", sd=None, outside=None)
        return row
    inside = lo - 1e-9 <= v <= hi + 1e-9
    outside = 0.0 if inside else (lo - v if v < lo else v - hi)
    sd = bootstrap_sd(results, *key)
    row.update(sd=sd, outside=outside)
    if key in ACCEPTED and inside:
        row["status"] = "accepted within noise"
    elif sd is not None and outside <= NOISE_Z * sd + 1e-12:
        row["status"] = "missed within noise"
    else:
        row["status"] = "missed beyond noise"
    return row


# --- round-7 headline (extracted once from the round-7 raw results) ---------------------------------------------

HEAD_KEYS = ("parents", "good_or_better", "book_finished", "finance_good", "mean_stress", "long_d14_p50",
             "long_d21_p50", "peak_stress_w5_p50", "long_end_p50", "long_end_40", "days_at_100_p50", "stress_goal_missed",
             "tense_count", "support_she", "support_she_day_p50", "support_creature", "support_creature_day_p50",
             "end_value_p50", "urgent_taken", "picked_count", "shop_count", "moved_in_of_good", "rel_weeks_missed",
             "pet_deficit_days", "low_day_28_35")


def policy_headline(a):
    out = {k: float(a[k]) for k in HEAD_KEYS if k in a}
    out.update(best=float(a["tiers"]["best"]), pet_goal=float(a["goals"]["pet"]),
               relationship_goal=float(a["goals"]["relationship"]), stress_goal=float(a["goals"]["stress"]))
    return out


def headline(results, sensitivity_top=8):
    """The numbers a later round compares against: per-policy headline (main variant), every target row, nook buy
    rates, the config values of the freeze table and (if swept) the most fragile sensitivity rows."""
    matrix = results["matrix"]
    a = aggs(matrix, MAIN)
    eff = analysis.effects_summary(runs_of(matrix, MAIN), results["config"])
    rows = target_table(results)
    out = {"seeds": results["seeds"],
           "policies": {p: policy_headline(a[p]) for p in POLICIES},
           "support_off": policy_headline(aggregate(results["support_off"])),
           "targets": [{k: r[k] for k in ("policy", "target", "text", "met", "value")} for r in rows],
           "targets_met": f"{sum(r['met'] for r in rows)}/{len(rows)}",
           "nook_bought": {p: float(eff["reports"][p]["buy_rate"].get("reading_nook", 0.0)) for p in PLAYERS},
           "config": {}, "how_set": {}}
    for path in freeze_paths():
        try:
            out["config"][path] = get_path(results["config"], path)
        except (KeyError, IndexError, TypeError):
            out["config"][path] = None
    for path in searched_paths():
        start, final = get_path(results["config_file"], path), get_path(results["config"], path)
        out["how_set"][path] = "searched: moved" if final != start else "searched: kept"
    if results.get("sensitivity"):
        base = aggs(matrix, MAIN, PLAYERS)
        out["sensitivity_top"] = [[p, float(sw)] for p, sw in
                                  analysis.sensitivity_rank(base, results["sensitivity"])[:sensitivity_top]]
    if results.get("recommended"):
        rec = results["recommended"]
        ra = aggregate(rec["matrix"][(analysis.MAIN_PLAYER, *MAIN)])
        out["overlay_imperfect_careful"] = policy_headline(ra)
        out["overlay_imperfect_careful"]["support_off_good_or_better"] = float(aggregate(rec["support_off"])["good_or_better"])
    return out


def freeze_paths():
    from sim.run import FIXED
    return searched_paths() + list(FIXED) + V08_EXTRA + [p for p, _, _ in V09_CHANGES]


def load_round7(out_dir):
    path = Path(out_dir) / "round7_headline.yaml"
    return yaml.safe_load(path.read_text()) if path.exists() else {}


# --- sections ---------------------------------------------------------------------------------------------------

def retitle(lines, heading):
    return [heading] + lines[1:]


def section_changes(results, notes):
    cfg = results["config"]
    rows = [[f"`{p}`", "-" if old is None else f"{old:g}", f"**{get_path(cfg, p):g}**"] for p, _, old in V09_CHANGES]
    return ["## 1. Changes applied", "",
            table(["Config key", "Round 7", "Round 8 (v0.9)"], rows), ""] + note(notes, "changes")


def section_stress(results, notes, out_dir):
    matrix = results["matrix"]
    charts_dir = Path(out_dir) / "charts"
    charts_dir.mkdir(parents=True, exist_ok=True)
    charts.stress_over_time(runs_of(matrix, MAIN, PLAYERS), charts_dir / "stress_over_time.png",
                            "Stress over time (round 8; with effects, story job declinable)")
    charts.long_arc(runs_of(matrix, MAIN, PLAYERS), charts_dir / "long_arc.png",
                    "Long-term stress L over time (round 8; with effects, story job declinable)", results["config"])
    a = aggs(matrix, MAIN, PLAYERS)
    days = (1, 7, 14, 21, 28, 35, 42)
    arc = [[NAMES[p]] + [arc_cell(matrix[(p, *MAIN)], d) for d in days] + [f"{a[p]['peak_stress_w5_p50']:.0f}"]
           for p in PLAYERS]
    checkpoints = [[NAMES[p], label, v, "yes" if ok else "**no**"] for p, label, v, ok, _ in analysis.stress_rows(a)
                   if label.startswith("L arc")]
    return ["## 3. Stress and the L arc", "",
            "S = short-term, L = long-term, T = min(100, S + L), at the end of the day before sleep. With effects, story "
            "job declinable. The §7.6 target rows are in §5.", "",
            "![Stress over time](charts/stress_over_time.png)", "",
            table(STRESS_HEADER, stress_rows_table(a, matrix, MAIN)), "",
            "### L at the end of selected days: median (10th–90th percentile)", "",
            "![L over time](charts/long_arc.png)", "",
            table(["Policy"] + [f"d{d}" for d in days] + ["Peak T d29-35 (median)"], arc), "",
            "### The L-arc checkpoints (imperfect careful, §7.6)", "",
            table(["Policy", "Target", "Result", "Met"], checkpoints), ""] + note(notes, "stress")


def section_traps(results, notes):
    """The §10.7 trap analysis, imperfect careful only (§10.9)."""
    from .failure import ENTRY_BEFORE, TRAP_STATES
    rows = []
    for state in TRAP_STATES:
        t = results["traps"].get((analysis.MAIN_PLAYER, state))
        if not t:
            continue
        b, res = t["base"], t["rescue"]
        best = max(res, key=lambda k: (res[k]["recovered"], k)) if res else None
        best_rate = res[best]["recovered"] if best else float("nan")
        is_trap = bool(res) and best_rate < analysis.TRAP_LIMIT
        off = t.get("off", {})
        rows.append([f"`{state}`" + (" **TRAP**" if is_trap else ""), pct(b["entered_early"]),
                     money(b["entry_day_p50"]), f"{pct(b['recovered'])} / {pct(b['good_or_better'])}",
                     f"{best.replace('_', ' ')}: {pct(best_rate)}" if best else "-",
                     pct(off["support_off"]["recovered"]) if "support_off" in off else "-",
                     pct(off["warning_off"]["recovered"]) if "warning_off" in off else "-"])
    return ["### Trap analysis (§10.7, imperfect careful only)", "",
            f"Runs entering each state before day {ENTRY_BEFORE}; recovered = the state lets go within 7 days. Rescue "
            "re-runs and the support-off / warning-off re-runs use the same seeds (round 7's method). A trap = fewer than "
            f"{analysis.TRAP_LIMIT:.0%} recover even with the best rescue action.", "",
            table(["State", f"Entered before d{ENTRY_BEFORE}", "Entry day (median)", "Recovered / good+ (no rescue)",
                   "Best rescue: recovered", "Support off: recovered", "Warning off: recovered"], rows), ""] \
        + note(notes, "traps")


STATUS_TEXT = {"met": "yes", "accepted within noise": "accepted (within noise)",
               "missed within noise": "no, within noise", "missed beyond noise": "**no, beyond noise**", "missed": "**no**"}


def fmt_value(row):
    v = row["value"]
    if v is None:
        return "-"
    return f"{v:.3f}" if abs(v) < 2 else f"{v:.1f}"


def section_targets(results, notes, rows, r7):
    old = {(t["policy"], t["target"]): t for t in r7.get("targets", [])}
    forced = {(r[0], r[1]): r for r in analysis.check_targets(aggs(results["matrix"], FORCED),
                                                      analysis.effects_summary(runs_of(results["matrix"], FORCED),
                                                                               results["config"]))}
    table_rows = []
    for r in rows:
        o = old.get((r["policy"], r["target"]))
        band = f" (§10.9: {r['band_note']})" if r["band_note"] else ""
        noise = "-" if r.get("sd") is None else f"±{NOISE_Z * r['sd']:.3f}"
        f = forced.get((r["policy"], r["target"]))
        table_rows.append([NAMES.get(r["policy"], r["policy"]), r["target"] + band, r["text"],
                           STATUS_TEXT[r["status"]], noise, o["text"] if o else "-",
                           ("yes" if o["met"] else "no") if o else "-", f"{f[2]} ({'yes' if f[3] else 'no'})" if f else "-"])
    counts = {s: sum(1 for r in rows if r["status"] == s) for s in STATUS_TEXT}
    return ["## 5. Every acceptance target (§9.3, §7.6, §10.5)", "",
            f"Main variant (with effects, story job declinable), {results['seeds']:,} seeds. **{counts['met']} of {len(rows)} "
            f"met; {counts['accepted within noise']} accepted within noise (§10.9); {counts['missed within noise']} missed "
            f"within noise; {counts['missed beyond noise'] + counts['missed']} missed beyond noise.** Round 7 met "
            f"{r7.get('targets_met', '-')}.", "",
            f"Noise = ±{NOISE_Z} standard deviations of the row's value over {BOOT} paired bootstrap resamples of the seeds, "
            "computed for rows outside their band (the support-off, urgent-forced and main runs are resampled together, "
            "so the urgent trade-off is a paired difference). A row \"moves out beyond noise\" if it is outside its band "
            "by more than that. The three §10.9 rows are checked against their accepted bands. The last column repeats "
            "the check with the story job always taken (rows that need the extra runs are not repeated).", "",
            table(["Policy", "Target", "Round 8", "Met", "Noise (±2 sd)", "Round 7", "Round 7 met", "Story always taken"],
                  table_rows), ""] + note(notes, "targets")


COMPARE = (("Parents' ending", "parents", pct), ("Best", "best", pct), ("Good or better", "good_or_better", pct),
           ("Book finished", "book_finished", pct), ("Pet goal", "pet_goal", pct),
           ("Relationship goal", "relationship_goal", pct), ("Stress goal", "stress_goal", pct),
           ("Finances good", "finance_good", pct), ("Average T", "mean_stress", lambda x: f"{x:.1f}"),
           ("Peak T d29-35", "peak_stress_w5_p50", lambda x: f"{x:.0f}"), ("L day 42", "long_end_p50", lambda x: f"{x:.1f}"),
           ("She notices", "support_she", pct), ("Creature comforts", "support_creature", pct),
           ("Moved in (of good+)", "moved_in_of_good", pct), ("End value (median)", "end_value_p50", money))


def section_round7(results, notes, r7):
    if not r7:
        return []
    now = headline(results)
    rows = [[NAMES[p]] + [f"{f(r7['policies'][p][k])} → {f(now['policies'][p][k])}" for _, k, f in COMPARE]
            for p in POLICIES]
    ov = r7.get("overlay_imperfect_careful")
    ic_rows = []
    if ov:
        keys = (("She notices", "support_she", pct), ("She notices: day (median)", "support_she_day_p50", money),
                ("Creature comforts", "support_creature", pct), ("Creature: day (median)", "support_creature_day_p50", money),
                ("Best", "best", pct), ("Good or better", "good_or_better", pct),
                ("Stress goal missed", "stress_goal_missed", lambda x: f"{x:.1%}"),
                ("Tense evenings per run", "tense_count", lambda x: f"{x:.3f}"),
                ("Peak T d29-35", "peak_stress_w5_p50", lambda x: f"{x:.1f}"),
                ("Moved in (of good+)", "moved_in_of_good", pct), ("Effects: bought", "shop_count", lambda x: f"{x:.2f}"))
        ic = r7["policies"][analysis.MAIN_PLAYER]
        ic_rows = [[label, f(ic[k]), f(ov[k]), f"**{f(now['policies'][analysis.MAIN_PLAYER][k])}**"] for label, k, f in keys]
        ic_rows.append(["Support off: good or better", pct(r7["support_off"]["good_or_better"]),
                        pct(ov["support_off_good_or_better"]), f"**{pct(now['support_off']['good_or_better'])}**"])
    nook = [[NAMES[p], pct(r7["nook_bought"][p]), pct(now["nook_bought"][p])] for p in PLAYERS]
    lines = ["## 6. Comparison with round 7", "",
             f"Round 7 = the tuned v0.8 config (`SIM_REPORT_round7.md`); round 8 = the same plus the v0.9 changes. Both "
             f"{results['seeds']:,} seeds, with effects, story job declinable.", "",
             table(["Policy"] + [c for c, _, _ in COMPARE], rows), ""]
    if ic_rows:
        lines += ["### Imperfect careful: round 7, round 7's overlay, round 8", "",
                  "Round 7's overlay (§16 there) had the stricter conditions only (3 weeks, 5 days, ≤ 1 deficit) from day 1 "
                  "and the nook at $100. The step from the overlay to round 8 is the day-15 start and the $125 nook.", "",
                  table(["Imperfect careful", "Round 7", "Round 7 overlay", "Round 8"], ic_rows), ""]
    lines += ["### The reading nook: share of runs that buy it", "",
              table(["Policy", "Round 7 ($100)", "Round 8 ($125)"], nook), ""]
    return lines + note(notes, "round7")


def freeze_rows(results, r7):
    from sim.run import FIXED
    cfg = results["config"]
    old, how7 = r7.get("config", {}), r7.get("how_set", {})
    rows = []
    v09 = {p: (new, prev) for p, new, prev in V09_CHANGES}
    for path in freeze_paths():
        final = get_path(cfg, path)
        r7v = old.get(path)
        spec = spec_value(path)
        if path in v09:
            how, guard, spec_txt = "v0.9 change (owner)", "spec (v0.9)", f"{v09[path][0]:g}"
        elif path in FIXED:
            how, guard, spec_txt = "fixed (v0.8), not searched", "fixed", f"{FIXED[path]:g}"
        elif path in V08_EXTRA:
            how, guard, spec_txt = "v0.8 spec value", "spec (v0.8)", f"{final:g}"
        else:
            how = "round 7 " + how7.get(path, "searched")
            guard = guardrail_text(path) if spec is not None or path == "moving_in.cost" else {
                "start.cash": "search 800-2,400", "book.remaining_hours": "search 50-80",
                "effects.pool.cat_tool.price_per_week": "search 30-100"}.get(path, "-")
            spec_txt = "-" if spec is None else f"{spec:g}"
        rows.append([f"`{path}`", f"**{final:g}**", spec_txt, guard, "-" if r7v is None else f"{r7v:g}", how])
    return rows


def section_freeze(results, notes, rows, r7):
    ok = [r for r in rows if r["status"] == "met"]
    acc = [r for r in rows if r["status"] == "accepted within noise"]
    miss = [r for r in rows if r["status"] not in ("met", "accepted within noise")]
    why = notes.get("freeze_misses", {}) or {}
    acc_rows = [[NAMES.get(r["policy"], r["policy"]), r["target"], r["text"], r["band_note"],
                 " ".join(why.get(r["target"], "").split()) or "Accepted by the owner (v0.9)."] for r in acc]
    miss_rows = [[NAMES.get(r["policy"], r["policy"]), r["target"], r["text"], STATUS_TEXT[r["status"]],
                  " ".join(why.get(r["target"], "(see §5)").split())] for r in miss]
    risks = [[p, f"{sw * 100:.0f} pp"] for p, sw in r7.get("sensitivity_top", [])]
    lines = ["## 7. Final freeze summary (round 7's §18, updated for v0.9)", ""] + note(notes, "freeze_intro") + [
        "### 7.1 The final config", "",
        "Every number round 7's searches set, the numbers v0.8 fixed, the v0.8 spec changes, and the v0.9 changes. "
        "\"Spec\" = the SIM_BASELINE.md value the search started from (v0.8; guardrails ½×–2× of it, or the listed "
        "range). Round 8 searched nothing. The full config, with a comment per value, is `data/economy.yaml`.", "",
        table(["Config key", "Final (frozen)", "Spec", "Guardrail / range", "Round 7", "How set"], freeze_rows(results, r7)), "",
        f"### 7.2 Targets: {len(ok)} met, {len(acc)} accepted within noise, {len(miss)} missed (of {len(rows)})", "",
        "Met: " + "; ".join(f"{NAMES.get(r['policy'], r['policy'])}: {r['target']} ({r['text']})" for r in ok) + ".", ""]
    if acc_rows:
        lines += ["**Accepted within noise (v0.9, §10.9):**", "",
                  table(["Policy", "Target", "Result", "Accepted band", "Note"], acc_rows), ""]
    lines += ["**Missed:**", "",
              table(["Policy", "Target", "Result", "Status", "Why / smallest fix (owner decides)"], miss_rows)
              if miss_rows else "None.", ""]
    lines += ["### 7.3 Known limitations of the simulation", ""] + note(notes, "freeze_limitations")
    lines += ["### 7.4 What the game must make visible for the balance to hold", ""] + note(notes, "freeze_visible")
    lines += ["### 7.5 Risks to watch in playtesting", "",
              "Round 8 ran no sensitivity sweep (§10.9). The most fragile parameters from round 7's sweep (largest change "
              "in any player policy's parents' / best / good-or-better / stress-goal-missed share at ±25%):", "",
              table(["Parameter", "Max swing (round 7)"], risks), ""] + note(notes, "freeze_risks")
    return lines


def write(results, out_dir):
    out_dir = Path(out_dir)
    notes_path = out_dir / "commentary.yaml"
    notes = yaml.safe_load(notes_path.read_text()) if notes_path.exists() else {}
    r7 = load_round7(out_dir)
    rows = [judge(results, r) for r in target_table(results)]
    lines = ["# Paws & Paychecks: economy simulation report — round 8 (spec v0.9, the verification run)", ""]
    lines += note(notes, "intro")
    lines += [f"Reproduce with `python -m sim.run --verify` ({results['seeds']:,} seeds per policy and variant; "
              "deterministic per (config, policy, seed)); `python -m sim.run --report` rebuilds this file from the saved "
              "results. Round 7, the last tuning round, is `SIM_REPORT_round7.md`.", ""]
    lines += section_changes(results, notes)
    lines += section_endings(results, notes, results["matrix"], "## 2. Endings and money")
    lines += section_stress(results, notes, out_dir)
    lines += retitle(section_support(results, notes, results["matrix"]), "## 4. Support: fire rates, firing day, support off")
    lines += section_targets(results, notes, rows, r7)
    lines += section_traps(results, notes)
    lines += section_round7(results, notes, r7)
    lines += section_freeze(results, notes, rows, r7)
    lines += ["## 8. Questions for the owner", ""] + note(notes, "owner_questions")
    text = "\n".join(lines)
    while "\n\n\n" in text:
        text = text.replace("\n\n\n", "\n\n")
    (out_dir / "SIM_REPORT.md").write_text(text)


__all__ = ["write", "headline"]
