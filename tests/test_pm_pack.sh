#!/bin/bash
# tests/test_pm_pack.sh — packs/pm ships the PM agent, its skill and the user guide (T359).
#
# Covers AC 1-7 of tasks/TASK_GUIDE_T359.md. Mutation controls run the same checks
# against mutant copies, so the checks are seen failing on every run:
#   M1 the agent file without the never-edit rule
#   M2 the skill without its Scope check section
#   M3 PACK.md with a `setup.sh --pack` line
#   M4 the agent file without the tech-lead roadmap overlap rule
#   M5 the tech-lead skill without its guard for docs/roadmap.md
#   M6 the agent file without the re-approval rule for a refreshed roadmap
#
# Run: bash tests/test_pm_pack.sh
set -u

SCRIPT_DIR=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
REPO_ROOT=$(CDPATH='' cd -- "$SCRIPT_DIR/.." && pwd)
PACK="$REPO_ROOT/packs/pm"

PASS=0
FAIL=0
pass() { PASS=$((PASS + 1)); printf 'PASS: %s\n' "$1"; }
fail() { FAIL=$((FAIL + 1)); printf 'FAIL: %s\n' "$1" >&2; }
verdict() {
  _vp=$1; _vf=$2; shift 2
  if "$@" 2>/dev/null; then pass "$_vp"; else fail "$_vf"; fi
}

WORK=$(mktemp -d "${TMPDIR:-/tmp}/pm-pack-test.XXXXXX")
trap 'rm -rf "$WORK"' EXIT INT TERM HUP

# fm_value <file> <key> -> the frontmatter value of <key> (first --- block only)
fm_value() {
  awk -v k="$2" '
    NR == 1 && $0 == "---" { infm = 1; next }
    infm && $0 == "---" { exit }
    infm && index($0, k ":") == 1 { sub("^" k ":[ \t]*", ""); print; exit }
  ' "$1"
}

# ── AC 1 — files and frontmatter ─────────────────────────────────────────────
check_files() {
  [ -f "$1/PACK.md" ] && [ -f "$1/agents/pm.md" ] && [ -f "$1/skills/scope-roadmap/SKILL.md" ]
}
check_agent_frontmatter() {
  _a="$1/agents/pm.md"
  [ "$(fm_value "$_a" name)" = "pm" ] || return 1
  _d=$(fm_value "$_a" description | sed 's/^"//')
  case "$_d" in "Use when"*) ;; *) return 1 ;; esac
  _t=$(fm_value "$_a" tools)
  [ -n "$_t" ] || return 1
  case ", $_t," in *", Agent,"*) return 1 ;; esac
}
check_skill_frontmatter() {
  _s="$1/skills/scope-roadmap/SKILL.md"
  [ "$(fm_value "$_s" name)" = "scope-roadmap" ] && [ -n "$(fm_value "$_s" description)" ]
}

# ── AC 2 — the agent's hard rules ────────────────────────────────────────────
check_agent_rules() {
  _a="$1/agents/pm.md"
  grep -q 'Roadmap first' "$_a" || { echo "roadmap-first" >&2; return 1; }
  grep -q 'Approved by:' "$_a" || { echo "approval line" >&2; return 1; }
  grep -q '`\[auto\]` means draft only' "$_a" || { echo "auto" >&2; return 1; }
  grep -q 'Never edit `PRD.md`, `PROJECT_SPEC.md`, `README.md` or `PROJECT_KANBAN.md`' "$_a" || { echo "never-edit" >&2; return 1; }
  grep -q 'You write no code, move no board card, merge nothing and set no priority' "$_a" || { echo "no-code" >&2; return 1; }
  grep -q 'Source' "$_a" && grep -q '(inferred)' "$_a" || { echo "sources" >&2; return 1; }
  grep -q 'A refresh that changes an approved roadmap empties its `Approved by:` line' "$_a" || { echo "re-approval" >&2; return 1; }
}

