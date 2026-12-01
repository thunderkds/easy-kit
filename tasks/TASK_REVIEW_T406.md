# TASK_REVIEW — T406: Clean product mirror per project (private dev repo + public code-only repo)

> Sibling of `tasks/TASK_GUIDE_T406.md`. Branch `feat/t406-publish-mirror`.

## Implementation notes (Supervisor, [ticket])

- Start point: the hooks refuse `git merge main` and `git rebase main` in `[ticket]` mode, so the branch
  starts from `main` with the diff of `docs/t351-release-repo` applied as one commit (`b2773180`). The
  T351 content is kept; its history is not. One `ci.yml` conflict (next to T396's step) kept both steps.
- Decision — manifest: a NEW file `PUBLISH_MANIFEST`, not `MANIFEST`. `MANIFEST` stays easy-kit's install
  list (`setup.sh` reads it in the kit clone); `PUBLISH_MANIFEST` is per project. easy-kit's
  `PUBLISH_MANIFEST` reads `MANIFEST` through `@include MANIFEST`, so the install list has one source.
- Decision — builder in Python (`scripts/publish_mirror.py`), replacing T351's `scripts/build_release.sh`:
  the generic rules (deny zones, includes, tracked-only, link checks) are short and testable in Python.
  The kit already needs `python3` for its hooks.
- Decision — per-project settings live in the manifest (`@repo`, `@trigger tag|main`, `@secret`), each
  validated by a strict pattern before it is written into YAML. The workflow is generated from
  `templates/publish-mirror.yml`; `setup.sh` (install, reinstall, update) regenerates it only where
  `PUBLISH_MANIFEST` exists.
- Decision — only git-tracked files publish. This closes T351 R3-1's local-build residue (an untracked
  file under a shipped folder).
- easy-kit's published tree vs T351's: identical except the whole top-level `scripts/` folder, which was
  already published through `plugin/scripts` (T351 kept `scripts` as a link-target-only root).
- Install defaults already point at `thunderkds/easy-kit` (`setup.sh:50`, `update.sh:10`, README install
  lines, `.claude-plugin/marketplace.json` `source: ./plugin`): no change needed.
- T351 follow-ups: R3-1 fixed (a link into a `!` path fails the build; test
  `test_a_link_to_an_excluded_folder_fails_the_build`); R3-2 fixed in `RUNBOOK.md` (step 3 waits for the
  publish run; rollback step 1 needs a tag that holds `publish-mirror.yml`; first release: fix forward;
  v2.3.0 note); R3-3 fixed (`base64 | tr -d '\n'` in the test and the workflow).
- Test order: the T351 shell suite existed first; `tests/test_t406_publish_mirror.py` was written after
  the first draft of `publish_mirror.py`. To make up for that, each guard was broken on purpose and the
  suite run (Negative cases row).
- Not done in this session: the session state file under `.claude/hooks/.state/active_task.d/` (write
  refused by the permission classifier), so hook trace attribution may be missing for this session.

## Owner-only steps (not done by the session)

1. Rename `thunderkds/easy-kit` (the current dev repo) to `thunderkds/easy-kit-dev` and make it private.
2. Create a fresh, empty public repo `thunderkds/easy-kit`.
3. In `easy-kit-dev`, create the `release` Environment (`v*` tags only, a required reviewer).
4. Add the Environment secret `EASY_KIT_RELEASE_TOKEN`: fine-grained, `easy-kit` only, Contents and
   Workflows write.
5. Update local remotes (`github`, `origin`) to `easy-kit-dev`, then push a `v*` tag on `main`.

