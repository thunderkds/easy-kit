#!/usr/bin/env python3
"""T389 — what a merge brings in is the verified code (`tasks/TASK_GUIDE_T389.md`).

T205 made a working-tree pass count only for the task's own branches. The gate still never looked
at the ref being merged: with T900 verified at its branch tip, another ref that carries T900's
commits, past the verified one or short of it, merged.

Every board, guide, trace and git repo here is constructed.

Run with: python3 -m pytest .claude/hooks/tests/test_t389_merged_ref.py -v
"""
import os

import pytest

import test_merge_gate_t210 as t210
import test_t205_verify_row_branch as t205

gate = t210.gate  # the fixture
git, MERGE, PULL, PUSH = t210.git, t210.MERGE, t210.PULL, t210.PUSH
commit_code, pass_row, refused_for_t900 = t205.commit_code, t205.pass_row, t205.refused_for_t900


def verified_task(gate):
    """T900 with two commits on its branch and a pass at the tip: `(fx, first, verified)`."""
    fx = gate(t210.kanban(ready=("T900",)))
    first = commit_code(fx.wt, "first.txt")
    verified = commit_code(fx.wt, "second.txt")
    pass_row(fx, fx.wt)
    return fx, first, verified


def one_past(fx):
    """An unnamed branch one unverified commit past the verified head: its commit."""
    path = os.path.join(fx.root, "wt-sneaky")
    git(fx.main, "worktree", "add", "-q", "-b", "sneaky", path, "feat/t900-x")
    return commit_code(path, "unverified.txt")


def bring(how, ref):
    return {"name": MERGE + " " + ref, "pull": PULL + " . " + ref}[how]


@pytest.mark.parametrize("how", ["name", "hash", "pull"])
def test_ac1_a_ref_one_commit_past_the_pass_is_refused(gate, how):
    fx, _, verified = verified_task(gate)
    past = one_past(fx)
    command = {"name": bring("name", "sneaky"), "hash": bring("name", past),
               "pull": bring("pull", "sneaky")}[how]
    text = t210.reason(command, fx.main)
    assert refused_for_t900(text) and verified[:8] in text


@pytest.mark.parametrize("how", ["name", "pull"])
def test_ac2_an_older_commit_of_the_task_is_refused(gate, how):
    fx, first, verified = verified_task(gate)
    git(fx.main, "branch", "unnamed", first)
    text = t210.reason(bring(how, "unnamed" if how == "pull" else first), fx.main)
    assert refused_for_t900(text) and verified[:8] in text


def test_ac3_the_main_push_of_an_unverified_part_is_refused(gate):
    fx, first, _ = verified_task(gate)
    git(fx.main, "merge", "-q", "--no-ff", "-m", "m", first)  # outside the gate
    assert refused_for_t900(t210.reason(PUSH + " origin main", fx.main))


@pytest.mark.parametrize("how", t205.COMMANDS)
def test_ac4_the_verified_code_still_merges(gate, how):
    fx, _, _ = verified_task(gate)
    assert t210.reason(t205.command_for(fx, how), fx.main) is None


def test_ac5_a_branch_with_none_of_the_tasks_commits_still_merges(gate):
    fx, _, _ = verified_task(gate)
    path = os.path.join(fx.root, "wt-other")
    git(fx.main, "worktree", "add", "-q", "-b", "chore/other", path, "main")
    commit_code(path, "other.txt")
    assert t210.reason(MERGE + " chore/other", fx.main) is None


# --- The default-branch push (AC 3) ------------------------------------------

def merged_outside_the_gate(fx, ref):
    git(fx.main, "merge", "-q", "--no-ff", "-m", "m", ref)


def test_ac3_the_main_push_of_a_side_past_the_pass_is_refused(gate):
    fx, _, verified = verified_task(gate)
    merged_outside_the_gate(fx, one_past(fx))
    text = t210.reason(PUSH + " origin main", fx.main)
    assert refused_for_t900(text) and verified[:8] in text


def test_ac3_a_ref_past_the_pass_pushed_as_main_is_refused(gate):
    fx, _, verified = verified_task(gate)
    one_past(fx)
    text = t210.reason(PUSH + " origin sneaky:main", fx.main)
    assert refused_for_t900(text) and verified[:8] in text