# ── AC 3 — skill sections and the proposed-edit format ───────────────────────
section_of() {
  awk -v h="### $2" '
    $0 == h { on = 1; next }
    on && /^##/ { exit }
    on { print }
  ' "$1"
}
check_skill_sections() {
  _s="$1/skills/scope-roadmap/SKILL.md"
  for _h in "Roadmap" "Scope check" "Top-document check"; do
    _body=$(section_of "$_s" "$_h")
    [ -n "$_body" ] || { echo "no section: $_h" >&2; return 1; }
    for _part in "Needed when" "Required content" "Sources to read"; do
      printf '%s\n' "$_body" | grep -q "$_part" || { echo "$_h lacks '$_part'" >&2; return 1; }
    done
  done
  section_of "$_s" "Roadmap" | grep -q 'timeline' || { echo "no timeline skeleton" >&2; return 1; }
  grep -q '^| File | Line | Current text | Proposed text | Reason | Source |' "$_s" || { echo "edit format" >&2; return 1; }
}

# ── AC 4 — overlap with the tech-lead roadmap ────────────────────────────────
check_overlap_rule() {
  grep -q 'If `docs/architecture/roadmap.md` exists, write no `docs/roadmap.md`' "$1/agents/pm.md" || { echo "agent overlap" >&2; return 1; }
  grep -q 'docs/architecture/roadmap.md' "$1/PACK.md" || { echo "PACK.md overlap" >&2; return 1; }
}

# AC 4 (tech-lead side): the guard runs both ways (tech-lead pack dir $1)
check_tech_lead_guard() {
  grep -q 'If `docs/roadmap.md` exists (the `pm` pack keeps it), row 6 is a link row to it' "$1/skills/architecture-docs/SKILL.md" || { echo "tech-lead skill guard" >&2; return 1; }
  grep -q 'docs/roadmap.md' "$1/PACK.md" || { echo "tech-lead PACK.md guard" >&2; return 1; }
}

# ── AC 5 — PACK.md layout and user guide ─────────────────────────────────────
check_pack_md() {
  _p="$1/PACK.md"
  for _h in "## When to use this pack" "**Do NOT select if:**" "## What this pack adds" "**Boundary from core agents:**" "## Agents installed" "## Skills installed" "## User guide" "select-packs"; do
    grep -qF -- "$_h" "$_p" || { echo "PACK.md lacks '$_h'" >&2; return 1; }
  done
  grep -q 'cp packs/pm/agents/pm.md agents/' "$_p" || { echo "no agent copy line" >&2; return 1; }
  grep -q 'cp -r packs/pm/skills/scope-roadmap skills/' "$_p" || { echo "no skill copy line" >&2; return 1; }
  for _w in "Stage 2" "On demand" "Refresh" 'Agent({ subagent_type: "pm"' "docs/roadmap.md"; do
    grep -qF -- "$_w" "$_p" || { echo "PACK.md lacks '$_w'" >&2; return 1; }
  done
  if grep -q 'setup\.sh.*--pack' "$_p"; then echo "PACK.md has a setup.sh --pack line" >&2; return 1; fi
}

# ── AC 6 — listed in README, folder-structure and the site; AC 7 not active ─
check_listed() {
  grep -q '`pm`' "$REPO_ROOT/README.md" || { echo "README" >&2; return 1; }
  grep -q '^   - packs/pm/ — ' "$REPO_ROOT/docs/claude-md/folder-structure.md" || { echo "folder-structure" >&2; return 1; }
  grep -q '<td data-label="Pack"><code>pm</code></td>' "$REPO_ROOT/site/docs.html" || { echo "site row" >&2; return 1; }
  grep -q '<span class="num">7</span><span class="label">optional domain packs' "$REPO_ROOT/site/docs.html" || { echo "site count" >&2; return 1; }
}
check_not_activated() {
  [ ! -e "$REPO_ROOT/agents/pm.md" ] && [ ! -e "$REPO_ROOT/skills/scope-roadmap" ] \
    && [ ! -e "$REPO_ROOT/.claude/agents/pm.md" ] && [ ! -e "$REPO_ROOT/.claude/skills/scope-roadmap" ]
}

