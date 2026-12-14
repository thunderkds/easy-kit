#!/usr/bin/env python3
"""T422 — the merge gate judges a merge on its own ticket, and lets a ticket merge the default branch
into its own branch (`tasks/TASK_GUIDE_T422.md`; T415 items 2, 3, 5).

  AC 1  under an `[admin]` binding of T900, another ticket's row (T901) does not refuse the merge,
        unless the merged ref may carry T901's commits
  AC 2  T900's own checks all stay
  AC 4  `git merge main` in T900's own worktree, by a session that worked on T900: allowed
  AC 5  what stays refused around it
  AC 6  a merged task branch that holds leftover conflict markers is refused
  AC 7  (T415 AC 2) the gate finds a worktree ticket's record from the main checkout: `test_t410_*`

Every board, guide, transcript and git repo here is constructed. Run with:
    python3 -m pytest .claude/hooks/tests/test_t422_gate_scope.py -q -p no:cacheprovider
"""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_merge_gate_t210 import MERGE, PULL, PUSH, gate, git, kanban, merge_gate, write  # noqa: E402
from test_admin_tag import auto_verified, human, reason, transcript, wrote  # noqa: E402

assert gate  # the fixture, imported for pytest

A, A_BRANCH = "T900", "feat/t900-x"
B, B_BRANCH = "T901", "feat/t901-y"
NO_PASS = f"{A} has no passed auto verify committed on {A_BRANCH}"
B_IN_PROGRESS = f"Tasks still In Progress: {B}"
MARKERS = "leftover conflict marker"
# Spelled in parts so no line of this file is itself a conflict marker.
OURS, SEP, THEIRS = "<" * 7 + " HEAD", "=" * 7, ">" * 7 + " main"


def board(in_progress=(), ready=(), done=()):
    """The fixture board, with T901's row naming its branch (as the Supervisor writes at Stage 3)."""
    return kanban(in_progress, ready, done).replace(
        f"fixture {B} | agent | C1 | Risk: Low | P1",
        f"fixture {B} | agent | C1 | Risk: Low | P1 | Started 2026-12-14: branch `{B_BRANCH}`")


def other_ticket(fx, base="main"):
    """T901's own worktree on `feat/t901-y`, cut from `base`, with one commit of its own."""
    path = os.path.join(fx.root, "wt-t901")
    git(fx.main, "worktree", "add", "-q", "-b", B_BRANCH, path, base)
    write(os.path.join(path, "b.txt"), "T901 work\n")
    git(path, "add", "-A")
    git(path, "commit", "-qm", "T901: work")
    return path


def session(tmp_path, fx, request, worked=(A, B), b_path=None):
    """This session: the request, then its own edits on each ticket in `worked`."""
    entries = [human(request, -900)]
    if A in worked:
        entries.append(wrote(os.path.join(fx.wt, "tasks", f"TASK_REVIEW_{A}.md"), -600))
    if B in worked:
        entries.append(wrote(os.path.join(b_path or fx.wt, "tasks", f"TASK_REVIEW_{B}.md"), -500))
    return transcript(tmp_path, entries)


def merge_a(fx, tmp_path, request=f"[admin] merge {A}", **kw):
    return reason(MERGE + " " + A_BRANCH, fx.main, session(tmp_path, fx, request, **kw))


# ── AC 1 — another ticket's row does not refuse the merge of A ──────────────────────────────────
@pytest.mark.parametrize("request_text", [f"[admin] merge {A}", f"merge {A} [admin]"])
def test_ac1_another_tickets_in_progress_row_does_not_refuse_the_bound_merge(gate, tmp_path,
                                                                            request_text):
    fx = gate(board(in_progress=(B,), ready=(A,)))
    b_path = other_ticket(fx)
    auto_verified(fx)
    assert merge_a(fx, tmp_path, request_text, b_path=b_path) is None


def test_ac1_another_tickets_unverified_ready_row_does_not_refuse_the_bound_merge(gate, tmp_path):
    fx = gate(board(ready=(A, B)))
    b_path = other_ticket(fx)
    write(os.path.join(fx.tasks, f"TASK_REVIEW_{B}.md"),
          f"# TASK_REVIEW - {B}\n\n## Evidence\n\n| Check | Result | Notes |\n|---|---|---|\n"
          "| verify | ☑ fail | the run failed |\n")
    auto_verified(fx)
    assert merge_a(fx, tmp_path, b_path=b_path) is None


