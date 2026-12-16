"""T427 — delivery-report shows the technical condition: each acceptance criterion, its tests, and
their result in a run the renderer makes itself with the project's own commands.

Each test builds a small project in tmp_path (a board, a guide, a review file, a pytest file), runs
`skills/delivery-report/render.py` as the skill does, and reads the page it wrote.
"""
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RENDER = ROOT / "skills" / "delivery-report" / "render.py"

GUIDE = """# TASK_GUIDE — T901: demo

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | Adding works | req |
| 2 | Subtracting works | req |
| 3 | Dividing by zero is refused | req |

## Evaluation & Acceptance

### Verification Command (exact, runnable)

```bash
# the demo tests
{command}
```

### Evidence (filled by reviewer at Stage 4/5)

> **Moved.** Filled by the reviewer at Stage 4/5 in `tasks/TASK_REVIEW_T901.md`.

## Demonstration

> **Moved.** See `tasks/TASK_REVIEW_T901.md`.
"""

REVIEW = """# TASK_REVIEW — T901

## Evidence

| Check | Result | Notes |
|---|---|---|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `tests/test_demo.py`: `test_sub_numbers` (AC2) |
| verify | ☑ pass | auto-run by hook |

## Demonstration

**BEFORE**: red run
**AFTER**: green run
**DELTA**: demo works
"""

TESTS = """
def test_ac1_add():
    assert 1 + 1 == 2

def test_sub_numbers():
    assert 2 - 1 == 0
"""


def _project(tmp_path, command="python3 -m pytest -q -p no:cacheprovider tests/test_demo.py"):
    (tmp_path / "PROJECT_KANBAN.md").write_text("# Board\n")
    (tmp_path / "tasks").mkdir()
    (tmp_path / "tests").mkdir()
    (tmp_path / "tasks" / "TASK_GUIDE_T901.md").write_text(GUIDE.format(command=command))
    (tmp_path / "tasks" / "TASK_REVIEW_T901.md").write_text(REVIEW)
    (tmp_path / "tests" / "test_demo.py").write_text(TESTS)
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", "add", "."], cwd=tmp_path, check=True)
    subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "init"],
                   cwd=tmp_path, check=True)
    return tmp_path


def _render(project, branch="feat-t901", *flags):
    env = dict(os.environ, CLAUDE_PROJECT_DIR=str(project))
    env.pop("PYTEST_ADDOPTS", None)
    result = subprocess.run(
        [sys.executable, str(RENDER), "T901", str(project / "tasks" / "TASK_GUIDE_T901.md"), branch,
         str(project / "reports"), *flags],
        cwd=project, env=env, capture_output=True, text=True, timeout=300)
    pages = sorted((project / "reports").glob("delivery-report_*.html"))
    return result, (pages[-1].read_text() if pages else "")


def _req_row(page, number):
    match = re.search(rf'<tr class="req req-(\w[\w-]*)"><td class="req-n">{number}</td>(.*?)</tr>', page, re.S)
    assert match, f"no Requirements row for AC {number}"
    return match.group(1), match.group(2)


def test_ac1_ac2_each_criterion_shows_its_tests_and_their_result(tmp_path):
    result, page = _render(_project(tmp_path))
    assert result.returncode == 0, result.stderr
    assert "Requirements" in page
    status1, row1 = _req_row(page, 1)
    status2, row2 = _req_row(page, 2)
    status3, row3 = _req_row(page, 3)
    assert status1 == "pass" and "test_ac1_add" in row1 and "Adding works" in row1
    assert status2 == "fail" and "test_sub_numbers" in row2      # mapped by the Evidence row (AC2)
    assert status3 == "none" and "no test mapped" in row3


def test_ac3_the_run_lines_show_command_exit_code_and_commit(tmp_path):
    project = _project(tmp_path)
    head = subprocess.run(["git", "rev-parse", "--short=8", "HEAD"], cwd=project,
                          capture_output=True, text=True).stdout.strip()
    _, page = _render(project)
    assert "python3 -m pytest -q -p no:cacheprovider tests/test_demo.py" in page
    assert re.search(r'class="run-rc[^"]*">1<', page)               # one test failed
    assert "1 failed, 1 passed" in page
    assert head in page


