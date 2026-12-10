#!/usr/bin/env python3
"""T400 — the merge gate reads a failed Companion score row in any column.

The rule (`tasks/TASK_GUIDE_T400.md` § "The rule", narrowed by the owner on 2026-12-03, "T400: 1"):
a merge or push is refused when a ref it sends carries a ticked `☑ fail` score row in a report the
ref changes, or when a task the ref names has one in the main checkout or in its own worktree. A
command the gate cannot parse is refused while one of those copies on disk reads `fail`.

  AC 1  a merge is refused with the task in Todo, In Progress, Ready for Review, Done or no row.
  AC 2  a push is refused to any name or place, in the push forms `tasks/TASK_REVIEW_T390.md` round 4 lists.
  AC 3  a fail in the second or a later score row refuses.
  AC 4  a fail in the task's own worktree under an unticked main-checkout row refuses.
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
PASS = review(score("☑ pass", "overall 88"))


ROW = ("- [ ] **T900** — fixture | agent | C1 | Risk: Low | P1 | Started 2026-12-02 · branch "
       f"`{BRANCH}`\n")


def lane(section):
    """A board with T900's row, naming its branch, in `section` (or no row at all)."""
    if section == "no row":
        return kanban()
    return kanban().replace(f"### {section}\n", f"### {section}\n{ROW}")


def report(checkout):
    return os.path.join(checkout, "tasks", "TASK_REVIEW_T900.md")


def fixture(gate_fixture, section="Done", main=None, wt=None, committed=None):
    """T900's branch with one commit of its own; its review file as given in each copy."""
    fx = gate_fixture(lane(section))
    if committed is not None:
        write(report(fx.wt), committed)
        git(fx.wt, "add", "-A")
    git(fx.wt, "commit", "-q", "--allow-empty", "-m", "T900: work")
    if main is not None:
        write(report(fx.main), main)
    if wt is not None:
        write(report(fx.wt), wt)
    return fx


def tip_only(gate_fixture, name="TASK_REVIEW_T900.md", text=FAIL):
    """The fail is in the branch's commit and in no working copy: T900's worktree is gone."""
    fx = fixture(gate_fixture)
    write(os.path.join(fx.wt, "tasks", name), text)
    git(fx.wt, "add", "-A")
    git(fx.wt, "commit", "-q", "-m", "T900: score")
    git(fx.main, "worktree", "remove", "--force", fx.wt)
    return fx


def with_branches(fx):
    """`chore/notes` holds none of T900's work; the other refs are at T900's tip."""
    git(fx.main, "branch", "chore/notes", "main")
    git(fx.main, "branch", "chore/carrier", BRANCH)
    git(fx.main, "branch", "feat/t900+x", BRANCH)
    git(fx.main, "tag", "keep", BRANCH)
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
    os.remove(report(fx.wt))  # no working-tree copy
    refused(f"{MERGE} {BRANCH}", fx.main)


def test_ac1_a_guide_held_fail_refuses(gate):
    fx = fixture(gate)
    write(os.path.join(fx.main, "tasks", "TASK_GUIDE_T900.md"),
          "# TASK_GUIDE — T900\n\n### Evidence (filled by reviewer at Stage 4/5)\n\n"
          "| Check | Result | Notes |\n|---|---|---|\n" + score("☑ **failed**"))
    refused(f"{MERGE} {BRANCH}", fx.main)


def test_ac1_a_branch_that_carries_the_failed_row_is_refused(gate):
    fx = fixture(gate, committed=FAIL)
    git(fx.main, "branch", "chore/carrier", BRANCH)
    refused(f"{MERGE} chore/carrier", fx.main)


def test_ac1_every_branch_of_an_octopus_merge_is_read(gate):
    refused(f"{MERGE} chore/notes chore/carrier", with_branches(tip_only(gate)).main)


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
                                     f"{PUSH} origin HEAD:main", f"{PUSH} origin HEAD:other",
                                     f"{PUSH} ../elsewhere.git HEAD", f"{PUSH} origin @:other"])
def test_ac2_a_push_from_the_task_worktree_is_refused(gate, command):
    fx = fixture(gate, wt=FAIL)
    refused(command, fx.wt)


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
]
CARRIER = [f"{PUSH} origin chore/carrier", f"{PUSH} origin chore/carrier:other"]


