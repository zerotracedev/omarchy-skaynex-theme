"""Symbols drawn on a 24x24 grid as stroked SVG paths.

Each glyph is a list of SVG elements written for a 24-unit box with round
caps and joins; the icon builders place and scale them. All original.
"""

from __future__ import annotations

GLYPHS: dict[str, str] = {
    "home": '<path d="M4 11.5 12 4.5l8 7"/><path d="M6.5 10v9.5h11V10"/><path d="M10.5 19.5v-5h3v5"/>',
    "download": '<path d="M12 4v11"/><path d="m7.5 10.5 4.5 4.5 4.5-4.5"/><path d="M5 19.5h14"/>',
    "music": '<path d="M9 17.5V6.5l10-2.5v11"/><circle cx="6.8" cy="17.6" r="2.4" fill="currentColor"/>'
             '<circle cx="16.8" cy="15.1" r="2.4" fill="currentColor"/>',
    "pictures": '<rect x="3.5" y="5" width="17" height="14" rx="2.5"/><path d="m3.8 16 5.2-4.6 4.4 3.8 2.8-2.4 4 3.4"/>'
                '<circle cx="15.6" cy="9.2" r="1.5" fill="currentColor"/>',
    "videos": '<rect x="3.5" y="6.5" width="12" height="11" rx="2.5"/><path d="m15.5 10.5 5-3v9l-5-3"/>',
    "documents": '<path d="M7 3.5h7l4 4v13H7z"/><path d="M14 3.5v4h4"/><path d="M9.8 12h5.4M9.8 15.5h5.4"/>',
    "desktop": '<rect x="3.5" y="4.5" width="17" height="11.5" rx="2"/><path d="M9 20h6M12 16v4"/>',
    "templates": '<rect x="4" y="4" width="7" height="7" rx="1.6"/><rect x="13" y="4" width="7" height="7" rx="1.6"/>'
                 '<rect x="4" y="13" width="7" height="7" rx="1.6"/><rect x="13" y="13" width="7" height="7" rx="1.6"/>',
    "share": '<circle cx="6.5" cy="12" r="2.4"/><circle cx="17.5" cy="6" r="2.4"/><circle cx="17.5" cy="18" r="2.4"/>'
             '<path d="m8.6 10.8 6.8-3.6M8.6 13.2l6.8 3.6"/>',
    "remote": '<path d="M7.5 18.5h9.5a3.8 3.8 0 0 0 .4-7.6 5.4 5.4 0 0 0-10.4 1.1 3.3 3.3 0 0 0 .5 6.5z"/>',
    "bookmark": '<path d="M7 4h10v16l-5-3.6L7 20z"/>',
    "network": '<rect x="9" y="3.5" width="6" height="5" rx="1.2"/><rect x="3.5" y="15.5" width="6" height="5" rx="1.2"/>'
               '<rect x="14.5" y="15.5" width="6" height="5" rx="1.2"/><path d="M12 8.5v3.5M6.5 15.5V12h11v3.5"/>',
    "play": '<path d="M9 7.5v9l7.5-4.5z" fill="currentColor"/>',
    "wave": '<path d="M4 12h1.5M7 8.5v7M10 6v12M13 9v6M16 7v10M19 10.5v3"/>',
    "image": '<path d="m4 17 5-5 4 4 3-3 4 4"/><circle cx="15.5" cy="8" r="1.8" fill="currentColor"/>',
    "archive": '<path d="M12 4v2M12 8v2M12 12v2"/><rect x="9.8" y="14" width="4.4" height="5" rx="1.2"/>',
    "code": '<path d="m9 7.5-4.5 4.5L9 16.5M15 7.5l4.5 4.5-4.5 4.5"/>',
    "terminal": '<path d="m6 8 4 4-4 4M12 16.5h6"/>',
    "font": '<path d="M6 19 11.5 5h1L18 19M8.2 14h7.6"/>',
    "gear": '<circle cx="12" cy="12" r="3"/><path d="M12 3.5v2.4M12 18.1v2.4M3.5 12h2.4M18.1 12h2.4'
            'M6 6l1.7 1.7M16.3 16.3 18 18M6 18l1.7-1.7M16.3 7.7 18 6"/>',
    # Applications and system
    "globe": '<circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17"/>'
             '<path d="M12 3.5c2.6 2.4 3.6 5.3 3.6 8.5s-1 6.1-3.6 8.5c-2.6-2.4-3.6-5.3-3.6-8.5s1-6.1 3.6-8.5z"/>',
    "folder": '<path d="M3.5 7.5a2 2 0 0 1 2-2h4l2 2h7a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2h-13a2 2 0 0 1-2-2z"/>',
    "pen": '<path d="m5 19 1-4.2L15.8 5a1.8 1.8 0 0 1 2.6 0l.6.6a1.8 1.8 0 0 1 0 2.6L9.2 18 5 19z"/><path d="m14 7 3 3"/>',
    "calculator": '<rect x="5.5" y="3.5" width="13" height="17" rx="2.5"/><path d="M8.5 7.5h7"/>'
                  '<path d="M8.6 11.5h.1M12 11.5h.1M15.4 11.5h.1M8.6 15h.1M12 15h.1M15.4 15h.1M8.6 18h.1M12 18h3.4"/>',
    "calendar": '<rect x="4" y="5.5" width="16" height="14.5" rx="2.5"/><path d="M4 10h16M8.5 3.5v4M15.5 3.5v4"/>'
                '<path d="M8.5 14h.1M12 14h.1M15.5 14h.1M8.5 17h.1M12 17h.1"/>',
    "clock": '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
    "mail": '<rect x="3.5" y="5.5" width="17" height="13" rx="2.5"/><path d="m4.5 7.5 7.5 5.5 7.5-5.5"/>',
    "chat": '<path d="M5 6.5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v7a2 2 0 0 1-2 2h-6l-4.5 3.5V15.5H7a2 2 0 0 1-2-2z"/>'
            '<path d="M9 10h.1M12 10h.1M15 10h.1"/>',
    "pulse": '<path d="M3.5 12.5h4l2-5 3.5 10 2.5-6.5 1.5 1.5h3.5"/>',
    "bag": '<path d="M5.5 8.5h13l-1 11h-11z"/><path d="M9 10V7a3 3 0 0 1 6 0v3"/>',
    "camera": '<path d="M4 8.5a2 2 0 0 1 2-2h2l1.5-2h5L16 6.5h2a2 2 0 0 1 2 2V17a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2z"/>'
              '<circle cx="12" cy="12.5" r="3.4"/>',
    "screenshot": '<path d="M4 8V5.5A1.5 1.5 0 0 1 5.5 4H8M16 4h2.5A1.5 1.5 0 0 1 20 5.5V8M20 16v2.5a1.5 1.5 0 0 1-1.5 1.5H16'
                  'M8 20H5.5A1.5 1.5 0 0 1 4 18.5V16"/><circle cx="12" cy="12" r="3"/>',
    "book": '<path d="M5 5.5A1.5 1.5 0 0 1 6.5 4H18v14H6.5A1.5 1.5 0 0 0 5 19.5z"/><path d="M5 19.5A1.5 1.5 0 0 0 6.5 21H18v-3"/>'
            '<path d="M9 8h5.5"/>',
    "disc": '<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="2.2"/><path d="M12 6.2a5.8 5.8 0 0 1 5.8 5.8"/>',
    "lock": '<rect x="5.5" y="10.5" width="13" height="9.5" rx="2.2"/><path d="M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5"/>'
            '<path d="M12 14.2v2.3"/>',
    "power": '<path d="M12 4v7"/><path d="M7.2 6.8a7 7 0 1 0 9.6 0"/>',
    "display": '<rect x="3.5" y="4.5" width="17" height="11.5" rx="2"/><path d="M9 20h6M12 16v4"/>',
    "wifi": '<path d="M4 9.5a12 12 0 0 1 16 0M7 12.8a7.6 7.6 0 0 1 10 0M10 16a3 3 0 0 1 4 0"/>'
            '<path d="M12 19h.1"/>',
    "trash": '<path d="M4.5 7h15"/><path d="M9.5 7V5.2a1.2 1.2 0 0 1 1.2-1.2h2.6a1.2 1.2 0 0 1 1.2 1.2V7"/>'
             '<path d="m6.5 7 .9 11.9a1.6 1.6 0 0 0 1.6 1.5h6a1.6 1.6 0 0 0 1.6-1.5L17.5 7"/><path d="M10.2 11v5.5M13.8 11v5.5"/>',
    "trash-full": '<path d="M4.5 9h15"/><path d="m6.5 9 .8 9.9a1.6 1.6 0 0 0 1.6 1.5h6.2a1.6 1.6 0 0 0 1.6-1.5L17.5 9"/>'
                  '<path d="m8.6 9-.9-4.6 4.6-.9.9 4.6M13.4 9l1.8-4.8 3.6 1.4-1 3.4"/><path d="M10.2 12.5v4.5M13.8 12.5v4.5"/>',
    "grid": ('<rect x="4.3" y="4.3" width="3.4" height="3.4" rx="1"/><rect x="10.3" y="4.3" width="3.4" height="3.4" rx="1"/><rect x="16.3" y="4.3" width="3.4" height="3.4" rx="1"/>'
             '<rect x="4.3" y="10.3" width="3.4" height="3.4" rx="1"/><rect x="10.3" y="10.3" width="3.4" height="3.4" rx="1"/><rect x="16.3" y="10.3" width="3.4" height="3.4" rx="1"/>'
             '<rect x="4.3" y="16.3" width="3.4" height="3.4" rx="1"/><rect x="10.3" y="16.3" width="3.4" height="3.4" rx="1"/><rect x="16.3" y="16.3" width="3.4" height="3.4" rx="1"/>'),
    "palette": '<path d="M12 4a8 8 0 0 0 0 16c1.2 0 1.6-.9 1.2-1.8-.5-1.1.2-2.2 1.4-2.2H17a3.5 3.5 0 0 0 3.5-3.5C20.5 7.8 16.7 4 12 4z"/>'
               '<path d="M8 11h.1M10.5 7.8h.1M14.5 7.8h.1"/>',
}


def glyph(name: str, *, x: float, y: float, size: float, colour: str, stroke: float = 1.9,
          opacity: float = 1.0) -> str:
    """Place a 24-unit glyph with its top-left corner at (x, y), `size` units wide."""
    scale = size / 24
    return (
        f'<g transform="translate({x:.2f} {y:.2f}) scale({scale:.4f})" fill="none" stroke="{colour}" '
        f'stroke-width="{stroke:.2f}" stroke-linecap="round" stroke-linejoin="round" color="{colour}" '
        f'opacity="{opacity:.2f}">{GLYPHS[name]}</g>'
    )
