#!/usr/bin/env python3
"""scripts/publish_mirror.py - T406: publish a project's product code to a public mirror repo.

A project that wants a public, code-only copy keeps a `PUBLISH_MANIFEST` file at its root. No file
means the mirror is off and this script changes nothing. Format (docs/claude-md/publish-mirror.md):

    @repo owner/name        the public repo (required)
    @trigger tag            `tag` (a pushed v* tag publishes; default) or `main` (a push to main)
    @secret NAME            the push-token secret in the `release` Environment (default PUBLISH_MIRROR_TOKEN)
    @include FILE           read more paths (field 1) and `!` lines from FILE, e.g. easy-kit's MANIFEST
    path                    a file or folder to publish
    !path                   leave this path, and everything under it, out
Every line reads one word after its directive or `!`; the rest of the line is a note.

Commands, run from the repo root:
    python3 scripts/publish_mirror.py build <out_dir>   write the tree to publish into <out_dir>
    python3 scripts/publish_mirror.py workflow          write .github/workflows/publish-mirror.yml

The build publishes only git-tracked files under the listed paths. Links are copied as the files
they name, and the file a link names must itself pass every rule below, or the build fails by name.
Dev records never ship unless the manifest names them (the path or a path under them):
DENY_ZONES and any top-level PROJECT_KANBAN*.md or .env*.
"""
import fnmatch
import os
import re
import shutil
import subprocess
import sys
import tempfile

MANIFEST_NAME = "PUBLISH_MANIFEST"
TEMPLATE = "templates/publish-mirror.yml"
WORKFLOW = ".github/workflows/publish-mirror.yml"
DENY_ZONES = (".claude", "tasks", "memory", "agents", ".github", ".git", "CLAUDE.md", "PROJECT_SPEC.md", "PRD.md")
DENY_GLOBS = ("PROJECT_KANBAN*.md", ".env*")
DEFAULT_SECRET = "PUBLISH_MIRROR_TOKEN"
REPO_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9._-]+$")
SECRET_RE = re.compile(r"^[A-Z][A-Z0-9_]*$")
TRIGGERS = {
    "tag": ("  push:\n    tags:\n      - 'v*'",
            "github.ref_type == 'tag' && startsWith(github.ref_name, 'v')"),
    "main": ("  push:\n    branches:\n      - main",
             "github.ref == 'refs/heads/main'"),
}


class MirrorError(Exception):
    pass


def check_path(path, where):
    """Return the path in one spelling (`a//b/`, `./a` -> `a/b`, `a`); refuse one that leaves the repo."""
    if not path or path.startswith("/") or ".." in path.split("/"):
        raise MirrorError(f"{where}: path '{path}' must be relative and stay inside the repo")
    return os.path.normpath(path)


def read_manifest(name=MANIFEST_NAME):
    """Return {repo, trigger, secret, roots, excludes} from the manifest."""
    conf = {"repo": "", "trigger": "tag", "secret": DEFAULT_SECRET, "roots": [], "excludes": []}

    def read_paths(fname, allow_directives):
        with open(fname, encoding="utf-8") as fh:
            for num, raw in enumerate(fh, 1):
                line = raw.strip()
                where = f"{fname}:{num}"
                if not line or line.startswith("#"):
                    continue
                if line.startswith("@"):
                    if not allow_directives:
                        raise MirrorError(f"{where}: an included file holds paths only, not '{line}'")
                    if not line[1:].strip():
                        raise MirrorError(f"{where}: empty directive '@'")
                    key, *words = line[1:].split()  # one value word: the rest of the line is a note
                    value = words[0] if words else ""
                    if key == "include":
                        inc = check_path(value, where)
                        if not os.path.isfile(inc):
                            raise MirrorError(f"{where}: include file '{inc}' is missing")
                        read_paths(inc, False)
                    elif key in ("repo", "trigger", "secret"):
                        conf[key] = value
                    else:
                        raise MirrorError(f"{where}: unknown directive '@{key}'")
                elif line.startswith("!"):  # field 1, as for a path line: a comment or a column is not the path
                    field = line[1:].split()
                    conf["excludes"].append(check_path(field[0] if field else "", where))
                else:
                    conf["roots"].append(check_path(line.split()[0], where))

    read_paths(name, True)
    if not REPO_RE.match(conf["repo"]):
        raise MirrorError(f"{name}: '@repo owner/name' is missing or not a GitHub repo name: '{conf['repo']}'")
    if conf["trigger"] not in TRIGGERS:
        raise MirrorError(f"{name}: '@trigger' must be 'tag' or 'main', not '{conf['trigger']}'")
    if not SECRET_RE.match(conf["secret"]):
        raise MirrorError(f"{name}: '@secret' must be an UPPER_CASE secret name, not '{conf['secret']}'")
    if not conf["roots"]:
        raise MirrorError(f"{name}: lists no path to publish")
    return conf


def under(path, root):
    return root == "." or path == root or path.startswith(root + "/")


def deny_zone(path):
    top = path.split("/", 1)[0]
    if top in DENY_ZONES or any(fnmatch.fnmatchcase(top, g) for g in DENY_GLOBS):
        return top
    return None


