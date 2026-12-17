# TASK_GUIDE — T430: handoff skill (hand the session to another one)
**Date**: 2026-12-16
**Complexity Level**: C1
**Risk Level**: Low
**Priority**: P2 · **Model**: `claude-sonnet-5-5` (session model: `python3 scripts/ticket_model.py pick`; the owner may override it)
**Assigned agent**: implementer
**Agent guide**: `agents/implementer.md`

---

## Mandatory Startup (Do Not Skip)

Before writing any code:
1. Read `PROJECT_SPEC.md`
2. Read the memory slice in your spawn prompt (`<!-- memory-slice -->`). Read `memory/MEMORY.md` in full only if your work reaches a file, hook, skill or decision the slice does not cover
3. Read this file completely
4. Read `agents/implementer.md`
5. Note the **Complexity Level** above and apply the matching process from the Complexity matrix in `agents/implementer.md`
6. **C2/C3 or multi-file tasks only**: read `memory/codebase-map.md`

---

## Requirement (Pillar 1 — Adapt the requirement)

Owner, 2026-12-16: "yes, let go" to registering `wait-what` and `handoff` from `mattpocock/skills`; then "yes, let go with this batch". Source: `skills/productivity/handoff/SKILL.md` in `github.com/mattpocock/skills`, MIT License, "Copyright (c) 2026 Matt Pocock". Its description: "Compact the current conversation into a handoff document for another agent to pick up." It writes a dated document to the OS temp dir (not the workspace), tells the next agent to re-check state (branches, PRs, issues) before acting, has a suggested-skills section, references artifacts by path instead of copying them, and redacts secrets and PII.

**Restated intent** (Supervisor's interpretation):
> The user types `/handoff` and the Supervisor writes one handoff document that a new session (or another window) can start from: what is in flight, what was decided and by whom, what waits on the owner, and where each fact lives (board row, TASK_GUIDE, branch, commit), so the next session re-checks live state instead of trusting the document.

**Out of scope**:
- Starting the next session, pushing or merging anything.
- Replacing `wake` (the next session still runs `wake`) or `compact-advisor`.

**Requirement Refs**: none in `PRD.md` (kit maintenance); board row T430.

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Restated intent confirmed to match the user's request (Supervisor)
- [x] Domain terms align with `PROJECT_SPEC.md` glossary
- [x] Every Acceptance Criterion below traces to a line in the Requirement
- [x] All Requirement Refs exist (board row T430)

---

## Dependencies & Reachability

**Depends on**: T429 — branch `feat/t430-handoff` is cut from `feat/t429-wait-what` (both edit the `AGENTS.md` stage index, the skill count, `site/docs.html` and the plugin skill list); `THIRD_PARTY_NOTICES.md` comes from T429 and already lists `handoff`
**Entry point**: `skills/handoff/SKILL.md`

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | `skills/handoff/SKILL.md` exists with frontmatter `name: handoff` and a `description` that says the user invokes it to hand the session to another one; user-invoked only (the kit's user-only frontmatter, as `self-review`) | "the user types `/handoff`" |
| 2 | The document has fixed sections: Goal; In flight (each item with its Task ID, branch, worktree path, last commit); Decisions (each with who decided and the owner's exact words when the owner did); Waiting on the owner; Next step; Suggested skills; Re-check first | "what is in flight, decided, waits" |
| 3 | The document points at the board row, TASK_GUIDE, branch and commit by path or hash instead of copying them, and tells the next session to run `wake` and re-check git and the board before acting; a relayed approval in it is never an approval (memory: relayed approvals do not bind) | "references by path", "re-check state" |
| 4 | The document is written outside the repo: the session scratchpad if one exists, else `$TMPDIR` or `/tmp`, named `handoff-<YYYY-MM-DD>-<short session id>.md`; the skill prints its full absolute path; it never writes secrets, tokens, `.env` values or personal data | "temp dir, not the workspace", "redacts secrets and PII" |
| 5 | The SKILL.md names its source (`mattpocock/skills`, MIT) and points at `THIRD_PARTY_NOTICES.md`; the skill is wired like every other kit skill (`AGENTS.md` stage index, cross-cutting; plugin skill list and pin tests; `site/docs.html` regenerated with `python3 scripts/gen_kit_explorer.py`); the full `tests/` suite passes | MIT condition, kit consistency |

---

## Evaluation & Acceptance (How we know the agent worked correctly)

### Success Criteria (observable, pass/fail)

| # | Given (input/state) | Expect (output/behavior) | How it's checked |
|---|---------------------|--------------------------|------------------|
| 1 | The repo after the change | SKILL.md frontmatter and body hold the AC 1–5 rules and section names | automated test |
| 2 | Full `tests/` suite | passes (the known live-board test excepted) | test run |

### Verification Command (exact, runnable)

```bash
python3 -m pytest -q -p no:cacheprovider tests/test_t430_handoff.py tests/test_plugin_names.py tests/test_agents_md_primary.py tests/test_site_content.py .claude/hooks/tests/test_skill_spec_conformance.py
```

### Evidence (filled by reviewer at Stage 4/5)

> **Moved.** Filled by the reviewer at Stage 4/5 in `tasks/TASK_REVIEW_T430.md`.

---

## Demonstration

> **Moved.** See `tasks/TASK_REVIEW_T430.md`.

---

## Approach

**Pattern reference**: `skills/wake/SKILL.md` (reads live state, fixed sections, a line cap); `templates/SESSION_REPORT_template.md` (session summary shape).
**Vital slice**: the SKILL.md with its fixed sections and the write-outside-the-repo rule.
**Cut list**: no script (the model writes the document); no automatic start of the next session.

Adapt, do not copy: write the body in the kit's own skill shape (Role, Karpathy commands, Workflow, Communication Protocol, as `write-better-skill` describes).

---

## Edge Case Checklist

- [ ] No scratchpad and no `$TMPDIR`: `/tmp`
- [ ] Several sessions on one day: the short session id keeps names apart
- [ ] An item whose state the session is unsure of is marked "unverified", never stated as fact
- [ ] Pin-test pre-flight: done (row below)
- [ ] Stale references: skill counts in `site/index.html`, README, docs

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `skills/handoff/SKILL.md` | new skill. The list is a starting guess: a file outside it may change with an `Outside the list: <file> — <reason>` line in the commit and report; an acceptance criterion may not change |
| `AGENTS.md` | stage index: add `handoff` to Cross-cutting |
| `site/docs.html`, `site/index.html` | regenerated / skill count |
| `tests/test_t430_handoff.py` | new tests, AC 1–5 |
| Pre-existing pin tests | `tests/test_plugin_names.py`, `tests/test_agents_md_primary.py`, `tests/test_site_content.py`, `tests/test_site_story.py`, `.claude/hooks/tests/test_skill_spec_conformance.py` — update by the rule each one states |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/hooks/*.py` | no hook leave |
| `THIRD_PARTY_NOTICES.md`, `skills/wait-what/` | T429 |
| `skills/delivery-report/` | T427 |

---

## Test Plan

`tests/test_t430_handoff.py`, written first (red), reading the SKILL.md: AC 1–5. Then the pin tests above and the full `tests/` suite.

---

## Completion Checklist

- [ ] Implementation done
- [ ] Tests written AND pass
- [ ] Auto verify run — `python3 .claude/hooks/stop_auto_verify.py --start T430`
- [ ] Supervisor notified: task ready for Stage 4 review
