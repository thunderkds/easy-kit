#!/usr/bin/env python3
"""T415 AC 7 — one whole extended-track ticket runs end to end with zero owner prompts, and the
same run is refused at the merge when a check is missing (`tasks/TASK_GUIDE_T415.md`).

The run, all in a constructed repo, with every git merge or push first put to the real merge gate:
  1. the ticket T900 works in its own worktree and adds a `memory/learnings.md` bullet;
  2. `main` moves and adds a bullet at the same place (the conflict of E6);
  3. `git merge main` in the ticket's worktree: the gate allows it (T422), the merge stops;
  4. `scripts/merge_keep_both.py` resolves it, keeping both bullets (T424); commit;
  5. re-check: a fresh reviewer record and a hook pass for the new tip;
  6. `[admin] merge T900` from the main checkout: the gate allows it; the merge lands.
Zero owner prompts = the gate returns no block reason for any git merge or push the session runs.
Not covered here (review round 1): step 5 writes the pass and reviewer records the way the hook and
the reviewer do (`auto_verified`), it does not run the verify hook (T423's own tests do); `publish`
pushes `main` to the fixture's bare `origin` to stand for the remote, not a session command.

Refused at step 6: no reviewer record, a failed verify (a failing test run writes `fail`, T423),
no verify, and code committed after the pass (the resolution needs its own pass).

Run with: python3 -m pytest .claude/hooks/tests/test_t415_full_automation.py -q -p no:cacheprovider
"""
import os
import subprocess
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_merge_gate_t210 import MERGE, PUSH, gate, git, kanban, merge_gate, write  # noqa: E402
from test_admin_tag import (  # noqa: E402
    GUIDE_VACATED, REVIEW, auto_verified, human, publish, reason, transcript, wrote)

import verify_record  # noqa: E402  (on sys.path: the hook put its lib/ there)

assert gate  # the fixture, imported for pytest

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
RESOLVER = os.path.join(REPO, "scripts", "merge_keep_both.py")
A, A_BRANCH = "T900", "feat/t900-x"
LEARN = os.path.join("memory", "learnings.md")
BASE_LEARN = "# Learnings\n\n## Gotchas\n\n- base entry\n"
NO_PASS = f"{A} has no passed auto verify committed on {A_BRANCH}"


def commit(where, message, files):
    for rel, text in files.items():
        write(os.path.join(where, rel), text)
    git(where, "add", "-A")
    git(where, "commit", "-qm", message)


def session(tmp_path, fx, request):
    return transcript(tmp_path, [human(request, -900),
                                 wrote(os.path.join(fx.wt, "tasks", f"TASK_REVIEW_{A}.md"), -600)])


def run(command, cwd, path, prompts):
    """Put `command` to the gate first; a block reason is an owner prompt. Then run it for real."""
    text = reason(command, cwd, path)
    if text is not None:
        prompts.append((command, text))
    return subprocess.run(command, shell=True, cwd=cwd, capture_output=True, text=True,
                          env={**os.environ, "GIT_CONFIG_GLOBAL": os.devnull,
                               "GIT_CONFIG_NOSYSTEM": "1", "GIT_EDITOR": "true",
                               "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
                               "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com"})


def to_the_conflict(fx, tmp_path, prompts):
    """Steps 1-4: work, `main` moves, the update merge stops, the resolver keeps both sides."""
    commit(fx.main, "main: learnings", {LEARN: BASE_LEARN})
    path = session(tmp_path, fx, f"go on with {A} [admin]")
    assert run(MERGE + " --no-edit main", fx.wt, path, prompts).returncode == 0
    commit(fx.wt, "T900: work", {"code.py": "x = 1\n",
                                   LEARN: BASE_LEARN + "- T900 learned a\n"})
    commit(fx.main, "main: T901 learning", {LEARN: BASE_LEARN + "- T901 learned b\n"})
    stopped = run(MERGE + " --no-edit main", fx.wt, path, prompts)
    assert stopped.returncode != 0 and "CONFLICT" in stopped.stdout + stopped.stderr
    resolved = subprocess.run([sys.executable, RESOLVER], cwd=fx.wt, capture_output=True, text=True)
    assert resolved.returncode == 0, resolved.stdout + resolved.stderr
    git(fx.wt, "commit", "-q", "--no-edit")
    text = open(os.path.join(fx.wt, LEARN), encoding="utf-8").read()
    assert "- T900 learned a" in text and "- T901 learned b" in text
    assert text.count("- base entry") == 1


def ready(fx):
    write(fx.kanban, kanban(ready=(A,)))


def merge_a(fx, tmp_path):
    return reason(MERGE + " " + A_BRANCH, fx.main, session(tmp_path, fx, f"[admin] merge {A}"))


