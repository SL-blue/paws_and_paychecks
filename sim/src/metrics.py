"""Per-run summary, the five ending goals, the money tier and the ending tier (SIM_BASELINE.md §9,
§10.4, v0.6), and aggregation over many runs. v0.5 adds week 5, strain, the conversion cap, the
longest gap without a job payment, and the failure-analysis fields (failure.py). v0.6 adds the L-arc
checkpoints, the support events, the early warning and moving in. v0.7 adds the L floor's wasted reliefs, the
day-21 good day, and picked vs. bought effects. v0.8: the trend-based early warning (several per run possible). A run that ends in the parents' ending is
measured up to that day. Stress series are the day's values before the night's sleep."""
from collections import Counter

import numpy as np

from . import failure
from . import game_calendar as cal

GOALS = ["pet", "relationship", "book", "stress", "finances"]
TIERS = ["best", "good", "mixed", "hard", "parents"]
MONEY_TIERS = ["good", "okay", "poor", "parents"]


def stress_goal(cfg, series, long_series):
    """Average T over days 36-42, L on the last day, and days with T above the high level."""
    e = cfg["endings"]
    lo, hi = e["stress_end_days"]
    window = series[lo - 1:hi] or series[-(hi - lo + 1):]   # run ended early: its last week
    high_days = sum(1 for s in series if s > e["high_stress_level"])
    avg, long_end = float(np.mean(window)), float(long_series[-1])
    ok = avg <= e["stress_end_max_avg"] and long_end <= e["stress_end_max_long"] and high_days <= e["stress_max_high_days"]
    return ok, avg, high_days


def relationship_goal(cfg, st):
    e = cfg["endings"]
    missed = sum(1 for w in st.log["rel_weeks"] if not w["met"])
    worst_streak = max([w["streak"] for w in st.log["rel_weeks"]] or [0])
    loan_overdue = st.parents_reason == "loan"
    return missed <= e["rel_max_weeks_missed"] and worst_streak <= e["rel_max_missed_in_a_row"] and not loan_overdue, missed, worst_streak


def finance_tier(cfg, st, end_value):
    """good / okay / poor (debt still open on the last day) / parents (§9.1)."""
    if st.parents:
        return "parents"
    if st.debt > 1e-9:
        return "poor"
    return "good" if end_value >= cfg["endings"]["finance_good_min_value"] else "okay"


def ending_tier(goals, parents):
    if parents:
        return "parents"
    met = sum(goals.values())
    if met == len(goals):
        return "best"
    if all(goals[g] for g in ("pet", "relationship", "stress", "finances")):
        return "good"
    return "mixed" if met >= 3 else "hard"


def weekly_counts(payments, sources, weeks):
    return [sum(1 for p in payments if p["source"] in sources and cal.week_of(p["day"]) == w) for w in range(1, weeks + 1)]


def longest_pay_gap(cfg, payments):
    """Longest gap in days between job payments (day-1 job and deposits included), counting from day 1
    and to the last day of the run (§10.4, v0.5)."""
    days = sorted({p["day"] for p in payments if p["source"] in ("job", "deposit")})
    points = [1] + days + [cfg["calendar"]["days"]]
    return max(b - a for a, b in zip(points, points[1:]))


def week5_events(cfg, st):
    """Per fixed week-5 event: met / refused / missed (None if the run ended before it)."""
    w5, log = cfg["week5"], st.log["week5"]
    urgent = None
    if st.urgent_decision == "declined":
        urgent = "refused"
    elif st.urgent_decision:
        urgent = log.get("urgent_outcome", "missed")   # taken but never delivered = missed
    first, last = w5["illness"]["care_days"]
    illness = None
    if st.day >= last:
        illness = "missed" if any(first <= d <= last for d in log_deficits(st)) else "met"
    return {"urgent": urgent, "illness": illness, "her_evening": log.get("her_evening")}


def log_deficits(st):
    return st.log["deficit_day_list"]


