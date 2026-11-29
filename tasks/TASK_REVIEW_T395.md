# TASK_REVIEW — T395: board setup still stores a key the checks miss

> Parked at the design Debate, before any code. No task guide is written yet.

---

## Auto decisions

Mode: auto
1. Took T395 under the session loop: it is in Todo and T393 is merged (claim folder `T395`) — RULE: `docs/claude-md/tracks.md` § Session tags
Paused: unsure — how short may a set `LINEAR_API_KEY` be and still be matched, and how should `init` catch a key pasted without `lin_api_`?; options: match at 8+ characters, cap the team key at 16 and refuse a 32+ letter-and-digit run in the stored name / match at 16+ characters and refuse a 32+ run (value without its start included) in both answers
Paused: parked — the two advisers disagree on the thresholds, and no written rule picks one — needs: reply `T395: A` (8, team-key cap, run in the name) or `T395: B` (16, run in both answers); `T395: limit` keeps a pasted key without its start as a documented limit
Checks: tests — `tests/test_t395_key_checks.py` is written for the parts both options share (not run); reviews and real run: none (auto-checked, not /verify)
Memory: nothing new
Not done: the code, reviews, merge (admin: after the auto verify pass); auto verify: not started

---

## The two proposals

Both advisers read the code and ran nothing. Both say: compare the stored name as well as the typed one, and
detect a pasted key body by its shape. Both say the numbers are judgment calls: Linear's real key and team-key
lengths are not in this repository.

| | Adviser 1 | Adviser 2 |
|---|---|---|
| Shortest set value that is matched | 16, after trimming | 8, after trimming |
| Key pasted without `lin_api_` | refuse 32+ letters and digits (with a digit) in the name or team key; also match the value without its start | refuse a team key over 16 characters, and 32+ letters and digits (with a digit) in the stored name |
