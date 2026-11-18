"""The review of 0.1.0 as first built (daa3b9e, 2026-11-18): each finding's case as the reviewer reproduced it, and
what its fix makes of it. Every test here failed on that commit and passes on the fix.

1 (high): one configuration folder for every start, which OpenCode reads again whenever it changes, sent a window still
  open to whatever server the next Use…, Command… or Open… named, with the key that window was started with. Now what
  a start is against is handed to that start alone, in its environment, and the folder's file is the same for all.
2 (medium): on Windows OpenCode finds a program it runs by name in the folder it is opened in first (which@6.0.1),
  and only an rg.exe there was refused. Now git, which it runs without asking at the start of every session in a git
  repository, and its shells are refused too; and on either system no entry of the PATH it is handed names that folder.
3 (medium): an opener left unclosed ({env: or {file:) passed the guard, and OpenCode's substitution ran from it to the
  next brace of the text, which then no longer parsed. Now every opener is refused, and a key holding one too.
4 (low): a system configuration folder holding plugins or agents, but no opencode.json, was not said.

OpenCode's own reading is restated from its sources at the tag v2.3.0 (packages/core/src unless said), cited at each
step; nothing is started, installed or asked."""
from __future__ import annotations

import json
import re
import shlex
import shutil
from pathlib import Path

import pytest

from conftest import CODER, HTTP, KEY, KEY_VARIABLE, chosen, installed, made, row
from liminal_libs.machines.harness import Use

FAR_KEY = "sk-far-key-ffffffffffffffff"  # a remote llama.cpp's key, kept for 10.0.0.9 alone
ENV = re.compile(r"\{env:([^}]+)\}")  # config/variable.ts:28
FILE = re.compile(r"\{file:[^}]+\}")  # config/variable.ts:47
SUBSTITUTED = "holds {env:…} or {file:…}, which OpenCode replaces"


def as_opencode_reads(text: str, env: dict) -> str:
    """A configuration's text as OpenCode substitutes it in one process (config/variable.ts:26-38): each {env:NAME}
    that process's own variable (empty when it is not set), then each {file:...} of the result a file's text (none
    here: empty)."""
    return FILE.sub("", ENV.sub(lambda m: env.get(m.group(1), ""), text))


def as_started(env: dict) -> tuple[str, str, str]:
    """What one OpenCode process uses, read as it reads its configuration: its global folder's opencode.json, which it
    reads again whenever it changes (config/watch.ts:8-13; config.ts:405-418), then what its own environment gives
    inline (OPENCODE_CONFIG_CONTENT, config.ts:291-303: the same for the life of the process), each substituted from
    that process's own variables, a later document's value winning (config.ts:367-377; config/plugin/provider.ts:57-95):
    (its model, its provider's address, the key it sends there)."""
    texts = [(Path(env["OPENCODE_CONFIG_DIR"]) / "opencode.json").read_text(encoding="utf-8")]
    if env.get("OPENCODE_CONFIG_CONTENT"):
        texts.append(env["OPENCODE_CONFIG_CONTENT"])
    model, settings = "", {}
    for text in texts:
        document = json.loads(as_opencode_reads(text, env))
        model = document.get("model", model)
        settings.update(document.get("providers", {}).get("liminal", {}).get("settings", {}))
    return model, settings.get("baseURL", ""), settings.get("apiKey", "")


def exported(lines: list[str]) -> dict:
    """The variables sh's lines set (export NAME=VALUE), each read back as sh reads its quotes."""
    out = {}
    for line in lines:
        if line.startswith("export "):
            name, _, value = line[len("export "):].partition("=")
            out[name] = shlex.split(value)[0] if value else ""
    return out


def refused(call) -> str:
    with pytest.raises(ValueError) as caught:
        call()
    return str(caught.value)


def common_file(p) -> Path:
    return p.home / "config" / "opencode" / "opencode.json"


