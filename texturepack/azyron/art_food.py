"""Food items: drawn as bevelled shapes with vanilla colour families, then animated with a
slow sheen so nothing flashes and everything stays readable mid-fight.
"""

from __future__ import annotations

import math
import random

from .canvas import Canvas, RGBA, mix, shade, hx, pulse
from .palettes import FOOD
from .registry import add

BASE: dict[str, Canvas] = {}


def _base(key: str, build) -> Canvas:
    if key not in BASE:
        BASE[key] = build()
    return BASE[key].copy()


def sheen_all(c: Canvas, t: float, color: RGBA = (255, 255, 255, 235), strength: float = 0.30,
              width: float = 2.2) -> None:
    """Gentle travelling light over all opaque pixels (order: top-left to bottom-right)."""
    pts = [(x, y) for y in range(c.h) for x in range(c.w) if c.get(x, y)[3] > 0]
    if not pts:
        return
    pts.sort(key=lambda p: p[0] + p[1])
    n = len(pts)
    span = n + width * 4
    pos = (t % 1.0) * span - width * 2
    for i, (x, y) in enumerate(pts):
        d = abs(i - pos)
        if d < width:
            c.blend(x, y, color, strength * (1 - d / width))


def _ellipse(c: Canvas, cx: float, cy: float, rx: float, ry: float, pal: dict[str, RGBA],
             light=(-0.45, -0.6), rim: RGBA | None = None) -> None:
    for y in range(c.h):
        for x in range(c.w):
            dx = (x + 0.5 - cx) / rx
            dy = (y + 0.5 - cy) / ry
            if dx * dx + dy * dy > 1.0:
                continue
            lit = -(dx * light[0] + dy * light[1])
            if lit > 0.62:
                col = pal["hi"]
            elif lit > -0.1:
                col = pal["mid"]
            else:
                col = pal["lo"]
            if abs(dx) > 0.82 or abs(dy) > 0.82:
                col = shade(col, 0.86)
            c.set(x, y, col)
    if rim is not None:
        c.outline(rim)


# ---------------------------------------------------------------------------
# Individual foods

def _apple(pal: dict[str, RGBA], enchanted: bool = False) -> Canvas:
    c = Canvas(16, 16)
    _ellipse(c, 8, 9.6, 5.2, 4.9, pal, rim=shade(pal["dark"], 0.85))
    # stem + leaf
    c.set(8, 4, hx("#5B3A1A"))
    c.set(8, 3, hx("#5B3A1A"))
    for (x, y) in ((9, 3), (10, 3), (10, 4), (11, 4)):
        c.set(x, y, FOOD["leaf"]["mid"])
    c.set(9, 3, FOOD["leaf"]["hi"])
    c.set(9, 4, FOOD["leaf"]["lo"])
    # specular
    c.set(5, 7, mix(pal["hi"], (255, 255, 255, 255), 0.5))
    c.set(6, 6, mix(pal["hi"], (255, 255, 255, 255), 0.3))
    if enchanted:
        for (x, y) in ((11, 9), (10, 11), (6, 12), (12, 6)):
            c.set(x, y, mix(pal["hi"], (226, 208, 255, 255), 0.55))
    return c


def _bone(c: Canvas, x: float, y: float, length: int, dx: int, dy: int) -> None:
    for i in range(length):
        c.set(int(x + dx * i), int(y + dy * i), hx("#EFE6D2"))
        c.set(int(x + dx * i) + 1, int(y + dy * i), hx("#D8CDB4"))
    c.set(int(x + dx * length), int(y + dy * length), hx("#EFE6D2"))
    c.set(int(x + dx * length) + 1, int(y + dy * length) + 1, hx("#D8CDB4"))


