"""Load and check the story event data (story/events/*.yaml).

The format is described in design/EVENT_DATA_FORMAT.md. This module:
- loads the vocabulary and every lane file (`load_story`),
- checks the entries (`validate`), returning a list of readable error strings,
- works out on which days each entry can sit (`resolve_days`), which the story view uses.

It reads data/economy.yaml only to find the regular clients' habit weekdays; it never changes it.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]

REQUIRED_FIELDS = ("id", "from", "form", "summary", "status", "certainty", "timing",
                   "when", "time_cost", "repeat", "source")
OPTIONAL_FIELDS = ("also_forms", "conditions", "weight", "tags", "rolls", "must_see", "text", "note", "hours")
STATUSES = ("decided", "proposal", "placeholder")
CERTAINTIES = ("fixed", "certain", "possible")
WHEN_IN_DAY = ("working_hours", "evening", "any")
TIME_COSTS = ("minutes", "thirty_plus")
REPEATS = ("once", "repeatable")
TAG_KEYS = ("kind", "storylines", "growth_stage", "her_arc")

# Timing kinds: the keys each one allows (besides `type`) and the ones it needs.
TIMING_KEYS = {
    "day": {"day", "days"},
    "window": {"from", "to", "weekdays"},
    "phase": {"phases", "weekdays"},
    "habit": {"client", "from", "to", "weekdays"},
    "state": {"condition", "from", "to"},
    "callback": {"after", "days"},
}
TIMING_REQUIRED = {
    "day": set(),           # `day` or `days`, checked separately
    "window": {"from", "to"},
    "phase": {"phases"},
    "habit": {"client"},
    "state": {"condition"},
    "callback": {"after", "days"},
}
ID_PATTERN = re.compile(r"^[a-z0-9_]+(\.[a-z0-9_]+)*$")


@dataclass
class Story:
    vocab: dict
    entries: list          # each entry is its YAML dict plus `lane` and `_file`
    habit_weekdays: dict   # client person id -> list of weekdays (1 = Monday)
    habit_chance: dict     # client person id -> weekly chance
    last_offer_day: int    # last day a new job can be offered


# ---------------------------------------------------------------- loading

def load_story(root: Path = REPO_ROOT) -> Story:
    """Read story/vocabulary.yaml, every lane file, and the habit rules from data/economy.yaml."""
    vocab = yaml.safe_load((root / "story" / "vocabulary.yaml").read_text(encoding="utf-8"))
    entries = []
    for lane in vocab["lanes"]:
        path = root / "story" / "events" / f"{lane['id']}.yaml"
        if not path.exists():
            continue    # validate() reports the missing file
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        for raw in data.get("events") or []:
            entry = dict(raw)
            entry["lane"] = data.get("lane")
            entry["_file"] = path.relative_to(root).as_posix()
            entries.append(entry)
    economy = yaml.safe_load((root / "data" / "economy.yaml").read_text(encoding="utf-8"))
    weekdays, chance = habit_rules(economy, vocab)
    last_offer_day = economy["calendar"]["no_new_work_from_day"] - 1
    return Story(vocab, entries, weekdays, chance, last_offer_day)


def habit_rules(economy: dict, vocab: dict) -> tuple[dict, dict]:
    """Each regular client's possible habit weekdays and weekly chance, from the frozen numbers.

    The simulator's rule: the usual weekday +- jitter, clamped to weekdays (1-5); no usual weekday = any weekday.
    """
    weekdays, chance = {}, {}
    for person, key in vocab["clients"].items():
        client = economy["regular_clients"][key]
        usual, jitter = client["usual_weekday"], client["weekday_jitter"]
        if usual is None:
            days = [1, 2, 3, 4, 5]
        else:
            days = sorted({min(5, max(1, usual + d)) for d in range(-jitter, jitter + 1)})
        weekdays[person] = days
        chance[person] = client["prob_per_week"]
    return weekdays, chance


# ---------------------------------------------------------------- days

def weekday(day: int) -> int:
    """1 = Monday; day 1 is a Monday."""
    return (day - 1) % 7 + 1


def phase_days(vocab: dict, phases) -> list[int]:
    if phases == "all":
        return list(range(1, vocab["days"] + 1))
    by_id = {p["id"]: p for p in vocab["phases"]}
    days = set()
    for pid in phases:
        days.update(range(by_id[pid]["from"], by_id[pid]["to"] + 1))
    return sorted(days)


def _keep_weekdays(days, weekdays):
    return [d for d in days if not weekdays or weekday(d) in weekdays]


def _set_days(timing: dict) -> list[int]:
    if "day" in timing:
        return [timing["day"]]
    days = timing["days"]
    if isinstance(days, dict):
        listed = range(days["from"], days["to"] + 1)
        return _keep_weekdays(listed, days.get("weekdays"))
    return sorted(days)


def resolve_days(entry: dict, story: Story, by_id: dict, _seen=None) -> list[int]:
    """The days an entry can sit on (for a state entry: the days it may fire). Assumes a valid entry."""
    t = entry["timing"]
    n = story.vocab["days"]
    kind = t["type"]
    if kind == "day":
        return _set_days(t)
    if kind == "window":
        return _keep_weekdays(range(t["from"], t["to"] + 1), t.get("weekdays"))
    if kind == "phase":
        return _keep_weekdays(phase_days(story.vocab, t["phases"]), t.get("weekdays"))
    if kind == "habit":
        lo, hi = t.get("from", 1), t.get("to", story.last_offer_day)
        allowed = t.get("weekdays") or story.habit_weekdays[t["client"]]
        return [d for d in range(lo, hi + 1) if weekday(d) in allowed and weekday(d) in story.habit_weekdays[t["client"]]]
    if kind == "state":
        return list(range(t.get("from", 1), t.get("to", n) + 1))
    # callback: the cause's days, shifted by N (or by a range)
    seen = (_seen or set()) | {entry["id"]}
    cause = by_id[t["after"]]
    if cause["id"] in seen:
        return []
    cause_days = resolve_days(cause, story, by_id, seen)
    lo_off, hi_off = (t["days"], t["days"]) if isinstance(t["days"], int) else tuple(t["days"])
    days = {d + off for d in cause_days for off in range(lo_off, hi_off + 1)}
    return sorted(d for d in days if 1 <= d <= n)


# ---------------------------------------------------------------- checks

def _headings(path: Path, cache: dict) -> set:
    if path not in cache:
        text = path.read_text(encoding="utf-8")
        cache[path] = {m.group(1).strip() for m in re.finditer(r"^#+\s+(.*)$", text, re.MULTILINE)}
    return cache[path]


def _is_day(value, n) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and 1 <= value <= n


def _check_weekdays(weekdays, where, errors):
    if weekdays is None:
        return
    if not isinstance(weekdays, list) or not weekdays or not all(isinstance(w, int) and 1 <= w <= 7 for w in weekdays):
        errors.append(f"{where}: weekdays must be a list of numbers 1-7 (1 = Monday)")


def check_timing(entry: dict, story: Story, ids: set, where: str) -> list[str]:
    """Errors in an entry's timing (shape, days in range, certainty that matches)."""
    errors = []
    t = entry.get("timing")
    n = story.vocab["days"]
    if not isinstance(t, dict) or t.get("type") not in TIMING_KEYS:
        return [f"{where}: timing needs a type, one of {', '.join(TIMING_KEYS)}"]
    kind = t["type"]
    extra = set(t) - TIMING_KEYS[kind] - {"type"}
    if extra:
        errors.append(f"{where}: timing '{kind}' doesn't take {', '.join(sorted(extra))}")
    missing = TIMING_REQUIRED[kind] - set(t)
    if missing:
        errors.append(f"{where}: timing '{kind}' needs {', '.join(sorted(missing))}")
        return errors

    if kind == "day":
        errors += _check_set_days(t, n, where)
    elif kind in ("window", "habit", "state"):
        lo, hi = t.get("from", 1), t.get("to", n)
        for key in ("from", "to"):
            if key in t and not _is_day(t[key], n):
                errors.append(f"{where}: timing {key} must be a day 1-{n}")
        if _is_day(lo, n) and _is_day(hi, n) and lo > hi:
            errors.append(f"{where}: window runs backwards ({lo} > {hi})")
    if kind == "phase":
        known = {p["id"] for p in story.vocab["phases"]}
        phases = t["phases"]
        if phases != "all" and (not isinstance(phases, list) or not phases or set(phases) - known):
            errors.append(f"{where}: phases must be 'all' or a list of {', '.join(sorted(known))}")
    if kind == "habit" and t["client"] not in story.vocab["clients"]:
        errors.append(f"{where}: habit client must be one of {', '.join(story.vocab['clients'])}")
    if kind == "state" and not (isinstance(t["condition"], str) and t["condition"].strip()):
        errors.append(f"{where}: a state timing needs a condition")
    if kind == "callback":
        errors += _check_callback(entry, t, ids, n, where)
    _check_weekdays(t.get("weekdays"), where, errors)

    allowed = allowed_certainties(t, story)
    if allowed and entry.get("certainty") in CERTAINTIES and entry["certainty"] not in allowed:
        names = " or ".join(f"'{c}'" for c in CERTAINTIES if c in allowed)
        errors.append(f"{where}: timing '{kind}' allows certainty {names}, not '{entry['certainty']}'")
    return errors


