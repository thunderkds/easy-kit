# TASK_REVIEW — T343: a business or direction change is a stop that stays

> Sibling of `tasks/TASK_GUIDE_T343.md`. Filled by the reviewer at Stage 4/5.

---

## Auto decisions

Mode: auto
1. how the new stop is defined and for which tags — DEBATED: every auto tag, one definition, no Debate decides it, `Paused: unsure — direction change:` (Advocate 1: all auto modes, `Paused: unsure`; Advocate 2: all auto modes, `Paused: parked`; Advocate 3: all auto modes, `Paused: unsure`). The Stop check reads the `Paused: unsure — ` prefix (`.claude/hooks/stop_auto_mode_check.py`) ⚠ decided for you — please review
2. whether to remove any remaining `[admin]` hand-back — DEBATED: remove none and leave the row's clause to you (Advocate 1: keep all, ask the user; Advocate 2: keep all, report the clause as not delivered; Advocate 3: keep all, ask the user on a Todo row) ⚠ decided for you — please review
3. removed two sentences from `skills/resolve-question/SKILL.md` ("Never answer from memory in its place.", "A remembered file is not a Citation; open it.") to fit the new sentence under the size cap; each step's `Done when:` line still asks for opened Citations — RULE: tests/test_skill_codex_cap_t355.py § SC1
4. review round 1 (three P2: contradiction with other sections, the row state, a dropped request read as exempt; P3 weak test): fixed all — RULE: tasks/TASK_GUIDE_T343.md § Acceptance Criteria (AC 1, AC 2, AC 5)
5. review round 2's one low-confidence P3 (the dropped-request line could also cover a hand-back the file already keeps for you; the only effect is an extra stop): not changed — RULE: skills/code-review/SKILL.md § Severity Scale (P3 is optional)
Checks: tests `python3 -m pytest tests/test_t343_direction_stop.py tests/test_tracks.py` — at `3e74ee5c`: 94 passed; against `main`'s text: 5 failed, 1 passed; reviews code-review — two fresh reviewer rounds, round 2 PASS at `3e74ee5c`; security-review — no findings (rescoped to this task's diff) (auto-checked, not /verify)
Memory: memory/decisions.md — 2026-11-29 T343 a business or direction change is a stop
Not done: merge (admin: after the auto verify pass); auto verify: running (T182); the row's clause "loses the routine hand-backs" is not done (yours: board row T399 asks whether `[admin]` should lose `Approved by` on a new project, settings changes, `git pull`, or the second `blocked` verify)

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `tests/test_t343_direction_stop.py` (AC 1-4), at `3e74ee5c` |
| Verification command run | ☑ pass | 2026-11-29T01:37:28Z: `python3 -m pytest tests/test_t343_direction_stop.py tests/test_tracks.py -q -p no:cacheprovider` → `94 passed in 1.72s` |
| Negative cases hold | ☑ pass | the new test against `main`'s `tracks.md` and skill (scratch copy), 2026-11-29T01:37:28Z: `5 failed, 1 passed` |
| verify | ☐ pass / ☐ fail / ☐ N/A | [leave it: the auto verify hook writes this row, with its run record. If you ran /verify yourself, tick pass and make the whole Notes cell "/verify by the user, session <id>, commit <sha>" (the full 40-character commit). The merge gate counts no other row, even with the word "pass" in it] |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | the diff: `tracks.md`, `resolve-question/SKILL.md`, the new test, three pinned stop-list tests, guide and this file; security-review rescoped from all of local `main` |
| Full smoke suite still green (no regression) | ☑ pass | Not the full suite: every test file that reads `tracks.md` or `resolve-question` (38 files) at `005178e3`: `3426 passed, 5 skipped, 2 failed`; the two failures are website text tests (`test_site_visual_first`, `test_site_story`) and the branch changes nothing under `site/`. After the review fix, the 11 files that read the changed text: `862 passed` |
| **Companion score (easy-verifier)** | ☐ N/A | not run: optional tool; code-review and security-review run |
| **UI: Visual regression (diff or verdict pasted)** | ☐ N/A | no UI: doctrine text only |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☐ N/A | no UI: doctrine text only |
| **UI: Responsiveness at target viewports** | ☐ N/A | no UI: doctrine text only |

---

## Demonstration

**BEFORE**: `tests/test_t343_direction_stop.py` against `main`'s `docs/claude-md/tracks.md` and `skills/resolve-question/SKILL.md`, 2026-11-29T01:37:28Z → `5 failed, 1 passed`; the first run, before any change, 2026-11-29T00:31:28Z (5 tests then) → `4 failed, 1 passed`. `### Stops that stay` named no business or direction change.

**AFTER**: the same test at `3e74ee5c` → all 6 pass; `### Stops that stay` lists the change, says what counts, and says no Debate decides it.

**DELTA**: In auto mode the Supervisor now stops and asks before it gives you something other than what you asked for or approved.

**WITNESS**: Supervisor session `5d249cbc`, plus two fresh reviewer sub-agents (`ReviewerDone` records in `memory/event-trace/T343.jsonl`).
