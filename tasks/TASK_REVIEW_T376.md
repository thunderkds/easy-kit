# TASK_REVIEW — T376: `[admin]` and `.claude/state` (sensitive-path hook)

Reviewer: fresh-context, alone, from the repo only. Commit reviewed: `6e1fc7261e9a4bf53b992c295bc540e4371bad56` (diff `main...6e1fc726`).
Skills run: `code-review`, `security-review` (Risk High). Scope: `.claude/hooks/pre_tool_sensitive_path.py` (`admin_state_write_ok`, `admin_must_ask`, the `[admin]` branch of `main()`), the two test files, `docs/claude-md/tracks.md`.

**Verdict: FAIL — P0: 0, P1: 1, P2: 1, P3: 2.**


## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `.claude/hooks/tests/test_t376_admin_state_folder.py` (10 tests, 21 subtests: AC 1-4, two edge cases, three round 1 fixes) |
| Verification command run | ☑ pass | `283 passed, 317 subtests passed in 70.32s` (Supervisor, worktree at `acd3a538`); reviewer round 2: `283 passed, 317 subtests passed in 51.87s` |
| Negative cases hold | ☑ pass | Red before the change: `3 failed, 4 passed, 10 subtests passed in 0.73s` (the 4 passing were the cases that must keep asking); round 1 fix tests red before the fix: `7 failed, 10 passed, 14 subtests passed in 3.01s` |
| verify | ☑ pass | auto-run by hook, session e222e8e2-d43c-4b61-9dc2-9d5c996123be, commit 1da6b42b750b1af365b6879b8fd657cd2976e422, log .claude/verify-runs/T376-1da6b42b750b.log — pass |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | The hook's `[admin]` branch and its helpers, the two test files, `docs/claude-md/tracks.md`; `PROTECTED_PATTERNS` and `scripts/gen_sandbox_profile.py` unchanged |
| Full smoke suite still green (no regression) | ☑ pass | Not green, no regression (Supervisor, at `6e1fc726`): branch `96 failed, 8265 passed, 7 skipped`; `main` checkout `109 failed, 8245 passed, 7 skipped`. Only totals compared, not the failing lists |
| **Companion score (easy-verifier)** | ☑ N/A | Not run. |
| **UI: Visual regression (diff or verdict pasted)** | ☑ N/A | No UI. |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☑ N/A | No UI. |
| **UI: Responsiveness at target viewports** | ☑ N/A | No UI. |

## Demonstration

**BEFORE**: 2026-11-26, before commit `6e1fc726` existed, `python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t376_admin_state_folder.py`: `3 failed, 4 passed, 10 subtests passed in 0.73s`; the hook answered `[admin]` + Write `.claude/state/foo.json` with `"permissionDecision": "ask"` ("This Write call touches a sensitive path: .claude/state/foo.json (pattern `.claude/state/**`)").

**AFTER**: same command at `acd3a538`: `10 passed, 21 subtests passed in 3.17s`.

**DELTA**: under `[admin]` a read of `.claude/state` passes and a write of a named file there passes with a log line; the approval file, `pending/`, the list, links and shell-built paths still ask.

**WITNESS**: `Reviewer: T376` round 2 (fresh context) re-ran the Verification Command and the round 1 probes at `acd3a538`.

## Findings

### P1-1 — A link inside `.claude/state` that points at the approvals file lets an `[admin]` write pass (security)
`admin_state_write_ok` resolves `realpath` only to test "is a folder". It never tests the resolved name against `ADMIN_ASK_PATTERNS` or `pending/`. A link in `.claude/state` that resolves to `.claude/state/sensitive-approvals.json` therefore passes (no decision, one log line) and the write lands in the approvals file. The T314 recorder turns that file into lasting approvals, so this breaks AC4 / Requirement point 3 by a route the tests do not cover.
Asymmetry shows the gap: a link to `pending/x.json` asks (its resolved form is under `pending/`), a link to `.claude/sensitive-paths.txt` asks (resolved form not under `state/`), a link to `sensitive-approvals.json` in the same folder passes.
Two Bash steps reach it under `[admin]`, with no ask on either:
1. `ln -s sensitive-appr* .claude/state/a2.json` (the relative glob finds nothing at the project root, so no hit names the approvals file; observed: PASS, log+1). The literal `ln -s sensitive-approvals.json ...` asks, so the glob (or any non-Bash creation of the link) is the way in.
2. `printf x > .claude/state/a2.json` (observed for an existing link `lnk_appr.json`: PASS, log+1).
Fix: in `admin_state_write_ok`, reject when `real` (relative to the project) has a basename in `ADMIN_ASK_PATTERNS` or lies under `.claude/state/pending/`; simplest: ask when `real != normpath(path)` at all (any link). Add a test for a link to the approvals file.

