# TASK_GUIDE — T379: An opted-in project really uses agent-ws, end to end
**Date**: 2026-11-27
**Complexity Level**: C2
**Risk Level**: High
**Priority**: P1
**Assigned agent**: common-infrastructure
**Agent guide**: `agents/common-infrastructure.md`

---

## Mandatory Startup (Do Not Skip)

Before writing any code:
1. Read `PROJECT_SPEC.md`
2. Read the memory slice in your spawn prompt (`<!-- memory-slice -->`). Read `memory/MEMORY.md` in full only if your work reaches a file, hook, skill or decision the slice does not cover
3. Read this file completely
4. Read `agents/common-infrastructure.md`
5. Apply the C2 process from the Complexity matrix in your role guide
6. Read `memory/codebase-map.md`

If docs/legacy/ exists (legacy mode): also read `docs/legacy/risk-hotspots.md` and `docs/legacy/architecture.md`.

---

## Requirement (Pillar 1 — Adapt the requirement)

Board row, registered 2026-11-27. User: "yes, let start and trace it, if it work, we should assign a task to easy kit to update"; scope widened the same day: "first, the agent-ws is not apply correctly. let check from the easy-kit", then "let creat the ticket and let me know the number". Start, 2026-11-27: "let checking the tasks 379, if no one pick that, you should pick start do it, [admin]".

Found by the row: `agent-ws` is installed but never used. No mention of it in `AGENTS.md`, `CLAUDE.md`, `agents/`, `skills/`, `templates/`, `docs/claude-md/`; no leases in the 5 repos checked.

Scope from the row: (1) Supervisor and sub-agents use `agent_ws.py new` and `run --` when it is on; (2) a hook warns on a plain `git worktree add` or a bare `cargo` build in an opted-in project; (3) a crate one folder down (`rust/Cargo.toml`) gets a tmpfs build folder; (4) fit `wt-<name>` / `agent-ws/<name>` with task branch names and `cleanup_task.py`; (5) update `docs/agent-ws.md` and the site. Done when: one real task shows a lease, a build folder on tmpfs and no `target/` on disk.

**Restated intent** (Supervisor's interpretation, in the project's domain language):
> In a project that turned agent-ws on, a session is told to use it, is warned when it goes around it, and the whole task life (new, build, test, merge gate, clean-up) works through it, also when the crate sits one folder down.

**Out of scope** (what this task explicitly does NOT do):
- Updating other projects or turning agent-ws on for `easy-note-mcp` (the row: "Rollout after merge (not in this task)")
- Blocking any command: the new hook only warns
- Shipping the hooks to plugin users or to projects that did not opt in
- Editing `docs/claude-md/tracks.md` (T380 changes it on its own branch)

**Requirement Refs**: `docs/prd/PRD_agent-ws.md` FR-001, FR-002.

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Restated intent confirmed to match the user's request — auto (Supervisor), `[admin]`
- [x] Domain terms align with `PROJECT_SPEC.md` glossary (Lease, Build folder (tmpfs), Build slot)
- [x] Every Acceptance Criterion below traces to a line in the Requirement
- [x] All Requirement Refs exist in `docs/prd/PRD_agent-ws.md` and are covered

---

## Dependencies & Reachability

**Depends on**: None

