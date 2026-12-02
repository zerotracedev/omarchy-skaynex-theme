"""Frost wallpapers: Skaynex's scenes by day.

By night light is *added* to darkness (screen blending). By day colour is laid
onto white like a thin wash of pigment, shadows are pale and cool, and the
brightest edges are white highlights. Grain darkens slightly instead of
lightening, or it would vanish into the white.
"""

from __future__ import annotations

import math
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from .canvas import Mask, column_texture, horizontal_ramp, soft_blob, vertical_falloff, wave
from .palette import Palette, hex_to_rgb
from .wallpapers import Aurora, Wallpaper

RGB = tuple[int, int, int]


def wash(image: Image.Image, mask: Image.Image, colour: RGB | Image.Image, gain: float = 1.0) -> Image.Image:
    """Lay colour over the image where the mask is, like a translucent pigment."""
    layer = colour if isinstance(colour, Image.Image) else Image.new("RGB", image.size, colour)
    alpha = mask.point(lambda v: min(255, int(v * gain)))
    return Image.composite(layer, image, alpha)


def glow_wash(image: Image.Image, mask: Image.Image, colour: RGB | Image.Image,
              glows: tuple[tuple[float, float], ...], scale: float, core: float = 1.0) -> Image.Image:
    for radius, gain in glows:
        image = wash(image, mask.filter(ImageFilter.GaussianBlur(max(0.5, radius * scale))), colour, gain)
    return wash(image, mask, colour, core) if core else image


