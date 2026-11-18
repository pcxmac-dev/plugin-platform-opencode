"""What the OpenCode plugin says on its page: constants and pure functions, nothing read, run or asked here.

`rows(...)` is the table "Before you use it" (what OpenCode does that a user should know before a start, each in a
row of its own), `open_words(...)` the sentences Open…'s confirmation ends with (A-revisions 5, B1: the private server
of each start, said before each start), and the rest the words of a fact, a refusal or the install."""
from __future__ import annotations

from .constants import FEWEST, OUTPUT, PIN, RIPGREP

TABLE = "Before you use it"
COLUMNS = [{"title": "What"}, {"title": "Said"}]
CHECKED = "Both archives are checked against the sha256 pinned in this plugin."
HASH = ("a model's id holding # is not handed to OpenCode: it reads what follows # in a model's name as a variant, so "
        "the server would be asked for another model")
NO_SERVER = "the model server you choose (Use…)"
SANDBOX = ("OpenCode's maker does not sandbox its agent: what you allow runs with your rights. Started from here it "
           "asks before a shell command, an edit, a web fetch and anything outside the folder; out of the box it asks "
           "for none of these. An answer of Allow always is kept for the folder's project, in this copy's database, "
           "and that ask is not made there again.")
SKIPPED = ("Skipped: the folder's opencode.json and .opencode folder are not read and its plugins, which are code, are "
           "not loaded; its AGENTS.md is still given to the model. Read (under Use…): OpenCode's own order applies, "
           "and the folder's own permissions then come after these and can loosen them.")
READ = ("Read (chosen under Use…): the folder's opencode.json and .opencode folder are read in OpenCode's own order "
        "and its plugins, which are code, are loaded; its permissions come after these and can loosen them, while "
        "its policies cannot lift the denial of every other provider and of web search.")
LOCAL = ("Only {server} can be used: every other provider is denied by policy, and OpenCode's own look for Ollama, LM "
         "Studio and vLLM on this machine's ports is off. The free hosted models, the fetch of its model catalogue "
         "(models.opencode.ai), web search and the automatic update check are off; an update you look for by hand "
         "(its /update) still asks opencode.ai. Sharing no longer exists. Its maker's pages name no telemetry and no "
         "switch for one; its logs and traces leave only for an OTEL_EXPORTER_OTLP_ENDPOINT, and no OTEL_* variable "
         "of yours reaches it.")
SEARCHES = ("Its grep and glob tools, and its file finding (on Windows, and on Linux outside a git repository), run "
            "ripgrep, which OpenCode would download from github.com by itself at its first search: this copy brings "
            f"ripgrep {RIPGREP} with it, first on its PATH, so it fetches none.")
PROGRAMS = ("On Windows OpenCode looks for a program it runs by name in the folder it is opened in before its PATH: "
            "rg.exe for its searches, git, which it runs without asking at the start of every session in a git "
            "repository, and its shell (pwsh, powershell, bash, cmd) for each shell command. A folder holding one of "
            "them at its top, with an ending Windows runs (.exe, .cmd, .bat, .com, or another PATHEXT names), is not "
            "opened from here.")
SERVER = ("Each start runs a private OpenCode server on a free port of this machine's 127.0.0.1, behind a generated "
          "password, which ends with it. The shared background service is never started from here.")
MODEL = "It needs a model that calls tools and a context it is told correctly: under 32,000 tokens leaves little room."
SHARED = ("This copy has its own program, configuration folder ({config}) and database. With any OpenCode of yours it "
          "shares the cache, data and state folders in your home (~/.cache/opencode, ~/.local/share/opencode with its "
          "log, ~/.local/state/opencode) and the plan agent's ~/.opencode/plan, and it reads the skills in "
          "~/.agents/skills, which no switch turns off; Claude Code's skills (~/.claude/skills) are not read.")
CONFIGURED = ("Generated in {config}: what every start shares (its asks, its policies, its switches), the same for "
              "each, so a window still open never finds it changed. What a start is against (the server's address, "
              "the model, the agent) is handed to that start alone, in its environment, from what Use… keeps then: a "
              "later Use…, Command… or Open… changes neither the server a window still open asks nor where its key "
              "goes. OpenCode's system configuration folder ({system}), where there is one, outranks both.")
