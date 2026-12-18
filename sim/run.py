"""Run the economy simulation (SIM_BASELINE.md §10) and write the report.

    python -m sim.run --verify       # round 8 (v0.9, §10.9): the verification run at the frozen config, short report
    python -m sim.run --report       # rebuild the report from saved results only (verification or full)
    python -m sim.run --all          # round 7's full tuning round: searches, matrix, sensitivity, trap rescues, overlay
    python -m sim.run --recommended  # re-run only the recommended overlay on saved results, then report
    python -m sim.run --all --seeds 200   # quicker, smaller run (not the committed report)
    python -m sim.run --living-costs          # living costs as period purchases vs daily (LIVING_COSTS_CHECK.md)
    python -m sim.run --living-costs-report   # rebuild that check's report from its saved results

Tuning order (§10.3, v0.8):
 0. the noise rule: estimate seed noise as the score difference (total distance) between two independent
    1,000-seed sets at the starting config; a searched stress number moves only if its gain is more than twice
    that noise and at least 0.05 (`analysis.pick_with_noise`);
 1. alternate the stress search and the starting-cash search, at most 3 cycles: one coordinate pass over
    STRESS_SEARCH (§7.6's order, every value inside the guardrails) at the current cash, scored on the §7.6
    targets (v0.8: incl. the support rows, so each point also runs imperfect careful with support off) plus the
    §9.3 ending rows of imperfect careful, ideal careful and book-heavy; then the cash
    search (800-2,400, step 100, §9.3 rows except book-finish). Stop when stable (cash and every stress
    number repeat), when the cash swaps back to a value seen before the cycle's start, or after 3 cycles; in
    the last two cases the tie-break picks, among the cash values seen, the one meeting more §9.3 ending
    targets in the last cash search (tied: the lower);
 2. H for imperfect careful's book target;
 3. the moving-in cost ($650-1,000, step $50) for imperfect careful's 40-60% moving-in target;
 4. re-check starting cash once;
 5. CAT price (imperfect careful picks it 40-60% of the time when offered).
Main runs (v0.8): the matrix, client C's urgent commission always taken, and imperfect careful with the support
events off (the §7.6 support target). Fixed, not searched (v0.8): the conversion threshold (40) and the urgent
commission's words (6,000). The §7.10 variant is retired.
The searches, the CAT check and the sensitivity sweep run the five player policies only;
greedy-optimal (a 12-plan search per seed, ~12x the cost) runs in the main matrix and the
recommended re-run. The failure analysis (§10.7) re-runs, for each player policy and trap state,
the seeds that entered the state before day 36, once per rescue action, and once each with the support
events and the early warning switched off.
"""
import argparse
import pickle
import time

from sim.src import analysis, experiments, failure
from sim.src.config import ROOT, deep_merge, get_path, load_economy, load_policies, load_yaml, with_overrides
from sim.src.policies import RescuePolicy

REPORTS = ROOT / "sim" / "reports"
RAW = REPORTS / "raw"
RECOMMENDED_PATH = ROOT / "data" / "economy.recommended.yaml"

