#!/usr/bin/env python3
"""T348 decision 7 — the `main` push after an `[admin]` loop merge, with another loop ticket held.

Supplements the locked oracle (`test_t327_admin_parallel.py`), which covers the merge and the task
branch push. After the session's own loop merge of T900 into `main`, `git push origin main` is
checked against the whole board (`docs/claude-md/tracks.md` `## Hooks for a task with no guide`).
The other task this session holds (T901, In Progress) no longer blocks it, unless the merged branch
carries T901's commits past the remote's real `main`.

Run with: python3 -m pytest .claude/hooks/tests/test_t327_loop_main_push.py -q -p no:cacheprovider
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_merge_gate_t210 import MERGE, PUSH, gate, git  # noqa: E402
from test_admin_tag import auto_verified, bash, reason, result  # noqa: E402
from test_t317_loop_binding import TAG_AT, loop, pass_written_at  # noqa: E402
from test_t348_admin_parallel import board, siblings, touched  # noqa: E402

assert gate  # the fixture, imported for pytest


def merged_loop(fx, tmp_path, held=("T901",)):
    """The `[admin]` loop session that merged T900's branch into `main` (transcript and git)."""
    git(fx.main, "merge", "-q", "--no-ff", "-m", "T900 merge", "feat/t900-x")
    extra = [touched(fx, t) for t in held] + [
        bash(MERGE + " --no-ff feat/t900-x", fx.main, TAG_AT + 70), result(True, TAG_AT + 71)]
    return loop(tmp_path, "admin", extra=extra)


def done_admin(gate_fixture, in_progress=("T901",)):
    fx = gate_fixture(board(in_progress=in_progress, done=("T900",)))
    auto_verified(fx)
    pass_written_at(fx, TAG_AT + 60)
    siblings(fx, in_progress)
    return fx


def test_main_push_after_the_loop_merge_is_not_blocked_by_another_held_task(gate, tmp_path):
    fx = done_admin(gate)
    assert reason(PUSH + " origin main", fx.main, merged_loop(fx, tmp_path)) is None


def test_main_push_is_blocked_when_the_merged_branch_carries_the_held_tasks_work(gate, tmp_path):
    fx = done_admin(gate)
    git(fx.main, "checkout", "-q", "feat/t901-y")
    git(fx.main, "commit", "-q", "--allow-empty", "-m", "T901: half done")
    git(fx.main, "checkout", "-q", "main")
    git(fx.wt, "merge", "-q", "--no-edit", "feat/t901-y")
    text = reason(PUSH + " origin main", fx.main, merged_loop(fx, tmp_path))
    assert text is not None and "T901" in text, text


def test_main_push_is_still_blocked_by_a_task_the_session_did_not_hold(gate, tmp_path):
    """T901 is In Progress, but this session never changed it: the whole-board rule stands."""
    fx = done_admin(gate)
    text = reason(PUSH + " origin main", fx.main, merged_loop(fx, tmp_path, held=()))
    assert text is not None and "T901" in text, text
