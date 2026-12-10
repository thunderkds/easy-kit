"""T411 — `board_sync.py push status` in local board mode moves the row, fails loudly, knows `closed`.

  AC1 — the five states move the row (and only it) to the top of its section; `[board] moved`
  AC2 — checkbox follows `render.CHECKBOX`; the rest of the row and file are byte-identical
  AC3 — unknown state: exit 2, the allowed states named, file unchanged (local and online)
  AC4 — unknown ID (bad pattern or no row): non-zero, named, file unchanged
  AC5 — online `closed` maps to `Canceled` or the `status_map` name; not git-owned
  AC6 — a row already in the target section: exit 0, file unchanged
  AC7 — no board file, a missing heading, or 2+ rows: non-zero, file unchanged
  AC8 — local `done` keeps Gate 5: refused with the gaps unless the evidence check passes

Run with: python3 -m pytest tests/test_t411_board_push_local.py -v
"""
import importlib.util
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
LIB = ROOT / ".claude" / "hooks" / "lib"
SCRIPT = ROOT / "scripts" / "board_sync.py"

sys.path.insert(0, str(LIB))
from board.base import Task  # noqa: E402
from board.fake import FakeBoard  # noqa: E402

BOARD = (
    "# PROJECT_KANBAN.md\n"
    "**Last updated**: 2026-12-01\n"
    "\n"
    "## Board\n"
    "\n"
    "### Todo\n"
    "- [ ] **T1** — first task | C1 | Track: extended\n"
    "- [ ] **T11** — another | C1\n"
    "\n"
    "### In Progress\n"
    "- [ ] **T2** — second | C1\n"
    "\n"
    "### In Progress (blocked)\n"
    "- [ ] **T3** — blocked one | C1\n"
    "\n"
    "### Ready for Review\n"
    "\n"
    "### Done\n"
    "- [x] **T4** — done one | C1\n"
    "\n"
    "### Closed (will not do)\n"
    "- [~] **T5** — closed one | C1\n"
    "\n"
    "## Blocked\n"
    "| Task | What |\n"
    "|---|---|\n"
    "| **T1** | a table mention, never a row |\n"
)

HEADING = {"todo": "### Todo", "in-progress": "### In Progress",
           "ready-for-review": "### Ready for Review", "done": "### Done",
           "closed": "### Closed (will not do)"}