@pytest.mark.parametrize("command", OTHER_NAMES)
def test_ac2_a_fail_only_on_disk_is_refused_to_any_name_or_place(gate, command):
    refused(command, with_branches(fixture(gate, wt=FAIL)).main)


@pytest.mark.parametrize("command", [
    f"{PUSH} origin {BRANCH}",
    f"{PUSH} -u origin {BRANCH}",
    f"{PUSH} origin {BRANCH} 2>&1 | tail -3",
    f"{MERGE} --no-ff {BRANCH}",
    f"{MERGE} chore/carrier",
    f"git pull . {BRANCH}",
    "git pull . chore/carrier",
    "git pull --no-rebase . chore/carrier:x",
    f"{PUSH} origin keep",
    f"{PUSH} origin tag keep",
    f"{PUSH} origin feat/t900+x",
    *OTHER_NAMES,
    *CARRIER,
])
def test_ac2_a_fail_only_in_the_sent_commit_is_refused(gate, command):
    refused(command, with_branches(tip_only(gate)).main)


def test_ac2_a_guide_fail_only_in_a_carrier_branchs_commit_is_refused(gate):
    guide = "# TASK_GUIDE — T900\n\n" + FAIL.split("\n\n", 1)[1]
    fx = with_branches(tip_only(gate, "TASK_GUIDE_T900.md", guide))
    refused(f"{PUSH} origin chore/carrier", fx.main)
    refused(f"{MERGE} chore/carrier", fx.main)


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
    f"git branch -D {BRANCH} && {PUSH} origin --delete {BRANCH}",
    f"git branch -D {BRANCH} && {PUSH} origin :{BRANCH}",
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
    f"{PUSH} origin 'refs/heads/*:refs/heads/*'",
    f"{PUSH} --all origin",
    f"{PUSH} --force-with-lease=x origin {BRANCH}",
])
def test_a_delete_or_an_unread_form_does_not_hide_a_push(gate, command):
    refused(command, fixture(gate, main=FAIL, wt=FAIL).main)


@pytest.mark.parametrize("where", ["on disk", "tip only"])
def test_ac5_a_push_that_sends_none_of_the_failed_work_goes_through(gate, where):
    fx = with_branches(fixture(gate, main=FAIL, wt=FAIL) if where == "on disk" else tip_only(gate))
    for command in (f"{PUSH} origin chore/notes", f"{PUSH} origin chore/notes:{BRANCH}",
                    f"{PUSH} origin main", f"{MERGE} chore/notes"):
        not_by_t400(command, fx.main)


# ── The sent ref: what it says itself ─────────────────────────────────────────────────────────
def test_a_remote_tracking_branch_and_a_bare_hash_are_read_too(gate):
    fx = tip_only(gate)
    sha = git(fx.main, "rev-parse", BRANCH)
    git(fx.main, "update-ref", f"refs/remotes/origin/{BRANCH}", sha)
    git(fx.main, "branch", "-q", "-D", BRANCH)
    for source in (f"origin/{BRANCH}", sha):
        refused(f"{PUSH} origin {source}:refs/heads/other", fx.main)
        refused(f"{MERGE} {source}", fx.main)


def test_a_ref_with_no_shared_history_is_judged_by_every_report_it_holds(gate):
    fx = fixture(gate)
    git(fx.wt, "checkout", "-q", "--orphan", "chore/orphan")
    write(report(fx.wt), FAIL)
    git(fx.wt, "add", "-A")
    git(fx.wt, "commit", "-q", "-m", "no shared history")
    git(fx.main, "worktree", "remove", "--force", fx.wt)
    refused(f"{PUSH} origin chore/orphan", fx.main)


@pytest.mark.parametrize("key, value", [("diff.relative", "true"), ("core.quotePath", "false"),
                                        ("diff.noprefix", "true"), ("color.ui", "always")])
def test_git_config_does_not_hide_the_row(gate, key, value):
    fx = with_branches(tip_only(gate))
    git(fx.main, "config", key, value)
    os.makedirs(os.path.join(fx.main, "sub"))
    refused(f"{PUSH} origin chore/carrier", os.path.join(fx.main, "sub"))


@pytest.mark.parametrize("failing", ["rev-list", "diff", "ls-tree", "cat-file"])
def test_a_git_timeout_while_reading_the_ref_refuses(gate, monkeypatch, failing):
    fx = with_branches(tip_only(gate))
    real = merge_gate.subprocess.run

    def run(argv, *args, **kwargs):
        if failing in argv:
            raise merge_gate.subprocess.TimeoutExpired(argv, 5)
        return real(argv, *args, **kwargs)
    monkeypatch.setattr(merge_gate.subprocess, "run", run)
    assert merge_gate.failed_score_blockers(f"{PUSH} origin chore/carrier", fx.main)


