"""What the OpenCode plugin pins and every outside address it names (the library names none: A-revisions 0).

The pins are read from what the makers publish about their releases, never from a download (A-revisions 3;
scratchpad figures/opencode.md, read 2026-11-16, and the review of those figures, fix-figures.json):

- OpenCode 2.3.0 (the tag v2.3.0, published 2026-11-13, immutable): each Windows and Linux archive's name, its size
  from the release's JSON (api.github.com, the same as the maker's update record) and its sha256 from the release's
  SHA256SUMS (the same as the JSON's digest). It is fetched from opencode.ai/files/bin/2.3.0/, which serves it itself
  (no redirect). Linux x64 and Linux x64 baseline are one file at 2.3.0, glibc and musl alike.
- ripgrep 15.1.0, which OpenCode's own searches run (its grep and glob tools, and its file finder on Windows) and which
  OpenCode would otherwise download by itself from github.com at the first search (fix-figures.json, finding 2, its
  skeptic's six changes): exactly the builds OpenCode 2.3.0 pins for each system (packages/core/src/ripgrep/binary.ts at
  the tag, lines 15-53, by OpenCode's own key `process.arch-process.platform`: Linux x64 takes the musl build, Linux
  arm64 the gnu one), sizes from ripgrep's release JSON, sums from its `.sha256` files (equal to OpenCode's pins).
  github.com sends the file on to release-assets.githubusercontent.com.
"""
from __future__ import annotations

# -- OpenCode --------------------------------------------------------------------------------------------------------
PIN = "2.3.0"  # OpenCode 2 only (A.3): a pin moves only with a release of this plugin
TAG = "v2.3.0"
RELEASED = "2026-11-13"
LICENCE = "OpenCode: MIT (Anomaly Innovations, Inc.)."
FILES = "https://opencode.ai/files/bin/2.3.0/"  # where the maker's update service lands, the release's own files
# its build for each system, as its maker names it (os, arch, -baseline on x64 without AVX2, -musl on a musl Linux:
# the install script at the tag, lines 111-170): (archive, bytes, sha256)
TARGETS: dict[str, tuple[str, int, str]] = {
    "windows-x64": ("opencode-windows-x64.zip", 124586665,
                    "2e14eee53f4abad803d55fdc472c1b12dc3802d687ae204f81e7908bd2ab1895"),
    "windows-x64-baseline": ("opencode-windows-x64-baseline.zip", 124586663,
                             "a3abde3f736a1b51acb28466001333189184507096cb2fe0d684fe822cbd37ec"),
    "windows-arm64": ("opencode-windows-arm64.zip", 117824331,
                      "86217da9616447404b96c599bee08a1c2d932c92fb58b0f60cfe835e2b61926a"),
    "linux-x64": ("opencode-linux-x64.tar.gz", 121569810,
                  "fc0f81522aceeabac47693d88389efa2bc517ce74c2c38fd6967819fcc6e4d3b"),
    "linux-x64-baseline": ("opencode-linux-x64-baseline.tar.gz", 121569810,
                           "fc0f81522aceeabac47693d88389efa2bc517ce74c2c38fd6967819fcc6e4d3b"),
    "linux-x64-musl": ("opencode-linux-x64-musl.tar.gz", 121385777,
                       "dcefa5e90cbd3dc37f7d9741854854021b4b4d495644a6c2bfaf5b0c1634c986"),
    "linux-x64-baseline-musl": ("opencode-linux-x64-baseline-musl.tar.gz", 121385777,
                                "dcefa5e90cbd3dc37f7d9741854854021b4b4d495644a6c2bfaf5b0c1634c986"),
    "linux-arm64": ("opencode-linux-arm64.tar.gz", 120097883,
                    "3207fb5cdec448d479242c0f1a14f4f7bdfcad3a79209b5eb8f9003725e93711"),
    "linux-arm64-musl": ("opencode-linux-arm64-musl.tar.gz", 119406453,
                         "a0c7a2cbde0f888fe784e31170332f738db1f110509dc3981f5a2760c6323c40"),
}
UNPACKED = 257_553_525  # npm's unpackedSize of @opencode/cli-windows-x64 2.3.0: the nearest published figure
PROGRAM = {"windows": "opencode.exe", "linux": "opencode"}  # each archive holds the program alone, at its root
# what its processor is called, by what Python says (platform.machine()), in OpenCode's words
ARCHES = {"amd64": "x64", "x86_64": "x64", "x64": "x64", "arm64": "arm64", "aarch64": "arm64"}

# -- ripgrep, which OpenCode's searches run ------------------------------------------------------------------------
RIPGREP = "15.1.0"
RIPGREP_LICENCE = "ripgrep 15.1.0: Unlicense or MIT (Andrew Gallant)."
RIPGREP_FILES = "https://github.com/BurntSushi/ripgrep/releases/download/15.1.0/"
RIPGREP_HOSTS = ("release-assets.githubusercontent.com",)  # where github.com sends a release's file on to
# by (system, arch), as OpenCode 2.3.0 pins them: (archive, bytes, sha256); each holds ripgrep-15.1.0-<platform>/
RIPGREP_BUILDS: dict[tuple[str, str], tuple[str, int, str]] = {
    ("windows", "x64"): ("ripgrep-15.1.0-x86_64-pc-windows-msvc.zip", 1810687,
                         "124510b94b6baa3380d051fdf4650eaa80a302c876d611e9dba0b2e18d87493a"),
    ("windows", "arm64"): ("ripgrep-15.1.0-aarch64-pc-windows-msvc.zip", 1675460,
                           "00d931fb5237c9696ca49308818edb76d8eb6fc132761cb2a1bd616b2df02f8e"),
    ("linux", "x64"): ("ripgrep-15.1.0-x86_64-unknown-linux-musl.tar.gz", 2263077,
                       "1c9297be4a084eea7ecaedf93eb03d058d6faae29bbc57ecdaf5063921491599"),
    ("linux", "arm64"): ("ripgrep-15.1.0-aarch64-unknown-linux-gnu.tar.gz", 1869959,
                         "2b661c6ef508e902f388e9098d9c4c5aca72c87b55922d94abdba830b4dc885e"),
}
RG = {"windows": "rg.exe", "linux": "rg"}
RG_FOLDER = "rg"  # app/<pin>/rg: ripgrep's folder, first on OpenCode's PATH

