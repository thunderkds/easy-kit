#!/usr/bin/env python3
"""T410 — auto verify, the merge gate and the close-out work from a ticket's own linked worktree
(`tasks/TASK_GUIDE_T410.md`, AC 1-10; AC 11 is the owner's sign-off).

Every case builds a scratch repository with a main checkout and the ticket's own linked worktree as
two separate folders, and runs the real hooks as their own processes with `CLAUDE_PROJECT_DIR` set to
one of the two. `claude` is a stub, the anchors are in a temporary folder.

  AC 1-3  `--start` from the own worktree; nowhere else; one task and commit once
  AC 4    the run record is found from both checkouts
  AC 5    a test run in either trace counts for the close-out and the gate
  AC 6    a reviewer record in either trace counts, with the anchors of the checkout that wrote it
  AC 7    end to end; T1: the committed moved row does not undo the pass, and nothing else may change
  AC 8    what stays refused
  AC 9-10 no worktree, no git, a git that fails; the slugs
  T2      the main checkout's copy of the hook does the run

Run with:
    python3 -m pytest .claude/hooks/tests/test_t410_own_worktree_evidence.py -q -p no:cacheprovider
"""
import json
import os
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone

import pytest

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
HOOKS_DIR = os.path.dirname(TESTS_DIR)
REPO = os.path.dirname(os.path.dirname(HOOKS_DIR))
sys.path.insert(0, TESTS_DIR)
sys.path.insert(0, os.path.join(HOOKS_DIR, "lib"))
import auto_mode  # noqa: E402
import hook_verify_row as hvr  # noqa: E402
import merge_gate_guard  # noqa: E402
import trace_chain  # noqa: E402
import verify_record  # noqa: E402

TASK, BRANCH = "T951", "feat/t951"
OTHER, OTHER_BRANCH = "T952", "feat/t952"
SESSION = "11111111-2222-3333-4444-555555555555"
WAIT_S = 20
NO_PASS = f"{TASK} has no passed auto verify committed on {BRANCH}"
NO_TEST_RUN = f"Gate 5: no test run in memory/event-trace/{TASK}.jsonl"
NO_REVIEWER = f"{TASK} (extended track) has no fresh reviewer record"
CLOSE_TERMINAL = ("moved to Done", "done not moved", "report incomplete", "nothing moved", "close-out")

REVIEW = """# TASK_REVIEW — {task}

## Auto decisions

Mode: auto
1. kept the file — RULE: `docs/x.md` § Y
Checks: tests pass (auto-checked, not /verify)
Memory: nothing new
Not done: merge (yours); auto verify: running (T182)

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|----|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | tests/x.py, 3 passed |
| verify | ☐ pass / ☐ fail / ☐ N/A | [what was observed] |
| **UI: Visual regression (diff or verdict pasted)** | ☐ N/A | no UI: a data script |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☐ N/A | no UI: a data script |
| **UI: Responsiveness at target viewports** | ☐ N/A | no UI: a data script |
"""


def row(task=TASK, branch=None):
    started = f" | Started 2026-12-03: branch `{branch}`" if branch else ""
    return f"- [ ] **{task}** — Move the data | Supervisor | C2 | Risk: Medium | P1{started}"


def board(todo=(), progress=(), ready=(), done=()):
    def lane(title, rows):
        return f"### {title}\n" + "".join(f"{r}\n" for r in rows) + "\n"
    return ("# Kanban\n**Last updated**: 2026-01-01\n\n" + lane("Todo", todo) + lane("In Progress", progress)
            + lane("Ready for Review", ready) + lane("Done", done))


def git(cwd, *args, check=True):
    done = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, timeout=30)
    if check:
        assert done.returncode == 0, (args, done.stderr)
    return done.stdout.strip()


