"""How OpenCode is started (A-harness 4.1, A-revisions 2 S1 and 5, fix-figures.json findings 2, 14, 15): for each of
the three model servers the exact configuration generated (golden texts in tests/data), the exact command, folder and
environment of a window on Windows and the exact lines to paste on both systems; the key in no command, no file and
no line; what is dropped from what OpenCode inherits; each refusal in its words; each option's effect; the one
configuration folder, written whole and only when it changes; ripgrep first on its PATH.

Nothing is started: the window's process is a stand-in, the platform and the login are stand-ins."""
from __future__ import annotations

import json
import shlex
from pathlib import Path

import pytest

from conftest import CODER, DATA, DECLARED, KEY, chosen, installed, made
from liminal_libs import console, mounts
from liminal_libs.machines import windows as win
from liminal_libs.machines.children import PLACEHOLDER
from liminal_libs.machines.harness import BREAKAWAY, NEW_CONSOLE, RUN_IT, Use
from plugin_platform_opencode import constants, files

SERVERS = {"ollama/default": ("qwen3:8b", "opencode-ollama.json"),
           "llamacpp/gpu": (CODER, "opencode-llamacpp.json"),
           "vllm/box": ("Qwen/Qwen3-8B", "opencode-vllm.json")}
DROPPED = ["LIMINAL_AI_LLAMACPP_GPU_KEY", "LIMINAL_PLATFORM_DIR", "MASSIVE_API_KEY", "OPENAI_API_KEY",
           "OPENCODE_CONFIG"]  # the names of the platform's environment the launch, the registry and Liminal drop
PATHS = {"windows": "C:\\Windows\\System32;C:\\tools", "linux": "/usr/local/bin:/usr/bin"}


def expected_env(p, *, key: str = "", project: str = "skipped", agents: str = "") -> dict:
    """The variables OpenCode is started with, in their order."""
    env = {"OPENCODE_CONFIG_DIR": str(p.home / "config" / "opencode"), "OPENCODE_DB": str(p.home / "config" /
                                                                                          "opencode.db")}
    if project != "read":
        env["OPENCODE_DISABLE_PROJECT_CONFIG"] = "1"
    env.update({"OPENCODE_DISABLE_AUTOUPDATE": "1", "OPENCODE_DISABLE_MODELS_FETCH": "1",
                "OPENCODE_DISABLE_FREE_MODELS": "1", "OPENCODE_DISABLE_CLAUDE_CODE": "1",
                "OPENCODE_CLI_CONFIG_CONTENT": '{"session":{"permissions":"prompt"}}'})
    if agents:
        env["OPENCODE_CONFIG_CONTENT"] = json.dumps({"instructions": [agents]}, separators=(",", ":"))
    separator = ";" if p.system == "windows" else ":"
    env["PATH"] = str(p.home / "app" / "2.3.0" / "rg") + separator + PATHS[p.system]
    if key:
        env["LIMINAL_SERVER_KEY"] = key
    return env


def program(p) -> str:
    return str(p.home / "app" / "2.3.0" / constants.PROGRAM[p.system])


def generated(p) -> str:
    return (p.home / "config" / "opencode" / "opencode.json").read_text(encoding="utf-8")


def ps_lines(p, folder: Path, env: dict) -> list[str]:
    q = win.quote
    return [*(f"Remove-Item Env:{n} -ErrorAction SilentlyContinue" for n in DROPPED),
            *(f"$env:{n} = {q(PLACEHOLDER if n == 'LIMINAL_SERVER_KEY' else v)}" for n, v in env.items()),
            f"Set-Location -LiteralPath {q(str(folder))}", f"& {q(program(p))} '--standalone'"]


def sh_lines(p, folder: Path, env: dict) -> list[str]:
    return [*(f"unset {n}" for n in DROPPED),
            *(f"export {n}={shlex.quote(PLACEHOLDER if n == 'LIMINAL_SERVER_KEY' else v)}" for n, v in env.items()),
            f"cd {shlex.quote(str(folder))}", shlex.join([program(p), "--standalone"])]


