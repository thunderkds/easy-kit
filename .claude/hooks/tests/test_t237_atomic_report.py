"""T237: the verify hook replaces a report in one step, so a reader never sees a cut file.

`open(path, "w")` empties the file before it writes. A reader in that gap (a test that polls the
`verify` row, or the merge gate) sees an empty or half file.
"""
import os
import stat
from pathlib import Path

import pytest

HOOK = Path(__file__).resolve().parents[1] / "stop_auto_verify.py"
TASK = "T900"
REVIEW = (
    "# TASK_REVIEW\n\n## Auto decisions\n\nMode: auto\n"
    "Not done: merge (yours); auto verify: running (T182)\n\n## Evidence\n\n"
    "| Check | Result | Notes |\n|---|---|---|\n| verify | ☐ pass / ☐ fail / ☐ N/A | |\n"
)
MINIMAL = (
    "# Log\n\n## T900 — x · minimal\n\n**Asked:** x\n**Checked:**\n- New test: x\n"
    "**Not done:** merge (yours); auto verify: running (T182)\n"
)


def _hook():
    source = HOOK.read_text(encoding="utf-8").rstrip()
    assert source.endswith("\nmain()")
    namespace = {"__file__": str(HOOK), "__name__": "stop_auto_verify_under_test"}
    exec(compile(source[: -len("main()")], str(HOOK), "exec"), namespace)
    return namespace


def _writers(hook):
    return {
        "row": (REVIEW, lambda p: hook["write_row"](p, TASK, ("☑ pass", "notes"))),
        "line": (MINIMAL, lambda p: hook["write_verify_line"](p, TASK, "verify: ☑ pass — notes")),
        "slot": (REVIEW, lambda p: hook["write_slot"](p, TASK, False, "auto verify: ☑ pass")),
    }


@pytest.mark.parametrize("writer", ["row", "line", "slot"])
def test_t237_a_failed_write_keeps_the_old_report_and_leaves_no_file(tmp_path, monkeypatch, writer):
    text, write = _writers(_hook())[writer]
    report = tmp_path / "report.md"
    report.write_text(text, encoding="utf-8")

    def boom(*_args, **_kwargs):
        raise OSError("disk full")

    monkeypatch.setattr(os, "replace", boom)
    with pytest.raises(OSError, match="disk full"):
        write(str(report))
    assert report.read_text(encoding="utf-8") == text
    assert os.listdir(tmp_path) == ["report.md"]


@pytest.mark.parametrize("writer", ["row", "line", "slot"])
def test_t237_a_write_swaps_a_whole_new_file_in_and_keeps_the_mode(tmp_path, writer):
    text, write = _writers(_hook())[writer]
    report = tmp_path / "report.md"
    report.write_text(text, encoding="utf-8")
    report.chmod(0o640)
    with open(report, encoding="utf-8") as old_reader:
        write(str(report))
        assert old_reader.read() == text, "the old file was emptied or edited in place"
    assert report.read_text(encoding="utf-8") != text
    assert "☑ pass" in report.read_text(encoding="utf-8")
    assert stat.S_IMODE(report.stat().st_mode) == 0o640
    assert os.listdir(tmp_path) == ["report.md"]


@pytest.mark.parametrize("writer", ["row", "line", "slot"])
def test_t237_a_symlinked_report_is_replaced_not_written_through(tmp_path, writer):
    """T404: T402's rule (`tasks/TASK_GUIDE_T402.md` AC 4, as `session_start_resume_mark.py`): the
    swap replaces a link at the report path and never writes into its target."""
    text, write = _writers(_hook())[writer]
    real = tmp_path / "real.md"
    real.write_text(text, encoding="utf-8")
    link = tmp_path / "report.md"
    link.symlink_to(real)
    write(str(link))
    assert not link.is_symlink()
    assert "☑ pass" in link.read_text(encoding="utf-8")
    assert real.read_text(encoding="utf-8") == text
