"""Install, update and uninstall (A-harness 4.0, 4.1; A-revisions 3; fix-figures.json, finding 2 and its skeptic):
this system's build by its maker's rule (system, processor, AVX2, musl), each pinned file's address, size, sha256 and
hosts, both downloaded, checked and unpacked as their makers lay them out (OpenCode's program at its archive's root,
ripgrep in a folder of its own), CURRENT written only once both are whole, a wrong sum and a cancel each leaving
nothing half-built and the install in use as it was, an older folder that cannot be removed said and left, the
uninstall refused while a window runs and leaving what it keeps, and an OpenCode of yours reported and never run.

Real archives are made here in memory and unpacked by the library for real (zip and tar.gz: Python's own); the web,
the window's process and the login are stand-ins. Nothing is downloaded, installed or started."""
from __future__ import annotations

import hashlib
import json

import pytest

import plugin_platform_opencode as plugin
from conftest import archives, chosen, installed, made, never, pin
from liminal_libs.machines import download
from liminal_libs.machines.ai import CANCELLED, CANCELLED_AFRESH
from liminal_libs.machines.terminal import Output
from plugin_platform_opencode import constants


# -- this system's build -----------------------------------------------------------------------------------------------
@pytest.mark.parametrize("system, machine, avx2, musl, target", [
    ("windows", "AMD64", True, False, "windows-x64"),
    ("windows", "AMD64", False, False, "windows-x64-baseline"),
    ("windows", "AMD64", None, False, "windows-x64-baseline"),  # not known: the build that runs on either
    ("windows", "ARM64", None, False, "windows-arm64"),
    ("linux", "x86_64", True, False, "linux-x64"),
    ("linux", "x86_64", False, False, "linux-x64-baseline"),
    ("linux", "x86_64", True, True, "linux-x64-musl"),
    ("linux", "x86_64", False, True, "linux-x64-baseline-musl"),
    ("linux", "aarch64", None, False, "linux-arm64"),
    ("linux", "arm64", None, True, "linux-arm64-musl"),
])
def test_the_build_is_the_one_its_maker_names_for_this_system(tmp_path, system, machine, avx2, musl, target):
    p = made(tmp_path, system, machine=machine, avx2=avx2, musl=musl)
    assert p.target() == target and p.runs_here() == ""
    asset, size, sha = constants.TARGETS[target]
    rg_asset, rg_size, rg_sha = constants.RIPGREP_BUILDS[(system, target.split("-")[1])]
    program, ripgrep = p.sources()
    assert (program.url, program.name, program.size, program.sha256, program.hosts) == (
        "https:" + "//opencode.ai/files/bin/2.3.0/" + asset, asset, size, sha, ())
    assert (ripgrep.url, ripgrep.name, ripgrep.size, ripgrep.sha256, ripgrep.hosts) == (
        "https:" + "//github.com/BurntSushi/ripgrep/releases/download/15.1.0/" + rg_asset, rg_asset, rg_size, rg_sha,
        ("release-assets.githubusercontent.com",))
    pkg = p.package()
    assert (pkg.title, pkg.version, pkg.pin, pkg.size) == ("OpenCode", "2.3.0", "2.3.0", size + rg_size)
    assert pkg.hosts == ("opencode.ai", "github.com", "release-assets.githubusercontent.com")
    assert pkg.licence == ("OpenCode: MIT (Anomaly Innovations, Inc.). ripgrep 15.1.0: Unlicense or MIT (Andrew "
                           "Gallant).")
    assert pkg.checked == "Both archives are checked against the sha256 pinned in this plugin."
    assert asset in pkg.parts and rg_asset in pkg.parts


def test_the_build_is_worked_out_once_and_a_processor_without_one_is_said(tmp_path):
    asked = []
    p = made(tmp_path, "linux", machine="x86_64", avx2=True)
    p._avx2 = lambda: asked.append(1) or True
    for _ in range(3):
        p.target()
    assert asked == [1]  # (the base's status asks it at every draw: /proc/cpuinfo read once)
    other = made(tmp_path, "linux", machine="riscv64")
    assert other.target() == "" and other.package() is None
    assert other.runs_here() == "OpenCode 2.3.0 has no build for riscv64 on Linux: it is not installed here"
    status = other.status()
    assert status["valid"] is True and status["installed"] == ("not installed: OpenCode 2.3.0 has no build for "
                                                               "riscv64 on Linux: it is not installed here")
    assert not any(f["id"] == "ai-install" for f in status["forms"])
    assert "no build for riscv64" in str(pytest.raises(ValueError, other.install, True).value)


