# TASK_GUIDE — T384: agent-ws keeps a crate's own target-dir inside the worktree, and `new` survives a `.cargo` file
**Date**: 2026-11-28
**Complexity Level**: C2
**Risk Level**: Medium
**Priority**: P2
**Assigned agent**: common-infrastructure (the Supervisor writes the code, DDR-0011)
**Agent guide**: `agents/common-infrastructure.md`

---

## Mandatory Startup (Do Not Skip)

1. Read `PROJECT_SPEC.md`
2. Read this file, then `docs/prd/PRD_agent-ws.md` (FR-001, FR-003) and `docs/agent-ws.md`
3. Read `agents/common-infrastructure.md`
4. Read `tasks/TASK_REVIEW_T379.md`, review round 3 findings 1 and 2

---

## Requirement (Pillar 1 — Adapt the requirement)

Board row T384: *"agent-ws, two cases left by the T379 review: `run` overrides a subfolder crate's
relative `target-dir`, so its build output can show as untracked; a repo that tracks `.cargo` as a
file crashes `new` and leaves a tmpfs build folder"*.

**Restated intent**:
> A project that names its own build folder inside the worktree keeps that folder under
> `agent-ws run`, so its `.gitignore` still covers the output. `agent-ws new` never crashes on a
> repo that tracks `.cargo` as a file, and leaves no tmpfs folder behind.

**Out of scope**:
- Sharing a build folder between worktrees, in any form (FR-001 forbids it).
- Cargo's `include` key, `--config` arguments and `build.build-dir`.
- The other T379 review findings.

**Requirement Refs**:
- FR-001: no two worktrees share one build folder; `rm` never loses work
- FR-003: a crate one folder down gets its own build folder

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Restated intent confirmed to match the request — auto (Supervisor)
- [x] Domain terms align with `PROJECT_SPEC.md`
- [x] Every Acceptance Criterion below traces to a line in the Requirement
- [x] All Requirement Refs exist in `docs/prd/PRD_agent-ws.md`

---

## Dependencies & Reachability

**Depends on**: T379 — the subfolder-crate path in `scripts/agent_ws.py`

