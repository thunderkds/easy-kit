# TASK_REVIEW — T405: ten full-suite failures on `main` pass or carry a written reason

**Reviewed commit**: 747de363b9d44cfbabac08d163c7c8564731df12 (branch `fix/t405-suite-failures`, diff `2942cf46...747de363`)
**Reviewer**: fresh-context reviewer, alone, repo only. The `Skill` tool was not available in this reviewer run, so `code-review` and `security-review` (Risk Medium) were applied by hand to the full diff, with the checks below. Say so to the Supervisor if a recorded Skill call is needed.
**Verdict**: PASS (no P0 or P1 defect; 2 P2 notes and 3 P3 notes below). Two tests stay red on purpose by the owner's rule (hand-off to T404); one of them is newly red because of this task's own owner-approved edit.

## Scope reviewed

12 files: `.github/workflows/ci.yml` (+3), `site/docs.html` (1 cell), `memory/MEMORY.md` (-62 lines), `memory/decisions.md` (+60), `AGENTS.md` and `docs/claude-md/memory-write-protocol.md` (50,000 to 42,000), `tests/test_site_story.py`, `tests/test_auto_verify.py`, `tests/test_agents_md_primary.py`, `.claude/hooks/tests/test_merge_gate_guard.py`, `PROJECT_KANBAN.md`, `tasks/TASK_GUIDE_T405.md`.
No hook code and no settings file changed: `git diff --name-only 2942cf46...747de363 | grep -E 'settings|hooks'` lists only `.claude/hooks/tests/test_merge_gate_guard.py`. That file is the one earlier edit made under owner decision 2 (commit `2ddfce54`) before the owner update; the guide records it and leaves "keep or revert" to the owner. No file under `.claude/hooks/lib`, `.claude/hooks/*.py` or `.claude/settings*.json` changed. `HOT_TIER_CHAR_BUDGET` is not in the diff (the only match is the new comment line in `test_agents_md_primary.py`).

## Acceptance Criteria

| # | Criterion | Result | Evidence |
|---|-----------|--------|----------|
| 1 | T396 shell suite wired in CI or excluded with a reason; #1 passes | PASS | `ci.yml` gains the step `run: bash tests/test_t396_codex_pack_skills.sh` next to the other shell suites; `test_ci_wires_shell_suites.py` passes (7-file run, 188 passed). The step runs a repo script only, no secrets |
| 2 | Two lost texts back on `docs.html`, or baseline repointed with a written reason; `repository-layout` at most 150 visible words; #2 and #3 pass | PASS | The old texts are not restored. The test lists both hashes in a new `CHANGED_BY_T304` with the reason (`525a7894`, T304, moved `general-agent-template.md` from the `agents/` cell to the `templates/` cell; restoring would bring back a wrong fact). `test_every_listed_change_is_a_real_baseline_text` also covers the new dict. The `templates/` cell was shortened (dropped "the shared base rules every role guide inherits") to get the section under 150 words. Both tests pass |
| 3 | `MEMORY.md` at most 42,000 chars, budget unchanged; #4-8 pass | PASS | `wc -m memory/MEMORY.md` = 40,945. 56 index lines moved to `memory/decisions.md` under "Index lines moved from MEMORY.md (T405, 2026-11-30)": every removed non-blank line is in `decisions.md` word for word (`grep -vxFf` check: none missing); 55 point at `decisions.md`, 1 at `learnings.md`. Owner approved groups G1-G4 (guide + commit message). Budget constant untouched. All 5 budget tests pass |
| 4 | Pinned tuple matches `AUTHORISED_TASKS`; one `# Txxx added` comment per new ID; each new ID has its rule line; #9 passes | PASS | 7 IDs added in the order of the guard (T346, T348, T380, T379, T205, T325, T401) with 7 comment lines. `merge_gate_guard.py` carries `#   T346 —` and `#   T401 —` rule lines (spot check), and the test's own loop over `AUTHORISED_TASKS` asserts the rest. The guard file is not edited ("test follows the guard") |
| 5 | Leaking test named; leak fixed at the source; #10 passes in the full suite 3 of 3 | PASS | Leaker: `tests/test_auto_verify.py::test_t234_start_from_a_plugin_cache_runs_in_the_project_not_the_cache` (`del os.environ["CLAUDE_TRACE_ANCHOR_DIR"]` in its `finally` removed the value `.claude/hooks/tests/conftest.py:13-15` sets at collection). Fix: save the value and restore it. Reproduction below: red on the base, green on the branch. In all 3 full-suite runs the victim passed (`PASSED ...test_a_tilde_report_path_is_expanded` in run 3 with `-rA`) |
| 6 | No ratchet raised, no test deleted, skipped or xfailed without a reason | PASS | No `skip` or `xfail` added in the diff. The one budget text change is 50,000 to 42,000 (a drop to the live value). `test_agents_md_primary.py` gains one `REPLACED_SPANS` row for that text edit, with a reason comment |
| 7 | Full suite on the task branch: 0 failed | PARTIAL, accepted | 2 failed, both on the hand-off table (below). The owner update ("leave it failing, list it for T404") supersedes the criterion for them. See P2-1 |

