#!/usr/bin/env python3
"""
Delivery Report renderer — the ONE parser (AC1) that reads a task's
``## Demonstration`` block from either TASK_GUIDE flavor (implementation or
bugfix) and renders it against ``templates/delivery_report_template.html``.

Both flavors give the Demonstration block identical field names and ordering
(T053), so a single regex-based parser serves both by construction. If a
flavor-specific branch shows up here, that is a signal the two block shapes
have drifted apart — stop and report to the Supervisor rather than adding one.

WITNESS (AC7) is never read as free text from the guide. It is always
resolved from ``memory/event-trace/<task>.jsonl`` — see `resolve_witness`.
If no trace file/record exists, it renders as explicitly underived.

Requirements (T427): the page leads with the technical condition. Each acceptance criterion of the
guide's `## Acceptance Criteria` table is listed with the tests mapped to it and their result in a run
this script makes itself: every line of the guide's `### Verification Command` block, run with `bash`
from the project root (pytest lines give per-test results through a junit file), else the `test`
command `scripts/project_readiness.py` finds. A gap (no test mapped, no command, a failed or timed-out
line) shows as a gap, never as a pass.

Usage:
    python3 skills/delivery-report/render.py <TASK_ID> <guide_path> <branch> [out_dir] [--no-run] [--timeout <s>]

Prints the rendered HTML to stdout and the save path to stderr, matching the
thinking-report / html-report convention of a Supervisor-driven save step.
"""
import ast
import html
import json
import os
import re
import signal
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

# Two roots (T234). CODE_ROOT is the kit this file belongs to (the template, the hooks' lib):
# `realpath` so the path through `.claude/skills/<name>` finds the same folder as `skills/<name>`.
# ROOT is the project (the tasks, the event trace, `reports/`): from a plugin they are not the kit's.
HERE = os.path.dirname(os.path.realpath(__file__))
CODE_ROOT = os.path.dirname(os.path.dirname(HERE))
TEMPLATE_PATH = os.path.join(CODE_ROOT, "templates", "delivery_report_template.html")

# Both sections may live in the guide or in the sibling TASK_REVIEW file
# (T064) — one resolver, shared with the two hooks, so this file does not
# become a third independent copy of the same fallback.
sys.path.insert(0, os.path.join(CODE_ROOT, ".claude", "hooks", "lib"))
from guide_sections import read_review_text, resolve_section, slice_section  # noqa: E402
from project_root import NO_PROJECT, script_project_root  # noqa: E402

ROOT = script_project_root()
TASKS_DIR = os.path.join(ROOT or os.curdir, "tasks")

DEMO_SECTION_RE = re.compile(r"^##\s*Demonstration\s*$(.*?)(?=^##\s|\Z)", re.M | re.S)
FIELD_RE = re.compile(
    r"\*\*(BEFORE|AFTER|DELTA|WITNESS)\*\*[^:\n]*:\s*(.*?)"
    r"(?=\n\s*\*\*(?:BEFORE|AFTER|DELTA|WITNESS)\*\*[^:\n]*:|\Z)",
    re.S,
)
REPRO_ROW_RE = re.compile(r"^\|\s*Repro loop\s*\|.*?\|\s*(.*?)\s*\|\s*$", re.M)
PLACEHOLDER_RE = re.compile(r"^\s*(\[.*\]|<.*>)\s*$", re.S)


class NoDemonstrationBlock(Exception):
    """Raised when a guide predates T053 and has no `## Demonstration` section."""


def parse_demonstration(guide_text, review_text=None):
    """Parse BEFORE/AFTER/DELTA from the Demonstration block — resolved from
    the guide first, then the sibling `TASK_REVIEW_Txxx.md` (T064).

    Raises NoDemonstrationBlock when *neither* source carries the block, so the
    pre-T053 edge case is still reported clearly rather than swallowed by the
    new fallback."""
    block = resolve_section(guide_text, review_text, "Demonstration")
    if block is None:
        raise NoDemonstrationBlock(
            "no '## Demonstration' section found in the guide or its TASK_REVIEW sibling"
        )

    fields = {}
    for fm in FIELD_RE.finditer(block):
        fields[fm.group(1)] = fm.group(2).strip()

    before = fields.get("BEFORE", "")
    # Bugfix flavor's BEFORE points at the Phase 1 repro loop by name rather
    # than containing it — resolve the reference from the Evidence table's
    # "Repro loop" row instead of printing the pointer text raw.
    if re.search(r"repro loop", before, re.I):
        # The row lives wherever the Evidence table resolved — the pointer must
        # follow the table when it moves to the review file.
        evidence = resolve_section(guide_text, review_text, "Evidence")
        row = REPRO_ROW_RE.search(evidence if evidence is not None else guide_text)
        if row and row.group(1).strip():
            before = f"[resolved from Evidence 'Repro loop' row] {row.group(1).strip()}"

    return {
        "before": before,
        "after": fields.get("AFTER", ""),
        "delta": fields.get("DELTA", ""),
    }


