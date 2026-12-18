"""Living costs as period purchases: does taking them in lumps change any result beyond seed noise?

Runs the five player policies (no greedy-optimal: it is a search) in the main variant (effects on, story job
declinable) at the frozen config, once with living costs taken daily (the round-8 baseline) and once per
schedule variant in `costs.living_schedule.variants`. Each variant is compared with the baseline on the same seeds.

Noise (round 8's method, §10.9): a row's change counts as beyond seed noise when |variant - daily| is more than
NOISE_Z standard deviations of that difference over BOOT paired bootstrap resamples of the seeds (the baseline and
the variant resampled with the same seed indices).

    python -m sim.run --living-costs          # run everything and write sim/reports/LIVING_COSTS_CHECK.md
    python -m sim.run --living-costs-report   # rebuild the report from the saved results
"""
from collections import Counter

import numpy as np
import yaml

from . import costs, experiments
from . import game_calendar as cal
from .config import with_overrides

BOOT = 200
NOISE_Z = 2
SEED = 20261216                 # the bootstrap's own seed (the report is deterministic)
BASE = "daily"
ORDER_MIN_SHARE = 0.01          # lifeline orders shown when used in >= 1% of a policy's runs in any variant
CASH_DAYS = (6, 14, 15, 16, 27, 29, 30, 31, 32, 35)
NAMES = {"daily": "Daily (round 8)", "weekly": "A weekly", "weekly_sunday": "A, Sunday groceries",
         "weekly_monthly_day15": "B day 15", "weekly_monthly_day30": "B day 30", "weekly@average": "A, avg runway",
         "weekly_sunday@average": "A Sun, avg runway",
         "weekly_monthly_day15@average": "B15, avg runway", "weekly_monthly_day30@average": "B30, avg runway"}
ADOPTED = "weekly@average"      # Nancy, 2026-12-17: schedule A, groceries on Saturday, runway at the daily average
SUNDAY = "weekly_sunday@average"
SUNDAY_ROWS = ("Parents' ending", "Crisis (cash < 0 at least once)", "Lifeline used: rent late", "Lifeline used: borrow",
               "Lowest cash, median ($)", "Best ending", "Good or better", "Moves in (of all runs)",
               "Misses the stress goal", "Average T")
POLICY_NAMES = {"imperfect_careful": "Imperfect careful", "careful": "Careful (ideal)", "book_heavy": "Book-heavy",
                "grinder": "Grinder", "careless": "Careless"}
LIFELINE = {"rent_late": "rent late", "early_payment": "early payment", "borrow": "borrow"}


# --- runs --------------------------------------------------------------------------------------------------

AVG = "@average"               # diagnostic suffix: the same lumps, but the runway read as cash / the daily cost


def variant_config(cfg, variant):
    main = experiments.variant_cfg(cfg, True, False)
    if variant == BASE:
        return with_overrides(main, {"costs.living_schedule.enabled": False})
    name, average = variant.removesuffix(AVG), variant.endswith(AVG)
    return with_overrides(main, {"costs.living_schedule.enabled": True, "costs.living_schedule.variant": name,
                                 "costs.living_schedule.runway": "average" if average else "purchases"})


def variants(cfg):
    return [BASE] + list(cfg["costs"]["living_schedule"]["variants"])


def diagnostics(cfg):
    return [v + AVG for v in cfg["costs"]["living_schedule"]["variants"]]


def run_all(cfg, pcfg, n_seeds, log=print):
    runs = {}
    for v in variants(cfg) + diagnostics(cfg):
        for pol in experiments.PLAYER_POLICIES:
            runs[(v, pol)] = experiments.run_batch(variant_config(cfg, v), pcfg, pol, range(n_seeds), keep=True)
        log(f"living costs: {v}")
    return {"seeds": n_seeds, "config": cfg, "variants": variants(cfg), "diagnostics": diagnostics(cfg), "runs": runs}


# --- rows: per-run vectors, so the bootstrap is a resample of indices ----------------------------------------

def order_text(lifelines):
    return " → ".join(LIFELINE[n] for n in lifelines) if lifelines else "none"


def mean_row(values):
    v = np.asarray(values, dtype=float)
    return lambda idx: float(v[idx].mean())


def ratio_row(num, den):
    n, d = np.asarray(num, dtype=float), np.asarray(den, dtype=float)
    return lambda idx: float(n[idx].sum() / d[idx].sum()) if d[idx].sum() else float("nan")


