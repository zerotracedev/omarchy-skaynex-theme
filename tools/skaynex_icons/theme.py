"""Build one freedesktop icon theme per accent: Skaynex-<Accent>/.

Drawn: places, common file types, drives and trash, and applications by what
they do (terminal, files, settings, browser, editor, ...). Brand logos are not
redrawn: an app is given a Skaynex icon only under its generic freedesktop name
or a desktop-environment app id, and everything else is inherited from Adwaita,
so no app is ever left without an icon.
"""

from __future__ import annotations

import shutil
from collections.abc import Callable
from pathlib import Path

from skaynex_art.palette import Palette

from .painter import IconPainter, Label

Recipe = Callable[[IconPainter], str]
SMALL_SIZES = (16, 24)

# Application icon names -> symbol. Generic names first, then app ids.
APPS: dict[str, str] = {}
for symbol, names in {
    "terminal": ("utilities-terminal", "org.gnome.Terminal", "org.gnome.Console", "org.gnome.Ptyxis",
                 "Alacritty", "kitty", "foot", "com.mitchellh.ghostty"),
    "folder": ("system-file-manager", "org.gnome.Nautilus", "nautilus", "thunar", "org.xfce.thunar"),
    "gear": ("preferences-system", "preferences-desktop", "org.gnome.Settings", "gnome-control-center"),
    "globe": ("web-browser", "internet-web-browser", "org.gnome.Epiphany"),
    "pen": ("accessories-text-editor", "text-editor", "org.gnome.TextEditor", "org.gnome.gedit"),
    "code": ("applications-development", "nvim", "org.gnome.Builder"),
    "calculator": ("accessories-calculator", "org.gnome.Calculator"),
    "calendar": ("x-office-calendar", "office-calendar", "org.gnome.Calendar"),
    "clock": ("preferences-system-time", "org.gnome.clocks"),
    "mail": ("internet-mail", "mail-client", "org.gnome.Geary"),
    "chat": ("internet-chat", "im-client", "org.gnome.Fractal", "org.gnome.Polari"),
    "pulse": ("utilities-system-monitor", "org.gnome.SystemMonitor", "gnome-system-monitor", "btop"),
    "bag": ("system-software-install", "org.gnome.Software", "software-store"),
    "image": ("image-viewer", "org.gnome.Loupe", "org.gnome.eog", "eog"),
    "book": ("org.gnome.Papers", "org.gnome.Evince", "evince", "accessories-dictionary"),
    "music": ("multimedia-audio-player", "org.gnome.Music"),
    "play": ("multimedia-video-player", "org.gnome.Totem", "org.gnome.Showtime"),
    "archive": ("org.gnome.FileRoller", "file-roller", "utilities-file-archiver"),
    "camera": ("camera-app", "org.gnome.Snapshot", "org.gnome.Cheese"),
    "screenshot": ("applets-screenshooter", "org.gnome.Screenshot"),
    "disc": ("org.gnome.DiskUtility", "gnome-disks", "drive-optical"),
    "lock": ("org.gnome.seahorse.Application", "seahorse", "preferences-desktop-user-password"),
    "palette": ("org.gnome.tweaks", "preferences-desktop-theme", "preferences-desktop-wallpaper"),
    "wifi": ("preferences-system-network", "network-wireless"),
    "display": ("preferences-desktop-display", "video-display"),
    "power": ("system-shutdown", "gnome-power-manager", "org.gnome.PowerStats"),
}.items():
    for name in names:
        APPS[name] = symbol


def catalogue() -> dict[str, dict[str, Recipe]]:
    """Context directory -> icon name -> how to paint it (large, scalable)."""
    def doc(colour: Callable[[IconPainter], str], text: str = "", symbol: str = "") -> Recipe:
        return lambda painter: painter.document(Label(colour(painter), text, symbol))

    accent = lambda p: p.a.soft  # noqa: E731
    ansi = lambda name: (lambda p: getattr(p.ansi, name))  # noqa: E731

    places: dict[str, Recipe] = {
        "folder": lambda p: p.folder(),
        "folder-open": lambda p: p.folder(open_=True),
        "inode-directory": lambda p: p.folder(),
        "folder-drag-accept": lambda p: p.folder(open_=True),
        "user-home": lambda p: p.folder("home"),
        "user-desktop": lambda p: p.folder("desktop"),
        "folder-documents": lambda p: p.folder("documents"),
        "folder-download": lambda p: p.folder("download"),
        "folder-music": lambda p: p.folder("music"),
        "folder-pictures": lambda p: p.folder("pictures"),
        "folder-videos": lambda p: p.folder("videos"),
        "folder-templates": lambda p: p.folder("templates"),
        "folder-publicshare": lambda p: p.folder("share"),
        "folder-remote": lambda p: p.folder("remote"),
        "user-bookmarks": lambda p: p.folder("bookmark"),
        "network-workgroup": lambda p: p.folder("network"),
        "user-trash": lambda p: p.trash(),
        "user-trash-full": lambda p: p.trash(full=True),
    }
    mimetypes: dict[str, Recipe] = {
        "text-x-generic": doc(accent, "TXT"),
        "text-markdown": doc(accent, "MD"),
        "text-x-script": doc(ansi("green"), symbol="terminal"),
        "application-x-shellscript": doc(ansi("green"), symbol="terminal"),
        "text-html": doc(ansi("orange"), "HTML", "code"),
        "text-x-python": doc(ansi("blue"), "PY", "code"),
        "text-x-javascript": doc(ansi("yellow"), "JS", "code"),
        "application-javascript": doc(ansi("yellow"), "JS", "code"),
        "application-json": doc(ansi("yellow"), "JSON", "code"),
        "text-x-csrc": doc(ansi("blue"), "C", "code"),
        "text-x-rust": doc(ansi("orange"), "RS", "code"),
        "application-pdf": doc(ansi("red"), "PDF", "book"),
        "image-x-generic": doc(ansi("blue"), "IMG", "image"),
        "video-x-generic": doc(ansi("orange"), "VIDEO", "play"),
        "audio-x-generic": doc(ansi("magenta"), "AUDIO", "wave"),
        "package-x-generic": doc(ansi("yellow"), "ZIP", "archive"),
        "application-x-executable": doc(accent, "APP", "gear"),
        "application-x-generic": doc(ansi("cyan"), "FILE"),
        "font-x-generic": doc(accent, "FONT", "font"),
        "x-office-document": doc(ansi("blue"), "DOC", "pen"),
        "x-office-spreadsheet": doc(ansi("green"), "SHEET", "templates"),
        "x-office-presentation": doc(ansi("orange"), "SLIDES", "display"),
    }
    devices: dict[str, Recipe] = {
        "drive-harddisk": lambda p: p.drive(),
        "drive-removable-media": lambda p: p.drive(removable=True),
        "media-removable": lambda p: p.drive(removable=True),
    }
    apps: dict[str, Recipe] = {"skaynex": lambda p: p.mark()}
    apps.update({name: (lambda symbol: lambda p: p.app(symbol))(symbol) for name, symbol in APPS.items()})
    return {"places": places, "mimetypes": mimetypes, "devices": devices, "apps": apps}


