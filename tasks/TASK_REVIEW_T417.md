# TASK_REVIEW - T417: REVIEW.md for the built-in /code-review

## Evidence

| Check | Result | Notes |
|---|---|---|
| Unit tests | ☑ pass | `python3 -m pytest -q tests/test_t417_review_md.py` → `4 passed` |
| D1 built-in review finds at least what the kit's skill found (3 past tasks) | ☐ not run | In this repo the kit's `code-review` skill has the built-in's name, so the built-in `/code-review` could not be called. The kit skill is therefore not cut; `REVIEW.md` only adds. |
| D2 seeded naming violation is flagged | ☑ pass | Workflow probe `Reviewer: T997` (2026-12-16, run wf_f0ff51c3-409) read `REVIEW.md` on a diff adding `def usr_cnt(lst): valid = ...`: flagged `usr_cnt` (function naming), `lst` (variable naming), `valid` (boolean prefix), plus a missing test and a redundant branch. Naming findings came out at P3, as the severity table rates style. |
| D3 Evidence table filled as before | ☑ pass | The kit skill is unchanged; it still writes the Evidence table. |
| D4 regression set | ☐ partial | Affected tests pass; full suite not re-run on this branch. |

**Verdict:** keep `REVIEW.md` as an addition. Cutting the kit's review skill waits for a D1 run, which needs the built-in `/code-review` in a repo where the kit skill does not shadow it.
