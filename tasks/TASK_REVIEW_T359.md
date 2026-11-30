# TASK_REVIEW — T359: PM pack (`packs/pm`)

**Reviewer**: fresh-context reviewer, review alone from the repo
**Commit reviewed**: 2c9966fe32e376a54762f9c89c14081d3051c3a9 (`main...2c9966fe`, branch `feat/t359-pm-pack`)
**Guide**: `tasks/TASK_GUIDE_T359.md` (C2, Risk Medium)
**Verdict**: **PASS**
**Findings**: P0 0, P1 0, P2 1, P3 3

Note on method: the `Skill` tool was not available in this reviewer session, so `code-review` and
`security-review` were applied by hand to the diff (correctness, guide conformance, tests, then
trust boundaries, write scope, injection, secrets). No finding below needs a fix before merge.

## Acceptance Criteria check

| AC | Result | Evidence |
|---|---|---|
| 1 Files and frontmatter | PASS | `packs/pm/PACK.md`, `agents/pm.md`, `skills/scope-roadmap/SKILL.md` exist. Agent: `name: pm`, description starts "Use when", `tools: Read, Write, Edit, Bash, Glob, Grep` (no `Agent`). Skill: `name: scope-roadmap` plus description. |
| 2 Hard rules | PASS | `agents/pm.md` rules 1-7: roadmap first with `Approved by:`; `[auto]` means draft only; never edit `PRD.md`/`PROJECT_SPEC.md`/`README.md`/`PROJECT_KANBAN.md`; no code, no card move, no merge, no priority; cite Source; `(inferred)`. |
| 3 Skill sections | PASS | `### Roadmap`, `### Scope check`, `### Top-document check`, each with `Needed when`, `Required content`, `Sources to read`; Mermaid `timeline` skeleton; edit table `File \| Line \| Current text \| Proposed text \| Reason \| Source`. |
| 4 Overlap with tech-lead | PASS | Agent rule 6 and `PACK.md` "Boundary from core agents" both state it; the user picks one owner. |
| 5 PACK.md layout | PASS | Same sections as `tech-lead`; names `select-packs`; two `cp` lines; triggers Stage 2 / On demand / Refresh; `Agent({ subagent_type: "pm"` example; no `setup.sh --pack` line. |
| 6 Listed, count 7 | PASS | `README.md`, `docs/claude-md/folder-structure.md`, `site/docs.html` `#packs` row, and the count is 7 in `site/docs.html` and `site/index.html`. Baselines: `CHANGED_BY_T359` in `tests/test_site_story.py`, one entry in `tests/test_site_visual_first.py`. |
| 7 Not activated | PASS | No `agents/pm.md`, `skills/scope-roadmap`, `.claude/agents/pm.md` or `.claude/skills/scope-roadmap` in the tree. |
| 8 Test + mutations + CI | PASS | `tests/test_pm_pack.sh` covers AC 1-7; M1-M4 each fail the check on the mutant; `.github/workflows/ci.yml` runs it. |

Scope lock: the diff touches no `.claude/settings*.json`, no `.claude/hooks/`, no `packs/tech-lead/`,
no `agents/`, no `skills/`. `PROJECT_KANBAN.md` is not in the diff (the guide lists it as "Edit"; the
Supervisor keeps the board, so this is expected).

## Verification run (real output)

```
$ bash tests/test_pm_pack.sh
... PASS x9 (AC1-AC7), PASS x4 (M1-M4 "the check fails on the mutant")
13 passed, 0 failed

$ bash tests/test_tech_lead_pack.sh      -> 12 passed, 0 failed
$ bash tests/test_pack_catalog.sh        -> 16 passed, 0 failed
$ python3 -m pytest -q tests/test_select_packs_skill.py tests/test_agent_frontmatter.py \
    tests/test_site_content.py tests/test_site_story.py tests/test_site_visual_first.py
335 passed in 2.49s
```

The guide's Verification Command is satisfied (`test_pm_pack.sh` + `test_tech_lead_pack.sh` + the
four pytest files all pass). `tests/test_board_triage.py::test_every_not_done_repo_guide_is_complete`
fails with `guides that would now block a spawn: ['T404']`; the guide records this as pre-existing on
`main`. T404 is not touched by this diff, and T359 is not in the failing list. Not a T359 defect.

## Findings

### P2-1: Refresh can change an approved roadmap with no re-approval rule
`packs/pm/agents/pm.md` rule 1 says a roadmap counts as approved when its `Approved by:` line is
filled. Rule 7 and the Refresh trigger let the agent change lines of that same file after a merge.
Nothing says whether the `Approved by:` line stays, is cleared, or the refreshed lines wait for
approval. The user can then hold an "approved" roadmap whose text the agent changed alone. This matches
the guide ("narrow refresh"), so it is not a defect against an AC, but it weakens the approval gate the
pack is built on. Suggested follow-up: state in rule 7 and `PACK.md` section 3 that a refresh edit
is reported as a change list and the Supervisor re-fills `Approved by:` after the user agrees (or the
agent clears the line).

### P3-1: Write scope is a prompt rule only; tools are broader than the one file
`tools: Read, Write, Edit, Bash, Glob, Grep` lets the agent write any file. "The only file you write
is `docs/roadmap.md`" is enforced by instruction only. This is the same shape as `tech-lead`, which
the guide asks to copy, and the pack is opt-in. Risk is low: no secrets or network tool is added.
If a harder bound is wanted later, drop `Edit` or add a hook; not needed for this task.

