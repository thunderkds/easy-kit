# TASK_REVIEW — T384: agent-ws keeps a crate's own target-dir inside the worktree, and `new` survives a `.cargo` file

> Sibling of `tasks/TASK_GUIDE_T384.md`.

---

## Auto decisions

Mode: auto
1. Took T384 under the session loop: it is in Todo, T379 is Done, and the peer session that also claimed it handed it over in a message — RULE: `docs/claude-md/tracks.md` § Session tags
2. Track extended, the Supervisor writes the code in the task's worktree — RULE: `docs/claude-md/tracks.md` § Track rule
3. `run` uses a project's own `target-dir` only inside the worktree and with no tracked file, and only when there is no tmpfs folder — DEBATED: honour it inside the worktree (Advocate 1: honour it inside the worktree and refuse a folder with a tracked file; Advocate 2: honour it inside the worktree and refuse an empty value or a folder that holds a crate) ⚠ decided for you — please review
4. After review round 1: the folder must also be in no submodule or other git repository, and be absent or made by cargo — DEBATED: absent or cargo-tagged, plus the repository check (Advocate 1: absent or cargo-tagged, with a same-repo and gitlink check; Advocate 2: absent or cargo-tagged, no scan below the folder, an upward `.git` check optional) ⚠ decided for you — please review
5. Review round 1 findings 3 to 7 are fixed in the same round; each fix has one shape — RULE: `skills/code-review/SKILL.md` § Phase 4 — Apply Safe Fixes
Checks: in progress; `.claude/hooks/tests/test_agent_ws_t384.py` 2 tests failed before the `.cargo` guard and pass after it (auto-checked, not /verify)
Memory: not run yet — the task is in progress; the diff-driven pass runs before the run ends
Not done: merge (admin: after the auto verify pass); auto verify: not started

---

## Review round 1

Reviewer: qa-expert, fresh context, commit `1b4c5f7b6e54674060caf70dad3d6f98069447a9`, diff `main...1b4c5f7b`. The `Skill` tool was not available to this reviewer, so neither `code-review` nor `security-review` ran as a skill: the reviewer read `skills/code-review/SKILL.md` and `references/security-reviewer.md` and did both searches by hand on this diff, in one context (no separate persona or verifier spawns). No code, doc or test was changed in the worktree. Probes ran on a scratch clone and throwaway repos (Python 3.14.4, git 2.53.0, cargo 1.99.1).

Scope: `scripts/agent_ws.py` (`setup_build_dir`, `configured_target`, `build_env`; callers `cmd_new`, `cmd_run`), `docs/agent-ws.md`, `test_agent_ws_t384.py`, with the T345 and T379 tests. `lane: C2, 4 files, 334 lines, FITS; unpredicted: tasks/TASK_GUIDE_T384.md`. Entry point `def disk_target` exists. Startup-reads check N/A (the Supervisor wrote the code). The full smoke suite was not run.

Verification Command on the scratch clone: `191 passed, 2 skipped in 45.46s` (both skips: `tmp_path is tmpfs on this machine`). New tests against the `main` script: `8 failed, 16 passed`.

### P0

1. **`run` accepts a folder inside a submodule that holds tracked files, and `cargo clean` then deletes them (AC 7, FR-001).** `scripts/agent_ws.py` `configured_target`, the `ls-files` check. Confidence 100. The superproject's `git ls-files -z -- ':(literal)vendor/src'` returns rc 0 and empty output for a path inside a submodule. Reproduced: committed submodule `vendor` that tracks `src/x.rs`, `rust/.cargo/config.toml` with `target-dir = "../vendor/src"`, `new`, `git submodule update --init`, then from `rust/`: `run` gives `<wt>/vendor/src`; `run -- cargo clean` prints `Removed 2 files, 381B total`; submodule status is ` D src/x.rs`. The `main` script on the same layout: `Removed 0 files`, `x.rs` still exists, so this diff introduces the loss. A nested independent git repo (`target-dir = "../vendor"`) is deleted too, `.git` included. Action: refuse a target that is in, or under, another git repo (check each folder from the target up to the worktree root for a `.git` entry, and look below the target), or use the rule in finding 2, which covers both. Add a submodule regression test.

### P2

