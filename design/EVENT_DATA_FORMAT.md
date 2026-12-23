# Event data format (proposal, M1)

> **Status: proposal (2026-12-18); Nancy answered its questions on 2026-12-23 and the answers are folded in (see "Decided" at the end).** It answers the open question "the event data format the story map reads (shared with the game)" (`STORY_CONCEPT_V2.md` → "Open questions"). It follows "Event system" and "Story map" in `STORY_CONCEPT_V2.md` and the decisions "Overwork and the event system — M1 (2026-12-16)" and "Story structure, clients and the phone — M1 (2026-12-18)" in `DECISIONS.md`. It changes no rule and no number.

## What it is for

Every discrete piece of the story (her messages, calls, scenes, job cards, journal lines, calendar entries, notifications, money records) is one **entry**. An entry says **when** it can happen, **who** it comes from, **in what form**, and **under what conditions**. It doesn't hold the lines themselves: those will live in the writing tool, which isn't chosen yet (ink, Yarn Spinner or plain files), so an entry only **points to its text** (`text`, empty until written).

The same entries feed:
- the **story view** (built now, `tools/story_map/`): every entry by phase, week and day, in lanes;
- the **monitoring view** (later): likelihoods and crowded days, from the same fields (see "What the monitoring view will read");
- the **game** (later): the event system's pools, callbacks and fixed beats.

## Files

```
story/
  vocabulary.yaml          # the known lanes, forms, people, phases and tags
  events/
    creature.yaml          # one file per lane
    her.yaml
    him.yaml               # his own state, thoughts and journal, and the overall ending
    book.yaml
    marit.yaml             # client A
    teodor.yaml            # client B
    ines.yaml              # client C
    money_home.yaml
    other_people.yaml
    one_off_work.yaml
```

Each lane file has a `lane:` key and an `events:` list. The file sets the lane for every entry in it, so an entry can't end up in two lanes by mistake. An entry that touches other storylines lists them under `tags.storylines`.

`vocabulary.yaml` holds the lists the validator checks against (lanes, forms, people, the growth stages, her arc, kinds, rolls). Adding a new contact or form means adding it there first.

## An entry

```yaml
- id: her.crunch_announced
  from: her
  form: message
  also_forms: [calendar]
  summary: "Placeholder: she tells him, in her own voice, that her crunch weeks are coming, and from then they are on his calendar. No day or text yet, so the window covers everything before the crunch starts on day 22."
  status: placeholder
  certainty: certain
  timing: {type: window, from: 1, to: 21}
  when: any
  time_cost: minutes
  conditions: []
  repeat: once
  weight: null
  tags: {kind: major, storylines: [her], her_arc: big_project}
  rolls: null
  must_see: true
  text: ""
  source:
    - {doc: design/STORY_CONCEPT_V2.md, section: "Her messages (decided 2026-11-30)"}
    - {doc: design/STORY_CONCEPT_V2.md, section: "The calendar"}
  note: ""
```

## Fields

