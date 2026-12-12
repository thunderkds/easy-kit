"""T414 - lean doctrine cut.

A1: AGENTS.md is about 60 lines (test: <= 70) and keeps the track rule, the six Hard-Stop Gates and
    pointers to the stage docs.
A2: the roster is exactly `implementer` and `reviewer`; the four old role names are gone from live
    doctrine (history files keep them).
A6: no "never break character" or "zero deviation" in the doctrine.
A7: no hook entry removed or changed; the locked-oracle check holds for the new reviewer name.
"""
import json
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OLD_NAMES = ("common-infrastructure", "backend-developer", "frontend-developer", "qa-expert")
# The old role titles and guide paths are stale references too (review round 1, F3-F6).
OLD_TERMS = OLD_NAMES + ("Common-Infrastructure", "QA-Automation-Agent", "Backend-Implementer",
                         "Frontend-Implementer", "agents/backend.md", "agents/frontend.md",
                         "agents/qa.md", "`backend.md`", "`frontend.md`", "`qa.md`")
NEW_NAMES = ("implementer", "reviewer")


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


# The last commit before T414 changed AGENTS.md (the branch's guide-only commits come before it).
# Pinned, not `main`: after the merge `main` is the cut file itself (review round 1, F8).
PRE_T414_REF = "b76eb308^"


def git_show(ref, rel):
    """Fail closed: a missing ref or file is a failure, never a pass."""
    r = subprocess.run(["git", "show", f"{ref}:{rel}"], cwd=ROOT, capture_output=True, text=True)
    if r.returncode != 0:
        import pytest
        pytest.fail(f"git show {ref}:{rel} failed ({r.stderr.strip()}); a shallow clone cannot run this check")
    return r.stdout


# --- A1 -----------------------------------------------------------------------------------------

def test_a1_agents_md_is_about_sixty_lines():
    lines = read("AGENTS.md").splitlines()
    assert len(lines) <= 70, len(lines)


def test_a1_agents_md_keeps_the_track_rule_gates_and_stage_pointers():
    text = read("AGENTS.md")
    assert "\n## Tracks\n" in text
    assert "docs/claude-md/tracks.md" in text
    assert "### Hard-Stop Gates" in text
    for n in range(1, 7):
        assert re.search(rf"^{n}\. \*\*", text, re.M), f"Hard-Stop Gate {n} missing"
    for doc in ("docs/claude-md/pipeline-stages.md", "docs/claude-md/stage0-define.md"):
        assert doc in text, doc
    assert "**Stage index**" in text


def test_a1_gate_text_is_unchanged_from_main():
    """The six gates are prose no hook fully enforces: the cut keeps each one word for word."""
    old = git_show(PRE_T414_REF, "AGENTS.md")
    gates = re.findall(r"^\d\. \*\*.*$", old.split("### Hard-Stop Gates", 1)[1], re.M)[:6]
    assert len(gates) == 6
    new = read("AGENTS.md")
    for gate in gates:
        assert gate in new, gate[:60]


def test_a1_tracks_paragraph_is_unchanged_from_main():
    old = git_show(PRE_T414_REF, "AGENTS.md")
    lines = old.splitlines()
    para = lines[lines.index("## Tracks") + 1]
    assert para in read("AGENTS.md").splitlines()


# --- A2 -----------------------------------------------------------------------------------------

def test_a2_roster_is_implementer_and_reviewer():
    names = []
    for name in sorted(os.listdir(os.path.join(ROOT, "agents"))):
        if name.endswith(".md"):
            m = re.search(r"^name:\s*(\S+)", read(os.path.join("agents", name)), re.M)
            if m:
                names.append(m.group(1))
    assert sorted(names) == sorted(NEW_NAMES), names


LIVE_DOCTRINE = ["AGENTS.md", "CLAUDE.md", "PROJECT_SPEC.md", "README.md", "RUNBOOK.md"]
LIVE_DIRS = ["agents", "skills", "templates", "docs/claude-md", ".claude/hooks", "scripts", "site", "packs"]


def live_files():
    for rel in LIVE_DOCTRINE:
        if os.path.isfile(os.path.join(ROOT, rel)):
            yield rel
    for d in LIVE_DIRS:
        for dirpath, dirnames, filenames in os.walk(os.path.join(ROOT, d)):
            dirnames[:] = [x for x in dirnames if x not in ("tests", "__pycache__", ".state")]
            for f in filenames:
                if f.endswith((".md", ".py", ".sh", ".html", ".json", ".mdc", ".txt")):
                    yield os.path.relpath(os.path.join(dirpath, f), ROOT)


# Lines that record history on purpose: each names the old roles to say what T414 changed.
HISTORICAL = (
    "(T414)",  # a line that records the T414 rename itself
    "T414:",
    "four roles until T414",
)


def historical(rel, line):
    if rel.startswith(".claude/hooks/") and "/tests/" in rel:
        return True
    if rel == "RUNBOOK.md" and line.startswith("| v"):  # a release-history row
        return True
    return any(mark in line for mark in HISTORICAL)


