"""The day loop. One run = (config, policy, seed) -> summary dict. Deterministic.

Order of a day:
 1. payments arrive (late ones    7. book work, book milestones (effect offer)
    noticed)                      8. pet care, costs (living, fixed, rent, random, effect prices)
 2. shop                          9. missed deadlines, relationship bookkeeping
 3. offers: fixed jobs, the      10. weekly reflection (effect offer)
    story job, acceptance        11. loan repayment; crisis check and lifelines;
 4. day plan, effect time            the parents' ending (the run stops that day)
 5. illness, interruptions       12. stress: S and L for the day, conversion, then the night's sleep
 6. paid work, deliveries,       13. log
    work-milestone effect offers
Events that move long-term stress (payments, rent, the loan, milestones, her week, ...) are
collected during the day with `st.add_long`, short-term stress events (the creature falls ill, a late
payment, a tense evening) with `st.add_short`; both are applied in step 12. After step 12 the
failure-analysis bookkeeping (`failure.track_day`: trap states, goals lost, money value) runs.

v0.5 week 5 (§3.8): client C's urgent commission is a fixed offer (day 29); the creature's illness
adds a vet visit (fixed hours), extra care and a broken night; her deadline evening is day 32 (owner decision; the spec says day 33).
Strain (§7.7): the morning's T sets the chance an evening with her is tense and the extra care need.

v0.6: the day-33 relief evening (−L if her deadline evening was met); moving in together on day 40 (§3.9,
`move_in`, in the morning after the day's payments); after step 12, the early warning (L first above 30) and the
earned support events (§7.9, `support_check`). Support reliefs are queued and applied the next day: "she notices"
with the evening she spends with him, "the creature comforts him" as that day's events.

v0.7: the L floor (stress.py); the day-21 good day (`good_day`); the early warning at L > 35 (config). The §7.10
variant (`experiment.enabled`): routine reliefs halve S at night (`halve_tonight`), and the "held together" period
replaces "she notices" (`period_check`): for its days, the efficiency penalty, the illness risk, the strain on her and
the creature and the support triggers read L instead of T (`State.reacting`); S, conversion and the ending's record
keep the true T.
"""
from . import book as book_mod
from . import costs, effects, failure, lifelines, offers, payments, stress, time_demands
from . import game_calendar as cal
from .metrics import summarize
from .rng import stream
from .state import Plan, State


def new_state(cfg, seed):
    levels = stress.Levels(short=cfg["start"]["stress_short"], long=cfg["start"]["stress_long"], cap=cfg["stress"]["max"])
    st = State(seed=seed, cash=cfg["start"]["cash"], levels=levels, book=book_mod.new_book(cfg, seed))
    st.invoices = payments.receivable_invoices(cfg)
    return st


def run(cfg, policy, seed):
    st = new_state(cfg, seed)
    offer_stream = offers.generate_stream(cfg, seed)
    policy.start(cfg, st, seed, offer_stream if policy.uses_foresight else None)
    for day in range(1, cfg["calendar"]["days"] + 1):
        st.day = day
        policy.morning(cfg, st)   # rescue tests only (failure analysis); a no-op for normal policies
        step(cfg, st, policy, offer_stream)
        if st.parents:
            break
    return summarize(cfg, st, policy)


# --- 1-3: money in, shop, offers -------------------------------------------------------------

def receive_payments(cfg, st, day):
    """Invoices due today arrive (each lowers L, capped per day). An invoice that was expected
    today but doesn't arrive is noticed as late (+L once)."""
    lg = cfg["stress"]["long"]
    paid, st.invoices = payments.due_today(st.invoices, day)
    st.late_noticed_today = 0
    for inv in paid:
        st.cash += inv.amount
        st.record_payment(day, inv, inv.amount)
        st.add_long("payment", lg["payment_arrives"])
    for inv in st.invoices:
        if inv.expected_day == day:
            st.add_long("payment_late", lg["payment_late"])
            st.add_short("payment_late", cfg["stress"]["short"]["payment_late"])
            st.late_noticed_today += 1
            st.log["late_days"].append(day)


def acquire_effect(cfg, st, eid, day):
    st.held.append(eid)
    st.effect_day[eid] = day
    st.cash -= effects.one_off_price(cfg, eid)
    st.log["costs"][eid] += effects.one_off_price(cfg, eid)
    if effects.weekly_price(cfg, eid):
        st.subscriptions[eid] = day   # first week charged today (in costs)


def offer_effect(cfg, st, policy, source, day):
    if not cfg["effects"]["enabled"]:
        return
    st.effect_offer_count += 1
    choices = effects.draw_offer(cfg, st.seed, st.effect_offer_count, day, st.held)
    st.log["offers_by_source"][source] += 1
    if not choices:
        st.log["pool_exhausted"] += 1
        return
    pick = policy.pick_effect(cfg, st, choices, source)
    st.log["picks"].append({"day": day, "source": source, "choices": choices, "pick": pick})
    if pick is None:   # skip: "keeping life simple"
        st.log["skips"].append({"day": day, "source": source})
        st.add_long("skip", -cfg["effects"]["skip_long_relief"])
        return
    acquire_effect(cfg, st, pick, day)


