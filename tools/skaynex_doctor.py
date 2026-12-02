#!/usr/bin/env python3
"""skaynex doctor: what this system has, what Skaynex still needs, and the exact
command to install it with this distribution's package manager.

Never installs anything itself; it only reports.
"""

from __future__ import annotations

import importlib.util
import os
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from skaynex_i18n import N_, _  # noqa: E402

MIN_HYPRLAND = (0, 55)


# --------------------------------------------------------------------------- #
# The system
# --------------------------------------------------------------------------- #

@dataclass(frozen=True)
class Distro:
    name: str
    family: str  # arch, debian, fedora, suse, nixos, other

    @classmethod
    def detect(cls, os_release: Path = Path("/etc/os-release")) -> "Distro":
        values = {}
        if os_release.exists():
            for line in os_release.read_text(encoding="utf-8").splitlines():
                if "=" in line:
                    key, value = line.split("=", 1)
                    values[key] = value.strip().strip('"')
        ids = {values.get("ID", "")} | set(values.get("ID_LIKE", "").split())
        family = next((family for family, members in FAMILIES.items() if ids & members), "other")
        return cls(values.get("PRETTY_NAME", values.get("ID", "unknown")), family)


FAMILIES = {
    "arch": {"arch", "cachyos", "endeavouros", "manjaro", "garuda", "artix", "omarchy"},
    "debian": {"debian", "ubuntu", "linuxmint", "pop", "elementary", "zorin", "neon"},
    "fedora": {"fedora", "rhel", "centos", "nobara", "ultramarine"},
    "suse": {"opensuse", "opensuse-tumbleweed", "opensuse-leap", "suse"},
    "nixos": {"nixos"},
}

INSTALL_COMMAND = {
    "arch": "sudo pacman -S --needed {}",
    "debian": "sudo apt install {}",
    "fedora": "sudo dnf install {}",
    "suse": "sudo zypper install {}",
}


def desktop() -> tuple[str, str]:
    """('omarchy' | 'hyprland' | 'gnome' | 'other', detail)."""
    if shutil.which("omarchy"):
        return "omarchy", "Omarchy"
    version = hyprland_version()
    if version:
        return "hyprland", f"Hyprland {'.'.join(map(str, version))}"
    current = os.environ.get("XDG_CURRENT_DESKTOP", "")
    if "GNOME" in current or shutil.which("gnome-shell"):
        return "gnome", f"GNOME ({current or _('not the running session')})"
    return "other", current or _("unknown desktop")


def hyprland_version() -> tuple[int, ...] | None:
    for command in (["hyprctl", "version"], ["Hyprland", "--version"]):
        if shutil.which(command[0]):
            try:
                text = subprocess.run(command, capture_output=True, text=True, timeout=5).stdout
            except (OSError, subprocess.TimeoutExpired):
                continue
            match = re.search(r"(\d+)\.(\d+)(?:\.(\d+))?", text)
            if match:
                return tuple(int(part) for part in match.groups() if part is not None)
    return None


# --------------------------------------------------------------------------- #
# What Skaynex uses
# --------------------------------------------------------------------------- #

@dataclass(frozen=True)
class Requirement:
    name: str
    why: str
    present: callable
    packages: dict = field(default_factory=dict)  # family -> package names ("" = not packaged)
    url: str = ""
    needed_for: tuple = ("omarchy", "hyprland", "gnome")
    essential: bool = False


def has(command: str):
    return lambda: shutil.which(command) is not None


def has_module(module: str):
    return lambda: importlib.util.find_spec(module) is not None


def has_gi(namespace: str, version: str):
    def check() -> bool:
        if importlib.util.find_spec("gi") is None:
            return False
        try:
            import gi
            gi.require_version(namespace, version)
            return True
        except (ValueError, ImportError):
            return False
    return check


def has_font(family: str):
    def check() -> bool:
        if not shutil.which("fc-list"):
            return False
        out = subprocess.run(["fc-list", ":", "family"], capture_output=True, text=True).stdout
        return family in out
    return check


def has_extension(uuid: str):
    return lambda: any(Path(root, uuid).exists() for root in (
        Path.home() / ".local/share/gnome-shell/extensions", Path("/usr/share/gnome-shell/extensions")))


