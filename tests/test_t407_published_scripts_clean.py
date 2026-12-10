"""T407: the published scripts hold no private repo name and no home folder path.

`PUBLISH_MANIFEST` ships `scripts/` and `plugin/` (where `plugin/scripts` links to
`../scripts`), so both folders are scanned. This file stays outside `scripts/` so
its own patterns are never scanned.
"""
import importlib.util
import os
import re
import subprocess
import sys
import tempfile

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUBLISHED = ("scripts", os.path.join("plugin", "scripts"))
PRIVATE_NAMES = ("personal-agentic-claude", "easy-kit-dev")
HOME_PATH = re.compile(r"/home/[A-Za-z0-9_.-]+/|/Users/[A-Za-z0-9_.-]+/|/pets/")


def leaks(folder):
    """Each `path:line: reason` under `folder` that names a private repo or a home path."""
    found = []
    for dirpath, dirnames, filenames in os.walk(folder, followlinks=True):
        dirnames[:] = [d for d in dirnames if d != "__pycache__"]
        for name in sorted(filenames):
            path = os.path.join(dirpath, name)
            try:
                with open(path, encoding="utf-8") as handle:
                    lines = handle.readlines()
            except (UnicodeDecodeError, OSError):
                continue
            for number, line in enumerate(lines, 1):
                for private in PRIVATE_NAMES:
                    if private in line:
                        found.append("%s:%d: private repo name %r" % (path, number, private))
                if HOME_PATH.search(line):
                    found.append("%s:%d: home folder path" % (path, number))
    return found


@pytest.mark.parametrize("folder", PUBLISHED)
def test_published_scripts_hold_no_private_name_or_home_path(folder):
    path = os.path.join(REPO, folder)
    assert os.path.isdir(path), path
    assert leaks(path) == []


@pytest.mark.parametrize("bad_line", [
    "# see /x/personal-agentic-claude/tasks\n",
    "REMOTE = 'thunderkds/easy-kit-dev'\n",
    "ROOT = '/home/someone/work'\n",
    "ROOT = '/Users/someone/work'\n",
    "# /pets/wt-t063/a.py\n",
])
def test_scan_fails_on_a_planted_leak(bad_line):
    with tempfile.TemporaryDirectory() as root:
        with open(os.path.join(root, "clean.py"), "w") as handle:
            handle.write("print('ok')\n")
        assert leaks(root) == []
        with open(os.path.join(root, "bad.py"), "w") as handle:
            handle.write(bad_line)
        assert len(leaks(root)) == 1


def _load_report(project_dir, monkeypatch):
    monkeypatch.setenv("CLAUDE_PROJECT_DIR", project_dir)
    spec = importlib.util.spec_from_file_location(
        "memory_usage_report_t407", os.path.join(REPO, "scripts", "memory_usage_report.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_locus_main_checkout_comes_from_the_project_root(monkeypatch):
    report = _load_report("/srv/x/my-checkout", monkeypatch)
    assert report.locus_of({"summary": '{"file_path": "/srv/x/my-checkout/tasks/a.md"}'}) == "main-checkout"
    assert report.locus_of({"summary": '{"file_path": "/srv/x/wt-t900/a.py"}'}) == "worktree:t900"
    assert report.locus_of({"summary": '{"file_path": "/srv/x/other/a.py"}'}) == "unknown"
    assert report.locus_of({"summary": "git status"}) == "unknown"
