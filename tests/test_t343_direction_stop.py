"""T343: a business or direction change is a stop that stays (`tasks/TASK_GUIDE_T343.md`).

AC 1-2: `docs/claude-md/tracks.md` `### Stops that stay` lists it, says what counts and how it pauses.
AC 3: `skills/resolve-question/SKILL.md` says a Debate does not decide it.
AC 4: the earlier stops and hand-backs stay.

Run with: python3 -m pytest tests/test_t343_direction_stop.py -q -p no:cacheprovider
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
TRACKS = ROOT / "docs" / "claude-md" / "tracks.md"
SKILL = ROOT / "skills" / "resolve-question" / "SKILL.md"


def _section(heading):
    text = TRACKS.read_text(encoding="utf-8")
    m = re.search(rf"^### {re.escape(heading)}\n(.*?)(?=^##+ |\Z)", text, re.M | re.S)
    assert m, f"no `### {heading}` section"
    return m.group(1)


def _bullet():
    found = [b for b in re.split(r"\n(?=- |\S)", _section("Stops that stay"))
             if b.startswith("- ") and "business or direction change" in b]
    assert len(found) == 1, "one bullet must name the business or direction change"
    return " ".join(found[0].split())


def _definition():
    text = _section("Stops that stay")
    assert "**Business or direction change (T343).**" in text
    block = text.split("**Business or direction change (T343).**", 1)[1]
    return " ".join(block.split("The user answers in chat.", 1)[0].split())


def test_ac1_the_stop_says_what_counts_and_what_does_not():
    block = _definition()
    for phrase in ("`PRD.md`", "`STRATEGY.md`", "the direction you picked", "requirement",
                   "replace the approved direction", "drop, shrink or replace something you asked for",
                   "When the Supervisor cannot tell, it counts.", "These do not count",
                   "your own words on the task's row", "asks for nothing", "spelling",
                   "a technical choice", "new project", "a proposal only",
                   "Leaving out something you asked for counts",
                   "This stop wins over every other rule in this file", "`### Admin tag`",
                   "ask for by name",
                   "Asking for a feature does not ask to change a requirement, business rule or Out of Scope entry that the feature breaks: unless your words name that change, it counts.",
                   "This list is not the `RULE:` of a choice it leaves out"):
        assert phrase in block, phrase


def test_ac2_the_definition_says_how_it_pauses():
    block = _definition()
    for phrase in ("No rule, Citation, tie-breaker or Debate decides such a change",
                   "`Paused: unsure — direction change:", "puts the row in `### In Progress`",
                   "on the minimal track it adds the record and the row first", "PushNotification",
                   "`Paused: parked — …`", "No hook sees such a change"):
        assert phrase in block, phrase


def test_ac2_the_stop_says_which_tags_and_that_a_debate_does_not_decide_it():
    bullet = _bullet()
    for tag in ("`[auto]`", "`[ticket]`", "`[admin]`"):
        assert tag in bullet, bullet
    assert "no Debate decides it" in bullet, bullet


def test_ac2_the_admin_stops_paragraph_names_it():
    paragraphs = [p for p in _section("Admin tag").split("\n\n") if p.startswith("Stops:")]
    assert len(paragraphs) == 1
    assert "business or direction change" in " ".join(paragraphs[0].split()), paragraphs[0]


def test_ac3_the_resolve_question_skill_does_not_decide_it():
    skill = " ".join(SKILL.read_text(encoding="utf-8").split())
    assert "or it is a business or direction change (`tracks.md`), pause and ask." in skill


def test_ac4_the_earlier_stops_and_hand_backs_stay():
    stops = _section("Stops that stay")
    for phrase in ("a safety-hook block", "an action that deletes or overwrites data with no backup",
                   "the 4th Debate", "a paid action", "a login or secret",
                   "the step limit twice", "unsettled Debate"):
        assert phrase in stops, phrase
    admin = " ".join(_section("Admin tag").split())
    for phrase in ("`Approved by` on a new project", "the settings changes of row 5", "a `git pull`",
                   "the second `blocked` verify"):
        assert phrase in admin, phrase
