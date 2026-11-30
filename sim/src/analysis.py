"""Turn run results into the numbers the report needs: targets (SIM_BASELINE.md §7.6, §9.3, §10.5,
v0.8), the stress, starting-cash and H searches (v0.6: the stress search also scores the ending rows, and
the cash/stress alternation ends with a tie-break; v0.8: a searched number moves only past the noise rule,
`noise_threshold` / `pick_with_noise`), effects analysis, sensitivity, and the failure and trap analysis (§10.7).

Reading of the targets' wording (listed in the report's Open issues):
"~a-b%" = the range a-b; "0%" = below 0.5% of runs; "~0%" = at most 2%; "~0-5%" = at most 5%.
"""
from collections import Counter, defaultdict
from itertools import combinations

import numpy as np

from . import failure
from .metrics import GOALS, aggregate

ZERO, NEAR_ZERO = 0.005, 0.02


def band(lo, hi):
    return lambda x: lo - 1e-9 <= x <= hi + 1e-9


def at_most(hi):
    return lambda x: x <= hi + 1e-9


def at_least(lo):
    return lambda x: x >= lo - 1e-9


# (policy, label, metric key, lo, hi): lo/hi give the distance to the target when missed (§9.3, v0.6)
ENDING_TARGETS = [
    ("imperfect_careful", "Finishes book ~40-50%", "book_finished", 0.40, 0.50),
    ("imperfect_careful", "Best ~35-45%", "best", 0.35, 0.45),
    ("imperfect_careful", "Good or better ~70-80%", "good_or_better", 0.70, 0.80),
    ("imperfect_careful", "Parents' ending <= 8%", "parents", 0.0, 0.08),
    ("imperfect_careful", "Moves in together in 40-60% of its good-or-better runs", "moved_in_of_good", 0.40, 0.60),
    ("careful", "Parents' ending <= 2%", "parents", 0.0, NEAR_ZERO),
    ("book_heavy", "Finishes book >= 95%", "book_finished", 0.95, 1.0),
    ("book_heavy", "Best ~45-55%", "best", 0.45, 0.55),
    ("book_heavy", "Good or better = best (good ending <= 2%)", "good", 0.0, NEAR_ZERO),
    ("book_heavy", "Parents' ending or poor finances 15-30%", "parents_or_poor", 0.15, 0.30),
    ("grinder", "Finishes book ~0% (<= 2%)", "book_finished", 0.0, NEAR_ZERO),
    ("grinder", "Best 0%", "best", 0.0, ZERO),
    ("grinder", "Good or better <= 10%", "good_or_better", 0.0, 0.10),
    ("grinder", "Parents' ending <= 5%", "parents", 0.0, 0.05),
    ("careless", "Finishes book ~0-5%", "book_finished", 0.0, 0.05),
    ("careless", "Best ~0% (<= 2%)", "best", 0.0, NEAR_ZERO),
    ("careless", "Good or better <= 10%", "good_or_better", 0.0, 0.10),
    ("careless", "Parents' ending or poor finances >= 60%", "parents_or_poor", 0.60, 1.0),
    ("greedy_optimal", "Best 0%", "best", 0.0, ZERO),
    ("greedy_optimal", "Good or better 0%", "good_or_better", 0.0, ZERO),
]

