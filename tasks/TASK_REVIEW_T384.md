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
6. Review round 2: the symlink-loop hole is closed by refusing any link left in the resolved path, and the fallback folder is no longer reported as refused; the `--target-dir <folder>/sub` case is left as it is (safe direction, reason printed) — RULE: `skills/code-review/SKILL.md` § Phase 4 — Apply Safe Fixes
7. Review round 3: the submodule name that is not UTF-8 is read byte for byte; the three overlapping guards the tests do not separate stay as they are (each backs up another) — RULE: `skills/code-review/SKILL.md` § Phase 4 — Apply Safe Fixes
8. Review round 4: git's file list is read as bytes, so no submodule name is rewritten — RULE: `skills/code-review/SKILL.md` § Phase 4 — Apply Safe Fixes
9. Resume the ticket after the step-limit stop — RULE: `tasks/TASK_REVIEW_T384.md` § Auto decisions
Resumed: 2026-11-28 — the user answered "resume T384"
10. 2026-11-29, session f4cf4efb took T384 over (the session that held it has ended; the parallel sessions agreed by message and a claim folder). The auto verify run for `62a832a0` left only its command line in the log, with no process and no result, so it is started again on this report-only commit — RULE: `docs/claude-md/tracks.md` § Auto verify (Stop hook)
Checks: tests — verification command at `0c7f3334`: `231 passed, 2 skipped in 27.03s` (reviewer round 6); full suite at `0c7f3334`: `103 failed, 8592 passed, 7 skipped`, no failing name that the T141 full run on the same base did not have; reviews — `Reviewer: T384` rounds 1-4 FAIL, round 5 PASS at `eed22e99`, round 6 PASS at `0c7f3334`; `code-review` Skill by the Supervisor on `main...5a541803`: no P0-P2, lane check exceeds C2 (warn only); security review by hand on the T384 diff: no HIGH or MEDIUM finding (the built-in skill read the wrong range); real run — `test_real_cargo_keeps_the_same_folder_across_builds_and_a_clean` runs real `new`, `cargo build` twice, `cargo clean` and a rebuild (auto-checked, not /verify)
Memory: `memory/learnings.md` — "T384: four ways a safety check on a build folder was wrong" (committed on main)
Not done: merge (admin: after the auto verify pass); auto verify: ☑ pass (session 361369de-0120-409e-8a10-2a5756eed050, commit 6d4299abf181516e79f48bdfcad38d06b741d762, log .claude/verify-runs/T384-6d4299abf181.log)

---
Closed: row moved to Done 2026-11-29 — auto verify pass (session 361369de-0120-409e-8a10-2a5756eed050, commit 6d4299abf181516e79f48bdfcad38d06b741d762); Gates 5 and 6 checked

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

## Review round 2

Reviewer: qa-expert, fresh context, commit `95cf28561b1edca6ae8973a53870b7446a34913b`, diff `main...95cf2856`. No `Skill` tool: `code-review` and the security review were done by hand from `skills/code-review/SKILL.md` and `references/security-reviewer.md`, in one context (no separate persona or verifier spawns). No code, doc or test was changed in the worktree. Probes ran on a scratch clone and throwaway repos (Python 3.14.4, 3.12.3, 3.11.11, 3.10.16; git 2.53.0; cargo 1.99.1).

Scope: `scripts/agent_ws.py` (`setup_build_dir`, `named_target`, `made_by_cargo`, `why_not_used`, `configured_target`, `build_env`; callers `cmd_new`, `cmd_run`), `docs/agent-ws.md`, `test_agent_ws_t384.py`, with the T345 and T379 tests. `lane: C2, 4 files, 555 lines, EXCEEDS (lines 555 > 500); unpredicted: tasks/TASK_GUIDE_T384.md` (warn-only; for the Supervisor). Entry point `def disk_target` exists. Startup-reads check N/A (the Supervisor wrote the code). Stale-reference grep for "wins over any" in `docs/` and `site/`: no hit. The full smoke suite was not run.

