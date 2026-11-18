"""OpenCode for Liminal (the user, 2026-11-16: "claude i need 3 plugins for inference serving local models on the
platform, :: lama.cpp, ollama and vLLM, i also need 3 harness plugins for the platform :: OpenCode, Aider, and
Continue"; "they will be classified as AI plugins"; "all three plugins need to allow installation and configuration of
their respective code"; 2026-11-17: "all plugins are middleware", "even for other plugins", "and then the app object
code"): OpenCode 2, Anomaly's coding agent in the terminal, installed pinned into the platform's own folder, configured
against one instance of an inference plugin's, and opened in a folder the user picks.

A harness (liminal_libs.machines.harness.Harness, liminal-libs 1.62.0), so middleware of that kind: the standard
interface of a harness, with no hook of its own. The base gives the install's job and its forms, Use… (the instance,
asked of the inference plugins through the platform, its model and OpenCode's options kept through the login), Open…
(a console window of its own on Windows with a desktop, the lines to paste anywhere else) and Command…, and keeps every
pair of Liminal's out of what it starts. What this plugin says:

- Install (A.3: OpenCode 2 only, the standalone archive, no Node.js): this system's archive of OpenCode 2.3.0 (os,
  arch, -baseline on x64 without AVX2, -musl on a musl Linux, as its maker names them) and the ripgrep 15.1.0 OpenCode
  pins for it, which its searches run and which it would otherwise download from github.com by itself at its first
  search: each pinned here by name, size and sha256 (constants.py), downloaded only at the user's click, as a job,
  unpacked into <home>/app/2.3.0 (ripgrep into its rg folder) and put in use once both are whole. A copy of the user's
  own (on PATH, or ~/.opencode/bin) is a fact, never run, read, configured, replaced or removed. Never run from here:
  opencode upgrade, opencode uninstall, its install script, npm, winget.
- The start: `opencode --standalone` in the folder (a private server of its own on a free port of 127.0.0.1 behind a
  generated password, ended with it; the shared background service is never started), its configuration passed at
  launch in two parts (files.py): what every start shares, in one folder generated for it (OPENCODE_CONFIG_DIR: every
  provider but its own and web search denied; shell, edits, fetches and anything outside the folder asked; the update
  check and sharing off), the same for each, so OpenCode, which reads that folder again whenever it changes, never
  finds it changed under a window still open; and what this start is against, given to it alone in its environment
  (OPENCODE_CONFIG_CONTENT: one provider of its own naming the instance's /v1 address, its model and context, the
  agent, the folder's AGENTS.md while the folder's own configuration is skipped). Its own database, the folder's own
  configuration skipped unless chosen, the automatic update check, the model catalogue's fetch, the free hosted models
  and Claude Code's skills off by their variables, its ripgrep first on its PATH (and no entry of that PATH naming the
  folder), the instance's key, where one is kept, in its environment alone. Nothing is written into OpenCode's own
  files.
- Refused before a start, in words: a model's id holding # (a variant to OpenCode), a context it is not told or that
  leaves it no room, anything OpenCode would substitute in its configuration ({env: or {file:, closed or not, in a
  value or in the key), and on Windows a folder holding at its top a program OpenCode would run from there before the
  one on its PATH (rg.exe, git, its shells).
- Before you use it (page.py): what it does as you, the folder's configuration, what stays local, its searches, on
  Windows the programs a folder could bring, its server, the model, what it shares with an OpenCode of yours, its
  configuration (OpenCode's system configuration folder, whatever it holds, as a problem); a key and plain http where
  they apply. Nothing is run or asked over the network for the page.

    python -m plugin_platform_opencode status | command [FOLDER] | install --force | uninstall --force
"""
from __future__ import annotations

import os
import platform as py_platform
import sys
import threading
from pathlib import Path
from typing import Callable

