import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";

test("a library refresh must preserve the agreed layout version", () => {
  const { variants } = JSON.parse(readFileSync(new URL("../../models/structures/library.json", import.meta.url)));
  assert.deepEqual(variants.find((v) => v.name === "street-front").config, { family: "facade", layout: 7 });
});

for (let i = 0; i < 4; i++) {
  test(`shared components at distance level ${i}`, () => {
    const bytes = readFileSync(new URL(`../../models/structures/street-front-${i}.glb`, import.meta.url));
    const { materials, meshes } = JSON.parse(bytes.subarray(20, 20 + bytes.readUInt32LE(12)));
    assert.equal(meshes.length, 1);
    assert.equal(meshes[0].primitives.length, materials.length);
    assert.equal(new Set(materials.map((m) => m.name)).size, materials.length);
    assert.ok(materials.every((m) => m.name.endsWith(String(i))));
    const has = (key) => materials.some((m) => m.name.startsWith(key));
    assert.ok(has("iron:"));
    assert.equal(has("landing:"), i < 3);
    for (const key of ["belt", "arcade1", "arcade3", "fluted1", "fluted3"]) {
      assert.equal(has(key + ":"), i < 3, key);
    }
    assert.equal(has("letter"), i < 2);
    assert.equal(has("stock-"), i < 2);
    for (const key of ["bar1", "cafe1", "restaurant1", "grocery1", "bakery1", "clothing1"]) {
      assert.equal(has("stock-" + key + ":"), i < 2, "second display for " + key);
    }
    for (const frame of ["wood4-2", "steel4-2"]) {
      const glass = materials.filter((m) => m.name.startsWith(frame + ":") && m.alphaMode === "BLEND");
      assert.equal(glass.length, i < 2 ? 1 : 0, "shallow display must be visible through " + frame);
      for (const pane of glass) assert.ok(pane.pbrMetallicRoughness.baseColorFactor[3] < 0.3);
    }
  });
}

test("near surfaces share PBR images and drop detail at distance", () => {
  for (let level = 0; level < 4; level++) {
    const bytes = readFileSync(new URL(`../../models/structures/street-front-${level}.glb`, import.meta.url));
    const doc = JSON.parse(bytes.subarray(20, 20 + bytes.readUInt32LE(12)));
    const images = doc.images ?? [];
    assert.ok(images.length <= [30, 10, 0, 0][level]);
    if (level > 1) continue;
    const seen = new Set();
    for (const { bufferView } of images) {
      const { byteOffset, byteLength } = doc.bufferViews[bufferView];
      const start = 28 + bytes.readUInt32LE(12) + byteOffset;
      seen.add(bytes.subarray(start, start + byteLength).toString("base64"));
    }
    assert.equal(seen.size, images.length);
    for (const p of doc.meshes[0].primitives) {
      const m = doc.materials[p.material];
      if (m.name.startsWith("letter")) continue;
      const paint = m.pbrMetallicRoughness;
      assert.ok(paint.baseColorTexture && Number.isInteger(p.attributes.TEXCOORD_0), m.name);
      assert.equal(!!m.normalTexture, level === 0, m.name);
      assert.equal(!!paint.metallicRoughnessTexture, level === 0, m.name);
    }
  }
});

test("each close display shares one draw per opaque finish while retaining its paint", () => {
  const bytes = readFileSync(new URL("../../models/structures/street-front-0.glb", import.meta.url));
  const doc = JSON.parse(bytes.subarray(20, 20 + bytes.readUInt32LE(12)));
  const groups = new Set();
  const combined = new Set();
  for (const part of doc.meshes[0].primitives) {
    const material = doc.materials[part.material];
    const [key] = material.name.split(":");
    if (!/^(stock-|back[A-Z])/.test(key) || material.alphaMode || material.emissiveFactor) continue;
    const { baseColorFactor, ...surface } = material.pbrMetallicRoughness;
    const group = JSON.stringify([key, surface, material.normalTexture]);
    assert.ok(!groups.has(group), key + " draws the same finish twice");
    groups.add(group);
    const { POSITION, COLOR_0 } = part.attributes;
    if (COLOR_0 === undefined) continue;
    combined.add(key);
    assert.deepEqual(baseColorFactor, [1, 1, 1, 1], key);
    assert.equal(doc.accessors[COLOR_0]?.count, doc.accessors[POSITION].count, key);
  }
  for (const key of ["stock-postcards", "stock-coldcase", "backStudy"]) assert.ok(combined.has(key), key);
  assert.ok(groups.size > 50);
});

