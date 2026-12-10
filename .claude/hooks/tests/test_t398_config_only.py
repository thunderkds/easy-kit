#!/usr/bin/env python3
"""T398 — only the project's `.claude/sensitive-paths.txt` decides which paths ask
(`tasks/TASK_GUIDE_T398.md`, AC 1-5).

Run with:
    python3 -m pytest .claude/hooks/tests/test_t398_config_only.py -q -p no:cacheprovider
"""
import os
import shutil
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_pre_tool_sensitive_path import SHIPPED_PATTERNS  # noqa: E402
from test_t316_list_self_protect import ListTest, PREDICTING_GUIDE, TASK  # noqa: E402

LIST = ".claude/sensitive-paths.txt"
APPROVALS = ".claude/state/sensitive-approvals.json"
CONTROLS = (LIST, APPROVALS, APPROVALS + ".bak", ".claude/state/other.txt",
            ".claude/state/pending/x.json")


class Base(ListTest):
    def set_list(self, text):
        with open(self.list_path(), "w", encoding="utf-8") as f:
            f.write(text)

    def shipped_lines(self):
        with open(self.list_path(), encoding="utf-8") as f:
            return [line.strip() for line in f]


class UnlistedPaths(Base):
    online = False
    extra_lines = ()

    def test_ac1_unlisted_controls_are_silent(self):
        self.set_list(".env\n")
        for target in CONTROLS:
            for tool in ("Edit", "Write"):
                with self.subTest(tool=tool, target=target):
                    self.assert_silent(self.pre(tool, target))
            with self.subTest(tool="Bash", target=target):
                self.assert_silent(self.pre("Bash", f"rm {target}"))

    def test_ac1_cd_claude_is_silent(self):
        self.set_list(".env\n")
        self.assert_silent(self.pre("Bash", "cd .claude && ls state"))
        self.assert_silent(self.pre("Bash", "git -C .claude status"))

    def test_ac1_a_listed_path_still_asks(self):
        self.set_list(".env\n")
        self.assert_ask(self.pre("Edit", ".env"), ".env")

    def test_ac4_listed_state_folder_keeps_the_cd_rule(self):
        self.set_list(".claude/state/**\n")
        self.assert_ask(self.pre("Bash", "cd .claude && rm -rf state"))

    def test_ac5_a_negation_unmarks_a_control(self):
        self.set_list("sensitive-paths.txt\n!sensitive-paths.txt\n")
        self.assert_silent(self.pre("Edit", LIST))


class ShippedList(Base):
    online = False

    def setUp(self):
        super().setUp()
        shutil.copy(SHIPPED_PATTERNS, self.list_path())

    def test_ac2_shipped_list_names_the_controls(self):
        for line in ("sensitive-paths.txt", "sensitive-approvals.json", "sensitive-approvals.json.*"):
            self.assertIn(line, self.shipped_lines())

    def test_ac2_list_and_approvals_ask(self):
        for target in (LIST, APPROVALS, APPROVALS + ".bak"):
            with self.subTest(target=target):
                self.assert_ask(self.pre("Edit", target))

    def test_ac3_other_state_files_are_silent(self):
        self.assert_silent(self.pre("Write", ".claude/state/other.txt"))
        self.assert_silent(self.pre("Bash", "echo x > .claude/state/other.txt"))

    def test_shipped_list_marks_the_state_folder(self):
        self.assertIn(".claude/state", self.shipped_lines())

    def test_p1_a_folder_level_write_into_state_asks(self):
        # Review round 1 P1: each of these wrote the approval file with no ask.
        for command in FOLDER_WRITES:
            with self.subTest(command=command):
                self.assert_ask(self.pre("Bash", command))


# Review round 1 P1 (`tasks/TASK_REVIEW_T398.md`): folder-level writes into `.claude/state`.
FOLDER_WRITES = (
    "cp -r /tmp/evil/. .claude/state/",
    "cd .claude && cp -r /tmp/evil/. state/",
    "tar -xf /tmp/a.tar -C .claude/state",
    "rsync -a /tmp/evil/ .claude/state/",
    "mv /tmp/evil .claude/state",
    "cd .claude && rm -rf state",
)


class ShippedListOnline(Base):
    """The P1 end to end: in online mode a copied approval file must not land with no ask."""
    online = True

    def setUp(self):
        super().setUp()
        shutil.copy(SHIPPED_PATTERNS, self.list_path())

    def test_p1_a_folder_level_write_into_state_asks_online(self):
        for command in FOLDER_WRITES:
            with self.subTest(command=command):
                self.assert_ask(self.pre("Bash", command))

    def test_p1_a_folder_line_does_not_let_a_guide_exempt_the_folder(self):
        with open(os.path.join(self.project, "tasks", f"TASK_GUIDE_{TASK}.md"), "w") as f:
            f.write(PREDICTING_GUIDE.replace(".claude/sensitive-paths.txt", ".claude/state"))
        self.assert_ask(self.pre("Bash", "cp -r /tmp/evil/. .claude/state/"))

    def test_ac4_a_predicting_guide_does_not_exempt_the_list(self):
        with open(os.path.join(self.project, "tasks", f"TASK_GUIDE_{TASK}.md"), "w") as f:
            f.write(PREDICTING_GUIDE)
        self.assert_ask(self.pre("Edit", LIST), "sensitive-paths.txt")


class LaterBroaderLine(Base):
    """A later line that also matches a control path does not lower its treatment."""
    online = False
    extra_lines = (".claude/state/**", ".claude/**")

    def test_ac4_the_control_name_still_wins(self):
        for target, line in ((APPROVALS, "sensitive-approvals.json"), (LIST, "sensitive-paths.txt")):
            with self.subTest(target=target):
                self.assert_ask(self.pre("Write", target), f"pattern `{line}`")

    def test_ac4_a_predicting_guide_still_does_not_exempt_it(self):
        with open(os.path.join(self.project, "tasks", f"TASK_GUIDE_{TASK}.md"), "w") as f:
            f.write(PREDICTING_GUIDE)
        self.assert_ask(self.pre("Edit", LIST), "pattern `sensitive-paths.txt`")


class OnlineApproval(Base):
    online = True
    extra_lines = ()

    def test_ac4_a_yes_records_no_approval_for_a_listed_control(self):
        self.approve("Write", LIST)
        self.assertEqual(self.all_approved_keys(), [])
        self.assert_ask(self.pre("Write", LIST), "sensitive-paths.txt")


if __name__ == "__main__":
    unittest.main()