def test_ac5_a_fail_the_ref_only_inherited_from_main_is_not_its_own(gate):
    fx = fixture(gate)
    write(os.path.join(fx.main, "tasks", "TASK_REVIEW_T901.md"), FAIL)
    git(fx.main, "add", "-A")
    git(fx.main, "commit", "-q", "-m", "old fail")
    git(fx.main, "branch", "chore/later", "main")
    git(fx.wt, "reset", "-q", "--hard", "chore/later")
    git(fx.wt, "commit", "-q", "--allow-empty", "-m", "T900: work")
    for command in (f"{PUSH} origin {BRANCH}", f"{PUSH} origin chore/later", f"{MERGE} {BRANCH}"):
        not_by_t400(command, fx.main)


# ── The copies on disk: the main checkout and the task's own worktree ─────────────────────────
def test_the_board_rows_branch_names_the_task_without_the_id(gate):
    fx = fixture(gate)
    write(fx.kanban, lane("Done").replace(BRANCH, "chore/score-fix"))
    git(fx.wt, "switch", "-q", "-c", "chore/score-fix")
    write(report(fx.wt), FAIL)
    for command, cwd in ((f"{PUSH} origin chore/score-fix", fx.main),
                         (f"{MERGE} chore/score-fix", fx.main), (f"{PUSH} origin HEAD:x", fx.wt)):
        refused(command, cwd)


def other_worktree(fx, text):
    """T901's worktree, cut from T900's branch, with its own copy of T900's report."""
    path = os.path.join(fx.root, "wt-t901")
    git(fx.main, "worktree", "add", "-q", "-b", "feat/t901-y", path, BRANCH)
    write(report(path), text)
    return path


def test_another_tasks_worktree_does_not_hold_the_task(gate, monkeypatch):
    """A new score frees the task: a stale copy in T901's worktree is not asked."""
    fx = fixture(gate, committed=FAIL)
    other = other_worktree(fx, FAIL)
    write(report(fx.wt), PASS)
    git(fx.wt, "commit", "-q", "-am", "T900: scored again")
    monkeypatch.setattr(merge_gate, "worktree_tasks_dirs",
                        lambda: [os.path.join(d, "tasks") for d in (other, fx.wt)])
    for command in (f"{MERGE} --no-ff {BRANCH}", f"{PUSH} origin {BRANCH}",
                    f"{PUSH} origin {BRANCH} > push.log"):
        not_by_t400(command, fx.main)
    refused(f"{PUSH} origin {BRANCH}~1:zz", fx.main)  # the commit that still reads `fail`
    refused(f"{PUSH} origin feat/t901-y", fx.main)    # and the branch that still carries it


def test_the_main_checkout_is_read_from_a_session_rooted_in_another_worktree(gate, monkeypatch):
    fx = fixture(gate, main=FAIL)
    other = other_worktree(fx, PASS)
    monkeypatch.setattr(merge_gate, "TASKS_DIR", os.path.join(other, "tasks"))
    monkeypatch.setattr(merge_gate, "worktree_tasks_dirs",
                        lambda: [os.path.join(d, "tasks") for d in (fx.main, fx.wt)])
    refused(f"{PUSH} origin {BRANCH}", other)


def test_the_tasks_detached_worktree_is_its_own_by_its_folder(gate):
    fx = fixture(gate, wt=FAIL)
    git(fx.wt, "checkout", "-q", "--detach")
    refused(f"{PUSH} origin {BRANCH}", fx.main)


def test_a_pull_is_judged_by_the_task_it_names(gate):
    fx = fixture(gate, main=FAIL)
    refused(f"git pull origin {BRANCH}", fx.main)
    not_by_t400("git pull", fx.main)
    not_by_t400("git pull origin main", fx.main)


# ── The two gaps the owner accepted ("T400: 1"), pinned so that a change is seen ──────────────
def test_accepted_gap_an_unread_command_with_the_row_only_in_a_commit(gate):
    not_by_t400(f"{PUSH} origin {BRANCH} > push.log", tip_only(gate).main)


