# TASK_REVIEW — T356: A review-only middle track for medium changes

> Sibling of `tasks/TASK_GUIDE_T356.md`. Stage 4 review of commit `97f30219118ff9d76b89ec484b9b60c28d722c33`
> (`main...97f30219`, branch `feat/t356-middle-track`), Risk Medium, C2; re-review of commit
> `cf522fe7960e6857807967fb2012e552b8eaa740` (`main...cf522fe7`), which changed `docs/claude-md/tracks.md`
> and the guide after the first review. Reviewer: fresh context, repo only.
> Skills applied: `code-review` (P0–P3) and `security-review` (Risk Medium), run inline on the full diff, both rounds.

---

## Findings

**P0 / P1: none** (first review and re-review at `cf522fe7`).

Hook-claim audit (every claim the new docs make about hook behaviour, read against `.claude/hooks/`, read only):

| Claim in the new docs | Code read | Holds |
|---|---|---|
| A `| Track: middle` row is extended: "`| Track: minimal` means minimal, anything else extended" | `lib/auto_mode.py:16`, `MINIMAL_ROW = \|\s*Track: minimal\b` (line 82), `track == "minimal"` (line 619) | yes |
| `stop_review_reminder.py` treats the row as not minimal | `stop_review_reminder.py:25` `MINIMAL_TRACK_MARKER`, lines 54-55 split `minimal` / `review` | yes |
| Guide hook requires Requirement, Acceptance Criteria, Verification Command | `lib/guide_sections.py:195` `REQUIRED_SECTIONS`; `missing_guide_sections` (line 199) | yes |
| A task with a guide is in the merge gate's reviewer scope | `pre_bash_block_unsafe_merge.py:3189` `review_in_scope` (guide at tip, in main checkout, or in `main..tip`) | yes |
| The merge gate still needs the `ReviewerDone` record | `pre_bash_block_unsafe_merge.py:3174` `trace_shows_review`, `review_blockers` (line 3243) | yes |
| Auto verify runs for a non-minimal row | `stop_auto_verify.py` (header: "every task since T203"; `task.minimal` only switches the evidence file) | yes |
| The short template is enough for the guide hook and for board registration | `post_write_register_task.py:66-69` reads Assigned/Complexity/Risk/Priority from the header; the template carries all four | yes |
| "No change to `.claude/hooks/` or `.claude/settings*.json`" | `git diff --name-only main... -- .claude/hooks .claude/settings.json .claude/settings.local.json` prints nothing | yes |

No claim about hook behaviour is false. No hook or settings file is touched.

Re-review at `cf522fe7`: the new text in `## Middle track` (user's own message only, `middle` on a minimal-track task, `middle` mid-task, `[auto]` / `[admin]`, extra Stage 4 skills) makes five more claims. Read against `.claude/hooks/`: the auto-mode claim holds (`lib/auto_mode.py` reads the track from the board row only and puts an extended task's report in `tasks/TASK_REVIEW_<ID>.md` under `## Auto decisions`, so a `| Track: middle` row gets the same Stop check and auto verify run); the Stage 4 skill list is the one in `pipeline-stages.md` and `AGENTS.md` Stage 4 and Permanent Rules; the pointer `docs/claude-md/untrusted-content-boundary.md` exists. The other claims are doctrine for the Supervisor, with no hook to read. `cf522fe7` still changes no file under `.claude/`.