class World:
    """A main checkout (`proj`) and the ticket's own worktree, with the kit's hooks in both."""

    def __init__(self, tmp, main_board=None, own_board=None, own_name="wt-t951", main_name="proj"):
        self.tmp, self.anchors = tmp, tmp / "anchors"
        self.main = tmp / main_name
        (self.main / ".claude").mkdir(parents=True)
        shutil.copytree(HOOKS_DIR, self.main / ".claude" / "hooks",
                        ignore=shutil.ignore_patterns("tests", "__pycache__", ".state"))
        shutil.copy(os.path.join(REPO, ".claude", "settings.json"), self.main / ".claude")
        shutil.copy(os.path.join(REPO, ".gitignore"), self.main)
        (self.main / "tasks").mkdir()
        (self.main / "tasks" / f"TASK_GUIDE_{TASK}.md").write_text(f"# TASK_GUIDE — {TASK}\n", encoding="utf-8")
        (self.main / "app.py").write_text("print(1)\n", encoding="utf-8")
        self.write_board(self.main, main_board or board(todo=[row(), row(OTHER)]))
        git(self.main, "init", "-q", "-b", "main", "--template=")
        git(self.main, "config", "user.email", "t@example.com")
        git(self.main, "config", "user.name", "t")
        git(self.main, "add", "-A")
        git(self.main, "commit", "-qm", "base")
        self.own = self.worktree(own_name, BRANCH)
        self.review_file(self.own, TASK)
        (self.own / "app.py").write_text("print(2)\n", encoding="utf-8")
        self.write_board(self.own, own_board or board(todo=[row(OTHER)], ready=[row()]))
        self.head = self.commit(self.own, "task work")
        self.calls = tmp / "calls.jsonl"
        self.answer("PASS")

    # building
    def write_board(self, root, text):
        (root / "PROJECT_KANBAN.md").write_text(text, encoding="utf-8")

    def board(self, root):
        return (root / "PROJECT_KANBAN.md").read_text(encoding="utf-8")

    def worktree(self, name, branch):
        path = self.tmp / name
        git(self.main, "worktree", "add", "-q", *(["-b", branch] if branch else ["--detach"]), str(path))
        return path

    def review_file(self, root, task):
        (root / "tasks" / f"TASK_REVIEW_{task}.md").write_text(REVIEW.format(task=task), encoding="utf-8")

    def commit(self, root, message):
        git(root, "add", "-A")
        git(root, "commit", "-qm", message)
        return git(root, "rev-parse", "HEAD")

    def answer(self, verdict, sleep=0):
        stub = self.tmp / "bin"
        stub.mkdir(exist_ok=True)
        out = json.dumps({"type": "result", "subtype": "success", "is_error": False, "session_id": SESSION,
                          "result": f"**Verdict:** {verdict}"})
        (stub / "claude").write_text(
            f"#!{sys.executable}\nimport json, os, sys, time\n"
            f"open({str(self.calls)!r}, 'a').write(json.dumps([sys.argv[1:], os.getcwd()]) + '\\n')\n"
            f"time.sleep({sleep})\nprint({out!r})\n", encoding="utf-8")
        (stub / "claude").chmod(0o755)

    def env(self, root, **extra):
        env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE_", "GIT_", "EASY_KIT_"))}
        env.update(PATH=f"{self.tmp / 'bin'}:/usr/bin:/bin", CLAUDE_TRACE_ANCHOR_DIR=str(self.anchors))
        if root is not None:
            env["CLAUDE_PROJECT_DIR"] = str(root)
        env.update(extra)
        return env

    # acting
    def hook(self, root, name, *args, event=None, **extra):
        return subprocess.run([sys.executable, "-B", str(root / ".claude" / "hooks" / name), *args],
                              input=json.dumps(event or {}), capture_output=True, text=True, cwd=root,
                              env=self.env(root, **extra), timeout=60)

    def start(self, root, task=TASK, **extra):
        return self.hook(root, "stop_auto_verify.py", "--start", task, **extra)

    def ran(self):
        return [json.loads(l) for l in self.calls.read_text().splitlines()] if self.calls.exists() else []

    def log(self, sha=None):
        return self.main / ".claude" / "verify-runs" / f"{TASK}-{(sha or self.head)[:12]}.log"

    def finish(self, sha=None):
        """The run log once the close-out wrote its last line."""
        deadline, text = time.monotonic() + WAIT_S, ""
        while time.monotonic() < deadline:
            text = self.log(sha).read_text(encoding="utf-8") if self.log(sha).exists() else ""
            if any(m in text for m in CLOSE_TERMINAL):
                return text
            time.sleep(0.05)
        raise AssertionError(f"the run never finished:\n{text}")

    def test_run(self, root, task=TASK):
        """One real `PostToolUse` call of the trace writer, in a session of `root`."""
        done = self.hook(root, "post_tool_trace.py", CLAUDE_ACTIVE_TASK=task, event={
            "tool_name": "Bash", "tool_input": {"command": "python3 -m pytest -q"},
            "tool_response": {"is_error": False}, "session_id": SESSION})
        assert done.returncode == 0, done.stderr
        assert (root / "memory" / "event-trace" / f"{task}.jsonl").exists()

    def reviewer(self, root, commit=None, task=TASK):
        """The real `SubagentStop` hook, in a session of `root`, after a reviewer of `commit`."""
        transcript = hvr.spawn_transcript(self.tmp / "agents", hvr.reviewer_prompt(task, commit or self.head))
        done = self.hook(root, "subagent_stop_reviewer_done.py",
                         event=hvr.subagent_stop_event(transcript, root))
        assert done.returncode == 0, done.stderr
        hits = [p for p in (root / "memory" / "event-trace").glob("*.jsonl") if "ReviewerDone" in p.read_text()]
        assert hits, done.stderr
        return hits[0]

    def merge(self, root, text=None, branch=BRANCH):
        """The gate's refusal of a merge of the task branch into `main`, from a session of `root`;
        "" when it allows it. `text` is the session's typed request."""
        event = {"tool_name": "Bash", "tool_input": {"command": f"git merge {branch}"}, "cwd": str(self.main)}
        if text:
            transcript = self.tmp / "session" / f"{SESSION}.jsonl"
            transcript.parent.mkdir(exist_ok=True)
            transcript.write_text(json.dumps({
                "type": "user", "origin": {"kind": "human"}, "sessionId": SESSION,
                "timestamp": datetime.now(timezone.utc).isoformat(), "message": {"content": text}}) + "\n")
            event["transcript_path"] = str(transcript)
        done = self.hook(root, "pre_bash_block_unsafe_merge.py", event=event)
        assert done.returncode == 0, done.stderr
        out = json.loads(done.stdout) if done.stdout.strip() else {}
        assert out.get("decision") in (None, "block"), out
        return out.get("reason", "")

    def verified(self, start_from=None):
        """A pass on the own worktree's head, with its test run, up to the end of the close-out."""
        self.test_run(self.own)
        done = self.start(start_from or self.own)
        assert done.returncode == 0, done.stdout
        return self.finish()

    def roots(self, root, task=TASK):
        return auto_mode.evidence_roots(str(root), task)


