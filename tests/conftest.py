"""Suite-wide guard for `tests/` (T385): a test leaves the working directory as it found it.

One test that changed into its temp folder, in-process, made about 90 later tests fail in a full
run (the folder was deleted under them). The guard fails the offender and puts the directory back.
Use `monkeypatch.chdir`, which undoes itself.
"""
import os

import pytest


@pytest.fixture(autouse=True)
def _working_directory_is_left_unchanged():
    before = os.getcwd()
    yield  # autouse: set up first, so it checks after the test's own fixtures are undone
    try:
        after = os.getcwd()
    except FileNotFoundError:
        after = "<deleted>"
    if after != before:
        os.chdir(before)
        pytest.fail(f"this test left the working directory changed ({after}); use monkeypatch.chdir")
