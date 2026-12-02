"""Skaynex wallpapers.

Glass only looks like glass when there is light behind it, so every scene is
built around a coloured light source in the variant's accent, kept low and
soft enough that windows over it read as frosted panes rather than as noise.
"""

from __future__ import annotations

import math
import random
from abc import ABC, abstractmethod

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from .canvas import Mask, Starfield, column_texture, grain, horizontal_ramp, light, screen_light, soft_blob, vertical_falloff, wave
from .palette import Palette, hex_to_rgb


class Wallpaper(ABC):
    """A scene rendered for one palette at any resolution.

    `moment` places the scene in time for motion (see motion.py): an intro runs
    it from 0 to 1 and ends on the still; a loop runs it from 0 to 1 and comes
    back round to where it started. Without a moment the scene is the still,
    which is also every loop's first frame.
    """

    slug: str
    title: str

    def render(self, palette: Palette, width: int, height: int, *,
               moment: float | None = None, with_grain: bool = True, seed: int = 0) -> Image.Image:
        self.palette = palette
        self.width, self.height = width, height
        self.scale = width / 3840
        self.moment = moment
        self.seed = seed
        image = self.field()
        image = self.compose(image)
        return grain(image, strength=6) if with_grain else image

    @abstractmethod
    def compose(self, image: Image.Image) -> Image.Image:
        """Draw the scene over the base field."""

    # Variation ----------------------------------------------------------- #

    def vary(self, name: str, default: float, low: float, high: float) -> float:
        """Seed 0 is the canonical still; any other seed picks a value in
        [low, high], the same one every time for the same seed and name, so a
        variation can be rendered again (and animated) exactly."""
        if not self.seed:
            return default
        return random.Random(f"{self.seed}:{self.slug}:{name}").uniform(low, high)

    def scene_seed(self, base: int) -> int:
        return base + self.seed * 7919

    # Shared pieces ------------------------------------------------------- #

    @property
    def size(self) -> tuple[int, int]:
        return self.width, self.height

    def rgb(self, name: str):
        return self.palette.accent.rgb(name)

    def field(self) -> Image.Image:
        """Deep night: void at the top easing into the base colour below."""
        top = Image.new("RGB", self.size, hex_to_rgb(self.palette.surfaces.void))
        bottom = Image.new("RGB", self.size, (3, 3, 5))
        return Image.composite(bottom, top, vertical_falloff(self.size, 0.0, 1.0))

    def stars(self, image: Image.Image, count: int, seed: int, keep_above: float = 0.75) -> Image.Image:
        mask = Starfield(int(count * self.scale ** 2) + count // 4, seed).mask(self.width, self.height,
                                                                              keep_above=keep_above)
        return screen_light(image, mask, (225, 230, 245), [(2.5, 0.35)], core_gain=0.8, scale=self.scale)

    def accent_ramp(self) -> Image.Image:
        """Companion on the edges, primary in the middle."""
        return horizontal_ramp(self.size, self.rgb("companion"), self.rgb("companion"), centre=self.rgb("primary"))


