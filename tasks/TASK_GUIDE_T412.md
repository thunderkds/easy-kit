# TASK_GUIDE — T412: `scripts/publish_mirror.py` `build()` refuses a plan of 0 files
**Date**: 2026-12-12
**Complexity Level**: C1
**Risk Level**: Medium
**Priority**: P2
**Assigned agent**: common-infrastructure (the Supervisor implements; Gate 1)
**Agent guide**: `agents/common-infrastructure.md`

> Risk raised from Low (board row at registration) to Medium on 2026-12-12 when this guide was written: the build output is what the publish workflow commits to the **public** repo, so a wrong exit here can empty it (T406 itself was Risk High). Risk Medium puts the task on the extended track and adds `security-review` at Stage 4.

---

## Mandatory Startup (Do Not Skip)

Before writing any code:
1. Read `PROJECT_SPEC.md`
2. Read the memory slice in your spawn prompt (`<!-- memory-slice -->`). Read `memory/MEMORY.md` in full only if your work reaches a file, hook, skill or decision the slice does not cover
3. Read this file completely
4. Read `agents/common-infrastructure.md`
5. Note the **Complexity Level** above and apply the matching process (brainstorm / decompose / verify depth) from the Complexity matrix in your role guide
6. C1, one known file: `memory/codebase-map.md` not needed

---

## Requirement (Pillar 1 — Adapt the requirement)

Registered 2026-12-10 [ticket] from `tasks/TASK_REVIEW_T406.md` finding F13 (P3), owner: "Yes, commit on main". F13 verbatim:

> **F13 — P3 — a build that leaves no file is accepted.** `!.` (or a `!` set that covers every root) gives `wrote out (0 files)` with rc 0. This is not in the round-2 diff; it is the same family as F8 (a manifest that publishes something other than the owner meant). I did not run the workflow on an empty tree; if it commits that tree, the public repo is emptied. Consider refusing a plan of 0 files in `build()`.

Board row "Done when": a build whose plan holds 0 files fails with a named message and writes no stage folder, and a test proves it.

Confirmed on `main` at `21c60900`:
- `scripts/publish_mirror.py` `build(out)` calls `plan_files(conf, repo)`, then `tempfile.mkdtemp(prefix=".publish-mirror.", dir=parent)`, copies each planned file, renames the stage to `out` and prints `publish_mirror: wrote {out} ({len(plan)} files) for {conf['repo']}`. Nothing checks `len(plan)`.
- `main()` maps `MirrorError` to a `publish_mirror: <message>` line on stderr and exit 1.

**Restated intent**:
> When the manifest's rules leave no file to publish, `python3 scripts/publish_mirror.py build <out>` stops with exit 1 and a `publish_mirror:` message that says the plan is empty, before it makes any folder. The publish step therefore never hands an empty tree to the workflow that commits it to the public repo.

**Out of scope**:
- A minimum file count above 0, or any "too few files compared to last time" check.
- Changes to `templates/publish-mirror.yml`, the workflow, `setup.sh` or `PUBLISH_MANIFEST`.
- The `workflow` subcommand (`render_workflow()`).
- The stale comment at `tests/test_t406_kit_release.sh:148` (the other T406 follow-up; not registered as part of this ticket).

