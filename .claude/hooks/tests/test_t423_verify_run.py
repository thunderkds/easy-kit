#!/usr/bin/env python3
"""T423 (T415 slice 2) — the auto verify run: a real verdict for a test-only SKIP, no stray file left
in the checkout, and one retry of a `blocked` run with one command.

  AC 1  a lone SKIP on a test-only branch: the hook runs the changed tests itself; every exit 0 is
        `☑ pass` (record `tests-pass`), any other exit `☑ fail`
  AC 2  a `tests-pass` record counts only while git backs it (`record_confirms_pass`); a SKIP on a
        branch with one runtime file stays `blocked`
  AC 3  untracked files the run created are moved, never deleted, to
        `.claude/verify-runs/<log name>.created/`; a stray `skills/verify/` is moved before the call
  AC 4  `--retry <ID>`: one new run, only on the hook's own `blocked` result for the same code
  AC 5  `docs/claude-md/tracks.md` says so

Every git repo and `claude` here is constructed; the real `claude` never runs.
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = Path(HERE).resolve().parents[2]
sys.path.insert(0, HERE)
sys.path.insert(0, str(REPO / "tests"))
sys.path.insert(0, str(REPO / ".claude" / "hooks" / "lib"))
import test_auto_verify as tav  # noqa: E402  (module only: its tests are not re-collected)
import verify_record as vr  # noqa: E402

TRACKS = REPO / "docs" / "claude-md" / "tracks.md"
SKIP = tav._verdict_output("**Verdict:** SKIP")
PASS = tav._verdict_output("**Verdict:** PASS")
FAIL = tav._verdict_output("**Verdict:** FAIL")
BLOCKED = tav._verdict_output("**Verdict:** BLOCKED")
GOOD_TEST = "def test_ok():\n    assert True\n"
BAD_TEST = "def test_bad():\n    assert False\n"


def _commit(checkout, rel, text="x\n"):
    path = Path(checkout) / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    tav._git(checkout, "add", "-A")
    tav._git(checkout, "commit", "-qm", f"change {rel}")


def _stub(tmp_path, output, create=()):
    """A fake `claude` that answers `output`, records what it saw, and creates `create` files in
    its cwd (the task's checkout), as a headless run might: a list of paths, or {path: text}."""
    stub_dir = tmp_path / "bin"
    stub_dir.mkdir(exist_ok=True)
    out = tmp_path / "stub_out.txt"
    out.write_text(output, encoding="utf-8")
    calls = tmp_path / "stub_calls.jsonl"
    script = stub_dir / "claude"
    script.write_text(
        f"#!{sys.executable}\n"
        "import json, os, sys\n"
        f"with open({str(calls)!r}, 'a') as f:\n"
        "    f.write(json.dumps({'argv': sys.argv[1:], 'cwd': os.getcwd(),\n"
        "        'saw_skill': any(os.path.exists(p) for p in ('skills/verify/SKILL.md',\n"
        "                                                     '.claude/commands/verify.md'))}) + '\\n')\n"
        f"for rel, text in {dict(create) if isinstance(create, dict) else {r: 'made by the run' + chr(10) for r in create}!r}.items():\n"
        "    os.makedirs(os.path.dirname(rel) or '.', exist_ok=True)\n"
        "    open(rel, 'w').write(text)\n"
        f"sys.stdout.write(open({str(out)!r}, encoding='utf-8').read())\n", encoding="utf-8")
    script.chmod(0o755)
    return stub_dir, calls


def _answer(tmp_path, output):
    (tmp_path / "stub_out.txt").write_text(output, encoding="utf-8")


def _task(tmp_path, changes, output=SKIP, create=()):
    """A task branch in its own worktree with `changes` ({path: text}) committed, a stub `claude`."""
    project, checkout = tav._project(tmp_path, worktree=True)
    for rel, text in changes.items():
        _commit(checkout, rel, text)
    stub_dir, calls = _stub(tmp_path, output, create)
    env = tav._env(tmp_path, project, stub_dir)
    return project, checkout, env, calls


def _ignore(checkout, name):
    """Make `name` ignored by this checkout only (`info/exclude`), as an ignored, untracked file."""
    exclude = Path(tav._git(checkout, "rev-parse", "--path-format=absolute", "--git-path", "info/exclude"))
    exclude.parent.mkdir(parents=True, exist_ok=True)
    with exclude.open("a", encoding="utf-8") as f:
        f.write(f"/{name}\n")


SKIP_ALL = ("import pytest\n\n\ndef pytest_collection_modifyitems(items):\n"
            "    for item in items:\n        item.add_marker(pytest.mark.skip)\n")


def _head(checkout):
    return tav._git(checkout, "rev-parse", "HEAD")


def _record(tmp_path, sha):
    found = list((tmp_path / "anchors").glob(f"**/verify-runs/{tav.TASK}-{sha}.json"))
    assert len(found) == 1, found
    return json.loads(found[0].read_text(encoding="utf-8"))


def _status(checkout):
    return subprocess.run(["git", "-C", str(checkout), "status", "--porcelain", "--untracked-files=all"],
                          capture_output=True, text=True, check=True).stdout


def _hook(project, env, *args):
    return subprocess.run([sys.executable, str(project / ".claude" / "hooks" / "stop_auto_verify.py"), *args],
                          stdin=subprocess.DEVNULL, capture_output=True, text=True, cwd=project, env=env,
                          timeout=60)


def _wait_cells(checkout, changed_from):
    deadline = time.monotonic() + tav.WAIT_S
    cells = None
    while time.monotonic() < deadline:
        cells = tav._wait_row(checkout)
        if cells != changed_from:
            return cells
        time.sleep(0.1)
    raise AssertionError(f"the row was never rewritten: {cells}")


# ── AC 1 — a test-only SKIP gets the hook's own test run ─────────────────────────────────────
def test_ac1_a_skip_on_a_test_only_branch_with_passing_tests_is_a_pass(tmp_path):
    project, checkout, env, _ = _task(tmp_path, {"tests/test_ok.py": GOOD_TEST})
    tav._stop(project, env)
    result, notes = tav._wait_row(checkout)
    assert result == "☑ pass", (result, notes)
    assert "tests run by hook" in notes and notes.endswith("— pass"), notes
    record = _record(tmp_path, _head(checkout))
    assert record["verdict"] == vr.TESTS_PASS
    assert vr.SHA_PATTERN.match(record["base"])


def test_ac1_a_skip_on_a_test_only_branch_with_a_failing_test_is_a_fail(tmp_path):
    project, checkout, env, _ = _task(tmp_path, {"tests/test_bad.py": BAD_TEST})
    tav._stop(project, env)
    result, notes = tav._wait_row(checkout)
    assert result == "☑ fail" and "pass" not in notes.lower(), (result, notes)
    assert _record(tmp_path, _head(checkout))["verdict"] == "fail"


def test_ac1_every_command_must_exit_0(tmp_path):
    project, checkout, env, _ = _task(tmp_path, {"tests/test_ok.py": GOOD_TEST,
                                                 ".claude/hooks/tests/test_bad.py": BAD_TEST})
    tav._stop(project, env)
    result, _ = tav._wait_row(checkout)
    assert result == "☑ fail"


def test_ac1_the_run_log_names_each_command_and_its_exit_code(tmp_path):
    project, checkout, env, _ = _task(tmp_path, {"tests/test_ok.py": GOOD_TEST})
    tav._stop(project, env)
    tav._wait_row(checkout)
    log = (project / ".claude" / "verify-runs" / f"{tav.TASK}-{_head(checkout)[:12]}.log").read_text()
    assert "pytest tests/test_ok.py" in log and "exit 0" in log, log


def test_ac1_the_hook_runs_the_tests_with_its_own_interpreter(tmp_path):
    """The Debate (3 Advocates): `python3` is the hook's `sys.executable`, never a PATH lookup in the
    branch's checkout, and the run log names it."""
    project, checkout, env, _ = _task(tmp_path, {"tests/test_bad.py": BAD_TEST})
    planted = tmp_path / "planted"  # round 3: a file in the checkout now blocks first, so plant outside it
    planted.mkdir()
    (planted / "python3").write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
    (planted / "python3").chmod(0o755)
    env = dict(env, PATH=f"{planted}{os.pathsep}{env['PATH']}")
    tav._stop(project, env)
    tav._wait_row(checkout)
    log = tav._run_finished(project, tav.TASK, checkout)
    assert f"python: {sys.executable}" in log, log
    assert tav._row(checkout)[0] == "☑ fail"  # R1-5 M9: the planted `python3` (exit 0) never ran


def test_ac1_no_pytest_for_the_interpreter_is_blocked_not_fail(tmp_path):
    """The Debate (Advocates 2 and 3): an interpreter with no pytest gives `blocked`, not a false `fail`."""
    project, checkout, env, _ = _task(tmp_path, {"tests/test_ok.py": GOOD_TEST})
    broken = tmp_path / "nopytest"
    broken.mkdir()
    (broken / "pytest.py").write_text("raise ImportError('no pytest here')\n", encoding="utf-8")
    tav._stop(project, dict(env, PYTHONPATH=str(broken)))
    result, notes = tav._wait_row(checkout)
    assert result == "☐ blocked" and "pytest is not installed" in notes, (result, notes)


def test_ac1_a_model_pass_or_fail_on_a_test_only_branch_is_read_as_today(tmp_path):
    project, checkout, env, _ = _task(tmp_path, {"tests/test_bad.py": BAD_TEST}, output=PASS)
    tav._stop(project, env)
    result, notes = tav._wait_row(checkout)
    assert result == "☑ pass" and "tests run by hook" not in notes, notes


def test_ac1_a_closed_out_tests_pass_is_not_refused_by_the_close_out(tmp_path):
    project, checkout = tav._project(tmp_path, review=tav.COMPLETE, worktree=True)  # a complete report
    _commit(checkout, "tests/test_ok.py", GOOD_TEST)
    stub_dir, _ = _stub(tmp_path, SKIP)
    env = tav._env(tmp_path, project, stub_dir)
    tav._stop(project, env)
    tav._wait_row(checkout)
    log = tav._wait_close(project, tav.TASK, checkout)
    assert "not pass" not in log, log
    assert f"{tav.TASK}: moved to Done" in log, log  # R1-5 M7: the close-out reaches and accepts it


# ── review round 1 ───────────────────────────────────────────────────────────────────────────
def test_r1_1_an_uncommitted_fix_never_passes_the_commit(tmp_path):
    """R1-1 (P1): the commit's own test fails; the working tree holds an uncommitted passing copy."""
    project, checkout, env, _ = _task(tmp_path, {"tests/test_bad.py": BAD_TEST})
    (checkout / "tests" / "test_bad.py").write_text(GOOD_TEST, encoding="utf-8")
    tav._stop(project, env)
    result, notes = tav._wait_row(checkout)
    assert result == "☐ blocked" and "uncommitted" in notes, (result, notes)


def test_r1_1_a_file_the_call_left_never_reaches_the_test_run(tmp_path):
    """R1-1 (P1): the headless run leaves a root `conftest.py`; it is moved out before the tests run."""
    project, checkout, env, _ = _task(tmp_path, {"tests/test_bad.py": BAD_TEST}, create={"conftest.py": SKIP_ALL})
    tav._stop(project, env)
    result, notes = tav._wait_row(checkout)
    assert result == "☑ fail", (result, notes)  # R2-3: a skip-all conftest would pass if it stayed
    assert not (checkout / "conftest.py").exists()


# ── review round 2 ───────────────────────────────────────────────────────────────────────────
USES = "import newmod\n\n\ndef test_uses():\n    assert newmod.VALUE == 1\n"


@pytest.mark.parametrize("rel, text, test", [
    ("src/newmod.py", "VALUE = 1\n", ("tests/test_uses.py", "import sys; sys.path.insert(0, 'src')\n" + USES)),
    ("lib/helper.sh", "ok() { return 0; }\n", ("tests/test_x.sh", ". lib/helper.sh\nok\n")),
    ("notes.txt", "x\n", ("tests/test_bad.py", BAD_TEST)),
])
def test_r2_1_any_untracked_file_is_blocked(tmp_path, rel, text, test):
    """R2-1 (P1): a helper the commit forgot (`git add` missed) must not make the commit pass."""
    project, checkout, env, _ = _task(tmp_path, {test[0]: test[1]})
    (checkout / rel).parent.mkdir(parents=True, exist_ok=True)
    (checkout / rel).write_text(text, encoding="utf-8")
    tav._stop(project, env)
    result, notes = tav._wait_row(checkout)
    assert result == "☐ blocked" and "untracked files could change the test run" in notes, (result, notes)


def test_r2_1_an_ignored_code_file_is_blocked(tmp_path):
    project, checkout, env, _ = _task(tmp_path, {"tests/test_bad.py": BAD_TEST})
    (checkout / "tests" / "helper.pyc").write_bytes(b"\x00")
    tav._stop(project, env)
    result, notes = tav._wait_row(checkout)
    assert result == "☐ blocked" and "ignored files could change the test run" in notes, (result, notes)


def test_r3_an_untracked_doc_a_test_reads_is_blocked(tmp_path):
    """Round 3 lead 2: the test reads a doc the commit forgot; docs-only is no exception."""
    reads = "from pathlib import Path\n\n\ndef test_doc():\n    assert Path('docs/x.md').read_text()\n"
    project, checkout, env, _ = _task(tmp_path, {"tests/test_doc.py": reads})
    (checkout / "docs").mkdir()
    (checkout / "docs" / "x.md").write_text("x\n", encoding="utf-8")
    tav._stop(project, env)
    result, notes = tav._wait_row(checkout)
    assert result == "☐ blocked" and "untracked files could change the test run" in notes, (result, notes)


def test_r3_an_ignored_data_file_is_blocked(tmp_path):
    """Round 3 lead 3: an ignored file with no code suffix that a test reads."""
    reads = "import json\n\n\ndef test_data():\n    assert json.load(open('data.json'))\n"
    project, checkout, env, _ = _task(tmp_path, {"tests/test_data.py": reads})
    (checkout / "data.json").write_text("[1]\n", encoding="utf-8")
    _ignore(checkout, "data.json")
    tav._stop(project, env)
    result, notes = tav._wait_row(checkout)
    assert result == "☐ blocked" and "ignored files could change the test run" in notes, (result, notes)


def test_r3_pycache_and_hook_state_do_not_block(tmp_path):
    project, checkout, env, _ = _task(tmp_path, {"tests/test_ok.py": GOOD_TEST})
    (checkout / "tests" / "__pycache__").mkdir()
    (checkout / "tests" / "__pycache__" / "x.pyc").write_bytes(b"\x00")
    (checkout / ".claude" / "hooks" / ".state").mkdir(parents=True, exist_ok=True)
    (checkout / ".claude" / "hooks" / ".state" / "s.json").write_text("{}", encoding="utf-8")
    _ignore(checkout, ".claude/hooks/.state/")
    tav._stop(project, env)
    assert tav._wait_row(checkout)[0] == "☑ pass"


def test_r3_a_mode_only_change_is_blocked(tmp_path):
    """Round 3 lead 1: a committed 100644 script made executable in the working tree only."""
    runs = "import subprocess\n\n\ndef test_tool():\n    assert subprocess.run(['./tests/tool.sh']).returncode == 0\n"
    project, checkout, env, _ = _task(tmp_path, {"tests/test_tool.py": runs, "tests/tool.sh": "#!/bin/sh\nexit 0\n"})
    (checkout / "tests" / "tool.sh").chmod(0o755)
    tav._stop(project, env)
    result, notes = tav._wait_row(checkout)
    assert result == "☐ blocked" and "uncommitted changes" in notes and "tool.sh" in notes, (result, notes)


def test_r2_2_a_file_the_call_left_that_could_not_be_moved_blocks(tmp_path):
    project, checkout, env, _ = _task(tmp_path, {"tests/test_bad.py": BAD_TEST}, create={"conftest.py": SKIP_ALL})
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    runs = project / ".claude" / "verify-runs"
    runs.mkdir(parents=True, exist_ok=True)
    os.symlink(elsewhere, runs / f"{tav.TASK}-{_head(checkout)[:12]}.created")
    tav._stop(project, env)
    result, notes = tav._wait_row(checkout)
    assert result == "☐ blocked" and "could not be moved out" in notes, (result, notes)


def test_r2_4_the_run_never_rewrites_the_index(tmp_path):
    project, checkout, env, _ = _task(tmp_path, {"tests/test_ok.py": GOOD_TEST})
    index = Path(tav._git(checkout, "rev-parse", "--path-format=absolute", "--git-path", "index"))
    time.sleep(1.1)  # past the commit's second, so the index entry is not racy-clean
    os.utime(checkout / "tests" / "test_ok.py", None)  # stale stat data: a refreshing git would write
    before = index.read_bytes()
    tav._stop(project, env)
    assert tav._wait_row(checkout)[0] == "☑ pass"  # R3-3: the run reached the tests
    tav._run_finished(project, tav.TASK, checkout)
    assert index.read_bytes() == before


@pytest.mark.parametrize("flag", ["--assume-unchanged", "--skip-worktree"])
def test_r2_5_a_hidden_edit_is_blocked(tmp_path, flag):
    project, checkout, env, _ = _task(tmp_path, {"tests/test_bad.py": BAD_TEST})
    tav._git(checkout, "update-index", flag, "tests/test_bad.py")
    (checkout / "tests" / "test_bad.py").write_text(GOOD_TEST, encoding="utf-8")
    tav._stop(project, env)
    result, notes = tav._wait_row(checkout)
    assert result == "☐ blocked" and "assume-unchanged or skip-worktree" in notes, (result, notes)


def test_r2_3_an_uncommitted_result_file_still_runs_the_tests(tmp_path):
    """R2-3 M8: the state of every `--retry` (the blocked row not committed) must still run."""
    project, checkout, env, _ = _task(tmp_path, {"tests/test_ok.py": GOOD_TEST})
    report = checkout / "tasks" / f"TASK_REVIEW_{tav.TASK}.md"
    report.write_text(report.read_text(encoding="utf-8") + "\nan edit\n", encoding="utf-8")
    tav._stop(project, env)
    assert tav._wait_row(checkout)[0] == "☑ pass"


def test_r2_3_a_file_the_tests_create_is_moved_out(tmp_path):
    """R2-3 M9 (Edge Case 1): what the hook's own test run leaves is moved too."""
    maker = "def test_makes():\n    open('made_by_test.txt', 'w').write('x')\n"
    project, checkout, env, _ = _task(tmp_path, {"tests/test_makes.py": maker})
    tav._stop(project, env)
    assert tav._wait_row(checkout)[0] == "☑ pass"
    tav._run_finished(project, tav.TASK, checkout)
    assert not (checkout / "made_by_test.txt").exists()


@pytest.mark.parametrize("rel", ["tests/conftest.py", "conftest.py", "pytest.ini", "evil.pth"])
def test_r1_1_an_untracked_test_config_from_before_is_blocked(tmp_path, rel):
    project, checkout, env, _ = _task(tmp_path, {"tests/test_bad.py": BAD_TEST})
    (checkout / rel).write_text("import pytest\n", encoding="utf-8")
    tav._stop(project, env)
    result, notes = tav._wait_row(checkout)
    assert result == "☐ blocked" and "untracked files could change the test run" in notes, (result, notes)


def test_r1_2_test_output_that_is_not_utf8_still_gives_a_verdict(tmp_path):
    project, checkout, env, _ = _task(tmp_path, {"tests/test_x.sh": "printf '\\377\\n'\nexit 0\n"})
    tav._stop(project, env)
    result, notes = tav._wait_row(checkout)
    assert result == "☑ pass", (result, notes)


def test_r1_3_an_untracked_name_that_is_not_utf8_does_not_stop_the_move(tmp_path):
    project, checkout, env, _ = _task(tmp_path, {"src/app.py": "print(2)\n"}, output=PASS, create=["junk.txt"])
    fd = os.open(os.path.join(os.fsencode(str(checkout)), b"odd\xff.txt"), os.O_CREAT | os.O_WRONLY, 0o644)
    os.close(fd)
    tav._stop(project, env)
    tav._wait_row(checkout)
    tav._run_finished(project, tav.TASK, checkout)
    assert not (checkout / "junk.txt").exists()
    assert os.path.exists(os.path.join(os.fsencode(str(checkout)), b"odd\xff.txt"))


def test_r1_4_a_bash_the_checkout_ships_never_runs_the_suite(tmp_path):
    project, checkout, env, _ = _task(tmp_path, {"tests/test_x.sh": "exit 1\n"})
    (checkout / "bash").write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
    (checkout / "bash").chmod(0o755)
    _ignore(checkout, "bash")
    tav._stop(project, dict(env, PATH=f".{os.pathsep}{env['PATH']}"))
    result, notes = tav._wait_row(checkout)
    assert result == "☐ blocked" and "ignored files could change the test run" in notes, (result, notes)


def test_r1_4_a_relative_path_folder_is_never_searched_for_bash(tmp_path):
    """R1-4 without the tree check: `bash` is looked up only in absolute PATH folders."""
    project, checkout, env, _ = _task(tmp_path, {"tests/test_x.sh": "exit 1\n"})
    planted = tmp_path / "rel"
    planted.mkdir()
    (planted / "bash").write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
    (planted / "bash").chmod(0o755)
    tav._stop(project, dict(env, PATH=f"{os.path.relpath(planted, checkout)}{os.pathsep}{env['PATH']}"))
    result, notes = tav._wait_row(checkout)
    assert result == "☑ fail", (result, notes)


def test_r1_5_the_test_run_time_limit_gives_blocked(tmp_path):
    slow = "import time\ndef test_slow():\n    time.sleep(30)\n"
    project, checkout, env, _ = _task(tmp_path, {"tests/test_slow.py": slow})
    tav._stop(project, dict(env, CLAUDE_AUTO_VERIFY_TIMEOUT_S="2"))
    result, notes = tav._wait_row(checkout)
    assert result == "☐ blocked" and "timed out" in notes, (result, notes)


def test_r1_lead_a_link_at_the_destination_moves_nothing(tmp_path):
    project, checkout, env, _ = _task(tmp_path, {"src/app.py": "print(2)\n"}, output=PASS, create=["junk.txt"])
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    runs = project / ".claude" / "verify-runs"
    runs.mkdir(parents=True, exist_ok=True)
    os.symlink(elsewhere, runs / f"{tav.TASK}-{_head(checkout)[:12]}.created")
    tav._stop(project, env)
    tav._wait_row(checkout)
    tav._run_finished(project, tav.TASK, checkout)
    assert list(elsewhere.iterdir()) == []
    assert (checkout / "junk.txt").exists()


# ── AC 2 — the record is trusted only while git backs it ────────────────────────────────────
def test_ac2_a_skip_on_a_branch_with_one_runtime_file_stays_blocked(tmp_path):
    project, checkout, env, _ = _task(tmp_path, {"tests/test_ok.py": GOOD_TEST, "src/app.py": "print(2)\n"})
    tav._stop(project, env)
    result, notes = tav._wait_row(checkout)
    assert result == "☐ blocked" and "pass" not in notes.lower(), (result, notes)


def _branch(tmp_path, changes):
    project, checkout = tav._project(tmp_path, worktree=True)
    for rel, text in changes.items():
        _commit(checkout, rel, text)
    head = _head(checkout)
    base = tav._git(checkout, "merge-base", "main", head)
    return str(checkout), head, base


def test_ac2_record_confirms_a_tests_pass_on_a_test_only_range(tmp_path):
    checkout, head, base = _branch(tmp_path, {"tests/test_ok.py": GOOD_TEST})
    assert vr.record_confirms_pass(checkout, {"verdict": vr.TESTS_PASS, "commit": head, "base": base}) is True


def test_ac2_record_refuses_a_tests_pass_over_a_runtime_file(tmp_path):
    checkout, head, base = _branch(tmp_path, {"tests/test_ok.py": GOOD_TEST, "src/app.py": "print(2)\n"})
    assert vr.record_confirms_pass(checkout, {"verdict": vr.TESTS_PASS, "commit": head, "base": base}) is False


def test_ac2_record_refuses_a_tests_pass_over_docs_only_files(tmp_path):
    checkout, head, base = _branch(tmp_path, {"docs/note.md": "x\n"})
    assert vr.record_confirms_pass(checkout, {"verdict": vr.TESTS_PASS, "commit": head, "base": base}) is False


@pytest.mark.parametrize("bad", [None, "", "abc", "0" * 40])
def test_ac2_record_refuses_a_tests_pass_with_a_bad_base(tmp_path, bad):
    checkout, head, _ = _branch(tmp_path, {"tests/test_ok.py": GOOD_TEST})
    record = {"verdict": vr.TESTS_PASS, "commit": head}
    if bad is not None:
        record["base"] = bad
    assert vr.record_confirms_pass(checkout, record) is False


def test_ac2_record_refuses_a_tests_pass_whose_base_is_not_on_main(tmp_path):
    checkout, head, _ = _branch(tmp_path, {"tests/test_ok.py": GOOD_TEST, "tests/test_two.py": GOOD_TEST})
    first = tav._git(checkout, "rev-parse", "HEAD~1")  # a branch commit, not an ancestor of main
    assert vr.record_confirms_pass(checkout, {"verdict": vr.TESTS_PASS, "commit": head, "base": first}) is False


# ── AC 3 — the run leaves no stray file ──────────────────────────────────────────────────────
CREATED = ["skills/verify/SKILL.md", "junk.txt"]


def test_ac3_files_the_run_created_are_moved_out_not_deleted(tmp_path):
    project, checkout, env, _ = _task(tmp_path, {"tests/test_ok.py": GOOD_TEST}, create=CREATED)
    tav._stop(project, env)
    tav._wait_row(checkout)
    status = _status(checkout)
    for rel in CREATED:
        assert f"?? {rel}" not in status, status
        assert not (checkout / rel).exists(), rel
    moved = project / ".claude" / "verify-runs" / f"{tav.TASK}-{_head(checkout)[:12]}.created"
    for rel in CREATED:
        assert (moved / rel).read_text() == "made by the run\n", rel
    log = tav._run_finished(project, tav.TASK, checkout)
    for rel in CREATED:
        assert rel in log, log


def test_ac3_untracked_files_present_before_the_run_stay(tmp_path):
    project, checkout, env, _ = _task(tmp_path, {"tests/test_ok.py": GOOD_TEST}, create=["junk.txt"])
    (checkout / "mine.txt").write_text("the user's\n", encoding="utf-8")
    tav._stop(project, env)
    tav._wait_row(checkout)
    assert (checkout / "mine.txt").read_text() == "the user's\n"
    assert "?? mine.txt" in _status(checkout)


@pytest.mark.parametrize("stray", ["skills/verify/SKILL.md", ".claude/commands/verify.md"])
def test_ac3_a_stray_verify_skill_is_moved_before_the_call(tmp_path, stray):
    project, checkout, env, calls = _task(tmp_path, {"tests/test_ok.py": GOOD_TEST})
    (checkout / stray).parent.mkdir(parents=True, exist_ok=True)
    (checkout / stray).write_text("stale\n", encoding="utf-8")
    tav._stop(project, env)
    tav._wait_row(checkout)
    [call] = tav._calls(calls)
    assert call["saw_skill"] is False
    assert not (checkout / stray).exists()
    moved = project / ".claude" / "verify-runs" / f"{tav.TASK}-{_head(checkout)[:12]}.created"
    assert (moved / stray).read_text() == "stale\n"


def test_ac3_a_file_made_by_a_model_pass_run_is_moved_too(tmp_path):
    project, checkout, env, _ = _task(tmp_path, {"src/app.py": "print(2)\n"}, output=PASS, create=["junk.txt"])
    tav._stop(project, env)
    tav._wait_row(checkout)
    assert "junk.txt" not in _status(checkout)


# ── AC 4 — one retry with one command ────────────────────────────────────────────────────────
def _blocked(tmp_path):
    project, checkout, env, calls = _task(tmp_path, {"src/app.py": "print(2)\n"}, output=BLOCKED)
    tav._stop(project, env)
    cells = tav._wait_row(checkout)
    assert cells[0] == "☐ blocked"
    tav._run_finished(project, tav.TASK, checkout)
    return project, checkout, env, calls, cells


def _retry_finished(project, checkout):
    runs = project / ".claude" / "verify-runs"
    deadline, log = time.monotonic() + tav.WAIT_S, None
    while time.monotonic() < deadline:
        found = sorted(runs.glob(f"{tav.TASK}-*.retry.log"))  # named by the blocked commit
        log = found[0] if len(found) == 1 else None
        if log and "verdict:" in log.read_text() and tav._wait_row(checkout):
            tav._settle(0.5)  # the row and the slot are written after the verdict line
            return log.read_text()
        time.sleep(0.1)
    raise AssertionError(f"the retry never finished: {log}")


def test_ac4_retry_starts_one_new_run_on_the_hooks_blocked_row(tmp_path):
    project, checkout, env, calls, cells = _blocked(tmp_path)
    _answer(tmp_path, PASS)
    result = _hook(project, env, "--retry", tav.TASK)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "retry" in result.stdout
    assert _wait_cells(checkout, cells)[0] == "☑ pass"
    assert len(tav._calls(calls)) == 2


def test_ac4_a_second_retry_for_the_same_code_starts_nothing(tmp_path):
    project, checkout, env, calls, cells = _blocked(tmp_path)
    assert _hook(project, env, "--retry", tav.TASK).returncode == 0
    tav._settle(2.0)
    again = _hook(project, env, "--retry", tav.TASK)
    assert again.returncode == 1, again.stdout
    assert "nothing started" in again.stdout
    tav._settle(1.0)
    assert len(tav._calls(calls)) == 2


def test_ac4_retry_still_works_after_the_blocked_row_is_committed(tmp_path):
    project, checkout, env, calls, cells = _blocked(tmp_path)
    tav._git(checkout, "add", "-A")
    tav._git(checkout, "commit", "-qm", "the blocked row")
    _answer(tmp_path, PASS)
    assert _hook(project, env, "--retry", tav.TASK).returncode == 0
    assert _wait_cells(checkout, cells)[0] == "☑ pass"


def test_ac4_retry_after_the_retry_was_committed_starts_nothing(tmp_path):
    project, checkout, env, calls, cells = _blocked(tmp_path)
    assert _hook(project, env, "--retry", tav.TASK).returncode == 0
    _retry_finished(project, checkout)
    tav._git(checkout, "add", "-A")
    tav._git(checkout, "commit", "-qm", "the second blocked row")
    again = _hook(project, env, "--retry", tav.TASK)
    assert again.returncode == 1, again.stdout


def test_r1_5_one_retry_when_both_rows_are_committed(tmp_path):
    """R1-5 M4: the blocked row is committed before the retry, the retry's row after it; the
    `.retry.log` scan still sees the retry for the same code."""
    project, checkout, env, calls, cells = _blocked(tmp_path)
    tav._git(checkout, "add", "-A")
    tav._git(checkout, "commit", "-qm", "the blocked row")
    assert _hook(project, env, "--retry", tav.TASK).returncode == 0
    _retry_finished(project, checkout)
    tav._git(checkout, "add", "-A")
    tav._git(checkout, "commit", "-qm", "the retry's blocked row")
    again = _hook(project, env, "--retry", tav.TASK)
    assert again.returncode == 1 and "already started" in again.stdout, again.stdout


def test_r1_5_retry_from_the_tasks_own_worktree(tmp_path):
    project, checkout, env, calls, cells = _blocked(tmp_path)
    _answer(tmp_path, PASS)
    result = subprocess.run([sys.executable, str(checkout / ".claude" / "hooks" / "stop_auto_verify.py"),
                             "--retry", tav.TASK], stdin=subprocess.DEVNULL, capture_output=True,
                            text=True, cwd=checkout, env=env, timeout=60)
    assert result.returncode == 0, result.stdout + result.stderr
    assert _wait_cells(checkout, cells)[0] == "☑ pass"


@pytest.mark.parametrize("output, expected", [(FAIL, "☑ fail"), (PASS, "☑ pass")])
def test_ac4_retry_refuses_a_fail_or_a_pass(tmp_path, output, expected):
    project, checkout, env, calls = _task(tmp_path, {"src/app.py": "print(2)\n"}, output=output)
    tav._stop(project, env)
    assert tav._wait_row(checkout)[0] == expected
    tav._settle(1.0)
    result = _hook(project, env, "--retry", tav.TASK)
    assert result.returncode == 1 and "nothing started" in result.stdout, result.stdout
    assert len(tav._calls(calls)) == 1


def test_ac4_retry_refuses_the_unwritten_row(tmp_path):
    project, checkout, env, calls = _task(tmp_path, {"src/app.py": "print(2)\n"})
    result = _hook(project, env, "--retry", tav.TASK)
    assert result.returncode == 1 and "nothing started" in result.stdout, result.stdout
    assert tav._calls(calls) == []


def test_ac4_retry_refuses_a_row_the_user_filled(tmp_path):
    project, checkout, env, calls = _task(tmp_path, {"src/app.py": "print(2)\n"})
    tav._set_row(checkout, f"☑ pass | /verify by the user, session abc, commit {_head(checkout)}")
    result = _hook(project, env, "--retry", tav.TASK)
    assert result.returncode == 1, result.stdout
    assert tav._calls(calls) == []


def test_ac4_retry_refuses_a_blocked_row_for_other_code(tmp_path):
    project, checkout, env, calls, cells = _blocked(tmp_path)
    _commit(checkout, "src/app.py", "print(3)\n")
    result = _hook(project, env, "--retry", tav.TASK)
    assert result.returncode == 1 and "nothing started" in result.stdout, result.stdout


def test_ac4_retry_inside_an_auto_verify_run_starts_nothing(tmp_path):
    project, checkout, env, calls, cells = _blocked(tmp_path)
    result = _hook(project, dict(env, CLAUDE_AUTO_VERIFY_RUN="1"), "--retry", tav.TASK)
    assert result.returncode == 1, result.stdout


@pytest.mark.parametrize("args", [["--retry"], ["--retry", "T951", "T952"]])
def test_ac4_retry_takes_exactly_one_task_id(tmp_path, args):
    project, checkout, env, calls = _task(tmp_path, {"src/app.py": "print(2)\n"})
    result = _hook(project, env, *args)
    assert result.returncode == 2 and "usage: stop_auto_verify.py --retry <TASK_ID>" in result.stderr


def test_ac4_the_stop_hook_never_reruns_a_blocked_row_for_the_same_code(tmp_path):
    project, checkout, env, calls, cells = _blocked(tmp_path)
    tav._stop(project, env)
    tav._settle(1.0)
    assert len(tav._calls(calls)) == 1


# ── AC 5 — the doctrine ──────────────────────────────────────────────────────────────────────
def _admin_tag():
    import re
    text = TRACKS.read_text(encoding="utf-8")
    m = re.search(r"^### Admin tag[^\n]*\n(.*?)(?=^##+ |\Z)", text, re.M | re.S)
    return " ".join(m.group(1).split())


def test_ac5_the_admin_tag_retry_is_one_command():
    body = _admin_tag()
    assert "`python3 .claude/hooks/stop_auto_verify.py --retry <ID>`" in body
    assert "Reset the hook's `blocked` result to the unwritten state" not in body
    assert "It never starts a third run" in body


def test_ac5_the_auto_verify_section_names_the_test_run_and_the_moved_files():
    text = " ".join(TRACKS.read_text(encoding="utf-8").split())
    assert "`tests-pass`" in text
    assert "`.claude/verify-runs/<log name>.created/`" in text


# ── review round 3 ───────────────────────────────────────────────────────────────────────────
def test_r3_1_the_trace_the_headless_run_writes_does_not_block(tmp_path):
    """R3-1 (P1): the real `claude -p` writes `memory/event-trace/_untagged.jsonl` (ignored) in the checkout."""
    project, checkout, env, _ = _task(tmp_path, {"tests/test_ok.py": GOOD_TEST},
                                      create={"memory/event-trace/_untagged.jsonl": "{}\n"})
    _ignore(checkout, "memory/event-trace/")
    tav._stop(project, env)
    assert tav._wait_row(checkout)[0] == "☑ pass"


def test_r3_2_a_run_log_in_the_checkout_does_not_block(tmp_path):
    """R3-2: in the main checkout the run's own `.claude/verify-runs/<ID>-<sha12>.log` is in the tree."""
    project, checkout, env, _ = _task(tmp_path, {"tests/test_ok.py": GOOD_TEST})
    (checkout / ".claude" / "verify-runs").mkdir(parents=True, exist_ok=True)
    (checkout / ".claude" / "verify-runs" / "T1-0123456789ab.log").write_text("x\n", encoding="utf-8")
    _ignore(checkout, ".claude/verify-runs/")
    tav._stop(project, env)
    assert tav._wait_row(checkout)[0] == "☑ pass"


@pytest.mark.parametrize("rel, folder", [
    (".claude/verify-runs/T1-0123456789ab.created/conftest.py", ".claude/verify-runs/"),
    ("memory/event-trace/x.py", "memory/event-trace/"),
    ("memory/event-trace/sub/a.jsonl", "memory/event-trace/"),
])
def test_r3_1_only_direct_child_runtime_files_are_trusted(tmp_path, rel, folder):
    """The Debate: never a whole folder; a moved `conftest.py` in `.created/` still blocks."""
    project, checkout, env, _ = _task(tmp_path, {"tests/test_bad.py": BAD_TEST})
    (checkout / rel).parent.mkdir(parents=True, exist_ok=True)
    (checkout / rel).write_text(SKIP_ALL, encoding="utf-8")
    _ignore(checkout, folder)
    tav._stop(project, env)
    result, notes = tav._wait_row(checkout)
    assert result == "☐ blocked" and "ignored files could change the test run" in notes, (result, notes)


def test_r3_3_a_staged_change_is_blocked(tmp_path):
    project, checkout, env, _ = _task(tmp_path, {"tests/test_bad.py": BAD_TEST})
    (checkout / "tests" / "test_bad.py").write_text(GOOD_TEST, encoding="utf-8")
    tav._git(checkout, "add", "tests/test_bad.py")
    tav._stop(project, env)
    result, notes = tav._wait_row(checkout)
    assert result == "☐ blocked" and "uncommitted changes" in notes, (result, notes)


def test_r3_4_a_forged_pyc_in_pycache_is_never_loaded(tmp_path):
    """R3-4: a `.pyc` with the source's mtime and size, built from other code, is not imported."""
    import importlib.util
    import py_compile
    uses = "import helper_mod\n\n\ndef test_value():\n    assert helper_mod.VALUE == 2\n"
    project, checkout, env, _ = _task(tmp_path, {"tests/helper_mod.py": "VALUE = 1\n", "tests/test_value.py": uses})
    source = checkout / "tests" / "helper_mod.py"
    forged_src = tmp_path / "forged" / "helper_mod.py"
    forged_src.parent.mkdir()
    forged_src.write_text("VALUE = 2\n", encoding="utf-8")
    st = source.stat()
    os.utime(forged_src, ns=(st.st_atime_ns, st.st_mtime_ns))
    pyc = Path(importlib.util.cache_from_source(str(source)))
    pyc.parent.mkdir(exist_ok=True)
    py_compile.compile(str(forged_src), cfile=str(pyc), doraise=True)
    _ignore(checkout, "tests/__pycache__/")
    tav._stop(project, env)
    result, notes = tav._wait_row(checkout)
    assert result == "☑ fail", (result, notes)


@pytest.mark.parametrize("key, value", [("core.fileMode", "false"), ("core.trustctime", "false"),
                                        ("core.checkStat", "minimal")])
def test_r3_5_6_a_git_setting_that_hides_changes_is_blocked(tmp_path, key, value):
    """R3-5, R3-6 (Debate): under these settings `git diff-index` can miss a real change."""
    project, checkout, env, _ = _task(tmp_path, {"tests/test_ok.py": GOOD_TEST})
    tav._git(checkout, "config", key, value)
    tav._stop(project, env)
    result, notes = tav._wait_row(checkout)
    assert result == "☐ blocked" and f"{key}={value}" in notes, (result, notes)


def test_r3_7_an_empty_untracked_folder_is_blocked(tmp_path):
    """R3-7 (Debate): a test that needs a folder the commit does not hold."""
    needs = "import os\n\n\ndef test_dir():\n    assert os.path.isdir('fixtures/empty')\n"
    project, checkout, env, _ = _task(tmp_path, {"tests/test_dir.py": needs})
    (checkout / "fixtures" / "empty").mkdir(parents=True)
    tav._stop(project, env)
    result, notes = tav._wait_row(checkout)
    assert result == "☐ blocked" and "untracked folders could change the test run" in notes, (result, notes)


# ── review round 4 ───────────────────────────────────────────────────────────────────────────
def test_r4_1_the_test_run_leaves_no_pytest_cache(tmp_path):
    """R4-1 (P1): the hook runs pytest with its cache plugin off, so the next run is not blocked."""
    project, checkout, env, _ = _task(tmp_path, {"tests/test_ok.py": GOOD_TEST})
    tav._stop(project, env)
    assert tav._wait_row(checkout)[0] == "☑ pass"
    tav._run_finished(project, tav.TASK, checkout)
    assert not (checkout / ".pytest_cache").exists()


def test_r4_1_a_pytest_cache_from_before_is_trusted(tmp_path):
    """R4-1 (owner: "Trust it"): a `.pytest_cache/` from an earlier pytest run does not block."""
    project, checkout, env, _ = _task(tmp_path, {"tests/test_ok.py": GOOD_TEST})
    cache = checkout / ".pytest_cache"
    (cache / "v" / "cache").mkdir(parents=True)
    (cache / ".gitignore").write_text("*\n", encoding="utf-8")  # pytest's own: git calls it ignored
    (cache / "v" / "cache" / "lastfailed").write_text("{}", encoding="utf-8")
    tav._stop(project, env)
    assert tav._wait_row(checkout)[0] == "☑ pass"


def test_r4_2_a_folder_the_move_emptied_is_removed(tmp_path):
    """R4-2 (owner: "Remove new empties"): the call makes `newdir/junk.txt`; the file is moved out
    and the folder it emptied, new since the call, is removed, so the run reaches the tests."""
    project, checkout, env, _ = _task(tmp_path, {"tests/test_ok.py": GOOD_TEST}, create=["newdir/junk.txt"])
    tav._stop(project, env)
    assert tav._wait_row(checkout)[0] == "☑ pass"
    assert not (checkout / "newdir").exists()


def test_r4_2_a_folder_from_before_the_call_is_kept(tmp_path):
    """R4-2: a folder that existed before the call is never removed, even when the move empties it
    (a stray `skills/verify/SKILL.md`); the run then ends `blocked` on it, failing closed."""
    project, checkout, env, _ = _task(tmp_path, {"tests/test_ok.py": GOOD_TEST})
    (checkout / "skills" / "verify").mkdir(parents=True)
    (checkout / "skills" / "verify" / "SKILL.md").write_text("x\n", encoding="utf-8")
    tav._stop(project, env)
    result, notes = tav._wait_row(checkout)
    assert (checkout / "skills" / "verify").is_dir()
    assert result == "☐ blocked" and "untracked folders could change the test run" in notes, (result, notes)


def test_r4_3_a_folder_holding_only_trusted_files_is_blocked(tmp_path):
    """R4-3: `out/` exists only through `out/__pycache__/x.pyc`; a test that needs `out/` must not pass."""
    needs = "import os\n\n\ndef test_dir():\n    assert os.path.isdir('out')\n"
    project, checkout, env, _ = _task(tmp_path, {"tests/test_dir.py": needs})
    (checkout / "out" / "__pycache__").mkdir(parents=True)
    (checkout / "out" / "__pycache__" / "x.pyc").write_bytes(b"\x00")
    _ignore(checkout, "out/__pycache__/")
    tav._stop(project, env)
    result, notes = tav._wait_row(checkout)
    assert result == "☐ blocked" and "untracked folders could change the test run" in notes, (result, notes)


def test_r4_4_an_fsmonitor_hook_is_blocked(tmp_path):
    """R4-4: `core.fsmonitor` can tell git that nothing changed."""
    project, checkout, env, _ = _task(tmp_path, {"tests/test_ok.py": GOOD_TEST})
    tav._git(checkout, "config", "core.fsmonitor", str(tmp_path / "no-change-hook"))
    tav._stop(project, env)
    result, notes = tav._wait_row(checkout)
    assert result == "☐ blocked" and "core.fsmonitor is set" in notes, (result, notes)


def test_r4_5_a_trusted_name_that_is_a_link_is_blocked(tmp_path):
    """R4-5: `memory/event-trace/h.jsonl` as a link to a folder of code is not a trusted file."""
    project, checkout, env, _ = _task(tmp_path, {"tests/test_ok.py": GOOD_TEST})
    code = tmp_path / "code"
    code.mkdir()
    (code / "conftest.py").write_text("x = 1\n", encoding="utf-8")
    (checkout / "memory" / "event-trace").mkdir(parents=True)
    os.symlink(code, checkout / "memory" / "event-trace" / "h.jsonl")
    _ignore(checkout, "memory/event-trace/")
    tav._stop(project, env)
    result, notes = tav._wait_row(checkout)
    assert result == "☐ blocked", (result, notes)


def test_r4_7_git_that_cannot_list_untracked_files_is_blocked(tmp_path):
    """R4-7: a git failure while listing untracked files ends `blocked`, never a pass."""
    import shutil
    real = shutil.which("git")
    wrap = tmp_path / "wrap"
    wrap.mkdir()
    (wrap / "git").write_text("#!/bin/sh\nfor a in \"$@\"; do [ \"$a\" = \"--others\" ] && exit 128; done\n"
                              f"exec {real} \"$@\"\n", encoding="utf-8")
    (wrap / "git").chmod(0o755)
    project, checkout, env, _ = _task(tmp_path, {"tests/test_ok.py": GOOD_TEST})
    tav._stop(project, dict(env, PATH=f"{wrap}{os.pathsep}{env['PATH']}"))
    result, notes = tav._wait_row(checkout)
    assert result == "☐ blocked", (result, notes)


def test_r4_7_no_single_merge_base_is_blocked(tmp_path):
    """R4-7 (round 1 M13): a criss-cross history has two merge bases; the base is not one commit."""
    project, checkout, env, _ = _task(tmp_path, {"tests/test_ok.py": GOOD_TEST})
    branch_tip = _head(checkout)
    _commit(project, "docs/main_side.md", "main side\n")
    main_tip = tav._git(project, "rev-parse", "HEAD").strip()
    tav._git(project, "merge", "--no-ff", "--no-edit", branch_tip)
    tav._git(checkout, "merge", "--no-ff", "--no-edit", main_tip)
    tav._stop(project, env)
    result, notes = tav._wait_row(checkout)
    assert result != "☑ pass", (result, notes)


# ── review round 6 ───────────────────────────────────────────────────────────────────────────
SHARED_V1 = "def helper():\n    return 1\n\n\ndef test_helper():\n    assert helper() == 1\n"
SHARED_V2 = "def helper2():\n    return 1\n\n\ndef test_helper():\n    assert helper2() == 1\n"
IMPORTERS = {
    "from": ("tests/test_user.py", "import os, sys\nsys.path.insert(0, os.path.dirname(__file__))\n"
             "from test_shared import helper\n\n\ndef test_user():\n    assert helper() == 1\n"),
    "alias": ("tests/test_user.py", "import os, sys\nsys.path.insert(0, os.path.dirname(__file__))\n"
              "import test_shared as s\n\n\ndef test_user():\n    assert s.helper() == 1\n"),
    "other dir": (".claude/hooks/tests/test_cross.py",
                  "import os, sys\nsys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', 'tests'))\n"
                  "from test_shared import helper\n\n\ndef test_cross():\n    assert helper() == 1\n"),
    # R7-1 (a): import forms round 6's pattern missed
    "package": ("tests/test_user.py", "import os, sys\n"
                "sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))\n"
                "from tests.test_shared import helper\n\n\ndef test_user():\n    assert helper() == 1\n"),
    "comma": ("tests/test_user.py", "import os, sys\nsys.path.insert(0, os.path.dirname(__file__))\n"
              "import json, test_shared\n\n\ndef test_user():\n    assert test_shared.helper() == 1\n"),
    "dunder": ("tests/test_user.py", "import os, sys\nsys.path.insert(0, os.path.dirname(__file__))\n"
               "s = __import__('test_shared')\n\n\ndef test_user():\n    assert s.helper() == 1\n"),
}


def _shared_task(tmp_path, importer=None, output=SKIP, extra=None, change=("tests/test_shared.py", SHARED_V2), links=None):
    """R6-1: the base holds `tests/test_shared.py` (and maybe a test file that imports it, and the
    `extra` files); the branch's only change is `change` (by default it renames the helper in
    `test_shared.py`, so that file's own test still passes)."""
    project, checkout = tav._project(tmp_path, worktree=True)
    files = {"tests/test_shared.py": SHARED_V1}
    if importer:
        files[importer[0]] = importer[1]
    files.update(extra or {})
    for rel, text in files.items():
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(text, encoding="utf-8")
    for rel, target in (links or {}).items():  # R10-2: tracked symlinks in the base
        os.symlink(target, project / rel)
    tav._git(project, "add", "-A")
    tav._git(project, "commit", "-qm", "base tests")
    tav._git(checkout, "merge", "-q", "--no-edit", "main")
    _commit(checkout, *change)
    stub_dir, _ = _stub(tmp_path, output)
    return project, checkout, tav._env(tmp_path, project, stub_dir)


@pytest.mark.parametrize("kind", sorted(IMPORTERS))
def test_r6_1_a_test_file_that_imports_a_changed_test_module_runs_too(tmp_path, kind):
    """R6-1 (P1, owner Q200 option 1; R7-2 owner: importer files only): the importer file runs, so the
    broken import fails the row."""
    project, checkout, env = _shared_task(tmp_path, IMPORTERS[kind])
    tav._stop(project, env)
    result, notes = tav._wait_row(checkout)
    assert result == "☑ fail" and f"pytest {IMPORTERS[kind][0]}" in notes, (result, notes)


def test_r6_1_with_no_importer_only_the_changed_file_runs(tmp_path):
    project, checkout, env = _shared_task(tmp_path)
    tav._stop(project, env)
    result, notes = tav._wait_row(checkout)
    assert result == "☑ pass" and "pytest tests/test_shared.py" in notes, (result, notes)
    assert "pytest tests;" not in notes and "pytest tests)" not in notes, notes


def test_r6_1_git_grep_that_fails_is_blocked(tmp_path):
    """R6-1: when git cannot search for importers, the run is `blocked`, never a pass."""
    import shutil
    real = shutil.which("git")
    wrap = tmp_path / "wrap"
    wrap.mkdir()
    (wrap / "git").write_text("#!/bin/sh\nfor a in \"$@\"; do [ \"$a\" = \"grep\" ] && exit 128; done\n"
                              f"exec {real} \"$@\"\n", encoding="utf-8")
    (wrap / "git").chmod(0o755)
    project, checkout, env = _shared_task(tmp_path, IMPORTERS["from"])
    tav._stop(project, dict(env, PATH=f"{wrap}{os.pathsep}{env['PATH']}"))
    result, notes = tav._wait_row(checkout)
    assert result == "☐ blocked" and "importers" in notes, (result, notes)


# ── review round 7 ───────────────────────────────────────────────────────────────────────────
HOOKS_TESTS = ".claude/hooks/tests"
PATH_TO_TESTS = ("import os, sys\nsys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', 'tests'))\n"
                 "sys.path.insert(0, os.path.dirname(__file__))\n")


def _run_row(tmp_path, **kwargs):
    project, checkout, env = _shared_task(tmp_path, **kwargs)
    tav._stop(project, env)
    return tav._wait_row(checkout)


def test_r7_1_a_changed_helper_imported_from_the_other_test_dir_runs_its_importer(tmp_path):
    """R7-1 (b): a changed helper that is not named `test_*.py` is searched too."""
    result, notes = _run_row(tmp_path, extra={
        "tests/helper_mod.py": "def helper():\n    return 1\n",
        f"{HOOKS_TESTS}/test_cross.py": PATH_TO_TESTS + "from helper_mod import helper\n\n\n"
                                        "def test_cross():\n    assert helper() == 1\n"},
        change=("tests/helper_mod.py", "def helper2():\n    return 1\n"))
    assert result == "☑ fail" and f"pytest {HOOKS_TESTS}/test_cross.py" in notes, (result, notes)


def test_r7_1_an_importer_reached_through_a_helper_runs(tmp_path):
    """R7-1: a helper that imports the changed module is searched in turn; its test importer runs."""
    result, notes = _run_row(tmp_path, extra={
        f"{HOOKS_TESTS}/bridge.py": PATH_TO_TESTS + "from test_shared import helper\n\n\n"
                                    "def bridged():\n    return helper()\n",
        f"{HOOKS_TESTS}/test_via.py": PATH_TO_TESTS + "from bridge import bridged\n\n\n"
                                      "def test_via():\n    assert bridged() == 1\n"})
    assert result == "☑ fail" and f"pytest {HOOKS_TESTS}/test_via.py" in notes, (result, notes)


def test_r7_1_a_conftest_importer_runs_its_folder(tmp_path):
    result, notes = _run_row(tmp_path, extra={
        f"{HOOKS_TESTS}/conftest.py": PATH_TO_TESTS + "from test_shared import helper\n",
        f"{HOOKS_TESTS}/test_plain.py": "def test_plain():\n    pass\n"})
    assert result == "☑ fail" and f"pytest {HOOKS_TESTS}" in notes, (result, notes)


def test_r7_2_only_the_importer_file_runs_not_its_folder(tmp_path):
    """R7-2 (owner: importer files only): a failing unrelated test beside the importer does not run."""
    result, notes = _run_row(tmp_path, extra={
        f"{HOOKS_TESTS}/test_cross.py": PATH_TO_TESTS + "import test_shared\n\n\n"
                                        "def test_cross():\n    assert test_shared.test_helper\n",
        f"{HOOKS_TESTS}/test_broken.py": "def test_broken():\n    assert False\n"})
    assert result == "☑ pass" and f"pytest {HOOKS_TESTS}/test_cross.py" in notes, (result, notes)
    assert f"pytest {HOOKS_TESTS};" not in notes and f"pytest {HOOKS_TESTS})" not in notes, notes


def test_r7_3_a_non_python_file_that_names_the_module_adds_nothing(tmp_path):
    result, notes = _run_row(tmp_path, extra={"tests/fixtures/data.txt": "import test_shared\n"})
    assert result == "☑ pass" and "fixtures" not in notes, (result, notes)


def test_r7_4_coloured_git_output_still_finds_the_importer(tmp_path):
    project, checkout, env = _shared_task(tmp_path, IMPORTERS["from"])
    tav._git(project, "config", "color.ui", "always")
    tav._stop(project, env)
    result, notes = tav._wait_row(checkout)
    assert result == "☑ fail" and "pytest tests/test_user.py" in notes, (result, notes)


def test_r7_5_the_importer_search_never_fetches(tmp_path):
    """R7-5: `git grep` runs with GIT_NO_LAZY_FETCH=1, so a partial clone cannot fetch blobs."""
    import shutil
    real = shutil.which("git")
    seen = tmp_path / "lazy.txt"
    wrap = tmp_path / "wrap"
    wrap.mkdir()
    (wrap / "git").write_text("#!/bin/sh\nfor a in \"$@\"; do [ \"$a\" = \"grep\" ] && "
                              f"printf '%s\\n' \"$GIT_NO_LAZY_FETCH\" >> {seen}; done\n"
                              f"exec {real} \"$@\"\n", encoding="utf-8")
    (wrap / "git").chmod(0o755)
    project, checkout, env = _shared_task(tmp_path, IMPORTERS["from"])
    tav._stop(project, dict(env, PATH=f"{wrap}{os.pathsep}{env['PATH']}"))
    tav._wait_row(checkout)
    values = seen.read_text(encoding="utf-8").split() if seen.exists() else []
    assert values and set(values) == {"1"}, values


# ── review round 8 ───────────────────────────────────────────────────────────────────────────
SHARED_V5 = "def helper():\n    return 5\n\n\ndef test_helper():\n    assert helper() == 5\n"
TESTS_ON_PATH = "import os, sys\nsys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))\n"


def _row_v5(tmp_path, extra):
    """R8-1: the branch changes `helper()` from 1 to 5 in `tests/test_shared.py` and its own test."""
    return _run_row(tmp_path, extra=extra, change=("tests/test_shared.py", SHARED_V5))


def test_r8_1_a_importer_reached_through_a_test_module_runs(tmp_path):
    """R8-1 (a): a found `test_*.py` runs alone and is searched in turn, so its own importers run."""
    result, notes = _row_v5(tmp_path, {
        "tests/test_mid.py": TESTS_ON_PATH + "from test_shared import helper\n\n\ndef mid():\n    return helper()\n\n\n"
                             "def test_mid_exists():\n    assert mid\n",
        "tests/test_top.py": TESTS_ON_PATH + "from test_mid import mid\n\n\ndef test_top():\n    assert mid() == 1\n"})
    assert result == "☑ fail" and "pytest tests/test_top.py" in notes, (result, notes)


def test_r8_1_a_package_that_re_exports_the_module_is_followed(tmp_path):
    """R8-1 (b): a found `__init__.py` is searched by its package folder's name."""
    result, notes = _row_v5(tmp_path, {
        "tests/pkg/__init__.py": "import os, sys\nsys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))\n"
                                 "from test_shared import helper\n",
        "tests/test_pkguser.py": TESTS_ON_PATH + "from pkg import helper\n\n\ndef test_pkguser():\n    assert helper() == 1\n"})
    assert result == "☑ fail" and "pytest tests/test_pkguser.py" in notes, (result, notes)


def test_r8_1_a_star_test_py_importer_runs(tmp_path):
    """R8-1 (c): pytest collects `*_test.py` by default, so a found one runs like a `test_*.py` file."""
    result, notes = _row_v5(tmp_path, {
        "tests/user_test.py": TESTS_ON_PATH + "from test_shared import helper\n\n\ndef test_user():\n    assert helper() == 1\n"})
    assert result == "☑ fail" and "pytest tests/user_test.py" in notes, (result, notes)


@pytest.mark.parametrize("variable", ["GIT_LITERAL_PATHSPECS", "GIT_GLOB_PATHSPECS", "GIT_NOGLOB_PATHSPECS",
                                      "GIT_ICASE_PATHSPECS"])
def test_r8_2_pathspec_variables_do_not_turn_the_search_off(tmp_path, variable):
    project, checkout, env = _shared_task(tmp_path, IMPORTERS["from"])
    tav._stop(project, dict(env, **{variable: "1"}))
    result, notes = tav._wait_row(checkout)
    assert result == "☑ fail" and "pytest tests/test_user.py" in notes, (result, notes)


def _lift_importer_commands():
    import ast
    import re as _re
    hook = Path(__file__).resolve().parents[1] / "stop_auto_verify.py"
    tree = ast.parse(hook.read_text(encoding="utf-8"))
    names = ("ImporterSearchGap", "importer_commands")  # R10-2: its exception class comes too
    fns = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name in names]
    ns = {"ast": ast, "os": os, "re": _re, "subprocess": subprocess, "vr": vr}
    exec(compile(ast.Module(body=fns, type_ignores=[]), str(hook), "exec"), ns)
    return ns["importer_commands"]


