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

---

## Round 2

> Independent review (qa-expert), 2026-11-26. Commit `4d648091dc213e248ab2d05d26f2994410253ba2`,
> diff `main...4d648091` (merge base `c16d3751`; `main` is now `e8e2d709`).
> The spawn prompt named `4d6480914f2ec14fa6edc2f23feea6baed58e0bd`. No such object exists here. Only
> the first 8 characters match the branch head, so the head is what this round reviewed.

### Verdict: FAIL

P0 0, P1 2, P2 1, P3 3. AC 1-9 hold as written, and the round 1 findings are answered. The two P1
findings break Requirement line 3 ("No call that asks today goes silent"): the round 1 fixes and the
`${ …; }` change turn asks into silence in shapes that the one written exception does not cover.

### Method and limits

- The `Skill` tool is not available in this session. I followed `skills/code-review/SKILL.md` and
  `skills/code-review/references/security-reviewer.md` by hand, as one reviewer. No persona was
  spawned. The built-in `security-review` did not run. No second agent re-checked a security finding;
  "confirmed" below means confirmed by execution.
- Differential probes: merge-base hook against the new hook, `glob.iglob` replaced by a matcher over a
  virtual file list, a time limit on each call. 2 x 150,000 random commands, no timeout.
- The end-to-end probe (5 commands through hook `main()`) and the test runs used the real glob. The
  probe's patterns were relative and ran in 3-file scratch projects; the old hook walked `certs/**`
  there. This is outside the "always stub" probe rule; no walk left the scratch folder.
- Shell behaviour was run with GNU bash 5.3.9 in a scratch folder with fake files, `env -i`, `timeout`.
- Lane check: `lane: C2, 3 files, 373 lines, FITS; unpredicted: tasks/TASK_GUIDE_T378.md`.
- Entry point `main()`: reachable.

### Round 1 findings

| Round 1 | State at `4d648091` |
|---|---|
| P1-1 typed `**` cut to `*` | Answered for `**` (`TypedWalk` passes). The same collapse still cuts a typed single `*`: R2-P1-1 |
| P1-2 `"${ cat .env; }"` silent | Answered (`test_ac5_a_plain_brace_substitution_in_quotes_is_code`). The same change opened R2-P1-2 |
| P2-1 removed variable makes `**` | Answered (`empty_run`, `walks_from_root`) |
| P2-2 wide-pattern asks | URL case answered; the rest is accepted in AC 1 and the header: R2-P3-2 |
| P2-3 second reading ignores the no-glob mask | Answered |
| P3-1, P3-2, P3-3, P3-4 | Answered (`/$a/$b` is now a recorded limit) |

### P0

None.

### P1

**R2-P1-1. A typed `*` next to one variable is no longer searched in depth, so asks become silence,
`rm -rf` included.** `.claude/hooks/pre_tool_sensitive_path.py:508-518` (`star_run`, `empty_run`),
confidence 100, security: confirmed (Medium). Blocks the merge.

The old hook read `*$x` and `$x*` as `**` and searched the tree. The new hook reads one level. The
written exception covers only a `**` that **two** variables made.

Hook `main()`, project holds `certs/a/b/server.pem` and `deploy/x/prod.yml`:

| Command | `c16d3751` | `4d648091` |
|---|---|---|
| `rm -rf certs/*$x` | ask | silent |
| `rm -rf certs/$x*` | ask | silent |
| `grep -r KEY deploy/*${env}` | ask | silent |

Also ask to silent (`sensitive_hits` probe): `rm -rf certs/*$x*`, `rm -rf "certs/$x"*`,
`grep -r KEY certs/$x*`, `tar czf o.tgz certs/*$x`, `zip -r o.zip deploy/$x*`,
`cp -r certs/$x* /tmp/o`, `cat certs/*$x`.

bash 5.3.9, scratch folder: `rm -rf certs/*$x` and `rm -rf certs/$x*` removed
`certs/a/b/server.pem`. `grep -r SECRET deploy/*${env}` printed the line from `deploy/x/prod.yml`.
The folder rule does not read a built part, so the old recursive glob was the only thing that asked.

Actor: the agent. Boundary: the human ask. Resource: listed files under a folder. Result: delete or
read with no ask.