def field_is_blank(value):
    """Same definition as pre_agent_validate_guide.py's before_field_is_blank:
    empty, or only an unfilled [...]/<...> placeholder."""
    if not value or not value.strip():
        return True
    return bool(PLACEHOLDER_RE.match(value.strip()))


EVIDENCE_ROW_RE = re.compile(
    r"^\|\s*(?P<check>[^|]+?)\s*\|\s*(?P<result>[^|]+?)\s*\|\s*(?P<notes>[^|]*?)\s*\|\s*$",
    re.M,
)


def parse_evidence_table(guide_text, review_text=None):
    """Return (rows) where each row is {check, result, notes, status} and
    status is one of 'filled' | 'blank' | 'n_a'. Generic across both flavors
    and both row counts (9 implementation / 12 bugfix) — counts whatever rows
    are present rather than assuming a fixed total.

    Resolved guide-first, then the sibling `TASK_REVIEW_Txxx.md` (T064). The
    count comes from **wherever the table resolved** — the two sources are
    never summed, or a split pair whose guide still had a stale table would
    report a total spanning a file boundary."""
    section = resolve_section(guide_text, review_text, "Evidence")
    rows = []
    if section is None:
        return rows
    for rm in EVIDENCE_ROW_RE.finditer(section):
        check = rm.group("check").strip()
        result = rm.group("result").strip()
        notes = rm.group("notes").strip()
        if check.lower() in ("check", "") or set(check) == {"-"}:
            continue
        status = classify_evidence_row(result, notes)
        rows.append({"check": check, "result": result, "notes": notes, "status": status})
    return rows


def classify_evidence_row(result, notes):
    has_unfilled_box = "☐" in result
    notes_is_blank = field_is_blank(notes)
    if not has_unfilled_box:
        if re.search(r"n[/-]?a\b", result, re.I) and not re.search(r"pass|fail", result, re.I):
            return "n_a"
        if not notes_is_blank or re.search(r"pass|fail", result, re.I):
            return "filled"
    return "blank"


# ── Requirements: criteria, the run, the test-to-criterion map (T427) ─────────────────────────────

FENCE_RE = re.compile(r"```[^\n]*\n(.*?)```", re.S)
ANSI_RE = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
EVIDENCE_TEST_RE = re.compile(r"`([A-Za-z_][\w:\[\]./-]*)`[^`(]*\(([^)]*)\)")
AC_NUMBER_RE = re.compile(r"AC\s*(\d+)(?:\s*[-\u2013]\s*(\d+))?", re.I)
DEFAULT_TIMEOUT = 1800


def _cells(line):
    """The cells of one Markdown table row; a `|` inside a code span or written `\\|` stays text."""
    cells, cell, in_code, i = [], "", False, 0
    while i < len(line):
        ch = line[i]
        if ch == "\\" and line[i + 1:i + 2] == "|":
            cell, i = cell + "|", i + 2
            continue
        if ch == "`":
            in_code = not in_code
        if ch == "|" and not in_code:
            cells.append(cell.strip())
            cell = ""
        else:
            cell += ch
        i += 1
    cells.append(cell.strip())
    return cells


def parse_acceptance_criteria(guide_text):
    """[(number, text)] from the guide's `## Acceptance Criteria` table; [] when there is none."""
    section = slice_section(guide_text, "Acceptance Criteria")
    if section is None:
        return []
    rows = []
    for line in section.splitlines():
        cells = _cells(line.strip()) if line.strip().startswith("|") else []
        if len(cells) > 2 and cells[1].isdigit():
            rows.append((int(cells[1]), cells[2]))
    return rows


