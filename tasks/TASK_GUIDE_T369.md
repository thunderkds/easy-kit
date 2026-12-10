# TASK_GUIDE — T369: a repo slug that no remote change moves
**Date**: 2026-11-26
**Complexity Level**: C2
**Risk Level**: High
**Priority**: P2
**Assigned agent**: common-infrastructure (the Supervisor writes the code, DDR-0011)
**Agent guide**: `agents/common-infrastructure.md`

> This repo has no `docs/legacy/`: `PROJECT_SPEC.md` and `docs/claude-md/` are the source of truth.

---

## Mandatory Startup (Do Not Skip)

1. Read `PROJECT_SPEC.md`
2. Read the memory slice in your spawn prompt (`<!-- memory-slice -->`); `memory/MEMORY.md` in full only if the slice misses what your work reaches
3. Read this file completely
4. Read `agents/common-infrastructure.md`
5. Apply the C2 process from the Complexity matrix in your role guide

---

## Requirement (Pillar 1 — Adapt the requirement)

**Board row (2026-11-25, split out of T365 item 2)**: "The verify run-record and trace-anchor folder slug (`repo_slug`, `.claude/hooks/lib/trace_chain.py:61`) hashes `remote.origin.url` whatever `EASY_KIT_ADMIN_REMOTE` says, so renaming, removing or adding `origin` moves every earlier pass and anchor out of sight; pick a slug that no remote change moves, and a migration that keeps the existing records and anchors readable". User 2026-11-26: "no need, continue T369 [admin]".

**Direction** (brainstorming `docs/brainstorming/BRAINSTORMING_LOG_T369-stable-slug.md`, 3-Advocate Debate): Option A' — a write-once pin per checkout.

**Restated intent**:
1. A pin file `<anchors base>/pins/<sha256(realpath(root))[:16]>` holds the slug a checkout uses today (unchanged formula). `repo_slug(root)` returns the pin when it is valid, else the formula. So after the first pin, a remote rename, remove, add or set-url does not move the slug.
2. No migration: the pinned value is today's slug, so every existing anchor, verify record and admin log stays where it is.
3. Only code that writes a record creates the pin (`pin_slug(root)`): the trace anchor write (`post_tool_trace.py`, `subagent_stop_reviewer_done.py`), `verify_record.write_record`, and the `[admin]` log write. A reader never writes a pin.
4. A pin is write-once: it is never overwritten or repaired. A pin that is not a regular file, is a link, cannot be read, or does not match `<safe basename of root>-(<8 hex>|noremote)` is ignored, and the formula is used.
5. A pin write that fails (no absolute base, read-only folder) changes nothing: the formula is used, no error.

**Out of scope**: moving or renaming the checkout (it changes the pin key, and the slug, as today); sharing one slug across worktrees; bringing back records already split by an earlier `origin` change; `scripts/verify_trace.py` ROOT under a plugin install (Advocate 2 side note).

**Requirement Refs**: T148 (anchors), T321 (`EASY_KIT_ADMIN_REMOTE`), T371 (admin log), T365.

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Restated intent matches the board row — Supervisor, 2026-11-26; "a migration that keeps the existing records readable" is met by pinning today's value (no record moves)
- [x] Domain terms align with the `PROJECT_SPEC.md` glossary (anchor, verify record: no new term besides "pin")
- [x] Every Acceptance Criterion traces to a line of the Requirement

---

## Dependencies & Reachability

**Depends on**: T148, T321 (Done).
**Entry point**: `.claude/hooks/lib/trace_chain.py` `repo_slug` / `pin_slug`, called by the hooks above.

---

## Acceptance Criteria

