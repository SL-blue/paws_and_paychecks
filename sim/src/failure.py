"""Failure and trap analysis bookkeeping (SIM_BASELINE.md §10.7, v0.6). The engine calls
`track_day` at the end of every day and `crisis_causes` on crisis days; metrics.py turns the logs
into per-run results (`goal_lost_days`, `parents_chain`).

Trap states are checked at the end of each day. Daily states hold on a day when their condition
is true. Weekly states (tense weeks, the spiral) are set at a week's end and hold for the next 7
days, until the next week's end re-checks them. A run "recovers" from a state when, within
`RECOVERY_DAYS` after its first entry, there is a day on which the state does not hold.
"""
from . import costs, effects, lifelines
from . import game_calendar as cal

RECOVERY_DAYS = 7
ENTRY_BEFORE = 36        # a trap must be entered before this day (§10.7; v0.6, was 35, so weekly states ending on day 35 count)

# name: short description (report)
TRAP_STATES = {
    "high_T_high_L": "T >= 70 with L >= 40",
    "broke_with_loan": "cash runway < 3 days with her loan open",
    "tense_two_weeks": "a tense evening in each of the last two weeks",
    "two_deadlines_behind": "two or more accepted jobs past their deadline at once",
    "spiral": "stress -> tense evening -> missed week: a week missed with a tense evening, T >= 60 at its end",
    "long_high": "L >= 40 (from the data: L above the day-42 stress-goal limit)",
    "rent_deferred": "rent paid late and still owed (from the data)",
    "cash_low": "cash runway < 7 days, no loan open (from the data)",
}
WEEKLY_STATES = ("tense_two_weeks", "spiral")


# --- crisis causes -------------------------------------------------------------------------------

CAUSE_ORDER = ["rent day", "deferred rent due", "pet illness bill", "vet booster", "late payment",
               "illness day", "urgent commission late", "loan repayment"]


def crisis_causes(cfg, st, day):
    """Why cash went below 0 today, most specific first. A late payment counts if one was noticed
    in the last 3 days."""
    causes = []
    if st.rent_paid_today:
        causes.append("rent day")
    if st.deferred_paid_today:
        causes.append("deferred rent due")
    if day == cfg["costs"]["transformation_day"]:
        causes.append("pet illness bill")
    if any(f["day"] == day and "vet" in f["label"] and day != 3 for f in cfg["costs"]["fixed"]):
        causes.append("vet booster")
    if any(day - 3 <= d <= day for d in st.log["late_days"]):
        causes.append("late payment")
    if st.ill_today:
        causes.append("illness day")
    if any(j.offer.fixed == "urgent" and j.late for j in st.jobs):
        causes.append("urgent commission late")
    if st.repaid_today:
        causes.append("loan repayment")
    return causes or ["running costs, no income"]


# --- trap states -----------------------------------------------------------------------------------

def runway(cfg, st, day):
    return st.cash / costs.daily_running_cost(cfg, day, effects.living_saving(cfg, st.held))


def weekly_flags(cfg, st):
    """(tense in each of the last two weeks, spiral) at a week's end."""
    weeks = st.log["rel_weeks"]
    tense_two = len(weeks) >= 2 and weeks[-1]["tense"] > 0 and weeks[-2]["tense"] > 0
    spiral = bool(weeks) and not weeks[-1]["met"] and weeks[-1]["tense"] > 0 and st.stress_today >= 60
    return {"tense_two_weeks": tense_two, "spiral": spiral}


def states_today(cfg, st, day):
    lv = st.levels
    r = runway(cfg, st, day)
    loan = lifelines.loan_open(st)
    today = {
        "high_T_high_L": st.stress_today >= 70 and lv.long >= 40,
        "broke_with_loan": r < 3 and loan,
        "two_deadlines_behind": sum(1 for j in st.jobs if j.late) >= 2,
        "long_high": lv.long >= 40,
        "rent_deferred": bool(st.deferred_rent),
        "cash_low": r < 7 and not loan,
    }
    if cal.is_week_end(day):
        st.weekly_states = weekly_flags(cfg, st)
    today.update(st.weekly_states)
    return [name for name, on in today.items() if on]


# --- goals lost for good ---------------------------------------------------------------------------

