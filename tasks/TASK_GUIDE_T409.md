# TASK_GUIDE — T409: Sensitive-path hook: line continuations, brace links, and the long-command ask
**Date**: 2026-12-10
**Complexity Level**: C1
**Risk Level**: High
**Priority**: P2
**Assigned agent**: common-infrastructure (guard change: the owner approves the hook edit, board row)
**Agent guide**: `agents/common-infrastructure.md`

---

## Mandatory Startup (Do Not Skip)

Before writing any code:
1. Read `PROJECT_SPEC.md`
2. Read the memory slice in your spawn prompt (`<!-- memory-slice -->`). Read `memory/MEMORY.md` in full only if your work reaches a file, hook, skill or decision the slice does not cover
3. Read this file completely
4. Read `agents/common-infrastructure.md`
5. Note the **Complexity Level** above and apply the matching process (brainstorm / decompose / verify depth) from the Complexity matrix in your role guide (`agents/common-infrastructure.md`)
6. **C2/C3 or multi-file tasks only**: read `memory/codebase-map.md` — two files here (`pre_tool_sensitive_path.py`, maybe `lib/shell_data.py`); read it if the change spreads further

---

## Requirement (Pillar 1 — Adapt the requirement)

Board row (registered 2026-12-02 [ticket] from T397, found while testing its AC 5):
"Sensitive-path hook: a line continuation inside a folder command hides its folder. `mv \` newline `config gone`, with `config` holding a listed file, is silent on `main` and on T397's branch: `folder_hits` splits the command at the newline (`.claude/hooks/pre_tool_sensitive_path.py`). Check `rm -r \` newline and `find \` newline too; and `rm -rf {lkreal,fine}` (a link inside braces), silent on `main` too (T397 review P3-4). Also T397 review P2-1 (owner, 2026-12-02: follow-up, not fixed in T397): over 4000 characters (`MAX_SECOND_READING`) with another hit already asking, the ask and the `[admin]` log can miss the vetoed path, so T397's AC 6 does not hold there; it still asks."

Sources: `tasks/TASK_REVIEW_T397.md` rows P2-1 (line 96) and P3-4 (line 105); `memory/decisions.md` entry "T397: sensitive-path hook, T382 round 2 gaps".