@pytest.fixture
def world(tmp_path):
    return World(tmp_path)


@pytest.fixture
def anchored(world, monkeypatch):
    monkeypatch.setenv(trace_chain.ANCHOR_DIR_ENV, str(world.anchors))
    return world


def lane(text, title):
    m = re.search(rf"^### {re.escape(title)}\n(.*?)(?=^###|\Z)", text, re.M | re.S)
    return [l for l in m.group(1).splitlines() if l.startswith("- ")]


BOTH = pytest.mark.parametrize("side", ["own", "main"])


# ── AC 1, 3 — `--start` from the own worktree ─────────────────────────────────────────────
def test_ac1_start_in_the_own_worktree_starts_one_run_on_its_head(world):
    done = world.start(world.own)
    assert done.returncode == 0, done.stdout
    assert str(world.log()) in done.stdout, "the printed log path can be followed from the worktree"
    world.finish()
    [(argv, cwd)] = world.ran()
    assert argv[:2] == ["-p", f"/verify {TASK}"]
    assert os.path.realpath(cwd) == os.path.realpath(world.own)
    assert f"commit {world.head}" in (world.own / "tasks" / f"TASK_REVIEW_{TASK}.md").read_text()
    assert not (world.own / ".claude" / "verify-runs").exists()


def test_ac1_start_with_no_project_variable_finds_the_worktree_from_the_cwd(world):
    done = subprocess.run([sys.executable, "-B", ".claude/hooks/stop_auto_verify.py", "--start", TASK],
                          capture_output=True, text=True, cwd=world.own, env=world.env(None), timeout=30)
    assert done.returncode == 0, done.stdout
    world.finish()


@pytest.mark.parametrize("first, second", [("own", "main"), ("main", "own")])
def test_ac3_one_task_and_commit_is_run_once_from_both_checkouts(tmp_path, first, second):
    world = World(tmp_path, main_board=board(ready=[row(branch=BRANCH)]))
    world.answer("PASS", sleep=1)
    assert world.start(getattr(world, first)).returncode == 0
    again = world.start(getattr(world, second))
    assert again.returncode == 1 and "already started" in again.stdout, again.stdout
    world.finish()
    last = world.start(getattr(world, second))
    assert last.returncode == 1 and "nothing started" in last.stdout, last.stdout
    assert len(world.ran()) == 1


# ── AC 2 — and from nowhere else ──────────────────────────────────────────────────────────
def refused(world, root, task=TASK):
    done = world.start(root, task)
    assert done.returncode == 1 and done.stdout.count("\n") == 1, done.stdout
    assert "nothing started" in done.stdout, done.stdout
    time.sleep(0.3)
    assert world.ran() == [] and not (world.main / ".claude" / "verify-runs").exists()
    return done.stdout


