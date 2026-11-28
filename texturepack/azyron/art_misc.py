"""Weapons, tools-in-hand props, gems, bottles and the 3D mace texture."""

from __future__ import annotations

import math
import random

from .canvas import Canvas, RGBA, mix, shade, hx, pulse, wave
from .palettes import MATERIALS, WOOD
from .registry import add
from .sdf import Capsule, Disc, render as sdf_render, metal_tones, wood_tones

BASE: dict[str, Canvas] = {}


def _base(key: str, build) -> Canvas:
    if key not in BASE:
        BASE[key] = build()
    return BASE[key].copy()


def orb(c: Canvas, cx: float, cy: float, r: float, pal: dict[str, RGBA], swirl: bool = False) -> None:
    for y in range(c.h):
        for x in range(c.w):
            dx = x + 0.5 - cx
            dy = y + 0.5 - cy
            d = math.hypot(dx, dy)
            if d > r:
                continue
            lit = -(dx * -0.5 + dy * -0.6) / r
            if swirl:
                ang = math.atan2(dy, dx)
                lit += 0.35 * math.sin(ang * 2 + d * 1.4)
            if lit > 0.5:
                col = pal["hi"]
            elif lit > -0.25:
                col = pal["mid"]
            else:
                col = pal["lo"]
            if d > r - 0.9:
                col = shade(col, 0.86)
            c.set(x, y, col)
    c.outline(shade(pal["dark"], 0.9))


def gem(c: Canvas, offsets, pal: dict[str, RGBA], cx: int = 8, cy: int = 8) -> None:
    rows = {
        0: [(-1, 0), (0, 0), (1, 0)],
        1: [(-2, 1), (-1, 1), (0, 1), (1, 1), (2, 1)],
        2: [(-2, 2), (-1, 2), (0, 2), (1, 2), (2, 2)],
        3: [(-1, 3), (0, 3), (1, 3)],
        4: [(0, 4)],
    }
    for r, cells in rows.items():
        for (dx, dy) in cells:
            x, y = cx + dx, cy - 2 + r
            col = pal["mid"]
            if dx < 0 and r < 3:
                col = pal["hi"]
            if dx > 0 and r >= 2:
                col = pal["lo"]
            c.set(x, y, col)
    c.set(cx - 1, cy - 1, mix(pal["hi"], (255, 255, 255, 255), 0.6))
    c.outline(shade(pal["dark"], 0.85))


def ingot(c: Canvas, pal: dict[str, RGBA]) -> None:
    for y in range(6, 12):
        for x in range(3, 13):
            if (y == 6 and (x < 5 or x > 11)) or (y == 11 and (x < 4 or x > 10)):
                continue
            col = pal["mid"]
            if y == 6 or x == 3:
                col = pal["hi"]
            if y == 11 or x == 12:
                col = pal["lo"]
            c.set(x, y, col)
    c.hline(5, 11, 7, mix(pal["hi"], (255, 255, 255, 255), 0.35))
    c.outline(shade(pal["dark"], 0.9))


def shard(c: Canvas, pal: dict[str, RGBA]) -> None:
    cells = [(8, 2), (7, 3), (8, 3), (9, 3), (7, 4), (8, 4), (9, 4),
             (6, 5), (7, 5), (8, 5), (9, 5), (10, 5),
             (7, 6), (8, 6), (9, 6), (8, 7), (8, 8), (9, 9), (8, 9)]
    for (x, y) in cells:
        col = pal["mid"]
        if x <= 8 and y <= 5:
            col = pal["hi"]
        if x >= 9 and y >= 5:
            col = pal["lo"]
        c.set(x, y, col)
    c.set(7, 4, mix(pal["hi"], (255, 255, 255, 255), 0.6))
    c.outline(shade(pal["dark"], 0.9))


# ---------------------------------------------------------------------------
# Weapons

def _trident_shape() -> list:
    return [
        Capsule(8.0, 5.0, 8.0, 15.0, 0.9, 0.9, "metal"),
        Capsule(8.0, 2.0, 8.0, 6.0, 1.0, 1.0, "metal"),
        Capsule(5.0, 3.0, 5.4, 7.0, 0.8, 0.8, "metal"),
        Capsule(10.8, 3.0, 10.4, 7.0, 0.8, 0.8, "metal"),
        Capsule(5.2, 3.0, 10.6, 2.4, 0.75, 0.75, "metal"),
        Capsule(5.0, 2.6, 5.0, 1.4, 0.8, 0.4, "metal"),
        Capsule(10.8, 2.6, 10.8, 1.4, 0.8, 0.4, "metal"),
        Capsule(8.0, 1.6, 8.0, 0.8, 0.85, 0.4, "metal"),
        Capsule(7.4, 11.0, 8.6, 11.0, 0.5, 0.5, "accent"),
    ]


