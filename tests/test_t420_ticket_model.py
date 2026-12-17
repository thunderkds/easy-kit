"""T420: a ticket names its session model when it is created (`scripts/ticket_model.py`).

  1  a default model from Complexity and Risk, which the owner may override
  2  the start command carries that model (`claude --model <id>`); `check` tells a session that
     runs on another model
  3  the existing "Analysis model" notes on board rows count as the field

Run with: python3 -m pytest -q tests/test_t420_ticket_model.py
"""
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts" / "ticket_model.py"
FABLE, OPUS, SONNET = "claude-fable-5-2", "claude-opus-5-5", "claude-sonnet-5-5"

GUIDE = """# TASK_GUIDE — T950: Fixture
**Date**: 2026-12-16
**Complexity Level**: {c}
**Risk Level**: {r}
**Priority**: P1
{model}**Assigned agent**: common-infrastructure
"""


def run(*args, cwd=None):
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True,
                          cwd=cwd)


def guide(tmp_path, c="C1", r="Low", model=""):
    path = tmp_path / "TASK_GUIDE_T950.md"
    path.write_text(GUIDE.format(c=c, r=r, model=model), encoding="utf-8")
    return str(path)


@pytest.mark.parametrize("c,r,want", [
    ("C0", "Low", SONNET), ("C1", "Low", SONNET),
    ("C2", "Low", OPUS), ("C1", "Medium", OPUS), ("C2", "Medium", OPUS),
    ("C3", "Low", FABLE), ("C1", "High", FABLE), ("C3", "High", FABLE)])
def test_1_default_from_complexity_and_risk(c, r, want):
    done = run("pick", "--complexity", c, "--risk", r)
    assert done.returncode == 0 and done.stdout.strip() == want


def test_1_owner_override_wins():
    done = run("pick", "--complexity", "C3", "--risk", "High", "--override", SONNET)
    assert done.stdout.strip() == SONNET


def test_1_unknown_override_is_refused():
    assert run("pick", "--complexity", "C1", "--risk", "Low", "--override", "gpt-4").returncode == 2


def test_1_the_guide_field_overrides_the_labels(tmp_path):
    path = guide(tmp_path, "C3", "High", f"**Model**: `{SONNET}`\n")
    assert run("of", path).stdout.strip() == SONNET


def test_1_a_guide_without_the_field_falls_back_to_the_labels(tmp_path):
    assert run("of", guide(tmp_path, "C2", "Medium")).stdout.strip() == OPUS


def test_2_start_command_carries_the_model(tmp_path):
    done = run("start", guide(tmp_path, "C1", "High"))
    assert done.returncode == 0
    assert done.stdout.strip() == f'claude --model {FABLE} "Work ticket T950"'


def test_2_check_passes_on_the_same_model(tmp_path):
    assert run("check", guide(tmp_path), "--running", SONNET).returncode == 0


def test_2_check_tells_a_session_on_another_model(tmp_path):
    done = run("check", guide(tmp_path), "--running", FABLE)
    assert done.returncode == 1
    assert SONNET in done.stdout and FABLE in done.stdout


BOARD = """# PROJECT_KANBAN.md

### Todo
- [ ] **T951** — row | common-infrastructure | C1 | Risk: Low | P1 | Analysis model: Fable (`claude-fable-5-2`) | Track: extended
- [ ] **T952** — row | common-infrastructure | C2 | Risk: High | P1 | Model: `claude-sonnet-5-5`
- [ ] **T953** — row | common-infrastructure | C2 | Risk: Medium | P1
"""


@pytest.mark.parametrize("tid,want", [("T951", FABLE), ("T952", SONNET), ("T953", OPUS)])
def test_3_board_rows_analysis_model_notes_count_as_the_field(tmp_path, tid, want):
    (tmp_path / "PROJECT_KANBAN.md").write_text(BOARD, encoding="utf-8")
    done = run("of", tid, cwd=tmp_path)
    assert done.returncode == 0 and done.stdout.strip() == want


def test_3_unknown_ticket_is_an_error(tmp_path):
    (tmp_path / "PROJECT_KANBAN.md").write_text(BOARD, encoding="utf-8")
    assert run("of", "T999", cwd=tmp_path).returncode == 2


def test_template_and_to_issues_name_the_field():
    assert "**Model**:" in (REPO / "templates" / "TASK_GUIDE_template.md").read_text()
    assert "Model:" in (REPO / "skills" / "to-issues" / "SKILL.md").read_text()


# ── review round 1 ───────────────────────────────────────────────────────────────────────────
def board_and_guide(tmp_path, guide_model):
    (tmp_path / "PROJECT_KANBAN.md").write_text(
        "- [ ] **T960** — row | agent | C3 | Risk: High | P1\n", encoding="utf-8")
    (tmp_path / "tasks").mkdir()
    (tmp_path / "tasks" / "TASK_GUIDE_T960.md").write_text(
        GUIDE.format(c="C3", r="High", model=guide_model), encoding="utf-8")


def test_r1_p1_a_ticket_id_reads_the_guide_field_first(tmp_path):
    board_and_guide(tmp_path, f"**Model**: `{SONNET}`\n")
    done = run("start", "T960", cwd=tmp_path)
    assert done.stdout.strip() == f'claude --model {SONNET} "Work ticket T960"'


def test_r1_p1_a_guide_without_the_field_keeps_the_labels(tmp_path):
    board_and_guide(tmp_path, "")
    assert run("of", "T960", cwd=tmp_path).stdout.strip() == FABLE


def test_r1_p2_the_ticket_id_comes_from_the_file_name(tmp_path):
    path = tmp_path / "TASK_GUIDE_T970.md"
    path.write_text("# guide for T123\n**Complexity Level**: C1\n**Risk Level**: Low\n", encoding="utf-8")
    assert run("start", str(path)).stdout.strip() == f'claude --model {SONNET} "Work ticket T970"'


def test_r1_p2_no_ticket_id_is_exit_2(tmp_path):
    path = tmp_path / "guide.md"
    path.write_text("**Complexity Level**: C1\n**Risk Level**: Low\n", encoding="utf-8")
    assert run("start", str(path)).returncode == 2


def test_r1_p3_context_suffix_is_the_same_model(tmp_path):
    assert run("check", guide(tmp_path), "--running", SONNET + "[1m]").returncode == 0


def test_r1_p3_lowercase_ticket_id(tmp_path):
    board_and_guide(tmp_path, "")
    assert run("of", "t960", cwd=tmp_path).stdout.strip() == FABLE
    assert run("of", "t999", cwd=tmp_path).returncode == 2
