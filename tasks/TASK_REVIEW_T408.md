# TASK_REVIEW — T408: Merge gate blocks a missing board file when `.claude/board.json` is unusable

> Sibling of `tasks/TASK_GUIDE_T408.md`. Reviewer: fresh-context spawn, Stage 4, commit `0c69cea566adf8c4540ca9fe4c3c5752225ba7f0` (diff `main...0c69cea5`).

## Verdict: FAIL (one P1: the change breaks 2 pin tests; the fix itself is correct)

### Findings

- **P1-1 — the commit is not on the merge-gate allowlist, so 2 pin tests go red.** `.claude/hooks/tests/merge_gate_guard.py:188-191` (`AUTHORISED_TASKS`) does not list `T408`. The guide's own "Pre-existing pin tests" row named `test_merge_gate_guard.py`. Full suite on this commit: `tests/test_auto_mode.py::test_ac4_merge_gate_file_is_unchanged` and `tests/test_t341_gate1_doctrine.py::test_ac7_every_gate_commit_since_the_base_names_an_authorised_task` fail with `commit names no task authorised to change .claude/hooks/pre_bash_block_unsafe_merge.py (...): 'fix(T408): merge gate blocks a missing board file when .claude/board.json cannot be read [ticket]'`. Both pass on `main` (no T408 commit there). That file is the guard's audit trail ("Adding a task is the record ... with the Supervisor's sign-off"), so the reviewer did not edit it. Fix: the Supervisor (with the owner's sign-off, the guide already records the owner's approval of the hook edit) adds `"T408"` and a comment line naming the rule it owns (the missing-board branch blocks in mode `unusable`) to `AUTHORISED_TASKS`, in a commit whose subject may name T408, then re-runs the full suite.
- **P3-1 — `tests/test_t356_middle_track.py::test_ac6_no_hook_or_settings_change` also fails** (`hook or settings files changed: .claude/hooks/pre_bash_block_unsafe_merge.py`). It fails for any branch that edits a hook (it diffs the merge-base with `main` against `.claude/hooks`), so it is a branch artifact, not a T408 logic defect. I did not run the full suite on `main`, so I cannot say whether it is one of the two known failures; the Supervisor should compare against the main baseline before merge.
- No P0, P2.

### Code review (inline; the `Skill` tool is not available in this spawn, so the checklist was applied by hand)

- Change is the one planned branch: `if mode != "local":` plus a mode-specific message. Matches D1 = A and the guide's Approach. Surgical: 15 lines in the hook, 28 in tests, plus the board row move (a Supervisor commit).
- `online` message is byte-identical to the old text (checked in the diff); `notes` still appended. T162 tests unchanged and green.
- Stale text: the T162 comment is updated. `Local and unusable configs never pull` (hook line 3890) stays true. Grep for `missing in board mode online` finds only the hook itself and no test or doc pins it. No `docs/` or `site/` text states "blocks only online".
- Tests: `unusable_project` swaps `board_sync.py` for a marker script, so AC 6 (no pull) is a real check. The reason is asserted to contain `.claude/board.json` and `cannot be read`. Negative case `git status` present. Red-first confirmed (below).
- Edge cases: empty file, a folder or unreadable file all go through `board_mode` -> `unusable` (guide allows one test). `board.json` valid with no `board` key stays `local`, still allows (AC 3), covered by the existing local test.

### Security review (inline, Risk High)

- The change only tightens a gate: a state that exited 0 silently now blocks. No new input is parsed; the reason strings are constants (no user data interpolated), so no injection into the hook's JSON output.
- `unusable` runs no subprocess (`pull_cache` is called only for `online`), confirmed by the marker test.
- The silent-pass path the task names (corrupt `board.json` and move the board file) is closed. Residual, out of scope by the guide: an agent that writes a valid `board.json` with no `board` key makes the project `local`, which still allows by T162 AC 5. That is the design choice of D1, not a defect of this change.
- Fail-closed direction matches `moments.py:10` and the sensitive-path hook. No new file written, no permission or path handling touched.

### Acceptance Criteria trace

