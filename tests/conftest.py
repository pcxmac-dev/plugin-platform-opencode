"""What every test here shares.

Nothing real is reached (the library's own guard, tests/conftest.py's `no_outside`, made autouse here): a process
started, a connection opened, a socket bound or a name resolved raises `Reached`, a BaseException that no `except
Exception` of the code under test can swallow, and every reach is noted and fails the test at its end too. No program
is found on PATH, the platform's folder is a temporary one, no variable OpenCode's launch drops is set, and every
folder is this system's own disk (mounts.foreign, stood in for). Nothing is installed, downloaded or started: the
plugin is driven with stand-ins for the web (a dict of addresses), the window's process, the login and the platform,
each noting what it was given.

The platform as a harness asks it (`App`): the three model servers the plans name, as each says what it serves
(`serving`): a found Ollama without a key (its `native` "ollama"), a llama.cpp with a key (its model listed without a
context or a word on its tools, its instance's own context set) and one of its instances stopped, and a remote vLLM
over plain http whose model says nothing of its tools."""
from __future__ import annotations

import copy
import hashlib
import io
import json
import os
import re
import shutil
import socket
import subprocess
import tarfile
import zipfile
from pathlib import Path

import pytest

try:
    import requests  # noqa: F401 - imported before any guard: urllib3 binds a socket of its own when first imported
except ImportError:  # (not every run has it)
    pass

import plugin_platform_opencode as plugin
from liminal_libs import mounts
from liminal_libs.apps.authorization import Login, Unauthorized, pair_name, variable_name
from liminal_libs.machines.ai import Outside
from liminal_libs.machines.endpoint import Reply
from plugin_platform_opencode import constants

HTTP, HTTPS = "http:" + "//", "https:" + "//"  # an address's start, put together here
KEY = "sk-llama-key-0123456789abcdef"  # llama.cpp's key for its instance gpu: in no answer, no file, no line
KEY_VARIABLE = "LIMINAL_AI_LLAMACPP_GPU_KEY"  # the pair it is kept under, as the `serving` row names it
DECLARED = ("MASSIVE_API_KEY", "GROK_API_KEY")  # what the registry says the installed plugins declare
CODER = "Qwen3-Coder-30B-A3B-Q4_K_M"  # llama.cpp's model
DATA = Path(__file__).resolve().parent / "data"

# -- the guard (the library's tests/conftest.py, made autouse) -------------------------------------------------------
STOOD_IN = [
    (subprocess, "subprocess", ("Popen", "run", "call", "check_call", "check_output", "getoutput", "getstatusoutput",
                                "_fork_exec")),
    (os, "os", ("system", "startfile", "posix_spawn", "posix_spawnp", "spawnv", "spawnve", "spawnvp", "spawnvpe",
                "fork", "forkpty", "execv", "execve")),
    (socket, "socket", ("create_connection", "create_server", "socketpair", "getaddrinfo", "gethostbyname",
                        "gethostbyname_ex", "gethostbyaddr", "getnameinfo")),
    (socket.socket, "socket.socket", ("connect", "connect_ex", "bind", "listen", "sendto", "sendmsg")),
]
if os.name == "nt":
    import _winapi

    STOOD_IN.append((_winapi, "_winapi", ("CreateProcess",)))
else:
    import _posixsubprocess

    STOOD_IN.append((_posixsubprocess, "_posixsubprocess", ("fork_exec",)))


class Reached(BaseException):
    """A test reached for real what it must stand in for."""


class Asked(BaseException):
    """A stand-in asked that must not be: a BaseException, so no `except Exception` of the code can swallow it."""


def never(what: str):
    def stand_in(*args, **kwargs):
        raise Asked(f"{what} was asked: it must not be")
    return stand_in


@pytest.fixture(autouse=True)
def no_outside(monkeypatch):
    reached: list[str] = []

    def refuse(what):
        def stand_in(*args, **kwargs):
            reached.append(f"{what} {args[:2]!r}"[:300])
            raise Reached(f"the test reached {what} for real: give the code a stand-in")
        return stand_in

    for owner, said, names in STOOD_IN:
        for name in names:
            if hasattr(owner, name):
                monkeypatch.setattr(owner, name, refuse(f"{said}.{name}"))
    yield reached
    assert not reached, f"the test reached the outside for real: {reached}"