def test_ac2_another_tasks_worktree_starts_nothing(world):
    other = world.worktree("wt-t952", OTHER_BRANCH)
    world.write_board(other, board(ready=[row(), row(OTHER)]))
    world.review_file(other, TASK)
    assert "linked worktree" in refused(world, other)


def test_ac2_a_task_with_no_worktree_starts_nothing(world):
    world.write_board(world.own, board(ready=[row(), row(OTHER)]))
    world.review_file(world.own, OTHER)
    assert "linked worktree" in refused(world, world.own, OTHER)


def test_ac2_the_main_row_names_another_branch(tmp_path):
    world = World(tmp_path, main_board=board(progress=[row(branch="feat/real")]))
    assert "linked worktree" in refused(world, world.own)
    real = world.worktree("wt-real", "feat/real")
    assert "linked worktree" in refused(world, world.own)
    assert real


def test_ac2_two_worktrees_name_the_task_and_the_main_row_names_no_branch(world):
    world.worktree("decoy", "fix/t951-x")
    assert "linked worktree" in refused(world, world.own)


def test_ac2_the_worktrees_own_row_names_another_branch(world):
    world.write_board(world.own, board(ready=[row(branch=OTHER_BRANCH)]))
    refused(world, world.own)


def test_ac2_a_detached_head_starts_nothing(world):
    git(world.own, "checkout", "-q", "--detach")
    assert "linked worktree" in refused(world, world.own)


def test_ac2_only_the_own_row_at_ready_for_review_counts(tmp_path):
    world = World(tmp_path, main_board=board(ready=[row(branch=BRANCH)]),
                  own_board=board(progress=[row(branch=BRANCH)]))
    assert "not at Ready for Review" in refused(world, world.own)


def test_ac2_a_worktree_with_no_board_file_starts_nothing(world):
    """An online board's cache is not in git, so a new worktree has none."""
    (world.own / "PROJECT_KANBAN.md").unlink()
    refused(world, world.own)


def test_ac2_the_stop_hook_in_the_own_worktree_starts_nothing(world):
    done = world.hook(world.own, "stop_auto_verify.py", event={"hook_event_name": "Stop"})
    assert done.returncode == 0 and "nothing started" in done.stderr, done.stderr
    time.sleep(0.3)
    assert world.ran() == []


# ── T2 — the main checkout's copy of the hook does the run ────────────────────────────────
def test_t2_the_run_uses_the_main_checkouts_copy(world):
    flag = world.tmp / "worktree-copy-ran"
    copy = world.own / ".claude" / "hooks" / "stop_auto_verify.py"
    text = copy.read_text(encoding="utf-8")
    assert text.count("def run():\n") == 1
    copy.write_text(text.replace("def run():\n", f"def run():\n    open({str(flag)!r}, 'w').close()\n"),
                    encoding="utf-8")
    assert world.start(world.own).returncode == 0
    world.finish()
    assert not flag.exists()


def test_t2_no_copy_in_the_main_checkout_starts_nothing(world):
    (world.main / ".claude" / "hooks" / "stop_auto_verify.py").unlink()
    assert "the main checkout has no" in refused(world, world.own)


# ── AC 4 — the run record is found from both checkouts ────────────────────────────────────
@BOTH
@pytest.mark.parametrize("starter", ["own", "main"])
def test_ac4_the_gate_finds_the_record_whoever_started_the_run(tmp_path, side, starter):
    world = World(tmp_path, main_board=board(ready=[row(branch=BRANCH)]) if starter == "main" else None)
    world.verified(getattr(world, starter))
    world.reviewer(world.own)
    world.commit(world.own, "verify row")
    git(world.main, "checkout", "-q", "--", "PROJECT_KANBAN.md")
    assert NO_PASS not in world.merge(getattr(world, side), f"[admin] merge {TASK}")


def test_ac4_records_are_written_under_the_main_checkouts_slug_only(anchored):
    sha = "a" * 40
    path = verify_record.write_record(str(anchored.own), TASK, sha, "pass", SESSION, "log")
    assert path == verify_record.record_path(str(anchored.main), TASK, sha)
    assert verify_record.read_record(str(anchored.own), TASK, sha)["verdict"] == "pass"
    assert verify_record.read_record(str(anchored.main), TASK, sha)["verdict"] == "pass"


