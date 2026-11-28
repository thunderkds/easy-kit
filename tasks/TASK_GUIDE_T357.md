# TASK_GUIDE — T357: One "minimum you need to know" page on the site
**Date**: 2026-11-28
**Complexity Level**: C1
**Risk Level**: Low
**Priority**: P2
**Assigned agent**: frontend-developer
**Agent guide**: `agents/frontend.md`

---

## Mandatory Startup (Do Not Skip)

1. Read `PROJECT_SPEC.md`
2. Read the memory slice in your spawn prompt. Read `memory/MEMORY.md` in full only if your work reaches what the slice misses
3. Read this file completely
4. Read `agents/frontend.md`
5. Apply the C1 process from the Complexity matrix in your role guide

If docs/legacy/ exists (legacy mode): also read `docs/legacy/risk-hotspots.md` and `docs/legacy/architecture.md`.

---

## Requirement (Pillar 1 — Adapt the requirement)

Board row, registered 2026-11-25:
> "Onboarding: one \"minimum you need to know\" page (track, session tag, task guide, board, merge gate; nothing else) on the site, linked from README and `index.html`"

User, 2026-11-28: "picking the tasks as parallel and working automate, [admin]".

**Restated intent**:
> A new user reads one short page and knows the five things they meet first.

**Out of scope**:
- Any sixth topic, any redesign of another page, any script or external asset
- Any change to the doctrine the page describes

**Requirement Refs**: None — the repo has no `PRD.md`.

### Requirement Fidelity Gate (sign off BEFORE implementation)

- [x] Restated intent confirmed to match the request (Supervisor, under `[admin]`: it restates the board row)
- [x] Domain terms align with `PROJECT_SPEC.md` glossary
- [x] Every Acceptance Criterion below traces to a line in the Requirement
- [x] All Requirement Refs exist in `PRD.md` (N/A: no `PRD.md`)

---

## Dependencies & Reachability

**Depends on**: None

**Entry point**: `start.html`

---

## Acceptance Criteria

| # | Criterion (testable) | Traces to requirement |
|---|----------------------|-----------------------|
| 1 | `site/start.html` has exactly five topic sections, in this order: track, session tag, task guide, board, merge gate | "one page (track, session tag, task guide, board, merge gate" |
| 2 | Negative: it has no other topic section | "nothing else" |
| 3 | `site/index.html` and `README.md` link to it | "linked from README and `index.html`" |
| 4 | Every statement on the page agrees with `AGENTS.md` and `docs/claude-md/tracks.md` | "need to know" |
| 5 | It uses `theme.css`, loads nothing from another host, and has no sideways scroll at 375, 768 and 1280 px | "on the site" |

---

## Evaluation & Acceptance (How we know the agent worked correctly)

### Success Criteria (observable, pass/fail)

| # | Given (input/state) | Expect (output/behavior) | How it's checked |
|---|---------------------|--------------------------|------------------|
| 1 | the page | five sections in order; links resolve | automated test, red first |
| 2 | the existing site and README tests | green (README keeps its line cap) | test run |
| 3 | screenshots at 375, 768, 1280 px | readable, no overlap, no sideways scroll | `ux-evaluate` |

### Verification Command (exact, runnable)

```bash
python3 -m pytest -q tests/test_t357_start_page.py tests/test_site_content.py tests/test_site_story.py tests/test_site_visual_first.py tests/test_site_changelog.py tests/test_readme_slim.py
```

### Evidence (filled by reviewer at Stage 4/5)

> **Moved.** Filled in `tasks/TASK_REVIEW_T357.md`.

---

## Demonstration

> **Moved.** See `tasks/TASK_REVIEW_T357.md`.

---

## UI / Design Acceptance Criteria

### 1. Visual Regression

| Screen / Component | Verification method | Expected result |
|-------------------|---------------------|-----------------|
| `start.html` | screenshot, LLM vision | matches the look of `docs.html` |
| `index.html` | screenshot, LLM vision | only the new link differs |

### 2. Design-System Compliance

| Criterion | Verification method | Expected result |
|-----------|---------------------|-----------------|
| Colors, fonts, spacing | CSS audit | only `theme.css` tokens; no new colour or font value |

### 3. Layout / Responsiveness

| Viewport | Verification method | Expected result |
|----------|---------------------|-----------------|
| 375px | screenshot and scroll-width check | one column, no sideways scroll |
| 768px | screenshot and scroll-width check | no sideways scroll |
| 1280px | screenshot and scroll-width check | readable line length |

### 4. UX Acceptance Criteria

| User story | User goal | Flow / state | Pass condition (observable) |
|------------|-----------|--------------|-----------------------------|
| "one minimum you need to know page" | learn the five things | open the page from `index.html` | five headings show in order and a link leads back, at 375px and 1280px |

---

## Approach

**Pattern reference**: `site/docs.html` — page head, `theme.css` use, navigation.
**Vital slice**: one static page and two links.
**Cut list**: no diagram, no search, no script, no GitHub issue.

---

## Edge Case Checklist

- [ ] Long code words (`[admin]`, file paths) at 375 px
- [ ] Both light and dark, if the theme has both
- [ ] A test that lists site pages must know the new one
- [ ] Pin-test pre-flight: the `Pre-existing pin tests` row below is filled before work starts
- [ ] Stale references: grep README and `site/` for a list of pages or a page count

---

## Files to Change (Predicted)

| File | Change |
|------|--------|
| `site/start.html` | new |
| `site/index.html` | one link |
| `README.md` | one link |
| `site/docs.html` | change log line |
| `tests/test_t357_start_page.py` | new |
| Pre-existing pin tests | `tests/test_site_*.py`, `tests/test_readme_slim.py`, `tests/test_site_changelog.py` (line equals the board title) |

## Files Must NOT Touch

| File | Reason |
|------|--------|
| `AGENTS.md`, `docs/claude-md/**` | the source of truth; read only |
| `.claude/**`, `PROJECT_KANBAN.md`, `memory/` | Supervisor only |

---

## Test Plan

Write the page test first and see it fail. Then the page. Then the Verification Command and screenshots.

---

## Completion Checklist

- [ ] Implementation done
- [ ] Tests written AND pass — output in the final report
- [ ] `ux-evaluate` run
- [ ] Commit on the task branch

---

## Questions Log