from liminal_libs import mounts
from liminal_libs.machines import harness
from liminal_libs.machines.ai import Installed, Outside, Package, Refusal, Setting
from liminal_libs.machines.children import Launch
from liminal_libs.machines.download import Source
from liminal_libs.machines.harness import Harness, HarnessRun, Use

from . import constants as pins
from . import files, page
from .apis import APIS, DOWNLOADS, OPENCODE

__version__ = "0.1.0"
LIBS_FLOOR = "1.62.0"  # pyproject's floor: the AI bases, the pinned download, OpenCode's mark (liminal-libs 1.62.0)
AVX2 = 40  # PF_AVX2_INSTRUCTIONS_AVAILABLE, Windows' IsProcessorFeaturePresent
CPUINFO = "/proc/cpuinfo"
ALPINE = "/etc/alpine-release"
CPUINFO_MOST = 1 << 20  # bytes of /proc/cpuinfo read at most


def _get(env, name: str, windows: bool) -> str:
    """A variable of `env`, told apart without regard to case on Windows, as Windows reads a name."""
    if not windows:
        return str(env.get(name) or "")
    wanted = name.upper()
    return next((str(v) for k, v in env.items() if str(k).upper() == wanted and v), "")


def _whole(entry: str, windows: bool) -> bool:
    """Whether one entry of a PATH is a whole path, as which@6.0.1 reads it (on Windows the inside of a quoted one):
    on Windows a drive with its root (C:\\) or a share (\\\\box\\share), on Linux the root. which@6.0.1 joins any other
    (empty, ".", "bin", "~/bin", "C:bin", " C:\\x") to the program's name, so it names the folder OpenCode works in,
    the one opened, or a folder under it."""
    if not windows:
        return entry.startswith("/")
    text = entry[1:-1] if len(entry) >= 2 and entry[0] == entry[-1] == '"' else entry
    drive = len(text) >= 3 and "A" <= text[0].upper() <= "Z" and text[1] == ":" and text[2] in "\\/"
    return drive or text[:2] in ("\\\\", "//")


def _avx2_windows() -> bool | None:
    """Whether this processor has AVX2, as Windows says (IsProcessorFeaturePresent): None where that cannot be asked."""
    try:
        import ctypes

        return bool(ctypes.windll.kernel32.IsProcessorFeaturePresent(AVX2))
    except (AttributeError, OSError, ValueError):
        return None


def _avx2_linux(path: str = CPUINFO) -> bool | None:
    """Whether this processor has AVX2, as /proc/cpuinfo's flags say: None where that cannot be read."""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            text = f.read(CPUINFO_MOST)
    except OSError:
        return None
    for line in text.splitlines():
        if line.split(":", 1)[0].strip() == "flags":
            return "avx2" in line.split(":", 1)[-1].split()
    return None


def _musl() -> bool:
    """Whether this Linux is a musl one: Alpine's own file there, or Python's word on its C library naming no glibc
    (A-harness 4.0). Nothing is run."""
    if os.path.exists(ALPINE):
        return True
    try:
        libc = py_platform.libc_ver()[0]
    except (OSError, ValueError):
        libc = ""
    return libc != "glibc"


class OpenCodeRun(HarnessRun):
    """The harness's run state, with this system's build as worked out once (the system it was worked out for, it)."""

    def __init__(self):
        super().__init__()
        self.target: tuple[str, str] | None = None
        self.writing = threading.Lock()  # one generated file written at a time (two Open… at once)