**Requirement Refs**: none in `PRD.md` (kit maintenance follow-up of T406; source is review finding F13).

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Restated intent confirmed to match the request (Supervisor, 2026-12-12: matches F13 and the row's "Done when")
- [x] Domain terms align with `docs/claude-md/publish-mirror.md` (manifest, `!` line, build, plan)
- [x] Every Acceptance Criterion below traces to a line in the Requirement
- [x] No `PRD.md` refs; AC cover F13 and the "Done when" in full

---

## Dependencies & Reachability

**Depends on**: T406

T406 supplies `scripts/publish_mirror.py` `build()` and `tests/test_t406_publish_mirror.py` (Done, merged at `d6902352`).

**Entry point**: `python3 scripts/publish_mirror.py build`

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | A manifest whose `!` line covers every root (e.g. `src` plus `!src`) makes `build <out>` exit 1, with stderr that holds `publish_mirror:` and the words `no file to publish` | F13: "`!.` ... gives `wrote out (0 files)` with rc 0"; Done when: "fails with a named message" |
| 2 | After that refused build, `<out>` does not exist and the parent folder holds no `.publish-mirror.*` stage folder | Done when: "writes no stage folder" |
| 3 | A root that holds only files the build skips (only untracked files, or only `__pycache__`/`.pyc`) also gives AC1 and AC2 | F13: "a `!` set that covers every root" — the same empty-plan result by another route |
| 4 | A manifest that leaves 1 or more files still builds as before: exit 0, `wrote ... (N files)`; every existing test in `tests/test_t406_publish_mirror.py` and `tests/test_t406_kit_release.sh` still passes | Out of scope: no change for a non-empty plan |

---

## Evaluation & Acceptance (How we know the agent worked correctly)

### Success Criteria (observable, pass/fail)

| # | Given (input/state) | Expect (output/behavior) | How it's checked |
|---|---------------------|--------------------------|------------------|
| 1 | Test repo, manifest `@repo acme/demo-public` + `src` + `!src` | rc 1; stderr has `publish_mirror:` and `no file to publish`; no `out`; no `.publish-mirror.*` in `tmp_path` | automated test |
| 2 | Test repo, manifest root `extra` whose files are all untracked | same as row 1 | automated test |
| 3 | Test repo, the normal manifest of `test_the_published_tree_equals_the_manifest_list` | unchanged: rc 0, same tree | existing automated test |
| 4 | The real repo: `python3 scripts/publish_mirror.py build <scratch>/out` from the main checkout | rc 0, `wrote ... (N files) for thunderkds/easy-kit` with N > 0 | real run |

### Verification Command (exact, runnable)

```bash
python3 -m pytest -q tests/test_t406_publish_mirror.py
bash tests/test_t406_kit_release.sh
```

### Evidence (filled by reviewer at Stage 4/5)

> **Moved.** Filled by the reviewer at Stage 4/5 in `tasks/TASK_REVIEW_T412.md`.

---

## Demonstration

> **Moved.** See `tasks/TASK_REVIEW_T412.md`.

---

## Approach

**Pattern reference**: `scripts/publish_mirror.py` `plan_files()` — the existing exclusion check `raise MirrorError(f"exclusion '!{ex}' matches no tracked file: fix or remove the line")` runs before any copy; imitate its fail-before-write order and message style. Tests: imitate `test_an_exclusion_that_matches_no_tracked_file_fails_the_build` (`make_repo`, `build`, `not out.exists()`) and the stage-folder assert at `test_a_link_to_a_file_the_publish_does_not_ship_fails_the_build`.

**Vital slice**: one check in `build()`, right after `plan = plan_files(conf, repo)` and before `os.makedirs(parent, ...)`/`tempfile.mkdtemp(...)`: `if not plan: raise MirrorError(...)`. A message such as `the manifest leaves no file to publish: check its paths and '!' lines (an empty tree would empty {conf['repo']})`.
**Cut list**:
- A check inside `plan_files()` (the empty plan is a build decision; `plan_files()` stays a pure planner).
- A doc change: `docs/claude-md/publish-mirror.md` lists no empty-plan behaviour today; add one line only if the stale-reference grep finds text that says an empty build succeeds.

Write the failing tests first (AC1–AC3), see them fail on `main` (today rc 0 and `wrote ... (0 files)`), then add the check.

---

## Edge Case Checklist

- [ ] The check runs before `os.makedirs(parent, exist_ok=True)` too, so a refused build does not create a missing parent folder
- [ ] `!.` with no path line: `read_manifest()` refuses it first (`lists no path to publish`), unchanged. F13's case is a path line plus `!.` (e.g. `src` + `!.`, or `.` + `!.`): it reaches the plan, so cover it in the AC1 test as a second parameter
- [ ] The existing-`out` and missing-manifest checks keep their order and messages
- [ ] Pin-test pre-flight: no test pins `0 files` or asserts success for an empty plan (grep 2026-12-12 of `tests/`, `.claude/hooks/tests/`, `docs/` found none); `tests/test_t406_kit_release.sh` builds the real repo (non-empty) — unchanged
- [ ] Stale references: grep `README*`, `site/`, `docs/claude-md/publish-mirror.md`, `RUNBOOK*`, the script docstring for text on what an empty build does

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `scripts/publish_mirror.py` | `build()`: refuse an empty plan with `MirrorError` before any folder is made |
| `tests/test_t406_publish_mirror.py` | new tests for AC1–AC3 (one parametrized test is fine) |
| `tasks/TASK_REVIEW_T412.md` | review and Evidence (Stage 4) |
| Pre-existing pin tests | None found (see Edge Case Checklist); `tests/test_t406_kit_release.sh` stays green |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `templates/publish-mirror.yml`, `.github/workflows/*` | out of scope; workflow behaviour unchanged |
| `PUBLISH_MANIFEST`, `MANIFEST` | the real publish list; not part of this fix |
| `setup.sh` | out of scope |
| `.claude/settings.json`, `.claude/hooks/*.py` | not part of this task |

---

## Test Plan

1. Red: add the AC1–AC3 tests to `tests/test_t406_publish_mirror.py`; run `python3 -m pytest -q tests/test_t406_publish_mirror.py` — the new tests fail (rc 0, `0 files`).
2. Green: add the check in `build()`; the same command passes in full.
3. `bash tests/test_t406_kit_release.sh` — all pass.
4. Full suite `python3 -m pytest -q tests .claude/hooks/tests`; compare failures with `main`.
5. Real run (Success Criteria row 4) into the scratchpad, never into the repo.

---

## Completion Checklist

- [ ] Implementation done
- [ ] Self-review: `Skill({ skill: "code-review" })` run
- [ ] Security review: `Skill({ skill: "security-review" })` run (Risk Medium)
- [ ] Lint passes
- [ ] Tests written AND pass — output pasted into `tasks/TASK_REVIEW_T412.md`'s Evidence table (Hard-Stop Gate 5)
- [ ] Auto verify run (`python3 .claude/hooks/stop_auto_verify.py --start T412`) — pass
- [ ] `memory/MEMORY.md` updated (if new patterns or feedback learned)
- [ ] Supervisor notified: task ready for Stage 4 review
