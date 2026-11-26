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


class Gaps(Project):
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

    def test_ac7_a_backslash_newline_hides_no_folder_verb(self):
        self.assert_all_ask(
            "find config -de" + BS + NL + "lete",
            "r" + BS + NL + "m -rf config",
            "rm -rf " + BS + NL + " config",
            "echo a" + BS + BS + NL + "rm -rf config")

    def test_ac8_these_stay_silent(self):
        for command in ('echo "see $x.env file"', 'grep -n ".env" .gitignore', 'echo "see .env file"',
                        'cat "$F"', "ls $D/$E", "cat log.txt", VARIABLE_PAIRS[0],
                        'curl "http://${HOST}/users/${ID}"'):
            with self.subTest(command=command):
                self.assert_silent(self.pre("Bash", command))


class NoEnvFile(Project):
    env_files = ()

    def test_ac6_quotes_end_a_variable_name(self):
        self.assert_all_ask('echo K > .e"$x"nv', "echo K > .e$x''nv", 'echo K > ."$E"env')


if __name__ == "__main__":
    unittest.main()
