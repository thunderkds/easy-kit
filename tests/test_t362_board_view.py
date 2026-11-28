"""T362: `scripts/board_view.py` renders `PROJECT_KANBAN.md` as a read-only HTML page.

Each test names the Acceptance Criterion of `tasks/TASK_GUIDE_T362.md` it covers.
"""
import os
import re
import subprocess
import sys
import time
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "board_view.py"

BOARD = """# PROJECT_KANBAN.md
**Last updated**: 2026-01-02

> Compact task board.

---

## Board

> Task line format: **Txxx** — [title] | [agent]

### Todo
- [ ] **T002** — Second task | common-infrastructure | C2 | Risk: Medium | P1 | Registered by someone
- [ ] **T003** — Third `a|b` task with <script>alert(1)</script> & "quotes" | C1 | Risk: Low | P2

### In Progress
- [ ] **T004** — Escaped \\| pipe title | frontend-developer | C0 | Risk: High | P0 | Started 2026-01-01

### Ready for Review

### Done
- [x] **T001** — First task | C1

### Closed (investigated, will not do)
- [~] **T005** — Dropped task | C0 | Risk: Low | P2

## Blocked

- [ ] **T006** — Stuck task | C2 | Risk: High | P0

| Task | Reason | Waiting on |
|------|--------|-----------|
| T007 | vendor reply | the vendor |

---

## Stage Tracker

| Stage | Status |
|-------|--------|
| 0 Define | done |
"""


class Page(HTMLParser):
    """Sections, their counts and open state, and the card IDs in each, in page order."""

    def __init__(self, text):
        super().__init__()
        self.sections = []
        self.tags = []
        self.attrs = []
        self._grab = None
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.append(tag)
        self.attrs.append((tag, attrs))
        if "data-section" in attrs:
            self.sections.append({"name": attrs["data-section"], "ids": [], "tag": tag,
                                  "open": tag != "details" or "open" in attrs,
                                  "count": attrs.get("data-count"), "text": ""})
        if "data-task" in attrs:
            self.sections[-1]["ids"].append(attrs["data-task"])

    def handle_data(self, data):
        if self.sections:
            self.sections[-1]["text"] += data

    def section(self, name):
        return next(s for s in self.sections if s["name"] == name)


def run(root, *args):
    return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=root,
                          capture_output=True, text=True, timeout=60)


def render(tmp_path, board=BOARD):
    (tmp_path / "PROJECT_KANBAN.md").write_text(board, encoding="utf-8")
    result = run(tmp_path)
    assert result.returncode == 0, result.stderr
    return (tmp_path / "reports" / "board.html").read_text(encoding="utf-8"), result


def test_ac1_default_output_and_printed_path(tmp_path):
    html, result = render(tmp_path)
    assert html.lstrip().lower().startswith("<!doctype html>")
    assert str(tmp_path / "reports" / "board.html") in result.stdout


def test_ac1_out_option(tmp_path):
    (tmp_path / "PROJECT_KANBAN.md").write_text(BOARD, encoding="utf-8")
    result = run(tmp_path, "--out", "x/y.html")
    assert result.returncode == 0, result.stderr
    assert (tmp_path / "x" / "y.html").is_file()
    assert not (tmp_path / "reports").exists()


def test_ac2_sections_in_board_order_with_each_task_once(tmp_path):
    page = Page(render(tmp_path)[0])
    assert [s["name"] for s in page.sections] == [
        "Todo", "In Progress", "Ready for Review", "Done", "Closed (investigated, will not do)", "Blocked"]
    assert page.section("Todo")["ids"] == ["T002", "T003"]
    assert page.section("In Progress")["ids"] == ["T004"]
    assert page.section("Done")["ids"] == ["T001"]
    assert page.section("Blocked")["ids"] == ["T006", "T007"]
    assert page.section("Todo")["count"] == "2"


def test_ac2_card_shows_labels_and_folds_the_rest(tmp_path):
    html, _ = render(tmp_path)
    card = re.search(r'<article[^>]*data-task="T002".*?</article>', html, re.S).group(0)
    shown, folded = card.split("<details>", 1)
    for text in ("T002", "Second task", "Risk: Medium", "P1", "C2"):
        assert text in shown, text
    assert "Registered by someone" in folded and "Registered by someone" not in shown
    assert "common-infrastructure" in folded


def test_ac2_row_without_labels_still_shows(tmp_path):
    html, _ = render(tmp_path)
    card = re.search(r'<article[^>]*data-task="T001".*?</article>', html, re.S).group(0)
    assert "First task" in card and "Risk:" not in card


def test_ac2_stage_tracker_is_not_a_section(tmp_path):
    html, _ = render(tmp_path)
    assert "Stage Tracker" not in html and "0 Define" not in html


def test_ac3_done_and_closed_are_folded_open_work_is_not(tmp_path):
    page = Page(render(tmp_path)[0])
    for name in ("Todo", "In Progress", "Ready for Review", "Blocked"):
        assert page.section(name)["open"], name
    for name in ("Done", "Closed (investigated, will not do)"):
        assert not page.section(name)["open"], name


