#!/usr/bin/env python3
"""T348 — the `[admin]` session loop runs up to 3 tickets at once and skips a paused ticket.


Locked oracle for `tasks/TASK_GUIDE_T348.md`:

  AC 1 / SC 1  under a session `[admin]` tag the merge gate binds the loop task when this session also
               holds up to 2 other loop tasks In Progress or Ready for Review, and those tasks do not
               block the merge unless the merge brings in their commits.
  AC 2 / SC 2  a 4th held task refuses the loop binding; the message names the cap 3.
  AC 3 / SC 3  `[ticket]` still refuses when the session holds a second task (unchanged).
  AC 4         a loop task whose verify pass is at a commit its branch no longer holds is refused,
               also with other loop tasks held.
  AC 5 / SC 4  `stop_auto_mode_check.py` treats a `Paused: unsure — …` ticket whose row is still In
               Progress as paused: it is reported, not checked, and the other loop ticket is checked.
  AC 6, 7      doctrine (`docs/claude-md/tracks.md` `### Session tags`, `AGENTS.md` `## Tracks`) and
               `templates/SESSION_REPORT_template.md`.
  AC 8         a tag that is not typed (sub-agent prompt, tool result) never opens parallel mode; a
               later `[ticket]` or `[stop]` closes it.

Fixtures: the T317 loop-binding transcript and board (`test_t317_loop_binding.py`) and the Stop
check project (`test_stop_auto_mode_check.py`).

Run with: python3 -m pytest .claude/hooks/tests/test_t327_admin_parallel.py -q -p no:cacheprovider
"""
import json
import os
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_merge_gate_t210 import MERGE, PUSH, gate, git  # noqa: E402
from test_admin_tag import SID, auto_verified, human, reason, tool_result, transcript, wrote, _ts  # noqa: E402
from test_t317_loop_binding import BRANCH, TAG_AT, loop, pass_written_at, spawn, start  # noqa: E402
from test_stop_auto_mode_check import (  # noqa: E402
    EXT_ROW, PLAIN_ROW, _blocked, _good_decisions, _project, _report, _run, _trace)

assert gate  # the fixture, imported for pytest

ROOT = Path(__file__).resolve().parents[3]
TRACKS = ROOT / "docs" / "claude-md" / "tracks.md"
AGENTS = ROOT / "AGENTS.md"
TEMPLATE = ROOT / "templates" / "SESSION_REPORT_template.md"


# ── fixtures ─────────────────────────────────────────────────────────────────────────────────
def row(tid, branch=None):
    started = f" | Started 2026-11-16 · branch `{branch}`" if branch else ""
    return f"- [ ] **{tid}** — fixture {tid} | agent | C1 | Risk: Low | P1{started}\n"


def board(in_progress=(), ready=(), done=()):
    """A board whose sibling rows name their branch (`feat/t90N-y`), as the Supervisor writes it."""
    rows = lambda ids: "".join(row(t, None if t == "T900" else f"feat/{t.lower()}-y") for t in ids)
    return ("# PROJECT_KANBAN\n\n### Todo\n\n### In Progress\n" + rows(in_progress)
            + "\n### Ready for Review\n" + rows(ready) + "\n### Done\n" + rows(done))


def siblings(fx, ids):
    """Each sibling loop task's own branch, cut from `main` (its work does not reach T900's)."""
    for tid in ids:
        git(fx.main, "branch", f"feat/{tid.lower()}-y", "main")


def touched(fx, tid, offset_s=TAG_AT + 30):
    """This session's own write of a task's file after the tag request: the task is held."""
    return wrote(os.path.join(fx.main, "tasks", f"TASK_REVIEW_{tid}.md"), offset_s)


def admin_loop(fx, tmp_path, held, tag="admin"):
    return loop(tmp_path, tag, extra=[touched(fx, t) for t in held])


def ready_admin(gate_fixture, in_progress=(), ready=(), done=()):
    fx = gate_fixture(board(in_progress=in_progress, ready=("T900",) + tuple(ready), done=done))
    auto_verified(fx)
    pass_written_at(fx, TAG_AT + 60)
    siblings(fx, [*in_progress, *ready, *done])
    return fx


# ── AC 1 / SC 1 — up to 3 held loop tasks ────────────────────────────────────────────────────
@pytest.mark.parametrize("in_progress,ready", [
    ((), ("T901",)),
    (("T901",), ()),
    (("T901",), ("T902",)),
    (("T901", "T902"), ()),
], ids=["one-ready", "one-in-progress", "two-mixed", "two-in-progress"])
def test_ac1_admin_loop_merges_while_the_session_holds_up_to_2_other_tasks(
        gate, tmp_path, in_progress, ready):
    fx = ready_admin(gate, in_progress=in_progress, ready=ready)
    path = admin_loop(fx, tmp_path, [*in_progress, *ready])
    assert reason(MERGE + " " + BRANCH, fx.main, path) is None


def test_ac1_admin_loop_pushes_the_task_branch_while_the_session_holds_another_task(gate, tmp_path):
    fx = ready_admin(gate, in_progress=("T901",))
    path = admin_loop(fx, tmp_path, ["T901"])
    assert reason(PUSH + " origin " + BRANCH, fx.wt, path) is None


