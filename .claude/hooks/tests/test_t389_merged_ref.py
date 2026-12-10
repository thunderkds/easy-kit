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
    PUSH + " --tags origin",
    t210.G + "checkout main && " + MERGE + " feat/unnamed",
    PUSH + " origin --delete old-branch",
    PUSH + " origin feat/unnamed",
    PULL + " origin main",
    "cd . ; " + PULL + " . feat/unnamed",
], ids=["no-such-ref", "push-tags", "after-checkout", "push-delete",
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


# --- Review round 1 (2026-12-10) ----------------------------------------------

def stacked_on_a_lower_branch(gate, lower):
    """T900 verified on top of the branch `lower`, whose own task is not waiting."""
    fx = gate(t210.kanban(ready=("T900",)))
    path = os.path.join(fx.root, "wt-lower")
    git(fx.main, "worktree", "add", "-q", "-b", lower, path, "main")
    commit_code(path, "lower.txt")
    git(fx.wt, "merge", "-q", "--ff-only", lower)
    verified = commit_code(fx.wt, "work.txt")
    pass_row(fx, fx.wt)
    return fx, verified


@pytest.mark.parametrize("lower", ["feat/t777-lower", "chore/lower"])
def test_p1_1_a_lower_branch_is_an_older_part_until_the_verified_code_is_in(gate, lower):
    """Round 2: a branch name is no proof of whose work it is, so the lower branch of a stacked
    task is refused; the task's verified code, which holds it, merges first."""
    fx, verified = stacked_on_a_lower_branch(gate, lower)
    text = t210.reason(MERGE + " " + lower, fx.main)
    assert refused_for_t900(text) and verified[:8] in text
    git(fx.main, "branch", "feat/unnamed", "feat/t900-x")
    assert t210.reason(MERGE + " feat/unnamed", fx.main) is None
    merged_outside_the_gate(fx, lower)
    merged_outside_the_gate(fx, "feat/unnamed")
    assert t210.reason(PUSH + " origin main", fx.main) is None


def test_p1_1_an_older_part_is_not_judged_once_the_verified_code_is_pushed_with_it(gate):
    fx, first, _ = verified_task(gate)
    merged_outside_the_gate(fx, first)
    merged_outside_the_gate(fx, "feat/t900-x")
    assert t210.reason(PUSH + " origin main", fx.main) is None


def test_p1_2_a_pushed_branch_that_merged_main_is_not_the_tasks_work(gate):
    fx = gate(t210.kanban(ready=("T900",)))
    path = os.path.join(fx.root, "wt-b")
    git(fx.main, "worktree", "add", "-q", "-b", "chore/b", path, "main")
    commit_code(path, "b.txt")
    commit_code(fx.main, "on-main.txt")
    git(path, "merge", "-q", "-m", "main in", "main")
    git(fx.wt, "merge", "-q", "--ff-only", "main")  # the task forks from the newer main
    commit_code(fx.wt, "work.txt")
    pass_row(fx, fx.wt)
    assert t210.reason(PUSH + " origin chore/b:main", fx.main) is None


@pytest.mark.parametrize("options", ["-s ours", "-X theirs", "--strategy ours", "--no-edit"])
def test_p2_1_a_pull_option_value_before_the_dot_hides_no_ref(gate, options):
    fx, _, verified = verified_task(gate)
    one_past(fx)
    text = t210.reason(f"{PULL} {options} . sneaky", fx.main)
    assert refused_for_t900(text) and verified[:8] in text


@pytest.mark.parametrize("command", [
    PUSH + " --atomic origin sneaky:main",
    PUSH + " -o ci.skip origin sneaky:refs/heads/main",
    PUSH + " origin HEAD:main",
], ids=["unknown-flag", "option-value", "detached-head"])
def test_p2_2_a_refspec_that_writes_main_is_judged_whatever_the_flags(gate, command):
    fx, _, verified = verified_task(gate)
    one_past(fx)
    path = os.path.join(fx.root, "wt-sneaky")
    git(path, "checkout", "-q", "--detach")
    text = t210.reason(command, path)
    assert refused_for_t900(text) and verified[:8] in text


def test_p2_2_push_all_judges_the_default_branch(gate):
    fx, first, verified = verified_task(gate)
    merged_outside_the_gate(fx, first)
    text = t210.reason(PUSH + " --all origin", fx.main)
    assert refused_for_t900(text) and verified[:8] in text


def test_p2_6_every_merge_commit_of_the_pushed_line_is_judged(gate):
    fx, _, verified = verified_task(gate)
    merged_outside_the_gate(fx, one_past(fx))  # the older of two merge commits
    path = os.path.join(fx.root, "wt-other")
    git(fx.main, "worktree", "add", "-q", "-b", "chore/other", path, "main~1")
    commit_code(path, "other.txt")
    merged_outside_the_gate(fx, "chore/other")
    text = t210.reason(PUSH + " origin main", fx.main)
    assert refused_for_t900(text) and verified[:8] in text


@pytest.mark.parametrize("order", [("chore/other", "sneaky"), ("sneaky", "chore/other")])
def test_p2_6_every_side_of_an_octopus_merge_commit_is_judged(gate, order):
    fx, _, verified = verified_task(gate)
    one_past(fx)
    path = os.path.join(fx.root, "wt-other")
    git(fx.main, "worktree", "add", "-q", "-b", "chore/other", path, "main")
    commit_code(path, "other.txt")
    commit_code(fx.main, "on-main.txt")  # main keeps its own first parent: git drops no head
    git(fx.main, "merge", "-q", "-m", "octopus", *order)
    text = t210.reason(PUSH + " origin main", fx.main)
    assert refused_for_t900(text) and verified[:8] in text


def test_p2_6_every_ref_of_a_local_pull_is_judged(gate):
    fx, _, verified = verified_task(gate)
    one_past(fx)
    git(fx.main, "branch", "chore/other", "main")
    text = t210.reason(PULL + " . chore/other sneaky", fx.main)
    assert refused_for_t900(text) and verified[:8] in text


def test_p2_6_head_does_not_hold_a_push_source(gate):
    """In `wt-sneaky`, `HEAD` is the pushed ref itself: only the default branch may hold its commits."""
    fx, _, verified = verified_task(gate)
    one_past(fx)
    text = t210.reason(PUSH + " origin sneaky:main", os.path.join(fx.root, "wt-sneaky"))
    assert refused_for_t900(text) and verified[:8] in text


def test_ac7_an_error_inside_the_check_refuses(gate, monkeypatch):
    fx, _, _ = verified_task(gate)
    git(fx.main, "branch", "feat/unnamed", "feat/t900-x")

    def broken(*args, **kwargs):
        raise RuntimeError("boom")
    monkeypatch.setattr(t210.merge_gate, "_carries_unverified", broken)
    text = t210.reason(PULL + " . feat/unnamed", fx.main)
    assert refused_for_t900(text) and "the merged-ref check failed (RuntimeError: boom)" in text


def test_edge_a_side_cut_from_a_commit_the_first_parent_holds_is_not_the_tasks_work(gate):
    """`chore/c` is cut from a side commit that an older merge put on main, and the task forked
    after that merge: the shared commit is in the merge's first parent, not on main's own line."""
    fx = gate(t210.kanban(ready=("T900",)))
    path = os.path.join(fx.root, "wt-x")
    git(fx.main, "worktree", "add", "-q", "-b", "chore/x", path, "main")
    commit_code(path, "x.txt")
    merged_outside_the_gate(fx, "chore/x")
    git(fx.wt, "merge", "-q", "--ff-only", "main")
    commit_code(fx.wt, "work.txt")
    pass_row(fx, fx.wt)
    git(path, "checkout", "-q", "-b", "chore/c")
    commit_code(path, "c.txt")
    merged_outside_the_gate(fx, "chore/c")
    assert t210.reason(PUSH + " origin main", fx.main) is None


# --- Review round 2 (2026-12-10) ----------------------------------------------

@pytest.mark.parametrize("name", ["feat/t999-x", "x-t012"])
@pytest.mark.parametrize("how", ["merge", "pull", "push"])
def test_r2_a_branch_named_after_another_task_lifts_nothing(gate, name, how):
    fx, first, verified = verified_task(gate)
    one_past(fx)
    git(fx.main, "branch", name, "feat/t900-x")
    git(fx.main, "branch", name + "-old", first)
    command = {"merge": MERGE + " sneaky", "pull": PULL + " . sneaky",
               "push": PUSH + " origin sneaky:main"}[how]
    text = t210.reason(command, fx.main)
    assert refused_for_t900(text) and verified[:8] in text
    assert refused_for_t900(t210.reason(MERGE + " " + first, fx.main))


@pytest.mark.parametrize("command", [
    PUSH + " --atomic origin main",
    PUSH + " --follow-tags origin main",
    PUSH + " -o ci.skip origin main",
    PUSH + " --force-with-lease=main:abc origin main",
    PUSH + " --prune origin HEAD",
    PUSH + " --tags",
    PUSH + " --mirror origin",
    PUSH + " origin +main",
    PUSH + " --atomic origin",
], ids=["atomic", "follow-tags", "option-value", "lease", "head", "no-refspec", "mirror", "plus",
        "remote-only"])
def test_r2_a_push_of_main_is_judged_whatever_the_flags(gate, command):
    fx, first, verified = verified_task(gate)
    merged_outside_the_gate(fx, first)
    text = t210.reason(command, fx.main)
    assert refused_for_t900(text) and verified[:8] in text


def test_r2_a_plus_refspec_is_read(gate):
    fx, _, verified = verified_task(gate)
    one_past(fx)
    text = t210.reason(PUSH + " --atomic origin +sneaky:main", fx.main)
    assert refused_for_t900(text) and verified[:8] in text


def test_r2_every_waiting_task_is_judged(gate, monkeypatch):
    fx = both_waiting(gate)
    path = second_task(fx, monkeypatch)
    verified = git(path, "rev-parse", "HEAD")
    merged_outside_the_gate(fx, "feat/t900-x")  # T900, judged first, now carries nothing
    past = os.path.join(fx.root, "wt-past-t901")
    git(fx.main, "worktree", "add", "-q", "-b", "unnamed", past, "feat/t901-y")
    commit_code(past, "past-t901.txt")
    text = t210.reason(MERGE + " unnamed", fx.main)
    assert "T901: unnamed brings in commits of the task" in text and verified[:8] in text


@pytest.mark.parametrize("failing", ["none", "status"])
def test_r2_a_failed_history_read_of_a_push_refuses(gate, monkeypatch, failing):
    fx, _, _ = verified_task(gate)
    real = t210.merge_gate._git

    def broken(where, *args):
        done = real(where, *args)
        if args[:2] == ("rev-list", "--topo-order"):
            if failing == "none":
                return None
            done.returncode = 128
        return done
    monkeypatch.setattr(t210.merge_gate, "_git", broken)
    text = t210.reason(PUSH + " origin main", fx.main)
    assert refused_for_t900(text) and "cannot read `git rev-list`" in text


def test_r2_a_merge_base_that_ends_in_an_error_refuses(gate, monkeypatch):
    fx, _, _ = verified_task(gate)
    git(fx.main, "branch", "chore/other", "main")
    real = t210.merge_gate._git

    def broken(where, *args):
        done = real(where, *args)
        if args[:2] == ("merge-base", "--all"):
            done.returncode = 128
        return done
    monkeypatch.setattr(t210.merge_gate, "_git", broken)
    text = t210.reason(MERGE + " chore/other", fx.main)
    assert refused_for_t900(text) and "cannot read `git merge-base`" in text


def test_r2_the_check_reads_git_offline(gate, monkeypatch):
    fx, _, _ = verified_task(gate)
    git(fx.main, "branch", "chore/other", "main")
    seen, real = [], t210.merge_gate._carries_unverified

    def spy(*args, **kwargs):
        seen.append(t210.merge_gate.OFFLINE)
        return real(*args, **kwargs)
    monkeypatch.setattr(t210.merge_gate, "_carries_unverified", spy)
    assert t210.reason(MERGE + " chore/other", fx.main) is None
    assert seen == [True] and t210.merge_gate.OFFLINE is False


def test_r2_only_the_first_parent_line_of_the_pushed_ref_is_judged(gate):
    """A merge commit inside a merged side is that side's own history, not a merge into main: the
    verified code of T900, itself holding a merge of an older part, still pushes."""
    fx = gate(t210.kanban(ready=("T900",)))
    first = commit_code(fx.wt, "first.txt")
    path = os.path.join(fx.root, "wt-part")
    git(fx.main, "worktree", "add", "-q", "-b", "chore/part", path, first)
    commit_code(fx.wt, "second.txt")
    commit_code(path, "part.txt")
    git(fx.wt, "merge", "-q", "-m", "part in", "chore/part")
    pass_row(fx, fx.wt)
    commit_code(fx.main, "on-main.txt")
    merged_outside_the_gate(fx, "feat/t900-x")
    assert t210.reason(PUSH + " origin main", fx.main) is None


def test_r2_a_push_of_many_clean_merges_costs_no_git_call_for_each(gate, monkeypatch):
    fx, _, _ = verified_task(gate)
    for number in range(6):
        path = os.path.join(fx.root, f"wt-c{number}")
        git(fx.main, "worktree", "add", "-q", "-b", f"chore/c{number}", path, "main")
        commit_code(path, f"c{number}.txt")
        merged_outside_the_gate(fx, f"chore/c{number}")
    calls, real = [], t210.merge_gate._git
    monkeypatch.setattr(t210.merge_gate, "_git", lambda where, *args: (
        calls.append(args[:2]), real(where, *args))[1])
    assert t210.reason(PUSH + " origin main", fx.main) is None
    # One for the pushed ref, never one for each of the six merge commits.
    assert calls.count(("merge-base", "--all")) == 1, calls


@pytest.mark.parametrize("flag", ["--all", "--mirror"])
def test_r2_a_push_of_every_branch_from_another_checkout_judges_main(gate, flag):
    fx, first, verified = verified_task(gate)
    merged_outside_the_gate(fx, first)
    text = t210.reason(f"{PUSH} {flag} origin", fx.wt)  # `feat/t900-x` is checked out here
    assert refused_for_t900(text) and verified[:8] in text


# --- Review round 3 (2026-12-10) ----------------------------------------------

@pytest.mark.parametrize("source", ["sneaky", "main^2", "hash"])
def test_r3_a_merged_part_pushed_under_another_name_is_judged(gate, source):
    fx, _, verified = verified_task(gate)
    past = one_past(fx)
    merged_outside_the_gate(fx, "sneaky")
    source = past if source == "hash" else source
    text = t210.reason(f"{PUSH} origin {source}:main", fx.main)
    assert refused_for_t900(text) and verified[:8] in text


def test_r3_an_older_part_pushed_under_another_name_is_judged(gate):
    fx, first, verified = verified_task(gate)
    git(fx.main, "branch", "older", first)
    merged_outside_the_gate(fx, "older")
    text = t210.reason(PUSH + " origin older:main", fx.main)
    assert refused_for_t900(text) and verified[:8] in text


def test_r3_a_side_that_merged_an_older_part_is_not_cleared_unread(gate):
    """`chore/s` merged T900's first commit into its own work, and main merged `chore/s`. The side
    enters T900's history at the base and at that first commit; main's first parent only at the
    base. Judged: the side carries an older part of T900."""
    fx, first, verified = verified_task(gate)
    path = os.path.join(fx.root, "wt-s")
    git(fx.main, "worktree", "add", "-q", "-b", "chore/s", path, "main")
    commit_code(path, "s.txt")
    git(path, "merge", "-q", "-m", "older part in", first)
    commit_code(fx.main, "on-main.txt")
    merged_outside_the_gate(fx, "chore/s")
    text = t210.reason(PUSH + " origin main", fx.main)
    assert refused_for_t900(text) and verified[:8] in text


@pytest.mark.parametrize("word", ["+sneaky", "sneaky:tmp"])
def test_r3_a_local_pull_refspec_is_read(gate, word):
    fx, _, verified = verified_task(gate)
    one_past(fx)
    text = t210.reason(f"{PULL} . {word}", fx.main)
    assert refused_for_t900(text) and verified[:8] in text


def test_r3_the_sides_of_every_waiting_task_are_judged(gate, monkeypatch):
    """T900 waits with nothing merged; T901, another waiting task, has a part past its pass on main."""
    fx = both_waiting(gate)
    path = os.path.join(fx.root, "wt-t901")
    git(fx.main, "worktree", "add", "-q", "-b", "feat/t901-y", path, "main")
    commit_code(path, "t901.txt")
    cells = fx.hook_pass(where=path, tid="T901")
    t210.write(os.path.join(path, "tasks", "TASK_REVIEW_T901.md"),
               t210.REVIEW.format(tid="T901", result=cells[0], notes=cells[1]))
    monkeypatch.setattr(t210.merge_gate, "worktree_tasks_dirs",
                        lambda: [os.path.join(fx.wt, "tasks"), os.path.join(path, "tasks")])
    verified = git(path, "rev-parse", "HEAD")
    past = os.path.join(fx.root, "wt-past")
    git(fx.main, "worktree", "add", "-q", "-b", "chore/past", past, "feat/t901-y")
    commit_code(past, "past.txt")
    commit_code(fx.main, "on-main.txt")
    merged_outside_the_gate(fx, "chore/past")
    text = t210.reason(PUSH + " origin main", fx.main)
    assert "T901: " in text and verified[:8] in text


def test_r3_head_pushed_from_a_task_branch_does_not_judge_main(gate):
    fx, first, _ = verified_task(gate)
    pass_row(fx, fx.wt, commit=True)
    fx.reviewed(git(fx.wt, "rev-parse", "HEAD"))
    merged_outside_the_gate(fx, first)  # main now holds an older part
    assert t210.reason(PUSH + " origin HEAD", fx.wt) is None


# --- Review round 4 (2026-12-10) ----------------------------------------------

def verified_code_merged(gate):
    """T900 verified, and its verified code merged into main by a merge commit (outside the gate)."""
    fx, _, verified = verified_task(gate)
    commit_code(fx.main, "on-main.txt")
    merged_outside_the_gate(fx, "feat/t900-x")
    return fx, verified


def test_r4_main_pushed_under_a_second_name_is_main(gate):
    fx, _ = verified_code_merged(gate)
    git(fx.main, "branch", "pushme", "main")
    assert t210.reason(PUSH + " origin pushme:main", fx.main) is None


def test_r4_main_pushed_from_another_checkout_is_main(gate):
    fx, _ = verified_code_merged(gate)
    assert t210.reason(PUSH + " origin main:main", fx.wt) is None


def test_r4_the_whole_first_parent_line_holds_a_pushed_branch(gate):
    """The task forked from an older main commit; `chore/b` is cut from main two commits later."""
    fx, _, _ = verified_task(gate)
    commit_code(fx.main, "m2.txt")
    commit_code(fx.main, "m3.txt")
    path = os.path.join(fx.root, "wt-b")
    git(fx.main, "worktree", "add", "-q", "-b", "chore/b", path, "main")
    commit_code(path, "b.txt")
    assert t210.reason(PUSH + " origin chore/b:main", fx.main) is None


def test_r4_limit_main_fast_forwarded_past_the_tasks_fork_point(gate):
    """Stated limit: the task forked from main commit m1; a branch merged main and main was then
    fast-forwarded to it, so m1 is only a second parent on main's first-parent line. The push is
    refused (main's gate allows it); the remedy in the text, merge the verified code first, clears it."""
    fx = gate(t210.kanban(ready=("T900",)))
    commit_code(fx.main, "m1.txt")
    git(fx.wt, "merge", "-q", "--ff-only", "main")
    verified = commit_code(fx.wt, "work.txt")
    pass_row(fx, fx.wt)
    path = os.path.join(fx.root, "wt-b")
    git(fx.main, "worktree", "add", "-q", "-b", "chore/b", path, "main~1")
    commit_code(path, "b.txt")
    git(path, "merge", "-q", "-m", "main in", "main")
    git(fx.main, "merge", "-q", "--ff-only", "chore/b")  # outside the gate
    text = t210.reason(PUSH + " origin main", fx.main)
    assert refused_for_t900(text) and verified[:8] in text
    merged_outside_the_gate(fx, "feat/t900-x")
    assert t210.reason(PUSH + " origin main", fx.main) is None


# --- Review round 5 (2026-12-10) ----------------------------------------------

@pytest.mark.parametrize("closed_out", [True, False])
def test_r5_the_cover_reads_the_passes_own_close_out_rule(gate, monkeypatch, closed_out):
    """A hook pass may cover a later commit that moved the board row (T410); the user's own
    `/verify` pass may not (`closed_out=False`). The cover hands each pass's own rule to `same_code`."""
    fx, _, verified = verified_task(gate)
    past = one_past(fx)
    seen = []
    monkeypatch.setattr(t210.merge_gate, "same_code", lambda *args, **kwargs: (
        seen.append(kwargs.get("closed_out")), True)[1])
    found = t210.merge_gate._carries_unverified(
        fx.main, past, [], {"T900": (verified, "tasks/TASK_REVIEW_T900.md", closed_out)})
    assert found == [] and seen == [closed_out]


def test_r5_head_holds_what_the_task_branch_already_has(gate):
    """From the task's own worktree an older commit of the task is already in `HEAD`."""
    fx, first, _ = verified_task(gate)
    git(fx.main, "branch", "older", first)
    assert t210.reason(MERGE + " older", fx.wt) is None
    assert t210.reason(PULL + " . older", fx.wt) is None


def older_part_on_main(gate):
    fx, first, _ = verified_task(gate)
    pass_row(fx, fx.wt, commit=True)
    fx.reviewed(git(fx.wt, "rev-parse", "HEAD"))
    merged_outside_the_gate(fx, first)  # a push of main would now be refused
    return fx


@pytest.mark.parametrize("command", [PUSH + " origin", PUSH, PUSH + " --atomic origin"])
def test_r5_a_push_with_no_refspec_judges_main_only_from_main(gate, command):
    fx = older_part_on_main(gate)
    assert t210.reason(command, fx.wt) is None  # pushes `feat/t900-x`, not main
    assert refused_for_t900(t210.reason(command, fx.main))


def test_r5_a_push_that_names_another_branch_from_main_does_not_judge_main(gate):
    fx = older_part_on_main(gate)
    git(fx.main, "branch", "chore/other", "main~1")
    assert t210.reason(PUSH + " origin chore/other", fx.main) is None
