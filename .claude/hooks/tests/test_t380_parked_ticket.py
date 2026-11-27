#!/usr/bin/env python3
"""T380 — a ticket that cannot go on is parked: the `[admin]` run goes on, the ticket does not ship.

Parked = the ticket's report holds an open line `Paused: parked — <reason> — needs: <action>`
inside `## Auto decisions` (or its minimal-track record), outside comments.

  AC 3 / SC 1  parked In Progress tickets do not count toward the cap and do not block another loop
               ticket's merge or `main` push.
  AC 5 / SC 2  while parked, no merge or `main` push brings the ticket's branch in, with a tag or
               without, whatever lane its row is in.
  AC 4 / SC 3  the Stop check reports a parked In Progress ticket and leaves it alone.
  AC 6 / SC 4  no line, a commented line, the hook's own pause line, or a row outside In Progress:
               checked and counted as before.
  AC 1, 2, 7, 8 doctrine and the session report template.

Run with: python3 -m pytest .claude/hooks/tests/test_t380_parked_ticket.py -q -p no:cacheprovider
"""
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_merge_gate_t210 import MERGE, PUSH, gate, git, write  # noqa: E402
from test_merge_gate_t210 import reason as untagged  # noqa: E402
from test_admin_tag import auto_verified, reason  # noqa: E402
from test_t317_loop_binding import BRANCH, TAG_AT, pass_written_at  # noqa: E402
from test_t348_admin_parallel import admin_loop, board, ready_admin, siblings  # noqa: E402
from test_t348_loop_main_push import merged_loop  # noqa: E402
from test_stop_auto_mode_check import (  # noqa: E402
    EXT_ROW, PLAIN_ROW, _blocked, _good_decisions, _project, _report, _run, _trace)

assert gate  # the fixture, imported for pytest

PARKED = "Paused: parked — merge conflict — needs: your pick of the two versions"
OWN_PAUSE = "Paused: auto-mode check failed — no `Memory:` line [report 0123456789ab]"
HELD = ("T901", "T902", "T903")


def report(tid, line=PARKED):
    return (f"# TASK_REVIEW — {tid}: fixture\n\n## Auto decisions\n\nMode: auto\n"
            f"1. started — RULE: `docs/claude-md/tracks.md` `### Session tags`\n{line}\n\n"
            "## Evidence\n")


def park(fx, tid, text=None, where=None):
    write(os.path.join(where or fx.main, "tasks", f"TASK_REVIEW_{tid}.md"),
          report(tid) if text is None else text)


def work_on(fx, tid):
    """A commit of `tid`'s own on its branch `feat/<tid>-y`."""
    git(fx.main, "checkout", "-q", f"feat/{tid.lower()}-y")
    git(fx.main, "commit", "-q", "--allow-empty", "-m", f"{tid}: half done")
    git(fx.main, "checkout", "-q", "main")


# ── AC 3 / SC 1 — parked tickets free their slots ───────────────────────────────────────────
def test_three_parked_tickets_do_not_stop_the_next_loop_merge(gate, tmp_path):
    fx = ready_admin(gate, in_progress=HELD)
    for tid in HELD:
        park(fx, tid)
        work_on(fx, tid)
    assert reason(MERGE + " " + BRANCH, fx.main, admin_loop(fx, tmp_path, HELD)) is None


def test_three_parked_tickets_do_not_stop_the_main_push(gate, tmp_path):
    fx = gate(board(in_progress=HELD, done=("T900",)))
    auto_verified(fx)
    pass_written_at(fx, TAG_AT + 60)
    siblings(fx, HELD)
    for tid in HELD:
        park(fx, tid)
        work_on(fx, tid)
    assert reason(PUSH + " origin main", fx.main, merged_loop(fx, tmp_path, held=HELD)) is None


def test_a_merge_the_request_names_is_not_blocked_by_a_parked_ticket(gate, tmp_path):
    """The request binding (not the loop binding) allows the merge; the parked row stays quiet."""
    from test_admin_tag import human, transcript, wrote
    fx = ready_admin(gate, in_progress=("T901",))
    park(fx, "T901")
    work_on(fx, "T901")
    path = transcript(tmp_path, [
        human("merge T900 [admin]", TAG_AT),
        wrote(os.path.join(fx.main, "tasks", "TASK_REVIEW_T901.md"), TAG_AT + 30)])
    assert reason(MERGE + " " + BRANCH, fx.main, path) is None


# ── AC 6 / SC 4 — what does not park ─────────────────────────────────────────────────────────
NOT_PARKED = {
    "no-line": report("T901", ""),
    "in-comment": report("T901", f"<!--\n{PARKED}\n-->"),
    "hooks-own-pause": report("T901", OWN_PAUSE),
    "outside-the-section": report("T901", "") + f"\n{PARKED}\n",
    "resumed": report("T901", "Resumed: 2026-11-27 — keep ours"),
}


