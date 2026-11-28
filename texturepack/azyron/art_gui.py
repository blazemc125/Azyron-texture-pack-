"""GUI: transparent container screens and a clean HUD.

Container backgrounds are drawn with a transparent interior (alpha 0) so the world stays
visible behind the inventory; slots get a translucent plate + a crisp frame so items and
numbers stay readable.  Slot coordinates follow vanilla's layout pixel for pixel.
"""

from __future__ import annotations

from .canvas import Canvas, RGBA, mix, shade, hx
from .registry import add

SLOT_FILL = (18, 20, 26, 118)
SLOT_EDGE = (8, 9, 12, 200)
SLOT_INNER = (78, 84, 96, 120)
PANEL_EDGE = (12, 13, 17, 205)
PANEL_INNER = (96, 102, 116, 70)
LABEL = (150, 156, 168, 120)


def panel(c: Canvas, w: int, h: int) -> None:
    c.rect(0, 0, w - 1, h - 1, PANEL_EDGE, fill=False)
    c.rect(1, 1, w - 2, h - 2, PANEL_INNER, fill=False)


def slot(c: Canvas, x: int, y: int, fill=SLOT_FILL) -> None:
    """18x18 slot frame whose interior starts at (x, y)."""
    c.rect(x - 1, y - 1, x + 16, y + 16, fill)
    c.rect(x - 1, y - 1, x + 16, y + 16, SLOT_EDGE, fill=False)
    c.hline(x - 1, x + 16, y - 1, SLOT_INNER)
    c.vline(x - 1, y - 1, y + 16, SLOT_INNER)


def slot_grid(c: Canvas, x0: int, y0: int, cols: int, rows: int, pitch: int = 18) -> None:
    for r in range(rows):
        for col in range(cols):
            slot(c, x0 + col * pitch, y0 + r * pitch)


def _container(w: int, h: int, slots: list[tuple[int, int, int, int]], extras=None,
               size: tuple[int, int] = (256, 256)):
    def build() -> Canvas:
        c = Canvas(*size)
        panel(c, w, h)
        for (x0, y0, cols, rows) in slots:
            slot_grid(c, x0, y0, cols, rows)
        if extras:
            extras(c)
        return c

    return build


def _arrow(c: Canvas, x: int, y: int, length: int = 24) -> None:
    col = (140, 146, 160, 150)
    c.hline(x, x + length - 8, y + 3, col)
    for i in range(5):
        c.set(x + length - 8 + i, y + 3 - 4 + i, col)
        c.set(x + length - 8 + i, y + 3 + 4 - i, col)


def _flame(c: Canvas, x: int, y: int) -> None:
    col = (150, 120, 90, 90)
    for i in range(8):
        c.set(x + i, y - i, col)
        c.set(x + 15 - i, y - i, col)


def _furnace_extras(c: Canvas) -> None:
    _flame(c, 56, 50)
    _arrow(c, 79, 34, 26)


def _crafting_extras(c: Canvas) -> None:
    _arrow(c, 90, 35, 26)


# ---------------------------------------------------------------------------
# Registration