test("both sign levels carry three complete, distinct alphabets", () => {
  for (const level of [0, 1]) {
    const bytes = readFileSync(new URL(`../../models/structures/street-front-${level}.glb`, import.meta.url));
    const { materials } = JSON.parse(bytes.subarray(20, 20 + bytes.readUInt32LE(12)));
    const letters = materials.filter((m) => m.name.startsWith("letter"));
    const advances = new Set();
    for (const face of ["sans", "slab", "narrow"]) {
      const glyphs = letters.filter((m) => m.name.startsWith(`letter${face}-`));
      const codes = glyphs.map((m) => +m.name.split("-")[1]);
      for (const ch of "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789&.-'’+!,éñáíóúüÉè()/:#@%") {
        assert.ok(codes.includes(ch.codePointAt(0)), face + " missing " + ch);
      }
      advances.add(glyphs.find((m) => m.name.startsWith(`letter${face}-77-`)).name.split("-")[2]);
    }
    assert.equal(advances.size, 3);
  }
});

test("a single small kit covers nonrectangular roofs, stepped shopfronts and merchandise", () => {
  const goods =
    "dim_sum noodles sushi pastries tea produce fresh bottles shoes jewels accessories books flowers plants phones workbench reception nails salon glasses";
  for (const level of [0, 1, 2, 3]) {
    const bytes = readFileSync(new URL(`../../models/structures/street-front-${level}.glb`, import.meta.url));
    assert.ok(bytes.length <= 10 * 1024 * 1024);
    const doc = JSON.parse(bytes.subarray(20, 20 + bytes.readUInt32LE(12)));
    const parts = new Set(doc.materials.map((m) => m.name.split(":")[0]));
    for (const part of ["roofL", "roofR", "brick", "ochre", "wine", "indigo", "jade"]) assert.ok(parts.has(part), part);
    for (const part of ["roller", "awning", "hood", "wide4-2", "fanlight", "blind", "sash"])
      assert.equal(parts.has(part), level < 3, part);
    for (const part of ["menu", "pot", "blade-cafe", "blade-bakery", ...goods.split(" ").map((t) => "stock-" + t)]) {
      assert.equal(parts.has(part), level < 2, part);
    }
    if (level === 0) {
      // Changing a tag should change the visible model, not just its label.
      const seen = new Set();
      for (const type of goods.split(" ")) {
        const pieces = doc.meshes[0].primitives.filter((p) =>
          doc.materials[p.material].name.startsWith("stock-" + type + ":"),
        );
        const counts = pieces.map((p) => doc.accessors[p.indices].count).join(",");
        assert.ok(!seen.has(counts), type);
        seen.add(counts);
      }
    }
  }
});

test("shopfront trim, cloth and ink can change colour without another copy of each mesh", () => {
  for (const level of [0, 1, 2]) {
    const bytes = readFileSync(new URL(`../../models/structures/street-front-${level}.glb`, import.meta.url));
    const doc = JSON.parse(bytes.subarray(20, 20 + bytes.readUInt32LE(12)));
    const parts = new Set(doc.materials.map((m) => m.name.split(":")[0]));
    for (const key of ["marquee", "shadePair", "shadeTrio", "lightDoor", "trim", "valance"]) {
      assert.ok(parts.has(key), key);
    }
    const pigments = new Set();
    for (const tone of ["ink", "spruce", "earth", "marine", "oxblood", "stone"]) {
      for (const key of ["cloth-" + tone, ...[0, 1, 2].map((n) => "trim-" + tone + n)]) {
        const [material] = doc.materials.filter((m) => m.name.startsWith(key + ":"));
        assert.ok(material, key);
        const rgb = material.pbrMetallicRoughness.baseColorFactor.slice(0, 3).map((x) => x ** (1 / 2.2));
        assert.ok(Math.max(...rgb) - Math.min(...rgb) < 0.21, key);
        pigments.add(rgb.join(","));
      }
    }
    assert.equal(pigments.size, 24);
    for (const key of ["hanging", "decal", "frameBoard", "lantern", "screen", "shopPier", "scroll"])
      assert.equal(parts.has(key), level < 2, key);
    for (const key of ["stripe3", "hood", "awning", "valance", "tent"]) {
      assert.equal(doc.materials.filter((m) => m.name === key + ":canvas" + level).length, 1, key);
    }
    for (const key of ["backCafe", "backShop", "backStudio", "backDining"]) {
      assert.equal(parts.has(key), level < 2, key);
    }
  }
});

