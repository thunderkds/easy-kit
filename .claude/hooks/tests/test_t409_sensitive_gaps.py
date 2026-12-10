#!/usr/bin/env python3
"""T409: sensitive-path gaps left after T397 (`tasks/TASK_GUIDE_T409.md`, AC 1-6).

  * AC 1, 2: a `\\` line continuation before a folder command's folder no longer hides the folder.
  * AC 3: a link inside a `{a,b}` brace list is walked like the bare link.
  * AC 4 (owner D1 = A): a command over `MAX_SECOND_READING` characters with another hit asking
    still names the predicted path in the ask and in the `[admin]` log.
  * AC 5, 6: no new asks for a harmless continuation or a `\\` newline inside single quotes.

Same harness as `test_t397_sensitive_gaps.py`.

Run with:
    python3 -m pytest .claude/hooks/tests/test_t409_sensitive_gaps.py -q -p no:cacheprovider
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from test_t314_backslash_key import LOCAL_GUIDE, TASK  # noqa: E402
from test_t371_admin_approval import AdminApproval  # noqa: E402
from test_t382_silent_writes import LocalHookTest  # noqa: E402

LONG = "git " + "-c a=b " * 600 + "status"  # about 4200 characters, over MAX_SECOND_READING


class Ac1Ac2ContinuationBeforeTheFolder(LocalHookTest):
    def setUp(self):
        super().setUp()
        self.write_file("config/.env")

    def test_ac1_a_continued_move_names_the_folder(self):
        reason = self.assert_ask(self.bash("mv \\\nconfig gone"), "config")
        self.assertIn(".env", reason)

    def test_ac2_rm_and_find_after_a_continuation(self):
        self.assert_all_ask(("rm -r \\\nconfig", "find \\\nconfig -delete", "rm \\\n-r \\\nconfig"),
                            "config")

    def test_ac2_an_escaped_backslash_or_a_crlf_still_ends_the_segment(self):
        # `\\` then a newline: the newline is a real command end, `config` is its own command.
        # `\` then CRLF: the shell escapes the `\r` and ends the command at the `\n` (no continuation).
        # `mv \\` newline `config gone`: bash moves a file named `\`; joining would read `mv config gone`
        self.assert_all_silent(("echo a\\\\\nconfig", "mv \\\\\nconfig gone", "rm -r \\\r\nconfig",
                                "mv \\\r\nconfig gone"))

    def test_ac2_a_backslash_ending_a_comment_is_no_continuation(self):
        # Review round 1: bash ends a comment at the newline, so `rm -r config` runs (asked on main)
        self.assert_all_ask(("echo hi # note \\\nrm -r config", "# \\\nrm -r config",
                             "echo hi;# \\\nmv config gone"), "config")
        self.assert_all_ask(("echo a#b \\\n; rm -r config",), "config")  # `a#b` starts no comment

    def test_ac2_a_quoted_hash_before_a_continuation_does_not_stop_the_join(self):
        # Review round 3 (P2-1): bash joins these lines and removes `config`; silent on main too
        self.assert_all_ask(('rm -r "a #b" \\\nconfig', "rm -r 'a #b' \\\nconfig",
                             "rm -r a\\ #b \\\nconfig", 'mv "x #" \\\nconfig gone',
                             'find "x #y" \\\nconfig -delete'), "config")

    def test_ac2_an_escaped_quote_cannot_hide_a_comment_from_the_join(self):
        # Security review round 2: the quote stripper pairs `\"` with a later quote and removes the
        # `#`; bash keeps the comment, ends it at the newline and runs `rm` (asked on main)
        self.assert_all_ask(('echo \\" #" \\\nrm -rf config', 'echo "a\\"b" #" \\\nrm -rf config',
                             "echo \\' #' \\\nrm -rf config", 'grep x \\" #" \\\nrm -rf config'),
                            "config")


@unittest.skipUnless(hasattr(os, "symlink"), "needs symlinks")
class Ac3LinkInsideBraces(LocalHookTest):
    def test_ac3_a_brace_list_holding_a_link_asks_like_the_bare_link(self):
        self.write_file("real/secrets/s.txt")
        self.make_dir("fine")
        self.link("lkreal", "real")
        self.assert_all_ask(("rm -rf lkreal", "rm -rf {lkreal,fine}", "rm -rf {fine,lkreal}"),
                            "secrets")

    def test_ac3_a_quoted_or_escaped_brace_folder_is_still_walked(self):
        # Security review round 2: bash does not expand these; it removes the folder named `{q,x}`
        self.write_file("{q,x}/.env")
        self.assert_all_ask(('rm -rf "{q,x}"', "rm -rf '{q,x}'", "rm -rf \\{q,x\\}",
                             "find \\{q,x} -delete"), "{q,x}")


class Ac4LongCommandNamesThePredictedPath(LocalHookTest):
    def test_ac4_the_ask_names_the_predicted_path_over_the_limit(self):
        self.predict()
        command = "echo y > .env; tee infra/main.tf:evil; " + LONG
        self.assertGreater(len(command), 4000)
        reason = self.assert_ask(self.bash(command), ".env")
        self.assertIn("infra/main.tf", reason)
        # D1 = A keeps the cost bound: the command is not read a second time (review round 3, P3-2)
        self.assertIn("is not read a second time", reason)


class Ac4LongCommandAdminLog(AdminApproval):
    def test_ac4_the_admin_log_names_the_predicted_path_over_the_limit(self):
        with open(os.path.join(self.project, "tasks", f"TASK_GUIDE_{TASK}.md"), "w") as f:
            f.write(LOCAL_GUIDE)
        os.makedirs(os.path.join(self.project, "infra"), exist_ok=True)
        command = "echo y > .env; tee infra/main.tf:evil; " + LONG
        self.assert_approved(self.pre("Bash", command))
        lines = self.log_lines()
        self.assertEqual(len(lines), 1, lines)
        self.assertIn(".env", lines[0]["paths"])
        self.assertTrue(any(p.startswith("infra/main.tf") for p in lines[0]["paths"]), lines[0])


class Ac5Ac6NoNewAsks(LocalHookTest):
    def test_ac5_harmless_continuations_stay_silent(self):
        self.write_file("plain/a.txt")
        self.assert_all_silent(("echo a \\\nb", "mv \\\nplain other"))

    def test_ac6_a_continuation_inside_single_quotes_is_not_joined(self):
        self.write_file("plain/a.txt")
        self.assert_all_silent(("echo 'x\\\ny'; rm -r plain",))

    def test_ac4_a_long_command_with_only_the_predicted_file_stays_silent(self):
        self.predict()
        self.make_dir("infra")
        self.assert_all_silent(("tee infra/main.tf < /dev/null; " + LONG,))


if __name__ == "__main__":
    unittest.main()
