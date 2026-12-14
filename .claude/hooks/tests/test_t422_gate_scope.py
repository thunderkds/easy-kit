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
    """Only the lines the branch adds count: `the added lines of git diff -U0 HEAD...<branch>`."""
    fx = gate(board(ready=(A,)))
    write(os.path.join(fx.main, "old.md"), "\n".join([OURS, "a", SEP, "b", THEIRS, ""]))
    git(fx.main, "add", "-A")
    git(fx.main, "commit", "-qm", "main: an old file with markers")
    auto_verified(fx)
    assert merge_a(fx, tmp_path, worked=(A,)) is None


# ── AC 8 — differential run: the gate at `ad29b8cb` against this one ───────────────────────────
# The old gate is loaded from git as its own module (its `lib/` is the same: T422 changes only the
# gate file). Both judge every event of a matrix (board × session × command) on the same scratch
# repo. An event the old gate refused and this one allows must be one of T422's named shapes, and
# the old refusal must not be one of the reasons the hard rule keeps for the merged ticket.
import io  # noqa: E402
import json  # noqa: E402
import re  # noqa: E402
import subprocess  # noqa: E402
import types  # noqa: E402

from test_admin_tag import auto_verified as _verified  # noqa: E402,F811

BASE = "ad29b8cb"
HOOK_REL = ".claude/hooks/pre_bash_block_unsafe_merge.py"
# The reasons that must never turn into an allow for the merged ticket (T900).
KEPT = [f"{A} has no passed auto verify", f"verify row for {A} is not committed",
        f"{A} (extended track) has no fresh reviewer record", f"no verified tool call in memory/event-trace/{A}",
        "Parked-ticket gate", "Failed-score gate",
        "brings in commits of the task, but it is not the code its verify pass"]  # rule A (T389)
KEPT_RE = [re.compile(rf"Tasks still In Progress:[^\n]*\b{A}\b"),
           re.compile(rf"missing Stage 5 verify evidence:[^\n]*\b{A}\b"),
           re.compile(rf"Evidence row marked fail:[^\n]*\b{A}\b")]


def _old_gate():
    repo = os.path.dirname(os.path.dirname(merge_gate.HOOKS_DIR))
    done = subprocess.run(["git", "-C", repo, "show", f"{BASE}:{HOOK_REL}"], capture_output=True,
                          text=True, timeout=30)
    if done.returncode != 0:
        pytest.skip(f"{BASE} is not in this clone")
    module = types.ModuleType("merge_gate_t422_old")
    module.__file__ = merge_gate.__file__
    exec(compile(done.stdout.replace("\nmain()", "\n"), merge_gate.__file__, "exec"), module.__dict__)
    return module


@pytest.fixture(scope="module")
def old_gate():
    return _old_gate()


def drive(module, command, cwd, transcript_path):
    event = {"tool_name": "Bash", "tool_input": {"command": command}, "cwd": cwd,
             "transcript_path": transcript_path}
    saved = (sys.stdin, sys.stdout, sys.stderr)
    sys.stdin, sys.stdout, sys.stderr = io.StringIO(json.dumps(event)), io.StringIO(), io.StringIO()
    try:
        try:
            module.main()
        except SystemExit:
            pass
        out = sys.stdout.getvalue()
    finally:
        sys.stdin, sys.stdout, sys.stderr = saved
    return json.loads(out)["reason"] if out.strip() else None


BOARDS = {"a-ready": dict(ready=(A,)), "a-ready+b-progress": dict(in_progress=(B,), ready=(A,)),
          "a+b-ready": dict(ready=(A, B)), "a-progress": dict(in_progress=(A,)),
          "a+b-progress": dict(in_progress=(A, B))}
STATES = ["verified", "unreviewed", "no-pass", "late-code", "markers", "cut-from-b"]
SESSIONS = {"untagged": (f"go on with {A}", (A, B)), "untagged-a": (f"go on with {A}", (A,)),
            "named": (f"[admin] merge {A}", (A, B)), "named-a": (f"merge {A} [admin]", (A,)),
            "tag-only": ("run the board [admin]", (A, B)), "idle": ("run the board [admin]", ())}
