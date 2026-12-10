"""T394: the cases the T362 review round 2 left open in `scripts/board_view.py`."""
import select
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


@pytest.mark.parametrize("text,shown", [
    ("globs **.py,**.js and **bold** text", "globs **.py,**.js and bold text"),
    ("--include=**.py,**.js and **bold** text", "--include=**.py,**.js and bold text"),
    ("**bold** then a,**.js and **x** y", "bold then a,**.js and x y"),
    ("globs **.d.ts,**.js and **bold** text", "globs **.d.ts,**.js and bold text"),
    ("globs **.tar.gz,**.zip and **b** c", "globs **.tar.gz,**.zip and b c"),
    ("a,**.env** and **x**", "a,.env and x"),
    ("**x**,**.env** note", "x,.env note"),
    ("a,**.env.** and **x**", "a,.env. and x"),
    ("a,**.e-nv** and **x**", "a,.e-nv and x"),
    ("**.env,** then **x** y", ".env, then x y"),
    ("**.NET,** and **x** y", ".NET, and x y"),
    ("a,**.env,** then", "a,.env, then"),
    ("x,**.py,** and **y**", "x,.py, and y"),
])
def test_a_glob_list_and_a_bold_pair_in_one_field(tmp_path, text, shown):
    html, _ = render(tmp_path, todo("- [ ] **T1** — %s | C1" % text))
    assert title_of(html) == shown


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
        assert select.select([proc.stderr], [], [], 20)[0], "no message about the failed write"
        line = proc.stderr.readline()
    finally:
        proc.kill()
        proc.communicate(timeout=20)
    assert "page.html" in line and ".tmp" not in line, line


# ---- review round 1 ----

@pytest.mark.parametrize("between", ["", "<!-- rows below -->", " | T2 | indented |", "T9 | no leading pipe"])
@pytest.mark.parametrize("after", [0, 1])
def test_a_line_between_blocked_rows_hides_no_row(tmp_path, between, after):
    rows = ["| T1 | a |", "| T3 | c |"]
    rows.insert(after, between)
    board = "## Blocked\n\n| Task | Reason |\n|---|---|\n" + "\n".join(rows) + "\n"
    ids = Page(render(tmp_path, board)[0]).section("Blocked")["ids"]
    assert ids == ["T1", "T3"]


def test_a_dash_placeholder_row_hides_no_row_above_it(tmp_path):
    board = "## Blocked\n\n| Task | Reason |\n|---|---|\n| T1 | a |\n| - | - |\n| T3 | c |\n"
    assert Page(render(tmp_path, board)[0]).section("Blocked")["ids"] == ["T1", "T3"]


@pytest.mark.parametrize("text,shown", [
    ("**.env** is secret", ".env is secret"),
    ("**.claude/settings.json** changed", ".claude/settings.json changed"),
    ("**.NET** port", ".NET port"),
    ("**...and** more", "...and more"),
    ("**Fixed,** then", "Fixed, then"),
    ("**guard src/**/x** now", "guard src/**/x now"),
])
def test_bold_around_dots_commas_and_globs(tmp_path, text, shown):
    html, _ = render(tmp_path, todo("- [ ] **T1** — %s | C1" % text))
    assert title_of(html) == shown


def test_a_triple_backtick_span_keeps_its_pipe(tmp_path):
    html, _ = render(tmp_path, todo("- [ ] **T1** — Use ```a | b``` here | C1"))
    assert title_of(html) == "Use <code>a | b</code> here"


@pytest.mark.parametrize("line", ["- [ ] UTF-8 handling in the reader", "- [ ] SHA-256 check", "- [ ] GPT-4 trial",
                                  "- [ ] ISO-8601 dates", "- [ ] T394's follow-up", "- [ ] T5: colon"])
def test_a_word_that_looks_like_an_id_is_not_a_task(tmp_path, line):
    assert Page(render(tmp_path, todo(line))[0]).section("Todo")["ids"] == []


@pytest.mark.parametrize("line", ["- [ ] T5", "- [ ] T5 - hyphen", "- [ ] T5 | C1", "- [ ] T5—tight"])
def test_a_bare_id_before_a_dash_pipe_or_end_is_a_task(tmp_path, line):
    assert Page(render(tmp_path, todo(line))[0]).section("Todo")["ids"] == ["T5"]


