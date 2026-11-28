"""Sprite registry: one place where every texture in the pack is described.

A Sprite draws a single frame given a loop phase `t` in [0, 1).  The builders sample it to
build a Java animation strip (N frames + .png.mcmeta) or a Bedrock flipbook strip.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

from .canvas import Canvas

# key -> Sprite
SPRITES: dict[str, "Sprite"] = {}

Draw = Callable[[Canvas, float], None]


@dataclass
class Sprite:
    key: str
    draw: Draw
    size: tuple[int, int] = (16, 16)
    frames: int = 1          # Java frames; 1 = still
    frametime: int = 2       # ticks per frame
    category: str = "item"   # item | block | particle | environment | misc | gui
    java_path: str | None = None    # override, relative to assets/minecraft/
    bedrock_path: str | None = None  # override, relative to pack root
    bedrock_anim: bool = True       # Bedrock can only animate block textures
    atlas: str | None = None        # Bedrock flipbook atlas_tile (defaults to key)
    java_skip: bool = False         # texture is not shipped to Java
    bedrock_skip: bool = False      # texture is not shipped to Bedrock
    notes: str = field(default="", compare=False)

    # -- paths ------------------------------------------------------------
    def java_rel(self) -> str:
        if self.java_path:
            return self.java_path
        folder = {
            "item": "textures/item",
            "block": "textures/block",
            "particle": "textures/particle",
            "environment": "textures/environment",
            "misc": "textures/misc",
        }[self.category]
        return f"assets/minecraft/{folder}/{self.key}.png"

    def bedrock_rel(self) -> str | None:
        if self.bedrock_path:
            return self.bedrock_path
        folder = {
            "item": "textures/items",
            "block": "textures/blocks",
            "particle": "textures/particle",
            "environment": "textures/environment",
            "misc": "textures/misc",
        }.get(self.category)
        if folder is None:
            return None
        return f"{folder}/{self.key}.png"

    def is_animated(self) -> bool:
        return self.frames > 1

    def bedrock_animated(self) -> bool:
        return self.frames > 1 and self.bedrock_anim and self.category == "block"

    # -- rendering --------------------------------------------------------
    def frame(self, index: int) -> Canvas:
        c = Canvas(*self.size)
        t = 0.0 if self.frames <= 1 else index / self.frames
        self.draw(c, t)
        return c

    def strip(self, frames: int | None = None) -> Canvas:
        """Vertical frame strip, the layout both editions use for animation."""
        n = frames if frames is not None else max(1, self.frames)
        out = Canvas(self.size[0], self.size[1] * n)
        for i in range(n):
            out.im.alpha_composite(self.frame(i).im, (0, i * self.size[1]))
        out.px = out.im.load()
        return out

    def first(self) -> Canvas:
        return self.frame(0)


def add(key: str, draw, **kwargs) -> Sprite:
    if key in SPRITES:
        raise KeyError(f"duplicate sprite {key!r}")
    if isinstance(draw, Canvas):
        # pre-rendered art: wrap it so every frame re-uses the same drawing
        img = draw.im.copy()
        size = kwargs.setdefault("size", (draw.w, draw.h))

        def draw(c, t, img=img):  # noqa: F811
            c.im = img.copy()
            c.px = c.im.load()

    sprite = Sprite(key=key, draw=draw, **kwargs)
    SPRITES[key] = sprite
    return sprite


def get(key: str) -> Sprite:
    return SPRITES[key]


def by_category(category: str) -> list[Sprite]:
    return [s for s in SPRITES.values() if s.category == category]


def all_sprites() -> list[Sprite]:
    return list(SPRITES.values())
