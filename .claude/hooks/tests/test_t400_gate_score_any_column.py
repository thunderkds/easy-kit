#!/usr/bin/env python3
"""T400 — the merge gate reads a failed Companion score row in any column.

A merge or push of a task branch whose guide or review file holds a ticked `☑ fail` Companion score
row is refused, whatever column the task's board row is in. Every score row of every copy is read:
the main checkout, each worktree, and the copy committed on the merged or pushed ref.

  AC 1  a merge is refused with the task in Todo, In Progress, Ready for Review, Done or no row.
  AC 2  a push of that branch is refused, in the push forms `tasks/TASK_REVIEW_T390.md` round 4 lists.
  AC 3  a fail in the second or a later score row refuses.
  AC 4  a fail in the worktree copy under an unticked main-checkout row refuses.
  AC 5  one `pass` row, `N/A`, a blank row, an unticked template row and a fail in Notes do not.
  AC 6  the gate allowlist names T400 (`merge_gate_guard.AUTHORISED_TASKS`).

Run with: python3 -m pytest .claude/hooks/tests/test_t400_gate_score_any_column.py -q -p no:cacheprovider
"""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_merge_gate_t210 import MERGE, PUSH, gate, git, kanban, write  # noqa: E402
from test_merge_gate_t210 import reason  # noqa: E402
from test_merge_gate_t210 import merge_gate  # noqa: E402
import merge_gate_guard  # noqa: E402

assert gate  # the fixture, imported for pytest

BRANCH = "feat/t900-x"
TEMPLATE = "☐ pass / ☐ fail / ☐ N/A"


def score(result, notes="overall 41, change_risk fail, report: `/tmp/r.html`"):
    return f"| **Companion score (easy-verifier)** | {result} | {notes} |\n"


def review(*rows):
    return ("# TASK_REVIEW — T900: fixture\n\n## Evidence\n\n| Check | Result | Notes |\n"
            "|-------|--------|-------|\n" + "".join(rows) + "\n## Demonstration\n")


FAIL = review(score("☑ fail"))


ROW = ("- [ ] **T900** — fixture | agent | C1 | Risk: Low | P1 | Started 2026-12-02 · branch "
       f"`{BRANCH}`\n")


def lane(section):
    """A board with T900's row, naming its branch, in `section` (or no row at all)."""
    if section == "no row":
        return kanban()
    return kanban().replace(f"### {section}\n", f"### {section}\n{ROW}")


def fixture(gate_fixture, section="Done", main=None, wt=None, committed=None):
    """T900's branch with one commit of its own; its review file as given in each copy."""
    fx = gate_fixture(lane(section))
    if committed is not None:
        write(os.path.join(fx.wt, "tasks", "TASK_REVIEW_T900.md"), committed)
        git(fx.wt, "add", "-A")
    git(fx.wt, "commit", "-q", "--allow-empty", "-m", "T900: work")
    if main is not None:
        write(os.path.join(fx.main, "tasks", "TASK_REVIEW_T900.md"), main)
    if wt is not None:
        write(os.path.join(fx.wt, "tasks", "TASK_REVIEW_T900.md"), wt)
    return fx


def refused(command, cwd):
    text = reason(command, cwd)
    assert text is not None and "T900" in text and "(T400)" in text, (command, text)


def not_by_t400(command, cwd):
    text = reason(command, cwd)
    assert text is None or "(T400)" not in text, (command, text)


# ── AC 1 — a merge is refused in any column ──────────────────────────────────────────────────
@pytest.mark.parametrize("section", ["Todo", "In Progress", "Ready for Review", "Done", "no row"])
def test_ac1_a_merge_of_a_failed_score_branch_is_refused_in_every_column(gate, section):
    fx = fixture(gate, section, main=FAIL)
    refused(f"{MERGE} --no-ff {BRANCH}", fx.main)


def test_ac1_a_fail_committed_only_on_the_merged_tip_is_enough(gate):
    fx = fixture(gate, committed=FAIL)
    os.remove(os.path.join(fx.wt, "tasks", "TASK_REVIEW_T900.md"))  # no working-tree copy
    refused(f"{MERGE} {BRANCH}", fx.main)