def test_spans_that_cannot_be_told_apart_split_at_every_pipe(tmp_path):
    card = card_of(render(tmp_path, todo("- [ ] **T1** — A `tick | C1 | see `x`"))[0], "T1")
    assert ">C1</span>" in card and "<li>see <code>x</code></li>" in card


def test_a_blocked_cell_full_of_brackets_renders_fast(tmp_path):
    board = "## Blocked\n\n| Task | Why |\n|---|---|\n| " + "[" * 40000 + " | x |\n"
    start = time.monotonic()
    render(tmp_path, board)
    assert time.monotonic() - start < 5


def test_a_link_with_parentheses_shows_its_text(tmp_path):
    board = "## Blocked\n\n| Task | Why |\n|---|---|\n| [T7](http://x/a_(b)) | y |\n"
    assert Page(render(tmp_path, board)[0]).section("Blocked")["ids"] == ["T7"]


# ---- review round 2 ----

@pytest.mark.parametrize("span", ["(`scripts/board_view.py`)", "**`x`**", "path:`x`", '"`x`"'])
def test_a_stray_tick_before_a_later_span_loses_no_field(tmp_path, span):
    row = "- [ ] **T1** \u2014 Quote the `name field | backend | C2 | Risk: High | P0 | see %s" % span
    card = card_of(render(tmp_path, todo(row))[0], "T1")
    for chip in (">C2</span>", ">Risk: High</span>", ">P0</span>"):
        assert chip in card, chip
    assert title_of(card) == "Quote the `name field"


def test_a_closer_followed_by_a_letter_is_not_set_aside(tmp_path):
    row = "- [ ] **T1** \u2014 Rename the `id`s | C2 | Risk: High | P0 | a 5` disk"
    card = card_of(render(tmp_path, todo(row))[0], "T1")
    assert ">C2</span>" in card and ">Risk: High</span>" in card
    assert title_of(card) == "Rename the <code>id</code>s"


@pytest.mark.parametrize("between", ["| - | - |", "|  |  |"])
def test_a_placeholder_row_after_a_blank_line_hides_no_row(tmp_path, between):
    board = "## Blocked\n\n| Task | Reason |\n|---|---|\n| T1 | a |\n\n| T2 | b |\n%s\n| T3 | c |\n" % between
    assert Page(render(tmp_path, board)[0]).section("Blocked")["ids"] == ["T1", "T2", "T3"]


def test_bold_around_a_double_star_argument(tmp_path):
    html, _ = render(tmp_path, todo("- [ ] **T1** \u2014 **Fix (**kwargs) handling** | C1"))
    assert title_of(html) == "Fix (**kwargs) handling"


# ---- review round 3 ----

@pytest.mark.parametrize("row", [
    "Rows start with `- ` here | C2 | Risk: High | P0 | a 5` disk",
    "A 5` disk | C2 | Risk: High | P0 | rows start with `- ` here",
    "Run ` --watch` first | C2 | Risk: High | P0 | a 5` disk",
    "Handle the ` char `a` | C2 | Risk: High | P0",
])
def test_a_span_that_ends_in_a_space_loses_no_field(tmp_path, row):
    card = card_of(render(tmp_path, todo("- [ ] **T1** \u2014 " + row))[0], "T1")
    for chip in (">C2</span>", ">Risk: High</span>", ">P0</span>"):
        assert chip in card, chip


@pytest.mark.parametrize("opener", ["(**a ", '"**a ', ".**a ", "**a "])
def test_openers_after_punctuation_render_fast(tmp_path, opener):
    start = time.monotonic()
    render(tmp_path, todo("- [ ] **T1** \u2014 " + opener * 20000 + "| C1"))
    assert time.monotonic() - start < 5


@pytest.mark.parametrize("text,shown", [
    ("**Match **.py files** now", "Match **.py files now"),
    ("**Match **.py files now", "**Match **.py files now"),
    ("**a** x **b** y **c", "a x b y **c"),
    ("a**b** c ** d**", "a**b** c ** d**"),
])
def test_bold_pairs_as_before(tmp_path, text, shown):
    html, _ = render(tmp_path, todo("- [ ] **T1** \u2014 %s | C1" % text))
    assert title_of(html) == shown
