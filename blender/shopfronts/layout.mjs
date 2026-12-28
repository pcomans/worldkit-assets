import { layout as apartments } from "./apartments.mjs";
// All weights in percent. Keep in sync with the inventory schedule.
const weights = {
  entry: { left: 25, centre: 50, right: 25 },
  recess: { splay: 69, shallow: 31 },
  joinery: { wood: 38, steel: 34, wide: 28 },
  awning: { hood: 12, none: 47, stripe: 13, canvas: 18, marquee: 10 },
  board: { frieze: 44, plainBoard: 33, tablet: 23 },
  paint: { dark: 40, cream: 22, colour: 38 },
  blade: { yes: 28, no: 72 },
  security: { clear: 76, gate: 14, roller: 10 },
  greenery: { planters: 35, bare: 65 },
  lighting: { spots: 47, plain: 53 },
};
function variation(lot) {
  for (const [key, value] of Object.entries(lot.choices ?? {})) {
    if (!Object.hasOwn(weights, key) || !Object.hasOwn(weights[key], value))
      throw Error("Invalid storefront choice " + key + "=" + value);
  }
  let s = lot.seed | 0;
  function mix(s) {
    let t = Math.imul(s ^ (s >>> 16), 0x7feb352d);
    t = Math.imul(t ^ (t >>> 15), 0x846ca68b);
    return ((t ^ (t >>> 16)) >>> 0) / 4294967296;
  }
  function next() {
    s = (Math.imul(1664525, s) + 1013904223) | 0;
    return mix(s);
  }
  // Draw each field from its own stream. Adding a new choice leaves existing shops stable.
  const style = {};
  for (const [key, values] of Object.entries(weights)) {
    let state = s;
    for (const c of { awning: "awningType", entry: "position" }[key] || key)
      state = Math.imul(state ^ c.charCodeAt(0), 16777619);
    let n = 100 * mix(state);
    for (const [option, share] of Object.entries(values)) {
      if ((n -= share) < 0) {
        style[key] = option;
        break;
      }
    }
    const pick = lot.choices?.[key];
    if (Object.hasOwn(values, pick)) style[key] = String(pick);
  }
  return { style, next, one: (arr) => arr[Math.floor(arr.length * next())] };
}
const p = (i) => "painted_smooth." + i,
  stone = (i) => "stone_terracotta." + i,
  metal = (i) => "metal_sheet." + i;
