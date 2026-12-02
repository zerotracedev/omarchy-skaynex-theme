"""Light-based drawing primitives on top of Pillow.

Shapes are drawn as single-channel intensity masks (supersampled for clean
edges), then turned into coloured light and *screened* onto the image, the way
light adds up on a dark surface. Glows are the same mask blurred at several
radii.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Iterable

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from .palette import RGB

Glow = tuple[float, float]  # (blur radius in px at 4K, gain)


class Mask:
    """A supersampled intensity layer that resolves to the target size."""

    SUPERSAMPLE = 2

    def __init__(self, width: int, height: int):
        self.width, self.height = width, height
        self.image = Image.new("L", (width * self.SUPERSAMPLE, height * self.SUPERSAMPLE), 0)
        self.draw = ImageDraw.Draw(self.image)

    def px(self, value: float) -> float:
        """Convert target pixels to supersampled pixels."""
        return value * self.SUPERSAMPLE

    def ellipse(self, cx: float, cy: float, rx: float, ry: float | None = None, *,
                fill: int | None = None, outline: int | None = None, width: float = 1) -> "Mask":
        ry = rx if ry is None else ry
        box = (self.px(cx - rx), self.px(cy - ry), self.px(cx + rx), self.px(cy + ry))
        self.draw.ellipse(box, fill=fill, outline=outline, width=max(1, round(self.px(width))))
        return self

    def arc(self, cx: float, cy: float, r: float, start: float, end: float, *, fill: int = 255,
            width: float = 1) -> "Mask":
        box = (self.px(cx - r), self.px(cy - r), self.px(cx + r), self.px(cy + r))
        self.draw.arc(box, start=start, end=end, fill=fill, width=max(1, round(self.px(width))))
        return self

    def polyline(self, points: Iterable[tuple[float, float]], *, fill: int = 255, width: float = 1) -> "Mask":
        scaled = [(self.px(x), self.px(y)) for x, y in points]
        self.draw.line(scaled, fill=fill, width=max(1, round(self.px(width))), joint="curve")
        return self

    def rounded_rect(self, box: tuple[float, float, float, float], radius: float, *, fill: int = 255) -> "Mask":
        x0, y0, x1, y1 = box
        self.draw.rounded_rectangle((self.px(x0), self.px(y0), self.px(x1), self.px(y1)),
                                    radius=self.px(radius), fill=fill)
        return self

    def resolve(self) -> Image.Image:
        return self.image.resize((self.width, self.height), Image.LANCZOS)


def scale_mask(mask: Image.Image, factor: float) -> Image.Image:
    return mask.point(lambda v: min(255, int(v * factor)))


def solid(size: tuple[int, int], color: RGB) -> Image.Image:
    return Image.new("RGB", size, color)


def horizontal_ramp(size: tuple[int, int], left: RGB, right: RGB, *, centre: RGB | None = None) -> Image.Image:
    """A left-to-right colour ramp, optionally through a centre colour."""
    width, height = size
    if centre is None:
        ramp = Image.linear_gradient("L").rotate(90, expand=True)
        ramp = ramp.resize(size)
        return Image.composite(solid(size, right), solid(size, left), ramp)
    half = (width // 2, height)
    first = horizontal_ramp(half, left, centre)
    second = horizontal_ramp((width - half[0], height), centre, right)
    image = Image.new("RGB", size)
    image.paste(first, (0, 0))
    image.paste(second, (half[0], 0))
    return image


def light(mask: Image.Image, color: RGB | Image.Image, gain: float = 1.0) -> Image.Image:
    """Colour an intensity mask: a solid colour or a colour field."""
    field = color if isinstance(color, Image.Image) else solid(mask.size, color)
    weight = scale_mask(mask, gain)
    return ImageChops.multiply(field, Image.merge("RGB", (weight, weight, weight)))


def screen_light(image: Image.Image, mask: Image.Image, color: RGB | Image.Image,
                 glows: Iterable[Glow] = (), *, core_gain: float = 1.0, scale: float = 1.0) -> Image.Image:
    """Screen a crisp core and blurred halos of the same mask onto the image."""
    if core_gain > 0:
        image = ImageChops.screen(image, light(mask, color, core_gain))
    for radius, gain in glows:
        halo = mask.filter(ImageFilter.GaussianBlur(max(0.5, radius * scale)))
        image = ImageChops.screen(image, light(halo, color, gain))
    return image


def soft_blob(size: tuple[int, int], centre: tuple[float, float], radii: tuple[float, float],
              falloff: float = 2.2) -> Image.Image:
    """A soft elliptical light: full at the centre, gone at the rim."""
    width, height = size
    rx, ry = int(radii[0]), int(radii[1])
    blob = Image.radial_gradient("L").resize((max(2, rx * 2), max(2, ry * 2)), Image.BILINEAR)
    # Pillow's radial gradient reaches 255 in the corners, not at the inscribed
    # circle (181 there), so normalise to the circle or the blob ends in a box.
    blob = blob.point(lambda v: int(255 * max(0.0, 1 - v / RADIAL_EDGE) ** falloff))
    mask = Image.new("L", size, 0)
    mask.paste(blob, (int(centre[0] - rx), int(centre[1] - ry)))
    return mask.filter(ImageFilter.GaussianBlur(max(width, height) / 90))


RADIAL_EDGE = 181  # Image.radial_gradient("L") value at the middle of each edge


def column_texture(size: tuple[int, int], seed: int, *, columns: int = 420, floor: float = 0.35) -> Image.Image:
    """Vertical streaks: random brightness per column, smoothed sideways."""
    rng = random.Random(seed)
    row = Image.new("L", (columns, 1))
    row.putdata([int(255 * (floor + (1 - floor) * rng.random() ** 1.6)) for _ in range(columns)])
    streaks = row.resize((size[0], 1), Image.BICUBIC).resize(size, Image.NEAREST)
    return streaks.filter(ImageFilter.GaussianBlur(size[0] / 1600))


def vertical_falloff(size: tuple[int, int], top: float, bottom: float) -> Image.Image:
    """An L mask going from `top` to `bottom` intensity (0..1) down the image."""
    ramp = Image.linear_gradient("L").resize(size)
    return ramp.point(lambda v: int(255 * (top + (bottom - top) * v / 255)))


def grain(image: Image.Image, strength: int = 6, seed: int = 7) -> Image.Image:
    """Fine film grain; it also hides banding in long dark gradients."""
    random.seed(seed)
    noise = Image.effect_noise(image.size, 64).point(lambda v: max(0, v - 128) * strength // 128)
    return ImageChops.add(image, Image.merge("RGB", (noise, noise, noise)))


@dataclass
class Starfield:
    count: int
    seed: int
    brightness: tuple[int, int] = (40, 220)

    def mask(self, width: int, height: int, *, keep_above: float = 1.0) -> Image.Image:
        rng = random.Random(self.seed)
        layer = Mask(width, height)
        for _ in range(self.count):
            x = rng.uniform(0, width)
            y = rng.uniform(0, height * keep_above)
            radius = rng.choice((0.6, 0.8, 1.0, 1.3, 1.8)) * width / 3840
            level = int(rng.uniform(*self.brightness) * (1 - y / (height * keep_above)) ** 0.6)
            layer.ellipse(x, y, max(0.5, radius), fill=level)
        return layer.resolve()


def wave(t: float, phase: float, components: Iterable[tuple[float, float]]) -> float:
    """Sum of sines: components are (frequency, amplitude)."""
    return sum(math.sin(t * freq + phase * (i + 1)) * amp for i, (freq, amp) in enumerate(components))
