#!/usr/bin/env python3
"""
Stop hook and Supervisor entry — auto verify (T182, both tracks since T188, every task since T203).

For each task on PROJECT_KANBAN.md's `### Ready for Review` whose result is not yet filled for the
head commit of the checkout holding its report, it starts one detached run and returns at once:

    claude -p "/verify <ID>" --max-budget-usd 2 --output-format json      (cwd = that checkout)
    (T368: a branch that changes `tests/**/test_*.sh` suites gets them named in the request, with an
    ask to run each and answer PASS or FAIL by its exit code: `verify_request`)

T203 D1: the task needs no marker — before T203 only a task with the T180 `Mode: auto` line ran.
`CLAUDE_AUTO_VERIFY=off` (D3) restores that rule: then only a marked task (`Mode: auto` alone on a
line, outside HTML comments) runs, and every other task's `/verify` stays the user's.

Two ways in, one lock (D2):
  * the `Stop` entry in `.claude/settings.json` — the backstop, for every task on the board;
  * `python3 .claude/hooks/stop_auto_verify.py --start <ID>` — the Supervisor calls it right after it
    moves a task to Ready for Review. Same checks, same detached `start()`, for that one task; it
    prints one line — the log path, or why nothing started (not at Ready for Review, result already
    filled for this commit, a run for this commit already started, the switch is off) — and exits 0
    only when it started a run.
The Stop hook reads the main checkout's board only: in a linked worktree, whose board is a branch copy
that may be stale, it starts nothing (one line). `--start <ID>` also works from the task's own
worktree (T410, the owner's D1), and from no other: that worktree's row for that one task counts as
Ready for Review (`own_start`). The main checkout's copy of this hook then does the run, so the log,
the lock, the run record and the trust are the same from both; with no copy there, nothing starts. The
close-out moves the row on the board the run was started from. The task's report is read from its
worktree copy first (`auto_mode.find_for_task`), so the run's cwd and head commit are the task's
own. That worktree is the one whose branch the main board row names; with no branch in the row, the
one worktree whose branch names the task; else the task is ambiguous and nothing starts (one line).
`git worktree list` order never decides.

`lib/auto_mode.py` is the one reader of which tasks those are, on which track, and which file holds
each one's report — `tasks/TASK_REVIEW_<ID>.md` (extended) or the task's record in
`tasks/MINIMAL_LOG.md` (minimal). `stop_auto_mode_check.py` reads the same module, so the two hooks
can never disagree about which tasks are in auto mode. Before T188 this hook dropped every
`| Track: minimal` board row, so a minimal-track `[auto]` task never got a run.

A new session (no --resume), the user's own permission settings (never
--dangerously-skip-permissions). The budget is CLAUDE_AUTO_VERIFY_BUDGET_USD (default 2), the time
limit CLAUDE_AUTO_VERIFY_TIMEOUT_S (default 1800). The run's output goes to
`.claude/verify-runs/<ID>-<12-hex commit>.log` (gitignored) — the same path and the same lock on
both tracks. That log is created exclusively before the start, so one task and commit never run
twice; delete it to run again.

When the run ends, this script (never the Supervisor) writes three things:
  * the run record (D5, `lib/verify_record.py`), where agents are denied write access;
  * the result, where that track keeps its evidence —
      - extended (T182 D4): the `verify` Evidence row, `☑ pass` / `☑ fail` / `☐ blocked`, Notes
        `auto-run by hook, session <id>, commit <sha>, log .claude/verify-runs/<file> — <verdict>`
        (T289: a docs-only skip is `☑ pass` with `..., log <file>, skip (no runtime surface:
        <paths>) — pass`);
      - minimal (T188 D3): one line under the Decision record's `Checked:` field,
        `- verify: ☑ pass — auto-run by hook, session <id>, commit <sha>, log .claude/...`
        (T289: a docs-only skip ends `log <file>, skip (no runtime surface: <paths>)`);
  * the report's `Not done:` auto verify slot (T188 D7), so the report the user reads stops saying
    `auto verify: running (T182)` after the run has ended. The merge clause is left as it is.
The verdict is the result's `**Verdict:** PASS|FAIL|SKIP` line (the bold may also close after the
word or the sentence: `**Verdict: PASS**`, T208). A line that lists choices (`**Verdict:** PASS | FAIL`,
`PASS / FAIL`, `PASS or fail`, `PASS - FAIL`) is no verdict (T209): the blank report template reads as `blocked`. BLOCKED,
no verdict line, two different verdicts, a non-success run (budget stop, error), output that
is not JSON, a timeout or no `claude` on PATH are all `blocked`. The run's text is data: only that line decides.

T289: a lone SKIP line is a pass in one case. The hook itself asks git (`verify_record.docs_only_change`)
whether every file the task's branch changed since it left `main` lies in the short docs-only list
(`.md`/`.txt` files under `tasks/`, `memory/`, `docs/` but not `docs/claude-md/`, `memory/MEMORY.md` or
`tasks/TASK_GUIDE_*`; root `*.md` but not the prompt-config and control-state ones; no test file, T403). If so, the row says `☑ pass` with `skip (no runtime surface: <paths>)`
and the run record says `skip-pass`; the merge gate repeats the path check before it trusts that record.
An empty or unreadable range, a rename, a symlink or one path outside the list leaves `blocked`.

T423: a lone SKIP on a test-only branch (`verify_record.test_only_change`) is settled by the hook's own
run of the changed tests (`run_tests`: argv lists, no shell, cwd = the checkout, the run's time limit):
every exit 0 is `☑ pass` with `tests run by hook (<commands>)` and a `tests-pass` record with its `base`,
which the gate re-checks like a `skip-pass`; any other exit is `☑ fail`; no start, no pytest for this interpreter or the time
limit is `blocked`, and so is a checkout that is not the commit (`tree_differs`). Before the call, an
untracked `skills/verify*`, `.claude/skills/verify*` or `.claude/commands/verify*` is moved out of the
checkout; after the run, every untracked file the run
created is too, to `.claude/verify-runs/<log name>.created/` in the main checkout (never deleted; the
log names each). `--retry <ID>` starts one more run only on the hook's own `blocked` result for the same
code, locked by the exclusive log `<ID>-<blocked commit>.retry.log`: no row reset, commit or log delete.

A row or line the user filled (a `☑` result that is not an `auto-run by hook` one) is never started
over or overwritten, and neither is a `Not done:` slot the user wrote — that reason goes in the run
log. The headless session's own Stop hooks see CLAUDE_AUTO_VERIFY_RUN=1 and do nothing, and `--start`
inside it starts nothing.

After a pass, and only then, the same run closes out an auto-mode task — one with the `Mode: auto`
line; T203 D6 keeps this scope, so an unmarked task's row stays in Ready for Review after its pass
(T189, `lib/auto_closeout.py`): when the
run record proves the pass (D3), the task's evidence meets Hard-Stop Gates 5 and 6 (D2) and the report
holds every required field (D9), it writes the report's `Closed:` line and moves the board row from
Ready for Review to Done; otherwise it writes `Paused: done not moved — <reason>` and leaves the row.
A `fail` or `blocked` verdict leaves the row untouched. The run never merges, pushes or runs `release-plan`:
it issues no git command that writes (with `[admin]`, the Supervisor may merge and push afterwards,
T284). Fails open: any error is one stderr line, never a block.
"""
import json
import os
import re
import shlex
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone

RUNS_REL = os.path.join(".claude", "verify-runs")

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from project_root import NO_PROJECT, exit_outside_kit_project, project_root, script_project_root  # noqa: E402

