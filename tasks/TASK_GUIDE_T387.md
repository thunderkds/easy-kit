# TASK_GUIDE — T387: The sensitive list asks only for `.env`, secrets, keys and production configs
**Date**: 2026-11-28
**Complexity Level**: C2
**Risk Level**: High
**Priority**: P1
**Assigned agent**: Supervisor
**Agent guide**: `agents/common-infrastructure.md`

---

## Mandatory Startup (Do Not Skip)

Read this file, `.claude/sensitive-paths.txt`, the header of `.claude/hooks/pre_tool_sensitive_path.py` and `scripts/gen_sandbox_profile.py`.

---

## Requirement (Pillar 1 — Adapt the requirement)

User, 2026-11-28: "for the sensitive path, we must auto approve or just raise with the .env only I think, the .env.local or another should be approve".
The Supervisor asked which files should still prompt. The user answered: "1, but adding the prod, production config".
Option 1 was: "Prompts for .env, secrets/ folders, *.pem and *.key. Passes .env.local and other .env.* files, prod configs, infra/ and terraform/. Note: .env.local often holds real secrets."

**Restated intent**:
> The shipped list asks only for `.env`, `secrets/` folders, `*.pem`, `*.key` and production config files. Everything else the old list named passes without this hook asking.

**Assumption** (the user did not answer the scope question): the change is the kit default, which was the recommended option.

**Out of scope**:
- The hook's code (one docstring sentence excepted) and its always-protected control files.
- The `permissions.deny` rules of `skills/settings-setup/profiles.json`.
- Releasing to other projects.

**Requirement Refs**: none (`PRD.md` does not exist; the request above is the source).

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Restated intent confirmed to match the user's request (the user's answer quoted above)
- [x] Domain terms align with `PROJECT_SPEC.md` glossary (no new term)
- [x] Every Acceptance Criterion below traces to a line in the Requirement
- [x] All Requirement Refs exist in `PRD.md` (none)

---

## Dependencies & Reachability

**Depends on**: None
**Entry point**: `.claude/sensitive-paths.txt`

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | With the shipped list, a Write, an Edit and a Bash write of `.env`, `secrets/` files, `*.pem` and `*.key` ask | option 1 |
| 2 | A production config asks: `prod*.{yml,yaml,json,tf,tfvars}`, a `prod` or `production` suffix (`app.production.json`, `application-prod.yml`), `.env.prod*`, `prod.env`, `production.env` | "adding the prod, production config" |
| 3 | `.env.local`, `.env.development`, `.env.test`, `.env.example`, and non-production files under `infra/` and `terraform/` are silent | "the .env.local or another should be approve" |
| 4 | The hook's control files still ask | the question stated they keep prompting |
| 5 | The sub-agent sandbox profile is regenerated from the list | existing rule: generated, never hand-copied |

---

## Evaluation & Acceptance (How we know the agent worked correctly)

### Success Criteria (observable, pass/fail)

| # | Given (input/state) | Expect (output/behavior) | How it's checked |
|---|---------------------|--------------------------|------------------|
| 1 | a file of AC 1 or AC 2 | `permissionDecision: ask` | automated test |
| 2 | a file of AC 3 | no output | automated test |

### Verification Command (exact, runnable)

```bash
python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t387_prompt_list.py .claude/hooks/tests/test_pre_tool_sensitive_path.py .claude/hooks/tests/test_t3*.py tests/test_subagent_sandbox_profile.py tests/test_pull_moments.py tests/test_hooks_from_plugin.py tests/test_plugin_init.py
```

---

## Approach

**Pattern reference**: `.claude/hooks/tests/test_pre_tool_sensitive_path.py` — drive the hook through stdin in a temp project holding the shipped list.
**Vital slice**: the list file; the hook already reads it.
**Cut list**:
- Production configs in other spellings (`environment.prod.ts`, `prod.toml`, `prod/` folders without a `prod` file name).
- `products.json` still asks: the `prod*` line keeps its old reach.
- `appsettings.Production.json` (matching is case-sensitive), `docker.prod.env`, `app.production.env` and `production.properties` do not ask. They did not ask on the old list either.
- `pre-prod` and `non-production` file names ask (the `-prod` / `-production` suffix). The direction is safe.
- `.env.$APP_ENV`, `.env.PRODUCTION`, `.env.prd` and `.env.local.production` no longer ask.
- No `site/docs.html` change-log line: its test needs the board row, and the open T379 branch edits the same file.

---

## Edge Case Checklist

- [ ] `.env.example` stays silent after its `!` line is removed
- [ ] `infra/prod.tf` asks although `infra/**` is gone
- [ ] A symlink to `.env` still asks
- [ ] Pin-test pre-flight: the `Pre-existing pin tests` row below is filled
- [ ] Stale references: grep for the old patterns in docs and comments

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `.claude/sensitive-paths.txt` | the new list |
| `templates/subagent-sandbox.settings.json` | regenerated |
| `site/docs.html` | the "What the list covers" sentence |
| `.claude/hooks/pre_tool_sensitive_path.py` | the same sentence in the docstring only |
| `scripts/gen_sandbox_profile.py`, `skills/craft-spawn-prompt/references/sandbox.md` | drop the stale `.env.example` example (review finding 2) |
| `.claude/hooks/tests/test_t387_prompt_list.py` | new tests |
| Pre-existing pin tests | `test_pre_tool_sensitive_path.py` (list pin, cases that use `.env.local` and `infra/`), `test_subagent_sandbox_profile.py` (`terraform/**` ordering anchor), other tests that copy the shipped list and use a dropped path: repoint to a listed path, or give the fixture its own list. Never weaken what a case proves. |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `.claude/settings.json` | carries the user's uncommitted change in the main checkout |

---

## Test Plan

Write `test_t387_prompt_list.py` first and see AC 3 fail on the old list. Then change the list, regenerate the profile, repoint pin tests and run the Verification Command.

---

## Completion Checklist

- [ ] Implementation done
- [ ] Reviewer spawn (`Reviewer: T387`)
- [ ] `security-review` (Risk High)
- [ ] Tests pass, output in `tasks/TASK_REVIEW_T387.md`
- [ ] Auto verify
- [ ] Memory updated
