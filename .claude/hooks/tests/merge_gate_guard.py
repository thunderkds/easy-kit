"""Who may change the merge gate — the shared tripwire behind two suites (T188 P2).

`.claude/hooks/pre_bash_block_unsafe_merge.py` is the Stage 5 gate: it decides whether a push or a
merge may proceed. A change to it is the cheapest way to make every other gate stop gating, so two
suites assert that it was only ever changed by a task that was authorised to change it:

  * `.claude/hooks/tests/test_stop_auto_mode_check.py::test_merge_gate_is_untouched`
  * `tests/test_auto_mode.py::test_ac4_merge_gate_file_is_unchanged`

Each suite pins its own `BASE_REF` (the gate as that task's branch found it) and both call this one
helper, so the rule has a single definition.

**An allowlist, not one task.** This check used to read `all("T182" in s for s in subjects)`: one ID,
matched as a bare substring of the commit subject. T188 then had to change the gate for a documented
reason — T182's D5 run-record rule now also resolves a minimal-track `verify:` line from a Decision
record — and its subject names both T188 and T182, so the substring check passed. It would equally
have passed for any future commit that merely *mentions* T182 while changing the gate, which is the
one thing this check exists to catch. The authorised tasks are named explicitly instead, and matched
whole (`\\bT182\\b`), so "mentions an authorised ID" and "is an authorised task" stop being the same
test.

**Adding a task is the record.** A task that must touch the gate adds its ID to `AUTHORISED_TASKS`
with the Supervisor's sign-off, and says in its TASK_GUIDE which rule it owns there. That edit is
the audit trail; a green test is deliberately not the easy path.

**Fails closed.** A `git log` that does not succeed, and any uncommitted change to the gate, are both
reported as problems — the check never passes because it could not look.
"""
import re
import subprocess

GATE_REL = ".claude/hooks/pre_bash_block_unsafe_merge.py"

