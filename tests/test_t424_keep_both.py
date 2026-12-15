"""T424: `scripts/merge_keep_both.py` resolves a stopped merge of `PROJECT_KANBAN.md` and
`memory/learnings.md`, keeping both sides (T415 AC 6; owner Q1: resolver script, no `merge=`).

Every test builds a scratch repository, makes two branches, runs a real `git merge` that stops,
then runs the resolver from the checkout whose merge stopped.
"""
import importlib.util
import re
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts" / "merge_keep_both.py"
BOARD = "PROJECT_KANBAN.md"
LEARN = "memory/learnings.md"

BASE_BOARD = """# PROJECT_KANBAN.md
**Last updated**: 2026-12-10

> Compact task board.

---

## Board

### Todo
- [ ] **T001** — first | P1
- [ ] **T002** — second | P1

### In Progress
- [ ] **T010** — working | P1
- [ ] **T011** — also working | P1

### Ready for Review


### Done
- [x] **T020** — done one
> Rows here are one-line summaries.
- [x] **T021** — done two

## Blocked

| Task | Reason | Waiting on |
|------|--------|-----------|
| T030 | waits | the user |

---
"""

BASE_LEARN = """# learnings.md

## Patterns

- 2026-01-01 — pattern A
- 2026-01-02 — pattern A2

## Gotchas

- 2026-01-03 — gotcha G
"""

ROW_RE = re.compile(r"^- \[[ x~]\] \*\*(T\d+)\*\*|^\| (T\d+) \|")
MARKER_RE = re.compile(r"^(<<<<<<<|=======|>>>>>>>|\|\|\|\|\|\|\|)", re.MULTILINE)


def git(repo, *args, check=True):
    result = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True)
    if check:
        assert result.returncode == 0, (args, result.stdout, result.stderr)
    return result


def make_repo(tmp_path, board=BASE_BOARD, learn=BASE_LEARN):
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-q", "-b", "main")
    for key, value in (("user.name", "t"), ("user.email", "t@example.com"),
                       ("commit.gpgsign", "false"), ("core.autocrlf", "false")):
        git(repo, "config", key, value)
    write(repo, BOARD, board)
    write(repo, LEARN, learn)
    write(repo, "notes.txt", "one\n")
    commit_all(repo, "base")
    return repo


def write(repo, rel, text):
    path = repo / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode())


def read(repo, rel):
    return (repo / rel).read_bytes().decode()


def commit_all(repo, message):
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", message)


def branch(repo, name, edits, start="main"):
    """Create `name` from `start` and commit `edits`: {path: fn(old_text) -> new_text}."""
    git(repo, "checkout", "-q", "-b", name, start)
    for rel, fn in edits.items():
        write(repo, rel, fn(read(repo, rel)))
    commit_all(repo, name)
    git(repo, "checkout", "-q", "main")


def merge_stops(repo, ours, theirs):
    git(repo, "checkout", "-q", ours)
    result = git(repo, "merge", "--no-edit", theirs, check=False)
    assert result.returncode != 0, "the merge was expected to stop: " + result.stdout
    return result


def resolve(repo):
    return subprocess.run([sys.executable, str(SCRIPT)], cwd=repo, capture_output=True, text=True)


def unmerged(repo):
    out = git(repo, "ls-files", "-u").stdout
    return {line.split("\t", 1)[1] for line in out.splitlines()}


def staged(repo):
    """Paths resolved and added: in the index at stage 0 with the working-tree content."""
    tracked = set(git(repo, "ls-files").stdout.split())
    dirty = set(git(repo, "diff", "--name-only").stdout.split())
    return tracked - dirty - unmerged(repo)


def sections(text):
    """task key -> list of headings it stands under (a key twice means a duplicate row)."""
    found, heading = {}, None
    for line in text.split("\n"):
        if line.startswith("#"):
            heading = line
            continue
        m = ROW_RE.match(line)
        if m:
            key = m.group(1) or ("|" + m.group(2))
            found.setdefault(key, []).append(heading)
    return found


