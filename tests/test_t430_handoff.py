"""T430 - the handoff skill (AC 1-5). Structural checks only."""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skills", "handoff", "SKILL.md")
CODEX_CAP = 8192
SECTIONS = ("Goal", "In flight", "Decisions", "Waiting on the owner", "Next step",
            "Suggested skills", "Re-check first")


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    assert m, "SKILL.md has no frontmatter"
    return m.group(1), text[m.end():]


def body():
    return frontmatter(read(SKILL))[1]


def test_ac1_frontmatter_user_only():
    fm, b = frontmatter(read(SKILL))
    assert re.search(r"^name: handoff$", fm, re.MULTILINE)
    desc = re.search(r"^description:\s*(.+)$", fm, re.MULTILINE).group(1)
    assert "/handoff" in desc
    assert "another session" in desc
    assert re.search(r"^disable-model-invocation: true$", fm, re.MULTILINE)
    assert len(b.encode("utf-8")) < CODEX_CAP


def test_ac2_fixed_sections_in_order():
    b = body()
    heads = [b.index(f"## {s}\n") for s in SECTIONS]  # the document template's headings
    assert heads == sorted(heads), "sections out of order"
    for field in ("Task ID", "branch", "worktree path", "last commit"):
        assert field in b, field
    assert "who decided" in b
    assert re.search(r"owner's exact words", b)


def test_ac3_pointers_recheck_and_relayed_approvals():
    b = body()
    assert re.search(r"by path or hash", b)
    assert re.search(r"never copy", b, re.IGNORECASE)
    assert "`wake`" in b
    assert re.search(r"re-check git and the board", b)
    assert re.search(r"relayed approval.*never an approval", b, re.IGNORECASE | re.DOTALL)
    assert "unverified" in b


def test_ac4_written_outside_the_repo_and_redacted():
    b = body()
    assert "scratchpad" in b and "$TMPDIR" in b and "/tmp" in b
    assert "handoff-<YYYY-MM-DD>-<short session id>.md" in b
    assert re.search(r"[Nn]ever write it inside the repo", b)
    assert re.search(r"full absolute path", b)
    for word in ("secrets", "tokens", ".env", "personal data"):
        assert word in b, word


def test_ac5_source_and_notice():
    b = body()
    assert "mattpocock/skills" in b and "MIT" in b
    assert "THIRD_PARTY_NOTICES.md" in b