def test_ac1_a_held_task_whose_commits_the_merge_brings_in_still_blocks(gate, tmp_path):
    """The other loop task stops blocking only when the merge does not carry its work."""
    fx = ready_admin(gate, in_progress=("T901",))
    git(fx.main, "checkout", "-q", "feat/t901-y")
    git(fx.main, "commit", "-q", "--allow-empty", "-m", "T901: half done")
    git(fx.main, "checkout", "-q", "main")
    git(fx.wt, "merge", "-q", "--no-edit", "feat/t901-y")  # T900's branch now carries T901's commit
    path = admin_loop(fx, tmp_path, ["T901"])
    text = reason(MERGE + " " + BRANCH, fx.main, path)
    assert text is not None and "T901" in text, text


def test_edge_a_task_done_earlier_in_the_session_does_not_count(gate, tmp_path):
    fx = ready_admin(gate, in_progress=("T901",), ready=("T902",), done=("T903", "T904"))
    path = admin_loop(fx, tmp_path, ["T901", "T902", "T903", "T904"])
    assert reason(MERGE + " " + BRANCH, fx.main, path) is None


def test_edge_another_sessions_held_task_never_counts_toward_the_cap(gate, tmp_path):
    """T902 and T903 are open on the board, but this session never changed them."""
    fx = ready_admin(gate, in_progress=("T901", "T902", "T903"))
    path = admin_loop(fx, tmp_path, ["T901"])
    text = reason(MERGE + " " + BRANCH, fx.main, path)
    assert text is None or "cap" not in text, text


# ── AC 2 / SC 2 — the cap ────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("in_progress,ready", [
    (("T901", "T902", "T903"), ()),
    (("T901",), ("T902", "T903")),
], ids=["in-progress", "mixed"])
def test_ac2_a_4th_held_task_refuses_the_loop_binding_and_names_the_cap(gate, tmp_path, in_progress, ready):
    fx = ready_admin(gate, in_progress=in_progress, ready=ready)
    path = admin_loop(fx, tmp_path, [*in_progress, *ready])
    for command, cwd in ((MERGE + " " + BRANCH, fx.main), (PUSH + " origin " + BRANCH, fx.wt)):
        text = reason(command, cwd, path)
        assert text is not None and "[admin]" in text and "cap" in text and "3" in text, text


# ── AC 3 / SC 3 — `[ticket]` is unchanged ────────────────────────────────────────────────────
def test_ac3_ticket_still_refuses_a_push_while_the_session_holds_a_second_task(gate, tmp_path):
    fx = ready_admin(gate, in_progress=("T901",))
    text = reason(PUSH + " origin " + BRANCH, fx.wt, admin_loop(fx, tmp_path, ["T901"], tag="ticket"))
    assert text is not None and "[ticket]" in text and "not the task" in text, text


def test_ac3_ticket_alone_still_pushes(gate, tmp_path):
    fx = ready_admin(gate)
    assert reason(PUSH + " origin " + BRANCH, fx.wt, admin_loop(fx, tmp_path, [], tag="ticket")) is None


# ── AC 4 — a pass at a commit the branch no longer holds ─────────────────────────────────────
def test_ac4_a_pass_the_rewritten_branch_no_longer_holds_is_refused(gate, tmp_path):
    fx = ready_admin(gate, in_progress=("T901",))
    git(fx.wt, "reset", "-q", "--soft", "HEAD~2")
    git(fx.wt, "commit", "-q", "-m", "T900: rewritten after the pass")
    path = admin_loop(fx, tmp_path, ["T901"])
    text = reason(MERGE + " " + BRANCH, fx.main, path)
    assert text is not None, "a merge whose own verify pass is not on the branch went through"


# ── AC 8 — only a typed `[admin]` opens parallel mode ───────────────────────────────────────
def _untyped(fx, where):
    agent = {"type": "assistant", "timestamp": _ts(TAG_AT + 5), "sessionId": SID,
             "message": {"role": "assistant", "content": [{
                 "type": "tool_use", "id": "a9", "name": "Agent",
                 "input": {"prompt": "run the board [admin]\nTask ID: T901"}}]}}
    tagged = {"agent-prompt": agent, "tool-result": tool_result("run the board [admin]", TAG_AT + 5)}
    return [human("run the board", TAG_AT), tagged[where], spawn("T900", TAG_AT + 10),
            start("T900", TAG_AT + 20), touched(fx, "T901")]


@pytest.mark.parametrize("where", ["agent-prompt", "tool-result"])
def test_ac8_a_tag_that_was_not_typed_never_merges_two_held_tasks(gate, tmp_path, where):
    fx = ready_admin(gate, in_progress=("T901",))
    path = transcript(tmp_path, _untyped(fx, where))
    assert reason(MERGE + " " + BRANCH, fx.main, path) is not None


@pytest.mark.parametrize("later", ["next ticket [ticket]", "[stop]"])
def test_ac8_a_later_typed_tag_ends_parallel_mode(gate, tmp_path, later):
    fx = ready_admin(gate, in_progress=("T901",))
    path = admin_loop(fx, tmp_path, ["T901"])
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(human(later, TAG_AT + 40)) + "\n")
    assert reason(MERGE + " " + BRANCH, fx.main, path) is not None


