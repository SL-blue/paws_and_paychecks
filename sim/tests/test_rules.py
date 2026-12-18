"""Unit tests for the economy rules (spec v0.7): payments, regular clients and fixed jobs, costs,
two-layer stress and conversion (with its daily cap), effects (stacking, caps, synergies, skip, shop), lifelines,
the loan and the parents' ending, money tiers and endings, book, policies (imperfect careful), and v0.5's
week-5 events, new S drivers, strain on her and the creature, effect reworks, the crisis-risk valuation,
the feedback measure and the failure-analysis bookkeeping."""
import re
from pathlib import Path

import pytest

from sim.src import (analysis, book, costs, effect_value, effects, engine, failure, lifelines, metrics, offers, payments,
                     policies, stress, time_demands)
from sim.src import game_calendar as cal
from sim.src.config import get_path, load_economy, load_policies, with_overrides
from sim.src.payments import Invoice

NO_TERMS = {"slow_pay_days": None, "late_factor": 1.0, "regular_faster": 0}


@pytest.fixture
def cfg():
    return load_economy()


@pytest.fixture
def daily_cfg(cfg):
    """The economy with living costs taken daily ($48 every day), as in rounds 1-8."""
    return with_overrides(cfg, {"costs.living_schedule.enabled": False})


def make_offer(client="standard_agency", kind="standard", words=1000, regular=None, fixed=None, size="small",
               rush=False, job_id="j1", rate=0.10):
    return offers.Offer(id=job_id, day=1, client=client, kind=kind, rush=rush, words=words, rate=rate,
                        deadline_day=5, size=size, regular=regular, fixed=fixed,
                        rolls={"drop": 0.9, "niche": 0.9, "large": 0.9, "extra": 0.9})


def make_job(late=False, **kw):
    job = offers.Job(offer=make_offer(**kw), accepted_day=1, words_left=0)
    job.late = late
    return job


def new_state(cfg, cash=1000):
    st = engine.new_state(with_overrides(cfg, {"start.cash": cash}), seed=1)
    st.invoices = []
    return st


def no_floor(cfg):
    """The L floor switched off (v0.7), for tests of the plain stress arithmetic."""
    return with_overrides(cfg, {"stress.floor.everyday": 0, "stress.floor.event": 0, "stress.floor.late_everyday": 0,
                                "stress.floor.late_event": 0})


def invoice(cfg, seed=1, day=10, gross=100, terms=NO_TERMS, **kw):
    return payments.make_invoice(cfg, seed, make_job(**kw), day, gross, terms)


# --- calendar --------------------------------------------------------------------------------

def test_calendar_day1_is_monday_and_working_days_skip_weekends():
    assert cal.weekday(1) == 1 and cal.is_weekend(6) and cal.is_weekend(7)
    assert cal.add_working_days(5, 1) == 8   # Friday + 1 working day = Monday
    assert cal.week_of(29) == 5 and cal.week_of(35) == 5


# --- payment timing --------------------------------------------------------------------------

@pytest.mark.parametrize("client,lo,hi", [("direct", 2, 3), ("standard_agency", 7, 7), ("slow_agency", 14, 14)])
def test_payment_delay_by_client_type(cfg, client, lo, hi):
    no_late = with_overrides(cfg, {"clients.late_share": 0.0})
    for i in range(30):
        inv = invoice(no_late, seed=i, client=client, job_id=f"j{i}")
        assert lo <= inv.arrival_day - 10 <= hi and inv.arrival_day == inv.expected_day


@pytest.mark.parametrize("regular,client,days", [("A", "standard_agency", 5), ("C", "slow_agency", 10)])
def test_regular_clients_pay_faster(cfg, regular, client, days):
    no_late = with_overrides(cfg, {"clients.late_share": 0.0})
    assert invoice(no_late, regular=regular, client=client).expected_day == 10 + days


def test_net_factor_and_late_delivery_penalty(cfg):
    assert invoice(cfg, gross=1000).amount == pytest.approx(780)
    assert invoice(cfg, gross=1000, late=True).amount == pytest.approx(780 * 0.8)


def test_late_payments_share_and_size(cfg):
    extra = [invoice(cfg, seed=s, job_id=f"x{s}") for s in range(4000)]
    lates = [inv.arrival_day - inv.expected_day for inv in extra if inv.arrival_day > inv.expected_day]
    assert 0.17 < len(lates) / len(extra) < 0.23
    assert min(lates) >= 3 and max(lates) <= 7


def test_invoice_reminders_halve_lateness_rounded_up(cfg):
    terms = dict(NO_TERMS, late_factor=0.5)
    pairs = [(invoice(cfg, seed=s, job_id=f"x{s}"), invoice(cfg, seed=s, job_id=f"x{s}", terms=terms)) for s in range(300)]
    for full, half in pairs:
        late = full.arrival_day - full.expected_day
        assert half.arrival_day - half.expected_day == (late + 1) // 2


def test_fast_invoicer_and_steady_hands_terms(cfg):
    no_late = with_overrides(cfg, {"clients.late_share": 0.0})
    fast = dict(NO_TERMS, slow_pay_days=7)
    assert invoice(no_late, client="slow_agency", terms=fast).expected_day == 17
    assert invoice(no_late, client="slow_agency", terms=fast).amount == pytest.approx(78)   # no fee in v0.3
    steady = dict(NO_TERMS, regular_faster=2)
    assert invoice(no_late, regular="A", terms=steady).expected_day == 13


def test_fixed_jobs_pay_on_schedule(cfg):
    story = payments.make_invoice(cfg, 1, make_job(fixed="story", regular="A"), 20, 1000, NO_TERMS)
    assert story.arrival_day == story.expected_day == 33
    day1 = payments.make_invoice(cfg, 1, make_job(fixed="day1", regular="B", client="direct"), 2, 100, NO_TERMS)
    assert day1.arrival_day == 4


def test_deposit_is_deducted_from_the_invoice(cfg):
    job = make_job(size="large", words=10000)
    dep = payments.deposit(cfg, job.offer, 0.3, 1.0)
    inv = payments.make_invoice(cfg, 1, job, 10, job.offer.gross, NO_TERMS, already_paid=dep)
    assert dep == pytest.approx(1000 * 0.78 * 0.3) and inv.amount == pytest.approx(1000 * 0.78 * 0.7)


def test_pre_move_receivables_arrive_on_their_days(cfg):
    invs = payments.receivable_invoices(cfg)
    assert [(i.arrival_day, i.amount) for i in invs] == [(6, 600), (13, 900), (24, 500)]


# --- offers: regular clients and fixed jobs ----------------------------------------------------

def test_fixed_jobs_are_in_the_stream(cfg):
    s = offers.generate_stream(cfg, 5)
    day1 = next(o for o in s["by_day"][1] if o.fixed == "day1")
    story = next(o for o in s["by_day"][8] if o.fixed == "story")
    assert (day1.regular, day1.words, day1.deadline_day) == ("B", 1200, 2)
    assert day1.rate == pytest.approx(0.14 * 1.1) and story.regular == "A" and story.words == 9000
    assert story.size == "medium"                     # 9,000 words: between the medium and large tables


def test_regular_client_habits(cfg):
    weeks = cfg["calendar"]["days"] // 7
    counts = {"A": 0, "B": 0, "C": 0}
    for seed in range(400):
        s = offers.generate_stream(cfg, seed)
        for day, day_offers in s["by_day"].items():
            for o in day_offers:
                if o.regular and not o.fixed and not o.needs:
                    counts[o.regular] += 1
                    assert not cal.is_weekend(day) and not o.rush
                    if o.regular == "A":
                        assert cal.weekday(day) in (1, 2) and o.kind == ("post_edit" if day >= s["pe_switch_day"] else "standard")
                    if o.regular == "B":
                        assert cal.weekday(day) in (3, 4, 5) and o.size == "small"
    per_week = {k: v / 400 / weeks for k, v in counts.items()}
    # day 41-42 are closed, so week 6 loses a few late-week habit jobs
    assert per_week["A"] == pytest.approx(0.9, abs=0.05) and per_week["B"] == pytest.approx(0.8 * 0.95, abs=0.06)
    assert per_week["C"] == pytest.approx(0.45, abs=0.05)


def test_declined_story_job_halves_client_a_offers(cfg):
    st = new_state(cfg)
    a_offer = make_offer(regular="A")
    a_offer.rolls["drop"] = 0.3
    assert offers.visible(cfg, a_offer, [], False, {}, 10, effects)
    assert not offers.visible(cfg, a_offer, [], True, {}, 10, effects)
    a_offer.rolls["drop"] = 0.7
    assert offers.visible(cfg, a_offer, [], True, {}, 10, effects)


def test_extra_offers_need_their_effect(cfg):
    extra = make_offer(client="direct")
    extra.needs, extra.rolls["extra"] = "direct_network", 0.5
    assert not offers.visible(cfg, extra, [], False, {}, 10, effects)
    assert offers.visible(cfg, extra, ["direct_network"], False, {}, 10, effects)


def test_regular_client_reputation_counts_double(cfg):
    st = new_state(cfg)
    job = offers.Job(offer=make_offer(regular="A"), accepted_day=1, words_left=100)
    job.offer.deadline_day = 10
    st.jobs = [job]
    engine.check_deadlines(cfg, st, 10)
    assert st.reputation_until["A"] == 24
    st.held, job.late = ["invoice_reminders"], False
    engine.check_deadlines(cfg, st, 10)
    assert st.reputation_until["A"] == 31


# --- costs -------------------------------------------------------------------------------------

def test_rent_and_fixed_bills(cfg, daily_cfg):
    assert costs.rent_due(cfg, 31) == 1500 and costs.rent_due(cfg, 30) == 0
    assert dict(costs.scheduled_costs(cfg, 3))["vet first exam + vaccines"] == 150
    assert costs.pet_food(cfg, 14) == 2 and costs.pet_food(cfg, 15) == 3
    assert dict(costs.scheduled_costs(daily_cfg, 5, living_saving=6))["living"] == 42


VARIANTS = ("weekly", "weekly_sunday", "weekly_monthly_day15", "weekly_monthly_day30")


def scheduled(cfg, variant="weekly", runway="purchases"):
    return with_overrides(cfg, {"costs.living_schedule.enabled": True, "costs.living_schedule.variant": variant,
                                "costs.living_schedule.runway": runway})


def test_living_schedule_a_is_the_default(cfg, daily_cfg):
    # Nancy, 2026-12-17: weekly purchases (schedule A, groceries on Saturday), runway at the daily average
    ls = cfg["costs"]["living_schedule"]
    assert ls["enabled"] and ls["variant"] == "weekly" and ls["runway"] == "average"
    assert dict(costs.living_items(cfg, 6)) == {"weekly groceries": 130}
    assert costs.runway_days(cfg, 500, 4) == pytest.approx(10.0)        # the money app: cash / $50 a day
    assert costs.schedule(daily_cfg) is None
    assert costs.living_items(daily_cfg, 6) == [("living", 48)]


