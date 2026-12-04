#!/usr/bin/env python3
"""Give every installed app a Skaynex icon, on the user's own machine.

Skaynex draws icons for apps by what they do, but it never redraws or ships
brand logos. This tool instead takes each app's *own* icon, as installed, and
sets it on a Skaynex glass tile in the light's colours. The result is a user
icon theme, Skaynex-<Light>-Apps, that inherits Skaynex-<Light>; nothing leaves
the machine and the logos are unchanged.

Apps that name their icon by absolute path (snaps, some AppImages) cannot be
themed by any icon theme, so for those a copy of the .desktop file is written
to ~/.local/share/applications pointing at the new icon, marked so Skaynex can
remove it again. A .desktop file the user wrote is never replaced.

Needs PyGObject with GdkPixbuf (present wherever GNOME or GTK apps run).

    skaynex_app_icons.py build          # every installed light
    skaynex_app_icons.py remove         # delete the generated themes and overrides
"""

from __future__ import annotations

import configparser
import os
import sys
from dataclasses import dataclass
from pathlib import Path

import gi

gi.require_version("GdkPixbuf", "2.0")
from gi.repository import GdkPixbuf  # noqa: E402

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))

from skaynex_art.derive import resolve_palette  # noqa: E402
from skaynex_icons.painter import TILE, IconPainter  # noqa: E402
from skaynex_icons.theme import APPS  # noqa: E402

HOME = Path.home()
ICONS = HOME / ".local/share/icons"
USER_APPS = HOME / ".local/share/applications"
MARK = "X-Skaynex-Icon"
TILE_SIZE = 256
LOGO_SIZE = 150  # the app's own icon, centred on the tile
# Shell icons the dock shows next to the apps, drawn as Skaynex tiles so the
# dock reads as one row: the trash and the "Show Apps" grid. Ubuntu Dock and
# Dash to Dock name the grid after the session mode (ubuntu, user, ...).
DOCK_TILES = {
    "user-trash": "trash",
    "user-trash-full": "trash-full",
    "view-app-grid-ubuntu-symbolic": "grid",
    "view-app-grid-user-symbolic": "grid",
}

DESKTOP_DIRS = [
    Path("/usr/share/applications"), Path("/usr/local/share/applications"),
    Path("/var/lib/snapd/desktop/applications"), Path("/var/lib/flatpak/exports/share/applications"),
    HOME / ".local/share/flatpak/exports/share/applications", USER_APPS,
]
ICON_ROOTS = [
    HOME / ".local/share/icons", HOME / ".icons", Path("/usr/share/icons"), Path("/usr/local/share/icons"),
    Path("/var/lib/flatpak/exports/share/icons"), HOME / ".local/share/flatpak/exports/share/icons",
]
HICOLOR_SIZES = ("scalable", "512x512", "256x256", "192x192", "128x128", "96x96", "64x64", "48x48")


@dataclass(frozen=True)
class App:
    desktop_id: str      # e.g. code_code.desktop
    source: Path         # the .desktop file
    icon: str            # Icon= value: a name or an absolute path

    @property
    def themed_name(self) -> str:
        """The icon name the theme will carry: the app's own name, or one made up for absolute paths."""
        if self.icon.startswith("/"):
            return "skaynex-app-" + self.desktop_id.removesuffix(".desktop").replace(" ", "-")
        return self.icon


def read_desktop(path: Path) -> configparser.SectionProxy | None:
    parser = configparser.ConfigParser(interpolation=None, strict=False)
    parser.optionxform = str
    try:
        parser.read(path, encoding="utf-8")
    except (configparser.Error, UnicodeDecodeError):
        return None
    return parser["Desktop Entry"] if parser.has_section("Desktop Entry") else None


def installed_apps() -> list[App]:
    """Visible apps, first definition of each desktop id wins, Skaynex overrides excluded."""
    seen: dict[str, App] = {}
    for directory in reversed(DESKTOP_DIRS):  # user files last so they win
        if not directory.is_dir():
            continue
        for path in directory.glob("*.desktop"):
            entry = read_desktop(path)
            if entry is None or entry.get("NoDisplay", "false").lower() == "true":
                continue
            if entry.get(MARK):
                continue  # our own override: the original is read from its source
            icon = entry.get("Icon", "").strip()
            if icon:
                seen[path.name] = App(path.name, path, icon)
    return sorted(seen.values(), key=lambda app: app.desktop_id)


def find_icon(name: str) -> Path | None:
    """The largest installed image for an icon name (hicolor and pixmaps)."""
    if name.startswith("/"):
        path = Path(name)
        return path if path.exists() else None
    for root in ICON_ROOTS:
        for size in HICOLOR_SIZES:
            for extension in ("svg", "png"):
                candidate = root / "hicolor" / size / "apps" / f"{name}.{extension}"
                if candidate.exists():
                    return candidate
    for extension in ("svg", "png", "xpm"):
        candidate = Path("/usr/share/pixmaps") / f"{name}.{extension}"
        if candidate.exists():
            return candidate
    return None


