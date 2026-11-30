"""T237: a gate that crashes on well-formed input must answer, never exit 1 and let the call run.

The harness treats exit 1 with no decision as a hook error that does not block. The merge gate and
the spawn gate answer `block`; the sensitive-path gate answers `ask`.
"""
import io
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

HOOKS = Path(__file__).resolve().parents[1]
MERGE = "pre_bash_block_unsafe_merge.py"
SPAWN = "pre_agent_validate_guide.py"
SENSITIVE = "pre_tool_sensitive_path.py"


def _kit(tmp_path):
    """A throwaway kit project that holds a copy of the hooks."""
    project = tmp_path / "project"
    shutil.copytree(HOOKS, project / ".claude" / "hooks",
                    ignore=shutil.ignore_patterns("tests", "__pycache__", ".state"))
    shutil.copy(HOOKS.parent / "sensitive-paths.txt", project / ".claude" / "sensitive-paths.txt")
    (project / "tasks").mkdir()
    (project / "PROJECT_KANBAN.md").write_text("## Board\n\n### Todo\n", encoding="utf-8")
    return project


def _load(project, name, monkeypatch):
    monkeypatch.setenv("CLAUDE_PROJECT_DIR", str(project))
    monkeypatch.chdir(project)
    path = project / ".claude" / "hooks" / name
    source = path.read_text(encoding="utf-8").rstrip()
    if source.endswith("\nmain()"):
        source = source[: -len("main()")]
    namespace = {"__file__": str(path), "__name__": "gate_under_test"}
    exec(compile(source, str(path), "exec"), namespace)
    return namespace


def _run(namespace, event, monkeypatch, capsys):
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(event)))
    capsys.readouterr()
    code = 0
    try:
        namespace["main"]()
    except SystemExit as exit_:
        code = exit_.code or 0
    out = capsys.readouterr()
    return code, out.out, out.err


def _boom(*_args, **_kwargs):
    raise RuntimeError("t237-boom")


def _bash(command, project):
    return {"tool_name": "Bash", "tool_input": {"command": command}, "cwd": str(project)}


# the helper each case breaks is one `main()` calls with no guard of its own
CASES = {
    "merge-early": (MERGE, "strip_heredoc_bodies", lambda p: _bash("git push origin main", p)),
    "merge-board": (MERGE, "pushed_task_ids", lambda p: _bash("git push origin main", p)),
    "spawn": (SPAWN, "extract_structural_task_ids",
              lambda p: {"tool_name": "Agent", "tool_input": {"prompt": "Task ID: T900"}}),
    "sensitive": (SENSITIVE, "project_dir", lambda p: _bash("cat .env", p)),
}


@pytest.mark.parametrize("case", sorted(CASES))
def test_t237_a_crash_answers_and_never_passes(tmp_path, monkeypatch, capsys, case):
    name, helper, event = CASES[case]
    project = _kit(tmp_path)
    namespace = _load(project, name, monkeypatch)
    assert helper in namespace, f"{name} has no {helper}"
    namespace[helper] = _boom
    code, out, err = _run(namespace, event(project), monkeypatch, capsys)
    assert code == 0
    answers = [json.loads(line) for line in out.splitlines() if line.strip()]
    assert len(answers) == 1, out
    if name == SENSITIVE:
        decision = answers[0]["hookSpecificOutput"]["permissionDecision"]
        reason = answers[0]["hookSpecificOutput"]["permissionDecisionReason"]
        assert decision == "ask"
    else:
        assert answers[0]["decision"] == "block"
        reason = answers[0]["reason"]
        assert name in reason and "Edit" in reason, "the reason must say how to repair"
    assert "RuntimeError" in reason
    assert "t237-boom" in err, "the traceback goes to stderr"


def test_t237_an_unreadable_board_blocks_a_push(tmp_path, monkeypatch, capsys):
    project = _kit(tmp_path)
    (project / "PROJECT_KANBAN.md").write_bytes(b"\xff\xfe\x00 not utf-8 \xff")
    namespace = _load(project, MERGE, monkeypatch)
    code, out, _ = _run(namespace, _bash("git push origin main", project), monkeypatch, capsys)
    assert code == 0 and json.loads(out.splitlines()[-1])["decision"] == "block"


def test_t237_a_crash_behind_the_early_exit_does_not_touch_a_harmless_command(
        tmp_path, monkeypatch, capsys):
    project = _kit(tmp_path)
    namespace = _load(project, MERGE, monkeypatch)
    namespace["pushed_task_ids"] = _boom
    code, out, _ = _run(namespace, _bash("ls", project), monkeypatch, capsys)
    assert (code, out) == (0, "")


def test_t237_the_real_process_blocks_when_a_library_function_raises(tmp_path):
    project = _kit(tmp_path)
    library = project / ".claude" / "hooks" / "lib" / "shell_data.py"
    library.write_text(library.read_text(encoding="utf-8")
                       + "\n\ndef strip_heredoc_bodies(*_a, **_k):\n    raise RuntimeError('t237-boom')\n",
                       encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE_")}
    env["CLAUDE_PROJECT_DIR"] = str(project)
    done = subprocess.run(
        [sys.executable, "-B", str(project / ".claude" / "hooks" / MERGE)],
        input=json.dumps(_bash("git push origin main", project)), capture_output=True, text=True,
        cwd=project, env=env, timeout=60)
    assert done.returncode == 0, done.stderr
    assert json.loads(done.stdout)["decision"] == "block"