def test_the_avx2_and_musl_reads_ask_nothing_of_a_process(tmp_path, monkeypatch):
    cpuinfo = tmp_path / "cpuinfo"
    cpuinfo.write_text("processor\t: 0\nflags\t\t: fpu sse4_2 avx avx2 bmi2\n\nprocessor\t: 1\n", encoding="utf-8")
    assert plugin._avx2_linux(str(cpuinfo)) is True
    cpuinfo.write_text("processor\t: 0\nflags\t\t: fpu sse4_2 avx\n", encoding="utf-8")
    assert plugin._avx2_linux(str(cpuinfo)) is False
    assert plugin._avx2_linux(str(tmp_path / "none")) is None
    monkeypatch.setattr(plugin, "ALPINE", str(tmp_path / "alpine-release"))
    monkeypatch.setattr(plugin.py_platform, "libc_ver", lambda: ("glibc", "2.39"))
    assert plugin._musl() is False
    monkeypatch.setattr(plugin.py_platform, "libc_ver", lambda: ("", ""))
    assert plugin._musl() is True  # Python names no glibc: the maker's rule takes it for musl
    (tmp_path / "alpine-release").write_text("3.22.0\n", encoding="utf-8")
    monkeypatch.setattr(plugin.py_platform, "libc_ver", lambda: ("glibc", "2.39"))
    assert plugin._musl() is True


# -- the install -------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("system", ["windows", "linux"])
def test_install_downloads_checks_and_unpacks_both_and_puts_them_in_use(tmp_path, monkeypatch, system):
    p = made(tmp_path, system, machine="AMD64" if system == "windows" else "x86_64")
    program, ripgrep = archives(system)
    p.out.opener = web = pin(monkeypatch, system, p.target(), program=program, ripgrep=ripgrep)
    out = Output()
    answer = p.install(True, log=out)
    folder = p.home / "app" / "2.3.0"
    exe, rg = constants.PROGRAM[system], constants.RG[system]
    assert answer["ok"] is True and answer["said"] == f"OpenCode 2.3.0 installed in {folder / exe}"
    assert (folder / exe).read_bytes() == program_bytes(program, system, exe)
    assert (folder / "rg" / rg).is_file() and (folder / "rg" / "COPYING").is_file()  # ripgrep's folder left out
    assert (p.home / "app" / "CURRENT").read_text(encoding="utf-8") == "2.3.0\n"
    assert web.asked == [constants.FILES + constants.TARGETS[p.target()][0],
                         constants.RIPGREP_FILES + constants.RIPGREP_BUILDS[(system, "x64")][0]]
    assert not (p.home / "downloads").exists()  # the archives removed after a good install
    assert p.installed().path == str(folder / exe) and p.installed().version == "2.3.0"
    assert answer["lines"][:2] == [f"OpenCode 2.3.0: {folder / exe}", f"ripgrep 15.1.0: {folder / 'rg' / rg}"]
    assert "nothing was started" in answer["lines"]
    text = out.read()[0]
    assert "is the file pinned: its sha256 is" in text  # each checked against its pinned sum, said in the panel
    status = p.status()
    assert status["summary"] == "OpenCode 2.3.0" and not any(f["id"] == "ai-install" for f in status["forms"])
    assert "installed by this plugin" in status["installed"]
    assert str(pytest.raises(ValueError, p.install, True).value) == "OpenCode 2.3.0 is installed already"


def program_bytes(archive: bytes, system: str, name: str) -> bytes:
    import io
    import tarfile
    import zipfile

    if system == "windows":
        with zipfile.ZipFile(io.BytesIO(archive)) as z:
            return z.read(name)
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:gz") as t:
        return t.extractfile(name).read()