def test_ac1_control_untagged_the_session_rule_of_t250_stays(gate, tmp_path):
    """Untagged, a ticket this session worked on still blocks (T250; 3-B is on the cut list)."""
    fx = gate(board(in_progress=(B,), ready=(A,)))
    b_path = other_ticket(fx)
    auto_verified(fx)
    assert B_IN_PROGRESS in (merge_a(fx, tmp_path, f"merge {A}", b_path=b_path) or "")


def test_ac1_a_branch_cut_from_the_other_ticket_still_refuses(gate, tmp_path):
    fx = gate(board(in_progress=(B,), ready=(A,)))
    b_path = other_ticket(fx)
    git(fx.wt, "merge", "-q", "--no-edit", B_BRANCH)  # A's branch now carries B's commit
    auto_verified(fx)
    assert B_IN_PROGRESS in (merge_a(fx, tmp_path, b_path=b_path) or "")


def test_ac1_a_ticket_with_no_known_branch_still_refuses(gate, tmp_path):
    """No row branch and no worktree for T901: on that doubt it keeps blocking."""
    fx = gate(kanban(in_progress=(B,), ready=(A,)))
    auto_verified(fx)
    assert B_IN_PROGRESS in (merge_a(fx, tmp_path, worked=(A,)) or "")


# ── AC 2 — A's own checks all stay ─────────────────────────────────────────────────────────────
def test_ac2_a_in_progress_still_refuses(gate, tmp_path):
    fx = gate(board(in_progress=(A, B)))
    b_path = other_ticket(fx)
    auto_verified(fx)
    text = merge_a(fx, tmp_path, b_path=b_path) or ""
    assert f"Tasks still In Progress: {A}" in text, text


def test_ac2_a_without_a_pass_still_refuses(gate, tmp_path):
    fx = gate(board(in_progress=(B,), ready=(A,)))
    b_path = other_ticket(fx)
    assert NO_PASS in (merge_a(fx, tmp_path, b_path=b_path) or "")


def test_ac2_a_without_a_reviewer_record_still_refuses(gate, tmp_path):
    fx = gate(board(in_progress=(B,), ready=(A,)))
    b_path = other_ticket(fx)
    auto_verified(fx, reviewed=False)
    text = merge_a(fx, tmp_path, b_path=b_path) or ""
    assert "reviewer record" in text, text


def test_ac2_more_code_after_the_pass_still_refuses(gate, tmp_path):
    fx = gate(board(in_progress=(B,), ready=(A,)))
    b_path = other_ticket(fx)
    auto_verified(fx)
    write(os.path.join(fx.wt, "late.py"), "x = 1\n")
    git(fx.wt, "add", "-A")
    git(fx.wt, "commit", "-qm", "T900: late code")
    assert merge_a(fx, tmp_path, b_path=b_path) is not None


# ── AC 4 — `git merge main` into the session's own ticket branch ────────────────────────────────
def main_moved(fx):
    """A commit on `main` that the ticket branch does not hold yet."""
    write(os.path.join(fx.main, "m.txt"), "main moved\n")
    git(fx.main, "add", "m.txt")
    git(fx.main, "commit", "-qm", "main: moved")


UPDATES = [MERGE + " main", MERGE + " --no-edit main", MERGE + " --no-ff main", MERGE + " --ff-only main"]


@pytest.mark.parametrize("command", UPDATES)
@pytest.mark.parametrize("request_text", [f"go on with {A}", f"go on with {A} [admin]", "run the board [admin]"])
def test_ac4_the_default_branch_merges_into_the_own_ticket_branch(gate, tmp_path, command, request_text):
    fx = gate(board(in_progress=(A,)))
    main_moved(fx)
    assert reason(command, fx.wt, session(tmp_path, fx, request_text, worked=(A,))) is None


def test_ac4_from_the_main_checkout_with_the_ticket_branch_checked_out(gate, tmp_path):
    fx = gate(board(in_progress=(A,)))
    git(fx.wt, "checkout", "-q", "--detach")
    git(fx.main, "checkout", "-q", "-b", "scratch")
    git(fx.main, "checkout", "-q", A_BRANCH)
    git(fx.main, "branch", "-q", "-f", "main", "scratch")
    assert reason(MERGE + " main", fx.main, session(tmp_path, fx, f"go on with {A} [admin]",
                                                       worked=(A,))) is None


def test_ac4_another_ticket_in_progress_does_not_refuse_the_update(gate, tmp_path):
    fx = gate(board(in_progress=(A, B), ready=()))
    b_path = other_ticket(fx)
    main_moved(fx)
    assert reason(MERGE + " main", fx.wt, session(tmp_path, fx, f"go on with {A}",
                                                     b_path=b_path)) is None


