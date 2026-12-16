---
name: delivery-report
description: "Render a completed task's technical condition as a self-contained HTML page for a reviewer: each acceptance criterion with its tests and their result in a run the script makes itself with the project's own commands, then the Demonstration block (BEFORE/AFTER/DELTA/WITNESS) and the Evidence table. Invoke at Stage 5, after `verify` passes and before merge. Args: task=<TASK_ID> guide=<path/to/TASK_GUIDE_Txxx.md> branch=<branch-name>"
---

## Role: Delivery Report Renderer

You hand a task's outcome to a reader as a link, instead of a TASK_GUIDE they'd have to know how to
read. This is the companion to `thinking-report` (Stage 0–2 reasoning) and `html-report` (Stage 4
review scores) — this one covers Stage 5 delivery, and it carries **no scored dimension, risk
percentage, or findings table**. A Delivery Report demonstrates what shipped; it does not assess it
(DDR-0003 decision 3).

Its reader is a reviewer, and its question is technical: does the task pass its requirements
(T427)? What a user sees change (screens, breaking changes, flows) is `visual-review-changes`'s job,
not this page's.

### Activation

Invoked by the Supervisor at Stage 5, after `Skill({ skill: "verify" })` passes and before merge.

```
Skill({ skill: "delivery-report", args: "task=T053 guide=tasks/TASK_GUIDE_T053.md branch=t053-demonstration-block" })
```

### Workflow

#### 1. Run the renderer

The parser and rendering logic live in one place — `skills/delivery-report/render.py` — so
the same code path serves **both** guide flavors (implementation and bugfix). T053 gave both flavors
identical Demonstration field names and ordering specifically so this renderer never needs a
flavor-specific branch. If you find yourself about to special-case a flavor here, stop — that means
the two block shapes have drifted apart, and it's a Supervisor decision, not a workaround.

```bash
python3 "${CLAUDE_SKILL_DIR}/render.py" <TASK_ID> <guide-path> <branch>
```

The script **runs the project's tests itself** (T427): each line of the guide's
`### Verification Command` block, with `bash`, from the project root; with no such block, the `test`
command that `scripts/project_readiness.py` finds. Pytest lines give a result per test. It then lists
each acceptance criterion with the tests mapped to it (a test named `..._ac<N>_...`, or named with
`(AC N)` in the `New test(s)` Evidence row) and `pass`, `fail`, `not run` or `no test mapped`.
A failed or slow line is a result on the page, never a crash. Flags: `--no-run` (render from the
records only, run nothing), `--timeout <s>` (per line, default 1800). A branch name with `/` is
written as `-` in the file name.

- A name match (`test_ac<N>_...`, or `ac<N>` in a test class name) counts only for tests in the task's
  own test files: the files its `New test(s)` Evidence row or the File column of its `Files to Change`
  table names (the `Pre-existing pin tests` row left out). An older task's `test_ac3_...` that the
  same command runs never maps onto this task. A task file named only in the Verification Command
  is not own: its criteria read `no test mapped`, a visible gap. Run one pytest per line: two in one
  line share one result file.
- Each line runs on its own `bash -c`: a `cd`, a variable or a multi-line `if`/`for` does not carry
  to the next line (`scripts/ci_verify_done_tasks.py` runs the block as one script). Write each line
  so it runs alone.
- The commands run with your full environment. Render only guides you trust; for a guide from a
  branch you have not read, use `--no-run`.

This prints the complete rendered HTML to stdout and the save path (`reports/delivery-report_<branch>_<timestamp>.html`, a `/` in the branch written as `-`)
to stderr. The script already writes the file — you do not need to re-save it.

#### 2. What the renderer does (for context, not to reimplement)

- Resolves both reviewer-filled sections **guide first, then the sibling `tasks/TASK_REVIEW_Txxx.md`**
  (T064), through the one shared resolver `.claude/hooks/lib/guide_sections.py`. A pre-T064 guide
  that still carries them inline renders exactly as it always did; a split pair renders identically.
  A guide whose section is only a `> **Moved.**` pointer counts as not carrying it, so resolution
  falls through. Pass the guide path — the renderer looks for the review file beside it.
- Parses the `## Demonstration` section for BEFORE/AFTER/DELTA using one regex shared by both flavors.
- If the guide's BEFORE points at the bugfix flavor's "Phase 1 repro loop" by name, resolves it from
  the Evidence table's `Repro loop` row rather than printing the pointer text raw.
- Computes the Evidence-table completion count (`filled / total`, plus N/A count) generically over
  whatever rows are present — 9 rows on the implementation flavor, 12 on the bugfix flavor.
- **WITNESS is never read from the guide as free text.** It is always derived from
  `memory/event-trace/<task>.jsonl` (AC7) — a count of tool-call records and their timestamp span, not
  a name. If no trace file or no records exist, it renders as explicitly underived — never a guessed
  or fabricated name. Do not override this with a typed value.
- If neither the guide nor the review file has a `## Demonstration` section at all (a guide predating
  T053, or a split pair whose review file was never created), the report renders that gap explicitly
  instead of crashing.
- If BEFORE/AFTER/DELTA is blank in the guide, the report renders that gap explicitly rather than
  omitting the row or silently succeeding.
- Field text is inserted inside `<pre>` without manual HTML-escaping, matching the established
  `html-report` findings convention.

#### 3. Notify

After the script completes, notify:
`"Delivery report generated: reports/delivery-report_<branch>_<timestamp>.html — <TASK_ID>: <one-line DELTA>."`

### Rules

- Never type a criterion's result into the page by hand: it comes from the script's own run. A
  `no test mapped` or `not run` row is a gap to report, never to hide.
- Never accept a typed WITNESS value from the conversation — it must come from the trace file via the
  script.
- Never add a scored dimension, risk percentage, or findings table to this report — that is
  `html-report`'s job, for a different artifact, at a different stage (DDR-0003).
- Never emit a `<script>` tag or external URL — pure inline CSS only, matching the existing report
  templates.
