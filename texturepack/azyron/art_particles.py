"""Particles and glint.

Particles are small and crisp: PvP needs to show hits, not fill the screen.  The vanilla
particle animation is a numbered file set (flame, smoke_0..7, explosion_0..15 ...), so the
animation lives in the game and each file here is one frame.
"""

from __future__ import annotations

import math
import random

from .canvas import Canvas, RGBA, mix, shade, hx
from .registry import add


def _star(cx: float, cy: float, r: float, colour: RGBA, size: int = 8) -> Canvas:
    c = Canvas(size, size)
    for y in range(size):
        for x in range(size):
            d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
            if d <= r:
                c.set(x, y, colour if d > r * 0.45 else mix(colour, (255, 255, 255, 255), 0.6))
    return c


def _cross(size: int, arm: int, colour: RGBA, thickness: int = 1) -> Canvas:
    c = Canvas(size, size)
    mid = size // 2
    for i in range(-arm, arm + 1):
        for t in range(thickness):
            c.set(mid + i, mid + t, colour)
            c.set(mid + t, mid + i, colour)
    return c


# ---------------------------------------------------------------------------
# Critical hits: a compact 4-point spark that grows then shrinks across the set.

def _crit(index: int) -> Canvas:
    c = Canvas(8, 8)
    t = index / 8
    grow = math.sin(t * math.pi)
    arm = 1 + int(round(grow * 3))
    col = (250, 250, 245, 255)
    mid = 3
    for i in range(1, arm + 1):
        fade = max(120, int(255 * (1 - i / (arm + 1))))
        c.set(mid + i, mid, (col[0], col[1], col[2], fade))
        c.set(mid - i, mid, (col[0], col[1], col[2], fade))
        c.set(mid, mid + i, (col[0], col[1], col[2], fade))
        c.set(mid, mid - i, (col[0], col[1], col[2], fade))
    c.set(mid, mid, (255, 255, 255, 255))
    if grow > 0.6:
        for (dx, dy) in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            if 0 <= mid + dx < 8 and 0 <= mid + dy < 8:
                c.set(mid + dx, mid + dy, (255, 255, 245, 170))
    return c


# ---------------------------------------------------------------------------
# Explosion: rounded puffs, orange core to grey smoke.

def _explosion(index: int) -> Canvas:
    size = 64
    c = Canvas(size, size)
    t = index / 16
    grow = 0.35 + 0.65 * math.sin(t * math.pi) ** 0.8
    r = size * 0.46 * grow
    rnd = random.Random(31 + index)
    for y in range(size):
        for x in range(size):
            d = math.hypot(x + 0.5 - size / 2, y + 0.5 - size / 2)
            wobble = 1.0 + 0.16 * math.sin(math.atan2(y + 0.5 - size / 2, x + 0.5 - size / 2) * 5 + index)
            if d > r * wobble:
                continue
            f = 1 - d / (r * wobble)
            if f > 0.62:
                col = mix(hx("#FFD07A"), hx("#FFF4D0"), (f - 0.62) / 0.38)
            elif f > 0.3:
                col = mix(hx("#E2661A"), hx("#FFD07A"), (f - 0.3) / 0.32)
            else:
                col = mix(hx("#6E6E6E"), hx("#B0B0B0"), f / 0.3)
            alpha = int(255 * min(1.0, f * 3.2)) if index < 12 else int(255 * f * 2.4)
            c.set(x, y, (col[0], col[1], col[2], alpha))
    return c


def _sweep(index: int) -> Canvas:
    size = 32
    c = Canvas(size, size)
    t = index / 8
    radius = 6 + t * 11
    for a in range(-70, 71, 2):
        rad = math.radians(a)
        for w in (0, 1, 2):
            x = int(round(size / 2 + math.cos(rad) * (radius - w)))
            y = int(round(size / 2 + math.sin(rad) * (radius - w) * 0.72))
            alpha = max(30, int(230 * (1 - w / 3) * (1 - abs(a) / 90)))
            c.set(x, y, (255, 255, 255, alpha))
    return c