# ── AC 5 — what stays refused ──────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("request_text", [f"go on with {A}", f"go on with {A} [admin]", "run the board [admin]"])
def test_ac5_a_ticket_this_session_never_worked_on_is_refused(gate, tmp_path, request_text):
    fx = gate(board(in_progress=(A, B)))
    b_path = other_ticket(fx)
    assert reason(MERGE + " main", b_path, session(tmp_path, fx, request_text, worked=(A,))) is not None


@pytest.mark.parametrize("source", [B_BRANCH, "main " + B_BRANCH, "upgrading"])
@pytest.mark.parametrize("request_text", [f"go on with {A}", f"go on with {A} [admin]"])
def test_ac5_another_source_is_refused(gate, tmp_path, source, request_text):
    fx = gate(board(in_progress=(A, B)))
    b_path = other_ticket(fx)
    git(fx.main, "branch", "upgrading")
    assert reason(MERGE + " " + source, fx.wt, session(tmp_path, fx, request_text, b_path=b_path,
                                                          worked=(A,))) is not None


@pytest.mark.parametrize("command", [
    PULL, PULL + " . main", MERGE + " main && " + PUSH, MERGE + " main; " + MERGE + " main",
    MERGE + " -s ours main", MERGE + " -X theirs main", MERGE + " --squash main",
    "git -c core.hooksPath=/tmp merge main", MERGE + " main~1", MERGE + " refs/heads/main",
    MERGE + " --abort", MERGE + " --continue"])
@pytest.mark.parametrize("request_text", [f"go on with {A}", f"go on with {A} [admin]"])
def test_ac5_other_shapes_are_refused(gate, tmp_path, command, request_text):
    fx = gate(board(in_progress=(A,)))
    assert reason(command, fx.wt, session(tmp_path, fx, request_text, worked=(A,))) is not None


def test_ac5_the_main_checkout_on_main_is_not_a_ticket_branch(gate, tmp_path):
    fx = gate(board(in_progress=(A,)))
    assert reason(MERGE + " main", fx.main, session(tmp_path, fx, f"go on with {A} [admin]",
                                                       worked=(A,))) is not None


def test_ac5_ticket_tag_still_allows_no_merge(gate, tmp_path):
    fx = gate(board(in_progress=(A,)))
    assert reason(MERGE + " main", fx.wt, session(tmp_path, fx, f"go on with {A} [ticket]",
                                                     worked=(A,))) is not None


def test_ac5_after_the_update_the_ticket_needs_a_fresh_pass(gate, tmp_path):
    fx = gate(board(ready=(A,)))
    auto_verified(fx)
    assert merge_a(fx, tmp_path, worked=(A,)) is None  # control: the pass covers the tip
    main_moved(fx)
    git(fx.wt, "merge", "-q", "--no-edit", "main")
    text = merge_a(fx, tmp_path, worked=(A,)) or ""
    assert NO_PASS in text, text


# ── AC 6 — leftover conflict markers ────────────────────────────────────────────────────────────
def with_markers(fx):
    write(os.path.join(fx.wt, "notes.md"), "\n".join(["top", OURS, "a", SEP, "b", THEIRS, ""]))
    git(fx.wt, "add", "-A")
    git(fx.wt, "commit", "-qm", "T900: resolved (not really)")


@pytest.mark.parametrize("request_text", [f"[admin] merge {A}", f"merge {A}"])
def test_ac6_a_task_branch_with_leftover_markers_is_refused(gate, tmp_path, request_text):
    fx = gate(board(ready=(A,)))
    with_markers(fx)
    auto_verified(fx)
    text = merge_a(fx, tmp_path, request_text, worked=(A,)) or ""
    assert MARKERS in text, text


def test_ac6_control_the_same_branch_without_markers_merges(gate, tmp_path):
    fx = gate(board(ready=(A,)))
    write(os.path.join(fx.wt, "notes.md"), "top\na\nb\n")
    git(fx.wt, "add", "-A")
    git(fx.wt, "commit", "-qm", "T900: notes")
    auto_verified(fx)
    assert merge_a(fx, tmp_path, worked=(A,)) is None


def test_ac6_markers_already_on_main_are_not_the_branchs(gate, tmp_path):
    """Only the lines the branch adds count: `git diff --check HEAD...<branch>`."""
    fx = gate(board(ready=(A,)))
    write(os.path.join(fx.main, "old.md"), "\n".join([OURS, "a", SEP, "b", THEIRS, ""]))
    git(fx.main, "add", "-A")
    git(fx.main, "commit", "-qm", "main: an old file with markers")
    auto_verified(fx)
    assert merge_a(fx, tmp_path, worked=(A,)) is None