def _check_set_days(t, n, where):
    if ("day" in t) == ("days" in t):
        return [f"{where}: a set-day timing needs exactly one of day or days"]
    if "day" in t:
        return [] if _is_day(t["day"], n) else [f"{where}: day must be 1-{n}"]
    days = t["days"]
    if isinstance(days, list):
        if not days or not all(_is_day(d, n) for d in days):
            return [f"{where}: days must list days 1-{n}"]
        return []
    if isinstance(days, dict):
        errors = []
        if set(days) - {"from", "to", "weekdays"} or not {"from", "to"} <= set(days):
            return [f"{where}: days as a range needs from and to (and optionally weekdays)"]
        if not (_is_day(days["from"], n) and _is_day(days["to"], n)):
            return [f"{where}: days range must be within 1-{n}"]
        if days["from"] > days["to"]:
            errors.append(f"{where}: days range runs backwards ({days['from']} > {days['to']})")
        _check_weekdays(days.get("weekdays"), where, errors)
        return errors
    return [f"{where}: days must be a list or a range"]


def _check_callback(entry, t, ids, n, where):
    errors = []
    if t["after"] == entry.get("id"):
        errors.append(f"{where}: a callback can't follow itself")
    elif t["after"] not in ids:
        errors.append(f"{where}: callback target '{t['after']}' doesn't exist")
    d = t["days"]
    if isinstance(d, int) and not isinstance(d, bool):
        if not 0 <= d < n:
            errors.append(f"{where}: callback days must be 0-{n - 1}")
    elif isinstance(d, list) and len(d) == 2 and all(isinstance(x, int) for x in d):
        if not 0 <= d[0] <= d[1] < n:
            errors.append(f"{where}: callback days [min, max] must run forwards within 0-{n - 1}")
    else:
        errors.append(f"{where}: callback days must be a number or [min, max]")
    return errors