### P2-1 — A shell variable or substitution in a middle path component reaches `.claude/state/pending/` unseen
`P=pending; printf x > .claude/state/$P/y.json`, `.../${P:-pending}/y.json`, `.../$(echo pending)/y.json` and `.../pend$X/y.json` all PASS under `[admin]` with one log line (observed). The hook does not resolve the variable, so the form is anchored under `.claude/state/` and its first part is not `pending`. The shell writes `pending/y.json`. Before T376 every `.claude/state` call asked under `[admin]`, so this is a new route to the folder the guide calls an approvals control. Exploit value is low (the pending file name must be a future `tool_use_id`), hence P2. Requirement point 4 says "a folder walk ... can reach the controls by a name the hook does not see" and wants those to ask; a `$`, backtick, `*`, `?`, `[` or `{` in the part after `.claude/state/` is the same class. Last-component variables already ask (`.claude/state/$X` ASK), so only the middle-component case is missed.
Fix: in `admin_state_write_ok` (and the pending test), ask when the path part under `.claude/state/` contains a shell-special character, or when `pending` cannot be ruled out. Add a test.

### P3-1 — Case-folding file systems
`.claude/state/Pending/y.json` passes (observed, Linux). On a case-insensitive file system (macOS default) that is `pending/`. Compare the first part with `.lower()` (and the approvals names are already matched by the pattern engine; check its case handling).

### P3-2 — Small points
- The test file has a stray extra blank line before `class StateFolder`.
- `admin_in_force(event)` is evaluated twice in `main()`; fold into one variable (it reads the transcript).
- The guide's Edge Case Checklist and Completion Checklist boxes are all unticked; the Supervisor ticks them.

## Checked and clean
- Outside `[admin]` nothing changes: the new code runs only inside the `admin_in_force` branch (AC1 test passes).
- AC2/AC3/AC4 and the three edge cases behave as the guide says; `rm -rf .claude/state`, `rm -rf .claude/state/`, `/.`, `/*`, `find .claude/state -delete`, `git clean`, `cd .claude && ...`, `.claude/state/../x`, `foo/../pending/y`, `./pending`, `//pending`, links to `pending`, to the list and out of the project, `mv` into or out of `pending`, absolute paths into `pending`, `sensitive-approvals.json.bak` all ask (probe, scratchpad `probe_t376.py`).
- `.claude/state/../settings.json` passes with no log: the path is not sensitive after normalisation (correct, not a regression).
- `PROTECTED_PATTERNS` unchanged, so `scripts/gen_sandbox_profile.py` and the sub-agent sandbox are untouched (test passes). `.claude/settings.json` and `.claude/sensitive-paths.txt` not in the diff.
- The hook still never emits `allow`; the docs (`tracks.md` `### Admin tag`, hook header) match the code.
- Pin test: T371 AC4 docstring change only; its asserts untouched.

## Reviewer evidence (round 1)

