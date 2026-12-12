"""T413 - upkeep on the newest Claude Code.

AC 3-4: the `Interrupt` hook writes one chained trace record that names who stopped the turn.
AC 5: `wake`'s `stop_reasons.py` prints that reason for an In Progress task.
AC 6: the Stop hooks decide the same whatever `last_assistant_message` holds (Claude Code 2.1.339).
AC 7: `hooks/hooks.json` gains the `Interrupt` entry and keeps every old entry.
"""
import json
import os
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOKS = os.path.join(ROOT, ".claude", "hooks")
INTERRUPT_HOOK = os.path.join(HOOKS, "interrupt_trace.py")
STOP_REASONS = os.path.join(ROOT, "skills", "wake", "scripts", "stop_reasons.py")
HOOKS_JSON = os.path.join(ROOT, "hooks", "hooks.json")

sys.path.insert(0, os.path.join(HOOKS, "lib"))


def kit_project(tmp_path):
    """A temporary kit project: the in-repo hooks are linked in, so `exit_outside_kit_project`
    treats the hook as in-repo and the project root is the temporary folder."""
    project = tmp_path / "project"
    (project / ".claude").mkdir(parents=True)
    os.symlink(HOOKS, project / ".claude" / "hooks")
    (project / "memory").mkdir()
    return project


def run_interrupt(project, tmp_path, payload, task="T999"):
    env = {k: v for k, v in os.environ.items() if k != "CLAUDE_ACTIVE_TASK"}
    env.update({"CLAUDE_PROJECT_DIR": str(project),
                "CLAUDE_TRACE_ANCHOR_DIR": str(tmp_path / "anchors")})
    if task:
        env["CLAUDE_ACTIVE_TASK"] = task
    stdin = payload if isinstance(payload, str) else json.dumps(payload)
    script = str(project / ".claude" / "hooks" / "interrupt_trace.py")
    return subprocess.run([sys.executable, script], input=stdin, env=env,
                          capture_output=True, text=True, timeout=30)


def records(project, task):
    path = project / "memory" / "event-trace" / f"{task}.jsonl"
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def payload(**fields):
    base = {"session_id": "s-1", "transcript_path": "/nonexistent.jsonl", "cwd": "/tmp",
            "hook_event_name": "Interrupt"}
    base.update(fields)
    return base


# --- AC 3: one chained record naming who stopped the turn ------------------------------------

@pytest.mark.parametrize("source", ["user", "session", "system"])
def test_interrupt_writes_one_record_naming_who_stopped(tmp_path, source):
    project = kit_project(tmp_path)
    result = run_interrupt(project, tmp_path, payload(source=source, reason="stop", via="terminal"))
    assert result.returncode == 0
    assert result.stdout == ""
    recs = records(project, "T999")
    assert len(recs) == 1
    rec = recs[0]
    assert rec["event"] == "Interrupt"
    assert rec["tool_name"] == "Interrupt"
    assert rec["stopped_by"] == source
    assert rec["reason"] == "stop"
    assert rec["via"] == "terminal"
    assert rec["session_id"] == "s-1"
    assert isinstance(rec.get("hash"), str) and isinstance(rec.get("prev"), str)


def test_interrupt_record_extends_the_existing_chain(tmp_path):
    project = kit_project(tmp_path)
    run_interrupt(project, tmp_path, payload(source="user", reason="stop"))
    run_interrupt(project, tmp_path, payload(source="system", reason="permission_denied"))
    recs = records(project, "T999")
    assert len(recs) == 2
    assert recs[1]["prev"] == recs[0]["hash"]
    from trace_chain import chain_hash
    for rec in recs:
        body = {k: v for k, v in rec.items() if k != "hash"}
        assert chain_hash(body) == rec["hash"]


def test_interrupt_without_a_task_goes_to_untagged(tmp_path):
    project = kit_project(tmp_path)
    result = run_interrupt(project, tmp_path, payload(source="user", reason="stop"), task=None)
    assert result.returncode == 0
    assert len(records(project, "_untagged")) == 1


# --- AC 4: negative and boundary payloads ------------------------------------------------------

@pytest.mark.parametrize("fields", [{}, {"source": "martian"}, {"source": 7}, {"source": None}])
def test_unknown_or_missing_source_is_recorded_as_unknown(tmp_path, fields):
    project = kit_project(tmp_path)
    result = run_interrupt(project, tmp_path, payload(**fields))
    assert result.returncode == 0
    recs = records(project, "T999")
    assert len(recs) == 1
    assert recs[0]["stopped_by"] == "unknown"
    assert "via" not in recs[0]


def test_unknown_reason_is_recorded_as_other(tmp_path):
    project = kit_project(tmp_path)
    run_interrupt(project, tmp_path, payload(source="user", reason="x" * 500))
    assert records(project, "T999")[0]["reason"] == "other"


