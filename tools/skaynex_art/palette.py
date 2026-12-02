"""The Skaynex colour system: one neutral glass base and four accent variants.

Every variant shares the same surfaces, text and ANSI ramp, so switching accent
never changes contrast or legibility; only the light changes colour.
"""

from __future__ import annotations

from dataclasses import dataclass, field

RGB = tuple[int, int, int]


def hex_to_rgb(value: str) -> RGB:
    value = value.lstrip("#")
    return int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16)


@dataclass(frozen=True)
class Surfaces:
    """Near-black neutrals with a cold cast, ordered from deepest to highest."""

    void: str = "#06070b"
    base: str = "#0a0c12"
    raised: str = "#11141c"
    overlay: str = "#181c26"
    line: str = "#232836"
    muted: str = "#606a80"
    subtle: str = "#9aa3b8"
    text: str = "#e8ebf3"
    bright: str = "#ffffff"


@dataclass(frozen=True)
class AnsiRamp:
    """A full terminal palette, tuned to sit beside any of the accents."""

    red: str = "#ff5c7a"
    green: str = "#3ee6a0"
    yellow: str = "#ffcf6b"
    orange: str = "#ff9a5c"
    blue: str = "#62a8ff"
    magenta: str = "#b48cff"
    cyan: str = "#4fdcf0"
    brown: str = "#9a7e6a"
    bright_red: str = "#ff8ca0"
    bright_green: str = "#7df0c2"
    bright_yellow: str = "#ffe09a"
    bright_blue: str = "#94c4ff"
    bright_magenta: str = "#cfb3ff"
    bright_cyan: str = "#8ae9f6"


@dataclass(frozen=True)
class Accent:
    """One variant's light.

    primary    focus, selection, active border, links
    soft       accent text on dark glass (higher contrast than primary)
    deep       selection fill sunk into the glass
    companion  the second hue of the wallpaper glow and border gradients
    """

    key: str
    title: str
    primary: str
    soft: str
    deep: str
    companion: str
    tagline: str

    def rgb(self, name: str) -> RGB:
        return hex_to_rgb(getattr(self, name))


@dataclass(frozen=True)
class Palette:
    accent: Accent
    surfaces: Surfaces = field(default_factory=Surfaces)
    ansi: AnsiRamp = field(default_factory=AnsiRamp)

    @property
    def key(self) -> str:
        return self.accent.key

    @property
    def is_frost(self) -> bool:
        """Frost (day) palettes have light surfaces."""
        r, g, b = hex_to_rgb(self.surfaces.void)
        return (r + g + b) / 3 > 160


CRIMSON = Accent("crimson", "Crimson", "#ff2e55", "#ff7a93", "#3d0a17", "#ff8a3d",
                 "a red signal through the night")
ICE = Accent("ice", "Ice", "#7cc4ff", "#b5dcff", "#0f2236", "#5ef0e0",
             "moonlight on frozen glass")
EMERALD = Accent("emerald", "Emerald", "#2ee6a6", "#86f2cb", "#082a20", "#3fc8ff",
                 "aurora over a quiet horizon")
VIOLET = Accent("violet", "Violet", "#9b7bff", "#c7b6ff", "#1d1238", "#ff5cc8",
                "electric dusk")

VARIANTS: dict[str, Palette] = {accent.key: Palette(accent) for accent in (CRIMSON, ICE, EMERALD, VIOLET)}
DEFAULT_VARIANT = "crimson"