def shop(cfg, st, policy, day):
    if not cfg["effects"]["enabled"]:
        return
    for eid in policy.shop(cfg, st):
        if eid not in st.held:
            acquire_effect(cfg, st, eid, day)
            st.log["offers_by_source"]["shop"] += 1
            st.log["shop_buys"].append({"day": day, "effect": eid})


def accept_offer(cfg, st, offer, day):
    job = offers.accept(cfg, offer, st, effects)
    if offer.regular and "termbase" in st.held:
        st.termbase_clients.add(offer.regular)
    share = effects.deposit_share(cfg, st.held, offer)
    if share:
        job.deposit = payments.deposit(cfg, offer, share, job.rate_multiplier)
        st.cash += job.deposit
        st.log["payments"].append({"day": day, "amount": job.deposit, "source": "deposit", "delay": None})
    st.cap_hit("rate", effects.rate_bonus_raw(cfg, st.held, offer) > effects.cap(cfg, "rate") + 1e-9)
    st.jobs.append(job)
    st.log["offers_accepted"] += 1
    if offer.regular:
        st.log["regular_jobs"][offer.regular] += 1


def take_offers(cfg, st, policy, offer_stream, day):
    if day >= cfg["calendar"]["no_new_work_from_day"]:
        return
    seen = offers.offers_for_day(cfg, offer_stream, day, st, effects)
    st.log["offers_seen"] += len(seen)
    rest = []
    for offer in seen:
        if offer.fixed == "day1":
            accept_offer(cfg, st, offer, day)
        elif offer.fixed == "story":
            forced = cfg["story_job"]["always_taken"]
            take = forced or policy.decide_story(cfg, st, offer)
            st.story_decision = "forced" if forced else ("taken" if take else "declined")
            st.story_declined = not take
            if take:
                accept_offer(cfg, st, offer, day)
        elif offer.fixed == "urgent":
            take_urgent(cfg, st, policy, offer, day)
        else:
            rest.append(offer)
    for offer in policy.choose_offers(cfg, st, rest):
        accept_offer(cfg, st, offer, day)


def take_urgent(cfg, st, policy, offer, day):
    """Client C's week-5 urgent commission (§3.8): declining loses C for the rest of the run (+L)."""
    spec = cfg["week5"]["urgent_commission"]
    forced = spec["always_taken"]
    take = forced or policy.decide_urgent(cfg, st, offer)
    st.urgent_decision = "forced" if forced else ("taken" if take else "declined")
    if take:
        accept_offer(cfg, st, offer, day)
    else:
        st.lost_clients.add(spec["client"])
        st.add_long("urgent_declined", cfg["stress"]["long"]["urgent_declined"])


# --- moving in together (v0.6, §3.9) ---------------------------------------------------------------

def relationship_ok_so_far(cfg, st):
    """The relationship goal on the weeks closed so far (a loan overdue would have ended the run)."""
    e, weeks = cfg["endings"], st.log["rel_weeks"]
    missed = sum(1 for w in weeks if not w["met"])
    return missed <= e["rel_max_weeks_missed"] and all(w["streak"] <= e["rel_max_missed_in_a_row"] for w in weeks)


def move_in(cfg, st, policy, day):
    """Day 40, the lease decision: open with the relationship goal still met and cash >= cost + the
    finance-good bar; the policy decides; moving in pays the cost today."""
    m = cfg["moving_in"]
    if not m["enabled"] or day != m["day"]:
        return
    log = st.log["move_in"]
    log["cash"] = st.cash
    log["open"] = relationship_ok_so_far(cfg, st) and st.cash >= m["cost"] + cfg["endings"]["finance_good_min_value"] - 1e-9
    if log["open"] and policy.decide_move_in(cfg, st):
        pay(st, "moving in", m["cost"])
        st.moved_in = log["moved"] = True


# --- 4-5: plan, effect time, overlaps, illness, interruptions -------------------------------------

def pet_change(cfg, st, plan, day):
    return effects.pet_need_change(cfg, st.held, day, plan.coworking)


def trim_order(cfg, day, planned_her, support_evening=False):
    """What overflow cuts, in order: her time, then book, then paid work. A planned deadline
    evening with her (§3.8) and the evening she steps in (support, v0.6) are kept: that day, book and
    paid work go first."""
    spec = cfg["week5"]["her_deadline_evening"]
    if (day == spec["day"] and planned_her >= spec["min_hours"] - 1e-9) or support_evening:
        return ("book_hours", "paid_hours", "her_hours")
    return ("her_hours", "book_hours", "paid_hours")


