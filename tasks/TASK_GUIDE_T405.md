# TASK_GUIDE — T405: Ten full-suite failures on `main` pass or carry a written reason
**Date**: 2026-11-30
**Complexity Level**: C2
**Risk Level**: Medium
**Priority**: P1
**Assigned agent**: common-infrastructure (6 of the 10 tests live under `.claude/hooks/tests/`, and `memory/MEMORY.md` is a Supervisor-only write: see "Owner decisions" below)
**Agent guide**: `agents/common-infrastructure.md`

---

## Mandatory Startup (Do Not Skip)

Before writing any code:
1. Read `PROJECT_SPEC.md`
2. Read the memory slice in your spawn prompt (`<!-- memory-slice -->`). Read `memory/MEMORY.md` in full only if your work reaches a file, hook, skill or decision the slice does not cover
3. Read this file completely
4. Read `agents/common-infrastructure.md`
5. Note the **Complexity Level** above and apply the matching process from the Complexity matrix in `agents/common-infrastructure.md`
6. Read `memory/codebase-map.md` (C2)

---

## Requirement (Pillar 1 — Adapt the requirement)

Board row (registered 2026-11-30 [ticket], owner: "Register one Todo ticket for the 9 old failures plus the order-dependent one"): ten full-suite failures on `main` that no task owns. 9 fail the same before and after the T117, T343 and T398 merges (`fac6c3fd` and `45019c1e`); `test_a_tilde_report_path_is_expanded` fails in the full suite but passes alone 3 of 3 (depends on test order). Found: full suite on a clean copy of `main` at `45019c1e`: 9080 passed, 10 failed. Done when: each of the 10 passes in the full suite on a clean copy of `main`, or is fixed or removed with a written reason.

**Restated intent**:
> The full suite on a clean copy of `main` reports 0 failed. Each of the 10 failures is fixed at its cause (stale pin, missing wiring, over-budget file, test-order leak), never by loosening a ratchet or deleting a check without a written reason.

**Out of scope**:
- Any failure not in the list below (a new one found on the way gets its own board row).
- Raising `HOT_TIER_CHAR_BUDGET` (42,000) or any other ratchet.
- Behaviour changes to `.claude/hooks/merge_gate*` or other hooks: this task edits tests, test helpers, CI wiring, site text and memory only.

**Requirement Refs**: board row T405; T396 (added `tests/test_t396_codex_pack_skills.sh`); the hot-tier ratchet (`d99976dd`: 45,000 → 42,000).

### The 10 failures (captured 2026-11-30 on a detached clean copy of `45019c1e`, the 7 files run together: 9 failed, 179 passed)

