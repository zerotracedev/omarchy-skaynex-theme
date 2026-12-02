"""Paint Skaynex icons as standalone SVG documents (64x64 canvas).

The style follows the desktop: dark glass first, colour as light. Panes are
near-black glass; the accent lives only where light would be, in the rim, in a
glow falling from the top edge, and in the symbol, which carries a soft halo.
Small sizes (16 and 24 px) get their own simplified drawings with heavier
lines instead of a shrunken copy of the large one.
"""

from __future__ import annotations

from dataclasses import dataclass

from skaynex_art.palette import Palette

from .glyphs import glyph

SVG_OPEN = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">'

FOLDER_BACK = ('M8 12.5A3.5 3.5 0 0 1 11.5 9h11.3c1 0 1.9.4 2.6 1.1L28.3 13H52.5A3.5 3.5 0 0 1 56 16.5V48'
               'a3.5 3.5 0 0 1-3.5 3.5h-41A3.5 3.5 0 0 1 8 48z')
FOLDER_FRONT = 'M10.5 23.5h43A4.5 4.5 0 0 1 58 28v21a4.5 4.5 0 0 1-4.5 4.5h-43A4.5 4.5 0 0 1 6 49V28a4.5 4.5 0 0 1 4.5-4.5z'
FOLDER_FRONT_OPEN = ('M9.5 27h49.2a2.5 2.5 0 0 1 2.4 3.1l-4.4 19.8A4.5 4.5 0 0 1 52.3 53.5H10.6a4 4 0 0 1-4-3.5'
                     'L5 31.5A4 4 0 0 1 9.5 27z')
PAGE = 'M15 5h23l13 13v37a4 4 0 0 1-4 4H15a4 4 0 0 1-4-4V9a4 4 0 0 1 4-4z'
TILE = 'M20 4h24c9 0 16 7 16 16v24c0 9-7 16-16 16H20C11 60 4 53 4 44V20C4 11 11 4 20 4z'


@dataclass(frozen=True)
class Label:
    """A document's type: its colour, a short text, and/or a symbol."""

    colour: str
    text: str = ""
    symbol: str = ""


