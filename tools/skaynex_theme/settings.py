"""Skaynex settings: one small file, ~/.config/skaynex/config.

    accent = crimson          # crimson, ice, emerald, violet or #rrggbb
    glass  = balanced         # off, soft, balanced, strong
    motion = lively           # lively, calm, off
    gaps   = normal           # compact, normal, wide
    corners = 14              # 0 - 24
    mode   = auto             # auto (follow the system's light/dark), night, frost

Each choice is a word, and each word stands for a set of measured values that
belong together (a stronger blur comes with more see-through surfaces), so no
combination of settings can look half-finished. The file survives updates;
unknown keys and bad values are reported and fall back to the defaults.
"""

from __future__ import annotations

from dataclasses import dataclass, fields, replace
from pathlib import Path

from skaynex_art.derive import NAMED_LIGHTS, normalise_hex
from skaynex_art.palette import VARIANTS

ACCENTS = tuple(VARIANTS)

CONFIG_PATH = Path.home() / ".config" / "skaynex" / "config"


def parse_schedule(value: str) -> list[tuple[int, int, str]]:
    """'6-11:ice,11-17:emerald' -> [(6, 11, 'ice'), (11, 17, 'emerald')]. Spans may wrap midnight."""
    spans = []
    for part in value.split(","):
        try:
            hours, light = part.split(":")
            start, end = (int(h) for h in hours.split("-"))
        except ValueError:
            raise ValueError(f"schedule part '{part}' must look like 6-11:ice") from None
        if not (0 <= start <= 23 and 0 <= end <= 24) or start == end:
            raise ValueError(f"schedule part '{part}' has impossible hours")
        if light not in VARIANTS and light not in NAMED_LIGHTS:
            raise ValueError(f"schedule part '{part}': unknown light '{light}'")
        spans.append((start, end, light))
    return spans


def light_for_hour(schedule: str, hour: int) -> str | None:
    for start, end, light in parse_schedule(schedule):
        if (start < end and start <= hour < end) or (start > end and (hour >= start or hour < end)):
            return light
    return None


@dataclass(frozen=True)
class GlassLevel:
    blur: bool
    blur_size: int
    blur_passes: int
    window_opacity: str      # Hyprland "active inactive" for see-through apps
    terminal_alpha: float    # terminal background alpha (text stays opaque)
    bar_alpha: float         # Omarchy bar strip
    card_alpha: float        # menus, launcher, notifications
    gnome_terminal: int      # GNOME Terminal background transparency, percent
    gnome_bar_alpha: float   # Open Bar background alpha


GLASS = {
    "off": GlassLevel(False, 8, 3, "1 1", 1.0, 0.94, 0.96, 0, 0.95),
    "soft": GlassLevel(True, 6, 2, "0.97 0.93", 0.92, 0.72, 0.76, 5, 0.72),
    "balanced": GlassLevel(True, 8, 3, "0.94 0.88", 0.84, 0.55, 0.62, 10, 0.55),
    "strong": GlassLevel(True, 10, 4, "0.88 0.80", 0.74, 0.40, 0.50, 18, 0.40),
}
MOTION = {"lively": 1.0, "calm": 1.45, "off": 0.0}  # animation duration factor; 0 = off
GAPS = {"compact": (3, 8), "normal": (6, 14), "wide": (10, 22)}
CORNERS_RANGE = (0, 24)
MODES = ("auto", "night", "frost")  # auto: Frost when the system is light, night when dark


