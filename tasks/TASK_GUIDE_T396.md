# TASK_GUIDE — T396: A Codex project receives its activated packs' skills
**Date**: 2026-11-30
**Complexity Level**: C2
**Risk Level**: Medium
**Priority**: P2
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
6. Read `memory/codebase-map.md` (C2)

---

## Requirement (Pillar 1 — Adapt the requirement)

Board row (registered 2026-11-29 [admin] from the T117 review, two advisers): "A Codex project never receives an activated pack's skills: Install, Reinstall and Update fill `.codex/skills/` from the fetched kit, not from the project's `skills/`." It carries T117's success criterion 7: "Codex projection now includes the pack skills if Codex is present". Also: "`packs/tech-lead/skills/architecture-docs/SKILL.md` is 8,818 bytes, over the 8 KB Codex cap."

**Restated intent**:
> After a pack is activated (its skills copied into the project's `skills/`), the next Install, Reinstall or Update puts those skills into `.codex/skills/` too, under the same rewrite and 8 KB cap as the kit's own skills.

**Out of scope**:
- Shortening `architecture-docs/SKILL.md` (pack content; the cap skips it with the existing named warning — T117 guide edge case accepts this).
- Projecting `packs/` itself: the catalog stays dormant (ADR-0002, T116); only activated copies in `skills/` reach Codex.
- Agents: Codex has no agent folder (MANIFEST comment, DDR-0007).
- The `select-packs` skill text (T117's branch, not on `main`).

**Requirement Refs**: T117 success criterion 7; ADR-0002 (dormant pack catalog).

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Restated intent confirmed to match the user's request (Supervisor, 2026-11-30: the board row and T117 criterion 7)
- [x] Domain terms align with `PROJECT_SPEC.md` glossary (Pack catalog, activate, projection)
- [x] Every Acceptance Criterion below traces to a line in the Requirement
- [x] Requirement Refs exist (T117 guide line 100, `docs/adr/0002-*`)

---

## Dependencies & Reachability

**Depends on**: T117 — only for the activation step that fills `skills/`; this fix works on any skill folder in the project's `skills/`, so it is built on `main` without T117. When T117 merges, its `select-packs` Step 5 sentence "A Codex project does not get an activated pack's skills yet" must go (whichever merges second removes it).
**Entry point**: `harness_project_manifest`

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | A Codex project with a skill folder in `skills/` that the kit does not ship (an activated pack skill) gets it in `.codex/skills/` on Update | "Install, Reinstall and Update fill `.codex/skills/` from the fetched kit" |
| 2 | The same on Reinstall | same |
| 3 | The projected copy gets the Codex `${CLAUDE_SKILL_DIR}` rewrite and the 8 KB cap: a project skill over the cap is skipped with the existing named warning, not truncated | "over the 8 KB Codex cap" |
| 4 | An inactive pack in `packs/` is still not projected | ADR-0002 |
| 5 | A kit skill is projected from the fetched kit, as today, even when the project's `skills/` holds an edited copy of it | no behaviour change for kit skills |
| 6 | A folder in `skills/` with no `SKILL.md` is not projected | negative |
| 7 | A Claude-only project is unchanged (no `.codex/` created) | negative |

---

## Evaluation & Acceptance

### Success Criteria (observable, pass/fail)

| # | Given (input/state) | Expect (output/behavior) | How it's checked |
|---|---------------------|--------------------------|------------------|
| 1 | Codex install, then `skills/pack-skill/SKILL.md` added, then Update | `.codex/skills/pack-skill/SKILL.md` exists | automated (`tests/test_t396_codex_pack_skills.sh`) |
| 2 | the same, Reinstall | the same | automated |
| 3 | a 9 KB project skill | absent from `.codex/skills/`, its name in a SKIPPED warning | automated |
| 4 | a skill that uses `${CLAUDE_SKILL_DIR}` | the copy names `skills/<name>` | automated |
| 5 | `packs/p/skills/dormant/` only | not in `.codex/skills/` | automated |
| 6 | `skills/not-a-skill/` with no `SKILL.md` | not in `.codex/skills/` | automated |

### Verification Command (exact, runnable)

```bash
bash tests/test_t396_codex_pack_skills.sh && bash tests/test_harness_projection.sh && bash tests/test_pack_catalog.sh
```

### Evidence

> Filled by the reviewer at Stage 4/5 in `tasks/TASK_REVIEW_T396.md`.

---

## Demonstration

> See `tasks/TASK_REVIEW_T396.md`.

---

## Approach

**Pattern reference**: `lib/harness-fetch.sh` `harness_project_manifest` — its per-skill copy, rewrite and cap block. Reuse it, do not copy it.

**Vital slice**: inside `harness_project_manifest`, for the `skills` entry, also project each folder of the target project's `skills/` that has a `SKILL.md` and is not in the fetched kit's `skills/`. One shared per-skill helper does the copy, rewrite and cap for both loops.
**Cut list**: shortening `architecture-docs` (skipped by the cap, named in a warning); a project skill whose name the kit also ships keeps the kit's copy in Codex (AC 5, today's rule); no new log or lock state.

Why inside `harness_project_manifest`: Install (`setup.sh` `install_harness_projections`) and Update/Reinstall (`lib/harness-update.sh` `reproject_harnesses`) both call it after the kit's files are on disk, so one change covers all three actions.

---

## Edge Case Checklist

- [ ] The project's `skills/` is the kit's source folder (same path): no double count
- [ ] A symlinked project skill is copied as files (`cp -RL`), not as a link that breaks in `.codex/skills/`
- [ ] A name with a space or glob character (word splitting)
- [ ] Pin-test pre-flight: the `Pre-existing pin tests` row below is filled before work starts
- [ ] Stale references: grep for "not from the project's `skills/`", "does not get an activated pack" in `README*`, `site/`, `docs/`, `AGENTS.md`, `skills/`

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `lib/harness-fetch.sh` | per-skill helper; the project-skill loop for the `skills` entry |
| `tests/test_t396_codex_pack_skills.sh` | new test |
| Pre-existing pin tests | `tests/test_harness_projection.sh` (projected item counts: "Projected N item(s)"), `tests/test_pack_catalog.sh` (SC2: packs never projected), `tests/test_manifest_exclusions.sh` — run all three; repoint a count only if a fixture holds a project-only skill |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/settings*.json`, `.claude/hooks/` | the owner's (user 2026-11-30) |
| `MANIFEST` | `packs` must carry no `codex=` pair (ADR-0002) |

---

## Test Plan

A POSIX-sh test in the `tests/test_harness_projection.sh` style: a local fixture kit, the real `setup.sh` via `file://`, a Codex-only install, then a project skill added and Update / Reinstall run. Mutation control: with the project loop removed, AC 1 must fail.

---

## Completion Checklist

- [ ] Implementation done
- [ ] Self-review: `Skill({ skill: "code-review" })` run
- [ ] Security review: `Skill({ skill: "security-review" })` run (Medium risk)
- [ ] Tests written AND pass — output pasted into `tasks/TASK_REVIEW_T396.md` (Hard-Stop Gate 5)
- [ ] `Skill({ skill: "verify" })` run
- [ ] Supervisor notified: task ready for Stage 4 review
