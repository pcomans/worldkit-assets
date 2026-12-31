"""Blender component library. Run with the harness checkout as the argument."""

import json, sys
from functools import cache
from io import BytesIO
from tempfile import TemporaryDirectory
from PIL import Image, ImageOps, ImageStat
from pathlib import Path
import bpy
import numpy as np
from fontTools.ttLib import TTFont
from sign_shape import compound_face
import apartments, parts, elevation, merchandise, interiors

root = Path(__file__).resolve().parent
sys.path.insert(0, str(Path(sys.argv[1]) / "tools/lib"))
from structure_export import Finish, write_glb, srgb

out = root.parents[1] / "models/structures"
shop = json.loads((root / "parts.json").read_text())
house = json.loads((root / "apartments.json").read_text())
name = "street-front"
paints = dict(
    iron="292b2c",
    brass="c49552",
    plaster="b3aa99",
    slate="565f65",
    chalk="e0ddcf",
    glass="374651",
    glazing="85a5b0",
    oak="885436",
    shade="423731",
    peach="c7a18b",
    green="34635d",
    glow="ffe1a0",
    rust="b64a36",
    brick="b47955",
    wine="842b39",
    jade="1a6155",
    indigo="253957",
    ochre="a2541f",
    honey="efac43",
    sage="86a051",
    coral="e57670",
    silver="afb3b3",
    canvas="325150",
    vermilion="b64a39",
    midnight="222b38",
    timberOak="705244",
    boardMist="c8c8b8",
    boardGrey="8c9390",
    boardSand="bbab92",
    boardPine="8a8775",
    seafoam="84b3a3",
    parchment="f5dea6",
    parquet="87583b",
    walnut="674333",
    soffit="766050",
    umber="392c25",
    stucco="ae8768",
    oxhide="873c30",
    moss="415445",
    bottle="2e4026",
    frost="a2aba2",
    soil="352b22",
    lichen="b3b16b",
    laurel="47623d",
    leafShadow="2a472e",
    leafTip="748442",
    terracotta="994f35",
    stoneware="917764",
    linen="cbba9a",
)
# Three weathering values and a canvas for each block. These materials
# sample the same wood and cloth swatches throughout a loaded level.
tones = {
    "ink": ["2D3030", "393C3C", "494C49", "3b3e3d"],
    "spruce": ["2A3E38", "385049", "496058", "364b44"],
    "earth": ["473E38", "584C43", "6C5D51", "645647"],
    "marine": ["303D49", "3D4D5B", "4E5F6B", "384860"],
    "oxblood": ["513638", "644545", "765351", "67423f"],
    "stone": ["B0A390", "C4B8A5", "D5C9B9", "d6cab8"],
}
shop_paints = {"trim": "45453f"}
for tone, values in tones.items():
    shop_paints.update({f"trim-{tone}{i}": value for i, value in enumerate(values[:3])})
    shop_paints["cloth-" + tone] = values[3]
paints.update(shop_paints)
roles = {}
for paint, keys in [
    ("glass", "upperGlass lobbyGlass doorShade farGlass transom glass distant pane glazing window shade"),
    ("chalk", "ink sill cornice cream bay trim sash hood surround white lintel panel stripe"),
    ("oak", "wood bread crust shelf"),
    ("glow", "lamp glow light"),
    ("green", "leaf foliage plant green bottle fabric"),
    ("canvas", "cloth"),
    ("brass", "binding key"),
    ("slate", "paving hem flash steel"),
    ("glass", "mirror screen"),
    ("iron", "frame door base black fascia mullion"),
    ("honey", "item"),
    ("wine", "garment"),
    ("indigo", "accent"),
    ("shade", "earth"),
    ("rust", "seat red fruit tomato"),
    ("brass", "metal gold pin handle"),
    ("shade", "back liner floor"),
    ("plaster", "wall stone paper counter blind"),
    ("jade", "ceramic glassGreen"),
    ("silver", "chrome shutter"),
    ("rust", "pot"),
    ("honey", "orange yellow"),
    ("coral", "pink"),
    ("indigo", "blue"),
]:
    roles.update(dict.fromkeys(keys.split(), paint))


