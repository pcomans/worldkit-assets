# Street files

What the WorldKit Bevy player needs to draw lived-in streets: worn ground,
paint, parked cars, street furniture and rock armour, for downtown
San Francisco, Telegraph Hill, North Beach and Treasure Island. A harness checkout installs the commit
its `assets.lock.json` names, into `player/streets`:

```sh
WK_ASSETS=<this checkout> node tools/world-assets.mjs install
```

The tools that make them are in the harness, under `tools/street-study`.

## Where each file is from, and its terms

| Files | Where they come from | Terms |
| --- | --- | --- |
| `ground_3_*.webp`, `ground_4_*.webp` | bare earth, and the litter under trees: soil, stones, leaves, bark and twigs painted by our own scripts | CC BY 4.0 |
| other `ground_*.webp` | generated from text prompts with fal's PATINA. Layers: asphalt, sidewalk, grass, earth and litter (above), cliff. `color` is colour and height, `relief` is slope, about its own mean, roughness and height | CC BY 4.0, to the extent we hold rights in it |
| `boulder.webp` | generated from a text prompt with Codex image generation, for Grand Treasure Island; compressed | CC BY 4.0 |
| `models/car-*.glb` | our own generated car bodies, no make, from Grand Treasure Island's car kit | CC BY 4.0 |
| `models/undergrowth.glb` | ivy and shrubs, with leaves from Grand Treasure Island's shrub atlas, which was generated from text prompts with Codex image generation; cut out, compressed and laid as cards in Blender | CC BY 4.0 |
| other `models/*.glb` | street furniture written by our own scripts | CC BY 4.0 |
| `waves.webp` | computed: one looping tile of wind waves | CC BY 4.0 |
| `<level>_<x>_<y>.webp`, `.dir.png`, `index.json`, `objects.json`, `rocks.json` | drawn from OpenStreetMap, with inferred wear, parking and stones | **not CC BY**: © OpenStreetMap contributors, [ODbL](https://www.openstreetmap.org/copyright) |

In `objects.json`, `evidence` says whether the map shows a thing (`mapped`) or
a rule placed it (`inferred`). All parked cars are inferred.

Credit for the CC BY files: "3D assets by Philipp Comans (https://worldkit.build), CC BY 4.0
(https://creativecommons.org/licenses/by/4.0/)". If you changed something, add "modified".
[More about the license](../README.md#license-and-credit).

## Telegraph Hill and North Beach

The northern extension uses the December 22, 2026 Northern California
extract from Geofabrik, with surveyed street corrections. The street
study painter added 624 maps at levels 16–18 and repainted 20 overlapping
maps at the downtown seam. The combined index covers 860 maps. The
paired direction rasters and the street object list belong to the same
paint run. The models and ground materials are unchanged.
