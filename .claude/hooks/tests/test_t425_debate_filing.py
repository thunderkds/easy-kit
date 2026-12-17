#!/usr/bin/env python3
"""T425 — an Advocate or Scanner call carries `Task ID: {task_id}`, so the trace hook files it under its task.

An Advocate call with no task ID lands in `memory/event-trace/_untagged.jsonl`, and the Stop check
counts that file only for the last `CLAUDE_AUTO_CHECK_WINDOW_S` (6 h). A line `Task ID: <ID>` after the
fixed first line files the record in `<ID>.jsonl`, which has no such limit (T415 E5-A).

  AC 1 — both templates hold `Task ID: {task_id}` as the second line; the first line is unchanged.
  AC 2 — `SKILL.md` says to fill it, to drop it when the task is `none`, and the old sentence is gone.
  AC 3 — the trace hook files the filled template in `<ID>.jsonl`, not `_untagged.jsonl`.
  AC 4 — 3 such records dated 7 h ago, same session, after the first change: the Stop check counts them.
  AC 5 — the same records in `_untagged.jsonl` (no line), or before the first change: not counted.
  AC 6 — `is_advocate_call` still matches the filled template.

Run with: python3 -B -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t425_debate_filing.py
"""
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

HOOKS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HOOKS))

import stop_auto_mode_check as stop  # noqa: E402
from test_stop_attribution_t287 import (  # noqa: E402
    ROOT, T242_PAUSE, Session, kit_project, t242_project, t242_reviewed, trace)

REFS = ROOT / "skills" / "resolve-question" / "references"
SKILL = ROOT / "skills" / "resolve-question" / "SKILL.md"
HOUR = timedelta(hours=1)


def _block(name):
    return (REFS / name).read_text(encoding="utf-8").split("```")[1].strip("\n").splitlines()


def _advocate(n, task_id=None, question="how to shrink the plugin install?"):
    """An Advocate `Agent` call built from `references/advocate.md`, `{task_id}` filled."""
    lines = _block("advocate.md")
    if task_id is None:
        lines = [x for x in lines if "{task_id}" not in x]
    text = "\n".join(lines).replace("{question}", question)
    if task_id is not None:
        text = text.replace("{task_id}", task_id)
    return {"description": f"Advocate {n}: {question}", "subagent_type": "Explore", "prompt": text}


# -- AC 1 / AC 6 ---------------------------------------------------------------------------------
def test_ac1_advocate_template_second_line_is_the_task_id_line():
    lines = _block("advocate.md")
    assert lines[0] == "Using the repo, answer alone: {question}"
    assert lines[1] == "Task ID: {task_id}"


def test_ac1_scanner_template_second_line_is_the_task_id_line():
    lines = _block("scanner.md")
    assert lines[0] == "Read-only search. Answer from the repository: {question}"
    assert lines[1] == "Task ID: {task_id}"


def test_ac6_is_advocate_call_matches_the_filled_template():
    call = _advocate(1, "T951")
    assert stop.is_advocate_call({"tool_name": "Agent", "summary": json.dumps(call)})


# -- AC 2 ----------------------------------------------------------------------------------------
def test_ac2_skill_says_to_fill_the_line_and_drop_it_for_task_none():
    body = SKILL.read_text(encoding="utf-8")
    assert "never the asking task's ID" not in body
    assert body.count("{task_id}") >= 2  # the Scanner step and the Debate step
    assert "task=none" in body and "drop the" in body
    assert "step budget" in body


# -- AC 3 ----------------------------------------------------------------------------------------
def test_ac3_the_filled_advocate_is_filed_under_its_task_not_untagged(tmp_path):
    project = kit_project(tmp_path, [], {})
    s = Session(project, tmp_path)  # no session task pointer
    s.call("Agent", _advocate(1, "T951"))
    assert [r["tool_name"] for r in trace(project, "T951")] == ["Agent"]
    assert trace(project, "_untagged") == []


def test_ac3_a_session_pointer_for_another_task_wins_over_the_prompt_line(tmp_path):
    """Decision (guide Edge Case 3): `resolve_task_id` reads the session pointer (slot 3) before the
    prompt line (slot 6), so with a pointer at T241 the call is filed under T241, as every call is today."""
    project = kit_project(tmp_path, [], {})
    s = Session(project, tmp_path)
    s.point_at("T241")
    s.call("Agent", _advocate(1, "T951"))
    assert len(trace(project, "T241")) == 1
    assert trace(project, "T951") == []


# -- AC 4 / AC 5 ---------------------------------------------------------------------------------
def _shift_transcript(s, delta):
    out = []
    for line in s.transcript.read_text(encoding="utf-8").splitlines():
        entry = json.loads(line)
        if "timestamp" in entry:
            entry["timestamp"] = (datetime.fromisoformat(entry["timestamp"]) - delta).isoformat()
        out.append(json.dumps(entry))
    s.transcript.write_text("\n".join(out) + "\n", encoding="utf-8")


