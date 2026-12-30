# Make a shopfront or an apartment building in Blender

Set the dimensions of a lot, choose the side that faces the street and give it a tenant. The same lot can carry a bakery with trays of bread, a gym with treadmills or a laundromat with stacked machines. The displays are shallow furnished spaces seen from the street. The buildings have no walkable interior.

Open a [ready-made example](examples/) or regenerate it. Each Blender download includes four collections and packed materials. The GLBs use suffixes `-0` through `-3`, from near to far.

## Build

Use Blender 5.3's Python module (bpy), fonttools, NumPy, ImageMagick 7 and Node 26. Keep this folder inside the assets checkout so the script can pack the swatches. Use a [Worldkit checkout](https://github.com/pcomans/worldkit-harness) for its palette and Blender lettering helper. Put Open Sans SemiBold in the Worldkit font cache as described below. Run in a fresh Python process from this folder. The script resets the scene for each lot.

```sh
node --test family.test.mjs levels.test.mjs
python model.py "$WORLDKIT" examples.json "$OUTPUT" --check
python model.py "$WORLDKIT" examples.json "$OUTPUT"
```

The check builds each mesh in memory and prints the triangle counts. The last command writes one editable Blender file and four GLBs per lot. Use an empty output folder. Existing files with matching names are replaced.

## Change a building

Copy one entry from [examples.json](examples.json) into a new JSON array. Give it a unique file-safe id. All lengths are metres.

- Give the outside corners counterclockwise in `outline`, without repeating the first. Each side runs from one corner to the next, starting at zero. Set `front` to the street side assigned to the tenant.
- For every side give `kind` (street, yard or party), `ground` (the two end elevations relative to the low point) and `free_above_m` (the height above which a shared wall is exposed).
- Set `height_m`, `storeys` and an integer `seed`. Reuse the seed for repeatable choices. For apartments use three to six storeys.
- Supply the mapped occupant's `tags`. For example, try `{"amenity":"restaurant","cuisine":"pizza"}`, `{"shop":"convenience"}` or `{"building":"apartments"}`. Only add `name` when known. A chain's brand key keeps the fittings consistent. The artwork contains no brand logos.
- Override any subset of `choices`. Shop controls include entry position, recess, frame construction, awning, signboard, paint, projecting sign, security grille, planting and lighting. See [the choices](layout.mjs) for every value. Apartments have [their own controls](apartments.mjs), including window pattern, bays, fire escapes, roof equipment, balconies and entrance. The weights are design guesses. The detailed dimensions of interchangeable parts are in the two JSON catalogues.

One input describes one building. Supply a single resolved tenant and frontage. The script does not assign points of interest to buildings or subdivide a multi-tenant frontage. Test steep slopes and narrow sites before use. Geometry is inferred, including all interior props. These examples are made up and do not place anything in a live world.

## Detail and materials

Level 0 is visible when the file opens. Switch collections to compare the same building at distance. The intended upper distances are 40, 120 and 400 m, followed by the last mesh. The GLBs are separate downloads. Loading distances are the responsibility of the engine.

