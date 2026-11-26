# TASK_REVIEW — T377: the `[ticket]` session tag gets the sensitive-path hook's `[admin]` rule

Reviewer: fresh context, alone, from the repo only. Commit reviewed: `99a8088c3b7b113830f6dfbbedbc2a3907b3f53d` (diff `main...99a8088c`, 4 files, +89 -14).
Skills run: `code-review`, `security-review` (Risk High). Scope (blast radius): `.claude/hooks/pre_tool_sensitive_path.py` (`admin_in_force`, `log_admin_approval`, the tag branch of `main()`, header), `.claude/hooks/tests/test_t377_ticket_tag.py` (new), the edited `test_t371_admin_approval.py`, `docs/claude-md/tracks.md`. Callers of `admin_in_force`, `sensitive-admin-` and `not asked by the hook` were grepped repo-wide: only the hook, its tests, `tracks.md` and old records. Unchanged and confirmed: `.claude/hooks/lib/auto_mode.py`, `pre_bash_block_unsafe_merge.py`, `.claude/settings.json`.

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `.claude/hooks/tests/test_t377_ticket_tag.py`: AC1 read (no output, no log), AC1 write + 2 log lines with `tag: ticket` + `[ticket]` note, AC2 three controls ask, AC3 `[ticket]`+`[stop]` asks, AC3 `[auto]` alone asks, AC4 `[admin]` logs `tag: admin`. Edited `test_t371_admin_approval.py::test_f3_auto_and_stop_are_not_admin` (the old `[ticket]` case is now in the new file) |
| Verification command run | ☑ pass | Worktree `wt-t377` at `99a8088c`, the guide's command unchanged: `289 passed, 319 subtests passed in 37.41s` |
| Negative cases hold | ☑ pass | `main`'s hook copied over the branch hook (`git diff --stat`: `.claude/hooks/pre_tool_sensitive_path.py | 21 +++---`), new file run: `3 failed, 3 passed, 3 subtests passed in 0.67s`. Failed: `UnderTicket::test_ac1_a_read_passes_with_no_log`, `UnderTicket::test_ac1_a_write_passes_and_is_logged_with_the_tag`, `UnderAdminTag::test_ac4_the_admin_log_line_names_admin`. Passed: controls, `[stop]`, `[auto]` (must keep asking). Hook restored with `git checkout`; tree clean after |
| verify | ☑ pass | auto-run by hook, session 241af357-8292-46d9-9c0f-422d8a0b44db, commit a19fd63815cbe0ccc8c6b7042377efddaf5c6443, log .claude/verify-runs/T377-a19fd63815cb.log — pass |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | Reviewed the hook's tag branch, its tests and the doctrine text; the tag reader and the merge gate are untouched. Skipped: the rest of the hook (folder walk, brace and dequote logic), not in the diff |
| Full smoke suite still green (no regression) | ☑ pass | `python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests tests`. Branch: `96 failed, 8274 passed, 7 skipped, 384 subtests passed in 587.99s`. `main` (`31578ac1`, clean detached worktree): `96 failed, 8268 passed, 7 skipped, 382 subtests passed in 594.28s`. `diff` of the sorted FAILED lists: identical (`SAME_FAILURES`). Failures are pre-existing (for example `tests/test_token_meter.py`, `test_memory_channel_and_budget.py::test_live_memory_md_is_within_budget_today` `assert 45106 <= 42000`); +6 passed = the 6 new tests |
| **Companion score (easy-verifier)** | ☑ N/A | Not run. |
| **UI: Visual regression (diff or verdict pasted)** | ☑ N/A | No UI. |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ N/A | No UI. |
| **UI: Responsiveness at target viewports** | ☑ N/A | No UI. |

## Demonstration

**BEFORE**: `main`'s hook, new test file: `3 failed, 3 passed, 3 subtests passed in 0.67s`; under `[ticket]` a Write of `.env` asked.
**AFTER**: `99a8088c`: the new file passes; verification command `289 passed, 319 subtests passed in 37.41s`. Fix round `31732c82`: `291 passed, 319 subtests passed in 33.75s` (+2 pin tests).
**DELTA**: under `[ticket]` a read passes with no log, and a write of a sensitive file gets no decision after one log line with `"tag": "ticket"` and a `[ticket]` note. Controls, `[stop]` and `[auto]` alone still ask.
**WITNESS**: this reviewer, fresh context, in `/home/hungnguyenhuu/workspace/pets/wt-t377`, 2026-11-26.

## Findings

Verdict: PASS. P0: 0, P1: 0, P2: 1, P3: 3.

### P2-1 — `tracks.md` still says "Outside `[admin]` every sensitive call asks"
`docs/claude-md/tracks.md:661`, end of the `**Sensitive paths (T371, T377).**` paragraph that T377 edited: "Outside `[admin]` every sensitive call asks." This is false under `[ticket]`, and the paragraph opens with "`[admin]` or `[ticket]`". Fix: "Outside `[admin]` and `[ticket]`". (The working tree of the worktree already carries this fix, uncommitted at review time; it is not in `99a8088c`.)

