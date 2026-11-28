"""Blocks: stone families, ores, wool, beds, glass, utility blocks.

All block textures tile seamlessly: every pattern is built from wrapping noise or from
positions that stay inside the 16x16 cell.
"""

from __future__ import annotations

import math
import random
import zlib

from .canvas import Canvas, RGBA, mix, shade, hx, wave, pulse
from .palettes import (
    STONE, DEEPSLATE, NETHERRACK, END_STONE, DIRT, SAND, GRAVEL, PLANKS_OAK,
    OBSIDIAN, MAGMA, GLOWSTONE, PRISMARINE, SEA_LANTERN, AMETHYST, SCULK,
    MINERALS, WOOL, wool_shades,
)
from .registry import add

SECRET = 0x5EED


def stable_seed(text: str) -> int:
    """Deterministic seed: Python's str hash is salted per process, so builds would differ."""
    return zlib.crc32(text.encode())


def ramp(colors: list[RGBA], v: float) -> RGBA:
    v = max(0.0, min(0.9999, v))
    return colors[int(v * len(colors))]


def mottled(c: Canvas, pal: dict[str, RGBA], seed: int, scale: float = 2.6, octaves: int = 3,
            contrast: float = 0.0) -> None:
    """Fill the whole canvas with seamless mottled stone-ish colouring."""
    field = c.noise_field(seed, scale=scale, octaves=octaves)
    colors = [shade(pal["mid"], 0.86 - contrast), pal["lo"], pal["mid"], pal["hi"]]
    for y in range(c.h):
        for x in range(c.w):
            v = field[y][x]
            c.set(x, y, ramp(colors, v))


def speckles(c: Canvas, seed: int, colors: list[RGBA], count: int) -> None:
    rnd = random.Random(seed)
    for _ in range(count):
        x, y = rnd.randrange(c.w), rnd.randrange(c.h)
        c.set(x, y, rnd.choice(colors))


# ---------------------------------------------------------------------------
# Plain blocks

def _stone_like(pal: dict[str, RGBA], seed: int, scale: float = 2.6, speck: int = 26):
    def build(c: Canvas, t: float = 0.0) -> None:
        mottled(c, pal, seed, scale=scale)
        speckles(c, seed + 1, [pal["hi"], pal["lo"]], speck)
    return build