test("lamps and shelf lights retain warm emission in the two display levels", () => {
  for (const level of [0, 1]) {
    const bytes = readFileSync(new URL(`../../models/structures/street-front-${level}.glb`, import.meta.url));
    const doc = JSON.parse(bytes.subarray(20, 20 + bytes.readUInt32LE(12)));
    const lamps = doc.materials.filter((m) => m.name.endsWith(":glow" + level));
    assert.ok(lamps.length > 2);
    for (const light of lamps) {
      const [r, g, b] = light.emissiveFactor ?? [];
      assert.ok(r > g && g > b && b > 0 && r <= 1, light.name);
    }
    assert.ok(doc.materials.every((m) => !m.emissiveFactor || lamps.includes(m)));
  }
});

test("specialty inserts fit a single shelf bay behind the glass", () => {
  const keys =
    "banquet wok tacos sandwich burgers pasta espresso scoops gallery pottery bicycle sofa pet clinic lodging mail billiards desks records computers motors storage listings cinema arcade tattoo beauty spa yoga herbal humidor paint kitchen guitar toys luggage tailor rolls linens catch grill rotisserie cheese sweets paper waiting rehab vet consult drafts archive shared classroom playroom sparring camera exhibit stage decks pumps curio booth postcards press coldcase banchan spit brunch simmer salad".split(
      " ",
    );
  for (const level of [0, 1, 2]) {
    const bytes = readFileSync(new URL(`../../models/structures/street-front-${level}.glb`, import.meta.url));
    const doc = JSON.parse(bytes.subarray(20, 20 + bytes.readUInt32LE(12)));
    for (const name of ["Atelier", "Workshop", "Gallery", "Stage", "Kitchen", "Study"]) {
      assert.equal(
        doc.materials.some((m) => m.name.startsWith("back" + name + ":")),
        level < 2,
        name,
      );
    }
    for (const key of keys) {
      const pieces = doc.meshes[0].primitives.filter((p) =>
        doc.materials[p.material].name.startsWith("stock-" + key + ":"),
      );
      assert.equal(pieces.length > 0, level < 2, key);
      for (const p of pieces) {
        const { min, max } = doc.accessors[p.attributes.POSITION];
        assert.ok(
          min[0] >= -0.62 &&
            max[0] <= 0.62 &&
            min[1] >= -0.001 &&
            max[1] <= 2.16 &&
            min[2] >= -1.115 &&
            max[2] <= -0.08,
          key + " outside display well " + JSON.stringify([min, max]),
        );
      }
    }
  }
});

test("the same supplemental glyphs are shared across typefaces at both sign levels", () => {
  const symbols = JSON.parse(readFileSync(new URL("./sign-characters.json", import.meta.url)));
  assert.deepEqual(
    symbols,
    [...new Set(symbols)].sort((a, b) => a - b),
  );
  for (const c of "小店ñ") assert.ok(symbols.includes(c.codePointAt(0)));
  for (const level of [0, 1]) {
    const bytes = readFileSync(new URL(`../../models/structures/street-front-${level}.glb`, import.meta.url));
    const doc = JSON.parse(bytes.subarray(20, 20 + bytes.readUInt32LE(12)));
    const glyphs = doc.materials.filter((m) => m.name.startsWith("letter")).map((m) => m.name.split("-"));
    const counts = new Map();
    for (const [face, n] of glyphs) counts.set(+n, (counts.get(+n) ?? 0) + 1);
    for (const n of symbols) assert.ok([1, 3].includes(counts.get(n)), String.fromCodePoint(n));
    assert.equal(counts.get("店".codePointAt(0)), 1);
  }
});