def test_sunday_variant_swaps_groceries_and_household(cfg):
    sat, sun = scheduled(cfg), scheduled(cfg, "weekly_sunday")
    for d in range(1, cfg["calendar"]["days"] + 1):
        swap = d + 1 if d % 7 == 6 else d - 1 if d % 7 == 0 else d
        assert dict(costs.living_items(sun, d)) == dict(costs.living_items(sat, swap))


@pytest.mark.parametrize("variant", VARIANTS)
def test_living_schedule_totals_48_a_day_over_the_run(cfg, variant):
    days, per_day = cfg["calendar"]["days"], cfg["costs"]["living_per_day"]
    items = cfg["costs"]["living_schedule"]["variants"][variant]
    assert costs.schedule_total(items) == per_day * days == 2016
    assert all(1 <= d <= days for d, *_ in costs.purchases(items))
    on = scheduled(cfg, variant)
    assert sum(a for d in range(1, days + 1) for _, a in costs.living_items(on, d)) == pytest.approx(2016)


@pytest.mark.parametrize("variant", VARIANTS)
def test_frugal_saving_takes_the_same_total_from_groceries_only(cfg, daily_cfg, variant):
    on, days = scheduled(cfg, variant), cfg["calendar"]["days"]
    taken = lambda saving: sum(a for d in range(1, days + 1) for _, a in costs.living_items(on, d, saving))  # noqa: E731
    assert taken(0) - taken(6) == pytest.approx(6 * days)
    assert costs.living_items(on, 1, 6) == costs.living_items(on, 1, 0)        # no grocery run on day 1
    grocery_day = 7 if variant == "weekly_sunday" else 6
    assert dict(costs.living_items(on, grocery_day, 6))["weekly groceries"] == pytest.approx(130 - 42)
    assert costs.living_saved(on, 1, days, 6) == pytest.approx(6 * days)
    assert costs.living_saved(daily_cfg, 10, 19, 6) == 60                        # daily: 6 a day


def test_scheduled_costs_follow_the_schedule(cfg):
    on = scheduled(cfg, "weekly_monthly_day30")
    day30 = dict(costs.scheduled_costs(on, 30))
    assert day30["monthly bills (phone, internet, utilities, insurance)"] == 588 and "living" not in day30
    assert costs.running_cost(on, 6) == 130 + 2 and costs.running_cost(on, 7) == 28 + 2


def test_runway_walks_the_purchases_due(cfg, daily_cfg):
    on = scheduled(cfg)
    # end of day 4 (Thursday): Fri 16 + 2, Sat 130 + 2, Sun 28 + 2 -> $180 covers exactly 3 days
    assert costs.runway_days(on, 180, 4) == pytest.approx(3.0)
    assert costs.runway_days(on, 18 + 66, 4) == pytest.approx(1.5)       # Friday, then half of Saturday
    assert costs.runway_days(daily_cfg, 500, 4) == pytest.approx(10.0)  # daily: cash / $50
    assert costs.runway_days(on, -100, 4) == costs.runway_days(daily_cfg, -100, 4)
    assert costs.runway_days(on, 1000, 41) == pytest.approx(1 + (1000 - 31) / 51)   # day 42, then the daily average
    average = scheduled(cfg, runway="average")
    assert costs.runway_days(average, 500, 4) == pytest.approx(10.0)    # the adopted reading: lumps, runway at $50 a day


def test_reserves_count_the_days_ahead(cfg, daily_cfg):
    on = scheduled(cfg)
    assert costs.cost_ahead(daily_cfg, 4, 3) == 3 * 50
    assert costs.cost_ahead(on, 4, 3) == 18 + 132 + 30                   # from tomorrow
    assert costs.cost_ahead(on, 4, 3, include_today=True) == (98 + 18) + 18 + 132
    assert costs.cost_ahead(on, 4, 1.5) == pytest.approx(18 + 66)


def test_daily_mode_and_the_default_run(cfg, daily_cfg):
    pcfg = load_policies()
    daily = engine.run(daily_cfg, policies.make("imperfect_careful", pcfg), 7)
    assert daily["costs"]["living"] > 0 and "weekly groceries" not in daily["costs"]
    default = engine.run(cfg, policies.make("imperfect_careful", pcfg), 7)
    assert default["costs"]["weekly groceries"] > 0 and "living" not in default["costs"]


def test_transformation_tier_depends_on_care_and_odds_scale(cfg):
    good = [costs.transformation_bill(cfg, s, 0) for s in range(3000)]
    bad = [costs.transformation_bill(cfg, s, 10) for s in range(3000)]
    assert sum(good) / len(good) < sum(bad) / len(bad)
    worse = with_overrides(cfg, {"costs.transformation_odds_scale": 1.25})
    assert costs.tier_probs(worse, cfg["costs"]["transformation_tier_probs"][0]) == pytest.approx([0.5, 0.375, 0.125])


# --- stress ----------------------------------------------------------------------------------

def test_short_term_stress_drivers(cfg):
    sd = stress.ShortDay
    assert stress.short_delta(cfg, sd(paid_hours=8)) == pytest.approx(4)
    assert stress.short_delta(cfg, sd(paid_hours=6, sleep_cut=2, short_night_streak=2)) == pytest.approx(8 + 3)
    assert stress.short_delta(cfg, sd(paid_hours=6, deadlines_tomorrow=1, rush_deadlines_tomorrow=1)) == pytest.approx(13)
    assert stress.short_delta(cfg, sd(paid_hours=6, rush_in_progress=True, rush_extra=2)) == pytest.approx(5)
    assert stress.short_delta(cfg, sd(paid_hours=6, bad_interruption=True)) == pytest.approx(2)
    assert stress.short_delta(cfg, sd(paid_hours=0)) == pytest.approx(-6)
    assert stress.short_delta(cfg, sd(paid_hours=6, her_hours=2, book_hours=1)) == pytest.approx(-4 - 2)
    # leisure: -2/h for the first 2 h, then -1/h; boundaries' multiplier scales it
    assert stress.short_delta(cfg, sd(paid_hours=6, leisure_hours=3)) == pytest.approx(-5)
    assert stress.short_delta(cfg, sd(paid_hours=6, leisure_hours=2, leisure_multiplier=1.2)) == pytest.approx(-4.8)


def test_long_term_stress_drivers(cfg):
    lg = cfg["stress"]["long"]
    ld = stress.LongDay
    assert stress.long_delta(cfg, ld(runway_days=10)) == lg["runway_low"]
    assert stress.long_delta(cfg, ld(runway_days=5)) == lg["runway_very_low"]          # instead of, not plus
    assert stress.long_delta(cfg, ld(rent_due_soon_short=True, loan_open=True, crunch_week=True, pet_deficit=2)) == \
        pytest.approx(lg["rent_due"] + lg["loan_open"] + lg["her_crunch_day"] + 2 * lg["pet_deficit_day"])
    # payments relieve L, at most payment_relief_max per day; other events add up
    many = int(lg["payment_relief_max"] / -lg["payment_arrives"]) + 2
    events = [("payment", lg["payment_arrives"])] * many + [("rent_paid", lg["rent_paid"])]
    assert stress.long_delta(cfg, ld(events=events)) == pytest.approx(-lg["payment_relief_max"] + lg["rent_paid"])
    assert stress.long_delta(cfg, ld(extra_relief=0.5)) == -0.5


def levels(cfg, short=0.0, long=0.0):
    return stress.Levels(short=short, long=long, cap=cfg["stress"]["max"])


def test_conversion_too_much_and_too_long(cfg):
    cfg = with_overrides(cfg, {"stress.conversion.daily_cap": 100})          # the cap has its own test
    c = cfg["stress"]["conversion"]
    lv = levels(cfg, short=c["threshold"] + 20, long=10)
    stress.convert(cfg, lv)
    assert lv.short == pytest.approx(c["threshold"] + 20 * (1 - c["share"]))
    assert lv.long == pytest.approx(10 + 20 * c["share"]) and lv.conversions == 1
    no_excess = with_overrides(cfg, {"stress.conversion.threshold": 100})   # only the "too long" rule
    lv = levels(cfg, short=c["sustained_level"] + 1, long=0)
    for day in range(1, c["sustained_days"] + 2):
        before = lv.long
        stress.convert(no_excess, lv)
        gained = lv.long - before
        assert gained == pytest.approx(c["sustained_per_day"] if day >= c["sustained_days"] else 0.0)


def test_day_and_night_order(cfg):
    """S and L change, conversion, calm-day recovery; the day's T is recorded; sleep lowers S after."""
    cfg = no_floor(cfg)
    lg, s = cfg["stress"]["long"], cfg["stress"]["short"]
    lv = levels(cfg, short=10, long=20)
    t = stress.end_of_day(cfg, lv, stress.ShortDay(paid_hours=8), stress.LongDay())
    assert lv.short == pytest.approx(14) and lv.long == pytest.approx(20 + lg["calm_day"])
    assert t == pytest.approx(lv.short + lv.long)
    stress.sleep_recovery(cfg, lv, 8)
    assert lv.short == pytest.approx(14 * (1 - s["sleep_recovery_full"]))
    stress.sleep_recovery(cfg, lv, 6)
    assert lv.short == pytest.approx(14 * (1 - s["sleep_recovery_full"]) * (1 - s["sleep_recovery_short"]))


def test_no_calm_day_recovery_when_short_term_stress_is_high(cfg):
    cfg = with_overrides(no_floor(cfg), {"stress.conversion.threshold": 100})   # keep conversion out of it
    lg = cfg["stress"]["long"]
    lv = levels(cfg, short=lg["calm_day_below"] + 5, long=20)
    stress.end_of_day(cfg, lv, stress.ShortDay(paid_hours=6), stress.LongDay())
    assert lv.long == pytest.approx(20)


def test_stress_is_clamped_and_reduces_efficiency(cfg):
    cfg = no_floor(cfg)
    lv = levels(cfg, short=95, long=0)
    stress.end_of_day(cfg, lv, stress.ShortDay(paid_hours=12, sleep_cut=4), stress.LongDay(runway_days=0))
    assert lv.short <= 100 and lv.total <= 100
    lv = levels(cfg, short=3, long=0)
    stress.end_of_day(cfg, lv, stress.ShortDay(paid_hours=0, leisure_hours=4), stress.LongDay())
    assert lv.short == 0 and lv.long == 0
    assert levels(cfg, short=70, long=60).total == 100
    assert stress.efficiency(cfg, 40) == 1.0 and stress.efficiency(cfg, 70) == pytest.approx(0.8)


# --- effects: pool, stacking, caps, synergies ----------------------------------------------------

def test_pool_has_30_offered_and_6_shop_effects(cfg):
    assert len(effects.offerable(cfg)) == 30 and len(effects.shop_items(cfg)) == 6
    assert "her_spreadsheet" not in cfg["effects"]["pool"]
    book_effects = sorted(e for e, v in cfg["effects"]["pool"].items() if v.get("book_speed"))
    assert book_effects == ["deep_focus", "margin_notes", "pe_veteran", "quiet_company", "reading_aloud", "writing_group"]


def ctx(**kw):
    base = {"paid_projects": 1, "tasks": 1, "paid_hours": 6, "coworking": False, "planning_active": False}
    return dict(base, **kw)


