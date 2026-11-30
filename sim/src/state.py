"""The run state, plus the per-day log the metrics are computed from.

Visibility: policies receive this object but may only read what a player sees: cash, debts,
stress (S, L and T), held effects, accepted jobs, invoice `expected_day`s, the book, the calendar and
config numbers. Never `Invoice.arrival_day` or the offer stream (only greedy-optimal gets
that, explicitly, through `Policy.start`).
"""
from collections import Counter
from dataclasses import dataclass, field

from .book import Book
from .stress import Levels


@dataclass
class Plan:
    paid_hours: float = 0.0
    book_hours: float = 0.0
    pet_hours: float = 0.0       # pet care the policy intends to give (overlaps count toward it)
    her_hours: float = 0.0
    sleep_hours: float = 8.0
    coworking: bool = False
    sitter: bool = False         # the neighbor covers today's pet care
    writing_session: bool = False   # a writing-group session tonight (2 book hours, not with her)
    her_slip: bool = False       # imperfect careful skipped a planned evening with her today
    pet_slip: bool = False       # imperfect careful dropped some pet care today


def new_log():
    return {
        "cash": [], "cash_pre_lifeline": [], "stress": [], "short": [], "long": [], "paid_hours": [], "book_hours": [],
        "effect_mult": [], "payments": [], "costs": Counter(), "offers_by_source": Counter(),
        "picks": [], "rel_weeks": [], "pet_deficit_days": 0, "illness_days": 0, "crisis_days": [],
        "offers_seen": 0, "offers_accepted": 0, "jobs_delivered": [], "cap_hits": Counter(),
        "shop_buys": [], "pool_exhausted": 0, "regular_jobs": Counter(), "synergy_days": Counter(),
        "her_skipped_weeks": set(), "effect_time_hours": 0.0, "overlap_hours": Counter(),
        "long_events": Counter(), "skips": [], "slips": Counter(),
        # v0.5
        "short_events": Counter(), "value": [], "obligations": [], "tense_days": [], "unsettled_days": 0,
        "her_weeks_lost_to_tense": 0, "week5": {}, "crisis_causes": {}, "traps": {}, "goal_lost": {},
        "late_days": [], "deficit_day_list": [],
        # v0.6
        "support": {}, "warning_day": None, "warning_response": False, "relief_evening": False,
        "move_in": {"open": False, "moved": False, "cash": None},
        # v0.7
        "missed_deadline_days": [], "her_days": [], "good_day": False, "period": None, "halvings": 0,
    }


@dataclass
class State:
    seed: int
    cash: float
    levels: Levels
    book: Book
    day: int = 0
    loan: dict = None                 # her loan: amount, left, day, due_day, (repaid_day)
    deferred_rent: dict = None
    rent_paid_today: float = 0.0
    high_stress_streak: int = 0
    short_night_streak: int = 0
    long_events: list = field(default_factory=list)   # today's L events [(label, delta)], cleared nightly
    short_events: list = field(default_factory=list)  # today's S events [(label, delta)], cleared nightly
    morning_stress: float = 0.0       # T at the start of today (slips)
    morning_strain: float = 0.0       # what the strain tiers read today: T, or L during the §7.10 period (v0.7)
    late_noticed_today: int = 0       # payments noticed late today
    deferred_paid_today: bool = False # today's flags for crisis causes (failure.py); reset nightly
    ill_today: bool = False
    repaid_today: bool = False
    weekly_states: dict = field(default_factory=dict)   # weekly trap states, set at each week's end
    # v0.6: support, early warning, moving in
    warning_day: int = None           # day L first passed the early-warning level (visible: the warning sign)
    support_evening_day: int = None   # the evening she steps in (the day after "she notices", or the period's first)
    support_evening_kind: str = None  # "she" (she notices) / "period" (the §7.10 period's first evening)
    # v0.7 (§7.10 variant)
    halve_tonight: bool = False       # S is halved tonight (a routine relief)
    halve_next_night: bool = False    # ...tomorrow night (brunch)
    period_days: set = field(default_factory=set)   # the "held together" period's days
    period_suspends: tuple = ()       # what reads L instead of T during it
    pending_long: list = field(default_factory=list)    # L events queued for tomorrow (support reliefs)
    pending_short: list = field(default_factory=list)   # S events queued for tomorrow
    moved_in: bool = False
    stress_today: float = 0.0         # today's T as recorded at the end of the day
    last_sleep_cut: float = 0.0
    jobs: list = field(default_factory=list)          # accepted, not yet delivered
    invoices: list = field(default_factory=list)      # delivered / receivable, not yet paid
    completed_jobs: int = 0
    late_jobs: int = 0
    reputation_until: dict = field(default_factory=dict)   # rep key -> last cool day
    story_declined: bool = False
    story_decision: str = None        # "taken" / "declined" / "forced" once offered
    urgent_decision: str = None       # client C's week-5 urgent commission: "taken" / "declined" / "forced"
    lost_clients: set = field(default_factory=set)         # regular clients whose offers stopped (C, if declined)
    termbase_clients: set = field(default_factory=set)     # regular clients already set up in the termbase
    held: list = field(default_factory=list)          # effect ids, in pick order
    effect_day: dict = field(default_factory=dict)    # effect id -> day acquired
    subscriptions: dict = field(default_factory=dict)  # effect id -> next charge day
    lifelines_used: list = field(default_factory=list)
    parents_day: int = None
    parents_reason: str = None        # "loan" / "floor"
    week_evenings: float = 0     # evening credit this week (a tense evening counts half)
    week_half_days: float = 0
    week_tense_lost: float = 0.0      # evening credit lost to tense evenings this week
    her_deadline_missed: bool = False # her deadline evening (day 32) missed
    rel_missed_streak: int = 0
    pet_deficit_weighted: float = 0.0    # deficit days, weighted (walk routine doubles skipped walks)
    pet_deficit_before_bill: float = 0.0
    sitter_week: int = 0              # last week the neighbor was used
    sitter_help_due: float = 0.0      # hours of help owed to the neighbor next Sunday
    week_slip_used: int = 0           # last week imperfect careful accepted a job that didn't fit
    writing_week: int = 0             # last week with a writing-group session
    # observable history used by policies to value effects
    workdays: int = 0
    single_project_days: int = 0
    multi_task_days: int = 0
    effect_offer_count: int = 0
    log: dict = field(default_factory=new_log)

    @property
    def stress(self):
        """Total stress T right now (the morning value during the day). What efficiency uses."""
        return self.levels.total

    def reacting(self, kind):
        """True if today is a "held together" day and `kind` (efficiency / illness / strain / support) reads L."""
        return self.day in self.period_days and kind in self.period_suspends

    def level_for(self, kind):
        """The stress level `kind` reacts to right now: L during the period, else T."""
        return self.levels.long if self.reacting(kind) else self.levels.total

    def add_long(self, label, delta):
        self.long_events.append((label, delta))

    def add_short(self, label, delta):
        self.short_events.append((label, delta))

    @property
    def parents(self):
        return self.parents_day is not None

    @property
    def debt(self):
        loan = self.loan["left"] if self.loan else 0.0
        return loan + (self.deferred_rent["amount"] if self.deferred_rent else 0.0)

    def cap_hit(self, category, hit):
        if hit:
            self.log["cap_hits"][category] += 1

    def record_payment(self, day, invoice, amount):
        delay = day - invoice.delivered_day if invoice.source == "job" else None
        self.log["payments"].append({"day": day, "amount": amount, "source": invoice.source, "delay": delay})

    def receivables(self):
        return sum(inv.amount for inv in self.invoices)