test("shared entries and furnished upstairs openings keep their joinery and transparent glazing", () => {
  for (let i = 0; i < 4; i++) {
    const bytes = readFileSync(new URL(`../../models/structures/street-front-${i}.glb`, import.meta.url));
    const doc = JSON.parse(bytes.subarray(20, 20 + bytes.readUInt32LE(12)));
    assert.ok(!doc.materials.some((m) => m.name.startsWith("signRail:")), "keep suite windows clear");
    for (const key of [
      "directory",
      "suiteWell",
      "suiteSash",
      "suitePair",
      "suiteTrio",
      "suiteBay",
      "bayDrapes",
      "bayBlind",
    ]) {
      const materials = doc.materials.filter((m) => m.name.startsWith(key + ":"));
      assert.equal(materials.length > 0, i < 2, key);
    }
    if (i >= 2) continue;
    for (const key of ["shallow2", "splay2", "lightDoor", "suiteSash", "suitePair", "suiteTrio", "suiteBay"]) {
      const panes = doc.materials.filter((m) => m.name === key + ":glazing" + i);
      assert.equal(panes.length, 1, key);
      assert.equal(panes[0].alphaMode, "BLEND", key);
      assert.ok(panes[0].pbrMetallicRoughness.baseColorFactor[3] < 0.3, key);
    }
    for (const key of ["shallow2", "splay2", "lightDoor", "suiteWell"]) {
      const prims = doc.meshes[0].primitives.filter((p) => doc.materials[p.material].name.startsWith(key + ":"));
      const depth = Math.min(...prims.map((p) => doc.accessors[p.attributes.POSITION].min[2]));
      assert.ok(depth < -1.15 && depth >= -1.35, key + " depth " + depth);
    }
  }
});

test("each upper floor module fits the same bay at each visible level", () => {
  for (let level = 0; level < 4; level++) {
    const data = readFileSync(new URL(`../../models/structures/street-front-${level}.glb`, import.meta.url));
    const gltf = JSON.parse(data.subarray(20, 20 + data.readUInt32LE(12)));
    for (const key of ["pier", "grid", "ribbon", "arcade", "fluted"])
      for (const rows of [1, 3]) {
        const label = key + rows + ":";
        const parts = gltf.meshes[0].primitives.filter((p) => gltf.materials[p.material].name.startsWith(label));
        if (level === 3) {
          assert.equal(parts.length, 0);
          continue;
        }
        assert.ok(parts.length > 0 && parts.length <= 6, label);
        assert.ok(parts.some((p) => gltf.materials[p.material].name.startsWith(label + "glass")));
        const positions = parts.map((p) => gltf.accessors[p.attributes.POSITION]);
        for (const pos of positions) {
          assert.ok(pos.min[0] >= -0.001 && pos.max[0] <= 9.601);
          assert.ok(pos.min[1] >= -0.001 && pos.max[1] <= 3.5 * rows + 0.001);
          assert.ok(pos.min[2] >= -0.001 && pos.max[2] <= 0.36);
        }
      }
  }
});

test("middle distance fixtures instance as one coloured finish plus glass and light", () => {
  for (const level of [1, 2]) {
    const bytes = readFileSync(new URL(`../../models/structures/street-front-${level}.glb`, import.meta.url));
    const doc = JSON.parse(bytes.subarray(20, 20 + bytes.readUInt32LE(12)));
    const groups = new Map();
    for (const prim of doc.meshes[0].primitives) {
      const [key, role] = doc.materials[prim.material].name.split(":");
      if (
        !/^(stock-|back[A-Z]|trio|shadePair|wide4-2|sash|pier\d|grid\d|ribbon\d|streetBay|arcade|fluted|belt)/.test(key)
      )
        continue;
      if (!groups.has(key)) groups.set(key, []);
      if (role === "glazing" + level || role === "glow" + level) continue;
      groups.get(key).push(prim);
    }
    assert.ok(groups.size > (level === 1 ? 60 : 8));
    for (const [key, prims] of groups) {
      assert.equal(prims.length, 1, key);
      const { POSITION, COLOR_0 } = prims[0].attributes;
      assert.ok(Number.isInteger(COLOR_0), key);
      assert.equal(doc.accessors[COLOR_0].count, doc.accessors[POSITION].count);
    }
    if (level === 2) assert.ok(groups.has("streetBay"));
  }
});