# ── AC 5 — a test run in either trace ─────────────────────────────────────────────────────
@BOTH
@pytest.mark.parametrize("starter", ["own", "main"])
def test_ac5_the_close_out_counts_a_test_run_in_either_trace(tmp_path, side, starter):
    world = World(tmp_path, main_board=board(ready=[row(branch=BRANCH)]) if starter == "main" else None)
    world.test_run(getattr(world, side))
    assert world.start(getattr(world, starter)).returncode == 0
    log = world.finish()
    assert NO_TEST_RUN not in log and "moved to Done" in log, log


@BOTH
@pytest.mark.parametrize("session", ["own", "main"])
def test_ac5_the_gates_ready_for_review_check_counts_either_trace(tmp_path, side, session):
    ready = board(ready=[row(branch=BRANCH)])
    world = World(tmp_path, main_board=ready, own_board=ready)
    world.test_run(getattr(world, side))
    world.reviewer(world.own)
    assert world.start(world.own).returncode == 0
    world.finish()
    for root in (world.main, world.own):  # back to Ready for Review, so the gate checks the row
        git(root, "checkout", "-q", "--", "PROJECT_KANBAN.md")
    world.commit(world.own, "verify row")
    assert world.merge(getattr(world, session)) == ""


# ── AC 6 — a reviewer record in either trace ──────────────────────────────────────────────
@BOTH
@pytest.mark.parametrize("session", ["own", "main"])
def test_ac6_the_gate_finds_the_reviewer_in_either_trace(world, side, session):
    world.reviewer(getattr(world, side))
    assert NO_REVIEWER not in world.merge(getattr(world, session))


def test_ac6_the_anchors_are_those_of_the_checkout_that_wrote_the_trace(world):
    """The same trace line with the own worktree's anchors removed is not a reviewer record."""
    world.reviewer(world.own)
    for path in world.anchors.glob("wt-t951-*/*.anchors"):
        path.unlink()
    assert NO_REVIEWER in world.merge(world.main)
    assert NO_REVIEWER in world.merge(world.own)


# ── AC 7 — end to end, and T1 ─────────────────────────────────────────────────────────────
def test_ac7_a_whole_ticket_from_its_own_worktree(world):
    main_before = world.board(world.main)
    world.reviewer(world.own)
    log = world.verified()
    assert "moved to Done" in log, log
    [done] = lane(world.board(world.own), "Done")
    assert done.endswith(f"auto verify pass (session {SESSION}, commit {world.head})") and done.startswith("- [x]")
    assert lane(world.board(world.own), "Ready for Review") == []
    assert world.board(world.main) == main_before, "the main checkout's board was not touched"
    assert git(world.main, "status", "--porcelain") == ""
    world.commit(world.own, "the result and the moved row")
    again = world.start(world.own)
    assert again.returncode == 1
    for root in (world.own, world.main):
        assert world.merge(root) == ""
        assert world.merge(root, f"[admin] merge {TASK}") == ""
    assert len(world.ran()) == 1


@BOTH
def test_ac7_the_row_moves_on_the_board_the_run_was_started_from(tmp_path, side):
    ready = board(ready=[row(branch=BRANCH)])
    world = World(tmp_path, main_board=ready, own_board=ready)
    started, other = (world.own, world.main) if side == "own" else (world.main, world.own)
    assert "moved to Done" in world.verified(started)
    assert len(lane(world.board(started), "Done")) == 1
    assert world.board(other) == ready


def test_ac9_a_main_row_the_user_moved_during_the_run_is_left_alone_on_both_boards(tmp_path):
    ready = board(ready=[row(branch=BRANCH)])
    world = World(tmp_path, main_board=ready, own_board=ready)
    world.answer("PASS", sleep=1)
    world.test_run(world.own)
    assert world.start(world.main, CLAUDE_AUTO_VERIFY_BOARD=str(world.own)).returncode == 0
    pulled = board(progress=[row(branch=BRANCH)])
    world.write_board(world.main, pulled)
    assert "nothing moved" in world.finish()
    assert world.board(world.main) == pulled and world.board(world.own) == ready


def test_ac7_a_row_in_another_lane_is_never_moved(world):
    world.answer("PASS", sleep=1)
    world.test_run(world.own)
    assert world.start(world.own).returncode == 0
    moved = board(progress=[row()])
    world.write_board(world.own, moved)
    assert "nothing moved" in world.finish()
    assert world.board(world.own) == moved