def fit_plan(cfg, st, plan, day):
    """Fit the plan into 24 hours. Effect time comes from free time first, then paid time; any
    other overflow is cut in `trim_order`. Returns a dict with the day's leisure, overlaps and
    pet care given."""
    cap_paid = effects.max_paid_hours(cfg, st.held)
    if cap_paid is not None:
        plan.paid_hours = min(plan.paid_hours, cap_paid)
    help_due = st.sitter_help_due if cal.weekday(day) == 7 else 0.0
    effect_time, paid_like = effects.time_costs(cfg, st.held, day, help_due)
    st.log["effect_time_hours"] += effect_time
    effect_time += time_demands.event_hours(cfg, day)   # the vet visit: taken like effect time
    planned_her = plan.her_hours
    pet_target = 0.0 if plan.sitter else plan.pet_hours

    def overlaps():
        read = effects.reading_aloud_hours(cfg, st.held, plan.book_hours)
        quiet = effects.quiet_company_hours(cfg, st.held, plan.book_hours, plan.her_hours)
        walks = effects.evening_walk_hours(cfg, st.held, max(0.0, pet_target - read), plan.her_hours - quiet)
        return read, quiet, walks

    def used(read, quiet, walks):
        lunch = cfg["day"]["lunch_hours"] if plan.paid_hours > 0 else 0.0
        pet_alone = max(0.0, pet_target - read - walks)
        return (plan.sleep_hours + cfg["day"]["routine_hours"] + lunch + effect_time + pet_alone
                + plan.paid_hours + plan.book_hours - quiet + plan.her_hours)

    over = used(*overlaps()) - 24
    if over > 0:
        take = min(over, effect_time, plan.paid_hours)
        plan.paid_hours -= take
        for attr in trim_order(cfg, day, planned_her, day == st.support_evening_day):
            over = used(*overlaps()) - 24
            if over <= 0:
                break
            setattr(plan, attr, max(0.0, getattr(plan, attr) - over))
    read, quiet, walks = overlaps()
    skipped = planned_her >= cfg["her"]["evening_hours"] - 1e-9 and plan.her_hours < cfg["her"]["evening_hours"] - 1e-9
    pet_given = max(pet_target, read + walks)
    st.log["overlap_hours"].update({"reading_aloud": read, "quiet_company": quiet, "evening_walks": walks})
    need = time_demands.pet_care_need(cfg, day, pet_change(cfg, st, plan, day), st.morning_strain)   # fixed at planning time
    return {"leisure": max(0.0, 24 - used(read, quiet, walks)), "read": read, "quiet": quiet, "pet_need": need,
            "walks": walks, "pet_given": pet_given, "paid_like": paid_like, "her_skipped": skipped}


def bad_interruption(cfg, st, day, paid_hours):
    """One of the day's interruptions is a bad one (only on days with paid work)."""
    chance = cfg["stress"]["short"]["bad_interruption_chance"]
    return paid_hours > 0 and stream(st.seed, "bad_interruption", day).random() < chance


def illness_today(cfg, st, day):
    if not stress.illness_possible(cfg, st.high_stress_streak):
        return False
    return stream(st.seed, "illness", day).random() < cfg["stress"]["illness_chance"]


def interruption_share(cfg, st, day, coworking):
    d = cfg["day"]
    base = stream(st.seed, "interruptions", day).uniform(d["interruption_min"], d["interruption_max"])
    return base * effects.interruption_factor(cfg, st.held, coworking)


# --- 6-7: work -------------------------------------------------------------------------------

def segments(cfg, start, hours):
    """Split [start, start+hours) of the work day into (hours, part) with part 0/1/2 =
    morning (first `morning_work_hours`) / middle / evening (beyond `evening_after_hours`)."""
    bounds = [0, cfg["day"]["morning_work_hours"], cfg["day"]["evening_after_hours"], float("inf")]
    out = []
    for part in range(3):
        lo, hi = max(start, bounds[part]), min(start + hours, bounds[part + 1])
        if hi > lo:
            out.append((hi - lo, part))
    return out


def edf(jobs):
    return sorted(jobs, key=lambda j: (j.deadline_day, j.accepted_day, j.id))


def count_projects(cfg, st, hours, base):
    left, count = hours, 0
    for job in edf(st.jobs):
        if left <= 1e-9:
            break
        rate = cfg["work"]["throughput"][job.kind] * base * effects.throughput_multiplier(cfg, st.held, job.offer)
        count += 1
        left -= job.words_left / rate
    return count


def planning_active(st, day):
    """Sunday planning works from the first Sunday after it was taken (the planning session)."""
    if "sunday_planning" not in st.held:
        return False
    taken = st.effect_day["sunday_planning"]
    first_sunday = taken + (7 - cal.weekday(taken)) % 7
    return day > first_sunday