def _meat(pal: dict[str, RGBA], fat: dict[str, RGBA] | None, cut: str = "steak") -> Canvas:
    c = Canvas(16, 16)
    dark = shade(pal["dark"], 0.8)
    if cut == "drumstick":
        _ellipse(c, 9.6, 6.2, 4.4, 3.9, pal, rim=dark)
        _bone(c, 6, 9, 4, -1, 1)
        c.set(2, 14, hx("#F7F0DC"))
        c.set(3, 14, hx("#EFE6D2"))
        if fat:
            c.set(9, 4, fat["hi"])
    elif cut == "fish":
        _ellipse(c, 8.4, 8.2, 5.2, 3.3, pal, rim=dark)
        # tail fin
        for (x, y) in ((1, 6), (2, 7), (1, 9), (2, 8), (1, 8), (3, 7), (3, 9)):
            c.set(x, y, pal["lo"])
        c.set(3, 8, pal["mid"])
        # eye + gill
        c.set(11, 7, hx("#22262A"))
        c.set(10, 7, hx("#F2F6F8"))
        c.set(9, 6, shade(pal["lo"], 0.9))
        c.set(9, 9, shade(pal["lo"], 0.9))
        if fat:
            c.hline(5, 9, 6, fat["mid"])
    elif cut == "chop":
        _ellipse(c, 8.2, 8.8, 5.9, 4.3, pal, rim=dark)
        if fat:
            # fat rim along the top-left
            for x in range(3, 12):
                if c.get(x, 5)[3]:
                    c.set(x, 5, fat["mid"])
                    c.set(x, 6, fat["lo"])
        # bone nub at the end of the chop
        c.disc(12.5, 7.5, 1.9, hx("#EFE6D2"))
        c.disc(12.5, 7.5, 0.9, shade(pal["lo"], 0.85))
        c.disc(12.5, 7.5, 1.9, hx("#EFE6D2")) if False else None
        for (x, y) in ((11, 6), (11, 7), (11, 8), (11, 9)):
            c.set(x, y, hx("#EFE6D2"))
        # marbling
        for (x, y) in ((6, 8), (7, 9), (8, 10), (5, 10), (9, 8)):
            if c.get(x, y)[3] and c.get(x, y) != hx("#EFE6D2"):
                c.set(x, y, shade(pal["lo"], 0.92))
    else:
        _ellipse(c, 8, 8.6, 6.0, 4.4, pal, rim=dark)
        if fat is not None:
            for x in range(3, 13):
                if c.get(x, 5)[3]:
                    c.set(x, 5, fat["mid"])
                    c.set(x, 6, fat["lo"] if x % 3 else fat["hi"])
        for (x, y) in ((5, 10), (6, 10), (7, 10), (8, 10), (9, 10), (10, 10),
                       (5, 11), (6, 11), (7, 11), (8, 11), (9, 11)):
            if c.get(x, y)[3]:
                c.set(x, y, shade(pal["lo"], 0.86))
    return c


def _bread() -> Canvas:
    c = Canvas(16, 16)
    pal = FOOD["bread"]
    _ellipse(c, 8, 8.8, 6.4, 3.9, pal, rim=shade(pal["dark"], 0.85))
    # crust
    for x in range(2, 14):
        if c.get(x, 5)[3]:
            c.set(x, 5, pal["hi"])
    # diagonal scoring
    for i, x0 in enumerate((4, 7, 10)):
        for k in range(3):
            x = x0 + k
            y = 7 + k
            if c.get(x, y)[3]:
                c.set(x, y, pal["lo"])
        if c.get(x0 + 1, 6)[3]:
            c.set(x0 + 1, 6, pal["hi"])
    return c


def _cookie() -> Canvas:
    c = Canvas(16, 16)
    pal = FOOD["cookie"]
    for y in range(16):
        for x in range(16):
            dx, dy = x - 7.5, y - 7.5
            r = math.hypot(dx, dy)
            if r <= 5.4:
                lit = -(dx * -0.5 + dy * -0.6) / 5.4
                col = pal["hi"] if lit > 0.5 else (pal["mid"] if lit > -0.2 else pal["lo"])
                if r > 4.7:
                    col = pal["lo"]
                c.set(x, y, col)
    for (x, y) in ((5, 6), (9, 5), (10, 9), (6, 10), (7, 8), (11, 7)):
        c.set(x, y, pal["dark"])
        c.set(x + 1, y + 1, shade(pal["dark"], 1.2))
    c.outline(shade(pal["dark"], 0.9))
    return c