class Horizon(Wallpaper):
    """A planet's night side, its rim lit by the accent like a sunrise from orbit."""

    slug = "horizon"
    title = "Horizon"

    # The intro is a sunrise from orbit: the planet settles into place while
    # its rim lights up and the atmosphere fills with colour.
    RISE = 0.07  # how far below its final place the planet starts, as a share of the height

    def dawn(self) -> float:
        """0 = before dawn, 1 = the still. Eased so the light blooms, then settles."""
        if self.moment is None:
            return 1.0
        t = min(1.0, max(0.0, self.moment))
        return 1 - (1 - t) ** 3

    def compose(self, image: Image.Image) -> Image.Image:
        w, h, s = self.width, self.height, self.scale
        light_level = self.dawn()
        image = self.stars(image, 1400, seed=self.scene_seed(11), keep_above=0.66)

        radius = w * self.vary("radius", 0.78, 0.62, 1.0)
        horizon = self.vary("horizon", 0.64, 0.56, 0.72)
        cx, cy = w * self.vary("centre", 0.5, 0.34, 0.66), h * (horizon + self.RISE * (1 - light_level)) + radius
        horizon_y = cy - radius

        # Atmosphere: a wide glow sitting on the horizon.
        haze = soft_blob(self.size, (cx, horizon_y), (w * 0.62, h * 0.30), falloff=1.8)
        image = ImageChops.screen(image, light(haze, self.accent_ramp(), 0.42 * light_level ** 1.3))

        # The planet's body hides the stars and the haze behind it.
        body = Mask(w, h).ellipse(cx, cy, radius, fill=255).resolve().filter(ImageFilter.GaussianBlur(1.2 * s))
        image = Image.composite(Image.new("RGB", self.size, (2, 2, 4)), image, body)

        # The lit rim, brightest where it faces us, fading round the limb.
        rim = Mask(w, h).ellipse(cx, cy, radius, outline=255, width=3.2 * s).resolve()
        fade = horizontal_ramp(self.size, (0, 0, 0), (0, 0, 0), centre=(255, 255, 255)).convert("L")
        fade = fade.point(lambda v: int(255 * (v / 255) ** 1.4))
        rim = ImageChops.multiply(rim, fade)
        # The rim lights first, its halo follows: the thin line reads before the bloom.
        rim_level = min(1.0, light_level * 1.25)
        halo = light_level ** 1.6
        image = screen_light(image, rim, self.accent_ramp(),
                             [(3, 1.5 * rim_level), (14, 1.2 * halo), (60, 0.85 * halo), (220, 0.5 * halo)],
                             core_gain=1.2 * rim_level, scale=s)
        white_core = ImageChops.multiply(rim, fade.point(lambda v: int(255 * (v / 255) ** 6)))
        image = screen_light(image, white_core, (255, 255, 255), [(2, 0.6 * halo)], core_gain=0.7 * halo, scale=s)

        # Light scattered into the top of the atmosphere, inside the limb.
        inner = rim.filter(ImageFilter.GaussianBlur(90 * s))
        inner = ImageChops.multiply(inner, body)
        return ImageChops.screen(image, light(inner, self.rgb("primary"), 0.55 * halo))


