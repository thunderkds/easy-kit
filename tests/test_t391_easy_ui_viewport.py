"""T391: `ux-evaluate` never sends the 375px screenshot to easy-ui, which drives one desktop viewport."""
import re
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent / "skills" / "ux-evaluate" / "SKILL.md"


def _easy_ui_line() -> str:
    lines = [l for l in SKILL.read_text(encoding="utf-8").splitlines() if "easy-ui" in l]
    assert len(lines) == 1, lines
    return lines[0]


def test_t391_easy_ui_method_says_one_desktop_viewport_and_no_375_image():
    line = _easy_ui_line()
    assert re.search(r"one desktop viewport", line), line
    assert "no 375 image" in line, line


def test_t391_easy_ui_image_counts_as_1280_only_at_that_width():
    line = _easy_ui_line()
    assert "counts as 1280 only if `window.innerWidth` is 1280" in line, line