# T232: `--start` is a command, not a hook: exit 0 there means "a run started", so it keeps its
# one-line answer and only the Stop entry stands down. The detached `--run` gets
# $CLAUDE_PROJECT_DIR from `start()`, which sets it to the root it resolved (T234 D5): a `Bash` tool
# call has none, and without it `--run` would resolve to the folder this file sits in.
# call_claude() strips it for the headless `claude` alone.
COMMANDS = ("--start", "--retry")  # T423: `--retry` takes the same one task ID as `--start`
if sys.argv[1:2] not in (["--start"], ["--retry"]):
    exit_outside_kit_project()
# `--start` runs in a `Bash` tool call, where $CLAUDE_PROJECT_DIR is empty (T234 D5): it finds the
# project from the cwd. The Stop hook gets the variable from the harness.
# T206: `--start` takes exactly one task ID. A bare or extra-arg `--start` is a usage error: it exits 2
# here, before any project lookup or `stop_hook()`, so it can never start a run for every due task.
if sys.argv[1:2] in (["--start"], ["--retry"]) and (len(sys.argv) != 3 or not sys.argv[2].strip()):  # V-2: '' is no ID
    print(f"usage: stop_auto_verify.py {sys.argv[1]} <TASK_ID>", file=sys.stderr)
    sys.exit(2)
ROOT = script_project_root() if sys.argv[1:2] in (["--start"], ["--retry"]) else project_root()
if ROOT is None:  # T234 D7: `--start` from a plugin, in no project: never read the plugin's board
    print(f"{sys.argv[2] if len(sys.argv) > 2 else '--start'}: {NO_PROJECT} — nothing started")
    sys.exit(1)
KANBAN = os.path.join(ROOT, "PROJECT_KANBAN.md")

import auto_closeout as ac  # noqa: E402
import auto_mode as am  # noqa: E402
import verify_record as vr  # noqa: E402

SKIP_NOT_DOCS = "SKIP, and git does not show a change of docs-only files"
CHILD_ENV = "CLAUDE_AUTO_VERIFY_RUN"
BUDGET_ENV, BUDGET_DEFAULT = "CLAUDE_AUTO_VERIFY_BUDGET_USD", "2"
TIMEOUT_ENV, TIMEOUT_DEFAULT_S = "CLAUDE_AUTO_VERIFY_TIMEOUT_S", 1800
SWITCH_ENV = "CLAUDE_AUTO_VERIFY"  # T203 D3: `off` -> only `Mode: auto` tasks run
BOARD_ENV = "CLAUDE_AUTO_VERIFY_BOARD"  # T410: `--start`'s own worktree, set by `start()` alone for `--run`
FILLED = "its result is already filled for commit"
VERIFY_ROW = re.compile(r"^\|\s*verify\s*\|(?P<result>[^|\n]*)\|(?P<notes>[^|\n]*)\|?[^\n]*$", re.M | re.I)
# T208: the verdict line starts a line with a bold `Verdict` label, then one upper-case word. The bold
# may close after the label (`**Verdict:** PASS`, `**Verdict**: PASS`) or after the whole sentence
# (`**Verdict: PASS**`, `**Verdict: PASS. All six ... hold.**`). The line-start anchor keeps a mention
# inside prose out; a line inside a fenced code block of the report still counts.
VERDICT = re.compile(r"^\s*\*\*Verdict(?::\*\*|\*\*:|:)\s*([A-Z]+)\b([^\n]*)", re.M)
# T209: a line that lists choices is not a verdict — the blank template `**Verdict:** PASS | FAIL | BLOCKED |
# SKIP` must not read as PASS. Right after the first word comes a `|`, or a `/`, a `,`, a dash (`-`, `–`,
# `—`), `or`, `and` or a space and then another verdict word, in any case (`PASS or fail`). The FIRST
# word stays upper-case only (T208). A verdict word later in a sentence (`PASS. Nothing is left to
# FAIL.`), a clause comma (`PASS, all six hold`) and a dash that starts prose (`PASS — all six hold`)
# are no choice.
CHOICES = re.compile(r"\s*(?:\||(?:[/,\-–—]|\b(?:or|and)\b)?\s*(?i:PASS|FAIL|BLOCKED|SKIP)\b)")
SESSION = re.compile(r"[^A-Za-z0-9-]")

# D7 — the report's `Not done:` line and the auto verify slot inside it. Three spellings count as
# the unwritten state and are replaced: the template's `<...>` placeholder (checked first, because
# the running text sits inside it; it spells its own options with `<result>` inside, so the match
# runs to the last `>` on the line), `auto verify: running (T182)`, and an earlier hook-written
# result. Anything else in that slot is the user's text and is left alone.
NOT_DONE = re.compile(r"^(?:[ \t]*)(?:\*\*Not done:\*\*|Not done:)[ \t]*(?P<body>[^\n]*)$", re.M)
SLOT_UNWRITTEN = (re.compile(r"<[ \t]*auto verify:[^\n]*>"),
                  re.compile(r"auto verify:[ \t]*running[ \t]*\(T182\)"),
                  re.compile(r"auto verify:[ \t]*[☑☐][^;\n]*"))


def warn(message):
    print(f"[hook:stop_auto_verify] {message}", file=sys.stderr)


