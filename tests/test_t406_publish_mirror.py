"""T406: publish_mirror.py publishes exactly the PUBLISH_MANIFEST paths, never a dev record or a
file a link reaches outside the rules, and writes the workflow only when the mirror is on.

Run: python3 -m pytest -q tests/test_t406_publish_mirror.py
"""
import os
import subprocess
import sys

import pytest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(REPO_ROOT, "scripts", "publish_mirror.py")
TEMPLATE = os.path.join(REPO_ROOT, "templates", "publish-mirror.yml")

FILES = {
    "src/app.py": "print('app')\n",
    "src/util.py": "x = 1\n",
    "src/secret_dev.txt": "dev only\n",
    "src_dev_notes.md": "next to src, not listed\n",
    "README.md": "# demo\n",
    "docs/guide.md": "guide\n",
    ".claude/settings.json": "{}\n",
    ".claude/hooks/gate.py": "# gate\n",
    "tasks/TASK_GUIDE_T001.md": "guide\n",
    "memory/MEMORY.md": "memory\n",
    "agents/backend.md": "agent\n",
    "PROJECT_KANBAN.md": "board\n",
    "PROJECT_KANBAN_other.md": "board 2\n",
    "CLAUDE.md": "@AGENTS.md\n",
    ".env": "KEY=1\n",
    ".env.prod": "KEY=2\n",
    "PROJECT_SPEC.md": "spec\n",
    "PRD.md": "prd\n",
    ".github/workflows/ci.yml": "name: ci\n",
}


def git(cwd, *args):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)


