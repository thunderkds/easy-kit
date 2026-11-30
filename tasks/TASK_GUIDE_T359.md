# TASK_GUIDE — T359: A PM-style role beside `packs/tech-lead`
**Date**: 2026-11-30
**Complexity Level**: C2
**Risk Level**: Medium
**Priority**: P3
**Assigned agent**: common-infrastructure

---

The request (board row, registered 2026-11-25, GitHub #122): a PM-style role beside
`packs/tech-lead` (T218/T219 shipped the tech-lead part): scope, roadmap and top-document upkeep.
Follow the shape of `packs/tech-lead`. Write the full guide sections (Acceptance Criteria, tests)
at Stage 2 of this task.

## Owner decision (by the brain, 2026-11-30)

The owner is away and told the brain to choose ("you choose the options in case I don't avail
now"). The board asked what the PM role owns. The choice, the smallest one, from the ticket's own
words:

- **Owns**: the project's scope (`PROJECT_SPEC.md` scope and out-of-scope lines), the roadmap (one
  roadmap file, proposed by the role and kept current), and upkeep of the top documents
  (`README.md`, `PROJECT_SPEC.md`): it flags or proposes edits when they drift from what shipped.
- **Does not own**: code, tests, board card moves, merges or priorities; the Supervisor keeps the
  board and the user decides priorities.
- It ships as a pack (`packs/pm` or the name Stage 2 picks), opt-in like `packs/tech-lead`.
- After it ships, comment on GitHub #122 that the tech-lead part shipped; if `gh` is not logged in,
  say so in the report instead.

**Depends on**: None

---

## Mandatory Startup (Do Not Skip)

1. Read `PROJECT_SPEC.md`
2. Read the memory slice in your spawn prompt; `memory/MEMORY.md` in full only if the work reaches what the slice misses
3. Read this file completely
4. Read `agents/common-infrastructure.md`
5. C2: read `packs/tech-lead/` in full — this pack copies its shape

## Requirement (Pillar 1 — Adapt the requirement)

Board row T359 (GitHub #122): "A PM-style role beside `packs/tech-lead`: scope, roadmap and
top-document upkeep." Owner decision above (brain, 2026-11-30) sets what it owns.

**Restated intent**: ship an opt-in pack `packs/pm` with one agent `pm` and one skill
`scope-roadmap`. The agent keeps one roadmap file (`docs/roadmap.md`) that the user approves, and
checks the scope lines of `PROJECT_SPEC.md` and the top documents (`README.md`, `PROJECT_SPEC.md`)
against what shipped. It reports drift as exact proposed edits; the Supervisor applies an edit only
after the user approves it.

**Out of scope**:
- Code, tests, board card moves, merges and priorities (owner decision).
- Editing `PRD.md`, `PROJECT_SPEC.md`, `README.md` or `PROJECT_KANBAN.md` directly: the agent proposes, the Supervisor applies.
- Changing `packs/tech-lead` beyond the one guard of AC 4 (its `roadmap.md` stays when no `docs/roadmap.md` exists).

**Requirement Refs**: board row T359; GitHub #122.

### Requirement Fidelity Gate
- [x] Restated intent matches the owner decision (brain, 2026-11-30): owns scope, roadmap, top-document upkeep; writes no code, moves no card, merges nothing; ships as an opt-in pack.

## Dependencies & Reachability
- None. `select-packs` finds packs by the glob `packs/*/PACK.md`, so the new pack is offered with no wiring.

## Acceptance Criteria

1. `packs/pm/PACK.md`, `packs/pm/agents/pm.md` and `packs/pm/skills/scope-roadmap/SKILL.md` exist. Agent frontmatter: `name: pm`, a description that starts "Use when", a `tools` line without `Agent`. Skill frontmatter: `name: scope-roadmap`, a description.
2. The agent file states the hard rules: roadmap first and only after approval it counts (`Approved by:` line); `[auto]` means draft only; never edit `PRD.md`, `PROJECT_SPEC.md`, `README.md` or `PROJECT_KANBAN.md`; writes no code, moves no board card, merges nothing, sets no priority; every proposed edit cites its source; statements no file backs carry `(inferred)`; a refresh that changes an approved roadmap empties its `Approved by:` line (Reviewer P2-1, round 1).
3. The skill has one `###` section each for `Roadmap`, `Scope check` and `Top-document check`, each with `Needed when`, `Required content` and `Sources to read`; the roadmap section has a Mermaid `timeline` skeleton; a proposed-edit format has the columns `File | Line | Current text | Proposed text | Reason | Source`.
4. Overlap with `tech-lead`, guarded both ways: if `docs/architecture/roadmap.md` exists, the `pm` agent writes no `docs/roadmap.md` and reports it; the user picks one owner. If `docs/roadmap.md` exists, the `tech-lead` map row 6 is a link row to it and `tech-lead` writes no `roadmap.md` (`packs/tech-lead/skills/architecture-docs/SKILL.md`, `packs/tech-lead/PACK.md`). Stated in both packs' agent or skill file and PACK.md (Debate, 2 Advocates, 2026-11-30).
5. `PACK.md` follows the `tech-lead` layout (When to use, Do NOT select if, What this pack adds, Boundary from core agents, Agents installed, Skills installed, User guide), names `select-packs`, has the two `cp` activation lines, the triggers (Stage 2, On demand, Refresh), an example `Agent({ subagent_type: "pm"` spawn, and no `setup.sh --pack` line.
6. The pack is listed in `README.md`, `docs/claude-md/folder-structure.md` and the `site/docs.html` `#packs` table, and the packs count on the site reads 7.
7. The pack is not activated: nothing at `agents/pm.md`, `skills/scope-roadmap`, `.claude/agents/pm.md`, `.claude/skills/scope-roadmap`.
8. `tests/test_pm_pack.sh` checks AC 1–7, with mutation controls that are seen failing; CI runs it.

## Evaluation & Acceptance

### Success Criteria
- `bash tests/test_pm_pack.sh` passes, its mutation controls pass.
- Existing suites that read `packs/` still pass: `tests/test_select_packs_skill.py`, `tests/test_agent_frontmatter.py`, `tests/test_site_content.py`, `tests/test_site_story.py`, `tests/test_tech_lead_pack.sh`, `tests/test_pack_catalog.sh`.

### Verification Command
```sh
bash tests/test_pm_pack.sh && bash tests/test_tech_lead_pack.sh && python3 -m pytest -q tests/test_select_packs_skill.py tests/test_agent_frontmatter.py tests/test_site_content.py tests/test_site_story.py
```

## UI / Design Acceptance Criteria
☐ N/A — the site edit is one table row and one number in an existing table; no new component or layout. The three UI Evidence rows are N/A.

## Approach
Copy the `tech-lead` pack shape. Proposals live in the agent's report, not in a file: the only file the agent writes is `docs/roadmap.md`.

**Cut list** (deliberately not built):
- No pipeline pointer in `docs/claude-md/pipeline-stages.md` (tech-lead needed its own task, T219). The user spawns `pm` by hand; a follow-up can add the pointer.
- No drift-report file; proposals stay in the agent's report.

## Edge Case Checklist
- `PROJECT_SPEC.md` missing → on-demand mode, the agent reads the code and `README.md`, marks guesses `(inferred)`, does not create `PROJECT_SPEC.md`.
- `docs/architecture/roadmap.md` exists → AC 4.
- No drift found → the report says so; no edit proposed.

## Files to Change (Predicted)
- New: `packs/pm/PACK.md`, `packs/pm/agents/pm.md`, `packs/pm/skills/scope-roadmap/SKILL.md`, `tests/test_pm_pack.sh`
- Edit (one guard line each): `packs/tech-lead/skills/architecture-docs/SKILL.md`, `packs/tech-lead/PACK.md`
- Edit (site baselines, count 6→7): `site/index.html`, `tests/test_site_story.py`, `tests/test_site_visual_first.py`
- Edit: `README.md`, `docs/claude-md/folder-structure.md`, `site/docs.html`, `.github/workflows/ci.yml`, `PROJECT_KANBAN.md`, this guide

## Files Must NOT Touch
- `.claude/settings*.json`, `.claude/hooks/` (session order), `packs/tech-lead/agents/`, `agents/`, `skills/`

## Test Plan
`tests/test_pm_pack.sh`, same style as `tests/test_tech_lead_pack.sh`. Mutations: M1 agent without the never-edit rule; M2 skill without the `Scope check` section; M3 PACK.md with a `setup.sh --pack` line; M4 agent without the tech-lead overlap rule; M5 tech-lead skill without its `docs/roadmap.md` guard; M6 agent without the re-approval rule.

## Evidence

| Check | Result |
|---|---|
| New test(s) cover acceptance criteria | ☑ `tests/test_pm_pack.sh` (new, AC 1–7, mutations M1–M6): `16 passed, 0 failed`. Red first: `5 passed, 8 failed` before `packs/pm` existed; round 2 red `14 passed, 2 failed` (AC2 re-approval, AC4 tech-lead guard) before the fix. |
| Existing suites pass | ☑ Round 2: `python3 -m pytest -q tests/`: 2752 passed, 1 failed — `test_board_triage.py::test_every_not_done_repo_guide_is_complete` on guide T404 only (pre-existing on `main`; this task's guide T359 is now complete, so it left that list). All `tests/test_*.sh` pass (`test_tech_lead_pack.sh` 12/0, `test_tech_lead_pipeline_pointer.sh` 6/0, `test_pack_catalog.sh` 16/0). Site baselines: `CHANGED_BY_T359` in `test_site_story.py`, one entry in `test_site_visual_first.py` (count 6→7). |
| Reviewer: T359 | ☐ |
| Auto verify | ☐ |
| UI visual regression | ☐ N/A — no new component |
| UI design-system compliance | ☐ N/A — one row in an existing table |
| UI responsiveness | ☐ N/A — existing table markup reused |

## Completion Checklist
- [x] Implementation done
- [x] Tests written AND pass — output pasted above
- [ ] Reviewer spawn ran
- [ ] Auto verify passed
