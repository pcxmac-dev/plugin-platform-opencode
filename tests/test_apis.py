"""What the plugin attaches to (plugin API 2.2): its two cards are sound; each call belongs to one of its card's parts;
every page they link is on its maker's own host; the calls they say the plugin makes are exactly the addresses an
install asked and the command a start ran, read from the stand-ins as the plugin sent them; nothing costs. With
LIMINAL_VENDOR_PAGES=1 alone, every address on them is asked (the only test here that reaches the network)."""
from __future__ import annotations

import os
import urllib.parse

import pytest

import plugin_platform_opencode as plugin
from conftest import archives, chosen, made, pin
from liminal_libs.machines.terminal import Output
from liminal_libs.sources import apis as A
from plugin_platform_opencode import apis as cards
from plugin_platform_opencode import constants


def test_its_cards_are_sound():
    assert A.problems(cards.APIS) == [] and plugin.MACHINE.apis is cards.APIS
    assert [a.name for a in cards.APIS] == ["OpenCode", "Downloads"]
    for api in cards.APIS:
        assert api.verified == cards.VERIFIED == "2026-11-18" and api.docs.startswith("https://")
        assert all(c.area in {x.name for x in api.areas} for c in api.calls), api.name
        assert api.used and api.covered
    opencode = cards.OPENCODE_API
    assert len(opencode.areas) > len(opencode.covered) and len(opencode.calls) > len(opencode.used)  # more than used
    assert not any(c.costs for a in cards.APIS for c in a.calls)
    assert {c.name for c in opencode.calls if c.writes} == {"opencode upgrade", "opencode uninstall"}


def test_every_page_they_link_is_its_makers_own():
    for api in cards.APIS:
        for url in A.urls((api,)):
            assert urllib.parse.urlsplit(url).hostname in constants.MAKERS, url
    links = {x.url for x in cards.OPENCODE_API.links}
    for page in ("config/", "providers/", "models/", "permissions/", "policies/", "cli/commands/", "cli/web/",
                 "build/client/", "network/", "troubleshooting/"):  # the research's twelve, and more
        assert "https:" + "//opencode.ai/docs/" + page in links, page
    assert "https:" + "//opencode.ai/docs/api" in links
    for url in ("https:" + "//github.com/anomalyco/opencode/releases/tag/v2.3.0",
                "https:" + "//github.com/anomalyco/opencode/blob/v2.3.0/LICENSE",
                "https:" + "//github.com/anomalyco/opencode/blob/v2.3.0/SECURITY.md"):
        assert url in links, url
    ripgrep = "https:" + "//github.com/BurntSushi/ripgrep/releases/tag/15.1.0"
    assert ripgrep in {x.url for x in cards.DOWNLOADS_API.links}


def test_the_calls_it_says_it_makes_are_the_ones_it_makes(tmp_path, monkeypatch):
    p = made(tmp_path, "windows")
    program, ripgrep = archives("windows")
    p.out.opener = web = pin(monkeypatch, "windows", "windows-x64", program=program, ripgrep=ripgrep)
    assert p.install(True, log=Output())["ok"] is True
    project = tmp_path / "project"
    project.mkdir()
    chosen(p)
    assert p.open(str(project))["ok"] is True
    asked = [urllib.parse.urlsplit(url) for url in web.asked]
    assert [(u.hostname, u.path.rsplit("/", 1)[0]) for u in asked] == [
        ("opencode.ai", "/files/bin/2.3.0"), ("github.com", "/BurntSushi/ripgrep/releases/download/15.1.0")]
    downloads = {c.name for c in cards.DOWNLOADS_API.used}
    assert downloads == {"GET opencode-<target>.zip | .tar.gz", "GET ripgrep-15.1.0-<platform>.zip | .tar.gz"}
    assert asked[0].path.endswith("/opencode-windows-x64.zip") and asked[1].path.endswith(
        "/ripgrep-15.1.0-x86_64-pc-windows-msvc.zip")
    [start] = p.out.popen.made
    command = start["argv"][start["argv"].index("--") + 1:]
    assert [os.path.basename(command[0]), *command[1:]] == ["opencode.exe", "--standalone"]
    assert {c.name for c in cards.OPENCODE_API.used} == {"opencode --standalone"}
    assert not any(c.name.split()[1:2] == ["--standalone"] for c in cards.OPENCODE_API.calls if not c.used)


def test_its_hosts_are_the_ones_install_may_be_sent_to():
    """What Install says it downloads from (the Package's hosts) is what the two pins may come from: opencode.ai for
    OpenCode, github.com and where it sends a release's file on to for ripgrep."""
    hosts = {urllib.parse.urlsplit(constants.FILES).hostname, urllib.parse.urlsplit(constants.RIPGREP_FILES).hostname,
             *constants.RIPGREP_HOSTS}
    assert hosts == set(constants.HOSTS)
    assert all(url.startswith("https:" + "//") for url in (constants.FILES, constants.RIPGREP_FILES))


@pytest.mark.skipif(os.environ.get("LIMINAL_VENDOR_PAGES") != "1",
                    reason="reaches the makers' pages: LIMINAL_VENDOR_PAGES=1")
def test_every_address_on_its_cards_answers(monkeypatch):
    monkeypatch.undo()  # this test alone reaches the network (conftest refuses it to every other)
    assert A.dead_links(cards.APIS) == []