STRESS_SEEDS = 1000          # seeds per point of the stress search (v0.8: 1,000, the size the noise rule is estimated at)
NOISE_SEEDS = 1000           # §10.3 (v0.8): two independent sets of this many seeds estimate the seed noise
MAX_CYCLES = 3               # §10.3: at most 3 stress/cash cycles
RESCUE_SEEDS = 1000          # at most this many entering seeds per (policy, trap state) in the rescue tests
# (dotted path, spec value, candidate values), in §7.6's suggested order (v0.8): her crunch load and the week-5
# event sizes; the busy-day threshold; conversion rate and daily cap (the threshold is fixed); sleep recovery shares
# and the exhausted-sleep bonus; L load and relief sizes; the support-event sizes; the strain on her and the
# creature. v0.8: the search starts from round 6's tuned values in economy.yaml (inside the guardrails), except the
# numbers v0.8 fixes or resets. Guardrails (§10.3): every value within 1/2x-2x its spec value, or inside the listed
# range (GUARDRAIL_RANGES); reliefs never 0 (checked by `guardrail_violations`, tested).
STRESS_SEARCH = [   # v0.8 spec values (§7, §3.8-3.10, §7.9)
    ("stress.long.her_crunch_day", 3, [2, 2.5, 3]),
    ("week5.illness.extra_care_hours", 2, [1.0, 1.5, 2.0, 2.5, 3.0]),
    ("week5.illness.broken_night_hours", 2, [1, 2, 3, 4]),
    ("stress.short.busy_day_threshold", 13, [11, 12, 13, 14, 15]),
    ("stress.short.busy_day_hour", 1, [0.5, 1, 1.5, 2]),
    ("stress.conversion.share", 0.35, [0.2, 0.25, 0.35, 0.5, 0.7]),
    ("stress.conversion.daily_cap", 3, [1.5, 2, 3, 4, 6]),
    ("stress.short.sleep_recovery_full", 0.30, [0.15, 0.2, 0.3, 0.4, 0.5]),
    ("stress.short.sleep_recovery_short", 0.15, [0.1, 0.15, 0.2, 0.25, 0.3]),
    ("stress.short.exhausted_sleep_extra", 0.15, [0.075, 0.1, 0.15, 0.2, 0.3]),
    ("stress.long.runway_low", 2, [1, 1.5, 2, 3, 4]),
    ("stress.long.runway_very_low", 2, [1, 2, 3, 4]),
    ("stress.long.rent_due", 2, [1, 2, 3, 4]),
    ("stress.long.payment_arrives", -1, [-0.5, -0.75, -1, -1.5, -2]),
    ("stress.long.book_milestone", -8, [-4, -6, -8, -12, -16]),
    ("stress.long.good_day", -6, [-3, -4.5, -6, -9, -12]),
    ("stress.long.her_good_week", -1.5, [-0.75, -1, -1.5, -2, -3]),
    ("stress.long.calm_day", -1, [-0.5, -1, -1.5, -2]),
    ("stress.long.relief_evening", -3, [-1.5, -3, -4.5, -6]),
    ("stress.floor.drift_per_day", 1, [0.5, 1, 1.5, 2]),
    ("support.she_notices.long_relief", 12, [6, 9, 12, 18, 24]),
    ("support.she_notices.short_relief", 10, [5, 10, 15, 20]),
    ("support.creature_comforts.long_relief", 8, [4, 6, 8, 12, 16]),
    ("support.creature_comforts.short_relief", 5, [2.5, 5, 7.5, 10]),
    ("strain.tiers.0.tense_chance", 0.25, [0.15, 0.25, 0.35, 0.5]),
    ("strain.tiers.1.tense_chance", 0.40, [0.25, 0.4, 0.55, 0.7]),
    ("strain.tiers.0.pet_extra_hours", 0.25, [0.125, 0.25, 0.5]),
    ("strain.tiers.1.pet_extra_hours", 0.5, [0.25, 0.5, 0.75, 1.0]),
]
GUARDRAIL_RANGES = {"stress.long.her_crunch_day": (2, 3), "week5.illness.extra_care_hours": (1, 3),
                    "week5.illness.broken_night_hours": (1, 4), "stress.floor.drift_per_day": (0.5, 2)}
FIXED = {"stress.conversion.threshold": 40, "week5.urgent_commission.words": 6000}   # v0.8: fixed, not searched
RELIEF_PATHS = {"stress.long.payment_arrives", "stress.long.book_milestone", "stress.long.her_good_week", "stress.long.good_day",
                "stress.long.calm_day", "stress.long.relief_evening", "support.she_notices.long_relief",
                "support.she_notices.short_relief", "support.creature_comforts.long_relief",
                "support.creature_comforts.short_relief", "stress.short.exhausted_sleep_extra"}


