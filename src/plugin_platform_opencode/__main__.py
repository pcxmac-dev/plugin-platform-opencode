"""The plugin from the command line (the platform's page asks the same hooks):

    python -m plugin_platform_opencode status
    python -m plugin_platform_opencode command [FOLDER]
    python -m plugin_platform_opencode install --force
    python -m plugin_platform_opencode uninstall --force

`status` prints its Main as the page reads it (JSON), exiting 1 when it is not valid. `command` prints the lines that
start OpenCode in FOLDER (else the folder last opened) against what Use… keeps: the model servers are asked through
the platform, so without it the command says so and ends 1 (the platform's page, or its own command line, attaches the
plugin). `install` downloads, checks and unpacks the pinned OpenCode and its ripgrep, its lines as they come;
`uninstall` removes them. Both only with --force, which accepts what the page asks a second time (the licences, the
removal): without it each says what it would do and ends 1, nothing done. The exit code is 0 when the answer is ok."""
from __future__ import annotations

import json
import sys

from liminal_libs.machines.ai import Refusal
from liminal_libs.machines.plugin import CommandError

from . import MACHINE

USAGE = ("python -m plugin_platform_opencode status | command [FOLDER] | install --force | uninstall --force")


def said(answer: dict) -> int:
    """A hook's answer printed: its words, then its lines; 0 when it is ok."""
    print(answer.get("said", ""))
    for line in answer.get("lines") or []:
        print(f"  {line}")
    return 0 if answer.get("ok", True) else 1


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    what, rest = (argv[0], argv[1:]) if argv else ("status", [])
    force = "--force" in rest
    rest = [r for r in rest if r != "--force"]
    m = MACHINE
    try:
        if what == "status" and not rest:
            page = m.status()
            print(json.dumps(page, indent=1, ensure_ascii=False))
            return 0 if page.get("valid") else 1
        if what == "command" and len(rest) <= 1:
            return said(m.command(rest[0] if rest else None))
        if what == "install" and not rest:
            return said(m.install(accept_licence=force, log=print))
        if what == "uninstall" and not rest:
            return said(m.uninstall(accept_removal=force))
    except Refusal as e:
        accept = f" (--force accepts it: {e.accept})" if getattr(e, "accept", None) else ""
        print(f"refused: {e}{accept}", file=sys.stderr)
        return 1
    except (ValueError, LookupError, CommandError) as e:
        print(f"refused: {e}", file=sys.stderr)
        return 1
    print(USAGE, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