def test_efficiency_effects_add_within_category_and_cap(cfg):
    held = ["deep_focus", "morning_person", "pomodoro", "sunday_planning"]
    raw = effects.segment_efficiency(cfg, held, 0, ctx(planning_active=True))
    assert raw == pytest.approx(0.08 + 0.08 + 0.06 + 0.05)
    big = with_overrides(cfg, {"effects.size_scale": 2.0})
    raw2 = effects.segment_efficiency(big, held, 0, ctx(planning_active=True))
    bonus, hit = effects.job_efficiency(big, held, raw2, "standard", ctx())
    assert bonus == pytest.approx(0.40) and hit


def test_style_effects_have_downsides(cfg):
    assert effects.segment_efficiency(cfg, ["deep_focus"], 1, ctx(paid_projects=2, tasks=2)) == pytest.approx(-0.06)
    assert effects.segment_efficiency(cfg, ["context_switcher"], 1, ctx()) == pytest.approx(-0.05)
    assert effects.segment_efficiency(cfg, ["night_owl"], 0, ctx()) == pytest.approx(-0.05)
    assert effects.segment_efficiency(cfg, ["pomodoro"], 2, ctx(paid_hours=10)) == pytest.approx(-0.06)
    assert effects.segment_efficiency(cfg, ["pomodoro"], 1, ctx(paid_hours=7.5)) == 0


def test_throughput_cap_and_categories_multiply(cfg):
    held = ["cat_tool", "second_monitor", "termbase"]
    assert effects.throughput_bonus(cfg, held, make_offer(regular="A")) == (pytest.approx(0.15), True)
    assert effects.throughput_bonus(cfg, ["cat_tool"], make_offer(kind="post_edit")) == (pytest.approx(0.10), False)
    assert effects.throughput_bonus(cfg, ["pe_veteran"], make_offer(kind="post_edit"))[0] == pytest.approx(0.15)
    eff, _ = effects.job_efficiency(cfg, ["pe_veteran"], 0.0, "standard", ctx())
    assert eff == pytest.approx(-0.04)


def test_rate_effects_and_cap(cfg):
    assert effects.rate_bonus(cfg, ["specialist_niche"], make_offer()) == pytest.approx(0.10)   # v0.6
    assert effects.rate_bonus(cfg, ["specialist_niche", "loyal_client"], make_offer(regular="A")) == pytest.approx(0.0)
    rush = effects.rate_bonus(cfg, ["specialist_niche", "rush_specialist"], make_offer(rush=True))
    assert rush == pytest.approx(min(0.25, 0.10 + 1.4 / 1.25 - 1))


def test_stress_relief_multiplier_cap(cfg):
    base = -cfg["stress"]["short"]["book_hour"]
    capped = base * (1 + cfg["effects"]["caps"]["stress_relief"])
    relief, hit = effects.book_relief_per_hour(cfg, ["morning_pages", "reading_aloud"])
    assert relief == pytest.approx(capped) and hit       # 2 + 1 + 0.5 = 3.5 > cap 2.6
    assert effects.book_relief_per_hour(cfg, ["reading_aloud"]) == (pytest.approx(2.5), False)
    assert effects.book_relief_per_hour(cfg, ["margin_notes"])[0] == pytest.approx(1.5)
    assert effects.book_relief_per_hour(cfg, ["writing_group"], session=True)[0] == pytest.approx(capped)


def test_stress_effects_map_to_the_two_layers(cfg):
    assert effects.daily_long_relief(cfg, ["morning_pages"], 3, 0) == 0.5 and effects.daily_long_relief(cfg, ["boundaries"], 3, 2) == 0
    assert effects.daily_relief(cfg, ["morning_pages", "boundaries"], 0, 3) == 2


def test_book_speed_only_from_book_effects_and_capped(cfg):
    book_ctx = {"paid_projects": 1, "writing_week": True}
    assert effects.book_speed_bonus(cfg, ["morning_person", "cat_tool"], book_ctx)[0] == 0
    bonus, hit = effects.book_speed_bonus(cfg, ["deep_focus", "margin_notes", "writing_group"], book_ctx)
    assert bonus == pytest.approx(0.20) and hit   # 0.08 + 0.08 + 0.10 = 0.26 > cap 0.20
    assert effects.book_speed_bonus(cfg, ["pe_veteran"], book_ctx)[0] == pytest.approx(-0.05)


def test_synergies(cfg):
    held = ["deep_focus", "headphones"]
    bonus, _ = effects.job_efficiency(cfg, held, 0.40, "standard", ctx())
    assert bonus == pytest.approx(0.44)                       # quiet house goes above the cap
    assert effects.job_efficiency(cfg, held, 0.40, "standard", ctx(paid_projects=2))[0] == pytest.approx(0.40)
    assert effects.reading_aloud_hours(cfg, ["reading_aloud"], 2) == 0.5
    assert effects.reading_aloud_hours(cfg, ["reading_aloud", "walk_routine"], 2) == 1.0   # first audience
    assert effects.pay_terms(cfg, ["loyal_client", "termbase"])["regular_faster"] == 2   # steady hands


def test_effect_offers_exclude_held_and_shop_items(cfg):
    held = ["deep_focus", "cat_tool"]
    for i in range(200):
        choices = effects.draw_offer(cfg, 1, i, 10, held)
        assert len(choices) == 3 and len(set(choices)) == 3
        assert not set(choices) & set(held + effects.shop_items(cfg))


def test_time_costs_of_effects(cfg):
    assert effects.time_costs(cfg, ["morning_pages", "frugal_cooking"], 3) == (1.0, 0.0)
    assert effects.time_costs(cfg, ["side_class"], 6) == (4, 4)            # Saturday class counts as paid
    assert effects.time_costs(cfg, ["sunday_planning", "fast_invoicer"], 7) == (1, 0)
    assert effects.time_costs(cfg, ["puppy_class"], 13) == (2, 0)          # Saturday of week 2
    assert effects.time_costs(cfg, ["puppy_class"], 34) == (0, 0)          # week 5: no class


def test_fit_plan_takes_effect_time_from_free_time_then_paid(cfg):
    st = new_state(cfg)
    st.held = ["side_class"]
    plan = engine.Plan(paid_hours=6, book_hours=0, pet_hours=2.5, her_hours=0, sleep_hours=8)
    fit = engine.fit_plan(cfg, st, plan, 6)       # Saturday: 4 h class
    assert plan.paid_hours == 6 and fit["leisure"] == pytest.approx(24 - 8 - 2 - 1 - 2.5 - 4 - 6)
    plan = engine.Plan(paid_hours=10, book_hours=0, pet_hours=2.5, her_hours=0, sleep_hours=8)
    engine.fit_plan(cfg, st, plan, 6)             # 8+2+1+2.5+4+10 = 27.5 -> 3.5 h less paid
    assert plan.paid_hours == pytest.approx(6.5)


def test_overlaps_free_time(cfg):
    st = new_state(cfg)
    st.held = ["quiet_company", "evening_walks", "reading_aloud"]
    plan = engine.Plan(paid_hours=6, book_hours=1.5, pet_hours=2.25, her_hours=2, sleep_hours=8)
    fit = engine.fit_plan(cfg, st, plan, 2)
    assert (fit["read"], fit["quiet"], fit["walks"]) == (0.5, 1, 1)
    assert fit["pet_given"] == pytest.approx(2.25)
    # alone: pet 2.25 - 0.5 - 1 = 0.75; book 1.5 - 1 = 0.5 separate
    assert fit["leisure"] == pytest.approx(24 - 8 - 2 - 1 - 0.75 - 6 - 0.5 - 2)


def test_her_effects(cfg):
    assert effects.crunch_evenings(cfg, ["shared_calendar"]) == [2, 4, 5]
    from sim.src import time_demands
    assert time_demands.count_her_time(cfg, 6, 3, effects.half_day_hours(cfg, ["sunday_brunch"])) == "half_day"
    assert time_demands.count_her_time(cfg, 6, 3) == "evening"


# --- lifelines, the loan, the parents' ending ----------------------------------------------------

def test_rent_late_defers_rent_with_fee(cfg):
    st = new_state(cfg, cash=-200)
    st.rent_paid_today = 1500
    lifelines.resolve_crisis(cfg, st, 31, ["early_payment", "borrow"])
    assert st.cash == 1300 and st.deferred_rent == {"amount": 1575, "due_day": 38}


def test_early_payment_picks_covering_invoice_at_fee(cfg):
    st = new_state(cfg, cash=-100)
    st.invoices = [Invoice("a", 500, 5, 12, 12), Invoice("b", 200, 5, 12, 12), Invoice("r", 900, 0, 13, 13, "receivable")]
    lifelines.resolve_crisis(cfg, st, 10, ["early_payment", "borrow"])
    assert st.cash == pytest.approx(-100 + 180) and [i.id for i in st.invoices] == ["a", "r"]


def test_borrowing_is_last_and_raises_short_term_stress(cfg):
    st = new_state(cfg, cash=-250)
    st.levels.short = 20
    st.invoices = [Invoice("a", 500, 5, 12, 12)]
    lifelines.resolve_crisis(cfg, st, 10, ["borrow", "early_payment"])   # order asks to borrow first
    assert st.loan is None and st.cash == pytest.approx(200)
    st.cash = -100
    lifelines.resolve_crisis(cfg, st, 11, ["borrow", "early_payment"])
    assert st.loan["amount"] == 300 and st.cash == 200 and st.loan["due_day"] == 18
    assert st.levels.short == 20 + cfg["stress"]["short"]["borrow_once"]


def test_loan_is_capped(cfg):
    st = new_state(cfg, cash=-900)
    lifelines.borrow(cfg, st, 10)
    assert st.loan["amount"] == cfg["lifelines"]["borrow_max"] == 400


def test_parents_ending_when_loan_is_overdue(cfg):
    st = new_state(cfg, cash=-100)
    lifelines.resolve_crisis(cfg, st, 10, ["borrow"])
    assert lifelines.parents_reason(cfg, st, 16) is None
    lifelines.repay_loan(cfg, st, 100, 16)
    assert lifelines.parents_reason(cfg, st, 17) == "loan"
    lifelines.repay_loan(cfg, st, 1000, 17)
    assert lifelines.parents_reason(cfg, st, 17) is None and st.loan["repaid_day"] == 17
    assert ("loan_repaid", cfg["stress"]["long"]["loan_repaid"]) in st.long_events


def test_parents_ending_below_floor_only_without_lifelines(cfg):
    st = new_state(cfg, cash=-400)
    assert lifelines.parents_reason(cfg, st, 10) is None          # borrowing is still possible
    lifelines.resolve_crisis(cfg, st, 10, ["borrow"])
    assert st.cash == pytest.approx(-400 + 400)                   # capped at 400
    st.cash = -99
    assert lifelines.parents_reason(cfg, st, 11) is None          # below 0, above the floor
    st.cash = -101
    assert lifelines.parents_reason(cfg, st, 12) == "floor"


def test_rent_late_withdraws_the_rent_paid_relief(cfg):
    st = new_state(cfg, cash=-200)
    st.rent_paid_today = 1500
    st.add_long("rent_paid", -5)
    lifelines.resolve_crisis(cfg, st, 31, ["early_payment", "borrow"])
    assert not any(label == "rent_paid" for label, _ in st.long_events)