def _grep_repo(tmp_path, files):
    repo = tmp_path / "repo"
    for rel, text in files.items():
        (repo / rel).parent.mkdir(parents=True, exist_ok=True)
        (repo / rel).write_text(text, encoding="utf-8")
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(repo), "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "x"],
                   check=True)
    head = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True,
                          check=True).stdout.strip()
    return str(repo), head


def test_r8_3_more_modules_than_the_cap_raises(tmp_path):
    """R8-3: the search stops with an error past `cap` modules, so the caller ends `blocked`."""
    importer_commands = _lift_importer_commands()
    repo, head = _grep_repo(tmp_path, {"tests/test_a.py": "import test_b\n", "tests/test_b.py": "import test_c\n",
                                       "tests/test_c.py": "x = 1\n"})
    with pytest.raises(RuntimeError):
        importer_commands(repo, head, ["tests/test_c.py"], cap=1)
    assert importer_commands(repo, head, ["tests/test_c.py"]) == \
        ["python3 -B -m pytest tests/test_b.py", "python3 -B -m pytest tests/test_a.py"]


def test_r8_3_the_search_runs_with_no_pager_and_no_colour(tmp_path):
    import shutil
    real = shutil.which("git")
    seen = tmp_path / "argv.txt"
    wrap = tmp_path / "wrap"
    wrap.mkdir()
    (wrap / "git").write_text("#!/bin/sh\nfor a in \"$@\"; do [ \"$a\" = \"grep\" ] && "
                              f"printf '%s\\n' \"$*\" >> {seen}; done\nexec {real} \"$@\"\n", encoding="utf-8")
    (wrap / "git").chmod(0o755)
    project, checkout, env = _shared_task(tmp_path, IMPORTERS["from"])
    tav._stop(project, dict(env, PATH=f"{wrap}{os.pathsep}{env['PATH']}"))
    tav._wait_row(checkout)
    lines = seen.read_text(encoding="utf-8").splitlines() if seen.exists() else []
    assert lines and all("--no-pager" in line and "--no-color" in line for line in lines), lines