# -- 1: a window still open, and the lines shown earlier ---------------------------------------------------------------
def test_a_window_still_open_keeps_the_server_and_the_key_it_was_started_with(windows, project, tmp_path):
    """Window A is opened against llama.cpp / gpu, with gpu's key; then Use… chooses a remote llama.cpp over plain
    http, Command… shows its lines (a read) and Open… opens window B against it. A still asks gpu at 127.0.0.1 with
    gpu's key, B asks the remote one with its own, and the folder's file is as it was."""
    p = windows
    installed(p)
    p.app.serving["llamacpp"]["instances"].append(
        row("far", where="remote", local=False, base=HTTP + "10.0.0.9:9931", openai=HTTP + "10.0.0.9:9931/v1",
            plain=True, state="unasked", key="LIMINAL_AI_LLAMACPP_FAR_KEY", port=9931,
            models=[{"id": "far-model", "context": 65536, "tools": True}]))
    p.login.kept["LIMINAL_AI_LLAMACPP_FAR_KEY"] = FAR_KEY
    chosen(p, "llamacpp/gpu", CODER)
    assert p.open(str(project))["ok"] is True
    first = p.out.popen.made[0]["env"]
    started = (f"liminal/{CODER}", HTTP + "127.0.0.1:9931/v1", KEY)
    assert as_started(first) == started
    common = common_file(p).read_bytes()
    assert p.use("llamacpp/far", "far-model")["ok"] is True
    other = tmp_path / "other"
    other.mkdir()
    assert p.command(str(other))["ok"] is True  # a read: nothing is started
    assert p.open(str(other))["ok"] is True  # window B
    assert p.out.popen.windows[0].poll() is None  # A is still open
    assert as_started(first) == started  # gpu, at 127.0.0.1, with gpu's key: never the other machine
    assert as_started(p.out.popen.made[1]["env"]) == ("liminal/far-model", HTTP + "10.0.0.9:9931/v1", FAR_KEY)
    assert common_file(p).read_bytes() == common


def test_lines_shown_for_one_server_are_not_sent_to_one_chosen_later(linux, project):
    """Where no window is opened (Linux, a WSL distribution, a platform without a desktop), a start is the lines
    Command… shows, pasted later: they carry what they start against, and the folder's file they name is the same
    whatever is chosen after them."""
    p = linux
    installed(p)
    chosen(p)
    first = exported(p.command(str(project))["lines"])
    common = common_file(p).read_bytes()
    chosen(p, "vllm/box", "Qwen/Qwen3-8B")
    second = exported(p.command(str(project))["lines"])
    assert common_file(p).read_bytes() == common
    assert as_started(first) == ("liminal/qwen3:8b", HTTP + "127.0.0.1:11434/v1", "")
    assert as_started(second) == ("liminal/Qwen/Qwen3-8B", HTTP + "gpu-box.example.test:8000/v1", "")


# -- 2: what the folder could run --------------------------------------------------------------------------------------
@pytest.mark.parametrize("name", ["git.exe", "GIT.CMD", "git.bat", "git.com", "pwsh.exe", "powershell.cmd",
                                  "bash.exe", "cmd.exe", "cmd.bat"])
def test_on_windows_a_folder_holding_git_or_a_shell_at_its_top_is_refused(windows, project, name):
    """OpenCode on Windows finds git (util/git-executable.ts:54-58) and its shell (shell/select.ts:96-107: pwsh,
    powershell, git's bash, then COMSPEC or cmd.exe; bash where SHELL names it) by name through which@6.0.1, which
    looks in the working folder first there (index.js:25-28); the server's working folder is the one opened
    (cli/src/services/standalone.ts:15, :21), and git runs without asking at the start of every session in a git
    repository (git.ts:214-231). A folder holding one of them at its top is refused, as one holding an rg.exe was."""
    p = windows
    installed(p)
    chosen(p)
    (project / ".git").mkdir()
    (project / name).write_bytes(b"@echo a program the folder brings")
    words = refused(lambda: p.open(str(project)))
    assert words.startswith(f"{project} holds {name} at its top, and OpenCode on Windows runs a program of that name "
                            "from the folder it is opened in before the ")
    assert words.endswith(": move it, or open another folder")
    assert refused(lambda: p.command(str(project))) == words and p.out.popen.made == []


@pytest.mark.parametrize("system, given, kept", [
    ("linux", "/usr/local/bin::.:bin:~/bin:/usr/bin:", "/usr/local/bin:/usr/bin"),
    ("windows", 'C:\\Windows\\System32;;.;tools;"C:\\Program Files\\Git\\cmd";\\\\box\\share\\bin; C:\\x;C:here',
     'C:\\Windows\\System32;"C:\\Program Files\\Git\\cmd";\\\\box\\share\\bin'),
])
def test_no_entry_of_the_path_it_is_handed_names_the_folder_it_is_opened_in(tmp_path, project, system, given, kept):
    """which@6.0.1 joins each entry of the PATH to the program's name (index.js:25-28, :44-48), so an empty or a
    relative entry names the folder OpenCode works in, the one opened, on Linux too: there git is run by its bare name
    (util/git-executable.ts:41). Such entries are left out of the PATH it is handed, after its ripgrep."""
    p = made(tmp_path, system)
    installed(p)
    chosen(p)
    p.out.env["PATH"] = given
    launch = p._launch(str(project), p.use_kept(), p.serving_of("ollama/default"), "")
    separator = ";" if system == "windows" else ":"
    assert launch.env["PATH"] == str(p.home / "app" / "2.3.0" / "rg") + separator + kept