def frost_grain(image: Image.Image, strength: int = 5) -> Image.Image:
    noise = Image.effect_noise(image.size, 64).point(lambda v: max(0, v - 128) * strength // 128)
    return ImageChops.subtract(image, Image.merge("RGB", (noise, noise, noise)))


class FrostWallpaper(Wallpaper):
    """A day scene: a cool white sky with a faint tint of the light low down."""

    def render(self, palette: Palette, width: int, height: int, *,
               moment: float | None = None, with_grain: bool = True, seed: int = 0) -> Image.Image:
        image = super().render(palette, width, height, moment=moment, with_grain=False, seed=seed)
        return frost_grain(image) if with_grain else image

    def field(self) -> Image.Image:
        top = Image.new("RGB", self.size, (250, 251, 253))
        bottom = Image.new("RGB", self.size, hex_to_rgb(self.palette.surfaces.overlay))
        sky = Image.composite(bottom, top, vertical_falloff(self.size, 0.0, 1.0))
        tint = soft_blob(self.size, (self.width * 0.5, self.height * 1.05), (self.width * 0.9, self.height * 0.6), 1.6)
        return wash(sky, tint, self.rgb("deep"), 0.55)

    def ink(self, name: str) -> RGB:
        return hex_to_rgb(getattr(self.palette.surfaces, name))


class Daybreak(FrostWallpaper):
    """A pale planet under a white sky, its rim catching the morning in the light's colour."""

    slug = "daybreak"
    title = "Daybreak"

    def compose(self, image: Image.Image) -> Image.Image:
        w, h, s = self.width, self.height, self.scale
        radius = w * self.vary("radius", 0.78, 0.62, 1.0)
        cx = w * self.vary("centre", 0.5, 0.34, 0.66)
        cy = h * self.vary("horizon", 0.64, 0.56, 0.72) + radius

        haze = soft_blob(self.size, (cx, cy - radius), (w * 0.62, h * 0.3), falloff=1.8)
        image = wash(image, haze, self.accent_ramp(), 0.46)

        body = Mask(w, h).ellipse(cx, cy, radius, fill=255).resolve().filter(ImageFilter.GaussianBlur(1.2 * s))
        planet = Image.composite(Image.new("RGB", self.size, (226, 231, 240)), Image.new("RGB", self.size, (246, 248, 252)),
                                 vertical_falloff(self.size, 0.0, 1.0))
        image = Image.composite(planet, image, body)

        rim = Mask(w, h).ellipse(cx, cy, radius, outline=255, width=3.6 * s).resolve()
        fade = horizontal_ramp(self.size, (0, 0, 0), (0, 0, 0), centre=(255, 255, 255)).convert("L")
        rim = ImageChops.multiply(rim, fade.point(lambda v: int(255 * (v / 255) ** 1.3)))
        image = glow_wash(image, rim, self.accent_ramp(), ((6, 0.7), (30, 0.45), (120, 0.25)), s)
        sheen = ImageChops.multiply(rim, fade.point(lambda v: int(255 * (v / 255) ** 5)))
        return wash(image, sheen.filter(ImageFilter.GaussianBlur(1.5 * s)), (255, 255, 255), 0.9)


class Glacier(FrostWallpaper):
    """Pastel curtains of light over a snow ridge."""

    slug = "glacier"
    title = "Glacier"

    def compose(self, image: Image.Image) -> Image.Image:
        w, h, s = self.width, self.height, self.scale
        curtains = Image.new("L", self.size, 0)
        aurora = Aurora()
        aurora.palette, aurora.width, aurora.height, aurora.scale = self.palette, w, h, s
        aurora.moment, aurora.seed = self.moment, self.seed
        for index, (base, height, amplitude, phase, strength) in enumerate(Aurora.CURTAINS):
            phase += self.vary(f"phase{index}", 0.0, 0.0, math.tau)
            curtains = ImageChops.lighter(curtains, aurora.curtain(base - 0.06, height * h, amplitude, phase, strength))
        curtains = ImageChops.multiply(curtains, column_texture(self.size, seed=self.scene_seed(31)))
        curtains = curtains.filter(ImageFilter.GaussianBlur(3 * s))
        colours = horizontal_ramp(self.size, self.rgb("companion"), self.rgb("primary"), centre=self.rgb("soft"))
        image = glow_wash(image, curtains, colours, ((40, 0.3),), s, core=0.55)
        return self.ridge(image)

    def ridge(self, image: Image.Image) -> Image.Image:
        w, h, s = self.width, self.height, self.scale
        rng = random.Random(self.scene_seed(5))
        phases = [rng.uniform(0, math.tau) for _ in range(3)]
        ridge = Image.new("L", self.size, 0)
        points = [(0, h)]
        for step in range(241):
            t = step / 240
            y = h * 0.66 - (math.sin(t * 3.0 + phases[0]) * 80 + math.sin(t * 7.3 + phases[1]) * 34
                            + math.sin(t * 17.0 + phases[2]) * 11) * s
            points.append((t * w, y))
        points.append((w, h))
        ImageDraw.Draw(ridge).polygon(points, fill=255)
        ridge = ridge.filter(ImageFilter.GaussianBlur(1.2 * s))
        snow = Image.composite(Image.new("RGB", self.size, (214, 221, 233)), Image.new("RGB", self.size, (252, 253, 255)),
                               vertical_falloff(self.size, 0.0, 1.0))
        image = Image.composite(snow, image, ridge)
        edge = ImageChops.subtract(ridge, ridge.filter(ImageFilter.GaussianBlur(3 * s)).point(lambda v: v))
        return wash(image, edge.filter(ImageFilter.GaussianBlur(0.8 * s)), self.ink("line"), 0.6)


class Silk(FrostWallpaper):
    """Pastel lights drifting under fine orbit lines."""

    slug = "silk"
    title = "Silk"

    def compose(self, image: Image.Image) -> Image.Image:
        w, h, s = self.width, self.height, self.scale
        for (fx, fy), (rx, ry), colour, gain in (
            ((self.vary("p.x", 0.26, 0.12, 0.45), self.vary("p.y", 0.32, 0.18, 0.5)), (0.36, 0.44), "primary", 0.46),
            ((self.vary("c.x", 0.8, 0.6, 0.9), self.vary("c.y", 0.76, 0.55, 0.85)), (0.32, 0.4), "companion", 0.38),
            ((self.vary("s.x", 0.62, 0.4, 0.8), self.vary("s.y", 0.2, 0.1, 0.35)), (0.18, 0.22), "soft", 0.18),
        ):
            image = wash(image, soft_blob(self.size, (w * fx, h * fy), (w * rx, h * ry), 2.0), self.rgb(colour), gain)
        orbits = Mask(w, h)
        cx, cy = w * 0.58, h * 0.56
        for index in range(7):
            r = (380 + index * 190 + index ** 2 * 14) * s
            orbits.ellipse(cx, cy, r * 1.32, r, outline=int(255 * (1 - index / 9)), width=1.4 * s)
        image = wash(image, orbits.resolve(), self.ink("muted"), 0.35)
        trace = Mask(w, h)
        r = (380 + 3 * 190 + 9 * 14) * s
        end = self.vary("trace.end", 262, 230, 330)
        trace.arc(cx, cy, r, end - 66, end, width=2.6 * s)
        trace_mask = trace.resolve().transform(self.size, Image.AFFINE, (1 / 1.32, 0, cx - cx / 1.32, 0, 1, 0))
        image = glow_wash(image, trace_mask, self.rgb("primary"), ((8, 0.3),), s, core=0.95)
        angle = math.radians(end)
        bx, by = cx + r * 1.32 * math.cos(angle), cy + r * math.sin(angle)
        body = Mask(w, h).ellipse(bx, by, 10 * s, fill=255).resolve()
        return glow_wash(image, body, self.rgb("primary"), ((14, 0.5), (60, 0.25)), s, core=1.0)


class Prism(FrostWallpaper):
    """A pane of frosted glass splitting a line of light into the light's three tones, on white."""

    slug = "prism"
    title = "Prism"
    BANDS = ((-9.0, "companion", 0.55), (-3.5, "primary", 0.7), (2.0, "soft", 0.5))

    def compose(self, image: Image.Image) -> Image.Image:
        w, h, s = self.width, self.height, self.scale
        cx, cy = w * self.vary("pane.x", 0.44, 0.34, 0.5), h * self.vary("pane.y", 0.52, 0.44, 0.58)
        beam_y = cy + h * 0.02
        beam = Mask(w, h).polyline([(0, beam_y), (cx, beam_y)], fill=255, width=2.2 * s).resolve()
        beam = ImageChops.multiply(beam, horizontal_ramp(self.size, (40, 40, 40), (255, 255, 255)).convert("L"))
        image = wash(image, beam, self.ink("subtle"), 0.8)

        x0, length = cx + w * 0.035, w - (cx + w * 0.035)
        reach = Image.linear_gradient("L").rotate(90, expand=True).resize(self.size)
        reach = reach.point(lambda v: int(255 * (1 - max(0.0, (v / 255 * w - x0) / length)) ** 0.9))
        for angle, colour, strength in self.BANDS:
            y_end = beam_y + math.tan(math.radians(angle)) * length
            wedge = Image.new("L", self.size, 0)
            spread = 170 * s
            ImageDraw.Draw(wedge).polygon([(x0, beam_y - 1.2 * s), (w, y_end - spread / 2), (w, y_end + spread / 2),
                                           (x0, beam_y + 1.2 * s)], fill=int(255 * strength))
            wedge = ImageChops.multiply(wedge.filter(ImageFilter.GaussianBlur(12 * s)), reach)
            image = glow_wash(image, wedge, self.rgb(colour), ((60, 0.3),), s, core=0.75)

        tilt = math.radians(self.vary("tilt", -13, -20, -6))
        half_w, half_h = w * 0.05, h * 0.34
        corners = [(cx + x * math.cos(tilt) - y * math.sin(tilt), cy + x * math.sin(tilt) + y * math.cos(tilt))
                   for x, y in ((-half_w, -half_h), (half_w, -half_h), (half_w, half_h), (-half_w, half_h))]
        pane = Image.new("L", self.size, 0)
        ImageDraw.Draw(pane).polygon(corners, fill=255)
        pane = pane.filter(ImageFilter.GaussianBlur(1.0 * s))
        shadow = pane.filter(ImageFilter.GaussianBlur(40 * s))
        image = wash(image, ImageChops.offset(shadow, int(18 * s), int(24 * s)), self.ink("line"), 0.45)
        frosted = image.filter(ImageFilter.GaussianBlur(26 * s))
        frosted = Image.blend(frosted, Image.new("RGB", self.size, (255, 255, 255)), 0.55)
        image = Image.composite(frosted, image, pane)
        rim = Mask(w, h).polyline(corners + [corners[0]], fill=255, width=1.4 * s).resolve()
        return wash(image, rim, self.ink("line"), 0.9)


FROST_SCENES: tuple[Wallpaper, ...] = (Daybreak(), Glacier(), Silk(), Prism())