def make_repo(tmp_path, manifest, extra=None):
    repo = tmp_path / "proj"
    repo.mkdir()
    for rel, text in {**FILES, **(extra or {})}.items():
        p = repo / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
    (repo / "PUBLISH_MANIFEST").write_text(manifest)
    (repo / "templates").mkdir(exist_ok=True)
    (repo / "templates" / "publish-mirror.yml").write_text(open(TEMPLATE).read())
    git(repo, "init", "-q")
    git(repo, "add", "-A")
    git(repo, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q", "-m", "init")
    return repo


def run(repo, *args):
    return subprocess.run([sys.executable, SCRIPT, *args], cwd=repo, capture_output=True, text=True)


def tree(out):
    found = set()
    for dirpath, _dirs, files in os.walk(out):
        for f in files:
            found.add(os.path.relpath(os.path.join(dirpath, f), out))
    return found


HEAD = "@repo acme/demo-public\n"


def build(repo, tmp_path):
    out = tmp_path / "out"
    res = run(repo, "build", str(out))
    return res, out


# AC1: off by default -------------------------------------------------------------------------

def test_without_manifest_the_mirror_is_off_and_nothing_is_written(tmp_path):
    repo = make_repo(tmp_path, HEAD + "src\n")
    (repo / "PUBLISH_MANIFEST").unlink()
    res = run(repo, "workflow")
    assert res.returncode == 0 and "the mirror is off" in res.stdout
    assert not (repo / ".github" / "workflows" / "publish-mirror.yml").exists()
    res, out = build(repo, tmp_path)
    assert res.returncode == 1 and "no PUBLISH_MANIFEST" in res.stderr and not out.exists()


# AC2: exactly the manifest paths --------------------------------------------------------------

def test_the_published_tree_equals_the_manifest_list(tmp_path):
    repo = make_repo(tmp_path, HEAD + "src\nREADME.md\n!src/secret_dev.txt\n")
    res, out = build(repo, tmp_path)
    assert res.returncode == 0, res.stderr
    assert tree(out) == {"src/app.py", "src/util.py", "README.md"}
    assert (out / "src" / "app.py").read_text() == "print('app')\n"


@pytest.mark.parametrize("exclusion", ["!src/secret_dev.txt   # a note", "!src/secret_dev.txt codex=x",
                                       "!src//secret_dev.txt", "!./src/secret_dev.txt", "!src/secret_dev.txt/"])
def test_an_exclusion_with_a_comment_extra_field_or_odd_spelling_still_excludes(tmp_path, exclusion):
    # Review round 1 F1, F4: a `!` line reads field 1, and paths are normalised.
    repo = make_repo(tmp_path, HEAD + "src\n" + exclusion + "\n")
    res, out = build(repo, tmp_path)
    assert res.returncode == 0, res.stderr
    assert tree(out) == {"src/app.py", "src/util.py"}


def test_an_included_exclusion_with_a_second_field_still_excludes(tmp_path):
    repo = make_repo(tmp_path, HEAD + "@include LIST\n", extra={"LIST": "src\n!src/util.py   codex=x\n"})
    res, out = build(repo, tmp_path)
    assert res.returncode == 0, res.stderr
    assert tree(out) == {"src/app.py", "src/secret_dev.txt"}


def test_an_untracked_file_under_a_listed_path_is_left_out(tmp_path):
    repo = make_repo(tmp_path, HEAD + "src\n")
    (repo / "src" / "local_only.py").write_text("untracked\n")
    res, out = build(repo, tmp_path)
    assert res.returncode == 0, res.stderr
    assert "src/local_only.py" not in tree(out)


def test_include_reads_paths_and_exclusions_from_another_file(tmp_path):
    repo = make_repo(tmp_path, HEAD + "@include LIST\nREADME.md\n",
                     extra={"LIST": "# install list\nsrc   codex=.codex/src\n!src/util.py\n"})
    res, out = build(repo, tmp_path)
    assert res.returncode == 0, res.stderr
    assert tree(out) == {"src/app.py", "src/secret_dev.txt", "README.md"}


# AC3: dev records never ship unless named -----------------------------------------------------

def test_a_whole_repo_entry_leaves_every_dev_record_out(tmp_path):
    repo = make_repo(tmp_path, HEAD + ".\n")
    res, out = build(repo, tmp_path)
    assert res.returncode == 0, res.stderr
    got = tree(out)
    for top in (".claude", "tasks", "memory", "agents", ".github"):
        assert not any(p == top or p.startswith(top + "/") for p in got), top
    for name in ("PROJECT_KANBAN.md", "PROJECT_KANBAN_other.md", "CLAUDE.md", ".env", ".env.prod",
                 "PROJECT_SPEC.md", "PRD.md"):
        assert name not in got
    assert {"src/app.py", "README.md", "docs/guide.md", "PUBLISH_MANIFEST"} <= got


def test_a_dev_record_named_in_the_manifest_ships(tmp_path):
    repo = make_repo(tmp_path, HEAD + ".claude/settings.json\nCLAUDE.md\nagents\n")
    res, out = build(repo, tmp_path)
    assert res.returncode == 0, res.stderr
    assert tree(out) == {".claude/settings.json", "CLAUDE.md", "agents/backend.md"}


@pytest.mark.parametrize("target", ["../tasks/TASK_GUIDE_T001.md", "../.claude/hooks/gate.py",
                                    "../src_dev_notes.md", "/etc/hostname", "../.git/config",
                                    "../src/secret_dev.txt"])
def test_a_link_to_a_file_the_publish_does_not_ship_fails_the_build(tmp_path, target):
    repo = make_repo(tmp_path, HEAD + "src\n!src/secret_dev.txt\n")
    os.symlink(target, repo / "src" / "leak")
    git(repo, "add", "-A")
    res, out = build(repo, tmp_path)
    assert res.returncode == 1 and "src/leak" in res.stderr, res.stderr
    assert not out.exists() and not [p for p in os.listdir(tmp_path) if p.startswith(".publish-mirror")]


def test_a_link_to_an_excluded_folder_fails_the_build(tmp_path):
    # T351 review R3-1: the link guard must honour `!` exclusions.
    repo = make_repo(tmp_path, HEAD + "src\ndocs\n!docs/internal\n",
                     extra={"docs/internal/notes.md": "internal\n"})
    os.symlink("../docs/internal", repo / "src" / "internal")
    git(repo, "add", "-A")
    res, out = build(repo, tmp_path)
    assert res.returncode == 1 and "src/internal" in res.stderr and not out.exists()


def test_a_link_to_a_shipped_file_is_published_as_a_plain_file(tmp_path):
    repo = make_repo(tmp_path, HEAD + "src\nREADME.md\n")
    os.symlink("../README.md", repo / "src" / "README.md")
    git(repo, "add", "-A")
    res, out = build(repo, tmp_path)
    assert res.returncode == 0, res.stderr
    assert not (out / "src" / "README.md").is_symlink()
    assert (out / "src" / "README.md").read_text() == "# demo\n"


def test_a_link_loop_fails_the_build(tmp_path):
    repo = make_repo(tmp_path, HEAD + "src\n")
    os.symlink(".", repo / "src" / "loop")
    git(repo, "add", "-A")
    res, out = build(repo, tmp_path)
    assert res.returncode == 1 and "link loop" in res.stderr and not out.exists()


def test_a_missing_path_fails_by_name_and_an_existing_out_is_refused(tmp_path):
    repo = make_repo(tmp_path, HEAD + "src\nno/such/path\n")
    res, out = build(repo, tmp_path)
    assert res.returncode == 1 and "no/such/path" in res.stderr and not out.exists()
    out.mkdir()
    (repo / "PUBLISH_MANIFEST").write_text(HEAD + "src\n")
    res = run(repo, "build", str(out))
    assert res.returncode == 1 and "already exists" in res.stderr


@pytest.mark.parametrize("manifest,message", [
    ("src\n", "@repo owner/name"),
    ("@repo acme/demo; rm -rf /\nsrc\n", "not a GitHub repo name"),
    (HEAD + "@trigger nightly\nsrc\n", "'tag' or 'main'"),
    (HEAD + "@secret ${{ github.token }}\nsrc\n", "UPPER_CASE"),
    (HEAD + "@publish src\n", "unknown directive"),
    (HEAD + "../outside\n", "stay inside the repo"),
    (HEAD + "/etc\n", "stay inside the repo"),
    (HEAD, "lists no path"),
    (HEAD + "@\nsrc\n", "empty directive"),
])
def test_a_bad_manifest_is_refused_by_name(tmp_path, manifest, message):
    repo = make_repo(tmp_path, manifest)
    for args in (["workflow"], ["build", str(tmp_path / "out")]):
        res = run(repo, *args)
        assert res.returncode == 1 and message in res.stderr, (args, res.stderr)
    assert not (repo / ".github" / "workflows" / "publish-mirror.yml").exists()


@pytest.mark.parametrize("exclusion", ["!src/Internal", "!#note", "!src/no_such_file"])
def test_an_exclusion_that_matches_no_tracked_file_fails_the_build(tmp_path, exclusion):
    # Review round 2 F8: a typo in a `!` line must not silently publish what it meant to hide.
    repo = make_repo(tmp_path, HEAD + "src\n" + exclusion + "\n")
    res, out = build(repo, tmp_path)
    assert res.returncode == 1 and "matches no tracked file" in res.stderr and not out.exists()


def test_every_action_in_the_token_job_is_pinned_to_a_commit():
    # Review round 2 F10: the job that holds the write token runs only pinned actions.
    import re
    uses = re.findall(r"uses:\s*(\S+)", open(TEMPLATE).read())
    assert uses and all(re.fullmatch(r"[\w.-]+/[\w.-]+@[0-9a-f]{40}", u) for u in uses), uses


# AC4: the workflow ----------------------------------------------------------------------------

def load_workflow(repo):
    yaml = pytest.importorskip("yaml")
    return yaml.safe_load((repo / ".github" / "workflows" / "publish-mirror.yml").read_text())


@pytest.mark.parametrize("trigger,on,guard", [
    ("tag", {"tags": ["v*"]}, "github.ref_type == 'tag' && startsWith(github.ref_name, 'v')"),
    ("main", {"branches": ["main"]}, "github.ref == 'refs/heads/main'"),
])
def test_the_workflow_uses_the_manifest_settings(tmp_path, trigger, on, guard):
    repo = make_repo(tmp_path, HEAD + f"@trigger {trigger}\n@secret DEMO_TOKEN\nsrc\n")
    res = run(repo, "workflow")
    assert res.returncode == 0, res.stderr
    doc = load_workflow(repo)
    job = doc["jobs"]["publish"]
    assert doc[True] == {"push": on, "workflow_dispatch": None}
    assert doc["permissions"] == {"contents": "read"}
    assert job["if"] == guard and job["environment"] == "release"
    assert job["env"] == {"PUBLIC_REPO": "acme/demo-public"}
    text = (repo / ".github" / "workflows" / "publish-mirror.yml").read_text()
    assert "__" not in text.replace("__pycache__", "")  # every placeholder filled
    token_steps = [s["name"] for s in job["steps"] if "secrets." in str(s.get("env", {}))]
    assert token_steps == ["Stop without the push token", "Add one commit to the public repo"]
    assert all(s["env"]["MIRROR_TOKEN"] == "${{ secrets.DEMO_TOKEN }}"
               for s in job["steps"] if s.get("name") in token_steps)


def test_the_default_secret_name_is_used_when_none_is_set(tmp_path):
    repo = make_repo(tmp_path, HEAD + "src\n")
    assert run(repo, "workflow").returncode == 0
    assert "secrets.PUBLISH_MIRROR_TOKEN" in (repo / ".github/workflows/publish-mirror.yml").read_text()


def test_the_doc_example_manifest_works_as_printed(tmp_path):
    # Review round 1 F1: the example's `!` line, with its note, must exclude.
    with open(os.path.join(REPO_ROOT, "docs", "claude-md", "publish-mirror.md")) as fh:
        doc = fh.read()
    example = doc.split("```text\n", 1)[1].split("```", 1)[0]
    repo = make_repo(tmp_path, "\n".join(l.strip() for l in example.splitlines()) + "\n",
                     extra={"src/internal/notes.md": "internal\n", "LICENSE": "MIT\n"})
    res, out = build(repo, tmp_path)
    assert res.returncode == 0, res.stderr
    assert "your-name/your-project" in res.stdout
    assert tree(out) == {"src/app.py", "src/util.py", "src/secret_dev.txt", "README.md", "LICENSE"}


# The kit's own manifest -----------------------------------------------------------------------

def test_easy_kit_publishes_to_the_public_easy_kit_and_its_workflow_is_current(tmp_path):
    with open(os.path.join(REPO_ROOT, "PUBLISH_MANIFEST")) as fh:
        text = fh.read()
    assert "@repo thunderkds/easy-kit\n" in text and "@include MANIFEST\n" in text
    copy = tmp_path / "kit"
    copy.mkdir()
    for name in ("PUBLISH_MANIFEST", "MANIFEST"):
        (copy / name).write_text(open(os.path.join(REPO_ROOT, name)).read())
    (copy / "templates").mkdir()
    (copy / "templates" / "publish-mirror.yml").write_text(open(TEMPLATE).read())
    assert run(copy, "workflow").returncode == 0
    rendered = (copy / ".github/workflows/publish-mirror.yml").read_text()
    with open(os.path.join(REPO_ROOT, ".github/workflows/publish-mirror.yml")) as fh:
        assert fh.read() == rendered, "run: python3 scripts/publish_mirror.py workflow"