# Task IDs authorised to change the merge gate, oldest first, each with the rule it owns there:
#   T182 — D5: an `auto-run by hook` `verify` Evidence row counts only with the hook's run record,
#          for that task and the head commit, saying pass.
#   T188 — D5 on the second track: the same rule for a minimal-track `verify:` line in a Decision
#          record (`tasks/MINIMAL_LOG.md`), and nothing weaker — a hand-typed line counts for
#          nothing there (`tasks/TASK_GUIDE_T188.md` D5, AC 5).
#   T190 — FR-004: a checked `☑ fail` in the Companion score row or a UI design row blocks the
#          push. Fail-open on every absence (FR-006), so a machine with neither companion tool
#          behaves as before (`tasks/TASK_GUIDE_T190.md`, AC 2-7). Authorised by the user,
#          2026-10-28.
#   T197 — D1-D4: a `git push` of one task's branch is judged by that task alone; every
#          unresolved push, and every merge, still checks the whole board
#          (`tasks/TASK_GUIDE_T197.md`). Authorised by the user, 2026-10-28.
#   T196 — the attribution remedy text names the per-session state file; no gate logic change
#          (`ATTRIBUTION_REMEDY` only, `tasks/TASK_GUIDE_T196.md` D6). Authorised by the user,
#          2026-10-29.
#   T210 — D1-D4: `git pull` is gated as a merge; `git merge-base` is not; a `timeout <N>`
#          test run counts; for a merge or narrowed push of a task branch the `verify` row counts
#          only when committed on that branch (`tasks/TASK_GUIDE_T210.md`). Authorised by the
#          user, 2026-10-29.
#   T211 — D1-D4: git's global options (`-C`, `-c`, `--git-dir`, any other) do not hide a push,
#          merge, pull or rebase; a merge resolves its branches whatever its options, an octopus
#          merge needs each task's row committed on its branch; `-c alias.<x>=…` is gated as a
#          merge (`tasks/TASK_GUIDE_T211.md`). Authorised by the user, 2026-10-29.
#   T232 — D1, D2, D4: the project root comes from `lib/project_root.py`; from a plugin the gate
#          stands down in a non-kit project; input it cannot read is a block, never a pass
#          (`tasks/TASK_GUIDE_T232.md`). User-approved task text, 2026-11-02.
#   T250 — G1, G2: a minimal-track `/verify by the user` line counts only with the user's own
#          `/verify <ID>` entry in that session's transcript and the same code as the head; an In
#          Progress task blocks a merge only when this session worked on it, the merge brings in its
#          branch, or that cannot be told (`tasks/TASK_GUIDE_T250.md`). User-approved, 2026-11-04.
#   T284 — while the latest user request carries `[auto]` or `[admin]`, a merge, push or pull is
#          blocked; `[admin]` allows one merge or plain push of the request's own task branch, only
#          with the hook's `auto-run by hook` verify result and its run record committed on that
#          branch (`tasks/TASK_GUIDE_T284.md`). User request and scope answers, 2026-11-08.
#   T289 — a run record that says `skip-pass` (a SKIP answer on a branch whose every changed path is
#          docs-only) counts as a pass only when the gate itself repeats the path check between the
#          record's `base` and `commit` (`record_confirms_pass`); the model's text is never read
#          (`tasks/TASK_GUIDE_T289.md`, AC 1-6). User request, 2026-11-08; the Supervisor signs this
#          line off at Stage 4.
#   T291 — `TEST_INVOCATION_PATTERN` counts `python3 [-B -u -O -s -E -I] -m pytest|unittest` as a
#          test run; no other command starts to count (`tasks/TASK_GUIDE_T291.md`, AC 1-3). User
#          request, 2026-11-08; the Supervisor signs this line off at Stage 4.
#   T296 — in auto mode a git word or git verb that is not a plain literal word (and `send-pack`) is
#          a block; the value of a `git merge` option is never the branch; a branch push goes only to
#          the repository's own remote; `invokes_test_runner` reads backslashes as the shell does
#          (`tasks/TASK_GUIDE_T296.md`, AC 1-3, 5-7). User request, 2026-11-08; the Supervisor signs
#          this line off at Stage 4.
#   T295 — the `[admin]` repo rule is an allowlist: config keys, executable hook files, attributes
#          lines with `merge=`/`filter=`/`diff=`, and no chained git command (`tasks/TASK_GUIDE_T295.md`,
#          AC 1-6). User request, 2026-11-08; the Supervisor signs this line off (spawn prompt of T295).
#   T308 — the T250 G1 user `/verify` line also counts as an extended-track Evidence `verify` row
#          (`☑ pass`, Notes exactly the `USER_LINE` shape), with the same proof; `user_line_confirmed`
#          reads the file the row came from (`tasks/TASK_GUIDE_T308.md`, AC 1-4). User request,
#          2026-11-11 ("yes, do both"); the Supervisor signs this line off (spawn prompt of T308).
#   T309 — on the ordinary gate, as with `[admin]`, a `verify` Evidence row with no `auto-run by
#          hook` tag counts for nothing, even with "pass" in Notes; only the hook's row with its run
#          record, or the T308 user `/verify` row with its proof (`tasks/TASK_GUIDE_T309.md`, AC 1-5).
#          User, 2026-11-11 ("register it"); the Supervisor signs this line off (guide of T309).
#   T317 — a session tag (`[admin]`, `[ticket]`, `auto_mode.session_tag`) holds for the session:
#          `[admin]` keeps every `[admin]` rule; `[ticket]` allows only a plain push of its task branch
#          to `origin` after a passed auto verify; both may bind the task by the loop (G1)
#          (`tasks/TASK_GUIDE_T317.md`, AC 2). User sign-off, 2026-11-15 ("yes [admin]").
#   T323 — a short yes, answering the Supervisor's immediately preceding visible question naming
#          exactly one task, binds that task for `[admin]` (never `[ticket]`)
#          (`tasks/TASK_GUIDE_T323.md`, AC 1-9). Supervisor sign-off under session `[admin]`,
#          2026-11-16 (user: "[admin] let completes all tasks").
#   T326 — `_main_push_refusal` decides the `[admin]` push of `main` on git older than 2.38 (no
#          `merge-tree --write-tree`) as on new git, by a read-only three-way `read-tree` in a temporary
#          index; any doubt refuses (`tasks/TASK_GUIDE_T326.md`, AC 1-5). Supervisor sign-off under
#          session `[admin]`, 2026-11-18.
#   T341 — the merge (and the narrowed push) of an extended-track task branch is refused until a
#          hook-written trace record proves a fresh `Reviewer: <ID>` spawn ran on the code being
#          merged (`trace_shows_review`: exact description, fixed prompt prefix, `Commit:` an ancestor
#          of the tip with only review, board, log or memory files after it, chain hash and anchor
#          intact); checked per merged target, no date cutoff (`tasks/TASK_GUIDE_T341.md`, AC 4-6, 9;
#          DDR-0011). Supervisor sign-off under session `[admin]`, 2026-11-20.
#   T320 — `gh pr merge` and `gh api` calls to a merge endpoint are merges for the gate and the user's in
#          auto mode: `GH_MERGE_PATTERNS` and `gh_merge_hit` (`tasks/TASK_GUIDE_T320.md`, AC 1-5). Supervisor
#          sign-off: the user's "yes, let go" to starting T320, 2026-11-24.
#   T354 — the session loop also binds its task when the hook's close-out moved the row to Done:
#          `_closed_out_since` (the task's one Done row ends with the close-out note, whose commit has
#          this run's own pass record from that session, after the own `--start`, held by the branch;
#          `tasks/TASK_GUIDE_T354.md`, AC 1-5). Supervisor sign-off under session `[admin]`: the user's
#          "yes, let fix this", 2026-11-25.
#   T321 — the `[admin]`/`[ticket]` push remote is the setting `EASY_KIT_ADMIN_REMOTE`
#          (`.claude/settings.json` `"env"`, default `origin`; a bad value refuses every push;
#          `tasks/TASK_GUIDE_T321.md`, AC 1-6). Supervisor sign-off under session `[admin]`: the
#          user's "T321 [admin]" (2026-11-25).
#   T372 — the session loop binds on the run record's own start stamp (`_stamped_start_since`:
#          `started_by` = this session, `started_at` at or after the tag's onset, a commit the
#          branch holds), beside the transcript's `--start`; its window starts at the tag's onset
#          (`auto_mode.session_onset`: a repeated same tag keeps it) (`tasks/TASK_GUIDE_T372.md`,
#          AC 1-3). Authorised by the user, 2026-11-25 (gate sign-off question under session
#          `[admin]`).
#   T348 — port of local T327: the `[admin]` loop binds its task while the session holds up to 3
#          tasks In Progress or Ready for Review (`LOOP_CAP`, `_session_holds` returns the held set,
#          counted over the T372 onset window), and the other held tasks do not block a loop-bound
#          merge or push unless it brings in their commits (`LOOP_BOUND`, `branch_carries_task_work`
#          `refs`/`head`) (`tasks/TASK_GUIDE_T348.md`, AC 1-4). Supervisor sign-off under session
#          `[admin]`, 2026-11-26 (the user's "continue the next tasks [admin]"); the T348 board row,
#          registered on "yes, register T347–T349" (2026-11-24), names this file as the port's
#          conflict, and the T327 design was settled by the user on 2026-11-16.
#   T370 — the default branch is the setting `EASY_KIT_DEFAULT_BRANCH` (`.claude/settings.json`
#          `"env"`, default `main`; `_main_branch`, `_default_branch_refusal`): the branch pushed
#          after the merge, the remote ref `_remote_main` reads, and the review span base; a bad
#          value refuses every `[admin]`/`[ticket]` merge and push (`tasks/TASK_GUIDE_T370.md`,
#          AC 1-4). Authorised by the user, 2026-11-25 (gate sign-off question under session
#          `[admin]`).
#   T365 — the T321 refusal texts: a set remote that does not exist is named
#          (`_missing_remote_refusal`), and no refusal prints `None` under a bad setting
#          (`_admin_remote_text`, `_main_push_refusal`); texts only, no allow or refusal changes
#          (`tasks/TASK_GUIDE_T365.md`, AC 1-4). Authorised by the user, 2026-11-25 (gate sign-off
#          question under session `[admin]`).
#   T346 — `_gh_merge_hit` strips heredoc bodies before it unquotes words, so a heredoc body that only
#          names a `gh` merge command is data and not a hit; a real merge stays a hit
#          (`tasks/TASK_GUIDE_T346.md`, AC 1-4). Authorised by the user, 2026-11-25 (gate sign-off
#          question under session `[admin]`).
#   T380 — a parked ticket does not ship: `parked_blockers` refuses any merge or default-branch push
#          that brings in a parked ticket's work, with a tag or without; an `[admin]` loop does not
#          count a parked In Progress ticket toward its cap (`_parked_in_progress`) and its row does
#          not block the allowed command (`PARKED_FREE`) (`tasks/TASK_GUIDE_T380.md`, AC 3, 5, 6).
#          Supervisor sign-off under session `[admin]`, 2026-11-27 (the user's "continue" on T380).
#   T379 — `python3 [path/]scripts/agent_ws.py run --` is a benign wrapper, so the command behind
#          it counts as a test run, or is read as a GitHub merge, as if bare
#          (`tasks/TASK_GUIDE_T379.md`, AC 9). Supervisor sign-off under `[admin]`, 2026-11-27, after
#          a 3-Advocate Debate.
#   T205 — a working-tree verify pass counts only for the task's own code: `has_filled_verify_row`
#          binds it to the task's branches (`_task_code_doubt`), so it only adds a refusal
#          (`tasks/TASK_GUIDE_T205.md`, AC 1-3). Supervisor sign-off under session `[admin]`,
#          2026-11-27 (the user's "let continuous to finish all tasks [admin]").
#   T325 — the answered-question binding (T323) also needs the question's last clause to name the
#          task and hold the verb `merge` or `push` (`MERGE_ASK`, `_answered_task`); it only adds a
#          refusal (`tasks/TASK_GUIDE_T325.md`, AC 1-5). Supervisor sign-off under session `[admin]`,
#          2026-11-29, after a 3-Advocate Debate.
#   T401 — the parked-ticket check (T380) judges a merge or `git pull .` into a branch against the
#          default branch too (`branch_carries_task_work` `held`): a commit already on `main` is not
#          a parked ticket's own work. It removes one false refusal; the push check is unchanged
#          (`tasks/TASK_GUIDE_T401.md`, AC 1-4). Requested by the user, 2026-11-29: "if belong to
#          the kit safety, let remove it" (narrowed by the Supervisor to this one refusal).
#   T404 — the guard (hook) fixes folded from T402, T403, T390, T382, T237, T162 and T381
#          (`tasks/TASK_GUIDE_T404.md`). Owner sign-off, 2026-11-30.
#   T400 — a ticked `☑ fail` Companion score row refuses a merge or push in any board column, read
#          on the sent ref, in the main checkout and in the task's own worktree
#          (`failed_score_blockers`; `tasks/TASK_GUIDE_T400.md` § "The rule", AC 1-6). Requested
#          by the user, 2026-12-02: "Work only ticket T400". The owner's answers, 2026-12-03,
#          passed on by the brain chat: "approve" (the branch at 2f8e6124), "yes, let T400 fix the
#          gaps" (after the failed verify run) and "T400: 1" (build this simpler rule). The
#          sign-off on the final commit is not part of these.
#   T410 — a test run or a reviewer record counts in the main checkout's trace or in the task's own
#          worktree's (`trace_dirs`), each with its own anchors; the run record is always the main
#          checkout's; the committed row that the close-out moved keeps the pass (`same_code`)
#          (`tasks/TASK_GUIDE_T410.md`, AC 4-8, answers T1-T3). The owner, 2026-12-03: "yes all" to the
#          three trust questions. The sign-off on the final commit is not part of it.
#   T408 — a missing `PROJECT_KANBAN.md` blocks a push or merge in every board mode but `local`:
#          an unreadable `.claude/board.json` (mode `unusable`) blocks too, with a reason that
#          names it (`tasks/TASK_GUIDE_T408.md`, D1 = A, AC 1-6). Owner sign-off, 2026-12-10 (Q75).
#   T389 — rule A: for a Ready for Review task whose pass counted, a ref that `git merge` or
#          `git pull .` brings in, a source of a default-branch push, and a side merged on its
#          first-parent line, is refused when it carries the task's commits and is no waiting
#          task's verified code (`merged_ref_blockers`; `tasks/TASK_GUIDE_T389.md`, AC 1-7). It only
#          adds refusals. The owner, 2026-11-30: "T389: rule A, resume it"; 2026-12-10: "The owner
#          allows the edit of .claude/hooks/pre_bash_block_unsafe_merge.py for rule A (cf712e78)."
#   T414 — message text only: the reviewer-spawn hint names `subagent_type: "reviewer"` (was `qa-expert`),
#          because T414 (owner, upgrade 1) replaced the four role guides with implementer and reviewer.
#          No check changes.
#   T422 — gate scope (T415 slice 1): under every `[admin]` binding another ticket's row blocks only
#          when the command may bring in its commits (`branch_carries_task_work`); the update merge
#          (`update_merge_task`: `git merge <default branch>` into the session's own ticket branch)
#          needs no pass and no row blocks it; a merged task branch with a leftover conflict marker is
#          refused (`conflict_marker_blockers`) (`tasks/TASK_GUIDE_T422.md`). The owner, 2026-12-12:
#          T415 items 3 and 5; 2026-12-14: "Sub-tickets T422-T425", "Default branch only", and the
#          hook leave extended to T422-T425.
#   T421 — rule A for an unread command (`_unread_write_blockers`): when a task waits with a pass and
#          `_git_actions` cannot read the command (a non-git segment such as `&& echo done`), a
#          `git pull` and a `git push` whose words write the default branch are refused, naming the
#          remedy (run the git command on its own); a tag push, a branch delete and a push of another
#          branch are judged as before. Only adds refusals. The owner, 2026-12-16: "yes" to leave for
#          this hook file.
AUTHORISED_TASKS = ("T182", "T188", "T190", "T197", "T196", "T210", "T211", "T232", "T250", "T284",
                    "T289", "T291", "T296", "T295", "T308", "T309", "T317", "T323", "T326", "T341",
                    "T320", "T354", "T321", "T372", "T370", "T365", "T346", "T348", "T380", "T379",
                    "T205", "T325", "T401", "T404", "T400", "T410", "T408", "T389", "T414",
                    "T422", "T421")


def _git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)


def unauthorised_gate_commits(root, base_ref, gate=GATE_REL, authorised=AUTHORISED_TASKS):
    """Every reason the merge gate is not as its authorised owners left it, or `[]`.

    A problem is: a commit since `base_ref` that changes `gate` whose subject names none of
    `authorised`; an uncommitted change to `gate`; or a `git log` that failed.
    """
    log = _git(root, "log", "--no-merges", "--format=%s", f"{base_ref}..HEAD", "--", str(gate))
    if log.returncode != 0:
        return [f"git log failed for {gate} ({log.stderr.strip()}) — cannot confirm who changed it"]
    names = re.compile(r"\b(?:%s)\b" % "|".join(re.escape(t) for t in authorised))
    problems = [f"commit names no task authorised to change {gate} "
                f"({', '.join(authorised)}): {subject!r}"
                for subject in log.stdout.splitlines() if not names.search(subject)]
    if _git(root, "diff", "--quiet", "HEAD", "--", str(gate)).returncode != 0:
        problems.append(f"{gate} has uncommitted changes — commit them under an authorised task "
                        "so the subject is on the record")
    return problems