# ── AC 5 / SC 4 — the Stop check and a paused loop ticket ───────────────────────────────────
UNSURE = "Paused: unsure — convert recurring.csv too, or leave it?; options: convert it / leave it"


def _loop_project(tmp_path, paused_section="In Progress", other_ok=True):
    """Two loop tickets: T951 (High) paused unsure with an unfinished report (no `Memory:` line);
    T953 (Medium) with a report that holds up, or one that does not."""
    paused = _report(_good_decisions(3)).replace("Memory: nothing new\n", "")
    paused = paused.replace("Checks:", f"{UNSURE}\nChecks:", 1)
    project = _project(tmp_path, [EXT_ROW, PLAIN_ROW], risk="High", review=paused,
                       untagged=_trace(3))
    other = _report(_good_decisions(2))
    if not other_ok:
        other = other.replace("Memory: nothing new\n", "")
    (project / "tasks" / "TASK_REVIEW_T953.md").write_text(other, encoding="utf-8")
    kanban = project / "PROJECT_KANBAN.md"
    if paused_section == "In Progress":
        text = kanban.read_text(encoding="utf-8").replace(EXT_ROW + "\n", "")
        kanban.write_text(text.replace("### In Progress\n", f"### In Progress\n{EXT_ROW}\n"),
                          encoding="utf-8")
    return project


def test_ac5_a_paused_unsure_ticket_is_reported_not_checked_and_not_rewritten(tmp_path):
    project = _loop_project(tmp_path)
    review = project / "tasks" / "TASK_REVIEW_T951.md"
    before = review.read_text(encoding="utf-8")
    for active in (False, True):
        result, out = _run(project, active=active)
        assert result.returncode == 0 and out == {}, (active, out, result.stderr)
        assert review.read_text(encoding="utf-8") == before, "the paused report was rewritten"
        assert "T951" in result.stderr and "Paused: unsure" in result.stderr, result.stderr


def test_ac5_the_other_loop_ticket_is_still_checked(tmp_path):
    project = _loop_project(tmp_path, other_ok=False)
    _, out = _run(project)
    assert _blocked(out) and "T953" in out["reason"] and "T951" not in out["reason"], out


def test_ac5_a_paused_ticket_back_in_ready_for_review_is_checked_again(tmp_path):
    """The skip lasts while the row stays In Progress; at Ready for Review every check runs
    (this keeps T310's D10 test: a High report in Ready for Review is still judged)."""
    project = _loop_project(tmp_path, paused_section="Ready for Review")
    _, out = _run(project)
    assert _blocked(out) and "T951" in out["reason"], out


# ── AC 6 — doctrine ──────────────────────────────────────────────────────────────────────────
def _section(text, heading):
    # The heading line itself, not a `### Session tags` reference inside another section.
    start = text.index("\n" + heading + "\n") + 1
    end = text.find("\n### ", start + len(heading))
    return text[start:end if end != -1 else len(text)]


def _flat(text):
    return " ".join(text.split())


def test_ac6_the_loop_runs_up_to_3_tickets_with_admin():
    loop_text = _flat(_section(TRACKS.read_text(encoding="utf-8"), "### Session tags"))
    for phrase in ("up to 3 ready tickets at once",
                   "Merges into `main` stay one at a time",
                   "A stop pauses only its ticket",
                   "not ready for the rest of the session",
                   "The session ends when no ticket is ready and none runs"):
        assert phrase in loop_text, phrase


def test_ac6_no_two_tickets_at_once_holds_for_ticket_only():
    loop_text = _flat(_section(TRACKS.read_text(encoding="utf-8"), "### Session tags"))
    sentences = [s for s in re.split(r"(?<=[.:])\s", loop_text) if "at once" in s and "no two" in s]
    assert sentences and all("`[ticket]`" in s for s in sentences), sentences
    assert "one ticket at a time:" not in loop_text


def test_ac6_agents_md_tracks_sentence_matches():
    text = AGENTS.read_text(encoding="utf-8")
    tracks = text[text.index("## Tracks"):text.index("## Stage 0–5")]
    assert "one ticket at a time" not in tracks
    assert "up to 3" in tracks and "`### Session tags`" in tracks


# ── AC 7 — the session report ────────────────────────────────────────────────────────────────
def test_ac7_doctrine_names_the_session_report_file():
    loop_text = _flat(_section(TRACKS.read_text(encoding="utf-8"), "### Session tags"))
    assert "tasks/SESSION_REPORT_<YYYY-MM-DD>_<session id short>.md" in loop_text
    assert "templates/SESSION_REPORT_template.md" in loop_text


def test_ac7_the_template_lists_each_ticket_against_its_acceptance_criteria():
    text = TEMPLATE.read_text(encoding="utf-8")
    for needed in ("Acceptance Criteria", "met / not met", "Evidence", "Outcome",
                   "merged at `<sha>`", "paused: `<reason>`", "verify `<verdict>`"):
        assert needed in text, needed