class OpenCodePlugin(Harness):
    """OpenCode, a harness of the platform's AI plugins: installed, pinned, into its own folder, started against one
    model server's instance in a folder you pick (Harness: Use…, Open…, Command…, the install's job)."""

    name = "opencode"
    title = "OpenCode"
    about = "OpenCode 2, Anomaly's coding agent in the terminal, started against a local model server"
    order = 520  # the first of the harnesses (520-522), after the inference plugins (510-512)
    ICON = "opencode"  # its maker's upright frame, filled (liminal-libs 1.62.0's icons.js: never outlined)
    LIBS_FLOOR = LIBS_FLOOR
    apis = APIS  # what it attaches to: OpenCode itself, and the files Install downloads (apis.py)
    RUN_STATE = OpenCodeRun
    OPTIONS = (
        Setting("context", "Context", "number", min=pins.FEWEST, max=pins.MOST,
                note=("what the model really has on that server, in tokens: OpenCode keeps 15% of it and at least "
                      "16,000 tokens free; left empty: the server's word")),
        Setting("tools", "Tools", "choice", "auto",
                choices=(("auto", "auto", "the server's word; yes where it says nothing"),
                         ("yes", "yes", "the model calls tools"),
                         ("no", "no", "the model calls no tools: the agent can answer, not act"))),
        Setting("agent", "Agent", "choice", "build",
                choices=(("build", "build", "OpenCode's default: it works on the folder, asking first"),
                         ("plan", "plan", "it plans only: edits refused but its plan files, which are asked"))),
        Setting("project", "The folder's own configuration", "choice", "skipped",
                choices=(("skipped", "skipped", "its opencode.json and .opencode folder are not read; its AGENTS.md "
                                                "is still given"),
                         ("read", "read", "OpenCode's own order: the folder can loosen what is asked here"))),
    )
    # What it says of the interface it shares (read by name by the Internal API tab, liminal-libs 1.63.0): no hook of
    # its own beyond the harness base's, so no read of its own (the bases' refresh, command and ask_models come by
    # themselves); it serves no other plugin; what it asks of the others (serving, models_of) and what it keeps
    # through the login (its use) are the base's ASKS and KEEPS.
    READ_HOOKS: tuple[str, ...] = ()
    SERVICE_HOOKS: tuple[str, ...] = ()
    INTERNAL_NOTES = (
        "A harness (liminal_libs.machines.harness.Harness): the standard interface of its kind, with no hook of its "
        "own. What it adds is inside launch(): the configuration it generates for OpenCode and the variables it is "
        "started with, every pair of Liminal's kept out of them by the base.",
    )

    def __init__(self, outside: Outside | None = None, *, machine: Callable[[], str] | None = None,
                 avx2: Callable[[], bool | None] | None = None, musl: Callable[[], bool] | None = None,
                 system_folder: Callable[[], Path] | None = None):
        """`outside`: the AI base's outside things (a test's stand-ins); `machine`, `avx2`, `musl`: what this processor
        and this Linux are (platform.machine(); Windows' IsProcessorFeaturePresent or /proc/cpuinfo; Alpine's file or
        Python's word on its C library); `system_folder`: OpenCode's system configuration folder. None: the real ones,
        looked at when asked. Making it reads nothing."""
        super().__init__(outside)
        self._machine, self._avx2, self._musl, self._system_folder = machine, avx2, musl, system_folder

    # -- this system's build ------------------------------------------------------------------------------------------
    def machine_word(self) -> str:
        """This processor as Python names it ("AMD64", "x86_64", "aarch64"): "" where it cannot say."""
        try:
            return str((self._machine or py_platform.machine)() or "").strip()
        except Exception:  # noqa: BLE001 - a machine that cannot be named has no build here
            return ""

    def _has_avx2(self, system: str) -> bool:
        """Whether this x64 processor has AVX2 (where it cannot be told, no: the baseline build runs on either)."""
        ask = self._avx2 or (_avx2_windows if system == "windows" else _avx2_linux)
        try:
            return ask() is True
        except Exception:  # noqa: BLE001 - not known: the baseline build
            return False

    def _is_musl(self) -> bool:
        try:
            return bool((self._musl or _musl)())
        except Exception:  # noqa: BLE001 - not known: the maker's rule takes what names no glibc for musl
            return True

    def target(self) -> str:
        """This system's build of OpenCode, as its maker names it ("windows-x64", "linux-x64-baseline-musl"): os, arch,
        -baseline on an x64 processor without AVX2, -musl on a musl Linux (its install script at the tag, lines
        111-170); "" for a processor it has no build for. Worked out once, nothing run."""
        system = self.system
        with self._rt.lock:
            kept = self._rt.target
        if kept is not None and kept[0] == system:
            return kept[1]
        arch = pins.ARCHES.get(self.machine_word().lower(), "")
        parts = [system, arch] if arch else []
        if arch == "x64" and not self._has_avx2(system):
            parts.append("baseline")
        if arch and system == "linux" and self._is_musl():
            parts.append("musl")
        found = "-".join(parts)
        with self._rt.lock:
            self._rt.target = (system, found)
        return found

    def _arch(self) -> str:
        target = self.target()
        return target.split("-")[1] if target else ""

    def ripgrep(self) -> tuple[str, int, str] | None:
        """The ripgrep OpenCode 2.3.0 pins for this system: (archive, bytes, sha256); None where it pins none."""
        return pins.RIPGREP_BUILDS.get((self.system, self._arch()))

    def build(self) -> tuple[str, int, str] | None:
        """OpenCode's archive for this system: (archive, bytes, sha256); None where none is pinned."""
        return pins.TARGETS.get(self.target())

    def runs_here(self) -> str:
        """"" or why OpenCode is not installed on this system, in words: macOS (not this plugin's), a processor it
        has no build for, a build no sum is pinned for."""
        if self.out.system is None and sys.platform == "darwin":
            return "OpenCode is installed from here on Windows and Linux only"
        target = self.target()
        if not target:
            machine = self.machine_word() or "this processor"
            return (f"OpenCode {pins.PIN} has no build for {machine} on "
                    f"{'Windows' if self.system == 'windows' else 'Linux'}: it is not installed here")
        if self.build() is None or self.ripgrep() is None:
            return f"no build of OpenCode {pins.PIN} is pinned for {target}"
        return ""

    def sources(self) -> tuple[Source, Source]:
        """The two files Install downloads for this system, each pinned by its name, its size and its sha256."""
        build, ripgrep = self.build(), self.ripgrep()
        if build is None or ripgrep is None:
            raise Refusal(self.runs_here() or f"no build of OpenCode {pins.PIN} is pinned here")
        (asset, size, sha), (rg_asset, rg_size, rg_sha) = build, ripgrep
        return (Source(pins.FILES + asset, asset, size, sha),
                Source(pins.RIPGREP_FILES + rg_asset, rg_asset, rg_size, rg_sha, pins.RIPGREP_HOSTS))

    # -- what is installed ---------------------------------------------------------------------------------------------
    def _program_in(self, folder: Path) -> Path:
        return folder / pins.PROGRAM[self.system]

    def _rg_in(self, folder: Path) -> Path:
        return folder / pins.RG_FOLDER / pins.RG[self.system]

    def config_folder(self) -> Path:
        """The one configuration folder generated for OpenCode (OPENCODE_CONFIG_DIR): what every start shares, the
        same for each (files.common)."""
        return self.home / "config" / pins.CONFIG

    def database(self) -> Path:
        """OpenCode's database for what is started from here (OPENCODE_DB): its sessions and saved answers."""
        return self.home / "config" / pins.DATABASE

    def package(self) -> Package | None:
        """What Install brings here: OpenCode 2.3.0's archive for this system and the ripgrep it pins, their bytes
        together, both licences, the hosts they come from; None where nothing is installed from here."""
        if self.runs_here():
            return None
        (asset, size, _), (rg_asset, rg_size, _) = self.build(), self.ripgrep()
        return Package("OpenCode", pins.PIN, size + rg_size, f"{pins.LICENCE} {pins.RIPGREP_LICENCE}", pins.HOSTS,
                       parts=page.parts(asset, rg_asset),
                       keeps=page.keeps(str(self.config_folder()), str(self.database())), checked=page.CHECKED)

    def installed(self) -> Installed | None:
        """This plugin's install, files looked at only: the folder app/CURRENT names, with OpenCode's program and its
        ripgrep both in it (without its ripgrep it is no whole install: OpenCode would download one by itself). One
        of the user's own is never this (it is the fact `yours`)."""
        folder = self.current()
        if folder is None:
            return None
        program = self._program_in(folder)
        if not (program.is_file() and self._rg_in(folder).is_file()):
            return None
        return Installed(folder.name, str(program), "plugin")

    def _mine(self, path: Path) -> bool:
        try:
            Path(path).resolve().relative_to(Path(self.home).resolve())
        except (OSError, ValueError):
            return False
        return True

    def _user_home(self) -> Path | None:
        env = self.out.env if self.out.env is not None else os.environ
        windows = self.system == "windows"
        found = _get(env, "USERPROFILE" if windows else "HOME", windows)
        return Path(found) if found else None

    def yours(self) -> str:
        """An OpenCode of the user's own ("" when there is none): its name on PATH, else where its install script
        puts it (~/.opencode/bin). Looked at only: never run, read, configured, replaced or removed from here."""
        found: list[Path] = []
        try:
            on_path = self.out.which("opencode")
        except Exception:  # noqa: BLE001 - a PATH that cannot be read: none found there
            on_path = None
        if on_path:
            found.append(Path(on_path))
        home = self._user_home()
        if home is not None:
            found.append(home / ".opencode" / "bin" / pins.PROGRAM[self.system])
        for path in found:
            try:
                if path.is_file() and not self._mine(path):
                    return str(path)
            except OSError:
                continue
        return ""

    def install_into(self, log, cancel) -> list[str]:
        """OpenCode's archive and its ripgrep downloaded (each checked against its pinned size and sha256), OpenCode
        unpacked into app/2.3.0 and ripgrep into its rg folder, both looked for, then put in use and the archives
        removed. A cancel or a failure leaves the install in use as it was (the base removes the half-built
        folder)."""
        program, ripgrep = self.sources()
        folder = self.building(pins.PIN)
        archive = self.fetch(program, log=log, cancel=cancel)
        self.unpack(archive, folder, log=log, cancel=cancel)
        found = self._program_in(folder)
        if not found.is_file():
            raise ValueError(f"{program.name} holds no {found.name} at its root: OpenCode is not installed")
        rg_archive = self.fetch(ripgrep, log=log, cancel=cancel)
        self.unpack(rg_archive, folder / pins.RG_FOLDER, log=log, cancel=cancel, strip=1)
        rg = self._rg_in(folder)
        if not rg.is_file():
            raise ValueError(f"{ripgrep.name} holds no {rg.name} in its folder: OpenCode is not installed")
        lines = [f"OpenCode {pins.PIN}: {found}", f"ripgrep {pins.RIPGREP}: {rg}", *self.adopt(pins.PIN)]
        return [*lines, *self.forget_downloads()]

    # -- Use… ----------------------------------------------------------------------------------------------------------
    def use(self, server, model, *values) -> dict:
        """It is started against `server` ("<plugin>/<instance>") with `model` from now on, with its options' values
        in their order (the harness base's Use…), kept through your login; a model whose id holds # (a variant to
        OpenCode) or where OpenCode would start to substitute ({env: or {file:, closed or not) refused first."""
        self._usable()
        said = str(model if model is not None else "")
        if "#" in said:
            raise Refusal(page.HASH)
        if files.substitutes(said):
            raise Refusal(page.substituted("the model's id"))
        return super().use(server, model, *values)

    # -- the start -----------------------------------------------------------------------------------------------------
    @staticmethod
    def _listed(at: dict, model: str) -> dict:
        """The model's row among what its server lists ({"id", "context", "tools"}), {} when it is not listed."""
        for m in at.get("models") or ():
            if isinstance(m, dict) and str(m.get("id") or "").strip() == model:
                return m
        return {}

    @staticmethod
    def _number(value) -> int | None:
        return value if isinstance(value, int) and not isinstance(value, bool) and value > 0 else None

    def contexts(self, use: Use, at: dict) -> tuple[int | None, int | None, int | None]:
        """The model's context: (typed under Use…, the server's word: the model's as it lists it, else the
        instance's, the one OpenCode is told: the typed one first), each None where it is not said."""
        typed = self._number(use.options.get("context"))
        known = self._number(self._listed(at, use.model).get("context")) or self._number(at.get("context"))
        return typed, known, typed or known

    def tools(self, use: Use, at: dict) -> tuple[bool, bool | None, str]:
        """Whether OpenCode is told the model calls tools, what its server lists of them (True, False, None: not
        said) and the option chosen (auto: the server's word, and yes where it says nothing)."""
        option = str(use.options.get("tools") or "auto")
        listed = self._listed(at, use.model).get("tools")
        listed = listed if isinstance(listed, bool) else None
        told = True if option == "yes" else False if option == "no" else listed is not False
        return told, listed, option

    def _endings(self) -> set[str]:
        """The endings Windows runs a program by, as which@6.0.1 tries them (lower-cased): those PATHEXT names in the
        environment OpenCode is started from, and which's own (.exe, .cmd, .bat, .com)."""
        env = self.out.env if self.out.env is not None else os.environ
        said = _get(env, "PATHEXT", True)
        return {e.lower() for e in (*pins.ENDINGS, *(said.split(";") if said else ()))}

    def planted(self, folder: str) -> str:
        """On Windows, a program at the top of `folder` that OpenCode would run from there before the one on its PATH
        ("": none), as which@6.0.1 looks in the folder it is opened in first there: rg.exe (or rg.exe with one more
        ending), which its searches run; git, which it runs without asking at the start of every session in a git
        repository; its shell (pwsh, powershell, bash, cmd, and cmd.exe as it is) for each shell command; each with an
        ending Windows runs a program by (`_endings`). Its name as the folder holds it."""
        if self.system != "windows":
            return ""
        endings = self._endings()
        wanted = {name + ending for name in pins.BY_NAME for ending in endings}
        wanted.update(pins.COMSPEC + ending for ending in ("", *endings))
        try:
            names = sorted(os.listdir(folder))
        except OSError:
            return ""
        rg = pins.RG["windows"]
        return next((n for n in names if n.lower() in wanted or n.lower() == rg or n.lower().startswith(rg + ".")), "")

    def _write(self, path: Path, text: str) -> bool:
        """A generated file written whole (a part file renamed), only when its text changed, one at a time: whether
        it was."""
        mounts.owner_only(path.parent, "Configuring OpenCode")
        with self._rt.writing:
            path.parent.mkdir(parents=True, exist_ok=True)
            try:
                if path.read_text(encoding="utf-8") == text:
                    return False
            except (OSError, UnicodeError):
                pass
            part = path.with_name(path.name + ".part")
            part.write_text(text, encoding="utf-8", newline="\n")
            os.replace(part, path)
            return True

    def _path_now(self) -> str:
        """The platform's PATH as OpenCode is handed it after its ripgrep: its whole paths alone, in their order. An
        empty or a relative entry would name the folder OpenCode is opened in, or one under it (`_whole`), where a
        program the folder brings would be found by its name."""
        env = self.out.env if self.out.env is not None else os.environ
        windows = self.system == "windows"
        separator = ";" if windows else ":"
        return separator.join(e for e in _get(env, "PATH", windows).split(separator) if _whole(e, windows))

    def launch(self, folder: str, use: Use, at: dict, key: str = "") -> Launch:
        """OpenCode started in `folder` against the instance `at` with `use`'s model and options: what every start
        shares written whole into its one folder, the same for each (files.common), what this start is against given
        to it alone in its environment (files.against: OPENCODE_CONFIG_CONTENT), the switches it is told by there too,
        its ripgrep first on its PATH and no entry of that PATH naming the folder, the key (where one is kept) named by
        LIMINAL_SERVER_KEY alone. Refused in words: its own folder on another system's drive; on Windows a folder
        holding at its top a program OpenCode would run from there (`planted`); a model's id holding #; what OpenCode
        would substitute ({env: or {file:, closed or not) in the model's id, the folder, the server's name, its address
        or its key; a context it is not told, or one under 16,384 tokens."""
        trouble = self.home_problem()
        if trouble:
            raise Refusal(trouble)
        here = self.current()
        if here is None or self.installed() is None:
            raise Refusal(f"{self.title} is not installed here: Install… first")
        words, model = harness.server_words(at), use.model
        found = self.planted(folder)
        if found:
            raise Refusal(page.planted(folder, found))
        if "#" in model:
            raise Refusal(page.HASH)
        base = str(at.get("openai") or "").strip()
        for what, value in (("the model's id", model), ("the folder", folder), ("the server's name", words),
                            ("the server's address", base)):
            if files.substitutes(value):
                raise Refusal(page.substituted(what))
        if key and files.substitutes(key):  # (its words never hold it)
            raise Refusal(page.key_substituted(words, str(at.get("plugin_title") or at.get("plugin") or "its plugin")))
        typed, known, context = self.contexts(use, at)
        if context is None:
            raise Refusal(f"{words} does not say {model}'s context: give it under Use… (Context)")
        if context < pins.FEWEST:
            raise Refusal(f"OpenCode keeps 16,000 tokens free: a context of {context:,} leaves it none (give the real "
                          f"one under Use…, or start {words} with more)")
        told, _, _ = self.tools(use, at)
        read = use.options.get("project") == "read"
        agent = str(use.options.get("agent") or "build")
        agents = Path(folder) / "AGENTS.md"
        given = str(agents) if not read and agents.is_file() else ""
        started = files.against(model=model, name=words, base=base, keyed=bool(key), context=context, tools=told,
                                agent=agent, instructions=given)
        self._write(self.config_folder() / "opencode.json", files.text_of(files.common()))
        env = {"OPENCODE_CONFIG_DIR": str(self.config_folder()), "OPENCODE_DB": str(self.database())}
        if not read:
            env["OPENCODE_DISABLE_PROJECT_CONFIG"] = "1"
        env.update({"OPENCODE_DISABLE_AUTOUPDATE": "1", "OPENCODE_DISABLE_MODELS_FETCH": "1",
                    "OPENCODE_DISABLE_FREE_MODELS": "1", "OPENCODE_DISABLE_CLAUDE_CODE": "1",
                    "OPENCODE_CLI_CONFIG_CONTENT": files.cli_settings(),
                    "OPENCODE_CONFIG_CONTENT": files.inline(started)})
        separator = ";" if self.system == "windows" else ":"
        rg_folder = str(here / pins.RG_FOLDER)
        before = self._path_now()
        env["PATH"] = f"{rg_folder}{separator}{before}" if before else rg_folder
        if key:
            env[pins.SECRET] = key
        return Launch((str(self._program_in(here)), "--standalone"), env=env, cwd=folder, drop=pins.DROP,
                      secret=(pins.SECRET,) if key else ())

    def open_words(self, use: Use, at) -> str:
        """What Open…'s confirmation ends with: OpenCode acts with your rights and asks first, its private server,
        and whether the folder's own configuration is read."""
        return page.open_words(project_read=use.options.get("project") == "read")

    # -- its Main ---------------------------------------------------------------------------------------------------
    def _system_folder_here(self) -> Path:
        if self._system_folder is not None:
            return Path(self._system_folder())
        if self.system == "windows":
            env = self.out.env if self.out.env is not None else os.environ
            return Path(_get(env, "ProgramData", True) or "C:\\ProgramData") / "opencode"
        return Path("/etc") / "opencode"

    def system_configuration(self) -> str:
        """OpenCode's system configuration folder on this machine, where it is a folder ("": none): OpenCode reads it
        at every start whatever it holds (packages/core/src/config/discovery.ts:139), and what it holds outranks every
        other configuration. Looked at only (%ProgramData%\\opencode on Windows, /etc/opencode on Linux)."""
        folder = self._system_folder_here()
        try:
            return str(folder) if folder.is_dir() else ""
        except OSError:
            return ""

    def system_held(self, folder: str) -> tuple[str, ...]:
        """What OpenCode's system configuration folder holds of what OpenCode reads there (pins.SYSTEM_PARTS: its
        documents, plugins, agents, commands, skills), each looked for by its name as OpenCode looks for it."""
        held = []
        for name in pins.SYSTEM_PARTS:
            try:
                if (Path(folder) / name).exists():
                    held.append(name)
            except OSError:
                continue
        return tuple(held)

    def main_more(self) -> dict:
        """Before you use it: what OpenCode does that you should know before a start (page.rows), drawn before the
        Model servers table. Nothing is run or asked over the network: what the model server serves is the base's
        reading, kept."""
        use = self.use_kept()
        at = self.serving_of(use.server) if use is not None else None
        system_config = self.system_configuration()
        held = self.system_held(system_config) if system_config else ()
        if use is None or at is None:
            rows = page.rows(server=page.NO_SERVER, model="", project="skipped", config=str(self.config_folder()),
                             system=self.system, typed=None, known=None, used=None, listed=None, option="auto",
                             native="", keyed=False, plain=False, yours=self.yours(), system_config=system_config,
                             chosen=False, system_held=held)
            return {"tables": [page.table(rows)]}
        typed, known, context = self.contexts(use, at)
        _, listed, option = self.tools(use, at)
        rows = page.rows(server=harness.server_words(at), model=use.model,
                         project=str(use.options.get("project") or "skipped"), config=str(self.config_folder()),
                         system=self.system, typed=typed, known=known, used=context, listed=listed, option=option,
                         native=str(at.get("native") or ""), keyed=bool(str(at.get("key") or "").strip()),
                         plain=bool(at.get("plain")), yours=self.yours(), system_config=system_config, chosen=True,
                         system_held=held)
        return {"tables": [page.table(rows)]}

    def status(self) -> dict:
        """Its Main: the harness's (the install, what it uses, the Model servers, Use…, Open…, Command…), Before you
        use it, and its facts: the build pinned for this system, an OpenCode of yours, whether the folder's own
        configuration is read; OpenCode's system configuration folder, where there is one, as a problem whatever it
        holds. Nothing is run and nothing is asked over the network. Never raises."""
        out = super().status()
        if out.get("applies") is False or not out.get("valid", True):
            return out
        build, ripgrep = self.build(), self.ripgrep()
        if build is not None and ripgrep is not None:
            out["pinned"] = page.pinned(build[0], ripgrep[0])
        yours = self.yours()
        if yours:
            out["yours"] = page.yours_fact(yours)
        use = self.use_kept()
        out["project"] = "read" if use is not None and use.options.get("project") == "read" else "skipped"
        found = self.system_configuration()
        if found:
            said = page.system_problem(found, self.system_held(found))
            out["problem"] = "; ".join(p for p in (str(out.get("problem") or ""), said) if p)
        return out

    def api_facts(self) -> dict:
        """What it holds of its APIs, asking nothing: the install, what it is started against, this system's two
        files."""
        try:
            have, use, build, ripgrep = self.installed(), self.use_kept(), self.build(), self.ripgrep()
        except Exception:  # noqa: BLE001 - what it holds is extra: its page is drawn without it
            return {}
        return {
            OPENCODE: {"Installed": f"{have.version} in {have.path}" if have is not None else "not installed",
                       "Started against": f"{use.server}: {use.model}" if use is not None else "nothing yet"},
            DOWNLOADS: {"This system's build": build[0] if build is not None else "none pinned",
                        "ripgrep": ripgrep[0] if ripgrep is not None else "none pinned"},
        }


MACHINE = OpenCodePlugin()