def book_out_of_reach(cfg, st, policy, day):
    """The book can no longer be finished at the policy's own book pace (base speed, no effects)."""
    if st.book.finished:
        return False
    p = getattr(policy, "p", {})
    hours = sum(p.get("book_weekend_hours", 0) if cal.is_weekend(d) else p.get("book_weekday_hours", 0)
                for d in range(day + 1, cfg["calendar"]["days"] + 1)) * p.get("book_chance", 1.0)
    return st.book.words_left / cfg["book"]["words_per_hour"] > hours + 1e-9


def relationship_lost(cfg, st):
    e = cfg["endings"]
    weeks = st.log["rel_weeks"]
    missed = sum(1 for w in weeks if not w["met"])
    return missed > e["rel_max_weeks_missed"] or any(w["streak"] > e["rel_max_missed_in_a_row"] for w in weeks)


def track_goals(cfg, st, policy, day):
    lost = st.log["goal_lost"]
    if "pet" not in lost and st.pet_deficit_weighted > cfg["endings"]["pet_max_deficit_days"]:
        lost["pet"] = day
    if "relationship" not in lost and relationship_lost(cfg, st):
        lost["relationship"] = day
    if "book" not in lost and book_out_of_reach(cfg, st, policy, day):
        lost["book"] = day


def track_day(cfg, st, policy, day):
    st.log["value"].append(st.cash + 0.9 * st.receivables() - st.debt)
    for name in states_today(cfg, st, day):
        st.log["traps"].setdefault(name, []).append(day)
    track_goals(cfg, st, policy, day)
    st.deferred_paid_today = st.ill_today = st.repaid_today = False


# --- per-run results (called from metrics.summarize) ------------------------------------------------

def final_stretch_start(series, bad):
    """First day of the last stretch on which `bad(value)` holds through the run's last day, else None."""
    start = None
    for day, value in enumerate(series, start=1):
        if bad(value):
            start = start or day
        else:
            start = None
    return start


def stress_lost_day(cfg, stress_series, long_series, end_day):
    e = cfg["endings"]
    days = []
    high = [d for d, t in enumerate(stress_series, start=1) if t > e["high_stress_level"]]
    if len(high) > e["stress_max_high_days"]:
        days.append(high[e["stress_max_high_days"]])
    long_day = final_stretch_start(long_series, lambda v: v > e["stress_end_max_long"])
    if long_day:
        days.append(long_day)
    if not days:
        days.append(end_day)   # only the day-36-42 average failed: lost at the end
    return min(days)


def finance_lost_day(cfg, st, value_series):
    if st.parents:
        return st.parents_day
    if st.debt > 1e-9:
        starts = []
        if lifelines.loan_open(st):
            starts.append(st.loan["day"])
        if st.deferred_rent:
            starts.append(st.deferred_rent["due_day"] - round(cfg["lifelines"]["rent_late_days"]))
        return max(starts)
    bar = cfg["endings"]["finance_good_min_value"]
    return final_stretch_start(value_series, lambda v: v < bar) or st.day


def goal_lost_days(cfg, st, goals):
    """{goal: day it was lost for good} for the goals this run missed."""
    lost = dict(st.log["goal_lost"])
    out = {}
    for goal, met in goals.items():
        if met:
            continue
        if goal == "stress":
            out[goal] = stress_lost_day(cfg, st.log["stress"], st.log["long"], st.day)
        elif goal == "finances":
            out[goal] = finance_lost_day(cfg, st, st.log["value"])
        elif goal == "relationship" and st.parents_reason == "loan" and goal not in lost:
            out[goal] = st.parents_day
        else:
            out[goal] = lost.get(goal, st.day)
    return out


def parents_chain(cfg, st):
    """For a parents' run: first crisis (day, cause), lifelines in order, trigger and day, cash path."""
    if not st.parents:
        return None
    crises = st.log["crisis_days"]
    first = crises[0] if crises else None
    cause = st.log["crisis_causes"].get(first, ["none"])[0] if first else "none"
    cash = st.log["cash_pre_lifeline"]
    return {"first_crisis_day": first, "first_cause": cause,
            "lifelines": [(name, day) for name, day in st.lifelines_used],
            "trigger": st.parents_reason, "trigger_day": st.parents_day,
            "cash_path": [float(c) for c in cash[(first or 1) - 1:]]}


def trap_entries(st):
    """{state: (entry day, recovered within RECOVERY_DAYS)} for every state the run entered."""
    out = {}
    for name, days in st.log["traps"].items():
        entry, held = days[0], set(days)
        recovered = any(d not in held for d in range(entry + 1, min(entry + RECOVERY_DAYS, st.day) + 1))
        out[name] = (entry, recovered)
    return out
