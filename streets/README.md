# Street files

What the WorldKit Bevy player needs to draw lived-in streets: worn ground,
paint, parked cars, street furniture and rock armour, for a part of downtown
San Francisco and for Treasure Island. The player reads this folder as it is:

```sh
git clone --filter=blob:none --sparse https://github.com/pcomans/worldkit-assets.git
cd worldkit-assets
git sparse-checkout set streets
mkdir -p ~/.worldkit-cache
cp -R streets ~/.worldkit-cache/streets
```

The tools that make them are in the harness, under `tools/street-study`.

## Where each file is from, and its terms

| Files | Where they come from | Terms |
| --- | --- | --- |
| `ground_*.png` | generated from text prompts with fal's PATINA. Layers: asphalt, sidewalk, grass, soil, bare, cliff. `color` is colour and height, `relief` is slope, roughness and height | CC BY 4.0, to the extent we hold rights in it |
| `boulder.png` | generated from a text prompt with Codex image generation, for Grand Treasure Island | CC BY 4.0 |
| `models/car-*.glb` | our own generated car bodies, no make, from Grand Treasure Island's car kit | CC BY 4.0 |
| other `models/*.glb` | street furniture written by our own scripts | CC BY 4.0 |
| `waves.png` | computed: one looping tile of wind waves | CC BY 4.0 |
| `<level>_<x>_<y>.png`, `.dir.png`, `index.json`, `objects.json`, `rocks.json` | drawn from OpenStreetMap, with inferred wear, parking and stones | **not CC BY**: © OpenStreetMap contributors, [ODbL](https://www.openstreetmap.org/copyright) |

In `objects.json`, `evidence` says whether the map shows a thing (`mapped`) or
a rule placed it (`inferred`). All parked cars are inferred.

Credit for the CC BY files: "Philipp Comans, CC BY 4.0", with a link to the
[licence](https://creativecommons.org/licenses/by/4.0/) and a note of changes.
