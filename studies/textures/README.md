# Building textures: what was asked for, reused and made

The sets are in [`textures/swatches/`](../../textures/swatches), one folder per swatch.
[worldkit's palette](https://github.com/pcomans/worldkit-harness/blob/main/pipeline/kit/palette.json)
gives each its name, colour and roughness, and `texture.json` the metres one picture covers.

**We reuse before we make.** A new surface is made only when no swatch we have, in another tone or
at another size, would convince someone standing next to the wall.

## Asked for

| Asked for | Answer | Why |
| --- | --- | --- |
| Pale precast concrete with exposed quartz | made `exposed_concrete.17` | the concretes we had are smooth and clean |
| Old red brick with uneven colour | made `brick.17` | `brick.1` has one even red |
| Weathered sandstone | made `stone_terracotta.24` | all our stone was in small blocks |
| Limestone and granite in large blocks | made `stone_terracotta.18` and `.19` | the same |
| Brownstone in large blocks | another tone of the sandstone, `stone_terracotta.27` | same surface |
| Polished pink-brown granite | made `stone_terracotta.22`, without joints | nothing polished; the models have joints of their own |
| Polished silver-grey granite | another tone of it, `stone_terracotta.26` | same surface |
| Polished warm grey granite | another tone of it, `stone_terracotta.28` | same surface |
| Pale smooth granite, jointless | reuse `stone_terracotta.15` | right colour; its 2 mm specks don't show at our map size |
| Travertine | made `stone_terracotta.23`, with a white tone, `.25` | nothing banded |
| Marble cladding | reuse `stone_terracotta.25` | until a wall needs veins you can see |
| Concrete with fine upright grooves | the quartz concrete with grooves, `exposed_concrete.18` | same material |
| Sandstone without joints, for two buildings | the sandstone uncut, `stone_terracotta.30`, in one tone between them | the models have joints of their own |
| Rough basalt with light joints | cut from the slate, `stone_terracotta.32` | `stone_terracotta.7` is smooth, with dark joints |
| Brown-charcoal glass mosaic | cut from the glaze, `stone_terracotta.31` | nothing had small squares |
| Faded salmon roof tiles | another tone of `roof_tile.5`, `roof_tile.9` | same surface |
| Crimson awning canvas | another tone of the smooth paint, `painted_smooth.22` | the weave doesn't show at our map size |
| Saturated blue sign acrylic | reuse `metal_sheet.25` | same color and sheen |
| Pale salmon stucco | another tone of `painted_smooth.2`, `painted_smooth.23` | same surface |
| Dusty red-brown brick, light mortar | reuse `brick.17` | it is one |
| Dark blue-grey reflective glass | `glass.9`, a flat colour | glass has no textures |
| Brick in two colours, Flemish bond | the old brick laid in Flemish bond, `brick.18` | nothing had a pattern |
| Powder blue siding | another tone of `wood_siding.2`, `wood_siding.17` | same surface |
| Slate blue reflective glass | reuse `glass.8` | close enough in tone |
| Olive taupe siding | another tone of `wood_siding.2`, `wood_siding.18` | same surface |
| Powder blue paint, for boards modeled one by one | another tone of the smooth paint, `painted_smooth.24` | same surface |
| Dusty red precast with exposed stone | the quartz concrete in red, `exposed_concrete.20` | same surface; `exposed_concrete.9` has formwork joints |
| Dark green marble with white veins | made `stone_terracotta.33` | nothing had veins |
| Poured concrete with rain streaks, no boards | the smooth concrete `exposed_concrete.15` with streaks, `exposed_concrete.21` | same surface |
| Deep blue reflective glass | `glass.8`, a flat colour | glass has no textures |
| Slate roof | made `roof_tile.8` | the shingles are asphalt |
| Clay tile roof | reuse `roof_tile.5` | it is one |
| Dusty rose siding | another tone of `wood_siding.2`, `wood_siding.16` | same surface |
| Bright red sign enamel | reuse `metal_sheet.24` | it is one |
| Large warm limestone, 1.3 × 0.55 m | reuse `stone_terracotta.18` | close enough in size and tone |
| Dusty rose sandstone, 0.33 m courses | reuse `stone_terracotta.27` | same hue, for one turret |
| White glazed terracotta | reuse `stone_terracotta.20` | same size and glaze |
| Buff glazed terracotta | another tone of it, `stone_terracotta.29` | the cream is too light |
| Smooth buff precast, jointless | the quartz concrete made smoother, `exposed_concrete.19` | `exposed_concrete.3` has formwork joints |
| Smooth pale concrete, jointless | reuse `exposed_concrete.17` | `exposed_concrete.0` has formwork joints |
| Sky blue printed vinyl | another tone of `painted_smooth.14`, `painted_smooth.21` | same surface, less rough |
| Cobalt stained glass | `glass.7`, a flat colour | glass has no textures |
| Clear glass | reuse `glass.6` | glass has no textures |

Made without a request, because older downtown buildings need them: glazed terracotta, charcoal
granite, green copper, dark bronze and board-formed concrete.

## Tones that changed

The walls a color word stands for wear the colors measured in street photos, about half as strong as
before (2026-12-27). Those 79 swatches keep their own maps and only the base color moved:
`measured_walls` in the recipes. [worldkit's looks](https://github.com/pcomans/worldkit-harness/blob/main/docs/LOOKS.md#the-palette)
lists the colors. Beige brick shared its swatch with tan until then and now has its own, `brick.19`.

## Made from recipes

[`recipes.json`](recipes.json) has the words, the seed and the settings of each. fal's PATINA makes
the plain material. `tools/swatch-textures.py` in worldkit cuts it into blocks and matches the
colour. Every material was made from words alone, without photographs.

| Swatch | What | Blocks | One picture covers | Material |
| --- | --- | --- | --- | --- |
| `stone_terracotta.18` | pale limestone ashlar | 1.2 × 0.6 m | 3.6 m | limestone |
| `stone_terracotta.19` | grey granite ashlar | 1.2 × 0.6 m | 3.6 m | speckled granite |
| `stone_terracotta.20` | cream glazed terracotta blocks | 0.6 × 0.4 m | 2.4 m | glaze |
| `stone_terracotta.21` | polished charcoal granite | no joints | 2 m | polished granite |
| `stone_terracotta.22` | polished pink-brown granite | no joints | 2 m | polished granite |
| `stone_terracotta.26` | polished silver-grey granite | no joints | 2 m | polished granite |
| `stone_terracotta.28` | polished warm grey granite | no joints | 2 m | polished granite |
| `stone_terracotta.29` | buff glazed terracotta blocks | 0.6 × 0.4 m | 2.4 m | glaze |
| `stone_terracotta.30` | plain weathered sandstone | no joints | 2.4 m | sandstone |
| `stone_terracotta.31` | brown-charcoal glass mosaic | 25 × 25 mm | 1.5 m | glaze |
| `stone_terracotta.32` | rough charcoal ashlar, light joints | 0.6 × 0.3 m | 2.4 m | slate |
| `stone_terracotta.23` | vein cut travertine slabs | 1.5 × 0.75 m | 3 m | travertine |
| `stone_terracotta.25` | white travertine slabs | 1.5 × 0.75 m | 3 m | travertine |
| `exposed_concrete.17` | white quartz precast | no joints | 3 m | crushed quartz |
| `exposed_concrete.19` | buff smooth precast | no joints | 3 m | crushed quartz |
| `exposed_concrete.18` | ivory grooved concrete | grooves every 25 mm | 1 m | crushed quartz |
| `metal_sheet.29` | green copper | no joints | 2 m | verdigris |
| `metal_sheet.30` | dark statuary bronze | no joints | 2 m | patinated bronze |
| `roof_tile.8` | blue-grey slate | 0.25 × 0.2 m | 2 m | slate |
| `stone_terracotta.24` | weathered sandstone ashlar | 0.9 × 0.45 m | 3.6 m | sandstone |
| `stone_terracotta.27` | brownstone ashlar | 1.2 × 0.6 m | 3.6 m | sandstone |
| `brick.17` | old mottled red brick | 0.2 × 0.067 m | 2 m | old clay |
| `brick.18` | buff and cinnamon Flemish bond | 0.22 and 0.11 × 0.073 m | 2.64 m | old clay |
| `exposed_concrete.16` | board-formed concrete | no joints | 2 m | board formed concrete |
| `wood_siding.16` | dusty rose | no joints | 2 m | `wood_siding.2` |
| `painted_smooth.21` | sky blue | no joints | 2 m | `painted_smooth.14` |
| `painted_smooth.22` | crimson canvas | no joints | 2 m | `painted_smooth.14` |
| `roof_tile.9` | faded salmon clay | as `roof_tile.5` | 2 m | `roof_tile.5` |
| `painted_smooth.23` | warm salmon stucco | no joints | 2 m | `painted_smooth.2` |
| `wood_siding.17` | powder blue | as `wood_siding.2` | 2 m | `wood_siding.2` |
| `wood_siding.18` | olive taupe | as `wood_siding.2` | 2 m | `wood_siding.2` |
| `painted_smooth.24` | powder blue | no joints | 2 m | `painted_smooth.14` |
| `exposed_concrete.20` | dusty red precast, exposed stone | no joints | 3 m | crushed quartz |
| `stone_terracotta.33` | dark green veined marble slabs | 1.8 × 0.9 m | 3.6 m | green marble |
| `exposed_concrete.21` | rain-streaked warm grey concrete | no joints | 6 m | `exposed_concrete.15` |
| `brick.19` | beige brick | as `brick.8` | 2 m | `brick.8` |
