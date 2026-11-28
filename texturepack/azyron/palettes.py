"""Colour palettes.

Values are sampled from the vanilla colour families (diamond cyan, gold yellow, iron grey,
netherite brown-black, the sixteen dye colours, the vanilla ore minerals...) so that the pack
keeps Minecraft's natural colour identity while the *shapes* are drawn by us.
"""

from .canvas import hx, mix, shade, RGBA

# --------------------------------------------------------------------------- tool materials

MATERIALS: dict[str, dict[str, RGBA]] = {
    "wooden": {
        "hi": hx("#C29A5C"),
        "mid": hx("#A67C43"),
        "lo": hx("#7A5528"),
        "dark": hx("#5A3D1B"),
    },
    "stone": {
        "hi": hx("#A8A8A8"),
        "mid": hx("#8C8C8C"),
        "lo": hx("#6E6E6E"),
        "dark": hx("#545454"),
    },
    "iron": {
        "hi": hx("#F2F2F2"),
        "mid": hx("#D3D3D3"),
        "lo": hx("#A7A7A7"),
        "dark": hx("#7E7E7E"),
    },
    "golden": {
        "hi": hx("#FFF06A"),
        "mid": hx("#F7D53C"),
        "lo": hx("#D2A21C"),
        "dark": hx("#9C730E"),
    },
    "diamond": {
        "hi": hx("#8BFAF0"),
        "mid": hx("#4FE0D2"),
        "lo": hx("#2FB6AC"),
        "dark": hx("#1F8A84"),
    },
    "netherite": {
        "hi": hx("#6E5952"),
        "mid": hx("#503F3A"),
        "lo": hx("#392C28"),
        "dark": hx("#241B18"),
    },
}

TOOL_MATERIALS = ["wooden", "stone", "iron", "golden", "diamond", "netherite"]
ARMOR_MATERIALS = ["leather", "chainmail", "iron", "golden", "diamond", "netherite"]

ARMOR: dict[str, dict[str, RGBA]] = {
    "leather": {"hi": hx("#C68642"), "mid": hx("#9C5F2E"), "lo": hx("#7A4620"), "dark": hx("#4E2C13")},
    "chainmail": {"hi": hx("#C6C6D0"), "mid": hx("#9B9BAA"), "lo": hx("#73737F"), "dark": hx("#4A4A55")},
    "iron": {"hi": hx("#F4F4F4"), "mid": hx("#D6D6D6"), "lo": hx("#ABABAB"), "dark": hx("#808080")},
    "golden": {"hi": hx("#FFF07A"), "mid": hx("#F8D64A"), "lo": hx("#D2A21C"), "dark": hx("#9C730E")},
    "diamond": {"hi": hx("#93FCF2"), "mid": hx("#55E4D6"), "lo": hx("#32B9AE"), "dark": hx("#1F8A84")},
    "netherite": {"hi": hx("#71605A"), "mid": hx("#544541"), "lo": hx("#3C312D"), "dark": hx("#241B18")},
}

# Handle / haft wood shared by every tool.
WOOD = {
    "hi": hx("#B08A50"),
    "mid": hx("#8F6B3A"),
    "lo": hx("#6B4E26"),
    "dark": hx("#4A3418"),
}

# --------------------------------------------------------------------------- food

