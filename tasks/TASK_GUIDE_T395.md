# TASK_GUIDE — T395: Board setup refuses an API key in every form the checks missed
**Date**: 2026-11-30
**Complexity Level**: C1
**Risk Level**: Medium
**Priority**: P3
**Assigned agent**: common-infrastructure (the Supervisor writes the code, DDR-0011)
**Agent guide**: `agents/common-infrastructure.md`

---

## Mandatory Startup (Do Not Skip)

Before writing any code:
1. Read `PROJECT_SPEC.md`
2. Read the memory slice in your spawn prompt (`<!-- memory-slice -->`). Read `memory/MEMORY.md` in full only if your work reaches a file, hook, skill or decision the slice does not cover
3. Read this file completely
4. Read `agents/common-infrastructure.md`
5. Note the **Complexity Level** above and apply the matching process from the Complexity matrix in `agents/common-infrastructure.md`
6. **C2/C3 or multi-file tasks only**: read `memory/codebase-map.md` — skip: C1, one code file

---

## Requirement (Pillar 1 — Adapt the requirement)

Board row (registered 2026-11-29 [admin] from the T393 review and verify run, `tasks/TASK_REVIEW_T393.md`): "board setup still stores a key the checks miss: the name check reads the typed answer, so `lin_ api_…` is rebuilt in `board.json`; a key pasted without its `lin_api_` start is stored as team key or name and printed by `pull`; a `lin_oauth_` token typed as the name is stored; a very short `LINEAR_API_KEY` refuses ordinary names."

Rule chosen by the owner, 2026-11-30: **option B** — "match at 16+ characters, refuse a 32+ run in both answers, including a key pasted without its start".

**Restated intent**:
> `board_sync.py init` never writes an API key or token into `.claude/board.json`, in any spelling the user can type, and never refuses an ordinary name because `LINEAR_API_KEY` is very short.

**Out of scope**:
- The API-key connection path (its team key and name come from Linear, not from typing).
- `pull` output redaction (already redacts the set key).
- Any `.claude/hooks/` file (the owner's).

**Requirement Refs**: NFR-001 of the board PRD (`LINEAR_API_KEY` is never stored or printed).

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Restated intent confirmed to match the user's request (Supervisor, 2026-11-30: the board row and the owner's option B)
- [x] Domain terms align with `PROJECT_SPEC.md` glossary (board setup, `board.json`, team key)
- [x] Every Acceptance Criterion below traces to a line in the Requirement
- [x] NFR-001 is covered by AC 1-4

---

## Dependencies & Reachability

**Depends on**: T393 — the earlier key checks in `init` (merged)
**Entry point**: `python3 scripts/board_sync.py init`

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | A name whose stored form (`render.assignee_token`) holds `lin_api_` is refused, nothing written, the key not echoed: `lin_ api_…`, `lin_api​_…`, `lin _api_…` | "the name check reads the typed answer" |
| 2 | A name or team key that holds `lin_oauth_` (any case, stored form too) is refused | "a `lin_oauth_` token typed as the name is stored" |
| 3 | A set `LINEAR_API_KEY` of 16+ characters (after trimming) found in the typed or stored name or team key is refused; so is the key without its `lin_api_` start, when that part is 16+ characters | "16+", "including a key pasted without its start" |
| 4 | A run of 32+ letters and digits holding a digit in the stored name or the team key is refused, with or without `LINEAR_API_KEY` set | "refuse a 32+ run in both answers" |
| 5 | A `LINEAR_API_KEY` shorter than 16 characters refuses no name: `a`, `Sara`, blank, with the name "Sara Linh" | "a very short `LINEAR_API_KEY` refuses ordinary names" |
| 6 | Ordinary answers still work: team key `ENG`, names "Sara Linh", "Nguyễn Văn A", a 40-letter name with no digit | negative |

---

## Evaluation & Acceptance

### Success Criteria (observable, pass/fail)

| # | Given (input/state) | Expect (output/behavior) | How it's checked |
|---|---------------------|--------------------------|------------------|
| 1 | each AC 1-4 answer, MCP connection | exit 1, no `.claude/board.json`, the secret part not in stdout or stderr | automated (`tests/test_t395_key_checks.py`) |
| 2 | AC 5-6 answers | exit 0, `board.json` written with the expected `me` and `team_key` | automated |
| 3 | the real `python3 scripts/board_sync.py init` in a scratch project, answers piped | refuses a pasted key body; accepts `ENG` / "Sara Linh" | real run |

### Verification Command (exact, runnable)

```bash
python3 scripts/agent_ws.py run -- python3 -B -m pytest tests/test_t395_key_checks.py tests/test_board_init.py tests/test_t393_board_key_echo.py -q -p no:cacheprovider
```

### Evidence

> Filled by the reviewer at Stage 4/5 in `tasks/TASK_REVIEW_T395.md`.

---

## Demonstration

> See `tasks/TASK_REVIEW_T395.md`.

---

## Approach

**Pattern reference**: the T393 check in `init` (`API_KEY_PREFIX in name.casefold() or (key and key in name)`) — widen it into one helper.

**Vital slice**: one helper `_holds_secret(answer, key)` that reads the typed answer and its stored form, called for the MCP path's team key and name before anything is written.
**Cut list**: a 32+ run with no digit is allowed (a long name); entropy scoring; other token prefixes than `lin_api_` / `lin_oauth_`.

---

## Edge Case Checklist

- [ ] The refusal message never echoes the answer (T393)
- [ ] A key with spaces around it in the environment (trim before the 16 check)
- [ ] Unicode names keep working (`assignee_token` may drop letters; the check reads both forms)
- [ ] Pin-test pre-flight: the `Pre-existing pin tests` row below is filled before work starts
- [ ] Stale references: grep for the T393 limits note on a key pasted without its start (`docs/`, `tasks/TASK_REVIEW_T393.md` stays as history)

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `scripts/board_sync.py` | `_holds_secret` helper; used for the MCP team key and name |
| `tests/test_t395_key_checks.py` | tests for AC 1-6 |
| Pre-existing pin tests | `tests/test_board_init.py`, `tests/test_t393_board_key_echo.py` (the T393 message wording): run both, change no assertion |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/settings*.json`, `.claude/hooks/` | the owner's (2026-11-30) |

---

## Test Plan

Unit tests through `run_init` (scripted answers, no network), then one real run of `board_sync.py init` in a scratch project.

---

## Completion Checklist

- [ ] Implementation done
- [ ] Self-review: `Skill({ skill: "code-review" })` run
- [ ] Security review: `Skill({ skill: "security-review" })` run (Medium risk)
- [ ] Tests written AND pass — output pasted into `tasks/TASK_REVIEW_T395.md` (Hard-Stop Gate 5)
- [ ] `Skill({ skill: "verify" })` run
- [ ] Supervisor notified: task ready for Stage 4 review
