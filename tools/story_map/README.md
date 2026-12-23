# Story map: the story view

A tool for constructing the story. It shows every discrete story event (her messages, calls, scenes, job cards, journal lines, calendar entries, notifications, money records) by phase, week and day, in one lane per storyline, so the story's overall structure can be checked as a whole (`design/STORY_CONCEPT_V2.md` → "Story map").

**Open `story_map.html`** in any browser. It's one self-contained file (inline CSS, JS and data, no network), so it works offline and can be uploaded elsewhere. It is committed, so nothing needs to run to look at it.

## Rebuild it

From the repo root, after changing anything under `story/`:

```bash
python3 -m tools.story_map.build
```

The build validates the data first and writes nothing if there are errors (it lists them). To check without building: `python3 -m tools.story_map.validate`. The tests (`python3 -m pytest -q`) also fail if the committed HTML is out of date. Needs only `pyyaml` (`pip install -r sim/requirements.txt`).

## What's where

- `story/events/<lane>.yaml`: the entries, one file per lane. Format: `design/EVENT_DATA_FORMAT.md`.
- `story/vocabulary.yaml`: the known lanes, forms, people, phases and tags.
- `tools/story_map/validate.py`: loads and checks the data, and works out each entry's possible days. Habit days come from `regular_clients` in `data/economy.yaml` (read only).
- `tools/story_map/build.py`: writes `story_map.html` from `template.html`.
- `tests/test_story_map.py`: the checks and the build.

## Reading the view

- **Rows** are lanes (the creature, her, him, his book, the three regular clients, money and home, other people, one-off work); **columns** are days 1–42, grouped by week and by the five phases (Arrival 1–7, Growing 8–21, Pressure builds 22–28, Convergence 29–35, Resolution 36–42). Weekends are shaded.
- **Zoom:** Phase, Week or Day. Click a phase header to zoom to weeks, and a week header to zoom to days.
- **Status** by colour: decided (teal), proposal (amber), placeholder (grey, hatched).
- **Certainty** by look: **fixed** entries (a set day) are solid blocks on their day(s); **certain** entries (surely happen, day open or drawn) are tinted spans with a solid outline over their window; **possible** entries (may happen) are light dashed spans. When the days have gaps (habit jobs, weekday filters), ticks under the label mark the days it can fall on.
- **Labels** that don't fit a short box run just after it, and the rows make room for them, so labels don't overlap. A long bar's label stays in view while you scroll sideways.
- **↳** marks a callback; a line joins it to its cause (toggle "callback links"). **★** marks a must-see item, **⟳** a repeatable one.
- **Whenever…** (below the lanes): entries triggered by state, and callbacks that follow one. They have no day of their own.
- **Filters:** lane, person, form, status, certainty, and a search over id, summary, note and conditions. The form filter also matches an entry's other forms (`also_forms`, e.g. a vet visit is a planner block and a money record).
- **Click** an entry to open the detail panel: all its fields, its cause and what follows from it. Close it with × or Esc.

The monitoring view (likelihoods, crowded days) comes later from the same data. See "What the monitoring view will read" in the format doc.