def test_ac1_a_guide_held_fail_refuses(gate):
    fx = fixture(gate)
    write(os.path.join(fx.main, "tasks", "TASK_GUIDE_T900.md"),
          "# TASK_GUIDE — T900\n\n### Evidence (filled by reviewer at Stage 4/5)\n\n"
          "| Check | Result | Notes |\n|---|---|---|\n" + score("☑ **failed**"))
    refused(f"{MERGE} {BRANCH}", fx.main)


def test_ac1_a_branch_that_carries_the_failed_tasks_commits_is_refused(gate):
    fx = fixture(gate, main=FAIL)
    git(fx.main, "branch", "chore/carrier", BRANCH)
    refused(f"{MERGE} chore/carrier", fx.main)


# ── AC 2 — a push of the branch is refused ───────────────────────────────────────────────────
@pytest.mark.parametrize("command", [
    f"{PUSH} origin {BRANCH}",
    f"{PUSH} -u origin {BRANCH}",
    f"{PUSH} --force origin {BRANCH}",
    f"{PUSH} origin {BRANCH}:main",
    f"{PUSH} origin {BRANCH}:refs/heads/main",
    f"{PUSH} origin {BRANCH} > push.log 2>&1",
    f"{PUSH} origin {BRANCH} 2>/tmp/push-err.txt",
    f"{PUSH} origin {BRANCH} &> push.log",
    f"git switch {BRANCH} && {PUSH}",
    f"git checkout {BRANCH} && {PUSH} origin HEAD",
    f"echo x && {PUSH} origin {BRANCH}:main",
    f"{PUSH} origin {BRANCH}:main || true",
    "gh pr merge 7",
])
def test_ac2_a_push_from_the_main_checkout_is_refused(gate, command):
    fx = fixture(gate, main=FAIL)
    refused(command, fx.main)


def test_ac2_a_push_after_cd_is_refused(gate):
    fx = fixture(gate, main=FAIL)
    refused(f"cd {fx.main}; {PUSH} origin {BRANCH}", fx.main)


@pytest.mark.parametrize("command", [PUSH, f"{PUSH} origin HEAD", f"{PUSH} -u origin HEAD",
                                     f"{PUSH} origin HEAD:main"])
def test_ac2_a_push_from_the_task_worktree_is_refused(gate, command):
    fx = fixture(gate, wt=FAIL)
    refused(command, fx.wt)


# ── AC 2, verify run 1 — what the push sends decides, not the name it is sent to ─────────────
def tip_only(gate_fixture, name="TASK_REVIEW_T900.md", text=FAIL):
    """The fail is in the branch's commit and in no working copy: T900's worktree is gone."""
    fx = fixture(gate_fixture)
    write(os.path.join(fx.wt, "tasks", name), text)
    git(fx.wt, "add", "-A")
    git(fx.wt, "commit", "-q", "-m", "T900: score")
    git(fx.main, "worktree", "remove", "--force", fx.wt)
    return fx


OTHER_NAMES = [
    f"{PUSH} origin {BRANCH}:other",
    f"{PUSH} origin +{BRANCH}:refs/heads/other",
    f"{PUSH} origin refs/heads/{BRANCH}:other",
    f"{PUSH} origin main {BRANCH}",
    f"{PUSH} origin chore/notes:notes {BRANCH}:other",
    f"{PUSH} ../elsewhere.git {BRANCH}",
    f"{PUSH} /srv/elsewhere.git {BRANCH}:other",
    f"{PUSH} https://example.com/x.git {BRANCH}",
    f"{PUSH} git@example.com:x/y.git {BRANCH}:other",
    f"{PUSH} origin chore/carrier",
    f"{PUSH} origin chore/carrier:other",
]


def with_branches(fx):
    git(fx.main, "branch", "chore/notes", "main")
    git(fx.main, "branch", "chore/carrier", BRANCH)
    return fx


@pytest.mark.parametrize("command", OTHER_NAMES)
def test_ac2_a_push_to_any_name_or_place_is_refused(gate, command):
    refused(command, with_branches(fixture(gate, main=FAIL, wt=FAIL)).main)