def summarize(cfg, st, policy):
    log = st.log
    pre, stress_series = log["cash_pre_lifeline"], log["stress"]
    receivables = st.receivables()
    end_value = st.cash + 0.9 * receivables - st.debt
    stress_ok, stress_end_avg, high_days = stress_goal(cfg, stress_series, log["long"])
    rel_ok, rel_missed, rel_streak = relationship_goal(cfg, st)
    fin = finance_tier(cfg, st, end_value)
    near = st.book.near_finished(cfg["book"]["near_finished_last_share"])
    goals = {"pet": st.pet_deficit_weighted <= cfg["endings"]["pet_max_deficit_days"], "relationship": rel_ok,
             "book": st.book.finished, "stress": stress_ok, "finances": fin == "good"}
    weeks = cfg["calendar"]["days"] // 7
    job_payments = [p for p in log["payments"] if p["source"] == "job"]
    mults = [m for m in log["effect_mult"] if m is not None]
    w45 = [s for d, s in enumerate(stress_series, start=1) if cal.week_of(d) in (4, 5)]
    high = cfg["endings"]["high_stress_level"]
    loan = st.loan or {}
    w5 = [s for d, s in enumerate(stress_series, start=1) if cal.week_of(d) == 5]
    picks = log["picks"]
    s_w5 = [s for d, s in enumerate(log["short"], start=1) if cal.week_of(d) == 5]
    busy = cfg["stress"]["short"]["busy_day_threshold"]
    return {
        "seed": st.seed, "policy": policy.name, "params": getattr(policy, "search_point", None),
        "end_day": st.day,
        # endings
        "tier": ending_tier(goals, st.parents), "goals": goals, "finance_tier": fin,
        "parents": st.parents, "parents_day": st.parents_day, "parents_reason": st.parents_reason,
        # money
        "crisis": bool(log["crisis_days"]), "crisis_days": len(log["crisis_days"]),
        "lifelines": [name for name, _ in st.lifelines_used],
        "loan_taken": bool(st.loan), "loan_amount": float(loan.get("amount", 0.0)),
        "loan_repaid_on_time": bool(st.loan) and loan.get("repaid_day") is not None and loan["repaid_day"] <= loan["due_day"],
        "loan_day": loan.get("day"), "loan_open_at_end": bool(st.loan) and loan["left"] > 1e-9 and not st.parents,
        "min_cash": float(min(pre)), "min_cash_day": int(np.argmin(pre)) + 1,
        "cash_series": [float(c) for c in pre],
        "end_cash": float(st.cash), "receivables": float(receivables), "debts": float(st.debt),
        "end_value": float(end_value),
        # stress, her, pet
        "high_stress_days": high_days, "stress_end_avg": stress_end_avg,
        "high_stress_share_w45": sum(1 for s in w45 if s > high) / len(w45) if w45 else float("nan"),
        "illness_days": log["illness_days"], "mean_stress": float(np.mean(stress_series)),
        "stress_series": [float(x) for x in stress_series], "short_series": [float(x) for x in log["short"]],
        "long_series": [float(x) for x in log["long"]],
        "peak_stress_w5": float(max(w5)) if w5 else float("nan"), "long_end": float(log["long"][-1]),
        "conversion_days": st.levels.conversions, "converted": float(st.levels.converted),
        "long_events": dict(log["long_events"]), "slips": dict(log["slips"]),
        "rel_weeks_missed": rel_missed, "rel_worst_streak": rel_streak,
        "pet_deficit_days": log["pet_deficit_days"], "pet_deficit_weighted": float(st.pet_deficit_weighted),
        # book
        "book_milestones": st.book.milestones_done, "book_finished": st.book.finished, "book_near_finished": near,
        "book_hours": float(st.book.hours), "book_remaining_hours_start": float(st.book.remaining_hours_nominal),
        # effects
        "effects_held": list(st.held), "effects_count": len(st.held),
        "offers_by_source": dict(log["offers_by_source"]), "picks": log["picks"], "shop_buys": log["shop_buys"],
        "pool_exhausted": log["pool_exhausted"], "cap_hits": dict(log["cap_hits"]),
        "skips": log["skips"], "offers_made": len(picks),
        "synergy_days": dict(log["synergy_days"]),
        "avg_effect_boost": float(np.mean(mults) - 1) if mults else 0.0,
        "end_effect_boost": float(np.mean(mults[-5:]) - 1) if mults else 0.0,
        "effect_time_hours": float(log["effect_time_hours"]), "overlap_hours": dict(log["overlap_hours"]),
        # work and feedback
        "pay_delays": [p["delay"] for p in job_payments],
        "payments_per_week_job": weekly_counts(log["payments"], ("job", "deposit"), weeks),
        "payments_per_week_all": weekly_counts(log["payments"], ("job", "deposit", "receivable"), weeks),
        "paid_hours": float(sum(log["paid_hours"])), "jobs_completed": st.completed_jobs, "jobs_late": st.late_jobs,
        "offers_seen": log["offers_seen"], "offers_accepted": log["offers_accepted"],
        "gross_delivered": float(sum(j["gross"] for j in log["jobs_delivered"])),
        "regular_jobs": dict(log["regular_jobs"]), "story_decision": st.story_decision,
        "story_job_taken": st.story_decision in ("taken", "forced"),
        "costs": {k: float(v) for k, v in log["costs"].items()},
        # v0.5: week 5, strain, stress cap, feedback
        "week5": week5_events(cfg, st), "urgent_decision": st.urgent_decision,
        "s_week5_above_30": sum(1 for s in s_w5 if s > 30),
        "tense_days": list(log["tense_days"]), "tense_count": len(log["tense_days"]),
        "tense_per_week": [sum(1 for d in log["tense_days"] if cal.week_of(d) == w) for w in range(1, weeks + 1)],
        "unsettled_days": log["unsettled_days"], "her_weeks_lost_to_tense": log["her_weeks_lost_to_tense"],
        "days_at_100": sum(1 for t in stress_series if t >= cfg["stress"]["max"] - 1e-9),
        "conversion_cap_hits": st.levels.cap_hits, "busy_days": sum(1 for o in log["obligations"] if o > busy + 1e-9),
        "short_events": dict(log["short_events"]),
        "longest_pay_gap": longest_pay_gap(cfg, log["payments"]),
        # failure and trap analysis (§10.7)
        "goal_lost": failure.goal_lost_days(cfg, st, goals),
        "parents_chain": failure.parents_chain(cfg, st),
        "trap_entries": failure.trap_entries(st),
        "value_series": [float(v) for v in log["value"]],
        # v0.6: L arc, support, early warning, moving in
        "long_d14": day_value(log["long"], 14), "long_d21": day_value(log["long"], 21),
        "support": dict(log["support"]), "warning_days": list(log["warning_days"]),
        "warning_responses": len(log["warning_responses"]), "relief_evening": log["relief_evening"],
        "move_open": log["move_in"]["open"], "moved_in": log["move_in"]["moved"], "cash_d40": log["move_in"]["cash"],
        # v0.7: the floor, the good day, the §7.10 variant, picked vs. bought effects
        "reliefs": {k: list(v) for k, v in st.levels.reliefs.items()}, "drifted": float(st.levels.drifted),
        "good_day": log["good_day"],
        "picked_count": sum(1 for p in picks if p["pick"]), "shop_count": len(log["shop_buys"]),
    }