def surface(key, color):
    if key in ("stock-bolts", "stock-rolls") and color in ("jade", "indigo", "peach", "wine", "chalk", "rust", "honey"):
        return "cloth"
    if color in ("walnut", "parquet", "umber", "soffit"):
        return "wood"
    if color in ("moss", "oxhide", "linen"):
        return "cloth"
    if color in ("stucco", "terracotta", "stoneware", "soil"):
        return "mineral"
    if color in ("frost", "bottle"):
        return "glass"
    if key == "tile":
        return "tile"
    if key == "brick":
        return "brick.1"
    if key in ("slate", "plaster"):
        return "mineral"
    if key.startswith(("board", "loft", "timber")):
        if color in ("oak", "timberOak") or key.startswith("board"):
            return "wood"
        if color in ("chalk", "plaster", "shade"):
            return "paint"
    if key in ("chalk", "peach"):
        return "wood_siding.1"
    if key.startswith("trim") or key in ("green", "iron", "indigo", "jade", "wine", "ochre"):
        return "wood"
    if (
        key.startswith("cloth-")
        or key
        in (
            "canvas",
            "valance",
            "tent",
            "stripe3",
            "hood",
            "awning",
            "marquee",
        )
        or color in ("green", "rust")
    ):
        return "cloth"
    if key.startswith("wood") and color == "slate":
        return "wood"
    return {
        "glass": "glass",
        "glazing": "glass",
        "oak": "wood",
        "iron": "zinc",
        "brass": "zinc",
        "slate": "zinc",
        "plaster": "mineral",
        "shade": "wood",
    }.get(color, "paint")


@cache
def swatch(name, level, boards=False):
    # All four board colours use the same weathered paint over wood grain.
    # Leave the coarser grain for exposed timber and other narrow trim.
    # The wall swatch has a continuous finish. A concrete panel seam
    # repeating through every plaster patch reads as a structural joint.
    if name == "mineral":
        name = "painted_smooth.0"
    folder = root.parents[1] / "textures/swatches" / (name if "." in name else "finish." + name)
    tile = name == "tile"
    repeat = 1.8 if tile else json.loads((folder / "texture.json").read_text())["tile_m"]
    size = 96 if level else (512 if name in ("tile", "painted_smooth.0", "wood", "wood_siding.1", "brick.1") else 256)

    def read(channel, pixels):
        path = root / f"tile.{channel}.png" if tile else folder / f"{channel}.png"
        with Image.open(path) as image:
            return image.convert("RGB").resize((pixels, pixels), Image.Resampling.LANCZOS)

    def encode(image, fmt="PNG"):
        buf = BytesIO()
        image.save(buf, fmt, quality=91)
        return buf.getvalue()

    base = read("basecolor", size)
    if not tile:
        # Centre the fal swatch on a light neutral so the original paints keep
        # their hue. Retain grain, water marks and irregular mineral deposits.
        gray = ImageOps.grayscale(base)
        mean = ImageStat.Stat(gray).mean[0]
        contrast = 0.68 if boards else {"painted_smooth.0": 2.4, "wood": 1.8, "glass": 1}.get(name, 1.4)
        base = gray.point(lambda x: 224 + (x - mean) * contrast).convert("RGB")
    colour = encode(base, "JPEG")
    if level:
        return Finish(repeat, colour)
    normal = read("normal", 256)
    rough = read("roughness", 128).getchannel("R")
    # glTF reads roughness from green and metallic from blue.
    white = Image.new("L", rough.size, 255)
    packed = Image.merge("RGB", (white, rough, white))
    return Finish(repeat, colour, encode(normal), encode(packed))


textures = {}
pending = []


def paint_role(key, role):
    if role == "oak" and key.startswith("timber"):
        return "timberOak"
    elif role == "edge":
        return "oak" if key.startswith("wood") else "chalk" if key == "lightDoor" else "slate"
    elif role in ("frame", "door") and key in ("lightDoor", "shadePair", "shadeTrio"):
        return "slate" if key == "lightDoor" else "iron"
    elif role in ("frame", "door") and key in ("wood4-2", "splay2"):
        return "oak"
    elif key == "lightDoor" and role == "paving":
        return "chalk"
    elif role == "shade" and key in ("shadeTrio", "shadePair", "bayBlind"):
        return "plaster"
    else:
        return role if role in paints else roles[role]


def finish_group(key, color):
    # The two zinc treatments have different metalness.
    swatch_name = surface(key, color)
    return "brass" if color == "brass" and swatch_name == "zinc" else swatch_name


@cache
def distant_roof():
    # The two far shells have no textures. Average the same albedo the
    # player projects nearby, in linear light like the final mip level.
    path = root.parents[1] / "textures/swatches/roof_flat3.0/basecolor.png"
    with Image.open(path) as image:
        counts = np.array(image.convert("RGB").histogram()).reshape(3, 256)
    linear = np.array([srgb(i / 255) for i in range(256)])
    return (counts @ linear / counts.sum(axis=1)).tolist()


