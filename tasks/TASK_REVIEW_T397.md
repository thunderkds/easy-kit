# TASK_REVIEW — T397: sensitive-path hook gaps left by the T382 reviews

> Sibling of `tasks/TASK_GUIDE_T397.md`. Filled by the Stage 4 reviewer (`Reviewer: T397`, fresh context).

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `.claude/hooks/tests/test_t397_sensitive_gaps.py` (18 tests, one per AC row). Against the `main` hook, in a scratch copy of `main`: `1 failed` in Ac3 no-blank, `4` in Ac3 heredoc spellings, `4` in Ac4, `2` in Ac6, `4` in Ac7 (counts include subtests). AC 1, AC 2 and AC 5 tests are green on `main`, so they pin what `main` already does; see P3-2. |
| Verification command run | ☑ pass | `python3 scripts/agent_ws.py run -- python3 -B -m pytest .claude/hooks/tests/ -k "sensitive" -q -p no:cacheprovider` -> `61 passed, 6532 deselected, 74 subtests passed in 12.73s`. That selects only 1 test of the T382 file and 18 of T397 (see P3-1), so AC 8 was run wider, next row. |
| Negative cases hold | ☑ fail | The 18 tests pass, but the review found a write that asked on `main` and is silent now (P1-1): `touch -am "$(cat <<'EOF'` newline `.env` newline `EOF` newline `)" infra/main.tf` with `infra/main.tf` predicted. Real `bash` run in the scratch folder: it created `.env`. Edge Case Checklist item 1 of the guide ("a fix for an extra prompt never makes a write silent that asked before") does not hold. |
| verify | ☐ pass / ☐ fail / ☐ N/A | left for the auto verify hook |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | Reviewed: `.claude/hooks/pre_tool_sensitive_path.py` diff, its 17 test files that name the hook, `tests/test_subagent_sandbox_profile.py`, `tests/test_hooks_from_plugin.py`. Skipped: the rest of the repo suite, the other hooks (the diff changes none; `lib/shell_data.py` is read-only here). |
| Full smoke suite still green (no regression) | ☑ pass | The wider run, below: `1108 passed, 626 subtests passed in 66.35s`; plus `131 passed in 17.83s`. Whole repo suite not run. |
| **Companion score (easy-verifier)** | ☐ N/A | not run in this review |
| **UI: Visual regression (diff or verdict pasted)** | ☐ N/A | no UI: a hook and its tests |
| **UI: Design-system compliance (tokens/colors/typography verified)** | ☐ N/A | no UI: a hook and its tests |
| **UI: Responsiveness at target viewports** | ☐ N/A | no UI: a hook and its tests |

---

## Demonstration

**BEFORE** (hook as on `main`, scratch project with the broad list, `infra/main.tf` predicted):

```
echo z > infra/..:main.tf                  -> silent
tee infra/..=x                             -> silent
echo y > .env; tee infra/main.tf:evil      -> ask names only: .env
git commit -m "tidy(infra/main.tf)"        -> ask
rm -rf nm  (link to 12,060 entries)        -> ask "more than 20000 entries"
```

**AFTER** (the commit under review, same project):

