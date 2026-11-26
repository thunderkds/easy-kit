# BRAINSTORMING_LOG.md — T369: a repo slug that no remote change moves

**Tier**: Deep (tamper-evidence state in every installed project; a wrong move hides earlier passes and anchors).
**Date**: 2026-11-26 · **Mode**: `[admin]` (direction by `docs/claude-md/tracks.md` `## Auto mode` row 4, debated at Risk High)

## The Problem Space

`repo_slug(root)` (`.claude/hooks/lib/trace_chain.py:61`) = basename of the project root + the first 8 hex of
sha256(`remote.origin.url`), or `noremote`. Six readers build paths from it under
`~/.claude/harness-anchors/<slug>/`:

- trace anchors: `trace_chain.anchor_path` (writer `post_tool_trace.py:206`, `subagent_stop_reviewer_done.py:103`,
  readers `pre_bash_block_unsafe_merge.py:2946`, `scripts/verify_trace.py:132`)
- verify run-records: `verify_record.record_dir` (`.claude/hooks/lib/verify_record.py:125`)
- the `[admin]`/`[ticket]` sensitive-path log: `pre_tool_sensitive_path.py:873`

So `git remote rename origin x`, `git remote remove origin`, `git remote add origin …` or
`git remote set-url origin …` change the slug. Every earlier anchor then reads as ANCHOR MISMATCH, every hook-written
verify pass disappears from the merge gate, and the log starts in a new folder. T321 made the push remote a setting
(`EASY_KIT_ADMIN_REMOTE`), which makes renaming `origin` a normal thing to do. This repo shows it: `origin` is
`easy-kit.git`, the push remote is `github`.

Moving or renaming the checkout also changes the slug (basename). That is documented
(`trace_chain.py` docstring: "Moving or renaming the checkout therefore changes the slug") and out of scope.

## Questions for the User

None asked (`[admin]`). The one design choice — the direction — goes to a 3-Advocate Debate.

## Alternative Paths

### Option A — Pin the slug once, in the anchor base (recommended)

The first call computes today's slug (unchanged formula) and writes it to a pin file under the anchor base, keyed by
the repo's git common dir: `<base>/pins/<sha256(realpath(git common dir))[:16]>`. Every later call reads the pin.
- **Pro**: no migration — the pinned value is today's slug, so every existing record and anchor stays where it is.
  The pin sits in the folder agents are denied (`Edit(~/.claude/harness-anchors/**)`, `Bash(*harness-anchors*)`).
  Worktrees share the git common dir, so they share the pin.
- **Con**: a checkout moved before its first pin is unaffected (as today); a checkout moved after it loses the pin
  key and recomputes (as today). One more file per project.

### Option B — Derive the slug from the root commit

basename + sha256(first root commit), no remote at all.
- **Pro**: no state; same for every clone of one history.
- **Con**: needs a migration of every existing folder (old slug → new); a shallow clone's root is its shallow
  boundary, which moves as the clone deepens; a repo with no commit yet has no root; two roots (merged histories)
  need a rule. Re-slugging every installed project is the board row's named risk.

### Option C — Pin in the local git config

Same as A, but the pin lives in `.git/config` (`git config --local easykit.anchorSlug`).
- **Pro**: visible with `git config`; follows a moved checkout.
- **Con**: agents can write it with one `git config` call (the same power `git remote set-url` gives them today,
  but a new, named knob for it); a read-only `.git` cannot hold it.

## 50% Rule Check

Option A in its smallest form is ~20 lines in `trace_chain.py` (`repo_slug` reads the pin, else computes and writes
it) and no change in the six readers, because they all call `repo_slug`. No migration code at all.

## Recommended Path

**Option A.** Smallest change, no migration, the pin is in the agent-denied folder.

**After the Debate (A')**: key the pin by `realpath(root)`, not the git common dir — worktrees have separate slugs
today (their basename differs), so a shared key would re-slug them (Advocates 2 and 3). The pin is write-once and
never repaired (Advocate 1). Only record writers create it; a reader never does (Advocate 2).

## Surgical Scope

- Should touch: `.claude/hooks/lib/trace_chain.py` (`repo_slug` + docstring), a new test file, the docstring
  lines that describe the slug, `docs/claude-md/tracks.md` only where it states what moves the slug.
- Must not touch: the six readers' path code, `.claude/settings.json` (deny rules already cover the pin folder),
  existing anchor/record folders (no migration).

## Edge Case Checklist for TASK_GUIDE

- [ ] A pin that is not a valid slug (wrong form, a link, unreadable) — recompute, never trust it
- [ ] The pin write fails (read-only base) — use the computed slug, no error
- [ ] Two hooks pin at once — both write the same value; write via temp file + rename
- [ ] Not a git repo (`noremote` sandbox, `test_trace_chain.py:143`) — key by the root path instead
- [ ] `CLAUDE_TRACE_ANCHOR_DIR` (tests) — the pin lives under that base too
- [ ] Remote rename / remove / add / set-url after the pin — slug unchanged
- [ ] Worktree and main checkout — same pin

## Next Actions

1. Debate the direction (3 Advocates, Risk High).
2. Stage 2: `tasks/TASK_GUIDE_T369.md` from the chosen path.
3. Test first: a remote rename moves the slug today (red), then the pin.

## User Selection

Under `[admin]`: decided by the Debate; see `tasks/TASK_REVIEW_T369.md` `## Auto decisions`.
