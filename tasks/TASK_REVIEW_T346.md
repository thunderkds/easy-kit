# TASK_REVIEW — T346: `gh_merge_hit` strips heredoc bodies before it unquotes words

> Sibling of `tasks/TASK_GUIDE_T346.md`. Reviewer: fresh-context QA reviewer, 2026-11-25, commit
> `a500f5eb6df5ac327b5d2d7145bb374647b6b80c`, diff `main...a500f5eb` (base `48a73f81`).
> Note: the `Skill` tool was not available in this reviewer session, so `code-review` and
> `security-review` were applied by hand (checklists, P0-P3 severities, a differential run), not by
> invoking the skills. The caller should know this.

**Verdict: PASS** (no P0, no P1, no P2; three P3 notes).

## Scope

Changed in the diff: `.claude/hooks/pre_bash_block_unsafe_merge.py` (one line in `_gh_merge_hit`),
`.claude/hooks/tests/test_t346_heredoc_gh_merge.py` (new), `tasks/TASK_GUIDE_T346.md` (new).
Blast radius: `gh_merge_hit` has one caller path (the PreToolUse merge gate); `strip_heredoc_bodies`
(T294) and `GH_QUOTED_WORD` are unchanged. `merge_gate_guard.AUTHORISED_TASKS` already lists T346
(`.claude/hooks/tests/merge_gate_guard.py:146`), so the gate-file guard stays green.

The change:

```
-    scan = strip_quoted_spans(strip_heredoc_bodies(GH_QUOTED_WORD.sub(r"\2", command)))
+    scan = strip_quoted_spans(GH_QUOTED_WORD.sub(r"\2", strip_heredoc_bodies(command)))
```

## Findings

### P0 / P1 / P2

None.

### The main question: does stripping first let a real `gh` merge through that was caught before?

**No.** I could not find one. Method:

1. Loaded `main`'s `gh_merge_hit` (from `git show 48a73f81:.claude/hooks/pre_bash_block_unsafe_merge.py`)
   and the branch's, both with the trailing `main()` removed (the tests' own loader trick), and ran
   both over a generated grid: 9 merge forms (plain, `"merge"`, `'merge'`, `"pr"`, quoted API tail,
   API PUT, `gh pr $v`, GraphQL `mergePullRequest`, `/git/refs` PATCH) x 16 heredoc headers (plain,
   `'EOF'`, `"EOF"`, `-EOF`, `-'EOF'`, `\EOF`, `E'O'F`, `'E'OF`, `''EOF`, `>f`, `| cat`, `| bash`,
   `| sh`, `>&2`, `; `, `&&`) x 27 heads (`cat`, `echo`, `bash`, `sh`, `eval`, `ssh`, `xargs`,
   `python3`, `tee`, `x="$(cat`, `git commit -m "$(cat`, quoted words, `echo "<<EOF"`, `{`, `(`,
   `if ...; then`, `cat <<<x`, ...) x 4 prefixes x 6 bodies (plain, `$HOME`, backtick, backslash,
   `EOF2`, the merge itself) x 8 tails (merge after, quoted-verb after, `\n)"`, ...) x 4
   terminator shapes = 2,985,984 commands.
2. Result: **556 commands were a hit on `main` and are not a hit now.** I classified each one
   mechanically: delete the heredoc body, rerun `main`'s check on what is left, and flag the command if
   the rest still hits, or if the head or a pipe target is a shell (`bash`, `sh`, `eval`, `ssh`,
   `xargs`, `source`, `zsh`). **0 of the 556 were flagged.** Every one of them is a heredoc body that
   is data for a non-shell head (`cat`, `tee`, `echo`, `python3`, the commit form), with the merge
   text only inside the body, and a quoted tag (`'EOF'`, `"EOF"`, `-'EOF'`), most of them with a `$`
   (`gh pr $v 12`) or a backtick in the body. Example: `cat <<'EOF'\ngh pr $v 12\nEOF` was a hit on
   `main` (the unquoted tag made the `$` look like an expansion) and is data now: correct, because the
   shell does not expand a quoted-tag body.
3. The opposite direction (a hit now, a miss on `main`): 12,960 in the big grid, all from
   `echo "<<EOF"` / `echo '<<EOF'` heads and the like, where the old order unquoted a quoted word
   into a fake heredoc header and hid a real merge. Example: `echo "<<EOF"`, a newline, a
   merge line, `EOF` is a real merge (the shell runs the middle line); it is a hit now. (The
   `<<'EOF'` variant hits on both, see the targeted table.) A second grid over plain heads (no quoted `<<`) found
   **0** commands that newly hit. So the swap adds no new false positives for ordinary heredocs.

