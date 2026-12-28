import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";

for (let i = 0; i < 4; i++) {
  test(`shared components at distance level ${i}`, () => {
    const bytes = readFileSync(new URL(`../../models/structures/street-front-${i}.glb`, import.meta.url));
    const { materials, meshes } = JSON.parse(bytes.subarray(20, 20 + bytes.readUInt32LE(12)));
    assert.equal(meshes.length, 1);
    assert.equal(meshes[0].primitives.length, materials.length);
    assert.equal(new Set(materials.map(m => m.name)).size, materials.length);
    assert.ok(materials.every(m => m.name.endsWith(String(i))));
    const has = key => materials.some(m => m.name.startsWith(key));
    assert.ok(has("iron:"));
    assert.equal(has("landing:"), i < 3);
    assert.equal(has("letter"), i < 2);
    assert.equal(has("stock-"), i < 2);
    for (const key of ["bar1", "cafe1", "restaurant1", "grocery1", "bakery1", "clothing1"]) {
      assert.equal(has("stock-" + key + ":"), i < 2, "second display for " + key);
    }
    for (const frame of ["wood4-2", "steel4-2"]) {
      const glass = materials.filter(m => m.name.startsWith(frame + ":") && m.alphaMode === "BLEND");
      assert.equal(glass.length, i < 2 ? 1 : 0, "shallow display must be visible through " + frame);
      for (const pane of glass) assert.ok(pane.pbrMetallicRoughness.baseColorFactor[3] < 0.3);
    }
  });
}
