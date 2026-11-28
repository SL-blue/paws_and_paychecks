"""Running many seeds: one run, a batch (in parallel), the greedy-optimal search, the variant matrix,
and the rescue runs of the failure analysis (§10.7)."""
import os
from concurrent.futures import ProcessPoolExecutor

from . import engine, policies
from .config import with_overrides
from .metrics import aggregate

POLICY_NAMES = ["imperfect_careful", "careful", "book_heavy", "grinder", "careless", "greedy_optimal"]
PLAYER_POLICIES = POLICY_NAMES[:5]          # the five player strategies (greedy-optimal is a search)
STRESS_POLICIES = ["imperfect_careful", "careful", "book_heavy", "grinder"]   # the §7.6 stress targets
TRAP_POLICIES = PLAYER_POLICIES             # §10.7: every policy except greedy-optimal
VARIANTS = [(True, False), (False, False), (True, True), (False, True)]   # (with effects, story always taken)


def run_greedy_optimal(cfg, pcfg, seed):
    """SEARCH-BASED: simulate every candidate plan with this seed's real future and keep the
    run with the highest end money value. Uses hidden future state by design."""
    best = None
    for candidate in policies.greedy_candidates(pcfg):
        candidate.search_point = {"weekday": candidate.weekday_hours, "weekend": candidate.weekend_hours,
                                  "sleep": candidate.sleep}
        result = engine.run(cfg, candidate, seed)
        if best is None or result["end_value"] > best["end_value"]:
            best = result
    return best


def run_one(cfg, pcfg, policy_name, seed, rescue=None):
    """rescue = (trap state, action, before_day) runs the policy wrapped in a RescuePolicy."""
    if policy_name == "greedy_optimal":
        return run_greedy_optimal(cfg, pcfg, seed)
    if rescue:
        return engine.run(cfg, policies.make_rescue(policy_name, pcfg, *rescue), seed)
    return engine.run(cfg, policies.make(policy_name, pcfg), seed)


def _run_chunk(args):
    cfg, pcfg, policy_name, seeds, keep, rescue = args
    return [result if keep else slim(result) for result in (run_one(cfg, pcfg, policy_name, s, rescue) for s in seeds)]


def slim(result):
    """Drop the bulky per-day/per-pick fields for sweeps."""
    drop = {"cash_series", "stress_series", "short_series", "long_series", "picks", "shop_buys", "costs",
            "overlap_hours", "long_events", "value_series", "short_events", "parents_chain"}
    return {k: v for k, v in result.items() if k not in drop}


def variant_cfg(cfg, with_effects, story_forced, urgent_forced=False):
    return with_overrides(cfg, {"effects.enabled": with_effects, "story_job.always_taken": story_forced,
                                "week5.urgent_commission.always_taken": urgent_forced})


_POOL = None


def pool():
    global _POOL
    if _POOL is None:
        _POOL = ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 1))
    return _POOL


def run_batch(cfg, pcfg, policy_name, seeds, keep=True, chunk=50, rescue=None):
    seeds = list(seeds)
    chunks = [(cfg, pcfg, policy_name, seeds[i:i + chunk], keep, rescue) for i in range(0, len(seeds), chunk)]
    results = []
    for part in pool().map(_run_chunk, chunks):
        results.extend(part)
    return results


def run_matrix(cfg, pcfg, seeds, policy_names=POLICY_NAMES, keep=True):
    """{(policy, with_effects, story_forced): [run summaries]} for all variants of §10.3."""
    return {(name, eff, forced): run_batch(variant_cfg(cfg, eff, forced), pcfg, name, seeds, keep)
            for name in policy_names for eff, forced in VARIANTS}


def run_urgent_forced(cfg, pcfg, seeds, policy_names=POLICY_NAMES):
    """Main variant, but client C's urgent commission always taken (main policy table only, §10.3)."""
    return {name: run_batch(variant_cfg(cfg, True, False, True), pcfg, name, seeds, keep=False) for name in policy_names}


def summarize_matrix(matrix):
    return {key: aggregate(runs) for key, runs in matrix.items()}