def day_value(series, day):
    """A per-day series' value at the end of `day`, or None if the run ended before it."""
    return float(series[day - 1]) if len(series) >= day else None


def pct(values, q):
    return float(np.percentile(values, q)) if len(values) else float("nan")


def most_missed(runs):
    """The goal missed most often among runs that did not end with the parents."""
    counts = Counter(g for r in runs if not r["parents"] for g in GOALS if not r["goals"][g])
    if not counts:
        return "-", 0.0
    goal, n = max(sorted(counts.items()), key=lambda kv: kv[1])
    return goal, n / len(runs)


def aggregate(runs):
    """Headline numbers over a list of run summaries."""
    n = len(runs)
    mean = lambda key: float(np.mean([r[key] for r in runs]))  # noqa: E731
    share = lambda pred: sum(1 for r in runs if pred(r)) / n   # noqa: E731
    delays = [d for r in runs for d in r["pay_delays"]]
    parents_days = [r["parents_day"] for r in runs if r["parents"]]
    loans = [r for r in runs if r["loan_taken"]]
    goal, goal_share = most_missed(runs)
    out = {
        "n": n,
        "tiers": {t: share(lambda r, t=t: r["tier"] == t) for t in TIERS},
        "goals": {g: share(lambda r, g=g: r["goals"][g]) for g in GOALS},
        "most_missed": goal, "most_missed_share": goal_share,
        "parents": share(lambda r: r["parents"]),
        "parents_loan": share(lambda r: r["parents_reason"] == "loan"),
        "parents_floor": share(lambda r: r["parents_reason"] == "floor"),
        "parents_day_median": float(np.median(parents_days)) if parents_days else float("nan"),
        "money_tiers": {t: share(lambda r, t=t: r["finance_tier"] == t) for t in MONEY_TIERS},
        "finance_good": share(lambda r: r["finance_tier"] == "good"),
        "finance_okay": share(lambda r: r["finance_tier"] == "okay"),
        "parents_or_poor": share(lambda r: r["finance_tier"] in ("parents", "poor")),
        "loan_after_35": share(lambda r: r["loan_taken"] and r["loan_day"] > 35),
        "loan_open_at_end": share(lambda r: r["loan_open_at_end"]),
        "crisis": share(lambda r: r["crisis"]),
        "lifelines_mean": float(np.mean([len(r["lifelines"]) for r in runs])),
        "lifeline_use": {k: share(lambda r, k=k: k in r["lifelines"]) for k in ("rent_late", "early_payment", "borrow")},
        "loan_taken": len(loans) / n,
        "loan_on_time": (sum(1 for r in loans if r["loan_repaid_on_time"]) / len(loans)) if loans else float("nan"),
        "low_day_28_35": share(lambda r: 28 <= r["min_cash_day"] <= 35),
        "min_cash_p50": pct([r["min_cash"] for r in runs], 50),
        "min_cash_p10": pct([r["min_cash"] for r in runs], 10),
        "end_value_p50": pct([r["end_value"] for r in runs], 50),
        "end_value_p10": pct([r["end_value"] for r in runs], 10),
        "end_value_p90": pct([r["end_value"] for r in runs], 90),
        "end_cash_p50": pct([r["end_cash"] for r in runs], 50),
        "receivables_p50": pct([r["receivables"] for r in runs], 50),
        "debts_mean": mean("debts"),
        "high_stress_days": mean("high_stress_days"),
        "stress_end_avg": mean("stress_end_avg"),
        "high_stress_share_w45": float(np.nanmean([r["high_stress_share_w45"] for r in runs])),
        "illness_days": mean("illness_days"),
        "mean_stress": mean("mean_stress"),
        "peak_stress_w5_p50": pct([r["peak_stress_w5"] for r in runs if r["peak_stress_w5"] == r["peak_stress_w5"]], 50),
        "long_end_p50": pct([r["long_end"] for r in runs], 50),
        "long_end_40": share(lambda r: r["long_end"] >= 40),
        "conversion_days": mean("conversion_days"),
        "stress_goal_missed": share(lambda r: not r["goals"]["stress"]),
        "skip_rate": (sum(len(r["skips"]) for r in runs) / max(1, sum(r["offers_made"] for r in runs))),
        "rel_weeks_missed": mean("rel_weeks_missed"),
        "pet_deficit_days": mean("pet_deficit_weighted"),
        "book_milestones": mean("book_milestones"),
        "book_finished": share(lambda r: r["book_finished"]),
        "book_near_finished": share(lambda r: r["book_near_finished"]),
        "book_hours": mean("book_hours"),
        "effects_count": mean("effects_count"),
        "avg_effect_boost": mean("avg_effect_boost"),
        "end_effect_boost": mean("end_effect_boost"),
        "pay_delay_median": float(np.median(delays)) if delays else float("nan"),
        "payments_per_week_job": [float(np.mean([r["payments_per_week_job"][w] for r in runs])) for w in range(6)],
        "every_week_paid_job": share(lambda r: min(r["payments_per_week_job"]) >= 1),
        "every_week_paid_all": share(lambda r: min(r["payments_per_week_all"]) >= 1),
        "paid_hours": mean("paid_hours"),
        "jobs_completed": mean("jobs_completed"),
        "jobs_late": mean("jobs_late"),
        "regular_jobs": {k: float(np.mean([r["regular_jobs"].get(k, 0) for r in runs])) for k in "ABC"},
        "story_job_taken": share(lambda r: r["story_job_taken"]),
        "story_declined": share(lambda r: r["story_decision"] == "declined"),
    }
    out.update(aggregate_v05(runs, share, mean))
    out["good_or_better"] = out["tiers"]["best"] + out["tiers"]["good"]
    out.update(aggregate_v06(runs, share))
    out.update(aggregate_v07(runs, share, mean))
    return out


