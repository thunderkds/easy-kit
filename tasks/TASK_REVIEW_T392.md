# TASK_REVIEW — T392: `agent-ws run` keeps its own build folder under `GIT_DIR`, and says when old Python skips a `target-dir`

> Sibling of `tasks/TASK_GUIDE_T392.md`.

## Auto decisions

Mode: auto
1. agent-ws drops git's repository-location variables for every internal git call, and `main()` removes them for every command except `run`, so the command behind `run --` keeps them — DEBATED: filtered environment in `git()` plus removal in `main()` (Advocate 1: remove once in `main()` and restore them for the `run` child; Advocate 2: filtered environment in `git()` plus removal in `main()` for every command but `run`) ⚠ decided for you — please review
2. The list is the merge gate's seven variables plus `GIT_CEILING_DIRECTORIES`; the three history variables one adviser added without a test (`GIT_GRAFT_FILE`, `GIT_SHALLOW_FILE`, `GIT_REPLACE_REF_BASE`) are left out — RULE: `AGENTS.md` § Karpathy Engineering Principles
3. Before Python 3.11 `run` only says that it did not read the `target-dir`; no fallback TOML parser is added — RULE: `AGENTS.md` § Karpathy Engineering Principles
4. `scripts/cleanup_task.py` run on its own still reads those variables; it is out of this task — RULE: `tasks/TASK_GUIDE_T392.md` § Files Must NOT Touch
5. Review round 1 passed with two P2 findings on the advisory message (a quoted `target-dir` key gives no line; `--target-dir=` inside a string gives a false line) and two P3; none is applied, so the reviewed commit stands. The two P2 gaps stay as known limits of AC 4 and AC 5 — RULE: `skills/code-review/SKILL.md` § Phase 4 — Apply Safe Fixes
6. Auto verify failed at `f527551b` (decision 5 was wrong to leave a gap in AC 4: a quoted `target-dir` key got no line on Python 3.10). Fix round 1: the key search skips comments only outside strings and accepts a quoted key; one contrived false line stays (`[env]` with a key named `target-dir`) — RULE: `AGENTS.md` § Karpathy Engineering Principles
7. Review round 2 passed at `d06bfcd8` with four P3 findings (contrived spellings of the key still give no line or a false line; one very long line is slow to search; four variables and `rm` have no test of their own); none is applied — RULE: `skills/code-review/SKILL.md` § Phase 4 — Apply Safe Fixes
Checks: tests, the four agent-ws test files — `253 passed, 2 skipped` after fix round 1 (new cases red before it: `5 failed, 4 passed`); real run: the new tests run the script in throwaway repositories; reviews `Reviewer: T392` round 1 PASS at `ee58b0e7` (code and security; P0 0, P1 0, P2 2, P3 2, no security finding), `code-review` Phase 4: nothing to apply, `security-review` of the diff: no finding (auto-checked, not /verify)
Memory: `memory/learnings.md` — "T392: `git -C` does not override `GIT_DIR`" (written on main)
Not done: merge (admin: after the auto verify pass); auto verify: ☑ pass (session 29ec50cc-b4f3-4f98-a130-feef47313c0c, commit d06bfcd805e00ffc85f86d6aee1ba1f5579fed76, log .claude/verify-runs/T392-d06bfcd805e0.log); follow-up: the same variables in `scripts/cleanup_task.py` (a foreign `GIT_DIR` can make it say "already clean" for a task it did not clean; traced by the advisers, not run)
Closed: row moved to Done 2026-11-29 — auto verify pass (session 29ec50cc-b4f3-4f98-a130-feef47313c0c, commit d06bfcd805e00ffc85f86d6aee1ba1f5579fed76); Gates 5 and 6 checked

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `.claude/hooks/tests/test_agent_ws_t392.py`; red before the change: `7 failed, 4 passed`; the two cases added after the Debate (ceiling variable, `gc`) were written with the fix |
| Verification command run | ☑ pass | the guide's four files: `244 passed, 2 skipped in 147.90s` |
| Negative cases hold | ☑ pass | the red run above is the unchanged script; the cases with no `target-dir` stay silent |
| verify | ☑ pass | auto-run by hook, session 29ec50cc-b4f3-4f98-a130-feef47313c0c, commit d06bfcd805e00ffc85f86d6aee1ba1f5579fed76, log .claude/verify-runs/T392-d06bfcd805e0.log — pass |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | `scripts/agent_ws.py`, `docs/agent-ws.md`, the new test file; callers of `agent_ws.git`, `Repo` and `main`, and `cleanup_task` which imports `Repo` |
| Full smoke suite still green (no regression) | ☑ pass | all four agent-ws test files pass; the whole suite was not run (it fails about 100 tests on `main`, T385) |
| **Companion score (easy-verifier)** | ☑ N/A | optional tool, not run |
| **UI: Visual regression (diff or verdict pasted)** | ☑ N/A | no UI in this task |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ N/A | no UI in this task |
| **UI: Responsiveness at target viewports** | ☑ N/A | no UI in this task |

