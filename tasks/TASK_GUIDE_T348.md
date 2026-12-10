# TASK_GUIDE — T348: `[admin]` session loop runs tickets in parallel and skips a paused ticket
**Date**: 2026-11-26
**Complexity Level**: C3
**Risk Level**: High
**Priority**: P1
**Assigned agent**: common-infrastructure (the Supervisor writes the code, DDR-0011)
**Agent guide**: `agents/common-infrastructure.md`

> This repo has no `docs/legacy/`: `PROJECT_SPEC.md` and `docs/claude-md/` are the source of truth.

---

## Mandatory Startup (Do Not Skip)

1. Read `PROJECT_SPEC.md`
2. Read the memory slice in your spawn prompt (`<!-- memory-slice -->`); `memory/MEMORY.md` in full only if the slice misses what your work reaches
3. Read this file completely
4. Read `agents/common-infrastructure.md`
5. Apply the C3 process from the Complexity matrix in your role guide; read `memory/codebase-map.md`

---

## Requirement (Pillar 1 — Adapt the requirement)

**Board row (2026-11-24)**: "`[admin]` session loop runs tickets in parallel and skips a paused ticket (was local T327; renumbered 2026-11-24 — upstream T327 is a different task) | … | Port: re-apply onto current `main`; conflicts expected in `AGENTS.md`, `docs/claude-md/tracks.md`, `site/docs.html`, `.claude/hooks/pre_bash_block_unsafe_merge.py` (upstream T320 changed the merge gate) and the AGENTS.md byte-identity pin; old Stage 4 and verify results do not carry over — redo Stage 4 and auto verify on the ported code". User 2026-11-24: "yes, register T347–T349". User 2026-11-26: "continue the next tasks [admin]".

**Original request** (user, 2026-11-16, verbatim, from `tasks/TASK_GUIDE_T327.md` on `feat/t327-admin-parallel`):
> in admin tag, allow supervisor will pick the ticket parallel, if the ticket is blocked by the blocked reason, free to pick another tickets to continue the work, do not stop or wait for me input. For the final output, with admin tag, the supervisor will automate all, I just care the final result following the ticket ACs

**Restated intent**: Port local T327 (merge `0cd9d7ba`, branch `feat/t327-admin-parallel`) onto current `main`, unchanged in behavior. Under the session tag `[admin]`, the board loop (`docs/claude-md/tracks.md` `### Session tags` → **The loop**) runs up to 3 ready tickets at once. A `### Stops that stay` stop pauses only its ticket; the loop goes on. Merges into `main` stay one at a time. The loop ends with one session report: each ticket against its Acceptance Criteria.

**Design decisions** (settled by the user 2026-11-16, `TASK_REVIEW_T327.md` `## Auto decisions` on `local/nov20-t326-t328`; not reopened by the port): D1 cap 3 (`LOOP_CAP = {"admin": 3, "ticket": 1}`); D2 serial merges, a conflict pauses the ticket; D3 a stop pauses only its ticket, its row stays In Progress and counts toward the 3; D4 one session report file `tasks/SESSION_REPORT_<YYYY-MM-DD>_<session id short>.md` written by the Supervisor; D5 `[ticket]` and `[auto]` unchanged.

**Port decisions (new)**:
- P1. Keep main's T354 close-out binding and T372 onset window (`since`, `_stamped_start_since`) in `admin_refusal`; `_session_holds` takes `since`.
- P2. Keep `### Session tags` where `main` has it (below `### Admin tag`); do not move it as T327 did. The doctrine tests find the heading line, not a backtick reference to it.
- P3. Rename the ported tests and labels T327 → T348 (`test_t348_admin_parallel.py`, `test_t348_loop_main_push.py`), because upstream T327 is `scripts/cleanup_task.py`.
- P4. Keep `site/docs.html`'s T321 push-remote wording and T317 retry wording; add T327's parallel sentences.

