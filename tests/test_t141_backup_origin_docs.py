#!/usr/bin/env python3
"""T141 - a backup's name is the last kit installed, not the version the edit started from.

After `[s]kip`, Update still records the new `kit_commit`, so a later backup of the skipped file is
named after that later kit run. The site's Update section and the RUNBOOK must say so.

Run with: python3 -m pytest tests/test_t141_backup_origin_docs.py -q
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _plain(text):
    return " ".join(re.sub(r"<[^>]+>|`", "", text).split())


def test_the_runbook_backup_row_says_whose_version_names_the_backup():
    rows = [line for line in (ROOT / "RUNBOOK.md").read_text(encoding="utf-8").splitlines()
            if line.startswith("| `*.bak-*`")]
    assert len(rows) == 1
    assert "not the version your edit started from" in _plain(rows[0])
    assert "after a [s]kip" in _plain(rows[0])


def test_the_site_update_section_says_whose_version_names_the_backup():
    page = (ROOT / "site" / "docs.html").read_text(encoding="utf-8")
    start = page.index("<summary>Where the hashes are recorded</summary>")
    fold = _plain(page[start:page.index("</details>", start)])
    assert "not the version your edit started from" in fold
    assert "after a skip" in fold
