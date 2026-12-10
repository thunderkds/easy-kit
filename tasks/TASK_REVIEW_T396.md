# TASK_REVIEW — T396: A Codex project receives its activated packs' skills

Reviewer: fresh-context, alone, from the repo only. Commit reviewed: `6ccd5353fa08147863433f3812725c65d083f4b2` (`main...6ccd5353`, 3 files: `lib/harness-fetch.sh`, `tests/test_t396_codex_pack_skills.sh`, `tasks/TASK_GUIDE_T396.md`).
Skills applied: code-review, security-review (Risk Medium), bounded to `harness_project_manifest` and its two callers (`setup.sh:192` `install_harness_projections`, `lib/harness-update.sh:813` `reproject_harnesses`) and their tests.

## Auto decisions

Mode: auto
1. project every skill folder of the project's `skills/` that the kit does not ship (not only folders named in `packs/*/skills/`): simpler, and AGENTS.md says Codex gets the project's `skills/` — RULE: AGENTS.md § Non-Claude CLIs
2. kept `cp -RL` (reviewer P3-1, P3-2): ADR-0001 asks for real files in a projection, never links; `-RH` would leave nested links; `.codex/skills/` is local and gitignored — RULE: MANIFEST comment / ADR-0001
3. `architecture-docs` (8,818 bytes) stays skipped by the 8 KB cap with the existing named warning; shortening it is pack content, on the cut list — RULE: tasks/TASK_GUIDE_T117.md § Edge Case Checklist
4. built on `main` without T117: the fix does not need its code; T117's `select-packs` sentence "A Codex project does not get an activated pack's skills yet" must go when the second of the two merges — RULE: tasks/TASK_GUIDE_T396.md § Dependencies
Checks: `bash tests/test_t396_codex_pack_skills.sh` 11 passed, 0 failed (5 failed before the fix); `test_harness_projection.sh` 41/0, `test_pack_catalog.sh` 16/0, `test_manifest_exclusions.sh` 8/0, `test_t098_harness_presence.sh` 20/0, `test_cli_and_project_menus.sh` 25/0, `test_install_update_smoke.sh` 9/0, `test_tech_lead_pack.sh` 12/0
Memory: nothing new
Not done: merge (the owner's: [ticket] never merges); push (not done: `origin` is the public kit repo); auto verify: ☑ pass (session 03dc4356-1e17-4abf-abbb-757f9058154d, commit c7b2880fecdf99e6dbe6047388fa4e41c50056c7)
Paused: done not moved — report incomplete: auto verify slot

## Verdict: PASS (no P0, P1 or P2; three P3 notes)

## Findings

| Sev | file:line | Finding / failure scenario |
|-----|-----------|----------------------------|
| P3 | `lib/harness-fetch.sh:~523` (`_harness_project_entry "$_entry" -RL`) | `cp -RL` also follows symlinks nested inside a project skill, not just the skill folder itself. Scenario (security): a third-party pack skill carries `leak -> ~/.ssh/id_rsa`; `select-packs` copies it with its link into `skills/`; the next Update materializes the secret file's content as a real file in `.codex/skills/<skill>/leak`. The result stays in the project tree and `.codex/skills/` is gitignored, so exposure is local and low. `cp -RH` (follow only the top-level link) meets the guide's edge case "a symlinked project skill is copied as files" without following nested links. Not blocking. |
| P3 | `lib/harness-fetch.sh:~411-414` | A dangling symlink inside a project skill makes `cp -RL` print `cp: cannot stat ...` and exit non-zero. The status is ignored (callers use `|| {`, which disables `set -e`), so the skill is projected without that file and counted in "Projected N item(s)". Reproduced with `skills/brk/dead -> /nonexistent`: `rc=0`, `brk/SKILL.md` present, `dead` absent. Visible on stderr, not silent; with `set -e` active in a direct caller the function aborts instead. Not blocking. |
| P3 | `tasks/TASK_GUIDE_T396.md` Edge Case Checklist | The checklist boxes are unticked, and the `Pre-existing pin tests` row the checklist cites does not exist in the guide. The three named pin tests were run anyway (below) and pass, and no fixture needed a count change. Paper trail only. |

No finding on: word splitting or glob in names (reproduced: `sp ace`, `g*b` projected, rewrite gives `skills/sp ace/a`); same-path source and target (no double count, `[ -e "$_src/name" ] && continue` skips kit names); the `$_name`/`$_size` globals shared by the helper (no clash with the caller's `_src _dst _rel _entry`); `rm -rf "${_dst:?}/${_name:?}"` (unchanged guard, `_name` is a basename); MANIFEST untouched (`packs` has no `codex=` pair; AC4 and `test_pack_catalog.sh` M1/M2 hold); `.claude/settings*.json` and `.claude/hooks/` untouched.
Also noted, not a defect: the project loop runs for any harness whose MANIFEST `skills` line has a pair, not only Codex. Today only `codex=` exists, so the effect is Codex only.

## Acceptance Criteria trace

| AC | Where checked | Result |
|----|---------------|--------|
| 1 Update projects a project-only skill | `tests/test_t396_codex_pack_skills.sh` "AC1: Update projects..." | pass |
| 2 Reinstall | "AC2: Reinstall projects..." | pass |
| 3 rewrite and 8 KB cap, named warning | "AC3" x2 (rewrite; oversize skipped by name) | pass |
| 4 inactive pack not projected | "AC4: an inactive pack skill is not in .codex/skills/" (before and after) | pass |
| 5 kit skill from the kit | "AC5: a kit skill is projected from the kit..." | pass |
| 6 no `SKILL.md` not projected | "AC6" | pass |
| 7 Claude-only unchanged | "AC7: a Claude-only project gets no .codex/" | pass |

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `tests/test_t396_codex_pack_skills.sh` — `11 passed, 0 failed` (AC1-AC7 rows above) |
| Verification command run | ☑ pass | `bash tests/test_t396_codex_pack_skills.sh && bash tests/test_harness_projection.sh && bash tests/test_pack_catalog.sh` from `/home/hungnguyenhuu/workspace/pets/wt-T396`: `11 passed, 0 failed` / `test_harness_projection.sh: 41 passed, 0 failed` / `16 passed, 0 failed`; chain exit 0 |
| Negative cases hold | ☑ pass | Mutation on a scratch copy (not the worktree): `git diff --stat` = `lib/harness-fetch.sh \| 2 +-` (project-loop condition replaced by `if false; then`). Result: `6 passed, 5 failed` — `FAIL: AC1: Update left the activated pack skill out of .codex/skills/`, `FAIL: AC2: Reinstall left ...`, `FAIL: AC3: the projected pack skill kept ${CLAUDE_SKILL_DIR}`, `FAIL: AC3: the oversize project skill was not skipped by name`, `FAIL: AC1: a linked project skill was not projected as real files`. Worktree is unmutated (`git status --short` empty before this file). Manual edge runs on `harness_project_manifest`: space and glob names pass; dangling link = P3 above |
| verify | ☑ pass | auto-run by hook, session 03dc4356-1e17-4abf-abbb-757f9058154d, commit c7b2880fecdf99e6dbe6047388fa4e41c50056c7, log .claude/verify-runs/T396-c7b2880fecdf.log — pass |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | Reviewed: `lib/harness-fetch.sh` diff, `setup.sh:180-200`, `lib/harness-update.sh:795-830`, the three pin tests (`test_harness_projection.sh`, `test_pack_catalog.sh`, `test_manifest_exclusions.sh`), and the other suites that mention codex. Skipped: pack contents, `select-packs` (T117, not on main), agents |
| Full smoke suite still green (no regression) | ☑ pass | Run: `test_manifest_exclusions.sh` `8 passed, 0 failed`; `test_shellcheck_clean` `PASS — exit 0`; `test_readme_current` `ALL PASS`; `test_t098_harness_presence.sh` `20 passed, 0 failed`; `test_install_update_smoke.sh` `9 passed, 0 failed`; `test_cli_and_project_menus.sh` `25 passed, 0 failed`. The other suites in `tests/` were not run (they do not reference codex or `harness_project_manifest`). Stale-text grep for "does not get an activated pack" / "not from the project's" in `README*`, `site/`, `docs/`, `AGENTS.md`, `skills/`: no match |
| **Companion score (easy-verifier)** | ☑ N/A | Companion tool not run in this review |
| **UI: Visual regression** | ☑ N/A | no UI component |
| **UI: Design-system compliance** | ☑ N/A | no UI component |
| **UI: Responsiveness at target viewports** | ☑ N/A | no UI component |

---

## Demonstration

**BEFORE**: In the mutated copy (project loop disabled, same as the prior behaviour), a Codex project with `skills/pack-skill/SKILL.md` added gets no `.codex/skills/pack-skill` after Update: `FAIL: AC1: Update left the activated pack skill out of .codex/skills/`.

**AFTER**: On the branch, the same step gives `PASS: AC1: Update projects the activated pack skill into .codex/skills/` and `PASS: AC2: Reinstall projects the activated pack skill into .codex/skills/`.

**DELTA**: A Codex user can now activate a pack and find its skills in `.codex/skills/` after the next Install, Reinstall or Update, under the kit's rewrite and 8 KB cap.

**WITNESS**: qa-expert reviewer run, 2026-11-30, in `/home/hungnguyenhuu/workspace/pets/wt-T396`.
