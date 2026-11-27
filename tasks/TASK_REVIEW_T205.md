# TASK_REVIEW — T205: A verify pass counts only for the task's own code

**Status: in progress. This is not a final report.**

## Auto decisions

Mode: auto

- 2026-11-27 Claimed T205 after sessions `-2c` and `-7c` each said they do not hold it.
- 2026-11-27 The design Debate (Risk High, 3 Advocates) is running. No option is chosen yet.

## So far

- The gap reproduced on `main` at `a03dcb34` in scratch repos.
- `.claude/hooks/tests/test_t205_verify_row_branch.py` against unchanged code: `7 failed, 8 passed` (the 7 failures are the gap).
- No hook file is changed yet.

## Not done

- Design choice, implementation, `code-review`, `security-review`, reviewer spawn, auto verify, merge, memory pass.