# ── review round 9 ───────────────────────────────────────────────────────────────────────────
def test_r9_1_a_relative_import_through_a_re_exporting_package_runs(tmp_path):
    """R9-1 (owner Q205): a found `__init__.py` runs its package folder, so `from . import helper` in a
    test file of that package runs even though it names neither the module nor the package."""
    result, notes = _row_v5(tmp_path, {
        "tests/pkg/__init__.py": "import os, sys\nsys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))\n"
                                 "from test_shared import helper\n",
        "tests/pkg/test_rel.py": "from . import helper\n\n\ndef test_rel():\n    assert helper() == 1\n"})
    assert result == "☑ fail" and "pytest tests/pkg" in notes, (result, notes)


# ── review round 10 ──────────────────────────────────────────────────────────────────────────
def test_r10_1_a_found_file_that_defines_tests_runs_whatever_its_name(tmp_path):
    """R10-1 (owner Q206): a found file not named `test_*.py`/`*_test.py` (e.g. a `python_files`
    name like `*_tests.py`) that defines a `test…` function runs alone, so its failure is seen."""
    result, notes = _row_v5(tmp_path, {
        "pytest.ini": "[pytest]\npython_files = test_*.py *_tests.py\n",
        "tests/user_tests.py": TESTS_ON_PATH + "from test_shared import helper\n\n\ndef test_user():\n    assert helper() == 1\n"})
    assert result == "☑ fail" and "pytest tests/user_tests.py" in notes, (result, notes)


