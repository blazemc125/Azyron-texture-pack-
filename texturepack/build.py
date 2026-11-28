#!/usr/bin/env python3
"""Build the Azyron PvP resource packs.

    python build.py                 # both editions + validation + preview sheets
    python build.py --skip-preview  # packs and validation only
"""

from __future__ import annotations

import argparse
import os
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from azyron import PACK_NAME, __version__  # noqa: E402
from azyron import (art_blocks, art_env, art_food, art_gui, art_items,  # noqa: E402
                    art_misc, art_particles, bedrock_pack, java_pack, registry, verify)
from azyron.preview import contact_sheet  # noqa: E402

ROOT = os.path.dirname(os.path.abspath(__file__))
RELEASES = os.path.join(ROOT, "releases")
BUILD = os.path.join(ROOT, "generated")
PREVIEW = os.path.join(ROOT, "preview")


def register_all() -> None:
    art_items.register_items()
    art_food.register_food()
    art_blocks.register_blocks()
    art_env.register_environment()
    art_gui.register_gui()
    art_particles.register_particles()
    art_misc.register_misc()


def _extra_previews(sprites) -> None:
    """Two human-checkable shots: container transparency over a world-like backdrop,
    and the icon + 3D mace atlas + a few showcase items."""
    from PIL import Image
    from azyron.art_misc import mace_texture

    bg = Image.new("RGBA", (512, 512), (40, 90, 60, 255))
    for y in range(512):
        for x in range(512):
            bg.putpixel((x, y), (40 + ((x // 16 + y // 16) % 2) * 35,
                                 90 + ((x // 8) % 3) * 18,
                                 60 + ((y // 8) % 2) * 30, 255))
    bg.alpha_composite(registry.get("inventory").first().im.resize((512, 512), Image.NEAREST))
    bg.save(os.path.join(PREVIEW, "check_transparent_inventory.png"))

    shot = Image.new("RGBA", (560, 180), (24, 26, 32, 255))
    shot.alpha_composite(__import__("azyron.icon", fromlist=["pack_icon"]).pack_icon(160).im, (4, 8))
    shot.alpha_composite(mace_texture().im.resize((160, 160), Image.NEAREST), (176, 8))
    x = 344
    for key in ("mace_icon", "diamond_sword", "ender_pearl", "trident", "totem_of_undying"):
        im = registry.get(key).first().im.resize((32, 32), Image.NEAREST)
        shot.alpha_composite(im, (x, 8))
        x += 36
    shot.save(os.path.join(PREVIEW, "check_icon_and_mace.png"))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-preview", action="store_true")
    ap.add_argument("--keep-tree", action="store_true", help="keep unpacked trees in generated/")
    args = ap.parse_args()

    t0 = time.time()
    register_all()
    sprites = registry.all_sprites()
    print(f"registered {len(sprites)} sprites "
          f"({sum(1 for s in sprites if s.is_animated())} animated)")

    pre = verify.verify_sprite_registry()
    if pre.errors:
        for e in pre.errors:
            print("  ERROR", e)
        return 1

    os.makedirs(RELEASES, exist_ok=True)
    if os.path.isdir(BUILD) and not args.keep_tree:
        shutil.rmtree(BUILD)

    java_zip = os.path.join(RELEASES, f"AzyronPvP-{__version__}-Java.zip")
    bedrock_zip = os.path.join(RELEASES, f"AzyronPvP-{__version__}-Bedrock.mcpack")

    java_pack.build(os.path.join(BUILD, "java"), java_zip)
    bedrock_pack.build(os.path.join(BUILD, "bedrock"), bedrock_zip)

    reports = {
        "Java": verify.verify_java_zip(java_zip),
        "Bedrock": verify.verify_bedrock_zip(bedrock_zip),
    }
    failed = False
    for name, rep in reports.items():
        size_mb = os.path.getsize(java_zip if name == "Java" else bedrock_zip) / 1e6
        print(f"\n{name}: {size_mb:.2f} MB")
        for k, v in rep.stats.items():
            print(f"  {k}: {v}")
        for w in rep.warnings[:20]:
            print("  WARN", w)
        for e in rep.errors:
            print("  ERROR", e)
        if rep.errors:
            failed = True

    if not args.skip_preview:
        os.makedirs(PREVIEW, exist_ok=True)
        by_cat: dict[str, list] = {}
        for s in sprites:
            by_cat.setdefault(s.category, []).append(s)
        for cat, items in by_cat.items():
            for i in range(0, len(items), 40):
                contact_sheet(items[i:i + 40], os.path.join(PREVIEW, f"{cat}_{i // 40}.png"), scale=5)
        _extra_previews(sprites)
        print(f"\npreview sheets written to {PREVIEW}")

    print(f"\nbuilt in {time.time() - t0:.1f}s -> {RELEASES}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
