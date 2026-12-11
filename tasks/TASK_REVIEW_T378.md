# TASK_REVIEW — T378: The sensitive-path hook answers in time and sees six more shell spellings

> Sibling of `tasks/TASK_GUIDE_T378.md`. Independent review (qa-expert), 2026-11-26.
> Commit `f6fff0add5bbf35ee87551d1820ddf217b11a8b1`, diff `main...f6fff0ad` (merge base `c16d3751`).

> **Latest: Round 7 PASS at `064b73bff6c57e3f7f957400f12223c39d406264`** (`## Round 7`; no P0, P1 or P2; 4 P3). Before that: Round 6 PASS at `363ba596` (`## Round 6`). Before that: Round 5 PASS at `bae825c7d9654554e5d65f5c81a63519a7c41243`** (`## Round 5`; one P2 to fix before the merge). Round 4 FAILED at `30bd5af6`; round 3 passed at `d7ed7e8f`;
> directly below are round 1. The Evidence and Demonstration blocks describe the final commit.

## Verdict: PASS

(Round 7, `064b73bf`: PASS, 0 P0, 0 P1, 0 P2, 4 P3. Before that, round 6, `363ba596`: PASS, 0 P0, 0 P1, 0 P2, 3 P3. Before that, round 5, `bae825c7`. The paragraph below is round 1, at `f6fff0ad`, kept as written.)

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

## Round 4

> Independent review (qa-expert), 2026-11-27. Commit `30bd5af6d73623e4190403668f692964abe1622f`,
> diff `main...30bd5af6` (merge base `c16d3751`; `main` is `9e0675f5`). Whole diff reviewed.
> The banner at the top of this file and the "full smoke suite" Evidence row still describe `d7ed7e8f`.

### Verdict: FAIL

P0 0, P1 1, P2 2 (one open from round 3), P3 2. The commands of the failed verification run are fixed. The same walk remains
when the command is `grep`, `rg`, `echo`, `printf` or `python -c`, so AC 1 does not hold (R4-P1-1).

### Method and limits

- The `Skill` tool is not available in this session. I followed `skills/code-review/SKILL.md` and
  `skills/code-review/references/security-reviewer.md` by hand, as one reviewer. No persona was spawned,
  no second agent re-checked a finding, and the built-in `security-review` did not run. I applied no fix:
  this round may edit only this file.
- No probed command ran in a shell. `glob.iglob` was stubbed in every probe and test run: a wildcard
  pattern outside the fake project or the scratch folders was recorded and answered empty. Each probe
  and test run had a timeout. "Walk" below means "the hook requested this recursive pattern".
- `memory_search` was not called: the review was limited to the repo.
- Lane check: `lane: C2, 3 files, 436 lines, FITS; unpredicted: tasks/TASK_GUIDE_T378.md`.
- Entry point `main()`: reachable (run end to end below).

### The failed verification run, re-checked

| Command | `c16d3751` | `99a54a03` | `30bd5af6` |
|---|---|---|---|
| `rm -rf config; echo "${ ls /**/zz; }"` | ask, no walk | ask, walks `/**/zz` | asks, no walk |
| `echo "${ ls /**/zz; }"; cat .env` | ask, no walk | ask, walks | asks, no walk |
| `echo "${ ls /**/zz; }"` | silent | silent, walks | asks, no walk |
| `cat "$ROOT"/**/package.json` | silent, walks | ask, walks | asks, no walk |
| `cat ${ROOT}"/**/package.json"` | silent, walks | ask, walks | asks, no walk |
| `ls "$D"/**/*.py` | silent, walks | ask, walks | asks, no walk |
| `ls "$D"/**` | silent, walks | silent, walks | asks, no walk |
| `curl "http://${HOST}${PORT}/health"`, `ls /$a$b/x` | walks | silent, no walk | silent, no walk |
| `ls /$a/$b/x`, `mkdir -p /tmp/b/$A/$B`, `rm -f /tmp/$USER/*/*.tmp`, `test -f "/opt/$APP/$VER/bin"` | silent | asks | asks |

### P0

None.

### P1

**R4-P1-1. Behind a data command, a quoted variable before a typed `**` is still walked from the
filesystem root.** `.claude/hooks/pre_tool_sensitive_path.py:438-448` and `:523-532`, confidence 100.
Blocks the merge.

`refuse_wide_fragments` reads `masked`, which comes from `strip_quoted_spans(unheredoc)` (line 438).
Behind `grep`, `rg`, `echo`, `printf` or `python -c` that call removes the quoted variable, so the
check sees `/**/x` with no variable. The main loop (lines 446-448) then globs it.

| Command | `c16d3751` | `30bd5af6` |
|---|---|---|
| `grep -rn TODO "$PWD"/**/*.ts` | silent, walks `/**/*.ts` twice | walks it once, then asks |
| `printf '%s\n' "$DIR"/**/*.js` | silent, walks twice | walks once, then asks |
| `echo "$D"/**/*.py` | silent, walks twice | walks once, then asks |
| `python3 -c "import sys" "$D"/**/x` | silent, walks twice | walks once, then asks |
| `grep k $ROOT"/x"/**/y` | silent, walks `/**/y`, `/x/**/y` | walks `/**/y`, then asks |
| `rg foo "$D"/**` | silent, walks `/**` | **walks `/**`, silent** |
| `echo "$D"/**` | silent, walks `/**` | **walks `/**`, silent** |
| `cat .env; echo "$D"/**/zz` | asks after two walks | asks after one walk |

- AC 1 says such a pattern "is not walked either: the hook asks" (`tasks/TASK_GUIDE_T378.md:57`).
- Header lines 85-86 say the same of a fragment the quotes cut out (`"$ROOT"/**/x`, `"$D"/**`).
- The Debate of 2026-11-27 chose "ask without walking, `ls "$D"/**` included".
- The verification run failed this sentence of AC 1 on `cat` and `ls` (its step 2). The new tests
  (`VerifyFindings.QUOTED_VARIABLE`) use only `cat` and `ls`, so they pass.
- Merge base: it walks too, so this is not a regression. A bare `/**` is cheap (the hook takes 200
  matches, as round 3 noted); `/**/name` is the costly shape.
- Security lead `needs_validation`: the walk outlasts the hook time limit, so a listed path in the same
  command is read with no ask. Missing fact: the walk time against that limit
  (`.claude/settings.json:77-84` sets none for this hook). Safe check: time the walk in a container.

Action: also judge the fragments of the unstripped text, with quoted globs masked. Tried on a scratch
export: after the existing call, `refuse_wide_fragments(QUOTE_PATTERN.sub(<mask globs of a span with no
substitution>, unheredoc))`. All six walking shapes probed then ask with no walk (`grep -r`, `rg`, `echo` x 2,
`printf`, `python3 -c`); `echo "see $x /**/ here"`, `echo "see $x.env file"` and
`sed "s/$OLD/ .* /" log.txt` stay silent. `test_t378_guard_gaps.py`, `test_t375_*`, `test_t342_*` and
`test_pre_tool_sensitive_path.py` on that export: 90 passed, 2 failed
(`test_ac6_manifest_ships_hook_and_list`, `test_ac6_settings_merge_wires_the_hook_into_existing_settings`;
the export holds `.claude` only, and I did not read the two failure messages). Pin `grep`, `rg` and
`echo` cases in `VerifyFindings`.

### P2

**R4-P2-1. The second word reading makes a root walk that the merge-base hook does not make.**
`.claude/hooks/pre_tool_sensitive_path.py:552` and `:583-590`, confidence 100.
Fix in the same round: it is the failure class of the verification run's step 1. Present since
`f6fff0ad` (first implementation commit); no earlier round reported it.

| Command | `c16d3751` | `30bd5af6` |
|---|---|---|
| `cat "a /"**/zz` | silent, no walk | silent, walks `/**/zz` |
| `ls "x y /"**/zz` | silent, no walk | silent, walks `/**/zz` |
| `cat .env; cat "a /"**/zz` | asks, no walk | walks `/**/zz`, then asks |
| `cat .env; cat "notes: /"**/zz` | asks, no walk | walks, then asks |
| `rm -rf config; ls "x y /"**/zz` | asks, no walk | walks, then asks |