@pytest.mark.parametrize("command", [
    f"{PUSH} origin {BRANCH}",
    f"{PUSH} -u origin {BRANCH}",
    f"{PUSH} -o ci.skip origin {BRANCH}",
    f"{PUSH} origin {BRANCH} > push.log 2>&1",
    f"timeout 60 {PUSH} origin {BRANCH}",
    f"{MERGE} {BRANCH} > merge.log",
    *OTHER_NAMES,
])
def test_ac2_a_fail_only_in_the_pushed_commit_is_refused(gate, command):
    refused(command, with_branches(tip_only(gate)).main)


def test_ac2_a_guide_fail_only_in_a_carrier_branchs_commit_is_refused(gate):
    guide = "# TASK_GUIDE — T900\n\n" + FAIL.split("\n\n", 1)[1]
    fx = with_branches(tip_only(gate, "TASK_GUIDE_T900.md", guide))
    refused(f"{PUSH} origin chore/carrier", fx.main)
    refused(f"{MERGE} chore/carrier", fx.main)


@pytest.mark.parametrize("command", [f"{PUSH} origin HEAD:other", f"{PUSH} ../elsewhere.git HEAD"])
def test_ac2_a_push_of_head_to_another_name_is_refused(gate, command):
    refused(command, fixture(gate, wt=FAIL).wt)


def test_ac2_a_push_of_a_detached_head_is_refused(gate):
    fx = fixture(gate, committed=FAIL)
    git(fx.wt, "checkout", "-q", "--detach")
    refused(f"{PUSH} origin HEAD:refs/heads/other", fx.wt)


@pytest.mark.parametrize("command", [
    f"{PUSH} origin --delete {BRANCH}",
    f"{PUSH} --delete origin {BRANCH}",
    f"{PUSH} -d origin {BRANCH}",
    f"{PUSH} origin :{BRANCH}",
    f"{PUSH} origin :refs/heads/{BRANCH}",
])
@pytest.mark.parametrize("where", ["on disk", "tip only"])
def test_deleting_the_remote_task_branch_sends_no_work(gate, command, where):
    fx = fixture(gate, main=FAIL, wt=FAIL) if where == "on disk" else tip_only(gate)
    not_by_t400(command, fx.main)


@pytest.mark.parametrize("command", [
    f"{PUSH} origin :old {BRANCH}:other",     # a delete beside a real push
    f"{PUSH} origin --delete",                # names nothing
    f"{PUSH} origin :",                       # pushes every matching branch
    f"{PUSH} origin --delete old --no-delete {BRANCH}",
])
def test_a_delete_does_not_hide_a_push(gate, command):
    refused(command, fixture(gate, main=FAIL, wt=FAIL).main)


@pytest.mark.parametrize("where", ["on disk", "tip only"])
def test_ac5_a_push_that_sends_none_of_the_failed_work_goes_through(gate, where):
    fx = with_branches(fixture(gate, main=FAIL, wt=FAIL) if where == "on disk" else tip_only(gate))
    not_by_t400(f"{PUSH} origin chore/notes", fx.main)
    not_by_t400(f"{PUSH} origin chore/notes:{BRANCH}", fx.main)


# ── AC 2, review round 3 — a fail only in a commit, and a command the gate cannot read ────────
UNREAD = [
    f"{PUSH} --all origin",
    f"{PUSH} --mirror origin",
    f"{PUSH} origin --tags",
    f"{PUSH} origin :",
    f"{PUSH} origin 'refs/heads/*:refs/heads/*'",
    f"{PUSH} origin chore/carrier > push.log",
    f"{PUSH} origin chore/carrier 2>&1 | tee log",
    f"{PUSH} -o ci.skip origin chore/carrier",
    f"timeout 60 {PUSH} origin chore/carrier",
    f"echo x && {PUSH} origin chore/carrier",
    f"git checkout chore/carrier && {PUSH} origin HEAD",
    f"{PUSH} -fu origin chore/carrier",
    f"X=chore/carrier; {PUSH} origin $X",
    f"{MERGE} chore/carrier > merge.log",
]


@pytest.mark.parametrize("command", UNREAD)
def test_ac2_an_unread_command_is_refused_while_an_unmerged_commit_holds_a_fail(gate, command):
    refused(command, with_branches(tip_only(gate)).main)