def test_ac3_comment_lines_do_not_run(tmp_path):
    _, page = _render(_project(tmp_path))
    assert page.count('<tr class="run">') == 1


def test_ac4_no_command_and_no_readiness_command_says_so(tmp_path):
    project = _project(tmp_path, command="# ci: skip — nothing to run")
    result, page = _render(project)
    assert result.returncode == 0, result.stderr
    assert "no test command found" in page
    assert _req_row(page, 1)[0] == "not-run"
    assert _req_row(page, 3)[0] == "none"


def test_ac5_a_failing_command_still_writes_the_page(tmp_path):
    result, page = _render(_project(tmp_path, command="false"))
    assert result.returncode == 0, result.stderr
    assert re.search(r'class="run-rc[^"]*">1<', page)
    assert _req_row(page, 1)[0] == "not-run"


def test_ac5_a_missing_program_is_a_fail_not_a_crash(tmp_path):
    result, page = _render(_project(tmp_path, command="no-such-program-t427 --x"))
    assert result.returncode == 0, result.stderr
    assert re.search(r'class="run-rc[^"]*">127<', page)


def test_ac5_a_timeout_is_a_fail(tmp_path):
    result, page = _render(_project(tmp_path, command="sleep 5"), "feat-t901", "--timeout", "1")
    assert result.returncode == 0, result.stderr
    assert "timed out after 1 s" in page


def test_ac5_no_run_runs_nothing(tmp_path):
    marker = tmp_path / "ran.txt"
    project = _project(tmp_path, command=f"touch {marker}")
    result, page = _render(project, "feat-t901", "--no-run")
    assert result.returncode == 0, result.stderr
    assert not marker.exists()
    assert "not run (--no-run)" in page
    assert _req_row(page, 1)[0] == "not-run"


def test_ac6_a_branch_with_a_slash_writes_a_dashed_file_name(tmp_path):
    result, page = _render(_project(tmp_path), "feat/t901-x", "--no-run")
    assert result.returncode == 0, result.stderr
    assert list((tmp_path / "reports").glob("delivery-report_feat-t901-x_*.html"))
    assert "feat/t901-x" in page


def test_ac7_command_output_and_criteria_are_escaped(tmp_path):
    project = _project(tmp_path, command="echo '<b>x</b> & y'")
    (project / "tasks" / "TASK_GUIDE_T901.md").write_text(
        GUIDE.format(command="echo '<b>x</b> & y'").replace("Adding works", "Adding <i>works</i> & more"))
    _, page = _render(project)
    assert "&lt;b&gt;x&lt;/b&gt; &amp; y" in page
    assert "Adding &lt;i&gt;works&lt;/i&gt; &amp; more" in page
    assert "<b>x</b>" not in page


# ── Round 2: the reviewer's findings (P1 1-3, P2 1 and 3, P3 1-3) ───────────────────────────────

import importlib.util

_spec = importlib.util.spec_from_file_location("t427_render", RENDER)
render_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(render_mod)


def test_p1_braces_in_command_output_are_shown_not_substituted(tmp_path):
    result, page = _render(_project(tmp_path, command="echo '{{NOPE}} {{TASK_ID}}'"))
    assert result.returncode == 0, result.stderr
    assert "{{NOPE}} {{TASK_ID}}" in page


def test_p1_render_is_one_pass_and_still_refuses_a_missing_slot():
    assert render_mod.render("{{A}}|{{B}}", {"A": "{{B}}", "B": "x"}) == "{{B}}|x"
    try:
        render_mod.render("{{A}}|{{C}}", {"A": "1"})
    except ValueError as err:
        assert "{{C}}" in str(err)
    else:
        raise AssertionError("a template slot with no value must be refused")


def test_p1_an_older_tasks_ac_test_does_not_map_onto_this_task(tmp_path):
    project = _project(tmp_path, command="python3 -m pytest -q -p no:cacheprovider tests/test_demo.py tests/test_old.py")
    (project / "tests" / "test_old.py").write_text("def test_ac3_from_an_older_task():\n    assert True\n")
    _, page = _render(project)
    status, row = _req_row(page, 3)
    assert status == "none" and "test_ac3_from_an_older_task" not in row


