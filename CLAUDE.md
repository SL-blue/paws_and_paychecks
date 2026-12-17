# CLAUDE.md

Instructions for coding agents working in this repo.

## What this project is

**Paws & Paychecks** is a narrative life-sim roguelike for human players. Over 42 in-game days, a freelance translator raises an invented creature from infancy to adulthood while managing money, stress and a relationship. It features uneven pacing, delayed consequences, possible bankruptcy and multiple endings.

This is the **v2** project, in its own repo. An earlier class-assignment version (v1, a Three.js browser game built to be hard for AI agents) lives in a separate repo that is not available here. Don't look for it or reuse its code. None of v1's anti-agent rules (hidden server state, timed choices, bot resistance) apply here.

## Current phase

**M1, the systems spec (Normal difficulty first).** The economy is **frozen** after round 8 (`design/DECISIONS.md` → "The economy is frozen — after round 8"); its numbers change only by Nancy's decision. There is no game code yet, and the engine/platform is **not decided**.
- Design work only: no game client, engine choice or game-runtime code unless Nancy asks.
- Current work: the open M1 systems questions listed in `PROGRESS.md`.

## Repo layout

```
README.md
CLAUDE.md                 # this file
design/                   # design docs and the decision log (source of truth)
  STORY_CONCEPT_V2.md     # story, characters, systems, themes
  SIM_BASELINE.md         # economy numbers + simulation spec
  DECISIONS.md            # log of settled decisions
data/                     # numeric config shared by the simulator now and the game later
  economy.yaml
sim/                      # economy simulator
  src/
  tests/
  reports/                # SIM_REPORT.md and charts (committed); raw run data is gitignored
.claude/
  PROJECT_OPS.md          # project ops: board retired, wiki frozen, end-of-task routine
  skills/                 # /sync, /todo (both edit PROGRESS.md only)
.wiki/                    # old local clone of the frozen GitHub wiki, if present (gitignored; don't edit)
PROGRESS.md               # work status, to-dos and log (source of truth for progress)
```

Create `data/`, `sim/src/`, `sim/tests/` and `sim/reports/` when you first need them.

## Read before working

1. `design/DECISIONS.md`: what is settled. Don't reopen these.
2. `design/STORY_CONCEPT_V2.md`: what the game is.
3. `design/SIM_BASELINE.md`: the numbers and what the simulation must do.

Note: `STORY_CONCEPT_V2.md` mentions `GAME_DESIGN.md`, `TECH_SPEC.md` and a `CLAUDE.md` as v1 documents. Those are the v1 files, not this file, and they are not in this repo.

## Hard rules

1. **Design docs are the source of truth. Don't change the design.** If the docs are ambiguous or conflict, and the choice affects game rules, ask the owner. If it doesn't, make the simplest reasonable choice and record it (see "Logging" below).
2. **All tunable numbers live in `data/economy.yaml`**, not in code. The simulator reads them from there. The game will later read the same file, so keep it engine-agnostic: plain YAML, readable names, a short comment per value giving units and meaning.
3. **The numbers in `SIM_BASELINE.md` are starting values.** When tuning changes a number, change it in `data/economy.yaml` and explain the change in the report. Don't silently edit the spec's numbers.
4. **Determinism.** Every simulation run is seeded and reproducible from (config, policy, seed).
5. **Keep dependencies minimal.** Allowed without asking: Python standard library, `pyyaml`, `numpy`, `matplotlib`, `pytest`. Anything else needs a one-line reason under "Implementation" in `design/DECISIONS.md`.
6. **Don't commit junk.** Keep a `.gitignore` covering `.DS_Store`, virtual environments, caches and raw simulation output.

## Simulation conventions

- Python 3.11+.
- One module per system, matching `SIM_BASELINE.md` §9.1: calendar, offers/jobs, payments, costs, stress, time demands, effects, lifelines, book.
- Player strategies (policies) are separate, swappable classes. No policy may read hidden future state, such as upcoming offers or random draws, except the explicitly search-based "greedy-optimal" policy, which must be labeled as such in the report.
- Unit tests for the rules: payment timing, rent and bills, stress changes, effect stacking and caps, lifelines, bankruptcy.
- One command reproduces the full report (fill in below once it exists).

## Commands

