# TASK_REVIEW — T319: a backslash never makes a path count as predicted

> Sibling of `tasks/TASK_GUIDE_T319.md`.

---

## Auto decisions

Mode: auto
1. Track extended — RULE: `docs/claude-md/tracks.md` § Track rule (Risk High: changes a safety hook).
2. Took T319 as the next loop ticket; T380 and T379 belong to another live session, T343 waits for T380 — RULE: `docs/claude-md/tracks.md` § Session tags ("not claimed by another live session").
3. The Supervisor wrote the code itself, one task, test first — RULE: `AGENTS.md` § Hard-Stop Gates (Supervisor-level — not skippable by any rationale).
4. How far the fix reaches — DEBATED: match both readings, exempt only a form with no backslash, a protected pattern wins (Advocate 1: both readings, protected verdict wins; Advocate 2: both readings, protected verdict wins; Advocate 3: both readings, exempt on the literal one) ⚠ decided for you — please review. Advocate 1 saw the first commit's title and Advocate 2 read the guide, so the agreement is not fully independent.
5. Repointed the pinned test in `test_t314_backslash_key.py`, whose docstring says "The implementer may not edit it" — FACT: templates/TASK_GUIDE_template.md:82 "the lock ends when the row leaves In Progress"
6. Reviewer P1-1 on `1769902` (a `..` drops the `\` folder, so a predicted file went silent) fixed test first: `is_predicted` now checks the path as written too. P3-3 (docstring) and P3-4 (test name, guard-control order test) fixed in the task's own test files — RULE: `AGENTS.md` § Hard-Stop Gates (Supervisor-level — not skippable by any rationale).
7. Older write gaps from the review — DEBATED: close the quoted-backslash shape here (a Bash command that holds a backslash is never exempt, AC 7), leave `$'…'` redirects and `link/../name` to T382 (Advocate 1: close (a) now, whole command; Advocate 2: close (a) now, heredoc bodies ignored; Advocate 3: close none) ⚠ decided for you — please review. Picked by the guide's restated intent ("a path that holds one names a different file, and the hook asks"), which the Supervisor confirmed under `[admin]`; the whole-command form is the smaller change. Cost: more asks for a predicted file.
8. Reviewer round 2 P1 on `fbb5d20e` (after `cd`, the literal reading's `infra/**` hit skipped the `.claude/state/**` upgrade, so `[admin]` did not ask) fixed test first; its P3-2 got a link-target test; P3-1 is closed by decision 7 — RULE: `AGENTS.md` § Hard-Stop Gates (Supervisor-level — not skippable by any rationale).
9. Reviewer round 3 P1 on `074ff683` (the folder walk stopped at a new literal hit and never reached a protected file): restructured instead of patched. `matching_pattern`, the `cd` state rule (decision 8's edit is undone) and the folder walk are `main`'s again; the literal reading only adds a hit, or a stricter one, at the end of `sensitive_hits` — RULE: `tasks/TASK_GUIDE_T319.md` § Approach ("it only adds asks"). Found while doing it, and fixed test first: a backslash brought in by a glob and dropped by `..` was silent on `074ff683`; the exemption now checks the hit's path and the whole command. Its P3-1 and P3-2 are written into the hook header and T382.
10. Reviewer round 4 PASS on `690a586`; its P2 (also on `main`: the first form's verdict wins in set order, so a link to the sensitive list passes at random) and its two P3 are not fixed here and are added to T382 — RULE: `AGENTS.md` § Karpathy Engineering Principles ("Scope locking: Touch only code required by the task"); `.claude/skills/code-review/SKILL.md` rates P2 "Recommended".
Checks: tests `python3 -m unittest test_t319_predicted_backslash test_t314_backslash_key` — `Ran 29 tests`, `OK`; 21 test files that name the hook: `1 failed, 1452 passed, 405 subtests passed` (the failure, `tests/test_site_story.py::test_every_paragraph_item_cell_and_definition_of_the_old_page_is_on_docs`, also fails on `main` at `4b2af841`); Stage 4 reviewer on `1769902`: FAIL (P1 1, P2 1, P3 4), fixed or registered as in decisions 6 and 7; second reviewer on `fbb5d20e`: FAIL (P1 1, P3 2), fixed as in decisions 7 and 8; third reviewer on `074ff683`: FAIL (P1 1, P3 2), see decision 9; random comparison of `main` against the fix: `runs=12000 asks_on_main=6452 lost=0` (the same script finds `lost=1` on `074ff683`); fourth reviewer on `690a586`: PASS (P0 0, P1 0, P2 1, P3 2; its own comparison: 24000 runs, 0 lost); code-review inline — no P0 or P1, one P3 (an unquoted `infra/main\.tf`, which the shell writes as the predicted file, now asks); security-review inline — no HIGH or MEDIUM; real run: a 14-shape probe of both hooks, branch asks on 8 shapes that `main` passed silently and stays silent on the predicted file (auto-checked, not /verify)
Memory: `memory/learnings.md` — "A guard that rewrites a character before matching must also match the literal text (T319, 2026-11-27)" and "A second reading in a matcher can switch off a rule that runs only when nothing matched (T319, 2026-11-27)", with their `memory/MEMORY.md` line
Not done: merge (admin: after the auto verify pass); auto verify: ☑ pass (session 80524b53-7d50-414c-a48e-73436223e049, commit bb30992cc5deb96947db8e9c0218ad0dc9fb4329, log .claude/verify-runs/T319-bb30992cc5de.log)

Sensitive-path calls the hook did not ask about under `[admin]`: one Bash call that appended the memory entry, whose text names `infra/` paths (log `sensitive-admin-178aa641-43b1-4ee6-a5a8-dadbec8ab0eb.jsonl`).
The reviewer on `1769902` also made one Bash probe call whose command text names `infra/` paths, not asked under `[admin]` (same log).
Three Advocates and the second reviewer also made Bash calls the hook did not ask about under `[admin]` (same log).
The two `Paused:` lines below were written by the stop hook while work was still open; the tests are recorded and decision 7 is now debated.
Paused: auto-mode check failed — no test run in memory/event-trace/T319.jsonl — write /home/hungnguyenhuu/workspace/pets/personal-agentic-claude/.claude/hooks/.state/active_task.d/$CLAUDE_CODE_SESSION_ID with the task ID (minimal-track step 1): `mkdir -p /home/hungnguyenhuu/workspace/pets/personal-agentic-claude/.claude/hooks/.state/active_task.d && printf '%s\n%s\n' "T319" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" > /home/hungnguyenhuu/workspace/pets/personal-agentic-claude/.claude/hooks/.state/active_task.d/$CLAUDE_CODE_SESSION_ID`, then rerun the task's tests so the trace records them under the task, then stop; Risk High, but no decision was DEBATED with 3 Advocates [report f090c41dfcb4]
Paused: auto-mode check failed — Risk High: decision 7 (`RULE`) is a choice — it is flagged ⚠ — so it must be `DEBATED` with exactly 3 Advocates named [report 1cba1829c454]
Closed: row moved to Done 2026-11-27 — auto verify pass (session 80524b53-7d50-414c-a48e-73436223e049, commit bb30992cc5deb96947db8e9c0218ad0dc9fb4329); Gates 5 and 6 checked

## Reviewer findings

Reviewer: T319, commit `1769902ef7e44cb79f608ab9bf99f8c42573b0d8`, diff `main...1769902`. code-review and security-review were done by hand on that diff. Probes ran in throwaway directories, `main` hook against branch hook.

**Verdict: FAIL** — P0: 0, P1: 1, P2: 1, P3: 4.

### P1-1: a call that asked on `main` is now silent (breaks AC 4)

`path_forms` now adds the literal reading, and `is_predicted` accepts **any** predicted form. `normpath` can remove the component that holds the backslash with a following `..`. The literal reading then has no backslash and equals the predicted file, so the new refusal in `is_predicted` does not fire. The union only adds asks in `matching_pattern`, not in `is_predicted`.

Guide predicts `infra/main.tf`; result is `main`, then branch:

```
ask     silent  Write  infra/x\y/../main.tf                          (relative and absolute)
ask     silent  Bash   echo z > "infra/x\y/../main.tf"               (relative and absolute)
ask     silent  Write  secrets/x\y/../../infra/main.tf
ask     silent  Bash   echo z > "secrets/x\y/../../infra/main.tf"
```

Real write, with `infra/x\y` a symlink to `../app/secrets/sub`: the branch hook is silent on `echo z > "infra/x\y/../main.tf"`, and bash then creates `app/secrets/main.tf`, a new file that no guide predicts, in a sensitive folder. Security severity: Medium (guard bypass). Without such a folder or link the shell write fails with "no such file"; what the Write tool itself does with `..` was not tested.

Suggested fix, one line in `main`: `if "\\" not in p and is_predicted(forms, predicted) and not protected:`. Keep the check inside `is_predicted` too, because it covers a link target that holds a backslash. In a throwaway copy this turns all the rows above back to `ask`, and the predicted file stays silent. Add a test for the `x\y/..` shape: no new test compares the exemption with `main` for it, so AC 4 has no oracle.

### P2-1: the guide's bug is still silent through mixed quoting (also on `main`)

With the guide, both hooks are silent; the one-line fix above does not close these:

```
echo z > inf'ra/\main'.tf       creates infra/\main.tf
echo z > inf"ra/\main".tf
echo z > inf''ra/\\main.tf      creates infra/\main.tf
echo z > i\nfra/\\main.tf
```

`shell_word` drops every backslash, including a quoted or escaped one, so the dequoted token is the predicted `infra/main.tf`. The raw pieces match no pattern. Without a guide the first and third shapes ask (checked), so the predicted exemption is what silences them. This needs a deliberately odd spelling. Fix it here or register a follow-up and record it in the hook's "Recorded limitations".

### P3

- P3-1 (pre-existing): `echo z > $'infra\\main.tf'` is silent on both hooks, with or without a guide, and creates the root file `infra\main.tf` (AC 1 names this path for Write and Edit only).
- P3-2 (pre-existing, no backslash needed): `path_forms` applies `normpath` before `realpath`, so with a symlink `infra/lnk`, `echo z > infra/lnk/../main.tf` is silent on both hooks while the OS resolves `..` from the link target. Follow-up candidate.
- P3-3: the module docstring of `test_t314_backslash_key.py` (line 18) still says "Local mode (no board.json) is unchanged: same results as on `main`."
- P3-4: the AC 6 test is named `test_ac4_a_protected_reading_wins_over_an_ordinary_one`, and no test covers "a guard control beats another protected pattern".

Agreed over-asks, not counted: unquoted `infra/main\.tf` (already recorded above), and a symlink whose name holds a backslash and points at the predicted file (`a\b`), which now asks.

### Other calls checked for a silent regression

`matching_pattern`: it returns a hit whenever the old one did, and only moves to a stricter pattern, so the protected and `[admin]` decisions get no weaker (it also removes the old dependence on set order). `admin_must_ask` and `admin_state_write_ok`: more forms can only add asks (read from code, not probed under `[admin]`). `file_key` is unchanged. The only newly silent shape found is P1-1.

### Changes to existing tests: justified

`test_local_predicted_guide_unchanged` pinned the bug. Only its two backslash assertions turned from silent to ask (AC 1); the predicted file still asserts silent and the secret still asserts ask. The guide declares it in the pin-test row, the repointed test fails on the `main` hook, and the T314 row is Done, so its test lock has ended (`templates/TASK_GUIDE_template.md:82`; auto decision 5 cites line 80). The rename and the class docstring follow from it. The module docstring was left stale (P3-3).

### Checks run

- Verification command at the commit: `19 passed, 28 subtests passed`.
- 21 sensitive-path test files at the commit: `1 failed, 1445 passed, 384 subtests passed`; the failure is `tests/test_site_story.py::test_every_paragraph_item_cell_and_definition_of_the_old_page_is_on_docs` (not re-run on `main` by this review).
- Same two verification files against the `main` hook: `15 failed, 16 passed, 16 subtests passed`, so the tests are red before the fix.
- The 21 files with the suggested P1-1 line applied in a throwaway copy: `1 failed, 1445 passed, 384 subtests passed` (the same site failure).

Sensitive-path calls the hook did not ask about under `[admin]`: one Bash probe call of this review, whose command text names `infra/` paths (log `sensitive-admin-178aa641-43b1-4ee6-a5a8-dadbec8ab0eb.jsonl`).

## Reviewer findings, round 2

Reviewer: T319, commit `fbb5d20e6333bbb6360575783bd85996a9fb0e57`, diff `main...fbb5d20e`. No Skill tool in this session, so code-review and security-review were done by hand. Probes ran on exported copies in the session scratchpad, `main` hook against branch hook.

**Verdict: FAIL** — P0: 0, P1: 1, P2: 0, P3: 2. The round 1 P1 is closed. One other shape asked on `main` and is now silent, so AC 4 does not hold as written. No protected file loses its guard, and the fix is one line.

### P1-1: under `[admin]`, a call that asked on `main` is now silent (breaks AC 4)

```
mode            main  branch  Bash command
local  + admin  ask   silent  cd x && rm "infra/..\.claude"
online + admin  ask   silent  cd x && rm "infra/..\.claude"
local  + admin  ask   silent  cd x && touch "infra/q\..\..\.claude"
local  + admin  ask   silent  cd x && rm -r "secrets/..\.claude"
local, online (no tag): ask on both
```

Cause: `sensitive_hits` upgrades a hit to `.claude/state/**` only `if not pattern and changes_dir`. On `main`, the `\` to `/` reading is `.claude`, which matches no pattern, so the upgrade applies and `[admin]` asks. The new literal reading matches `infra/**` or `**/secrets/**`, so `pattern` is set, the upgrade is skipped, and `[admin]` logs the call and does not ask. So the new docstring line "A second reading only adds forms, so it only adds asks" is false. `[ticket]` takes the same code path (read, not probed). The probe stubbed `admin_in_force` to return `"admin"`; it used no real transcript.

Security severity: Low. By shell quoting rules the quoted word names a file inside the sensitive folder, not `.claude`, and `[admin]` approves and logs such a file. An unquoted `\.claude`, which the shell does read as `.claude`, gets its own dequoted token, which this skip does not touch (read from code). It is P1 only because AC 4 is absolute.

Fix, one line: `if pattern not in PROTECTED_PATTERNS and changes_dir and any(`. In a throwaway copy all rows above asked again, the random differential below lost no ask, and `test_t319_predicted_backslash.py`, `test_t314_backslash_key.py` and `test_t37*.py` gave `141 passed, 242 subtests passed`. Add a test for one row. The other way out is for the Supervisor to record this shape as an accepted exception to AC 4; the reviewer does not recommend it.

### P3

- P3-1: the new recorded limitation says "quotes a backslash inside a longer word". It does not name the unquoted shape `echo z > i\nfra/\\main.tf` (round 1, P2-1, fourth row), which is still silent on both hooks.
- P3-2: no test covers the form half of `is_predicted` (a link target that holds a `\`). With `[path] + [form for _, form in forms]` cut to `[path]` in a throwaway copy, the `test_t31*.py` files that name the hook gave `92 passed`; the 2 failures there need `site/` and git, which that copy lacks.

### Round 1 P1: closed

`is_predicted` now returns True only when neither the path nor a form holds a `\`. In that case the forms equal the forms on `main`, so the branch exempts nothing that `main` did not. All the round 1 rows ask, relative and absolute, also with `infra/x\y` as a real symlink. 177 named shapes (Write, Edit, 19 Bash verbs and redirects): the only silent ones on the branch were the predicted file and `inf'ra/x\y/../main'.tf`, both silent on `main` too (the second is in the recorded limitation).

### Other calls that asked on `main`

Random differential, seed 319: 19928 runs over local, online and `[admin]` modes, 5200 asks on `main`, 0 of them silent on the branch. It did not generate P1-1; a directed probe found that. `matching_pattern` returns a hit whenever the old one did, and moves only to a stricter one. `file_key` is unchanged. 12 everyday `grep`, `sed`, `find`, `printf` and `python3 -c` commands gave the same answer on both hooks.

### Security review

No other finding. The diff adds no subprocess, write or new input source. An exception in the added reading still ends in `ask`. The extra work applies only to paths that hold a `\`.

### Changes to existing tests: justified

Only `test_t314_backslash_key.py` changes. Two assertions go from silent to ask (AC 1); the predicted file stays asserted silent, the secret stays asserted ask, and the no-approval-file assertion stays. The test rename and both docstrings follow, and the round 1 stale docstring is fixed. The guide's pin-test row declares the change. The guide diff adds AC 6 and one Questions Log line, and weakens no criterion.

### Checks run

- Verification command at the commit: `21 passed, 40 subtests passed`.
- Same two files against the `main` hook: `15 failed, 18 passed, 28 subtests passed`.
- 22 test files that match `sensitive.path`, in two runs: `2 failed, 1374 passed, 238 subtests passed` (15 files) and `77 passed, 176 subtests passed` (7 files). `test_sc5_approval_file_is_gitignored_and_untracked` failed only because the export is not a git repo; it passed in the worktree (`1 passed`). The other failure is `tests/test_site_story.py::test_every_paragraph_item_cell_and_definition_of_the_old_page_is_on_docs` (not re-run on `main`; the diff touches no site file).

Sensitive-path calls the hook did not ask about under `[admin]`: one Bash probe call of this round, whose command text names `infra/` paths (log `sensitive-admin-178aa641-43b1-4ee6-a5a8-dadbec8ab0eb.jsonl`).

## Reviewer findings, round 3

Reviewer: T319, commit `074ff6838812ce61e4200ac2ee7c14f96f17409e`, diff `main...074ff683`. This session has no Skill tool, so code-review and security-review were done by hand. Probes ran on exported copies in the session scratchpad, `main` hook against branch hook, with the board mode, the active task and the `[admin]` tag stubbed.

**Verdict: FAIL** — P0: 0, P1: 1, P2: 0, P3: 2. AC 4 does not hold: a folder command that asked on `main` is now not asked under `[admin]`, and is silent when the guide predicts the folder. The round 1 and round 2 P1 shapes are closed.

### P1-1: a folder walk stops at a new, weaker hit and hides a protected file (breaks AC 4)

`held_sensitive_path` returns the first file that matches any pattern. The literal reading makes more files match, for example `prod\x.yml` or `.env.\x`. `main` walked past such a file. The branch returns it with an ordinary pattern, so a protected file further down is never reached.

Tree: `cfg/prod\x.yml` and `cfg/sub/sensitive-paths.txt`. Command: `rm -rf cfg`.

```
mode                                 main                        branch
local + admin                        ask (sensitive-paths.txt)   not asked, logged (**/prod*.{yml,yaml,json,tf})
local, guide predicts `cfg`, no tag  ask                         silent
```

The same loss with `.claude/.env.\x` or `.claude/prod\x.yml` beside `.claude/state/sensitive-approvals.json`: `rm -rf .claude`, `find .claude -delete`, `mv .claude old` and `git checkout .claude` go from `ask` to not asked in local + admin and online + admin. Local and online with no tag and no folder prediction ask on both. When the two files share one folder, the result depends on the directory listing order; the `cfg/sub/` tree does not.

Control: without the `\` file, `rm -rf cfg` asks on both. `[ticket]` uses the same path (read, not probed).

Security severity: Low. It needs a file on disk whose name holds a `\` and matches a pattern only literally. `main` already has the same first-hit gap for an ordinary file (`cfg/prod.yml` hides the list copy on `main` too), so an agent gains no new power. It is P1 because this diff widens that gap and AC 4 is absolute. The header line "A call that touches the guard's controls ... still asks" meets the same gap. The edge case "A folder walk that meets a file name with a `\`" is in the guide's checklist, and no test covers it.

Suggested fix, tried in a throwaway copy: in `held_sensitive_path`, keep an ordinary hit whose path holds a `\` as `later`, walk on, and end with `return later`.

```python
if pattern and ("\\" not in path or pattern in PROTECTED_PATTERNS):
    return (path, pattern)