# ── AC 7 — the whole run, zero owner prompts ────────────────────────────────────────────────
def test_ac7_one_ticket_end_to_end_with_zero_owner_prompts(gate, tmp_path):
    fx = gate(kanban(in_progress=(A,)))
    prompts = []
    to_the_conflict(fx, tmp_path, prompts)
    auto_verified(fx)  # step 5: reviewer record + hook pass on the resolved tip
    ready(fx)
    path = session(tmp_path, fx, f"[admin] merge {A}")
    pushed = run(PUSH + " origin " + A_BRANCH, fx.wt, path, prompts)
    assert pushed.returncode == 0, pushed.stderr
    merged = run(MERGE + " --no-edit " + A_BRANCH, fx.main, path, prompts)
    assert merged.returncode == 0, merged.stdout + merged.stderr
    assert prompts == []
    text = open(os.path.join(fx.main, LEARN), encoding="utf-8").read()
    assert "- T900 learned a" in text and "- T901 learned b" in text
    assert os.path.exists(os.path.join(fx.main, "code.py"))


# ── AC 7 — the same run, refused at the merge when a check is missing ───────────────────────
def test_ac7_refused_without_a_reviewer_record(gate, tmp_path):
    fx = gate(kanban(in_progress=(A,)))
    to_the_conflict(fx, tmp_path, [])
    auto_verified(fx, reviewed=False)
    ready(fx)
    text = merge_a(fx, tmp_path) or ""
    assert "reviewer record" in text, text


def test_ac7_refused_after_a_failed_verify(gate, tmp_path):
    """A failing test run: the hook writes `fail` (T423), never a pass."""
    fx = gate(kanban(in_progress=(A,)))
    to_the_conflict(fx, tmp_path, [])
    fx.task_file(f"TASK_GUIDE_{A}.md", GUIDE_VACATED.format(tid=A), commit=True)
    tip = git(fx.wt, "rev-parse", "HEAD")
    verify_record.write_record(merge_gate.ROOT, A, tip, "fail", "s-1", "log.txt")
    fx.reviewed(tip)
    cells = verify_record.row_cells(tip, "fail", "s-1", "log.txt")
    fx.task_file(f"TASK_REVIEW_{A}.md", REVIEW.format(tid=A, result=cells[0], notes=cells[1]),
                 commit=True)
    publish(fx)
    ready(fx)
    text = merge_a(fx, tmp_path) or ""
    assert NO_PASS in text, text  # the gate's own refusal, not a crash


def test_ac7_refused_with_no_verify(gate, tmp_path):
    fx = gate(kanban(in_progress=(A,)))
    to_the_conflict(fx, tmp_path, [])
    ready(fx)
    assert NO_PASS in (merge_a(fx, tmp_path) or "")


def test_ac7_refused_when_the_resolution_lands_after_the_pass(gate, tmp_path):
    """The pass was for the tip before the update; the resolved merge needs its own pass."""
    fx = gate(kanban(in_progress=(A,)))
    commit(fx.main, "main: learnings", {LEARN: BASE_LEARN})
    git(fx.wt, "merge", "-q", "--no-edit", "main")
    commit(fx.wt, "T900: work", {"code.py": "x = 1\n", LEARN: BASE_LEARN + "- T900 learned a\n"})
    auto_verified(fx)
    ready(fx)
    assert merge_a(fx, tmp_path) is None  # control: the pass covers this tip
    commit(fx.main, "main: T901 learning", {LEARN: BASE_LEARN + "- T901 learned b\n"})
    stopped = run(MERGE + " --no-edit main", fx.wt, session(tmp_path, fx, f"go on with {A}"), [])
    assert stopped.returncode != 0
    resolved = subprocess.run([sys.executable, RESOLVER], cwd=fx.wt, capture_output=True, text=True)
    assert resolved.returncode == 0, resolved.stdout + resolved.stderr
    git(fx.wt, "commit", "-q", "--no-edit")
    assert NO_PASS in (merge_a(fx, tmp_path) or "")


def test_ac7_the_resolver_refuses_a_real_conflict(gate, tmp_path):
    """Both sides change the same board row differently: left for a person, exit 1."""
    fx = gate(kanban(in_progress=(A,)))
    row = "- [ ] **T901** — fixture row | agent | C1 | Risk: Low | P1"
    commit(fx.main, "main: board", {"PROJECT_KANBAN.md": f"# PROJECT_KANBAN\n\n### Todo\n{row}\n"})
    git(fx.wt, "merge", "-q", "--no-edit", "main")
    commit(fx.wt, "T900: edit", {"PROJECT_KANBAN.md":
                                   f"# PROJECT_KANBAN\n\n### Todo\n{row} | ours\n"})
    commit(fx.main, "main: edit", {"PROJECT_KANBAN.md":
                                     f"# PROJECT_KANBAN\n\n### Todo\n{row} | theirs\n"})
    stopped = run(MERGE + " --no-edit main", fx.wt, session(tmp_path, fx, f"go on with {A}"), [])
    assert stopped.returncode != 0 and "CONFLICT" in stopped.stdout + stopped.stderr
    resolved = subprocess.run([sys.executable, RESOLVER], cwd=fx.wt, capture_output=True, text=True)
    assert resolved.returncode == 1 and "T901" in resolved.stdout + resolved.stderr


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
