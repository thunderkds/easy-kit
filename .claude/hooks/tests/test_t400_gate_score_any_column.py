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
