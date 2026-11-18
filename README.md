# plugin-platform-opencode

OpenCode for Liminal: OpenCode 2, Anomaly's coding agent in the terminal, installed pinned into the platform's own
folder, configured against one instance of an inference plugin's (Ollama, llama.cpp, vLLM), and opened in a folder
you pick, with its telemetry, update checks, sharing and hosted providers switched off and its shell, edits and fetches
asked first.

The user's words (2026-11-16): "claude i need 3 plugins for inference serving local models on the platform, :: lama.cpp,
ollama and vLLM, i also need 3 harness plugins for the platform :: OpenCode, Aider, and Continue"; "they will be
classified as AI plugins"; "all three plugins need to allow installation and configuration of their respective code";
and, 2026-11-17: "all plugins are middleware", "even for other plugins", "and then the app object code".

## What it does

A harness (`liminal_libs.machines.harness.Harness`, liminal-libs 1.62.0, plugin API 2.2), drawn under the platform's
AI plugins, Harnesses (liminal-platform 0.31.0; an older platform lists it under Machine plugins and it works the
same), its icon OpenCode's upright frame. It is middleware of that kind: the standard interface of a harness, with no
hook of its own. Valid wherever it runs: what a system lacks is a fact and a refusal in words.

- **Install, Update, Uninstall**, each from the page, Install a job with its size, its hosts and both licences said
  first and the licences accepted in a second confirmation, Uninstall asked twice. What it downloads, the same way on
  Windows and on Linux, nothing needed first:
  - OpenCode 2.3.0's standalone archive for this system, as its maker names it: `windows-x64`, `-x64-baseline` (a
    processor without AVX2, asked of Windows' `IsProcessorFeaturePresent` or read from /proc/cpuinfo), `-arm64`;
    `linux-x64`, `-x64-baseline`, `-arm64`, each with `-musl` on a musl Linux. From
    `https://opencode.ai/files/bin/2.3.0/`, 112 to 119 MB.
  - ripgrep 15.1.0, the build OpenCode 2.3.0 pins for this system: OpenCode's grep and glob tools (and on Windows its
    file finding) run it, and without one it downloads it from github.com by itself at its first search. 1.6 to
    2.2 MB.

  Both are pinned in `constants.py` by name, size and sha256, read from their makers' release records (never from a
  download), and checked against both before they are used. They land in `<platform folder>/ai/opencode/app/2.3.0`
  (ripgrep in its `rg` folder), put in use (`app/CURRENT`) only once both are whole; a cancel or a failure leaves the
  install in use as it was. The archives are removed after a good install. Never run from here: `opencode upgrade`,
  `opencode uninstall`, its install script, npm, winget. An OpenCode of your own (on your PATH, or in
  `~/.opencode/bin`) is a fact on the page, never run, read, configured, replaced or removed.
- **Use…**: one instance an inference plugin serves (asked of it through the platform, `serving`), a model it lists,
  and OpenCode's options: Context (16,384 to 2,000,000 tokens, empty: the server's word), Tools (auto, yes, no), Agent
  (build, plan), the folder's own configuration (skipped, read). Kept through your login as one pair,
  `LIMINAL_AI_OPENCODE_USE`. A model's id holding `#` (a variant to OpenCode), `{env:` or `{file:` is refused.
- **Open…**: on Windows with a desktop, a console window of its own in the folder you type, `opencode --standalone`
  held open by `python -m liminal_libs.console hold` until you have read how it ended; anywhere else (Linux, a WSL
  distribution, a platform without a desktop) the lines to paste into a terminal of yours. **Command…** shows those
  lines on both, starting nothing; a key is never among them, its placeholder is.
- **Before you use it**, a table on Main: what OpenCode does as you, the folder's own configuration, what stays on this
  machine, its searches, on Windows the programs a folder could bring, its private server, the model (its context and
  tools), what this copy shares with an OpenCode of yours, its configuration; its key and plain http where they apply.

### How OpenCode is started

`opencode --standalone` in the folder: a private OpenCode server for that start on a free port of this machine's
127.0.0.1, behind a password it generates, ended with it; the shared background service (port 28894 on Windows, 49374
elsewhere) is never looked for or started. Its configuration is passed at launch, in two parts (`files.py`), and
nothing is written into OpenCode's own files:

- what every start shares, in one configuration folder generated for it, `<platform folder>/ai/opencode/config/opencode`
  (`OPENCODE_CONFIG_DIR`), its `opencode.json` the same for every start: OpenCode's own look for Ollama, LM Studio and
  vLLM switched off; every provider but `liminal` and every web search provider denied by policy; web search, the
  update check and sharing off; four asks: before a shell command, an edit, a web fetch and anything outside the
  folder; and, after them, the plan, explore, title and summary agents' own denials said again, so that no ask loosens
  them. Nothing in it comes from a server, a model, a folder or a choice, so it never changes under a window still
  open (OpenCode reads that folder again whenever it changes) and no value can break it;