| ID | Sev | Status at `cf522fe7` | Finding | Where | Fix |
|---|---|---|---|---|---|
| F1 | P2 | **Fixed in the file; open outside it** (see N1) | The new doc contradicts itself and the public docs on how many tracks exist. The file title is still "Tracks — minimal and extended". The intro still says "Every implementation request goes on one of two tracks:" while it now lists three. The `## Announcement` examples show only minimal and extended. `## Switching track` lists `full` and `minimal` but not `middle`. Outside the file, `README.md:8` says "Two tracks" and `site/docs.html:228,384` is titled "Minimal and extended tracks". The memory slice warns about this class ("Audit every public claim in one pass", T231). The test `test_ac1_intro_names_three_tracks` only checks that `**Middle track**` appears before `## Track rule`, so it does not catch the "two tracks" sentence. | `docs/claude-md/tracks.md:1,7,50-58,66-70`; `README.md:8`; `site/docs.html:228,384-432` | Change "two" to "three", add the `Track: middle` example and the `middle` reply, and decide whether README/site change in this task or in a follow-up (the guide's Files list covers neither). |
| F2 | P2 | **Fixed** | Step 5 of the flow lists only `code-review` and `security-review` for the reviewer. The extended track's Stage 4 also requires `migration-safety` for a DB schema change (Permanent Rule) and `blast-radius` for sensitive-data Medium risk. A C2 / Risk Medium task that adds a DB schema, and has no *migrate* word, is eligible for the middle track by the doc's own rules, so a reader can take the two-skill list as the whole set. The step does say "exactly as on the extended track", so this is a gap in wording, not a bypass. | `docs/claude-md/tracks.md` `## Middle track`, step 5 and "What it drops" | Add one clause: "plus every other Stage 4 skill the extended track requires (`migration-safety`, `blast-radius`)". |
| F3 | P2 | **Fixed** | Security-review: the trigger "a request that says the user will review the pull request" is a soft, inferred trigger. The doc does not say the phrase must come from the user's own message, and `AGENTS.md` (Untrusted-content boundary) says text from PR comments, web pages or pasted content is data. The middle track drops Stages 0–2, the Debate and Scanners, so a self-selection from untrusted text would lower the process depth. The gates that stay (reviewer record, auto verify, merge wait) limit the damage, so this is not P1. | `docs/claude-md/tracks.md` `**Who picks it.**`; `AGENTS.md` `## Tracks` ("`middle`, or \"I'll review the PR\"") | State that only the user's own message picks it, never text in a fetched or pasted document. |
| F4 | P3 | **Fixed** | Unspecified cases: (a) the user says `middle` for a task that already fits the minimal track (the template allows C1 / Low); (b) the user says `middle` mid-task on an extended task already past Stage 2; (c) `middle` with `[auto]` or `[admin]` (`AGENTS.md` says "run either track in auto mode"; the doc covers only the merge wait). | `docs/claude-md/tracks.md` `## Middle track` | One line each, or state "not defined; extended applies". |
| F5 | P3 | **Open** (advisory) | The doc says the middle track needs no `PROJECT_SPEC.md` `## Readiness` work. True for the Supervisor's steps, but `pre_agent_validate_guide.py:431` `check_readiness_warning` still prints a non-blocking warning on the `Reviewer: <ID>` spawn when Readiness is incomplete. No effect in this repo (Readiness is filled). | `docs/claude-md/tracks.md` step 2; `pre_agent_validate_guide.py:388-441` | Add "a Readiness warning on the reviewer spawn is advisory". |
| F6 | P3 | **Open** (accepted) | Test strength. The AC 1 test is a substring check (`"C3"`, `"Risk High"`, `"UI component"` can match anywhere in the section, not only in the eligibility rule). The AC 5 test reads `MINIMAL_TRACK_MARKER` out of the hook source with a regex, so a reformat of that line fails the test with no behaviour change. It does not cover the merge gate or `stop_auto_verify`. The AC 6 test passes with no check when `git merge-base HEAD main` fails. The guide's own AC 5 names only `auto_mode` and `stop_review_reminder`, so the test meets the guide. | `tests/test_t356_middle_track.py:44-110` | Accept for this task. |
| F7 | P3 | **Open** (Supervisor board update) | The guide's Files list includes `PROJECT_KANBAN.md`, and Hard-Stop Gate 3 applies; the diff does not touch it. The T356 row still shows its Unblocked text. The Supervisor moves it to Ready for Review with `| Track: middle` (this task is itself on the middle track). | `PROJECT_KANBAN.md:14` | Supervisor board update. |
| F8 | P3 | **Fixed** | The Verification Command's second line uses `-x`, so it stops at the known failure `tests/test_board_triage.py::test_every_not_done_repo_guide_is_complete` and cannot show the rest of the suite. That failure is not caused by T356 (T356 is no longer in its list on this branch; T359 and T404 remain). | `tasks/TASK_GUIDE_T356.md` Verification Command | None for T356. |

Re-review notes on the earlier findings, each checked at `cf522fe7`:

