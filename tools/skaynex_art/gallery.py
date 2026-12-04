"""Skaynex gallery: twelve scenes that look nothing alike, each in two lights.

The four signature scenes (wallpapers.py) are variations on one idea, a light
on the dark. These are a different subject each: dunes, mountains, sea, a
nebula, a mesh of colour, contour lines, glass shapes, a city, bokeh, rings,
low-poly facets and silk. Every one renders for night (dark field, glowing
accent) and for Frost (pale field, the accent as soft pastel), from the
same palette, so a pair always belongs together.

Drawn with numpy for fields and noise, Pillow for shapes and blur.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .palette import Palette, hex_to_rgb

RGB = tuple[int, int, int]


def mix(a, b, t):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return a + (b - a) * np.asarray(t, float)[..., None] if np.ndim(t) else a + (b - a) * t


def to_img(arr: np.ndarray) -> Image.Image:
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")


def value_noise(w: int, h: int, scale: float, rng: np.random.Generator, octaves: int = 5) -> np.ndarray:
    """Fractal value noise in [0, 1], smooth (bicubic-upscaled random grids)."""
    out = np.zeros((h, w))
    amp, total = 1.0, 0.0
    for o in range(octaves):
        cells = max(2, int(scale * 2 ** o))
        grid = rng.random((max(2, int(cells * h / w)) + 1, cells + 1))
        layer = np.asarray(Image.fromarray((grid * 255).astype(np.uint8), "L").resize((w, h), Image.BICUBIC), float) / 255
        out += layer * amp
        total += amp
        amp *= 0.5
    out /= total
    return (out - out.min()) / (out.max() - out.min() + 1e-9)


def grain(img: Image.Image, strength: float, rng: np.random.Generator) -> Image.Image:
    arr = np.asarray(img, float)
    arr += rng.normal(0, strength, arr.shape[:2])[..., None]
    return to_img(arr)


@dataclass
class Light:
    """The colours of one scene in one light."""
    day: bool
    bg_top: np.ndarray
    bg_bottom: np.ndarray
    accent: np.ndarray
    companion: np.ndarray
    soft: np.ndarray
    ink: np.ndarray      # silhouettes: near-black by night, a pale tint by day

    @classmethod
    def of(cls, palette: Palette, day: bool) -> "Light":
        a = np.array(hex_to_rgb(palette.accent.primary), float)
        c = np.array(hex_to_rgb(palette.accent.companion), float)
        s = np.array(hex_to_rgb(palette.accent.soft), float)
        if day:
            # Daylight, not fog: a clear sky in the accent's hue overhead, a warm
            # haze at the horizon, and land and sea in deep tones of the accent.
            white = np.array([255, 255, 255], float)
            warm = np.array([255, 226, 196], float)
            navy = np.array([16, 28, 58], float)
            top = mix(mix(a, white, 0.30), navy, 0.08)
            bottom = mix(mix(c, warm, 0.75), white, 0.2)
            return cls(True, top, bottom, mix(a, navy, 0.10), mix(c, warm, 0.35),
                       mix(s, white, 0.55), mix(a, navy, 0.55))
        return cls(False, np.array([4, 5, 9], float), np.array([10, 12, 20], float), a, c, s, np.array([3, 3, 6], float))


class Scene:
    slug = ""
    title = ""

    def render(self, palette: Palette, width: int, height: int, *, day: bool = False, seed: int = 0) -> Image.Image:
        self.w, self.h, self.s = width, height, width / 2560
        self.L = Light.of(palette, day)
        self.rng = np.random.default_rng(hash((self.slug, seed, day)) & 0xFFFFFFFF)
        self.r = random.Random(f"{self.slug}:{seed}")
        img = self.draw()
        return grain(img, 3.5 if day else 5, self.rng)

    # helpers ---------------------------------------------------------------
    def yy(self):
        return np.linspace(0, 1, self.h)[:, None]

    def xx(self):
        return np.linspace(0, 1, self.w)[None, :]

    def sky(self, top=None, bottom=None, curve=1.0) -> np.ndarray:
        t = np.broadcast_to(self.yy() ** curve, (self.h, self.w))
        return mix(self.L.bg_top if top is None else top, self.L.bg_bottom if bottom is None else bottom, t)

    def glow(self, arr, cx, cy, rx, ry, colour, gain, power=2.0):
        d = np.sqrt(((self.xx() - cx) / rx) ** 2 + ((self.yy() - cy) / ry) ** 2)
        g = np.exp(-d ** power) * gain
        if self.L.day:   # by day light tints toward the colour instead of adding
            return arr + (np.asarray(colour) - arr) * g[..., None] * 0.6
        return arr + np.asarray(colour) * g[..., None]

    def sun(self):
        """The disc of a sun or moon: the soft accent by night, plain white by day."""
        return np.array([255, 255, 255.]) if self.L.day else self.L.soft

    def silhouette(self, arr, top_y: np.ndarray, colour, alpha=1.0):
        mask = (self.yy() * self.h >= top_y[None, :]).astype(float)
        m = np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2 * self.s)), float) / 255
        return arr + (np.asarray(colour) - arr) * (m * alpha)[..., None]

    def draw(self) -> Image.Image:
        raise NotImplementedError


# --------------------------------------------------------------------------- #

class Dunes(Scene):
    slug, title = "dunes", "Dunes"

    def draw(self):
        L = self.L
        arr = self.sky(curve=0.8)
        sun_x = self.r.uniform(0.3, 0.7)
        arr = self.glow(arr, sun_x, 0.55, 0.35, 0.22, L.companion, 0.55)
        arr = self.glow(arr, sun_x, 0.55, 0.05, 0.05 * self.w / self.h, self.sun(), 1.2, 4)
        x = np.arange(self.w) / self.w
        layers = 6
        for i in range(layers):
            t = i / (layers - 1)
            base = self.h * (0.56 + 0.08 * i)
            ph = self.r.uniform(0, 6.3)
            y = base + self.h * 0.05 * (1 - 0.4 * t) * (np.sin(x * (2.2 + i * 0.7) * math.pi + ph)
                                                           + 0.4 * np.sin(x * 7.1 * math.pi + ph * 2))
            col = mix(mix(L.accent, L.ink, 0.55), L.ink, t) if not L.day else mix(mix(L.accent, L.bg_bottom, 0.55), mix(L.accent, L.ink, 0.6), t)
            arr = self.silhouette(arr, y, col)
            # lit crest
            crest = np.exp(-((self.yy() * self.h - y[None, :]) / (3 * self.s)) ** 2) * (1 - t) * 0.5
            arr = arr + (np.asarray(L.soft) - arr) * crest[..., None] * (0.6 if L.day else 1)
        return to_img(arr)


class Mountains(Scene):
    slug, title = "mountains", "Mountains"

    def ridge(self, n, rough):
        pts = np.zeros(n)
        step = n
        pts[0], pts[-1] = self.r.random(), self.r.random()
        amp = 1.0
        while step > 1:
            half = step // 2
            for i in range(half, n - 1, step):
                pts[i] = (pts[i - half] + pts[min(i + half, n - 1)]) / 2 + self.r.uniform(-amp, amp)
            amp *= rough
            step = half
        return pts

    def draw(self):
        L = self.L
        arr = self.sky(curve=1.2)
        mx, my = self.r.uniform(0.2, 0.8), self.r.uniform(0.18, 0.3)
        arr = self.glow(arr, mx, my, 0.3, 0.3, L.accent, 0.35)
        arr = self.glow(arr, mx, my, 0.028, 0.028 * self.w / self.h, L.soft if not L.day else np.array([255, 255, 255.]), 1.6, 6)
        n = 1025
        for i in range(5):
            t = i / 4
            r = self.ridge(n, 0.55)
            r = (r - r.min()) / (np.ptp(r) + 1e-9)
            y = np.interp(np.linspace(0, n - 1, self.w), np.arange(n), r)
            y = self.h * (0.42 + 0.11 * i) - y * self.h * (0.22 - 0.03 * i)
            fog = 1 - t
            col = mix(L.ink, mix(L.accent, L.bg_bottom, 0.5), fog * 0.75) if not L.day else mix(mix(L.accent, L.ink, 0.35), L.bg_top, fog * 0.8)
            arr = self.silhouette(arr, y, col)
            # mist band above each ridge
            band = np.exp(-((self.yy() * self.h - y.mean() - self.h * 0.03) / (self.h * 0.04)) ** 2) * 0.25
            arr = arr + (mix(L.bg_bottom, L.soft, 0.3) - arr) * band[..., None]
        return to_img(arr)


class Sea(Scene):
    slug, title = "sea", "Sea"

    def draw(self):
        L = self.L
        hor = self.r.uniform(0.52, 0.62)
        arr = self.sky(curve=0.7)
        sx = self.r.uniform(0.35, 0.65)
        arr = self.glow(arr, sx, hor, 0.45, 0.3, L.companion, 0.5)
        arr = self.glow(arr, sx, hor - 0.02, 0.04, 0.04 * self.w / self.h, self.sun(), 1.4, 4)
        yy, xx = self.yy(), self.xx()
        water = yy > hor
        depth = np.clip((yy - hor) / (1 - hor), 0, 1)
        sea = mix(mix(L.accent, L.bg_bottom, 0.7 if not L.day else 0.45), L.ink if not L.day else mix(L.accent, L.ink, 0.5), depth ** 0.6)
        arr = np.where(water[..., None], sea, arr)
        # glitter path: many short horizontal strokes under the sun
        img = to_img(arr)
        d = ImageDraw.Draw(img, "RGBA")
        for _ in range(int(2600 * self.s)):
            dy = self.r.random() ** 1.6
            y = self.h * (hor + 0.005 + dy * (1 - hor))
            spread = 0.02 + dy * 0.22
            x = self.w * (sx + self.r.gauss(0, spread / 2.2))
            ln = self.s * (6 + 40 * dy) * self.r.uniform(0.4, 1.4)
            a = int(255 * (1 - dy) ** 0.7 * self.r.uniform(0.25, 0.9))
            c = tuple(int(v) for v in (L.soft if not L.day else mix(L.soft, [255, 255, 255], 0.5)))
            d.line([(x - ln, y), (x + ln, y)], fill=c + (a,), width=max(1, int(self.s * (1 + 2 * dy))))
        return img


class Nebula(Scene):
    slug, title = "nebula", "Nebula"

    def draw(self):
        L = self.L
        arr = self.sky()
        n1 = value_noise(self.w, self.h, 3, self.rng, 6)
        n2 = value_noise(self.w, self.h, 5, self.rng, 5)
        cloud = np.clip((n1 - 0.45) * 2.4, 0, 1) ** 1.5
        cloud2 = np.clip((n2 - 0.5) * 2.4, 0, 1) ** 1.8
        if L.day:
            arr = arr + (L.accent - arr) * (cloud * 0.35)[..., None] + (L.companion - arr) * (cloud2 * 0.3)[..., None]
        else:
            arr = arr + L.accent * (cloud * 0.55)[..., None] + L.companion * (cloud2 * 0.4)[..., None]
            stars = (self.rng.random((self.h, self.w)) > 0.9985).astype(float)
            stars = np.asarray(Image.fromarray((stars * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7 * self.s)), float) / 255 * 4
            arr = arr + np.clip(stars, 0, 1)[..., None] * 230
        dust = np.clip((value_noise(self.w, self.h, 9, self.rng, 4) - 0.55) * 3, 0, 1)
        arr = arr * (1 - 0.35 * dust[..., None]) if not L.day else arr
        return to_img(arr)


class Mesh(Scene):
    slug, title = "mesh", "Mesh"

    def draw(self):
        L = self.L
        arr = self.sky()
        cols = [L.accent, L.companion, L.soft, mix(L.accent, L.companion, 0.5)]
        if L.day:   # daylight abstracts: sky, peach and white light instead of one blue
            cols = [L.accent, np.array([255, 196, 160.]), np.array([255, 255, 255.]), L.companion]
        for i in range(7):
            c = cols[i % len(cols)]
            arr = self.glow(arr, self.r.uniform(-0.1, 1.1), self.r.uniform(-0.1, 1.1),
                            self.r.uniform(0.25, 0.55), self.r.uniform(0.3, 0.7), c, self.r.uniform(0.25, 0.5) * (0.9 if L.day else 0.6), 2)
        img = to_img(arr).filter(ImageFilter.GaussianBlur(40 * self.s))
        return img


class Contours(Scene):
    slug, title = "contours", "Contours"

    def draw(self):
        L = self.L
        arr = self.sky()
        arr = self.glow(arr, self.r.uniform(0.2, 0.8), self.r.uniform(0.3, 0.7), 0.6, 0.6, L.accent, 0.25)
        field = value_noise(self.w, self.h, 2.2, self.rng, 4)
        levels = 16
        f = field * levels
        line = np.exp(-((f - np.round(f)) / 0.05) ** 2)
        grad = np.hypot(*np.gradient(f))
        line = line * np.clip(1 / (grad * self.w / 10 + 1e-3), 0, 1)
        highlight = np.clip((field - 0.55) * 3, 0, 1)
        col = mix(L.soft, L.accent, highlight) if not L.day else mix(L.accent, L.companion, highlight)
        a = line * (0.55 if not L.day else 0.45)
        arr = arr + (col - arr) * a[..., None]
        return to_img(arr)


class Glass(Scene):
    slug, title = "glass", "Glass"

    def draw(self):
        L = self.L
        arr = self.sky()
        arr = self.glow(arr, 0.75, 0.3, 0.5, 0.6, L.accent, 0.35)
        arr = self.glow(arr, 0.2, 0.8, 0.5, 0.5, L.companion, 0.3)
        base = to_img(arr)
        for _ in range(9):
            w = self.w * self.r.uniform(0.12, 0.34)
            h = self.h * self.r.uniform(0.15, 0.45)
            x, y = self.w * self.r.uniform(-0.05, 0.9), self.h * self.r.uniform(-0.05, 0.85)
            box = (int(x), int(y), int(x + w), int(y + h))
            radius = int(min(w, h) * self.r.choice([0.08, 0.2, 0.5]))
            mask = Image.new("L", base.size, 0)
            ImageDraw.Draw(mask).rounded_rectangle(box, radius, fill=255)
            frosted = base.filter(ImageFilter.GaussianBlur(26 * self.s))
            tint = Image.new("RGB", base.size, tuple(int(v) for v in (mix(L.soft, [255, 255, 255], 0.5) if L.day else mix(L.accent, L.ink, 0.6))))
            frosted = Image.blend(frosted, tint, 0.18)
            base.paste(frosted, (0, 0), mask)
            rim = Image.new("L", base.size, 0)
            ImageDraw.Draw(rim).rounded_rectangle(box, radius, outline=255, width=max(1, int(1.5 * self.s)))
            rim_col = Image.new("RGB", base.size, tuple(int(v) for v in (L.soft if not L.day else [255, 255, 255])))
            base.paste(rim_col, (0, 0), rim.point(lambda v: int(v * 0.55)))
        return base


class City(Scene):
    slug, title = "city", "City"

    def draw(self):
        L = self.L
        arr = self.sky(curve=0.9)
        arr = self.glow(arr, 0.5, 1.0, 0.8, 0.45, L.accent, 0.45)
        img = to_img(arr)
        d = ImageDraw.Draw(img, "RGBA")
        for layer in range(3):
            far = 1 - layer / 2
            col = mix(L.ink, mix(L.accent, L.bg_bottom, 0.6), far * 0.6) if not L.day else mix(mix(L.accent, L.ink, 0.5), L.bg_top, far * 0.55)
            x = -self.w * 0.02
            while x < self.w:
                bw = self.w * self.r.uniform(0.025, 0.07) * (0.7 + 0.3 * layer)
                bh = self.h * self.r.uniform(0.15, 0.48) * (0.6 + 0.25 * layer) * (1.25 if self.r.random() < 0.1 else 1)
                top = self.h - bh
                d.rectangle([x, top, x + bw, self.h], fill=tuple(int(v) for v in col) + (255,))
                if layer == 2 or not L.day:
                    wc = (L.soft if self.r.random() < 0.7 else L.companion) if not L.day else mix(L.accent, [255, 255, 255], 0.3)
                    step = 9 * self.s * (0.8 + 0.3 * layer)
                    for wy in np.arange(top + step, self.h - step, step * 1.6):
                        for wx in np.arange(x + step * 0.6, x + bw - step * 0.6, step * 1.4):
                            if self.r.random() < (0.16 if not L.day else 0.08):
                                a = int(self.r.uniform(120, 255) * (0.5 + 0.5 * layer / 2))
                                d.rectangle([wx, wy, wx + step * 0.55, wy + step * 0.7], fill=tuple(int(v) for v in wc) + (a,))
                x += bw + self.w * self.r.uniform(0, 0.008)
        return img


class Bokeh(Scene):
    slug, title = "bokeh", "Bokeh"

    def draw(self):
        L = self.L
        arr = self.sky()
        arr = self.glow(arr, 0.5, 0.5, 0.7, 0.7, L.accent, 0.2)
        img = to_img(arr)
        for blur, count, size in ((30, 22, 0.09), (12, 30, 0.05), (4, 40, 0.025)):
            layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
            d = ImageDraw.Draw(layer)
            for _ in range(count):
                r = self.w * size * self.r.uniform(0.5, 1.3)
                x, y = self.w * self.r.random(), self.h * self.r.random()
                c = self.r.choice([L.accent, L.companion, L.soft])
                c = mix(c, [255, 255, 255], 0.35) if L.day else c
                d.ellipse([x - r, y - r, x + r, y + r], fill=tuple(int(v) for v in c) + (int(self.r.uniform(40, 110)),))
            img = Image.alpha_composite(img.convert("RGBA"), layer.filter(ImageFilter.GaussianBlur(blur * self.s))).convert("RGB")
        return img


class Rings(Scene):
    slug, title = "rings", "Rings"

    def draw(self):
        L = self.L
        arr = self.sky()
        cx, cy = self.r.uniform(0.3, 0.7), self.r.uniform(0.4, 0.6)
        arr = self.glow(arr, cx, cy, 0.4, 0.5, L.accent, 0.4)
        aspect = self.w / self.h
        dx = (self.xx() - cx) * aspect
        dy = (self.yy() - cy)
        tilt = self.r.uniform(0.18, 0.35)
        rr = np.sqrt(dx ** 2 + (dy / tilt) ** 2)
        rings = np.zeros_like(rr)
        for k in range(14):
            r0 = 0.32 + k * 0.035 + self.r.uniform(-0.006, 0.006)
            rings += np.exp(-((rr - r0) / (0.0025 + 0.002 * self.r.random())) ** 2) * self.r.uniform(0.25, 0.9)
        planet = np.sqrt(dx ** 2 + dy ** 2)
        front = dy > 0
        body = planet < 0.2
        arr = arr + (np.asarray(L.soft) - arr) * (np.clip(rings, 0, 1) * (0.7 if not L.day else 0.5))[..., None] * (~body | front)[..., None]
        shade = np.clip((dx + dy) / 0.28 + 0.5, 0, 1)
        pc = mix(mix(L.accent, L.ink, 0.25), L.ink, shade) if not L.day else mix(mix(L.accent, [255, 255, 255], 0.4), mix(L.accent, L.ink, 0.4), shade)
        edge = np.clip((0.2 - planet) / 0.002, 0, 1)
        arr = arr + (pc - arr) * edge[..., None]
        arr = arr + (np.asarray(L.soft) - arr) * (np.clip(rings, 0, 1) * 0.7 * front * body)[..., None]
        return to_img(arr)


class Facets(Scene):
    slug, title = "facets", "Facets"

    def draw(self):
        L = self.L
        arr = self.sky()
        arr = self.glow(arr, self.r.uniform(0.2, 0.8), self.r.uniform(0.2, 0.8), 0.7, 0.7, L.accent, 0.55)
        arr = self.glow(arr, self.r.uniform(0, 1), self.r.uniform(0, 1), 0.5, 0.5, L.companion, 0.4)
        src = to_img(arr)
        img = src.copy()
        d = ImageDraw.Draw(img)
        cols, rows = 22, 13
        gx = [[(self.w * (i + self.r.uniform(-0.35, 0.35) * (0 < i < cols)) / cols,
                self.h * (j + self.r.uniform(-0.35, 0.35) * (0 < j < rows)) / rows) for j in range(rows + 1)] for i in range(cols + 1)]
        px = src.load()
        for i in range(cols):
            for j in range(rows):
                a, b, c, e = gx[i][j], gx[i + 1][j], gx[i + 1][j + 1], gx[i][j + 1]
                for tri in ((a, b, c), (a, c, e)) if self.r.random() < 0.5 else ((a, b, e), (b, c, e)):
                    mx = min(self.w - 1, max(0, int(sum(p[0] for p in tri) / 3)))
                    my = min(self.h - 1, max(0, int(sum(p[1] for p in tri) / 3)))
                    base = np.array(px[mx, my], float)
                    k = self.r.uniform(-14, 14)
                    d.polygon(tri, fill=tuple(int(np.clip(v + k, 0, 255)) for v in base))
        return img


class Silk(Scene):
    slug, title = "silk", "Silk"

    def draw(self):
        L = self.L
        arr = self.sky()
        img = to_img(arr)
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        x = np.linspace(-0.05, 1.05, 400)
        for band in range(3):
            c = [L.accent, L.companion, L.soft][band]
            c = mix(c, [255, 255, 255], 0.3) if L.day else c
            ph, f, cy = self.r.uniform(0, 6.3), self.r.uniform(1.2, 2.4), self.r.uniform(0.35, 0.7)
            for k in range(70):
                off = k / 70
                y = cy + 0.18 * np.sin(x * f * math.pi + ph + off * 1.6) * (0.6 + 0.4 * np.sin(off * 3 + band)) + off * 0.12 - 0.06
                pts = [(self.w * xi, self.h * yi) for xi, yi in zip(x, y)]
                a = int(255 * (0.22 if not L.day else 0.3) * math.sin(math.pi * off) ** 1.5)
                d.line(pts, fill=tuple(int(v) for v in c) + (a,), width=max(1, int(1.6 * self.s)))
        layer = Image.alpha_composite(layer.filter(ImageFilter.GaussianBlur(10 * self.s)), layer)
        return Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")


GALLERY: tuple[Scene, ...] = (Dunes(), Mountains(), Sea(), Nebula(), Mesh(), Contours(),
                              Glass(), City(), Bokeh(), Rings(), Facets(), Silk())