def test_ac2_a_fail_only_on_a_tag_is_seen(gate):
    fx = tip_only(gate)
    git(fx.main, "tag", "keep", BRANCH)
    git(fx.main, "branch", "-q", "-D", BRANCH)
    refused(f"{PUSH} origin --tags", fx.main)


def test_ac2_a_branch_name_with_other_characters_is_refused(gate):
    fx = tip_only(gate)
    git(fx.main, "branch", "feat/t900+x", BRANCH)
    refused(f"{PUSH} origin feat/t900+x", fx.main)


def test_ac5_an_unread_command_goes_through_when_no_unmerged_commit_holds_a_fail(gate):
    passed = review(score("☑ pass", "an earlier run read ☑ fail"))
    fx = with_branches(tip_only(gate, text=passed))
    for command in UNREAD:
        not_by_t400(command, fx.main)


def test_ac5_a_fail_the_branch_only_inherited_from_main_is_not_its_own(gate):
    fx = fixture(gate)
    write(os.path.join(fx.main, "tasks", "TASK_REVIEW_T901.md"), FAIL)
    git(fx.main, "add", "-A")
    git(fx.main, "commit", "-q", "-m", "old fail")
    git(fx.main, "branch", "chore/later", "main")
    git(fx.main, "rm", "-q", "tasks/TASK_REVIEW_T901.md")
    git(fx.main, "commit", "-q", "-m", "gone")
    git(fx.wt, "reset", "-q", "--hard", "chore/later")
    git(fx.wt, "commit", "-q", "--allow-empty", "-m", "T900: work")
    git(fx.main, "worktree", "remove", "--force", fx.wt)
    not_by_t400(f"{PUSH} --all origin", fx.main)


def test_deleting_the_remote_branch_after_the_local_one_sends_no_work(gate):
    fx = fixture(gate, main=FAIL, wt=FAIL)
    not_by_t400(f"git branch -D {BRANCH} && {PUSH} origin --delete {BRANCH}", fx.main)
    not_by_t400(f"git branch -D {BRANCH} && {PUSH} origin :{BRANCH}", fx.main)


# ── AC 2, review round 4 ──────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("key, value", [("grep.lineNumber", "true"), ("grep.column", "true"),
                                        ("color.ui", "always"), ("color.grep", "always"),
                                        ("grep.patternType", "perl"), ("grep.fullName", "true")])
def test_ac2_git_config_does_not_hide_a_committed_fail(gate, key, value):
    fx = tip_only(gate)
    git(fx.main, "config", key, value)
    refused(f"{PUSH} --all origin", fx.main)


def test_ac2_a_nul_byte_does_not_hide_a_committed_fail(gate):
    refused(f"{PUSH} --all origin", tip_only(gate, text=FAIL + "\0\n").main)


@pytest.mark.parametrize("failing", ["for-each-ref", "grep"])
def test_ac2_a_git_failure_in_the_search_refuses(gate, monkeypatch, failing):
    fx = tip_only(gate)
    real = merge_gate.subprocess.run

    def run(argv, *args, **kwargs):
        if failing in argv:
            raise merge_gate.subprocess.TimeoutExpired(argv, 5)
        return real(argv, *args, **kwargs)
    monkeypatch.setattr(merge_gate.subprocess, "run", run)
    text = reason(f"{PUSH} --all origin", fx.main)
    assert text is not None and "(T400)" in text


@pytest.mark.parametrize("section", ["Done", "no row"])
def test_ac2_earlier_commits_of_the_failed_task_are_its_work_too(gate, section):
    fx = fixture(gate, section)
    git(fx.main, "branch", "chore/early", BRANCH)
    write(os.path.join(fx.wt, "tasks", "TASK_REVIEW_T900.md"), FAIL)
    git(fx.wt, "add", "-A")
    git(fx.wt, "commit", "-q", "-m", "T900: score")
    git(fx.main, "worktree", "remove", "--force", fx.wt)
    git(fx.main, "branch", "chore/notes", "main")
    for command in (f"{PUSH} origin {BRANCH}~1:zz", f"{PUSH} origin chore/early",
                    f"{MERGE} chore/early"):
        refused(command, fx.main)
    not_by_t400(f"{PUSH} origin chore/notes", fx.main)
    not_by_t400(f"{MERGE} chore/notes", fx.main)


