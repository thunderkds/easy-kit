# Session report — 2026-11-29 · session c3fcb374

**Tag:** `[admin]` · **Ended:** no ticket ready for this session and none runs

## Parked

| Ticket | Reason | Needs from you |
|--------|--------|----------------|
| T382 (five sensitive-path writes pass with no prompt) | Auto verify failed on `ea03750d`; then the step-limit hook stopped fix round 1. The merge gate had also refused some commands as hidden pushes | Say `resume T382` |

## T382 — five sensitive-path writes stop passing in silence

**Outcome:** paused: parked, not merged (branch `fix/t382-silent-writes`, worktree `../wt-T382`)

| # | Acceptance Criteria | met / not met | Evidence |
|---|---------------------|---------------|----------|
| 1 | `$'…'` and `$"…"` redirect targets ask | met | `.claude/hooks/tests/test_t382_silent_writes.py` |
| 2 | A write or tree delete through `link/../name` asks | met | same file |
| 3 | A path that goes through a link gets no predicted exemption | met | same file |
| 4 | A write of a word beside the predicted file asks | not met on `ea03750d`: a shell comment opens a false commit message (R2-1). Fixed in `2878b6b3`, not reviewed or verified | `test_t382_fix_round.py` |
| 5 | A write of the predicted file stays silent | met | `test_t382_silent_writes.py` |
| 6 | Folders and files with a literal `\` ask | not met: `cd 'g\x' && rm -rf d` and `rm -r 'g/c\d>e'` are silent (R2-2). 6 tests red | `test_t382_fix_round.py` |
| 7 | A link to the sensitive list gets the same verdict on every run | met | `test_t382_silent_writes.py` |
| 8 | Existing sensitive-path tests pass; ordinary paths stay silent | met | `346 passed, 6 failed` on the half-done fix; all 6 failures are criterion 6 |

**Left to do on resume:** call `_literal_words` from `folder_hits` and add the literal `cd` target
(the one edit the step-limit hook stopped), then one new reviewer and one new verify run. That is fix
round 1 of 2.

## Not started

| Ticket | Why not | Needs from you |
|--------|---------|----------------|
| T133 (plain replies) | Its row requires a `/verify` that you run | Run `/verify T133` |
| T315 (sensitive-path hook warns instead of asks) | Same hook as T382, and a peer relays that you may be removing that hook | Say whether the hook stays |
| T217 (easy-memory plugin names) | You deferred it: `easy-memory-mcp` stays private | Nothing until that changes |
| T249 (TokenEconomizer experiment) | Paid runs | Approve the spend |
| T349 (lean-kit experiment) | Paid experiment, paused at its own sign-off point | Your decision on its next step |
| T356 (review-only middle track) | Row asks for your choice of what the track drops | Name what it drops |
| T359 (PM role) | Row asks you to name what the role owns | Name it |
| T360 (agent teams across stages) | Row asks for brainstorming first; it conflicts with T341 | Say whether you want it |
| T386, T396, T397 | Depend on tickets that are not Done (T385, T117, T382) | Nothing |

Other `[admin]` sessions hold the remaining open tickets; their own reports cover them.

## Also in this run

- **`.claude/settings.json` in the main checkout:** since 06:36:27 the uncommitted copy no longer runs
  the sensitive-path hook. This session did not edit it and did not commit or restore it. A peer relays
  that session `-ae` says its user asked for the removal; this session cannot verify that.
  Update 07:38:25: the hook is wired again, and the uncommitted `.claude/sensitive-paths.txt` now lists
  only `.env`, `**/secrets/**`, `**/*.pem` and `**/*.key` (`.env.*`, `prod*`, `infra/**` and
  `terraform/**` removed). Not edited, committed or restored by this session. T382's tests and report
  use the committed list, so re-check them if that change lands.
- Nothing was pushed: `RUNBOOK.md:19` says "Pushing `main` IS the deploy."
- The merge gate refused five commands that publish nothing (three here, two reported by a reviewer):
  git words or a `$` in a script or a read-only command. T381 covers this class.
- The built-in `security-review` skill was not run: it reads a 4.8 MB diff against `origin/HEAD`. The
  T382 reviewer did the security review by hand.
- T397 was registered for the T382 review leftovers; part of it (R2-1, R2-2) is now inside T382.
- One sensitive-path call was not asked under `[admin]` and was logged: a throwaway `.pem` fixture in the
  scratch folder.