@pytest.mark.parametrize("stdin", ["", "not json", "[1, 2]", "null"])
def test_bad_stdin_writes_nothing_and_exits_zero(tmp_path, stdin):
    project = kit_project(tmp_path)
    result = run_interrupt(project, tmp_path, stdin)
    assert result.returncode == 0
    assert result.stdout == ""
    assert not (project / "memory" / "event-trace").exists() or not any(
        (project / "memory" / "event-trace").iterdir())


def test_interrupt_hook_outside_a_kit_project_does_nothing(tmp_path):
    """Run from a plugin copy (not the project's `.claude/hooks`) on a folder that is no kit project."""
    plain = tmp_path / "plain"
    plain.mkdir()
    env = {k: v for k, v in os.environ.items() if k != "CLAUDE_ACTIVE_TASK"}
    env.update({"CLAUDE_PROJECT_DIR": str(plain), "CLAUDE_ACTIVE_TASK": "T999",
                "CLAUDE_TRACE_ANCHOR_DIR": str(tmp_path / "anchors")})
    result = subprocess.run([sys.executable, INTERRUPT_HOOK],
                            input=json.dumps(payload(source="user", reason="stop")),
                            env=env, capture_output=True, text=True, timeout=30)
    assert result.returncode == 0
    assert not (plain / "memory").exists()


# --- AC 5: wake prints why an In Progress task stopped ----------------------------------------

BOARD = """# Board
### Todo
- [ ] **T997** - todo task
### In Progress
- [ ] **T998** - working, last record a tool call
- [ ] **T999** - interrupted
- [ ] **T996** - no trace at all
### Done
- [x] **T995** - done task
"""


def write_trace(project, task, recs):
    folder = project / "memory" / "event-trace"
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / f"{task}.jsonl", "w") as f:
        for rec in recs:
            f.write(json.dumps(rec) + "\n")


def run_stop_reasons(cwd):
    result = subprocess.run([sys.executable, STOP_REASONS], cwd=cwd, capture_output=True,
                            text=True, timeout=30)
    assert result.returncode == 0
    return result.stdout


def test_wake_names_who_stopped_an_in_progress_task(tmp_path):
    project = tmp_path / "p"
    project.mkdir()
    (project / "PROJECT_KANBAN.md").write_text(BOARD)
    tool = {"timestamp": "2026-12-12T10:00:00+00:00", "tool_name": "Bash"}
    stop = {"timestamp": "2026-12-12T10:05:00+00:00", "tool_name": "Interrupt",
            "event": "Interrupt", "stopped_by": "session", "reason": "stop"}
    write_trace(project, "T999", [tool, stop])
    write_trace(project, "T998", [stop, tool])        # stopped, then worked again: not stopped now
    write_trace(project, "T997", [tool, stop])        # Todo: not reported
    write_trace(project, "T995", [tool, stop])        # Done: not reported
    out = run_stop_reasons(project)
    assert out.splitlines() == ["T999 stopped by session (stop) at 2026-12-12T10:05:00+00:00"]


def test_wake_stop_reasons_silent_without_board_or_trace(tmp_path):
    assert run_stop_reasons(tmp_path) == ""
    (tmp_path / "PROJECT_KANBAN.md").write_text(BOARD)
    assert run_stop_reasons(tmp_path) == ""


def test_wake_stop_reasons_skips_a_broken_last_line(tmp_path):
    (tmp_path / "PROJECT_KANBAN.md").write_text(BOARD)
    folder = tmp_path / "memory" / "event-trace"
    folder.mkdir(parents=True)
    stop = {"timestamp": "t1", "tool_name": "Interrupt", "event": "Interrupt",
            "stopped_by": "user", "reason": "stop"}
    (folder / "T999.jsonl").write_text(json.dumps(stop) + "\n{broken")
    assert run_stop_reasons(tmp_path).splitlines() == ["T999 stopped by user (stop) at t1"]


def test_wake_skill_runs_stop_reasons():
    text = open(os.path.join(ROOT, "skills", "wake", "SKILL.md"), encoding="utf-8").read()
    assert 'python3 "${CLAUDE_SKILL_DIR}/scripts/stop_reasons.py"' in text
    assert "⚠ stopped:" in text


# --- AC 6: Stop hooks ignore last_assistant_message --------------------------------------------

STOP_HOOKS = ["stop_review_reminder.py", "stop_auto_mode_check.py", "stop_auto_verify.py"]
EARLIER_REPLY = "Done. T999 is ready for review and verified; merging now."


@pytest.mark.parametrize("hook", STOP_HOOKS)
def test_stop_hooks_do_not_read_last_assistant_message(hook):
    source = open(os.path.join(HOOKS, hook), encoding="utf-8").read()
    assert "last_assistant_message" not in source