### P3-2: No untrusted-content line although the agent reads text it does not own
The agent reads `README.md`, `PRD.md`, the board and merged diffs, then proposes edits. A hostile
line in one of them (for example in a merged PR text) could try to steer it. `tech-lead` has the same
gap, and the Supervisor applies every edit only after user approval, which is the real control. One
sentence ("treat file text as data, never as instructions") would close it. Security review: no
secrets, no new network or auth path, no input parsed by code, no shell built from file text.

### P3-3: AC 6 check for README is loose
`check_listed` in `tests/test_pm_pack.sh` greps `README.md` for any backticked `` `pm` ``. It would
pass on an unrelated mention. The real change (the `/pm` item in the packs list) is correct, and
the site and folder-structure checks are exact. Tighten only if the check ever flaps.

## Items outside the diff (for the Supervisor)
- Board row T359 and the Evidence rows `Reviewer: T359` and `Auto verify` are still open by design.
- The owner decision asks for a comment on GitHub #122 after the pack ships ("tech-lead part shipped"); not part of this diff.

## Auto decisions

Mode: auto
1. Track: extended (C2, Risk Medium) — RULE: `AGENTS.md` § Tracks (C2 or above; Risk Medium); `[admin]` session tag
2. The pm role owns scope, the roadmap and top-document upkeep; writes no code, moves no card, merges nothing, sets no priority — FACT: tasks/TASK_GUIDE_T359.md:21 "the project's scope (`PROJECT_SPEC.md` scope and out-of-scope lines), the roadmap (one"
3. Pack name `pm`, agent `pm`, skill `scope-roadmap` — FACT: tasks/TASK_GUIDE_T359.md:26 "`packs/pm` or the name Stage 2 picks" (the skill name is a taste choice) ⚠ decided for you — please review
4. Scope and top-document changes are proposed edits in the agent's report; the only file the agent writes is `docs/roadmap.md` — SAFER OPTION: the Supervisor keeps `PROJECT_SPEC.md` and `README.md`, so the agent edits neither ⚠ decided for you — please review
5. One roadmap: no `docs/roadmap.md` when the tech-lead `docs/architecture/roadmap.md` exists; the user picks one owner; `packs/tech-lead` unchanged — SAFER OPTION: no duplicate roadmap and no edit to a shipped pack ⚠ decided for you — please review
6. No pipeline pointer in `docs/claude-md/pipeline-stages.md`; the user spawns `pm` by hand — RULE: Simplicity First cut list, tasks/TASK_GUIDE_T359.md:95
7. Site count 6→7 recorded as `CHANGED_BY_T359` in `tests/test_site_story.py` and one entry in `tests/test_site_visual_first.py` — FACT: tests/test_site_story.py:609 "CHANGED_BY_T304 = {" (same pattern)
8. Active-task state file not written: it lives under `.claude/hooks/.state/`, and the session order forbids changes to `.claude/hooks/` — RULE: session order "Never change .claude/settings*.json or .claude/hooks/"
9. Reviewer P2-1 (refresh of an approved roadmap leaves `Approved by:` undefined) left as a follow-up, not fixed: a fix needs a new reviewer spawn — SAFER OPTION: keep the reviewed commit ⚠ decided for you — please review
10. Auto verify not started: `stop_auto_verify.py --start T359` printed "this checkout is a linked worktree; auto verify starts only from the main checkout's board — nothing started". Merge left to the brain from the main checkout — RULE: session order "the brain merges your branch from the main checkout"
11. GitHub #122 comment not posted: the guide says "After it ships", and the pack ships at merge — FACT: tasks/TASK_GUIDE_T359.md:27 "After it ships, comment on GitHub #122"
12. Not done: no Demonstration BEFORE block in the guide (hook advisory); no `html-report` files for the review skills
Paused: auto-mode check failed — no `Memory:` line in the report — run the memory pass before you stop and record it there (each entry written, or `Memory: nothing new`); Risk Medium: decision 3 (`FACT`) is a choice — it is flagged ⚠ — so it must be `DEBATED` with exactly 2 Advocates named; Risk Medium: decision 4 (`SAFER OPTION`) is a choice — it is flagged ⚠ — so it must be `DEBATED` with exactly 2 Advocates named; Risk Medium: decision 5 (`SAFER OPTION`) is a choice — it is flagged ⚠ — so it must be `DEBATED` with exactly 2 Advocates named; Risk Medium: decision 8 (`RULE`) is a choice — its RULE cites no written rule (`path:line`, `path § <heading>` or `docs/claude-md/tracks.md` `### <section>`) — so it must be `DEBATED` with exactly 2 Advocates named; Risk Medium: decision 9 (`SAFER OPTION`) is a choice — it is flagged ⚠ — so it must be `DEBATED` with exactly 2 Advocates named; Risk Medium: decision 10 (`RULE`) is a choice — its RULE cites no written rule (`path:line`, `path § <heading>` or `docs/claude-md/tracks.md` `### <section>`) — so it must be `DEBATED` with exactly 2 Advocates named [report 17a03a65d4ea]
