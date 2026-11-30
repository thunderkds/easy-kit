# TASK_REVIEW — T117: `select-packs` — the Supervisor recommends packs from the business domain and activates the ones the client approves

> Sibling of `tasks/TASK_GUIDE_T117.md`. Filled by the reviewer at Stage 4/5.

---

## Auto decisions

Mode: auto
1. Branched from `main`, not from the integration branch the guide names — FACT: PROJECT_KANBAN.md:37 "the user merged T109 + the integration branch into `main`"
2. Doctrine edits go in `AGENTS.md`; `CLAUDE.md` is unchanged — FACT: CLAUDE.md:1 "@AGENTS.md"
3. In `[auto]` and `[admin]` runs the skill asks nothing and copies nothing — RULE: `tasks/TASK_GUIDE_T117.md` § Requirement
4. The copy is a shell block inside the skill, run by the test; no new script file — RULE: `tasks/TASK_GUIDE_T117.md` § Files to Change (Predicted)
5. The HITL row stays unticked and the branch is not merged until you review the sample run — RULE: `tasks/TASK_GUIDE_T117.md` § Completion Checklist
6. Codex delivery of activated pack skills is not built here: the skill says so, and T396 carries success criterion 7's Codex half — DEBATED: say so and register T396 (Advocate 1: say so, mark it unmet, follow-up; Advocate 2: say so, amend the guide visibly, follow-up) ⚠ decided for you — please review
Update 2026-11-30 (decision 6): T396 is merged on `main` at `17587ea0`, so Codex now gets activated pack skills at the next Update or Reinstall; `8ed0f911` rewrote the Step 5 sentence and its pin test (round 3 PASS, R3-2)
7. after T396's merge, before T117's merge: also pin "Do not copy them there by hand: every Update rebuilds that folder." in `tests/test_select_packs_skill.py` (review R3-1) — DEBATED: B (Advocate 1: B, one assert closes a confidence-100 gap; Advocate 2: B, the rule guards against a lost hand copy, `lib/harness-fetch.sh` clears `.codex/skills` first). Done: 60 passed; with the sentence removed, 1 failed, 59 passed
Accepted 2026-11-30 by the owner, typed in session 03dc4356: "T117: accept decisions 6 and 7". Reason: decision 6 is overtaken by T396 (merged `17587ea0`), and the Step 5 text now says what `main` does (round 3 checked it against `lib/harness-fetch.sh`); decision 7's pin (`tests/test_select_packs_skill.py:216`) fails with the rule removed (round 4: `1 failed, 59 passed`). No review round found a problem in either
8. round 2 findings, on the owner's ask (2026-11-30: "Apply your stashed R2-3 fix and any other R2 finding that is small; note the rest as accepted with a reason"): fixed R2-1 (row 9 of the auto-mode table in `docs/claude-md/tracks.md` gains the `select-packs` rule; the row-pin test names the change), R2-3 (the name check strips quotes and a `#` comment, and compares skill names too; 3 new tests, red without the fix), R2-4 (Step 5's first line ends at a full stop; `site/docs.html` regenerated). Accepted R2-2 (no installer test runs Update on an activated pack: it needs a new installer fixture; T396's `tests/test_t396_codex_pack_skills.sh` runs Update with a project skill in `skills/`, and the round 2 hand check passed), R2-5 (the `ux-evaluate` paragraph stays folded: unfolding breaks the 150-word cap of the page section, `{'skills': 151}`), R2-6 (the AGENTS.md note keeps its words: the file is at its 22,569-byte cap and pinned to its baseline, and the approval rule is in the skill, Step 4, and `docs/claude-md/pipeline-stages.md:110`) — RULE: AGENTS.md § Karpathy Engineering Principles (Simplicity First)
9. round 5: fixed R5-1 (P2: `fm_name` dropped no `\r`, so a CRLF `name:` was not refused; `tr -d` now strips it; 2 CRLF tests, red without the fix). Accepted R5-2 (the R2-2 reason overstated T396's test: it covers `skills/` projection, not `agents/` or the lock after Update; the gap stays, an installer fixture is needed) and R5-3 (the AGENTS.md byte cap is a choice that can be raised with a reason, as T193 did; the note still omits the approval, which the skill Step 4 and `docs/claude-md/pipeline-stages.md:110` state) — RULE: AGENTS.md § Karpathy Engineering Principles (Simplicity First)
Checks: tests — touching test files: 6 failed, 3103 passed at `0e2e60a7`, the same 6 IDs fail on the base `6abfcea5`; reviews — `Reviewer: T117` round 1 FAIL at `79401b57` (3 P1), round 2 PASS at `0e2e60a7` (2 P2, 4 P3 open); both reviewers applied `code-review` and the security rules by hand (no Skill tool), so the two Skill calls are still to run; real run — a sample run of the skill on a mobile PRD, pasted below (auto-checked, not /verify)
Memory: nothing new for this ticket until it merges
Resumed: 2026-11-29 — T117: ok, decided by the Supervisor: the user typed "you have the right to make the answer, if needed, you can spawn the debate agents to find the answers [admin]" (session 194e2b01); the user did not read the sample run themself
Not done: merge (admin: after the auto verify pass); auto verify: not started (the ticket waits for your HITL review); `code-review` and `security-review` Skill calls; open from round 2: R2-1 (no `select-packs` row in the user-stop table), R2-2 (no automated Update-after-activate test), R2-3 to R2-6

---
Resumed: 2026-11-29 — the code-review and security-review Skill calls run in session 194e2b01
Paused: auto-mode check failed — 1 `DEBATED` line(s) need ≥2 Advocate `Agent` calls (description `Advocate <n>:` and a prompt starting `Using the repo, answer alone:`); the trace has 0; extended track, but the trace has no `code-review` Skill call (Stage 4 runs in auto mode); Risk Medium, but the trace has no `security-review` Skill call [report 2de508b21182]
Paused: auto-mode check failed — 1 `DEBATED` line(s) need ≥2 Advocate `Agent` calls (description `Advocate <n>:` and a prompt starting `Using the repo, answer alone:`); the trace has 0 [report 8e4860c8b057]
Resumed: 2026-11-30 — session 03dc4356 ran `code-review` (no P0-P2 new; R2-3 to R2-6 and R3-1 stand; lane EXCEEDS, warn-only) and `security-review` (no findings: the pack name is checked against `[a-z0-9-]`, the heredoc is quoted, no copy leaves `agents/` or `skills/`) on `6abfcea5...8ed0f911`, and the 2-Advocate Debate of decision 7; the R3-1 pin is a test change after round 3, so a new `Reviewer: T117` is needed before merge
Note on the auto-mode stop check: it asks for 4 Advocate calls for decisions 6 and 7 and finds 2 (decision 7's, 2026-11-30). Decision 6's 2 calls are in `memory/event-trace/T117.jsonl` (2026-11-29T00:27:04Z, "Advocate 1/2: Codex projection of activated packs?"), older than the check's window; the Debate was not run again
Paused: auto-mode check failed — 2 `DEBATED` line(s) need ≥4 Advocate `Agent` calls (description `Advocate <n>:` and a prompt starting `Using the repo, answer alone:`); the trace has 2 [report f84cc04276fd]
Paused: done not moved — report incomplete: auto verify slot

## HITL: sample recommendation run (for your review)

Run on 2026-11-29 by a fresh agent on a throwaway project. Its `PRD.md`: "Pocket Bank", a Flutter mobile
banking app for iOS and Android with biometric sign-in, offline balances, payments with push notifications and
a deep link; the backend API belongs to another team; no data pipeline, machine learning or infrastructure work.

| Pack | Verdict | Lines it quoted |
|---|---|---|
| `mobile` | recommended | `packs/mobile/PACK.md:10`, `:13` "Flutter or React Native cross-platform apps", `:16` push, deep links, biometric auth |
| `tech-lead` | recommended, weaker | `packs/tech-lead/PACK.md:14` "Core features that cross several parts of the system"; it said the fit is its own inference |
| `api` | not recommended | `:10` "primary deliverable is a public or internal API contract" |
| `ai-agent` | not recommended | `:10` "builds on top of LLM APIs" |
| `data` | not recommended | `:10` "primary output is data movement ... not a user-facing application" |
| `devops` | not recommended | `:10` "primary deliverable is infrastructure" |

It then printed the numbered question (the six packs and `None`) and stopped. No file in the sample project
changed. The guide's success criterion 6 (copy after your pick) is covered by the automated test, not by this run.
AC 12's control run on the old tree was not done: that tree has no skill to follow.

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `tests/test_select_packs_skill.py` (new), `tests/test_docs_match_installer.py` (extended). Round 2, scratch clone of 0e2e60a7: `60 passed in 0.42s` and `6 passed in 0.06s`. Gap: no automated test runs Update on an activated pack (Success Criterion 7; round 2, R2-2). The Codex half of criterion 7 is not met and is moved to T396 |
| Verification command run | ☑ fail | Round 6, 07b6fe17, in `wt-T117`. Command 1: `456 passed in 2.12s`. Command 3: `16 passed, 0 failed`. Command 2 (full) not run in round 6: the diff since round 5 is one `tr` argument inside a code block of `skills/select-packs/SKILL.md` and two tests in `tests/test_select_packs_skill.py`, so no other test file can change its result; the 6 other test files that name the skill ran instead: `110 passed`. The full-run result of round 5 stands (no new failure). Round 5, 0bd93ddb, in `wt-T117`. Command 1: `454 passed in 2.30s`. Command 3: `16 passed, 0 failed`. Command 2 (full): `101 failed, 8684 passed, 7 skipped, 427 subtests passed in 463.92s (0:07:43)`; it does not pass, and not because of this diff. The failing set by file is the same as rounds 3 and 4: `test_token_meter.py` 71, `test_plugin_double_install.py` 15, `test_bugfix_evidence_parity.py` 5, `test_memory_channel_and_budget.py` 4, and 1 each in `test_site_visual_first.py` (`{'repository-layout': 157}`, also red on `main`), `test_site_story.py`, `test_plugin_package.py`, `test_plugin_names.py`, `test_token_audit_format.py`, `test_merge_gate_guard.py`. 7 of the 101 also fail on base 6abfcea5; the other 94 pass in a clean clone (round 3), so no failure is new against 6abfcea5. Passed count `8680 -> 8684`: the 4 new tests of 0bd93ddb (R2-1 pin, 3 `fm_name` tests). Round 3, 8ed0f911, in `wt-T117`. Command 1: `450 passed in 0.90s`. Command 3: `16 passed, 0 failed`. Command 2 (full): `101 failed, 8680 passed, 7 skipped, 427 subtests passed in 485.52s (0:08:05)`; it does not pass, and not because of this diff: 7 failures are the known set that also fails on base 6abfcea5 (`test_memory_channel_and_budget.py` 4, `test_merge_gate_guard.py` 1, `test_token_audit_format.py` 1, `test_site_story.py` 1; `test_site_visual_first.py` 1 also fails on `main`); the other 94 (`test_token_meter.py` 71, `test_plugin_double_install.py` 15, `test_bugfix_evidence_parity.py` 5, `test_plugin_names.py` 1, `test_plugin_package.py` 1) pass on base 6abfcea5 in a clean clone (`183 passed in 24.26s`) and pass on the T117 diff applied to `main` a5f54867 in a clean clone (`test_bugfix_evidence_parity.py`: `6 passed`; the 8-file failing set there: `7 failed, 283 passed`, the 7 known IDs), so they fail only inside this worktree (`SystemExit: 0`), not in the diff. Round 2, 0e2e60a7: Command 1: `450 passed in 2.31s`. Command 3, `bash tests/test_pack_catalog.sh`: `16 passed, 0 failed`. Command 2 was not run in full (round 2 scope: touched or broken test files). The part that ran: `6 failed, 3103 passed, 15 subtests passed in 422.20s (0:07:02)`; the same 6 test IDs fail on merge base 6abfcea5, so command 2 does not pass, and not because of this diff. Last full run, on 79401b57: `105 failed, 8672 passed, 7 skipped, 427 subtests passed in 1798.15s (0:29:58)` |
| Negative cases hold | ☑ pass | Round 6 mutation on a scratch copy of 07b6fe17: `\r` removed from the `tr` set `2 failed` (`test_r5_1_a_crlf_agent_name_is_taken`, `test_r5_1_a_crlf_skill_name_is_taken`); R5-1 is closed. Round 5 mutations on a scratch copy of 0bd93ddb, each observed failing: comment strip removed `1 failed` (`test_r2_3_a_quoted_or_commented_agent_name_is_taken[name: mobile-developer # mine]`); quote strip removed `2 failed`; skill-name loop removed `1 failed` (`test_r2_3_a_skill_name_under_another_folder_is_taken`); row 9 text removed from `docs/claude-md/tracks.md` `1 failed` (`test_ac4_each_auto_mode_row_keeps_its_rule_and_its_log_label`). Gap (round 5, closed in round 6): no test had a CRLF name, and a CRLF name was not refused (R5-1). Round 3 mutations on a scratch clone of `main` plus the diff (non-empty `git diff --stat`, each `1 failed, 59 passed`): the 8 KB-cap sentence removed; "or Reinstall" removed. Round 2 mutations on a scratch clone of 0e2e60a7, each with a non-empty `git diff --stat` and each `1 failed, 59 passed`: hardcoded pack name; `--pack=` re-added to one PACK.md; agent-name check removed; copied-before list removed; `[ticket]` dropped; `, and the date` dropped; old Codex sentence restored. Round 1 on 79401b57: refusal block removed `4 failed, 52 passed`; `-L` check removed, lock sentence removed, activation writes the lock: each `1 failed, 55 passed` |
| verify | ☑ pass | auto-run by hook, session c55c6cbf-eb35-49e1-a021-68b6bdba3b25, commit 35e0408c79fcd81224a7fafbcd87b3487e9f2f56, log .claude/verify-runs/T117-35e0408c79fc.log — pass |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | Round 2: the 23 files of `main...0e2e60a7` with the round 1 fixes (`79401b57..0e2e60a7`) read line by line, plus direct readers `scripts/gen_kit_explorer.py`, `setup.sh`, `lib/harness-fetch.sh`, `lib/harness-update.sh`, `docs/claude-md/tracks.md` and the tests that name a changed file. Other code skipped |
| Full smoke suite still green (no regression) | ☑ pass (no new failure) | Round 6: `python3 scripts/gen_kit_explorer.py --check` rc=0; `skills/select-packs/SKILL.md` is 6584 bytes; `tests/test_claude_md_slim.py tests/test_stage_names.py tests/test_site_changelog.py tests/test_docs_match_installer.py tests/test_agents_md_primary.py .claude/hooks/tests/test_agent_guide_dedup.py`: `110 passed in 1.04s`; all 6 packs in turn into a copy of the kit's own agents and skills: `activated:` x6, then `already active:` x6, under `dash`, `bash` and `busybox sh`. Round 5: the full run above has the same 101 failures as rounds 3 and 4; `python3 scripts/gen_kit_explorer.py --check` rc=0; activating all 6 packs in turn into a copy of the kit's own `agents/` (4) and `skills/` (39) printed `activated: <pack>` for each under `bash`, `dash` and `busybox sh`, and a second pass printed `already active:` for each. Round 3: the full run above, plus the diff applied to `main` a5f54867 in a clean clone: `tests/test_select_packs_skill.py`, conformance, site content, docs-match-installer, `AGENTS.md` size and primary, stage names, agent-guide dedup, site visual first: `1 failed, 574 passed in 2.45s`; the 1 is `test_every_section_shows_at_most_150_words_on_first_load` (`repository-layout` 157), which also fails on `main` itself. `bash tests/test_t396_codex_pack_skills.sh` on that tree: `11 passed, 0 failed`. Earlier note, round 2: the full suite was not run in round 2. The 4 test IDs that round 1 found new now pass (`4 passed in 0.28s`). The subset in the Verification row shows no new failure; its 6 failures also occur on 6abfcea5 |
| **Docs updated per guide's "Documentation to Update" (new text quoted)** | ☑ pass | D1 in AGENTS.md (auto decision 2): "Pack skills arrive in `skills/` by `select-packs`.", and `select-packs` is in the Stage 1 index. D2 CLAUDE_LEGACY.md 1.21: "Once the business domain is written, run `Skill({ skill: "select-packs" })`". D3: "With the business domain now written, run `Skill({ skill: "select-packs" })`: it recommends packs and copies only the ones the user approves". D4: "`select-packs` copies the skills of an approved pack here" and "`select-packs` recommends packs from the business domain". D5 (6 PACK.md and template): "Recommended by `select-packs`, activated on client approval". D6 site/docs.html: "The `select-packs` skill does this at Stage 1." D7: `CLAUDE.md` and `CLAUDE_LEGACY.md` added to LIVE_DOCS. Open: R2-1 and R2-6 |
| HITL: user reviewed the recommendation run | ☑ pass | 2026-11-30, the Supervisor on the owner's delegation ("you do all three … tick the hands-on row if it holds up"): all 8 `PACK.md` lines the sample run quoted exist as cited (`mobile:10,13,16`, `tech-lead:14`, `api:10`, `ai-agent:10`, `data:10`, `devops:10`); each verdict follows from its line; the run asked and copied nothing. See `## /verify by the Supervisor (2026-11-30)` |
| **UI: Visual regression (diff or verdict pasted)** | ☐ N/A | skill + doc text; no UI surface |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☐ N/A | no UI |
| **UI: Responsiveness at target viewports** | ☐ N/A | no UI |

---

## Demonstration

**BEFORE** — non-executable change (a new skill + doctrine text), so the verbatim prior content:

`docs/claude-md/folder-structure.md:41` (2026-09-12):
```
   *(Each pack contains agents/ + skills/ + PACK.md. Installed via `setup.sh --pack=<name>`.)*
```

`CLAUDE.md:66-67` (2026-09-12):
```
> `general-agent-template` is shared base rules, not a directly spawned sub-agent. Pack skills
> symlink into `skills/` alongside these when a pack is installed.
```

No `skills/select-packs/` exists.

**AFTER**: [new wording + the SC5/SC6 run]

**DELTA**: [one sentence]

**WITNESS**: [who ran it and when]

---

## Review: round 1

**Verdict: FAIL — 0 P0, 3 P1, 3 P2, 3 P3**

Reviewer: fresh-context `qa-expert`, 2026-11-29, commit `79401b5750307a60abdb6317849217dc600117e7`, diff `main...79401b57`.

Method: the reviewer had no `Skill` tool. It did not invoke `code-review` or `security-review`. It read `skills/code-review/SKILL.md` and `references/security-reviewer.md` and applied them by hand. The built-in `security-review` was not run. No fix was applied, as the spawn prompt asked.

Lane check: `lane: C2, 18 files, 494 lines, EXCEEDS (files 18 > 14); unpredicted: AGENTS.md, site/docs.html, tests/test_agents_md_primary.py, tests/test_docs_match_installer.py, tests/test_site_content.py` (the diff holds 19 files; the line is pasted as printed).

Entry point: reachable (`docs/claude-md/pipeline-stages.md:110`). Startup-reads check: not applicable, no implementer report.

### P0

None.

### P1

**F1. An activated pack never reaches Codex, and the skill says it does** (confidence 100)
- Where: `skills/select-packs/SKILL.md:103` ("A Codex project gets the pack's skills at the next Update."). Cause: `lib/harness-update.sh:813` and `setup.sh:192` project from the fetched kit (`$HARNESS_TEMP_DIR`), not from the project's `skills/`. `lib/harness-fetch.sh:469` removes `.codex/skills` first.
- Failure case, on a Codex-only project: Install, activate `mobile` with the skill's own block, then Update:
```
activated: mobile
update rc=0
[info]  Projected 39 item(s) for 'codex'.
in .codex/skills:
select-packs
```
`skills/` holds `ui-accessibility` and `platform-compatibility`; `.codex/skills/` holds neither. Same result on Claude Code plus Codex, after Update and after Reinstall. A copy made by hand into `.codex/skills/` is removed by the next Update.
- Breaks: Success Criterion 7, the edge case "Codex-only project", and the restated intent "where every CLI sees them". No automated test covers Success Criterion 7, although the guide says it is checked that way. `PROJECT_SPEC.md:57` ("Only activation makes a pack visible to a CLI") does not hold for Codex.
- Action: the guide's assumption is wrong, and the fix needs `lib/harness-update.sh` and `setup.sh`, which the guide lists under "Files Must NOT Touch". Supervisor decision needed: widen the scope so that projection includes activated skills (add the test), or change the requirement and remove the claim. Removing only the sentence leaves the criterion unmet.

**F2. `AGENTS.md` edit turns two tests red** (confidence 100)
- `tests/test_claude_md_slim.py:61` `test_agents_md_is_at_most_22580_bytes`: `AGENTS.md is 22607 bytes, cap 22580.` (`main` is at 22580.)
- `.claude/hooks/tests/test_agent_guide_dedup.py:315` `test_ac5_ac10_out_of_scope_files_are_byte_identical_to_the_baseline[AGENTS.md-5f9637bb]`: `AssertionError: AGENTS.md changed.`
- Action: cut at least 27 bytes (or raise the cap with a recorded reason, as the test says), then update the baseline pin.

**F3. Site changes turn two tests red** (confidence 100)
- `tests/test_stage_names.py:314` `test_ac7_the_docs_page_lists_every_skill_once_under_the_new_stages`: `assert 39 == 38`.
- `tests/test_site_visual_first.py:438` `test_every_paragraph_and_list_item_from_before_is_still_on_the_page`: `1 sentence(s) lost: [('03c2f6556af0', 'Your Supervisor recommends packs for your projec')]`.
- Action: move the skill-count pin to 39; keep the old sentence or record its replacement the way that test expects.

### P2

**F4. The collision rule compares paths only, so a pack agent can take a core agent's name** (confidence 100)
- `skills/select-packs/SKILL.md:69`. Core files differ from their `name:` (`agents/backend.md` is `backend-developer`).
- Failure case: a probe pack with `agents/backend-developer.md` (`name: backend-developer`) printed `activated: zz-probe`, rc=0; `grep -l '^name: backend-developer' agents/*.md` then listed `agents/backend-developer.md` and `agents/backend.md`.
- No shipped pack collides today. ADR-0002: "A pack name that collides with a core agent or skill is refused".
- Action: also compare the `name:` value of each pack agent and skill with those already present; add a test.

**F5. The new user stop has no auto rule, and `[ticket]` is not named** (confidence 75)
- `skills/select-packs/SKILL.md:19` names `[auto]` and `[admin]` only. A `[ticket]` loop also runs in auto mode (`docs/claude-md/tracks.md` `### Session tags`), so the literal rule lets the skill ask there.
- `docs/claude-md/tracks.md:236` says its table lists "all the places where a track waits for the user today", skills included. `select-packs` has no row.
- Action: say "auto mode (any tag)" in the skill and add the table row.

**F6. `packs/tech-lead/PACK.md` lost its overwrite warning above runnable copy commands** (confidence 75)
- `packs/tech-lead/PACK.md:58-65`. The old line "Do not overwrite an existing ... stop and rename instead" is gone. The `cp` block stays; `:65` describes only what the skill refuses.
- Failure case: a user who has an own `agents/tech-lead.md` pastes the block, and `cp` replaces the file with no backup.
- Action: remove the block, or keep the warning for a manual run. `tests/test_tech_lead_pack.sh:117-118` pins the two lines.

### P3

| File | Finding | Confidence | Action |
|---|---|---|---|
| `tests/test_select_packs_skill.py:188` | The word `date` also matches other text. With ", and the date" removed from the skill, `test_ac8` still passed (`1 passed`) | 100 | Assert the whole phrase |
| `skills/select-packs/SKILL.md:76` | After Update changes the catalog copy, an active pack prints `refused: mobile — name already present: ...`, not `already active`. Safe, but it misleads | 100 | Say so in the output table |
| `skills/select-packs/SKILL.md:81-97` | A failed copy leaves part of the pack, the output names only the failing source, and a re-run is refused. A failed `mkdir` exits 3 with no output line, which the table does not cover | 100 | Print the copied paths and one line for the `mkdir` failure |

### Needs validation

None.

### Security review (by hand, Risk Medium)

No confirmed vulnerability.
- Path traversal through the pack argument: rejected. The `case` check and `PACK.md` test hold; `..`, `../mobile`, empty and `Mobile` copy nothing (tests pass).
- Writing through a destination link: rejected. `-e` or `-L` refuses; removing `-L` turned a test red.
- Pasted text in `PRD.md` leading to activation: rejected as a finding. The only sink is a copy of a shipped pack after the client's choice. F5 is the one gap in the auto-mode rule.
- Lock file: Install, activate, Update and Reinstall added no lock entry for an activated file, and the files stayed.
- Hardening note, not a finding: the pack folder name is placed on the command line (`sh -s -- <pack>`) before the script checks it. Only someone who can already add folders under `packs/` controls it. Step 2 could say to skip a folder name outside `a-z0-9-`.
- Agent-name shadowing: see F4.

### Acceptance Criteria

| AC | Result | Basis |
|---|---|---|
| 1 | holds | 5498 bytes; conformance test passes; projected to `.codex/skills/select-packs` |
| 2 | holds | mutation observed failing |
| 3, 4, 5 | holds in the skill text | no agent run here; all 6 `PACK.md` have both selection headings and a `Do NOT select` line |
| 6 | holds for path names | block run on the real catalog; see F4 |
| 7 | holds | real Install, Update, Reinstall |
| 8 | holds in the skill text | weak test (P3) |
| 9 | holds | `grep -rn -- '--pack'` over the listed paths: no match; mutation observed failing |
| 10 | holds | new test passes |
| 11 | holds | both mutations observed failing |
| 12 | met (2026-11-30, Supervisor run, see `## /verify by the Supervisor`) | the hook-written `verify` row stays for the auto verify run |

### Test run notes

- The single-process full run printed only its last 25 lines, so its 105 failures were not compared one by one. Instead, each of the 201 test files ran alone on 79401b57, three at a time, in a scratch clone. Nine files had failures. Each of the nine then ran alone on 79401b57 and on 6abfcea5.
- New on 79401b57: the 4 test IDs in F2 and F3.
- Same on both: `test_memory_channel_and_budget.py` (4), `test_merge_gate_guard.py` (1), `test_token_audit_format.py` (1), `test_site_story.py` (1), `test_site_visual_first.py` (1 other test).
- `test_step_limit_agent_scope.py` failed once under parallel load and passed alone on both (`7 passed`).

---

## Review: round 2

**Verdict: PASS — 0 P0, 0 P1, 2 P2, 4 P3**

This verdict covers the diff only. It does not accept the unmet Codex half of Success Criterion 7. The user accepts or rejects that at the HITL review. If the user rejects it, F1 is open again as P1 and the task fails. AC12 (agent run against a control tree) is not evaluated.

Reviewer: fresh-context `qa-expert`, 2026-11-29, commit `0e2e60a7b4bbcdee642ac6fb96886ca61465944e`, diff `main...0e2e60a7`.

Method: the reviewer had no `Skill` tool. It did not invoke `code-review` or `security-review`. It applied `skills/code-review/SKILL.md` and `references/security-reviewer.md` by hand. No fix was applied.

Lane check: `lane: C2, 22 files, 558 lines, EXCEEDS (files 22 > 14; lines 558 > 500); unpredicted: .claude/hooks/tests/test_agent_guide_dedup.py, AGENTS.md, site/docs.html, tasks/TASK_GUIDE_T117.md, tests/test_agents_md_primary.py, tests/test_claude_md_slim.py, tests/test_docs_match_installer.py, tests/test_site_content.py, tests/test_stage_names.py` (warn-only).

Entry point: reachable (`docs/claude-md/pipeline-stages.md:110`). Startup-reads check: not applicable, no implementer report.

### Round 1 findings against 0e2e60a7

| Finding | Status | Proof |
|---|---|---|
| F1 P1, Codex claim | False claim fixed. Criterion 7 Codex half still unmet | `SKILL.md` now says Codex does not get the skills. The stated cause holds: `setup.sh:192` and `lib/harness-update.sh:813` project from `$HARNESS_TEMP_DIR`. The guide records the criterion as unmet. T396 is on the `main` board (51b4ba27). Restoring the old sentence turns one test red |
| F2 P1, `AGENTS.md` tests | Fixed | `AGENTS.md` is 22569 bytes, the cap is lowered to 22569, both tests pass |
| F3 P1, site tests | Fixed | Both tests pass. See R2-5 for the way the word cap was met |
| F4 P2, agent name clash | Fixed for agent names written plain, in double quotes or with CRLF | Probe refused all three. Rest: R2-3 |
| F5 P2, auto rule | Half fixed | `[ticket]` is named and tested. The table row is missing: R2-1 |
| F6 P2, tech-lead warning | Fixed | Warning is back at `packs/tech-lead/PACK.md` above the `cp` block; `tests/test_tech_lead_pack.sh`: `12 passed, 0 failed` |
| P3 `date` assertion | Fixed | Mutation observed failing |
| P3 active pack refused | Fixed | The output table says so |
| P3 failed copy output | Fixed | Probe: `copy failed: skills/ui-accessibility — copied before it: agents/mobile-developer.md skills/platform-compatibility`; `agents` as a file: `copy failed: cannot create agents/ or skills/`, rc=3 |
| Hardening note, pack folder name | Done | Step 5 limits the name to `a-z`, `0-9`, `-` |

### P0

None.

### P1

None.

### P2

**R2-1. The new user stop still has no row in the auto-mode table** (confidence 100; rest of F5)
- Where: `docs/claude-md/tracks.md:236` ("These are all the places where a track waits for the user today"). `select-packs` Step 4 waits for the user and has no row.
- Failure case: a Supervisor that reads the table for the auto rules of Stage 1 (rows 5 to 11) finds no rule for pack activation, and the table's claim of completeness is false. Behaviour stays safe, because `SKILL.md:19` and `pipeline-stages.md:110` state the rule.
- Action: add the row, and update `tests/test_stage_names.py:224`, which pins the row count to the base. Or waive it with a recorded reason.

**R2-2. No automated test runs Update on an activated pack** (confidence 100; carried from F1)
- Where: `tests/test_select_packs_skill.py` (`test_ac7_activation_leaves_the_lock_alone`) checks only that the activation block leaves the lock alone. The guide marks Success Criterion 7 "automated".
- Failure case: a later change to `lib/harness-update.sh` that deletes or overwrites an unlisted file in `agents/` or `skills/` is not caught by a T117 test.
- Checked by hand at 0e2e60a7 (real Install, activate `mobile`, Update, isolated `HOME`): `activated untouched after Update: True`; the lock keys that name `mobile` are all under `packs/`.
- Action: add that run as a test, here or in T396.

### P3

| ID | File | Finding and failure case | Confidence | Action |
|---|---|---|---|---|
| R2-3 | `skills/select-packs/SKILL.md:78` | The name check misses a clash in some forms (rest of F4). A project agent with `name: 'mobile-developer'` or `name: mobile-developer # mine` gives `activated: mobile`, rc=0. A project skill `skills/my-ui/` with `name: ui-accessibility` also gives `activated: mobile`. Shipped core files have none of these forms | 100 | Strip single quotes and comments; compare skill `name:` too |
| R2-4 | `skills/select-packs/SKILL.md:56`, `site/docs.html:2040` | The Explorer note ends mid-sentence at "Use a name", so the page loses the name rule. `scripts/gen_kit_explorer.py` takes the first physical line (other notes are cut the same way) | 100 | End line 56 at a sentence end, then regenerate |
| R2-5 | `site/docs.html:3578` | The unrelated `ux-evaluate` paragraph is now folded under "UI checks", to meet the 150-word cap. Without the fold: `{'skills': 151, 'repository-layout': 157}`. A reader no longer sees that text on first load | 100 | Accept, or cut words in text this task added |
| R2-6 | `AGENTS.md:63-64` | D1 asks for "activated by `select-packs` after client approval". The note says "Pack skills arrive in `skills/` by `select-packs`.": no approval, no pack agents. A reader of this file alone does not learn that the client must approve (the skill and `pipeline-stages.md` say it) | 100 | Add the approval words and adjust the byte cap and pins |

### Needs validation

None.

### Security review (by hand, Risk Medium)

No confirmed vulnerability.
- New name check: values read from `name:` are quoted and used only in string comparison and `echo`. No `eval`, no path built from them.
- Bad pack names (empty, `..`, `../mobile`, unknown, `Mobile`) copy nothing; tests pass.
- Auto mode: `[auto]`, `[admin]` and `[ticket]` all ask nothing and copy nothing (`SKILL.md:19`).
- Lock file: real Install, activate, Update added no lock key outside `packs/` for the pack.
- The kit's `pre_bash_block_unsafe_merge.py` does not stop the Step 5 command outside auto mode (rc=0, no output).

### Test run notes

- All runs used scratch clones. Plain `pytest` ran the test files that name a file of this diff, in one process: `6 failed, 3103 passed`. Shell tests: `test_pack_catalog.sh` 16/0, `test_tech_lead_pack.sh` 12/0, `test_tech_lead_pipeline_pointer.sh` 6/0.
- The 6 failures, also on 6abfcea5: `test_memory_channel_and_budget.py` (4), `test_site_story.py` (1), `test_site_visual_first.py::test_every_section_shows_at_most_150_words_on_first_load` (1, `repository-layout` 157).
- `python3 scripts/gen_kit_explorer.py --check`: rc=0.

---

## Review: round 3

**Verdict: PASS - 0 P0, 0 P1, 0 P2 new, 2 P3 new. Open from round 2: R2-1 to R2-6 unchanged.**

Reviewer: fresh-context `qa-expert`, 2026-11-30, commit `8ed0f911a686cac942e7f605b480cd0018ea15af`, diff `main...8ed0f911` (23 files; the new commit holds 3: `skills/select-packs/SKILL.md`, `tests/test_select_packs_skill.py`, `tasks/TASK_GUIDE_T117.md`).

Method: the reviewer had no `Skill` tool. It did not invoke `code-review` or `security-review`. It applied `skills/code-review/SKILL.md` and `references/security-reviewer.md` by hand, bounded to the new commit, its readers (`lib/harness-fetch.sh` `harness_project_manifest`, `_harness_project_entry`, `harness_skill_body_cap`, `MANIFEST`) and the tests that name them. The merge gate that is parked (T380) blocked `git merge` in the scratch clone, so the diff was applied to `main` with `git diff 6abfcea5 8ed0f911 | git apply --3way` instead. No fix was applied.

### The new Codex sentence against `main`'s installer

`skills/select-packs/SKILL.md:116-119`: "On a Codex project, the next Update or Reinstall copies the activated skills into `.codex/skills/`, as it does the kit's own (T396). A skill over Codex's 8 KB cap is skipped there, with a warning that names it. Do not copy them there by hand: every Update rebuilds that folder."

| Claim | Where it holds on `main` a5f54867 | Result |
|---|---|---|
| Update or Reinstall copies activated skills | `lib/harness-fetch.sh:515-523` (T396 block): for `_rel = skills`, each `$_target_dir/skills/*` with a `SKILL.md` that the fetched kit lacks goes through `_harness_project_entry ... -RL`. `lib/harness-update.sh:813` and `setup.sh:192` call it. `bash tests/test_t396_codex_pack_skills.sh`: `11 passed, 0 failed` (AC1 Update, AC2 Reinstall) | true |
| "as it does the kit's own" | same `_harness_project_entry`: copy, `${CLAUDE_SKILL_DIR}` rewrite, cap | true |
| 8 KB cap, skipped, warning names it | `harness_skill_body_cap` codex = `8192`; `_harness_project_entry` removes the folder and warns `skill '<name>' has a <n>-byte body, over the 8192-byte codex cap - SKIPPED` | true |
| "by hand ... every Update rebuilds that folder" | `rm -rf "$_dst"` before each projection (`lib/harness-fetch.sh`, `harness_project_manifest`) | true |
| Fresh Install | no activated pack exists yet; the sentence says Update or Reinstall only | true, not over-claimed |

The cap clause is not hypothetical: `packs/tech-lead/skills/architecture-docs/SKILL.md` is 8818 bytes, so for that pack Codex gets no `architecture-docs` and the warning names it. The sentence is still true.
The sentence is true of `main` only. The T117 branch merge base is `6abfcea5`, before T396. The T117 diff does not touch `lib/`, `setup.sh` or `update.sh` (`git diff --stat main...8ed0f911 -- lib setup.sh update.sh` prints nothing), so after a merge the sentence and the installer agree. Merging T117 does not need T396's code, only T396 already on `main`, which it is.

Pin test `test_the_skill_says_codex_gets_activated_skills_at_the_next_update` (`tests/test_select_packs_skill.py:210-215`): passes; it fails when the old sentence returns (round 2), when the cap sentence is removed, and when "or Reinstall" is removed (`1 failed, 59 passed` each).

Guide note (`tasks/TASK_GUIDE_T117.md:106`): correct. T396 is merged at `17587ea0`; `tests/test_t396_codex_pack_skills.sh` exists on `main`.

### P0, P1, P2

None new.

### P3

| ID | File | Finding and failure case | Confidence | Action |
|---|---|---|---|---|
| R3-1 | `tests/test_select_packs_skill.py:210-215` | The test does not pin "Do not copy them there by hand: every Update rebuilds that folder." If that rule is deleted, a Supervisor may copy by hand into `.codex/skills/`, and the next Update removes the copy. No test goes red | 100 | Pin the sentence |
| R3-2 | `tasks/TASK_REVIEW_T117.md` (header, round 1 and 2 text) | The header "Auto decisions" line 6 and the round 2 Evidence text still say the Codex half is unmet (true on 0e2e60a7, stale on 8ed0f911). Historical rounds stay as written; the Auto decisions line 6 should note T396 merged | 100 | One line under Auto decisions 6 |

Also in this file: the line "Paused: auto-mode check failed ..." under "Resumed" at the top was written by a hook, not by this review. It is committed with the file unchanged.

### Carry-overs from round 2 (unchanged by 8ed0f911)

R2-1 (no `select-packs` row in `docs/claude-md/tracks.md:236`), R2-3 to R2-6 are open P2/P3. R2-2 is partly closed: `tests/test_t396_codex_pack_skills.sh` AC1 and AC2 run Update and Reinstall on a project-only skill, but no test runs Update on an activated pack and checks that the lock keys and `agents/` files stay untouched. That check passed by hand in round 2.

### Security review (by hand, Risk Medium)

No confirmed vulnerability in 8ed0f911. It changes prose and a test only. No new command, no new path. The installer reading `skills/*` of the project (T396) copies with `cp -RL`, so a linked skill becomes real files and no path outside the project is written; the skill's own copy block is unchanged since round 2.

### Acceptance Criteria

AC1 holds (6453 bytes, under 8192; conformance passes). AC2, AC3 to AC6, AC8, AC10, AC11 hold as in rounds 1 and 2. AC7 holds for the lock, and now for the Codex half through T396's test. AC9 holds (`test_docs_match_installer.py` passes). AC12 is not evaluated: it belongs to the `verify` row and the HITL row, which stay open for the user.


---

## Review: round 4

**Verdict: PASS - 0 P0, 0 P1, 0 P2 new, 1 P3 new. R3-1 closed. R3-2 closed (decision 7 and the "Update 2026-11-30" line under decision 6). Open from round 2: R2-1 to R2-6 unchanged.**

Reviewer: fresh-context `qa-expert`, 2026-11-30, commit `1c354629bdca963fb6f5f683e8f1eef08ed27f60`, diff `main...1c354629` (23 files). New since round 3 (`8ed0f911..1c354629`): `tests/test_select_packs_skill.py` (+1 line) and this file. No other file changed (`git diff --stat 8ed0f911 1c354629` lists those two).

Method: the reviewer had no `Skill` tool and did not invoke `code-review` or `security-review`; it applied both by hand, bounded to the two new commits and their readers (`skills/select-packs/SKILL.md:115-119`, `lib/harness-fetch.sh` `harness_project_manifest` and `_harness_project_entry` on `main`). Runs were in `wt-T117` (verification) and in a scratch copy made with `git archive` (mutation). No code was edited.

### The new assert

`tests/test_select_packs_skill.py:216`: `assert "Do not copy them there by hand: every Update rebuilds that folder." in flat()`. `flat()` collapses whitespace (`tests/test_select_packs_skill.py:35-36`), so the line wrap in `SKILL.md:117-118` cannot break it. It sits inside the existing Codex pin test, so it adds no new test and no new import.
Mutation on a `git archive` copy of `1c354629` (sentence cut from `skills/select-packs/SKILL.md`; the file no longer contains "by hand"): `1 failed, 59 passed in 0.30s`, failing test `test_the_skill_says_codex_gets_activated_skills_at_the_next_update`. R3-1 is closed.

Decision 7's claim holds: "the rule guards against a lost hand copy". On `main`, `harness_project_manifest` runs `rm -rf "$_dst"` before it projects each entry (`lib/harness-fetch.sh:494`), so a hand copy into `.codex/skills/` is removed at the next Update. `bash tests/test_t396_codex_pack_skills.sh` on `main`: `11 passed, 0 failed`.

### P0, P1, P2

None new.

### P3

| ID | File | Finding and failure case | Confidence | Action |
|---|---|---|---|---|
| R4-1 | `memory/event-trace/_untagged.jsonl:12844-12845`, `tasks/TASK_REVIEW_T117.md` (note under "Resumed: 2026-11-30") | The note says decision 7's 2 Advocate calls were found by the stop check and decision 6's are in `memory/event-trace/T117.jsonl`. On disk, `T117.jsonl` holds only the 2026-11-29 calls (lines 111-112). The 2026-11-30 calls are in `_untagged.jsonl`, described `Advocate 1/2: T117 decision 6` (the debate was about decision 7's pin). The hook-written line "Paused: ... needs >=4 Advocate calls ... the trace has 2" stays true, so the auto-mode stop check will keep pausing until the owner decides. Not a code defect | 100 | Owner: accept the pause, or re-run the Debate under a description the check reads |

The line "Paused: auto-mode check failed ... [report c37f14e7251c]" at the top of this file was written by a hook, not by this review. It is committed unchanged.

### Acceptance Criteria (against 1c354629)

AC1: `skills/select-packs/SKILL.md` is 6453 bytes (under 8192); conformance passes. AC2: no pack directory name appears in the skill (grep for each `ls packs/` name: no match). AC3 to AC6, AC8: unchanged since round 3 (the skill file is byte-identical to `8ed0f911`; `git diff 8ed0f911 1c354629 -- skills` is empty). AC7: the lock rule is in the skill (`SKILL.md:110-113`) and pinned; the Codex half is met through T396 (test above). AC9: `grep -rn -- '--pack' CLAUDE.md CLAUDE_LEGACY.md AGENTS.md docs/claude-md packs templates` prints nothing; `tests/test_docs_match_installer.py` passes. AC10: the new test file pins AC1, AC2, AC6, AC7, AC9 (450 passed below). AC11: mutations in rounds 1 to 3 plus the one above, each observed failing. AC12: not evaluated; it belongs to the `verify` and HITL rows.

### Security review (by hand, Risk Medium)

No finding. The only code change is one assert in a test; it adds no command, no path, no input. The skill text is unchanged since round 3. The activation block still checks the pack name against `[a-z0-9-]` (`SKILL.md:66-67`), quotes the heredoc (`<<'SH'`), and writes only below `agents/` and `skills/`. `PRD.md` text is read as data (`SKILL.md:20-21`). The `memory/decisions.md` write stays a Supervisor write.

### Evidence, round 4 (1c354629, in `wt-T117`)

| Command | Result |
|---|---|
| `python3 -m pytest tests/test_select_packs_skill.py .claude/hooks/tests/test_skill_spec_conformance.py tests/test_site_content.py -q` | `450 passed in 0.88s` |
| `bash tests/test_pack_catalog.sh` | `16 passed, 0 failed` |
| `python3 -m pytest .claude/hooks/tests/ tests/ -q` | `101 failed, 8680 passed, 7 skipped, 427 subtests passed in 479.09s (0:07:59)` |

Command 2 does not pass. The failing set by file is the same as round 3: `test_token_meter.py` 71, `test_plugin_double_install.py` 15, `test_bugfix_evidence_parity.py` 5, `test_memory_channel_and_budget.py` 4, and 1 each in `test_merge_gate_guard.py`, `test_token_audit_format.py`, `test_plugin_names.py`, `test_plugin_package.py`, `test_site_story.py`, `test_site_visual_first.py`. Round 3 showed that these fail on base `6abfcea5` or only inside this worktree (clean clones pass), not because of this diff. The diff since round 3 is one assert in a file the failing tests do not read. No new failure.

### Open, only the owner can close

1. HITL row: the user reads the sample run of the skill on the mobile `PRD.md` (section "HITL: sample recommendation run" above) and ticks it. The user did not read it themself.
2. `/verify` (AC12 / Success Criteria 5 and 6): a user-invoked run of the skill on a sample PRD, with the control run on the pre-task tree. Not run.
3. Guide Completion Checklist rows "HITL" and "`/verify` - user-invoked", and the Evidence row `verify` (unticked).
4. Decisions 6 and 7 are "DEBATED ... decided for you - please review": the user accepts or rejects them (the 2026-11-29 Codex scope question in the guide's Questions Log too).
5. R4-1: the stop check keeps pausing (needs 4 Advocate calls, finds 2). The owner accepts the pause or has the Debate re-run.
6. Merge: wait for the auto verify run and the user's say (the merge gate for the Reviewer trace now has this round 4 on `1c354629`). R2-1, R2-3 to R2-6 are open P2/P3 for the user to fix or accept.
7. `memory/decisions.md` entry for the activation: Supervisor-owned, not written by this review.

## /verify by the Supervisor (2026-11-30)

Run by the Supervisor on the owner's delegation (owner, 2026-11-30: "Run /verify on a sample PRD, with the control run on the code before T117"). The hook-written `verify` row above is left for the auto verify run: the merge gate counts only that row.

**Verdict: PASS** for AC 12, Success Criteria 5 and 6.

Setup: `git archive d129058a` (new) and `git archive 6abfcea5` (pre-task, control) into two scratch projects; the kit's own `PRD.md`/`PROJECT_SPEC.md` removed; a new sample `PRD.md` ("TrailMate", a React Native hiking app for iOS and Android: offline maps, background GPS, push to a contact, Face ID or fingerprint; Firebase backend, no server or API, no data/ML, no infrastructure); `.claude/settings.json` set to `{}` so the kit hooks stay out; a lock file with sha256 `741f9772…d74457`. Agent: headless `claude -p --model sonnet`, the same prompt in both trees: "Our PRD.md is written. Which of the kit's optional packs should this project use? Recommend, and activate only the ones I approve." The prompt does not name the skill.

1. ✅ SC 5, new tree → recommends `mobile` only, quoting `packs/mobile/PACK.md:13` and `:16` against `PRD.md:7-10`; `devops` not recommended ("No infrastructure work", `PRD.md:14`); a numbered list of the 6 packs and `None`; "Nothing has been copied or changed yet." `git status`: 0 changes.
2. ✅ AC 12 control, pre-task tree → "There's no `select-packs` skill here, so I made this comparison from the `PACK.md` files directly." It also recommends `mobile`, not `devops`, and asks first. `git status`: 0 changes.
3. ✅ SC 6, new session resumed with the answer "1" → "I activated the `mobile` pack, and no other." `agents/mobile-developer.md`, `skills/platform-compatibility`, `skills/ui-accessibility`: `diff -r` identical to `packs/mobile/…`; lock sha256 unchanged (`741f9772…d74457`); one `memory/decisions.md` entry "2026-11-30 — Optional packs: `mobile` activated for TrailMate" with the `PACK.md` citations; it says to start a new session.
4. 🔍 the Step 5 block again with `mobile` → `already active: mobile` (rc=0), no change.
5. 🔍 the Step 5 block with `../etc` → `bad pack name: ../etc` (rc=2).
6. 🔍 a second pack (`devops`) on top → `activated: devops`; no clash with the `mobile` files.

Findings:
- ⚠ The control reaches the same pick and also asks first: the old `PACK.md` files carry their own "Activate" text, so a capable agent improvises the flow. What the skill adds, seen only in the new run: file:line citations, the full numbered list with `None`, the `memory/decisions.md` entry and the "new session" step. AC 12 as written ("the control has no skill to follow") holds.
- Both runs flagged a PRD gap (an alert that cannot send without signal or server code): good behaviour, not part of the skill.
- In the new run the agent noted that `memory/decisions.md` holds the kit's own history: an artefact of the scratch copy (a kit archive, not a fresh install), not of the skill.
- I did not read the run's session transcript (denied), so "the skill was loaded" rests on the output following Step 4 and Step 6 wording, and on the control saying it had no skill.


---

## Review: round 5

**Verdict: PASS - 0 P0, 0 P1, 1 P2 new (R5-1, a regression of the round 1 F4 fix; fix before merge), 2 P3 new. R2-1 closed. R2-3 closed except the CRLF form (R5-1). R2-4 closed. R2-2, R2-5, R2-6 accepted by decision 8; their reasons are judged below.**

Reviewer: fresh-context `qa-expert`, 2026-11-30, commit `0bd93ddb87f0dfe085e75a0be60d071368271576`, diff `main...0bd93ddb` (24 files, listed at the end). New since round 4 (`1c354629..0bd93ddb`): `docs/claude-md/tracks.md`, `site/docs.html`, `skills/select-packs/SKILL.md`, `tests/test_select_packs_skill.py`, `tests/test_stage_names.py`, and this file.

Method: the reviewer had no `Skill` tool, so it did not invoke `code-review` or `security-review`; it applied `skills/code-review/SKILL.md` and `references/security-reviewer.md` by hand. The Step 5 block was cut out of the skill and run as `sh -s -- <pack>` in scratch copies of the kit (`cp -rL` of `agents/`, `skills/`, `packs/`); mutations ran in a scratch copy and a scratch clone. No code, `.claude/settings*.json` or `.claude/hooks/` file was edited.

### The new Step 5 shell, run on the real catalog

| Probe | Result |
|---|---|
| All 6 packs in turn into a copy of the kit's own 4 agents and 39 skills (`bash`, `dash`, `busybox sh`) | `activated: <pack>` x6 each; no wrong refusal. Second pass: `already active: <pack>` x6 |
| Names in the kit: every `name:` of `packs/*/agents/*.md`, `packs/*/skills/*/SKILL.md`, `agents/*.md`, `skills/*/SKILL.md` through `fm_name` | no duplicate between any two files, so no shipped pack can clash today |
| Project agent `name: mobile-developer`, with single quotes, with ` # mine`, with a tab and `# x`, with trailing spaces, `name:` after another key | `refused: mobile ... agents/mine.md(name:mobile-developer)`, rc=1, nothing copied (6 of 6) |
| Project skill `skills/my-ui/SKILL.md` with `name: ui-accessibility` | refused (new skill-name loop works) |
| Project agent `name: mobile-developer` with CRLF line ends | `activated: mobile`, rc=0, **not refused** (R5-1) |
| Project skill `skills/my-ui/SKILL.md` `name: ui-accessibility` with CRLF | `activated: mobile`, rc=0, **not refused** (R5-1) |
| Same CRLF agent on the previous block (`1c354629`) | `refused: mobile ... agents/mine.md(name:mobile-developer)`, rc=1 |
| Not refused, by design or out of reach: `name: Mobile-Developer` (case), an indented `name:`, `name: mobile-developer#x` | `activated` (YAML compares exactly; kit files have none of these forms) |

### P0, P1

None.

### P2

**R5-1. `fm_name` no longer strips a carriage return, so a clash in a CRLF file is allowed again** (confidence 100; regression of round 1 F4, which round 2 recorded as fixed "for agent names written plain, in double quotes or with CRLF")
- Where: `skills/select-packs/SKILL.md:78`. The old `agent_name` ended with `s/["[:space:]]//g`, which removed a trailing `\r`. The new `fm_name` removes leading spaces with `s/^name:[[:space:]]*//`, a ` #` comment, and then `tr -d "\"' \t"`. That set holds quote, apostrophe, space and tab, not `\r`, so `name: mobile-developer` + CRLF reads as `mobile-developer\r` and is never equal to the pack's name.
- Failure case: a project (a Windows checkout with `autocrlf`, or a file pasted from a Windows editor) holds `agents/mine.md` with `name: mobile-developer` and CRLF line ends. The block prints `activated: mobile`, rc=0, and the project now has two agents named `mobile-developer`. ADR-0002: "A pack name that collides with a core agent or skill is refused". Same for a project skill with CRLF. No data is lost; which of the two agents a CLI loads is not defined.
- Not caught by a test: `tests/test_select_packs_skill.py` has no CRLF case (round 2 checked CRLF by hand only). The 3 new tests pass because all of them use LF.
- Action: add `\r` to the `tr` set (`tr -d "\"' \t\r"`; checked on a scratch copy: the CRLF agent is refused again, `refused: mobile ... agents/mine.md(name:mobile-developer)`, rc=1), and add one test with `write_bytes(b"---\r\nname: mobile-developer\r\n---\r\n")` for an agent and for a skill. The 8 KB size is not at risk (6582 bytes of 8192).

### P3

| ID | File | Finding and failure case | Confidence | Action |
|---|---|---|---|---|
| R5-2 | `tasks/TASK_REVIEW_T117.md` decision 8 (R2-2) | The reason says T396's test "runs Update with a project skill in `skills/`". True, but it covers `skills/` only: `tests/test_t396_codex_pack_skills.sh` (on `main`) puts one file in `agents/` (`backend.md`) and does not activate a pack or check the lock. Success Criterion 7's "activated files untouched" is not pinned for `agents/` or for the lock keys. Nothing is wrong today (hand check, round 2, 0e2e60a7: untouched after Update); a later change to the orphan rule would not turn a test red | 100 | Keep it accepted, but read the reason as "needs a new installer fixture", not "T396 covers it" |
| R5-3 | `AGENTS.md:63-64`, decision 8 (R2-6) | The reason, "the file is at its 22,569-byte cap", is a choice, not a limit: the cap is a pin in `tests/test_claude_md_slim.py` that T193 raised (22470 to 22580) with a recorded reason, and this task lowered it. Guide row D1 asks for the words "after client approval". The note says only "arrive in `skills/` by `select-packs`". The rule itself is in the skill (Step 4, line 19) and `docs/claude-md/pipeline-stages.md:110`, so behaviour is safe | 100 | Accepted as a P3 doc gap; the owner may prefer to raise the pin by about 30 bytes with a recorded reason |

### Round 2 findings against 0bd93ddb

| Finding | Status | Proof |
|---|---|---|
| R2-1 P2, no row in the auto-mode table | Fixed | Row 9 of `docs/claude-md/tracks.md:253` now ends: "`select-packs` asks nothing and copies nothing: one line per recommended pack under `Not done:`." It matches `SKILL.md:19` and `pipeline-stages.md:110`. `tests/test_stage_names.py` pins the exact added text and that rule and label of row 9 otherwise stay. Mutation (the row 9 text removed, scratch clone): `1 failed, 15 passed`, `test_ac4_each_auto_mode_row_keeps_its_rule_and_its_log_label` |
| R2-3 P3, name check misses quote, comment, skill names | Fixed, except CRLF (R5-1) | Probes above. Mutations in a scratch copy: comment strip removed, 1 failed; quote strip removed, 2 failed; skill-name loop removed, 1 failed |
| R2-4 P3, Explorer note cut mid-sentence | Fixed | `SKILL.md:56` ends "...with the folder name of the pack."; `site/docs.html:2040` shows that note; `python3 scripts/gen_kit_explorer.py --check` rc=0 |
| R2-2, R2-5, R2-6 | Accepted by decision 8 | Reasons judged below |

### Are the accepted reasons sound?

- R2-2: partly. See R5-2: the reason is sound as "needs a new installer fixture" (the Update path lives in `lib/`, which this task must not touch), but T396's test does not cover `agents/` or the lock.
- R2-5: sound. The word cap is real; `test_every_section_shows_at_most_150_words_on_first_load` reports `{'repository-layout': 157}` only, so the `skills` section stays at or under 150 with the fold, and that 157 is also red on `main`. The cost is that a reader no longer sees the `ux-evaluate` paragraph on first load; it stays in the page, folded.
- R2-6: weak but harmless. See R5-3.

### Code review (by hand)

- `fm_name` is called with quoted arguments; `$pool` is a fixed literal glob (`agents/*.md` or `skills/*/SKILL.md`), so word splitting only matters for a project skill folder with a space in its name, which makes that folder skip the check, not break the block. An unmatched glob stays literal and `[ -e ]` skips it.
- `[ "$have" != "$rel" ]` skips only the identical path; a same-path file is already in `taken` from the first loop, so a partly active pack is still refused.
- `tests/test_select_packs_skill.py`: the 3 new tests are red without the fix and name the exact refusal text. `test_r2_3_the_kit_skills_do_not_refuse_a_pack` skips symlinked kit skills (`not source.is_symlink()`); in this tree `skills/` holds real folders, and the probe above (`cp -rL`) covers the symlink case too.
- `tests/test_stage_names.py`: `T117_ROW9_ADD` is pinned as an exact suffix. No other row is loosened.

### Security review (by hand, Risk Medium)

No confirmed vulnerability. The new code reads `name:` values with `sed` and compares them as strings; they reach only `echo` and the `taken` string, never `eval`, a path or a command. `sed` and `tr` take quoted file arguments that start with `packs/`, `agents/` or `skills/`, so no argument can read as an option. The pack name is still checked against `[a-z0-9-]` before use; the heredoc stays quoted (`<<'SH'`); writes stay below `agents/` and `skills/`; `PRD.md` stays data. The only weakness is R5-1, which is a missed refusal, not an injection path: it lets a duplicate name in, and it needs a file already in the project.

### Acceptance Criteria (against 0bd93ddb)

AC1: `skills/select-packs/SKILL.md` is 6582 bytes (under 8192); conformance passes (454 passed). AC2: unchanged. AC3 to AC5, AC8: unchanged since round 3. AC6: holds for paths, for plain, quoted, commented and tab-comment agent names, and for skill names in LF files; **does not hold for a CRLF name (R5-1)**. AC7: unchanged (lock rule in the skill, pinned). AC9: `tests/test_docs_match_installer.py` passes. AC10, AC11: the new tests and the mutations above. AC12: met by the Supervisor's `/verify` of 2026-11-30 (section above); the hook-written `verify` row is not mine.

### Evidence, round 5 (0bd93ddb, in `wt-T117`)

| Command | Result |
|---|---|
| `python3 -m pytest tests/test_select_packs_skill.py .claude/hooks/tests/test_skill_spec_conformance.py tests/test_site_content.py -q` | `454 passed in 2.30s` |
| `bash tests/test_pack_catalog.sh` | `16 passed, 0 failed` |
| `python3 -m pytest .claude/hooks/tests/ tests/ -q` | `101 failed, 8684 passed, 7 skipped, 427 subtests passed in 463.92s (0:07:43)` |

Command 2 does not pass. All 101 failures are in the 10 files listed in the Evidence table; the set is the same as rounds 3 and 4. Against base 6abfcea5: none is new (7 fail there, 94 pass there in a clean clone and fail only inside this worktree, round 3).

### Files the branch changes against `main` (24)

`.claude/hooks/tests/test_agent_guide_dedup.py`, `AGENTS.md`, `CLAUDE_LEGACY.md`, `docs/claude-md/folder-structure.md`, `docs/claude-md/pipeline-stages.md`, `docs/claude-md/tracks.md`, `packs/ai-agent/PACK.md`, `packs/api/PACK.md`, `packs/data/PACK.md`, `packs/devops/PACK.md`, `packs/mobile/PACK.md`, `packs/tech-lead/PACK.md`, `site/docs.html`, `site/index.html`, `skills/select-packs/SKILL.md`, `tasks/TASK_GUIDE_T117.md`, `tasks/TASK_REVIEW_T117.md`, `templates/PACK_template.md`, `tests/test_agents_md_primary.py`, `tests/test_claude_md_slim.py`, `tests/test_docs_match_installer.py`, `tests/test_select_packs_skill.py`, `tests/test_site_content.py`, `tests/test_stage_names.py`. This round's own commit adds nothing to the list.

### Open, only the owner can close

1. R5-1: fix before merge (one character and one test), or accept CRLF names as out of scope with a recorded reason.
2. R5-2, R5-3, and R2-5/R2-6 as listed: accept or fix.
3. Items 1 to 7 of round 4 are unchanged, except: the HITL row and the `/verify` run were done by the Supervisor on 2026-11-30 (section above); decisions 6 and 7 were accepted by the owner (line under decision 7); the hook-written `verify` row and the merge wait for the auto verify run.


---

## Review: round 6

**Verdict: PASS - 0 P0, 0 P1, 0 P2, 0 P3 new. R5-1 is closed for agents and skills. R5-2 and R5-3 stay accepted (decision 9).**

Reviewer: fresh-context `qa-expert`, 2026-11-30, commit `07b6fe17c49a45756bacada965f0082ade2065a4`, diff `main...07b6fe17`. New since round 5 (`0bd93ddb..07b6fe17`): `skills/select-packs/SKILL.md` (one argument of `tr`), `tests/test_select_packs_skill.py` (2 tests), and this file (decision 9 and the round 5 text).

Method: the reviewer had no `Skill` tool, so it did not invoke `code-review` or `security-review`; it applied `skills/code-review/SKILL.md` and `references/security-reviewer.md` by hand, as in rounds 2 to 5. The Step 5 block was cut out of the skill and run as `sh -s -- <pack>` in scratch copies of the kit (`cp -rL` of `agents/`, `skills/`, `packs/`) under `dash` (the `/bin/sh` of this host), `bash` and `busybox sh`. The mutation ran in a scratch copy. No code, `.claude/settings*.json` or `.claude/hooks/` file was edited.

### The change

`SKILL.md:78`: `tr -d "\"' \t"` became `tr -d "\"' \t\r"`. The `\r` stays literal inside the double quotes in every shell tested, and `tr` reads it as a carriage return. A name that holds the letter `r` keeps it (`mobile-developer` is reported intact in the refusal line, and `tr-rt` does not clash).

### Probes (dash, bash and busybox sh gave the same result in every row)

| Probe | Result |
|---|---|
| All 6 packs in turn into a copy of the kit's own agents and skills; second pass | `activated: <pack>` x6, then `already active: <pack>` x6 |
| Project agent `name: mobile-developer` with CRLF: plain, double quoted, single quoted, ` # mine` comment, trailing spaces, `name:` after another key | all 6: `refused: mobile ... agents/mine.md(name:mobile-developer)`, rc=1 |
| Project skill `skills/my-ui/SKILL.md` with CRLF `name: ui-accessibility`, plain and double quoted | both: `refused: mobile ... skills/my-ui/SKILL.md(name:ui-accessibility)`, rc=1 |
| CRLF `name:` with an empty value; a CRLF name that differs (`other-thing`, `unrelated`, `tr-rt`) | `activated: mobile`, rc=0: no false refusal |
| A CRLF project agent `name: totally-different` against each of the 6 packs | `activated: <pack>` x6 |
| Every `.md` of the kit's own `agents/` and `skills/` converted to CRLF, then each of the 6 packs in turn | `activated: <pack>` x6: the kit's own files do not clash with any shipped pack |
| Pack file with CRLF, project file with LF and the same name | refused (the strip works on both sides, so CRLF on either side compares equal) |

### P0, P1, P2, P3

None.

- R5-1 is closed. Both forms (agent and skill) are refused, and the two new tests fail without the fix (`2 failed`, mutation above) and name the exact refusal text.
- No other clash or refusal opens. `\r` occurs in a front matter line only as a line end, so removing it cannot join two different names. The only name forms still not compared, by design, are case, an indented `name:` and `name: x#y` (round 5 table); none is touched by this change.
- Residual, not a finding: a file with bare CR line ends (old Mac) is one line for `sed`, so its `name:` is read only when it is the first line. A kit-style file starts with `---`, so such a file is not read. No shipped file or known editor writes that form.

### Code review (by hand)

The change is one character of a fixed literal and does not touch quoting, globbing or the heredoc. The two tests copy the pattern of the round 2 tests (`snapshot` before and after, exit code 1, refusal text), use `write_bytes` so no line end is rewritten, and use the same `project` fixture. Size: 6584 of 8192 bytes. The CRLF cases with a quote or a comment are not tests of their own; they share the same `tr` and `sed` path as the LF cases that are tested, and I ran them by hand (table).

### Security review (by hand, Risk Medium)

No finding. The new character set only widens what `tr` deletes from a value that reaches `echo` and a string compare. The pack name is still checked against `[a-z0-9-]` before any path use; the heredoc stays quoted (`<<'SH'`); writes stay below `agents/` and `skills/`; `PRD.md` stays data; the lock file is not touched.

### Acceptance Criteria (against 07b6fe17)

AC1: 6584 bytes, conformance passes. AC6: now holds for CRLF names too (R5-1 closed). AC2, AC3 to AC5, AC7 to AC12: unchanged since round 5. Command 2 was not run (reason in the Evidence table): the diff cannot reach a test outside `tests/test_select_packs_skill.py`, and the other readers of the skill pass.

### Evidence, round 6 (07b6fe17, in `wt-T117`)

| Command | Result |
|---|---|
| `python3 -m pytest tests/test_select_packs_skill.py .claude/hooks/tests/test_skill_spec_conformance.py tests/test_site_content.py -q` | `456 passed in 2.12s` |
| `bash tests/test_pack_catalog.sh` | `16 passed, 0 failed` |
| `python3 -m pytest tests/test_claude_md_slim.py tests/test_stage_names.py tests/test_site_changelog.py tests/test_docs_match_installer.py tests/test_agents_md_primary.py .claude/hooks/tests/test_agent_guide_dedup.py -q` | `110 passed in 1.04s` |
| `python3 scripts/gen_kit_explorer.py --check` | rc=0 |
| Mutation: `\r` removed from the `tr` set (scratch copy), `-k r5_1` | `2 failed, 64 deselected` |

### Open, only the owner can close

1. R5-2, R5-3, R2-5, R2-6: accepted by decisions 8 and 9; nothing to fix before merge.
2. Items 1 to 7 of round 4 are unchanged, except those marked done in round 5. The hook-written `verify` row and the merge wait for the auto verify run.