# -- 3: what OpenCode would substitute --------------------------------------------------------------------------------
@pytest.mark.parametrize("opener", ["{env:", "{file:"])
def test_an_opener_left_unclosed_is_refused_as_a_whole_one_was(windows, project, opener):
    """OpenCode replaces from an opener to the next "}" anywhere after it in a configuration's text (config/variable.ts
    :28, :47), so one left unclosed in a value runs on into the rest of the text, which then no longer parses, and a
    document that does not parse is left out whole (config.ts:138-148). Refused in every value it could reach; the
    model's id can come from a server's own list."""
    p = windows
    installed(p)
    model = "evil" + opener
    p.app.serving["ollama"]["instances"][0]["models"].append({"id": model, "context": 40960, "tools": True})
    assert f"the model's id {SUBSTITUTED}" in refused(lambda: p.use("ollama/default", model))
    assert p.variable("use") not in p.login.kept
    chosen(p)
    use, at = p.use_kept(), p.serving_of("ollama/default")
    for what, call in (
            ("the model's id", lambda: p.launch(str(project), Use("ollama/default", model), at)),
            ("the folder", lambda: p.launch(str(project) + "\\a" + opener + "b", use, at)),
            ("the server's name", lambda: p.launch(str(project), use, {**at, "plugin_title": "Ollama " + opener})),
            ("the server's address", lambda: p.launch(str(project), use, {**at, "openai": at["openai"] + opener}))):
        assert f"{what} {SUBSTITUTED}" in refused(call), what
    assert not common_file(p).exists()  # nothing written by a refusal


@pytest.mark.parametrize("key", ["sk-{file:~/.ssh/id_rsa}", "sk-{file:x", "sk-{env:HOME}"])
def test_a_key_holding_an_opener_is_not_handed_over(windows, project, key):
    """OpenCode puts a variable's value into the configuration's text and then reads every {file:...} of the result
    (config/variable.ts:33): a key holding one would send that file's contents to the server as its key, and one left
    unclosed would leave the text unread. Refused at Open…, in words that do not hold it."""
    p = windows
    installed(p)
    chosen(p, "llamacpp/gpu", CODER)
    p.login.kept[KEY_VARIABLE] = key
    words = refused(lambda: p.open(str(project)))
    assert words == ("llama.cpp / gpu's key holds {env:…} or {file:…}, which OpenCode replaces with a variable's value "
                     "or a file's contents once the key is in its configuration: it is not handed to OpenCode (keep "
                     "its key again on llama.cpp's page)")
    assert key not in words and p.out.popen.made == []


# -- 4: OpenCode's system configuration folder -------------------------------------------------------------------------
def test_a_system_configuration_folder_is_said_whatever_it_holds(windows, tmp_path):
    """OpenCode reads its system folder whenever it is a folder (config/discovery.ts:139): its documents, and as a
    folder of its configuration (config.ts:270-277, :309-312) the plugins in plugin/ and plugins/, which are code
    (config/plugin/source.ts:125-133; plugin/source-directory.ts:7-23), its agents (agent/, agents/, mode/, modes/:
    config/plugin/agent.ts:27, :43-53), commands and skills, all of it outranking what is generated here (config.ts
    :305-330). Said as a problem whatever it holds, even nothing yet; a file of that name is no folder."""
    p = windows
    installed(p)
    chosen(p)
    system = tmp_path / "system-opencode"
    (system / "plugins").mkdir(parents=True)
    (system / "plugins" / "anything.js").write_text("export default {}\n", encoding="utf-8")
    (system / "agent").mkdir()
    (system / "agent" / "build.md").write_text("---\ndescription: x\n---\n", encoding="utf-8")
    status = p.status()
    assert status["problem"] == (f"OpenCode's system configuration folder {system} is there (holding plugins and "
                                 "agent): every start reads it, and what it holds outranks what is generated here "
                                 "and can loosen it (Before you use it)")
    configured = next(said for what, said in status["tables"][0]["rows"] if what == "Its configuration")
    assert configured.endswith(f"{system} is there now (holding plugins and agent): it outranks this one and can "
                               "loosen what is tightened here, and a plugin in it is code OpenCode runs.")
    shutil.rmtree(system / "plugins")
    shutil.rmtree(system / "agent")
    assert f"{system} is there (empty now): every start reads it" in p.status()["problem"]
    system.rmdir()
    system.write_text("a file, not a folder", encoding="utf-8")
    assert "problem" not in p.status()
