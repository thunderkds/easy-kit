# TASK_REVIEW — T424: keep-both resolver for a stopped merge of the board and the learnings file

> Sibling of `tasks/TASK_GUIDE_T424.md`. Everything here is **filled by the reviewer at Stage
> 4/5** — it is deliberately NOT in the guide, because the implementing agent re-reads the guide on
> every turn and never fills these two sections.
>
> Consumers resolve each section **guide first, this file second** (`.claude/hooks/lib/guide_sections.py`):
> a legacy guide that still carries these sections inline keeps working unchanged, and a stray
> review file can never override an inline section.

---

<!-- Optional: the final report, only for a task run in auto mode (the user's `[auto]` or `[admin]` tag; with `[admin]`, the `Not done:` line names `merge (admin: after the auto verify pass)`,
`docs/claude-md/tracks.md` `## Auto mode`). To use it, copy the block below out of this comment, to this
place, and replace every <...>. Keep `Mode: auto` as its first line, exactly as written: T182's hook reads
it. Write it to this file before the run ends; the chat message is a copy, not the report. The same
block is the Supervisor's final chat message. It is not the `delivery-report` page and not
Evidence. A taste decision (what the user wants) also ends with the flag. Write `DEBATED` only when ≥2
Advocate `Agent` calls ran for that question, naming each Advocate's option. A decision with no Advocates is
labelled `RULE`, `FACT` or `SAFER OPTION`, never `DEBATED`. A decision flagged `⚠ decided for you` is a choice, and is never labelled `FACT`. A
safety action a rule requires (for example the backup before a delete) is `RULE` without the flag.
At Risk Medium or High, a `RULE:` counts only when it names a written rule (`path:line`,
`path § <heading>`, or `docs/claude-md/tracks.md` `### <section>`), and a `FACT:` needs a Citation
(`path:line "quoted text"`); without one it is a choice and must be `DEBATED`. Good: `2. backed up the CSV
— RULE: `docs/claude-md/tracks.md` `### Stops that stay``. Bad: `1. kept recurring.csv — RULE: Surgical Changes`.
`Memory:` records the diff-driven memory pass you run before you stop: each entry written, or `nothing new`.
After an auto verify pass the hook, never you, adds `Closed: row moved to Done <date> — …` and moves the row,
or adds `Paused: done not moved — <reason>`. It moves the row only when this block holds `Mode: auto`, a
numbered decision, `Checks:`, `Memory:`, the `Not done:` auto verify slot with its result, and `Not done:`
naming the merge — no `<...>` left (`docs/claude-md/tracks.md` `### Auto close-out`).
With `/verify (yours)`, your pass goes in the `verify` row below: Result `☑ pass`, Notes `/verify by the user, session <id>, commit <sha>`.

-->

## Auto decisions

