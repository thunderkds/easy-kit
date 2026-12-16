#!/usr/bin/env python3
"""Project readiness at kit install and update (T419).

    python3 scripts/project_readiness.py [--json | --write] [ROOT]

Sorts what the project at ROOT is (rust-egui, tauri, rust-webview, rust-cli, rust-lib, web-app,
node, python, go, unknown) and says how a session builds it, runs the real app, tests it (the UI too,
with no person at the screen), checks quality and packages it. A need it cannot find is `missing`,
with one ticket line to open in that repo. `--write` writes `docs/READINESS.md` in ROOT.
It reads files only: it runs no build and no test.
"""
import argparse
import json
import os
import re
import sys

NEEDS = ("build", "run", "test", "ui-test", "quality", "package")


def read(root, rel):
    try:
        with open(os.path.join(root, rel), encoding="utf-8") as f:
            return f.read()
    except OSError:
        return ""


def has(text, *names):
    """A dependency named in any Cargo or JSON spelling: `n = ..`, `n.workspace = ..`,
    `[dependencies.n]`, `"n": ..`."""
    return any(re.search(rf'^\s*"?{re.escape(n)}"?\s*[=:.]|^\[[\w.-]*dependencies\.{re.escape(n)}\]',
                         text, re.M) for n in names)


def rust(root, cargo):
    ui = "cargo test (egui_kittest)" if has(cargo, "egui_kittest") else None
    if has(cargo, "eframe", "egui"):
        kind = "rust-egui"
    elif has(cargo, "wry", "webview"):
        kind = "rust-webview"
    elif has(cargo, "clap") or os.path.exists(os.path.join(root, "src", "main.rs")):
        kind = "rust-cli"
    else:
        kind = "rust-lib"
    if kind == "rust-cli" and ui is None:
        ui = "n/a (no UI)"
    package = ("cargo deb" if "[package.metadata.deb]" in cargo
               else "cargo build --release" if kind in ("rust-cli",) else None)
    return kind, {"build": "cargo build", "run": None if kind == "rust-lib" else "cargo run",
                  "test": "cargo test", "ui-test": ui if kind != "rust-lib" else "n/a (no UI)",
                  "quality": "cargo fmt --check && cargo clippy -- -D warnings", "package": package}


def node(root, pkg):
    scripts = pkg.get("scripts", {})
    deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
    run_ = lambda name: (f"npm {name}" if name in ("test", "start") else f"npm run {name}")
    first = lambda *names: next((run_(n) for n in names if n in scripts), None)
    if "@tauri-apps/cli" in deps or os.path.isdir(os.path.join(root, "src-tauri")):
        return "tauri", {"build": "npx tauri build", "run": "npx tauri dev", "test": first("test"),
                         "ui-test": first("test:e2e", "e2e"), "quality": first("lint"),
                         "package": "npx tauri build"}
    web = any(d in deps for d in ("react", "vue", "svelte", "next", "vite", "@angular/core"))
    ui = ("npx playwright test" if "@playwright/test" in deps
          else "npx cypress run" if "cypress" in deps else first("test:e2e", "e2e"))
    return ("web-app" if web else "node"), {
        "build": first("build"), "run": first("dev", "start", "serve"), "test": first("test"),
        "ui-test": ui if web else "n/a (no UI)", "quality": first("lint", "check"),
        "package": first("package", "dist") or (first("build") if web else None)}


def python(root, pyproject):
    tests = os.path.isdir(os.path.join(root, "tests")) or "[tool.pytest.ini_options]" in pyproject
    quality = ("ruff check . && ruff format --check ." if "[tool.ruff" in pyproject else None)
    return "python", {"build": "python3 -m build" if "[build-system]" in pyproject else None,
                      "run": None, "test": "python3 -m pytest" if tests else None,
                      "ui-test": "n/a (no UI)", "quality": quality,
                      "package": "python3 -m build" if "[build-system]" in pyproject else None}


def sort(root):
    cargo = read(root, "Cargo.toml")
    pkg_text = read(root, "package.json")
    if pkg_text or os.path.isdir(os.path.join(root, "src-tauri")):
        try:
            pkg = json.loads(pkg_text) if pkg_text else {}
        except ValueError:
            pkg = {}
        if not isinstance(pkg, dict):
            pkg = {}
        if "@tauri-apps/cli" in {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})} \
                or os.path.isdir(os.path.join(root, "src-tauri")) or not cargo:
            return node(root, pkg)
    if cargo:
        return rust(root, cargo)
    pyproject = read(root, "pyproject.toml")
    if pyproject or os.path.exists(os.path.join(root, "setup.py")):
        return python(root, pyproject)
    if read(root, "go.mod"):
        return "go", {"build": "go build ./...", "run": "go run .", "test": "go test ./...",
                      "ui-test": "n/a (no UI)", "quality": "go vet ./... && gofmt -l .",
                      "package": "go build -o dist/ ./..."}
    return "unknown", dict.fromkeys(NEEDS)


def report(root):
    kind, cmds = sort(root)
    needs = [{"need": n, "command": cmds.get(n),
              "status": "found" if cmds.get(n) else "missing"} for n in NEEDS]
    tickets = [f"Readiness ({kind}): add a way for a session to {r['need']} the project with no "
               f"person at the screen, and write its command in docs/READINESS.md"
               for r in needs if r["status"] == "missing"]
    return {"kind": kind, "needs": needs, "tickets": tickets}


def markdown(rep):
    lines = ["# Project readiness", "", f"Project kind: `{rep['kind']}` "
             "(written by `scripts/project_readiness.py`; fix a wrong row by hand)", "",
             "| Need | Command | Status |", "|---|---|---|"]
    lines += [f"| {r['need']} | `{r['command']}` | found |" if r["command"]
              else f"| {r['need']} | none | missing |" for r in rep["needs"]]
    lines += ["", "## Tickets to open", ""]
    lines += [f"- {t}" for t in rep["tickets"]] or ["- none"]
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("root", nargs="?", default=".")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--json", action="store_true")
    mode.add_argument("--write", action="store_true")
    a = ap.parse_args(argv)
    rep = report(a.root)
    if a.json:
        print(json.dumps(rep, indent=2))
    elif a.write:
        os.makedirs(os.path.join(a.root, "docs"), exist_ok=True)
        path = os.path.join(a.root, "docs", "READINESS.md")
        with open(path, "w", encoding="utf-8") as f:
            f.write(markdown(rep))
        print(f"wrote {path}: {rep['kind']}, {len(rep['tickets'])} missing")
    else:
        sys.stdout.write(markdown(rep))
    return 0


if __name__ == "__main__":
    sys.exit(main())
