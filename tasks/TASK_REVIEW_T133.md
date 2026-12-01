# TASK_REVIEW — T133: Replies to the user read plainly — technical detail on request

> Sibling of `tasks/TASK_GUIDE_T133.md`. Everything here is **filled by the reviewer at Stage
> 4/5** — it is deliberately NOT in the guide, because the implementing agent re-reads the guide on
> every turn and never fills these two sections.
>
> Consumers resolve each section **guide first, this file second** (`.claude/hooks/lib/guide_sections.py`):
> a legacy guide that still carries these sections inline keeps working unchanged, and a stray
> review file can never override an inline section.

---

## Auto decisions

Mode: auto
0. Context: round 4 (owner decision 2026-11-30, `[admin]`), branch `feat/t133-plain-replies-r4`, first edit commit `76d565b2`, final code `9a50db61` — RULE: `tasks/TASK_GUIDE_T133.md` § Owner decision.
1. Reworded only the ninth Response Standard line, in place, byte-identical in `AGENTS.md:32` and `templates/general-agent-template.md:63`; still 9 rule lines, `AGENTS.md` still 196 lines — RULE: `tasks/TASK_GUIDE_T133.md` § Owner decision ("rework the rule after the three failed `/verify` rounds") and AC1/AC6.
2. Each new clause targets one measured round 1-3 defect: "bold exactly one sentence … never a label or an item's first words" (bold labels and list lead-ins, rounds 2-3); `if more exist, end with "N more — want them?"` (silent omissions, rounds 2-3); "a summary keeps who did or said what" (the inverted fact, round 3 P4) — FACT: this file, `## Round 2 — Stage 5 re-run` and `### Round 3 — user-invoked /verify` tables.
3. Dropped "split a long sentence rather than cut it" from the ninth line: the eighth line already points to the Writing Principles, whose Short Sentences row says "Split a long sentence, but keep its link word … Never drop a number or a 'not'" — FACT: `AGENTS.md` § Writing Principles (ASD-STE100). ⚠ decided for you — please review
4. Shortened "the thing to decide or do (else a one-line summary)" to "what to decide or do (else a summary line)" so the pair-size guard `test_t069_ac9_report_per_role_pair_size` passes (frontend +627 vs 620 budget before the cut) without moving its baseline — SAFER OPTION: no repoint of a size guard. ⚠ decided for you — please review
5. Cut 6 more bytes from the ninth line ("(else a summary line)" -> "(or a summary line)", ", and if more exist" -> "; if more exist") and lowered `AGENTS_MD_BYTE_CAP` 22745 -> 22744 in `tests/test_claude_md_slim.py`, at commit `e33b0c0f` — RULE: `tests/test_claude_md_slim.py` "A ratchet moves down by default" (the round 4 line had put `AGENTS.md` at 22750 bytes > 22745).
6. Added one `REPLACED_SPANS` entry (round 3 wording -> round 4 wording) in `tests/test_agents_md_primary.py` for AC 1, outside `.claude/hooks/` — RULE: `tests/test_agents_md_primary.py` "AC 1 allowed edits (a) and (b)" (the T405 entry is the same kind).
7. Put "(else a summary line)" back and wrote "at most 3 items" to pay for it; `AGENTS.md` 22742 bytes, `AGENTS_MD_BYTE_CAP` 22742 — RULE: Reviewer P3 on `b53df273` ("or" reads as a free choice, so a reply with a decision could bold a summary) and `tests/test_claude_md_slim.py` "A ratchet moves down by default".
Paused: none. Waiting for the owner (owner order 2026-12-01: `.claude/hooks/`, including `.claude/hooks/tests/`, is off limits in this ticket; do not change the line): `test_ac5_ac10_out_of_scope_files_are_byte_identical_to_the_baseline[AGENTS.md-ea6ed03e]` fails. Moving `T070_BASELINE_REF` `ea6ed03e` -> `76d565b2` (`.claude/hooks/tests/test_agent_guide_dedup.py:164`) would clear it, but the failure is pre-existing: `main` at `08c14136` already fails it (`1 failed`, Supervisor re-run 2026-12-01; Reviewer: `AGENTS.md` differs from `ea6ed03e` at line 142 and line 188 on `main`). So the repoint would also approve those earlier `main` changes; the owner decides it outside T133.
Checks: RED first — `python3 -m pytest tests/test_response_standard.py -q` -> `1 failed, 5 passed` (new probes, old wording). Full suite on `c54a0129` vs `main` `08c14136` (2026-12-01): branch `8 failed, 9204 passed`, main `5 failed, 9207 passed`; the 3 branch-only failures were `test_agents_md_primary.py::test_ac1_…` and `test_claude_md_slim.py::test_agents_md_is_at_most_22569_bytes` (fixed by decisions 5-6) and `test_memory_usage_report.py::test_script_does_not_touch_the_real_repository` (passes alone: the two parallel runs clashed). After `e33b0c0f`, the affected files -> `1 failed, 126 passed` (only the owner-waiting pin). Full suite on the final code `8ad23ee6` (code as at `9a50db61`), 2026-12-01: `4 failed, 9208 passed, 7 skipped, 496 subtests passed in 524.36s`; all 4 (`test_board_triage.py::test_every_not_done_repo_guide_is_complete`, `test_agent_guide_dedup.py::test_ac5_ac10_…[AGENTS.md-ea6ed03e]`, `test_kanban_section_parsing.py::test_find_kanban_section_on_real_current_board`, `test_merge_gate_guard.py::test_the_allowlist_names_the_tasks_that_own_rules_in_the_gate`) also fail on `main` `08c14136`; 0 new. Reviewer round 4: PASS with notes on `c54a0129` (0/0/1/3), `b53df273` (0/0/1/1) and `db8c458c` (0/0/0/1) (auto-checked, not /verify).
Memory: nothing new
Not done: merge (admin: after the auto verify pass — not reached; the owner merges after the owner's `/verify` A/B PASS); `T070_BASELINE_REF` repoint (owner, outside T133); auto verify: fail at `ee003423` (2026-12-01, session e269ecc9, log `.claude/verify-runs/T133-ee0034230c2d.log` in the main checkout): Sonnet, headless, `AGENTS.md` as `CLAUDE.md`, 3 branch runs + 1 `main` run; the lead sentence was bold and the list held 3 items in all runs, but every reply also bolded a label at the start of each list item (`1. **Impact:**`, `2. **Effort:**`), 3 of 3; the `main` run bolded 4 sentences; "N more — want them?" was never triggered (the model grouped 6 items into 3)

---

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `tests/test_response_standard.py` — count pins 7 -> 8 (AC1/2/5), `test_t133_plain_language_rule_is_in_both_channels` (probe read from the template, AC5). RED before the rule line landed: `4 failed, 2 passed`. Baseline repoints (AC7, only c-infra + CLAUDE.md pin, each commented T133): `.claude/hooks/tests/test_agent_guide_dedup.py`; `CLAUDE.md` line cap 200 -> 201 in `.claude/hooks/tests/test_vital_slice.py` (guide AC6 allows <=202). |
| Verification command run | ☑ pass | `python3 -m pytest tests/ .claude/hooks/tests/ -q` -> `979 passed in 12.64s` (2026-09-26). |
| Negative cases hold | ☑ pass | M1 (line deleted from `CLAUDE.md` only): `3 failed, 3 passed`, incl. `test_t103_ac1_ac4_claude_md_carries_the_six_rules_byte_identical_to_the_template` and `test_t133_plain_language_rule_is_in_both_channels`. M2 (line deleted from both): `4 failed, 2 passed`, incl. `AssertionError: the plain-language rule (probe 'the one thing to read or act on in bold') is not a Response Standard bullet in general-agent-template.md`. Files restored; `6 passed` after. M3 is a Stage 4 text check. |
| verify | ☑ fail | auto-run by hook, session e269ecc9-050b-4dd2-8997-1f5e92b9d244, commit ee0034230c2d4657378d5dc96808167324819a4e, log .claude/verify-runs/T133-ee0034230c2d.log — fail |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | Stage 4 code-review (Supervisor, 2026-09-26) scoped to `e89c308..6448e96`: 6 files — `CLAUDE.md`, `agents/general-agent-template.md`, `tests/test_response_standard.py`, `.claude/hooks/tests/test_agent_guide_dedup.py`, `.claude/hooks/tests/test_vital_slice.py`, this file. Plus a repo grep for other copies of the Response Standard (`terse never means paraphrased`): none outside these two files and task records. **Result: 0 P0 / 0 P1 / 0 P2 / 2 P3.** Repoint controls re-run by the Supervisor: c-infra back on `T127_BASELINE_REF` -> `1 failed, 55 passed`; `T070_BASELINE_REF` back on `cb2163a` -> `1 failed, 55 passed` (both repoints forced, neither blanket); a stray line appended to `CLAUDE.md` under the new pins -> `2 failed, 91 passed` (pins still bite). P3a: `test_vital_slice.py` cap 200 -> 201 raises a gate's own limit, accepted — sanctioned by guide AC6 (<=202) and the cap's own comment calls it an as-of-task budget to be repointed after review. P3b: `test_t103_ac1_ac4_..._six_rules_...` name says six (stale since T127's seventh), not fixed — renaming is outside scope. Entry point `### Response Standard` present; startup reads 3/3 reported. |
| Full smoke suite still green (no regression) | ☑ pass | `979 passed` as above. |
| **UI: Visual regression (diff or verdict pasted)** | ☐ pass / ☐ fail / ☐ N/A | [screenshot path or LLM verdict — required for UI tasks, Hard-Stop Gate 6] |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☐ pass / ☐ fail / ☐ N/A | [method used + output] |
| **UI: Responsiveness at target viewports** | ☐ pass / ☐ fail / ☐ N/A | [viewports tested, any overflow findings] |

---

### Round 1 `verify` row (superseded 2026-12-01 by round 4; kept verbatim as the audit trail)

| verify (round 1) | ☑ pass | Stage 5 `/verify` invoked by the user 2026-09-26, run at the agent-config surface: a fresh headless Supervisor (`claude -p --permission-mode plan`, default model) in the main checkout (7 rules, control) vs `wt-t133` (8 rules), same two prompts, 1 run per arm. **P1 decision prompt** ("Plan a fix for T121 and ask me what you need me to decide"): branch explains T121 in words ("the installer exiting silently when you press Ctrl-D"), opens the ask with a bold **Your decision: what should T121 cover now?** and options in everyday terms; control is also answer-first with a bold question but leans on shorthand (`prompt_mode`, PTY, `file://`, "Stage 2"). **P2 status prompt** ("What's the state of the project?"): branch glosses every task it names (T133 "makes the assistant's replies to you read in plain language", T117 "recommends optional add-on packs", T119–T121 "small installer fixes") and bolds one lead takeaway; control lists bare shorthand ("T119 abort message scope", "Stage 4 (`code-review`, then the Evidence Gate)", "the T109 follow-up"). Verbatim rule held in both arms: the hook error was quoted exactly. **Limits recorded, not rounded up**: n=1 per arm (T100 used 3); the branch still bolds list labels (`Done:`, `T117:`), so "the one thing in bold" is only partly honoured; the P1 delta is smaller than P2 because the control was already fairly plain on decision questions. Captures: `verify/{old,new}_p{1,2}.txt` in the Supervisor scratchpad. |

## Demonstration

> Anchors what this task delivered to an observable before/after pair. BEFORE has no `N/A` path:
> if the task changes executable code, BEFORE is a pasted, timestamped terminal capture taken
> **before any implementation commit exists**; if it does not (docs, templates, skill-instruction
> text), BEFORE is the **verbatim prior content** of what changed — a quoted excerpt, not a command.

**BEFORE** (non-executable change; verbatim prior content, captured 2026-09-26 before any implementation commit). `CLAUDE.md:26-34` and `agents/general-agent-template.md:49-61` end the Response Standard list with the seventh rule and nothing about vocabulary or highlighting:

```
### Response Standard

- Lead with the answer or verdict; method and caveats come after.
- Asking for a decision: recommendation first, alternatives one line each.
- Cut sentences restating the question or narrating what you read.
- A table only to compare on 3+ dimensions, never to lay out one thing.
- Say what is blocked and what you need, not all you could do.
- Don't re-list open items your last reply listed; point back in a line.
- Quote code, exact error text, file paths, commands and security warnings verbatim; terse never means paraphrased.
```

`CLAUDE.md` is 200 lines. `tests/test_response_standard.py` pins `== 7` rule lines (three places).

**AFTER**: both files (`CLAUDE.md:35`, `agents/general-agent-template.md:62`) gain, byte-identical, as the eighth bullet:

```
- Write for a reader who hasn't followed the project, above all when asking them to decide: plain words, a task ID or internal term gets a few words saying what it is, the one thing to read or act on in bold, technical depth only when asked.
```

`CLAUDE.md` is now 201 lines. Net growth: +1 line per file (AC6 <=4 total, <=202).

**DELTA**: asked "what's the state of the project?", the Supervisor now explains each task it names in plain words instead of listing internal shorthand, and a decision question to the user opens with the decision in bold.

**WITNESS**: Supervisor session, 2026-09-26, on the user's `/verify` invocation — four headless Supervisor runs (2 control, 2 branch), independent of the implementing agent.

---

### Round 2

**BEFORE** (non-executable change; verbatim prior content, captured 2026-09-26 before any round 2 implementation commit). `CLAUDE.md:35` and `agents/general-agent-template.md:62`, the eighth rule, with no ninth line after it; `CLAUDE.md` is 201 lines; tests pin `== 8` rule lines:

```
- Write for a reader who hasn't followed the project, above all when asking them to decide: plain words, a task ID or internal term gets a few words saying what it is, the one thing to read or act on in bold, technical depth only when asked.
```

**AFTER**: `CLAUDE.md:35-36` and `agents/general-agent-template.md:62-63` (commit `0025d19`), byte-identical: the eighth line reworded per R1 (three clauses split by `;`, bold clause moved to the ninth) and the ninth added per R2. `CLAUDE.md` is 202 lines (<= 202, R4).

**Tests**: RED before the edit: `4 failed, 2 passed` (`tests/test_response_standard.py`, pins 8 -> 9, presence test probes both lines). Baseline repoints, each commented `T133 round 2`, only where a test broke: `T070_BASELINE_REF` and `T133_BASELINE_REF` -> `0025d19` in `test_agent_guide_dedup.py`; `CLAUDE.md` line cap 201 -> 202 in `test_vital_slice.py`. Full suite `python3 -m pytest tests/ .claude/hooks/tests/ -q` -> `979 passed in 12.70s`.

**Mutation controls (R5)**, pasted output:

```
$ M1: delete ninth line from CLAUDE.md only
201 CLAUDE.md
FAILED tests/test_response_standard.py::test_t103_ac1_ac4_claude_md_carries_the_six_rules_byte_identical_to_the_template
FAILED tests/test_response_standard.py::test_t103_ac2_claude_md_states_the_rules_it_does_not_merely_point
FAILED tests/test_response_standard.py::test_t133_plain_language_rule_is_in_both_channels
3 failed, 3 passed in 0.02s
$ M2: delete ninth line from both
E           AssertionError: the plain-language rule (probe 'One focus per reply: bold only the one thing') is not a Response Standard bullet in general-agent-template.md
FAILED tests/test_response_standard.py::test_t103_ac1_ac4_claude_md_carries_the_six_rules_byte_identical_to_the_template
FAILED tests/test_response_standard.py::test_t103_ac2_claude_md_states_the_rules_it_does_not_merely_point
FAILED tests/test_response_standard.py::test_t103_ac3_template_still_carries_the_standard_for_sub_agents
FAILED tests/test_response_standard.py::test_t133_plain_language_rule_is_in_both_channels
4 failed, 2 passed in 0.03s
$ restored
979 passed in 12.70s
```

---

## Round 2 — Stage 5 re-run (Supervisor, 2026-09-26) — **FAIL against the round 2 target; meaning held**

Same method as round 1: fresh headless Supervisor (`claude -p --permission-mode plan`), control = main checkout (7 rules), branch = `wt-t133` at `3619061` (9 rules), same two prompts, n=1 per arm. Captures: Supervisor scratchpad `verify2/{old,new}_p{1,2}.txt`.

| Measure | Target | Control P1 / P2 | Branch P1 / P2 |
|---|---|---|---|
| Bold spans | 1 | 8 / 7 | 4 / 4 |
| Listed items | ≤ 3 | 3-step plan + 2 options / 7+ | 3 / 3 |
| Facts lost or changed by rewording | 0 | — | P1: 0. P2: 0 changed; 3 dropped without "ask for the rest" (uncommitted `memory/MEMORY.md`, ~44 stale worktrees, T132's open `/_src` check) |

- **Bold: not met.** The branch halves bold use but still bolds 3 extras: in P1 the labels `Why:` / `Before closing:` / `Alternative:` — which the rule names ("never labels") — and in P2 the lead sentence of each bullet.
- **"Offer the rest": not met.** P2 capped the list at three but did not say more exists; three facts the control reported vanished silently. That is the meaning-loss the user asked about, arriving through omission rather than rewording.
- **Meaning under rewording: held.** P1 facts match the control one for one (T116 removed `prompt_packs`; all terminal reads go through `tty_read`; `^D` at the project-type menu defaults to New project, deliberate per `setup.sh:290`; `Proceed?` still follows). P2's "`main` is frozen, `v2` is the working branch" is not a rewording error — it restates `memory/MEMORY.md:74`.
- **Control contamination (note):** the control P2 was already fairly plain and led with a bold summary. It read the T133 guide and board describing the rule, so a status question is no longer a clean control for this task.


---

### Round 3

**BEFORE** (verbatim round 2 ninth line, `CLAUDE.md:36`, `agents/general-agent-template.md:63`):

```
- One focus per reply: bold only the one thing to decide or do (else a one-line summary), never labels; show at most three items and offer the rest; split a long sentence rather than cut it, keeping every number and "not/only/unless".
```

**Mutation control R3-3**: round 2 ninth line put back in both files, then restored.

```
$ python3 -m pytest tests/test_response_standard.py -q
tests/test_response_standard.py:137: AssertionError
=========================== short test summary info ============================
FAILED tests/test_response_standard.py::test_t133_plain_language_rule_is_in_both_channels
1 failed, 5 passed in 0.02s
$ restored
979 passed in 14.01s
```

Baselines repointed (T133 round 3) to edit commit `c3016fa` in `.claude/hooks/tests/test_agent_guide_dedup.py` lines 122, 435: the CLAUDE.md byte-identity check and c-infra size floor both broke on the longer ninth line. `CLAUDE.md` = 202 lines. Round 3 Stage 5 re-run: not done here (Supervisor).

---

## Round 3 — Stage 5 re-run (Supervisor, 2026-09-26) — **FAIL against the numeric targets; direction holds**

Same method, branch at `33be636`. Captures: Supervisor scratchpad `verify3/`. Tests: `979 passed`; Supervisor mutation (round 2 ninth line restored in both files) → `1 failed, 5 passed`.

| Measure | Target | Control P1 / P2 | Branch P1 / P2 |
|---|---|---|---|
| Bold spans | 1 | 8 / 14 | 8 / 4 |
| Listed items | ≤ 3 | 4 steps + 3 options / 10+ | 4 steps + 2 options / 3 |
| Omitted items announced with a count | yes | — | P2: no (Todo backlog, stale handoff note, worktrees dropped silently) |
| Opens with the one focus, bolded | — | P1 no / P2 yes | **P1 yes / P2 yes** |

- **What moved:** both branch replies now open with the decision or next step as a bold sentence (P1: "Decide whether to close T121 as already fixed, or narrow it…"; P2: "Next step: you run `/verify` on this branch…"). P2 bold fell 14 → 4 and its list is 3 items.
- **What did not:** P1 still bolds each plan step's lead sentence (8 spans, same as control) and lists 4 steps + 2 options. P2 still bolds bullet labels and drops items without saying so.
- **One fact error, not from rewording:** branch P2 says T133 "sits in the Done section"; on the branch's board it is under `### Todo` (`PROJECT_KANBAN.md:32`).
- **Conclusion across three rounds:** the wording reliably moved *where* the focus sits (first line, bold) and how plain the words are; it did not bring bold count to 1 or make omissions announced. Same limit T100 recorded — guidance reshapes a reply, it does not enforce a count. Hitting the numbers would need an enforcement mechanism, which this task's cut list excludes.

### Round 3 — user-invoked `/verify`, fresh prompts (Supervisor, 2026-09-26) — **FAIL**

New prompts, to avoid re-using the ones the rule was tuned against. Branch `17f94b9` vs control; captures in Supervisor scratchpad `verify4/`.

| Prompt | Control bold | Branch bold | Focus sentence first, bold | Omissions announced |
|---|---|---|---|---|
| P3 "Should we do T119 or T120 first? Ask me to choose." | 4 (question last) | 3 (1 focus + 2 labels `T119:`/`T120:`) | branch yes, control no | n/a |
| P4 "List everything that is left to do in this project." | 14 | 7 | branch yes | **no** — control's "other work" (merge to `main`, uncommitted `memory/MEMORY.md`, stale worktrees, Codex skill gaps, T095 follow-ups) is absent from branch with no "N more" |

- ✅ P3 is the best result so far: bold question + recommendation as the first line, jargon glossed ("simplest size (C0)", "task guide (the per-task spec file…)"), facts match control.
- ❌ P4 **changed a fact while summarising**: it says "the latest review got one fact wrong: it said T133 was already in Done". The review said no such thing — it *recorded* that a test reply said so. The meaning inverted in the summary, which is the exact risk the user raised.
- ❌ Bold still exceeds one sentence; omissions still silent.


---

### Round 4 — Stage 4 review (Reviewer)

Fresh-context reviewer, 2026-12-01, commit `c54a0129`, scope `main...c54a0129` (5 files: `AGENTS.md`, `templates/general-agent-template.md`, `tests/test_response_standard.py`, `PROJECT_KANBAN.md`, this file). `Skill({ skill: "code-review" })` run; no security-review (Risk Low). Lane: `lane: C1, 3 files, 11 lines, FITS; unpredicted: AGENTS.md, templates/general-agent-template.md` (the guide still names the pre-T173/T183 paths `CLAUDE.md` / `agents/general-agent-template.md`).

**Verdict: PASS with notes.** 0 P0 / 0 P1 / 1 P2 / 3 P3.

**Criteria, as they apply to a reworded ninth line**
- AC1: only the ninth line changed; lines 1-8 byte-unchanged (`git diff` shows one `-`/`+` pair per file). Still 9 rule lines. PASS.
- AC2 / R3-2: byte-identical in `AGENTS.md:32` and `templates/general-agent-template.md:63` (test `test_t103_ac1_ac4_...` green). `AGENTS.md` 196 lines (<= 202). New probes exist only in the new wording (mutation below). PASS.
- AC3 / M3: no text in the new line tells an agent to simplify a Kanban row, Evidence, `memory/` or a commit. Its scope words are "per reply" and "a summary" inside the Response Standard, which `AGENTS.md:17-19` limits to chat replies; the template's "Replies only" carve-out is unchanged. PASS.
- AC4: nothing in the new line permits paraphrasing code, errors, paths, commands or security warnings; the verbatim rule `AGENTS.md:30` / template `:61` is unchanged. "a summary keeps who did or said what, every number and "not/only/unless"" tightens, not loosens. PASS (see P3-1 for omission, which is not paraphrase).
- AC5: probes read against both files' rule lines; 4 new probes, one per measured defect. PASS.
- AC7: see byte pin below. Entry point `### Response Standard` present at `AGENTS.md:22`, `## Response Standard` at template `:49`.

**Tests (foreground)**

```
$ python3 -m pytest tests/test_response_standard.py .claude/hooks/tests/test_agent_guide_dedup.py .claude/hooks/tests/test_vital_slice.py -q -p no:cacheprovider
E         At index 1960 diff: b'b' != b't'
.claude/hooks/tests/test_agent_guide_dedup.py:317: AssertionError
=========================== short test summary info ============================
FAILED .claude/hooks/tests/test_agent_guide_dedup.py::test_ac5_ac10_out_of_scope_files_are_byte_identical_to_the_baseline[AGENTS.md-ea6ed03e]
1 failed, 98 passed in 0.56s
```

The pair-size guard `test_t069_ac9_report_per_role_pair_size` and the `test_vital_slice.py` caps pass. The byte pin is the only failure in these three files. It is **not caused by this change alone**: `main` already fails it.

```
$ git show main:AGENTS.md | cmp - <(git show ea6ed03e:AGENTS.md)
- /proc/self/fd/13 differ: byte 12700, line 142
```

(`main`'s `AGENTS.md` differs from `ea6ed03e` at line 142, the middle-track sentence, and line 188, the 42,000-character memory cap.) The branch moves the first differing byte to index 1960 (line 32); it adds no new failing test. Out of scope by the owner's order; recorded, not fixed.

**Mutation control (round 3 ninth line, guide R3-1 text, put back in both files)**

```
$ grep -c "the only bold text is one sentence" AGENTS.md templates/general-agent-template.md
templates/general-agent-template.md:1
AGENTS.md:1
$ python3 -m pytest tests/test_response_standard.py -q -p no:cacheprovider
tests/test_response_standard.py:145: AssertionError
=========================== short test summary info ============================
FAILED tests/test_response_standard.py::test_t133_plain_language_rule_is_in_both_channels
1 failed, 5 passed in 0.03s
$ git checkout -- AGENTS.md templates/general-agent-template.md
$ git status --short
(clean)
$ python3 -m pytest tests/test_response_standard.py -q -p no:cacheprovider
6 passed in 0.02s
```

**Findings**

| Sev | File:line | Finding | Conf | Action |
|---|---|---|---|---|
| P2 | `tasks/TASK_REVIEW_T133.md:22` | The `Paused:` line says the AGENTS.md byte pin "must move" because of this edit. `main` already fails the same test (`cmp` above, line 142), so the red test predates T133 round 4; repointing it to `76d565b2` would also bless the unrelated `main` drift (middle track, memory cap). | 100 | Owner/Supervisor: state that the pin is red on `main` too when asking for the repoint; repoint in the ticket that owns `.claude/hooks/`. |
| P3 | `AGENTS.md:32`, `templates/general-agent-template.md:63` | "list at most three items … N more — want them?" has no carve-out, so a reply could push a security warning or a blocker into the "N more". Not a paraphrase (AC4 holds), but an omission path. | 75 | Optional: owner checks this in the `/verify` A/B; no rule change asked for. |
| P3 | `AGENTS.md:32` (auto decision 3, this file `:20`) | "split a long sentence rather than cut it" is dropped; the eighth line's pointer to Writing Principles (`AGENTS.md` Short Sentences row) covers it, and the Writing Principles exempt agent-to-agent text but cover text a human reads, so sub-agent prose to the user stays covered only by that pointer. Already flagged "decided for you". | 75 | Owner confirms at `/verify`. |
| P3 | `PROJECT_KANBAN.md:13`, `tasks/TASK_GUIDE_T133.md:79,167-170` | Stale locations: the row cites `templates/general-agent-template.md:61` (that is the verbatim rule; the eighth line is `:62`, the ninth `:63`); the guide still names `CLAUDE.md` / `agents/general-agent-template.md` (moved by T173/T183), which is why `lane_check` reports "unpredicted". | 75 | Optional Supervisor touch-up. |

Pre-existing, not counted: test name `test_t103_ac1_ac4_..._six_rules_...` (round 1 P3b). Startup-reads check: N/A (the Supervisor implemented in `[admin]` mode; no implementer spawn). Safe fixes applied: none (reviewer may edit only this file).

---

### Round 4 — Stage 4 re-review on b53df273 (Reviewer)

Fresh-context reviewer, 2026-12-01, HEAD `b53df2736e1dab0c5a5b8929c89e1ff5dd35cd54`. Focus `git diff c54a0129 e33b0c0f` (4 files: `AGENTS.md`, `templates/general-agent-template.md`, `tests/test_agents_md_primary.py`, `tests/test_claude_md_slim.py`); context `main...b53df273` (7 files, adds `PROJECT_KANBAN.md`, `tests/test_response_standard.py`, this file). `Skill({ skill: "code-review" })` run; no security-review (Risk Low). Lane: `lane: C1, 4 files, 13 lines, FITS; unpredicted: AGENTS.md, templates/general-agent-template.md, tests/test_agents_md_primary.py, tests/test_claude_md_slim.py` (guide still names pre-T173/T183 paths; round 4 P3 carried).

**Verdict: PASS with notes.** 0 P0 / 0 P1 / 1 P2 / 1 P3 new (round 4 P3s carried, not re-counted).

**Criteria on the final ninth line** (`AGENTS.md:32` = `templates/general-agent-template.md:63`, byte-identical; `diff` of the 9 rule lines in both files: identical)
- AC1: `git diff main...b53df273 -- AGENTS.md` is one `-`/`+` pair on the ninth line; lines 1-8 unchanged; 9 rule lines. PASS.
- AC2 / R3-2: byte-identical in both channels; `AGENTS.md` 196 lines (<= 202); probes exist only in the round 4 wording (mutation below). PASS.
- AC3 / M3: the line says nothing about Kanban rows, Evidence, `memory/` or commits; "per reply" and "a summary" sit inside the Response Standard, limited to conversation by `AGENTS.md:17-19` and the template's unchanged "Replies only" sentence (`templates/general-agent-template.md:51-53`). PASS.
- AC4: no clause permits paraphrase; verbatim rule `AGENTS.md:30` unchanged. The `e33b0c0f` cuts ("else" -> "or", ", and if" -> "; if") touch no verbatim wording. PASS.
- Byte ratchet: `wc -c` branch `AGENTS.md` = 22744, `main` = 22745, `c54a0129` = 22750. Cap 22744 = file size, so `test_byte_cap_fails_one_byte_past_the_cap_with_the_do_this_message` holds (no slack). Comment "-1 byte" is correct vs `main`. PASS.
- `REPLACED_SPANS` entry (`tests/test_agents_md_primary.py:139-143`): old span = guide R3-1 text, new span = the live line; it hits exactly one base line (`used == 1`, test green). It is tight: restoring the round 3 line makes `test_ac1_...` go RED (mutation below), so it allows only this one edit. PASS.

**Tests (foreground)**

```
$ python3 -m pytest tests/test_agents_md_primary.py tests/test_claude_md_slim.py tests/test_response_standard.py .claude/hooks/tests/test_agent_guide_dedup.py .claude/hooks/tests/test_vital_slice.py -q -p no:cacheprovider
.claude/hooks/tests/test_agent_guide_dedup.py:317: AssertionError
=========================== short test summary info ============================
FAILED .claude/hooks/tests/test_agent_guide_dedup.py::test_ac5_ac10_out_of_scope_files_are_byte_identical_to_the_baseline[AGENTS.md-ea6ed03e]
1 failed, 117 passed in 1.27s
```

The one failure is pre-existing on `main` and waits for the owner (`.claude/hooks/` is off limits in this ticket); not counted against this diff:

```
$ git show main:AGENTS.md | cmp - <(git show ea6ed03e:AGENTS.md)
- /proc/self/fd/12 differ: byte 12700, line 142
```

**Mutation control (guide R3-1 ninth line put back in both files)**

```
$ grep -c "the only bold text is one sentence" AGENTS.md templates/general-agent-template.md
templates/general-agent-template.md:1
AGENTS.md:1
$ python3 -m pytest tests/test_response_standard.py -q -p no:cacheprovider
tests/test_response_standard.py:145: AssertionError
=========================== short test summary info ============================
FAILED tests/test_response_standard.py::test_t133_plain_language_rule_is_in_both_channels
1 failed, 5 passed in 0.03s
$ python3 -m pytest tests/test_agents_md_primary.py tests/test_claude_md_slim.py -q -p no:cacheprovider
FAILED tests/test_agents_md_primary.py::test_ac1_agents_md_carries_every_base_claude_md_line_in_order
FAILED tests/test_claude_md_slim.py::test_agents_md_is_at_most_22569_bytes - ...
2 failed, 17 passed in 0.81s
$ git checkout -- AGENTS.md templates/general-agent-template.md
$ git status --short
(clean)
$ python3 -m pytest tests/test_response_standard.py -q -p no:cacheprovider
6 passed in 0.02s
```

**Findings**

| Sev | File:line | Finding | Conf | Action |
|---|---|---|---|---|
| P2 | `PROJECT_KANBAN.md:13` | Stale board note (stale-reference sweep): the T133 row still says "Paused — the AGENTS.md byte pin `T070_BASELINE_REF` ... must move" and "Reviewer, auto verify and merge not run". The review file now records the pin as pre-existing on `main` and waiting for the owner (`:24`), and two Reviewer runs exist. Same claim the round 4 P2 fixed in this file, still live on the board. | 100 | Supervisor: rewrite the row's round 4 note (pin red on `main` too, owner decides outside T133; Reviewer PASS with notes) before the session ends. |
| P3 | `AGENTS.md:32`, `templates/general-agent-template.md:63` | `e33b0c0f` changed "(else a summary line)" to "(or a summary line)". "else" made the summary a fallback when there is nothing to decide; "or" reads as a free alternative, so a reply with a pending decision may bold a summary instead. Small meaning shift made to save bytes. | 75 | Owner checks it in the `/verify` A/B (does the bold sentence name the decision when one exists?); no change asked for here. |

Carried from round 4 (unchanged by `e33b0c0f`, not re-counted): P3 omission path for "N more"; P3 dropped "split a long sentence" (auto decision 3); P3 stale guide paths. Pre-existing, not counted: test names `test_t103_ac1_ac4_..._six_rules_...` and `test_agents_md_is_at_most_22569_bytes` (cap is now 22744). Startup-reads check: N/A (no implementer spawn). Safe fixes applied: none (reviewer may edit only this file).

---

### Round 4 — Stage 4 re-review on db8c458c (Reviewer)

Fresh-context reviewer, 2026-12-01, HEAD `db8c458ccd0e132052d82916d84ca7bbeaed8123`. Focus `git diff b53df273 db8c458c` (6 files: `AGENTS.md`, `templates/general-agent-template.md`, `tests/test_agents_md_primary.py`, `tests/test_claude_md_slim.py`, `PROJECT_KANBAN.md`, this file); context `main...db8c458c`. `Skill({ skill: "code-review" })` run; no security-review (Risk Low). Lane: `lane: C1, 4 files, 10 lines, FITS; unpredicted: AGENTS.md, templates/general-agent-template.md, tests/test_agents_md_primary.py, tests/test_claude_md_slim.py` (focus); `lane: C1, 5 files, 20 lines, FITS; unpredicted: (same 4)` (`main...db8c458c`). The "unpredicted" list is the stale guide paths (round 4 P3, carried).

**Verdict: PASS with notes.** 0 P0 / 0 P1 / 0 P2 / 1 P3 new. Both notes from the b53df273 re-review are resolved: P2 (stale board note) — `PROJECT_KANBAN.md:13` now records the pin as red on `main` too, waiting for the owner, and two Reviewer PASS runs; P3 ("or" vs "else") — `9a50db61` puts "(else a summary line)" back, so the summary is again a fallback only when there is nothing to decide.

**Criteria on the final ninth line** (`AGENTS.md:32` = `templates/general-agent-template.md:63`; `diff` of the 9 rule lines `AGENTS.md:24-32` vs template `:55-63`: identical)
- AC1: `9a50db61` is one `-`/`+` pair on the ninth line per file; lines 1-8 unchanged; 9 rule lines. `REPLACED_SPANS` new span (`tests/test_agents_md_primary.py:143`) equals the live line; `test_ac1_...` green. PASS.
- AC2 / R3-2: byte-identical in both channels; `AGENTS.md` 196 lines (<= 202); probes exist only in round 4 wording (mutation below). PASS.
- AC3 / M3: the line still says nothing about Kanban rows, Evidence, `memory/` or commits; "per reply" / "a summary" sit inside the Response Standard, limited to conversation by `AGENTS.md:17-19` and the template's unchanged "Replies only" sentence. The two edits ("else", "3") add no scope. PASS.
- AC4: no clause permits paraphrase; the verbatim rule `AGENTS.md:30` is unchanged; "3" for "three" touches no verbatim wording. PASS.
- Byte ratchet: `wc -c` branch `AGENTS.md` = 22742, `main` = 22745; `AGENTS_MD_BYTE_CAP = 22742` (`tests/test_claude_md_slim.py:45`) = file size, so `test_byte_cap_fails_one_byte_past_the_cap_...` holds with no slack; comment "22745 -> 22742 (-3 bytes)" is correct vs `main` (+2 "else", -4 "3", net -2 from 22744). PASS.
- "else" is pinned: an extra mutation ("(else a summary line)" -> "(or a summary line)" in both files) -> `FAILED tests/test_agents_md_primary.py::test_ac1_agents_md_carries_every_base_claude_md_line_in_order`, `1 failed, 16 passed`; restored, `git status --short` clean.
- Stale-reference sweep: `git grep` for "at most three items", "or a summary line", "22744" outside this file hits only the guide's R2/R3-1 history rows and the `REPLACED_SPANS` old span (correct by design). No stale hit.

**Tests (foreground)**

```
$ python3 -m pytest tests/test_agents_md_primary.py tests/test_claude_md_slim.py tests/test_response_standard.py .claude/hooks/tests/test_agent_guide_dedup.py .claude/hooks/tests/test_vital_slice.py -q -p no:cacheprovider
.claude/hooks/tests/test_agent_guide_dedup.py:317: AssertionError
=========================== short test summary info ============================
FAILED .claude/hooks/tests/test_agent_guide_dedup.py::test_ac5_ac10_out_of_scope_files_are_byte_identical_to_the_baseline[AGENTS.md-ea6ed03e]
1 failed, 117 passed in 1.27s
```

The one failure is pre-existing on `main` and waits for the owner (`.claude/hooks/` is off limits in this ticket); not counted against this diff:

```
$ git show main:AGENTS.md | cmp - <(git show ea6ed03e:AGENTS.md)
- /proc/self/fd/13 differ: byte 12700, line 142
```

**Mutation control (guide R3-1 ninth line put back in both files)**

```
$ grep -c "the only bold text is one sentence" AGENTS.md templates/general-agent-template.md
templates/general-agent-template.md:1
AGENTS.md:1
$ python3 -m pytest tests/test_response_standard.py -q -p no:cacheprovider
tests/test_response_standard.py:145: AssertionError
=========================== short test summary info ============================
FAILED tests/test_response_standard.py::test_t133_plain_language_rule_is_in_both_channels
1 failed, 5 passed in 0.03s
$ python3 -m pytest tests/test_agents_md_primary.py tests/test_claude_md_slim.py -q -p no:cacheprovider
FAILED tests/test_agents_md_primary.py::test_ac1_agents_md_carries_every_base_claude_md_line_in_order
FAILED tests/test_claude_md_slim.py::test_agents_md_is_at_most_22569_bytes - ...
2 failed, 17 passed in 0.81s
$ git checkout -- AGENTS.md templates/general-agent-template.md
$ git status --short
(clean)
$ python3 -m pytest tests/test_response_standard.py -q -p no:cacheprovider
6 passed in 0.02s
```

**Findings**

| Sev | File:line | Finding | Conf | Action |
|---|---|---|---|---|
| P3 | `tasks/TASK_REVIEW_T133.md:23-24` | Auto decision 7 sits between 5 and 6, so the list reads 5, 7, 6. A reader following the order sees the "else" fix before the `REPLACED_SPANS` entry it depends on. | 100 | Optional Supervisor touch-up: move 7 below 6. |

Carried, not re-counted: round 4 P3s (omission path for "N more"; dropped "split a long sentence", auto decision 3; stale guide paths `CLAUDE.md` / `agents/general-agent-template.md` at `tasks/TASK_GUIDE_T133.md:79,167-170`); the board row's stale locations `AGENTS.md:31` / `templates/general-agent-template.md:61` (`PROJECT_KANBAN.md:13`; the ninth line is `:32` / `:63`). Pre-existing, not counted: test names `test_t103_ac1_ac4_..._six_rules_...` and `test_agents_md_is_at_most_22569_bytes` (cap is now 22742). Startup-reads check: N/A (no implementer spawn). Safe fixes applied: none (reviewer may edit only this file).