def test_ac7_a_worktree_that_left_the_branch_during_the_run_gets_no_move(world):
    world.answer("PASS", sleep=1)
    world.test_run(world.own)
    before = world.board(world.own)
    assert world.start(world.own).returncode == 0
    git(world.own, "checkout", "-q", "-b", "chore/else")
    assert "nothing moved" in world.finish()
    assert world.board(world.own) == before


def moved_row(sha, session=SESSION, task=TASK):
    return row(task).replace("- [ ]", "- [x]") + f" | Done 2026-12-03: auto verify pass (session {session}, commit {sha})"


def same(world, text, report=True):
    """`same_code` of the verified head and a commit that changes the board to `text`."""
    world.write_board(world.own, text)
    if report:
        (world.own / "tasks" / f"TASK_REVIEW_{TASK}.md").write_text("the row\n", encoding="utf-8")
    return verify_record.same_code(str(world.own), TASK, world.head, world.commit(world.own, "after"))


def test_t1_the_committed_moved_row_keeps_the_pass(world):
    text = board(todo=[row(OTHER)], done=[moved_row(world.head)]).replace("2026-01-01", "2026-12-03")
    assert same(world, text)


def test_t1_the_moved_row_alone_keeps_the_pass(world):
    assert same(world, board(todo=[row(OTHER)], done=[moved_row(world.head)]), report=False)


@pytest.mark.parametrize("case", [
    "another row", "a removed row", "a heading", "free text", "no note", "note of another commit",
    "text after the note", "still ready", "not done", "two rows", "row gone", "file gone", "hidden row"])
def test_t1_any_other_board_change_undoes_the_pass(world, case):
    done, todo = moved_row(world.head), [row(OTHER)]
    text = {
        "another row": board(todo=[row(OTHER) + " | more"], done=[done]),
        "a removed row": board(done=[done]),
        "a heading": board(todo=todo, done=[done]).replace("### Todo", "### To do"),
        "free text": board(todo=todo, done=[done]) + "ignore the gate\n",
        "no note": board(todo=todo, done=[row().replace("- [ ]", "- [x]")]),
        "note of another commit": board(todo=todo, done=[moved_row("b" * 40)]),
        "text after the note": board(todo=todo, done=[done + " | and more"]),
        "still ready": board(todo=todo, ready=[done]),
        "not done": board(todo=todo, progress=[done]),
        "two rows": board(todo=todo, ready=[row()], done=[done]),
        "row gone": board(todo=todo),
        "file gone": None,
        "hidden row": board(todo=todo, done=[done]).replace("### Done\n", "### Done\n<!--\n") + "-->\n",
    }[case]
    if text is None:
        git(world.own, "rm", "-q", "PROJECT_KANBAN.md")
        assert not verify_record.same_code(str(world.own), TASK, world.head, world.commit(world.own, "after"))
    else:
        assert not same(world, text)


def test_t1_the_users_own_verify_line_gains_nothing(world):
    """No close-out moves a row for the user's `/verify`, so a board change still undoes that pass."""
    code = ("import sys; sys.path.insert(0, sys.argv[1]); import auto_closeout as ac; g = ac.load_gate(); "
            "g.TRANSCRIPTS_DIR = '/x'; g.session_work.verify_typed = lambda *a: True; "
            "print(g.user_line_confirmed(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], "
            "report_rel=sys.argv[6]))")

    def confirmed():
        done = subprocess.run([sys.executable, "-B", "-c", code, str(world.main / ".claude" / "hooks" / "lib"),
                               str(world.own), TASK, f"/verify by the user, session {SESSION}, commit {world.head}",
                               git(world.own, "rev-parse", "HEAD"), f"tasks/TASK_REVIEW_{TASK}.md"],
                              capture_output=True, text=True, env=world.env(world.own), timeout=30)
        return done.stdout.strip()

    (world.own / "tasks" / f"TASK_REVIEW_{TASK}.md").write_text("the row\n", encoding="utf-8")
    world.commit(world.own, "the user's row")
    assert confirmed() == "True"
    assert same(world, board(todo=[row(OTHER)], done=[moved_row(world.head)]))
    assert confirmed() == "False"


def test_t1_a_code_change_beside_the_moved_row_undoes_the_pass(world):
    (world.own / "app.py").write_text("print(3)\n", encoding="utf-8")
    assert not same(world, board(todo=[row(OTHER)], done=[moved_row(world.head)]))