def test_parents_ending_stops_the_run(cfg):
    broke = with_overrides(cfg, {"start.cash": -2000})
    result = engine.run(broke, policies.make("careful", load_policies()), seed=1)
    assert result["parents"] and result["parents_day"] == 1 and result["tier"] == "parents"
    assert len(result["cash_series"]) == 1


def test_policies_repay_the_loan_keeping_a_reserve(cfg, daily_cfg):
    st = new_state(daily_cfg, cash=500)
    st.day, st.loan = 12, {"amount": 400, "left": 400, "day": 10, "due_day": 17}
    pol = policies.make("careful", load_policies())
    assert pol.loan_repayment(daily_cfg, st) == pytest.approx(500 - 2 * costs.daily_running_cost(daily_cfg, 12))
    assert pol.loan_repayment(cfg, st) == pytest.approx(500 - (130 + 2) - (28 + 2))   # schedule A: Sat + Sun ahead
    st.day = 17
    assert pol.loan_repayment(daily_cfg, st) == 500


# --- endings ---------------------------------------------------------------------------------------

def test_ending_tiers():
    all_met = dict.fromkeys(metrics.GOALS, True)
    assert metrics.ending_tier(all_met, False) == "best"
    assert metrics.ending_tier(dict(all_met, book=False), False) == "good"
    assert metrics.ending_tier(dict(all_met, pet=False), False) == "mixed"
    assert metrics.ending_tier(dict(all_met, pet=False, stress=False, book=False), False) == "hard"
    assert metrics.ending_tier(all_met, True) == "parents"


def test_money_tiers(cfg):
    st = new_state(cfg)
    bar = cfg["endings"]["finance_good_min_value"]
    assert bar == 750
    assert metrics.finance_tier(cfg, st, bar) == "good" and metrics.finance_tier(cfg, st, bar - 1) == "okay"
    st.loan = {"amount": 100, "left": 50, "day": 40, "due_day": 47}        # open, not yet due on day 42
    assert metrics.finance_tier(cfg, st, 3000) == "poor"
    st.loan, st.deferred_rent = None, {"amount": 1575, "due_day": 45}
    assert metrics.finance_tier(cfg, st, 3000) == "poor"
    st.parents_day = 20
    assert metrics.finance_tier(cfg, st, 3000) == "parents"


def test_stress_goal_uses_total_and_long_term_stress(cfg):
    low_l = [5] * 42
    assert metrics.stress_goal(cfg, [10] * 35 + [60] * 7, low_l)[0]
    assert not metrics.stress_goal(cfg, [75] * 7 + [10] * 35, low_l)[0]          # 7 days above 70
    assert not metrics.stress_goal(cfg, [30] * 42, [5] * 41 + [41])[0]            # L above 40 on day 42


# --- book ------------------------------------------------------------------------------------

def test_book_sized_by_h_and_milestones(cfg):
    h = cfg["book"]["remaining_hours"]
    for seed in range(50):
        b = book.new_book(cfg, seed)
        assert h * 0.95 - 1e-9 <= b.remaining_hours_nominal <= h * 1.05 + 1e-9
    b = book.new_book(cfg, 1)
    third = b.words_left / 3
    assert book.work(b, third, 10, day=5) == 1
    assert book.work(b, third, 10, day=6) == 1
    book.work(b, third * 0.6, 6, day=7)
    assert b.near_finished(0.5) and not b.finished
    assert book.work(b, third, 20, day=9) == 1 and b.finished and not b.near_finished(0.5)


# --- determinism and policy visibility -------------------------------------------------------

def test_runs_are_deterministic(cfg):
    pcfg = load_policies()
    for name in ("careful", "careless", "grinder", "book_heavy"):
        a = engine.run(cfg, policies.make(name, pcfg), seed=7)
        b = engine.run(cfg, policies.make(name, pcfg), seed=7)
        assert a == b


def test_offer_stream_does_not_depend_on_policy(cfg):
    a = offers.generate_stream(cfg, 3)
    b = offers.generate_stream(cfg, 3)
    assert [o.id for d in a["by_day"].values() for o in d] == [o.id for d in b["by_day"].values() for o in d]


def test_only_greedy_reads_the_offer_stream():
    pcfg = load_policies()
    assert not any(policies.make(n, pcfg).uses_foresight for n in ("careful", "book_heavy", "grinder", "careless"))
    assert all(c.uses_foresight for c in policies.greedy_candidates(pcfg))


def test_day1_job_always_taken_and_story_variant(cfg):
    pcfg = load_policies()
    forced = with_overrides(cfg, {"story_job.always_taken": True})
    for seed in range(20):
        r = engine.run(forced, policies.make("book_heavy", pcfg), seed)
        assert r["story_decision"] == "forced" and r["regular_jobs"]["B"] >= 1


# --- v0.4: changed effects, skip, shop, imperfect careful ------------------------------------------

def test_deposit_terms_medium_and_large_with_later_remainder(cfg):
    assert effects.deposit_share(cfg, ["deposit_terms"], make_offer(size="medium")) == pytest.approx(0.30)
    assert effects.deposit_share(cfg, ["deposit_terms"], make_offer(size="small")) == 0
    no_late = with_overrides(cfg, {"clients.late_share": 0.0})
    job = make_job(size="medium", words=4000)
    inv = payments.make_invoice(no_late, 1, job, 10, job.offer.gross, NO_TERMS, 100, effects.deposit_extra_days(cfg, 100))
    assert inv.expected_day == 10 + 7 + 3
    large = make_offer(size="large")
    large.rolls["large"] = 0.0                                    # no offer penalty any more
    assert offers.visible(cfg, large, ["deposit_terms"], False, {}, 10, effects)


def test_neighbor_costs_one_hour_the_following_sunday(cfg):
    assert "price_per_use" not in cfg["effects"]["pool"]["neighbor_sitter"]
    assert effects.param(cfg, "neighbor_sitter", "help_hours_next_sunday") == 1              # v0.5 (was 2)
    assert effects.time_costs(cfg, ["neighbor_sitter"], 7, neighbor_help=1) == (1, 0)
    assert effects.time_costs(cfg, ["neighbor_sitter"], 6, neighbor_help=1) == (0, 0)


def test_side_class_and_brunch_changes(cfg):
    assert effects.saturday_income(cfg, ["side_class"], 6) == 60
    assert effects.half_day_hours(cfg, ["sunday_brunch"]) == 2


def test_skip_when_no_effect_beats_the_skip_reward(cfg, monkeypatch):
    from sim.src import effect_value
    pol = policies.make("careful", load_policies())
    st = new_state(cfg)
    reward = effect_value.skip_value(cfg, pol.p)
    assert reward == cfg["effects"]["skip_long_relief"] * pol.p["value_weights"]["stress_per_point"]
    monkeypatch.setattr(effect_value, "value", lambda cfg, st, eid, p, shop=False: reward - 1)
    assert pol.pick_effect(cfg, st, ["deep_focus", "cat_tool", "night_owl"], "weekly_reflection") is None
    monkeypatch.setattr(effect_value, "value", lambda cfg, st, eid, p, shop=False: reward + (eid == "cat_tool"))
    assert pol.pick_effect(cfg, st, ["deep_focus", "cat_tool", "night_owl"], "weekly_reflection") == "cat_tool"


def test_skipping_lowers_long_term_stress(cfg):
    class Skipper(policies.Careful):
        def pick_effect(self, cfg, st, choices, source):
            return None
    st = new_state(cfg)
    engine.offer_effect(cfg, st, Skipper("careful", load_policies()["careful"]), "weekly_reflection", 7)
    assert st.held == [] and st.long_events == [("skip", -cfg["effects"]["skip_long_relief"])]


def test_shop_buys_by_value_and_keeps_a_reserve(cfg, monkeypatch):
    from sim.src import effect_value
    pol = policies.make("careful", load_policies())
    st = new_state(cfg, cash=5000)
    st.day = 5
    monkeypatch.setattr(effect_value, "value", lambda cfg, st, eid, p, shop=False: 130 if eid == "headphones" else 0)
    assert pol.shop(cfg, st) == ["headphones"]                       # 130 > price 120
    st.cash = 120 + 14 * 50 - 1                                       # would dip below 14 days of costs
    assert pol.shop(cfg, st) == []
    assert effect_value.price_now(cfg, st, "coworking") == 60 * 6     # weekly price x weeks left (days 5-42)


def test_imperfect_careful_inherits_careful(cfg):
    pcfg = load_policies()
    p = policies.params("imperfect_careful", pcfg)
    assert p["weekday_paid_hours"] == pcfg["careful"]["weekday_paid_hours"] and p["her_skip_chance"] == 0.30
    assert "inherits" not in p


def test_imperfect_careful_slips_only_under_pressure(cfg):
    pcfg = load_policies()
    pol = policies.make("imperfect_careful", pcfg)
    calm, pressed = [], []
    for seed in range(400):
        st = new_state(cfg)
        st.seed, st.day = seed, 3                                     # Wednesday: a planned evening with her
        calm.append(pol.plan_day(cfg, st))
        st.levels.long = pcfg["imperfect_careful"]["pressure_stress"] + 1
        pressed.append(pol.plan_day(cfg, st))
    assert not any(p.her_slip or p.pet_slip for p in calm)
    her = sum(p.her_slip for p in pressed) / 400
    pet = sum(p.pet_slip for p in pressed) / 400
    assert 0.24 < her < 0.36 and 0.15 < pet < 0.25
    assert all(p.her_hours == 0 for p in pressed if p.her_slip)


def test_imperfect_careful_accepts_one_unfit_job_in_a_slip_week(cfg):
    pcfg = load_policies()
    pol = policies.make("imperfect_careful", pcfg)
    huge = make_offer(words=60000, job_id="huge")
    huge.deadline_day = 3
    slips = 0
    for seed in range(300):
        st = new_state(cfg)
        st.seed, st.day = seed, 2
        first = pol.choose_offers(cfg, st, [huge])
        again = pol.choose_offers(cfg, st, [huge])                    # at most one per week
        slips += len(first)
        assert not again
    assert 0.10 < slips / 300 < 0.20


# --- v0.8: round-6 values as start points, the numbers v0.8 fixes or resets, overlay deleted ------------------

SPEC_STRESS = {   # v0.8 §7 spec values: (section, key) -> value
    ("short", "busy_day_threshold"): 13, ("short", "busy_day_hour"): 1, ("short", "sleep_recovery_full"): 0.30,
    ("short", "sleep_recovery_short"): 0.15, ("short", "exhausted_sleep_above"): 70, ("short", "exhausted_sleep_extra"): 0.15,
    ("conversion", "threshold"): 40, ("conversion", "share"): 0.35, ("conversion", "daily_cap"): 3,
    ("long", "runway_low"): 2, ("long", "runway_very_low"): 2, ("long", "rent_due"): 2, ("long", "her_crunch_day"): 3,
    ("long", "payment_arrives"): -1, ("long", "payment_relief_max"): 2, ("long", "book_milestone"): -8,
    ("long", "her_good_week"): -1.5, ("long", "calm_day"): -1, ("long", "relief_evening"): -3, ("long", "good_day"): -6,
    ("floor", "everyday"): 25, ("floor", "event"): 15, ("floor", "drift_per_day"): 1, ("floor", "late_everyday"): 10,
    ("floor", "late_event"): 0,
}
TUNED_NOTE = "[tuned round "