**Entry point**: `def disk_target`

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | Crate one folder down whose own `.cargo` config sets a relative `target-dir` that stays inside the worktree: `run` from the crate folder gives that folder (resolved as cargo resolves it) | "overrides a subfolder crate's relative `target-dir`" |
| 2 | A `target-dir` that resolves outside the worktree (`../..`, an absolute shared path, a symlink that leads out) or to the worktree root itself is never used: `run` keeps its own folder | FR-001 |
| 3 | Two worktrees of one repo never get the same `CARGO_TARGET_DIR` | FR-001 |
| 4 | A config that cannot be read or parsed, or whose `target-dir` is not a string, changes nothing: `run` keeps its own folder and does not crash | FR-001 |
| 5 | A repo that tracks `.cargo` as a regular file: `new` exits 0, says the on-disk `target/` is kept, creates no tmpfs build folder, and `rm` then removes the worktree | "crashes `new` and leaves a tmpfs build folder" |
| 7 | A `target-dir` whose folder holds a tracked file (`.`, `src`, a folder above the crate) is never used: a later `cargo clean` there could delete source | FR-001 (`rm` never loses work) |
| 8 | A `target-dir` in a submodule (checked out or not) or another git repository is never used | FR-001, review round 1 |
| 9 | A folder that exists and that cargo did not make (no `CACHEDIR.TAG` with cargo's line) is never used; `run` names the folder and the reason on stderr; a cargo-made folder stays in use across builds and a clean | review round 1 |
| 10 | The tracked check ignores the caller's `GIT_*` variables | review round 1 |
| 6 | `docs/agent-ws.md` says what `run` now does with a crate's own `target-dir` | FR-003 |

---

## Evaluation & Acceptance

### Success Criteria (observable, pass/fail)

| # | Given (input/state) | Expect (output/behavior) | How it's checked |
|---|---------------------|--------------------------|------------------|
| 1 | `rust/.cargo/config.toml` with `target-dir = "out"`, `run` from `wt/rust` | `CARGO_TARGET_DIR` is `wt/rust/out` | automated test |
| 2 | `target-dir = "../../shared"` in two worktrees | each gets a folder inside itself | automated test |
| 3 | tracked file `.cargo` | `new` rc 0, tmpfs repo folder holds no build folder | automated test |

### Verification Command (exact, runnable)

```bash
python3 -m pytest .claude/hooks/tests/test_agent_ws_t384.py .claude/hooks/tests/test_agent_ws_t379.py .claude/hooks/tests/test_agent_ws_t345.py -q
```

### Evidence (filled by reviewer at Stage 4/5)

> Filled in `tasks/TASK_REVIEW_T384.md`.

---

## Demonstration

> See `tasks/TASK_REVIEW_T384.md`.

---

## Approach

**Pattern reference**: `scripts/agent_ws.py` `disk_target` and `setup_build_dir` — same refusal style, same "never write through it" rule.

**Vital slice**: `disk_target` reads the nearest cargo config from the current folder up to the worktree root, as cargo does; `setup_build_dir` treats a `.cargo` that is not a folder like a `.cargo` symlink.

**Cut list**: no `include` support; no `build.build-dir`; no change to the tmpfs path (a repo with its own config already has no tmpfs folder).

---

## Questions Log

- 2026-11-28 DEBATE what should `run` do with a crate's own relative `target-dir`? → use it only when the lease has no tmpfs folder and it resolves strictly inside the worktree to a folder with no tracked file; else today's folder (Advocate 1: honor it inside the worktree, and refuse a folder that holds a tracked file; Advocate 2: honor it inside the worktree, and refuse an empty value or a folder that holds a crate) ⚠ decided for you — please review (reports/question_T384_20261128T154840.html)
- 2026-11-28 DEBATE which rule decides that a configured build folder is safe to use? → inside the worktree, in no other git repository or submodule, no tracked file, and absent or made by cargo; else today's folder, said on stderr (Advocate 1: absent or cargo-tagged, plus a same-repo and gitlink check; Advocate 2: absent or cargo-tagged, no scan below the folder, an upward `.git` check optional) ⚠ decided for you — please review

---

## Edge Case Checklist

- [ ] Cargo reads `.cargo/config` before `.cargo/config.toml` when both exist
- [ ] A relative `target-dir` is relative to the folder that holds `.cargo`, not to the `.cargo` folder
- [ ] A nearer config with no `target-dir` does not hide a farther one
- [ ] A nearer config whose `target-dir` leads outside stops the search: the farther one is not used
- [ ] `run` from outside the crate folder reads only the configs cargo would read
- [ ] `tomllib` is absent before Python 3.11: keep the old folder
- [ ] Stale references: grep `docs/agent-ws.md` and `site/` for "wins over any"

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `scripts/agent_ws.py` | `disk_target` honors an inside `target-dir`; `.cargo` file guard |
| `docs/agent-ws.md` | The rule for a crate's own `target-dir` |
| `.claude/hooks/tests/test_agent_ws_t384.py` | New tests |
| Pre-existing pin tests | `test_agent_ws_t379.py` (subfolder cases, docs words) and `test_agent_ws_t345.py` (AC 18 shared folder): keep unchanged |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/hooks/pre_bash_block_unsafe_merge.py`, `docs/claude-md/tracks.md` | T205, held by another session |
| `.claude/hooks/pre_tool_sensitive_path.py` | T387, held by another session |

---

## Test Plan

New tests drive the real script on throwaway git repos, as `test_agent_ws_t345.py` does. Real run: one `new` → `run -- cargo build` → `rm` on a throwaway crate when cargo is present.

---

## Completion Checklist

- [ ] Implementation done
- [ ] Self-review: `Skill({ skill: "code-review" })` run
- [ ] Security review: `Skill({ skill: "security-review" })` run
- [ ] Tests written AND pass — output pasted into `tasks/TASK_REVIEW_T384.md`
- [ ] `verify` row written by the auto verify run
- [ ] UI Evidence rows ☐ N/A (no UI)
- [ ] `memory/MEMORY.md` updated if a new pattern was learned
