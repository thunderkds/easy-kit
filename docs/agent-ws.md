# agent-ws — worktrees and build folders for many agents (T345)

`scripts/agent_ws.py` gives each agent or session its own git worktree beside the repo. A Rust
worktree builds into a private folder in RAM (tmpfs), so parallel builds do not freeze the disk.
It removes worktrees only when no work can be lost. Linux only; needs git 2.31 or newer.

It is off unless a project turns it on. The installer asks on Install and Reinstall (T353):
`Turn on parallel builds (agent-ws)? [y/N]` (Linux only). A yes copies `scripts/agent_ws.py` into
the project and adds its four hooks to the project's `.claude/settings.json`; the lock remembers
the answer, and Update keeps it. Reinstall and answer `n` to turn it off: the four hooks leave `.claude/settings.json`, and
`scripts/agent_ws.py` stays on disk as your own file (the lock stops tracking it); delete it if you
like. Users read the short
version at `site/docs.html#parallel-builds`.

## Commands

```bash
python3 scripts/agent_ws.py new <name>          # ../wt-<name> on branch agent-ws/<name>; prints the path
python3 scripts/agent_ws.py new t123 --branch fix/t123-slug   # ../wt-t123 on the task's own branch
python3 scripts/agent_ws.py run -- cargo test   # nice -n 19; this worktree's own build folder
python3 scripts/agent_ws.py rm <name|path>      # refuses on unmerged, dirty, untracked, or a live process
python3 scripts/agent_ws.py gc [--dry-run]      # removes worktrees whose owner session is gone
```

- **Build folder.** A worktree with `Cargo.toml` at its root, or one folder down (`rust/Cargo.toml`), gets
  `<mount>/agent-ws-<uid>/<repo id>/<name>-<token>/` on the first tmpfs of `/dev/shm`, `/tmp` that
  has 4 GB free. Its `.cargo/config.toml` (untracked, written by `new`) sets only
  `[build] target-dir`; cargo still reads `~/.cargo/config.toml` for everything else. No fit
  tmpfs, or a repo that tracks `.cargo/config.toml`: the worktree keeps an on-disk `target/`. A crate folder one down with its own `.cargo` config also keeps the on-disk build, and so does a repo whose `.cargo` is a symlink. For one crate folder down, the on-disk folder of `run` is `<crate>/target`, unless the project's own config names one (below).
- **Lost on reboot.** The tmpfs folder is RAM. The next `agent-ws run` or session start
  re-creates it empty, so the first build is cold.
- **Full tmpfs.** A build that fills tmpfs fails with cargo's own error. The 4 GB check at `new`
  is the only guard. `gc --dry-run` prints how much the repo's build folders hold.
- **Build slots (off by default).** Set `AGENT_BUILD_SLOTS=N` to let at most N `agent-ws run`
  commands run at once across all sessions. A nested `agent-ws run` skips the queue. On the
  measured machine the queue made builds slower and did not stop the freeze (T345 R6–R9), so leave
  it off unless RAM is the limit.
- **CARGO_TARGET_DIR.** `agent-ws run` sets it to the worktree's own folder. A plain `cargo`
  with `CARGO_TARGET_DIR` set in your shell ignores the worktree's folder: `new` warns.
  `run` wins over a `target-dir` in a cargo config too, so two worktrees never share a folder.
  One case differs, when the worktree has no tmpfs folder: `run` uses the project's own
  `target-dir` if it resolves inside the worktree and holds no tracked file. The folder must also
  be outside every submodule and other git repository, and either not exist yet or carry the
  `CACHEDIR.TAG` file that cargo writes into a folder it makes. A folder you made yourself is
  refused, even when empty: `cargo clean` would delete its files. `run` then says why on stderr
  and uses `<crate>/target`. It reads the configs as cargo does, from the folder you start `run`
  in up to the worktree root. Start `run` in the crate folder for a crate that names its own
  folder: from the root, cargo does not read its config. This needs Python 3.11 or later. On an older
  Python `run` says on stderr that it did not read the `target-dir`, and uses the worktree's own
  folder.
- **Git variables.** `GIT_DIR`, `GIT_COMMON_DIR`, `GIT_WORK_TREE` and the other variables that
  point git at another repository are ignored: agent-ws asks about the folder you call it from. The
  command behind `run --` still receives them. `scripts/cleanup_task.py` run on its own does read
  them.