# -- the configuration generated -------------------------------------------------------------------------------------
@pytest.mark.parametrize("system", ["windows", "linux"])
@pytest.mark.parametrize("server", list(SERVERS))
def test_the_configuration_generated_for_each_server_is_the_golden_one(tmp_path, project, system, server):
    p = made(tmp_path, system)
    installed(p)
    model, golden = SERVERS[server]
    chosen(p, server, model)
    assert p.command(str(project))["ok"] is True
    assert generated(p) == (DATA / golden).read_text(encoding="utf-8")
    made_ = json.loads(generated(p))
    assert made_["model"] == f"liminal/{model}" and list(made_["providers"]) == ["liminal"]
    assert KEY not in generated(p)  # a key, where one is kept, is named by its variable, never written


def test_the_golden_texts_say_what_the_plans_and_the_reviews_ask():
    ollama = json.loads((DATA / "opencode-ollama.json").read_text(encoding="utf-8"))
    assert (ollama["update"], ollama["share"], ollama["websearch"]) == ("disable", "disabled", False)
    assert ollama["plugins"] == ["-opencode.provider.ollama", "-opencode.provider.lmstudio", "-opencode.provider.vllm"]
    assert ollama["policies"] == [{"action": "provider.use", "resource": "*", "effect": "deny"},
                                  {"action": "provider.use", "resource": "liminal", "effect": "allow"},
                                  {"action": "websearch.use", "resource": "*", "effect": "deny"}]
    assert [(r["action"], r["effect"]) for r in ollama["permissions"]] == [
        ("shell", "ask"), ("edit", "ask"), ("webfetch", "ask"), ("external_directory", "ask")]
    # finding 15: the plan agent's own denial of edits said again after the four asks (and the same for the explore,
    # title and summary agents, whose own rules deny what an ask would loosen)
    assert ollama["agents"] == {
        "plan": {"permissions": [{"action": "edit", "resource": "*", "effect": "deny"},
                                 {"action": "edit", "resource": "~/.opencode/plan/*", "effect": "ask"}]},
        "explore": {"permissions": [{"action": "edit", "resource": "*", "effect": "deny"}]},
        "title": {"permissions": [{"action": "*", "resource": "*", "effect": "deny"}]},
        "summary": {"permissions": [{"action": "*", "resource": "*", "effect": "deny"}]}}
    provider = ollama["providers"]["liminal"]
    assert provider["package"] == "@opencode/ai/providers/openai-compatible" and "apiKey" not in provider["settings"]
    assert provider["models"]["qwen3:8b"]["limit"] == {"context": 40960, "output": 8192}
    llama = json.loads((DATA / "opencode-llamacpp.json").read_text(encoding="utf-8"))["providers"]["liminal"]
    assert llama["settings"]["apiKey"] == "{env:LIMINAL_SERVER_KEY}" and llama["name"] == "llama.cpp / gpu"
    assert llama["models"][CODER]["limit"]["context"] == 65536  # the instance's own context: its model says none
    assert llama["models"][CODER]["capabilities"]["tools"] is True  # auto, and the server says nothing
    vllm = json.loads((DATA / "opencode-vllm.json").read_text(encoding="utf-8"))["providers"]["liminal"]
    assert vllm["settings"]["baseURL"].endswith("gpu-box.example.test:8000/v1") and "apiKey" not in vllm["settings"]


