"""T383: a board set up with the MCP connection can sync.

Each test names the Acceptance Criterion of `tasks/TASK_GUIDE_T383.md` it covers. No network: the
Linear adapter is replaced.
"""
import pytest

from test_board_init import KEY, SetupBoard, config, run_init, sync


class Linear(SetupBoard):
    """`LinearBoard` with the team list of `SetupBoard`; records what it was built with."""
    built = []
    teams = None

    def __init__(self, key, team, project=None):
        super().__init__()
        self.key, self.team, self.project = key, team, project
        Linear.built.append(self)

    def list_teams(self):
        if Linear.teams is not None:
            return Linear.teams
        return super().list_teams()


@pytest.fixture(autouse=True)
def linear(monkeypatch):
    Linear.built, Linear.teams = [], None
    monkeypatch.setattr(sync, "LinearBoard", Linear)
    monkeypatch.setenv("LINEAR_API_KEY", KEY)


def mcp_config(tmp_path, team_key="eng"):
    code, out, err, board = run_init(tmp_path, ["2", team_key, "Hung", "n"], env={})
    assert code == 0, err
    assert board.calls == []
    return config(tmp_path)


def test_ac1_mcp_init_stores_the_team_key_and_fetches_nothing(tmp_path):
    cfg = mcp_config(tmp_path, " eng ")
    assert cfg["team_key"] == "eng" and "team" not in cfg
    assert Linear.built == []


@pytest.mark.parametrize("typed", ["ENG", "eng"])
def test_ac2_the_written_config_resolves_to_the_team_id(tmp_path, typed):
    board, secret = sync.make_board(mcp_config(tmp_path, typed), str(tmp_path))
    assert (board.team, board.key, secret) == ("t-1", KEY, KEY)


def test_ac2_project_is_kept(tmp_path):
    cfg = dict(mcp_config(tmp_path), project="p-9")
    assert sync.make_board(cfg, str(tmp_path))[0].project == "p-9"


def test_ac2_entries_without_id_or_key_are_skipped(tmp_path):
    cfg = mcp_config(tmp_path)
    Linear.teams = [{"key": "ENG"}, {"id": "x"}, {"id": "t-7", "key": "ENG"}]
    assert sync.make_board(cfg, str(tmp_path))[0].team == "t-7"


def test_ac3_unknown_key_names_it_and_the_file(tmp_path):
    cfg = mcp_config(tmp_path, "NOPE")
    with pytest.raises(sync.ConfigError) as caught:
        sync.make_board(cfg, str(tmp_path))
    message = str(caught.value)
    assert "NOPE" in message and ".claude/board.json" in message and "\n" not in message
    assert KEY not in message


@pytest.mark.parametrize("bad", [None, "", 7, ["ENG"]])
def test_ac4_no_usable_team_or_team_key_says_run_init_again(tmp_path, bad):
    cfg = {"board": "linear", "connection": "mcp", "team_key": bad}
    with pytest.raises(sync.ConfigError) as caught:
        sync.make_board(cfg, str(tmp_path))
    message = str(caught.value)
    assert "`team` is missing" in message and "board_sync.py init" in message
    assert Linear.built == []


def test_ac5_a_config_with_team_makes_no_lookup(tmp_path):
    cfg = {"board": "linear", "team": "t-5", "team_key": "ENG"}
    board, _ = sync.make_board(cfg, str(tmp_path))
    assert board.team == "t-5" and board.calls == [] and len(Linear.built) == 1


def test_ac6_a_failed_lookup_never_prints_the_key(tmp_path, monkeypatch, capsys):
    mcp_config(tmp_path)

    def broken(self):
        raise RuntimeError(f"boom {self.key}")
    monkeypatch.setattr(Linear, "list_teams", broken)
    assert sync.main(["pull"], root=str(tmp_path)) == 1
    out = capsys.readouterr()
    assert "unexpected RuntimeError" in out.err and KEY not in out.out + out.err