def _stone_wall(pal: dict[str, RGBA], seed: int, rows: int = 4):
    """Brick-like block, used for stone bricks / cobble-ish faces."""
    def build(c: Canvas, t: float = 0.0) -> None:
        mottled(c, pal, seed, scale=2.0)
        top = pal["lo"]
        bottom = pal["hi"]
        for r in range(rows):
            y = r * (16 // rows)
            c.hline(0, 15, y, shade(top, 0.92))
            c.hline(0, 15, y + 1, mix(pal["mid"], pal["hi"], 0.25))
            offset = 0 if r % 2 == 0 else 4
            for x in range(offset, 16, 8):
                c.vline(x % 16, y, min(15, y + 16 // rows - 1), shade(pal["lo"], 0.95))
        speckles(c, seed + 7, [pal["lo"], pal["hi"]], 18)
    return build


# ---------------------------------------------------------------------------
# Ores

ORE_SITES: dict[str, list[tuple[int, int]]] = {}


def _sites(key: str, count: int) -> list[tuple[int, int]]:
    if key not in ORE_SITES:
        rnd = random.Random(SECRET ^ stable_seed(key))
        pts = []
        tries = 0
        while len(pts) < count and tries < 400:
            tries += 1
            x, y = rnd.randrange(1, 14), rnd.randrange(1, 14)
            if all(abs(x - px) + abs(y - py) > 3 for px, py in pts):
                pts.append((x, y))
        ORE_SITES[key] = pts
    return ORE_SITES[key]


def _ore_cells(key: str, count: int) -> list[list[tuple[int, int]]]:
    """Small gem clusters: a 2x2 core with one or two satellites."""
    rnd = random.Random(stable_seed(key) ^ 0xABCD)
    out = []
    for (bx, by) in _sites(key, count):
        cells = [(bx, by), (bx + 1, by), (bx, by + 1)]
        if rnd.random() < 0.75:
            cells.append((bx + 1, by + 1))
        if rnd.random() < 0.5:
            cells.append((bx + rnd.choice((2, -1)), by))
        if rnd.random() < 0.4:
            cells.append((bx, by + rnd.choice((2, -1))))
        out.append([(x % 16, y % 16) for (x, y) in cells])
    return out


def _ore(key: str, mineral: str, base: dict[str, RGBA], seed: int, count: int = 4,
         glow: bool = True):
    clusters = _ore_cells(key, count)
    m = MINERALS[mineral]

    def draw(c: Canvas, t: float) -> None:
        mottled(c, base, seed, scale=2.6)
        speckles(c, seed + 3, [base["hi"], base["lo"]], 20)
        for ci, cells in enumerate(clusters):
            for (x, y) in cells:
                c.set(x, y, m["mid"])
            # top-left highlight, bottom-right shade
            for (x, y) in cells:
                if c.get(x - 1, y - 1) not in (m["mid"],):
                    c.set(x, y, m["hi"]) if (x + y) % 3 else None
            for (x, y) in cells:
                if c.get(x + 1, y + 1) not in (m["mid"],) or (x + y) % 2:
                    c.set(x, y, m["lo"]) if (x * 3 + y) % 5 == 0 else None
            # a dark rim on the lower-right of the cluster
            for (x, y) in cells:
                if (x + 1, y + 1) not in cells:
                    if c.get(x + 1, y + 1) not in (m["mid"], m["hi"]):
                        c.set(x + 1, y, shade(c.get(x + 1, y), 0.88))
            if glow:
                phase = (ci * 0.31) % 1.0
                a = pulse(t, phase)
                if a > 0.45:
                    hx0, hy0 = max(cells, key=lambda p: p[0] + p[1])
                    c.set(hx0, hy0, mix(m["hi"], m["spark"], (a - 0.45) / 0.55))
                    if a > 0.8:
                        for (x, y) in cells[:2]:
                            c.blend(x, y, m["spark"], (a - 0.8) * 1.6)

    return draw


# ---------------------------------------------------------------------------
# Wool + beds

def _wool(color_name: str):
    col = WOOL[color_name]
    s = wool_shades(col)
    rnd = random.Random(stable_seed(color_name))

    def draw(c: Canvas, t: float) -> None:
        # woven base: alternating warp/weft
        for y in range(16):
            for x in range(16):
                if (x // 2 + y // 2) % 2 == 0:
                    c.set(x, y, s["mid"])
                else:
                    c.set(x, y, s["lo"])
                if (x + y * 3) % 11 == 0:
                    c.set(x, y, s["hi"])
                if (x * 5 + y) % 13 == 0:
                    c.set(x, y, s["dark"])
        # soft fibre streaks
        for i in range(9):
            x = rnd.randrange(16)
            y = rnd.randrange(16)
            for k in range(3):
                c.set((x + k) % 16, (y + k // 2) % 16, s["hi"] if k % 2 else s["mid"])

    return draw


def _bed(color_name: str, part: str):
    """part: head_top | head_side | foot_top | foot_side"""
    col = WOOL[color_name]
    s = wool_shades(col)
    pillow = hx("#F4F4F4")
    frame = {k: v for k, v in zip(("hi", "mid", "lo", "dark"),
                                 (hx("#C2A06A"), hx("#AE8A52"), hx("#93713D"), hx("#6E5229")))}

    def draw(c: Canvas, t: float) -> None:
        if part.endswith("top"):
            for y in range(16):
                for x in range(16):
                    c.set(x, y, s["mid"] if (x // 4 + y // 4) % 2 == 0 else s["lo"])
            # quilt line down the middle and stitching
            c.vline(7, 0, 15, s["dark"])
            for y in range(1, 16, 4):
                c.hline(0, 15, y, s["hi"])
            if part == "head_top":
                # pillow area
                for y in range(1, 6):
                    for x in range(2, 14):
                        c.set(x, y, pillow if y < 5 else shade(pillow, 0.85))
                c.rect(2, 1, 13, 5, shade(col, 0.9), fill=False)
            # wooden rail at the foot end
            if part == "foot_top":
                for y in range(12, 16):
                    for x in range(16):
                        c.set(x, y, frame["mid"] if y < 14 else frame["hi"])
                for x in range(0, 16, 4):
                    c.vline(x, 12, 15, frame["lo"])
        else:
            # blanket over the side, wooden base below
            for y in range(0, 9):
                for x in range(16):
                    c.set(x, y, s["mid"] if (x // 3) % 2 else s["lo"])
                c.hline(0, 15, y, s["hi"]) if y == 8 else None
            for x in range(0, 16, 5):
                c.vline(x, 0, 8, s["dark"])
            for y in range(9, 16):
                for x in range(16):
                    plank = frame["mid"] if (y - 9) < 4 else frame["lo"]
                    c.set(x, y, plank)
            c.hline(0, 15, 9, frame["hi"])
            c.hline(0, 15, 13, frame["dark"])
            if part == "head_side":
                for y in range(2, 6):
                    for x in range(3, 13):
                        c.set(x, y, pillow)
    return draw


# ---------------------------------------------------------------------------
# TNT / glass

TNT_RED = {"hi": hx("#E85B4A"), "mid": hx("#C63C2F"), "lo": hx("#A32B20"), "dark": hx("#7A1B14")}
TNT_WHITE = {"hi": hx("#F6F1E4"), "mid": hx("#E6DFCC"), "lo": hx("#CFC6AE")}


def _tnt(side: str):
    def draw(c: Canvas, t: float) -> None:
        red, white = TNT_RED, TNT_WHITE
        for y in range(16):
            for x in range(16):
                c.set(x, y, red["mid"] if (x * 7 + y * 3) % 9 else red["lo"])
        c.hline(0, 15, 0, red["hi"])
        c.hline(0, 15, 15, red["dark"])
        # dynamite sticks
        for x0 in range(0, 16, 5):
            c.rect(x0, 2, x0 + 3, 13, red["lo"], fill=False)
            c.vline(x0, 2, 13, red["hi"])
        if side == "side":
            c.rect(1, 5, 14, 10, white["mid"])
            c.rect(1, 5, 14, 6, white["hi"], fill=False)
            c.hline(1, 14, 5, white["hi"])
            c.hline(1, 14, 10, white["lo"])
            for x, ch in enumerate("TNT"):
                _letter(c, 4 + x * 3, 7, ch, red["dark"])
        elif side == "top":
            c.rect(6, 6, 9, 9, hx("#3A3A3A"))
            c.rect(7, 7, 8, 8, hx("#5A5A5A"))
        else:
            c.hline(0, 15, 8, red["dark"])
    return draw


_FONT = {
    "T": ["###", ".#.", ".#.", ".#."],
    "N": ["#.#", "###", "#.#", "#.#"],
}


def _letter(c: Canvas, x: int, y: int, ch: str, color: RGBA) -> None:
    rows = _FONT[ch]
    for dy, row in enumerate(rows):
        for dx, ch2 in enumerate(row):
            if ch2 == "#":
                c.set(x + dx, y + dy, color)


def _glass(pane: bool):
    def draw(c: Canvas, t: float) -> None:
        edge_hi = hx("#E8F4F4", 210)
        edge_lo = hx("#BFD6D6", 190)
        if pane:
            c.hline(0, 15, 0, edge_hi)
            c.hline(0, 15, 15, edge_lo)
            c.vline(0, 0, 15, edge_hi)
            c.vline(15, 0, 15, edge_lo)
            c.hline(0, 15, 8, hx("#DCEBEB", 120))
        else:
            c.rect(0, 0, 15, 15, edge_hi, fill=False)
            c.hline(0, 15, 15, edge_lo)
            c.vline(15, 0, 15, edge_lo)
            # corner flecks and a diagonal streak, like vanilla glass
            for (x, y) in ((1, 1), (2, 1), (1, 2), (13, 1), (14, 2), (13, 14), (14, 13), (2, 13), (1, 14)):
                c.set(x, y, edge_hi if (x + y) % 2 else edge_lo)
            for i in range(5):
                c.set(3 + i, 3 + i, hx("#EFF9F9", 150))
            for i in range(3):
                c.set(11 - i, 10 + i, hx("#EFF9F9", 110))
    return draw


# ---------------------------------------------------------------------------
# Registration

def register_blocks() -> None:
    # stone family
    add("stone", _stone_like(STONE, 11), frames=1, category="block")
    add("cobblestone", _cobblestone(), frames=1, category="block")
    add("stone_bricks", _bricks(), frames=1, category="block")
    add("deepslate", _stone_like(DEEPSLATE, 41, scale=2.2), frames=1, category="block")
    add("cobbled_deepslate", _stone_wall(DEEPSLATE, 51, rows=4), frames=1, category="block")
    add("dirt", _stone_like(DIRT, 61, scale=3.0, speck=34), frames=1, category="block")
    add("sand", _stone_like(SAND, 71, scale=3.6, speck=28), frames=1, category="block")
    add("gravel", _stone_like(GRAVEL, 81, scale=4.0, speck=48), frames=1, category="block")
    add("oak_planks", _planks(PLANKS_OAK, 91, "block"), frames=1, category="block")
    add("end_stone", _stone_like(END_STONE, 101, scale=3.0, speck=36), frames=1, category="block")
    add("netherrack", _netherrack(), frames=12, frametime=4, category="block")
    add("obsidian", _glossy(OBSIDIAN, 111), frames=16, frametime=4, category="block")
    add("crying_obsidian", _crying_obsidian(), frames=18, frametime=3, category="block")
    add("magma", _magma(), frames=20, frametime=3, category="block")
    add("glowstone", _glowing(GLOWSTONE, 121, 14), frames=14, frametime=4, category="block", atlas="glowstone")
    add("sea_lantern", _glowing(SEA_LANTERN, 131, 12), frames=12, frametime=4, category="block", atlas="sea_lantern")
    add("prismarine", _stone_like(PRISMARINE, 141, scale=2.6), frames=12, frametime=5, category="block", atlas="prismarine")
    add("amethyst_block", _glowing(AMETHYST, 151, 14), frames=14, frametime=4, category="block")
    add("sculk", _sculk(), frames=16, frametime=4, category="block", atlas="sculk")
    add("ancient_debris", _ancient_debris(), frames=14, frametime=4, category="block")
    add("bedrock", _stone_like({"hi": hx("#6A6A6A"), "mid": hx("#4A4A4A"), "lo": hx("#333333"), "dark": hx("#222222")}, 161, scale=3.4, speck=60), frames=1, category="block")
    add("glass", _glass(False), frames=1, category="block")
    add("glass_pane_top", _glass(True), frames=1, category="block")
    add("tnt_side", _tnt("side"), frames=1, category="block")
    add("tnt_top", _tnt("top"), frames=1, category="block")
    add("tnt_bottom", _tnt("bottom"), frames=1, category="block")
    add("iron_block", _metal_block(hx("#D8D8D8"), 171), frames=8, frametime=6, category="block")
    add("gold_block", _metal_block(hx("#F7D53C"), 181), frames=8, frametime=6, category="block")
    add("diamond_block", _metal_block(hx("#55E4D6"), 191), frames=8, frametime=6, category="block")
    add("emerald_block", _metal_block(hx("#17DD62"), 201), frames=8, frametime=6, category="block")
    add("netherite_block", _metal_block(hx("#54413C"), 211), frames=8, frametime=8, category="block")
    add("lapis_block", _metal_block(hx("#2A56C6"), 221), frames=8, frametime=6, category="block")
    add("redstone_block", _metal_block(hx("#E01F1F"), 231), frames=10, frametime=4, category="block")

    # ores
    ores = {
        "coal": ("coal", STONE, 4, False),
        "iron": ("iron", STONE, 4, False),
        "copper": ("copper", STONE, 4, False),
        "gold": ("gold", STONE, 4, True),
        "redstone": ("redstone", STONE, 5, True),
        "lapis": ("lapis", STONE, 5, True),
        "diamond": ("diamond", STONE, 4, True),
        "emerald": ("emerald", STONE, 3, True),
    }
    for i, (name, (mineral, base, count, glow)) in enumerate(ores.items()):
        add(f"{name}_ore", _ore(f"{name}_ore", mineral, base, 300 + i, count=count, glow=glow),
            frames=16 if glow else 1, frametime=4, category="block",
            atlas=f"{name}_ore")
        add(f"deepslate_{name}_ore",
            _ore(f"deepslate_{name}_ore", mineral, DEEPSLATE, 340 + i, count=count, glow=glow),
            frames=16 if glow else 1, frametime=4, category="block",
            atlas=f"deepslate_{name}_ore")
    add("nether_gold_ore", _ore("nether_gold_ore", "gold", NETHERRACK, 380, count=5), frames=16,
        frametime=4, category="block", atlas="nether_gold_ore")
    add("nether_quartz_ore", _ore("nether_quartz_ore", "quartz", NETHERRACK, 381, count=5), frames=16,
        frametime=4, category="block", atlas="nether_quartz_ore")

    # wool + beds (BedWars)
    for name in WOOL:
        add(f"{name}_wool", _wool(name), frames=1, category="block", bedrock_anim=False)
    for name in WOOL:
        for part in ("head_top", "head_side", "foot_top", "foot_side"):
            key = f"{name}_bed_{part}"
            add(key, _bed(name, part), frames=1, category="block", bedrock_anim=False)


def _planks(pal: dict[str, RGBA], seed: int, category: str):
    rnd = random.Random(seed)

    def draw(c: Canvas, t: float) -> None:
        for y in range(16):
            for x in range(16):
                c.set(x, y, pal["mid"])
        for row in range(4):
            y0 = row * 4
            c.hline(0, 15, y0, pal["lo"])
            c.hline(0, 15, y0 + 1, mix(pal["mid"], pal["hi"], 0.35))
            seam = (row * 7 + 3) % 16
            c.vline(seam, y0 + 1, y0 + 3, pal["lo"])
            for x in range(16):
                if (x * 3 + y0) % 11 == 0:
                    c.set(x, y0 + 2, pal["hi"])
                if (x * 5 + y0) % 13 == 0:
                    c.set(x, y0 + 3, pal["dark"])
        speckles(c, seed + 3, [pal["lo"], pal["hi"]], 14)
    return draw


def _netherrack():
    def draw(c: Canvas, t: float) -> None:
        mottled(c, NETHERRACK, 501, scale=3.4)
        speckles(c, 502, [NETHERRACK["hi"], NETHERRACK["dark"]], 60)
        # slow ember pulse in a few crevices
        a = pulse(t, 0.0) * 0.5
        for (x, y) in ((4, 5), (11, 3), (7, 12), (13, 10)):
            if a > 0.3:
                c.set(x, y, mix(NETHERRACK["hi"], hx("#B45A28"), (a - 0.3) / 0.7))
    return draw


def _glossy(pal: dict[str, RGBA], seed: int):
    def draw(c: Canvas, t: float) -> None:
        mottled(c, pal, seed, scale=2.2, contrast=0.06)
        speckles(c, seed + 1, [pal["hi"], pal["dark"]], 26)
        # faint sheen sweeping across
        pos = (wave(t) + 1) * 7.5
        for y in range(16):
            x = int(pos + y * 0.35) % 16
            c.blend(x, y, pal["hi"], 0.18)
            c.blend((x + 1) % 16, y, pal["hi"], 0.08)
    return draw


def _crying_obsidian():
    base = _glossy(OBSIDIAN, 601)
    tears = [(3, 4), (4, 5), (4, 6), (11, 3), (12, 4), (12, 5), (12, 6), (7, 10), (8, 11), (8, 12)]

    def draw(c: Canvas, t: float) -> None:
        base(c, t)
        glow = pulse(t, 0.0)
        for i, (x, y) in enumerate(tears):
            local = pulse(t, (i % 5) * 0.12)
            col = mix(hx("#7C3AC6"), hx("#C79BFF"), local)
            c.set(x, y, col)
            if y + 1 < 16:
                c.set(x, y + 1, mix(col, hx("#4A1E80"), 0.45))
    return draw


def _magma():
    def draw(c: Canvas, t: float) -> None:
        mottled(c, MAGMA, 701, scale=2.8)
        # cracks that glow and drift
        for i in range(7):
            x = (i * 5 + int(wave(t, i * 0.13) * 1.5)) % 16
            y = (i * 7) % 16
            for k in range(4):
                c.set((x + k) % 16, (y + k // 2) % 16, mix(MAGMA["hi"], MAGMA["mid"], 0.4))
                c.blend((x + k) % 16, (y + k // 2 + 1) % 16, MAGMA["lo"], 0.6)
    return draw


def _glowing(pal: dict[str, RGBA], seed: int, frames: int):
    def draw(c: Canvas, t: float) -> None:
        mottled(c, pal, seed, scale=2.4)
        speckles(c, seed + 2, [pal["hi"], pal["dark"]], 40)
        a = pulse(t)
        for i in range(6):
            x = (i * 3 + 2) % 16
            y = (i * 5 + 1) % 16
            c.blend(x, y, pal["hi"], 0.35 * a)
            c.blend((x + 1) % 16, y, pal["hi"], 0.18 * a)
    return draw


def _sculk():
    def draw(c: Canvas, t: float) -> None:
        mottled(c, SCULK, 801, scale=2.6)
        speckles(c, 802, [SCULK["hi"], SCULK["dark"]], 50)
        glow = pulse(t, 0.0)
        for i in range(4):
            x = (i * 4 + 2) % 16
            y = (i * 5 + 3) % 16
            c.blend(x, y, hx("#3FD7C8"), 0.5 * glow)
            c.blend((x + 1) % 16, y, hx("#3FD7C8"), 0.2 * glow)
    return draw


def _ancient_debris():
    def draw(c: Canvas, t: float) -> None:
        mottled(c, {"hi": hx("#6E5449"), "mid": hx("#54403A"), "lo": hx("#3E2E2A"), "dark": hx("#291E1B")}, 901, scale=2.8)
        for i in range(6):
            x = (i * 4 + 3) % 16
            y = (i * 3 + 5) % 16
            c.set(x, y, hx("#C9A227"))
            c.set(x + 1, y, hx("#E8C650"))
            c.set(x, y + 1, hx("#8A6B10"))
        a = pulse(t, 0.25)
        if a > 0.5:
            for (x, y) in ((3, 5), (11, 8)):
                c.blend(x, y, hx("#FFF3A8"), (a - 0.5) * 1.8)
    return draw


def _metal_block(color: RGBA, seed: int):
    def draw(c: Canvas, t: float) -> None:
        hi = mix(color, (255, 255, 255, 255), 0.35)
        lo = shade(color, 0.78)
        dark = shade(color, 0.62)
        for y in range(16):
            for x in range(16):
                c.set(x, y, color)
        c.rect(0, 0, 15, 15, hi, fill=False)
        c.hline(0, 15, 15, dark)
        c.vline(15, 0, 15, dark)
        # bevelled inner square
        c.rect(3, 3, 12, 12, mix(color, (255, 255, 255, 255), 0.15), fill=False)
        c.hline(3, 12, 3, hi)
        c.vline(3, 3, 12, hi)
        c.hline(3, 12, 12, lo)
        c.vline(12, 3, 12, lo)
        speckles(c, seed, [lo, hi], 10)
        a = pulse(t) * 0.35
        for y in range(4, 12):
            c.blend(4 + (y % 3), y, hi, a)
    return draw


def _cobblestone():
    """Rounded stones packed in dark mortar, tiling across the cell edges."""
    pal = STONE
    stones = [
        (3.0, 2.6, 2.9), (9.0, 2.2, 2.6), (14.0, 2.8, 2.4),
        (1.6, 8.0, 2.4), (7.4, 7.4, 3.0), (13.0, 7.6, 2.6),
        (4.4, 13.4, 2.8), (10.6, 13.2, 2.9), (15.4, 13.0, 2.2),
    ]

    def draw(c: Canvas, t: float) -> None:
        for y in range(16):
            for x in range(16):
                c.set(x, y, shade(pal["dark"], 0.85))
        for (cx, cy, r) in stones:
            for oy in (-16, 0, 16):
                for ox in (-16, 0, 16):
                    px, py = cx + ox, cy + oy
                    if px < -3 or px > 19 or py < -3 or py > 19:
                        continue
                    for y in range(c.h):
                        for x in range(c.w):
                            dx, dy = x + 0.5 - px, y + 0.5 - py
                            if (dx * dx) / (r * r) + (dy * dy) / (r * r * 0.86) <= 1.0:
                                lit = -(dx * -0.45 + dy * -0.6) / r
                                if lit > 0.45:
                                    col = pal["hi"]
                                elif lit > -0.2:
                                    col = pal["mid"]
                                else:
                                    col = pal["lo"]
                                c.set(x, y, col)
        speckles(c, 407, [pal["lo"], pal["hi"]], 16)
    return draw


def _bricks():
    """8x4 stone bricks with 1px mortar, alternating offset."""
    pal = STONE

    def draw(c: Canvas, t: float) -> None:
        mottled(c, pal, 411, scale=2.4)
        mortar = shade(pal["dark"], 0.9)
        for row in range(4):
            y0 = row * 4
            c.hline(0, 15, y0, mortar)
            c.hline(0, 15, y0 + 1, mix(pal["mid"], pal["hi"], 0.2))
            offset = 0 if row % 2 == 0 else 4
            for x in range(offset, offset + 16, 8):
                c.vline(x % 16, y0, min(15, y0 + 3), mortar)
        speckles(c, 412, [pal["lo"], pal["hi"]], 12)
    return draw