- what this start is against, given to it alone in its environment (`OPENCODE_CONFIG_CONTENT`, one line of JSON) from
  what Use… keeps when it starts: one provider, `liminal`, of OpenCode's built-in OpenAI-compatible package at the
  instance's `/v1` address with its one model, the model's context and output, whether it calls tools; the model and
  the agent it opens with; and the folder's `AGENTS.md` while the folder's own configuration is skipped. A later Use…,
  Command… or Open… cannot reach a window still open, nor send its key anywhere else, and lines shown earlier carry
  their own;
- its own database, `config/opencode.db` (`OPENCODE_DB`): its sessions and the answers you save;
- `OPENCODE_DISABLE_PROJECT_CONFIG=1` unless the folder's configuration is read (then the folder's `opencode.json`
  and `.opencode` folder, whose plugins are code, are read in OpenCode's own order and can loosen the asks);
- `OPENCODE_DISABLE_AUTOUPDATE`, `OPENCODE_DISABLE_MODELS_FETCH` (its model catalogue, models.opencode.ai),
  `OPENCODE_DISABLE_FREE_MODELS` and `OPENCODE_DISABLE_CLAUDE_CODE` (Claude Code's skills) set to 1;
  `OPENCODE_CLI_CONFIG_CONTENT` keeping its terminal client asking;
- its ripgrep first on its `PATH`, the platform's own PATH after it without an empty or a relative entry, which would
  name the folder it is opened in (in the lines to paste too, so a terminal of yours runs it with the platform's PATH,
  not its own);
- the instance's key, where its inference plugin keeps one, in `LIMINAL_SERVER_KEY` alone, which the provider's
  `apiKey` names: never on its command line, in a file or in a line shown.

Every pair of Liminal's, every hosted provider's key and every variable of OpenCode's own (`OPENCODE_*`, so no
`OPENCODE_CONFIG` of yours brings its own providers in) is taken out of what it inherits (`constants.DROP` and the
base's `dropped()`); the lines to paste unset them as a new terminal has them.

Refused before a start, in words: a folder on another system's drive; a local instance that is stopped (Open… only:
Command…'s lines are for later); a context it is not told, or one under 16,384 tokens (OpenCode keeps 16,000 free);
where OpenCode would start to substitute in its configuration (`{env:` or `{file:`, closed or not: it replaces from
one to the next `}` anywhere after it) in the model's id, the folder, the server's name, its address or, at Open…, its
key; and on Windows a folder holding at its top a program OpenCode would run from there before the one on its PATH,
since it looks in the folder it is opened in first: an `rg.exe` (its searches), `git` (run without asking at the start
of every session in a git repository) or a shell (`pwsh`, `powershell`, `bash`, `cmd`), with any ending Windows runs
(`.exe`, `.cmd`, `.bat`, `.com` and what `PATHEXT` names).

### What it cannot make safe

OpenCode's maker does not sandbox its agent: what you allow runs with your rights, and an answer of Allow always is
kept for that project in this copy's database. The asks are OpenCode's own permission code. This copy shares the cache,
data and state folders of your home with any OpenCode of yours, and the plan agent's `~/.opencode/plan`; it reads the
skills in `~/.agents/skills`, which no switch turns off (a `skill.use` policy names skills by their ids, which the
plugin cannot know without reading your home, and denying them all would take OpenCode's built-in skills too).
OpenCode's system configuration folder (`%ProgramData%\opencode`, `/etc/opencode`), where there is one, is read at
every start whatever it holds (its `opencode.json`, its plugins, which are code, its agents, commands and skills) and
outranks the one generated here: the page says so as a problem, with what it holds, even when it holds nothing yet. A
key handed to it sits in its environment, where a shell command its agent runs could read it. Its maker's pages name no
telemetry and no switch for one.

## Its API

What it attaches to, as its page shows it (plugin API 2.2: `apis.py`, every address answering on 2026-11-18):

- **OpenCode** (Anomaly Innovations, Inc.): the [documentation](https://opencode.ai/docs/), its
  [configuration](https://opencode.ai/docs/config/), [providers](https://opencode.ai/docs/providers/),
  [models](https://opencode.ai/docs/models/), [permissions](https://opencode.ai/docs/permissions/),
  [policies](https://opencode.ai/docs/policies/), [CLI commands](https://opencode.ai/docs/cli/commands/), its
  [server and pairing](https://opencode.ai/docs/cli/web/), [HTTP API](https://opencode.ai/docs/api),
  [network](https://opencode.ai/docs/network/) and [troubleshooting](https://opencode.ai/docs/troubleshooting/) pages,
  the [2.3.0 release](https://github.com/anomalyco/opencode/releases/tag/v2.3.0), its
  [repository](https://github.com/anomalyco/opencode), licence and security policy. One call used:
  `opencode --standalone`; the rest named and not made (`run`, `serve`, `service start`, `pair --remote`, `upgrade`,
  `uninstall`).
- **Downloads**: OpenCode's archives and [ripgrep 15.1.0](https://github.com/BurntSushi/ripgrep/releases/tag/15.1.0)'s,
  each a call used by Install and Update.

`api_facts()` says what it holds, asking nothing: the install, what it is started against, this system's two files.
`LIMINAL_VENDOR_PAGES=1 pytest tests/test_apis.py` asks every address on the cards.

## Its hooks

The harness base's, none of its own: `present`, `status`, `refresh` (a read), `install(accept_licence=False, log=None)`
(a job, cancellable), `uninstall(accept_removal=False)`, `use(server, model, *values)` (its own, refusing a `#`,
`{env:` or `{file:` first), `open(folder=None)`, `command(folder=None)` (a read), `ask_models(server)` (a read). It
asks the inference plugins `serving` and `models_of` through the platform, keeps one pair (`LIMINAL_AI_OPENCODE_USE`)
and serves no other plugin (`READ_HOOKS = ()`, `SERVICE_HOOKS = ()`, the base's `ASKS` and `KEEPS`: the Internal API
tab's words).

## From the command line

```
python -m plugin_platform_opencode status              # its Main as JSON
python -m plugin_platform_opencode command [FOLDER]    # the lines to paste: needs the platform (says so without it)
python -m plugin_platform_opencode install --force     # the pinned copy, its lines as they come
python -m plugin_platform_opencode uninstall --force
```

`--force` accepts what the page asks a second time; without it each says what it would do, and nothing is done.

## Where it is built

In `incoming/.staging/plugin-platform-opencode`, its own local git repository, where the platform's loader does not
look: it moves to `incoming/` once liminal-libs 1.62.0 has landed (DECISIONS addendum 6). No GitHub repository and no
push yet: both need the user's yes. CI is red until liminal-libs 1.62.0 is on `release/0.2.0`.

## Not yet confirmed by a real run

Nothing was installed, downloaded or started while it was built: what follows is read from OpenCode 2.3.0's own
sources and documentation at its tag, and is tried by the first real install and start on the user's own platform.

- C1: with `OPENCODE_CONFIG_DIR` set, `opencode debug paths config` prints the generated folder, and OpenCode reads
  `update`, the policies and the permissions from it.
- That what a start is given inline (`OPENCODE_CONFIG_CONTENT`) is read as the generated file would be: its provider,
  model and agent used, laid over the folder's file; and that a window still open, when that file is read again, keeps
  the server it was started against (read in OpenCode's `config.ts`, `config/variable.ts` and
  `config/plugin/provider.ts` at the tag, not run).
- C2: the `liminal` provider answers through Ollama's, llama.cpp's and vLLM's `/v1`, and the four asks, the agents'
  denials said again and the denied providers hold in a real session, with the folder's configuration skipped.
- The folder's `AGENTS.md`, given inline (`OPENCODE_CONFIG_CONTENT`) by its whole path, reaches the model.
- Each archive's layout: OpenCode's program alone at its root; ripgrep's in one folder, `ripgrep-15.1.0-<platform>/`;
  and that OpenCode, with its ripgrep first on its PATH, downloads none (read in `ripgrep/binary.ts` and which@6.0.1).
- That the one Linux x64 file (also its baseline) runs on a processor without AVX2, and the oldest glibc it needs.
- On an ARM64 musl Linux OpenCode pins glibc's ripgrep build, which may not run there (its pin, kept).
- The unpacked size (about 250 MB: npm's figure for the same program; the page says the download's).
- Whether a start under these settings asks any other host: OpenCode's Console plugin cannot be switched off and was
  not traced, nor its first-use fetchers through npm, nor whether anything refreshes the model catalogue while its
  fetch is off, nor the listeners it opens on demand (an SSH password helper, an MCP server's sign-in).
- The window on Windows: OpenCode's full-screen interface in a console window of its own, held by the console's
  `hold`, and its private server ending with it.

## Tests

`tests/`: the contract (its kind, section, group, order, icon, hooks, words for the Internal API tab, one run state,
its versions); the cards (sound, their pages the makers', the calls they say it makes exactly the ones it made);
the install (the build by system, processor, AVX2 and musl; each pin's address, size, sum and hosts; the pins against
the makers' records in `tests/data`; real archives made in memory and unpacked; a wrong sum, a cancel, a failure, an
older folder that cannot be removed; the uninstall; an OpenCode of yours never run); the start (what every start
shares and what each is given inline against golden texts in `tests/data`, the exact command, environment and lines on
both systems, the key in none of them, every refusal, every option); the page (nothing run or asked, Before you use
it, Open…'s words, the facts, the problem, the API facts); the review of 0.1.0 (`tests/test_review.py`: each of its
findings' cases, as its reviewer reproduced them, failing before its fix). Nothing is started, installed, downloaded
or asked over the network: the shared guard of the library's tests, autouse here, fails a test that starts a process,
opens a connection or resolves a name.

```
cd plugin-platform-opencode
PYTHONPATH=<liminal-libs>/src:src python -m pytest -q -p no:cacheprovider
```