def test_v08_config_fixes_and_resets_and_overlay_deleted(cfg):
    """v0.8 (§10.1): round 6's overlay is deleted; every stress number is its v0.8 spec value or keeps a tuned value
    with its spec value in a "[tuned round N; spec X]" note; the numbers v0.8 fixes or resets are at their v0.8
    values with no tuned note; brunch, the reading nook and the trend-based warning are as specified; the §7.10
    experiment block is gone."""
    root = Path(__file__).resolve().parents[2]
    assert not (root / "data" / "economy.recommended.yaml").exists()      # v0.9 (§10.9): round 7's overlay deleted too
    text = (root / "data" / "economy.yaml").read_text()
    for (section, key), value in SPEC_STRESS.items():
        line = next(l for l in text.splitlines() if l.strip().startswith(f"{key}:"))
        if TUNED_NOTE in line:
            assert float(line.split("spec ")[1].split("]")[0]) == float(value), key
        else:
            assert float(cfg["stress"][section][key]) == float(value), key
    assert cfg["start"]["stress_long"] == 25 and cfg["start"]["stress_short"] == 5
    for path, spec in (("support.she_notices.long_relief", 12), ("support.she_notices.short_relief", 10),
                       ("support.creature_comforts.long_relief", 8), ("support.creature_comforts.short_relief", 5)):
        value = get_path(cfg, path)
        assert value == spec or tuned_note(text, path, value, spec), path
    from sim.run import FIXED, STRESS_SEARCH
    searched = {p for p, _, _ in STRESS_SEARCH}
    for path, value in FIXED.items():                      # fixed: at their value and never searched
        assert get_path(cfg, path) == value and path not in searched
    assert cfg["stress"]["conversion"]["threshold"] == 40 and cfg["week5"]["urgent_commission"]["words"] == 6000
    crunch = next(values for p, _, values in STRESS_SEARCH if p == "stress.long.her_crunch_day")
    assert cfg["stress"]["long"]["her_crunch_day"] == 3 and min(crunch) == 2 and max(crunch) == 3
    pool = cfg["effects"]["pool"]
    assert pool["sunday_brunch"]["price_per_use"] == 10 and pool["sunday_brunch"]["long_relief"] == 3
    assert pool["sunday_brunch"]["short_relief"] == 3
    assert pool["reading_nook"]["price"] == 125 and pool["reading_nook"]["leisure_day_short_relief"] == 2   # v0.9: $125
    assert pool["specialist_niche"]["standard_rate_bonus"] == 0.10
    w = cfg["early_warning"]
    assert (w["rise"], w["over_days"], w["min_gap_days"]) == (8, 5, 7) and "long_above" not in w
    assert "experiment" not in cfg


# --- v0.5: new S drivers, conversion cap --------------------------------------------------------------

def test_busy_day_adds_short_term_stress_per_hour_over_the_threshold(cfg):
    s = cfg["stress"]["short"]
    sd = stress.ShortDay
    base = stress.short_delta(cfg, sd(paid_hours=6, obligations=s["busy_day_threshold"]))
    assert stress.short_delta(cfg, sd(paid_hours=6, obligations=s["busy_day_threshold"] + 2.5)) == \
        pytest.approx(base + 2.5 * s["busy_day_hour"])
    plan = engine.Plan(paid_hours=6.5, book_hours=1.5, pet_hours=2.5, her_hours=2)
    assert time_demands.obligations(cfg, plan, 30) == pytest.approx(12.5 + cfg["week5"]["illness"]["vet_visit_hours"])
    plan.sitter = True
    assert time_demands.obligations(cfg, plan, 5) == pytest.approx(10)


def test_her_relieves_less_on_crunch_week_evenings_and_events_add(cfg):
    sd = stress.ShortDay
    assert stress.short_delta(cfg, sd(paid_hours=6, her_hours=2, her_crunch_evening=True)) == pytest.approx(-2)
    assert stress.short_delta(cfg, sd(paid_hours=6, her_hours=2)) == pytest.approx(-4)
    assert stress.short_delta(cfg, sd(paid_hours=6, events=9)) == pytest.approx(9)
    assert engine.her_crunch_evening(cfg, 23) and not engine.her_crunch_evening(cfg, 27) and not engine.her_crunch_evening(cfg, 10)


def test_night_owl_softens_rush_stress_but_not_below_zero(cfg):
    sd = stress.ShortDay
    owl = effects.rush_extra_stress(cfg, ["night_owl"])
    assert owl == -2
    assert stress.short_delta(cfg, sd(paid_hours=6, rush_in_progress=True, rush_extra=owl)) == pytest.approx(1)
    both = effects.rush_extra_stress(cfg, ["night_owl", "rush_specialist"])
    assert both == 0
    assert stress.short_delta(cfg, sd(paid_hours=6, rush_in_progress=True, rush_extra=-10)) == 0


def test_conversion_daily_cap(cfg):
    c = cfg["stress"]["conversion"]
    lv = levels(cfg, short=c["threshold"] + 40, long=10)       # wants 40 x 0.25 = 10
    stress.convert(cfg, lv)
    assert lv.long == pytest.approx(10 + c["daily_cap"])
    assert lv.short == pytest.approx(c["threshold"] + 40 - c["daily_cap"])   # S keeps what didn't move
    assert lv.cap_hits == 1
    lv = levels(cfg, short=c["threshold"] + 40, long=10)
    lv.sustained_streak = c["sustained_days"]                   # the sustained rule gets no room left
    stress.convert(cfg, lv)
    assert lv.long == pytest.approx(10 + c["daily_cap"])


# --- v0.5: week 5 ---------------------------------------------------------------------------------

def test_urgent_commission_is_a_fixed_rush_job_from_c(cfg):
    spec = cfg["week5"]["urgent_commission"]
    o = next(x for x in offers.generate_stream(cfg, 4)["by_day"][29] if x.fixed == "urgent")
    assert o.regular == "C" and o.rush and o.words == spec["words"] and o.deadline_day == 32
    assert o.rate == pytest.approx(0.10 * 1.10 * 1.25)


def test_declining_the_urgent_commission_loses_client_c(cfg):
    class Decliner(policies.Careful):
        def decide_urgent(self, cfg, st, offer):
            return False
    pcfg = load_policies()
    r = engine.run(cfg, Decliner("careful", policies.params("careful", pcfg)), seed=3)
    assert r["urgent_decision"] == "declined" and r["week5"]["urgent"] == "refused"
    assert r["long_events"]["urgent_declined"] == cfg["stress"]["long"]["urgent_declined"]
    c_offer = make_offer(regular="C", client="slow_agency")
    assert not offers.visible(cfg, c_offer, [], False, {}, 33, effects, {"C"})
    forced = engine.run(with_overrides(cfg, {"week5.urgent_commission.always_taken": True}),
                        Decliner("careful", policies.params("careful", pcfg)), seed=3)
    assert forced["urgent_decision"] == "forced"


def test_illness_care_vet_visit_and_broken_night(cfg):
    i = cfg["week5"]["illness"]
    assert time_demands.pet_care_need(cfg, 30) == pytest.approx(1.5 + i["extra_care_hours"])
    assert time_demands.pet_care_need(cfg, 34) == pytest.approx(1.5)
    assert time_demands.event_hours(cfg, 30) == i["vet_visit_hours"] and time_demands.event_hours(cfg, 31) == 0
    assert time_demands.broken_night(cfg, 30) == i["broken_night_hours"] and time_demands.broken_night(cfg, 29) == 0
    st = new_state(cfg)
    plan = engine.Plan(paid_hours=0, pet_hours=0.5)
    assert engine.track_pet(cfg, st, plan, {"pet_given": 0.5, "pet_need": 3.0}, 31) == i["deficit_weight"]
    assert engine.track_pet(cfg, st, plan, {"pet_given": 0.5, "pet_need": 3.0}, 35) == 1


def test_week5_day30_in_a_run(cfg):
    pcfg = load_policies()
    r = engine.run(cfg, policies.make("careful", pcfg), seed=11)
    assert r["short_events"]["pet_ill"] == cfg["stress"]["short"]["pet_ill"]
    assert r["week5"]["illness"] in ("met", "missed") and r["week5"]["her_evening"] in ("met", "missed")


def test_missing_her_deadline_evening_counts_as_a_missed_week(cfg):
    st = new_state(cfg)
    plan = engine.Plan(her_hours=0)
    st.week_evenings, st.week_half_days = 2, 1                    # the week's need is otherwise met
    for day in range(29, 36):
        st.day = day
        engine.track_her(cfg, st, plan, {"her_skipped": False}, day)
    assert st.log["rel_weeks"][-1]["met"] is False
    labels = [label for label, _ in st.long_events]
    assert "her_deadline_missed" in labels and "her_week_missed" in labels
    assert time_demands.her_available_evening(cfg, 32)               # the deadline evening (Thursday, day 32)
    assert cal.weekday(cfg["week5"]["her_deadline_evening"]["day"]) == 4


# --- v0.5: strain ----------------------------------------------------------------------------------

def test_strain_tiers(cfg):
    assert time_demands.strain(cfg, 60)["tense_chance"] == 0
    low, high = cfg["strain"]["tiers"]
    assert time_demands.strain(cfg, 61) == low
    assert time_demands.strain(cfg, 80)["tense_chance"] == high["tense_chance"]
    assert time_demands.pet_care_need(cfg, 5, 0, morning_stress=80) == pytest.approx(2.5 + high["pet_extra_hours"])


def test_tense_evening_counts_half_and_adds_stress(cfg):
    st = new_state(cfg)
    st.morning_stress = 90
    plan = engine.Plan(her_hours=2)
    tense = 0
    for seed in range(1000):
        st.seed, st.week_evenings, st.short_events, st.long_events = seed, 0, [], []
        engine.track_her(cfg, st, plan, {"her_skipped": False}, 3)
        if st.week_evenings == 0.5:
            tense += 1
            assert ("tense_evening", 3) in st.short_events and ("tense_evening", 1) in st.long_events
        else:
            assert st.week_evenings == 1
    assert abs(tense / 1000 - cfg["strain"]["tiers"][1]["tense_chance"]) < 0.05
    assert not time_demands.week_met(cfg, 2.5, 0) and time_demands.week_met(cfg, 3, 0)


# --- v0.5: effect reworks and valuation --------------------------------------------------------

def test_sunday_brunch_eases_long_term_stress(cfg):
    st = new_state(cfg)
    st.held = ["sunday_brunch"]
    engine.track_her(cfg, st, engine.Plan(her_hours=2), {"her_skipped": False}, 6)    # Saturday, 2 h = half-day
    assert ("brunch", -3) in st.long_events and st.week_half_days == 1


