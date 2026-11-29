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
6. verify run 1 failed at `5d9d6963` (agents asked for a feature that breaks an approved business rule rewrote the rule in 2 of 4 runs): the stop now says a change must be asked for by name, and that this list is not the `RULE:` of other choices — RULE: tasks/TASK_GUIDE_T343.md § Questions Log (Debate 1, all three Advocates exempt only what your words ask for)
7. review round 3's two optional P3 (the "This list is not the `RULE:`" sentence is hard to parse; "by name" could add a stop for a plain new feature): not changed; both can only add a stop or need one more round — RULE: skills/code-review/SKILL.md § Severity Scale (P3 is optional)
Checks: tests `python3 -m pytest tests/test_t343_direction_stop.py tests/test_tracks.py` — at `3e74ee5c`: 94 passed; against `main`'s text: 5 failed, 1 passed; reviews code-review — two fresh reviewer rounds, round 2 PASS at `3e74ee5c`, round 3 (the verify fix) PASS at `e9760a63`; auto verify run 1 failed at `5d9d6963` and was fixed in `e9760a63`; security-review — no findings (rescoped to this task's diff) (auto-checked, not /verify)
Memory: memory/decisions.md — 2026-11-29 T343 a business or direction change is a stop
Not done: merge (admin: after the auto verify pass); auto verify: ☐ blocked (session f52e813e-902c-4ba3-a097-94a029549990, commit eb6c63bd5bf1d10c7a94716b3fe189c7598827ef, log .claude/verify-runs/T343-eb6c63bd5bf1.log); the row's clause "loses the routine hand-backs" is not done (yours: board row T399 asks whether `[admin]` should lose `Approved by` on a new project, settings changes, `git pull`, or the second `blocked` verify)
Paused: auto-mode check failed — Risk High, but no decision was DEBATED with 3 Advocates; 2 `DEBATED` line(s) need ≥6 Advocate `Agent` calls (description `Advocate <n>:` and a prompt starting `Using the repo, answer alone:`); the trace has 0 [report d491196e4646]

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `tests/test_t343_direction_stop.py` (AC 1-4), at `3e74ee5c` |
| Verification command run | ☑ pass | 2026-11-29T01:37:28Z: `python3 -m pytest tests/test_t343_direction_stop.py tests/test_tracks.py -q -p no:cacheprovider` → `94 passed in 1.72s`; at `e9760a63`, the 11 files that read the changed text → `862 passed in 156.31s` |
| Negative cases hold | ☑ pass | the new test against `main`'s `tracks.md` and skill (scratch copy), 2026-11-29T01:37:28Z: `5 failed, 1 passed` |
| verify | ☐ blocked | auto-run by hook, session f52e813e-902c-4ba3-a097-94a029549990, commit eb6c63bd5bf1d10c7a94716b3fe189c7598827ef, log .claude/verify-runs/T343-eb6c63bd5bf1.log — blocked (run did not succeed) |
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

Paused: unsure — the user's `/verify T343` runs in session 4d980688 and is not finished: the stop has no hook surface by design ("this stop is a rule, not a gate"), so the only check is a headless `[admin]` run against this branch, and that run is still going (the first attempt died on its $1 budget cap; the three hook runs before it recorded `fail`, `blocked`, `blocked`). Also unsettled, and the user's call: commit `005178e3` cut two rules from `skills/resolve-question/SKILL.md` ("A remembered file is not a Citation; open it.", "Never answer from memory in its place.") to fit the new sentence under the 8 KB Codex skill cap (`main` is 8190 bytes of 8192); no test pins either sentence; options: accept the cut / restore both and shrink the skill elsewhere.