class IconPainter:
    def __init__(self, palette: Palette):
        self.p = palette
        self.s = palette.surfaces
        self.a = palette.accent
        self.ansi = palette.ansi

    # Shared defs ---------------------------------------------------------- #

    def defs(self) -> str:
        s, a = self.s, self.a
        # Frost is white glass: the pane is lit from above, the accent is a
        # faint glow and a thin rim, shadows are soft, symbols are ink-deep.
        frost = self.p.is_frost
        back = (s.overlay, s.line) if frost else (s.line, s.raised)
        pane = (s.raised, s.overlay) if frost else (s.overlay, s.base)
        glow = 0.14 if frost else 0.55
        rim = (a.primary, a.primary, a.companion, 0.45 if frost else 0.7)
        if not frost:
            rim = (a.soft, a.primary, a.companion, 0.7)
        sym = (a.primary, a.primary, a.soft) if frost else ("#ffffff", a.soft, a.primary)
        self.shadow = 0.16 if frost else 0.55
        return f"""<defs>
  <linearGradient id="back" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{back[0]}"/><stop offset="1" stop-color="{back[1]}"/>
  </linearGradient>
  <linearGradient id="pane" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{pane[0]}"/><stop offset="1" stop-color="{pane[1]}"/>
  </linearGradient>
  <linearGradient id="glow" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{a.primary}" stop-opacity="{glow}"/>
    <stop offset="0.55" stop-color="{a.primary}" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="rim" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{rim[0]}"{' stop-opacity="0.55"' if frost else ''}/>
    <stop offset="0.5" stop-color="{rim[1]}"{' stop-opacity="0.35"' if frost else ''}/>
    <stop offset="1" stop-color="{rim[2]}" stop-opacity="{rim[3]}"/>
  </linearGradient>
  <linearGradient id="sym" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{sym[0]}"/>
    <stop offset="0.35" stop-color="{sym[1]}"/>
    <stop offset="1" stop-color="{sym[2]}"/>
  </linearGradient>
  <linearGradient id="sheen" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#ffffff" stop-opacity="0.14"/>
    <stop offset="0.45" stop-color="#ffffff" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="paper" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#f4f6fb"/><stop offset="1" stop-color="#cfd5e2"/>
  </linearGradient>
  <filter id="drop" x="-20%" y="-20%" width="140%" height="150%">
    <feDropShadow dx="0" dy="1.8" stdDeviation="1.8" flood-color="#000000" flood-opacity="{self.shadow}"/>
  </filter>
  <filter id="halo" x="-50%" y="-50%" width="200%" height="200%">
    <feGaussianBlur stdDeviation="1.6"/>
  </filter>
</defs>"""

    def svg(self, body: str) -> str:
        return f"{SVG_OPEN}\n{self.defs()}\n{body}\n</svg>\n"

    def glass(self, shape: str, *, rim_width: float = 1.3) -> str:
        """A dark pane with light falling in from its top edge and a lit rim."""
        return (f'<path d="{shape}" fill="url(#pane)" filter="url(#drop)"/>'
                f'<path d="{shape}" fill="url(#glow)"/>'
                f'<path d="{shape}" fill="url(#sheen)"/>'
                f'<path d="{shape}" fill="none" stroke="url(#rim)" stroke-width="{rim_width}"/>')

    def lit_symbol(self, name: str, *, x: float, y: float, size: float, stroke: float = 2.0,
                   colour: str = "url(#sym)", halo: str | None = None) -> str:
        """A symbol with a soft halo of the accent behind it."""
        halo_colour = halo or self.a.primary
        return (f'<g filter="url(#halo)" opacity="{0.3 if self.p.is_frost else 0.75}">'
                f'{glyph(name, x=x, y=y, size=size, colour=halo_colour, stroke=stroke + 0.6)}</g>'
                f'{glyph(name, x=x, y=y, size=size, colour=colour, stroke=stroke)}')

    # Folders ------------------------------------------------------------- #

    def folder(self, symbol: str | None = None, *, open_: bool = False) -> str:
        back = f'<path d="{FOLDER_BACK}" fill="url(#back)" stroke="{self.s.line}" stroke-width="0.8"/>'
        paper = '<rect x="13.5" y="17.5" width="37" height="20" rx="2" fill="url(#paper)" opacity="0.92"/>'
        front = self.glass(FOLDER_FRONT_OPEN if open_ else FOLDER_FRONT)
        edge = '' if open_ else f'<path d="M12 24.3h40" stroke="{self.a.soft}" stroke-width="1.1" stroke-linecap="round" opacity="0.9"/>'
        mark = self.lit_symbol(symbol, x=22.5, y=29, size=19) if symbol else ""
        return self.svg(back + paper + front + edge + mark)

    def folder_small(self, symbol: str | None = None) -> str:
        """16-24 px: no paper, a heavier rim, a larger symbol."""
        back = f'<path d="{FOLDER_BACK}" fill="url(#back)"/>'
        front = self.glass(FOLDER_FRONT, rim_width=2.6)
        mark = glyph(symbol, x=20, y=26, size=24, colour=self.a.soft, stroke=3.4) if symbol else ""
        return self.svg(back + front + mark)

    # Documents ------------------------------------------------------------ #

    def document(self, label: Label) -> str:
        s = self.s
        sheet = self.glass(PAGE, rim_width=1.2)
        fold = (f'<path d="M38 5v9a4 4 0 0 0 4 4h9z" fill="{s.line}"/>'
                f'<path d="M38 5v9a4 4 0 0 0 4 4h9" fill="none" stroke="url(#rim)" stroke-width="1"/>')
        body = sheet + fold
        if label.symbol:
            body += self.lit_symbol(label.symbol, x=20.5, y=17, size=21, colour=label.colour, halo=label.colour)
        else:
            body += ''.join(f'<rect x="18" y="{y}" width="{w}" height="2.4" rx="1.2" fill="{s.subtle}" opacity="0.6"/>'
                            for y, w in ((20, 17), (25.5, 24), (31, 20)))
        if label.text:
            size = 9.5 if len(label.text) <= 4 else 7.6
            body += (f'<text x="31" y="51.5" text-anchor="middle" font-family="Inter, \'DejaVu Sans\', sans-serif" '
                     f'font-weight="800" font-size="{size}" letter-spacing="0.8" fill="{label.colour}">{label.text}</text>'
                     f'<rect x="20" y="54.2" width="22" height="1.4" rx="0.7" fill="{label.colour}" opacity="0.55"/>')
        return self.svg(body)

    def document_small(self, label: Label) -> str:
        sheet = self.glass(PAGE, rim_width=2.4)
        band = f'<rect x="16" y="36" width="30" height="12" rx="4" fill="{label.colour}"/>'
        return self.svg(sheet + band)

    # Trash ---------------------------------------------------------------- #

    def trash(self, full: bool = False) -> str:
        s = self.s
        body_shape = 'M15.5 20h33l-3.2 33.6a4 4 0 0 1-4 3.6H22.7a4 4 0 0 1-4-3.6z'
        papers = ''
        if full:
            papers = ('<rect x="19" y="10" width="14" height="16" rx="2" fill="url(#paper)" transform="rotate(-14 26 18)"/>'
                      '<rect x="30" y="9" width="14" height="17" rx="2" fill="url(#paper)" opacity="0.85" transform="rotate(11 37 17)"/>')
        lid = (f'<rect x="11.5" y="14" width="41" height="6.5" rx="3.2" fill="url(#back)" stroke="url(#rim)" stroke-width="1"/>'
               f'<rect x="25.5" y="9.5" width="13" height="6" rx="2.4" fill="none" stroke="{s.subtle}" stroke-width="1.6"/>')
        ribs = (f'<path d="M25 28v20M32 28v20M39 28v20" stroke="{self.a.soft}" stroke-opacity="0.7" '
                f'stroke-width="2" stroke-linecap="round"/>')
        return self.svg(papers + self.glass(body_shape) + ribs + lid)

    # Devices -------------------------------------------------------------- #

    def drive(self, removable: bool = False) -> str:
        s, a = self.s, self.a
        if removable:
            plug = (f'<rect x="21" y="7" width="22" height="10" rx="2" fill="{s.subtle}"/>'
                    f'<rect x="25.5" y="10" width="4" height="3" rx="0.6" fill="{s.base}"/>'
                    f'<rect x="34.5" y="10" width="4" height="3" rx="0.6" fill="{s.base}"/>')
            shape = 'M22 16h20a7 7 0 0 1 7 7v26a7 7 0 0 1-7 7H22a7 7 0 0 1-7-7V23a7 7 0 0 1 7-7z'
            light = (f'<circle cx="32" cy="45" r="5.5" fill="{a.primary}" opacity="0.3" filter="url(#halo)"/>'
                     f'<circle cx="32" cy="45" r="2.4" fill="{a.soft}"/>')
            return self.svg(plug + self.glass(shape) + light)
        shape = 'M12 17h40a7 7 0 0 1 7 7v16a7 7 0 0 1-7 7H12a7 7 0 0 1-7-7V24a7 7 0 0 1 7-7z'
        slots = (f'<path d="M13 37h22" stroke="{s.muted}" stroke-width="2.2" stroke-linecap="round"/>'
                 f'<path d="M13 31h14" stroke="{s.line}" stroke-width="2.2" stroke-linecap="round"/>')
        light = (f'<circle cx="49" cy="34" r="5.5" fill="{a.primary}" opacity="0.35" filter="url(#halo)"/>'
                 f'<circle cx="49" cy="34" r="2.4" fill="{a.soft}"/>')
        return self.svg(self.glass(shape) + slots + light)

    # Applications ---------------------------------------------------------- #

    def app(self, symbol: str) -> str:
        """An application tile: a glass squircle with a lit symbol."""
        return self.svg(self.glass(TILE, rim_width=1.4) + self.lit_symbol(symbol, x=17, y=17, size=30, stroke=1.9))

    def app_small(self, symbol: str) -> str:
        return self.svg(self.glass(TILE, rim_width=2.6) + glyph(symbol, x=14, y=14, size=36, colour=self.a.soft, stroke=2.8))

    def mark(self) -> str:
        """The Skaynex mark: a dark planet whose rim is lit, with a star over the horizon."""
        s, a = self.s, self.a
        return self.svg(
            self.glass(TILE, rim_width=1.4)
            + f'<circle cx="32" cy="50" r="22" fill="{s.void}"/>'
            + f'<path d="M12.6 41.5A22 22 0 0 1 51.4 41.5" fill="none" stroke="{a.primary}" stroke-width="5" '
              f'stroke-linecap="round" opacity="0.6" filter="url(#halo)"/>'
            + '<path d="M12.6 41.5A22 22 0 0 1 51.4 41.5" fill="none" stroke="url(#rim)" stroke-width="3" stroke-linecap="round"/>'
            + f'<path d="M44 12l1.6 4.4L50 18l-4.4 1.6L44 24l-1.6-4.4L38 18l4.4-1.6z" fill="{a.soft}"/>'
        )
