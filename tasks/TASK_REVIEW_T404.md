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
Paused: unsure — the owner's sign-off for the hook edits: add "T404" to `AUTHORISED_TASKS` (`.claude/hooks/tests/merge_gate_guard.py`), then approve the T402 hook diff (scratchpad `t402/t402-hook.diff`); options: approve the T402 diff / change it / stop T404
Checks: T402, in a throwaway checkout of `754ffacd` (not the live hooks): new `test_t402_atomic_verify_write.py` 8 failed, 2 passed before the fix (AC 5 rows pass, as expected); 10 passed after; the 9 hook test files that load `stop_auto_verify.py` `758 passed`; the 10 `tests/` files that name it `1 failed, 567 passed` (the failure, `tests/test_site_story.py::test_every_paragraph_item_cell_and_definition_of_the_old_page_is_on_docs`, fails the same without the fix; ticket T405); `sh scripts/validate.sh`: `validate.sh: PASS`
Memory: nothing new
Not done: every hook edit (waits on the owner), the `test_merge_gate_guard.py` list included; T403, T390, T382, T237, T162, T381; Stage 4 review; auto verify; push to `github`; merge (the owner's)