def median_row(values):
    v = np.asarray(values, dtype=float)
    return lambda idx: float(np.median(v[idx]))


def rows_for(runs, orders):
    """[(label, kind, value function of seed indices)]; kind sets the number format."""
    good = [r["tier"] in ("best", "good") for r in runs]
    rows = [
        ("Parents' ending", "share", mean_row([r["parents"] for r in runs])),
        ("Crisis (cash < 0 at least once)", "share", mean_row([r["crisis"] for r in runs])),
        ("Crisis days per run", "num", mean_row([r["crisis_days"] for r in runs])),
        ("Lifelines used per run", "num", mean_row([len(r["lifelines"]) for r in runs])),
    ]
    rows += [(f"Lifeline used: {LIFELINE[k]}", "share", mean_row([k in r["lifelines"] for r in runs])) for k in LIFELINE]
    rows += [(f"Lifeline order: {o}", "share", mean_row([order_text(r["lifelines"]) == o for r in runs])) for o in orders]
    rows += [
        ("Lowest cash falls in days 28-35", "share", mean_row([28 <= r["min_cash_day"] <= 35 for r in runs])),
        ("Lowest cash, median ($)", "money", median_row([r["min_cash"] for r in runs])),
        ("Finances good", "share", mean_row([r["finance_tier"] == "good" for r in runs])),
        ("Best ending", "share", mean_row([r["tier"] == "best" for r in runs])),
        ("Good or better", "share", mean_row(good)),
        ("Moves in (of good-or-better runs)", "share", ratio_row([g and r["moved_in"] for g, r in zip(good, runs)], good)),
        ("Moves in (of all runs)", "share", mean_row([r["moved_in"] for r in runs])),
        ("Longest gap without a job payment, median (days)", "days", median_row([r["longest_pay_gap"] for r in runs])),
        ("Longest gap without a job payment <= 10 days", "share", mean_row([r["longest_pay_gap"] <= 10 for r in runs])),
        ("Misses the stress goal", "share", mean_row([not r["goals"]["stress"] for r in runs])),
        ("Average T", "num", mean_row([r["mean_stress"] for r in runs])),
    ]
    return rows


def lifeline_orders(results, pol):
    """Lifeline orders used in >= ORDER_MIN_SHARE of a policy's runs in any variant (by baseline share)."""
    counts = {v: Counter(order_text(r["lifelines"]) for r in results["runs"][(v, pol)]) for v in results["variants"]}
    n = results["seeds"]
    keep = {o for c in counts.values() for o, k in c.items() if o != "none" and k / n >= ORDER_MIN_SHARE}
    return sorted(keep, key=lambda o: (-counts[BASE][o], o))


def compare(results, names=None, base=BASE):
    """{policy: [row dicts with the value per variant, and per non-baseline variant: diff, sd, flag]}."""
    names = names or results["variants"]
    n = results["seeds"]
    idx = np.random.default_rng(SEED).integers(0, n, (BOOT, n))
    full = np.arange(n)
    out = {}
    for pol in experiments.PLAYER_POLICIES:
        orders = lifeline_orders(results, pol)
        per_variant = {v: rows_for(results["runs"][(v, pol)], orders) for v in names}
        table = []
        for i, (label, kind, _) in enumerate(per_variant[base]):
            base_fn = per_variant[base][i][2]
            row = {"label": label, "kind": kind, "values": {}, "diff": {}, "sd": {}, "flag": {}}
            for v in names:
                fn = per_variant[v][i][2]
                row["values"][v] = fn(full)
                if v == base:
                    continue
                diffs = np.array([fn(ix) - base_fn(ix) for ix in idx])
                diffs = diffs[~np.isnan(diffs)]
                diff, sd = fn(full) - base_fn(full), (float(np.std(diffs)) if len(diffs) > 1 else 0.0)
                row["diff"][v], row["sd"][v] = diff, sd
                row["flag"][v] = bool(abs(diff) > NOISE_Z * sd) if sd > 0 else bool(abs(diff) > 1e-12)
            table.append(row)
        out[pol] = table
    return out


def median_cash(results, pol, days=CASH_DAYS):
    """{variant: {day: median end-of-day cash before lifelines}} (runs still going on that day)."""
    out = {}
    for v in results["variants"]:
        runs = results["runs"][(v, pol)]
        out[v] = {d: float(np.median([r["cash_series"][d - 1] for r in runs if len(r["cash_series"]) >= d])) for d in days}
    return out