PLAIN = "{server} is asked over plain http on another machine: prompts and code can be read on the way."
KEYED = ("{server}'s key reaches OpenCode in its environment alone (LIMINAL_SERVER_KEY), never in a file or on its "
         "command line; a shell command its agent runs could read it there.")
SYSTEMS = {"windows": "%ProgramData%\\opencode", "linux": "/etc/opencode"}


def row(what: str, said: str) -> list[str]:
    return [what, said]


def context_words(server: str, model: str, *, typed: int | None, known: int | None, used: int | None) -> str:
    """What OpenCode is told of the model's context, in words, after MODEL: the context it is given and where it comes
    from, or why it cannot be started; the server's own word beside a larger one typed under Use… (A-revisions M6)."""
    if used is None:
        return f"{server} does not say {model}'s context: give it under Use… (Context) first."
    if used < FEWEST:
        return (f"OpenCode keeps 16,000 tokens free, and a context of {used:,} leaves it none: give the real one under "
                f"Use…, or start {server} with more.")
    whence = "given under Use…" if typed else f"as {server} says it"
    said = f"It is told {used:,} tokens of context ({whence}) and {min(OUTPUT, used // 4):,} of output."
    if typed and known and typed > known:
        said += (f" You gave {typed:,} under Use…, and {server} says {model} has {known:,} there: OpenCode would fill "
                 "more than the server holds.")
    return said


def tools_words(server: str, model: str, *, listed: bool | None, option: str, native: str) -> str:
    """Why the model may not act as OpenCode's agent, in words ("": nothing to say): what its server lists of its
    tools (`listed`: True, False or None for not said), what Use… chose (`option`: auto, yes or no) and so what
    OpenCode is told."""
    vllm = (" (vLLM's server calls tools only with --enable-auto-tool-choice and a --tool-call-parser: its plugin's "
            "settings)") if native == "vllm" else ""
    if option == "no":
        return (f"OpenCode is told {model} calls no tools (Tools: no, under Use…): its agent can answer but cannot "
                "act.")
    if listed is True:
        return ""
    if option == "yes":
        return (f"{model} is not listed as calling tools on {server}, and OpenCode is told it does (Tools: yes, "
                f"under Use…): its agent cannot act if it does not{vllm}.")
    if listed is False:
        return (f"{server} lists {model} as calling no tools, and OpenCode is told so: its agent cannot act without "
                f"them{vllm}. Tools: yes, under Use…, tells it otherwise.")
    return (f"{server} does not say whether {model} calls tools: OpenCode is told it does (Tools: auto, under Use…), "
            f"and its agent cannot act if it does not{vllm}.")


def holding(held) -> str:
    """What OpenCode's system configuration folder holds of what OpenCode reads there, in words."""
    names = [str(n) for n in held or ()]
    if not names:
        return "empty now"
    return "holding " + (names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1])


def rows(*, server: str, model: str, project: str, config: str, system: str, typed: int | None, known: int | None,
         used: int | None, listed: bool | None, option: str, native: str, keyed: bool, plain: bool, yours: str,
         system_config: str, chosen: bool, system_held: tuple[str, ...] = ()) -> list[list[str]]:
    """The rows of Before you use it, in the order a user reads them: what OpenCode may do as you, the folder's own
    configuration, what stays on this machine, its searches, on Windows the programs a folder could bring, its server,
    the model, what it shares with an OpenCode of yours, its configuration (with OpenCode's system configuration
    folder, `system_config`, and what it holds, `system_held`, where there is one); a key, plain http, the model's
    tools and an OpenCode of yours only where they apply."""
    out = [row("It acts as you", SANDBOX),
           row("The folder's own configuration", READ if project == "read" else SKIPPED),
           row("Local only", LOCAL.format(server=server)),
           row("Its searches", SEARCHES)]
    if system == "windows":
        out.append(row("Programs in the folder", PROGRAMS))
    out.append(row("A server of its own", SERVER))
    if chosen:
        out.append(row("The model", f"{MODEL} " + context_words(server, model, typed=typed, known=known, used=used)))
        tools = tools_words(server, model, listed=listed, option=option, native=native)
        if tools:
            out.append(row("The model's tools", tools))
    else:
        out.append(row("The model", MODEL))
    if keyed:
        out.append(row("Its key", KEYED.format(server=server)))
    if plain:
        out.append(row("Plain http", PLAIN.format(server=server)))
    shared = SHARED.format(config=config)
    if yours:
        shared += f" {yours} is yours and is left as it is: never run, read, configured, replaced or removed from here."
    out.append(row("What it shares with an OpenCode of yours", shared))
    configured = CONFIGURED.format(config=config, system=SYSTEMS.get(system, SYSTEMS["linux"]))
    if system_config:
        configured += (f" {system_config} is there now ({holding(system_held)}): it outranks this one and can loosen "
                       "what is tightened here, and a plugin in it is code OpenCode runs.")
    out.append(row("Its configuration", configured))
    return out