class Aurora(Wallpaper):
    """Curtains of light rising behind a dark ridge."""

    slug = "aurora"
    title = "Aurora"

    # (base height as a fraction of the screen, curtain height, wave amplitude, phase, strength)
    CURTAINS = (
        (0.76, 0.46, 70, 0.0, 1.00),
        (0.72, 0.36, 90, 1.9, 0.70),
        (0.80, 0.30, 50, 3.4, 0.55),
    )

    def compose(self, image: Image.Image) -> Image.Image:
        w, h, s = self.width, self.height, self.scale
        image = self.stars(image, 1800, seed=self.scene_seed(23), keep_above=0.8)

        # In a loop each curtain sways on its own period-one cycle and the rays
        # cross-fade to a second texture and back, so the last frame leads
        # straight into the first. At moment 0 (and for the still) both rest.
        t = self.moment or 0.0
        curtains = Image.new("L", self.size, 0)
        for index, (base, height, amplitude, phase, strength) in enumerate(self.CURTAINS):
            sway = 0.32 * math.sin(math.tau * t + index * 2.1) - 0.32 * math.sin(index * 2.1)
            phase += self.vary(f"phase{index}", 0.0, 0.0, math.tau)
            height *= self.vary(f"height{index}", 1.0, 0.75, 1.2)
            curtains = ImageChops.lighter(curtains, self.curtain(base, height * h, amplitude, phase + sway, strength))

        rays = column_texture(self.size, seed=self.scene_seed(31))
        if t:
            rays = Image.blend(rays, column_texture(self.size, seed=self.scene_seed(37)), math.sin(math.pi * t) ** 2)
        curtains = ImageChops.multiply(curtains, rays).filter(ImageFilter.GaussianBlur(2.5 * s))
        colours = horizontal_ramp(self.size, self.rgb("companion"), self.rgb("primary"), centre=self.rgb("soft"))
        image = screen_light(image, curtains, colours, [(24, 0.55), (120, 0.4)], core_gain=0.75, scale=s)
        return self.ridge(image)

    def curtain(self, base: float, height: float, amplitude: float, phase: float, strength: float) -> Image.Image:
        """Bright along a wavy lower edge, fading upwards; drawn top-down so brighter lines win.

        The curtain's reach varies along its length, so its top dissolves into
        uneven columns instead of ending on one ruled line.
        """
        w, h, s = self.width, self.height, self.scale
        samples = 240
        edge, reach = [], []
        for t in range(samples + 1):
            u = t / samples
            edge.append((u * w, h * base + wave(u * math.tau, phase, ((1.2, amplitude), (2.9, amplitude * 0.4))) * s))
            swell = (0.5 + 0.5 * math.sin(u * math.tau * 2.3 + phase * 1.7)) * (0.5 + 0.5 * math.sin(u * math.tau * 6.1 + phase))
            reach.append(0.38 + 0.62 * swell ** 0.7)
        mask = Mask(w, h)
        step = 3 * s
        lines = max(8, int(height / step))
        for i in range(lines, -1, -1):
            lift = height * i / lines
            level = int(255 * strength * (1 - i / lines) ** 1.9)
            mask.polyline([(x, y - lift * r) for (x, y), r in zip(edge, reach)], fill=level, width=step * 1.6)
        return mask.resolve()

    def ridge(self, image: Image.Image) -> Image.Image:
        w, h, s = self.width, self.height, self.scale
        rng = random.Random(self.scene_seed(5))
        phases = [rng.uniform(0, math.tau) for _ in range(3)]
        ridge = Image.new("L", self.size, 0)
        points = [(0, h)]
        for step in range(241):
            t = step / 240
            y = h * 0.70 - (math.sin(t * 3.0 + phases[0]) * 80 + math.sin(t * 7.3 + phases[1]) * 34
                            + math.sin(t * 17.0 + phases[2]) * 11) * s
            points.append((t * w, y))
        points.append((w, h))
        ImageDraw.Draw(ridge).polygon(points, fill=255)
        ridge = ridge.filter(ImageFilter.GaussianBlur(1.2 * s))
        rim = ImageChops.subtract(ridge.filter(ImageFilter.GaussianBlur(5 * s)), ridge)
        image = Image.composite(Image.new("RGB", self.size, (2, 2, 3)), image, ridge)
        return screen_light(image, rim, self.rgb("soft"), [(12, 0.35)], core_gain=0.45, scale=s)