def crisis_day_shares(results, pol, top=6):
    """{variant: Counter(first crisis day)}: where the first day with cash < 0 moves."""
    out = {}
    for v in results["variants"]:
        out[v] = Counter(next((d + 1 for d, c in enumerate(r["cash_series"]) if c < 0), None)
                         for r in results["runs"][(v, pol)])
        out[v].pop(None, None)
    return out


# --- report ------------------------------------------------------------------------------------------------

def fmt(kind, x):
    if x != x:
        return "–"
    return {"share": f"{x:.1%}", "money": f"${x:,.0f}", "days": f"{x:.0f}"}.get(kind, f"{x:.2f}")


def fmt_diff(kind, d, sd):
    if kind == "share":
        return f"{d * 100:+.1f} (±{NOISE_Z * sd * 100:.1f})"
    if kind == "money":
        return f"{d:+,.0f} (±{NOISE_Z * sd:,.0f})"
    return f"{d:+.2f} (±{NOISE_Z * sd:.2f})"


def schedule_table(cfg, variant):
    """One row per week, one column per weekday: the purchases due (amount and a short label)."""
    items = costs.purchases(cfg["costs"]["living_schedule"]["variants"][variant])
    short = {"weekly groceries": "groceries", "household and pharmacy": "household", "phone and internet": "phone+net",
             "utilities": "utilities", "insurance": "insurance"}
    lines = ["| Week | Mon | Tue | Wed | Thu | Fri | Sat | Sun | Week total |", "|---|---|---|---|---|---|---|---|---|"]
    for w in range(1, cfg["calendar"]["days"] // 7 + 1):
        cells, total = [], 0
        for d in range(7 * (w - 1) + 1, 7 * w + 1):
            due = [(a, lab) for day, a, lab, _ in items if day == d]
            total += sum(a for a, _ in due)
            text = " + ".join(f"{a} {short.get(lab, 'bills' if 'monthly' in lab else '')}".strip() for a, lab in due)
            cells.append(f"d{d}: {text}" if text else f"d{d}: –")
        lines.append(f"| {w} | " + " | ".join(cells) + f" | ${total:,} |")
    return lines


def legend(cfg, variant):
    rows = ["| Purchase | Days | $ each | $ over the run |", "|---|---|---|---|"]
    for item in cfg["costs"]["living_schedule"]["variants"][variant]:
        days = item.get("days", [item.get("day")])
        tag = " (frugal cooking cuts it)" if item.get("groceries") else ""
        rows.append(f"| {item['label']}{tag} | {', '.join(map(str, days))} | {item['amount']} | {item['amount'] * len(days):,} |")
    rows.append(f"| **Total** | | | **{costs.schedule_total(cfg['costs']['living_schedule']['variants'][variant]):,}** |")
    return rows


def comparison_table(results, table):
    vs = results["variants"]
    head = "| Row | " + " | ".join(NAMES.get(v, v) for v in vs) + " | " + \
        " | ".join(f"Δ {NAMES.get(v, v)} (±noise)" for v in vs[1:]) + " |"
    lines = [head, "|" + "---|" * (1 + len(vs) + len(vs) - 1)]
    for row in table:
        vals = [fmt(row["kind"], row["values"][v]) for v in vs]
        diffs = [("**" + fmt_diff(row["kind"], row["diff"][v], row["sd"][v]) + " ⚑**") if row["flag"][v]
                 else fmt_diff(row["kind"], row["diff"][v], row["sd"][v]) for v in vs[1:]]
        lines.append(f"| {row['label']} | " + " | ".join(vals) + " | " + " | ".join(diffs) + " |")
    return lines


def flagged(results, comparison):
    out = []
    for pol, table in comparison.items():
        for row in table:
            for v in results["variants"][1:]:
                if row["flag"][v]:
                    out.append((pol, v, row))
    return out


def diagnostic_section(results, comparison):
    """For the rows beyond noise: the same lumps with the runway read at the daily average (cash / $50), to split
    'cash leaves in lumps' from 'the runway sees a lump coming'."""
    diag = results.get("diagnostics") or []
    if not diag:
        return []
    dcomp = compare(results, [BASE] + diag)
    L = ["## Diagnostic: the same lumps, runway at the daily average", "",
         "For each row beyond noise above: the variant as run (runway walks the purchases due) and the same purchases "
         "with the runway read as cash ÷ the daily cost, as when costs are taken daily. It shows which part of a change "
         "comes from the runway reading. This reading is the one adopted (2026-12-17).", "",
         "| Policy | Row | Daily | Variant | Δ | Same lumps, avg runway | Δ (±noise) |", "|---|---|---|---|---|---|---|"]
    for pol, v, row in flagged(results, comparison):
        drow = next(r for r in dcomp[pol] if r["label"] == row["label"])
        dv = v + AVG
        d_text = fmt_diff(row["kind"], drow["diff"][dv], drow["sd"][dv]) + (" ⚑" if drow["flag"][dv] else "")
        L.append(f"| {POLICY_NAMES[pol]} | {NAMES.get(v, v)}: {row['label']} | {fmt(row['kind'], row['values'][BASE])} | "
                 f"{fmt(row['kind'], row['values'][v])} | {fmt_diff(row['kind'], row['diff'][v], row['sd'][v])} | "
                 f"{fmt(row['kind'], drow['values'][dv])} | {d_text} |")
    return L + [""]


def sunday_section(results, note):
    """Groceries on Sunday vs Saturday, both with the adopted runway reading: is the swap within noise?"""
    if SUNDAY not in results.get("diagnostics", []):
        return []
    names = [BASE, ADOPTED, SUNDAY]
    vs_sat = compare(results, [ADOPTED, SUNDAY], base=ADOPTED)
    vs_daily = compare(results, names)
    n_rows = sum(len(t) for t in vs_sat.values())
    flags = [(pol, r) for pol, t in vs_sat.items() for r in t if r["flag"][SUNDAY]]
    L = ["## Sunday grocery run", "",
         "Schedule A with the grocery run on Sunday (days 7, 14, …, 42) and household items on Saturday (`weekly_sunday`), "
         "both read with the adopted runway (cash ÷ $50 a day). Δ Sun − Sat compares it with the adopted Saturday schedule "
         "on the same seeds; Δ Sun − daily compares it with round 8. Same noise method; **⚑** = beyond noise.", "",
         f"Across all {n_rows} rows (every policy), Sunday vs Saturday: **{len(flags)} beyond noise**"
         + (": " + "; ".join(f"{POLICY_NAMES[p]}, {r['label']} {fmt_diff(r['kind'], r['diff'][SUNDAY], r['sd'][SUNDAY])}"
                             for p, r in flags) if flags else "") + ".", "",
         "| Policy | Row | Daily | A Sat (adopted) | A Sun | Δ Sun − Sat (±noise) | Δ Sun − daily (±noise) |",
         "|---|---|---|---|---|---|---|"]
    for pol in vs_sat:
        for r_sat in vs_sat[pol]:
            if r_sat["label"] not in SUNDAY_ROWS:
                continue
            r_day = next(r for r in vs_daily[pol] if r["label"] == r_sat["label"])
            k = r_sat["kind"]
            d1 = fmt_diff(k, r_sat["diff"][SUNDAY], r_sat["sd"][SUNDAY]) + (" ⚑" if r_sat["flag"][SUNDAY] else "")
            d2 = fmt_diff(k, r_day["diff"][SUNDAY], r_day["sd"][SUNDAY]) + (" ⚑" if r_day["flag"][SUNDAY] else "")
            L.append(f"| {POLICY_NAMES[pol]} | {r_sat['label']} | {fmt(k, r_day['values'][BASE])} | "
                     f"{fmt(k, r_sat['values'][ADOPTED])} | {fmt(k, r_sat['values'][SUNDAY])} | {d1} | {d2} |")
    return L + ["", note.get("sunday", "").strip(), ""]


def write(results, out_dir, commentary_path):
    cfg = results["config"]
    note = yaml.safe_load(open(commentary_path)) if commentary_path.exists() else {}
    comparison = compare(results)
    flags = flagged(results, comparison)
    L = ["# Living costs as period purchases: the check", "",
         f"Frozen economy (round 8), {results['seeds']:,} seeds, the five player policies in the main variant (effects on, "
         "story job declinable). No searches, no sweep, no tuning. Generated by `python -m sim.run --living-costs` "
         "(rebuild from saved results: `--living-costs-report`). **Adopted 2026-12-17 (Nancy): schedule A, grocery run on "
         "Saturday, runway read at the daily average** — the columns *A, avg runway* (`weekly@average`).", ""]
    L += ["## Summary", "", note.get("summary", "(commentary missing)").strip(), ""]
    L += ["## The schedules", "",
          "Every schedule totals exactly 48 × 42 = **$2,016** over days 1–42 (a unit test checks it), so only the timing "
          "changes. Rent ($1,500 on day 31), pet food (daily), the vet bills, the pet bill on day 30 and the random costs "
          "are untouched. Days 1, 8, 15, 22, 29, 36 are Mondays. Frugal cooking (−$6/day when taken daily) takes the "
          "same run total, $252, off the six grocery runs instead ($42 each).", ""]
    for v in results["variants"][1:]:
        L += [f"### {NAMES.get(v, v)} (`{v}`)", ""] + schedule_table(cfg, v) + [""] + legend(cfg, v) + [""]
    L += ["## Method", "",
          "- Living costs follow the schedule everywhere the simulator uses them: the day's costs, `scheduled_costs`, the "
          "policies' cash projections (`effect_value`: crisis risk, the moving-in valuation, frugal cooking's value), the "
          "runway (the L load and the trap states `cash_low` and `broke_with_loan`) and the policies' cash reserves (shop, "
          "loan repayment).",
          "- Runway with a schedule = how many days the cash covers walking forward through the purchases actually due "
          "(a partial day counts its share), instead of cash ÷ $50. See Open issues.",
          f"- Δ = variant − daily on the same seeds. Noise = ±{NOISE_Z} standard deviations of Δ over {BOOT} paired bootstrap "
          "resamples of the seeds (round 8's method, applied to the difference). **⚑** = beyond noise.",
          f"- {sum(len(t) for t in comparison.values()) * (len(results['variants']) - 1)} row × variant comparisons: about "
          "1 in 20 would be flagged by chance alone, and because both arms share their seeds, even very small real "
          "changes are flagged. Read the flags by size; a flag on a row whose size doesn't matter to any target is "
          "reported but not treated as a finding.",
          "- Daily mode reproduces round 8 bit for bit (checked against the saved round-8 runs), so the daily column is "
          "round 8's result.", ""]
    L += ["## Rows beyond noise", ""]
    if flags:
        L += ["| Policy | Variant | Row | Daily | Variant | Δ (±noise) |", "|---|---|---|---|---|---|"]
        for pol, v, row in flags:
            L.append(f"| {POLICY_NAMES[pol]} | {NAMES.get(v, v)} | {row['label']} | {fmt(row['kind'], row['values'][BASE])} | "
                     f"{fmt(row['kind'], row['values'][v])} | {fmt_diff(row['kind'], row['diff'][v], row['sd'][v])} |")
    else:
        L.append("None.")
    L += ["", note.get("flags", "").strip(), ""]
    L += diagnostic_section(results, comparison)
    L += sunday_section(results, note)
    L += ["## Comparison by policy", ""]
    for pol, table in comparison.items():
        L += [f"### {POLICY_NAMES[pol]}", ""] + comparison_table(results, table) + [""]
    L += ["## Where the low points move (imperfect careful)", "",
          "Median end-of-day cash (before lifelines) on selected days. The schedules move money out on different days of "
          "the week; the run totals are the same.", ""]
    mc = median_cash(results, "imperfect_careful")
    vs = results["variants"]
    L += ["| Day | Weekday | " + " | ".join(NAMES.get(v, v) for v in vs) + " |", "|---|---|" + "---|" * len(vs)]
    wd = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    for d in CASH_DAYS:
        L.append(f"| {d} | {wd[cal.weekday(d) - 1]} | " + " | ".join(f"${mc[v][d]:,.0f}" for v in vs) + " |")
    L += ["", "First day with cash below 0 (share of imperfect careful's runs, most common days):", ""]
    cd = crisis_day_shares(results, "imperfect_careful")
    n = results["seeds"]
    L += ["| Variant | Most common first crisis days |", "|---|---|"]
    for v in vs:
        top = ", ".join(f"d{d} {k / n:.1%}" for d, k in cd[v].most_common(6)) or "–"
        L.append(f"| {NAMES.get(v, v)} | {top} |")
    L += ["", "## Recommendation", "", note.get("recommendation", "(commentary missing)").strip(), ""]
    L += ["## Open issues (interpretation choices)", "", note.get("open_issues", "").strip(), ""]
    (out_dir / "LIVING_COSTS_CHECK.md").write_text("\n".join(L))
    return comparison
