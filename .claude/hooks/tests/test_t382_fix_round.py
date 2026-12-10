#!/usr/bin/env python3
"""T382 fix round 1: the two gaps the failed auto verify run named (R2-1, R2-2).

Run with:
    python3 -m pytest .claude/hooks/tests/test_t382_fix_round.py -q -p no:cacheprovider
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from test_t382_silent_writes import BS, LocalHookTest  # noqa: E402


class CommentIsNoCommitMessage(LocalHookTest):
    def setUp(self):
        super().setUp()
        self.predict()

    def test_ac4_a_comment_cannot_open_a_commit_message(self):
        self.assert_all_ask(tuple(
            f'git commit -m x # {flag}"\ntee infra/main.tf:evil\n# "'
            for flag in ("-m", "--message=", "--message ", "-am ")
        ) + ('git commit # -m "\ntee infra/main.tf:evil\n# "',
             "echo z > infra/main.tf # it's\ntee infra/main.tf:evil\n# '",
             "(# x) tee infra/main.tf:evil"))

    def test_ac5_a_comment_on_a_predicted_write_stays_silent(self):
        self.assert_all_silent((
            "echo z > infra/main.tf # update it", "cat infra/main.tf # don't print infra/main.tf:1",
            "# infra/main.tf: next\necho z > infra/main.tf",
        ))


@unittest.skipIf(os.sep == BS, "backslash is a path separator on this OS")
class LiteralBackslashFolders(LocalHookTest):
    def test_ac6_a_cd_into_a_folder_named_with_a_backslash(self):
        self.write_file("g" + BS + "x/d/k.pem")
        self.assert_all_ask((f"cd 'g{BS}x' && rm -rf d", f'cd "g{BS}x"; mv d gone',
                             f"pushd 'g{BS}x' && find d -delete"))

    def test_ac6_a_redirect_character_inside_the_quoted_name(self):
        self.write_file("g/c" + BS + "d>e/.env")
        self.assert_all_ask((f"rm -r 'g/c{BS}d>e'", f'rm -rf "g/c{BS}d>e" 2>/dev/null',
                             f"mv 'g/c{BS}d>e'>log gone"))

    def test_ac8_a_backslash_cd_to_no_folder_adds_nothing(self):
        self.assert_all_silent(("; ".join(f"cd a{BS} {n}" for n in range(8)) + "; echo done",))


if __name__ == "__main__":
    unittest.main()
