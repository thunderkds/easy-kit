#!/usr/bin/env python3
"""T404 / T390 runtime driver for the auto verify run (not a test; nothing ships).

Drives T390's real surface end to end: a throwaway kit project with the hooks of one checkout, a
review whose Evidence table is complete, the real Stop hook, a stub `claude` that answers PASS, and
the real detached close-out. Case `fail` adds `| **Companion score (easy-verifier)** | ☑ fail | ... |`;
case `none` leaves the row out (control). It prints where the task row ends up on the board.

Expected: on `main` both cases move the row to Done (the defect); on this branch `fail` stays in
Ready for Review with a `Paused: done not moved` line, and `none` moves to Done.

Usage, from the repository root (about one minute, no network, the real `claude` never runs):
    python3 -B tasks/T404_drive_t390.py            # this checkout and `main`
    python3 -B tasks/T404_drive_t390.py --ref <r>  # compare with another ref
"""
import argparse
import importlib.util
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROW = "| **Companion score (easy-verifier)** | ☑ fail | overall 61 |"


def load(checkout):
    spec = importlib.util.spec_from_file_location(f"tav_{abs(hash(checkout))}",
                                                  checkout / "tests" / "test_auto_verify.py")
    module = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(checkout / "tests"))
    spec.loader.exec_module(module)
    sys.path.pop(0)
    return module


def drive(av, work, case):
    project, checkout = av._project(work, review=av.COMPLETE)
    if case == "fail":
        path = checkout / "tasks" / f"TASK_REVIEW_{av.TASK}.md"
        lines = path.read_text(encoding="utf-8").split("\n")
        lines.insert(next(i for i, t in enumerate(lines) if t.startswith("| verify |")), ROW)
        path.write_text("\n".join(lines), encoding="utf-8")
        av._git(checkout, "commit", "-qam", "review: a failed Companion score row")
    stub_dir, _ = av._stub(work)
    av._stop(project, av._env(work, project, stub_dir))
    log = av._wait_close(project, av.TASK)
    board = av._board_text(project)
    lane = next((t for t in ("Ready for Review", "Done")
                 if any(f"**{av.TASK}**" in r for r in av._section_rows(board, t))), "?")
    review = (checkout / "tasks" / f"TASK_REVIEW_{av.TASK}.md").read_text(encoding="utf-8")
    paused = re.search(r"^Paused: done not moved[^\n]*", review, re.M)
    last = [l for l in log.splitlines() if l.strip()][-1:]
    return lane, (paused.group(0) if paused else "-"), (last[0] if last else "-")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--ref", default="main")
    args = parser.parse_args()
    here = Path(__file__).resolve().parents[1]
    with tempfile.TemporaryDirectory(prefix="t404-t390-") as tmp:
        base = Path(tmp) / "base"
        base.mkdir()
        archive = subprocess.run(["git", "archive", args.ref], cwd=here, capture_output=True, check=True)
        subprocess.run(["tar", "-x", "-C", str(base)], input=archive.stdout, check=True)
        for label, checkout in ((args.ref, base), ("HEAD (this checkout)", here)):
            av = load(checkout)
            for case in ("fail", "none"):
                work = Path(tmp) / f"{label.split()[0]}-{case}"
                work.mkdir()
                lane, paused, last = drive(av, work, case)
                print(f"{label:22} case={case:4}  row -> {lane:16}  {paused}")
                print(f"{'':22} run log: {last}")


if __name__ == "__main__":
    main()