def guardrail_violations(search=None):
    """[(path, value)] outside the §10.3 guardrails: 1/2x-2x the spec value (or the listed event-size range),
    or a relief at 0."""
    bad = []
    for path, spec, values in search or STRESS_SEARCH:
        lo, hi = GUARDRAIL_RANGES.get(path, sorted((spec / 2, spec * 2)))
        bad += [(path, v) for v in values if not lo - 1e-9 <= v <= hi + 1e-9 or (path in RELIEF_PATHS and v == 0)]
    return bad

CASH_VALUES = list(range(800, 2401, 100))
H_VALUES = [50 + 2.5 * i for i in range(13)]          # 50 ... 80 hours
CAT_PRICES = list(range(30, 101, 5))
CAT_TARGET = (0.40, 0.60)
MOVING_COSTS = list(range(650, 1001, 50))   # §10.3 step 3 (v0.7)
MOVING_TARGET = (0.40, 0.60)

PLUS_MINUS = (("-25%", 0.75), ("+25%", 1.25))
SUSTAINED = (("2 days", 2 / 3), ("4 days", 4 / 3))
SUPPORT_SIZES = ["support.she_notices.long_relief", "support.she_notices.short_relief",
                 "support.creature_comforts.long_relief", "support.creature_comforts.short_relief"]