def test_install_asks_its_licences_first_and_refuses_in_words_before_anything(tmp_path, monkeypatch):
    p = made(tmp_path)
    program, ripgrep = archives("windows")
    p.out.opener = web = pin(monkeypatch, "windows", "windows-x64", program=program, ripgrep=ripgrep)
    e = pytest.raises(ValueError, p.install).value
    assert e.accept == "accept_licence" and web.asked == [] and not (p.home / "app").exists()
    form = next(f for f in p.status()["forms"] if f["id"] == "ai-install")
    assert form["job"] is True and form["fields"][0]["name"] == "accept_licence"
    assert form["confirm"]["words"].startswith(
        "OpenCode 2.3.0's standalone program (opencode-windows-x64.zip), with the ripgrep 15.1.0 its searches run "
        "(ripgrep-15.1.0-x86_64-pc-windows-msvc.zip), is downloaded from opencode.ai, github.com and "
        "release-assets.githubusercontent.com (about ")
    assert "Both archives are checked against the sha256 pinned in this plugin." in form["confirm"]["words"]
    assert form["fields"][0]["words"].startswith("OpenCode: MIT (Anomaly Innovations, Inc.). ripgrep 15.1.0: ")


def test_a_wrong_sum_removes_the_part_and_installs_nothing(tmp_path, monkeypatch):
    p = make_in_use(tmp_path, monkeypatch, "2.2.7")
    program, ripgrep = archives("windows")
    p.out.opener = pin(monkeypatch, "windows", "windows-x64", program=program, ripgrep=ripgrep)
    name, size, _ = constants.TARGETS["windows-x64"]
    monkeypatch.setitem(constants.TARGETS, "windows-x64", (name, size, "0" * 64))  # what came is not the file pinned
    answer = p.install(True, log=Output())
    assert answer["ok"] is False and "is not the file pinned" in answer["said"]
    assert answer["said"].startswith("OpenCode 2.3.0 was not installed: ")
    assert not (p.home / "downloads" / (name + ".part")).exists() and not (p.home / "app" / "2.3.0").exists()
    assert (p.home / "app" / "CURRENT").read_text(encoding="utf-8") == "2.2.7\n"  # the one in use as it was
    assert p.installed().version == "2.2.7"


def make_in_use(tmp_path, monkeypatch, older: str):
    """The plugin with an older pin of its own in use (installed by an earlier release of the plugin)."""
    p = made(tmp_path)
    installed(p, older)
    return p


def test_a_cancel_keeps_the_part_and_answers_the_bases_cancelled_words(tmp_path, monkeypatch):
    p = made(tmp_path)
    program, ripgrep = archives("windows")
    p.out.opener = web = pin(monkeypatch, "windows", "windows-x64", program=program * 64, ripgrep=ripgrep)
    web.piece = 1024
    out = Output()
    web.cancel_at = constants.FILES + constants.TARGETS["windows-x64"][0]  # Cancel, clicked as OpenCode comes
    web.then = out.cancel
    answer = p.install(True, log=out)
    left = sorted(x.name for x in (p.home / "downloads").iterdir())
    gone = f"the half-built {p.home / 'app' / '2.3.0'} was removed"
    assert answer == {"said": CANCELLED, "ok": False, "lines": [gone]}
    assert left == ["opencode-windows-x64.zip.part"] and not (p.home / "app" / "2.3.0").exists()
    assert not (p.home / "app" / "CURRENT").exists() and p.installed() is None
    assert CANCELLED != CANCELLED_AFRESH
    assert any(f["id"] == "ai-forget-download" for f in p.status()["forms"])  # what was kept can be forgotten