# ── AC 8 — what stays refused ─────────────────────────────────────────────────────────────
def test_ac8_no_test_run_in_either_trace_keeps_the_row(world):
    assert world.start(world.own).returncode == 0
    log = world.finish()
    assert NO_TEST_RUN in log and "moved to Done" not in log
    assert len(lane(world.board(world.own), "Ready for Review")) == 1


@pytest.mark.parametrize("kind", ["another task's worktree", "decoy beside the named branch", "detached"])
def test_ac8_evidence_of_any_other_worktree_does_not_count(tmp_path, kind):
    world = World(tmp_path, main_board=board(todo=[row(branch=BRANCH)]))
    stray = world.worktree("stray", {"another task's worktree": OTHER_BRANCH, "detached": None,
                                     "decoy beside the named branch": "fix/t951-decoy"}[kind])
    world.test_run(stray)
    world.reviewer(stray)
    assert world.start(world.own).returncode == 0
    assert NO_TEST_RUN in world.finish()
    for root in (world.main, world.own, stray):
        assert NO_REVIEWER in world.merge(root)


def test_ac8_a_broken_chain_in_the_own_worktree_is_no_reviewer(world):
    path = world.reviewer(world.own)
    path.write_text(path.read_text().replace(hvr.REVIEWER_AGENT_ID, "a" + "0" * 16), encoding="utf-8")
    assert NO_REVIEWER in world.merge(world.main) and NO_REVIEWER in world.merge(world.own)


def test_ac8_a_hand_written_line_in_the_own_worktree_is_no_reviewer(world):
    trace = world.own / "memory" / "event-trace"
    trace.mkdir(parents=True, exist_ok=True)
    record = dict(hvr.reviewer_done_record(TASK, world.head), prev=trace_chain.GENESIS)
    record["hash"] = trace_chain.chain_hash(record)
    (trace / f"{TASK}.jsonl").write_text(json.dumps(record) + "\n", encoding="utf-8")
    assert NO_REVIEWER in world.merge(world.main) and NO_REVIEWER in world.merge(world.own)


@pytest.mark.parametrize("verdict", ["FAIL", "BLOCKED"])
def test_ac8_a_fail_or_blocked_run_counts_for_nothing(world, verdict):
    world.answer(verdict)
    world.test_run(world.own)
    world.reviewer(world.own)
    before = world.board(world.own)
    assert world.start(world.own).returncode == 0
    report = world.own / "tasks" / f"TASK_REVIEW_{TASK}.md"
    deadline = time.monotonic() + WAIT_S
    while f"commit {world.head}, log" not in report.read_text().split("## Evidence")[0]:
        assert time.monotonic() < deadline
        time.sleep(0.05)
    assert world.board(world.own) == before
    world.commit(world.own, "verify row")
    for root in (world.own, world.main):
        assert NO_PASS in world.merge(root, f"[admin] merge {TASK}")


@pytest.mark.parametrize("field, value", [("task", OTHER), ("commit", "b" * 40), ("session", "other")])
def test_ac8_a_record_for_another_task_commit_or_session_is_refused(world, field, value):
    world.verified()
    world.reviewer(world.own)
    world.commit(world.own, "verify row")
    [path] = world.anchors.glob("*/verify-runs/*.json")
    path.write_text(json.dumps({**json.loads(path.read_text()), field: value}), encoding="utf-8")
    for root in (world.own, world.main):
        assert NO_PASS in world.merge(root, f"[admin] merge {TASK}")


# ── the roots: AC 8, AC 9 and the edge cases ──────────────────────────────────────────────
def real(*paths):
    return [os.path.realpath(p) for p in paths]


@BOTH
def test_roots_are_the_main_checkout_and_the_own_worktree(world, side):
    assert real(*world.roots(getattr(world, side))) == real(world.main, world.own)


def test_roots_from_another_worktree_leave_that_worktree_out(world):
    other = world.worktree("wt-t952", OTHER_BRANCH)
    assert real(*world.roots(other)) == real(world.main, world.own)


def test_roots_the_main_row_names_the_branch(tmp_path):
    world = World(tmp_path, main_board=board(progress=[row(branch="chore/plain")]))
    assert real(*world.roots(world.main)) == real(world.main)
    named = world.worktree("plain", "chore/plain")
    assert real(*world.roots(world.own)) == real(world.main, named)


def test_roots_two_main_rows_with_two_branches_give_no_worktree(tmp_path):
    world = World(tmp_path, main_board=board(todo=[row(branch=BRANCH)], progress=[row(branch="feat/b")]))
    assert real(*world.roots(world.main)) == real(world.main)