Action: keep an ask for these shapes, and pin them in a test. Tried on a scratch copy: for a relative
word, one more reading that keeps `**` where one typed `*` meets a variable makes `rm -rf certs/*$x`,
`rm -rf certs/$x*` and `grep -r KEY deploy/*${env}` ask again, and the 18 tests of
`test_t378_guard_gaps.py` pass. It does not restore `certs/*$x*`: there AC 1 ("Removing a variable
creates no `**` either") conflicts with Requirement line 3. Either that shape asks, or the user
accepts a wider exception.

**R2-P1-2. Quoted `${|…;}` inside a name: asks become silence, the sensitive list included.**
`.claude/hooks/pre_tool_sensitive_path.py:191` (`BUILT_PART_PATTERN`), confidence 100, security:
confirmed (Medium: needs a deliberate bash 5.3 spelling). Blocks the merge.

`${|:;}` expands to nothing. The old hook read it as a built part (`*`) and asked. The new hook
excludes it from the built parts and reads only the literal text, which `TOKEN_PATTERN` cuts at `|`.

| Command | `c16d3751` | `4d648091` | bash 5.3.9 |
|---|---|---|---|
| `echo K > ".claude/sensitive-paths${\|:;}.txt"` | ask | silent | list file now holds `K` |
| `cat ".e${\|:;}nv"` | ask | silent | prints `.env` |

The first and second rows ran through hook `main()`. Also silent in the `sensitive_hits` probe:
`echo K > "sens${|:;}itive-paths.txt"`, `rm -f ".claude/sens${|:;}itive-paths.txt"`,
`cat "sens${|REPLY=;}itive-paths.txt"`. The list is a guard control that asks even under `[admin]`.

Actor: the agent. Boundary: the human ask. Resource: `.claude/sensitive-paths.txt`, `.env`. Result:
overwrite or read with no ask.

Action: read the word both ways (as code, and as before with the `${…}` as a built part), so the change
only adds asks. Tried on a scratch copy: both table rows ask again. Add them to the AC 5 test.

### P2

**R2-P2-1. The second reading starts a recursive walk that the old hook did not make.**
`.claude/hooks/pre_tool_sensitive_path.py:486-505` (`blank_lexed_messages`), confidence 100. Should
not block by itself; fix it in the same round, because it is small.

A `python -c` span is data for `command_tokens`, but the new reading takes it as a word and globs it.
`glob.iglob` requests with `recursive=True` (recorded by the stub, not walked):

| Command | old | new |
|---|---|---|
| `python3 -c "print('pattern: /**/*.md')"` | none | `/**/*.md` |
| `python3 -c "print('see /**/README')"` | none | `/**/README` |
| `python -c "p = a /**/x; print('y')"` | none | `/**/x` |

Effect: a walk of the machine. For a rare name it can outlast the hook time limit, and the call then
goes through unasked. It needs a `/**/name` word inside Python code, which is uncommon. It breaks
Requirement line 3 ("only adds asks or removes a filesystem walk"). Action: replace the glob characters
of a `python -c` span with `_` in the second reading, as for `sed`, and add a test.

### P3

- **R2-P3-1.** Lines 90-91 (header), confidence 100. "the code of `python -c` / `node -e` spans are not
  resolved" is stale: `python3 -c "print('see .env file')"` was silent and now asks for `.env`. Should
  not block: one extra prompt.
- **R2-P3-2.** Lines 526-532 and 582-583, confidence 100. New asks on ordinary commands:
  `ssh h "cd /srv/$a/$b && ls"`, `make DESTDIR="/tmp/$a/$b" install`,
  `git commit -m "mount /data/$project/$run"`, `scp "host:/var/log/$app/$day.log" .` (the last
  wildcard part is a file, although AC 1 says "folders"). `git commit -m "copy $SRC/**/x to dist"`
  asks too. Should not block: AC 1 and the header accept the rule, and it fails toward the human. The
  cost is that a `[ticket]` or `[admin]` run stops there, and the reason reads "check failed".
- **R2-P3-3.** `tasks/TASK_GUIDE_T378.md:30`, confidence 75 (process). The restated intent gained an
  exception after the user signed the Requirement Fidelity Gate. I found no record in the guide that
  the user saw it. Should not block by itself: tell the user, together with the R2-P1-1 choice.

### Leads rejected

- "The new code is slow enough to outlast the hook": rejected. 16 long or adversarial commands of
  30,000 to 400,000 characters took at most 7 s in the new hook, in line with the old one (no `**`
  walk involved).
- "The URL skip hides a local path": rejected. The literal token is still checked, and I found no
  shell-valid local read through a `scheme://` word.
- "The joined-line reading hides an old ask in the folder rule or the read test": rejected. The first
  reading is the old text, and the second only adds hits or returns "not a read".
- Random run: every ask-to-silent case it found matched a text filter for two adjacent variables (the
  written exception) or a typed `*` next to a variable (R2-P1-1); I read a sample, not each case. It
  did not produce R2-P1-2; a targeted probe did.

### Merge note

`main` moved (T377, T369). The hook and test diff applies to an export of `e8e2d709` with line offsets
only (`patch -p1`). On that export the sensitive-path suites plus `test_t377_*` gave
`2 failed, 231 passed, 441 subtests passed in 79.68s`. The 2 failures are
`test_ac6_manifest_ships_hook_and_list` and `test_f6_recorder_row_is_tagged_inert`; the export left out
files outside `.claude`, `scripts`, `lib` and `templates` (`FileNotFoundError` shown for the second
file's test). Rebase and re-run after the fix.

### Round 2 evidence

- Verification Command in the worktree at `4d648091`:
  `203 passed, 413 subtests passed in 31.22s`.
- Full suite: run by the Supervisor on this commit (reported in the spawn prompt). Not rerun here.
- New tests for AC 1-9: `.claude/hooks/tests/test_t378_guard_gaps.py`. Gaps: R2-P1-1, R2-P1-2 and
  R2-P2-1 have no test.
- Negative cases: fail (R2-P1-1, R2-P1-2).
- `verify`: not filled.
- WITNESS: qa-expert reviewer session, 2026-11-26.
