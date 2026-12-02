#!/usr/bin/env python3
"""Skaynex Settings: a small GTK 4 / libadwaita window for the skaynex command.

Every change is applied at once by running `skaynex` in the background, so the
window never freezes and the command stays the single place that changes the
desktop. Needs PyGObject with GTK 4 and libadwaita (present on GNOME and on
Omarchy).
"""

from __future__ import annotations

import sys
from pathlib import Path

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, Gio, GLib, Gtk  # noqa: E402

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))

from skaynex_art.derive import NAMED_LIGHTS, resolve_palette  # noqa: E402
from skaynex_i18n import N_, _  # noqa: E402
from skaynex_art.palette import VARIANTS  # noqa: E402
from skaynex_theme.settings import CORNERS_RANGE, GAPS, GLASS, MODES, MOTION, Settings, parse_schedule  # noqa: E402

SKAYNEX = str(ROOT / "bin" / "skaynex")
APP_ID = "dev.skaynex.Settings"
AUTO_TIMER = Path.home() / ".config" / "systemd" / "user" / "skaynex-auto.timer"

# What each setting word is called on screen, and a line about what it does.
LABELS = {
    "off": N_("Off"), "soft": N_("Soft"), "balanced": N_("Balanced"), "strong": N_("Strong"),
    "lively": N_("Lively"), "calm": N_("Calm"),
    "compact": N_("Compact"), "normal": N_("Normal"), "wide": N_("Wide"),
    "auto": N_("Follow the system"), "night": N_("Night"), "frost": N_("Frost"),
    "any": N_("Any"),
}
GLASS_HINTS = {
    "off": N_("Solid surfaces, no blur"),
    "soft": N_("A light frost"),
    "balanced": N_("Frosted glass, as designed"),
    "strong": N_("Deep glass, most see-through"),
}
MOTION_HINTS = {
    "lively": N_("Windows rise with a little bounce"),
    "calm": N_("Slower, gentler transitions"),
    "off": N_("No animation"),
}
GAPS_HINTS = {"compact": N_("Tight"), "normal": N_("Balanced"), "wide": N_("Airy")}
MODE_HINTS = {
    "auto": N_("Frost while the system is light, night while it is dark"),
    "night": N_("Always night"),
    "frost": N_("Always Frost, Skaynex by day"),
}
SCENE_CHOICES = ("any", "horizon", "aurora", "drift", "refraction")


def label(word: str) -> str:
    """A setting word as shown: translated if it has a label, else a name (Horizon, Crimson)."""
    return _(LABELS[word]) if word in LABELS else word.title()


class CommandRunner:
    """Runs `skaynex ...` without blocking the window; one command at a time."""

    def __init__(self, on_busy, on_done):
        self.on_busy = on_busy
        self.on_done = on_done
        self.queue: list[tuple[list[str], str]] = []
        self.running = False

    def run(self, args: list[str], message: str) -> None:
        self.queue.append((args, message))
        if not self.running:
            self.next()

    def next(self) -> None:
        if not self.queue:
            self.running = False
            self.on_busy(False)
            return
        args, message = self.queue.pop(0)
        self.running = True
        self.on_busy(True)
        process = Gio.Subprocess.new([SKAYNEX, *args],
                                     Gio.SubprocessFlags.STDOUT_PIPE | Gio.SubprocessFlags.STDERR_MERGE)
        process.communicate_utf8_async(None, None, self.finished, message)

    def finished(self, process: Gio.Subprocess, result: Gio.AsyncResult, message: str) -> None:
        _, output, _ = process.communicate_utf8_finish(result)
        ok = process.get_successful()
        detail = (output or "").strip().splitlines()
        self.on_done(ok, message if ok else (detail[-1] if detail else _("Something went wrong")))
        self.next()


class SwatchButton(Gtk.Button):
    """A round colour button for one accent (coloured by the app stylesheet)."""

    def __init__(self, key: str, tooltip: str):
        super().__init__(tooltip_text=tooltip, valign=Gtk.Align.CENTER, css_classes=["skaynex-swatch"])
        self.set_child(Gtk.Box(width_request=34, height_request=34, css_classes=["swatch-fill", f"swatch-{key}"]))

    def set_active(self, active: bool) -> None:
        (self.add_css_class if active else self.remove_css_class)("active")


