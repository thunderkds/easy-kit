"""T386 - the working-directory guard of T385 also catches wider scopes and runs for
`.claude/hooks/tests`; and `_wait_row` waits through a review file the hook is rewriting.
"""
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest

TESTS = Path(__file__).resolve().parent
REPO = TESTS.parent
HOOK_TESTS = REPO / ".claude" / "hooks" / "tests"
sys.path.insert(0, str(TESTS))
import test_auto_verify as tav  # noqa: E402  (module only: its tests are not re-collected)

GUARD_FILES = ("conftest.py", "cwd_guard.py")


def _project(tmp_path, body, name="test_offender.py"):
    for f in GUARD_FILES:
        shutil.copy(TESTS / f, tmp_path / f)
    (tmp_path / name).write_text(body)
    return subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                           "--rootdir", str(tmp_path), name],
                          cwd=tmp_path, capture_output=True, text=True, timeout=60)


NEXT = """
def test_next_module_test(request):
    assert os.getcwd() == str(request.config.rootpath)
"""

WIDER = {
    "module fixture": """import os, pytest
@pytest.fixture(scope="module", autouse=True)
def moved(tmp_path_factory):
    os.chdir(tmp_path_factory.mktemp("away"))
    yield
def test_a():
    pass
""",
    "setup_module": """import os, tempfile
def setup_module(module):
    os.chdir(tempfile.mkdtemp())
def test_a():
    pass
""",
    "teardown_module": """import os, tempfile
def teardown_module(module):
    os.chdir(tempfile.mkdtemp())
def test_a():
    pass
""",
    "module fixture teardown": """import os, tempfile, pytest
@pytest.fixture(scope="module", autouse=True)
def moved():
    yield
    os.chdir(tempfile.mkdtemp())
def test_a():
    pass
""",
    "setUpClass": """import os, tempfile, unittest
class T(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(tempfile.mkdtemp())
    def test_a(self):
        pass
""",
}


@pytest.mark.parametrize("case", sorted(WIDER))
def test_ac3_a_wider_scope_that_leaves_the_directory_changed_fails_and_is_put_back(tmp_path, case):
    body = WIDER[case]
    (tmp_path / "test_z_next.py").write_text("import os\n" + NEXT)
    r = _project(tmp_path, body)
    assert "left the working directory changed" in r.stdout, (case, r.stdout + r.stderr)
    assert r.returncode == 1, r.stdout
    r2 = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-rA",
                         "--rootdir", str(tmp_path), "test_offender.py", "test_z_next.py"],
                        cwd=tmp_path, capture_output=True, text=True, timeout=60)
    assert "PASSED test_z_next.py::test_next_module_test" in r2.stdout, (case, r2.stdout)


def test_ac5_a_deleted_directory_is_restored_and_the_next_test_runs(tmp_path):
    body = """import os, shutil, tempfile
def test_offender():
    d = tempfile.mkdtemp()
    os.chdir(d)
    shutil.rmtree(d)
def test_next(request):
    assert os.getcwd() == str(request.config.rootpath)
"""
    r = _project(tmp_path, body)
    assert "left the working directory changed (<deleted>)" in r.stdout, r.stdout + r.stderr
    assert "2 passed, 1 error" in r.stdout, r.stdout  # the offender errors at teardown; test_next runs in place


def test_ac3_monkeypatch_chdir_still_passes(tmp_path):
    body = """import os
def test_ok(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
"""
    r = _project(tmp_path, body)
    assert r.returncode == 0, r.stdout + r.stderr


def test_ac4_the_hooks_tests_load_the_same_guard():
    text = (HOOK_TESTS / "conftest.py").read_text(encoding="utf-8")
    assert "cwd_guard" in text, "the .claude/hooks/tests conftest does not load the guard"


def test_ac4_a_hooks_test_that_leaves_the_directory_changed_fails(tmp_path):
    hooks = tmp_path / ".claude" / "hooks" / "tests"
    hooks.mkdir(parents=True)
    (tmp_path / "tests").mkdir()
    for f in GUARD_FILES:
        shutil.copy(TESTS / f, tmp_path / "tests" / f)
    shutil.copy(HOOK_TESTS / "conftest.py", hooks / "conftest.py")
    (hooks / "test_offender.py").write_text("import os\ndef test_offender(tmp_path):\n    os.chdir(tmp_path)\n")
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                        "--rootdir", str(tmp_path), str(hooks / "test_offender.py")],
                       cwd=tmp_path, capture_output=True, text=True, timeout=60)
    assert "left the working directory changed" in r.stdout, r.stdout + r.stderr


# ── AC 2 — the verify-row poll waits through a half-written review file ─────────────────────
ROW = "| verify | ☑ pass | auto-run by hook, session s, commit c, log l — pass |\n"


def test_ac2_wait_row_waits_through_a_file_with_no_row_yet(tmp_path):
    checkout = tmp_path
    (checkout / "tasks").mkdir()
    review = checkout / "tasks" / f"TASK_REVIEW_{tav.TASK}.md"
    review.write_text("")  # the hook truncated the file and has not written yet

    def finish():
        time.sleep(0.3)
        review.write_text("# r\n\n| Check | Result | Notes |\n|---|---|---|\n" + ROW)

    t = threading.Thread(target=finish)
    t.start()
    try:
        result, notes = tav._wait_row(checkout)
    finally:
        t.join()
    assert result == "☑ pass" and "auto-run by hook" in notes


def test_ac2_wait_row_still_fails_when_the_row_never_comes(tmp_path, monkeypatch):
    (tmp_path / "tasks").mkdir()
    (tmp_path / "tasks" / f"TASK_REVIEW_{tav.TASK}.md").write_text("")
    monkeypatch.setattr(tav, "WAIT_S", 0.3)
    with pytest.raises(AssertionError, match="never wrote the verify row"):
        tav._wait_row(tmp_path)


def test_ac2_wait_row_waits_through_a_row_cut_off_mid_line(tmp_path):
    review = tmp_path / "tasks" / f"TASK_REVIEW_{tav.TASK}.md"
    review.parent.mkdir()
    review.write_text("# r\n\n| verify | ☑ pa")  # the hook's write is half done

    def finish():
        time.sleep(0.3)
        review.write_text("# r\n\n" + ROW)

    t = threading.Thread(target=finish)
    t.start()
    try:
        result, notes = tav._wait_row(tmp_path)
    finally:
        t.join()
    assert result == "☑ pass" and "auto-run by hook" in notes