if pattern:
    later = later or (path, pattern)
```

With it, every row above asks again, and the random comparison below loses no ask. Returning the protected hit for every file would also close the old `main` gap; that is wider than this task (T382 candidate). Add a test for the `cfg` tree under `[admin]`. The other way out is for the Supervisor to record this shape as an accepted exception to AC 4; the reviewer does not recommend it.

### P3

- P3-1: one new recorded limitation is too broad. "A `> $'…'` or `>> $"…"` redirect target is not read at all, `.env` included" is true behind `echo` and `printf` only (silent on both hooks). `ls > $'.env'`, `true > $'.env'`, `cat a >> $".env"` and `echo z &> $'.env'` ask on both hooks. The error is on the safe side. Say "behind a data command such as `echo` or `printf`".
- P3-2 (shared with `main`, not recorded): with the guide, `touch infra/main.tf:evil`, `touch infra/main.tf=evil` and `touch 'infra/main.tf;evil'` are silent on both hooks, because the token splits and the first piece is the predicted file. The shell writes a different file. No backslash is involved. Add it to T382 or to the limitation list.

### Recorded limitations: the other three are true

- A Bash command with a `\` and the predicted file asks: `printf 'a\n' > …`, a line continuation, and a `\` in a heredoc body (all silent on `main`).
- `link/../name`: the real target is not checked. It is silent where the lexical reading is not sensitive or is predicted; a sensitive lexical reading with no guide still asks.
- `inf'ra/(main)'.tf` and `inf"ra/'main'".tf` are silent with the guide on both hooks, and ask without it.

### Other calls that asked on `main`

Random comparison, seeds 319 and 3, over local, local with guide, online and `[admin]` modes. Trees with no `\` file name: 10000 runs, 4110 asks on `main`, 0 lost. Trees with `\` file names: 10000 runs, 4137 asks on `main`, 13 lost, all of them folder commands (P1-1). With the suggested fix: 0 lost in all four sets.

`matching_pattern` returns a hit whenever the old one did and moves only to a stricter one. The `sensitive_hits` upgrade now applies to more hits, never fewer. `is_predicted` exempts nothing that `main` did not. `post_tool_sensitive_approval.py` calls none of the changed functions, and `file_key` is unchanged.

### Security review

No finding beyond P1-1. The diff adds no subprocess, write or new input source. An exception in the added reading still ends in `ask`. An empty or missing guide gives no exemption, as before.

### Changes to existing tests: justified

Only `test_t314_backslash_key.py` changes. Its two backslash assertions go from silent to ask (AC 1) because they pinned the bug, which the guide's pin-test row declares. The predicted file stays asserted silent, the secret stays asserted ask, and the no-approval-file assertion stays. The test rename and both docstrings follow. The guide diff adds AC 6 and AC 7, widens AC 5, adds two Questions Log lines, and removes no criterion.

### Checks run

- Verification command at the commit: `26 passed, 47 subtests passed`.
- Same two files against the `main` hook: `21 failed, 22 passed, 30 subtests passed`, so the tests are red before the fix.
- The 22 test files that match `sensitive.path`, at the commit: `1 failed, 1457 passed, 421 subtests passed`. The failure, `tests/test_site_story.py::test_every_paragraph_item_cell_and_definition_of_the_old_page_is_on_docs`, also fails in the `main` checkout (`1 failed`).
- Suggested fix, `test_t314*`, `test_t319*`, `test_t363*` and `test_t37*` on the throwaway copy: `3 failed, 220 passed, 349 subtests passed`. The copy holds only the hooks and the pattern list, with no site, settings or git; the same three tests pass in the worktree at the commit (`3 passed`).

No call of this round returned a `[admin]` hook note to the reviewer; the `[admin]` log was not read. The temporary directories were deleted.

## Reviewer findings, round 4

Reviewer: T319, commit `690a586b4e676d20a56d414e996de511936d5b9e`, diff `main...690a586b`. This session has no Skill tool, so code-review and security-review were done by hand. Probes ran on exported copies in the session scratchpad, `main` hook against branch hook, with the board mode, the active task and the `[admin]` / `[ticket]` tag stubbed.

**Verdict: PASS** — P0: 0, P1: 0, P2: 1 (shared with `main`), P3: 2. AC 1-7 hold for the shapes they name. No call was found that `main` asked about and the branch asks about less.

### AC 4 (nothing that asked on `main` is silent or not asked)

It holds by construction (read from code):

- `path_forms`, `matching_pattern`, the `cd` state rule and the folder walk are as on `main`.
- The literal reading runs after them. `stricter` keeps a hit and moves it only to a protected or guard-control pattern; a tie keeps the first.
- `is_predicted` is the `main` test plus a refusal, so it exempts less.
- The added literal forms only make `admin_must_ask` ask more (`any` over more control parts, `all` over more state forms). A protected pattern gets no approval key.
- An error in the added code still ends in `ask`.

Random comparison, seeds 4 and 77, local and online, no tag, `[admin]` and `[ticket]`, four guides (none, a file, folders, mixed), trees with `\` names and links: 24000 runs, 6332 asks and 2687 logged-not-asked results on `main`, 0 lost, 113 stricter. Approval files were not generated (read from code only).

### P2-1: a link to a guard control passes at random (also on `main`)

`matching_pattern` returns the verdict of the first form in set order, and the forms are the path as written and its link target. Tree: `infra/plain` and a predicted `infra/main.tf`, both links to `.claude/sensitive-paths.txt`. Results over 16 values of `PYTHONHASHSEED`:

```
call                                      main                  branch
Write infra/plain, [admin]                ask 9, not asked 7    same
Write infra/main.tf, guide, no tag        ask 7, silent 9       same
Write infra/q\z (such a link), [admin]    not asked 16          ask 7, not asked 9
```

So the header line "A call that touches the guard's controls ... still asks" is not true through such a link, and no recorded limitation says so. The third row is the AC 6 case for a literal name that is a link: the ask is not certain, but it is stricter than `main`. This diff does not make the gap worse (round 1 noted that `1769902` removed the set-order dependence; the restructure restored `main`'s function). Probed with Write only. Register it in T382 or a new row: take the strictest verdict over all forms.

### P3

- P3-1 (shared with `main`, not recorded): a folder whose name holds a `\`. (a) `rm -r 'g/c\d'`, where that folder holds a sensitive file, is silent on both hooks with no guide: `shell_word` drops the quoted `\` and the walk starts at `g/cd`. (b) With a guide that predicts the folder `g/c/d`, `rm -rf g/c*` is silent on both hooks although `g/c\d` holds `prod.yml`; it asks with no guide. The folder hit's forms come from `path_forms`, so `is_predicted` cannot see that `\`, and its comment ("or in a form (its folder or its link target)") claims more than it does for a folder hit. The command holds no `\`, so AC 7 does not cover it. Add both to T382.
- P3-2: no test pins the literal forms in a hit. With `forms + literal` cut to `forms` in a throwaway copy, the two verification files still give `29 passed, 47 subtests passed`. Those forms make `[admin]` ask for `cat '.claude/state/pending/a\..\..\..\..\x'` (silent on `main`, ask on the branch). The `literal_forms` docstring ("`path_forms` stays the one reading every other rule judges") is also inexact, because `admin_must_ask` reads them.

### Recorded limitations: all four T319 entries are true

- A Bash command with a `\` and the predicted file asks (`printf 'a\n' > …`, a line continuation, a heredoc body, a comment); under `[admin]` it is logged and not asked, by the `[admin]` rule.
- `echo` and `printf` with `>` or `>>` to `$'.env'` or `$".env"` are silent on both hooks. `link/../main.tf` is silent on both with the guide and asks without it.
- `inf'ra/(main)'.tf`, `inf"ra/'main'".tf`, `infra/main.tf:evil`, `infra/main.tf=evil` and the quoted `infra/main.tf evil` are silent with the guide on both hooks, and all of them ask without it.
- A folder walk does not read a file name literally (`rm -rf cfg` over `cfg/prod\x.yml` is silent on both). The folder shapes in P3-1 are a further gap.

### Security review

No finding beyond P2-1 and P3-1. The diff adds no subprocess, write or new input source. The exemption is narrower than on `main`. All earlier P1 shapes that I re-ran (AC rows, with and without `[admin]`) ask or are logged.

### Changes to existing tests: justified

Only `test_t314_backslash_key.py` changes. Its two backslash assertions go from silent to ask (AC 1) because they pinned the bug; the guide's pin-test row declares this. The predicted file stays asserted silent, the secret stays asserted ask, and the no-approval-file assertion stays. The test rename and both docstrings follow. The guide diff adds AC 6 and AC 7, widens AC 5, adds two Questions Log lines and removes no criterion.

### Checks run

- Verification command at the commit: `29 passed, 47 subtests passed`.
- Same two files against the `main` hook: `21 failed, 25 passed, 30 subtests passed`, so the tests are red before the fix.
- The 22 test files that match `sensitive.path`, at the commit: `1 failed, 1460 passed, 421 subtests passed`. The failure is `tests/test_site_story.py::test_every_paragraph_item_cell_and_definition_of_the_old_page_is_on_docs` (not re-run on `main` by this round; round 3 saw it fail there).
- Mutations on a throwaway copy: command text dropped from `written`, `5 failed`; forms dropped from the `\` check, `1 failed`; `stricter` replaced by `or`, `1 failed`; literal forms dropped from the hit, none failed (P3-2).

The git pre-hook (`pre_bash`) blocked one probe command of this round because its script text named git verbs; nothing ran, and the scripts were then written as files in the scratchpad. No call of this round returned an `[admin]` hook note to the reviewer; the `[admin]` log was not read. The temporary directories were deleted.

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `.claude/hooks/tests/test_t319_predicted_backslash.py` (new, AC 1, 2, 3, 5, 6; AC 6 red before its fix: `FAILED (failures=1)`, the ask named `infra/**`); red before the fix at 2026-11-27T08:38:14Z: `13 failed, 3 passed, 6 subtests passed in 1.66s`; P1-1 red before its fix: 12 sub-cases of `test_ac4_a_backslash_folder_removed_by_dotdot_asks` silent (that run also had 2 failures from a full temp-disk quota); round 2 P1 red before its fix: `Ran 24 tests`, `FAILED (failures=1, errors=1)`; AC 7 red before its fix: `Ran 12 tests`, `FAILED (failures=5)`; folder-walk tests red before the restructure: `FAILED (failures=1, errors=1)`; glob test red before its fix: `FAILED (failures=1)` |
| Verification command run | ☑ pass | `python3 -m unittest test_t319_predicted_backslash test_t314_backslash_key` — `Ran 29 tests`, `OK` |
| Negative cases hold | ☑ pass | AC 4: the earlier backslash and sensitive-path tests pass; AC 5: predicted `infra/main.tf` silent. Red run above is the negative control |
| verify | ☑ pass | auto-run by hook, session 80524b53-7d50-414c-a48e-73436223e049, commit bb30992cc5deb96947db8e9c0218ad0dc9fb4329, log .claude/verify-runs/T319-bb30992cc5de.log — pass |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | `path_forms`, `is_predicted`, their callers (`held_sensitive_path`, `sensitive_hits`, `main`, `admin_must_ask`, `admin_state_write_ok`), the tests that name the hook |
| Full smoke suite still green (no regression) | ☑ pass | the 21 test files that name the hook: one failure, the same on `main` |
| **Companion score (easy-verifier)** | ☑ N/A | not run |
| **UI: Visual regression (diff or verdict pasted)** | ☑ N/A | no UI: hook-only change |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ N/A | no UI: hook-only change |
| **UI: Responsiveness at target viewports** | ☑ N/A | no UI: hook-only change |

---

## Demonstration

**BEFORE** (`main` hook, 2026-11-27, 14-shape probe): `silent Bash echo z > infra\\main.tf`, `silent Write link.tf`, `silent Bash echo z > "infra/a\..\..\notes.txt"`

**AFTER** (branch hook, same probe): `ask    Bash echo z > infra\\main.tf`, `ask    Write link.tf`, `ask    Bash echo z > "infra/a\..\..\notes.txt"`