def test_crisis_value_rewards_cash_effects_only_when_cash_is_short(cfg):
    pcfg = load_policies()
    p = policies.params("book_heavy", pcfg)
    st = new_state(cfg, cash=200)
    st.day = 10
    c = effect_value.context(cfg, st, p)
    low, _ = effect_value.projected_low(cfg, st, p, c)
    assert low < p["crisis_margin"]                               # rent on day 31 is ahead
    assert effect_value.crisis_value(cfg, st, "deposit_terms", p, c) > 0
    assert effect_value.crisis_value(cfg, st, "deep_focus", p, c) == 0
    rich = new_state(cfg, cash=20000)
    rich.day = 10
    assert effect_value.crisis_value(cfg, rich, "deposit_terms", p, effect_value.context(cfg, rich, p)) == 0


# --- v0.5: imperfect careful's busy-day slips -------------------------------------------------------

def test_imperfect_careful_slips_on_busy_days(cfg):
    pcfg = load_policies()
    pol = policies.make("imperfect_careful", pcfg)
    slips = 0
    for seed in range(300):
        st = new_state(cfg)
        st.seed, st.day = seed, 30                                    # vet visit + illness care: a busy day
        st.jobs = [offers.Job(offer=make_offer(words=1800), accepted_day=29, words_left=1800)]
        st.jobs[0].offer.deadline_day = 33
        plan = pol.plan_day(cfg, st)
        slips += plan.her_slip or plan.pet_slip
    assert slips > 0


# --- v0.5: feedback measure, failure bookkeeping, rescue ------------------------------------------------

def test_longest_gap_without_a_job_payment(cfg):
    pays = [{"day": 4, "source": "job"}, {"day": 13, "source": "receivable"}, {"day": 16, "source": "deposit"},
            {"day": 30, "source": "job"}]
    assert metrics.longest_pay_gap(cfg, pays) == 14                   # day 16 -> day 30
    assert metrics.longest_pay_gap(cfg, []) == 41


def test_final_stretch_and_stress_lost_day(cfg):
    assert failure.final_stretch_start([10, 50, 30, 50, 60], lambda v: v > 40) == 4
    assert failure.final_stretch_start([50, 30], lambda v: v > 40) is None
    series = [80] * 8 + [20] * 34
    assert failure.stress_lost_day(cfg, series, [5] * 42, 42) == 7    # the 7th day above 70


def test_trap_entries_and_recovery(cfg):
    st = new_state(cfg)
    st.day = 42
    st.log["traps"] = {"cash_low": [10, 11, 12], "long_high": list(range(20, 43))}
    assert failure.trap_entries(st) == {"cash_low": (10, True), "long_high": (20, False)}


def test_rescue_policy_matches_the_policy_until_the_trap(cfg):
    pcfg = load_policies()
    for seed in range(6):
        plain = engine.run(cfg, policies.make("careless", pcfg), seed)
        entry = plain["trap_entries"].get("cash_low")
        rescued = engine.run(cfg, policies.make_rescue("careless", pcfg, "cash_low", "day_off", failure.ENTRY_BEFORE), seed)
        if entry is None or entry[0] >= failure.ENTRY_BEFORE:
            assert rescued["cash_series"] == plain["cash_series"]
        else:
            day = entry[0]
            assert rescued["cash_series"][:day] == plain["cash_series"][:day]
            assert rescued["trap_entries"]["cash_low"][0] == day


def test_overflow_keeps_a_planned_deadline_evening(cfg):
    day = cfg["week5"]["her_deadline_evening"]["day"]
    assert engine.trim_order(cfg, day, 2.0) == ("book_hours", "paid_hours", "her_hours")
    assert engine.trim_order(cfg, day, 0.0)[0] == "her_hours"
    assert engine.trim_order(cfg, day - 1, 2.0)[0] == "her_hours"
    st = new_state(cfg)
    st.day = day
    plan = engine.Plan(paid_hours=10, book_hours=2, pet_hours=1.5, her_hours=2, sleep_hours=8)
    engine.fit_plan(cfg, st, plan, day)
    assert plan.her_hours == 2 and plan.book_hours == 0


# --- v0.6: exhausted sleep, relief evening, illness care -------------------------------------------------

def test_exhausted_sleep_adds_recovery_above_its_level(cfg):
    cfg = with_overrides(cfg, {"stress.short.sleep_recovery_full": 0.30, "stress.short.exhausted_sleep_extra": 0.15})
    s = cfg["stress"]["short"]
    assert stress.sleep_share(cfg, 70, 8) == pytest.approx(s["sleep_recovery_full"])          # not above 70
    assert stress.sleep_share(cfg, 71, 8) == pytest.approx(s["sleep_recovery_full"] + s["exhausted_sleep_extra"])
    assert stress.sleep_share(cfg, 90, 6) == pytest.approx(s["sleep_recovery_short"] + s["exhausted_sleep_extra"])
    lv = levels(cfg, short=80)
    stress.sleep_recovery(cfg, lv, 8)
    assert lv.short == pytest.approx(80 * (1 - 0.45))


def test_relief_evening_on_day_33_only_after_the_deadline_evening(cfg):
    day = cfg["week5"]["relief_evening"]["day"]
    st = new_state(cfg)
    st.log["week5"]["her_evening"] = "met"
    engine.relief_evening(cfg, st, day)
    assert st.long_events == [("relief_evening", cfg["stress"]["long"]["relief_evening"])] and st.log["relief_evening"]
    missed = new_state(cfg)
    missed.log["week5"]["her_evening"] = "missed"
    engine.relief_evening(cfg, missed, day)
    engine.relief_evening(cfg, st, day + 1)
    assert missed.long_events == [] and len(st.long_events) == 1


def test_illness_care_is_two_hours_and_imperfect_careful_never_slips_on_it(cfg):
    from sim.run import STRESS_SEARCH
    assert dict((path, spec) for path, spec, _ in STRESS_SEARCH)["week5.illness.extra_care_hours"] == 2   # spec 2 h
    pcfg = load_policies()
    pol = policies.make("imperfect_careful", pcfg)
    dropped = {31: 0, 34: 0}
    for seed in range(400):
        for day in dropped:
            st = new_state(cfg)
            st.seed, st.day = seed, day
            st.levels.long = pcfg["imperfect_careful"]["pressure_stress"] + 1      # under pressure
            dropped[day] += pol.plan_day(cfg, st).pet_slip
    assert dropped[31] == 0 and dropped[34] > 40                                   # day 34: no longer ill


# --- v0.6: moving in together ------------------------------------------------------------------------

def test_moving_in_needs_the_relationship_and_cash(cfg):
    m = cfg["moving_in"]
    pol = policies.make("careful", load_policies())
    need = m["cost"] + cfg["endings"]["finance_good_min_value"]
    st = new_state(cfg, cash=need)
    st.log["rel_weeks"] = [{"week": w, "met": True, "streak": 0, "tense": 0} for w in range(1, 6)]
    engine.move_in(cfg, st, pol, m["day"] - 1)                                    # not the lease day
    assert not st.log["move_in"]["open"]
    engine.move_in(cfg, st, pol, m["day"])
    assert st.moved_in and st.cash == pytest.approx(need - m["cost"]) and st.log["costs"]["moving in"] == m["cost"]
    poor = new_state(cfg, cash=need - 1)
    poor.log["rel_weeks"] = list(st.log["rel_weeks"])
    engine.move_in(cfg, poor, pol, m["day"])
    assert not poor.log["move_in"]["open"] and poor.cash == need - 1
    apart = new_state(cfg, cash=5000)
    apart.log["rel_weeks"] = [{"week": w, "met": w > 3, "streak": int(w <= 3) * w, "tense": 0} for w in range(1, 6)]
    engine.move_in(cfg, apart, pol, m["day"])
    assert not apart.log["move_in"]["open"]


def test_careless_moves_in_at_random_and_runs_report_it(cfg):
    pcfg = load_policies()
    careless = policies.make("careless", pcfg)
    yes = 0
    for seed in range(300):
        st = new_state(cfg)
        st.seed, st.day = seed, 40
        yes += careless.decide_move_in(cfg, st)
    assert 0.6 < yes / 300 < 0.8
    r = engine.run(cfg, policies.make("careful", pcfg), seed=2)
    assert r["move_open"] in (True, False) and (r["moved_in"] == r["move_open"]) and r["cash_d40"] is not None


def test_surplus_money_is_worth_less_before_the_moving_in_day(cfg):
    p = policies.params("careful", load_policies())
    st = new_state(cfg, cash=50000)
    st.day = 10
    assert effect_value.money_value(cfg, st, p, 100) == pytest.approx(25)      # far above $1,750 on day 40
    st.cash = -5000
    assert effect_value.money_value(cfg, st, p, 100) == pytest.approx(100)     # far below
    st.cash, st.day = 50000, 40
    assert effect_value.money_value(cfg, st, p, 100) == 100                    # decided: full value again
    greedy = policies.params("greedy_optimal", load_policies())
    st.day = 10
    assert effect_value.money_value(cfg, st, greedy, 100) == 100


# --- v0.6: support events and the early warning ----------------------------------------------------------

def supported_state(cfg, long=45, deficits=0.0, missed=False, tense_day=None):
    st = new_state(cfg)
    st.levels.long, st.stress_today = long, long
    st.pet_deficit_weighted = deficits
    st.log["rel_weeks"] = [{"week": 1, "met": True, "streak": 0, "tense": 0},
                           {"week": 2, "met": not missed, "streak": int(missed), "tense": 0}]
    st.log["tense_days"] = [tense_day] if tense_day else []
    return st


def test_support_events_fire_once_when_earned(cfg):
    st = supported_state(cfg)
    engine.support_check(cfg, st, 15)
    assert st.log["support"] == {"she": 15, "creature": 15} and st.support_evening_day == 16
    c = cfg["support"]["creature_comforts"]
    assert st.pending_long == [("support_creature", -c["long_relief"])]
    engine.support_check(cfg, st, 16)                                          # once each
    assert st.log["support"] == {"she": 15, "creature": 15} and len(st.pending_long) == 1
    calm = supported_state(cfg, long=30)                                       # L < 40 and T < 70
    engine.support_check(cfg, calm, 15)
    assert calm.log["support"] == {}
    neglected = supported_state(cfg, deficits=3, missed=True)                  # not earned
    engine.support_check(cfg, neglected, 15)
    assert neglected.log["support"] == {}
    tense = supported_state(cfg, tense_day=14)                                 # a tense evening 2 days back
    engine.support_check(cfg, tense, 15)
    assert "she" not in tense.log["support"] and "creature" in tense.log["support"]
    recent_tense = supported_state(cfg, tense_day=11)                          # 4 days back: still within 5 (v0.9)
    engine.support_check(cfg, recent_tense, 15)
    assert "she" not in recent_tense.log["support"]
    old_tense = supported_state(cfg, tense_day=10)                             # 5 days back: earned again
    engine.support_check(cfg, old_tense, 15)
    assert "she" in old_tense.log["support"]
    last = supported_state(cfg)
    engine.support_check(cfg, last, cfg["calendar"]["days"])                   # no tomorrow
    assert last.log["support"] == {}
    off = supported_state(with_overrides(cfg, {"support.enabled": False}))
    engine.support_check(with_overrides(cfg, {"support.enabled": False}), off, 15)
    assert off.log["support"] == {}


