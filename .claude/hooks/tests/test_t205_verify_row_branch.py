#!/usr/bin/env python3
"""T205 — a verify pass counts only for the task's own code (`tasks/TASK_GUIDE_T205.md`).

When a command's refs do not name the task, the merge gate reads the task's `verify` row from the
working trees. Before T205 a genuine pass in an unrelated worktree cleared the task, because the
run record was checked only against the head of whichever checkout held the row.

Every board, guide, trace and git repo here is constructed.

Run with: python3 -m pytest .claude/hooks/tests/test_t205_verify_row_branch.py -v
"""
import os
import subprocess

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


# --- The branch rules (Debate, `## Questions Log`) ---------------------------

def descendant(fx, branch):
    """A worktree on a new `branch` one commit past `feat/t900-x`, with a genuine pass there."""
    path = os.path.join(fx.root, "wt-next")
    git(fx.main, "worktree", "add", "-q", "-b", branch, path, "feat/t900-x")
    commit_code(path, "fix.txt")
    pass_row(fx, path)
    merge_gate_dirs = [os.path.join(path, "tasks")]
    return path, merge_gate_dirs


def board(fx, row_note):
    text = open(fx.kanban, encoding="utf-8").read()
    write(fx.kanban, text.replace("| C1 | Risk: Low | P1\n", f"| C1 | Risk: Low | P1 | {row_note}\n"))


@pytest.mark.parametrize("row_note", ["Started 2026-11-27: branch `feat/t900-x`", "no start note"])
def test_a_pass_on_a_newer_branch_does_not_cover_the_older_task_branch(gate, monkeypatch, row_note):
    fx = gate(t210.kanban(ready=("T900",)))
    board(fx, row_note)
    commit_code(fx.wt, "work.txt")
    _, dirs = descendant(fx, "feat/t900-next")
    monkeypatch.setattr(merge_gate, "worktree_tasks_dirs", lambda: dirs)
    text = t210.reason(command_for(fx, "hash"), fx.main)
    assert refused_for_t900(text) and "feat/t900-x is at" in text


def test_the_row_branch_covers_itself_with_an_older_stale_branch_left(gate):
    fx = gate(t210.kanban(ready=("T900",)))
    board(fx, "Started 2026-11-27: worktree `../wt-t900` (`feat/t900-x`)")
    git(fx.main, "branch", "old/t900-first", "main")
    commit_code(fx.wt, "work.txt")
    pass_row(fx, fx.wt)
    assert t210.reason(command_for(fx, "hash"), fx.main) is None


def test_without_a_row_branch_a_stale_branch_that_differs_is_refused(gate):
    fx = gate(t210.kanban(ready=("T900",)))
    git(fx.main, "branch", "old/t900-first", "main")
    commit_code(fx.wt, "work.txt")
    pass_row(fx, fx.wt)
    text = t210.reason(command_for(fx, "hash"), fx.main)
    assert refused_for_t900(text) and "old/t900-first is at" in text


def drop_task_branch(fx):
    git(fx.main, "worktree", "remove", "--force", fx.wt)
    git(fx.main, "branch", "-q", "-D", "feat/t900-x")


@pytest.mark.parametrize("row_note", ["no start note", "Started 2026-11-27: branch `feat/t900-x`"])
def test_no_known_branch_the_main_checkout_row_still_counts(gate, row_note):
    fx = gate(t210.kanban(ready=("T900",)))
    board(fx, row_note)
    drop_task_branch(fx)
    commit_code(fx.main, "done-on-main.txt")
    pass_row(fx, fx.main)
    assert t210.reason(PUSH + " origin main", fx.main) is None


def test_no_known_branch_a_worktree_row_does_not_count(gate, monkeypatch):
    fx = gate(t210.kanban(ready=("T900",)))
    drop_task_branch(fx)
    add_decoy(fx, monkeypatch)
    text = t210.reason(PUSH + " origin main", fx.main)
    assert refused_for_t900(text) and "no branch of the task is known" in text


