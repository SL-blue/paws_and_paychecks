"""How value-based policies rate an offered effect or a shop item (SIM_BASELINE.md §8.5, v0.6).

Method: a short analytic estimate of what the effect would change over the rest of the run for
*this* player's schedule, in six currencies: money ($), stress points avoided, book hours
gained, free hours gained, risk (expected extra pet-deficit days or missed weeks with her), and
crisis risk (v0.5: cash safety, see `crisis_value`).
The policy's hand-set weights (`value_weights` in data/policies.yaml) turn these into one number,
and the policy picks the highest, or skips when none beats the skip reward (`skip_value`). Shop
items are valued the same way, without their price, and bought when the value exceeds the price
(`price_now`, in the policy's money weight). Stress points count S and L alike.
Only player-visible information is used: the calendar, the config, the policy's own plan, the
jobs it has accepted so far, the "money owed" list (expected days only) and its current state.

Crisis risk (v0.5): the policy projects its own cash path to day 42 (`projected_low`) from cash, the
invoices it expects, the jobs in hand, its planned hours and the known costs. Its "crisis gap" is how
far the projected low point falls below a safety margin (`crisis_margin`, $). An effect's crisis
value is the share of that gap it closes by moving cash in before the low day (deposits, faster or
less-late payments, side income, savings), times the policy's `crisis` weight ($ per whole gap).

Savings for moving in (v0.6): before the moving-in day, money is worth its full weight up to the moving-in
threshold (the moving-in cost plus the finance-good bar, $1,750) and `surplus_money_share` of it beyond, judged
against the policy's projected cash on the moving-in day (`money_value`).

L reliefs against the floor (v0.7, §8.5): an L relief is worth only the part that takes L down toward the floor that
applies on the day it lands (everyday or event floor, §7.3), judged on the policy's current L (`floored`). In the
§7.10 variant, a routine relief that halves S is worth half the current S per use (`halving_value`).
"""
from . import costs, effects, stress
from . import game_calendar as cal
from . import time_demands

AVG_WORDS = 4325          # mean offer size from the size table (0.5 x 1,000 + 0.35 x 4,500 + 0.15 x 15,000)
MEAN_INTERRUPTION = 0.125 # mean share of work time lost to interruptions (uniform 0-25%)
MEAN_DAMAGE = 85          # mean pet-damage cost (uniform 20-150)


