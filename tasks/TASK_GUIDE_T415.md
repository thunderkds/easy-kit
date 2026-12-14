# TASK_GUIDE — T415: Full automation, the flow runs end to end without the owner
**Date**: 2026-12-14
**Complexity Level**: C3
**Risk Level**: High
**Priority**: P1
**Assigned agent**: implementer (the Supervisor codes; Gate 1)
**Agent guide**: `agents/implementer.md`
**Analysis model**: Fable (`claude-fable-5-2`), for the analysis and every `Reviewer: T415` spawn
**Branch / worktree**: `feat/t415-full-automation` in `../wt-T415`, based on branch `upgrading` (`ad29b8cb`: main + T414 + T413 + T389). Merge target: `upgrading` only, never `main` (the owner, 2026-12-13).

---

## Mandatory Startup (Do Not Skip)

Before writing any code:
1. Read `PROJECT_SPEC.md`
2. Read the memory slice in your spawn prompt (`<!-- memory-slice -->`). Read `memory/MEMORY.md` in full only if your work reaches a file, hook, skill or decision the slice does not cover
3. Read this file completely
4. Read `agents/implementer.md` (or `agents/reviewer.md` for a reviewer)
5. Note the **Complexity Level** above and apply the matching process (brainstorm / decompose / verify depth) from the Complexity matrix in your role guide
6. Read `memory/codebase-map.md` for layout and hotspots
7. Read `docs/brainstorming/BRAINSTORMING_LOG_T415.md` (the Fable analysis) once it exists

---

## Requirement (Pillar 1 — Adapt the requirement)

**Owner's words (2026-12-12):** "after this upgrade the kit's flow must run every step by itself, end to end, without asking the owner". After a passed review and a passed auto verify, the flow merges, updates from `main`, resolves conflicts, re-runs the checks and pushes with no owner prompt. A person stays only where the plan names one (approve a deploy, close an incident) and for real risk (secrets, discarding work). The gates still refuse when review, verify or tests have not passed.

**Hard rule (owner):** "No check may be removed or weakened: a hook may stop asking a person (item 4), but it must still refuse when review, verify or tests have not passed."

**Scope added by the owner, 2026-12-12 (each gets a test):**
1. A test-only change gets a real verify verdict (run the tests), not SKIP written as blocked.
2. The merge gate finds the auto verify record when the ticket ran in a worktree.
3. The gate judges only the ticket being merged: an old ticket's fail row must not block an unrelated merge.
4. Verify leaves no file that breaks the next run (a stray untracked `skills/verify/` gave "blocked (no single verdict line)" twice), and a blocked run restarts without a hand reset of the row.
5. The gate lets a ticket merge `main` into its own branch.
6. `PROJECT_KANBAN.md` and `memory/learnings.md` merge without conflict, keeping both sides.

**Owner prompts seen in this repo, 2026-12-12 to 14 (the evidence the slices must remove):**
- E1 (item 5): `git merge main` / `git merge upgrading` into a task branch, from its worktree, under `[admin]`: "`[admin]` does not allow this command: main names no single task" (T413, T389; the owner ran both by hand).
- E2 (item 3): "Pipeline gate failed — cannot push/merge: • Tasks still In Progress: T414" refused T413's merge.
- E3: "T413 is not the task of the `[admin]` request" until the owner typed "merge T413 [admin]".
- E4 (item 4): a usage-limit `blocked` verify needed the hand reset of `tracks.md` "One retry after `blocked` (T306)" (row reset, commit, log delete).
- E5: the auto-mode Stop check wanted Advocate calls in this session's trace within 6 hours; Debates from an earlier session had to be re-run (T389: 6 agent calls).
- E6 (item 6): merges stopped on conflicts in lists that both tickets extend (`AUTHORISED_TASKS` in `.claude/hooks/tests/merge_gate_guard.py`, its pin test, `test_ac6`).

**Owner leave:** changes under `.claude/hooks/` and `.claude/settings.json` are allowed for T413-T415 ("Allow for T413-T415", 2026-12-12). Every change still gets review and auto verify; no existing check is removed or weakened.

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [ ] The analysis (`docs/brainstorming/BRAINSTORMING_LOG_T415.md`) maps the goal and items 1-6 to code with path:line, and says what is already done
- [ ] Each slice below names its test and the red run it needs
- [ ] Every slice states which refusal it keeps; none removes a refusal for unreviewed, unverified or untested code
- [ ] Split decided: one C3 ticket in slices, or sub-tickets (a C3 larger than one context splits)

---

## Dependencies & Reachability

