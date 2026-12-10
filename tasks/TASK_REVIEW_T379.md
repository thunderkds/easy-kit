# TASK_REVIEW — T379: An opted-in project really uses agent-ws, end to end

> Sibling of `tasks/TASK_GUIDE_T379.md`.

---

## Auto decisions

Mode: auto
1. T379 taken: five live sessions answered "not mine" and its author session answered "registered it, free to take" — RULE: `tasks/TASK_GUIDE_T379.md` § Requirement (the user: start it if nobody picked it)
2. The session loop was limited to T379; other ready tickets were not picked — RULE: `tasks/TASK_GUIDE_T379.md` § Requirement (the request names task 379; T319, T378 and T380 belong to other sessions)
3. The warning and the session note live in `scripts/agent_ws.py`, wired only by the opt-in overlay — RULE: `docs/prd/PRD_agent-ws.md` § Out of scope
4. The merge gate counts `python3 [path/]scripts/agent_ws.py run -- COMMAND` as the command behind it; T379 added to `AUTHORISED_TASKS` — DEBATED: a path ending `scripts/agent_ws.py` (Advocate 1: a path ending `scripts/agent_ws.py`; Advocate 2: a path ending `scripts/agent_ws.py`; Advocate 3: a path ending `scripts/agent_ws.py`) ⚠ decided for you — please review
5. "Done when" is shown on a throwaway Rust project with the crate in `rust/`; the row's done-when is reported as NOT met and moves to follow-up T388 — DEBATED: merge on the throwaway proof and register the follow-up (Advocate 1: throwaway proof, follow-up ticket; Advocate 2: throwaway proof, follow-up ticket; Advocate 3: throwaway proof, follow-up ticket) ⚠ decided for you — please review
6. The agent template stays inside its size budget by shortening its own header prose, not by moving a baseline — RULE: `memory/decisions.md` § T202: `main` made green by shrinking what grew, never by raising a cap
7. `run` always sets `CARGO_TARGET_DIR` to a folder inside the worktree, also over a crate's own `target-dir`, so two worktrees never share one — RULE: `docs/prd/PRD_agent-ws.md` § Functional Requirements (FR-001, "No two worktrees share one build folder")
8. A linked `.cargo` is never written through, and removal unlinks only agent-ws's own pointer file — RULE: `docs/prd/PRD_agent-ws.md` § Functional Requirements (FR-001, `rm` and `gc` never lose work)
9. The round 3 findings (P2: a crate's relative `target-dir` is overridden, so its build output can show as untracked; P3: a tracked `.cargo` file crashes `new`) are not fixed here: waived and registered as follow-up T384 — RULE: `skills/code-review/SKILL.md` § Phase 4 — Apply Safe Fixes ("Present P2/P3 fixes as suggestions only.")
10. After a step-limit block the task was paused, and resumed on the user's "let continuous to finish all tasks [admin]" — RULE: `docs/claude-md/tracks.md` § Stops that stay
11. The branch is rebuilt from today's `main` by re-applying its diff (4 conflicts, both sides kept); the user answered "Yes, rebuild it (Recommended)" to that question, 2026-11-27 — RULE: `tasks/TASK_REVIEW_T379.md` § Auto decisions (the user's answer)
12. T379 resumed by session `13cedc16` after the session that worked it ended; the user answered "continue [admin]" to the request to resume it — RULE: `docs/claude-md/tracks.md` § Stops that stay
Checks: tests — the rows below are from the rebuilt branch `4e1dd25e`; reviews also `Reviewer: T379` round 4 PASS on it (identical code, 1 P3: stale evidence, fixed here). Earlier: Verification Command plus `test_agent_guide_dedup.py` on `d8f7826a`: `252 passed in 36.40s`, installer `34 passed, 0 failed`; full suite: see the Evidence table; reviews — `Reviewer: T379` round 1 PASS (1 P2, 4 P3, fixed), round 2 FAIL (1 P1, fixed), round 3 PASS (1 P2, 2 P3); security-review — the built-in skill took the wrong range (`main` against `github/main`), so its search ran as one sub-agent on this diff: no finding at confidence 8 or more; real run — whole task life on a throwaway Rust project on `78837837` (before the rebuild; the code it ran differs only by the later review fixes) (auto-checked, not /verify)
Memory: `memory/decisions.md` — "2026-11-27 — T379" (decision and the traps); `memory/MEMORY.md` — one index line
Not done: merge (admin: after the auto verify pass); auto verify: ☑ pass (session f7253312-7a93-41da-adde-056373915190, commit e1e26241147112adc43f6b9399b373eaa9bfb519, log .claude/verify-runs/T379-e1e262411471.log); the row's done-when, a real task in a real Rust project (follow-up T388: rollout, and build scripts that read `rust/target`); follow-up T384 (round 3 findings); follow-up T385 (tests red on unchanged `main`)
Resolved 2026-11-28: the two stop-check pauses said the trace held no Advocate calls; the Debates for decisions 4 and 5 ran again in session `13cedc16`.

