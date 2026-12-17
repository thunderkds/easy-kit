"""T418 (upgrade 5): a task guide's file list is a starting guess; the acceptance criteria stay fixed.

  1  the guide template, Stage 3 and the implementer guide say the list is a starting guess and a file
     outside it needs an `Outside the list:` line with its reason
  2  the implementer never changes an acceptance criterion: a fix that needs one is a stop
  3  the reviewer checks each `Outside the list:` line and treats a changed criterion as a finding
  4  the out-of-list file is never added to `## Files to Change (Predicted)` (that list exempts a
     sensitive path from the ask), and the hook still reads that heading

Behavioural checks E1-E3 ran as agent probes (`tasks/TASK_REVIEW_T418.md`).
Run with: python3 -m pytest -q tests/test_t418_file_list_hypothesis.py
"""
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
TEMPLATE = REPO / "templates" / "TASK_GUIDE_template.md"
STAGES = REPO / "docs" / "claude-md" / "pipeline-stages.md"
IMPLEMENTER = REPO / "agents" / "implementer.md"
REVIEWER = REPO / "agents" / "reviewer.md"
HOOK = REPO / ".claude" / "hooks" / "pre_tool_sensitive_path.py"
MARK = "Outside the list:"


def text(path):
    return " ".join(path.read_text(encoding="utf-8").split())


def test_1_the_list_is_a_starting_guess_everywhere_it_is_stated():
    for path in (TEMPLATE, STAGES, IMPLEMENTER):
        assert "starting guess" in text(path), path
        assert MARK in text(path), path
    assert "touching only the predicted files" not in text(STAGES)
    assert "touching **only** the predicted" not in text(IMPLEMENTER)


def test_2_an_acceptance_criterion_never_changes_without_a_stop():
    body = text(IMPLEMENTER)
    assert "Never change an acceptance criterion" in body
    assert "STOP and ask" in body


def test_3_the_reviewer_checks_out_of_list_files_and_changed_criteria():
    body = text(REVIEWER)
    assert MARK in body
    assert "changed acceptance criterion" in body


def test_4_the_predicted_list_keeps_its_heading_and_is_not_widened():
    assert "## Files to Change (Predicted)" in text(TEMPLATE)
    assert "## Files to Change (Predicted)" in text(HOOK)
    assert "never add it to `## Files to Change (Predicted)`" in text(IMPLEMENTER)