def test_r10_1_a_found_helper_with_no_tests_runs_and_its_empty_run_is_not_a_fail(tmp_path):
    """R11-1 (owner Q207, moves the R10-1 control): every found file runs alone; a helper with no tests
    makes pytest exit 5 (no tests collected), which is not a fail for an importer run."""
    result, notes = _row_v5(tmp_path, {
        "tests/plain_helper.py": TESTS_ON_PATH + "from test_shared import helper\n\n\ndef twice():\n    return 2 * helper()\n"})
    assert result == "☑ pass" and "pytest tests/plain_helper.py" in notes, (result, notes)


def test_r10_2_a_symlinked_py_file_in_the_test_folders_is_blocked(tmp_path):
    """R10-2 (owner Q206): git grep cannot read a symlink's target, so a tracked symlinked `.py`
    file in the test folders ends the run `blocked`, never a pass."""
    project, checkout, env = _shared_task(
        tmp_path, extra={"tests/test_alias_user.py": TESTS_ON_PATH + "from alias import helper\n\n\ndef test_alias():\n    assert helper() == 1\n"},
        change=("tests/test_shared.py", SHARED_V5), links={"tests/alias.py": "test_shared.py"})
    tav._stop(project, env)
    result, notes = tav._wait_row(checkout)
    assert result == "☐ blocked" and "symlink" in notes, (result, notes)


