# Street structures

`designs.json` contains the reusable family configurations. The forecourt
uses a subset of the finish palette in `palette.json` and the source
swatches in `textures/swatches`. Roof span and depth are in metres.
Shelter panel values -1, 0 and 1 put the case at the left end, omit it
or put it at the right end.

A dock row has `count` locks spaced `pitch` metres apart and `occupied`
bikes. A parklet has `tables` seating bays. The seed fixes bike positions
and foliage. Both families face the roadway, with the sidewalk at the back. The
grade is the rise per metre along the frontage in Blender +X.

A boarding island uses a concrete slab with a crossing ramp at the
negative X end. Set the rise above the street with `height`, the run
of the ramp with `ramp`, and the street slope with `grade`. The
boarding edge runs along the negative Y side.

A field stand uses `rows` tiers and `bays` support spans. The play deck
uses `height` for the slide entrance and `paint` for its durable finish.

Regenerate the whole set with the harness's `tools/structure-models.py`
as described in its `docs/STRUCTURE_MODELS.md`. The resulting runtime files
live in `models/structures`. The catalogue there lists the hash and
triangle count of each level. Each model is independent of any map,
latitude or address. The brands and display graphics are fictional.
