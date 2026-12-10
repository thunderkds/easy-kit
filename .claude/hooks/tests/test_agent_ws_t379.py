"""T379 - an opted-in project really uses agent-ws: the session note, the PreToolUse warning
(`hook-bash`), the opt-in wiring, and clean-up of a leased worktree through `cleanup_task.py`.

Fixture repos live in temp folders; the real repo is never touched.
"""
import json
import os
import pathlib
import shlex
import shutil
import subprocess
import sys

import pytest

from test_agent_ws_t345 import (HAS_CARGO, SCRIPT, cargo_env, env, git, hook,  # noqa: F401
                                lease_of, make_repo, make_subdir_repo, shm, ws)

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
CLEANUP = os.path.join(ROOT, "scripts", "cleanup_task.py")
BRANCH = "fix/t900-demo"


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


# ── AC 1: the session note ───────────────────────────────────────────────────────────────────


def test_session_note_names_the_commands_and_the_real_script_path(tmp_path, env):
    repo = make_repo(tmp_path)
    r = hook(repo, env, "hook-env", {"hook_event_name": "SessionStart", "cwd": str(repo)})
    assert r.returncode == 0, r.stderr
    run = f"python3 {shlex.quote(SCRIPT)}"
    assert f"{run} new <task-id> --branch <task branch>" in r.stdout
    assert f"{run} run -- <command>" in r.stdout
    assert "python3 scripts/agent_ws.py run -- <command>" in r.stdout  # the form the gate counts
    assert ".cargo/config.toml" in r.stdout


def test_session_note_is_absent_outside_a_repo(tmp_path, env):
    r = hook(tmp_path, env, "hook-env", {"cwd": str(tmp_path)})
    assert r.returncode == 0 and r.stdout == ""


# ── AC 3 and 4: the warning ──────────────────────────────────────────────────────────────────


def bash(tmp_path, env, command):
    return hook(tmp_path, env, "hook-bash",
                {"hook_event_name": "PreToolUse", "tool_name": "Bash",
                 "tool_input": {"command": command}, "cwd": str(tmp_path)})


def warning(result):
    assert result.returncode == 0, result.stderr
    if not result.stdout.strip():
        return ""
    out = json.loads(result.stdout)
    spec = out["hookSpecificOutput"]
    assert set(out) == {"hookSpecificOutput"}  # no decision rides along: the call is never blocked
    assert set(spec) == {"hookEventName", "additionalContext"}
    assert spec["hookEventName"] == "PreToolUse"
    return spec["additionalContext"]


@pytest.mark.parametrize("command", [
    "git worktree add ../x -b fix/x",
    "cd /tmp && git worktree add ../x",
    "git -C /repo worktree add ../x",
    "git -c core.quotePath=false --no-pager worktree add ../x",
    "git status\ngit worktree add ../x",
    "ls # look first\ngit worktree add ../x",
    "(git worktree add ../x)",
])
def test_plain_worktree_add_is_warned(tmp_path, env, command):
    text = warning(bash(tmp_path, env, command))
    assert "git worktree add" in text and "new <task-id> --branch" in text


@pytest.mark.parametrize("command", [
    "cargo build", "cargo b --release", "cargo test -p x", "cargo t", "cargo check", "cargo c",
    "cargo clippy --all-targets", "cargo run", "cargo r", "cargo bench", "cargo doc", "cargo d",
    "cargo rustc", "cargo nextest run", "cargo +nightly build", "cargo --locked build",
    "cargo -C sub build", "cargo --color always test", "cd rust && cargo build",
    "RUSTFLAGS=-Dwarnings cargo build", "time cargo build", "timeout 300 cargo test",
    "nice -n 19 cargo build", "env CARGO_INCREMENTAL=0 cargo build", "~/.cargo/bin/cargo build",
    "cargo fmt && cargo test", "cargo build 2>&1 | tail -5",
])
def test_bare_cargo_build_is_warned(tmp_path, env, command):
    text = warning(bash(tmp_path, env, command))
    assert "run -- cargo" in text


def test_one_command_with_both_gets_both_warnings(tmp_path, env):
    text = warning(bash(tmp_path, env, "git worktree add ../x && cd ../x && cargo build"))
    assert "git worktree add" in text and "run -- cargo" in text