@pytest.fixture(autouse=True)
def not_this_machine(monkeypatch, tmp_path):
    """No program on PATH, the platform's folder a temporary one, no variable the launch drops set (nor any of
    Liminal's but that folder's), every folder on this system's own disk."""
    monkeypatch.setattr(shutil, "which", lambda name, *a, **k: None)
    monkeypatch.setattr(mounts, "foreign", lambda path, *a, **k: False)
    for name in list(os.environ):
        if any(re.fullmatch(re.escape(p[:-1]) + ".*" if p.endswith("*") else re.escape(p), name, re.I)
               for p in (*constants.DROP, "LIMINAL_*")):
            monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("LIMINAL_PLATFORM_DIR", str(tmp_path / "platform"))


# -- the platform, its login, a window -------------------------------------------------------------------------------
def row(name, **given) -> dict:
    """One instance as a model server's `serving` says it (machines/modelserver.py's shape)."""
    out = {"name": name, "title": "", "where": "local", "local": True, "base": HTTP + "127.0.0.1:9931",
           "openai": HTTP + "127.0.0.1:9931/v1", "plain": False, "state": "running", "key": "", "model": "",
           "context": None, "models": [], "asked": "", "port": 9931}
    out.update(given)
    return out


def serving() -> dict:
    return {
        "ollama": {"plugin": "ollama", "title": "Ollama", "native": "ollama", "instances": [
            row("default", where="found", base=HTTP + "127.0.0.1:11434", openai=HTTP + "127.0.0.1:11434/v1",
                state="answering", port=11434, asked="2026-11-18T10:00:00Z",
                models=[{"id": "qwen3:8b", "context": 40960, "tools": True},
                        {"id": "llama3.2:3b", "context": 131072, "tools": True}])]},
        "llamacpp": {"plugin": "llamacpp", "title": "llama.cpp", "native": "llamacpp", "instances": [
            row("gpu", title="The GPU", key=KEY_VARIABLE, model=CODER, context=65536,
                models=[{"id": CODER, "context": None, "tools": None}]),
            row("cpu", state="stopped", base=HTTP + "127.0.0.1:9932", openai=HTTP + "127.0.0.1:9932/v1", port=9932,
                models=[{"id": "small.gguf", "context": 4096, "tools": None}])]},
        "vllm": {"plugin": "vllm", "title": "vLLM", "native": "vllm", "instances": [
            row("box", where="remote", local=False, base=HTTP + "gpu-box.example.test:8000",
                openai=HTTP + "gpu-box.example.test:8000/v1", plain=True, state="unasked", port=8000,
                models=[{"id": "Qwen/Qwen3-8B", "context": 32768, "tools": None}])]},
    }


class App:
    """The platform as a harness asks it: the plugins attached with their hooks, and `ask(name, hook, args)` (its
    form: the arguments as one list), each ask noted."""

    def __init__(self):
        self.serving = serving()
        self.asked: list[tuple[str, str, list]] = []

    def plugins(self) -> dict:
        faces = {name: {"name": name, "hooks": {"present": "()", "status": "()", "serving": "(name='')",
                                                "models_of": "(name)"}} for name in self.serving}
        faces["opencode"] = {"name": "opencode", "hooks": {"use": "(server, model, *values)"}}  # itself
        return faces

    def ask(self, name: str, hook: str, args: list):
        self.asked.append((name, hook, list(args)))
        if hook == "serving" and name in self.serving:
            return copy.deepcopy(self.serving[name])
        if hook == "models_of" and name in self.serving:
            at = next(r for r in self.serving[name]["instances"] if r["name"] == args[0])
            return {"said": f"{name}/{args[0]} lists {len(at['models'])} models", "ok": True,
                    "models": copy.deepcopy(at["models"]), "asked": "2026-11-18T11:00:00Z"}
        raise LookupError(f"{name} offers no {hook!r}")


