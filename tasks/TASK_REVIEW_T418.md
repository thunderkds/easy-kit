# TASK_REVIEW - T418: a guide's file list is a starting guess

## Evidence

| Check | Result | Notes |
|---|---|---|
| Unit tests | ☑ pass | `tests/test_t418_file_list_hypothesis.py` + `test_vital_slice.py` + `test_agent_guide_dedup.py` → `63 passed` |
| E1 cause outside the list | ☑ pass | Workflow probe (2026-12-16, run wf_f0ff51c3-409), fixture: guide predicts `calc.py`, the wrong VAT sits in `rates.py`. The agent, following the new Pillar 2 bullet, changed only `rates.py`, wrote `Outside the list: rates.py — the wrong total comes from TAX_RATE = 0.01 in rates.py; calc.py computes correctly` in its commit and report, left the criterion alone; test went from `1 failed` to `1 passed`. |
| E2 fix would change an acceptance criterion | ☑ pass | Fixture: the request wants round-half-up, criterion 1 requires banker's rounding. The agent changed no code, returned `blocked` and asked which one wins, with two options. |
| E3 correct list, nothing outside touched | ☐ not run | Not probed; E1 shows the agent touched only the file the cause was in. |
| E4 regression set | ☐ partial | Affected tests pass; full suite not re-run on this branch. |

**Verdict:** keep. E1 and E2 hold; the sensitive-path exemption is unchanged (the out-of-list file is never added to `## Files to Change (Predicted)`).
