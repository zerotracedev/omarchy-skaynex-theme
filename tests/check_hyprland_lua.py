#!/usr/bin/env python3
"""Run every variant's hyprland.lua in a real Lua VM against stub `hl` and `o`
objects, and check every option, animation and curve it uses.

Omarchy does not catch errors in a theme's hyprland.lua, so a typo there would
surface as a Hyprland config error at login. This catches it at build time.

    pip install lupa
    python3 tests/check_hyprland_lua.py
"""

from __future__ import annotations

import sys
from pathlib import Path

try:
    from lupa import LuaRuntime
except ImportError:  # pragma: no cover - developer tool
    sys.exit("lupa is required: pip install lupa")

ROOT = Path(__file__).resolve().parent.parent

# Hyprland options this theme may set (dotted paths).
KNOWN_OPTIONS = {
    "general.gaps_in", "general.gaps_out", "general.border_size",
    "general.col.active_border", "general.col.inactive_border",
    "group.col.border_active", "group.col.border_inactive",
    "decoration.rounding", "decoration.rounding_power",
    "decoration.dim_inactive", "decoration.dim_strength",
    "decoration.shadow.enabled", "decoration.shadow.range", "decoration.shadow.render_power",
    "decoration.shadow.offset", "decoration.shadow.color", "decoration.shadow.color_inactive",
    "decoration.blur.enabled", "decoration.blur.size", "decoration.blur.passes", "decoration.blur.noise",
    "decoration.blur.contrast", "decoration.blur.brightness", "decoration.blur.vibrancy",
    "decoration.blur.vibrancy_darkness", "decoration.blur.new_optimizations", "decoration.blur.xray",
    "decoration.blur.ignore_opacity", "decoration.blur.special", "decoration.blur.popups",
    "decoration.blur.popups_ignorealpha",
    "animations.enabled",
}
# Values that are tables but are one option, not a section.
VALUE_TABLES = {"general.col.active_border", "group.col.border_active", "decoration.shadow.offset"}

KNOWN_LEAVES = {
    "global", "windows", "windowsIn", "windowsOut", "windowsMove", "layers", "layersIn", "layersOut",
    "fade", "fadeIn", "fadeOut", "fadeSwitch", "fadeShadow", "fadeDim", "fadeLayers", "fadeLayersIn",
    "fadeLayersOut", "border", "borderangle", "workspaces", "workspacesIn", "workspacesOut",
    "specialWorkspace", "specialWorkspaceIn", "specialWorkspaceOut", "zoomFactor", "monitorAdded",
}
KNOWN_STYLES = {"popin", "slide", "slidevert", "slidefade", "slidefadevert", "fade", "gnomed", "loop", "once"}
BUILTIN_CURVES = {"default", "linear"}
LAYER_RULE_KEYS = {"match", "blur", "blur_popups", "ignore_alpha"}
WINDOW_RULE_KEYS = {"opacity", "tag", "match"}

STUBS = """
calls = { config = {}, curves = {}, animations = {}, layer_rules = {}, windows = {}, envs = {} }
hl = {
  config = function(t) table.insert(calls.config, t) end,
  curve = function(name, spec) calls.curves[name] = spec end,
  animation = function(t) table.insert(calls.animations, t) end,
  layer_rule = function(t) table.insert(calls.layer_rules, t) end,
  window_rule = function(t) table.insert(calls.windows, { match = t.match, rules = t }) end,
  env = function(name, value) table.insert(calls.envs, { name = name, value = value }) end,
}
o = { window = function(match, rules) table.insert(calls.windows, { match = match, rules = rules }) end }
"""


class HyprlandLuaCheck:
    def __init__(self, path: Path):
        self.path = path
        self.errors: list[str] = []

    def run(self) -> list[str]:
        lua = LuaRuntime(unpack_returned_tuples=True)
        lua.execute(STUBS)
        try:
            lua.execute(self.path.read_text(encoding="utf-8"))
        except Exception as error:  # lupa raises LuaError / LuaSyntaxError
            return [f"lua error: {error}"]
        calls = lua.globals().calls
        for table in calls.config.values():
            self.check_options(table, "")
        self.check_animations(calls)
        self.check_rules(calls)
        return self.errors

    def check_options(self, table, prefix: str) -> None:
        for key, value in table.items():
            path = f"{prefix}{key}"
            is_table = hasattr(value, "items")
            if is_table and path not in VALUE_TABLES:
                self.check_options(value, path + ".")
            elif path not in KNOWN_OPTIONS:
                self.errors.append(f"unknown option {path}")

    def check_animations(self, calls) -> None:
        curves = set(calls.curves.keys()) | BUILTIN_CURVES
        for spec in calls.animations.values():
            leaf = spec["leaf"]
            if leaf not in KNOWN_LEAVES:
                self.errors.append(f"unknown animation leaf {leaf}")
            if spec["bezier"] is not None and spec["bezier"] not in curves:
                self.errors.append(f"{leaf}: undefined curve {spec['bezier']}")
            style = spec["style"]
            if style is not None and style.split()[0] not in KNOWN_STYLES:
                self.errors.append(f"{leaf}: unknown style {style}")
        for name, spec in calls.curves.items():
            points = list(spec["points"].values())
            if len(points) != 2 or any(len(list(p.values())) != 2 for p in points):
                self.errors.append(f"curve {name} needs two control points")

    def check_rules(self, calls) -> None:
        for rule in calls.layer_rules.values():
            unknown = set(rule.keys()) - LAYER_RULE_KEYS
            if unknown:
                self.errors.append(f"layer rule keys {sorted(unknown)}")
        for window in calls.windows.values():
            unknown = set(window["rules"].keys()) - WINDOW_RULE_KEYS
            if unknown:
                self.errors.append(f"window rule keys {sorted(unknown)}")


def main() -> int:
    files = sorted(ROOT.glob("variants/*/hyprland.lua")) + sorted(ROOT.glob("hyprland/*/skaynex.lua"))
    if not files:
        print("no variants/*/hyprland.lua; run tools/build.py first")
        return 1
    failed = False
    for path in files:
        errors = HyprlandLuaCheck(path).run()
        status = "ok" if not errors else "FAIL"
        print(f"{status:4} {path.relative_to(ROOT)}")
        for error in errors:
            print(f"     {error}")
        failed |= bool(errors)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