SENSITIVITY = {   # label: (dotted config paths scaled together, sides); a side's value may be {path: value} instead of a factor
    # new in v0.7: the floor values, the drift, the day-21 relief (the conversion rows are below, around 40 / 0.35)
    "L floor: everyday (25)": ([], (("20", {"stress.floor.everyday": 20}), ("30", {"stress.floor.everyday": 30}))),
    "L floor: event (15)": ([], (("10", {"stress.floor.event": 10}), ("20", {"stress.floor.event": 20}))),
    "L floor: everyday from day 36 (10)": ([], (("5", {"stress.floor.late_everyday": 5}),
                                                ("15", {"stress.floor.late_everyday": 15}))),
    "L floor: drift rate": (["stress.floor.drift_per_day"], PLUS_MINUS),
    "day-21 good-day relief": (["stress.long.good_day"], PLUS_MINUS),
    # from v0.6
    "support: relief sizes": (SUPPORT_SIZES, PLUS_MINUS),
    "support: triggers (L 40, T 70)": (["support.trigger_long", "support.trigger_total"], PLUS_MINUS),
    "support: earned conditions": ([], (("stricter (3 weeks, 5 days, <= 1 deficit)",
                                         {"support.she_notices.no_missed_weeks": 3, "support.she_notices.no_tense_days": 5,
                                          "support.creature_comforts.max_deficit_days": 1}),
                                        ("looser (1 week, 1 day, <= 4 deficits)",
                                         {"support.she_notices.no_missed_weeks": 1, "support.she_notices.no_tense_days": 1,
                                          "support.creature_comforts.max_deficit_days": 4}))),
    "early warning": ([], (("off", {"early_warning.enabled": False}), ("rise >= 6 over 5 days", {"early_warning.rise": 6}))),
    "exhausted-sleep bonus": (["stress.short.exhausted_sleep_extra"], PLUS_MINUS),
    "moving-in cost": (["moving_in.cost"], PLUS_MINUS),
    "relief-evening size": (["stress.long.relief_evening"], PLUS_MINUS),
    # from v0.5
    "week 5: commission words": (["week5.urgent_commission.words"], PLUS_MINUS),
    "week 5: illness care hours": (["week5.illness.extra_care_hours"], PLUS_MINUS),
    "week 5: broken-night hours": (["week5.illness.broken_night_hours"], PLUS_MINUS),
    "busy-day threshold": (["stress.short.busy_day_threshold"], PLUS_MINUS),
    "conversion daily cap": (["stress.conversion.daily_cap"], PLUS_MINUS),
    "tense-evening chances": (["strain.tiers.0.tense_chance", "strain.tiers.1.tense_chance"], PLUS_MINUS),
    "unsettled-creature care": (["strain.tiers.0.pet_extra_hours", "strain.tiers.1.pet_extra_hours"], PLUS_MINUS),
    # kept from v0.4
    "S sleep-recovery shares": (["stress.short.sleep_recovery_full", "stress.short.sleep_recovery_short"], PLUS_MINUS),
    "conversion threshold": (["stress.conversion.threshold"], PLUS_MINUS),
    "conversion rate": (["stress.conversion.share"], PLUS_MINUS),
    "sustained-S days": (["stress.conversion.sustained_days"], SUSTAINED),
    "L load: runway": (["stress.long.runway_low", "stress.long.runway_very_low"], PLUS_MINUS),
    "L load: rent": (["stress.long.rent_due"], PLUS_MINUS),
    "L load: her crunch": (["stress.long.her_crunch_day"], PLUS_MINUS),
    "L load: loan": (["stress.long.loan_open"], PLUS_MINUS),
    "L relief: payment": (["stress.long.payment_arrives"], PLUS_MINUS),
    "L relief: book milestone": (["stress.long.book_milestone"], PLUS_MINUS),
    "L relief: good week": (["stress.long.her_good_week"], PLUS_MINUS),
    "finance-good bar": (["endings.finance_good_min_value"], PLUS_MINUS),
    "loan cap": (["lifelines.borrow_max"], PLUS_MINUS),
    "skip reward": (["effects.skip_long_relief"], PLUS_MINUS),
    # kept from round 2 (via v0.4)
    "starting cash": (["start.cash"], PLUS_MINUS),
    "rent": (["costs.rent"], PLUS_MINUS),
    "random offer rate": (["offers.per_weekday_mean"], PLUS_MINUS),
    "regular-client job rate": (["regular_clients.prob_scale"], PLUS_MINUS),
    "regular-client rate bonus": (["regular_clients.rate_bonus_scale"], PLUS_MINUS),
    "regular-client payment days": (["regular_clients.pay_days_scale"], PLUS_MINUS),
    "PE share": (["offers.pe_share_start", "offers.pe_share_end"], PLUS_MINUS),
    "payment delays (client types)": ([f"clients.{c}.{k}" for c in ("direct", "standard_agency", "slow_agency")
                                       for k in ("pay_days_min", "pay_days_max")], PLUS_MINUS),
    "late-payment share": (["clients.late_share"], PLUS_MINUS),
    "story job size": (["story_job.words"], PLUS_MINUS),
    "effect sizes": (["effects.size_scale"], PLUS_MINUS),
    "book remaining hours H": (["book.remaining_hours"], PLUS_MINUS),
    "leisure cap": (["day.leisure_hours_cap"], PLUS_MINUS),
    "loan repayment window": (["lifelines.loan_repay_days"], (("5 days", 5 / 7), ("9 days", 9 / 7))),
    "parents'-ending cash floor": (["lifelines.parents_floor"], PLUS_MINUS),
    "transformation-bill odds": (["costs.transformation_odds_scale"], PLUS_MINUS),
}
REFERENCE_ROWS = {"NET factor (fixed; reference only)": (["work.net_factor"], PLUS_MINUS)}


def log(msg, t0):
    print(f"[{time.time() - t0:6.0f}s] {msg}", flush=True)


SUPPORT_OFF_OVERRIDES = {"support.enabled": False}
STRESS_NAMES = experiments.STRESS_POLICIES + [analysis.SUPPORT_OFF]   # v0.8: the support-off row is a §7.6 target


def run_named(cfg, pcfg, name, seeds, keep=False):
    """One policy's runs; `analysis.SUPPORT_OFF` = imperfect careful with the support events switched off."""
    if name == analysis.SUPPORT_OFF:
        return experiments.run_batch(with_overrides(cfg, SUPPORT_OFF_OVERRIDES), pcfg, analysis.MAIN_PLAYER, seeds, keep=keep)
    return experiments.run_batch(cfg, pcfg, name, seeds, keep=keep)


def by_policy(cfg, pcfg, seeds, names=experiments.PLAYER_POLICIES):
    return {p: run_named(cfg, pcfg, p, seeds) for p in names}


