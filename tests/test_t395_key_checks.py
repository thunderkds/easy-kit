"""T395: board setup refuses a key in the stored form, and an OAuth token. No network."""
import json

import pytest

from test_board_init import run_init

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
