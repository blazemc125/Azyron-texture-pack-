"""Structural validation of both packs.

Run before shipping: it parses every JSON, checks every .png.mcmeta against its strip,
checks Bedrock flipbook entries point at real strips, and confirms the fixed-size HUD
sprites really are the size Minecraft expects (a wrong size silently smears the HUD).
"""

from __future__ import annotations

import io
import json
import zipfile
from dataclasses import dataclass, field

from PIL import Image

# sprite size expectations the game relies on
EXPECTED_SIZES = {
    "assets/minecraft/textures/gui/sprites/hud/crosshair.png": (15, 15),
    "assets/minecraft/textures/gui/sprites/hud/hotbar.png": (182, 22),
    "assets/minecraft/textures/gui/sprites/hud/hotbar_selection.png": (24, 24),
    "assets/minecraft/textures/gui/sprites/hud/experience_bar_background.png": (182, 5),
    "assets/minecraft/textures/gui/sprites/hud/experience_bar_progress.png": (182, 5),
    "assets/minecraft/textures/gui/container/inventory.png": (256, 256),
    "assets/minecraft/textures/gui/container/crafting_table.png": (256, 256),
    "assets/minecraft/textures/gui/container/furnace.png": (256, 256),
    "assets/minecraft/textures/gui/container/generic_54.png": (256, 256),
}
HEART_FILES = [
    "container", "container_blinking", "full", "half", "full_blinking", "half_blinking",
    "poisoned_full", "poisoned_half", "poisoned_container", "withered_full", "withered_half",
    "withered_container", "frozen_full", "frozen_half", "absorbing_full", "absorbing_half",
    "absorbing_container", "hardcore_full", "hardcore_half", "hardcore_container",
    "vehicle_container", "vehicle_full", "vehicle_half",
]


@dataclass
class Report:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    stats: dict[str, object] = field(default_factory=dict)

    def error(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)

    @property
    def ok(self) -> bool:
        return not self.errors


def _png_info(data: bytes) -> tuple[int, int, str]:
    im = Image.open(io.BytesIO(data))
    return im.width, im.height, im.mode


def verify_java_zip(path: str) -> Report:
    rep = Report()
    with zipfile.ZipFile(path) as zf:
        names = set(zf.namelist())
        bad = zf.testzip()
        if bad:
            rep.error(f"corrupt zip entry: {bad}")

        if "pack.mcmeta" not in names:
            rep.error("pack.mcmeta missing at archive root")
        else:
            meta = json.loads(zf.read("pack.mcmeta"))
            pack = meta.get("pack", {})
            if not isinstance(pack.get("pack_format"), int):
                rep.error("pack.mcmeta: pack_format is not an integer")
            if "min_format" not in pack or "max_format" not in pack:
                rep.warn("pack.mcmeta: min_format/max_format missing (1.21.9+ ignores the pack)")
        if "pack.png" not in names:
            rep.error("pack.png missing")

        textures = [n for n in names if n.endswith(".png")]
        mcmetas = [n for n in names if n.endswith(".png.mcmeta")]
        animated = 0

        for m in mcmetas:
            png = m[:-len(".mcmeta")]
            if png not in names:
                rep.error(f"{m}: no matching PNG")
                continue
            try:
                anim = json.loads(zf.read(m))["animation"]
            except Exception as exc:  # noqa: BLE001
                rep.error(f"{m}: invalid animation json ({exc})")
                continue
            w, h, _ = _png_info(zf.read(png))
            if h % w:
                rep.error(f"{png}: height {h} is not a multiple of width {w}")
            frames = h // w if w else 0
            if frames < 2:
                rep.error(f"{png}: animated but only {frames} frame")
            listed = anim.get("frames")
            if listed:
                for idx in listed:
                    if isinstance(idx, int) and idx >= frames:
                        rep.error(f"{m}: frame {idx} beyond strip ({frames})")
            if "frametime" not in anim:
                rep.warn(f"{m}: no frametime")
            animated += 1

        # strip without mcmeta = silently still texture
        for n in textures:
            if n.endswith(".png") and f"{n}.mcmeta" not in names:
                w, h, _ = _png_info(zf.read(n))
                if h > w and n.startswith("assets/minecraft/textures/"):
                    if not n.startswith(("assets/minecraft/textures/gui/",)):
                        rep.warn(f"{n}: tall image without .mcmeta (will not animate)")

        for rel, size in EXPECTED_SIZES.items():
            if rel not in names:
                rep.error(f"missing required sprite {rel}")
                continue
            w, h, _ = _png_info(zf.read(rel))
            if (w, h) != size:
                rep.error(f"{rel}: {w}x{h}, expected {size[0]}x{size[1]}")

        for heart in HEART_FILES:
            rel = f"assets/minecraft/textures/gui/sprites/hud/heart/{heart}.png"
            if rel not in names:
                rep.error(f"missing heart sprite {heart}")
                continue
            w, h, _ = _png_info(zf.read(rel))
            if (w, h) != (9, 9):
                rep.error(f"{rel}: {w}x{h}, expected 9x9")

        # models must reference existing textures
        for n in [x for x in names if x.startswith("assets/minecraft/models/") and x.endswith(".json")]:
            model = json.loads(zf.read(n))
            for key, val in model.get("textures", {}).items():
                if not isinstance(val, str) or val.startswith("#"):
                    continue
                ns = "minecraft"
                ref = val
                if ":" in ref:
                    ns, ref = ref.split(":", 1)
                png = f"assets/{ns}/textures/{ref}.png"
                if png not in names:
                    rep.error(f"{n}: texture '{val}' -> {png} does not exist")
            if "elements" in model and not model["elements"]:
                rep.error(f"{n}: empty elements array")

        rep.stats["java_files"] = len(names)
        rep.stats["java_textures"] = len(textures)
        rep.stats["java_animated"] = animated
        rep.stats["java_size"] = sum(zf.getinfo(n).file_size for n in names)
    return rep