def test_support_v09_stricter_conditions_and_earliest_day(cfg):
    """v0.9 (§7.9): she notices needs no missed week in the last 3 closed weeks and no tense evening in the last
    5 days; the creature needs <= 1 weighted deficit day; neither fires before day 15."""
    s, c = cfg["support"]["she_notices"], cfg["support"]["creature_comforts"]
    assert (s["no_missed_weeks"], s["no_tense_days"], c["max_deficit_days"], cfg["support"]["earliest_day"]) == (3, 5, 1, 15)
    early = supported_state(cfg)                                               # earned and high, but day 14
    engine.support_check(cfg, early, 14)
    assert early.log["support"] == {}
    engine.support_check(cfg, early, 15)
    assert early.log["support"] == {"she": 15, "creature": 15}
    st = supported_state(cfg)                                                  # week 1 missed, weeks 2-3 met
    st.log["rel_weeks"] = [{"week": 1, "met": False, "streak": 1, "tense": 0},
                           {"week": 2, "met": True, "streak": 0, "tense": 0},
                           {"week": 3, "met": True, "streak": 0, "tense": 0}]
    engine.support_check(cfg, st, 22)
    assert "she" not in st.log["support"]                                     # within the last 3 weeks
    st.log["rel_weeks"].append({"week": 4, "met": True, "streak": 0, "tense": 0})
    engine.support_check(cfg, st, 29)
    assert "she" in st.log["support"]                                         # week 1 has dropped out
    one = supported_state(cfg, deficits=1.0)
    engine.support_check(cfg, one, 15)
    assert "creature" in one.log["support"]
    more = supported_state(cfg, deficits=1.5)
    engine.support_check(cfg, more, 15)
    assert "creature" not in more.log["support"]


def test_her_support_evening_counts_is_never_tense_and_relieves(cfg):
    s = cfg["support"]["she_notices"]
    for seed in range(200):
        st = new_state(cfg)
        st.seed, st.morning_strain, st.support_evening_day = seed, 90, 13      # Saturday after a tense day
        st.support_evening_kind = "she"
        engine.track_her(cfg, st, engine.Plan(her_hours=2), {"her_skipped": False}, 13)
        assert st.week_evenings == 1 and not st.log["tense_days"]
        assert ("support_she", -s["long_relief"]) in st.long_events and ("support_she", -s["short_relief"]) in st.short_events
    st = new_state(cfg)
    st.support_evening_day = 24                                                # Wednesday of week 4: not one of her
    engine.track_her(cfg, st, engine.Plan(her_hours=2), {"her_skipped": False}, 26)   # crunch evenings; Friday: nothing
    assert st.week_evenings == 0
    st.morning_strain = 0
    engine.track_her(cfg, st, engine.Plan(her_hours=2), {"her_skipped": False}, 24)
    assert st.week_evenings == 1                                               # the support evening counts
    assert engine.trim_order(cfg, 24, 2.0, support_evening=True)[0] == "book_hours"


def test_support_in_a_run_queues_reliefs_for_the_next_day(cfg):
    pcfg = load_policies()
    hot = with_overrides(cfg, {"start.stress_long": 45, "support.earliest_day": 1})   # L >= 40 at the end of day 1
    r = engine.run(hot, policies.make("careful", pcfg), seed=5)
    assert r["support"].get("she") == 1 and r["support"].get("creature") == 1
    assert r["long_events"]["support_she"] == -cfg["support"]["she_notices"]["long_relief"]
    assert r["long_events"]["support_creature"] == -cfg["support"]["creature_comforts"]["long_relief"]


def long_history(st, values):
    """Set the recorded end-of-day L for days 1..len(values)."""
    st.log["long"] = list(values)


def test_early_warning_follows_the_trend(cfg):
    """v0.8 (§7.9): L up by >= 8 over the last 5 days fires the warning; a high but flat L doesn't; at most once in
    any 7 days; before day 6 the comparison is with the starting L (25)."""
    st = new_state(cfg)
    long_history(st, [40] * 10)                  # high but flat: no warning (round 6's L > 35 would have fired)
    st.levels.long = 40
    engine.early_warning(cfg, st, 10)
    assert st.warning_day is None
    long_history(st, [25, 25, 26, 28, 30, 31, 32, 33])
    st.levels.long = 33                          # day 8 vs. day 3: 33 - 26 = 7 < 8
    engine.early_warning(cfg, st, 8)
    assert st.warning_day is None
    long_history(st, [25, 25, 26, 28, 30, 31, 32, 33, 34])
    st.levels.long = 34                          # day 9 vs. day 4: 34 - 28 = 6; ...
    engine.early_warning(cfg, st, 9)
    assert st.warning_day is None
    long_history(st, [25, 25, 26, 28, 30, 31, 32, 33, 34, 38])
    st.levels.long = 38                          # day 10 vs. day 5: 38 - 30 = 8 -> fires
    engine.early_warning(cfg, st, 10)
    assert st.warning_day == 10 and st.log["warning_days"] == [10]
    for day in range(11, 17):                    # within 7 days of the last: no new warning, even if rising fast
        long_history(st, st.log["long"] + [38 + 3 * (day - 10)])
        st.levels.long = st.log["long"][-1]
        engine.early_warning(cfg, st, day)
    assert st.log["warning_days"] == [10]
    long_history(st, st.log["long"] + [60])
    st.levels.long = 60
    engine.early_warning(cfg, st, 17)            # 7 days later it can fire again
    assert st.log["warning_days"] == [10, 17] and st.warning_day == 17
    early = new_state(cfg)
    long_history(early, [28, 30, 33])
    early.levels.long = 33                       # day 3 vs. the starting L 25: +8
    engine.early_warning(cfg, early, 3)
    assert early.warning_day == 3
    off = with_overrides(cfg, {"early_warning.enabled": False})
    quiet = new_state(off)
    long_history(quiet, [28, 30, 33])
    quiet.levels.long = 33
    engine.early_warning(off, quiet, 3)
    assert quiet.warning_day is None


def test_careful_plans_a_lighter_day_after_each_warning(cfg):
    pcfg = load_policies()
    st = new_state(cfg)
    careful = policies.make("careful", pcfg)
    st.day = 3
    st.warning_day = 2                                                         # Wednesday is the lighter day
    st.jobs = [offers.Job(offer=make_offer(words=6000), accepted_day=1, words_left=6000)]
    st.jobs[0].offer.deadline_day = 9
    plan = careful.plan_day(cfg, st)
    assert plan.paid_hours <= pcfg["careful"]["warning_max_paid_hours"] and plan.her_hours == 2
    assert careful.choose_offers(cfg, st, [make_offer(job_id="x")]) == [] and st.log["warning_responses"] == [3]
    careful.plan_day(cfg, st)
    assert st.log["warning_responses"] == [3]                                  # one response per lighter day
    st.day, st.jobs = 4, []
    assert careful.choose_offers(cfg, st, [make_offer(job_id="x")])            # back to normal
    heavy = policies.make("book_heavy", pcfg)
    st.day = 3
    assert not heavy.light_day(st)
    imperfect = policies.make("imperfect_careful", pcfg)
    answered, differs = 0, 0
    for seed in range(400):
        st.seed, st.warning_day, st.day = seed, 2, 3
        first = imperfect.light_day(st)
        st.warning_day, st.day = 12, 13
        second = imperfect.light_day(st)
        answered += first
        differs += first != second                                             # each warning has its own roll
    assert 0.4 < answered / 400 < 0.6 and differs > 100


# --- v0.6: the long walk and the reading nook ----------------------------------------------------------

def test_long_walk_and_reading_nook(cfg):
    assert "nap_habit" not in cfg["effects"]["pool"] and "standing_desk" not in cfg["effects"]["pool"]
    walk = cfg["effects"]["pool"]["long_walk"]
    assert effects.time_costs(cfg, ["long_walk"], 7) == (walk["time_sunday"], 0) and effects.time_costs(cfg, ["long_walk"], 6) == (0, 0)
    assert effects.daily_long_relief(cfg, ["long_walk"], 7, 0) == walk["long_relief"]
    assert effects.daily_relief(cfg, ["long_walk"], 0, 7) == walk["short_relief"] and effects.daily_relief(cfg, ["long_walk"], 0, 5) == 0
    nook = cfg["effects"]["pool"]["reading_nook"]
    assert nook["shop"] and nook["price"] == 125 and walk["time_sunday"] == 1          # v0.9: $125 (v0.8 100, v0.7 150)
    assert effects.daily_long_relief(cfg, ["reading_nook"], 3, 1.0) == 0.5 and effects.daily_long_relief(cfg, ["reading_nook"], 3, 0.5) == 0
    assert effects.daily_relief(cfg, ["reading_nook"], 0, 3, 1.0) == 2                   # v0.8: -2 S on leisure days...
    assert effects.daily_relief(cfg, ["reading_nook"], 0, 3, 0.5) == 0                   # ...not on others
    p = policies.params("careful", load_policies())
    st = new_state(cfg)
    c = effect_value.context(cfg, st, p)
    est = effect_value.estimate(cfg, st, "long_walk", p, c)
    assert est["hours"] == pytest.approx(-1 * c["sundays"])
    assert effect_value.value(cfg, st, "reading_nook", p, shop=True) > 0


# --- v0.6: search guardrails, tie-break, trap cut-off ---------------------------------------------------

def test_search_grids_stay_inside_the_guardrails(cfg):
    from sim.run import STRESS_SEARCH, guardrail_violations
    from sim.src.config import get_path
    assert guardrail_violations() == []
    assert guardrail_violations([("stress.long.her_good_week", -3, [0, -1, -7])]) == \
        [("stress.long.her_good_week", 0), ("stress.long.her_good_week", -1), ("stress.long.her_good_week", -7)]
    assert guardrail_violations([("stress.long.her_crunch_day", 3, [1.5])]) == [("stress.long.her_crunch_day", 1.5)]
    assert guardrail_violations([("stress.long.her_crunch_day", 3, [4])]) == [("stress.long.her_crunch_day", 4)]   # v0.8: 2-3
    text = (Path(__file__).resolve().parents[2] / "data" / "economy.yaml").read_text()
    for path, spec, values in STRESS_SEARCH:      # spec values, or a tuned grid value that keeps the spec in its note
        value = get_path(cfg, path)
        assert spec in values and (value == pytest.approx(spec) or (value in values and tuned_note(text, path, value, spec))), path


def tuned_note(text, path, value, spec):
    """True if economy.yaml has `<leaf>: <value> ... [tuned round N; spec <spec>]` for this path's last key, or, for
    a flow-style list item (the strain tiers), `<leaf>: <value>` with `[tuned round N; spec ... <leaf> <spec>`."""
    leaf = path.split(".")[-1]
    for line in text.splitlines():
        if TUNED_NOTE not in line:
            continue
        if line.strip().startswith(f"{leaf}:"):
            if float(line.split(":")[1].split("#")[0]) == float(value) and \
                    float(line.split(TUNED_NOTE)[1].split("spec ")[1].split("]")[0]) == float(spec):
                return True
        elif line.strip().startswith("- {") and f"{leaf}:" in line:
            got = re.search(rf"{leaf}: ([-\d.]+)", line.split("#")[0])
            note = re.search(rf"{leaf} ([-\d.]+)", line.split(TUNED_NOTE)[1])
            if got and note and float(got.group(1)) == float(value) and float(note.group(1)) == float(spec):
                return True
    return False


