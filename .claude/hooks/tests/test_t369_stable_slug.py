#!/usr/bin/env python3
"""T369 — a repo slug that no remote change moves (`tasks/TASK_GUIDE_T369.md`, AC 1-6).

  * `pin_slug(root)` writes today's slug once to `<anchors base>/pins/<sha256(realpath(root))[:16]>`;
    `repo_slug(root)` returns a valid pin, else the formula. After a pin, renaming, removing,
    adding or re-pointing `origin` leaves the slug where it was.
  * A reader (`repo_slug` alone) never writes a pin. A pin is never overwritten; an invalid one is
    ignored.

Run with:
    python3 -m pytest .claude/hooks/tests/test_t369_stable_slug.py -q -p no:cacheprovider
"""
import hashlib
import os
import subprocess
import sys

import pytest

HOOKS_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HOOKS_DIR, "lib"))
import trace_chain  # noqa: E402
import verify_record  # noqa: E402

URL = "git@example.com:me/project.git"
OTHER = "git@example.com:me/elsewhere.git"
SHA = "a" * 40


def git(root, *args):
    subprocess.run(["git", "-C", root, *args], check=True, capture_output=True, text=True)


def formula(root, url):
    suffix = hashlib.sha256(url.encode("utf-8")).hexdigest()[:8] if url else "noremote"
    return os.path.basename(root) + "-" + suffix


@pytest.fixture
def base(tmp_path, monkeypatch):
    b = tmp_path / "anchors"
    b.mkdir()
    monkeypatch.setenv(trace_chain.ANCHOR_DIR_ENV, str(b))
    return str(b)


@pytest.fixture
def repo(tmp_path):
    root = tmp_path / "proj"
    root.mkdir()
    r = str(root)
    git(r, "init", "-q")
    git(r, "remote", "add", "origin", URL)
    return r


def pins(base):
    d = os.path.join(base, "pins")
    return sorted(os.listdir(d)) if os.path.isdir(d) else []


def pin_file(base, root):
    return os.path.join(base, "pins", hashlib.sha256(os.path.realpath(root).encode("utf-8")).hexdigest()[:16])


@pytest.mark.parametrize("change", [
    ("remote", "rename", "origin", "up"),
    ("remote", "remove", "origin"),
    ("remote", "set-url", "origin", OTHER),
])
def test_ac1_a_remote_change_after_the_pin_leaves_the_slug(base, repo, change):
    before = trace_chain.repo_slug(repo)
    assert before == formula(repo, URL)
    trace_chain.pin_slug(repo)
    git(repo, *change)
    assert trace_chain.repo_slug(repo) == before


def test_ac1_remove_then_add_another_origin_leaves_the_slug(base, repo):
    trace_chain.pin_slug(repo)
    git(repo, "remote", "remove", "origin")
    git(repo, "remote", "add", "origin", OTHER)
    assert trace_chain.repo_slug(repo) == formula(repo, URL)


def test_ac2_a_verify_record_survives_a_remote_rename(base, repo):
    verify_record.write_record(repo, "T900", SHA, "pass", "s1", "log")
    git(repo, "remote", "rename", "origin", "up")
    rec = verify_record.read_record(repo, "T900", SHA)
    assert rec is not None and rec["verdict"] == "pass"


def test_ac3_a_reader_writes_no_pin(base, repo):
    trace_chain.repo_slug(repo)
    trace_chain.anchor_path(repo, "T900")
    verify_record.read_record(repo, "T900", SHA)
    assert pins(base) == []


@pytest.mark.parametrize("content", ["../../etc", "otherbasename-deadbeef", "proj-XYZ", ""])
def test_ac4_an_invalid_pin_is_ignored_and_kept(base, repo, content):
    path = pin_file(base, repo)
    os.makedirs(os.path.dirname(path))
    with open(path, "w") as f:
        f.write(content)
    assert trace_chain.repo_slug(repo) == formula(repo, URL)
    trace_chain.pin_slug(repo)
    with open(path) as f:
        assert f.read() == content


def test_ac4_a_linked_pin_is_ignored(base, repo, tmp_path):
    target = tmp_path / "planted"
    target.write_text("proj-00000000")
    path = pin_file(base, repo)
    os.makedirs(os.path.dirname(path))
    os.symlink(str(target), path)
    assert trace_chain.repo_slug(repo) == formula(repo, URL)


def test_ac4_a_fifo_pin_does_not_hang_the_reader(base, repo):
    path = pin_file(base, repo)
    os.makedirs(os.path.dirname(path))
    os.mkfifo(path)
    assert trace_chain.repo_slug(repo) == formula(repo, URL)


def test_ac4_a_valid_pin_is_not_overwritten(base, repo):
    trace_chain.pin_slug(repo)
    git(repo, "remote", "set-url", "origin", OTHER)
    trace_chain.pin_slug(repo)
    with open(pin_file(base, repo)) as f:
        assert f.read().strip() == formula(repo, URL)


def test_ac5_a_worktree_gets_its_own_pin(base, repo, tmp_path):
    git(repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "x")
    wt = str(tmp_path / "wt-x")
    git(repo, "worktree", "add", "-q", wt)
    trace_chain.pin_slug(repo)
    trace_chain.pin_slug(wt)
    assert len(pins(base)) == 2
    assert trace_chain.repo_slug(repo) == formula(repo, URL)
    assert trace_chain.repo_slug(wt) == formula(wt, URL)


def test_ac6_not_a_git_repo_pins_noremote(base, tmp_path):
    root = tmp_path / "plain"
    root.mkdir()
    trace_chain.pin_slug(str(root))
    with open(pin_file(base, str(root))) as f:
        assert f.read().strip() == "plain-noremote"


def test_ac6_a_relative_base_writes_no_pin_and_does_not_raise(repo, monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv(trace_chain.ANCHOR_DIR_ENV, "relative-anchors")
    trace_chain.pin_slug(repo)
    assert trace_chain.repo_slug(repo) == formula(repo, URL)
    assert not (tmp_path / "relative-anchors").exists()


# --- Round 1 P2-1: each hook that writes a record pins the slug ----------------------------
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_t341_reviewer_done as t341  # noqa: E402
import test_t371_admin_approval as t371  # noqa: E402
import test_trace_chain as t148  # noqa: E402


def test_p2_the_trace_hook_pins_the_slug():
    sb = t148.Sandbox()
    try:
        sb.run_hook(t148.bash_event(0))
        assert len(pins(sb.anchor_base)) == 1
        with open(pin_file(sb.anchor_base, sb.root)) as f:
            assert f.read().strip() == os.path.basename(sb.root) + "-noremote"
    finally:
        sb.cleanup()


def test_p2_the_reviewer_done_hook_pins_the_slug(tmp_path):
    project = t341.Project(tmp_path)
    project.stop(t341.hv.reviewer_prompt(t341.TID, t341.SHA))
    assert len(pins(str(project.anchors))) == 1


class AdminLogPins(t371.AdminApproval):
    def test_p2_the_admin_log_write_pins_the_slug(self):
        self.pre("Write", ".env")
        self.assertEqual(len(self.log_lines()), 1)
        self.assertEqual(len(pins(self.anchors)), 1)
