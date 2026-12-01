#!/bin/sh
# tests/test_t406_kit_release.sh — T406 (from T351): easy-kit's public tree holds only the kit, an
# install from it equals an install from the dev repo, and the generated publish workflow works.
#
# Coverage (tasks/TASK_GUIDE_T351.md, kept by tasks/TASK_GUIDE_T406.md AC5; the generic
# PUBLISH_MANIFEST rules are in tests/test_t406_publish_mirror.py):
#   AC1 the kit paths are in the tree        AC4 install from the tree == install from the dev repo
#   AC2 no dev records in the tree           AC6 the workflow names the secret, never force-pushes
#   AC3 no symlink in the tree               AC7 a missing path fails the build, no partial tree
#   AC5 the workflow triggers and target
#
# Offline: clones this repo's committed HEAD, builds from that clone, runs the REAL setup.sh twice.
# Run: bash tests/test_t406_kit_release.sh
set -u

SCRIPT_DIR=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
REPO_ROOT=$(CDPATH='' cd -- "$SCRIPT_DIR/.." && pwd)
# shellcheck source=tests/lib/pty.sh
. "$SCRIPT_DIR/lib/pty.sh"
detach_from_terminal "$0" "$@"

PASS=0
FAIL=0
pass() { PASS=$((PASS + 1)); printf 'PASS: %s\n' "$1"; }
fail() { FAIL=$((FAIL + 1)); printf 'FAIL: %s\n' "$1" >&2; }

WORK=$(mktemp -d "${TMPDIR:-/tmp}/t406-release.XXXXXX")
trap 'rm -rf "$WORK"' EXIT INT TERM HUP

git clone -q "file://$REPO_ROOT" "$WORK/dev" || { echo "FATAL: cannot clone $REPO_ROOT" >&2; exit 2; }
DEV="$WORK/dev"
REL="$WORK/release"

# ── AC1-3: build ─────────────────────────────────────────────────────────────
if (cd "$DEV" && python3 scripts/publish_mirror.py build "$REL") >"$WORK/build.log" 2>&1; then
  pass "build: scripts/publish_mirror.py build exits 0"
else
  fail "build: scripts/publish_mirror.py build failed"; cat "$WORK/build.log" >&2
fi

missing=""
for p in MANIFEST setup.sh update.sh lib/harness-fetch.sh lib/merge-settings.py CLAUDE.md CLAUDE_LEGACY.md \
         .claude/settings.json scripts/agent_ws.py plugin/.claude-plugin/plugin.json .claude-plugin/marketplace.json \
         .claude-plugin/plugin.json hooks/hooks.json README.md LICENSE AGENTS.md skills agents templates packs \
         .claude/hooks docs/claude-md; do
  [ -e "$REL/$p" ] || missing="$missing $p"
done
# every MANIFEST path (field 1, `!` lines skipped) is in the tree
while IFS= read -r line; do
  case $line in ''|'#'*|'!'*) continue ;; esac
  p=${line%%[[:space:]]*}
  [ -e "$REL/$p" ] || missing="$missing $p"
done < "$DEV/MANIFEST"
if [ -z "$missing" ]; then pass "AC1: every kit path is in the tree"; else fail "AC1: missing:$missing"; fi

leaked=""
for p in tasks memory tests site experiments .github PROJECT_KANBAN.md PROJECT_SPEC.md PRD.md \
         .claude/hooks/tests .claude/hooks/.state docs/prd docs/adr docs/ddr PUBLISH_MANIFEST; do
  [ -e "$REL/$p" ] && leaked="$leaked $p"
done
if [ -z "$leaked" ]; then pass "AC2: no dev record is in the tree"; else fail "AC2: dev records in the tree:$leaked"; fi

if [ -z "$(find "$REL" -type l)" ]; then
  pass "AC3: the tree holds no symlink"
else
  fail "AC3: links in the tree: $(find "$REL" -type l | head -3 | tr '\n' ' ')"
