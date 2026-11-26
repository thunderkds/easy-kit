# TASK_GUIDE — T376: Under `[admin]` the sensitive-path hook stops asking about `.claude/state`, except the guard's controls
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

**User request (verbatim, 2026-11-26)**: "can we update following the tags, with the normal, it will ask but with teh admin tag, it will auto approve" — about the prompt `[hook:sensitive-path] This Bash call touches a sensitive path: .claude/state (pattern `.claude/state/**`)`.
**User scope choice (AskUserQuestion, 2026-11-26)**: "State folder only (Recommended)": under `[admin]`, `.claude/state/**` passes and gets a log line like any other sensitive path; `sensitive-approvals.json` and `sensitive-paths.txt` still ask.

**Restated intent**:
1. Without `[admin]` nothing changes: every `.claude/state` call asks.
2. Under `[admin]`, a `.claude/state/**` hit is treated like an ordinary sensitive hit (T371): a read passes with no log; a write gets no decision after one log line.
3. The guard's controls still ask under `[admin]`, a read included (T371 V1, unchanged):
   - any `sensitive-approvals.json*` file;
   - any `sensitive-paths.txt` file;
   - `.claude/state/pending/**` (Supervisor addition: the T314 recorder turns a pending file into a lasting approval, so it is an approvals control too).
4. A `.claude/state` write passes only for a named file: every form of the path is anchored under the project and lies under `.claude/state/`, outside `pending/`, and the path is not a folder. A write on the state folder, on `.claude`, or on a path outside the project (a symlink) still asks, because a folder walk or a `cd` can reach the controls by a name the hook does not see.

**Out of scope**: the T314 approve-once flow outside `[admin]`; `PROTECTED_PATTERNS` itself (the sub-agent sandbox profile reads it, `scripts/gen_sandbox_profile.py`); headless verify sessions; which paths are sensitive.

**Requirement Refs**: T146 (never `allow`), T314 (approvals, pending), T316 (the list protects itself), T371 (`[admin]` approve-and-log).

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Restated intent matches the request and the scope choice — Supervisor, 2026-11-26; the pending addition is reported to the user in the same reply
- [x] Domain terms align with the `PROJECT_SPEC.md` glossary (session tag, sensitive path: no new term)
- [x] Every Acceptance Criterion traces to a line of the Requirement

---

## Dependencies & Reachability

**Depends on**: T371, T375 (Done, merged).
**Entry point**: `.claude/hooks/pre_tool_sensitive_path.py` `main()` (PreToolUse hook on `Edit|Write|Bash`).

---

## Acceptance Criteria

1. Without `[admin]`: `cat .claude/state/foo.json`, a Write of `.claude/state/foo.json`, and `cd .claude && ls` ask.
2. Under `[admin]`: `cat .claude/state/foo.json` and `ls .claude/state` pass with no output and no log line.
3. Under `[admin]`: a Write of `.claude/state/foo.json` and `rm .claude/state/foo.json` get no decision and one log line each.
4. Under `[admin]` these still ask:
   - a Write of `.claude/state/sensitive-approvals.json`, `cat .claude/state/sensitive-approvals.json`;
   - a Write of `.claude/state/pending/x.json`, `cat .claude/state/pending/x.json`;
   - `rm -rf .claude/state` (a folder), `cd .claude && printf x > y` (a `cd` into `.claude`);
   - an Edit of `.claude/sensitive-paths.txt` (T371 AC4 unchanged).
5. Every earlier sensitive-path suite and `tests/test_subagent_sandbox_profile.py` pass unchanged, except the T371 AC4 docstring line that named `.claude/state/**`.

## Evaluation & Acceptance

### Success Criteria (observable, pass/fail)

| # | Given | Expect | How it's checked |
|---|-------|--------|------------------|
| 1 | no tag | ask | automated (`.claude/hooks/tests/test_t376_admin_state_folder.py`) |
| 2 | `[admin]`, state reads | no output, no log | automated (same file) |
| 3 | `[admin]`, named state file writes | no decision + one log line each | automated (same file) |
| 4 | `[admin]`, controls / folder / `cd` | ask | automated (same file) |
| 5 | older suites | pass | automated |

### Verification Command (exact, runnable)

```bash
python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t376_admin_state_folder.py .claude/hooks/tests/test_t371_admin_approval.py .claude/hooks/tests/test_t375_dequote_tokens.py .claude/hooks/tests/test_t374_folder_rule_followups.py .claude/hooks/tests/test_t363_folder_level.py .claude/hooks/tests/test_pre_tool_sensitive_path.py .claude/hooks/tests/test_t316_list_self_protect.py .claude/hooks/tests/test_t314_fix_round.py .claude/hooks/tests/test_t314_online_approval.py tests/test_subagent_sandbox_profile.py tests/test_tracks.py
```

### Evidence (filled by reviewer at Stage 4/5)

> Filled in `tasks/TASK_REVIEW_T376.md`.

---

## UI / Design Acceptance Criteria

No UI. ☐ N/A: a PreToolUse hook and doctrine text.

---

## Approach

**Pattern reference**: T371's `[admin]` branch in `main()`; `is_state_key` / `file_key` for the state-path tests.

**Vital slice**: one constant `ADMIN_ASK_PATTERNS` (the approvals names + the list name), one helper `admin_state_write_ok(path, forms, cwd)`, and the `[admin]` condition in `main()` judged on the full hits: a hit asks when its pattern is in `ADMIN_ASK_PATTERNS`, or it is a `.claude/state` hit under `pending/`, or (for a write) a `.claude/state` hit that `admin_state_write_ok` rejects.

**Cut list**: no change outside `[admin]`; no change to `PROTECTED_PATTERNS`; `cd .claude && <read>` still asks (`cd` is not in `READ_ONLY_COMMANDS`).

---

## Edge Case Checklist

- [x] A symlink in `.claude/state` that resolves outside the project: a floating form, so a write asks
- [x] `sensitive-approvals.json.bak` under the state folder: the approvals name pattern, asks
- [x] `rm -rf .claude/state` when the folder holds only `foo.json`: a folder, asks
- [x] Pin-test pre-flight: T371 AC4 still lists only controls (`.claude/sensitive-paths.txt`, `rm -rf .claude`, the approval file)
- [x] Stale references: the hook header (`[admin]` paragraph); `docs/claude-md/tracks.md` `### Admin tag`

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `.claude/hooks/pre_tool_sensitive_path.py` | `ADMIN_ASK_PATTERNS`, `admin_state_write_ok`, the `[admin]` condition, the header |
| `.claude/hooks/tests/test_t376_admin_state_folder.py` (new) | AC 1–4 |
| `.claude/hooks/tests/test_t371_admin_approval.py` | docstring line only |
| `docs/claude-md/tracks.md` | `### Admin tag`: the sensitive-path paragraph |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/settings.json` | the user's settings |
| `.claude/sensitive-paths.txt` | unchanged |
| `scripts/gen_sandbox_profile.py` | reads `PROTECTED_PATTERNS`, which stays unchanged |

---

## Test Plan

Test first: the new file fails on `main`. Then the change, the Verification Command, and the full suite compared with the `main` baseline.

---

## Completion Checklist

- [ ] Implementation done
- [ ] `code-review` run; `security-review` run
- [ ] Tests written AND pass — output in `tasks/TASK_REVIEW_T376.md` Evidence
- [ ] Auto verify pass
- [ ] `memory/` updated (if new patterns)
- [ ] Board current

---

## Questions Log

- 2026-11-26, Reviewer: T376 round 1 FAIL (P1-1 a link in the state folder to a control passed; P2-1 a shell-built part reached `pending/`; P3-1 `Pending/`). Fixed in round 2: any link on a state write asks; a state part outside `[A-Za-z0-9._/-]` asks; `pending` is matched in any case. Not fixed (P3): creating a link in the state folder is itself a logged write; a write through it then asks.
