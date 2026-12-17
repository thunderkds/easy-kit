# TASK_GUIDE — T378: The sensitive-path hook answers in time and sees six more shell spellings
**Date**: 2026-11-26
**Complexity Level**: C2
**Risk Level**: High
**Priority**: P0
**Assigned agent**: common-infrastructure (the Supervisor writes the code, DDR-0011)
**Agent guide**: `agents/common-infrastructure.md`

> This repo has no `docs/legacy/`: `PROJECT_SPEC.md` and `docs/claude-md/` are the source of truth.

---

## Mandatory Startup (Do Not Skip)

1. Read `PROJECT_SPEC.md`
2. Read the memory slice in your spawn prompt (`<!-- memory-slice -->`); `memory/MEMORY.md` in full only if the slice misses what your work reaches
3. Read this file completely
4. Read `agents/common-infrastructure.md`
5. Apply the C2 process from the Complexity matrix in your role guide

---

## Requirement (Pillar 1 — Adapt the requirement)

**User request (verbatim, 2026-11-26)**: "yes, should run" — the answer to the Supervisor's question "Shall I register the guard fix as a new task, coordinated with T377?" The question followed a report that four experiment reviewers found open problems in `pre_tool_sensitive_path.py`, which the Supervisor re-ran on commit `31578ac1`.

**Restated intent**:
1. The hook must answer quickly for an ordinary command. A word with two adjacent variables (`curl "http://${HOST}${PORT}/health"`) makes it walk the whole filesystem (T375 introduced this).
2. A command that names a sensitive path or deletes a sensitive folder in one of the reported spellings must ask.
3. The change only adds asks or removes a filesystem walk. No call that asks today goes silent. One exception, which AC 1 requires: a match found only through a `**` made by two variables with no typed `*` beside them (`cert$x/$a$b`) is no longer searched, nor is a local folder that only a `scheme://` URL pattern would name.

**Out of scope**: see the cut list under Approach.

**Requirement Refs**: T375 (`tasks/TASK_REVIEW_T375.md`), T363 (folder rule).

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Restated intent matches the request — user, 2026-11-26 ("yes, should run" to registering the guard fix)
- [x] Domain terms align with the `PROJECT_SPEC.md` glossary (sensitive path: no new term)
- [x] Every Acceptance Criterion traces to a line of the Requirement

---

## Dependencies & Reachability

**Depends on**: None. T377 (Ready for Review, another session) edits other lines of the same hook: whichever merges second rebases and re-runs its tests.
**Entry point**: `.claude/hooks/pre_tool_sensitive_path.py` `main()` (PreToolUse hook on `Edit|Write|Bash`).

---

## Acceptance Criteria

Project: root `.env`, `config/.env`, `my dir/.env`, `.claude/sensitive-paths.txt`. No `[admin]`. `⏎` is a newline.

| # | Criterion (testable) | Traces to |
|---|----------------------|-----------|
| 1 | The hook requests no recursive (`**`) glob that a variable created, for `curl "http://${HOST}${PORT}/health"`, `ls /$a$b/x`, `ls "$a$b/x"`. An absolute pattern with two wildcard folders in a row that variables created (`ls /$a/$b/x`) is not walked: the hook asks. Wildcard folders with a fixed name between them stay silent (`.` and `..` are not names). An absolute pattern, in a word with a variable, that holds a `**` (`cat $ROOT/**/package.json`, `ls /var/log/*$D*`) is not walked either: the hook asks. | 1 |
| 2 | These ask: `printf 'x\n';echo "A B">.e"n"v`, `echo "line one\nline two">.e"n"v`, `grep 'S\w' f; cat "my dir"/.e"n"v`, `echo "say \"hi\" now">.e"n"v`, `cat "a \" b" "my dir"/.e"n"v`, `cat "my dir"/.e"n"v`. | 2 |
| 3 | `echo "$(date +%F)" 'a b';cat<.env$x;f='1'` asks. | 2 |
| 4 | `echo x > $'.env'` and `echo x >> $".env"` ask. | 2 |
| 5 | `echo "${ cat .e''nv; }"`, `echo "${\| cat .e''nv; }"`, `echo "${ cat .env; }"` and `echo "${\| cat .env; }"` ask. | 2 |
| 6 | With no `.env` file present, `echo K > .e"$x"nv`, `echo K > .e$x''nv` and `echo K > ."$E"env` ask. | 2 |
| 7 | `find config -de\⏎lete`, `r\⏎m -rf config` and `rm -rf \⏎ config` ask. `echo a\\⏎rm -rf config` (an even number of backslashes: two commands) still asks. | 2, 3 |
| 8 | Stay silent: `echo "see $x.env file"`, `grep -n ".env" .gitignore`, `echo "see .env file"`, `cat "$F"`, `ls $D/$E`, `curl "http://${HOST}${PORT}/health"`, `cat log.txt`, `curl "http://${HOST}/users/${ID}"`, `git clone "https://github.com/$ORG/$REPO.git"`, `sed "s/$OLD/ .* /" log.txt`, `echo '${ cat .env; }'`. Every existing sensitive-path test passes unchanged. | 1, 3 |
| 9 | With `certs/a/b/server.pem` and `deploy/x/prod.yml` present, these ask: `cat ${D}rts/**`, `cat cert${x}/**`, `tar czf o.tgz ${D}erts/**/*`, `cat dep${x}/**`, `rm -rf certs/*$x`, `rm -rf certs/$x*`, `rm -rf certs/*$x*`, `grep -r KEY deploy/*${env}`, `echo K > ".claude/sensitive-paths${\|:;}.txt"`, `cat ".e${\|:;}nv"`. | 3 |

---

