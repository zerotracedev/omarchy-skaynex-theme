#!/usr/bin/env python3
"""Build the Skaynex icon themes (one per accent) into icons/.

    python3 tools/icons.py              # write icons/Skaynex-<Accent>/
    python3 tools/icons.py --preview    # also render docs/icons.png (needs: pip install cairosvg)
"""

from __future__ import annotations

import argparse
import io
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))

from skaynex_art.palette import VARIANTS, hex_to_rgb  # noqa: E402
from skaynex_art.frost import frost  # noqa: E402
from skaynex_icons.theme import IconThemeBuilder, catalogue, small_catalogue  # noqa: E402

PREVIEW_ICONS = (
    ("places", "user-home"), ("places", "folder-documents"), ("places", "folder-download"),
    ("places", "folder-pictures"), ("places", "folder-music"), ("places", "folder"),
    ("places", "user-trash-full"), ("devices", "drive-harddisk"),
    ("mimetypes", "application-pdf"), ("mimetypes", "text-x-python"), ("mimetypes", "image-x-generic"),
    ("mimetypes", "package-x-generic"),
    ("apps", "utilities-terminal"), ("apps", "web-browser"), ("apps", "preferences-system"),
    ("apps", "accessories-text-editor"), ("apps", "org.gnome.Calendar"), ("apps", "utilities-system-monitor"),
    ("apps", "multimedia-audio-player"), ("apps", "skaynex"),
)
SMALL_PREVIEW = (("places", "user-home"), ("places", "folder-download"), ("places", "folder"),
                 ("mimetypes", "application-pdf"), ("mimetypes", "text-x-python"),
                 ("apps", "utilities-terminal"), ("apps", "web-browser"), ("apps", "preferences-system"))


def render_sheet(themes: dict[str, Path], icons, size_dir: str, size: int, pad: int, name: str) -> Path:
    import cairosvg
    from PIL import Image

    columns = len(icons)
    sheet = Image.new("RGB", (pad + columns * (size + pad), pad + len(themes) * (size + pad)),
                      hex_to_rgb(next(iter(VARIANTS.values())).surfaces.void))
    for row, theme in enumerate(themes.values()):
        for column, (context, icon_name) in enumerate(icons):
            svg = (theme / size_dir / context / f"{icon_name}.svg").read_bytes()
            png = cairosvg.svg2png(bytestring=svg, output_width=size, output_height=size)
            icon = Image.open(io.BytesIO(png)).convert("RGBA")
            sheet.paste(icon, (pad + column * (size + pad), pad + row * (size + pad)), icon)
    path = ROOT / "docs" / name
    path.parent.mkdir(exist_ok=True)
    sheet.save(path, optimize=True)
    return path


def render_preview(themes: dict[str, Path]) -> list[Path]:
    return [render_sheet(themes, PREVIEW_ICONS, "scalable", 96, 18, "icons.png"),
            render_sheet(themes, SMALL_PREVIEW, "24x24", 24, 12, "icons-small.png")]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args()

    builder = IconThemeBuilder(ROOT)
    themes = {key: builder.build(palette) for key, palette in VARIANTS.items()}
    for key, palette in VARIANTS.items():  # Frost (day) icons: light glass, kept out of the preview
        print(f"wrote {builder.build(frost(palette)).relative_to(ROOT)}")
    count = sum(len(icons) for icons in catalogue().values()) + 2 * sum(len(i) for i in small_catalogue().values())
    for path in themes.values():
        print(f"wrote {path.relative_to(ROOT)} ({count} icons)")
    if args.preview:
        for path in render_preview(themes):
            print(f"wrote {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
