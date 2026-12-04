#!/usr/bin/env python3
"""Build the wallpaper downloads on the project page.

Copies every wallpaper offered for download into docs/wallpapers/ at full
resolution (night and Frost), makes small previews for the page, and writes the
download cards into docs/index.html between the downloads markers.

    python3 tools/skaynex_downloads.py <gallery dir>

<gallery dir> is a theme directory rendered at 3840x2160 by
tools/skaynex_gallery.py (it holds backgrounds/ and frost/backgrounds/). The
four signature wallpapers come from variants/ice in this repository.
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
OUT = DOCS / "wallpapers"
THUMBS = OUT / "previews"
PAGE = DOCS / "index.html"
START, END = "<!-- downloads:start -->", "<!-- downloads:end -->"

# The signature four: (slug, title, night file, Frost file) in variants/ice.
SIGNATURE = [
    ("horizon", "Horizon", "01-skaynex-horizon.jpg", "01-skaynex-daybreak.jpg"),
    ("aurora", "Aurora", "02-skaynex-aurora.jpg", "02-skaynex-glacier.jpg"),
    ("drift", "Drift", "03-skaynex-drift.jpg", "03-skaynex-silk.jpg"),
    ("refraction", "Refraction", "04-skaynex-refraction.jpg", "04-skaynex-prism.jpg"),
]


def size_label(path: Path) -> str:
    return f"{path.stat().st_size / 1_000_000:.1f} MB"


def publish(src: Path, slug: str, light: str) -> tuple[Path, Path]:
    """Copy one wallpaper at full size and make its preview."""
    OUT.mkdir(parents=True, exist_ok=True)
    THUMBS.mkdir(parents=True, exist_ok=True)
    full = OUT / f"skaynex-{slug}-{light}-4k.jpg"
    thumb = THUMBS / f"{slug}-{light}.jpg"
    image = Image.open(src).convert("RGB")
    if image.size != (3840, 2160):
        raise SystemExit(f"{src} is {image.size[0]}x{image.size[1]}, expected 3840x2160")
    image.save(full, quality=90, optimize=True, progressive=True)
    preview = image.copy()
    preview.thumbnail((720, 405), Image.LANCZOS)
    preview.save(thumb, quality=82, optimize=True)
    return full, thumb


def card(slug: str, title: str, night: Path, day: Path, night_thumb: Path, day_thumb: Path) -> str:
    rel = lambda p: p.relative_to(DOCS).as_posix()  # noqa: E731
    name = html.escape(title)
    return f"""      <figure class="wall reveal">
        <div class="shots"><img src="{rel(night_thumb)}" alt="{name} at night" loading="lazy" width="720" height="405"><img class="day" src="{rel(day_thumb)}" alt="{name} in Frost" loading="lazy" width="720" height="405"></div>
        <figcaption><b>{name}</b><span>3840 × 2160</span></figcaption>
        <div class="get"><a class="btn" href="{rel(night)}" download>Night <small>{size_label(night)}</small></a><a class="btn" href="{rel(day)}" download>Frost <small>{size_label(day)}</small></a></div>
      </figure>"""


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    gallery = Path(sys.argv[1])
    cards = []
    for slug, title, night_name, day_name in SIGNATURE:
        night, nt = publish(ROOT / "variants/ice/backgrounds" / night_name, slug, "night")
        day, dt = publish(ROOT / "variants/ice/backgrounds-frost" / day_name, slug, "frost")
        cards.append(card(slug, title, night, day, nt, dt))
    for src in sorted((gallery / "backgrounds").glob("*-gallery-*.jpg")):
        slug = re.sub(r"^\d+-gallery-|-\d+$", "", src.stem)
        night, nt = publish(src, slug, "night")
        day, dt = publish(gallery / "frost" / "backgrounds" / src.name, slug, "frost")
        cards.append(card(slug, slug.capitalize(), night, day, nt, dt))
        print("published", slug, flush=True)

    page = PAGE.read_text(encoding="utf-8")
    if START not in page or END not in page:
        raise SystemExit(f"{PAGE} has no downloads markers")
    head, rest = page.split(START, 1)
    _, tail = rest.split(END, 1)
    PAGE.write_text(head + START + "\n" + "\n".join(cards) + "\n      " + END + tail, encoding="utf-8")
    print(f"{len(cards)} wallpapers in {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
