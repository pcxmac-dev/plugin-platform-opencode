# Changelog

## 0.1.0 (2026-11-18)

The first release: OpenCode 2 for the platform's AI plugins (the user, 2026-11-16: "i also need 3 harness plugins for
the platform :: OpenCode, Aider, and Continue"; "they will be classified as AI plugins"; "all three plugins need to
allow installation and configuration of their respective code"; 2026-11-17: "all plugins are middleware"). A harness
on liminal-libs 1.62.0's AI bases (`Harness`, plugin API 2.2), `SECTION = "ai"`, `GROUP = "harness"`, `order = 520`,
`ICON = "opencode"`: the standard interface of a harness, with no hook of its own.

- **Install, Update, Uninstall** from the page: OpenCode 2.3.0's standalone archive for this system (Windows and
  Linux, x64 with and without AVX2, ARM64, musl) and the ripgrep 15.1.0 OpenCode pins for it, each pinned by name, size
  and sha256 from its maker's release records, downloaded as a job with both licences accepted first, checked, and
  unpacked into the plugin's own folder (`app/2.3.0`, ripgrep in `app/2.3.0/rg`); put in use only once both are whole.
  An OpenCode of yours is a fact, never run or touched. OpenCode's own `upgrade` and `uninstall` are never run.
- **Use…, Open…, Command…** (the base's): one inference plugin's instance and its model, with OpenCode's options
  (Context, Tools, Agent, the folder's own configuration); `opencode --standalone` in a window of its own on Windows,
  the lines to paste elsewhere. A model's id holding `#` is refused at Use….
- **Configured at launch**, nothing written into OpenCode's own files: one generated configuration folder
  (`OPENCODE_CONFIG_DIR`) with one provider of its own (the instance's `/v1`, its model, context, output and tools),
  OpenCode's own discovery off, every other provider and web search denied by policy, web search, the update check
  and sharing off, a shell command, an edit, a web fetch and anything outside the folder asked first, and the plan,
  explore, title and summary agents' own denials said again after those asks; its own database; the folder's own
  configuration skipped unless chosen, its `AGENTS.md` given inline; the automatic update check, the model
  catalogue's fetch, the free hosted models and Claude Code's skills off by their variables; its ripgrep first on its
  PATH; the instance's key in its environment alone. Every pair of Liminal's, every hosted provider's key and every
  `OPENCODE_*` variable of yours kept out of it.
- **Refused in words** before a start: a context it is not told or under 16,384 tokens; anything OpenCode would
  substitute in its configuration (`{env:…}`, `{file:…}`); on Windows a folder holding an `rg.exe` at its top.
- **Before you use it** on Main, with its facts (the build pinned here, an OpenCode of yours, the folder's
  configuration read or skipped) and OpenCode's system configuration, where there is one, as a problem.
- Its API: two cards (`apis.py`), OpenCode and its Downloads, every address read on 2026-11-18; `api_facts()` asking
  nothing. The command line: `python -m plugin_platform_opencode status | command [FOLDER] | install --force |
  uninstall --force`.

Against the plans (A-harness 4.1, and the review of the figures, fix-figures.json, which binds): ripgrep is brought
with OpenCode (finding 2 and its skeptic), the folders OpenCode shares with one of yours are said rather than "the two
never meet" and Claude Code's skills are switched off (finding 14), the agents' own denials are said again (finding 15,
and the same loosening found for the explore, title and summary agents), and the sizes are computed from the pinned
bytes (finding 32). One configuration folder is generated in place of one per folder kept to sixteen: a folder pruned
while lines naming it were still to be pasted would have started OpenCode with its open defaults. On Windows a folder
with an `rg.exe` at its top is refused (the skeptic's further finding). What only a real run shows is listed in the
README under "Not yet confirmed by a real run".

Tests (`tests/`): the contract, the cards, the install over archives made in memory, the start against golden
configurations, the page; nothing started, installed, downloaded or asked over the network (the library's guard,
autouse). Needs liminal-libs>=1.62.0.