def allowed_certainties(t: dict, story: Story) -> set | None:
    """The certainties a timing allows (None when it can't be told, e.g. a callback to a missing entry).

    fixed = on a set day; certain = surely happens (if its conditions hold), on a day that is open or drawn;
    possible = may happen. A set day is fixed. A window, phase or habit is certain or possible. A state
    trigger is possible: the state may never arise. A callback is never surer than its cause: with one N
    it has the cause's certainty, or possible; with a range, certain or possible after a fixed or certain
    cause, otherwise possible.
    """
    kind = t.get("type")
    if kind == "day":
        return {"fixed"}
    if kind in ("window", "phase", "habit"):
        return {"certain", "possible"}
    if kind == "state":
        return {"possible"}
    if kind != "callback":
        return None
    cause = next((e for e in story.entries if e.get("id") == t.get("after")), None)
    cause_certainty = cause.get("certainty") if cause else None
    if cause_certainty not in CERTAINTIES:
        return None
    if isinstance(t.get("days"), int) and not isinstance(t.get("days"), bool):
        return {cause_certainty, "possible"}
    return {"certain", "possible"} if cause_certainty in ("fixed", "certain") else {"possible"}


def check_entry(entry: dict, story: Story, ids: set, root: Path, heading_cache: dict) -> list[str]:
    """Errors in one entry's fields (not its timing's resolved days)."""
    v = story.vocab
    where = f"{entry.get('_file')}: {entry.get('id', '<no id>')}"
    errors = []
    present = set(entry) - {"lane", "_file"}
    for field in REQUIRED_FIELDS:
        if field not in present:
            errors.append(f"{where}: missing required field '{field}'")
    unknown = present - set(REQUIRED_FIELDS) - set(OPTIONAL_FIELDS)
    if unknown:
        errors.append(f"{where}: unknown field(s) {', '.join(sorted(unknown))}")
    if "id" in entry and not (isinstance(entry["id"], str) and ID_PATTERN.match(entry["id"])):
        errors.append(f"{where}: id must use lowercase letters, digits, '_' and '.'")

    def known(field, allowed, label=None):
        if field in entry and entry[field] not in allowed:
            errors.append(f"{where}: unknown {label or field} '{entry[field]}'")

    known("from", v["people"], "person")
    known("form", v["forms"])
    errors += _check_also_forms(entry, v, where)
    known("status", STATUSES)
    known("certainty", CERTAINTIES)
    known("when", WHEN_IN_DAY)
    known("time_cost", TIME_COSTS)
    known("repeat", REPEATS)
    if entry.get("rolls") is not None and entry["rolls"] not in v["rolls"]:
        errors.append(f"{where}: unknown roll '{entry['rolls']}'")
    if "summary" in entry and not (isinstance(entry["summary"], str) and entry["summary"].strip()):
        errors.append(f"{where}: summary must be a line of text")
    if "conditions" in entry and not (isinstance(entry["conditions"], list)
                                      and all(isinstance(c, str) for c in entry["conditions"])):
        errors.append(f"{where}: conditions must be a list of strings")
    w = entry.get("weight")
    if w is not None and (isinstance(w, bool) or not isinstance(w, (int, float)) or w < 0):
        errors.append(f"{where}: weight must be a number >= 0, or null")
    h = entry.get("hours")
    if h is not None and (isinstance(h, bool) or not isinstance(h, (int, float)) or h <= 0):
        errors.append(f"{where}: hours must be a positive number")
    if "must_see" in entry and not isinstance(entry["must_see"], bool):
        errors.append(f"{where}: must_see must be true or false")
    if "text" in entry and not isinstance(entry["text"], str):
        errors.append(f"{where}: text must be a path or empty")
    errors += _check_tags(entry, v, where)
    errors += _check_sources(entry, root, heading_cache, where)
    if "timing" in entry:
        errors += check_timing(entry, story, ids, where)
    return errors