def do_paid_work(cfg, st, hours, base, ctx):
    """Work EDF through the jobs. Returns (jobs finished today, mean effect boost on pay per hour:
    efficiency x throughput x rate effects, averaged over the hours worked)."""
    queue = edf(st.jobs)
    done, weighted = [], 0.0
    for seg_hours, part in segments(cfg, 0, hours):
        raw = effects.segment_efficiency(cfg, st.held, part, ctx)
        while seg_hours > 1e-9 and queue:
            job = queue[0]
            eff, eff_hit = effects.job_efficiency(cfg, st.held, raw, job.kind, ctx)
            thr, thr_hit = effects.throughput_bonus(cfg, st.held, job.offer)
            st.cap_hit("efficiency", eff_hit)
            st.cap_hit("throughput", thr_hit)
            mult = (1 + eff) * (1 + thr)
            rate = cfg["work"]["throughput"][job.kind] * base * mult
            use = min(seg_hours, job.words_left / rate)
            job.words_left -= use * rate
            job.hours_worked += use
            seg_hours -= use
            weighted += use * mult * (1 + job.rate_bonus)
            if job.words_left <= 1e-6:
                done.append(queue.pop(0))
    return done, (weighted / hours if hours > 0 else None)


def deliver(cfg, st, policy, jobs, day):
    terms = effects.pay_terms(cfg, st.held)
    for job in jobs:
        st.jobs.remove(job)
        gross = offers.job_gross(job)
        extra = effects.deposit_extra_days(cfg, job.deposit)
        st.invoices.append(payments.make_invoice(cfg, st.seed, job, day, gross, terms, job.deposit, extra))
        st.completed_jobs += 1
        st.late_jobs += job.late
        st.log["jobs_delivered"].append({"day": day, "id": job.id, "gross": gross, "late": job.late,
                                         "fixed": job.offer.fixed, "regular": job.offer.regular})
        if job.offer.fixed == "urgent":
            st.log["week5"]["urgent_outcome"] = "missed" if job.late else "met"
        if st.completed_jobs % cfg["effects"]["work_milestone_every"] == 0:
            offer_effect(cfg, st, policy, "work_milestone", day)


def do_book_work(cfg, st, policy, hours, read_hours, base, ctx, day):
    if hours <= 0 or st.book.finished:
        return
    bonus, hit = effects.book_speed_bonus(cfg, st.held, ctx)
    st.cap_hit("book", hit)
    speed = cfg["book"]["words_per_hour"] * base * (1 + bonus)
    read = min(read_hours, hours)
    words = (hours - read) * speed + read * speed * effects.reading_aloud_speed(cfg, st.held)
    for _ in range(book_mod.work(st.book, words, hours, day)):
        st.add_long("book_milestone", cfg["stress"]["long"]["book_milestone"])
        offer_effect(cfg, st, policy, "book_milestone", day)


# --- 8: pet care and costs -------------------------------------------------------------------

def pay(st, label, amount):
    st.cash -= amount
    st.log["costs"][label] += amount


def track_pet(cfg, st, plan, fit, day):
    """Returns today's deficit weight (0 if care was enough or the neighbor covered it)."""
    if plan.sitter or fit["pet_given"] + 1e-9 >= fit["pet_need"]:
        return 0.0
    st.log["pet_deficit_days"] += 1
    st.log["deficit_day_list"].append(day)
    weight = effects.pet_deficit_weight(cfg, st.held)
    if time_demands.ill(cfg, day):
        weight *= cfg["week5"]["illness"]["deficit_weight"]
    st.pet_deficit_weighted += weight
    if day < cfg["costs"]["transformation_day"]:
        st.pet_deficit_before_bill += weight
    return weight


def pay_costs(cfg, st, policy, plan, day, ill, deficit_weight):
    saving = effects.living_saving(cfg, st.held)
    for label, amount in costs.scheduled_costs(cfg, day, saving):
        pay(st, label, amount)
    lg = cfg["stress"]["long"]
    st.rent_paid_today = costs.rent_due(cfg, day)
    if st.rent_paid_today:
        pay(st, "rent", st.rent_paid_today)
        st.add_long("rent_paid", lg["rent_paid"])   # withdrawn if rent is paid late tonight (lifelines)
    if day == cfg["costs"]["transformation_day"]:
        st.add_long("pet_event_start", lg["pet_event_start"])
        st.add_short("pet_ill", cfg["stress"]["short"]["pet_ill"])
        pay(st, "pet transformation", costs.transformation_bill(cfg, st.seed, st.pet_deficit_before_bill))
        st.add_long("pet_bill_paid", lg["pet_bill_paid"])
    for label, amount in costs.random_costs(cfg, st.seed, day, deficit_weight, effects.damage_factor(cfg, st.held)):
        pay(st, label, amount)
    if ill:
        c = cfg["costs"]
        pay(st, "illness", stream(st.seed, "illness_cost", day).uniform(c["illness_cost_min"], c["illness_cost_max"]))
    for eid, next_day in list(st.subscriptions.items()):
        if day >= next_day:
            pay(st, eid, effects.weekly_price(cfg, eid))
            st.subscriptions[eid] = next_day + 7
    income = effects.saturday_income(cfg, st.held, day)
    if income:
        st.cash += income
        st.log["payments"].append({"day": day, "amount": income, "source": "side_class", "delay": None})
    if st.deferred_rent and (day >= st.deferred_rent["due_day"] or policy.pay_deferred_rent(cfg, st)):
        pay(st, "rent (late)", st.deferred_rent["amount"])
        st.deferred_paid_today = True
        st.add_long("rent_paid", lg["rent_paid"])
        st.deferred_rent = None