2. **Untracked and ignored user files in the named folder are now deleted by `run -- cargo clean`.** Confidence 100. Reproduced for an uncommitted `notes/draft.txt` (`target-dir = "../notes"`), an ignored `local/.env`, and an untracked new crate `newcrate/src/lib.rs`: all gone after `clean`. `main` forced `<crate>/target`, so they survived. This is inside AC 7's "tracked" wording and the logged Debate (the other Advocate's crate refusal was not taken); plain `cargo` would do the same with that config. The Supervisor decides. Smallest safer rule: use the folder only when it does not exist, is empty, or holds cargo's `CACHEDIR.TAG`, in addition to the tracked check. The doc does not warn about this.
3. **A config that cannot be parsed can crash `run` (AC 4).** Confidence 100. A `config.toml` with `x=` and 3000 nested arrays ends in `RecursionError: maximum recursion depth exceeded`, rc 1, traceback. `except (OSError, TypeError, ValueError)` does not catch it. Contrived input. Action: add `RecursionError`.
4. **The tracked check trusts the caller's git environment (AC 7).** Confidence 100 for the behaviour. With `GIT_LITERAL_PATHSPECS=1`, or `GIT_INDEX_FILE` naming a missing file, `target-dir = "src"` is accepted (`<wt>/rust/src`). With the first, `:(literal)` is read as part of the path. Action: run that `ls-files` without the `GIT_*` variables, or use `git --literal-pathspecs` with a plain path and drop the index override.

### P3

5. `build = "x"` or `build = []` in the nearer config does not stop the search: the farther config's `target-dir` is used (`<wt>/far`), against AC 4 "changes nothing". Cargo itself rejects such a config. Confidence 100.
6. The module docstring (`scripts/agent_ws.py`, "With no fit tmpfs, the worktree keeps an on-disk `target/`") and the `disk_target` text do not mention the new case. Confidence 75.
7. Test gaps. These mutations leave all 24 tests green: remove the outside-root check; allow the root itself; ignore the `ls-files` return code (these three overlap with each other as guards); drop `:(literal)`; walk above the worktree root. No test for a submodule or for `tomllib` absent; on Python before 3.11 the positive tests have no skip and would fail. Mutations that did turn a test red: no `.cargo`-file guard (2), no tracked check (4), name order (1), no-key stop (1), rejected fall-through (1), no realpath (1), no except (2).

### Security review (by hand)

No confirmed vulnerability. A repo author controls `target-dir`, but a repo that is built with cargo already runs its own code (`build.rs`), so no new trust boundary is crossed. No shell or option injection: `ls-files` gets a list argument after `--`. Outside paths, `..`, the root, and symlinks that lead out or to tracked `src` were refused. Hardening notes only: findings 3 and 4.

### Checked and held

AC 5 (`new` rc 0, no tmpfs folder, `rm` works), AC 2 and AC 3 on the cases tried, legacy `config` name order, NUL, over-long, non-string and non-UTF-8 values, unreadable config, a target naming a regular file or the `.git` file (cargo refuses to clean it), `rm` after a build into an ignored own folder.

**Verdict: FAIL**

---

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☐ pass / ☐ fail | [test file path(s) — required before Done] |
| Verification command run | ☐ pass / ☐ fail | [paste actual output] |
| Negative cases hold | ☐ pass / ☐ fail | [paste the red run against the prior content, or the mutation diff (`git diff --stat`, non-empty) before each verdict] |
| verify | ☐ pass / ☐ fail / ☐ N/A | [leave it: the auto verify hook writes this row, with its run record. If you ran /verify yourself, tick pass and make the whole Notes cell "/verify by the user, session <id>, commit <sha>" (the full 40-character commit). The merge gate counts no other row, even with the word "pass" in it] |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☐ pass / ☐ fail | [what was reviewed vs. skipped, and why] |
| Full smoke suite still green (no regression) | ☐ pass / ☐ fail | |
| **Companion score (easy-verifier)** | ☐ N/A | no companion tool was run |
| **UI: Visual regression (diff or verdict pasted)** | ☐ N/A | no UI: a Python script and a Markdown doc |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☐ N/A | no UI: a Python script and a Markdown doc |
| **UI: Responsiveness at target viewports** | ☐ N/A | no UI: a Python script and a Markdown doc |

---

## Demonstration

> Anchors what this task delivered to an observable before/after pair.

**BEFORE**: 2026-11-28T15:43:07+07:00, `python3 -m pytest .claude/hooks/tests/test_agent_ws_t384.py -q` on the unchanged script: `2 failed in 0.86s`, `FileExistsError: [Errno 17] File exists: '…/wt-f1/.cargo'`

**AFTER**: [pending]

**DELTA**: [pending]

**WITNESS**: [pending]