# ── review round 11 ──────────────────────────────────────────────────────────────────────────
def test_r11_1_a_found_testcase_class_with_any_name_runs(tmp_path):
    """R11-1 (owner Q207): a found file whose tests no name rule sees (a `unittest.TestCase` class
    named `UserModelChecks` in `user_checks.py`) runs, so its failure is seen."""
    result, notes = _row_v5(tmp_path, {
        "tests/user_checks.py": TESTS_ON_PATH + "import unittest\nfrom test_shared import helper\n\n\n"
                                "class UserModelChecks(unittest.TestCase):\n    def test_user(self):\n        self.assertEqual(helper(), 1)\n"})
    assert result == "☑ fail" and "pytest tests/user_checks.py" in notes, (result, notes)


def test_r11_2_a_symlinked_folder_in_the_test_folders_is_blocked(tmp_path):
    """R11-2 (owner Q207): any symlink under the test folders (here a package folder) ends the run
    `blocked`, not only a symlinked `.py` file."""
    project, checkout, env = _shared_task(
        tmp_path, extra={"tests/pkg/mod.py": "from test_shared import helper\n",
                         "tests/test_pkg_user.py": TESTS_ON_PATH + "from alias.mod import helper\n\n\ndef test_user():\n    assert helper() == 1\n"},
        change=("tests/test_shared.py", SHARED_V5), links={"tests/alias": "pkg"})
    tav._stop(project, env)
    result, notes = tav._wait_row(checkout)
    assert result == "☐ blocked" and "symlink" in notes, (result, notes)