# --- 9: deadlines, her -----------------------------------------------------------------------

def check_deadlines(cfg, st, day):
    for job in st.jobs:
        if job.deadline_day == day and not job.late:
            job.late = True
            st.log["missed_deadline_days"].append(day)
            days = effects.regular_penalty_days(cfg, st.held) if job.offer.regular else cfg["reputation"]["penalty_days"]
            st.reputation_until[job.offer.rep_key] = day + days


def tense_evening(cfg, st, day):
    """§7.7: at high morning stress, an evening (or weekend time) with her may be tense."""
    chance = time_demands.strain(cfg, st.morning_strain)["tense_chance"]
    return chance > 0 and stream(st.seed, "tense", day).random() < chance


def her_deadline(cfg, st, plan, kind, day):
    """Her deadline evening (§3.8): missing it counts as a missed week, plus L."""
    spec = cfg["week5"]["her_deadline_evening"]
    if day != spec["day"]:
        return
    met = kind is not None and plan.her_hours >= spec["min_hours"] - 1e-9
    st.log["week5"]["her_evening"] = "met" if met else "missed"
    if not met:
        st.her_deadline_missed = True
        st.add_long("her_deadline_missed", cfg["stress"]["long"]["her_deadline_missed"])


def close_her_week(cfg, st, day):
    week = cal.week_of(day)
    skipped = week in st.log["her_skipped_weeks"]
    met = time_demands.week_met(cfg, st.week_evenings, st.week_half_days) and not skipped
    if week == cal.week_of(cfg["week5"]["her_deadline_evening"]["day"]) and st.her_deadline_missed:
        met = False
    elif not met and not skipped and st.week_tense_lost > 0:   # would full credit for tense evenings have met it?
        lost = st.week_tense_lost
        if time_demands.week_met(cfg, st.week_evenings + lost, st.week_half_days) or \
                time_demands.week_met(cfg, st.week_evenings, st.week_half_days + lost):
            st.log["her_weeks_lost_to_tense"] += 1
    st.rel_missed_streak = 0 if met else st.rel_missed_streak + 1
    tense = sum(1 for d in st.log["tense_days"] if cal.week_of(d) == week)
    st.log["rel_weeks"].append({"week": week, "met": met, "streak": st.rel_missed_streak, "tense": tense})
    lg = cfg["stress"]["long"]
    st.add_long("her_good_week" if met else "her_week_missed", lg["her_good_week"] if met else lg["her_week_missed"])
    st.week_evenings = st.week_half_days = 0
    st.week_tense_lost = 0.0


def support_evening(cfg, st, plan, day, kind):
    """The evening she steps in (v0.6; or the first evening of the "held together" period, v0.7 variant): it
    counts as an evening with her and is never tense; "she notices" also brings its relief. Returns the day's
    kind of time with her."""
    if day != st.support_evening_day or plan.her_hours < cfg["her"]["evening_hours"] - 1e-9:
        return kind, False
    if st.support_evening_kind == "she":
        s = cfg["support"]["she_notices"]
        st.add_long("support_she", -s["long_relief"])
        st.add_short("support_she", -s["short_relief"])
    return kind or "evening", True


def relief_evening(cfg, st, day):
    """Day 33 (v0.6): a quiet evening together after both deadlines, if her deadline evening was met. In the
    §7.10 variant it also halves S that night."""
    if day == cfg["week5"]["relief_evening"]["day"] and st.log["week5"].get("her_evening") == "met":
        st.add_long("relief_evening", cfg["stress"]["long"]["relief_evening"])
        st.log["relief_evening"] = True
        st.halve_tonight |= effects.routine_halves(cfg)


def good_day(cfg, st, day):
    """Day 21, the good day (v0.7, §3.10): an event relief if week 3's need with her was met and no deadline
    was missed in week 3. Runs after the week's relationship bookkeeping."""
    lg = cfg["stress"]["long"]
    if day != lg["good_day_day"]:
        return
    week = cal.week_of(day)
    met = any(w["week"] == week and w["met"] for w in st.log["rel_weeks"])
    missed = any(cal.week_of(d) == week for d in st.log["missed_deadline_days"])
    if met and not missed:
        st.add_long("good_day", lg["good_day"])
        st.log["good_day"] = True