## Hand-off table check (guide section "Hand-off to T404")

| Test | Guide claim | Reviewer check |
|------|-------------|----------------|
| `test_agent_guide_dedup.py::...[AGENTS.md-ea6ed03e]` | red because decision 3 changed `AGENTS.md:188`; the test pins the file to `T070_BASELINE_REF = "ea6ed03e"` | Confirmed: fails at `index 20970: b'4' != b'5'` (the 4 of 42,000 against the 5 of 50,000). `T070_BASELINE_REF` is at `test_agent_guide_dedup.py:164`. This test was green on the base, so T405 turns it red |
| `test_kanban_section_parsing.py::test_find_kanban_section_on_real_current_board` | red on `main` too; heading `### In Progress (blocked)` | Confirmed: that heading is at `PROJECT_KANBAN.md:92` and also in `2942cf46:PROJECT_KANBAN.md` line 92; the resolver returns `None` (`assert None == 'In Progress'`). Not caused by T405 |

The table names the right two tests with the right cause and the right fix.

## Findings

- **P2-1 (merge makes `main` newly red).** The `AGENTS.md` edit (owner decision 3) turns `test_ac5_ac10_...[AGENTS.md-ea6ed03e]` red. The owner's later rule says leave it for T404, so the task follows the rule. But if T404 does not land at once, `main` carries one test that T405 reddened. Suggest the Supervisor tell the owner in the merge note; the one-line fix is the repoint in the hand-off table. Not a defect against the guide.
- **P2-2 (`.claude/hooks/tests/test_merge_gate_guard.py` kept).** The owner update says the owner decides whether to keep commit `2ddfce54`'s edit there. Without it, failure #9 stays red. The edit is test-only and matches the guard. Keep it, unless the owner says otherwise.
- **P3-1.** The `templates/` cell of the layout table lost its clause about the shared base rules. The `agents/` cell still has no mention either, and the docs page names `general-agent-template` elsewhere (`docs.html` lines 3468, 3514), so no fact is lost from the page.
- **P3-2.** `test_site_story.py` grows a 15-term `and h not in CHANGED_BY_*` chain. It follows the existing pattern; a later refactor could use a union set. Out of scope (cut list).
- **P3-3.** The 56 moved index lines leave the hot tier without a replacement one-line pointer. `decisions.md` holds the full text and a header explains the move, so no decision is lost (guide edge case "never drops a decision" holds).

## Security review (Risk Medium) — by hand