def test_a_failure_after_the_first_archive_leaves_no_half_built_folder_and_the_one_in_use(tmp_path, monkeypatch):
    p = make_in_use(tmp_path, monkeypatch, "2.2.7")
    program, ripgrep = archives("windows")
    web = pin(monkeypatch, "windows", "windows-x64", program=program, ripgrep=ripgrep)
    del web.files[constants.RIPGREP_FILES + constants.RIPGREP_BUILDS[("windows", "x64")][0]]  # 404 for ripgrep
    p.out.opener = web
    answer = p.install(True, log=Output())
    assert answer["ok"] is False and "HTTP 404" in answer["said"]
    assert not (p.home / "app" / "2.3.0").exists() and (p.home / "app" / "2.2.7" / "opencode.exe").is_file()
    assert (p.home / "app" / "CURRENT").read_text(encoding="utf-8") == "2.2.7\n"
    kept = sorted(x.name for x in (p.home / "downloads").iterdir())
    assert kept == ["opencode-windows-x64.zip"]  # whole and checked: the next try uses it as it is
    p.out.opener = pin(monkeypatch, "windows", "windows-x64", program=program, ripgrep=ripgrep)
    again = p.install(True, log=Output())
    assert again["ok"] is True and (p.home / "app" / "CURRENT").read_text(encoding="utf-8") == "2.3.0\n"
    assert any("removed 2.2.7" in line for line in again["lines"]) and not (p.home / "app" / "2.2.7").exists()


def test_an_archive_without_its_program_is_not_put_in_use(tmp_path, monkeypatch):
    from conftest import zipped

    p = made(tmp_path)
    _, ripgrep = archives("windows")
    p.out.opener = pin(monkeypatch, "windows", "windows-x64", program=zipped({"README.md": b"no program"}),
                       ripgrep=ripgrep)
    answer = p.install(True, log=Output())
    assert answer["ok"] is False and "holds no opencode.exe at its root" in answer["said"]
    assert not (p.home / "app" / "CURRENT").exists() and not (p.home / "app" / "2.3.0").exists()


def test_an_older_folder_that_cannot_be_removed_is_said_and_left(tmp_path, monkeypatch):
    p = make_in_use(tmp_path, monkeypatch, "2.2.7")
    program, ripgrep = archives("windows")
    p.out.opener = pin(monkeypatch, "windows", "windows-x64", program=program, ripgrep=ripgrep)
    real = download.remove_tree

    def held(folder, inside):
        if str(folder).endswith("2.2.7"):
            raise OSError(f"{folder}\\opencode.exe could not be removed: it is in use")
        return real(folder, inside)
    monkeypatch.setattr(download, "remove_tree", held)
    answer = p.install(True, log=Output())
    assert answer["ok"] is True and (p.home / "app" / "CURRENT").read_text(encoding="utf-8") == "2.3.0\n"
    assert any(line.startswith(f"{p.home / 'app' / '2.2.7'} could not be removed") and
               line.endswith("the next install or uninstall removes it") for line in answer["lines"])
    assert (p.home / "app" / "2.2.7").is_dir()


def test_an_install_without_its_ripgrep_is_no_install(tmp_path):
    p = made(tmp_path)
    folder = installed(p)
    (folder / "rg" / "rg.exe").unlink()
    assert p.installed() is None  # OpenCode would download a ripgrep of its own: it is installed again
    assert any(f["id"] == "ai-install" for f in p.status()["forms"])


# -- the uninstall ---------------------------------------------------------------------------------------------------
def test_uninstall_is_refused_while_a_window_runs_and_leaves_what_it_keeps(tmp_path, project):
    p = made(tmp_path)
    installed(p)
    chosen(p, folder=project)
    assert p.open(str(project))["ok"] is True
    config = p.config_folder() / "opencode.json"
    assert config.is_file()
    (p.home / "config" / "opencode.db").write_bytes(b"its sessions")
    e = pytest.raises(ValueError, p.uninstall, True).value
    assert str(e) == f"stop the window open in {project} first: OpenCode is not removed while it runs"
    p.out.popen.windows[0].code = 0  # the window closed
    e = pytest.raises(ValueError, p.uninstall).value
    assert e.accept == "accept_removal"
    form = next(f for f in p.status()["forms"] if f["id"] == "ai-uninstall")
    assert f"its sessions and saved answers ({p.home / 'config' / 'opencode.db'})" in form["confirm"]["words"]
    answer = p.uninstall(True)
    assert answer["ok"] is True and answer["said"] == f"OpenCode 2.3.0 removed from {p.home}"
    assert not (p.home / "app").exists() and config.is_file() and (p.home / "config" / "opencode.db").is_file()
    assert p.installed() is None