def replace(old, new):
    def fn(text):
        assert old in text, old
        return text.replace(old, new, 1)
    return fn


def chain(*fns):
    def fn(text):
        for f in fns:
            text = f(text)
        return text
    return fn


def add_after(anchor, line):
    return replace(anchor + "\n", anchor + "\n" + line + "\n")


T011 = "- [ ] **T011** — also working | P1"
T010 = "- [ ] **T010** — working | P1"
PATTERN_A2 = "- 2026-01-02 — pattern A2"


# --- AC 1 -------------------------------------------------------------------------------------

def test_ac1_both_add_a_row_at_the_same_place(tmp_path):
    repo = make_repo(tmp_path)
    branch(repo, "x", {BOARD: add_after(T011, "- [ ] **T100** — from x | P1")})
    branch(repo, "y", {BOARD: add_after(T011, "- [ ] **T101** — from y | P1")})
    merge_stops(repo, "x", "y")
    result = resolve(repo)
    assert result.returncode == 0, result.stdout + result.stderr
    text = read(repo, BOARD)
    assert not MARKER_RE.search(text)
    found = sections(text)
    assert found["T100"] == ["### In Progress"]
    assert found["T101"] == ["### In Progress"]
    assert all(len(v) == 1 for v in found.values()), found
    assert set(found) == set(sections(BASE_BOARD)) | {"T100", "T101"}
    assert BOARD not in unmerged(repo)
    assert BOARD in staged(repo)


def test_ac1_same_new_row_on_both_sides_is_kept_once(tmp_path):
    repo = make_repo(tmp_path)
    same = "- [ ] **T100** — the same row | P1"
    branch(repo, "x", {BOARD: chain(add_after(T011, same), add_after(T011, "- [ ] **T102** — x"))})
    branch(repo, "y", {BOARD: chain(add_after(T011, same), add_after(T011, "- [ ] **T103** — y"))})
    merge_stops(repo, "x", "y")
    result = resolve(repo)
    assert result.returncode == 0, result.stdout + result.stderr
    found = sections(read(repo, BOARD))
    assert found["T100"] == ["### In Progress"]
    assert found["T102"] == ["### In Progress"] and found["T103"] == ["### In Progress"]


def test_ac1_blocked_table_rows_are_keyed_apart_from_board_rows(tmp_path):
    repo = make_repo(tmp_path)
    blocked = "| T030 | waits | the user |"
    branch(repo, "x", {BOARD: add_after(blocked, "| T040 | x waits | the user |")})
    branch(repo, "y", {BOARD: add_after(blocked, "| T041 | y waits | the user |")})
    merge_stops(repo, "x", "y")
    result = resolve(repo)
    assert result.returncode == 0, result.stdout + result.stderr
    found = sections(read(repo, BOARD))
    assert found["|T040"] == ["## Blocked"] and found["|T041"] == ["## Blocked"]
    assert found["|T030"] == ["## Blocked"]


# --- AC 2 -------------------------------------------------------------------------------------

def test_ac2_a_moved_row_stands_only_in_its_new_section(tmp_path):
    repo = make_repo(tmp_path)
    moved = "- [x] **T010** — working | P1 | Done 2026-12-14"
    branch(repo, "x", {BOARD: chain(replace(T010 + "\n", ""),
                                    replace("### Done\n", "### Done\n" + moved + "\n"),
                                    replace("2026-12-10", "2026-12-14"))})
    branch(repo, "y", {BOARD: chain(add_after(T010, "- [ ] **T102** — next to T010 | P1"),
                                    replace("2026-12-10", "2026-12-12"))})
    merge_stops(repo, "x", "y")
    result = resolve(repo)
    assert result.returncode == 0, result.stdout + result.stderr
    text = read(repo, BOARD)
    found = sections(text)
    assert found["T010"] == ["### Done"]
    assert moved in text.split("\n")
    assert found["T102"] == ["### In Progress"]
    assert all(len(v) == 1 for v in found.values()), found


