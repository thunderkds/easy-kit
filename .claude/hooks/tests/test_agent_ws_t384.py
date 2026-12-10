"""T384 - scripts/agent_ws.py: a crate's own target-dir and a tracked `.cargo` file.

Reuses the T345 fixtures: throwaway repos under tmp_path, private tmpfs and state folders.
"""
import os
import shutil
import subprocess
import sys

import pytest

from test_agent_ws_t345 import (HAS_CARGO, ROOT, cargo_env, env, git, lease_of,  # noqa: F401
                                make_repo, shm, ws)  # (fixtures)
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

NEEDS_TOMLLIB = pytest.mark.skipif(sys.version_info < (3, 11), reason="tomllib: Python 3.11+")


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


@NEEDS_TOMLLIB
@pytest.mark.parametrize("target, expected", [("out", "rust/out"), ("../target", "target"),
                                              ("deep/er", "rust/deep/er")])
def test_run_uses_a_relative_target_dir_inside_the_worktree(tmp_path, env, target, expected):
    wt = new_wt(crate_repo(tmp_path, toml(target)), env, "in")
    assert target_dir_seen_by_run(os.path.join(wt, "rust"), env) == os.path.join(wt, expected)


@NEEDS_TOMLLIB
def test_the_legacy_config_name_wins_over_config_toml(tmp_path, env):
    wt = new_wt(crate_repo(tmp_path, toml("modern"), legacy=toml("legacy")), env, "lg")
    assert target_dir_seen_by_run(os.path.join(wt, "rust"), env) == os.path.join(wt, "rust", "legacy")


@NEEDS_TOMLLIB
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


@NEEDS_TOMLLIB
def test_two_worktrees_never_get_the_same_folder(tmp_path, env):
    repo = crate_repo(tmp_path, toml("../target"))
    a, b = new_wt(repo, env, "p"), new_wt(repo, env, "q")
    seen = [target_dir_seen_by_run(os.path.join(w, "rust"), env) for w in (a, b)]
    assert seen == [os.path.join(a, "target"), os.path.join(b, "target")]


def test_the_doc_says_when_a_crates_own_target_dir_is_used():
    with open(os.path.join(ROOT, "docs", "agent-ws.md"), encoding="utf-8") as f:
        text = " ".join(f.read().split())
    assert "inside the worktree and holds no tracked file" in text
    assert "CACHEDIR.TAG" in text and "submodule" in text
    assert "`run` wins over any `target-dir` in a cargo config too" not in text


# ── review round 1: only a folder that cargo owns, in this repo, with nothing tracked ────────

TAG = ("Signature: 8a477f597d28d172789f06886806bc55\n"
       "# This file is a cache directory tag created by cargo.\n")


def default_of(wt):
    return os.path.join(wt, "rust", "target")


def seen(wt, env, e_extra=None):
    return target_dir_seen_by_run(os.path.join(wt, "rust"), {**env, **(e_extra or {})})


def put(folder, name, text="mine\n"):
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, name), "w") as f:
        f.write(text)


@NEEDS_TOMLLIB
def test_a_folder_cargo_made_is_used_again(tmp_path, env):
    wt = new_wt(crate_repo(tmp_path, toml("out")), env, "tag")
    out = os.path.join(wt, "rust", "out")
    put(out, "CACHEDIR.TAG", TAG)
    assert seen(wt, env) == out


@NEEDS_TOMLLIB
@pytest.mark.parametrize("files", [[], [("draft.txt", "mine\n")], [(".env", "K=1\n")],
                                   [("CACHEDIR.TAG", "Signature: 8a477f597d28d172789f06886806bc55\n"
                                                     "# made by another tool\n")]])
def test_an_existing_folder_cargo_did_not_make_is_never_used(tmp_path, env, files):
    wt = new_wt(crate_repo(tmp_path, toml("out")), env, "user")
    out = os.path.join(wt, "rust", "out")
    os.makedirs(out)
    for name, text in files:
        put(out, name, text)
    r = ws(os.path.join(wt, "rust"), env, "run", "--", "true")
    assert r.returncode == 0
    assert seen(wt, env) == default_of(wt)
    assert "target-dir" in r.stderr and "not used" in r.stderr and out in r.stderr


def test_a_file_named_by_target_dir_is_never_used(tmp_path, env):
    wt = new_wt(crate_repo(tmp_path, toml("out")), env, "file")
    put(os.path.join(wt, "rust"), "out")
    assert seen(wt, env) == default_of(wt)