The lexed reading joins the quoted span to `**`, drops the quotes and splits at the space, which leaves
`/**/zz`. A literal reading is judged for width only when the text holds `${ …; }`. In the shell the
path is relative. It breaks Requirement line 3 ("only adds asks or removes a filesystem walk"). It needs
a quoted span with a space and then ` /` right before a `**`, which is an unusual spelling. Same
`needs_validation` lead as R4-P1-1, but here the merge base is better. Action: refuse, unwalked, a
too-wide pattern from a reading that only the second word list adds. Not tried.

**R3-P2-2 (open from round 3).** `docs/claude-md/tracks.md:649-662` on `main` says the hook does not
ask while `[admin]` or `[ticket]` holds, and does not name the new ask under them (stale-reference
sweep). It fails toward the human.

### P3

- **R4-P3-1.** Lines 195 and 527, confidence 100. Two more kinds of word with a variable are still
  walked and silent, as on the merge base: `cat "$#"/**/zz`, `cat "$-"/**/zz` and `cat "$$"/**/zz` (these special
  parameters are not in `BUILT_PART_PATTERN`), and `cat "it's $ROOT's"/**/package.json`
  (`re.sub(r"'[^']*'", …)` pairs the apostrophes inside `"…"` and removes the variable).
- **R4-P3-2.** Line 530, confidence 100. New in this fix round: `URL_SCHEME_PATTERN.search` gets the
  whole prefix of the word for each `//` token, so the time grows with the square of the length.
  `cat "$x"` + `://*` x 12000 (48,008 characters): `c16d3751` 0.64 s, `99a54a03` 0.60 s,
  `30bd5af6` 11.51 s. Made-up input. Action: pass a short slice, as line 585 does.
- R3-P3-2 to R3-P3-4 stay open from round 3; not re-measured.

### Ask-to-silent check (Requirement line 3)

- By reading `99a54a03..30bd5af6`: the fix round adds one raise before the main loop and widens the
  condition of an existing raise. It adds no glob and removes no token. A raise becomes an ask.
- Random run, 371,053 commands, three hooks, `sensitive_hits`: no ask-to-silent case from `99a54a03`.
  86 cases from `c16d3751`; all 86 ask again, through real hits, when the new hook's
  `VARIABLE_RUN_PATTERN` and `URL_SCHEME_PATTERN` are disabled (the written exception). No walk request
  that `99a54a03` does not make. One request that `c16d3751` does not make: a further root walk in a
  command where the merge base already walks the same URL pattern.
- The random run did not produce R4-P1-1 or R4-P2-1; targeted probes did.

### Leads rejected

- "The fix round makes a new ask fail open": rejected, `main()` turns the `ValueError` into an ask.
- "A single-quoted `${ …` now turns a quoted glob into an ask": rejected for
  `echo '${ x }'; ls "/tmp/*/*"` (silent).

### Runs

- Verification Command in the worktree at `30bd5af6`, with the stub:
  `210 passed, 453 subtests passed in 38.84s`. The stub refused one pattern: `/.???`
  (`test_t375_dequote_tokens.py::Dequote::test_r5_p2_a_dot_led_glob_after_a_dot_slash_is_a_name`).
- The new test file on the `c16d3751` hooks: `67 failed, 22 passed, 33 subtests passed in 5.55s`.
- The new test file on the `99a54a03` hooks: `26 failed, 25 passed, 71 subtests passed in 6.00s`.
- Real hook `main()` in a subprocess at `30bd5af6`: `grep -rn TODO "$PWD"/**/*.ts` answers `ask` and
  the stub logs `'/**/*.ts'`; `rg foo "$D"/**` answers nothing and the stub logs `'/**'`.
- Merge check: export of `main` (`9e0675f5`) plus this branch's `.claude/hooks` diff (`patch -p1`,
  `git init` in the scratch copy), the 11 Verification Command files and `test_t377_ticket_tag.py`:
  `218 passed, 455 subtests passed in 51.17s`.
- Full suite: run by another process. Not run here.
- `verify`: not filled.
- WITNESS: qa-expert reviewer session, 2026-11-27.

---

## Auto decisions