def evidence_row(text):
    """The `verify` row inside `## Evidence`: (match, offset of the section), or (None, 0)."""
    m = re.search(r"^## Evidence[^\n]*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    if not m:
        return None, 0
    return VERIFY_ROW.search(m.group(1)), m.start(1)


def report_rel(task):
    """The file that holds this task's result, relative to its checkout — the one file a commit may
    touch without invalidating the run (`vr.same_code`)."""
    return vr.MINIMAL_LOG_REL if task.minimal else f"tasks/TASK_REVIEW_{task.task_id}.md"


def filled_for(task, result, notes, head):
    """True when this result stands for `head`: an earlier auto run for the same code, or a result
    the user filled. Either way no new run is due."""
    if vr.AUTO_ROW_TAG in notes:
        verified = vr.ROW_COMMIT.search(notes)
        return bool(verified and vr.same_code(task.checkout, task.task_id, verified.group(1), head,
                                              report_rel(task)))
    return "☑" in result


def due(task, head):
    """'' when this task's result is unfilled for `head`, else the one-line reason no run is due.
    Anything unreadable or missing is a reason too — the run is not started."""
    if task.minimal:
        hit, result, notes = vr.record_verify_line(task.body)
        if hit is None and vr.checked_field(task.body) is None:
            return "its Decision record has no `Checked:` field"
        if hit is not None and filled_for(task, result, notes, head):
            return f"{FILLED} {head[:12]}"
        return ""
    row, _ = evidence_row(task.text or "")
    if row is None:
        return "no `verify` row under `## Evidence`"
    if filled_for(task, row.group("result"), row.group("notes"), head):
        return f"{FILLED} {head[:12]}"
    return ""


def every_task():
    """T203 D3: True unless `CLAUDE_AUTO_VERIFY=off`. Off restores the T182 rule: only a task with
    the `Mode: auto` marker runs, every other task's `/verify` stays the user's."""
    return os.environ.get(SWITCH_ENV, "").strip().lower() != "off"


def eligible(task):
    """T203 D1: every task at Ready for Review, marked or not — unless the switch is off."""
    return task.marker or every_task()


def start(task, head, started_by=None, root=ROOT, script=None, log_name=None):
    """Start the detached run; return its log path (relative to `root`) and whether this call started
    it. `root` is the main checkout and `script` the hook file that does the run, this one by default
    (T410: `own_start`). The log is created exclusively first: it is the one lock the Stop hook and
    `--start` share, so one task and commit never run twice.

    T372: `started_by` (`--start` only) is the session that asked; the run writes it and the start
    time into its record as the start stamp. The Stop hook passes none, so its runs carry no stamp.

    T423: `log_name` is `--retry`'s own lock, `<ID>-<blocked commit>.retry.log`."""
    log_rel = os.path.join(RUNS_REL, log_name or f"{vr.safe_name(task.task_id, '_untagged')}-{head[:12]}.log")
    log_path = os.path.join(root, log_rel)
    os.makedirs(os.path.dirname(log_path), exist_ok=True)
    try:
        fd = os.open(log_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_APPEND, 0o644)
    except FileExistsError:
        return log_rel, False  # this task and commit already ran (or is running)
    env = dict(os.environ, **{CHILD_ENV: "1", "CLAUDE_PROJECT_DIR": root})
    env.pop(BOARD_ENV, None)
    if root != ROOT:
        env[BOARD_ENV] = ROOT
    stamp = [started_by, datetime.now(timezone.utc).isoformat()] if started_by else []
    try:
        subprocess.Popen([sys.executable, script or os.path.abspath(__file__), "--run", task.task_id,
                          task.report_path, task.checkout, head, log_rel, task.track,
                          "marked" if task.marker else "unmarked"] + stamp,
                         cwd=root, env=env, stdin=subprocess.DEVNULL, stdout=fd, stderr=fd,
                         close_fds=True, start_new_session=True)  # setsid: survives this hook
    finally:
        os.close(fd)
    return log_rel, True


def linked_worktree(root):
    """T203 (Stage 4 P2): True when `root` is a linked worktree, not the main checkout — its
    `PROJECT_KANBAN.md` is a stale branch copy, so nothing may start from it. Any git failure is
    False: the main-checkout behaviour, unchanged. T410: no `GIT_*` variable redirects the lookup."""
    try:
        lines = am._plain_git(root, "rev-parse", "--git-dir", "--git-common-dir").splitlines()
        git_dir, common = (os.path.realpath(os.path.join(root, line)) for line in lines)
        return git_dir != common
    except Exception:
        return False


NOT_OWN = ("this checkout is a linked worktree, but not this task's own one (the one on the branch that "
           "the main checkout's board row names; with no branch there, the one worktree whose branch "
           "names the task) — nothing started")


def own_start(task_id):
    """T410: `(main checkout, hook file, "")` when ROOT, a linked worktree, is `task_id`'s own one, else
    `(None, None, reason)`. The hook file is always the main checkout's copy (the owner's answer T2):
    with none there, as in a plugin install, nothing starts from a worktree."""
    main = am.main_checkout(ROOT)
    own = am.own_worktree(main, task_id) if main else None
    if own is None or os.path.realpath(own) != os.path.realpath(ROOT):
        return None, None, NOT_OWN
    script = os.path.join(main, ".claude", "hooks", "stop_auto_verify.py")
    if os.path.isfile(script):
        return main, script, ""
    return None, None, (f"the main checkout has no {os.path.relpath(script, main)} to do the run — nothing "
                        "started; run `--start` in the main checkout")


AMBIGUOUS = ("its checkout is ambiguous — the board row names no branch (`Started …: branch `<name>``) "
             "and not exactly one worktree's branch names the task — nothing started")
WORKTREE_NOTE = ("this checkout is a linked worktree; auto verify starts only from the main "
                 "checkout's board — nothing started")


def stop_hook():
    try:
        json.load(sys.stdin)
    except Exception:
        pass
    if linked_worktree(ROOT):
        warn(WORKTREE_NOTE)
        return
    try:
        with open(KANBAN, encoding="utf-8") as f:
            kanban = f.read()
    except Exception:
        return
    dirs = am.tasks_dirs(ROOT)
    for task_id, row in am.board_rows(kanban, ("Ready for Review",)):
        try:
            task = am.resolve(task_id, row, dirs)
            if task.ambiguous:
                warn(f"{task_id}: {AMBIGUOUS}")
                continue
            if task.minimal and not task.exists:
                # A minimal-track task always ends with a Decision record (T178 D5), so a row at
                # Ready for Review without one is worth saying once.
                warn(f"{task_id}: no Decision record for it in {vr.MINIMAL_LOG_REL} — auto verify "
                     "not started")
                continue
            if not eligible(task):  # CLAUDE_AUTO_VERIFY=off and no `Mode: auto` marker
                continue
            head = vr.head_commit(task.checkout)
            if not head:
                continue
            reason = due(task, head)
            if reason:
                if not reason.startswith(FILLED):
                    warn(f"{task_id}: {reason} — auto verify not started")
                continue
            log_rel, started = start(task, head)
            if started:
                warn(f"{task_id}: auto verify started for commit {head[:12]} — log {log_rel}")
        except Exception as exc:  # fail open: a bug here must never trap the session
            warn(f"{task_id}: skipped ({type(exc).__name__}: {exc})")


SESSION_ENV = "CLAUDE_CODE_SESSION_ID"


def starting_session():
    """T372: the id of the Claude Code session whose Bash call runs `--start` (`$CLAUDE_CODE_SESSION_ID`,
    which equals the transcript's session id, T196 F2), or None when it is unset or not the id shape."""
    value = os.environ.get(SESSION_ENV, "")
    return value if am.SESSION_ID.fullmatch(value) else None


NOT_BLOCKED = "its result is not the hook's own `blocked` result for this code"
RETRIED = "its one retry for this code already started"
RETRY_LOG = r"([0-9a-f]{12})\.retry\.log"


def retry_due(task, head, runs_dir):
    """T423: (the blocked commit, '') when `--retry` may start: the task's result is the hook's own
    `blocked` row or `verify:` line (`auto-run by hook`, `☐ blocked`, no `☑`) for the same code as
    `head`, and no `.retry.log` in `runs_dir` names a commit of the same code. Else (None, reason).
    A `fail`, a `pass`, a result the user filled and the unwritten row are never retried."""
    if task.minimal:
        hit, result, notes = vr.record_verify_line(task.body)
        if hit is None:
            return None, NOT_BLOCKED
    else:
        row, _ = evidence_row(task.text or "")
        if row is None:
            return None, "no `verify` row under `## Evidence`"
        result, notes = row.group("result"), row.group("notes")
    verified = vr.ROW_COMMIT.search(notes)
    if (vr.AUTO_ROW_TAG not in notes or "☑" in result or "blocked" not in result or not verified
            or not vr.same_code(task.checkout, task.task_id, verified.group(1), head, report_rel(task))):
        return None, NOT_BLOCKED
    own = re.compile(re.escape(f"{vr.safe_name(task.task_id, '_untagged')}-") + RETRY_LOG)
    for name in sorted(os.listdir(runs_dir)) if os.path.isdir(runs_dir) else ():
        found = own.fullmatch(name)
        if not found:
            continue
        try:
            earlier = vr._git(task.checkout, "rev-parse", "--verify", "-q",
                              f"{found.group(1)}^{{commit}}").strip()
        except Exception:
            return None, RETRIED  # a retry log git cannot place: fail closed
        if vr.same_code(task.checkout, task.task_id, earlier, head, report_rel(task)):
            return None, RETRIED
    return verified.group(1), ""


def start_one(task_id, retry=False):
    """T203 D2: `--start <ID>` — the Supervisor's entry. The same checks and the same detached
    `start()` as the Stop hook, for one task; prints one line (the log path, or why nothing
    started) and returns at once. 0 when this call started a run, 1 otherwise.

    T423: `--retry <ID>` (`retry`) makes the same checks, but in place of `due` it starts only on
    the hook's own `blocked` result for this code (`retry_due`), and its lock is the exclusive log
    `<ID>-<blocked commit>.retry.log`: one retry per code, with no row reset, commit or log delete."""
    if os.environ.get(CHILD_ENV):
        print(f"{task_id}: inside an auto verify run ({CHILD_ENV}=1) — nothing started")
        return 1
    linked, main, script = linked_worktree(ROOT), ROOT, None
    if linked:
        main, script, reason = own_start(task_id)
        if reason:
            print(f"{task_id}: {reason}")
            return 1
    try:
        with open(KANBAN, encoding="utf-8") as f:
            kanban = f.read()
    except Exception as exc:
        print(f"{task_id}: cannot read PROJECT_KANBAN.md ({type(exc).__name__}) — nothing started")
        return 1
    rows = [row for tid, row in am.board_rows(kanban, ("Ready for Review",)) if tid == task_id]
    if not rows:
        print(f"{task_id}: not at Ready for Review on PROJECT_KANBAN.md — nothing started")
        return 1
    try:
        branch = am.row_branch(rows[0]) if linked else None
        if branch and branch != am.branch_of(ROOT):
            print(f"{task_id}: its board row here names the branch {branch}, which is not checked out "
                  "here — nothing started")
            return 1
        # T410: the own worktree is settled, so only its own report counts
        task = am.resolve(task_id, rows[0], [os.path.join(ROOT, "tasks")] if linked else am.tasks_dirs(ROOT))
        if task.ambiguous:
            print(f"{task_id}: {AMBIGUOUS}")
            return 1
        if task.minimal and not task.exists:
            print(f"{task_id}: no Decision record for it in {vr.MINIMAL_LOG_REL} — nothing started")
            return 1
        if not eligible(task):
            print(f"{task_id}: {SWITCH_ENV}=off and the task has no `Mode: auto` line — nothing "
                  "started; /verify stays yours")
            return 1
        head = vr.head_commit(task.checkout)
        if not head:
            print(f"{task_id}: no head commit in {task.checkout} — nothing started")
            return 1
        if retry:
            blocked, reason = retry_due(task, head, os.path.join(main, RUNS_REL))
            log_name = f"{vr.safe_name(task_id, '_untagged')}-{(blocked or '')[:12]}.retry.log"
        else:
            reason, log_name = due(task, head), None
        if reason:
            print(f"{task_id}: {reason} — nothing started")
            return 1
        log_rel, started = start(task, head, starting_session(), main, script, log_name)
        log_rel = os.path.join(main, log_rel) if linked else log_rel  # a path to follow from here
    except Exception as exc:  # fail open: one line, never a traceback
        print(f"{task_id}: nothing started ({type(exc).__name__}: {exc})")
        return 1
    if not started:
        print(f"{task_id}: {RETRIED} — nothing started; log {log_rel}" if retry else
              f"{task_id}: a run for commit {head[:12]} already started — log {log_rel}")
        return 1
    print(f"{task_id}: auto verify {'retry (once for this code) ' if retry else ''}started for commit "
          f"{head[:12]} — log {log_rel}")
    return 0


# ── the detached run ──────────────────────────────────────────────────────────────────────
def budget():
    value = os.environ.get(BUDGET_ENV, "").strip()
    try:
        return value if float(value) > 0 else BUDGET_DEFAULT
    except ValueError:
        return BUDGET_DEFAULT


def timeout_s():
    try:
        value = int(os.environ.get(TIMEOUT_ENV, ""))
        return value if value > 0 else TIMEOUT_DEFAULT_S
    except ValueError:
        return TIMEOUT_DEFAULT_S


def parse(stdout):
    """(verdict, session, reason) from `claude -p --output-format json` output. The verdict is
    `pass`, `fail`, `skip` (a lone SKIP line, T289) or `blocked`."""
    try:
        data = json.loads(stdout)
    except Exception:
        return "blocked", "none", "output is not JSON"
    if not isinstance(data, dict):
        return "blocked", "none", "output is not a JSON object"
    session = SESSION.sub("", str(data.get("session_id") or ""))[:64] or "none"
    if data.get("subtype") != "success" or data.get("is_error") is not False:
        return "blocked", session, "run did not succeed"
    verdicts = {word for word, rest in VERDICT.findall(str(data.get("result") or ""))
                if not CHOICES.match(rest)}
    if verdicts == {"PASS"}:
        return "pass", session, ""
    if verdicts == {"FAIL"}:
        return "fail", session, ""
    if verdicts == {"SKIP"}:  # T289: `run()` turns it into a pass only if git says docs-only
        return "skip", session, ""
    return "blocked", session, "no single verdict line"


def verify_request(task_id, checkout, head):
    """The `-p` text: `/verify <ID>`, plus, when the branch changes shell test suites, a request to
    run each (T368). A `.sh` suite is never docs-only (T289), so a SKIP on it always blocked.
    T403: a branch that changes only test files (and docs-only files) gets the run commands for
    every changed test file instead; no test path is docs-only, so a SKIP on it is never a `skip-pass`
    (T423: `run()` then runs the tests itself)."""
    tests = vr.test_only_change(checkout, head)
    if tests:
        commands = vr.test_run_commands(tests, lambda path: os.path.isfile(os.path.join(checkout, path)))
        return (f"/verify {task_id} — this branch changes only test files ({', '.join(tests)}): they "
                "are its runtime surface. From the repository root run "
                + "; ".join(f"`{command}`" for command in commands)
                + ". Answer PASS or FAIL by the exit code: PASS only when every one exits 0; SKIP is "
                "not an answer for them.")
    suites = vr.shell_suites_changed(checkout, head)
    if not suites:
        return f"/verify {task_id}"
    return (f"/verify {task_id} — this branch changes the shell test suite(s) {', '.join(suites)}: "
            "they are its runtime surface. Run each with `bash <path>` from the repository root and "
            "answer PASS or FAIL by its exit code; SKIP is not an answer for them.")


def call_claude(checkout, head=None):
    command = ["claude", "-p", verify_request(sys.argv[2], checkout, head), "--max-budget-usd", budget(),
               "--output-format", "json"]
    print("$ " + shlex.join(command), flush=True)
    env = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_PROJECT_DIR", BOARD_ENV)}
    try:
        proc = subprocess.Popen(command, cwd=checkout, env=env, stdin=subprocess.DEVNULL,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                start_new_session=True)
    except FileNotFoundError:
        return "", "claude not found on PATH"
    try:
        out, err = proc.communicate(timeout=timeout_s())
    except subprocess.TimeoutExpired:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except Exception:
            proc.kill()
        out, err = proc.communicate()
        print(out or "", err or "", sep="\n", flush=True)
        return None, f"timed out after {timeout_s()}s"
    print(out or "", err or "", sep="\n", flush=True)
    return out, ""


def run_tests(checkout, commands, empty_ok=()):
    """T423: run the changed tests of a test-only branch (`vr.test_run_commands`) after a SKIP answer.
    Each command is an argv list (no shell; `python3` is this interpreter, `bash` is found only in the
    absolute folders of PATH), cwd = the checkout, all inside one `timeout_s()` limit of their own,
    output to the run log (bytes that are not UTF-8 are replaced). Returns (verdict, reason):
    `tests-pass` when every exit code is 0, `fail` on any other exit code, `blocked` when pytest is
    missing, a command cannot start or the time runs out. Python reads and writes bytecode only in
    a new empty folder (`PYTHONPYCACHEPREFIX`, review R3-4): a `.pyc` in the checkout's trusted
    `__pycache__` folders is never loaded. R11-1: for a command in `empty_ok` (a found importer file
    that is not a test file by name), pytest's exit 5 (no tests collected) is not a fail."""
    with tempfile.TemporaryDirectory(prefix="auto-verify-pycache-") as cache:
        return _run_tests(checkout, commands, cache, empty_ok)


def _run_tests(checkout, commands, cache, empty_ok=()):
    env = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_PROJECT_DIR", BOARD_ENV)}
    env["PYTHONPYCACHEPREFIX"] = cache
    deadline = time.monotonic() + timeout_s()
    print(f"python: {sys.executable}", flush=True)
    if any(command.startswith("python3 ") for command in commands):
        try:  # the Debate's guard: no pytest is an environment gap (`blocked`), not a failed test
            probe = subprocess.run([sys.executable, "-c", "import pytest"], cwd=checkout, env=env,
                                   stdin=subprocess.DEVNULL, capture_output=True, timeout=60)
        except Exception as exc:
            return "blocked", f"pytest could not be checked ({type(exc).__name__})"
        if probe.returncode != 0:
            return "blocked", f"pytest is not installed for {sys.executable}"
    absolute = os.pathsep.join(d for d in env.get("PATH", "").split(os.pathsep) if os.path.isabs(d))
    failed = []
    for command in commands:
        argv = shlex.split(command)
        if argv[:1] == ["python3"]:
            argv[0] = sys.executable
            if "pytest" in argv and argv[argv.index("pytest") - 1] == "-m":  # R4-1: no `.pytest_cache/`
                argv[argv.index("pytest") + 1:argv.index("pytest") + 1] = ["-p", "no:cacheprovider"]
        elif argv[:1] == ["bash"]:  # R1-4: never a `bash` the checkout ships, whatever PATH holds
            argv[0] = shutil.which("bash", path=absolute) or ""
            if not argv[0]:
                return "blocked", "no `bash` in an absolute PATH folder"
        print(f"$ {command}", flush=True)
        try:
            proc = subprocess.Popen(argv, cwd=checkout, env=env, stdin=subprocess.DEVNULL,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                    encoding="utf-8", errors="replace", start_new_session=True)
        except OSError as exc:
            return "blocked", f"the test command could not start ({type(exc).__name__})"
        try:
            out, _ = proc.communicate(timeout=max(1.0, deadline - time.monotonic()))
        except subprocess.TimeoutExpired:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except Exception:
                proc.kill()
            out, _ = proc.communicate()
            print(out or "", flush=True)
            return "blocked", f"the tests timed out after {timeout_s()}s"
        print(out or "", f"exit {proc.returncode}", sep="\n", flush=True)
        if proc.returncode != 0 and not (proc.returncode == 5 and command in empty_ok):  # R11-1
            failed.append(command)
    if failed:
        return "fail", "the tests run by hook did not all exit 0: " + "; ".join(failed)
    return vr.TESTS_PASS, ""


# an untracked path starting so may shadow the built-in `/verify` (guide AC 3: `skills/verify*`)
STRAY = ("skills/verify", ".claude/skills/verify", ".claude/commands/verify")


def shown(rel):
    """A path as the log shows it: bytes that are not UTF-8 as `\\xNN`, never a crash."""
    return os.fsencode(rel).decode("utf-8", "backslashreplace")


def _git_paths(top, *args):
    """The NUL-separated paths a read-only git command prints, as file-system strings (R1-3: a name
    that is not UTF-8 keeps its bytes). Raises on any git failure."""
    done = subprocess.run(["git", "-C", top, *args], capture_output=True, timeout=vr.GIT_TIMEOUT_S,
                          env=dict(os.environ, GIT_NO_REPLACE_OBJECTS="1"))
    if done.returncode != 0:
        raise OSError(done.stderr.decode("utf-8", "replace").strip())
    return {os.fsdecode(path) for path in done.stdout.split(b"\0") if path}


def untracked(checkout):
    """T423: (the checkout's top folder, the set of its untracked files, ignored files excluded), or
    (None, None) on any git doubt. Read-only: `git ls-files --others` writes nothing, not even the index."""
    try:
        top = vr._git(checkout, "rev-parse", "--show-toplevel").strip()
        return os.path.realpath(top), _git_paths(top, "ls-files", "--others", "--exclude-standard", "-z",
                                                 "--full-name")
    except Exception:
        return None, None


def _changed_since(top, head):
    """R2-4: the tracked paths whose index or working-tree content differs from `head`, read-only.
    `git diff-index --cached` gives the staged ones; `git diff-index` (no refresh) lists every path
    whose stat data looks changed, and each is kept only when its content (`git hash-object`, no
    `-w`) is not the blob at `head`, its file mode is not the one at `head` (round 3: a `chmod +x`
    is not content), or it is gone or a link. Raises on any git failure."""
    staged = _git_paths(top, "diff-index", "--cached", "--name-only", "-z", "--no-renames", head, "--")
    changed = set(staged)
    raw = subprocess.run(["git", "-C", top, "diff-index", "--raw", "-z", "--no-renames", "--no-abbrev", head,
                          "--"], capture_output=True, timeout=vr.GIT_TIMEOUT_S, check=True,
                         env=dict(os.environ, GIT_NO_REPLACE_OBJECTS="1")).stdout.split(b"\0")
    looks = {}  # path -> (mode at head, mode in the working tree)
    for meta, name in zip(raw[0::2], raw[1::2]):
        fields = meta.lstrip(b":").split()
        if len(fields) < 2:
            raise ValueError("git diff-index --raw: unexpected output")
        looks[os.fsdecode(name)] = (fields[0], fields[1])
    for path in sorted(set(looks) - staged):
        full = os.path.join(top, path)
        if looks[path][0] != looks[path][1] or not os.path.isfile(full) or os.path.islink(full):
            changed.add(path)
            continue
        blob = vr._git(top, "rev-parse", "--verify", "-q", f"{head}:{path}").strip()
        if vr._git(top, "hash-object", "--", path).strip() != blob:
            changed.add(path)
    return changed


def _stat_untrusted(top):
    """R3-5, R3-6 (Debate): the settings under which `git diff-index` misses a real change, or ''.
    `core.fileMode=false` hides a `chmod +x`; `core.trustctime=false` and `core.checkStat=minimal`
    hide an edit that keeps size and mtime. Read-only `git config --get`; exit 1 means unset (git's
    default, which is safe); any other failure raises."""
    for key, unsafe, flag in (("core.fileMode", "false", "--bool"), ("core.trustctime", "false", "--bool"),
                              ("core.checkStat", "minimal", None), ("core.fsmonitor", None, None)):
        argv = ["git", "-C", top, "config"] + ([flag] if flag else []) + ["--get", key]
        proc = subprocess.run(argv, capture_output=True, text=True, timeout=vr.GIT_TIMEOUT_S,
                              env=dict(os.environ, GIT_NO_REPLACE_OBJECTS="1"))
        if proc.returncode not in (0, 1):
            raise RuntimeError(f"git config --get {key}")
        value = proc.stdout.strip().lower()
        if unsafe is None and value not in ("", "false", "0", "no", "off"):  # R4-4: a hook can say "no change"
            return f"{key} is set, which lets git miss a changed file"
        if unsafe is not None and value == unsafe:
            return f"{key}={unsafe} lets git miss a changed file"
    return ""


# R2-1, round 3: the ignored files trusted for a test run. Every other ignored file blocks, because a
# test could load, run or read it. `__pycache__` is Python's own bytecode for the committed sources; the
# hooks' `.state/` folder is this kit's own runtime state, written by the hooks during the session.
IGNORED_TRUSTED_DIRS = ("__pycache__",)
IGNORED_TRUSTED_PREFIXES = (".claude/hooks/.state/", ".pytest_cache/")  # R4-1 (owner): pytest's cache,
# never read by the hook's test run, which turns the cache plugin off
# Review R3-1, R3-2 (Debate, 3 Advocates): the kit's other runtime output, only as direct-child files
# of one suffix: the headless run's trace (`post_tool_trace.py`) and the run's own log or retry lock.
# Never a whole folder: `.claude/verify-runs/*.created/` holds moved files, a `conftest.py` among them.
IGNORED_TRUSTED_FILES = (("memory/event-trace/", ".jsonl"), (".claude/verify-runs/", ".log"))


def _trusted_folder(folder):
    """A folder (`a/b/`) the trusted ignored files may live in, or a parent of one."""
    return ("__pycache__" in folder.split("/") or folder.startswith(IGNORED_TRUSTED_PREFIXES)
            or any(prefix.startswith(folder) or folder.startswith(prefix)
                   for prefix in IGNORED_TRUSTED_PREFIXES + tuple(f for f, _ in IGNORED_TRUSTED_FILES)))


def _walk_folders(top):
    """Every folder under `top` as `a/b/`, `.git` and links not entered."""
    found = set()
    for root, dirs, _ in os.walk(top):
        dirs[:] = [d for d in dirs if d != ".git" and not os.path.islink(os.path.join(root, d))]
        rel = os.path.relpath(root, top)
        if rel != ".":
            found.add(rel.replace(os.sep, "/") + "/")
    return found


def _untracked_folders(top):
    """R3-7, R4-3: folders the index does not hold and no trusted file explains (empty ones included)."""
    tracked = set()
    for path in _git_paths(top, "ls-files", "-z", "--full-name"):
        parts = path.split("/")[:-1]
        tracked.update("/".join(parts[:k]) + "/" for k in range(1, len(parts) + 1))
    return sorted(folder for folder in _walk_folders(top) if folder not in tracked and not _trusted_folder(folder))


def remove_new_empties(top, folders_before):
    """R4-2 (owner): remove a folder the hook's move emptied that did not exist before the call."""
    for folder in sorted(_walk_folders(top) - folders_before, key=len, reverse=True):
        full = os.path.join(top, folder)
        try:
            if not os.path.islink(full.rstrip("/")) and not os.listdir(full):
                os.rmdir(full)
        except OSError as exc:
            print(f"folder not removed: {shown(folder)} ({type(exc).__name__})", flush=True)


def _trusted_ignored(path):
    """True for an ignored file the test run may ignore (R2-1, round 3, R3-1)."""
    if path.startswith(IGNORED_TRUSTED_PREFIXES) or set(path.split("/")[:-1]) & set(IGNORED_TRUSTED_DIRS):
        return True
    return any(path.startswith(folder) and "/" not in path[len(folder):] and path.endswith(suffix)
               for folder, suffix in IGNORED_TRUSTED_FILES)


def tree_differs(top, head, report_rel, kept):
    """R1-1, R2-1: why the checkout is not the commit `head` for a test run, or ''. Any of:
      * a tracked file that differs from `head`, staged or not (the task's result file excepted),
        read with plumbing that never rewrites the index (R2-4: `git diff`, even with
        `--no-optional-locks`, refreshes stale stat data and writes it; `_changed_since`);
      * a tracked file marked `--assume-unchanged` or `--skip-worktree`, which hides its edits (R2-5);
      * any untracked file (`kept`, the files left after the call's were moved): the tests could
        import, source or read it, and the commit does not hold it;
      * a git setting under which `git diff-index` misses a change (`_stat_untrusted`, R3-5, R3-6);
      * a folder the index does not hold, empty ones included, unless trusted files explain it (R3-7, R4-3);
      * any ignored file outside `__pycache__` folders and `.claude/hooks/.state/`, other than a
        direct-child `memory/event-trace/*.jsonl` or `.claude/verify-runs/*.log` (R3-1, R3-2).
    Any git doubt is a reason."""
    try:
        changed = _changed_since(top, head)
        flags = subprocess.run(["git", "-C", top, "ls-files", "-v", "-z"], capture_output=True,
                               timeout=vr.GIT_TIMEOUT_S, env=dict(os.environ, GIT_NO_REPLACE_OBJECTS="1"))
        ignored = _git_paths(top, "ls-files", "--others", "--ignored", "--exclude-standard", "-z",
                             "--full-name")
        folders = _untracked_folders(top)
        unsafe = _stat_untrusted(top)
    except Exception as exc:
        return f"git cannot compare the checkout with the commit ({type(exc).__name__})"
    if flags.returncode != 0:
        return "git cannot read the index flags"
    hidden = sorted(os.fsdecode(entry[2:]) for entry in flags.stdout.split(b"\0")
                    if entry[:1].islower() or entry[:1] == b"S")
    changed.discard(report_rel)
    untracked_code = sorted(kept)  # round 3: a test can read a docs-only file too
    real_top = os.path.realpath(top)
    ignored_code = sorted(path for path in ignored if not _trusted_ignored(path)  # R4-5: never through a link
                          or os.path.realpath(os.path.join(top, path)) != os.path.join(real_top, path))
    if unsafe:
        return unsafe
    for found, why in ((changed, "the checkout has uncommitted changes, so the tests would not run the commit"),
                       (hidden, "tracked files are marked assume-unchanged or skip-worktree"),
                       (untracked_code, "untracked files could change the test run"),
                       (folders, "untracked folders could change the test run"),
                       (ignored_code, "ignored files could change the test run")):
        if found:
            return f"{why}: " + ", ".join(shown(path) for path in sorted(found)[:5])
    return ""


class ImporterSearchGap(RuntimeError):
    """R10-2: a fixed reason the importer search cannot be trusted; its text goes into the row."""


def importer_commands(checkout, head, tests, cap=100, empty_ok=None):
    """R6-1 / R7-1 / R7-2 (owner Q200 option 1, then "importer files only"): the commands for the test
    files at `head` that name a changed test `.py` module. Read-only `git grep -l -z -w -F` for the
    module name as a whole word, in `*.py` files under the test dirs, on the commit's tree, with no
    colour and no lazy fetch. Over-matching only adds tests to the run, which fails closed. A found
    `test_*.py` file runs on its own, a found `conftest.py` runs its folder, and any other found `.py`
    file (a helper) is searched for in turn. R8-1: a found test file (`test_*.py` or `*_test.py`, both
    collected by pytest) is searched for in turn too, and a found `__init__.py` is searched for by its
    package folder's name, and R9-1 runs that package folder (`from . import x` names neither). R10-1 / R11-1
    (owner Q207): any other found file (a helper) runs alone too, whatever tests it holds, and is searched
    in turn; its command goes into `empty_ok`, so pytest's "no tests collected" is not a fail.
    R10-2 / R11-2: any tracked symlink or submodule under the test dirs raises `ImporterSearchGap` (git
    grep cannot read its target). R8-2: the grep ignores the user's `GIT_*_PATHSPECS` settings. Raises on any git failure, an importer path that is not a
    safe test path, or more than `cap` modules searched, so the caller ends `blocked`."""
    queue = [path for path in tests if vr.test_path(path) and path.endswith(".py")]
    seen, commands = set(), []
    pathspecs = [f"{root}*.py" for root in vr.TEST_DIRS]
    env = {key: value for key, value in os.environ.items()
           if key not in ("GIT_LITERAL_PATHSPECS", "GIT_GLOB_PATHSPECS", "GIT_NOGLOB_PATHSPECS", "GIT_ICASE_PATHSPECS")}
    env.update(GIT_NO_REPLACE_OBJECTS="1", GIT_NO_LAZY_FETCH="1")
    if queue:  # R10-2 / R11-2: git grep reads no symlink or submodule target, so importers would be missed
        proc = subprocess.run(["git", "-C", checkout, "--no-pager", "ls-tree", "-r", "-z", head, "--", *vr.TEST_DIRS],
                              capture_output=True, timeout=vr.GIT_TIMEOUT_S, env=env)
        if proc.returncode != 0:
            raise RuntimeError("git ls-tree for the test dirs")
        for entry in proc.stdout.split(b"\0"):
            meta, _, name = entry.partition(b"\t")
            if meta.startswith((b"120000 ", b"160000 ")):
                raise ImporterSearchGap("a symlink or submodule in the test folders: git grep cannot read it")
    while queue:
        current = queue.pop(0)
        stem = current.rsplit("/", 1)[-1][:-len(".py")]
        if stem == "__init__":  # R8-1 (b): importers name the package folder
            stem = current.rsplit("/", 2)[-2] if current.count("/") >= 1 else stem
        if stem in seen:
            continue
        seen.add(stem)
        if len(seen) > cap:
            raise RuntimeError("too many modules to search for importers")
        proc = subprocess.run(["git", "-C", checkout, "--no-pager", "grep", "--no-color", "-l", "-z", "-w", "-F",
                               "-e", stem, head, "--", *pathspecs], capture_output=True,
                              timeout=vr.GIT_TIMEOUT_S, env=env)
        if proc.returncode == 1:
            continue
        if proc.returncode != 0:
            raise RuntimeError("git grep for importers")
        for entry in proc.stdout.split(b"\0"):
            found = os.fsdecode(entry)
            if not found:
                continue
            if found.startswith(head + ":"):
                found = found[len(head) + 1:]
            if not (vr.test_path(found) and found.endswith(".py")):
                raise ValueError("an importer path that is not a safe test path")
            name = found.rsplit("/", 1)[-1]
            if vr.TEST_FILE.fullmatch(name) or name.endswith("_test.py"):
                command = f"python3 -B -m pytest {found}"
                queue.append(found)  # R8-1 (a): its own importers run too
            elif name in ("conftest.py", "__init__.py"):  # R9-1: a package's own files may import it relatively
                command = f"python3 -B -m pytest {found.rsplit('/', 1)[0]}"
                if name == "__init__.py":
                    queue.append(found)
            else:  # R11-1: a helper runs alone too (a `python_files` name, a TestCase class, ...)
                command = f"python3 -B -m pytest {found}"
                queue.append(found)
                if empty_ok is not None and command not in empty_ok:
                    empty_ok.append(command)
            if command not in commands:
                commands.append(command)
    return commands


def _no_link_below(root, path):
    """True when no folder from `root` down to `path`'s folder is a symlink (R1 lead: a planted
    `.created` link would send the moved files elsewhere)."""
    rel = os.path.relpath(os.path.dirname(path), root)
    here = root
    for part in [] if rel == "." else rel.split(os.sep):
        here = os.path.join(here, part)
        if os.path.islink(here):
            return False
    return not os.path.islink(root)


def remove_emptied_parents(top, paths):
    """Verify run V-1 (item 4): after the before-call move of stray `/verify` files, remove each parent
    folder below `top` that the move left empty (deepest first; a link or a folder with anything left
    stays), so an empty untracked `skills/verify/` cannot block the test-only run."""
    for rel in sorted(paths, key=len, reverse=True):
        parts = rel.split("/")[:-1]
        while parts:
            full = os.path.join(top, *parts)
            try:
                if os.path.islink(full) or not os.path.isdir(full) or os.listdir(full):
                    break
                os.rmdir(full)
            except OSError as exc:
                print(f"folder not removed: {shown('/'.join(parts))} ({type(exc).__name__})", flush=True)
                break
            parts.pop()


def move_out(top, paths, dest_root):
    """T423: move each untracked `paths` entry (relative to `top`) to the same path under `dest_root`;
    never delete one, and remove no folder (R1-9). A path that leaves `top`, or whose folder is a link,
    stays where it is, and so does one whose destination folder is a link; a taken destination gets a
    `.1`, `.2` … suffix. One log line per path."""
    runs = os.path.dirname(dest_root)
    for rel in sorted(paths):
        source = os.path.join(top, rel)
        folder = os.path.realpath(os.path.dirname(source))
        if (os.path.isabs(rel) or ".." in rel.split("/") or not os.path.lexists(source)
                or (folder != top and not folder.startswith(top + os.sep))
                or folder != os.path.normpath(os.path.dirname(source))):
            print(f"not moved (outside the checkout, or gone): {shown(rel)}", flush=True)
            continue
        target, n = os.path.join(dest_root, rel), 0
        while os.path.lexists(target):
            n += 1
            target = os.path.join(dest_root, f"{rel}.{n}")
        if not _no_link_below(runs, target):
            print(f"not moved (a link in the destination): {shown(rel)}", flush=True)
            continue
        try:
            os.makedirs(os.path.dirname(target), exist_ok=True)
            try:
                os.replace(source, target)
            except OSError:
                shutil.move(source, target)
        except Exception as exc:
            print(f"not moved ({type(exc).__name__}): {shown(rel)}", flush=True)
            continue
        print(f"moved out: {shown(rel)} -> {shown(target)}", flush=True)


def one_base(checkout, head):
    """The one merge-base of the default branch and `head` (the `tests-pass` record's `base`), or None."""
    try:
        bases = vr._git(checkout, "merge-base", "--all", vr._base(), head).split()
    except Exception:
        return None
    return bases[0] if len(bases) == 1 and vr.SHA_PATTERN.match(bases[0]) else None


def move_created(top, before, checkout, dest, folders_before=None):
    """Move what appeared since `before`; say so when git cannot list the files (R1-3). Then remove
    the folders that move emptied and that were not there before the call (R4-2)."""
    if top is None:
        return
    now = untracked(checkout)[1]
    if now is None:
        print("untracked files not read (git) after the run — nothing moved", flush=True)
        return
    move_out(top, now - before, dest)
    if folders_before is not None:
        remove_new_empties(top, folders_before)


def stray(path):
    return path.startswith(STRAY)


def settle_skip(checkout, head):
    """T289: a SKIP answer is a pass only when git agrees that nothing the branch changed has a
    runtime surface (`verify_record.docs_only_change`; the model's text is not read again). Returns
    (verdict, reason, base, paths): `skip-pass`, or `blocked` for any doubt."""
    found = vr.docs_only_change(checkout, head)
    if found is None:
        return "blocked", SKIP_NOT_DOCS, None, ()
    return vr.SKIP_PASS, "", found[0], found[1]


def replace_text(path, text):
    """T402: swap the whole new file in. `open(path, "w")` empties it first, and a reader in that
    gap sees a report with no `verify` row. The temp file sits in the report's own folder, so
    `os.replace` replaces a symlink at `path` and never writes through it (the
    `session_start_resume_mark.py` rule); it keeps the old mode, and a failed write leaves the old
    file and no temp file."""
    folder = os.path.dirname(os.path.abspath(path))
    mode = stat.S_IMODE(os.stat(path).st_mode)
    fd, temporary = tempfile.mkstemp(dir=folder, prefix=".report-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
        os.chmod(temporary, mode)
        os.replace(temporary, path)
    except BaseException:
        if os.path.exists(temporary):
            os.unlink(temporary)
        raise


def write_row(review_path, task_id, cells):
    with open(review_path, encoding="utf-8") as f:
        text = f.read()
    row, offset = evidence_row(text)
    if row is None:
        print(f"no `verify` row in {review_path} — row not written", flush=True)
        return
    notes = row.group("notes")
    if "☑" in row.group("result") and vr.AUTO_ROW_TAG not in notes:
        print("the row was filled during the run — kept, not overwritten", flush=True)
        return
    new = f"| verify | {cells[0]} | {cells[1]} |"
    replace_text(review_path, text[:offset + row.start()] + new + text[offset + row.end():])


def write_verify_line(log_path, task_id, line):
    """D3: the `verify:` line under the Decision record's `Checked:` field. The file is re-read
    immediately before the write, because a live session may be editing another record in it."""
    with open(log_path, encoding="utf-8") as f:
        text = f.read()
    block = am.record_block(text, task_id, skip_comments=True)
    if block is None:
        print(f"no Decision record for {task_id} in {log_path} — line not written", flush=True)
        return
    start_at, end_at, body = block
    hit, result, notes = vr.record_verify_line(body)
    if hit is not None:
        if "☑" in result and vr.AUTO_ROW_TAG not in notes:
            print("the record's `verify:` line was filled during the run — kept, not overwritten",
                  flush=True)
            return
        new_body = body[:hit.start()] + f"- {line}" + body[hit.end():]
    else:
        field = vr.checked_field(body)
        if field is None:
            print(f"the Decision record for {task_id} has no `Checked:` field — line not written",
                  flush=True)
            return
        new_body = body[:field.end()] + f"\n- {line}" + body[field.end():]
    replace_text(log_path, text[:start_at] + new_body + text[end_at:])


def write_slot(report_path, task_id, minimal, slot):
    """D7: the report's `Not done:` auto verify slot. The merge clause is left exactly as it is; a
    slot the user wrote, no `Not done:` line, or two of them, write nothing and say so here."""
    with open(report_path, encoding="utf-8") as f:
        text = f.read()
    block = (am.record_block(text, task_id, skip_comments=True) if minimal
             else am.section(text, am.AUTO_SECTION, skip_comments=True))
    if block is None:
        print(f"no report section for {task_id} in {report_path} — auto verify slot not written",
              flush=True)
        return
    start_at, end_at, body = block
    lines = list(NOT_DONE.finditer(body))
    if len(lines) != 1:
        print(f"{len(lines)} `Not done:` line(s) in the report for {task_id} — auto verify slot not "
              "written; never guess which one is the report's", flush=True)
        return
    old = lines[0].group("body")
    for pattern in SLOT_UNWRITTEN:
        unwritten = pattern.search(old)
        if unwritten:
            new = old[:unwritten.start()] + slot + old[unwritten.end():]
            break
    else:
        print(f"the `Not done:` auto verify slot of {task_id} is not the unwritten state "
              f"({old!r}) — left as the user wrote it", flush=True)
        return
    new_body = body[:lines[0].start("body")] + new + body[lines[0].end("body"):]
    replace_text(report_path, text[:start_at] + new_body + text[end_at:])


def run():
    task_id, report_path, checkout, head, log_rel, track = sys.argv[2:8]
    minimal = track == "minimal"
    # T203 D6: a run started by a hook before T203 passes no 9th argument; it was always marked.
    marked = len(sys.argv) < 9 or sys.argv[8] == "marked"
    # T372: a `--start` run carries its start stamp as argv 9 and 10 (session, ISO time).
    started_by, started_at = sys.argv[9:11] if len(sys.argv) == 11 else (None, None)
    # T423: a stray `/verify` skill is moved out before the call; what the run creates, after it
    dest = os.path.join(ROOT, RUNS_REL, os.path.basename(log_rel)[:-len(".log")] + ".created")
    top, before = untracked(checkout)
    if top is None:
        print("untracked files not read (git) — nothing will be moved", flush=True)
    else:
        strays = {path for path in before if stray(path)}
        move_out(top, strays, dest)
        remove_emptied_parents(top, strays)  # V-1: an emptied `skills/verify/` would block the run
        before -= strays
    folders_before = _walk_folders(top) if top is not None else None  # after the stray move (V-1)
    out, reason = call_claude(checkout, head)
    if reason:
        verdict, session = "blocked", "none"
    else:
        verdict, session, reason = parse(out)
    base, paths = None, ()
    move_created(top, before, checkout, dest, folders_before)  # R1-1: what the call made never reaches the test run
    if verdict == "skip":  # T289: the only verdict git can turn into a pass
        tests = vr.test_only_change(checkout, head)
        if tests:  # T423: the hook runs the changed tests itself; their exit codes decide
            paths = vr.test_run_commands(tests, lambda path: os.path.isfile(os.path.join(checkout, path)))
            empty_ok = []  # R11-1: found helper runs where "no tests collected" is not a fail
            try:  # R6-1: a test file that imports a changed test module runs too (R6-1, R7-1, R8-1; owner Q201: the importer file)
                changed = list(paths)
                paths = paths + [command for command in importer_commands(checkout, head, tests, empty_ok=empty_ok)
                                 if command not in paths]
                empty_ok = [command for command in empty_ok if command not in changed]  # a changed file's own run keeps exit 5 a fail
                grep_failed = ""
            except Exception as exc:
                grep_failed = (f"importers of the changed test modules not searched ({exc})" if isinstance(exc, ImporterSearchGap)
                               else f"git cannot search for importers of the changed test modules ({type(exc).__name__})")
            now = untracked(checkout)[1] if top is not None else None
            if grep_failed:
                differs = grep_failed
            elif now is None:
                differs = "untracked files not read (git)"
            elif now - before:  # R2-2: a file the call left that could not be moved still decides
                differs = "files the run created could not be moved out: " + \
                    ", ".join(shown(path) for path in sorted(now - before)[:5])
            else:
                differs = tree_differs(top, head, os.path.relpath(os.path.realpath(report_path), top), now)
            if differs:
                verdict, reason = "blocked", differs
            else:
                verdict, reason = run_tests(checkout, paths, empty_ok)
            if verdict == vr.TESTS_PASS:
                base = one_base(checkout, head)
                if base is None:
                    verdict, reason = "blocked", "the tests passed, but git gives no single merge-base"
            move_created(top, before, checkout, dest, folders_before)
        else:
            verdict, reason, base, paths = settle_skip(checkout, head)
    print(f"verdict: {verdict}" + (f" ({reason})" if reason else ""), flush=True)
    try:
        vr.write_record(ROOT, task_id, head, verdict, session, log_rel, base=base,
                        started_by=started_by, started_at=started_at)
    except Exception as exc:
        print(f"run record not written ({type(exc).__name__}: {exc})", flush=True)
    if minimal:
        write_verify_line(report_path, task_id,
                          vr.record_line(head, verdict, session, log_rel, reason, paths))
    else:
        write_row(report_path, task_id,
                  vr.row_cells(head, verdict, session, log_rel, reason, paths))
    skipped = {vr.SKIP_PASS: ", skip (no runtime surface)", vr.TESTS_PASS: ", tests run by hook"}.get(verdict, "")
    write_slot(report_path, task_id, minimal,
               f"auto verify: {vr.RESULT_CELL[verdict]}{skipped} (session {session}, commit {head}, "
               f"log {log_rel})")
    if verdict not in ("pass", vr.SKIP_PASS, vr.TESTS_PASS):
        return  # T189 D1: only a pass closes the task out; the row stays where it is
    if not marked:  # T203 D6: the Done move stays T189's scope — auto-mode tasks only
        print("close-out skipped: not an auto-mode task (no `Mode: auto` line) — nothing moved; "
              "the row stays in Ready for Review", flush=True)
        return
    try:
        ac.close_out(ROOT, task_id, report_path, head, session, minimal,
                     say=lambda line: print(line, flush=True), board_root=os.environ.get(BOARD_ENV))
    except Exception as exc:  # fail closed (no move), never a crash
        print(f"{ac.NOT_MOVED}close-out failed ({type(exc).__name__}: {exc})", flush=True)


def main():
    if len(sys.argv) in (8, 9, 11) and sys.argv[1] == "--run":
        run()
    elif len(sys.argv) == 3 and sys.argv[1] in COMMANDS:
        sys.exit(start_one(sys.argv[2], retry=sys.argv[1] == "--retry"))
    elif not os.environ.get(CHILD_ENV):
        stop_hook()
    sys.exit(0)


main()