def emit(key, groups, level):
    draws = [(paint_role(key, role), v, f) for role, v, f in groups if f]
    close = level == 0 and not key.startswith(("letter", "cluster-"))
    # A single-colour finish needs no per-vertex colour buffer. Join
    # paints only when they have the same maps and material properties.
    independent = ("glazing", "glow", "canvas")
    finishes = {}
    if close:
        for color, _, _ in draws:
            if color not in independent:
                finishes.setdefault(finish_group(key, color), set()).add(color)
    for color, vertices, faces in draws:
        # Distant fittings use one painted finish. Separate light sources,
        # transparent glazing, runtime colours and reusable lettering.
        batched = (
            color not in independent
            and (level in (1, 2) or (close and len(finishes[finish_group(key, color)]) > 1))
            and not key.startswith(("letter", "cluster-"))
            and key not in paints
            and key not in ("tile", "roofL", "roofR")
        )
        # Exterior render is limewashed. Keep the warmer plaster colour
        # for frames, masonry details and the insides of the rooms.
        tint = "d7d4cd" if key == "plaster" else paints[color]
        paint = [srgb(c / 255) for c in bytes.fromhex(tint)]
        if level < 2 and not key.startswith(("letter", "cluster-")):
            paint = [1.0] * 3 if key == "tile" else [min(1.0, v / srgb(224 / 255)) for v in paint]
        elif level >= 2 and key in ("roofL", "roofR"):
            paint = distant_roof()
        elif key == "tile":
            paint = [srgb(c / 255) for c in (49, 94, 104)]
        if close and batched:
            label = key + ":finish-" + finish_group(key, color) + str(level)
        elif batched:
            joined = (
                "glassJoinery" if key.startswith(("pier", "grid", "ribbon", "arcade", "fluted")) else "paint"
            )
            label = key + ":" + joined + str(level)
        else:
            label = key + ":" + color + str(level)
        mat = bpy.data.materials.get(label)
        if mat is None:
            mat = bpy.data.materials.new(label)
            mat.diffuse_color = [1.0] * 4 if batched else paint + [0.15 if color == "glazing" else 1.0]
            if color == "glow":
                mat["emissiveFactor"] = [0.92, 0.55, 0.19]
            mat.roughness = 0.24 if not batched and color in ("glass", "glazing") else 0.72
            if level < 2 and not key.startswith(("letter", "cluster-")):
                name = "paint" if batched and not close else surface(key, color)
                textures[label] = swatch(name, level, key.startswith("board"))
                mat.metallic = (0.72 if color == "brass" else 0.32) if name == "zinc" else 0.0
                if not level:
                    mat.roughness = 1.0
        mesh = bpy.data.meshes.new(label)
        mesh.from_pydata(vertices, [], faces)
        mesh.update()
        mesh.materials.append(mat)
        if batched:
            colors = mesh.color_attributes.new("COLOR_0", "FLOAT_COLOR", "POINT")
            colors.data.foreach_set(
                "color", np.tile(np.array(paint + [1.0], dtype=np.float32), len(vertices))
            )
        obj = bpy.data.objects.new(label, mesh)
        # Lettering evaluates the dependency graph for each glyph. Keep
        # finished pieces out of that graph until every glyph is ready.
        pending.append(obj)


CORE = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789&.-'’+!,éñáíóúüÉè()/:#@%?âæàçêëôöøùûÿÁÍÓÚÑÜÃãÀÈÇÊÔÄÖÅåß–“”‘·×$"
FONTS = {"sans": "OpenSans-SemiBold.ttf", "slab": "Arvo-Bold.ttf", "narrow": "Anton-Regular.ttf"}
FONT_DIR = Path("~/.worldkit-cache/fonts").expanduser()