def test_ac2_another_repository_is_no_way_out(gate, tmp_path):
    fx = with_branches(fixture(gate, main=FAIL, wt=FAIL))
    other, shallow = str(tmp_path / "other"), str(tmp_path / "shallow")
    os.makedirs(other)
    git(other, "init", "-q", "-b", "main")
    git(other, "commit", "-q", "--allow-empty", "-m", "another project")
    git(fx.main, "clone", "-q", "--depth", "1", "-b", "chore/carrier", f"file://{fx.main}", shallow)
    for command in (f"git -C {other} fetch {fx.main} {BRANCH} && "
                    f"git -C {other} push origin FETCH_HEAD:refs/heads/zz",
                    f"git -C {shallow} push origin HEAD:main",
                    f"git -C {shallow} push --all origin"):
        refused(command, fx.main)


# ── Review round 5 — P1-1: a fail only on a remote-tracking branch or a detached HEAD ─────────
REMOTE = f"origin/{BRANCH}"


def remote_only(gate_fixture):
    """The failed commit is on `refs/remotes/origin/…` only: no working copy, no local branch."""
    fx = tip_only(gate_fixture)
    git(fx.main, "update-ref", f"refs/remotes/{REMOTE}", BRANCH)
    git(fx.main, "branch", "-q", "-D", BRANCH)
    return fx


@pytest.mark.parametrize("command", [
    f"{PUSH} origin {REMOTE}:main",
    f"{PUSH} origin {REMOTE}:main > push.log",
    f"timeout 60 {PUSH} origin {REMOTE}:main",
    f"{PUSH} -o ci.skip origin {REMOTE}:main",
    f"git checkout {BRANCH} && {PUSH} origin HEAD:main",
    f"git switch {BRANCH} && {PUSH} origin {BRANCH}:main",
    f"git checkout {BRANCH} && {PUSH}",
    f"git checkout -b chore/zz {REMOTE} && {PUSH} -u origin chore/zz",
    f"git checkout {BRANCH} && {PUSH} /srv/x.git HEAD",
    f"{MERGE} {REMOTE} > merge.log",
])
def test_r5_a_fail_only_on_a_remote_tracking_branch_is_refused(gate, command):
    refused(command, remote_only(gate).main)


def detached_only(gate_fixture):
    """The failed commit is the detached HEAD of T900's worktree, and its file is gone on disk."""
    fx = fixture(gate_fixture)
    git(fx.wt, "checkout", "-q", "--detach")
    write(os.path.join(fx.wt, "tasks", "TASK_REVIEW_T900.md"), FAIL)
    git(fx.wt, "add", "-A")
    git(fx.wt, "commit", "-q", "-m", "T900: score")
    os.remove(os.path.join(fx.wt, "tasks", "TASK_REVIEW_T900.md"))
    return fx


@pytest.mark.parametrize("command", [f"{PUSH} origin HEAD:main > push.log",
                                     f"timeout 5 {PUSH} origin HEAD:other",
                                     f"{PUSH} origin HEAD:other"])
def test_r5_a_fail_only_on_a_detached_head_is_refused(gate, command):
    refused(command, detached_only(gate).wt)


# ── Review round 5 — P2-1: a new score releases the task; an old branch is named ──────────────
PASS = review(score("☑ pass", "overall 88"))


def rescored(gate_fixture, keep_stack_checked_out=False):
    """T900 failed, `chore/stack` was cut from it, then T900 was scored again and passed."""
    fx = fixture(gate_fixture, committed=FAIL)
    git(fx.main, "branch", "chore/stack", BRANCH)
    write(os.path.join(fx.wt, "tasks", "TASK_REVIEW_T900.md"), PASS)
    git(fx.wt, "commit", "-q", "-am", "T900: scored again")
    if keep_stack_checked_out:
        git(fx.wt, "switch", "-q", "chore/stack")  # a live worktree whose copy reads `fail`
    else:
        git(fx.main, "worktree", "remove", "--force", fx.wt)
    return fx