# --- AC 3 -------------------------------------------------------------------------------------

def assert_left_for_a_person(repo, result, task_id):
    assert result.returncode == 1, result.stdout + result.stderr
    assert task_id in result.stdout + result.stderr


def test_ac3_same_row_changed_differently_on_both_sides(tmp_path):
    repo = make_repo(tmp_path)
    row = "- [ ] **T001** — first | P1"
    branch(repo, "x", {BOARD: replace(row, "- [ ] **T001** — first, x edit | P1")})
    branch(repo, "y", {BOARD: replace(row, "- [ ] **T001** — first, y edit | P1")})
    merge_stops(repo, "x", "y")
    before = read(repo, BOARD)
    result = resolve(repo)
    assert_left_for_a_person(repo, result, "T001")
    assert read(repo, BOARD) == before
    assert MARKER_RE.search(before)
    assert BOARD in unmerged(repo)
    assert BOARD not in staged(repo)


def test_ac3_same_row_moved_to_different_sections(tmp_path):
    repo = make_repo(tmp_path)
    branch(repo, "x", {BOARD: chain(replace(T011 + "\n", ""),
                                    replace("### Done\n", "### Done\n- [x] **T011** — also working | P1\n"),
                                    replace("2026-12-10", "2026-12-14"))})
    # git alone merges these two moves cleanly and writes T011 twice; the date edits make it stop
    branch(repo, "y", {BOARD: chain(replace(T011 + "\n", ""),
                                    add_after("- [ ] **T002** — second | P1", T011),
                                    replace("2026-12-10", "2026-12-12"))})
    merge_stops(repo, "x", "y")
    before = read(repo, BOARD)
    result = resolve(repo)
    assert_left_for_a_person(repo, result, "T011")
    assert read(repo, BOARD) == before
    assert BOARD in unmerged(repo)


def test_ac3_deleted_on_one_side_changed_on_the_other(tmp_path):
    repo = make_repo(tmp_path)
    branch(repo, "x", {BOARD: replace(T011 + "\n", "")})
    branch(repo, "y", {BOARD: replace(T011, "- [ ] **T011** — also working, edited | P1")})
    merge_stops(repo, "x", "y")
    result = resolve(repo)
    assert_left_for_a_person(repo, result, "T011")
    assert BOARD in unmerged(repo)


# --- AC 4 -------------------------------------------------------------------------------------

@pytest.mark.parametrize("ours_date,theirs_date", [("2026-12-14", "2026-12-12"),
                                                    ("2026-12-12", "2026-12-14")])
def test_ac4_last_updated_takes_the_later_date(tmp_path, ours_date, theirs_date):
    repo = make_repo(tmp_path)
    branch(repo, "x", {BOARD: replace("2026-12-10", ours_date)})
    branch(repo, "y", {BOARD: replace("2026-12-10", theirs_date)})
    merge_stops(repo, "x", "y")
    result = resolve(repo)
    assert result.returncode == 0, result.stdout + result.stderr
    text = read(repo, BOARD)
    assert "**Last updated**: 2026-12-14\n" in text
    assert "2026-12-12" not in text and not MARKER_RE.search(text)
    assert BOARD in staged(repo)


# --- AC 5 -------------------------------------------------------------------------------------

