# TASK_REVIEW — T205: A verify pass counts only for the task's own code

**Status: in progress. This is not a final report.**

## Auto decisions

Mode: auto
1. A working-tree pass counts only for the task's own code, bound by the task's local branches and the board row's branch (as already coded at `1ce91532`) — DEBATED: (a) task branches and row branch (Advocate 1: (a), older ancestors only when the row names a branch; Advocate 2: (a), the rule as coded; Advocate 3: (a), no unverified branch covered by a newer one) ⚠ decided for you — please review
2. T205 ships the branch comparison as built: no new field in the run record (the board title asks for one), and the merged-ref check is follow-up T389 — DEBATED: ship as built (Advocate 1: ship as built, the field adds no protection, T389 stays P1; Advocate 2: ship as built, the board close-out must not claim the field; Advocate 3: ship as built, record the limits) ⚠ decided for you — please review
3. T205 resumed by session `13cedc16` — RULE: `docs/claude-md/tracks.md` § Stops that stay
Resumed: 2026-11-28 — the user answered "just continous the work [admin]" to the request to rebuild this branch; read as a yes. Rebuilt on `main` `7aac19b4` as `fix/t205-verify-row-branch-v2`; the old branch `fix/t205-verify-row-branch` is kept at `ae0535a1`. The one conflict (`merge_gate_guard.py`) keeps both the T379 and the T205 entry
4. No change log line in this branch: the board title says the run record carries the branch, and no record field was built (decision 2) — RULE: `tests/test_site_changelog.py:27` "may be listed (any board task may) but need not be"
Checks: reviews — `Reviewer: T205` round 1 FAIL at `2e3cc028` and round 2 FAIL at `733abe6e`, each a rule with no test, both fixed; round 3 PASS at `7bdbec7f` (see Reviewer findings); `code-review` (no P0 or P1; P2: a kept old branch of a rebuilt task that diverged refuses the working-tree read, as criterion 2 says); `security-review` (no finding at confidence 8 or more; two 6/10 leads, neither allows what `main` refuses: `same_code` runs `git diff --name-only` with rename detection on, and a board row that names the default branch relaxes the other task branches) (auto-checked, not /verify)
Memory: pending until the merge (the rebuild and old-branch note)
Not done: merge (admin: after the auto verify pass); auto verify: ☑ pass (session e6aaa9da-8f97-47ad-949f-2b4db3b523e1, commit 201b529cea8b5cdea50ed738ca8f7fd43590b0a7, log .claude/verify-runs/T205-201b529cea8b.log); the debate log page (`thinking-report`) was not written
Resolved 2026-11-28: the stop check asked for a 3-Advocate Debate on the two flagged choices; it ran and is decision 2.
Closed: row moved to Done 2026-11-28 — auto verify pass (session e6aaa9da-8f97-47ad-949f-2b4db3b523e1, commit 201b529cea8b5cdea50ed738ca8f7fd43590b0a7); Gates 5 and 6 checked

## So far

- The gap reproduced on `main` at `a03dcb34` in scratch repos.
- `.claude/hooks/tests/test_t205_verify_row_branch.py` against unchanged code: `7 failed, 8 passed` (the 7 failures are the gap).
- The gate change and its tests are committed (`1ce91532`); one test fixture update is committed with this report.

---

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass / ☐ fail | `.claude/hooks/tests/test_t205_verify_row_branch.py` at `66fc7094`: "35 passed" |
| Verification command run | ☑ pass / ☐ fail | `python3 -m pytest -q .claude/hooks/tests/test_t205_verify_row_branch.py .claude/hooks/tests/test_merge_gate_t210.py` at `66fc7094`: "83 passed" |
| Negative cases hold | ☑ pass / ☐ fail | In a scratch clone of `66fc7094`, one rule removed at a time (`git diff --stat`: 1 file changed): user row unbound, user minimal line unbound, row branch not added, gone row branch, other branch need not be older, replace refs honoured, git error ignored, git error counts as older, `except` returns None, refusal not recorded — each gave at least 1 failure ("1 failed, 34 passed"; "3 failed, 32 passed" for the older-branch rule). Red run of the first tests against the unchanged gate (`e286bc8b`): "7 failed, 8 passed" |
| verify | ☑ pass | auto-run by hook, session e6aaa9da-8f97-47ad-949f-2b4db3b523e1, commit 201b529cea8b5cdea50ed738ca8f7fd43590b0a7, log .claude/verify-runs/T205-201b529cea8b.log — pass |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass / ☐ fail | The gate hook, its two callers of `has_filled_verify_row`, the gate test files and the one doc paragraph; `lane: C2, 6 files, 323 lines, FITS` |
| Full smoke suite still green (no regression) | ☐ pass / ☐ fail | Not ticked: the hook suite already fails on `main`. At `22168fea`: `main` "6 failed, 6221 passed", branch "7 failed, 6251 passed"; the one extra failure is `test_ac3_the_merge_gate_is_byte_identical_to_main`, which fails for any gate change until merged. Later commits add only tests of this task |
| **Companion score (easy-verifier)** | ☐ pass / ☐ fail / ☑ N/A | Neither companion tool was run |
| **UI: Visual regression (diff or verdict pasted)** | ☐ pass / ☐ fail / ☑ N/A | No UI change: a hook, its tests and one doc paragraph |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☐ pass / ☐ fail / ☑ N/A | No UI change: a hook, its tests and one doc paragraph |
| **UI: Responsiveness at target viewports** | ☐ pass / ☐ fail / ☑ N/A | No UI change: a hook, its tests and one doc paragraph |