def test_ac3_a_minimal_track_line_is_bound_too(gate, monkeypatch):
    fx = gate(t210.kanban(ready=("T900",)))
    commit_code(fx.wt, "work.txt")
    decoy = os.path.join(fx.root, "wt-decoy")
    git(fx.main, "worktree", "add", "-q", "-b", "decoy", decoy, "main")
    sha = commit_code(decoy, "decoy.txt")
    t210.verify_record.write_record(merge_gate.ROOT, "T900", sha, "pass", "s-2", "log.txt")
    line = t210.verify_record.record_line(sha, "pass", "s-2", "log.txt")
    write(os.path.join(decoy, "tasks", "MINIMAL_LOG.md"),
          f"# MINIMAL_LOG\n\n## T900 — fixture\n\n**Checked:** tests pass\n- {line}\n")
    monkeypatch.setattr(merge_gate, "worktree_tasks_dirs", lambda: [os.path.join(decoy, "tasks")])
    assert merge_gate.has_filled_verify_row("T900", [os.path.join(decoy, "tasks")])  # unbound read
    assert not merge_gate.has_filled_verify_row("T900")


@pytest.mark.parametrize("answer", [None, subprocess.CompletedProcess([], 128, "", "bad")],
                         ids=["no-answer", "git-error"])
def test_branches_that_cannot_be_listed_refuse(gate, monkeypatch, answer):
    fx = gate(t210.kanban(ready=("T900",)))
    pass_row(fx, fx.wt)
    assert merge_gate.has_filled_verify_row("T900")
    real = merge_gate._git
    monkeypatch.setattr(merge_gate, "_git",
                        lambda where, *a: answer if a[0] == "for-each-ref" else real(where, *a))
    refused = []
    assert not merge_gate.has_filled_verify_row("T900", refused=refused)
    assert refused == ["the local branches cannot be read"]


# --- Each rule has a test that fails without it (Stage 4 review) -------------

USER_SID = "11111111-2222-3333-4444-555555555555"


@pytest.mark.parametrize("track", ["extended", "minimal"])
def test_ac3_the_users_verify_line_is_bound_too(gate, monkeypatch, track):
    fx = gate(t210.kanban(ready=("T900",)))
    commit_code(fx.wt, "work.txt")
    decoy = os.path.join(fx.root, "wt-decoy")
    git(fx.main, "worktree", "add", "-q", "-b", "decoy", decoy, "main")
    sha = commit_code(decoy, "decoy.txt")
    notes = f"/verify by the user, session {USER_SID}, commit {sha}"
    if track == "extended":
        write(os.path.join(decoy, "tasks", "TASK_REVIEW_T900.md"),
              REVIEW.format(tid="T900", result="\u2611 pass", notes=notes))
    else:
        write(os.path.join(decoy, "tasks", "MINIMAL_LOG.md"),
              f"# MINIMAL_LOG\n\n## T900 \u2014 fixture\n\n**Checked:** tests pass\n"
              f"- verify: \u2611 pass \u2014 {notes}\n")
    dirs = [os.path.join(decoy, "tasks")]
    monkeypatch.setattr(merge_gate, "worktree_tasks_dirs", lambda: dirs)
    monkeypatch.setattr(merge_gate, "user_line_confirmed", lambda *a, **k: True)  # proof is T308's
    assert merge_gate.has_filled_verify_row("T900", dirs)  # unbound read: the line is well formed
    assert not merge_gate.has_filled_verify_row("T900")


def test_a_row_branch_without_the_task_id_must_be_the_verified_code(gate, monkeypatch):
    fx = gate(t210.kanban(ready=("T900",)))
    board(fx, "Started 2026-11-27: branch `feat/unnamed`")
    drop_task_branch(fx)
    work = os.path.join(fx.root, "wt-unnamed")
    git(fx.main, "worktree", "add", "-q", "-b", "feat/unnamed", work, "main")
    commit_code(work, "work.txt")
    add_decoy(fx, monkeypatch)
    refused = []
    assert not merge_gate.has_filled_verify_row("T900", refused=refused)
    assert any("feat/unnamed is at" in doubt for doubt in refused), refused


