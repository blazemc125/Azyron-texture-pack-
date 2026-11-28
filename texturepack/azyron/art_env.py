"""Environment textures: water, lava, fire, portals, leaves, plants, crops and sky.

Tinted textures (water, leaves, grass, vines, sugar cane, tall grass, fern) are drawn in
neutral greys on purpose: Minecraft multiplies its own biome colour on top, so this is the only
way to keep the original colours of every biome.
"""

from __future__ import annotations

import math
import random

from .canvas import Canvas, RGBA, mix, shade, hx, pulse, wave
from .palettes import DIRT, STONE
from .registry import add


def grey(v: float, a: int = 255) -> RGBA:
    v = max(0, min(255, int(v)))
    return (v, v, v, a)


# ---------------------------------------------------------------------------
# Water / lava / portal

def _water_still():
    def draw(c: Canvas, t: float) -> None:
        for y in range(16):
            for x in range(16):
                a = 2 * math.pi * ((x / 16) * 2 + (y / 16) * 1 + t)
                b = 2 * math.pi * ((x / 16) * -1 + (y / 16) * 2 + t * 1.0)
                v = 0.5 + 0.22 * math.sin(a) + 0.16 * math.sin(b + 1.7)
                v += 0.08 * math.sin(2 * math.pi * (x + y) / 8 + 4 * t)
                c.set(x, y, grey(150 + 105 * v, 132))
    return draw


def _water_flow():
    def draw(c: Canvas, t: float) -> None:
        for y in range(16):
            for x in range(16):
                a = 2 * math.pi * (y / 16 * 2 + t)
                b = 2 * math.pi * (x / 16 + t * 0.5)
                v = 0.55 + 0.3 * math.sin(a) + 0.15 * math.sin(b)
                c.set(x, y, grey(150 + 100 * v, 132))
    return draw


def _lava_still():
    def draw(c: Canvas, t: float) -> None:
        base = hx("#C4400C")
        hot = hx("#FFB43C")
        mid = hx("#E2661A")
        dark = hx("#7A2205")
        for y in range(16):
            for x in range(16):
                a = math.sin(2 * math.pi * (x / 9 + y / 13 + t))
                b = math.sin(2 * math.pi * (x / 5.5 - y / 11 - t))
                v = 0.5 + 0.3 * a + 0.2 * b
                if v > 0.72:
                    col = mix(hot, (255, 240, 190, 255), (v - 0.72) * 2.2)
                elif v > 0.5:
                    col = mix(mid, hot, (v - 0.5) * 4.5)
                elif v > 0.3:
                    col = mix(base, mid, (v - 0.3) * 5)
                else:
                    col = mix(dark, base, v * 3.3)
                c.set(x, y, col)
    return draw


def _lava_flow():
    def draw(c: Canvas, t: float) -> None:
        base = hx("#C4400C")
        hot = hx("#FFB43C")
        mid = hx("#E2661A")
        dark = hx("#7A2205")
        for y in range(16):
            for x in range(16):
                a = math.sin(2 * math.pi * (y / 7 - t * 2))
                b = math.sin(2 * math.pi * (x / 6 + t))
                v = 0.5 + 0.32 * a + 0.18 * b
                col = mix(dark, base, min(1, v * 1.6)) if v < 0.42 else mix(base, mid, (v - 0.42) * 2.2)
                if v > 0.62:
                    col = mix(mid, hot, (v - 0.62) * 3)
                c.set(x, y, col)
    return draw


def _fire(seed: int, soul: bool = False):
    rnd = random.Random(seed)
    phases = [rnd.random() for _ in range(16)]
    seeds = [rnd.random() * 10 for _ in range(16)]
    if soul:
        core = hx("#A8F4EC")
        mid = hx("#3FD7C8")
        edge = hx("#146B78")
    else:
        core = hx("#FFF3B0")
        mid = hx("#FFB43C")
        edge = hx("#D9451A")

    def draw(c: Canvas, t: float) -> None:
        # low fire: the flame never climbs past row ~7 of 16, so it never covers the view
        for x in range(16):
            h = 5.5 + 2.6 * math.sin(2 * math.pi * (t + phases[x])) \
                + 1.2 * math.sin(2 * math.pi * (2 * t + seeds[x]))
            h = max(3.0, min(8.5, h))
            for y in range(16):
                dist = 15 - y
                if dist > h:
                    continue
                f = 1.0 - dist / h
                if f > 0.72:
                    col = mix(mid, core, (f - 0.72) / 0.28)
                elif f > 0.28:
                    col = mix(edge, mid, (f - 0.28) / 0.44)
                else:
                    col = mix(edge, (60, 20, 10, 255), (0.28 - f) / 0.28)
                alpha = 255 if f > 0.25 else int(255 * (f / 0.25))
                # taper the tips so the silhouette looks like flames
                taper = 1.0 - abs((x - 7.5) / 7.5) ** 2 * (1 - f) * 0.9
                if rnd.random() < 0.0:
                    pass
                c.set(x, y, (col[0], col[1], col[2], alpha))
            # embers above the flame
            if (x * 7 + int(t * 8)) % 16 < 2:
                c.set(x, max(0, int(15 - h) - 1), (mid[0], mid[1], mid[2], 120))
    return draw