def verification_lines(guide_text):
    """The command lines of the first fenced block under `### Verification Command`.
    Comments, blank lines and an unfilled `[...]` placeholder are left out; a trailing `\\`
    joins the next line."""
    head = re.search(r"^#{2,3}\s*Verification Command\b[^\n]*$", guide_text or "", re.M)
    section = slice_section(guide_text, "Verification Command") or ""
    start = section.find("```")
    match = FENCE_RE.search(guide_text, head.end() + start) if head and start >= 0 else None
    if not match:
        return []
    lines, held = [], ""
    for raw in match.group(1).splitlines():
        line = (held + " " + raw.strip()).strip() if held else raw.strip()
        held = ""
        if line.endswith("\\"):
            held = line[:-1].rstrip()
            continue
        if line and not line.startswith("#") and not PLACEHOLDER_RE.match(line):
            lines.append(line)
    if held:
        lines.append(held)
    return lines


def readiness_test_command(root):
    """The `test` command `scripts/project_readiness.py` finds for the project, or None."""
    script = os.path.join(CODE_ROOT, "scripts", "project_readiness.py")
    if not os.path.isfile(script):
        return None
    try:
        out = subprocess.run([sys.executable, script, root, "--json"], capture_output=True,
                             text=True, timeout=60).stdout
        needs = json.loads(out).get("needs", [])
    except (OSError, ValueError, subprocess.SubprocessError):
        return None
    for need in needs:
        if need.get("need") == "test" and need.get("status") == "found" and need.get("command"):
            return need["command"]
    return None


def parse_junit(path):
    """{test id: 'pass' | 'fail' | 'skipped'} from a junit file; {} when it is missing or broken."""
    try:
        tree = ET.parse(path)
    except (OSError, ET.ParseError):
        return {}
    results = {}
    for case in tree.iter("testcase"):
        outcome = "pass"
        for child in case:
            if child.tag in ("failure", "error"):
                outcome = "fail"
                break
            if child.tag == "skipped":
                outcome = "skipped"
        name, cls = case.get("name", ""), case.get("classname", "")
        results[f"{cls}::{name}" if cls else name] = outcome
    return results


def run_lines(lines, root, timeout=DEFAULT_TIMEOUT):
    """Run each line with `bash -c` from `root`; one result dict per line. Never raises for a
    failing, missing or slow program: that is a result, shown on the page."""
    results = []
    with tempfile.TemporaryDirectory(prefix="delivery-report-") as tmp:
        for index, command in enumerate(lines):
            junit = os.path.join(tmp, f"{index}.xml")
            env = dict(os.environ)
            env["PYTEST_ADDOPTS"] = (env.get("PYTEST_ADDOPTS", "") + f" --junitxml={junit}").strip()
            start, note = time.monotonic(), ""
            proc = subprocess.Popen(["bash", "-c", command], cwd=root, env=env,
                                    stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                    stderr=subprocess.STDOUT, text=True, start_new_session=True)
            try:
                output, _ = proc.communicate(timeout=timeout)
                code = proc.returncode
            except subprocess.TimeoutExpired:
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass  # it ended in that moment
                try:
                    output, _ = proc.communicate(timeout=10)
                except subprocess.TimeoutExpired:  # a grandchild left the group and holds the pipe
                    proc.kill()
                    output = ""
                code, note = None, f"timed out after {timeout} s"
            text = ANSI_RE.sub("", output or "")
            last = next((ln.strip() for ln in reversed(text.splitlines()) if ln.strip()), "")
            results.append({"command": command, "code": code, "last": note or last,
                            "seconds": time.monotonic() - start, "tests": parse_junit(junit)})
    return results


def evidence_test_map(evidence_rows):
    """{AC number: {test name}} from the `New test(s)` Evidence row: `` `test_x` (AC1, AC2) ``."""
    mapped = {}
    for row in evidence_rows:
        if "new test" not in row["check"].lower():
            continue
        for name, inside in EVIDENCE_TEST_RE.findall(row["notes"]):
            for first, last in AC_NUMBER_RE.findall(inside):
                for number in range(int(first), int(last or first) + 1):
                    mapped.setdefault(number, set()).add(name.split("::")[-1])
    return mapped


TEST_FILE_RE = re.compile(r"(?<![\w./-])((?:[\w.-]+/)*test_[\w-]*\.py|(?:[\w.-]+/)*[\w-]+_test\.py)")


