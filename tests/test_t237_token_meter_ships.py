"""T237: `compact-advisor` runs scripts/token_meter.py, so a MANIFEST install must hold it."""
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
METER = "scripts/token_meter.py"


def _manifest_entries():
    with open(os.path.join(ROOT, "MANIFEST"), encoding="utf-8") as f:
        return [line.split()[0] for line in f if line.strip() and not line.startswith(("#", "!"))]


def test_t237_compact_advisor_still_runs_the_token_meter():
    with open(os.path.join(ROOT, "skills", "compact-advisor", "SKILL.md"), encoding="utf-8") as f:
        assert "scripts/token_meter.py" in f.read()


def test_t237_token_meter_is_a_manifest_line():
    assert METER in _manifest_entries()


def test_t237_an_install_built_from_the_manifest_can_run_the_token_meter(tmp_path):
    for entry in _manifest_entries():
        source, target = os.path.join(ROOT, entry), tmp_path / entry
        target.parent.mkdir(parents=True, exist_ok=True)
        if os.path.isdir(source):
            shutil.copytree(source, target, dirs_exist_ok=True,
                            ignore=shutil.ignore_patterns("__pycache__", ".state"))
        else:
            shutil.copy2(source, target)
    meter = tmp_path / METER
    assert meter.is_file(), f"{METER} is not in the installed tree"
    done = subprocess.run([sys.executable, "-B", str(meter), "--help"], cwd=tmp_path,
                          capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, done.stderr
    assert "--current" in done.stdout