(Fill in once scaffolded.)
- Install: `pip install -r sim/requirements.txt`
- Tests: `pytest sim/tests`
- Verification run + report (round 8, the frozen economy): `python -m sim.run --verify` (~6 min on 10 cores: the matrix, urgent commission forced, support off, imperfect careful's trap rescues; no searches; raw results go to `sim/reports/raw/`, gitignored). The process pool doesn't start inside Claude Code's sandbox; run it outside
- Living costs as period purchases vs daily (M1 check, ~6 min outside the sandbox): `python -m sim.run --living-costs` writes `sim/reports/LIVING_COSTS_CHECK.md` (commentary in `sim/reports/commentary_living_costs.yaml`); `--living-costs-report` rebuilds it from the saved results
- Rebuild the report from saved results: `python -m sim.run --report` (picks the verification or the full report from the saved results)
- Full tuning round (round 7, not used since the freeze): `python -m sim.run --all` (~140 min); `--recommended` re-runs an overlay if `data/economy.recommended.yaml` exists

## Logging

- **`design/DECISIONS.md`** has two kinds of entries:
  - **Design:** decisions the owner made. Add one only when the owner confirms a decision in the conversation.
  - **Implementation:** your own technical choices (libraries, data formats, modeling simplifications). You may append these yourself, one line each, with a reason.
- **Interpretation choices** about ambiguous spec details go in the report's "Open issues" section, so the owner can review them.

## Workflow

- Work on **one task at a time**. At the end of each task: make sure it runs, run the tests, then summarize what changed, how to try it, and anything the owner should decide. Then **stop and wait for review**.
- Keep functions small and readable. The owner must be able to explain the code.
- Docs and code comments are in English.

## Git workflow
- Never commit to `main`. Before starting a task, update main and create a new branch:
  `git switch main && git pull && git switch -c <type>/<short-name>`
  (types: feat, fix, docs, chore, e.g. `feat/econ-sim-core`)
- One branch per task. Commit in small, logical steps with clear messages.
- When the task is done: push the branch (`git push -u origin <branch>`). **Don't open the pull request yourself** (no `gh pr create`); give Nancy a ready-made PR link instead (see "Finishing a task" below). If the push fails, stop and show Nancy the error and the push command, so she can push it herself.
- Don't merge pull requests yourself. Nancy opens, reviews and merges them.

## Finishing a task

End your report with this block, so Nancy can open the PR in one click:

```
PR ready: <link>
Title: <type>: <short summary>
Body:
<what changed, how it was tested, anything Nancy should decide>
```

Build the link with the title and body filled in:

```bash
python3 - <<'PY'
from urllib.parse import quote
branch = "<branch>"
title = "<title>"
body = """<body>"""
print(f"https://github.com/SL-blue/paws_and_paychecks/compare/main...{quote(branch, safe='/')}"
      f"?expand=1&title={quote(title)}&body={quote(body)}")
PY
```

Keep the body under about 1,500 characters so the link doesn't get too long. The full body is in the block anyway, in case the link drops it.

## Progress tracking

The GitHub Project board is **retired** (2026-11-29) and the wiki is **frozen** as of 2026-11-27 (`.claude/PROJECT_OPS.md`). Don't call `gh` for issues, projects, labels or the wiki, and don't edit `.wiki/`. **`PROGRESS.md`** (repo root) is the source of truth for work status; Nancy's dashboard in her Claude project is built from it and `design/`, and isn't edited from here.
- At the end of each task, before pushing, update `PROGRESS.md` on the task branch: add a dated update under the task's heading in "Log", move the task between "Now" and "Done", and add new to-dos and questions for Nancy. Commit it with the task.
- Old issue numbers (`#12` and so on) stay in the text as references only. New to-dos get no numbers.
- Nancy runs `/sync` to log a session in `PROGRESS.md` and `/todo <idea>` to add a to-do there. Both work locally and make no GitHub calls.

## Terms used in the docs

- **"The weather"**: AI as an ambient condition of the world (e.g. clients moving work to post-editing). It is not a plot driver.
- **Effects**: roguelike modifiers offered at random. The player picks 1 of 3.
- **Lifelines**: ways out of a cash crisis (borrowing from her, an early payment, late rent).
- **Callbacks**: events scheduled by earlier choices, including everyday moments.
- **Convergence week**: week 5 (days 29–35), when the four story lines peak together.
