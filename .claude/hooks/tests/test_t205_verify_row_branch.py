#!/usr/bin/env python3
"""T205 — a verify pass counts only for the task's own code (`tasks/TASK_GUIDE_T205.md`).

When a command's refs do not name the task, the merge gate reads the task's `verify` row from the
working trees. Before T205 a genuine pass in an unrelated worktree cleared the task, because the
run record was checked only against the head of whichever checkout held the row.

Every board, guide, trace and git repo here is constructed.

Run with: python3 -m pytest .claude/hooks/tests/test_t205_verify_row_branch.py -v
"""
import os

import pytest

import test_merge_gate_t210 as t210

gate = t210.gate  # the fixture
merge_gate, git, write = t210.merge_gate, t210.git, t210.write
MERGE, PULL, PUSH, REVIEW = t210.MERGE, t210.PULL, t210.PUSH, t210.REVIEW

COMMANDS = ["other-name", "hash", "dot-pull", "push-after-merge"]


def commit_code(checkout, name, text="code\n"):
    write(os.path.join(checkout, name), text)
    git(checkout, "add", "-A")
    git(checkout, "commit", "-qm", f"code: {name}")
    return git(checkout, "rev-parse", "HEAD")


def pass_row(fx, where, commit=False):
    """The hook's own pass for the head of `where`, written to T900's review file there."""
    cells = fx.hook_pass(where=where)
    write(os.path.join(where, "tasks", "TASK_REVIEW_T900.md"),
          REVIEW.format(tid="T900", result=cells[0], notes=cells[1]))
    if commit:
        git(where, "add", "-A")
        git(where, "commit", "-qm", "T900: review file")


def add_decoy(fx, monkeypatch, branch="decoy"):
    """An unrelated worktree on `branch`, with its own commit and a genuine T900 pass for it."""
    decoy = os.path.join(fx.root, "wt-decoy")
    git(fx.main, "worktree", "add", "-q", "-b", branch, decoy, "main")
    commit_code(decoy, "decoy.txt")
    pass_row(fx, decoy)
    monkeypatch.setattr(merge_gate, "worktree_tasks_dirs",
                        lambda: [os.path.join(fx.wt, "tasks"), os.path.join(decoy, "tasks")])
    return decoy


def command_for(fx, how):
    """The command of AC 1 that brings in the head of `feat/t900-x` without naming the task."""
    git(fx.main, "branch", "-f", "feat/unnamed", "feat/t900-x")
    if how == "push-after-merge":
        git(fx.main, "merge", "-q", "--no-ff", "-m", "m", "feat/unnamed")
        return PUSH + " origin main"
    return {"other-name": MERGE + " feat/unnamed",
            "hash": MERGE + " " + git(fx.wt, "rev-parse", "HEAD"),
            "dot-pull": PULL + " . feat/t900-x"}[how]


def refused_for_t900(text):
    return text is not None and "T900" in text and "verify" in text


@pytest.mark.parametrize("how", COMMANDS)
def test_ac1_a_pass_from_an_unrelated_worktree_clears_nothing(gate, monkeypatch, how):
    fx = gate(t210.kanban(ready=("T900",)))
    commit_code(fx.wt, "work.txt")
    add_decoy(fx, monkeypatch)
    assert refused_for_t900(t210.reason(command_for(fx, how), fx.main))


@pytest.mark.parametrize("how", COMMANDS)
def test_ac5_a_pass_at_the_task_branch_head_still_clears(gate, how):
    fx = gate(t210.kanban(ready=("T900",)))
    commit_code(fx.wt, "work.txt")
    pass_row(fx, fx.wt)
    assert t210.reason(command_for(fx, how), fx.main) is None


@pytest.mark.parametrize("how", COMMANDS)
def test_ac5_a_committed_report_after_the_pass_still_clears(gate, how):
    fx = gate(t210.kanban(ready=("T900",)))
    commit_code(fx.wt, "work.txt")
    pass_row(fx, fx.wt, commit=True)
    fx.reviewed(git(fx.wt, "rev-parse", "HEAD"))
    assert t210.reason(command_for(fx, how), fx.main) is None


@pytest.mark.parametrize("how", ["other-name", "hash", "dot-pull"])
def test_ac3_one_code_commit_past_the_pass_is_refused_and_named(gate, monkeypatch, how):
    fx = gate(t210.kanban(ready=("T900",)))
    verified = commit_code(fx.wt, "work.txt")
    old = os.path.join(fx.root, "wt-at-verified")
    git(fx.main, "worktree", "add", "-q", "--detach", old, verified)
    commit_code(fx.wt, "later.txt")
    pass_row(fx, old)
    monkeypatch.setattr(merge_gate, "worktree_tasks_dirs", lambda: [os.path.join(old, "tasks")])
    text = t210.reason(command_for(fx, how), fx.main)
    assert refused_for_t900(text)
    assert "feat/t900-x" in text and verified[:8] in text