def test_ac3_empty_section_says_no_tasks(tmp_path):
    page = Page(render(tmp_path)[0])
    assert page.section("Ready for Review")["ids"] == []
    assert "No tasks" in page.section("Ready for Review")["text"]


def test_ac6_board_text_is_escaped_and_pipes_in_code_do_not_split(tmp_path):
    html, _ = render(tmp_path)
    assert "<script" not in html
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html
    card = re.search(r'<article[^>]*data-task="T003".*?</article>', html, re.S).group(0)
    assert "<code>a|b</code>" in card and "Risk: Low" in card
    escaped = re.search(r'<article[^>]*data-task="T004".*?</article>', html, re.S).group(0)
    assert "Escaped | pipe title" in escaped and "Risk: High" in escaped


def test_ac6_hostile_id_and_heading_stay_text(tmp_path):
    board = '## Board\n\n### Todo "><img src=x>\n- [ ] **T009** — "><img src=x onerror=1> | C1\n'
    html, _ = render(tmp_path, board)
    assert "<img" not in html
    assert Page(html).sections[0]["ids"] == ["T009"]


def test_ac6_no_script_and_no_network_policy(tmp_path):
    html, _ = render(tmp_path)
    page = Page(html)
    assert "script" not in page.tags and "link" not in page.tags
    csp = next(a["content"] for t, a in page.attrs
               if t == "meta" and a.get("http-equiv") == "Content-Security-Policy")
    assert csp == "default-src 'none'; style-src 'unsafe-inline'"


def test_ac5_only_the_output_file_is_written(tmp_path):
    board = tmp_path / "PROJECT_KANBAN.md"
    board.write_text(BOARD, encoding="utf-8")
    assert run(tmp_path).returncode == 0
    files = sorted(str(p.relative_to(tmp_path)) for p in tmp_path.rglob("*") if p.is_file())
    assert files == ["PROJECT_KANBAN.md", "reports/board.html"]
    assert board.read_text(encoding="utf-8") == BOARD


def test_ac5_out_that_is_the_board_is_refused(tmp_path):
    board = tmp_path / "PROJECT_KANBAN.md"
    board.write_text(BOARD, encoding="utf-8")
    (tmp_path / "link.html").symlink_to(board)
    os.link(board, tmp_path / "hard.html")
    for out in ("PROJECT_KANBAN.md", "./PROJECT_KANBAN.md", "link.html", "hard.html"):
        result = run(tmp_path, "--out", out)
        assert result.returncode == 2, out
        assert board.read_text(encoding="utf-8") == BOARD, out


def test_ac7_missing_board_is_one_error_line(tmp_path):
    result = run(tmp_path)
    assert result.returncode == 2
    assert len(result.stderr.strip().splitlines()) == 1
    assert "PROJECT_KANBAN.md" in result.stderr and "Traceback" not in result.stderr
    assert not (tmp_path / "reports").exists()


def test_ac7_unwritable_output_is_one_error_line(tmp_path):
    (tmp_path / "PROJECT_KANBAN.md").write_text(BOARD, encoding="utf-8")
    (tmp_path / "reports").write_text("a file, not a folder", encoding="utf-8")
    result = run(tmp_path)
    assert result.returncode == 2
    assert len(result.stderr.strip().splitlines()) == 1 and "Traceback" not in result.stderr


def test_ac4_page_reloads_only_in_watch_mode(tmp_path):
    assert 'http-equiv="refresh"' not in render(tmp_path)[0]


def _wait_for(check, seconds=20):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if check():
            return True
        time.sleep(0.1)
    return False


def test_ac4_watch_follows_an_edit_and_survives_a_missing_board(tmp_path):
    board = tmp_path / "PROJECT_KANBAN.md"
    board.write_text(BOARD, encoding="utf-8")
    out = tmp_path / "reports" / "board.html"
    proc = subprocess.Popen([sys.executable, str(SCRIPT), "--watch", "--interval", "0.1"],
                            cwd=tmp_path, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        assert _wait_for(out.is_file)
        assert 'http-equiv="refresh"' in out.read_text(encoding="utf-8")
        board.unlink()
        time.sleep(0.5)
        assert proc.poll() is None, "watch stopped when the board was missing for a moment"
        board.write_text(BOARD.replace("Second task", "Renamed task"), encoding="utf-8")
        assert _wait_for(lambda: "Renamed task" in out.read_text(encoding="utf-8"))
    finally:
        proc.terminate()
        proc.communicate(timeout=20)


def test_ac8_manifest_and_docs_name_the_script():
    manifest = (ROOT / "MANIFEST").read_text(encoding="utf-8").splitlines()
    assert "scripts/board_view.py" in manifest
    docs = (ROOT / "site" / "docs.html").read_text(encoding="utf-8")
    assert "python3 scripts/board_view.py --watch" in docs