FOOD = {
    "apple": {"hi": hx("#E2453F"), "mid": hx("#C3272B"), "lo": hx("#95201F"), "dark": hx("#661414")},
    "gold_apple": {"hi": hx("#FFF8A8"), "mid": hx("#F6DE55"), "lo": hx("#D5AE22"), "dark": hx("#9C7A0E")},
    "leaf": {"hi": hx("#79C34A"), "mid": hx("#519A2F"), "lo": hx("#3A7222"), "dark": hx("#254C16")},
    "steak": {"hi": hx("#C87149"), "mid": hx("#A85632"), "lo": hx("#843F23"), "dark": hx("#5C2A16")},
    "fat": {"hi": hx("#F0CFA6"), "mid": hx("#DCAF80"), "lo": hx("#B98A5C")},
    "pork": {"hi": hx("#F0A8A0"), "mid": hx("#D97C74"), "lo": hx("#B05752"), "dark": hx("#7E3936")},
    "chicken": {"hi": hx("#F5C48C"), "mid": hx("#DBA067"), "lo": hx("#B67A44"), "dark": hx("#8A5528")},
    "mutton": {"hi": hx("#DE8E7A"), "mid": hx("#BE6A57"), "lo": hx("#984C3B"), "dark": hx("#6C3227")},
    "fish": {"hi": hx("#CFD8D2"), "mid": hx("#A9B6B2"), "lo": hx("#859390"), "dark": hx("#5E6B69")},
    "salmon": {"hi": hx("#F0836B"), "mid": hx("#D4604B"), "lo": hx("#AC4634"), "dark": hx("#7C2C20")},
    "bread": {"hi": hx("#D9A45E"), "mid": hx("#BD8341"), "lo": hx("#99662C"), "dark": hx("#6E461A")},
    "carrot": {"hi": hx("#F5A23C"), "mid": hx("#DD7F22"), "lo": hx("#B25E15"), "dark": hx("#7E410C")},
    "potato": {"hi": hx("#D9BC6B"), "mid": hx("#C2A24F"), "lo": hx("#9C7F36"), "dark": hx("#6F5822")},
    "cookie": {"hi": hx("#C98A4B"), "mid": hx("#AC6E33"), "lo": hx("#875022"), "dark": hx("#4A2A10")},
    "kelp": {"hi": hx("#6E9C4A"), "mid": hx("#527C33"), "lo": hx("#3C5C24"), "dark": hx("#274017")},
    "chorus": {"hi": hx("#B49BC4"), "mid": hx("#96789F"), "lo": hx("#755A80"), "dark": hx("#4F3B58")},
    "egg": {"hi": hx("#F7EBD2"), "mid": hx("#E8D6B4"), "lo": hx("#C7B08C"), "dark": hx("#9A8163")},
}

# --------------------------------------------------------------------------- blocks

STONE = {"hi": hx("#9C9C9C"), "mid": hx("#828282"), "lo": hx("#6C6C6C"), "dark": hx("#585858")}
DEEPSLATE = {"hi": hx("#6A6A70"), "mid": hx("#54545A"), "lo": hx("#43434A"), "dark": hx("#32323A")}
NETHERRACK = {"hi": hx("#8C4343"), "mid": hx("#733434"), "lo": hx("#5C2727"), "dark": hx("#421A1A")}
END_STONE = {"hi": hx("#E3E3B8"), "mid": hx("#D2D2A0"), "lo": hx("#B4B483"), "dark": hx("#8F8F63")}
DIRT = {"hi": hx("#9B7350"), "mid": hx("#866044"), "lo": hx("#6E4E37"), "dark": hx("#553A28")}
SAND = {"hi": hx("#E4DDB1"), "mid": hx("#D6CD9B"), "lo": hx("#C0B584"), "dark": hx("#A29868")}
GRAVEL = {"hi": hx("#9E9490"), "mid": hx("#877D7A"), "lo": hx("#6F6663"), "dark": hx("#544C4A")}
PLANKS_OAK = {"hi": hx("#C2A06A"), "mid": hx("#AE8A52"), "lo": hx("#93713D"), "dark": hx("#6E5229")}
PLANKS_DARK = {"hi": hx("#8A6A45"), "mid": hx("#755734"), "lo": hx("#5C4226"), "dark": hx("#402C18")}
OBSIDIAN = {"hi": hx("#4A3A63"), "mid": hx("#33254A"), "lo": hx("#211734"), "dark": hx("#150E22")}
MAGMA = {"hi": hx("#F2A03C"), "mid": hx("#C4641C"), "lo": hx("#8C3A0C"), "dark": hx("#4A1A05")}
GLOWSTONE = {"hi": hx("#FBE79C"), "mid": hx("#E3BE62"), "lo": hx("#BC8F37"), "dark": hx("#8A6220")}
PRISMARINE = {"hi": hx("#8FD3C0"), "mid": hx("#6FBBA6"), "lo": hx("#559B88"), "dark": hx("#3B7264")}
SEA_LANTERN = {"hi": hx("#D3F2E6"), "mid": hx("#A8DFCE"), "lo": hx("#7CBBA8"), "dark": hx("#548A7A")}
AMETHYST = {"hi": hx("#D7B6EC"), "mid": hx("#B183D4"), "lo": hx("#8A5DB0"), "dark": hx("#5D3B7C")}
SCULK = {"hi": hx("#2E4550"), "mid": hx("#223642"), "lo": hx("#182831"), "dark": hx("#0F1B22")}