```
echo z > infra/..:main.tf                  -> ask: infra/ ...
tee infra/..=x                             -> ask
echo y > .env; tee infra/main.tf:evil      -> ask names .env, infra/main.tf (pattern `infra/**`)
git commit -m "tidy(infra/main.tf)"        -> silent
rm -rf nm                                  -> silent (walked once)
```

**DELTA**: two silent writes (`infra/..:name`, `tee x=...` with a dot piece) now ask; the ask names every path; four extra prompts go away. One write that asked on `main` is silent now (P1-1).

**WITNESS**: reviewer session, 2026-12-02, probes in a temp project against exports of `main` and of `51db27c1`.

---

## Reviewer findings

**Verdict: FAIL** (one P1: a write that asked on `main` is silent, against the guide's own edge case 1).

Commit reviewed: `51db27c152359289f2b3e4178bdc93e6a6cce9c9`, diff `main...51db27c1`. No code changed.
The `Skill` tool was not available in this reviewer session, so `code-review` and `security-review` were done by hand as listed here; no `Skill` call is in the trace. The Supervisor decides whether the merge gate accepts that for Risk High.

### P0 — Must Fix

None.

### P1 — Should Fix

| # | Line | Finding | Confidence | Action |
|---|------|---------|------------|--------|
| P1-1 | 255-256 | **The widened heredoc-message pattern applies to every command, so a write that asked on `main` is silent.** `HEREDOC_MESSAGE_PATTERN` is `(?<=[ \t])(-[A-Za-z]*m \|--message[= ])"$(cat <<'TAG')"` with no check of the command before it. With `infra/main.tf` predicted: `touch -am "$(cat <<'EOF'` newline `.env` newline `EOF` newline `)" infra/main.tf` is silent now and asks on `main` (`-m` alone was already silent on `main`: pre-existing, same cause). Real `bash` run: it created `.env` (`ls -A` showed `infra` and `.env`). Differential run, predicted file on, 6,552 commands (verbs `git commit`, `touch`, `cp`, `tee`, `rm`, `mv`, `ln -s`, `echo`, `cat`, `sed -i`, `chmod`; flags `-m `, `-am `, `-qm `, `--message=`, `--message `, `-xm `, `-mm `; bodies `body`, `.env`, `infra/other.tf`): 450 flip from ask to silent; 432 are this class (72 `git commit`, 360 other verbs); the other 18 are the intended no-blank `-m"infra/main.tf"` relaxation. Net capability is small: `touch -am "$(cat <<'EOF'` newline `.env` newline `EOF` newline `)"` with no predicted word is silent on `main` and on this commit, because the hook reads a heredoc body as data. But the guide's Edge Case Checklist item 1 is a stated criterion and it fails. | 100 | Apply the substitution only where the words before it are `git [-C x \| -c x] commit` (the check `is_commit_message` already does), not in a text-wide `re.sub`. Add a test row: `touch -am "$(cat <<'EOF'` newline `.env` newline `EOF` newline `)" infra/main.tf` asks. |

### P2 — Recommended

| # | Line | Finding | Confidence | Action |
|---|------|---------|------------|--------|
| P2-1 | 126-132, test 62-68 | **AC 3 row "a pipe after the heredoc stays silent" is not met.** The commit records it as a limit and pins the ask (`test_ac3_a_pipe_after_the_heredoc_is_a_recorded_limit`). The guide's cut list allows this "if a fix widens a silent path" and says the reviewer decides with the user. The reason given (the shared `shell_data` reader keeps a body when a pipe follows) is true by reading; I did not probe `shell_data`. | 75 | Decision for the user: accept the limit (AC 3 narrowed), or open a row for the shared reader. |
| P2-2 | 210-211, 499 | **AC 7 fix reads only the unquoted spelling, so the same write stays silent in other spellings** (silent on `main` too, so no regression): `echo z > 'infra/..':main.tf`, `echo z > "infra/..":main.tf`, `echo z > infra/..':main.tf'` (bash joins the parts: the file is `infra/..:main.tf`); `dd of=infra/..:main.tf` (the whole word keeps its `of=`, so the file reads as `of=infra/..:main.tf`). A glued `:` after a closing quote and `--opt=infra/..:x` forms are the same note. Probed: all silent on `main` and on the commit, with and without a guide. `infra/..:`, `infra/..::x`, `infra/..:/x`, `infra/..=/main.tf`, `infra/./..:x`, `shortcut/..:x`, `mv`, `cp`, `ln -s`, `install`, `sed -i` and `tee -a` ask. | 100 | Record the quoted and `of=` spellings in the hook header limits, or take them with the pattern on the dequoted text. The guide puts new spellings out of scope, so a header line is enough. |

### P3 — Optional

| # | Line | Finding | Confidence | Action |
|---|------|---------|------------|--------|
| P3-1 | guide, Verification Command | `-k sensitive` selects 61 of 6,593 tests: 1 of `test_t382_silent_writes.py`, none of `test_t382_fix_round.py`, `test_t314_*`, `test_t363_*`, `test_t374_*`, `test_t375_*`. AC 8 ("every T382 and T378 test still passes") is not covered by that command. I ran the 17 files that name the hook (below). | 100 | Widen the command to `.claude/hooks/tests/ -k "sensitive or t382 or t397"` or list the files. |
| P3-2 | tests 28-37, 85-98 | The AC 1, AC 2 and AC 5 tests pass on the `main` hook (the fixes landed before this task, with T382/T404). They pin behaviour, but the guide's "write each AC as a failing test first" did not happen for these three rows, and the diff holds no code for them. R2-1, R2-2 and R2-5 are closed on `main`: probed `git commit -m x # -m"` newline `tee infra/main.tf:evil` newline `# "` (and `--message=`, `-am`, `-qm`, `-m'`, `--message "`, `# -m "` before the message), `cd 'g\x' && rm -rf d`, `rm -r 'g/c\d>e'`, `mv a.txt config/ \` newline `2>/dev/null`: ask or silent as the guide expects, on `main` and on the commit. | 100 | Say so in the board note; no code needed. |
| P3-3 | 1245-1250 | The second tokenising now also runs when another hit already asks. Measured under load (the fuzz ran at the same time, so figures are noisy): `.env` + 8,000 predicted words 4.1 s -> 8.3 s; `.env` + 20,000 words 6.6 s -> 11.1 s; `.env` + 4,000 `git -c` options 1.6 s -> 12.0 s. All end in an ask on both. The cost buys R2-6, so this is a trade, not a defect. | 75 | None, or record it in the header. |
| P3-4 | test file | No negative test for the new heredoc spellings on a non-git verb (P1-1). `Ac3` tests only use `git commit`. | 100 | Add with the P1-1 fix. |

### Needs validation

None.

### Acceptance Criteria trace

| AC | Result | How checked |
|----|--------|-------------|
| 1 (comment cannot open a message) | holds | test pass; probes: 7 spellings ask (pred on and off); main also asks |
| 2 (`cd 'g\x' && rm -rf d`, `rm -r 'g/c\d>e'`) | holds | test pass; probes ask on both |
| 3 (R2-3 spellings silent) | partly | `-am`, `-qm`, `--message=`, `--message `, no blank: silent. Pipe after heredoc: not met (P2-1). Widens a silent path (P1-1) |
| 4 (one tree walked once) | holds | test pass; probes on 13 link shapes (to `real/secrets`, to `real`, relative, absolute, loop, chain, link from outside the roots): same verdict as `main` (loop and chain silent on both) |
| 5 (`mv a.txt config/ \` newline `2>/dev/null`) | holds | test pass; silent on `main` and commit; `mv config \` newline ` gone/` still asks |
| 6 (both paths in ask and `[admin]` log) | holds | test pass; reason text for `echo y > .env; tee infra/main.tf:evil` names `.env` and `infra/main.tf`; admin log test pass |
| 7 (`infra/..:main.tf`, `infra/..=x`) | holds for the named forms | test pass; other spellings: P2-2 |
| 8 (no regression) | holds | `1108 passed, 626 subtests passed`; `131 passed` |

### Security review (Risk High), by hand

- **A command `main` asks about that this commit passes in silence: found, P1-1** (heredoc form on non-git verbs, and `-xm`/`-mm` style flags on git). The 18 other flips are the intended no-blank message relaxation: `git commit -m"infra/main.tf"` and `-m "tidy(infra/main.tf)"` are data to git. Checked that the relaxation does not open `git commit -m "x" "infra/main.tf:evil"`, `-m > "..."`, `-m "a""b" infra/main.tf:evil`, `-F`, `--template`, `--author`, `-m"..." > infra/main.tf:evil` (all still ask).
- **Random fuzz:** 1,500 random commands from a 70-word list, predicted on and off, `main` against the commit: 3,000 runs, 0 flips from ask to silent, 0 crashes. Low yield (the shapes above are structured); the enumerated run (6,552 commands) is the one that found P1-1.
- **New silent write of an unpredicted sensitive file by the walk change:** none found. `realpath` of a folder in `walked` is skipped; the folder forms still carry the link-name and real-name forms in the walk. Probed `rm -rf` / `find -delete` / `mv` on links to `infra`, `real/secrets`, `real`, relative and absolute links, a link outside the roots: all ask on both, as `main`.
- **Crash or timeout:** none (exit 0 on every probe). Timing: P3-3.
- **Extra prompts:** the new reason text names "a glob" (true for `wc -l */main.tf`, which still asks; recorded in the header).
- **Admin path:** exempt hits are never protected patterns, so adding them to `unpredicted_hits` cannot make `admin_must_ask` miss a control file.

### Checks run

Verification Command of the guide (worktree, commit `51db27c1`):

```
python3 scripts/agent_ws.py run -- python3 -B -m pytest .claude/hooks/tests/ -k "sensitive" -q -p no:cacheprovider
.............................................................          [100%]
61 passed, 6532 deselected, 74 subtests passed in 12.73s
```

The 17 test files that name the hook, plus the T314 files, the T363, T374, T375, T382, T387, T398 files:

```
python3 -B -m pytest .claude/hooks/tests/test_t382_silent_writes.py test_t382_fix_round.py test_t397_sensitive_gaps.py test_pre_tool_sensitive_path.py test_t314_*.py test_t363_folder_level.py test_t374_folder_rule_followups.py test_t375_dequote_tokens.py test_t342_quoted_glob.py test_t387_prompt_list.py test_t398_config_only.py test_t237_gate_crash.py test_heredoc_quoted_marker.py test_t371_admin_approval.py test_t377_ticket_tag.py test_t316_list_self_protect.py test_t319_predicted_backslash.py -q -p no:cacheprovider
1108 passed, 626 subtests passed in 66.35s (0:01:06)
```

```
python3 -B -m pytest tests/test_subagent_sandbox_profile.py tests/test_hooks_from_plugin.py -q -p no:cacheprovider
131 passed in 17.83s
```

New test file against the `main` hook (scratch export of `main`, `--noconftest`): failures `Ac3` 5, `Ac4` 4, `Ac6` 2, `Ac7` 4 (subtests counted); `Ac1`, `Ac2`, `Ac5` pass.

Probe method: exports of `main` and `51db27c1` (`git archive`) into the scratch folder, a temp project with the broad list of `test_pre_tool_sensitive_path.py` plus `.claude/state/**`, fixtures (`infra/main.tf`, `config/prod.yml`, `.env`, `g\x/d/k.pem`, `g/c\d/x.pem`, `g/c\d>e/.env`, links), the hook run as a subprocess with the event on stdin, once without and once with `CLAUDE_ACTIVE_TASK` and a guide that predicts `infra/main.tf`. Scripts: `/tmp/claude-1000/-home-hungnguyenhuu--easy-brain-worktrees-personal-agentic-claude-T397/7fff73b3-1244-4e3f-92c7-33d6f79e9b5f/scratchpad/probe.py`, `.../enumcmd.py`, `.../fuzz.py`.

Sensitive-path log: one call of this session not asked under `[ticket]`: Bash, a throwaway `.env` made by `touch -am` in the scratch folder (the P1-1 proof).
Not run: the rest of the repo suite; `shell_data` itself (P2-1 reason taken from the hook header and test comment).