Do steps 2 to 5 back to back. After step 1, GitHub redirects `easy-kit` to `easy-kit-dev`. Step 2 ends
that redirect, and installs read an empty repo until the first publish adds its commit. Existing plugin
users hold the old `easy-kit` history; the new history is unrelated, so they may need
`claude plugin marketplace remove easy-kit` then `add thunderkds/easy-kit` (not tested here).

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `tests/test_t406_publish_mirror.py` (AC1 off by default, AC2 exact tree, AC3 dev records and links, AC4 workflow settings, kit workflow current): `28 passed in 1.88s`. `tests/test_t406_kit_release.sh` (from T351; AC5 install equality, publish step, empty public repo, setup.sh wiring): `23 passed, 0 failed` |
| Verification command run | ☑ pass | `python3 scripts/publish_mirror.py build <out>` on easy-kit: `wrote … (361 files) for thunderkds/easy-kit`, no links in the tree, no `.claude/hooks/tests`; `python3 scripts/publish_mirror.py workflow`: `wrote .github/workflows/publish-mirror.yml (thunderkds/easy-kit, trigger tag, secret EASY_KIT_RELEASE_TOKEN)` |
| Negative cases hold | ☑ pass | Each guard broken in `scripts/publish_mirror.py`, then the pytest file run (file restored after each): link target unchecked `6 failed`; link target rules unchecked `5 failed`; exclusions ignored `4 failed`; deny zones ignored `1 failed`; untracked files shipped `1 failed`; link loop ignored `1 failed`; secret name unchecked `1 failed` |
| verify | ☐ pass / ☐ fail / ☐ N/A | |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | Reviewed the 14 files of `main...e025b211` and their direct readers only: `scripts/publish_mirror.py`, `templates/publish-mirror.yml`, `PUBLISH_MANIFEST`/`MANIFEST`, `setup.sh` (`refresh_publish_mirror`), `ci.yml`, RUNBOOK, docs. Ran the two guide commands (`28 passed`; `23 passed, 0 failed`) plus the suites that read `setup.sh`/`MANIFEST`/docs: `test_manifest_exclusions.sh` 8, `test_setup.sh` 21, `test_update.sh` 38, `test_install_update_smoke.sh` 9, `test_harness_projection.sh` 41, `test_shellcheck_clean.sh`, `test_ci_wires_shell_suites.py` 5, `test_docs_match_installer.py` 6, `test_runbook_plugin_check.py` 4, `test_readme_slim.py` 5: all pass. Hostile runs in a scratch folder only; nothing pushed. Verdict in Review round 1: FAIL (one P1) |
| Full smoke suite still green (no regression) | ☐ pass / ☐ fail | |
| **Companion score (easy-verifier)** | ☑ N/A | not run (optional) |
| **UI: Visual regression (diff or verdict pasted)** | ☑ N/A | no UI component |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ N/A | no UI component |
| **UI: Responsiveness at target viewports** | ☑ N/A | no UI component |

---

## Demonstration

**BEFORE** (2026-12-01T02:05:03Z, `main` at `08c14136`): `main: no PUBLISH_MANIFEST`, `main: no
scripts/publish_mirror.py`, `main: no templates/publish-mirror.yml`, `main: no
.github/workflows/publish-mirror.yml`; `git show main:setup.sh | grep -c publish_mirror` → `0`.

**AFTER**: `python3 scripts/publish_mirror.py build` writes the 361-file easy-kit tree;
`tests/test_t406_publish_mirror.py` 28 passed; `tests/test_t406_kit_release.sh` 23 passed.

**DELTA**: any kit project can list its public paths in `PUBLISH_MANIFEST` and get a workflow that
publishes only those paths to a public repo, one commit per release; easy-kit is set up as the first user.

**WITNESS**: Supervisor session, 2026-12-01; the Stage 4 reviewer (fresh context) below.

---

## Review round 1

Reviewer: fresh context, commit `e025b2113a8ca75a7b6606655701c3dcf736e1dd`, Risk High (`code-review` and `security-review` applied to the diff, bounded to its blast radius).

**Verdict: FAIL** — one P1 (an exclusion that silently fails open), two P2. The guide's AC2 and AC3 hold for the tested shapes, but the guide's own documented manifest format can leak a path that a `!` line names.

### Acceptance Criteria check

| AC | Result | Evidence |
|----|--------|----------|
| 1 manifest, on/off | pass | `test_without_manifest_the_mirror_is_off_and_nothing_is_written`; `setup.sh` `refresh_publish_mirror` returns at once without `PUBLISH_MANIFEST` |
| 2 exactly the manifest paths, one commit | pass with F1/F3 | `test_the_published_tree_equals_the_manifest_list`; real build writes 363 files, 0 links, no `tasks/ memory/ tests/ site/`, no personal address or key pattern. F1 and F3 are cases where the tree is not the manifest |
| 3 dev records and links | pass for the tested shapes | deny zones and links to `tasks/`, `.claude/`, `.git`, outside files, loops, `!` folders all fail the build. F1 shows a `!` exclusion that does not apply |
| 4 token only in the publish job, never printed, fails closed | pass | token is in `env` of two steps only; header masked with `::add-mask::`; clone and push use `-c http.extraheader` (not `clone -c`, so nothing lands in `.git/config`); empty secret or repo exits 1 before checkout |
| 5 easy-kit first user, install equality | pass | `23 passed, 0 failed`; defaults already point at `thunderkds/easy-kit` |
| 6 docs | pass with F1 and F2 | `docs/claude-md/publish-mirror.md`, RUNBOOK. Doc example is wrong (F1); verify step is racy (F2) |
| 7 R3-1, R3-2 | pass | link into a `!` path fails (`test_a_link_to_an_excluded_folder_fails_the_build`); RUNBOOK step 3 waits for the run |

### Findings