def _portal(seed: int):
    rnd = random.Random(seed)

    def draw(c: Canvas, t: float) -> None:
        for y in range(16):
            for x in range(16):
                dx, dy = x - 7.5, y - 7.5
                r = math.hypot(dx, dy)
                ang = math.atan2(dy, dx)
                v = 0.5 + 0.5 * math.sin(ang * 2 + t * 2 * math.pi + r * 0.9)
                v2 = 0.5 + 0.5 * math.sin(r * 1.7 - t * 2 * math.pi * 2)
                v = 0.62 * v + 0.38 * v2
                dark = hx("#2B0B3F")
                mid = hx("#5A1E9E")
                light = hx("#B36BFF")
                if v > 0.72:
                    col = mix(mid, light, (v - 0.72) / 0.28)
                else:
                    col = mix(dark, mid, v / 0.72)
                c.set(x, y, (col[0], col[1], col[2], 210))
    return draw


# ---------------------------------------------------------------------------
# Leaves & grass (neutral grey, biome tinted by the game)

def _leaf_blob(c: Canvas, cx: float, cy: float, r: float, tones: list[RGBA], rnd: random.Random,
               holes: float = 0.10) -> None:
    for y in range(16):
        for x in range(16):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            if dx * dx + dy * dy <= r * r:
                if rnd.random() < holes:
                    continue
                v = 0.5 + 0.5 * math.sin((x * 1.7 + y * 2.3) + rnd.random() * 0.4)
                c.set(x, y, tones[min(len(tones) - 1, int(v * len(tones)))])


def _leaves(seed: int, clusters: int, radius: float, holes: float, tones: list[RGBA]):
    rnd = random.Random(seed)
    blobs = [(rnd.uniform(1, 15), rnd.uniform(1, 15), radius * rnd.uniform(0.8, 1.15))
             for _ in range(clusters)]

    def draw(c: Canvas, t: float) -> None:
        local = random.Random(seed)
        for (cx, cy, r) in blobs:
            _leaf_blob(c, cx, cy, r, tones, local, holes)
            # wrap the blob across the tile edges
            for ox in (-16, 0, 16):
                for oy in (-16, 0, 16):
                    if ox == 0 and oy == 0:
                        continue
                    if cx + ox > -3 and cx + ox < 19 and cy + oy > -3 and cy + oy < 19:
                        _leaf_blob(c, cx + ox, cy + oy, r, tones, local, holes)
        # leaf veins
        for i in range(14):
            x, y = rnd.randrange(16), rnd.randrange(16)
            if c.get(x, y)[3]:
                c.set(x, y, tones[0])
    return draw


def _grass_top(seed: int):
    rnd = random.Random(seed)

    def draw(c: Canvas, t: float) -> None:
        field = c.noise_field(seed, scale=3.2, octaves=3)
        for y in range(16):
            for x in range(16):
                v = field[y][x]
                c.set(x, y, grey(120 + 90 * v))
        for i in range(22):
            x, y = rnd.randrange(16), rnd.randrange(16)
            c.set(x, y, grey(rnd.choice([100, 130, 200, 215])))
    return draw


def _grass_side():
    def draw(c: Canvas, t: float) -> None:
        # dirt body
        field = c.noise_field(43, scale=3.0, octaves=3)
        for y in range(16):
            for x in range(16):
                v = field[y][x]
                col = mix(DIRT["lo"], DIRT["hi"], v)
                c.set(x, y, col)
        # fixed green fringe (vanilla keeps this untinted in the side texture)
        greens = [hx("#5E9C3A"), hx("#4C8A2E"), hx("#69AA43")]
        rnd = random.Random(77)
        for x in range(16):
            depth = 2 + (1 if rnd.random() < 0.45 else 0) + (1 if rnd.random() < 0.2 else 0)
            for d in range(depth):
                c.set(x, d, rnd.choice(greens))
    return draw


