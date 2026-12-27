# Street structures

`designs.json` contains the reusable family configurations. The forecourt
uses a subset of the finish palette in `palette.json` and the source
swatches in `textures/swatches`. Roof span and depth are in metres.
Shelter panel values -1, 0 and 1 put the case at the left end, omit it
or put it at the right end.

Regenerate the whole set with the harness's `tools/structure-models.py`
as described in its `docs/STRUCTURE_MODELS.md`. The resulting runtime files
live in `models/structures`. The catalogue there lists the hash and
triangle count of each level. Each model is independent of any map,
latitude or address. The brands and display graphics are fictional.
