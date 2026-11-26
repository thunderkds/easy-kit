#!/usr/bin/env python3
"""T377 — the `[ticket]` session tag gets the sensitive-path hook's `[admin]` rule
(`tasks/TASK_GUIDE_T377.md`, AC 1-4).

  * Under `[ticket]` a read passes with no log; a write gets no decision after one log line whose
    `tag` is `ticket`; the note names `[ticket]`.
  * The guard's controls still ask under `[ticket]`.
  * `[ticket]` then `[stop]`, or `[auto]` alone: every sensitive call asks.
  * Under `[admin]` the log line's `tag` is `admin`.

Same harness as `test_t376_admin_state_folder.py`.

Run with:
    python3 -m pytest .claude/hooks/tests/test_t377_ticket_tag.py -q -p no:cacheprovider
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_t376_admin_state_folder import StateFolder  # noqa: E402


class UnderTicket(StateFolder):
    requests = ("work the board [ticket]",)

    def test_ac1_a_read_passes_with_no_log(self):
        proc = self.pre("Bash", "cat config/.env")
        self.assert_approved(proc)
        self.assertEqual(proc.stdout.strip(), "")
        self.assertEqual(self.log_lines(), [])

    def test_ac1_a_write_passes_and_is_logged_with_the_tag(self):
        out = self.assert_approved(self.pre("Write", ".env"))
        self.assert_approved(self.pre("Bash", "rm .claude/state/foo.json"))
        lines = self.log_lines()
        self.assertEqual(len(lines), 2, lines)
        self.assertEqual({line.get("tag") for line in lines}, {"ticket"})
        self.assertIn("[ticket]", str(out))

    def test_ac2_the_guards_controls_still_ask(self):
        for tool, target in (("Write", ".claude/state/sensitive-approvals.json"),
                             ("Bash", "cat .claude/state/pending/x.json"),
                             ("Edit", ".claude/sensitive-paths.txt")):
            with self.subTest(tool=tool, target=target):
                self.assert_ask(self.pre(tool, target))


class TicketThenStop(StateFolder):
    requests = ("work the board [ticket]", "pause now [stop]")

    def test_ac3_stop_ends_it(self):
        self.assert_ask(self.pre("Write", ".env"))
        self.assertEqual(self.log_lines(), [])


class AutoAlone(StateFolder):
    requests = ("do the task [auto]",)

    def test_ac3_auto_alone_gets_nothing(self):
        self.assert_ask(self.pre("Write", ".env"))
        self.assertEqual(self.log_lines(), [])


class AdminAndTicketInOneRequest(StateFolder):
    requests = ("work the board [admin] [ticket]",)

    def test_ticket_wins_and_the_rule_holds(self):
        self.assert_approved(self.pre("Write", ".env"))
        self.assertEqual([line.get("tag") for line in self.log_lines()], ["ticket"])


class AdminThenTicket(StateFolder):
    requests = ("do it [admin]", "now the board [ticket]")

    def test_the_later_tag_is_in_force(self):
        self.assert_approved(self.pre("Write", ".env"))
        self.assertEqual([line.get("tag") for line in self.log_lines()], ["ticket"])


class UnderAdminTag(StateFolder):
    def test_ac4_the_admin_log_line_names_admin(self):
        self.assert_approved(self.pre("Write", ".env"))
        self.assertEqual([line.get("tag") for line in self.log_lines()], ["admin"])


if __name__ == "__main__":
    unittest.main()
