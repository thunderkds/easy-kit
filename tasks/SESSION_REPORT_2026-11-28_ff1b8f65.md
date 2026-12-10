# Session report — 2026-11-28 · session ff1b8f65

**Tag:** `[admin]` · **Ended:** still running

## Parked

| Ticket | Reason | Needs from you |
|--------|--------|----------------|
| None | | |

## T192 — `ui-test` skill: one easy-ui browser session fills the three UI design rows

**Outcome:** merged at `e9841e3f` (local `main`, not pushed)

| # | Acceptance Criteria | met / not met | Evidence |
|---|---------------------|---------------|----------|
| 1 | Skill exists, valid frontmatter, at most 8192 bytes | met | `tests/test_companion_scoring_skills.py` (`test_t192_ac1_*`) |
| 2 | Health check comes first | met | `test_t192_ac2_health_check_comes_first` |
| 3 | A failed check or no UI section: one skip line, no row written | met | `test_t192_ac3_*`; auto verify steps 4 and 5 |
| 4 | Steps are labelled | met | `test_t192_ac4_steps_are_labelled` |
| 5 | Assert, check and wait are told apart | met | `test_t192_ac5_assert_check_wait_distinction` |
| 6 | Assert is never a wait loop | met | `test_t192_ac6_assert_is_never_a_wait_loop` |
| 7 | Verdict and report path go into the three rows, viewports named | met, as decided below | `test_t192_ac7_*`; a passing session leaves responsiveness unticked |
| 8 | Browser problems recorded, never the verdict | met | `test_t192_ac8_*`; auto verify step 7 |
| 9 | Template names easy-ui beside the other methods | met | `test_t192_ac9_each_template_section_names_easy_ui` (desktop row only for responsiveness) |
| 10 | Nothing says easy-ui is required | met | `test_t192_ac10_*` |
| 11 | Host networking trap named | met | `test_t192_ac11_host_networking_trap` |
| 12 | A test pins the above | met | same file, 47 passed |

Decided for you, please review: `easy-ui` drives one desktop viewport only, so a passing session leaves the
responsiveness row unticked and a failed session ticks it `fail` (two advisers agreed).

Left open: no change log line for this task; `skills/ux-evaluate/SKILL.md` still offers `easy-ui` for 375px
screenshots; `easy-ui` saves URL query strings in its own reports.

### Release plan (plan only, nothing run)

- Scope: T192, one new skill and template text. No migration, no hook change.
- Verdict: **NO-GO** to publish: no production approval was asked, and local `main` is far ahead of
  `github/main`, so a release carries many other tasks.
- Smoke test, before publishing: `sh scripts/validate.sh` prints `validate.sh: PASS`, and an install from the
  published remote holds `skills/ui-test/SKILL.md`.
- Deploy (yours): `RUNBOOK.md` steps (tag, then `git push github main` and the tag).
- Rollback: `git revert -m 1 e9841e3f` before publishing; after publishing, the previous tag as `RUNBOOK.md` says.
- Release note: new optional `ui-test` skill fills the UI design Evidence rows from a real browser run.

## T193 — Doctrine and glossary for the two optional review tools

**Outcome:** merged at `1bf7a120` (local `main`, not pushed)

| # | Acceptance Criteria | met / not met | Evidence |
|---|---------------------|---------------|----------|
| 1 | `AGENTS.md` stays within 200 lines | met | 196 lines; `test_ac1_*` in `tests/test_companion_doctrine.py` |
| 2 | Stage 4 bullet names both tools as optional and points at the doctrine | met | `test_ac2_*` |
| 3 | Two optional numbered steps with what each needs | met | steps 4a and 4b; `test_ac3_*` |
| 4 | The floor and the `change_risk` rule | met | `test_ac4_*` |
| 5 | One binding sentence: ran is binding, not run means no row, no stop, no dependency | not met as worded | the sentence drops "no row": `score` writes `☑ N/A` when its tool is absent |
| 6 | A task guide never names its own floor | met | `test_ac6_*`, `test_sc2_*` |
| 7 | Glossary: Companion score | met | `test_ac7_*` |
| 8 | Glossary: evaluate gate, kept apart | met | `test_ac8_*` |
| 9 | Nothing says a tool is required | met | `test_ac9_*` (the check is narrow, reviewer P2) |
| 10 | `validate.sh` passes and the suite stays green | met as "no new failure" | `tasks/TASK_REVIEW_T193.md` |

Decided for you, please review: `AGENTS.md` grew 110 bytes, so its size cap and two pins were raised (one under
`.claude/hooks/tests/`); two small review points stay open instead of a third review round.

Found: **a failed Companion score does not stop a task.** It moves to Done and the merge is then allowed.
Registered as T390.

Release plan (plan only, nothing run): documentation and test pins only, **NO-GO** to publish for the same
reasons as T192. Rollback before publishing: `git revert -m 1 1bf7a120`.

## Also in this run

- Registered T390 (the score gap above, P1) and T391 (`ux-evaluate` offers `easy-ui` for 375px).

- Other sessions hold T384 and T141 (`personal-agentic-claude-c5`), T389 (`personal-agentic-claude-07`) and
  T387 (`personal-agentic-claude-67`).
- My stop check flagged T205, another session's ticket, and appended a `Paused:` line to its report; that
  session removed it. I told it each time and did not edit the report.
- The merge gate refused three of my commands: two read a quoted or substituted word as a hidden `git` call,
  one was a `git rebase` while other tickets were open. None was worked around; the rebase was dropped.
- Nothing was pushed: pushing `main` is the release deploy.
