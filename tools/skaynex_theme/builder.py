"""Build the Omarchy theme folders for every Skaynex variant from templates/.

Each variant becomes a complete theme, variants/<accent>/, which install.sh
links into ~/.config/omarchy/themes/skaynex-<accent>. The repository root also
carries the default variant's colour-only files, so `omarchy theme install`
of this repo gives a working (glass-less) Skaynex too.
"""

from __future__ import annotations

import json
import shutil
from dataclasses import asdict
from pathlib import Path
from string import Template

from skaynex_art.ascii import mark_text
from skaynex_art.palette import DEFAULT_VARIANT, VARIANTS, Palette, hex_to_rgb

from .settings import Settings
from .vsix import build_vsix

# Files every variant ships, rendered from templates/<name>.tpl.
THEME_FILES = (
    "colors.toml",
    "hyprland.lua",
    "shell.toml",
    "alacritty.toml",
    "kitty.conf",
    "ghostty.conf",
    "foot.ini",
    "starship.toml",
)

# The GNOME port (gnome/<accent>/), rendered from templates/gnome/<name>.tpl.
GNOME_FILES = ("gtk.css", "terminal.css", "prompt.zsh", "fastfetch.jsonc", "theme.env")

# Standalone Hyprland (hyprland/<accent>/): its own templates plus the terminal,
# prompt, GTK and greeting files shared with the other ports.
HYPRLAND_FILES = ("skaynex.lua", "waybar.jsonc", "waybar.css", "rofi.rasi", "mako", "hyprlock.conf")
HYPRLAND_SHARED = {
    "alacritty.toml": "alacritty.toml", "kitty.conf": "kitty.conf", "ghostty.conf": "ghostty.conf",
    "foot.ini": "foot.ini", "starship.toml": "starship.toml",
    "gtk.css": "gnome/gtk.css", "fastfetch.jsonc": "gnome/fastfetch.jsonc",
}

# What the repository root keeps for `omarchy theme install`: colour only,
# since an installed theme may not ship Lua or terminal configs anyway.
ROOT_FILES = ("colors.toml", "shell.toml")


class TemplateContext:
    """Every name a template can use: colours in `#rrggbb`, bare `rrggbb`,
    `r;g;b` and dconf float forms, plus the user's settings."""

    def __init__(self, palette: Palette, settings: Settings | None = None):
        self.palette = palette
        self.settings = settings or Settings()

    def values(self) -> dict[str, str]:
        accent = self.palette.accent
        frost = self.palette.is_frost
        surfaces = self.palette.surfaces
        colours = {
            **asdict(surfaces),
            **asdict(self.palette.ansi),
            "primary": accent.primary,
            "soft": accent.soft,
            "deep": accent.deep,
            "companion": accent.companion,
            # Menus: by night they sink into the bar's glass; by day they float above it in white.
            "menu_bg": surfaces.raised if frost else surfaces.base,
            "submenu_bg": surfaces.overlay if frost else surfaces.raised,
            "shadow": surfaces.text if frost else surfaces.void,  # always a dark shadow
        }
        values = dict(colours)
        values.update({f"{name}_hex": value.lstrip("#") for name, value in colours.items()})
        for name, value in colours.items():
            r, g, b = hex_to_rgb(value)
            values[f"{name}_rgb"] = f"{r};{g};{b}"  # for ANSI truecolour escapes
            values[f"{name}_rgbf"] = f"['{r / 255:.3f}', '{g / 255:.3f}', '{b / 255:.3f}']"  # for dconf (Open Bar)
            values[f"{name}_rgbc"] = f"{r}, {g}, {b}"  # for CSS rgba() in Waybar and Rofi
        values.update({
            "key": accent.key,
            "title": accent.title,
            "tagline": accent.tagline,
        })
        values.update(self.mode_values(frost))
        values.update(self.settings.values())
        if frost:
            # GNOME's bar and dock sit on a blur that darkens what is behind it;
            # light glass needs more body there or it turns a muddy grey.
            alpha = float(values["gnome_bar_alpha"])
            values["gnome_bar_alpha"] = f"{max(alpha, min(0.9, alpha + 0.3)):.2f}"
        return values


    def mode_values(self, frost: bool) -> dict[str, str]:
        """What changes between night and Frost beyond the palette: shadows, tints, names."""
        title = self.palette.accent.title
        if frost:
            return {
                "mode": "frost", "display": f"{title} Frost", "icons_name": f"Skaynex-{title}-Frost",
                "gtk_theme": "Adwaita", "color_scheme": "default", "scheme": "light",
                "wallpaper": "01-skaynex-daybreak.jpg",
                "on_deep": self.palette.surfaces.bright,
                "card_bg": "rgba(255, 255, 255, 0.72)",
                "shade": "rgba(21, 25, 34, 0.08)", "shade_strong": "rgba(21, 25, 34, 0.14)",
                "scrollbar_outline": "rgba(255, 255, 255, 0.8)",
                "shadow_deep": "rgba(21, 25, 34, 0.18)", "shadow_soft": "rgba(21, 25, 34, 0.10)",
            }
        return {
            "mode": "night", "display": title, "icons_name": f"Skaynex-{title}",
            "gtk_theme": "Adwaita-dark", "color_scheme": "prefer-dark", "scheme": "dark",
            "wallpaper": "01-skaynex-horizon.jpg",
            "on_deep": "#ffffff",
            "card_bg": "rgba(255, 255, 255, 0.04)",
            "shade": "rgba(0, 0, 0, 0.45)", "shade_strong": "rgba(0, 0, 0, 0.55)",
            "scrollbar_outline": "rgba(0, 0, 0, 0.6)",
            "shadow_deep": "rgba(0, 0, 0, 0.6)", "shadow_soft": "rgba(0, 0, 0, 0.5)",
        }