Targeted cases that a quoted verb or tag could use to hide a merge (all keep the same result on
`main` and on the branch, `True` = hit):

```
verb-in-header-line         old=True  new=True      cat <<'EOF' ; gh pr merge 12 \n x \n EOF
pipe-to-merge-header        old=True  new=True      cat <<'EOF' | gh pr merge 12
quoted-verb-before-heredoc  old=True  new=True      gh pr "merge" 12 <<'EOF' ...
quoted-verb-quoted-tag-api  old=True  new=True      gh api repos/o/r/pulls/3/'merge' -X PUT <<'EOF' ...
dash-term                   old=True  new=True      <<-'EOF' with a tab-indented EOF, merge after
two-heredocs                old=True  new=True      merge after the second heredoc
two-heredocs-merge-between  old=True  new=True      merge between the two heredocs
quoted-tag-split            old=True  new=True      <<'E''OF' ... then merge
unterminated                old=True  new=True
herestring                  old=True  new=True      <<<
quoted-word-hiding-heredoc  old=True  new=True      echo "<<'EOF'" \n merge \n EOF
echo-quoted-tag-then-merge  old=True  new=True
bash-c-quoted / bash-c-heredoc-in-quote  old=True new=True
sh-via-pipe / source-dev / eval-subst    old=True new=True   (heredoc feeds a shell)
env-prefix                  old=True  new=True
gh-api-input-heredoc        old=True  new=True      gh api .../pulls/3/merge -X PUT --input - <<'EOF'
```

Cases that are `False` on both `main` and the branch (unchanged by this task, so not a regression):
`terminator-trick` and `indented-term` (the shell does not end the heredoc at `EOF2` or ` EOF`, so the
rest is body: correct), `python3 <<'EOF'` with `os.system(...)` in the body, `gh pr comment -F -
<<'EOF'`, and a GraphQL mutation in a `<<'EOF'` body fed to `gh api graphql`. See P3-2.

Unquoted tags still read the expansion (the one real security boundary of this change):

```
cat <<EOF  with  $(gh pr merge 12 --squash)   main=True  branch=True   (kept: the shell runs it)
cat <<EOF  with  $HOME gh pr merge ...        main=True  branch=True
cat <<'EOF' with $(gh pr merge 12 --squash)   main=True  branch=False  (data: a quoted tag does not expand)
```

### P3 (notes, none blocks the merge)

- **P3-1: the test file has no case for the security boundary above.** `test_t346_heredoc_gh_merge.py`
  pins the quoted-tag bodies without `$`/backtick, and the real merges next to a heredoc, but not
  "an unquoted-tag heredoc whose body has `$(gh pr merge ...)` is still a hit" and not "a quoted-tag body
  with `$(...)` is data". Both behave correctly today (output above); neither is pinned, so a later
  edit to `_read_heredoc` could change one without a red test. Suggest two rows in `STILL_MERGES` /
  `DATA`. Not required for this one-line task.
- **P3-2: pre-existing, out of scope (T294), recorded so it is not lost.** A `<<'EOF'` body fed to a
  program that is not on `_feeds_a_shell`'s list but can run commands (`python3 <<'EOF'` with
  `os.system('gh pr merge 12')`, or a GraphQL `mergePullRequest` body for `gh api graphql -f query=@-`)
  is stripped as data. Identical result on `main` for the body without `$`/backtick/backslash, so this
  task neither opens nor widens it. The one difference: with a quoted tag and a `$`, backtick or
  backslash in such a body, `main` kept the body visible (accidental over-block) and the branch strips
  it. Same exposure as the plain-body case that was already open.
- **P3-3: nit.** `strip_heredoc_bodies(command)` now runs twice on the same input (line 171 and line
  174); the second call could reuse the first result held in a name. Behaviour is identical, cost is
  negligible; leave as is under Surgical Changes.

## Security review (Risk Medium)

- Fail direction: an exception in the check is still a hit (`gh_merge_hit` catches and returns True;
  unchanged). Reading raw text in `strip_heredoc_bodies` can only make `_is_plain` fail more often
  (quotes in the prefix are no longer pre-removed), which leaves more text visible, so the scan hits
  more, not less. Confirmed by the grid: no command newly misses except body-only data.
