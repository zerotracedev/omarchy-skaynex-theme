"""Derive a full Skaynex accent from any single colour.

A colour picked by hand is rarely usable as-is on dark glass: a deep navy
disappears, a pale yellow washes everything out. The derivation keeps the
colour's hue and character but moves its lightness until it meets measured
contrast targets (WCAG relative luminance) against the theme's surfaces, then
builds the soft, deep and companion tones around it the way the four hand-tuned
accents are built.
"""

from __future__ import annotations

import colorsys
import re
from dataclasses import replace

from .palette import VARIANTS, Accent, Palette, Surfaces, hex_to_rgb

HEX_PATTERN = re.compile(r"^#?([0-9a-fA-F]{6}|[0-9a-fA-F]{3})$")

# Contrast targets against the base surface.
PRIMARY_CONTRAST = 4.5   # focus rings, selected rows, active borders
SOFT_CONTRAST = 8.0      # accent-coloured text on glass
COMPANION_CONTRAST = 4.0

# Hues (in degrees) where a rotated companion turns muddy (olive and khaki on
# dark glass); a companion landing here is rotated the other way instead.
MUDDY_HUES = (55.0, 135.0)
COMPANION_TURN = 35.0


def normalise_hex(value: str) -> str:
    match = HEX_PATTERN.match(value.strip())
    if not match:
        raise ValueError(f"not a colour: {value!r} (use #rrggbb)")
    digits = match.group(1)
    if len(digits) == 3:
        digits = "".join(c * 2 for c in digits)
    return f"#{digits.lower()}"


def luminance(rgb: tuple[int, int, int]) -> float:
    def channel(c: int) -> float:
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (channel(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a: str, b: str) -> float:
    la, lb = sorted((luminance(hex_to_rgb(a)), luminance(hex_to_rgb(b))), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def hls_to_hex(h: float, l: float, s: float) -> str:
    r, g, b = colorsys.hls_to_rgb(h % 1.0, min(1.0, max(0.0, l)), min(1.0, max(0.0, s)))
    return "#{:02x}{:02x}{:02x}".format(round(r * 255), round(g * 255), round(b * 255))


def hex_to_hls(value: str) -> tuple[float, float, float]:
    r, g, b = (c / 255 for c in hex_to_rgb(value))
    return colorsys.rgb_to_hls(r, g, b)


class AccentDeriver:
    def __init__(self, surfaces: Surfaces = Surfaces()):
        self.base = surfaces.base

    def lift(self, h: float, l: float, s: float, target: float, ceiling: float = 0.86) -> str:
        """Raise lightness until the colour reaches the contrast target on the base."""
        while contrast(hls_to_hex(h, l, s), self.base) < target and l < ceiling:
            l += 0.01
        return hls_to_hex(h, l, s)

    def derive(self, colour: str, *, key: str = "custom", title: str = "Custom") -> Accent:
        colour = normalise_hex(colour)
        h, l, s = hex_to_hls(colour)
        neutral = s < 0.20  # greys and near-greys stay grey: their saturation is kept, not boosted

        # Primary: the user's colour, kept vivid, lifted only as far as needed.
        if not neutral:
            s = max(s, 0.55)
        l = min(max(l, 0.42), 0.74)
        primary = self.lift(h, l, s, PRIMARY_CONTRAST)
        _, primary_l, _ = hex_to_hls(primary)

        # Soft: the same light, paler, for text on glass.
        soft = self.lift(h, primary_l + (1 - primary_l) * 0.45, s * 0.92, SOFT_CONTRAST, ceiling=0.93)

        # Deep: the colour sunk into the glass, dark enough for white text on it.
        deep = hls_to_hex(h, 0.13, min(s, 0.62))

        # Companion: a neighbouring hue for gradients, steered clear of mud.
        companion_hue = self.companion_hue(h * 360) / 360
        companion = self.lift(companion_hue, primary_l, s * (0.5 if neutral else 0.95), COMPANION_CONTRAST)

        return Accent(key, title, primary, soft, deep, companion, f"your own light, {colour}")

    @staticmethod
    def companion_hue(hue: float) -> float:
        turned = (hue + COMPANION_TURN) % 360
        if MUDDY_HUES[0] <= turned <= MUDDY_HUES[1]:
            turned = (hue - COMPANION_TURN) % 360
        return turned


# More lights, built on demand from one colour each (nothing extra is shipped).
NAMED_LIGHTS = {
    "amber": ("#ffb02e", "a lamp left on in the dark"),
    "rose": ("#ff6fae", "neon bloom after rain"),
    "ocean": ("#1fa2ff", "deep water, lit from above"),
    "lime": ("#a3e635", "a signal in the undergrowth"),
    "coral": ("#ff7a59", "warm light on a cold night"),
    "mono": ("#c8ced8", "silver and shadow"),
}


def resolve_palette(spec: str) -> Palette:
    """A shipped accent (crimson, ice, emerald, violet), a named light (amber,
    rose, ocean, lime, coral, mono) or any #rrggbb colour."""
    key = spec.strip().lower()
    if key.endswith("-frost"):  # the day version of any light: crimson-frost, #ff8800-frost
        from .frost import frost
        return frost(resolve_palette(key.removesuffix("-frost")))
    if key in VARIANTS:
        return VARIANTS[key]
    if key in NAMED_LIGHTS:
        colour, tagline = NAMED_LIGHTS[key]
        accent = AccentDeriver().derive(colour, key=key, title=key.title())
        return Palette(replace(accent, tagline=tagline))
    return Palette(AccentDeriver().derive(spec))
