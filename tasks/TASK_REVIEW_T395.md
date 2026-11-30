# TASK_REVIEW — T395: board setup still stores a key the checks miss

> Parked at the design Debate, before any code. No task guide is written yet.

---

## Auto decisions

Mode: auto
1. Took T395 under the session loop: it is in Todo and T393 is merged (claim folder `T395`) — RULE: `docs/claude-md/tracks.md` § Session tags
Paused: unsure — how short may a set `LINEAR_API_KEY` be and still be matched, and how should `init` catch a key pasted without `lin_api_`?; options: match at 8+ characters, cap the team key at 16 and refuse a 32+ letter-and-digit run in the stored name / match at 16+ characters and refuse a 32+ run (value without its start included) in both answers
Paused: parked — the two advisers disagree on the thresholds, and no written rule picks one — needs: reply `T395: A` (8, team-key cap, run in the name) or `T395: B` (16, run in both answers); `T395: limit` keeps a pasted key without its start as a documented limit
Resumed: 2026-11-30 — option B chosen by the owner, typed in session 03dc4356: "T395: option B (match at 16+ characters, refuse a 32+ run in both answers, including a key pasted without its start), resume it"
2. the team key is checked after the T393 letters-and-digits rule, so a `lin_…` team key keeps exit 2 (pinned by `tests/test_t393_board_key_echo.py`) and only a letters-and-digits key body reaches the new check (exit 1) — RULE: tasks/TASK_GUIDE_T395.md § Files to Change (pin tests: change no assertion)
3. a 32+ run must hold a digit, so a long letters-only name is kept — RULE: tasks/TASK_GUIDE_T395.md § Approach (cut list)
4. fixed review P3-1 (the 32+ run check was quadratic: a 100,000-character paste took 69 s): `findall` of 32+ runs, then a digit test; new test `test_p3_1_a_long_paste_does_not_hang_the_check` (200,000 characters; before the fix the run was killed at 120 s) — RULE: AGENTS.md § Karpathy Engineering Principles (a hang at the name prompt is a defect of this change)
5. accepted review P3-2 (a 32+ name with a digit is refused as "holds an API key": option B asks for it), P3-3 (a key split by `.`/`-`/`_` needs deliberate typing; outside the option's rule) and P3-4 (no test of a set key in the team key: the same helper as the name, which is tested) — RULE: tasks/TASK_GUIDE_T395.md § Approach (cut list)
6. accepted round 2 P3-1 (a quadratic regression would hang the timing test, not fail it; it still never passes): another review round for a test-only change costs more than it buys — RULE: AGENTS.md § Karpathy Engineering Principles (Simplicity First)
Checks: tests — the guide command: `71 passed`; the new file before the fix: `15 failed, 4 passed`; real run of `board_sync.py init` through a pty: a key body as team key or in the name, and the set key without its start, give exit 1 and no `board.json`, the key text only in the terminal echo of the typed answer; a 4-character set key with "Sara Linh" writes `me: SaraLinh`; reviews: pending
Memory: nothing new
Not done: merge (the owner's); push (not done); auto verify: ☑ pass (session 41833453-2bc4-4a01-a6c3-44926d5af2e9, commit 3a86e2674b2574dbbaae7a076080398cfbc57a48)

---
Paused: done not moved — report incomplete: auto verify slot

## The two proposals

Both advisers read the code and ran nothing. Both say: compare the stored name as well as the typed one, and
detect a pasted key body by its shape. Both say the numbers are judgment calls: Linear's real key and team-key
lengths are not in this repository.

| | Adviser 1 | Adviser 2 |
|---|---|---|
| Shortest set value that is matched | 16, after trimming | 8, after trimming |
| Key pasted without `lin_api_` | refuse 32+ letters and digits (with a digit) in the name or team key; also match the value without its start | refuse a team key over 16 characters, and 32+ letters and digits (with a digit) in the stored name |

---

## Reviewer findings (fresh context, commit 7a30136d)

Scope: `_holds_secret` and its two call sites in `init` (`scripts/board_sync.py:589-609`, `:641`, `:663`), `render.assignee_token` (`.claude/hooks/lib/board/render.py:68`), the board init tests. Skills run: code-review, security-review (Medium risk). Each AC 1-6 traced to code and to a test; all hold.

**Verdict: PASS.** No P0, P1 or P2. Four P3 notes; none breaks an Acceptance Criterion.

| # | Sev | Where | Failure scenario |
|---|-----|-------|------------------|
| 1 | P3 | `scripts/board_sync.py:591` `KEY_BODY_RUN` | The lookahead `(?=[A-Za-z0-9]*[0-9])` is rescanned at each start position, so a long answer with no digit is quadratic. Measured: 20,000 letters 2.8 s; 100,000 letters 69 s. A user who pastes a large text at the name prompt hangs `init`. Local, no data leak. Fix: `re.findall(r"[A-Za-z0-9]{32,}", form)` and test each run for a digit. |
| 2 | P3 | `board_sync.py:589-609`, stored form | The check reads the stored form with spaces removed, so a display name of 32+ characters that holds a digit is refused as "holds an API key". Example: "Hung Nguyen Huu 2 Backend Team Developer Lead" returns True. This is what option B says ("stored form"), and the refusal never writes a key, so it is safe, but the message is misleading for that name. Accept as a documented limit or word the message. |
| 3 | P3 | `board_sync.py:593-608` | A key with `.`, `-` or `_` inserted between its characters is not caught: `assignee_token` keeps those three characters and they break the 32+ run and the substring match. Probe: with `LINEAR_API_KEY` set, "Q7xK2mP9.vL4nR8sT1wY6zA3bC5dE0fGhJkLm" (dots every 8 characters) returned False, so the chunks would be stored. Needs deliberate typing, not a paste slip; the guide cut list covers "other spellings" only for prefixes. Not an AC failure (AC 3 says "found in"). |
| 4 | P3 | `tests/test_t395_key_checks.py` | No test has a set 16+ key found in the team key. AC 3 names "name or team key", but only the 32+ run is tested for the team key. The code path is the same helper, so the risk is low. |

Probes that passed (helper called directly and `init` through a pty): `lin_ api_`, `lin _api_`, zero-width space inside `lin_api_` and inside `lin_o​auth_`, no-break space, mixed case `Lin_Api_`, fullwidth `ｌｉｎ_api_`+body (body caught as a 32+ run), key with spaces around it in the environment (trimmed), key typed with spaces between chunks, a 16-character key body after the `lin_api_` start (match), a 15-character one (no match), a 31-character run (kept), a 40-letter name with no digit (kept), "Nguyễn Văn A" (stored as `NguynVnA`, exit 0), a 4-character `LINEAR_API_KEY` with "Sara Linh" (exit 0). The refusal text never echoes the answer. No change under `.claude/`; `git diff --stat main...HEAD -- .claude` is empty. Stale-reference grep (`docs/`, `scripts/`): no other doc states the T393 limit on a key pasted without its start.

---

## Evidence

| Check | Result | Notes / output snippet |
|-------|--------|------------------------|
| **New test(s) cover Acceptance Criteria (file paths pasted)** | ☑ pass | `tests/test_t395_key_checks.py` (AC 1-6; AC 3 team-key-with-set-key not covered, P3 #4). Run below. |
| Verification command run | ☑ pass | `python3 scripts/agent_ws.py run -- python3 -B -m pytest tests/test_t395_key_checks.py tests/test_board_init.py tests/test_t393_board_key_echo.py -q -p no:cacheprovider` → round 1: `71 passed in 0.36s`; round 2 (24c7160f): `72 passed in 0.42s` |
| Negative cases hold | ☑ pass | Red run: `git show main:scripts/board_sync.py > scripts/board_sync.py`, then `pytest tests/test_t395_key_checks.py` → `13 failed, 6 passed in 0.11s`; the file was restored (`git status --short` empty before the next step). |
| verify | ☑ pass | auto-run by hook, session 41833453-2bc4-4a01-a6c3-44926d5af2e9, commit 3a86e2674b2574dbbaae7a076080398cfbc57a48, log .claude/verify-runs/T395-3a86e2674b25.log — pass |
| Review scope bounded to the change's blast radius (affected set, not whole repo) | ☑ pass | Reviewed `init`, `_holds_secret`, `render.assignee_token`, the three init test files; skipped the API-key path (`_fetch_choices`, out of scope in the guide) and `pull` redaction. |
| Full smoke suite still green (no regression) | ☑ pass | `python3 scripts/agent_ws.py run -- python3 -B -m pytest tests -q -p no:cacheprovider -k board` → round 1: `320 passed, 2238 deselected, 6 subtests passed in 12.61s`; round 2: `320 passed, 2239 deselected, 6 subtests passed in 12.58s` (the new timing test is not selected by `-k board`; it ran in the verification command) |
| **Companion score (easy-verifier)** | ☑ N/A | not run |
| **UI: Visual regression** | ☑ N/A | no UI component |
| **UI: Design-system compliance** | ☑ N/A | no UI component |
| **UI: Responsiveness at target viewports** | ☑ N/A | no UI component |

Real run (pty, scratch project, `python3 scripts/board_sync.py init`): team `ENG` + "Sara Linh" → exit 0, `me: SaraLinh`; "Nguyễn Văn A" with `LINEAR_API_KEY=ab` → exit 0; 37-character key body as team key → exit 1, no `board.json`, "the team key holds an API key"; `lin_ api_abc` as name → exit 1; 16+ set key (with spaces around it) pasted without its start → exit 1; same key set with name "Sara Linh" → exit 0.

**Verdict: PASS**

---

## Round 2 findings (fresh context, commit 24c7160f)

Scope: the change since 7a30136d: `KEY_BODY_RUN` (`scripts/board_sync.py:591`), the last line of `_holds_secret` (`:607`), and `test_p3_1_a_long_paste_does_not_hang_the_check` (`tests/test_t395_key_checks.py:82-88`). Skills run: code-review, security-review (Medium risk). No change under `.claude/` (`git diff --stat main...HEAD -- .claude` is empty).

**Verdict: PASS.** No P0, P1 or P2. Round 1 P3-1 is fixed. One new P3 note.

Is the behaviour identical to round 1? Yes. Reasoning: both regexes use the ASCII class `[A-Za-z0-9]`, so a run is a maximal ASCII letter-digit string. The old pattern matched when some start position had 32+ letters or digits ahead and a digit later in the same run. Position 0 of any run of 32+ with a digit satisfies both, so old = "a run of 32+ holding a digit". The new code takes each maximal run of 32+ (`{32,}` is greedy, so `findall` never splits a run) and tests it for a digit; run characters are ASCII, so `str.isdigit()` equals `[0-9]`. Measured: a differential fuzz of 200,000 random strings (letters, digits, space, `_`, `-`, `.`, accented letters, Arabic-Indic and fullwidth digits, lengths 0-90, a digit planted in 30 percent) gave 0 mismatches between the round 1 pattern and the new code. An exhaustive boundary check (lengths 30, 31, 32, 33, 64; the digit at every position) matched and gave True only for length 32 and above.

Is it linear? Yes. `findall` of `[A-Za-z0-9]{32,}` takes a long run in one greedy pass; a run under 32 is scanned from each of its at most 31 start positions, so the work is bounded by 31 times the input. The digit test visits each run character once. Measured (the new code): 200,000 letters 0.005 s; 200,000 letters plus a final digit 0.005 s; 320,000 characters of "31 letters, space" repeated 0.012 s (the worst case for the pattern); 200,000 characters of "a " 0.002 s; 320,000 of "31 letters, hyphen" 0.012 s. Round 1 measured 69 s for 100,000 letters.

| # | Sev | Where | Failure scenario |
|---|-----|-------|------------------|
| 1 | P3 | `tests/test_t395_key_checks.py:82-88` | The timing test fails by assertion only after the call returns. If the quadratic form returns, the call itself takes minutes (200,000 letters) and the test hangs instead of failing, so the failure shows as a stuck run, not a red test. Also the `< 2` bound covers both calls together; it is loose enough (measured 0.01 s) not to flake. Optional: a smaller input (for example 30,000 letters, about 6 s on the old pattern) would fail in bounded time. Not a defect in the code under review. |

Round 1 P3 #2, #3 and #4 stay accepted as the Supervisor recorded (Auto decision 5). No new secret path: the refusal text still does not echo the answer, and the set of refused inputs is the same as in round 1.

Verification Command, round 2: `python3 scripts/agent_ws.py run -- python3 -B -m pytest tests/test_t395_key_checks.py tests/test_board_init.py tests/test_t393_board_key_echo.py -q -p no:cacheprovider` -> `72 passed in 0.42s`. Smoke: `-k board` -> `320 passed, 2239 deselected, 6 subtests passed in 12.58s`.

**Verdict (round 2): PASS**