class Pairs(Login):
    """The platform's login as a test has it: pairs kept in memory, each save noted."""

    def __init__(self):
        self.kept: dict[str, str] = {}
        self.saved: list[tuple[str, bool]] = []

    def user(self) -> dict:
        return {"name": "someone"}

    def vector(self, name: str) -> str:
        variable = variable_name(name)
        if variable not in self.kept:
            raise Unauthorized(f"no {name}", 404)
        return self.kept[variable]

    def names(self) -> set[str]:
        return {pair_name(v) for v in self.kept}

    def save(self, variable: str, value: str | None) -> str:
        self.saved.append((variable, value is not None))
        if value is None:
            self.kept.pop(variable, None)
        else:
            self.kept[variable] = value
        return "the test's pairs"


class Window:
    """A stand-in for a window's process: its number, and its exit code once it has ended (None: open)."""

    def __init__(self, pid: int):
        self.pid, self.code = pid, None

    def poll(self):
        return self.code


class Popen:
    """A stand-in for subprocess.Popen: what each start was given, and the window it made."""

    def __init__(self):
        self.made: list[dict] = []
        self.windows: list[Window] = []

    def __call__(self, argv, **kw):
        self.made.append({"argv": list(argv), **kw})
        self.windows.append(Window(4321 + len(self.windows)))
        return self.windows[-1]


class Web:
    """https as download.fetch asks it: each address of `files` answered 200 with its bytes, `piece` at a time, and
    `then()` called once the first piece of `cancel_at` was taken (the user's Cancel, clicked as it downloads);
    anything else 404. Every address asked is noted."""

    def __init__(self, files: dict[str, bytes] | None = None, piece: int = 4096):
        self.files, self.piece = dict(files or {}), piece
        self.asked: list[str] = []
        self.cancel_at, self.then = "", None

    def __call__(self, url, headers, timeout):
        self.asked.append(url)
        data = self.files.get(url)
        if data is None:
            return Reply(404, {}, iter(()))

        def chunks():
            for at in range(0, len(data), self.piece):
                yield data[at:at + self.piece]
                if at == 0 and url == self.cancel_at and self.then is not None:
                    self.then()
        return Reply(200, {"Content-Length": str(len(data))}, chunks())


class Clock:
    def __init__(self):
        self.now = 1_000_000.0

    def __call__(self) -> float:
        return self.now


# -- archives, as the makers lay them out ----------------------------------------------------------------------------
def zipped(members: dict[str, bytes]) -> bytes:
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        for name, data in members.items():
            z.writestr(name, data)
    return out.getvalue()


def tarred(members: dict[str, bytes]) -> bytes:
    out = io.BytesIO()
    with tarfile.open(fileobj=out, mode="w:gz") as t:
        for name, data in members.items():
            info = tarfile.TarInfo(name)
            info.size, info.mode = len(data), 0o755
            t.addfile(info, io.BytesIO(data))
    return out.getvalue()


def archives(system: str, arch: str = "x64") -> tuple[bytes, bytes]:
    """OpenCode's archive (its program alone at its root) and ripgrep's (its program in a folder of its own, with its
    licence), as each maker lays them out, holding stand-in programs."""
    rg_file = constants.RIPGREP_BUILDS[(system, arch)][0]
    top = rg_file.removesuffix(".zip").removesuffix(".tar.gz")
    if system == "windows":
        return (zipped({"opencode.exe": b"MZ a stand-in OpenCode"}),
                zipped({f"{top}/": b"", f"{top}/rg.exe": b"MZ a stand-in ripgrep", f"{top}/COPYING": b"dual"}))
    return (tarred({"opencode": b"\x7fELF a stand-in OpenCode"}),
            tarred({f"{top}/rg": b"\x7fELF a stand-in ripgrep", f"{top}/COPYING": b"dual"}))