def test_ac5_the_main_push_of_an_unrelated_merge_still_passes(gate):
    fx, _, _ = verified_task(gate)
    path = os.path.join(fx.root, "wt-other")
    git(fx.main, "worktree", "add", "-q", "-b", "chore/other", path, "main")
    commit_code(path, "other.txt")
    merged_outside_the_gate(fx, "chore/other")
    assert t210.reason(PUSH + " origin main", fx.main) is None


# --- The edges (guide, `## Edge Case Checklist`) ------------------------------

def second_task(fx, monkeypatch, verified=True):
    """T901 in `wt-t901`, stacked on T900's verified head, with one commit of its own."""
    path = os.path.join(fx.root, "wt-t901")
    git(fx.main, "worktree", "add", "-q", "-b", "feat/t901-y", path, "feat/t900-x")
    commit_code(path, "stacked.txt")
    if verified:
        cells = fx.hook_pass(where=path, tid="T901")
        t210.write(os.path.join(path, "tasks", "TASK_REVIEW_T901.md"),
                   t210.REVIEW.format(tid="T901", result=cells[0], notes=cells[1]))
    monkeypatch.setattr(t210.merge_gate, "worktree_tasks_dirs",
                        lambda: [os.path.join(fx.wt, "tasks"), os.path.join(path, "tasks")])
    return path


def both_waiting(gate):
    fx = gate(t210.kanban(ready=("T900", "T901")))
    commit_code(fx.wt, "first.txt")
    pass_row(fx, fx.wt)
    return fx


@pytest.mark.parametrize("branch", ["feat/t900-x", "feat/t901-y"])
def test_edge_two_stacked_waiting_tasks_each_merge_their_verified_code(gate, monkeypatch, branch):
    fx = both_waiting(gate)
    second_task(fx, monkeypatch)
    git(fx.main, "branch", "unnamed", branch)
    assert t210.reason(MERGE + " unnamed", fx.main) is None


def test_edge_a_stacked_branch_that_no_pass_covers_is_refused(gate, monkeypatch):
    fx, _, verified = verified_task(gate)
    second_task(fx, monkeypatch, verified=False)  # T901 is not on the board
    text = t210.reason(MERGE + " feat/t901-y", fx.main)
    assert refused_for_t900(text) and verified[:8] in text and "feat/t901-y" in text


def test_edge_main_merged_into_another_branch_is_not_the_tasks_work(gate):
    fx = gate(t210.kanban(ready=("T900",)))
    older = os.path.join(fx.root, "wt-older")
    git(fx.main, "worktree", "add", "-q", "-b", "chore/older", older, "main")
    commit_code(fx.main, "on-main.txt")
    git(fx.wt, "merge", "-q", "-m", "main in", "main")  # the task's history now holds it
    commit_code(fx.wt, "work.txt")
    pass_row(fx, fx.wt)
    assert t210.reason(MERGE + " main", older) is None


def test_edge_an_octopus_merge_judges_every_ref(gate):
    fx = gate(t210.kanban(ready=("T900",)))
    verified = commit_code(fx.wt, "work.txt")
    pass_row(fx, fx.wt, commit=True)  # an octopus merge reads the row on the branch
    fx.reviewed(git(fx.wt, "rev-parse", "HEAD"))
    one_past(fx)
    text = t210.reason(MERGE + " feat/t900-x sneaky", fx.main)
    assert refused_for_t900(text) and verified[:8] in text and "sneaky brings in" in text


def test_edge_the_task_branch_deleted_after_its_merge(gate):
    fx = gate(t210.kanban(ready=("T900",)))
    commit_code(fx.wt, "work.txt")
    pass_row(fx, fx.wt, commit=True)
    fx.reviewed(git(fx.wt, "rev-parse", "HEAD"))
    merged_outside_the_gate(fx, "feat/t900-x")
    t205.drop_task_branch(fx)
    assert t210.reason(PUSH + " origin main", fx.main) is None
    git(fx.main, "branch", "chore/next", "main")
    assert t210.reason(MERGE + " chore/next", fx.main) is None