def _age_agent_records(project, age):
    """Date every Agent record, wherever the trace hook filed it, `age` ago."""
    for path in (project / "memory" / "event-trace").glob("*.jsonl"):
        _age_file(path, age)


def _age_file(path, age):
    lines = []
    for line in path.read_text(encoding="utf-8").splitlines():
        record = json.loads(line)
        if record.get("tool_name") == "Agent":
            record["timestamp"] = (datetime.now(timezone.utc) - age).isoformat()
        lines.append(json.dumps(record))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _debate_run(tmp_path, task_line, work_age=9 * HOUR, record_age=7 * HOUR):
    """T242, whose first change in this session is `work_age` old; 3 Advocates through the real trace
    hook with no session pointer, then their records dated `record_age` ago."""
    project = t242_project(tmp_path)
    s = t242_reviewed(project, tmp_path)
    _shift_transcript(s, work_age)
    (project / ".claude" / "hooks" / ".state" / "active_task.d" / s.sid).unlink()
    for n in (1, 2, 3):
        s.call("Agent", _advocate(n, "T242" if task_line else None))
    _age_agent_records(project, record_age)
    return s


def test_ac4_three_filed_records_seven_hours_old_count(tmp_path):
    reason, stderr = _debate_run(tmp_path, True).stop()
    assert reason is None, (reason, stderr)


def test_ac5_the_same_records_without_the_line_are_untagged_and_not_counted(tmp_path):
    s = _debate_run(tmp_path, False)
    reason, _ = s.stop()
    assert reason and T242_PAUSE in reason, reason


def test_ac5_filed_records_dated_before_the_first_change_are_not_counted(tmp_path):
    s = _debate_run(tmp_path, True, work_age=5 * HOUR, record_age=7 * HOUR)
    reason, _ = s.stop()
    assert reason and T242_PAUSE in reason, reason


# -- round 1: a task with an ID but no guide (every minimal-track task) --------------------------
def _gate(project, tmp_path, tool_input):
    """The real spawn gate `pre_agent_validate_guide.py`: its block reason, or None when it allows."""
    import subprocess
    from test_stop_attribution_t287 import hook_env
    event = {"session_id": "s1", "hook_event_name": "PreToolUse", "tool_name": "Agent",
             "tool_input": tool_input, "cwd": str(project)}
    done = subprocess.run([sys.executable, str(project / ".claude" / "hooks" /
                                               "pre_agent_validate_guide.py")],
                          input=json.dumps(event), capture_output=True, text=True, cwd=project,
                          env=hook_env(project, tmp_path), timeout=60)
    out = json.loads(done.stdout) if done.stdout.strip() else {}
    return out.get("reason") if out.get("decision") == "block" else None


def _guideless(tmp_path):
    return kit_project(tmp_path, [], {"tasks/MINIMAL_LOG.md": "# Minimal log\n\n## T951 — x\nMode: auto\n"})


def test_r1_the_filled_scanner_for_a_guideless_task_is_refused_so_skill_says_to_drop_the_line(tmp_path):
    """The gate refuses `Task ID: <ID>` with no guide; SKILL.md and both templates must say to drop the
    line then, and the prompt with the line dropped must be allowed."""
    project = _guideless(tmp_path)
    scanner = "\n".join(_block("scanner.md")).replace("{question}", "q").replace("{area}", "a")
    refused = _gate(project, tmp_path, {"subagent_type": "Explore",
                                        "prompt": scanner.replace("{task_id}", "T951")})
    assert refused and "missing TASK_GUIDE" in refused
    dropped = "\n".join(x for x in scanner.splitlines() if "{task_id}" not in x)
    assert _gate(project, tmp_path, {"subagent_type": "Explore", "prompt": dropped}) is None
    for text in (SKILL.read_text(encoding="utf-8"), (REFS / "advocate.md").read_text(encoding="utf-8"),
                 (REFS / "scanner.md").read_text(encoding="utf-8")):
        assert "has no guide" in text


def test_r1_skill_drops_the_line_for_a_guideless_task_in_both_steps():
    body = SKILL.read_text(encoding="utf-8")
    assert body.count("has no guide") >= 2  # step 3 and the Debate step


def test_r1_skill_stays_under_the_codex_cap():
    assert SKILL.stat().st_size <= 8192


def test_r1_tracks_md_no_longer_says_advocate_prompts_carry_no_task_id():
    text = " ".join((ROOT / "docs" / "claude-md" / "tracks.md").read_text(encoding="utf-8").split())
    assert "prompts carry no task ID" not in text
