#!/usr/bin/env python3
"""T376 — under `[admin]` the sensitive-path hook treats `.claude/state/**` like any other
sensitive path, but the guard's controls still ask (`tasks/TASK_GUIDE_T376.md`, AC 1-4).

  * Outside `[admin]` every `.claude/state` call asks, as before.
  * Under `[admin]` a read of the state folder passes with no log; a write of a named file in it
    passes (no decision) after one log line.
  * Still asked under `[admin]`, a read included: the approval file, `.claude/state/pending/**`
    and the pattern list. A write on a folder (`rm -rf .claude/state`) or after `cd .claude` asks.

Same harness as `test_t371_admin_approval.py`.

Run with:
    python3 -m pytest .claude/hooks/tests/test_t376_admin_state_folder.py -q -p no:cacheprovider
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_t371_admin_approval import AdminApproval  # noqa: E402



class StateFolder(AdminApproval):
    def setUp(self):
        super().setUp()
        state = os.path.join(self.project, ".claude", "state")
        os.makedirs(os.path.join(state, "pending"), exist_ok=True)
        for rel in ("foo.json", "sensitive-approvals.json", os.path.join("pending", "x.json")):
            with open(os.path.join(state, rel), "w") as f:
                f.write("{}\n")


class OutsideAdmin(StateFolder):
    requests = ("do the task",)

    def test_ac1_without_the_tag_the_state_folder_asks(self):
        for tool, target in (("Bash", "cat .claude/state/foo.json"),
                             ("Write", ".claude/state/foo.json"),
                             ("Bash", "cd .claude && ls")):
            with self.subTest(tool=tool, target=target):
                self.assert_ask(self.pre(tool, target))
        self.assertEqual(self.log_lines(), [])


class UnderAdmin(StateFolder):
    def test_ac2_a_read_of_the_state_folder_passes_with_no_log(self):
        for cmd in ("cat .claude/state/foo.json", "ls .claude/state"):
            with self.subTest(command=cmd):
                proc = self.pre("Bash", cmd)
                self.assert_approved(proc)
                self.assertEqual(proc.stdout.strip(), "")
        self.assertEqual(self.log_lines(), [])

    def test_ac3_a_write_of_a_named_state_file_passes_and_is_logged(self):
        self.assert_approved(self.pre("Write", ".claude/state/foo.json"))
        self.assert_approved(self.pre("Bash", "rm .claude/state/foo.json"))
        lines = self.log_lines()
        self.assertEqual(len(lines), 2, lines)
        self.assertIn(".claude/state/**", str(lines))

    def test_ac4_the_guards_controls_still_ask(self):
        for tool, target in (("Write", ".claude/state/sensitive-approvals.json"),
                             ("Bash", "cat .claude/state/sensitive-approvals.json"),
                             ("Write", ".claude/state/pending/x.json"),
                             ("Bash", "cat .claude/state/pending/x.json"),
                             ("Edit", ".claude/sensitive-paths.txt")):
            with self.subTest(tool=tool, target=target):
                self.assert_ask(self.pre(tool, target))

    def test_ac4_a_folder_or_cd_write_still_asks(self):
        for cmd in ("rm -rf .claude/state", "cd .claude && printf x > y"):
            with self.subTest(command=cmd):
                self.assert_ask(self.pre("Bash", cmd))

    def test_edge_a_link_that_leaves_the_project_still_asks(self):
        outside = os.path.join(self.anchors, "outside.json")
        open(outside, "w").close()
        os.symlink(outside, os.path.join(self.project, ".claude", "state", "link.json"))
        self.assert_ask(self.pre("Bash", "printf x > .claude/state/link.json"))

    def test_edge_an_approvals_backup_still_asks(self):
        self.assert_ask(self.pre("Write", ".claude/state/sensitive-approvals.json.bak"))


if __name__ == "__main__":
    unittest.main()