def verify_bedrock_zip(path: str) -> Report:
    rep = Report()
    with zipfile.ZipFile(path) as zf:
        names = set(zf.namelist())
        if "manifest.json" not in names:
            rep.error("manifest.json missing")
            return rep
        man = json.loads(zf.read("manifest.json"))
        header = man.get("header", {})
        modules = man.get("modules", [])
        if not header.get("uuid") or not modules:
            rep.error("manifest: header.uuid or modules missing")
        else:
            if header["uuid"] == modules[0].get("uuid"):
                rep.error("manifest: header and module share a UUID")
            for mod in modules:
                if mod.get("type") != "resources":
                    rep.error("manifest: module type is not 'resources'")
        if man.get("format_version") != 2:
            rep.warn("manifest: format_version is not 2")
        if "pack_icon.png" not in names:
            rep.error("pack_icon.png missing")

        # every png under textures/items must be square: Bedrock renders item sprites as-is
        item_pngs = [n for n in names if n.startswith("textures/items/") and n.endswith(".png")]
        for n in item_pngs:
            w, h, _ = _png_info(zf.read(n))
            if w != h:
                rep.error(f"{n}: {w}x{h} — Bedrock item textures must be square")

        if "textures/flipbook_textures.json" not in names:
            rep.error("textures/flipbook_textures.json missing")
        else:
            flip = json.loads(zf.read("textures/flipbook_textures.json"))
            for entry in flip:
                tex = entry.get("flipbook_texture", "")
                png = f"{tex}.png"
                if png not in names:
                    rep.error(f"flipbook entry {tex}: texture missing")
                    continue
                w, h, _ = _png_info(zf.read(png))
                if w != h and h % w == 0:
                    pass
                if h % w:
                    rep.error(f"{png}: flipbook strip {w}x{h} is not a whole number of frames")
                if h // w < 2:
                    rep.error(f"{png}: flipbook with a single frame")
                if not entry.get("atlas_tile"):
                    rep.error(f"flipbook entry {tex}: atlas_tile missing")
                if "ticks_per_frame" not in entry:
                    rep.error(f"flipbook entry {tex}: ticks_per_frame missing")

        # animated block strips must be listed, and listed strips must exist (checked above)
        listed = {e.get("flipbook_texture") for e in json.loads(zf.read("textures/flipbook_textures.json"))}
        for n in names:
            if n.startswith("textures/blocks/") and n.endswith(".png"):
                w, h, _ = _png_info(zf.read(n))
                tex = n[:-4]
                if h % w == 0 and h > w and tex not in listed:
                    rep.error(f"{n}: multi-frame strip but not in flipbook_textures.json")

        rep.stats["bedrock_files"] = len(names)
        rep.stats["bedrock_textures"] = len([n for n in names if n.endswith(".png")])
        rep.stats["bedrock_flipbooks"] = len(json.loads(zf.read("textures/flipbook_textures.json")))
        rep.stats["bedrock_size"] = sum(zf.getinfo(n).file_size for n in names)
    return rep


BLOCK_KEYS = {
    "stone", "cobblestone", "stone_bricks", "deepslate", "cobbled_deepslate", "dirt", "sand",
    "gravel", "oak_planks", "end_stone", "netherrack", "obsidian", "crying_obsidian", "magma",
    "glowstone", "sea_lantern", "prismarine", "amethyst_block", "sculk", "ancient_debris",
    "bedrock", "glass", "glass_pane_top", "tnt_side", "tnt_top", "tnt_bottom", "tall_grass",
    "fern", "sugar_cane", "vine", "lily_pad", "water_still", "water_flow", "lava_still",
    "lava_flow", "fire_0", "fire_1", "soul_fire_0", "soul_fire_1", "nether_portal",
}


def verify_sprite_registry() -> Report:
    """Cheap checks on the generated source tree before zipping."""
    from .registry import all_sprites
    rep = Report()
    for sprite in all_sprites():
        if sprite.key in BLOCK_KEYS and sprite.category != "block":
            rep.error(f"{sprite.key}: block texture registered as category {sprite.category!r}")
        if sprite.key.endswith("_wool") and sprite.category != "block":
            rep.error(f"{sprite.key}: wool must be a block texture")
        if "_bed_" in sprite.key and sprite.category != "block":
            rep.error(f"{sprite.key}: bed must be a block texture")
    for sprite in all_sprites():
        for name, value in (("frames", sprite.frames), ("frametime", sprite.frametime)):
            if not isinstance(value, int) or value < 1:
                rep.error(f"{sprite.key}: bad {name}={value!r}")
        if sprite.frames > 1 and sprite.frametime < 1:
            rep.error(f"{sprite.key}: frametime must be >= 1")
        w, h = sprite.size
        if w != h and sprite.category in ("item", "block", "particle"):
            rep.warn(f"{sprite.key}: non-square sprite {w}x{h}")
    return rep