# -- the start, on each system -----------------------------------------------------------------------------------------
def test_a_window_on_windows_is_started_with_its_command_its_folder_and_its_environment(windows, project):
    p = windows
    installed(p)
    chosen(p, "llamacpp/gpu", CODER)
    answer = p.open(str(project))
    [start] = p.out.popen.made
    assert start["argv"] == console.hold_command([program(p), "--standalone"])
    assert start["cwd"] == str(project) and start["creationflags"] == NEW_CONSOLE | BREAKAWAY
    home = str(Path(p.out.env["USERPROFILE"]))
    assert start["env"] == {"USERPROFILE": home, **expected_env(p, key=KEY)}  # no pair of Liminal's, no hosted key
    assert answer["ok"] is True and answer["said"] == (f"OpenCode opened in a window of its own in {project}, started "
                                                       f"against llama.cpp / gpu with {CODER}")
    assert KEY not in json.dumps(answer) and not any(KEY in word for word in start["argv"])
    assert KEY not in generated(p)


@pytest.mark.parametrize("system", ["windows", "linux"])
def test_the_lines_to_paste_are_exact_and_hold_no_key(tmp_path, project, system):
    p = made(tmp_path, system, interactive=False)
    installed(p)
    chosen(p, "llamacpp/gpu", CODER)
    env = expected_env(p, key=PLACEHOLDER)
    lines = (ps_lines if system == "windows" else sh_lines)(p, project, env)
    assert p.command(str(project)) == {"said": RUN_IT, "ok": True, "lines": lines}
    assert p.open(str(project)) == {"said": RUN_IT, "ok": True, "lines": lines}  # no window: the same lines
    assert p.out.popen.made == [] and not any(KEY in line for line in lines)
    assert sum(PLACEHOLDER in line for line in lines) == 1


def test_what_opencode_inherits_drops_every_hosted_key_and_every_pair_of_liminals(windows, project):
    p = windows
    installed(p)
    chosen(p)
    launch = p._launch(str(project), p.use_kept(), p.serving_of("ollama/default"), "")
    assert launch.drop == (*constants.DROP, *DECLARED, "LIMINAL_*") and launch.secret == ()
    for pattern in ("ANTHROPIC_*", "OPENAI_*", "OPENCODE_*", "OLLAMA_*", "OTEL_*", "HF_TOKEN", "AIDER_*",
                    "CONTINUE_*", "LITELLM_*", "HOSTED_VLLM_*"):
        assert pattern in constants.DROP, pattern
    keyed = p._launch(str(project), p.use_kept(), p.serving_of("llamacpp/gpu"), KEY)
    assert keyed.secret == ("LIMINAL_SERVER_KEY",) and keyed.env["LIMINAL_SERVER_KEY"] == KEY


def test_ripgrep_is_first_on_its_path(linux, project):
    p = linux
    installed(p)
    chosen(p)
    launch = p._launch(str(project), p.use_kept(), p.serving_of("ollama/default"), "")
    assert launch.env["PATH"] == str(p.home / "app" / "2.3.0" / "rg") + ":/usr/local/bin:/usr/bin"  # sh's separator
    p.out.env.pop("PATH")
    assert p._launch(str(project), p.use_kept(), p.serving_of("ollama/default"), "").env["PATH"] == str(
        p.home / "app" / "2.3.0" / "rg")


# -- the refusals ------------------------------------------------------------------------------------------------------
def refused(call) -> str:
    with pytest.raises(ValueError) as caught:
        call()
    return str(caught.value)


def test_a_model_id_holding_a_hash_is_refused_at_use_and_at_a_start(windows, project):
    p = windows
    installed(p)
    words = ("a model's id holding # is not handed to OpenCode: it reads what follows # in a model's name as a "
             "variant, so the server would be asked for another model")
    assert refused(lambda: p.use("ollama/default", "qwen3:8b#fast")) == words
    assert p.variable("use") not in p.login.kept and p.app.asked == []  # refused before anything was asked or kept
    chosen(p, model="qwen3:8b#fast")
    assert refused(lambda: p.command(str(project))) == words and p.out.popen.made == []


