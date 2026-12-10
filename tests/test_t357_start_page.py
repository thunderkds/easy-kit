"""T357: `site/start.html`, the "minimum you need to know" page (`tasks/TASK_GUIDE_T357.md`)."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
PAGE = SITE / "start.html"
TOPICS = [("track", "Track"), ("session-tag", "Session tag"), ("task-guide", "Task guide"),
          ("board", "Board"), ("merge-gate", "Merge gate")]


def _page():
    return PAGE.read_text(encoding="utf-8")


def test_ac1_ac2_exactly_the_five_topic_sections_in_order():
    page = _page()
    assert re.findall(r'<section id="([^"]+)">\s*<h2>([^<]+)</h2>', page) == TOPICS
    # no sixth topic, under any markup
    assert len(re.findall(r"<section\b", page)) == 5
    assert len(re.findall(r"<h2\b", page)) == 5
    assert not re.search(r"<h[3-6]\b", page)


def test_ac3_index_and_readme_link_to_the_page():
    index = (SITE / "index.html").read_text(encoding="utf-8")
    assert 'href="start.html"' in re.search(r"<body\b.*</body>", index, re.S).group(0)
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "](https://personal-agentic-claude.vercel.app/start.html)" in readme


def test_every_local_link_resolves_and_one_leads_back():
    links = re.findall(r'(?:href|src)="([^"]+)"', _page())
    local = [link for link in links if not link.startswith(("https://", "data:"))]
    assert "index.html" in local
    for link in local:
        name, _, anchor = link.partition("#")
        target = SITE / name if name else PAGE
        assert target.is_file(), link
        if anchor:
            assert f'id="{anchor}"' in target.read_text(encoding="utf-8"), link


def test_ac4_the_names_the_page_states_exist_in_the_doctrine():
    doctrine = "".join((ROOT / p).read_text(encoding="utf-8")
                       for p in ("AGENTS.md", "docs/claude-md/tracks.md"))
    codes = re.findall(r"<code>([^<]+)</code>", _page())
    assert codes
    for code in codes:
        assert code.replace("&lt;", "<").replace("&gt;", ">") in doctrine, code


def test_ac5_theme_only_no_script_nothing_from_another_host():
    page = _page()
    assert '<link rel="stylesheet" href="theme.css">' in page
    assert not re.search(r"<(script|style|img|iframe)\b|\sstyle=", page)
    loads = re.findall(r'<link\b[^>]*href="([^"]+)"', page) + re.findall(r'\ssrc="([^"]+)"', page)
    assert all(x == "theme.css" or x.startswith("data:") for x in loads), loads
