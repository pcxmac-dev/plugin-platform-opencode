"""The plugin conforms to the class contract (plugin API 2.2): liminal_libs.sources.conformance, read from the plugin
alone (nothing runs). A harness of the platform's AI plugins, drawn under AI plugins, Harnesses, first of the three;
its icon OpenCode's own mark, drawn by the library; its hooks the harness base's and no other; what it says of the
interface it shares; one run state for the registry's copies; its versions and its floor as pyproject says them."""
from __future__ import annotations

import re
import tomllib
from pathlib import Path

import liminal_libs
import plugin_platform_opencode as module
from liminal_libs.machines.ai import AiPlugin
from liminal_libs.machines.harness import Harness
from liminal_libs.sources.conformance import assert_module_conforms
from liminal_libs.ui import STATIC

HERE = Path(__file__).resolve().parent.parent
PYPROJECT = tomllib.loads((HERE / "pyproject.toml").read_text(encoding="utf-8"))


def release(version: str) -> tuple[int, ...]:
    """A release's number as a tuple ("1.62.0" -> (1, 62, 0)), what follows its digits left out."""
    return tuple(int(re.match(r"\d*", part).group() or 0) for part in str(version).split(".")[:3])


def test_it_conforms_to_the_class_contract():
    found = assert_module_conforms(module)
    assert [p.name for p in found] == ["opencode"] and all(p.api == "2.2" and not p.is_record for p in found)
    assert {p.SYSTEM for p in found} == {"platform"} and {p.KIND for p in found} == {"machine"}
    assert all(p.apis and p.interface()["apis"] == [a.name for a in p.apis] for p in found)
    p = module.MACHINE
    assert isinstance(p, Harness) and p.title == "OpenCode" and p.about.startswith("OpenCode 2, ")


def test_it_is_drawn_under_ai_plugins_harnesses_first_of_the_three():
    """Its section and group (liminal-libs 1.62.0, drawn by liminal-platform 0.31.0; the user, 2026-11-16: "they will
    be classified as AI plugins"): AI plugins, Harnesses, at 520 (Aider 521, Continue 522)."""
    p = module.MACHINE
    assert (p.SECTION, p.GROUP, p.order) == ("ai", "harness", 520)


def test_its_icon_is_its_makers_mark_drawn_by_the_library():
    """OpenCode's upright frame, filled (its brand page asks that it is not outlined), in liminal-libs 1.62.0's
    icons.js, the plugin's floor: a mark missing, or drawn under another name, fails it."""
    assert module.MACHINE.ICON == "opencode"
    drawn = set(re.findall(r"^\s*([a-z]+):\s*'", (STATIC / "icons.js").read_text(encoding="utf-8"), re.M))
    assert "opencode" in drawn, f"liminal-libs {liminal_libs.__version__} draws no opencode mark"


def test_its_hooks_are_the_harness_bases_and_no_other():
    p = module.MACHINE
    hooks = p.interface()["hooks"]
    assert set(hooks) == {"present", "status", "refresh", "install", "uninstall", "use", "open", "command",
                          "ask_models"}
    assert p.HOOKS == Harness.HOOKS and "terminal" not in hooks and not hasattr(module.OpenCodePlugin, "terminal")
    assert p.JOB_HOOKS == ("install",) and p.CANCEL_HOOKS == ("install",)
    assert not p.gives("check") and p.STEPS == () and not p.gives("setup")  # the page asks Install at once
    assert hooks["use"] == "(server, model, *values) -> 'dict'"  # its own Use…, the base's signature


def test_what_it_says_of_the_interface_it_shares():
    """The Internal API tab's words (C-api-tabs-plan 2.2, read by name; addendum 14: every plugin is middleware): a
    harness with no hook of its own, so no read of its own and no service; what it asks of the other plugins and what
    it keeps through the login are the base's, never hidden by an empty word of its own."""
    p = module.MACHINE
    assert module.OpenCodePlugin.__dict__["READ_HOOKS"] == () and module.OpenCodePlugin.__dict__["SERVICE_HOOKS"] == ()
    assert "ASKS" not in module.OpenCodePlugin.__dict__ and "KEEPS" not in module.OpenCodePlugin.__dict__
    assert [ask[:2] for ask in p.ASKS] == [("", "serving"), ("", "models_of")]
    assert p.KEEPS == ((p.variable("use"), "what it is started against: the model server, the model, the folder last "
                                           "opened and its options"),)
    assert p.variable("use") == "LIMINAL_AI_OPENCODE_USE"
    reads = {*AiPlugin.READ_HOOKS, *Harness.READ_HOOKS}
    assert reads == {"refresh", "command", "ask_models"} and reads <= set(p.interface()["hooks"])
    assert all(isinstance(n, str) and 0 < len(n) <= 400 for n in p.INTERNAL_NOTES)
    for hook in ("use", "status"):  # the hooks its own package defines: each says what it is in its first sentence
        assert (getattr(module.OpenCodePlugin, hook).__doc__ or "").strip(), hook


def test_a_copy_the_registry_hands_out_shares_what_the_plugin_keeps():
    p = module.OpenCodePlugin()
    copy = p.with_(origin="the plugin directory's checkout")
    assert copy is not p and copy._rt is p._rt and copy.out is p.out
    assert type(p._rt).__name__ == "OpenCodeRun"


def test_its_versions_and_its_floor_are_pyprojects():
    project = PYPROJECT["project"]
    assert module.__version__ == project["version"] == "0.1.0"
    assert project["dependencies"] == ["liminal-libs>=1.62.0"]
    assert module.LIBS_FLOOR == module.MACHINE.LIBS_FLOOR == "1.62.0"
    assert project["entry-points"]["liminal.providers"] == {"opencode": "plugin_platform_opencode"}
    assert release(liminal_libs.__version__) >= release(module.LIBS_FLOOR)
    assert module.MACHINE.too_old() == ""
    changelog = (HERE / "CHANGELOG.md").read_text(encoding="utf-8")
    assert re.search(r"^## (\S+) \(", changelog, re.M).group(1) == module.__version__