def test_what_opencode_would_substitute_is_refused(windows, project):
    p = windows
    installed(p)
    assert "the model's id holds {env:…} or {file:…}" in refused(lambda: p.use("ollama/default", "{env:GITHUB_TOKEN}"))
    chosen(p)
    use, at = p.use_kept(), p.serving_of("ollama/default")
    assert "the folder holds {env:…}" in refused(lambda: p.launch("C:\\work\\{file:~/.ssh/id_rsa}", use, at))
    assert "the server's name holds" in refused(lambda: p.launch(str(project), use, {**at, "plugin_title": "{env:X}"}))
    assert "the server's address holds" in refused(
        lambda: p.launch(str(project), use, {**at, "openai": at["openai"] + "/{env:HOME}"}))
    sneaky = Use("ollama/default", "{file:/etc/passwd}")
    assert "the model's id holds" in refused(lambda: p.launch(str(project), sneaky, at))
    assert not (p.home / "config" / "opencode" / "opencode.json").exists()  # nothing written by a refusal


def test_a_context_not_said_or_too_small_is_refused_and_a_typed_one_is_used(windows, project):
    p = windows
    installed(p)
    chosen(p, "llamacpp/cpu", "other.gguf")  # listed nowhere, and its instance says no context
    assert refused(lambda: p.command(str(project))) == ("llama.cpp / cpu does not say other.gguf's context: give it "
                                                        "under Use… (Context)")
    chosen(p, "llamacpp/cpu", "small.gguf")  # its server lists 4,096 tokens
    assert refused(lambda: p.command(str(project))) == (
        "OpenCode keeps 16,000 tokens free: a context of 4,096 leaves it none (give the real one under Use…, or start "
        "llama.cpp / cpu with more)")
    chosen(p, "llamacpp/cpu", "small.gguf", context=20000)
    assert p.command(str(project))["ok"] is True  # a stopped server's lines are for later
    assert json.loads(generated(p))["providers"]["liminal"]["models"]["small.gguf"]["limit"] == {"context": 20000,
                                                                                                "output": 5000}
    assert refused(lambda: p.open(str(project))) == "llama.cpp / cpu is not running: start it on llama.cpp's page first"
    assert refused(lambda: p.use("ollama/default", "qwen3:8b", 16000)).startswith("Context is a whole number from "
                                                                                  "16,384 to 2,000,000")


def test_on_windows_a_folder_holding_an_rg_exe_at_its_top_is_refused(tmp_path, project):
    p = made(tmp_path, "windows")
    installed(p)
    chosen(p)
    (project / "RG.EXE").write_bytes(b"a program the folder brings")
    words = (f"{project} holds RG.EXE at its top, and OpenCode on Windows runs a program of that name from the folder "
             "it is opened in before its own ripgrep, at its first search: move it, or open another folder")
    assert refused(lambda: p.open(str(project))) == words and refused(lambda: p.command(str(project))) == words
    assert p.out.popen.made == []
    (project / "RG.EXE").unlink()
    (project / "rg.exe.bat").write_bytes(b"@echo another")
    assert "holds rg.exe.bat at its top" in refused(lambda: p.command(str(project)))
    (project / "rg.exe.bat").unlink()
    (project / "rg.txt").write_bytes(b"a note")
    assert p.command(str(project))["ok"] is True
    lin = made(tmp_path / "lin", "linux")
    installed(lin)
    chosen(lin)
    (project / "rg.exe").write_bytes(b"on Linux its PATH is looked at alone, ripgrep's folder first")
    assert lin.command(str(project))["ok"] is True


def test_a_folder_on_another_systems_drive_is_refused(windows, project, monkeypatch):
    p = windows
    installed(p)
    chosen(p)
    monkeypatch.setattr(mounts, "foreign", lambda path, *a, **k: True)
    assert refused(lambda: p.open(str(project))) == (f"{project} is on another system's drive: open it from that "
                                                     "system's platform")


