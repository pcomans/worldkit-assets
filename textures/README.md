# Building textures

One folder per swatch in [`swatches/`](swatches): base colour, normal (OpenGL, green up) and
roughness, 1024 pixels, tileable. `texture.json` gives the metres one picture covers.
[worldkit's palette](https://github.com/pcomans/worldkit-harness/blob/main/pipeline/kit/palette.json)
gives each swatch its name, colour and roughness.

**We reuse before we make.** A new surface is made only when no swatch we have, in another tone or
at another size, would convince someone standing next to the wall. This page records what was
asked for, what was reused and what was made.

## Asked for

| Asked for | Answer | Why |
| --- | --- | --- |
| Pale precast concrete with exposed quartz | made `exposed_concrete.17` | the concretes we had are smooth and clean |
| Old red brick with uneven colour | made `brick.17` | `brick.1` has one even red |
| Weathered sandstone | made `stone_terracotta.24` | all our stone was in small blocks |
| Limestone and granite in large blocks | made `stone_terracotta.18` and `.19` | the same |
| Polished pink-brown granite | made `stone_terracotta.22`, with a charcoal tone, `.21` | nothing polished |
| Travertine | made `stone_terracotta.23`, with a white tone, `.25` | nothing banded |
| Marble cladding | reuse `stone_terracotta.25` | until a wall needs veins you can see |
| Slate roof | made `roof_tile.8` | the shingles are asphalt |
| Clay tile roof | reuse `roof_tile.5` | it is one |
| Clear glass | reuse `glass.6` | glass has no textures |

Made without a request, because the city's older buildings need them: glazed terracotta, green
copper, dark bronze and board-formed concrete.

## Made from recipes

[`recipes.json`](recipes.json) has the words, the seed and the settings of each. fal's PATINA makes
the plain material, and `tools/swatch-textures.py` in worldkit cuts it into blocks and matches the
colour. Every surface was made from words alone, without photographs.

| Swatch | What | Blocks | One picture covers | Material |
| --- | --- | --- | --- | --- |
| `stone_terracotta.18` | pale limestone ashlar | 1.2 × 0.6 m | 3.6 m | limestone |
| `stone_terracotta.19` | grey granite ashlar | 1.2 × 0.6 m | 3.6 m | speckled granite |
| `stone_terracotta.20` | cream glazed terracotta blocks | 0.6 × 0.4 m | 2.4 m | glaze |
| `stone_terracotta.21` | polished charcoal granite slabs | 1.5 × 0.75 m | 3 m | polished granite |
| `stone_terracotta.22` | polished pink-brown granite slabs | 1.5 × 0.75 m | 3 m | polished granite |
| `stone_terracotta.23` | vein cut travertine slabs | 1.5 × 0.75 m | 3 m | travertine |
| `stone_terracotta.25` | white travertine slabs | 1.5 × 0.75 m | 3 m | travertine |
| `exposed_concrete.17` | white quartz precast | one piece | 3 m | crushed quartz |
| `metal_sheet.29` | green copper | one piece | 2 m | verdigris |
| `metal_sheet.30` | dark statuary bronze | one piece | 2 m | patinated bronze |
| `roof_tile.8` | blue-grey slate | 0.25 × 0.2 m | 2 m | slate |
| `stone_terracotta.24` | weathered sandstone ashlar | 0.9 × 0.45 m | 3.6 m | sandstone |
| `brick.17` | old mottled red brick | 0.2 × 0.067 m | 2 m | old clay |
| `exposed_concrete.16` | board-formed concrete | one piece | 2 m | board formed concrete |
