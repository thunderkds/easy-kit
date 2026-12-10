# TASK_GUIDE — T406: Clean product mirror per project (private dev repo + public code-only repo)
**Date**: 2026-11-30
**Complexity Level**: C2
**Risk Level**: High (CI holds a write token to another repo)
**Priority**: P1
**Track**: extended
**Assigned agent**: common-infrastructure

---

## Requirement

For any project the owner wants to share, keep ONE private development repo where the owner and
the agents work exactly as today (kit files `.claude/`, `CLAUDE.md`, `PROJECT_KANBAN.md`,
`tasks/`, `memory/`, `agents/` and the rest stay there), and a SEPARATE public repo that holds
only the product code. A publish step (on a `v*` tag or on push to `main`, chosen per project)
copies only the product paths, listed per project in a manifest file, into the public repo as one
commit per release. Nobody works in the public repo directly. Projects that are not shared keep
one repo; nothing changes for them.

This task folds T351 (Closed on the board, "Folded into T406"). T351 built the release for
easy-kit only, on branch `docs/t351-release-repo` (auto verify pass at `6ae13bce`):
`scripts/build_release.sh`, the `MANIFEST` list and `.github/workflows/release.yml`, with
`tasks/TASK_GUIDE_T351.md` and `tasks/TASK_REVIEW_T351.md` (open follow-ups R3-1: the link guard
ignores `!` exclusions; R3-2: RUNBOOK deploy steps 3-4, the first rollback is a `git revert` in
the public repo). Reuse that branch: start from it (rebase or merge `main` into it) and generalise
it into a kit feature any project can turn on:

- a manifest file name every project uses for its public paths (easy-kit's `MANIFEST` may stay as
  easy-kit's own install list; decide and document whether the publish manifest is the same file
  or a new one);
- the publish workflow as a kit template, with the public repo, trigger and secret name as
  per-project settings;
- `setup.sh` / `update.sh` wiring so a project can turn the mirror on (off by default) and an
  update keeps it current;
- docs: how to turn it on, what is never published, the owner's GitHub steps, rollback.

T351 is stale on one point: the GitHub repo `personal-agentic-claude` was renamed to
`thunderkds/easy-kit`, so the dev repo already IS `easy-kit`. The plan for easy-kit: the owner
renames the current repo to `easy-kit-dev` (private) and creates a fresh, empty
`thunderkds/easy-kit` as the public repo. Defaults that point installs at the kit
(`SUPERVISOR_REPO`, `.claude-plugin/marketplace.json`, README install lines) must point at the
public `easy-kit`.

**Depends on**: None

## Acceptance Criteria

1. A kit project can declare its public paths in one manifest file, and can turn the mirror on
   or off; with it off, nothing changes for the project.
2. The publish workflow publishes exactly the manifest paths to the configured public repo, as
   one commit per release, and nothing else (tested: the published tree equals the manifest list).
3. Nothing under `.claude/`, `tasks/`, `memory/`, `agents/`, the board (`PROJECT_KANBAN*.md`) or
   `CLAUDE.md` is ever published unless the manifest lists it by name; a test proves a dev-only
   file next to a listed path is left out, and that symlinks cannot pull in unlisted files.
4. The token is used only in the publish job, through a GitHub Environment (`release`), and is
   never printed; the workflow fails closed when the secret or the public repo is missing.
5. easy-kit itself is the first user: dev repo `easy-kit-dev`, public repo `easy-kit`; an install
   from the published tree equals one from the dev repo (T351's check, kept).
6. Docs say how to turn it on, what the owner must do on GitHub, and how to roll back.
7. T351's open follow-ups R3-1 and R3-2 are fixed or recorded as new board rows.

## Evaluation & Acceptance

### Verification Command (exact, runnable)

```bash
python3 -m pytest -q tests/test_t406_publish_mirror.py
bash tests/test_t406_kit_release.sh
```

Evidence: `tasks/TASK_REVIEW_T406.md`.

## Owner-only steps (the session must NOT do these; list them in the report)

The session never renames, creates or changes settings of a GitHub repo, environment or secret.
It lists these for the owner, in this order:

1. Rename the GitHub repo `thunderkds/easy-kit` (the current dev repo) to `thunderkds/easy-kit-dev`
   and make it private.
2. Create a fresh, empty public repo `thunderkds/easy-kit`.
3. In `easy-kit-dev`, create the `release` Environment (`v*` tags only, a required reviewer).
4. Add to it the secret `EASY_KIT_RELEASE_TOKEN`: a fine-grained token with write access to the
   public `easy-kit` only (Contents and Workflows write).
5. Update local remotes after the rename, then push a `v*` tag to run the first publish.

## Out of scope

- Any change to `.claude/settings*.json` or `.claude/hooks/` (the owner's gates).
- Turning the mirror on for other projects (each gets its own rollout ticket, e.g. easy-brain's).