| Check | Command | Real result |
|-------|---------|-------------|
| Guide Verification Command (11 files) | `python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t376_admin_state_folder.py .claude/hooks/tests/test_t371_admin_approval.py .claude/hooks/tests/test_t375_dequote_tokens.py .claude/hooks/tests/test_t374_folder_rule_followups.py .claude/hooks/tests/test_t363_folder_level.py .claude/hooks/tests/test_pre_tool_sensitive_path.py .claude/hooks/tests/test_t316_list_self_protect.py .claude/hooks/tests/test_t314_fix_round.py .claude/hooks/tests/test_t314_online_approval.py tests/test_subagent_sandbox_profile.py tests/test_tracks.py` | `280 passed, 308 subtests passed in 38.24s` |
| New tests cover AC 1-4 | `.claude/hooks/tests/test_t376_admin_state_folder.py` (7 tests, in the run above) | pass; they do not cover P1-1 or P2-1 |
| Adversarial probe, link to approvals | `printf x > .claude/state/lnk_appr.json` (link to `sensitive-approvals.json`), `[admin]` | `PASS log+1` (expected ASK) |
| Adversarial probe, link creation | `ln -s sensitive-appr* .claude/state/a2.json`, `[admin]` | `PASS log+1` |
| Adversarial probe, variable | `P=pending; printf x > .claude/state/$P/y.json`, `[admin]` | `PASS log+1` (expected ASK) |
| Adversarial probe, case | `printf x > .claude/state/Pending/y.json`, `[admin]` | `PASS log+1` |
| Wider hooks suite | `python3 -m pytest -q -p no:cacheprovider -x -q .claude/hooks/tests` | `-x` stopped at `test_memory_channel_and_budget.py::test_live_memory_md_is_within_budget_today` (AssertionError). Not from this diff (the diff does not touch `memory/`); `main` commit 8cd98c0f already says MEMORY.md is over its budget. The rest of the suite was not run past that stop. |

---

# Round 2

Reviewer: fresh-context, alone, from the repo only. Commit reviewed: `acd3a538141fa932bb653c2c9cd4b9a1e2181c1e` (diff `main...acd3a538`; round 2 delta `6e1fc726..acd3a538`).
Skills run: `code-review`, `security-review` (Risk High), bounded to `.claude/hooks/pre_tool_sensitive_path.py` (`ADMIN_STATE_SAFE`, `_state_control`, `admin_state_write_ok`, `admin_must_ask`, `main()` `[admin]` branch), the T376 test file and the `tracks.md` paragraph.

**Verdict: PASS — P0: 0, P1: 0, P2: 0, P3: 3.**

## Round 1 findings, one by one

| Finding | Status | Evidence |
|---------|--------|----------|
| P1-1 link in the state folder to the approvals file passes | Fixed | `admin_state_write_ok` now asks when `realpath(path) != normpath(path)`, i.e. on any link. Probe: `printf x > .claude/state/lnk_appr.json` (link to approvals) ASK; link to `pending/x.json`, to the list, to `..`, to a dir link `pdir` all ASK. New test `test_fix_p1_...` passes |
| P2-1 shell-built middle part reaches `pending/` | Fixed | `ADMIN_STATE_SAFE` = `[A-Za-z0-9._/-]+`; any other char in the part after `.claude/state/` asks, for reads too. Probe: `$P`, `${P:-pending}`, `$(echo pending)`, `pend$X`, `pending*`, `*`, `pendi\ng`, `st""ate` all ASK. New test `test_fix_p2_...` passes |
| P3-1 `Pending/` case | Fixed for `pending` | `_state_control` compares `.lower()`; `Pending/y.json` and `PENDING/x.json` ASK. The approvals-name half is not fixed, see P3-1 below |
| P3-2 blank line, double `admin_in_force` | Fixed | one blank line; `admin = admin_in_force(event)` once in `main()` |
| P3-2 guide checklists | Edge Case boxes ticked; Completion Checklist unticked (Supervisor ticks it at close) | `tasks/TASK_GUIDE_T376.md` lines 110-114, 145-150 |

## New findings (all P3)

### P3-1 — Approvals name in another case, inside the state folder, passes under `[admin]` (macOS)
Round 1 asked to "check [the pattern engine's] case handling". It is case-sensitive, and round 2 lower-cases only `pending`. Probe, `[admin]`: `printf x > .claude/state/Sensitive-Approvals.json` and `Write .claude/state/Sensitive-Approvals.json` PASS with one log line; `cat` of it PASSes with no log. On a case-insensitive file system (macOS default, a stated deployment target) that is the approvals file, which round 1 and the guide say must ask. Not reachable on Linux. Same class and weight as round 1 P3-1, so P3. Fix when convenient: in `_state_control`, also ask when `os.path.basename(rel).lower()` matches `ADMIN_ASK_PATTERNS` (fnmatch on the lower-cased names).