@cache
def extra_letters():
    # The authoring input contains individual graphemes, never names.
    sequences = json.loads((root / "sign-characters.json").read_text())
    if not all(isinstance(row, list) and row for row in sequences):
        raise ValueError("sign-characters.json expects one code point array per grapheme")
    codes = list(map(tuple, sequences))
    if codes != sorted(set(codes)):
        raise ValueError("expected unique sorted character sequences")
    missing = set(codes) - {(ord(c),) for c in CORE}
    assignments = {}
    for filename in [
        *FONTS.values(),
        "WenQuanYiZenHei.ttf",
        "NotoSansBengali-Regular.ttf",
        "DroidSansFallbackFull.ttf",
    ]:
        with TTFont(FONT_DIR / filename, lazy=True) as font:
            cmap = font.getBestCmap()
            supported = sorted(seq for seq in missing if all(n in cmap for n in seq))
            if supported:
                assignments[filename] = ["".join(map(chr, seq)) for seq in supported]
                missing.difference_update(supported)
    if missing:
        raise ValueError(f"no sign font for character sequences {sorted(missing)}")
    return assignments


@cache
def printed(char, filename):
    # Use the front cap of the same Blender lettering for printed type.
    # Raised type remains on the close-up primary alphabets.
    vertices, faces = parts.ink(char, 1, 1, filename)
    return vertices, [f for f in faces if all(vertices[i][2] > 0.99 for i in f)]


def alphabet(level, face, filename, chars=CORE, joined=None):
    # The lettering helper centres visible ink. Restore the font baseline and
    # side bearings in em units. The player only needs the advance in 1/1000 em.
    with TTFont(FONT_DIR / filename) as font:
        em = font["head"].unitsPerEm
        cmap = font.getBestCmap()
        for char in chars:
            glyph = cmap[ord(char)]
            g = font["glyf"][glyph]
            g.recalcBounds(font["glyf"])
            height = (g.yMax - g.yMin) / em
            x, z = (g.xMin + g.xMax) / (2 * em), (g.yMin + g.yMax) / (2 * em)
            if level or face == "shared":
                v, f = printed(char, filename)
            else:
                v, f = parts.ink(char, 1, 3, filename)
                # The back of a raised letter is buried in its fascia.
                f = [indices for indices in f if any(v[i][2] > 0.01 for i in indices)]
            if not f:
                raise ValueError(f"{filename}: no face for U+{ord(char):04X}")
            advance = round(1000 * font["hmtx"][glyph][0] / em)
            # The same four solid paints serve all glyphs. Sampling them here
            # keeps the palette in the file without another copy of the text.
            ink = ("chalk", "iron", "wine", "honey")[ord(char) % 4]
            key = "cluster-" + ".".join(str(ord(c)) for c in joined) if joined else f"letter{face}-{ord(char)}"
            emit(
                f"{key}-{advance}",
                [(ink, [(x + a * height, -c * 0.055, z + b * height) for a, b, c in v], f)],
                level,
            )