def test_a_gone_row_branch_leaves_only_the_main_checkout_row(gate):
    fx = gate(t210.kanban(ready=("T900",)))
    board(fx, "Started 2026-11-27: branch `feat/t900-gone`")
    commit_code(fx.wt, "work.txt")
    pass_row(fx, fx.wt)  # the head of `feat/t900-x`, which the row does not name
    refused = []
    assert not merge_gate.has_filled_verify_row("T900", refused=refused)
    assert any("feat/t900-gone does not exist" in doubt for doubt in refused), refused


def test_an_error_while_checking_the_branches_refuses(gate, monkeypatch):
    fx = gate(t210.kanban(ready=("T900",)))
    pass_row(fx, fx.wt)
    assert merge_gate.has_filled_verify_row("T900")

    def broken(*_args):
        raise RuntimeError("boom")

    monkeypatch.setattr(merge_gate.auto_mode, "names_task", broken)
    refused = []
    assert not merge_gate.has_filled_verify_row("T900", refused=refused)
    assert refused == ["the task's branches cannot be checked (RuntimeError)"]


def test_ac4_an_uncommitted_row_refused_for_a_branch_names_it(gate):
    fx = gate(t210.kanban(ready=("T900",)))
    old = os.path.join(fx.root, "wt-old")
    git(fx.main, "worktree", "add", "-q", "-b", "old/t900-first", old, "main")
    commit_code(old, "first-try.txt")
    verified = commit_code(fx.wt, "work.txt")
    pass_row(fx, fx.wt)  # not committed
    text = t210.reason(MERGE + " feat/t900-x", fx.main)
    assert refused_for_t900(text)
    assert "old/t900-first is at" in text and verified[:8] in text


# --- Another task branch may be older, never diverged (review round 2) -------

def diverged_second(fx):
    path = os.path.join(fx.root, "wt-second")
    git(fx.main, "worktree", "add", "-q", "-b", "fix/t900-second", path, "main")
    return commit_code(path, "unverified.txt")


def test_a_row_branch_does_not_cover_a_diverged_second_branch(gate):
    fx = gate(t210.kanban(ready=("T900",)))
    board(fx, "Started 2026-11-27: branch `feat/t900-x`")
    commit_code(fx.wt, "work.txt")
    unverified = diverged_second(fx)
    pass_row(fx, fx.wt)
    text = t210.reason(MERGE + " " + unverified, fx.main)
    assert refused_for_t900(text) and "fix/t900-second is at" in text


def test_a_gone_row_branch_does_not_cover_a_diverged_second_branch(gate):
    fx = gate(t210.kanban(ready=("T900",)))
    board(fx, "Started 2026-11-27: branch `feat/t900-gone`")
    drop_task_branch(fx)
    unverified = diverged_second(fx)
    commit_code(fx.main, "done-on-main.txt")
    pass_row(fx, fx.main)
    text = t210.reason(MERGE + " " + unverified, fx.main)
    assert refused_for_t900(text) and "fix/t900-second is at" in text


def test_a_replace_ref_does_not_make_a_diverged_branch_older(gate):
    fx = gate(t210.kanban(ready=("T900",)))
    board(fx, "Started 2026-11-27: branch `feat/t900-x`")
    verified = commit_code(fx.wt, "work.txt")
    unverified = diverged_second(fx)
    pass_row(fx, fx.wt)
    git(fx.main, "replace", "--graft", verified, unverified)
    assert not merge_gate.has_filled_verify_row("T900")


def test_a_commit_git_cannot_compare_is_not_older(gate):
    fx = gate(t210.kanban(ready=("T900",)))
    head = commit_code(fx.wt, "work.txt")
    assert merge_gate._is_older(fx.main, "0" * 40, head) is False
