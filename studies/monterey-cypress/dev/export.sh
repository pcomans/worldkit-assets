#!/bin/bash
# The game's export of rendered seeds (each saved with its .blend), into the
# seed's folder as model.glb and model.json, for checking card and wood
# counts and the baked colours. Run it under the machine lock:
#   node "$WK_HARNESS/tools/machine-lock.mjs" run --name=cypress -- dev/export.sh RUNDIR "SEEDS"
here=$(cd "$(dirname "$0")/.." && pwd)
out=$1; seeds=$2
harness=${WK_HARNESS:?set WK_HARNESS to a WorldKit harness checkout (see README)}
py=${WK_PYTHON:?set WK_PYTHON to a Python with bpy}
for s in $seeds; do
  d="$out/$s"
  "$py" -B "$harness/tools/lib/tree_export.py" "$d/Monterey cypress.blend" "$d/tree.json" \
    "$d/model.glb" "$d/model.json" > "$d/export.log" 2>&1 || { echo "seed $s: export failed, see $d/export.log"; continue; }
  "$py" -c "import json,sys; m=json.load(open(sys.argv[1])); print('seed', sys.argv[2], {k: m[k] for k in ('height_m', 'crown_radius_m', 'bark_triangles', 'wood_triangles_in', 'cards', 'bytes')})" "$d/model.json" "$s"
done