def track_her(cfg, st, plan, fit, day):
    kind = time_demands.count_her_time(cfg, day, plan.her_hours, effects.half_day_hours(cfg, st.held),
                                       effects.crunch_evenings(cfg, st.held))
    kind, supported = support_evening(cfg, st, plan, day, kind)
    if kind:
        st.log["her_days"].append(day)
    if kind == "half_day" and "sunday_brunch" in st.held:
        pay(st, "sunday_brunch", effects.per_use_price(cfg, "sunday_brunch"))
        if effects.routine_halves(cfg):
            st.halve_next_night = True      # §7.10 variant: brunch halves S the next night
        else:
            st.add_long("brunch", -effects.brunch_long_relief(cfg, st.held))
    credit = 1.0
    if kind and not supported and tense_evening(cfg, st, day):
        credit = cfg["strain"]["tense_counts_as"]
        st.week_tense_lost += 1 - credit
        st.log["tense_days"].append(day)
        st.add_short("tense_evening", cfg["stress"]["short"]["tense_evening"])
        st.add_long("tense_evening", cfg["stress"]["long"]["tense_evening"])
    st.week_evenings += credit if kind == "evening" else 0
    st.week_half_days += credit if kind == "half_day" else 0
    her_deadline(cfg, st, plan, kind, day)
    relief_evening(cfg, st, day)
    if fit["her_skipped"] and "shared_calendar" in st.held:
        st.log["her_skipped_weeks"].add(cal.week_of(day))
    if cal.is_week_end(day):
        close_her_week(cfg, st, day)


# --- 11: end of day: loan, crisis, parents' ending ---------------------------------------------

def end_of_day_cash(cfg, st, policy, day):
    if lifelines.loan_open(st):
        st.repaid_today = lifelines.repay_loan(cfg, st, policy.loan_repayment(cfg, st), day) > 0
    st.log["cash_pre_lifeline"].append(st.cash)
    if st.cash < 0:
        st.log["crisis_days"].append(day)
        st.log["crisis_causes"][day] = failure.crisis_causes(cfg, st, day)
        lifelines.resolve_crisis(cfg, st, day, policy.lifeline_order(cfg, st))
    reason = lifelines.parents_reason(cfg, st, day)
    if reason:
        st.parents_day, st.parents_reason = day, reason
    st.rent_paid_today = 0


# --- 12: stress --------------------------------------------------------------------------------

def her_crunch_evening(cfg, day):
    return cal.week_of(day) in cfg["her"]["crunch_weeks"] and not cal.is_weekend(day)


def short_day(cfg, st, plan, fit, day, bad):
    """The day's S drivers (§7.2), from the plan as fitted into the day."""
    cut = max(0.0, cfg["day"]["default_sleep_hours"] - plan.sleep_hours)
    short_night = plan.sleep_hours < cfg["stress"]["short"]["short_night_hours"]
    st.short_night_streak = st.short_night_streak + 1 if short_night else 0
    due = [j for j in st.jobs if j.deadline_day == day + 1 and j.words_left > 0]
    session = min(effects.param(cfg, "writing_group", "session_hours"), plan.book_hours) if plan.writing_session else 0.0
    book_relief, hit = effects.book_relief_per_hour(cfg, st.held)
    session_relief, session_hit = effects.book_relief_per_hour(cfg, st.held, session=True)
    st.cap_hit("stress_relief", hit or (session > 0 and session_hit))
    st.last_sleep_cut = cut
    return stress.ShortDay(
        paid_hours=plan.paid_hours + fit["paid_like"],
        sleep_cut=cut, short_night_streak=st.short_night_streak,
        deadlines_tomorrow=sum(1 for j in due if not j.offer.rush), rush_deadlines_tomorrow=sum(1 for j in due if j.offer.rush),
        rush_in_progress=any(j.offer.rush for j in st.jobs), rush_extra=effects.rush_extra_stress(cfg, st.held),
        bad_interruption=bad, obligations=fit["obligations"],
        leisure_hours=min(fit["leisure"], cfg["day"]["leisure_hours_cap"]),
        leisure_multiplier=effects.leisure_multiplier(cfg, st.held),
        her_hours=plan.her_hours - fit["quiet"], her_crunch_evening=her_crunch_evening(cfg, day),
        book_hours=plan.book_hours - fit["quiet"] - session, book_relief_per_hour=book_relief,
        overlap_hours=fit["quiet"], overlap_relief=effects.param(cfg, "quiet_company", "overlap_relief"),
        session_hours=session, session_relief_per_hour=session_relief,
        extra_relief=effects.daily_relief(cfg, st.held, fit["pet_given"], day),
        events=sum(delta for _, delta in st.short_events),
        no_paid_relief=not effects.routine_halves(cfg),
    )


def rent_due_soon_short(cfg, st, day):
    """Rent (or deferred rent) due within the window, and cash below it."""
    window = cfg["stress"]["long"]["rent_window_days"]
    due = [cfg["costs"]["rent"] for r in cfg["costs"]["rent_days"] if 1 <= r - day <= window]
    if st.deferred_rent and st.deferred_rent["due_day"] - day <= window:
        due.append(st.deferred_rent["amount"])
    return any(st.cash < amount for amount in due)


def long_day(cfg, st, day, deficit_weight, leisure):
    """The day's L drivers (§7.3): the situation at the end of the day, plus the collected events and the
    effects' everyday reliefs (labeled by effect id)."""
    cost = costs.daily_running_cost(cfg, day, effects.living_saving(cfg, st.held))
    effect_reliefs = [(eid, -v) for eid, v in effects.daily_long_reliefs(cfg, st.held, day, leisure)]
    return stress.LongDay(
        runway_days=st.cash / cost, rent_due_soon_short=rent_due_soon_short(cfg, st, day),
        loan_open=lifelines.loan_open(st), crunch_week=cal.week_of(day) in cfg["her"]["crunch_weeks"],
        pet_deficit=deficit_weight, events=st.long_events + effect_reliefs, day=day,
    )


