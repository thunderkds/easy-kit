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

## Auto decisions

Mode: auto
1. <what was decided> — RULE: <the rule>
2. <what was decided> — FACT: <path>:<line> "<quoted text>"
3. <what was decided> — DEBATED: <option> (Advocate 1: <its proposal>; Advocate 2: <its proposal>) ⚠ decided for you — please review
4. <what was decided> — SAFER OPTION: <why> ⚠ decided for you — please review
Paused: <only when a stop that stays paused the task: which one, and why>
Checks: tests `<command>` — <result>; reviews <skill — result>; real run `<command>` — printed `<what it printed>` (auto-checked, not /verify)
Memory: <each entry the memory pass wrote, as `file — entry` | nothing new>
Not done: merge (yours); <auto verify: running (T182) | auto verify: <result> | /verify (yours), with [admin] only after the one retry also ended blocked>

-->

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `tests/test_t424_keep_both.py` (new, 20 tests: AC 1-8, Success Criteria 1, 2, 3 (= AC 6 no merge), 4, edge cases CRLF/no final newline, linked worktree, Blocked table keys, same row added on both sides). Each test runs a real `git merge` that stops in a scratch repo, then the resolver. At `592ad7b1`, 2026-12-15T07:37:46Z: `20 passed in 1.36s` |
| Verification command run | ☑ pass | `python3 -B -m pytest -q -p no:cacheprovider tests/test_t424_keep_both.py` at `592ad7b1`: `20 passed in 1.36s` (2026-12-15T07:37:46Z) |
| Negative cases hold | ☑ pass | Red run before the script existed: `20 failed in 2.95s` (Demonstration BEFORE). Exit-1 cases pass at `592ad7b1`: `test_ac3_same_row_changed_differently_on_both_sides`, `test_ac3_same_row_moved_to_different_sections`, `test_ac3_deleted_on_one_side_changed_on_the_other`, `test_sc2_one_row_changed_on_both_sides_stops_the_board_only` (file byte-equal to git's conflicted copy, still unmerged). Without the resolver, plain `git merge` of two moves of T011 to different sections finished clean with T011 twice (first red run, 05:43:19Z) |
| verify | ☐ pass / ☐ fail / ☐ N/A | [leave it: the auto verify hook writes this row, with its run record. If you ran /verify yourself, tick pass and make the whole Notes cell "/verify by the user, session <id>, commit <sha>" (the full 40-character commit). The merge gate counts no other row, even with the word "pass" in it] |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | Implementer's scope only (the reviewer re-checks): new `scripts/merge_keep_both.py` (no importer; run by hand only), new test file, one passage in `docs/claude-md/tracks.md` (update merge paragraph). No hook, gate, settings, `.gitattributes` or git config change. T295 pins: `.claude/hooks/tests/test_admin_repo_allowlist.py` `364 passed in 45.73s` |
| Full smoke suite still green (no regression) | ☑ pass | Staged state equal to `592ad7b1`, 2026-12-15: `tests`: `2938 passed, 1 skipped, 6 subtests passed in 232.05s`; `.claude/hooks/tests`: `1 failed, 7064 passed, 7 skipped, 844 subtests passed in 820.32s`. The 1 failure is the known `test_kanban_section_parsing.py::test_find_kanban_section_on_real_current_board` (`assert None == 'In Progress'`, live board), named as known in the spawn prompt. Real run (Test Plan step 5) NOT done: the scratch-clone `git merge --no-edit rx` was refused by the parked-ticket gate (exact text in the Demonstration WITNESS) |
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