def pin(monkeypatch, system: str, target: str, arch: str = "x64", *, program: bytes, ripgrep: bytes) -> Web:
    """This system's two pins made the stand-in archives' (their names kept, their sizes and sums theirs), and the
    web serving both at the pinned addresses."""
    name, _, _ = constants.TARGETS[target]
    rg_name, _, _ = constants.RIPGREP_BUILDS[(system, arch)]
    monkeypatch.setitem(constants.TARGETS, target, (name, len(program), hashlib.sha256(program).hexdigest()))
    monkeypatch.setitem(constants.RIPGREP_BUILDS, (system, arch),
                        (rg_name, len(ripgrep), hashlib.sha256(ripgrep).hexdigest()))
    return Web({constants.FILES + name: program, constants.RIPGREP_FILES + rg_name: ripgrep})


# -- the plugin ------------------------------------------------------------------------------------------------------
def made(tmp_path: Path, system: str = "windows", *, interactive: bool = True, machine: str = "AMD64",
         avx2: bool | None = True, musl: bool = False, app: bool = True) -> plugin.OpenCodePlugin:
    """The plugin on stand-ins: its folder under tmp_path, the platform's environment (a PATH, the user's home, a
    hosted provider's key, a pair of Liminal's), a window's process, the clock; every other outside thing refusing
    to be asked. Attached to the stand-in platform with a login keeping llama.cpp's key."""
    home = tmp_path / "home"
    home.mkdir(parents=True, exist_ok=True)
    path = "C:\\Windows\\System32;C:\\tools" if system == "windows" else "/usr/local/bin:/usr/bin"
    env = {"PATH": path, "USERPROFILE" if system == "windows" else "HOME": str(home),
           "OPENAI_API_KEY": "o-key-1", "MASSIVE_API_KEY": "m-key-1", "OPENCODE_CONFIG": "/somewhere/else.json",
           "LIMINAL_PLATFORM_DIR": str(tmp_path / "platform"), KEY_VARIABLE: KEY}
    out = Outside(env=env, system=system, wsl="", home=tmp_path / "opencode", clock=Clock(),
                  which=lambda name, *a, **k: None, interactive=lambda: interactive, popen=Popen(),
                  opener=never("the web"), streamer=never("a streamed command"), runner=never("a short command"),
                  transport=never("an instance over http"), listening=never("a port"),
                  powershell=never("PowerShell"), shell=never("a shell"), probe=never("the socket table"),
                  variables=lambda: DECLARED)
    p = plugin.OpenCodePlugin(out, machine=lambda: machine, avx2=lambda: avx2, musl=lambda: musl,
                              system_folder=lambda: tmp_path / "system-opencode")
    if app:
        p.attach(App(), Pairs())
        p.login.kept[KEY_VARIABLE] = KEY  # kept by llama.cpp's plugin for its instance gpu, through the same login
    return p


def installed(p: plugin.OpenCodePlugin, pin_: str = constants.PIN) -> Path:
    """An install laid out as Install leaves it (app/<pin> with OpenCode and its ripgrep, CURRENT naming it)."""
    folder = p.home / "app" / pin_
    (folder / "rg").mkdir(parents=True, exist_ok=True)
    (folder / constants.PROGRAM[p.system]).write_bytes(b"a stand-in OpenCode")
    (folder / "rg" / constants.RG[p.system]).write_bytes(b"a stand-in ripgrep")
    (p.home / "app" / "CURRENT").write_text(pin_ + "\n", encoding="utf-8")
    return folder


def chosen(p: plugin.OpenCodePlugin, server="ollama/default", model="qwen3:8b", folder="", **options) -> None:
    """What Use… keeps, kept as the base keeps it (LIMINAL_AI_OPENCODE_USE)."""
    p.login.kept[p.variable("use")] = json.dumps({"v": 1, "server": server, "model": model, "folder": str(folder),
                                                  "options": options})


@pytest.fixture
def project(tmp_path) -> Path:
    folder = tmp_path / "project"
    folder.mkdir()
    return folder


@pytest.fixture
def windows(tmp_path):
    return made(tmp_path, "windows")


@pytest.fixture
def linux(tmp_path):
    return made(tmp_path, "linux")
