#!/usr/bin/env python3
"""T387 — the shipped list asks only for `.env`, secrets, keys and production configs.

Every case runs the hook against the shipped `.claude/sensitive-paths.txt`, in the temp project
of the T146 fixture. The fixture is borrowed, not subclassed: the T146 cases need a broader list.

Run with: python3 -m pytest .claude/hooks/tests/test_t387_prompt_list.py -q
"""
import os
import shutil
import unittest

import test_pre_tool_sensitive_path as base

ASKS = (
    ".env", "app/.env",
    "config/secrets/db.txt", "certs/server.pem", "a/b/id.key",
    "deploy/prod.yaml", "prod-eu.tf", "infra/prod.tf", "config/production.json",
    "config/app.production.json", "src/application-prod.yml", "helm/values_prod.yaml",
    ".env.prod", ".env.production", ".env.production.local", "deploy/prod.env",
    "production.env",
    "terraform/prod.tfvars", "infra/prod.tfvars", "terraform/envs/production.tfvars",
    "terraform/app.prod.tfvars", "infra/app-prod.tf", "config/app.prod.toml",
    "config/application_production.properties",
)
SILENT = (
    ".env.local", ".env.development", ".env.test", ".env.example", "app/.env.staging",
    "infra/main.tf", "terraform/vpc.tf", "terraform/dev.tfvars", "config/dev.json",
    "config/app.development.json",
    "docs/prod-notes.md",
)


class PromptListTest(unittest.TestCase):
    tearDown = base.SensitivePathHookTest.tearDown
    write = base.SensitivePathHookTest.write
    edit = base.SensitivePathHookTest.edit
    bash = base.SensitivePathHookTest.bash
    assert_ask = base.SensitivePathHookTest.assert_ask
    assert_silent = base.SensitivePathHookTest.assert_silent

    def setUp(self):
        base.SensitivePathHookTest.setUp(self)
        shutil.copy(base.SHIPPED_PATTERNS,
                    os.path.join(self.project, ".claude", "sensitive-paths.txt"))

    def test_listed_files_ask_for_write_edit_and_bash(self):
        for path in ASKS:
            with self.subTest(path=path):
                self.assert_ask(self.write(path), path)
                self.assert_ask(self.edit(path), path)
                self.assert_ask(self.bash(f"echo x > {path}"), path)

    def test_other_files_are_silent_for_write_edit_and_bash(self):
        for path in SILENT:
            with self.subTest(path=path):
                self.assert_silent(self.write(path))
                self.assert_silent(self.edit(path))
                self.assert_silent(self.bash(f"echo x > {path}"))

    def test_control_files_still_ask(self):
        for path in (".claude/sensitive-paths.txt", ".claude/state/sensitive-approvals.json"):
            with self.subTest(path=path):
                self.assert_ask(self.write(path), path)

    def test_symlink_to_env_still_asks(self):
        open(os.path.join(self.project, ".env"), "w").close()
        os.symlink(".env", os.path.join(self.project, "settings"))
        self.assert_ask(self.edit("settings"), "pattern `.env`")


if __name__ == "__main__":
    unittest.main()