**Entry point**: `hook-bash`

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | In a git repo, the `SessionStart` hook `hook-env` adds a short note to the session: make a task worktree with `agent_ws.py new <id> --branch <task branch>`, run builds and tests with `agent_ws.py run --`, never commit `.cargo/config.toml`. The note holds the script's real path and the relative `scripts/agent_ws.py` form for builds and tests. Outside a git repo it prints nothing | scope 1 |
| 2 | `docs/claude-md/pipeline-stages.md` Stage 3 and `templates/general-agent-template.md` say: when agent-ws is on, use `new` and `run --` | scope 1 |
| 3 | A new `hook-bash` subcommand, wired as a `PreToolUse` `Bash` hook only by the opt-in overlay, warns the agent on `git worktree add` and on a `cargo` build command (`build`, `test`, `check`, `clippy`, `run`, `bench`, `doc`, `rustc`, `nextest`, and the short forms) that does not go through `agent_ws.py run` | scope 2 |
| 4 | Negative: `hook-bash` never blocks (exit 0, no permission decision). It is silent for other commands, for a mention in quotes or a heredoc body, for `agent_ws.py run -- cargo …`, and for bad input | scope 2, "warns" |
| 5 | Install with yes writes 4 agent-ws hook entries; a second merge adds none; No removes all 4 and writes none | scope 2, "in an opted-in project" |
| 6 | A crate one folder down gets a tmpfs build folder and leaves no `target/` on disk; a crate folder with its own `.cargo` config keeps the on-disk build and says why | scope 3 |
| 7 | `agent_ws.py new <id> --branch <task branch>` makes `../wt-<id>` on that branch, and `cleanup_task.py <ID>` on a Done, merged task removes the worktree, the branch, the tmpfs build folder and the lease | scope 4 |
| 8 | Negative: `cleanup_task.py` still removes nothing for an unmerged, dirty or untracked worktree with a lease, or while a process runs inside. A worktree with no lease behaves as before | scope 4 |
| 9 | The merge gate counts `python3 [<path>/]scripts/agent_ws.py run -- <test command>` as a test run (Debate, `## Questions Log`; T379 added to `AUTHORISED_TASKS`), and does not count `run -- echo pytest`, a quoted mention, another script or subcommand, or `run` without `--` | scope 1: using `run --` must not cost the task its test evidence |
| 10 | `docs/agent-ws.md`, `site/docs.html`, the installer's own messages and the PRD say 4 hooks (`RUNBOOK.md` keeps the v2.3.0 release record as written) and describe the note, the warning, the subfolder crate, the branch option, clean-up and the limits below | scope 5 |
| 11 | One real run shows a lease, a build folder on tmpfs and no `target/` on disk, from `new` to `cleanup_task.py` | "Done when" |

---

## Evaluation & Acceptance (How we know the agent worked correctly)

### Success Criteria (observable, pass/fail)

| # | Given (input/state) | Expect (output/behavior) | How it's checked |
|---|---------------------|--------------------------|------------------|
| 1 | A fixture repo with the crate in `rust/` | build folder on tmpfs, no `rust/target` | automated test |
| 2 | `git worktree add ../x` or `cargo test` sent to `hook-bash` | a warning in `additionalContext`, exit 0 | automated test |
| 3 | `echo "cargo build"`, `ls`, bad JSON | no output, exit 0 | automated test |
| 4 | A Done, merged task whose worktree has a lease | `cleanup_task.py` removes all four things | automated test |
| 5 | The same with an untracked file | nothing removed, exit 1 | automated test |
| 6 | A scratch run: `new`, `run -- cargo build`, merge, clean-up | lease, tmpfs folder, no `target/`, then all gone | real run |

### Verification Command (exact, runnable)

```bash
python3 -m pytest .claude/hooks/tests/test_agent_ws_t345.py .claude/hooks/tests/test_agent_ws_t379.py tests/test_cleanup_task.py tests/test_merge_settings_agent_ws_t353.py tests/test_agent_ws_no_proc_t353.py -q && sh tests/test_agent_ws_installer_t353.sh
```

### Evidence (filled by reviewer at Stage 4/5)

> **Moved.** Filled by the reviewer at Stage 4/5 in `tasks/TASK_REVIEW_T379.md`.

---

## Demonstration

> **Moved.** See `tasks/TASK_REVIEW_T379.md`.

---

## Approach

**Pattern reference**: `scripts/agent_ws.py` `cmd_hook_env` (hooks fail open, exit 0) and `.claude/hooks/lib/shell_data.py` (data in a command is not the command).

**Vital slice**: the opted-in session note, the warning, the subfolder crate and clean-up through the lease.
**Cut list**:
- No mention in `AGENTS.md` or `docs/claude-md/tracks.md`: the session note reaches every track, and T380 holds `tracks.md`
- Codex and Cursor get nothing: agent-ws is wired by Claude Code hooks only
- `hook-bash` reads plain command words only: a command built by a variable, `bash -c`, or a script is not seen
- A project that keeps an old edited `agent_ws.py` on Update gets no warning until it takes the new file (the entry ends in `|| true`)
- No workspace layout deeper than one folder; two or more crate folders share one target folder
- A test command written as `"$AGENT_WS_BIN" run --`, or with the script path quoted as a whole, is not counted as a test run