def own_test_files(guide_text, evidence_rows):
    """The task's own test files: named in its `New test(s)` Evidence row or in the guide's
    `## Files to Change (Predicted)` table, File column, `Pre-existing pin tests` row left out. A name match (`test_ac<N>_...`) counts only inside these
    files, so an older task's `test_ac3_...` that the same command runs never maps here (T427)."""
    text = " ".join(row["notes"] for row in evidence_rows if "new test" in row["check"].lower())
    for line in (slice_section(guide_text, "Files to Change") or "").splitlines():
        cells = _cells(line.strip()) if line.strip().startswith("|") else []
        # The `Pre-existing pin tests` row names older tasks' tests by design: never this task's own.
        if len(cells) > 1 and "pre-existing" not in cells[1].lower():
            text += " " + cells[1]
    return sorted(set(TEST_FILE_RE.findall(text)))


def static_test_names(root, files):
    """Test function names defined in `files` (relative to `root`), read with `ast` so a `def` inside
    a string is not a test: the task's tests known without a run."""
    names = set()
    for rel in files:
        try:
            with open(os.path.join(root, rel), encoding="utf-8") as f:
                tree = ast.parse(f.read())
        except (OSError, UnicodeDecodeError, SyntaxError, ValueError):
            continue
        for node in tree.body:
            bodies = node.body if isinstance(node, ast.ClassDef) else [node]
            for item in bodies:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and item.name.startswith("test_"):
                    names.add(item.name)
    return names


def _base_name(test_id):
    return test_id.split("::")[-1].split("[")[0]


def _is_own(test_id, own_stems):
    return any(part in own_stems for part in test_id.split("::")[0].split("."))


def _searchable(test_id):
    """Class part (as `snake_case`) and function name of a test id: `pkg.test_x.TestAc2::test_y`
    gives `test_ac2 test_y`, so `ac2` in a class name maps."""
    cls, _, name = test_id.rpartition("::")
    last = cls.split(".")[-1] if cls else ""
    klass = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", last) if last[:1].isupper() else ""
    return f"{klass} {name}".lower()


def requirement_status(number, evidence_names, outcomes, known_names=(), own_stems=()):
    """(status, test names) for one criterion: 'pass', 'fail', 'not-run' or 'none'.
    A name match counts only for tests in the task's own files (`own_stems`); a test the Evidence
    row names counts wherever it is. `known_names` are the own tests found without a run."""
    word = re.compile(rf"(?:^|[^a-z0-9])ac{number}(?![0-9])")
    by_name = {test_id for test_id in outcomes
               if _is_own(test_id, own_stems) and word.search(_searchable(test_id))}
    by_evidence = {test_id for test_id in outcomes if _base_name(test_id) in evidence_names}
    ran = by_name | by_evidence
    named_unrun = {n for n in known_names if word.search(n.lower())} - {_base_name(t) for t in ran}
    evidence_names = set(evidence_names) | named_unrun
    names = sorted({_base_name(t) for t in ran} | evidence_names)
    if not names:
        return "none", names
    found = [outcomes[t] for t in ran]
    if "fail" in found:
        return "fail", names
    missing = set(evidence_names) - {_base_name(t) for t in ran}
    if found and not missing and all(o == "pass" for o in found):
        return "pass", names
    return "not-run", names


REQ_LABEL = {"pass": "pass", "fail": "fail", "not-run": "not run", "none": "no test mapped"}


def requirements_html(criteria, evidence_rows, runs, known_names=(), own_stems=()):
    """(summary, rows) for the Requirements section."""
    if not criteria:
        return ("No Acceptance Criteria table found in this guide.",
                '<tr><td colspan="4"><pre>No `## Acceptance Criteria` table to check.</pre></td></tr>')
    outcomes = {}
    for run in runs or []:
        outcomes.update(run["tests"])
    mapped = evidence_test_map(evidence_rows)
    counts, rows = {k: 0 for k in REQ_LABEL}, []
    for number, text in criteria:
        status, names = requirement_status(number, mapped.get(number, set()), outcomes, known_names, own_stems)
        counts[status] += 1
        tests = "<br>".join(f"<code>{html.escape(n)}</code>" for n in names) or "—"
        rows.append(f'<tr class="req req-{status}"><td class="req-n">{number}</td>'
                    f'<td class="req-text">{html.escape(text)}</td><td class="req-tests">{tests}</td>'
                    f'<td class="req-result">{REQ_LABEL[status]}</td></tr>')
    summary = (f"{counts['pass']} of {len(criteria)} criteria pass · {counts['fail']} fail · "
               f"{counts['not-run']} not run · {counts['none']} no test mapped")
    return summary, "\n".join(rows)