### P3-2 — A project root reached through a symlinked path makes every `[admin]` state write ask
`admin_state_write_ok` compares `normpath` with `realpath`, so a `cwd` with a symlink in it (symlinked workspace folder, macOS `/tmp`, `/var`) never equals its real path. Probe: project reached as `<project>_lnk`, `[admin]`: `Write .claude/state/foo.json`, `printf x > .claude/state/foo.json` and the absolute form all ASK (expected PASS + log, AC3). It fails safe (asks), so no security effect; it only removes the T376 benefit there. Fix: compare against `realpath(cwd)` joined with the path, or compare only the part under the project.

### P3-3 — A read through a link to the list passes
`cat .claude/state/lnk_list.json` (link to `.claude/sensitive-paths.txt`) PASSes under `[admin]` with no log. Reads of the list are meant to ask (T371 V1). Creating the link is a logged write, and every write through it now asks, so the exposure is read-only disclosure of the pattern list. Already noted as a known residual (a link is itself a logged write). Not blocking.

## Checked and clean (round 2 delta)
- Outside `[admin]` nothing changes: the new code runs only inside the `admin` branch; `OutsideAdmin` AC1 test passes.
- Still asking under `[admin]`: `rm -rf .claude/state` (also `/`, `/*`, `/.`), `find .claude/state -delete`, `git clean`, `cd .claude/state && ln ...`, `cd .claude/state && printf x > pending/y.json`, `tar/cp -r/unzip` into the state folder, `mv` into or out of `pending/`, `.claude/state/../x/pending`, `./pending`, `//pending`, absolute paths into `pending/`, `Write .claude/state/newdir/` (a folder), `newdir/sensitive-approvals.json`, `sensitive-approvals.json.bak`.
- Still passing under `[admin]`, as intended: `cat`/`ls` of a named state file or folder (no log); `Write`, `Edit`, `rm`, `tee`, `sed -i`, `cp`, `python3 -c 1 > file` on a named state file (one log line each); `.claude/state/../settings.json` (not sensitive after normalising).
- Residual, unchanged and outside the diff: `S=state; printf x > .claude/$S/pending/y.json` passes (the hook cannot see the `state` part; no sensitive hit). That is the T375 shell-built-part class, not a T376 regression; before T376 it was the same.
- `PROTECTED_PATTERNS`, `.claude/settings.json`, `.claude/sensitive-paths.txt`, `scripts/gen_sandbox_profile.py` not in the diff. The hook never emits `allow`. Docs (`tracks.md` `### Admin tag`, hook header) match the code. Round 2 touched no pin test.

## Reviewer evidence (round 2)

| Check | Command | Real result |
|-------|---------|-------------|
| Guide Verification Command (11 files), in `/home/hungnguyenhuu/workspace/pets/wt-t376` | `python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t376_admin_state_folder.py .claude/hooks/tests/test_t371_admin_approval.py .claude/hooks/tests/test_t375_dequote_tokens.py .claude/hooks/tests/test_t374_folder_rule_followups.py .claude/hooks/tests/test_t363_folder_level.py .claude/hooks/tests/test_pre_tool_sensitive_path.py .claude/hooks/tests/test_t316_list_self_protect.py .claude/hooks/tests/test_t314_fix_round.py .claude/hooks/tests/test_t314_online_approval.py tests/test_subagent_sandbox_profile.py tests/test_tracks.py` | `283 passed, 317 subtests passed in 51.87s` (round 1: 280 passed, 308 subtests; +3 tests = the three `test_fix_*`) |
| Round 1 probes re-run | scratchpad `probe_t376.py` against `acd3a538` | link to approvals ASK; `$P` variable ASK; `Pending/` ASK (all three were PASS in round 1) |
| New probes | scratchpad `probe2_t376.py`, `probe3_t376.py` | P3-1, P3-2, P3-3 above (`Sensitive-Approvals.json` PASS+log; symlinked root ASK; link-to-list read PASS) |
| Wider hooks suite | not re-run; round 1 recorded the `test_live_memory_md_is_within_budget_today` failure as pre-existing on `main` and the diff does not touch `memory/` | n/a |