def small_catalogue() -> dict[str, dict[str, Recipe]]:
    """Simplified drawings for 16 and 24 px, for the icons seen that small."""
    folder_symbols = {
        "folder": None, "inode-directory": None, "folder-open": None, "user-home": "home",
        "user-desktop": "desktop", "folder-documents": "documents", "folder-download": "download",
        "folder-music": "music", "folder-pictures": "pictures", "folder-videos": "videos",
        "folder-templates": "templates", "folder-publicshare": "share", "folder-remote": "remote",
    }
    places = {name: (lambda symbol: lambda p: p.folder_small(symbol))(symbol) for name, symbol in folder_symbols.items()}
    large = catalogue()
    mimetypes = {}
    for name in large["mimetypes"]:
        mimetypes[name] = (lambda name: lambda p: p.document_small(Label(_label_colour(p, name))))(name)
    apps = {name: (lambda symbol: lambda p: p.app_small(symbol))(symbol) for name, symbol in APPS.items()}
    return {"places": places, "mimetypes": mimetypes, "apps": apps}


def _label_colour(painter: IconPainter, name: str) -> str:
    """The type colour of a document at small sizes (matches the large label)."""
    ansi = painter.ansi
    by_prefix = (("application-pdf", ansi.red), ("image", ansi.blue), ("video", ansi.orange),
                 ("audio", ansi.magenta), ("package", ansi.yellow), ("text-x-python", ansi.blue),
                 ("text-x-csrc", ansi.blue), ("text-html", ansi.orange), ("text-x-rust", ansi.orange),
                 ("text-x-javascript", ansi.yellow), ("application-javascript", ansi.yellow),
                 ("application-json", ansi.yellow), ("text-x-script", ansi.green),
                 ("application-x-shellscript", ansi.green), ("x-office-spreadsheet", ansi.green),
                 ("x-office-presentation", ansi.orange), ("x-office-document", ansi.blue),
                 ("application-x-generic", ansi.cyan))
    for prefix, colour in by_prefix:
        if name.startswith(prefix):
            return colour
    return painter.a.soft


CONTEXTS = {"places": "Places", "mimetypes": "MimeTypes", "devices": "Devices", "apps": "Applications"}


class IconThemeBuilder:
    def __init__(self, root: Path):
        self.root = root / "icons"

    @staticmethod
    def theme_name(palette: Palette) -> str:
        return f"Skaynex-{palette.accent.title}" + ("-Frost" if palette.is_frost else "")

    def build(self, palette: Palette, target_root: Path | None = None) -> Path:
        target = (target_root or self.root) / self.theme_name(palette)
        if target.exists():
            shutil.rmtree(target)
        painter = IconPainter(palette)
        self.write(target, "scalable", catalogue(), painter)
        for size in SMALL_SIZES:
            self.write(target, f"{size}x{size}", small_catalogue(), painter)
        (target / "index.theme").write_text(self.index(palette), encoding="utf-8")
        return target

    @staticmethod
    def write(target: Path, size_dir: str, icons: dict[str, dict[str, Recipe]], painter: IconPainter) -> None:
        for context, recipes in icons.items():
            folder = target / size_dir / context
            folder.mkdir(parents=True, exist_ok=True)
            for name, recipe in recipes.items():
                (folder / f"{name}.svg").write_text(recipe(painter), encoding="utf-8")

    def index(self, palette: Palette) -> str:
        sections, directories = [], []
        for size in SMALL_SIZES:
            for context in small_catalogue():
                directory = f"{size}x{size}/{context}"
                directories.append(directory)
                sections.append(f"[{directory}]\nSize={size}\nType=Fixed\nContext={CONTEXTS[context]}\n")
        for context in CONTEXTS:
            directory = f"scalable/{context}"
            directories.append(directory)
            sections.append(f"[{directory}]\nSize=64\nMinSize=32\nMaxSize=512\nType=Scalable\nContext={CONTEXTS[context]}\n")
        return (
            "[Icon Theme]\n"
            f"Name=Skaynex {palette.accent.title}\n"
            f"Comment=Skaynex glass icons, {palette.accent.title} light\n"
            "Inherits=Adwaita,hicolor\n"
            "Example=folder\n"
            f"Directories={','.join(directories)}\n\n"
            + "\n".join(sections)
        )
