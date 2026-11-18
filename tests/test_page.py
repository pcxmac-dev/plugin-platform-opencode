"""Its Main (A-harness 4.0, 4.1; A-revisions 2 S1 and 5): a status that runs nothing and asks nothing over the network,
Before you use it for each model server (its key, plain http, the model's tools and context where they apply, an
OpenCode of yours, OpenCode's system configuration), Open…'s confirmation ending in what OpenCode must say before each
start, its facts, and its API facts asking nothing."""
from __future__ import annotations

import pytest

from conftest import CODER, chosen, installed, made, never
from plugin_platform_opencode import page


def table(status: dict, title: str) -> dict:
    return next(t for t in status["tables"] if t["title"] == title)


def rows(status: dict) -> dict:
    return {what: said for what, said in table(status, "Before you use it")["rows"]}


def form(status: dict, form_id: str) -> dict:
    return next(f for f in status["forms"] if f["id"] == form_id)


@pytest.mark.parametrize("system", ["windows", "linux"])
def test_main_runs_nothing_and_asks_nothing_over_the_network(tmp_path, system):
    p = made(tmp_path, system)
    installed(p)
    chosen(p, "llamacpp/gpu", CODER)
    p.out.popen = never("a window")  # the opener, the streamer, the runner, a port and an instance refuse already
    status = p.status()
    assert status["valid"] is True and status["summary"] == "OpenCode 2.3.0" and "problem" not in status
    assert [t["title"] for t in status["tables"]] == ["Before you use it", "Model servers"]
    assert status["uses"] == f"llama.cpp / gpu: {CODER}"
    assert [a for _, a, _ in p.app.asked] == ["serving", "serving", "serving"]  # its model servers, through the app
    assert p.status() == status and len(p.app.asked) == 3  # drawn again: what they serve is kept


def test_before_you_use_it_for_ollama_found_here(windows):
    p = windows
    installed(p)
    chosen(p)
    said = rows(p.status())
    assert list(said) == ["It acts as you", "The folder's own configuration", "Local only", "Its searches",
                          "Programs in the folder", "A server of its own", "The model",
                          "What it shares with an OpenCode of yours", "Its configuration"]
    assert said["It acts as you"] == page.SANDBOX and "does not sandbox its agent" in said["It acts as you"]
    assert "Allow always is kept for the folder's project" in said["It acts as you"]  # finding 15
    assert said["The folder's own configuration"] == page.SKIPPED
    assert said["Local only"].startswith("Only Ollama / default can be used: every other provider is denied by policy")
    assert "models.opencode.ai" in said["Local only"] and "its /update) still asks opencode.ai" in said["Local only"]
    assert "this copy brings ripgrep 15.1.0 with it, first on its PATH, so it fetches none" in said["Its searches"]
    programs = said["Programs in the folder"]  # the review's finding 2: what a folder could bring on Windows
    assert programs == page.PROGRAMS and programs.endswith("is not opened from here.")
    for name in ("rg.exe", "git", "pwsh", "powershell", "bash", "cmd", "without asking"):
        assert name in programs, name
    assert said["A server of its own"] == page.SERVER and "127.0.0.1" in said["A server of its own"]
    assert said["The model"] == (f"{page.MODEL} It is told 40,960 tokens of context (as Ollama / default says it) "
                                 "and 8,192 of output.")
    shared = said["What it shares with an OpenCode of yours"]  # finding 14: what is shared, said as it is
    assert "~/.cache/opencode" in shared and "~/.agents/skills, which no switch turns off" in shared
    assert "Claude Code's skills (~/.claude/skills) are not read" in shared and "never meet" not in shared
    assert str(p.home / "config" / "opencode") in said["Its configuration"]
    assert "%ProgramData%\\opencode" in said["Its configuration"]
    # the review's finding 1: what a later choice does to a window still open, said as it now is
    assert ("a later Use…, Command… or Open… changes neither the server a window still open asks nor where its key "
            "goes") in said["Its configuration"] and "follows a new choice" not in said["Its configuration"]


def test_before_you_use_it_for_a_keyed_llama_cpp_and_a_remote_vllm(linux):
    p = linux
    installed(p)
    chosen(p, "llamacpp/gpu", CODER)
    said = rows(p.status())
    assert said["Its key"] == page.KEYED.format(server="llama.cpp / gpu")
    assert "LIMINAL_SERVER_KEY" in said["Its key"] and "Plain http" not in said
    assert said["The model's tools"].startswith(f"llama.cpp / gpu does not say whether {CODER} calls tools")
    assert "vLLM" not in said["The model's tools"]
    assert said["The model"].endswith("It is told 65,536 tokens of context (as llama.cpp / gpu says it) and 8,192 of "
                                      "output.")
    assert "Programs in the folder" not in said  # (Linux: its PATH alone, no entry of it naming the folder)
    chosen(p, "vllm/box", "Qwen/Qwen3-8B")
    said = rows(p.status())
    assert said["Plain http"] == ("vLLM / box is asked over plain http on another machine: prompts and code can be "
                                  "read on the way.")
    assert "--enable-auto-tool-choice and a --tool-call-parser" in said["The model's tools"]
    assert "Its key" not in said and "/etc/opencode" in said["Its configuration"]


