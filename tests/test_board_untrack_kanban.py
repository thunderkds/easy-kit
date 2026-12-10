"""T162 — online mode stops tracking PROJECT_KANBAN.md in git; local mode keeps it.

  AC1 — online `init` in a git repo: one `.gitignore` line, the file leaves the index, stays on
        disk, and init says what it did
  AC2 — outside a git repo, or declined: nothing about git changes, init still succeeds
  AC3 — `pull` with the file still tracked prints one hint line; exit code unchanged
  AC4 — online, board file missing after the pre-merge pull: push and merge are blocked
  AC5 — local mode: no change, a missing board file still allows
  AC6 — the other readers of the board file do not crash when it is missing

Run with: python3 -m pytest tests/test_board_untrack_kanban.py -v
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from test_board_init import run_init  # noqa: E402
from test_pull_moments import clean_env, make_project  # noqa: E402

BOARD_FILE = "PROJECT_KANBAN.md"
MCP_ANSWERS = ["2", "ENG", "Hung", "n"]
HINT_COMMAND = "git rm --cached PROJECT_KANBAN.md"


def git(root, *args):
    env = clean_env(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull)
    return subprocess.run(["git", "-C", str(root), "-c", "user.email=t@example.com",
                           "-c", "user.name=t", *args],
                          capture_output=True, text=True, env=env, check=True).stdout


def tracked(root):
    return git(root, "ls-files", "--", BOARD_FILE).strip() != ""


def repo(root, gitignore=None, track=True):
    root.mkdir(parents=True, exist_ok=True)
    git(root, "init", "-q", "-b", "main")
    (root / BOARD_FILE).write_text("# board\n### Todo\n")
    if gitignore is not None:
        (root / ".gitignore").write_text(gitignore)
    if track:
        git(root, "add", "-A")
        git(root, "commit", "-qm", "start")
    return root


def board_lines(root):
    return [line for line in (root / ".gitignore").read_text().splitlines()
            if line.strip().lstrip("/") == BOARD_FILE]


# --- AC1 ------------------------------------------------------------------------------------

def test_init_untracks_ignores_and_keeps_the_file(tmp_path):
    root = repo(tmp_path / "p", gitignore="node_modules/\n")
    code, out, err, _ = run_init(root, MCP_ANSWERS)
    assert code == 0, err
    assert not tracked(root)
    assert (root / BOARD_FILE).read_text() == "# board\n### Todo\n"
    assert (root / ".gitignore").read_text() == "node_modules/\nPROJECT_KANBAN.md\n"
    assert BOARD_FILE in out and ".gitignore" in out
    assert "teammate" in out and "board_sync.py pull" in out


def test_init_creates_gitignore_when_missing(tmp_path):
    root = repo(tmp_path / "p")
    assert run_init(root, MCP_ANSWERS)[0] == 0
    assert (root / ".gitignore").read_text() == "PROJECT_KANBAN.md\n"


def test_init_adds_a_newline_before_its_line(tmp_path):
    root = repo(tmp_path / "p", gitignore="node_modules/")
    assert run_init(root, MCP_ANSWERS)[0] == 0
    assert (root / ".gitignore").read_text() == "node_modules/\nPROJECT_KANBAN.md\n"


@pytest.mark.parametrize("existing", ["PROJECT_KANBAN.md\n", "/PROJECT_KANBAN.md  \n",  # trailing spaces only: git honours it (T404: leading spaces do not)
                                      "/PROJECT_KANBAN.md\r\n"])
def test_init_does_not_duplicate_the_line(tmp_path, existing):
    root = repo(tmp_path / "p", gitignore=existing, track=False)
    before = (root / ".gitignore").read_bytes()
    assert run_init(root, MCP_ANSWERS)[0] == 0
    assert (root / ".gitignore").read_bytes() == before


def test_init_twice_keeps_one_line(tmp_path):
    root = repo(tmp_path / "p")
    assert run_init(root, MCP_ANSWERS)[0] == 0
    assert run_init(root, ["y", *MCP_ANSWERS])[0] == 0
    assert len(board_lines(root)) == 1


def test_init_ignores_the_file_even_when_not_tracked_yet(tmp_path):
    root = repo(tmp_path / "p", track=False)
    code, out, err, _ = run_init(root, MCP_ANSWERS)
    assert code == 0, err
    assert len(board_lines(root)) == 1 and (root / BOARD_FILE).is_file()
    assert "removed" not in out


def test_staged_and_unstaged_edits_keep_the_working_file(tmp_path):
    root = repo(tmp_path / "p")
    (root / BOARD_FILE).write_text("staged\n")
    git(root, "add", BOARD_FILE)
    (root / BOARD_FILE).write_text("newer on disk\n")
    code, out, err, _ = run_init(root, MCP_ANSWERS)
    assert code == 0, err
    assert (root / BOARD_FILE).read_text() == "newer on disk\n"
    # git refuses without -f; init leaves the index alone and names the command
    assert tracked(root) and HINT_COMMAND in out + err


def test_unwritable_gitignore_leaves_git_alone(tmp_path):
    root = repo(tmp_path / "p")
    (root / ".gitignore").mkdir()
    code, out, err, _ = run_init(root, MCP_ANSWERS)
    assert code == 0, err
    assert tracked(root), "untracked but not ignored would re-add it on the next `git add -A`"
    assert HINT_COMMAND in out + err


# --- AC2 ------------------------------------------------------------------------------------

def test_outside_a_git_repo_nothing_about_git_changes(tmp_path, monkeypatch):
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path))
    root = tmp_path / "p"
    root.mkdir()
    (root / BOARD_FILE).write_text("x\n")
    code, out, err, _ = run_init(root, MCP_ANSWERS)
    assert code == 0, err
    assert not (root / ".gitignore").exists() and ".gitignore" not in out + err


def test_declined_init_changes_nothing_in_git(tmp_path):
    root = repo(tmp_path / "p")
    (root / ".claude").mkdir()
    (root / ".claude" / "board.json").write_text("{}")
    code, *_ = run_init(root, ["n"])
    assert code == 0 and tracked(root) and not (root / ".gitignore").exists()


def test_failed_init_changes_nothing_in_git(tmp_path):
    root = repo(tmp_path / "p")
    code, *_ = run_init(root, ["2", "ENG"])
    assert code != 0 and tracked(root) and not (root / ".gitignore").exists()


def test_git_environment_cannot_point_the_removal_elsewhere(tmp_path, monkeypatch):
    other = repo(tmp_path / "other")
    root = repo(tmp_path / "p")
    monkeypatch.setenv("GIT_DIR", str(other / ".git"))
    monkeypatch.setenv("GIT_WORK_TREE", str(other))
    assert run_init(root, MCP_ANSWERS)[0] == 0
    monkeypatch.delenv("GIT_DIR")
    monkeypatch.delenv("GIT_WORK_TREE")
    assert tracked(other) and not tracked(root)


# --- AC3 ------------------------------------------------------------------------------------

def run_pull(project):
    return subprocess.run([sys.executable, str(project / "scripts" / "board_sync.py"), "pull"],
                          capture_output=True, text=True, cwd=project, timeout=60,
                          env=clean_env())


def hint_lines(done):
    return [line for line in (done.stdout + done.stderr).splitlines() if HINT_COMMAND in line]


def test_pull_hints_when_the_board_file_is_tracked(tmp_path):
    project = make_project(tmp_path)
    (project / BOARD_FILE).write_text("old\n")
    git(project, "init", "-q", "-b", "main")
    git(project, "add", BOARD_FILE)
    done = run_pull(project)
    assert done.returncode == 0, done.stderr
    lines = hint_lines(done)
    assert len(lines) == 1 and ".gitignore" in lines[0] and BOARD_FILE in lines[0]
    assert tracked(project), "pull must only hint, never change the index"


def test_pull_prints_no_hint_when_untracked_or_outside_git(tmp_path, monkeypatch):
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path))
    project = make_project(tmp_path)
    done = run_pull(project)
    assert done.returncode == 0 and hint_lines(done) == []
    git(project, "init", "-q", "-b", "main")
    done = run_pull(project)
    assert done.returncode == 0 and hint_lines(done) == []


# --- AC4 / AC5 ------------------------------------------------------------------------------

def gate(project, command):
    event = {"tool_name": "Bash", "tool_input": {"command": command}, "cwd": str(project)}
    return subprocess.run(
        [sys.executable, str(project / ".claude" / "hooks" / "pre_bash_block_unsafe_merge.py")],
        input=json.dumps(event), capture_output=True, text=True, cwd=project, timeout=60,
        env=clean_env(CLAUDE_PROJECT_DIR=str(project)))


COMMANDS = ["git push origin main", "git merge fix/t900-x"]


@pytest.mark.parametrize("command", COMMANDS)
def test_online_missing_board_after_a_failed_pull_blocks(tmp_path, command):
    project = make_project(tmp_path)
    (project / "board.json").unlink()  # the fake board source: the pull fails
    done = gate(project, command)
    assert done.returncode == 0, done.stderr
    verdict = json.loads(done.stdout)
    assert verdict["decision"] == "block"
    assert "python3 scripts/board_sync.py pull" in verdict["reason"]
    assert "using cache" in verdict["reason"] or "unreachable" in verdict["reason"]


@pytest.mark.parametrize("command", COMMANDS)
def test_online_pull_that_recreates_the_board_does_not_block_for_it(tmp_path, command):
    project = make_project(tmp_path)
    (project / "board.json").write_text("[]")
    done = gate(project, command)
    assert done.returncode == 0, done.stderr
    assert "PROJECT_KANBAN.md is missing" not in done.stdout
    assert (project / BOARD_FILE).is_file()


@pytest.mark.parametrize("command", COMMANDS)
def test_local_missing_board_still_allows(tmp_path, command):
    project = make_project(tmp_path, online=False)
    done = gate(project, command)
    assert (done.returncode, done.stdout) == (0, ""), done.stderr


def unusable_project(tmp_path):
    """T408: `.claude/board.json` exists but is not JSON (board mode `unusable`), no board file.
    `board_sync.py` is swapped for a script that leaves a marker, so a pull would show."""
    project = make_project(tmp_path, online=False)
    (project / ".claude" / "board.json").write_text("{not json")
    (project / "scripts" / "board_sync.py").write_text(
        "from pathlib import Path\nPath(__file__).with_name('pulled').write_text('x')\n")
    return project


@pytest.mark.parametrize("command", COMMANDS)
def test_unusable_board_json_missing_board_blocks(tmp_path, command):
    project = unusable_project(tmp_path)
    done = gate(project, command)
    assert done.returncode == 0, done.stderr
    verdict = json.loads(done.stdout)
    assert verdict["decision"] == "block"
    assert ".claude/board.json" in verdict["reason"]
    assert "cannot be read" in verdict["reason"]
    assert "fix .claude/board.json, then retry" in verdict["reason"]
    assert "the user's decision, not a fix" in verdict["reason"]  # T408 decision 2: no bypass hint
    assert not (project / "scripts" / "pulled").exists()  # AC 6: no pull in `unusable`


def test_unusable_board_json_does_not_block_other_commands(tmp_path):
    project = unusable_project(tmp_path)
    done = gate(project, "git status")
    assert (done.returncode, done.stdout) == (0, ""), done.stderr


def test_online_missing_board_does_not_block_other_commands(tmp_path):
    project = make_project(tmp_path)
    (project / "board.json").unlink()
    done = gate(project, "git status")
    assert (done.returncode, done.stdout) == (0, ""), done.stderr


def test_local_init_never_happens_without_a_board(tmp_path):
    root = repo(tmp_path / "p")
    code, *_ = run_init(root, [], tty=False)
    assert code == 0 and tracked(root) and not (root / ".gitignore").exists()


# --- AC6 ------------------------------------------------------------------------------------

READER_HOOKS = [
    ("post_write_register_task.py",
     {"tool_name": "Write", "tool_input": {"file_path": "tasks/TASK_GUIDE_ENG-170.md"}}),
    ("post_agent_move_to_review.py", {"tool_name": "Agent", "tool_input": {"prompt": "ENG-170"}}),
    ("stop_review_reminder.py", {}),
    ("pre_agent_validate_guide.py",
     {"tool_name": "Agent", "tool_input": {"prompt": "implement ENG-170"}}),
    ("stop_auto_verify.py", {}),
    ("stop_auto_mode_check.py", {}),
    ("pre_tool_locked_oracle.py",
     {"tool_name": "Edit", "tool_input": {"file_path": "tasks/TASK_GUIDE_ENG-170.md"}}),
]


@pytest.mark.parametrize("name,event", READER_HOOKS, ids=[n for n, _ in READER_HOOKS])
def test_reader_hooks_do_not_crash_without_the_board_file(tmp_path, name, event):
    project = make_project(tmp_path)
    assert not (project / BOARD_FILE).exists()
    done = subprocess.run(
        [sys.executable, str(project / ".claude" / "hooks" / name)],
        input=json.dumps({**event, "cwd": str(project)}), capture_output=True, text=True,
        cwd=project, timeout=60, env=clean_env(CLAUDE_PROJECT_DIR=str(project)))
    assert "Traceback" not in done.stderr, done.stderr
    assert done.returncode in (0, 2), done.stderr


ROOT = Path(__file__).resolve().parent.parent
READER_SCRIPTS = [
    ["skills/wake/scripts/dirty_worktrees.py"],
    ["scripts/lane_check.py", "tasks/TASK_GUIDE_ENG-170.md"],
]


@pytest.mark.parametrize("command", READER_SCRIPTS, ids=lambda c: c[0])
def test_reader_scripts_do_not_crash_without_the_board_file(tmp_path, command):
    root = repo(tmp_path / "p", track=False)
    (root / BOARD_FILE).unlink()
    (root / "README.md").write_text("x\n")
    git(root, "add", "-A")
    git(root, "commit", "-qm", "start")
    done = subprocess.run([sys.executable, str(ROOT / command[0]), *command[1:]],
                          capture_output=True, text=True, cwd=root, timeout=60, env=clean_env())
    assert "Traceback" not in done.stderr, done.stderr


# --- T404 (T162 review P2-1): git decides whether the board file is already ignored ------------

@pytest.mark.parametrize("gitignore", ["  PROJECT_KANBAN.md\n", "PROJECT_KANBAN.md\n!PROJECT_KANBAN.md\n"])
def test_a_line_git_does_not_honour_gets_a_real_ignore_line(tmp_path, gitignore):
    root = repo(tmp_path / "p", gitignore=gitignore)
    assert run_init(root, MCP_ANSWERS)[0] == 0
    assert not tracked(root)
    assert subprocess.run(["git", "-C", str(root), "check-ignore", "-q", "--no-index", BOARD_FILE],
                          env=clean_env(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull)
                          ).returncode == 0
    assert (root / ".gitignore").read_text() == gitignore + "PROJECT_KANBAN.md\n"


def test_a_board_file_already_ignored_by_a_wider_pattern_adds_no_line(tmp_path):
    root = repo(tmp_path / "p", gitignore="PROJECT_*.md\n")
    assert run_init(root, MCP_ANSWERS)[0] == 0
    assert (root / ".gitignore").read_text() == "PROJECT_*.md\n"
