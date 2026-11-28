"""Java Edition pack builder."""

from __future__ import annotations

import io
import json
import os
import zipfile

from . import PACK_NAME, __version__
from .icon import pack_icon
from .models import java_model_files
from .registry import all_sprites

INSTALL_TEXT = """Azyron PvP v{version} - Java Edition
====================================

1. Put this zip (unchanged) into .minecraft/resourcepacks/
2. Options -> Resource Packs -> move "Azyron PvP" to Selected -> Done.
3. For the crispest look: Video Settings -> Graphics: Fancy, Mipmap Levels: 4.

Targets Minecraft 1.21 through 26.x (pack_format 34 with min_format/max_format set).
Requires no mods and no OptiFine.

Contents: 3D mace, short swords, animated tools/armour/food/items/ores,
transparent containers, custom HUD and crosshair, low fire, clear water,
clean glass, BedWars wool and beds.

Full notes: see the texturepack README in the repository.
""".replace("{version}", __version__)

PACK_FORMAT = 34
SUPPORTED_MAX = 75          # 1.21.11
MODERN_MAX = 99             # 1.21.9+ / 26.x field


def pack_meta() -> dict:
    return {
        "pack": {
            "pack_format": PACK_FORMAT,
            "supported_formats": {"min_inclusive": PACK_FORMAT, "max_inclusive": SUPPORTED_MAX},
            "min_format": PACK_FORMAT,
            "max_format": MODERN_MAX,
            "description": (
                "§b§lAzyron PvP§r §7v" + __version__ + "\n"
                "§fAnimated PvP pack §8· §7short swords, low fire, clear water\n"
                "§7Transparent containers, 3D mace, clean HUD"
            ),
        }
    }


def _animation_meta(sprite) -> bytes:
    meta = {
        "animation": {
            "frametime": sprite.frametime,
            "interpolate": True,
        }
    }
    return json.dumps(meta).encode()


def build_tree() -> dict[str, bytes]:
    files: dict[str, bytes] = {}

    for sprite in all_sprites():
        if sprite.java_skip:
            continue
        if sprite.category == "gui" and sprite.java_path is None:
            continue
        strip = sprite.strip()
        buf = io.BytesIO()
        strip.im.save(buf, format="PNG", optimize=True)
        rel = sprite.java_rel()
        files[rel] = buf.getvalue()
        if sprite.is_animated():
            files[rel + ".mcmeta"] = _animation_meta(sprite)

    files.update(java_model_files())

    files["pack.mcmeta"] = json.dumps(pack_meta(), indent=2).encode()
    files["Azyron-PvP-README.txt"] = INSTALL_TEXT.encode()

    buf = io.BytesIO()
    pack_icon().im.save(buf, format="PNG", optimize=True)
    files["pack.png"] = buf.getvalue()
    return files


def write_tree(files: dict[str, bytes], out_dir: str) -> None:
    for rel, data in sorted(files.items()):
        path = os.path.join(out_dir, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True) if os.path.dirname(path) else None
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