def submodule_repo(tmp_path, target):
    sub = tmp_path / "sub"
    sub.mkdir()
    git(sub, "init", "-q", "-b", "main")
    (sub / "src").mkdir()
    (sub / "src" / "x.rs").write_text("x\n")
    git(sub, "add", "-A")
    git(sub, "commit", "-qm", "sub")
    repo = crate_repo(tmp_path, toml(target))
    git(repo, "-c", "protocol.file.allow=always", "submodule", "add", "-q", str(sub), "vendor")
    git(repo, "commit", "-qm", "add submodule")
    return repo


@pytest.mark.parametrize("target", ["../vendor/src", "../vendor", "../vendor/build", ".."
                                    "/vendor/src/deeper"])
@pytest.mark.parametrize("checked_out", [True, False])
def test_a_folder_in_a_submodule_is_never_used(tmp_path, env, target, checked_out):
    wt = new_wt(submodule_repo(tmp_path, target), env, "subm")
    if checked_out:
        git(wt, "-c", "protocol.file.allow=always", "submodule", "update", "--init", "-q")
    assert seen(wt, env) == default_of(wt)


@pytest.mark.parametrize("target", ["../vendor", "../vendor/build"])
def test_a_folder_in_a_nested_repo_is_never_used(tmp_path, env, target):
    wt = new_wt(crate_repo(tmp_path, toml(target)), env, "nest")
    os.makedirs(os.path.join(wt, "vendor"))
    git(os.path.join(wt, "vendor"), "init", "-q")
    assert seen(wt, env) == default_of(wt)


@pytest.mark.parametrize("extra", [{"GIT_LITERAL_PATHSPECS": "1"},
                                   {"GIT_INDEX_FILE": "/nonexistent/index"}])
def test_the_callers_git_environment_does_not_hide_tracked_files(tmp_path, env, extra):
    wt = new_wt(crate_repo(tmp_path, toml("src")), env, "genv")
    shutil.rmtree(os.path.join(wt, "rust", "src"))  # absent, but still tracked
    assert seen(wt, env, extra) == default_of(wt)


def test_a_tracked_folder_that_is_absent_on_disk_is_never_used(tmp_path, env):
    wt = new_wt(crate_repo(tmp_path, toml("src")), env, "gone")
    shutil.rmtree(os.path.join(wt, "rust", "src"))
    assert seen(wt, env) == default_of(wt)


@NEEDS_TOMLLIB
def test_a_glob_character_in_the_name_is_read_literally(tmp_path, env):
    repo = crate_repo(tmp_path, toml("o[u]t"))
    put(str(repo / "rust"), "out")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "a tracked file the glob would match")
    wt = new_wt(repo, env, "glob")
    assert seen(wt, env) == os.path.join(wt, "rust", "o[u]t")


def test_a_config_above_the_worktree_is_never_read(tmp_path, env):
    repo = crate_repo(tmp_path)
    wt = new_wt(repo, env, "above")
    put(str(tmp_path / ".cargo"), "config.toml", toml("wt-above/planted"))
    assert seen(wt, env) == default_of(wt)


@pytest.mark.parametrize("config", ['build = "x"\n', "build = []\n",
                                    "x = " + "[" * 3000 + "]" * 3000 + "\n"],
                         ids=["text", "list", "deeply-nested"])
def test_a_config_cargo_cannot_use_stops_the_search_without_a_crash(tmp_path, env, config):
    wt = new_wt(crate_repo(tmp_path, config, root_config=toml("far")), env, "stopbad")
    assert seen(wt, env) == default_of(wt)


def test_without_tomllib_the_old_folder_is_used(tmp_path, env):
    wt = new_wt(crate_repo(tmp_path, toml("out")), env, "old")
    code = ("import sys; sys.modules['tomllib'] = None; sys.path.insert(0, sys.argv[1]); "
            "import agent_ws; print(agent_ws.configured_target(sys.argv[2], sys.argv[2] + '/rust'))")
    r = subprocess.run([sys.executable, "-c", code, os.path.join(ROOT, "scripts"), wt],
                       cwd=wt, capture_output=True, text=True, env=env)
    assert r.stdout.strip() == "None", r.stderr


@pytest.fixture
def back_to_root():
    yield
    os.chdir(ROOT)


