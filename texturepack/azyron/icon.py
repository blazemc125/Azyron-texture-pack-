"""The pack icon: drawn from the pack's own art, then scaled up without smoothing."""

from __future__ import annotations

import math

from PIL import Image, ImageFilter

from .canvas import Canvas, mix, hx
from .registry import get


def pack_icon(size: int = 128) -> Canvas:
    base = 64
    c = Canvas(base, base)
    for y in range(base):
        for x in range(base):
            t = math.hypot(x - 32, y - 30) / 48
            c.set(x, y, mix(hx("#2E3A5C"), hx("#080A10"), min(1.0, t)))
    for i in range(-base, base, 5):
        for k in range(base):
            x = i + k
            if 0 <= x < base:
                c.blend(x, k, (120, 200, 255, 255), 0.045)

    # soft teal glow behind the sword
    glow = Canvas(base, base)
    for y in range(base):
        for x in range(base):
            d = math.hypot(x - 32, y - 30) / 30
            if d < 1:
                glow.set(x, y, (40, 220, 200, int(70 * (1 - d) ** 2)))
    glow.im = glow.im.filter(ImageFilter.GaussianBlur(1.2))
    glow.px = glow.im.load()
    c.paste(glow, 0, 0)

    sword = get("diamond_sword").first()
    big = sword.im.resize((sword.w * 4, sword.h * 4), Image.NEAREST)
    c.im.alpha_composite(big, (-2, -2))
    c.px = c.im.load()

    pearl = get("ender_pearl").first().im.resize((24, 24), Image.NEAREST)
    c.im.alpha_composite(pearl, (38, 40))
    c.px = c.im.load()

    c.rect(0, 0, base - 1, base - 1, hx("#D9B845"), fill=False)
    c.rect(1, 1, base - 2, base - 2, hx("#F7E08A"), fill=False)
    return c.scale(size // base)