def register_gui() -> None:
    add("inventory", _container(
        176, 166,
        [(8, 8, 1, 4), (77, 62, 1, 1), (98, 18, 2, 2), (154, 28, 1, 1),
         (8, 84, 9, 3), (8, 142, 9, 1)])(),
        size=(256, 256), category="gui",
        java_path="assets/minecraft/textures/gui/container/inventory.png",
        bedrock_anim=False)
    add("crafting_table", _container(
        176, 166,
        [(30, 17, 3, 3), (124, 35, 1, 1), (8, 84, 9, 3), (8, 142, 9, 1)],
        _crafting_extras)(),
        size=(256, 256), category="gui",
        java_path="assets/minecraft/textures/gui/container/crafting_table.png",
        bedrock_anim=False)
    add("furnace", _container(
        176, 166,
        [(56, 17, 1, 1), (56, 53, 1, 1), (116, 31, 1, 1), (8, 84, 9, 3), (8, 142, 9, 1)],
        _furnace_extras)(),
        size=(256, 256), category="gui",
        java_path="assets/minecraft/textures/gui/container/furnace.png",
        bedrock_anim=False)
    add("generic_54", _container(
        176, 222,
        [(8, 18, 9, 6), (8, 140, 9, 3), (8, 198, 9, 1)])(),
        size=(256, 256), category="gui",
        java_path="assets/minecraft/textures/gui/container/generic_54.png",
        bedrock_anim=False)
    add("shulker_box", _container(
        176, 166,
        [(8, 18, 9, 3), (8, 84, 9, 3), (8, 142, 9, 1)])(),
        size=(256, 256), category="gui",
        java_path="assets/minecraft/textures/gui/container/shulker_box.png",
        bedrock_anim=False)
    add("dispenser", _container(
        176, 166,
        [(62, 17, 3, 3), (8, 84, 9, 3), (8, 142, 9, 1)])(),
        size=(256, 256), category="gui",
        java_path="assets/minecraft/textures/gui/container/dispenser.png",
        bedrock_anim=False)
    add("hopper", _container(
        176, 133,
        [(44, 20, 5, 1), (8, 51, 9, 3), (8, 109, 9, 1)])(),
        size=(256, 256), category="gui",
        java_path="assets/minecraft/textures/gui/container/hopper.png",
        bedrock_anim=False)
    add("anvil", _container(
        176, 166,
        [(27, 47, 1, 1), (76, 47, 1, 1), (134, 47, 1, 1), (8, 84, 9, 3), (8, 142, 9, 1)])(),
        size=(256, 256), category="gui",
        java_path="assets/minecraft/textures/gui/container/anvil.png",
        bedrock_anim=False)

    # slot sprite used by newer container rendering
    def slot_sprite() -> Canvas:
        c = Canvas(18, 18)
        slot(c, 1, 1)
        return c

    add("slot", slot_sprite(), size=(18, 18), category="gui",
        java_path="assets/minecraft/textures/gui/sprites/container/slot.png",
        bedrock_anim=False)

    # ---- HUD -----------------------------------------------------------
    add("hotbar", _hotbar(), size=(182, 22), category="gui",
        java_path="assets/minecraft/textures/gui/sprites/hud/hotbar.png", bedrock_anim=False)
    add("hotbar_selection", _selection(), size=(24, 24), category="gui",
        java_path="assets/minecraft/textures/gui/sprites/hud/hotbar_selection.png",
        bedrock_anim=False)
    add("hotbar_offhand_left", _offhand("left"), size=(29, 24), category="gui",
        java_path="assets/minecraft/textures/gui/sprites/hud/hotbar_offhand_left.png",
        bedrock_anim=False)
    add("hotbar_offhand_right", _offhand("right"), size=(29, 24), category="gui",
        java_path="assets/minecraft/textures/gui/sprites/hud/hotbar_offhand_right.png",
        bedrock_anim=False)
    add("crosshair", _crosshair(), size=(15, 15), category="gui",
        java_path="assets/minecraft/textures/gui/sprites/hud/crosshair.png", bedrock_anim=False)
    add("crosshair_attack_indicator_background", _attack_bg(), size=(16, 16), category="gui",
        java_path="assets/minecraft/textures/gui/sprites/hud/crosshair_attack_indicator_background.png",
        bedrock_anim=False)
    add("crosshair_attack_indicator_full", _attack_full(), size=(16, 16), category="gui",
        java_path="assets/minecraft/textures/gui/sprites/hud/crosshair_attack_indicator_full.png",
        bedrock_anim=False)
    add("crosshair_attack_indicator_progress", _attack_progress(), size=(16, 16), category="gui",
        java_path="assets/minecraft/textures/gui/sprites/hud/crosshair_attack_indicator_progress.png",
        bedrock_anim=False)
    add("experience_bar_background", _xp_bar(False), size=(182, 5), category="gui",
        java_path="assets/minecraft/textures/gui/sprites/hud/experience_bar_background.png",
        bedrock_anim=False)
    add("experience_bar_progress", _xp_bar(True), size=(182, 5), category="gui",
        java_path="assets/minecraft/textures/gui/sprites/hud/experience_bar_progress.png",
        bedrock_anim=False)

    # hearts: every state the HUD can ask for
    heart_states = {
        "container": (None, None),
        "container_blinking": (None, "blink"),
        "full": (hx("#E02A2A"), None),
        "half": (hx("#E02A2A"), "half"),
        "full_blinking": (hx("#E02A2A"), "blink"),
        "half_blinking": (hx("#E02A2A"), "half_blink"),
        "poisoned_full": (hx("#9CD44A"), None),
        "poisoned_half": (hx("#9CD44A"), "half"),
        "poisoned_container": (None, "poison"),
        "withered_full": (hx("#3A3A3A"), None),
        "withered_half": (hx("#3A3A3A"), "half"),
        "withered_container": (None, "wither"),
        "frozen_full": (hx("#6FC8F0"), None),
        "frozen_half": (hx("#6FC8F0"), "half"),
        "absorbing_full": (hx("#F2C43A"), None),
        "absorbing_half": (hx("#F2C43A"), "half"),
        "absorbing_container": (None, "absorb"),
        "hardcore_full": (hx("#E02A2A"), "hardcore"),
        "hardcore_half": (hx("#E02A2A"), "hardcore_half"),
        "hardcore_container": (None, "hardcore_container"),
        "vehicle_container": (None, "vehicle"),
        "vehicle_full": (hx("#E02A2A"), "vehicle"),
        "vehicle_half": (hx("#E02A2A"), "vehicle_half"),
    }
    for name, (colour, mode) in heart_states.items():
        add(name, _heart(colour, mode), size=(9, 9), category="gui",
            java_path=f"assets/minecraft/textures/gui/sprites/hud/heart/{name}.png",
            bedrock_anim=False)

    food_states = {
        "food_full": (hx("#C87B3E"), None),
        "food_half": (hx("#C87B3E"), "half"),
        "food_empty": (None, None),
        "food_full_hunger": (hx("#8FBF4A"), None),
        "food_half_hunger": (hx("#8FBF4A"), "half"),
        "food_empty_hunger": (None, "hunger"),
    }
    for name, (colour, mode) in food_states.items():
        add(name, _food(colour, mode), size=(9, 9), category="gui",
            java_path=f"assets/minecraft/textures/gui/sprites/hud/{name}.png",
            bedrock_anim=False)

    armor_states = {"armor_full": (hx("#D8D8D8"), None),
                    "armor_half": (hx("#D8D8D8"), "half"),
                    "armor_empty": (None, None)}
    for name, (colour, mode) in armor_states.items():
        add(name, _armor(colour, mode), size=(9, 9), category="gui",
            java_path=f"assets/minecraft/textures/gui/sprites/hud/{name}.png",
            bedrock_anim=False)

    add("air", _bubble("full"), size=(9, 9), category="gui",
        java_path="assets/minecraft/textures/gui/sprites/hud/air.png", bedrock_anim=False)
    add("air_empty", _bubble("empty"), size=(9, 9), category="gui",
        java_path="assets/minecraft/textures/gui/sprites/hud/air_empty.png", bedrock_anim=False)
    add("air_bursting", _bubble("burst"), size=(9, 9), category="gui",
        java_path="assets/minecraft/textures/gui/sprites/hud/air_bursting.png",
        bedrock_anim=False)

    # legacy sheet for 1.20.1-and-older clients (kept small: heart + hunger + crosshair)
    add("icons", _legacy_icons(), size=(256, 256), category="gui",
        java_path="assets/minecraft/textures/gui/icons.png", bedrock_anim=False)


