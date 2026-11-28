"""T384 - scripts/agent_ws.py: a crate's own target-dir and a tracked `.cargo` file.

Reuses the T345 fixtures: throwaway repos under tmp_path, private tmpfs and state folders.
"""
import os

import pytest

from test_agent_ws_t345 import ROOT, env, git, lease_of, make_repo, shm, ws  # noqa: F401  (fixtures)
from test_agent_ws_t379 import make_subdir_repo, target_dir_seen_by_run


def tracked_cargo_file(tmp_path):
    repo = make_repo(tmp_path, rust=True)
    (repo / ".cargo").write_text("not a folder\n")
    git(repo, "add", ".cargo")
    git(repo, "commit", "-qm", "track .cargo as a file")
    return repo


def test_new_survives_a_tracked_cargo_file_and_leaves_no_build_folder(tmp_path, env, shm):
    repo = tracked_cargo_file(tmp_path)
    e = {**env, "AGENT_WS_TMPFS_CANDIDATES": shm, "AGENT_WS_MIN_FREE_GB": "0"}
    r = ws(repo, e, "new", "f1")
    assert r.returncode == 0, r.stderr
    assert "Traceback" not in r.stderr
    assert ".cargo is not a folder" in r.stderr and "on-disk target/ kept" in r.stderr
    left = [os.path.join(d, n) for d, dirs, _ in os.walk(shm) for n in dirs if n.startswith("f1-")]
    assert left == []
    assert lease_of(repo, "f1")["build_dir"] is None
    assert (tmp_path / "wt-f1" / ".cargo").read_text() == "not a folder\n"


def test_rm_removes_a_worktree_with_a_tracked_cargo_file(tmp_path, env, shm):
    repo = tracked_cargo_file(tmp_path)
    e = {**env, "AGENT_WS_TMPFS_CANDIDATES": shm, "AGENT_WS_MIN_FREE_GB": "0"}
    assert ws(repo, e, "new", "f2").returncode == 0
    r = ws(repo, e, "rm", "f2")
    assert r.returncode == 0, r.stdout + r.stderr
    assert not (tmp_path / "wt-f2").exists()


# ── a crate's own target-dir ─────────────────────────────────────────────────────────────────


def crate_repo(tmp_path, config=None, legacy=None, root_config=None):
    """A repo whose only crate is rust/, with the given cargo configs committed."""
    repo = make_subdir_repo(tmp_path)
    for rel, text in (("rust/.cargo/config.toml", config), ("rust/.cargo/config", legacy),
                      (".cargo/config.toml", root_config)):
        if text is not None:
            os.makedirs(repo / os.path.dirname(rel), exist_ok=True)
            (repo / rel).write_text(text)
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "cargo config", "--allow-empty")
    return repo


def toml(target):
    return f'[build]\ntarget-dir = "{target}"\n'


def new_wt(repo, env, name):
    r = ws(repo, env, "new", name)
    assert r.returncode == 0, r.stderr
    return r.stdout.strip()


@pytest.mark.parametrize("target, expected", [("out", "rust/out"), ("../target", "target"),
                                              ("deep/er", "rust/deep/er")])
def test_run_uses_a_relative_target_dir_inside_the_worktree(tmp_path, env, target, expected):
    wt = new_wt(crate_repo(tmp_path, toml(target)), env, "in")
    assert target_dir_seen_by_run(os.path.join(wt, "rust"), env) == os.path.join(wt, expected)


def test_the_legacy_config_name_wins_over_config_toml(tmp_path, env):
    wt = new_wt(crate_repo(tmp_path, toml("modern"), legacy=toml("legacy")), env, "lg")
    assert target_dir_seen_by_run(os.path.join(wt, "rust"), env) == os.path.join(wt, "rust", "legacy")


def test_a_nearer_config_without_target_dir_does_not_hide_a_farther_one(tmp_path, env):
    repo = crate_repo(tmp_path, "[build]\njobs = 1\n", root_config=toml("shared-in-wt"))
    wt = new_wt(repo, env, "far")
    assert target_dir_seen_by_run(os.path.join(wt, "rust"), env) == os.path.join(wt, "shared-in-wt")


def test_from_the_worktree_root_the_crate_config_is_not_read(tmp_path, env):
    wt = new_wt(crate_repo(tmp_path, toml("out")), env, "root")
    assert target_dir_seen_by_run(wt, env) == os.path.join(wt, "rust", "target")


@pytest.mark.parametrize("target", ["../..", "../../shared", "/tmp/t384-shared", "..", "", ".",
                                    "src", "../rust"])
def test_an_outside_root_or_source_target_dir_is_never_used(tmp_path, env, target):
    wt = new_wt(crate_repo(tmp_path, toml(target)), env, "no")
    assert target_dir_seen_by_run(os.path.join(wt, "rust"), env) == os.path.join(wt, "rust", "target")


def test_a_symlink_that_leads_outside_is_never_used(tmp_path, env):
    wt = new_wt(crate_repo(tmp_path, toml("link/out")), env, "ln")
    os.symlink(tmp_path, os.path.join(wt, "rust", "link"))
    assert target_dir_seen_by_run(os.path.join(wt, "rust"), env) == os.path.join(wt, "rust", "target")


def test_a_rejected_nearer_value_does_not_fall_through_to_a_farther_one(tmp_path, env):
    repo = crate_repo(tmp_path, toml("../../shared"), root_config=toml("inside"))
    wt = new_wt(repo, env, "stop")
    assert target_dir_seen_by_run(os.path.join(wt, "rust"), env) == os.path.join(wt, "rust", "target")


@pytest.mark.parametrize("config", ["[build\n", "[build]\ntarget-dir = 3\n", 'build = "x"\n', ""])
def test_a_broken_config_changes_nothing(tmp_path, env, config):
    wt = new_wt(crate_repo(tmp_path, config), env, "bad")
    assert target_dir_seen_by_run(os.path.join(wt, "rust"), env) == os.path.join(wt, "rust", "target")


def test_two_worktrees_never_get_the_same_folder(tmp_path, env):
    repo = crate_repo(tmp_path, toml("../target"))
    a, b = new_wt(repo, env, "p"), new_wt(repo, env, "q")
    seen = [target_dir_seen_by_run(os.path.join(w, "rust"), env) for w in (a, b)]
    assert seen == [os.path.join(a, "target"), os.path.join(b, "target")]


def test_the_doc_says_when_a_crates_own_target_dir_is_used():
    with open(os.path.join(ROOT, "docs", "agent-ws.md"), encoding="utf-8") as f:
        text = " ".join(f.read().split())
    assert "inside the worktree and holds no tracked file" in text
    assert "`run` wins over any `target-dir` in a cargo config too" not in text
