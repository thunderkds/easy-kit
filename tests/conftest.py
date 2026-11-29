"""Suite-wide guard for `tests/` (T385, T386): a test or module leaves the working directory as it
found it. The fixtures live in `tests/cwd_guard.py`, shared with `.claude/hooks/tests/conftest.py`.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cwd_guard import (  # noqa: E402,F401  (fixtures: pytest finds them by name here)
    _module_leaves_working_directory_unchanged, _working_directory_is_left_unchanged)