def context(cfg, st, p):
    """Numbers about the rest of the run that most effect estimates need."""
    days = range(st.day + 1, cfg["calendar"]["days"] + 1)
    weekday_paid, weekend_paid = p.get("weekday_paid_hours", 0), p.get("weekend_paid_hours", 0)
    paid = sum(weekend_paid if cal.is_weekend(d) else weekday_paid for d in days)
    book = 0.0 if st.book.finished else sum(
        p.get("book_weekend_hours", 0) if cal.is_weekend(d) else p.get("book_weekday_hours", 0) for d in days)
    book *= p.get("book_chance", 1.0)
    w = cfg["work"]
    hourly = w["throughput"]["standard"] * w["rate"]["standard_agency"] * w["net_factor"]
    jobs = [j["regular"] for j in st.log["jobs_delivered"]] + [j.offer.regular for j in st.jobs]
    kinds = [j.offer.kind for j in st.jobs]
    recent = st.log["paid_hours"][-7:]
    planned_recent = sum(weekend_paid if cal.is_weekend(d) else weekday_paid for d in range(max(1, st.day - 6), st.day + 1))
    t = weekday_paid + p.get("book_weekday_hours", 0)
    return {
        "D": len(days), "W": len(days) / 7, "paid": paid, "book": book, "hourly": hourly,
        "weekdays": sum(1 for d in days if not cal.is_weekend(d)),
        "saturdays": sum(1 for d in days if cal.weekday(d) == 6), "sundays": sum(1 for d in days if cal.weekday(d) == 7),
        "mondays": sum(1 for d in days if cal.weekday(d) == 1),
        "crunch_weeks_left": sum(1 for wk in cfg["her"]["crunch_weeks"] if wk * 7 > st.day),
        "single": st.single_project_days / st.workdays if st.workdays >= 3 else 0.6,
        "multi": st.multi_task_days / max(1, st.day) if st.day >= 3 else 0.5,
        "morning": min(cfg["day"]["morning_work_hours"], t) / t if t else 0.0,
        "evening": max(0.0, t - cfg["day"]["evening_after_hours"]) / t if t else 0.0,
        "short_days": 1.0 if weekday_paid <= 7 else 0.0,
        "regular": sum(1 for r in jobs if r) / len(jobs) if len(jobs) >= 3 else 0.4,
        "pe": sum(1 for k in kinds if k == "post_edit") / len(kinds) if len(kinds) >= 2 else 0.3,
        "idle": min(1.0, max(0.0, 1 - sum(recent) / planned_recent)) if planned_recent > 0 else 0.5,
        "her_evenings_left": 3 * len(days) / 7 if p.get("her") == "meet" else 1.5 * len(days) / 7,
        "pet_short": p.get("pet_care") != "meet",
        "max_extra": max(0.0, weekday_paid + p.get("extra_paid_hours", 0) - 8),
        "has_weekend_work": weekend_paid > 0,
        "weekday_paid": weekday_paid * sum(1 for d in days if not cal.is_weekend(d)),
        "days_from_14": sum(1 for d in days if d >= 14),
        "deficit_share": 1 - p.get("pet_meet_chance", 1.0) if p.get("pet_care") != "meet" else 0.0,
        "rush_days": 0.1 * len(days) + (3 if st.day < cfg["week5"]["urgent_commission"]["offer_day"] else 0),
        "leisure_share": leisure_share(cfg, st, p),
        "days": list(days), "sunday_days": [d for d in days if cal.weekday(d) == 7],
    }


def leisure_share(cfg, st, p):
    """Rough share of the rest of the run's days with at least 1 h of leisure, from the policy's own
    weekday plan (reading nook, v0.6): free hours after sleep, routines, lunch, paid work, book, pet care and
    her (3 evenings a week if it meets her needs), capped to 0..1."""
    her = cfg["her"]["evening_hours"] * (3 / 7 if p.get("her") == "meet" else 1 / 7)
    used = (p.get("sleep_hours", 8) + cfg["day"]["routine_hours"] + cfg["day"]["lunch_hours"]
            + p.get("weekday_paid_hours", 0) + p.get("book_weekday_hours", 0) * p.get("book_chance", 1.0)
            + time_demands.base_pet_need(cfg, st.day) + her)
    return min(1.0, max(0.0, 24 - used))


def floored(cfg, st, amount, days, kind="everyday"):
    """Expected L relief not wasted against the floor: on each day, the part of `amount` above that day's floor,
    judged on the current L (the player sees L; future L is unknown)."""
    idx = 0 if kind == "everyday" else 1
    return sum(min(amount, max(0.0, st.levels.long - stress.floors(cfg, d)[idx])) for d in days)


def halving_value(cfg, st):
    """§7.10 variant: what halving S once is worth, in stress points (judged on the current S)."""
    return (1 - cfg["experiment"]["halve_share"]) * st.levels.short


def marginal_throughput(cfg, st, bonus, kind_share):
    """Throughput gain after the cap, given what is already held (standard-job view)."""
    held = sum(effects.param(cfg, e, "bonus") for e in ("cat_tool", "second_monitor") if e in st.held)
    cap = effects.cap(cfg, "throughput")
    return max(0.0, min(cap, held + bonus) - min(cap, held)) * kind_share


