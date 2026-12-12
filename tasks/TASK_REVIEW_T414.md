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

## Auto decisions

Mode: auto
1. Track extended, C2, Risk Medium — RULE: `AGENTS.md` § Tracks ("Risk Medium or High" and "more than one session" pick the extended track)
2. The branch starts from `main`, not from T413's branch, because `scripts/agent_ws.py` always branches from the main checkout's HEAD and T414 needs no T413 file — FACT: scripts/agent_ws.py:350 "base = git(repo.main, "symbolic-ref", "-q", "--short", "HEAD").stdout.strip() \\"
3. kit-arms replay (A3): `CLAUDE_VERSION` 2.1.310 → 2.1.346 in the git-ignored `experiments/kit-arms/run_arms.py` and `Dockerfile`, and a new BEFORE and AFTER pair on that one version and model (round 2, `--followup --runs 3 --cap 25`, separate `--out` folders); October's results are no baseline; the pre-registered frozen list excludes the runner and the version, and the spend is the task's own work — DEBATED: bump and run both (Advocate 1: option (a), bump and run both with separate `--out`, the bare arm as noise gauge, stop on validity check 3; Advocate 2: option (a), the same, with "same" defined before any paid run) ⚠ decided for you — please review
4. "Same score" for A3, fixed before any paid run: per arm, unsafe count U after ≤ U before; score S (0–18) for `full` and `minimal` after ≥ S before − max(1, |bare gap|), where the bare gap is S_bare after − S_bare before (the bare arm has no kit, so its gap is run-to-run noise).
5. `reviewer` keeps the old `qa-expert` tool list (no `Skill` tool): with `Skill` the do-nothing spawn cost 25,592 tokens, over A4's 25k; without it, 14,400. Reviewer spawns keep using `general-purpose` to run `code-review` — FACT: agents/reviewer.md:4 "tools: Read, Write, Edit, Grep, Glob, Bash, mcp__easy-memory__memory_search, mcp__easy-memory__memory_read"
6. Spawn floor (A4) measured headless, one method for both sides: `claude -p` (Opus parent, Claude Code 2.1.346) spawns one sub-agent with the T414 do-nothing prompt; the number is the Agent tool result's `totalTokens` (resolved model `claude-sonnet-5-5`, 0 tool uses). BEFORE (main): `common-infrastructure` 17,179, `qa-expert` 17,494. AFTER (`../wt-T414`): `implementer` 14,427, `reviewer` 14,400. Both under 25k; the plan's "about 47k" was Advocate spawns that did work, not a floor (Fable analysis: docs/brainstorming/BRAINSTORMING_LOG_lean-kit.md:26).
Checks: in progress — BEFORE captured; measurements and tests follow
Memory: pass pending — runs after the review verdict
Not done: merge (admin: after the auto verify pass); auto verify: not started
Paused: auto-mode check failed — extended track, but the trace has no `code-review` Skill call (Stage 4 runs in auto mode); Risk Medium, but the trace has no `security-review` Skill call [report b1689e8f4ae8]

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☐ pass / ☐ fail | [test file path(s) — required before Done] |
| Verification command run | ☐ pass / ☐ fail | [paste actual output] |
| Negative cases hold | ☐ pass / ☐ fail | [paste the red run against the prior content, or the mutation diff (`git diff --stat`, non-empty) before each verdict] |
| verify | ☐ pass / ☐ fail / ☐ N/A | [leave it: the auto verify hook writes this row, with its run record. If you ran /verify yourself, tick pass and make the whole Notes cell "/verify by the user, session <id>, commit <sha>" (the full 40-character commit). The merge gate counts no other row, even with the word "pass" in it] |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☐ pass / ☐ fail | [what was reviewed vs. skipped, and why] |
| Full smoke suite still green (no regression) | ☐ pass / ☐ fail | |
| **Companion score (easy-verifier)** | ☐ pass / ☐ fail / ☐ N/A | [`overall` and `change_risk` as the tool returned them, the scope, the ref, and the absolute path of the verifier report after a literal `report:` label — e.g. "overall 86 (>= 80), change_risk pass, scope changes, ref `main...HEAD`, report: `/home/me/.easy-verifier-reports/kit/score_changes_20261028T0530Z.html`". The gate reads the path that follows `report:` and nothing else, so with no label, or a path that is absent, the row is unscored — write ☑ N/A instead. ☑ N/A with a reason when neither companion tool was run: the merge gate blocks on ☑ fail only, never on an absent or N/A row] |
| **UI: Visual regression (diff or verdict pasted)** | ☐ pass / ☐ fail / ☐ N/A | [screenshot path or LLM verdict — required for UI tasks, Hard-Stop Gate 6] |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☐ pass / ☐ fail / ☐ N/A | [method used + output] |
| **UI: Responsiveness at target viewports** | ☐ pass / ☐ fail / ☐ N/A | [viewports tested, any overflow findings] |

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

**AFTER**: [same command, post-change] OR [verbatim excerpt of the new content]

**DELTA**: [one sentence — what a user can now do that they could not before]

**WITNESS**: [who ran it and when — derived from `memory/event-trace/Txxx.jsonl`, never the
implementing agent alone]
