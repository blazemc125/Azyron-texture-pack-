"""Bedrock / Pocket Edition pack builder.

Bedrock differs from Java in ways this builder respects:
  * plural texture folders, no `assets/minecraft/` wrapper;
  * `manifest.json` with two UUIDs;
  * animations come from `flipbook_textures.json` and Bedrock can only animate *block*
    textures, so item textures ship as single frames (a tall strip would render squashed);
  * legacy texture names for some blocks (planks_oak, leaves_oak, wool_colored_*, portal ...).
"""

from __future__ import annotations

import io
import json
import os
import uuid
import zipfile

from . import PACK_NAME, __version__
from .art_gui import _armor, _bubble, _food, _heart, _hotbar, _selection, _xp_bar, slot
from .canvas import Canvas, hx
from .icon import pack_icon
from .registry import all_sprites

# Bedrock still uses these legacy file names.
NAME_MAP = {
    "oak_planks": "planks_oak",
    "nether_portal": "portal",
    "grass_block_top": "grass_top",
    "grass_block_side": "grass_side",
    "grass_block_side_overlay": "grass_side_overlay",
    "prismarine": "prismarine_rough",
}
for _colour in ("white", "orange", "magenta", "light_blue", "yellow", "lime", "pink", "gray",
                "light_gray", "cyan", "purple", "blue", "brown", "green", "red", "black"):
    NAME_MAP[f"{_colour}_wool"] = f"wool_colored_{_colour}"
for _wood in ("oak", "spruce", "birch", "jungle", "acacia", "dark_oak"):
    NAME_MAP[f"{_wood}_leaves"] = f"leaves_{_wood}"
NAME_MAP["mangrove_leaves"] = "mangrove_leaves"

# blocks whose Bedrock file name predates the flattening
NAME_MAP.update({
    "stone_bricks": "stonebrick",
    "nether_quartz_ore": "quartz_ore",
    "tall_grass": "tallgrass",
    "sugar_cane": "reeds",
    "lily_pad": "waterlily",
    "ancient_debris": "ancient_debris_side",
    "redstone": "redstone_dust",
})
for _n in range(8):
    NAME_MAP[f"wheat_stage{_n}"] = f"wheat_stage_{_n}"
for _n in range(4):
    NAME_MAP[f"carrots_stage{_n}"] = f"carrots_stage_{_n}"
    NAME_MAP[f"potatoes_stage{_n}"] = f"potatoes_stage_{_n}"
    NAME_MAP[f"beetroots_stage{_n}"] = f"beetroots_stage_{_n}"

# Bedrock keeps raw/cooked names for meat
NAME_MAP.update({
    "beef": "beef_raw", "cooked_beef": "beef_cooked",
    "porkchop": "porkchop_raw", "cooked_porkchop": "porkchop_cooked",
    "chicken": "chicken_raw", "cooked_chicken": "chicken_cooked",
    "mutton": "mutton_raw", "cooked_mutton": "mutton_cooked",
    "rabbit": "rabbit_raw", "cooked_rabbit": "rabbit_cooked",
})

# Keys that Bedrock either draws from a sheet we do not rebuild (particles) or that have no
# Bedrock counterpart.  They are skipped rather than shipped under a wrong name.
SKIP = {
    "water_overlay", "end_portal", "shield_base", "shield_base_nopattern",
    "enchanted_glint_entity", "shadow",
}

def manifest() -> dict:
    return {
        "format_version": 2,
        "header": {
            "name": f"{PACK_NAME} v{__version__}",
            "description": "Animated PvP pack: short swords, low fire, clear water, clean HUD, "
                           "custom wool and beds. Keep original colours.",
            "uuid": str(uuid.uuid5(uuid.NAMESPACE_URL, f"azyron-pvp-header-{__version__}")),
            "version": [1, 0, 0],
            "min_engine_version": [1, 21, 0],
        },
        "modules": [
            {
                "description": "Azyron PvP resources",
                "type": "resources",
                "uuid": str(uuid.uuid5(uuid.NAMESPACE_URL, f"azyron-pvp-module-{__version__}")),
                "version": [1, 0, 0],
            }
        ],
        "metadata": {
            "authors": ["Azyron"],
            "license": "CC-BY-4.0",
            "generated_with": {"azyron_pack_builder": [__version__]},
        },
    }


def _png(canvas: Canvas) -> bytes:
    buf = io.BytesIO()
    canvas.im.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def _bedrock_name(sprite) -> str | None:
    rel = sprite.bedrock_rel()
    if rel is None:
        return None
    folder, name = rel.rsplit("/", 1)
    key = name[:-4]
    key = NAME_MAP.get(key, key)
    return f"{folder}/{key}.png"