const trades = {
  // paint options, display sill, preferred module, rear wall
  restaurant: [[20, 17, 15, 8], 0.49, 2.81, "glass.3"],
  cafe: [[17, 16, 8, 7], 0.41, 2.57, "glass.3"],
  bar: [[15, 20, 17, 11], 0.69, 2.43, "glass.2"],
  grocery: [[9, 17, 7, 13], 0.28, 3.14, "glass.0"],
  clothing: [[11, 10, 17, 15], 0.22, 3.7, "glass.5"],
  bank: [[8, 21, 17, 6], 0.57, 2.76, "glass.0"],
  hairdresser: [[15, 17, 22, 14], 0.28, 2.55, "glass.5"],
  laundry: [[21, 14, 8, 17], 0.24, 3.27, "glass.0"],
  pharmacy: [[17, 9, 21, 8], 0.42, 3.1, "glass.5"],
  bakery: [[7, 17, 16, 20], 0.46, 2.54, "glass.3"],
  shop: [[8, 9, 13, 7], 0.37, 2.75, "glass.0"],
  gym: [[6, 8, 11, 20], 0.3, 3.52, "glass.2"],
};
function tenant(tags) {
  const cuisines = (tags.cuisine || "").split(";").map((x) => x.trim());
  const food = ["restaurant", "fast_food", "cafe"].includes(tags.amenity);
  const specialty =
    food &&
    ["bubble_tea", "pizza", "thai", "indian"].find((x) => cuisines.includes(x));
  const shop = {
    clothes: "clothing",
    boutique: "clothing",
    fashion: "clothing",
    beauty: "hairdresser",
    convenience: "grocery",
    supermarket: "grocery",
    greengrocer: "grocery",
    dry_cleaning: "laundry",
  };
  const amenity = { pub: "bar", fast_food: "restaurant" };
  const use =
    tags.leisure === "fitness_centre"
      ? "gym"
      : tags.shop
        ? shop[tags.shop] || tags.shop
        : amenity[tags.amenity] || tags.amenity;
  const trade =
    specialty === "bubble_tea"
      ? "cafe"
      : Object.hasOwn(trades, use)
        ? use
        : "shop";
  return { trade, specialty, name: tags.name?.trim() };
}
function palette(trade, style, one) {
  const hue = p(one(trades[trade][0])),
    dark = one([p(11), p(6), metal(22), stone(33)]),
    cream = p(1);
  const base = one([stone(18), stone(21), hue, dark, stone(32)]);
  const frame =
    style.joinery === "wood"
      ? one([hue, dark, p(6)])
      : one([metal(22), "frame.0", "frame.0", metal(20)]);
  const fascia =
    style.paint === "cream" ? cream : style.paint === "dark" ? dark : hue;
  const bright =
    ["cream"].includes(style.paint) || [p(14), p(10)].includes(fascia);
  return {
    base,
    frame,
    fascia,
    glazing: "window_glass",
    ink: bright ? p(11) : p(0),
    pin: bright ? p(12) : one([p(1), p(3), metal(27)]),
    sill: one([base, frame, stone(19)]),
    edge: one([frame, metal(18), hue]),
    door: one([hue, hue, frame]),
    farGlass:
      {
        restaurant: metal(30),
        bakery: metal(30),
        cafe: metal(30),
        gym: "glass.2",
        bar: "glass.2",
      }[trade] || "glass.0",
    doorShade: "glass.2",
    liner: p(6),
    back: trades[trade][3],
    transom: one(["glass.0", "glass.1", "glass.5", "glass.9"]),
    metal: metal(26),
    lamp: one([metal(18), hue, metal(22)]),
    glow: p(1),
    glass: "glass.0",
    paving: stone(19),
    wood: p(12),
    gold: p(16),
    chrome: metal(26),
    black: p(11),
    green: p(17),
    leaf: p(9),
    red: p(22),
    cream: p(1),
    brass: metal(18),
    orange: p(13),
    seat: one([p(20), p(15), p(6)]),
    paper: p(0),
    screen: "glass.8",
    mirror: "glass.4",
    pot: one([p(7), p(13), p(6)]),
    ceramic: stone(28),
    earth: p(12),
    sage: metal(29),
    vinyl: p(1),
    garment: p(1),
    pier: one([base, frame]),
    item: hue,
    counter: stone(17),
    accent: hue,
    shutter: metal(17),
    binding: cream,
    cloth: one([hue, hue, frame]),
    stripe: p(1),
  };
}
function length(lot, s) {
  const a = lot.outline[s],
    b = lot.outline[(s + 1) % lot.outline.length];
  return Math.hypot(b[0] - a[0], b[1] - a[1]);
}
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));

// Find one continuous strip of floor behind the street line. Clip the other
// edges to the maximum well depth before projecting their obstructions onto U.
// This also handles an acute end, a notch or a return behind a thin wing.
function clearSpan(lot, side, left, right, depth) {
  const O = lot.outline,
    origin = O[side],
    tip = O[(side + 1) % O.length];
  const len = length(lot, side),
    dx = (tip[0] - origin[0]) / len,
    dy = (tip[1] - origin[1]) / len;
  const local = O.map(([x, y]) => [
    (x - origin[0]) * dx + (y - origin[1]) * dy,
    (y - origin[1]) * dx - (x - origin[0]) * dy,
  ]);
  let spans = [[left, right]];
  for (let i = 0; i < O.length; i++) {
    if (i === side) continue;
    const [u, y] = local[i],
      [v, z] = local[(i + 1) % O.length];
    if (Math.max(y, z) < 0.001 || Math.min(y, z) > depth) continue;
    const at = (h) => u + ((v - u) * (clamp(h, 0, depth) - y)) / (z - y);
    const a = z === y ? u : at(y),
      b = z === y ? v : at(z),
      lo = Math.min(a, b) - 0.04,
      hi = Math.max(a, b) + 0.04;
    spans = spans.flatMap(([l, r]) =>
      [
        [l, Math.min(r, lo)],
        [Math.max(l, hi), r],
      ].filter(([p, q]) => q > p),
    );
  }
  return spans.sort(([a, b], [c, d]) => d - c - (b - a))[0] || [0, 0];
}