# ---------------------------------------------------------------------------
# Drawings

def _hotbar() -> Canvas:
    c = Canvas(182, 22)
    for y in range(1, 21):
        for x in range(1, 181):
            c.set(x, y, (14, 15, 19, 132))
    c.rect(0, 0, 181, 21, (10, 11, 14, 205), fill=False)
    c.hline(1, 180, 1, (120, 126, 140, 90))
    # slot separators
    for i in range(1, 9):
        x = i * 20 + 1
        c.vline(x, 2, 19, (90, 96, 110, 110))
    # selected slot is drawn separately; keep the strip even
    return c


def _selection() -> Canvas:
    c = Canvas(24, 24)
    # slim 2px frame: bright enough to find at a glance, thin enough not to hide items
    c.rect(1, 1, 22, 22, (255, 255, 255, 235), fill=False)
    c.rect(2, 2, 21, 21, (190, 228, 255, 160), fill=False)
    for (x, y) in ((1, 1), (22, 1), (1, 22), (22, 22)):
        c.set(x, y, (255, 255, 255, 255))
    return c


def _offhand(side: str) -> Canvas:
    c = Canvas(29, 24)
    # left half: the slot plate; right half: the shield background
    if side == "left":
        c.rect(0, 0, 28, 23, (14, 15, 19, 132))
    c.rect(0, 0, 28, 23, (10, 11, 14, 190), fill=False)
    return c