class SettingsWindow(Adw.ApplicationWindow):
    def __init__(self, app: Adw.Application):
        super().__init__(application=app, title="Skaynex", default_width=560, default_height=720)
        self.settings = Settings.load()
        self.loading = True
        self.corner_timer = 0

        self.toasts = Adw.ToastOverlay()
        self.spinner = Gtk.Spinner()
        self.runner = CommandRunner(self.set_busy, self.command_done)

        header = Adw.HeaderBar()
        header.pack_end(self.spinner)
        page = Adw.PreferencesPage()
        page.add(self.light_group())
        page.add(self.mode_group())
        page.add(self.glass_group())
        page.add(self.layout_group())
        page.add(self.wallpaper_group())

        view = Adw.ToolbarView()
        view.add_top_bar(header)
        view.set_content(page)
        self.toasts.set_child(view)
        self.set_content(self.toasts)
        self.loading = False

    # Groups --------------------------------------------------------------- #

    def light_group(self) -> Adw.PreferencesGroup:
        group = Adw.PreferencesGroup(title=_("Light"), description=_("The one colour of Skaynex: rims, focus, selection"))
        row = Adw.ActionRow(title=_("Accent"), subtitle=self.accent_label())
        self.accent_row = row
        swatches = Gtk.Box(spacing=10, valign=Gtk.Align.CENTER)
        self.swatches: dict[str, SwatchButton] = {}
        for key, palette in VARIANTS.items():
            button = SwatchButton(key, palette.accent.title)
            button.connect("clicked", self.on_accent, key)
            button.set_active(self.settings.accent == key)
            self.swatches[key] = button
            swatches.append(button)
        custom = Gtk.Button(icon_name="color-select-symbolic", tooltip_text=_("Any colour…"),
                            valign=Gtk.Align.CENTER, css_classes=["circular", "flat"])
        custom.connect("clicked", self.on_custom_colour)
        swatches.append(custom)
        row.add_suffix(swatches)
        group.add(row)

        more = Adw.ActionRow(title=_("More lights"), subtitle=_("Built for you on demand"))
        lights = Gtk.Box(spacing=10, valign=Gtk.Align.CENTER)
        for key in NAMED_LIGHTS:
            button = SwatchButton(key, key.title())
            button.connect("clicked", self.on_named_light, key)
            button.set_active(self.settings.accent == key)
            self.swatches[key] = button
            lights.append(button)
        more.add_suffix(lights)
        group.add(more)

        auto = Adw.SwitchRow(title=_("Follow the time of day"),
                             subtitle=self.schedule_label())
        auto.set_active(AUTO_TIMER.exists())
        auto.connect("notify::active", self.on_auto)
        group.add(auto)
        return group

    def schedule_label(self) -> str:
        spans = parse_schedule(self.settings.schedule)
        return "  ·  ".join(f"{start:02d}–{end:02d} {light.title()}" for start, end, light in spans)

    def mode_group(self) -> Adw.PreferencesGroup:
        group = Adw.PreferencesGroup(title=_("Night and day"),
                                     description=_("Frost is Skaynex by day, on frosted white (GNOME)"))
        group.add(self.choice_row(_("Mode"), "mode", MODES, MODE_HINTS))
        return group

    def glass_group(self) -> Adw.PreferencesGroup:
        group = Adw.PreferencesGroup(title=_("Glass and motion"))
        group.add(self.choice_row(_("Glass"), "glass", tuple(GLASS), GLASS_HINTS))
        group.add(self.choice_row(_("Motion"), "motion", tuple(MOTION), MOTION_HINTS))
        return group

    def layout_group(self) -> Adw.PreferencesGroup:
        group = Adw.PreferencesGroup(title=_("Layout"), description=_("Omarchy uses gaps; both desktops use corners"))
        group.add(self.choice_row(_("Gaps between windows"), "gaps", tuple(GAPS), GAPS_HINTS))
        corners = Adw.SpinRow.new_with_range(*CORNERS_RANGE, 1)
        corners.set_title(_("Corner radius"))
        corners.set_subtitle(_("Windows, bar and menus share it"))
        corners.set_value(self.settings.corners)
        corners.connect("notify::value", self.on_corners)
        group.add(corners)
        return group

    def wallpaper_group(self) -> Adw.PreferencesGroup:
        group = Adw.PreferencesGroup(title=_("Wallpaper"),
                                     description=_("Every variation is new, drawn for you in your light"))
        self.scene_row = Adw.ComboRow(title=_("Scene"), model=Gtk.StringList.new([label(s) for s in SCENE_CHOICES]))
        group.add(self.scene_row)
        row = Adw.ActionRow(title=_("New variation"), subtitle=_("Takes a few seconds"))
        button = Gtk.Button(label=_("Create"), valign=Gtk.Align.CENTER, css_classes=["suggested-action", "pill"])
        button.connect("clicked", self.on_new_wallpaper)
        row.add_suffix(button)
        group.add(row)
        return group

    def choice_row(self, title: str, key: str, choices: tuple[str, ...], hints: dict[str, str]) -> Adw.ComboRow:
        row = Adw.ComboRow(title=title, model=Gtk.StringList.new([label(c) for c in choices]))
        current = getattr(self.settings, key)
        row.set_selected(choices.index(current))
        row.set_subtitle(_(hints[current]))
        row.connect("notify::selected", self.on_choice, key, choices, hints)
        return row

    # Actions -------------------------------------------------------------- #

    def on_accent(self, _button: Gtk.Button, key: str) -> None:
        self.mark_accent(key)
        self.runner.run(["accent", key], _("Skaynex {light}").format(light=key.title()))

    def on_auto(self, row: Adw.SwitchRow, _param) -> None:
        if row.get_active():
            self.runner.run(["auto", "on"], _("Skaynex follows the time of day"))
        else:
            self.runner.run(["auto", "off"], _("Skaynex keeps the light you choose"))

    def on_named_light(self, _button: Gtk.Button, key: str) -> None:
        self.mark_accent(key)
        self.toast(_("Building Skaynex {light}…").format(light=key.title()))
        self.runner.run(["accent", key], _("Skaynex {light}").format(light=key.title()))

    def on_custom_colour(self, _button: Gtk.Button) -> None:
        dialog = Gtk.ColorDialog(title=_("Choose your light"), with_alpha=False)
        dialog.choose_rgba(self, None, None, self.on_colour_chosen)

    def on_colour_chosen(self, dialog: Gtk.ColorDialog, result: Gio.AsyncResult) -> None:
        try:
            rgba = dialog.choose_rgba_finish(result)
        except GLib.Error:
            return  # dismissed
        colour = "#{:02x}{:02x}{:02x}".format(*(round(c * 255) for c in (rgba.red, rgba.green, rgba.blue)))
        self.mark_accent(colour)
        self.toast(_("Building Skaynex in {colour}…").format(colour=colour))
        self.runner.run(["accent", colour], _("Skaynex in {colour}").format(colour=colour))

    def on_choice(self, row: Adw.ComboRow, _param, key: str, choices: tuple[str, ...], hints: dict[str, str]) -> None:
        value = choices[row.get_selected()]
        row.set_subtitle(_(hints[value]))
        if self.loading:
            return
        done = _("{setting}: {value}").format(setting=row.get_title(), value=label(value))
        if key == "mode":  # switches at once, without rebuilding the theme
            self.runner.run(["mode", value], done)
        else:
            self.runner.run(["set", key, value], done)

    def on_corners(self, row: Adw.SpinRow, _param) -> None:
        # Wait for the value to settle before rebuilding the theme.
        if self.corner_timer:
            GLib.source_remove(self.corner_timer)
        self.corner_timer = GLib.timeout_add(700, self.apply_corners, row)

    def apply_corners(self, row: Adw.SpinRow) -> bool:
        self.corner_timer = 0
        value = str(int(row.get_value()))
        self.runner.run(["set", "corners", value], _("Corners: {value}").format(value=value))
        return GLib.SOURCE_REMOVE

    def on_new_wallpaper(self, _button: Gtk.Button) -> None:
        scene = SCENE_CHOICES[self.scene_row.get_selected()]
        args = ["wallpaper", "new"] + ([] if scene == "any" else [scene])
        self.runner.run(args, _("New wallpaper"))

    # Feedback ------------------------------------------------------------- #

    def mark_accent(self, accent: str) -> None:
        for key, button in self.swatches.items():
            button.set_active(key == accent)
        self.accent_row.set_subtitle(accent.title() if accent in VARIANTS or accent in NAMED_LIGHTS else accent)

    def accent_label(self) -> str:
        accent = self.settings.accent
        return accent.title() if accent in VARIANTS or accent in NAMED_LIGHTS else accent

    def set_busy(self, busy: bool) -> None:
        self.spinner.set_spinning(busy)

    def command_done(self, ok: bool, message: str) -> None:
        self.toast(message if ok else _("Could not apply: {message}").format(message=message))

    def toast(self, message: str) -> None:
        self.toasts.add_toast(Adw.Toast(title=message, timeout=2))


