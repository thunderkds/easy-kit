# TASK_GUIDE — T407: No private repo name or home folder path in the published scripts
**Date**: 2026-12-01
**Complexity Level**: C1
**Risk Level**: Low
**Priority**: P1
**Track**: to sort at pickup (`docs/claude-md/tracks.md`)
**Assigned agent**: common-infrastructure
**Agent guide**: `agents/common-infrastructure.md`

---

## Mandatory Startup (Do Not Skip)

Before writing any code:
1. Read `PROJECT_SPEC.md`
2. Read the memory slice in your spawn prompt (`<!-- memory-slice -->`). Read `memory/MEMORY.md` in full only if your work reaches a file, hook, skill or decision the slice does not cover
3. Read this file completely
4. Read `agents/common-infrastructure.md`
5. Note the **Complexity Level** above and apply the matching process from the Complexity matrix in `agents/common-infrastructure.md`

---

## Requirement (Pillar 1 — Adapt the requirement)

Board row (registered 2026-12-01, owner: "make the memory_usage_report.py leak its own small ticket"; found by the T406 Debate, Advocate 2; `tasks/TASK_REVIEW_T406.md` decision 8): "Remove the private repo name and the local folder path from `scripts/memory_usage_report.py` and from its published copy under `plugin/scripts`; a test proves the published scripts hold no private repo name and no home folder path."

Facts checked on `main` at `d6902352`:
- `scripts/memory_usage_report.py:46` comment `/pets/wt-t063/...` (a local folder layout).
- `scripts/memory_usage_report.py:48` comment `/personal-agentic-claude/.claude/worktrees/t056/...` (private dev repo name).
- `scripts/memory_usage_report.py:112` code `if "personal-agentic-claude" in summary: return "main-checkout"` (private dev repo name, used as the main-checkout signal in `_locus`).
- `plugin/scripts` is a symlink to `../scripts`. `PUBLISH_MANIFEST` lists `scripts` and `plugin`, so the publish ships the file twice.
- `grep -rnI "personal-agentic-claude\|/home/\|easy-kit-dev\|hungnguyenhuu" scripts` finds only lines 48 and 112 today.
- `tests/test_repo_name.py` `ALLOWED` holds an entry `("scripts/memory_usage_report.py", OLD)` that excuses this file.

**Restated intent**:
> No file under `scripts/` (and so `plugin/scripts/`) names the private dev repo or a home folder path, `memory_usage_report.py` still tells a worktree record from a main-checkout record, and a test keeps it that way.

**Out of scope**: history files (`tasks/`, `memory/`, `docs/` findings), other published folders than `scripts/` and `plugin/scripts/`, the T406 publish code, the first `v*` tag (owner-only).

**Requirement Refs**: T406 (`PUBLISH_MANIFEST`, `tasks/TASK_REVIEW_T406.md` decision 8), T240 (`tests/test_repo_name.py`), T063 (`memory_usage_report.py`).

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Requirement restated from the board row
- [x] Domain terms align with `PROJECT_SPEC.md` glossary (publish mirror, manifest)
- [x] Acceptance Criteria below trace to the board row's "Done when"
- [x] Requirement Refs exist

---

## Dependencies & Reachability

**Depends on**: None
**Blocks**: T406's first public `v*` tag (owner, 2026-12-01)
**Entry point**: `python3 scripts/memory_usage_report.py` (`_locus`); the publish reads `scripts/` through `PUBLISH_MANIFEST`

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | No file under `scripts/` or `plugin/scripts/` holds `personal-agentic-claude` or `easy-kit-dev` | "no private repo name" |
| 2 | No file under `scripts/` or `plugin/scripts/` holds a home folder path (`/home/<user>/`, `/Users/<user>/`) or the local `/pets/` layout | "no home folder path" |
| 3 | A new test scans both `scripts/` and `plugin/scripts/` and fails when a planted file holds either a private repo name or a home folder path (negative case proven) | "a test ... fails on either one" |
| 4 | `memory_usage_report.py` still returns `main-checkout` for a record whose path is under the project root, and `worktree:<name>` for a worktree record, without the literal repo name | no behaviour loss |
| 5 | The `ALLOWED` entry for `scripts/memory_usage_report.py` in `tests/test_repo_name.py` is removed and that test still passes | the excuse goes with the leak |

---

## Evaluation & Acceptance

### Verification Command (exact, runnable)

```bash
python3 scripts/agent_ws.py run -- python3 -B -m pytest tests/test_t407_published_scripts_clean.py tests/test_repo_name.py .claude/hooks/tests/test_memory_usage_report.py -q -p no:cacheprovider
```

### Evidence

> Filled by the reviewer at Stage 4/5 in `tasks/TASK_REVIEW_T407.md`. UI design rows: ☐ N/A (no UI).

---

## Approach

**Pattern reference**: `scripts/memory_usage_report.py` already resolves its root from `$CLAUDE_PROJECT_DIR`, else `__file__` (module docstring, "Root resolution").

1. Test first: `tests/test_t407_published_scripts_clean.py` walks `scripts/` and `plugin/scripts/` (follow the symlink; skip `__pycache__`), and fails on the private names or a home folder regex. Add a negative test that runs the same check over a temp folder with a planted bad line.
2. Lines 46 and 48: replace the examples with generic ones (`/<parent>/wt-<task>/...`, `<repo>/.claude/worktrees/<task>/...`).
3. Line 112: replace the literal with the project root folder name (or path) taken from the root the script already resolves. Keep `_locus` output the same for real traces.
4. Remove the `ALLOWED` entry in `tests/test_repo_name.py`.

**Vital slice**: steps 1–3.
**Cut list**: a scan of all published folders (only `scripts/` and `plugin/scripts/` here); a check inside `publish_mirror.py build`.

---

## Edge Case Checklist

- [ ] Run from a worktree (`wt-T407`): the root folder name differs from the main checkout; the locus fixture must not depend on where the test runs (set `CLAUDE_PROJECT_DIR` in the test, or pass the root in)
- [ ] `.claude/hooks/tests/test_memory_usage_report.py:124` uses `/home/u/pets/personal-agentic-claude/...` as a main-checkout fixture. An edit under `.claude/hooks/` needs the owner's approval: ask before changing it, or keep it passing unchanged
- [ ] The home folder regex must not match the scanner's own pattern text (keep the test file outside `scripts/`)
- [ ] `.pyc` files under `scripts/__pycache__` are not published text; skip them

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `scripts/memory_usage_report.py` | comments 46, 48; `_locus` line 112 |
| `tests/test_t407_published_scripts_clean.py` | new test (AC 1–3) |
| `tests/test_repo_name.py` | remove the `ALLOWED` entry (AC 5) |
| `.claude/hooks/tests/test_memory_usage_report.py` | only if needed, with the owner's approval (AC 4) |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/settings*.json`, `.claude/hooks/*.py`, `.claude/hooks/lib/` | the owner's gates |
| `scripts/publish_mirror.py`, `PUBLISH_MANIFEST`, `MANIFEST` | T406, reviewed and merged |
| `docs/memory-usage-finding-2026-08-07.md`, `tasks/`, `memory/` | history |

---

## Completion Checklist

- [ ] Implementation done
- [ ] Self-review: `Skill({ skill: "code-review" })` run (extended track only)
- [ ] Tests written AND pass — output pasted into `tasks/TASK_REVIEW_T407.md` (Hard-Stop Gate 5)
- [ ] `Skill({ skill: "verify" })` run
- [ ] Board row updated (`Guide: tasks/TASK_GUIDE_T407.md`)