fi
if cmp -s "$DEV/plugin/skills/wake/SKILL.md" "$REL/plugin/skills/wake/SKILL.md" 2>/dev/null \
   || { [ -e "$DEV/plugin/skills" ] && diff -r "$DEV/plugin/skills" "$REL/plugin/skills" >/dev/null 2>&1; }; then
  pass "AC3: plugin/ files have the bytes of the files their links name"
else
  fail "AC3: plugin/ content differs from what its links name"
fi
[ "$(du -sk "$REL" | cut -f1)" -lt "$(du -sk "$DEV" | cut -f1)" ] \
  && pass "AC2: the tree is smaller than the dev repo ($(du -sh "$REL" | cut -f1) vs $(du -sh "$DEV" | cut -f1) with .git)" \
  || fail "AC2: the tree is not smaller than the dev repo"

# ── AC4: install from the tree == install from the dev repo ─────────────────
git -C "$REL" init -q && git -C "$REL" add -A && git -C "$REL" -c user.email=t@t -c user.name=t commit -q -m release
install_from() {  # install_from <source repo> <target>
  mkdir -p "$2" && git -C "$2" init -q
  ( cd "$2" && SUPERVISOR_REPO="file://$1" SUPERVISOR_PATH="$WORK/no-clone" \
      bash "$1/setup.sh" </dev/null >"$2.log" 2>&1 )
}
if install_from "$DEV" "$WORK/p-dev" && install_from "$REL" "$WORK/p-rel"; then
  # The lock's "kit_commit" is the source's own commit ID (it only names backups): set it aside.
  # Any other line that differs is a real difference.
  for p in "$WORK/p-dev" "$WORK/p-rel"; do
    grep -v '"kit_commit":' "$p/.claude/harness-lock.json" > "$p.lock" && mv "$p.lock" "$p/.claude/harness-lock.json"
  done
  if diff -r -x .git "$WORK/p-dev" "$WORK/p-rel" >"$WORK/install.diff" 2>&1; then
    pass "AC4: an install from the release tree equals an install from the dev repo ($(find "$WORK/p-rel" -type f -not -path '*/.git/*' | wc -l | tr -d ' ') files)"
  else
    fail "AC4: the two installs differ"; head -20 "$WORK/install.diff" >&2
  fi
else
  fail "AC4: an install failed"; tail -5 "$WORK/p-dev.log" "$WORK/p-rel.log" >&2
fi

# ── AC7: a missing path fails the build, no partial tree ─────────────────────
BAD="$WORK/bad"
cp -R "$DEV" "$BAD"
printf 'no/such/path\n' >> "$BAD/MANIFEST"
if (cd "$BAD" && python3 scripts/publish_mirror.py build "$WORK/bad-out") >"$WORK/bad.log" 2>&1; then
  fail "AC7: a missing MANIFEST path did not fail the build"
elif grep -q 'no/such/path' "$WORK/bad.log" && [ ! -e "$WORK/bad-out" ]; then
  pass "AC7: a missing path fails the build by name and leaves no tree"
else
  fail "AC7: wrong failure: $(cat "$WORK/bad.log")"
fi
if (cd "$DEV" && python3 scripts/publish_mirror.py build "$REL") >/dev/null 2>&1; then
  fail "AC7: building into an existing folder did not refuse"
else
  pass "AC7: the build refuses an existing output folder"
fi