verdict "AC1: PACK.md, agent and skill files exist" "AC1 files" check_files "$PACK"
verdict "AC1: agent frontmatter (name pm, 'Use when', tools without Agent)" "AC1 agent frontmatter" check_agent_frontmatter "$PACK"
verdict "AC1: skill frontmatter (name scope-roadmap, description)" "AC1 skill frontmatter" check_skill_frontmatter "$PACK"
verdict "AC2: agent file states the hard rules" "AC2 agent rules" check_agent_rules "$PACK"
verdict "AC3: skill sections, timeline skeleton, proposed-edit format" "AC3 skill sections" check_skill_sections "$PACK"
verdict "AC4: tech-lead roadmap overlap rule in agent and PACK.md" "AC4 overlap" check_overlap_rule "$PACK"
verdict "AC4: tech-lead links to docs/roadmap.md when it exists" "AC4 tech-lead guard" check_tech_lead_guard "$REPO_ROOT/packs/tech-lead"
verdict "AC5: PACK.md layout, user guide, no setup.sh --pack line" "AC5 PACK.md" check_pack_md "$PACK"
verdict "AC6: README, folder-structure and site list the pm pack; site count is 7" "AC6 listed" check_listed
verdict "AC7: the pack is not activated" "AC7 activated" check_not_activated

# ── Mutation controls ────────────────────────────────────────────────────────
make_mutant() { mkdir -p "$WORK/$1"; cp -r "$PACK" "$WORK/$1/pm"; }
# expect_fail <label> <check> <dir>
expect_fail() {
  if ! "$2" "$3" 2>/dev/null; then pass "$1: the check fails on the mutant"; else fail "$1: the check passed on the mutant"; fi
}

make_mutant m1
sed -i '/Never edit `PRD.md`, `PROJECT_SPEC.md`/d' "$WORK/m1/pm/agents/pm.md"
expect_fail "M1 agent without the never-edit rule" check_agent_rules "$WORK/m1/pm"

make_mutant m2
sed -i 's/^### Scope check$/### Scope/' "$WORK/m2/pm/skills/scope-roadmap/SKILL.md"
expect_fail "M2 skill without the Scope check section" check_skill_sections "$WORK/m2/pm"

make_mutant m3
printf '\nsh ~/.supervisor/setup.sh --pack=pm\n' >> "$WORK/m3/pm/PACK.md"
expect_fail "M3 PACK.md with a setup.sh --pack line" check_pack_md "$WORK/m3/pm"

make_mutant m4
sed -i '/If `docs\/architecture\/roadmap.md` exists, write no `docs\/roadmap.md`/d' "$WORK/m4/pm/agents/pm.md"
expect_fail "M4 agent without the overlap rule" check_overlap_rule "$WORK/m4/pm"

mkdir -p "$WORK/m5"; cp -r "$REPO_ROOT/packs/tech-lead" "$WORK/m5/tech-lead"
sed -i '/If `docs\/roadmap.md` exists (the `pm` pack keeps it)/d' "$WORK/m5/tech-lead/skills/architecture-docs/SKILL.md"
expect_fail "M5 tech-lead skill without the docs/roadmap.md guard" check_tech_lead_guard "$WORK/m5/tech-lead"

make_mutant m6
sed -i '/A refresh that changes an approved roadmap empties/d' "$WORK/m6/pm/agents/pm.md"
expect_fail "M6 agent without the re-approval rule" check_agent_rules "$WORK/m6/pm"

printf '\n%d passed, %d failed\n' "$PASS" "$FAIL"
[ "$FAIL" -eq 0 ]
