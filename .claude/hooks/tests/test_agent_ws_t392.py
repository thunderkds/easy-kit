"""T392 - scripts/agent_ws.py: git's location variables do not move the lease lookup, and a Python
without `tomllib` says that it did not read the project's `target-dir`.

Reuses the T345, T379 and T384 fixtures: throwaway repos under tmp_path, private state folders.
"""
import os
import subprocess
import sys

import pytest

from test_agent_ws_t345 import SCRIPT, env, git, make_repo, ws  # noqa: F401 (fixtures)
from test_agent_ws_t384 import crate_repo, new_wt, toml

SHOW = "import os; print(os.environ.get('CARGO_TARGET_DIR')); print(os.environ.get('GIT_DIR'))"


def other_repo(tmp_path):
    folder = tmp_path / "elsewhere"
    folder.mkdir()
    return make_repo(folder)


@pytest.mark.parametrize("names", [("GIT_DIR",), ("GIT_COMMON_DIR",), ("GIT_DIR", "GIT_WORK_TREE"),
                                   ("GIT_CEILING_DIRECTORIES",)])
def test_run_keeps_the_worktrees_own_folder_under_git_location_variables(tmp_path, env, names):
    wt = new_wt(crate_repo(tmp_path), env, "gd")
    other = other_repo(tmp_path)
    values = {"GIT_DIR": str(other / ".git"), "GIT_COMMON_DIR": str(other / ".git"),
              "GIT_WORK_TREE": str(other), "GIT_CEILING_DIRECTORIES": wt}
    e = {**env, **{n: values[n] for n in names}, "CARGO_TARGET_DIR": str(tmp_path / "shared")}
    r = ws(os.path.join(wt, "rust"), e, "run", "--", sys.executable, "-c", SHOW)
    assert r.returncode == 0, r.stderr
    assert r.stdout.splitlines()[0] == os.path.join(wt, "rust", "target")


def test_the_command_behind_run_still_receives_the_callers_git_dir(tmp_path, env):
    wt = new_wt(crate_repo(tmp_path), env, "keep")
    other = other_repo(tmp_path)
    r = ws(wt, {**env, "GIT_DIR": str(other / ".git")}, "run", "--", sys.executable, "-c", SHOW)
    assert r.stdout.splitlines()[1] == str(other / ".git")


def test_new_creates_the_worktree_of_the_folder_it_runs_in(tmp_path, env):
    repo = crate_repo(tmp_path)
    other = other_repo(tmp_path)
    r = ws(repo, {**env, "GIT_DIR": str(other / ".git")}, "new", "own")
    assert r.returncode == 0, r.stderr
    assert "own" in git(repo, "worktree", "list").stdout
    assert "own" not in git(other, "worktree", "list").stdout


def test_gc_reads_the_leases_and_worktrees_of_the_folder_it_runs_in(tmp_path, env):
    repo = crate_repo(tmp_path)
    other = other_repo(tmp_path)
    git(repo, "worktree", "add", "-q", "-b", "plain", str(tmp_path / "wt-plain"))
    new_wt(repo, env, "leased")
    r = ws(repo, {**env, "GIT_DIR": str(other / ".git")}, "gc", "--dry-run")
    assert "leased" in r.stdout, r.stdout + r.stderr
    assert f"skipped {tmp_path / 'wt-plain'}" in r.stdout, r.stdout


def run_without_tomllib(cwd, env):
    """`run` in a Python where `import tomllib` fails, as it does before 3.11."""
    code = ("import runpy, sys; sys.modules['tomllib'] = None; "
            f"sys.argv = [{SCRIPT!r}, 'run', '--', sys.executable, '-c', {SHOW!r}]; "
            f"runpy.run_path({SCRIPT!r}, run_name='__main__')")
    return subprocess.run([sys.executable, "-c", code], cwd=cwd, env=env, capture_output=True,
                          text=True, timeout=60)


@pytest.mark.parametrize("where", ["config", "legacy", "root_config"])
def test_without_tomllib_a_named_target_dir_is_reported(tmp_path, env, where):
    wt = new_wt(crate_repo(tmp_path, **{where: toml("out")}), env, "old")
    r = run_without_tomllib(os.path.join(wt, "rust"), env)
    assert r.returncode == 0, r.stderr
    assert r.stdout.splitlines()[0] == os.path.join(wt, "rust", "target")
    lines = [line for line in r.stderr.splitlines() if "target-dir" in line]
    assert len(lines) == 1, r.stderr
    assert "not read" in lines[0] and "3.11" in lines[0]


@pytest.mark.parametrize("config", [None, "[build]\njobs = 1\n", "# target-dir = \"x\"\n"])
def test_without_tomllib_and_no_target_dir_nothing_is_said(tmp_path, env, config):
    wt = new_wt(crate_repo(tmp_path, config), env, "quiet")
    r = run_without_tomllib(os.path.join(wt, "rust"), env)
    assert r.returncode == 0, r.stderr
    assert "target-dir" not in r.stderr


# ── fix round 1: the key is found however TOML lets a project write it ───────────────────────

NAMED = [
    '[build]\n"target-dir" = "out"\n',
    "[build]\n'target-dir'='out'\n",
    'build.target-dir = "out"\n',
    'build = { rustc-wrapper = "a#b", target-dir = "out" }\n',
    "[build]\nrustflags = ['#'] \ntarget-dir = 'out' # why\n",
]
NOT_NAMED = [
    '[alias]\nb = "build --target-dir=out"\n',
    '[build]\njobs = 1  # target-dir = "out"\n',
    '[env]\nmy-target-dir = "x"\n',
    '[env]\nA = "a # b"  # target-dir = "x"\n',
]


@pytest.mark.parametrize("config", NAMED)
def test_without_tomllib_every_spelling_of_the_key_is_reported(tmp_path, env, config):
    wt = new_wt(crate_repo(tmp_path, config), env, "spell")
    r = run_without_tomllib(os.path.join(wt, "rust"), env)
    assert r.returncode == 0, r.stderr
    assert len([line for line in r.stderr.splitlines() if "not read" in line]) == 1, r.stderr


@pytest.mark.parametrize("config", NOT_NAMED)
def test_without_tomllib_a_mention_that_is_no_key_stays_silent(tmp_path, env, config):
    wt = new_wt(crate_repo(tmp_path, config), env, "mention")
    r = run_without_tomllib(os.path.join(wt, "rust"), env)
    assert r.returncode == 0, r.stderr
    assert "not read" not in r.stderr, r.stderr
