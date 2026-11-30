"""T395: board setup refuses a key in the stored form, and an OAuth token. No network."""
import json

import pytest

from test_board_init import run_init, sync

STORED_FORMS = ["lin_ api_FAKEKEY123abc", "lin_api​_FAKEKEY123abc", "lin _api_FAKEKEY123abc"]


def written(root):
    return (root / ".claude" / "board.json").exists()


@pytest.mark.parametrize("name", STORED_FORMS)
def test_ac1_a_key_rebuilt_by_stripping_is_refused(tmp_path, name):
    code, out, err, _ = run_init(tmp_path, ["2", "ENG", name, "n"], env={})
    assert code == 1 and not written(tmp_path)
    assert "FAKEKEY" not in out + err and "api key" in err.lower()


def test_ac1_the_set_key_with_a_stray_space_is_refused(tmp_path):
    code, out, err, _ = run_init(tmp_path, ["2", "ENG", "odd shapedsecret123", "n"],
                                 env={"LINEAR_API_KEY": "oddshapedsecret123"})
    assert code == 1 and not written(tmp_path) and "shapedsecret" not in out + err


@pytest.mark.parametrize("name", ["lin_oauth_FAKEtoken123", "Hung LIN_OAUTH_x", "lin_ oauth_FAKE"])
def test_ac2_an_oauth_token_is_refused(tmp_path, name):
    code, out, err, _ = run_init(tmp_path, ["2", "ENG", name, "n"], env={})
    assert code == 1 and not written(tmp_path)
    assert "fake" not in (out + err).lower()


@pytest.mark.parametrize("key", ["a", "Sara", "   "])
def test_ac3_a_very_short_set_key_refuses_no_ordinary_name(tmp_path, key):
    code, out, err, _ = run_init(tmp_path, ["2", "ENG", "Sara Linh", "n"],
                                 env={"LINEAR_API_KEY": key})
    assert code == 0, err
    assert json.loads((tmp_path / ".claude" / "board.json").read_text())["me"] == "SaraLinh"


# Option B (owner, 2026-11-30): match a set key at 16+ characters, refuse a 32+ run in both answers.
BODY = "Q7xK2mP9vL4nR8sT1wY6zA3bC5dE0fGhJ"  # 33 letters and digits, with digits


@pytest.mark.parametrize("team, name", [(BODY, "Sara Linh"), ("ENG", BODY), ("ENG", "Sara " + BODY)])
def test_ac4_a_key_body_pasted_without_its_start_is_refused(tmp_path, team, name):
    code, out, err, _ = run_init(tmp_path, ["2", team, name, "n"], env={})
    assert code == 1 and not written(tmp_path)
    assert BODY not in out + err


def test_ac3_the_set_key_without_its_start_is_refused(tmp_path):
    key = "lin_api_" + "abcdEFGH1234wxyz"  # the part after the start is exactly 16
    code, out, err, _ = run_init(tmp_path, ["2", "ENG", "abcd EFGH1234 wxyz", "n"],
                                 env={"LINEAR_API_KEY": key})
    assert code == 1 and not written(tmp_path) and "EFGH1234" not in out + err


def test_ac3_a_15_character_key_is_not_matched(tmp_path):
    code, out, err, _ = run_init(tmp_path, ["2", "ENG", "Sara Linh", "n"],
                                 env={"LINEAR_API_KEY": "SaraLinh1234567"})
    assert code == 0, err


@pytest.mark.parametrize("name", ["lin_OAUTH_abc", "LIN_OAUTH_abc"])
def test_ac2_an_oauth_team_key_is_refused(tmp_path, name):
    code, out, err, _ = run_init(tmp_path, ["2", name, "Sara Linh", "n"], env={})
    assert code == 2 and not written(tmp_path)  # the `_` already fails the team-key rule (T393)
    assert name not in out + err


@pytest.mark.parametrize("name, me", [("Sara Linh", "SaraLinh"), ("a" * 40, "a" * 40)])
def test_ac6_ordinary_answers_still_work(tmp_path, name, me):
    code, out, err, _ = run_init(tmp_path, ["2", "ENG", name, "n"], env={})
    assert code == 0, err
    saved = json.loads((tmp_path / ".claude" / "board.json").read_text())
    assert saved["me"] == me and saved["team_key"] == "ENG"


def test_p3_1_a_long_paste_does_not_hang_the_check():
    # Review P3-1: the 32+ run check was quadratic on a long answer with no digit (100k chars: 69 s).
    import time
    started = time.monotonic()
    assert sync._holds_secret("a" * 200_000, "") is False
    assert sync._holds_secret("a" * 200_000 + "1", "") is True
    assert time.monotonic() - started < 2
