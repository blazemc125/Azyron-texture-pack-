# Azyron PvP — resource pack

A PvP texture pack for **Minecraft: Java Edition** and **Minecraft: Bedrock/PE**, generated
entirely from code in this folder. Every pixel is original artwork drawn by
`azyron/` — nothing is copied from Mojang's assets. Shapes follow vanilla's silhouettes and
layouts, and the palettes follow vanilla's colour families (diamond cyan, gold yellow, iron
grey, netherite brown-black, the sixteen dye colours, the ore minerals), so the pack keeps
Minecraft's natural colours instead of applying a filter.

## Download

| Edition | File | Size |
|---|---|---|
| Java Edition 1.21 – 1.21.11+ | [`releases/AzyronPvP-1.0.0-Java.zip`](releases/AzyronPvP-1.0.0-Java.zip) | ~0.45 MB |
| Bedrock / PE | [`releases/AzyronPvP-1.0.0-Bedrock.mcpack`](releases/AzyronPvP-1.0.0-Bedrock.mcpack) | ~0.23 MB |

## Install — Java Edition

1. Drop `AzyronPvP-1.0.0-Java.zip` into `.minecraft/resourcepacks/`
   (do **not** unzip it, do **not** rename it: Minecraft accepts the `.zip` as-is).
2. `Options → Resource Packs`, move **Azyron PvP** to the right-hand column, click **Done**.
3. Recommended: `Options → Video Settings` → turn **Graphics: Fancy**, **Clouds: Fast or off**
   and keep **Mipmap Levels** at 4 for the crispest short swords.

If the pack shows as incompatible in a very new snapshot, the loader ignores the format hint
only — enable it anyway. `pack.mcmeta` declares `pack_format 34` plus `min_format`/`max_format`
so 1.21, 1.21.4, 1.21.8, 1.21.11 and 26.x all accept it.

## Install — Bedrock / Pocket Edition

- **Windows / Android / iOS:** double-click or share the `.mcpack` with Minecraft — it imports
  itself. Then `Settings → Global Resources → My Packs → Azyron PvP → Activate`.
- **Manual (Android):** unzip into
  `Android/data/com.mojang.minecraftpe/files/games/com.mojang/resource_packs/`