### P3-1 — Stale header and field list
Hook header (`pre_tool_sensitive_path.py` ~l.60): "Under `[admin]` (T371), and under `[ticket]` the same ... when the session tag `[admin]` holds". The field list (header and `tracks.md`) lacks the new `tag` field. Docstrings of `test_t371_admin_approval.py:5` and `test_t376_admin_state_folder.py:5` still say "Outside `[admin]`".

### P3-2 — No pin test for two guide edge cases
`[ticket]` and `[admin]` in one request, and `[admin]` then `[ticket]` in two requests. The old T371 case `("do it [admin]", "next [ticket]")` was removed and nothing replaces it. Reader behaviour makes `[ticket]` win (`auto_mode._session_scan`, T317), so the rule holds either way; a test would keep it so.

### P3-3 — Variable `admin` holds a tag name or None
`main()` keeps `admin = admin_in_force(event)` and `reads = admin and only_reads(...)`. It works (None and the two strings are handled) but `tag` would read truer. Renaming `admin_in_force` is cut by the guide; a local rename is optional.

## Security review (Risk High)

- **Authority widened, as requested.** `[ticket]` gets the T371/T376 rule: a sensitive call gets no decision after one log line, never `allow`. The user asked for it and the guide states the scope. Note for the Supervisor: `[ticket]` is a long, often unattended session, so the window for unprompted sensitive writes is now larger. No finding.
- **Controls kept.** `admin_must_ask` runs unchanged on the tag branch: the approval file, `.claude/state/pending/**`, the list, links, shell-built state paths, a state-folder write, a write after `cd .claude` and a failed log line still ask. AC 2 tests cover three of them; the older T371/T376 suites (green) cover the rest under `[admin]`, and the code path is the same for both tags.
- **Tag source.** Only `auto_mode.session_request` (typed human request, outside code spans and quoted lines, honours `[stop]`, a later different tag and resume); `auto_mode.py` is unchanged. `[auto]` alone gives `current = None`, so it asks (tested).
- **No injection into log or note.** The tag value is limited to `("admin", "ticket")` by `admin_in_force`, so no attacker text reaches `decision`, `tag` or `additionalContext`.
- **Merge gate** unchanged; `[ticket]` still merges nothing.
- **Log.** File name `sensitive-admin-<session>.jsonl` unchanged; the new `tag` field tells the tags apart. The `decision` text stays `not asked by the hook ([admin])` for admin, as `test_t371_admin_approval.py` pins.
- No P0 or P1 security finding.

## Code review notes

- The diff is small and surgical; it follows the `admin_in_force` pattern; the `tag="admin"` default keeps other callers valid.
- The new test file reuses the T376 harness and is red on `main` for the right reasons (see the Negative cases row).
- Note: at review time the worktree held uncommitted edits by someone else (hook header, tracks.md, two test docstrings) that fix P2-1 and P3-1. They are not part of the reviewed commit. This commit contains only this file.

---

# Round 2 — fix commit `31732c82d3f27c392b2b94e414ad90ca16d97d32`

Reviewer: fresh context, alone, from the repo only. Diff of the fix round: `git diff 99a8088c 31732c82` (5 files besides this record: hook header comment, 2 test docstrings, `test_t377_ticket_tag.py` +16, `tracks.md` ±3). Whole branch: `git diff main...31732c82`, 6 files. Skills run: `code-review`, `security-review` (Risk High), bounded to the same blast radius as round 1. The only change to `pre_tool_sensitive_path.py` in this round is the module docstring (2 lines); no executable line changed.

## Round 2 Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| Verification command run | ☑ pass | Worktree `wt-t377` at `31732c82`, tree clean, the guide's command unchanged: `291 passed, 319 subtests passed in 33.75s` (round 1: 289 passed; +2 = the two new pin tests) |
| New tests cover the round 1 gaps | ☑ pass | `AdminAndTicketInOneRequest::test_ticket_wins_and_the_rule_holds` (`[admin] [ticket]` in one request: Write of `.env` approved, log `tag` is `["ticket"]`) and `AdminThenTicket::test_the_later_tag_is_in_force` (`[admin]` then `[ticket]` in two requests: same). Both assert the tag, so a reader change that made `[admin]` win would fail them |
| Round 1 findings closed | ☑ pass | P2-1: `tracks.md:661` now reads "Outside `[admin]` and `[ticket]` every sensitive call asks". P3-1: hook header reads "the session tag `[admin]` or `[ticket]` holds" and lists `tag`; `tracks.md:653` lists `tag`; the T371 and T376 test docstrings say "Outside `[admin]` and `[ticket]` (T377)". `grep` for the old wording in the hook, `tracks.md` and `test_t37*.py`: no stale hit. P3-2: the two pin tests above |
| Full smoke suite | ☑ pass (not re-run) | Round 1 full-suite result still stands: the fix round changes no executable hook line, only a docstring, two test docstrings, two added tests and doctrine text. Verification command above is green |
| `auto_mode.py`, merge gate, `.claude/settings.json` untouched | ☑ pass | `git diff main...31732c82 --stat` lists only the hook, 3 test files, `tracks.md` and this record |