def run_html(lines, runs, source, head, skipped):
    """(summary, rows) for the Run section."""
    where = f"at commit <code>{html.escape(head)}</code>" if head else "(commit unknown)"
    if not lines:
        return (f"no test command found {where}: the guide has no Verification Command and "
                "<code>scripts/project_readiness.py</code> found no test command",
                '<tr><td colspan="4"><pre>no test command found</pre></td></tr>')
    if skipped:
        rows = "\n".join(f'<tr class="run"><td class="run-cmd"><code>{html.escape(c)}</code></td>'
                         f'<td class="run-rc">—</td><td class="run-last"><pre>not run (--no-run)</pre></td>'
                         f'<td class="run-secs">—</td></tr>' for c in lines)
        return f"not run (--no-run) {where}; command source: {source}", rows
    rows = []
    for run in runs:
        ok = run["code"] == 0
        code = "—" if run["code"] is None else str(run["code"])
        rows.append(f'<tr class="run"><td class="run-cmd"><code>{html.escape(run["command"])}</code></td>'
                    f'<td class="run-rc run-{"ok" if ok else "bad"}">{code}</td>'
                    f'<td class="run-last"><pre>{html.escape(run["last"])}</pre></td>'
                    f'<td class="run-secs">{run["seconds"]:.1f} s</td></tr>')
    failed = sum(1 for run in runs if run["code"] != 0)
    return (f"{len(runs) - failed} of {len(runs)} command lines exit 0, run {where}; "
            f"command source: {source}", "\n".join(rows))