def _crosshair() -> Canvas:
    c = Canvas(15, 15)
    white = (255, 255, 255, 255)
    for x in (4, 5, 6, 8, 9, 10):
        c.set(x, 7, white)
    for y in (4, 5, 6, 8, 9, 10):
        c.set(7, y, white)
    c.set(7, 7, (255, 255, 255, 180))
    return c


def _attack_bg() -> Canvas:
    c = Canvas(16, 16)
    c.rect(2, 12, 13, 13, (0, 0, 0, 120))
    return c


def _attack_full() -> Canvas:
    c = Canvas(16, 16)
    for x in range(2, 14):
        for y in range(12, 14):
            c.set(x, y, (255, 250, 235, 235))
    return c


def _attack_progress() -> Canvas:
    c = Canvas(16, 16)
    for x in range(2, 14):
        for y in range(12, 14):
            c.set(x, y, (255, 250, 235, 230))
    for x in range(8, 14):
        for y in range(12, 14):
            c.set(x, y, (0, 0, 0, 0))
    return c


def _xp_bar(fill: bool) -> Canvas:
    c = Canvas(182, 5)
    if not fill:
        for x in range(0, 182):
            for y in range(0, 5):
                c.set(x, y, (12, 13, 17, 190))
        c.hline(0, 181, 0, (96, 102, 116, 120))
        c.hline(0, 181, 4, (6, 6, 8, 200))
    else:
        for x in range(0, 182):
            t = x / 181
            col = mix(hx("#7CF03C"), hx("#EAF75A"), t)
            for y in range(1, 4):
                c.set(x, y, col)
            c.set(x, 0, mix(col, (255, 255, 255, 255), 0.55))
            c.set(x, 4, (0, 0, 0, 0))
    return c


HEART_MASK = [
    ".##.##.",
    "#######",
    "#######",
    "#######",
    ".#####.",
    "..###..",
    "...#...",
]


def _heart(colour: RGBA | None, mode: str | None) -> Canvas:
    c = Canvas(9, 9)
    hardcore = mode in ("hardcore", "hardcore_half", "hardcore_container")
    half = mode in ("half", "half_blink", "hardcore_half", "vehicle_half")
    for y, row in enumerate(HEART_MASK):
        for x, ch in enumerate(row):
            if ch != "#":
                continue
            px, py = x + 1, y + 1
            if colour is None:
                fill = (26, 26, 30, 220)
                if mode == "poison":
                    fill = (44, 60, 30, 220)
                elif mode == "wither":
                    fill = (24, 24, 24, 220)
                elif mode == "absorb":
                    fill = (70, 60, 22, 220)
                elif mode == "hardcore_container":
                    fill = (60, 20, 20, 220)
                c.set(px, py, fill)
            else:
                if half and x >= 4:
                    continue
                shade_it = 1.0
                if y == 0:
                    shade_it = 1.16
                elif y >= 4:
                    shade_it = 0.86
                col = tuple(min(255, int(v * shade_it)) if i < 3 else v for i, v in enumerate(colour))
                c.set(px, py, col)
    if colour is not None:
        # rim + specular
        c.outline((24, 10, 12, 235))
        c.set(3, 2, (255, 255, 255, 220))
        c.set(2, 3, (255, 255, 255, 160))
        if half:
            for y in range(1, 6):
                if c.get(4, y)[3]:
                    c.set(4, y, shade(colour, 0.6))
    if mode == "blink" or mode == "half_blink":
        c.tint((255, 255, 255, 255), 0.35)
    if hardcore:
        c.set(4, 1, (255, 255, 255, 200))
    return c