- Depends on T414 (merged into `upgrading`). Builds on T410 (`evidence_roots`, worktree verify records), T306 (one retry), T380 (parking), T389 (rule A), T341, T205.
- Reachable by the hooks in `.claude/settings.json` and `hooks/hooks.json` (plugin); `scripts/board_sync.py`; `.gitattributes`.

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | A test-only change (only files under `tests/` or `.claude/hooks/tests/`) gets an auto verify run that runs the tests and writes `pass` or `fail`, never `blocked` for "nothing to run" | item 1 |
| 2 | The merge gate, run from the main checkout, finds the auto verify record of a ticket that ran in its own worktree, and refuses when there is none | item 2 |
| 3 | A merge of ticket A is not refused because of another ticket's row (In Progress, or a fail row); a merge of A is still refused when A itself lacks review, verify or tests | item 3, E2 |
| 4 | After an auto verify run, `git status` in the worktree shows no file the run created; a `blocked` run can be retried once by one command, with no hand edit of the row | item 4, E4 |
| 5 | A ticket's session may merge the default branch (`EASY_KIT_DEFAULT_BRANCH`, only; owner 2026-12-14) into the ticket's own branch with no owner prompt; the same command into any other branch, or with conflicts left in, is still refused | item 5, E1 |
| 6 | When a merge stops on `PROJECT_KANBAN.md` or `memory/learnings.md`, `scripts/merge_keep_both.py` resolves it keeping both sides with no hand edit (board by task ID, learnings by entry, no duplicate row), proven by a test merge of two branches that each add a row or an entry (owner, 2026-12-14: resolver script, no `merge=` attribute) | item 6, E6 |
| 7 | Done when: a test runs one whole extended-track ticket through review record, auto verify, an update from `main` with a conflict, resolution, re-check and merge, with zero owner prompts; and the same run with a failing test, a missing review or a failed verify is refused at the merge | goal |
| 8 | Negative: every refusal in the merge gate that exists on `upgrading` (`ad29b8cb`) for unreviewed, unverified or untested code still refuses (a differential run over the existing gate tests: 0 commands newly allowed that the old gate refused for those reasons) | hard rule |
| 9 | A person is still asked for: a secret or credential in the change, discarding work (`reset --hard`, `branch -D`, `clean -f`, force push), a deploy, an incident close | goal ("real risk") |
| 10 | The full suite passes (known board-reading failure excepted); R1-R10 regression set as in T414 | regression |

---

## Evaluation & Acceptance (How we know the agent worked correctly)

### Success Criteria (observable, pass/fail)

| # | Given (input/state) | Expect (output/behavior) | How it's checked |
|---|---------------------|--------------------------|------------------|
| 1 | a temp repo with a ticket whose verified code merges and a second ticket In Progress | the merge passes | automated test |
| 2 | the same, with the ticket's verify row `fail` | the merge is refused | automated test |
| 3 | `git merge main` in the ticket's worktree under `[admin]` | allowed; in another task's branch: refused | automated test |
| 4 | two branches each adding a board row, merged | `scripts/merge_keep_both.py` keeps both rows, no duplicate | automated test |
| 5 | the end-to-end ticket run (AC 7) | zero owner prompts; refused on each missing check | automated test |

### Verification Command (exact, runnable)

```bash
python3 -m pytest -q tests/test_t415_full_automation.py .claude/hooks/tests/test_t415_gate_scope.py
```

### Evidence (filled by reviewer at Stage 4/5)

See `tasks/TASK_REVIEW_T415.md`.

---

## Demonstration

See `tasks/TASK_REVIEW_T415.md` (BEFORE captured before the first implementation commit: the refusals E1-E3 replayed against the gate at `ad29b8cb`).

---

## UI / Design Acceptance Criteria

N/A: no UI component (hooks, scripts, docs and tests only).

---

## Approach

**Pattern reference**: `.claude/hooks/tests/test_t389_merged_ref.py` (temp repos built with the merge-gate fixtures, one test per refusal and per pass); `tasks/TASK_GUIDE_T410.md` (worktree evidence roots).

**Vital slice**: AC 3 and AC 5 (the two refusals that stopped this session for the owner, E1 and E2), then AC 7.
**Cut list**: set by the analysis; never an AC, a stage or a gate.

From the Fable analysis (`docs/brainstorming/BRAINSTORMING_LOG_T415.md`, `9724aa2e`) and the owner's answers of 2026-12-14:

