#!/usr/bin/env python3
"""Render the Skaynex artwork.

    python3 tools/render.py wallpapers          # every variant, 3840x2160, into variants/<accent>/backgrounds/
    python3 tools/render.py mockups             # docs/mockup-<accent>.png and docs/board.png
    python3 tools/render.py motion           # intros and loops (slow: tens of minutes)
    python3 tools/render.py all              # wallpapers and mockups (not motion)
    python3 tools/render.py wallpapers --width 5120 --height 2880
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import os
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))

from skaynex_art.mockup import DesktopMockup, Fonts  # noqa: E402
from skaynex_art.motion import INTRO, LOOP, render_clip  # noqa: E402
from skaynex_art.palette import VARIANTS, hex_to_rgb  # noqa: E402
from skaynex_art.wallpapers import SCENES, Aurora, Drift, Horizon, Refraction  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent

# Which scene shows off each accent in the mockups.
MOCKUP_SCENES = {"crimson": Horizon(), "ice": Aurora(), "emerald": Drift(), "violet": Horizon()}


def render_wallpapers(width: int, height: int) -> None:
    for key, palette in VARIANTS.items():
        out = ROOT / "variants" / key / "backgrounds"
        out.mkdir(parents=True, exist_ok=True)
        for index, scene in enumerate(SCENES, start=1):
            path = out / f"{index:02d}-skaynex-{scene.slug}.jpg"
            scene.render(palette, width, height).save(path, quality=94, subsampling=0, optimize=True)
            print(f"wrote {path.relative_to(ROOT)}")
    render_wallpaper_sheet()


def render_frost_wallpapers(width: int, height: int) -> None:
    """variants/<light>/backgrounds-frost/: the Frost (day) wallpapers of every shipped light."""
    from skaynex_art.frost import frost
    from skaynex_art.frost_wallpapers import FROST_SCENES

    for key, palette in VARIANTS.items():
        out = ROOT / "variants" / key / "backgrounds-frost"
        out.mkdir(parents=True, exist_ok=True)
        for index, scene in enumerate(FROST_SCENES, start=1):
            path = out / f"{index:02d}-skaynex-{scene.slug}.jpg"
            scene.render(frost(palette), width, height).save(path, quality=92, subsampling=0, optimize=True)
            print(f"wrote {path.relative_to(ROOT)}", flush=True)


def render_wallpaper_sheet() -> None:
    """docs/wallpapers.png: every scene in every accent, labelled."""
    thumb_w, thumb_h, pad, label = 560, 315, 16, 34
    columns, rows = len(SCENES), len(VARIANTS)
    sheet = Image.new("RGB", (pad + columns * (thumb_w + pad), pad + rows * (thumb_h + label + pad)), (6, 7, 11))
    draw = ImageDraw.Draw(sheet)
    font = Fonts(1.0).get(18)
    for row, (key, palette) in enumerate(VARIANTS.items()):
        for column, scene in enumerate(SCENES):
            path = next((ROOT / "variants" / key / "backgrounds").glob(f"*-{scene.slug}.jpg"))
            x, y = pad + column * (thumb_w + pad), pad + row * (thumb_h + label + pad)
            sheet.paste(Image.open(path).resize((thumb_w, thumb_h), Image.LANCZOS), (x, y + label))
            draw.text((x, y + 6), f"{palette.accent.title} · {scene.title}", font=font,
                      fill=hex_to_rgb(palette.surfaces.text))
    (ROOT / "docs").mkdir(exist_ok=True)
    sheet.save(ROOT / "docs" / "wallpapers.png", optimize=True)
    print("wrote docs/wallpapers.png")


def render_mockups() -> None:
    docs = ROOT / "docs"
    docs.mkdir(exist_ok=True)
    width, height = 1920, 1080
    board = Image.new("RGB", (width * 2, height * 2))
    for index, (key, palette) in enumerate(VARIANTS.items()):
        wallpaper = MOCKUP_SCENES[key].render(palette, width, height)
        mockup = DesktopMockup(wallpaper, palette).render()
        mockup.save(docs / f"mockup-{key}.png", optimize=True)
        board.paste(mockup, ((index % 2) * width, (index // 2) * height))
        print(f"wrote docs/mockup-{key}.png")
    board.resize((width, height), Image.LANCZOS).save(docs / "board.png", optimize=True)
    print("wrote docs/board.png")


# Motion per scene: Horizon opens with a sunrise; Aurora sways, Drift's lights
# circle and Refraction's bands breathe.
MOTION = ((Horizon(), INTRO, "intros"), (Aurora(), LOOP, "loops"),
          (Drift(), LOOP, "loops"), (Refraction(), LOOP, "loops"))


def motion_jobs() -> list[tuple]:
    jobs = []
    for key in VARIANTS:
        for index, scene in enumerate(SCENES, start=1):
            for motion_scene, clip, folder in MOTION:
                if motion_scene.slug == scene.slug:
                    path = ROOT / "variants" / key / "backgrounds" / folder / f"{index:02d}-skaynex-{scene.slug}.mp4"
                    jobs.append((key, motion_scene.slug, clip, path))
    return jobs


def render_motion_job(job: tuple) -> str:
    key, slug, clip, path = job
    scene = next(scene for scene in SCENES if scene.slug == slug)
    render_clip(type(scene)(), VARIANTS[key], clip, path)
    return str(path.relative_to(ROOT))


def render_motion(jobs_limit: int, kind: str = "all", force: bool = False) -> None:
    jobs = [job for job in motion_jobs()
            if (kind == "all" or job[2].kind == kind) and (force or not job[3].exists())]
    with ProcessPoolExecutor(max_workers=jobs_limit) as pool:
        for path in pool.map(render_motion_job, jobs):
            print(f"wrote {path}", flush=True)


def render_frost_board() -> None:
    """docs/frost-board.png and docs/frost-wallpapers.png: Skaynex by day, for design review."""
    from skaynex_art.frost import frost
    from skaynex_art.frost_wallpapers import FROST_SCENES

    docs = ROOT / "docs"
    width, height = 1920, 1080
    board = Image.new("RGB", (width * 2, height * 2))
    for index, (key, palette) in enumerate(VARIANTS.items()):
        day = frost(palette)
        scene = FROST_SCENES[index % len(FROST_SCENES)]
        mockup = DesktopMockup(scene.render(day, width, height), day).render()
        mockup.save(docs / f"frost-mockup-{key}.png", optimize=True)
        board.paste(mockup, ((index % 2) * width, (index // 2) * height))
    board.resize((width, height), Image.LANCZOS).save(docs / "frost-board.png", optimize=True)

    thumb_w, thumb_h, pad = 480, 270, 12
    sheet = Image.new("RGB", (pad + 4 * (thumb_w + pad), pad + 4 * (thumb_h + pad)), (238, 241, 246))
    for row, palette in enumerate(VARIANTS.values()):
        for column, scene in enumerate(FROST_SCENES):
            sheet.paste(scene.render(frost(palette), thumb_w, thumb_h), (pad + column * (thumb_w + pad), pad + row * (thumb_h + pad)))
    sheet.save(docs / "frost-wallpapers.png", optimize=True)
    print("wrote docs/frost-board.png, docs/frost-mockup-*.png, docs/frost-wallpapers.png")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("target", choices=("wallpapers", "mockups", "motion", "frost", "all"))
    parser.add_argument("--kind", choices=("intro", "loop", "all"), default="all", help="motion: which clips")
    parser.add_argument("--force", action="store_true", help="motion: re-render clips that already exist")
    parser.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    parser.add_argument("--width", type=int, default=3840)
    parser.add_argument("--height", type=int, default=2160)
    args = parser.parse_args()

    if args.target in ("wallpapers", "all"):
        render_wallpapers(args.width, args.height)
    if args.target in ("mockups", "all"):
        render_mockups()
    if args.target == "frost":
        render_frost_board()
        render_frost_wallpapers(args.width, args.height)
    if args.target == "motion":
        render_motion(args.jobs, args.kind, args.force)


if __name__ == "__main__":
    main()