# (command, where): "main" = the main checkout, "a" = T900's worktree, "b" = T901's worktree.
COMMANDS = [(MERGE + " " + A_BRANCH, "main"), (MERGE + " --no-ff " + A_BRANCH, "main"),
            (MERGE + " " + B_BRANCH, "main"), (MERGE + " " + A_BRANCH + " " + B_BRANCH, "main"),
            (MERGE + " main", "a"), (MERGE + " --no-edit main", "a"), (MERGE + " main", "b"),
            (MERGE + " " + B_BRANCH, "a"), (MERGE + " upgrading", "a"), (PULL, "a"),
            (PULL + " . main", "a"), (MERGE + " -s ours main", "a"), (MERGE + " main && " + PUSH, "a"),
            (PUSH + " origin " + A_BRANCH, "a"), (MERGE + " main", "main")]


def _build(gate, tmp_path, monkeypatch, old, board_key, state):
    fx = gate(board(**BOARDS[board_key]))
    for name in ("KANBAN", "TASKS_DIR", "TRACE_DIR"):
        monkeypatch.setattr(old, name, getattr(merge_gate, name))
    monkeypatch.setattr(old, "worktree_tasks_dirs", merge_gate.worktree_tasks_dirs)
    b_path = other_ticket(fx)
    git(fx.main, "branch", "upgrading")
    if state == "cut-from-b":
        git(fx.wt, "merge", "-q", "--no-edit", B_BRANCH)
    if state == "markers":
        with_markers(fx)
    if state != "no-pass":
        _verified(fx, reviewed=state != "unreviewed")
    if state == "late-code":
        write(os.path.join(fx.wt, "late.py"), "x = 1\n")
        git(fx.wt, "add", "-A")
        git(fx.wt, "commit", "-qm", "T900: late code")
    return fx, b_path


def _update_shape(command, where, session_key):
    """T422's update merge: the default branch into the worktree of a ticket this session worked on
    (or, under `[admin]`, that its request names)."""
    text, worked = SESSIONS[session_key]
    owner = {"a": A, "b": B}.get(where)
    return (command in (MERGE + " main", MERGE + " --no-edit main") and owner is not None
            and (owner in worked or ("[admin]" in text and owner in text)))


def _bound_shape(command, where, session_key, board_key):
    """T422's bound merge: A's branch alone into main, bound under `[admin]` (by name, or by T900's
    guide, which `auto_verified` commits after the request), with T901's row on the board."""
    return (where == "main" and command.split()[-1] == A_BRANCH and len(command.split()) <= 4
            and "[admin]" in SESSIONS[session_key][0] and "b" in board_key)


@pytest.mark.parametrize("board_key", list(BOARDS))
@pytest.mark.parametrize("state", STATES)
def test_ac8_no_refusal_for_the_merged_ticket_turns_into_an_allow(gate, tmp_path, monkeypatch,
                                                                   old_gate, board_key, state):
    fx, b_path = _build(gate, tmp_path, monkeypatch, old_gate, board_key, state)
    dirs = {"main": fx.main, "a": fx.wt, "b": b_path}
    newly_allowed, newly_refused = [], []
    for session_key, (text, worked) in SESSIONS.items():
        path = session(tmp_path / session_key, fx, text, worked=worked, b_path=b_path)
        for command, where in COMMANDS:
            old = drive(old_gate, command, dirs[where], path)
            new = drive(merge_gate, command, dirs[where], path)
            if old is not None and new is None:
                newly_allowed.append((session_key, command, where))
                case = (session_key, command, where, old)
                if _update_shape(command, where, session_key):
                    # Nothing of the ticket is integrated; the lane checks for shipped work stay.
                    assert "Parked-ticket gate" not in old and "Failed-score gate" not in old, case
                    continue
                assert _bound_shape(command, where, session_key, board_key), case
                assert not any(k in old for k in KEPT), case
                assert not any(r.search(old) for r in KEPT_RE), case
            elif old is None and new is not None:
                newly_refused.append((session_key, command, where, new))
    for session_key, command, where, new in newly_refused:  # only the marker refusal is new
        assert state == "markers" and MARKERS in new, (session_key, command, where, new)


# ── the T422 Debate: a loop task-branch push keeps every lane check ─────────────────────────────
def test_debate_a_loop_task_branch_push_carrying_another_tickets_work_is_refused(gate, tmp_path):
    """T900 closed out (Done, with this run's note: the loop binds, T197 does not narrow); its branch
    carries T901's commits. From its own worktree HEAD is the pushed branch, so a HEAD check proves
    nothing; the push is judged against the default branch, and T901's row blocks."""
    text = _closed_out_loop(gate, tmp_path, carry=True)
    assert "not the task" not in text and f"Tasks still In Progress: {B}" in text, text


