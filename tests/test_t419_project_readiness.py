"""T419: project readiness at kit install and update (`scripts/project_readiness.py`).

  1  it sorts what the project is (Rust egui, Tauri, Rust webview, Rust CLI, web app, Node, Python, Go)
  2  it writes down how a session builds, runs, tests (UI too), checks quality and packages it
  3  a need it cannot find is listed as missing, with a ticket line to open in that repo
  4  the Stage 1 checklist and the kit-update rule name it

Run with: python3 -m pytest -q tests/test_t419_project_readiness.py
"""
import json
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts" / "project_readiness.py"
NEEDS = ("build", "run", "test", "ui-test", "quality", "package")


def readiness(root):
    done = subprocess.run([sys.executable, str(SCRIPT), "--json", str(root)], capture_output=True,
                          text=True)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def make(tmp_path, files):
    for rel, text in files.items():
        path = tmp_path / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return tmp_path


EGUI = {"Cargo.toml": '[package]\nname = "app"\n\n[dependencies]\neframe = "0.29"\n\n'
                      '[dev-dependencies]\negui_kittest = "0.29"\n\n[package.metadata.deb]\n'}
TAURI = {"package.json": json.dumps({"scripts": {"tauri": "tauri"},
                                     "devDependencies": {"@tauri-apps/cli": "2"}}),
         "src-tauri/Cargo.toml": '[package]\nname = "t"\n[dependencies]\ntauri = "2"\n'}
WEBVIEW = {"Cargo.toml": '[package]\nname = "w"\n[dependencies]\nwry = "0.45"\n'}
RUST_CLI = {"Cargo.toml": '[package]\nname = "c"\n[dependencies]\nclap = "4"\n', "src/main.rs": ""}
WEB = {"package.json": json.dumps({"scripts": {"build": "vite build", "dev": "vite", "test": "vitest",
                                               "lint": "eslint ."},
                                   "dependencies": {"react": "18"},
                                   "devDependencies": {"@playwright/test": "1"}})}
NODE = {"package.json": json.dumps({"scripts": {"test": "node --test"}})}
PYTHON = {"pyproject.toml": '[project]\nname = "p"\n[build-system]\nrequires = ["hatchling"]\n'
                            '[tool.ruff]\n', "tests/test_x.py": ""}
GO = {"go.mod": "module x\n", "main.go": "package main\n"}


@pytest.mark.parametrize("files,kind", [
    (EGUI, "rust-egui"), (TAURI, "tauri"), (WEBVIEW, "rust-webview"), (RUST_CLI, "rust-cli"),
    (WEB, "web-app"), (NODE, "node"), (PYTHON, "python"), (GO, "go"), ({}, "unknown")])
def test_1_sorts_the_project(tmp_path, files, kind):
    assert readiness(make(tmp_path, files))["kind"] == kind


@pytest.mark.parametrize("files", [EGUI, TAURI, WEBVIEW, RUST_CLI, WEB, NODE, PYTHON, GO, {}])
def test_2_every_need_has_a_row(tmp_path, files):
    rows = readiness(make(tmp_path, files))["needs"]
    assert [r["need"] for r in rows] == list(NEEDS)
    for r in rows:
        assert (r["command"] is None) == (r["status"] == "missing")


def test_2_egui_app_is_fully_ready(tmp_path):
    rows = {r["need"]: r for r in readiness(make(tmp_path, EGUI))["needs"]}
    assert rows["ui-test"]["command"] == "cargo test (egui_kittest)"
    assert rows["package"]["command"] == "cargo deb"
    assert rows["quality"]["command"] == "cargo fmt --check && cargo clippy -- -D warnings"
    assert all(r["status"] == "found" for r in rows.values())


def test_2_web_app_reads_its_scripts(tmp_path):
    rows = {r["need"]: r for r in readiness(make(tmp_path, WEB))["needs"]}
    assert rows["build"]["command"] == "npm run build"
    assert rows["run"]["command"] == "npm run dev"
    assert rows["test"]["command"] == "npm test"
    assert rows["quality"]["command"] == "npm run lint"
    assert rows["ui-test"]["command"] == "npx playwright test"


def test_3_missing_needs_get_a_ticket_line(tmp_path):
    report = readiness(make(tmp_path, WEBVIEW))
    missing = {r["need"] for r in report["needs"] if r["status"] == "missing"}
    assert {"ui-test", "package"} <= missing
    assert len(report["tickets"]) == len(missing)
    assert any("ui-test" in t and "rust-webview" in t for t in report["tickets"])


def test_3_write_makes_the_readiness_file(tmp_path):
    root = make(tmp_path, RUST_CLI)
    done = subprocess.run([sys.executable, str(SCRIPT), "--write", str(root)], capture_output=True,
                          text=True)
    assert done.returncode == 0, done.stderr
    text = (root / "docs" / "READINESS.md").read_text()
    assert "rust-cli" in text and "| build | `cargo build` | found |" in text
    assert "## Tickets to open" in text


def test_4_stage1_checklist_and_kit_update_rule_name_it():
    stages = (REPO / "docs" / "claude-md" / "pipeline-stages.md").read_text()
    assert "scripts/project_readiness.py --write" in stages
    assert "kit update" in stages.lower() and "normal ticket" in stages


# ── review round 1 ───────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("cargo", [
    '[package]\nname = "a"\n[dependencies]\neframe.workspace = true\n',
    '[package]\nname = "a"\n[dependencies.eframe]\nversion = "0.29"\n',
    '[package]\nname = "a"\n[dependencies]\negui = { version = "0.29" }\n'])
def test_r1_p1_egui_in_any_cargo_spelling_is_rust_egui(tmp_path, cargo):
    report = readiness(make(tmp_path, {"Cargo.toml": cargo, "src/main.rs": ""}))
    assert report["kind"] == "rust-egui"
    assert any("ui-test" in t for t in report["tickets"])


def test_r1_p2_rust_only_tauri_workspace(tmp_path):
    files = {"Cargo.toml": '[workspace]\nmembers = ["src-tauri"]\n',
             "src-tauri/Cargo.toml": '[package]\nname = "t"\n[dependencies]\ntauri = "2"\n'}
    assert readiness(make(tmp_path, files))["kind"] == "tauri"


def test_r1_p2_pytest_section_counts_as_tests(tmp_path):
    files = {"pyproject.toml": '[project]\nname = "p"\n[tool.pytest.ini_options]\n'}
    rows = {r["need"]: r for r in readiness(make(tmp_path, files))["needs"]}
    assert rows["test"]["command"] == "python3 -m pytest"


def test_r1_p3_a_package_json_list_does_not_crash(tmp_path):
    assert readiness(make(tmp_path, {"package.json": "[]"}))["kind"] == "node"