def relief_waste(runs):
    """{label: (share of uses that hit a floor, share of the offered relief wasted, mean offered per run)}."""
    totals = {}
    for r in runs:
        for label, (n, wasted, offered, applied) in r["reliefs"].items():
            t = totals.setdefault(label, [0, 0, 0.0, 0.0])
            t[0] += n
            t[1] += wasted
            t[2] += offered
            t[3] += applied
    return {k: (w / n if n else float("nan"), 1 - a / o if o else float("nan"), o / len(runs))
            for k, (n, w, o, a) in sorted(totals.items())}


def aggregate_v07(runs, share, mean):
    """The floor's wasted reliefs, the good day, picked vs. bought effects."""
    return {
        "relief_waste": relief_waste(runs), "drifted": mean("drifted"),
        "good_day": share(lambda r: r["good_day"]),
        "picked_count": mean("picked_count"), "shop_count": mean("shop_count"),
    }


def median_of(values):
    values = [v for v in values if v is not None]
    return float(np.median(values)) if values else float("nan")


def aggregate_v06(runs, share):
    """L-arc checkpoints, support events, the early warning and moving in (§10.4, v0.6)."""
    good = [r for r in runs if r["tier"] in ("best", "good")]
    moved = [r for r in runs if r["moved_in"]]
    cash40 = [r["cash_d40"] for r in runs if r["cash_d40"] is not None]
    fired = lambda who: [r["support"][who] for r in runs if who in r["support"]]  # noqa: E731
    return {
        "long_d14_p50": median_of([r["long_d14"] for r in runs]),
        "long_d21_p50": median_of([r["long_d21"] for r in runs]),
        "support_she": share(lambda r: "she" in r["support"]),
        "support_creature": share(lambda r: "creature" in r["support"]),
        "support_she_day_p50": median_of(fired("she")), "support_creature_day_p50": median_of(fired("creature")),
        # v0.8: the trend-based warning can fire more than once
        "warning": share(lambda r: bool(r["warning_days"])),
        "warning_day_p50": median_of([r["warning_days"][0] if r["warning_days"] else None for r in runs]),
        "warnings_per_run": float(np.mean([len(r["warning_days"]) for r in runs])),
        "warning_days": Counter(d for r in runs for d in r["warning_days"]),
        "warning_response": share(lambda r: r["warning_responses"] > 0),
        "warning_responses_per_run": float(np.mean([r["warning_responses"] for r in runs])),
        "relief_evening": share(lambda r: r["relief_evening"]),
        "move_open": share(lambda r: r["move_open"]),
        "moved_in": share(lambda r: r["moved_in"]),
        "moved_in_of_good": (sum(1 for r in good if r["moved_in"]) / len(good)) if good else float("nan"),
        "moved_finance_lost": (sum(1 for r in moved if not r["goals"]["finances"]) / len(moved)) if moved else float("nan"),
        "cash_d40_p10": pct(cash40, 10), "cash_d40_p50": pct(cash40, 50), "cash_d40_p90": pct(cash40, 90),
    }


