// Each decision has its own stream. Attribute edits don't reshuffle the rest of a façade.
const shares = {
  wall_material: { brick: 0.47, painted_smooth: 0.33, stone_terracotta: 0.2 },
  wall_colour: {
    white: 0.22,
    cream: 0.18,
    tan: 0.16,
    beige: 0.15,
    red_brick: 0.13,
    light_grey: 0.08,
    blue_grey: 0.04,
    green: 0.04,
  },
  frame_colour: { light: 0.48, dark: 0.44, coloured: 0.08 },
  window_arrangement: {
    punched: 0.66,
    grid_infill: 0.31,
    vertical_strips: 0.03,
  },
  window_panes: {
    sash: 0.5,
    few_lights: 0.24,
    small_pane_grid: 0.12,
    paired: 0.08,
    three_part: 0.06,
  },
  window_shape: { upright: 0.75, arched: 0.17, wide: 0.08 },
  ornament: { ornate: 0.54, modest: 0.43, plain: 0.03 },
  roofline: {
    projecting_cornice: 0.78,
    shaped_parapet: 0.1,
    plain_parapet: 0.12,
  },
  ground_frontage: {
    large_glazing: 0.64,
    ordinary_windows: 0.27,
    vehicle_entry: 0.065,
    service_doors: 0.025,
  },
  main_entrance: { portal: 0.35, recessed: 0.3, canopy: 0.22, flush: 0.13 },
  fire_escape: { yes: 0.32, no: 0.68 },
  bay_windows_solid: { yes: 0.16, no: 0.84 },
  balconies_projecting: { yes: 0.09, no: 0.91 },
  shop_grille: { yes: 0.24, no: 0.76 },
  awning: { yes: 0.26, no: 0.74 },
  rooftop_features: { stair: 0.56, vents: 0.33, tank: 0.055, bare: 0.055 },
};
const clamp = (x, lo, hi) => Math.min(hi, Math.max(lo, x));
const cols = {
  brick: [5, 7, 16, 4, 17, 8, 15, 14],
  painted_smooth: [0, 1, 19, 2, 7, 4, 14, 9],
  stone_terracotta: [25, 20, 24, 18, 27, 19, 14, 13],
};
function choices(lot) {
  const rnd = (key) => {
    let h = (lot.seed | 0) ^ 0x811c9dc5;
    for (const c of key) h = Math.imul(h ^ c.charCodeAt(0), 16777619);
    h = Math.imul(h ^ (h >>> 16), 0x7feb352d);
    h = Math.imul(h ^ (h >>> 15), 0x846ca68b);
    return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
  };
  const draw = (key, items) => items[Math.floor(rnd(key) * items.length)];
  const c = lot.choices || {},
    style = {};
  for (const [key, value] of Object.entries(c)) {
    if (!Object.hasOwn(shares, key) || !Object.hasOwn(shares[key], value))
      throw Error("Invalid apartment choice " + key + "=" + value);
  }
  for (const [key, p] of Object.entries(shares)) {
    if (Object.hasOwn(c, key)) {
      style[key] = c[key];
      continue;
    }
    const stream = {
      frame_colour: "paint.",
      ground_frontage: "street.",
      main_entrance: "street.",
      awning: "street.",
      roofline: "cap.",
    };
    let v = rnd((stream[key] || "") + key);
    for (const [option, weight] of Object.entries(p))
      if ((v -= weight) < 0) {
        style[key] = option;
        break;
      }
  }
  return { rnd, draw, ...style };
}
function palette(o) {
  const mat = o.wall_material,
    tone = cols[mat][Object.keys(shares.wall_colour).indexOf(o.wall_colour)];
  const wall = mat + "." + tone,
    accent = o.draw("paint", [
      "painted_smooth.8",
      "painted_smooth.17",
      "painted_smooth.15",
      "painted_smooth.6",
      "painted_smooth.12",
    ]);
  const trim = o.draw("trim", [
    "stone_terracotta.0",
    "stone_terracotta.25",
    "painted_smooth.18",
    "painted_smooth.1",
  ]);
  const cornice = o.rnd("cap") < 0.32 ? accent : trim;
  const frame =
    o.frame_colour === "light"
      ? "frame.1"
      : o.frame_colour === "dark"
        ? "frame.0"
        : accent;
  return {
    wall,
    trim,
    cornice,
    frame,
    accent,
    key: o.rnd("key") < 0.34 ? accent : cornice,
    base: o.draw("base", [
      "stone_terracotta.19",
      "stone_terracotta.24",
      "stone_terracotta.18",
      "stone_terracotta.23",
      wall,
    ]),
    stone: "stone_terracotta.25",
    paving: "exposed_concrete.16",
    flash: "metal_sheet.17",
    pent: mat === "brick" ? wall : "painted_smooth.18",
    roofDoor: "metal_sheet.3",
    tank: "wood_siding.3",
    security: "metal_sheet.17",
    pipe: o.draw("pipe", ["metal_sheet.17", "metal_sheet.2", accent]),
    panel: o.draw("panel", [accent, "painted_smooth.14", wall]),
    bay: o.draw("bay", [
      "painted_smooth.14",
      "painted_smooth.2",
      "painted_smooth.18",
      "painted_smooth.24",
    ]),
    steel: o.draw("steel", [
      "metal_sheet.22",
      "painted_smooth.17",
      "metal_sheet.15",
      "painted_smooth.6",
    ]),
    canvas: accent,
    letter: "painted_smooth.1",
    stripe: "painted_smooth.18",
    bulb: "painted_smooth.1",
    shop: "metal_sheet.3",
    shopEdge: "metal_sheet.18",
    upperGlass: "glass.5",
    display: "glass.0",
    garage: "metal_sheet.15",
    glass: "glass.0",
    shade: "frame.3",
    hem: "frame.5",
    distant: o.frame_colour === "light" ? "glass.5" : "glass.0",
    courtGlass: "glass.0",
    courtFar: o.draw("far", ["painted_smooth.5", "frame.5"]),
    door: accent,
    lobbyGlass: "glass.2",
    iron: "metal_sheet.22",
    brass: "metal_sheet.18",
  };
}

