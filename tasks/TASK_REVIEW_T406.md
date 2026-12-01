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
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☐ pass / ☐ fail | |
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
