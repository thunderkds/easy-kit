"""T356 — the middle track: a review-only track for medium changes ("do it, I'll review the PR").

AC 1 — `docs/claude-md/tracks.md` `## Middle track`: user-chosen, eligibility, flow, drops/keeps,
       move-up rule, Gates table, announcement.
AC 2 — `templates/TASK_GUIDE_middle_template.md` carries the sections the guide hook requires.
AC 3 — `AGENTS.md` `## Tracks` names the middle track and points at tracks.md.
AC 4 — `PROJECT_SPEC.md` glossary has a `Middle track` row with a "Not ..." line.
AC 5 — a `| Track: middle` board row reads as extended to the hooks (reviewer and verify gates hold).
AC 6 — no hook or settings file changes on the branch.

Run with: python3 -m pytest tests/test_t356_middle_track.py -v
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOOKS = ROOT / ".claude" / "hooks"
sys.path.insert(0, str(HOOKS / "lib"))
sys.path.insert(0, str(HOOKS))

TRACKS_MD = ROOT / "docs" / "claude-md" / "tracks.md"
TEMPLATE = ROOT / "templates" / "TASK_GUIDE_middle_template.md"
AGENTS_MD = ROOT / "AGENTS.md"
SPEC = ROOT / "PROJECT_SPEC.md"


def _section(text, heading):
    m = re.search(rf"^## {re.escape(heading)}[ \t]*$(.*?)(?=^## |\Z)", text, re.DOTALL | re.MULTILINE)
    return m.group(1) if m else None


def _norm(t):
    return re.sub(r"\s+", " ", t)


def test_ac1_tracks_md_has_middle_track_section():
    body = _section(TRACKS_MD.read_text(encoding="utf-8"), "Middle track")
    assert body is not None, "tracks.md has no `## Middle track` section"
    flat = _norm(body)
    # chosen by the user only, never offered
    assert "`middle`" in flat
    assert "never picks it" in flat and "never offers it" in flat
    # eligibility: only C2 and/or Risk Medium; the other rule rows keep extended
    for word in ("C3", "Risk High", "Gate-2 word", "user data", "UI component"):
        assert word in flat, f"eligibility misses {word!r}"
    # the flow keeps the guide, the reviewer spawn and auto verify
    assert "templates/TASK_GUIDE_middle_template.md" in flat
    assert "Reviewer: <ID>" in flat
    assert "stop_auto_verify.py --start <ID>" in flat
    assert "| Track: middle" in flat
    # drops, and the move-up rule for a Debate or a resolve-question fan-out
    assert "Debate" in flat and "resolve-question" in flat
    assert "moves the task up" in flat
    # announcement and gates table
    assert "Track: middle —" in flat
    for gate in ("1. No TASK_GUIDE = no work", "5. No tests = not done", "6. UI evidence"):
        assert gate in body, f"Gates table misses {gate!r}"
    # no hook change is part of the design
    assert ".claude/hooks/" in flat


def test_ac1_intro_names_three_tracks():
    head = TRACKS_MD.read_text(encoding="utf-8").split("## Track rule", 1)[0]
    assert "**Middle track**" in head


def test_ac2_template_passes_guide_hook_sections():
    from guide_sections import REQUIRED_SECTIONS, missing_guide_sections
    text = TEMPLATE.read_text(encoding="utf-8")
    for heading in REQUIRED_SECTIONS + ("Test Plan",):
        assert re.search(rf"^##+ {re.escape(heading)}\s*$", text, re.MULTILINE), heading
    filled = re.sub(r"\[[^\]\n]*\]", "filled text", text)
    assert missing_guide_sections(filled) == []


def test_ac3_agents_md_names_middle_track():
    body = _section(AGENTS_MD.read_text(encoding="utf-8"), "Tracks")
    flat = _norm(body)
    assert "**middle track**" in flat and "`middle`" in flat
    assert "docs/claude-md/tracks.md" in flat


def test_ac4_glossary_row():
    rows = [l for l in SPEC.read_text(encoding="utf-8").splitlines() if l.startswith("| Middle track |")]
    assert len(rows) == 1
    assert "**Not " in rows[0]


def test_ac5_middle_row_reads_as_extended():
    import auto_mode
    row = "- [ ] **T999** — x | common-infrastructure | C2 | Risk: Medium | P2 | Track: middle"
    assert not auto_mode.MINIMAL_ROW.search(row)
    # stop_review_reminder.py runs main() on import, so read its marker from the source
    src = (HOOKS / "stop_review_reminder.py").read_text(encoding="utf-8")
    m = re.search(r'MINIMAL_TRACK_MARKER = re\.compile\(r"(.+?)", re\.IGNORECASE\)', src)
    assert m, "stop_review_reminder.py MINIMAL_TRACK_MARKER not found"
    assert re.compile(m.group(1), re.IGNORECASE).search("| Track: minimal")
    assert not re.compile(m.group(1), re.IGNORECASE).search(row)


# The owner allowed hook and settings changes for T413-T415 only (2026-12-12), extended on 2026-12-14
# to T422-T425, the sub-tickets of T415, for those tickets only ("The owner answered Q187 with option
# 1 … extends the hook leave from T413-T415 to T422-T425, for those tickets only"). A changed file
# passes only when every commit since the fork point that touched it names one of those tickets, so a
# later branch cannot change these files unseen (review round 1 of T414, F9).
OWNER_ALLOWED_HOOK_TASKS = ("T413", "T414", "T415", "T422", "T423", "T424", "T425")
# A narrower leave, for named paths only. T389: the owner, 2026-12-10, "The owner allows the edit of
# .claude/hooks/pre_bash_block_unsafe_merge.py for rule A (cf712e78)"; the four test files are the
# ones T389 changed for it (review round 8 of T389, R8-1: a folder prefix would let T389 change the
# other hooks' tests). A T389 commit to any other hook or settings file still fails.
OWNER_ALLOWED_HOOK_PATHS = {
    # T421: the owner, 2026-12-16, "yes" to leave for this one hook file (rule A for an unread
    # push or pull), plus its own new test file.
    "T421": (".claude/hooks/pre_bash_block_unsafe_merge.py",
             ".claude/hooks/tests/test_t421_unread_push_pull.py",
             ".claude/hooks/tests/merge_gate_guard.py",
             ".claude/hooks/tests/test_merge_gate_guard.py"),
    "T389": (".claude/hooks/pre_bash_block_unsafe_merge.py",
             ".claude/hooks/tests/merge_gate_guard.py",
             ".claude/hooks/tests/test_merge_gate_guard.py",
             ".claude/hooks/tests/test_merge_gate_t210.py",
             ".claude/hooks/tests/test_t389_merged_ref.py"),
}


def _allowed_tasks(rel):
    """The tickets whose commits may change `rel`: the leave's tickets (T413-T415, T422-T425) for every file, a path leave for its paths."""
    return list(OWNER_ALLOWED_HOOK_TASKS) + [
        task for task, paths in OWNER_ALLOWED_HOOK_PATHS.items()
        if rel in paths]


