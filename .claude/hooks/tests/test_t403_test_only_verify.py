#!/usr/bin/env python3
"""T403 (folded into T404) — a test-only task reaches a real PASS or FAIL from the auto verify run.

A branch that changed only test files (and docs-only files such as its review) used to get a SKIP
from the headless run. The hook took that SKIP as a pass only for docs-only paths, and that list
held `test_*.py` but never `conftest.py`, a `.sh` file, `tests/lib/` or a helper. Rule A (the user,
2026-11-30): a test-only diff is its own class. The `/verify` request names every changed test file
and asks for PASS or FAIL by exit code; a SKIP on it was `blocked` (since T423 the hook runs the tests).

  AC 1  any file under `tests/` or `.claude/hooks/tests/` (`conftest.py` too) is a test path
  AC 2  the request names each changed test file and asks for PASS or FAIL by exit code
  AC 3  a SKIP on a test-only branch is never a docs-only `skip-pass`; no test path is docs-only any more
        (T423, the owner's T415 item 1 of 2026-12-12, replaced "stays `blocked`": the hook now runs the
        changed tests itself, `test_t423_verify_run.py`; the SKIP itself is still never a pass)
  AC 4  one changed file that is neither a test path nor docs-only -> not test-only
  AC 5  `docs/claude-md/tracks.md` names the class

Every git repo and `claude` here is constructed; the real `claude` never runs.
"""
import os
import sys
from pathlib import Path

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = Path(HERE).resolve().parents[2]
sys.path.insert(0, HERE)
sys.path.insert(0, str(REPO / "tests"))
sys.path.insert(0, str(REPO / ".claude" / "hooks" / "lib"))
import test_auto_verify as tav  # noqa: E402  (module only: its tests are not re-collected)
import verify_record as vr  # noqa: E402

TRACKS = REPO / "docs" / "claude-md" / "tracks.md"
SKIP = tav._verdict_output("**Verdict:** SKIP")
PASS = tav._verdict_output("**Verdict:** PASS")


def _commit(checkout, rel, text="x\n", link=None, delete=False):
    path = Path(checkout) / rel
    if delete:
        path.unlink()
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        if link:
            os.symlink(link, path)
        else:
            path.write_text(text, encoding="utf-8")
    tav._git(checkout, "add", "-A")
    tav._git(checkout, "commit", "-qm", f"change {rel}")


def _branch(tmp_path, changes=(), links=()):
    project, checkout = tav._project(tmp_path, worktree=True)
    for rel in changes:
        _commit(checkout, rel)
    for rel, target in links:
        _commit(checkout, rel, link=target)
    return project, str(checkout), tav._git(checkout, "rev-parse", "HEAD")


def _run(tmp_path, changes, output=SKIP):
    """The real Stop hook on a task branch with `changes` committed. Returns (ask, (result, notes))."""
    project, checkout = tav._project(tmp_path, worktree=True)
    for rel in changes:
        _commit(checkout, rel)
    stub_dir, calls = tav._stub(tmp_path, output=output)
    tav._stop(project, tav._env(tmp_path, project, stub_dir))
    row = tav._wait_row(checkout)
    [call] = tav._calls(calls)
    assert call["argv"][0] == "-p"
    return call["argv"][1], row


# ── AC 1 ───────────────────────────────────────────────────────────────────────────────────────
TEST_PATHS = ["tests/conftest.py", ".claude/hooks/tests/conftest.py", "tests/test_x.py", "tests/helper.py",
              "tests/cwd_guard.py", "tests/lib/pty.sh", "tests/test_setup.sh", "tests/fixtures/x.json",
              ".claude/hooks/tests/merge_gate_guard.py", ".claude/hooks/tests/test_y.py"]


@pytest.mark.parametrize("path", TEST_PATHS)
def test_ac1_a_file_under_a_test_dir_is_a_test_path(path):
    assert vr.test_path(path) is True, path


@pytest.mark.parametrize("path", ["Tests/x.py", "tests", "scripts/test_x.py", ".claude/hooks/x.py",
                                  "tests/../scripts/x.py", "tests/a b.py", "/tests/x.py", ""])
def test_ac1_anything_else_is_not_a_test_path(path):
    assert vr.test_path(path) is False, path


def test_ac1_test_only_change_lists_the_changed_test_files_sorted(tmp_path):
    _, checkout, head = _branch(tmp_path, ["tests/conftest.py", "tests/test_b.py", "tests/lib/pty.sh",
                                           "docs/note.md"])
    assert vr.test_only_change(checkout, head) == ["tests/conftest.py", "tests/lib/pty.sh", "tests/test_b.py"]


def test_ac1_a_deleted_test_file_is_still_a_test_only_change(tmp_path):
    project, checkout = tav._project(tmp_path, worktree=True)
    _commit(project, "tests/test_gone.py")  # on `main`, in the main checkout
    tav._git(checkout, "rebase", "-q", "main")
    _commit(checkout, "tests/test_gone.py", delete=True)
    head = tav._git(checkout, "rev-parse", "HEAD")
    assert vr.test_only_change(str(checkout), head) == ["tests/test_gone.py"]


