"""The command line (`python -m plugin_platform_opencode`): its Main as JSON; Command… without the platform said in
words; Install and Uninstall only with --force, saying without it what the page would ask again and doing nothing;
anything else its usage. The module's plugin is a stand-in's for each test: nothing is installed, downloaded or
started."""
from __future__ import annotations

import json

import pytest

import plugin_platform_opencode as plugin
from conftest import installed, made
from plugin_platform_opencode import __main__ as cli


@pytest.fixture
def alone(tmp_path, monkeypatch):
    """The module's plugin, on stand-ins and not attached to the platform (as on a command line)."""
    p = made(tmp_path, "windows", app=False)
    monkeypatch.setattr(cli, "MACHINE", p)
    return p


def test_status_prints_its_main_as_json(alone, capsys):
    assert cli.main(["status"]) == 0
    status = json.loads(capsys.readouterr().out)
    assert status["valid"] is True and status["summary"] == "not installed"


def test_command_without_the_platform_is_said_in_words(alone, capsys, tmp_path):
    installed(alone)
    assert cli.main(["command", str(tmp_path)]) == 1
    assert "choose a model server first: Use…" in capsys.readouterr().err


def test_install_and_uninstall_ask_for_force_and_do_nothing_without_it(alone, capsys):
    assert cli.main(["install"]) == 1
    err = capsys.readouterr().err
    assert "is not accepted yet" in err and "(--force accepts it: accept_licence)" in err
    assert not (alone.home / "app").exists() and not (alone.home / "downloads").exists()
    installed(alone)
    assert cli.main(["uninstall"]) == 1
    assert "(--force accepts it: accept_removal)" in capsys.readouterr().err
    assert (alone.home / "app" / "2.3.0" / "opencode.exe").is_file()
    assert cli.main(["uninstall", "--force"]) == 0
    assert "OpenCode 2.3.0 removed from" in capsys.readouterr().out and not (alone.home / "app").exists()


def test_anything_else_is_its_usage(alone, capsys):
    assert cli.main(["serve"]) == 2 and cli.main(["status", "extra"]) == 2
    assert capsys.readouterr().err.count(cli.USAGE) == 2
    assert plugin.MACHINE is not alone  # (the module's own plugin, untouched)