REQUIREMENTS = (
    Requirement("python3", N_("builds themes from your settings"), has("python3"),
                {"arch": "python", "debian": "python3", "fedora": "python3", "suse": "python3"}, essential=True),
    Requirement("Pillow", N_("custom colours and new wallpapers"), has_module("PIL"),
                {"arch": "python-pillow", "debian": "python3-pil", "fedora": "python3-pillow", "suse": "python3-Pillow"}),
    Requirement("PyGObject + libadwaita", N_("the Skaynex Settings window"), has_gi("Adw", "1"),
                {"arch": "python-gobject libadwaita", "debian": "python3-gi gir1.2-adw-1",
                 "fedora": "python3-gobject libadwaita", "suse": "python3-gobject typelib-1_0-Adw-1"}),
    Requirement("JetBrainsMono Nerd Font", N_("the prompt, bar and greeting icons"), has_font("JetBrainsMono Nerd Font"),
                {"arch": "ttf-jetbrains-mono-nerd", "debian": "", "fedora": "", "suse": ""},
                "https://www.nerdfonts.com/font-downloads"),
    Requirement("starship", N_("the Skaynex prompt (Omarchy and Hyprland)"), has("starship"),
                {"arch": "starship", "debian": "", "fedora": "", "suse": "starship"}, "https://starship.rs",
                needed_for=("omarchy", "hyprland")),
    Requirement("fastfetch", N_("the greeting"), has("fastfetch"),
                # Not in Ubuntu 24.04 or Debian 12 (it is in Ubuntu 24.10+): point to the project.
                {"arch": "fastfetch", "debian": "", "fedora": "fastfetch", "suse": "fastfetch"},
                "https://github.com/fastfetch-cli/fastfetch#installation"),
    Requirement("waybar", N_("the glass bar"), has("waybar"),
                {"arch": "waybar", "debian": "waybar", "fedora": "waybar", "suse": "waybar"}, needed_for=("hyprland",)),
    Requirement("rofi", N_("the launcher (rofi 1.7.6+ or 2.x, with Wayland)"), has("rofi"),
                {"arch": "rofi", "debian": "rofi", "fedora": "rofi-wayland", "suse": "rofi-wayland"}, needed_for=("hyprland",)),
    Requirement("mako", N_("notifications"), has("mako"),
                {"arch": "mako", "debian": "mako-notifier", "fedora": "mako", "suse": "mako"}, needed_for=("hyprland",)),
    Requirement("hyprlock", N_("the lock screen"), has("hyprlock"),
                {"arch": "hyprlock", "debian": "", "fedora": "hyprlock", "suse": "hyprlock"},
                "https://github.com/hyprwm/hyprlock", needed_for=("hyprland",)),
    Requirement("swww", N_("wallpapers with transitions (hyprpaper or swaybg also work)"),
                lambda: any(shutil.which(tool) for tool in ("swww", "hyprpaper", "swaybg")),
                {"arch": "swww", "debian": "swaybg", "fedora": "swaybg", "suse": "swww"}, needed_for=("hyprland",)),
    Requirement("Open Bar", N_("the glass top bar on GNOME"), has_extension("openbar@neuromorph"),
                {}, "https://extensions.gnome.org/extension/6580/open-bar/", needed_for=("gnome",)),
    Requirement("Blur my Shell", N_("blur behind the bar and the terminal on GNOME"), has_extension("blur-my-shell@aunetx"),
                {}, "https://extensions.gnome.org/extension/3193/blur-my-shell/", needed_for=("gnome",)),
)


# --------------------------------------------------------------------------- #
# Report
# --------------------------------------------------------------------------- #

class Report:
    OK, MISSING = "\033[32m✓\033[0m", "\033[33m•\033[0m"

    def __init__(self, distro: Distro, where: str, detail: str):
        self.distro, self.where, self.detail = distro, where, detail

    def run(self) -> int:
        print(f"\n  \033[1mSkaynex doctor\033[0m   {self.distro.name} · {self.detail}\n")
        problems = self.platform_problems()
        relevant = [r for r in REQUIREMENTS if self.where in r.needed_for or self.where == "other"]
        missing = []
        for requirement in relevant:
            present = requirement.present()
            mark = self.OK if present else self.MISSING
            print(f"  {mark} {requirement.name:<26} {_(requirement.why)}")
            if not present:
                missing.append(requirement)
        print()
        for problem in problems:
            print(f"  \033[31m!\033[0m {problem}")
        self.print_fixes(missing)
        print("  " + _("Install with: {command}").format(command=self.installer()) + "\n")
        essential_missing = any(r.essential for r in missing)
        return 1 if problems or essential_missing else 0

    def platform_problems(self) -> list[str]:
        if self.where == "hyprland":
            version = hyprland_version()
            if version and version[:2] < MIN_HYPRLAND:
                return [_("Hyprland {version} is too old: Skaynex needs {minimum}+ (Lua config). "
                          "Update Hyprland, or use GNOME.").format(
                    version=".".join(map(str, version)), minimum=f"{MIN_HYPRLAND[0]}.{MIN_HYPRLAND[1]}")]
        if self.where == "other":
            return [_("No Omarchy, Hyprland or GNOME found: Skaynex supports those three.")]
        return []

    def print_fixes(self, missing: list[Requirement]) -> None:
        if not missing:
            print("  " + _("Everything Skaynex uses is here.") + "\n")
            return
        template = INSTALL_COMMAND.get(self.distro.family)
        packaged = [r.packages.get(self.distro.family, "") for r in missing]
        names = " ".join(name for name in packaged if name)
        if template and names:
            print("  " + _("Install the missing packages:") + f"\n    {template.format(names)}\n")
        for requirement, package in zip(missing, packaged):
            if not package and requirement.url:
                print("  " + _("{name}: not packaged here, see {url}").format(name=requirement.name, url=requirement.url))
        if any(not p and r.url for r, p in zip(missing, packaged)):
            print()

    def installer(self) -> str:
        return {"omarchy": "./install.sh", "hyprland": "./install-hyprland.sh",
                "gnome": "./install-gnome.sh"}.get(self.where, _("(no supported desktop found)"))


def main() -> int:
    where, detail = desktop()
    return Report(Distro.detect(), where, detail).run()


if __name__ == "__main__":
    sys.exit(main())
