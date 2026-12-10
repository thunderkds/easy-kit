# TASK_REVIEW — T393: board setup never prints or stores a typed API key; every team is read

> Sibling of `tasks/TASK_GUIDE_T393.md`.

---

## Auto decisions

Mode: auto
1. Took T393 under the session loop after T383 merged (claim folder `T393`; the session that merged T383 was told) — RULE: `docs/claude-md/tracks.md` § Session tags
2. A display name that holds a Linear API key (the `lin_api_` start, or the set key) is refused too, so `init` never stores it — RULE: `tasks/TASK_GUIDE_T393.md` § Acceptance Criteria
3. A team answer with no page information counts as one page, so the older test answer still reads — RULE: `tasks/TASK_GUIDE_T393.md` § Approach
4. The security review was done by hand on `main...34843c60`: the built-in skill read the wrong range — RULE: `docs/claude-md/pipeline-stages.md` § Stage 4: Review
Checks: tests — at `34843c60`: the new tests were red before the code (`30 failed, 1 passed`); `tests/test_t393_board_key_echo.py`, `tests/test_t383_mcp_team.py`, `tests/test_board_*.py`, `tests/test_pull_moments.py` `301 passed, 6 subtests passed in 29.81s`; reviews — `code-review` by the Supervisor: no P0-P2, lane check `EXCEEDS (lines 273 > 250)` (warn only); security review by hand: no finding; `Reviewer: T393` PASS at `34843c60` (no P0, P1 or P2; two P3, below); real run — `init` with a fake key at the team-key prompt (Demonstration) (auto-checked, not /verify)
Memory: `memory/learnings.md` — "T393: never echo a typed setup answer"
Not done: the two P3 review notes, change log line, merge (admin: after the auto verify pass); auto verify: ☑ pass (session 2b412195-848b-401c-88fa-763648491576, commit d7a2882f751fec28a2c1629e8ed850c5b1398df5, log .claude/verify-runs/T393-d7a2882f751f.log)

---
Closed: row moved to Done 2026-11-29 — auto verify pass (session 2b412195-848b-401c-88fa-763648491576, commit d7a2882f751fec28a2c1629e8ed850c5b1398df5); Gates 5 and 6 checked

## Review

`Reviewer: T393` (`qa-expert`, fresh context) on `34843c6011707279ced1ff9da60d7a20d5ad8d4e`: **PASS.** All 5
Acceptance Criteria hold. Its run: `301 passed, 6 subtests passed`; on the `main` code the two new or changed
test files gave `30 failed, 22 passed`; five mutations of the fix each turned a test red. Security: no
confirmed vulnerability.

Left open (P3, not fixed, so the reviewed code stays as it is):

- The name check reads the typed answer, and the stored value drops spaces and zero-width characters. A key
  with a stray character inside its first 8 characters (`lin_ api_...`) is still stored. `main` does the same.
  Fix: apply the check to the stored value too.
- `test_ac1_a_bad_key_from_linear_is_not_printed_either` rejects only two forms of the echo.

---

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `tests/test_t393_board_key_echo.py` (AC 1-4), `tests/test_t383_mcp_team.py` (AC 5): `301 passed, 6 subtests passed in 29.81s` |
| Verification command run | ☑ pass | part of the same run: `301 passed, 6 subtests passed in 29.81s` |
| Negative cases hold | ☑ pass | before the code: `30 failed, 1 passed in 1.04s` |
| verify | ☑ pass | auto-run by hook, session 2b412195-848b-401c-88fa-763648491576, commit d7a2882f751fec28a2c1629e8ed850c5b1398df5, log .claude/verify-runs/T393-d7a2882f751f.log — pass |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | `scripts/board_sync.py` `init` and `resolve_team`, `linear.py` `_list_teams` and its two callers, the board tests |
| Full smoke suite still green (no regression) | ☐ N/A | the full suite was not run: about 100 tests fail on unchanged `main` (T385, parked); the board suites above are green |
| **Companion score (easy-verifier)** | ☐ N/A | no companion tool was run |
| **UI: Visual regression (diff or verdict pasted)** | ☐ N/A | no UI: two Python scripts |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☐ N/A | no UI: two Python scripts |
| **UI: Responsiveness at target viewports** | ☐ N/A | no UI: two Python scripts |

---

## Demonstration

`init` with `mcp`, a fake key `lin_api_FAKEdemokey` typed at the team-key prompt, in an empty folder.

- **BEFORE** (`main`, taken after the T393 commit): ``[board] init: the team key 'lin_api_FAKEdemokey' gives a task-ID pattern board.json would reject; nothing written`` and `exit 2`
- **AFTER** (`34843c60`): ``[board] init: the team key must be letters and digits only (for example ENG); nothing written`` and `exit 2`
- **DELTA**: the typed value is gone from the message; the exit code is the same.