def _grass_overlay():
    rnd = random.Random(88)

    def draw(c: Canvas, t: float) -> None:
        for x in range(16):
            depth = 2 + (1 if rnd.random() < 0.5 else 0) + (1 if rnd.random() < 0.25 else 0)
            for d in range(depth):
                c.set(x, d, grey(rnd.choice([150, 170, 195, 210])))
            if rnd.random() < 0.4:
                c.set(x, depth, grey(120, 180))
    return draw


def _tall_plant(seed: int, height: int, blades: int, tones: list[RGBA], spread: float = 5.0):
    rnd = random.Random(seed)
    data = []
    for _ in range(blades):
        bx = rnd.uniform(3, 13)
        h = rnd.uniform(height * 0.6, height)
        lean = rnd.uniform(-1.6, 1.6)
        data.append((bx, h, lean))

    def draw(c: Canvas, t: float) -> None:
        for (bx, h, lean) in data:
            for i in range(int(h)):
                y = 15 - i
                x = bx + lean * (i / h) ** 1.6
                v = i / h
                col = tones[0] if v > 0.7 else (tones[1] if v > 0.35 else tones[2])
                c.set(int(round(x)), y, col)
                if v > 0.5 and (i % 3 == 0):
                    c.set(int(round(x)) + 1, y, tones[2])
    return draw


def _flower(seed: int, petal: RGBA, centre: RGBA, height: int = 7, shape: str = "round"):
    rnd = random.Random(seed)

    def draw(c: Canvas, t: float) -> None:
        stem = hx("#3E7A24")
        leaf = hx("#4E8F2E")
        base_x = 8
        for y in range(16 - height, 16):
            c.set(base_x, y, stem)
        for dx, dy in ((-1, -2), (-2, -3), (-2, -4)):
            c.set(base_x + dx, 15 + dy, leaf)
        for dx, dy in ((1, -5), (2, -6), (2, -7)):
            c.set(base_x + dx, 15 + dy, leaf)
        fy = 15 - height
        if shape == "round":
            for dx, dy in ((0, -1), (-1, -1), (1, -1), (-1, 0), (1, 0), (0, 1), (-1, 1), (1, 1), (0, 0)):
                c.set(base_x + dx, fy + dy, petal)
            c.set(base_x, fy, centre)
        elif shape == "tall":
            for dx, dy in ((0, -2), (0, -1), (0, 0), (0, 1), (0, 2), (-1, -1), (1, -1), (-1, 1), (1, 1)):
                c.set(base_x + dx, fy + dy, petal)
            c.set(base_x, fy, centre)
            c.set(base_x, fy - 1, centre)
        elif shape == "spike":
            for i in range(4):
                c.set(base_x, fy - i, petal if i % 2 else centre)
                if i:
                    c.set(base_x - 1, fy - i, petal)
                    c.set(base_x + 1, fy - i, petal)
        elif shape == "daisy":
            for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2), (-1, -1), (1, -1), (-1, 1), (1, 1), (0, 0)):
                c.set(base_x + dx, fy + dy, centre if (dx == 0 and dy == 0) else petal)
            c.set(base_x, fy, centre)
    return draw


