# TASK_REVIEW — T319: a backslash never makes a path count as predicted

> Sibling of `tasks/TASK_GUIDE_T319.md`.

---

## Auto decisions

Mode: auto
1. Track extended — RULE: `docs/claude-md/tracks.md` § Track rule (Risk High: changes a safety hook).
2. Took T319 as the next loop ticket; T380 and T379 belong to another live session, T343 waits for T380 — RULE: `docs/claude-md/tracks.md` § Session tags ("not claimed by another live session").
3. The Supervisor wrote the code itself, one task, test first — RULE: `AGENTS.md` § Hard-Stop Gates (Supervisor-level — not skippable by any rationale).
4. How far the fix reaches — DEBATED: match both readings, exempt only a form with no backslash, a protected pattern wins (Advocate 1: both readings, protected verdict wins; Advocate 2: both readings, protected verdict wins; Advocate 3: both readings, exempt on the literal one) ⚠ decided for you — please review. Advocate 1 saw the first commit's title and Advocate 2 read the guide, so the agreement is not fully independent.
5. Repointed the pinned test in `test_t314_backslash_key.py`, whose docstring says "The implementer may not edit it" — FACT: templates/TASK_GUIDE_template.md:80 "the lock ends when the row leaves In Progress"
Checks: tests `python3 -m unittest test_t319_predicted_backslash test_t314_backslash_key` — `Ran 19 tests`, `OK`; 21 test files that name the hook: `1 failed, 1445 passed, 384 subtests passed` (the failure, `tests/test_site_story.py::test_every_paragraph_item_cell_and_definition_of_the_old_page_is_on_docs`, also fails on `main` at `0329cb0b`); code-review inline — no P0 or P1, one P3 (an unquoted `infra/main\.tf`, which the shell writes as the predicted file, now asks); security-review inline — no HIGH or MEDIUM; real run: a 14-shape probe of both hooks, branch asks on 8 shapes that `main` passed silently and stays silent on the predicted file (auto-checked, not /verify)
Memory: `memory/learnings.md` — "A guard that rewrites a character before matching must also match the literal text (T319, 2026-11-27)"
Not done: merge (admin: after the auto verify pass); auto verify: not started

Sensitive-path calls the hook did not ask about under `[admin]`: one Bash call that appended the memory entry, whose text names `infra/` paths (log `sensitive-admin-178aa641-43b1-4ee6-a5a8-dadbec8ab0eb.jsonl`).
Paused: auto-mode check failed — no test run in memory/event-trace/T319.jsonl — write /home/hungnguyenhuu/workspace/pets/personal-agentic-claude/.claude/hooks/.state/active_task.d/$CLAUDE_CODE_SESSION_ID with the task ID (minimal-track step 1): `mkdir -p /home/hungnguyenhuu/workspace/pets/personal-agentic-claude/.claude/hooks/.state/active_task.d && printf '%s\n%s\n' "T319" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" > /home/hungnguyenhuu/workspace/pets/personal-agentic-claude/.claude/hooks/.state/active_task.d/$CLAUDE_CODE_SESSION_ID`, then rerun the task's tests so the trace records them under the task, then stop; Risk High, but no decision was DEBATED with 3 Advocates [report f090c41dfcb4]

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `.claude/hooks/tests/test_t319_predicted_backslash.py` (new, AC 1, 2, 3, 5, 6; AC 6 red before its fix: `FAILED (failures=1)`, the ask named `infra/**`); red before the fix at 2026-11-27T08:38:14Z: `13 failed, 3 passed, 6 subtests passed in 1.66s` |
| Verification command run | ☑ pass | `python3 -m unittest test_t319_predicted_backslash test_t314_backslash_key` — `Ran 19 tests`, `OK` |
| Negative cases hold | ☑ pass | AC 4: the earlier backslash and sensitive-path tests pass; AC 5: predicted `infra/main.tf` silent. Red run above is the negative control |
| verify | ☐ pass / ☐ fail / ☐ N/A | [leave it: the auto verify hook writes this row, with its run record. If you ran /verify yourself, tick pass and make the whole Notes cell "/verify by the user, session <id>, commit <sha>" (the full 40-character commit). The merge gate counts no other row, even with the word "pass" in it] |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | `path_forms`, `is_predicted`, their callers (`held_sensitive_path`, `sensitive_hits`, `main`, `admin_must_ask`, `admin_state_write_ok`), the tests that name the hook |
| Full smoke suite still green (no regression) | ☑ pass | the 21 test files that name the hook: one failure, the same on `main` |
| **Companion score (easy-verifier)** | ☑ N/A | not run |
| **UI: Visual regression (diff or verdict pasted)** | ☑ N/A | no UI: hook-only change |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ N/A | no UI: hook-only change |
| **UI: Responsiveness at target viewports** | ☑ N/A | no UI: hook-only change |

---

## Demonstration

**BEFORE** (`main` hook, 2026-11-27, 14-shape probe): `silent Bash echo z > infra\\main.tf`, `silent Write link.tf`, `silent Bash echo z > "infra/a\..\..\notes.txt"`

**AFTER** (branch hook, same probe): `ask    Bash echo z > infra\\main.tf`, `ask    Write link.tf`, `ask    Bash echo z > "infra/a\..\..\notes.txt"`