def _smoke(index: int) -> Canvas:
    size = 8
    c = Canvas(size, size)
    t = index / 8
    r = 1.6 + 1.9 * math.sin(t * math.pi)
    rnd = random.Random(41 + index)
    for y in range(size):
        for x in range(size):
            d = math.hypot(x + 0.5 - 4, y + 0.5 - 4)
            if d <= r:
                v = int(120 + 90 * (1 - d / r))
                c.set(x, y, (v, v, v, int(200 * (1 - d / (r + 0.6)))))
    return c


def _flame(soul: bool = False) -> Canvas:
    c = Canvas(8, 8)
    core = hx("#A8F4EC") if soul else hx("#FFF0A0")
    mid = hx("#3FD7C8") if soul else hx("#FFB43C")
    edge = hx("#146B78") if soul else hx("#E2661A")
    mask = [
        "...##...",
        "..####..",
        ".######.",
        "########",
        "########",
        ".######.",
        "..####..",
        "...##...",
    ]
    for y, row in enumerate(mask):
        for x, ch in enumerate(row):
            if ch != "#":
                continue
            if 2 <= y <= 4 and 2 <= x <= 5:
                col = core
            elif 1 <= y <= 5:
                col = mid
            else:
                col = edge
            c.set(x, y, col)
    return c


def _lava_drop() -> Canvas:
    c = Canvas(8, 8)
    for y in range(8):
        for x in range(8):
            d = math.hypot(x + 0.5 - 4, y + 0.5 - 4)
            if d <= 3.0:
                c.set(x, y, hx("#FFD07A") if d < 1.2 else hx("#E2661A"))
    return c


def _spell(index: int) -> Canvas:
    c = Canvas(8, 8)
    rnd = random.Random(51 + index)
    for _ in range(10):
        x, y = rnd.randrange(8), rnd.randrange(8)
        if math.hypot(x + 0.5 - 4, y + 0.5 - 4) < 3.6:
            c.set(x, y, (255, 255, 255, 235))
    return c


def _effect(index: int) -> Canvas:
    c = Canvas(8, 8)
    t = index / 8 * 2 * math.pi
    for i in range(8):
        a = t + i * math.pi / 4
        x = int(round(4 + math.cos(a) * 2.6))
        y = int(round(4 + math.sin(a) * 2.6))
        c.set(x, y, (245, 245, 255, 235))
    return c


def _spark(index: int) -> Canvas:
    c = Canvas(8, 8)
    t = index / 8
    for i in range(3):
        a = t * 2 * math.pi + i * 2.1
        x = int(round(4 + math.cos(a) * 2.8))
        y = int(round(4 + math.sin(a) * 2.8))
        c.set(x, y, (255, 250, 220, 230))
    return c


def _heart_particle() -> Canvas:
    c = Canvas(8, 8)
    for (x, y) in ((2, 2), (3, 2), (5, 2), (6, 2), (1, 3), (2, 3), (3, 3), (4, 3), (5, 3), (6, 3), (7, 3),
                   (1, 4), (2, 4), (3, 4), (4, 4), (5, 4), (6, 4), (7, 4),
                   (2, 5), (3, 5), (4, 5), (5, 5), (6, 5), (3, 6), (4, 6), (5, 6), (4, 7)):
        c.set(x, y, (232, 64, 84, 240))
    c.set(2, 3, (255, 180, 190, 255))
    return c


def _note() -> Canvas:
    c = Canvas(8, 8)
    for (x, y) in ((2, 2), (2, 3), (2, 4), (3, 1), (4, 1), (5, 2), (5, 3), (3, 5), (4, 5), (3, 6), (4, 6)):
        c.set(x, y, (255, 255, 255, 240))
    return c


def _bubble_particle() -> Canvas:
    c = Canvas(8, 8)
    for y in range(8):
        for x in range(8):
            d = math.hypot(x + 0.5 - 4, y + 0.5 - 4)
            if 1.6 < d <= 2.9:
                c.set(x, y, (200, 230, 255, 200))
    c.set(3, 2, (255, 255, 255, 230))
    return c


def _splash(index: int) -> Canvas:
    c = Canvas(8, 8)
    rnd = random.Random(61 + index)
    for _ in range(6):
        x, y = rnd.randrange(8), rnd.randrange(8)
        c.set(x, y, (190, 220, 255, 220))
    return c


