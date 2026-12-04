#!/usr/bin/env python3
"""Build the Skaynex cursor theme: cursors/Skaynex/ (Xcursor, every distribution).

Cursors are drawn as SVG on a 32-unit grid in the Skaynex style (a white glass
body with a dark rim and a soft shadow; the busy cursor carries a light that
turns) and rasterised at 24, 32, 48 and 64 px. The Xcursor files are written
directly, so no X11 tools are needed.

    pip install cairosvg pillow
    python3 tools/skaynex_cursors.py
"""

from __future__ import annotations

import io
import math
import struct
from dataclasses import dataclass, field
from pathlib import Path

import cairosvg
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "cursors" / "Skaynex"
SIZES = (24, 32, 48, 64)
ACCENT = "#ff7a93"      # the busy light: Crimson's soft tone reads on any wallpaper
RIM = "#0a0c12"
BODY_TOP, BODY_BOTTOM = "#ffffff", "#dfe3ec"

SVG_OPEN = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="32" height="32">'
INNER = "#ffffff"        # the light core of line cursors (text, crosshair)
GLOW = None              # a coloured glow instead of the drop shadow
DIAGONAL = False         # body gradient runs corner to corner


def defs() -> str:
    x2, y2 = ("1", "1") if DIAGONAL else ("0", "1")
    if GLOW:
        drop = f'<feDropShadow dx="0" dy="0" stdDeviation="1.1" flood-color="{GLOW}" flood-opacity="0.95"/>'
    else:
        drop = '<feDropShadow dx="0.4" dy="0.9" stdDeviation="0.8" flood-color="#000" flood-opacity="0.45"/>'
    return f"""<defs>
  <linearGradient id="body" x1="0" y1="0" x2="{x2}" y2="{y2}">
    <stop offset="0" stop-color="{BODY_TOP}"/><stop offset="1" stop-color="{BODY_BOTTOM}"/>
  </linearGradient>
  <filter id="shadow" x="-30%" y="-30%" width="160%" height="160%">{drop}</filter>
</defs>"""


# Every cursor style: (name, comment, body top, body bottom, rim, inner, accent, glow, diagonal).
STYLES = [
    ("Skaynex", "white glass", "#ffffff", "#dfe3ec", "#0a0c12", "#ffffff", "#ff7a93", None, False),
    ("Skaynex-Night-Cursors", "night glass: dark body, light rim", "#2a2f3e", "#0a0c12", "#f3f5fa", "#0a0c12", "#ff7a93", None, False),
    ("Skaynex-Neon-Cursors", "black with a glowing crimson rim", "#05060a", "#05060a", "#ff2e55", "#05060a", "#ff2e55", "#ff2e55", False),
    ("Skaynex-Aurora-Cursors", "crimson to amber, white rim", "#ff2e55", "#ff8a3d", "#ffffff", "#ff2e55", "#ffcf6b", None, True),
    ("Skaynex-Ice-Cursors", "ice blue glass", "#ffffff", "#c4e0ff", "#0a1a33", "#ffffff", "#62a8ff", None, False),
    ("Skaynex-Emerald-Cursors", "emerald", "#7df0c2", "#138a5c", "#04130d", "#ffffff", "#3ee6a0", None, True),
    ("Skaynex-Violet-Cursors", "violet", "#cfb3ff", "#6b42d6", "#120a24", "#ffffff", "#b48cff", None, True),
]


def glass(path: str, stroke: float = 1.3) -> str:
    return (f'<path d="{path}" fill="url(#body)" stroke="{RIM}" stroke-width="{stroke}" '
            f'stroke-linejoin="round" filter="url(#shadow)"/>')


def line(path: str, width: float = 1.6, colour: str | None = None) -> str:
    colour = colour or RIM
    return f'<path d="{path}" fill="none" stroke="{colour}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>'


ARROW = "M6 4.5v19l5-4.6 3.3 7.4 3.2-1.4-3.2-7.2H21z"
HAND = ("M12 15.5V6.8a1.9 1.9 0 0 1 3.8 0V13l.1-1.3a1.8 1.8 0 0 1 3.6.2v1.4a1.8 1.8 0 0 1 3.5.4v1.3"
        "a1.7 1.7 0 0 1 3.4.4V20c0 4.5-3.2 7.5-7.5 7.5h-1.4c-2.5 0-4.2-1-5.6-3l-3.6-5.2a1.9 1.9 0 0 1 3-2.3z")


def double_arrow(angle: float) -> str:
    """A two-headed resize arrow through the centre, rotated by `angle` degrees."""
    shape = "M3.5 16 9 10.5V14h14v-3.5l5.5 5.5L23 21.5V18H9v3.5z"
    return f'<g transform="rotate({angle} 16 16)">{glass(shape, 1.2)}</g>'