**F1 — P1 — a `!` line with a trailing comment or a second field excludes nothing (fail-open leak).**
`scripts/publish_mirror.py:84-85` stores the whole text after `!` as the path (`check_path(line[1:].strip(), …)`), while a root line uses field 1 (`line.split()[0]`, line 87). So `!src/internal   # leave this out` becomes the path `src/internal   # leave this out`, which matches no file, and `src/internal/` ships. No error, no warning. The same happens to a `!path codex=…` line in an `@include`d file, which the docs call "field 1 of each line". The documented example in `docs/claude-md/publish-mirror.md:25` (`!src/internal                     # leave this path, and everything under it, out`) is the trigger: the owner who copies it and drops the other (erroring) inline comments leaks the folder. The tests never cover a `!` line with a comment.
Repro (scratch repo with tracked `src/app.py`, `src/internal/s.txt`):
```
printf '@repo acme/pub\nsrc\n!src/internal   # leave this out\n' > PUBLISH_MANIFEST
python3 scripts/publish_mirror.py build out     # rc=0, out/src/internal/s.txt is written
```
Fix: take field 1 for `!` lines too (`line[1:].split()[0]`), or refuse any `!` line with more than one field, and refuse inline `#`. Fix the doc example, and add tests for `!path   # comment` and `!path codex=x`.

**F2 — P2 — RUNBOOK deploy step 3 can pass on the previous run.**
`RUNBOOK.md:63` watches `gh run list … --limit 1`. Right after `git push github vX.Y.Z`, GitHub may not have created the new run yet, so the command returns the last finished run; `gh run watch --exit-status` then ends at once with success. Step 4 then installs the OLD tree and passes, the exact case the note under it warns about. Fix: filter by the tag (`--branch vX.Y.Z --event push`) and wait until a run for that commit exists (`--commit "$(git rev-parse vX.Y.Z^{commit})"`).

**F3 — P2 — the publish step drops files that the published `.gitignore` ignores, so the pushed tree is not the built tree.**
`templates/publish-mirror.yml:85` runs `git -C "$dest" add -A`. If the release tree holds a `.gitignore` (the manifest may list one, or a listed folder may hold one), a file it ignores is built but not committed. Silent; AC2 ("published tree equals the manifest list") fails for that file.
Repro: `printf '*.log\n' > .gitignore; echo x > d/a.log; git add -A; git ls-files` lists no `d/a.log`; `git add -A -f` lists it. Fix: `git add -A -f` (or `-c core.excludesFile=/dev/null` plus `-f`), and one test with an ignored-name file in the built tree.

**F4 — P3 — `//` in a path escapes matching.** `check_path` (`scripts/publish_mirror.py:51-56`) accepts `src//internal`; `under()` compares text, so `!src//internal` excludes nothing (fail-open, like F1) and a root `src//x` publishes nothing. Normalise with `posixpath.normpath` after the checks, or refuse an empty path part.

**F5 — P3 — publish job actions are not pinned to a commit.** `templates/publish-mirror.yml:48` uses `actions/checkout@v4` in the job that holds the write token (the token is only in two steps' `env`, but a moved tag can still change `PATH` or `GITHUB_ENV` for later steps). Pin the SHA, as the kit does elsewhere or should.

**F6 — P3 — the deny list names only the kit's records.** `DENY_ZONES` (`scripts/publish_mirror.py:34`) matches AC3's list exactly. A broad `.` entry still publishes any tracked `.env*`, `PROJECT_SPEC.md`, `PRD.md`, `AGENTS.md`. Within the guide's scope; consider `.env*` as a default deny glob.

**F7 — P3 — concurrency drops a middle release.** With `cancel-in-progress: false`, GitHub keeps one pending run, so tags `v1`, `v2`, `v3` pushed together can cancel `v2`'s run. The public repo then skips a release commit. Note it in the docs.

### Checked and found sound

- Link handling: link to unlisted file, to a deny zone, to `.git`, to an absolute outside path, a directory link to an unlisted folder, and a loop all fail the build and leave no stage folder.
- Manifest values are validated before they reach YAML (`@repo`, `@secret`, `@trigger`); `${{ … }}` and `; rm -rf /` are refused. Placeholders are filled and the rendered file is current.
- `setup.sh` refresh: runs only where `PUBLISH_MANIFEST` exists, is never fatal; shellcheck clean.
- Workflow: `permissions: contents: read`; job guard refuses other refs for `workflow_dispatch`; on-main check; no force push, no tag push; first release to an empty repo.

`Startup reads: PROJECT_SPEC.md, templates/general-agent-template.md, tasks/TASK_GUIDE_T406.md, tasks/TASK_REVIEW_T406.md, scripts/publish_mirror.py, templates/publish-mirror.yml, PUBLISH_MANIFEST, MANIFEST, docs/claude-md/publish-mirror.md, tests/test_t406_publish_mirror.py, git diff main...HEAD for setup.sh, RUNBOOK.md, ci.yml; memory/MEMORY.md (head)`