def main_variant(cfg):
    """The variant the targets are checked on: with effects, story job declinable."""
    return experiments.variant_cfg(cfg, True, False)


def agg_at(cfg, pcfg, seeds, overrides, names=experiments.PLAYER_POLICIES):
    return analysis.agg_policies(by_policy(main_variant(with_overrides(cfg, overrides)), pcfg, seeds, names))


def estimate_noise(cfg, pcfg, t0):
    """§10.3 noise rule (v0.8): the stress-search score (total distance) on two independent NOISE_SEEDS-seed sets
    at the starting config. Returns {"distance_a", "distance_b", "noise", "threshold"}."""
    sets = (range(NOISE_SEEDS), range(NOISE_SEEDS, 2 * NOISE_SEEDS))
    a, b = (analysis.stress_score(agg_at(cfg, pcfg, s, {}, STRESS_NAMES))[1] for s in sets)
    noise = abs(a - b)
    log(f"noise estimate: {a:.4f} vs {b:.4f}, noise {noise:.4f}", t0)
    return {"distance_a": a, "distance_b": b, "noise": noise, "threshold": analysis.noise_threshold(noise)}


def stress_pass(cfg, pcfg, seeds, t0, cycle, threshold):
    """One coordinate pass over STRESS_SEARCH at the config's current cash, scored on the §7.6 targets and
    the ending rows (analysis.stress_search_rows). v0.8: a number moves only if its best value's gain beats
    `threshold` (the noise rule). Returns (cfg, [{"pass", "path", "points": {value: agg}, "chosen", "was",
    "best", "gain"}])."""
    steps = []
    for path, _, values in STRESS_SEARCH:
        current = get_path(cfg, path)
        points = {v: agg_at(cfg, pcfg, seeds, {path: v}, STRESS_NAMES) for v in sorted(set(values) | {current})}
        best = analysis.pick_closest(points, analysis.stress_score, prefer=current)
        chosen, gain = analysis.pick_with_noise(points, analysis.stress_score, current, threshold)
        cfg = with_overrides(cfg, {path: chosen})
        steps.append({"pass": cycle, "path": path, "points": points, "chosen": chosen, "was": current,
                      "best": best, "gain": gain})
    log(f"stress search, cycle {cycle}", t0)
    return cfg, steps


def cash_search(cfg, pcfg, seeds, t0, label):
    out = {}
    for cash in CASH_VALUES:
        out[cash] = agg_at(cfg, pcfg, seeds, {"start.cash": cash})
    log(f"cash search ({label})", t0)
    return out


def h_search(cfg, pcfg, seeds, t0):
    out = {h: agg_at(cfg, pcfg, seeds, {"book.remaining_hours": h}) for h in H_VALUES}
    log("H search", t0)
    return out


def cat_search(cfg, pcfg, seeds, t0):
    """Imperfect careful's CAT-tool pick rate at each price. Returns ({price: rate}, chosen price)."""
    rates = {}
    for price in CAT_PRICES:
        runs = experiments.run_batch(main_variant(with_overrides(cfg, {"effects.pool.cat_tool.price_per_week": price})),
                                     pcfg, analysis.MAIN_PLAYER, seeds, keep=True)
        rates[price] = analysis.effects_report(runs, cfg)["pick_rate"].get("cat_tool", float("nan"))
    current = cfg["effects"]["pool"]["cat_tool"]["price_per_week"]
    lo, hi = CAT_TARGET
    chosen = current if lo <= rates[current] <= hi else min(rates, key=lambda p: (abs(rates[p] - (lo + hi) / 2), p))
    log("CAT price check", t0)
    return rates, chosen


