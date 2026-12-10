"""Keep T148's trace anchors out of the real home during tests.

Every test that runs `post_tool_trace.py` would otherwise append anchors under
~/.claude/harness-anchors/. Subprocesses inherit os.environ, so setting the
override here, at collection time, covers them all. A test that needs its own
anchor directory sets CLAUDE_TRACE_ANCHOR_DIR in its subprocess env.
"""
import atexit
import os
import shutil
import tempfile

if not os.environ.get("CLAUDE_TRACE_ANCHOR_DIR"):
    _ANCHOR_DIR = tempfile.mkdtemp(prefix="t148_test_anchors_")
    os.environ["CLAUDE_TRACE_ANCHOR_DIR"] = _ANCHOR_DIR
    atexit.register(shutil.rmtree, _ANCHOR_DIR, True)


# T386: the working-directory guard of `tests/` (T385) runs here too. Without it, a test in this
# folder that changes into a temp folder and deletes it passes, and every later test errors.
import sys  # noqa: E402

sys.path.append(os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tests")))
from cwd_guard import (  # noqa: E402,F401  (fixtures: pytest finds them by name here)
    _module_leaves_working_directory_unchanged, _working_directory_is_left_unchanged)