@pytest.mark.parametrize("checked_out", [False, True])
def test_r5_a_task_that_passes_later_is_not_held_by_an_older_branch(gate, checked_out):
    fx = rescored(gate, checked_out)
    for command in (f"{MERGE} --no-ff {BRANCH}", f"{PUSH} origin {BRANCH}",
                    f"{PUSH} origin {BRANCH}:other", f"git rebase {BRANCH}", f"git pull . {BRANCH}"):
        not_by_t400(command, fx.main)


@pytest.mark.parametrize("checked_out", [False, True])
def test_r5_the_old_commits_and_the_old_branch_stay_refused(gate, checked_out):
    fx = rescored(gate, checked_out)
    for command in (f"{PUSH} origin chore/stack", f"{MERGE} chore/stack",
                    f"{PUSH} origin {BRANCH}~1:zz", f"{PUSH} origin {BRANCH}~2:zz",
                    "git rebase chore/stack", f"git rebase {BRANCH}~2", "git pull . chore/stack"):
        refused(command, fx.main)


def test_r5_a_rebase_onto_a_name_git_does_not_know_here_is_refused_by_its_name(gate):
    fx = rescored(gate)
    refused("git rebase feat/t900-gone", fx.main)
    refused(f"git pull origin {BRANCH}", fx.main)


def test_r5_an_unread_command_names_the_branch_that_holds_the_failed_row(gate):
    text = reason(f"{PUSH} --all origin", rescored(gate).main)
    assert "(T400)" in text and "chore/stack" in text, text


def test_r5_a_branch_that_does_not_hold_the_failed_commit_is_refused_and_told_where_it_is(gate):
    """A rewritten branch: that the old row was replaced cannot be proven, so the message says
    which ref holds it."""
    fx = fixture(gate, committed=FAIL)
    git(fx.main, "branch", "backup/old", BRANCH)
    write(os.path.join(fx.wt, "tasks", "TASK_REVIEW_T900.md"), PASS)
    git(fx.wt, "commit", "-q", "-a", "--amend", "-m", "T900: rewritten")
    git(fx.main, "worktree", "remove", "--force", fx.wt)
    text = reason(f"{MERGE} {BRANCH}", fx.main)
    assert "(T400)" in text and "backup/old" in text, text


def test_r5_a_deleted_report_does_not_release_the_task(gate):
    fx = fixture(gate, committed=FAIL)
    git(fx.main, "branch", "chore/stack", BRANCH)
    git(fx.wt, "rm", "-q", "tasks/TASK_REVIEW_T900.md")
    git(fx.wt, "commit", "-q", "-m", "T900: no report")
    git(fx.main, "worktree", "remove", "--force", fx.wt)
    refused(f"{PUSH} origin {BRANCH}", fx.main)


# ── Review round 5 — P2-3: every ref that holds the failed row counts ─────────────────────────
@pytest.mark.parametrize("section", ["Done", "no row"])
def test_r5_the_row_on_two_refs_still_holds_the_earlier_commits(gate, section):
    fx = fixture(gate, section)
    git(fx.main, "branch", "chore/early", BRANCH)
    write(os.path.join(fx.wt, "tasks", "TASK_REVIEW_T900.md"), FAIL)
    git(fx.wt, "add", "-A")
    git(fx.wt, "commit", "-q", "-m", "T900: score")
    git(fx.main, "branch", "aaa/score", "main")
    git(fx.wt, "switch", "-q", "aaa/score")
    git(fx.wt, "cherry-pick", BRANCH)
    git(fx.main, "worktree", "remove", "--force", fx.wt)
    git(fx.main, "branch", "chore/notes", "main")
    for command in (f"{PUSH} origin chore/early", f"{MERGE} chore/early"):
        refused(command, fx.main)
    not_by_t400(f"{PUSH} origin chore/notes", fx.main)


def test_r5_the_board_rows_branch_counts_beside_the_ref_that_holds_the_row(gate):
    fx = fixture(gate)
    git(fx.main, "branch", "aaa/score", "main")
    git(fx.main, "branch", "chore/early", BRANCH)
    git(fx.wt, "switch", "-q", "aaa/score")
    write(os.path.join(fx.wt, "tasks", "TASK_REVIEW_T900.md"), FAIL)
    git(fx.wt, "add", "-A")
    git(fx.wt, "commit", "-q", "-m", "score only")
    git(fx.main, "worktree", "remove", "--force", fx.wt)
    refused(f"{PUSH} origin chore/early", fx.main)