# §7.6 stress targets: (policy, label, metric key, lo, hi, scale). `scale` turns a miss into the same
# units as a share (stress points / 100), so misses can be summed.
STRESS_TARGETS = [   # v0.7: the L arc with the floor (hold at ~25, rise in week 5, resolve in week 6); v0.8: relaxed rows, support
    ("imperfect_careful", "L arc: median L on day 14 25-32 (holding at the floor)", "long_d14_p50", 25, 32, 100),
    ("imperfect_careful", "L arc: median L on day 21 18-28 (the good day)", "long_d21_p50", 18, 28, 100),
    ("imperfect_careful", "L arc: median peak T in days 29-35 55-75", "peak_stress_w5_p50", 55, 75, 100),
    ("imperfect_careful", "L arc: median L on day 42 12-28", "long_end_p50", 12, 28, 100),
    ("imperfect_careful", "Average T over the run 28-40", "mean_stress", 28, 40, 100),
    ("imperfect_careful", "S above 30 on >= 2 days of week 5 in >= 60% of runs", "s30_w5_2days", 0.60, 1.0, 1),
    ("imperfect_careful", "Misses the stress goal in 10-15% of runs", "stress_goal_missed", 0.10, 0.15, 1),
    ("imperfect_careful", "Tense evenings 0.3-1.5 per run", "tense_count", 0.3, 1.5, 10),
    ("careful", "Meets the stress goal in >= 90% of runs", "stress_goal_met", 0.90, 1.0, 1),
    ("careful", "Median peak T in days 29-35 50-75", "peak_stress_w5_p50", 50, 75, 100),
    ("book_heavy", "Meets the stress goal in >= 60% of runs", "stress_goal_met", 0.60, 1.0, 1),
    ("grinder", "Average T 60-85", "mean_stress", 60, 85, 100),
    ("grinder", "L >= 40 on day 42 in >= 80% of runs", "long_end_40", 0.80, 1.0, 1),
    ("grinder", "Fails the stress goal in >= 80% of runs", "stress_goal_missed", 0.80, 1.0, 1),
    ("grinder", "Median days at T = 100 <= 16", "days_at_100_p50", 0, 16, 42),
    # v0.8: support matters, but isn't the only way through week 5
    ("imperfect_careful", "Support: \"she notices\" fires in 50-75% of runs", "support_she", 0.50, 0.75, 1),
    ("imperfect_careful_support_off", "Support off: good or better in >= 45% of runs", "good_or_better", 0.45, 1.0, 1),
]
SUPPORT_OFF = "imperfect_careful_support_off"   # imperfect careful run with support.enabled false (§7.6, v0.8)


def metric(a, key):
    if key in ("best", "good"):
        return a["tiers"][key]
    if key == "stress_goal_met":
        return 1 - a["stress_goal_missed"]
    return a[key]


def miss(value, lo, hi):
    return max(0.0, lo - value) + max(0.0, value - hi)


LEVEL_KEYS = ("mean_stress", "peak_stress_w5_p50", "long_d14_p50", "long_d21_p50", "long_end_p50")


def fmt(key, v):
    if key == "days_at_100_p50":
        return f"{v:.0f} days"
    if key == "tense_count":
        return f"{v:.2f}"
    return f"{v:.1f}" if key in LEVEL_KEYS else f"{v:.1%}"


def target_rows(targets, agg_by_policy):
    """[(policy, label, value text, met, distance)] for the policies present."""
    rows = []
    for pol, label, key, lo, hi, *scale in targets:
        if pol not in agg_by_policy:
            continue
        v = metric(agg_by_policy[pol], key)
        d = miss(v, lo, hi) / (scale[0] if scale else 1)
        rows.append((pol, label, fmt(key, v), d <= 1e-9, d))
    return rows


def ending_rows(agg_by_policy):
    return target_rows(ENDING_TARGETS, agg_by_policy)


def stress_rows(agg_by_policy):
    return target_rows(STRESS_TARGETS, agg_by_policy)


FEEDBACK_SHARE = 0.80
MAIN_PLAYER = "imperfect_careful"


URGENT_COST_MAX = 0.15     # §10.5 (v0.8; was 0.10): taking the urgent commission always costs imperfect careful's best <= 15 points...
URGENT_MOVE_GAIN = 0.05    # ...and raises its moving-in share (of good-or-better runs) by >= 5 points
TRAP_CHECK_SHARE = 0.25    # §7.6: >= 25% of imperfect careful's L >= 40 runs recover (best rescue or early warning)


def urgent_cost(agg, urgent_agg):
    """Imperfect careful's best-ending share, declinable minus always taken."""
    return agg[MAIN_PLAYER]["tiers"]["best"] - urgent_agg[MAIN_PLAYER]["tiers"]["best"]


def urgent_move_gain(agg, urgent_agg):
    """Imperfect careful's moving-in share of good-or-better runs, always taken minus declinable."""
    return urgent_agg[MAIN_PLAYER]["moved_in_of_good"] - agg[MAIN_PLAYER]["moved_in_of_good"]