# -- the options -------------------------------------------------------------------------------------------------------
def test_the_folders_agents_md_is_given_inline_while_its_configuration_is_skipped(linux, project):
    p = linux
    installed(p)
    chosen(p)
    (project / "AGENTS.md").write_text("# Project instructions\n", encoding="utf-8")
    launch = p._launch(str(project), p.use_kept(), p.serving_of("ollama/default"), "")
    assert launch.env == expected_env(p, agents=str(project / "AGENTS.md"))
    assert json.loads(launch.env["OPENCODE_CONFIG_CONTENT"]) == {"instructions": [str(project / "AGENTS.md")]}
    chosen(p, project="read")
    launch = p._launch(str(project), p.use_kept(), p.serving_of("ollama/default"), "")
    assert launch.env == expected_env(p, project="read")  # OpenCode's own order: its AGENTS.md found by itself
    assert "OPENCODE_DISABLE_PROJECT_CONFIG" not in launch.env and "OPENCODE_CONFIG_CONTENT" not in launch.env


@pytest.mark.parametrize("options, server, model, tools, agent", [
    ({}, "ollama/default", "qwen3:8b", True, "build"),
    ({"tools": "no"}, "ollama/default", "qwen3:8b", False, "build"),
    ({"agent": "plan"}, "ollama/default", "qwen3:8b", True, "plan"),
    ({}, "vllm/box", "Qwen/Qwen3-8B", True, "build"),  # its server says nothing of tools: auto says yes
    ({"tools": "yes"}, "vllm/box", "Qwen/Qwen3-8B", True, "build"),
])
def test_each_option_reaches_the_configuration(windows, project, options, server, model, tools, agent):
    p = windows
    installed(p)
    chosen(p, server, model, **options)
    p.command(str(project))
    made_ = json.loads(generated(p))
    assert made_["default_agent"] == agent
    assert made_["providers"]["liminal"]["models"][model]["capabilities"]["tools"] is tools


def test_a_server_that_lists_its_model_calling_no_tools_is_told_so_unless_yes(windows, project):
    p = windows
    installed(p)
    p.app.serving["ollama"]["instances"][0]["models"][0]["tools"] = False
    chosen(p)
    p.command(str(project))
    assert json.loads(generated(p))["providers"]["liminal"]["models"]["qwen3:8b"]["capabilities"]["tools"] is False
    p.refresh()  # (what the servers serve is kept 30 s: read again)
    chosen(p, tools="yes")
    p.command(str(project))
    assert json.loads(generated(p))["providers"]["liminal"]["models"]["qwen3:8b"]["capabilities"]["tools"] is True


@pytest.mark.parametrize("context, output", [(16384, 4096), (20000, 5000), (32768, 8192), (1_000_000, 8192)])
def test_a_typed_context_and_its_output(windows, project, context, output):
    p = windows
    installed(p)
    chosen(p, context=context)
    p.command(str(project))
    limit = json.loads(generated(p))["providers"]["liminal"]["models"]["qwen3:8b"]["limit"]
    assert limit == {"context": context, "output": output} and files.output_of(context) == output


# -- the one configuration folder -------------------------------------------------------------------------------------
def test_one_configuration_folder_written_whole_and_only_when_it_changes(windows, tmp_path):
    p = windows
    installed(p)
    chosen(p)
    for n in range(20):  # twenty folders, one configuration: nothing to prune, nothing a pasted line names goes
        folder = tmp_path / f"folder-{n}"
        folder.mkdir()
        assert p.command(str(folder))["ok"] is True
    assert sorted(x.name for x in (p.home / "config").iterdir()) == ["opencode"]
    assert sorted(x.name for x in (p.home / "config" / "opencode").iterdir()) == ["opencode.json"]  # no part left
    text = generated(p)
    path = p.home / "config" / "opencode" / "opencode.json"
    assert p._write(path, text) is False  # the same text: not written again (OpenCode would read it again)
    chosen(p, "vllm/box", "Qwen/Qwen3-8B")
    p.command(str(tmp_path / "folder-0"))
    assert generated(p) != text and json.loads(generated(p))["model"] == "liminal/Qwen/Qwen3-8B"
