# TASK_REVIEW — T378: The sensitive-path hook answers in time and sees six more shell spellings

> Sibling of `tasks/TASK_GUIDE_T378.md`. Independent review (qa-expert), 2026-11-26.
> Commit `f6fff0add5bbf35ee87551d1820ddf217b11a8b1`, diff `main...f6fff0ad` (merge base `c16d3751`).

## Verdict: FAIL

The literal AC 1-8 commands hold. Two P1 findings block the merge. P1-1 breaks Requirement line 3
("No call that asks today goes silent"). P1-2 leaves the plain form of an AC 5 spelling silent.

## Method and limits

- The `Skill` tool is not available in this reviewer session. I followed `skills/code-review/SKILL.md`
  and `skills/code-review/references/security-reviewer.md` by hand, as one reviewer. No persona was
  spawned. The built-in `security-review` did not run.
- No second agent has re-checked the security leads (security-reviewer rule "A different checker").
- Probes compared the merge-base hook with the new hook. `glob.iglob` was stubbed in each probe: it
  recorded patterns and answered only from a small virtual project listing. Each probe had a timeout.
  "Walk" below means "the hook requested this recursive pattern"; I did not run a real walk.
- Lane check: `lane: C2, 3 files, 236 lines, FITS; unpredicted: tasks/TASK_GUIDE_T378.md`.
- Entry point `main()` in `.claude/hooks/pre_tool_sensitive_path.py`: reachable.

## Findings

### P0

None.

### P1

**P1-1. A `**` the user typed is now cut to `*`, so calls that asked now pass in silence.**
`.claude/hooks/pre_tool_sensitive_path.py:521`, confidence 100, security: confirmed (Medium).

```python
starred = re.sub(r"\*{2,}", "*", dequote(starred))
```

The line collapses every run of `*` in a word that holds a variable, typed ones included. Real hook
`main()`, old = `ask`, new = no output:

| Command (project holds `certs/a/b/server.pem`, `deploy/x/prod.yml`) | old | new |
|---|---|---|
| `cat ${D}rts/**` | ask | silent |
| `cat cert${x}/**` | ask | silent |
| `tar czf o.tgz ${D}erts/**/*` | ask | silent |
| `cat dep${x}/**` | ask | silent |
| `zip -r o.zip c${x}/**/*.p*` | ask | silent (probe of `sensitive_hits`) |

It also contradicts the new header (line 83, "A `**` the user typed is still walked") and the guide's
cut list. Action: collapse only the runs that substitution made (mark each built part, collapse runs
that hold a mark), and add a test for these commands. Tried on a scratch copy: the first, second and
fourth commands ask again, `/$a$b/x` still requests `/*/x`, and the 10 new tests pass.

**P1-2. `echo "${ cat .env; }"` is silent.**
`.claude/hooks/pre_tool_sensitive_path.py:186` and `:509-511`, confidence 100, security: confirmed
(Low to Medium). Not a regression: the old hook is silent too.

| Command | new |
|---|---|
| `echo "${ cat .env; }"` | silent |
| `echo "${\| cat .env; }"` | silent |
| `echo "x ${ cat .env; } y"` | silent |
| `printf "%s" "${ cat .env; }"` | silent |
| `echo "${ cat config/.env; }"` | silent |
| `echo "${ cat .e''nv; }"` (AC 5) | ask |

bash 5.3.9 ran `echo "${ cat .env; }"` in a scratch folder and printed the file. The word is wholly
quoted and `${ ` is no longer a built part, so the `continue` at line 511 skips it. AC 5 passes only
because `''` puts an inner quote in the word. Action: do not skip a word that matches
`SUBSTITUTION_PATTERN`; add the plain forms to the AC 5 test. Tried on a scratch copy: the first two
commands then ask, and `echo "see $x.env file"` stays silent. `echo "${ rm -rf config; }"` is silent
for a related reason (`shell_data.SPAN_EXECUTOR_PATTERN` does not know `${ `); that file is outside
this task, so fix it or record it as a limit.

### P2

**P2-1. Removing a variable still creates recursive walks.** Line 523, confidence 75.
The empty reading is not collapsed. Requested patterns: `ls /var/log/*$D*` -> `/var/log/**`;
`ls /home/*$x*/y` -> `/home/**/y`; `cat $ROOT/**/package.json` -> `/**/package.json`. A walk that
outlasts the hook timeout lets the call through unasked. The old hook requests the same patterns, so
this is not new. By reading the code, they come from T375's empty reading, so the cut-list reason
"walked before T375 too" does not cover them. Header line 82 ("never `**`") overstates the fix.
Action: do not walk a `**` that a removed variable produced or moved under `/`; or record the limit.

