"""T385 - a test that leaves the working directory changed fails, so it cannot break the tests
after it. One in-process `os.chdir` into a temp folder made about 90 later tests fail in a full run
with "The current directory no longer exists", while each passed when run by file.
"""
import shutil
import subprocess
import sys
from pathlib import Path

GUARD = Path(__file__).resolve().parent / "conftest.py"
SHARED = Path(__file__).resolve().parent / "cwd_guard.py"  # T386: the fixtures it loads

OFFENDER = """import os

def test_offender(tmp_path):
    os.chdir(tmp_path)

def test_next(request):
    assert os.getcwd() == str(request.config.rootpath)
"""


def test_a_test_that_leaves_the_directory_changed_fails_and_the_next_one_runs_in_place(tmp_path):
    shutil.copy(GUARD, tmp_path / "conftest.py")
    shutil.copy(SHARED, tmp_path / "cwd_guard.py")
    (tmp_path / "test_offender.py").write_text(OFFENDER)
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                        "--rootdir", str(tmp_path), "test_offender.py"],
                       cwd=tmp_path, capture_output=True, text=True, timeout=60)
    assert r.returncode == 1, r.stdout + r.stderr
    assert "left the working directory changed" in r.stdout
    assert "2 passed, 1 error" in r.stdout, r.stdout
