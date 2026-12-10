#!/usr/bin/env python3
"""T390: a ticked `fail` in the Companion score row stops the auto close-out.

Before T390 the close-out moved such a row to Done, past the gate's Ready for Review check, so the merge was
then allowed. Every other spelling of the row (absent, blank, `N/A`, `pass`) stops nothing.

Constructed fixtures only; the project builder is `tests/test_auto_verify.py`'s own.

Run with: python3 -m pytest .claude/hooks/tests/test_t390_failed_score_closeout.py -q
"""
import json
import os
import shutil
import subprocess
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", "tests"))

import test_auto_verify as av  # noqa: E402

ROW_NAME = "Companion score (easy-verifier)"


def _add_row(checkout, line):
    path = checkout / "tasks" / f"TASK_REVIEW_{av.TASK}.md"
    lines = path.read_text(encoding="utf-8").split("\n")
    at = next(i for i, text in enumerate(lines) if text.startswith("| verify |"))
    lines.insert(at, line)
    path.write_text("\n".join(lines), encoding="utf-8")


def _close_with_row(tmp_path, line):
    project, checkout, head, env, task, report = av._passed(tmp_path)
    if line is not None:
        _add_row(checkout, line)
    before = av._board_text(project)
    out = av._close(project, env, task, report, head)
    return project, checkout, report, before, out


@pytest.mark.parametrize("result", [
    "☑ fail", "☐ pass / ☑ fail / ☐ N/A", "☑ failed", "☑ **fail**", "☑ pass ☑ fail",
])
def test_ac1_a_failed_score_row_keeps_the_row_in_ready_for_review(tmp_path, result):
    project, _, report, before, out = _close_with_row(
        tmp_path, f"| **{ROW_NAME}** | {result} | overall 61 |")

    assert "RESULT False" in out, out
    av._assert_not_moved(project, before)
    text = report.read_text(encoding="utf-8")
    assert "Paused: done not moved — the `Companion score` row is `☑ fail`" in text, text
    assert "; done not moved: the `Companion score` row is `☑ fail`" in text, text


def test_ac2_the_merge_gate_still_blocks_the_task_it_kept(tmp_path):
    project, checkout, head, env, task, report = av._passed(tmp_path)
    _add_row(checkout, f"| **{ROW_NAME}** | ☑ fail | overall 61 |")
    before = av._board_text(project)
    out = av._close(project, env, task, report, head)
    assert "RESULT False" in out, out
    av._assert_not_moved(project, before)

    done = subprocess.run(
        [sys.executable, str(project / ".claude" / "hooks" / "pre_bash_block_unsafe_merge.py")],
        input=json.dumps({"session_id": av.SESSION_ID, "tool_name": "Bash",
                          "tool_input": {"command": "git merge feat/t951"}}),
        capture_output=True, text=True, cwd=project, env=env, timeout=60)

    assert '"block"' in done.stdout, done.stdout + done.stderr
    # T400: the any-column check refuses first, before the Ready for Review read.
    assert task in done.stdout and "(T400)" in done.stdout, done.stdout + done.stderr


@pytest.mark.parametrize("line", [
    None,
    f"| **{ROW_NAME}** | ☐ pass / ☐ fail / ☐ N/A | [template text, a fail is named here] |",
    f"| **{ROW_NAME}** |  |  |",
    f"| **{ROW_NAME}** | ☐ N/A | the tool is not installed |",
    f"| **{ROW_NAME}** | ☑ N/A | the tool is not installed |",
    f"| **{ROW_NAME}** | ☑ pass | overall 86; no ☑ fail anywhere, report: /tmp/r.html |",
])
def test_ac3_any_other_spelling_of_the_row_still_moves_the_task(tmp_path, line):
    project, _, report, _, out = _close_with_row(tmp_path, line)

    assert "RESULT True" in out, out + report.read_text(encoding="utf-8")
    assert av._section_rows(av._board_text(project), "Ready for Review") == []


@pytest.mark.parametrize("first", ["☑ pass", "☐ pass / ☐ fail / ☐ N/A"])
def test_ac1_a_second_score_row_that_reads_fail_keeps_the_task(tmp_path, first):
    project, checkout, head, env, task, report = av._passed(tmp_path)
    _add_row(checkout, f"| **{ROW_NAME}** | {first} | the first run |")
    _add_row(checkout, f"| **{ROW_NAME}** | ☑ fail | the rerun |")
    before = av._board_text(project)

    out = av._close(project, env, task, report, head)

    assert "RESULT False" in out, out
    av._assert_not_moved(project, before)


def _close_split(tmp_path, main_line, report_line):
    """The report is a worktree's copy; the main checkout holds its own copy of the same review file."""
    project, _, head, env, task, report = av._passed(tmp_path)
    other = tmp_path / "wt-split"
    av._git(project, "worktree", "add", "-q", "--detach", str(other))
    (other / "tasks").mkdir(exist_ok=True)
    copy = other / "tasks" / report.name
    shutil.copy(report, copy)
    for checkout, line in ((project, main_line), (other, report_line)):
        if line is not None:
            _add_row(checkout, line)
    before = av._board_text(project)
    return project, copy, before, av._close(project, env, task, copy, head)


UNTICKED = f"| **{ROW_NAME}** | ☐ pass / ☐ fail / ☐ N/A | [template text] |"
FAILED = f"| **{ROW_NAME}** | ☑ fail | overall 61 |"
PASSED = f"| **{ROW_NAME}** | ☑ pass | overall 86 |"


@pytest.mark.parametrize("main_line, report_line", [
    (FAILED, None), (FAILED, UNTICKED), (FAILED, PASSED), (UNTICKED, FAILED), (None, FAILED),
])
def test_ac1_a_failed_row_in_either_copy_the_close_out_reads_keeps_the_task(tmp_path, main_line, report_line):
    project, copy, before, out = _close_split(tmp_path, main_line, report_line)

    assert "RESULT False" in out, out
    av._assert_not_moved(project, before)
    text = copy.read_text(encoding="utf-8")
    assert text.count("the `Companion score` row is `☑ fail`") == 2, text  # the result suffix and `Paused:`


@pytest.mark.parametrize("main_line, report_line", [(None, None), (PASSED, PASSED), (UNTICKED, PASSED)])
def test_ac3_two_copies_without_a_failed_row_still_move_the_task(tmp_path, main_line, report_line):
    project, copy, _, out = _close_split(tmp_path, main_line, report_line)

    assert "RESULT True" in out, out + copy.read_text(encoding="utf-8")
    assert av._section_rows(av._board_text(project), "Ready for Review") == []