def test_ac7_a_git_read_that_fails_refuses(gate, monkeypatch):
    fx, _, _ = verified_task(gate)
    git(fx.main, "branch", "chore/other", "main")  # carries nothing: only git can say so
    real = t210.merge_gate._git
    monkeypatch.setattr(t210.merge_gate, "_git", lambda where, *args: (
        None if args[:2] == ("merge-base", "--all") else real(where, *args)))
    text = t210.reason(MERGE + " chore/other", fx.main)
    assert refused_for_t900(text) and "T389" in text


def test_ac7_a_failed_read_of_the_incoming_ref_refuses(gate, monkeypatch):
    fx, _, _ = verified_task(gate)
    one_past(fx)
    real = t210.merge_gate._git
    monkeypatch.setattr(t210.merge_gate, "_git", lambda where, *args: (
        None if args[-1] == "sneaky^{commit}" else real(where, *args)))
    text = t210.reason(PULL + " . sneaky", fx.main)
    assert refused_for_t900(text) and "T389" in text


def test_edge_a_merge_after_another_git_write_is_still_judged(gate):
    fx, _, verified = verified_task(gate)
    one_past(fx)
    text = t210.reason(t210.G + "fetch origin && " + MERGE + " sneaky", fx.main)
    assert refused_for_t900(text) and verified[:8] in text


def test_edge_after_another_git_write_head_is_not_trusted(gate):
    """`sneaky` is checked out, so `HEAD` holds its commits; the command leaves it first."""
    fx, _, verified = verified_task(gate)
    one_past(fx)
    path = os.path.join(fx.root, "wt-sneaky")
    text = t210.reason(t210.G + "checkout main && " + MERGE + " sneaky", path)
    assert refused_for_t900(text) and verified[:8] in text


# Known limits: a command the resolver does not read is judged as before T389. (T341 already
# refuses a merge that is hidden in `bash -c` or names no ref.)
@pytest.mark.parametrize("command", [
    MERGE + " no-such-ref",
    PUSH + " --all origin",
    t210.G + "checkout main && " + MERGE + " feat/unnamed",
    PUSH + " origin --delete old-branch",
    PUSH + " origin feat/unnamed",
    PULL + " origin main",
    "cd . ; " + PULL + " . feat/unnamed",
], ids=["no-such-ref", "push-all", "after-checkout", "push-delete",
        "push-a-branch", "remote-pull", "unknown-directory"])
def test_ac4_what_the_check_cannot_read_is_judged_as_before(gate, command):
    fx, _, _ = verified_task(gate)
    one_past(fx)
    git(fx.main, "branch", "feat/unnamed", "feat/t900-x")
    assert t210.reason(command, fx.main) is None


def test_edge_merge_continue_is_judged_by_merge_head(gate):
    fx, _, verified = verified_task(gate)
    one_past(fx)
    git(fx.main, "merge", "-q", "--no-ff", "--no-commit", "sneaky")  # leaves MERGE_HEAD
    text = t210.reason(MERGE + " --continue", fx.main)
    assert refused_for_t900(text) and verified[:8] in text


def test_ac6_a_task_with_no_pass_keeps_its_own_refusal(gate):
    fx = gate(t210.kanban(ready=("T900",)))
    commit_code(fx.wt, "work.txt")
    text = t210.reason(MERGE + " feat/t900-x", fx.main)
    assert "missing Stage 5 verify evidence: T900" in text and "T389" not in text


def test_edge_a_merge_commit_the_verified_code_holds_is_not_judged_again(gate):
    fx = gate(t210.kanban(ready=("T900",)))
    path = os.path.join(fx.root, "wt-other")
    git(fx.main, "worktree", "add", "-q", "-b", "chore/other", path, "main")
    commit_code(path, "other.txt")
    merged_outside_the_gate(fx, "chore/other")
    git(fx.wt, "merge", "-q", "-m", "main in", "main")  # the task's history now holds that merge
    commit_code(fx.wt, "work.txt")
    pass_row(fx, fx.wt)
    assert t210.reason(PUSH + " origin main", fx.main) is None


def test_edge_the_main_push_of_a_stacked_tasks_verified_code_passes(gate, monkeypatch):
    fx = both_waiting(gate)
    second_task(fx, monkeypatch)
    merged_outside_the_gate(fx, "feat/t901-y")  # its side also carries T900's commits
    assert t210.reason(PUSH + " origin main", fx.main) is None
