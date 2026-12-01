"""T402 (folded into T404): the auto verify hook swaps a report in one step.

`open(path, "w")` empties the file before it writes. A reader in that gap (a test poll, the merge
gate, a session) sees a review file with no `verify` row. `write_row` and `write_verify_line` now
write a temp file in the same folder and `os.replace` it over the report.
"""
import os
import threading
from pathlib import Path

import pytest

HOOK = Path(__file__).resolve().parents[1] / "stop_auto_verify.py"
TASK = "T900"
REVIEW = (
    "# TASK_REVIEW\n\n## Evidence\n\n"
    "| Check | Result | Notes |\n|---|---|---|\n| verify | ☐ pass / ☐ fail / ☐ N/A | |\n"
)
MINIMAL = (
    "# Log\n\n## T900 — x · minimal\n\n**Asked:** x\n**Checked:**\n- New test: x\n"
    "**Not done:** merge (yours)\n"
)


def _hook():
    source = HOOK.read_text(encoding="utf-8").rstrip()
    assert source.endswith("\nmain()")
    namespace = {"__file__": str(HOOK), "__name__": "stop_auto_verify_under_test"}
    exec(compile(source[: -len("main()")], str(HOOK), "exec"), namespace)
    return namespace


def _writers(hook):
    return {
        "row": (REVIEW, "| verify |",
                lambda p: hook["write_row"](p, TASK, ("☑ pass", "auto"))),
        "line": (MINIMAL, "New test: x",
                 lambda p: hook["write_verify_line"](p, TASK, "verify: ☑ pass — auto")),
    }


@pytest.mark.parametrize("kind", ["row", "line"])
def test_t402_ac1_ac2_the_report_is_replaced_from_a_temp_file_in_its_folder(kind, tmp_path,
                                                                             monkeypatch):
    hook = _hook()
    text, _, write = _writers(hook)[kind]
    report = tmp_path / "report.md"
    report.write_text(text, encoding="utf-8")
    calls = []
    real_replace = os.replace

    def spy(src, dst):
        calls.append((str(src), str(dst)))
        real_replace(src, dst)

    monkeypatch.setattr(hook["os"], "replace", spy)
    write(str(report))
    assert len(calls) == 1
    assert os.path.dirname(calls[0][0]) == str(tmp_path)
    assert calls[0][1] == str(report)
    assert "☑ pass" in report.read_text(encoding="utf-8")
    assert os.listdir(tmp_path) == ["report.md"]


@pytest.mark.parametrize("kind", ["row", "line"])
def test_t402_ac3_a_reader_never_sees_the_report_without_its_line(kind, tmp_path):
    text, marker, write = _writers(_hook())[kind]
    report = tmp_path / "report.md"
    report.write_text(text, encoding="utf-8")
    reset = tmp_path.parent / f"{tmp_path.name}-reset.md"
    done = threading.Event()
    torn = []

    def reader():
        while not done.is_set():
            try:
                seen = report.read_text(encoding="utf-8")
            except FileNotFoundError:
                torn.append("<missing>")
                continue
            if marker not in seen:
                torn.append(seen)

    thread = threading.Thread(target=reader)
    thread.start()
    try:
        for _ in range(200):
            reset.write_text(text, encoding="utf-8")  # an unticked line again, swapped in whole,
            os.replace(reset, report)                  # so each write runs and the reset tears nothing
            write(str(report))
    finally:
        done.set()
        thread.join()
    assert torn == []


@pytest.mark.parametrize("kind", ["row", "line"])
def test_t402_ac4_a_symlink_is_replaced_not_written_through(kind, tmp_path):
    text, _, write = _writers(_hook())[kind]
    target = tmp_path / "elsewhere.md"
    target.write_text(text, encoding="utf-8")
    link = tmp_path / "report.md"
    link.symlink_to(target)
    write(str(link))
    assert not link.is_symlink()
    assert "☑ pass" in link.read_text(encoding="utf-8")
    assert target.read_text(encoding="utf-8") == text


@pytest.mark.parametrize("kind", ["row", "line"])
def test_t402_ac4_a_failed_write_keeps_the_old_file_and_leaves_no_temp(kind, tmp_path,
                                                                      monkeypatch):
    hook = _hook()
    text, _, write = _writers(hook)[kind]
    report = tmp_path / "report.md"
    report.write_text(text, encoding="utf-8")

    def boom(src, dst):
        raise OSError("disk full")

    monkeypatch.setattr(hook["os"], "replace", boom)
    with pytest.raises(OSError):
        write(str(report))
    assert report.read_text(encoding="utf-8") == text
    assert os.listdir(tmp_path) == ["report.md"]


@pytest.mark.parametrize("kind", ["row", "line"])
def test_t402_ac5_the_text_written_is_the_same_as_the_in_place_write(kind, tmp_path):
    hook = _hook()
    text, _, write = _writers(hook)[kind]
    report = tmp_path / "report.md"
    report.write_text(text, encoding="utf-8")
    write(str(report))
    after = report.read_text(encoding="utf-8")
    if kind == "row":
        assert after == text.replace("| verify | ☐ pass / ☐ fail / ☐ N/A | |", "| verify | ☑ pass | auto |")
    else:
        assert after == text.replace("- New test: x\n", "- New test: x\n- verify: ☑ pass — auto\n")
