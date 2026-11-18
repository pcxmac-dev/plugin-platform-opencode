"""What the README and the CHANGELOG tell the user, where the fix is in their words: what only a real run confirms
is listed; what this copy shares with an OpenCode of yours is said as it is (never "the two never meet": fix-figures
finding 14); ripgrep is brought with OpenCode (finding 2); the agents' denials are said again (finding 15). Read as
text, nothing run."""
from __future__ import annotations

import re
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent


def words(name: str) -> str:
    """A file's text with its line breaks and runs of spaces as one space, as it reads."""
    return re.sub(r"\s+", " ", (HERE / name).read_text(encoding="utf-8"))


def test_the_readme_lists_what_only_a_real_run_confirms():
    readme = (HERE / "README.md").read_text(encoding="utf-8")
    assert "\n## Not yet confirmed by a real run\n" in readme
    said = words("README.md")
    for item in ("C1: with `OPENCODE_CONFIG_DIR` set", "C2: the `liminal` provider answers through Ollama's",
                 "runs on a processor without AVX2", "downloads none", "Console plugin cannot be switched off"):
        assert item in said, item


def test_what_is_shared_with_an_opencode_of_yours_is_said_as_it_is():
    readme, changelog = words("README.md"), words("CHANGELOG.md")
    assert "never meet" not in readme and "the two never meet" in changelog  # (the plan's words, said corrected)
    assert "shares the cache, data and state folders of your home with any OpenCode of yours" in readme
    assert "skills in `~/.agents/skills`, which no switch turns off" in readme


def test_ripgrep_and_the_agents_denials_are_said():
    readme = words("README.md")
    assert "without one it downloads it from github.com by itself at its first search" in readme
    assert "the plan, explore, title and summary agents' own denials said again" in readme
    assert "a folder with an `rg.exe` at its top" in readme


def test_no_line_is_longer_than_120_characters():
    for path in sorted([*HERE.rglob("*.py"), *HERE.rglob("*.md"), *HERE.rglob("*.toml"), *HERE.rglob("*.yml")]):
        if any(part in (".git", "__pycache__") for part in path.parts):
            continue
        long = [n for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1) if len(line) > 120]
        assert long == [], f"{path.relative_to(HERE)}: lines {long}"