def _crop(seed: int, stage: int, fruit: RGBA | None, height: int):
    rnd = random.Random(seed + stage * 31)

    def draw(c: Canvas, t: float) -> None:
        h = max(2, int(height * (0.32 + 0.68 * stage / 7)))
        stems = [4, 8, 11]
        for sx in stems:
            jitter = rnd.choice([-1, 0, 1])
            for i in range(h):
                y = 15 - i
                x = sx + (jitter if i > h // 2 else 0)
                c.set(x, y, hx("#4E8F2E") if i % 3 else hx("#3E7A24"))
        if stage >= 6 and fruit:
            for (fx, fy) in ((5, 15 - h + 1), (9, 15 - h + 2), (11, 15 - h + 1)):
                c.set(fx, fy, fruit)
                c.set(fx + 1, fy, shade(fruit, 0.82))
    return draw


def _vine(seed: int):
    rnd = random.Random(seed)
    cols = [rnd.randrange(16) for _ in range(4)]

    def draw(c: Canvas, t: float) -> None:
        for i, x in enumerate(cols):
            length = rnd.choice([6, 9, 12, 16])
            for y in range(length):
                c.set(x, y, grey(rnd.choice([130, 150, 170])))
                if (y + i) % 4 == 0:
                    c.set(x + 1, y, grey(120))
                    c.set(x - 1, y, grey(140))
    return draw


def _lily_pad():
    def draw(c: Canvas, t: float) -> None:
        for y in range(16):
            for x in range(16):
                dx, dy = x - 7.5, y - 7.5
                r = math.hypot(dx, dy)
                if r <= 6.6 and not (x > 8 and abs(dy) < 1.6 and r > 4):
                    v = 0.5 + 0.5 * math.sin(x * 1.3 + y * 0.9)
                    c.set(x, y, grey(130 + 55 * v))
        # notch
        for y in range(7, 10):
            c.set(12, y, (0, 0, 0, 0))
    return draw


def _sugar_cane(seed: int):
    rnd = random.Random(seed)

    def draw(c: Canvas, t: float) -> None:
        for x0 in (5, 9):
            for y in range(16):
                c.set(x0, y, grey(rnd.choice([150, 170, 185])))
                c.set(x0 + 1, y, grey(rnd.choice([120, 140])))
            for y in range(2, 16, 5):
                c.set(x0 + 2, y, grey(190))
                c.set(x0 - 1, y + 2, grey(200))
    return draw


# ---------------------------------------------------------------------------
# Sky & weather

def _sun():
    def draw(c: Canvas, t: float) -> None:
        a = pulse(t)
        for y in range(32):
            for x in range(32):
                dx, dy = x - 15.5, y - 15.5
                r = math.hypot(dx, dy) / 15.5
                if r > 1.0:
                    continue
                if r < 0.55:
                    col = mix(hx("#FFF6C8"), (255, 255, 255, 255), 1 - r / 0.55 * 0.5)
                else:
                    col = mix(hx("#FFE97A"), hx("#FFF6C8"), (1 - r) / 0.45)
                alpha = int(255 * min(1.0, (1.05 - r) * 4.5))
                c.set(x, y, (col[0], col[1], col[2], alpha))
        for i in range(8):
            ang = i * math.pi / 4 + 0.2
            for k in range(2):
                rr = 12.5 + k * 1.6 + a * 0.8
                c.blend(int(15.5 + math.cos(ang) * rr), int(15.5 + math.sin(ang) * rr),
                        (255, 250, 210, 120))
    return draw


def _moon_phases():
    def draw(c: Canvas, t: float) -> None:
        for phase in range(8):
            ox = (phase % 4) * 32
            oy = (phase // 4) * 32
            # phase 0 = full, 4 = new
            fullness = abs(math.cos(phase * math.pi / 4))
            for y in range(32):
                for x in range(32):
                    dx, dy = x - 15.5, y - 15.5
                    r = math.hypot(dx, dy)
                    if r > 15.2:
                        continue
                    # crescent mask
                    shift = (1 - fullness) * 22
                    if math.hypot(dx + shift, dy) < 15.0 and fullness < 0.98:
                        continue
                    base = mix(hx("#DCDCE4"), hx("#F6F6FA"), 1 - r / 15.2)
                    if phase == 4:
                        continue
                    c.set(ox + x, oy + y, base)
                    if (x * 7 + y * 3) % 37 == 0:
                        c.set(ox + x, oy + y, hx("#B7B7C4"))
    return draw


def _rain():
    def draw(c: Canvas, t: float) -> None:
        for y in range(64):
            for x in range(64):
                c.set(x, y, (0, 0, 0, 0))
        rnd = random.Random(9)
        for _ in range(90):
            x, y = rnd.randrange(64), rnd.randrange(64)
            for k in range(rnd.choice([2, 3])):
                c.set(x, (y + k) % 64, (200, 215, 235, rnd.choice([90, 130, 170])))
    return draw


def _snow():
    def draw(c: Canvas, t: float) -> None:
        rnd = random.Random(19)
        for _ in range(46):
            x, y = rnd.randrange(64), rnd.randrange(64)
            c.set(x, y, (255, 255, 255, 220))
            if rnd.random() < 0.5:
                c.set((x + 1) % 64, y, (240, 246, 255, 150))
                c.set(x, (y + 1) % 64, (240, 246, 255, 150))
    return draw


# ---------------------------------------------------------------------------
# Registration

def register_environment() -> None:
    add("water_still", _water_still(), frames=16, frametime=2, category="block")
    add("water_flow", _water_flow(), frames=16, frametime=2, category="block")
    add("water_overlay", _water_overlay(), frames=1, category="misc",
        java_path="assets/minecraft/textures/misc/water_overlay.png", bedrock_anim=False)
    add("lava_still", _lava_still(), frames=20, frametime=3, category="block", atlas="lava_still")
    add("lava_flow", _lava_flow(), frames=20, frametime=3, category="block", atlas="lava_flow")
    add("fire_0", _fire(31), frames=24, frametime=1, category="block", atlas="fire_0")
    add("fire_1", _fire(57), frames=24, frametime=1, category="block", atlas="fire_1")
    add("soul_fire_0", _fire(63, soul=True), frames=24, frametime=1, category="block", atlas="soul_fire_0")
    add("soul_fire_1", _fire(71, soul=True), frames=24, frametime=1, category="block", atlas="soul_fire_1")
    add("nether_portal", _portal(3), frames=32, frametime=2, category="block", atlas="portal")
    add("end_portal", _portal(5), frames=32, frametime=3, category="block", bedrock_anim=False)

    tones = [grey(190), grey(160), grey(130), grey(105)]
    leaf_sets = {
        "oak_leaves": (11, 9, 3.6, 0.10),
        "spruce_leaves": (12, 11, 3.0, 0.16),
        "birch_leaves": (13, 8, 3.8, 0.22),
        "jungle_leaves": (14, 12, 3.4, 0.06),
        "acacia_leaves": (15, 8, 4.0, 0.14),
        "dark_oak_leaves": (16, 12, 3.6, 0.05),
        "mangrove_leaves": (17, 10, 3.4, 0.12),
    }
    for key, (seed, clusters, radius, holes) in leaf_sets.items():
        add(key, _leaves(seed, clusters, radius, holes, tones), frames=1, category="block")

    add("grass_block_top", _grass_top(23), frames=1, category="block")
    add("grass_block_side", _grass_side(), frames=1, category="block")
    add("grass_block_side_overlay", _grass_overlay(), frames=1, category="block")
    add("tall_grass", _tall_plant(24, 12, 5, [grey(200), grey(170), grey(140)]), frames=1, category="block")
    add("fern", _tall_plant(25, 11, 4, [grey(180), grey(150), grey(125)]), frames=1, category="block")
    add("sugar_cane", _sugar_cane(26), frames=1, category="block")
    add("vine", _vine(27), frames=1, category="block")
    add("lily_pad", _lily_pad(), frames=1, category="block")

    flowers = {
        "dandelion": (31, hx("#F2D22E"), hx("#F7E96B"), "round"),
        "poppy": (32, hx("#D8342C"), hx("#2A2A2A"), "round"),
        "blue_orchid": (33, hx("#37B7E0"), hx("#8AD9F2"), "round"),
        "allium": (34, hx("#B06BD8"), hx("#D9A8F0"), "spike"),
        "oxeye_daisy": (35, hx("#F2F2F2"), hx("#F2CE3A"), "daisy"),
        "cornflower": (36, hx("#3E6BE0"), hx("#8AA8F7"), "round"),
        "lily_of_the_valley": (37, hx("#F6F6F6"), hx("#DCE8C8"), "spike"),
        "azure_bluet": (38, hx("#EDEDED"), hx("#E8C93A"), "round"),
        "red_tulip": (39, hx("#D8342C"), hx("#F2D22E"), "tall"),
        "orange_tulip": (40, hx("#E07A24"), hx("#F2D22E"), "tall"),
        "white_tulip": (41, hx("#F2F2F2"), hx("#F2D22E"), "tall"),
        "pink_tulip": (42, hx("#EA9AC2"), hx("#F2D22E"), "tall"),
    }
    for name, (seed, petal, centre, shape) in flowers.items():
        add(name, _flower(seed, petal, centre, height=7 if shape != "tall" else 8, shape=shape),
            frames=8, frametime=4, category="block", bedrock_path=f"textures/blocks/{name}.png")

    for stage in range(8):
        add(f"wheat_stage{stage}", _crop(51, stage, hx("#D9B23C"), 13), frames=1, category="block")
    for stage in range(4):
        add(f"carrots_stage{stage}", _crop(61, stage + 4, hx("#DD7F22"), 11), frames=1, category="block")
        add(f"potatoes_stage{stage}", _crop(71, stage + 4, hx("#C2A24F"), 11), frames=1, category="block")
        add(f"beetroots_stage{stage}", _crop(81, stage + 4, hx("#B33146"), 11), frames=1, category="block")

    add("sun", _sun(), size=(32, 32), frames=8, frametime=6, category="environment")
    add("moon_phases", _moon_phases(), size=(128, 64), frames=1, category="environment")
    add("rain", _rain(), size=(64, 64), frames=1, category="environment")
    add("snow", _snow(), size=(64, 64), frames=1, category="environment")


def _water_overlay():
    def draw(c: Canvas, t: float) -> None:
        for y in range(16):
            for x in range(16):
                c.set(x, y, (150, 205, 235, 26))
    return draw
