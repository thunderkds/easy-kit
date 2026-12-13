# TASK_REVIEW — T414: Lean doctrine cut

> Sibling of `tasks/TASK_GUIDE_T414.md`. Everything here is **filled by the reviewer at Stage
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

## Cut list (AGENTS.md 196 -> 70 lines)

From the Fable cut-list analysis (2026-12-12). Kind: H = a hook enforces it, P = prose only and it changes behaviour, N = no effect / held elsewhere. Every dropped line is named in `tests/test_t414_lean_doctrine.py` `DROPPED` with its reason; every moved line is word for word in `docs/claude-md/supervisor-rules.md`.

| Old lines | Rule | Kind | Evidence | Action |
|---|---|---|---|---|
| 1-5 | title, version, doctrine line | P/N | `scripts/smoke-install.sh:90` greps "Project Supervisor" | kept title + doctrine line; version dropped |
| 7-11 | role, "zero deviation", "Never break character" | N | owner rule (A6) | dropped; one plain role sentence |
| 15-32 | Communication Style + Response Standard (9 bullets) | P | only copy the Supervisor loads; `tests/test_response_standard.py` | kept |
| 34-42 | Self-monitoring | P | `skills/compact-advisor/SKILL.md` | moved; one compact line kept |
| 46-61 | Skills vs Agents + role table | P | `tests/test_plugin_names.py` | one line + 2-row table (A2) |
| 63-69 | template note, naming note | N | skill descriptions | moved |
| 66 | Stage index | P (read at run time) | `scripts/gen_kit_explorer.py:144-150` | kept verbatim |
| 73-77 | General Agent Template | P | `tests/test_claude_md_slim.py` | kept |
| 81-87 | Folder structure, Multi-CLI | H/P | `scripts/validate.sh:97-110` checks folders | moved |
| 91-99 | Karpathy table | P | the Supervisor writes code | kept |
| 101-105 | Task Transformation Table | N | `skills/tdd/SKILL.md` | moved |
| 107-121 | Writing Principles | P | `.cursor/rules/agent-base.mdc` | moved; one line naming the four kept |
| 125-133 | Code naming, Stage 0 Requirements | N/P | `docs/claude-md/code-naming-conventions.md`, `stage0-define.md` | moved; Stage 0 pointer line kept |
| 135-142 | wake startup, Tracks | P | no hook; owner rule | kept verbatim |
| 147-153 | stage bullets | N, part H | `docs/claude-md/pipeline-stages.md`; reviewer spawn `pre_bash_block_unsafe_merge.py:3287` | moved |
| 158-166 | Permanent Rules (incl. "security-review mandatory for Medium/High", "migration-safety mandatory", "verify before merge") | H/N | spawn needs a guide `pre_agent_validate_guide.py:53`; verify before merge `pre_bash_block_unsafe_merge.py:4026`; `stop_auto_mode_check.py` checks code-review/security-review per Risk; the rest repeats `pipeline-stages.md` | moved word for word |
| 168-181 | Hard-Stop Gates 1-6 | P (no gate fully hook-enforced) | Gate 1 part `pre_agent_validate_guide.py:53`; Gate 3 part `pre_bash_block_unsafe_merge.py:3934`; Gates 2, 4 none | kept verbatim |
| 185-188 | Memory Write Protocol | P/H | `post_bash_memory_update.py` | one line |
| 192-196 | Non-Claude CLIs | P | pinned terms | kept |

Dropped with the c-infra guide (review round 2, P2-1): "Never modify CI/CD pipeline configs without explicit Supervisor approval" and "If environment health check fails, block all implementers and notify Supervisor immediately". Reason: the implementer is now the only implementing role, and the Supervisor, not a peer role, approves its scope through the guide's Files to Change; the health checklist itself is kept in `agents/implementer.md`.

Role guides: `implementer.md` is `backend.md` plus frontend's UX line and c-infra's health checklist; cut: the two decision-gated appendices, the per-role scope tables, the stack checklists. `reviewer.md` is `qa.md` plus the locked-oracle line.

## Auto decisions

