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
Checks: tests — see Evidence; reviews — pending; real run — pending (auto-checked, not /verify)
Memory: pending
Not done: merge (admin: after the auto verify pass); auto verify: not started (the ticket waits for your HITL review)

---
Paused: auto-mode check failed — extended track, but the trace has no `code-review` Skill call (Stage 4 runs in auto mode); Risk Medium, but the trace has no `security-review` Skill call [report 4de315e10b5b]

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `tests/test_select_packs_skill.py` (new), `tests/test_docs_match_installer.py` (extended). `python3 -m pytest tests/test_select_packs_skill.py -q -p no:cacheprovider` on a scratch copy of 79401b57: `56 passed in 1.13s`. Gap: no automated test covers Success Criterion 7 (Update and Codex projection), which fails (review round 1, F1) |
| Verification command run | ☑ fail | Command 1: `446 passed in 2.22s`. Command 2, `python3 -m pytest .claude/hooks/tests/ tests/ -q`: `105 failed, 8672 passed, 7 skipped, 427 subtests passed in 1798.15s (0:29:58)`. Command 3, `bash tests/test_pack_catalog.sh`: `16 passed, 0 failed` |
| Negative cases hold | ☑ pass | Mutations on a scratch copy, each with a non-empty `git diff --stat`: hardcoded pack name `1 failed, 55 passed`; `--pack=` re-added to one PACK.md `1 failed, 55 passed`; refusal block removed `4 failed, 52 passed`; `-L` check removed `1 failed, 55 passed`; lock sentence removed `1 failed, 55 passed`; activation writes the lock `1 failed, 55 passed`. Real Install, activate, Update, Reinstall: `no activated-file lock entry` |
| verify | ☐ pass / ☐ fail / ☐ N/A | agent run on sample PRD vs control tree |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | Reviewed the 19 files of `main...79401b57` plus their direct readers: `lib/harness-update.sh`, `lib/harness-fetch.sh`, `setup.sh`, `docs/claude-md/tracks.md`, `packs/*/PACK.md`, the pins that read the changed files. Other code skipped |
| Full smoke suite still green (no regression) | ☑ fail | 4 test IDs fail on 79401b57 and pass on its merge base 6abfcea5, each file run alone: `test_agents_md_is_at_most_22580_bytes`, `test_ac5_ac10_out_of_scope_files_are_byte_identical_to_the_baseline[AGENTS.md-5f9637bb]`, `test_every_paragraph_and_list_item_from_before_is_still_on_the_page`, `test_ac7_the_docs_page_lists_every_skill_once_under_the_new_stages` (review round 1, F2 and F3) |
| **Docs updated per guide's "Documentation to Update" (new text quoted)** | ☑ pass | D1 in AGENTS.md (auto decision 2): "`select-packs` copies an approved pack's agents and skills into `agents/` and `skills/`", and `select-packs` is in the Stage 1 index. D2 CLAUDE_LEGACY.md 1.21: "Once the business domain is written, run `Skill({ skill: "select-packs" })`". D3: "With the business domain now written, run `Skill({ skill: "select-packs" })`: it recommends packs and copies only the ones the user approves". D4: "`select-packs` copies the skills of an approved pack here" and "`select-packs` recommends packs from the business domain". D5 (6 PACK.md and template): "Recommended by `select-packs`, activated on client approval". D6 site/docs.html: "(`select-packs`, Stage 1)". D7: `CLAUDE.md` and `CLAUDE_LEGACY.md` added to LIVE_DOCS. Open doc gaps: F5, F6 |
| HITL: user reviewed the recommendation run | ☐ pass / ☐ fail | |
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
| 12 | not evaluated | belongs to the `verify` row |

### Test run notes

- The single-process full run printed only its last 25 lines, so its 105 failures were not compared one by one. Instead, each of the 201 test files ran alone on 79401b57, three at a time, in a scratch clone. Nine files had failures. Each of the nine then ran alone on 79401b57 and on 6abfcea5.
- New on 79401b57: the 4 test IDs in F2 and F3.
- Same on both: `test_memory_channel_and_budget.py` (4), `test_merge_gate_guard.py` (1), `test_token_audit_format.py` (1), `test_site_story.py` (1), `test_site_visual_first.py` (1 other test).
- `test_step_limit_agent_scope.py` failed once under parallel load and passed alone on both (`7 passed`).