def ships(path, conf):
    """True when a repo-relative file path may be published under the manifest's rules."""
    if any(under(path, ex) for ex in conf["excludes"]):
        return False
    zone = deny_zone(path)
    return any(under(path, r) and (zone is None or under(r, zone)) for r in conf["roots"])


def tracked_files():
    out = subprocess.run(["git", "ls-files", "-z"], capture_output=True, check=False)
    if out.returncode != 0:
        raise MirrorError("not a git repository: the build publishes git-tracked files only")
    return set(out.stdout.decode("utf-8", "surrogateescape").split("\0")) - {""}


def plan_files(conf, repo):
    """Return {published path: source path}; raise on a link that reaches outside the rules."""
    tracked = tracked_files()
    for ex in conf["excludes"]:  # a typo in a `!` line must not publish what it meant to hide
        if not any(under(t, ex) for t in tracked):
            raise MirrorError(f"exclusion '!{ex}' matches no tracked file: fix or remove the line")
    plan = {}

    def take(logical):
        if "__pycache__" in logical.split("/") or logical.endswith(".pyc"):
            return
        if not ships(logical, conf):
            return  # excluded, or a dev record no manifest line names: left out
        real = os.path.realpath(os.path.join(repo, logical))
        if not os.path.exists(real):
            raise MirrorError(f"broken link: {logical}")
        rel = os.path.relpath(real, repo)
        if rel == logical:
            if rel in tracked:
                plan[logical] = rel
            return  # an untracked file is never published
        if rel.startswith("..") or os.path.isabs(rel) or rel not in tracked or not ships(rel, conf):
            raise MirrorError(f"link to a path the publish does not ship: {logical} -> {real}")
        plan[logical] = rel

    for root in conf["roots"]:
        path = os.path.join(repo, root)
        if not os.path.lexists(path):
            raise MirrorError(f"missing path: {root}")
        if not os.path.isdir(path):
            take(root)
            continue
        for dirpath, dirnames, filenames in os.walk(path, followlinks=True):
            real_dir = os.path.realpath(dirpath)
            parent = os.path.dirname(dirpath)
            while len(parent) >= len(path):  # a folder that is its own ancestor: a link loop
                if os.path.realpath(parent) == real_dir:
                    raise MirrorError(f"link loop at {os.path.relpath(dirpath, repo)}")
                parent = os.path.dirname(parent)
            if not real_dir.startswith(repo + os.sep) and real_dir != repo:
                raise MirrorError(f"link to a path the publish does not ship: "
                                  f"{os.path.relpath(dirpath, repo)} -> {real_dir}")
            dirnames[:] = [d for d in dirnames if not (root == "." and dirpath == path and d == ".git")]
            for fname in filenames:
                take(os.path.normpath(os.path.relpath(os.path.join(dirpath, fname), repo)))
    return plan


def build(out):
    if os.path.lexists(out):
        raise MirrorError(f"{out} already exists; give a new folder")
    if not os.path.isfile(MANIFEST_NAME):
        raise MirrorError(f"no {MANIFEST_NAME} here: the mirror is off (or run from the repo root)")
    conf = read_manifest()
    repo = os.path.realpath(".")
    plan = plan_files(conf, repo)
    parent = os.path.dirname(os.path.abspath(out))
    os.makedirs(parent, exist_ok=True)
    stage = tempfile.mkdtemp(prefix=".publish-mirror.", dir=parent)
    try:
        for dest, src in sorted(plan.items()):
            target = os.path.join(stage, dest)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.copyfile(os.path.join(repo, src), target)
            shutil.copymode(os.path.join(repo, src), target)
        os.chmod(stage, 0o755)
        os.rename(stage, out)
    except BaseException:
        shutil.rmtree(stage, ignore_errors=True)
        raise
    print(f"publish_mirror: wrote {out} ({len(plan)} files) for {conf['repo']}")


def render_workflow():
    if not os.path.isfile(MANIFEST_NAME):
        print(f"publish_mirror: no {MANIFEST_NAME}: the mirror is off, nothing written")
        return
    conf = read_manifest()
    if not os.path.isfile(TEMPLATE):
        raise MirrorError(f"{TEMPLATE} is missing: update Easy Kit first")
    with open(TEMPLATE, encoding="utf-8") as fh:
        text = fh.read()
    on_block, job_if = TRIGGERS[conf["trigger"]]
    text = (text.replace("__ON__", on_block).replace("__IF__", job_if)
            .replace("__PUBLIC_REPO__", conf["repo"]).replace("__SECRET__", conf["secret"])
            .replace("__TRIGGER__", conf["trigger"]))
    os.makedirs(os.path.dirname(WORKFLOW), exist_ok=True)
    with open(WORKFLOW, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"publish_mirror: wrote {WORKFLOW} ({conf['repo']}, trigger {conf['trigger']}, secret {conf['secret']})")


def main(argv):
    try:
        if len(argv) == 3 and argv[1] == "build":
            build(argv[2])
        elif len(argv) == 2 and argv[1] == "workflow":
            render_workflow()
        else:
            raise MirrorError("usage: python3 scripts/publish_mirror.py build <out_dir> | workflow")
    except (MirrorError, OSError) as exc:
        print(f"publish_mirror: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