def test_ac6_a_path_leave_covers_only_its_paths():
    assert "T389" in _allowed_tasks(".claude/hooks/pre_bash_block_unsafe_merge.py")
    assert "T389" in _allowed_tasks(".claude/hooks/tests/test_t389_merged_ref.py")
    for rel in (".claude/hooks/stop_review_reminder.py", ".claude/settings.json",
                ".claude/settings.local.json", ".claude/hooks/pre_bash_block_unsafe_merge.py.bak",
                ".claude/hooks/lib/verify_record.py", ".claude/hooks/tests/test_locked_oracle.py",
                ".claude/hooks/tests/conftest.py"):
        assert "T389" not in _allowed_tasks(rel), rel
    assert _allowed_tasks(".claude/hooks/stop_review_reminder.py") == list(OWNER_ALLOWED_HOOK_TASKS)


def _changed_by_allowed_tasks_only(base, rel):
    log = subprocess.run(["git", "log", "--format=%s", f"{base}..HEAD", "--", rel], cwd=ROOT,
                         capture_output=True, text=True)
    if log.returncode != 0 or not log.stdout.strip():
        return False  # fail closed; an uncommitted change has no commit to name a task
    names = re.compile(r"\b(?:%s)\b" % "|".join(_allowed_tasks(rel)))
    return all(names.search(subject) for subject in log.stdout.splitlines())


def test_ac6_no_hook_or_settings_change():
    base = subprocess.run(["git", "merge-base", "HEAD", "main"], cwd=ROOT,
                          capture_output=True, text=True)
    if base.returncode != 0:
        return  # no main to compare against (shallow copy): nothing to check
    out = subprocess.run(
        ["git", "diff", "--name-only", base.stdout.strip(), "--",
         ".claude/hooks", ".claude/settings.json", ".claude/settings.local.json"],
        cwd=ROOT, capture_output=True, text=True, check=True).stdout
    # T413's two files (`interrupt_trace.py`, the `settings.json` entry) pass by this rule too: their
    # only commit names T413 (review round 3 of T413, R3-1: a named list would let later tickets in).
    changed = {rel for rel in out.split() if not _changed_by_allowed_tasks_only(base.stdout.strip(), rel)}
    assert not changed, f"hook or settings files changed: {sorted(changed)}"
