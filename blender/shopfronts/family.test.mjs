import test from "node:test";
import assert from "node:assert/strict";
import { layout } from "./layout.mjs";
const lot = {
  seed: 77,
  outline: [
    [0, 0],
    [11, 0],
    [11, 16],
    [0, 16],
  ],
  front: 0,
  storeys: 2,
  height_m: 8,
  sides: ["street", "party", "yard", "street"].map((kind) => ({
    kind,
    ground: [0, 0],
    free_above_m: 0,
  })),
};
test("mapped tenant appears once, only on its assigned frontage", () => {
  for (const cuisine of ["pizza", "thai", "indian", "bubble_tea"]) {
    const tags = { amenity: "restaurant", cuisine, name: "A & B", brand: "A" };
    const model = layout({ ...lot, tags });
    assert.deepEqual(
      model.parts.filter((p) => p.text).map((p) => [p.side, p.text]),
      [[0, "A & B"]],
    );
    assert.ok(model.parts.some((p) => p.part === "stock-" + cuisine));
    assert.deepEqual(model, layout({ ...lot, tags }));
  }
});
test("no invented names or numbers", () => {
  const model = layout({ ...lot, tags: { shop: "convenience" } });
  assert.ok(
    model.parts.every(
      (p) =>
        !p.text && !/number|grocery\d/.test(p.part.replace(/^stock-.*/, "")),
    ),
  );
});
test("reject invalid controls, non-retail amenities and unassigned fronts", () => {
  const tags = { shop: "clothes" };
  assert.throws(
    () => layout({ ...lot, tags, choices: { awning: "wings" } }),
    /awning/,
  );
  assert.throws(() => layout({ ...lot, tags: { amenity: "bench" } }), /tenant/);
  assert.throws(() => layout({ ...lot, tags, front: 1 }), /street/);
});
test("repeat the fit-out across a chain but keep the same site dimensions", () => {
  const tags = { amenity: "fast_food", brand: "Example", name: "Example" };
  const first = layout({ ...lot, tags }),
    second = layout({ ...lot, tags, seed: 4400 });
  assert.equal(first.colours.fascia, second.colours.fascia);
  assert.equal(first.colours.frame, second.colours.frame);
  assert.ok(first.parts.some((p) => p.part === "stock-pickup"));
});
test("vary the same massing without losing the fixed frontage", () => {
  const tags = { shop: "supermarket", name: "Example" };
  const a = layout({
    ...lot,
    tags,
    choices: { entry: "left", awning: "stripe", security: "clear" },
  });
  const b = layout({
    ...lot,
    tags,
    choices: { entry: "right", awning: "none" },
  });
  assert.ok(a.parts.some((p) => p.part.startsWith("stripe")));
  assert.ok(a.parts.some((p) => p.part === "stock-checkout"));
  assert.deepEqual(a.roofs, b.roofs);
  assert.ok(
    a.parts.find((p) => /^splay|^shallow/.test(p.part)).u <
      b.parts.find((p) => /^splay|^shallow/.test(p.part)).u,
  );
});
test("a vacant shop has no occupant or merchandise", () => {
  const vacant = layout({
    ...lot,
    tags: { shop: "vacant", name: "Former tenant" },
  });
  assert.ok(vacant.parts.every((p) => !p.text && !p.part.startsWith("stock-")));
});
test("reject an invalid lot or unsupported apartment setting by name", () => {
  const block = {
    ...lot,
    storeys: 4,
    height_m: 14,
    tags: { building: "apartments" },
  };
  assert.throws(
    () => layout({ ...block, choices: { fire_escape: "maybe" } }),
    /fire_escape/,
  );
  assert.throws(() => layout({ ...block, seed: null }), /seed/);
  assert.throws(() => layout({ ...block, storeys: 0 }), /storeys/);
  assert.throws(() => layout({ ...block, front: 1 }), /street/);
  assert.throws(
    () => layout({ ...block, outline: [...block.outline].reverse() }),
    /counterclockwise/,
  );
});