def moving_search(cfg, pcfg, seeds, t0):
    """§10.3 step 3 (v0.7): imperfect careful's moving-in share of its good-or-better runs at each cost. Keeps the
    current cost if it meets the 40-60% target, else the cost closest to 50% (ties: the higher cost). Returns
    ({cost: agg_by_policy}, chosen cost)."""
    search = {c: agg_at(cfg, pcfg, seeds, {"moving_in.cost": c}) for c in MOVING_COSTS}
    share = {c: a[analysis.MAIN_PLAYER]["moved_in_of_good"] for c, a in search.items()}
    current = get_path(cfg, "moving_in.cost")
    lo, hi = MOVING_TARGET
    if current in share and lo - 1e-9 <= share[current] <= hi + 1e-9:
        chosen = current
    else:
        chosen = min(share, key=lambda c: (abs(share[c] - (lo + hi) / 2), -c))
    log("moving-in cost search", t0)
    return search, chosen


def scaled(cfg, paths, factor):
    """paths scaled by `factor`, or (factor a dict) those {path: value} overrides."""
    if isinstance(factor, dict):
        return with_overrides(cfg, factor)
    return with_overrides(cfg, {p: get_path(cfg, p) * factor for p in paths})


def sensitivity(cfg, pcfg, seeds, t0, rows):
    out = {}
    for label, (paths, sides) in rows.items():
        out[label] = {side: analysis.agg_policies(by_policy(main_variant(scaled(cfg, paths, f)), pcfg, seeds))
                      for side, f in sides}
        log(f"sensitivity: {label}", t0)
    return out


def alternate(cfg, pcfg, seeds, t0):
    """§10.3 step 1: stress pass -> cash search, repeated until stable (the cash choice and every stress number
    repeat), or a cycle swaps back to a cash value seen before its own starting cash (A -> B -> A), or MAX_CYCLES
    pass. In the last two cases the tie-break picks the cash among the values seen (more §9.3 ending targets in
    the last cash search; tied: the lower). Returns (cfg, cycles, info) with "stable", "stop" ("stable" /
    "repeat" / "max_cycles"), "seen" (the starting cash, then each cycle's choice) and "tie_break" (the cash used)."""
    stress_seeds = range(min(STRESS_SEEDS, len(seeds)))
    noise = estimate_noise(cfg, pcfg, t0)
    seen = [get_path(cfg, "start.cash")]
    cycles, stop = [], "max_cycles"
    for n in range(1, MAX_CYCLES + 1):
        cash_before = get_path(cfg, "start.cash")
        cfg, steps = stress_pass(cfg, pcfg, stress_seeds, t0, n, noise["threshold"])
        search = cash_search(cfg, pcfg, seeds, t0, f"cycle {n}")
        cash = analysis.pick_cash(search)
        cfg = with_overrides(cfg, {"start.cash": cash})
        moved = [st["path"] for st in steps if st["chosen"] != st["was"]]
        cycles.append({"cycle": n, "steps": steps, "cash_search": search, "cash": cash, "cash_before": cash_before,
                       "moved": moved})
        stable = not moved and cash == cash_before
        swapped = cash in seen[:-1]        # back to a value from before this cycle's start (A -> B -> A)
        seen.append(cash)
        if stable or swapped:
            stop = "stable" if stable else "repeat"
            break
    last = cycles[-1]
    chosen = cash if stop == "stable" else analysis.tie_break_cash(seen, last["cash_search"])
    cfg = with_overrides(cfg, {"start.cash": chosen})
    return cfg, cycles, {"stable": stop == "stable", "stop": stop, "seen": seen, "tie_break": chosen, "noise": noise}


def tune(base_cfg, pcfg, seeds, t0):
    """§10.3 tuning order: stress <-> starting cash until stable -> H -> moving-in cost -> starting cash again ->
    CAT price."""
    cfg, cycles, alt = alternate(base_cfg, pcfg, seeds, t0)
    cash1 = get_path(cfg, "start.cash")
    hsearch = h_search(cfg, pcfg, seeds, t0)
    h = analysis.pick_h(hsearch)
    cfg = with_overrides(cfg, {"book.remaining_hours": h})
    msearch, mcost = moving_search(cfg, pcfg, seeds, t0)
    cfg = with_overrides(cfg, {"moving_in.cost": mcost})
    search2 = cash_search(cfg, pcfg, seeds, t0, "re-check")
    cash2 = analysis.pick_cash(search2)
    cfg = with_overrides(cfg, {"start.cash": cash2})
    cat_rates, cat_price = cat_search(cfg, pcfg, seeds, t0)
    cfg = with_overrides(cfg, {"effects.pool.cat_tool.price_per_week": cat_price})
    return cfg, {"cycles": cycles, "stable": alt["stable"], "alternation": alt, "cash_1": cash1, "h_search": hsearch,
                 "h": h, "moving_search": msearch, "moving_cost": mcost, "cash_search_2": search2, "cash_2": cash2,
                 "cat_rates": cat_rates, "cat_price": cat_price}