def test_ac5_learnings_bullets_from_both_sides_are_kept_once(tmp_path):
    repo = make_repo(tmp_path)
    b_bullet = "- 2026-12-14 — pattern B"
    branch(repo, "x", {LEARN: add_after(PATTERN_A2, b_bullet + "\n- 2026-12-14 — pattern D")})
    branch(repo, "y", {LEARN: add_after(PATTERN_A2, b_bullet + "\n- 2026-12-14 — pattern C")})
    merge_stops(repo, "x", "y")
    result = resolve(repo)
    assert result.returncode == 0, result.stdout + result.stderr
    text = read(repo, LEARN)
    assert not MARKER_RE.search(text)
    lines = text.split("\n")
    for bullet in (b_bullet, "- 2026-12-14 — pattern D", "- 2026-12-14 — pattern C"):
        assert lines.count(bullet) == 1, bullet
        assert lines.index("## Patterns") < lines.index(bullet) < lines.index("## Gotchas")
    # lines both sides already had stay as they were (blank lines, headings)
    assert lines.count("") == BASE_LEARN.split("\n").count("")
    assert LEARN not in unmerged(repo) and LEARN in staged(repo)


# --- AC 6 -------------------------------------------------------------------------------------

def test_ac6_no_merge_in_progress(tmp_path):
    repo = make_repo(tmp_path)
    status = git(repo, "status", "--porcelain").stdout
    result = resolve(repo)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "nothing to resolve" in result.stdout.lower()
    assert git(repo, "status", "--porcelain").stdout == status
    assert read(repo, BOARD) == BASE_BOARD and read(repo, LEARN) == BASE_LEARN


def test_ac6_other_file_in_conflict_is_left_alone_and_named(tmp_path):
    repo = make_repo(tmp_path)
    branch(repo, "x", {"notes.txt": lambda t: "x\n"})
    branch(repo, "y", {"notes.txt": lambda t: "y\n"})
    merge_stops(repo, "x", "y")
    notes = read(repo, "notes.txt")
    result = resolve(repo)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "nothing to resolve" in result.stdout.lower()
    assert "notes.txt" in result.stdout
    assert read(repo, "notes.txt") == notes and "notes.txt" in unmerged(repo)
    assert read(repo, BOARD) == BASE_BOARD
    assert git(repo, "status", "--porcelain").stdout == "UU notes.txt\n"


def test_ac6_board_resolved_other_file_named(tmp_path):
    repo = make_repo(tmp_path)
    branch(repo, "x", {BOARD: add_after(T011, "- [ ] **T100** — x"), "notes.txt": lambda t: "x\n"})
    branch(repo, "y", {BOARD: add_after(T011, "- [ ] **T101** — y"), "notes.txt": lambda t: "y\n"})
    merge_stops(repo, "x", "y")
    notes = read(repo, "notes.txt")
    result = resolve(repo)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "notes.txt" in result.stdout
    assert read(repo, "notes.txt") == notes and "notes.txt" in unmerged(repo)
    assert BOARD in staged(repo) and BOARD not in unmerged(repo)


# --- AC 7 -------------------------------------------------------------------------------------

def test_ac7_no_attribute_and_no_merge_config():
    assert not (REPO / ".gitattributes").exists()
    source = SCRIPT.read_text()
    assert "merge=" not in source
    assert ".gitattributes" not in source
    assert '"config"' not in source and "'config'" not in source


# --- AC 8 -------------------------------------------------------------------------------------

def test_ac8_tracks_names_the_command_for_a_stopped_update_merge():
    tracks = (REPO / "docs" / "claude-md" / "tracks.md").read_text()
    start = tracks.index("**The update merge (T422).**")
    paragraph = tracks[start:tracks.index("\n\n", start)]
    assert "python3 scripts/merge_keep_both.py" in paragraph


# --- Edge cases -------------------------------------------------------------------------------

def test_crlf_and_missing_final_newline_are_kept_from_the_current_side(tmp_path):
    board = BASE_BOARD.rstrip("\n").replace("\n", "\r\n")
    repo = make_repo(tmp_path, board=board)
    branch(repo, "x", {BOARD: replace(T011 + "\r\n", T011 + "\r\n- [ ] **T100** — x\r\n")})
    branch(repo, "y", {BOARD: replace(T011 + "\r\n", T011 + "\r\n- [ ] **T101** — y\r\n")})
    merge_stops(repo, "x", "y")
    result = resolve(repo)
    assert result.returncode == 0, result.stdout + result.stderr
    text = read(repo, BOARD)
    assert "\r\n" in text and "\n" not in text.replace("\r\n", "")
    assert not text.endswith("\n")
    found = sections(text.replace("\r\n", "\n"))
    assert found["T100"] == ["### In Progress"] and found["T101"] == ["### In Progress"]


