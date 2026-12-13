#!/usr/bin/env python3
"""T378 — the sensitive-path hook answers in time and sees more shell spellings (`tasks/TASK_GUIDE_T378.md`).

  * AC 1: no recursive walk made by adjacent variables; a too-wide absolute pattern asks.
  * AC 2: a backslash or escaped quote in a span does not hide a later word.
  * AC 3: a command substitution does not hide a later built word.
  * AC 4: a `$'…'` / `$"…"` redirect target is read.
  * AC 5: bash `${ cmd; }` is code.
  * AC 6: quotes end a variable name.
  * AC 7: a backslash-newline does not hide a folder-level verb.
  * AC 8: what stays silent.
  * AC 9: a `**` the user typed in a word with a variable still asks (review round 1).

Same harness as `test_t375_dequote_tokens.py`.

Run with:
    python3 -m pytest .claude/hooks/tests/test_t378_guard_gaps.py -q -p no:cacheprovider
"""
import glob
import importlib.util
import os
import sys
import time
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_t314_fix_round import PRE_HOOK, FixRoundTest  # noqa: E402

NL = "\n"
BS = "\\"
VARIABLE_PAIRS = ('curl "http://${HOST}${PORT}/health"', "ls /$a$b/x", 'ls "$a$b/x"')


def load_hook():
    sys.path.insert(0, os.path.dirname(PRE_HOOK))
    spec = importlib.util.spec_from_file_location("t378_hook", PRE_HOOK)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Project(FixRoundTest):
    online = False
    env_files = (".env", "config/.env", "my dir/.env")

    def setUp(self):
        super().setUp()
        for name in self.env_files + ("log.txt",):
            path = os.path.join(self.project, name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as f:
                f.write("x\n")

    def assert_all_ask(self, *commands):
        for command in commands:
            with self.subTest(command=command):
                self.assert_ask(self.pre("Bash", command))


class Walk(unittest.TestCase):
    """The walk is stubbed out, so a failure here cannot walk the machine."""

    def requested(self, command):
        hook, seen = load_hook(), []

        def record(pattern, **kwargs):
            seen.append(pattern)
            return iter(())

        with mock.patch.object(glob, "iglob", record):
            try:
                hook.command_tokens(command, "/nonexistent-t378")
            except ValueError:
                seen.append("ValueError")
        return seen

    def test_ac1_adjacent_variables_make_no_recursive_glob(self):
        for command in VARIABLE_PAIRS:
            with self.subTest(command=command):
                self.assertEqual([p for p in self.requested(command) if "**" in p], [])

    def test_ac1_a_wide_absolute_pattern_is_not_walked(self):
        seen = self.requested("ls /$a/$b/x")
        self.assertIn("ValueError", seen)
        self.assertEqual([p for p in seen if p != "ValueError" and p.count("*") > 1], [])

    def test_ac1_removing_a_variable_walks_nothing_recursive_under_the_root(self):
        for command in ("ls /var/log/*$D*", "ls /home/*$x*/y"):
            with self.subTest(command=command):
                seen = self.requested(command)
                self.assertIn("ValueError", seen)
                # `glob` recurses only for a folder that is exactly `**`
                self.assertEqual([p for p in seen if "**" in p.split("/") and not p.startswith("/nonexistent-t378")], [])

    def test_a_quoted_glob_in_code_is_not_walked(self):
        seen = self.requested("python3 -c \"print('pattern: /**/*.md')\"")
        self.assertEqual([p for p in seen if "**" in p], [])

    def test_ac1_a_removed_variable_moves_no_typed_walk_under_the_root(self):
        for command in ("cat $ROOT/**/package.json", "cat $A$B/**/x.json", "ls DIR=$ROOT/**/y"):
            with self.subTest(command=command):
                seen = self.requested(command)
                self.assertIn("ValueError", seen)
                self.assertEqual([p for p in seen if "**" in p and not p.startswith("/nonexistent-t378")], [])

    def test_ac1_dot_folders_do_not_split_a_wide_pattern(self):
        for command in ("ls /$a/./$b/./$c/x", "ls /$a/../$b/../$c/x"):
            with self.subTest(command=command):
                self.assertIn("ValueError", self.requested(command))

    def test_ac1_a_long_word_is_judged_quickly(self):
        for command in ("ls /" + "a*" * 20000 + "$v", "ls " + "*" * 40000 + "$v",
                        'cat "$x"' + "://*" * 12000):  # R4-P3-2
            with self.subTest(command=command[:12]):
                start = time.monotonic()
                self.requested(command)
                self.assertLess(time.monotonic() - start, 2)

    def test_ac8_a_url_is_not_a_path_to_walk(self):
        for command in ('git clone "https://github.com/$ORG/$REPO.git"', 'curl "http://$HOST/$page/x"'):
            with self.subTest(command=command):
                seen = self.requested(command)
                self.assertNotIn("ValueError", seen)
                self.assertEqual([p for p in seen if p.startswith("/")], [])
        self.assertIn("ValueError", self.requested("cat file:///$a/$b/x"))


class VerifyFindings(unittest.TestCase):
    """Fix round 1 (auto verify FAIL on `99a54a03`): two shapes still walked the machine."""

    QUOTED_VARIABLE = ('cat "$ROOT"/**/package.json', 'cat ${ROOT}"/**/package.json"',
                       'ls "$D"/**/*.py', 'cat .env; cat "$ROOT"/**/package.json', 'ls "$D"/**',
                       'cat "$D"/**/_', 'cat "cert$x"/**/zz', 'cat "$HOME/My Dir"/**/x')
    BRACE_CODE = ('echo "${ ls /**/zz; }"', 'echo "${| ls /**/zz; }"', 'printf "${| ls /**/zz; }"',
                  'grep "${ ls /**/zz; }" log.txt', 'rm -rf config; echo "${ ls /**/zz; }"',
                  'echo "${ ls /**/zz; }"; cat .env', 'echo "${ ls /*/*/zz; }"',
                  'cat "${ ls /**/zz; }"')

    def outside(self, command):
        seen = Walk.requested(self, command)
        return seen, [p for p in seen if p.startswith("/") and "**" in p
                      and not p.startswith("/nonexistent-t378")]

    def test_a_quoted_variable_before_a_typed_walk_asks_unwalked(self):
        for command in self.QUOTED_VARIABLE:
            with self.subTest(command=command):
                seen, walked = self.outside(command)
                self.assertEqual(walked, [])
                self.assertIn("ValueError", seen)

    def test_a_walk_in_quoted_brace_code_asks_unwalked(self):
        for command in self.BRACE_CODE:
            with self.subTest(command=command):
                seen, walked = self.outside(command)
                self.assertEqual(walked, [])
                self.assertIn("ValueError", seen)


    def test_a_quoted_glob_that_nothing_expands_is_not_refused(self):
        for command in ('echo "see $x /**/ here"', 'grep -n "/**/x" notes.txt', "sed 's#/**/##' f"):
            with self.subTest(command=command):
                self.assertNotIn("ValueError", Walk.requested(self, command))


class EverySearch(unittest.TestCase):
    """Fix round 2 (review round 4 FAIL at `30bd5af6`; the owner: "one check at every disk search"):
    no reading of a command may search outside the current folder with a `**`. The check sits where
    the disk is searched, so the command and the reading that made the pattern do not matter."""

    DATA_COMMANDS = ('grep -rn TODO "$PWD"/**/*.ts', "printf '%s\\n' \"$DIR\"/**/*.js", 'echo "$D"/**/*.py',
                     'python3 -c "import sys" "$D"/**/x', 'grep k $ROOT"/x"/**/y', 'rg foo "$D"/**',
                     'echo "$D"/**', 'cat .env; echo "$D"/**/zz')  # R4-P1-1
    SECOND_READING = ('cat "a /"**/zz', 'ls "x y /"**/zz', 'cat .env; cat "notes: /"**/zz',
                      'rm -rf config; ls "x y /"**/zz')  # R4-P2-1
    OTHER_VARIABLES = ('cat "$#"/**/zz', 'cat "$-"/**/zz', 'cat "$$"/**/zz',
                       'cat "it\'s $ROOT\'s"/**/package.json', "cat '$x'/**/zz")  # R4-P3-1
    TYPED = ("ls /usr/**/x.h", "cat ../../**/x", "cat ./../**/x", "ls /**", "cat /nonexistent-t378/../**/x",
             "cat */../../**/x", "cat */../../../../**/x", "cat src/**/../../../**/x")  # R5-P2-1: `..` after a glob

    def test_no_reading_searches_outside_the_current_folder(self):
        for command in self.DATA_COMMANDS + self.SECOND_READING + self.OTHER_VARIABLES + self.TYPED:
            with self.subTest(command=command):
                seen = Walk.requested(self, command)
                walked = [p for p in seen if p != "ValueError" and "**" in p.split("/")
                          and not os.path.normpath(p.split("*")[0] + "x").startswith("/nonexistent-t378/")]
                self.assertEqual(walked, [])
                self.assertIn("ValueError", seen)

    def test_a_search_inside_the_current_folder_is_still_made(self):
        for command in ("cat certs/**", "cat /nonexistent-t378/certs/**/x", "ls ./a/../b/**"):
            with self.subTest(command=command):
                seen = Walk.requested(self, command)
                self.assertNotIn("ValueError", seen)
                self.assertTrue([p for p in seen if "**" in p.split("/")])

    def test_at_the_filesystem_root_a_relative_walk_asks(self):
        hook = load_hook()
        with mock.patch.object(glob, "iglob", lambda pattern, **kwargs: iter(())):
            with self.assertRaises(ValueError):
                hook.command_tokens("cat **/x", "/")

    def test_the_hook_searches_the_disk_in_one_place_only(self):
        with open(PRE_HOOK) as f:
            code = [line.split("#")[0] for line in f]
        self.assertEqual(sum("iglob(" in line for line in code), 1)


class EverySearchAsks(Project):
    def test_the_round_4_commands_ask(self):
        self.assert_all_ask(*(EverySearch.DATA_COMMANDS + EverySearch.SECOND_READING + EverySearch.TYPED[:1]))

    def test_they_answer_quickly(self):
        start = time.monotonic()
        self.pre("Bash", 'grep -rn TODO "$PWD"/**/*.ts')
        self.assertLess(time.monotonic() - start, 10)


class Gaps(Project):
    def test_the_real_hook_answers_the_verify_commands_in_time(self):
        for command in VerifyFindings.QUOTED_VARIABLE + VerifyFindings.BRACE_CODE:
            with self.subTest(command=command):
                started = time.monotonic()
                self.assert_ask(self.pre("Bash", command))
                self.assertLess(time.monotonic() - started, 10)

    def test_ac1_the_hook_answers_in_time(self):
        # Runs after the stubbed tests pass: on a fixed hook nothing here walks the machine.
        hook = load_hook()
        if any("**" in p for p in Walk().requested(VARIABLE_PAIRS[0])):
            self.fail("recursive glob still requested; not running it for real")
        del hook
        start = time.monotonic()
        self.assert_silent(self.pre("Bash", VARIABLE_PAIRS[0]))
        self.assertLess(time.monotonic() - start, 10)
        self.assert_ask(self.pre("Bash", "ls /$a/$b/x"))

    def test_ac2_backslashes_and_escaped_quotes_hide_nothing(self):
        self.assert_all_ask(
            "printf 'x" + BS + "n';echo \"A B\">.e\"n\"v",
            'echo "line one' + BS + 'nline two">.e"n"v',
            "grep 'S" + BS + "w' f; cat \"my dir\"/.e\"n\"v",
            'echo "say ' + BS + '"hi' + BS + '" now">.e"n"v',
            'cat "a ' + BS + '" b" "my dir"/.e"n"v',
            'cat "my dir"/.e"n"v')

    def test_ac3_a_substitution_hides_no_later_built_word(self):
        self.assert_all_ask("echo \"$(date +%F)\" 'a b';cat<.env$x;f='1'")

    def test_ac4_an_ansi_or_locale_quoted_redirect_target_is_read(self):
        self.assert_all_ask("echo x > $'.env'", 'echo x >> $".env"')

    def test_ac5_a_brace_substitution_is_code(self):
        self.assert_all_ask("echo \"${ cat .e''nv; }\"", "echo \"${| cat .e''nv; }\"")

    def test_ac5_a_plain_brace_substitution_in_quotes_is_code(self):
        self.assert_all_ask(
            'echo "${ cat .env; }"', 'echo "${| cat .env; }"', 'echo "x ${ cat .env; } y"',
            'printf "%s" "${ cat .env; }"', 'echo "${ cat config/.env; }"',
            "echo \"'${ cat .env; }'\"")

    def test_ac7_a_backslash_newline_hides_no_folder_verb(self):
        self.assert_all_ask(
            "find config -de" + BS + NL + "lete",
            "r" + BS + NL + "m -rf config",
            "rm -rf " + BS + NL + " config",
            "echo a" + BS + BS + NL + "rm -rf config")

    def test_a_brace_part_is_still_read_as_a_built_part(self):
        self.assert_all_ask('echo K > ".claude/sensitive-paths${|:;}.txt"', 'cat ".e${|:;}nv"')

    def test_ac8_these_stay_silent(self):
        for command in ('echo "see $x.env file"', 'grep -n ".env" .gitignore', 'echo "see .env file"',
                        'cat "$F"', "ls $D/$E", "cat log.txt", VARIABLE_PAIRS[0],
                        'curl "http://${HOST}/users/${ID}"', 'sed "s/$OLD/ .* /" log.txt',
                        "sed 's/ .* \"x\"//' log.txt", "echo '${ cat .env; }'",
                        'git clone "https://github.com/$ORG/$REPO.git"'):
            with self.subTest(command=command):
                self.assert_silent(self.pre("Bash", command))


class TypedWalk(Project):
    """Relative patterns only, so the real walk stays inside the temp project."""

    env_files = ()

    def setUp(self):
        super().setUp()
        for name in ("certs/a/b/server.pem", "deploy/x/prod.yml"):
            path = os.path.join(self.project, name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as f:
                f.write("x\n")

    def test_ac9_a_typed_double_star_beside_a_variable_still_asks(self):
        self.assert_all_ask(
            "cat ${D}rts/**", "cat cert${x}/**", "tar czf o.tgz ${D}erts/**/*", "cat dep${x}/**",
            "zip -r o.zip c${x}/**/*.p*", "cat certs/**$x", 'cat "cert$x"/**')

    def test_ac9_a_typed_star_beside_one_variable_still_asks(self):
        self.assert_all_ask(
            "rm -rf certs/*$x", "rm -rf certs/$x*", "rm -rf certs/*$x*", "grep -r KEY deploy/*${env}")


class FolderChanges(Project):
    def test_a_continued_line_applies_each_cd_once(self):
        self.assert_silent(self.pre("Bash", "cd a && cd b && cd c && cd d && ls " + BS + NL + " -l"))


class NoEnvFile(Project):
    env_files = ()

    def test_ac6_quotes_end_a_variable_name(self):
        self.assert_all_ask('echo K > .e"$x"nv', "echo K > .e$x''nv", 'echo K > ."$E"env')


if __name__ == "__main__":
    unittest.main()