def test_the_models_context_is_said_with_the_servers_own_word(windows):
    p = windows
    installed(p)
    chosen(p, context=65536)
    said = rows(p.status())["The model"]
    assert ("It is told 65,536 tokens of context (given under Use…) and 8,192 of output. You gave 65,536 under Use…, "
            "and Ollama / default says qwen3:8b has 40,960 there: OpenCode would fill more than the server "
            "holds.") in said  # A-revisions M6, both numbers
    chosen(p, "llamacpp/cpu", "small.gguf")
    assert "a context of 4,096 leaves it none" in rows(p.status())["The model"]
    chosen(p, "llamacpp/cpu", "other.gguf")
    assert "does not say other.gguf's context: give it under Use… (Context) first." in rows(p.status())["The model"]


def test_the_models_tools_by_what_is_listed_and_chosen(windows):
    p = windows
    installed(p)
    chosen(p, tools="no")
    assert rows(p.status())["The model's tools"].startswith("OpenCode is told qwen3:8b calls no tools (Tools: no")
    chosen(p)
    assert "The model's tools" not in rows(p.status())  # listed as calling tools: nothing to say
    p.app.serving["ollama"]["instances"][0]["models"][0]["tools"] = False
    p.refresh()
    assert rows(p.status())["The model's tools"].startswith(
        "Ollama / default lists qwen3:8b as calling no tools, and OpenCode is told so")


def test_before_a_choice_it_says_what_holds_for_any(windows):
    said = rows(windows.status())
    assert said["Local only"].startswith("Only the model server you choose (Use…) can be used")
    assert said["The model"] == page.MODEL and "The model's tools" not in said and "Its key" not in said


def test_opens_confirmation_ends_in_what_opencode_must_say_before_each_start(windows, tmp_path):
    p = windows
    installed(p)
    chosen(p)
    words = form(p.status(), "ai-open")["confirm"]["words"]
    assert words.startswith("A terminal window opens there with OpenCode started against Ollama / default. Closing it "
                            "ends it. OpenCode acts with your rights and is not sandboxed")
    assert words.endswith(page.open_words(False).strip())
    assert ("It starts a private OpenCode server on a free port of this machine's 127.0.0.1, behind a generated "
            "password, which ends with it.") in words  # A-revisions 5, B1
    assert words.endswith("The folder's own opencode.json and .opencode folder are not read.")
    chosen(p, project="read")
    assert form(p.status(), "ai-open")["confirm"]["words"].endswith(
        "The folder's own opencode.json and .opencode folder are read, and can loosen what is asked here.")
    lines = made(tmp_path / "lines", "windows", interactive=False)
    installed(lines)
    chosen(lines)
    assert form(lines.status(), "ai-open")["confirm"]["words"].startswith(
        "No window can be opened from here: the command is shown, to run in a terminal of yours. OpenCode acts")


def test_its_facts_and_its_problem(windows, tmp_path):
    p = windows
    installed(p)
    chosen(p, project="read")
    status = p.status()
    assert status["pinned"] == ("2.3.0 (opencode-windows-x64.zip), with ripgrep 15.1.0 "
                                "(ripgrep-15.1.0-x86_64-pc-windows-msvc.zip)")
    assert status["project"] == "read" and "yours" not in status and "problem" not in status
    system = tmp_path / "system-opencode"  # OpenCode's system configuration, outranking every other
    system.mkdir()
    (system / "opencode.json").write_text("{}", encoding="utf-8")
    status = p.status()
    assert status["problem"] == (f"OpenCode's system configuration folder {system} is there (holding opencode.json): "
                                 "every start reads it, and what it holds outranks what is generated here and can "
                                 "loosen it (Before you use it)")
    assert rows(status)["Its configuration"].endswith(f"{system} is there now (holding opencode.json): it outranks "
                                                      "this one and can loosen what is tightened here, and a plugin in "
                                                      "it is code OpenCode runs.")
    assert status["valid"] is True  # valid all the same (A.2)
    for name in ("opencode.jsonc", "plugin", "agents", "mode", "commands", "skills"):
        (system / name).mkdir()
    assert p.system_held(str(system)) == ("opencode.json", "opencode.jsonc", "plugin", "agents", "mode", "commands",
                                          "skills")  # each of what OpenCode reads there, in its order


def test_its_api_facts_ask_nothing(windows):
    p = windows
    assert p.api_facts() == {"OpenCode": {"Installed": "not installed", "Started against": "nothing yet"},
                             "Downloads": {"This system's build": "opencode-windows-x64.zip",
                                           "ripgrep": "ripgrep-15.1.0-x86_64-pc-windows-msvc.zip"}}
    folder = installed(p)
    chosen(p, "llamacpp/gpu", CODER)
    facts = p.api_facts()
    assert facts["OpenCode"] == {"Installed": f"2.3.0 in {folder / 'opencode.exe'}",
                                 "Started against": f"llamacpp/gpu: {CODER}"}
    assert p.app.asked == []  # nothing asked of the model servers for it


def test_a_processor_that_cannot_be_named_has_no_build_and_the_page_says_so(windows):
    p = windows
    p._machine = lambda: (_ for _ in ()).throw(RuntimeError("no word"))  # (a machine that cannot be named)
    status = p.status()
    assert status["valid"] is True and status["installed"].startswith("not installed: OpenCode 2.3.0 has no build for "
                                                                      "this processor on Windows")