Mode: auto
1. AC 5 reworded to the code's reading, no code change — RULE: `tasks/TASK_GUIDE_T424.md:176` "Q213 (owner): T424 review round 2 P2, AC 5 reading — "wording fix only""
2. Stop-check items done by the normal flow (this section, `code-review` and `security-review` Skill calls on `47852d0c`, memory pass) — RULE: `tasks/TASK_GUIDE_T424.md:177` "do what the Stop check asks, by the normal flow"
3. Verify row put back to its empty form for new auto verify runs after `blocked` results — RULE: `tasks/TASK_REVIEW_T424.md:313` "On the owner's yes the row is back to its empty form"
Checks: tests `python3 -B -m pytest -q -p no:cacheprovider tests/test_t424_keep_both.py` — 23 passed; reviews `Reviewer: T424` round 3 — PASS (`02cca0e6`), code-review Skill on `47852d0c` — 0 P0, 0 P1, 0 P2, 3 P3, security-review Skill on `47852d0c` — no vulnerabilities; real run `bash /tmp/claude-1000/s/257802561314/scratchpad/t424_real_run.sh` (owner, Q204) — printed both rows kept (`PROJECT_KANBAN.md:80` T9102, `:81` T9101), `Last updated: 2026-12-15`, both learnings entries, no conflict markers (auto-checked, not /verify)
Memory: memory/learnings.md — T424: `git merge-file --union` writes a run both sides end with only once; memory/learnings.md — T424: auto verify of a merge tool ends `blocked` when its agent runs a real `git merge`
Not done: merge (yours); auto verify: ☐ blocked (session d37aff57-c10a-4b43-850c-a528d319232b, commit ebc0bb032cac9ef138e41fdf689affdc62ff079d, log .claude/verify-runs/T424-ebc0bb032cac.log)

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `tests/test_t424_keep_both.py` (new, 23 tests after the round 1 fix (20 first): AC 1-8, Success Criteria 1, 2, 3 (= AC 6 no merge), 4, edge cases CRLF/no final newline, linked worktree, Blocked table keys, same row added on both sides). Each test runs a real `git merge` that stops in a scratch repo, then the resolver. At `592ad7b1`, 2026-12-15T07:37:46Z: `20 passed in 1.36s` |
| Verification command run | ☑ pass | `python3 -B -m pytest -q -p no:cacheprovider tests/test_t424_keep_both.py` after the round 1 fix: `23 passed in 1.27s` (2026-12-15); first: `20 passed in 1.36s` at `592ad7b1` |
| Negative cases hold | ☑ pass | Red run before the script existed: `20 failed in 2.95s` (Demonstration BEFORE). Exit-1 cases pass at `592ad7b1`: `test_ac3_same_row_changed_differently_on_both_sides`, `test_ac3_same_row_moved_to_different_sections`, `test_ac3_deleted_on_one_side_changed_on_the_other`, `test_sc2_one_row_changed_on_both_sides_stops_the_board_only` (file byte-equal to git's conflicted copy, still unmerged). Without the resolver, plain `git merge` of two moves of T011 to different sections finished clean with T011 twice (first red run, 05:43:19Z) |
| verify | ☐ blocked | auto-run by hook, session d37aff57-c10a-4b43-850c-a528d319232b, commit ebc0bb032cac9ef138e41fdf689affdc62ff079d, log .claude/verify-runs/T424-ebc0bb032cac.log — blocked (no single verdict line) |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | Implementer's scope only (the reviewer re-checks): new `scripts/merge_keep_both.py` (no importer; run by hand only), new test file, one passage in `docs/claude-md/tracks.md` (update merge paragraph). No hook, gate, settings, `.gitattributes` or git config change. T295 pins: `.claude/hooks/tests/test_admin_repo_allowlist.py` `364 passed in 45.73s` |
| Full smoke suite still green (no regression) | ☑ pass | after the round 1 fix (staged state equal to the fix commit), 2026-12-15: `tests` `2941 passed, 1 skipped, 6 subtests passed in 189.19s`; `.claude/hooks/tests` `1 failed, 7064 passed, 7 skipped, 844 subtests passed in 582.61s` — the 1 failure is `test_find_kanban_section_on_real_current_board` (the live board; fails on `main` too) |
| **Companion score (easy-verifier)** | ☑ N/A | Neither companion tool was run by the implementer; the Stage 4 reviewer may run it |
| **UI: Visual regression (diff or verdict pasted)** | ☑ N/A | No UI component: a command-line script, its test and one doc passage |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ N/A | No UI component: a command-line script, its test and one doc passage |
| **UI: Responsiveness at target viewports** | ☑ N/A | No UI component: a command-line script, its test and one doc passage |

---

## Demonstration

> Anchors what this task delivered to an observable before/after pair. BEFORE has no `N/A` path:
> if the task changes executable code, BEFORE is a pasted, timestamped terminal capture taken
> **before any implementation commit exists**; if it does not (docs, templates, skill-instruction
> text), BEFORE is the **verbatim prior content** of what changed — a quoted excerpt, not a command.

**BEFORE**: captured 2026-12-15T05:43:35Z on `feat/t424-keep-both` before `scripts/merge_keep_both.py`
existed (red tests only):

```
$ python3 -B -m pytest -q -p no:cacheprovider tests/test_t424_keep_both.py
FAILED tests/test_t424_keep_both.py::test_ac1_both_add_a_row_at_the_same_place
FAILED tests/test_t424_keep_both.py::test_ac1_same_new_row_on_both_sides_is_kept_once
FAILED tests/test_t424_keep_both.py::test_ac1_blocked_table_rows_are_keyed_apart_from_board_rows
FAILED tests/test_t424_keep_both.py::test_ac2_a_moved_row_stands_only_in_its_new_section
FAILED tests/test_t424_keep_both.py::test_ac3_same_row_changed_differently_on_both_sides
FAILED tests/test_t424_keep_both.py::test_ac3_same_row_moved_to_different_sections
FAILED tests/test_t424_keep_both.py::test_ac3_deleted_on_one_side_changed_on_the_other
FAILED tests/test_t424_keep_both.py::test_ac4_last_updated_takes_the_later_date[2026-12-14-2026-12-12]
FAILED tests/test_t424_keep_both.py::test_ac4_last_updated_takes_the_later_date[2026-12-12-2026-12-14]
FAILED tests/test_t424_keep_both.py::test_ac5_learnings_bullets_from_both_sides_are_kept_once
FAILED tests/test_t424_keep_both.py::test_ac6_no_merge_in_progress - Assertio...
FAILED tests/test_t424_keep_both.py::test_ac6_other_file_in_conflict_is_left_alone_and_named
FAILED tests/test_t424_keep_both.py::test_ac6_board_resolved_other_file_named
FAILED tests/test_t424_keep_both.py::test_ac7_no_attribute_and_no_merge_config
FAILED tests/test_t424_keep_both.py::test_ac8_tracks_names_the_command_for_a_stopped_update_merge
FAILED tests/test_t424_keep_both.py::test_crlf_and_missing_final_newline_are_kept_from_the_current_side
FAILED tests/test_t424_keep_both.py::test_merge_stopped_in_a_linked_worktree
FAILED tests/test_t424_keep_both.py::test_sc1_full_scenario_resolves_and_commits
FAILED tests/test_t424_keep_both.py::test_sc2_one_row_changed_on_both_sides_stops_the_board_only
FAILED tests/test_t424_keep_both.py::test_sc4_real_board_and_learnings_merge_and_parse
20 failed in 2.95s
```

Every failure is the missing script (`can't open file '.../scripts/merge_keep_both.py'`), or for AC 8
the missing `tracks.md` sentence. A first red run (05:43:19Z) also showed the hazard itself: in
`test_ac3_same_row_moved_to_different_sections`, plain `git merge` of two branches that move T011 to
two different sections finished with no conflict (`Merge made by the 'ort' strategy.`) and left T011
twice on the board; the test now forces the stop with a date edit on both sides.

**AFTER**: at `592ad7b1`, 2026-12-15T07:37:46Z:

```
$ python3 -B -m pytest -q -p no:cacheprovider tests/test_t424_keep_both.py
....................                                                     [100%]
20 passed in 1.36s
```

**DELTA**: when a merge stops on `PROJECT_KANBAN.md` or `memory/learnings.md`, one command,
`python3 scripts/merge_keep_both.py`, resolves and stages them with both sides kept (board by task ID,
no duplicate row; learnings by entry). A row changed differently on both sides stays a conflict
(exit 1, file untouched), where plain `git merge` could write a moved row twice with no conflict.

**WITNESS**: implementer run only so far (T424 spawn, 2026-12-15; trace `memory/event-trace/T424.jsonl`).
Real run (Test Plan step 5) not done: in the scratch clone
`/tmp/claude-1000/s/257802561314/scratchpad/t424/clone`, `git -C … merge --no-edit rx` was refused:
`PreToolUse:Bash hook error: [hook:pre_bash] Parked-ticket gate — cannot push/merge:` with one line per
parked ticket, e.g. `T162 is parked (/home/hungnguyenhuu/workspace/pets/wt-T162/tasks/TASK_REVIEW_T162.md)
and rx brings in commits of its branch, or that cannot be ruled out; …` (also T237, T381, T382, T388).
Real run done by the owner instead (owner Q204, "I run it by hand (Recommended)"), 2026-12-15, with the script
`/tmp/claude-1000/s/257802561314/scratchpad/t424_real_run.sh` in that scratch clone (branch `ry`, resolver at `592ad7b1`):
`git merge --no-edit rx`, then `python3 scripts/merge_keep_both.py`, then `git commit --no-edit`. Checked by the Supervisor
in the clone, read-only: head `31260ff5` "Merge branch 'rx' into ry" (parents `f8be8128` ry, `53b9592f` rx);
`PROJECT_KANBAN.md:80` `- [ ] **T9102** — real run row from ry | P2` and `:81` `- [ ] **T9101** — real run row from rx | P2`
(both rows kept); `:2` `**Last updated**: 2026-12-15` (the later date of the two); `memory/learnings.md` holds both
`- 2026-12-15 — real run entry from ry` and `- 2026-12-15 — real run entry from rx`; no `<<<<<<<`/`>>>>>>>` line in either
file; `git status --short` prints nothing. Nothing in the real repo changed.
The fresh reviewer and the auto verify run are the witnesses still to come.

---

## Review round 1

**Reviewer**: fresh-context Stage 4 reviewer (`Reviewer: T424`), 2026-12-15, branch `feat/t424-keep-both` at `a8a3f069`, diff `210c059a..a8a3f069`. No Skill tool in this spawn: `skills/code-review/SKILL.md` (Phases 0-3) and the security review phases were followed by hand. No code, test or doc changed by the reviewer.

**Verdict: FAIL** — one P0 (silent line loss in `memory/learnings.md`, exit 0, staged).

### Phase 0 — scope

- Changed: `scripts/merge_keep_both.py` (new, no importer, entry point found in `docs/claude-md/tracks.md:1229`), `tests/test_t424_keep_both.py`, `docs/claude-md/tracks.md`, the guide and this file.
- `python3 scripts/lane_check.py tasks/TASK_GUIDE_T424.md 210c059a...a8a3f069`: `lane: C2, 4 files, 968 lines, EXCEEDS (lines 968 > 500); unpredicted: tasks/TASK_GUIDE_T424.md` (warn-only; the guide is the only unpredicted file; the line count is mostly the test file).
- `tests/test_t356_middle_track.py:108` already holds `T424` on `upgrading` (no change needed). No `.gitattributes`, no `merge.*` key in the diff.
- Stale-reference sweep (`docs/claude-md`, `site`, `README.md`, `skills`): no text says a board conflict is resolved by hand.

### Verification command (re-run)

`python3 -B -m pytest -q -p no:cacheprovider tests/test_t424_keep_both.py` at `a8a3f069`, 2026-12-15T12:34:57Z: `20 passed in 1.23s`.
AC 7 pins: `python3 -B -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_admin_repo_allowlist.py`: `364 passed in 36.42s`.
Full suites not re-run (disk; the Evidence row's counts are the implementer's).

### Findings

**P0 — Must fix**

| File | Line | Finding | Confidence | Action |
|---|---|---|---|---|
| `scripts/merge_keep_both.py` | 217-223 | The learnings de-duplication drops any non-blank line once the union holds it more often than `max(ours_count, theirs_count)`. Two new entries that each hold a line already common in the file (a `**Files**: ...` line, a code fence ```` ``` ````, `---`) lose that line in the second entry. Exit 0, file staged, no message. The real `memory/learnings.md` repeats ```` ``` ```` 7 times, `---` 6 times, `**Files**: .claude/hooks/pre_bash_block_unsafe_merge.py` 4 times, so a normal two-branch learnings merge hits it. Probe (end to end, stages from `git read-tree -m base ours theirs`, then the script): ours and theirs each append one entry with a fenced block and the same `**Files**:` line; result exit 0, `git ls-files -u` empty, staged file has `assert 2 == 4` fences (theirs' block lost both fences, so its code runs into the next heading) and 2 of 3 `**Files**:` lines. | 100 | De-duplicate by entry (a bullet line or a `## ` block) that both sides added, not by global line count; or drop a line only when it lies in a union hunk where ours and theirs both added it. Add a test with multi-line entries that share a line with the base file. |

**P1 — Should fix**

| File | Line | Finding | Confidence | Action |
|---|---|---|---|---|
| `tests/test_t424_keep_both.py` | 311-327 | Test gap on the critical path: AC 5 is tested with one-line bullets only, all unique in the file. No test has a multi-line entry or a line repeated elsewhere in the file, so the P0 above passes all 20 tests. | 100 | Add the probe below as a regression test. |

**P2 — Recommended**

None.

**P3 — Optional**

| File | Line | Finding | Confidence | Action |
|---|---|---|---|---|
| `scripts/merge_keep_both.py` | 166-178 | A board where neither side has a `**Last updated**:` line crashes: `ValueError: max() iterable argument is empty` (traceback, exit 1). The file is untouched, but `memory/learnings.md` is then not handled and other conflicted files are not named. The kit template has the line, so low reach. | 100 | Compute the stamp only when a `U` token is present. |
| `scripts/merge_keep_both.py` | 81-83 | One side renames a section heading, the other adds a row under it: exit 1 `T030 would not stand once in its section` (a false conflict, safe: file untouched). | 100 | Note only; conservative by design. |
| `scripts/merge_keep_both.py` | 245 | `os.path.islink(target)` checks only the last path part; a local symlinked `memory/` directory would be written through. Git itself does not track a path behind a symlink, so this needs a hand-made working tree. | 50 | Optional: `os.path.realpath(target)` must stay under `root`. |

### Board resolver (the hard questions)

No defect found. Probes (functions called directly): a row deleted on both sides is gone; both sides move the same row to the same section plus each adds a row: each row once; both rows of AC 1, the move of AC 2 and every AC 3 conflict hold in the task's own tests. The safety check at `merge_keep_both.py:189-200` refuses (exit 1, file untouched) any result where a kept row is missing, doubled or in another section, so the board cannot silently drop or double a row. All task-ID lines of the real board match `BOARD_ROW` or `TABLE_ROW`, so no row falls back to plain line merge.

### Security phases (by hand)

- Writes: only `os.path.join(root, path)` for the two constant paths; `root` from `git rev-parse --show-toplevel`; a symlinked file is refused (P3 above for a symlinked directory). The temp files for `git merge-file` are in a `TemporaryDirectory`.
- No shell: every `subprocess.run` is an argv list; no path or content from the index reaches an argument except the constant paths.
- Trust: stage content is data only; it is split into lines and never run. Conflict-marker text committed on one side is carried into the result as plain text (probe: `<<<<<<< HEAD` kept), the same as git; the merge gate's leftover-marker check (`tracks.md:1232`) still sees it.
- Malformed board: a task ID twice on one side, or rows that cannot be placed, raise `Conflict` (exit 1, file untouched); the missing `**Last updated**` case crashes (P3).

### Evidence and Demonstration check

- Evidence rows 1-3: re-run matches (`20 passed`). Row "Full smoke suite": not re-measured by the reviewer.
- Real-run record checked read-only in `/tmp/claude-1000/s/257802561314/scratchpad/t424/clone`: head `31260ff5` with parents `f8be8128 53b9592f`, "Merge branch 'rx' into ry"; `PROJECT_KANBAN.md:2` `**Last updated**: 2026-12-15`, `:80` T9102, `:81` T9101; `memory/learnings.md:11-12` both real-run entries; 0 marker lines in both files; `git status --short` empty. The record is true. The real run used one-line entries, so it does not reach the P0.

### Probes

`/tmp/claude-1000/s/257802561314/scratchpad/t424r1/test_probe_r1.py` (functions): `3 failed, 5 passed` — the two learnings line-loss probes (`assert 2 == 3`, `assert 2 == 4`) and the missing `**Last updated**` crash fail; the board probes pass.
`/tmp/claude-1000/s/257802561314/scratchpad/t424r1/test_probe_e2e.py` (end to end, `git read-tree -m` stages): `1 failed` — `AssertionError: fences dropped`, `assert 2 == 4`, after the script exited 0 and staged the file.

## Fix round 1 (Supervisor, owner's yes 2026-12-15)

- R1 P0 fixed: `resolve_learnings` no longer uses `git merge-file --union`, which writes a run both sides' new entries end with (a `**Files**:` line, a fence) only once; `union_lines` (on the script's own `matches`) keeps every line each side added — where both sides changed the same place: all of ours, then all of theirs but a bullet ours added there too. The de-duplication after it now drops only bullets (`- …`), never a fence, `---` or `**Files**:` line (AC 5 says "a de-duplication of added bullets").
- R1 P1 fixed: `tests/test_t424_keep_both.py` `test_r1_p0_…` ×2 (multi-line entries with lines common in the file) — red on `66733d29`: `3 failed` with the P3 test (`assert (2 == 3)`, `assert (4 == 6)`, `ValueError: max() iterable argument is empty`).
- R1 P3 (no `**Last updated**:` line) fixed: `later_last_updated` returns `None` and the board writes no stamp line; `test_r1_p3_…`.
- R1 P3 (renamed section, false but safe conflict) and P3 (a symlinked `memory/` folder, confidence 50): left as follow-ups.
- After the fix: `tests/test_t424_keep_both.py` `23 passed`; the reviewer's probes `/tmp/claude-1000/s/257802561314/scratchpad/t424r1/` all pass (`32 passed` together).

## Review round 2

**Reviewer**: fresh-context Stage 4 reviewer (`Reviewer: T424`), 2026-12-15, branch `feat/t424-keep-both` at `e75f047d`, whole diff `210c059a..e75f047d` (fix round `66733d29..e75f047d`). No Skill tool in this spawn: `skills/code-review/SKILL.md` phases and the security review phases followed by hand. No code, test or doc changed by the reviewer.

**Verdict: PASS** — the R1 P0 is fixed; no P0 or P1 found. One P2 (an AC 5 reading the Supervisor should rule on) and P3 notes.

### Verification command (re-run)

`python3 -B -m pytest -q -p no:cacheprovider tests/test_t424_keep_both.py` at `e75f047d`: `23 passed in 1.26s`.
Round 1 probes re-run (`t424r1/test_probe_r1.py`, `t424r1/test_probe_e2e.py`, the e2e one through `git read-tree -m` stages and the script): `9 passed in 0.06s`. The P0 is fixed: all fences, `---` and `**Files**:` lines of both new entries are kept.
Full suites not re-run by the reviewer (disk); the Evidence row's counts are the implementer's.

### Findings

**P0 — Must fix**: none. **P1 — Should fix**: none.

**P2 — Recommended**

| File | Line | Finding | Confidence | Action |
|---|---|---|---|---|
| `scripts/merge_keep_both.py` | 240 | AC 5's second clause, "an added bullet identical to one already present is kept once", is met only for "present on the other side". A bullet one side adds that already stands in the file (base) is kept twice: base `- old` under `## A`; ours adds `- old` under `## B`; theirs adds `- t` → result has `- old` 2 times, exit 0. Probe `t424r2/test_probe_r2.py::test_bullet_one_side_added_that_is_already_in_base` (`assert 2 == 1`). The round 1 code (max of the two side counts) behaved the same, and the guide's Approach says "de-duplication of added bullets", so this looks like the intended reading; the task's own AC 5 test covers only "both sides add the same bullet". | 70 | Supervisor: rule which reading AC 5 means. If "already in the file", de-duplicate against base too; if "added by the other side", reword AC 5. No code change needed for the second. |

**P3 — Optional**

| File | Line | Finding | Confidence | Action |
|---|---|---|---|---|
| `scripts/merge_keep_both.py` | 222-227 | The same multi-line `## ` entry added by both sides is kept twice when the two sides' hunks are not identical (e.g. each side then adds a different entry, or adds it at a different place). Only bullets are de-duplicated, but `memory/learnings.md` holds 198 `## ` headings vs 180 `- ` bullets, and T415 AC 6 says "learnings by entry". Exit 0, nothing lost, a duplicate entry. Probes `test_same_multiline_entry_added_on_both_sides_then_different_entries`, `..._at_different_places`. Needs both branches to write the identical entry (a cherry-pick): rare. | 90 | Note; or de-duplicate whole `## ` blocks both sides added. |
| `scripts/merge_keep_both.py` | 220-227 | Empty base (file added on both sides, no stage 1): the whole of both files is written, shared header lines twice (`# learnings`, `## Patterns` 2 times each). Probe `test_empty_base_add_add_doubles_shared_header` (passes, documents it). `memory/learnings.md` ships with the kit, so add/add is rare. | 90 | Note only. |
| `scripts/merge_keep_both.py` | 222-227 | Ours deletes base line `- x`; theirs changes the next line `- w` → `- w2`. No sync point between them, so the union writes `- w`, `- x`, `- w2`: the deleted line comes back and the old text stands beside the new. Same as `git merge-file --union`. Probe `test_adjacent_delete_and_change_resurrects_and_doubles` (passes, documents it). Learnings is append-mostly. | 90 | Note only. |
| `scripts/merge_keep_both.py` | 227 | In a hunk where both sides changed the same place, a bullet theirs has N times and ours once comes out once (fuzz seed 367: empty base, theirs `- shared bullet` ×2, ours ×1 → 1). Within AC 5 ("kept once"). | 60 | Note only. |
| `scripts/merge_keep_both.py` | 266 | Carried from R1, not fixed (fix round left it as follow-up): `os.path.islink` checks only the last path part. | 50 | Follow-up. |

### `union_lines` adversarial check (spawn questions 1-2)

- Probe file `/tmp/claude-1000/s/257802561314/scratchpad/t424r2/test_probe_r2.py` (functions called directly). Together with the board fuzz and both R1 probe files: `7 failed, 733 passed in 4.47s`. The 7 failures: the P2 probe, the two P3 entry probes, and 4 of 400 small insert-only fuzz seeds (35, 191, 346, 367).
- The fuzz seeds 35, 191, 346 are NOT defects: both sides inserted the identical line (`''`, `'Text.'`, ```` ``` ````) at the same place, and the union writes it once (`o == th`, line 224) — the normal three-way rule for an identical change, also git's. The fuzz invariant ("every inserted line counted") was stricter than the design. Seed 367 is the P3 above.
- Real file: 20 seeds that insert 1-3 multi-line entries (heading, text, fence, `**Files**:` line, `---`) on each side at random `## ` boundaries of the real `memory/learnings.md` (3346 lines): all pass — every line of each side kept, each side's non-bullet lines in their order, bullets never fewer than either side has.
- Bullet loss: the de-duplication (line 240) keeps the first copy, so a bullet text present on either side never disappears; it never touches a non-bullet line. A bullet only one side added is not removed (probe `test_bullet_only_one_side_added_never_removed_when_other_side_deleted_base_copy`: theirs deletes the base `- y`, ours adds a `- y` under `## B` → one `- y`, under `## B`). A bullet both sides added is kept once, at the same place and at different places (`test_bullet_both_added_kept_once_same_and_other_place`).
- Deleted on one side, changed on the other (`a,x,b` / `a,b` / `a,x2,b`) → `a,x2,b`. Edits at file start and end on both sides → `o0,t0,a,b,o9,t9`. CRLF (both sides, and CRLF ours / LF theirs) → ours' line end. No final newline on ours → none written. All pass.

### Board resolver

Unchanged except the R1 P3 fix (`later_last_updated` → `None`, no stamp line written; test `test_r1_p3_…`). Fuzz `/tmp/claude-1000/s/257802561314/scratchpad/t424r2/test_probe_board_r2.py`: 300 seeds, 12 rows in 4 sections, each side adds, moves, deletes or changes 1-4 rows (disjoint rows per side): `300 passed in 0.19s` — every row once, in the section and text the three-way rule gives, later date kept, no false conflict.

### AC 1-8

AC 1-8 hold: the 23 task tests pass; AC 7 — no `.gitattributes`, no `merge=` line, no `merge.*` key in `210c059a..e75f047d` (5 files: the script, its test, `docs/claude-md/tracks.md`, the guide, this file); AC 8 — `docs/claude-md/tracks.md` names `python3 scripts/merge_keep_both.py` in the stopped update-merge paragraph.

### Security phases (by hand)

Smaller surface than round 1: the fix removed `tempfile` and the `git merge-file` subprocess. Remaining subprocess calls are argv lists (`show`, `ls-files`, `add`, `rev-parse`), no shell. Writes only `os.path.join(root, path)` for the two constant paths, a symlinked file refused (directory case: P3 above). Stage content is data, never run.

### Evidence rows

Rows 1-3 match the re-run (`23 passed`). Row "Full smoke suite": not re-measured by the reviewer. The `verify` row is empty, as it should be before the auto verify run.


## Guide fix (Supervisor, owner Q213, 2026-12-15)

- AC 5 reworded, no code change: the identical bullet kept once is one both branches added; a bullet one branch adds that was already in the file is not de-duplicated (the round 2 P2 reading the code already has). The `verify` row is back to its empty form for a new auto verify run after a fresh review (the pass at `26c09ae6` predates this change).

## Review round 3

**Reviewer**: fresh-context Stage 4 reviewer (`Reviewer: T424`), 2026-12-15, branch `feat/t424-keep-both` at `4d4faad1`, whole diff `210c059a..4d4faad1` (change since round 2: `26c09ae6..4d4faad1`). No Skill tool in this spawn: `skills/code-review/SKILL.md` phases and the security review phases followed by hand. No code, test or doc changed by the reviewer.

**Verdict: PASS** — no P0 or P1. The code meets AC 1-8 as reworded; the round 2 P2 is closed by the owner's Q213 wording fix. One P3 (test gap for AC 5's new third clause).

### Scope of the change since round 2

- `git diff e75f047d 4d4faad1 -- scripts tests .claude`: empty (no output). No code, test or hook changed since round 2's reviewed code.
- `git diff --stat 26c09ae6 4d4faad1`: `tasks/TASK_GUIDE_T424.md | 3 ++-`, `tasks/TASK_REVIEW_T424.md | 5 +++++` — the AC 5 row, the Q213 Questions Log line, and the `## Guide fix` note. The hook's verify row from `c08bfee0` is reset by `4d4faad1`; the `verify` row is back to its empty form (net diff on that row is nil).
- Whole branch `210c059a..4d4faad1`: 5 files (the script, its test, `docs/claude-md/tracks.md`, the guide, this file). No `.gitattributes`, no `merge=` line, no `merge.*` key (AC 7).

### Verification command (re-run)

`python3 -B -m pytest -q -p no:cacheprovider tests/test_t424_keep_both.py` at `4d4faad1`: `23 passed in 1.20s`.

### AC 5 as reworded

- Round 2's P2 probe, `t424r2/test_probe_r2.py -k "already_in_base or both_added or only_one_side_added"`: `1 failed, 2 passed` — the one failure is `test_bullet_one_side_added_that_is_already_in_base` (`assert 2 == 1`, `- old` kept 2 times). That probe asserted the old reading; under the new AC 5 ("a bullet one branch adds that was already in the file before is not de-duplicated") 2 is the required result. The two others (both sides add the same bullet; a bullet only one side added is never removed) pass.
- New end-to-end probes `/tmp/claude-1000/s/257802561314/scratchpad/t424r3/test_probe_r3.py` (real `git merge` that stops, then the script, the task test file's own helpers): `3 passed in 0.21s` — clause 1 (two bullets under the same heading, each once, in the section); clause 2 (an identical bullet both branches added at different places: kept once); clause 3 (a base bullet one branch re-adds: 2 copies, exit 0, staged, no marker).
- The task's own `test_ac5_learnings_bullets_from_both_sides_are_kept_once` covers clauses 1-2 (`pattern B` added by both branches, kept once).

### Findings

**P0 — Must fix**: none. **P1 — Should fix**: none. **P2 — Recommended**: none (round 2's P2 closed by Q213).

**P3 — Optional**

| File | Line | Finding | Confidence | Action |
|---|---|---|---|---|
| `tests/test_t424_keep_both.py` | 311-329 | AC 5's new third clause ("not de-duplicated") has no test in the task's file; only the reviewer's probes pin it. A later change to de-duplicate against base would pass all 23 tests. | 90 | Optional: add `t424r3/test_probe_r3.py::test_clause3_…` as a task test. |
| `scripts/merge_keep_both.py` | 222-227, 266 | Round 2's P3 notes (duplicate multi-line `## ` entry, empty base, adjacent delete/change, symlinked `memory/` folder) stand unchanged; the code did not change. | — | Follow-ups, as in round 2. |

### Security phases (by hand)

No code change since round 2, so the surface is the one round 2 checked: `subprocess.run` argv lists only (`show`, `ls-files`, `add`, `rev-parse`), no shell; writes only `os.path.join(root, path)` for the two constant paths, symlinked file refused (directory case: P3); stage content is data, never run. Nothing new.

### Evidence rows

Rows 1-3 match the re-run (`23 passed`). Row "Full smoke suite": not re-measured by the reviewer (no code change since the implementer's run). The `verify` row is empty, as it should be before the new auto verify run.

## Verify reset (Supervisor, owner's yes 2026-12-15)

- The Stop hook's auto verify on `4d4faad1` ended `blocked (no single verdict line)` (log `.claude/verify-runs/T424-4d4faad1b33b.log`): its agent's `git merge` in a scratch repo was refused by the merge gate, so it gave no verdict. The row (`☐ blocked`) was swept into `02cca0e6`. `main`'s hook has no `--retry`; on the owner's yes the row is back to its empty form for one new run. No code change.
- 2026-12-15: the run on `aa03d3ff` also ended `blocked (no single verdict line)` (log `.claude/verify-runs/T424-aa03d3ff8628.log`, same cause: the merge gate refused its scratch-repo `git merge`). On the owner's yes the row is back to its empty form for one more run.
- 2026-12-15: the run on `f2d9dea6` ended `blocked` too (Parked-ticket gate on its scratch-repo `git merge`). Owner Q215: the Stop-check items are done by the normal flow, then the row is back to its empty form for one more run.
- 2026-12-15: the Stop hook's run on `47852d0c` ended `blocked` too (log `.claude/verify-runs/T424-47852d0cb833.log`); with it the auto-mode check wrote `Paused:` (decision 2 cited no written rule). Fixed: Q215 logged in the guide and cited; `Paused:`, `Not done:` slot and verify row back to their empty forms for one more run (owner's yes).
- 2026-12-15: the run on `ebc0bb03` (session d37aff57-c10a-4b43-850c-a528d319232b, log `.claude/verify-runs/T424-ebc0bb032cac.log`) ended `blocked (no single verdict line)`. Exact blocker, as the verify agent quoted it from its scratch-repo `git merge`:
  ```
  [hook:pre_bash] Parked-ticket gate — cannot push/merge:
       • T162 is parked (/home/hungnguyenhuu/workspace/pets/wt-T162/tasks/TASK_REVIEW_T162.md) and y brings in commits of its branch, or that cannot be ruled out; ...
       (same for T237, T381, T382, T388)
  ```
  Owner's limit: no sixth run. T424 waits for the owner (`/verify` by the user, or a decision).