def test_merge_stopped_in_a_linked_worktree(tmp_path):
    repo = make_repo(tmp_path)
    branch(repo, "x", {BOARD: add_after(T011, "- [ ] **T100** — x")})
    branch(repo, "y", {BOARD: add_after(T011, "- [ ] **T101** — y")})
    wt = tmp_path / "wt"
    git(repo, "worktree", "add", "-q", str(wt), "x")
    result = git(wt, "merge", "--no-edit", "y", check=False)
    assert result.returncode != 0
    result = resolve(wt)
    assert result.returncode == 0, result.stdout + result.stderr
    found = sections(read(wt, BOARD))
    assert found["T100"] == ["### In Progress"] and found["T101"] == ["### In Progress"]
    assert BOARD in staged(wt)
    assert read(repo, BOARD) == BASE_BOARD  # the main checkout is not written


# --- Success Criteria 1-2 ----------------------------------------------------------------------

def both_branches(repo, extra_x=None, extra_y=None):
    x_board = [add_after(T011, "- [ ] **T100** — from x | P1")]
    y_board = [add_after(T011, "- [ ] **T101** — from y | P1"),
               replace("- [ ] **T002** — second | P1\n", ""),
               replace("### Done\n", "### Done\n- [x] **T002** — second | P1 | Done\n")]
    branch(repo, "x", {BOARD: chain(*x_board, *(extra_x or [])),
                       LEARN: add_after(PATTERN_A2, "- 2026-12-14 — from x")})
    branch(repo, "y", {BOARD: chain(*y_board, *(extra_y or [])),
                       LEARN: add_after(PATTERN_A2, "- 2026-12-14 — from y")})
    merge_stops(repo, "x", "y")


def test_sc1_full_scenario_resolves_and_commits(tmp_path):
    repo = make_repo(tmp_path)
    both_branches(repo)
    result = resolve(repo)
    assert result.returncode == 0, result.stdout + result.stderr
    board = read(repo, BOARD)
    found = sections(board)
    expected = sections(BASE_BOARD)
    expected["T002"] = ["### Done"]
    expected["T100"] = ["### In Progress"]
    expected["T101"] = ["### In Progress"]
    assert found == expected
    learn = read(repo, LEARN).split("\n")
    assert learn.count("- 2026-12-14 — from x") == 1 and learn.count("- 2026-12-14 — from y") == 1
    assert not MARKER_RE.search(board) and not MARKER_RE.search("\n".join(learn))
    assert {BOARD, LEARN} <= staged(repo) and not unmerged(repo)
    git(repo, "commit", "-q", "--no-edit")


def test_sc2_one_row_changed_on_both_sides_stops_the_board_only(tmp_path):
    repo = make_repo(tmp_path)
    row = "- [ ] **T001** — first | P1"
    both_branches(repo, [replace(row, "- [ ] **T001** — x text | P1")],
                  [replace(row, "- [ ] **T001** — y text | P1")])
    before = read(repo, BOARD)
    result = resolve(repo)
    assert_left_for_a_person(repo, result, "T001")
    assert read(repo, BOARD) == before and MARKER_RE.search(before)
    assert BOARD in unmerged(repo) and BOARD not in staged(repo)


# --- Success Criterion 4: this repo's own board and learnings ----------------------------------