def check_targets(agg, eff, urgent_agg=None, trap=None):
    """All §10.5 rows: (policy, target, value text, met). `eff` = effects_summary(); `urgent_agg` = the
    urgent-commission-always-taken aggregates; `trap` = trap_check() (both optional: not in every re-run)."""
    rows = [r[:4] for r in ending_rows(agg)] + [r[:4] for r in stress_rows(agg)]
    if trap is not None:
        rows.append((MAIN_PLAYER, "Trap check: L >= 40 entered before day 36, >= 25% recover within 7 days "
                     "(best rescue or the early-warning response)", trap["text"], trap["met"]))
    c = agg[MAIN_PLAYER]
    rows.append((MAIN_PLAYER, "Lowest cash in days 28-35 in >= 60% of runs", f"{c['low_day_28_35']:.1%}", c["low_day_28_35"] >= 0.60))
    picked, bought = c["picked_count"], c["shop_count"]
    rows.append((MAIN_PLAYER, "Holds 7-9 picked effects at the end (shop items separate)",
                 f"{picked:.1f} picked (+ {bought:.1f} bought)", band(7, 9)(picked)))
    worst = eff["worst_top_share"]
    rows.append(("effects", "No single offered effect in > 70% of top-decile runs (value-based policies)",
                 f"highest: {worst[0]} for {worst[1]}, {worst[2]:.0%}", worst[2] <= 0.70))
    cat = eff["cat_pick"]
    rows.append((MAIN_PLAYER, "CAT tool picked 40-60% of the time when offered", f"{cat:.0%}", band(0.40, 0.60)(cat)))
    dead = eff["dead"]
    rows.append(("effects", "No dead effects", ", ".join(dead) if dead else "none", not dead))
    unsold = eff["unsold_shop"]
    rows.append(("effects", "Every shop item bought by a value-based policy in >= 10% of runs",
                 ", ".join(unsold) + " below 10%" if unsold else "all", not unsold))
    rows.append((MAIN_PLAYER, "Effect boost: average +5-12%", f"{c['avg_effect_boost']:+.1%}", band(0.05, 0.12)(c["avg_effect_boost"])))
    rows.append((MAIN_PLAYER, "Effect boost: last 5 workdays +7-15%", f"{c['end_effect_boost']:+.1%}", band(0.07, 0.15)(c["end_effect_boost"])))
    rows.append((MAIN_PLAYER, "Feedback: longest gap without a job payment <= 10 days in >= 80% of runs",
                 f"{c['pay_gap_le_10']:.0%}", c["pay_gap_le_10"] >= FEEDBACK_SHARE))
    rows.append((MAIN_PLAYER, "Story job accepted in >= 70% of runs (declinable)", f"{c['story_job_taken']:.0%}", c["story_job_taken"] >= 0.70))
    rows.append((MAIN_PLAYER, "Accepts client C's urgent commission in 50-80% of runs", f"{c['urgent_taken']:.0%}",
                 band(0.50, 0.80)(c["urgent_taken"])))
    if urgent_agg is not None:
        cost = urgent_cost(agg, urgent_agg)
        rows.append((MAIN_PLAYER, "Urgent commission always taken costs best <= 15 points", f"{cost * 100:.1f} points",
                     cost <= URGENT_COST_MAX + 1e-9))
        gain = urgent_move_gain(agg, urgent_agg)
        rows.append((MAIN_PLAYER, "Urgent commission always taken raises the moving-in share (of good+) by >= 5 points",
                     f"{gain * 100:+.1f} points", gain >= URGENT_MOVE_GAIN - 1e-9))
    return rows


def trap_check(traps):
    """§7.6 trap check from the trap analysis: imperfect careful's L >= 40 (`long_high`) runs entering before
    day 36; met if the best rescue action or the plain runs (which include the early-warning response) let
    >= 25% recover within 7 days."""
    t = traps.get((MAIN_PLAYER, "long_high"))
    if not t:
        return {"text": "not entered", "met": True}
    plain = t["base"]["recovered"]
    best = max((r["recovered"] for r in t["rescue"].values()), default=float("nan"))
    value = np.nanmax([plain, best]) if t["rescue"] else plain
    return {"text": f"plain {plain:.0%}, best rescue {best:.0%}" if t["rescue"] else f"plain {plain:.0%}",
            "met": bool(value >= TRAP_CHECK_SHARE - 1e-9)}


# --- searches -----------------------------------------------------------------------------------

def score(rows):
    """(targets met, total distance, number of rows)."""
    return sum(1 for r in rows if r[3]), sum(r[4] for r in rows), len(rows)