---

## Demonstration

**BEFORE** (`python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t205_verify_row_branch.py`, 2026-11-27T15:30:16Z, before the gate change):

```
FAILED .claude/hooks/tests/test_t205_verify_row_branch.py::test_ac1_a_pass_from_an_unrelated_worktree_clears_nothing[other-name]
FAILED .claude/hooks/tests/test_t205_verify_row_branch.py::test_ac1_a_pass_from_an_unrelated_worktree_clears_nothing[hash]
FAILED .claude/hooks/tests/test_t205_verify_row_branch.py::test_ac1_a_pass_from_an_unrelated_worktree_clears_nothing[dot-pull]
FAILED .claude/hooks/tests/test_t205_verify_row_branch.py::test_ac1_a_pass_from_an_unrelated_worktree_clears_nothing[push-after-merge]
FAILED .claude/hooks/tests/test_t205_verify_row_branch.py::test_ac3_one_code_commit_past_the_pass_is_refused_and_named[other-name]
FAILED .claude/hooks/tests/test_t205_verify_row_branch.py::test_ac3_one_code_commit_past_the_pass_is_refused_and_named[hash]
FAILED .claude/hooks/tests/test_t205_verify_row_branch.py::test_ac3_one_code_commit_past_the_pass_is_refused_and_named[dot-pull]
7 failed, 8 passed in 0.74s
```

**AFTER** (same command, 2026-11-28T08:43:42Z, `0c20226a`):

```
24 passed in 1.78s
```

**DELTA**: A verify pass from an unrelated worktree no longer lets an unverified task branch merge or push.

**WITNESS**: BEFORE from the Supervisor transcript of session `eb3861dc`; AFTER run by the Supervisor of session `13cedc16`.

---

## Known limits

- Newly refused, as criterion 2 and decision 1 require (a narrower reading of criterion 5 would allow the first): a row that names no branch while an older task branch contained in the verified commit remains; the push of `main` after a rebuilt task is merged while its diverged old branch is kept; a newer branch that also names the task. Each refusal names the branch: rename or delete it, or name the task branch on the board row.
- The gate does not compare the merged ref with the verified commit (T389).
- Also newly refused: a task whose branch does not name its ID, whose row has no `Started …` branch note, with the pass in that branch's worktree ("no branch of the task is known"). Name the branch on the row.
- When a branch doubts the pass and the row is also uncommitted, the refusal shows the branch only; the commit step shows after that is fixed.
- Older helper, not changed here: `same_code` runs `git diff --name-only` with rename detection on, so a task branch that renames a code file onto its review report counts as the verified code. `main` has no branch check, so nothing is newly allowed (follow-up: add `--no-renames`).
- No behaviour test fails when the run-record check on a minimal-track line is removed (an older condition on a line this change rewrote), or when the `report_rel` argument is dropped (review round 3, notes 1 and 2).

## Reviewer findings

### Round 1

Reviewer: independent qa-expert spawn, 2026-11-28, commit `2e3cc028688feb256ef07fdc3298d9d10ec42cde`.

**Verdict: FAIL.** No way found in which the branch refuses less than `main`.

| # | Finding | Result |
|---|---------|--------|
| P1 | No test failed when the user-line binding, the row-branch rule or the gone-row-branch rule was removed | fixed in `22168fea`: six new tests, each mutation caught |
| P2 | An uncommitted-row refusal for a branch said only "no evidence row" | fixed in `22168fea`: it names the branch and the commit |
| P2 | Some shapes are newly refused | recorded under Known limits |
| P3 | Stale docstring and comment | fixed in `22168fea` |
| P3 | The negative-cases row showed only the red run | row rewritten |

### Round 2

Reviewer: independent qa-expert spawn, 2026-11-28, commit `733abe6e41cea69f8e0a5f75aae8c61044d95ce6`.

**Verdict: FAIL.** The gate behaved as intended in every probe; no way found in which the branch allows what `main` refuses.

| # | Finding | Result |
|---|---------|--------|
| P1 | No test failed when "another task branch may only be older" was removed | fixed in `508c12e1`: two tests, 3 failures under that mutation |
| P3 | No test for replace refs off | fixed in `508c12e1` |
| P3 | A newly refused shape missing from Known limits | added |
| P3 | The uncommitted-row refusal drops the commit step | recorded under Known limits |

Own check after round 2: the git-error paths had no test either; added in `66fc7094`.

### Round 3

Reviewer: independent qa-expert spawn, 2026-11-28, commit `7bdbec7ff10df32cf72fc656eccc2e94890bdb5c`.

**Verdict: PASS** (no P0 or P1). All six criteria pass. 47 hook test files that name the gate: "2 failed, 4860 passed, 5 skipped" (the allowlist pin that fails on `main`, and the unchanged-gate test). 50 single-condition mutations: 37 caught, 13 survived, none lets unverified code through under this change. The two P2 notes are under Known limits.