| AC | Check | Result |
|----|-------|--------|
| 1 push and merge block with `unusable` | `test_unusable_board_json_missing_board_blocks[git push origin main]`, `[git merge fix/t900-x]` | pass |
| 2 reason names `.claude/board.json` | same test, asserts `.claude/board.json` and `cannot be read` in the reason | pass |
| 3 local, no board file, still allows | existing `test_local_missing_board_still_allows` | pass |
| 4 online, failed pull, still blocks with pull message | existing T162 tests, unchanged | pass |
| 5 `unusable`, `git status`, no block | `test_unusable_board_json_does_not_block_other_commands` | pass |
| 6 `unusable` runs no pull | marker file `scripts/pulled` absent in the AC 1 test | pass |

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `tests/test_board_untrack_kanban.py`: `test_unusable_board_json_missing_board_blocks` (2 params), `test_unusable_board_json_does_not_block_other_commands`. Verification command: `66 passed in 6.94s` |
| Verification command run | ☑ pass | `python3 -m pytest tests/test_board_untrack_kanban.py .claude/hooks/tests/test_merge_gate_my_tasks.py tests/test_pull_moments.py -q` -> `66 passed in 6.94s` |
| Verification command run (round 2) | ☑ pass | Same command at `23d72484` -> `66 passed in 7.09s` |
| Negative cases hold | ☑ pass | Red run against the prior hook (`git show main:.claude/hooks/pre_bash_block_unsafe_merge.py` copied over the file, then restored; `git diff --stat` showed `1 file changed, 5 insertions(+), 10 deletions(-)` while swapped): `FAILED ...test_unusable_board_json_missing_board_blocks[git push origin main]`, `[git merge fix/t900-x]` -> `2 failed, 1 passed, 36 deselected`. Hook restored, `git status --short` empty |
| verify | ☑ pass | /verify by the user, session c3ad1558-f58c-45a1-bcb7-bc91baea7f7b, commit 008cdff0f8fda00d89669d0c9c2c363558f94634 |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | Reviewed: the diff, the `FileNotFoundError` branch, `board_mode`, the guard allowlist, a grep of tracked files for the old comment and message text. Skipped: `pre_tool_sensitive_path.py` (out of scope, T409) |
| Full smoke suite still green (no regression) | ☑ pass | Round 2 at `23d72484`: `python3 -m pytest -q -p no:cacheprovider tests .claude/hooks/tests` -> `4 failed, 9700 passed, 7 skipped, 679 subtests passed in 688.26s`. Failed: `tests/test_t356_middle_track.py::test_ac6_no_hook_or_settings_change` and `.claude/hooks/tests/test_t324_test_run_not_work.py::test_ac3_the_merge_gate_is_byte_identical_to_main` (both compare the hook with `main`, so any branch that edits the gate fails them: branch artifacts, P3-1); `.claude/hooks/tests/test_agent_guide_dedup.py::test_ac5_ac10_out_of_scope_files_are_byte_identical_to_the_baseline[AGENTS.md-ea6ed03e]` and `.claude/hooks/tests/test_kanban_section_parsing.py::test_find_kanban_section_on_real_current_board` (the guide's 2 known `main` failures; both also fail on a `git archive main` copy, and this branch does not touch `AGENTS.md`). The 2 round 1 pin tests (`test_ac4_merge_gate_file_is_unchanged`, `test_ac7_every_gate_commit_since_the_base_names_an_authorised_task`) now pass |
| **Companion score (easy-verifier)** | ☑ N/A | not run in this review spawn |
| **UI: Visual regression (diff or verdict pasted)** | ☑ N/A | no UI component |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ N/A | no UI component |
| **UI: Responsiveness at target viewports** | ☑ N/A | no UI component |

---

## Review round 2

Reviewer: qa-expert, fresh context, 2026-12-10, commit `23d7248462651f32c549aa4be32da3fc631d2406` (diff `main...23d72484`; round 1 was `0c69cea5`). The `Skill` tool is not available in this spawn: `code-review` and `security-review` were applied by hand.

### Verdict: PASS (no P0, P1 or P2; two P3)

### Findings

- **P1-1 (round 1) is closed.** `23d72484` adds `"T408"` and a `#   T408 —` comment to `AUTHORISED_TASKS` in `.claude/hooks/tests/merge_gate_guard.py:188-194`, and repoints the tuple pin in `.claude/hooks/tests/test_merge_gate_guard.py:138-143`. The comment names the rule T408 owns and the owner's sign-off (Q75). `tests/test_auto_mode.py`, `tests/test_t341_gate1_doctrine.py` and `.claude/hooks/tests/test_merge_gate_guard.py` all pass (`185 passed` together with the T356 file, 1 expected failure, see P3-1).
- **Round 2 code change (`b9853ac1`) is correct.** The `unusable` message now reads `... fix .claude/board.json, then retry (removing it switches the project to local mode and turns off this check: that is the user's decision, not a fix)`. AC 2 still holds (names `.claude/board.json` and `cannot be read`). The test pins the new text (`fix .claude/board.json, then retry`, `the user's decision, not a fix`) and the no-pull marker. The `online` message is byte-identical to the old text.
- **P3-1 — two branch-artifact tests fail by design:** `tests/test_t356_middle_track.py::test_ac6_no_hook_or_settings_change` and `.claude/hooks/tests/test_t324_test_run_not_work.py::test_ac3_the_merge_gate_is_byte_identical_to_main`. Both diff the gate or `.claude/hooks` against `main` (merge-base is `main` itself, `df8ee783`), so they fail for any branch that edits the gate. They are not a logic defect of T408; the Supervisor should expect them red until the branch is merged.
- **P3-2 — the commit subject `block message names no bypass` is slightly stronger than the text.** The message does mention removal of `.claude/board.json`, but frames it as the user's decision and not a fix. Debate decision 2 chose this wording on purpose; it is only a note so the owner reads the real text. Residual: an agent reading the message can still learn that deleting the file turns the check off. That bypass exists in `local` mode by T162 AC 5 and by D1 = A, and is not new.
- Stale text: grep of `docs/`, `site/` and `.claude/hooks/lib` finds no text that says a missing board blocks only `online`. `moments.py:9-10` stays true.

### Code review (by hand)

Surgical (one branch, one message, one allowlist entry, tests). Matches D1 = A and the guide's Approach; the one deviation from the guide's wording (decision 2) keeps every AC. No new abstraction. Tests are real checks: `unusable_project` swaps `board_sync.py` for a marker script, and the round 1 red run on the old hook still holds (the hook branch logic is unchanged since `0c69cea5`, only the message text).

### Security review (by hand, Risk High)

The change only tightens a gate and now gives a message with no instruction to bypass. Reason strings are constants (no interpolation, no injection into the hook JSON). `unusable` starts no subprocess (`pull_cache` runs only for `online`; the marker test shows it). The allowlist edit widens what may change the gate file by one task, with the owner's recorded sign-off, and does not change gate logic. Residual (out of scope, unchanged from round 1): a valid `board.json` with no `board` key reads as `local` and allows, by T162 AC 5 and D1.

### Acceptance Criteria trace (round 2)

| AC | Check | Result |
|----|-------|--------|
| 1 | `test_unusable_board_json_missing_board_blocks[git push origin main]`, `[git merge fix/t900-x]` | pass |
| 2 | same test: `.claude/board.json`, `cannot be read`, `fix .claude/board.json, then retry` in the reason | pass |
| 3 | `test_local_missing_board_still_allows` | pass |
| 4 | existing T162 online tests, unchanged | pass |
| 5 | `test_unusable_board_json_does_not_block_other_commands` | pass |
| 6 | marker file `scripts/pulled` absent | pass |

The `verify` row stays empty (the auto verify hook writes it). The Supervisor must still resolve the worktree lookup noted under `## Auto decisions` before the auto verify run can count this worktree's test runs.

---

## Demonstration

**BEFORE**: on the prior hook, `board.json` = `{not json`, no board file, `git push origin main`: the gate printed nothing and exited 0 (`json.decoder.JSONDecodeError: Expecting value` when the test parsed the empty stdout).

**AFTER**: same state: `{"decision": "block", "reason": "[hook:pre_bash] Board gate — cannot push/merge:\n  • PROJECT_KANBAN.md is missing and .claude/board.json cannot be read: fix .claude/board.json, then retry (removing it switches the project to local mode and turns off this check: that is the user's decision, not a fix)"}` (asserted by the new test; wording from decision 2 below, after review round 1).

**DELTA**: a broken `.claude/board.json` plus a moved board file no longer gives a silent merge or push pass.

**WITNESS**: qa-expert reviewer, 2026-12-10, in the T408 worktree.

## Auto decisions

Mode: auto

1. Ran T408 in auto mode on the extended track (Risk High, a merge-gate change) — RULE: `docs/claude-md/tracks.md` `### Session tags` (step 2: under `[ticket]`, "Run the ticket from Stage 0 to Stage 5 in auto mode")
2. The `unusable` block message no longer offers "remove it for local mode" as a fix; it says fix `.claude/board.json`, and that removing it is the user's decision, not a fix — DEBATED: C (Advocate 1: C, fix first, removal only for a project with no online board, with its effect stated; Advocate 2: C, removal named as the user's decision, `.claude/hooks/lib/board/moments.py:10` "each picks the side that cannot loosen a gate"; Advocate 3: A, keep the guide's text, `tasks/TASK_GUIDE_T408.md:123`). Chosen by `moments.py:10`; a deviation from the guide's Approach note, not from an AC (AC 2 holds) ⚠ decided for you — please review
3. `T408` is not added to `AUTHORISED_TASKS` until the owner signs off — RULE: `tasks/TASK_REVIEW_T408.md` § Auto decisions (user's answer 2026-12-10: "do not edit that file until the owner approves")
4. The active-task state file goes in the main checkout `/home/hungnguyenhuu/workspace/pets/personal-agentic-claude`, own session file only — RULE: `tasks/TASK_REVIEW_T408.md` § Auto decisions (user's answer 2026-12-10: "go on")

Resolved 2026-12-10 (the user removed `wt-guides-t408-t409`): the merge gate could not find this ticket's worktree: two worktrees have a branch that names T408 (`fix/t408-unusable-board-blocks` here, and `docs/guides-t408-t409` at `/home/hungnguyenhuu/workspace/pets/wt-guides-t408-t409`), and the main checkout's board row names no branch, so `auto_mode.own_worktree` returns None and the test runs in this worktree's trace do not count (Gate 5)

Checks: Supervisor `code-review` on `main...0c69cea5`: no P0, P1-1 (allowlist, waits for the owner), P3 (test docstring); Supervisor `security-review`: no finding ≥ 8; Reviewer: T408 round 1 FAIL at `0c69cea5` on P1-1 only; guide verification command after decision 2: `66 passed in 9.26s`; full suite at `0c69cea5`: `3 failed, 2887 passed` (P1-1 x2, P3-1); real run: the hook blocks in the test fixture, auto-checked, not /verify
Memory: nothing new
Not done: merge (yours); auto verify: ☐ blocked (session c3cebf31-3089-462c-98c2-f1bdd185a83f, commit 6195bef225c3fff86e93cc7acde410f3ed6b82fd, log .claude/verify-runs/T408-6195bef225c3.log)
Paused: auto-mode check failed — no test run in memory/event-trace/T408.jsonl — write /home/hungnguyenhuu/.easy-brain/worktrees/personal-agentic-claude/T408/.claude/hooks/.state/active_task.d/$CLAUDE_CODE_SESSION_ID with the task ID (minimal-track step 1): `mkdir -p /home/hungnguyenhuu/.easy-brain/worktrees/personal-agentic-claude/T408/.claude/hooks/.state/active_task.d && printf '%s\n%s\n' "T408" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" > /home/hungnguyenhuu/.easy-brain/worktrees/personal-agentic-claude/T408/.claude/hooks/.state/active_task.d/$CLAUDE_CODE_SESSION_ID`, then rerun the task's tests so the trace records them under the task, then stop [report 5ae44a28f58f]
Paused: auto-mode check failed — Risk High, but no decision was DEBATED with 3 Advocates; 1 `DEBATED` line(s) need ≥3 Advocate `Agent` calls (description `Advocate <n>:` and a prompt starting `Using the repo, answer alone:`); the trace has 0; extended track, but the trace has no `code-review` Skill call (Stage 4 runs in auto mode); Risk High, but the trace has no `security-review` Skill call [report 8fecde50d378]