Verification Command on the scratch clone: Python 3.14 `218 passed, 2 skipped in 34.13s`; Python 3.12 `218 passed, 2 skipped in 42.94s`. `test_agent_ws_t384.py` against the `main` script: `17 failed, 34 passed`. Python 3.10 pytest was not available offline.

### Round 1 findings, checked on this commit

1. Submodule and nested repository (P0): fixed. `run -- cargo clean` lost no file; tests turn red without the checks.
2. Untracked and ignored user files (P2): fixed. Untracked, ignored `.env` and untracked crate folders were refused; no file lost.
3. `RecursionError` (P2): fixed; the test turns red without it.
4. Caller's `GIT_*` variables (P2): fixed; 2 tests turn red without the filter.
5. `build = "x"` / `build = []` (P3): fixed; 2 tests turn red when it falls through.
6. Docstring (P3): fixed.
7. Test gaps (P3): partly fixed, see finding 2 below.

### P1

1. **On Python 3.11 and 3.12, `run -- cargo clean` can delete files outside the worktree, and two worktrees can share one folder (AC 2, AC 3).** `scripts/agent_ws.py`, `named_target` (`os.path.realpath`) and `why_not_used`. Confidence 100. Before Python 3.13, `realpath` stops resolving after a symlink loop and still collapses `..`, so the returned path can hold an unresolved symlink; the `startswith(root)` check then passes on the text. Reproduced: committed links `rust/loop -> loop` and `rust/ln -> <other project>`, `target-dir = "loop/../ln/target"`, `new`, then from `rust/` on `/usr/bin/python3.12`: `run -- cargo clean` prints `Removed 22 files, 8.7MiB total` and the other project's `target/` goes from 22 files to 0. Plain `cargo clean` and the `main` script on the same layout remove 0, so this diff introduces the loss. Same cause: with `ln -> <shared folder>` and `target-dir = "loop/../ln/sub"`, worktrees `a` and `b` both build into `<shared folder>/sub`. Python 3.14 refuses it (`it is not inside the worktree`). Limits: it needs a deliberately made link loop plus a second link, and what is lost is a cargo-made or newly made folder, not source. Action: refuse in `why_not_used` when `os.path.realpath(target) != target` (tried on a scratch copy with 3.12: refused, `Removed 0 files`), and add a regression test; the test is red only before Python 3.13.

### P3

2. Test gaps. These mutations leave all 51 tests green: remove the outside-root check; allow the root itself; ignore the `ls-files` return code (these three back each other up); drop `os.path.islink(tag)`; drop `:(literal)`. `test_a_glob_character_in_the_name_is_read_literally` passes without `:(literal)`, so it does not test it. Confidence 100.
3. When the configured folder is `<crate>/target` and cargo did not make it, stderr says `target-dir <wt>/rust/target not used` and `run` then uses that same folder as the fallback. Same folder as `main`, so no new loss; the message misleads. Confidence 100.
4. If the first command builds into a subfolder (`cargo build --target-dir ../out/sub` with `target-dir = "../out"`), cargo tags only the subfolder, and later runs refuse `out` and switch to `<crate>/target`. It errs on the safe side and the message names the reason. Confidence 100.

### Security review (by hand)

No confirmed vulnerability. The actor who controls `target-dir` and committed links is a repo author, whose `build.rs` already runs code on `cargo build`, so finding 1 is not rated as a security vulnerability (hardening note); it is rated as a broken Acceptance Criterion with demonstrated loss. No shell or option injection: `ls-files` takes a list argument after `--`.

Note, not a finding: `build.build-dir = "../notes"` makes `cargo clean` delete `notes/` under both this commit and `main` (out of scope in the guide).

### Checked and held

Python 3.14 and 3.12: `cargo clean` lost no file for untracked, ignored, tracked, root, `.git` file, `.cargo`, outside, symlink, `..` after a link or a missing name, nested and bare repository, and `include` cases. The chosen folder stayed the same after each tried subcommand (build, check, clippy, test, doc, rustdoc, bench, run, package, fix, install, vendor, metadata, tree, fetch, clean, fmt, generate-lockfile), after a compile error and a `build.rs` panic, across 6 concurrent first builds, and through a symlinked path to the worktree. A root-crate config was used from the root and from subfolders; an existing ignored parent folder did not cause a refusal.