def test_accepted_gap_a_branch_with_the_tasks_commits_but_not_the_failed_row(gate):
    fx = tip_only(gate)
    git(fx.main, "branch", "chore/early", f"{BRANCH}~1")
    not_by_t400(f"{PUSH} origin chore/early", fx.main)


# ── AC 3 — every score row is read ───────────────────────────────────────────────────────────
@pytest.mark.parametrize("first", ["☑ pass", TEMPLATE, "☑ N/A"])
@pytest.mark.parametrize("where", ["main", "committed"])
def test_ac3_a_fail_in_a_later_score_row_refuses(gate, first, where):
    fx = fixture(gate, **{where: review(score(first), score("☑ fail"))})
    refused(f"{MERGE} {BRANCH}", fx.main)


def test_ac3_a_fail_under_a_later_evidence_section_refuses(gate):
    """Review round 1 P2-1: a later round's own `### Evidence` heading is read too."""
    text = review(score("☑ pass")) + "\n## Round 2\n\n### Evidence\n\n| Check | Result | Notes |\n" \
        "|---|---|---|\n" + score("☑ fail")
    fx = fixture(gate, main=text)
    refused(f"{MERGE} {BRANCH}", fx.main)


# ── AC 4 — both copies on disk are read ──────────────────────────────────────────────────────
def test_ac4_a_worktree_fail_under_an_unticked_main_row_refuses(gate):
    fx = fixture(gate, main=review(score(TEMPLATE)), wt=FAIL)
    refused(f"{MERGE} {BRANCH}", fx.main)
    refused(f"{PUSH} origin {BRANCH}", fx.main)


def test_ac4_a_main_fail_over_a_worktree_pass_refuses(gate):
    fx = fixture(gate, main=FAIL, wt=PASS)
    refused(f"{MERGE} {BRANCH}", fx.main)


# ── AC 5 — what does not refuse ──────────────────────────────────────────────────────────────
NOT_FAILED = {
    "pass": PASS,
    "passed": review(score("☑ passed")),
    "n/a": review(score("☑ N/A", "neither companion tool was run")),
    "blank": review(score("")),
    "template": review(score(TEMPLATE)),
    "fail-in-notes-only": review(score("☑ pass", "an earlier run read ☑ fail")),
    "no-score-row": review("| verify | ☑ pass | x |\n"),
}


@pytest.mark.parametrize("name", NOT_FAILED)
def test_ac5_a_row_that_is_not_a_ticked_fail_does_not_refuse(gate, name):
    text = NOT_FAILED[name]
    fx = fixture(gate, main=text, committed=text)
    for command in (f"{MERGE} --no-ff {BRANCH}", f"{PUSH} origin {BRANCH}",
                    f"{PUSH} origin {BRANCH} > push.log"):
        not_by_t400(command, fx.main)


def test_ac5_no_review_file_does_not_refuse(gate):
    fx = fixture(gate)
    not_by_t400(f"{MERGE} {BRANCH}", fx.main)


def test_ac5_a_failed_task_with_no_known_branch_does_not_hold_other_work(gate):
    fx = fixture(gate, "no row", main=FAIL)
    git(fx.main, "branch", "chore/notes", "main")
    for command in (f"{MERGE} chore/notes", f"{PUSH} origin chore/notes", f"{PUSH} origin main"):
        not_by_t400(command, fx.main)


def test_ac5_a_merge_of_main_into_the_task_branch_is_not_a_task_merge(gate):
    """T401: `main` names no task and changes no report against itself."""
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
    assert '"T400: 1"' in text


# ── Never looser than the gate without T400 ───────────────────────────────────────────────────
def test_the_check_only_adds_refusals(gate, monkeypatch):
    fx = with_branches(fixture(gate, "Ready for Review", main=FAIL))
    commands = [f"{MERGE} {BRANCH}", f"{PUSH} origin {BRANCH}", f"{PUSH} origin chore/notes",
                f"{PUSH} origin --delete {BRANCH}", f"{PUSH} --all", "gh pr merge 7",
                f"{MERGE} --abort", "git rebase main", "git pull"]
    with_check = {c: reason(c, fx.main) for c in commands}
    monkeypatch.setattr(merge_gate, "failed_score_blockers", lambda command, cwd: [])
    without = {c: reason(c, fx.main) for c in commands}
    assert any(without.values())  # the Ready for Review read still refuses on its own
    for command in commands:
        assert without[command] is None or with_check[command] is not None, command