# -- an OpenCode of yours ----------------------------------------------------------------------------------------------
def test_an_opencode_of_yours_is_reported_and_never_run(tmp_path, monkeypatch):
    p = made(tmp_path)
    yours = tmp_path / "bin" / "opencode.exe"
    yours.parent.mkdir()
    yours.write_bytes(b"the user's own")
    p.out.which = lambda name, *a, **k: str(yours) if name == "opencode" else None
    status = p.status()
    assert status["yours"] == f"{yours} is yours: left as it is, not used from here"
    shared = next(r for r in status["tables"][0]["rows"] if r[0] == "What it shares with an OpenCode of yours")
    assert shared[1].endswith(f"{yours} is yours and is left as it is: never run, read, configured, replaced or "
                              "removed from here.")
    assert status["installed"].startswith("not installed: Install… brings OpenCode 2.3.0")  # its own copy, beside
    assert p.out.popen.made == []  # never run (the runner and the streamer refuse: Asked)
    p.out.which = lambda name, *a, **k: None
    script = tmp_path / "home" / ".opencode" / "bin" / "opencode.exe"  # where its install script puts it
    script.parent.mkdir(parents=True)
    script.write_bytes(b"the user's own")
    assert p.yours() == str(script)
    mine = installed(p) / "opencode.exe"
    p.out.which = lambda name, *a, **k: str(mine)  # its own copy is never the user's
    script.unlink()
    assert p.yours() == ""


def test_a_version_is_never_read_by_running_it(tmp_path):
    p = made(tmp_path)
    installed(p)
    p.out.runner = never("a short command")
    answer = p.refresh()  # a runner asked would raise Asked: its version is its folder's pin
    assert answer["ok"] is True and answer["said"].startswith("read again: OpenCode 2.3.0, installed by this plugin")


def test_the_pins_are_the_figures_read_from_the_makers_metadata():
    """Every archive OpenCode's release names for Windows and Linux, with the size its release JSON gives and the sum
    both that JSON and its SHA256SUMS give (tests/data, the makers' metadata as the figures' reader saved it)."""
    from conftest import DATA

    record = json.loads((DATA / "release-v2.3.0.json").read_text(encoding="utf-8"))
    sums = dict(reversed(line.split()) for line in (DATA / "SHA256SUMS-v2.3.0").read_text(encoding="utf-8").split("\n")
                if line.strip())
    assert record["tag"] == constants.TAG and record["immutable"] is True
    assert sorted(a for a, _, _ in constants.TARGETS.values()) == sorted(record["assets"])
    for asset, size, sha in constants.TARGETS.values():
        assert record["assets"][asset] == {"size": size, "digest": "sha256:" + sha}, asset
        assert sums[asset] == sha, asset
    assert hashlib.sha256((DATA / "SHA256SUMS-v2.3.0").read_bytes()).hexdigest() == (
        "8684fbfb1e03debf1471a49c4baf345c8453b97db83b8d1f225816bd69cf9d5a")  # the release's own file, as its JSON says


def test_the_ripgrep_pins_are_the_ones_opencode_pins_at_its_tag():
    """The ripgrep builds are exactly those OpenCode 2.3.0's binary.ts pins, by its own key, with ripgrep's release
    sizes: moving OpenCode's pin without reading them again fails here (the skeptic's first change)."""
    from conftest import DATA

    record = json.loads((DATA / "ripgrep-v2.3.0.json").read_text(encoding="utf-8"))
    assert record["opencode"] == constants.TAG and record["version"] == constants.RIPGREP
    keys = {("windows", "x64"): "x64-win32", ("windows", "arm64"): "arm64-win32", ("linux", "x64"): "x64-linux",
            ("linux", "arm64"): "arm64-linux"}
    assert set(constants.RIPGREP_BUILDS) == set(keys)
    for key, (name, size, sha) in constants.RIPGREP_BUILDS.items():
        assert record["builds"][keys[key]] == {"file": name, "sha256": sha}, key
        assert record["release"][name] == {"size": size, "digest": "sha256:" + sha}, key