def git_head(root):
    try:
        out = subprocess.run(["git", "-C", root, "rev-parse", "--short=8", "HEAD"],
                             capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return ""
    return out.stdout.strip() if out.returncode == 0 else ""


def resolve_witness(task_id, root=ROOT):
    """AC7: WITNESS is derived from memory/event-trace/<task>.jsonl, never
    accepted as free text. Returns a description string, never a fabricated
    name. If no trace record exists, says so explicitly."""
    trace_path = os.path.join(root, "memory", "event-trace", f"{task_id}.jsonl")
    if not os.path.isfile(trace_path):
        return "WITNESS underived — no memory/event-trace/{}.jsonl found".format(task_id)

    records = []
    with open(trace_path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                continue

    if not records:
        return "WITNESS underived — memory/event-trace/{}.jsonl exists but has no records".format(task_id)

    timestamps = sorted(r.get("timestamp", "") for r in records if r.get("timestamp"))
    first_ts = timestamps[0] if timestamps else "unknown"
    last_ts = timestamps[-1] if timestamps else "unknown"
    return (
        f"Derived from memory/event-trace/{task_id}.jsonl: {len(records)} tool-call record(s), "
        f"{first_ts} → {last_ts} (session trace, not a claimed name)"
    )


def escape_none(value):
    return value if value else ""


def render(template_text, slots):
    """Fill every `{{SLOT}}` of the template in one pass (T427): a value is never scanned again, so
    command output or guide text that holds `{{...}}` is shown as written. A template slot with no
    value is refused."""
    missing = []

    def fill(match):
        if match.group(1) not in slots:
            missing.append(match.group(0))
            return match.group(0)
        return escape_none(slots[match.group(1)])

    out = re.sub(r"\{\{([A-Z_]+)\}\}", fill, template_text)
    if missing:
        raise ValueError(f"unfilled template slots remain: {missing}")
    return out


def build_slots(task_id, branch, guide_text, root=ROOT, tasks_dir=None, run=None):
    """`run` (T427) is what `main()` ran: {"lines", "runs", "source", "head", "skipped"}. None, as in
    the unit tests, means nothing ran: every mapped criterion reads `not run`."""
    review_text = read_review_text(task_id, tasks_dir or TASKS_DIR)
    run = run or {"lines": [], "runs": [], "source": "none", "head": "", "skipped": False}
    try:
        demo = parse_demonstration(guide_text, review_text)
        no_demo = False
    except NoDemonstrationBlock:
        demo = {
            "before": "(no '## Demonstration' section in this guide — it predates T053)",
            "after": "(no '## Demonstration' section in this guide — it predates T053)",
            "delta": "(no '## Demonstration' section in this guide — it predates T053)",
        }
        no_demo = True

    evidence_rows = parse_evidence_table(guide_text, review_text)
    total = len(evidence_rows)
    filled = sum(1 for r in evidence_rows if r["status"] == "filled")
    n_a = sum(1 for r in evidence_rows if r["status"] == "n_a")

    witness = resolve_witness(task_id, root=root)

    evidence_rows_html = "\n".join(
        '<tr><td class="ev-check"><pre>{check}</pre></td>'
        '<td class="ev-status ev-{status}"><pre>{result}</pre></td>'
        '<td class="ev-notes"><pre>{notes}</pre></td></tr>'.format(
            check=r["check"], status=r["status"].replace("_", "-"),
            result=r["result"], notes=r["notes"],
        )
        for r in evidence_rows
    ) if evidence_rows else '<tr><td colspan="3"><pre>No Evidence table found in this guide.</pre></td></tr>'

    own = own_test_files(guide_text, evidence_rows)
    known = static_test_names(root or os.curdir, own)
    stems = {os.path.splitext(os.path.basename(f))[0] for f in own}
    req_summary, req_rows = requirements_html(
        parse_acceptance_criteria(guide_text), evidence_rows, run["runs"], known, stems)
    run_summary, run_rows = run_html(run["lines"], run["runs"], run["source"], run["head"], run["skipped"])

    return {
        "REQUIREMENTS_SUMMARY": req_summary,
        "REQUIREMENTS_ROWS": req_rows,
        "RUN_SUMMARY": run_summary,
        "RUN_ROWS": run_rows,
        "TASK_ID": task_id,
        "BRANCH": branch,
        "DATE": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "TIMESTAMP": datetime.now(timezone.utc).isoformat(),
        "BEFORE": demo["before"] if not field_is_blank(demo["before"]) else "(BEFORE is blank in this guide — rendering the gap, not silently succeeding)",
        "AFTER": demo["after"] if not field_is_blank(demo["after"]) else "(AFTER is blank in this guide)",
        "DELTA": demo["delta"] if not field_is_blank(demo["delta"]) else "(DELTA is blank in this guide)",
        "WITNESS": witness,
        "EVIDENCE_COUNT_SUMMARY": f"{filled} / {total} filled" + (f", {n_a} N/A" if n_a else ""),
        "EVIDENCE_ROWS": evidence_rows_html,
        "NO_DEMO_WARNING": (
            '<div class="no-demo-warning">This guide has no Demonstration block '
            "(it predates T053) — BEFORE/AFTER/DELTA above are placeholders.</div>"
        ) if no_demo else "",
    }


def main():
    if ROOT is None:  # T234 D7: run from a plugin, in no project
        print(NO_PROJECT, file=sys.stderr)
        sys.exit(2)
    args, skipped, timeout = [], False, DEFAULT_TIMEOUT
    argv = sys.argv[1:]
    while argv:
        word = argv.pop(0)
        if word == "--no-run":
            skipped = True
        elif word == "--timeout":
            if not argv or not argv[0].isdigit():
                print("render.py: --timeout needs a number of seconds", file=sys.stderr)
                sys.exit(2)
            timeout = max(1, int(argv.pop(0)))
        else:
            args.append(word)
    if len(args) < 3:
        print("usage: render.py <TASK_ID> <guide_path> <branch> [out_dir] [--no-run] [--timeout <s>]",
              file=sys.stderr)
        sys.exit(2)
    task_id, guide_path, branch = args[0], args[1], args[2]
    out_dir = args[3] if len(args) > 3 else os.path.join(ROOT, "reports")

    with open(guide_path) as f:
        guide_text = f.read()
    with open(TEMPLATE_PATH) as f:
        template_text = f.read()

    # The review sibling lives next to the guide, wherever the caller pointed
    # us — not necessarily this checkout's tasks/.
    lines, source = verification_lines(guide_text), "the guide's Verification Command"
    if not lines:
        found = readiness_test_command(ROOT)
        lines, source = ([found], "scripts/project_readiness.py") if found else ([], "none")
    runs = [] if skipped else run_lines(lines, ROOT, timeout)
    slots = build_slots(
        task_id, branch, guide_text,
        tasks_dir=os.path.dirname(os.path.abspath(guide_path)) or TASKS_DIR,
        run={"lines": lines, "runs": runs, "source": source, "head": git_head(ROOT), "skipped": skipped},
    )
    page = render(template_text, slots)

    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
    safe_branch = re.sub(r"[^A-Za-z0-9._-]+", "-", branch).strip("-") or "branch"  # T427: `feat/x`
    out_path = os.path.join(out_dir, f"delivery-report_{safe_branch}_{ts}.html")
    os.makedirs(out_dir, exist_ok=True)
    with open(out_path, "w") as f:
        f.write(page)

    print(page)
    print(f"SAVE → {out_path}", file=sys.stderr)


if __name__ == "__main__":
    main()
