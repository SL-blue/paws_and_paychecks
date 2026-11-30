"""Stress v0.7 (SIM_BASELINE.md §7): two layers, short-term S and long-term L. Total T = min(max, S + L).

One day, in order (`end_of_day`):
 0. The L floor's drift (v0.7, §7.3): until day 35, if L is below the everyday floor (25), it first
    drifts back up by `drift_per_day`, at most to 25.
 1. S changes by the day's drivers (`short_delta`): work, a busy day, sleep, deadlines, rush,
    interruptions, leisure, her, book, effects, and the day's S events (the creature falls ill, a late
    payment, a tense evening), which the engine collects like the L events.
 2. L loads: the day's situation (runway, rent, the loan, her crunch, pet deficits) and every positive
    L event (a late payment, the illness, ...).
 3. Conversion (§7.4): if S > threshold, a share of the excess moves from S to L; if S has been
    above the sustained level for N days in a row, L grows from the Nth day on. Together they add at
    most `daily_cap` to L per day ("too much" first; S keeps what didn't move).
 4. Everyday L reliefs (payments, capped per day; her good week; brunch; the L effects; the calm day
    when the day ends with S below the calm level) can't take L below the everyday floor.
 5. Event L reliefs (milestones, the good day, rent paid, the loan repaid, support, ...) can't take L
    below the event floor.
Floors (§7.3): days 1-35 everyday 25 / event 15; from day 36 everyday 10 / event 0, no drift. A relief that
meets its floor is partly or fully "wasted"; `Levels.reliefs` keeps, per label, how much was offered and
how much applied. Every L event label must be in LOADS-or-positive, EVERYDAY or EVENT (checked).
The day's T is recorded here (before sleep). Then the night's sleep lowers S by a share
(`sleep_recovery`; v0.6: an extra share when S is very high, "exhausted sleep"; v0.7 variant: S may first be
halved, §7.10), so the next morning starts lower; efficiency and illness use that morning T.
"""
from dataclasses import dataclass, field

# v0.7 (§7.3): the two kinds of L relief. Negative deltas with these labels are reliefs; positive deltas are loads.
EVERYDAY = {"payment", "her_good_week", "brunch", "morning_pages", "long_walk", "reading_nook", "calm_day"}
EVENT = {"book_milestone", "good_day", "rent_paid", "pet_bill_paid", "loan_repaid", "relief_evening", "skip",
         "support_she", "support_creature"}


@dataclass
class ShortDay:
    """What happened to S on a day. Effects arrive as plain numbers."""
    paid_hours: float = 0.0          # incl. hours that "count as paid hours" (Saturday class)
    sleep_cut: float = 0.0
    short_night_streak: int = 0      # consecutive short nights including tonight (0 if not short)
    deadlines_tomorrow: int = 0      # non-rush jobs due tomorrow with work remaining
    rush_deadlines_tomorrow: int = 0
    rush_in_progress: bool = False
    rush_extra: float = 0.0          # extra S/day while a rush job is in progress (rush specialist +, night owl -)
    obligations: float = 0.0         # planned hours: paid + book + pet care + her + fixed events (busy-day rule)
    bad_interruption: bool = False
    leisure_hours: float = 0.0       # free time (not her), already capped at day.leisure_hours_cap
    leisure_multiplier: float = 1.0
    her_hours: float = 0.0           # time with her, without the quiet-company overlap
    her_crunch_evening: bool = False # a weekday evening in her crunch weeks (she's stressed too: less relief)
    book_hours: float = 0.0          # book hours with the normal relief
    book_relief_per_hour: float = None  # None = config default (effects may change it)
    overlap_hours: float = 0.0       # quiet-company hours: book with her
    overlap_relief: float = 0.0      # relief per overlap hour (positive)
    session_hours: float = 0.0       # writing-group session hours (book hours with their own relief)
    session_relief_per_hour: float = 0.0
    extra_relief: float = 0.0        # from effects (positive number = less S)
    events: float = 0.0              # sum of the day's S events (pet ill, late payment, tense evening)
    no_paid_relief: bool = True      # a day with no paid work relieves S (False in the §7.10 variant: it halves S instead)


@dataclass
class LongDay:
    """The situation at the end of a day, as far as L is concerned."""
    runway_days: float = 99.0        # cash / cost of a day
    rent_due_soon_short: bool = False   # rent due within the window and cash below it
    loan_open: bool = False
    crunch_week: bool = False        # her crunch weeks
    pet_deficit: float = 0.0         # today's pet-care deficit weight (0 = care was enough)
    extra_relief: float = 0.0        # unlabeled effect relief, positive = less L (tests; the engine labels its effects)
    events: list = field(default_factory=list)   # [(label, delta L)] collected during the day, effect reliefs included
    day: int = 1                     # the day (the floor depends on it)