| Field | Required | Values | Meaning |
|---|---|---|---|
| `id` | yes | lowercase letters, digits, `_` and `.` | Unique across all files. By convention `<lane>.<name>`. |
| `lane` | set by the file | a lane from the vocabulary | The storyline row it sits in: the creature, her, him, his book, Marit (A), Teodor (B), Ines (C), money and home, other people, one-off work. |
| `from` | yes | a person from the vocabulary | Who sends it or says it (`journal` for the journal's objective part, `him` for his own thoughts and review). |
| `form` | yes | a form from the vocabulary | How it reaches the player: `message`, `call`, `scene`, `planner_block`, `moment_card`, `thread_message`, `job_card`, `journal`, `calendar`, `notification`, `money_record`, `ending`, or `tbd` when the docs don't say. |
| `also_forms` | no | a list of forms (not `tbd`, not the main form) | The other places the same beat appears on the same day, e.g. the vet visit is a planner block and also a money record. The story view's form filter matches these too. See "One entry per beat". |
| `summary` | yes | one line | What happens. A placeholder says it is one, and why. |
| `status` | yes | `decided` · `proposal` · `placeholder` | `decided`: the docs settle it. `proposal`: suggested, not decided. `placeholder`: a decided beat whose day, form or text the docs leave open; it sits on the widest window the docs support. |
| `certainty` | yes | `fixed` · `certain` · `possible` | `fixed`: on a set day. `certain`: surely happens, on a day that is open or drawn (her crunch announced some day before day 22; the switch to post-editing on a day drawn in 8–21). `possible`: may happen. Conditions apply to all three: "surely" means "if its conditions hold". Must fit the timing (see below). |
| `timing` | yes | one of the six kinds below | When it can happen. |
| `when` | yes | `working_hours` · `evening` · `any` | When in the day. Interruptions happen in working hours; time with her in the evening. |
| `time_cost` | yes | `minutes` · `thirty_plus` | Under 30 minutes (story state only) or 30 minutes and up (takes time from the reserved interruption share or is a planner block). An optional `hours` gives a fixed length from the docs (e.g. the vet visit, 3). |
| `conditions` | no (default `[]`) | a list of plain-language strings | What must be true for it to happen ("delivered the week-2 job on time"). Plain text until the monitoring view is built (decided 2026-12-23). |
| `repeat` | yes | `once` · `repeatable` | Once per run, or can happen again. |
| `weight` | no (default `null`) | a number, or `null` | The base weight for random draws. `null` for entries that aren't drawn (fixed beats, state-triggered entries, callbacks). The draw adjusts it by conditions, a recency penalty and the weekly guarantee per storyline (decided 2026-12-16). |
| `tags` | no | `kind`, `storylines`, `growth_stage`, `her_arc` | `kind`: `ordinary`, `major` or `callback` (2026-12-16). `storylines`: other lanes it touches (a major event touches at least two). `growth_stage`: the creature's stage when it fits (`baby`, `second_stage`, `adult`: placeholder names, kept until the stages are named). `her_arc`: where her story is (`normal_rhythm`, `big_project`, `crunch`, `deadline_and_crossroads`, `decision`). |
| `rolls` | no (default `null`) | `interruption` · `bad_interruption` · `small_cost` · `late_payment` · `illness` · `null` | Which existing simulation roll it dresses (2026-12-16). `illness` is **his** illness day (the overwork roll), not the creature's week-5 illness, which is a fixed event. `null` = story-only or a fixed beat. |
| `must_see` | no (default `false`) | `true` · `false` | One of the things the player must be able to see for the balance to hold (`STORY_CONCEPT_V2.md` → "What the player must be able to see"). |
| `text` | no (default `""`) | a path, or empty | Where its lines live in the writing tool. Empty until written. |
| `source` | yes | a list of `{doc, section}` | The doc and the section heading it comes from. The validator checks that the heading exists in that doc. |
| `note` | no | free text | Interpretation choices, and what the docs leave unclear. |

Any other key is an error, so a typo doesn't pass silently.

## Timing

Exactly one kind per entry, named by `type` (`day`, `window`, `phase`, `habit`, `state`, `callback`):

| Kind | Keys | Example | Certainty |
|---|---|---|---|
| A set day | `day: 8`, or `days: [30, 31]`, or `days: {from: 22, to: 35}` (every day in the range), optionally with `weekdays: [6]` (1 = Monday) to keep only those weekdays | the week-2 story job on day 8; groceries every Saturday | `fixed` |
| A window of days | `from: 1, to: 21` | her crunch announced some time before day 22 | `certain` or `possible` |
| A phase | `phases: [growing]`, or `phases: all` | a daily-sharing message from her in weeks 2–3 | `certain` or `possible` |
| A client's habit job | `client: marit`, optionally `from` and `to` | a pool story attached to one of Marit's Monday jobs | `certain` or `possible` |
| Triggered by state | `condition: "<plain condition>"`, optionally `from` and `to` | the creature hides when his stress is high | `possible` (the state may never arise) |
| A callback | `after: <id>`, `days: 3` or `days: [2, 5]` | the day-33 payment goes on the calendar once he accepts the week-2 job | never surer than its cause: with one number, the cause's certainty or `possible`; with a range, `certain` or `possible` after a `fixed` or `certain` cause, otherwise `possible` |

Notes:
- **Habit days come from the frozen numbers.** A habit entry doesn't repeat the client's weekday: the story view reads `regular_clients` in `data/economy.yaml` (A: Monday ± 1, B: Thursday ± 1, kept to weekdays; C: any weekday) and the weekly chance. The text never copies a number from there.
- **Weekday filters.** A set-day range, a window, a phase or a habit can add `weekdays: [6, 7]` (1 = Monday) to keep only those weekdays, e.g. something that happens on weekends of any phase.
- **Callback days count from the cause's day.** When the cause has a window, the callback's window moves with it (cause days + N).
- **Days are 1–42, day 1 is a Monday.** Phases: Arrival 1–7, Growing 8–21, Pressure builds 22–28, Convergence 29–35, Resolution 36–42.

## Checks (`tools/story_map/validate.py`)

Run by the build and by `tests/test_story_map.py`:
- every required field is present, and no unknown field;
- ids are unique across files and well formed;
- lanes, forms, people, statuses, certainties, kinds, growth stages, her arc and rolls are known;
- days are within 1–42, windows run forwards, weekday filters are 1–7;
- the certainty fits the timing kind (the table above);
- `also_forms` lists known forms, not `tbd`, not the main form, none twice;
- callback targets exist, aren't the entry itself, and don't form a loop;
- a habit entry names a regular client;
- every source names an existing doc and a heading that exists in it.

## What the monitoring view will read (later, not built)

The monitoring view estimates, over many runs, how often each entry appears and on which days, and where days get crowded or beats never appear. It needs nothing new in the entries, only a way to evaluate them:
- **fixed** entries: their days, filtered by conditions;
- **certain** entries: they happen when their conditions hold, so only their day needs estimating (a uniform draw in the window unless the docs say otherwise);
- **possible** windows and phases: the weight against the other entries that could fill the same slot (same lane, same `when`), with the recency penalty and the weekly guarantee per storyline;
- **habit** entries: the client's weekly chance and weekdays from `data/economy.yaml`, and for pool stories the per-run draw (2 for A, 2 for B, 1 for C; a seen story at a quarter weight);
- **rolls:** the simulation's own frequencies (e.g. a small cost about one day in four), so an event dressing a roll appears as often as the roll does;
- **state and conditions:** need the simulation's state per day. The simplest route is to run the frozen simulator and record the state each day, then evaluate the conditions against it. That is when conditions need to become expressions; until then they stay plain text (decided 2026-12-23).

## One entry per beat

A beat is one entry, with its main form in `form`. Other places it appears go in `also_forms`, so the form filter still finds it there: the vet visits are planner blocks and also money records (vet bills are itemized in the money app), and her crunch announcement is a message and also a calendar entry. A beat gets a separate entry only when the other place **falls on another day** (the day-31 rent is on the calendar from day 1: `money_home.rent_on_calendar`; the story job's day-33 payment goes on the calendar on day 8: `money_home.story_job_on_calendar`) or **needs its own text** (Marit's call about the story job, beside its job card; the journal line about the switch to post-editing).

## Decided (2026-12-23)

Nancy's answers to this proposal's questions (logged in `DECISIONS.md` → "The story map's event data — M1 (2026-12-23)"):
1. **Conditions** stay plain text until the monitoring view is built.
2. **A lane "him"** (`story/events/him.yaml`), shown after "Her": his savings thoughts and savings moment, low savings, the daily journal, the skipped review, the warning sign, his illness day and the overall ending. Bills, payments and loans stay in "money and home".
3. **Growth stage names:** the placeholders `baby`, `second_stage` and `adult` stay for now.
4. **One entry per beat**, with an optional `also_forms` (above).
5. **Certainty has three values:** `fixed`, `certain` and `possible` (see "Fields" and "Timing").