class Drift(Wallpaper):
    """Abstract: large soft lights drifting behind fine orbital lines."""

    slug = "drift"
    title = "Drift"

    def compose(self, image: Image.Image) -> Image.Image:
        w, h, s = self.width, self.height, self.scale

        lights = (
            ((self.vary("p.x", 0.24, 0.12, 0.45), self.vary("p.y", 0.30, 0.18, 0.5)), (0.34, 0.42), "primary", 0.55),
            ((self.vary("c.x", 0.82, 0.6, 0.9), self.vary("c.y", 0.78, 0.55, 0.85)), (0.30, 0.38), "companion", 0.42),
            ((self.vary("s.x", 0.62, 0.4, 0.8), self.vary("s.y", 0.18, 0.1, 0.35)), (0.16, 0.20), "soft", 0.22),
        )
        # In a loop every light circles slowly on its own phase and the body swings
        # along its orbit; both are period-one, so the last frame meets the first.
        t = self.moment or 0.0
        for index, ((fx, fy), (rx, ry), colour, gain) in enumerate(lights):
            if t:
                phase = math.tau * t + index * 2.2
                fx += 0.025 * (math.cos(phase) - math.cos(index * 2.2))
                fy += 0.025 * (math.sin(phase) - math.sin(index * 2.2))
            blob = soft_blob(self.size, (w * fx, h * fy), (w * rx, h * ry), falloff=2.0)
            image = ImageChops.screen(image, light(blob, self.rgb(colour), gain))

        # Orbital hairlines in front of the light.
        orbits = Mask(w, h)
        cx, cy = w * self.vary("orbit.x", 0.58, 0.45, 0.7), h * self.vary("orbit.y", 0.56, 0.45, 0.65)
        for index in range(7):
            r = (380 + index * 190 + index ** 2 * 14) * s
            orbits.ellipse(cx, cy, r * 1.32, r, outline=int(255 * (1 - index / 9)), width=1.4 * s)
        orbit_mask = orbits.resolve()
        image = screen_light(image, orbit_mask, (225, 230, 245), [], core_gain=0.16, scale=s)

        # One orbit carries the accent, with a bright body on it.
        trace = Mask(w, h)
        r = (380 + 3 * 190 + 9 * 14) * s
        end = self.vary("trace.end", 262, 230, 330) + 9 * math.sin(math.tau * (self.moment or 0.0))
        trace.arc(cx, cy, r, end - 66, end, width=2.6 * s)
        trace_mask = trace.resolve().resize(self.size)
        trace_mask = trace_mask.transform(self.size, Image.AFFINE, (1 / 1.32, 0, cx - cx / 1.32, 0, 1, 0))
        image = screen_light(image, trace_mask, self.rgb("primary"),
                             [(4, 1.3), (20, 0.9), (80, 0.5)], core_gain=1.1, scale=s)

        angle = math.radians(end)
        bx, by = cx + r * 1.32 * math.cos(angle), cy + r * math.sin(angle)
        body = Mask(w, h).ellipse(bx, by, 9 * s, fill=255).resolve()
        return screen_light(image, body, self.rgb("soft"), [(8, 2.0), (36, 1.1), (140, 0.6)],
                            core_gain=1.0, scale=s)


