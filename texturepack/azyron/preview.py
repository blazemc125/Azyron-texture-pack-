"""Contact sheets so the art can be eyeballed while building."""

from __future__ import annotations

from PIL import Image, ImageDraw

from .registry import Sprite


def contact_sheet(sprites: list[Sprite], path: str, scale: int = 6, cols: int = 10,
                  label: bool = True) -> None:
    cell_w = 16 * scale + 8
    cell_h = 16 * scale + (18 if label else 8)
    rows = (len(sprites) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (32, 34, 40, 255))
    draw = ImageDraw.Draw(sheet)
    for i, sprite in enumerate(sprites):
        cx = (i % cols) * cell_w + 4
        cy = (i // cols) * cell_h + 4
        img = sprite.first().im.resize((16 * scale, 16 * scale), Image.NEAREST)
        sheet.alpha_composite(img, (cx, cy))
        if label:
            draw.text((cx, cy + 16 * scale + 2), sprite.key[:26], fill=(220, 220, 225, 255))
    sheet.convert("RGB").save(path)


def animation_sheet(sprite: Sprite, path: str, scale: int = 4) -> None:
    n = sprite.frames
    sheet = Image.new("RGBA", (n * (16 * scale + 4) + 4, 16 * scale + 8), (32, 34, 40, 255))
    for i in range(n):
        img = sprite.frame(i).im.resize((16 * scale, 16 * scale), Image.NEAREST)
        sheet.alpha_composite(img, (4 + i * (16 * scale + 4), 4))
    sheet.convert("RGB").save(path)