- **Split** (owner: "Sub-tickets T422-T425"). Each sub-ticket has its own guide, review and auto verify, and merges into `upgrading`:
  - **T422** gate scope: items 3 and 5, E1-E3 (AC 2 test pair, AC 3, AC 5, the AC 8 differential harness). C3, Risk High. Vital slice; first.
  - **T423** verify run: items 1 and 4 (AC 1, AC 4). C2, Risk High.
  - **T424** keep-both resolver: item 6 (AC 6), `scripts/merge_keep_both.py`. C2, Risk Medium.
  - **T425** Debate filing: E5 (a `Task ID:` line in the Advocate and Scanner templates). C1, Risk Low.
  - **T415 (this guide)**: AC 7 end to end (extends the T410 `World` harness in `.claude/hooks/tests/test_t410_own_worktree_evidence.py`), AC 8 final differential run, AC 9 (a doctrine pin for the real-risk stops), AC 10, and `docs/claude-md/tracks.md` as built; after T422-T424 are in `upgrading`.
- **Item 6** (owner: "Resolver script"): no `merge=` attribute (it would trip the T295 refusal of every `[admin]` merge and push); the script keeps both sides by task ID (board) and by entry (learnings).
- **Item 5** (owner: "Default branch only"): only `EASY_KIT_DEFAULT_BRANCH` may be merged into the session's own ticket branch with no prompt; merging `upgrading` in still needs the owner.
- **Hook leave**: the owner's "Allow for T413-T415" extends to T422-T425; each sub-ticket adds its ID to `OWNER_ALLOWED_HOOK_TASKS` in `tests/test_t356_middle_track.py` in its first commit, citing this answer.
- Decided by the Supervisor from the analysis' recommendations (no owner rule changes): E3 keeps "binds only the named task" after checking the session's tag form; E6 conflicts in `AUTHORISED_TASKS` stay a hand resolve; AC 9 is proven by a doctrine pin; E5 keeps T293 for a new session.

---

## Edge Case Checklist

- [ ] A ticket branch that merged `main` and then carries another ticket's commits (rule A, T389) is still judged
- [ ] `[auto]` (not `[admin]`) still never merges or pushes
- [ ] A merge with conflict markers left in a file is refused
- [ ] The union merge of `PROJECT_KANBAN.md` cannot duplicate a row moved between sections on both sides
- [ ] Pin-test pre-flight: the `Pre-existing pin tests` row below is filled before work starts
- [ ] Stale references: grep the repo for each changed rule's old wording (`docs/claude-md/tracks.md`, `site/`, `README.md`, skills)

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `.claude/hooks/pre_bash_block_unsafe_merge.py` | items 3, 5 (gate scope; merge of the default branch into the ticket's own branch) |
| `.claude/hooks/stop_auto_verify.py` | items 1, 4 (test-only verdict, clean run, one-command retry) |
| `.claude/hooks/lib/` | shared helpers as the analysis finds |
| `.gitattributes` | item 6 (merge driver or `merge=union` for the board and learnings) |
| `docs/claude-md/tracks.md` | the rules as built |
| `tests/test_t415_full_automation.py`, `.claude/hooks/tests/test_t415_gate_scope.py` | new tests |
| `.claude/hooks/tests/merge_gate_guard.py`, `test_merge_gate_guard.py` | add T415 to `AUTHORISED_TASKS` |
| Pre-existing pin tests | `test_merge_gate_guard.py` (allowlist), `tests/test_t356_middle_track.py` `test_ac6` (commits name T415: covered by the T413-T415 leave), tests that pin `tracks.md` text, `test_auto_verify.py`; list in full after the analysis |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/settings.local.json` | owner-only |
| `main` (the branch) | the merge target is `upgrading` only (owner, 2026-12-13) |

---

## Test Plan

Test first per slice: each AC gets a red run on `ad29b8cb` before its change. Then the slice's tests, the merge-gate and auto-verify suites, and the full suite. A differential run (AC 8) of the old and new gate over the existing gate tests' commands.

---

## Completion Checklist

- [ ] Implementation done
- [ ] Self-review: `Skill({ skill: "code-review" })` run
- [ ] Security review: `Skill({ skill: "security-review" })` run (Risk High)
- [ ] Tests written AND pass — output pasted into `tasks/TASK_REVIEW_T415.md`'s Evidence table (Hard-Stop Gate 5)
- [ ] Auto verify pass
- [ ] `memory/` updated
- [ ] Supervisor notified: task ready for Stage 4 review

## Questions Log

- 2026-12-12 Q (Supervisor to owner): how to handle `.claude/hooks/` and `.claude/settings.json`? A (owner): "Allow for T413-T415".
- 2026-12-13 Owner: merge into `upgrading`, never `main`; "we will review the upgrading when need to merge on main".
- 2026-12-14 Q (Supervisor to owner, from the Fable analysis): split; item 6 mechanism; item 5 scope. A (owner): "Sub-tickets T422-T425 (Recommended)"; "Resolver script (Recommended)"; "Default branch only (Recommended)".
