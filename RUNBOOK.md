# RUNBOOK — Personal Agentic Claude (Supervisor harness)
**Last updated**: 2026-09-05

> Operational runbook: how to deploy, verify, and recover this service. Written/appended by the `release-plan` skill after Stage 5 verification, and kept current by whoever last touched the deploy path. This is the document an operator opens at 3am — every command must be copy-pasteable and every check must have a pass condition.

---

## Service Identity

- **Name**: Personal Agentic Claude — Supervisor agent harness (agents, skills, hooks, templates)
- **Repos** (T406): development in the private `thunderkds/easy-kit-dev` (remotes `github` and `origin`, after the owner's rename); installs and the plugin marketplace read the public `thunderkds/easy-kit`, which only the publish job writes
- **Deployment target**: Local developer machine (macOS, Linux, WSL) — per `PROJECT_SPEC.md:16`
- **Tech**: POSIX sh installer (`setup.sh`, `update.sh`, `lib/harness-fetch.sh`), Python 3 hooks under `.claude/hooks/`, Markdown agent/skill definitions
- **Owner / on-call**: hungnh1110@gmail.com

> **Distribution model (ADR-0001)**: there is no server and nothing to "deploy" in the usual sense.
> A release is **the state of `main` on GitHub**. Downstream repos consume it by cloning it into a
> temp dir and copying every `MANIFEST` path in (`setup.sh`), or by hash-comparing and selectively
> overwriting (`update.sh`). **Since T351/T406, pushing a `v*` tag IS the deploy**: the publish job turns it
> into one `easy-kit` commit. Pushing the dev repo's `main` publishes nothing to installs.
>
> **Public repo (T406, from T351)**: `easy-kit` holds only the tree that
> `python3 scripts/publish_mirror.py build` makes from `PUBLISH_MANIFEST` (the `MANIFEST` paths plus the
> installer, `scripts/` and plugin files; no `tasks/`, `memory/`, `tests/`, `site/`). How the mirror works
> for any project: `docs/claude-md/publish-mirror.md`.
> Pushing a `v*` tag to the dev repo runs `.github/workflows/publish-mirror.yml`, which adds one commit to
> `easy-kit` `main` (history kept, no force push). Only a `v*` tag whose commit is on `main` publishes.
> Setup (the owner's): an Environment `release` in the dev repo, limited to `v*` tags, holding the secret
> `EASY_KIT_RELEASE_TOKEN`: a fine-grained token for `easy-kit` only, with Contents: write and
> Workflows: write (the first release removes `easy-kit`'s old `.github/` files). Without the secret
> the job stops first and pushes nothing. Keep the secret in the Environment only (a repository secret
> would skip its rules), give the Environment a required reviewer, and add a tag ruleset so only the
> owner can create `v*` tags: the tag and on-main checks live in the tagged commit's own `publish-mirror.yml`,
> so they bind only a tag the owner made.

---

## Deploy Procedure

Ordered steps to ship a release. Commands copy-pasteable.

1. **Pre-deploy checks**
   ```sh
   git branch --show-current                 # must print: main
   git status --short                        # must be empty (see note below)
   python -m pytest .claude/hooks/tests/ -q  # must print "N passed", exit 0
   bash scripts/smoke-install.sh             # must print "smoke-install.sh: PASS", exit 0
   ```
   Check exit codes **without a pipe** — `cmd | tail` always exits 0 and will hide a red suite.
   Confirm every in-scope task shows `- [x]` in the Done section of `PROJECT_KANBAN.md` and has a
   filled `verify` row in its `tasks/TASK_REVIEW_Txxx.md`.

2. **Tag the release** (since T351, pushing this tag runs the release job, which publishes to `easy-kit`)
   ```sh
   git tag -a vX.Y.Z -m "release vX.Y.Z — <task IDs>"
   ```

3. **Publish** — push `main` first, then the tag. The tag push is the deploy (T406): installs see the
   change only after the `publish-mirror` run adds its commit to `easy-kit`.
   ```sh
   git push github main
   git push github vX.Y.Z
   gh run list --workflow publish-mirror.yml --commit "$(git rev-parse vX.Y.Z^{commit})" --json databaseId,status
   gh run watch --exit-status <databaseId from the line above>
   ```
   If the list is empty, the run has not started yet: wait a few seconds and list again. Never watch
   a run of another commit: it would pass for the old tree.
   **Pass condition**: the run ends `completed` with `success` (the Environment's reviewer approves it
   first). Do not start step 4 before that: it would test the OLD `easy-kit` tree and pass.

4. **Post-deploy health check** — install from the *published remote*, not a local path
   ```sh
   T=$(mktemp -d) && cd "$T" && git init -q . && git commit -q --allow-empty -m init
   curl -fsSL https://raw.githubusercontent.com/thunderkds/easy-kit/main/setup.sh | sh
   ```
   The installer takes no options. It shows a menu (`1) Install  2) Cancel`), the CLI menu
   (`1) Claude Code  2) Codex`), the project-type menu (`1) New project  2) Existing / legacy
   project`), then a plan ending `Proceed? [Y/n]`: in a terminal, press Enter at every prompt to accept
   the defaults (Install, the CLIs found on `PATH` — Claude Code if none — New project, Proceed).
   There is no packs question: every pack ships inactive in `packs/` (T116). To run the check with no terminal instead — it then prints and takes the same defaults —
   wrap the same line: `setsid -w sh -c '<the line above>' </dev/null`.
   **Pass condition**: installer exits 0 and prints `Setup complete`; then
   ```sh
   test -f .claude/harness-lock.json && \
   test ! -d .claude/hooks/tests && \
   grep -q "Complexity matrix in your role guide" templates/TASK_GUIDE_template.md && \
   grep -c '^| \*\*C[0-3]' .claude/agents/implementer.md          # must print 4
   ```
   all succeed (the `test ! -d` line fails the check if a release ships the kit's own test suite again). Then `rm -rf "$T"`.

5. **Plugin health check** — install the plugin from the *published remote* into a throwaway Claude
   config, so your own Claude Code setup is untouched (T241)
   ```sh
   P=$(mktemp -d) && export CLAUDE_CONFIG_DIR="$P"
   claude plugin marketplace add thunderkds/easy-kit
   claude plugin install easy-kit@easy-kit
   claude plugin list
   unset CLAUDE_CONFIG_DIR; rm -rf "$P"
   ```
   **Pass condition**: both commands exit 0, the install prints
   `✔ Successfully installed plugin: easy-kit@easy-kit (scope: user)`, and `claude plugin list` shows
   `easy-kit@easy-kit` with the version in `.claude-plugin/plugin.json`.

   **Plugin file copies (T243)**: `plugin/` is mostly links, but it holds real byte copies of
   `.claude-plugin/plugin.json`, `hooks/hooks.json` and `.claude-plugin/icon.png`, because the plugin
   directory reads none of them through a link. After you change a root copy (for example the version
   bump), copy it over: `cp .claude-plugin/plugin.json plugin/.claude-plugin/plugin.json` and
   `cp hooks/hooks.json plugin/hooks/hooks.json`. `tests/test_directory_prep.py` fails until you do.

---

## Rollback Procedure

> Since T351, installs read `easy-kit`. Reverting the dev repo's `main` or deleting a tag, as in the
> older entries below, changes nothing that installs read: do the release-repo reverse steps first.

- **Trigger conditions**
  - The health-check install exits non-zero, or `Setup complete` never prints.
  - The plugin health check fails.
  - A fresh install produces a tree missing MANIFEST paths, or `harness-lock.json` is absent.
  - The hook suite fails from a clean clone of the published `main`.
  - Any downstream repo reports `update.sh` overwriting a file it should have prompted about.
- **Reverse steps for the public repo (T406, from T351)** — installs read `easy-kit`, which only moves forward:
  1. Run the publish workflow on the last good tag: Actions → publish-mirror → Run workflow → "Use
     workflow from" → `vX.Y.(Z-1)`. It adds one commit to `easy-kit` `main` with that tag's tree. A tag
     older than the bad one is still on `main`, so the on-main check passes. This works only for a tag
     whose commit holds `.github/workflows/publish-mirror.yml`: every tag made before T406 merged
     (`v2.3.0` and older) has none, so for the first releases after T406 use step 2.
  2. Or revert in `easy-kit` itself: `git revert <release commit>` and a normal push. The very first
     release is the fresh `easy-kit`'s only commit: reverting it empties the repo and breaks every
     install, so fix forward with a new tag instead.
  3. Do not force-push `easy-kit`: installs and plugin caches may already hold its commits.
- **Reverse steps for the dev repo** (in order; they do not change what installs read)
  1. Move `main` back to the previous release tag and republish:
     ```sh
     git push github +<previous-tag>:main      # force-update main to the last good tag
     ```
     (A force push is the rollback here precisely because the "deployed artifact" is the branch tip.
     Prefer `git revert <merge-sha>` + a normal push if anyone else has already pulled.)
  2. Delete the bad tag so it cannot be installed by pin:
     ```sh
     git push github :refs/tags/vX.Y.Z && git tag -d vX.Y.Z
     ```
  3. Nothing to un-migrate: there is no database, no service, no state outside the consumer's repo.
- **Verify rollback**: re-run the §Deploy step-4 health check. Pass condition is the same, except
  the `templates/TASK_GUIDE_template.md` grep should match the **previous** release's content.

### v2.0.0 — additional rollback exposure (canon relocation)

v2.0.0 moves canon from `.claude/agents/` and `.claude/skills/` to plain root and leaves committed
**relative symlinks** behind. That changes what a rollback has to restore in a downstream repo:

- A v2 install replaced two real directories with symlinks. Rolling `main` back to `v1.1.0` and
  running an update (the one install command, action **Update**) does **not** automatically turn
  those symlinks back into directories — Update compares hashes per MANIFEST path, and a symlink is
  not a MANIFEST path.
- Recovery in an affected downstream repo is manual and must be done before re-running the v1
  installer: `rm .claude/agents .claude/skills` (they are symlinks — this removes the links, not
  the canon), then run the install command from the restored `main` inside the repo. If it shows the
  action menu, choose **Reinstall**; v1's `setup.sh` has no menu and reinstalls directly.
- **Check before you rollback**: `ls -l .claude/agents` in the downstream repo. A `->` in the
  output means the repo is on v2 layout and needs the manual step above.

> **Downstream repos already updated are NOT rolled back by any of this.** They hold real copied
> files. Recovery there is the one install command against the restored `main`, run inside the repo
> in a terminal, choosing **Update** — per-file, with the conflict prompt.

---

### v2.1.0 — online board mode (additional deploy and rollback notes)

- **Deploy is a PR, not a direct push** (installer-rework decision, 2026-09-12): `main` already carries
  ~400 untagged commits since `v2.0.0` that are live, so resetting `main` to `v2.0.0` is **not** a rollback
  for this release. Steps:
  1. `gh pr create --base main --head feat/online-board --title "v2.1.0: online board mode (Linear, experimental)"`
  2. The user merges the PR on GitHub (merge commit). Then `git fetch github && git checkout main && git pull --ff-only github main`.
  3. `git tag -a v2.1.0 -m "release v2.1.0 — T153–T161, T164" <merge-sha> && git push github v2.1.0`
  4. Health check: §Deploy step 4 (fresh `curl | sh` install from `main`), plus, inside that install:
     `test -f scripts/board_sync.py && test -f .claude/hooks/lib/board/linear.py && python3 scripts/board_sync.py pull; echo rc=$?`
     **Pass**: both files present; the pull prints `board mode is local (no board in .claude/board.json); nothing to pull`
     and `rc=0`; `ls .board .claude/board.json` → both absent (local mode makes no files, no network calls).
- **Rollback trigger**: the health check fails; or a local-mode project reports a changed merge gate, wake or spawn
  behaviour; or the spawn gate blocks a guide that has Requirement, Acceptance Criteria and Verification Command.
- **Rollback**: `git revert -m 1 <merge-sha>` on `main`, normal push (never force: others have pulled), then
  `git push github :refs/tags/v2.1.0 && git tag -d v2.1.0`. Re-run the health check against the reverted `main`.
- **Downstream exposure**: a project that turned board mode on keeps `.claude/board.json` and `.board/` after a
  rollback Update; with the board code gone they are inert. Deleting `.claude/board.json` returns it to local mode.
  `PROJECT_KANBAN.md` in such a project holds the board render; restore the last local copy from git if wanted.
- **Known limits shipped (release notes say so)**: Linear field names for setup, comments, Documents, issue/label
  create are unconfirmed against a live workspace; online `PROJECT_KANBAN.md` is still tracked (T162); a missing
  key reads "board unreachable" in pull moments (T163); `create` twice makes two issues.

### v2.3.0 — deploy, health check and rollback notes

- **What the push publishes.** `github/main` is already at `5a686858`: about 1,260 commits since `v2.2.0`
  (T345, T350, T352 among them) are live, untagged. This release pushes the last 39 local commits — merges
  `da038f57` (T347), `5054139f` (T354), `8b4d4085` (T353) and their board/memory commits — then tags the
  result `v2.3.0`. Not in scope: T321 (In Progress; only its board row is on `main`), T348, T349, T351.
- **Pre-deploy checks** (as §Deploy step 1), plus: T345 shows `- [x]` in Done (it waits in Ready for Review:
  the hook's close-out did not run, `tasks/TASK_REVIEW_T345.md` `Paused: done not moved`), and
  `tasks/TASK_REVIEW_T345.md`, `TASK_REVIEW_T347`, `TASK_REVIEW_T353`, `TASK_REVIEW_T354` (or `MINIMAL_LOG.md`)
  each hold a `verify` row reading `☑ pass`.
- **Smoke test, defined before the deploy** — §Deploy step 4 from the published `main`, no terminal
  (`setsid -w sh -c '<the curl line>' </dev/null`), then in the install:
  ```sh
  test ! -e scripts/agent_ws.py && ! grep -q '"agent_ws"' .claude/harness-lock.json   # T353: off by default
  test -f skills/release-plan/SKILL.md                                                 # T352 rename
  grep -c 'agent_ws.py' .claude/settings.json                                          # must print 0
  ```
  **Pass**: the §Deploy step-4 condition holds and all three lines succeed (the last prints `0`).
  Then the §Deploy step-5 plugin check; **pass** also needs `claude plugin list` to show version `2.3.0`.
- **Opt-in smoke (Linux, a terminal)**: in a second empty repo run the same `curl … | sh`, press Enter at
  every prompt except `y` at `Turn on parallel builds (agent-ws)? [y/N]`. **Pass**: `scripts/agent_ws.py`
  exists, `grep -c 'agent_ws.py hook-' .claude/settings.json` prints `3`, and the lock holds
  `"agent_ws": "on"`.
- **T406 note**: once T406 is merged, `v2.3.0` (or any later tag) reaches installs only through the
  `publish-mirror` job of §Deploy step 3; the dev-repo push and the tag deletion below no longer change
  what installs read (see §Rollback Procedure, public repo steps).
- **Deploy** (operator): `git checkout main && git merge --ff-only release/v2.3.0`, then §Deploy steps 2–3
  with `vX.Y.Z` = `v2.3.0` (`git tag -a v2.3.0 -m "release v2.3.0 — about 100 tasks since v2.2.0"`, `git push github main`,
  `git push github v2.3.0`).
- **Rollback trigger**: either smoke test fails; a project that answered No shows any `agent_ws` change; an
  Update of an existing install drops or duplicates kit hook entries; the plugin check fails.
- **Rollback** (never force: `main` was already public before this push): revert the merges this push
  added, newest first, then push and drop the tag:
  ```sh
  git revert --no-edit -m 1 8b4d4085 && git revert --no-edit -m 1 5054139f && git revert --no-edit -m 1 da038f57
  git push github main
  git push github :refs/tags/v2.3.0 && git tag -d v2.3.0
  ```
  Re-run the smoke test against the reverted `main`. **Downstream exposure**: a project that answered `y`
  keeps `scripts/agent_ws.py` and its 3 hook entries. After the rollback the merge no longer owns that
  form, so an Update keeps the entries as the user's and stops refreshing the script: remove them by hand,
  or Reinstall and answer `n` before the rollback.

## Deploying the landing site

**Deployed URL**: [`https://personal-agentic-claude.vercel.app/`](https://personal-agentic-claude.vercel.app/)
(verified live 2026-09-06 — HTTP 200, served HTML byte-identical to this repo's `site/index.html`).

**A push to `main` on GitHub deploys production automatically** (Vercel Git integration).
Observed 2026-09-25: `git push github tokenization-refactor:main` moved `main` `be1b10a..4639ea3`,
and seconds later the live URL served a page byte-identical to `main`'s `site/index.html` — with no
Vercel CLI involved (it is not installed on the pushing machine). Anything merged to `main` is
therefore public at once. **That path has no preview step**: nothing is staged before production.
To get a preview, push a non-`main` branch — Vercel builds a preview per branch *if* the
integration's defaults are on (confirm in the Vercel dashboard; not verified here).

Separate from the harness's own release above: this deploys `site/index.html` (the public marketing
page) to Vercel. Config lives in `vercel.json` at the repo root; it declares `site` as the
**output directory only** and sets no build/install/framework command — this is a static-file
deploy, not a framework build.

**Scope of what gets published**: only the contents of `site/` (currently `site/index.html`, `site/docs.html` and `site/theme.css`) are
served. `vercel.json`'s `outputDirectory` is the one thing standing between this deploy and
publishing the whole repo root — `memory/`, `tasks/`, `PROJECT_KANBAN*.md` and every other
project-management file stay off the public URL because they are outside `site/`, not because
Vercel is trusted to guess correctly.

**Scope of what gets uploaded is a separate question, and `outputDirectory` does not answer it.**
**On the automatic Git path, whether `.vercelignore` limits what Vercel keeps is not established.**
Vercel builds from its own clone of the GitHub repository. Its docs say the *built-in* default
exclusions (`.git`, `.env.local`, …) apply only to CLI deployments
([build features](https://vercel.com/docs/builds/build-features#ignored-files-and-folders)); the
[`.vercelignore` page](https://vercel.com/docs/deployments/vercel-ignore) does not say whether it is
applied to Git deployments. Check it on a real deployment: open the deployment in the Vercel
dashboard and append `/_src` to its URL (Source view, team-only) — if `memory/` or `tasks/` appear
there, the repository's full contents are retained by Vercel on every push to `main`. Either way
only `site/` is served. If they appear, the operator may disconnect the Git integration or accept
it — this file does not choose.
For the manual CLI route below, the Vercel CLI transmits the project source tree to Vercel's build infrastructure on every deploy;
`outputDirectory` governs only what is *served* from the result. Without `.vercelignore`, this
repo's `memory/` (project decisions, learnings, event traces), `tasks/`, and `docs/` would be sent
to a third party and retained there on every `vercel` invocation — never at a public URL, but off
this machine all the same. `.vercelignore` is therefore an **allowlist**: it denies everything with
a bare `*` and re-admits only `site/` and `vercel.json`. A denylist was rejected because it fails
open the first time anyone adds a directory. `tests/test_vercel_config.py` asserts the allowlist
form and asserts that `memory/`, `tasks/`, `docs/`, and `PROJECT_KANBAN*` are never re-admitted.

**Manual / rollback route.** The commands below are not the normal path — a push to `main` already
deploys. They are for a deliberate hand-run deploy or a rollback, from a terminal with the Vercel CLI
installed and authenticated.

1. **One-time link** (per machine, per project) — associates this repo with a Vercel project:
   ```sh
   vercel link
   ```

2. **Preview deploy** — ships a throwaway preview URL, does not touch production:
   ```sh
   vercel
   ```
   Open the printed preview URL and confirm it renders the same content as local `site/index.html`.

3. **Production deploy**:
   ```sh
   vercel --prod
   ```

4. **Verify the deploy served the current page**:
   ```sh
   curl -s <production-url> | grep -q "$(grep -m1 '<title>' site/index.html)" && echo "MATCH"
   ```
   `MATCH` means the served page contains the same `<title>` as the local file. For a stronger
   check, diff the full response against `site/index.html` directly.

**Rollback** — promote the previous deployment instead of re-deploying an old commit:
```sh
vercel ls                          # list deployments, newest first
vercel promote <previous-deployment-url>
```
This re-points production at the last known-good deployment without a new build. Re-run the step-4
verification against the production URL afterward.

No Vercel token, project ID, or org ID is stored in this file or in `vercel.json` — the CLI reads
those from its own local auth state (`vercel login` / `.vercel/` created by `vercel link`, which is
gitignored).

---

## Health Checks & Dashboards

| Check | Command / URL | Pass condition |
|-------|---------------|----------------|
| Suite green | `python -m pytest .claude/hooks/tests/ -q` | `N passed`, exit 0, no pipe |
| Install smoke | `bash scripts/smoke-install.sh` | `smoke-install.sh: PASS`, exit 0 |
| Fresh install from remote | §Deploy step 4 | exits 0, `Setup complete`, lock file written |
| Pointer integrity | `grep -rn 'matrix in \`.claude/agents/general-agent-template.md\`' <install>` | only hit is `RETIRED_CLAUSE` in the test file |

- **Dashboards**: none — no runtime service exists.

---

## Common Failure Modes & Remediation

| Symptom | Likely cause | Remediation |
|---------|-------------|-------------|
| `curl \| sh` install prints "No local checkout detected" then works | Expected — `setup.sh` bootstraps a full clone because `$0` has no file location under a pipe (T038) | None; informational |
| Install fails at clone | Network, or `SUPERVISOR_REPO` points at a bad URL | Re-run with an explicit `SUPERVISOR_REPO=<url>` |
| An update exits 2 with "conflict(s) could not be resolved" | Ran with no terminal over locally-customized files (no terminal = Update, every edit kept) | Re-run the install command in a real terminal, choose **Update**, and resolve per file |
| A fix to `CLAUDE.md` doesn't reach a project | `update.sh` (T110) delivers `CLAUDE.md` from the same source (`CLAUDE.md` or `CLAUDE_LEGACY.md`) the project was installed with, recorded as `claude_md_source` in `.claude/harness-lock.json`. It overwrites only when the project's `CLAUDE.md` is unedited since install; an edited `CLAUDE.md` goes through the same conflict prompt (`[o]/[s]/[v]`) as any other file | If prompted, `[v]iew` the diff and `[o]verwrite` to take the fix, or `[s]kip` to keep your edits and merge by hand |
| `setup.sh`/`update.sh` exits 2 and prints a `"hooks"` block | `.claude/settings.json` is invalid JSON or a symlink, or `python3` is not on `PATH` (every kit hook runs as `python3 …`) | Fix the JSON / replace the symlink with a real file / install `python3`, then re-run. The file is left byte-identical, so the printed block can also be pasted in by hand |
| `*.bak-*` files or folders (e.g. `CLAUDE.md.bak-3f2a9c1`, `templates.bak-20261008/`, `.bak-3f2a9c1.1`) appear after install, Reinstall, or an Update `[o]verwrite` | The project had those paths with different content; the kit moved them aside instead of overwriting them (T112), and named each one in a `[warn]` line. The suffix is the kit commit being replaced (`kit_commit` in `.claude/harness-lock.json`), or the date when none was recorded — a first install, or a lock from before T137; a taken name gets `.1`, `.2`, … (T137). That commit is the kit of the last run, not the version your edit started from: the lock moves on even after a `[s]kip`, so after a `[s]kip` a later backup of that file carries the newer name (T141) | Compare each backup with the kit's copy and merge what you need by hand, then delete the backup. If `.claude/hooks.bak-*` appears, repoint any of your own hook entries in `.claude/settings.json` at it |
| Merge blocked: "Tasks still In Progress" | The pipeline gate reads `PROJECT_KANBAN.md` in the **current checkout** before the merge runs | Close the row to Done in a **separate** tool call, on the branch being merged, then merge |

---

## On-Call / Escalation

1. **First responder**: hungnh1110@gmail.com (single-maintainer project)
2. **Escalate to**: n/a — if the harness is broken, downstream repos keep working on their installed copies; there is no outage
3. **Comms**: commit message + `memory/decisions.md` entry

---

## Release Log

| Version / Tag | Date | Scope (Task IDs) | Deployer | Approved (by / when / answer) | Outcome |
|---------------|------|------------------|----------|-------------------------------|---------|
| v1.0.0 | 2026-08-15 | T070 (first tagged release; codifies the state of `main` at `238421c`) | hungnh1110@gmail.com | — | _pending operator execution_ |
| v1.1.0 | 2026-08-21 | T083, T084, T085, T087, T088 — public landing site, Vercel deploy config, README 477→55, site reference content, PACK.md flag fix | hungnh1110@gmail.com | — | _pending operator execution — site deploy not yet run_ |
| v2.0.0 | 2026-09-05 | **BREAKING.** T086, T089, T090–T104 — canon relocated to plain root (`agents/`, `skills/`) with `.claude/*` kept as committed relative symlinks (T096, DDR-0007); per-harness install projection and `setup.sh --harness codex|claude` (T097/T098); provider adapters `AGENTS.md` + `.cursor/rules/agent-base.mdc` (T090/T091); merge-gate and quoted-span hook fixes (T094/T095/T099); Response Standard inlined into `CLAUDE.md` (T100/T103); docs and baseline reconciliation (T101/T102); site names the shipping version (T104) | hungnh1110@gmail.com | **Deployed 2026-09-05.** `main` fast-forwarded `a586000` → `b6ef559` (0 divergent commits, clean FF — this is the first release to actually reverse the 2026-08-25 v2/main freeze; `main` is now the v2.0.0 codebase). Tagged `v2.0.0`, pushed `main` + tag. Health check PASS: fresh `curl \| — | sh` install from the published `main` exited 0, printed `Setup complete`, and all three post-install assertions held (`harness-lock.json` present, `TASK_GUIDE_template.md` complexity-matrix reference found, `agents/backend.md` has 4 complexity rows) |
| v2.1.0 | 2026-10-19 | T153, T154, T155, T156, T157, T158, T159, T160, T161, T164 — online board mode (Linear first, opt-in at setup, experimental): board-ID config, `board_sync.py` pull/push/flush/decide/init/create/update/triage, outbox, pull moments, my-task merge-gate filters, Decision Log, spawn gate blocks an incomplete guide. Not in scope: T162, T163 (Todo) | hungnh1110@gmail.com | hungnh1110@gmail.com / 2026-10-19 / "Approve v2.1.0 @ d632579 (Recommended)" — approved for branch `feat/online-board` @ `d632579`, tag to go on the PR merge commit; release-metadata commit `689f602` adds only RUNBOOK.md and the site version label | _pending operator execution — PR to main not yet merged_ |
| v2.2.0 | 2026-10-27 | T178, T179, T180, T181, T182 — two tracks (minimal: Supervisor codes + Decision record; extended: the pipeline), Debate in auto mode, `[auto]` with a final report and an auto-mode Stop hook, auto `/verify` by a Stop hook with a protected run record, README + site describe them; also T165–T168 (scan-first site, skill flow, no sideways tables, MCPs section), T169 (Writing Principles), T170 (`resolve-question`), T173 (`AGENTS.md` primary, `CLAUDE.md` = `@AGENTS.md`), T174 (Update overwrite/keep-all + `.claude/update-log.md`), T175 (kit-arms experiment fixture), T183 (subagent frontmatter), T185 + T187 (site Settings tool: Build and Check modes; T184 closed, will not do). Doctrine label 1.17 → 1.18. Not in scope: T176, T177 (report-only, on their branches), T186 (Todo) | hungnh1110@gmail.com | hungnh1110@gmail.com / 2026-10-28 / "Approve v2.2.0 @ 45b6957 (Recommended)" — approved for branch `release/v2.2.0` @ `45b6957` (an earlier approval of `99d55be` lapsed when GitHub `main` moved); this release-metadata commit adds only this row's approval and outcome; tag `v2.2.0` goes on it | **Deployed 2026-10-28.** `main` fast-forwarded to `45b6957` plus this metadata commit; tagged `v2.2.0`; pushed `main` + tag (`8048c7a..d645990`). **Health check PASS** (2026-10-28): fresh `curl … | sh` install from published `main` into an empty repo, exit 0, `Setup complete`; `harness-lock.json` present (`kit_commit: d645990`), no `.claude/hooks/tests`, template grep ok, `backend.md` 4 complexity rows; new `stop_auto_verify.py` + `stop_auto_mode_check.py` shipped and wired; `AGENTS.md` `Version: 1.18` |
| v2.3.0 | 2026-11-25 | about 100 tasks since v2.2.0 ( full list: `site/docs.html#changelog`, Unreleased). Largest: `[admin]` / `[ticket]` / `[stop]` session tags; auto verify for every task and auto close-out; the merge gate counts only hook-written verify rows and a finished fresh reviewer (DDR-0011); the Claude Code plugin and `/easy-kit:init`; the story landing page; self-review; agent-ws worktrees and tmpfs build folders (T345) as an opt-in installer choice (T353); the Stage 5 skill is now `release-plan` (T352). Not in scope: T321, T348, T349, T351 (open) | operator (yours) | _pending — production approval not yet recorded for v2.3.0 @ `f8d2ae18` (main; no tag yet)_ | _pending operator execution_ |
| v2.4.0 (proposed) | 2026-11-27 | T348 (merge `f6393082`): `[admin]` works up to 3 ready tickets at once, a paused ticket no longer stops the session, the loop ends with a session report. Also unreleased since the v2.3.0 metadata commit `7494ae80`: T206, T247, T253, T254, T304, T316, T318, T321, T324, T346, T355, T363–T377 as marked Done on the board. Changelog — Features: T348, T355, T371, T377. Fixes: the others. Rollback of T348: `git revert -m 1 f6393082`, then rerun its Verification Command. Smoke test after deploy: the Post-deploy health check above, then `grep -c 'up to 3 ready' docs/claude-md/tracks.md` in the fresh install prints `1` or more | operator (yours) | — (not asked: plan only under `[admin]`) | **NO-GO**: no production approval; v2.3.0 is still pending; `main` is not pushed |
| v3.0.0 | 2026-12-16 | **BREAKING.** T414: the four role agents (`backend-developer`, `frontend-developer`, `common-infrastructure`, `qa-expert`) are replaced by `implementer` and `reviewer`; a spawn by an old name (`easy-kit:backend-developer`, ...) no longer resolves. Also: T413 Claude Code upkeep and the Interrupt trace; T415 full automation, in four sub-tickets (board rows on `main`): the gate judges only its own ticket and allows the update merge of the default branch into the ticket branch; a test-only change gets a real verify verdict; `scripts/merge_keep_both.py` resolves board and learnings conflicts; Debate calls are filed by Task ID; T419 `scripts/project_readiness.py` at Stage 1; T420 `scripts/ticket_model.py`, a Model field per ticket; T418 a guide's file list is a starting guess; T417 `REVIEW.md`; T421 rule A refuses an unreadable pull, or push to the default branch; T416 rejected (DDR-0012). Supersedes the v2.4.0 proposal (its tasks are included). | hungnh1110@gmail.com | — | _pending operator execution_ |