@dataclass(frozen=True)
class Settings:
    accent: str = "crimson"
    glass: str = "balanced"
    motion: str = "lively"
    gaps: str = "normal"
    corners: int = 14
    mode: str = "auto"
    # Time of day: "HH-HH light" spans used by `skaynex auto`.
    schedule: str = "6-11:ice,11-17:emerald,17-21:crimson,21-6:violet"

    # Reading and writing --------------------------------------------------- #

    @classmethod
    def load(cls, path: Path = CONFIG_PATH) -> "Settings":
        settings = cls()
        if not path.exists():
            return settings
        for number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, rest = (part.strip() for part in line.split("=", 1))
            # The value is the first word: what follows is a comment. (A colour
            # value starts with '#' too, which is why comments are not cut at '#'.)
            value = rest.split()[0] if rest else ""
            try:
                settings = settings.with_value(key, value)
            except ValueError as error:
                print(f"skaynex: {path}:{number}: {error}; using the default")
        return settings

    def save(self, path: Path = CONFIG_PATH) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            "# Skaynex settings. Change them with `skaynex set <key> <value>` or the\n"
            "# Skaynex Settings app, or edit this file and run `skaynex apply`.\n"
            f"accent = {self.accent}\n"
            f"glass = {self.glass}          # off, soft, balanced, strong\n"
            f"motion = {self.motion}        # lively, calm, off\n"
            f"gaps = {self.gaps}            # compact, normal, wide\n"
            f"corners = {self.corners}      # 0 - 24\n"
            f"mode = {self.mode}           # auto (follow light/dark), night, frost\n"
            f"schedule = {self.schedule}   # skaynex auto: hour-hour:light,...\n",
            encoding="utf-8",
        )

    def with_value(self, key: str, value: str) -> "Settings":
        names = {field.name for field in fields(self)}
        if key not in names:
            raise ValueError(f"unknown setting '{key}' (settings: {', '.join(sorted(names))})")
        choices = {"glass": GLASS, "motion": MOTION, "gaps": GAPS, "mode": MODES}
        if key in choices and value not in choices[key]:
            raise ValueError(f"{key} must be one of: {', '.join(choices[key])}")
        if key == "accent" and value not in ACCENTS and value not in NAMED_LIGHTS:
            value = normalise_hex(value)  # raises ValueError for anything else
        if key == "schedule":
            parse_schedule(value)  # raises ValueError if malformed
        if key == "corners":
            if not value.isdigit() or not CORNERS_RANGE[0] <= int(value) <= CORNERS_RANGE[1]:
                raise ValueError(f"corners must be a number from {CORNERS_RANGE[0]} to {CORNERS_RANGE[1]}")
            return replace(self, corners=int(value))
        return replace(self, **{key: value})

    # Template values ------------------------------------------------------- #

    def values(self) -> dict[str, str]:
        glass = GLASS[self.glass]
        pace = MOTION[self.motion]
        gaps_in, gaps_out = GAPS[self.gaps]
        lua_bool = lambda flag: "true" if flag else "false"  # noqa: E731
        return {
            "blur_enabled": lua_bool(glass.blur),
            "blur_size": str(glass.blur_size),
            "blur_passes": str(glass.blur_passes),
            "window_opacity": glass.window_opacity,
            "terminal_alpha": f"{glass.terminal_alpha:.2f}",
            "bar_alpha": f"{glass.bar_alpha:.2f}",
            "card_alpha": f"{glass.card_alpha:.2f}",
            "popup_alpha": f"{min(1.0, glass.card_alpha + 0.06):.2f}",
            "polkit_alpha": f"{min(1.0, glass.card_alpha + 0.10):.2f}",
            "lock_alpha": f"{max(0.3, glass.card_alpha - 0.12):.2f}",
            "gnome_terminal_transparency": str(glass.gnome_terminal),
            "gnome_terminal_glass": lua_bool(glass.gnome_terminal > 0),
            "gnome_bar_alpha": f"{glass.gnome_bar_alpha:.2f}",
            "motion_enabled": lua_bool(pace > 0),
            "motion_pace": f"{pace or 1.0:.2f}",
            # The same alphas as percent (Rofi) and as a two-digit hex suffix (Mako).
            "bar_alpha_pct": f"{round(glass.bar_alpha * 100)}",
            "card_alpha_pct": f"{round(glass.card_alpha * 100)}",
            "card_alpha_hex": f"{round(glass.card_alpha * 255):02x}",
            "gaps_in": str(gaps_in),
            "gaps_out": str(gaps_out),
            "corners": str(self.corners),
            "corners_small": str(max(0, self.corners - 2)),
        }