STRESS_ENDING_POLICIES = ("imperfect_careful", "careful", "book_heavy")


def stress_search_rows(agg_by_policy):
    """v0.6 (§10.3): the stress search scores the §7.6 rows and the §9.3 ending rows of imperfect careful,
    ideal careful and book-heavy, so it can't buy stress targets with endings."""
    return stress_rows(agg_by_policy) + [r for r in ending_rows(agg_by_policy) if r[0] in STRESS_ENDING_POLICIES]


def stress_score(agg_by_policy):
    return score(stress_search_rows(agg_by_policy))


def cash_score(agg_by_policy):
    """(ending/low-day targets met, total distance) for the starting-cash search. Book-finish rows
    are left out (H sets them). Higher met wins, then lower distance."""
    rows = [r for r in ending_rows(agg_by_policy) if "book" not in r[1].lower()]
    c = agg_by_policy[MAIN_PLAYER]
    low_miss = max(0.0, 0.60 - c["low_day_28_35"])
    met = sum(1 for r in rows if r[3]) + (low_miss <= 1e-9)
    return met, sum(r[4] for r in rows) + low_miss, len(rows) + 1


def pick_closest(search, score_fn, prefer):
    """search: {value: agg_by_policy}. Smallest total distance to the targets, then most targets met,
    then closest to `prefer` (the current value). Distance first, because the stress targets pull
    against each other (a higher average T vs. fewer stress-goal misses)."""
    return min(search, key=lambda v: (round(score_fn(search[v])[1], 6), -score_fn(search[v])[0], abs(v - prefer), v))


NOISE_FACTOR, NOISE_MIN = 2.0, 0.05   # §10.3 (v0.8): a move needs a gain > 2 x the seed noise and >= 0.05


def noise_threshold(noise):
    """The smallest score gain (total distance) a searched number needs to move: more than twice the seed noise,
    and at least 0.05."""
    return max(NOISE_FACTOR * noise, NOISE_MIN)


def pick_with_noise(search, score_fn, current, threshold):
    """§10.3 noise rule (v0.8): the best value by `pick_closest`, but only if its total distance beats the current
    value's by more than `threshold`; otherwise the current value stays. Returns (chosen, gain of the best value)."""
    best = pick_closest(search, score_fn, current)
    gain = score_fn(search[current])[1] - score_fn(search[best])[1]
    return (best if gain > threshold + 1e-12 else current), gain


def pick_cash(search):
    """Most targets met, then smallest distance, then lowest cash."""
    return min(search, key=lambda cash: (-cash_score(search[cash])[0], cash_score(search[cash])[1], cash))


def ending_met(agg_by_policy):
    return sum(1 for r in ending_rows(agg_by_policy) if r[3])


def tie_break_cash(seen, search):
    """§10.3 tie-break: among the cash values the cycles saw, the one meeting more §9.3 ending targets
    in `search` (the last cash search); if tied, the lower cash."""
    return min(sorted(set(seen)), key=lambda cash: (-ending_met(search[cash]), cash))


def pick_h(search, target=0.45):
    """search: {H: agg_by_policy}. Imperfect careful's book-finish share closest to the target (ties: larger H)."""
    return min(search, key=lambda h: (abs(search[h][MAIN_PLAYER]["book_finished"] - target), -h))


# --- effects analysis -------------------------------------------------------------------------

def top_decile(runs, key="end_value"):
    cut = np.percentile([r[key] for r in runs], 90)
    return [r for r in runs if r[key] >= cut]


def picked_effects(run):
    return sorted({p["pick"] for p in run["picks"] if p["pick"]})


def shares(runs, items_fn):
    counts = Counter(e for r in runs for e in items_fn(r))
    return {e: counts[e] / len(runs) for e in sorted(counts)}