@pytest.mark.parametrize("name", NOT_PARKED)
def test_a_ticket_that_is_not_parked_still_counts_toward_the_cap(gate, tmp_path, name):
    fx = ready_admin(gate, in_progress=HELD)
    for tid in HELD[1:]:
        park(fx, tid, report(tid, ""))
    park(fx, "T901", NOT_PARKED[name])
    text = reason(MERGE + " " + BRANCH, fx.main, admin_loop(fx, tmp_path, HELD))
    assert text is not None and "cap of 3" in text, text


def test_a_parked_line_on_a_ready_for_review_row_still_counts(gate, tmp_path):
    fx = ready_admin(gate, ready=HELD)
    for tid in HELD:
        park(fx, tid)
    text = reason(MERGE + " " + BRANCH, fx.main, admin_loop(fx, tmp_path, HELD))
    assert text is not None, "a parked Ready for Review row freed its slot"


# ── AC 5 / SC 2 — a parked ticket does not ship ──────────────────────────────────────────────
def lane(section, tid="T901"):
    row = f"- [ ] **{tid}** — fixture | agent | C1 | Risk: Low | P1 | Started 2026-11-27 · branch `feat/t901-y`\n"
    text = board()
    if section == "Blocked":
        return text + f"\n---\n\n## Blocked\n\n{row}"
    if section == "no row":
        return text
    return text.replace(f"### {section}\n", f"### {section}\n{row}")


def parked_fixture(gate_fixture, section):
    fx = gate_fixture(lane(section))
    siblings(fx, ("T901",))
    park(fx, "T901")
    work_on(fx, "T901")
    return fx


@pytest.mark.parametrize("section", ["In Progress", "Ready for Review", "Todo", "Done", "Blocked",
                                     "no row"])
def test_a_merge_of_a_parked_branch_is_refused_in_every_lane(gate, section):
    fx = parked_fixture(gate, section)
    text = untagged(MERGE + " --no-ff feat/t901-y", fx.main)
    assert text is not None and "T901" in text and "is parked" in text, text


def test_a_branch_that_carries_a_parked_tickets_commits_is_refused(gate):
    fx = parked_fixture(gate, "Done")
    git(fx.wt, "merge", "-q", "--no-edit", "feat/t901-y")
    text = untagged(MERGE + " " + BRANCH, fx.main)
    assert text is not None and "T901" in text and "is parked" in text, text


def test_a_parked_line_committed_only_on_the_merged_tip_is_enough(gate):
    fx = gate(lane("no row"))
    siblings(fx, ("T901",))
    git(fx.main, "checkout", "-q", "feat/t901-y")
    park(fx, "T901")
    git(fx.main, "add", "tasks/TASK_REVIEW_T901.md")
    git(fx.main, "commit", "-q", "-m", "T901: parked")
    git(fx.main, "checkout", "-q", "main")
    text = untagged(MERGE + " feat/t901-y", fx.main)
    assert text is not None and "is parked" in text, text


def test_a_main_push_that_carries_a_parked_branch_is_refused(gate):
    from test_admin_tag import publish
    fx = parked_fixture(gate, "Done")
    publish(fx)
    git(fx.main, "merge", "-q", "--no-ff", "-m", "slipped in", "feat/t901-y")
    for command in (PUSH + " origin main", PUSH, PUSH + " origin HEAD:main",
                    PUSH + " origin feat/t901-y:main"):
        text = untagged(command, fx.main)
        assert text is not None and "T901" in text and "is parked" in text, (command, text)


@pytest.mark.parametrize("command", [
    "gh pr merge 7", PUSH + " --all origin", PUSH + " --mirror",
    "git rebase feat/t901-y", "git pull . feat/t901-y", "X=1 " + MERGE + " feat/t901-y",
])
def test_a_command_the_gate_cannot_clear_is_refused_while_a_ticket_is_parked(gate, command):
    fx = parked_fixture(gate, "Blocked")
    text = untagged(command, fx.main)
    assert text is not None and "is parked" in text, text


def test_a_merge_that_brings_none_of_the_parked_work_goes_through(gate):
    fx = parked_fixture(gate, "Done")
    git(fx.main, "branch", "chore/notes", "main")
    assert untagged(MERGE + " chore/notes", fx.main) is None


def test_an_aborted_merge_is_never_a_parked_refusal(gate):
    fx = parked_fixture(gate, "Done")
    text = untagged(MERGE + " --abort", fx.main)
    assert text is None or "is parked" not in text, text


def test_a_line_inside_a_comment_never_refuses_a_merge(gate):
    fx = parked_fixture(gate, "Done")
    park(fx, "T901", NOT_PARKED["in-comment"])
    assert untagged(MERGE + " --no-ff feat/t901-y", fx.main) is None