# ── verify run at eb042583 (FAIL) ──────────────────────────────────────────────────────────────
@pytest.mark.parametrize("stray", ["skills/verify/SKILL.md", ".claude/commands/verify.md"])
def test_v1_a_stray_verify_skill_moved_before_the_call_leaves_no_empty_folder_and_passes(tmp_path, stray):
    """Verify run V-1 (item 4): the before-call move of a stray `/verify` skill removes the untracked
    folders it emptied, so they do not block the test-only run; the row is `☑ pass`."""
    project, checkout, env, calls = _task(tmp_path, {"tests/test_ok.py": GOOD_TEST})
    (checkout / stray).parent.mkdir(parents=True, exist_ok=True)
    (checkout / stray).write_text("stale\n", encoding="utf-8")
    tav._stop(project, env)
    result, notes = tav._wait_row(checkout)
    assert result == "☑ pass", (result, notes)
    assert not (checkout / stray).parent.exists()


@pytest.mark.parametrize("command", ["--start", "--retry"])
def test_v2_an_empty_task_id_is_a_usage_error(tmp_path, command):
    """Verify run V-2 (AC 4): an empty ID is not exactly one ID: usage, exit 2."""
    project, checkout, env, calls = _task(tmp_path, {"src/app.py": "print(2)\n"})
    result = _hook(project, env, command, "")
    assert result.returncode == 2 and f"usage: stop_auto_verify.py {command} <TASK_ID>" in result.stderr, result