def estimate(cfg, st, eid, p, c):
    """{money, stress, book, hours, risk} for one effect. Positive = good for the player."""
    par = lambda key: effects.param(cfg, eid, key)  # noqa: E731
    P, B, H, D, W = c["paid"], c["book"], c["hourly"], c["D"], c["W"]
    v = {"money": 0.0, "stress": 0.0, "book": 0.0, "hours": 0.0, "risk": 0.0}
    offer_net = AVG_WORDS * 0.11 * cfg["work"]["net_factor"]
    gain = {
        "deep_focus": lambda: c["single"] * par("single_bonus") - (1 - c["single"]) * par("multi_penalty"),
        "context_switcher": lambda: c["multi"] * par("multi_bonus") - (1 - c["multi"]) * par("single_penalty"),
        "morning_person": lambda: c["morning"] * par("morning_bonus") - c["evening"] * par("evening_penalty"),
        "night_owl": lambda: c["evening"] * par("evening_bonus") - c["morning"] * par("morning_penalty"),
        "pomodoro": lambda: c["short_days"] * par("short_day_bonus") - c["evening"] * par("evening_penalty"),
        "sunday_planning": lambda: par("bonus") * max(0.0, D - 7) / max(1, D),
    }.get(eid)
    if gain:
        g = gain()
        v["money"] += g * P * H
        if eid == "deep_focus":
            v["book"] += g * B
    if eid == "night_owl":   # v0.5: rush jobs add less S
        v["stress"] += par("rush_stress_reduction") * c["rush_days"]
    if eid == "sunday_planning":
        v["hours"] -= par("time_sunday") * c["sundays"]
    elif eid == "cat_tool":
        v["money"] += marginal_throughput(cfg, st, par("bonus"), 1.0) * P * H - effects.weekly_price(cfg, eid) * W
    elif eid == "termbase":
        v["money"] += marginal_throughput(cfg, st, par("bonus"), c["regular"]) * P * H - 3 * par("first_job_extra_hours") * H
    elif eid == "pe_veteran":
        v["money"] += (marginal_throughput(cfg, st, par("pe_bonus"), c["pe"])
                       - par("standard_efficiency_penalty") * (1 - c["pe"])) * P * H
        v["book"] -= par("book_penalty") * B
    elif eid == "direct_network":
        extra = cfg["offers"]["per_weekday_mean"] * cfg["clients"]["direct"]["share"] * c["weekdays"]
        v["money"] += extra * c["idle"] * offer_net * 1.4 - 0.3 * P / 8 * par("revision_hours") * H
    elif eid == "specialist_niche":
        v["money"] += par("standard_rate_bonus") * (1 - c["pe"]) * P * H
        v["money"] -= par("random_offer_drop") * (1 - c["regular"]) * P * H * max(c["idle"], 0.3)
    elif eid == "rush_specialist":
        extra = cfg["offers"]["per_weekday_mean"] * 0.7 * cfg["work"]["rush_share"] * c["weekdays"]
        v["money"] += extra * c["idle"] * offer_net * 1.4 + 0.12 * 0.1 * P * H
        v["stress"] -= par("rush_extra_stress") * 0.3 * D
    elif eid == "loyal_client":
        extra = sum(cfg["regular_clients"][k]["prob_per_week"] for k in "ABC") * (par("regular_job_multiplier") - 1) * W
        v["money"] += extra * c["idle"] * offer_net - par("regular_rate_penalty") * c["regular"] * P * H
    elif eid == "fast_invoicer":   # cash-flow value: crisis_value
        v["hours"] -= par("time_monday") * c["mondays"]
    elif eid == "side_class":
        v["money"] += par("saturday_income") * c["saturdays"]
        v["hours"] -= par("time_saturday") * c["saturdays"]
        v["stress"] -= 0 if c["has_weekend_work"] else -cfg["stress"]["short"]["no_paid_work_day"] * c["saturdays"]
    elif eid == "frugal_cooking":
        v["money"] += par("living_saving") * D
        v["hours"] -= par("time_daily") * D
    elif eid == "morning_pages":
        relief = effects.book_relief_per_hour(cfg, [eid])[0] + cfg["stress"]["short"]["book_hour"]
        v["stress"] += par("daily_relief") * D + floored(cfg, st, par("daily_long_relief"), c["days"]) + relief * B
        v["hours"] -= par("time_daily") * D
    elif eid == "long_walk":   # a walk alone each Sunday: -L (floored) and -S; the §7.10 variant halves S instead
        if effects.routine_halves(cfg):
            v["stress"] += halving_value(cfg, st) * c["sundays"]
        else:
            v["stress"] += par("short_relief") * c["sundays"] + floored(cfg, st, par("long_relief"), c["sunday_days"])
        v["hours"] -= par("time_sunday") * c["sundays"]
    elif eid == "boundaries":
        v["stress"] += par("daily_relief") * D + (par("leisure_relief_multiplier") - 1) * 2 * 3 * D
        v["money"] -= c["max_extra"] * 0.5 * c["weekdays"] * H
    elif eid == "shared_calendar":
        v["hours"] += 2 * c["crunch_weeks_left"]
    elif eid == "sunday_brunch":
        uses = c["crunch_weeks_left"] if p.get("her") == "meet" else 0.5 * W
        v["hours"] += (cfg["her"]["half_day_hours"] - par("half_day_hours")) * uses
        v["money"] -= effects.per_use_price(cfg, eid) * uses
        if effects.routine_halves(cfg):     # §7.10 variant: halves S the next night
            v["stress"] += halving_value(cfg, st) * uses
        elif c["sunday_days"]:              # -L per brunch, floored like a weekend relief
            v["stress"] += floored(cfg, st, par("long_relief"), c["sunday_days"]) / len(c["sunday_days"]) * uses
    elif eid == "quiet_company":
        evenings = c["her_evenings_left"] if B > 0 else 0
        v["hours"] += par("overlap_hours") * evenings
        v["stress"] -= 1.5 * par("overlap_hours") * evenings
    elif eid == "evening_walks":
        v["hours"] += par("overlap_hours") * c["her_evenings_left"] - par("extra_pet_care_hours") * D
    elif eid == "walk_routine":
        v["stress"] += par("pet_hour_relief") * time_demands.base_pet_need(cfg, st.day) * D
        v["risk"] -= (D / 3 if c["pet_short"] else 0.0)
    elif eid == "reading_aloud":
        book_days = D if B > 0 else 0
        v["hours"] += par("overlap_hours") * book_days
        v["stress"] += par("book_relief_extra") * B
        v["book"] -= par("overlap_speed_penalty") * par("overlap_hours") * book_days
    elif eid == "neighbor_sitter":   # a day's care once a week, paid back with help on Sunday
        need = time_demands.base_pet_need(cfg, st.day)
        v["hours"] += (need - par("help_hours_next_sunday")) * W + 0.5 * W   # + time moved off a busy day
        v["risk"] += W if c["pet_short"] else 0.0
    elif eid == "margin_notes":
        v["book"] += par("book_bonus") * B
        v["stress"] -= (-cfg["stress"]["short"]["book_hour"] - par("book_hour_relief")) * B
    elif eid == "writing_group":
        v["book"] += par("week_book_bonus") * B
        v["stress"] += 2.5 * W if B > 0 else 0.0
    # shop items (valued without their price)
    elif eid == "headphones":
        saved = par("interruption_reduction") * MEAN_INTERRUPTION
        v["money"] += saved * P * H
        v["book"] += saved * B
    elif eid == "coworking":
        saved = cfg["day"]["pet_interruption_share"] * par("pet_interruption_reduction") * MEAN_INTERRUPTION
        v["money"] += (par("bonus") + saved) * c["weekday_paid"] * H
        v["hours"] -= par("extra_pet_care_hours") * c["weekdays"]
    elif eid == "second_monitor":
        v["money"] += marginal_throughput(cfg, st, par("bonus"), 1 - c["pe"]) * P * H
    elif eid == "reading_nook":   # v0.6: -0.5 L on days with at least 1 h of leisure
        v["stress"] += floored(cfg, st, par("first_leisure_hour_long_relief"), c["days"]) * c["leisure_share"]
    elif eid == "puppy_class":
        classes = sum(1 for wk in par("saturday_weeks") if wk * 7 - 1 > st.day)
        v["hours"] += par("care_reduction") * c["days_from_14"] - par("time_saturday") * classes
        v["risk"] += c["days_from_14"] / 4 if c["pet_short"] else 0.0
    elif eid == "sturdy_toys":
        damage = c["deficit_share"] * D * cfg["costs"]["pet_damage_chance_per_deficit_day"] * MEAN_DAMAGE
        v["money"] += (1 - par("damage_factor")) * damage
    return v