Mode: auto
1. The 5 conflict blocks of the owner's hand-run merge of `main` (Q106) keep both sides; T409's `join_continuations` replaces this ticket's `join_continued_lines` and `command_segments`, and `only_reads` reads both readings — RULE: `tasks/TASK_GUIDE_T378.md § Questions Log` (the Q106 line: "resolved keeping both sides")
2. Every wildcard search of the hook goes through one function, `search_disk`; a `**` search that starts outside the current folder, or from the filesystem root, asks, unwalked, a typed `ls /usr/**/x.h` included — RULE: `tasks/TASK_GUIDE_T378.md § Questions Log` (the Q92 line: "Fix it with one check at every disk search, then review again")
3. Reviewer round 5 finding R5-P2-1 (a `..` after a wildcard part) fixed in this ticket, then reviewed again — RULE: `docs/claude-md/pipeline-stages.md:280` ("Address all findings before moving to Stage 5")
4. R5-P3-1 (a link met during a search is followed): kept as a recorded limit for a follow-up ticket; only the `search_disk` docstring was corrected (`064b73bf`, no behavior change), then reviewed again — DEBATED: recorded limit, follow-up ticket, docstring corrected now (Advocate 1: text fix now, a walker that follows no link as a follow-up, sooner only if a hook timeout lets a call through; Advocate 2: recorded limit, docstring corrected, follow-up with real-link tests; Advocate 3: recorded limit, docstring corrected, follow-up) ⚠ decided for you — please review
5. Open P3 findings stay open: R5-P3-2, R6-P3-1, R6-P3-2, R7-P3-1 (the header's `server$x.pem` example says "silent", it asks), R7-P3-2 ("unwalked" is loose for a one-folder listing) — RULE: `skills/code-review/SKILL.md § Finding Classification` (P3: "Optional")
6. The Debate of decision 4 is logged here only, not under the guide's `## Questions Log` — RULE: `docs/claude-md/pipeline-stages.md § Stage 4: Review` (after the reviewed commit only `tasks/TASK_REVIEW_<ID>.md`, `PROJECT_KANBAN.md`, `tasks/MINIMAL_LOG.md` or `memory/*.md` may change)
Checks: tests — Verification Command plus `test_t377`, `test_t382_*`, `test_t387`, `test_t397`, `test_t398`, `test_t409` at `064b73bf`: `305 passed, 781 subtests passed in 60.66s`; full suite at `363ba596` (the code of `064b73bf` but for one docstring): `4 failed, 9740 passed, 7 skipped, 850 subtests passed in 574.11s` (the 4 are named in the Evidence row; none tests this hook's logic); reviews — Reviewer round 5 PASS at `bae825c7` (1 P2, fixed), round 6 PASS at `363ba596` (0 P0-P2), round 7 PASS at `064b73bf` (0 P0, 0 P1, 0 P2, 4 P3); Supervisor `code-review` of `main...363ba596`: no P0-P2, lane `C2, 4 files, 497 lines, FITS; unpredicted: tasks/TASK_GUIDE_T378.md`; built-in `security-review`: no HIGH or MEDIUM finding (its file list came from an old base; the hook diff was read directly, with no sub-task); real run — the hook's `main()` in a subprocess (`EverySearchAsks`): `grep -rn TODO "$PWD"/**/*.ts` answers ask in under 10 s (auto-checked, not /verify)
Memory: `memory/decisions.md` — T378: every wildcard search of the sensitive-path hook goes through `search_disk`
Not done: merge (yours); auto verify: ☑ pass (session b32a8191-1e42-4e1e-8bac-213626031ef9, commit bf71029e9cd7af75b6fe10d1ff67a757a979a8f9, log .claude/verify-runs/T378-bf71029e9cd7.log); follow-up tickets not registered: a search that follows no link (R5-P3-1), what Claude Code does when this hook passes its time limit (all 3 Advocates asked, nobody checked), the open P3 list of decision 5; the `[ticket]` sensitive-call log lines are not copied here: the command that listed the log folder was denied

Notes for the reader:
- The round 6 reviewer handed back the text `PLACEHOLDER`; its record in this file is complete and its probe files exist. The round 7 reviewer reported that it did not read `PROJECT_SPEC.md` and `agents/qa.md` as separate steps (a process gap).
- No reviewer had the `Skill` tool: each followed `skills/code-review/SKILL.md` by hand. The two `Skill` runs are the Supervisor's.
- No round since round 4 ran the old hook against the new one; rounds 5-7 judged "no ask goes silent" by reading the diff.
- `tests/test_t356_middle_track.py::test_ac6_no_hook_or_settings_change` fails on every branch that changes a file under `.claude/hooks`, this one included.

---
Closed: row moved to Done 2026-12-11 — auto verify pass (session b32a8191-1e42-4e1e-8bac-213626031ef9, commit bf71029e9cd7af75b6fe10d1ff67a757a979a8f9); Gates 5 and 6 checked

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `.claude/hooks/tests/test_t378_guard_gaps.py` covers AC 1-9; `EverySearch` and `EverySearchAsks` (fix round 2) cover R4-P1-1, R4-P2-1, R4-P3-1 and R5-P2-1. At `064b73bf`, with the other sensitive-path suites: `305 passed, 781 subtests passed in 60.66s` |
| Verification command run | ☑ pass | Reviewer round 7, `064b73bf`, `glob.iglob` stubbed: `216 passed, 495 subtests passed in 37.19s` |
| Negative cases hold | ☑ pass | Red runs: the test file of `77dd9b72` on the hook of `main` `36f59dda`: `64 failed, 22 passed, 36 subtests passed in 184.04s`; `EverySearch` before `search_disk`: `23 failed, 2 passed, 28 deselected, 3 subtests passed in 0.16s`; the three R5-P2-1 cases before their fix: `3 failed, 6 passed, 25 deselected, 38 subtests passed in 0.92s`. Round 7 probes: `ls /usr/**/x.h`, `cat */../../**/x`, `grep -r K "$PWD"/**/*.ts` raise (ask); `ls $D/**`, `curl "http://${HOST}${PORT}/health"` stay silent |
| verify | ☑ pass | auto-run by hook, session b32a8191-1e42-4e1e-8bac-213626031ef9, commit bf71029e9cd7af75b6fe10d1ff67a757a979a8f9, log .claude/verify-runs/T378-bf71029e9cd7.log — pass |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | Rounds 5-7: the hook, the test file, the `docs/claude-md/tracks.md` sentence, the guide diff, the merge resolution of `b664835b`, the merged-in suites (`test_t377`, `test_t382_*`, `test_t397`, `test_t409`) |
| Full smoke suite still green (no regression) | ☑ pass | Supervisor, `python3 -B -m pytest -q -p no:cacheprovider .claude/hooks/tests tests` at `363ba596` (`064b73bf` adds one docstring): `4 failed, 9740 passed, 7 skipped, 850 subtests passed in 574.11s`. The 4: `test_agent_guide_dedup.py` (AGENTS.md against a pinned commit; this branch does not change AGENTS.md against `main`), `test_kanban_section_parsing.py` (a T147 board row), `tests/test_auto_verify.py::test_t189_ac3_a_minimal_record_with_no_new_test_line_keeps_the_row` (passed alone: `1 passed, 252 deselected in 0.47s`), `tests/test_t356_middle_track.py::test_ac6_no_hook_or_settings_change` (fails on any branch that changes `.claude/hooks`). Not compared with a full run on `main` |
| **Companion score (easy-verifier)** | ☑ N/A | Not run |
| **UI: Visual regression (diff or verdict pasted)** | ☑ N/A | No UI: a PreToolUse hook |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ N/A | No UI: a PreToolUse hook |
| **UI: Responsiveness at target viewports** | ☑ N/A | No UI: a PreToolUse hook |

---

## Demonstration

**BEFORE**: the test file on the hook of `main` (`36f59dda`), 2026-12-10: `64 failed, 22 passed, 36 subtests passed in 184.04s` (the run took 3 minutes: the old hook searched the disk).

**AFTER**: `305 passed, 781 subtests passed in 60.66s` (Verification Command plus the newer sensitive-path suites, `064b73bf`).

**DELTA**: The listed spellings ask and adjacent variables make no recursive search. Every wildcard search goes through `search_disk`: a `**` search that starts outside the current folder asks without a search, behind any command (`grep`, `rg`, `echo`, `printf`, `python -c` included) and for a typed `**` too. Still open: a link met during a search is followed (R5-P3-1).

**WITNESS**: qa-expert reviewer sessions, rounds 1-3 (2026-11-26), round 4 (2026-11-27), rounds 5-6 (2026-12-10), round 7 (2026-12-11).

---

## Fix round 1 record (2026-11-27, history)

The report of the first fix round, kept as written apart from its field names. Its open question was answered by the owner on 2026-12-10 (Q92).

1. Fix round 1 after the auto verify `fail` on `99a54a03` — RULE: `docs/claude-md/tracks.md § Admin tag` (a `fail` starts a fix round); reviewer and Advocates at effort `high` — RULE: `docs/claude-md/tracks.md § Switching track`
2. Both shapes: ask without searching the disk, checked before any glob — Debate of 2026-11-27 (guide Questions Log): ask without walking (Advocate 1: ask without walking, brace code checked for `**` only; Advocate 2: ask without walking, `too_wide` on any command with `${ …; }`; Advocate 3: ask without walking, `too_wide` on the `${ …; }` word) (decided for the owner then)
3. `ls "$D"/**` asks too, although Advocates 1 and 3 proposed leaving it out and narrowing AC 1 — RULE: `AGENTS.md § Karpathy Engineering Principles` ("never an Acceptance Criterion"); `tasks/TASK_GUIDE_T378.md:57`
4. The `${ …; }` check uses `too_wide` (`**` or two wildcard folders) on the whole command — RULE: `tasks/TASK_GUIDE_T378.md § Requirement` (the change only adds asks or removes a filesystem walk)
5. Unquoted `$D/**` stays silent and unwalked — RULE: `tasks/TASK_GUIDE_T378.md § Approach` (words built from a variable alone are a recorded limit)
Pause: unsure — round 4 found the same disk walk behind other commands; how should the guard stop it?; options: check every disk search in one place / patch the reviewer's cases and review again / merge nothing and keep `main`
Checks then: tests — Verification Command `210 passed, 453 subtests passed` at `30bd5af6`; on a copy of `main` plus the branch change `218 passed, 455 subtests passed`; full suite same 96 failures as `main`; reviews — Supervisor code-review of `c3a33bae..30bd5af6`: no P0/P1, 1 P2 (R3-P2-2, `tracks.md` text), and it missed R4-P1-1; Supervisor security review, inline: no HIGH or MEDIUM finding; Reviewer round 4 FAIL (P1 1, P2 2, P3 2) (auto-checked, not /verify)
Sensitive paths: 1 call not asked under `[admin]` and logged (reviewer; `.env`, `server.pem`, `.pem`, `prod.yml`) in `~/.claude/harness-anchors/personal-agentic-claude-843e0f45/sensitive-admin-178aa641-43b1-4ee6-a5a8-dadbec8ab0eb.jsonl`
Memory then: `memory/learnings.md` — a second `Evidence` heading hides the real table from the gate; a width check placed before each reading did not close the disk walk
Left open then: merge (admin: after the auto verify pass); auto verify: not started for `30bd5af6` (reviewer FAIL); the `verify` row still holds the fail for `99a54a03`; `html-report` pages for the Supervisor reviews

---
Pause: auto-mode check failed — Risk High, but no decision was DEBATED with 3 Advocates; extended track, but the trace has no `code-review` Skill call (Stage 4 runs in auto mode); Risk High, but the trace has no `security-review` Skill call [report 8c3be9bcbdc1]
Pause: auto-mode check failed — Risk High, but no decision was DEBATED with 3 Advocates; 1 `DEBATED` line(s) need ≥3 Advocate `Agent` calls (description `Advocate <n>:` and a prompt starting `Using the repo, answer alone:`); the trace has 0 [report 886f90b3a54e]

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

---

## Round 3

> Independent review (qa-expert), 2026-11-26. Commit `d7ed7e8fba13cf3547edc87e425a33eb118e6483`,
> diff `main...d7ed7e8f` (merge base `c16d3751`; `main` is `c2b2c111`). Whole diff reviewed.

### Verdict: PASS

P0 0, P1 0, P2 2, P3 4. No finding should block the merge, judged by effect. The only ask-to-silent
changes found are inside the written exception. R3-P2-1 leaves one sentence of AC 1 untrue for a
quoted variable; the merge-base hook is worse there, but the code or the wording needs a fix.

### Method and limits

- The `Skill` tool is not available in this session. I followed `skills/code-review/SKILL.md` and
  `skills/code-review/references/security-reviewer.md` by hand, as one reviewer. No persona was
  spawned, no second agent re-checked a finding, and the built-in `security-review` did not run.
- Probes loaded both hooks (merge base and commit) with `glob.iglob` stubbed: a pattern was answered
  only inside a fake project with no `..`; every other pattern was recorded and answered empty. Each
  probe had a timeout of at most 5 minutes. No probed command was executed in a shell. Bash behaviour
  below rests on the round 2 runs.
- The test runs used the same kind of stub in each subprocess (`sitecustomize.py`): a wildcard
  pattern outside the temp folder and the checkout was answered empty and logged.
- Lane check: `lane: C2, 3 files, 368 lines, FITS; unpredicted: tasks/TASK_GUIDE_T378.md`.
- Entry point `main()`: reachable.

### Earlier findings

| Finding | State at `d7ed7e8f` |
|---|---|
| R2-P1-1 typed `*` beside a variable went silent | Answered. `rm -rf certs/*$x`, `certs/$x*`, `certs/*$x*`, `"certs/$x"*`, `grep -r KEY deploy/*${env}`, `cat`, `tar` and `cp -r` shapes ask on both hooks |
| R2-P1-2 quoted `${\|…;}` in a name went silent | Answered. The five reported commands ask on both hooks |
| R2-P2-1 walk from a `python -c` span | Answered for the reported commands. A narrower walk remains: R3-P3-1 |
| R2-P3-1 stale header on `python -c` | Answered |
| R2-P3-2 new asks on ordinary commands | Unchanged; accepted in AC 1 and the header. See R3-P2-2 |
| R2-P3-3 guide exception added after sign-off | Open: R3-P3-4 |
| Round 1 P1-1 to P3-4 | Still answered: their tests pass |

### Acceptance Criteria

| AC | Result |
|---|---|
| 1 | Pass for each listed command. The sentence on an absolute pattern with a `**` does not hold when the variable is quoted: R3-P2-1 |
| 2-7 | Pass (`test_t378_guard_gaps.py`) |
| 8 | Pass: the listed commands are silent; the older suites pass |
| 9 | Pass (`TypedWalk`, `test_a_brace_part_is_still_read_as_a_built_part`) |

### Ask-to-silent check (Requirement line 3)

- By reading: the old readings of a word stay, except that two or more adjacent built parts with no
  typed `*` beside them give `*` instead of `**` (the written exception). The main token loop is
  unchanged. The redirect pattern only adds an optional `$`. The first reading of `folder_hits` is the
  old one. `only_reads` can only turn True into False.
- Random run, 250,907 commands, both hooks, `sensitive_hits`: 11 ask-to-silent cases. All 11 ask
  again, through real hits, when the new hook's `VARIABLE_RUN_PATTERN` (and `URL_SCHEME_PATTERN`) is
  disabled, and each lost a `**` that adjacent variables had made. None was unexplained.

### P0

None.

### P1

None.

### P2

**R3-P2-1. A quoted variable before a typed `**` is still walked from the filesystem root.**
`.claude/hooks/pre_tool_sensitive_path.py:436-444`, confidence 100.
Should not block the merge. Merge-base hook: worse (same walk, requested twice, and no ask).

| Command | `c16d3751` | `d7ed7e8f` |
|---|---|---|
| `cat "$ROOT"/**/package.json` | requests `/**/package.json` twice, silent | requests it once, then asks |
| `cat ${ROOT}"/**/package.json"` | same | same |
| `ls "$D"/**/*.py` | requests `/**/*.py` twice, silent | requests it once, then asks |
| `ls "$D"/**` | requests `/**`, silent | same, silent (cheap: the hook takes 200 matches) |

The main token loop splits at the quote and globs `/**/package.json` before `dequoted_tokens` raises.
AC 1 ("is not walked either: the hook asks") and header lines 82-84 ("asks, unwalked") are untrue for
this spelling. The cut list ("a `**` the user typed") covers the walk and conflicts with that AC
sentence. Action: call `dequoted_tokens` before the main loop and pin a quoted case in `Walk`, or
narrow AC 1 and the header. Tried on a scratch copy: with the call moved, the first three commands ask
and request nothing outside the project. I did not run the tests on that copy.

**R3-P2-2. `docs/claude-md/tracks.md` still says the hook does not ask under `[admin]` / `[ticket]`.**
`docs/claude-md/tracks.md:649-662` and `:942-943` on `main`, confidence 100 (stale-reference sweep).
Should not block the merge: it fails toward the human. Merge-base hook: behaves as the doc says.

At `d7ed7e8f`, `mkdir -p /tmp/build/$ARCH/$MODE` or `ls $SRC/**/x` asks under both tags, with no log
line and the reason "check failed", so an unattended run stops. Only the hook header records this.
Action: add one sentence to both places in `tracks.md`.

### P3

**R3-P3-1. A new root walk from `"${ …; }"` behind a data command.**
`.claude/hooks/pre_tool_sensitive_path.py:499-500` and `:561-568`, confidence 100.
Should not block the merge. Merge-base hook: differs, it makes no walk.

`echo "${ ls /**/zz; }"`, `printf "${| ls /**/zz; }"` and `grep "${ ls /**/zz; }" log.txt` request
`/**/zz`; the old hook requests nothing outside the project. Both are silent. With `cat .env; ` in
front, both ask, but the new hook walks first. The `too_wide` check applies only to built readings, and
this is the literal reading. It misses Requirement line 3 ("only adds asks or removes a filesystem
walk") for this shape. It needs the bash 5.3 form inside quotes plus a typed absolute `**`.
Security lead `needs_validation`: that the walk outlasts the hook time limit and lets the call through.
Missing fact: the walk time against that limit (`.claude/settings.json` sets none for this hook). Safe
check: time the walk in a container. Action: ask, unwalked, on a too-wide pattern from such a word, or
record it.

**R3-P3-2. More new asks from `python -c` code.** `.claude/hooks/pre_tool_sensitive_path.py:529`,
confidence 100. Should not block: an extra prompt (logged, not asked, under the tags). Merge-base hook:
silent. `python3 -c "print([r.key for r in rows if r.k == 'a'])"` asks for `r.key`
(pattern `**/*.key`). `python3 -c "print(d['a'], row.key)"` asks too.

**R3-P3-3. Long made-up commands are slower.** Confidence 100. Should not block. Merge-base hook: also
slow, less so on these (glob stubbed to answer nothing).

| Shape (about 100,000 characters) | `c16d3751` | `d7ed7e8f` |
|---|---|---|
| many unclosed `${` | 4.40 s | 15.33 s |
| a long word, then many quoted spans | 17.17 s | 23.64 s |
| many `a/`, then many quoted spans | 37.42 s | 50.45 s |
| a quoted run of `a:` | 8.77 s | 13.81 s |
| a quoted long scheme before `://` | 0.13 s | 1.86 s |

The cut list records the `${` shape. The other shapes that finished were within about 2.1 s of the old
time, or faster. One shape (50,000 leading spaces) passed the 60 s probe limit on both hooks.

**R3-P3-4. Records.** Confidence 100. Should not block. Not a hook behaviour, so no merge-base
comparison applies.
- The restated intent and AC 1, 5, 8 and 9 changed after the Requirement Fidelity Gate sign-off. The
  guide's Questions Log is empty. Tell the user about the exception.
- The `TypedWalk` docstring ("Relative patterns only, so the real walk stays inside the temp project")
  is untrue: `cat "cert$x"/**` makes the hook request `/**` (cheap: 200 matches).

### Leads rejected

- "A new reading hides an old ask": rejected, see the ask-to-silent check.
- "The random run shows new recursive walks from `rm -rf /\⏎**`": rejected, the folder rule calls
  `glob.iglob` with `recursive=False`.
- Silent on both hooks, so not new: `cat ${x:-a b}.env`, `cat ".e${x:-${y}}nv"`,
  `echo "${ rm -rf config; }"` (the last two are recorded limits).

### Round 3 evidence

- Verification Command in the worktree at `d7ed7e8f`, with the stub:
  `206 passed, 419 subtests passed in 79.22s (0:01:19)`. The stub refused two patterns: `/**`
  (`TypedWalk::test_ac9_a_typed_double_star_beside_a_variable_still_asks`) and `/.???`
  (`test_t375_dequote_tokens.py::Dequote::test_r5_p2_a_dot_led_glob_after_a_dot_slash_is_a_name`).
- Red run, the new test file on the `c16d3751` hooks, with the stub:
  `38 failed, 18 passed, 28 subtests passed in 38.17s`.
- Merge check: export of `main` (`c2b2c111`) plus this branch's `.claude/hooks` diff (`patch -p1`,
  `git init` in the scratch copy), the 12 sensitive-path test files with `test_t377_*`:
  `214 passed, 421 subtests passed in 206.00s (0:03:25)`.
- Full suite: run by the Supervisor on this commit. Not run here.
- `verify`: not filled.
- WITNESS: qa-expert reviewer session, 2026-11-26.

## Supervisor decisions after round 3 (2026-11-26)

No code or guide change after `d7ed7e8f`: it would need a fourth reviewer. The user decides before the merge.

| Finding | Decision |
|---|---|
| R3-P2-1 quoted variable before a typed `**` | Open. The merge-base hook is worse. AC 1's last sentence is not true for this spelling. Follow-up proposed |
| R3-P2-2 `docs/claude-md/tracks.md` text | Open. Follow-up proposed (the file is outside this task's list) |
| R3-P3-1 to P3-3 | Open; effect judged non-blocking by the reviewer |
| R3-P3-4 records | The two exceptions to Requirement line 3 and the AC changes go to the user in the report. The guide's Questions Log stays empty: the guide may not change after the reviewed commit |

- `security-review`: the built-in skill did not run in any round (the reviewer session has no `Skill` tool). Each round followed `references/security-reviewer.md` by hand; no second agent re-checked a lead.
- Rule conflict, not resolved here: `docs/claude-md/pipeline-stages.md` says "Address all findings before moving to Stage 5"; `skills/code-review/SKILL.md` says P2/P3 fixes are suggestions only.
- Round 3 reviewer note: one of its commands created and removed an empty file `.git/HEAD.probe` in the main checkout; the file is absent.


## Auto verify on `99a54a03` (2026-11-26): FAIL

Copied from the run log `.claude/verify-runs/T378-99a54a0330f4.log` (gitignored). The verdict row above is the hook's.

| Command | merge base / `main` | branch |
|---|---|---|
| `rm -rf config; echo "${ ls /**/zz; }"` | ask, 0.15s | no answer after 30s |
| `echo "${ ls /**/zz; }"; cat .env` | ask, 0.12s | no answer after 150s |
| `cat "$ROOT"/**/package.json` | silent, 18s | walks from `/`, ask after 9.6s |

- The first two rows are R3-P3-1. The reviewer rated it non-blocking from the walk request alone. The run shows that a command that asks on `main` gets no answer in time on the branch, so Requirement line 3 does not hold.
- The third row is R3-P2-1 (AC 1 sentence).
- No fix started: the Supervisor had told the user it would stop and ask if the same defect came back. Waiting for the user's decision.

---

## Round 5

> Independent review (qa-expert), 2026-12-10. Commit `bae825c7d9654554e5d65f5c81a63519a7c41243`,
> diff `main...bae825c7` (branch holds the merge of `main`, `b664835b`). Whole diff of the hook reviewed;
> the fix round alone is `30bd5af6..bae825c7` (hook +35/-13 lines, test +57, `tracks.md` +2, guide +4).
> The banner and the Evidence rows above still describe `30bd5af6`; I did not edit them.

### Verdict: PASS

P0 0, P1 0, P2 1, P3 3. All round 4 findings are fixed. Requirement line 3 holds: the fix round only adds
raises. AC 1-9 hold. One hole remains in the new single check (R5-P2-1): a `..` after a glob part leaves
the current folder and is walked. It is not a regression (the merge base walks it too) and no AC names it,
but the guide says "whatever the command and whoever typed the `**`", so fix it before the merge.

### Method and limits

- The `Skill` tool is not available in this session. I followed `skills/code-review/SKILL.md` and
  `skills/code-review/references/security-reviewer.md` by hand, as one reviewer. No persona was spawned,
  no second agent re-checked a finding, and the built-in `security-review` did not run.
- No probed command ran in a shell. Probes loaded the hook with `glob.iglob` stubbed (a wildcard pattern
  outside the scratch project, or with `..`, was recorded and answered empty), each with a timeout. The
  test runs used a `sitecustomize.py` stub in `PYTHONPATH`; it refused one pattern, `/.???`
  (the same one as round 4). "Walk" means "the hook requested this recursive pattern".
- Limit: a hook blocked my first probe command (it held a `git archive main ...` step to export the `main`
  hook). Exact text: `PreToolUse:Bash hook error: [hook:pre_bash] Auto-mode gate — cannot push/merge: • cannot tell:
  the command may run git push, merge or pull in a hidden form (...)`. I did not run it in another form.
  So this round has no old-hook (`main`) differential run. The ask-to-silent check rests on reading the
  diff and on the round 4 differential runs (371,053 commands, no ask-to-silent case from `99a54a03`).
- I did not run the real hook `main()` end to end: my one scratch attempt (project in the scratchpad)
  gave no output even for `cat .env`, so it proved nothing; I did not debug it. `main()` is covered by
  the suite (`test_t378_guard_gaps.py` `EverySearchAsks`, run below).
- `memory_search` not called (review limited to the repo). Full suite not run by me.
- Lane check not re-run; Entry point `main()` reachable (`_gate` -> `sensitive_hits` -> `command_tokens`).

### Round 4 findings

| Finding | State at `bae825c7` |
|---|---|
| R4-P1-1 data commands (`grep`, `rg`, `echo`, `printf`, `python -c`) walk `/` behind `"$D"/**` | Fixed. All six shapes raise before any `/` search: `grep -rn TODO "$PWD"/**/*.ts`, `rg foo "$D"/**`, `echo "$D"/**`, `printf '%s' "$DIR"/**/*.js`, `python3 -c "import sys" "$D"/**/x` ask, and the stub logs no `/**` pattern |
| R4-P2-1 second reading walks `/**/zz` | Fixed. `cat "a /"**/zz` and `ls "x y /"**/zz` raise; the stub logs only the in-project `<P>/**/zz` |
| R3-P2-2 `tracks.md` stale | Fixed. `docs/claude-md/tracks.md:816-817` names the ask under `[admin]` and `[ticket]` (no log line). The pointer at `:1109` ("the hook does not ask") sits in `### Session tags` and refers to `### Admin tag`; I count it as covered |
| R4-P3-1 `$#`, `$$`, an apostrophe in a quoted span | Fixed: `cat "$#"/**/zz`, `cat "$$"/**/zz`, `cat "it's $ROOT's"/**/package.json` raise |
| R4-P3-2 quadratic URL check | Fixed. `cat "$x"` + `://*` x 12000: `0.57s` total (round 4: `11.51 s` at `30bd5af6`) |
| R3-P3-2 to R3-P3-4 | Unchanged, not re-measured |

### Findings

#### P0

None.

#### P1

None.

#### P2

**R5-P2-1. A `..` after a glob part leaves the current folder, and `search_disk` does not see it.**
`.claude/hooks/pre_tool_sensitive_path.py:609-613` (`search_disk`), confidence 100, security: confirmed
(Medium: needs a deliberate spelling; the merge base walks it too, so not a regression).

`fixed` holds the parts before the first part with a glob character. `start` is that prefix, so a
`..` that comes after a `*` is never resolved. Probe (`sensitive_hits`, stub; project holds
`certs/a/b/server.pem`, `src/a.ts`):

| Command | answer | pattern the hook requested |
|---|---|---|
| `cat */../../**/x` | silent | `<P>/*/../../**/x` |
| `cat */../../../../**/x` | silent | `<P>/*/../../../../**/x` |
| `cat src/**/../../../**/x` | silent | `<P>/src/**/../../../**/x` |
| `cat [s]rc/../../**/x`, `cat src/?/../../**/x` | silent | requested the same way |
| `cat ../../**/x`, `ls src/../../**/x`, `cat ././../**/x` | ask (raise) | none: correct |

Real `glob.iglob` in a scratch tree (`outer/proj/sub`, file `outer/other/x`): the pattern
`<proj>/*/../../**/x` returned `['.../outer/proj/sub/../../other/x']`, so the walk starts in the parent of
the project. With enough `..` it starts at `/`. The walk can outlast the hook time limit, and a call that
names a listed path in the same command then passes unasked (lead `needs_validation`: the walk time against
the limit; `.claude/settings.json` sets none for this hook). The docstring ("no command ... makes the hook
walk the machine"), the header and the guide Approach ("whatever the command and whoever typed the `**`")
are not true for this spelling. No test covers it: `EverySearch.TYPED` has `../../**/x` and `./../**/x`,
both with `..` before the first glob.

Action: resolve the whole fixed part of every `**` search, e.g. in `search_disk` also raise when the
pattern holds a `..` part anywhere before a `**` part (a typed `..` after a glob is no ordinary name), and
add `*/../../**/x` and `src/**/../../../**/x` to `EverySearch.TYPED`. Not tried (this round may edit only
this file).

#### P3

- **R5-P3-1.** `.claude/hooks/pre_tool_sensitive_path.py:609-613`, confidence 75. The check judges the path
  as written, so a link inside the project that points out (`ln -s / l; cat l/**/x`) is judged by its
  `realpath` when it comes before the first glob (raises), but a link met after a glob (`cat */**/x`
  with `*` matching a link to `/`) is followed. The header records "a link inside it is followed"; I only
  note that it covers the second shape too. Not probed with a real link.
- **R5-P3-2.** Line 613, confidence 100. A current folder whose own path holds `*`, `?` or `[` (or is
  `/`) makes every `**` pattern ask: `fixed` stops inside the folder path, so `start` is an ancestor of
  `home`. It fails toward asking, so no blocker. Tests cover `/` (`test_at_the_filesystem_root_a_relative_walk_asks`)
  but not the glob-character folder.
- **R5-P3-3.** Process. The Evidence table and the banner at the top still describe `30bd5af6` (rows
  "New test(s)" and "Negative cases hold" are ticked `fail`; `verify` holds the fail for `99a54a03`). The
  Supervisor updates them after this verdict.

### Acceptance Criteria at `bae825c7`

| AC | Result |
|---|---|
| 1 | Pass. `curl "http://${HOST}${PORT}/health"`, `ls /$a$b/x`, `ls "$a$b/x"` request no `**`; `ls /$a/$b/x` asks (`...beside /*/*/x makes it too wide a pattern`); `cat $ROOT/**/package.json`, `ls /var/log/*$D*` ask, unwalked (the stub logs only in-project patterns). The sentence round 4 failed (a quoted variable before a typed `**`, behind any command) now holds |
| 2-7 | Pass (`test_t378_guard_gaps.py`) |
| 8 | Pass. `echo "see $x.env file"`, `cat "$F"` and `curl "http://${HOST}${PORT}/health"` silent in the probe; older suites pass |
| 9 | Pass. `cat ${D}rts/**` and `rm -rf certs/*$x` ask |

### Requirement line 3 (no call that asks on main goes silent)

- By reading `30bd5af6..bae825c7`: every change is a raise before a glob call or the same glob call through
  `search_disk`. The three former `glob.iglob` call sites (lines 555, 713, 1120) now call `search_disk`;
  `folder_hits` passes `recursive=False` (the old call had the default `False`) and `list(islice(...))` is
  the old result. A raise is an ask (`main()` turns each exception into one). No token is removed, no
  literal reading changed. The one new `only_reads` line only adds segments, so it can only turn True into False.
- `grep -n "iglob("` finds exactly one call in the hook (line 614); `os.walk` (line 969, the folder rule) is
  bounded by its budget and is not a glob.
- Written exceptions unchanged (two variables with no typed `*`; a `scheme://` URL). New asks (not silence):
  `ls /usr/**/x.h`, `cat ../../**/x`, `cat $HOME/**/x`, `ls $(pwd)/**/x` now raise, as `tracks.md:816-817` says.
- Limit: no old-hook differential in this round (see Method and limits).

### Merge resolution (`b664835b`, `.claude/hooks/pre_tool_sensitive_path.py`)

Reviewed by reading `folder_hits`, `only_reads`, `join_continuations` and the diff against `main`.
- `join_continued_lines` and `command_segments` are gone (grep: no hit); `join_continuations` (T409) is the
  one reader, used in `folder_hits` (line 1080) and `only_reads` (line 1199).
- `folder_hits` keeps T409's two readings (`None` between them resets `wheres`), brace expansion of targets
  and the T397 twin logic; the branch change there is the single `search_disk(where, base, recursive=False)`
  line. This also answers round 1 P3-1 (`cd` applied twice): `wheres` resets for the joined reading.
- `only_reads` splits the stripped text and its joined form; both must be reads. No conflict marker is left;
  `python3 -m py_compile` passes.
- The file compiles and the 69 tests of `test_t409_*`, `test_t377_*`, `test_t382_*`, `test_t397_*` pass.

### Leads rejected

- "`search_disk` raises on a relative `**` inside the project": rejected. `cat certs/**`, `ls src/**/*.ts`,
  `cat ./**/package.json`, `cat src/../**/*.ts` ask or stay silent as before, and the stub logs the
  in-project pattern.
- "`next(...)` in `search_disk` can raise `StopIteration`": rejected. The `**` part matches `GLOB_CHARS`, so
  `next` always finds it.
- "Brace words `cat {/,/}**/zz` are walked": rejected. Brace expansions are added as tokens, not globbed
  (silent, as on the merge base).
- "`~/**/x` is walked": rejected. The hook globs `<cwd>/~/**/x`; the shell expansion is a recorded gap of
  the merge base, silent there too.

### Runs

- Verification Command (guide) in the worktree at `bae825c7`, stub in `PYTHONPATH`:
  `216 passed, 492 subtests passed in 37.03s`. The stub refused one pattern: `/.???`.
- Merged-in suites: `test_t409*.py test_t377*.py test_t382*.py test_t397*.py`:
  `69 passed, 217 subtests passed in 17.77s`.
- Probe (`sensitive_hits`, stub), selected lines:
  - `grep -rn TODO "$PWD"/**/*.ts` -> `ask(raise: `/**/*.ts` would search the disk outside the current folder)`
  - `rg foo "$D"/**` -> `ask(raise: `/**` would search the disk outside the current folder)`
  - `cat "a /"**/zz` -> `ask(raise: `/**/zz` would search the disk outside the current folder)`
  - `ls /usr/**/x.h` -> `ask(raise: ... outside the current folder)`
  - `curl "http://${HOST}${PORT}/health"` -> `silent`, no `**` requested
  - `cat */../../**/x` -> `silent`, requested `<P>/*/../../**/x` (R5-P2-1)
  - `cat "$x"` + `://*` x 12000 -> `0.57s` total, no raise
- Real glob check, scratch tree: `['/tmp/claude-1000/s/943816240042/scratchpad/gt/outer/proj/sub/../../other/x']`
  for `<proj>/*/../../**/x`.
- `verify`: not filled. Full suite: not run here.
- WITNESS: qa-expert reviewer session, 2026-12-10.


## Round 6

> Independent review (qa-expert), 2026-12-10. Commit `363ba596abcc2b8a57dc967c1fc3264aa461590d`,
> diff `main...363ba596`. Whole diff of the hook reviewed; the fix round alone is `bae825c7..363ba596`
> (hook +4/-2 lines, test +2/-1, guide +1). The banner and the Evidence rows above describe earlier commits;
> I did not edit them (R5-P3-3 stays).

### Verdict: PASS

P0 0, P1 0, P2 0, P3 3. R5-P2-1 is fixed. Requirement line 3 holds: the one new condition only adds a raise.
AC 1-9 hold.

### Method and limits

- The `Skill` tool is not available in this session. I followed `skills/code-review/SKILL.md` and
  `skills/code-review/references/security-reviewer.md` by hand, as one reviewer. No persona was spawned,
  no second agent re-checked a finding, and the built-in `security-review` did not run.
- No probed command ran in a shell. Probes (Python files under `/tmp/claude-1000/s/943816240042/scratchpad/review6/`,
  patterns inside the files) loaded the hook with `glob.iglob` stubbed (it recorded the pattern and answered
  empty). Test runs used a `sitecustomize.py` stub in `PYTHONPATH` that refuses a pattern with no fixed
  folder or with `..` after a wildcard part; it refused none.
- Real `glob.iglob` was run only on a scratch tree, for five odd `..` spellings (below).
- No old-hook (`main`) differential run: round 5's block on `git archive main` still applies, and I did not
  retry it. The ask-to-silent check rests on reading the diff.
- Not run by me: the full suite, `memory_search`, lane check. Entry point `main()` -> `sensitive_hits` unchanged.

### Round 5 findings

| Finding | State at `363ba596` |
|---|---|
| R5-P2-1 `..` after a glob part leaves the current folder | Fixed. `search_disk` (`.claude/hooks/pre_tool_sensitive_path.py:610-615`) now also raises when `..` is in `parts[len(fixed):]`. Probe: `cat */../../**/x`, `cat */../../../../**/x`, `cat src/**/../../../**/x`, `cat [s]rc/../../**/x`, `cat src/?/../../**/x`, `cat **/../../x`, `cat $x/*/../../**/x`, `cat */*/../../../**/x` all ask, no `**` pattern requested |
| R5-P3-1 link met after a glob is followed | Open (unchanged), P3 |
| R5-P3-2 glob character in the current folder path asks every `**` | Open (unchanged), P3 |
| R5-P3-3 Evidence table and banner stale | Open (process), P3 |

### Findings

#### P0
None.

#### P1
None.

#### P2
None.

#### P3

- **R6-P3-1.** `.claude/hooks/pre_tool_sensitive_path.py:614`, confidence 100. The new test is wider than needed:
  any `..` after the first wildcard part raises, so `cat src/*/../**/x` (which comes back into the project)
  asks instead of walking. It only adds an ask, as the Requirement allows; no change needed.
- **R6-P3-2.** `.claude/hooks/tests/test_t378_guard_gaps.py:179-180`, confidence 90. `EverySearch.TYPED` holds three
  `..`-after-glob cases (`*/../../**/x`, `*/../../../../**/x`, `src/**/../../../**/x`). Not covered: `[s]rc/../../**/x`,
  `src/?/../../**/x`, a variable before the glob. They share the same code path and I probed them (ask), so low risk.
- **R6-P3-3.** `.claude/hooks/pre_tool_sensitive_path.py:610-615`, confidence 75 (not probed with a real link). R5-P3-1
  and R5-P3-2 carry over as written in round 5. Also a part such as `.[.]`, `.?`, `..?` or `..**` is not the name
  `..` and so is not caught by the new test; the real `glob.iglob` on a scratch tree returned `[]` for all five
  (`*/.[.]/../**/x`, `*/.?/../**/x`, `*/..**/x`, `*/.*/**/x`, `*/..?/**/x`): the walk lists no `.` or `..` entry. No bypass.

### Acceptance Criteria at `363ba596`

| AC | Result |
|---|---|
| 1 | Pass. The three variable-pair commands request no `**` (suite); the wide absolute pattern and `cat $ROOT/**/package.json`, `ls /var/log/*$D*` ask, unwalked |
| 2-7 | Pass (`test_t378_guard_gaps.py`) |
| 8 | Pass; older suites pass unchanged |
| 9 | Pass |

### Requirement line 3 (no call that asks on main goes silent)

- `bae825c7..363ba596` changes one condition: `or ".." in parts[len(fixed):]` joins an `if` that raises. A raise is
  an ask (`main()`); the condition is an added `or`, so it can only add raises. No token is removed, no reading changed.
- `grep -n "iglob("` finds one call in the hook (line 616). Written exceptions unchanged.
- `docs/claude-md/tracks.md:816-817` still describes the ask (`ls /usr/**/x.h`); the new shape is one more case of it.

### Runs

- Verification Command (guide) at `363ba596`, stub in `PYTHONPATH`:
  `216 passed, 495 subtests passed in 36.53s` (round 5: `216 passed, 492 subtests passed`; the 3 new cases).
- Merged-in suites `test_t409*.py test_t377*.py test_t382*.py test_t397*.py`: `69 passed, 217 subtests passed in 16.74s`.
- Probe (`sensitive_hits`, iglob stub), selected lines:
  - `cat */../../**/x` -> `raise: ValueError('`*/../../**/x` would search the disk outside the current folder')`, no `**` requested
  - `cat src/**/../../../**/x` -> `raise: ... outside the current folder`
  - `cat src/../**/x` -> `silent`, requested `<P>/src/../**/x` (comes back to the project: as before)
  - `cat ./**/x` -> `silent`, requested `<P>/./**/x`; `cat src/**/*.ts` -> `silent`, requested `<P>/src/**/*.ts`
  - `cat certs/**` -> `hits1`, requested `<P>/certs/**`
- Real glob, scratch tree, five `..`-like parts: all `[]`.
- `verify`: not filled. WITNESS: qa-expert reviewer session, 2026-12-10.


## Round 7

> Independent review (qa-expert), 2026-12-11. Commit `064b73bff6c57e3f7f957400f12223c39d406264`,
> diff `main...064b73bf`. Whole diff of the hook reviewed. The change since round 6 (`363ba596..064b73bf`) is
> the `search_disk` docstring only (hook +6/-4 lines, no code line). The banner and the Evidence rows of the
> guide describe earlier commits; I did not edit them (R5-P3-3 stays).

### Verdict: PASS

P0 0, P1 0, P2 0, P3 4. The round 6 commit changes no code, so Requirement line 3 and AC 1-9 hold as in
round 6. The new docstring is true. Two older comment statements are not exact (R7-P3-1, R7-P3-2).

### Method and limits

- The `Skill` tool is not available in this session. I followed `skills/code-review/SKILL.md` and
  `skills/code-review/references/security-reviewer.md` by hand, as one reviewer. No persona was spawned, no
  second agent re-checked a finding, and the built-in `security-review` did not run.
- No probed command ran in a shell. Probes are Python files under
  `/tmp/claude-1000/s/943816240042/scratchpad/review7/` (patterns inside the files). They call
  `sensitive_hits` with `glob.iglob` stubbed (the stub answered empty for any `**` or `..` pattern and
  recorded it). The test run used a `sitecustomize.py` stub in `PYTHONPATH` that refuses an absolute wildcard
  pattern with no fixed folder, or a `..` after a wildcard part; it refused none.
- No old-hook (`main`) differential run: the block of round 5 on `git archive main` still applies and I did not
  retry it. The ask-to-silent check rests on reading the diff (the only code change since round 6 is none).
- Side note: the `[ticket]` hook logged one of my read-only Bash calls (a `grep` that named `.env` in its text) to
  `sensitive-admin-74f6e5cf-....jsonl`. For the Supervisor's final report.
- Not run by me: `memory_search`, lane check, the full suite. Entry point `main()` -> `_gate` -> `sensitive_hits` unchanged.

### Round 6 findings

| Finding | State at `064b73bf` |
|---|---|
| R5-P3-1 link met after a glob is followed | Now a recorded limit in the `search_disk` docstring (`pre_tool_sensitive_path.py:603-609`). The text is true: `glob.iglob` follows a link met during the search. Closed as documentation; no code change. |
| R5-P3-2 glob character in the current folder path asks every `**` | Open, P3 (fails toward asking), unchanged |
| R5-P3-3 Evidence table and banner stale | Open (process), P3 |
| R6-P3-1, R6-P3-2 | Unchanged, no action |
| R6-P3-3 | The link half is closed (above); the `.[.]` / `.?` note needs no action |

### Findings

#### P0
None.

#### P1
None.

#### P2
None.

#### P3

- **R7-P3-1.** `.claude/hooks/pre_tool_sensitive_path.py:121-122`, confidence 95. The recorded limit says
  `echo x > server$x.pem` "with no such file is silent". It is not: with the shipped list, the probe
  (`sensitive_hits`, project with no `.pem`) returns three hits for it (`server$x.pem`, `server*.pem` and `server.pem`, all
  pattern `**/*.pem`), because the reading with the built part removed (`server.pem`) matches the list as a
  string, file or not. The example it replaced (`echo x > .env$x`) asks the same way (hit `.env`, pattern `.env`). The
  limit itself (a glob finds only a file that exists) may still hold for some name, but the example is wrong.
  Action: pick an example that really is silent, or drop it. Comment only.
- **R7-P3-2.** `.claude/hooks/pre_tool_sensitive_path.py:111-116`, confidence 90. The header and AC 1 say a
  word such as `ls /var/log/*$D*` "asks, unwalked". It asks, but before it raises the first built reading
  `/var/log/***` is expanded once by `search_disk` (the stub logged `/var/log/***`). `***` is not a `**` part, so
  this is a one-folder listing capped at `MAX_GLOB_MATCHES`, not a walk. No hazard; the wording is loose.
- **R7-P3-3.** `.claude/hooks/pre_tool_sensitive_path.py:613`, confidence 100 (R5-P3-2 carried over).
  A current folder whose own path holds `*`, `?` or `[` makes every `**` search ask. Fails toward asking.
- **R7-P3-4.** Process (R5-P3-3 carried over): the guide's Evidence rows and the top banner are stale. The Supervisor updates them.

### Statements of the comments, docstrings and header, checked against the code

| Statement | Result |
|---|---|
| `search_disk`: "the one place the hook expands a wildcard pattern on disk" | True. `grep` finds one `iglob` call (line 618); `os.walk` (folder rule) is budgeted and takes no wildcard |
| `search_disk`: a recursive search starting outside `folder`, or with `folder` = `/`, raises | True: `ls /usr/**/x.h`, `cat ../../**/x`, `grep -r K "$PWD"/**/*.ts`, `cat "$HOME"/**/x`, `ls $(pwd)/**/x` raise |
| `search_disk`: "starts a `**` search outside the current folder" never; a followed link is a recorded limit | True; the limit sentence is accurate |
| Header: a `..` after a wildcard part asks (`cat */../../**/x`) | True (raise) |
| Header: `mkdir /tmp/b/$A/$B`, `ls $SRC/**/x`, `"$ROOT"/**/x`, `"$D"/**`, `echo "${ ls /**/zz; }"` ask | True (all raise) |
| Header: unquoted `$D/**` silent; `echo "${ rm -rf config; }"` silent | True (hits 0) |
| Header: `/$a/$b` not read; `cat "$F"` silent; `find config -d${E}elete`, `rm -r conf${x}ig` silent | True |
| Header: `grep --exclude=".env" KEY src` asks | True (1 hit) |
| Header: `certs/*$x` is `certs/**` | Pass in the suite (AC 9); my stub hid the walk, I saw the `<P>/certs/**` request |
| Header: `server$x.pem` silent | False, R7-P3-1 |
| Header: "asks, unwalked" for a word with a variable | Loose in one shape, R7-P3-2 |

### Acceptance Criteria at `064b73bf`

| AC | Result |
|---|---|
| 1 | Pass. `curl "http://${HOST}${PORT}/health"`, `ls /$a$b/x` silent, no `**` requested; `ls /$a/$b/x` raises; `cat $ROOT/**/package.json` and `ls /var/log/*$D*` raise (R7-P3-2 for the second) |
| 2-7 | Pass (`test_t378_guard_gaps.py`, in the run below) |
| 8 | Pass: `cat "$F"`, `curl "http://${HOST}${PORT}/health"` silent in the probe; older suites pass unchanged |
| 9 | Pass (suite) |

### Requirement line 3 (no call that asks on main goes silent)

- `363ba596..064b73bf` changes docstring lines only (`git diff` shows no code line). So the result of round 6 stands: every
  change of the whole diff is a raise before a glob call, or the same glob call through `search_disk` (`recursive=False` for the folder rule).
- Written exceptions unchanged: two variables with no typed `*` (`ls /$a$b/x`, silent); a `scheme://` URL
  (`cat http://$A/**/x` raises through the other check; `file:///$A/**/x` raises as a local path).
- `docs/claude-md/tracks.md:817-818` still names the ask for `ls /usr/**/x.h` and `mkdir /tmp/b/$A/$B`: true (both raise).
- Limit: no old-hook differential run.

### Runs

- Verification Command (guide) in the worktree at `064b73bf`, `sitecustomize.py` stub in `PYTHONPATH`:
  `216 passed, 495 subtests passed in 37.19s`.
- Probe `/tmp/claude-1000/s/943816240042/scratchpad/review7/probe.py` (`sensitive_hits`, iglob stub), selected lines:
  - `mkdir /tmp/b/$A/$B` -> `raise:a variable or `${ …; }` code beside `/tmp/b/*/*` makes it too wide a p`
  - `ls /usr/**/x.h` -> `raise:`/usr/**/x.h` would search the disk outside the current folder`
  - `cat */../../**/x` -> `raise:`*/../../**/x` would search the disk outside the current folder`
  - `grep -r K "$PWD"/**/*.ts` -> `raise:`/**/*.ts` would search the disk outside the current folder`
  - `ls $D/**` -> `hits0`; `echo "${ rm -rf config; }"` -> `hits0`; `ls /$a/$b` -> `hits0`
  - `curl "http://${HOST}${PORT}/health"` -> `hits0`, no `**` requested
  - `ls /var/log/*$D*` -> `raise:a variable or `${ …; }` code beside `/var/log/**` makes it too wide a pattern`, with `/var/log/***` requested first
- Probe `probe2.py` (shipped list): `'echo x > server$x.pem' [('server$x.pem', '**/*.pem'), ('server*.pem', '**/*.pem'), ('server.pem', '**/*.pem')]`;
  `'echo x > .env$x' [('.env', '.env')]`.
- `verify`: not filled. WITNESS: qa-expert reviewer session, 2026-12-11.