**P2-2. The wide-pattern rule asks on ordinary commands, also under `[admin]` / `[ticket]`.**
Lines 533-534, confidence 100 (ask), 75 (`[admin]`, by reading). Old silent, new ask:
`mkdir -p /tmp/build/$ARCH/$MODE`, `docker run -v /data/$project/$run:/data img`,
`scp "host:/var/log/$app/$day.log" .`, `git clone "https://github.com/$ORG/$REPO.git"`,
`cd /srv/$app/$env && ls`. The paths follow AC 1. The URL is not a filesystem path, and `$day.log` is
a file, not a folder. The `ValueError` is raised inside `sensitive_hits`, before the admin check
(line 1089), so an unattended run stops, with no log line, and the reason reads "check failed".
Action: the Supervisor decides. Options: leave a `//host/...` URL token unwalked and silent, count
only folder parts (not the last part), and record the `[admin]` effect.

**P2-3. The second reading ignores the T342 no-glob mask.** Lines 505 and 532-535, confidence 100.
`sed "s/$OLD/ .* /" file` and `sed 's/ .* "x"//' file` now ask for `.env` (old silent). `sed` does
not glob its script. Action: apply `unexpanded_globs` to the second reading, or record the over-ask.

### P3

- **P3-1.** Lines 787-794 and 802: `folder_hits` runs both readings in one loop, so each `cd` applies
  twice. `cd a && cd b && cd c && cd d && ls \⏎ -l` now asks ("more than 64 possible folders"); old
  silent. Action: reset `wheres` for each reading.
- **P3-2.** Line 194: `WIDE_ABSOLUTE_PATTERN` is quadratic. `ls /` + `a*` x 20000 + `$v`: 4.09 s new,
  0.05 s old.
- **P3-3.** AC 1 edges: `ls /$a/$b` is silent (not walked, not asked), although AC 1 says such a
  pattern asks. `/$a/./$b/./$c/x` and `/$a/../$b/../$c/x` are walked, because `.` and `..` count as
  fixed names.
- **P3-4.** Header line 89 is stale: it says `echo x > .env$x` with no `.env` is silent. Both hooks ask.

### Leads rejected

- "The second reading's blanking hides a word the first reading saw": rejected, the two lists are
  joined (lines 503-506). 168,623 random commands without `**` and 134,165 with `**` showed no
  ask-to-silent change. The random run did not hit P1-1; a targeted probe did.
- "A new exception fails open": rejected, `main()` turns each exception into an ask.
- "`join_continued_lines` backtracks badly": rejected, 200,000 backslashes took 0.21 s.

## Merge note

`main` holds T377, which edits the same hook. On a scratch copy of `main` plus this branch's hook
diff (`patch`, offsets of 1 line), the Verification Command files plus `test_t377_ticket_tag.py` gave
202 passed, 1 failed (`test_sc5_approval_file_is_gitignored_and_untracked`; the copy is not a git
repository). Rebase and re-run after the fix. A `git merge-tree` call was blocked by the merge-gate
hook; I did not work around it.

---

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `.claude/hooks/tests/test_t378_guard_gaps.py` covers the literal AC 1-8 commands. Gaps: P1-1, P1-2 have no test |
| Verification command run | ☑ pass | `195 passed, 385 subtests passed in 42.06s` |
| Negative cases hold | ☑ fail | Red run, new test file on the `c16d3751` hook, `-k "not ac8"` (AC 8 would walk the disk there): `22 failed, 7 passed, 1 deselected, 1 subtests passed in 2.30s`. Fail: P1-1 turns asks into silence; P1-2 stays silent |
| verify | ☐ pass / ☐ fail / ☐ N/A | |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | The hook, the new test, the guide diff, `lib/shell_data.py`, `lib/project_root.py`, the sensitive-path test suites |
| Full smoke suite still green (no regression) | ☑ pass | `.claude/hooks/tests` in the worktree: `6 failed, 5973 passed, 7 skipped`; the three files that hold the 6 failures give the same 6 on a `c16d3751` export (MEMORY.md budget, merge-gate allowlist). Root `tests/` on scratch clones: base `91 failed, 2304 passed`, commit `90 failed, 2305 passed`; each commit failure also fails on base (the one extra on base: `test_auto_verify.py::test_ac5_a_minimal_record_for_another_commit_blocks`). Shell suites not run |
| **Companion score (easy-verifier)** | ☑ N/A | Not run |
| **UI: Visual regression (diff or verdict pasted)** | ☑ N/A | No UI: a PreToolUse hook |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ N/A | No UI: a PreToolUse hook |
| **UI: Responsiveness at target viewports** | ☑ N/A | No UI: a PreToolUse hook |

---

## Demonstration

**BEFORE**: not a pre-commit capture. The reviewer ran the new test file on the `c16d3751` hook after
the commit existed (see "Negative cases hold").

**AFTER**: `195 passed, 385 subtests passed in 42.06s` (Verification Command, `f6fff0ad`).

**DELTA**: The listed AC spellings now ask, and the three adjacent-variable commands request no `**`.

**WITNESS**: qa-expert reviewer session, 2026-11-26.
