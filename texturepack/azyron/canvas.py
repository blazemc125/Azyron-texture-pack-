"""Tiny pixel-art canvas with the primitives the pack art needs.

Everything is straight RGBA so the same drawing code feeds Java PNGs, Bedrock PNGs,
preview contact sheets and the pack icon.
"""

from __future__ import annotations

import math
import random

from PIL import Image

RGBA = tuple[int, int, int, int]


# --------------------------------------------------------------------------- colours

def hx(value: str, alpha: int = 255) -> RGBA:
    """'#8a6b42' -> (138, 107, 66, 255)."""
    value = value.lstrip("#")
    return (int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16), alpha)


def mix(a: RGBA, b: RGBA, t: float) -> RGBA:
    t = max(0.0, min(1.0, t))
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(4))  # type: ignore[return-value]


def shade(color: RGBA, factor: float) -> RGBA:
    """Multiply RGB, keep alpha."""
    return (
        max(0, min(255, int(round(color[0] * factor)))),
        max(0, min(255, int(round(color[1] * factor)))),
        max(0, min(255, int(round(color[2] * factor)))),
        color[3],
    )


def luma(color: RGBA) -> float:
    return 0.299 * color[0] + 0.587 * color[1] + 0.114 * color[2]


def with_alpha(color: RGBA, alpha: int) -> RGBA:
    return (color[0], color[1], color[2], max(0, min(255, alpha)))


def grayscale(color: RGBA) -> RGBA:
    """Vanilla tinted textures (water, leaves, grass) must stay neutral grey."""
    g = int(round(luma(color)))
    return (g, g, g, color[3])


# --------------------------------------------------------------------------- animation

def wave(t: float, phase: float = 0.0) -> float:
    """Seamless -1..1 loop over t in [0, 1)."""
    return math.sin(2 * math.pi * (t + phase))


def pulse(t: float, phase: float = 0.0) -> float:
    """Seamless 0..1 loop."""
    return 0.5 + 0.5 * wave(t, phase)


def drift(t: float, phase: float = 0.0) -> float:
    """Seamless 0..1 saw-ish drift built from a sine so it loops without a seam."""
    return (wave(t, phase) + 1.0) * 0.5


# --------------------------------------------------------------------------- canvas