# Review F6: a link that names a file outside the repo, or into .git, fails the build.
for target in /etc/hostname .git/config; do
  L="$WORK/link-$(printf '%s' "$target" | tr -c 'a-z' _)"
  cp -R "$DEV" "$L"
  ln -s "$( [ "${target#/}" = "$target" ] && printf '%s/%s' "$L" "$target" || printf '%s' "$target")" "$L/plugin/leak"
  if (cd "$L" && python3 scripts/publish_mirror.py build "$L-out") >"$L.log" 2>&1; then
    fail "AC7: a link to $target was published"
  elif grep -q 'plugin/leak' "$L.log" && [ ! -e "$L-out" ]; then
    pass "AC7: a link to $target fails the build by name, no tree"
  else
    fail "AC7: link to $target: wrong failure: $(cat "$L.log")"
  fi
done

# Review R2-3: a link to an in-repo dev folder, or to an in-repo folder that holds a link outside.
L="$WORK/link-dev"; cp -R "$DEV" "$L"; ln -s ../tasks "$L/plugin/tasks-link"
if (cd "$L" && python3 scripts/publish_mirror.py build "$L-out") >"$L.log" 2>&1 || [ -e "$L-out" ]; then
  fail "AC7: a link to tasks/ was published"
else
  grep -q 'plugin/tasks-link' "$L.log" && pass "AC7: a link to a dev folder (tasks/) fails the build by name" \
    || fail "AC7: link to tasks/: wrong failure: $(cat "$L.log")"
fi
L="$WORK/link-via"; cp -R "$DEV" "$L"; mkdir -p "$L/dev_only"; ln -s /etc/hostname "$L/dev_only/esc"
ln -s ../dev_only "$L/plugin/viadir"
if (cd "$L" && python3 scripts/publish_mirror.py build "$L-out") >"$L.log" 2>&1 || [ -e "$L-out" ]; then
  fail "AC7: a link through an in-repo folder to a host file was published"
else
  grep -q 'plugin/viadir' "$L.log" && pass "AC7: a link through an in-repo folder to a host file fails the build" \
    || fail "AC7: link via folder: wrong failure: $(cat "$L.log")"
fi

# `scripts/` is reached only through the `plugin/scripts` link, so a link inside it is seen only
# when the guard follows links (find -L).
L="$WORK/link-deep"; cp -R "$DEV" "$L"; ln -s /etc/hostname "$L/scripts/leak"
if (cd "$L" && python3 scripts/publish_mirror.py build "$L-out") >"$L.log" 2>&1 || [ -e "$L-out" ]; then
  fail "AC7: a host file linked inside scripts/ was published through plugin/scripts"
else
  grep -q 'leak' "$L.log" && pass "AC7: a link inside a folder reached through plugin/ fails the build" \
    || fail "AC7: deep link: wrong failure: $(cat "$L.log")"
fi

# ── AC5-6: the workflow, by running its steps (review F4: no string greps) ─────
WF="$DEV/.github/workflows/publish-mirror.yml"
step() {  # step <name> -> the step's `run` script on stdout; job checks on a bad file
  python3 - "$WF" "$1" <<'PY'
import sys, yaml
doc = yaml.safe_load(open(sys.argv[1]))
job = doc["jobs"]["publish"]
if sys.argv[2] == "@job":
    print(job.get("if", ""), "|", job.get("environment", ""), "|", job.get("env", {}).get("PUBLIC_REPO", ""))
    print("tags:", doc[True]["push"]["tags"], "| dispatch:", "workflow_dispatch" in doc[True])
else:
    print(next(s["run"] for s in job["steps"] if s.get("name") == sys.argv[2]))
PY
}
if ! python3 -c "import yaml" 2>/dev/null; then
  fail "AC5: PyYAML is missing, so the workflow cannot be checked (install python3-yaml)"
else
  jobline=$(step @job)
  case $jobline in
    *"github.ref_type == 'tag'"*"| release | thunderkds/easy-kit"*"tags: ['v*'] | dispatch: True"*)
      pass "AC5: only a v* tag publishes, through the 'release' Environment, to thunderkds/easy-kit" ;;
    *) fail "AC5: job guard, Environment, target or triggers wrong: $jobline" ;;
  esac
  pins=$(python3 - "$WF" <<'PY'
import re, sys, yaml
doc = yaml.safe_load(open(sys.argv[1]))
bad = []
if doc.get("permissions") != {"contents": "read"}:
    bad.append("permissions %r" % doc.get("permissions"))
if set(doc[True]) != {"push", "workflow_dispatch"} or set(doc[True]["push"]) != {"tags"}:
    bad.append("triggers %r" % list(doc[True]))
job = doc["jobs"]["publish"]
if job.get("permissions") not in (None, {"contents": "read"}):
    bad.append("job permissions %r" % job.get("permissions"))
run = next(s["run"] for s in job["steps"] if s.get("name") == "Add one commit to the public repo")
pushes = [l for l in run.splitlines() if re.search(r"\bgit\b.*\bpush\b", l) and not l.lstrip().startswith("echo")]
if len(pushes) != 1 or not pushes[0].rstrip().endswith("push --quiet origin main"):
    bad.append("push line %r" % pushes)
if "::add-mask::" not in run:
    bad.append("no add-mask")
print("; ".join(bad))
PY
)
  if [ -z "$pins" ]; then
    pass "AC6: contents read only, tag and dispatch triggers only, one plain push of main, token masked (review R2-4)"
  else
    fail "AC6: security pins: $pins"
  fi

  step "Stop without the push token" > "$WORK/stop.sh"
  out=$(PUBLIC_REPO=thunderkds/easy-kit MIRROR_TOKEN='' sh "$WORK/stop.sh" 2>&1); rc=$?
  PUBLIC_REPO=thunderkds/easy-kit MIRROR_TOKEN='tok' sh "$WORK/stop.sh" >/dev/null 2>&1; rc2=$?
  out3=$(PUBLIC_REPO='' MIRROR_TOKEN='tok' sh "$WORK/stop.sh" 2>&1); rc3=$?
  if [ "$rc" -eq 1 ] && printf '%s' "$out" | grep -q 'EASY_KIT_RELEASE_TOKEN is not set' && [ "$rc2" -eq 0 ] \
     && [ "$rc3" -eq 1 ] && printf '%s' "$out3" | grep -q 'public repo is not set'; then
    pass "AC6: with no token or no public repo the job stops (exit 1, named); with both it goes on"
  else
    fail "AC6: token stop: empty rc=$rc ($out), set rc=$rc2, no repo rc=$rc3 ($out3)"
  fi

  # The tag check: a commit on main passes, a commit off main stops.
  G="$WORK/tagrepo"; git init -q "$G"
  git -C "$G" -c user.email=t@t -c user.name=t commit -q --allow-empty -m on-main
  on=$(git -C "$G" rev-parse HEAD); git -C "$G" update-ref refs/remotes/origin/main "$on"
  git -C "$G" checkout -q -b side
  git -C "$G" -c user.email=t@t -c user.name=t commit -q --allow-empty -m off-main
  off=$(git -C "$G" rev-parse HEAD)
  step "Stop unless the commit is on main" > "$WORK/onmain.sh"
  (cd "$G" && TAG_SHA=$on sh "$WORK/onmain.sh") >/dev/null 2>&1; r_on=$?
  (cd "$G" && TAG_SHA=$off sh "$WORK/onmain.sh") >/dev/null 2>&1; r_off=$?
  if [ "$r_on" -eq 0 ] && [ "$r_off" -eq 1 ]; then
    pass "AC5: a tag on main goes on; a tag off main stops (review F1)"
  else
    fail "AC5: on-main check: on=$r_on off=$r_off"
  fi

  # The publish step against a local bare easy-kit: one commit, history kept, then "no change".
  B="$WORK/gh"; mkdir -p "$B/thunderkds"; git init -q --bare -b main "$B/thunderkds/easy-kit.git"
  S="$WORK/seed"; git clone -q "$B/thunderkds/easy-kit.git" "$S" 2>/dev/null
  mkdir -p "$S/.github/workflows" "$S/tasks"; echo old > "$S/.github/workflows/ci.yml"; echo old > "$S/tasks/x.md"
  git -C "$S" add -A && git -C "$S" -c user.email=t@t -c user.name=t commit -q -m seed && git -C "$S" push -q origin HEAD:main
  step "Add one commit to the public repo" > "$WORK/publish.sh"
  pub() {
    rm -rf "$WORK/rt/public"; mkdir -p "$WORK/rt"
    ( RUNNER_TEMP="$WORK/rt" PUBLIC_REPO=${1:-thunderkds/easy-kit} MIRROR_TOKEN=secret-tok-123       REF_NAME=v9.9.9 DEV_SHA=abc1234 GIT_CONFIG_COUNT=1       GIT_CONFIG_KEY_0="url.file://$B/.insteadOf" GIT_CONFIG_VALUE_0="https://github.com/"       bash "$WORK/publish.sh" ) > "$WORK/pub.log" 2>&1
  }
  rm -rf "$WORK/rt"; mkdir -p "$WORK/rt"; cp -R "$REL" "$WORK/rt/release"; rm -rf "$WORK/rt/release/.git"
  if pub; then
    n=$(git -C "$B/thunderkds/easy-kit.git" rev-list --count main)
    msg=$(git -C "$B/thunderkds/easy-kit.git" log -1 --format=%s main)
    git clone -q "$B/thunderkds/easy-kit.git" "$WORK/check"
    if [ "$n" -eq 2 ] && [ "$msg" = "Release v9.9.9 (from abc1234)" ] && [ ! -e "$WORK/check/tasks" ] \
       && [ ! -e "$WORK/check/.github" ] && diff -r -x .git "$WORK/check" "$WORK/rt/release" >/dev/null \
       && ! grep -rq 'secret-tok-123' "$WORK/rt/public/.git" "$WORK/pub.log" \
       && ! grep -rqF "$(printf 'x-access-token:%s' secret-tok-123 | base64 | tr -d '\n')" "$WORK/rt/public/.git" \
       && ! grep -rqi 'extraheader' "$WORK/rt/public/.git/config"; then
      pass "AC5: the publish step adds one commit with the release tree only, history kept, no token on disk"
    else
      fail "AC5: publish result wrong (commits=$n, msg=$msg)"; cat "$WORK/pub.log" >&2
    fi
    if pub && grep -q 'No change since the last release' "$WORK/pub.log" \
       && [ "$(git -C "$B/thunderkds/easy-kit.git" rev-list --count main)" -eq 2 ]; then
      pass "AC5: a second run with no change adds no commit"
    else
      fail "AC5: a second run added a commit or failed"; cat "$WORK/pub.log" >&2
    fi
  else
    fail "AC5: the publish step failed"; cat "$WORK/pub.log" >&2
  fi
  # T406: the owner creates the public repo fresh and empty; the first release starts its main.
  # Review round 1 F3: a published .gitignore must not drop a file the build wrote.
  mkdir -p "$WORK/rt/release/d"; printf '*.log\n' > "$WORK/rt/release/.gitignore"; echo kept > "$WORK/rt/release/d/a.log"
  git init -q --bare -b main "$B/thunderkds/fresh.git"
  if pub thunderkds/fresh && [ "$(git -C "$B/thunderkds/fresh.git" rev-list --count main)" -eq 1 ]; then
    git clone -q "$B/thunderkds/fresh.git" "$WORK/check-fresh"
    if diff -r -x .git "$WORK/check-fresh" "$WORK/rt/release" >/dev/null; then
      pass "AC5: the first publish to an empty public repo adds one commit holding the whole tree, ignored names too"
    else
      fail "AC5: the first publish to an empty repo holds the wrong tree"
    fi
  else
    fail "AC5: the first publish to an empty public repo failed"; cat "$WORK/pub.log" >&2
  fi
  if ! grep -q -e '--force' -e '+main' -e 'push --tags' "$WF"; then
    pass "AC6: publish-mirror.yml has no force push and no tag push"
  else
    fail "AC6: publish-mirror.yml can force-push or push tags"
  fi
fi

# ── T406: setup.sh refreshes the workflow only where PUBLISH_MANIFEST exists ──
M="$WORK/p-mirror"; mkdir -p "$M"; git -C "$M" init -q
printf '@repo acme/demo-public\n@trigger main\nsrc\n' > "$M/PUBLISH_MANIFEST"
if ( cd "$M" && SUPERVISOR_REPO="file://$DEV" SUPERVISOR_PATH="$WORK/no-clone" bash "$DEV/setup.sh" </dev/null >"$M.log" 2>&1 ) \
   && grep -q 'acme/demo-public' "$M/.github/workflows/publish-mirror.yml" 2>/dev/null \
   && [ ! -e "$WORK/p-dev/.github" ]; then
  pass "AC1: setup.sh writes the publish workflow where PUBLISH_MANIFEST exists, and nothing where it does not"
else
  fail "AC1: setup.sh mirror wiring"; tail -5 "$M.log" >&2
fi

printf '\n%s passed, %s failed\n' "$PASS" "$FAIL"
[ "$FAIL" -eq 0 ]
