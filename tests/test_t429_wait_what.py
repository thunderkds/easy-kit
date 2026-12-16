"""T429 - the wait-what skill (AC 1-4) and THIRD_PARTY_NOTICES.md. Structural checks only."""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skills", "wait-what", "SKILL.md")
NOTICES = os.path.join(ROOT, "THIRD_PARTY_NOTICES.md")
CODEX_CAP = 8192


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    assert m, "SKILL.md has no frontmatter"
    return m.group(1), text[m.end():]


def test_ac1_frontmatter_user_only():
    fm, body = frontmatter(read(SKILL))
    assert re.search(r"^name: wait-what$", fm, re.MULTILINE)
    desc = re.search(r"^description:\s*(.+)$", fm, re.MULTILINE).group(1)
    assert "/wait-what" in desc
    assert "did not land" in desc
    assert re.search(r"^disable-model-invocation: true$", fm, re.MULTILINE)
    assert len(body.encode("utf-8")) < CODEX_CAP


def test_ac2_repitch_rules():
    _, body = frontmatter(read(SKILL))
    assert "last reply" in body
    assert re.search(r"[Ll]ead with the answer", body)
    assert "ASD-STE100" in body and "Writing Principles" in body
    assert "PROJECT_SPEC.md" in body and "memory/glossary.md" in body
    for word in ('"not"', '"only"', '"unless"'):
        assert word in body, word
    assert "verbatim" in body
    assert re.search(r"file path", body) and re.search(r"command", body)
    assert re.search(r"one decision or action", body)
    assert re.search(r"[Aa]dd nothing new", body)


def test_ac3_no_tools_no_files():
    _, body = frontmatter(read(SKILL))
    assert re.search(r"[Mm]ake no tool call", body)
    assert re.search(r"[Ww]rite no file", body)


def test_ac4_notice_and_source_pointer():
    text = read(NOTICES)
    assert "mattpocock/skills" in text
    assert "Copyright (c) 2026 Matt Pocock" in text
    assert "Permission is hereby granted, free of charge" in text
    assert 'THE SOFTWARE IS PROVIDED "AS IS"' in text
    for name in ("wait-what", "handoff", "grill-with-docs", "tdd", "diagnose",
                 "to-issues", "git-guardrails-claude-code",
                 "write-better-skill"):  # memory/decisions.md: ported from writing-great-skills
        assert f"`{name}`" in text, name
    _, body = frontmatter(read(SKILL))
    assert "mattpocock/skills" in body
    assert "THIRD_PARTY_NOTICES.md" in body