The tile set comes from fal PATINA. [tile.json](tile.json) records the prompt and seed. The other textured walls and roofs use the asset store's existing swatches. The script uses Worldkit's Blender lettering helper for all words, including small door notices. Missing glyphs stop the build. The typeface is [Open Sans](https://github.com/googlefonts/opensans), SemiBold version 3.003, cached as `~/.worldkit-cache/fonts/OpenSans-SemiBold.ttf` (SHA-256 `4a413711684a9dd564ef0f1c10cb62b5d9f7eb6df2cff962f5341a6ecd5f64ae`). The font is not distributed here.

## Credits

Original Blender family designs by the Worldkit project, adapted from its apartment and shopfront studies. All lots in the download are fictional. The new glazed ceramic material was generated with fal PATINA. No reference photographs or font files are embedded.

3D assets by Philipp Comans (https://worldkit.build), CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Give credit and indicate changes. See [license and attribution](../../README.md).

## Runtime family

The runtime exporter targets facade layout 8. One kit covers all the
buildings in view at its distance. A block chooses a group of three
wood paints and matching canvas. The player uses those shared material
handles on the trim and awnings. It fits signs to the frontage, shop
window, bracket or awning, and locates upper suite names at the entrance.
Groups of three bays repeat across tall walls. The source keeps their
piers inside the module to avoid extra seams between instances.
The fluted and arched modules use the same grid as the glass elevations.
A double-sided lantern takes vertical lettering. The tent has a 0.50 m
run and a 0.78 m fall between the attachment rail and the hanging hem.

For low wooden buildings the four board finishes use the same timber
grain. Each loft bay includes battens and a pair of sashes. The open
version leaves its centre clear for a fitted room. A blind changes
the appearance of an unoccupied bay. An optional 1.60 m louvred
panel fills tall storeys above the windows. The 3.20 m eave
sections repeat to the wall ends. A mapped upper walk can carry a line
of 2.40 m railing sections with separate end returns. The player fits
the rail to a measured span. These parts stop at the third level of detail.

The close libraries also supply a stepped cinema canopy, sectional
service doors, raised and closed roller shutters and alternate walls behind the display shelves. Fit these
at the same distances as their shops. The 25 additional product groups
in `merchandise.py` include instruments, bolts of fabric, fish counters,
exercise mats, tattoo equipment and vehicles. A group can serve many
kinds of business. Both close levels need each mapped product key and
each character of every sign in its selected face or the shared set.

A fabric shop can line a wall with `stock-bolts`, put `stock-rolls` by
the window and use `stock-cutting` once in the room. The folded cloth
and draped cutting bench share the kit's cloth swatch. The stepped
`stock-beauty` stand holds jars, dispensers and cartons. Its bottles
use the same glass finish as the dining room. All three inserts fit
the existing 1.26 m bay at the two closest levels. The exterior
`plaster` block uses a light paint on the store's `painted_smooth.0`
swatch. The interior plaster keeps its warmer tint.

A further 25 groups cover service counters, offices, performance
venues, education and regional dishes. The closest library also
groups repeated opaque finishes on the products and the walls behind
them. Shared surface maps retain their UVs, normals and roughness.
The exporter links finished objects to the Blender scene in one pass
to avoid updating the scene for every individual glyph.

The [room openings and finishes](interiors.py) and [furniture](furniture.py)
use the same four files. A pedestal table, a chair, a place setting and a
pendant are separate pieces. A whole seating arrangement never needs a
download. The player fits the shell to a safe rectangle inside the lot
and moves the furniture at its original scale. The pivot of a loose piece
is its contact point on the floor or table. All table tops are 0.758 m
high. Stretch only the pendant cord to meet the ceiling.

The closest two levels share cross-back and bentwood chairs, a channel
banquette, two- and four-seat tables, a host stand, half curtains, a pendant
and its cord, and three potted plants. The register (`stock-orders`) is a
window insert with a 1.2 m wide counter centred 0.506 m behind its origin.
The curved case (`roomCase`), drinks cooler, packet rack and collection
shelf are loose pieces, each centred on its own footprint. This lets the
player put a till beside a deli case or a drinks cooler, or leave an aisle
for orders without setting tables. The mat belongs just inside the door.

The espresso machine, tea brewer and cup sealer stand on the work side
of a café counter. The juice blender uses the same window datum as the
register. The dipping cases join end to end at a pitch of 1.203 m. A
separate cone stand sits on one case at 1.31 m. The window ledge has a
1.032 m top. Keep the stools separate so they can turn towards the street.

The [retail fittings](retail.py) share the same profile tools and finishes.
A sales counter (`stock-checkout`) and a café register use the same terminal
and base. The clothing rail, record bins, limited editions on a trestle,
lamps, reception desk and the two general display stands are stock inserts.
Preserve the floor contact and the original scale. The taller of the two
stands belongs further inside. Their groups are present at both near
levels and are omitted at the two distant levels.

Only the closest level has table service, water tumblers, a condiment
caddy, coffee cups, cold drinks, straws, wine bottles, flowers and small
paper notices. The notices have no invented hours, prices or business
marks. The two farthest
levels show the facade alone. A private venue has double doors, screening and a
programme case or paper bills. No performance equipment sits in the window.

Up close, opaque details on a single piece with the same texture maps
and metalness share a draw through linear vertex colours. At the two middle
levels the colours share the coarser surface of each piece. Display glass, lights, canvas
and lettering keep independent materials. The distant street window
bank replaces individual displays beyond 95 m.

Run `python runtime.py "$WORLDKIT"` from this folder with the same environment plus Pillow, uharfbuzz 0.57.0 and the harness with the packed structure writer. The command regenerates four shared GLBs under `models/structures` and registers one `street-front` variant in the catalogue. The example downloads remain stand-alone Blender studies.

This layout supports multiple entrances and display windows around an irregular footprint. The two unit right triangles in `elevation.py` cover a mapped roof triangle when scaled about the foot of its altitude. This keeps roof holes open. Window wells and doors use their own street elevations. `merchandise.py` supplies the product and fitting inserts that supplement the original shop catalogue. A display name describes a reusable group of objects. The map and game decide which groups to put behind each pane. No business name or logo is part of these inserts.

The player selects one library by camera distance to the lot. From near to far the limits are 35, 95, 220 and 2000 metres. Each component can span multiple material slots. The material name has the form `component:paintL` where the digit L identifies the original authored level. Each repeated part uses the same mesh and material handles. The front faces Blender -Y. Unit walls start at their lower left street corner and extend inward along +Y. The storefront inserts and apartment windows are centred at their sill.

The two closest levels use the shared Blender lettering helper. Alongside Open Sans SemiBold, cache these two files from Google Fonts in the same directory before export.

| File | SHA-256 |
| --- | --- |
| [Arvo-Bold.ttf](https://github.com/google/fonts/blob/main/ofl/arvo/Arvo-Bold.ttf) | `6239b2edee762db0ab99343137c9ba15ae81fc843da2e76a0a395781748cc21f` |
| [Anton-Regular.ttf](https://github.com/google/fonts/blob/main/ofl/anton/Anton-Regular.ttf) | `a4ba3a92350ebb031da0cb47630ac49eb265082ca1bc0450442f4a83ab947cab` |

The player chooses Open Sans (`sans`), Arvo (`slab`) or Anton (`narrow`) from the high byte of each tenant seed modulo three. Both levels share that choice. Each key, such as `lettersans-65-690`, gives the face, Unicode scalar and advance in thousandths of an em. Names come from the map. No brand art, photographs or per-address textures are packed. The ceramic base uses the generated tile described in `tile.json`.

The two sign levels also carry a shared set of individual characters outside these three alphabets. They use the first typeface covering each character, then WenQuanYi Zen Hei for additional scripts. The source is face 0 of the WenQuanYi Zen Hei collection (SHA-256 `79c18ebe7b811951e8311bad7103ebeae8c337ed9988ea69e8a78a66cfe029b9`). Save the following font in the same cache as the other faces. Its SHA-256 is `1bbcaef30e66219dbbe2d8e361a60825fa9a0f017777167d3333a8e946a0d4b0`.

```py
from fontTools.ttLib import TTFont
from pathlib import Path
with TTFont("wqy-zenhei.ttc", fontNumber=0, recalcTimestamp=False) as font:
    font.save(Path.home()/".worldkit-cache/fonts/WenQuanYiZenHei.ttf")
```

For Bengali, cache [Noto Sans Bengali Regular 2.002](https://github.com/notofonts/noto-fonts/blob/main/hinted/ttf/NotoSansBengali/NotoSansBengali-Regular.ttf)
as `NotoSansBengali-Regular.ttf` in the same folder. Its SHA-256 is
`6300c5370cd688b0641343de4c786de6d412bb6c578d129dae75e93a0322dcab`.

The last face is `DroidSansFallbackFull.ttf` from the Android Droid
fallback fonts (Debian package `fonts-droid-fallback`, SHA-256
`acb6440a713d880a13a21b468ba7cd43f5a2b2934972e51be791c880730777b8`).
Cache it beside the other faces for half-width Japanese punctuation.
The close exports use the harness writer’s 16-bit fractional grid for
surface normals and texture coordinates. All glyph positions, advances
and triangle order retain their modelling precision.

To extend the shared alphabet, pipe one or more map extracts through
[sign-characters.mjs](sign-characters.mjs) before running the exporter.
The file stores a sorted array of Unicode code point arrays, one per
extended grapheme cluster. Every addition preserves the existing inventory.
The collector normalizes the display text to NFC and leaves the mapped
name unchanged. Spaces and directional controls require no outlines.
No names, coordinates or feature identifiers enter the alphabet.

HarfBuzz positions the components of each joined grapheme in one font.
[sign_shape.py](sign_shape.py) puts the resulting outline in a temporary
font for the same Blender lettering helper. A `cluster-` piece has one
advance and a dotted sequence of scalar values. Each occurrence on any
sign reuses that piece. No fonts are shipped. The exporter stops on a
missing shape or an oversize model. A player that understands these pieces
is required before publishing a world that uses them in names. Joining
and direction changes *between* graphemes, such as cursive Arabic runs,
are outside this implementation.

```sh
osmium export --geometry-types point,polygon -f geojsonseq "$OSM" | node sign-characters.mjs "$WORLDKIT" > "$OUTPUT/codes.json"
cp "$OUTPUT/codes.json" sign-characters.json
python runtime.py "$WORLDKIT"
node --test runtime.test.mjs family.test.mjs levels.test.mjs
```

A shared entrance has a glazed leaf, a brass directory and display windows. A shop mapped upstairs keeps its own window opening, glass and furnishings. The directory lists tenants that have no street window. Business fixtures and lettering are present at the two nearest levels, with fine print on the directory at the nearest level only.

### Shared surface maps

The first two levels reuse the asset store’s fal PATINA swatches for grain, painted siding, mineral walls, paint, zinc, brick, cloth and dusty glass, plus the glazed tile above. The exporter centres the luminance of tintable finishes before applying the component paint. Grout and glaze keep their original colour. Each image occurs once within its GLB, including when several components have the same finish.

At 35 m and closer, the kit includes colour, tangent-space normal and roughness maps. Roughness is in the green channel and blue is white so the material’s metallic factor controls metalness. The next level uses a separate 96 px colour preview. The two farthest levels use constant colours. Lettering stays solid. The exporter projects faces in metres using the swatch repeat. The player adjusts the repeat on stretched unit boxes in quarter-octave increments so similar spans share geometry. The size of each placed building stays exact.
