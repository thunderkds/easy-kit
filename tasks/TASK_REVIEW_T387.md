# TASK_REVIEW — T387: The sensitive list asks only for `.env`, secrets, keys and production configs

> Sibling of `tasks/TASK_GUIDE_T387.md`. Filled by the reviewer at Stage 4.
> Reviewed: `main...5fd908e371c76bfc017a9a136444cf7a68f23af7` (base `554526ca`). Reviewer: `Reviewer: T387`, 2026-11-28.

---

## Verdict

**Changes requested.** P0: 0. P1: 1. P2: 3. P3: 4. No safe fix was applied (the spawn allowed this file only).

The list does what AC 1-5 enumerate. The blocker is one production-config class that asked before this change and is silent after it (`*.tfvars`).

## code-review

`lane: C2, 12 files, 342 lines, FITS; unpredicted: .claude/hooks/tests/test_pre_tool_sensitive_path.py, .claude/hooks/tests/test_t314_fix_round.py, .claude/hooks/tests/test_t314_online_approval.py, tasks/TASK_GUIDE_T387.md, tests/test_site_story.py, tests/test_site_visual_first.py, tests/test_subagent_sandbox_profile.py`
The unpredicted test files fall under the guide's "Pre-existing pin tests" row. No escalation.

Entry point `.claude/sensitive-paths.txt`: in the diff, reachable (the hook and `scripts/gen_sandbox_profile.py` read it). Startup-reads check: N/A (the Supervisor implemented).

Personas run by one reviewer (no independent second verifier): correctness, testing, maintainability, standards, security, adversarial. Skipped: performance (no code change; walk time measured below), migration, API, UI, over-engineering (no new code unit).

### P0 — Must Fix

None.

### P1 — Should Fix

| # | File | Finding | Confidence | Action |
|---|------|---------|------------|--------|
| 1 | `.claude/sensitive-paths.txt:22-24` | Production Terraform variable files are now silent. `terraform/prod.tfvars`, `infra/prod.tfvars`, `terraform/envs/production.tfvars` and `terraform/app.prod.tfvars` gave `ask` on `main` (through `infra/**` / `terraform/**`) and give no output now, for a Write and for `cat terraform/*.tfvars`. The sandbox profile also drops their `Read`/`Edit` deny. The user asked for "the prod, production config" to keep prompting; these files are production configs and often hold secrets. The guide's cut list does not name them. `tfvars` is in no brace list. | 75 (behaviour 100; 75 for "this is a production config the user meant") | Add `tfvars` to both production brace lists, add `terraform/prod.tfvars` to `ASKS` (red first), update the list pin, regenerate the profile. Or the user confirms the cut and the cut list names it. |

### P2 — Recommended

| # | File | Finding | Confidence | Action |
|---|------|---------|------------|--------|
| 2 | `skills/craft-spawn-prompt/references/sandbox.md:41-42`, `scripts/gen_sandbox_profile.py:21-22` | Stale text: both say "(`.env.example` is denied too)". The `!.env.example` and `.env.*` lines are gone, so no deny matches `.env.example`. The guide's "Stale references" edge case is not met. | 100 | Reword both: keep the "a `!` negation cannot be expressed" rule, drop the `.env.example` example. |
| 3 | `.claude/sensitive-paths.txt:21-24` | Common production names stay silent: `appsettings.Production.json` (the .NET name; matching is case-sensitive), `docker.prod.env` and `app.production.env` (only exact `prod.env` / `production.env` are listed), `production.properties` (the prefix line has no `toml`/`properties`). All were silent on `main` too, so this is no regression. The cut list names only `environment.prod.ts`, `prod.toml` and `prod/` folders. | 75 | Add the patterns, or name these spellings in the cut list and tell the user. |
| 4 | `tests/test_subagent_sandbox_profile.py:264` | Weakened pin. The old anchor `Edit(terraform/**)` was the list's last deny, so it proved that all list denies come before the protected ones. `Edit(**/*.key)` is not the last one. Checked: with the protected denies moved to just after `*.key` in the profile, `test_t364_hook_protected_patterns_are_denied_for_edit` still gives `1 passed`. The guide says "Never weaken what a case proves". | 100 | Anchor on `Edit(**/*_production.properties)`, or on the last glob read from the list. |

