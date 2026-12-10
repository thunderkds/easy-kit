# TASK_GUIDE — T351: Publish the kit from a separate release repo
**Date**: 2026-11-30
**Complexity Level**: C2
**Risk Level**: High
**Priority**: P1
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

Board row (registered 2026-11-24, user: "yes, should be"): "Publish the kit from a separate release repo: installs fetch only the kit, not this dev repo." Problem: `setup.sh` (`lib/harness-fetch.sh`, `git clone --depth 1`) and the plugin marketplace (`.claude-plugin/marketplace.json`, `source: ./plugin`) fetch the whole repo: 13.7 MB / 1074 tracked files to install the 2.7 MB of `MANIFEST` paths, and the dev records are public to every installer.

Owner's decision, 2026-11-30: "T351: yes, keep easy-kit as the release repo, dev stays here, CI adds one commit per release; after the work, block it on the push-token secret the owner will add."

**Restated intent**:
> A release build holds only what an install or a plugin install reads. A CI job publishes it to `thunderkds/easy-kit` as one ordinary commit per release. Installs keep the URL they use today. The dev repo keeps `tasks/`, `memory/`, `tests/`, `site/` and boards unchanged.

**Out of scope**:
- Rewriting `easy-kit`'s published history (destructive; the owner's call, not asked).
- Making this repo private.
- Changing `setup.sh`'s default URL or the marketplace `source` (they already name `easy-kit` / `./plugin`).
- Creating the push token or the repository secret (the owner's).
- Running the publish job: no push from this session (`origin` is the public repo).

**Requirement Refs**: the board row; `tasks/TASK_REVIEW_T351.md` (2026-11-29 reading, the owner's 2026-11-30 answer).

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Restated intent confirmed to match the user's request (Supervisor, 2026-11-30: the board row and the owner's "T351: yes")
- [x] Domain terms align with `PROJECT_SPEC.md` glossary (kit, `MANIFEST`, plugin, install)
- [x] Every Acceptance Criterion below traces to a line in the Requirement
- [x] Requirement Refs exist

---

## Dependencies & Reachability

**Depends on**: None
**Entry point**: `scripts/build_release.sh`

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | `sh scripts/build_release.sh <out>` writes a tree of the `MANIFEST` paths (minus `!` exclusions) plus `setup.sh`, `update.sh`, `lib/`, `CLAUDE.md`, `CLAUDE_LEGACY.md`, `.claude/settings.json`, `scripts/agent_ws.py`, `plugin/`, `.claude-plugin/`, `hooks/`, `README.md`, `LICENSE` | "installs fetch only the kit" |
| 2 | The tree holds no `tasks/`, `memory/`, `tests/`, `site/`, `docs/` outside `MANIFEST`'s `docs/claude-md`, `.github/`, `experiments/`, board files, `.claude/hooks/tests` | "dev records are public to every installer" |
| 3 | The tree holds no symlink: `plugin/`'s links are real files with the same bytes | the board row's open point "plugin symlinks resolved" |
| 4 | An install from the release tree (real `setup.sh`, `SUPERVISOR_REPO=file://…`) gives the same project files, byte for byte, as an install from the dev repo | installs keep working; the release is complete |
| 5 | `.github/workflows/release.yml` runs on a `v*` tag push or by hand, builds the tree, and adds one commit to `thunderkds/easy-kit` with the release files only (no force push, history kept) | "CI adds one commit per release" |
| 6 | Without the `EASY_KIT_RELEASE_TOKEN` secret the job fails with a message that names the secret, and pushes nothing | "block it on the push-token secret the owner will add" |
| 7 | A path `build_release.sh` cannot find fails the build (exit non-zero, named), never a partial tree | negative |

---

## Evaluation & Acceptance

### Success Criteria (observable, pass/fail)

| # | Given (input/state) | Expect (output/behavior) | How it's checked |
|---|---------------------|--------------------------|------------------|
| 1 | `build_release.sh` on this repo | AC 1-3 hold on the tree | automated (`tests/test_t351_release_build.sh`) |
| 2 | install from the tree vs install from the dev repo, Claude Code, no terminal | `diff -r` of the two projects is empty (`.git` and the lock's source line excepted, if any) | automated |
| 3 | a fixture whose `MANIFEST` names a missing path | exit non-zero, the path named, no tree | automated |
| 4 | the workflow file | parses as YAML; names the secret; no `--force`; pushes to `thunderkds/easy-kit` `main` only | automated (text checks) + reviewer read |

### Verification Command (exact, runnable)

```bash
bash tests/test_t351_release_build.sh && python3 tests/test_ci_wires_shell_suites.py
```

### Evidence

> Filled by the reviewer at Stage 4/5 in `tasks/TASK_REVIEW_T351.md`.

---

## Demonstration

> See `tasks/TASK_REVIEW_T351.md`.

---

## Approach

**Pattern reference**: `lib/harness-fetch.sh` `harness_manifest_path` (reads a `MANIFEST` line, skips `!` exclusions) and `tests/test_harness_projection.sh` (real `setup.sh` through `file://`).

**Vital slice**: the build script and the install-equivalence test (AC 1-4); the workflow is short and only runs once the owner adds the secret.
**Cut list**: release notes in the release commit (the tag message is enough); a dry-run mode for the workflow; pruning `README.md` dev links; checking an install of the plugin from the release tree (`claude plugin` needs a login; the tree check covers its files).

The build script copies with `cp -RL`, so links land as real files (ADR-0001). The workflow clones `easy-kit`, replaces its tree with the built tree (keeping `.git`), commits `Release <tag> (from <dev sha>)` and pushes `main`; no tag push, no force.

---

## Edge Case Checklist

- [ ] A `MANIFEST` line with a `codex=` destination column: only field 1 is the path
- [ ] A `!` exclusion inside a copied folder (`!.claude/hooks/tests`) is removed from the tree
- [ ] A release with no file change: no empty commit
- [ ] `plugin/` links that point outside `plugin/` resolve to the dev repo's files
- [ ] Pin-test pre-flight: the `Pre-existing pin tests` row below is filled before work starts
- [ ] Stale references: `RUNBOOK.md:11` says both remotes point at `easy-kit` (fix it); README install text

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `scripts/build_release.sh` | new: build the release tree |
| `.github/workflows/release.yml` | new: publish job |
| `.github/workflows/ci.yml` | run the new shell suite |
| `tests/test_t351_release_build.sh` | new test |
| `RUNBOOK.md` | the remotes line; how a release is published |
| Pre-existing pin tests | `tests/test_ci_wires_shell_suites.py` (every suite in `ci.yml`), `tests/test_t340_remove_unused_files.py` (new files must be referenced), `tests/test_readme_current.sh`; `scripts/validate.sh` |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/settings*.json`, `.claude/hooks/` | the owner's (2026-11-30) |
| `MANIFEST` | the install list stays as it is; the build reads it |

---

## Test Plan

A POSIX-sh suite: build the tree from this repo, check AC 1-3, run the real `setup.sh` from the tree and from the repo into two scratch projects and diff them, then a missing-path fixture. The workflow gets text checks; it is not run (no secret, and no push from this session).

---

## Completion Checklist

- [ ] Implementation done
- [ ] Self-review: `Skill({ skill: "code-review" })` run
- [ ] Security review: `Skill({ skill: "security-review" })` run (High risk: a token and a public push)
- [ ] Tests written AND pass — output pasted into `tasks/TASK_REVIEW_T351.md` (Hard-Stop Gate 5)
- [ ] `Skill({ skill: "verify" })` run
- [ ] Blocked on the owner's `EASY_KIT_RELEASE_TOKEN` secret