# ── review round 1 ─────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("request_text", [f"go on with {A}", "run the board [admin]"])
def test_r1_f1_a_refused_update_merge_does_not_authorise_its_retry(gate, tmp_path, monkeypatch,
                                                                    request_text):
    """F1: the session never worked on T901; its own refused `git merge main` in T901's worktree is a
    Bash call there, but no work: the retry is refused too. ROOT points at the fixture, so the gate
    finds T901's worktree by path."""
    from test_admin_tag import bash
    fx = gate(board(in_progress=(A, B)))
    b_path = other_ticket(fx)
    monkeypatch.setattr(merge_gate, "ROOT", fx.main)
    path = transcript(tmp_path, [human(request_text, -900),
                                 bash(MERGE + " main", b_path, -300),
                                 bash("cd " + b_path + " && " + PULL, b_path, -250)])
    assert reason(MERGE + " main", b_path, path) is not None


def test_r1_f1_control_real_work_in_the_worktree_counts(gate, tmp_path, monkeypatch):
    from test_admin_tag import bash
    fx = gate(board(in_progress=(A, B)))
    b_path = other_ticket(fx)
    monkeypatch.setattr(merge_gate, "ROOT", fx.main)
    path = transcript(tmp_path, [human(f"go on with {B}", -900),
                                 bash("touch notes.txt", b_path, -300)])
    assert reason(MERGE + " main", b_path, path) is None


@pytest.mark.parametrize("shadow", ["tag", "refs"])
@pytest.mark.parametrize("request_text", [f"go on with {A}", f"go on with {A} [admin]"])
def test_r1_f2_a_ref_that_shadows_the_default_branch_is_refused(gate, tmp_path, shadow, request_text):
    fx = gate(board(in_progress=(A, B)))
    b_path = other_ticket(fx)
    if shadow == "tag":
        git(fx.main, "tag", "main", B_BRANCH)
    else:
        git(fx.main, "update-ref", "refs/main", B_BRANCH)
    assert reason(MERGE + " main", fx.wt, session(tmp_path, fx, request_text, worked=(A,),
                                                     b_path=b_path)) is not None


def _closed_out_loop(gate, tmp_path, carry):
    from test_admin_tag import bash
    from test_t317_loop_binding import TAG_AT, pass_written_at, spawn
    from test_t317_fix_round import START
    from test_t354_loop_closed_out_row import note, verified_sha
    fx = gate(board(in_progress=(B,)))
    b_path = other_ticket(fx)
    if carry:
        git(fx.wt, "merge", "-q", "--no-edit", B_BRANCH)
    auto_verified(fx)
    pass_written_at(fx, TAG_AT + 60)
    with open(fx.kanban, encoding="utf-8") as f:
        text = f.read()
    with open(fx.kanban, "w", encoding="utf-8") as f:
        f.write(text.replace("### Done\n", f"### Done\n- [ ] **{A}** — fixture {A} | agent | C1 | "
                             f"Risk: Low | P1 | {note(verified_sha(fx))}\n"))
    path = transcript(tmp_path, [  # the loop holds T900 and T901
        human("run the board [admin]", TAG_AT), spawn(A, TAG_AT + 10),
        wrote(os.path.join(b_path, "tasks", f"TASK_REVIEW_{B}.md"), TAG_AT + 15),
        bash(START.format(tid=A), "/", TAG_AT + 20)])
    return reason(PUSH + " origin " + A_BRANCH, fx.wt, path) or ""


def test_r1_f3_a_clean_loop_task_branch_push_keeps_the_t348_rule(gate, tmp_path):
    """T348: a held ticket whose commits the pushed branch does not carry does not block."""
    assert _closed_out_loop(gate, tmp_path, carry=False) == ""


def test_r1_f4_a_lone_separator_line_is_not_a_marker(gate, tmp_path):
    """A Markdown setext heading (`=======` under a title) is text, not a leftover marker."""
    fx = gate(board(ready=(A,)))
    write(os.path.join(fx.wt, "doc.md"), "Heading\n" + SEP + "\n\nbody\n" + "|" * 7 + " x\n")
    git(fx.wt, "add", "-A")
    git(fx.wt, "commit", "-qm", "T900: doc")
    auto_verified(fx)
    assert merge_a(fx, tmp_path, worked=(A,)) is None