### P3 — Optional

| # | File | Finding | Confidence | Action |
|---|------|---------|------------|--------|
| 5 | `.claude/sensitive-paths.txt:24` | Over-ask: `config/pre-prod.yml`, `config/non-production.yml`, `infra/pre-prod.yml` and `infra/non-production.tf` ask (the `-prod` / `-production` suffix). AC 3 says non-production files under `infra/` and `terraform/` are silent. The direction is safe. | 100 | Accept and note it, or add `!` lines (the sandbox profile cannot express them). |
| 6 | `.claude/hooks/tests/test_t387_prompt_list.py:16-22` | No behaviour case for the suffix line's `tf`, `toml` or `properties`: removing `,toml,properties`, or `tf`, leaves this file green (mutation run below). Only the list-text pin catches it. | 100 | Add one `ASKS` path per extension. |
| 7 | `.claude/sensitive-paths.txt` with `pre_tool_sensitive_path.py` `dequoted_tokens` | `echo k > .env.$APP_ENV` and `cp .env.example .env.${ENV}` asked on `main` and are silent now, although they can create `.env.production`. This is the hook's recorded built-part limit (T375), now reachable for `.env.*`. Likewise `.env.PRODUCTION`, `.env.prd` and `.env.local.production` no longer ask. | 100 | Tell the user; no hook change in this task. |
| 8 | `.claude/hooks/tests/test_t363_folder_level.py:8-9` | The docstring says the `FixRoundTest` fixture holds "the shipped list"; it now writes the broad test list. | 100 | Reword the comment. |

### Needs validation

None.

## security-review (Risk High)

Lower-trust actor: the agent (Supervisor session or sandboxed sub-agent). Boundary: the hook's `ask` and the sandbox profile's deny rules. Method: the diff, the whole hook, the generator, and the real hook run through stdin with the `main` list and the new list side by side.