# ── AC 2 ───────────────────────────────────────────────────────────────────────────────────────
def test_ac2_the_request_names_each_changed_test_file_and_asks_by_exit_code(tmp_path):
    ask, _ = _run(tmp_path, ["tests/conftest.py", "tests/test_b.py", ".claude/hooks/tests/test_c.sh"])
    assert ask.startswith(f"/verify {tav.TASK} ")
    for path in ("tests/conftest.py", "tests/test_b.py", ".claude/hooks/tests/test_c.sh"):
        assert path in ask, path
    assert "python3 -B -m pytest tests/test_b.py" in ask
    assert "bash .claude/hooks/tests/test_c.sh" in ask
    assert "PASS or FAIL" in ask and "exit code" in ask and "SKIP is not an answer" in ask


@pytest.mark.parametrize("path, root", [("tests/conftest.py", "tests/"), ("tests/cwd_guard.py", "tests/"),
                                        (".claude/hooks/tests/merge_gate_guard.py", ".claude/hooks/tests/"),
                                        ("tests/lib/pty.sh", "tests/")])
def test_ac2_a_file_that_is_not_a_test_itself_asks_for_its_whole_test_dir(tmp_path, path, root):
    ask, _ = _run(tmp_path, [path])
    assert path in ask
    assert f"python3 -B -m pytest {root}" in ask


def test_ac2_the_run_commands_are_deduplicated_and_in_path_order():
    assert vr.test_run_commands(["tests/conftest.py", "tests/helper.py", "tests/test_a.py"], exists=lambda p: True) == [
        "python3 -B -m pytest tests/", "python3 -B -m pytest tests/test_a.py"]


def test_ac2_a_deleted_test_file_asks_for_its_whole_test_dir():
    assert vr.test_run_commands(["tests/test_gone.py"], exists=lambda p: False) == ["python3 -B -m pytest tests/"]


def test_ac2_a_pass_answer_on_a_test_only_branch_is_a_pass(tmp_path):
    _, (result, notes) = _run(tmp_path, ["tests/conftest.py"], output=PASS)
    assert result == "☑ pass", (result, notes)


# ── AC 3 ───────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("changes", [["tests/conftest.py"], ["tests/test_x.py"], ["tests/fixtures/x.json"],
                                     [".claude/hooks/tests/test_y.py", "docs/note.md"]])
def test_ac3_a_skip_on_a_test_only_branch_is_never_a_skip_pass(tmp_path, changes):
    """T423 moved this pin: a SKIP here was `blocked`; now the hook runs the changed tests, so the
    row says what they did (a bare `x` file is no valid test, and a dir with no test exits 5, so
    these runs end `fail`), and never the docs-only `skip (no runtime surface: …)` pass."""
    _, (result, notes) = _run(tmp_path, changes)
    assert result == "☑ fail" and "pass" not in notes.lower(), (result, notes)
    assert "no runtime surface" not in notes and "tests run by hook did not all exit 0" in notes, notes


@pytest.mark.parametrize("path", TEST_PATHS)
def test_ac3_no_test_path_is_docs_only(path):
    assert vr.docs_only_path(path) is False, path


# ── AC 4 ───────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("other", ["scripts/x.py", ".claude/hooks/x.py", "skills/x/SKILL.md", "AGENTS.md"])
def test_ac4_one_runtime_file_makes_the_branch_not_test_only(tmp_path, other):
    _, checkout, head = _branch(tmp_path, ["tests/conftest.py", other])
    assert vr.test_only_change(checkout, head) == []


def test_ac4_a_docs_only_branch_is_not_test_only(tmp_path):
    _, checkout, head = _branch(tmp_path, ["docs/note.md"])
    assert vr.test_only_change(checkout, head) == []


def test_ac4_a_symlink_under_a_test_dir_is_not_test_only(tmp_path):
    _, checkout, head = _branch(tmp_path, links=[("tests/test_link.py", "../.claude/hooks/x.py")])
    assert vr.test_only_change(checkout, head) == []


def test_ac4_any_git_doubt_is_not_test_only(tmp_path):
    _, checkout, head = _branch(tmp_path, ["tests/conftest.py"])
    assert vr.test_only_change(checkout, "not-a-sha") == []
    assert vr.test_only_change(str(tmp_path / "nowhere"), head) == []


def test_ac4_a_mixed_branch_keeps_the_shell_suite_request(tmp_path):
    ask, _ = _run(tmp_path, ["tests/test_x.sh", "scripts/x.py"])
    assert "bash tests/test_x.sh" not in ask  # the T368 wording names the suite, not a command list
    assert "tests/test_x.sh" in ask and "scripts/x.py" not in ask


# ── AC 5 ───────────────────────────────────────────────────────────────────────────────────────
def test_ac5_the_doctrine_names_the_test_only_class():
    text = " ".join(TRACKS.read_text(encoding="utf-8").split())
    assert "**A task that changes only test files (T403).**" in text
    assert "`verify_record.test_only_change`" in text
    assert "a SKIP on it is never a `skip-pass`" in text  # T423: was "is `blocked`"
