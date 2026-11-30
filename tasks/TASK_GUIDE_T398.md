# TASK_GUIDE — T398: Only the sensitive-path list decides which paths ask
**Date**: 2026-11-29
**Complexity Level**: C2
**Risk Level**: High
**Priority**: P1
**Assigned agent**: common-infrastructure (the Supervisor implements, DDR-0011)
**Agent guide**: `agents/common-infrastructure.md`

---

## Mandatory Startup (Do Not Skip)

1. Read `PROJECT_SPEC.md`
2. Read the memory slice in your spawn prompt. Read `memory/MEMORY.md` in full only if your work reaches something the slice does not cover
3. Read this file completely
4. Read `agents/common-infrastructure.md`
5. Complexity C2: apply the matching process from the role guide
6. Read `memory/codebase-map.md`

---

## Requirement (Pillar 1 — Adapt the requirement)

User, 2026-11-29: "because I just want to sensitive in the sensitive paths config only, pre or any hook,
I do not know, should I care of them?", then "config only" in reply to this proposal: remove the extra
paths from the hook's code; add a `sensitive-paths.txt` line to the list, so an agent cannot edit the
list silently; the user may delete that line later.

**Restated intent**:
> The sensitive-path hook asks about a path only when a line of `.claude/sensitive-paths.txt` marks it.

**Out of scope**:
- The other lines of the shipped list (T387 changed them; merged into this branch).
- Which shell spellings and folder commands the hook reads (T378, T382, T397).
- The sandbox profile's denies (`templates/subagent-sandbox.settings.json`): it is not a prompt.
- Hook wiring in any `settings.json`.
- Other repos on this machine.

**Requirement Refs**: None — the project has no `PRD.md`.

### Requirement Fidelity Gate

- [x] Restated intent confirmed to match the user's request (user: "config only")
- [x] Domain terms align with `PROJECT_SPEC.md` glossary
- [x] Every Acceptance Criterion below traces to a line in the Requirement
- [x] All Requirement Refs exist (none)

---

## Dependencies & Reachability

**Depends on**: None
**Entry point**: `sensitive_hits` in `.claude/hooks/pre_tool_sensitive_path.py`

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | With a list that names none of them, an Edit, Write or Bash call on `.claude/state/**`, `sensitive-approvals.json*` or `sensitive-paths.txt` gets no ask. This holds for the `cd .claude` form too. | "config only" |
| 2 | The shipped list holds `sensitive-paths.txt`, `sensitive-approvals.json` and `sensitive-approvals.json.*`. With it, an edit of the list or of the approval file asks. | "add a line", so an agent cannot edit the list silently |
| 3 | With the shipped list, `.claude/state/other.txt` gets no ask. | user: "why it block with another one like .claude/state" |
| 4 | A listed control line keeps its old treatment: a guide prediction or an online approval never exempts it, and `[admin]`/`[ticket]` still ask. A listed `.claude/state/**` keeps the `cd .claude` rule. A later, broader line does not lower this treatment. | the proposal keeps the prompt on the list |
| 5 | A `!` line can un-mark each of these paths. | "config only" |
| 6 | The sandbox profile still denies Edit on the controls and adds no Read deny for them. | boundary: no change outside the prompt |

---

## Evaluation & Acceptance

### Success Criteria

| # | Given | Expect | How it's checked |
|---|-------|--------|------------------|
| 1 | list `.env` only; Edit `.claude/state/x`, `.claude/sensitive-paths.txt`, `sensitive-approvals.json` | no output | automated test |
| 2 | shipped list; Edit `.claude/sensitive-paths.txt` under a guide that predicts it | ask | automated test |
| 3 | shipped list; Write `.claude/state/other.txt` | no output | automated test |
| 4 | list with `.claude/state/**`; `cd .claude && rm -rf state` | ask | automated test |

### Verification Command

```bash
python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests tests/test_subagent_sandbox_profile.py && python3 scripts/gen_sandbox_profile.py --check
```

### Evidence

> Filled by the reviewer in `tasks/TASK_REVIEW_T398.md`.

---

## Approach

**Pattern reference**: `.claude/hooks/pre_tool_sensitive_path.py` `sensitive_hits` — keep the existing
verdict path; change only where patterns come from.

**Vital slice**: stop appending `PROTECTED_PATTERNS` to the project's list; add three lines to the shipped list.
**Cut list**:
- No warning on update for a project whose own list lacks the new lines.
- No `.claude/state/pending/**` line: a forged pending entry needs a future tool-use id.
- No change-log line: the site change log is written per release.

`PROTECTED_PATTERNS` and `ADMIN_ASK_PATTERNS` stay. They now say how a listed line is treated, not which
paths are marked. `scripts/gen_sandbox_profile.py` reads `PROTECTED_PATTERNS` and must skip those list
lines in its Read/Edit loop.

---

## Edge Case Checklist

- [ ] A project whose list lacks the new lines loses self-protection after an update: say so in docs and the report
- [ ] Online board mode with no approval-file line: an agent could write an approval with no ask: say so in docs
- [ ] A later, broader line that also matches a control path (`.claude/**`) must not lower its treatment
- [ ] An unreadable list still asks
- [ ] Pin-test pre-flight
- [ ] Stale references: grep for "always sensitive", "hard-coded", `PROTECTED_PATTERNS`

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `.claude/hooks/pre_tool_sensitive_path.py` | list-only marking; docstring and comments |
| `.claude/sensitive-paths.txt` | three lines and the header comment |
| `scripts/gen_sandbox_profile.py` | skip control lines in the Read/Edit loop |
| `docs/claude-md/tracks.md` | the "always sensitive" sentences |
| `skills/craft-spawn-prompt/references/sandbox.md` | wording |
| `.claude/hooks/tests/test_t398_config_only.py` | new tests |
| Pre-existing pin tests | `test_t314_*`, `test_t316_*`, `test_t371_*`, `test_t376_*`, `test_t377_*`: also `test_t319_*`, `test_t342_*`, `test_pre_tool_sensitive_path.py`, `tests/test_subagent_sandbox_profile.py`: a test that expects a prompt for a control adds the line to its fixture list. One assertion is reversed on purpose (AC 5): T316 `a negation does not unmark the list`. |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/settings.json` | holds another session's and the user's uncommitted wiring |
| `memory/` | Supervisor memory pass only |

---

## Test Plan

Write `test_t398_config_only.py` first and see it fail. Implement. Run the verification command. Probe the
real hook with stdin events.

---

## Completion Checklist

- [ ] Implementation done
- [ ] `code-review` run
- [ ] `security-review` run
- [ ] Tests written and pass, output in `tasks/TASK_REVIEW_T398.md`
- [ ] Auto verify run
- [ ] Memory pass
