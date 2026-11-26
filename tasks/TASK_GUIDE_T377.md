# TASK_GUIDE — T377: The `[ticket]` session tag gets the sensitive-path hook's `[admin]` rule
**Date**: 2026-11-26
**Complexity Level**: C2
**Risk Level**: High
**Priority**: P1
**Assigned agent**: common-infrastructure (the Supervisor writes the code, DDR-0011)
**Agent guide**: `agents/common-infrastructure.md`

> This repo has no `docs/legacy/`: `PROJECT_SPEC.md` and `docs/claude-md/` are the source of truth.

---

## Mandatory Startup (Do Not Skip)

1. Read `PROJECT_SPEC.md`
2. Read the memory slice in your spawn prompt (`<!-- memory-slice -->`); `memory/MEMORY.md` in full only if the slice misses what your work reaches
3. Read this file completely
4. Read `agents/common-infrastructure.md`
5. Apply the C2 process from the Complexity matrix in your role guide

---

## Requirement (Pillar 1 — Adapt the requirement)

**User request (verbatim, 2026-11-26)**: "let apply to the [ticket] tag also" — after the Supervisor explained what `[admin]` does in the sensitive-path hook (T371, T376).

**Restated intent**:
1. While the session tag `[ticket]` holds, `pre_tool_sensitive_path.py` behaves exactly as under `[admin]` (T371 + T376): a read passes with no log; any other sensitive call gets no decision after one log line; the guard's controls, links, shell-built state paths, a state folder write and a write after `cd .claude` still ask; a failed log line asks.
2. The scope is every sensitive path (`.env`, `secrets/`, `infra/`, `.claude/state`), as for `[admin]` (Supervisor assumption, stated to the user in the reply).
3. The log line and the `additionalContext` note name the tag in force (`[admin]` or `[ticket]`).
4. With no session tag, or after `[stop]`, every sensitive call asks, as before. `[auto]` alone gets nothing.

**Out of scope**: the merge gate (`[ticket]` still merges nothing); the tag reader `auto_mode.session_request`; which paths are sensitive.

**Requirement Refs**: T317 (session tags), T371, T376.

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Restated intent matches the request — Supervisor, 2026-11-26; the scope assumption (2) is stated to the user
- [x] Domain terms align with the `PROJECT_SPEC.md` glossary (session tag, sensitive path: no new term)
- [x] Every Acceptance Criterion traces to a line of the Requirement

---

## Dependencies & Reachability

**Depends on**: T371, T376 (Done, merged).
**Entry point**: `.claude/hooks/pre_tool_sensitive_path.py` `main()` (PreToolUse hook on `Edit|Write|Bash`).

---

## Acceptance Criteria

1. Under `[ticket]`: `cat config/.env` passes with no output and no log; a Write of `.env` and `rm .claude/state/foo.json` get no decision and one log line each, whose `tag` is `ticket`; the note names `[ticket]`.
2. Under `[ticket]`: a Write of `.claude/state/sensitive-approvals.json`, `cat .claude/state/pending/x.json` and an Edit of `.claude/sensitive-paths.txt` ask.
3. `[ticket]` then `[stop]`: a Write of `.env` asks. `[auto]` alone: a Write of `.env` asks.
4. Under `[admin]` the log line's `tag` is `admin`; every T371 and T376 test passes unchanged.

## Evaluation & Acceptance

### Success Criteria (observable, pass/fail)

| # | Given | Expect | How it's checked |
|---|-------|--------|------------------|
| 1 | `[ticket]`, reads / writes | silent / no decision + log with `tag: ticket` | automated (`.claude/hooks/tests/test_t377_ticket_tag.py`) |
| 2 | `[ticket]`, controls | ask | automated (same file) |
| 3 | `[ticket]` + `[stop]`, `[auto]` | ask | automated (same file) |
| 4 | `[admin]` | log `tag: admin`; older suites pass | automated |

### Verification Command (exact, runnable)

```bash
python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t377_ticket_tag.py .claude/hooks/tests/test_t376_admin_state_folder.py .claude/hooks/tests/test_t371_admin_approval.py .claude/hooks/tests/test_t375_dequote_tokens.py .claude/hooks/tests/test_t374_folder_rule_followups.py .claude/hooks/tests/test_t363_folder_level.py .claude/hooks/tests/test_pre_tool_sensitive_path.py .claude/hooks/tests/test_t316_list_self_protect.py .claude/hooks/tests/test_t314_fix_round.py .claude/hooks/tests/test_t314_online_approval.py tests/test_subagent_sandbox_profile.py tests/test_tracks.py
```

### Evidence (filled by reviewer at Stage 4/5)

> Filled in `tasks/TASK_REVIEW_T377.md`.

---

## UI / Design Acceptance Criteria

No UI. ☐ N/A: a PreToolUse hook and doctrine text.

---

## Approach

**Pattern reference**: `admin_in_force` (T371).

**Vital slice**: `admin_in_force` returns the tag in force (`"admin"`, `"ticket"`) or None; the log line gets a `tag` field; the decision text and the note name the tag.

**Cut list**: no rename of `admin_in_force` or the `sensitive-admin-<session>.jsonl` log name (other readers and tests use them); no change to the merge gate.

---

## Edge Case Checklist

- [ ] `[ticket]` and `[admin]` in one request: `[ticket]` wins (T317); the rule holds either way
- [ ] A `[ticket]` in a tool result or a sub-agent prompt does not count (the reader's rule)
- [ ] Pin-test pre-flight: `test_t371_admin_approval.py` may pin the decision text `not asked by the hook ([admin])`
- [ ] Stale references: the hook header; `docs/claude-md/tracks.md` `### Admin tag` and `### Session tags`

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `.claude/hooks/pre_tool_sensitive_path.py` | `admin_in_force`, the log line, the note, the header |
| `.claude/hooks/tests/test_t377_ticket_tag.py` (new) | AC 1–4 |
| `docs/claude-md/tracks.md` | `### Session tags`: one line; `### Admin tag` sensitive-path paragraph: names `[ticket]` |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/settings.json` | the user's settings |
| `.claude/hooks/lib/auto_mode.py` | the one tag reader, unchanged |
| `.claude/hooks/pre_bash_block_unsafe_merge.py` | the merge gate's tag rules are unchanged |

---

## Test Plan

Test first: the new file fails on `main`. Then the change, the Verification Command, and the full suite compared with the `main` baseline.

---

## Completion Checklist

- [ ] Implementation done
- [ ] `code-review` run; `security-review` run
- [ ] Tests written AND pass — output in `tasks/TASK_REVIEW_T377.md` Evidence
- [ ] Auto verify pass
- [ ] `memory/` updated (if new patterns)
- [ ] Board current

---

## Questions Log
