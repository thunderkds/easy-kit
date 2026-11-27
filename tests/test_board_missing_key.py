"""T163 — MCP-only setup says that sync needs LINEAR_API_KEY; a pull without the key says so.

  AC1 — `init` with `mcp` prints one line naming LINEAR_API_KEY with the export hint; `api` and
        `both` print no such line.
  AC2 — `pull_moment.py wake` on a Linear board with no key prints `LINEAR_API_KEY is not set`.
  AC3 — with a key, a network failure still prints `board unreachable`.
  AC4 — the key's value is in no message.

No network: the AC3 pull goes to a proxy port where nothing listens.

Run with: cd tests && python3 -m unittest test_board_missing_key
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from test_board_init import KEY, run_init  # noqa: E402
from test_pull_moments import clean_env, make_project  # noqa: E402

MISSING = "LINEAR_API_KEY is not set — using cache (0 unsynced)"
UNREACHABLE = "board unreachable — using cache (0 unsynced)"
DEAD_PROXY = "http://127.0.0.1:9"


class InitSaysSyncNeedsTheKey(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def sync_lines(self, out):
        return [line for line in out.splitlines()
                if "sync" in line and "export LINEAR_API_KEY=" in line]

    def test_ac1_mcp_prints_one_line(self):
        for env in ({}, {"LINEAR_API_KEY": KEY}):
            with self.subTest(key_set=bool(env)):
                (self.root / ".claude" / "board.json").unlink(missing_ok=True)
                code, out, err, _ = run_init(self.root, ["2", "ENG", "Hung", "n"], env=env)
                self.assertEqual(code, 0, err)
                self.assertEqual(len(self.sync_lines(out)), 1, out)
                self.assertNotIn(KEY, out + err)

    def test_ac1_api_and_both_print_no_such_line(self):
        for connection in ("1", "3"):
            with self.subTest(connection=connection):
                (self.root / ".claude" / "board.json").unlink(missing_ok=True)
                code, out, err, _ = run_init(self.root, [connection, "1", "1", "3", "n"],
                                             env={"LINEAR_API_KEY": KEY})
                self.assertEqual(code, 0, err)
                self.assertEqual(self.sync_lines(out), [])


class PullNamesTheMissingKey(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.project = make_project(Path(folder.name))
        (self.project / ".claude" / "board.json").write_text(json.dumps(
            {"board": "linear", "connection": "mcp", "id_pattern": r"ENG-\d+", "me": "alice",
             "team": "t-1", "status_map": {}}))

    def run_script(self, name, command, **env):
        return subprocess.run(
            [sys.executable, str(self.project / "scripts" / name), command],
            capture_output=True, text=True, cwd=self.project, env=clean_env(**env), timeout=60)

    def wake(self, **env):
        return self.run_script("pull_moment.py", "wake", **env)

    def test_ac2_no_key_and_an_empty_key_say_so(self):
        for env in ({}, {"LINEAR_API_KEY": ""}):
            with self.subTest(env=env):
                done = self.wake(**env)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertIn(MISSING, done.stdout)
                self.assertNotIn("board unreachable", done.stdout + done.stderr)

    def test_ac3_and_ac4_a_network_failure_with_a_key_stays_unreachable(self):
        env = {"LINEAR_API_KEY": KEY, "https_proxy": DEAD_PROXY, "HTTPS_PROXY": DEAD_PROXY,
               "no_proxy": "", "NO_PROXY": ""}
        pull = self.run_script("board_sync.py", "pull", **env)  # the failure is the network
        self.assertIn("cannot reach Linear", pull.stderr)
        self.assertNotIn(KEY, pull.stdout + pull.stderr)
        done = self.wake(**env)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn(UNREACHABLE, done.stdout)
        self.assertNotIn(KEY, done.stdout + done.stderr)


if __name__ == "__main__":
    unittest.main()