def level_file(level, reach):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    # A unit of wall has its origin at the lower left corner of the front.
    for key in ["roofL", "roofR"]:
        emit(key, elevation.roof(level, key == "roofL"), level)
    for color in [
        "plaster",
        "slate",
        "chalk",
        "iron",
        "green",
        "peach",
        "boardMist",
        "boardSand",
        "boardGrey",
        "boardPine",
        "tile",
        "brick",
        "indigo",
        "wine",
        "jade",
        "ochre",
        *shop_paints,
    ]:
        if level == 3 and (color == "tile" or color in shop_paints):
            continue
        m = parts.Mesh(level)
        m.box("chalk" if color == "tile" else color, 0, 1, 0, 1, 0, 1)
        emit(color, m.finish(), level)
    for key in ["baySolo", "pair", "trio", "portal", "crownLR", "iron", "stairR"]:
        if level == 3:
            continue
        emit("landing" if key == "iron" else key, apartments.make(key, house[key], level), level)
    if level == 2:
        emit("streetBay", elevation.street_bay(level), level)
    if level < 3:
        emit("loftPair", elevation.loft_window(level, False), level)
        emit("loftBlind", elevation.loft_window(level, False, True), level)
        emit("loftVent", elevation.loft_vent(level), level)
        if level < 2:
            emit("loftRoom", elevation.loft_window(level, True), level)
        emit("timberEave", elevation.timber_eave(level), level)
        emit("timberRail", elevation.timber_gallery(level, False), level)
        emit("timberEnd", elevation.timber_gallery(level, True), level)
        emit("ticketCanopy", elevation.ticket_canopy(level), level)
        emit("belt", elevation.belt(level), level)
        for kind in ("pier", "grid", "ribbon", "arcade", "fluted"):
            for rows in (1, 3):
                emit(kind + str(rows), elevation.upper_storeys(level, kind, rows), level)
        for key in ["steel4-2", "wood4-2", "wide4-2", "stripe3", "sash"]:
            emit(key, parts.make(key, shop[key], level), level)
        for label, key in [("awning", "canvas3"), ("hood", "hood3"), ("roller", "roller4-2")]:
            emit(label, parts.make(key, shop[key], level), level)
        emit("tent", elevation.tent(level), level)
        emit("marquee", elevation.marquee(level), level)
        valance = dict(shop["canvas3"], width=4.0, depth=1.02, skirt=0.39, fall=0.32)
        emit("valance", parts.make("valance", valance, level), level)
        lighter = dict(shop["shallow2"], leaf=1.21, notice="hours", head=2.38, depth=0.425)
        for key in ["shallow2", "splay2", "lightDoor"]:
            emit(key, elevation.door(level, lighter if key == "lightDoor" else shop[key], key), level)
        for unit, amount in (("pair", 0.56), ("trio", 0.38)):
            c = dict(house[unit], shade=amount)
            emit("shade" + unit.title(), apartments.make(unit, c, level), level)
        emit("fanlight", elevation.fanlight(level), level)
        for key in ("blind", "curtain"):
            emit(key, elevation.blind(level, key == "curtain"), level)
    if level < 2:
        if not level:
            emit("gate", parts.make("gate4-2", shop["gate4-2"], level), level)
        emit("lamp", elevation.lamp(level), level)
        emit("directory", elevation.directory(level), level)
        emit("shopPier", elevation.shop_pier(level), level)
        for key, door in (("garageBay", "sectional"), ("garageLift", "lift"), ("garageRoll", "roll")):
            emit(key, elevation.garage_bay(level, door), level)
        emit("screen", elevation.screen(level), level)
        emit("scroll", elevation.scroll(level), level)
        emit("lantern", elevation.lantern(level), level)
        emit("hanging", elevation.hanging(level), level)
        emit("frameBoard", elevation.frame_board(level), level)
        emit("decal", elevation.decal(level), level)
        emit("suiteWell", elevation.suite_well(level), level)
        emit("suiteSash", elevation.glazed(parts.make("sash", shop["sash"], level)), level)
        for key in ["baySolo", "pair", "trio"]:
            unit = apartments.make(key, house[key], level)
            label = "Bay" if key == "baySolo" else key.title()
            emit("suite" + label, elevation.glazed(unit), level)
            if key == "baySolo":
                emit("bayDrapes", elevation.bay_drapes(level, unit), level)
                emit("bayBlind", apartments.make(key, dict(house[key], shade=0.41), level), level)
        for kind in (
            "Cafe",
            "Dining",
            "Lunch",
            "Shop",
            "Studio",
            "Study",
            "Slats",
            "Hearth",
            "Drapes",
            "Cellar",
            "Atelier",
            "Gallery",
            "Workshop",
            "Kitchen",
            "Stage",
        ):
            emit("back" + kind, elevation.backdrop(level, kind), level)
        for key in shop:
            if key.startswith(("stock-", "blade-")) or key in ("pot", "menu"):
                emit(key, parts.make(key, shop[key], level), level)
        for key, groups in interiors.make(level, shop):
            emit(key, groups, level)
        for key, groups in merchandise.make(level):
            emit(key, groups, level)
        for face, filename in FONTS.items():
            alphabet(level, face, filename)
        for filename, glyphs in extra_letters().items():
            alphabet(level, "shared", filename, [s for s in glyphs if len(s) == 1])
            for s in glyphs:
                if len(s) > 1:
                    font = compound_face(FONT_DIR / filename, s, Path(temp))
                    alphabet(level, "shared", font, s[0], joined=s)
    for obj in pending:
        bpy.context.collection.objects.link(obj)
    pending.clear()
    # Leave geometry exact. Trimming sub-texel UV and normal noise makes
    # room for more shared scripts in the two levels that carry signs.
    model = write_glb(
        out / f"{name}-{level}.glb",
        list(bpy.context.scene.objects),
        textures,
        surface_bits=16 if level < 2 else None,
    )
    return dict(model, until_m=reach)


with TemporaryDirectory() as temp:
    lods = [level_file(i, reach) for i, reach in enumerate([35, 95, 220, 2000])]
path = out / "library.json"
catalogue = json.loads(path.read_text())
catalogue["variants"] = [v for v in catalogue["variants"] if v["name"] != name]
catalogue["variants"].append(dict(name=name, config=dict(family="facade", layout=8), lods=lods, collision=[]))
path.write_text(json.dumps(catalogue, indent=2, ensure_ascii=False) + "\n")