**Verdict: FAIL**

---

## Review round 3

Reviewer: qa-expert, fresh context, commit `6c939f9d079dc8effdab3789234e76d22310aaf7`, diff `main...6c939f9d`. `code-review` and the security review were done by hand from `skills/code-review/SKILL.md` and `references/security-reviewer.md`, in one context (no separate persona or verifier spawns). No code, test or doc was changed in the worktree. Probes ran on a scratch clone and throwaway repos (Python 3.14.4, 3.12.3, 3.11.11, 3.10.16; cargo 1.99.1).

Scope: `scripts/agent_ws.py` (`setup_build_dir`, `named_target`, `made_by_cargo`, `why_not_used`, `configured_target`, `build_env`; callers `cmd_new`, `cmd_run`), `docs/agent-ws.md`, `test_agent_ws_t384.py`, with the T345 and T379 tests. `lane: C2, 4 files, 598 lines, EXCEEDS (lines 598 > 500); unpredicted: tasks/TASK_GUIDE_T384.md` (warn-only). The full smoke suite was not run.

Verification Command on the scratch clone: Python 3.14 `226 passed, 2 skipped in 51.95s`; `/usr/bin/python3.12` `226 passed, 2 skipped in 41.68s`. `test_agent_ws_t384.py` against the `main` script: `23 failed, 36 passed` on both.

### Open findings from round 2, checked on this commit

1. Symlink loop (P1): fixed. Real `new` then `run -- cargo clean` on 3.14, 3.12, 3.11 and 3.10 lost no file for seven loop and link layouts. Control on the `95cf2856` script with 3.12: `lost=20` in the other project. The new tests turn red on the round-2 script (3.14 `5 failed`, 3.12 `7 failed`) and without the `islink` guard (`4 failed`, `6 failed`).
2. Test gaps (P3): partly fixed. The linked-tag and `:(literal)` mutations now turn a test red. Removing the outside-root check, allowing the root, or ignoring the `ls-files` return code still leaves 59 green (the guards back each other up).
3. Misleading message for `<crate>/target` (P3): fixed; the test turns red without the change.
4. `--target-dir <folder>/sub` (P3): left as it is by the logged decision; safe direction.

### Findings

1. **P2 (breaks AC 8; no data loss; contrived): a folder in a submodule is used when the submodule's name is not UTF-8.** `scripts/agent_ws.py` `why_not_used`: `ls-files` output is decoded with `errors="replace"`, while `rel` comes from the filesystem with surrogate escapes, so the gitlink path never equals `rel`. Confidence 100. Reproduced end to end on 3.14 and 3.12: a gitlink named `v\xff` (not checked out), a committed link `lnk -> v\xff`, `target-dir = "../lnk/build"`; `run` from `rust/` gives `CARGO_TARGET_DIR=<wt>/v\xff/build`. The same layout with a UTF-8 name is refused. A checked-out submodule is still refused by the `.git` check, and an existing folder by the tag check, so nothing was found that deletes a file. Fix: `errors="surrogateescape"` on that call; on a scratch copy `run` then gives `<wt>/rust/target`, and `test_agent_ws_t384.py` stays `59 passed` on both. Add a regression test.
2. **Note, not from this diff:** the fallback `<crate>/target` is not checked. With a refused `target-dir`, `run -- cargo clean` deletes a hand-made file in `<crate>/target` (reproduced). The `main` script forces the same folder, so this commit adds no loss there.

### Security review (by hand)

No confirmed vulnerability. The actor who controls `target-dir`, links and gitlinks is a repo author, whose `build.rs` already runs code on `cargo build`. No shell or option injection: `ls-files` takes a list argument after `--`. Finding 1 is a hardening note on that axis.

### Checked and held

A random test of symlink trees (loops, chains, links out, to the root, to tracked and nested-repository folders; long names) on 3.14, 3.12 and 3.11: 0 accepted paths that were outside the worktree, passed through a link, were in a repository, existed without a tag, or held tracked files. Real `cargo clean` lost no file for untracked, ignored, tracked, sparse-index, `git rm --cached`, root and nested-repository targets; a good `out` target was used (3.11 and later; 3.10 keeps `<crate>/target`).

