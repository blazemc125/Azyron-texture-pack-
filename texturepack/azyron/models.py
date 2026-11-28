"""Custom models.

The mace is a real 3D model: a wrapped haft, a gold collar, a faceted head and four studs,
UV-mapped to a 32x32 texture painted in art_misc.mace_texture().  It is fed to the vanilla
item pipeline, so it shows up in the hotbar, the inventory, both hands and third person.
"""

from __future__ import annotations

import json

# texture regions in the 32x32 mace atlas (u1, v1, u2, v2)
HEAD_TOP = (0, 0, 8, 8)
HEAD_BOTTOM = (8, 0, 16, 8)
HEAD_SIDE = (16, 0, 24, 7)
HAFT = (24, 0, 26, 8)
WRAP = (16, 8, 18, 13)
STUD = (0, 8, 4, 12)
POMMEL = (8, 8, 16, 16)


def _faces(up, down, north, south, east, west, rotation: int = 0) -> dict:
    out = {}
    for name, uv in zip(("up", "down", "north", "south", "east", "west"),
                        (up, down, north, south, east, west)):
        if uv is None:
            continue
        face = {"uv": list(uv), "texture": "#layer0"}
        if rotation:
            face["rotation"] = rotation
        out[name] = face
    return out


def _box(frm, to, faces, shade: bool = True) -> dict:
    el = {"from": list(frm), "to": list(to), "faces": faces}
    if shade:
        el["shade"] = True
    return el


def mace_model() -> dict:
    elements = []
    # pommel (small metal cap at the bottom of the haft)
    elements.append(_box(
        (6.6, 0.0, 6.6), (9.4, 1.0, 9.4),
        _faces(POMMEL, POMMEL, POMMEL, POMMEL, POMMEL, POMMEL),
    ))
    # wrapped grip
    elements.append(_box(
        (7.1, 1.0, 7.1), (8.9, 5.0, 8.9),
        _faces(WRAP, WRAP, WRAP, WRAP, WRAP, WRAP),
    ))
    # bare haft up to the collar
    elements.append(_box(
        (7.2, 5.0, 7.2), (8.8, 9.4, 8.8),
        _faces(HAFT, HAFT, HAFT, HAFT, HAFT, HAFT),
    ))
    # gold collar
    elements.append(_box(
        (6.4, 9.0, 6.4), (9.6, 9.9, 9.6),
        _faces(STUD, STUD, STUD, STUD, STUD, STUD),
    ))
    # faceted head
    elements.append(_box(
        (4.0, 9.9, 4.0), (12.0, 15.4, 12.0),
        _faces(HEAD_TOP, HEAD_BOTTOM,
               HEAD_SIDE, HEAD_SIDE, HEAD_SIDE, HEAD_SIDE),
    ))
    # four studs, one per side
    stud_boxes = [
        ((6.6, 11.4, 3.0), (9.4, 13.9, 4.0)),
        ((6.6, 11.4, 12.0), (9.4, 13.9, 13.0)),
        ((3.0, 11.4, 6.6), (4.0, 13.9, 9.4)),
        ((12.0, 11.4, 6.6), (13.0, 13.9, 9.4)),
    ]
    for (frm, to) in stud_boxes:
        elements.append(_box(frm, to, _faces(STUD, STUD, STUD, STUD, STUD, STUD)))

    # Display transforms are inherited from item/handheld: that is the transform vanilla
    # designed for items drawn in this 0..16 space, so the mace lands exactly where the
    # vanilla sprite would in both hands, the hotbar and third person.
    return {
        "parent": "item/handheld",
        "gui_light": "front",
        "textures": {"layer0": "item/mace", "particle": "item/mace"},
        "elements": elements,
    }


def java_model_files() -> dict[str, bytes]:
    return {
        "assets/minecraft/models/item/mace.json":
            json.dumps(mace_model(), indent=2).encode(),
    }
