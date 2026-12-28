import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import lots from "./examples.json" with { type: "json" };

const folder = process.env.EXAMPLES ?? "examples";

function readLevel(key, index) {
  const file = readFileSync(`${folder}/${key}-${index}.glb`);
  assert.equal(file.toString("ascii", 0, 4), "glTF");
  assert.equal(file.readUInt32LE(8), file.length);
  const doc = JSON.parse(file.toString("utf8", 20, 20 + file.readUInt32LE(12)));
  assert.ok(
    (doc.images ?? []).every((image) => image.bufferView !== undefined),
  );
  const parts = doc.meshes.flatMap((mesh) => mesh.primitives);
  const positions = parts.map((p) => doc.accessors[p.attributes.POSITION]);
  return {
    bytes: file.length,
    triangles: parts.reduce(
      (n, p) => n + doc.accessors[p.indices].count / 3,
      0,
    ),
    top: Math.max(...positions.map((a) => a.max[1])),
    bottom: Math.min(...positions.map((a) => a.min[1])),
  };
}
for (const lot of lots) {
  test(
    lot.id + " keeps its massing and reduces geometry at every transition",
    () => {
      const levels = [0, 1, 2, 3].map((i) => readLevel(lot.id, i));
      for (const [i, level] of levels.entries()) {
        assert.ok(
          level.bottom <= 0 && level.top >= lot.height_m - 0.01,
          JSON.stringify(level),
        );
        assert.ok(
          level.triangles > 0 && level.triangles <= [40000, 8000, 800, 120][i],
          JSON.stringify(level),
        );
        if (i)
          assert.ok(
            level.triangles < levels[i - 1].triangles &&
              level.bytes < levels[i - 1].bytes,
            JSON.stringify(levels),
          );
      }
      assert.ok(levels[3].bytes < 100000, JSON.stringify(levels[3]));
    },
  );
}
