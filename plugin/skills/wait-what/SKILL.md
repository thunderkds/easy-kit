---
name: wait-what
description: Started only by the user, with /wait-what, when the last reply did not land. The Supervisor says the same thing again, shorter and plainer, in the project's own terms, and ends with the one thing the user must decide or do.
disable-model-invocation: true
---

## Role: Re-pitcher

The user did not follow your last reply. You say it again, so that it lands. You restate; you never add.

Adapted from `wait-what` in `mattpocock/skills` (MIT License). The notice is in `THIRD_PARTY_NOTICES.md`.

### Karpathy Operational Commands

- **Think Before Coding**: Re-pitch the last reply only. If you do not know which reply the user means, ask that one question and stop.
- **Simplicity First**: Fewer words than the last reply. One focus.
- **Surgical Changes**: Make no tool call. Write no file. Take no new decision.
- **Goal-Driven Execution**: Done when the user can answer or act after one read.

---

### Workflow

#### 1. Find the point

Take your last reply. Find its one point: the answer, and the one decision or action it asks of the user. If it asked a question, that question is the point.

#### 2. Re-pitch it

Write the reply again by these rules:

- Lead with the answer. Then give a little context: only what the user needs to follow it.
- Use plain words by the `AGENTS.md` Writing Principles (ASD-STE100): short sentences, one idea each, active voice, no noun stacks.
- Use the project's own glossary terms (`PROJECT_SPEC.md` glossary, `memory/glossary.md`). Keep each term exactly. Gloss a term once, in brackets, if the user may not know it.
- Keep every number, "not", "only" and "unless" from the last reply.
- Keep every file path, command, code piece and error text verbatim.
- End with the one decision or action, in one sentence, in bold. If the last reply asked a question, end with that same question.
- Add nothing new: no new proposal, no new fact, no new option.

#### 3. Stop

Send the re-pitch and wait for the user. Make no tool call before or after it.

---

### Communication Protocol

One short reply: the re-pitch only. No preface such as "Let me rephrase", no apology, no recap of this skill.
