# REVIEW.md — review rules for this repo

Read by the built-in `/code-review`. The kit's Stage 4 skill (`skills/code-review/SKILL.md`) uses the
same rules; this file points at them and does not copy them.

## Severity

| Level | Meaning | Must fix before merge? |
|---|---|---|
| **P0** | Correctness bug, data loss, security hole | Yes — hard block |
| **P1** | Logic error, broken contract, test gap for critical path | Yes |
| **P2** | Code quality, maintainability, non-critical test gap | Recommended |
| **P3** | Style, minor improvement, documentation | Optional |

Report a P1-P3 finding only at high confidence; a possible security problem may be reported as
"needs validation".

## Checks

- **Tests:** the change adds a test that covers its acceptance criteria and fails without the change.
- **Naming:** follow `docs/claude-md/code-naming-conventions.md`. Existing project conventions win
  where they conflict.
- **Stale references:** for each fact the diff changes (a flag, count, path, name, version), grep for
  the old wording in README, `site/`, `docs/claude-md/`, `agents/`, comments and docstrings.
- **File list:** each `Outside the list: <file> — <reason>` line in the commits needs a reason that
  holds; a changed acceptance criterion in the task guide is a P1.
- **Secrets and gates:** a secret in the diff is a P0. A change that removes or weakens a refusal in
  `.claude/hooks/` is a P0 unless the task guide names it.
- **Simplicity:** a new abstraction with one caller, a dependency that replaces 10 lines or fewer, or
  a setting nothing sets is a P2.