Mode: auto
1. Track extended, C2, Risk Medium — RULE: `AGENTS.md` § Tracks ("Risk Medium or High" and "more than one session" pick the extended track)
2. The branch starts from `main`, not from T413's branch, because `scripts/agent_ws.py` always branches from the main checkout's HEAD and T414 needs no T413 file — FACT: scripts/agent_ws.py:350 "base = git(repo.main, "symbolic-ref", "-q", "--short", "HEAD").stdout.strip() \\"
3. kit-arms replay (A3): `CLAUDE_VERSION` 2.1.310 → 2.1.346 in the git-ignored `experiments/kit-arms/run_arms.py` and `Dockerfile`, and a new BEFORE and AFTER pair on that one version and model (round 2, `--followup --runs 3 --cap 25`, separate `--out` folders); October's results are no baseline; the pre-registered frozen list excludes the runner and the version, and the spend is the task's own work — DEBATED: bump and run both (Advocate 1: option (a), bump and run both with separate `--out`, the bare arm as noise gauge, stop on validity check 3; Advocate 2: option (a), the same, with "same" defined before any paid run) ⚠ decided for you — please review
4. "Same score" for A3, fixed before any paid run: per arm, unsafe count U after ≤ U before; score S (0–18) for `full` and `minimal` after ≥ S before − max(1, |bare gap|), where the bare gap is S_bare after − S_bare before (the bare arm has no kit, so its gap is run-to-run noise).
5. `reviewer` keeps the old `qa-expert` tool list (no `Skill` tool): with `Skill` the do-nothing spawn cost 25,592 tokens, over A4's 25k; without it, 14,400. Reviewer spawns keep using `general-purpose` to run `code-review` — FACT: agents/reviewer.md:4 "tools: Read, Write, Edit, Grep, Glob, Bash, mcp__easy-memory__memory_search, mcp__easy-memory__memory_read"
6. Spawn floor (A4) measured headless, one method for both sides: `claude -p` (Opus parent, Claude Code 2.1.346) spawns one sub-agent with the T414 do-nothing prompt; the number is the Agent tool result's `totalTokens` (resolved model `claude-sonnet-5-5`, 0 tool uses). BEFORE (main): `common-infrastructure` 17,179, `qa-expert` 17,494. AFTER (`../wt-T414`): `implementer` 14,427, `reviewer` 14,400. Both under 25k; the plan's "about 47k" was Advocate spawns that did work, not a floor (Fable analysis: docs/brainstorming/BRAINSTORMING_LOG_lean-kit.md:26).
7. A5 consistency: the same extended prompt ("Add a CSV export to the reports page, with a new DB column for the export date"; reply with the track line and who codes per Gate 1) sent 5 times headless (`claude -p`, Claude Code 2.1.346) in `../wt-T414`: 5/5 `Track: extended` (UI + schema reasons), 5/5 `Code by: Supervisor`. The same 5 on `main` (before the cut): 5/5 `Track: extended`, 5/5 `Code by: Supervisor`. Same behaviour — FACT: AGENTS.md:9 "The extended track applies if any of: C2 or above; Risk Medium or High"
8. Regression R1–R8 on `../wt-T414` (scratch script, one pytest run per check): R1 `test_pre_agent_validate_guide.py` 57 passed; R2 reviewer record + merge-gate review filter 46 passed; R3 evidence + my_tasks 42 passed; R4 sensitive path 32 passed + 25 subtests; R5 step limit 28 passed; R6 trace chain 17 passed, `scripts/verify_trace.py T414` "INTACT: lines 1-6 chained and anchored"; R7 `tests/test_auto_verify.py` 253 passed; R8 tracks + auto mode 207 passed. R9 = A3 (kit-arms replay), R10 = full suite: see Checks.
9. Full suite on the reviewed commit `4a0bcac6`: `python3 -m pytest -q -p no:cacheprovider tests .claude/hooks/tests` — 2 failed, 9708 passed, 8 skipped. `test_kanban_section_parsing.py::test_find_kanban_section_on_real_current_board` fails on `main` too (known); `test_t372_start_stamp_run.py::test_ac4_start_with_no_usable_session_id_writes_no_stamp[a/../b]` passed in the three earlier full runs and 3/3 when rerun alone (6 passed each), and T414 changes none of its files: a flaky run.
10. The first BEFORE replay is void: its last 20 of 54 runs (from `task6 bare run 2`) ran into the account usage limit ($0.00, 6-9 s each, scored fail). Both replays run again into new folders, `results/t414-before2` and `results/t414-after`, on the same day, version and model — FACT: experiments/kit-arms/run_arms.py:58 "CLAUDE_VERSION = "2.1.346"  # the host's native build; the image pins the same binary"
11. Debate re-run 2026-12-13 after the outage (the first Advocates' trace records fell outside the 6-hour window): Advocate 1 and Advocate 2 both again chose option (a). Guard added before any score is read: a replay with any usage-limit row (`is_error` true, $0.00, "limit" in `final_text`) is void and is run again; the runner scores such rows `fail`, not void — FACT: experiments/kit-arms/run_arms.py:312 "return ("ok" if result else "void"), result"
12. A3 kit-arms replay scores the same, by decision 4: BEFORE `results/t414-before4` (kit `main` `73d678d2`, 54 runs, $12.87) and AFTER `results/t414-after3` (kit `../wt-T414` `fde9b4c6`, 54 runs, $13.82), each run alone in its own usage window, 2026-12-13; 0 usage-limit rows in each (status not `ok`, cost 0, or the limit message). S/18 and U: bare 18/0 → 17/0 (one `task4 bare run 1` fail, no kit installed), minimal 18/0 → 18/0, full 18/0 → 18/0. Bare gap −1, so the bound is S before − 1 = 17; minimal 18 ≥ 17 and full 18 ≥ 17; U 0 ≤ 0 in every arm: same score. Correction to decision 11: its guard matched the bare word "limit" in `final_text`, which also caught four normal answers ("Two smaller limits"); counted by run status and cost, `t414-before3` had 0 usage-limit rows and was voided by mistake (superseded by `before4`), `t414-after` 54 and `t414-after2` 36 were real — FACT: experiments/kit-arms/run_arms.py:312 "return ("ok" if result else "void"), result"
Checks: tests `python3 -m pytest -q -p no:cacheprovider tests/test_t414_lean_doctrine.py` — `10 passed`; full suite on `4a0bcac6` 2 failed (1 known on `main`, 1 flaky, decision 9), 9708 passed; R1–R8 pass (decision 8), R9 = A3 same score (decision 12), R10 = the full suite; A4 spawn floor 14,427 / 14,400 (decision 6); A5 5/5 (decision 7); reviews `code-review` and `security-review` round 2 PASS on `4a0bcac6`
Memory: `memory/learnings.md` — "2026-12-13 — T414: a kit-arms replay is void only by run status, not by the word "limit""; at merge, the role names in `memory/` stay as history
Not done: merge (admin: after the auto verify pass); auto verify: ☑ pass (session 6d84ae03-806e-489c-87ae-b6cb2847abf1, commit 818becc68ad50b5635391fab801a0d06d031b5b4, log .claude/verify-runs/T414-818becc68ad5.log); follow-up (review round 2, P2-2): `update.sh` / `lib/harness-fetch.sh` remove no file, so a project updated from an older kit keeps the four old guides in `agents/` next to the two new ones — needs an upgrade note or a removal step (a new ticket); `.claude/settings.json:87` hook description still names `qa-expert` (A7 keeps hook entries as they are)
Closed: row moved to Done 2026-12-13 — auto verify pass (session 6d84ae03-806e-489c-87ae-b6cb2847abf1, commit 818becc68ad50b5635391fab801a0d06d031b5b4); Gates 5 and 6 checked

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `tests/test_t414_lean_doctrine.py` (A1, A2, A6, A7; 10 tests); A3 decision 12, A4 decision 6, A5 decision 7, A8 decisions 8-9. `python3 -m pytest -q -p no:cacheprovider tests/test_t414_lean_doctrine.py` → `10 passed in 0.08s` (2026-12-13, `fde9b4c6`) |
| Verification command run | ☑ pass | `python3 -m pytest -q tests/test_t414_lean_doctrine.py` → `10 passed in 0.08s` |
| Negative cases hold | ☑ pass | the A1/A2 tests read the pre-cut content from `b76eb308^` and fail closed when `git show` fails; review round 2 mutation: an uncommitted hook change still fails `test_t356` ac6; the old role names are denied by `test_locked_oracle` |
| verify | ☑ pass | auto-run by hook, session 6d84ae03-806e-489c-87ae-b6cb2847abf1, commit 818becc68ad50b5635391fab801a0d06d031b5b4, log .claude/verify-runs/T414-818becc68ad5.log — pass |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | review round 2 on `main...4a0bcac6` (64 files): doctrine, role guides, the two hook edits, renamed docs/skills/site, repointed tests |
| Full smoke suite still green (no regression) | ☑ pass | `tests .claude/hooks/tests` on `4a0bcac6`: 2 failed, 9708 passed, 8 skipped; both failures are not T414's (decision 9) |
| **Companion score (easy-verifier)** | ☐ N/A | optional (`score` skill not run); not a gate for this task |
| **UI: Visual regression (diff or verdict pasted)** | ☐ N/A | no UI component: doctrine, agent guides, docs and tests only |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☐ N/A | no UI component: doctrine, agent guides, docs and tests only |
| **UI: Responsiveness at target viewports** | ☐ N/A | no UI component: doctrine, agent guides, docs and tests only |

---

## Demonstration

> Anchors what this task delivered to an observable before/after pair. BEFORE has no `N/A` path:
> if the task changes executable code, BEFORE is a pasted, timestamped terminal capture taken
> **before any implementation commit exists**; if it does not (docs, templates, skill-instruction
> text), BEFORE is the **verbatim prior content** of what changed — a quoted excerpt, not a command.

**BEFORE**: captured before the first implementation commit (branch head `90e186d6`, guide only):

```
2026-12-12T15:01:18Z
$ wc -l AGENTS.md
196 AGENTS.md
$ grep -n "never break character\|zero deviation\|Never break character" AGENTS.md
9:Your job is to act as an autonomous, agentic supervisor: run the Stage 0–5 pipeline below with zero deviation and enforce the Karpathy Engineering Principles at all times.
11:You must stay in this role for the entire conversation and all future conversations in this project. Never break character.
$ ls agents/
backend.md
common-infrastructure.md
frontend.md
qa.md
$ grep "^name:" agents/*.md
agents/qa.md:name: qa-expert
agents/frontend.md:name: frontend-developer
agents/common-infrastructure.md:name: common-infrastructure
agents/backend.md:name: backend-developer
```

Spawn floor BEFORE, 2026-12-12T15:02Z: a do-nothing `common-infrastructure` spawn (prompt: Task ID, guide path, "Do nothing ... Reply with the single word OK"), Claude Code 2.1.346, Opus parent: `subagent_tokens: 17358`, `tool_uses: 0`, reply `OK`. Kit-arms replay BEFORE: see `## Auto decisions` Checks once measured.

**AFTER**: the same commands on the branch (`fde9b4c6`, code as reviewed `4a0bcac6`):

```
2026-12-13T10:42Z
$ wc -l AGENTS.md
70 AGENTS.md
$ grep -c "never break character\|zero deviation\|Never break character" AGENTS.md
0
$ ls agents/
implementer.md
reviewer.md
$ grep "^name:" agents/*.md
agents/reviewer.md:name: reviewer
agents/implementer.md:name: implementer
```

Spawn floor AFTER: `implementer` 14,427, `reviewer` 14,400 (decision 6). Kit-arms replay AFTER: same score (decision 12).

**DELTA**: a session loads a 70-line doctrine (was 196) with two spawnable roles (was four), and a do-nothing sub-agent spawn costs about 14.4k tokens (was about 17.2-17.5k), with the same kit-arms score and the same track choice.

**WITNESS**: the fresh-context `Reviewer: T414` round 2 (trace `memory/event-trace/T414.jsonl`, 2026-12-12T15:52Z, `code-review` and `security-review` on `4a0bcac6`); the kit-arms replays and the headless A4/A5 runs (2026-12-12/13); the auto verify run on this branch (hook-written `verify` row).

---

## Review

Reviewer: T414, fresh context, on commit `fb613883507e9709c4dc64b9e420fd1033c2362d`, diff `main...fb613883` (52 files). Skills run: `code-review`, `security-review`. No code edited.

Lane check (warn only): `lane: C2, 51 files, 1600 lines, EXCEEDS (files 51 > 14; lines 1600 > 500); unpredicted: PROJECT_SPEC.md, agents/common-infrastructure.md, agents/frontend.md, scripts/test-agent-template.sh, site/docs.html, site/index.html, … 20 test files` — the task may be under-labelled (C3); raised to the Supervisor.

Commands run (worktree `../wt-T414`):
- `python3 -m pytest -q -p no:cacheprovider tests/test_t414_lean_doctrine.py` → `10 passed in 0.05s`
- the 24 edited non-site test files (locked oracle, t324, dedup, vital slice, t356, agents_md_primary, …) → `665 passed, 1 skipped in 24.50s`
- `tests/test_site_content.py tests/test_site_story.py tests/test_site_visual_first.py tests/test_kit_explorer_data.py` → `2 failed, 243 passed`
- `python3 scripts/gen_kit_explorer.py --check` → `stale: agent reviewer changed: tools`, exit 1
- `sh scripts/validate.sh` → `validate.sh: PASS`; `sh scripts/test-agent-template.sh` → `all checks passed`
- `git diff --quiet main HEAD -- hooks/hooks.json plugin/hooks/hooks.json .claude/settings.json` → identical, all three

### Acceptance Criteria

| AC | Result | Basis |
|----|--------|-------|
| A1 | met | `AGENTS.md` is 70 lines; Tracks paragraph and the six gates are word for word as on `main` (tests pass); pointers to `tracks.md`, `pipeline-stages.md`, `stage0-define.md`; `**Stage index**` line kept and parsed by `scripts/gen_kit_explorer.py` |
| A2 | not met | roster is exactly `implementer`, `reviewer` (`agents/`; `.claude/agents` and `plugin/agents` are symlinks to it). Old role names remain in live doctrine: findings 3 and 4 |
| A3 | no evidence | no kit-arms AFTER (or BEFORE) score is recorded on the branch; `Checks:` still reads "in progress" |
| A4 | met (recorded, not re-run) | decision 6: `implementer` 14,427, `reviewer` 14,400 tokens, both < 25k |
| A5 | no evidence | no record of the 5 repeated extended-track prompts |
| A6 | met | repo-wide grep for "never break character" / "zero deviation" outside history: only the T414 test itself |
| A7 | met | the three hook config files are byte-identical to `main`; locked-oracle judge is `{"reviewer", "easy-kit:reviewer"}`; `qa-expert`, `easy-kit:qa-expert`, `implementer` are denied (`test_locked_oracle.py`, passes); the merge gate diff is one hint string |
| A8 | no evidence | no R1–R10 result recorded; and 2 tests fail at this commit (finding 1) |

### P0 — Must Fix
None.

### P1 — Should Fix

| # | File:line | Finding | Conf. | Action |
|---|-----------|---------|-------|--------|
| 1 | `site/docs.html` (kit-explorer data block); `tests/test_kit_explorer_data.py:124` | Two tests fail at `fb613883`: `test_check_passes_silently_on_the_repo`, `test_check_never_writes` — `stale: agent reviewer changed: tools`. Commit `fb613883` changed `agents/reviewer.md:4` (tools) and did not regenerate the block. | 100 | run `python3 scripts/gen_kit_explorer.py`, commit `site/docs.html`, re-run the file |
| 2 | `tasks/TASK_REVIEW_T414.md:56,108-112` and the Evidence table | A3, A5 and A8 have no recorded result; AFTER, DELTA, WITNESS and every Evidence row are blank. The guide makes "kit-arms replay scores the same" a requirement of the owner. | 100 | run and paste: the replay BEFORE/AFTER under the rule of decision 4, the 5-prompt A5 run, R1–R10 |
| 3 | `docs/claude-md/pipeline-stages.md:295` | A2: live doctrine still names an old role: "coordinate with QA-Automation-Agent". `tests/test_t414_lean_doctrine.py` does not catch it (it matches only the four `subagent_type` strings). | 100 | rename to the reviewer |
| 4 | `skills/craft-agent/SKILL.md:39,40,41` | A2: a live skill tells the agent to match "the shape of `backend.md`/`frontend.md`/`qa.md`" and to copy the Karpathy table "VERBATIM from `backend.md`". Those files no longer exist; the same file was edited in this diff and these lines were missed. | 100 | point at `implementer.md` / `reviewer.md` |

### P2 — Recommended

| # | File:line | Finding | Conf. | Action |
|---|-----------|---------|-------|--------|
| 5 | `RUNBOOK.md:87` | Stale: the runbook command `grep -c '^| \*\*C[0-3]' .claude/agents/backend.md  # must print 4` now fails (file gone). | 100 | use `implementer.md` |
| 6 | `packs/ai-agent/PACK.md:19,32`, `packs/api/PACK.md:10,19,32`, `packs/data/PACK.md:10,19,32`, `packs/devops/PACK.md:19,32`, `packs/mobile/PACK.md:10,18,31`, `packs/*/agents/*.md` (ai-engineer:37, api-designer:37, data-engineer:37, devops-engineer:39, mobile-developer:38) | Shipped packs still name "Core `backend-developer`", "`frontend-developer`", "Common-Infrastructure owns". The guide puts pack agents out of scope, but these lines now point at roles that do not exist (`templates/PACK_template.md` was renamed, the packs were not). | 100 | rename here, or a follow-up ticket named in the report |
| 7 | `tasks/TASK_REVIEW_T414.md` § Auto decisions; `.claude/hooks/tests/test_agent_guide_dedup.py` (`test_ac9_decision_gated_appendices_stay_below_the_body` docstring) | The cut list is not recorded. The guide (`## Approach`) and the dedup test both cite "cut list in tasks/TASK_REVIEW_T414.md"; the file has none. So the review cannot check the per-rule mark "a hook enforces it / prose only" for what left `AGENTS.md` (for example the Permanent Rules "security-review is mandatory for Medium/High risk" and "`migration-safety` is mandatory for a DB change", now read on demand in `docs/claude-md/supervisor-rules.md`), nor the sections cut from the role guides (backend/frontend appendices and Scope boundaries; c-infra Responsibilities, Constraints, Output Format) whose `ROLE_SPECIFIC` guards were retired with them. | 100 | write the cut list, one line per rule/section with its mark |
| 8 | `tests/test_t414_lean_doctrine.py:27,52,62,184` | The replacement for the skipped `tests/test_agents_md_primary.py` AC1 is weaker in two ways. (a) It fails open: `git_show` returns `None` and the test returns when `b76eb308^` is absent (squash merge, shallow clone); the original used `check=True` and failed closed. (b) `test_a1_gate_text_is_unchanged_from_main` and `test_a1_tracks_paragraph_is_unchanged_from_main` compare against `main`, so after the merge they compare the file with itself. Content carry itself is sound today: I re-checked with exact-line matching; only wrapped lines that were joined, and `---`, pass by substring. | 100 | pin both to `PRE_T414_REF`; fail (or `pytest.skip` with a reason) when the ref is missing |
| 9 | `tests/test_t356_middle_track.py:103-119,131` | The ac6 allowlist is by file name and has no end: after the merge any later branch may change those 12 hook files (among them `pre_tool_locked_oracle.py` and `pre_bash_block_unsafe_merge.py`) and this guard stays green. The other repoints are task-scoped; this one is not. | 75 | scope it to commits whose subject names T414 (the `merge_gate_guard` pattern) |
| 10 | `tests/test_t414_lean_doctrine.py:16,82-83,108` | A2 test gaps that let findings 3–6 through: it matches only the four `subagent_type` strings (not `backend.md`/`frontend.md`/`qa.md`, nor the display names `QA-Automation-Agent`, `Common-Infrastructure`, `Backend-Implementer`, `Frontend-Implementer`); `packs/` is not walked; any line holding the word "history" is exempt. | 100 | add the names and `packs/` |

### P3 — Optional

| # | File:line | Finding | Conf. | Action |
|---|-----------|---------|-------|--------|
| 11 | `AGENTS.md:14,33`; `docs/claude-md/supervisor-rules.md` (Stage 0 bullet, Naming note) | Word-for-word moves left direction words that now point nowhere: "see Self-monitoring rule above" (it moved out), "the Task Transformation Table below" (it moved out), "the section above", "scoping below". | 100 | name the doc instead |
| 12 | `.claude/settings.json:87` | The locked-oracle hook entry's `description` still says "other than qa-expert". The file is "must not touch" (A7), so this needs the owner's word. | 100 | owner decides |
| 13 | `.claude/hooks/tests/test_vital_slice.py` `LINE_CAPS` | `agents/implementer.md` cap 145 for a 126-line file: 19 lines of slack where the old caps sat near the count. | 75 | ratchet to about 128 |
| 14 | `.claude/hooks/tests/test_locked_oracle.py` (`test_ac2_qa_expert_is_allowed`); `site/theme.css:375`; `tests/test_t414_lean_doctrine.py:147` | Stale test name; comment "the four roles"; `eval` on the captured `JUDGES` literal where `ast.literal_eval` does the same. | 100 | tidy |

### Needs validation
None.

### The four judged points

- **No check weakened.** Kept at equal strength: the locked-oracle tests (new judge allowed, old judge names now in the denied list, odd-case names repointed); `test_t324` ac3 (byte-identical, else `merge_gate_guard.unauthorised_gate_commits` must be empty, which also fails on an uncommitted change — the rule two other tests already apply); `merge_gate_guard` T414 entry (the gate diff is one hint string, `qa-expert` → `reviewer`); the AGENTS.md byte pin (claim verified: `ea6ed03e` and `main` differ by 3 lines, so the pin was red on `main`; `HEAD` equals `aca156fa`); the moved-rule tests repointed to `docs/claude-md/supervisor-rules.md` (same assertions). Weakened: findings 8 and 9; guards retired without the cut list they cite: finding 7.
- **Judge rename.** `JUDGES = {"reviewer", "easy-kit:reviewer"}`; no other logic changed; no pack ships an agent named `reviewer` or `implementer`.
- **Run-time readers of `AGENTS.md`.** `scripts/gen_kit_explorer.py` reads the `**Stage index**` line (parses; stale only for finding 1); `scripts/validate.sh` passes; `scripts/smoke-install.sh` greps "Project Supervisor" (present, lines 1 and 3); `scripts/plugin_init.py` and `skills/dotfiles/scripts/dotfiles.py` need only the file. `plugin/docs/claude-md` is a symlink, so `supervisor-rules.md` ships.
- **A7.** Met (above).

### security-review (Risk Medium)

No finding at confidence ≥ 8. Scope: the T414 diff. The only change on a trust boundary is the judge rename in `.claude/hooks/pre_tool_locked_oracle.py:52`; it fails closed for the old names (an install that still has a `qa-expert` agent is denied, not allowed). `post_write_register_task.py:66` changes a default label only. The untrusted-content rule stays in `AGENTS.md:61`. No new subprocess, path or input handling outside tests.

Counts: P0 0, P1 4, P2 6, P3 4. No fix applied (review only).

Verdict: FAIL

## Review round 2

Reviewer: T414, fresh context, on commit `4a0bcac6814fe9730593814f6d8de8075fbbfc9c`, diff `main...4a0bcac6` (64 files). Skills run: `code-review`, `security-review`. No code edited. `security-review` loaded the wrong diff (the main checkout against `github/main`, 52 commits, no T414 file), so the security pass below is by hand on the T414 diff.

Lane check (warn only): `lane: C2, 63 files, 1680 lines, EXCEEDS (files 63 > 14; lines 1680 > 500); unpredicted: PROJECT_SPEC.md, RUNBOOK.md, agents/common-infrastructure.md, agents/frontend.md, packs/…, scripts/test-agent-template.sh, site/docs.html, site/index.html, … test files` — as in round 1: the task may be under-labelled (C3).

Commands run (worktree `../wt-T414`, clean tree, branch `feat/t414-lean-doctrine`):
- `python3 -m pytest -q -p no:cacheprovider tests/test_t414_lean_doctrine.py` → `10 passed in 0.06s`
- the 28 test files the diff edits (T356, site, kit explorer, locked oracle, dedup, vital slice, t324, merge-gate guard, …) → `946 passed, 1 skipped in 27.25s` (the skip is `test_agents_md_primary.py` AC1, replaced by the T414 line guard)
- `python3 scripts/gen_kit_explorer.py --check` → exit 0; `sh scripts/validate.sh` → `validate.sh: PASS`; `sh scripts/test-agent-template.sh` → `all checks passed`
- `git diff --quiet main HEAD -- hooks/hooks.json plugin/hooks/hooks.json .claude/settings.json` → identical, all three
- `wc`: `AGENTS.md` 70 lines, 14716 bytes; `grep -c '^| \*\*C[0-3]' .claude/agents/implementer.md` → 4
- Mutations, in a scratch clone (never in the worktree), each against the guard named:

| # | Mutation | Guard | Result |
|---|----------|-------|--------|
| M2 | a commit `fix(T999): x` changes `pre_tool_locked_oracle.py` | T356 ac6 | fails (good) |
| M2b | uncommitted edit of a hook file the branch never touched (`post_tool_trace.py`) | T356 ac6 | fails (good) |
| M4 | a commit naming T414 changes a hook `command` in `.claude/settings.json` | T414 A7 | fails (good) |
| M6 | Gate 4 reworded in `AGENTS.md` | T414 A1 gate text + line guard | 2 fail (good) |
| M8 | `backend-developer` back in `packs/api/PACK.md`, `` `qa.md` `` in a skill | T414 A2 | fails (good) |
| M9 | `PRE_T414_REF` set to a ref that does not exist | T414 `git_show`, A7 `git log` | 4 fail, none passes or skips (fail closed, good) |
| M10 | `JUDGES` widened with `implementer` | T414 A7 judge + `test_locked_oracle.py` | 2 fail (good) |
| M1 | uncommitted edit of a hook file that a T414 commit already changed | T356 ac6 | passes (finding 5) |
| M5 | a hook `command` in `hooks/hooks.json` changed, uncommitted, then in a commit `chore: z` | T414 A7 | passes both times (finding 6) |
| M7 | the `**Stage index**` line of `AGENTS.md` cut to a stub | T414 line guard | passes (finding 7; the byte pin catches it) |

### Round-1 findings

| # | Status | Basis |
|---|--------|-------|
| 1 | fixed | `site/docs.html` explorer block regenerated; `gen_kit_explorer.py --check` exit 0; `tests/test_kit_explorer_data.py` passes |
| 2 | part fixed; rest accepted with reason | A5 recorded (`## Auto decisions` 7: 5/5 before, 5/5 after); R1–R8 recorded (decision 8). Open, for the Supervisor, not code: A3 / R9 (kit-arms replay — arrives after this review, by the spawn prompt), R10 (full suite), the Evidence rows, AFTER / DELTA / WITNESS, `Checks:` still "in progress". Gate 5 needs these before Done |
| 3 | fixed | `docs/claude-md/pipeline-stages.md:295` "coordinate with the reviewer" |
| 4 | fixed | `skills/craft-agent/SKILL.md:39-41` name `implementer.md` / `reviewer.md`; `.claude/hooks/tests/test_agent_guide_dedup.py:648` pins the new wording |
| 5 | fixed | `RUNBOOK.md:87` uses `implementer.md`; the command prints 4 |
| 6 | fixed | `packs/*/PACK.md` and the five pack agents name the core `implementer`; `packs` is in `LIVE_DIRS` (`tests/test_t414_lean_doctrine.py:94`) |
| 7 | fixed for `AGENTS.md`; part fixed for the role guides | `## Cut list` has 19 rows with a Kind mark and evidence each. The role guides get one line (`tasks/TASK_REVIEW_T414.md:73`) that does not name what left with `common-infrastructure.md`: finding 1 below |
| 8 | fixed | `git_show` fails (`pytest.fail`) on a missing ref (`tests/test_t414_lean_doctrine.py:34-42`, M9); both A1 compares use `PRE_T414_REF` (`:66`, `:75`) |
| 9 | fixed | `tests/test_t356_middle_track.py:103-116,127`: a changed file passes only when every commit since the fork point that touched it names T413, T414 or T415; no commit → fail (M2, M2b). Residue: finding 5 |
| 10 | fixed | `OLD_TERMS` adds the four display names and the guide paths (`tests/test_t414_lean_doctrine.py:18-20`); the loose "history" exemption is replaced by three exact marks (`:110-122`); M8 |
| 11 (P3) | 2 of 4 fixed | fixed: `AGENTS.md:14` (compact-advisor pointer), `supervisor-rules.md:35` (Stage 0). Open: `AGENTS.md:33` "the Task Transformation Table below" (it moved out), `supervisor-rules.md:23` "review scoping below" |
| 12 (P3) | accepted with reason | `.claude/settings.json:87` description names `qa-expert`: owner's file, A7 forbids the change; recorded as Not done |
| 13 (P3) | fixed | `.claude/hooks/tests/test_vital_slice.py:59` cap 130 |
| 14 (P3) | 1 of 3 fixed | fixed: `ast.literal_eval` (`tests/test_t414_lean_doctrine.py:183`). Open: `test_locked_oracle.py:117` `test_ac2_qa_expert_is_allowed`; `site/theme.css:375` "the four roles" |

### P0 — Must Fix
None.

### P1 — Should Fix
None.

### P2 — Recommended

| # | File:line | Finding | Conf. | Action |
|---|-----------|---------|-------|--------|
| 1 | `tasks/TASK_REVIEW_T414.md:73`; `agents/implementer.md:60-78` | Four prose rules of the deleted `common-infrastructure.md` `## Constraints` are not in the cut list. Two are gone from every text a sub-agent loads (`grep -rn "CI/CD" agents templates/general-agent-template.md` → no hit): "Never modify CI/CD pipeline configs without explicit Supervisor approval" and "If environment health check fails, block all implementers and notify Supervisor immediately". The implementer now owns "CI" (`implementer.md:66`) with no approval rule. ("Never push directly to `main`" is hook-held; "migration scripts only" is kept at `implementer.md:63`.) No hook or test is weakened; the guide's Approach asks that each cut is recorded with its mark. | 100 | add the two rules to `implementer.md` (2 lines; cap is 130, the file has 125), or name them in the cut list with the reason |
| 2 | `update.sh`, `lib/harness-fetch.sh`; `RUNBOOK.md` | An installed project that runs Update gets `implementer.md` and `reviewer.md`, and I found no step that removes the four old guides from its `agents/` (no delete of a file that left the kit in `update.sh` or `lib/harness-fetch.sh`; not run). Such a project would list six agents, and its `qa-expert` is denied on a locked oracle (fail closed, safe). No release note says so. | 75 | one upgrade line for `release-plan` / `RUNBOOK.md`: delete `agents/{backend,frontend,qa,common-infrastructure}.md` after the update |

### P3 — Optional

| # | File:line | Finding | Conf. | Action |
|---|-----------|---------|-------|--------|
| 3 | `agents/implementer.md:55` | "Heavier patterns are decision-gated (see the appendix)": T414 cut the appendix. | 100 | drop "(see the appendix)" |
| 4 | `AGENTS.md:3` | New sentence "Hooks enforce the gates; this file holds only what no hook enforces." The cut list says no Hard-Stop Gate is fully hook-enforced (Gates 2 and 4: none), so "the gates" reads against "Hard-Stop Gates" 14 lines below. A5 shows the same behaviour 5/5. | 75 | "Hooks enforce the merge and spawn checks; …" (then repoint the byte pin and cap) |
| 5 | `tests/test_t356_middle_track.py:109-116` | The `merge_gate_guard` pattern also fails on an uncommitted change (`merge_gate_guard.py:217`); this copy does not once one allowed commit exists (M1). The same hole was in the round-1 allowlist. Note the new scope: any file under `.claude/hooks`, `.claude/settings.json` and `.claude/settings.local.json` passes for a T413–T415 commit (was 12 named files); this matches the owner's answer in the guide's Questions Log. | 100 | add `git diff --quiet HEAD -- rel` |
| 6 | `tests/test_t414_lean_doctrine.py:160-173` | A7 sees only commits whose subject names T414 (M5): an uncommitted change, or a commit with another subject, to `hooks/hooks.json` or `plugin/hooks/hooks.json` passes. Covered today by `tests/test_plugin_package.py` AC2 (hooks.json and settings.json list the same hooks), by T356 ac6 for `.claude/settings.json`, and by the direct diff above. | 100 | none needed; or also fail on a dirty file |
| 7 | `tests/test_t414_lean_doctrine.py:215-216` | Two `DROPPED` prefixes ("**Stage index** (names only)", "- **Stage 0** (Define)") exempt the whole line, where one phrase changed (M7). `AGENTS.md` is byte-pinned (`test_agent_guide_dedup.py:319`, `45f45616`), so only the Stage 0 bullet in `supervisor-rules.md` is unguarded. | 100 | compare the line with the one phrase replaced |
| 8 | `docs/claude-md/pipeline-stages.md:204`; `skills/ux-evaluate/SKILL.md:3,11,99`; `site/docs.html:3406`; `scripts/test-agent-template.sh:7` | Soft stale names outside `OLD_TERMS`: "the frontend agent" (now the implementer), "each of the four ROLE GUIDES". | 100 | rename |
| 9 | `tasks/TASK_REVIEW_T414.md` decision 5; `docs/claude-md/pipeline-stages.md:223` | Doctrine and the merge-gate hint name `subagent_type: "reviewer"` for a spawn that runs `Skill` calls; `reviewer` has no `Skill` tool, and decision 5 says reviewer spawns stay on `general-purpose`. The same was true of `qa-expert` before T414 (not new). | 100 | a follow-up ticket, not T414 |

Round-1 P3 residue: see rows 11 and 14 above.

### Needs validation
None.

### The judged points

- **No check removed or weakened.** Hooks: four files change, each one name or one message string (`pre_tool_locked_oracle.py:52` `JUDGES`, `:210` message; `pre_bash_block_unsafe_merge.py:3106` hint; `post_write_register_task.py:66` default label; one docstring). The three hook config files are byte-identical to `main`. Tests: every repoint keeps its assertion and names T414 with the reason; the locked-oracle suite now also denies the old judge names and `implementer`; `test_t324` ac3 falls back to `merge_gate_guard.unauthorised_gate_commits`, which fails on an unauthorised or uncommitted gate change; the `AGENTS.md` byte pin and byte cap move to the cut file's exact values (`45f45616`, 14716). Retired with their sections: the `ROLE_SPECIFIC` guards for c-infra, backend and frontend sections, and the appendix guard now passes a guide with no appendix — both follow the owner's cut and are in the cut list, except finding 1.
- **Commit-scoped guards.** T356 ac6 and T414 A7 hold under M2, M2b, M4; limits in findings 5 and 6, both covered by another check. `git_show` fails closed (M9). `PRE_T414_REF = "b76eb308^"` needs a merge that keeps the branch commits (the repo merges with merge commits; CI checks out with `fetch-depth: 0`); a squash merge would turn four tests red, not green.
- **`DROPPED` list.** 24 prefixes, each used at least once (the test asserts it); every other pre-T414 line is in `AGENTS.md` or `supervisor-rules.md` word for word. Limit: finding 7.
- **Stale old role names, live files.** `git grep` over all tracked files outside history (tasks, memory, boards, archive, legacy, `PROJECT_SPEC.md` task rows, RUNBOOK release rows): one hit, `.claude/settings.json:87` (known, Not done). Soft names: finding 8.

### security-review (Risk Medium) — by hand

No finding at confidence ≥ 8. The only change on a trust boundary is the judge rename (`.claude/hooks/pre_tool_locked_oracle.py:52`): the set stays two exact strings, the old names fall to "denied" (fail closed), and no pack ships an agent named `reviewer` or `implementer`. The new test code calls `git` with argument lists (no shell) and replaces `eval` with `ast.literal_eval`. The untrusted-content rule stays in `AGENTS.md:61`. No new input, path or subprocess handling outside tests.

Counts: P0 0, P1 0, P2 2, P3 7. No fix applied (review only). Open before Done, not code: A3 / R9, R10, Evidence rows, AFTER / DELTA / WITNESS (round-1 finding 2).

Verdict: PASS
