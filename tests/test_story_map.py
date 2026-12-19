"""Tests for the story map: the event data checks (tools/story_map/validate.py) and the story view build."""

import copy
import re

import pytest

from tools.story_map import build
from tools.story_map.validate import REPO_ROOT, load_story, resolve_days, validate


@pytest.fixture(scope="module")
def real_story():
    return load_story(REPO_ROOT)


@pytest.fixture
def story(real_story):
    """A private copy of the real data, safe to break in a test."""
    return copy.deepcopy(real_story)


def entry(story, entry_id):
    return next(e for e in story.entries if e["id"] == entry_id)


def errors_mentioning(story, text):
    return [e for e in validate(story, REPO_ROOT) if text in e]


# ---------------------------------------------------------------- the seed data

def test_seed_data_is_valid(real_story):
    assert validate(real_story, REPO_ROOT) == []


def test_every_lane_has_entries(real_story):
    lanes = {e["lane"] for e in real_story.entries}
    assert lanes == {lane["id"] for lane in real_story.vocab["lanes"]}


def test_every_entry_cites_a_source(real_story):
    assert all(e["source"] for e in real_story.entries)


def test_text_is_empty_until_written(real_story):
    assert all(e.get("text", "") == "" for e in real_story.entries)


# ---------------------------------------------------------------- the checks catch mistakes

def test_duplicate_id(story):
    story.entries.append(copy.deepcopy(entry(story, "her.good_day")))
    assert errors_mentioning(story, "duplicate id 'her.good_day'")


def test_day_out_of_range(story):
    entry(story, "her.good_day")["timing"] = {"type": "day", "day": 43}
    assert errors_mentioning(story, "day must be 1-42")


def test_day_range_out_of_range(story):
    entry(story, "her.crunch_weeks")["timing"] = {"type": "day", "days": {"from": 0, "to": 35}}
    assert errors_mentioning(story, "within 1-42")


def test_window_backwards(story):
    entry(story, "her.crunch_announced")["timing"] = {"type": "window", "from": 21, "to": 3}
    assert errors_mentioning(story, "runs backwards")


def test_window_outside_run(story):
    entry(story, "her.crunch_announced")["timing"] = {"type": "window", "from": 1, "to": 50}
    assert errors_mentioning(story, "to must be a day 1-42")


def test_callback_target_missing(story):
    entry(story, "her.crunch_on_calendar")["timing"]["after"] = "her.no_such_event"
    assert errors_mentioning(story, "callback target 'her.no_such_event' doesn't exist")


def test_callback_to_itself(story):
    entry(story, "her.crunch_on_calendar")["timing"]["after"] = "her.crunch_on_calendar"
    assert errors_mentioning(story, "can't follow itself")


def test_callback_loop(story):
    first = entry(story, "her.crunch_on_calendar")
    second = entry(story, "her.crunch_announced")
    second["timing"] = {"type": "callback", "after": first["id"], "days": 1}
    assert errors_mentioning(story, "callback loop")


def test_callback_leaving_the_run(story):
    entry(story, "ines.urgent_declined")["timing"]["days"] = 20     # day 29 + 20 = 49
    assert errors_mentioning(story, "leaves no day within the run")


def test_unknown_lane(story):
    entry(story, "her.good_day")["lane"] = "the_neighbor"
    assert errors_mentioning(story, "unknown lane 'the_neighbor'")


def test_unknown_form(story):
    entry(story, "her.good_day")["form"] = "carrier_pigeon"
    assert errors_mentioning(story, "unknown form 'carrier_pigeon'")


def test_unknown_person(story):
    entry(story, "her.good_day")["from"] = "nobody"
    assert errors_mentioning(story, "unknown person 'nobody'")


@pytest.mark.parametrize("field", ["id", "from", "form", "summary", "status", "certainty", "timing",
                                   "when", "time_cost", "repeat", "source"])
def test_missing_required_field(story, field):
    del entry(story, "her.good_day")[field]
    assert errors_mentioning(story, f"missing required field '{field}'")


