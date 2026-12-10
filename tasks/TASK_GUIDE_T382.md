# TASK_GUIDE — T382: five sensitive-path writes stop passing in silence
**Date**: 2026-11-29
**Complexity Level**: C2
**Risk Level**: High
**Priority**: P1
**Assigned agent**: common-infrastructure (the Supervisor writes it, Gate 1)
**Agent guide**: `agents/common-infrastructure.md`

---

## Mandatory Startup (Do Not Skip)

Read `PROJECT_SPEC.md`, this file, `agents/common-infrastructure.md`, and
`.claude/hooks/pre_tool_sensitive_path.py` (`_reading_forms`, `matching_pattern`, `command_tokens`,
`held_sensitive_path`, `folder_hits`, `is_predicted`, `main`).

---

## Requirement (Pillar 1 — Adapt the requirement)

Board row, registered 2026-11-27 from the T319 reviews: "Sensitive-path hook: writes it still passes in
silence: a `> $'…'` or `>> $"…"` redirect target behind `echo` or `printf` is not read at all, `.env`
included, with or without a guide; a write through `link/../name`, because `normpath` runs before
`realpath`; with a predicted file, a quoted paren or quote inside a word (`inf'ra/(main)'.tf`) and a word
that splits at `:` or `=` (`infra/main.tf:evil`); a folder walk does not read a file name with a `\`
literally (`rm -r 'g/c\d'` is silent); `matching_pattern` takes the first form's verdict in set order, so a
link to `.claude/sensitive-paths.txt` passes at random".

**Restated intent**:
> The sensitive-path hook asks for each of these five write shapes, and gives the same answer every time.

**Out of scope**:
- The disk walk and the six shell spellings of T378 (its branch is Blocked and not merged).
- Decoding `$'\x65'` escapes, `eval`, words that are only a variable (recorded limits).
- Online approvals (T314) and the `[admin]` log rules (T371, T376, T377).

**Requirement Refs**: none in `PRD.md` (kit hook fix); source is the board row.

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Restated intent confirmed — auto (Supervisor), 2026-11-29, under `[admin]`
- [x] Domain terms align with `PROJECT_SPEC.md` glossary
- [x] Every Acceptance Criterion below traces to a line in the Requirement
- [x] No Requirement Refs

---

## Dependencies & Reachability

**Depends on**: T319

**Entry point**: `sensitive_hits`

---

## Acceptance Criteria

`.env`, `infra/**` and `**/*.pem` sensitive (the shipped list).

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | `echo` or `printf` redirected with `>`, `>>`, `>|`, `&>` or `2>` to `$'…'` or `$"…"` asks for `.env`, with or without a guide, and for a sensitive file the guide does not predict | "redirect target behind `echo` or `printf` is not read at all" |
| 2 | An Edit, Write, Bash write or tree delete through `link/../name` asks when the path the OS reaches is sensitive | "a write through `link/../name`" |
| 3 | A path whose `..` goes through a link gets no predicted exemption | same |
| 4 | With a guide predicting `infra/main.tf`, a Bash write of `inf'ra/(main)'.tf`, `infra/main.tf:evil` or `infra/main.tf=evil` (bare or quoted) asks | "with a predicted file, a quoted paren or quote inside a word ... `:` or `=`" |
| 5 | Negative: a Bash write of the predicted file (bare, quoted, `--out=infra/main.tf`) and a `git commit -m "infra/main.tf: tidy"` stay silent | the exemption keeps working |
| 6 | A tree delete or move of a folder asks when the folder, named with a literal `\`, or a file the walk meets with a literal `\` in its name, holds or is a sensitive path | "a folder walk does not read a file name with a `\` literally" |
| 7 | A path whose forms match an ordinary and a protected pattern gets the protected verdict under every hash seed | "passes at random" |
| 8 | Negative: every existing sensitive-path test passes; an ordinary path through `link/../` stays silent | no weakening, no new noise |

---

## Evaluation & Acceptance (How we know the agent worked correctly)

### Success Criteria (observable, pass/fail)

| # | Given (input/state) | Expect (output/behavior) | How it's checked |
|---|---------------------|--------------------------|------------------|
| 1 | the shapes of AC 1-4, 6, 7 | the hook answers `ask` | automated test, red on `main` first |
| 2 | the shapes of AC 5 and 8 | no output | automated test |
| 3 | the existing sensitive-path tests | pass; a pin of old behaviour is repointed and named | pytest |

### Verification Command (exact, runnable)

```bash
python3 -m pytest -q .claude/hooks/tests/test_t382_silent_writes.py .claude/hooks/tests/test_pre_tool_sensitive_path.py .claude/hooks/tests/test_t319_predicted_backslash.py .claude/hooks/tests/test_t363_folder_level.py .claude/hooks/tests/test_t375_dequote_tokens.py .claude/hooks/tests/test_t376_admin_state_folder.py .claude/hooks/tests/test_t374_folder_rule_followups.py .claude/hooks/tests/test_t342_quoted_glob.py .claude/hooks/tests/test_t371_admin_approval.py
```

### Evidence (filled by reviewer at Stage 4/5)

> **Moved.** Filled by the reviewer at Stage 4/5 in `tasks/TASK_REVIEW_T382.md`.

---

## Demonstration

> **Moved.** See `tasks/TASK_REVIEW_T382.md`.

---

## Approach

**Pattern reference**: `.claude/hooks/pre_tool_sensitive_path.py` `literal_forms` / `stricter` (T319) — add a
second reading that can only add an ask, never replace the first reading.

**Vital slice**: the five named shapes, each as one small added reading.
**Cut list**:
- `$'…'` escape decoding (`$'\x2eenv'`): recorded limit.
- `cd -P` and other physical-`cd` forms: recorded limit.
- A predicted file that is itself a link to another sensitive file: not in the row.

---

## Edge Case Checklist

- [ ] A new reading never removes an ask that `main` gives
- [ ] A new form never adds a predicted exemption
- [ ] Heredoc bodies stay data
- [ ] The folder walk budget stays one per call
- [ ] Pin-test pre-flight: the `Pre-existing pin tests` row below is filled before work starts
- [ ] Stale references: the hook header's "Recorded limitations" lines for these five shapes are removed

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `.claude/hooks/pre_tool_sensitive_path.py` | the five fixes and the header |
| `.claude/hooks/tests/test_t382_silent_writes.py` | new tests |
| Pre-existing pin tests | `.claude/hooks/tests/test_t319_predicted_backslash.py` and the other `test_t3*` sensitive-path files may pin the old limits: repoint and name each |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/sensitive-paths.txt` | T387 changes the list; it waits for the user |
| `.claude/settings.json` | uncommitted change of another origin in the main checkout |