export function shopfront(lot, shop) {
  const { side, u0, u1, z0, z1 } = shop,
    width = u1 - u0,
    street = lot.sides[side],
    len = length(lot, side);
  const floor = (u) =>
    street.ground[0] + ((street.ground[1] - street.ground[0]) * u) / len;
  const high = (a, b) => Math.max(floor(a), floor(b), z0);
  let seed = lot.seed;
  const brand = lot.tags["brand:wikidata"] || lot.tags.brand;
  if (brand) {
    seed = 2166136261;
    for (const c of brand) seed = Math.imul(seed ^ c.codePointAt(0), 16777619);
  }
  const { style, one } = variation({ ...lot, seed });
  const vacant = lot.tags.shop === "vacant";
  if (vacant)
    Object.assign(style, {
      security: "roller",
      blade: "no",
      lighting: "plain",
      greenery: "bare",
    });
  const { trade, specialty, name } = tenant(lot.tags);
  const colours = palette(trade, style, one);
  const parts = [],
    runs = [],
    walls = [
      {
        side,
        u0,
        u1,
        z0: Math.min(z0, floor(u0), floor(u1)) - 0.58,
        z1,
        swatch: style.paint === "colour" ? "tile" : colours.base,
      },
    ];
  const result = { colours, walls, parts, runs, roofs: [], surfaces: [] };
  const add = (part, u, z, scale = 1, overrides) =>
    parts.push({ part, side, u, z, scale, colours: overrides });
  const run = (part, u0, u1, z) =>
    runs.push({ part, side, u0, u1, z, mitre: [false, false] });
  if (street.kind !== "street" || width < 1.68 || z1 - high(u0, u1) < 2.23)
    return result;
  const board = z1 - high(u0, u1) > 3.18 && width > 2.94;
  const datum = z1 - (board ? 0.858 : 0.055),
    head = datum - 0.086;
  const mid = (u0 + u1) / 2;
  if (board) {
    run(style.board, u0 + 0.049, u1 - 0.049, datum);
    if (style.board === "tablet") {
      const radius = Math.min(width * 0.451, 2.823);
      run("cartouche", mid - radius, mid + radius, datum);
    }
    if (!vacant && name && side === lot.front && width >= 3.38)
      parts.push({
        part: "fascia-name",
        text: name,
        width: Math.min(5, width - 0.75),
        side,
        u: mid,
        z: datum + 0.37,
      });
  }
  const edge = width < 4 ? 0.2 : clamp(width * 0.038, 0.26, 0.53);
  // Reserve a solid return behind the first shop's display at a street corner.
  const n = lot.outline.length;
  const joint = (j) =>
    side !== lot.front && lot.sides[(side + j + n) % n].kind === "street";
  const left = Math.max(u0 + edge, joint(-1) ? 1.39 : 0),
    right = Math.min(u1 - edge, joint(1) ? len - 1.39 : len);
  let [a, b] = clearSpan(lot, side, left, right, 1.294);
  const thin = b - a < 1.41;
  if (thin) [a, b] = clearSpan(lot, side, left, right, 0.453);
  if (b - a < 1.41) return result;
  let door = (a + b) / 2;
  const gap = style.joinery === "wood" ? 0.32 : 0.242;
  const offset = Math.min(1.01, (b - a) / 2);
  let pos = style.entry;
  if (b - a < 5.25 && pos === "centre") pos = one(["left", "right"]);
  if (pos === "left") door = a + offset;
  if (pos === "right") door = b - offset;
  let dz = high(door - offset, door + offset) + 0.024;
  let index = clamp(Math.round((head - dz - 2.45) / 0.34), 0, 7);
  const scale = Math.min(
    (b - a) / 1.65,
    (head - dz) / (2.45 + 0.34 * index),
    1.081,
  );
  const dw = scale * 0.825;
  dz = high(door - dw, door + dw) + 0.024;
  if (
    scale < 0.85 ||
    dz + scale * 2.216 > head ||
    dz - Math.max(floor(door - dw), floor(door + dw)) > 0.31
  )
    return result;
  add((thin ? "shallow" : style.recess) + index, door, dz, scale);
  if (vacant) parts.at(-1).notice = null;
  if (dz - Math.min(floor(door - dw), floor(door + dw)) > 0.16)
    add("step", door, dz - 0.138, scale);
  const displays = [];
  function row(start, end) {
    const space = end - start;
    if (space < 1.28) return;
    const target = trades[trade][2] * (style.joinery === "wide" ? 1.18 : 1);
    const count = Math.max(
      1,
      Math.ceil((space + gap) / (4.1 + gap)),
      Math.round((space + gap) / (target + gap)),
    );
    const size = (space + gap) / count - gap;
    for (let j = 0; j < count; j++) {
      let x = start + j * (size + gap) + size / 2;
      const ground = high(x - size / 2, x + size / 2);
      const sill = trades[trade][1];
      const clear = head - ground;
      // Standard lights. Compare the cost of a wider pier with raising the sill.
      let best = Infinity,
        light;
      for (let k = 0; k < 10; k++)
        for (let i = 0; i < 8; i++) {
          let w = 1.38 + 0.29 * k,
            h = 1.95 + 0.32 * i;
          let s = Math.min(size / w, (clear - 0.181) / h, 1.147);
          if (s < 0.851) continue;
          const penalty =
            (size - w * s) * 1.1 +
            Math.abs(clear - sill - h * s) +
            Math.abs(1 - s) * 0.65;
          if (penalty < best) {
            best = penalty;
            light = { k, i, s, w: w * s, h: h * s, z: head - h * s, x };
          }
        }
      if (!light) continue;
      const { k, i, s, z } = light;
      add(style.joinery + k + "-" + i, x, z, s);
      displays.push(light);
    }
  }
  if (!thin) {
    row(a, door - dw - gap);
    row(door + dw + gap, b);
  }
  const awning = style.awning;
  const hood = (x, w, type) => {
    const j = clamp(Math.round((w - 1.49) / 0.335), 0, 9);
    const k = w / (1.49 + 0.335 * j);
    const drop = type === "hood" ? 0.75 : 0.665;
    const space = head - Math.max(0, high(x - w / 2, x + w / 2));
    const shallow = space - drop * k < 2.51;
    if (k >= 0.85 && k <= 1.15 && space - (shallow ? 0.452 : drop) * k >= 2.18)
      add((shallow ? "short-" : "") + type + j, x, head, k);
  };
  if (board) {
    if (awning === "marquee") {
      const drop = clamp(head - 2.78 - high(u0, u1), 0, 0.412);
      if (head - 0.26 - high(u0, u1) > 2.51)
        run("marquee", a - 0.139, b + 0.139, head - drop);
    } else if (awning === "hood") hood(door, 2 * dw + 0.207, "hood");
    else if (awning !== "none") {
      for (const light of displays) hood(light.x, light.w + 0.153, awning);
      if (width > 6.8) hood(door, dw * 2 + 0.153, awning);
    }
    if (
      style.lighting === "spots" &&
      width > 5.3 &&
      datum - high(u0, u1) > 2.74
    ) {
      const span = Math.min(width - 1.9, 6.44);
      const n = 2;
      for (let i = 0; i < n; i++)
        add("neck", (u0 + u1) / 2 + span * (i / (n - 1) - 0.5), datum + 0.681);
    }
    if (style.blade === "yes" && width > 6.09 && datum - high(u0, u1) > 2.52) {
      const x = door > (u0 + u1) / 2 ? u1 - 0.354 : u0 + 0.354;
      add("blade-" + trade, x, datum + 0.339);
    }
  }
  if (style.security !== "clear" && displays.length) {
    const q = displays[door > (a + b) / 2 ? 0 : displays.length - 1];
    add(style.security + q.k + "-" + q.i, q.x, q.z, q.s);
  }
  const endPiers = style.joinery === "wood" || style.board === "frieze";
  if (endPiers && edge >= 0.284) {
    for (const x of [
      u0 + Math.max(0.19, edge * 0.49),
      u1 - Math.max(0.19, edge * 0.49),
    ]) {
      const d = head - floor(x);
      const j = clamp(Math.round((d - 2.37) / 0.43), 0, 6);
      const k = d / (2.37 + 0.43 * j);
      if (k >= 0.85 && k <= 1.15) add("pier" + j, x, head - d, k);
    }
  }
  if (style.greenery === "planters") {
    for (const sign of [-1, 1]) {
      let x = door + sign * (dw + 0.403);
      if (x > u0 + 0.287 && x < u1 - 0.287) add("pot", x, floor(x));
    }
  }
  if (vacant) return result;
  // Allow the cake and garment windows to swap places between tenants.
  let variant = ["bakery", "clothing"].includes(trade) ? lot.seed & 1 : 0;
  for (const [bay, q] of displays.entries()) {
    const { x, w, h, s, z } = q;
    const panels = Math.max(
      1,
      Math.round(
        (1.38 + 0.29 * q.k) /
          { steel: 1.24, wood: 1.56, wide: 2.36 }[style.joinery],
      ),
    );
    const tall = h * (style.joinery === "wide" ? 0.86 : 0.818);
    const y = z + clamp(1.8 + floor(x) - z, 0.91, tall - 0.37);
    const panel = w / panels;
    const far = x + (door > x ? 1 : -1) * (panel - w) * 0.5;
    if (bay === 0 && panel > 1.05 && ["restaurant", "bar"].includes(trade)) {
      const u = x + (door > x ? 1 : -1) * (w / 2 - 0.399);
      if (y - z > 0.977) add("menu", u, z + 0.158);
    }
    const count = clamp(Math.floor((w - 0.065) / 1.24), 1, 3);
    const spacing = (w - 0.071) / count;
    const propScale = Math.min(
      spacing / 1.26,
      (h * 0.815 - 0.08) / 1.63,
      s * 1.14,
      1.114,
    );
    if (propScale < 0.85) continue;
    for (let i = 0; i < count; i++) {
      const u = x + (i - (count - 1) / 2) * spacing;
      const overrides = {
        garment: one([p(1), p(0), p(23), p(17)]),
        item: one([p(15), p(21), p(7), p(17), p(14)]),
        seat: one([p(6), p(20), p(12)]),
      };
      const alt =
        trade === "grocery"
          ? variant % 3 === 1
            ? 1
            : 0
          : trade === "bank"
            ? variant === 0
              ? 0
              : 1
            : trade === "bar"
              ? variant % 3 === 0
                ? 0
                : 1
              : trade === "clothing"
                ? (variant + Math.floor(variant / 2)) % 2
                : variant % 2;
      const pickup =
        lot.tags.amenity === "fast_food" && variant === (specialty ? 1 : 0);
      const checkout = lot.tags.shop === "supermarket" && variant === 0;
      const item = checkout
        ? "checkout"
        : pickup
          ? "pickup"
          : specialty && variant === 0
            ? specialty
            : trade + alt;
      add("stock-" + item, u, z, propScale, overrides);
      variant++;
    }
  }
  return result;
}

