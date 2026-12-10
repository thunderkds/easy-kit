#!/usr/bin/env python3
"""T361 — a learning record states a general principle and when it applies; `self-review`
merges records that teach the same principle (`tasks/TASK_GUIDE_T361.md`).

Run with: python3 -m pytest tests/test_t361_general_principle.py -v
"""
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
FORMAT = ROOT / "templates" / "LEARNING-RECORD-FORMAT.md"
LEARN = ROOT / "skills" / "learn" / "SKILL.md"
COMPOUND = ROOT / "skills" / "compound" / "SKILL.md"
SELF_REVIEW = ROOT / "skills" / "self-review" / "SKILL.md"
CODEX_SKILL_CAP = 8192


def text(path):
    return path.read_text(encoding="utf-8")


def fenced_blocks(body):
    return re.findall(r"^```markdown\n(.*?)^```", body, re.MULTILINE | re.DOTALL)


def section(body, heading):
    """The text of one section, up to the next heading. A `---` line is no end: a step's YAML
    example holds it."""
    start = body.index(heading)
    rest = body[start + len(heading):]
    end = re.search(r"^#{1,4} Step |^#{2,3} ", rest, re.MULTILINE)
    return rest[: end.start()] if end else rest


@pytest.mark.parametrize("name", ["General principle", "Applies when"])
def test_ac1_the_format_requires_the_section(name):
    body = text(FORMAT)
    required = body[body.index("### Required Sections"):body.index("### Optional Section")]
    assert f"#### `## {name}`" in required


def test_ac1_the_example_and_the_stub_hold_both_sections_in_order():
    blocks = [b for b in fenced_blocks(text(FORMAT)) if "## Insight" in b]
    assert len(blocks) == 2, "the filled example and the blank stub"
    for block in blocks:
        heads = re.findall(r"^## .+$", block, re.MULTILINE)
        assert heads[:3] == ["## Insight", "## General principle", "## Applies when"]


def test_ac2_learn_requires_both_and_rejects_a_restated_incident():
    step = section(text(LEARN), "#### Step 5 — Write LR File")
    assert "`## General principle`" in step and "`## Applies when`" in step
    assert re.search(r"reject.*empty.*restates the incident", step, re.IGNORECASE | re.DOTALL)


@pytest.mark.parametrize("name", ["## The General Lesson", "## Applies When"])
def test_ac3_a_solutions_entry_keeps_both_sections(name):
    assert any(name in block for block in fenced_blocks(text(COMPOUND)))


def merge_step():
    return section(text(SELF_REVIEW), "### Merge records that teach one principle")


def test_ac4_two_or_more_records_get_one_proposal_written_only_on_approval():
    step = merge_step()
    assert "2 or more" in step
    assert "memory/learning-records/" in step and "`## General principle`" in step
    assert re.search(r"only (?:on|after) the user's approval", step)


def test_ac4_a_user_record_never_merges_with_a_project_record():
    assert re.search(r"same `type`", merge_step())


def test_ac5_a_merge_supersedes_and_deletes_nothing():
    step = merge_step()
    assert "superseded by LR-NNNN" in step
    assert re.search(r"[Nn]ever delete", step)


def test_ac4_a_run_with_nothing_new_still_reaches_the_merge_step():
    body = text(SELF_REVIEW)
    step_one = section(body, "### Step 1 - Pre")
    assert "Merge records that teach one principle" in step_one
    assert "Make no `Agent` call" in step_one


def test_ac6_self_review_stays_user_started_with_one_miner():
    body = text(SELF_REVIEW)
    assert "disable-model-invocation: true" in body
    assert "Never start a second miner" in body
    assert "Agent(" not in merge_step()


@pytest.mark.parametrize("path", [LEARN, SELF_REVIEW, COMPOUND], ids=lambda p: p.parent.name)
def test_ac6_each_skill_fits_the_codex_cap(path):
    assert len(path.read_bytes()) <= CODEX_SKILL_CAP


def test_ac4_fewer_than_two_records_get_no_proposal():
    assert re.search(r"[Ff]ewer than 2 .*no proposal", merge_step())


PRD = ROOT / "docs" / "prd" / "PRD_self-review.md"


def prd_row(fr):
    return next(l for l in text(PRD).splitlines() if l.startswith(f"| {fr} |"))


def test_prd_fr003_lets_only_the_merge_step_run_before_the_nothing_new_stop():
    row = prd_row("FR-003")
    assert "before any model call or Agent spawn" in row, "the nothing-new stop itself stays"
    assert "merge step" in row and "no Agent spawn" in row and "T361" in row


def test_prd_fr002_lets_the_merge_step_read_active_learning_records_only():
    row = prd_row("FR-002")
    assert "must not read `memory/event-trace/`" in row, "the review input rule itself stays"
    assert "memory/learning-records/" in row and "merge step" in row and "T361" in row
