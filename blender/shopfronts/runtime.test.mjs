import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";

test("a library refresh must preserve the agreed layout version", () => {
  const { variants } = JSON.parse(readFileSync(new URL("../../models/structures/library.json", import.meta.url)));
  assert.deepEqual(variants.find((v) => v.name === "street-front").config, { family: "facade", layout: 8 });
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
      if (/^(letter|cluster-)/u.test(m.name)) continue;
      const paint = m.pbrMetallicRoughness;
      assert.ok(paint.baseColorTexture && Number.isInteger(p.attributes.TEXCOORD_0), m.name);
      assert.equal(!!m.normalTexture, level === 0, m.name);
      assert.equal(!!paint.metallicRoughnessTexture, level === 0, m.name);
    }
  }
});

test("close displays and joinery share one draw per opaque finish while retaining their paint", () => {
  const bytes = readFileSync(new URL("../../models/structures/street-front-0.glb", import.meta.url));
  const doc = JSON.parse(bytes.subarray(20, 20 + bytes.readUInt32LE(12)));
  const groups = new Set();
  const combined = new Set();
  for (const part of doc.meshes[0].primitives) {
    const material = doc.materials[part.material];
    const [key] = material.name.split(":");
    if (material.alphaMode || material.emissiveFactor || /:canvas0$/u.test(material.name)) continue;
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
  for (const key of ["stock-postcards", "stock-coldcase", "backStudy", "shallow2", "baySolo", "wide4-2"]) assert.ok(combined.has(key), key);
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

test("potted plants and furniture are independently placeable, with contact datums in metres", () => {
  const objects = {
    "stock-orders": [1.19, 1.42, 0.95],
    roomLedge: [0.98, 1.10, 0.87],
    roomPerch: [0.70, 0.92, 0.32],
    roomDip: [1.24, 1.32, 0.73],
    roomCones: [0.18, 0.28, 0.19],
    roomInfuser: [1.41, 1.76, 0.72],
    roomEspresso: [1.38, 1.76, 0.72],
    "stock-juice": [1.38, 1.76, 0.98],
    roomStraws: [0.17, 0.33, 0.24],
    roomColdCup: [0.19, 0.31, 0.11],
    roomCase: [1.2, 1.46, 0.76],
    roomCooler: [1.8, 2.02, 0.78],
    roomHandoff: [1.23, 1.56, 0.77],
    roomRack: [1.49, 1.77, 0.44],
    roomNotice: [0.48, 0.79, 0.45],
    roomMat: [0.008, 0.017, 0.61],
    roomFamily: [0.75, 0.77, 0.68],
    roomCaddy: [0.16, 0.26, 0.24],
    roomTumbler: [0.09, 0.15, 0.055],
    roomChair: [0.84, 1, 0.3],
    roomBentwood: [0.84, 1, 0.3],
    roomBooth: [0.92, 1.14, 0.81],
    roomTable: [0.75, 0.77, 0.43],
    roomRound: [0.75, 0.77, 0.43],
    pottedSnake: [0.93, 1.52, 0.39],
    pottedPalm: [1.35, 2.12, 0.65],
    pottedFig: [1.35, 2.12, 0.65],
    roomPendant: [0.22, 0.32, 0.23],
    roomCable: [0.99, 1.01, 0.03],
    roomBottle: [0.29, 0.34, 0.05],
    roomService: [0.12, 0.24, 0.21],
    roomCup: [0.06, 0.13, 0.12],
    roomPosy: [0.19, 0.36, 0.14],
  };
  const near = {};
  for (const level of [0, 1, 2, 3]) {
    const bytes = readFileSync(new URL(`../../models/structures/street-front-${level}.glb`, import.meta.url));
    const doc = JSON.parse(bytes.subarray(20, 20 + bytes.readUInt32LE(12)));
    for (const [key, [low, high, radius]] of Object.entries(objects)) {
      const parts = doc.meshes[0].primitives.filter((p) => doc.materials[p.material].name.startsWith(key + ":"));
      const limit = ["roomStraws", "roomColdCup", "roomService", "roomCup", "roomPosy", "roomBottle", "roomCaddy", "roomTumbler", "roomNotice"].includes(key) ? 1 : 2;
      assert.equal(parts.length > 0, level < limit, key + " L" + level);
      if (!parts.length) continue;
      const points = parts.map((p) => doc.accessors[p.attributes.POSITION]);
      const bottom = Math.min(...points.map((a) => a.min[1])),
        top = Math.max(...points.map((a) => a.max[1]));
      assert.ok(Math.abs(bottom) < 0.001 && top >= low && top <= high, key + " vertical " + bottom + " " + top);
      assert.ok(
        points.every((a) => [0, 2].every((i) => a.min[i] >= -radius && a.max[i] <= radius)),
        key + " footprint",
      );
      const faces = parts.reduce((n, p) => n + doc.accessors[p.indices].count / 3, 0);
      if (level === 0) near[key] = faces;
      else assert.ok(faces < near[key], key + " should simplify");
    }
  }
});

test("deep storefront openings stay clear all the way to the shared furniture", () => {
  for (const level of [0, 1, 2, 3]) {
    const bytes = readFileSync(new URL(`../../models/structures/street-front-${level}.glb`, import.meta.url));
    const doc = JSON.parse(bytes.subarray(20, 20 + bytes.readUInt32LE(12)));
    const shapes = (key) =>
      doc.meshes[0].primitives
        .filter((p) => doc.materials[p.material].name.startsWith(key + ":"))
        .map((p) => doc.accessors[p.attributes.POSITION]);
    for (const name of [
      "roomGlass",
      "roomDoor",
      "roomShell",
      "roomCurtain",
      "roomHost",
      "roomTable",
      "roomBooth",
      "venueBay",
      "venueDoor",
      "privacy",
      "stock-playbills",
      "stock-nightlife",
      "stock-flyers",
    ]) {
      assert.equal(shapes(name).length > 0, level < 2, name);
    }
    if (level >= 2) continue;
    assert.ok(
      shapes("roomGlass").every((a) => a.min[2] > -0.65),
      "display well seals a through window",
    );
    assert.ok(
      shapes("roomDoor").every((a) => a.min[2] > -0.57),
      "rear wall behind a glazed door",
    );
    for (const name of ["roomTable", "roomBooth"]) {
      const a = shapes(name);
      assert.ok(Math.min(...a.map((p) => p.min[1])) < 0.001);
      assert.ok(
        a.every((p) => p.min[0] >= -0.81 && p.max[0] <= 0.81 && p.min[2] >= -0.74 && p.max[2] <= 0.74),
        name,
      );
    }
    for (const key of ["stock-stage", "stock-decks"]) assert.deepEqual(shapes(key), []);
    for (const key of ["stock-restaurant0", "stock-restaurant1", "stock-cafe1"]) {
      assert.ok(
        shapes(key).every((a) => a.max[1] < 0.801),
        "unsupported floating menu in " + key,
      );
    }
  }
});

test("the beauty counter holds small round bottles and dispensers", () => {
  const bytes = readFileSync(new URL("../../models/structures/street-front-0.glb", import.meta.url));
  const doc = JSON.parse(bytes.subarray(20, 20 + bytes.readUInt32LE(12)));
  const pieces = doc.meshes[0].primitives.filter((p) => doc.materials[p.material].name.startsWith("stock-beauty:"));
  assert.ok(pieces.some((p) => doc.materials[p.material].name.includes("bottle")));
  assert.ok(pieces.every((p) => doc.accessors[p.attributes.POSITION].max[1] <= 1.15));
});

test("light mineral walls have a smooth white finish independent of interior plaster", () => {
  for (const level of [0, 1, 2, 3]) {
    const bytes = readFileSync(new URL(`../../models/structures/street-front-${level}.glb`, import.meta.url));
    const doc = JSON.parse(bytes.subarray(20, 20 + bytes.readUInt32LE(12)));
    const wall = doc.materials.find((m) => m.name === "plaster:plaster" + level);
    const pbr = wall.pbrMetallicRoughness;
    const [red, green, blue] = pbr.baseColorFactor;
    assert.ok(blue > 0.55 && red - blue < 0.13 && green >= blue, "level " + level);
    if (level < 2) {
      const siding = doc.materials.find((m) => m.name === "chalk:chalk" + level);
      assert.ok(pbr.baseColorTexture);
      assert.notEqual(pbr.baseColorTexture.index, siding.pbrMetallicRoughness.baseColorTexture.index);
    }
  }
});

test("merchandise islands leave a view through the store and lamps vary in height", () => {
  for (const level of [0, 1]) {
    const bytes = readFileSync(new URL(`../../models/structures/street-front-${level}.glb`, import.meta.url));
    const doc = JSON.parse(bytes.subarray(20, 20 + bytes.readUInt32LE(12)));
    const height = (key) =>
      Math.max(
        ...doc.meshes[0].primitives
          .filter((p) => doc.materials[p.material].name.startsWith("stock-" + key + ":"))
          .map((p) => doc.accessors[p.attributes.POSITION].max[1]),
      );
    for (const key of ["shop0", "editions", "reception", "records"]) {
      assert.ok(height(key) >= 0.8 && height(key) <= 1.32, key + " sightline");
    }
    assert.ok(height("shop1") > 1.42, "tall stock goes further inside");
    assert.ok(height("lamps") > 1.5, "floor standard");
    if (level === 0) {
      for (const finish of ["glass0", "finish-wood0"]) {
        for (const key of ["stock-orders", "stock-checkout"]) {
          assert.ok(
            doc.materials.some((m) => m.name === key + ":" + finish),
            key + " " + finish,
          );
        }
      }
    }
  }
});

test("specialty inserts fit a single shelf bay behind the glass", () => {
  const keys =
    "editions lamps reception shop0 shop1 checkout clothing1 books banquet wok tacos sandwich burgers pasta espresso scoops gallery pottery bicycle sofa pet clinic lodging mail billiards desks records computers motors storage listings cinema arcade tattoo beauty spa yoga herbal humidor paint kitchen guitar toys luggage tailor rolls bolts cutting linens catch grill rotisserie cheese sweets paper waiting rehab vet consult drafts archive shared classroom playroom sparring camera exhibit portraits playbills nightlife flyers session pumps curio booth postcards press coldcase banchan spit brunch simmer salad".split(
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

test("shared lettering keeps the printed shape of a joined syllable at both sign levels", () => {
  const syllable = "স্তু";
  const sequence = [...syllable].map(c => c.codePointAt(0)).join(".");
  for (const level of [0, 1]) {
    const bytes = readFileSync(new URL(`../../models/structures/street-front-${level}.glb`, import.meta.url));
    const doc = JSON.parse(bytes.subarray(20, 20 + bytes.readUInt32LE(12)));
    const ids = doc.materials.flatMap((m, i) => m.name.startsWith("cluster-" + sequence + "-") ? [i] : []);
    assert.equal(ids.length, 1, "one reusable mesh for " + syllable);
    const part = doc.meshes[0].primitives[ids[0]];
    assert.ok(doc.accessors[part.indices].count > 30);
  }
});

test("the same supplemental glyphs are shared across typefaces at both sign levels", () => {
  const symbols = JSON.parse(readFileSync(new URL("./sign-characters.json", import.meta.url)));
  const segmenter = new Intl.Segmenter("und", { granularity: "grapheme" });
  const alphabet = new Set();
  for (const seq of symbols) {
    const glyph = String.fromCodePoint(...seq);
    assert.equal(glyph.normalize("NFC"), glyph);
    assert.equal([...segmenter.segment(glyph)].length, 1, glyph);
    assert.ok(!alphabet.has(glyph), "duplicate " + glyph);
    alphabet.add(glyph);
  }
  for (const c of ["小", "店", "ñ", "স্তু"]) assert.ok(alphabet.has(c), c);
  for (const level of [0, 1]) {
    const bytes = readFileSync(new URL(`../../models/structures/street-front-${level}.glb`, import.meta.url));
    const doc = JSON.parse(bytes.subarray(20, 20 + bytes.readUInt32LE(12)));
    const counts = new Map();
    for (const m of doc.materials) {
      if (!/^(letter|cluster-)/u.test(m.name)) continue;
      const [face, code, width] = m.name.split(":")[0].split("-");
      const seq = code.split(".").map(Number);
      assert.equal(face === "cluster", seq.length > 1);
      assert.ok(+width > 0);
      const glyph = String.fromCodePoint(...seq);
      counts.set(glyph, (counts.get(glyph) ?? 0) + 1);
    }
    for (const glyph of alphabet) assert.ok([1, 3].includes(counts.get(glyph)), glyph);
    assert.equal(counts.get("店"), 1);
    assert.equal(counts.get("স্তু"), 1);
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

test("distant roof triangles match the close flat roof swatch", () => {
  const dial = JSON.parse(readFileSync(new URL("../../textures/swatches/roof_flat3.0/dial.json", import.meta.url)));
  const target = Buffer.from(dial.target_colour.slice(1), "hex");
  for (const level of [2, 3]) {
    const bytes = readFileSync(new URL(`../../models/structures/street-front-${level}.glb`, import.meta.url));
    const doc = JSON.parse(bytes.subarray(20, 20 + bytes.readUInt32LE(12)));
    for (const key of ["roofL", "roofR"]) {
      const roof = doc.materials.find(m => m.name.split(":")[0] === key);
      const rgb = roof.pbrMetallicRoughness.baseColorFactor.slice(0, 3);
      rgb.forEach((value, i) => {
        const srgb = value <= 0.0031308 ? 12.92 * value : 1.055 * value ** (1 / 2.4) - 0.055;
        assert.ok(Math.abs(255 * srgb - target[i]) < 6, `${key} level ${level} channel ${i} differs from roof paint`);
      });
    }
  }
});