| Lead | Outcome | Severity | Reason |
|------|---------|----------|--------|
| Production `*.tfvars` can be read or written with no ask (finding 1) | confirmed | Medium | Needs an agent action on that file; the normal permission flow still applies. |
| Sandboxed sub-agents can now `Read` and `Edit` `.env.local`, other non-prod `.env.*`, `infra/**`, `terraform/**` (state files included) | rejected as a defect (AC 5 and the user's choice), but tell the user | n/a | Option 1 warned that `.env.local` often holds real secrets. The user's question was about the prompt; the sandbox deny change follows from AC 5 and was not asked separately. Network stays blocked by the profile. |
| The change opens the guard's controls | rejected | n/a | `PROTECTED_PATTERNS` is unchanged; the list and the approval file still ask (`test_control_files_still_ask`). |
| Dequoted, brace or symlink forms of listed files pass | rejected | n/a | `cat .en''v`, `echo x > .env.pro''d`, `cat .env.{local,prod}` and `.env` symlinked to `.env.local` still ask. |
| The longer list makes the folder walk time out (a timed-out hook is silent) | rejected | n/a | `rm -rf` on 19,000 files: 1.12 s with the old list, 2.38 s with the new one. |

Hardening notes (not findings):
- `.claude/sensitive-paths.txt` is a `MANIFEST` path (`MANIFEST:47`). Once this is on `main`, an Update in another project replaces an unedited list, so its protections narrow with no separate release step. The guide puts releasing out of scope.
- `skills/settings-setup/profiles.json` still denies `Read(./.env.*)` (out of scope). A project with those profiles still blocks a read of `.env.local`.

Cut list read: it does not drop error handling or validation. It omits `*.tfvars` and the spellings of finding 3.

---

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass / ☐ fail | `.claude/hooks/tests/test_t387_prompt_list.py` (AC 1-4), `tests/test_subagent_sandbox_profile.py` (AC 5), list pin in `.claude/hooks/tests/test_pre_tool_sensitive_path.py`. Gaps: findings 1, 4, 6. |
| Verification command run | ☑ pass / ☐ fail | The guide's command in the worktree: `1366 passed, 450 subtests passed in 128.07s (0:02:08)`. `python3 scripts/gen_sandbox_profile.py --check` exit 0. |
| Negative cases hold | ☑ pass / ☐ fail | Scratch clone at red commit `50eb2b45`, `test_t387_prompt_list.py` + `test_pre_tool_sensitive_path.py`: `11 failed, 36 passed, 43 subtests passed` (`.env.local`, `.env.development`, `infra/main.tf`, `prod.env` and others fail on the old list). Mutations at head (`git diff --stat` showed 1 file changed each time): dropping any one of the 8 list lines fails `test_t387_prompt_list.py` (1 to 4 failures). Dropping only `,toml,properties` or `tf` from the suffix line: `4 passed` (finding 6). |
| verify | ☐ pass / ☐ fail / ☐ N/A | [leave it: the auto verify hook writes this row, with its run record. If you ran /verify yourself, tick pass and make the whole Notes cell "/verify by the user, session <id>, commit <sha>" (the full 40-character commit). The merge gate counts no other row, even with the word "pass" in it] |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass / ☐ fail | Reviewed: the 12 changed files, the hook, the generator, the tests that import the changed fixtures, and a `git grep` for the old patterns. Skipped: unrelated modules. |
| Full smoke suite still green (no regression) | ☑ pass / ☐ fail | No regression from this diff. The suite is **not** all green; every failure also happens without the diff or outside this worktree. `.claude/hooks/tests` in the worktree: `11 failed, 6109 passed, 7 skipped, 450 subtests passed in 457.99s`; 6 of them (4 `test_memory_channel_and_budget.py`, 1 `test_token_audit_format.py`, 1 `test_merge_gate_guard.py`) fail with the same names at base `554526ca` and at head in a scratch clone; the other 5 (`test_bugfix_evidence_parity.py`, `SystemExit: 0`) fail in the worktree, passed in the clone at both commits, and the diff touches neither the test, the merge gate nor `lib/`. `tests/` in a scratch clone: `90 failed, 2309 passed` at base and at head, identical failure names; in the worktree `test_token_meter.py` and the three `test_plugin_*` files pass (`178 passed`), leaving `test_site_story.py` (2 lost `repository-layout` texts) and `test_site_visual_first.py` (`repository-layout: 157` words), both printed the same way at base. Shell suites of the CI workflow in the clone at head: all exit 0 (`test_one_command_menu.sh` was cut off by my 150 s limit once, then `22 passed, 0 failed` at base and head). Not run: `shellcheck` and the pull-request-only Done-task re-run. |
| **Companion score (easy-verifier)** | ☐ pass / ☐ fail / ☑ N/A | Not run: this review session had no companion scoring tool. |
| **UI: Visual regression (diff or verdict pasted)** | ☐ pass / ☐ fail / ☑ N/A | No UI component: one sentence in `site/docs.html` changed. |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☐ pass / ☐ fail / ☑ N/A | Same reason. |
| **UI: Responsiveness at target viewports** | ☐ pass / ☐ fail / ☑ N/A | Same reason. |

---

## Demonstration

**BEFORE**: reviewer re-run on 2026-11-28 at red commit `50eb2b45` (old list, new tests), after implementation, in a scratch clone: `11 failed, 36 passed, 43 subtests passed in 9.23s`, among them `SUBFAILED(path='.env.local')` and `SUBFAILED(path='deploy/prod.env')`. The old list held `.env.*`, `!.env.example`, `infra/**`, `terraform/**`.

**AFTER**: at `5fd908e3` the guide's Verification Command prints `1366 passed, 450 subtests passed`.

**DELTA**: a user is no longer asked by this hook about `.env.local`, other non-production `.env.*` files, or non-production files under `infra/` and `terraform/`.

**WITNESS**: `Reviewer: T387`, 2026-11-28 (own runs; no event-trace file for T387 was in the worktree).