---

## Demonstration

**BEFORE**: 2026-11-29, `python3 -m pytest .claude/hooks/tests/test_agent_ws_t392.py -q` against the unchanged script: `7 failed, 4 passed in 7.44s` (a foreign `GIT_DIR` gave the caller's `CARGO_TARGET_DIR`; without `tomllib` no line was printed).

**AFTER**: the same file with the change, run together with the three older agent-ws files: `244 passed, 2 skipped`.

**DELTA**: a `run` from a task worktree builds into that worktree's own folder whatever git variables the shell exports, and a user on old Python is told why the project's folder is not used.

**WITNESS**: the Supervisor (session 422dfebf, 2026-11-29); test runs in `memory/event-trace/T392.jsonl`; independent check by the `Reviewer: T392` spawn and the auto verify run.

## Review round 1

Reviewer: T392. Commit `ee58b0e74c28b4508c7be7a013debdb6bb663088`, diff `main...ee58b0e7`.

**Verdict: pass** — no P0 or P1; two P2 and two P3, all about the advisory message or tests.

Scope: `scripts/agent_ws.py`, `docs/agent-ws.md`, `.claude/hooks/tests/test_agent_ws_t392.py`; caller `scripts/cleanup_task.py` (`remove_leased`). One reviewer ran all personas (correctness, testing, maintainability, standards, security, adversarial, over-engineering). Entry point `def lease_for_cwd`: found. Lane check: `lane: C1, 4 files, 274 lines, EXCEEDS (lines 274 > 250); unpredicted: tasks/TASK_GUIDE_T392.md`.

### Acceptance Criteria (own probes, throwaway repositories)

| AC | Result | Observed |
|----|--------|----------|
| 1 | pass | All eight listed variables set to a second repository, plus `CARGO_TARGET_DIR`: the command got `<wt>/rust/target`. The `main` script in the same probe gave the caller's shared folder. |
| 2 | pass | The command behind `run --` received all eight variables with the caller's values. |
| 3 | pass | No variables: same value from the old and new script; in the main checkout the caller's `CARGO_TARGET_DIR` passes through in both. |
| 4 | pass, with gap (P2-1) | `tomllib` blocked (simulated on 3.14; no Python below 3.11 here): one line for `[build] target-dir`, inline table and dotted key; the worktree folder is used. Quoted key forms print nothing. |
| 5 | pass, with gap (P2-2) | Silent for empty file, comment, trailing comment, undecodable bytes, unreadable file. Two configs with no `target-dir` key do print. |

Verification command, run by me: `244 passed, 2 skipped in 141.26s`.

### P0
None.

### P1
None.

### P2
| File | Line | Finding | Confidence | Action |
|------|------|---------|------------|--------|
| `scripts/agent_ws.py` (`unread_target`) | 151 | Valid TOML that names `target-dir` is skipped with no line: `"target-dir" = "o"`, `'target-dir'='o'`, and `build = { rustflags=["#"], target-dir = "o" }` (the `#` inside a string stops the match). | 100 | Allow an optional quote around the key (`target-dir["']?\s*=`); accept or record the `#`-in-string case. Add a test row. |
| `scripts/agent_ws.py` (`unread_target`) | 151 | False line when no `target-dir` key exists: `[alias] b = "build --target-dir=o"` and `my-target-dir = "o"` both print "target-dir in ... not read". | 100 | Require no word character or `-` before the key and no `--` flag form (for example `(?<![\w-])`; this also covers both cases). Add a test row. |

### P3
| File | Line | Finding | Confidence | Action |
|------|------|---------|------------|--------|
| `scripts/agent_ws.py` (`build_env`) | 909 | A worktree with a tmpfs folder never reaches `configured_target`, so old Python prints no line there. This matches 3.11 and the docs (`run` wins over the config); AC 4 is worded wider. By reading the code, not probed. | 75 | None needed; narrow the AC wording if it matters. |
| `.claude/hooks/tests/test_agent_ws_t392.py` | 30 | `GIT_INDEX_FILE`, `GIT_OBJECT_DIRECTORY`, `GIT_ALTERNATE_OBJECT_DIRECTORIES`, `GIT_NAMESPACE` and `rm` have no test of their own. My probe ran `rm` with all eight set: it removed the right worktree and branch. | 100 | Optional. |

### Security review
No confirmed finding and no `needs_validation` lead. The change reduces what an inherited variable can steer in `new`, `rm`, `gc` and the lease lookup; `run` passes the caller's variables to the caller's own command, which crosses no boundary. `unread_target` reads files only between the call's folder and the worktree root, executes nothing, and prints only the config path. `cleanup_task.py` imports `Repo`, so its lease lookup is now filtered while its own git calls are not; with a foreign `GIT_DIR` (unrelated repository, and a clone) the old and new code gave the same output (`already clean`) and removed nothing. That misleading message already exists on `main` and is the follow-up recorded under "Not done".

### Needs validation
None.

No fix was applied and nothing was committed.

## Review round 2

Reviewer: T392. Commit `d06bfcd805e00ffc85f86d6aee1ba1f5579fed76`, diff `main...d06bfcd8`.

**Verdict: pass** — P0 0, P1 0, P2 0, P3 4; no security finding. All realistic cases of AC 1 to AC 5 hold; contrived TOML forms still miss AC 4 and AC 5 (first two P3 rows).

Scope: `scripts/agent_ws.py`, `docs/agent-ws.md`, `.claude/hooks/tests/test_agent_ws_t392.py`; caller `scripts/cleanup_task.py`. One reviewer ran all personas. Entry point `def lease_for_cwd`: found (line 540). Lane check: `lane: C1, 4 files, 314 lines, EXCEEDS (lines 314 > 250); unpredicted: tasks/TASK_GUIDE_T392.md`.

### Acceptance Criteria (own probes, throwaway repositories, real Python 3.10 and 3.11)

| AC | Result | Observed |
|----|--------|----------|
| 1 | pass | Each of the eight variables alone, all eight, and a missing or empty `GIT_DIR`, with `CARGO_TARGET_DIR` set: head gave `<wt>/rust/target` on 3.14 and 3.10. `main` leaked the shared folder for `GIT_DIR`, `GIT_COMMON_DIR`, `GIT_CEILING_DIRECTORIES` and all eight. |
| 2 | pass | In every case above the command received the variables with the caller's values. |
| 3 | pass | No variables: `main` and head gave the same folder; the main checkout passes the caller's `CARGO_TARGET_DIR` through in both. |
| 4 | pass, two contrived misses | One line on 3.10 for bare, double- and single-quoted, dotted, spaced-dotted, inline, `#` in an earlier string, escaped quote, CRLF, tabs, multiline value; also with the slot queue, `GIT_DIR` and a symlinked folder. Two configs naming it give one line. The worktree's folder was used every time. |
| 5 | pass, contrived false lines | Silent for empty file, no key, comments, `--target-dir=` in a string, `my-target-dir`, `my_target_dir`, `target-dir-x`, unreadable file, folder or FIFO as config, config above the worktree root, call from the root with only a crate config, `config` shadowing `config.toml`. |

`new`, `gc --dry-run`, `rm`, `hook-create` and `hook-remove` with all eight variables acted on the calling repository; the other repository gained no branch. Verification command: `253 passed, 2 skipped in 105.93s`. New test file against the `f527551b` script: `5 failed, 17 passed`; against the `main` script: `14 failed, 8 passed`. The test files were not run under 3.10 (no pytest available offline); the 3.10 results come from direct script probes.

### P0
None.

### P1
None.

### P2
None. Both round 1 P2 findings are fixed for the shapes they named.

### P3
| File | Line | Finding | Confidence | Action |
|------|------|---------|------------|--------|
| `scripts/agent_ws.py` | `TARGET_DIR_KEY` | Two valid TOML forms that set `build.target-dir` give no line on 3.10, while 3.11 uses the folder: a key written with an escape (`"target-dir"`), and an inline table with a multiline string holding `#` before the key (`rustc-wrapper = """<newline># """, target-dir = "out"`). | 100 | None needed; record as a known limit of the text search. |
| `scripts/agent_ws.py` | `TARGET_DIR_KEY` | False line with no `build.target-dir`: `[alias] b = "build --config build.target-dir=o"`, a string or multiline string containing `target-dir = x`, and an `[env]` key `target-dir`. Auto decision 6 says "one contrived false line stays"; there are more shapes. Message only; the folder is unaffected. | 100 | Correct the wording of decision 6; no code change needed. |
| `scripts/agent_ws.py` | `TOML_STRING_OR_COMMENT` | The search slows sharply on one long line of unterminated escaped quotes: a 40 kB config of that shape took 18.8 s on 3.10 (an ordinary 4.9 MB config took 1.6 s). Only before 3.11; needs a broken or very odd config in the project's own tree. | 100 | Optional: skip the search above a size limit. |
| `.claude/hooks/tests/test_agent_ws_t392.py` | 30 | Round 1 test gap stays: four of the eight variables and `rm` have no test of their own (covered by the probes above). | 100 | Optional. |

### Security review
No confirmed finding and no `needs_validation` lead. The fix round adds two regexes over config files that lie between the call's folder and the worktree root; nothing from them is executed, and only the file path is printed. The slow-search case above is a hardening note: whoever writes that config already controls the build that runs from it, so no boundary is crossed. The `GIT_*` filtering is unchanged since round 1.

### Needs validation
None.

### Note for the Supervisor
During this review the file already held an uncommitted edit, not made by this reviewer: `verify` ☑ pass for `d06bfcd8` and a "Closed: row moved to Done" line, both present before this round's verdict was written. This reviewer only appended this section.

No fix was applied and nothing was committed.