# --- crisis risk (cash safety, v0.5) ------------------------------------------------------------

MEDIUM_LARGE_SHARE = 0.88   # share of offered words in medium and large jobs (size table)
PAY_LAG_DAYS = 10           # new work: ~3 days of work plus ~7 days to payment
CASH_EFFECTS = ("deposit_terms", "fast_invoicer", "invoice_reminders", "side_class", "frugal_cooking")


def mean_pay_days(cfg, offer):
    if offer.fixed == "story":
        return None
    if offer.regular and cfg["regular_clients"][offer.regular]["pay_days"] is not None:
        return cfg["regular_clients"][offer.regular]["pay_days"]
    c = cfg["clients"][offer.client]
    return (c["pay_days_min"] + c["pay_days_max"]) / 2


def daily_income(cfg, p, c):
    """Net $ a day of the policy's planned paid hours brings (average over the week)."""
    hours = (5 * p.get("weekday_paid_hours", 0) + 2 * p.get("weekend_paid_hours", 0)) / 7
    return hours * c["hourly"] * p.get("eff_margin", 0.8)


def cash_inflows(cfg, st, p, c):
    """{day: expected net $} from the money-owed list, the jobs in hand, and new work after a lag."""
    net = cfg["work"]["net_factor"]
    flows = {}
    for inv in st.invoices:
        flows[inv.expected_day] = flows.get(inv.expected_day, 0.0) + inv.amount
    in_hand = 0.0
    for job in st.jobs:
        days = mean_pay_days(cfg, job.offer)
        day = cfg["story_job"]["pay_day"] if days is None else round(job.deadline_day + days)
        flows[day] = flows.get(day, 0.0) + job.offer.gross * job.rate_multiplier * net - job.deposit
        in_hand += job.words_left / cfg["work"]["throughput"][job.kind]
    per_day = daily_income(cfg, p, c)
    hours_per_day = max(0.1, per_day / (c["hourly"] * p.get("eff_margin", 0.8)))
    start = st.day + PAY_LAG_DAYS + round(in_hand / hours_per_day)
    for day in range(start, cfg["calendar"]["days"] + 1):
        flows[day] = flows.get(day, 0.0) + per_day
    return flows