Reuse what exists: `new --branch` already takes the task branch name. `cleanup_task.py` calls the agent-ws removal rules for a leased worktree instead of copying them. The warning lives in `agent_ws.py` and is wired only by the overlay (`docs/prd/PRD_agent-ws.md` `## Out of scope`). The prototype `tasks/T379-agent-ws-subdir.patch` (by the ticket's author) is the start for AC 6.

---

## Edge Case Checklist

- [ ] `cargo --manifest-path` from outside the worktree skips its `.cargo/config.toml`: check and document
- [ ] Two or more crate folders share one target: document
- [ ] tmpfs use counts toward a memory cap such as a slice limit; builds outside the slice are uncapped: document
- [ ] Pointer file `.cargo/config.toml` is untracked: it must not make clean-up refuse, and must not be committed
- [ ] After a reboot the build folder is re-created by `run`
- [ ] Pin-test pre-flight: the `Pre-existing pin tests` row below is filled before work starts
- [ ] Stale references: grep for "three hooks" / "3 hooks" / "3 entries"

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `scripts/agent_ws.py` | subfolder crates, session note, `hook-bash` |
| `lib/agent-ws-hooks.json` | fourth entry, `PreToolUse` `Bash` |
| `lib/harness-update.sh`, `setup.sh` | messages and comments say 4 hooks |
| `scripts/cleanup_task.py` | leased worktree removed through agent-ws |
| `.claude/hooks/pre_bash_block_unsafe_merge.py` | `agent_ws.py run --` is a benign wrapper for test evidence |
| `docs/claude-md/pipeline-stages.md`, `templates/general-agent-template.md` | use `new` / `run --` when on |
| `docs/agent-ws.md`, `site/docs.html`, `docs/prd/PRD_agent-ws.md`, `PROJECT_SPEC.md` | docs and change log line |
| `.claude/hooks/tests/merge_gate_guard.py` | T379 may change the gate (AC 9) |
| `.claude/hooks/tests/test_agent_ws_t379.py` | new tests |
| Pre-existing pin tests | `test_agent_ws_t345.py` (hook-env stdout empty: repoint); `tests/test_merge_settings_agent_ws_t353.py` and `tests/test_agent_ws_installer_t353.sh` (3 entries: repoint to 4); `tests/test_site_changelog.py` (needs the new line); `test_agent_guide_dedup.py` and the memory budget tests (template edit) |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `docs/claude-md/tracks.md`, `lib/auto_mode.py`, `stop_auto_mode_check.py` | T380 holds them |
| `.claude/settings.json` | uncommitted local wiring in the main checkout, not this task's |

---

## Test Plan

Fixture repos in temp folders (as `test_agent_ws_t345.py`), subprocess calls to the real scripts, then a real run of the whole task life.

---

## Completion Checklist

- [ ] Implementation done
- [ ] Self-review: `Skill({ skill: "code-review" })` run
- [ ] Security review: `Skill({ skill: "security-review" })` run (Risk High)
- [ ] Full test suite passes

---

## Questions Log

- 2026-11-27 DEBATE should the merge gate count `python3 …agent_ws.py run -- <test command>` as a test run? → yes, as a benign wrapper, only `python3 [path/]scripts/agent_ws.py run -- <command>` (Advocate 1: yes, any path to agent_ws.py; Advocate 2: yes, only the relative scripts/agent_ws.py; Advocate 3: yes, a path ending scripts/agent_ws.py) ⚠ decided for you — please review
- 2026-11-27 DEBATE which run proves "Done when"? → the whole task life on a throwaway Rust fixture with the crate in rust/, the real-project run reported as not done (Advocate 1: fixture; Advocate 2: fixture; Advocate 3: fixture) ⚠ decided for you — please review

Report: `reports/question_T379_20261127T102005.html`