def test_unknown_field(story):
    entry(story, "her.good_day")["mood"] = "sunny"
    assert errors_mentioning(story, "unknown field(s) mood")


def test_certainty_must_match_timing(story):
    entry(story, "her.good_day")["certainty"] = "possible"
    assert errors_mentioning(story, "means certainty 'fixed'")


def test_callback_inherits_cause_certainty(story):
    # her.crunch_on_calendar follows a window (possible), so +0 days is still possible, not fixed
    entry(story, "her.crunch_on_calendar")["certainty"] = "fixed"
    assert errors_mentioning(story, "means certainty 'possible'")


def test_unknown_source_heading(story):
    entry(story, "her.good_day")["source"] = [{"doc": "design/STORY_CONCEPT_V2.md", "section": "No such section"}]
    assert errors_mentioning(story, "no heading 'No such section'")


def test_unknown_source_doc(story):
    entry(story, "her.good_day")["source"] = [{"doc": "design/NOPE.md", "section": "Premise"}]
    assert errors_mentioning(story, "doesn't exist")


def test_habit_needs_a_regular_client(story):
    entry(story, "marit.habit_job")["timing"]["client"] = "her"
    assert errors_mentioning(story, "habit client must be one of")


# ---------------------------------------------------------------- resolved days

def test_habit_days_follow_the_frozen_weekdays(real_story):
    by_id = {e["id"]: e for e in real_story.entries}
    marit = resolve_days(by_id["marit.habit_job"], real_story, by_id)
    teodor = resolve_days(by_id["teodor.habit_job"], real_story, by_id)
    ines = resolve_days(by_id["ines.habit_job"], real_story, by_id)
    assert {(d - 1) % 7 + 1 for d in marit} == {1, 2}          # Monday +- 1, kept to weekdays
    assert {(d - 1) % 7 + 1 for d in teodor} == {3, 4, 5}      # Thursday +- 1
    assert {(d - 1) % 7 + 1 for d in ines} == {1, 2, 3, 4, 5}  # any weekday
    assert max(marit + teodor + ines) <= 40                    # no new paid work from day 41


def test_callback_days_shift_with_the_cause(real_story):
    by_id = {e["id"]: e for e in real_story.entries}
    assert resolve_days(by_id["money_home.urgent_paid"], real_story, by_id) == [34, 35, 36, 37]
    assert resolve_days(by_id["her.crunch_on_calendar"], real_story, by_id) == list(range(1, 22))


def test_weekday_filter(real_story):
    by_id = {e["id"]: e for e in real_story.entries}
    assert resolve_days(by_id["money_home.groceries"], real_story, by_id) == [6, 13, 20, 27, 34, 41]


# ---------------------------------------------------------------- the build

def test_build_is_self_contained_and_complete(real_story):
    html = build.render_html(real_story)
    assert "/*__DATA__*/" not in html
    assert not re.search(r"<script[^>]+src=|<link[^>]+href=|@import|url\(\s*['\"]?https?:", html)
    assert re.findall(r"https?://[^\s\"'<>]+", html) == ["http://www.w3.org/2000/svg"]   # an SVG namespace, not a fetch
    for e in real_story.entries:
        assert f'"id":"{e["id"]}"' in html


def test_build_is_deterministic(real_story):
    assert build.render_html(real_story) == build.render_html(copy.deepcopy(real_story))


def test_committed_html_is_up_to_date(real_story):
    """story_map.html is committed so Nancy can open it without running anything; rebuild after data changes."""
    assert build.OUTPUT.read_text(encoding="utf-8") == build.render_html(real_story), \
        "run: python3 -m tools.story_map.build"


def test_build_refuses_invalid_data(tmp_path, monkeypatch, story):
    entry(story, "her.good_day")["timing"] = {"type": "day", "day": 99}
    monkeypatch.setattr(build, "load_story", lambda root: story)
    out = tmp_path / "out.html"
    errors, _ = build.build(output=out)
    assert errors and not out.exists()
