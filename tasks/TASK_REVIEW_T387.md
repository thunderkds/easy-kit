# TASK_REVIEW — T387: The sensitive list asks only for `.env`, secrets, keys and production configs

> Sibling of `tasks/TASK_GUIDE_T387.md`. Filled by the reviewer at Stage 4.
> Reviewed: `main...6e73c7ccdce2568bc39e61b6d5d19fad08bbe607` (base `554526ca`). Reviewer: `Reviewer: T387`, round 2, 2026-11-28.
> Round 1 reviewed `main...5fd908e371c76bfc017a9a136444cf7a68f23af7` and asked for changes (P1: 1, P2: 3, P3: 4). `6e73c7cc` adds only that record to `85309833`.

---

## Verdict

**PASS.** P0: 0. P1: 0. P2: 1. P3: 3. Needs validation: 1. No fix was applied (the spawn allowed this file only).

AC 1-5 hold at this commit. The P1 of round 1 (production `*.tfvars` silent) is fixed. Before the merge, the user should hear the P2: a production file that only its folder marks as production no longer asks.

## Round 1 findings, checked against `6e73c7cc`

| # | Round 1 finding | State | Check at this commit |
|---|-----------------|-------|----------------------|
| 1 (P1) | Production `*.tfvars` silent | fixed | Hook run, old list and new list side by side: `terraform/prod.tfvars`, `infra/prod.tfvars`, `terraform/envs/production.tfvars`, `terraform/app.prod.tfvars` are `ask` / `ask`; `cat terraform/*.tfvars` is `ask` / `ask`. At red commit `86206565` these four paths fail. |
| 2 (P2) | Stale "`.env.example` is denied too" | fixed | `git grep "denied too" -- . ':!tasks'` prints nothing. |
| 3 (P2) | `appsettings.Production.json` and others silent | recorded | Cut list, guide line 87. One sentence there is wrong: new finding 3. |
| 4 (P2) | Weakened order pin in the sandbox test | fixed | `Edit(**/*_production.properties)` is the list's last deny. With the protected denies moved after `*.key`, and again after `*_production.toml`, `test_t364_hook_protected_patterns_are_denied_for_edit` fails (`1 failed`) both times. |
| 5 (P3) | `pre-prod` / `non-production` ask | accepted, recorded | Cut list, guide line 88. |
| 6 (P3) | No behaviour case for `tf`, `toml`, `properties` | fixed | Removing any one suffix extension fails `test_t387_prompt_list.py`. The `yml` gap on the other line is new finding 4. |
| 7 (P3) | `.env.$APP_ENV` and others silent | recorded | Cut list, guide line 89. Seen: `echo k > .env.$APP_ENV` asked on the old list and is silent now in a project with no matching file on disk; it still asks when `.env.prod` exists. Tell the user. |
| 8 (P3) | `test_t363` docstring | fixed | It names the broad test list of `write_broad_list`. |

## code-review

`lane: C2, 15 files, 377 lines, EXCEEDS (files 15 > 14); unpredicted: .claude/hooks/tests/test_pre_tool_sensitive_path.py, .claude/hooks/tests/test_t314_fix_round.py, .claude/hooks/tests/test_t314_online_approval.py, .claude/hooks/tests/test_t363_folder_level.py, tasks/TASK_GUIDE_T387.md, tests/test_site_story.py, tests/test_site_visual_first.py, tests/test_subagent_sandbox_profile.py`
Warn-only. The unpredicted test files fall under the guide's "Pre-existing pin tests" row. No relabel is proposed.