def _carrot(pal: dict[str, RGBA], golden: bool = False) -> Canvas:
    c = Canvas(16, 16)
    # tapered root pointing down
    for y in range(6, 15):
        t = (y - 6) / 8
        half = 2.6 * (1 - t) + 0.4
        x0 = int(round(8 - half))
        x1 = int(round(8 + half))
        for x in range(x0, x1 + 1):
            col = pal["hi"] if x == x0 else (pal["lo"] if x == x1 else pal["mid"])
            if x == x0 + 1 and y % 3 == 0:
                col = pal["hi"]
            c.set(x, y, col)
    # leaves
    for (x, y) in ((8, 5), (7, 4), (9, 4), (6, 3), (10, 3), (8, 3)):
        c.set(x, y, FOOD["leaf"]["mid"])
    c.set(8, 2, FOOD["leaf"]["hi"])
    if golden:
        for (x, y) in ((7, 8), (9, 11)):
            c.set(x, y, mix(pal["hi"], (255, 255, 255, 255), 0.5))
    return c


def _potato(pal: dict[str, RGBA], baked: bool = False, poison: bool = False) -> Canvas:
    c = Canvas(16, 16)
    _ellipse(c, 8, 8.8, 5.4, 4.2, pal, rim=shade(pal["dark"], 0.85))
    for (x, y) in ((6, 7), (10, 8), (8, 11), (11, 10)):
        c.set(x, y, shade(pal["lo"], 0.9))
    if baked:
        for x in range(4, 12):
            if c.get(x, 6)[3]:
                c.set(x, 6, pal["hi"])
        c.set(7, 5, pal["dark"])
    if poison:
        for (x, y) in ((6, 6), (9, 9), (7, 10), (10, 7)):
            c.set(x, y, hx("#6FA83C"))
    return c


def _pie() -> Canvas:
    c = Canvas(16, 16)
    pal = FOOD["bread"]
    fruit = hx("#E07A24")
    _ellipse(c, 8, 9.4, 6.6, 4.4, pal, rim=shade(pal["dark"], 0.85))
    for y in range(6, 10):
        for x in range(3, 13):
            if c.get(x, y)[3]:
                c.set(x, y, mix(fruit, pal["mid"], (y - 6) / 5))
    # lattice
    for i in range(3):
        x = 4 + i * 4
        for y in range(5, 12):
            if c.get(x, y)[3]:
                c.set(x, y, pal["hi"])
    for i in range(2):
        y = 7 + i * 3
        for x in range(3, 13):
            if c.get(x, y)[3]:
                c.set(x, y, pal["hi"])
    return c


def _melon_slice() -> Canvas:
    c = Canvas(16, 16)
    flesh = hx("#E8493C")
    flesh_hi = hx("#F57365")
    inner_rind = hx("#DCE8B0")
    rind = hx("#4C8A2E")
    rind_hi = hx("#6DAA3F")
    for y in range(16):
        for x in range(16):
            d = math.hypot(x + 0.5 - 7.5, y + 0.5 - 14.2)
            if d > 9.2 or y > 14:
                continue
            if d > 8.2:
                c.set(x, y, rind)
            elif d > 7.0:
                c.set(x, y, inner_rind)
            elif d > 6.6:
                c.set(x, y, flesh_hi if (x + y) % 2 else flesh)
            else:
                lit = 1 - d / 6.6
                c.set(x, y, mix(flesh, flesh_hi, lit * 0.7))
    for (x, y) in ((5, 7), (8, 5), (10, 8), (7, 10), (4, 10)):
        c.set(x, y, hx("#2A2A2A"))
        c.set(x, y - 1, hx("#3A3A3A"))
    for x in range(16):
        if c.get(x, 14)[3]:
            c.set(x, 14, rind_hi if x % 3 else rind)
    c.outline(shade(rind, 0.7))
    return c