def _trident() -> Canvas:
    c = Canvas(16, 16)
    pal = {"metal": metal_tones({"hi": hx("#9BE8DF"), "mid": hx("#4FBDB4"), "lo": hx("#2C8B85"), "dark": hx("#175B58")}),
           "accent": metal_tones({"hi": hx("#D6FFF8"), "mid": hx("#7FD8CE"), "lo": hx("#3F9E97"), "dark": hx("#175B58")})}
    sdf_render(c, _trident_shape(), pal, rim=hx("#123B3A"))
    return c


def _bow(pulling: int) -> Canvas:
    c = Canvas(16, 16)
    wood = WOOD
    # limb arc
    for i in range(13):
        t = i / 12
        ang = -math.pi / 2 + t * math.pi
        x = 6.2 + math.cos(ang) * 5.2
        y = 8 + math.sin(ang) * 6.2
        c.set(int(round(x)), int(round(y)), wood["mid"])
        c.set(int(round(x)) - 1, int(round(y)), wood["hi"])
        c.set(int(round(x)) + 1, int(round(y)), wood["lo"])
    # grip
    for y in range(6, 11):
        c.set(11, y, shade(wood["dark"], 0.9))
        c.set(12, y, wood["mid"])
    # string
    if pulling == 0:
        for y in range(2, 15):
            if c.get(12, y)[3] == 0:
                c.set(12, y, hx("#E8E8E8", 220))
    else:
        pull = 2 + pulling
        c.line(12, 2, 12 - pull, 8, hx("#E8E8E8", 220))
        c.line(12, 14, 12 - pull, 8, hx("#E8E8E8", 220))
    # arrow when drawn
    if pulling:
        pull = 2 + pulling
        c.line(12 - pull + 1, 8, 14, 8, hx("#8A6B42"))
        c.set(14, 8, hx("#D8D8D8"))
        c.set(15, 8, hx("#EFEFEF"))
    c.outline(hx("#2A1F14", 190))
    return c


def _crossbow(loaded: bool, pulling: int) -> Canvas:
    c = Canvas(16, 16)
    wood = WOOD
    metal = hx("#B9B9B9")
    # stock
    for x in range(6, 14):
        c.set(x, 8, wood["mid"])
        c.set(x, 9, wood["lo"])
        c.set(x, 7, wood["hi"])
    # bow arms
    c.line(6, 4, 4, 8, metal)
    c.line(6, 12, 4, 8, metal)
    c.line(6, 4, 8, 5, metal)
    c.line(6, 12, 8, 11, metal)
    # string
    if pulling == 0:
        c.line(4, 8, 8, 8, hx("#E8E8E8"))
    else:
        c.line(4, 8, 6 + pulling, 8, hx("#E8E8E8"))
    if loaded:
        c.line(7, 8, 13, 8, hx("#8A6B42"))
        c.set(13, 8, hx("#D8D8D8"))
    c.outline(hx("#2A1F14", 190))
    return c