def simulate(n_seeds):
    t0 = time.time()
    base_cfg, pcfg = load_economy(), load_policies()
    seeds = range(n_seeds)
    cfg, tuning = tune(base_cfg, pcfg, seeds, t0)
    matrix = experiments.run_matrix(cfg, pcfg, seeds)
    urgent = experiments.run_urgent_forced(cfg, pcfg, seeds)
    support_off = run_named(main_variant(cfg), pcfg, analysis.SUPPORT_OFF, seeds, keep=True)
    log("main matrix", t0)
    traps = trap_analysis(cfg, pcfg, matrix, t0)
    sens = sensitivity(cfg, pcfg, seeds, t0, SENSITIVITY)
    ref = sensitivity(cfg, pcfg, seeds, t0, REFERENCE_ROWS)
    results = {"seeds": n_seeds, "config": cfg, "config_file": base_cfg, "tuning": tuning, "matrix": matrix,
               "urgent_forced": urgent, "support_off": support_off, "traps": traps, "sensitivity": sens,
               "reference_rows": ref}
    add_recommended(results, pcfg, t0)
    save(results)
    return results


SWITCHED_OFF = {"support_off": SUPPORT_OFF_OVERRIDES, "warning_off": {"early_warning.enabled": False}}


def trap_analysis(cfg, pcfg, matrix, t0, policies=experiments.TRAP_POLICIES):
    """§10.7 step 3: per player policy (default: all but greedy-optimal) and trap state, natural recovery on the main runs, then the same
    seeds (those entering before day 36, at most RESCUE_SEEDS) re-run once per rescue action, and once each
    with the support events and the early warning switched off (v0.6)."""
    out = {}
    for pol in policies:
        runs = matrix[(pol, True, False)]
        for state in failure.TRAP_STATES:
            base = analysis.trap_baseline(runs, state)
            seeds = base.pop("seeds")[:RESCUE_SEEDS]
            rescue, off = {}, {}
            if len(seeds) >= analysis.MIN_TRAP_RUNS:
                chosen = set(seeds)
                same = analysis.trap_baseline([r for r in runs if r["seed"] in chosen], state)
                base.update({"recovered": same["recovered"], "good_or_better": same["good_or_better"]})
                for action in RescuePolicy.ACTIONS:
                    rr = experiments.run_batch(main_variant(cfg), pcfg, pol, seeds, keep=False,
                                               rescue=(state, action, failure.ENTRY_BEFORE))
                    rescue[action] = analysis.rescue_result(rr, state)
                for name, overrides in SWITCHED_OFF.items():
                    rr = experiments.run_batch(main_variant(with_overrides(cfg, overrides)), pcfg, pol, seeds, keep=False)
                    off[name] = analysis.rescue_result(rr, state)
            out[(pol, state)] = {"base": base, "rescue": rescue, "off": off, "n": len(seeds)}
        log(f"trap rescues: {pol}", t0)
    return out