def _berries(glow: bool) -> Canvas:
    c = Canvas(16, 16)
    berry = hx("#C8303C") if not glow else hx("#F2A03C")
    hi = mix(berry, (255, 255, 255, 255), 0.35)
    lo = shade(berry, 0.72)
    for (cx, cy, r) in ((6, 8, 2.4), (10, 7, 2.2), (8, 12, 2.2)):
        for y in range(16):
            for x in range(16):
                if math.hypot(x + 0.5 - cx, y + 0.5 - cy) <= r:
                    c.set(x, y, hi if (x + y) % 4 == 0 else berry)
                    if math.hypot(x + 0.5 - cx, y + 0.5 - cy) > r - 0.8:
                        c.set(x, y, lo)
    for (x, y) in ((6, 3), (7, 2), (9, 2), (10, 3)):
        c.set(x, y, FOOD["leaf"]["mid"])
    return c


def _kelp() -> Canvas:
    c = Canvas(16, 16)
    pal = FOOD["kelp"]
    for i, x0 in enumerate((4, 8, 11)):
        length = 10 - i
        for y in range(16 - length, 16):
            c.set(x0, y, pal["mid"] if (y + i) % 3 else pal["hi"])
            c.set(x0 + 1, y, pal["lo"])
    return c


def _chorus() -> Canvas:
    c = Canvas(16, 16)
    pal = FOOD["chorus"]
    _ellipse(c, 8, 8.5, 5.2, 5.0, pal, rim=shade(pal["dark"], 0.85))
    # bumps
    for (x, y, col) in ((6, 6, "hi"), (10, 7, "lo"), (7, 10, "lo"), (10, 11, "hi"), (5, 9, "lo")):
        c.set(x, y, pal[col])
    c.set(6, 5, mix(pal["hi"], (255, 255, 255, 255), 0.4))
    return c


# ---------------------------------------------------------------------------
# Registration

def _animated(base: Canvas, sparkle: bool = False, sparkle_colour: RGBA | None = None):
    def draw(c: Canvas, t: float) -> None:
        c.im = base.im.copy()
        c.px = c.im.load()
        sheen_all(c, t, strength=0.26, width=2.6)
        if sparkle and sparkle_colour is not None:
            a = pulse(t, 0.2)
            pts = [(x, y) for y in range(c.h) for x in range(c.w)
                   if c.get(x, y) in (hx("#FFD54A"), hx("#F7D53C"), hx("#F6DE55"))]
            for (x, y) in pts[:4]:
                c.blend(x, y, sparkle_colour, 0.5 * a)
    return draw


