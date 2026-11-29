"""Run the economy simulation (SIM_BASELINE.md §10, v0.5) and write the report.

    python -m sim.run --all          # everything: searches, matrix, sensitivity, trap rescues, recommended overlay, report
    python -m sim.run --report       # rebuild the report from saved results only
    python -m sim.run --recommended  # re-run only the recommended overlay on saved results, then report
    python -m sim.run --all --seeds 200   # quicker, smaller run (not the committed report)

Tuning order (§10.3, v0.5):
 1. alternate the stress search and the starting-cash search until stable, at most 3 cycles: one
    coordinate pass over STRESS_SEARCH (§7.6's order) at the current cash, scored on the §7.6
    targets, then the cash search (800-2,400, step 100, §9.3 rows except book-finish). Stop when the
    cash choice repeats and no stress parameter moved in the pass;
 2. H for imperfect careful's book target;
 3. re-check starting cash once;
 4. CAT price (imperfect careful picks it 40-60% of the time when offered).
The searches, the CAT check and the sensitivity sweep run the five player policies only;
greedy-optimal (a 12-plan search per seed, ~12x the cost) runs in the main matrix and the
recommended re-run. The failure analysis (§10.7) re-runs, for each player policy and trap state,
the seeds that entered the state before day 35, once per rescue action.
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
# (dotted path, candidate values), in §7.6's suggested order: week-5 event sizes; the busy-day rule;
# conversion threshold, rate and daily cap; sleep recovery shares; L load and relief sizes; the strain on
# her and the creature. Starting values are the v0.4 spec values (§7.1) and the v0.5 numbers.
STRESS_SEARCH = [
    ("week5.urgent_commission.words", [3000, 4000, 5000, 6000, 7000]),
    ("week5.illness.extra_care_hours", [1.0, 1.5, 2.0, 2.5, 3.0]),
    ("week5.illness.broken_night_hours", [1, 2, 3, 4]),
    ("stress.short.busy_day_threshold", [10, 11, 12, 13, 14]),
    ("stress.short.busy_day_hour", [1, 2, 3, 4]),
    ("stress.conversion.threshold", [40, 45, 50, 55, 60]),
    ("stress.conversion.share", [0.1, 0.25, 0.4, 0.5]),
    ("stress.conversion.daily_cap", [1, 2, 3, 4, 6, 8]),
    ("stress.short.sleep_recovery_full", [0.15, 0.2, 0.25, 0.3, 0.4]),
    ("stress.short.sleep_recovery_short", [0.05, 0.1, 0.15, 0.2, 0.25]),
    ("stress.long.runway_low", [0.5, 1, 2, 3]),
    ("stress.long.runway_very_low", [1, 2, 3, 4]),
    ("stress.long.rent_due", [1, 2, 4, 6, 8]),
    ("stress.long.her_crunch_day", [0.5, 1, 2, 3, 4]),
    ("stress.long.payment_arrives", [-0.5, -1, -2, -3]),
    ("stress.long.book_milestone", [-2, -4, -6, -8, -10]),
    ("stress.long.her_good_week", [0, -1, -2, -3, -4]),
    ("stress.long.calm_day", [0, -0.5, -1]),
    ("strain.tiers.0.tense_chance", [0.15, 0.25, 0.35, 0.45]),
    ("strain.tiers.1.tense_chance", [0.3, 0.4, 0.5, 0.6]),
    ("strain.tiers.0.pet_extra_hours", [0.25, 0.5]),
    ("strain.tiers.1.pet_extra_hours", [0.5, 0.75, 1.0, 1.25]),
]

CASH_VALUES = list(range(800, 2401, 100))
H_VALUES = [50 + 2.5 * i for i in range(13)]          # 50 ... 80 hours
CAT_PRICES = list(range(30, 101, 5))
CAT_TARGET = (0.40, 0.60)

PLUS_MINUS = (("-25%", 0.75), ("+25%", 1.25))
SUSTAINED = (("2 days", 2 / 3), ("4 days", 4 / 3))
SENSITIVITY = {   # label: (dotted config paths scaled together, sides)
    # new in v0.5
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
    """One coordinate pass over STRESS_SEARCH at the config's current cash, scored on the §7.6 targets.
    Returns (cfg, [{"pass", "path", "points": {value: agg}, "chosen", "was"}])."""
    names = experiments.STRESS_POLICIES
    steps = []
    for path, values in STRESS_SEARCH:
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


def scaled(cfg, paths, factor):
    return with_overrides(cfg, {p: get_path(cfg, p) * factor for p in paths})


def sensitivity(cfg, pcfg, seeds, t0, rows):
    out = {}
    for label, (paths, sides) in rows.items():
        out[label] = {side: analysis.agg_policies(by_policy(main_variant(scaled(cfg, paths, f)), pcfg, seeds))
                      for side, f in sides}
        log(f"sensitivity: {label}", t0)
    return out


def alternate(cfg, pcfg, seeds, t0):
    """§10.3 step 1: stress pass -> cash search, repeated until the cash choice repeats and no stress
    parameter moved (at most MAX_CYCLES). Returns (cfg, cycles, stopped because stable)."""
    stress_seeds = range(min(STRESS_SEEDS, len(seeds)))
    cycles, stable = [], False
    for n in range(1, MAX_CYCLES + 1):
        cash_before = get_path(cfg, "start.cash")
        cfg, steps = stress_pass(cfg, pcfg, stress_seeds, t0, n)
        search = cash_search(cfg, pcfg, seeds, t0, f"cycle {n}")
        cash = analysis.pick_cash(search)
        cfg = with_overrides(cfg, {"start.cash": cash})
        moved = [st["path"] for st in steps if st["chosen"] != st["was"]]
        cycles.append({"cycle": n, "steps": steps, "cash_search": search, "cash": cash, "cash_before": cash_before,
                       "moved": moved})
        if not moved and cash == cash_before:
            stable = True
            break
    return cfg, cycles, stable


def tune(base_cfg, pcfg, seeds, t0):
    """§10.3 tuning order: stress <-> starting cash until stable -> H -> starting cash again -> CAT price."""
    cfg, cycles, stable = alternate(base_cfg, pcfg, seeds, t0)
    cash1 = get_path(cfg, "start.cash")
    hsearch = h_search(cfg, pcfg, seeds, t0)
    h = analysis.pick_h(hsearch)
    cfg = with_overrides(cfg, {"book.remaining_hours": h})
    search2 = cash_search(cfg, pcfg, seeds, t0, "re-check")
    cash2 = analysis.pick_cash(search2)
    cfg = with_overrides(cfg, {"start.cash": cash2})
    cat_rates, cat_price = cat_search(cfg, pcfg, seeds, t0)
    cfg = with_overrides(cfg, {"effects.pool.cat_tool.price_per_week": cat_price})
    return cfg, {"cycles": cycles, "stable": stable, "cash_1": cash1, "h_search": hsearch,
                 "h": h, "cash_search_2": search2, "cash_2": cash2, "cat_rates": cat_rates, "cat_price": cat_price}


def simulate(n_seeds):
    t0 = time.time()
    base_cfg, pcfg = load_economy(), load_policies()
    seeds = range(n_seeds)
    cfg, tuning = tune(base_cfg, pcfg, seeds, t0)
    matrix = experiments.run_matrix(cfg, pcfg, seeds)
    urgent = experiments.run_urgent_forced(cfg, pcfg, seeds)
    log("main matrix", t0)
    traps = trap_analysis(cfg, pcfg, matrix, t0)
    sens = sensitivity(cfg, pcfg, seeds, t0, SENSITIVITY)
    ref = sensitivity(cfg, pcfg, seeds, t0, REFERENCE_ROWS)
    results = {"seeds": n_seeds, "config": cfg, "config_file": base_cfg, "tuning": tuning,
               "matrix": matrix, "urgent_forced": urgent, "traps": traps, "sensitivity": sens, "reference_rows": ref}
    add_recommended(results, pcfg, t0)
    save(results)
    return results


def trap_analysis(cfg, pcfg, matrix, t0):
    """§10.7 step 3: per player policy and trap state, natural recovery on the main runs, then the same
    seeds (those entering before day 35, at most RESCUE_SEEDS) re-run once per rescue action."""
    out = {}
    for pol in experiments.TRAP_POLICIES:
        runs = matrix[(pol, True, False)]
        for state in failure.TRAP_STATES:
            base = analysis.trap_baseline(runs, state)
            seeds = base.pop("seeds")[:RESCUE_SEEDS]
            rescue = {}
            if len(seeds) >= analysis.MIN_TRAP_RUNS:
                chosen = set(seeds)
                same = analysis.trap_baseline([r for r in runs if r["seed"] in chosen], state)
                base.update({"recovered": same["recovered"], "good_or_better": same["good_or_better"]})
                for action in RescuePolicy.ACTIONS:
                    rr = experiments.run_batch(main_variant(cfg), pcfg, pol, seeds, keep=False,
                                               rescue=(state, action, failure.ENTRY_BEFORE))
                    rescue[action] = analysis.rescue_result(rr, state)
            out[(pol, state)] = {"base": base, "rescue": rescue, "n": len(seeds)}
        log(f"trap rescues: {pol}", t0)
    return out


def add_recommended(results, pcfg, t0):
    results.pop("recommended", None)
    if not RECOMMENDED_PATH.exists():
        return
    rec = load_yaml(RECOMMENDED_PATH)
    rec_cfg = deep_merge(results["config"], rec.get("changes", {}))
    results["recommended"] = {"overlay": rec, "config": rec_cfg,
                              "matrix": experiments.run_matrix(rec_cfg, pcfg, range(results["seeds"]))}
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
