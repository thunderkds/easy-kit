"""T117 — the `select-packs` skill recommends packs and activates the approved ones.

The activation block of the skill is run here, on copies of the real catalog, so
the collision refusal, the verbatim copy and the untouched lock file are checked
on behaviour and not only on wording.
"""
import filecmp
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "select-packs" / "SKILL.md"
PACKS = ROOT / "packs"
PACK_NAMES = sorted(p.parent.name for p in PACKS.glob("*/PACK.md"))
CODEX_CAP_BYTES = 8192
DOCTRINE = [
    "AGENTS.md",
    "CLAUDE.md",
    "CLAUDE_LEGACY.md",
    "docs/claude-md/pipeline-stages.md",
    "docs/claude-md/folder-structure.md",
    "templates/PACK_template.md",
    *sorted(str(p.relative_to(ROOT)) for p in PACKS.glob("*/PACK.md")),
]


def text():
    return SKILL.read_text(encoding="utf-8")


def flat():
    return re.sub(r"\s+", " ", text())


def activation_script():
    blocks = re.findall(r"^sh -s -- \"?<pack>\"? <<'SH'\n(.*?)^SH$", text(),
                        re.MULTILINE | re.DOTALL)
    assert len(blocks) == 1, "the skill holds exactly one activation block"
    return blocks[0]


def activate(project, pack):
    return subprocess.run(["sh", "-s", "--", pack], input=activation_script(),
                          cwd=project, capture_output=True, text=True)


@pytest.fixture()
def project(tmp_path):
    shutil.copytree(PACKS, tmp_path / "packs", symlinks=True)
    (tmp_path / "agents").mkdir()
    (tmp_path / "skills").mkdir()
    lock = tmp_path / ".claude" / "harness-lock.json"
    lock.parent.mkdir()
    lock.write_text('{"files": {}}\n', encoding="utf-8")
    return tmp_path


def snapshot(project):
    return {str(p.relative_to(project)): p.read_bytes()
            for p in sorted(project.rglob("*")) if p.is_file()}


def pack_files(pack):
    base = PACKS / pack
    return [p for sub in ("agents", "skills") for p in sorted((base / sub).rglob("*"))
            if p.is_file()]


def test_the_catalog_is_not_empty():
    assert "mobile" in PACK_NAMES and len(PACK_NAMES) >= 2


# AC1
def test_ac1_skill_fits_codex():
    assert SKILL.is_file()
    assert len(SKILL.read_bytes()) <= CODEX_CAP_BYTES


# AC2
@pytest.mark.parametrize("pack", PACK_NAMES)
def test_ac2_no_pack_name_is_hardcoded(pack):
    assert not re.search(r"(?<![\w-])%s(?![\w-])" % re.escape(pack), text(), re.IGNORECASE)


def test_ac2_discovery_reads_every_pack_file():
    assert "packs/*/PACK.md" in text()


# AC3, AC4, AC5
def test_ac3_stops_without_a_business_domain():
    assert "`PRD.md`" in text() and "`PROJECT_SPEC.md`" in text()
    assert "If neither exists, stop and say that Stage 0 must run first." in flat()


def test_ac4_every_verdict_cites_the_pack_file():
    assert "Quote the line of that `PACK.md` that justifies it" in flat()
    assert "quote the `Do NOT select` line" in flat()


def test_ac5_the_client_chooses_and_nothing_is_copied_first():
    assert "AskUserQuestion" in text() and "multiSelect" in text()
    assert "`None`" in text()
    assert "Copy nothing before the client answers." in flat()


def test_auto_mode_never_activates():
    assert "In `[auto]`, `[admin]` or `[ticket]` mode, ask nothing and copy nothing." in flat()


# AC6 — behaviour
@pytest.mark.parametrize("pack", PACK_NAMES)
def test_ac6_activation_copies_the_pack_verbatim(project, pack):
    result = activate(project, pack)
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "activated: %s" % pack
    files = pack_files(pack)
    assert files
    for source in files:
        copy = project / source.relative_to(PACKS / pack)
        assert filecmp.cmp(source, copy, shallow=False), copy
    assert not (project / "PACK.md").exists()


@pytest.mark.parametrize("taken", ["agents/mobile-developer.md", "skills/ui-accessibility/SKILL.md"])
def test_ac6_a_taken_name_refuses_the_whole_pack(project, taken):
    path = project / taken
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("the project's own file\n", encoding="utf-8")
    before = snapshot(project)
    result = activate(project, "mobile")
    assert result.returncode == 1
    assert result.stdout.startswith("refused: mobile")
    name = "/".join(taken.split("/")[:2])
    assert name in result.stdout
    assert "nothing of this pack was copied" in result.stdout
    assert snapshot(project) == before


def test_ac6_a_broken_link_counts_as_taken(project):
    (project / "agents" / "mobile-developer.md").symlink_to("nowhere.md")
    result = activate(project, "mobile")
    assert result.returncode == 1 and result.stdout.startswith("refused: mobile")
    assert not (project / "agents" / "nowhere.md").exists()
    assert not any((project / "skills").iterdir())


def test_an_active_pack_is_reported_and_left_alone(project):
    assert activate(project, "mobile").returncode == 0
    before = snapshot(project)
    result = activate(project, "mobile")
    assert result.returncode == 0
    assert result.stdout.strip() == "already active: mobile"
    assert snapshot(project) == before


def test_ac6_an_agent_name_under_another_file_is_taken(project):
    (project / "agents" / "mine.md").write_text('---\nname: "mobile-developer"\n---\n', encoding="utf-8")
    before = snapshot(project)
    result = activate(project, "mobile")
    assert result.returncode == 1 and result.stdout.startswith("refused: mobile")
    assert "agents/mine.md(name:mobile-developer)" in result.stdout
    assert snapshot(project) == before


