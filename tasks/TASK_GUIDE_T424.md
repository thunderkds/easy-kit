# TASK_GUIDE — T424: keep-both resolver for a stopped merge of the board and the learnings file
**Date**: 2026-12-15
**Complexity Level**: C2
**Risk Level**: Medium
**Priority**: P1
**Assigned agent**: common-infrastructure (the Supervisor implements; Gate 1)
**Agent guide**: `agents/common-infrastructure.md`
**Track**: extended — Risk Medium; T415 slice 3 (slice D of `docs/brainstorming/BRAINSTORMING_LOG_T415.md` on `feat/t415-full-automation`); batch T426 (A), run in parallel with T425

> Branch `feat/t424-keep-both` from `upgrading`; merge into `upgrading` only (owner, 2026-12-13). Hook leave: the owner's
> "Allow for T413-T415" extends to T422-T425 (owner, 2026-12-14); add `T424` to `OWNER_ALLOWED_HOOK_TASKS` in
> `tests/test_t356_middle_track.py` in the first commit.

---

## Mandatory Startup (Do Not Skip)

Before writing any code:
1. Read `PROJECT_SPEC.md`
2. Read the memory slice in your spawn prompt (`<!-- memory-slice -->`). Read `memory/MEMORY.md` in full only if your work reaches a file, hook, skill or decision the slice does not cover
3. Read this file completely
4. Read `agents/common-infrastructure.md`
5. Note the **Complexity Level** above and apply the matching process from the Complexity matrix in your role guide
6. Read `tasks/TASK_GUIDE_T415.md` AC 6 and the plan's "Item 6" section (`git show feat/t415-full-automation:docs/brainstorming/BRAINSTORMING_LOG_T415.md`)

---

## Requirement (Pillar 1 — Adapt the requirement)

T415 AC 6: "When a merge stops on `PROJECT_KANBAN.md` or `memory/learnings.md`, `scripts/merge_keep_both.py` resolves it keeping both sides with no hand edit (board by task ID, learnings by entry, no duplicate row), proven by a test merge of two branches that each add a row or an entry (owner, 2026-12-14: resolver script, no `merge=` attribute)".

Owner's answer to plan question Q1 (`tasks/TASK_GUIDE_T415.md` Questions Log, 2026-12-14): "Resolver script (Recommended)". So: no `.gitattributes` `merge=` line and no `merge.*` config key. The T295 refusals (gate `ADMIN_ATTRIBUTE_PATTERN`, `_sets_a_driver`, the config allowlist) stay exactly as they are.

**Restated intent**: when a `git merge` stops with a conflict in `PROJECT_KANBAN.md` or `memory/learnings.md`, one command, `python3 scripts/merge_keep_both.py`, resolves those two files from the three index stages (`:1:` base, `:2:` ours, `:3:` theirs) keeping what each side added or moved, and stages each file it resolved fully. A real conflict (one row changed differently on both sides) is left for a person: exit 1, file untouched.

**Out of scope** (plan cut list): a merge driver or attribute (6-A, 6-C); stopping board edits on ticket branches (6-D); conflicts in `AUTHORISED_TASKS` / its pin (E6 (i): a hand resolve); running the resolver automatically from a hook; any gate change.