def _glint() -> Canvas:
    c = _cross(8, 3, (255, 255, 255, 235), thickness=1)
    return c


def _end_rod() -> Canvas:
    c = Canvas(8, 8)
    for y in range(8):
        c.set(4, y, (240, 240, 255, 220))
        if y % 2 == 0:
            c.set(3, y, (220, 220, 240, 160))
            c.set(5, y, (220, 220, 240, 160))
    return c


def _glow() -> Canvas:
    c = Canvas(8, 8)
    for y in range(8):
        for x in range(8):
            d = math.hypot(x + 0.5 - 4, y + 0.5 - 4)
            if d <= 3.0:
                c.set(x, y, (255, 240, 180, 235 if d < 1.6 else 150))
    return c


def _enchanted_glint(size: int) -> Canvas:
    c = Canvas(size, size)
    for y in range(size):
        for x in range(size):
            v = math.sin((x + y) * 0.36) + 0.8 * math.sin((x - y) * 0.19)
            v += 0.35 * math.sin((x * 2 + y) * 0.11)
            if v > 1.35:
                c.set(x, y, (238, 228, 255, 210))
            elif v > 1.0:
                c.set(x, y, (216, 200, 255, 150))
            elif v > 0.6:
                c.set(x, y, (180, 160, 235, 90))
            elif v > 0.25:
                c.set(x, y, (150, 130, 220, 40))
    return c


# ---------------------------------------------------------------------------
# Registration

def register_particles() -> None:
    for i in range(8):
        add(f"generic_{i}", _crit(i), size=(8, 8), category="particle")
    for i in range(16):
        add(f"explosion_{i}", _explosion(i), size=(64, 64), category="particle")
    for i in range(8):
        add(f"smoke_{i}", _smoke(i), size=(8, 8), category="particle")
        add(f"spell_{i}", _spell(i), size=(8, 8), category="particle")
        add(f"effect_{i}", _effect(i), size=(8, 8), category="particle")
        add(f"spark_{i}", _spark(i), size=(8, 8), category="particle")
        add(f"sweep_{i}", _sweep(i), size=(32, 32), category="particle")
    for i in range(4):
        add(f"splash_{i}", _splash(i), size=(8, 8), category="particle")
    add("flame", _flame(), size=(8, 8), category="particle")
    add("soul_fire_flame", _flame(True), size=(8, 8), category="particle")
    add("lava", _lava_drop(), size=(8, 8), category="particle")
    add("heart", _heart_particle(), size=(8, 8), category="particle")
    add("note", _note(), size=(8, 8), category="particle")
    add("bubble", _bubble_particle(), size=(8, 8), category="particle")
    add("glint", _glint(), size=(8, 8), category="particle")
    add("end_rod", _end_rod(), size=(8, 8), category="particle")
    add("glow", _glow(), size=(8, 8), category="particle")
    add("generic", _crit(2), size=(8, 8), category="particle")

    add("enchanted_glint_item", _enchanted_glint(64), size=(64, 64), category="misc",
        java_path="assets/minecraft/textures/misc/enchanted_glint_item.png",
        bedrock_path="textures/misc/enchanted_item_glint.png", bedrock_anim=False)
    add("enchanted_glint_entity", _enchanted_glint(64), size=(64, 64), category="misc",
        java_path="assets/minecraft/textures/misc/enchanted_glint_entity.png",
        bedrock_path="textures/misc/enchanted_glint_entity.png", bedrock_anim=False)
    add("shadow", _shadow(), size=(64, 32), category="misc",
        java_path="assets/minecraft/textures/misc/shadow.png",
        bedrock_path="textures/misc/shadow.png", bedrock_anim=False)


def _shadow() -> Canvas:
    c = Canvas(64, 32)
    for y in range(32):
        for x in range(64):
            dx = (x + 0.5 - 32) / 31
            dy = (y + 0.5 - 16) / 15
            d = math.hypot(dx, dy)
            if d <= 1:
                c.set(x, y, (0, 0, 0, int(150 * (1 - d) ** 1.5)))
    return c