**Verdict: FAIL** (only finding 1, an AC 8 corner case; no way was found for `cargo clean` under `run` to delete a file that the `main` script or plain cargo would keep)

---

## Review round 4

Reviewer: qa-expert, fresh context, commit `5a541803761ab9c321d64e51a9bf9773ca19a400`; scope `git diff 6c939f9d..5a541803` (one line in `scripts/agent_ws.py` `why_not_used`, one new test), reviewed by hand. No code, test or doc was changed in the worktree and nothing was committed. Probes ran on a scratch clone and throwaway repos. The full smoke suite and the earlier rounds' probes were not run.

Verification Command in the task worktree (Python 3.14.4, with `-p no:cacheprovider`): `227 passed, 2 skipped in 24.55s`.

Round 3 finding 1 (non-UTF-8 submodule name): **fixed**. Real `new` then `run` with gitlink `v\xff`, on 3.14.4, 3.12.3 and 3.11.11, locales `C.UTF-8` and `C`: `<wt>/rust/target`, stderr `it is in a submodule`. The `6c939f9d` script (3.14, 3.12) uses `<wt>/v\xff/build`. The new test turns red on the old script (`1 failed, 59 passed`, 3.14 and 3.12).

The change breaks nothing found: ASCII, multibyte UTF-8, tab and LF gitlink names are refused before and after; a checked-out raw-byte submodule stays refused.

### Findings

1. **P2 (breaks AC 8; no data loss found; contrived; not introduced by this change): a folder in a submodule is still used when the submodule's name holds a carriage return.** Same call as round 3: `text=True` also translates `\r` and `\r\n` in the `ls-files -z` output to `\n`, so the gitlink path never equals `rel`. Confidence 100. Gitlink `v\r` or `v\r\nz` (not checked out), committed link `lnk` to it, `target-dir = "../lnk/build"`: `run` gives `CARGO_TARGET_DIR=<wt>/v\r/build`, no stderr (3.14, 3.12, 3.11; the `6c939f9d` script does the same). A checked-out `w\r` submodule is refused by the `.git` check. Fix: read bytes (drop `text=True` and `errors=`) and split `os.fsdecode(done.stdout)`. On the scratch clone every probed name is then refused (3.14, 3.12), and `test_agent_ws_t384.py` gives `60 passed` on both. Add a regression test.

**Verdict: FAIL** (the round 3 defect is fixed and the change causes no regression found; only finding 1, an AC 8 corner case on the same line, remains)

---

## Review round 5

Reviewer: qa-expert, fresh context, commit `eed22e99ccfa9a8a4ac10ec7e1bf8e0c8ebe9d46`; scope `git diff 5a541803..eed22e99` (`scripts/agent_ws.py` `why_not_used` reads the file list as bytes, one test now parametrized). No code, test or doc was changed and nothing was committed. Earlier probes and the full smoke suite were not run.

Round 4 finding 1 (carriage return in a submodule name): **fixed**. Real `new` then `run` on throwaway repos with a not-checked-out gitlink, a committed link to it and `target-dir = "../lnk/build"`, on 3.14.4 and 3.12, locales `C.UTF-8` and `C` (3.11 not available here). Names `v\r`, `v\r\nz`, `a\rb`, `v\xff\r` and `\xc3\xa9\r`: the `5a541803` script uses the submodule folder, the `eed22e99` script gives `<wt>/rust/target` with the `submodule` reason on stderr. Names `v\xff`, `v\n` and `plain` are refused by both. No traceback.

The new test cases against the `5a541803` script (scratch clone): `cr` and `crlf` fail, the other three pass (`2 failed, 3 passed, 59 deselected`).

Verification Command in the task worktree (Python 3.14.4, with `-p no:cacheprovider`): `231 passed, 2 skipped in 31.20s`.

No new finding in this diff.

**Verdict: PASS**

---

## Review round 6

