#!/usr/bin/env python3
"""T319: in local board mode, a path with a literal backslash is never a predicted path.

On Linux and macOS `\\` is a file-name character, so `infra\\main.tf` and
`infra/evil\\..\\main.tf` name new files, not the predicted `infra/main.tf`.
"""
import os
import shlex
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from test_t314_backslash_key import (  # noqa: E402
    BS, INFRA, INFRA_BS_REL, INFRA_EVIL_REL, LOCAL_GUIDE, BackslashKeyTest, TASK,
)

# Literal file `a\..\..\notes.txt` inside `infra/`; its `\` to `/` reading is `notes.txt`.
ESCAPING_REL = "infra/a" + BS + ".." + BS + ".." + BS + "notes.txt"
# A `..` removes the folder that holds the `\`, so the literal reading is the predicted
# file. The call still names a `\` folder, which may be a link elsewhere (Stage 4 P1).
REMOVED_RELS = ("infra/x" + BS + "y/../main.tf",
                "secrets/x" + BS + "y/../../infra/main.tf")


@unittest.skipIf(os.sep == BS, "backslash is a path separator on this OS")
class PredictedBackslash(BackslashKeyTest):
    online = False

    def predict(self):
        with open(os.path.join(self.project, "tasks", f"TASK_GUIDE_{TASK}.md"), "w") as f:
            f.write(LOCAL_GUIDE)

    def test_ac6_a_protected_reading_wins_over_an_ordinary_one(self):
        # Literal: one file in `.claude/state/`. `\` as `/`: `infra/main.tf`. The ask must
        # carry the protected pattern, which `[admin]` and approvals treat more strictly.
        both = ".claude/state/x" + (BS + "..") * 3 + BS + "infra" + BS + "main.tf"
        self.assert_ask(self.pre("Write", both), "pattern `.claude/state/**`")

    def test_ac6_a_guard_control_reading_wins_over_a_protected_one(self):
        # Literal: one file in `.claude/state/`. `\` as `/`: the sensitive list itself.
        both = ".claude/state/x" + (BS + "..") * 3 + BS + "sensitive-paths.txt"
        self.assert_ask(self.pre("Write", both), "pattern `sensitive-paths.txt`")

    def test_ac4_a_backslash_folder_removed_by_dotdot_asks(self):
        self.predict()
        for rel in REMOVED_RELS:
            for path in (rel, self.abs_path(rel)):
                for tool, target in (("Write", path), ("Edit", path),
                                     ("Bash", f'echo z > "{path}"')):
                    with self.subTest(tool=tool, path=path):
                        self.assert_ask(self.pre(tool, target))

    def test_ac1_backslash_forms_of_a_predicted_file_ask(self):
        self.predict()
        for rel in (INFRA_BS_REL, INFRA_EVIL_REL):
            for tool in ("Write", "Edit"):
                for path in (rel, self.abs_path(rel)):
                    with self.subTest(tool=tool, path=path):
                        self.assert_ask(self.pre(tool, path))

    def test_ac2_a_bash_write_of_the_quoted_literal_path_asks(self):
        self.predict()
        for rel in (INFRA_BS_REL, INFRA_EVIL_REL):
            with self.subTest(path=rel):
                self.assert_ask(self.pre("Bash", "echo z > " + shlex.quote(rel)))

    def test_ac3_a_literal_file_in_a_sensitive_folder_asks(self):
        for path in (ESCAPING_REL, self.abs_path(ESCAPING_REL)):
            with self.subTest(path=path):
                self.assert_ask(self.pre("Write", path))
        self.assert_ask(self.pre("Bash", "echo z > " + shlex.quote(ESCAPING_REL)))

    def test_ac5_the_predicted_file_itself_stays_silent(self):
        self.predict()
        for tool in ("Write", "Edit"):
            for path in (INFRA, self.abs_path(INFRA), "./" + INFRA):
                with self.subTest(tool=tool, path=path):
                    self.assert_silent(self.pre(tool, path))


if __name__ == "__main__":
    unittest.main()