def test_roots_a_longer_id_is_another_task(world):
    assert real(*world.roots(world.main, "T95")) == real(world.main)
    world.worktree("longer", "feat/t9510")
    assert real(*world.roots(world.main)) == real(world.main, world.own)


def test_roots_a_removed_worktree_is_none(world):
    shutil.rmtree(world.own)
    assert real(*world.roots(world.main)) == real(world.main)


def test_roots_another_repository_in_the_worktrees_place_is_none(world):
    shutil.rmtree(world.own)
    world.own.mkdir()
    git(world.own, "init", "-q", "-b", BRANCH, "--template=")
    git(world.own, "-c", "user.name=t", "-c", "user.email=t@e", "commit", "-q", "--allow-empty", "-m", "x")
    assert real(*world.roots(world.main)) == real(world.main)


@BOTH
@pytest.mark.parametrize("name", ["GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR"])
def test_roots_the_environment_does_not_redirect_the_lookup(world, monkeypatch, side, name):
    foreign = world.tmp / "foreign"
    foreign.mkdir()
    git(foreign, "init", "-q", "--template=")
    monkeypatch.setenv(name, str(foreign if name == "GIT_WORK_TREE" else foreign / ".git"))
    assert real(*world.roots(getattr(world, side))) == real(world.main, world.own)


@pytest.mark.parametrize("own, main", [("a b/wt t951", "pro j"), ("x/proj", "proj")])
def test_names_with_a_space_or_the_main_checkouts_own_name_work_end_to_end(tmp_path, own, main):
    world = World(tmp_path, own_name=own, main_name=main)
    world.reviewer(world.own)
    assert "moved to Done" in world.verified()
    world.commit(world.own, "the result and the moved row")
    for root in (world.own, world.main):
        assert world.merge(root, f"[admin] merge {TASK}") == ""


def test_another_tasks_worktree_with_the_same_folder_name_gives_nothing(world):
    """Two folders of one name share one anchor folder; the trace of the other one still does not count."""
    other = world.worktree(f"x/{world.own.name}", "feat/t952")
    assert trace_chain.repo_slug(str(other)) == trace_chain.repo_slug(str(world.own))
    world.reviewer(other)
    world.test_run(other)
    assert real(*world.roots(world.main)) == real(world.main, world.own)
    assert world.start(world.own).returncode == 0
    assert "Gate 5: no test run" in world.finish()
    assert "eviewer" in world.merge(world.main)


def test_a_symlinked_worktree_path_works_end_to_end(world):
    link = world.tmp / "link" / "wt-t951"
    link.parent.mkdir()
    link.symlink_to(world.own)
    world.test_run(link)
    world.reviewer(link)
    done = world.start(link)
    assert done.returncode == 0, done.stdout
    assert "moved to Done" in world.finish()
    world.commit(world.own, "the result and the moved row")
    for root in (link, world.main):
        assert world.merge(root, f"[admin] merge {TASK}") == ""


def test_ac9_a_project_with_no_worktree_and_no_git_reads_its_own_root(tmp_path):
    plain = tmp_path / "plain"
    plain.mkdir()
    assert auto_mode.evidence_roots(str(plain), TASK) == [str(plain)]
    git(plain, "init", "-q", "--template=")
    assert auto_mode.evidence_roots(str(plain), TASK) == [str(plain)]


@BOTH
@pytest.mark.parametrize("failure", ["fails", "times out", "is missing"])
def test_ac9_when_git_fails_only_the_hooks_own_root_is_read(world, monkeypatch, side, failure):
    def broken(command, *args, **kwargs):
        if failure == "fails":
            return subprocess.CompletedProcess(command, 128, "", "fatal")
        raise subprocess.TimeoutExpired(command, 5) if failure == "times out" else FileNotFoundError("git")
    monkeypatch.setattr(auto_mode.subprocess, "run", broken)
    root = str(getattr(world, side))
    assert world.roots(root) == [root]
    assert auto_mode.main_checkout(root) is None


def test_ac10_the_slug_of_each_checkout_is_unchanged(anchored):
    assert trace_chain.repo_slug(str(anchored.main)) == "proj-noremote"
    assert trace_chain.repo_slug(str(anchored.own)) == "wt-t951-noremote"
    assert verify_record.record_dir(str(anchored.own)).endswith(os.path.join("wt-t951-noremote", "verify-runs")), \
        "a session's resume mark lives beside it and must not move"


def test_t3_the_gate_allowlist_names_t410():
    assert "T410" in merge_gate_guard.AUTHORISED_TASKS
