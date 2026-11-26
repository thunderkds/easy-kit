# TASK_REVIEW — T377: the `[ticket]` session tag gets the sensitive-path hook's `[admin]` rule

Reviewer: fresh-context, alone, from the repo only. Commit reviewed: `99a8088c3b7b113830f6dfbbedbc2a3907b3f53d` (diff `main...99a8088c`).
Skills run: `code-review`, `security-review` (Risk High). Scope (blast radius): `.claude/hooks/pre_tool_sensitive_path.py` (`admin_in_force`, `log_admin_approval`, the `[admin]` branch of `main()`, header), the new test file, the edited T371 test, `docs/claude-md/tracks.md`. Not touched and confirmed unchanged: `.claude/hooks/lib/auto_mode.py`, `pre_bash_block_unsafe_merge.py`, `.claude/settings.json`.

**Verdict: PASS — P0: 0, P1: 0, P2: 1, P3: 3.**

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `.claude/hooks/tests/test_t377_ticket_tag.py` (6 tests: AC 1 read, AC 1 write+log+note, AC 2 three controls, AC 3 `[stop]`, AC 3 `[auto]`, AC 4 admin tag) |
| Verification command run | ☑ pass | Reviewer, worktree at `99a8088c`: `289 passed, 319 subtests passed in 45.45s` (the guide's command, unchanged) |
| Negative cases hold | ☑ pass | New file run against `main`'s hook (archive of `main`'s `.claude/hooks`): `3 failed, 3 passed, 3 subtests passed in 0.85s`. The 3 failures are the `[ticket]` pass cases and the `tag: admin` field; the 3 passes are the cases that must keep asking (`[ticket]`+`[stop]`, `[auto]`, controls) |
| verify | ☐ pending | Written by the auto verify run, not by the reviewer |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | Only the hook's tag branch, its three tests and the doctrine paragraphs; the one tag reader and the merge gate are unchanged (diff stat: 4 files) |
| Full smoke suite still green (no regression) | ☐ not run | Reviewer did not run the whole repo suite; the change is local to one hook and its readers (`grep` finds `admin_in_force` / `sensitive-admin-` only in the hook, its tests, `tracks.md` and records) |
| **Companion score (easy-verifier)** | ☑ N/A | Not run. |
| **UI: Visual regression (diff or verdict pasted)** | ☑ N/A | No UI. |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ N/A | No UI. |
| **UI: Responsiveness at target viewports** | ☑ N/A | No UI. |

## Demonstration

**BEFORE**: `main`'s hook, new test file: `3 failed, 3 passed, 3 subtests passed`; under `[ticket]` a Write of `.env` asked.
**AFTER**: `99a8088c`: new file passes; verification command `289 passed, 319 subtests passed in 45.45s`.
**DELTA**: under `[ticket]` a read passes with no log, a write of a named sensitive file gets no decision after one log line with `"tag": "ticket"` and a `[ticket]` note; controls, `[stop]`, `[auto]` alone still ask.
**WITNESS**: this reviewer, fresh context, plus four extra probes (below).

Extra probes (own harness, subclassing `StateFolder`; all passed): one request `go [admin] [ticket]` gives `tag: ticket` (`[ticket]` wins, T317); `[admin]` then `[ticket]` in two requests gives `ticket`; `[ticket]` only inside a code span or a `>` quoted line asks; under `[ticket]` a Write of `.claude/state/pending/x.json` and `cat .claude/state/sensitive-appr*` ask.

## Findings

### P2-1 — `tracks.md` still says outside `[admin]` every sensitive call asks (docs, wrong now)
`docs/claude-md/tracks.md:661` (end of the `**Sensitive paths (T371, T377).**` paragraph, the one T377 edited): "Outside `[admin]` every sensitive call asks." That is false under `[ticket]`. The paragraph opens with `[admin]` or `[ticket]`, so the last sentence contradicts it. Fix: "Outside `[admin]` and `[ticket]`".

### P3-1 — Other stale references to `[admin]` only
- Hook header, `.claude/hooks/pre_tool_sensitive_path.py` lines 60-62: the sentence now begins "Under `[admin]` (T371), and under `[ticket]` the same" but goes on "when the session tag `[admin]` holds". Same for the log-line field list there and in `tracks.md` ("time, session, agent, task, tool, target, paths, patterns"): the new `tag` field is not listed.
- Test docstrings `test_t371_admin_approval.py:5` and `test_t376_admin_state_folder.py:5`: "Outside `[admin]` ..." (still true of the tests they head, which use no tag).

### P3-2 — Edge-case checklist items have no test
The guide's edge list names `[ticket]`+`[admin]` in one request and the `[admin]`-then-`[ticket]` switch. The T371 test that covered the switch (`("do it [admin]", "next [ticket]")` asks) was removed and nothing replaces it. Behaviour is right (probed, above); a pin test would keep it so.

### P3-3 — Variable `admin` now holds a tag name or None
`main()` keeps the name `admin` for `admin_in_force(event)`, which now returns `"admin"`, `"ticket"` or None (`reads = admin and only_reads(...)`). It works (None and strings are handled), but `tag` would read truer. Not required; cut list forbids renaming `admin_in_force`.

## Security review (Risk High)

- **Scope of the change in authority**: `[ticket]` now gets what `[admin]` got in T371/T376: a sensitive call (all four path families) gets no decision after a log line instead of an ask. The user asked for this; the Requirement states it, including the scope assumption. The hook still never emits `allow`; the normal permission flow applies. No finding, but note for the Supervisor: `[ticket]` is the more commonly used tag, so the unattended window for sensitive writes is now larger than before.
- **Controls kept**: `admin_must_ask` runs on the resolved tag branch unchanged; the approval file, `pending/**`, the list, links, shell-built state paths, a state folder write, a write after `cd .claude`, and a failed log line all still ask under `[ticket]` (AC 2 tests, probes).
- **Tag source**: only `auto_mode.session_request` (typed human request, outside code spans and quoted lines, honours `[stop]`, a later different tag and resume). Unchanged file. A `[ticket]` in a tool result or a sub-agent prompt cannot set it (reader's rule; not re-tested here).
- **Injection of the tag name into the log and note**: the value comes from the fixed set `("admin", "ticket")` only, so no attacker text reaches the log `decision` or the `additionalContext`.
- **Merge gate**: unchanged; `[ticket]` still merges nothing.
- **Log**: file name `sensitive-admin-<session>.jsonl` unchanged (cut list); the `tag` field tells the two apart. No new reader depends on the `decision` text (`grep`: only the hook and `test_t371_admin_approval.py:249`, which the diff keeps true for `admin`).
- No P0/P1 security finding.

## Code review notes

- Diff is small and surgical; matches the `admin_in_force` pattern; `log_admin_approval(..., tag="admin")` default keeps old callers valid.
- Tests reuse the T376 harness; the new file is red on `main` for the right reasons.
