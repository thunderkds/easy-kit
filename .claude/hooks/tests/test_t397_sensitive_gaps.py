#!/usr/bin/env python3
"""T397: the sensitive-path gaps the T382 round 2 review left (`tasks/TASK_GUIDE_T397.md`, AC 1-8).

  * AC 1, 2, 6, 7: writes the hook let through in silence ask, and the ask (and the `[admin]` log)
    names every path.
  * AC 3, 5: extra prompts on a predicted file stay silent.
  * AC 4: one folder tree is walked once, so a link does not halve the walk budget.

Same harness as `test_t382_silent_writes.py` (`LocalHookTest`) and `test_t371_admin_approval.py`.

Run with:
    python3 -m pytest .claude/hooks/tests/test_t397_sensitive_gaps.py -q -p no:cacheprovider
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from test_t314_backslash_key import LOCAL_GUIDE, TASK  # noqa: E402
from test_t371_admin_approval import AdminApproval  # noqa: E402
from test_t382_silent_writes import BS, LocalHookTest  # noqa: E402

HEREDOC_BODY = "\nfix: tidy the module\n\nCo-Authored-By: x\nEOF\n)\""


class Ac1CommentOpensNoMessage(LocalHookTest):
    def test_ac1_a_comment_cannot_hide_a_write_behind_a_prediction(self):
        self.predict()
        self.assert_all_ask(('git commit -m x # -m"\ntee infra/main.tf:evil\n# "',
                             'git commit -m x # --message="\ntee infra/main.tf:evil\n# "',
                             'git commit # -m "\ntee infra/main.tf:evil\n# "'), "infra/main.tf")


@unittest.skipIf(os.sep == BS, "backslash is a path separator on this OS")
class Ac2BackslashFolders(LocalHookTest):
    def test_ac2_cd_into_a_backslash_folder_then_rm(self):
        self.write_file("g" + BS + "x/d/k.pem")
        self.assert_all_ask((f"cd 'g{BS}x' && rm -rf d",), ".pem")

    def test_ac2_a_quoted_redirect_character_in_a_folder_name(self):
        self.write_file("g/c" + BS + "d>e/.env")
        self.assert_all_ask((f"rm -r 'g/c{BS}d>e'",), ".env")


class Ac3CommitMessagesWithAPrediction(LocalHookTest):
    def setUp(self):
        super().setUp()
        self.predict()

    def test_ac3_heredoc_message_spellings_stay_silent(self):
        self.assert_all_silent(tuple(
            f"git add infra/main.tf && git commit {flag}\"$(cat <<'EOF'{HEREDOC_BODY}"
            for flag in ("-m ", "-am ", "-qm ", "--message=", "--message ")))

    def test_ac3_a_pipe_after_the_heredoc_is_a_recorded_limit(self):
        # Cut list: `shell_data` keeps a body when a pipe follows `)"`; relaxing that shared reader
        # would widen a silent path for every guard hook, so the call still asks (hook header).
        self.assert_all_ask((
            f"git add infra/main.tf && git commit -m \"$(cat <<'EOF'{HEREDOC_BODY}"
            " && git log --oneline | head -3",))

    def test_ac3_a_message_with_no_blank_stays_silent(self):
        self.assert_all_silent(('git add infra/main.tf && git commit -m "tidy(infra/main.tf)"',
                                "git commit -m 'infra/main.tf' infra/main.tf"))

    def test_ac3_a_heredoc_is_a_message_only_for_git_commit(self):
        # Review P1-1: `touch -am "$(cat …)" infra/main.tf` creates the file the body names.
        self.assert_all_ask(tuple(
            f"{verb} {flag}\"$(cat <<'EOF'\n.env\nEOF\n)\" infra/main.tf"
            for verb in ("touch", "tee", "cp", "git checkout", "echo git commit")
            for flag in ("-m ", "-am ", "-qm ", "--message=", "--message ")), "infra/main.tf")

    def test_ac3_the_comment_and_veto_asks_still_hold(self):
        self.assert_all_ask(("git commit -am \"$(cat <<'EOF'\nx\nEOF\n)\" ; tee infra/main.tf:evil",
                             "git commit -m \"$(touch infra/main.tf:evil)\" infra/main.tf",
                             "git commit -qm x infra/main.tf:evil"), "infra/main.tf")


@unittest.skipUnless(hasattr(os, "symlink"), "needs symlinks")
class Ac4OneTreeWalkedOnce(LocalHookTest):
    def test_ac4_a_link_to_a_big_folder_is_walked_once(self):
        tree = self.abs_path("real_nm")
        for k in range(60):
            sub = os.path.join(tree, f"p{k}")
            os.makedirs(sub)
            for n in range(200):
                open(os.path.join(sub, f"f{n}.js"), "w").close()
        self.link("nm", "real_nm")  # 60 folders + 12,000 files = 12,060 entries
        self.assert_all_silent(("rm -rf nm", "rm -rf nm/"))

    def test_ac4_a_cwd_that_is_a_link_to_the_root(self):
        tree = self.abs_path("node_modules")
        os.makedirs(tree)
        for n in range(12060):
            open(os.path.join(tree, f"f{n}"), "w").close()
        alias = os.path.join(self.outside_dir(), "alias")
        os.symlink(self.project, alias)
        self.assert_silent(self.pre("Bash", "rm -rf node_modules", cwd=alias))

    def test_ac4_a_sensitive_file_behind_the_link_still_asks(self):
        self.write_file("real_nm/deep/.env")
        self.link("nm", "real_nm")
        self.assert_all_ask(("rm -rf nm",), ".env")

    def test_ac4_a_path_the_list_marks_by_its_link_name_still_asks(self):
        # Walked once, but each file is judged by both names of the folder.
        with open(self.abs_path(".claude/sensitive-paths.txt"), "a") as f:
            f.write("conf/app.yml\nplain/linked.yml\n")
        self.write_file("plain/app.yml")
        self.write_file("elsewhere/x.yml")
        self.link("conf", "plain")
        self.link("plain/linked.yml", "elsewhere/x.yml")
        self.assert_all_ask(("rm -rf plain conf",), "conf")
        os.remove(self.abs_path("plain/app.yml"))
        self.assert_all_ask(("find conf/ -delete",), "conf")

    def test_ac4_a_link_from_outside_the_roots_still_walks_the_target(self):
        self.write_file("config/.env")
        outside = os.path.join(self.outside_dir(), "cfg")
        os.symlink(self.abs_path("config"), outside)
        self.assert_all_ask((f"find {outside}/ -delete", f"rm -rf {outside}/"), ".env")


class Ac5LineContinuationAfterAMove(LocalHookTest):
    def test_ac5_a_lone_backslash_is_no_move_source(self):
        self.write_file("config/prod.yml")
        self.write_file("a.txt")
        self.assert_all_silent(("mv a.txt config/ \\\n2>/dev/null", "mv a.txt config/ \\\n  -v"))

    def test_ac5_a_continued_move_of_the_folder_still_asks(self):
        self.write_file("config/prod.yml")
        self.assert_all_ask(("mv config \\\n gone/",), "config")


class Ac6EveryPathInTheAsk(LocalHookTest):
    def test_ac6_the_ask_names_the_vetoed_path_too(self):
        self.predict()
        reason = self.assert_ask(self.bash("echo y > .env; tee infra/main.tf:evil"), ".env")
        self.assertIn("infra/main.tf", reason)

    def test_ac6_a_very_long_command_still_asks_without_the_second_reading(self):
        self.predict()
        command = "echo y > .env; tee infra/main.tf:evil; git " + "-c a=b " * 4000 + "status"
        self.assert_ask(self.bash(command), ".env")


class Ac6EveryPathInTheAdminLog(AdminApproval):
    def test_ac6_the_admin_log_names_the_vetoed_path_too(self):
        with open(os.path.join(self.project, "tasks", f"TASK_GUIDE_{TASK}.md"), "w") as f:
            f.write(LOCAL_GUIDE)
        os.makedirs(os.path.join(self.project, "infra"), exist_ok=True)
        self.assert_approved(self.pre("Bash", "echo y > .env; tee infra/main.tf:evil"))
        lines = self.log_lines()
        self.assertEqual(len(lines), 1, lines)
        self.assertIn(".env", lines[0]["paths"])
        self.assertTrue(any(p.startswith("infra/main.tf") for p in lines[0]["paths"]), lines[0])


class Ac7DotDotInsideAWord(LocalHookTest):
    COMMANDS = ("echo z > infra/..:main.tf", "tee infra/..=x", "touch infra/.:x", "cp a infra/sub/..=y")

    def test_ac7_without_a_guide(self):
        self.assert_all_ask(self.COMMANDS, "infra/")

    def test_ac7_with_a_guide(self):
        self.predict()
        self.assert_all_ask(self.COMMANDS, "infra/")

    def test_ac7_ordinary_colon_and_equals_words_stay_silent(self):
        self.assert_all_silent(("git show HEAD:README.md", "make FOO=bar", "echo a:b > notes/x.txt",
                                "ls docs/..:x"))


if __name__ == "__main__":
    unittest.main()
