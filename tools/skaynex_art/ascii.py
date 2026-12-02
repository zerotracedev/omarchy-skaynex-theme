"""The Skaynex mark as terminal art, for the fastfetch greeting.

A planet rising over the bottom edge with its upper rim lit and a star above
it, rasterised from geometry into half-block characters (each character cell
holds two square pixels). Colour slots: $1 the planet's dark body, $2 the lit
rim, $3 the star.
"""

from __future__ import annotations

import math

COLUMNS, ROWS = 32, 15  # characters; the pixel grid is COLUMNS x ROWS*2

EMPTY, BODY, RIM, STAR = 0, 1, 2, 3
HALF_BLOCKS = {(False, False): " ", (True, False): "▀", (False, True): "▄", (True, True): "█"}


class MarkRaster:
    planet_centre = (16.0, 40.0)
    planet_radius = 24.0
    rim_width = 2.2
    rim_arc = math.radians(62)  # lit up to this angle either side of the top
    star_centre = (25.0, 5.0)
    star_reach = 3.6

    def pixel(self, x: float, y: float) -> int:
        if self.in_star(x, y):
            return STAR
        cx, cy = self.planet_centre
        distance = math.hypot(x - cx, y - cy)
        if distance > self.planet_radius:
            return EMPTY
        angle = abs(math.atan2(x - cx, cy - y))
        if distance >= self.planet_radius - self.rim_width and angle <= self.rim_arc:
            return RIM
        return BODY

    def in_star(self, x: float, y: float) -> bool:
        dx, dy = abs(x - self.star_centre[0]), abs(y - self.star_centre[1])
        arm = (dx <= 0.55 and dy <= self.star_reach) or (dy <= 0.55 and dx <= self.star_reach)
        return arm or dx + dy <= 1.3

    def render(self) -> str:
        lines = []
        for row in range(ROWS):
            out, current = [], None
            for column in range(COLUMNS):
                top = self.pixel(column + 0.5, row * 2 + 0.5)
                bottom = self.pixel(column + 0.5, row * 2 + 1.5)
                glyph = HALF_BLOCKS[(top != EMPTY, bottom != EMPTY)]
                # One colour per cell: the brighter element wins over the body.
                colour = max(top, bottom)
                if glyph != " " and colour != current:
                    out.append(f"${colour}")
                    current = colour
                out.append(glyph)
            lines.append("".join(out).rstrip())
        while lines and not lines[0].strip():
            lines.pop(0)
        return "\n".join(lines) + "\n"


def mark_text() -> str:
    return MarkRaster().render()


if __name__ == "__main__":
    print(mark_text().replace("$1", "").replace("$2", "").replace("$3", ""))