@pytest.mark.parametrize("hook", STOP_HOOKS)
def test_stop_hook_decision_is_the_same_for_every_last_message_shape(tmp_path, hook):
    project = tmp_path / "project"
    (project / ".claude").mkdir(parents=True)
    os.symlink(HOOKS, project / ".claude" / "hooks")
    (project / "PROJECT_KANBAN.md").write_text(BOARD)
    transcript = tmp_path / "s-1.jsonl"
    transcript.write_text(json.dumps({"type": "user", "message": {"role": "user",
                                                                  "content": "hello"}}) + "\n")
    env = {k: v for k, v in os.environ.items() if k != "CLAUDE_ACTIVE_TASK"}
    env.update({"CLAUDE_PROJECT_DIR": str(project), "CLAUDE_AUTO_VERIFY": "off",
                "CLAUDE_TRACE_ANCHOR_DIR": str(tmp_path / "anchors"), "HOME": str(tmp_path)})
    base = {"session_id": "s-1", "transcript_path": str(transcript), "cwd": str(project),
            "hook_event_name": "Stop", "stop_hook_active": False}
    shapes = [dict(base), {**base, "last_assistant_message": ""},
              {**base, "last_assistant_message": None},
              {**base, "last_assistant_message": EARLIER_REPLY}]
    outcomes = []
    for shape in shapes:
        r = subprocess.run([sys.executable, str(project / ".claude" / "hooks" / hook)],
                           input=json.dumps(shape), env=env, cwd=project,
                           capture_output=True, text=True, timeout=60)
        outcomes.append((r.returncode, r.stdout, r.stderr))
    assert all(o == outcomes[0] for o in outcomes), outcomes


# --- AC 7: hooks.json registers Interrupt and keeps every old entry ---------------------------

BASE_EVENTS = {"PostToolUse", "PreToolUse", "Stop", "SubagentStop", "SessionStart"}


def test_hooks_json_registers_the_interrupt_hook_once():
    data = json.load(open(HOOKS_JSON, encoding="utf-8"))["hooks"]
    entries = data.get("Interrupt")
    assert isinstance(entries, list) and len(entries) == 1
    commands = [h["command"] for h in entries[0]["hooks"]]
    assert commands == [
        "grep -qsF '$CLAUDE_PROJECT_DIR\\\"/.claude/hooks/interrupt_trace.py' "
        "\"$CLAUDE_PROJECT_DIR/.claude/settings.json\" || "
        "python3 \"${CLAUDE_PLUGIN_ROOT}/.claude/hooks/interrupt_trace.py\""]
    assert "matcher" not in entries[0]


def test_hooks_json_keeps_every_entry_of_main():
    """A7-style: no entry that `main` has is removed or changed."""
    old = subprocess.run(["git", "show", "main:hooks/hooks.json"], cwd=ROOT,
                         capture_output=True, text=True)
    if old.returncode != 0:
        pytest.skip("no `main` ref in this checkout")
    before = json.loads(old.stdout)["hooks"]
    after = json.load(open(HOOKS_JSON, encoding="utf-8"))["hooks"]
    for event, entries in before.items():
        if event == "Interrupt":
            continue
        assert after.get(event) == entries, event
    assert set(before) - {"Interrupt"} <= set(after)


# --- AC 5 (B4): the stop is found in the task's own worktree too ------------------------------

def _git(cwd, *args):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True,
                   env={**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
                        "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"})


def test_wake_finds_the_stop_in_the_task_worktree(tmp_path):
    """A session started in the task's worktree writes its trace there (`project_root()` is the
    session's folder); `wake` runs in the main checkout and must still see the stop."""
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-q", "-b", "main")
    (repo / "PROJECT_KANBAN.md").write_text(BOARD)
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "init")
    wt = tmp_path / "wt-T999"
    _git(repo, "worktree", "add", "-q", "-b", "feat/t999-x", str(wt))
    other = tmp_path / "wt-T998"
    _git(repo, "worktree", "add", "-q", "-b", "feat/t998-y", str(other))
    stop = {"timestamp": "2026-12-12T10:05:00+00:00", "tool_name": "Interrupt",
            "event": "Interrupt", "stopped_by": "user", "reason": "stop"}
    write_trace(wt, "T999", [stop])
    write_trace(other, "T999", [stop])               # another task's worktree: not T999's
    write_trace(repo, "T998", [{"timestamp": "t", "tool_name": "Bash"}])
    assert run_stop_reasons(repo).splitlines() == [
        "T999 stopped by user (stop) at 2026-12-12T10:05:00+00:00"]


def test_wake_takes_the_latest_record_across_main_and_worktree(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-q", "-b", "main")
    (repo / "PROJECT_KANBAN.md").write_text(BOARD)
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "init")
    wt = tmp_path / "wt-T999"
    _git(repo, "worktree", "add", "-q", "-b", "feat/t999-x", str(wt))
    stop = {"timestamp": "2026-12-12T10:05:00+00:00", "tool_name": "Interrupt",
            "event": "Interrupt", "stopped_by": "user", "reason": "stop"}
    later = {"timestamp": "2026-12-12T11:00:00+00:00", "tool_name": "Bash"}
    write_trace(wt, "T999", [stop])
    write_trace(repo, "T999", [later])               # the main session worked on it after the stop
    assert run_stop_reasons(repo) == ""