def build_tree() -> dict[str, bytes]:
    files: dict[str, bytes] = {}
    flipbook: list[dict] = []

    for sprite in all_sprites():
        if sprite.category == "gui":
            continue
        if sprite.category == "particle":
            continue  # Bedrock draws particles from a single sheet we do not rebuild
        if sprite.key in SKIP or sprite.bedrock_skip:
            continue
        rel = _bedrock_name(sprite)
        if rel is None:
            continue
        animated = sprite.bedrock_animated()
        files[rel] = _png(sprite.strip() if animated else sprite.first())
        if animated:
            atlas = sprite.atlas or sprite.key
            atlas = NAME_MAP.get(atlas, atlas)
            flipbook.append({
                "flipbook_texture": rel[:-4],
                "atlas_tile": atlas,
                "ticks_per_frame": sprite.frametime,
                "blend_frames": True,
            })

    files.update(_ui_files())

    files["manifest.json"] = json.dumps(manifest(), indent=2).encode()
    files["pack_icon.png"] = _png(pack_icon())
    files["textures/flipbook_textures.json"] = json.dumps(flipbook, indent=2).encode()
    files["README.txt"] = (
        f"{PACK_NAME} v{__version__} — Bedrock Edition\n"
        "Install: open the .mcpack with Minecraft, or unzip into\n"
        "  Android:  Android/data/com.mojang.minecraftpe/files/games/com.mojang/resource_packs/\n"
        "  Windows:  %localappdata%\\Packages\\Microsoft.MinecraftUWP_8wekyb3d8bbwe\\"
        "LocalState\\games\\com.mojang\\resource_packs\\\n"
        "iOS: share the .mcpack to Minecraft.\n"
        "Bedrock can only animate block textures; item textures are single-frame by design.\n"
    ).encode()
    return files


# ---------------------------------------------------------------------------
# Bedrock HUD / UI

def _ui_files() -> dict[str, bytes]:
    files: dict[str, bytes] = {}

    def put(path: str, canvas: Canvas) -> None:
        files[f"textures/ui/{path}"] = _png(canvas)

    heart = _heart(hx("#E02A2A"), None)
    put("heart.png", heart)
    put("heart_half.png", _heart(hx("#E02A2A"), "half"))
    put("heart_background.png", _heart(None, None))
    put("heart_flash.png", _heart(hx("#FFF0F0"), None))
    put("poison_heart.png", _heart(hx("#9CD44A"), None))
    put("wither_heart.png", _heart(hx("#3A3A3A"), None))
    put("freeze_heart.png", _heart(hx("#6FC8F0"), None))
    put("absorption_heart.png", _heart(hx("#F2C43A"), None))
    put("hardcore_heart.png", _heart(hx("#E02A2A"), "hardcore"))

    put("hunger_full.png", _food(hx("#C87B3E"), None))
    put("hunger_half.png", _food(hx("#C87B3E"), "half"))
    put("hunger_background.png", _food(None, None))
    put("food_full.png", _food(hx("#C87B3E"), None))
    put("food_half.png", _food(hx("#C87B3E"), "half"))
    put("food_background.png", _food(None, None))

    put("armor_full.png", _armor(hx("#D8D8D8"), None))
    put("armor_half.png", _armor(hx("#D8D8D8"), "half"))
    put("armor_background.png", _armor(None, None))

    put("bubble.png", _bubble("full"))
    put("bubble_pop.png", _bubble("burst"))
    put("bubble_empty.png", _bubble("empty"))

    # hotbar: ten 20x20 slot plates + the selection frame
    for i in range(9):
        slot_c = Canvas(20, 20)
        slot_c.rect(0, 0, 19, 19, (14, 15, 19, 132))
        slot_c.rect(0, 0, 19, 19, (10, 11, 14, 200), fill=False)
        slot_c.hline(1, 18, 1, (110, 116, 130, 80))
        put(f"hotbar_{i}.png", slot_c)
    put("selected_hotbar_slot.png", _selection())

    put("experiencebarempty.png", _xp_bar(False))
    put("experiencebarfull.png", _xp_bar(True))
    nub = Canvas(9, 9)
    nub.rect(2, 2, 6, 7, hx("#7CF03C"))
    nub.rect(2, 2, 6, 7, hx("#2C4A10"), fill=False)
    put("experiencenub.png", nub)

    # container pieces: slot plate + translucent nine-slice dialog background
    cell = Canvas(18, 18)
    slot(cell, 1, 1)
    put("cell_image.png", cell)

    dialog = Canvas(16, 16)
    dialog.rect(0, 0, 15, 15, (10, 11, 15, 205), fill=False)
    dialog.rect(1, 1, 14, 14, (96, 102, 116, 70), fill=False)
    put("dialog_background_opaque.png", dialog)
    put("dialog_background_transparent.png", dialog)
    return files


def write_tree(files: dict[str, bytes], out_dir: str) -> None:
    for rel, data in sorted(files.items()):
        path = os.path.join(out_dir, rel)
        parent = os.path.dirname(path)
        if parent:
            os.makedirs(parent, exist_ok=True)
        with open(path, "wb") as fh:
            fh.write(data)


def zip_tree(files: dict[str, bytes], zip_path: str) -> None:
    os.makedirs(os.path.dirname(zip_path), exist_ok=True)
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for rel in sorted(files):
            info = zipfile.ZipInfo(rel, date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, files[rel])


def build(out_dir: str, zip_path: str) -> dict[str, bytes]:
    files = build_tree()
    write_tree(files, out_dir)
    zip_tree(files, zip_path)
    return files