| # | Test | Failure text (verbatim, trimmed) | Likely cause |
|---|------|----------------------------------|--------------|
| 1 | `tests/test_ci_wires_shell_suites.py::test_every_real_suite_is_wired_or_excluded` | `tests/*.sh suite(s) neither run by ci.yml nor listed in EXCLUDED_SUITES with a reason: test_t396_codex_pack_skills.sh` | T396 added a shell suite and did not wire it in `.github/workflows/ci.yml` |
| 2 | `tests/test_site_story.py::test_every_paragraph_item_cell_and_definition_of_the_old_page_is_on_docs` | `2 text(s) lost from docs.html: [('5d5254ff3285b7ca', 'Blank templates for PRD, PROJECT_SPEC, task board, TASK_GUID'), ('700fe9cac5ce3247', 'Canon sub-agent definitions plus general-agent-template.md (')]` | a site edit reworded two repository-layout cells |
| 3 | `tests/test_site_visual_first.py::test_every_section_shows_at_most_150_words_on_first_load` | `section(s) over 150 visible words: {'repository-layout': 157}` | same section as #2; fix #2 and #3 together |
| 4–7 | `.claude/hooks/tests/test_memory_channel_and_budget.py`: `test_live_memory_md_is_within_budget_today`, `test_ac10_growth_in_chars_without_growth_in_lines_turns_the_gate_red`, `test_ac11_many_short_lines_past_200_stay_green_while_under_budget`, `test_ac3_per_entry_report_is_advisory_and_never_fails` | `hot-tier report: 48,337 / 42,000 chars (-6,337 remaining)` and `MEMORY.md is 48,337 characters, over the 42,000-character hot-tier budget by 6,337. Run /compact-memory to shrink the file — do NOT raise HOT_TIER_CHAR_BUDGET` | `memory/MEMORY.md` is 6,337 chars over the 42,000 budget |
| 8 | `.claude/hooks/tests/test_token_audit_format.py::test_memory_md_hot_tier_stays_within_char_budget` | same 48,337 > 42,000 text | same cause as #4–7 |
| 9 | `.claude/hooks/tests/test_merge_gate_guard.py::test_the_allowlist_names_the_tasks_that_own_rules_in_the_gate` | `Left contains 7 more items, first extra item: 'T346'` | `.claude/hooks/tests/merge_gate_guard.py` `AUTHORISED_TASKS` gained T346, T348, T380, T379, T205, T325, T401; the pinned tuple and its `# Txxx added` comments in the test did not |
| 10 | `.claude/hooks/tests/test_merge_gate_companion_rows.py::test_a_tilde_report_path_is_expanded` | not captured: passes when its file runs alone; fails only in the full suite | an earlier test leaks state (suspects: `HOME`, `os.environ`, cwd, a module-level cache in the gate or `merge_gate_guard.py`); find the leaking test by bisecting the full-suite order |

### Owner decisions (record before start)

