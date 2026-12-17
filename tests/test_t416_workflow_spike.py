"""T416 (upgrade 3): the dynamic-workflow spike failed C1, C3 and C4, so Stage 3 keeps `Agent()`.

Run with: python3 -m pytest -q tests/test_t416_workflow_spike.py
"""
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
DDR = REPO / "docs" / "ddr" / "0012-no-dynamic-workflow-for-parallel-tasks.md"


def test_the_ddr_records_the_rejection_and_each_check():
    text = DDR.read_text(encoding="utf-8")
    assert "**Status**: Accepted" in text and "Rejected." in text
    for check in ("C1 guide check", "C2 trace", "C3 step limit", "C4 reviewer record"):
        assert check in text, check
    assert "## Revisit if" in text


def test_stage_3_keeps_agent_spawns_for_ticket_work():
    text = (REPO / "docs" / "claude-md" / "pipeline-stages.md").read_text(encoding="utf-8")
    assert "Never start a ticket's implementer or reviewer from a dynamic workflow" in text
    assert "DDR-0012" in text