def effects_report(runs, cfg):
    """Per-policy effects numbers. Top-decile shares count only effects picked from offers ("offered
    effects"); shop buys are reported separately, as the share of runs that bought each item."""
    top = top_decile(runs)
    offered, picked, made, skipped = Counter(), Counter(), Counter(), Counter()
    for r in runs:
        for p in r["picks"]:
            offered.update(p["choices"])
            made[p["source"]] += 1
            if p["pick"]:
                picked[p["pick"]] += 1
            else:
                skipped[p["source"]] += 1
    bought = Counter(b["effect"] for r in runs for b in r["shop_buys"])
    sources = Counter()
    for r in runs:
        sources.update(r["offers_by_source"])
    pairs_all, pairs_top = Counter(), Counter()
    for group, counter in ((runs, pairs_all), (top, pairs_top)):
        for r in group:
            counter.update(combinations(sorted(set(r["effects_held"])), 2))
    lift = {pair: (pairs_top[pair] / len(top)) / (pairs_all[pair] / len(runs))
            for pair in pairs_top if pairs_all[pair] / len(runs) >= 0.05}
    synergies = {name: sum(1 for r in runs if all(e in r["effects_held"] for e in s["effects"])) / len(runs)
                 for name, s in cfg["effects"]["synergies"].items()}
    cats = ["efficiency", "throughput", "rate", "stress_relief", "book"]
    return {
        "all_share": shares(runs, lambda r: set(r["effects_held"])),
        "top_share": shares(top, picked_effects),
        "offered": offered, "picked": picked, "bought": bought,
        "buy_rate": {e: bought[e] / len(runs) for e in cfg["effects"]["pool"] if cfg["effects"]["pool"][e].get("shop")},
        "skip_rate": sum(skipped.values()) / max(1, sum(made.values())),
        "skip_by_source": {s: skipped[s] / made[s] for s in made},
        "pick_rate": {e: picked[e] / offered[e] for e in offered},
        "top_pairs": sorted(lift.items(), key=lambda kv: (-kv[1], kv[0]))[:5],
        "sources": {k: v / len(runs) for k, v in sources.items()},
        "held_mean": float(np.mean([r["effects_count"] for r in runs])),
        "pool_exhausted": float(np.mean([r["pool_exhausted"] for r in runs])),
        "synergy_share": synergies,
        "cap_hit_share": {c: sum(1 for r in runs if r["cap_hits"].get(c)) / len(runs) for c in cats},
    }


VALUE_PICKERS = ["imperfect_careful", "careful", "book_heavy", "grinder", "greedy_optimal"]   # careless: random


def effects_summary(matrix_slice, cfg):
    """matrix_slice: {policy: runs}. Cross-policy effect checks for the targets."""
    reports = {p: effects_report(runs, cfg) for p, runs in matrix_slice.items()}
    worst = ("-", "-", 0.0)
    for pol in sorted(p for p in reports if p in VALUE_PICKERS):   # v0.7: value-based policies only
        for e, s in reports[pol]["top_share"].items():
            if s > worst[2]:
                worst = (e, pol, s)
    pool = cfg["effects"]["pool"]
    dead = []
    for e in sorted(pool):
        held_any = any(rep["all_share"].get(e, 0) > 0 for rep in reports.values())
        if not held_any:
            dead.append(e)
        elif not pool[e].get("shop"):
            rates = [reports[p]["pick_rate"].get(e) for p in VALUE_PICKERS if p in reports]
            if rates and all(r is not None and r < 0.10 for r in rates):
                dead.append(e)
    value_based = [p for p in VALUE_PICKERS if p in reports]
    unsold = [e for e in effects_shop(cfg) if max(reports[p]["buy_rate"][e] for p in value_based) < 0.10]
    return {"reports": reports, "worst_top_share": worst, "dead": dead, "unsold_shop": unsold,
            "held_mean": {p: rep["held_mean"] for p, rep in reports.items()},
            "cat_pick": reports[MAIN_PLAYER]["pick_rate"].get("cat_tool", float("nan"))}


def effects_shop(cfg):
    return [e for e, v in cfg["effects"]["pool"].items() if v.get("shop")]


# --- sensitivity ------------------------------------------------------------------------------

SWING_KEYS = ("parents", "best", "good_or_better", "stress_goal_missed")


def swing(base, side):
    return max(abs(metric(side[p], k) - metric(base[p], k)) for p in base for k in SWING_KEYS)


def sensitivity_rank(base, sweep):
    """sweep: {param: {side label: agg_by_policy}}. Rank by the largest change in any policy's
    parents' / best / good-or-better / stress-goal-missed share (percentage points)."""
    rows = [(param, max(swing(base, side) for side in sides.values())) for param, sides in sweep.items()]
    return sorted(rows, key=lambda r: (-r[1], r[0]))


def agg_policies(results_by_policy):
    return {p: aggregate(runs) for p, runs in results_by_policy.items()}


