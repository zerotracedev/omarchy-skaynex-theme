#!/usr/bin/env python3
"""Make Skaynex from any colour, and wallpapers without limit.

    skaynex_make.py theme ice --out DIR             theme files only (no wallpapers), for
                                                    rebuilding after a settings change
    skaynex_make.py accent "#ff8800" --out DIR      a complete accent package:
        DIR/omarchy/      an Omarchy theme (with backgrounds/)
        DIR/gnome/        the GNOME port of it
        DIR/hyprland/     Skaynex for Hyprland without Omarchy
        DIR/icons/        Skaynex-Custom icon theme
    skaynex_make.py config show | config set glass soft    read or change the settings
    skaynex_make.py wallpapers ice --out DIR --seed 7      a new set of the four scenes
    skaynex_make.py wallpapers "#14b8a6" --out DIR --scene aurora --width 5120 --height 1440

Theme files follow ~/.config/skaynex/config (or --config). The `skaynex`
command calls this; wallpapers need Pillow, theme files only Python 3.
"""

from __future__ import annotations

import argparse
import random
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))

from skaynex_art.derive import resolve_palette  # noqa: E402
from skaynex_art.palette import Palette  # noqa: E402
from skaynex_icons.theme import IconThemeBuilder  # noqa: E402
from skaynex_theme.builder import ThemeBuilder  # noqa: E402
from skaynex_theme.settings import CONFIG_PATH, Settings  # noqa: E402


SCENE_SLUGS = ("horizon", "aurora", "drift", "refraction")


def render_wallpapers(palette: Palette, out: Path, width: int, height: int, seed: int,
                      only: str | None = None) -> list[Path]:
    # Imported here: wallpapers need Pillow, theme files and settings do not.
    from skaynex_art.wallpapers import SCENES

    scenes = tuple(scene for scene in SCENES if only in (None, scene.slug))
    out.mkdir(parents=True, exist_ok=True)
    written = []
    for scene in scenes:
        index = next(i for i, s in enumerate(SCENES, start=1) if s.slug == scene.slug)
        suffix = f"-{seed}" if seed else ""
        path = out / f"{index:02d}-skaynex-{scene.slug}{suffix}.jpg"
        scene.render(palette, width, height, seed=seed).save(path, quality=94, subsampling=0, optimize=True)
        written.append(path)
        print(f"wrote {path}", flush=True)
    return written


def make_theme(spec: str, out: Path, settings: Settings) -> Palette:
    """Theme files for Omarchy and GNOME; leaves any backgrounds/ in place."""
    palette = resolve_palette(spec)
    builder = ThemeBuilder(ROOT, settings)
    builder.build_variant(palette, out / "omarchy")
    builder.build_gnome(palette, out / "gnome")
    builder.build_hyprland(palette, out / "hyprland", home=Path.home())
    return palette


def make_accent(spec: str, out: Path, width: int, height: int, settings: Settings) -> None:
    from skaynex_art.frost import frost
    from skaynex_art.frost_wallpapers import FROST_SCENES

    palette = make_theme(spec, out, settings)
    IconThemeBuilder(ROOT).build(palette, out / "icons")
    IconThemeBuilder(ROOT).build(frost(palette), out / "icons")
    render_wallpapers(palette, out / "omarchy" / "backgrounds", width, height, seed=0)
    day = out / "omarchy" / "backgrounds-frost"  # the GNOME Frost twin's wallpapers
    day.mkdir(parents=True, exist_ok=True)
    for index, scene in enumerate(FROST_SCENES, start=1):
        scene.render(frost(palette), width, height).save(
            day / f"{index:02d}-skaynex-{scene.slug}.jpg", quality=92, subsampling=0, optimize=True)
    (out / "accent").write_text(f"{spec}\n", encoding="utf-8")
    accent = palette.accent
    print(f"made Skaynex {accent.title}: primary {accent.primary}, soft {accent.soft}, companion {accent.companion}")


def run_config(args: argparse.Namespace) -> None:
    settings = Settings.load(args.config)
    if args.action == "show":
        for name, value in vars(settings).items():
            print(f"{name} = {value}")
    elif args.action == "get":
        print(getattr(settings, args.key))
    else:
        if not args.key or args.value is None:
            raise ValueError("usage: config set <key> <value>")
        settings.with_value(args.key, args.value).save(args.config)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)

    theme = commands.add_parser("theme", help="theme files only, following the settings")
    theme.add_argument("spec")
    theme.add_argument("--out", type=Path, required=True)
    theme.add_argument("--config", type=Path, default=CONFIG_PATH)

    accent = commands.add_parser("accent", help="a complete Skaynex package from one colour")
    accent.add_argument("spec", help="#rrggbb, crimson, ice, emerald, violet, or amber, rose, ocean, lime, coral, mono")
    accent.add_argument("--out", type=Path, required=True)
    accent.add_argument("--width", type=int, default=3840)
    accent.add_argument("--height", type=int, default=2160)
    accent.add_argument("--config", type=Path, default=CONFIG_PATH)

    config = commands.add_parser("config", help="show or change ~/.config/skaynex/config")
    config.add_argument("action", choices=("show", "set", "get"))
    config.add_argument("key", nargs="?")
    config.add_argument("value", nargs="?")
    config.add_argument("--config", type=Path, default=CONFIG_PATH)

    walls = commands.add_parser("wallpapers", help="a new variation of the scenes")
    walls.add_argument("spec")
    walls.add_argument("--out", type=Path, required=True)
    walls.add_argument("--seed", type=int, default=None, help="default: a random one")
    walls.add_argument("--scene", choices=SCENE_SLUGS, default=None)
    walls.add_argument("--width", type=int, default=3840)
    walls.add_argument("--height", type=int, default=2160)

    args = parser.parse_args()
    try:
        if args.command == "theme":
            make_theme(args.spec, args.out, Settings.load(args.config))
        elif args.command == "config":
            run_config(args)
        elif args.command == "accent":
            make_accent(args.spec, args.out, args.width, args.height, Settings.load(args.config))
        else:
            seed = args.seed if args.seed is not None else random.randint(1, 999_999)
            render_wallpapers(resolve_palette(args.spec), args.out, args.width, args.height, seed, args.scene)
    except ValueError as error:
        sys.exit(f"skaynex: {error}")


if __name__ == "__main__":
    main()
