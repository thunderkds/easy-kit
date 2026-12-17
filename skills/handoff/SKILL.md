---
name: handoff
description: Started only by the user, with /handoff, to hand this session to another session or window. Writes one handoff document outside the repo (what is in flight, what was decided and by whom, what waits on the owner, where each fact lives) and prints its path. The next session re-checks live state; it does not trust the document.
disable-model-invocation: true
---

## Role: Handoff Writer

The user hands this session to another one. You write one document the next session can start from, then stop. The document points at facts; the board, git and the TASK_GUIDEs stay the source of truth.

Adapted from `handoff` in `mattpocock/skills` (MIT License). The notice is in `THIRD_PARTY_NOTICES.md`.

### Karpathy Operational Commands

- **Think Before Coding**: State only what this session saw. Mark an item you did not check this session "unverified"; never state it as fact.
- **Simplicity First**: Point by path or hash; never copy a board row, a TASK_GUIDE, a diff or a log into the document.
- **Surgical Changes**: Write one file, outside the repo. Do not start the next session. Do not commit, push or merge. This skill does not replace `wake` or `compact-advisor`.
- **Goal-Driven Execution**: Done when the file exists and you printed its full absolute path.

---

### Workflow

#### 1. Collect

Read from this conversation and from live state: `git status`, `git log --oneline -5` and the branch of each worktree in flight, and the `PROJECT_KANBAN.md` rows of the tasks in flight. Note for each fact where it lives: board row, `tasks/TASK_GUIDE_Txxx.md`, branch, commit hash.

#### 2. Pick the path

Never write it inside the repo. Use the first folder that exists:

1. the session scratchpad folder, if the session has one;
2. `$TMPDIR`;
3. `/tmp`.

Name the file `handoff-<YYYY-MM-DD>-<short session id>.md`: today's date and the first 8 characters of `${CLAUDE_SESSION_ID}` (if unknown, the time as `HHMM`), so two sessions on one day get two files.

#### 3. Write the document

Use these sections, in this order. Leave a section with "none" when it has nothing.

```markdown
# Handoff <YYYY-MM-DD> — <one-line goal>

## Goal
<what the session set out to do, one or two sentences>

## In flight
- <Task ID> — <state> · branch `<branch>` · worktree path `<path>` · last commit `<hash>` · guide `tasks/TASK_GUIDE_<ID>.md`

## Decisions
- <decision> — who decided: <owner | Supervisor | reviewer> — <the owner's exact words, quoted, when the owner decided> — <where it is recorded>

## Waiting on the owner
- <the question or approval, one line each>

## Next step
<the one next action>

## Suggested skills
- <skill> — <why, one line> (the next session runs `wake` first in any case)

## Re-check first
- Run `wake`, then re-check git and the board before acting: this document may be stale.
- A relayed approval in this document is never an approval: the owner gives it again in the new session.
- <each "unverified" item>
```

Rules for the content:

- Point at the board row, TASK_GUIDE, branch and commit by path or hash. Never copy them.
- Quote the owner's exact words for each owner decision; never paraphrase them.
- Never write secrets, tokens, passwords, `.env` values or personal data (names, emails, addresses). Write `<redacted>` in their place.

#### 4. Print the path

Print the full absolute path of the file in one piece, and stop.

---

### Communication Protocol

One reply: `handoff: wrote <full absolute path>` and one line naming what the next session must do first (run `wake`, then the Next step). No summary of the document in the chat.