def load_validator(board_path):
    spec = importlib.util.spec_from_file_location(
        "t424_validator", REPO / ".claude" / "hooks" / "pre_agent_validate_guide.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.KANBAN = str(board_path)
    return module


def test_sc4_real_board_and_learnings_merge_and_parse(tmp_path, monkeypatch):
    monkeypatch.setenv("CLAUDE_PROJECT_DIR", str(REPO))
    real_board = (REPO / BOARD).read_bytes().decode()
    real_learn = (REPO / LEARN).read_bytes().decode()
    repo = make_repo(tmp_path, board=real_board, learn=real_learn)
    heading = "### In Progress\n"
    branch(repo, "x", {BOARD: replace(heading, heading + "- [ ] **T9001** — from x | P1\n"),
                       LEARN: replace("## Patterns\n\n", "## Patterns\n\n- 2026-12-15 — from x\n")})
    branch(repo, "y", {BOARD: replace(heading, heading + "- [ ] **T9002** — from y | P1\n"),
                       LEARN: replace("## Patterns\n\n", "## Patterns\n\n- 2026-12-15 — from y\n")})
    merge_stops(repo, "x", "y")
    result = resolve(repo)
    assert result.returncode == 0, result.stdout + result.stderr
    merged = read(repo, BOARD)
    assert not MARKER_RE.search(merged)
    validator = load_validator(repo / BOARD)
    assert validator.find_kanban_section("T9001") == "In Progress"
    assert validator.find_kanban_section("T9002") == "In Progress"
    expected = sections(real_board)
    expected["T9001"] = expected["T9002"] = ["### In Progress"]
    assert sections(merged) == expected
    learn = read(repo, LEARN).split("\n")
    assert learn.count("- 2026-12-15 — from x") == 1 and learn.count("- 2026-12-15 — from y") == 1
    assert {BOARD, LEARN} <= staged(repo) and not unmerged(repo)


# ── review round 1 ───────────────────────────────────────────────────────────────────────────
def _module():
    spec = importlib.util.spec_from_file_location("merge_keep_both_r1", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


R1_BASE = ("# learnings\n\n## Gotchas\n\n## Old entry (2026-01-01)\n\nText of the old entry.\n\n"
           "```\nold code\n```\n\n---\n\n**Files**: .claude/hooks/pre_bash_block_unsafe_merge.py\n")


def test_r1_p0_two_new_entries_with_a_shared_files_line_keep_every_line():
    """R1 P0: a non-bullet line common in the file (a `**Files**:` line) is never dropped."""
    files = "**Files**: .claude/hooks/pre_bash_block_unsafe_merge.py"
    ours = R1_BASE + f"\n## Entry from ours (2026-12-15)\n\nOurs text.\n\n{files}\n"
    theirs = R1_BASE + f"\n## Entry from theirs (2026-12-15)\n\nTheirs text.\n\n{files}\n"
    out = _module().resolve_learnings(R1_BASE, ours, theirs)
    assert out.count(files) == 3 and "Ours text." in out and "Theirs text." in out, out


def test_r1_p0_two_new_entries_each_with_a_code_block_and_a_rule_keep_all_fences():
    """R1 P0: code fences and `---` added by both sides are all kept."""
    ours = R1_BASE + "\n## Ours (2026-12-15)\n\n```\nours code\n```\n\n---\n"
    theirs = R1_BASE + "\n## Theirs (2026-12-15)\n\n```\ntheirs code\n```\n\n---\n"
    out = _module().resolve_learnings(R1_BASE, ours, theirs)
    assert out.count("```") == 6 and out.count("\n---\n") == 3, out


def test_r1_p3_a_board_with_no_last_updated_line_does_not_crash():
    """R1 P3: with no `**Last updated**:` line on any side, the board still resolves."""
    base = "# Kanban\n\n### Todo\n- [ ] **T001** — one | P1\n"
    ours = base + "- [ ] **T002** — two | P1\n"
    theirs = base.replace("### Todo\n", "### Todo\n- [ ] **T003** — three | P1\n")
    out = _module().resolve_board(base, ours, theirs)
    assert all(out.count(f"**{t}**") == 1 for t in ("T001", "T002", "T003")), out