class Refraction(Wallpaper):
    """A tilted pane of glass bending one beam of white light into the accent's three lights."""

    slug = "refraction"
    title = "Refraction"

    PANE_TILT = math.radians(-13)
    # (outgoing angle in degrees, accent colour, beam strength)
    BANDS = ((-9.0, "companion", 0.8), (-3.5, "primary", 1.0), (2.0, "soft", 0.7))

    def compose(self, image: Image.Image) -> Image.Image:
        w, h, s = self.width, self.height, self.scale
        image = self.stars(image, 700, seed=self.scene_seed(41), keep_above=1.0)
        cx, cy = w * self.vary("pane.x", 0.44, 0.34, 0.5), h * self.vary("pane.y", 0.52, 0.44, 0.58)
        beam_y = cy + h * 0.02

        image = self.incoming_beam(image, cx, beam_y)
        image = self.bands(image, cx + w * 0.035, beam_y)
        image = self.pane(image, cx, cy)

        # Where the light leaves the glass it pools into a soft caustic.
        pool = soft_blob(self.size, (cx + w * 0.04, beam_y), (w * 0.10, h * 0.16), falloff=2.4)
        return ImageChops.screen(image, light(pool, self.rgb("primary"), 0.35))

    def pane_corners(self, cx: float, cy: float) -> list[tuple[float, float]]:
        half_w, half_h = self.width * 0.05, self.height * 0.34
        tilt = math.radians(self.vary("tilt", math.degrees(self.PANE_TILT), -20, -6))
        cos, sin = math.cos(tilt), math.sin(tilt)
        corners = ((-half_w, -half_h), (half_w, -half_h), (half_w, half_h), (-half_w, half_h))
        return [(cx + x * cos - y * sin, cy + x * sin + y * cos) for x, y in corners]

    def pane(self, image: Image.Image, cx: float, cy: float) -> Image.Image:
        """Faintly lighter glass body, a hairline rim, and light caught along one edge."""
        w, h, s = self.width, self.height, self.scale
        corners = self.pane_corners(cx, cy)

        body = Image.new("L", self.size, 0)
        ImageDraw.Draw(body).polygon(corners, fill=255)
        body = body.filter(ImageFilter.GaussianBlur(1.0 * s))
        # The glass frosts what is behind it: blur and lift the image inside the pane.
        frosted = image.filter(ImageFilter.GaussianBlur(28 * s))
        frosted = ImageChops.screen(frosted, light(body, (40, 44, 58), 0.18))
        # A sheen across the upper part of the glass.
        sheen = ImageChops.multiply(body, vertical_falloff(self.size, 0.35, 0.0))
        frosted = ImageChops.screen(frosted, light(sheen, (200, 210, 235), 0.10))
        image = Image.composite(frosted, image, body)

        rim = Mask(w, h)
        rim.polyline(corners + [corners[0]], fill=255, width=1.3 * s)
        image = screen_light(image, rim.resolve(), (210, 218, 240), [(6, 0.2)], core_gain=0.32, scale=s)

        # The leading edge catches the beam.
        edge = Mask(w, h).polyline([corners[0], corners[3]], fill=255, width=2.2 * s).resolve()
        fade = vertical_falloff(self.size, 0.0, 1.0)
        shift = 0.18 * math.sin(math.tau * (self.moment or 0.0))  # the catch light travels up and down
        fade = fade.point(lambda v: int(255 * math.sin(math.pi * min(1.0, max(0.0, (v / 255 - 0.2 - shift) / 0.65))) ** 2))
        edge = ImageChops.multiply(edge, fade)
        return screen_light(image, edge, self.rgb("soft"), [(10, 0.7), (50, 0.35)], core_gain=0.8, scale=s)

    def incoming_beam(self, image: Image.Image, cx: float, y: float) -> Image.Image:
        w, h, s = self.width, self.height, self.scale
        beam = Mask(w, h).polyline([(0, y), (cx, y)], fill=255, width=2.4 * s).resolve()
        ramp = horizontal_ramp(self.size, (60, 60, 60), (255, 255, 255)).convert("L")
        beam = ImageChops.multiply(beam, ramp)
        return screen_light(image, beam, (240, 244, 255), [(4, 1.1), (22, 0.6), (110, 0.3)], core_gain=1.0, scale=s)

    def bands(self, image: Image.Image, x0: float, y0: float) -> Image.Image:
        """Each band is a thin wedge widening towards the right edge, fading with distance."""
        w, h, s = self.width, self.height, self.scale
        length = w - x0
        reach = Image.linear_gradient("L").rotate(90, expand=True).resize(self.size)
        reach = reach.point(lambda v: int(255 * (1 - max(0.0, (v / 255 * w - x0) / length)) ** 0.9))
        t = self.moment or 0.0
        for index, (angle, colour, strength) in enumerate(self.BANDS):
            # Each band breathes on its own phase (period one; unchanged at t = 0).
            strength *= 1 + 0.22 * (math.sin(math.tau * t + index * 2.1) - math.sin(index * 2.1))
            slope = math.tan(math.radians(angle))
            spread = 170 * s
            y_end = y0 + slope * length
            wedge = Image.new("L", self.size, 0)
            ImageDraw.Draw(wedge).polygon([(x0, y0 - 1.2 * s), (w, y_end - spread / 2),
                                           (w, y_end + spread / 2), (x0, y0 + 1.2 * s)], fill=int(255 * min(1.0, strength)))
            wedge = wedge.filter(ImageFilter.GaussianBlur(12 * s))
            wedge = ImageChops.multiply(wedge, reach)
            image = screen_light(image, wedge, self.rgb(colour), [(30, 0.7), (140, 0.55), (360, 0.3)], core_gain=0.6, scale=s)
        return image


SCENES: tuple[Wallpaper, ...] = (Horizon(), Aurora(), Drift(), Refraction())
