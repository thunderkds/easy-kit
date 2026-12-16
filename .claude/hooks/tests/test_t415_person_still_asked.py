#!/usr/bin/env python3
"""T415 AC 9 — where a person is still asked after the full-automation slices (T422-T425).

Covered here, each with the hook or doctrine that holds it:
  * force push: the merge gate refuses `git push --force` of the ticket's own branch under
    `[admin]`, with a passed auto verify (only a plain push is allowed);
  * a secret: the sensitive-path hook asks before a write to `.env` when no tag holds;
  * a deploy: `docs/claude-md/tracks.md` keeps `release-plan` a plan, never a deploy.

Not covered, recorded in `tasks/TASK_REVIEW_T415.md` for the owner (2026-12-16):
  * `git reset --hard`, `git branch -D`, `git clean -f`: no hook in this repo's settings asks;
    `skills/git-guardrails-claude-code/scripts/block-dangerous-git.sh` exists but is not wired,
    and as written it also blocks every `git push`;
  * a secret under `[admin]`: the sensitive-path hook logs the write and does not ask (T371,
    kept by the owner in T399);
  * an incident close: no doctrine names it.

Run with: python3 -m pytest .claude/hooks/tests/test_t415_person_still_asked.py -q -p no:cacheprovider
"""
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_merge_gate_t210 import PUSH, gate, kanban  # noqa: E402
from test_admin_tag import auto_verified, reason, session  # noqa: E402
from test_pre_tool_sensitive_path import HOOK, decision, run_hook, write_broad_list  # noqa: E402

assert gate  # the fixture, imported for pytest

ROOT = Path(__file__).resolve().parents[3]


@pytest.mark.parametrize("command", [
    PUSH + " --force origin feat/t900-x", PUSH + " -f origin feat/t900-x",
    PUSH + " --force-with-lease origin feat/t900-x", PUSH + " origin +feat/t900-x"])
def test_ac9_force_push_of_the_own_branch_is_refused_under_admin(gate, tmp_path, command):
    fx = gate(kanban(ready=("T900",)))
    auto_verified(fx)
    path = session(tmp_path, fx, "do T900 [admin]")
    assert reason(PUSH + " origin feat/t900-x", fx.wt, path) is None  # control: a plain push
    assert reason(command, fx.wt, path) is not None


def test_ac9_a_secret_write_asks_when_no_tag_holds(tmp_path):
    project = str(tmp_path)
    os.makedirs(os.path.join(project, ".claude"))
    os.makedirs(os.path.join(project, "tasks"))
    write_broad_list(project)
    Path(project, "PROJECT_KANBAN.md").write_text("### Todo\n", encoding="utf-8")
    proc = run_hook({"tool_name": "Write", "cwd": project,
                     "tool_input": {"file_path": os.path.join(project, ".env"), "content": "K=1"}},
                    project, hook=HOOK)
    out = decision(proc)
    assert out is not None and out.get("permissionDecision") == "ask", proc.stdout + proc.stderr


def test_ac9_release_plan_never_deploys():
    text = (ROOT / "docs" / "claude-md" / "tracks.md").read_text(encoding="utf-8")
    assert "`release-plan` is a planner, not a deployer" in text
    assert "never a deploy" in text
