# TASK_REVIEW — T404: Guard (hook) fixes, one task

> Sibling of `tasks/TASK_GUIDE_T404.md`. Branch `fix/t404-guard-fixes`, worktree
> `~/.easy-brain/worktrees/personal-agentic-claude/T404`.

## Auto decisions

Mode: auto
1. One ticket at a time, T402 first, then the rest one by one; the owner shows each hook diff and approves it in chat — RULE: tasks/TASK_REVIEW_T404.md § Auto decisions
2. No edit under `.claude/hooks/` until the owner adds `"T404"` to `AUTHORISED_TASKS` in `.claude/hooks/tests/merge_gate_guard.py`; the Supervisor never edits that file — RULE: tasks/TASK_REVIEW_T404.md § Auto decisions
3. The branch is pushed to the remote `github`, never `origin` (`EASY_KIT_ADMIN_REMOTE` is unset, so the `[ticket]` default would be `origin`, the public easy-kit repo); the merge is the owner's — RULE: tasks/TASK_REVIEW_T404.md § Auto decisions
4. T402 AC 4 over T237's `replace_text`: a symlink at the report path is replaced, not written through (T237's branch follows the link with `realpath`) — RULE: `tasks/TASK_GUIDE_T402.md` § Acceptance Criteria row 4; precedent `.claude/hooks/session_start_resume_mark.py:42`
5. T402 takes the `write_row` and `write_verify_line` writers only; `write_slot` stays for the T237 slice — RULE: `tasks/TASK_GUIDE_T402.md` § Approach, cut list ("`write_slot`")
6. `.claude/hooks/tests/test_merge_gate_guard.py` is in scope (handed over from T405): its expected `AUTHORISED_TASKS` tuple adds T346, T348, T380, T379, T205, T325, T401, and T404 once the owner adds it; draft in scratchpad `t405-guard/test_merge_gate_guard.diff`, applied only after the owner's T404 entry — RULE: tasks/TASK_REVIEW_T404.md § Auto decisions
Paused: unsure — two owner actions before the next ticket: the allowlist test needs a `#   T404 —` record line in `.claude/hooks/tests/merge_gate_guard.py` (the owner's file), and `origin` here is `git@github.com:thunderkds/easy-kit.git` (the public repo), so the push of `fix/t404-guard-fixes` waits; options: fix the remote and add the line / push to `github` by hand / stop T404
Checks: T402 done at `6f48b32f` (live hook edit after the owner's `"T404"` entry `fa85b174`): `test_t402_atomic_verify_write.py` 8 failed, 2 passed before; 10 passed after; the guide command `242 passed, 6217 deselected`; every test file that names `stop_auto_verify` `2 failed, 1324 passed` (`tests/test_site_story.py::test_every_paragraph_item_cell_and_definition_of_the_old_page_is_on_docs` fails the same on `main`, ticket T405; `tests/test_t372_start_stamp_run.py::test_ac4_start_with_no_usable_session_id_writes_no_stamp[not a session id!]` passed alone, `6 passed`: load or order). Allowlist test: `1 failed, 41 passed` — the tuple now matches; `T404 is on the allowlist with no rule recorded for it`
Memory: nothing new
Not done: the `#   T404 —` record line (owner); push (remote); T403, T390, T382, T237, T162, T381; Stage 4 review; auto verify; merge (the brain's)