def register_food() -> None:
    apple = _apple(FOOD["apple"])
    add("apple", _animated(apple), category="item")
    add("golden_apple", _animated(_apple(FOOD["gold_apple"]), True, (255, 255, 255, 255)),
        category="item")
    add("enchanted_golden_apple",
        _animated(_apple(FOOD["gold_apple"], enchanted=True), True, (232, 210, 255, 255)),
        category="item")

    steak = _meat(FOOD["steak"], FOOD["fat"])
    add("cooked_beef", _animated(steak), category="item")
    add("beef", _animated(_meat(FOOD["pork"], FOOD["fat"], cut="chop")), category="item")
    add("cooked_porkchop", _animated(_meat(FOOD["steak"], FOOD["fat"], cut="chop")), category="item")
    add("porkchop", _animated(_meat(FOOD["pork"], None, cut="chop")), category="item")
    add("chicken", _animated(_meat(FOOD["chicken"], None, cut="drumstick")), category="item")
    add("cooked_chicken", _animated(_meat(FOOD["chicken"], None, cut="drumstick")), category="item")
    add("mutton", _animated(_meat(FOOD["mutton"], None, cut="chop")), category="item")
    add("cooked_mutton", _animated(_meat(FOOD["steak"], FOOD["fat"], cut="chop")), category="item")
    add("cod", _animated(_meat(FOOD["fish"], None, cut="fish")), category="item")
    add("cooked_cod", _animated(_meat(FOOD["bread"], None, cut="fish")), category="item")
    add("salmon", _animated(_meat(FOOD["salmon"], None, cut="fish")), category="item")
    add("cooked_salmon", _animated(_meat(FOOD["pork"], None, cut="fish")), category="item")
    add("rabbit", _animated(_meat(FOOD["pork"], None, cut="chop")), category="item")
    add("cooked_rabbit", _animated(_meat(FOOD["steak"], FOOD["fat"], cut="chop")), category="item")

    add("bread", _animated(_bread()), category="item")
    add("cookie", _animated(_cookie()), category="item")
    add("carrot", _animated(_carrot(FOOD["carrot"])), category="item")
    add("golden_carrot", _animated(_carrot(FOOD["gold_apple"], golden=True), True,
                                  (255, 255, 255, 255)), category="item")
    add("potato", _animated(_potato(FOOD["potato"])), category="item")
    add("baked_potato", _animated(_potato(FOOD["potato"], baked=True)), category="item")
    add("poisonous_potato", _animated(_potato(FOOD["potato"], poison=True)), category="item")
    add("pumpkin_pie", _animated(_pie()), category="item")
    add("melon_slice", _animated(_melon_slice()), category="item")
    add("sweet_berries", _animated(_berries(False)), category="item")
    add("glow_berries", _animated(_berries(True), True, (255, 240, 180, 255)), category="item")
    add("dried_kelp", _animated(_kelp()), category="item")
    add("chorus_fruit", _animated(_chorus()), category="item")
    add("cake", _cake(), category="item")
    add("honey_bottle", _animated(_bottle(hx("#E8A21C"), cork=True)), category="item")


def _cake() -> "draw":
    base = Canvas(16, 16)
    sponge = hx("#D9A45E")
    cream = hx("#F6F1E4")
    icing = hx("#F2F6F8")
    red = hx("#C8303C")
    for y in range(4, 14):
        for x in range(1, 15):
            base.set(x, y, sponge if y < 11 else shade(sponge, 0.88))
    base.hline(1, 14, 4, icing)
    base.hline(1, 14, 5, shade(icing, 0.9))
    for x in range(2, 14, 4):
        base.set(x, 6, cream)
    for (x, y) in ((5, 3), (10, 3), (7, 2), (12, 2)):
        base.set(x, y, red)
    base.outline(shade(sponge, 0.6))

    def draw(c: Canvas, t: float) -> None:
        c.im = base.im.copy()
        c.px = c.im.load()
        sheen_all(c, t, strength=0.22, width=2.4)
    return draw


def _bottle(liquid: RGBA, cork: bool = False) -> Canvas:
    c = Canvas(16, 16)
    glass_hi = hx("#E9F4F6", 210)
    glass_lo = hx("#B9CFD4", 200)
    # body
    for y in range(6, 15):
        for x in range(5, 12):
            c.set(x, y, liquid if (6 <= x <= 10 and 7 <= y <= 13) else glass_lo)
    for y in range(7, 14):
        for x in range(6, 11):
            c.set(x, y, liquid)
    # neck
    for y in range(2, 6):
        c.set(7, y, glass_lo)
        c.set(8, y, glass_hi)
        c.set(9, y, glass_lo)
    if cork:
        c.set(7, 1, hx("#9C6B3A"))
        c.set(8, 1, hx("#B78B52"))
    else:
        c.set(8, 1, glass_hi)
    c.set(6, 8, mix(liquid, (255, 255, 255, 255), 0.5))
    c.outline(hx("#2A3438", 170))
    return c
