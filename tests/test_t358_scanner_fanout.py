"""T358: `resolve-question` Scanner fan-out scales with Risk (Low 2, Medium 3, High 5).

The Debate's Advocate counts do not change: they are the user's ruling (T180 D7).
"""
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / "skills" / "resolve-question"
SKILL = SKILL_DIR / "SKILL.md"
SCANNER_REF = SKILL_DIR / "references" / "scanner.md"


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text)


def _skill() -> str:
    return SKILL.read_text(encoding="utf-8")


def _section(heading: str) -> str:
    m = re.search(rf"^#### {re.escape(heading)}$(.*?)(?=^#### |^---$|\Z)", _skill(), re.M | re.S)
    assert m, f"no section {heading!r}"
    return m.group(1)


# AC 1 -------------------------------------------------------------------------------------
def test_ac1_scanner_count_follows_risk():
    body = _norm(_section("3. Scan"))
    assert "By the task's Risk: Low, 2; Medium, 3; High, 5" in body
    assert "3 for a Medium/High risk task" not in body


def test_ac1_description_names_the_new_range():
    description = re.search(r"^description: (.*)$", _skill(), re.M).group(1)
    assert "2-5 read-only Scanners" in description


# AC 2 -------------------------------------------------------------------------------------
def test_ac2_five_starting_areas_and_who_starts_each():
    body = _section("3. Scan")
    areas = re.findall(r"^- \((\w)\) ([^\n]+)", body, re.M)
    assert [letter for letter, _ in areas] == ["a", "b", "c", "d", "e"]
    text = dict(areas)
    assert text["c"].startswith("history, Medium and High")
    assert text["d"].startswith("tests, High only") and "`.claude/hooks/tests/`" in text["d"]
    assert text["e"].startswith("memory records, High only")
    assert "`memory/decisions.md` first" in text["e"]


def test_ac2_low_risk_keeps_full_code_and_docs_areas():
    body = _section("3. Scan")
    for area in ("`scripts/`", "`.claude/hooks/`", "`skills/*/scripts/`", "`docs/`", "`memory/`",
                 "`templates/`", "`agents/`", "`site/`"):
        assert area in body, area


# AC 3 -------------------------------------------------------------------------------------
def test_ac3_a_cited_contrary_answer_blocks_acceptance():
    body = _norm(_section("4. Judge"))
    assert "≥2 Scanners agree" in body
    assert "no Scanner cites a contrary answer" in body
    assert '"not found" is not contrary' in body


# AC 4 -------------------------------------------------------------------------------------
def test_ac4_hitl_message_lists_every_scanner_that_ran():
    body = _section("4. Judge")
    assert "Scanner (<letter>): <finding + Citations, or \"not found\">" in body
    assert "one line per Scanner that ran" in _norm(body)
    assert "Scanner (b):" not in body


# AC 5 -------------------------------------------------------------------------------------
def test_ac5_advocate_counts_are_unchanged():
    body = _norm(_section("Debate (auto mode only)"))
    assert "Low, none (decide, log why); Medium, 2; High, 3" in body
    hook = (ROOT / ".claude" / "hooks" / "stop_auto_mode_check.py").read_text(encoding="utf-8")
    assert 'ADVOCATES_BY_RISK = {"Medium": 2, "High": 3}' in hook


# AC 6 -------------------------------------------------------------------------------------
def test_ac6_scanner_template_lives_in_references():
    assert SCANNER_REF.is_file()
    template = re.search(r"```\n(.*?)```", SCANNER_REF.read_text(encoding="utf-8"), re.S).group(1)
    assert "{question}" in template and "{area}" in template
    assert "Start in this area: {area}." in template
    assert "`references/scanner.md`" in _skill()
    assert "Read-only search. Answer from the repository" not in _skill()


def test_ac6_skill_stays_under_the_codex_cap():
    assert SKILL.stat().st_size <= 8192


# AC 7 -------------------------------------------------------------------------------------
@pytest.mark.parametrize("name", ["PROJECT_SPEC.md", "site/docs.html"])
def test_ac7_no_live_doc_keeps_the_old_counts(name):
    text = (ROOT / name).read_text(encoding="utf-8")
    assert "3 for a Medium/High risk task" not in text
    assert "2-3 read-only Scanners" not in text


def test_ac7_glossary_names_the_five_areas():
    spec = (ROOT / "PROJECT_SPEC.md").read_text(encoding="utf-8")
    row = next(line for line in spec.splitlines() if line.startswith("| Scanner |"))
    assert "tests" in row and "memory records" in row
    assert "Low risk starts 2, Medium 3, High 5" in row
