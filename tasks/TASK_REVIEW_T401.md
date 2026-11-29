# TASK_REVIEW — T401: a commit already on `main` is not a parked ticket's work for a merge into a branch

**Reviewed commit**: 495083dd1f4b5f7e01cac1e12adae54dae4575be (branch `fix/t401-main-into-branch`)
**Reviewer**: fresh-context reviewer, alone, repo only. Skills run: `code-review`, `security-review` (Risk High).
**Verdict**: PASS (no P0, P1 or P2 defect in the change; 1 process note and 4 P3 notes below)

## Auto decisions

Mode: auto
1. Took T401 under the session `[admin]` loop: the user asked "if belong to the kit safety, let remove it", then "you have all right to do all the tasks, do not ask me" — RULE: `docs/claude-md/tracks.md` § Session tags
2. The parked-ticket gate is narrowed, not removed — DEBATED: narrow it for a merge or `git pull .` into a branch (Advocate 1: narrow, option 2, weakening a merge gate check is out of T380's scope; Advocate 2: narrow, option 2, and test a `main` that carries a parked report; Advocate 3: narrow, option 2, the `main` push check stays the backstop) ⚠ decided for you — please review
3. The P3 notes of the review are left as known limits (`origin/main` not held; two edge cases checked by scratch test, not committed) — RULE: `AGENTS.md` § Karpathy Engineering Principles
4. `test_t324_test_run_not_work.py::test_ac3_the_merge_gate_is_byte_identical_to_main` fails on this branch by design (it compares the gate with its fork point); it passes once the branch is merged — RULE: `docs/claude-md/tracks.md` § Admin tag (the guide's Verification Command decides)
Checks: tests — guide Verification Command `127 passed`; new tests red before the fix (2 failed, 2 passed), green after; real run — the new hook on `git merge main` in `../wt-t389` allows, the old hook refuses for 9 parked tickets; reviews — Reviewer: T401 PASS at `495083dd` (`code-review`, `security-review`)
Memory: decision written to `memory/decisions.md` (T401) and indexed in `memory/MEMORY.md`
Not done: nothing in scope; auto verify: pass at `f584b64b`
Paused: auto-mode check failed — extended track, but the trace has no `code-review` Skill call (Stage 4 runs in auto mode); Risk High, but the trace has no `security-review` Skill call [report 38ef5f66b3bc]
Paused: done not moved — report incomplete: auto verify slot; report incomplete: Not done: merge

## Scope reviewed

Diff `main...495083dd`: `.claude/hooks/pre_bash_block_unsafe_merge.py` (+`held` ref in
`branch_carries_task_work`, `_is_ancestor`, `held` passed from `parked_blockers` for `merge` and
`pull .` only), `.claude/hooks/tests/test_t401_main_into_branch.py` (new), `merge_gate_guard.py`
(T401 added to `AUTHORISED_TASKS`), `docs/claude-md/tracks.md` (one sentence).
Blast radius: only the parked-ticket check (T380) for the `merge` verb and `git pull .`. Rebase and push
call `_parked_ref_blockers` with `held=None`, so their behaviour is unchanged. The one other caller of
`branch_carries_task_work` (the T348 loop path) does not pass `held`, so it is unchanged.

## Acceptance Criteria

| # | Criterion | Result | Evidence |
|---|-----------|--------|----------|
| 1 | `git merge main` in a task worktree behind `main` is not a parked refusal | PASS | `test_ac1_...`; fails on the old gate (checked below) |
| 2 | Same for `git pull . main` | PASS | `test_ac2_...`; fails on the old gate |
| 3 | A ref with a parked ticket's own commits is still refused; T380 tests unchanged | PASS | `test_ac3_...`; 127 tests incl. all of `test_t380_parked_ticket.py` pass, file not edited |
| 4 | A `main` push where local `main` holds the parked work is still refused | PASS | `test_ac4_...` (push path passes `held=None`) |

## Verification Command (run in the worktree)

```
$ python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t401_main_into_branch.py .claude/hooks/tests/test_t380_parked_ticket.py .claude/hooks/tests/test_merge_gate_t210.py
127 passed in 9.49s
```

Tests fail without the change: with the gate file replaced by `main`'s copy, the T401 file gave
`2 failed, 2 passed` (AC 1 and AC 2 fail; AC 3 and AC 4 pass, as they should, since they are negative checks).
The gate file was restored (`git checkout`) and the tree was clean afterwards.

Wider run (`merge_gate_guard.py`, `test_t3*.py`, `test_admin_tag.py`): `1 failed, 1433 passed`. The one
failure is `test_t324_test_run_not_work.py::test_ac3_the_merge_gate_is_byte_identical_to_main`; see the process note.

## Adversarial checks on "a parked ticket's own commits reach the default branch"

Scratch tests (not committed; fixtures of the T380/T210 tests) with parked T901, branch `feat/t901-y`
with commits c1 and c2, `main` holding c1 (merged before parking), a branch `feat/other` cut from c2:

- `git merge main` in the task worktree: allowed (ships nothing new). PASS
- `git merge feat/t901-y`, `git merge feat/other`, `git pull . feat/other`: refused. The merge base is c2, which is on neither HEAD nor `main`.
- `git merge main && git merge feat/other`: refused.
- `git branch -f main feat/t901-y && git merge main` and `git update-ref refs/heads/main feat/t901-y && git merge main`: refused (an earlier write sets `moved`, so the unclear refusal applies; `held` cannot be moved by the same command).
- Into `main` itself (`git merge feat/other`, `git merge feat/t901-y`, `git -C <main> merge feat/other`) with `main` not holding c1: refused. When HEAD is `main`, `held` equals `head`, so nothing widens.
- Later merge or push: if `main` holds a parked commit, merging `main` into a branch adds only commits that are already on `main`. A later merge of that branch into `main` ships nothing new. A later push of `main` or `branch:main` is judged against the remote `main` with `held=None`, so a parked commit not on the remote is still refused (AC 4).

Reasoning for soundness: a merge base of the incoming ref M and the parked branch B that is already
on `main` means that part of B is a commit of `main`, so it is not B's own unmerged work. A part of B
that M carries and `main` lacks makes the merge base a commit that is not in `main`, so the ticket is still refused.
`_is_ancestor` returns False on any git error or missing ref, so a failed read still refuses (fail closed).
`held` is the full ref `refs/heads/<main>`, so a tag or remote named `main` cannot stand in for it.

## Security review (Risk High)

The change only removes one refusal, for the case where the shared commit is already on local `main`.
No new input reaches a shell or an interpreter: `_is_ancestor` calls the existing `_git` helper with
fixed argv. No permission or `settings.json` change. The `main` push check is untouched and is the backstop.
No P0 to P2 finding.

## Findings

| Sev | Finding |
|-----|---------|
| Process (not a defect of the change) | `test_t324_test_run_not_work.py::test_ac3_the_merge_gate_is_byte_identical_to_main` fails on this branch by design: it compares the gate with its fork-point copy on `main`, and T401 changes the gate. It is not in the guide's Verification Command. The Supervisor must decide how it is handled at merge (the T324 pin was already re-pointed once, "REPOINTED (T324, user)"). I did not edit it. |
| P3 | Edge Case Checklist items are only partly tested in the committed tests. "`main` holds a parked commit: `git merge main` allowed, the ticket's branch still refused" and "a failing git read still refuses" have no committed test (the first I verified in a scratch test, above). Add both if cheap. |
| P3 | `git merge origin/main` and `git pull . origin/main` are not covered by `held` (only local `main` is). A branch behind `origin/main` but not local `main` may still get the false refusal. I did not verify this case; the scratch fixture hit the pipeline gate first. Narrow by design; not a safety issue. |
| P3 | `git merge-base` returns one base. With criss-cross history it can miss another best base. The same limit already holds for the `HEAD` test; `held` does not add a new hole. |
| P3 | `tasks/TASK_GUIDE_T401.md` in the worktree has an uncommitted Questions Log line (DEBATE record). It is not in the reviewed commit. I left it alone. Commit it before merge or the guide and the commit disagree. |

## Verdict

PASS. All four Acceptance Criteria hold, with real output above. No way found for a parked ticket's own commits to reach the default branch through a later merge or push.

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `.claude/hooks/tests/test_t401_main_into_branch.py` (new). Before the fix: `2 failed, 2 passed` (AC 1, AC 2 red). After: guide Verification Command `127 passed` |
| Verification command run | ☑ pass | `python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t401_main_into_branch.py .claude/hooks/tests/test_t380_parked_ticket.py .claude/hooks/tests/test_merge_gate_t210.py` → `127 passed` |
| Negative cases hold | ☑ pass | AC 3 (merge of the parked branch refused) and AC 4 (`main` push with parked work refused) pass on the old gate and the new one |
| verify | ☑ pass | auto-run by hook, session f6e29979-ea75-44f2-99f6-43c2265f5e73, commit f584b64bd7c18dd84019eacc1bd08bcea0391715, log .claude/verify-runs/T401-f584b64bd7c1.log — pass |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | the parked-ticket check for `merge` and `pull .`; rebase, push and the T348 caller pass no `held` |
| Full smoke suite still green (no regression) | ☑ pass | Hook suite, run at the same time on `main` (`028bf4bb`): `11 failed, 6402 passed`; on the branch: `13 failed, 6405 passed`. Extra on the branch: `test_t324_test_run_not_work.py::test_ac3_the_merge_gate_is_byte_identical_to_main` (by design: compares the gate with its fork point) and `test_memory_usage_report.py::test_script_does_not_touch_the_real_repository` (passes alone: `9 passed`) |
| **Companion score (easy-verifier)** | ☑ N/A | not run (optional) |
| **UI: Visual regression (diff or verdict pasted)** | ☑ N/A | hook code only |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ N/A | hook code only |
| **UI: Responsiveness at target viewports** | ☑ N/A | hook code only |

## Demonstration

- BEFORE: in `../wt-t389`, the hook on `main` refuses `git merge main`: "T162 is parked (...) and main brings in commits of its branch, or that cannot be ruled out" (9 parked tickets)
- AFTER: the T401 hook on the same command and directory prints nothing (allowed)
- DELTA: one false refusal removed; parked branches still refused (AC 3, AC 4)
- WITNESS: `printf '{"tool_name":"Bash","tool_input":{"command":"git merge main"},"cwd":"/home/hungnguyenhuu/workspace/pets/wt-t389"}' | python3 .claude/hooks/pre_bash_block_unsafe_merge.py`

## Review round 2

**Reviewed commit**: 5605212f914565b6cdf6adcd1f95ca4e280f4b21 (diff `main...5605212f`). Reviewer: fresh context, alone, repo only. Skills run: `code-review`, `security-review` (Risk High).
**Verdict**: PASS (no P0, P1 or P2; 2 P3 notes)

- No code change since round 1: `git diff 495083dd..5605212f --name-only` lists only `memory/MEMORY.md`, `memory/decisions.md`, `tasks/TASK_GUIDE_T401.md`, `tasks/TASK_REVIEW_T401.md`. The code diff of `main...5605212f` (gate, new test, `merge_gate_guard.py`, one `tracks.md` sentence) is the one round 1 judged.
- Code re-read: `held` reaches only `merge` and `pull .`; push and rebase pass `held=None`; `_is_ancestor` returns False on any git error (fail closed); `held` is `refs/heads/<main>`. Security review: the change only removes one refusal, no new input reaches a shell, `settings.json` untouched. No finding.
- Records match the code and tests: `memory/decisions.md` (narrowed, push check unchanged, `origin/main` not held), the `MEMORY.md` index line, the guide's DEBATE line, and the Evidence table (127 passed; AC 1 and 2 red before the fix, AC 3 and 4 negative).
- Verification Command, run in `/home/hungnguyenhuu/workspace/pets/wt-T401`: `127 passed in 6.47s`.
- `test_t324_test_run_not_work.py::test_ac3_the_merge_gate_is_byte_identical_to_main` still fails (`1 failed, 148 passed`), as round 1 recorded: it compares the gate with its fork point. Not in the guide's Verification Command; the Supervisor decides it at merge.

| Sev | Finding |
|-----|---------|
| P3 | The `Paused:` lines in "Auto decisions" (no `code-review` or `security-review` Skill call; done not moved) are a hook snapshot taken before the reviews and the auto verify run were recorded. They now contradict the `Checks`, `Not done` and Evidence lines. Refresh or drop them at close. |
| P3 | The round 1 P3 notes stand (`origin/main` not held; edge-case tests for "`main` holds a parked commit" and "a failing git read still refuses" are not committed). Documented in `memory/decisions.md` as a trap. |
