#!/usr/bin/env python3
"""T401 — bringing `main` into a task branch is not refused for a parked ticket's old `main` commits.

  AC 1  `git merge main` in a task worktree behind `main` is not a parked refusal.
  AC 2  the same for `git pull . main`.
  AC 3  a ref that carries the parked ticket's own commits is still refused.
  AC 4  a `main` push that carries the parked ticket's own commits is still refused.

Run with: python3 -m pytest .claude/hooks/tests/test_t401_main_into_branch.py -q -p no:cacheprovider
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_merge_gate_t210 import MERGE, PUSH, gate, git  # noqa: E402
from test_merge_gate_t210 import reason as untagged  # noqa: E402
from test_t380_parked_ticket import lane, park, work_on  # noqa: E402

assert gate  # the fixture, imported for pytest


def behind_main(gate_fixture):
    """T901 parked, its branch cut from a `main` commit that the T900 worktree does not hold."""
    fx = gate_fixture(lane("In Progress"))
    git(fx.main, "commit", "-q", "--allow-empty", "-m", "main moves on")
    git(fx.main, "branch", "feat/t901-y", "main")
    park(fx, "T901")
    work_on(fx, "T901")
    return fx


def parked_refusal(text):
    return text is not None and "is parked" in text


def test_ac1_merging_main_into_a_branch_behind_it_is_not_a_parked_refusal(gate):
    fx = behind_main(gate)
    text = untagged(MERGE + " main", fx.wt)
    assert not parked_refusal(text), text


def test_ac2_pulling_main_into_a_branch_behind_it_is_not_a_parked_refusal(gate):
    fx = behind_main(gate)
    text = untagged("git pull . main", fx.wt)
    assert not parked_refusal(text), text


def test_ac3_a_ref_with_the_parked_tickets_own_commit_is_still_refused(gate):
    fx = behind_main(gate)
    text = untagged(MERGE + " feat/t901-y", fx.wt)
    assert parked_refusal(text) and "T901" in text, text


def test_ac4_a_main_push_that_carries_the_parked_work_is_still_refused(gate):
    from test_admin_tag import publish
    fx = behind_main(gate)
    publish(fx)
    git(fx.main, "merge", "-q", "--no-ff", "-m", "slipped in", "feat/t901-y")
    text = untagged(PUSH + " origin main", fx.main)
    assert parked_refusal(text) and "T901" in text, text
