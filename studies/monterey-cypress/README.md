# Generative Monterey cypress

Each seed grows an editable Blender scene of one Monterey cypress
(*Hesperocyparis macrocarpa*, formerly *Cupressus macrocarpa*) as it stands
in San Francisco: the big old trees along Sunset Boulevard, in the Richmond
and the Sunset and on the coast, and the young ones planted beside them. The
seed decides the trunk's size, where the tree stands (a sidewalk yard, a
curb-side cutout or a median), one to three stems, its form (a young tree
narrow, conical or broad; a sheltered middle-aged one sometimes upright and
broadly pyramidal on its leader; an old one spreading), how high the crown
starts, its spread, how flat and wind-sheared its top is, how strongly its
foliage gathers into tiers, the lean, and where cones sit. Bark, foliage and
cones are the same procedural materials for every specimen.

Sizes come from the street. The city's inventory counts 1,694 Monterey
cypresses with trunk diameters (DBH) of 3, 12, 28, 42 and 50 in at p10, p25,
p50, p75 and p90; each seed draws its DBH from that distribution and its
height and spread from it. Seeds 1, 2 and 3 are the game's anchors: a young
planted tree (7 in), a median one (27 in) and a large one (48 in).

The rules follow the species. A young cypress keeps its leader in a dense,
narrow cone of ascending branches. An old one breaks up low into a few
heavy, sinuous stems or scaffold limbs that carry long, nearly level branch
systems; their foliage lies in dense, dark, flattened masses at the
branch ends and along their outer few metres, gathered into tiers, with a
flat or wind-sheared top over a hollow, shaded interior of bare wood and
dead twigs. Where a gap opens in the crown's side the stem behind it
sprouts a branch into it, as cypresses do. Foliage is instanced sprays:
short, crowded, crooked cord-like shoots (1.6-2.8 mm thick, the same on
every tree) branching in tufts in all directions, deep mid green with
yellow-green new tips. A big crown's masses are branchlets carrying three
to five sprays; every spray or branchlet is one card in the game. Cones are
globose clusters of peltate scales on short stalks, glossy brown, and
weathering grey as they age. Bark ages with the tree: smooth and
red-brown on a young one, greying in patches; on an old one carved into
the mesh, thick fibrous ridges that interlace between furrows and twist
slowly round the stem, light grey to grey-brown, red-brown where a strip
has peeled; limbs have smoother, browner bark. Where a bole parts into
stems it swells out towards each of them and rounds over between them;
limbs swell into a collar where they leave their parent.

Each tree stands at a curb with the road on the -Y side. It is pruned to
keep 8 ft over the sidewalk and 14 ft over the road, with 0.3 m to spare
for the game's scaling, measured at the lowest leaf and the underside of
each limb, and a lifted skirt over the lawn; limbs that would hang lower
are cut back short of it, each cut a flat face in a rim of woundwood. Stems
lean away from the road rather than over it. The trunk flares into roots,
which stay within the well in a cutout.

## Running

Use Python 3.13 with bpy 5.2.4 and NumPy 2.5.5; no add-ons are needed.
Blender runs as a separate tool, its output used as data. Set `WK_PYTHON`
(that Python), `WK_LABEL_FONT` (a TrueType font for sheet labels),
`WK_SCRATCH` (scratch folder), `WK_HARNESS` (a checkout of
[the WorldKit harness](https://github.com/pcomans/worldkit), for its machine
lock and its game export) and `WK_MACHINE_LOCK` (the machine lock file).
Growing and rendering a tree needs nothing from the harness: leave out the
`machine-lock.mjs` prefix to run without the lock. From this folder:

```sh
"$WK_PYTHON" -B -m unittest test_growth
node "$WK_HARNESS/tools/machine-lock.mjs" run --name=cypress -- \
  "$WK_PYTHON" -B -u render.py 2 "$WK_SCRATCH/cypress-2" --views front ortho bark trunk foliage cones
# A review round: every seed under the lock, then the sheets.
node "$WK_HARNESS/tools/machine-lock.mjs" run --name=cypress -- \
  dev/batch.sh "$WK_SCRATCH/cypresses" "1 2 3 4 5 6 7 8 9 10" --views front ortho --width 800 --samples 32
python sheet.py "$WK_SCRATCH/cypresses" "$WK_SCRATCH/cypresses/review" --seeds 1 2 3 4 5 6 7 8 9 10
node "$WK_HARNESS/tools/machine-lock.mjs" run --name=cypress -- \
  dev/export.sh "$WK_SCRATCH/cypresses" "1 2 3"   # the game models
dev/fetch_refs.sh "$WK_SCRATCH/cypress-refs"     # reference photos, scratch only
dev/compare.sh "$WK_SCRATCH/cypress-refs" "$WK_SCRATCH/cypresses" "$WK_SCRATCH/cypresses/compare" "2 3 4 7" "1 6 9" 3
```

Change 2 to any nonnegative integer; the output directory must be new.
Omit `--views` to save the scene without rendering; `--no-blend` renders
without saving it (check runs). Defaults: 1600 pixels wide, 96 samples,
Metal GPU (`--cpu` for CPU).

- `Monterey cypress.blend` is the editable scene, with the seed stored on
  the scene as `monterey_cypress_seed`. Foliage and cones are instanced from
  twelve foliage and four cone prototypes; keep them instanced. The street
  (road, curb, sidewalk, lawn, well, litter, figure) uses the material
  names the game's export leaves out.
- `tree.json` records the seed's traits and counts (limbs, sprays, cones,
  clearance cuts, crown width, height, lowest foliage), the site, and
  `dbh_cm`, the trunk's diameter at breast height (1.37 m) in centimetres
  as built (the game picks and scales a model by it). Stems that part
  below breast height are each measured there and combined as arborists
  do, the square root of the sum of their squares. `dbh_measured_cm` is
  the same number; `dbh_planned_cm` the diameter drawn from the inventory.
  Forks are kept well clear of breast height (below 0.85 m or above
  1.9 m), and the bole's rounding into its stems starts above 1.5 m.
