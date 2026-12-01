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

## Auto decisions

Mode: auto
1. Started the branch from `main` and applied the `docs/t351-release-repo` diff as one commit, instead of merging or rebasing that branch — RULE: `docs/claude-md/tracks.md` `### Session tags` (`[ticket]` allows no merge; the hook also refused `git rebase main`)
2. Added the three section headings the spawn check reads to `tasks/TASK_GUIDE_T406.md`, with no change to what it asks — FACT: .claude/hooks/lib/guide_sections.py:195 "REQUIRED_SECTIONS = ("Requirement", "Acceptance Criteria", "Verification Command")"
3. Did none of the GitHub steps (rename, new repo, Environment, secret, tag) and listed them for the owner — RULE: `tasks/TASK_GUIDE_T406.md` § Owner-only steps (the session must NOT do these; list them in the report)
4. easy-kit's `PUBLISH_MANIFEST` keeps the whole `scripts` folder, not only the scripts installs need — DEBATED: keep the whole folder (Advocate 1: keep it, the only option that builds, nothing new is public because `plugin/scripts` already ships every file; Advocate 2: keep it, a narrow list fails the link rule at `scripts/publish_mirror.py:151-152` and its `!` lines fail the no-match rule at `:133-135`, and remove the private repo name from `scripts/memory_usage_report.py` before the first tag; Advocate 3: smallest safe, keep it, no change, a narrow list needs a hand-kept list that drifts) ⚠ decided for you — please review
5. The publish manifest is a new per-project file `PUBLISH_MANIFEST` that reads `MANIFEST` through `@include`, not `MANIFEST` itself — RULE: tasks/TASK_REVIEW_T406.md § Auto decisions (owner's choice, 2026-12-01: keep it, no Debate; the reason given was: `MANIFEST` is the kit's install list read by `setup.sh` in the kit clone, so changing its meaning would touch every install; one source for easy-kit's paths through `@include`)
6. The builder is Python (`scripts/publish_mirror.py`) and replaces T351's `scripts/build_release.sh`; it publishes git-tracked files only — RULE: tasks/TASK_REVIEW_T406.md § Auto decisions (owner's choice, 2026-12-01: keep it, no Debate; the reason given was: the deny-zone, include and link rules are short and fully tested in Python, the kit already needs `python3`, and tracked-only closes T351's untracked-file residue)
7. Fixed review findings F1-F10 in two rounds; accepted F11 and F12 (P3, fail closed, documented); left F13 (empty plan) as a follow-up instead of a fourth review round — RULE: AGENTS.md § Karpathy Engineering Principles (Simplicity First)
8. Did not edit `scripts/memory_usage_report.py` (it names the private dev repo `personal-agentic-claude` and a local worktree path at lines 46, 48 and 112; Advocate 2): it is outside T406's changes and is already public through `plugin/scripts` today; no change outside the reviewed diff without a new review round. Owner's choice (2026-12-01): its own ticket T407 (P1, C1, Risk Low); T406's first public `v*` tag waits until T407 is Done — RULE: PROJECT_KANBAN.md § Todo
Checks: tests `python3 -m pytest -q tests/test_t406_publish_mirror.py` — 40 passed; `bash tests/test_t406_kit_release.sh` — 23 passed, 0 failed; full suite `python3 -m pytest -q tests .claude/hooks/tests` — 4 failed, 9236 passed (the same 4 fail on `main` at `08c14136`); reviews Reviewer: T406 round 1 FAIL, round 2 PASS, round 3 PASS at `51b89b40`; Supervisor `code-review` (no P0-P2; lane check `EXCEEDS (lines 1226 > 500)`, warn only) and `security-review` (no high-confidence vulnerabilities); real run `python3 scripts/publish_mirror.py build <out>` — printed `wrote … (363 files) for thunderkds/easy-kit` (auto-checked, not /verify)
Memory: user auto-memory `worktree-session-cannot-admin-merge.md` — T406 line added (push refused before verify in a worktree `[ticket]` session; merge/rebase refused, so start from `main` and apply the old branch diff). Repo `memory/` not written: Supervisor-only writes run at merge (diff-driven pass)
Not done: push (the owner's; never pushed by a session); auto verify: pass at `eace4793` (started from the main checkout after the board row moved there, log `.claude/verify-runs/T406-eace47935221.log`); merge: local only, by this session on the owner's order; follow-ups to register: F13 (refuse an empty plan), the stale comment at `tests/test_t406_kit_release.sh:148`
Paused: done not moved — Gate 5: no test run in memory/event-trace/T406.jsonl; report incomplete: Checks:; report incomplete: auto verify slot

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `tests/test_t406_publish_mirror.py` (AC1 off by default, AC2 exact tree, AC3 dev records and links, AC4 workflow settings and pinned actions, kit workflow current, doc example, review F1/F4/F6/F8/F9): `40 passed in 1.89s` (first version: 28 passed). `tests/test_t406_kit_release.sh` (from T351; AC5 install equality, publish step, empty public repo, setup.sh wiring): `23 passed, 0 failed` |
| Verification command run | ☑ pass | `python3 scripts/publish_mirror.py build <out>` on easy-kit: `wrote … (361 files) for thunderkds/easy-kit`, no links in the tree, no `.claude/hooks/tests`; `python3 scripts/publish_mirror.py workflow`: `wrote .github/workflows/publish-mirror.yml (thunderkds/easy-kit, trigger tag, secret EASY_KIT_RELEASE_TOKEN)` |
| Negative cases hold | ☑ pass | Each guard broken in `scripts/publish_mirror.py`, then the pytest file run (file restored after each): link target unchecked `6 failed`; link target rules unchecked `5 failed`; exclusions ignored `4 failed`; deny zones ignored `1 failed`; untracked files shipped `1 failed`; link loop ignored `1 failed`; secret name unchecked `1 failed` |
| verify | ☑ pass | auto-run by hook, session da721e39-b823-40d9-a538-2aaf84e71744, commit eace47935221427040e6f5aabf3599aba664653b, log .claude/verify-runs/T406-eace47935221.log — pass; done not moved: Gate 5: no test run in memory/event-trace/T406.jsonl |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | Reviewed the 14 files of `main...e025b211` and their direct readers only: `scripts/publish_mirror.py`, `templates/publish-mirror.yml`, `PUBLISH_MANIFEST`/`MANIFEST`, `setup.sh` (`refresh_publish_mirror`), `ci.yml`, RUNBOOK, docs. Ran the two guide commands (`28 passed`; `23 passed, 0 failed`) plus the suites that read `setup.sh`/`MANIFEST`/docs: `test_manifest_exclusions.sh` 8, `test_setup.sh` 21, `test_update.sh` 38, `test_install_update_smoke.sh` 9, `test_harness_projection.sh` 41, `test_shellcheck_clean.sh`, `test_ci_wires_shell_suites.py` 5, `test_docs_match_installer.py` 6, `test_runbook_plugin_check.py` 4, `test_readme_slim.py` 5: all pass. Hostile runs in a scratch folder only; nothing pushed. Verdict in Review round 1: FAIL (one P1). Round 2 (commit `0556cf4b`): re-read `scripts/publish_mirror.py`, `templates/publish-mirror.yml`, `.github/workflows/publish-mirror.yml`, `RUNBOOK.md` step 3, `docs/claude-md/publish-mirror.md` and the two T406 test files (the diff `e025b211..0556cf4b`, 8 files) and their direct readers. Re-ran `35 passed in 2.62s` (pytest) and `23 passed, 0 failed` (shell); `test_manifest_exclusions.sh` 8, `test_setup.sh` 21, `test_shellcheck_clean.sh` PASS, 20 pytest tests in `test_ci_wires_shell_suites.py`, `test_docs_match_installer.py`, `test_runbook_plugin_check.py`, `test_readme_slim.py`: all pass. Each round-1 fix broken in a scratch clone (committed there, nothing pushed). Verdict in Review round 2: PASS (no P0/P1; one P2, three P3)Round 3 (commit `51b89b40`): re-read the diff `152a1558..51b89b40` (4 files: `scripts/publish_mirror.py` `plan_files` and `read_paths`, `docs/claude-md/publish-mirror.md`, `tests/test_t406_publish_mirror.py`, the review file) and the real easy-kit build through `@include MANIFEST`. Re-ran `40 passed in 2.54s` (pytest) and `23 passed, 0 failed` (shell); `test_manifest_exclusions.sh` 8, `test_setup.sh` 21, 20 pytest tests in `test_ci_wires_shell_suites.py`, `test_docs_match_installer.py`, `test_runbook_plugin_check.py`, `test_readme_slim.py`: all pass. F8, F9, F10 each broken in a scratch clone (scratch commit, nothing pushed). Verdict in Review round 3: PASS (no P0/P1/P2; two P3) |
| Full smoke suite still green (no regression) | ☑ pass | `python3 -m pytest -q -p no:cacheprovider tests .claude/hooks/tests` on the branch (started at `badde5ce`): `4 failed, 9236 passed, 7 skipped, 496 subtests passed in 654.86s`. The same 4 fail on a clean clone of `main` at `08c14136` (`4 failed, 131 passed` over their 4 files), so none comes from T406: `test_board_triage.py::test_every_not_done_repo_guide_is_complete` (names T021, T023, T024, T404; T406 no longer after the guide headings `e025b211`), `test_agent_guide_dedup.py::test_ac5_ac10_…[AGENTS.md-ea6ed03e]`, `test_kanban_section_parsing.py::test_find_kanban_section_on_real_current_board`, `test_merge_gate_guard.py::test_the_allowlist_names_the_tasks_that_own_rules_in_the_gate` (the T405 hand-offs to T404 and similar). After the round-2 fixes: `tests/test_t406_publish_mirror.py` 40 passed; `tests/test_t406_kit_release.sh` re-run below |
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

---

## Review round 2

Reviewer: fresh context, commit `0556cf4bb9a0ff22d8f60bfeb05ffb3d1a6fcc87`, Risk High (`code-review` and `security-review` criteria applied to the diff `e025b211..0556cf4b`, bounded to its blast radius).

**Verdict: PASS** — all seven round-1 findings are fixed. No P0 or P1 left. One P2 and three P3 are new or left over; none breaks an Acceptance Criterion for the documented manifest format.

### Round-1 findings, re-checked at `0556cf4b`

| # | Sev | State | Evidence at this commit |
|---|-----|-------|-------------------------|
| F1 | P1 | fixed | `scripts/publish_mirror.py:85-87`: a `!` line reads field 1. Hostile runs in a scratch repo: `!   src/internal`, `!src/internal<TAB># tab` and `!src/internal   # note` each leave `src/internal/` out. The doc example (`docs/claude-md/publish-mirror.md:25`) is run as printed by `test_the_doc_example_manifest_works_as_printed`. |
| F2 | P2 | fixed | `RUNBOOK.md:63-64` lists runs by `--commit "$(git rev-parse vX.Y.Z^{commit})"`, says to wait if the list is empty, and never to watch another commit's run. No `--limit 1` left in `RUNBOOK.md` or the doc. No test (a doc step). |
| F3 | P2 | fixed | `templates/publish-mirror.yml:85` and `.github/workflows/publish-mirror.yml:87` use `git add -A -f`. `tests/test_t406_kit_release.sh:268-274` puts `.gitignore` (`*.log`) and `d/a.log` in the release tree and runs the real workflow step. |
| F4 | P3 | fixed | `check_path` returns `os.path.normpath(path)` (`:52-56`). `!src//x`, `!./src/x`, `!src/x/`, `.claude//x` and `./.claude` all act as the plain path. |
| F5 | P3 | fixed, untested | `actions/checkout` is pinned to `34e11487…8d5` (commented `v4.3.1`) in the template and the generated file. I cannot confirm from the repo that this SHA is the v4.3.1 commit; the owner can check it on GitHub. No test fails if the pin is lost (see F10). |
| F6 | P3 | fixed | `DENY_ZONES` adds `PROJECT_SPEC.md`, `PRD.md`; `DENY_GLOBS` adds `.env*`. Docs list them. |
| F7 | P3 | fixed | Docs (`publish-mirror.md` step 5) and the template comment (`concurrency:`) say: push one tag per release. |

### Break-it check (scratch clone, nothing pushed)

Each fix was undone in a local scratch clone and committed there, because `tests/test_t406_kit_release.sh` clones the committed `HEAD`, not the working tree.

| Fix undone | pytest | shell suite |
|------------|--------|-------------|
| F1: `!` reads the whole text again | `4 failed, 31 passed` | `23 passed` (not its job) |
| F4: `normpath` removed | `3 failed, 32 passed` | `23 passed` |
| F3: `add -A -f` back to `add -A` | `35 passed` | `22 passed, 1 failed` (`AC5: the first publish to an empty repo holds the wrong tree`) |
| F6: `.env*`, `PROJECT_SPEC.md`, `PRD.md` removed from the deny list | `1 failed, 34 passed` | `23 passed` |
| F7: the template comment removed | `1 failed, 34 passed` (the generated workflow no longer matches the template) | `23 passed` |
| F5: pin back to `@v4` | `35 passed` | `23 passed` — **no test fails** |
| F2: `--commit …` back to `--limit 1` | `35 passed` | `23 passed` — **no test fails** |
| F7: the doc sentence removed | `35 passed` | `23 passed` — **no test fails** |

F1, F3, F4, F6 are guarded by a test that fails when the fix is undone. F2, F5 and the F7 doc sentence are not guarded (F10).

### New findings

**F8 — P2 — a `!` line that matches no file excludes nothing, and says nothing.** A root that names a missing path fails the build (`missing path:`), but an exclusion does not get the same check. Repro in a scratch repo with tracked `src/app.py`, `src/internal/s.txt`:
```
printf '@repo a/b\nsrc\n! src/internal#x\n' > PUBLISH_MANIFEST   # no space before the note
python3 scripts/publish_mirror.py build out   # rc=0, out/src/internal/s.txt is written
```
The same happens with a typo (`!src/Internal`, `!src/intern`) and with `!#note`. This is the round-1 F1 failure mode (a dead exclusion fails open); the documented format no longer triggers it, but a typo or a note glued to the path still does. Fix: in `plan_files`, fail the build (or print a warning on stderr) when a `!` path matches no tracked file, as a missing root does; add a test. Not a blocker: it needs an owner typo, and the deny list for dev records is unaffected.

**F9 — P3 — a line that is only `@` ends in a traceback.** `scripts/publish_mirror.py:72`: `key, *words = line[1:].split()` raises `ValueError: not enough values to unpack` for `@` or `@   `; `main()` catches only `MirrorError` and `OSError`. It is a regression from the F1 fix (before, `partition` gave an unknown-directive error). It fails closed (rc 1, nothing written), but the message is a traceback. Fix: `parts = line[1:].split(); key = parts[0] if parts else ""`, or catch `ValueError`.

**F10 — P3 — three round-1 fixes have no guard test.** See the break-it table: the checkout pin (F5), the RUNBOOK `--commit` step (F2) and the one-tag-per-release sentence (F7) stay green when undone. F5 guards a token-holding job, so one assertion is worth adding (for example: every `uses:` line in `templates/publish-mirror.yml` matches `@[0-9a-f]{40}`).

**F11 — P3 — the `.env*` deny rule is top-level only.** `deny_zone` reads the first path part, so a tracked `src/.env` or `src/sub/.env.local` under a listed folder ships (repro above, 4 files written). The docs say "any top-level `.env*`", so this is as documented; it is noted because the rule exists to keep secrets out. Fix if wanted: deny a `.env*` name at any depth unless the manifest lists that file by name.

### Checked and found sound

- No new path from a manifest value to the YAML: `@repo`, `@secret`, `@trigger` still pass strict patterns after the directive change (a directive now reads its first word only; `@secret FOO BAR` becomes `FOO`).
- `normpath` runs after the `..` and absolute-path checks; `a/../b`, `src/internal/../app.py` and `/x` are still refused.
- Token handling unchanged: in `env` of two steps only, masked, passed as `http.extraheader`; `add -A -f` adds only files from the build tree. No force push, no tag push.
- Link rules unchanged and still covered (23 shell tests).

`Startup reads: PROJECT_SPEC.md (not re-read in round 2: nothing in the diff touches it), templates/general-agent-template.md (not re-read), tasks/TASK_GUIDE_T406.md, tasks/TASK_REVIEW_T406.md, scripts/publish_mirror.py, templates/publish-mirror.yml, .github/workflows/publish-mirror.yml, PUBLISH_MANIFEST, docs/claude-md/publish-mirror.md, RUNBOOK.md (step 3), tests/test_t406_publish_mirror.py, tests/test_t406_kit_release.sh, git diff e025b211..0556cf4b`

## Round 2 fixes (Supervisor)

- F8 fixed: a `!` line that matches no tracked file fails the build by name (`scripts/publish_mirror.py`, `plan_files`); tests `test_an_exclusion_that_matches_no_tracked_file_fails_the_build` (3 cases), red before the fix.
- F9 fixed: a bare `@` line is refused as `empty directive` (no traceback); test case in `test_a_bad_manifest_is_refused_by_name`, red before the fix.
- F10 fixed for the pin (F5): `test_every_action_in_the_token_job_is_pinned_to_a_commit`. F2 (RUNBOOK `--commit`) and the F7 doc sentence stay untested prose.
- F5 SHA: `git ls-remote https://github.com/actions/checkout 'refs/tags/v4*'` printed `34e114876b0b11c390a56381ad16ebd13914f8d5	refs/tags/v4.3.1` (a lightweight tag, no `^{}` line).
- F11 accepted (P3): the `.env*` rule is top-level only, as the doc says; a `!` line covers a nested one.

---

## Review round 3

Reviewer: fresh context, commit `51b89b400ce6744eea4ed13aeed432dffb9128d1`, Risk High (`code-review` and `security-review` criteria applied to the diff `152a1558..51b89b40`, bounded to its blast radius: `scripts/publish_mirror.py`, its doc, its test file, and the easy-kit build that reads `MANIFEST` through `@include`).

**Verdict: PASS** — F8, F9 and F10 are fixed and each is guarded by a test that fails when the fix is undone. The F8 check does not break the real easy-kit build. No P0, P1 or P2. Two P3 notes, none blocks an Acceptance Criterion.

### Round-2 findings, re-checked at `51b89b40`

| # | Sev | State | Evidence at this commit |
|---|-----|-------|-------------------------|
| F8 | P2 | fixed | `scripts/publish_mirror.py:133-135`: every exclusion must match a tracked file, or the build fails with `exclusion '!<path>' matches no tracked file: fix or remove the line`. Hostile runs in a scratch repo: `!src/Internal`, `!#note`, `!src/no_such_file`, `!src/Nope` (from an `@include` file) all exit 1 and write no folder. `!src/internal  # ok` still excludes the folder. Doc updated (`publish-mirror.md:50-51`). |
| F9 | P3 | fixed | `scripts/publish_mirror.py:73-74`: `@`, `@<TAB>`, `@<NBSP>`, `@<U+3000>` and `@<0x1c>` each end in `empty directive '@'` (rc 1, no traceback). `strip()` and `split()` use the same whitespace set, so no spelling slips past the check into the unpack. |
| F10 | P3 | fixed for F5 only | `test_every_action_in_the_token_job_is_pinned_to_a_commit` reads `templates/publish-mirror.yml`. The generated `.github/workflows/publish-mirror.yml` is covered by the "workflow is current" test. The RUNBOOK `--commit` step (F2) and the F7 doc sentence stay unguarded prose, as the Supervisor recorded. |
| F11 | P3 | accepted | Documented as top-level only; a `!` line covers a nested `.env`. Unchanged. |

### F8 against a legitimate build

- Real build at `51b89b40`: `publish_mirror: wrote … (363 files) for thunderkds/easy-kit`, rc 0. `MANIFEST` holds one `!` line, `!.claude/hooks/tests`, and `git ls-files -- .claude/hooks/tests` lists 113 tracked files, so the check passes and the folder stays out.
- The publish job builds from a checkout of the tag, where every tracked file exists, so the check sees the same set as a local run.
- A `!` path that is tracked but outside every root (for example `!.gitignore` under root `src`) passes and does nothing, which is harmless.
- `!.` passes (it matches every tracked file).

### Break-it check (scratch clone, committed there, nothing pushed)

| Fix undone | pytest | shell suite |
|------------|--------|-------------|
| F8: the exclusion check replaced by `pass` | `3 failed, 37 passed` (the three `test_an_exclusion_that_matches_no_tracked_file_fails_the_build` cases) | `23 passed` (not its job) |
| F9: the `empty directive` check removed | `1 failed, 39 passed` (`test_a_bad_manifest_is_refused_by_name[...-empty directive]`) | not run |
| F10: pin back to `@v4` in the template | `2 failed, 38 passed` (the pin test and the "workflow is current" test) | not run |
| F10: pin back to `@v4` in the generated workflow only | `1 failed, 39 passed` (the "workflow is current" test) | `23 passed` |

### New findings

**F12 — P3 — an exclusion that names a git-ignored folder now fails the build, and the message does not say why.** Repro (scratch repo, `.gitignore` holds `dist/`, `dist/x` is untracked):
```
printf '@repo a/b\nsrc\n!dist\n' > PUBLISH_MANIFEST
python3 scripts/publish_mirror.py build out   # rc 1: exclusion '!dist' matches no tracked file: fix or remove the line
```
The failure is by design (the doc says so) and fails closed, but an owner who adds `!dist` "to be safe" gets an error for a folder that is already out because git does not track it. Fix if wanted: add "(git does not track it, so it is already left out)" to the message. No action needed for the release.

**F13 — P3 — a build that leaves no file is accepted.** `!.` (or a `!` set that covers every root) gives `wrote out (0 files)` with rc 0. This is not in the round-2 diff; it is the same family as F8 (a manifest that publishes something other than the owner meant). I did not run the workflow on an empty tree; if it commits that tree, the public repo is emptied. Consider refusing a plan of 0 files in `build()`.

### Checked and found sound

- No new path from a manifest value to the YAML; the new code reads and refuses, and never writes a manifest value.
- The exclusion check runs before any file is copied, so a refused build leaves no stage folder (`not out.exists()` is asserted).
- Token handling and link rules are untouched by this diff (`git diff 152a1558..51b89b40` holds no change to `templates/publish-mirror.yml`, `setup.sh` or the workflows).
- Test commands: `python3 -m pytest -q tests/test_t406_publish_mirror.py` → `40 passed in 2.54s`; `bash tests/test_t406_kit_release.sh` → `23 passed, 0 failed`.

`Startup reads: PROJECT_SPEC.md (not re-read: nothing in the diff touches it), templates/general-agent-template.md (not re-read), tasks/TASK_GUIDE_T406.md (not re-read: unchanged since round 2; AC list taken from round 1), tasks/TASK_REVIEW_T406.md, scripts/publish_mirror.py, templates/publish-mirror.yml, .github/workflows/publish-mirror.yml, PUBLISH_MANIFEST, docs/claude-md/publish-mirror.md, tests/test_t406_publish_mirror.py, git diff 152a1558..51b89b40`