export function layout(lot) {
  const o = choices(lot),
    colours = palette(o),
    parts = [],
    runs = [],
    walls = [];
  const { outline: P, front, height_m: H, storeys: N, sides } = lot,
    n = P.length;
  const side = (i) => sides[(i + n) % n],
    street = (i) => side(i).kind === "street";
  const width = (i) => Math.hypot(...P[i].map((x, j) => x - P[(i + 1) % n][j]));
  const main =
    street(front) && width(front) >= 2.32
      ? front
      : sides.reduce(
          (j, s, i) =>
            street(i) && (!street(j) || width(i) > width(j)) ? i : j,
          front,
        );
  const high = Math.max(
    ...sides.flatMap((s) => (s.kind === "street" ? s.ground : [])),
  );
  const top = 0.85,
    F = Math.min(
      H - top - 2.78 * (N - 1),
      Math.max(
        (H - top) / N + 0.51,
        3.53,
        high +
          (o.bay_windows_solid === "yes" || o.fire_escape === "yes"
            ? 2.75
            : 2.33),
      ),
    );
  const pitch = (H - top - F) / (N - 1);
  const major =
    sides.reduce((a, s, i) => a + (street(i) ? width(i) : 0), 0) * (N - 1) >
    140;
  const rich = o.ornament === "ornate";
  for (let i = 0; i < n; i++) {
    const w = width(i),
      {
        ground: [a, b],
        kind,
        free_above_m: free = 0,
      } = sides[i],
      slope = (b - a) / w;
    if (w < 0.001) continue;
    const ground = (u) => a + u * slope;
    const place = (part, u, z, scale = 1, colours = {}) =>
      parts.push({ part, side: i, u, z, scale, colours });
    function run(name, z, all = false) {
      const mitre = [i - 1, i + 1].map((j) => all || street(j));
      runs.push({
        part: name + (mitre[0] ? "L" : "") + (mitre[1] ? "R" : ""),
        side: i,
        u0: 0,
        u1: w,
        z,
        mitre,
      });
    }
    const wall = (z0, z1, swatch) =>
      walls.push({
        side: i,
        u0: 0,
        u1: w,
        z0,
        z1: z1 === H ? H + 0.242 : z1,
        swatch,
      });
    run("coping", H, true);
    if (!street(i)) {
      wall(Math.min(a, b) - 0.6, H, "wall");
      if (kind === "yard" && w > 4.38 && (!major || w > 8.25)) {
        const u = o.rnd("pipe" + i) < 0.5 ? 0.315 : w - 0.315;
        const length = H - ground(u) + 0.37;
        const h = [9, 11.8, 15.4, 20, 26, 33].find(
          (x) => length / x >= 0.85 && length / x <= 1.15,
        );
        if (h) place("pipe" + Math.round(h * 10), u, H, length / h);
      }
      const axes = Math.floor((w + 0.25) / 3.25);
      const tall = pitch > 3.62,
        scale = clamp(pitch / (tall ? 3.9 : 3.16), 0.85, 1.15);
      for (let j = 0; j < axes; j++) {
        const u = (w * (j + 0.5)) / axes;
        const min = Math.max(
          ground(u) + 0.54,
          kind === "party" ? free + 0.2 : 0,
        );
        let z = F + 0.69,
          count = N - 1;
        while (z < min && count > 0) {
          z += pitch;
          count--;
        }
        if (z - pitch >= min) {
          z -= pitch;
          count++;
        }
        if (count > 0) {
          const grouping = j === axes - 1 && axes % 2 ? "" : j % 2 ? "B" : "A";
          while (count > 0) {
            const rows = Math.min(count, 8);
            place(
              "court" + (tall ? "Tall" : "") + rows + grouping,
              u,
              z,
              scale,
            );
            z += rows * pitch;
            count -= rows;
          }
        }
      }
      continue;
    }
    wall(Math.min(a, b) - 0.64, F, "base");
    wall(F, H, "wall");
    run("belt", F);
    if (o.roofline !== "plain_parapet") {
      const shallow =
        o.ornament === "plain" ||
        (rich ? o.rnd("top") < 0.17 : o.rnd("finish") < 0.29);
      run(shallow ? "ledge" : "crown", H - (shallow ? 0.935 : 0.9));
      const gap = rich ? 0.634 : 1.19,
        count = Math.round(w / gap),
        stride = w / count;
      // Modular groups have real spacing and are never stretched like a run.
      for (let j = 0; !shallow && j < count;) {
        const m = Math.min(4, count - j);
        place(
          "bracket" + (rich ? "Close" : "Open") + m,
          (j + 0.5 * m) * stride,
          H - 0.41,
          clamp(stride / gap, 0.91, 1.08),
        );
        j += m;
      }
    }
    if (o.roofline === "shaped_parapet" && w > 5.45)
      place("crest", w / 2, H, clamp(w / 14, 0.87, 1.14));
    const wide =
      o.window_arrangement === "grid_infill" || o.window_shape === "wide";
    const shape =
      wide && o.window_panes !== "three_part"
        ? "pair"
        : {
            sash: "sash",
            few_lights: "cross",
            small_pane_grid: "grid",
            paired: "pair",
            three_part: "trio",
          }[o.window_panes];
    const widths = {
        sash: 1.18,
        cross: 1.34,
        grid: 1.26,
        pair: 1.92,
        trio: 2.39,
      },
      W = widths[shape];
    const sc = clamp(pitch / 3.14, 0.86, 1.13);
    const tall = pitch > 3.62 ? "Tall" : "",
      unit = clamp(pitch / (tall ? 3.9 : 3.16), 0.85, 1.15);
    const axes = Math.floor(
      (w + 0.12) / (W * sc + (major ? 1.037 : 0.67) + 0.39 * o.rnd("piers")),
    );
    const oriels =
      o.bay_windows_solid === "yes" &&
      w >= 9.83 * unit &&
      F > 3.04 &&
      Math.abs(unit * (tall ? 3.9 : 3.16) - pitch) < 0.001;
    const columns = [];
    if (oriels) {
      const x = 2.056 * unit,
        clear = w - 2 * x - 3.36 * unit;
      const n = Math.max(1, Math.floor(clear / (2.48 * sc)));
      columns.push({ x, bay: true }, { x: w - x, bay: true });
      for (let j = 0; j < n; j++)
        columns.push({
          x: (w - clear) / 2 + (clear * (j + 0.5)) / n,
          type: clear / n >= 3.05 * sc ? "pair" : "sash",
        });
    } else {
      // A picture window or a pair at either end frames a field of singles.
      const ends = W < 1.5 && axes >= 6 && o.rnd("endPair") < 0.45;
      const count = axes - (ends ? 1 : 0),
        dx = (w - (ends ? 1.62 * sc : 0)) / count;
      for (let j = 0; j < count; j++) {
        let x = dx * (j + 0.5),
          type = shape;
        if (ends) {
          x += 0.81 * sc;
          if (j === 0 || j === count - 1) {
            x += (j === 0 ? -1 : 1) * 0.405 * sc;
            type = "pair";
          }
        }
        columns.push({ x, type });
      }
    }
    const attic = rich && N > 3 && !oriels;
    if (attic) run("fillet", H - top - pitch + 0.35);
    const striped = o.window_arrangement === "vertical_strips",
      dress = rich && o.rnd("dress") < 0.62;
    if (attic && dress && !major) {
      for (let j = 1; j < columns.length; j++) {
        const a = columns[j - 1],
          b = columns[j];
        if (b.x - a.x - ((widths[a.type] + widths[b.type]) * sc) / 2 > 0.694)
          place(
            "pilaster",
            (a.x + b.x) / 2,
            H - top - pitch + 0.455,
            clamp((pitch - 0.52) / 2.686, 0.85, 1.15),
          );
      }
    }
    for (const { x, type, bay } of columns) {
      for (let k = 1; k < N; k++) {
        const z = F + (k - 1) * pitch;
        if (bay) {
          place(
            "bay" +
              tall +
              (N === 2
                ? "Solo"
                : k === 1
                  ? "Base" + Math.min(N - 1, 8)
                  : k === N - 1
                    ? "Cap"
                    : "Mid"),
            x,
            z,
            unit,
          );
          continue;
        }
        if (
          !major &&
          ((striped && k > 1) || (dress && k === N - 2 && N > 3 && !oriels))
        )
          place("panel", x, z - 0.137 * sc, sc);
        if (
          o.balconies_projecting === "yes" &&
          i === main &&
          k === 1 &&
          !oriels &&
          type !== "trio" &&
          (x === columns[0].x || x === columns.at(-1).x) &&
          x > sc &&
          w - x > sc &&
          (o.fire_escape !== "yes" || Math.abs(x - w / 2) > 3.4 * unit)
        )
          place(
            type === "pair" ? "balconyLong" : "balcony",
            x,
            z + 0.238 * sc,
            Math.min(sc, 1.022),
          );
        const key = i + "-" + x + "-" + k,
          blind = o.rnd("blind" + key);
        const arch = k === N - 1 && o.window_shape === "arched";
        const head = k === N - 1 && rich && !arch;
        const shade = blind < 0.15 ? "Low" : blind < 0.4 ? "High" : "";
        place(
          type + (arch ? "Arch" : (head ? "Key" : "") + shade),
          x,
          z + 0.216 * pitch,
          sc,
          {
            distant:
              blind < 0.15
                ? "frame.5"
                : blind < 0.4
                  ? "glass.5"
                  : colours.distant,
            glass: o.draw("pane" + key, [
              "glass.0",
              "glass.0",
              "glass.0",
              "glass.2",
              "glass.5",
              "glass.9",
            ]),
          },
        );
      }
    }
    if (i === main && o.fire_escape === "yes" && F >= 3.15) {
      const candidate = columns.filter((c) => !c.bay).sort((a, b) => a.x - b.x);
      const paired =
        w > 20.5 &&
        candidate.length >= 6 &&
        !oriels &&
        o.rnd("arms") > 0.6 &&
        o.balconies_projecting !== "yes";
      const middle =
        !paired && candidate.length % 2 === 0 && candidate.length >= 2;
      const mid = Math.floor(candidate.length / 2);
      const centre = middle ? w / 2 : candidate[mid]?.x;
      const landings = paired ? [candidate[1].x, candidate.at(-2).x] : [centre];
      const gap = middle ? candidate[candidate.length / 2].x * 2 - w : 0;
      const wide = middle && gap > 1.81;
      const reach = (wide ? 1.825 : 1.38) * unit + 0.05;
      for (const x of landings)
        if (
          x >= reach &&
          w - x >= reach &&
          columns.every(
            (p) => !p.bay || Math.abs(p.x - x) > 1.69 * unit + reach,
          )
        ) {
          for (let k = 1; k < N; k++) {
            const z = F + 0.26 + (k - 1) * pitch;
            place(
              "iron" + (wide ? "Wide" : "") + (k === 1 ? "Base" : ""),
              x,
              z,
              unit,
            );
            if (k < N - 1)
              place("stair" + tall + (k % 2 === 1 ? "R" : "L"), x, z, unit);
            else place("ladder" + tall, x, z, unit);
          }
        }
    }
    // A local plinth at the high jamb closes the wedge under each level threshold.
    const threshold = (x, W) => ground(x) + (Math.abs(slope) * W) / 2 + 0.013;
    function stoop(x, z) {
      const rise = z - ground(x);
      if (rise > 0.183) {
        place("landing", x, z - (rise * 2) / 3);
        place("step", x, z - rise / 3);
      } else if (rise > 0.055) place("step", x, z - rise / 2);
    }
    const retail =
      /restaurant|cafe|bar|shop|retail|bank|store|pharmacy|laundry|commercial|market|salon/i.test(
        lot.use,
      );
    const shops =
      o.ground_frontage === "large_glazing" ||
      (!lot.choices?.ground_frontage && retail);
    const door = i === main && w >= 2.32;
    const bay = door ? Math.min(3.31, w) : 0;
    const preferEnd = shops && (w < 10.3 || o.rnd("end") < 0.4);
    const left = preferEnd
      ? slope > 0.012 || (slope >= -0.012 && o.rnd("flip") < 0.5)
        ? bay / 2
        : w - bay / 2
      : w / 2;
    let u = left;
    if (door) {
      if (F - threshold(u, 1.77) < 2.98) u = slope > 0 ? bay / 2 : w - bay / 2;
      const portal =
        o.main_entrance === "portal" && F - threshold(u, 1.77) > 3.35;
      const arched =
        (portal || o.main_entrance === "recessed") &&
        F - threshold(u, 1.77) > 3.31 &&
        ((o.window_shape === "arched" && o.rnd("rail") < 0.75) ||
          o.rnd("gate") < 0.26);
      const lintel = arched ? 3.211 : portal ? 3.11 : 2.74;
      const k = clamp((F - threshold(u, 1.77) - 0.194) / lintel, 0.85, 1.016);
      const z = threshold(u, 1.77 * k);
      const hood = o.main_entrance === "canopy" && F - z > 3.34 && w > 2.65;
      place(
        arched
          ? "gatehouse"
          : portal
            ? "portal"
            : hood
              ? "canopyDoor"
              : o.main_entrance === "flush"
                ? "flush"
                : "recessed",
        u,
        z,
        k,
        arched
          ? {
              wall: colours.base,
              frame: colours.iron,
              glass: colours.lobbyGlass,
            }
          : {},
      );
      stoop(u, z);
      if (hood) place("hood", u, z + 2.637);
      if (bay > 2.96) {
        for (const s of [-1, 1]) place("lantern", u + s * 1.339, z + 1.846);
      }
    }
    const fields = door
      ? [
          [0, u - bay / 2],
          [u + bay / 2, w],
        ]
      : [[0, w]];
    let service = o.ground_frontage === "service_doors",
      screened = o.shop_grille === "yes";
    let garage =
      o.ground_frontage === "vehicle_entry" && Math.abs(slope) < 0.068;
    for (let [start, end] of fields) {
      if (service && end - start > 1.86) {
        const x = start + 0.921,
          z = threshold(x, 1.182);
        if (z + 2.71 < F) {
          place("service", x, z);
          stoop(x, z);
          start += 1.85;
          service = false;
        }
      }
      if (garage && end - start > 3.63) {
        const x = start + 1.811,
          z = threshold(x, 3.19);
        if (z + 2.81 < F) {
          place("garage", x, z);
          if (Math.abs(slope) > 0.004) place("apron", x, z);
          start += 3.634;
          garage = false;
        }
      }
      const L = end - start;
      if (L < 1.63) continue;
      const store = shops && L > 2.91,
        count = store
          ? Math.max(1, Math.round(L / 4.36))
          : Math.max(1, Math.floor(L / 2.24));
      const span = L / count;
      for (let j = 0; j < count; j++) {
        const x = start + (j + 0.5) * span,
          id = i + "-" + x;
        if (store && span > 2.85) {
          const [part, nom] =
            span > 4.61
              ? ["wide", 4.5]
              : span > 3.93
                ? ["broad", 3.74]
                : span > 3.44
                  ? ["medium", 3.13]
                  : ["small", 2.59];
          const avail = F - threshold(x, Math.min(span - 0.36, nom * 1.13));
          const scale = Math.min(
            1.13,
            (span - 0.36) / nom,
            (avail - 0.23) / 2.72,
            avail > 3.09 ? (avail - 0.75) / 2.72 : 1.13,
          );
          if (scale >= 0.85) {
            const z = threshold(x, nom * scale);
            const canvas = o.draw("canvas" + id, [
              "painted_smooth.17",
              "painted_smooth.15",
              "painted_smooth.8",
              "painted_smooth.20",
              "painted_smooth.6",
            ]);
            const paint = {
              canvas,
              shop: o.draw("shop" + id, [
                canvas,
                "metal_sheet.22",
                "metal_sheet.3",
                "painted_smooth.18",
              ]),
              shopEdge: o.draw("edge" + id, [
                "metal_sheet.18",
                "metal_sheet.17",
                canvas,
              ]),
              display: o.draw("display" + id, [
                "glass.0",
                "glass.9",
                "glass.2",
              ]),
            };
            const closed =
              screened &&
              (j === 0 || o.rnd("closed" + id) < 0.4) &&
              (i === main || o.rnd("shopGate" + i) < 0.4);
            place(part + (closed ? "Screen" : ""), x, z, scale, paint);
            const offset = {
              small: 0,
              medium: 0.08,
              broad: -0.114,
              wide: 0.13,
            }[part];
            stoop(x + nom * scale * offset, z);
            if (closed) screened = false;
            const top = z + 2.72 * scale;
            if (
              o.awning === "yes" &&
              top - z >= 2.52 &&
              F - top > 0.765 &&
              span > 2.94 &&
              (!oriels || F - top > 1.17) &&
              o.rnd("cover" + id) < 0.743
            ) {
              place(
                "shade" + (o.rnd("stripes" + id) < 0.58 ? 1 : 0),
                x,
                top,
                Math.min((span - 0.14) / 3.25, 1.14, (F - top - 0.16) / 0.68),
                paint,
              );
            }
            continue;
          }
        }
        const type = span > 2.78 && W >= 1.92 ? "pair" : "sash";
        const k = clamp((F - ground(x) - 1.16) / 1.87, 0.85, 1.045);
        const z = Math.max(
          threshold(x, 2.14) + 0.51,
          Math.min(F - 0.46 - 1.87 * k, ground(x) + 1.38),
        );
        if (z + 1.87 * k < F - 0.208) {
          if (z - ground(x) > 0.946 && !major)
            place("vent", x, ground(x) + 0.251);
          const barred =
            o.rnd("guards") < 0.73 || o.ground_frontage === "service_doors";
          place(type + (barred ? "Bars" : "High"), x, z, k, {
            wall: colours.base,
          });
        }
      }
    }
  }
  // Find an inward facing rectangle wholly on the roof. A centre test alone
  // misses light wells, so reject a rectangle touched by any outline segment.
  const reserved = [];
  function roofPart(part, r, y0, y1, scale = 1) {
    const rank = (i) => o.rnd(part + "face" + i) * Math.min(width(i), 14);
    const candidates = Array.from({ length: n }, (_, i) => i).sort(
      (a, b) => rank(b) - rank(a),
    );
    for (const side of candidates) {
      const [a, b] = P[side],
        end = P[(side + 1) % n],
        W = width(side);
      const C = (end[0] - a) / W,
        S = (end[1] - b) / W;
      const pts = P.map(([x, y]) => [
        (x - a) * C + (y - b) * S,
        (y - b) * C - (x - a) * S,
      ]);
      for (const f of [
        o.rnd(part + "location") * 0.54 + 0.23,
        0.5,
        0.25,
        0.75,
        0.16,
        0.84,
      ]) {
        const u = W * f,
          x0 = u - r * scale,
          x1 = u + r * scale,
          lo = y0 * scale,
          hi = y1 * scale;
        if (x0 < 0 || x1 > W) continue;
        let inside = false,
          touch = false;
        for (let j = 0; j < n; j++) {
          const [x, y] = pts[j],
            [X, Y] = pts[(j + 1) % n],
            dx = X - x,
            dy = Y - y;
          if (y > lo !== Y > lo && x + ((lo - y) * dx) / dy > u)
            inside = !inside;
          let l = 0,
            h = 1;
          for (const [v, d, i, k] of [
            [x, dx, x0, x1],
            [y, dy, lo, hi],
          ]) {
            if (!d) {
              if (v < i || v > k) l = 2;
            } else {
              l = Math.max(l, ((d > 0 ? i : k) - v) / d);
              h = Math.min(h, ((d > 0 ? k : i) - v) / d);
            }
          }
          if (h >= l) {
            touch = true;
            break;
          }
        }
        if (!inside || touch) continue;
        const v = (hi + lo) / 2,
          X = a + u * C - v * S,
          Y = b + u * S + v * C,
          R = Math.hypot(r * scale, (hi - lo) / 2);
        if (reserved.some(([x, y, d]) => Math.hypot(X - x, Y - y) < R + d))
          continue;
        reserved.push([X, Y, R]);
        parts.push({ part, side, u, z: H, scale });
        return true;
      }
    }
    return false;
  }
  if (o.rooftop_features === "tank") roofPart("tank", 1.99, 2.45, 6.5);
  if (["stair", "tank"].includes(o.rooftop_features))
    roofPart("stairHead", 1.82, 1.83, 7.05, 0.926 + 0.147 * o.rnd("bulkhead"));
  if (o.rooftop_features !== "bare") {
    roofPart("stacks", 1.08, 0.96, 3.14);
    if (o.rnd("flues") < 0.55) roofPart("stacks", 1.08, 0.96, 3.14, 0.876);
  }
  const swatch = o.draw("membrane", [
    "roof_membrane.1",
    "roof_membrane.2",
    "roof.0",
    "roof_gravel_or_pavers.1",
  ]);
  return { colours, parts, runs, walls, roofs: [{ z: H, swatch }] };
}
