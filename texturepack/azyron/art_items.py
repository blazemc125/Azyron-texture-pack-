"""Tools and armour.

Shapes are drawn once per *type* and re-coloured per material, so iron, diamond and netherite
share the exact same silhouette (readable in a hotbar) but keep their vanilla colour family.
Animation is a slow travelling sheen: no flashing, no hue shifts.
"""

from __future__ import annotations

import math

from .canvas import Canvas, RGBA, mix, shade, hx
from .palettes import MATERIALS, ARMOR, WOOD, TOOL_MATERIALS, ARMOR_MATERIALS
from .registry import add
from .shapes import bevel_rect, draw_ellipse

BASE_CACHE: dict[str, Canvas] = {}


def _cached(key: str, build) -> Canvas:
    if key not in BASE_CACHE:
        BASE_CACHE[key] = build()
    return BASE_CACHE[key].copy()


def sheen(c: Canvas, path: list[tuple[int, int]], t: float,
          color: RGBA = (255, 255, 255, 235), strength: float = 0.62, width: float = 1.6,
          loops: float = 1.0) -> None:
    """A soft highlight travelling along `path`; wraps seamlessly with the loop."""
    if not path:
        return
    n = len(path)
    span = n + width * 4
    pos = ((t * loops) % 1.0) * span - width * 2
    for i, (x, y) in enumerate(path):
        d = abs(i - pos)
        if d < width:
            c.blend(x, y, color, strength * (1.0 - d / width))


# ---------------------------------------------------------------------------
# Tools: distance-field shapes, so every silhouette is smooth at 16x16 and every
# material reuses it with its own colour family.

from .canvas import shade as _shade
from .sdf import Capsule, Disc, render as sdf_render, metal_tones, wood_tones

RIM = hx("#241c16")


def _tool_shapes(kind: str) -> list:
    if kind == "sword":
        return [
            Capsule(12.0, 2.6, 6.8, 7.8, 0.7, 1.3, "metal"),
            Capsule(4.9, 7.5, 8.5, 11.1, 0.8, 0.8, "guard"),
            Capsule(6.1, 9.3, 3.9, 11.5, 0.85, 0.8, "wood"),
            Disc(3.4, 12.0, 1.05, "guard"),
        ]
    if kind == "pickaxe":
        return [
            Capsule(4.4, 5.6, 6.4, 3.4, 0.9, 1.35, "metal"),
            Capsule(6.4, 3.4, 10.2, 3.4, 1.35, 1.35, "metal"),
            Capsule(10.2, 3.4, 12.6, 6.0, 1.35, 0.85, "metal"),
            Capsule(9.4, 4.4, 3.2, 13.2, 0.85, 0.8, "wood"),
        ]
    if kind == "axe":
        return [
            Capsule(9.4, 2.0, 12.4, 6.2, 0.8, 2.7, "metal"),
            Capsule(10.0, 4.2, 11.4, 7.2, 1.5, 1.1, "metal"),
            Capsule(10.6, 4.0, 3.0, 13.4, 0.85, 0.8, "wood"),
        ]
    if kind == "shovel":
        return [
            Capsule(11.2, 2.8, 10.6, 6.2, 2.0, 2.4, "metal"),
            Capsule(10.5, 6.4, 10.0, 7.6, 1.2, 1.0, "metal"),
            Capsule(10.2, 7.0, 3.0, 13.4, 0.85, 0.8, "wood"),
        ]
    if kind == "hoe":
        return [
            Capsule(2.6, 2.8, 8.6, 2.8, 1.3, 1.3, "metal"),
            Capsule(2.8, 3.2, 3.0, 5.6, 1.1, 0.85, "metal"),
            Capsule(8.5, 2.8, 9.6, 5.0, 1.25, 1.2, "metal"),
            Capsule(9.2, 4.6, 2.8, 13.4, 0.85, 0.8, "wood"),
        ]
    raise KeyError(kind)


def _base(kind: str, mat: str) -> Canvas:
    c = Canvas(16, 16)
    m = MATERIALS[mat]
    guard = WOOD if (mat == "wooden" and kind == "sword") else m
    tones = {
        "metal": metal_tones(m),
        "guard": metal_tones(guard) if kind == "sword" else metal_tones(m),
        "wood": wood_tones(WOOD),
    }
    sdf_render(c, _tool_shapes(kind), tones, rim=RIM)
    return c


def _draw(kind: str, mat: str):
    base = _base(kind, mat)
    m = MATERIALS[mat]
    axis = {"sword": (12.0, 2.6), "pickaxe": (11.6, 3.2), "axe": (12.2, 6.8),
            "shovel": (11.3, 2.5), "hoe": (8.8, 2.9)}[kind]
    metal = [(x, y) for y in range(16) for x in range(16)
             if base.get(x, y) in (m["hi"], m["mid"], m["lo"])]
    metal.sort(key=lambda p: (p[0] - axis[0]) ** 2 + (p[1] - axis[1]) ** 2)

    def draw(c: Canvas, t: float) -> None:
        c.im = base.im.copy()
        c.px = c.im.load()
        sheen(c, metal, t + 0.15, strength=0.5, width=2.0)

    return draw