- **Manual (Windows):** unzip into
  `%localappdata%\Packages\Microsoft.MinecraftUWP_8wekyb3d8bbwe\LocalState\games\com.mojang\resource_packs\`
- Works in worlds and on servers (server resource-pack URL or the pack enabled in the world).

## What is inside

**467 textures, 153 of them animated** (Java; Bedrock ships 366 textures with 50 flipbook
animations, see the platform notes below).

### Tools — animated, short swords
All 30 tools: wooden, stone, iron, golden, diamond and netherite swords, pickaxes, axes,
shovels and hoes. Swords are **short** (7 px blade instead of 10) for better screen coverage,
every tool carries a slow travelling sheen so it reads as alive without flashing.

### Armour — animated
All 24 pieces (leather, chainmail, iron, golden, diamond, netherite × helmet, chestplate,
leggings, boots) with a slow highlight sweep across the plating.

### Food — animated
Apple, golden apple, enchanted golden apple, raw/cooked beef, porkchop, chicken, mutton, rabbit,
cod, salmon, bread, cookie, carrot, golden carrot, potato, baked potato, poisonous potato,
pumpkin pie, melon slice, sweet berries, glow berries, dried kelp, chorus fruit, cake, honey
bottle.

### Weapons and items — animated
Ender pearl (swirling core), ender eye, experience bottle, bow + 3 pull stages, crossbow +
3 pull stages + loaded, arrow, spectral arrow, tipped arrow parts, trident, totem of undying,
nether star, end crystal, fire charge, wind charge, snowball, egg, potions (drinkable, splash,
lingering + overlay), shield, gems (diamond, emerald, lapis, amethyst shard, echo shard, quartz,
prismarine), ingots (iron, gold, copper, netherite, netherite scrap), blaze rod, blaze powder,
glowstone dust, redstone, gunpowder, ghast tear, slime ball, heart of the sea, **mace**.

### The 3D mace
`assets/minecraft/models/item/mace.json` replaces the flat sprite with real geometry: wrapped
grip, gold collar, faceted head and four studs, UV-mapped onto a 32×32 animated atlas, fed
through the normal item pipeline so it renders correctly in the hotbar, inventory, both hands
and third person. Display transforms are tuned so it does not clip or oversize.

### Blocks, ores and BedWars
Stone, cobblestone, stone bricks, deepslate, cobbled deepslate, dirt, sand, gravel, oak planks,
end stone, netherrack, obsidian, crying obsidian, magma, glowstone, sea lantern, prismarine,
amethyst, sculk, ancient debris, bedrock, glass, glass pane, TNT (three faces), and the metal
blocks (iron, gold, diamond, emerald, netherite, lapis, redstone).

Every ore — coal, iron, copper, gold, redstone, lapis, diamond, emerald, including all deepslate
variants, plus nether gold and nether quartz — has a slow sparkle that never flashes.

All **16 wool colours** with a woven pattern and all **64 bed textures** (head/foot × top/side ×
16 colours) for BedWars.

### Environment
Animated water (still + flow, with the alpha lowered so water is clear), lava (still + flow),
**low fire** and soul fire (flames stay in the bottom half of the tile), nether portal, 7 leaf
types (kept neutral grey so biome tinting still produces the vanilla colours), grass top/side/
overlay, tall grass, fern, sugar cane, vine, lily pad, 12 flowers, wheat 0-7, carrots, potatoes
and beetroots, sun, moon phases, rain and snow.

### Effects and particles
Improved enchanted glint (item + entity), smaller and cleaner particle sets: critical hits,
sweep, explosion, flame, soul flame, lava, smoke, spell, potion swirl, spark, splash, heart,
note, bubble, glint, end rod, glow and shadow.

### HUD and transparent containers
- **Transparent inventory, crafting table, furnace, chest, shulker box, dispenser, hopper and
  anvil**: the panel interior is fully transparent (alpha 0) so the world stays visible; slots
  keep a translucent plate plus a 1 px frame so items, counts and tooltips stay readable.
- Custom hotbar, hotbar selection, off-hand slots, XP bar, heart set (23 states: normal, half,
  blinking, poisoned, withered, frozen, absorbing, hardcore, vehicle), hunger set, armour set,
  air bubbles, and a slim PvP crosshair with the attack indicator.
- The pack targets 1.21+ (the HUD moved to `gui/sprites/` in 1.20.2); the old `icons.png`
  sheet is deliberately not shipped, so it cannot misalign on legacy clients.

## Platform notes (deliberate, not accidental)

These are hard limits of the two platforms; the pack does what each one supports.

| Feature | Java | Bedrock |
|---|---|---|
| Animated item textures | yes (`.mcmeta`) | **no** — Bedrock only animates block textures through `flipbook_textures.json`, so item sprites ship as single frames (a tall strip would render squashed) |
| Animated block/environment | yes | yes (50 flipbook entries) |
| 3D mace | yes (item model geometry) | **no** — Bedrock renders items as flat sprites unless a custom attachable is installed, which changes held-item behaviour; the Bedrock icon is a painted 3D-style sprite |
| Worn armour layers | vanilla layers (entity textures cannot be animated without OptiFine/mods) | same |
| Particles | custom particle set | vanilla sheet (Bedrock draws particles from one atlas we do not rebuild) |
| Transparent containers | yes, full | panel textures made translucent (`dialog_background_opaque`), HUD restyled |
| Custom crosshair | yes | vanilla (Bedrock's crosshair lives inside a shared `gui/icons.png` sheet; overwriting it would remove other icons) |

No shaders and no mods are required; vanilla mipmap and clamp behaviour is unchanged.

## What was tested before shipping

`texturepack/azyron/verify.py` runs on every build and fails the build on any problem:

- both archives open and pass a CRC test; `pack.mcmeta` / `manifest.json` parse, and the
  format fields (`pack_format`, `supported_formats`, `min_format`, `max_format`) are present;
- every `.png.mcmeta` has a matching PNG whose height is an exact multiple of the frame size,
  at least two frames, and no frame index past the strip;
- every Bedrock `flipbook_textures.json` entry points at a real strip; every animated block
  strip is listed; item textures are all square (a tall strip there would smear);
- the fixed-size HUD sprites are exactly the size the game expects (crosshair 15×15, hotbar
  182×22, XP bar 182×5, hearts/hunger/armour 9×9, containers 256×256);
- every texture a model references resolves to a file inside the pack, and the mace model has
  a non-empty element list;
- every registered block texture really lives under `textures/block` (this check caught five
  plant textures that had been filed as items).

Both packs were also rendered through the preview pipeline: `preview/check_transparent_inventory.png`
shows the inventory composited over a world backdrop (slots readable, world visible), and
`preview/*.png` are contact sheets of every generated texture.

## Performance

- 16×16 textures, 8–32 frame animations at 1–4 ticks per frame; the whole Java pack is
  ~0.45 MB compressed and ~360 KB of texture data, the Bedrock pack ~0.23 MB.
- Explosion particles are rendered at 64×64 instead of 128×128; pulse animations never exceed
  a 0.5 alpha swing so they do not distract during a fight.
- Nothing uses oversized atlases, so memory stays in the same range as vanilla on low-end
  devices.

## Rebuild from source

```bash
cd texturepack
python -m venv ../.venv && ../.venv/bin/pip install -r requirements.txt   # Pillow only
../.venv/bin/python build.py
```

`build.py` regenerates both packs into `releases/`, re-validates every JSON, every
`.png.mcmeta` against its strip, every Bedrock flipbook entry, the exact HUD sprite sizes, and
writes preview contact sheets into `preview/`. Exit code is non-zero if anything fails.

```
texturepack/
├── build.py                 # build + validate + previews
├── requirements.txt
├── azyron/
│   ├── canvas.py            # pixel primitives, seamless noise, colour helpers
│   ├── palettes.py          # vanilla colour families
│   ├── sdf.py               # distance-field shapes -> bevelled pixel art
│   ├── registry.py          # every sprite: path, size, frames, per-edition flags
│   ├── art_items.py         # tools + armour
│   ├── art_food.py          # food
│   ├── art_misc.py          # weapons, gems, potions, 3D mace atlas
│   ├── art_blocks.py        # stone, ores, metal, wool, beds, TNT, glass
│   ├── art_env.py           # water, lava, fire, portal, leaves, plants, sky
│   ├── art_gui.py           # containers + HUD
│   ├── art_particles.py     # particles + glint
│   ├── models.py            # the 3D mace model
│   ├── icon.py              # pack.png / pack_icon.png
│   ├── java_pack.py         # Java builder (pack.mcmeta, strips, mcmeta)
│   ├── bedrock_pack.py      # Bedrock builder (manifest, flipbook, UI)
│   └── verify.py            # structural validation
├── releases/                # the two installable packs
├── preview/                 # contact sheets of every texture
└── generated/               # unpacked trees (not committed)
```

## Credits and licence

Artwork, models and generators: Azyron. Not affiliated with Mojang or Microsoft.
Pack content is released under CC-BY-4.0; the generator code follows the repository licence.