def _check_also_forms(entry, v, where):
    """also_forms: the other places one beat appears, on the same day (a list of known forms)."""
    if "also_forms" not in entry:
        return []
    forms = entry["also_forms"]
    if not isinstance(forms, list) or not forms or not all(isinstance(f, str) for f in forms):
        return [f"{where}: also_forms must be a non-empty list of forms"]
    errors = [f"{where}: unknown form '{f}' in also_forms" for f in forms if f not in v["forms"]]
    if "tbd" in forms:
        errors.append(f"{where}: also_forms can't list 'tbd'")
    if entry.get("form") in forms:
        errors.append(f"{where}: also_forms repeats the main form '{entry['form']}'")
    if len(set(forms)) != len(forms):
        errors.append(f"{where}: also_forms lists a form twice")
    return errors


def _check_tags(entry, v, where):
    tags = entry.get("tags")
    if tags is None:
        return []
    if not isinstance(tags, dict):
        return [f"{where}: tags must be a mapping"]
    errors = []
    unknown = set(tags) - set(TAG_KEYS)
    if unknown:
        errors.append(f"{where}: unknown tag(s) {', '.join(sorted(unknown))}")
    lanes = {lane["id"] for lane in v["lanes"]}
    if "kind" in tags and tags["kind"] not in v["kinds"]:
        errors.append(f"{where}: unknown kind '{tags['kind']}'")
    if "storylines" in tags and (not isinstance(tags["storylines"], list) or set(tags["storylines"]) - lanes):
        errors.append(f"{where}: storylines must list known lanes")
    if "growth_stage" in tags and tags["growth_stage"] not in v["growth_stages"]:
        errors.append(f"{where}: unknown growth stage '{tags['growth_stage']}'")
    if "her_arc" in tags and tags["her_arc"] not in v["her_arc"]:
        errors.append(f"{where}: unknown her_arc '{tags['her_arc']}'")
    return errors


