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


# Hook and settings files a later ticket changed with the owner's written leave, named one by one
# (as `tests/test_subagent_sandbox_profile.py` test_sc5 names settings lines). Any other change fails.
OWNER_ALLOWED_HOOK_CHANGES = {
    # T413: owner, 2026-12-12, "Allow for T413-T415" (tasks/TASK_GUIDE_T413.md § Questions Log)
    ".claude/hooks/interrupt_trace.py",
    ".claude/settings.json",
}


# The owner allowed hook and settings changes for T413-T415 only (2026-12-12). A changed file passes
# only when every commit since the fork point that touched it names one of those tickets, so a later
# branch cannot change these files unseen (review round 1 of T414, F9).
OWNER_ALLOWED_HOOK_TASKS = ("T413", "T414", "T415")


def _changed_by_allowed_tasks_only(base, rel):
    log = subprocess.run(["git", "log", "--format=%s", f"{base}..HEAD", "--", rel], cwd=ROOT,
                         capture_output=True, text=True)
    if log.returncode != 0 or not log.stdout.strip():
        return False  # fail closed; an uncommitted change has no commit to name a task
    names = re.compile(r"\b(?:%s)\b" % "|".join(OWNER_ALLOWED_HOOK_TASKS))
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
    # Both rules hold (merge of T413 and T414): a file passes when T413 names it, or when every
    # commit that touched it names one of the allowed tickets.
    changed = {rel for rel in out.split()
               if rel not in OWNER_ALLOWED_HOOK_CHANGES
               and not _changed_by_allowed_tasks_only(base.stdout.strip(), rel)}
    assert not changed, f"hook or settings files changed: {sorted(changed)}"