def stylesheet() -> str:
    palettes = {**VARIANTS, **{key: resolve_palette(key) for key in NAMED_LIGHTS}}
    swatches = "\n".join(
        f".swatch-{key} {{ background: linear-gradient(135deg, {p.accent.soft}, {p.accent.primary} 55%, {p.accent.companion}); }}"
        for key, p in palettes.items()
    )
    return f"""
.skaynex-swatch {{ padding: 3px; border-radius: 999px; background: none; min-width: 0; min-height: 0; }}
.skaynex-swatch .swatch-fill {{ border-radius: 999px; }}
.skaynex-swatch.active {{ box-shadow: 0 0 0 2px @window_fg_color; }}
{swatches}
"""


def load_css(provider: Gtk.CssProvider, css: str) -> None:
    if hasattr(provider, "load_from_string"):  # GTK 4.12+
        provider.load_from_string(css)
    else:
        provider.load_from_data(css.encode())


class SkaynexSettings(Adw.Application):
    def __init__(self):
        super().__init__(application_id=APP_ID, flags=Gio.ApplicationFlags.DEFAULT_FLAGS)

    def do_activate(self) -> None:
        provider = Gtk.CssProvider()
        load_css(provider, stylesheet())
        Gtk.StyleContext.add_provider_for_display(Gdk.Display.get_default(), provider,
                                                  Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        (self.props.active_window or SettingsWindow(self)).present()


if __name__ == "__main__":
    sys.exit(SkaynexSettings().run(sys.argv))