## Round 2 Findings

Verdict: PASS. P0: 0, P1: 0, P2: 0, P3: 1.

### P3-3 (carried from round 1, optional, unchanged) — Variable `admin` holds a tag name or None
`pre_tool_sensitive_path.py:1033`: `admin = admin_in_force(event)  # T377: "admin" or "ticket", else None`. The comment now says what the value is, so the confusion is smaller. A local rename to `tag` is optional; `admin_in_force` is not renamed by guide cut.

No new finding. Security review (Risk High) re-run on the delta: no executable change, so the round 1 conclusions hold (no `allow`, controls still ask, tag only from `auto_mode.session_request`, tag value limited to `admin`/`ticket`, merge gate unchanged). The new tests add a pin on tag precedence, which is a control on which tag the log names; no widening of authority.

## Auto decisions

Mode: auto
1. Continued T377 (In Progress, this board's only In Progress row) before any Todo row — RULE: `docs/claude-md/tracks.md` `### Session tags` (one ticket at a time); the user's request "continue run the next tasks [admin]" (2026-11-26, session 01bd1b32)
2. Track extended — RULE: `AGENTS.md` § Tracks (Risk High, C2)
3. The Supervisor wrote the code test first; fresh `Reviewer: T377` spawns, round 1 on `99a8088c`, round 2 on `31732c82` — RULE: `docs/claude-md/pipeline-stages.md:198` "on the extended track the Supervisor writes the code itself"
4. Two round-1 reviewer reports exist (`a06cb042`, then `f7f85686`, which replaced it); both PASS with the same findings, and `f7f85686` is the kept record — FACT: tasks/TASK_REVIEW_T377.md:15 "| Full smoke suite still green (no regression) | ☑ pass |"
5. Fixed round-1 P2-1, P3-1 and P3-2 in `31732c82`; left P3-3 (rename of the `admin` variable) — RULE: tasks/TASK_GUIDE_T377.md:94 "**Cut list**: no rename of `admin_in_force`"
6. The Demonstration BEFORE was taken after the implementation commit, by running the new test file against the unchanged `main` code — FACT: tasks/TASK_REVIEW_T377.md:23 "**BEFORE**: `main`'s hook, new test file: `3 failed, 3 passed, 3 subtests passed in 0.67s`"
7. The 96 full-suite failures are not from T377: the sorted FAILED lists on the branch and on `main` 31578ac1 are identical — FACT: tasks/TASK_REVIEW_T377.md:15 "| Full smoke suite still green (no regression) | ☑ pass |"
8. Scope of the `[ticket]` rule: every sensitive path (`.env`, `secrets/`, `infra/`, `.claude/state`), as for `[admin]`, kept as the branch has it — DEBATED: Advocate 1: keep all paths, and ask the user one question as T376 did, "All sensitive paths, same as [admin]" recommended;, Advocate 2: keep all paths, because T317 defines `[ticket]` as "no need my actions" and the tags differ only in the merge gate, with one line asking the user to confirm;, Advocate 3 (smallest safe thing): keep the branch unchanged, because narrowing adds a per-tag path policy nobody asked for, with one yes/no question before the merge. All three agree: full scope, and an explicit user yes before the merge, because the scope is a Supervisor assumption (guide line 29) and no confirmation is on record. The merge waits for that answer ⚠ decided for you — please review
Checks: tests — red first on `main` code `3 failed, 3 passed, 3 subtests passed in 0.76s`; guide Verification Command `289 passed, 319 subtests passed` (Supervisor, `99a8088c`), `291 passed, 319 subtests passed in 33.75s` (Reviewer round 2, `31732c82`); full suite `96 failed, 8274 passed` on the branch and `96 failed, 8268 passed` on `main`, identical FAILED lists (Reviewer round 1); reviews: `Reviewer: T377` round 1 PASS (P2 1, P3 3), round 2 PASS (P3 1); `security-review` by both rounds, no P0 or P1
Memory: memory/decisions.md — T377 entry (hot index not extended: MEMORY.md is over its budget, `45106 <= 42000` fails on `main`)
Sensitive-path log: under `[admin]` the hook did not ask about two Bash calls of this run that named `.env` paths (the Supervisor's BEFORE note written to the scratchpad; Advocate 2's read-only `git diff --stat`), logged to `sensitive-admin-01bd1b32-1ab0-408f-8dc2-02b4c1ec646d.jsonl`
Not done: merge and push — wait for the user's yes on the scope (decision 8); auto verify: ☑ pass (session 241af357-8292-46d9-9c0f-422d8a0b44db, commit a19fd63815cbe0ccc8c6b7042377efddaf5c6443, log .claude/verify-runs/T377-a19fd63815cb.log); P3-3 rename (cut list); the 96 failures already on `main` (not registered as a task in this run)
