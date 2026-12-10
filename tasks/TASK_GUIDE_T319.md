# TASK_GUIDE — T319: a backslash never makes a path count as predicted
**Date**: 2026-11-27
**Complexity Level**: C1
**Risk Level**: High
**Priority**: P1
**Assigned agent**: common-infrastructure (the Supervisor writes it, Gate 1)
**Agent guide**: `agents/common-infrastructure.md`

---

## Mandatory Startup (Do Not Skip)

Read `PROJECT_SPEC.md`, this file, `agents/common-infrastructure.md`, and
`.claude/hooks/pre_tool_sensitive_path.py` (`path_forms`, `is_predicted`, `file_key`, `main`).

---

## Requirement (Pillar 1 — Adapt the requirement)

Board row, registered 2026-11-15 from the T314 security review: "Local-mode `path_forms` turns `\` into
`/` before `is_predicted`, so with a guide predicting `infra/main.tf`, a Write of
`infra/evil\..\main.tf` or `infra\main.tf` is silent and creates a new literal file in a sensitive folder;
build the predicted-path match from the path as the OS sees it".

**Restated intent**:
> The sensitive-path hook stays silent for a predicted file only when the call names that file. On Linux a
> backslash is part of a file name, so a path that holds one names a different file, and the hook asks.

**Out of scope**:
- Online board mode (T314 already decides it).
- How a guide's `## Files to Change (Predicted)` cells are read.
- The glob and disk-search code that T378 is changing.

**Requirement Refs**: none in `PRD.md` (kit hook fix); source is the board row.

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Restated intent confirmed — auto (Supervisor), 2026-11-27, under `[admin]`
- [x] Domain terms align with `PROJECT_SPEC.md` glossary
- [x] Every Acceptance Criterion below traces to a line in the Requirement
- [x] No Requirement Refs

---

## Dependencies & Reachability

**Depends on**: None

**Entry point**: `is_predicted`

---

## Acceptance Criteria

Local board mode, a guide that predicts `infra/main.tf`, `infra/**` sensitive.

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | A Write or Edit of `infra/evil\..\main.tf` or `infra\main.tf`, relative or absolute, asks | "is silent and creates a new literal file" |
| 2 | A Bash command that writes to the quoted path `infra/evil\..\main.tf` asks | same class, through Bash |
| 3 | A path whose literal name sits in a sensitive folder asks even when its `\` to `/` reading leaves that folder (`infra/a\..\..\notes.txt`) | "build the ... match from the path as the OS sees it" |
| 4 | Negative: every path that asked on `main` still asks | no weakening of the guard |
| 6 | When the two readings hit different patterns, the ask names the guard control or protected one | Debate (`## Questions Log`) |
| 7 | A Bash command that holds a backslash gets no predicted exemption (`inf'ra/\main'.tf` and four more spellings ask) | restated intent; Debate (`## Questions Log`) |
| 5 | Negative: a Write or Edit of the predicted `infra/main.tf`, relative or absolute, stays silent, and so does a Bash write of it with no backslash | the exemption keeps working |

---

## Evaluation & Acceptance (How we know the agent worked correctly)

### Success Criteria (observable, pass/fail)

| # | Given (input/state) | Expect (output/behavior) | How it's checked |
|---|---------------------|--------------------------|------------------|
| 1 | the paths of AC 1-3 | the hook answers `ask` | automated test, red on `main` first |
| 2 | the predicted path | no output | automated test |
| 3 | the existing sensitive-path tests | pass, except the one pin of the old behaviour, repointed | pytest |

### Verification Command (exact, runnable)

```bash
uv run -q --with pytest python3 -m pytest .claude/hooks/tests/test_t319_predicted_backslash.py .claude/hooks/tests/test_t314_backslash_key.py -q
```

---

## Approach

**Pattern reference**: `.claude/hooks/pre_tool_sensitive_path.py` `file_key` — "Built from the path as the
OS sees it: no `\\` rewrite", and a key with a `\` is never approvable.

**Vital slice**: the predicted exemption refuses a path with a literal backslash; pattern matching checks
the literal reading as well as the rewritten one (it only adds asks).
**Cut list**: Windows behaviour changes (the kit runs on Linux and macOS).

---

## Edge Case Checklist

- [ ] Union of both readings only adds asks (`matching_pattern`: any form with a verdict)
- [ ] `admin_must_ask` with the added literal forms asks no less
- [ ] A folder walk that meets a file name with a `\`
- [ ] Pin-test pre-flight: the `Pre-existing pin tests` row below is filled
- [ ] Stale references: grep `docs/claude-md/` and comments for "normalises `\`"

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `.claude/hooks/pre_tool_sensitive_path.py` | `path_forms`, the predicted check in `main` |
| `.claude/hooks/tests/test_t319_predicted_backslash.py` | new tests |
| `.claude/hooks/tests/test_t314_backslash_key.py` | repoint `test_local_predicted_guide_unchanged` |
| Pre-existing pin tests | `test_t314_backslash_key.py::test_local_predicted_guide_unchanged` pins the bug: repoint its two silent assertions to ask |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/settings.json` | holds uncommitted work |
| `docs/claude-md/tracks.md` | T380 (another session) owns it |

---

## Test Plan

Write the new tests first and see them fail on `main`. Then fix, then run every sensitive-path test file.

---

## Completion Checklist

- [ ] Implementation done
- [ ] Self-review: `Skill({ skill: "code-review" })` run
- [ ] Security review run
- [ ] Tests written AND pass — output in `tasks/TASK_REVIEW_T319.md`
- [ ] Auto verify run started

---

## Questions Log

- 2026-11-27 DEBATE How far must the backslash fix reach? → match both readings, exempt only a form with no backslash, protected pattern wins (Advocate 1: both readings, protected verdict wins; Advocate 2: both readings, protected verdict wins; Advocate 3: both readings, exempt on the literal one) ⚠ decided for you — please review (reports/question_T319_20261127T155807.html)
- 2026-11-27 DEBATE Should T319 also close the three writes that stay silent (quoted backslash, `$'…'` redirect, `link/../name`)? → close the quoted backslash here, the other two go to T382 (Advocate 1: close (a) now, whole command; Advocate 2: close (a) now, heredoc bodies ignored; Advocate 3: close none) ⚠ decided for you — please review (reports/question_T319_20261127T175444.html)
