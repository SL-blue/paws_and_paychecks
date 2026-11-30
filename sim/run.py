"""Run the economy simulation (SIM_BASELINE.md §10, v0.7) and write the report.

    python -m sim.run --all          # everything: searches, matrix, sensitivity, trap rescues, recommended overlay, report
    python -m sim.run --report       # rebuild the report from saved results only
    python -m sim.run --recommended  # re-run only the recommended overlay on saved results, then report
    python -m sim.run --all --seeds 200   # quicker, smaller run (not the committed report)

Tuning order (§10.3, v0.7):
 1. alternate the stress search and the starting-cash search, at most 3 cycles: one coordinate pass over
    STRESS_SEARCH (§7.6's order, every value inside the guardrails) at the current cash, scored on the §7.6
    targets plus the §9.3 ending rows of imperfect careful, ideal careful and book-heavy; then the cash
    search (800-2,400, step 100, §9.3 rows except book-finish). Stop when stable (cash and every stress
    number repeat), when the cash swaps back to a value seen before the cycle's start, or after 3 cycles; in
    the last two cases the tie-break picks, among the cash values seen, the one meeting more §9.3 ending
    targets in the last cash search (tied: the lower);
 2. H for imperfect careful's book target;
 3. the moving-in cost ($650-1,000, step $50) for imperfect careful's 40-60% moving-in target;
 4. re-check starting cash once;
 5. CAT price (imperfect careful picks it 40-60% of the time when offered).
After the main matrix: the §7.10 variant ("her only", "both required", "her only" with the period off, plus the
period's levers) at the tuned config, player policies only.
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

STRESS_SEEDS = 600           # seeds per point of the stress search
MAX_CYCLES = 3               # §10.3: at most 3 stress/cash cycles
RESCUE_SEEDS = 1000          # at most this many entering seeds per (policy, trap state) in the rescue tests
# (dotted path, spec value, candidate values), in §7.6's suggested order: week-5 event sizes; the busy-day
# threshold; conversion threshold, rate and daily cap; sleep recovery shares and the exhausted-sleep bonus; L
# load and relief sizes; the support-event sizes; the strain on her and the creature. The search starts from the
# spec values (§7.1). Guardrails (§10.3): every value within 1/2x-2x its spec value, or inside the listed range for
# the week-5 event sizes (GUARDRAIL_RANGES); reliefs never 0 (checked by `guardrail_violations`, tested).
STRESS_SEARCH = [   # v0.7 spec values (§7, §3.8-3.10, §7.9)
    ("week5.urgent_commission.words", 4000, [3000, 4000, 5000, 6000]),
    ("week5.illness.extra_care_hours", 2, [1.0, 1.5, 2.0, 2.5, 3.0]),
    ("week5.illness.broken_night_hours", 2, [1, 2, 3, 4]),
    ("stress.short.busy_day_threshold", 13, [11, 12, 13, 14, 15]),
    ("stress.short.busy_day_hour", 1, [0.5, 1, 1.5, 2]),
    ("stress.conversion.threshold", 40, [30, 35, 40, 45, 50, 60]),
    ("stress.conversion.share", 0.35, [0.2, 0.25, 0.35, 0.5, 0.7]),
    ("stress.conversion.daily_cap", 3, [1.5, 2, 3, 4, 6]),
    ("stress.short.sleep_recovery_full", 0.30, [0.15, 0.2, 0.3, 0.4, 0.5]),
    ("stress.short.sleep_recovery_short", 0.15, [0.1, 0.15, 0.2, 0.25, 0.3]),
    ("stress.short.exhausted_sleep_extra", 0.15, [0.075, 0.1, 0.15, 0.2, 0.3]),
    ("stress.long.runway_low", 2, [1, 1.5, 2, 3, 4]),
    ("stress.long.runway_very_low", 2, [1, 2, 3, 4]),
    ("stress.long.rent_due", 2, [1, 2, 3, 4]),
    ("stress.long.her_crunch_day", 2, [1, 1.5, 2, 3, 4]),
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
GUARDRAIL_RANGES = {"week5.urgent_commission.words": (3000, 6000), "week5.illness.extra_care_hours": (1, 3),
                    "week5.illness.broken_night_hours": (1, 4), "stress.floor.drift_per_day": (0.5, 2)}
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

# §7.10 variant (v0.7): (label, overrides on the tuned config). The first three are the spec's comparison runs; the
# rest are the period's levers (§7.10 "Tuning levers"), each on top of "her only".
VARIANT_BASE = {"experiment.enabled": True}
VARIANTS_7_10 = {
    "her_only": {},
    "both_required": {"experiment.period.mode": "both_required"},
    "period_off": {"experiment.period_enabled": False},
    "lever: length 2 days": {"experiment.period.days": 2, "experiment.period.days_with_creature": 2},
    "lever: no illness suspension": {"experiment.period.suspends": ["efficiency", "strain", "support"]},
    "lever: no illness or support suspension": {"experiment.period.suspends": ["efficiency", "strain"]},
    "lever: week 4 needs 1 evening": {"experiment.period.crunch_evenings": 1},
}
KEEP_VARIANTS = ("her_only", "both_required", "period_off")   # full runs kept (tables); levers: aggregates only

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
    "early warning": ([], (("off", {"early_warning.enabled": False}), ("at L > 30", {"early_warning.long_above": 30}))),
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


def by_policy(cfg, pcfg, seeds, names=experiments.PLAYER_POLICIES):
    return {p: experiments.run_batch(cfg, pcfg, p, seeds, keep=False) for p in names}


def main_variant(cfg):
    """The variant the targets are checked on: with effects, story job declinable."""
    return experiments.variant_cfg(cfg, True, False)


def agg_at(cfg, pcfg, seeds, overrides, names=experiments.PLAYER_POLICIES):
    return analysis.agg_policies(by_policy(main_variant(with_overrides(cfg, overrides)), pcfg, seeds, names))


def stress_pass(cfg, pcfg, seeds, t0, cycle):
    """One coordinate pass over STRESS_SEARCH at the config's current cash, scored on the §7.6 targets and
    the ending rows (analysis.stress_search_rows). Returns (cfg, [{"pass", "path", "points": {value: agg},
    "chosen", "was"}])."""
    names = experiments.STRESS_POLICIES
    steps = []
    for path, _, values in STRESS_SEARCH:
        current = get_path(cfg, path)
        points = {v: agg_at(cfg, pcfg, seeds, {path: v}, names) for v in sorted(set(values) | {current})}
        chosen = analysis.pick_closest(points, analysis.stress_score, prefer=current)
        cfg = with_overrides(cfg, {path: chosen})
        steps.append({"pass": cycle, "path": path, "points": points, "chosen": chosen, "was": current})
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


def run_variants_7_10(cfg, pcfg, seeds, t0):
    """§7.10: the variant at the tuned config, main variant (effects, story declinable), the five player policies.
    {label: {"runs": {policy: runs} (KEEP_VARIANTS only), "agg": {policy: agg}}}."""
    out = {}
    for label, overrides in VARIANTS_7_10.items():
        vcfg = main_variant(with_overrides(cfg, dict(VARIANT_BASE, **overrides)))
        keep = label in KEEP_VARIANTS
        runs = {p: experiments.run_batch(vcfg, pcfg, p, seeds, keep=keep) for p in experiments.PLAYER_POLICIES}
        out[label] = {"runs": runs if keep else None, "agg": analysis.agg_policies(runs), "overrides": overrides}
        log(f"§7.10 variant: {label}", t0)
    return out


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
    seen = [get_path(cfg, "start.cash")]
    cycles, stop = [], "max_cycles"
    for n in range(1, MAX_CYCLES + 1):
        cash_before = get_path(cfg, "start.cash")
        cfg, steps = stress_pass(cfg, pcfg, stress_seeds, t0, n)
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
    return cfg, cycles, {"stable": stop == "stable", "stop": stop, "seen": seen, "tie_break": chosen}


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
    log("main matrix", t0)
    variants = run_variants_7_10(cfg, pcfg, seeds, t0)
    traps = trap_analysis(cfg, pcfg, matrix, t0)
    sens = sensitivity(cfg, pcfg, seeds, t0, SENSITIVITY)
    ref = sensitivity(cfg, pcfg, seeds, t0, REFERENCE_ROWS)
    results = {"seeds": n_seeds, "config": cfg, "config_file": base_cfg, "tuning": tuning, "matrix": matrix,
               "urgent_forced": urgent, "variants_7_10": variants, "traps": traps, "sensitivity": sens,
               "reference_rows": ref}
    add_recommended(results, pcfg, t0)
    save(results)
    return results


SWITCHED_OFF = {"support_off": {"support.enabled": False}, "warning_off": {"early_warning.enabled": False}}


def trap_analysis(cfg, pcfg, matrix, t0):
    """§10.7 step 3: per player policy and trap state, natural recovery on the main runs, then the same
    seeds (those entering before day 36, at most RESCUE_SEEDS) re-run once per rescue action, and once each
    with the support events and the early warning switched off (v0.6)."""
    out = {}
    for pol in experiments.TRAP_POLICIES:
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
                              "urgent_forced": experiments.run_urgent_forced(rec_cfg, pcfg, seeds, ["imperfect_careful"])}
    log("recommended matrix", t0)


def save(results):
    RAW.mkdir(parents=True, exist_ok=True)
    with open(RAW / "results.pkl", "wb") as f:
        pickle.dump(results, f)


def load():
    with open(RAW / "results.pkl", "rb") as f:
        return pickle.load(f)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true", help="run everything and write the report")
    ap.add_argument("--report", action="store_true", help="rebuild the report from saved results")
    ap.add_argument("--recommended", action="store_true", help="re-run the recommended overlay on saved results")
    ap.add_argument("--seeds", type=int, default=2000)
    args = ap.parse_args()
    if args.all:
        results = simulate(args.seeds)
    else:
        results = load()
        if args.recommended:
            add_recommended(results, load_policies(), time.time())
            save(results)
    from sim.src import report
    report.write(results, REPORTS)
    print(f"wrote {REPORTS / 'SIM_REPORT.md'}")


if __name__ == "__main__":
    main()