- No auth, input parsing, network or secret handling changes. No file under `.claude/hooks/` code or `.claude/settings*.json` changed; no new permission or hook path.
- CI: one added `run:` step of a repo-owned script, no `${{ }}` expression, no new secret, no change to triggers or permissions.
- Test edit restores `os.environ` to its prior value (a leak fix); it adds no new env read. `AGENTS.md` and the protocol doc change one number each. No injection surface.
- Memory move is copy-then-delete of project text; nothing external is fetched. Result: no finding.

## Evidence

| Check | Command | Result |
|-------|---------|--------|
| 7-file verification command | `python3 scripts/agent_ws.py run -- python3 -m pytest -q -p no:cacheprovider tests/test_ci_wires_shell_suites.py tests/test_site_story.py tests/test_site_visual_first.py .claude/hooks/tests/test_memory_channel_and_budget.py .claude/hooks/tests/test_merge_gate_guard.py .claude/hooks/tests/test_token_audit_format.py .claude/hooks/tests/test_merge_gate_companion_rows.py` | `188 passed in 2.20s` |
| Hot-tier size | `wc -m memory/MEMORY.md` | `40945 memory/MEMORY.md` (budget 42,000) |
| Full suite, run 1 | `python3 scripts/agent_ws.py run -- python3 -m pytest -q -p no:cacheprovider tests .claude/hooks/tests` | `3 failed, 9087 passed, 7 skipped, 496 subtests passed in 602.17s`; failed: `test_auto_verify.py::test_t203_ac3_off_still_runs_a_marked_task[start]`, the dedup test, the kanban test |
| Full suite, run 2 | same | `3 failed, 9087 passed, 7 skipped, 496 subtests passed in 634.83s`; failed: `test_t362_board_view.py::test_ac4_watch_page_says_that_reload_closes_details`, the dedup test, the kanban test |
| Full suite, run 3 (`-rA`) | same plus `-rA` | `3 failed, 9087 passed, 7 skipped, 496 subtests passed in 631.46s`; same 3 as run 2; `PASSED .claude/hooks/tests/test_merge_gate_companion_rows.py::test_a_tilde_report_path_is_expanded` |
| The two extra reds are not task defects | see note | run-1 `test_t203...`: `FileExistsError` on a pytest `tmp_path` while this review ran a second pytest at the same time; passes 3 of 3 alone (`7 passed` each). run-2/3 `test_t362...`: this review ran the suite as a background job, so the child kept SIGINT ignored and `--watch` never stopped (`TimeoutExpired`). Proof: `sh -c 'trap "" INT; pytest ... -k ac4_watch_page'` gives `1 failed ... in 20.14s`; the same test in the foreground gives `1 passed in 0.06s` |
| Net on the branch | | the only failures that remain with no run artifact: the 2 hand-off tests. The 10 listed failures: 10 of 10 pass in every full run |
| No ratchet raised | `git diff main -- .claude/hooks/tests/test_token_audit_format.py .claude/hooks/lib` | empty |
| No hook or settings change | `git diff --name-only 2942cf46...747de363 \| grep -E 'settings\|hooks'` | `.claude/hooks/tests/test_merge_gate_guard.py` only (commit `2ddfce54`, see P2-2) |
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | This task's own test edits: `tests/test_auto_verify.py` (#10 leak fix), `tests/test_site_story.py` (`CHANGED_BY_T304`, #2), `tests/test_agents_md_primary.py` (AGENTS.md budget edit), `.claude/hooks/tests/test_merge_gate_guard.py` (#9 repin). 7-file command: `188 passed`; leaking pair on the branch: `57 passed` (base: `1 failed, 56 passed`) |
| Verification command run | ☑ pass | 7-file command `188 passed`; full suite `3 failed, 9087 passed` — 2 are the T404 hand-off tests, the third a run artifact (see rows above) |
| Negative cases hold | ☑ pass | the 9 + 1 failures were red on `45019c1e`/`2942cf46` (guide table; leaking pair `1 failed, 56 passed` on the base) and green on the branch |
| verify | ☑ pass | auto-run by hook, session b4a0b64d-86c6-4494-9b14-0e4951a7e552, commit 539e9925dd4bdc6d1ae045244571a32481a3a085, log .claude/verify-runs/T405-539e9925dd4b.log — pass; done not moved: Gate 5: no test run in memory/event-trace/T405.jsonl |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | the 13 files of `2942cf46...747de363` and the tests that pin them |
| Full smoke suite still green (no regression) | ☐ fail | 1 new red: `test_agent_guide_dedup.py` AGENTS.md pin, from owner decision 3; handed to T404 (repoint `T070_BASELINE_REF` to `ff768b8c`). The board-resolver test is red on `main` too |
| **Companion score (easy-verifier)** | ☐ N/A | the optional `score` skill was not run |
| **UI: Visual regression (diff or verdict pasted)** | ☐ N/A | no UI component: one table cell in `site/docs.html` loses a 7-word clause; `tests/test_site_visual_first.py` and the other site tests pass (`274 passed`) |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☐ N/A | text only; no style, class or token changed |
| **UI: Responsiveness at target viewports** | ☐ N/A | text only; the cell got shorter, no layout change |