def spinner(frame: int, frames: int, cx: float = 16, cy: float = 16, r: float = 8.5, width: float = 3.2) -> str:
    start = 360 * frame / frames
    a0, a1 = math.radians(start), math.radians(start + 110)
    x0, y0 = cx + r * math.cos(a0), cy + r * math.sin(a0)
    x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{RIM}" stroke-width="{width + 1.4}" opacity="0.85"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{INNER}" stroke-width="{width}" opacity="0.9"/>'
            f'<path d="M{x0:.2f} {y0:.2f}A{r} {r} 0 0 1 {x1:.2f} {y1:.2f}" fill="none" stroke="{ACCENT}" '
            f'stroke-width="{width}" stroke-linecap="round"/>')


@dataclass
class Cursor:
    name: str
    hotspot: tuple[float, float]   # in 32-unit coordinates
    frames: list[str] = field(default_factory=list)
    delay: int = 0                 # ms per frame when animated
    aliases: tuple[str, ...] = ()


def cursors() -> list[Cursor]:
    frames = 12
    busy = [spinner(f, frames) for f in range(frames)]
    progress = [glass(ARROW) + spinner(f, frames, cx=22.5, cy=23, r=5, width=2.2) for f in range(frames)]
    return [
        Cursor("default", (6, 4.5), [glass(ARROW)],
               aliases=("left_ptr", "arrow", "top_left_arrow", "context-menu", "copy", "alias", "dnd-move", "dnd-copy")),
        Cursor("pointer", (13.9, 5), [glass(HAND)], aliases=("hand2", "hand1", "hand", "pointing_hand")),
        Cursor("text", (16, 16), [line("M12 6.5h3c.6 0 1 .4 1 1v17c0 .6.4 1 1 1h3M20 6.5h-3c-.6 0-1 .4-1 1M12 25.5h3c.6 0 1-.4 1-1", 3.6, RIM)
                                  + line("M12 6.5h3c.6 0 1 .4 1 1v17c0 .6.4 1 1 1h3M20 6.5h-3c-.6 0-1 .4-1 1M12 25.5h3c.6 0 1-.4 1-1", 1.6, INNER)],
               aliases=("xterm", "ibeam", "vertical-text")),
        Cursor("wait", (16, 16), busy, delay=55, aliases=("watch",)),
        Cursor("progress", (6, 4.5), progress, delay=55, aliases=("left_ptr_watch", "half-busy")),
        Cursor("crosshair", (16, 16), [line("M16 4v9M16 19v9M4 16h9M19 16h9", 3.6, RIM) + line("M16 4v9M16 19v9M4 16h9M19 16h9", 1.6, INNER)],
               aliases=("cross", "tcross", "cell", "plus")),
        Cursor("not-allowed", (16, 16), [f'<circle cx="16" cy="16" r="9.5" fill="none" stroke="{RIM}" stroke-width="5"/>'
                                         f'<circle cx="16" cy="16" r="9.5" fill="none" stroke="#ff5c7a" stroke-width="3"/>'
                                         + line("M9.3 22.7 22.7 9.3", 5, RIM) + line("M9.3 22.7 22.7 9.3", 3, "#ff5c7a")],
               aliases=("crossed_circle", "no-drop", "forbidden", "circle")),
        Cursor("move", (16, 16), [glass("M16 3.5 20.5 8H17.5v6.5H24V11.5L28.5 16 24 20.5V17.5H17.5V24H20.5L16 28.5 11.5 24H14.5V17.5H8V20.5L3.5 16 8 11.5V14.5H14.5V8H11.5z", 1.1)],
               aliases=("fleur", "all-scroll", "grabbing", "closedhand", "grab", "openhand", "size_all")),
        Cursor("ew-resize", (16, 16), [double_arrow(0)],
               aliases=("col-resize", "e-resize", "w-resize", "sb_h_double_arrow", "h_double_arrow", "size_hor", "left_side", "right_side", "split_h")),
        Cursor("ns-resize", (16, 16), [double_arrow(90)],
               aliases=("row-resize", "n-resize", "s-resize", "sb_v_double_arrow", "v_double_arrow", "size_ver", "top_side", "bottom_side", "split_v")),
        Cursor("nwse-resize", (16, 16), [double_arrow(45)],
               aliases=("nw-resize", "se-resize", "size_fdiag", "top_left_corner", "bottom_right_corner", "bd_double_arrow")),
        Cursor("nesw-resize", (16, 16), [double_arrow(-45)],
               aliases=("ne-resize", "sw-resize", "size_bdiag", "top_right_corner", "bottom_left_corner", "fd_double_arrow")),
        Cursor("help", (6, 4.5), [glass(ARROW) + f'<circle cx="22.5" cy="22.5" r="6" fill="{ACCENT}" stroke="{RIM}" stroke-width="1.3"/>'
                                  + '<text x="22.5" y="25.8" text-anchor="middle" font-family="DejaVu Sans, sans-serif" '
                                    'font-weight="700" font-size="9" fill="#ffffff">?</text>'],
               aliases=("question_arrow", "whats_this", "left_ptr_help")),
        Cursor("zoom-in", (13, 13), [f'<circle cx="13" cy="13" r="7.5" fill="url(#body)" stroke="{RIM}" stroke-width="1.6"/>'
                                     + line("M19 19l7 7", 4.2, RIM) + line("M19 19l7 7", 2.2, INNER) + line("M9.5 13h7M13 9.5v7", 1.8)],
               aliases=("zoom_in",)),
        Cursor("zoom-out", (13, 13), [f'<circle cx="13" cy="13" r="7.5" fill="url(#body)" stroke="{RIM}" stroke-width="1.6"/>'
                                      + line("M19 19l7 7", 4.2, RIM) + line("M19 19l7 7", 2.2, INNER) + line("M9.5 13h7", 1.8)],
               aliases=("zoom_out",)),
    ]