def render_svg(svg: str) -> GdkPixbuf.Pixbuf:
    loader = GdkPixbuf.PixbufLoader.new_with_type("svg")
    loader.set_size(TILE_SIZE, TILE_SIZE)
    loader.write(svg.encode())
    loader.close()
    return loader.get_pixbuf()


class TileComposer:
    """Sets an app's own icon on a Skaynex glass tile."""

    def __init__(self, light: str):
        self.painter = IconPainter(resolve_palette(light))
        self.tile = render_svg(self.painter.svg(self.painter.glass(TILE, rim_width=1.4)))

    def drawn(self, symbol: str) -> GdkPixbuf.Pixbuf:
        """A Skaynex tile with one of its own lit symbols.

        Saved as PNG on purpose: the shell recolours an SVG whose name ends in
        -symbolic into one flat colour, but takes a PNG as it is."""
        return render_svg(self.painter.app(symbol))

    def compose(self, icon: Path) -> GdkPixbuf.Pixbuf | None:
        try:
            logo = GdkPixbuf.Pixbuf.new_from_file_at_scale(str(icon), LOGO_SIZE, LOGO_SIZE, True)
        except Exception:  # unreadable or unsupported image: leave this app alone
            return None
        tile = self.tile.copy()
        x = (TILE_SIZE - logo.get_width()) // 2
        y = (TILE_SIZE - logo.get_height()) // 2
        logo.composite(tile, x, y, logo.get_width(), logo.get_height(), x, y, 1, 1,
                       GdkPixbuf.InterpType.HYPER, 255)
        return tile


def installed_lights() -> list[str]:
    """Lights whose icon theme is installed: Skaynex-<Light> directories (not our -Apps ones)."""
    lights = []
    for path in sorted(ICONS.glob("Skaynex-*")):
        name = path.name.removeprefix("Skaynex-")
        index = path / "index.theme"
        # Cursor themes share the Skaynex- prefix but have no icon directories.
        if not name.endswith(("-Apps", "-Cursors")) and index.exists() and "Directories=" in index.read_text(errors="ignore"):
            lights.append(name)
    return lights


def write_override(app: App) -> bool:
    """A user .desktop copy that names our icon; never replaces a file the user made."""
    target = USER_APPS / app.desktop_id
    if target.exists() and not (read_desktop(target) or {}).get(MARK):
        return False
    lines = app.source.read_text(encoding="utf-8").splitlines()
    out, in_entry = [], False
    for line in lines:
        if line.startswith("["):
            in_entry = line.strip() == "[Desktop Entry]"
        if in_entry and line.startswith("Icon="):
            line = f"Icon={app.themed_name}"
        out.append(line)
    index = next(i for i, line in enumerate(out) if line.strip() == "[Desktop Entry]")
    out.insert(index + 1, f"{MARK}=true")
    USER_APPS.mkdir(parents=True, exist_ok=True)
    target.write_text("\n".join(out) + "\n", encoding="utf-8")
    return True


def build() -> None:
    apps = [app for app in installed_apps() if app.icon not in APPS and app.icon != "skaynex"]
    lights = installed_lights()
    if not lights:
        print("no Skaynex icon theme installed; nothing to do")
        return
    sources = {app.themed_name: find_icon(app.icon) for app in apps}
    for light in lights:
        theme = ICONS / f"Skaynex-{light}-Apps"
        folder = theme / "256x256" / "apps"
        folder.mkdir(parents=True, exist_ok=True)
        for old in folder.glob("*.png"):
            old.unlink()
        composer = TileComposer(light.lower())
        made = 0
        for name, icon in sources.items():
            if icon is None:
                continue
            tile = composer.compose(icon)
            if tile is not None:
                tile.savev(str(folder / f"{name}.png"), "png", [], [])
                made += 1
        for name, symbol in DOCK_TILES.items():
            composer.drawn(symbol).savev(str(folder / f"{name}.png"), "png", [], [])
        (theme / "index.theme").write_text(
            "[Icon Theme]\n"
            f"Name=Skaynex {light} (apps)\n"
            f"Comment=Your installed apps on Skaynex {light} glass tiles\n"
            f"Inherits=Skaynex-{light},Adwaita,hicolor\n"
            "Directories=256x256/apps\n\n"
            "[256x256/apps]\nSize=256\nMinSize=16\nMaxSize=512\nType=Scalable\nContext=Applications\n",
            encoding="utf-8")
        print(f"Skaynex-{light}-Apps: {made} apps")
    overrides = sum(write_override(app) for app in apps if app.icon.startswith("/") and sources.get(app.themed_name))
    if overrides:
        print(f"{overrides} launcher entries now point at their Skaynex icon")


def remove() -> None:
    for theme in ICONS.glob("Skaynex-*-Apps"):
        for path in sorted(theme.rglob("*"), reverse=True):
            path.unlink() if path.is_file() else path.rmdir()
        theme.rmdir()
    if USER_APPS.is_dir():
        for path in USER_APPS.glob("*.desktop"):
            if (read_desktop(path) or {}).get(MARK):
                path.unlink()
    print("removed the Skaynex app icons and launcher overrides")


if __name__ == "__main__":
    {"build": build, "remove": remove}.get(sys.argv[1] if len(sys.argv) > 1 else "build", build)()