@dataclass
class Levels:
    short: float
    long: float
    cap: float                       # stress.max from the config
    sustained_streak: int = 0        # days in a row ending with S above the sustained level
    conversions: int = 0             # days with an S -> L conversion ("too much")
    converted: float = 0.0           # S moved into L, in total
    cap_hits: int = 0                # days on which the daily conversion cap limited L's gain
    reliefs: dict = field(default_factory=dict)   # v0.7: label -> [times, times wasted (partly), offered, applied]
    drifted: float = 0.0             # v0.7: L added by the floor's drift, in total

    @property
    def total(self):
        return min(self.cap, self.short + self.long)


def clamp(cfg, x):
    return min(cfg["stress"]["max"], max(0.0, x))


def leisure_relief(cfg, hours, multiplier=1.0):
    """S relief (positive) of free time: the first hours relieve more than later ones."""
    s = cfg["stress"]["short"]
    first = min(hours, s["leisure_first_hours"])
    later = max(0.0, hours - s["leisure_first_hours"])
    return -(first * s["leisure_first_hour"] + later * s["leisure_later_hour"]) * multiplier


def short_delta(cfg, d: ShortDay):
    s = cfg["stress"]["short"]
    delta = max(0.0, d.paid_hours - s["per_work_hour_beyond"]) * s["work_hour_over"]
    delta += d.sleep_cut * s["sleep_cut_hour"]
    if d.short_night_streak > 1:
        delta += s["consecutive_short_night"]
    delta += d.deadlines_tomorrow * s["deadline_tomorrow"] + d.rush_deadlines_tomorrow * s["deadline_tomorrow_rush"]
    delta += max(0.0, s["rush_in_progress"] + d.rush_extra) if d.rush_in_progress else 0
    delta += max(0.0, d.obligations - s["busy_day_threshold"]) * s["busy_day_hour"]
    delta += s["bad_interruption"] if d.bad_interruption else 0
    delta -= leisure_relief(cfg, d.leisure_hours, d.leisure_multiplier)
    delta += d.her_hours * (s["her_crunch_hour"] if d.her_crunch_evening else s["her_hour"])
    book_relief = -s["book_hour"] if d.book_relief_per_hour is None else d.book_relief_per_hour
    delta -= d.book_hours * book_relief
    delta -= d.overlap_hours * d.overlap_relief
    delta -= d.session_hours * d.session_relief_per_hour
    delta += s["no_paid_work_day"] if d.paid_hours <= 0 and d.no_paid_relief else 0
    delta -= d.extra_relief
    return delta + d.events


def situation_load(cfg, d: LongDay):
    """+L from the day's situation (runway, rent, the loan, her crunch, pet deficits)."""
    lg = cfg["stress"]["long"]
    delta = 0.0
    if d.runway_days < lg["runway_very_low_days"]:
        delta += lg["runway_very_low"]
    elif d.runway_days < lg["runway_low_days"]:
        delta += lg["runway_low"]
    delta += lg["rent_due"] if d.rent_due_soon_short else 0
    delta += lg["loan_open"] if d.loan_open else 0
    delta += lg["her_crunch_day"] if d.crunch_week else 0
    return delta + lg["pet_deficit_day"] * d.pet_deficit


def long_parts(cfg, d: LongDay):
    """(loads, everyday reliefs [(label, delta)], event reliefs [(label, delta)]). Payments are summed and capped
    per day into one "payment" relief; an unlabeled `extra_relief` counts as an everyday relief."""
    loads = situation_load(cfg, d) + sum(v for _, v in d.events if v > 0)
    everyday, event = [], []
    payments = sum(v for label, v in d.events if label == "payment" and v < 0)
    if payments < 0:
        everyday.append(("payment", max(payments, -cfg["stress"]["long"]["payment_relief_max"])))
    for label, v in d.events:
        if v >= 0 or label == "payment":
            continue
        if label in EVERYDAY:
            everyday.append((label, v))
        elif label in EVENT:
            event.append((label, v))
        else:
            raise ValueError(f"L relief {label!r} is neither everyday nor event (stress.EVERYDAY / EVENT)")
    if d.extra_relief:
        everyday.append(("effects", -d.extra_relief))
    return loads, everyday, event


