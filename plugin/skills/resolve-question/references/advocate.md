# Advocate prompt template

The Advocate prompt template for the Debate step in `SKILL.md`. Fill `{question}` and `{task_id}` only; drop the `Task ID:` line when `task=none` or the task has no guide. The Stop hook counts an Advocate by the first line, so do not change it. The second line files the call under its task in `memory/event-trace/<ID>.jsonl`.

```
Using the repo, answer alone: {question}
Task ID: {task_id}
Return:
  WHAT: <the problem, cited>
  WHY: <why it matters; root cause>
  HOW: <1-3 ways to solve it>
  PROPOSAL: <your own one option>
  FOR: <max 5 lines>
  CITATIONS: one per line, as <path>:<line> "<quoted text at that line>"
  RISK: <what breaks if wrong; can it be undone>
  CONFIDENCE: low|medium|high
```
