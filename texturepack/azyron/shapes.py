"""Shared drawing gadgets for the item art.

The items are drawn with a handful of reusable pieces: diagonal hafts, bevelled blades,
bevelled blobs, ascii stamps.  Every piece takes a material palette so the same shape can be
rendered as wood, stone, iron, gold, diamond or netherite with vanilla's colour families.
"""

from __future__ import annotations

import math
import random

from .canvas import Canvas, RGBA, mix, shade, hx

# ---------------------------------------------------------------------------
# Diagonal hafts / blades.  A "diagonal" runs up-right: step (+1, -1); its perpendicular
# neighbours are (+1, +1) so a band of width w is (x + k, y + k) for k in -w..w.

def diagonal_band(c: Canvas, x: int, y: int, count: int, width: int,
                  colors: dict[str, RGBA]) -> list[tuple[int, int]]:
    """Draw a beveled diagonal band.  Returns the pixels of the centre line."""
    centres = []
    for i in range(count):
        cx, cy = x + i, y - i
        centres.append((cx, cy))
        for k in range(-width, width + 1):
            if k < 0:
                col = colors["hi"]
            elif k == 0:
                col = colors["mid"]
            elif k == width:
                col = colors["lo"]
            else:
                col = colors["mid"]
            c.set(cx + k, cy + k, col)
    return centres


def bevel_rect(c: Canvas, x0: int, y0: int, x1: int, y1: int, colors: dict[str, RGBA],
               light: str = "topleft") -> None:
    """Filled rect with lit edges: vanilla's 4-tone item shading."""
    c.rect(x0, y0, x1, y1, colors["mid"])
    if light == "topleft":
        c.hline(x0, x1, y0, colors["hi"])
        c.vline(x0, y0, y1, colors["hi"])
        c.hline(x0, x1, y1, colors["lo"])
        c.vline(x1, y0, y1, colors["lo"])
    else:
        c.hline(x0, x1, y0, colors["lo"])
        c.vline(x0, y0, y1, colors["lo"])
        c.hline(x0, x1, y1, colors["hi"])
        c.vline(x1, y0, y1, colors["hi"])
    c.set(x0, y0, colors["hi"])
    c.set(x1, y1, colors["dark"])


def ellipse_mask(w: int, h: int, cx: float, cy: float, rx: float, ry: float) -> list[list[bool]]:
    grid = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            dx = (x + 0.5 - cx) / rx
            dy = (y + 0.5 - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                grid[y][x] = True
    return grid


def draw_ellipse(c: Canvas, cx: float, cy: float, rx: float, ry: float,
                 colors: dict[str, RGBA], light: tuple[float, float] = (-0.5, -0.6),
                 rim: RGBA | None = None, rim_shade: float = 0.75) -> list[list[bool]]:
    """Bevelled ellipse: lit from `light`, darker rim, keeps the vanilla chunky look."""
    w, h = c.w, c.h
    grid = ellipse_mask(w, h, cx, cy, rx, ry)
    for y in range(h):
        for x in range(w):
            if not grid[y][x]:
                continue
            dx = (x + 0.5 - cx) / rx
            dy = (y + 0.5 - cy) / ry
            # distance along the light direction
            lit = -(dx * light[0] + dy * light[1]) / math.hypot(*light)
            if lit > 0.55:
                col = colors["hi"]
            elif lit > -0.2:
                col = colors["mid"]
            else:
                col = colors["lo"]
            # edge pixels get the darkest tone
            if rim is not None and (abs(dx) > 0.72 or abs(dy) > 0.72):
                col = shade(col, rim_shade)
            c.set(x, y, col)
    if rim is not None:
        c.outline(rim)
    return grid


def speckle_opaque(c: Canvas, seed: int, colors: list[RGBA], count: int) -> None:
    rnd = random.Random(seed)
    spots = [(x, y) for y in range(c.h) for x in range(c.w) if c.get(x, y)[3] > 0]
    if not spots:
        return
    for _ in range(count):
        x, y = rnd.choice(spots)
        c.set(x, y, rnd.choice(colors))


def stamp(c: Canvas, ox: int, oy: int, rows: list[str], palette: dict[str, RGBA]) -> None:
    c.art(ox, oy, rows, palette)


def ink_outline(c: Canvas) -> None:
    """Soft dark outline used on every item so items read on any background."""
    c.outline((24, 20, 18, 190), diag=False)


def glow_pixels(c: Canvas, pixels: list[tuple[int, int]], color: RGBA, amount: float,
                radius: int = 1) -> None:
    """Additive-ish glow used by the animated highlights."""
    for (x, y) in pixels:
        c.blend(x, y, color, max(0.0, min(1.0, amount)))
        if radius > 0 and amount > 0.55:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                c.blend(x + dx, y + dy, color, (amount - 0.55) * 0.5)


def sparkle_positions(seed: int, w: int, h: int, count: int) -> list[tuple[int, int]]:
    rnd = random.Random(seed)
    return [(rnd.randrange(w), rnd.randrange(h)) for _ in range(count)]


def tool_colors(material: dict[str, RGBA]) -> dict[str, RGBA]:
    return dict(material)