# ---------------------------------------------------------------------------
# Armour

def _armor_base(kind: str, mat: str) -> Canvas:
    c = Canvas(16, 16)
    pal = ARMOR[mat]
    if kind == "helmet":
        draw_ellipse(c, 8, 7.2, 6.4, 5.6, pal)
        # jaw guards
        for y in range(7, 12):
            c.set(2, y, pal["mid"])
            c.set(3, y, pal["lo"])
            c.set(12, y, pal["lo"])
            c.set(13, y, pal["mid"])
        # face opening
        for y in range(7, 12):
            for x in range(5, 11):
                c.set(x, y, (0, 0, 0, 0))
        # nasal bar + brow
        for y in range(6, 12):
            c.set(7, y, pal["lo"])
            c.set(8, y, pal["mid"])
        c.hline(5, 10, 6, pal["lo"])
        c.set(8, 6, pal["hi"])
    elif kind == "chestplate":
        for y in range(2, 13):
            for x in range(3, 13):
                c.set(x, y, pal["mid"])
        # shoulders that taper
        for x in range(0, 3):
            for y in range(3 + (2 - x), 8):
                c.set(x, y, pal["mid"] if y > 4 else pal["hi"])
        for x in range(13, 16):
            for y in range(3 + (x - 13), 8):
                c.set(x, y, pal["lo"] if y > 4 else pal["mid"])
        # lit top edge
        c.hline(3, 12, 2, pal["hi"])
        c.vline(3, 2, 12, pal["hi"])
        c.hline(2, 13, 12, pal["lo"])
        c.vline(12, 3, 12, pal["lo"])
        # neck hole
        for y in range(2, 5):
            for x in range(6, 10):
                c.set(x, y, (0, 0, 0, 0))
        c.hline(6, 9, 4, pal["lo"])
        # plate seams
        c.vline(8, 5, 11, pal["lo"])
        c.hline(4, 12, 9, pal["lo"])
    elif kind == "leggings":
        c.rect(3, 2, 12, 5, pal["mid"])
        c.hline(3, 12, 2, pal["hi"])
        c.hline(3, 12, 5, pal["lo"])
        c.rect(4, 6, 7, 13, pal["mid"])
        c.rect(8, 6, 11, 13, pal["mid"])
        c.vline(4, 6, 13, pal["hi"])
        c.vline(7, 6, 13, pal["lo"])
        c.vline(8, 6, 13, pal["hi"])
        c.vline(11, 6, 13, pal["lo"])
        c.hline(4, 7, 13, pal["lo"])
        c.hline(8, 11, 13, pal["lo"])
        c.hline(4, 7, 9, pal["lo"])
        c.hline(8, 11, 9, pal["lo"])
    elif kind == "boots":
        for x0 in (2, 9):
            c.rect(x0, 4, x0 + 4, 10, pal["mid"])
            c.vline(x0, 4, 10, pal["hi"])
            c.vline(x0 + 4, 4, 10, pal["lo"])
            c.hline(x0, x0 + 4, 4, pal["hi"])
            # sole and toe
            c.rect(x0, 11, x0 + 4, 12, pal["lo"])
            c.set(x0 - 1, 12, pal["lo"])
            c.set(x0 + 5, 12, pal["lo"])
        c.hline(2, 6, 6, pal["lo"])
        c.hline(9, 13, 6, pal["lo"])
    return c


def _armor_draw(kind: str, mat: str):
    base = _armor_base(kind, mat)
    pal = ARMOR[mat]
    path = [(x, y) for y in range(16) for x in range(16)
            if base.get(x, y) in (pal["hi"], pal["mid"])]

    def draw(c: Canvas, t: float) -> None:
        c.im = base.im.copy()
        c.px = c.im.load()
        sheen(c, path, t + 0.3, strength=0.4, width=2.4)

    return draw


# ---------------------------------------------------------------------------
# Registration

def register_items() -> None:
    for mat in TOOL_MATERIALS:
        add(f"{mat}_sword", _draw("sword", mat), frames=16, frametime=2, notes="short sword")
        add(f"{mat}_pickaxe", _draw("pickaxe", mat), frames=14, frametime=2)
        add(f"{mat}_axe", _draw("axe", mat), frames=14, frametime=2)
        add(f"{mat}_shovel", _draw("shovel", mat), frames=14, frametime=2)
        add(f"{mat}_hoe", _draw("hoe", mat), frames=14, frametime=2)

    for mat in ARMOR_MATERIALS:
        for piece in ("helmet", "chestplate", "leggings", "boots"):
            add(f"{mat}_{piece}", _armor_draw(piece, mat), frames=16, frametime=3)