- **Leases.** `new` writes `<git common dir>/agent-ws/leases/<name>.json` with the owner process.
  `gc` removes a worktree only when that process is gone and `rm` would allow it. A worktree made
  by plain `git worktree add` has no lease, and `gc` never touches it.

## In a task (T379)

- **Session note.** At session start, `hook-env` tells the session to use `new` and `run --`, and
  gives the script's path.
- **Warning.** `hook-bash` (PreToolUse, Bash) adds a note when a command runs `git worktree add`, or
  a cargo `build`, `check`, `clippy`, `run`, `test`, `bench`, `doc`, `rustc` or `nextest` outside
  `run`. It never blocks. It reads plain command words only: a command built by a variable,
  `bash -c`, a script, backticks, or a wrapper option that takes a value (`env -u X cargo build`,
  `sudo -u me cargo build`) is not seen. A `;` inside a comment can cause a needless warning.
- **Test evidence.** The merge gate counts `python3 scripts/agent_ws.py run -- <test command>` (a
  relative or absolute path that ends in `scripts/agent_ws.py`) as a test run. It does not count
  `"$AGENT_WS_BIN" run`, a path quoted as a whole, or `run` without `--`. Prefer the relative path from the
  worktree root: the event trace then files the run under the worktree's task.
- **Clean-up.** `python3 scripts/cleanup_task.py <ID>` removes a leased worktree by the `rm` rules,
  with its branch, tmpfs build folder and lease.
- **Never commit** the `.cargo/config.toml` that `new` wrote: it holds a path on this machine.

## Limits of the build folder

- Run cargo with the working directory inside the worktree. Cargo reads `.cargo/config.toml` from
  the working directory and its parents, not from `--manifest-path`: a call from outside the
  worktree builds on disk. `run` also sets `CARGO_TARGET_DIR`, but only from inside the worktree.
- Two or more crate folders in one worktree share one target folder.
- Only the root and one folder down are searched for `Cargo.toml`. A root crate wins.
- tmpfs use is RAM. It counts toward a memory cap of the process that writes it, such as a
  `systemd` slice limit. A build started outside that slice has no cap.
- The `hook-bash` entry ends in `|| true`: Python exits 2 for a missing file, and exit 2 from a
  PreToolUse hook blocks the call. So a missing or old script means no warning, never a block.

## How the installer wires it (T353)

The installer passes `lib/agent-ws-hooks.json` to `lib/merge-settings.py` as an overlay, only when
the lock says `"agent_ws": "on"`. The merge owns an entry whose command names exactly
`"$CLAUDE_PROJECT_DIR"/scripts/agent_ws.py`: it keeps it on every run, drops it when the overlay is
not passed (the project answered No), and drops it when `scripts/agent_ws.py` is missing, so
`claude --worktree` never calls a script that is not there. A teammate who clones an opted-in
project gets the hooks too. agent-ws is tested on Linux only. On macOS it is untested: with no
`/proc` it finds no tmpfs (builds on disk) and cannot see a process inside a worktree before `rm`.
Native Windows is not supported (`fcntl`).

## Turn on the Claude Code hooks by hand (this repo, or a project installed before T353)

With these, `claude --worktree` and Agent `isolation: "worktree"` get an agent-ws worktree, and every
session gets `AGENT_WS_BIN` (the script path) in its Bash environment. Put this in the project's
`.claude/settings.local.json` (merge with what is there). Replace `/path/to/easy-kit` with the
absolute path of this repo; inside this repo you can use `"$CLAUDE_PROJECT_DIR"`.

```json
{
  "hooks": {
    "WorktreeCreate": [{"hooks": [{"type": "command", "command": "python3 /path/to/easy-kit/scripts/agent_ws.py hook-create"}]}],
    "WorktreeRemove": [{"hooks": [{"type": "command", "command": "python3 /path/to/easy-kit/scripts/agent_ws.py hook-remove"}]}],
    "SessionStart": [{"hooks": [{"type": "command", "command": "python3 /path/to/easy-kit/scripts/agent_ws.py hook-env"}]}],
    "PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "python3 /path/to/easy-kit/scripts/agent_ws.py hook-bash || true"}]}]
  }
}
```

Restart Claude Code after the edit. To turn it off, delete the four entries. Do not also answer
yes in the installer: the installer warns when `settings.local.json` already wires `agent_ws.py`,
because each hook would run twice. Claude Code does not
run `WorktreeRemove` when a subagent finishes and keeps its worktree, so run `agent-ws gc` now and
then.
