"""Signed-distance drawing for tools and props.

Shapes are tapered capsules (and discs) described in float pixel space.  The renderer turns
the distance field into pixel art: a bevel that follows the shape, lit from the top-left, plus
a one-pixel dark rim.  That is how the vanilla tool sprites are shaded, and it lets every
material reuse one silhouette.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from .canvas import Canvas, RGBA, mix, shade


@dataclass
class Capsule:
    x0: float
    y0: float
    x1: float
    y1: float
    r0: float
    r1: float
    role: str = "metal"


@dataclass
class Disc:
    x: float
    y: float
    r: float
    role: str = "metal"


Shape = Capsule | Disc


def _capsule_sdf(px: float, py: float, s: Capsule) -> float:
    ax, ay = s.x0, s.y0
    bx, by = s.x1, s.y1
    dx, dy = bx - ax, by - ay
    length2 = dx * dx + dy * dy
    if length2 == 0.0:
        t = 0.0
    else:
        t = ((px - ax) * dx + (py - ay) * dy) / length2
        t = max(0.0, min(1.0, t))
    cx, cy = ax + dx * t, ay + dy * t
    r = s.r0 + (s.r1 - s.r0) * t
    return math.hypot(px - cx, py - cy) - r


def _disc_sdf(px: float, py: float, s: Disc) -> float:
    return math.hypot(px - s.x, py - s.y) - s.r


def field(shapes: list[Shape], w: int, h: int) -> list[list[tuple[float, str]]]:
    """Per pixel: (signed distance, role of the closest shape)."""
    out: list[list[tuple[float, str]]] = []
    for y in range(h):
        row = []
        for x in range(w):
            px, py = x + 0.5, y + 0.5
            best = (1e9, "metal")
            for shape in shapes:
                d = (_capsule_sdf if isinstance(shape, Capsule) else _disc_sdf)(px, py, shape)
                if d < best[0]:
                    best = (d, shape.role)
            row.append(best)
        out.append(row)
    return out


def render(c: Canvas, shapes: list[Shape], tones: dict[str, dict[str, RGBA]],
           rim: RGBA | None = None, edge_softness: float = 1.0,
           rim_width: float = 1.05) -> None:
    """Draw `shapes` into `c` with bevel shading and a dark rim.

    tones: role -> {"hi","mid","lo","dark"}.
    """
    f = field(shapes, c.w, c.h)
    # pass 1: fill
    for y in range(c.h):
        for x in range(c.w):
            s, role = f[y][x]
            if s > 0.0:
                continue
            pal = tones[role]
            nsum = _normal_sum(f, x, y)
            # bevel: inner core is mid tone, edges take hi or lo depending on facing
            if s > -edge_softness:
                col = pal["hi"] if nsum < 0.15 else pal["lo"]
            elif s > -2.4:
                col = pal["mid"]
            else:
                col = pal["hi"]
            c.set(x, y, col)
    # pass 2: rim on the outside of the silhouette
    if rim is not None:
        for y in range(c.h):
            for x in range(c.w):
                if f[y][x][0] <= 0.0:
                    continue
                near = min(
                    f[yy][xx][0]
                    for yy in range(max(0, y - 1), min(c.h, y + 2))
                    for xx in range(max(0, x - 1), min(c.w, x + 2))
                )
                if -rim_width <= near <= 0.0:
                    c.set(x, y, rim)


def _normal_sum(f: list[list[tuple[float, str]]], x: int, y: int) -> float:
    """Cheap outward-normal proxy; negative means the surface faces up/left."""
    h = len(f)
    w = len(f[0])
    x0, x1 = max(0, x - 1), min(w - 1, x + 1)
    y0, y1 = max(0, y - 1), min(h - 1, y + 1)

    def val(xx: int, yy: int) -> float:
        return f[yy][xx][0]

    gx = val(x1, y) - val(x0, y)
    gy = val(x, y1) - val(x, y0)
    n = math.hypot(gx, gy)
    if n == 0:
        return 0.0
    return (gx + gy) / n


def metal_tones(m: dict[str, RGBA], rim_dark: float = 0.45) -> dict[str, RGBA]:
    return {
        "hi": m["hi"],
        "mid": m["mid"],
        "lo": m["lo"],
        "dark": shade(m["dark"], rim_dark),
    }


def wood_tones(w: dict[str, RGBA]) -> dict[str, RGBA]:
    return {"hi": w["hi"], "mid": w["mid"], "lo": w["lo"], "dark": mix(w["dark"], (24, 18, 12, 255), 0.45)}


def rim_colour(tones: dict[str, dict[str, RGBA]]) -> RGBA:
    return tones["metal"]["dark"] if "metal" in tones else next(iter(tones.values()))["dark"]