def verify(n_seeds):
    """§10.9 (v0.9): round 8, the verification run. No searches: data/economy.yaml as it stands (the frozen round-7
    values plus the v0.9 changes). Runs the matrix (six policies x {effects, none} x {story declinable, always
    taken}), client C's urgent commission always taken, imperfect careful with support off, and the trap analysis
    for imperfect careful only. No sensitivity sweep, no overlay."""
    t0 = time.time()
    cfg, pcfg = load_economy(), load_policies()
    seeds = range(n_seeds)
    matrix = experiments.run_matrix(cfg, pcfg, seeds)
    log("main matrix", t0)
    urgent = experiments.run_urgent_forced(cfg, pcfg, seeds)
    support_off = run_named(main_variant(cfg), pcfg, analysis.SUPPORT_OFF, seeds, keep=True)
    log("urgent commission forced, support off", t0)
    traps = trap_analysis(cfg, pcfg, matrix, t0, policies=[analysis.MAIN_PLAYER])
    results = {"verification": True, "round": 8, "seeds": n_seeds, "config": cfg, "config_file": cfg,
               "matrix": matrix, "urgent_forced": urgent, "support_off": support_off, "traps": traps}
    save(results)
    return results


def add_recommended(results, pcfg, t0):
    results.pop("recommended", None)
    if not RECOMMENDED_PATH.exists():
        return
    rec = load_yaml(RECOMMENDED_PATH)
    rec_cfg = deep_merge(results["config"], rec.get("changes", {}))
    seeds = range(results["seeds"])
    results["recommended"] = {"overlay": rec, "config": rec_cfg,
                              "matrix": experiments.run_matrix(rec_cfg, pcfg, seeds),
                              # the §10.5 urgent trade-off rows read imperfect careful only
                              "urgent_forced": experiments.run_urgent_forced(rec_cfg, pcfg, seeds, ["imperfect_careful"]),
                              "support_off": run_named(main_variant(rec_cfg), pcfg, analysis.SUPPORT_OFF, seeds, keep=True)}
    log("recommended matrix", t0)


def save(results):
    RAW.mkdir(parents=True, exist_ok=True)
    with open(RAW / "results.pkl", "wb") as f:
        pickle.dump(results, f)


def load():
    with open(RAW / "results.pkl", "rb") as f:
        return pickle.load(f)


LIVING_RAW = RAW / "living_costs.pkl"
LIVING_COMMENTARY = REPORTS / "commentary_living_costs.yaml"


def living_costs(rebuild_only, n_seeds):
    """The living-cost schedule check (sim/src/living_check.py): the five player policies, main variant, daily vs
    each schedule variant at the frozen config. Writes its own report; doesn't touch results.pkl or SIM_REPORT.md."""
    from sim.src import living_check
    if rebuild_only:
        with open(LIVING_RAW, "rb") as f:
            results = pickle.load(f)
    else:
        t0 = time.time()
        results = living_check.run_all(load_economy(), load_policies(), n_seeds, log=lambda m: log(m, t0))
        RAW.mkdir(parents=True, exist_ok=True)
        with open(LIVING_RAW, "wb") as f:
            pickle.dump(results, f)
    living_check.write(results, REPORTS, LIVING_COMMENTARY)
    print(f"wrote {REPORTS / 'LIVING_COSTS_CHECK.md'}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--living-costs", action="store_true", help="living costs as period purchases vs daily")
    ap.add_argument("--living-costs-report", action="store_true", help="rebuild the living-cost check's report")
    ap.add_argument("--verify", action="store_true", help="round 8 (§10.9): verification run, no searches")
    ap.add_argument("--all", action="store_true", help="run everything and write the report")
    ap.add_argument("--report", action="store_true", help="rebuild the report from saved results")
    ap.add_argument("--recommended", action="store_true", help="re-run the recommended overlay on saved results")
    ap.add_argument("--seeds", type=int, default=2000)
    args = ap.parse_args()
    if args.living_costs or args.living_costs_report:
        return living_costs(args.living_costs_report, args.seeds)
    if args.verify:
        results = verify(args.seeds)
    elif args.all:
        results = simulate(args.seeds)
    else:
        results = load()
        if args.recommended:
            add_recommended(results, load_policies(), time.time())
            save(results)
    from sim.src import report, verify_report
    (verify_report if results.get("verification") else report).write(results, REPORTS)
    print(f"wrote {REPORTS / 'SIM_REPORT.md'}")


if __name__ == "__main__":
    main()