def _shield(pattern: bool) -> Canvas:
    """Entity texture, 64x64, painted on the shield model."""
    c = Canvas(64, 64)
    base = hx("#7A5A32")
    dark = hx("#4E3A1E")
    light = hx("#A07B45")
    for y in range(64):
        for x in range(64):
            c.set(x, y, base if (x // 4 + y // 4) % 2 else shade(base, 0.94))
    for x in range(0, 64, 8):
        c.vline(x, 0, 63, dark)
    if pattern:
        for y in range(10, 54):
            for x in range(16, 48):
                if abs(x - 32) + abs(y - 32) < 18:
                    c.set(x, y, hx("#8C3A2E"))
        for y in range(16, 48, 4):
            c.hline(18, 46, y, hx("#C05A46"))
    c.rect(0, 0, 63, 63, dark, fill=False)
    c.rect(2, 2, 61, 61, light, fill=False)
    return c


# ---------------------------------------------------------------------------
# Mace

MACE_IRON = {"hi": hx("#8E9096"), "mid": hx("#6A6C72"), "lo": hx("#4A4C52"), "dark": hx("#2E2F34")}
MACE_GOLD = {"hi": hx("#F2CF62"), "mid": hx("#D3A82E"), "lo": hx("#A57E1B"), "dark": hx("#6E520D")}


def mace_texture() -> Canvas:
    """32x32 atlas for the 3D model: head top, head side, haft, studs, pommel."""
    c = Canvas(32, 32, hx("#202126"))
    rnd = random.Random(4)

    def plate(x0, y0, w, h, pal, seed):
        r = random.Random(seed)
        for y in range(h):
            for x in range(w):
                v = 0.5 + 0.5 * math.sin((x + seed) * 1.3 + y * 2.1)
                col = mix(pal["mid"], pal["hi"], v)
                if x == 0 or y == 0:
                    col = pal["hi"]
                if x == w - 1 or y == h - 1:
                    col = pal["lo"]
                c.set(x0 + x, y0 + y, col)
        for _ in range(3):
            c.set(x0 + r.randrange(1, w - 1), y0 + r.randrange(1, h - 1), pal["dark"])

    # head top (0,0)-(7,7)
    plate(0, 0, 8, 8, MACE_GOLD, 3)
    for i in range(8):
        c.set(i, i, hx("#8A6A12"))
        c.set(7 - i, i, hx("#8A6A12"))
    c.set(3, 3, hx("#FFF0A0"))
    c.set(4, 4, hx("#FFF0A0"))
    # head bottom (8,0)-(15,7): dark underside
    plate(8, 0, 8, 8, MACE_IRON, 7)
    # head side (16,0)-(23,7): banded plates with rivets
    plate(16, 0, 8, 8, MACE_IRON, 11)
    for y in range(0, 8, 3):
        c.hline(16, 23, y, MACE_IRON["dark"])
    for (x, y) in ((18, 2), (21, 2), (18, 5), (21, 5)):
        c.set(x, y, MACE_IRON["hi"])
    # haft (24,0)-(29,7) vertical wood grain
    for y in range(0, 8):
        for x in range(24, 30):
            col = WOOD["mid"] if (x + y) % 3 else WOOD["lo"]
            c.set(x, y, col)
    c.vline(25, 0, 7, WOOD["hi"])
    c.vline(28, 0, 7, WOOD["dark"])
    # studs (0,8)-(7,15)
    plate(0, 8, 8, 8, MACE_GOLD, 13)
    for (x, y) in ((2, 10), (5, 10), (2, 13), (5, 13)):
        c.set(x, y, hx("#FFF0A0"))
    # pommel (8,8)-(15,15)
    plate(8, 8, 8, 8, MACE_IRON, 17)
    c.rect(9, 9, 14, 14, MACE_IRON["dark"], fill=False)
    # wrap (16,8)-(23,15) leather grip
    for y in range(8, 16):
        for x in range(16, 24):
            c.set(x, y, hx("#4E3A22") if (x + y // 2) % 2 else hx("#3A2B18"))
    return c


def mace_icon() -> Canvas:
    """2D inventory icon for editions that render items flat (Bedrock)."""
    c = Canvas(16, 16)
    head = MACE_IRON
    gold = MACE_GOLD
    # haft diagonal from bottom-left to head
    for i in range(9):
        x, y = 3 + i, 13 - i
        c.set(x, y, WOOD["mid"])
        c.set(x + 1, y, WOOD["lo"])
        c.set(x, y - 1, WOOD["hi"])
    c.set(2, 14, gold["mid"])
    c.set(3, 14, gold["lo"])
    # head: chunky block up-right
    for y in range(1, 8):
        for x in range(6, 14):
            if abs(x - 10) + abs(y - 4) > 5:
                continue
            col = head["mid"]
            if x <= 8 and y <= 4:
                col = head["hi"]
            if x >= 12 or y >= 6:
                col = head["lo"]
            c.set(x, y, col)
    for (x, y) in ((7, 2), (10, 2), (12, 4), (8, 6)):
        c.set(x, y, gold["hi"])
    c.set(9, 3, hx("#FFF0A0"))
    c.outline(hx("#171819"))
    return c


# ---------------------------------------------------------------------------
# Registration

def register_misc() -> None:
    pearl = {"hi": hx("#3FD9B4"), "mid": hx("#1C9E8C"), "lo": hx("#116B63"), "dark": hx("#0A3F3C")}

    def pearl_draw(t: float):
        def draw(c: Canvas, tt: float) -> None:
            orb(c, 8, 8.2, 5.6, pearl, swirl=True)
            a = pulse(tt, 0.1)
            for (x, y) in ((6, 5), (10, 10)):
                c.blend(x, y, (200, 255, 240, 255), 0.35 + 0.45 * a)
            # inner swirl rotates slowly
            ang = 2 * math.pi * tt
            for i in range(9):
                aa = ang + i * 0.55
                x = int(round(8 + math.cos(aa) * (1.2 + i * 0.35)))
                y = int(round(8 + math.sin(aa) * (1.2 + i * 0.35)))
                if c.get(x, y)[3]:
                    c.blend(x, y, pearl["hi"], 0.45)
        return draw

    add("ender_pearl", pearl_draw(0.0), frames=16, frametime=2)

    def eye(c: Canvas, t: float) -> None:
        orb(c, 8, 8.2, 5.6, pearl, swirl=True)
        for y in range(5, 12):
            for x in range(6, 11):
                c.set(x, y, hx("#7FE3C8"))
        for y in range(6, 11):
            c.set(8, y, hx("#123B36"))
        c.set(8, 8, hx("#0A2320"))
        c.blend(6, 5, (230, 255, 248, 255), 0.5)
    add("ender_eye", eye, frames=16, frametime=3)

    def xp_bottle(c: Canvas, t: float) -> None:
        glass_hi = hx("#E9F4F6", 215)
        glass_lo = hx("#B9CFD4", 205)
        liquid = hx("#8FE04A")
        for y in range(6, 15):
            for x in range(5, 12):
                c.set(x, y, glass_lo)
        for y in range(7, 14):
            for x in range(6, 11):
                c.set(x, y, liquid)
        for y in range(3, 6):
            c.set(7, y, glass_lo)
            c.set(8, y, glass_hi)
            c.set(9, y, glass_lo)
        c.set(7, 2, hx("#9C6B3A"))
        c.set(8, 2, hx("#B78B52"))
        a = pulse(t, 0.0)
        for i, (x, y) in enumerate(((7, 12), (9, 10), (8, 8))):
            if a > 0.3 + i * 0.15:
                c.set(x, y, mix(liquid, (240, 255, 200, 255), 0.7))
        c.set(6, 8, mix(liquid, (255, 255, 255, 255), 0.55))
        c.outline(hx("#2A3438", 175))
    add("experience_bottle", xp_bottle, frames=12, frametime=3)

    add("bow", _static(_bow(0)), frames=8, frametime=4)
    for i in range(3):
        add(f"bow_pulling_{i}", _static(_bow(i + 1)), frames=8, frametime=4)
    add("crossbow_standby", _static(_crossbow(False, 0)), frames=8, frametime=4)
    for i in range(3):
        add(f"crossbow_pulling_{i}", _static(_crossbow(False, i + 1)), frames=8, frametime=3)
    add("crossbow_arrow", _static(_crossbow(True, 0)), frames=8, frametime=4)
    add("arrow", _static(_arrow(False)), frames=6, frametime=4)
    add("spectral_arrow", _static(_arrow(True)), frames=8, frametime=3)
    add("tipped_arrow_head", _static(_tipped_head()), frames=6, frametime=4)
    add("tipped_arrow_base", _static(_tipped_base()), frames=6, frametime=4)
    add("trident", _static(_trident()), frames=16, frametime=2)

    add("shield_base", _shield(False), category="item",
        java_path="assets/minecraft/textures/entity/shield_base.png",
        bedrock_path="textures/entity/shield_base.png")
    add("shield_base_nopattern", _shield(True), category="item",
        java_path="assets/minecraft/textures/entity/shield_base_nopattern.png",
        bedrock_path="textures/entity/shield_base_nopattern.png")

    add("totem_of_undying", _static(_totem()), frames=14, frametime=3)
    add("nether_star", _static(_star()), frames=16, frametime=2)
    add("end_crystal", _static(_crystal()), frames=16, frametime=2)
    add("fire_charge", _fire_charge(), frames=12, frametime=2)
    add("snowball", _static(_snowball()), frames=1)
    add("egg", _static(_egg()), frames=1)
    add("wind_charge", _static(_wind()), frames=14, frametime=2)

    add("potion", _static(_potion(False, False)), frames=10, frametime=3)
    add("splash_potion", _static(_potion(True, False)), frames=10, frametime=3)
    add("lingering_potion", _static(_potion(False, True)), frames=10, frametime=3)
    add("potion_overlay", _static(_potion_overlay()), frames=10, frametime=3)

    gems = {
        "diamond": ({"hi": hx("#A6FFF5"), "mid": hx("#5DECDE"), "lo": hx("#2FB6AC"), "dark": hx("#1B7C76")}, "gem"),
        "emerald": ({"hi": hx("#7BFFAE"), "mid": hx("#17DD62"), "lo": hx("#0FA945"), "dark": hx("#08612A")}, "gem"),
        "lapis_lazuli": ({"hi": hx("#8FB0F2"), "mid": hx("#2A56C6"), "lo": hx("#1B3B96"), "dark": hx("#10225C")}, "gem"),
        "amethyst_shard": ({"hi": hx("#E6CBF6"), "mid": hx("#B183D4"), "lo": hx("#8A5DB0"), "dark": hx("#5A3A7A")}, "shard"),
        "echo_shard": ({"hi": hx("#5AA6C0"), "mid": hx("#2E6E8A"), "lo": hx("#1E4A60"), "dark": hx("#12303E")}, "shard"),
        "quartz": ({"hi": hx("#FFFFFF"), "mid": hx("#EDE6DC"), "lo": hx("#C9BFB1"), "dark": hx("#8C8378")}, "gem"),
        "prismarine_shard": ({"hi": hx("#B6EEE0"), "mid": hx("#6FBBA6"), "lo": hx("#4C8F7E"), "dark": hx("#2E5B50")}, "shard"),
        "prismarine_crystals": ({"hi": hx("#D6FFF5"), "mid": hx("#8FD3C0"), "lo": hx("#5E9E8E"), "dark": hx("#37655B")}, "shard"),
    }
    for name, (pal, kind) in gems.items():
        add(name, _static(_gem_sprite(pal, kind)), frames=10, frametime=4)

    ingots = {
        "iron_ingot": hx("#D8D8D8"),
        "gold_ingot": hx("#F7D53C"),
        "copper_ingot": hx("#E77C56"),
        "netherite_ingot": hx("#54413C"),
        "netherite_scrap": hx("#6B4A3A"),
    }
    for name, col in ingots.items():
        add(name, _static(_ingot_sprite(col)), frames=10, frametime=4)

    add("blaze_rod", _static(_rod()), frames=12, frametime=2)
    add("blaze_powder", _static(_powder(hx("#F2A03C"))), frames=12, frametime=3)
    add("glowstone_dust", _static(_powder(hx("#E8C56A"))), frames=10, frametime=3)
    add("redstone", _static(_powder(hx("#E01F1F"))), frames=10, frametime=3)
    add("gunpowder", _static(_powder(hx("#8A8A8A"))), frames=8, frametime=4)
    add("ghast_tear", _static(_tear()), frames=12, frametime=3)
    add("slime_ball", _static(_slime()), frames=10, frametime=4)
    add("heart_of_the_sea", _static(_heart_of_sea()), frames=14, frametime=3)
    add("mace", mace_model_texture(), size=(32, 32), frames=8, frametime=3,
        notes="32x32 UV atlas for the 3D model", bedrock_skip=True)
    add("mace_icon", _static(mace_icon()), frames=8, frametime=3, java_skip=True,
        bedrock_path="textures/items/mace.png")


def mace_model_texture():
    """Animated 32x32 atlas for the 3D mace model."""
    atlas = mace_texture()

    def draw(c: Canvas, t: float) -> None:
        c.im = atlas.im.copy()
        c.px = c.im.load()
        a = pulse(t, 0.15)
        # a slow highlight wander over the gold head, no colour shift
        for (x, y) in ((3, 3), (5, 2), (2, 5), (5, 5)):
            c.blend(x, y, (255, 245, 200, 255), 0.15 + 0.45 * a)
        c.blend(1, 10, (255, 245, 200, 255), 0.2 + 0.5 * pulse(t, 0.5))
        c.blend(5, 12, (255, 245, 200, 255), 0.2 + 0.5 * pulse(t, 0.75))
    return draw


def _static(built: Canvas, strength: float = 0.2):
    def draw(c: Canvas, t: float) -> None:
        c.im = built.im.copy()
        c.px = c.im.load()
        pts = [(x, y) for y in range(c.h) for x in range(c.w) if c.get(x, y)[3] > 0]
        if not pts:
            return
        pts.sort(key=lambda p: p[0] + p[1])
        span = len(pts) + 12
        pos = t * span - 6
        for i, (x, y) in enumerate(pts):
            d = abs(i - pos)
            if d < 3:
                c.blend(x, y, (255, 255, 255, 255), strength * (1 - d / 3))
    return draw


def _arrow(spectral: bool) -> Canvas:
    c = Canvas(16, 16)
    shaft = hx("#8A6B42")
    head = hx("#D8D8D8") if not spectral else hx("#F2D22E")
    for i in range(10):
        c.set(3 + i, 13 - i, shaft)
        c.set(4 + i, 13 - i, shade(shaft, 0.85))
    # head
    for (dx, dy) in ((10, -10), (11, -10), (11, -11), (12, -11)):
        c.set(3 + dx, 13 + dy, head)
    c.set(14, 1, mix(head, (255, 255, 255, 255), 0.5))
    # fletching
    for (x, y) in ((2, 12), (1, 12), (2, 13), (1, 13), (3, 14), (2, 14), (1, 14)):
        c.set(x, y, hx("#F2F2F2") if not spectral else hx("#F7E98A"))
    c.outline(hx("#241C16", 180))
    return c


def _tipped_head() -> Canvas:
    c = Canvas(16, 16)
    for (x, y) in ((13, 1), (14, 1), (14, 2), (15, 2), (13, 2), (12, 3)):
        c.set(x, y, hx("#C9A0E8"))
    return c


def _tipped_base() -> Canvas:
    c = Canvas(16, 16)
    shaft = hx("#8A6B42")
    for i in range(10):
        c.set(3 + i, 13 - i, shaft)
    for (x, y) in ((2, 12), (1, 12), (2, 13), (1, 13), (3, 14), (2, 14), (1, 14)):
        c.set(x, y, hx("#F2F2F2"))
    return c


def _totem() -> Canvas:
    c = Canvas(16, 16)
    gold = {"hi": hx("#F7E08A"), "mid": hx("#D9B845"), "lo": hx("#A88A22"), "dark": hx("#6E5A12")}
    body = [(7, 2), (8, 2), (6, 3), (7, 3), (8, 3), (9, 3), (6, 4), (7, 4), (8, 4), (9, 4),
            (5, 5), (6, 5), (7, 5), (8, 5), (9, 5), (10, 5),
            (5, 6), (6, 6), (7, 6), (8, 6), (9, 6), (10, 6),
            (6, 7), (7, 7), (8, 7), (9, 7),
            (6, 8), (7, 8), (8, 8), (9, 8),
            (5, 9), (6, 9), (7, 9), (8, 9), (9, 9), (10, 9),
            (5, 10), (6, 10), (7, 10), (8, 10), (9, 10), (10, 10),
            (6, 11), (7, 11), (8, 11), (9, 11),
            (6, 12), (7, 12), (8, 12), (9, 12)]
    for (x, y) in body:
        c.set(x, y, gold["mid"])
    for (x, y) in ((7, 3), (8, 3), (6, 5), (7, 5), (5, 6)):
        c.set(x, y, gold["hi"])
    for (x, y) in ((9, 11), (8, 12), (10, 9)):
        c.set(x, y, gold["lo"])
    # arms
    for (x, y) in ((4, 7), (4, 8), (11, 7), (11, 8), (4, 9), (11, 9)):
        c.set(x, y, gold["lo"])
    # gem
    for (x, y) in ((7, 6), (8, 6), (7, 7), (8, 7)):
        c.set(x, y, hx("#3FD9B4"))
    c.set(7, 5, hx("#A8FFE8"))
    c.outline(gold["dark"])
    return c


def _star() -> Canvas:
    c = Canvas(16, 16)
    pal = {"hi": hx("#FFF6C8"), "mid": hx("#F7E08A"), "lo": hx("#D9B845"), "dark": hx("#7A6318")}
    cells = [(8, 1), (8, 2), (7, 3), (8, 3), (9, 3), (6, 4), (7, 4), (8, 4), (9, 4), (10, 4),
             (7, 5), (8, 5), (9, 5), (5, 6), (6, 6), (7, 6), (8, 6), (9, 6), (10, 6), (11, 6),
             (5, 7), (6, 7), (7, 7), (8, 7), (9, 7), (10, 7), (11, 7),
             (5, 8), (6, 8), (7, 8), (8, 8), (9, 8), (10, 8), (11, 8),
             (6, 9), (7, 9), (8, 9), (9, 9), (10, 9),
             (7, 10), (8, 10), (9, 10), (6, 11), (7, 11), (8, 11), (9, 11), (10, 11),
             (8, 12), (8, 13)]
    for (x, y) in cells:
        c.set(x, y, pal["mid"])
    for (x, y) in ((8, 2), (8, 3), (8, 4), (8, 5), (7, 7), (8, 7), (9, 7)):
        c.set(x, y, pal["hi"])
    c.set(8, 7, (255, 255, 255, 255))
    c.outline(pal["dark"])
    return c


def _crystal() -> Canvas:
    c = Canvas(16, 16)
    core = {"hi": hx("#FFD3F2"), "mid": hx("#E86AC0"), "lo": hx("#A83A8A"), "dark": hx("#5E1A4E")}
    glass = hx("#C8E8F0", 170)
    # glass frame
    for y in range(3, 13):
        c.set(7, y, glass)
        c.set(8, y, glass)
    for y in range(5, 11):
        c.set(6, y, glass)
        c.set(9, y, glass)
    # core beam
    for y in range(2, 14):
        c.set(8, y, core["hi"] if y % 2 else core["mid"])
    c.disc(8, 8, 2.2, core["mid"])
    c.disc(8, 8, 1.1, (255, 255, 255, 255))
    c.set(8, 1, hx("#F2F2F2"))
    c.set(7, 14, hx("#F2F2F2"))
    c.set(9, 14, hx("#F2F2F2"))
    return c


def _fire_charge() -> "callable":
    base = Canvas(16, 16)
    orb(base, 8, 8.6, 5.4, {"hi": hx("#6E6E6E"), "mid": hx("#3A3A3A"), "lo": hx("#232323"), "dark": hx("#121212")})
    for (x, y) in ((8, 1), (7, 2), (9, 2), (8, 2), (6, 3), (8, 3), (10, 3)):
        base.set(x, y, hx("#F2A03C") if (x + y) % 3 else hx("#FFD06A"))

    def draw(c: Canvas, t: float) -> None:
        c.im = base.im.copy()
        c.px = c.im.load()
        a = pulse(t)
        for (x, y) in ((8, 1), (7, 2), (9, 2)):
            c.blend(x, y, (255, 210, 120, 255), 0.4 + 0.5 * a)
    return draw


def _snowball() -> Canvas:
    c = Canvas(16, 16)
    orb(c, 8, 8.5, 5.2, {"hi": hx("#FFFFFF"), "mid": hx("#EAF2F7"), "lo": hx("#C6D6E2"), "dark": hx("#8FA3B2")})
    c.set(6, 6, hx("#FFFFFF"))
    return c


def _egg() -> Canvas:
    c = Canvas(16, 16)
    for y in range(16):
        for x in range(16):
            dx, dy = (x - 7.5) / 4.4, (y - 8.6) / 5.4
            if dx * dx + dy * dy <= 1:
                lit = -(dx * -0.4 + dy * -0.7)
                col = hx("#F7EBD2") if lit > 0.4 else (hx("#E8D6B4") if lit > -0.2 else hx("#C7B08C"))
                c.set(x, y, col)
    for (x, y) in ((7, 6), (9, 10), (6, 11)):
        c.set(x, y, hx("#C7B08C"))
    c.outline(hx("#9A8163"))
    return c


def _wind() -> Canvas:
    c = Canvas(16, 16)
    for r in (5.4, 3.4, 1.6):
        for i in range(24):
            ang = i * math.pi / 12
            x = int(round(8 + math.cos(ang) * r))
            y = int(round(8 + math.sin(ang) * r))
            c.set(x, y, hx("#CFE8F2") if r == 5.4 else hx("#A8D4E8"))
    c.disc(8, 8, 1.1, hx("#E8F6FF"))
    return c


def _potion(splash: bool, lingering: bool) -> Canvas:
    c = Canvas(16, 16)
    glass_hi = hx("#E9F4F6", 220)
    glass_lo = hx("#B9CFD4", 210)
    # bottle: liquid stays white so the game's potion colour tints it
    for y in range(6, 15):
        for x in range(5, 12):
            c.set(x, y, glass_lo)
    for y in range(7, 14):
        for x in range(6, 11):
            c.set(x, y, hx("#FBFBF8"))
    for y in range(2, 6):
        c.set(7, y, glass_lo)
        c.set(8, y, glass_hi)
        c.set(9, y, glass_lo)
    c.set(7, 1, hx("#D9D9D9"))
    c.set(8, 1, hx("#F2F2F2"))
    if splash:
        for (x, y) in ((4, 12), (3, 13), (12, 12), (13, 13), (5, 4), (11, 4)):
            c.set(x, y, hx("#D6F0FF", 200))
    if lingering:
        for (x, y) in ((4, 11), (12, 10), (6, 3), (10, 3)):
            c.set(x, y, hx("#E8D8FF", 190))
    c.set(6, 8, hx("#FFFFFF"))
    c.outline(hx("#2A3438", 180))
    return c


def _potion_overlay() -> Canvas:
    c = Canvas(16, 16)
    for y in range(7, 14):
        for x in range(6, 11):
            c.set(x, y, hx("#FFFFFF"))
    for y in range(2, 6):
        c.set(7, y, hx("#FFFFFF"))
        c.set(8, y, hx("#FFFFFF"))
        c.set(9, y, hx("#FFFFFF"))
    return c


def _gem_sprite(pal: dict[str, RGBA], kind: str) -> Canvas:
    c = Canvas(16, 16)
    if kind == "gem":
        gem(c, None, pal)
    else:
        shard(c, pal)
    return c


def _ingot_sprite(col: RGBA) -> Canvas:
    pal = {"hi": mix(col, (255, 255, 255, 255), 0.4), "mid": col,
           "lo": shade(col, 0.82), "dark": shade(col, 0.55)}
    c = Canvas(16, 16)
    ingot(c, pal)
    return c


def _rod() -> Canvas:
    c = Canvas(16, 16)
    for i in range(11):
        x, y = 3 + i, 13 - i
        c.set(x, y, hx("#F2C24A"))
        c.set(x + 1, y, hx("#C48A18"))
        c.set(x, y - 1, hx("#FFE58A"))
    c.set(2, 14, hx("#FFE58A"))
    c.outline(hx("#5E3E08", 200))
    return c


def _powder(col: RGBA) -> Canvas:
    c = Canvas(16, 16)
    rnd = random.Random(5)
    pts = [(x, y) for y in range(4, 13) for x in range(3, 13)
           if (x - 8) ** 2 / 22 + (y - 8.5) ** 2 / 14 <= 1]
    for (x, y) in pts:
        c.set(x, y, col if rnd.random() > 0.35 else shade(col, 0.8))
    for _ in range(6):
        x, y = rnd.choice(pts)
        c.set(x, y, mix(col, (255, 255, 255, 255), 0.45))
    c.outline(shade(col, 0.5))
    return c


def _tear() -> Canvas:
    c = Canvas(16, 16)
    for y in range(16):
        for x in range(16):
            dx, dy = x + 0.5 - 8, y + 0.5 - 9
            r = math.hypot(dx * 1.25, dy)
            if r <= 4.4:
                col = hx("#D6F4E8") if dx < 0 else hx("#A8D8C8")
                c.set(x, y, col)
    c.set(7, 3, hx("#CDE8DC"))
    c.set(8, 2, hx("#CDE8DC"))
    c.set(6, 7, hx("#FFFFFF"))
    c.outline(hx("#5E8A78"))
    return c


def _slime() -> Canvas:
    c = Canvas(16, 16)
    pal = {"hi": hx("#BFE88A"), "mid": hx("#8FD45A"), "lo": hx("#6AA83A"), "dark": hx("#3E6B1E")}
    orb(c, 8, 8.6, 5.4, pal)
    c.set(6, 6, hx("#E8FFCC"))
    for (x, y) in ((6, 4), (10, 12)):
        c.set(x, y, pal["lo"])
    return c


def _heart_of_sea() -> Canvas:
    c = Canvas(16, 16)
    pal = {"hi": hx("#9FF0E0"), "mid": hx("#4FD0BA"), "lo": hx("#2A9C8A"), "dark": hx("#14655A")}
    cells = []
    for y in range(16):
        for x in range(16):
            dx, dy = (x + 0.5 - 8) / 5.4, (y + 0.5 - 8) / 5.0
            if dx * dx + dy * dy <= 1:
                cells.append((x, y))
    for (x, y) in cells:
        c.set(x, y, pal["mid"])
    for (x, y) in cells:
        if c.get(x - 1, y) not in (pal["mid"],) or c.get(x, y - 1) not in (pal["mid"],):
            c.set(x, y, pal["hi"])
        if c.get(x + 1, y) not in (pal["mid"],) or c.get(x, y + 1) not in (pal["mid"],):
            c.set(x, y, pal["lo"])
    c.set(7, 6, hx("#D6FFF5"))
    c.set(6, 7, hx("#D6FFF5"))
    c.outline(pal["dark"])
    return c