- `ortho` renders an orthographic view at a fixed scale (32 m across by
  default) on a transparent background, with a 1.75 m figure, for lineups.

## Files

- `growth.py` the structure (pure NumPy): size and site, traits, crown
  envelope, stems, branches, laterals, sprays, cones, roots, clearance
  pruning, gap filling, shedding of bare shoots.
- `mesh.py` tubes for the wood, with the bark carved into the trunk and
  limbs.
- `sprays.py` the foliage prototypes (eight sprays, four branchlets of
  several sprays); `cone.py` the cone prototypes.
- `surface.py` the procedural materials; `model.py` and `blend.py` build
  the scene; `scene.py` the street, litter, figure and light; `render.py`
  the command line; `sheet.py` review sheets; `dev/` batch, reference and
  comparison scripts.

## Game models

`trees/monterey_cypress/0.glb`, `1.glb` and `2.glb` are seeds 1, 2 and 3 of
this code, exported by the harness (`dev/export.sh`). Beside them,
`models.json` and `far.json` hold their sizes, SHA-256 and measured far
levels, in the formats of `trees/models.json` and `trees/far.json`. They
are kept apart from those two lists because the harness refuses a list
naming a species it does not know. To use them, add `monterey_cypress` to
the harness's tree species and move the entries into the two lists.

Known faults of the models under the game's lighting: the foliage reads a
bright mid green, where a real cypress is nearly black-green; and the bark's
carved ridges are lost when the wood is cut to 40,000 triangles, leaving
smooth limbs with black gashes and gaps close up.

## Review

`seeds.jpg` shows seeds 1 to 10 in order, `lineup.jpg` the same seeds at
one scale beside a 1.75 m figure, and `closeups.jpg` the bark, trunk,
foliage and cones of seeds 1, 2 and 3. They were rendered from this code.
The cone close-up is taken from just outside the crown with a flash at the
camera, the shoots more than 25 cm in front of the cluster clipped away, as
one would hold them aside.

Round 2, after a botanist's review of round 1. Exported for the game, seeds
1, 2 and 3 give 1,677, 20,111 and 22,249 cards and 39,988, 39,986 and
40,325 bark triangles; the baked leaves are a deep mid green (median sRGB
76, 94, 50). Silhouette gaps in the orthographic views (the share of each
row's span between the crown's edges that is sky) are 6% to 11% on the old
trees (seed 3 11%, seed 4 9%, against 24% and 23% in round 1). The trunk
as built tapes the diameter drawn on every seed. Over the road, seed 2's
lowest leaves are at 5.07 m and wood at 4.88 m, seed 3's at 5.35 m and
4.55 m (the rule is 4.27 m). Known gaps: the old crowns are now dense,
dark masses, closer to the city's trees than round 1's pads but rounder and
less plated than the layered crowns in the photographs, and seed 3 still
carries one pad out on a thin limb; foliage close-ups are darker and less
yellow than sunlit photographs; where a bole parts into stems a faint ring
shows at the top of the bole; flush cuts on a young trunk read as small
lips; cones under the flash look paler and greyer than the glossy brown
cones in photographs.

## Photographic references

Listed in `REFERENCES.md`. Reference only; nothing from them is in the
repository or the assets.

## Licence

The code in this folder is under the MIT licence ([LICENSE](LICENSE)). The
renders and the models are under the repository's CC BY 4.0.
