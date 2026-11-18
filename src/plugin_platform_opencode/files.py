"""What the plugin generates for OpenCode, as text: pure functions, nothing read or written here.

Two parts, so that nothing a later start is given can reach a window still open (the review of 0.1.0, finding 1:
OpenCode reads its global folder again whenever it changes, packages/core/src/config/watch.ts:8-13 and config.ts
:405-418, and applies its providers again, config/plugin/provider.ts:21-25):

- `common()` is what every start shares, the same for each: the global configuration in the one folder generated for
  it (OPENCODE_CONFIG_DIR), written by the plugin, never into OpenCode's own files. Nothing in it comes from a server,
  a model, a folder or a choice, so it never changes under a window and no value can break it.
- `against(...)` is what one start is against, given to that start alone, inline (OPENCODE_CONFIG_CONTENT, read from
  that process's own environment: config.ts:291-303), so it is fixed for the life of that process.

Every key is OpenCode 2.3.0's, read at the tag (scratchpad figures/opencode.md, Settled 8 to 13). `common()`:

- OpenCode's own discovery of Ollama, LM Studio and vLLM switched off (it probes 127.0.0.1's ports 11434, 1234 and
  8000 by itself); every provider but `liminal` and every web search provider denied by policy (a folder's own policy
  cannot lift a global one); web search off, the update check off, sharing off;
- four asks after OpenCode's own rules: before a shell command, an edit, a web fetch and anything outside the folder
  (out of the box it asks for none of these). Those four are appended to every agent, so where a built-in agent of its
  own denies, the denial is said again after them, last, where it wins (the configuration's agent rules come after its
  top-level ones: packages/core/src/config/plugin/agent.ts:64-104): the plan agent's edits (but its plan files, which
  are asked), the explore subagent's edits, and everything for the title and summary agents.

`against(...)`: one provider, `liminal`, of OpenCode's built-in OpenAI-compatible package, at the model server's `/v1`
address, with one model, its context and its output limit, and whether it calls tools; its key, where one is kept,
named by a variable (`{env:LIMINAL_SERVER_KEY}`), never written; the model and the agent the start opens with; and the
folder's AGENTS.md by its whole path while the folder's own configuration is skipped.

`cli_settings()` is what its terminal client is told inline (OPENCODE_CLI_CONFIG_CONTENT). The texts are JSON
(json.dumps), so no value can break them as JSON; what OpenCode would then substitute in them is refused before they
are made (`substitutes`, asked by the plugin's launch)."""
from __future__ import annotations

import json

from .constants import CLI_SETTINGS, FEWEST, KEY_SAID, OFF, OPENERS, OUTPUT, PACKAGE, PLAN_FILES, PROVIDER, SCHEMA

ASKED = ("shell", "edit", "webfetch", "external_directory")  # what OpenCode asks before, from here


def rule(action: str, resource: str, effect: str) -> dict:
    """One of OpenCode's permission rules or policy statements."""
    return {"action": action, "resource": resource, "effect": effect}


def output_of(context: int) -> int:
    """The most output named to OpenCode for a context: a quarter of it, OUTPUT at most."""
    return max(1, min(OUTPUT, int(context) // 4))


def substitutes(value) -> bool:
    """Whether OpenCode would replace part of `value` once it is in a configuration's text: it holds an opener, {env:
    or {file:, closed or not (OpenCode replaces from one to the next "}" anywhere after it)."""
    text = str(value if value is not None else "")
    return any(opener in text for opener in OPENERS)


def common() -> dict:
    """OpenCode's global configuration, the same for every start: its asks, its policies and its switches."""
    return {
        "$schema": SCHEMA,
        "update": "disable",
        "share": "disabled",
        "websearch": False,
        "plugins": list(OFF),
        "policies": [rule("provider.use", "*", "deny"), rule("provider.use", PROVIDER, "allow"),
                     rule("websearch.use", "*", "deny")],
        "permissions": [rule(action, "*", "ask") for action in ASKED],
        "agents": {
            "plan": {"permissions": [rule("edit", "*", "deny"), rule("edit", PLAN_FILES, "ask")]},
            "explore": {"permissions": [rule("edit", "*", "deny")]},
            "title": {"permissions": [rule("*", "*", "deny")]},
            "summary": {"permissions": [rule("*", "*", "deny")]},
        },
    }


def against(*, model: str, name: str, base: str, keyed: bool, context: int, tools: bool, agent: str = "build",
            instructions: str = "") -> dict:
    """What one start is against, one model server's instance: `model`, the id that server answers to; `name`, the
    provider's name on OpenCode's page ("Ollama / default"); `base`, its OpenAI-compatible address (…/v1); `keyed`,
    whether a key is kept for it (then named by its variable); `context`, the model's context there; `tools`, whether
    it calls tools; `agent`, the one OpenCode starts with ("build" or "plan"); `instructions`, the folder's AGENTS.md by
    its whole path ("": none given)."""
    if context < FEWEST:
        raise ValueError(f"a context of {context:,} leaves OpenCode no room: {FEWEST:,} at the least")
    settings: dict = {"baseURL": base}
    if keyed:
        settings["apiKey"] = KEY_SAID
    out = {
        "model": f"{PROVIDER}/{model}",
        "default_agent": agent,
        "providers": {PROVIDER: {
            "name": name,
            "package": PACKAGE,
            "settings": settings,
            "models": {model: {"modelID": model,
                               "capabilities": {"tools": bool(tools), "input": ["text"], "output": ["text"]},
                               "limit": {"context": int(context), "output": output_of(context)}}},
        }},
    }
    if instructions:
        out["instructions"] = [str(instructions)]  # an absolute entry is used as written
    return out


def text_of(value: dict) -> str:
    """A configuration as a file's text: JSON, two spaces deep, ending in a line break."""
    return json.dumps(value, indent=2, ensure_ascii=False) + "\n"


def inline(value: dict) -> str:
    """A configuration as a variable's value: one line of JSON."""
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def cli_settings() -> str:
    """What OpenCode's terminal client is told inline: it asks before what is asked, never accepting by itself."""
    return CLI_SETTINGS