@NEEDS_TOMLLIB
@pytest.mark.skipif(not HAS_CARGO, reason="no cargo")
@pytest.mark.parametrize("triple", [False, True])
@pytest.mark.usefixtures("back_to_root")
def test_real_cargo_keeps_the_same_folder_across_builds_and_a_clean(tmp_path, env, triple):
    e, _ = cargo_env(env, tmp_path)
    wt = new_wt(crate_repo(tmp_path, toml("../deep/out")), e, "real")
    gone = tmp_path / "gone"  # an earlier test can leave pytest in a deleted folder
    gone.mkdir()
    os.chdir(gone)
    gone.rmdir()
    cwd, out = os.path.join(wt, "rust"), os.path.join(wt, "deep", "out")
    host = [line.split()[1] for line in subprocess.run(
        ["rustc", "-vV"], cwd=cwd, env=e, capture_output=True, text=True).stdout.splitlines()
        if line.startswith("host:")][0]
    build = ["cargo", "build", "--offline"] + (["--target", host] if triple else [])
    for command in (build, build, ["cargo", "clean"], build):
        r = ws(cwd, e, "run", "--", *command, timeout=240)
        assert r.returncode == 0, r.stderr
        assert "not used" not in r.stderr, r.stderr
        assert target_dir_seen_by_run(cwd, e) == out
    assert os.path.isdir(out) and not os.path.exists(default_of(wt))


# ── review round 2: a symlink loop must not smuggle a path out of the worktree ───────────────

# Before Python 3.13, realpath stops at a link loop but still collapses `..`, so each is asked.
INTERPRETERS = [sys.executable] + [p for p in map(shutil.which, ("python3.11", "python3.12")) if p]


@pytest.mark.parametrize("python", INTERPRETERS, ids=os.path.basename)
@pytest.mark.parametrize("target", ["loop/../ln/target", "loop/../ln/sub", "loop/out"])
def test_a_symlink_loop_never_leads_the_build_folder_outside(tmp_path, env, python, target):
    outside = tmp_path / "other-project"
    outside.mkdir()
    wt = new_wt(crate_repo(tmp_path, toml(target)), env, "loop")
    os.symlink("loop", os.path.join(wt, "rust", "loop"))
    os.symlink(outside, os.path.join(wt, "rust", "ln"))
    code = ("import sys; sys.path.insert(0, sys.argv[1]); import agent_ws; "
            "print(agent_ws.configured_target(sys.argv[2], sys.argv[2] + '/rust'))")
    r = subprocess.run([python, "-c", code, os.path.join(ROOT, "scripts"), wt],
                       cwd=wt, capture_output=True, text=True, env={**env, "PYTHONDONTWRITEBYTECODE": "1"})
    assert r.stdout.strip() == "None", r.stdout + r.stderr


@NEEDS_TOMLLIB
def test_a_linked_cache_tag_is_not_cargos_mark(tmp_path, env):
    wt = new_wt(crate_repo(tmp_path, toml("out")), env, "ltag")
    put(str(tmp_path), "TAG", TAG)
    os.makedirs(os.path.join(wt, "rust", "out"))
    os.symlink(tmp_path / "TAG", os.path.join(wt, "rust", "out", "CACHEDIR.TAG"))
    assert seen(wt, env) == default_of(wt)


@NEEDS_TOMLLIB
def test_the_default_folder_named_by_the_config_is_not_reported_as_refused(tmp_path, env):
    wt = new_wt(crate_repo(tmp_path, toml("target")), env, "same")
    os.makedirs(default_of(wt))
    r = ws(os.path.join(wt, "rust"), env, "run", "--", "true")
    assert r.returncode == 0 and "not used" not in r.stderr, r.stderr
    assert seen(wt, env) == default_of(wt)


# ── review round 3 ───────────────────────────────────────────────────────────────────────────


@NEEDS_TOMLLIB
@pytest.mark.parametrize("raw", [b"v\xff", b"v\r", b"v\r\nz", b"v\nz", b"v\tz"],
                         ids=["not-utf8", "cr", "crlf", "lf", "tab"])
def test_a_submodule_with_an_odd_name_is_never_used(tmp_path, env, raw):
    repo = crate_repo(tmp_path, toml("../lnk/build"))
    name = os.fsdecode(raw)
    head = git(repo, "rev-parse", "HEAD").stdout.strip()
    git(repo, "update-index", "--add", "--cacheinfo", f"160000,{head},{name}")
    os.symlink(name, repo / "lnk")
    git(repo, "add", "lnk")
    git(repo, "commit", "-qm", "gitlink with an odd name")
    wt = new_wt(repo, env, "bytes")
    assert seen(wt, env) == default_of(wt)