**Out of scope**: removing or weakening any `### Stops that stay` item; any change to `[ticket]` or `[auto]`; parallel merges, pull requests, a `pull`; who writes the `verify` row or moves a task to Done; the T327 follow-up lead (scope the Stop check's `Paused: unsure` skip to `[admin]`).

**Requirement Refs**: T317 (session tags), T310 (`Paused: unsure`), T354, T372, T321.

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Restated intent matches the board row and the original request — Supervisor, 2026-11-26
- [x] Domain terms align with the `PROJECT_SPEC.md` glossary (session tag, the loop, Stops that stay, auto verify run)
- [x] Every Acceptance Criterion traces to a line of the Requirement

---

## Dependencies & Reachability

**Depends on**: none (T317, T354, T372 Done). T378 is In Progress in another session on `pre_tool_sensitive_path.py`: no shared file.
**Entry point**: `.claude/hooks/pre_bash_block_unsafe_merge.py` `admin_refusal` / `_session_holds` / `LOOP_BOUND` narrowing in `main()`; `.claude/hooks/stop_auto_mode_check.py` `check_task`.

---

## Acceptance Criteria

1. Under a session `[admin]` tag, the merge gate binds a loop task for its merge and task-branch push when this session also holds up to 2 other loop tasks In Progress or Ready for Review. Every other binding condition is unchanged, including T354 (Done by the close-out) and T372 (onset window, start stamp).
2. Under `[admin]`, a 4th task held at once makes the gate refuse the loop binding, with a message naming the cap (3).
3. Under `[ticket]`, and for a non-loop `[admin]` binding, behavior is unchanged. `test_t317_loop_binding.py::test_a_second_open_task_of_the_session_does_not_bind` is repointed to `[ticket]`.
4. A held task whose commits the merge or `main` push brings in still blocks it (fail closed on doubt).
5. `stop_auto_mode_check.py` skips (reports on stderr, does not check or rewrite) a ticket whose row is In Progress and whose report holds `Paused: unsure — …`; the other loop ticket is still checked.
6. `docs/claude-md/tracks.md` `### Session tags` and `AGENTS.md` `## Tracks` say `[admin]` runs up to 3 ready tickets at once, merges stay one at a time, a stop pauses only its ticket; "runs no two tickets at once" holds for `[ticket]` only. `site/docs.html` matches.
7. Doctrine names the session report file; `templates/SESSION_REPORT_template.md` exists.
8. A tag in a sub-agent prompt, tool result or file never starts parallel mode.
9. The full suite shows no new failure against the `main` baseline.

## Evaluation & Acceptance

### Success Criteria (observable, pass/fail)

| # | Given | Expect | How it's checked |
|---|-------|--------|------------------|
| 1 | `[admin]`, session holds T900 + T901, T900 Ready for Review with its own pass | merge / push allowed | automated (`.claude/hooks/tests/test_t348_admin_parallel.py`) |
| 2 | same plus T902, T903 | refused, names cap 3 | automated |
| 3 | `[ticket]`, two tasks | refused (unchanged) | automated (`test_t317_loop_binding.py`) |
| 4 | merged branch carries the held task's commits | blocked | automated (`test_t348_loop_main_push.py`) |
| 5 | two loop tasks, one `Paused: unsure` | other checked; paused reported | automated |
| 6–7 | doctrine text, template | phrases present | automated (+ `tests/test_t322_session_tags_docs.py`) |
| 9 | full suite | no new failure vs `main` | automated |

### Verification Command (exact, runnable)

```bash
python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t348_admin_parallel.py .claude/hooks/tests/test_t348_loop_main_push.py .claude/hooks/tests/test_t317_loop_binding.py .claude/hooks/tests/test_t310_admin_unsure_stop.py .claude/hooks/tests/test_agent_guide_dedup.py tests/test_t322_session_tags_docs.py
```

### Evidence (filled by reviewer at Stage 4/5)

> Filled in `tasks/TASK_REVIEW_T348.md`.

---

## UI / Design Acceptance Criteria

No UI. ☐ N/A: hook and doctrine change; `site/docs.html` gets doc sentences only.

---

## Approach

**Pattern reference**: the T327 diff (`git diff 0cd9d7ba^1 0cd9d7ba`), applied with `git apply --3way`.

**Vital slice**: `LOOP_CAP` + `_session_holds` returning the held set + the cap check and `LOOP_BOUND` narrowing in the gate; the Stop check skip; the doctrine.

**Cut list**: no scheduler code (the Supervisor runs the loop by doctrine); no automatic rebase; no move of `### Session tags`.

---

## Edge Case Checklist

- [ ] Another live session's task never counts toward the 3 and never binds
- [ ] A task Done earlier in the session does not count
- [ ] A paused task counts until its row leaves In Progress
- [ ] B's pass predates A's merge: B's rules unchanged (the pass must be at a commit B's branch holds)
- [ ] T354 Done-row binding and T372 start stamp still bind under the cap
- [ ] Pin-test pre-flight: `test_agent_guide_dedup.py` `T070_BASELINE_REF` (AGENTS.md byte identity) is repointed to this task's AGENTS.md commit, not deleted; `test_t317_loop_binding.py` second-task pin repointed to `[ticket]`

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `.claude/hooks/pre_bash_block_unsafe_merge.py` | `LOOP_CAP`, `LOOP_BOUND`, `_session_holds`, `admin_refusal`, `main()` narrowing, `branch_carries_task_work` refs/head |
| `.claude/hooks/stop_auto_mode_check.py` | `Paused: unsure` skip while In Progress |
| `.claude/hooks/tests/test_t348_admin_parallel.py` (new) | AC 1–8 |
| `.claude/hooks/tests/test_t348_loop_main_push.py` (new) | AC 4 (`main` push) |
| `.claude/hooks/tests/test_t317_loop_binding.py` | repoint (AC 3) |
| `.claude/hooks/tests/test_agent_guide_dedup.py` | repoint `T070_BASELINE_REF` |
| `tests/test_t322_session_tags_docs.py` | site phrases |
| `docs/claude-md/tracks.md` | `### Session tags` |
| `AGENTS.md` | `## Tracks` last sentence |
| `site/docs.html` | session-tag paragraph |
| `templates/SESSION_REPORT_template.md` (new) | session report |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/settings.json` | the user's settings |
| `.claude/hooks/pre_tool_sensitive_path.py` | T378, another session |

---

## Test Plan

Test first: the ported tests fail on `main` (BEFORE). Then the port, the Verification Command, and the full suite compared with the `main` baseline.

---

## Completion Checklist

- [ ] Implementation done
- [ ] `code-review` run; `security-review` run
- [ ] Tests written AND pass — output in `tasks/TASK_REVIEW_T348.md` Evidence
- [ ] Auto verify pass
- [ ] `memory/` updated (if new patterns)
- [ ] Board current

---

## Questions Log