**Requirement Refs**: none in `PRD.md` (kit upgrade; source is T415 item 6 and E6).

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Restated intent confirmed to match the request (Supervisor, 2026-12-15: matches T415 AC 6 and the owner's Q1 answer)
- [x] Domain terms align with `PROJECT_SPEC.md` glossary (board, row, task ID, section)
- [x] Every Acceptance Criterion below traces to a line in the Requirement
- [x] No `PRD.md` refs

---

## Dependencies & Reachability

**Depends on**: none (slice D has no dependency in the plan's slice order). Branches from `upgrading` at `210c059a` or later.

**Entry point**: `python3 scripts/merge_keep_both.py` (run from the checkout whose merge stopped)

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | Two branches each add a different row at the same place of `PROJECT_KANBAN.md`; `git merge` stops; the resolver exits 0; the board holds both rows once each, in their sections, with no conflict marker; the file is staged | AC 6 "keeping both sides … by task ID … no duplicate row" |
| 2 | One side moves row X to another section (e.g. In Progress to Done); the other side adds row Y next to X: after the resolver, X stands only in its new section and Y is present once | AC 6 "no duplicate row"; T415 Edge Case "cannot duplicate a row moved between sections on both sides" |
| 3 | Both sides change the same row (same task ID) differently, or both move it to different sections: exit 1, a message names the task ID, `PROJECT_KANBAN.md` is left as git wrote it (markers kept) and is not staged | Requirement: "A real conflict … is left for a person" |
| 4 | Both sides change the `**Last updated**` line: the later date is kept | plan item 6: "`**Last updated**` takes the later date" |
| 5 | Two branches each add a bullet under the same heading of `memory/learnings.md`: after the resolver both bullets are present once each, in the heading's section, no marker; a bullet both branches added (identical text) is kept once; a bullet one branch adds that was already in the file before is not de-duplicated (owner Q213) | AC 6 "learnings by entry" |
| 6 | Run with no merge in progress, or when neither file is in conflict: exit 0 with a message that says nothing was resolved, and no file changes. A conflict in any other file is left alone and named | Requirement: "resolves those two files" |
| 7 | The change adds no `.gitattributes`, no `merge=` line and no `merge.*` config key; the T295 tests (`test_admin_repo_allowlist.py`) pass unchanged | owner Q1 "no `merge=` attribute" |
| 8 | `docs/claude-md/tracks.md` names the command where it describes a stopped update merge (`### Session tags` or the update-merge text of T422) | plan item 6 "Files: … tracks" |

---

## Evaluation & Acceptance (How we know the agent worked correctly)

### Success Criteria (observable, pass/fail)

| # | Given (input/state) | Expect (output/behavior) | How it's checked |
|---|---------------------|--------------------------|------------------|
| 1 | scratch repo; branch X adds a row and a learnings bullet; branch Y adds another row at the same place, moves a third row to Done, adds a bullet under the same heading; `git merge` stops | resolver exit 0; every row once in the right section; both bullets once; no marker; both files staged; `git commit` succeeds | automated test |
| 2 | the same, plus one row changed differently on both sides | exit 1; that task ID named; board left with markers, not staged | automated test |
| 3 | no merge in progress | exit 0, "nothing to resolve", no file changed | automated test |
| 4 | a real two-branch merge in a scratch copy of this repo's board and learnings files | resolver exit 0 and the result parses with the kit's own board reader (`find_kanban_section`) | automated test |

### Verification Command (exact, runnable)

```bash
python3 -B -m pytest -q -p no:cacheprovider tests/test_t424_keep_both.py
```

### Evidence (filled by reviewer at Stage 4/5)

> **Moved.** Filled in `tasks/TASK_REVIEW_T424.md`.

---

## Demonstration

> **Moved.** See `tasks/TASK_REVIEW_T424.md`.

---

## Approach

**Pattern reference**: the plan's 6-B text: three-way merge by task ID from the index stages (`git show :1:PROJECT_KANBAN.md` etc.); `git merge-file --union` for `memory/learnings.md` then a de-duplication of added bullets; `git add` only a fully resolved file. Read-only git calls plus one `git add` per resolved file; argv lists, no shell.

**Vital slice**: one script, two resolvers (board, learnings), one test file. A board row is a line that holds `**T<digits>**`; its key is that task ID; a section is the text under a `## ` heading. Lines that are not rows (headings, notes, the Blocked table) merge by plain three-way rule: same on both sides, or changed on one side only; else exit 1.

**Cut list**:
- Rows keyed by anything other than the task ID.
- Fuzzy matching of near-identical bullets (only exact duplicates are dropped).
- An auto-run of the resolver from a hook or from the close-out.

---

## Edge Case Checklist

- [ ] A row present on base and deleted on one side, unchanged on the other: deleted (one-side change); deleted on one side and changed on the other: exit 1
- [ ] The same new task ID added on both sides with the same text: kept once; with different text: exit 1
- [ ] A Blocked-table row (`| T147 | … |`) is keyed by its task ID too, separately from board rows
- [ ] CRLF line ends and a missing final newline are kept as they were on the current side
- [ ] The resolver never writes a file that is not in conflict, and never writes outside the checkout
- [ ] A merge stopped in a worktree (`.git` is a file): the stages are read from that worktree
- [ ] Pin-test pre-flight: grep `tests/`, `.claude/hooks/tests/` for `merge_keep_both` and `merge=union` before work starts; `test_admin_repo_allowlist.py:324` pins `merge=union` as refused — it must stay green
- [ ] Stale references: grep `docs/claude-md/tracks.md`, `site/`, `README.md` for text that says a board conflict is resolved by hand

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `scripts/merge_keep_both.py` | new: the resolver |
| `tests/test_t424_keep_both.py` | new: AC 1-8 |
| `docs/claude-md/tracks.md` | one sentence naming the command for a stopped update merge |
| `tests/test_t356_middle_track.py` | add `T424` to `OWNER_ALLOWED_HOOK_TASKS` (first commit) |
| `tasks/TASK_REVIEW_T424.md` | review, Evidence, Demonstration |
| Pre-existing pin tests | none expected; confirm by the pin-test grep above |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.gitattributes`, `.git/config` `merge.*` | owner Q1: no attribute, no driver |
| `.claude/hooks/pre_bash_block_unsafe_merge.py` | no gate change in this slice |
| `.claude/settings.json`, `.claude/settings.local.json` | owner-only |
| `main` (the branch) | merge target is `upgrading` only |

---

## Test Plan

1. Red: write `tests/test_t424_keep_both.py` (AC 1-7) first; run it — every test fails (no script).
2. Green: write `scripts/merge_keep_both.py`; the same command passes.
3. `python3 -B -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_admin_repo_allowlist.py` — unchanged and green (AC 7).
4. Full suites `tests` and `.claude/hooks/tests`; compare failures with `upgrading`.
5. Real run: a scratch clone of this repo, two branches that each add a board row, `git merge`, the resolver, `git commit`.

---

## Completion Checklist

- [ ] Implementation done
- [ ] Self-review: `Skill({ skill: "code-review" })` run
- [ ] Security review: `Skill({ skill: "security-review" })` run (Risk Medium)
- [ ] Lint passes
- [ ] Tests written AND pass — output pasted into `tasks/TASK_REVIEW_T424.md`'s Evidence table (Hard-Stop Gate 5)
- [ ] Auto verify run (`python3 .claude/hooks/stop_auto_verify.py --start T424`) — pass
- [ ] `memory/MEMORY.md` updated (if new patterns or feedback learned)
- [ ] Supervisor notified: task ready for Stage 4 review

---

## Questions Log

- 2026-12-14 Q1 (T415 plan, item 6 mechanism) → owner: "Resolver script (Recommended)" (`tasks/TASK_GUIDE_T415.md` Questions Log)
- 2026-12-15 T426 (A) → owner: T424 and T425 run in parallel, each with its own tests, reviewer and auto verify
- 2026-12-15 Q213 (owner): T424 review round 2 P2, AC 5 reading — "wording fix only": the identical bullet is one the other branch added, as the code reads it; no code change.
- 2026-12-15 Q215 (owner): T424 Stop-check items — "do what the Stop check asks, by the normal flow": add the `## Auto decisions` section with `Mode: auto`, run code-review and security-review as Skill calls on the current T424 commit, do the memory pass and write the `Memory:` line, then let the auto verify run.