# -- what OpenCode runs by name ---------------------------------------------------------------------------------------
# On Windows OpenCode 2.3.0 looks for a program it runs by name in the folder it is opened in before its PATH
# (which@6.0.1, lib/index.js:25-28: the working folder first; the server's is the one opened): rg.exe for its searches
# (packages/core/src/ripgrep/binary.ts:121), git at the start of every session in a git repository, without asking
# (util/git-executable.ts:54-58), its shell (shell/select.ts:96-107: pwsh, powershell, git's bash beside git; COMSPEC,
# else cmd.exe; bash where SHELL names it). A folder holding one of them at its top is not opened from here.
BY_NAME = ("git", "pwsh", "powershell", "bash", "cmd")  # looked for with each ending PATHEXT names
COMSPEC = "cmd.exe"  # looked for by this name where COMSPEC is not set: as it is, and with an ending more
ENDINGS = (".EXE", ".CMD", ".BAT", ".COM")  # which@6.0.1's own endings, where PATHEXT is not set

# -- the hosts --------------------------------------------------------------------------------------------------------
HOSTS = ("opencode.ai", "github.com", "release-assets.githubusercontent.com")  # what Install downloads from
MAKERS = ("opencode.ai", "github.com")  # the hosts of the pages its cards link (people's pages, never fetched)

# -- what OpenCode is given -------------------------------------------------------------------------------------------
SCHEMA = "https://opencode.ai/config.json"  # its configuration's schema: a name OpenCode reads, never fetched
PROVIDER = "liminal"  # the one provider OpenCode may use: the model server's instance
PACKAGE = "@opencode/ai/providers/openai-compatible"  # built into OpenCode: nothing is installed for it
OFF = ("-opencode.provider.ollama", "-opencode.provider.lmstudio", "-opencode.provider.vllm")  # its own discovery
SECRET = "LIMINAL_SERVER_KEY"  # the one variable a kept key reaches OpenCode by (its provider's apiKey names it)
KEY_SAID = "{env:" + SECRET + "}"
FEWEST = 16_384  # the least context OpenCode is started with: it keeps 15% and at least 16,000 tokens free
MOST = 2_000_000  # the most context typed under Use…
OUTPUT = 8_192  # the most output named to OpenCode (a quarter of its context, at most this)
CLI_SETTINGS = '{"session":{"permissions":"prompt"}}'  # its terminal client asks, never accepts by itself
PLAN_FILES = "~/.opencode/plan/*"  # where its plan agent writes its plans (packages/core/src/plugin/plan.ts:31)
CONFIG = "opencode"  # home/config/opencode: the one configuration folder generated for it, the same for every start
DATABASE = "opencode.db"  # home/config/opencode.db: its sessions and saved approvals
# where OpenCode starts to replace part of a configuration's text, whether a "}" closes it or not: it replaces from
# one to the next "}" anywhere after it (packages/core/src/config/variable.ts:28, :47), and reads each {file:...} of a
# variable's value once that value is in the text (:33)
OPENERS = ("{env:", "{file:")
# what OpenCode reads in its system configuration folder (%ProgramData%\opencode, /etc/opencode) whenever it is a
# folder: its documents (config/discovery.ts:12, :139), its plugins, which are code (plugin/source-directory.ts:7),
# its agents (config/plugin/agent.ts:27), its commands (config/plugin/command.ts:124) and its skills (skill.ts:89-90)
SYSTEM_PARTS = ("opencode.json", "opencode.jsonc", "plugin", "plugins", "agent", "agents", "mode", "modes", "command",
                "commands", "skill", "skills")
# the names never handed to OpenCode from the platform's environment: the hosted providers' keys, the tools' own
# settings (an OPENCODE_CONFIG or OPENCODE_CONFIG_CONTENT of yours would bring its own providers in), telemetry's
# endpoint; with every pair of Liminal's, which the harness base adds (AiPlugin.dropped)
DROP = ("ANTHROPIC_*", "OPENAI_*", "AZURE_OPENAI_*", "OPENROUTER_*", "GEMINI_*", "GOOGLE_API_KEY",
        "GOOGLE_GENERATIVE_AI_API_KEY", "MISTRAL_*", "GROQ_*", "DEEPSEEK_*", "XAI_*", "COHERE_*", "TOGETHER_*",
        "FIREWORKS_*", "PERPLEXITY_*", "HF_TOKEN", "OLLAMA_*", "LM_STUDIO_*", "HOSTED_VLLM_*", "LITELLM_*", "OTEL_*",
        "OPENCODE_*", "AIDER_*", "CONTINUE_*")
SYSTEM_CONFIG = {"windows": ("ProgramData", "opencode"), "linux": ("/etc", "opencode")}  # OpenCode's system folder
