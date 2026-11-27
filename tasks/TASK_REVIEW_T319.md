# TASK_REVIEW — T319: a backslash never makes a path count as predicted

> Sibling of `tasks/TASK_GUIDE_T319.md`.

---

## Auto decisions

Mode: auto
1. Track extended — RULE: `docs/claude-md/tracks.md` § Track rule (Risk High: changes a safety hook).
2. Took T319 as the next loop ticket; T380 and T379 belong to another live session, T343 waits for T380 — RULE: `docs/claude-md/tracks.md` § Session tags ("not claimed by another live session").
3. The Supervisor wrote the code itself, one task, test first — RULE: `AGENTS.md` § Hard-Stop Gates (Supervisor-level — not skippable by any rationale).
4. How far the fix reaches — DEBATED: match both readings, exempt only a form with no backslash, a protected pattern wins (Advocate 1: both readings, protected verdict wins; Advocate 2: both readings, protected verdict wins; Advocate 3: both readings, exempt on the literal one) ⚠ decided for you — please review. Advocate 1 saw the first commit's title and Advocate 2 read the guide, so the agreement is not fully independent.
5. Repointed the pinned test in `test_t314_backslash_key.py`, whose docstring says "The implementer may not edit it" — FACT: templates/TASK_GUIDE_template.md:82 "the lock ends when the row leaves In Progress"
6. Reviewer P1-1 on `1769902` (a `..` drops the `\` folder, so a predicted file went silent) fixed test first: `is_predicted` now checks the path as written too. P3-3 (docstring) and P3-4 (test name, guard-control order test) fixed in the task's own test files — RULE: `AGENTS.md` § Hard-Stop Gates (Supervisor-level — not skippable by any rationale).
7. P2-1, P3-1 and P3-2 (all also on `main`) not fixed here: limits written in the hook header, registered as T382 — RULE: `AGENTS.md` § Karpathy Engineering Principles ("Scope locking: Touch only code required by the task"); `.claude/skills/code-review/SKILL.md` rates P2 "Recommended" ⚠ decided for you — please review
Checks: tests `python3 -m unittest test_t319_predicted_backslash test_t314_backslash_key` — `Ran 21 tests`, `OK`; 21 test files that name the hook: `1 failed, 1444 passed, 398 subtests passed` (the failure, `tests/test_site_story.py::test_every_paragraph_item_cell_and_definition_of_the_old_page_is_on_docs`, also fails on `main` at `4b2af841`); Stage 4 reviewer on `1769902`: FAIL (P1 1, P2 1, P3 4), fixed or registered as in decisions 6 and 7; second reviewer on the fix commit: pending; code-review inline — no P0 or P1, one P3 (an unquoted `infra/main\.tf`, which the shell writes as the predicted file, now asks); security-review inline — no HIGH or MEDIUM; real run: a 14-shape probe of both hooks, branch asks on 8 shapes that `main` passed silently and stays silent on the predicted file (auto-checked, not /verify)
Memory: `memory/learnings.md` — "A guard that rewrites a character before matching must also match the literal text (T319, 2026-11-27)"
Not done: merge (admin: after the auto verify pass); auto verify: not started

Sensitive-path calls the hook did not ask about under `[admin]`: one Bash call that appended the memory entry, whose text names `infra/` paths (log `sensitive-admin-178aa641-43b1-4ee6-a5a8-dadbec8ab0eb.jsonl`).
The reviewer on `1769902` also made one Bash probe call whose command text names `infra/` paths, not asked under `[admin]` (same log).
Paused: auto-mode check failed — no test run in memory/event-trace/T319.jsonl — write /home/hungnguyenhuu/workspace/pets/personal-agentic-claude/.claude/hooks/.state/active_task.d/$CLAUDE_CODE_SESSION_ID with the task ID (minimal-track step 1): `mkdir -p /home/hungnguyenhuu/workspace/pets/personal-agentic-claude/.claude/hooks/.state/active_task.d && printf '%s\n%s\n' "T319" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" > /home/hungnguyenhuu/workspace/pets/personal-agentic-claude/.claude/hooks/.state/active_task.d/$CLAUDE_CODE_SESSION_ID`, then rerun the task's tests so the trace records them under the task, then stop; Risk High, but no decision was DEBATED with 3 Advocates [report f090c41dfcb4]

## Reviewer findings

Reviewer: T319, commit `1769902ef7e44cb79f608ab9bf99f8c42573b0d8`, diff `main...1769902`. code-review and security-review were done by hand on that diff. Probes ran in throwaway directories, `main` hook against branch hook.

**Verdict: FAIL** — P0: 0, P1: 1, P2: 1, P3: 4.

### P1-1: a call that asked on `main` is now silent (breaks AC 4)

`path_forms` now adds the literal reading, and `is_predicted` accepts **any** predicted form. `normpath` can remove the component that holds the backslash with a following `..`. The literal reading then has no backslash and equals the predicted file, so the new refusal in `is_predicted` does not fire. The union only adds asks in `matching_pattern`, not in `is_predicted`.

Guide predicts `infra/main.tf`; result is `main`, then branch:

```
ask     silent  Write  infra/x\y/../main.tf                          (relative and absolute)
ask     silent  Bash   echo z > "infra/x\y/../main.tf"               (relative and absolute)
ask     silent  Write  secrets/x\y/../../infra/main.tf
ask     silent  Bash   echo z > "secrets/x\y/../../infra/main.tf"
```

Real write, with `infra/x\y` a symlink to `../app/secrets/sub`: the branch hook is silent on `echo z > "infra/x\y/../main.tf"`, and bash then creates `app/secrets/main.tf`, a new file that no guide predicts, in a sensitive folder. Security severity: Medium (guard bypass). Without such a folder or link the shell write fails with "no such file"; what the Write tool itself does with `..` was not tested.

Suggested fix, one line in `main`: `if "\\" not in p and is_predicted(forms, predicted) and not protected:`. Keep the check inside `is_predicted` too, because it covers a link target that holds a backslash. In a throwaway copy this turns all the rows above back to `ask`, and the predicted file stays silent. Add a test for the `x\y/..` shape: no new test compares the exemption with `main` for it, so AC 4 has no oracle.

### P2-1: the guide's bug is still silent through mixed quoting (also on `main`)

With the guide, both hooks are silent; the one-line fix above does not close these:

```
echo z > inf'ra/\main'.tf       creates infra/\main.tf
echo z > inf"ra/\main".tf
echo z > inf''ra/\\main.tf      creates infra/\main.tf
echo z > i\nfra/\\main.tf
```

`shell_word` drops every backslash, including a quoted or escaped one, so the dequoted token is the predicted `infra/main.tf`. The raw pieces match no pattern. Without a guide the first and third shapes ask (checked), so the predicted exemption is what silences them. This needs a deliberately odd spelling. Fix it here or register a follow-up and record it in the hook's "Recorded limitations".

### P3

- P3-1 (pre-existing): `echo z > $'infra\\main.tf'` is silent on both hooks, with or without a guide, and creates the root file `infra\main.tf` (AC 1 names this path for Write and Edit only).
- P3-2 (pre-existing, no backslash needed): `path_forms` applies `normpath` before `realpath`, so with a symlink `infra/lnk`, `echo z > infra/lnk/../main.tf` is silent on both hooks while the OS resolves `..` from the link target. Follow-up candidate.
- P3-3: the module docstring of `test_t314_backslash_key.py` (line 18) still says "Local mode (no board.json) is unchanged: same results as on `main`."
- P3-4: the AC 6 test is named `test_ac4_a_protected_reading_wins_over_an_ordinary_one`, and no test covers "a guard control beats another protected pattern".

Agreed over-asks, not counted: unquoted `infra/main\.tf` (already recorded above), and a symlink whose name holds a backslash and points at the predicted file (`a\b`), which now asks.

### Other calls checked for a silent regression

`matching_pattern`: it returns a hit whenever the old one did, and only moves to a stricter pattern, so the protected and `[admin]` decisions get no weaker (it also removes the old dependence on set order). `admin_must_ask` and `admin_state_write_ok`: more forms can only add asks (read from code, not probed under `[admin]`). `file_key` is unchanged. The only newly silent shape found is P1-1.

### Changes to existing tests: justified

`test_local_predicted_guide_unchanged` pinned the bug. Only its two backslash assertions turned from silent to ask (AC 1); the predicted file still asserts silent and the secret still asserts ask. The guide declares it in the pin-test row, the repointed test fails on the `main` hook, and the T314 row is Done, so its test lock has ended (`templates/TASK_GUIDE_template.md:82`; auto decision 5 cites line 80). The rename and the class docstring follow from it. The module docstring was left stale (P3-3).

### Checks run

- Verification command at the commit: `19 passed, 28 subtests passed`.
- 21 sensitive-path test files at the commit: `1 failed, 1445 passed, 384 subtests passed`; the failure is `tests/test_site_story.py::test_every_paragraph_item_cell_and_definition_of_the_old_page_is_on_docs` (not re-run on `main` by this review).
- Same two verification files against the `main` hook: `15 failed, 16 passed, 16 subtests passed`, so the tests are red before the fix.
- The 21 files with the suggested P1-1 line applied in a throwaway copy: `1 failed, 1445 passed, 384 subtests passed` (the same site failure).

Sensitive-path calls the hook did not ask about under `[admin]`: one Bash probe call of this review, whose command text names `infra/` paths (log `sensitive-admin-178aa641-43b1-4ee6-a5a8-dadbec8ab0eb.jsonl`).

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `.claude/hooks/tests/test_t319_predicted_backslash.py` (new, AC 1, 2, 3, 5, 6; AC 6 red before its fix: `FAILED (failures=1)`, the ask named `infra/**`); red before the fix at 2026-11-27T08:38:14Z: `13 failed, 3 passed, 6 subtests passed in 1.66s`; P1-1 red before its fix: 12 sub-cases of `test_ac4_a_backslash_folder_removed_by_dotdot_asks` silent (that run also had 2 failures from a full temp-disk quota) |
| Verification command run | ☑ pass | `python3 -m unittest test_t319_predicted_backslash test_t314_backslash_key` — `Ran 21 tests`, `OK` |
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