def _check_sources(entry, root, cache, where):
    sources = entry.get("source")
    if sources is None:
        return []
    if not isinstance(sources, list) or not sources:
        return [f"{where}: source must be a non-empty list of {{doc, section}}"]
    errors = []
    for s in sources:
        if not isinstance(s, dict) or set(s) != {"doc", "section"}:
            errors.append(f"{where}: each source needs exactly doc and section")
            continue
        path = root / s["doc"]
        if not path.is_file():
            errors.append(f"{where}: source doc '{s['doc']}' doesn't exist")
        elif s["section"] not in _headings(path, cache):
            errors.append(f"{where}: no heading '{s['section']}' in {s['doc']}")
    return errors


def _callback_loops(entries: list) -> list[str]:
    """Callbacks that lead back to themselves."""
    after = {e["id"]: e["timing"]["after"] for e in entries
             if isinstance(e.get("timing"), dict) and e["timing"].get("type") == "callback" and "id" in e}
    errors = []
    for start in after:
        seen, node = set(), start
        while node in after and node not in seen:
            seen.add(node)
            node = after[node]
        if node == start and len(seen) > 1:
            errors.append(f"callback loop through '{start}'")
    return errors


def validate(story: Story, root: Path = REPO_ROOT) -> list[str]:
    """Check every entry; return readable errors (empty when all is well)."""
    v = story.vocab
    errors = []
    lane_ids = [lane["id"] for lane in v["lanes"]]
    for lane in lane_ids:
        if not (root / "story" / "events" / f"{lane}.yaml").exists():
            errors.append(f"story/events/{lane}.yaml is missing")
    ids, seen = set(), set()
    for e in story.entries:
        if e.get("lane") not in lane_ids:
            errors.append(f"{e['_file']}: unknown lane '{e.get('lane')}'")
        if "id" in e:
            if e["id"] in seen:
                errors.append(f"{e['_file']}: duplicate id '{e['id']}'")
            seen.add(e["id"])
    ids = seen
    cache = {}
    for e in story.entries:
        errors += check_entry(e, story, ids, root, cache)
    errors += _callback_loops(story.entries)
    if not errors:     # resolved days only make sense for well-formed entries
        by_id = {e["id"]: e for e in story.entries}
        for e in story.entries:
            if not resolve_days(e, story, by_id):
                errors.append(f"{e['_file']}: {e['id']}: its timing leaves no day within the run")
    return errors


def main() -> int:
    story = load_story()
    errors = validate(story)
    for err in errors:
        print(err)
    print(f"{len(story.entries)} entries, {len(errors)} errors")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
