# TASK_GUIDE — T397: Sensitive-path hook gaps left by the T382 reviews
**Date**: 2026-11-30
**Complexity Level**: C2
**Risk Level**: High
**Priority**: P2
**Assigned agent**: common-infrastructure (the owner writes the code: `.claude/hooks/` changes are the owner's, user 2026-11-30 [ticket])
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
7. Read `tasks/TASK_REVIEW_T382.md` round 2 (rows R2-1 to R2-6 and the `infra/..` note), on branch `fix/t382-silent-writes` until T382 merges

---

## Requirement (Pillar 1 — Adapt the requirement)

Board row (registered 2026-11-29 [admin] from `tasks/TASK_REVIEW_T382.md`): "a shell comment read as a commit message can hide `tee infra/main.tf:evil` behind a prediction (R2-1); `cd 'g\x' && rm -rf d` and `rm -r 'g/c\d>e'` stay silent (R2-2); extra prompts, a double folder walk and a vetoed path missing from the ask and `[admin]` log (R2-3 to R2-6); `echo z > infra/..:main.tf` is silent on `main`."

**Restated intent**:
> The sensitive-path hook (`.claude/hooks/pre_tool_sensitive_path.py`) asks on every write the T382 reviews showed it lets through in silence, and stops the extra prompts and the double walk those reviews found.

**Out of scope**:
- New shell spellings not named in T382 round 2.
- The sensitive list itself (`.claude/sensitive-paths.txt`, T387/T398).
- T378's disk-walk timing (its own task).

**Requirement Refs**: the sensitive-path PRD rows T382 covers (AC 4 and AC 6 of `tasks/TASK_GUIDE_T382.md`).

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [ ] Restated intent confirmed (Supervisor) — after T382 merges, re-read round 2: some rows may close with it
- [x] Domain terms align with `PROJECT_SPEC.md` glossary (prediction, ask, `[admin]` log)
- [x] Every Acceptance Criterion below traces to a line in the Requirement
- [ ] Requirement Refs checked against `PRD.md`

---

## Dependencies & Reachability

**Depends on**: T404
> Was T382, folded into T404 on 2026-11-30: the same file; round 2 line numbers refer to the T382 branch `fix/t382-silent-writes`.
**Entry point**: `pre_tool_sensitive_path.py`

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | With `infra/main.tf` predicted, `git commit -m x # -m"` newline `tee infra/main.tf:evil` newline `# "` asks; so do the `--message="` form and `git commit # -m "` | R2-1 |
| 2 | `cd 'g\x' && rm -rf d` (where `g\x/d` holds a `.pem`) asks; `rm -r 'g/c\d>e'` asks | R2-2 |
| 3 | The R2-3 commit-message spellings with a predicted file stay silent (`-am`, `-qm`, `--message=`, `--message `, a message with no blank). Narrowed 2026-12-02: a pipe on the same line after the heredoc still asks, a limit recorded in the hook header (Questions Log) | R2-3 |
| 4 | One folder tree is walked once: a link to a folder of 12,060 entries does not give "more than 20000 entries" | R2-4 |
| 5 | `mv a.txt config/ \` newline `2>/dev/null` with nothing sensitive in the move stays silent | R2-5 |
| 6 | `echo y > .env; tee infra/main.tf:evil` names both paths in the ask and in the `[admin]` log `paths` | R2-6 |
| 7 | `echo z > infra/..:main.tf` and `tee infra/..=x` ask | the `infra/..` note |
| 8 | Every T382 and T378 test still passes | negative: no regression |

---

## Evaluation & Acceptance

### Success Criteria (observable, pass/fail)

| # | Given (input/state) | Expect (output/behavior) | How it's checked |
|---|---------------------|--------------------------|------------------|
| 1 | each command of AC 1, 2, 6, 7 as hook input | `"ask"` decision with the path named | automated test (hook run as a subprocess) |
| 2 | each command of AC 3, 5 | no ask | automated test |
| 3 | AC 4's linked tree in a temp folder | no "more than 20000 entries" ask | automated test |

### Verification Command (exact, runnable)

```bash
python3 scripts/agent_ws.py run -- python3 -B -m pytest .claude/hooks/tests/ -k "sensitive or t382 or t397" -q -p no:cacheprovider
```

### Evidence

> Filled by the reviewer at Stage 4/5 in `tasks/TASK_REVIEW_T397.md`.

---

## Demonstration

> See `tasks/TASK_REVIEW_T397.md`.

---

## Approach

**Pattern reference**: `tasks/TASK_REVIEW_T382.md` round 2 "Fix" column — each row names its fix (e.g. R2-4: skip the `realpath` twin of a tree already walked; R2-5: drop a word that is only `\`).

**Vital slice**: AC 1, 2, 6 and 7 — the silent writes. They are the security half.
**Cut list**: R2-3 and R2-5 extra prompts may be recorded as limits in the hook header if a fix widens a silent path; the reviewer decides with the user.

Write each AC as a failing test first, on `main` after T382 merges. Fix one row at a time; run the whole sensitive suite after each.

---

## Edge Case Checklist

- [ ] A fix for an extra prompt (R2-3, R2-5) never makes a write silent that asked before
- [ ] A comment line in a `-m` message vs a real `#` comment in bash
- [ ] Pin-test pre-flight: the `Pre-existing pin tests` row below is filled before work starts
- [ ] Stale references: the hook header's "limits" list and `docs/claude-md/` text on the sensitive hook

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `.claude/hooks/pre_tool_sensitive_path.py` | the fixes |
| `.claude/hooks/tests/test_t397_sensitive_gaps.py` | new tests |
| Pre-existing pin tests | grep `.claude/hooks/tests/` for `pre_tool_sensitive_path` header text and size pins |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/settings*.json`, `.claude/sensitive-paths.txt` | the owner's |

---

## Test Plan

One parametrised test per AC row, hook run as a subprocess with a temp project; full `-k sensitive` suite.

---

## Completion Checklist

- [ ] Implementation done
- [ ] Self-review: `Skill({ skill: "code-review" })` run
- [ ] Security review: `Skill({ skill: "security-review" })` run (High risk)
- [ ] Tests written AND pass — output pasted into `tasks/TASK_REVIEW_T397.md` (Hard-Stop Gate 5)
- [ ] `Skill({ skill: "verify" })` run
- [ ] Supervisor notified: task ready for Stage 4 review

---

## Questions Log

- 2026-12-02 DEBATE AC 3 names "a pipe after the heredoc" as silent, but the shared `shell_data` reader keeps that body: keep the prompt, relax the shared reader, or add a second reader in this hook? → keep the prompt, record it in the hook header and narrow AC 3 (Advocate 1: keep the prompt; Advocate 2: keep the prompt; Advocate 3: keep the prompt, two spellings avoid it today) ⚠ decided for you — please review
