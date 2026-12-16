#!/usr/bin/env python3
"""T421 — rule A refuses an unread push or pull that can still write the default branch or `HEAD`.

Before T421, any non-git segment (`&& echo done`) made the whole command unread
(`_git_actions` returns None) and `merged_ref_blockers` refused nothing, so with T900 waiting
with a pass, `git pull . sneaky && echo done` and `git push origin sneaky:main && echo done`
passed rule A. T341 refuses only an unread `merge`.

Now, with a task waiting with a pass: in an unread command, a `git pull` (it writes `HEAD`) and a
`git push` whose words write the default branch (`_default_push_sources`, whatever the flags) are
refused, and the refusal says to run the git command on its own. Only refusals are added: a push
of tags, a branch delete and a push of another branch are judged as before.

Every board, guide and git repo here is constructed.
Run with: python3 -m pytest .claude/hooks/tests/test_t421_unread_push_pull.py -q -p no:cacheprovider
"""
import os

import pytest

import test_merge_gate_t210 as t210
import test_t389_merged_ref as t389

gate = t210.gate  # the fixture
G, PULL, PUSH = t210.G, t210.PULL, t210.PUSH
ON_ITS_OWN = "run the git command on its own"


def waiting(gate):
    fx, _, verified = t389.verified_task(gate)
    t389.one_past(fx)
    t210.git(fx.main, "branch", "feat/unnamed", "feat/t900-x")
    return fx, verified


@pytest.mark.parametrize("command", [
    PULL + " . sneaky && echo done",
    "echo start; " + PULL + " . sneaky",
    PULL + " origin main && echo done",
    PUSH + " origin sneaky:main && echo done",
    PUSH + " --force origin sneaky:main | tee log.txt; echo done",
    "echo start && " + PUSH + " origin main",
    "echo start && " + PUSH + " origin +sneaky:refs/heads/main",
    "true && " + G + "-C . push origin sneaky:main",
    PUSH + " --tags origin main && echo done",
    PUSH + " origin --delete old-branch sneaky:main && echo done",
], ids=["pull-echo", "echo-pull", "remote-pull-echo", "push-main-echo", "push-force-tee",
        "echo-push-main", "echo-push-full-ref", "echo-push-dash-C", "tags-and-main",
        "delete-and-main"])
def test_an_unread_command_that_can_write_main_or_head_is_refused(gate, command):
    fx, _ = waiting(gate)
    text = t210.reason(command, fx.main) or ""
    assert "T900" in text and ON_ITS_OWN in text, text


@pytest.mark.parametrize("command", [
    PUSH + " --tags origin && echo done",
    PUSH + " origin --delete old-branch && echo done",
    PUSH + " origin feat/unnamed && echo done",
    "echo start && " + PUSH + " origin feat/unnamed:feat/other",
], ids=["push-tags", "push-delete", "push-a-branch", "push-branch-to-branch"])
def test_an_unread_push_that_cannot_write_main_is_judged_as_before(gate, command):
    fx, _ = waiting(gate)
    assert t210.reason(command, fx.main) is None


def test_the_same_pull_on_its_own_is_judged_by_rule_a_as_before(gate):
    """Control: read, the pull of `sneaky` is refused for what it brings in (T389), not as unread."""
    fx, verified = waiting(gate)
    text = t210.reason(PULL + " . sneaky", fx.main) or ""
    assert verified[:8] in text and ON_ITS_OWN not in text, text


def test_with_no_task_waiting_nothing_new_is_refused(gate):
    fx = gate(t210.kanban())
    path = os.path.join(fx.root, "wt-sneaky")
    t210.git(fx.main, "worktree", "add", "-q", "-b", "sneaky", path, "feat/t900-x")
    assert t210.reason(PULL + " . sneaky && echo done", fx.main) is None
    assert t210.reason(PUSH + " origin sneaky:main && echo done", fx.main) is None