## Evaluation & Acceptance

### Success Criteria (observable, pass/fail)

| # | Given | Expect | How it's checked |
|---|-------|--------|------------------|
| 1 | AC 1 commands | no variable-made `**` walk; the wide absolute pattern asks; each run ends under 10 s | automated (`.claude/hooks/tests/test_t378_guard_gaps.py`) |
| 2 | AC 2-7 and 9 commands | ask | automated (same file) |
| 3 | AC 8 commands | silent; older suites pass | automated |

### Verification Command (exact, runnable)

```bash
python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t378_guard_gaps.py .claude/hooks/tests/test_t375_dequote_tokens.py .claude/hooks/tests/test_t376_admin_state_folder.py .claude/hooks/tests/test_t371_admin_approval.py .claude/hooks/tests/test_t374_folder_rule_followups.py .claude/hooks/tests/test_t363_folder_level.py .claude/hooks/tests/test_pre_tool_sensitive_path.py .claude/hooks/tests/test_t316_list_self_protect.py .claude/hooks/tests/test_t314_fix_round.py .claude/hooks/tests/test_t314_online_approval.py .claude/hooks/tests/test_t342_quoted_glob.py
```

### Evidence (filled by reviewer at Stage 4/5)

> Filled in `tasks/TASK_REVIEW_T378.md`.

---

## UI / Design Acceptance Criteria

No UI. ☐ N/A: a PreToolUse hook.

---

## Approach

**Pattern reference**: `test_t375_dequote_tokens.py` (harness); `MAX_CD_FOLDERS` in the hook (too wide to judge: raise, so the hook asks).

**Vital slice**: in the hook only —
- a second word reading that pairs quotes as the shell does, added to the T375 reading (union: it only adds asks);
- built parts replaced before quotes are removed; `${ …}` and `${|…}` are not built parts;
- `$` allowed before a quoted redirect target;
- backslash-newline (odd count only) joined before segments are split;
- runs of `*` made by variables collapsed to one; a too-wide absolute pattern raises.
- fix round 2 (2026-12-10, the owner's answer to Q92 after Reviewer round 4 FAIL): every disk search goes through one function, `search_disk`. A `**` search that starts outside the current folder, or from the filesystem root, raises (the hook asks, unwalked), whatever the command and whoever typed the `**`. This also ends the cut-list item "a `**` the user typed" for a search outside the current folder: `ls /usr/**/x.h` now asks.

**Cut list** (not built; each stays open):
- a `**` the user typed (walked before T375 too)
- relative patterns with many variable folders in a very large project (slow, bounded by the project)
- the heredoc-apostrophe report (not reproduced on `31578ac1`)
- reviewer P3 items: extra asks on messages, `${x:-${y}}` nesting, quadratic time on many unclosed `${`
- `eval`, `python -c`, words built from a variable alone (recorded limits since T375)

Design reason: three Advocates (2026-11-26) agreed that patching one shape at a time does not converge, and that a fix should fail toward asking.

---

## Edge Case Checklist

- [ ] The added reading must not undo `echo "see $x.env file"` staying silent
- [ ] `echo a\\⏎…` is two commands: do not join
- [ ] A hook error still asks (fail closed)
- [ ] Pin-test pre-flight: the sensitive-path suites in the Verification Command
- [ ] Stale references: the hook header's list of recorded limits

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `.claude/hooks/pre_tool_sensitive_path.py` | the vital slice and the header |
| `.claude/hooks/tests/test_t378_guard_gaps.py` (new) | AC 1-8 |
| `docs/claude-md/tracks.md` | one sentence: a too-wide pattern asks under `[admin]` and `[ticket]` too (R3-P2-2) |
| Pre-existing pin tests | the sensitive-path suites: expected unchanged; a failure is escalated, not repointed |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/settings.json` | the user's settings (uncommitted edits present) |
| `.claude/sensitive-paths.txt` | which paths are sensitive is unchanged |
| `.claude/hooks/pre_bash_block_unsafe_merge.py` | the merge gate is unchanged |
| `../wt-t377` | another session's worktree |

---

## Test Plan

Test first: the new file fails on `main`. Then the change, the Verification Command, and the full suite compared with the `main` baseline.

---

## Completion Checklist

- [ ] Implementation done
- [ ] `code-review` run; `security-review` run
- [ ] Tests written AND pass — output in `tasks/TASK_REVIEW_T378.md` Evidence
- [ ] Auto verify pass
- [ ] `memory/` updated (if new patterns)
- [ ] Board current

---

## Questions Log

- 2026-11-27 DEBATE how to fix the two shapes that still walk from `/` → ask without walking, `ls "$D"/**` included (Advocate 1: ask without walking, leave `ls "$D"/**` out and narrow AC 1; Advocate 2: ask without walking, include it; Advocate 3: ask without walking, leave it out) ⚠ decided for you — please review (reports/question_T378_20261127T122638.html)
- 2026-12-10 Q92, the owner: "Fix it with one check at every disk search, then review again" (after Reviewer round 4 FAIL at `30bd5af6`).
- 2026-12-10 Reviewer round 5 PASS at `bae825c7` with R5-P2-1 (a `..` after a wildcard part leaves the current folder unseen). Fixed in the same ticket: it contradicts the rule the owner chose in Q92 (one check at every disk search). R5-P3-1 (a link met after a wildcard is followed) and R5-P3-2 stay open.
- 2026-12-10 Q106, the owner ran `git merge main --no-edit` in this worktree by hand; the 5 conflict blocks in the hook were resolved keeping both sides. T409's `join_continuations` replaces this ticket's `join_continued_lines` and `command_segments` (the same reading: lines as written and as joined).