@pytest.mark.parametrize("lines", [[OURS, "a"], ["b", THEIRS]])
def test_r1_f4_an_opening_or_closing_marker_alone_is_refused(gate, tmp_path, lines):
    fx = gate(board(ready=(A,)))
    write(os.path.join(fx.wt, "half.md"), "\n".join(["top", *lines, ""]))
    git(fx.wt, "add", "-A")
    git(fx.wt, "commit", "-qm", "T900: half resolved")
    auto_verified(fx)
    assert MARKERS in (merge_a(fx, tmp_path, worked=(A,)) or "")


# ── review round 2 ─────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("above", ["\x0c", "x\ry", "x\u2028y", "x\x0by", "x\x1cy"])
def test_r2_1_a_line_break_python_splits_on_does_not_hide_a_marker(gate, tmp_path, above):
    """git counts lines by `\n` only; a form feed, lone CR or U+2028 above the marker must not shift it."""
    fx = gate(board(ready=(A,)))
    write(os.path.join(fx.wt, "n.py"), "\n".join(["x = 1", above, "y = 2", OURS, "a", SEP, "b", THEIRS,
                                                 "z = 3", ""]))
    git(fx.wt, "add", "-A")
    git(fx.wt, "commit", "-qm", "T900: n.py")
    auto_verified(fx)
    assert MARKERS in (merge_a(fx, tmp_path, worked=(A,)) or "")


def _spawn_for(task, offset):
    from test_t317_loop_binding import spawn
    entry = spawn(task, 0)
    entry["timestamp"] = human("x", offset)["timestamp"]
    return entry


@pytest.mark.parametrize("prior", [
    lambda b: ("bash", 'git "merge" main'), lambda b: ("bash", "git mer''ge main"),
    lambda b: ("bash", "g=git; $g merge main"), lambda b: ("bash", 'gh pr "merge" 3'),
    lambda b: ("bash", "gh api graphql -f query='mutation{mergePullRequest(input:{})}'"),
    lambda b: ("bash", "python3 -m pytest -q"), lambda b: ("spawn", B)])
@pytest.mark.parametrize("request_text", [f"go on with {A}", "run the board [admin]"])
def test_r2_2_no_call_but_a_write_counts_as_work_for_the_update_merge(gate, tmp_path, monkeypatch,
                                                                      prior, request_text):
    from test_admin_tag import bash
    fx = gate(board(in_progress=(A, B)))
    b_path = other_ticket(fx)
    monkeypatch.setattr(merge_gate, "ROOT", fx.main)
    kind, value = prior(b_path)
    entry = bash(value, b_path, -300) if kind == "bash" else _spawn_for(value, -300)
    path = transcript(tmp_path, [human(request_text, -900), entry])
    assert reason(MERGE + " main", b_path, path) is not None


def test_r2_3_a_symbolic_default_branch_is_refused(gate, tmp_path):
    fx = gate(board(in_progress=(A, B)))
    b_path = other_ticket(fx)
    git(fx.main, "checkout", "-q", "--detach")
    git(fx.main, "symbolic-ref", "refs/heads/main", "refs/heads/" + B_BRANCH)
    assert reason(MERGE + " main", fx.wt, session(tmp_path, fx, f"go on with {A}", worked=(A,),
                                                     b_path=b_path)) is not None


# ── review round 3 ─────────────────────────────────────────────────────────────────────────────
def test_r3_1_a_criss_cross_history_still_carries_the_other_tickets_commit(gate, tmp_path, monkeypatch):
    """T901's own commit Y and a newer `main` commit X are both merge bases of T900's and T901's
    branches; plain `git merge-base` names only X (in HEAD), `--all` names Y too."""
    fx = gate(board(in_progress=(B,), ready=(A,)))
    monkeypatch.setenv("GIT_COMMITTER_DATE", "2026-01-01T00:00:00Z")
    b_path = other_ticket(fx)
    git(fx.wt, "merge", "-q", "--no-edit", B_BRANCH)
    monkeypatch.setenv("GIT_COMMITTER_DATE", "2026-06-01T00:00:00Z")
    main_moved(fx)
    git(fx.wt, "merge", "-q", "--no-edit", "main")
    git(b_path, "merge", "-q", "--no-edit", "main")
    monkeypatch.delenv("GIT_COMMITTER_DATE")
    bases = git(fx.main, "merge-base", "--all", A_BRANCH, B_BRANCH).split()
    assert len(bases) == 2, bases
    auto_verified(fx)
    assert B_IN_PROGRESS in (merge_a(fx, tmp_path, b_path=b_path) or "")