def test_a_parked_minimal_track_record_parks_the_ticket(gate):
    fx = gate(lane("Done"))
    siblings(fx, ("T901",))
    work_on(fx, "T901")
    write(os.path.join(fx.main, "tasks", "MINIMAL_LOG.md"),
          f"# Minimal log\n\n## T901 — fixture\n\nMode: auto\n{PARKED}\n")
    text = untagged(MERGE + " --no-ff feat/t901-y", fx.main)
    assert text is not None and "T901" in text and "is parked" in text, text


def test_a_parked_ticket_this_session_did_not_hold_still_blocks_the_main_push(gate, tmp_path):
    fx = gate(board(in_progress=("T901",), done=("T900",)))
    auto_verified(fx)
    pass_written_at(fx, TAG_AT + 60)
    siblings(fx, ("T901",))
    park(fx, "T901")
    work_on(fx, "T901")
    text = reason(PUSH + " origin main", fx.main, merged_loop(fx, tmp_path, held=()))
    assert text is not None and "T901" in text, text


def test_ticket_tag_still_counts_a_parked_ticket(gate, tmp_path):
    fx = ready_admin(gate, in_progress=("T901",))
    park(fx, "T901")
    path = admin_loop(fx, tmp_path, ["T901"], tag="ticket")
    text = reason(PUSH + " origin " + BRANCH, fx.wt, path)
    assert text is not None and "[ticket]" in text and "not the task" in text, text


# ── AC 4 / SC 3 — the Stop check ─────────────────────────────────────────────────────────────
def loop_project(tmp_path, line, section="In Progress"):
    """T951 (High): an unfinished report (no `Memory:` line) holding `line`."""
    unfinished = _report(_good_decisions(3)).replace("Memory: nothing new\n", "")
    unfinished = unfinished.replace("Checks:", f"{line}\nChecks:", 1)
    project = _project(tmp_path, [EXT_ROW, PLAIN_ROW], risk="High", review=unfinished,
                       untagged=_trace(3))
    (project / "tasks" / "TASK_REVIEW_T953.md").write_text(
        _report(_good_decisions(2)), encoding="utf-8")
    kanban = project / "PROJECT_KANBAN.md"
    if section == "In Progress":
        text = kanban.read_text(encoding="utf-8").replace(EXT_ROW + "\n", "")
        kanban.write_text(text.replace("### In Progress\n", f"### In Progress\n{EXT_ROW}\n"),
                          encoding="utf-8")
    return project


def test_the_stop_check_leaves_a_parked_ticket_alone(tmp_path):
    project = loop_project(tmp_path, PARKED)
    review = project / "tasks" / "TASK_REVIEW_T951.md"
    before = review.read_text(encoding="utf-8")
    for active in (False, True):
        result, out = _run(project, active=active)
        assert result.returncode == 0 and out == {}, (active, out, result.stderr)
        assert review.read_text(encoding="utf-8") == before, "the parked report was rewritten"
        assert "T951" in result.stderr and "Paused: parked" in result.stderr, result.stderr


@pytest.mark.parametrize("line,section", [
    ("", "In Progress"),
    (f"<!-- {PARKED} -->", "In Progress"),
    (OWN_PAUSE, "In Progress"),
    (PARKED, "Ready for Review"),
], ids=["no-line", "in-comment", "hooks-own-pause", "ready-for-review"])
def test_the_stop_check_still_checks_what_is_not_parked(tmp_path, line, section):
    project = loop_project(tmp_path, line, section)
    _, out = _run(project)
    assert _blocked(out) and "T951" in out["reason"], out


# ── AC 1, 2, 7, 8 / SC 6 — doctrine ──────────────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parents[3]


def flat(path):
    return " ".join(path.read_text(encoding="utf-8").split())


def test_doctrine_says_how_a_ticket_is_parked_and_resumed():
    text = flat(ROOT / "docs" / "claude-md" / "tracks.md")
    for phrase in ("Paused: parked — <reason> — needs: <question or action>",
                   "Resumed: <date> — <answer>",
                   "does not count toward the cap of 3",
                   "after the first ticket ends and updates it after each ticket"):
        assert phrase in text, phrase
    assert "so it still counts toward the 3" not in text


def test_the_session_report_template_lists_parked_tickets_first():
    text = (ROOT / "templates" / "SESSION_REPORT_template.md").read_text(encoding="utf-8")
    assert "## Parked" in text and "Needs from you" in text
    assert text.index("## Parked") < text.index("## <ID>")


def test_the_site_change_log_names_the_parked_ticket():
    assert "a blocked ticket is parked and noted" in flat(ROOT / "site" / "docs.html")
