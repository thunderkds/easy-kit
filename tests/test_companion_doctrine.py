"""T193: the doctrine and glossary for the two optional Stage 4 tools (`score`, `ui-test`).

Each test names the Acceptance Criterion of `tasks/TASK_GUIDE_T193.md` it covers.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AGENTS = ROOT / "AGENTS.md"
PIPELINE = ROOT / "docs" / "claude-md" / "pipeline-stages.md"
SPEC = ROOT / "PROJECT_SPEC.md"
FLOOR = "overall ≥ 80"


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _stage4() -> str:
    text = _read(PIPELINE)
    start = text.index("## Stage 4: Review")
    return text[start:text.index("## Stage 5", start)]


def _step(name: str) -> str:
    """The optional Stage 4 step that invokes `name`, up to the next numbered step."""
    stage = _stage4()
    for block in re.split(r"(?m)^(?=\d[a-z]?\. \*\*)", stage):
        if f'Skill({{ skill: "{name}" }})' in block:
            return _norm(block)
    raise AssertionError(f"no Stage 4 step invokes {name}")


def _glossary_row(term: str) -> str:
    rows = [line for line in _read(SPEC).splitlines() if re.match(rf"\|\s*{re.escape(term)}\s*\|", line)]
    assert len(rows) == 1, (term, len(rows))
    return rows[0]


def required_claims(text: str) -> list[str]:
    """Sentences that make `score`, `ui-test` or their tools mandatory."""
    out = []
    for sentence in re.split(r"(?<=[.!?;])\s+|\n", text):
        s = sentence.lower()
        if not re.search(r"`score`|skill: \"score\"|ui-test|easy-ui|easy-verifier|companion score|\b(?:both|either) tools?\b", s):
            continue
        if re.search(r"\boptional\b|\bnot required\b|\bnever required\b|\bno dependency\b", s):
            continue
        if re.search(r"\brequired\b|\bmandatory\b|\bmust (?:be )?(?:run|use|install)|cannot reach done|\bneeds? \S+ before done", s):
            out.append(sentence)
    return out


def test_ac1_agents_md_stays_within_its_line_caps():
    assert len(_read(AGENTS).splitlines()) <= 196  # the ratchet in test_vital_slice.py; guide cap 200


def test_ac2_stage4_bullet_names_both_as_optional_and_points_at_the_doctrine():
    bullet = [line for line in _read(AGENTS.parent / "docs" / "claude-md" / "supervisor-rules.md").splitlines()  # T414: moved word for word to docs/claude-md/supervisor-rules.md
              if line.startswith("- **Stage 4** (Review)")]
    assert len(bullet) == 1
    line = bullet[0]
    assert 'optional `Skill({ skill: "score" })` and `Skill({ skill: "ui-test" })`' in line
    assert "`docs/claude-md/pipeline-stages.md`" in line


def test_ac3_each_tool_is_a_numbered_optional_step_with_what_it_needs():
    score, ui = _step("score"), _step("ui-test")
    for step in (score, ui):
        assert re.match(r"\d[a-z]?\. \*\*[^*]+\*\* \(optional", step), step[:80]
        assert "is skipped, never waited for" in step
    assert "easy-verifier" in score and "MCP" in score and "CLI" in score and "`☑ N/A`" in score
    assert "http://localhost:8765/health" in ui and "`ui_*` tools" in ui
    assert "UI / Design Acceptance Criteria" in ui and "writes no row" in ui


def test_ac3_the_older_step_numbers_did_not_move():
    stage = _stage4()
    for head in ("0. **Reviewer spawn**", "5. **Evidence Gate**", "6. **HTML Report**", "7. Address all findings"):
        assert head in stage, head


def test_ac4_floor_and_change_risk_rule():
    step = _step("score")
    assert FLOOR in step
    assert "a failing `change_risk` rule fails the row whatever `overall` says" in step


def test_ac5_binding_only_when_run_in_one_sentence():
    assert ("A tool that ran is binding and its `fail` stops the merge, while a tool nobody ran means no stop "
            "and no dependency.") in _norm(_stage4())


def test_ac4_the_gate_limit_is_stated_truthfully():
    stage = _norm(_stage4())
    # T390: repointed. Close-out holds a failed row; the gate check on a merged branch moved to T400.
    # T400: the score row is read in any column; the `UI:` rows keep the Ready for Review read.
    assert "The merge gate enforces only a ticked `fail`: a blank, absent or `N/A` row never blocks it." in stage
    assert ("A Companion score `fail`, in any score row on the merged or pushed ref, in the main checkout or in "
            "the task's own worktree, refuses that merge or push whatever column the task is in (T400).") in stage
    assert "A `UI:` row `fail` refuses it only while the task is in Ready for Review." in stage
    assert "Auto close-out does not move a task to Done when its Companion score row reads a ticked `fail`" in stage
    assert "in the report's folder or in the first such row of the copy the merge gate reads" in stage
    tracks = _norm(_read(ROOT / "docs" / "claude-md" / "tracks.md"))
    assert ("A Companion score row ticked `fail` also keeps the row (T390), in the report's folder or in the first "
            "score row of the copy the merge gate reads (main checkout first)") in tracks
    assert "Never merge a task while one of these rows reads `fail`, and never move it to Done" in stage
    assert "this enforces the Stage 5 sentence" not in stage


def test_ac3_ui_test_names_all_its_preconditions():
    step = _step("ui-test")
    assert "a target URL that answers" in step and "at least one of the three rows still open" in step


def test_sc2_no_task_guide_sets_its_own_floor():
    own_floor = re.compile(r"(?im)^[^a-z\n]*floor[^a-z\n]*:")
    assert own_floor.search("**Floor**: 70")
    set_by = [p.name for p in sorted((ROOT / "tasks").glob("TASK_GUIDE_*.md")) if own_floor.search(_read(p))]
    assert set_by == []


def test_ac6_a_task_guide_never_names_its_own_floor():
    assert "A `TASK_GUIDE` may never name its own floor." in _norm(_stage4())


def test_ac6_the_guide_template_has_no_floor_field():
    assert not re.search(r"(?im)^\W*floor\W*:", _read(ROOT / "templates" / "TASK_GUIDE_template.md"))


def test_ac7_glossary_companion_score():
    row = _glossary_row("Companion score")
    assert "Evidence row" in row and "80" in row and "optional" in row.lower()
    assert "evaluate gate" not in row


def test_ac8_glossary_evaluate_gate_is_not_the_kits_gate():
    row = _glossary_row("evaluate gate")
    assert "easy-verifier" in row and "cannot decide" in row
    assert "not the kit's Evidence Gate and not the merge gate" in row


def test_ac9_nothing_says_a_tool_is_required():
    text = "\n".join([_read(AGENTS), _stage4(), _glossary_row("Companion score"), _glossary_row("evaluate gate")])
    assert required_claims(text) == []


def test_ac9_the_check_is_not_vacuous():
    assert required_claims("The `score` skill is mandatory at Stage 4.")
    assert required_claims("A task cannot reach Done without ui-test.")
    assert required_claims("Both tools are required.")
    assert required_claims("Every UI task needs ui-test before Done.")
    assert not required_claims("`score` is optional and not required.")