def test_p1_the_guides_files_to_change_names_own_test_files_too(tmp_path):
    project = _project(tmp_path, command="python3 -m pytest -q -p no:cacheprovider tests/test_more.py")
    (project / "tests" / "test_more.py").write_text("def test_ac3_divide():\n    assert True\n")
    guide = (project / "tasks" / "TASK_GUIDE_T901.md").read_text()
    (project / "tasks" / "TASK_GUIDE_T901.md").write_text(
        guide + "\n## Files to Change (Predicted)\n\n| File | Change |\n|---|---|\n| `tests/test_more.py` | new tests |\n")
    _, page = _render(project)
    assert _req_row(page, 3)[0] == "pass"


def test_p1_ac_in_a_class_name_maps():
    own = {"test_demo"}
    assert render_mod.requirement_status(2, set(), {"tests.test_demo.TestAc2::test_x": "pass"}, (), own)[0] == "pass"
    assert render_mod.requirement_status(2, set(), {"tests.test_demo.Test_ac2::test_x": "pass"}, (), own)[0] == "pass"
    assert render_mod.requirement_status(1, set(), {"tests.test_demo.TestAc12::test_x": "pass"}, (), own)[0] == "none"


def test_p2_a_test_def_inside_a_string_is_not_a_test(tmp_path):
    (tmp_path / "test_s.py").write_text('SRC = """\ndef test_ac1_fake():\n    pass\n"""\n\ndef test_real():\n    pass\n')
    assert render_mod.static_test_names(str(tmp_path), ["test_s.py"]) == {"test_real"}


def test_p2_the_readiness_fallback_supplies_the_command(tmp_path):
    project = _project(tmp_path, command="# nothing here")
    (project / "package.json").write_text('{"name": "x", "scripts": {"test": "echo node tests"}}')
    result, page = _render(project, "feat-t901", "--no-run")
    assert result.returncode == 0, result.stderr
    assert "npm test" in page and "scripts/project_readiness.py" in page


def test_p3_a_pipe_inside_code_or_escaped_stays_in_the_criterion():
    text = ("## Acceptance Criteria\n\n| # | Criterion | Traces |\n|---|---|---|\n"
            "| 1 | Accepts `a | b` pipes | r |\n| 2 | Escaped \\| bar works | r |\n")
    assert render_mod.parse_acceptance_criteria(text) == [(1, "Accepts `a | b` pipes"), (2, "Escaped | bar works")]


def test_p3_a_hash_hash_comment_inside_the_block_keeps_the_block():
    text = "### Verification Command\n\n```bash\n## first the unit tests\npytest -q tests/a.py\n```\n"
    assert render_mod.verification_lines(text) == ["pytest -q tests/a.py"]


def test_p3_a_bad_timeout_value_is_refused(tmp_path):
    project = _project(tmp_path)
    env = dict(os.environ, CLAUDE_PROJECT_DIR=str(project))
    result = subprocess.run([sys.executable, str(RENDER), "T901", str(project / "tasks" / "TASK_GUIDE_T901.md"),
                             "b", "--timeout", "soon"], cwd=project, env=env, capture_output=True, text=True)
    assert result.returncode == 2 and "--timeout" in result.stderr


# ── Round 3: the pin-tests row names older tasks' files; they are not this task's own ──────────

def test_r3_a_pin_row_file_is_not_an_own_test_file(tmp_path):
    project = _project(tmp_path, command="python3 -m pytest -q -p no:cacheprovider tests/test_demo.py tests/test_other.py")
    (project / "tests" / "test_other.py").write_text("def test_ac3_old():\n    assert True\n")
    guide = (project / "tasks" / "TASK_GUIDE_T901.md").read_text()
    (project / "tasks" / "TASK_GUIDE_T901.md").write_text(
        guide + "\n## Files to Change (Predicted)\n\n| File | Change |\n|---|---|\n"
        "| `src/calc.py` | add |\n| Pre-existing pin tests | `tests/test_other.py` (keep) |\n")
    _, page = _render(project)
    status, row = _req_row(page, 3)
    assert status == "none" and "test_ac3_old" not in row