Code today:
- `folder_hits` (`.claude/hooks/pre_tool_sensitive_path.py:940`) splits with `SEGMENT_BOUNDARY_PATTERN` (`.claude/hooks/lib/shell_data.py:365`, `[;&|\n]|\$\(|\``). A `\` before the newline does not stop the split, so `mv \` and `config gone` become two segments and the verb loses its folder. (`shell_word` at line 521 already drops `\`+newline inside one word, but the split happens first.)
- The second reading at about line 1258-1260 runs only `if not others or len(command) <= MAX_SECOND_READING` (`MAX_SECOND_READING = 4000`, line 263).

**Restated intent**:
> The hook asks about a folder command whose folder argument comes after a `\` line continuation (`mv`, `rm -r`, `find` at least), and about `rm -rf {link,other}` where the link reaches a folder that holds a sensitive path. For a command over 4000 characters with another hit already asking, the ask text and the `[admin]` log also name the vetoed predicted path, or — if the owner keeps the cost bound — the limit stays and is written down as accepted.

**Out of scope** (what this task explicitly does NOT do):
- New shell spellings beyond the ones named here (T378 owns the wider shell-spelling list).
- P3-1, P3-2, P3-3 of the T397 review (`rm -rf real_nm nm` entry count, `sort --output=infra/..:x`, the old Verification Command).
- Any change to which paths count as sensitive, to approvals, or to `[admin]` rules.

**Requirement Refs**:
- T397 AC 5 (folder commands) and AC 6 (both paths in the ask and the `[admin]` log), `tasks/TASK_GUIDE_T397.md`.

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [ ] Restated intent confirmed to match the user's request (by Supervisor / user — not the implementing agent)
- [ ] Domain terms align with `PROJECT_SPEC.md` glossary (`grill-with-docs` run if terminology was fuzzy)
- [ ] Every Acceptance Criterion below traces to a line in the Requirement
- [ ] All Requirement Refs exist in `PRD.md` and are fully covered by the Acceptance Criteria above
- [x] Decision D1 below answered by the owner — owner, 2026-12-10: A

> An agent must NOT start implementing until this gate is checked. If anything here is unclear,
> STOP and ask the Supervisor (Karpathy: Think Before Coding).

### Decision for the owner (answered 2026-12-10)

**D1 — P2-1, the long-command second reading.** `MAX_SECOND_READING` was added in T397 to bound the cost of a second tokenising pass (T397 review P3-3).
- **A (recommended):** keep the cost bound, but when the second reading is skipped, still add the vetoed predicted paths to the ask and the `[admin]` log without the whole-word check (the call asks anyway, so naming one more path can only make the ask more complete). Measure the time on a 4000+ character command before and after.
- **B:** remove the limit; accept the extra time (measure it and write the number in the review).
- **C:** keep today's limit as an accepted gap; write it in `memory/decisions.md` and narrow T397 AC 6 in its text.

**D1 resolved = A** (owner, 2026-12-10; asked as Q71). Keep the 4000-character limit (`MAX_SECOND_READING`), and still name the vetoed predicted path in the ask and the `[admin]` log when the second reading is skipped.

---

## Dependencies & Reachability

**Depends on**: T397 (Done)
**Base**: T397 is merged as `640a7ed3`; this task builds on its `MAX_SECOND_READING` and link-twin code.

**Entry point**: `folder_hits` and the `MAX_SECOND_READING` check in `.claude/hooks/pre_tool_sensitive_path.py` (PreToolUse hook on Bash, Edit, Write)

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | `mv \` newline `config gone` (`config/` holds a listed sensitive file) asks, and the ask names the sensitive path | "`mv \` newline `config gone` ... is silent" |
| 2 | `rm -r \` newline `config` and `find \` newline `config -delete` each ask | "Check `rm -r \` newline and `find \` newline too" |
| 3 | `rm -rf {lkreal,fine}`, where `lkreal` is a link to a folder holding `real/secrets/s.txt` (a listed path), asks — as `rm -rf lkreal` already does | T397 review P3-4 |
| 4 | Per D1: (A/B) a command over 4000 characters with another hit asking names the vetoed predicted path in the ask and in the `[admin]` log; (C) the limit is in `memory/decisions.md` and T397 AC 6 text, and the existing pin test still passes | T397 review P2-1 |
| 5 | Negative: `echo a \` newline `b`, and `mv \` newline `plain other` (no sensitive file in `plain/`), stay silent | no new false asks |
| 6 | Negative: a `\` newline inside single quotes is not joined (`echo 'x\` newline `y'; rm -r plain` stays silent) | shell rules: a backslash in single quotes is literal |
| 7 | The hook still answers in time: the existing timing tests in `test_t397_sensitive_gaps.py` and `test_pre_tool_sensitive_path.py` pass | T397 P3-3 cost bound |

---

## Evaluation & Acceptance (How we know the agent worked correctly)

### Success Criteria (observable, pass/fail)

| # | Given (input/state) | Expect (output/behavior) | How it's checked |
|---|---------------------|--------------------------|------------------|
| 1 | temp project with `config/.env` listed; Bash `mv \⏎config gone` | `permissionDecision: ask`, reason names `config/.env` | automated test |
| 2 | same project; `rm -r \⏎config`, `find \⏎config -delete` | ask | automated test (parametrized) |
| 3 | `lkreal -> real`, `real/secrets/s.txt` listed; `rm -rf {lkreal,fine}` | ask | automated test |
| 4 | 4000+ char command, one unpredicted hit plus one predicted-but-vetoed hit | both paths in ask text and `[admin]` log `paths` (D1 A/B) | automated test |
| 5 | `echo a \⏎b`; `mv \⏎plain other` | exit 0, no output | automated test |

### Verification Command (exact, runnable)

```bash
python3 -m pytest .claude/hooks/tests/test_t397_sensitive_gaps.py .claude/hooks/tests/test_pre_tool_sensitive_path.py .claude/hooks/tests/test_t409_sensitive_gaps.py -q
```

### Evidence (filled by reviewer at Stage 4/5)

> **Moved.** Filled by the reviewer at Stage 4/5 in `tasks/TASK_REVIEW_T409.md`.

---

## Demonstration

> **Moved.** See `tasks/TASK_REVIEW_T409.md`.

---

## Approach

**Pattern reference**: `.claude/hooks/tests/test_t397_sensitive_gaps.py` — temp project setup, ask and `[admin]` log assertions; `shell_word` (`pre_tool_sensitive_path.py:521`) — already drops `\`+newline inside one word.
**Vital slice**: join `\`+newline before `folder_hits` splits into segments (AC 1-2); this covers the reported silent `mv`.
**Cut list**: other places that split on newline (`SEGMENT_BOUNDARY_PATTERN` users outside `folder_hits`) — check them with one probe each; fix only if the probe shows a silent pass, else list them in the review as checked.

1. Continuations: in `folder_hits`, after `strip_quoted_spans(strip_heredoc_bodies(command))`, remove each `\`+newline (the shell removes it outside single quotes; the quoted spans are already stripped, so AC 6 holds). Check that `strip_quoted_spans` runs first, so a `\` newline inside quotes is never joined. Decide with a probe whether the join belongs in `folder_hits` only or in the shared split; prefer the narrowest place that makes AC 1-2 pass.
2. Brace link: find why `{lkreal,fine}` misses the link (the header, line 63, says a brace token is expanded). Likely the expansion yields `lkreal` but the link-twin or `os.path.isdir` step treats it differently from a bare `lkreal`. Write the failing test first, then diagnose (`Skill({ skill: "diagnose" })` if not plain).
3. P2-1: as D1 says.

---

## Edge Case Checklist

- [ ] `\` + `\r\n` (CRLF) line ending: decide and test; the shell treats `\r` as a normal character
- [ ] Two continuations in one command (`rm \⏎-r \⏎config`)
- [ ] A continuation inside a heredoc body is not joined (heredoc bodies are stripped first)
- [ ] `\\` + newline (escaped backslash, then a real newline): that newline still ends the segment
- [ ] Each new test fails on `main` before the fix (LR-0003)
- [ ] Pin-test pre-flight: the `Pre-existing pin tests` row below is filled before work starts
- [ ] Stale references: the hook header (line 89: "not in a command over `MAX_SECOND_READING` characters"), `memory/decisions.md` T397 entry ("T409 open"), T397 AC 6 text, `docs/claude-md/` sensitive-path text

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `.claude/hooks/pre_tool_sensitive_path.py` | join continuations in `folder_hits`; brace-link fix; D1 change; header text |
| `.claude/hooks/tests/test_t409_sensitive_gaps.py` | new: AC 1-6 |
| `.claude/hooks/lib/shell_data.py` | only if the probe shows the shared split must change |
| Pre-existing pin tests | Grep `.claude/hooks/tests/` and `tests/` for `MAX_SECOND_READING`, the header line 89 text, and `folder_hits`; `test_t397_sensitive_gaps.py` pins the long-command ask (repoint under D1 A/B). Also check `test_agent_guide_dedup.py`, `test_vital_slice.py` and the memory budget tests. |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/hooks/pre_bash_block_unsafe_merge.py` | T408 owns it; not two gate edits at once |
| `.claude/settings.json` | no hook wiring change |
| the sensitive pattern list | which paths are sensitive is out of scope |

---

## Test Plan

Red first: write `test_t409_sensitive_gaps.py` with AC 1-6 and see AC 1-4 fail on the branch before any fix (AC 5-6 pass before and after). Fix one AC at a time. Then the Verification Command, then the full suite (compare failures to `main`, which today has 2 known failures). Record the time of a 4000+ character command before and after in the review.

---

## Completion Checklist

- [ ] Owner answered D1; owner approved the hook edit (guard change)
- [ ] Implementation done
- [ ] Self-review: `Skill({ skill: "code-review" })` run
- [ ] Security review: `Skill({ skill: "security-review" })` run (Risk High)
- [ ] Lint passes
- [ ] Tests written AND pass — output pasted into `tasks/TASK_REVIEW_T409.md`'s Evidence table (Hard-Stop Gate 5)
- [ ] Auto verify run (`python3 .claude/hooks/stop_auto_verify.py --start T409`) passed
- [ ] `memory/MEMORY.md` updated (if new patterns or feedback learned)
- [ ] Supervisor notified: task ready for Stage 4 review
