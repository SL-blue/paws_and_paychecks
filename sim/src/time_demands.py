"""Time demands (SIM_BASELINE.md §3.8, §7.7-7.8, v0.5): the relationship (evenings with her), pet care,
the week-5 fixed events, and the strain high stress puts on both (tense evenings, an unsettled creature).
Effects that change them (shared calendar, brunch, puppy class, ...) pass their numbers in."""
from . import game_calendar as cal


def her_available_evening(cfg, day, crunch_evenings=None):
    h = cfg["her"]
    if cal.is_weekend(day):
        return False
    if day == cfg["week5"]["her_deadline_evening"]["day"]:   # her deadline evening: she asked him to be there
        return True
    if cal.week_of(day) in h["crunch_weeks"]:
        evenings = h["crunch_evenings"] if crunch_evenings is None else crunch_evenings
    else:
        evenings = h["weekday_evenings"]
    return cal.weekday(day) in evenings


def count_her_time(cfg, day, hours, half_day_hours=None, crunch_evenings=None):
    """Classify a day's time with her: ('evening'|'half_day'|None)."""
    h = cfg["her"]
    half = h["half_day_hours"] if half_day_hours is None else half_day_hours
    if cal.is_weekend(day):
        if hours >= half - 1e-9:
            return "half_day"
        return "evening" if hours >= h["evening_hours"] - 1e-9 else None
    if her_available_evening(cfg, day, crunch_evenings) and hours >= h["evening_hours"] - 1e-9:
        return "evening"
    return None


def week_met(cfg, evenings, half_days):
    h = cfg["her"]
    return evenings >= h["evenings_needed"] or (evenings >= h["evenings_with_half_day"] and half_days >= 1)


def base_pet_need(cfg, day):
    need = 0.0
    for row in cfg["pet"]["care_hours"]:
        if day >= row["from_day"]:
            need = row["hours"]
    return need


def pet_care_need(cfg, day, change=0.0, morning_stress=0.0):
    """Daily pet-care need in hours: the stage's need, effect changes (never below 0), plus the
    week-5 illness care and the unsettled creature's extra need at high stress (§7.7)."""
    return max(0.0, base_pet_need(cfg, day) + change) + illness_care(cfg, day) + strain(cfg, morning_stress)["pet_extra_hours"]


# --- week 5 (§3.8) and strain (§7.7) ------------------------------------------------------------

def ill(cfg, day):
    first, last = cfg["week5"]["illness"]["care_days"]
    return first <= day <= last


def illness_care(cfg, day):
    return cfg["week5"]["illness"]["extra_care_hours"] if ill(cfg, day) else 0.0


def event_hours(cfg, day):
    """Fixed-event hours that day (the vet visit)."""
    i = cfg["week5"]["illness"]
    return i["vet_visit_hours"] if day == i["vet_visit_day"] else 0.0


def broken_night(cfg, day):
    i = cfg["week5"]["illness"]
    return i["broken_night_hours"] if day == i["broken_night_day"] else 0.0


NO_STRAIN = {"tense_chance": 0.0, "pet_extra_hours": 0.0}


def strain(cfg, morning_stress):
    """The strain tier for total stress T at the start of the day: tense-evening chance, extra care."""
    tier = NO_STRAIN
    for row in cfg["strain"]["tiers"]:
        if morning_stress > row["above"]:
            tier = row
    return tier


def obligations(cfg, plan, day):
    """A day's planned obligations in hours (busy-day rule, §7.2): paid work + book + pet care + her +
    fixed events (the vet visit). Each is the planned amount; overlaps are not netted, and effect time
    (classes, admin) is not an obligation."""
    pet = 0.0 if plan.sitter else plan.pet_hours
    return plan.paid_hours + plan.book_hours + pet + plan.her_hours + event_hours(cfg, day)