def halve_tonight(cfg, st, plan, fit, day):
    """§7.10 variant: tonight S is halved (once at most) after a day with no paid work (the same test as the S
    driver), the long walk, the relief evening, or the night after a brunch."""
    if not effects.routine_halves(cfg):
        return False
    no_paid = plan.paid_hours + fit["paid_like"] <= 0
    return st.halve_tonight or no_paid or effects.long_walk_today(st.held, day)


def update_stress(cfg, st, plan, fit, day, bad, deficit_weight):
    lv = st.levels
    long = long_day(cfg, st, day, deficit_weight, fit["leisure"])
    st.stress_today = stress.end_of_day(cfg, lv, short_day(cfg, st, plan, fit, day, bad), long)
    for label, delta in long.events:
        st.log["long_events"][label] += delta
    for label, delta in st.short_events:
        st.log["short_events"][label] += delta
    st.long_events, st.short_events = [], []
    st.log["short"].append(lv.short)
    st.log["long"].append(lv.long)
    level = lv.long if st.reacting("illness") else st.stress_today
    st.high_stress_streak = st.high_stress_streak + 1 if level > cfg["stress"]["illness_threshold"] else 0
    early_warning(cfg, st, day)
    support_check(cfg, st, day)
    period_check(cfg, st, day)
    halve = halve_tonight(cfg, st, plan, fit, day)
    st.log["halvings"] += halve
    stress.sleep_recovery(cfg, lv, plan.sleep_hours, halve)


# --- v0.6: early warning and support (§7.9) -------------------------------------------------------------

def early_warning(cfg, st, day):
    """The warning sign when L first passes the warning level (end of day; policies see it)."""
    w = cfg["early_warning"]
    if w["enabled"] and st.warning_day is None and st.levels.long > w["long_above"]:
        st.warning_day = st.log["warning_day"] = day


def she_earned(cfg, st, day):
    s = cfg["support"]["she_notices"]
    recent = st.log["rel_weeks"][-s["no_missed_weeks"]:]
    calm = not any(day - s["no_tense_days"] < d <= day for d in st.log["tense_days"])
    return all(w["met"] for w in recent) and calm


def creature_earned(cfg, st):
    return st.pet_deficit_weighted <= cfg["support"]["creature_comforts"]["max_deficit_days"] + 1e-9


def support_check(cfg, st, day):
    """§7.9: at the end of a day with L or T high, each support event fires once per run if earned.
    Their reliefs are queued for tomorrow, so the day's levels stay as recorded; nothing fires on the
    last day (no tomorrow). In the §7.10 variant "she notices" is replaced by the period, and during the
    period the T trigger reads L."""
    s, fired = cfg["support"], st.log["support"]
    total = st.levels.long if st.reacting("support") else st.stress_today
    high = st.levels.long >= s["trigger_long"] - 1e-9 or total >= s["trigger_total"] - 1e-9
    if not s["enabled"] or not high or day >= cfg["calendar"]["days"]:
        return
    replaced = cfg["experiment"]["enabled"]
    if "she" not in fired and not replaced and she_earned(cfg, st, day):
        fired["she"] = day
        st.support_evening_day, st.support_evening_kind = day + 1, "she"
    if "creature" not in fired and creature_earned(cfg, st):
        fired["creature"] = day
        c = s["creature_comforts"]
        st.pending_long.append(("support_creature", -c["long_relief"]))
        st.pending_short.append(("support_creature", -c["short_relief"]))


# --- v0.7 variant: the "held together" period (§7.10) -------------------------------------------------

def period_earned(cfg, st, day):
    """(earned, length): he kept the relationship up (<= 1 missed week so far, none in the last 2 closed weeks)
    and was there for her in her crunch week (>= 2 evenings with her in week 4, a closed week); looking after the
    creature too (<= 2 weighted deficit days) adds a day, or is required in "both_required"."""
    p = cfg["experiment"]["period"]
    weeks = st.log["rel_weeks"]
    missed = sum(1 for w in weeks if not w["met"])
    recent = weeks[-p["no_missed_recent_weeks"]:]
    crunch = cal.week_of(day) > p["crunch_week"] and \
        sum(1 for d in st.log["her_days"] if cal.week_of(d) == p["crunch_week"]) >= p["crunch_evenings"]
    her = missed <= p["max_missed_weeks"] and all(w["met"] for w in recent) and crunch
    creature = st.pet_deficit_weighted <= p["max_deficit_days"] + 1e-9
    if p["mode"] == "both_required":
        return her and creature, p["days_with_creature"]
    return her, p["days_with_creature"] if creature else p["days"]


