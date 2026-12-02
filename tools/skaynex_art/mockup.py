"""A design mockup of the Skaynex desktop: glass bar, windows, launcher and a
notification over a wallpaper.

It is an illustration of the intended look (rendered by Pillow, not captured
from Hyprland), used for the README and for design review. The glass is
simulated the way the compositor builds it: blur what is behind the surface,
pull its brightness down, lay a translucent tint over it, then light the rim.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

from .canvas import Mask
from .palette import Palette, hex_to_rgb

Box = tuple[float, float, float, float]


class Fonts:
    """JetBrainsMono Nerd Font when available (it carries the icons), else DejaVu."""

    SEARCH = (
        Path.home() / ".local/share/fonts",
        Path("/usr/share/fonts"),
        Path("/usr/local/share/fonts"),
    )

    def __init__(self, scale: float):
        self.scale = scale
        self.regular = self.find("JetBrainsMonoNerdFontMono-Regular.ttf", "DejaVuSansMono.ttf")
        self.bold = self.find("JetBrainsMonoNerdFontMono-Bold.ttf", "DejaVuSansMono-Bold.ttf")

    def find(self, preferred: str, fallback: str) -> Path | None:
        for name in (preferred, fallback):
            for root in self.SEARCH:
                if root.exists():
                    match = next(root.rglob(name), None)
                    if match:
                        return match
        return None

    def get(self, size: float, bold: bool = False) -> ImageFont.ImageFont:
        path = self.bold if bold else self.regular
        if path is None:
            return ImageFont.load_default()
        return ImageFont.truetype(str(path), max(6, round(size * self.scale)))


@dataclass(frozen=True)
class GlassStyle:
    """How a surface frosts: tuned to match theme/hyprland.lua and shell.toml."""

    blur: float = 26
    brightness: float = 0.92
    saturation: float = 1.45
    tint_alpha: float = 0.44
    sheen_alpha: float = 0.07
    radius: float = 14
    rim_top_alpha: float = 0.38
    rim_bottom_alpha: float = 0.16
    shadow_alpha: float = 0.55
    shadow_offset: float = 12
    shadow_blur: float = 30


class GlassRenderer:
    """Draws frosted panels onto a backdrop image in place."""

    def __init__(self, image: Image.Image, palette: Palette, scale: float):
        self.image = image
        self.palette = palette
        self.scale = scale

    def px(self, value: float) -> float:
        return value * self.scale

    light = False

    def panel(self, box: Box, style: GlassStyle = GlassStyle(), *, rim: tuple | None = None,
              tint: str | None = None) -> None:
        box = tuple(round(v) for v in box)
        style = adapted(style, self.light)
        if self.light and rim is not None:
            rim = (hex_to_rgb(self.palette.surfaces.line), rim[1])
        self.shadow(box, style)
        self.frost(box, style, tint or self.palette.surfaces.base)
        self.rim(box, style, rim)

    def shadow(self, box: Box, style: GlassStyle) -> None:
        x0, y0, x1, y1 = box
        offset = self.px(style.shadow_offset)
        mask = Mask(*self.image.size).rounded_rect((x0, y0 + offset, x1, y1 + offset), self.px(style.radius))
        mask = mask.resolve().filter(ImageFilter.GaussianBlur(self.px(style.shadow_blur)))
        mask = mask.point(lambda v: int(v * style.shadow_alpha))
        self.image.paste(Image.new("RGB", self.image.size, (0, 0, 0)), (0, 0), mask)

    def frost(self, box: Box, style: GlassStyle, tint: str) -> None:
        x0, y0, x1, y1 = box
        pad = int(self.px(style.blur) * 3)
        region = self.image.crop((x0 - pad, y0 - pad, x1 + pad, y1 + pad))
        region = region.filter(ImageFilter.GaussianBlur(self.px(style.blur)))
        region = ImageEnhance.Brightness(region).enhance(style.brightness)
        region = ImageEnhance.Color(region).enhance(style.saturation)
        region = Image.blend(region, Image.new("RGB", region.size, hex_to_rgb(tint)), style.tint_alpha)
        region = region.crop((pad, pad, pad + x1 - x0, pad + y1 - y0))
        region = self.sheen(region, style.sheen_alpha)
        mask = Mask(x1 - x0, y1 - y0).rounded_rect((0, 0, x1 - x0, y1 - y0), self.px(style.radius)).resolve()
        self.image.paste(region, (x0, y0), mask)

    @staticmethod
    def sheen(region: Image.Image, alpha: float) -> Image.Image:
        """Light caught by the upper part of the pane, gone by its middle."""
        w, h = region.size
        fade = Image.linear_gradient("L").resize((w, h)).point(lambda v: int(255 * alpha * max(0.0, 1 - v / 110)))
        return Image.composite(Image.new("RGB", (w, h), (255, 255, 255)), region, fade)

    def rim(self, box: Box, style: GlassStyle, colours: tuple | None) -> None:
        """A hairline lit from above: light at the top edge, the accent at the bottom."""
        x0, y0, x1, y1 = box
        w, h = x1 - x0, y1 - y0
        width = max(1.0, self.px(1.4))
        outer = Mask(w, h).rounded_rect((0, 0, w, h), self.px(style.radius)).resolve()
        inner = Mask(w, h).rounded_rect((width, width, w - width, h - width),
                                        max(0.0, self.px(style.radius) - width)).resolve()
        ring = Image.composite(Image.new("L", (w, h), 0), outer, inner)

        default_top = hex_to_rgb(self.palette.surfaces.line) if self.light else (235, 240, 255)
        top, bottom = colours or (default_top, self.palette.accent.rgb("primary"))
        ramp = Image.linear_gradient("L").resize((w, h))
        colour = Image.composite(Image.new("RGB", (w, h), bottom), Image.new("RGB", (w, h), top), ramp)
        alpha = ramp.point(lambda v: int(255 * (style.rim_top_alpha + (style.rim_bottom_alpha - style.rim_top_alpha) * v / 255)))
        weight = Image.composite(alpha, Image.new("L", (w, h), 0), ring)
        self.image.paste(colour, (x0, y0), weight)


def is_light(palette: Palette) -> bool:
    """Frost (day) palettes have light surfaces."""
    r, g, b = hex_to_rgb(palette.surfaces.void)
    return (r + g + b) / 3 > 160


def adapted(style: GlassStyle, light: bool) -> GlassStyle:
    """Glass by day lifts what is behind it and needs more tint; its shadows are softer."""
    if not light:
        return style
    from dataclasses import replace
    return replace(style, brightness=1.04, saturation=1.15, tint_alpha=min(0.82, style.tint_alpha + 0.2),
                   shadow_alpha=style.shadow_alpha * 0.45, rim_top_alpha=0.55, rim_bottom_alpha=0.35, sheen_alpha=0.18)


class DesktopMockup:
    """Composes the Skaynex desktop for one palette over one wallpaper."""

    WORKSPACES = 5
    ACTIVE_WORKSPACE = 2

    def __init__(self, wallpaper: Image.Image, palette: Palette):
        self.image = wallpaper.copy()
        self.palette = palette
        self.width, self.height = self.image.size
        self.scale = self.width / 1920
        self.fonts = Fonts(self.scale)
        self.glass = GlassRenderer(self.image, palette, self.scale)
        self.draw = ImageDraw.Draw(self.image)
        self.s = palette.surfaces
        self.a = palette.accent
        self.light = is_light(palette)
        self.glass.light = self.light

    def px(self, value: float) -> float:
        return value * self.scale

    def colour(self, value: str):
        return hex_to_rgb(value)

    def render(self) -> Image.Image:
        self.files_window()
        self.terminal_window()
        self.launcher()
        self.notification()
        self.top_bar()
        return self.image

    # Surfaces ------------------------------------------------------------ #

    def top_bar(self) -> None:
        p = self.px
        box = (p(12), p(10), self.width - p(12), p(46))
        self.glass.panel(box, GlassStyle(radius=12, tint_alpha=0.40, shadow_alpha=0.35, shadow_offset=6, sheen_alpha=0.05))
        self.draw = ImageDraw.Draw(self.image)
        cy = (box[1] + box[3]) / 2

        # Left: mark, workspaces.
        self.mark(p(34), cy, p(8))
        x = p(58)
        for index in range(1, self.WORKSPACES + 1):
            active = index == self.ACTIVE_WORKSPACE
            width = p(30) if active else p(8)
            colour = self.colour(self.a.primary) if active else self.colour(self.s.muted)
            self.draw.rounded_rectangle((x, cy - p(4), x + width, cy + p(4)), radius=p(4), fill=colour)
            x += width + p(9)

        # Centre: clock.
        self.text_centered("Wed 2 Dec   21:04", self.width / 2, cy, 13, self.s.text, bold=True)

        # Right: status icons.
        right = self.width - p(34)
        for glyph, label in (("\U000f0079", "84%"), ("\U000f057e", ""), ("\U000f00af", ""), ("\U000f0928", "")):
            if label:
                right -= self.text_width(label, 12)
                self.text(label, right, cy, 12, self.s.subtle, anchor="lm")
                right -= p(6)
            right -= self.text_width(glyph, 14)
            self.text(glyph, right, cy, 14, self.s.text, anchor="lm")
            right -= p(16)
        self.text("\U000f0c79 2.1G", right - self.text_width("\U000f0c79 2.1G", 12), cy, 12, self.a.soft, anchor="lm")

    def terminal_window(self) -> None:
        p = self.px
        box = (p(470), p(170), p(1250), p(760))
        self.glass.panel(box, GlassStyle(radius=14, tint_alpha=0.50),
                         rim=(self.colour(self.a.soft), self.colour(self.a.companion)))
        self.draw = ImageDraw.Draw(self.image)
        x0, y0, x1, _ = box
        line = p(24)
        x, y = x0 + p(28), y0 + p(36)

        self.prompt(x, y, x1 - p(28), "~/projects/skaynex", "main")
        y += line
        self.frame_corner(x, y, top=False)
        self.chevron(x + p(30), y)
        self.text("skaynex accent " + self.a.key, x + p(48), y, 14, self.s.text, anchor="lm")
        y += line * 1.4

        logo_x = x + p(6)
        self.mark(logo_x + p(48), y + p(70), p(46), ring=True)
        info_x = x + p(150)
        rows = (
            ("os", "Omarchy · Arch Linux"),
            ("wm", "Hyprland · glass"),
            ("theme", f"Skaynex {self.a.title}"),
            ("font", "JetBrainsMono Nerd Font"),
            ("shell", "zsh · powerlevel10k"),
            ("uptime", "3 hours, 12 mins"),
        )
        for index, (key, value) in enumerate(rows):
            ry = y + index * line
            self.text(key, info_x, ry, 13, self.a.primary, anchor="lm", bold=True)
            self.text(value, info_x + p(80), ry, 13, self.s.text, anchor="lm")
        swatches = (self.a.primary, self.palette.ansi.green, self.palette.ansi.yellow, self.palette.ansi.blue,
                    self.palette.ansi.magenta, self.palette.ansi.cyan, self.a.companion, self.s.text)
        sy = y + len(rows) * line + p(8)
        for index, value in enumerate(swatches):
            sx = info_x + index * p(30)
            self.draw.rounded_rectangle((sx, sy - p(8), sx + p(22), sy + p(8)), radius=p(5), fill=self.colour(value))

        y = sy + line * 1.8
        self.prompt(x, y, x1 - p(28), "~/projects/skaynex", "main")
        y += line
        self.frame_corner(x, y, top=False)
        self.chevron(x + p(30), y)
        self.draw.rectangle((x + p(48), y - p(9), x + p(57), y + p(9)), fill=self.colour(self.a.primary))

    def files_window(self) -> None:
        p = self.px
        box = (p(84), p(430), p(600), p(980))
        self.glass.panel(box, GlassStyle(radius=14, tint_alpha=0.56, rim_top_alpha=0.18, rim_bottom_alpha=0.08),
                         rim=((200, 205, 220), (120, 128, 150)))
        self.draw = ImageDraw.Draw(self.image)
        x0, y0, x1, y1 = box
        sidebar = x0 + p(150)
        self.draw.line((sidebar, y0 + p(14), sidebar, y1 - p(14)), fill=self.colour(self.s.line), width=max(1, int(p(1))))
        items = ("Home", "Projects", "Downloads", "Pictures", "Music", "Videos")
        for index, item in enumerate(items):
            iy = y0 + p(40) + index * p(34)
            if index == 1:
                self.draw.rounded_rectangle((x0 + p(10), iy - p(14), sidebar - p(10), iy + p(14)), radius=p(8),
                                            fill=self.tint(self.a.primary, 0.18))
                self.draw.rounded_rectangle((x0 + p(10), iy - p(9), x0 + p(13), iy + p(9)), radius=p(2),
                                            fill=self.colour(self.a.primary))
            colour = self.s.text if index == 1 else self.s.subtle
            self.text(item, x0 + p(26), iy, 13, colour, anchor="lm")
        for row in range(3):
            for col in range(3):
                fx = sidebar + p(30) + col * p(118)
                fy = y0 + p(40) + row * p(120)
                self.folder(fx, fy, highlight=(row, col) == (0, 0))
                self.text_centered(("skaynex", "dotfiles", "notes", "assets", "clients", "music", "shots", "work", "tmp")[row * 3 + col],
                                   fx + p(38), fy + p(84), 12, self.s.subtle)

    def launcher(self) -> None:
        p = self.px
        box = (p(1300), p(392), p(1830), p(752))
        self.glass.panel(box, GlassStyle(radius=14, tint_alpha=0.48))
        self.draw = ImageDraw.Draw(self.image)
        x0, y0, x1, _ = box
        field = (x0 + p(20), y0 + p(20), x1 - p(20), y0 + p(64))
        self.draw.rounded_rectangle(field, radius=p(10), fill=self.tint(self.s.text, 0.06),
                                    outline=self.tint(self.a.primary, 0.55), width=max(1, int(p(1.2))))
        self.text("\U000f0349", field[0] + p(16), (field[1] + field[3]) / 2, 15, self.a.primary, anchor="lm")
        self.text("term", field[0] + p(44), (field[1] + field[3]) / 2, 15, self.s.text, anchor="lm")
        rows = (("\U000f018d", "Terminal", "Alacritty"), ("\U000f024b", "Files", "Nautilus"),
                ("\U000f0239", "Browser", "Chromium"), ("\U000f0493", "Settings", "Omarchy"),
                ("\U000f0a1e", "Editor", "Neovim"))
        for index, (glyph, name, detail) in enumerate(rows):
            ry = y0 + p(98) + index * p(58)
            if index == 0:
                self.draw.rounded_rectangle((x0 + p(12), ry - p(24), x1 - p(12), ry + p(24)), radius=p(10),
                                            fill=self.tint(self.a.primary, 0.16),
                                            outline=self.tint(self.a.primary, 0.40), width=max(1, int(p(1))))
            colour = self.a.soft if index == 0 else self.s.subtle
            self.text(glyph, x0 + p(32), ry, 18, colour, anchor="lm")
            self.text(name, x0 + p(70), ry - p(8), 14, self.a.soft if index == 0 else self.s.text, anchor="lm", bold=index == 0)
            self.text(detail, x0 + p(70), ry + p(11), 11, self.s.muted, anchor="lm")

    def notification(self) -> None:
        p = self.px
        box = (self.width - p(412), p(62), self.width - p(22), p(150))
        self.glass.panel(box, GlassStyle(radius=14, tint_alpha=0.60))
        self.draw = ImageDraw.Draw(self.image)
        x0, y0, x1, y1 = box
        self.draw.rounded_rectangle((x0 + p(18), y0 + p(20), x0 + p(54), y0 + p(56)), radius=p(10),
                                    fill=self.tint(self.a.primary, 0.22))
        self.text("\U000f0c79", x0 + p(36), y0 + p(38), 17, self.a.soft, anchor="mm")
        self.text(f"Skaynex {self.a.title}", x0 + p(70), y0 + p(30), 14, self.s.text, anchor="lm", bold=True)
        self.text(self.a.tagline, x0 + p(70), y0 + p(52), 12, self.s.subtle, anchor="lm")
        progress = x0 + (x1 - x0) * 0.64
        self.draw.rounded_rectangle((x0 + p(18), y1 - p(14), x1 - p(18), y1 - p(11)), radius=p(2),
                                    fill=self.tint(self.s.text, 0.08))
        self.draw.rounded_rectangle((x0 + p(18), y1 - p(14), progress, y1 - p(11)), radius=p(2),
                                    fill=self.colour(self.a.primary))

    # Pieces --------------------------------------------------------------- #

    def prompt(self, x: float, y: float, right: float, path: str, branch: str) -> None:
        """The framed powerlevel10k line: pills on the left, time on the right."""
        p = self.px
        self.frame_corner(x, y, top=True)
        cx = x + p(30)
        cx = self.pill(cx, y, "\U000f08c7", self.a.primary, "#ffffff", first=True)
        cx = self.pill(cx, y, f"  {path}", self.s.overlay, self.s.text)
        cx = self.pill(cx, y, f" {branch} ✓", self.s.raised, self.palette.ansi.green, last=True)
        time_text = "21:04"
        tx = right - self.text_width(time_text, 13) - p(46)
        self.draw.line((cx + p(10), y, tx - p(16), y), fill=self.colour(self.s.line), width=max(1, int(p(1))))
        self.pill(tx - p(6), y, f"{time_text}", self.s.overlay, self.s.subtle, first=True, last=True)
        self.frame_corner(right - p(4), y, top=True, mirror=True)

    def frame_corner(self, x: float, y: float, *, top: bool, mirror: bool = False) -> None:
        """A rounded corner of the prompt frame: down from the first line, up into the second."""
        p = self.px
        colour = self.colour(self.s.line)
        width = max(1, int(p(1.4)))
        r = p(7)
        reach = p(18)
        if top:
            box = (x, y, x + 2 * r, y + 2 * r) if not mirror else (x - 2 * r, y, x, y + 2 * r)
            self.draw.arc(box, start=180 if not mirror else 270, end=270 if not mirror else 360, fill=colour, width=width)
            vx = x if not mirror else x
            self.draw.line((vx, y + r, vx, y + p(12)), fill=colour, width=width)
            hx = (x + r, x + reach) if not mirror else (x - reach, x - r)
            self.draw.line((hx[0], y, hx[1], y), fill=colour, width=width)
        else:
            self.draw.arc((x, y - 2 * r, x + 2 * r, y), start=90, end=180, fill=colour, width=width)
            self.draw.line((x, y - p(12), x, y - r), fill=colour, width=width)
            self.draw.line((x + r, y, x + reach, y), fill=colour, width=width)

    def chevron(self, x: float, y: float) -> None:
        p = self.px
        width = max(2, int(p(2.2)))
        self.draw.line((x, y - p(6), x + p(6), y, x, y + p(6)), fill=self.colour(self.a.primary), width=width,
                       joint="curve")

    def pill(self, x: float, y: float, label: str, background: str, foreground: str, *,
             first: bool = False, last: bool = False) -> float:
        p = self.px
        width = self.text_width(label, 13) + p(18)
        height = p(22)
        radius = height / 2
        box = (x, y - height / 2, x + width, y + height / 2)
        self.draw.rounded_rectangle(box, radius=radius if (first or last) else p(2), fill=self.colour(background))
        if not first:
            self.draw.rectangle((x, box[1], x + radius, box[3]), fill=self.colour(background))
        if not last:
            self.draw.rectangle((box[2] - radius, box[1], box[2], box[3]), fill=self.colour(background))
        self.text(label, x + p(9), y, 13, foreground, anchor="lm", bold=first)
        return box[2]

    def mark(self, cx: float, cy: float, r: float, ring: bool = False) -> None:
        """The Skaynex mark: a dark planet with its upper rim lit, and a star above the horizon."""
        width = max(1, int(r * (0.13 if ring else 0.26)))
        body = self.tint(self.s.overlay, 1.0) if ring else self.colour(self.s.raised)
        self.draw.ellipse((cx - r, cy - r * 0.55, cx + r, cy + r * 1.45), fill=body)
        self.draw.arc((cx - r, cy - r * 0.55, cx + r, cy + r * 1.45), start=200, end=340,
                      fill=self.colour(self.a.primary), width=width)
        self.draw.arc((cx - r, cy - r * 0.55, cx + r, cy + r * 1.45), start=245, end=295,
                      fill=self.colour(self.a.soft), width=width)
        self.star(cx + r * 0.62, cy - r * 0.95, r * (0.32 if ring else 0.42))

    def star(self, cx: float, cy: float, r: float) -> None:
        """A four-point sparkle."""
        w = r * 0.22
        points = [(cx, cy - r), (cx + w, cy - w), (cx + r, cy), (cx + w, cy + w),
                  (cx, cy + r), (cx - w, cy + w), (cx - r, cy), (cx - w, cy - w)]
        self.draw.polygon(points, fill=self.colour(self.a.soft))

    def folder(self, x: float, y: float, highlight: bool) -> None:
        p = self.px
        body = self.colour(self.a.primary) if highlight else self.colour(self.s.overlay)
        tab = self.colour(self.a.soft) if highlight else self.colour(self.s.line)
        self.draw.rounded_rectangle((x + p(4), y, x + p(34), y + p(14)), radius=p(4), fill=tab)
        self.draw.rounded_rectangle((x, y + p(8), x + p(76), y + p(62)), radius=p(8), fill=body)

    def tint(self, value: str, alpha: float):
        """A colour pre-mixed over the glass, for fills drawn without alpha."""
        base = (250, 251, 253) if self.light else (16, 18, 26)
        rgb = hex_to_rgb(value)
        return tuple(int(b + (c - b) * alpha) for b, c in zip(base, rgb))

    def text(self, value: str, x: float, y: float, size: float, colour, *, anchor: str = "la",
             bold: bool = False) -> None:
        fill = self.colour(colour) if isinstance(colour, str) else colour
        self.draw.text((x, y), value, font=self.fonts.get(size, bold), fill=fill, anchor=anchor)

    def text_centered(self, value: str, x: float, y: float, size: float, colour, bold: bool = False) -> None:
        self.text(value, x, y, size, colour, anchor="mm", bold=bold)

    def text_width(self, value: str, size: float, bold: bool = False) -> float:
        return self.draw.textlength(value, font=self.fonts.get(size, bold))
