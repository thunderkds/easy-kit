# Publish mirror: a private dev repo and a public code-only repo (T406)

Use this when you want to share a project's product code but keep your working records private.

- **Dev repo (private).** You and the agents work here as usual. The kit files stay here: `.claude/`,
  `CLAUDE.md`, `PROJECT_KANBAN.md`, `tasks/`, `memory/`, `agents/`.
- **Public repo.** It holds only the paths you list. A publish job writes it, one commit per release.
  Nobody works in it directly.

The mirror is **off** by default. A project with no `PUBLISH_MANIFEST` file has one repo, and the kit
changes nothing for it.

## Turn it on

1. Create `PUBLISH_MANIFEST` at the root of the dev repo:

   ```text
   @repo your-name/your-project      # the public repo (required)
   @trigger tag                      # tag: a pushed v* tag publishes (default); main: every push to main
   @secret PUBLISH_MIRROR_TOKEN      # the token's secret name (this is the default)

   src
   README.md
   LICENSE
   !src/internal                     # leave this path, and everything under it, out
   ```

   One path per line, relative to the repo root. Each line reads one word (after `@repo`, `!` and the
   like); the rest of the line is a note. A folder brings every file under it. `@include FILE`
   reads more paths, and `!` lines, from another file (field 1 of each line).
2. Write the workflow:

   ```sh
   python3 scripts/publish_mirror.py workflow
   ```

   It writes `.github/workflows/publish-mirror.yml`. Do not edit that file by hand. Change
   `PUBLISH_MANIFEST` and run the command again. An Easy Kit update also runs it.
3. Check the tree before the first release:

   ```sh
   python3 scripts/publish_mirror.py build /tmp/mirror-check && find /tmp/mirror-check -type f | sort
   ```

4. Commit both files, then do the GitHub steps below.

## What is never published

- A file that git does not track.
- A path under a `!` line. A `!` line that matches no tracked file fails the build, so a typo
  cannot publish what it meant to hide.
- A dev record, unless the manifest names it or a path under it: `.claude/`, `tasks/`, `memory/`,
  `agents/`, `.github/`, `CLAUDE.md`, `PROJECT_SPEC.md`, `PRD.md`, and any top-level
  `PROJECT_KANBAN*.md` or `.env*`. A broad line such as `.`
  does not bring them in. `.claude/settings.json` on its own line does.

The build copies a link as the file it names. That file must pass the same rules. If it does not, the
build fails and names the link. This also covers a file outside the repo, a broken link and a link
loop. A failed build writes nothing and pushes nothing.

## GitHub steps (the owner does these)

1. Create the public repo, empty (no README, no license).
2. In the dev repo, create an Environment named `release`. Limit it to the trigger's refs: `v*` tags,
   or the `main` branch. Add a required reviewer.
3. Create a fine-grained token for the public repo only, with Contents: write and Workflows: write.
   Add it to the `release` Environment as the secret that `@secret` names. Never add it as a
   repository secret: that skips the Environment's rules.
4. With `@trigger tag`, add a tag ruleset so only you can create `v*` tags.
5. Publish: push a `v*` tag on `main` (or push `main`). Push one tag per release. Runs go one at a
   time, and GitHub keeps only the newest waiting run, so a tag pushed between two others can be
   skipped. The job adds one commit to the public repo's
   `main`. If the secret or the public repo is missing, the job stops before it builds or pushes.

## Roll back

The public repo only moves forward. Never force-push it: clones and caches may hold its commits.

1. Run the workflow again on the last good tag: Actions, then `publish-mirror`, then Run workflow,
   then "Use workflow from" that tag. This needs `publish-mirror.yml` in that tag's commit.
2. Or run `git revert <release commit>` in the public repo and push.
3. Do not revert the first release. It is the only commit, so a revert empties the repo. Fix forward
   with a new tag.

## Turn it off

Delete `PUBLISH_MANIFEST` and `.github/workflows/publish-mirror.yml`, then delete the `release`
Environment's secret. The public repo keeps its last release.