def event_shares(runs, event):
    seen = [r["week5"][event] for r in runs if r["week5"][event] is not None]
    return {k: (sum(1 for x in seen if x == k) / len(runs)) for k in ("met", "refused", "missed")}


def aggregate_v05(runs, share, mean):
    gaps = [r["longest_pay_gap"] for r in runs]
    return {
        "week5_events": {e: event_shares(runs, e) for e in ("urgent", "illness", "her_evening")},
        "urgent_taken": share(lambda r: r["urgent_decision"] in ("taken", "forced")),
        "s30_w5_3days": share(lambda r: r["s_week5_above_30"] >= 3),
        "s30_w5_2days": share(lambda r: r["s_week5_above_30"] >= 2),   # v0.8 target (was 3 days)
        "tense_count": mean("tense_count"),
        "tense_per_week": [float(np.mean([r["tense_per_week"][w] for r in runs])) for w in range(6)],
        "unsettled_days": mean("unsettled_days"),
        "her_weeks_lost_to_tense": mean("her_weeks_lost_to_tense"),
        "days_at_100_p50": pct([r["days_at_100"] for r in runs], 50),
        "conversion_cap_hits": mean("conversion_cap_hits"),
        "busy_days": mean("busy_days"),
        "pay_gap_p50": pct(gaps, 50), "pay_gap_p90": pct(gaps, 90),
        "pay_gap_le_10": share(lambda r: r["longest_pay_gap"] <= 10),
    }