- F1 fixed in `docs/claude-md/tracks.md`: title "Tracks — minimal, extended and middle"; intro "one of two tracks, minimal or extended. The user may pick a third, the middle track"; `Track: middle — C2 (3 files), Risk Medium, picked by the user` in `## Announcement`; `middle` reply in `## Switching track`. Still stale outside the file: `README.md:8` and `site/docs.html:4197,4208,4211` say "Two tracks" (the last three are changelog lines of an older release and may stay). See N1.
- F2 fixed: step 5 now adds `migration-safety` and `blast-radius`.
- F3 fixed: "the user's own message"; fetched or pasted text never picks it, with the pointer to `untrusted-content-boundary.md`. The `AGENTS.md` sentence ("Only the user picks the middle track") carries the pointer to `tracks.md`.
- F4 fixed, all three cases: `middle` on a minimal-track task moves it up to middle; `middle` mid-task keeps the work done and drops only the Stage 0–2 steps not yet done; with `[auto]` or `[admin]` the track runs in auto mode like the extended track.
- F8 fixed: the guide's second line now has no `-x` and names the known base failure.
- F5, F6, F7 are unchanged and stay open at P3.

New findings at `cf522fe7`:

| ID | Sev | Finding | Where | Fix |
|---|---|---|---|---|
| N1 | P3 | `README.md:8` still says "Two tracks: ... Reply `full` or `minimal` to override." and the `site/docs.html` track section (around lines 228 and 384) still names two tracks. This is the F1 remainder outside `tracks.md`. The guide's Files list names neither file, so this is not an AC miss. | `README.md:8`; `site/docs.html` | Update both in a follow-up task, or add them to this guide's Files list. |
| N2 | P3 | The `cf522fe7` rules (user's own message only, `middle` on a minimal task, `middle` mid-task, `[auto]`, extra Stage 4 skills) have no test. `tests/test_t356_middle_track.py` is unchanged since `97f30219`. The guide asks for one test per AC 1–6 and those still pass, so this is not an AC miss. | `tests/test_t356_middle_track.py` | Accept, or add one substring test per rule. |
| N3 | P3 | `AGENTS.md` `## Tracks` still says "The user may reply `full` or `minimal` on their own". The new sentence about `middle` follows it, so the reader sees both. Cosmetic. | `AGENTS.md:142` | None needed. |

Acceptance Criteria trace:

| AC | Check | Result |
|---|---|---|
| 1 | `## Middle track` has: who picks it, eligibility, announcement, 7-step flow, drops, keeps, move-up rule, Gates table; intro, title, examples and `## Switching track` now name three tracks | pass |
| 2 | `templates/TASK_GUIDE_middle_template.md` has the 3 required sections plus Test Plan; filled copy gives `missing_guide_sections == []` | pass |
| 3 | `AGENTS.md` names the middle track in one sentence; cap 22569 -> 22745; `wc -c AGENTS.md` = 22745 at `cf522fe7`, base = 22569 (`git show main:AGENTS.md | wc -c`), so +176 bytes added = +176 on the cap; reason recorded in the test comment | pass |
| 4 | `PROJECT_SPEC.md` has exactly one `| Middle track |` row with a `**Not the minimal track**` line | pass |
| 5 | Row with `| Track: middle` does not match `auto_mode.MINIMAL_ROW` nor `MINIMAL_TRACK_MARKER` | pass |
| 6 | Empty diff on `.claude/hooks` and `.claude/settings*.json` (also `git diff main...cf522fe7 --name-only -- .claude` prints nothing) | pass |

Security-review (Risk Medium): the diff is docs, one template and one test. No secrets, no new input path. The test runs `git` with a fixed argument list and no shell (`tests/test_t356_middle_track.py:104-111`). The design adds no gate bypass: reviewer record, auto verify and the merge wait stay (hook audit above). Residual risk is the doctrine-level one in F3.

---

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `tests/test_t356_middle_track.py` (AC 1–6). `python3 -m pytest tests/test_t356_middle_track.py -v` printed: `test_ac1_tracks_md_has_middle_track_section PASSED`, `test_ac1_intro_names_three_tracks PASSED`, `test_ac2_template_passes_guide_hook_sections PASSED`, `test_ac3_agents_md_names_middle_track PASSED`, `test_ac4_glossary_row PASSED`, `test_ac5_middle_row_reads_as_extended PASSED`, `test_ac6_no_hook_or_settings_change PASSED` — `7 passed in 0.03s` (re-run at `cf522fe7`, same result) |
| Verification command run | ☑ pass | At `cf522fe7`. Line 1: `python3 -m pytest tests/test_t356_middle_track.py tests/test_tracks.py tests/test_claude_md_slim.py tests/test_agents_md_primary.py -q` -> `114 passed in 1.92s`. Line 2 (as the guide now has it, no `-x`): `python3 -m pytest tests -q` -> `1 failed, 2733 passed, 6 subtests passed in 182.81s (0:03:02)`; the one failure is `tests/test_board_triage.py::test_every_not_done_repo_guide_is_complete` with `guides that would now block a spawn: ['T359', 'T404']` (fails on base `1ea861b3` too, where T356 is also listed; not a T356 defect). Line 3: `git diff --name-only main... -- .claude/hooks .claude/settings.json .claude/settings.local.json` -> printed nothing |
| Negative cases hold | ☑ pass | Red run against the prior content: base `1ea861b3` extracted with `git archive` into the scratchpad, new test file copied in, `python3 -m pytest tests/test_t356_middle_track.py -q` -> `5 failed, 2 passed` (failed: `test_ac1_tracks_md_has_middle_track_section`, `test_ac1_intro_names_three_tracks`, `test_ac2_template_passes_guide_hook_sections`, `test_ac3_agents_md_names_middle_track`, `test_ac4_glossary_row`). AC 5 and AC 6 pass on base by design: they pin "no hook change", which is true there too. No mutation run on AC 5 / AC 6 (F6). Not re-run at `cf522fe7`: the test file and the base are unchanged |
| verify | ☑ pass | auto-run by hook, session 15d861d3-b075-4122-851e-4aae2b1fe348, commit 115cb04be84ae465311eb33cc1b17d4e12219250, log .claude/verify-runs/T356-115cb04be84a.log — pass; done not moved: Gate 5: no test run in memory/event-trace/T356.jsonl |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | Reviewed: all 8 changed files of `main...cf522fe7` (the `97f30219..cf522fe7` delta: `docs/claude-md/tracks.md`, `tasks/TASK_GUIDE_T356.md`); every hook the docs name (`lib/auto_mode.py`, `lib/guide_sections.py`, `stop_review_reminder.py`, `stop_auto_verify.py`, `pre_bash_block_unsafe_merge.py` reviewer gate, `pre_agent_validate_guide.py`, `post_write_register_task.py`); `README.md` and `site/docs.html` for stale track counts; `lib/auto_mode.py` for the `[auto]` claim. Skipped: unrelated hooks, skills and board code, because the diff touches none of them |
| Full smoke suite still green (no regression) | ☑ pass | `python3 -m pytest tests -q` at `cf522fe7` -> `1 failed, 2733 passed, 6 subtests passed`; the single failure is the known base failure above (`'T404'` in the guide list), not caused by this branch. The `.claude/hooks/tests` suite is not run: no hook file changed |
| **Companion score (easy-verifier)** | ☑ N/A | Not run: docs, template and test only; the merge gate blocks on ☑ fail only |
| **UI: Visual regression (diff or verdict pasted)** | ☑ N/A | No UI component (docs, template, test) |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ N/A | No UI component |
| **UI: Responsiveness at target viewports** | ☑ N/A | No UI component |

---

## Demonstration

**BEFORE**: base `1ea861b3`, `docs/claude-md/tracks.md` opens with "Every implementation request goes on one of two tracks:" and lists the minimal and extended tracks only; it has no `## Middle track`, `PROJECT_SPEC.md` has no `| Middle track |` row, and `templates/TASK_GUIDE_middle_template.md` does not exist. The new test file run on that content: `5 failed, 2 passed`.

**AFTER**: `docs/claude-md/tracks.md` has a `## Middle track` section (who picks it, eligibility, announcement `Track: middle — C2 (3 files), Risk Medium, picked by the user`, 7-step flow, drops, keeps, Gates table); the template and the glossary row exist; `python3 -m pytest tests/test_t356_middle_track.py -v` -> `7 passed in 0.03s`.

**DELTA**: the user can say `middle` (or that they will review the PR) and get a short guide, one reviewer spawn and auto verify, with no Stage 0–2, and with no hook or settings change.

**WITNESS**: qa-expert reviewer spawn, fresh context, 2026-11-30, commits `97f30219118ff9d76b89ec484b9b60c28d722c33` (first review) and `cf522fe7960e6857807967fb2012e552b8eaa740` (re-review); the hook-written `ReviewerDone` record in `memory/event-trace/T356.jsonl` is the trace witness.

---

## Verdict

Pass at `cf522fe7`: 0 P0, 0 P1. Of the 8 earlier findings, F1 (inside `tracks.md`), F2, F3, F4 and F8 are fixed; F5, F6 and F7 stay open at P3. There are 3 new P3 findings (N1 stale "Two tracks" in `README.md` and `site/docs.html`, N2 no test for the new rules, N3 cosmetic). No gate is bypassed, no hook claim is false and no file under `.claude/` changes. The Supervisor decides whether N1 goes in this task or a follow-up, and updates the board row (F7).

## Auto decisions

Mode: auto
1. Track: extended (C2, Risk Medium) — RULE: `AGENTS.md` § Tracks (C2 or above, Risk Medium); `[admin]` session tag
2. Middle track keeps the guide, the reviewer spawn and auto verify, drops Stages 0–2, the Debate and `resolve-question` Scanners — FACT: tasks/TASK_GUIDE_T356.md:21 "the Stage 0-2 brainstorming, the Debate and `resolve-question` fan-outs"
3. Eligible only when the track rule says extended for C2 and/or Risk Medium alone — FACT: PROJECT_KANBAN.md:105 "A review-only middle track for medium changes"
4. A decision that needs a Debate moves the task up, so the middle track never drops a Debate the Stop hook asks for — FACT: .claude/hooks/stop_auto_mode_check.py:600 "so it must be `DEBATED` with exactly"
5. No hook or settings change: hooks read a guide-holding task without the minimal marker as extended — FACT: .claude/hooks/lib/auto_mode.py:16 "means minimal, anything else extended"
6. Did not write the active-task state file under `.claude/hooks/.state/`: the classifier refused it, and the guide forbids hook changes — RULE: tasks/TASK_GUIDE_T356.md:25 "not change `.claude/hooks/` or `.claude/settings*.json`"
7. Reviewer P2 findings F1 (tracks.md), F2, F3, F4, F8 fixed in this task; README.md / site/docs.html "two tracks" (N1), stronger tests (F6, N2) and the AGENTS.md wording (N3) left as follow-ups — RULE: tasks/TASK_GUIDE_T356.md § Files to Change (names neither README nor site)
8. AGENTS.md byte cap raised 22569 -> 22745 with a recorded reason — RULE: tests/test_claude_md_slim.py:61 "in the same commit with a recorded reason"
Checks: tests `python3 -m pytest tests -q` — `1 failed, 2733 passed` (the 1 is `test_board_triage.py::test_every_not_done_repo_guide_is_complete`, failing on base `1ea861b3` too, for T359 and T404); reviews code-review — no P0/P1, security-review — no finding (Stage 4 skills run at `115cb04b` by a `Task ID: T356` spawn, PASS: 1 P2, 4 P3), Reviewer: T356 — PASS at `cf522fe7`; real run `git diff --name-only main... -- .claude` — printed nothing (auto-checked, not /verify)
Memory: nothing new — the doctrine lives in `docs/claude-md/tracks.md` `## Middle track` and the `PROJECT_SPEC.md` glossary
Not done: follow-ups, not built — README.md:8 and site/docs.html:384 still say two tracks (P2); a `middle` pick under `[admin]` still lets the Supervisor merge before the user's PR review, as the guide chose (P3); glossary/AGENTS wording vs a minimal task moved up to middle (P3); the template has no Files to Change line for lane_check (P3); AGENTS.md lists only two announcement forms (P3); merge (by `[admin]` after auto verify pass); auto verify: ☑ pass (session 15d861d3-b075-4122-851e-4aae2b1fe348, commit 115cb04be84ae465311eb33cc1b17d4e12219250, log .claude/verify-runs/T356-115cb04be84a.log)
Paused: done not moved — Gate 5: no test run in memory/event-trace/T356.jsonl
