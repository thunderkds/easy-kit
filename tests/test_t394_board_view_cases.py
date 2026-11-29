"""T394: the cases the T362 review round 2 left open in `scripts/board_view.py`."""
import subprocess
import sys
import time

import pytest

from test_t362_board_view import SCRIPT, Page, card_of, render


def todo(row):
    return "## Board\n\n### Todo\n" + row + "\n"


def title_of(html, task_id="T1"):
    return card_of(html, task_id).split('<p class="title">')[1].split("</p>")[0]


@pytest.mark.parametrize("row,title", [
    # a backslash ends a code span, so the escaped-backtick count looks odd
    (r"- [ ] **T1** — Strip the trailing `\` then run `ps aux | grep x` | dev | C1",
     r"Strip the trailing <code>\</code> then run <code>ps aux | grep x</code>"),
    # a stray backtick inside a word, after a closed span
    ("- [ ] **T1** — Run `ps aux | grep x`, don`t stop | dev | C1",
     "Run <code>ps aux | grep x</code>, don`t stop"),
    # a stray backtick alone, before a later span
    ("- [ ] **T1** — Handle the ` char `a|b` | dev | C1",
     "Handle the ` char <code>a|b</code>"),
])
def test_a_pipe_inside_a_closed_code_span_does_not_split(tmp_path, row, title):
    html, _ = render(tmp_path, todo(row))
    assert title_of(html) == title
    assert ">C1</span>" in card_of(html, "T1")


def test_two_stray_candidates_still_split_the_fields(tmp_path):
    row = "- [ ] **T1** — A ```` b `c | Risk: High | P0"
    card = card_of(render(tmp_path, todo(row))[0], "T1")
    assert ">Risk: High</span>" in card and ">P0</span>" in card


@pytest.mark.parametrize("row,task_id", [
    ("- [ ] T5 — plain | C1", "T5"),
    ("* [ ] **T6** — star | C1", "T6"),
    ("- [ ] ENG-170 — tracker | C1", "ENG-170"),
])
def test_other_row_shapes_are_shown(tmp_path, row, task_id):
    page = Page(render(tmp_path, todo(row))[0])
    assert page.section("Todo")["ids"] == [task_id]


def test_a_plain_checklist_line_is_not_a_task(tmp_path):
    page = Page(render(tmp_path, todo("- [ ] Review the plan\n- [ ] TODO later"))[0])
    assert page.section("Todo")["ids"] == []


@pytest.mark.parametrize("text", ["--include=**.py,**.js", "src/**/secret", "a/**.md,**.txt"])
def test_globs_keep_their_stars(tmp_path, text):
    html, _ = render(tmp_path, todo("- [ ] **T1** — Match %s | C1" % text))
    assert title_of(html) == "Match " + text


def test_bold_marks_are_still_dropped(tmp_path):
    html, _ = render(tmp_path, todo("- [ ] **T1** — **Done.** and **two words** here | C1"))
    assert title_of(html) == "Done. and two words here"


def test_many_bold_openers_render_fast(tmp_path):
    row = "- [ ] **T1** — " + "**a " * 20000 + "| C1"
    start = time.monotonic()
    render(tmp_path, todo(row))
    assert time.monotonic() - start < 5


def test_blocked_table_links_second_header_and_dash_row(tmp_path):
    board = ("## Blocked\n\n| Task | Reason | Waiting on |\n|---|---|---|\n"
             "| [T7](tasks/x.md) | vendor | them |\n| \u2014 | \u2014 | \u2014 |\n| - | - | x |\n\n"
             "| Task | Why |\n|---|---|\n| **[T8](y.md)** | vendor |\n")
    page = Page(render(tmp_path, board)[0])
    assert page.section("Blocked")["ids"] == ["T7", "T8"]


@pytest.mark.parametrize("line", ["**Last updated**: ", "**Last updated**:   "])
def test_a_blank_last_updated_shows_no_note(tmp_path, line):
    html, _ = render(tmp_path, line + "\n\n## Board\n\n### Todo\n")
    assert "Last updated" not in html


def test_watch_names_the_page_it_could_not_rewrite(tmp_path):
    board = tmp_path / "PROJECT_KANBAN.md"
    board.write_text(todo("- [ ] **T1** — one"), encoding="utf-8")
    out = tmp_path / "page.html"
    proc = subprocess.Popen([sys.executable, str(SCRIPT), "--watch", "--interval", "0.1", "--out", "page.html"],
                            cwd=tmp_path, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        assert proc.stdout.readline().strip().endswith("page.html")
        out.unlink()
        out.mkdir()
        board.write_text(todo("- [ ] **T1** — one, renamed"), encoding="utf-8")
        line = proc.stderr.readline()
    finally:
        proc.kill()
        proc.communicate(timeout=20)
    assert "page.html" in line and ".tmp" not in line, line