# ── AC 3 — every score row is read ───────────────────────────────────────────────────────────
@pytest.mark.parametrize("first", ["☑ pass", TEMPLATE, "☑ N/A"])
def test_ac3_a_fail_in_a_later_score_row_refuses(gate, first):
    fx = fixture(gate, main=review(score(first), score("☑ fail")))
    refused(f"{MERGE} {BRANCH}", fx.main)


def test_ac3_a_fail_under_a_later_evidence_section_refuses(gate):
    """Review round 1 P2-1: a later round's own `### Evidence` heading is read too."""
    text = review(score("☑ pass")) + "\n## Round 2\n\n### Evidence\n\n| Check | Result | Notes |\n" \
        "|---|---|---|\n" + score("☑ fail")
    fx = fixture(gate, main=text)
    refused(f"{MERGE} {BRANCH}", fx.main)


# ── AC 4 — every copy is read ────────────────────────────────────────────────────────────────
def test_ac4_a_worktree_fail_under_an_unticked_main_row_refuses(gate):
    fx = fixture(gate, main=review(score(TEMPLATE)), wt=FAIL)
    refused(f"{MERGE} {BRANCH}", fx.main)


def test_ac4_a_main_fail_over_a_worktree_pass_refuses(gate):
    fx = fixture(gate, main=FAIL, wt=review(score("☑ pass")))
    refused(f"{MERGE} {BRANCH}", fx.main)


# ── AC 5 — what does not refuse ──────────────────────────────────────────────────────────────
NOT_FAILED = {
    "pass": review(score("☑ pass")),
    "passed": review(score("☑ passed")),
    "n/a": review(score("☑ N/A", "neither companion tool was run")),
    "blank": review(score("")),
    "template": review(score(TEMPLATE)),
    "fail-in-notes-only": review(score("☑ pass", "an earlier run read ☑ fail")),
    "no-score-row": review("| verify | ☑ pass | x |\n"),
}


@pytest.mark.parametrize("name", NOT_FAILED)
def test_ac5_a_row_that_is_not_a_ticked_fail_does_not_refuse(gate, name):
    fx = fixture(gate, main=NOT_FAILED[name], wt=NOT_FAILED[name])
    not_by_t400(f"{MERGE} --no-ff {BRANCH}", fx.main)
    not_by_t400(f"{PUSH} origin {BRANCH}", fx.main)


def test_ac5_no_review_file_does_not_refuse(gate):
    fx = fixture(gate)
    not_by_t400(f"{MERGE} {BRANCH}", fx.main)


def test_ac5_a_merge_that_brings_none_of_the_failed_work_goes_through(gate):
    fx = fixture(gate, main=FAIL)
    git(fx.main, "branch", "chore/notes", "main")
    not_by_t400(f"{MERGE} chore/notes", fx.main)


def test_a_row_that_names_no_branch_refuses_every_merge_on_doubt(gate):
    """The safe side, as for a parked ticket (T380): with no branch known for the failed task,
    no merge can be shown to leave its work out."""
    fx = fixture(gate, "no row", main=FAIL)
    git(fx.main, "branch", "chore/notes", "main")
    refused(f"{MERGE} chore/notes", fx.main)


def test_ac5_a_merge_of_main_into_the_task_branch_is_not_a_task_merge(gate):
    """T401: a commit already on `main` is not the failed task's own work."""
    fx = fixture(gate, wt=FAIL)
    git(fx.main, "commit", "-q", "--allow-empty", "-m", "main moves on")
    not_by_t400(f"{MERGE} main", fx.wt)


def test_ac5_an_aborted_merge_is_never_a_t400_refusal(gate):
    fx = fixture(gate, main=FAIL)
    not_by_t400(f"{MERGE} --abort", fx.main)


# ── AC 6 — the gate allowlist names T400 ─────────────────────────────────────────────────────
def test_ac6_the_gate_allowlist_names_t400_with_its_rule():
    assert "T400" in merge_gate_guard.AUTHORISED_TASKS
    text = open(merge_gate_guard.__file__, encoding="utf-8").read()
    assert "#   T400 —" in text
