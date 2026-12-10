"""T393: board setup never prints or stores a typed API key; every team is read.

Each test names the Acceptance Criterion of `tasks/TASK_GUIDE_T393.md` it covers. No network.
"""
import json

import pytest

from test_board_init import KEY, SetupBoard, run_init, sync
from test_board_sync_pull import FakeResponse, linear

NAME_ANSWERS = [KEY, f"  {KEY}  ", f"Hung {KEY}", "lin_api_someOtherKey123", "LIN_API_UPPER"]


def written(root):
    return (root / ".claude" / "board.json").exists()


# AC1 ---------------------------------------------------------------------------------------
@pytest.mark.parametrize("env", [{}, {"LINEAR_API_KEY": KEY}], ids=["no-key", "key-set"])
@pytest.mark.parametrize("typed", [KEY, "lin_api_other_9", "two words", "E.G+", ""])
def test_ac1_a_bad_team_key_is_never_printed(tmp_path, env, typed):
    code, out, err, _ = run_init(tmp_path, ["2", typed, "Hung", "n"], env=env)
    assert code == 2 and not written(tmp_path)
    assert not typed or typed not in out + err
    assert "letters and digits" in err


def test_ac1_a_bad_key_from_linear_is_not_printed_either(tmp_path):
    code, out, err, _ = run_init(tmp_path, ["1", "1", "1", "3", "n"],
                                 board=SetupBoard(team_key="E.G+"), env={"LINEAR_API_KEY": KEY})
    assert code == 2 and not written(tmp_path) and "E.G+  " not in err and "'E.G+'" not in err


# AC2 ---------------------------------------------------------------------------------------
@pytest.mark.parametrize("env", [{}, {"LINEAR_API_KEY": KEY}], ids=["no-key", "key-set"])
@pytest.mark.parametrize("name", NAME_ANSWERS)
def test_ac2_a_key_typed_as_the_name_is_refused(tmp_path, env, name):
    code, out, err, _ = run_init(tmp_path, ["2", "ENG", name, "n"], env=env)
    assert code == 1 and not written(tmp_path)
    assert "api key" in err.lower()
    assert "lin_api_" not in (out + err).lower() and "SECRET" not in out + err


def test_ac2_the_set_key_is_refused_whatever_its_shape(tmp_path):
    key = "oddshapedsecret123"
    code, out, err, _ = run_init(tmp_path, ["2", "ENG", key, "n"], env={"LINEAR_API_KEY": key})
    assert code == 1 and not written(tmp_path) and key not in out + err


def test_ac2_an_ordinary_name_still_works(tmp_path):
    code, out, err, _ = run_init(tmp_path, ["2", "ENG", "Linh Apinya", "n"], env={})
    assert code == 0, err
    assert written(tmp_path)


# AC3 ---------------------------------------------------------------------------------------
class Teams(SetupBoard):
    def __init__(self, team=""):
        super().__init__()
        self.team = team


@pytest.mark.parametrize("spaced", [" eng ", "ENG\n", "\tEng"])
def test_ac3_a_spaced_team_key_finds_its_team(spaced):
    board = Teams()
    sync.resolve_team(board, {"board": "linear", "team_key": spaced})
    assert board.team == "t-1"


# AC4 ---------------------------------------------------------------------------------------
def teams_page(nodes, cursor=None):
    return {"data": {"teams": {"nodes": nodes,
                               "pageInfo": {"hasNextPage": cursor is not None,
                                            "endCursor": cursor}}}}


def serve(monkeypatch, pages, headers=None):
    sent = []

    def fake_urlopen(request, timeout=None):
        sent.append(json.loads(request.data))
        return FakeResponse(pages[len(sent) - 1], headers or {})

    monkeypatch.setattr(linear.urllib.request, "urlopen", fake_urlopen)
    return sent


def test_ac4_a_team_on_the_second_page_resolves(monkeypatch):
    sent = serve(monkeypatch, [teams_page([{"id": "t-1", "key": "AAA", "name": "a"}], "c1"),
                               teams_page([{"id": "t-101", "key": "ENG", "name": "e"}])])
    board = linear.LinearBoard(KEY, "")
    sync.resolve_team(board, {"board": "linear", "team_key": "ENG"})
    assert board.team == "t-101"
    assert [s["variables"].get("after") for s in sent] == [None, "c1"]
    assert all("$after" in s["query"] and "pageInfo" in s["query"] for s in sent)


@pytest.mark.parametrize("cursor", ["", None], ids=["empty", "null"])
def test_ac4_a_next_page_with_no_cursor_stops_with_an_error(monkeypatch, cursor):
    first = {"data": {"teams": {"nodes": [], "pageInfo": {"hasNextPage": True,
                                                          "endCursor": cursor}}}}
    sent = serve(monkeypatch, [first, first])
    with pytest.raises(sync.BoardError):
        linear.LinearBoard(KEY, "").list_teams()
    assert len(sent) == 1


def test_ac4_a_repeated_cursor_stops(monkeypatch):
    page = teams_page([], "c1")
    sent = serve(monkeypatch, [page, page, page])
    with pytest.raises(sync.BoardError):
        linear.LinearBoard(KEY, "").list_teams()
    assert len(sent) == 2


def test_ac4_an_exhausted_rate_limit_stops(monkeypatch):
    sent = serve(monkeypatch, [teams_page([], "c1"), teams_page([])],
                 {"X-RateLimit-Requests-Remaining": "0"})
    with pytest.raises(sync.BoardError, match="rate limit"):
        linear.LinearBoard(KEY, "").list_teams()
    assert len(sent) == 1
