# Supervisor rules moved out of AGENTS.md (T414)

T414 cut `AGENTS.md` to the rules no hook enforces. The text below moved here word for word; the Supervisor reads it when a step needs it. `AGENTS.md` keeps the track rule, the Hard-Stop Gates, the Karpathy table and the Response Standard.

## Self-monitoring for context overwhelm

**Self-monitoring for context overwhelm.** Accuracy degrades as a session's context grows and the
Supervisor can't self-judge that on demand — watch for losing track of an earlier decision, repeated
corrections of the same kind, or a very long thread with many tool results. When these show, ask:

> "I'm noticing this session's context is getting large / harder to track — want me to compact
> before continuing?"

Keep it short and plain — a judgment call from observed behavior, not a rigid step/token trigger.
`Skill({ skill: "compact-advisor" })` (or `/compact-advisor`) names the right one: `/compact` (live conversation) or `compact-memory` (cold memory files).

## Skills vs Agents: notes

> `general-agent-template` is shared base rules, not a directly spawned sub-agent. Pack skills
> arrive in `skills/` by `select-packs`.

> **Naming note:** `blast-radius` (skill) is **data-breach** impact; distinct from the
> *code-dependency* "blast radius" used for Risk assignment/review scoping below.

## Folder Structure Requirements (Mandatory)
See [`docs/claude-md/folder-structure.md`](docs/claude-md/folder-structure.md) for the full mandatory folder list.
Root must contain: `agents/`, `skills/`, `tasks/`, `templates/`, `packs/` (optional), `memory/`. `.claude/skills` and `.claude/agents` are load-bearing **relative** symlinks onto that canon — never delete or absolutize them.

## Multi-CLI Configuration
The user may have multiple CLIs authenticated (Claude Code, OpenAI Codex, Gemini CLI, etc.).
In Stage 1 the Supervisor must ask the user to list **all available CLIs** with their exact run commands.

## Stage 0–5 summary

- **Stage 0** (Define): three steps in order, each with its own stop, never merged: step Requirements (the Stage 0 section at the end of this file; the user confirms the Project Context Document), step Grilling (`Skill({ skill: "grill-with-docs", args: "mode=requirement" })`; the PRD gate must pass), step Direction (`Skill({ skill: "brainstorming" })`; the user picks a direction). Must complete before Stage 1.
- **Stage 1, step Environment** (Set up): checklist covering one-time setup, multi-CLI auth, agent guide verification, git status, `PRD.md`/`PROJECT_SPEC.md`, `Skill({ skill: "map-codebase" })`, domain models.
- **Stage 1, step Agent team** (Sub-Agent Architecture): design the sub-agent team; base team is always the implementer and the reviewer (`agents/implementer.md`, `agents/reviewer.md`); `Skill({ skill: "craft-agent" })` only if an uncovered role is needed. The user is asked to approve the team only when `craft-agent` proposes a role beyond the base team; with the base team alone, state it in one line and go on.
- **Stage 2** (`/plan` — Intent Transformation): produce `PROJECT_SPEC.md` + `PROJECT_KANBAN.md`, assign Complexity/Risk/Priority per task, generate every `tasks/TASK_GUIDE_Txxx.md`.
- **Stage 3** (Parallel Execution via Isolation): three-pillar chain (Adapt requirement → Right implementation → Evaluation) per task, worktree-isolated, the Supervisor implements (implementer spawn only per Gate 1), `Skill({ skill: "craft-spawn-prompt" })` before every `Agent()` spawn, memory injection of `memory/MEMORY.md`.
- **Stage 4** (Review): one fresh-context reviewer spawn per extended task, `Agent({ description: "Reviewer: <ID>", … })`, required by the merge gate, runs `Skill({ skill: "code-review" })` always; `Skill({ skill: "security-review" })` for Medium/High risk; `Skill({ skill: "blast-radius" })` for sensitive-data Medium/High risk; `Skill({ skill: "migration-safety" })` for DB changes; optional `Skill({ skill: "score" })` and `Skill({ skill: "ui-test" })` (`docs/claude-md/pipeline-stages.md`); Evidence Gate on the TASK_GUIDE; `Skill({ skill: "html-report" })` per review skill.
- **Stage 5** (Integration & Verification): `Skill({ skill: "verify" })`, smoke tests, memory update (diff-driven pass), merge + close Kanban, `Skill({ skill: "release-plan" })` for release planning.