test("theatre canopy, repair bay and alternate back walls end at their intended distance", () => {
  for (const level of [0, 1, 2, 3]) {
    const bytes = readFileSync(new URL(`../../models/structures/street-front-${level}.glb`, import.meta.url));
    const doc = JSON.parse(bytes.subarray(20, 20 + bytes.readUInt32LE(12)));
    const parts = (key) => doc.meshes[0].primitives.filter((p) => doc.materials[p.material].name.startsWith(key + ":"));
    for (const key of [
      "ticketCanopy",
      "garageBay",
      "garageLift",
      "garageRoll",
      "backSlats",
      "backStudy",
      "backDrapes",
      "backHearth",
      "backCellar",
    ]) {
      const pieces = parts(key);
      assert.equal(pieces.length > 0, level < (key === "ticketCanopy" ? 3 : 2), key);
      for (const p of pieces) {
        const { min, max } = doc.accessors[p.attributes.POSITION];
        if (key === "ticketCanopy") {
          assert.ok(min[0] >= -2.001 && max[0] <= 2.001 && min[1] >= 0 && max[1] <= 0.74 && max[2] <= 1.63);
        } else if (key.startsWith("garage")) {
          assert.ok(min[0] >= -1.71 && max[0] <= 1.71 && min[1] >= 0 && max[1] <= 2.81 && min[2] >= -1.18);
        } else {
          assert.ok(
            min[0] >= -1.271 && max[0] <= 1.271 && min[1] >= 0 && max[1] <= 2.3 && min[2] >= -1.115 && max[2] <= -0.93,
            key,
          );
        }
      }
    }
  }
});

test("timber windows, galleries and eaves have a common footprint at each useful distance", () => {
  for (const level of [0, 1, 2, 3]) {
    const bytes = readFileSync(new URL(`../../models/structures/street-front-${level}.glb`, import.meta.url));
    const doc = JSON.parse(bytes.subarray(20, 20 + bytes.readUInt32LE(12)));
    const parts = (key) => doc.meshes[0].primitives.filter((p) => doc.materials[p.material].name.startsWith(key + ":"));
    for (const key of ["boardMist", "boardSand", "boardGrey", "boardPine"]) {
      const [part] = parts(key);
      assert.ok(part, key);
      if (level < 2) assert.ok(doc.materials[part.material].pbrMetallicRoughness.baseColorTexture);
    }
    for (const key of ["loftVent", "loftBlind", "loftPair", "loftRoom", "timberEave", "timberRail", "timberEnd"]) {
      const pieces = parts(key);
      assert.equal(pieces.length > 0, level < (key === "loftRoom" ? 2 : 3), key);
      if (!pieces.length) continue;
      if (level > 0) assert.equal(pieces.length, 1, key);
      const pos = pieces.map((p) => doc.accessors[p.attributes.POSITION]);
      const range = (i) => [Math.min(...pos.map((a) => a.min[i])), Math.max(...pos.map((a) => a.max[i]))];
      const [left, right] = range(0),
        [base, top] = range(1),
        [back, front] = range(2);
      assert.ok(back >= -0.002 && front <= 1.09, key);
      if (key.startsWith("loft")) {
        if (key === "loftVent") assert.ok(Math.abs(top - 1.6) < 0.001, key);
        assert.ok(Math.abs(left + 1.6) < 0.01 && Math.abs(right - 1.6) < 0.01 && base >= -0.001 && top <= 3.121, key);
      } else if (key === "timberEave") {
        assert.ok(left >= -0.001 && right <= 3.201 && base >= -0.391 && top <= 0.001 && front >= 0.4, key);
      } else {
        assert.ok(left >= -0.01 && right <= 2.401 && base >= -0.35 && top <= 1.16 && front >= 0.94, key);
      }
    }
  }
});
