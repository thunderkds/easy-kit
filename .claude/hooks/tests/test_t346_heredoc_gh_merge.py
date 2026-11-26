#!/usr/bin/env python3
"""T346 — a heredoc body that names a GitHub merge command is data, not a merge: `gh_merge_hit`
strips heredoc bodies before it unquotes words, so `<<'EOF'` keeps its quoted tag.
Every board and repo here is constructed.
Run with: python3 -m pytest .claude/hooks/tests/test_t346_heredoc_gh_merge.py -v
"""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_merge_gate_t210 import gate, kanban, merge_gate, reason  # noqa: E402

assert gate  # the fixture, imported for pytest

MERGE = "gh pr " + "merge 12 --squash"  # split so this file never holds the whole command as one literal
API = "gh api repos/o/r/pulls/3/" + "merge -X PUT"

DATA = {
    "quoted-tag": f"cat <<'EOF'\n{MERGE}\nEOF\n",
    "quoted-tag-to-file": f"cat <<'EOF' > notes.md\nrun {MERGE} later\nEOF\n",
    "double-quoted-tag": f'cat <<"EOF"\n{MERGE}\nEOF\n',
    "api-form": f"cat <<'EOF'\n{API}\nEOF\n",
    "commit-message": f"git commit -m \"$(cat <<'EOF'\nnote: {MERGE}\nEOF\n)\"",
}
STILL_MERGES = {
    "merge-after-heredoc": f"cat <<'EOF'\nnotes\nEOF\n{MERGE}",
    "merge-before-heredoc": f"{MERGE} && cat <<'EOF'\nnotes\nEOF\n",
    "quoted-verb-after-heredoc": "cat <<'EOF'\nnotes\nEOF\ngh pr \"merge\" 12",
    "heredoc-feeds-a-shell": f"bash <<'EOF'\n{MERGE}\nEOF\n",
}


@pytest.mark.parametrize("command", DATA.values(), ids=DATA.keys())
def test_ac1_a_heredoc_body_naming_a_gh_merge_is_not_a_hit(command):
    assert merge_gate.gh_merge_hit(command) is False, command


@pytest.mark.parametrize("command", DATA.values(), ids=DATA.keys())
def test_ac2_the_gate_lets_such_a_command_through_while_a_task_is_open(gate, command):
    fx = gate(kanban(in_progress=("T900",)))
    assert reason(command, fx.main) is None, command


@pytest.mark.parametrize("command", STILL_MERGES.values(), ids=STILL_MERGES.keys())
def test_ac3_a_real_gh_merge_next_to_a_heredoc_is_still_a_hit(command):
    assert merge_gate.gh_merge_hit(command) is True, command


# Review round 1, P3-1: the one security boundary of the change. The shell expands `$(…)` in an
# unquoted-tag body, so that body can run a merge; a quoted-tag body is never expanded.
def test_ac5_an_unquoted_tag_body_that_runs_a_gh_merge_is_still_a_hit():
    assert merge_gate.gh_merge_hit(f"cat <<EOF\n$({MERGE})\nEOF\n") is True


def test_ac6_a_quoted_tag_body_with_a_command_substitution_is_data():
    assert merge_gate.gh_merge_hit(f"cat <<'EOF'\n$({MERGE})\nEOF\n") is False