Reviewer: qa-expert, fresh context, commit `0c7f33346b906e3c2b579b97e7f6322825520050`; scope `git diff eed22e99..0c7f3334 -- .claude/hooks/tests scripts docs` (only `test_agent_ws_t384.py` changed). No code, test or doc was changed and nothing was committed. Earlier probes and the full smoke suite were not run.

Can the changed tests still fail (mutations in a scratch clone, `-k 'real_cargo or tomllib_the_old or symlink_loop'`, base `9 passed`):
- `cwd=cwd` removed from the `rustc -vV` call: both real-cargo cases fail (`IndexError`), so the deleted-folder setup does reproduce the dependency.
- `configured_target` always returns None: both real-cargo cases fail (`rust/target` instead of `deep/out`).
- The refusal switched off (`if why:` to `if False:`): all 6 symlink-loop cases run here fail.
- The tomllib test only gained `cwd=wt`; its assertion is unchanged (not mutated).

Harm: a test that leaves pytest in a deleted folder, run before the whole file: `65 passed`. The changed subprocess calls run in the throwaway worktree. The task worktree stayed clean after the run.

Finding 1 (P3, not blocking): `back_to_root` moves to `ROOT`, not to the folder pytest was in. When pytest starts elsewhere, later tests run with the checkout root as current folder (observed). No effect found; the verification run starts at `ROOT`.

Verification Command in the task worktree (with `-p no:cacheprovider`): `231 passed, 2 skipped in 27.03s`.

**Verdict: PASS**

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `.claude/hooks/tests/test_agent_ws_t384.py` — `python3.12 -m pytest .claude/hooks/tests/test_agent_ws_t384.py -q` at `0c7f3334`: `64 passed in 9.76s`; with the T379 and T345 files on python3: `231 passed, 2 skipped in 43.39s` |
| Verification command run | ☑ pass | reviewer round 6 at `0c7f3334`: `231 passed, 2 skipped in 27.03s` |
| Negative cases hold | ☑ pass | red before each fix: `8 failed, 16 passed` on the `main` script (round 1), `19 failed, 33 passed` before the round 1 fix, `5 failed, 54 passed` before the symlink fix, `2 failed, 62 passed` before the byte-reading fix |
| verify | ☑ pass | auto-run by hook, session 361369de-0120-409e-8a10-2a5756eed050, commit 6d4299abf181516e79f48bdfcad38d06b741d762, log .claude/verify-runs/T384-6d4299abf181.log — pass |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | `scripts/agent_ws.py`, `docs/agent-ws.md`, the T384 test file, the T345 and T379 tests; `cleanup_task.py` read as a caller only |
| Full smoke suite still green (no regression) | ☑ pass | no regression, but not green: `103 failed, 8592 passed, 7 skipped` at `0c7f3334`; no failing name is new against the T141 full run on the same base (T385 tracks them) |
| **Companion score (easy-verifier)** | ☐ N/A | no companion tool was run |
| **UI: Visual regression (diff or verdict pasted)** | ☐ N/A | no UI: a Python script and a Markdown doc |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☐ N/A | no UI: a Python script and a Markdown doc |
| **UI: Responsiveness at target viewports** | ☐ N/A | no UI: a Python script and a Markdown doc |

---

## Demonstration

> Anchors what this task delivered to an observable before/after pair.

**BEFORE**: 2026-11-28T15:43:07+07:00, `python3 -m pytest .claude/hooks/tests/test_agent_ws_t384.py -q` on the unchanged script: `2 failed in 0.86s`, `FileExistsError: [Errno 17] File exists: '…/wt-f1/.cargo'`

**AFTER**: 2026-11-28, `python3.12 -m pytest .claude/hooks/tests/test_agent_ws_t384.py -q` at `0c7f3334`: `64 passed in 9.76s`

**DELTA**: A project that names its own build folder inside a worktree keeps it under `agent-ws run` when `cargo clean` cannot harm other files there, and `new` no longer crashes on a tracked `.cargo` file.

**WITNESS**: `Reviewer: T384` round 6, a fresh qa-expert context, ran the verification command at `0c7f3334` (record in `memory/event-trace/T384.jsonl`)