- The per-segment GraphQL / ref-API check already ran on `strip_heredoc_bodies(command)` (raw); the
  swap makes the first scan consistent with it.
- No new input handling, no new pattern, no subprocess, no path or env use. `strip_heredoc_bodies`,
  `GH_QUOTED_WORD` and `GH_MERGE_PATTERNS` are untouched.
- Residual: P3-2 (pre-existing).
- Verdict: no security finding.

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `.claude/hooks/tests/test_t346_heredoc_gh_merge.py`: AC1 (5 data forms), AC2 (same through the gate), AC3 (4 real-merge forms). AC4 is the T320 file. |
| Verification command run | ☑ pass | See below: `70 passed in 1.45s` |
| Negative cases hold | ☑ pass | The 5 data forms on `main` vs the branch: only `commit-message` is red on `main` (`main=True branch=False`), matching the guide's "2 failed" (that form, in the hit test and in the gate test). The real-merge forms hit on both. `git diff --stat` for the change: `3 files changed, 194 insertions(+), 1 deletion(-)`. |
| verify | ☐ N/A | Left for the auto verify hook (it writes this row). |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | Reviewed `_gh_merge_hit`, `strip_heredoc_bodies` / `_read_heredoc`, `GH_QUOTED_WORD`, the T320 and T346 tests, `merge_gate_guard.AUTHORISED_TASKS`. Skipped: unrelated hooks, skills, docs. |
| Full smoke suite still green (no regression) | ☑ pass (no new failure) | Full run `python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests tests` on the branch: `98 failed, 8076 passed, 7 skipped`. Same run on a `git archive` of the base `48a73f81` (a non-git copy, noisier): `136 failed, 8018 passed, 13 skipped`. Set difference: **0 tests fail on the branch that pass on the base**. The failures are not about this change: `tests/test_token_meter.py` (70), `tests/test_plugin_double_install.py` (15, `sh: getcwd() failed`), `test_memory_channel_and_budget.py` (hot tier 44,683 / 42,000 chars), and a few site / plugin-name tests. Two guard tests (`test_stop_auto_mode_check.py::test_merge_gate_is_untouched`, `tests/test_auto_mode.py::test_ac4_merge_gate_file_is_unchanged`) showed red in that full run with `git log failed ... bad revision 'effd395..HEAD'` and pass when run alone on the branch (`2 passed in 0.08s`): an artefact of the two suites running at once from a shared checkout, not of the diff. |
| **Companion score (easy-verifier)** | ☑ N/A | Not run by this reviewer. |
| UI rows | ☑ N/A | No UI: a PreToolUse hook. |

Verification Command, run in `/home/hungnguyenhuu/workspace/pets/wt-t346`:

```
$ python3 -m pytest -q -p no:cacheprovider .claude/hooks/tests/test_t346_heredoc_gh_merge.py .claude/hooks/tests/test_t320_gh_merge_gate.py
......................................................................   [100%]
70 passed in 1.45s
```

The 5 data forms of the new test, `main` vs the branch (`gh_merge_hit`):

```
quoted-tag             main=False branch=False
quoted-tag-to-file     main=False branch=False
double-quoted-tag      main=False branch=False
api-form               main=False branch=False
commit-message         main=True  branch=False
```

Differential grid (script kept in the reviewer scratchpad, not in the repo):
`cases 2985984  old-hit-new-miss 556  new-hit-old-miss 12960`, then the classifier: `0` of the 556
suspicious (merge outside the body, or a shell head or pipe target).

---

## Demonstration

**BEFORE** (`main`, `gh_merge_hit`): `git commit -m "$(cat <<'EOF'\nnote: gh pr merge 12 --squash\nEOF\n)"` returns `True`
(the gate blocks a commit message that only names a merge).

**AFTER** (branch): the same command returns `False`; `cat <<EOF` with `$(gh pr merge 12)` in the body
and every real merge next to a heredoc still return `True`.

**DELTA**: a commit message or note written through a quoted heredoc can name a `gh` merge without the
gate blocking the command, and no real merge got through that was caught before.

**WITNESS**: fresh-context reviewer run, 2026-11-25, commit `a500f5eb6df5ac327b5d2d7145bb374647b6b80c`
(commands above). The auto verify hook's trace record is the witness of record.

---

**PASS**
