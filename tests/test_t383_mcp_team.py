"""T383: a board set up with the MCP connection can sync.

Each test names the Acceptance Criterion of `tasks/TASK_GUIDE_T383.md` it covers. No network: the
Linear adapter is replaced.
"""
import json
import urllib.error

import pytest

from test_board_init import KEY, SetupBoard, config, run_init, sync

REAL = sync.LinearBoard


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


def resolved(cfg, root):
    board, secret = sync.make_board(cfg, str(root))
    sync.resolve_team(board, cfg)
    return board, secret


def offline(monkeypatch):
    """The real adapter, with every request failing as a network error."""
    monkeypatch.setattr(sync, "LinearBoard", REAL)
    tried = []

    def refuse(*args, **kwargs):
        tried.append(args)
        raise urllib.error.URLError("down")
    monkeypatch.setattr("urllib.request.urlopen", refuse)
    return tried


def test_ac1_mcp_init_stores_the_team_key_and_fetches_nothing(tmp_path):
    cfg = mcp_config(tmp_path, " eng ")
    assert cfg["team_key"] == "eng" and "team" not in cfg
    assert Linear.built == []


@pytest.mark.parametrize("typed", ["ENG", "eng"])
def test_ac2_the_written_config_resolves_to_the_team_id(tmp_path, typed):
    board, secret = resolved(mcp_config(tmp_path, typed), tmp_path)
    assert (board.team, board.key, secret) == ("t-1", KEY, KEY)


def test_ac2_project_is_kept(tmp_path):
    cfg = dict(mcp_config(tmp_path), project="p-9")
    assert resolved(cfg, tmp_path)[0].project == "p-9"


def test_ac2_entries_without_id_or_key_are_skipped(tmp_path):
    cfg = mcp_config(tmp_path)
    Linear.teams = [{"key": "ENG"}, {"id": "x"}, {"id": "t-7", "key": "ENG"}]
    assert resolved(cfg, tmp_path)[0].team == "t-7"


def test_ac3_unknown_key_names_it_and_the_file(tmp_path):
    cfg = mcp_config(tmp_path, "NOPE")
    with pytest.raises(sync.ConfigError) as caught:
        resolved(cfg, tmp_path)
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
    board, _ = resolved(cfg, tmp_path)
    assert board.team == "t-5" and board.calls == [] and len(Linear.built) == 1


def test_ac6_a_failed_lookup_never_prints_the_key(tmp_path, monkeypatch, capsys):
    mcp_config(tmp_path)

    def broken(self):
        raise RuntimeError(f"boom {self.key}")
    monkeypatch.setattr(Linear, "list_teams", broken)
    assert sync.main(["pull"], root=str(tmp_path)) == 1
    out = capsys.readouterr()
    assert "unexpected RuntimeError" in out.err and KEY not in out.out + out.err


TEAM_COMMANDS = ("pull", "create", "triage")  # written out, so a dropped command fails (T393)


def test_the_team_commands_are_these():
    assert sorted(sync.TEAM_COMMANDS) == sorted(TEAM_COMMANDS)


@pytest.mark.parametrize("command", TEAM_COMMANDS)
def test_ac2_a_command_that_sends_the_team_resolves_it_first(tmp_path, monkeypatch, command):
    mcp_config(tmp_path)
    seen = []
    monkeypatch.setattr(sync, "create" if command == "create" else command,
                        lambda board, *rest: seen.append(board.team) or 0)
    argv = [command] + (["--guide", "g.md"] if command == "create" else [])
    assert sync.main(argv, root=str(tmp_path)) == 0
    assert seen == ["t-1"]


@pytest.mark.parametrize("argv", [["push", "status", "ENG-1", "ready-for-review"],
                                  ["push", "comment", "ENG-1", "green", "tests pass"],
                                  ["decide", "ENG-1", "keep it"]])
def test_an_offline_write_is_still_queued(tmp_path, monkeypatch, argv):
    mcp_config(tmp_path)
    offline(monkeypatch)
    assert sync.main(argv, root=str(tmp_path)) == 0
    assert sync.outbox.count(str(tmp_path)) == 1


def test_a_lookup_that_cannot_reach_linear_reads_as_the_usual_board_error(tmp_path, monkeypatch, capsys):
    mcp_config(tmp_path)
    tried = offline(monkeypatch)
    assert sync.main(["pull"], root=str(tmp_path)) == 1
    err = capsys.readouterr().err
    assert "cannot reach Linear (network error)" in err and "left unchanged" in err
    assert len(tried) == 1 and KEY not in err


def test_ac6_a_team_key_that_holds_the_api_key_is_redacted(tmp_path, capsys):
    cfg = dict(mcp_config(tmp_path), team_key=KEY)
    (tmp_path / ".claude" / "board.json").write_text(json.dumps(cfg))
    assert sync.main(["pull"], root=str(tmp_path)) == 2
    out = capsys.readouterr()
    assert "[redacted]" in out.err and KEY not in out.out + out.err