## Demonstration

Leak reproduction (Test Plan row for #10): the leaking test plus the victim, base against branch.

```
# base (detached worktree of 2942cf46)
python3 -m pytest -q -p no:cacheprovider "tests/test_auto_verify.py::test_t234_start_from_a_plugin_cache_runs_in_the_project_not_the_cache" .claude/hooks/tests/test_merge_gate_companion_rows.py
FAILED .claude/hooks/tests/test_merge_gate_companion_rows.py::test_a_tilde_report_path_is_expanded
1 failed, 56 passed in 1.82s

# branch (747de363), same command
57 passed in 1.23s
```

So the pair is the cause (one earlier test plus the victim is enough), and the fix in `test_t234...` clears it. The base worktree was removed after the run.

Memory move: the 56 removed index lines of `MEMORY.md` all appear verbatim in `memory/decisions.md`; the file went from 48,337 to 40,945 characters.

Verdict: PASS

## Auto decisions

Mode: auto
1. Track: extended (C2, Risk Medium) — RULE: `AGENTS.md` § Tracks (C2 or above, Risk Medium)
2. #2: the two "lost" `docs.html` texts listed as `CHANGED_BY_T304`, not restored, because T304 moved `general-agent-template.md` to `templates/` — FACT: tasks/TASK_GUIDE_T405.md:87 "The two lost texts are back on `site/docs.html` (or the test's baseline is repointed with a written reason)"
3. #10: fixed in the leaking test `tests/test_auto_verify.py`, not in the victim — FACT: tasks/TASK_GUIDE_T405.md:144 "the fix restores state in the leaking test (fixture, `monkeypatch`), not in the victim"
4. Hook-side fixes (AGENTS.md pin repoint, board-resolver test) handed to T404, nothing under `.claude/hooks/` edited after the owner's rule — RULE: tasks/TASK_GUIDE_T405.md § Owner update (2026-11-30, mid-task, supersedes decision 2)
5. Stale "50,000" outside `AGENTS.md` and `docs/claude-md/memory-write-protocol.md` left unchanged (follow-up) — RULE: tasks/TASK_GUIDE_T405.md § Owner decisions, decision 3 (names those two files only)
Checks: tests `python3 scripts/agent_ws.py run -- python3 -m pytest -q -p no:cacheprovider tests .claude/hooks/tests` — `3 failed, 9087 passed` (2 handed to T404, 1 run artifact); reviews code-review — no P0/P1, security-review — no finding, Reviewer: T405 — PASS at `747de363`; real run `bash tests/test_t396_codex_pack_skills.sh` — printed `11 passed, 0 failed` (auto-checked, not /verify)
Memory: nothing new
Not done: merge (yours); auto verify: pass