def table(rows_: list[list[str]]) -> dict:
    return {"title": TABLE, "columns": [dict(c) for c in COLUMNS], "rows": rows_}


def open_words(project_read: bool) -> str:
    """What Open…'s confirmation ends with (after a space): OpenCode acts with your rights, unsandboxed, and asks; the
    private server of each start; the folder's own configuration."""
    folder = ("are read, and can loosen what is asked here" if project_read else "are not read")
    return (" OpenCode acts with your rights and is not sandboxed: from here it asks before a shell command, an "
            "edit, a web fetch and anything outside the folder. It starts a private OpenCode server on a free port "
            "of this machine's 127.0.0.1, behind a generated password, which ends with it. The folder's own "
            f"opencode.json and .opencode folder {folder}.")


def parts(program: str, ripgrep: str) -> str:
    """What Install downloads, in words (the install's confirmation goes on "… is downloaded from")."""
    return f"OpenCode {PIN}'s standalone program ({program}), with the ripgrep {RIPGREP} its searches run ({ripgrep}),"


def keeps(config: str, database: str) -> str:
    """What an uninstall leaves, in words."""
    return (f"What it kept stays: its sessions and saved answers ({database}), the configuration generated for it "
            f"({config}), and what OpenCode keeps in your home's cache, data and state folders, which any OpenCode "
            "of yours shares.")


def pinned(program: str, ripgrep: str) -> str:
    return f"{PIN} ({program}), with ripgrep {RIPGREP} ({ripgrep})"


def yours_fact(path: str) -> str:
    return f"{path} is yours: left as it is, not used from here"


def substituted(what: str) -> str:
    return (f"{what} holds {{env:…}} or {{file:…}}, which OpenCode replaces in its configuration with a variable's "
            "value or a file's contents: it is not handed to OpenCode")


def key_substituted(server: str, plugin: str) -> str:
    return (f"{server}'s key holds {{env:…}} or {{file:…}}, which OpenCode replaces with a variable's value or a "
            "file's contents once the key is in its configuration: it is not handed to OpenCode (keep its key again "
            f"on {plugin}'s page)")


def planted(folder: str, name: str) -> str:
    """Why a folder holding the program `name` at its top is not opened (Windows), with what OpenCode would run it
    for: ripgrep's searches (rg.exe), the start of a session (git), a shell command (pwsh, powershell, bash, cmd)."""
    low = name.lower()
    if low.startswith("rg.exe"):
        instead = "its own ripgrep, at its first search"
    elif low.split(".")[0] == "git":
        instead = "the git on its PATH, at the start of every session in a git repository and without asking"
    else:
        instead = "the shell on its PATH, for each shell command its agent runs"
    return (f"{folder} holds {name} at its top, and OpenCode on Windows runs a program of that name from the folder "
            f"it is opened in before {instead}: move it, or open another folder")


def system_problem(folder: str, held=()) -> str:
    return (f"OpenCode's system configuration folder {folder} is there ({holding(held)}): every start reads it, and "
            "what it holds outranks what is generated here and can loosen it (Before you use it)")