def expected_bill(cfg, st):
    row = next(r for r in cfg["costs"]["transformation_tier_probs"] if st.pet_deficit_before_bill <= r["max_deficit_days"])
    return sum(t * q for t, q in zip(cfg["costs"]["transformation_tiers"], costs.tier_probs(cfg, row)))


def cash_outflows(cfg, st, day):
    out = costs.daily_running_cost(cfg, day, effects.living_saving(cfg, st.held))
    out += sum(f["amount"] for f in cfg["costs"]["fixed"] if f["day"] == day) + costs.rent_due(cfg, day)
    if day == cfg["costs"]["transformation_day"]:
        out += expected_bill(cfg, st)
    if st.loan and st.loan["left"] > 0 and day == st.loan["due_day"]:
        out += st.loan["left"]
    if st.deferred_rent and day == st.deferred_rent["due_day"]:
        out += st.deferred_rent["amount"]
    return out


def projected_path(cfg, st, p, c):
    """{day: projected end-of-day cash} for the rest of the run."""
    flows = cash_inflows(cfg, st, p, c)
    cash, path = st.cash, {}
    for day in range(st.day + 1, cfg["calendar"]["days"] + 1):
        cash += flows.get(day, 0.0) - cash_outflows(cfg, st, day)
        path[day] = cash
    return path


def projected_low(cfg, st, p, c):
    """(lowest projected cash, its day) over the rest of the run."""
    low, low_day = st.cash, st.day
    for day, cash in projected_path(cfg, st, p, c).items():
        if cash < low:
            low, low_day = cash, day
    return low, low_day


# --- savings for moving in (v0.6, §8.5) ---------------------------------------------------------------

def moving_threshold(cfg):
    return cfg["moving_in"]["cost"] + cfg["endings"]["finance_good_min_value"]