@pytest.mark.parametrize("command", [
    f"python3 {SCRIPT} run -- cargo build",
    "python3 scripts/agent_ws.py run cargo test",
    "scripts/agent_ws.py run -- cargo build",
    'python3 "$AGENT_WS_BIN" run -- cargo test',
    "python3 scripts/agent_ws.py new t900 --branch fix/t900",
    'echo "cargo build"', "echo cargo build", "grep -n 'git worktree add' docs/agent-ws.md",
    "git commit -m 'stop using git worktree add and cargo build'",
    "cat > f <<'EOF'\ncargo build\ngit worktree add x\nEOF",
    "# cargo build",
    "git worktree list", "git worktree remove ../x", "git add worktree", "cargo fmt",
    "cargo --version", "cargo metadata", "cargo install ripgrep", "cargo add serde",
    "ls", "", "echo 'unbalanced", "make build",
])
def test_other_commands_are_silent(tmp_path, env, command):
    assert warning(bash(tmp_path, env, command)) == ""


@pytest.mark.parametrize("payload", [
    "not json", "[]", "{}", '{"tool_input": null}', '{"tool_input": {"command": 7}}',
    '{"tool_input": {"command": "cargo build"}, "cwd": "/no/such/folder"}',
])
def test_bad_input_never_blocks(tmp_path, env, payload):
    r = subprocess.run([sys.executable, SCRIPT, "hook-bash"], cwd=tmp_path, env=env, input=payload,
                       capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, r.stderr
    assert '"permissionDecision"' not in r.stdout


# ── AC 3 and 5: wired only by the opt-in overlay ─────────────────────────────────────────────


def test_the_warning_is_wired_by_the_overlay_only():
    overlay = json.loads(read("lib/agent-ws-hooks.json"))["hooks"]
    assert overlay["PreToolUse"] == [{"matcher": "Bash", "hooks": [
        {"type": "command",
         "command": 'python3 "$CLAUDE_PROJECT_DIR"/scripts/agent_ws.py hook-bash || true'}]}]
    assert "hook-bash" not in read("hooks/hooks.json")  # never shipped to plugin users


@pytest.mark.parametrize("script", [None, "raise SystemExit(2)\n", "def (:\n"])
def test_the_wired_command_exits_0_when_the_script_is_missing_or_broken(tmp_path, env, script):
    """Exit 2 from a PreToolUse hook blocks the call, and Python exits 2 for a missing file."""
    command = json.loads(read("lib/agent-ws-hooks.json"))["hooks"]["PreToolUse"][0]["hooks"][0]
    if script is not None:
        (tmp_path / "scripts").mkdir()
        (tmp_path / "scripts" / "agent_ws.py").write_text(script)
    r = subprocess.run(["sh", "-c", command["command"]], cwd=tmp_path, input="{}", text=True,
                       env={**env, "CLAUDE_PROJECT_DIR": str(tmp_path)}, capture_output=True,
                       timeout=30)
    assert r.returncode == 0, r.stderr


# ── AC 2: doctrine ───────────────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("rel", ["docs/claude-md/pipeline-stages.md",
                                 "templates/general-agent-template.md"])
def test_doctrine_says_use_agent_ws_when_it_is_on(rel):
    line = next(l for l in read(rel).splitlines() if "agent-ws" in l)
    assert "AGENT_WS_BIN" in line and "`new`" in line and "`run --`" in line


# ── AC 7 and 8: clean-up of a leased worktree ────────────────────────────────────────────────