def _food(colour: RGBA | None, mode: str | None) -> Canvas:
    c = Canvas(9, 9)
    half = mode == "half"
    bone = hx("#EFE6D2") if colour is not None else (70, 70, 76, 200)
    for y in range(9):
        for x in range(9):
            dx, dy = x + 0.5 - 5.6, y + 0.5 - 3.6
            inside = (dx * dx) / 11.5 + (dy * dy) / 8.2 <= 1.0
            if not inside:
                continue
            if half and x >= 4:
                continue
            if colour is None:
                c.set(x, y, (26, 26, 30, 220) if mode != "hunger" else (46, 54, 30, 220))
            else:
                c.set(x, y, colour if y < 4 else shade(colour, 0.82))
    if colour is not None:
        for (x, y) in ((2, 5), (2, 6), (3, 6), (3, 7), (1, 6), (1, 7)):
            if not half or x < 4:
                c.set(x, y, bone)
        c.outline((26, 14, 8, 230))
        c.set(5, 2, mix(colour, (255, 255, 255, 255), 0.55))
    return c


ARMOR_MASK = [
    "##...##",
    "#######",
    "#######",
    ".#####.",
    ".#####.",
    "..###..",
    "..###..",
]


def _armor(colour: RGBA | None, mode: str | None) -> Canvas:
    c = Canvas(9, 9)
    half = mode == "half"
    for y, row in enumerate(ARMOR_MASK):
        for x, ch in enumerate(row):
            if ch != "#":
                continue
            if half and x >= 4:
                continue
            if colour is None:
                c.set(x + 1, y + 1, (26, 26, 30, 220))
            else:
                c.set(x + 1, y + 1, colour if y < 3 else shade(colour, 0.85))
    if colour is not None:
        c.outline((30, 30, 34, 230))
        c.set(3, 2, (255, 255, 255, 230))
    return c


def _bubble(mode: str) -> Canvas:
    c = Canvas(9, 9)
    ring = (220, 240, 255, 235) if mode != "empty" else (40, 60, 74, 200)
    for y in range(9):
        for x in range(9):
            dx, dy = x - 4, y - 4
            r = (dx * dx) / 12.25 + (dy * dy) / 12.25
            if 0.55 < r <= 1.0:
                c.set(x, y, ring)
    if mode == "full":
        c.set(3, 2, (255, 255, 255, 220))
    if mode == "burst":
        for (x, y) in ((0, 4), (8, 4), (4, 0), (4, 8)):
            c.set(x, y, (220, 240, 255, 160))
    return c


def _legacy_icons() -> Canvas:
    """1.20.1-and-older sheet: hearts, hunger, armour, bubbles and the crosshair cell."""
    c = Canvas(256, 256)
    heart = _heart(hx("#E02A2A"), None)
    heart_half = _heart(hx("#E02A2A"), "half")
    heart_bg = _heart(None, None)
    for i in range(10):
        c.paste(heart_bg, 16 + i * 8, 0)
        c.paste(heart, 16 + i * 8, 0)
        c.paste(heart_bg, 16 + i * 8, 9)
        c.paste(heart_half, 16 + i * 8, 9)
        c.paste(heart_bg, 16 + i * 8, 18)
    food = _food(hx("#C87B3E"), None)
    food_half = _food(hx("#C87B3E"), "half")
    food_bg = _food(None, None)
    for i in range(10):
        c.paste(food_bg, 16 + i * 8, 27)
        c.paste(food, 16 + i * 8, 27)
        c.paste(food_bg, 16 + i * 8, 36)
        c.paste(food_half, 16 + i * 8, 36)
        c.paste(food_bg, 16 + i * 8, 45)
    armor = _armor(hx("#D8D8D8"), None)
    armor_bg = _armor(None, None)
    for i in range(10):
        c.paste(armor_bg, 16 + i * 8, 9)
        c.paste(armor, 16 + i * 8, 9)
    bubble = _bubble("full")
    for i in range(10):
        c.paste(bubble, 16 + i * 8, 18)
    c.paste(_crosshair(), 0, 0)
    return c