---

## Test Plan

Tests first, red on `main`, run the hook as a subprocess as the T319 tests do. Then the Verification Command.

---

## Completion Checklist

- [ ] Implementation done
- [ ] Self-review: `Skill({ skill: "code-review" })` run
- [ ] Security review: `Skill({ skill: "security-review" })` run
- [ ] Lint passes
- [ ] Tests written AND pass — output pasted into `tasks/TASK_REVIEW_T382.md`'s Evidence table (Hard-Stop Gate 5)
- [ ] `Skill({ skill: "verify" })` run — by the headless auto verify run
- [ ] `memory/MEMORY.md` updated (if new patterns or feedback learned)
- [ ] Supervisor notified: task ready for Stage 4 review

---

## Questions Log

- 2026-11-29 DEBATE how to stop a predicted-file exemption from hiding another file → withdraw the exemption unless the word is the predicted file (Advocate 1: blank whole predicted words and re-tokenise the rest; Advocate 2: veto the exemption per word; Advocate 3: add whole words as extra candidates). Decided by Citation `.claude/hooks/pre_tool_sensitive_path.py:112` on `main`, "With a predicted file, a word that only shares its first piece or its dequoted form stays": Advocate 3 leaves `.env:evil` silent (`matching_pattern` gives None). ⚠ decided for you — please review (/home/hungnguyenhuu/workspace/pets/personal-agentic-claude/reports/question_T382_20261129T064438.html)
