#!/usr/bin/env python3
"""T382: five shapes of a sensitive-path write that the hook passed in silence.

Run with:
    python3 -m pytest .claude/hooks/tests/test_t382_silent_writes.py -q -p no:cacheprovider
"""
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from test_t314_backslash_key import BS, INFRA, LOCAL_GUIDE, BackslashKeyTest, TASK  # noqa: E402

LIST_REL = ".claude/sensitive-paths.txt"


class LocalHookTest(BackslashKeyTest):
    online = False

    def predict(self):
        with open(os.path.join(self.project, "tasks", f"TASK_GUIDE_{TASK}.md"), "w") as f:
            f.write(LOCAL_GUIDE)

    def link(self, name, target):
        """A link at `name` (project-relative) to the project folder or file `target`."""
        path = self.abs_path(name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        os.symlink(self.abs_path(target), path)

    def make_dir(self, relpath):
        os.makedirs(self.abs_path(relpath), exist_ok=True)

    def bash(self, command):
        return self.pre("Bash", command)

    def assert_all_ask(self, commands, *needles):
        for command in commands:
            with self.subTest(command=command):
                self.assert_ask(self.bash(command), *needles)

    def assert_all_silent(self, commands):
        for command in commands:
            with self.subTest(command=command):
                self.assert_silent(self.bash(command))


class AnsiAndLocaleRedirectTargets(LocalHookTest):
    COMMANDS = ("echo z > $'.env'", 'echo z >> $".env"', "printf z >| $'.env'",
                "echo z &> $'.env'", 'printf z 2> $".env"', "echo z >$'.env'")

    def test_ac1_without_a_guide(self):
        self.assert_all_ask(self.COMMANDS, ".env")

    def test_ac1_with_a_guide_that_predicts_another_file(self):
        self.predict()
        self.assert_all_ask(self.COMMANDS, ".env")
        self.assert_all_ask(("echo z > $'infra/other.tf'", 'printf z >> $"infra/other.tf"'),
                            "infra/other.tf")


@unittest.skipUnless(hasattr(os, "symlink"), "needs symlinks")
class DotDotThroughALink(LocalHookTest):
    def setUp(self):
        super().setUp()
        self.make_dir("infra/sub")
        self.link("shortcut", "infra/sub")  # `shortcut/..` is `infra` to the OS, `.` to normpath

    def test_ac2_edit_and_write_ask(self):
        for tool in ("Write", "Edit"):
            for path in ("shortcut/../main.tf", self.abs_path("shortcut/../main.tf")):
                with self.subTest(tool=tool, path=path):
                    self.assert_ask(self.pre(tool, path), "infra/main.tf")

    def test_ac2_bash_writes_ask(self):
        self.assert_all_ask(("echo z > shortcut/../main.tf", "cp a shortcut/../new.txt",
                             "tee shortcut/../main.tf", "echo z > 'shortcut/../main.tf'"))

    def test_ac2_tree_deletes_and_moves_ask(self):
        self.make_dir("infra/mod")
        self.write_file("infra/mod/a.tf")
        self.assert_all_ask(("rm -rf shortcut/../mod", "mv shortcut/../mod gone",
                             "find shortcut/../mod -delete"))

    def test_ac3_no_predicted_exemption_through_a_link(self):
        self.predict()
        self.make_dir("other/deep")
        self.link("detour", "other/deep")  # `detour/../infra/main.tf` is `other/infra/main.tf`
        for tool in ("Write", "Edit"):
            with self.subTest(tool=tool):
                self.assert_ask(self.pre(tool, "detour/../infra/main.tf"))
        self.assert_all_ask(("echo z > detour/../infra/main.tf",))

    def test_ac3_the_predicted_file_through_a_plain_dotdot_stays_silent(self):
        self.predict()
        self.make_dir("docs")
        self.assert_silent(self.pre("Write", "docs/../infra/main.tf"))
        self.assert_all_silent(("echo z > docs/../infra/main.tf",))

    def test_ac8_an_ordinary_path_through_a_link_stays_silent(self):
        self.make_dir("docs/deep")
        self.link("manual", "docs/deep")
        self.assert_silent(self.pre("Write", "manual/../plain.md"))
        self.assert_all_silent(("echo z > manual/../plain.md", "rm -rf manual/../deep"))


class WordsBesideThePredictedFile(LocalHookTest):
    def setUp(self):
        super().setUp()
        self.predict()

    def test_ac4_a_quoted_paren_asks(self):
        self.assert_all_ask(("echo z > inf'ra/(main)'.tf", "cp a inf'ra/(main)'.tf",
                             'cp a "infra/(main).tf"', "tee infra/'main.tf(old)'"))

    def test_ac4_a_word_split_at_colon_or_equals_asks(self):
        self.assert_all_ask(("echo z > infra/main.tf:evil", "cp a infra/main.tf=evil",
                             "echo z > 'infra/main.tf:evil'", 'tee "infra/main.tf=evil"',
                             "cp a infra/main.tf:evil && true", "echo z>infra/main.tf:evil",
                             "tee 'infra/main.tf evil'", "cp a 'infra/main.tf x'"))

    def test_ac5_the_predicted_file_stays_silent(self):
        self.assert_all_silent((
            "echo z > infra/main.tf", 'echo z > "infra/main.tf"', "cp a 'infra/main.tf'",
            "echo z>infra/main.tf", "tee infra/main.tf < notes.md",
            "fmt --out=infra/main.tf", "sed -i 's/a/b/' infra/main.tf",
            "(cat infra/main.tf) && true", "cat infra/main.tf; echo done",
            'git commit -m "infra/main.tf: tidy"', 'echo "see infra/main.tf: ok" > notes.md',
            "cat <<'EOF' > notes.md\ninfra/main.tf:evil\nEOF",
        ))

    def test_ac4_without_a_prediction_nothing_new_asks(self):
        os.remove(os.path.join(self.project, "tasks", f"TASK_GUIDE_{TASK}.md"))
        self.assert_all_silent(('git commit -m "tidy: docs"', "cp a notes.md:old"))


@unittest.skipIf(os.sep == BS, "backslash is a path separator on this OS")
class FolderWalkReadsABackslash(LocalHookTest):
    def test_ac6_a_folder_named_with_a_backslash(self):
        self.write_file("g/c" + BS + "d/x.pem")
        self.assert_all_ask((f"rm -r 'g/c{BS}d'", f'mv "g/c{BS}d" gone',
                             f"find 'g/c{BS}d' -delete"))

    def test_ac6_a_file_met_by_the_walk(self):
        # `cfg/prod\x.yml` matches `**/prod*.yml` only when `\` is read as part of the name.
        self.write_file("cfg/prod" + BS + "x.yml")
        self.assert_all_ask(("rm -rf cfg", "mv cfg gone"), "prod")

    def test_ac6_a_literal_hit_does_not_stop_the_walk_before_the_list(self):
        self.write_file("cfg/prod" + BS + "x.yml")
        self.write_file("cfg/sub/server.pem")
        self.assert_all_ask(("rm -rf cfg",), "*.pem")


ODD_NAMES = ("infra/main+x.tf", "infra/a@b.tf", "infra/a,b.tf", "infra/a%b.tf", "infra/über.tf",
             "infra/a~b.tf", "infra/a^b!.tf")


class ReviewRound1(LocalHookTest):
    def test_ac5_a_predicted_name_with_any_character_stays_silent(self):
        rows = "".join(f"| `{name}` | edit |\n" for name in ODD_NAMES)
        guide = LOCAL_GUIDE.replace(f"| `{INFRA}` | edit |\n", rows)
        with open(os.path.join(self.project, "tasks", f"TASK_GUIDE_{TASK}.md"), "w") as f:
            f.write(guide)
        for name in ODD_NAMES:
            self.write_file(name)
            self.assert_all_silent((f"echo z > {name}", f"cat {name}"))

    def test_ac5_commit_messages_stay_silent(self):
        self.predict()
        self.assert_all_silent((
            'git commit -m"infra/main.tf: tidy"', 'git commit --message="infra/main.tf: tidy"',
            'git commit -m "it\'s done: infra/main.tf ok"', 'git -C . commit -m "infra/main.tf: tidy"',
            'git -c user.name=x commit -am "infra/main.tf: tidy"',
            "git add infra/main.tf && git commit -m \"$(cat <<'EOF'\ninfra/main.tf: tidy\nEOF\n)\"",
        ))

    def test_ac4_a_substitution_elsewhere_still_gets_no_exemption(self):
        self.predict()
        self.assert_all_ask(("tee \"$(echo x)\" infra/main.tf:evil", "echo z > $(echo x)infra/main.tf",
                             "git commit -m x && tee infra/main.tf:evil"))

    @unittest.skipIf(os.sep == BS, "backslash is a path separator on this OS")
    def test_ac6_a_redirect_glued_to_a_backslash_folder(self):
        self.write_file("g/c" + BS + "d/x.pem")
        self.assert_all_ask((f"rm -r 'g/c{BS}d'>/dev/null", f"rm -rf 'g/c{BS}d'>log 2>&1",
                             f"mv 'g/c{BS}d'>/dev/null gone"))

    @unittest.skipIf(os.sep == BS, "backslash is a path separator on this OS")
    def test_ac8_a_move_into_a_sensitive_folder_stays_silent(self):
        self.write_file("config/x.pem")
        self.assert_all_silent((f"mv a{BS} b.txt config 2>/dev/null",))

    @unittest.skipIf(os.sep == BS, "backslash is a path separator on this OS")
    def test_ac8_backslash_cd_segments_do_not_multiply_the_folders(self):
        self.assert_all_silent(("; ".join(f"cd a{BS} {n}" for n in range(8)) + "; echo done",))


@unittest.skipUnless(hasattr(os, "symlink"), "needs symlinks")
class VerdictDoesNotDependOnSetOrder(LocalHookTest):
    def test_ac7_a_link_to_the_list_gets_the_list_verdict_under_every_seed(self):
        self.make_dir("infra")
        self.link("infra/alias", LIST_REL)
        for seed in range(12):
            with self.subTest(seed=seed), mock.patch.dict(os.environ, {"PYTHONHASHSEED": str(seed)}):
                self.assert_ask(self.pre("Write", "infra/alias"), "pattern `sensitive-paths.txt`")


if __name__ == "__main__":
    unittest.main()