# Vanilla dye colours (wool / bed / concrete wool family).
WOOL: dict[str, RGBA] = {
    "white": hx("#E9ECEC"),
    "orange": hx("#F07613"),
    "magenta": hx("#BD44B3"),
    "light_blue": hx("#3AAFD9"),
    "yellow": hx("#F8C627"),
    "lime": hx("#70B919"),
    "pink": hx("#ED8DAC"),
    "gray": hx("#3E4447"),
    "light_gray": hx("#8E8E86"),
    "cyan": hx("#158991"),
    "purple": hx("#792AAC"),
    "blue": hx("#35399D"),
    "brown": hx("#724728"),
    "green": hx("#546D1B"),
    "red": hx("#A12722"),
    "black": hx("#141519"),
}

# Ore minerals as they read inside stone.
MINERALS: dict[str, dict[str, RGBA]] = {
    "coal": {"hi": hx("#4A4A4A"), "mid": hx("#2E2E2E"), "lo": hx("#1C1C1C"), "spark": hx("#6A6A6A")},
    "iron": {"hi": hx("#F0CBB0"), "mid": hx("#D8AF93"), "lo": hx("#B98E72"), "spark": hx("#FBE7D8")},
    "copper": {"hi": hx("#F2A184"), "mid": hx("#E77C56"), "lo": hx("#C05F3C"), "spark": hx("#FFC9AE")},
    "gold": {"hi": hx("#FFF074"), "mid": hx("#FCEE4B"), "lo": hx("#D9BB22"), "spark": hx("#FFFBD0")},
    "redstone": {"hi": hx("#FF5A5A"), "mid": hx("#E01F1F"), "lo": hx("#A81515"), "spark": hx("#FF9A9A")},
    "lapis": {"hi": hx("#4E7BE0"), "mid": hx("#2A56C6"), "lo": hx("#1B3B96"), "spark": hx("#8FB0F2")},
    "diamond": {"hi": hx("#A6FFF5"), "mid": hx("#5DECDE"), "lo": hx("#2FB6AC"), "spark": hx("#E8FFFD")},
    "emerald": {"hi": hx("#5BFF9C"), "mid": hx("#17DD62"), "lo": hx("#0FA945"), "spark": hx("#C4FFD8")},
    "quartz": {"hi": hx("#FBFAF2"), "mid": hx("#E8DFD5"), "lo": hx("#C7BCAE"), "spark": hx("#FFFFFF")},
    "amethyst": {"hi": hx("#E6CBF6"), "mid": hx("#B183D4"), "lo": hx("#8A5DB0"), "spark": hx("#F6EBFF")},
}

INK = hx("#1E1E1E")
INK_SOFT = hx("#2B2B2B")


def wool_shades(color: RGBA) -> dict[str, RGBA]:
    """Wool is the base dye colour plus a woven highlight/shadow."""
    return {
        "hi": mix(color, (255, 255, 255, 255), 0.22),
        "mid": color,
        "lo": shade(color, 0.84),
        "dark": shade(color, 0.68),
    }
