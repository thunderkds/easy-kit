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
