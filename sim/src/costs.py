"""Costs (SIM_BASELINE.md §4): rent, living costs, pet food, vet, transformation bill, random costs."""
from .rng import stream, weighted_choice


def pet_food(cfg, day):
    c = cfg["costs"]
    mult = c["pet_food_growth_multiplier"] if day > c["pet_food_growth_day"] else 1.0
    return c["pet_food_per_day"] * mult


def daily_running_cost(cfg, day, living_saving=0.0):
    """Living costs + pet food at the daily average: the 'cost of a day' (cash runway, reserves)."""
    return cfg["costs"]["living_per_day"] - living_saving + pet_food(cfg, day)


# --- living costs as period purchases (`costs.living_schedule`; schedule A on since 2026-12-17) ---------------

def schedule(cfg):
    """The active living-cost schedule (a list of purchases), or None when living costs are taken daily."""
    ls = cfg["costs"].get("living_schedule") or {}
    return ls["variants"][ls["variant"]] if ls.get("enabled") else None


def purchases(items):
    """Expand a schedule into [(day, amount, label, groceries)]; an item gives `day` or a list of `days`."""
    out = []
    for item in items:
        for day in item.get("days", [item.get("day")]):
            out.append((day, item["amount"], item["label"], bool(item.get("groceries"))))
    return out


def schedule_total(items):
    return sum(amount for _, amount, _, _ in purchases(items))


def frugal_cut(cfg, items, amount, living_saving):
    """A grocery purchase's share of the frugal saving: the run's total saving (living_saving x days) spread over the
    grocery purchases by size, so the effect saves the same total over a full run as it does when taken daily."""
    groceries = sum(a for _, a, _, g in purchases(items) if g)
    return living_saving * cfg["calendar"]["days"] * amount / groceries


def living_items(cfg, day, living_saving=0.0):
    """The day's living-cost purchases: [(label, $)]. Daily mode: one 'living' item every day. Schedule mode: the
    purchases listed for the day (days outside the run fall back to the daily average)."""
    items = schedule(cfg)
    if items is None or not 1 <= day <= cfg["calendar"]["days"]:
        return [("living", cfg["costs"]["living_per_day"] - living_saving)]
    return [(label, amount - (frugal_cut(cfg, items, amount, living_saving) if groceries else 0.0))
            for d, amount, label, groceries in purchases(items) if d == day]


def running_cost(cfg, day, living_saving=0.0):
    """Living costs + pet food actually taken on `day` (the daily average when no schedule is on)."""
    return sum(a for _, a in living_items(cfg, day, living_saving)) + pet_food(cfg, day)


def cost_ahead(cfg, day, n_days, living_saving=0.0, include_today=False):
    """Cost of the next `n_days` days (living + pet food), for reserves. Daily mode: n_days x the cost of `day`
    (unchanged). Schedule mode: the purchases due, from today (morning decisions) or from tomorrow (after today's
    costs are paid); a fractional last day counts its share."""
    if schedule(cfg) is None:
        return n_days * daily_running_cost(cfg, day, living_saving)
    first, whole = (day if include_today else day + 1), int(n_days)
    total = sum(running_cost(cfg, d, living_saving) for d in range(first, first + whole))
    return total + (n_days - whole) * running_cost(cfg, first + whole, living_saving)


def runway_days(cfg, cash, day, living_saving=0.0):
    """Days of costs the cash covers, at the end of `day`. Daily mode: cash / the cost of a day (unchanged). Schedule
    mode: walk forward from tomorrow through the purchases due until the cash runs out (a partial day counts its
    share); after the run, days cost the daily average. Cash at or below 0 gives cash / the daily cost (<= 0).
    `living_schedule.runway: average` (the adopted reading, 2026-12-17) keeps cash / the daily cost while costs are taken in lumps."""
    average = cfg["costs"].get("living_schedule", {}).get("runway", "purchases") == "average"
    if schedule(cfg) is None or average or cash <= 0:
        return cash / daily_running_cost(cfg, day, living_saving)
    left, d, days = cash, day + 1, 0.0
    while d <= cfg["calendar"]["days"]:
        cost = running_cost(cfg, d, living_saving)
        if cost >= left:
            return days + left / cost
        left, days, d = left - cost, days + 1, d + 1
    return days + left / daily_running_cost(cfg, d, living_saving)


def living_saved(cfg, first_day, last_day, living_saving):
    """$ the frugal saving takes off living costs on days first_day..last_day (daily: living_saving per day)."""
    items = schedule(cfg)
    if items is None or not living_saving:
        return living_saving * max(0, last_day - first_day + 1)
    return sum(frugal_cut(cfg, items, a, living_saving) for d, a, _, g in purchases(items) if g and first_day <= d <= last_day)


def scheduled_costs(cfg, day, living_saving=0.0):
    """Known, fixed costs for a day (excluding rent, which lifelines can defer): [(label, $)]."""
    items = living_items(cfg, day, living_saving) + [("pet food", pet_food(cfg, day))]
    items += [(f["label"], f["amount"]) for f in cfg["costs"]["fixed"] if f["day"] == day]
    return items


def rent_due(cfg, day):
    return cfg["costs"]["rent"] if day in cfg["costs"]["rent_days"] else 0


def tier_probs(cfg, row):
    """A row's tier odds, with the two higher tiers scaled by transformation_odds_scale."""
    scale = cfg["costs"]["transformation_odds_scale"]
    probs = [row["probs"][0]] + [p * scale for p in row["probs"][1:]]
    probs[0] = max(0.0, 1 - sum(probs[1:]))
    return probs


def transformation_bill(cfg, seed, deficit_days):
    c = cfg["costs"]
    rng = stream(seed, "transformation")
    for row in c["transformation_tier_probs"]:
        if deficit_days <= row["max_deficit_days"]:
            return weighted_choice(rng, c["transformation_tiers"], tier_probs(cfg, row))
    return c["transformation_tiers"][-1]


def random_costs(cfg, seed, day, pet_deficit_weight, damage_factor=1.0):
    """Random small costs from events, plus pet damage on care-deficit days. [(label, $)]."""
    c, rng = cfg["costs"], stream(seed, "costs", day)
    items = []
    event_roll, event_amount = rng.random(), rng.uniform(c["random_cost_min"], c["random_cost_max"])
    damage_roll, damage_amount = rng.random(), rng.uniform(c["random_cost_min"], c["random_cost_max"])
    if event_roll < c["random_cost_chance_per_day"]:
        items.append(("random event", event_amount))
    chance = min(1.0, c["pet_damage_chance_per_deficit_day"] * pet_deficit_weight * damage_factor)
    if pet_deficit_weight > 0 and damage_roll < chance:
        items.append(("pet damage", damage_amount))
    return items