# --- failure and trap analysis (§10.7) ----------------------------------------------------------

def chain_text(chain_key, days):
    cause, lifelines, trigger = chain_key
    parts = [f"first crisis: {cause} (d{days[0]:.0f})"]
    parts += [f"{name} (d{d:.0f})" for name, d in zip(lifelines, days[1:-1])]
    parts.append(f"parents: {trigger} (d{days[-1]:.0f})")
    return " → ".join(parts)


def parents_chains(runs, top=5):
    """The most common causal chains of a policy's parents' runs: [(text, share of parents' runs,
    share of all runs)], with median days for each step."""
    chains = [r["parents_chain"] for r in runs if r.get("parents_chain")]
    groups = defaultdict(list)
    for c in chains:
        key = (c["first_cause"], tuple(n for n, _ in c["lifelines"]), c["trigger"])
        groups[key].append([c["first_crisis_day"] or c["trigger_day"]] + [d for _, d in c["lifelines"]] + [c["trigger_day"]])
    ranked = sorted(groups.items(), key=lambda kv: (-len(kv[1]), kv[0]))[:top]
    return [(chain_text(key, np.median(np.array(days), axis=0)), len(days) / len(chains), len(days) / len(runs))
            for key, days in ranked]


def first_causes(runs):
    """Share of each first-crisis cause among parents' runs."""
    chains = [r["parents_chain"] for r in runs if r.get("parents_chain")]
    counts = Counter(c["first_cause"] for c in chains)
    return {k: v / len(chains) for k, v in counts.most_common()} if chains else {}


def cash_path_after_crisis(runs, days=10):
    """Median cash on each of the first `days` days after a parents' run's first crisis."""
    paths = [r["parents_chain"]["cash_path"][:days] for r in runs if r.get("parents_chain")]
    if not paths:
        return []
    return [float(np.median([p[i] for p in paths if len(p) > i])) for i in range(max(len(p) for p in paths))]


def goals_lost_by_week(runs, weeks=6):
    """{goal: [share of all runs that lost it for good in week w]}."""
    out = {}
    for g in GOALS:
        days = [r["goal_lost"][g] for r in runs if g in r["goal_lost"]]
        out[g] = [sum(1 for d in days if (d - 1) // 7 + 1 == w) / len(runs) for w in range(1, weeks + 1)]
    return out


def hardest_days(runs, top=3):
    """Days on which the most goals are lost for good (goals lost per run on that day)."""
    counts = Counter(d for r in runs for d in r["goal_lost"].values())
    return [(day, n / len(runs)) for day, n in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:top]]


def trap_baseline(runs, state):
    """Entry and natural recovery for one trap state over a policy's runs."""
    entered = [r for r in runs if state in r["trap_entries"]]
    early = [r for r in entered if r["trap_entries"][state][0] < failure.ENTRY_BEFORE]
    good = lambda r: r["tier"] in ("best", "good")  # noqa: E731
    return {
        "entered": len(entered) / len(runs), "entered_early": len(early) / len(runs),
        "entry_day_p50": float(np.median([r["trap_entries"][state][0] for r in entered])) if entered else float("nan"),
        "recovered": float(np.mean([r["trap_entries"][state][1] for r in early])) if early else float("nan"),
        "good_or_better": float(np.mean([good(r) for r in early])) if early else float("nan"),
        "seeds": [r["seed"] for r in early],
    }


def rescue_result(runs, state):
    """Recovery among the re-run seeds that entered the state before the cut-off (with a rescue action that is
    every seed, since the run is unchanged up to the entry; with support or the warning switched off, a seed can
    enter later, earlier or not at all), and their good-or-better share."""
    entered = [r for r in runs if state in r["trap_entries"] and r["trap_entries"][state][0] < failure.ENTRY_BEFORE]
    if not entered:
        return {"recovered": float("nan"), "good_or_better": float("nan"), "n": 0}
    return {"recovered": float(np.mean([r["trap_entries"][state][1] for r in entered])),
            "good_or_better": float(np.mean([r["tier"] in ("best", "good") for r in entered])), "n": len(entered)}


TRAP_LIMIT = 0.20        # §10.7: a trap if fewer than 20% recover even with the best rescue action
MIN_TRAP_RUNS = 20       # states entered early in fewer runs are reported but not judged