export function layout(lot) {
  const { outline, sides, front, seed, storeys, height_m } = lot;
  if (!Number.isSafeInteger(seed)) throw Error("Expected an integer seed");
  if (!Number.isInteger(storeys) || storeys < 1)
    throw Error("Expected positive storeys");
  if (!Number.isFinite(height_m) || height_m <= 0)
    throw Error("Expected positive height_m");
  if (!Number.isInteger(front) || sides[front]?.kind !== "street")
    throw Error("Front must be on a street");
  if (outline.length < 3 || sides.length !== outline.length)
    throw Error("Expected one side per outline edge");
  let area = 0;
  for (const [i, [x, y]] of outline.entries()) {
    const [u, v] = outline[(i + 1) % outline.length];
    if (![x, y].every(Number.isFinite) || Math.hypot(u - x, v - y) < 0.001)
      throw Error("Invalid edge " + i);
    const { kind, ground } = sides[i];
    if (
      !["party", "street", "yard"].includes(kind) ||
      ground?.length !== 2 ||
      !ground.every(Number.isFinite)
    )
      throw Error("Invalid side " + i);
    area += x * v - y * u;
  }
  if (!(area > 0)) throw Error("Expected a counterclockwise outline");
  if (
    lot.tags.building === "apartments" &&
    !lot.tags.shop &&
    !lot.tags.amenity &&
    !lot.tags.leisure
  ) {
    if (storeys < 3 || storeys > 6)
      throw Error("Apartments need three to six storeys");
    return apartments({ ...lot, use: null });
  }
  if (
    !lot.tags.shop &&
    ![
      "cafe",
      "restaurant",
      "fast_food",
      "bank",
      "pharmacy",
      "bar",
      "pub",
    ].includes(lot.tags.amenity) &&
    lot.tags.leisure !== "fitness_centre"
  )
    throw Error("A storefront needs a mapped tenant");

  const { one } = variation({ ...lot, seed: lot.seed ^ 0x2cd42e }),
    H = lot.height_m,
    n = lot.outline.length;
  const colours = {
    wall: one([
      "brick.7",
      "brick.5",
      p(2),
      p(1),
      p(18),
      "brick.4",
      "brick.1",
      p(23),
    ]),
    upperGlass: one(["glass.0", "glass.9", "glass.2"]),
    stone: one([stone(1), stone(15), stone(17)]),
    trim: one([p(1), p(0), p(6)]),
    blind: "glass.0",
    mullion: "frame.0",
  };
  const parts = [],
    walls = [],
    runs = [];
  const floorCount = Math.max(1, lot.storeys | 0);
  const grade = Math.max(
    0,
    ...lot.sides.filter((q) => q.kind === "street").flatMap((q) => q.ground),
  );
  const band =
    floorCount === 1
      ? H - 0.08
      : Math.min(
          H - 0.08,
          Math.max(
            grade + 2.65,
            Math.min(
              grade + 4.18,
              H - (floorCount - 1) * 2.82,
              grade + (H - grade) / floorCount + 0.52,
            ),
          ),
        );
  const pitch = (H - band) / Math.max(1, floorCount - 1);
  for (let side = 0; side < n; side++) {
    const info = lot.sides[side],
      w = length(lot, side),
      street = info.kind === "street";
    let low = Math.min(...info.ground) - 0.65;
    if (street && side === lot.front) {
      const base = shopfront(lot, {
        side,
        u0: 0,
        u1: w,
        z0: Math.min(...info.ground),
        z1: band,
      });
      Object.assign(colours, base.colours);
      parts.push(...base.parts);
      runs.push(...base.runs);
      walls.push(...base.walls);
      low = band;
    }
    if (low < H)
      walls.push({ side, u0: 0, u1: w, z0: low, z1: H, swatch: "wall" });
    if (!street || w < 1.9 || floorCount < 2 || pitch < 2.52) continue;
    const bays = Math.max(1, Math.floor(w / 2.22));
    for (let j = 0; j < bays; j++)
      for (let f = 1; f < floorCount; f++) {
        const z =
          band + (f - 1) * pitch + Math.min(0.72, (pitch - 2.06) * 0.63);
        if (z >= Math.max(...info.ground) && z + 1.78 < H - 0.55)
          parts.push({
            part: "sash",
            side,
            u: ((j + 0.5) * w) / bays,
            z,
            colours: {
              blind: one(["glass.5", "glass.0", "glass.9", "glass.4"]),
            },
          });
      }
    runs.push({
      part: "cap",
      side,
      u0: 0.016,
      u1: w - 0.016,
      z: H - 0.66,
      mitre: [false, false],
    });
    runs.push({
      part: "belt",
      side,
      u0: 0.012,
      u1: w - 0.012,
      z: band,
      mitre: [false, false],
    });
  }
  return {
    colours,
    parts,
    runs,
    walls,
    roofs: [{ z: H, swatch: "roof_membrane.2" }],
  };
}