class Xcursor:
    """Writes the Xcursor file format: a header, a table of contents, then one
    image chunk (ARGB, premultiplied) per size and animation frame."""

    MAGIC, HEADER = b"Xcur", 16
    IMAGE_TYPE, IMAGE_HEADER = 0xFFFD0002, 36

    @classmethod
    def write(cls, path: Path, images: list[tuple[int, int, int, int, Image.Image]]) -> None:
        """images: (nominal size, x hotspot, y hotspot, delay ms, RGBA image)."""
        toc = 12 * len(images)
        position = cls.HEADER + toc
        chunks, table = [], []
        for nominal, xhot, yhot, delay, image in images:
            width, height = image.size
            pixels = bytearray()
            raw = image.tobytes()  # RGBA, row by row
            for i in range(0, len(raw), 4):
                r, g, b, a = raw[i:i + 4]
                pixels += struct.pack("<I", (a << 24) | (r * a // 255 << 16) | (g * a // 255 << 8) | (b * a // 255))
            chunk = struct.pack("<IIIIIIIII", cls.IMAGE_HEADER, cls.IMAGE_TYPE, nominal, 1,
                                width, height, xhot, yhot, delay) + bytes(pixels)
            table.append(struct.pack("<III", cls.IMAGE_TYPE, nominal, position))
            chunks.append(chunk)
            position += len(chunk)
        with path.open("wb") as handle:
            handle.write(cls.MAGIC + struct.pack("<III", cls.HEADER, 0x10000, len(images)))
            handle.write(b"".join(table))
            handle.write(b"".join(chunks))


def rasterise(svg_body: str, size: int) -> Image.Image:
    png = cairosvg.svg2png(bytestring=f"{SVG_OPEN}{defs()}{svg_body}</svg>".encode(), output_width=size, output_height=size)
    return Image.open(io.BytesIO(png)).convert("RGBA")


def build(comment: str = "glass") -> int:
    target = OUT / "cursors"
    target.mkdir(parents=True, exist_ok=True)
    for old in target.iterdir():
        old.unlink()
    count = 0
    for cursor in cursors():
        images = []
        for size in SIZES:
            scale = size / 32
            for frame in cursor.frames:
                images.append((size, round(cursor.hotspot[0] * scale), round(cursor.hotspot[1] * scale),
                               cursor.delay, rasterise(frame, size)))
        Xcursor.write(target / cursor.name, images)
        count += 1
        for alias in cursor.aliases:
            (target / alias).symlink_to(cursor.name)
            count += 1
    (OUT / "index.theme").write_text(f"[Icon Theme]\nName={OUT.name}\nComment=Skaynex cursors: {comment}\nInherits=Adwaita\n",
                                     encoding="utf-8")
    (OUT / "cursor.theme").write_text(f"[Icon Theme]\nInherits={OUT.name}\n", encoding="utf-8")
    return count


def preview(path: Path) -> None:
    shown = cursors()
    size, pad = 64, 22
    sheet = Image.new("RGB", (pad + len(shown) * (size + pad), size + 2 * pad), (43, 48, 62))
    for index, cursor in enumerate(shown):
        icon = rasterise(cursor.frames[0], size)
        sheet.paste(icon, (pad + index * (size + pad), pad), icon)
    sheet.save(path, optimize=True)


def use(style: tuple) -> None:
    global OUT, BODY_TOP, BODY_BOTTOM, RIM, INNER, ACCENT, GLOW, DIAGONAL
    name, _, BODY_TOP, BODY_BOTTOM, RIM, INNER, ACCENT, GLOW, DIAGONAL = style
    OUT = ROOT / "cursors" / name


if __name__ == "__main__":
    for style in STYLES:
        use(style)
        print(f"wrote {OUT.relative_to(ROOT)} ({build(style[1])} cursor names)")
        slug = "" if style[0] == "Skaynex" else "-" + style[0].split("-")[1].lower()
        preview(ROOT / "docs" / f"cursors{slug}.png")