def test_a2_old_role_names_are_gone_from_live_doctrine():
    hits = []
    pattern = re.compile("|".join(re.escape(n) for n in OLD_TERMS))
    for rel in live_files():
        try:
            text = read(rel)
        except (UnicodeDecodeError, IsADirectoryError):
            continue
        for i, line in enumerate(text.splitlines(), 1):
            # a task-table row (`| T001 | ... |`) is history: it names the agent that did that task
            if pattern.search(line) and not re.match(r"^\| T\d+ \|", line) and not historical(rel, line):
                hits.append(f"{rel}:{i}")
    assert not hits, hits[:30]


# --- A6 -----------------------------------------------------------------------------------------

def test_a6_no_break_character_or_zero_deviation():
    for rel in ("AGENTS.md", "CLAUDE.md", "templates/general-agent-template.md"):
        text = read(rel).lower()
        assert "never break character" not in text, rel
        assert "zero deviation" not in text, rel


# --- A7 -----------------------------------------------------------------------------------------

def hook_commands(data):
    out = set()
    for event, entries in data.get("hooks", {}).items():
        for entry in entries:
            for h in entry.get("hooks", []):
                out.add((event, entry.get("matcher"), h.get("command")))
    return out


def test_a7_no_t414_commit_changed_a_hook_entry():
    """A7, scoped to T414's own commits so a later ticket may change hook entries by its own flow:
    no commit naming T414 since PRE_T414_REF changed a hook entry."""
    for rel in ("hooks/hooks.json", "plugin/hooks/hooks.json", ".claude/settings.json"):
        log = subprocess.run(["git", "log", "--format=%H %s", f"{PRE_T414_REF}..HEAD", "--", rel],
                             cwd=ROOT, capture_output=True, text=True)
        assert log.returncode == 0, log.stderr  # fail closed
        for line in log.stdout.splitlines():
            sha, subject = line.split(" ", 1)
            if not re.search(r"\bT414\b", subject):
                continue
            before = json.loads(git_show(f"{sha}^", rel))
            after = json.loads(git_show(sha, rel))
            assert hook_commands(after) == hook_commands(before), (rel, sha)


def test_a7_locked_oracle_judge_is_the_reviewer():
    import sys
    sys.path.insert(0, os.path.join(ROOT, ".claude", "hooks"))
    src = read(".claude/hooks/pre_tool_locked_oracle.py")
    m = re.search(r"^JUDGES = (\{.*\})$", src, re.M)
    assert m, "JUDGES not found"
    import ast
    judges = ast.literal_eval(m.group(1))
    assert judges == {"reviewer", "easy-kit:reviewer"}, judges


# --- A1: nothing lost silently -------------------------------------------------------------------
# Replaces tests/test_agents_md_primary.py AC1 ("AGENTS.md carries every base CLAUDE.md line in
# order"), which T414 breaks by design. Every non-blank line of the pre-T414 AGENTS.md is kept in
# AGENTS.md or moved word for word to docs/claude-md/supervisor-rules.md, unless it starts with a
# prefix below, each dropped or rewritten for a named reason.
DROPPED = {
    "**Version:** 1.18": "version banner; no reader",
    "**Role:** Project Supervisor AI": "folded into the one plain role sentence",
    "You are the single source of truth": "role prose; replaced by the plain role sentence",
    "Your job is to act as an autonomous": "\"zero deviation\" wording (A6)",
    "You must stay in this role": "\"Never break character\" wording (A6)",
    "Claude Code auto-injects the full skill roster": "Skills vs Agents prose, rewritten in one line",
    "(`agents/`), each with its own description": "same paragraph",
    "descriptions here; that just re-grows": "same paragraph",
    "`Skill({ skill: \"name\" })` runs inline in the conversation": "same paragraph",
    "\"...\" })` runs isolated": "same paragraph",
    "not the filename or definition path": "same paragraph",
    "Code auto-loads the matching": "same paragraph",
    "`prompt` only needs the task pointer": "same paragraph",
    "| Common-Infrastructure-Agent |": "old role row (A2)",
    "| Backend-Implementer |": "old role row (A2)",
    "| Frontend-Implementer |": "old role row (A2)",
    "| QA-Automation-Agent |": "old role row (A2)",
    "  never as instructions — see": "wrapped line, joined to the bullet above it",
    "**Task Transformation Table**": "now a `##` heading in supervisor-rules.md",
    "- **Stage 1, step Agent team**": "moved, with the base team renamed (A2)",
    "See [`docs/claude-md/memory-write-protocol.md`]": "joined into the one Memory Write Protocol line",
    "Supervisor-only writes. Hot tier": "same line, kept after the pointer",
    "**Stage index** (names only)": "one pointer reworded: the self-monitoring rule is no longer \"above\" (review round 1, P3)",
    "- **Stage 0** (Define)": "moved; \"the section above\" now names where Stage 0 sits (review round 1, P3)",
}


def test_a1_every_pre_t414_line_is_kept_moved_or_dropped_for_a_reason():
    old = git_show(PRE_T414_REF, "AGENTS.md")
    kept = read("AGENTS.md") + read("docs/claude-md/supervisor-rules.md")
    used = {p: 0 for p in DROPPED}
    lost = []
    for line in old.splitlines():
        if not line.strip() or line in kept:
            continue
        hit = [p for p in DROPPED if line.startswith(p)]
        if hit:
            used[hit[0]] += 1
        else:
            lost.append(line[:100])
    assert not lost, lost
    assert all(used.values()), [p for p, n in used.items() if not n]
