#!/bin/sh
# tests/test_t396_codex_pack_skills.sh — T396: a Codex project receives the skills of an
# activated pack. Activation copies a pack's skills into the project's skills/; Install,
# Reinstall and Update must then project them into .codex/skills/ with the kit's own rewrite
# and 8 KB cap. The pack catalog (packs/) itself stays dormant (ADR-0002).
#
# Coverage (tasks/TASK_GUIDE_T396.md):
#   AC1 Update projects a project-only skill          AC5 a kit skill comes from the kit
#   AC2 Reinstall does the same                       AC6 a folder with no SKILL.md is not projected
#   AC3 the cap skips an oversize one, by name; the ${CLAUDE_SKILL_DIR} rewrite applies
#   AC4 an inactive pack in packs/ is not projected   AC7 a Claude-only project gets no .codex/
#
# Self-contained and offline: a local fixture kit, the REAL setup.sh / update.sh via file://.
# Run: bash tests/test_t396_codex_pack_skills.sh
set -u

SCRIPT_DIR=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
REPO_ROOT=$(CDPATH='' cd -- "$SCRIPT_DIR/.." && pwd)
# shellcheck source=tests/lib/pty.sh
. "$SCRIPT_DIR/lib/pty.sh"
detach_from_terminal "$0" "$@"
SETUP="$REPO_ROOT/setup.sh"
UPDATE="$REPO_ROOT/update.sh"

PASS=0
FAIL=0
pass() { PASS=$((PASS + 1)); printf 'PASS: %s\n' "$1"; }
fail() { FAIL=$((FAIL + 1)); printf 'FAIL: %s\n' "$1" >&2; }

WORK=$(mktemp -d "${TMPDIR:-/tmp}/t396-codex-pack.XXXXXX")
trap 'rm -rf "$WORK"' EXIT INT TERM HUP
NO_CLONE="$WORK/should-not-exist-supervisor"

mk_skill() {  # mk_skill <dir> <name> <filler lines> [extra line]
  mkdir -p "$1"
  {
    printf -- '---\nname: %s\ndescription: fixture skill %s\n---\n\n' "$2" "$2"
    [ -n "${4:-}" ] && printf '%s\n' "$4"
    _i=0
    while [ "$_i" -lt "$3" ]; do
      printf 'filler line %03d: aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\n' "$_i"
      _i=$((_i + 1))
    done
  } > "$1/SKILL.md"
}

# ── Fixture kit: one kit skill, a pack catalog with one pack skill ──────────
FIXTURE="$WORK/fixture-repo"
mkdir -p "$FIXTURE/agents" "$FIXTURE/.claude/hooks" "$FIXTURE/templates" "$FIXTURE/lib"
cp "$REPO_ROOT/lib/merge-settings.py" "$FIXTURE/lib/merge-settings.py"
printf 'backend-agent-content\n' > "$FIXTURE/agents/backend.md"
printf 'hook-content\n'          > "$FIXTURE/.claude/hooks/example_hook.py"
printf 'template-content\n'      > "$FIXTURE/templates/PRD_template.md"
printf '{ "hooks": {} }\n'       > "$FIXTURE/.claude/settings.json"
printf 'GREENFIELD SUPERVISOR RULES\n' > "$FIXTURE/CLAUDE.md"
printf 'BROWNFIELD SUPERVISOR RULES\n' > "$FIXTURE/CLAUDE_LEGACY.md"
mk_skill "$FIXTURE/skills/kit-skill" kit-skill 3
mkdir -p "$FIXTURE/packs/demo"
printf 'demo pack\n' > "$FIXTURE/packs/demo/PACK.md"
# shellcheck disable=SC2016  # the literal ${...} is the text the rewrite must find
mk_skill "$FIXTURE/packs/demo/skills/pack-skill" pack-skill 3 'run ${CLAUDE_SKILL_DIR}/scripts/x.py'
cat > "$FIXTURE/MANIFEST" <<'EOF'
agents
skills          codex=.codex/skills
.claude/hooks
templates
packs
EOF
git -C "$FIXTURE" init -q
git -C "$FIXTURE" config user.email "test@example.com"
git -C "$FIXTURE" config user.name "Test"
git -C "$FIXTURE" add -A
git -C "$FIXTURE" commit -q -m "fixture kit"

new_target() {
  _t="$WORK/$1"
  mkdir -p "$_t"
  git -C "$_t" init -q
  git -C "$_t" config user.email "test@example.com"
  git -C "$_t" config user.name "Test"
  printf '%s' "$_t"
}
# pick_setup <target> <answers>: setup.sh in a pty (action/CLI menu answers, then defaults).
pick_setup() {
  ( cd "$1" \
      && SUPERVISOR_REPO="file://$FIXTURE" SUPERVISOR_PATH="$NO_CLONE" \
         run_in_pty "$2" "bash '$SETUP'" >"$WORK/last.log" 2>&1 )
}
run_update() {
  ( cd "$1" && SUPERVISOR_REPO="file://$FIXTURE" bash "$UPDATE" </dev/null >"$WORK/last.log" 2>&1 )
}
# activate <target>: what select-packs Step 5 does — copy the pack's skills into skills/.
activate() { cp -R "$1/packs/demo/skills/pack-skill" "$1/skills/pack-skill"; }