@pytest.mark.parametrize("line", ["name: 'mobile-developer'", "name: mobile-developer # mine"])
def test_r2_3_a_quoted_or_commented_agent_name_is_taken(project, line):
    (project / "agents" / "mine.md").write_text("---\n%s\n---\n" % line, encoding="utf-8")
    before = snapshot(project)
    result = activate(project, "mobile")
    assert result.returncode == 1 and "agents/mine.md(name:mobile-developer)" in result.stdout
    assert snapshot(project) == before


def test_r2_3_a_skill_name_under_another_folder_is_taken(project):
    (project / "skills" / "my-ui").mkdir()
    (project / "skills" / "my-ui" / "SKILL.md").write_text("---\nname: ui-accessibility\n---\n",
                                                           encoding="utf-8")
    before = snapshot(project)
    result = activate(project, "mobile")
    assert result.returncode == 1 and "skills/my-ui/SKILL.md(name:ui-accessibility)" in result.stdout
    assert snapshot(project) == before


def test_r5_1_a_crlf_agent_name_is_taken(project):
    (project / "agents" / "mine.md").write_bytes(b"---\r\nname: mobile-developer\r\n---\r\n")
    before = snapshot(project)
    result = activate(project, "mobile")
    assert result.returncode == 1 and "agents/mine.md(name:mobile-developer)" in result.stdout
    assert snapshot(project) == before


def test_r5_1_a_crlf_skill_name_is_taken(project):
    (project / "skills" / "my-ui").mkdir()
    (project / "skills" / "my-ui" / "SKILL.md").write_bytes(b"---\r\nname: ui-accessibility\r\n---\r\n")
    before = snapshot(project)
    result = activate(project, "mobile")
    assert result.returncode == 1 and "skills/my-ui/SKILL.md(name:ui-accessibility)" in result.stdout
    assert snapshot(project) == before


def test_r2_3_the_kit_skills_do_not_refuse_a_pack(project):
    for source in (ROOT / "skills").iterdir():
        if (source / "SKILL.md").is_file() and not source.is_symlink():
            shutil.copytree(source, project / "skills" / source.name)
    for pack in PACK_NAMES:
        assert activate(project, pack).stdout.strip() == "activated: %s" % pack


def test_other_agent_names_do_not_refuse(project):
    for source in (ROOT / "agents").glob("*.md"):
        shutil.copy(source, project / "agents")
    for pack in PACK_NAMES:
        assert activate(project, pack).stdout.strip() == "activated: %s" % pack


def test_a_failed_copy_says_what_was_copied(project):
    (project / "packs" / "mobile" / "skills" / "ui-accessibility" / "SKILL.md").chmod(0)
    result = activate(project, "mobile")
    if result.returncode == 0:
        pytest.skip("running as a user that can read an unreadable file")
    assert result.returncode == 3
    assert result.stdout.startswith("copy failed: skills/ui-accessibility")
    assert "agents/mobile-developer.md" in result.stdout


def test_a_half_copied_pack_is_refused(project):
    shutil.copy(PACKS / "mobile" / "agents" / "mobile-developer.md", project / "agents")
    result = activate(project, "mobile")
    assert result.returncode == 1 and result.stdout.startswith("refused: mobile")
    assert not any((project / "skills").iterdir())


@pytest.mark.parametrize("bad", ["", "..", "../mobile", "no-such-pack", "Mobile"])
def test_a_bad_pack_name_copies_nothing(project, bad):
    before = snapshot(project)
    result = activate(project, bad)
    assert result.returncode == 2
    assert snapshot(project) == before


# AC7
def test_ac7_activation_leaves_the_lock_alone(project):
    lock = project / ".claude" / "harness-lock.json"
    before = lock.read_bytes()
    assert activate(project, "mobile").returncode == 0
    assert lock.read_bytes() == before
    assert "Add no entry to `.claude/harness-lock.json`" in flat()
    assert "the next Update would delete" in flat()


def test_the_skill_says_codex_gets_activated_skills_at_the_next_update():
    # T396 (merged 17587ea0): Update and Reinstall project the project's own skills into .codex/skills/.
    assert "A Codex project does not get an activated pack's skills yet." not in flat()
    assert "the next Update or Reinstall copies the activated skills into `.codex/skills/`" in flat()
    assert "A skill over Codex's 8 KB cap is skipped there, with a warning that names it." in flat()
    assert "Do not copy them there by hand: every Update rebuilds that folder." in flat()


# AC8
def test_ac8_the_supervisor_records_the_activation():
    assert "`memory/decisions.md`" in text()
    assert "the packs chosen, the reasons with their `PACK.md` citations, and the date" in flat()


# AC9
@pytest.mark.parametrize("rel", DOCTRINE)
def test_ac9_no_doc_offers_an_install_flag(rel):
    assert "--pack" not in (ROOT / rel).read_text(encoding="utf-8")


@pytest.mark.parametrize("rel", ["AGENTS.md", "CLAUDE_LEGACY.md",
                                 "docs/claude-md/pipeline-stages.md",
                                 "docs/claude-md/folder-structure.md",
                                 "templates/PACK_template.md",
                                 *("packs/%s/PACK.md" % n for n in PACK_NAMES)])
def test_ac9_each_doc_names_the_skill(rel):
    assert "select-packs" in (ROOT / rel).read_text(encoding="utf-8")


@pytest.mark.parametrize("rel", ["AGENTS.md", "docs/claude-md/folder-structure.md"])
def test_ac9_no_doc_says_packs_arrive_at_install(rel):
    body = (ROOT / rel).read_text(encoding="utf-8")
    assert "when a pack is installed" not in body
    assert "symlink into `skills/`" not in body