@pytest.mark.parametrize("sep", ["\n", "\x0c", "\r", "\u2028"])
def test_r3_2_a_crafted_file_name_does_not_hide_a_marker(gate, tmp_path, sep):
    fx = gate(board(ready=(A,)))
    write(os.path.join(fx.wt, "README.md"), "".join(f"line {n}\n" for n in range(1, 8)))
    write(os.path.join(fx.wt, "x" + sep + "README.md"), "\n".join(["top", OURS, "a", SEP, "b", THEIRS, ""]))
    git(fx.wt, "add", "-A")
    git(fx.wt, "commit", "-qm", "T900: two files")
    auto_verified(fx)
    assert MARKERS in (merge_a(fx, tmp_path, worked=(A,)) or "")


@pytest.mark.parametrize("tool", ["Agent", "Task"])
def test_r3_3_a_spawn_under_either_tool_name_is_no_work(gate, tmp_path, monkeypatch, tool):
    fx = gate(board(in_progress=(A, B)))
    b_path = other_ticket(fx)
    monkeypatch.setattr(merge_gate, "ROOT", fx.main)
    entry = _spawn_for(B, -300)
    entry["message"]["content"][0]["name"] = tool
    path = transcript(tmp_path, [human(f"go on with {A}", -900), entry])
    assert reason(MERGE + " main", b_path, path) is not None


def test_r3_4_a_short_yes_binding_judges_the_merge_on_its_own_ticket(gate, tmp_path):
    """AC 1, the short-yes binding: the Supervisor asked about T900, the user said yes."""
    from test_admin_tag import tool_result
    fx = gate(board(in_progress=(B,), ready=(A,)))
    b_path = other_ticket(fx)
    auto_verified(fx)
    path = transcript(tmp_path, [
        human("run the board [admin]", -900),
        wrote(os.path.join(fx.wt, "tasks", f"TASK_REVIEW_{A}.md"), -800),
        wrote(os.path.join(b_path, "tasks", f"TASK_REVIEW_{B}.md"), -700),
        {"type": "assistant", "timestamp": human("x", -600)["timestamp"], "sessionId": "x",
         "message": {"role": "assistant", "content": [{"type": "text", "text": f"Merge {A} now?"}]}},
        human("yes", -500)])
    assert reason(MERGE + " " + A_BRANCH, fx.main, path) is None


# ── review round 4 ─────────────────────────────────────────────────────────────────────────────
def _marker_branch(fx, name, content):
    write(os.path.join(fx.wt, name), content)
    git(fx.wt, "add", "-A")
    git(fx.wt, "commit", "-qm", "T900: " + name)
    auto_verified(fx)


BLOCK = "\n".join(["top", OURS, "a", SEP, "b", THEIRS, ""])


def test_r4_1_diff_relative_does_not_hide_a_marker_outside_the_directory(gate, tmp_path):
    fx = gate(board(ready=(A,)))
    _marker_branch(fx, "notes.md", BLOCK)
    git(fx.main, "config", "diff.relative", "true")
    os.makedirs(os.path.join(fx.main, "sub"), exist_ok=True)
    text = reason(MERGE + " " + A_BRANCH, os.path.join(fx.main, "sub"),
                  session(tmp_path, fx, f"merge {A}", worked=(A,)))
    assert MARKERS in (text or "")


@pytest.mark.parametrize("how", ["nul", "attribute"])
def test_r4_2_a_file_git_calls_binary_is_still_scanned(gate, tmp_path, how):
    fx = gate(board(ready=(A,)))
    if how == "attribute":
        write(os.path.join(fx.main, ".git", "info", "attributes"), "*.md -diff\n")
    _marker_branch(fx, "notes.md", ("\0" if how == "nul" else "") + BLOCK)
    assert MARKERS in (merge_a(fx, tmp_path, worked=(A,)) or "")