def test_stress_search_also_scores_the_ending_rows():
    from sim.src import analysis
    labels = {(r[0], r[1]) for r in analysis.ENDING_TARGETS}
    assert ("imperfect_careful", "Best ~35-45%") in labels
    policies_scored = {r[0] for r in analysis.ENDING_TARGETS if r[0] in analysis.STRESS_ENDING_POLICIES}
    assert policies_scored == {"imperfect_careful", "careful", "book_heavy"}


def test_tie_break_prefers_more_ending_targets_then_lower_cash(monkeypatch):
    from sim.src import analysis
    met = {1400: 9, 1500: 10, 1600: 10}
    monkeypatch.setattr(analysis, "ending_met", lambda agg: agg)
    assert analysis.tie_break_cash([1400, 1600, 1500], met) == 1500
    assert analysis.tie_break_cash([1400], met) == 1400


def test_trap_cut_off_is_day_36():
    assert failure.ENTRY_BEFORE == 36


# --- v0.7: the L floor, the good day, the urgent commission's payment ---------------------------------

def long_day(day, *events, **kw):
    return stress.LongDay(events=list(events), day=day, **kw)


def test_everyday_reliefs_stop_at_25_and_event_reliefs_at_15_until_day_35(cfg):
    cfg = with_overrides(cfg, {"stress.conversion.threshold": 100})
    lv = levels(cfg, short=44, long=27)                                        # S 40-45: no calm day, no sustained rule
    stress.end_of_day(cfg, lv, stress.ShortDay(paid_hours=6), long_day(10, ("payment", -1), ("payment", -1),
                                                                        ("her_good_week", -1.5)))
    assert lv.long == pytest.approx(25)                                        # 27 - 3.5 stops at the floor
    assert lv.reliefs["her_good_week"] == [1, 1, 1.5, 0.0] and lv.reliefs["payment"] == [1, 0, 2.0, 2.0]
    stress.end_of_day(cfg, lv, stress.ShortDay(paid_hours=6), long_day(11, ("book_milestone", -8)))
    assert lv.long == pytest.approx(17)                                        # events dip below 25...
    stress.end_of_day(cfg, lv, stress.ShortDay(paid_hours=6), long_day(12, ("good_day", -6), ("payment", -1)))
    assert lv.long == pytest.approx(15)                                        # ...to 15; drift +1 first; payment wasted
    assert lv.reliefs["payment"][1] == 1
    stress.end_of_day(cfg, lv, stress.ShortDay(paid_hours=6), long_day(13, ("payment_late", 3)))
    assert lv.long == pytest.approx(19)                                        # drift +1, then the load


def test_floor_drift_stops_at_25_and_after_day_35(cfg):
    cfg = with_overrides(cfg, {"stress.conversion.threshold": 100})
    lv = levels(cfg, short=50, long=24.5)
    stress.end_of_day(cfg, lv, stress.ShortDay(paid_hours=6), long_day(20))
    assert lv.long == pytest.approx(25) and lv.drifted == pytest.approx(0.5)
    lv.long = 20
    stress.end_of_day(cfg, lv, stress.ShortDay(paid_hours=6), long_day(36))
    assert lv.long == pytest.approx(20)                                        # no drift from day 36


def test_late_floors_from_day_36(cfg):
    cfg = with_overrides(cfg, {"stress.conversion.threshold": 100})
    lv = levels(cfg, short=50, long=12)
    stress.end_of_day(cfg, lv, stress.ShortDay(paid_hours=6), long_day(36, ("payment", -1), ("her_good_week", -1.5)))
    assert lv.long == pytest.approx(10)                                        # everyday reliefs stop at 10
    stress.end_of_day(cfg, lv, stress.ShortDay(paid_hours=6), long_day(37, ("loan_repaid", -10)))
    assert lv.long == pytest.approx(0)                                         # event reliefs go to 0


def test_unknown_relief_label_is_an_error(cfg):
    with pytest.raises(ValueError):
        stress.long_parts(cfg, long_day(5, ("mystery", -2)))
    assert stress.long_parts(cfg, long_day(5, ("mystery", 2)))[0] == pytest.approx(2)   # loads need no tag


def test_effect_reliefs_are_labeled_everyday_reliefs(cfg):
    held = ["morning_pages", "long_walk", "reading_nook"]
    assert dict(effects.daily_long_reliefs(cfg, held, 7, 2)) == {"morning_pages": 0.5, "long_walk": 3, "reading_nook": 0.5}
    assert {"morning_pages", "long_walk", "reading_nook", "brunch"} <= stress.EVERYDAY


def test_good_day_needs_week_3_met_and_no_missed_deadline(cfg):
    st = new_state(cfg)
    st.log["rel_weeks"] = [{"week": 3, "met": True, "streak": 0, "tense": 0}]
    engine.good_day(cfg, st, 20)
    assert st.long_events == []                                                # only day 21
    engine.good_day(cfg, st, 21)
    assert st.long_events == [("good_day", cfg["stress"]["long"]["good_day"])] and st.log["good_day"]
    late = new_state(cfg)
    late.log["rel_weeks"] = [{"week": 3, "met": True, "streak": 0, "tense": 0}]
    late.log["missed_deadline_days"] = [17]
    engine.good_day(cfg, late, 21)
    assert late.long_events == []
    missed = new_state(cfg)
    missed.log["rel_weeks"] = [{"week": 3, "met": False, "streak": 1, "tense": 0}]
    engine.good_day(cfg, missed, 21)
    assert missed.long_events == []


def test_urgent_commission_pays_within_5_days_on_time(cfg):
    for seed in range(50):
        inv = payments.make_invoice(cfg, seed, make_job(fixed="urgent", regular="C", client="slow_agency"), 32, 1000, NO_TERMS)
        assert inv.expected_day == inv.arrival_day == 37
    steady = dict(NO_TERMS, regular_faster=2)
    assert payments.make_invoice(cfg, 1, make_job(fixed="urgent", regular="C", client="slow_agency"), 32, 1000,
                                 steady).expected_day == 37   # C's 10 days - 2 = 8 > 5: still 5


def test_l_reliefs_are_valued_against_the_floor(cfg):
    p = policies.params("careful", load_policies())
    st = new_state(cfg)
    st.day = 7
    days = list(range(8, 43))
    assert effect_value.floored(cfg, st, 0.5, days) == pytest.approx(0.5 * 7)    # L 25: only days 36-42 count
    st.levels.long = 26
    assert effect_value.floored(cfg, st, 3, [14]) == pytest.approx(1)
    assert effect_value.floored(cfg, st, 5, [14], "event") == pytest.approx(5)
    st.levels.long = 25
    c = effect_value.context(cfg, st, p)
    est = effect_value.estimate(cfg, st, "long_walk", p, c)
    assert est["stress"] == pytest.approx(2 * c["sundays"] + 3 * 1)              # only the day-42 Sunday's L counts
    assert effect_value.skip_value(cfg, p, st) == effect_value.skip_value(cfg, p)  # 25 -> 20: above the event floor
    st.levels.long = 17
    assert effect_value.skip_value(cfg, p, st) < effect_value.skip_value(cfg, p)


# --- v0.8: brunch and the nook ease S, the noise rule, support off, the retired variant ---------------------

def test_brunch_eases_short_and_long_stress(cfg):
    """v0.8 (§8.4): a Sunday brunch (a 2 h weekend half-day with sunday_brunch held) gives -3 L and -3 S that day."""
    st = new_state(cfg)
    st.held = ["sunday_brunch"]
    engine.track_her(cfg, st, engine.Plan(her_hours=2), {"her_skipped": False}, 6)
    assert ("brunch", -3) in st.long_events and ("brunch", -3) in st.short_events
    assert effects.brunch_reliefs(cfg, []) == (0.0, 0.0)
    p = policies.params("careful", load_policies())
    c = effect_value.context(cfg, st, p)
    with_s = effect_value.estimate(cfg, st, "sunday_brunch", p, c)["stress"]
    no_s = effect_value.estimate(with_overrides(cfg, {"effects.pool.sunday_brunch.short_relief": 0}), st,
                                 "sunday_brunch", p, c)["stress"]
    assert with_s > no_s                                                       # the S relief is valued, at the floor too


def test_noise_rule_keeps_the_current_value_unless_the_gain_is_clear():
    """§10.3 (v0.8): a number moves only if the gain in total distance is > 2 x noise and >= 0.05."""
    assert analysis.noise_threshold(0.01) == 0.05 and analysis.noise_threshold(0.04) == pytest.approx(0.08)
    score = lambda d: (0, d, 1)                                                # noqa: E731  (met, distance, rows)
    search = {40: 0.30, 60: 0.29, 80: 0.20}
    assert analysis.pick_with_noise(search, score, 40, 0.05) == (80, pytest.approx(0.10))
    assert analysis.pick_with_noise(search, score, 40, 0.12)[0] == 40          # gain 0.10 within noise: stays
    assert analysis.pick_with_noise({40: 0.30, 60: 0.29}, score, 40, 0.05)[0] == 40


def test_support_off_runs_and_support_targets(cfg):
    """v0.8 (§7.6): the support-off run never fires a support event; the support rows read "she notices" and the
    support-off good-or-better share; the relaxed rows are in the targets."""
    from sim.run import STRESS_NAMES, SUPPORT_OFF_OVERRIDES
    assert analysis.SUPPORT_OFF in STRESS_NAMES
    off_cfg = with_overrides(cfg, SUPPORT_OFF_OVERRIDES)
    off = [engine.run(off_cfg, policies.make("imperfect_careful", load_policies()), s) for s in range(4)]
    assert all(not r["support"] for r in off)
    labels = {label for _, label, *_ in analysis.STRESS_TARGETS}
    assert "S above 30 on >= 2 days of week 5 in >= 60% of runs" in labels
    assert "Median peak T in days 29-35 50-75" in labels and "Median days at T = 100 <= 16" in labels
    rows = {(p, key): (lo, hi) for p, _, key, lo, hi, _ in analysis.STRESS_TARGETS}
    assert rows[("imperfect_careful", "support_she")] == (0.50, 0.75)
    assert rows[(analysis.SUPPORT_OFF, "good_or_better")] == (0.45, 1.0)
    assert analysis.URGENT_COST_MAX == 0.15 and analysis.URGENT_MOVE_GAIN == 0.05


def test_retired_variant_leaves_no_trace(cfg):
    """v0.8 (§7.10): the variant's config block and code paths are gone; runs record no period or halvings."""
    assert "experiment" not in cfg and not hasattr(engine, "period_check") and not hasattr(effects, "routine_halves")
    r = engine.run(cfg, policies.make("imperfect_careful", load_policies()), 0)
    assert "period" not in r and "halvings" not in r and isinstance(r["warning_days"], list)