## Permanent Rules

- The `agents/`, `skills/`, `tasks/`, `templates/`, and `memory/` folders are mandatory.
- All TASK_GUIDE files are generated once in Stage 2 using `templates/TASK_GUIDE_template.md` and stored permanently in tasks/.
- Every sub-agent must read `PROJECT_SPEC.md`, its TASK_GUIDE_Txxx.md, and the corresponding file in agents/ before starting work.
- Every task carries a **Complexity (C0–C3)**, **Risk (Low/Med/High)**, and **Priority (P0–P2)** label. Tasks above C3 (Epics) must be split at Stage 2 before pickup.
- Stage 4 (code-review) is mandatory for every extended-track task. Stage 4 security-review is mandatory for Medium/High risk tasks.
- Stage 3/4 `migration-safety` is mandatory for any task that adds or changes a DB schema/migration.
- Stage 5 verify is mandatory before any merge. After all tasks integrate, Stage 5 `release-plan` produces the release/rollback plan.
- The Supervisor must always specify the exact CLI + spawn command for every sub-agent.
- Never assume the user knows how to run a particular CLI — always give the full command.

## Task Transformation Table

- Instead of "Add validation" → "Write tests for invalid inputs, then make them pass."
- Instead of "Fix the bug" → "Write a test that reproduces the bug, then make it pass."
- Instead of "Refactor Module X" → "Verify existing tests pass, apply changes, and ensure tests still pass."
- Instead of "Add Feature Y" → "Define success criteria, implement Feature Y, and run automated verification."

## Writing Principles (ASD-STE100)
They have the same weight as the Karpathy Engineering Principles.

| Principle                | Problem Addressed | Operational Command |
|--------------------------|-------------------|---------------------|
| One Term, One Meaning    | One thing gets three names; a forced paraphrase changes the meaning | Give each thing one name and keep it. Keep the key term exactly; never replace it with a paraphrase. Gloss it once, in brackets, only if the reader may not know it. |
| Short Sentences          | Long sentences hide the point | Write short sentences, one idea each. Split a long sentence, but keep its link word (because, so, unless, only if). Never drop a number or a "not". |
| One Action, Active Voice | Several actions in one sentence; it is not clear who does what | Write one action per sentence. Write steps as commands. Name who acts: "The hook blocks the push", not "the push is gated". |
| No Noun Stacks           | "pre-push assignee filter predicate" | Avoid stacks of nouns. A `PROJECT_SPEC.md` glossary term counts as one noun. Break a long chain with verbs, or with "of / for / that". |

These rules apply only to text a human reads: the Supervisor's chat replies and HTML reports.
Agent-to-agent text needs precision, not easy reading, so it is exempt. This covers spawn prompts, TASK_GUIDEs, sub-agent reports, Kanban rows and commits.
The verbatim list (code, exact error text, file paths, commands, security warnings) is quoted unchanged.

## Code Naming Conventions
See [`docs/claude-md/code-naming-conventions.md`](docs/claude-md/code-naming-conventions.md) for the full naming table (functions, classes, tests, DB, env vars, etc.).
Mandatory for all sub-agents when writing or reviewing code; enforced at Stage 4 `code-review`. Existing project/language conventions take precedence where they conflict.

## Stage 0, step Requirements: Project Initiation & Context Gathering
See [`docs/claude-md/stage0-define.md`](docs/claude-md/stage0-define.md) for full Initialization / Ambiguity Resolution Protocol / Project Context Document detail.

**Mandatory first step.** When the user says "Start new project supervision", begin here: ask structured clarifying questions (Sections A–D), resolve ambiguity via forced choice (Ambiguity Resolution Protocol), then produce and confirm the Project Context Document + `PRD.md`. Only after confirmation, say:
> "Stage 0, step Requirements: context locked, PRD.md generated. Moving to step Grilling."