def money_value(cfg, st, p, amount, c=None):
    """$ `amount` in the policy's money terms (before its money weight): full value up to the moving-in
    threshold on the moving-in day, `surplus_money_share` beyond it. Judged against the projected cash on that
    day; on or after it (or with moving in off), money keeps its full value."""
    m, share = cfg["moving_in"], p.get("surplus_money_share", 1.0)
    if not amount or share >= 1.0 or not m["enabled"] or st.day >= m["day"]:
        return amount
    c = c or context(cfg, st, p)
    start = projected_path(cfg, st, p, c).get(m["day"], st.cash)
    top = moving_threshold(cfg)

    def u(x):
        return x if x <= top else top + share * (x - top)
    return u(start + amount) - u(start)


def cash_lift(cfg, st, eid, p, c, days_to_low):
    """$ the effect moves in before the projected low day."""
    par = lambda key: effects.param(cfg, eid, key)  # noqa: E731
    income = daily_income(cfg, p, c)
    if eid == "deposit_terms":
        early = par("deposit_share") * MEDIUM_LARGE_SHARE * income * days_to_low
        later = (1 - par("deposit_share")) * MEDIUM_LARGE_SHARE * income * min(par("remainder_extra_days"), days_to_low) * 0.5
        return early - later
    if eid == "fast_invoicer":
        return cfg["clients"]["slow_agency"]["share"] * income * min(cfg["clients"]["slow_agency"]["pay_days_max"] - par("slow_pay_days"), days_to_low)
    if eid == "invoice_reminders":
        late = (cfg["clients"]["late_days_min"] + cfg["clients"]["late_days_max"]) / 2
        return cfg["clients"]["late_share"] * income * late * (1 - par("late_factor")) * min(1.0, days_to_low / 7)
    if eid == "side_class":
        return par("saturday_income") * sum(1 for d in range(st.day + 1, st.day + days_to_low + 1) if cal.weekday(d) == 6)
    if eid == "frugal_cooking":
        return par("living_saving") * days_to_low
    return 0.0


def crisis_value(cfg, st, eid, p, c):
    """Share of the policy's crisis gap (safety margin minus projected low) the effect closes."""
    margin = p.get("crisis_margin", 0)
    if eid not in CASH_EFFECTS or margin <= 0 or not p["value_weights"].get("crisis"):
        return 0.0
    low, low_day = projected_low(cfg, st, p, c)
    gap = max(0.0, margin - low)
    if gap <= 0:
        return 0.0
    lift = cash_lift(cfg, st, eid, p, c, low_day - st.day)
    return max(0.0, min(lift, gap)) / margin


def skip_value(cfg, p, st=None):
    """What skipping an offer is worth to the policy: the L relief (an event relief, floored today, v0.7), in its
    stress weight. Without a state: the full relief."""
    relief = cfg["effects"]["skip_long_relief"]
    if st is not None:
        relief = floored(cfg, st, relief, [st.day], "event")
    return relief * p["value_weights"]["stress_per_point"]


def price_now(cfg, st, eid):
    """A shop item's price over the rest of the run: one-off price plus the weekly price per week left."""
    weeks = -(-(cfg["calendar"]["days"] - st.day + 1) // 7)
    return effects.one_off_price(cfg, eid) + effects.weekly_price(cfg, eid) * weeks


def value(cfg, st, eid, p, shop=False):
    w = p["value_weights"]
    c = context(cfg, st, p)
    v = estimate(cfg, st, eid, p, c)
    total = (w["money"] * money_value(cfg, st, p, v["money"], c) + w["stress_per_point"] * v["stress"] + w["book_per_hour"] * v["book"]
             + w.get("hour", 0) * v["hours"] + w.get("risk", 0) * v["risk"])
    total += w.get("crisis", 0) * crisis_value(cfg, st, eid, p, c)
    only = p.get("category_only")
    if only and not shop and effects.category(cfg, eid) not in only:
        total = total * 0.05 - 1000   # grinder: efficiency/throughput/rate first, others only as a last resort
    return total
