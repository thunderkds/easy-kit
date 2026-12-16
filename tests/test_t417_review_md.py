"""T417 (upgrade 4): `REVIEW.md` gives the built-in `/code-review` the kit's review rules.

  1  it exists at the repo root and points at the naming table instead of copying it
  2  its severity scale is the kit skill's, row for row (no drift between the two)
  3  it names the checks the kit's review adds: tests for the change, stale references,
     `Outside the list:` lines (T418), secrets
  4  the kit's own `code-review` skill is unchanged in what it requires (D1 was not measured)

D2 (a seeded naming mistake is flagged) ran as an agent probe; see `tasks/TASK_REVIEW_T417.md`.
Run with: python3 -m pytest -q tests/test_t417_review_md.py
"""
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
REVIEW = REPO / "REVIEW.md"
SKILL = REPO / "skills" / "code-review" / "SKILL.md"
NAMING = "docs/claude-md/code-naming-conventions.md"


def severity_rows(text):
    return re.findall(r"^\| \*\*(P[0-3])\*\* \| ([^|]+) \|", text, re.M)


def test_1_review_md_points_at_the_naming_table():
    text = REVIEW.read_text(encoding="utf-8")
    assert NAMING in text and (REPO / NAMING).exists()
    assert "calculateTotal" not in text  # pointed at, not copied


def test_2_severity_scale_matches_the_skill_row_for_row():
    ours = severity_rows(REVIEW.read_text(encoding="utf-8"))
    theirs = severity_rows(SKILL.read_text(encoding="utf-8"))
    assert len(theirs) == 4 and ours == theirs


def test_3_names_the_kit_checks():
    text = REVIEW.read_text(encoding="utf-8")
    for phrase in ("test", "stale", "Outside the list:", "secret"):
        assert phrase.lower() in text.lower(), phrase


def test_4_the_kit_skill_still_runs_every_persona():
    text = SKILL.read_text(encoding="utf-8")
    for persona in ("correctness-reviewer", "testing-reviewer", "maintainability-reviewer",
                    "standards-reviewer"):
        assert persona in text