def load_sync():
    spec = importlib.util.spec_from_file_location("board_sync_t411_under_test", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def sync(monkeypatch):
    module = load_sync()
    return module


def kanban(tmp_path, text=BOARD):
    path = tmp_path / "PROJECT_KANBAN.md"
    path.write_bytes(text.encode())
    return path


def section_rows(text, heading):
    lines = text.splitlines()
    start = lines.index(heading) + 1
    rows = []
    for line in lines[start:]:
        if line.startswith("#"):
            break
        if line.startswith("- "):
            rows.append(line)
    return rows


# --- AC1 / AC2 ----------------------------------------------------------------------------

@pytest.mark.parametrize("state,box", [("in-progress", " "), ("ready-for-review", " "),
                                       ("closed", "~"), ("done", "x")])
def test_moves_row_to_top_of_target(sync, monkeypatch, tmp_path, capsys, state, box):
    monkeypatch.setattr(sync, "done_gaps", lambda root, task, row: [])
    path = kanban(tmp_path)
    assert sync.main(["push", "status", "T1", state], root=str(tmp_path)) == 0
    text = path.read_text()
    moved = f"- [{box}] **T1** — first task | C1 | Track: extended"
    assert section_rows(text, HEADING[state])[0] == moved
    assert "**T1** — first task" not in "\n".join(section_rows(text, "### Todo"))
    # every other line unchanged: removing the moved row from both gives the same file
    before = [l for l in BOARD.splitlines() if "**T1** — first task" not in l]
    after = [l for l in text.splitlines() if l != moved]
    assert before == after
    assert f"[board] moved T1 to {HEADING[state][4:]}" in capsys.readouterr().out


def test_moves_back_to_todo_with_empty_box(sync, tmp_path):
    path = kanban(tmp_path)
    assert sync.main(["push", "status", "T4", "todo"], root=str(tmp_path)) == 0
    assert section_rows(path.read_text(), "### Todo")[0] == "- [ ] **T4** — done one | C1"


def test_blocked_row_moves_to_in_progress_not_blocked(sync, tmp_path):
    path = kanban(tmp_path)
    assert sync.main(["push", "status", "T3", "in-progress"], root=str(tmp_path)) == 0
    text = path.read_text()
    assert section_rows(text, "### In Progress")[0] == "- [ ] **T3** — blocked one | C1"
    assert section_rows(text, "### In Progress (blocked)") == []


def test_lower_case_id_and_crlf_kept(sync, tmp_path):
    crlf = BOARD.replace("\n", "\r\n")
    path = kanban(tmp_path, crlf)
    assert sync.main(["push", "status", "t1", "in-progress"], root=str(tmp_path)) == 0
    raw = path.read_bytes().decode()
    assert "\r\n### In Progress\r\n- [ ] **T1** — first task | C1 | Track: extended\r\n" in raw
    assert raw.count("\r\n") == crlf.count("\r\n") and "\n" not in raw.replace("\r\n", "")


def test_no_trailing_newline_at_end(sync, tmp_path):
    text = "## Board\n\n### Todo\n\n### Closed (will not do)\n- [~] **T5** — closed one"
    path = kanban(tmp_path, text)
    assert sync.main(["push", "status", "T5", "todo"], root=str(tmp_path)) == 0
    assert path.read_text() == "## Board\n\n### Todo\n- [ ] **T5** — closed one\n\n### Closed (will not do)\n"


def test_short_id_does_not_match_longer(sync, tmp_path):
    path = kanban(tmp_path)
    assert sync.main(["push", "status", "T11", "closed"], root=str(tmp_path)) == 0
    text = path.read_text()
    assert section_rows(text, "### Closed (will not do)")[0] == "- [~] **T11** — another | C1"
    assert section_rows(text, "### Todo") == ["- [ ] **T1** — first task | C1 | Track: extended"]


# --- AC3 ----------------------------------------------------------------------------------

def test_unknown_state_local(sync, tmp_path, capsys):
    path = kanban(tmp_path)
    assert sync.main(["push", "status", "T1", "bogus"], root=str(tmp_path)) == 2
    assert "todo, in-progress, ready-for-review, done, closed" in capsys.readouterr().err
    assert path.read_bytes() == BOARD.encode()


def online(tmp_path, monkeypatch, sync, board, **config):
    (tmp_path / ".claude").mkdir()
    cfg = {"board": "fake", "fake_board": "x.json", "id_pattern": r"ENG-\d+", **config}
    (tmp_path / ".claude" / "board.json").write_text(json.dumps(cfg))
    monkeypatch.setattr(sync, "make_board", lambda config, r: (board, None))


def test_unknown_state_online(sync, monkeypatch, tmp_path, capsys):
    board = FakeBoard([Task(id="ENG-1", title="t", status="Todo")])
    online(tmp_path, monkeypatch, sync, board)
    assert sync.main(["push", "status", "ENG-1", "bogus"], root=str(tmp_path)) == 2
    assert "closed" in capsys.readouterr().err
    assert board.statuses == {}


# --- AC4 ----------------------------------------------------------------------------------

def test_unknown_id_no_row(sync, tmp_path, capsys):
    path = kanban(tmp_path)
    assert sync.main(["push", "status", "T999", "todo"], root=str(tmp_path)) != 0
    assert "[board] no row for T999 in PROJECT_KANBAN.md" in capsys.readouterr().err
    assert path.read_bytes() == BOARD.encode()


def test_bad_id_pattern(sync, tmp_path, capsys):
    path = kanban(tmp_path)
    assert sync.main(["push", "status", "nope!", "todo"], root=str(tmp_path)) != 0
    assert "is not a task ID" in capsys.readouterr().err
    assert path.read_bytes() == BOARD.encode()


# --- AC5 ----------------------------------------------------------------------------------

def test_online_closed_default_canceled(sync, monkeypatch, tmp_path):
    board = FakeBoard([Task(id="ENG-1", title="t", status="Todo")])
    online(tmp_path, monkeypatch, sync, board, git_auto_status=True)
    assert sync.main(["push", "status", "ENG-1", "closed"], root=str(tmp_path)) == 0
    assert board.statuses == {"ENG-1": "Canceled"}


def test_online_closed_status_map(sync, monkeypatch, tmp_path):
    board = FakeBoard([Task(id="ENG-1", title="t", status="Todo")])
    online(tmp_path, monkeypatch, sync, board, status_map={"Won't Do": "Closed"})
    assert sync.main(["push", "status", "ENG-1", "closed"], root=str(tmp_path)) == 0
    assert board.statuses == {"ENG-1": "Won't Do"}


# --- AC6 ----------------------------------------------------------------------------------

def test_already_there(sync, tmp_path, capsys):
    path = kanban(tmp_path)
    assert sync.main(["push", "status", "T2", "in-progress"], root=str(tmp_path)) == 0
    assert "[board] T2 is already in In Progress" in capsys.readouterr().out
    assert path.read_bytes() == BOARD.encode()


# --- AC7 ----------------------------------------------------------------------------------

def test_no_board_file(sync, tmp_path, capsys):
    assert sync.main(["push", "status", "T1", "todo"], root=str(tmp_path)) != 0
    assert "PROJECT_KANBAN.md" in capsys.readouterr().err
    assert list(tmp_path.iterdir()) == []


def test_missing_target_heading(sync, tmp_path, capsys):
    text = BOARD.replace("### Closed (will not do)\n- [~] **T5** — closed one | C1\n\n", "")
    path = kanban(tmp_path, text)
    assert sync.main(["push", "status", "T1", "closed"], root=str(tmp_path)) != 0
    assert "Closed (will not do)" in capsys.readouterr().err
    assert path.read_bytes() == text.encode()


def test_id_in_two_rows(sync, tmp_path, capsys):
    text = BOARD.replace("### Ready for Review\n", "### Ready for Review\n- [ ] **T1** — dup\n")
    path = kanban(tmp_path, text)
    assert sync.main(["push", "status", "T1", "in-progress"], root=str(tmp_path)) != 0
    assert "T1" in capsys.readouterr().err
    assert path.read_bytes() == text.encode()


# --- AC8 ----------------------------------------------------------------------------------

def test_done_without_evidence_is_refused(sync, tmp_path, capsys):
    path = kanban(tmp_path)
    assert sync.main(["push", "status", "T1", "done"], root=str(tmp_path)) != 0
    err = capsys.readouterr().err
    assert "Gate 5" in err
    assert path.read_bytes() == BOARD.encode()


def test_done_gaps_is_the_close_out_check(sync, monkeypatch, tmp_path):
    import auto_closeout
    seen = {}

    def fake(gate, task_id, tasks_dir, minimal, body):
        seen.update(task=task_id, minimal=minimal)
        return ["Gate 5: stub"]

    monkeypatch.setattr(auto_closeout, "evidence_gaps", fake)
    monkeypatch.setattr(auto_closeout, "load_gate", lambda: object())
    assert sync.done_gaps(str(tmp_path), "T1", "- [ ] **T1** — x | Track: minimal") == ["Gate 5: stub"]
    assert seen == {"task": "T1", "minimal": True}


# --- other local commands unchanged -------------------------------------------------------

@pytest.mark.parametrize("argv", [("push", "comment", "T1", "green", "x"), ("flush",), ("status",)])
def test_other_local_commands_still_noop(sync, tmp_path, argv):
    path = kanban(tmp_path)
    assert sync.main(list(argv), root=str(tmp_path)) == 0
    assert path.read_bytes() == BOARD.encode()


def test_write_error_is_a_board_message(sync, monkeypatch, tmp_path, capsys):
    path = kanban(tmp_path)

    def broken(src, dst):
        raise PermissionError(13, "Permission denied")

    monkeypatch.setattr(sync.os, "replace", broken)
    assert sync.main(["push", "status", "T1", "in-progress"], root=str(tmp_path)) == 1
    assert "[board] push status failed: Permission denied; nothing moved" in capsys.readouterr().err
    assert path.read_bytes() == BOARD.encode()
    assert sorted(p.name for p in tmp_path.iterdir() if p.suffix == ".tmp") == []


# --- Stage 4 round 1: P2-2, P2-3, P3-4 ------------------------------------------------------

def test_done_check_that_raises_is_a_refusal(sync, monkeypatch, tmp_path, capsys):
    import auto_closeout

    def boom():
        raise RuntimeError("gate unavailable")

    monkeypatch.setattr(auto_closeout, "load_gate", boom)
    path = kanban(tmp_path)
    assert sync.main(["push", "status", "T1", "done"], root=str(tmp_path)) == 1
    assert "the evidence check failed (RuntimeError)" in capsys.readouterr().err
    assert path.read_bytes() == BOARD.encode()


def test_done_moves_when_the_close_out_check_finds_no_gap(sync, monkeypatch, tmp_path):
    import auto_closeout
    monkeypatch.setattr(auto_closeout, "load_gate", lambda: object())
    monkeypatch.setattr(auto_closeout, "evidence_gaps", lambda *a: [])
    path = kanban(tmp_path)
    assert sync.main(["push", "status", "T1", "done"], root=str(tmp_path)) == 0
    assert section_rows(path.read_text(), "### Done")[0] == "- [x] **T1** — first task | C1 | Track: extended"


def test_no_close_out_module_is_a_board_message(sync, monkeypatch, tmp_path, capsys):
    monkeypatch.setitem(sys.modules, "auto_closeout", None)  # import fails, as with no `fcntl`
    path = kanban(tmp_path)
    assert sync.main(["push", "status", "T1", "in-progress"], root=str(tmp_path)) == 1
    assert "[board] push status failed: ModuleNotFoundError; nothing moved" in capsys.readouterr().err
    assert path.read_bytes() == BOARD.encode()


def test_board_not_utf8_is_a_board_message(sync, tmp_path, capsys):
    path = tmp_path / "PROJECT_KANBAN.md"
    raw = BOARD.encode() + b"\xff\xfe\n"
    path.write_bytes(raw)
    assert sync.main(["push", "status", "T1", "in-progress"], root=str(tmp_path)) == 1
    assert "[board] push status failed: UnicodeDecodeError; nothing moved" in capsys.readouterr().err
    assert path.read_bytes() == raw


# --- verify finding: no board file and no project → exit 2 (the docstring says so) ----------

def test_no_project_at_all_exits_2(sync, monkeypatch, capsys):
    monkeypatch.setattr(sync, "ROOT", None)  # what script_project_root() gives with no board found
    assert sync.main(["push", "status", "T1", "todo"]) == 2
    assert "no project found" in capsys.readouterr().err


def test_docstring_names_both_no_board_exit_codes():
    doc = load_sync().__doc__
    assert "no project found" in doc and "exits 2" in doc
    assert "`PROJECT_KANBAN.md`: exit 1" in doc
