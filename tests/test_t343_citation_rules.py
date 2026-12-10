"""T343 fix round: the two Citation rules cut from `resolve-question` live in a reference file.

Commit 005178e3 cut "A remembered file is not a Citation; open it." and "Never answer from
memory in its place." from `skills/resolve-question/SKILL.md` to fit the new business-or-
direction-change sentence under the 8192-byte cap that Codex applies to a skill body. The
rules are restored in `references/cite.md`, which the body points to; the cap is pinned here
so the next edit fails loudly instead of dropping the skill from `.codex/skills/` in silence.
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "resolve-question" / "SKILL.md"
CITE = ROOT / "skills" / "resolve-question" / "references" / "cite.md"
CODEX_SKILL_BODY_CAP = 8192


def test_the_cut_citation_rules_are_restored_in_the_reference_file():
    text = CITE.read_text(encoding="utf-8")
    assert "A remembered file is not a Citation; open it." in text
    assert "Never answer from memory in place of the HITL message (step 5)." in text


def test_the_citation_check_step_points_at_the_reference_file():
    body = SKILL.read_text(encoding="utf-8")
    step = body.split("#### 2. Citation check", 1)[1].split("#### 3", 1)[0]
    assert "`references/cite.md`" in step, step
    # the definition itself stays in the body, so Codex keeps reading it
    assert "opened this session" in step, step


def test_the_skill_body_stays_under_the_codex_cap():
    size = len(SKILL.read_text(encoding="utf-8").encode("utf-8"))
    assert size <= CODEX_SKILL_BODY_CAP, (
        f"SKILL.md is {size} bytes, over the {CODEX_SKILL_BODY_CAP}-byte Codex skill-body cap: "
        "move text into references/ instead of trimming a rule"
    )