1. In a git repo with `origin`, after `pin_slug(root)`: `git remote rename origin up`, `git remote remove`, `git remote add origin <other>` and `git remote set-url origin <other>` each leave `repo_slug(root)` unchanged and equal to the pre-change formula value.
2. A verify record written by `write_record` before a remote rename is read by `read_record` after it.
3. `repo_slug` alone (a reader) creates no pin file.
4. An existing invalid pin (bad form, wrong basename, a link) is ignored by `repo_slug` and not overwritten by `pin_slug`.
5. A main checkout and a worktree of it get separate pins, each equal to its own formula value (today's slugs).
6. Not a git repo: the pin is `<basename>-noremote`. A relative `CLAUDE_TRACE_ANCHOR_DIR`: no pin, no error, formula value.
7. Every existing test of the anchors, verify records and the admin log passes unchanged.

## Evaluation & Acceptance

### Success Criteria (observable, pass/fail)

| # | Given | Expect | How it's checked |
|---|-------|--------|------------------|
| 1 | pin, then remote change | slug unchanged | automated (`.claude/hooks/tests/test_t369_stable_slug.py`) |
| 2 | record, rename, read | record found | automated (same file) |
| 3 | reader only | no pin | automated |
| 4 | invalid pin | ignored, kept | automated |
| 5 | worktree | own pin | automated |
| 6 | no git, relative base | noremote / no pin | automated |
| 7 | older suites | pass | automated |

### Verification Command (exact, runnable)

```bash
python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t369_stable_slug.py .claude/hooks/tests/test_trace_chain.py .claude/hooks/tests/test_t377_ticket_tag.py .claude/hooks/tests/test_t376_admin_state_folder.py .claude/hooks/tests/test_t371_admin_approval.py .claude/hooks/tests/test_t317_fix_round.py .claude/hooks/tests/test_t341_reviewer_done.py tests/test_auto_verify.py
```

### Evidence (filled by reviewer at Stage 4/5)

> Filled in `tasks/TASK_REVIEW_T369.md`.

---

## UI / Design Acceptance Criteria

No UI. ☐ N/A: a hook library and its callers.

---

## Approach

**Pattern reference**: `verify_record.write_record` (temp file + atomic step).

**Vital slice**: `_pin_file`, `_read_pin`, `pin_slug` in `trace_chain.py`; `repo_slug` reads the pin; one `pin_slug(ROOT)` line before each of the four writers.

**Cut list**: no SessionStart pinning (the first write pins); no migration of old split folders; no change to the readers' path code; no `.claude/settings.json` change (the deny rules already cover the anchors base).

---

## Edge Case Checklist

- [ ] Two hooks pin at once: the pin is made with `os.link` from a temp file, so the second gets `FileExistsError` and keeps the first
- [ ] The pin key uses `realpath(root)`, but the pin is trusted only when its basename part equals the given root's basename: a symlinked `CLAUDE_PROJECT_DIR` with another name falls back to the formula (safe; its slug can still move on a remote change)
- [ ] `CLAUDE_TRACE_ANCHOR_DIR` (tests): the pin lives under that base
- [ ] `test_t317_fix_round.py:184` removes the override and calls a reader: no pin is written to the real home
- [ ] Pin-test pre-flight: `test_trace_chain.py:143` pins the `-noremote` slug form
- [ ] Stale references: `trace_chain.py` docstring ("`<repo-slug>` = …"), `docs/claude-md/tracks.md` where it states what moves the slug

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `.claude/hooks/lib/trace_chain.py` | pin read/write, `repo_slug`, docstring |
| `.claude/hooks/post_tool_trace.py` | `pin_slug(ROOT)` before the anchor write |
| `.claude/hooks/subagent_stop_reviewer_done.py` | `pin_slug(ROOT)` before the anchor write |
| `.claude/hooks/lib/verify_record.py` | `pin_slug(root)` in `write_record` |
| `.claude/hooks/pre_tool_sensitive_path.py` | `pin_slug(root)` before the admin log write |
| `.claude/hooks/tests/test_t369_stable_slug.py` (new) | AC 1–6 |
| `docs/claude-md/tracks.md` | only where it states what moves the slug |
| `docs/brainstorming/BRAINSTORMING_LOG_T369-stable-slug.md` (new) | brainstorming |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/settings.json` | the user's settings; deny rules already cover the pin folder |
| `.claude/hooks/pre_bash_block_unsafe_merge.py` | a reader; its path code is unchanged |
| `scripts/verify_trace.py` | a reader |

---

## Test Plan

Test first: the new file fails on `main` (a remote rename moves the slug; there is no `pin_slug`). Then the change, the Verification Command, and the full suite compared with the `main` baseline.

---

## Completion Checklist

- [ ] Implementation done
- [ ] `code-review` run; `security-review` run
- [ ] Tests written AND pass — output in `tasks/TASK_REVIEW_T369.md` Evidence
- [ ] Auto verify pass
- [ ] `memory/` updated (if new patterns)
- [ ] Board current

---

## Questions Log
