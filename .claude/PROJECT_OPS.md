# Project ops

> Settled 2026-11-29 (`design/DECISIONS.md` → "Project management"). Change it only when Nancy asks. The git history keeps the earlier board-and-wiki version of this page.

## Status

- **GitHub Project board: RETIRED** (2026-11-29). It won't come back.
- **Pull requests:** the agent's GitHub account restriction is lifted (2026-12-17). Claude Code opens PRs itself with `gh pr create`; Nancy reviews and merges.
- **GitHub wiki: frozen** as of 2026-11-27. Not maintained, not deleted.
- Old issue numbers (#12, #36–#47 and so on) appear in the docs as references only. No new issues, labels or milestones are created.
- Claude Code makes no GitHub calls for issues, projects, labels or the wiki (`.claude/settings.json` denies the writes, and `gh pr merge`). It may call `gh pr create`, `gh pr edit`, `gh pr view` and `gh pr list`.

## What replaces them

| Place | Holds | Who edits |
|---|---|---|
| `PROGRESS.md` | Work status: Now, Waiting on Nancy, To-dos, Log | Claude Code (and Nancy) |
| `design/` | The design and the decision log (`DECISIONS.md`) | Nancy + Claude Code, per `CLAUDE.md` |
| Nancy's dashboard (her Claude project) | Overview built from `PROGRESS.md` and `design/` | Nancy; not edited from this repo |

## End-of-task routine

1. Update `PROGRESS.md` on the task branch: a dated update under the task's heading in "Log", the task moved between "Now" and "Done", new to-dos and questions for Nancy. Commit it with the task.
2. Push the branch (`git push -u origin <branch>`).
3. Open the PR with `gh pr create --base main`; the description ends with the attribution lines (`CLAUDE.md` → "Finishing a task"). Don't merge it: Nancy reviews and merges.

Nancy runs `/sync` to log a session and `/todo <idea>` to add a to-do; both only edit `PROGRESS.md`.

## Milestones (names only)

| Milestone | Covers | State |
|---|---|---|
| M0 · Economy sim & tuning | Simulator, report, tuning | Closed (economy frozen after round 8) |
| M1 · Systems spec | The open systems questions, Normal difficulty first | Current |
| M2 · Story outline | 42-day beat sheet, characters, event pools, why they live apart | Later |
| M3 · Platform + prototype | Engine decision, a playable week-1 prototype, first playtests | Later |