# ── Codex-only install ───────────────────────────────────────────────────────
T=$(new_target codex-only)
if pick_setup "$T" '\n2\n\n\n\n' && [ -d "$T/.codex/skills/kit-skill" ]; then
  pass "setup: Codex-only install projects the kit skill"
else
  fail "setup: Codex-only install failed"; cat "$WORK/last.log" >&2
fi

# AC4 — the dormant catalog is not projected before or after.
if [ ! -e "$T/.codex/skills/pack-skill" ] && [ -d "$T/packs/demo" ]; then
  pass "AC4: an inactive pack skill is not in .codex/skills/"
else
  fail "AC4: an inactive pack skill reached .codex/skills/"
fi

# ── AC1 — Update projects an activated pack skill ────────────────────────────
activate "$T"
mkdir -p "$T/skills/not-a-skill"; printf 'notes\n' > "$T/skills/not-a-skill/README.md"
mk_skill "$T/skills/big-pack-skill" big-pack-skill 130
if run_update "$T"; then
  if [ -f "$T/.codex/skills/pack-skill/SKILL.md" ]; then
    pass "AC1: Update projects the activated pack skill into .codex/skills/"
  else
    fail "AC1: Update left the activated pack skill out of .codex/skills/"; cat "$WORK/last.log" >&2
  fi
  # AC3 — rewrite and cap.
  # shellcheck disable=SC2016
  if grep -qF 'skills/pack-skill/scripts/x.py' "$T/.codex/skills/pack-skill/SKILL.md" \
     && ! grep -qF '${CLAUDE_SKILL_DIR}' "$T/.codex/skills/pack-skill/SKILL.md"; then
    pass "AC3: the projected pack skill gets the \${CLAUDE_SKILL_DIR} rewrite"
  else
    fail "AC3: the projected pack skill kept \${CLAUDE_SKILL_DIR}"
  fi
  if [ ! -e "$T/.codex/skills/big-pack-skill" ] && grep -q "big-pack-skill.*SKIPPED" "$WORK/last.log"; then
    pass "AC3: an oversize project skill is skipped by name, not truncated"
  else
    fail "AC3: the oversize project skill was not skipped by name"
  fi
  # AC6 — a folder with no SKILL.md.
  if [ ! -e "$T/.codex/skills/not-a-skill" ]; then
    pass "AC6: a folder with no SKILL.md is not projected"
  else
    fail "AC6: a folder with no SKILL.md was projected"
  fi
  if [ -z "$(find "$T/.codex" -type l)" ]; then
    pass "AC1: projected entries are real files, not links"
  else
    fail "AC1: .codex/ holds a link"
  fi
else
  fail "AC1: update.sh failed"; cat "$WORK/last.log" >&2
fi

# ── AC5 — the kit's copy wins for a kit skill ────────────────────────────────
# An edited kit file is an unresolved conflict with no terminal, so Update exits 2 on purpose;
# only the projection is checked here.
printf 'edited by the project\n' >> "$T/skills/kit-skill/SKILL.md"
run_update "$T"
if [ -f "$T/.codex/skills/kit-skill/SKILL.md" ] \
   && ! grep -qF 'edited by the project' "$T/.codex/skills/kit-skill/SKILL.md"; then
  pass "AC5: a kit skill is projected from the kit, not the project's edited copy"
else
  fail "AC5: the project's edited kit skill replaced the kit's copy in .codex/skills/"
fi
git -C "$T" checkout -q -- skills/kit-skill/SKILL.md 2>/dev/null \
  || sed -i '/^edited by the project$/d' "$T/skills/kit-skill/SKILL.md"

# ── AC2 — Reinstall does the same ────────────────────────────────────────────
rm -rf "$T/.codex/skills/pack-skill"
if pick_setup "$T" '2\n\n\n\n\n' && [ -f "$T/.codex/skills/pack-skill/SKILL.md" ]; then
  pass "AC2: Reinstall projects the activated pack skill into .codex/skills/"
else
  fail "AC2: Reinstall left the activated pack skill out of .codex/skills/"; cat "$WORK/last.log" >&2
fi

# ── AC1 with a linked project skill: copied as files ─────────────────────────
mk_skill "$WORK/elsewhere/linked-skill" linked-skill 2
ln -s "$WORK/elsewhere/linked-skill" "$T/skills/linked-skill"
if run_update "$T" && [ -f "$T/.codex/skills/linked-skill/SKILL.md" ] \
   && [ ! -L "$T/.codex/skills/linked-skill" ]; then
  pass "AC1: a linked project skill is projected as real files"
else
  fail "AC1: a linked project skill was not projected as real files"; cat "$WORK/last.log" >&2
fi

# ── AC7 — Claude-only project: no .codex/ ────────────────────────────────────
C=$(new_target claude-only)
if pick_setup "$C" '\n1\n\n\n\n'; then
  activate "$C"
  if run_update "$C" && [ ! -e "$C/.codex" ]; then
    pass "AC7: a Claude-only project gets no .codex/"
  else
    fail "AC7: a Claude-only project got .codex/ (or Update failed)"; cat "$WORK/last.log" >&2
  fi
else
  fail "AC7: Claude-only install failed"; cat "$WORK/last.log" >&2
fi

printf '\n%s passed, %s failed\n' "$PASS" "$FAIL"
[ "$FAIL" -eq 0 ]