1. **`memory/MEMORY.md` over budget (#4–8).** The fix is a `/compact-memory` pass to ≤42,000 chars. `memory/` writes are Supervisor-only, and the pass flags entries for human approval. **Chosen** (owner, 2026-11-30): yes — run `/compact-memory` to bring `memory/MEMORY.md` to ≤42,000 characters; the owner approves each change in the ticket pane.
2. **Edits under `.claude/hooks/tests/` (#4–10).** The ticket window writes test files there (no hook behaviour change). **Chosen** (owner, 2026-11-30): allowed — the ticket window may edit test files under `.claude/hooks/tests/` only; never hook code, `.claude/settings*.json` or any other file under `.claude/hooks/`.
3. **Stale budget text.** `AGENTS.md:188` and `docs/claude-md/memory-write-protocol.md:6,19` still say "≤50,000 characters"; the tests and the last ratchet (`d99976dd`) say 42,000. Recommended: change the doc text to 42,000 (a stale-reference fix, not a raise). **Chosen** (owner, 2026-11-30): yes — change `AGENTS.md` and `docs/claude-md/memory-write-protocol.md` to say 42,000.

**Owner update (2026-11-30, mid-task, supersedes decision 2):** "no settings or hook changes. Fix every failure you can without them; for any test that needs a hook or settings change, leave it failing, list it with the reason in your report for T404, and finish the rest." The auto-mode check then refused an edit under `.claude/hooks/tests/`, so this task treats all of `.claude/hooks/` (test files included) as off-limits from that point. The one earlier edit there (`test_merge_gate_guard.py`, commit `2ddfce54`, made under decision 2) stays on the branch; the owner decides whether to keep it.

### Hand-off to T404 (tests that need a change under `.claude/hooks/`)

Left failing on this branch, by the owner's rule above:

| Test | Cause | Fix T404 needs |
|------|-------|----------------|
| `.claude/hooks/tests/test_agent_guide_dedup.py::test_ac5_ac10_out_of_scope_files_are_byte_identical_to_the_baseline[AGENTS.md-ea6ed03e]` | T405's owner decision 3 changed `AGENTS.md:188` (50,000 → 42,000) at `ff768b8c`; the test pins `AGENTS.md` byte for byte to `T070_BASELINE_REF = "ea6ed03e"` | repoint `T070_BASELINE_REF` to `ff768b8c` (or the merge's AGENTS.md commit) with a `# REPOINTED AGAIN by T405` comment, as every earlier AGENTS.md edit did |
| `.claude/hooks/tests/test_merge_gate_guard.py::test_the_allowlist_names_the_tasks_that_own_rules_in_the_gate` (#9) | `AUTHORISED_TASKS` in `.claude/hooks/tests/merge_gate_guard.py` gained T346, T348, T380, T379, T205, T325, T401; the pinned tuple in the test did not. T405's repin (`2ddfce54`) was handed back by owner decision (`5967b4ec`) so the branch touches nothing under `.claude/` | repin the tuple to `AUTHORISED_TASKS` and add one `# Txxx added (tasks/TASK_GUIDE_Txxx.md names the gate: …)` comment per new ID; each ID already has its `#   Txxx —` rule line |
| `.claude/hooks/tests/test_kanban_section_parsing.py::test_find_kanban_section_on_real_current_board` | fails on `main` too (not T405): board commit `cb87915b` added the heading `### In Progress (blocked)`; `find_kanban_section` in `.claude/hooks/pre_agent_validate_guide.py:121` returns `None` for T378's row under it, while the test reads that row as `In Progress` | the resolver (hook code) reads `### In Progress (blocked)` rows as In Progress, or the board heading changes (owner's call) |

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Restated intent matches the board row's "Done when"
- [x] Domain terms align with `PROJECT_SPEC.md` (hot tier, ratchet, merge gate)
- [x] Every Acceptance Criterion traces to a row of the failure table
- [x] Owner decisions 1–3 recorded above

---

## Dependencies & Reachability

**Depends on**: None
**Entry point**: Standalone — N/A: test-suite repair, no runtime entry point

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | `tests/test_t396_codex_pack_skills.sh` runs in `ci.yml`, or sits in `EXCLUDED_SUITES` with a reason; failure #1 passes | #1 |
| 2 | The two lost texts are back on `site/docs.html` (or the test's baseline is repointed with a written reason) and `repository-layout` shows ≤150 visible words; #2 and #3 pass | #2, #3 |
| 3 | `memory/MEMORY.md` is ≤42,000 chars; `HOT_TIER_CHAR_BUDGET` is unchanged; #4–8 pass | #4–8 |
| 4 | The pinned tuple in `test_merge_gate_guard.py` matches `AUTHORISED_TASKS`, with one `# Txxx added (...)` comment per new ID; each new ID has its `#   Txxx —` rule line in `merge_gate_guard.py`; #9 passes | #9 |
| 5 | The leaking test is named in the review; the leak is fixed at its source (restore the state), not by reordering or skipping; #10 passes in the full suite 3 of 3 | #10 |
| 6 | Negative: no ratchet raised, no test deleted or marked skip/xfail without a written reason in the review | Restated intent |
| 7 | Full suite on a clean copy of the task branch: 0 failed | Done when |

---

## Evaluation & Acceptance

### Success Criteria

| # | Given | Expect | How it's checked |
|---|-------|--------|------------------|
| 1 | clean copy of the task branch | full suite: 0 failed | full-suite run, output pasted |
| 2 | the same, 3 runs | #10 passes each time | 3 full-suite runs |
| 3 | `git diff main -- .claude/hooks/tests/test_token_audit_format.py .claude/hooks/lib` | no change to `HOT_TIER_CHAR_BUDGET` | diff check |

### Verification Command (exact, runnable)

```bash
# ci: skip — the full suite takes minutes; CI already runs it
python3 scripts/agent_ws.py run -- python3 -m pytest -q -p no:cacheprovider tests .claude/hooks/tests
python3 scripts/agent_ws.py run -- python3 -m pytest -q -p no:cacheprovider tests/test_ci_wires_shell_suites.py tests/test_site_story.py tests/test_site_visual_first.py .claude/hooks/tests/test_memory_channel_and_budget.py .claude/hooks/tests/test_merge_gate_guard.py .claude/hooks/tests/test_token_audit_format.py .claude/hooks/tests/test_merge_gate_companion_rows.py
```

### Evidence

> Filled by the reviewer at Stage 4/5 in `tasks/TASK_REVIEW_T405.md`.

---

## Demonstration

> See `tasks/TASK_REVIEW_T405.md`.

---

## Approach

**Pattern reference**: the `# Txxx added (...)` comment lines in `.claude/hooks/tests/test_merge_gate_guard.py:111-127` (one per allowlisted task); `d99976dd` for a `/compact-memory` pass that moves entries to cold files.
**Vital slice**: the 10 tests green with each cause fixed at its source.
**Cut list**: no refactor of the site tests or the budget tests; no search for other order-dependent tests beyond the one leak behind #10.

Work one failure group at a time, in this order: #9 (pin), #1 (CI wiring), #2–3 (site), #10 (leak), #4–8 (memory, after owner decision 1). Re-run the 7-file command after each group, then the full suite at the end.

For #10: run the full suite with `-p no:randomly` (if installed) and `--lf`-free ordering; bisect the test files that run before `test_merge_gate_companion_rows.py` until one earlier file plus this one reproduces the failure.

---

## Edge Case Checklist

- [ ] #9: a new allowlisted ID with no `#   Txxx —` rule line in `merge_gate_guard.py` is a real gap; register it, do not paper over it in the test
- [ ] #1: if the T396 suite needs a tool CI lacks, exclude it with that reason instead of wiring a broken step
- [ ] #2–3: shortening the section must keep both lost texts; the two tests pull opposite ways
- [ ] #4–8: compaction moves detail to cold files (`memory/decisions.md`, `memory/learnings.md`); it never drops a decision
- [ ] #10: the fix restores state in the leaking test (fixture, `monkeypatch`), not in the victim
- [ ] Pin-test pre-flight: the `Pre-existing pin tests` row below is filled before work starts
- [ ] Stale references: grep for "50,000" after owner decision 3

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `.github/workflows/ci.yml` or `tests/test_ci_wires_shell_suites.py` (`EXCLUDED_SUITES`) | wire or exclude `test_t396_codex_pack_skills.sh` |
| `site/docs.html` (repository-layout section) | restore 2 texts, ≤150 visible words |
| `memory/MEMORY.md` + cold files | `/compact-memory` to ≤42,000 chars (owner decision 1) |
| `.claude/hooks/tests/test_merge_gate_guard.py` | repin the tuple, add 7 comment lines (owner decision 2) |
| the leaking test file (found by bisect) | restore the leaked state (owner decision 2 if under `.claude/hooks/tests/`) |
| `AGENTS.md`, `docs/claude-md/memory-write-protocol.md` | 50,000 → 42,000 (owner decision 3 only) |
| Pre-existing pin tests | the 10 tests above are the pins; also check `test_agent_guide_dedup.py`, `test_vital_slice.py` and any test pinning `AGENTS.md` text before decision 3 |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/hooks/*.py`, `.claude/hooks/lib/` | hook behaviour is out of scope; hook changes are the owner's |
| `HOT_TIER_CHAR_BUDGET` in any file | a ratchet: never raised |
| `.claude/hooks/tests/merge_gate_guard.py` `AUTHORISED_TASKS` | the test follows the guard, not the reverse |

---

## Test Plan

No new feature, so no new behaviour test. Each fixed test is its own oracle: it was red on `45019c1e` and must be green on the branch. For #10, add the leaking pair (earlier file + victim) as the reproduction in the review before the fix, and show it green after.

---

## Completion Checklist

- [x] Owner decisions 1–3 recorded
- [ ] Implementation done
- [ ] Self-review: `Skill({ skill: "code-review" })` run
- [ ] Security review: `Skill({ skill: "security-review" })` run (Medium risk)
- [ ] Full suite 0 failed — output pasted into `tasks/TASK_REVIEW_T405.md` (Hard-Stop Gate 5)
- [ ] Auto verify run
- [ ] Supervisor notified: task ready for Stage 4 review
