"""The working-directory guard (T385, T386): a test, fixture or module leaves the working
directory as it found it.

One test that changed into its temp folder, in-process, made about 90 later tests fail in a full
run (the folder was deleted under them). Each guard fails the offender and puts the directory back.
Use `monkeypatch.chdir`, which undoes itself.

Two autouse fixtures: one per test (T385), one per module (T386), so a module-scoped fixture,
`setup_module`, `teardown_module` or `setUpClass` that moves is caught too. `tests/conftest.py` and
`.claude/hooks/tests/conftest.py` both load them. A class-scoped offender is caught at the end of
its module, not of its class. Not caught: a chdir at import time, and a session-scoped fixture that
moves (its directory becomes every guard's starting point).
"""
import os

import pytest

MESSAGE = "left the working directory changed ({after}); use monkeypatch.chdir"


def _cwd():
    try:
        return os.getcwd()
    except FileNotFoundError:
        return "<deleted>"


def _check(before, who):
    after = _cwd()
    if after != before:
        os.chdir(before)
        pytest.fail(f"{who} " + MESSAGE.format(after=after), pytrace=False)


def _start(request):
    """The directory to keep. One that an earlier, unguarded offender deleted is replaced by the
    root, so the victim runs in place instead of erroring."""
    before = _cwd()
    if before == "<deleted>":
        before = str(request.config.rootpath)
        os.chdir(before)
    return before


@pytest.fixture(autouse=True)
def _working_directory_is_left_unchanged(request):
    before = _start(request)
    yield  # autouse: set up first, so it checks after the test's own fixtures are undone
    _check(before, "this test")


@pytest.fixture(scope="module", autouse=True)
def _module_leaves_working_directory_unchanged(request):
    before = _start(request)
    yield  # set up before, and torn down after, the module's own wider-scope fixtures
    _check(before, "this module")
