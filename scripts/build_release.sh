#!/bin/sh
# scripts/build_release.sh <out_dir> — T351: build the release tree of the kit.
#
# The tree holds what an install (`setup.sh` / `update.sh`) or a plugin install reads, and nothing
# else: every MANIFEST path (field 1; `!` lines are exclusions, removed from the tree), plus the
# installer and the plugin files in RELEASE_EXTRA. Links are copied as the files they name (`cp -RL`,
# ADR-0001), so `plugin/` works from a repo with no dev tree behind it. Dev records (tasks/, memory/,
# tests/, site/, boards, .github/) stay out. `.github/workflows/release.yml` publishes the tree.
#
# Run from the repo root. <out_dir> must not exist. A path that is missing fails the build, by
# name, and leaves no tree: the tree is built in a temp folder and moved into place at the end.
set -eu

RELEASE_EXTRA="setup.sh update.sh lib CLAUDE.md CLAUDE_LEGACY.md .claude/settings.json scripts/agent_ws.py
plugin .claude-plugin hooks commands scripts/plugin_init.py README.md LICENSE"

die() { printf 'build_release: %s\n' "$1" >&2; exit 1; }

[ $# -eq 1 ] && [ -n "$1" ] || die "usage: sh scripts/build_release.sh <out_dir>"
OUT=$1
[ -f MANIFEST ] || die "run from the repo root (no MANIFEST here)"
[ ! -e "$OUT" ] && [ ! -L "$OUT" ] || die "$OUT already exists; give a new folder"

STAGE=$(mktemp -d "${TMPDIR:-/tmp}/kit-release.XXXXXX")
trap 'rm -rf "$STAGE"' EXIT
trap 'exit 130' INT TERM HUP  # a signal ends the build: the EXIT trap removes the stage, nothing moves
REPO=$(pwd -P)

# ROOTS: every path this release ships (no path holds a space: MANIFEST and RELEASE_EXTRA are fixed words).
# `scripts` is a link target only: `plugin/scripts` links to the whole folder (the plugin ships it today).
ROOTS="MANIFEST $RELEASE_EXTRA scripts"
while IFS= read -r line || [ -n "$line" ]; do
  case $line in ''|'#'*|'!'*) continue ;; *) ROOTS="$ROOTS ${line%%[[:space:]]*}" ;; esac
done < MANIFEST
in_roots() {  # in_roots <absolute path>: under a shipped path, and not in .git
  case $1 in "$REPO"/.git|"$REPO"/.git/*) return 1 ;; esac
  for root in $ROOTS; do
    case $1 in "$REPO/$root"|"$REPO/$root"/*) return 0 ;; esac
  done
  return 1
}

copy() {  # copy <relative path>
  case $1 in /*|..|../*|*/..|*/../*) die "path '$1' must stay inside the repo" ;; esac
  [ -e "$1" ] || die "missing path: $1"
  # A link is copied as the file it names (`cp -RL`). So every file the copy reaches, links followed
  # at any depth, must really sit under a path this release ships (ROOTS) and never in .git: else a
  # release could publish a file from outside the kit or a dev record (review F6, R2-3).
  find -L "$1" | while IFS= read -r file; do
    [ -e "$file" ] || die "broken link: $file"
    target=$(readlink -f "$file")
    in_roots "$target" || die "link to a path the release does not ship: $file -> $target"
  done || exit 1
  mkdir -p "$STAGE/$(dirname "$1")"
  cp -RL "$1" "$STAGE/$1" || die "copy failed: $1"
}

copy MANIFEST
while IFS= read -r line || [ -n "$line" ]; do
  case $line in
    ''|'#'*|'!'*) continue ;;
    *) copy "${line%%[[:space:]]*}" ;;
  esac
done < MANIFEST
for path in $RELEASE_EXTRA; do  # fixed words, no space or glob in any of them
  [ -e "$STAGE/$path" ] || copy "$path"
done
while IFS= read -r line || [ -n "$line" ]; do  # one exclusion per line: no word splitting, no glob
  case $line in '!'*) ;; *) continue ;; esac
  path=${line#!}
  case $path in ''|/*|..|../*|*/..|*/../*) die "exclusion '$path' must stay inside the repo" ;; esac
  rm -rf "${STAGE:?}/$path"
done < MANIFEST
find "$STAGE" -name __pycache__ -type d -prune -exec rm -rf {} +
find "$STAGE" -name '*.pyc' -type f -exec rm -f {} +

chmod 755 "$STAGE"  # mktemp -d gives 0700
mkdir -p "$(dirname "$OUT")"
mv "$STAGE" "$OUT"
trap - EXIT INT TERM HUP
printf 'build_release: wrote %s (%s files)\n' "$OUT" "$(find "$OUT" -type f | wc -l | tr -d ' ')"