class ThemeBuilder:
    def __init__(self, root: Path, settings: Settings | None = None):
        self.root = root
        self.settings = settings or Settings()
        self.templates = root / "templates"
        self.variants = root / "variants"

    def build_all(self) -> list[Path]:
        written = []
        for palette in VARIANTS.values():
            written += self.build_variant(palette)
            written += self.build_gnome(palette)
            written += self.build_hyprland(palette)
        written += self.build_editors()
        written += self.build_root()
        return written

    def build_gnome(self, palette: Palette, target: Path | None = None) -> list[Path]:
        """The GNOME port of one accent: GTK, terminal, prompt, greeting, switcher env,
        and its Frost (day) twin in frost/, which switch.sh uses when GNOME is light."""
        from skaynex_art.frost import frost

        target = target or self.root / "gnome" / palette.key
        written = self._build_gnome_files(palette, target)
        if not palette.is_frost:
            written += self._build_gnome_files(frost(palette), target / "frost")
        return written

    def _build_gnome_files(self, palette: Palette, target: Path) -> list[Path]:
        target.mkdir(parents=True, exist_ok=True)
        context = TemplateContext(palette, self.settings).values()
        written = []
        for name in GNOME_FILES:
            path = target / name
            path.write_text(self.render(f"gnome/{name}", context), encoding="utf-8")
            written.append(path)
        logo = target / "logo.txt"
        logo.write_text(mark_text(), encoding="utf-8")
        return written + [logo]

    def build_variant(self, palette: Palette, target: Path | None = None) -> list[Path]:
        target = target or self.variants / palette.key
        target.mkdir(parents=True, exist_ok=True)
        context = TemplateContext(palette, self.settings).values()
        written = []
        for name in THEME_FILES:
            path = target / name
            path.write_text(self.render(name, context), encoding="utf-8")
            written.append(path)

        mockup = self.root / "docs" / f"mockup-{palette.key}.png"
        if mockup.exists():
            shutil.copyfile(mockup, target / "preview.png")
            written.append(target / "preview.png")
        return written

    def build_hyprland(self, palette: Palette, target: Path | None = None, home: Path | None = None) -> list[Path]:
        """Skaynex for Hyprland without Omarchy: Hyprland, Waybar, Rofi, mako, hyprlock and friends.

        `home` fills in the greeting's logo path, and is only given when building
        on the user's own machine; files built into the checkout keep the
        __THEME_DIR__ placeholder, so no one's home directory is ever committed."""
        target = target or self.root / "hyprland" / palette.key
        target.mkdir(parents=True, exist_ok=True)
        context = TemplateContext(palette, self.settings).values()
        written = []
        for name in HYPRLAND_FILES:
            path = target / name
            path.write_text(self.render(f"hyprland/{name}", context), encoding="utf-8")
            written.append(path)
        for name, template in HYPRLAND_SHARED.items():
            path = target / name
            text = self.render(template, context)
            # The greeting's logo is read through the stable "current" link.
            if home is not None:
                text = text.replace("__THEME_DIR__", str(home / ".config/skaynex/current/hyprland"))
            path.write_text(text, encoding="utf-8")
            written.append(path)
        logo = target / "logo.txt"
        logo.write_text(mark_text(), encoding="utf-8")
        return written + [logo]

    def build_editors(self) -> list[Path]:
        """VS Code, Neovim and btop themes for every light, shipped and named."""
        from skaynex_art.derive import NAMED_LIGHTS, resolve_palette

        palettes = list(VARIANTS.values()) + [resolve_palette(name) for name in NAMED_LIGHTS]
        root = self.root / "editors"
        themes_dir = root / "vscode" / "themes"
        for folder in (themes_dir, root / "nvim" / "colors", root / "btop"):
            folder.mkdir(parents=True, exist_ok=True)
        written, contributes = [], []
        for palette in palettes:
            context = TemplateContext(palette, self.settings).values()
            outputs = {
                themes_dir / f"skaynex-{palette.key}.json": "editors/vscode-theme.json",
                root / "nvim" / "colors" / f"skaynex-{palette.key}.lua": "editors/nvim.lua",
                root / "btop" / f"skaynex-{palette.key}.theme": "editors/btop.theme",
            }
            for path, template in outputs.items():
                path.write_text(self.render(template, context), encoding="utf-8")
                written.append(path)
            contributes.append({"label": f"Skaynex {palette.accent.title}", "uiTheme": "vs-dark",
                                "path": f"./themes/skaynex-{palette.key}.json"})
        manifest = {
            "name": "skaynex-theme",
            "displayName": "Skaynex",
            "description": "Glass-dark themes in ten lights, matching the Skaynex desktop.",
            "version": "1.0.0",
            "publisher": "zerotracedev",
            "license": "MIT",
            "repository": {"type": "git", "url": "https://github.com/zerotracedev/omarchy-skaynex-theme"},
            "engines": {"vscode": "^1.80.0"},
            "categories": ["Themes"],
            "keywords": ["dark", "glass", "skaynex", "omarchy", "hyprland"],
            "icon": "icon.png",
            "contributes": {"themes": contributes},
        }
        manifest_path = root / "vscode" / "package.json"
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        vsix = build_vsix(root / "vscode", root / f"skaynex-theme-{manifest['version']}.vsix")
        return written + [manifest_path, vsix]

    def build_root(self) -> list[Path]:
        """Mirror the default variant's colour files, backgrounds and preview at the repo root."""
        source = self.variants / DEFAULT_VARIANT
        written = []
        for name in ROOT_FILES + ("preview.png",):
            if (source / name).exists():
                shutil.copyfile(source / name, self.root / name)
                written.append(self.root / name)

        backgrounds = self.root / "backgrounds"
        if backgrounds.exists():
            shutil.rmtree(backgrounds)
        if (source / "backgrounds").exists():
            shutil.copytree(source / "backgrounds", backgrounds)
            written.append(backgrounds)
        return written

    def render(self, name: str, context: dict[str, str]) -> str:
        template = ThemeTemplate((self.templates / f"{name}.tpl").read_text(encoding="utf-8"))
        # substitute (not safe_substitute): a misspelt name fails the build
        # instead of shipping a literal @{name} into someone's config.
        return template.substitute(context)


class ThemeTemplate(Template):
    """Placeholders are `@{name}` only.

    `$` belongs to Lua patterns, Starship variables and shell snippets, and a
    bare `@word` appears in Lua annotations (`---@diagnostic`), so neither may
    be read as a placeholder. `@@` writes a literal `@`.
    """

    delimiter = "@"
    pattern = r"""
        @(?:
          (?P<escaped>@) |
          \{(?P<braced>[a-z_][a-z0-9_]*)\} |
          (?P<named>(?!x)x) |
          (?P<invalid>(?!x)x)
        )
    """
