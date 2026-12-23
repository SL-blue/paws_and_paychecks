"""Build the story map's story view: story/events/*.yaml -> tools/story_map/story_map.html.

Usage (from the repo root):  python3 -m tools.story_map.build
It validates the data first (tools/story_map/validate.py) and stops with the errors if there are any.
The output is one self-contained HTML file (inline CSS, JS and data; no network), and it is deterministic,
so rebuilding without data changes gives the same file.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from tools.story_map.validate import (CERTAINTIES, REPO_ROOT, STATUSES, Story, load_story, resolve_days,
                                      validate)

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE / "template.html"
OUTPUT = HERE / "story_map.html"
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def timing_text(entry: dict, story: Story) -> str:
    """The timing in plain words, for the view."""
    t = entry["timing"]
    kind = t["type"]
    if kind == "day":
        if "day" in t:
            return f"day {t['day']}"
        days = t["days"]
        if isinstance(days, dict):
            text = f"every day {days['from']}–{days['to']}"
            if days.get("weekdays"):
                text = f"every {', '.join(WEEKDAYS[w - 1] for w in days['weekdays'])}, days {days['from']}–{days['to']}"
            return text
        return "days " + ", ".join(str(d) for d in days)
    if kind == "window":
        return f"some day in {t['from']}–{t['to']}" + _weekday_suffix(t)
    if kind == "phase":
        if t["phases"] == "all":
            return "any phase" + _weekday_suffix(t)
        labels = {p["id"]: p["label"] for p in story.vocab["phases"]}
        return "in " + ", ".join(labels[p] for p in t["phases"]) + _weekday_suffix(t)
    if kind == "habit":
        who = story.vocab["people"][t["client"]]
        extra = ""
        if "from" in t or "to" in t:
            extra = f", days {t.get('from', 1)}–{t.get('to', story.last_offer_day)}"
        return f"with a habit job from {who}{extra}"
    if kind == "state":
        limits = ""
        if "from" in t or "to" in t:
            limits = f" (days {t.get('from', 1)}–{t.get('to', story.vocab['days'])})"
        return f"whenever {t['condition']}{limits}"
    days = t["days"]
    offset = f"+{days} days" if isinstance(days, int) else f"+{days[0]}–{days[1]} days"
    return f"after {t['after']}, {offset}"


def _weekday_suffix(t: dict) -> str:
    if not t.get("weekdays"):
        return ""
    return " (" + ", ".join(WEEKDAYS[w - 1] for w in t["weekdays"]) + " only)"


def habit_note(entry: dict, story: Story) -> str:
    t = entry["timing"]
    if t["type"] != "habit":
        return ""
    client = t["client"]
    days = ", ".join(WEEKDAYS[w - 1] for w in story.habit_weekdays[client])
    chance = round(story.habit_chance[client] * 100)
    return (f"{story.vocab['people'][client]}'s habit job: {chance}% chance a week, on {days} "
            f"(from data/economy.yaml regular_clients); no new jobs from day {story.last_offer_day + 1}. "
            "The span shows every day a habit job could come; dots mark them.")


def placement(entry: dict, by_id: dict) -> str:
    """'state' for state-triggered entries and callbacks that follow one; 'grid' for the rest."""
    seen = set()
    while entry["timing"]["type"] == "callback" and entry["id"] not in seen:
        seen.add(entry["id"])
        entry = by_id[entry["timing"]["after"]]
    return "state" if entry["timing"]["type"] == "state" else "grid"


def view_data(story: Story) -> dict:
    by_id = {e["id"]: e for e in story.entries}
    entries = []
    for order, e in enumerate(story.entries):
        item = {k: v for k, v in e.items() if not k.startswith("_")}
        item.setdefault("also_forms", [])
        item.setdefault("conditions", [])
        item.setdefault("weight", None)
        item.setdefault("tags", {})
        item.setdefault("rolls", None)
        item.setdefault("must_see", False)
        item.setdefault("text", "")
        item.setdefault("note", "")
        item.update(order=order, file=e["_file"], days=resolve_days(e, story, by_id),
                    timing_text=timing_text(e, story), habit_note=habit_note(e, story),
                    placement=placement(e, by_id))
        entries.append(item)
    meta = {
        "days": story.vocab["days"],
        "phases": story.vocab["phases"],
        "lanes": story.vocab["lanes"],
        "forms": story.vocab["forms"],
        "people": story.vocab["people"],
        "statuses": list(STATUSES),
        "certainties": list(CERTAINTIES),
        "source_files": len({e["_file"] for e in story.entries}),
    }
    return {"meta": meta, "entries": entries}


def render_html(story: Story) -> str:
    data = json.dumps(view_data(story), ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    data = data.replace("</", "<\\/")   # keep the data from closing the <script> element
    template = TEMPLATE.read_text(encoding="utf-8")
    return template.replace("/*__DATA__*/null", data)


def build(root: Path = REPO_ROOT, output: Path = OUTPUT) -> tuple[list[str], Story]:
    """Validate, then write the HTML. Returns (errors, story); nothing is written if there are errors."""
    story = load_story(root)
    errors = validate(story, root)
    if not errors:
        output.write_text(render_html(story), encoding="utf-8")
    return errors, story


def main() -> int:
    errors, story = build()
    if errors:
        print("Not built: the story data has errors.", file=sys.stderr)
        for err in errors:
            print("  " + err, file=sys.stderr)
        return 1
    print(f"Wrote {OUTPUT.relative_to(REPO_ROOT)} ({len(story.entries)} entries).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