def long_delta(cfg, d: LongDay):
    """Δ L from the day's situation and events before any floor (payment relief capped per day)."""
    loads, everyday, event = long_parts(cfg, d)
    return loads + sum(v for _, v in everyday + event)


def floors(cfg, day):
    """(everyday floor, event floor) for reliefs on `day` (§7.3)."""
    f = cfg["stress"]["floor"]
    if day <= f["until_day"]:
        return f["everyday"], f["event"]
    return f["late_everyday"], f["late_event"]


def drift(cfg, lv: Levels, day):
    """Until day 35, L below the everyday floor drifts back up toward it (§7.3)."""
    f = cfg["stress"]["floor"]
    if day <= f["until_day"] and lv.long < f["everyday"]:
        up = min(f["drift_per_day"], f["everyday"] - lv.long)
        lv.long += up
        lv.drifted += up


def apply_relief(lv: Levels, label, delta, floor):
    """Lower L by -delta, but not below `floor` (a relief never raises L). Records offered vs. applied."""
    new = max(min(lv.long, floor), lv.long + delta)
    applied = lv.long - new
    rec = lv.reliefs.setdefault(label, [0, 0, 0.0, 0.0])
    rec[0] += 1
    rec[1] += applied < -delta - 1e-9
    rec[2] += -delta
    rec[3] += applied
    lv.long = new


def convert(cfg, lv: Levels):
    """§7.4: too much S moves into L; S high for too long adds L. L gains at most `daily_cap` a day
    from both rules together: "too much" is applied first and moves only what fits under the cap
    (S keeps the rest); the sustained rule gets what is left of the cap."""
    c = cfg["stress"]["conversion"]
    room = c["daily_cap"]
    excess = lv.short - c["threshold"]
    wanted = 0.0
    if excess > 0:
        wanted = excess * c["share"]
        moved = min(wanted, room)
        lv.short -= moved
        lv.long = clamp(cfg, lv.long + moved)
        lv.conversions += 1
        lv.converted += moved
        room -= moved
    lv.sustained_streak = lv.sustained_streak + 1 if lv.short > c["sustained_level"] else 0
    if lv.sustained_streak >= c["sustained_days"]:
        wanted += c["sustained_per_day"]
        lv.long = clamp(cfg, lv.long + min(c["sustained_per_day"], room))
    if wanted > c["daily_cap"] + 1e-9:
        lv.cap_hits += 1


def end_of_day(cfg, lv: Levels, short: ShortDay, long: LongDay):
    """Apply one day to the levels (steps 0-5 of the module docstring). Returns the day's T."""
    drift(cfg, lv, long.day)
    lv.short = clamp(cfg, lv.short + short_delta(cfg, short))
    loads, everyday, event = long_parts(cfg, long)
    lv.long = clamp(cfg, lv.long + loads)
    convert(cfg, lv)
    lg = cfg["stress"]["long"]
    if lv.short < lg["calm_day_below"]:
        everyday.append(("calm_day", lg["calm_day"]))
    every_floor, event_floor = floors(cfg, long.day)
    for label, delta in everyday:
        apply_relief(lv, label, delta, every_floor)
    for label, delta in event:
        apply_relief(lv, label, delta, event_floor)
    lv.long = clamp(cfg, lv.long)
    return lv.total


def sleep_share(cfg, short, sleep_hours):
    """Share of S the night removes: more with a full night, plus the exhausted-sleep extra when S is
    above its level at bedtime (v0.6; the two shares add)."""
    s = cfg["stress"]["short"]
    full = sleep_hours >= cfg["day"]["default_sleep_hours"] - 1e-9
    share = s["sleep_recovery_full"] if full else s["sleep_recovery_short"]
    if short > s["exhausted_sleep_above"]:
        share += s["exhausted_sleep_extra"]
    return min(1.0, share)


def sleep_recovery(cfg, lv: Levels, sleep_hours, halve=False):
    """The night: S falls by a share (`sleep_share`, judged on S at bedtime). v0.7 variant (§7.10): with `halve`,
    S is first multiplied by `experiment.halve_share` (a routine relief that clears his head)."""
    share = sleep_share(cfg, lv.short, sleep_hours)
    if halve:
        lv.short *= cfg["experiment"]["halve_share"]
    lv.short *= 1 - share


def efficiency(cfg, total_stress):
    s = cfg["stress"]
    return 1.0 - max(0.0, total_stress - s["efficiency_threshold"]) * s["efficiency_per_point"]


def illness_possible(cfg, high_streak):
    return high_streak >= cfg["stress"]["illness_after_days"]
