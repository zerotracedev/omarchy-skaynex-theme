"""Frost: Skaynex by day.

The same glass and the same lights, on frosted white instead of night. Surfaces
are cool near-whites, text is a deep ink, and each light is moved *down* in
lightness until it reads on white with measured contrast (the night palette
moves it up). Selection becomes a pale tint of the light instead of a deep one.
"""

from __future__ import annotations

from dataclasses import replace

from .derive import contrast, hex_to_hls, hls_to_hex
from .palette import Accent, AnsiRamp, Palette, Surfaces

FROST_SURFACES = Surfaces(
    void="#f7f8fb",     # the brightest field: wallpaper sky, editor background
    base="#eef1f6",     # windows and the bar
    raised="#ffffff",   # cards and popovers float above, in pure white
    overlay="#e3e7ef",
    line="#cdd3de",
    muted="#8a93a6",
    subtle="#545d70",
    text="#151922",
    bright="#05070b",
)

# A terminal palette that holds on white: the night ramp's hues, each darkened
# until it reaches 4.5:1 on white (see frost_ansi below).
_FROST_ANSI_SEED = AnsiRamp(
    red="#d1243f", green="#11895c", yellow="#a86b00", orange="#c2501c", blue="#1f63d1",
    magenta="#7b45d6", cyan="#007f99", brown="#7a5c45",
    bright_red="#e5455d", bright_green="#1aa874", bright_yellow="#c78a12", bright_blue="#3a7ee8",
    bright_magenta="#955fec", bright_cyan="#0f9bb8",
)

PRIMARY_ON_WHITE = 4.5   # focus, selection rims, links
SOFT_ON_WHITE = 7.0      # accent text on frosted glass


def _darken_to(colour: str, target: float, background: str, floor: float = 0.18) -> str:
    h, l, s = hex_to_hls(colour)
    s = max(s, 0.5) if s >= 0.2 else s
    while contrast(hls_to_hex(h, l, s), background) < target and l > floor:
        l -= 0.01
    return hls_to_hex(h, l, s)


def _frost_ansi() -> AnsiRamp:
    values = {name: _darken_to(value, 4.5, "#ffffff") for name, value in vars(_FROST_ANSI_SEED).items()}
    return AnsiRamp(**values)


def frost_accent(accent: Accent) -> Accent:
    base = FROST_SURFACES.base
    primary = _darken_to(accent.primary, PRIMARY_ON_WHITE, base)
    soft = _darken_to(accent.primary, SOFT_ON_WHITE, base)
    h, _, s = hex_to_hls(accent.primary)
    deep = hls_to_hex(h, 0.90, min(0.85, max(s, 0.4)))          # a pale tint for selection
    companion = _darken_to(accent.companion, PRIMARY_ON_WHITE - 0.5, base)
    return replace(accent, primary=primary, soft=soft, deep=deep, companion=companion,
                   title=accent.title)


def frost(palette: Palette) -> Palette:
    """The Frost version of a night palette."""
    return Palette(frost_accent(palette.accent), FROST_SURFACES, FROST_ANSI)


FROST_ANSI = _frost_ansi()