def task_repo(tmp_path, env, build_shm=None):
    """A Done task T900 whose worktree agent-ws made on the task branch, with one commit."""
    repo = make_repo(tmp_path, rust=bool(build_shm))
    (repo / "PROJECT_KANBAN.md").write_text(
        f"### Done\n- [x] **T900** - demo | Started: branch `{BRANCH}`, worktree `../wt-t900`\n\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "board")
    e = {**env, "AGENT_WS_TMPFS_CANDIDATES": build_shm, "AGENT_WS_MIN_FREE_GB": "0"} \
        if build_shm else env
    made = ws(repo, e, "new", "t900", "--branch", BRANCH)
    assert made.returncode == 0, made.stderr
    wt = tmp_path / "wt-t900"
    assert made.stdout.strip() == str(wt)
    assert git(wt, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip() == BRANCH
    (wt / "b.txt").write_text("b\n")
    git(wt, "add", "b.txt")
    git(wt, "commit", "-qm", "work")
    return repo, wt, e


def merge(repo):
    git(repo, "merge", "-q", "--no-ff", "-m", "merge", BRANCH)


def cleanup(repo, e):
    return subprocess.run([sys.executable, CLEANUP, "T900"], cwd=repo, env=e, capture_output=True,
                          text=True, timeout=60)


def branches(repo):
    return git(repo, "for-each-ref", "--format=%(refname:short)", "refs/heads").stdout.split()


def lease_file(repo):
    return repo / ".git" / "agent-ws" / "leases" / "t900.json"


@pytest.mark.skipif(not HAS_CARGO, reason="no cargo")
def test_cleanup_removes_worktree_branch_build_folder_and_lease(tmp_path, env, shm):
    repo, wt, e = task_repo(tmp_path, env, shm)
    build = lease_of(repo, "t900")["build_dir"]
    assert os.path.isdir(build) and (wt / ".cargo" / "config.toml").is_file()
    merge(repo)
    r = cleanup(repo, e)
    assert r.returncode == 0, r.stdout + r.stderr
    assert not wt.exists() and BRANCH not in branches(repo)
    assert not os.path.exists(build) and not lease_file(repo).exists()
    again = cleanup(repo, e)
    assert again.returncode == 0 and "already clean" in again.stdout


def test_cleanup_of_a_leased_worktree_without_a_build_folder(tmp_path, env):
    repo, wt, e = task_repo(tmp_path, env)
    merge(repo)
    r = cleanup(repo, e)
    assert r.returncode == 0, r.stdout + r.stderr
    assert not wt.exists() and BRANCH not in branches(repo) and not lease_file(repo).exists()


def kept(repo, wt, result):
    assert result.returncode == 1, result.stdout + result.stderr
    assert wt.is_dir() and BRANCH in branches(repo) and lease_file(repo).exists()
    return result.stdout


def test_cleanup_keeps_an_unmerged_leased_worktree(tmp_path, env):
    repo, wt, e = task_repo(tmp_path, env)
    assert "not merged" in kept(repo, wt, cleanup(repo, e))


@pytest.mark.parametrize("name", ["new.txt", "b.txt"])
def test_cleanup_keeps_a_dirty_or_untracked_leased_worktree(tmp_path, env, name):
    repo, wt, e = task_repo(tmp_path, env)
    merge(repo)
    (wt / name).write_text("unsaved\n")
    assert name in kept(repo, wt, cleanup(repo, e))


@pytest.mark.skipif(not HAS_CARGO, reason="no cargo")
def test_cleanup_keeps_a_worktree_whose_pointer_file_was_edited(tmp_path, env, shm):
    repo, wt, e = task_repo(tmp_path, env, shm)
    build = lease_of(repo, "t900")["build_dir"]
    merge(repo)
    with open(wt / ".cargo" / "config.toml", "a") as f:
        f.write("jobs = 1\n")
    assert ".cargo/config.toml" in kept(repo, wt, cleanup(repo, e))
    assert os.path.isdir(build)


def test_cleanup_keeps_a_leased_worktree_with_a_process_inside(tmp_path, env):
    repo, wt, e = task_repo(tmp_path, env)
    merge(repo)
    child = subprocess.Popen(["sleep", "30"], cwd=wt)
    try:
        assert str(child.pid) in kept(repo, wt, cleanup(repo, e))
        assert child.poll() is None  # no signal is ever sent
    finally:
        child.kill()
        child.wait()


# ── AC 10: the words ─────────────────────────────────────────────────────────────────────────


def test_docs_describe_the_four_hooks_and_the_limits():
    doc = read("docs/agent-ws.md")
    for words in ("hook-bash", "--branch", "one folder down", "--manifest-path", "cleanup_task.py",
                  "memory cap", "share one"):
        assert words in doc, words
    assert "three hooks" not in doc
    site = read("site/docs.html")
    section = site[site.index('<section id="parallel-builds">'):site.index('<section id="agent-roles">')]
    assert "four hooks" in section and "three hooks" not in section
    assert "cleanup_task.py" in section
    for rel in ("lib/harness-update.sh", "setup.sh"):
        text = read(rel)
        assert "its 3 hooks" not in text and "3 entries" not in text, rel


def test_running_the_worktrees_own_script_leaves_no_files_in_it(tmp_path, env):
    """The kit is installed in the project: `run` from the worktree root imports the worktree's
    own modules. A bytecode cache left there is untracked, so clean-up would refuse."""
    repo = make_repo(tmp_path)
    for rel in ("scripts/agent_ws.py", "scripts/cleanup_task.py"):
        (repo / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(os.path.join(ROOT, rel), repo / rel)
    shutil.copytree(os.path.join(ROOT, ".claude", "hooks", "lib"), repo / ".claude" / "hooks" / "lib",
                    ignore=shutil.ignore_patterns("__pycache__"))
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "kit")
    e = {k: v for k, v in env.items() if k not in ("PYTHONDONTWRITEBYTECODE", "PYTHONPYCACHEPREFIX")}
    assert ws(repo, e, "new", "pyc").returncode == 0
    wt = tmp_path / "wt-pyc"
    r = subprocess.run([sys.executable, "scripts/agent_ws.py", "run", "--", "true"], cwd=wt, env=e,
                       capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, r.stderr
    assert git(wt, "status", "--porcelain", "--untracked-files=all").stdout == ""


# ── Stage 4 review fixes ─────────────────────────────────────────────────────────────────────


def target_dir_seen_by_run(cwd, e):
    r = ws(cwd, e, "run", "--", sys.executable, "-c",
           "import os; print(os.environ.get('CARGO_TARGET_DIR'))")
    assert r.returncode == 0, r.stdout + r.stderr
    return r.stdout.strip()


@pytest.mark.parametrize("own_config", [True, False])
def test_run_gives_each_subfolder_worktree_its_own_on_disk_folder(tmp_path, env, own_config):
    """No tmpfs folder for a crate one folder down. `run` uses the crate's own default folder in
    that worktree: never a shared one (PRD FR-001), and no `target/` at the worktree root."""
    repo = make_subdir_repo(tmp_path, nested_config=own_config)
    e = {**env, "CARGO_TARGET_DIR": str(tmp_path / "shared"),  # shared folders the caller set
         "CARGO_BUILD_TARGET_DIR": str(tmp_path / "shared")}
    for name in ("one", "two"):
        assert ws(repo, e, "new", name).returncode == 0
        wt = tmp_path / f"wt-{name}"
        assert target_dir_seen_by_run(wt, e) == str(wt / "rust" / "target")
        assert target_dir_seen_by_run(wt / "rust", e) == str(wt / "rust" / "target")


def test_run_with_two_crate_folders_uses_one_folder_in_the_worktree(tmp_path, env):
    repo = make_subdir_repo(tmp_path)
    (repo / "tool").mkdir()
    (repo / "tool" / "Cargo.toml").write_text('[package]\nname = "tool"\nversion = "0.1.0"\n')
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "second crate")
    assert ws(repo, env, "new", "both").returncode == 0
    wt = tmp_path / "wt-both"
    assert target_dir_seen_by_run(wt, env) == str(wt / "target")


@pytest.mark.skipif(not HAS_CARGO, reason="no cargo")
def test_two_subfolder_worktrees_never_build_into_a_shared_cargo_home_folder(tmp_path, env):
    repo = make_subdir_repo(tmp_path)
    e, _ = cargo_env(env, tmp_path)
    home = pathlib.Path(e["CARGO_HOME"])
    home.mkdir(exist_ok=True)
    (home / "config.toml").write_text(f'[build]\ntarget-dir = "{tmp_path / "shared"}"\n')
    for name in ("one", "two"):
        assert ws(repo, e, "new", name).returncode == 0
        wt = tmp_path / f"wt-{name}"
        r = ws(wt / "rust", e, "run", "--", "cargo", "build", "--offline", timeout=120)
        assert r.returncode == 0, r.stderr
        assert (wt / "rust" / "target" / "debug").is_dir()
    assert not (tmp_path / "shared").exists()


@pytest.mark.parametrize("make", [make_repo, make_subdir_repo])
def test_a_tracked_cargo_symlink_keeps_the_pointer_file_inside_the_worktree(tmp_path, env, shm, make):
    """`.cargo` may be a link to a folder outside (even ~/.cargo): `new` must not write through it,
    and `rm` must not delete there."""
    repo = make(tmp_path) if make is make_subdir_repo else make(tmp_path, rust=True)
    outside = tmp_path / "outside"
    outside.mkdir()
    (repo / ".cargo").symlink_to(outside)
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "link")
    e = {**env, "AGENT_WS_TMPFS_CANDIDATES": shm, "AGENT_WS_MIN_FREE_GB": "0"}
    r = ws(repo, e, "new", "link")
    assert r.returncode == 0, r.stderr
    assert os.listdir(outside) == [] and lease_of(repo, "link")["build_dir"] is None
    assert ".cargo" in r.stderr
    assert ws(repo, e, "rm", "link").returncode == 0


@pytest.mark.parametrize("branch_of_lease", [None, "fix/t900-other"])
def test_cleanup_deletes_the_task_branch_when_the_lease_names_another(tmp_path, env, branch_of_lease):
    repo = make_repo(tmp_path)
    (repo / "PROJECT_KANBAN.md").write_text(
        f"### Done\n- [x] **T900** - demo | Started: branch `{BRANCH}`, worktree `../wt-t900`\n\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "board")
    extra = ["--branch", branch_of_lease] if branch_of_lease else []
    assert ws(repo, env, "new", "t900", *extra).returncode == 0
    wt = tmp_path / "wt-t900"
    git(wt, "switch", "-qc", BRANCH)
    (wt / "b.txt").write_text("b\n")
    git(wt, "add", "b.txt")
    git(wt, "commit", "-qm", "work")
    merge(repo)
    r = cleanup(repo, env)
    assert r.returncode == 0, r.stdout + r.stderr
    assert not wt.exists() and branches(repo) == ["main"] and not lease_file(repo).exists()


def test_removal_unlinks_no_file_but_agent_ws_own_pointer(tmp_path, env):
    """A lease is a file anyone with the repo can edit: its `files` keys must not delete others."""
    repo, wt, e = task_repo(tmp_path, env)
    victim = tmp_path / "victim.txt"
    victim.write_text("keep me\n")
    lease = json.loads(lease_file(repo).read_text())
    lease["files"] = {str(victim): "0", "../victim.txt": "0"}
    lease_file(repo).write_text(json.dumps(lease))
    merge(repo)
    r = cleanup(repo, e)
    assert r.returncode == 0, r.stdout + r.stderr
    assert victim.read_text() == "keep me\n" and not wt.exists()


# ── AC 9: the merge gate counts a wrapped test run (Debate 2026-11-27) ───────────────────────

from test_invokes_test_runner_flags import load_hook_module  # noqa: E402  (loads without main())

gate = load_hook_module(os.path.join(ROOT, ".claude", "hooks", "pre_bash_block_unsafe_merge.py"),
                        "merge_gate_t379")


@pytest.mark.parametrize("command", [
    "python3 scripts/agent_ws.py run -- cargo test",
    "python3 /home/me/repo/scripts/agent_ws.py run -- cargo test -p x",
    "cd /home/me/wt-t900 && python3 scripts/agent_ws.py run -- python3 -m pytest -q",
    "timeout 900 python3 scripts/agent_ws.py run -- cargo test",
    "CARGO_INCREMENTAL=0 python3 scripts/agent_ws.py run -- npm test",
])
def test_gate_counts_a_test_run_through_agent_ws(command):
    assert gate.invokes_test_runner(command)


@pytest.mark.parametrize("command", [
    "python3 scripts/agent_ws.py run -- echo cargo test",
    "python3 scripts/agent_ws.py run -- cargo build",
    "python3 scripts/agent_ws.py run cargo test",
    "python3 scripts/agent_ws.py gc -- cargo test",
    "python3 scripts/other.py run -- cargo test",
    "python3 agent_ws.py run -- cargo test",
    "python3 scripts/my_agent_ws.py run -- cargo test",
    "python3 Scripts/Agent_WS.py run -- cargo test",
    "python3 -c scripts/agent_ws.py run -- cargo test",
    'python3 "$AGENT_WS_BIN" run -- cargo test',
    "echo python3 scripts/agent_ws.py run -- cargo test",
    "grep 'python3 scripts/agent_ws.py run -- cargo test' docs/agent-ws.md",
])
def test_gate_does_not_count_the_other_forms(command):
    assert not gate.invokes_test_runner(command)


def test_a_github_merge_write_behind_the_wrapper_is_still_a_merge():
    command = "python3 scripts/agent_ws.py run -- gh api -X PUT repos/o/r/pulls/1/merge"
    assert gate.gh_merge_hit(command)