def period_check(cfg, st, day):
    """§7.10: once per run, at the end of the first day with T >= 70 on which it is earned, the period starts
    the next morning; its first evening is spent together (like "she notices", without its relief)."""
    e = cfg["experiment"]
    if not (e["enabled"] and e["period_enabled"]) or st.log["period"] or day >= cfg["calendar"]["days"]:
        return
    if st.stress_today < e["period"]["trigger_total"] - 1e-9:
        return
    earned, length = period_earned(cfg, st, day)
    if earned:
        st.log["period"] = {"day": day, "length": length}
        st.period_days = set(range(day + 1, day + 1 + length))
        st.period_suspends = tuple(e["period"]["suspends"])
        st.support_evening_day, st.support_evening_kind = day + 1, "period"


# --- the day ---------------------------------------------------------------------------------

def step(cfg, st, policy, offer_stream):
    day = st.day
    st.morning_stress = st.stress
    st.morning_strain = st.levels.long if st.reacting("strain") else st.stress   # §7.10 period: strain reads L
    st.halve_tonight, st.halve_next_night = st.halve_next_night, False
    st.long_events, st.pending_long = st.pending_long, []
    st.short_events, st.pending_short = st.pending_short, []
    receive_payments(cfg, st, day)
    move_in(cfg, st, policy, day)
    if day == offer_stream["pe_switch_day"]:
        st.add_long("pe_switch", cfg["stress"]["long"]["pe_switch"])
    shop(cfg, st, policy, day)
    take_offers(cfg, st, policy, offer_stream, day)

    plan = policy.plan_day(cfg, st)
    if day == st.support_evening_day:   # she steps in: the evening is spent together
        plan.her_hours = max(plan.her_hours, cfg["her"]["evening_hours"])
    st.log["slips"].update({"her": plan.her_slip, "pet": plan.pet_slip})
    obligations = time_demands.obligations(cfg, plan, day)
    fit = fit_plan(cfg, st, plan, day)
    fit["obligations"] = obligations
    st.log["obligations"].append(obligations)
    if time_demands.strain(cfg, st.morning_strain)["pet_extra_hours"] > 0:
        st.log["unsettled_days"] += 1
    plan.sleep_hours -= time_demands.broken_night(cfg, day)   # the creature's first ill night (counted as cut sleep)
    if cal.weekday(day) == 7:
        st.sitter_help_due = 0.0
    if plan.sitter:
        st.sitter_week = cal.week_of(day)
        st.sitter_help_due += effects.param(cfg, "neighbor_sitter", "help_hours_next_sunday")
    if plan.writing_session and plan.book_hours > 0:
        st.writing_week = cal.week_of(day)
    ill = illness_today(cfg, st, day)
    st.ill_today = ill
    if ill:
        st.log["illness_days"] += 1
        fit["leisure"] += plan.paid_hours + plan.book_hours
        plan.paid_hours = plan.book_hours = 0.0
    lost = interruption_share(cfg, st, day, plan.coworking)
    bad = bad_interruption(cfg, st, day, plan.paid_hours)
    paid_eff, book_eff = plan.paid_hours * (1 - lost), plan.book_hours * (1 - lost)

    base = stress.efficiency(cfg, st.level_for("efficiency")) * (1 - cfg["stress"]["sleep_cut_efficiency"] * st.last_sleep_cut)
    projects = count_projects(cfg, st, paid_eff, base) if paid_eff > 0 else 0
    tasks = projects + (1 if book_eff > 0 and not st.book.finished else 0)
    ctx = {"paid_projects": projects, "tasks": tasks, "paid_hours": plan.paid_hours, "coworking": plan.coworking,
           "planning_active": planning_active(st, day), "writing_week": st.writing_week == cal.week_of(day)}
    finished, effect_mult = do_paid_work(cfg, st, paid_eff, base, ctx) if paid_eff > 0 else ([], None)
    deliver(cfg, st, policy, finished, day)
    do_book_work(cfg, st, policy, book_eff, fit["read"] * (1 - lost), base, ctx, day)
    if paid_eff > 0:
        st.workdays += 1
        st.single_project_days += projects == 1
    st.multi_task_days += tasks >= 2
    for name in effects.active_synergies(cfg, st.held):
        st.log["synergy_days"][name] += 1

    deficit_weight = track_pet(cfg, st, plan, fit, day)
    pay_costs(cfg, st, policy, plan, day, ill, deficit_weight)
    check_deadlines(cfg, st, day)
    track_her(cfg, st, plan, fit, day)
    good_day(cfg, st, day)

    if day in cfg["effects"]["weekly_reflection_days"]:
        offer_effect(cfg, st, policy, "weekly_reflection", day)
    end_of_day_cash(cfg, st, policy, day)
    update_stress(cfg, st, plan, fit, day, bad, deficit_weight)
    log_day(st, plan, effect_mult)
    failure.track_day(cfg, st, policy, day)


def log_day(st, plan, effect_mult):
    st.log["cash"].append(st.cash)
    st.log["stress"].append(st.stress_today)
    st.log["paid_hours"].append(plan.paid_hours)
    st.log["book_hours"].append(plan.book_hours)
    st.log["effect_mult"].append(effect_mult)


__all__ = ["run", "Plan"]