---
Closed: row moved to Done 2026-11-28 — auto verify pass (session f7253312-7a93-41da-adde-056373915190, commit e1e26241147112adc43f6b9399b373eaa9bfb519); Gates 5 and 6 checked

## Reviewer findings

Reviewer: fresh-context `Reviewer: T379`, code review (`skills/code-review/SKILL.md`) + security review (`skills/code-review/references/security-reviewer.md`), commit `e7dea6a5e78ccfc8263f3419c889ee238f010b08`, diff `main...e7dea6a5`. 2026-11-27.

**Verdict: PASS** — 0 P0, 0 P1, 1 P2, 4 P3. No finding blocks the merge; the P2 should be fixed or waived by the Supervisor in writing.

Scope: `scripts/agent_ws.py`, `scripts/cleanup_task.py`, `.claude/hooks/pre_bash_block_unsafe_merge.py`, `.claude/hooks/tests/merge_gate_guard.py`, `lib/agent-ws-hooks.json`, `lib/harness-update.sh`, `setup.sh`, `lib/merge-settings.py` (caller, unchanged), the docs, and the tests. `lane_check.py`: `lane: C2, 18 files, 693 lines, EXCEEDS (files 18 > 14; lines 693 > 500); unpredicted: .claude/hooks/tests/test_agent_ws_t345.py, tasks/TASK_GUIDE_T379.md, tests/test_agent_ws_installer_t353.sh, tests/test_merge_settings_agent_ws_t353.py` (warn-only: the unpredicted files are pin tests and the guide that the guide's last `Files to Change` row names). Entry point `hook-bash`: found (`scripts/agent_ws.py` `COMMANDS`, `lib/agent-ws-hooks.json`). Stale-reference sweep (`three hooks`, `3 hooks`, `3 entries`, `no stdout`): no hit outside `RUNBOOK.md`, `tasks/`, `memory/`.

Reviewer's own runs (TMPDIR=/var/tmp/t379-review, scratch removed after):
- Guide's pytest files: `183 passed in 17.38s`.
- `invokes_test_runner` probe, 20 inputs: counted `python3 scripts/agent_ws.py run -- python3 -m pytest -q`, an absolute path, `timeout 60 …`, `FOO=1 … run -- FOO=2 pytest`, a tab after `--`; not counted `run -- echo pytest`, `run pytest`, `PYTHON3 …`, `AGENT_WS.py`, `RUN`, a quoted mention, `other.py`, `new --`, `evilscripts/agent_ws.py`, `agent_ws.pyc`, `-/scripts/…`, `run -- --version pytest`. A gh merge, a `gh api …/git/refs -X PATCH` and a `git push` behind the wrapper are still hits.
- `hook-bash` probe, 48 inputs: exit 0 and stderr-only on every input, including bad JSON, `[]`, `{"tool_input": "x"}`, a missing `cwd`. Warns on `git -C /r worktree add`, `--git-dir=`, `-c a.b=c`, `cargo +nightly build`, `cargo -C rust b`, `cd rust && cargo build`, `nice -n 19`, `timeout -k 5 60`, `/usr/bin/cargo`, `(cargo build)`, `if …; then cargo test; fi`, `x=$(cargo build)`, pipes and `&&`. Silent for `ls`, `cargo fmt`, `cargo install`, quoted mentions, a heredoc body, `python3 scripts/agent_ws.py run -- cargo build`, `"$AGENT_WS_BIN" run -- cargo build`.
- Scratch end to end (crate in `rust/`, kit scripts copied in): `new t901 --branch fix/t901-e2e` → `build_dir=/dev/shm/agent-ws-1000/repo-8187296b/t901-7ca9e9`, `build_dir fs=tmpfs`; `run -- cargo build --offline --manifest-path rust/Cargo.toml` → `Finished`, `on-disk target dirs: none`, `build_dir has: debug`, `status: ?? .cargo/`; merge, then `cleanup_task.py T901` → `removed worktree …`, `deleted branch fix/t901-e2e`, `removed build folder …`, `cleanup rc=0`, `after: wt=gone build=gone lease=gone branches=main`; second run `T901: already clean (no worktree, no branch)`, `second rc=0`. This covers AC 11 on a fixture; the Demonstration AFTER/WITNESS rows are still `pending`.

Findings:

1. **P2** `scripts/agent_ws.py:546` (`build_env`, reached by the new subfolder-crate path and by the session note that sends every build through `run --`). When a subfolder crate gets no tmpfs build folder (its own `.cargo` config, or no tmpfs), `run` sets `CARGO_TARGET_DIR=<worktree>/target`. That overrides the crate's own `target-dir` and writes an untracked `target/` at the worktree root, not the crate's on-disk build that AC 6 and the `new` message ("on-disk target/ kept (agent-ws never edits it)") promise. Failure case: crate in `rust/`, `rust/.cargo/config.toml` = `[build]\ntarget-dir = "out"`, `.gitignore` = `/rust/out/`, `/rust/target/`; `new own`; from `wt-own/rust`, `agent_ws.py run -- cargo build --offline` → `git status --porcelain` = `?? rust/Cargo.lock\n?? target/`, `wt/target True`, `rust/out False`. Effect: clean-up then refuses (safe), but `git add -A` commits a build folder, and the crate's config is silently ignored. Fix idea: when `build_dir` is None, do not set `CARGO_TARGET_DIR` (or set it to the crate folder's own target), and add this case to `test_subfolder_crate_with_its_own_cargo_config_stays_on_disk`.
2. **P3** `scripts/cleanup_task.py:193-195` (`remove_leased` returns early). If the worktree's lease branch is not the task branch, clean-up exits 0 and leaves the task branch. Failure case: `new t900` (branch `agent-ws/t900`), inside it `git switch -c fix/t900-x`, commit, merge `fix/t900-x`, board row names `fix/t900-x`; `cleanup_task.py T900` → `removed worktree …`, `deleted branch agent-ws/t900`, rc 0, `branches: ['fix/t900-x', 'main']`. A second run deletes it. Fix idea: after `remove_leased` returns 0, fall through to the `if exists: git branch -d <branch>` step.
3. **P3** `docs/agent-ws.md` "Test evidence" and the guide's cut list say a quoted script path is not counted. It is: `python3 "/a b"/scripts/agent_ws.py run -- pytest` → `invokes_test_runner` True (the quoted span is removed before the match, so `\S*/` matches `/`). Security note: the gate accepts any `python3 <path>/scripts/agent_ws.py run --`, so a stand-in script at `/var/tmp/x/scripts/agent_ws.py` that runs nothing also counts. This is the same trust level as the existing `./<name>test<name>` form (the gate trusts that a recorded command ran), so no new class; fix the doc sentence only.
4. **P3** `scripts/agent_ws.py` `head_and_args` / `command_segments` (advisory hook, never blocks). Misses `env -u FOO cargo build`, `sudo -u me cargo build` (the option's value becomes the head) and `` echo `cargo build` `` (backtick not a separator). False warning on `ls # ; cargo build` (comments are not stripped, by design). Fix idea: add the missed forms to the documented "plain command words only" limit, or treat a backtick as a separator.
5. **P3** `tasks/TASK_REVIEW_T379.md` Demonstration AFTER/WITNESS are `pending` and the Evidence rows are empty. AC 11 ("one real run … from `new` to `cleanup_task.py`") has no implementer evidence yet; the reviewer's scratch run above shows it holds on a fixture.

Security review (Risk High): no P0/P1. Hook output is built with `json.dumps`; the warning text holds only a fixed cargo verb from `CARGO_BUILDS` and the `shlex.quote`d script path, so no command text is echoed back. `hook-bash` reads `tool_input.command` with `shlex` and never runs it. The PreToolUse entry ends in `|| true`, so a missing script (Python exit 2, which blocks) cannot block a call; confirmed by the test with a missing, `SystemExit(2)` and broken script. Clean-up through a lease keeps every refusal: unmerged branch or HEAD, any modified or untracked file except agent-ws's own unchanged pointer (sha256 match), a process inside; the build folder is removed only if it is the user's own 0700 tmpfs folder under `agent-ws-<uid>` and not a symlink (unchanged `remove_build_dir`). The merge-gate change only widens test-evidence acceptance by one wrapper (finding 3); merge and push detection behind the wrapper still holds. The pointer `.cargo/config.toml` shows as `?? .cargo/` in the worktree, so `git add -A` would commit a machine path; this is pre-existing T345 behaviour, documented ("Never commit"), and not a secret.

### Round 2

Reviewer: fresh-context `Reviewer: T379`, code review + security review (`skills/code-review/references/security-reviewer.md`), commit `788378375d02bc7d125159f10fbcb3aa12d3edaf`, fix diff `e7dea6a5..78837837`, full diff `main...78837837`. 2026-11-27.

**Verdict: FAIL** — 0 P0, 1 P1, 0 P2, 1 P3. The fix for round-1 finding 1 breaks T345 AC 18 ("`agent-ws` never gives two worktrees the same `CARGO_TARGET_DIR`").

Reviewer's own runs (TMPDIR=/var/tmp/t379-review, scratch removed after):
- Guide's pytest files: `188 passed in 27.11s` (183 from round 1 + 5 new).
- Round-1 fixes checked: finding 2 (task branch left when the lease names another) is fixed: `cleanup_task.py` now falls through to `git branch -d <task branch>`; the unmerged-branch refusal still runs before anything is removed. Finding 3 doc text now matches the gate: `python3 "/a b"/scripts/agent_ws.py run -- pytest` → True, `python3 "/a b/scripts/agent_ws.py" run -- pytest`, `'/x/scripts/agent_ws.py'`, `"scripts/agent_ws.py"`, `/x/"scripts"/agent_ws.py` → False. Finding 4 is documented. The new `remove()` guard (only `POINTER` is unlinked) closes a hole round 1 missed: at `e7dea6a5` a lease `files` key `"/abs/victim"` or `"../victim"` made `os.path.join(path, rel)` unlink a file outside the worktree, and `blockers` never saw it; the new test covers both forms.

Findings:

1. **P1** `scripts/agent_ws.py:548-550` (`build_env`, new in `78837837`). For a crate one folder down with no tmpfs build folder (no fit tmpfs, or the crate's own `.cargo` config), `run` now only pops `CARGO_TARGET_DIR`. Cargo then takes the target folder from `CARGO_BUILD_TARGET_DIR` or `[build] target-dir` in `~/.cargo/config.toml` (`$CARGO_HOME/config.toml`). Two worktrees then share one target folder, the R5 stale-build case T345 AC 18 forbids. At `e7dea6a5` the forced `CARGO_TARGET_DIR=<worktree>/target` won over both. Failure case (real cargo 1.99.1, `AGENT_WS_TMPFS_CANDIDATES=""`): repo with the crate in `rust/`, `.gitignore` `/rust/target`; `new a`, `new b`; append `pub fn mark() -> &'static str { "B-MARK-XYZ" }` to `wt-b/rust/src/lib.rs`; from `wt-b/rust` then `wt-a/rust`, `CARGO_BUILD_TARGET_DIR=<s>/shared python3 scripts/agent_ws.py run -- cargo build --offline -v` → worktree a prints `Fresh c v0.1.0 (/var/tmp/t379-review/s1/wt-a/rust)`, and `grep -a -c B-MARK-XYZ <s>/shared/debug/libc.rlib` → `1`: worktree a's build output holds worktree b's code. The same sharing happens with `CARGO_HOME=<s>/ch` holding `[build]\ntarget-dir = "<s>/gshared"` (both worktrees build into `gshared`; no `rust/target` in either). With the old file (`git show e7dea6a5:scripts/agent_ws.py`) the same `CARGO_BUILD_TARGET_DIR` run writes `wt-a/target` and leaves `shared` absent. The new test `test_run_leaves_a_subfolder_crates_on_disk_build_to_cargo` asserts only that `CARGO_TARGET_DIR` is unset, so it encodes the regression. Fix idea: keep a per-worktree folder. With no crate config, set `CARGO_TARGET_DIR=<worktree>/<crate>/target` (cargo's default spot, which the project already ignores). With the crate's own config, read its `[build] target-dir` (relative to the crate folder) and fall back to `<worktree>/<crate>/target` when it sets none. Add a test with `CARGO_BUILD_TARGET_DIR` and a `$CARGO_HOME/config.toml` `target-dir` in the caller's environment.
2. **P3, pre-existing (T345, not in this diff)** `scripts/agent_ws.py` `setup_build_dir` / `remove`. A tracked `.cargo` symlink sends the pointer outside the worktree. Failure case: repo commits `.cargo -> <s>/outside` (empty folder); `new s` → `<s>/outside/config.toml` (210 bytes) is created; `git status --untracked-files=all` in the worktree is empty, so `blockers` does no sha check; `rm s` → rc 0 and deletes `<s>/outside/config.toml`. A cloned repo with `.cargo -> /home/<user>/.cargo` and no global config would get a global `target-dir` written while the lease lives, and `rm` deletes it even if the user edited it. No code runs, so P3; suggest a follow-up ticket: refuse when `.cargo` (root or crate) is a symlink (`os.path.islink`).

Security review (Risk High), what the fixes touch: the `POINTER`-only unlink removes an arbitrary-file delete through an edited lease (see above). The `cleanup_task.py` fall-through deletes only the board row's task branch, after the existing merged-into-main check, with `git branch -d` (never `-D`). No new command text reaches hook output. Finding 1 is a correctness break of a T345 invariant, not a security issue. Note, not a finding: `blockers` still trusts the lease's `base` for its merge checks; the lease lives in the git common dir, so only the user can edit it.

### Round 3

Reviewer: fresh-context `Reviewer: T379`, code review + security review (`skills/code-review/references/security-reviewer.md`), commit `d8f7826abdcd565b54a69385411d490120a2c2f6`, fix diff `78837837..d8f7826a`, full diff `main...d8f7826a`. 2026-11-27.

**Verdict: PASS** — 0 P0, 0 P1, 1 P2, 2 P3. The round-2 P1 is fixed. The P2 is the round-1 P2 class again, now one folder lower; the Supervisor should fix it or waive it in writing.

Reviewer's own runs (TMPDIR=/var/tmp/t379-review, scratch and one leaked tmpfs folder removed after):
- Guide's verification command: `192 passed in 20.54s`; `sh tests/test_agent_ws_installer_t353.sh` → `--- 34 passed, 0 failed ---`.
- Template pin tests (the 10 `tests/` files that name `general-agent-template`): `284 passed`. `.claude/hooks/tests/test_agent_guide_dedup.py` + `test_memory_channel_and_budget.py`: `4 failed, 65 passed`; the 4 failures are the hot-tier budget (`MEMORY.md is 45,751 characters, over the 42,000-character hot-tier budget`). Pre-existing: `main`'s `memory/MEMORY.md` is already 46,437 bytes; T379 adds one 120-byte index line. Not a T379 finding.
- Round-2 finding 1 (P1, shared target folder) is fixed: real cargo 1.99.1, no tmpfs, crate in `rust/`, two worktrees `p` and `q`, from each `wt-*/rust` `CARGO_BUILD_TARGET_DIR=<s>/shared agent_ws.py run -- cargo build --offline` → `Finished` twice, `<s>/shared` absent, `wt-p/rust/target` and `wt-q/rust/target` present. From a symlinked path to `wt-p/rust`, `run` gives `CARGO_TARGET_DIR=<s>/wt-p/rust/target`. The new tests cover `CARGO_BUILD_TARGET_DIR` and a `$CARGO_HOME/config.toml` `target-dir`.
- Round-2 finding 2 (P3, `.cargo` symlink) is fixed for the root: a dangling root `.cargo` symlink → `.cargo is a symlink: on-disk target/ kept`, `rm` → `deleted branch agent-ws/x`, rc 0. A crate-level `rust/.cargo -> <s>/out` (empty) gets the tmpfs folder, the pointer is written only at `<wt>/.cargo/config.toml`, and `<s>/out` stays empty after `new` and `rm`: no write or delete through the link.
- Template line `- \`$AGENT_WS_BIN\` set: use agent-ws \`new\` and \`run --\`` still meets AC 2; `docs/claude-md/pipeline-stages.md:200` keeps the full commands.

Findings:

1. **P2** `scripts/agent_ws.py:558` (`build_env`) with `disk_target` (`:545`). For a crate one folder down that has its own `.cargo/config.toml` with a `target-dir`, `run` forces `CARGO_TARGET_DIR=<wt>/<crate>/target` and the crate's folder is ignored. `new` still says `the repo already has rust/.cargo/config.toml: on-disk target/ kept (agent-ws never edits it)`. Failure case (real cargo, `AGENT_WS_TMPFS_CANDIDATES=""`): crate in `rust/`, `rust/.cargo/config.toml` = `[build]\ntarget-dir = "../target"` (a shared root target, a common layout), `.gitignore` = `/target/`, `rust/Cargo.lock`; `new own`; from `wt-own/rust`, `agent_ws.py run -- cargo build --offline` → `Finished`, `git status --porcelain` = `?? rust/target/`, no `wt-own/target`. Plain `cargo build` in the same folder builds into `../target` as the project expects. `rm own` then refuses with `uncommitted or untracked: ?? rust/target/debug/libc.rlib` (safe), but `git add -A` commits the build output. `docs/agent-ws.md:29,40` document that `run` wins over a config `target-dir`, so this is a documented trade-off for AC 18, but AC 6 ("keeps the on-disk build") and the `new` message do not hold for this layout. Fix idea: if the crate's own config sets a relative `target-dir` (relative to the crate folder, as cargo reads it) that resolves inside the worktree, use it; otherwise keep `<crate>/target`. An absolute `target-dir` must still be overridden (it is the shared case). Add the `../target` case to `test_run_gives_each_subfolder_worktree_its_own_on_disk_folder`.
2. **P3, pre-existing (T345, not in this diff)** `scripts/agent_ws.py:271-272` (`setup_build_dir`). A repo that tracks `.cargo` as a regular file crashes `new` after the worktree and lease exist: `FileExistsError: [Errno 17] File exists: '<s>/c/wt-x/.cargo'`. The tmpfs folder `os.mkdir(build)` made just before is leaked (`/dev/shm/agent-ws-1000/repo-2679996a/x-630a1c`, not in the lease, so `rm` and `gc` never remove it). Fix idea: in the new symlink check at `:259`, also return `None, {}` when `.cargo` exists and is not a folder, before the `mkdir`.
3. **P3** `tasks/TASK_REVIEW_T379.md` Demonstration AFTER/WITNESS are still `pending` and the Evidence rows are empty (round-1 finding 5, still open). Evidence for AC 11 on a fixture is in round 1's runs.

Security review (Risk High), what the fixes touch: `disk_target` builds the path only from the lease's `path` and a `cargo_dirs` name (a direct, non-symlink, non-dot child holding `Cargo.toml`), so `CARGO_TARGET_DIR` always points inside the worktree; no command text reaches it. The `.cargo` symlink check closes the write-through and delete-through of round-2 finding 2 at the root; the crate-level link is never written to. No new hook output, no new subprocess input. The template and docs edits change no behaviour.

### Round 4

Reviewer: fresh-context `Reviewer: T379`, rebuild check + code review + security review (`skills/code-review/references/security-reviewer.md`), commit `4e1dd25e936792ab3b35249191bcd809f7d0a697`, diff `main...4e1dd25e` (merge base `5c231b8b`), compared with the round-3 diff `0e231a32...d8f7826a`. 2026-11-27.

**Verdict: PASS** — 0 P0, 0 P1, 0 P2, 1 P3 (new). The rebuild lost nothing from either side, and the code is byte-for-byte the reviewed code. The round-3 P2 and P3 stay open as follow-up T384 (Auto decision 9); this round does not re-judge that waiver.

Rebuild check (changed `+`/`-` lines per file, old diff against new diff):
- 17 of 21 files identical, among them all code: `scripts/agent_ws.py`, `scripts/cleanup_task.py`, `.claude/hooks/pre_bash_block_unsafe_merge.py`, `lib/agent-ws-hooks.json`, `lib/harness-update.sh`, `setup.sh`, every test file, `memory/MEMORY.md`, the guide and the template.
- `.claude/hooks/tests/merge_gate_guard.py`: main's T380 comment block and `"T380"` kept; the T379 comment and `"T379"` added after it. Only the tuple order differs from round 3. That is correct.
- `memory/decisions.md`: the T379 entry is the same text, appended after main's T319 entry; only the trailing blank line is gone. Nothing of main removed.
- `site/docs.html`: the agent-ws section is identical. The count goes `107 → 108`; a count of the `<li>` items in the Unreleased block gives `108`. The T379 line sits before main's T380 line ("The `[admin]` run never stalls…"), in task order.
- `tasks/TASK_REVIEW_T379.md`: the difference is the round-3 block, Auto decisions 6-11, the Evidence rows and the Demonstration, all written after `d8f7826a`. Nothing from rounds 1-3 changed.
- `main` moved 2 commits past the merge base (`3fa56b9f`, `f8531bed`), and both change only `PROJECT_KANBAN.md`. The diff deletes 47 lines, all inside the T379 hunks, the same as in round 3.

Beside the newer merge gate (T380 parked tickets, test-run counting):
- The T379 gate change is only the `BENIGN_COMMAND_PREFIX` alternation. On `main`, T380 did not change `invokes_test_runner`, `strip_command_prefixes` or `TEST_INVOCATION_PATTERN`.
- Probe on `4e1dd25e`, bare and then behind `python3 scripts/agent_ws.py run -- `: `invokes_test_runner` gives `python3 -m pytest -q` True/True, `cargo test` True/True, `bash tests/x_test.sh` True/True, `echo pytest` False/False. `gh_merge_hit` gives `gh pr merge 5` True/True and `gh api …/git/refs/heads/main -X PATCH` True/True.
- `_git_actions` (the T380 parser) gives `None` for `git merge feat/x`, `git push origin main` and `git merge --no-ff fix/t379-x` behind the wrapper, so `parked_blockers` refuses them as unclear. The real hook was fed `python3 scripts/agent_ws.py run -- git merge feat/x` in this worktree. It returned `{"decision": "block", "reason": "[hook:pre_bash] Parked-ticket gate — cannot push/merge:\n  • cannot tell what this command brings in while T385 is parked (T380) — …"}`. The wrapper fails closed beside T380, and the same holds on `main`.
- Parked-ticket counting (`_parked_in_progress`, `PARKED_FREE`) reads board rows and reports, not the command prefix, so T379 does not reach it.

Reviewer's own runs (TMPDIR=/var/tmp/t379-review, `PYTHONDONTWRITEBYTECODE=1`, scratch removed after):
- The guide's verification command: `192 passed in 20.05s`; `sh tests/test_agent_ws_installer_t353.sh` → `--- 34 passed, 0 failed ---`.
- `.claude/hooks/tests/test_merge_gate_t211.py` + `test_invokes_test_runner_flags.py`: `240 passed in 5.35s`.
- `.claude/hooks/tests/test_merge_gate_guard.py` + `test_t380_parked_ticket.py`: `1 failed, 112 passed`. The failure is `test_the_allowlist_names_the_tasks_that_own_rules_in_the_gate` (`Left contains 4 more items, first extra item: 'T346'`). It is pre-existing: `main`'s test pins the tuple at `… "T372", "T370", "T365")` (line 131), and `main`'s guard already holds `"T346", "T348", "T380"` (line 159). T379 adds a fourth item to a test that already fails. `tasks/TASK_GUIDE_T385.md` does not name this test.
- `memory/MEMORY.md` is 47,144 characters (`main`: 47,024), under the 50,000 ratchet.

Findings:

1. **P3** `tasks/TASK_REVIEW_T379.md` Evidence rows "New test(s)", "Verification command run" and "Full smoke suite" name `d8f7826a` and the fork point `0e231a32`. They do not name the rebuilt commit `4e1dd25e`. The smoke row says "Not run against the `main` that has T380 and T163". Failure case: the merge reads an Evidence table whose pasted output is for a commit that will not be merged. The code is identical, so the risk is low. Fix: run the verification command on `4e1dd25e` again and paste it (this round's `192 passed` is one such run). Then run the full suite once on the rebuilt branch, or state that the code diff equals `d8f7826a`. Separately, add `test_the_allowlist_names_the_tasks_that_own_rules_in_the_gate` to T385 or fix it there.

Security review (Risk High), what differs: only text and ordering in the four resolved files; no code, hook output or subprocess input differs from round 3. The gate's acceptance widening is unchanged (round 1 finding 3), and a merge or push behind the wrapper is still refused, now also by the T380 parked check (fail-closed `None` from `_git_actions`). No new finding.

---

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `.claude/hooks/tests/test_agent_ws_t379.py` (new) and two subfolder-crate tests in `.claude/hooks/tests/test_agent_ws_t345.py`. On the rebuilt branch, 2026-11-27T15:30Z: the task tests plus the size, change log, parked-ticket and test-runner files `476 passed, 1 failed` (the change log order, fixed in `4e1dd25e`, then `13 passed`) |
| Verification command run | ☑ pass | The guide's command on `4e1dd25e` (reviewer round 4): `192 passed in 20.05s`; `sh tests/test_agent_ws_installer_t353.sh`: `--- 34 passed, 0 failed ---` |
| Negative cases hold | ☑ pass | Red before the code: `74 failed, 62 passed, 2 skipped` (10:18:32Z); gate tests `8 failed, 87 passed` (10:20:33Z). Red before each later fix: bytecode cache `1 failed`, hook exit code `3 failed`, round 1 `5 failed, 99 passed`, round 2 `6 failed, 102 passed`; each green after its fix |
| verify | ☑ pass | auto-run by hook, session f7253312-7a93-41da-adde-056373915190, commit e1e26241147112adc43f6b9399b373eaa9bfb519, log .claude/verify-runs/T379-e1e262411471.log — pass |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | The diff, its callers (`lib/merge-settings.py`, the installer, the merge gate's evidence reader), the pin tests and the docs; the rest of the repo only through the full suite |
| Full smoke suite still green (no regression) | ☑ pass | No regression; the suite is not fully green, and not on `main` either. Full run on `4e1dd25e`: `104 failed, 8524 passed, 5 skipped` (599.04s); all shell suites, smoke and validate: `shell fail=0`. 96 of the 104 also fail in the earlier full run of `main` `0e231a32` (T385). The other 8: 5 `test_bugfix_evidence_parity.py` fail while any ticket is parked (T386); `test_ac3_the_merge_gate_is_byte_identical_to_main` clears once merged; `test_ac5_fail_record_blocks_even_if_the_row_is_edited_to_pass` and one `test_ac4_start_with_no_usable_session_id_writes_no_stamp` case are intermittent: they passed by file, and the same group failed once in 6 runs on `main` itself. Not compared with a full run of today's `main` |
| **Companion score (easy-verifier)** | ☑ N/A | companion score tool not run in this task |
| **UI: Visual regression (diff or verdict pasted)** | ☑ N/A | no UI component; one text edit in `site/docs.html` |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ N/A | no style change |
| **UI: Responsiveness at target viewports** | ☑ N/A | no layout change; existing list items only |

---

## Demonstration

**BEFORE**: `2026-11-27T10:18:32Z`, new tests on the unchanged code: `74 failed, 62 passed, 2 skipped` (no `hook-bash`, no session note, `rust/` crate not moved, clean-up refused a leased worktree). Gate tests `2026-11-27T10:20:33Z`: `python3 scripts/agent_ws.py run -- cargo test` not counted.

**AFTER**: `2026-11-27T10:41:49Z`, throwaway project on a disk filesystem, crate in `rust/`, installed from the branch at `78837837` with the installer answering yes:
```
agent-ws: build folder on tmpfs: /dev/shm/agent-ws-1000/demo-8ca354e4/t900-28980b (lost on reboot)
== 7. where the build went
  build folder filesystem: tmpfs
  /dev/shm/agent-ws-1000/demo-8ca354e4/t900-28980b holds: debug   size 7.5M
  target/ folders in the worktree and the main checkout: []
== 8. control: plain git worktree add
  target/ folders there: ./rust/target
== 10. commit, merge, clean up
removed worktree /var/tmp/t379-proof.ftroBD/wt-t900
deleted branch feat/t900-demo
removed build folder /dev/shm/agent-ws-1000/demo-8ca354e4/t900-28980b
cleanup exit 0
```
The lease file named `build_dir` on `/dev/shm` and was gone after clean-up. A headless `claude -p` session in such a project (on `89a55ccc`) quoted the session note and the `PreToolUse` warning. The `--manifest-path` limit was reproduced: a build from outside the worktree wrote `rust/target`. The commits after `78837837` change only the on-disk build path, the symlink check and the template.

**DELTA**: A project with agent-ws on now has sessions that are told to use it, a warning when they go around it, and a task clean-up that also removes the RAM build folder.

**WITNESS**: the Supervisor ran it (auto-checked, not /verify); reviewer round 1 repeated the life from `new` to `cleanup_task.py` in its own scratch project. Not shown on a real task in a real project.