class Canvas:
    """Small RGBA bitmap with pixel-art helpers."""

    def __init__(self, width: int, height: int, color: RGBA | None = None):
        self.w = width
        self.h = height
        self.im = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.im.load()
        if color is not None:
            self.fill(color)

    # -- basic ------------------------------------------------------------
    def fill(self, color: RGBA) -> "Canvas":
        self.im.paste(Image.new("RGBA", (self.w, self.h), color), (0, 0))
        self.px = self.im.load()
        return self

    def set(self, x: int, y: int, color: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]  # type: ignore[return-value]
        return (0, 0, 0, 0)

    def blend(self, x: int, y: int, color: RGBA, amount: float = 1.0) -> None:
        if not (0 <= x < self.w and 0 <= y < self.h):
            return
        dst = self.px[x, y]
        if dst[3] == 0:
            self.px[x, y] = with_alpha(color, int(round(color[3] * amount)))
        else:
            self.px[x, y] = mix(dst, color, amount)

    def hline(self, x0: int, x1: int, y: int, color: RGBA) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, color)

    def vline(self, x: int, y0: int, y1: int, color: RGBA) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, color)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: RGBA) -> None:
        """Bresenham, 1px."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def rect(self, x0: int, y0: int, x1: int, y1: int, color: RGBA, fill: bool = True) -> None:
        if fill:
            for y in range(min(y0, y1), max(y0, y1) + 1):
                self.hline(x0, x1, y, color)
        else:
            self.hline(x0, x1, y0, color)
            self.hline(x0, x1, y1, color)
            self.vline(x0, y0, y1, color)
            self.vline(x1, y0, y1, color)

    def disc(self, cx: float, cy: float, radius: float, color: RGBA) -> None:
        r2 = radius * radius
        for y in range(int(cy - radius) - 1, int(cy + radius) + 2):
            for x in range(int(cx - radius) - 1, int(cx + radius) + 2):
                if (x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2 <= r2:
                    self.set(x, y, color)

    # -- art helpers ------------------------------------------------------
    def art(self, ox: int, oy: int, rows: list[str], palette: dict[str, RGBA],
            flip: bool = False) -> None:
        """Stamp character art.  '.' and ' ' are transparent."""
        width = max(len(r) for r in rows)
        for y, row in enumerate(rows):
            for x, ch in enumerate(row):
                if ch in ". ":
                    continue
                if ch not in palette:
                    raise KeyError(f"no palette entry for {ch!r}")
                rx = width - 1 - x if flip else x
                self.set(ox + rx, oy + y, palette[ch])

    def mask_from(self, rows: list[str], chars: str) -> list[tuple[int, int]]:
        out = []
        for y, row in enumerate(rows):
            for x, ch in enumerate(row):
                if ch in chars:
                    out.append((x, y))
        return out

    def recolor(self, mapping) -> None:
        for y in range(self.h):
            for x in range(self.w):
                c = self.px[x, y]
                if c[3] == 0:
                    continue
                if c in mapping:
                    self.px[x, y] = mapping[c]

    def grain(self, seed: int, amount: int = 10, mono: bool = True) -> None:
        """Per-pixel luminance jitter on opaque pixels: vanilla-style texture noise."""
        rnd = random.Random(seed)
        for y in range(self.h):
            for x in range(self.w):
                c = self.px[x, y]
                if c[3] == 0:
                    continue
                d = rnd.randint(-amount, amount)
                if mono:
                    c = (clamp8(c[0] + d), clamp8(c[1] + d), clamp8(c[2] + d), c[3])
                else:
                    c = (clamp8(c[0] + d), clamp8(c[1] + d), clamp8(c[2] + d), c[3])
                self.px[x, y] = c

    def speckle(self, seed: int, colors: list[RGBA], count: int, chars: str | None = None) -> None:
        rnd = random.Random(seed)
        spots = [(x, y) for y in range(self.h) for x in range(self.w) if self.px[x, y][3] > 0]
        if not spots:
            return
        for _ in range(count):
            x, y = rnd.choice(spots)
            self.px[x, y] = rnd.choice(colors)

    def outline(self, color: RGBA, diag: bool = False) -> None:
        """1px outline around everything opaque, drawn only where transparent."""
        src = self.im.copy().load()
        offsets = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        if diag:
            offsets += [(1, 1), (1, -1), (-1, 1), (-1, -1)]
        for y in range(self.h):
            for x in range(self.w):
                if src[x, y][3] != 0:
                    continue
                for dx, dy in offsets:
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < self.w and 0 <= ny < self.h and src[nx, ny][3] > 0:
                        self.px[x, y] = color
                        break

    def inner_shadow(self, color: RGBA) -> None:
        """Darken opaque pixels that touch a transparent pixel (depth without an outline)."""
        src = self.im.copy().load()
        for y in range(self.h):
            for x in range(self.w):
                c = src[x, y]
                if c[3] == 0:
                    continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if not (0 <= nx < self.w and 0 <= ny < self.h) or src[nx, ny][3] == 0:
                        self.px[x, y] = mix(c, color, 0.55)
                        break

    def lighten_edge(self, color: RGBA, side: str = "topleft") -> None:
        src = self.im.copy().load()
        checks = {"topleft": [(-1, 0), (0, -1)], "bottomright": [(1, 0), (0, 1)]}[side]
        for y in range(self.h):
            for x in range(self.w):
                if src[x, y][3] == 0:
                    continue
                for dx, dy in checks:
                    nx, ny = x + dx, y + dy
                    if not (0 <= nx < self.w and 0 <= ny < self.h) or src[nx, ny][3] == 0:
                        self.px[x, y] = mix(src[x, y], color, 0.5)
                        break

    def shifted(self, dx: int, dy: int) -> "Canvas":
        out = Canvas(self.w, self.h)
        out.im.paste(self.im, (dx, dy))
        out.px = out.im.load()
        return out

    def tile_shift(self, dx: int, dy: int) -> None:
        """Wrap-around shift: keeps tiling textures seamless while animating."""
        out = Canvas(self.w, self.h)
        for y in range(self.h):
            for x in range(self.w):
                out.px[(x + dx) % self.w, (y + dy) % self.h] = self.px[x, y]
        self.im = out.im
        self.px = self.im.load()

    def copy(self) -> "Canvas":
        out = Canvas(self.w, self.h)
        out.im = self.im.copy()
        out.px = out.im.load()
        return out

    def scale(self, factor: int) -> "Canvas":
        out = Canvas(self.w * factor, self.h * factor)
        out.im = self.im.resize((self.w * factor, self.h * factor), Image.NEAREST)
        out.px = out.im.load()
        return out

    def paste(self, other: "Canvas", x: int, y: int) -> None:
        self.im.alpha_composite(other.im, (x, y))
        self.px = self.im.load()

    def fill_alpha(self, alpha: int) -> None:
        for y in range(self.h):
            for x in range(self.w):
                c = self.px[x, y]
                if c[3] != 0:
                    self.px[x, y] = (c[0], c[1], c[2], alpha)

    def tint(self, color: RGBA, amount: float) -> None:
        for y in range(self.h):
            for x in range(self.w):
                c = self.px[x, y]
                if c[3] == 0:
                    continue
                self.px[x, y] = with_alpha(mix(c, color, amount), c[3])

    def save(self, path: str) -> None:
        self.im.save(path)

    # -- procedural fields ------------------------------------------------
    def noise_field(self, seed: int, scale: float = 1.0, octaves: int = 2) -> list[list[float]]:
        """Smooth looping value noise in 0..1, size w x h, seamless on both axes."""
        rnd = random.Random(seed)
        field = [[0.0] * self.w for _ in range(self.h)]
        total = 0.0
        amp = 1.0
        freq = scale
        for _ in range(octaves):
            gx = max(1, int(round(freq)))
            gy = max(1, int(round(freq)))
            grid = [[rnd.random() for _ in range(gx)] for _ in range(gy)]
            for y in range(self.h):
                fy = (y / self.h) * gy
                y0, y1 = int(fy) % gy, (int(fy) + 1) % gy
                ty = fy - int(fy)
                ty = ty * ty * (3 - 2 * ty)
                for x in range(self.w):
                    fx = (x / self.w) * gx
                    x0, x1 = int(fx) % gx, (int(fx) + 1) % gx
                    tx = fx - int(fx)
                    tx = tx * tx * (3 - 2 * tx)
                    a = grid[y0][x0] * (1 - tx) + grid[y0][x1] * tx
                    b = grid[y1][x0] * (1 - tx) + grid[y1][x1] * tx
                    field[y][x] += amp * (a * (1 - ty) + b * ty)
            total += amp
            amp *= 0.5
            freq *= 2
        return [[v / total for v in row] for row in field]


def clamp8(v: float) -> int:
    return max(0, min(255, int(round(v))))


def alpha_of(color: RGBA) -> int:
    return color[3]