Entry point `.claude/sensitive-paths.txt`: in the diff and reachable (the hook and `scripts/gen_sandbox_profile.py` read it). Startup-reads check: N/A (the Supervisor implemented). Stale-reference sweep: no stale claim about the shipped list found outside the diff (`git grep` for the old patterns and wording; the remaining hits are test fixtures, the hook's pattern-mechanics examples, the out-of-scope `permissions.deny` rules, board history and brainstorming logs).

Test repointing: `write_broad_list` writes the same nine lines as the list on `main`, so the T146, T314, T316 and T363 mechanics cases prove what they proved before. The two site-test entries use the existing exemption maps.

Personas run by one reviewer (no independent second verifier): correctness, testing, maintainability, standards, security, adversarial, performance (added: the pattern count that each path is matched against grew). Skipped: migration, API, UI, over-engineering (the only new code unit is the test helper, with several callers).

### P0 — Must Fix

None.

### P1 — Should Fix

None.

### P2 — Recommended

| # | File | Finding | Confidence | Action |
|---|------|---------|------------|--------|
| 1 | `.claude/sensitive-paths.txt:21-24` | A file that only its folder marks as production is silent: `terraform/env/prod/terraform.tfvars` and `terraform/envs/prod/main.tf` ask on the old list and give no output now. The first is a common Terraform layout and can hold secrets. The cut list records it (guide line 85), and no AC lists the folder form. The user's words, "adding the prod, production config", do not say whether a folder counts. | 75 (behaviour 100) | Tell the user before the merge. If the user wants it, add a line such as `**/{prod,production}/**/*.tfvars`, red test first, and regenerate the profile. |

### P3 — Optional

| # | File | Finding | Confidence | Action |
|---|------|---------|------------|--------|
| 2 | `tasks/TASK_GUIDE_T387.md:85` | Three more production names that asked through `infra/**` / `terraform/**` are silent and not named: `terraform/app-prod.auto.tfvars`, `infra/prod.hcl`, `terraform/prod.tfbackend`. (`prod.auto.tfvars` and `prod.tfvars.json` still ask.) | 75 | Add them to the cut list or to the patterns. |
| 3 | `tasks/TASK_GUIDE_T387.md:87` | "They did not ask on the old list either" is false under `infra/` and `terraform/`: the old list matched `infra/docker.prod.env`, `terraform/app.production.env`, `infra/production.properties` and `terraform/appsettings.Production.json`; the new list matches none. | 100 | Add "outside `infra/` and `terraform/`" to the sentence. |
| 4 | `.claude/hooks/tests/test_t387_prompt_list.py:16-26` | No behaviour case for `yml` on the prefix line: with `yml` removed from `**/prod*.{...}` the file gives `4 passed`. Only the list-text pin in `test_pre_tool_sensitive_path.py` catches it. | 100 | Add `deploy/prod.yml` to `ASKS`. |

### Needs validation

| File | Line | Lead | Missing fact | Safe check |
|------|------|------|--------------|------------|
| `.claude/hooks/pre_tool_sensitive_path.py` with the new list | 389-400 | A Bash call that holds a very long path outside both roots takes much longer to judge: each of its suffixes is matched against 50 `/` patterns (9 before). `cat .env /zz/a/a/…`, two runs on a shared 8-core machine, old / new: 2,000 segments 0.52 and 0.85 s / 6.81 and 5.89 s; 4,000: 4.01 and 3.25 s / 16.25 and 23.56 s; 8,000: 9.05 and 12.85 s / 75.94 and 80.89 s. All still asked when run to the end. A timed-out hook is silent. The growth with length exists on `main`; this list makes it steeper. | The time limit the harness gives this hook (`.claude/settings.json` sets no `timeout`; the default was not measured). | Read the default limit; time the hook at that size. A fix belongs in a hook task, because this task excludes the hook's code. |

## security-review (Risk High)

Done by hand from the diff and real hook runs; the built-in `security-review` skill was not invoked (this session had no skill tool). Lower-trust actor: the agent (Supervisor session or sandboxed sub-agent). Boundary: the hook's `ask` and the sandbox profile's deny rules.

| Lead | Outcome | Severity | Reason |
|------|---------|----------|--------|
| Production `*.tfvars` read or written with no ask (round 1) | fixed | n/a | Four paths ask again, by name pattern; the profile denies them. |
| Production files marked only by folder, or by an unlisted spelling, pass | confirmed, recorded cut (findings 1-3) | Medium | Needs an agent action on the file; the normal permission flow still applies. |
| Sandboxed sub-agents can now `Read` and `Edit` `.env.local`, other non-production `.env.*`, and non-production files under `infra/` and `terraform/` (state files included) | rejected as a defect (AC 3, AC 5 and the user's choice), tell the user | n/a | Option 1 warned that `.env.local` often holds real secrets. The user's question was about the prompt; the sandbox change follows from AC 5 and was not asked separately. The profile still blocks network. |
| The change opens the guard's controls | rejected | n/a | `PROTECTED_PATTERNS` and the hook's logic are unchanged (one docstring line); `test_control_files_still_ask` passes. |
| Quoted, brace or symlink forms of listed files pass | rejected | n/a | `cat .en''v`, `echo x > .env.pro''d`, `cat .env.{local,prod}`, `bash -c 'cat > deploy/prod.env'`, a `.env` link to `.env.local` and a link to `.env.prod` all ask. |
| The longer list makes an ordinary folder walk time out | rejected | n/a | `rm -rf` on 19,190 entries: 0.91 s old, 1.75 s new. A crafted long path is under "Needs validation". |

Hardening notes (not findings):
- `.claude/sensitive-paths.txt` is a `MANIFEST` path (`MANIFEST:47`). Once this is on `main`, an Update in another project replaces an unedited list, so its protections narrow with no separate release step. The guide puts releasing out of scope.
- `skills/settings-setup/profiles.json` still denies `Read(./.env.*)` (out of scope). A project with those profiles still blocks a read of `.env.local`.
- Not run: a real sandboxed sub-agent spawn with the regenerated profile (115 deny entries). Its checks here are the generator and its tests.

Cut list read: it drops no error handling and no validation. Gaps: findings 1-3.

**Supervisor note (2026-11-28, after round 2).** No code or guide change follows this review, because it would need a new reviewer. Corrections to the guide's cut list are recorded here:
- `terraform/app-prod.auto.tfvars`, `infra/prod.hcl` and `terraform/prod.tfbackend` asked before and are silent now (finding 2).
- "They did not ask on the old list either" holds only outside `infra/` and `terraform/` (finding 3).
- Findings 1-4 and the "Needs validation" lead are open. The user decides about finding 1 before the merge.

---

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass / ☐ fail | `.claude/hooks/tests/test_t387_prompt_list.py` (AC 1-4), `tests/test_subagent_sandbox_profile.py` (AC 5), list pin in `.claude/hooks/tests/test_pre_tool_sensitive_path.py`. One minor gap: finding 4. |
| Verification command run | ☑ pass / ☐ fail | The guide's command in the worktree at `6e73c7cc`: `1366 passed, 458 subtests passed in 127.74s (0:02:07)`. `python3 scripts/gen_sandbox_profile.py --check` exit 0. (A first run in a scratch clone with no local `main` branch gave `1 failed, 1365 passed`: `test_t324_test_run_not_work.py` needs that ref; with it, that file gave `149 passed`.) |
| Negative cases hold | ☑ pass / ☐ fail | Scratch clone, `test_t387_prompt_list.py` + `test_pre_tool_sensitive_path.py`: at `50eb2b45` (old list, new tests) `11 failed, 36 passed, 43 subtests passed`; at `86206565` `5 failed, 35 passed, 58 subtests passed` (the four `tfvars` paths and the list pin). Mutations at head (`git diff --stat` showed 1 file changed each time) on `test_t387_prompt_list.py`: dropping any one of the 8 list lines fails (1 to 7 failures); re-adding `.env.*`, `infra/**` or `terraform/**` fails; removing any one other extension, separator or word fails; removing `yml` from the prefix line gives `4 passed` (finding 4). AC 5: one line added to the list without regenerating (`1 file changed, 1 insertion(+)`) gives `gen_sandbox_profile.py --check` exit 1 and `3 failed, 17 passed` in `test_subagent_sandbox_profile.py`. |
| verify | ☐ pass / ☐ fail / ☐ N/A | [leave it: the auto verify hook writes this row, with its run record. If you ran /verify yourself, tick pass and make the whole Notes cell "/verify by the user, session <id>, commit <sha>" (the full 40-character commit). The merge gate counts no other row, even with the word "pass" in it] |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass / ☐ fail | Reviewed: the 16 changed files, the hook, the generator, the tests that read the shipped list or import the changed fixtures, and a `git grep` for the old patterns. Skipped: unrelated modules. |
| Full smoke suite still green (no regression) | ☑ pass / ☐ fail | No regression from this diff. The suite is **not** all green. Scratch clones, head `6e73c7cc` against base `554526ca`: `.claude/hooks/tests` head `6 failed, 6114 passed, 7 skipped, 458 subtests passed`, base `6 failed, 6110 passed`, identical failure names (4 `test_memory_channel_and_budget.py`, 1 `test_merge_gate_guard.py`, 1 `test_token_audit_format.py`). `tests/` head `90 failed, 2309 passed`, base `91 failed, 2308 passed`; every head failure also fails at base (the one extra at base is `test_t372_start_stamp_run.py::test_ac4_...`). `test_site_story.py` and `test_site_visual_first.py` print the same two messages at both commits. In the worktree, `test_token_meter.py` and the three `test_plugin_*` files that fail in the clones pass (`178 passed`). CI shell steps in the head clone: `shellcheck`, `scripts/validate.sh`, `scripts/smoke-install.sh`, all 19 `bash tests/*.sh` suites and `tests/test_ci_wires_shell_suites.py` exit 0. Not run: the pull-request-only Done-task re-run. Not combined with current `main` (`7aac19b4`): the one file both sides changed is `site/docs.html`, in separate line ranges; `git merge-tree` was refused by the parked-ticket gate and no other combination was tried. |
| **Companion score (easy-verifier)** | ☐ pass / ☐ fail / ☑ N/A | Not run: this review session had no companion scoring tool. |
| **UI: Visual regression (diff or verdict pasted)** | ☐ pass / ☐ fail / ☑ N/A | No UI component: one sentence in `site/docs.html` changed. |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☐ pass / ☐ fail / ☑ N/A | Same reason. |
| **UI: Responsiveness at target viewports** | ☐ pass / ☐ fail / ☑ N/A | Same reason. |

---

## Demonstration

**BEFORE**: the old list held `.env.*`, `!.env.example`, `infra/**`, `terraform/**`. Reviewer re-run on 2026-11-28, after implementation, at red commit `50eb2b45` (old list, new tests) in a scratch clone: `11 failed, 36 passed, 43 subtests passed`. It is a replay of the red commit, not a capture taken before the first implementation commit.

**AFTER**: at `6e73c7cc` the guide's Verification Command prints `1366 passed, 458 subtests passed`.

**DELTA**: a user is no longer asked by this hook about `.env.local`, other non-production `.env.*` files, or non-production files under `infra/` and `terraform/`.

**WITNESS**: `Reviewer: T387`, 2026-11-28 (own runs; no event-trace file for T387 was in the worktree).
