# TASK_REVIEW — T404: Guard (hook) fixes, one task

> Sibling of `tasks/TASK_GUIDE_T404.md`. Branch `fix/t404-guard-fixes`, worktree
> `~/.easy-brain/worktrees/personal-agentic-claude/T404`.

## Auto decisions

Mode: auto
1. One ticket at a time, T402 first, then the rest one by one; the owner shows each hook diff and approves it in chat — RULE: owner's answer in session aeb96c93 (2026-11-30), `tasks/TASK_REVIEW_T404.md` § Auto decisions
2. No edit under `.claude/hooks/` until the owner adds `"T404"` to `AUTHORISED_TASKS` in `.claude/hooks/tests/merge_gate_guard.py`; the Supervisor never edits that file — RULE: owner's answer in session aeb96c93 (2026-11-30)
3. The branch is pushed to the remote `github`, never `origin` (`EASY_KIT_ADMIN_REMOTE` is unset, so the `[ticket]` default would be `origin`, the public easy-kit repo); the merge is the owner's — RULE: owner's answer in session aeb96c93; user memory `never-push-origin`
4. T402 AC 4 over T237's `replace_text`: a symlink at the report path is replaced, not written through (T237's branch follows the link with `realpath`) — RULE: `tasks/TASK_GUIDE_T402.md` § Acceptance Criteria row 4; precedent `.claude/hooks/session_start_resume_mark.py:42`
5. T402 takes the `write_row` and `write_verify_line` writers only; `write_slot` stays for the T237 slice — RULE: `tasks/TASK_GUIDE_T402.md` § Approach, cut list ("`write_slot`")
Paused: waiting for the owner: `"T404"` in `AUTHORISED_TASKS` (`.claude/hooks/tests/merge_gate_guard.py`), then the owner's approval of the T402 hook diff
Checks: T402, in a throwaway checkout of `754ffacd` (not the live hooks): new `test_t402_atomic_verify_write.py` 8 failed, 2 passed before the fix (AC 5 rows pass, as expected); 10 passed after; the 9 hook test files that load `stop_auto_verify.py` `758 passed`; the 10 `tests/` files that name it `1 failed, 567 passed` (the failure, `tests/test_site_story.py::test_every_paragraph_item_cell_and_definition_of_the_old_page_is_on_docs`, fails the same without the fix; ticket T405); `sh scripts/validate.sh`: `validate.sh: PASS`
Not done: every hook edit (waits on the owner); T403, T390, T382, T237, T162, T381; Stage 4 review; auto verify; push to `github`; merge (the owner's)
