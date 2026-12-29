"""Loose furniture, place settings and planting for the shared Blender library.

Metres, Z up, front at -Y. The origin is the contact surface, so a chair
can move without moving a table and the same dish can sit on either top.
Each named model is exported once. No scene-specific combined sets.
"""

from math import cos, sin, pi, hypot
import parts

TAU = 2 * pi


def loft(m, material, rings, caps=True):
    """Closed profiles along a common axis, with one seam per segment."""
    n = len(rings[0])
    faces = []
    for k in range(len(rings) - 1):
        for j in range(n):
            a = k * n + j
            b = k * n + (j + 1) % n
            faces.append((a, b, b + n, a + n))
    if caps:
        end = n * (len(rings) - 1)
        faces.extend((tuple(reversed(range(n))), tuple(range(end, end + n))))
    m.add(material, [p for row in rings for p in row], faces)


def spun(m, material, profile, n=16, x=0, y=0, caps=True):
    """Turn the profile of a ceramic, glass or metal part on the lathe."""
    n = max(5, n // 3) if m.L else (n * 3 // 4)
    rings = [[(x + r * cos(i * TAU / n), y + r * sin(i * TAU / n), z) for i in range(n)] for z, r in profile]
    loft(m, material, rings, caps)


def edge(m, material, x, y, w, d, corners, layers):
    """Rounded rectangles with a succession of bevels or upholstery rolls."""
    steps = 1 if m.L else 2
    rings = []
    for z, inset in layers:
        row = []
        for i, (a, b) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            for j in range(steps + 1):
                angle = (i + j / steps) * pi / 2
                r = corners - inset
                row.append(
                    (
                        x + a * (w / 2 - corners) + r * cos(angle),
                        y + b * (d / 2 - corners) + r * sin(angle),
                        z,
                    )
                )
        rings.append(row)
    loft(m, material, rings)


def bend(m, material, points, r, axis=(0, 1, 0), n=7):
    """Sweep bent timber or steel tube. Axis is transverse to the bend."""
    rings = []
    n = 4 if m.L else min(n, 6)
    for i, p in enumerate(points):
        a, b = points[max(0, i - 1)], points[min(len(points) - 1, i + 1)]
        dx, dy, dz = [v - u for u, v in zip(a, b)]
        x, y, z = axis
        v = (dy * z - dz * y, dz * x - dx * z, dx * y - dy * x)
        l = hypot(*v)
        rings.append(
            [
                tuple(p[k] + r * (axis[k] * cos(j * TAU / n) + v[k] * sin(j * TAU / n) / l) for k in range(3))
                for j in range(n)
            ]
        )
    loft(m, material, rings)


def table(m, circular):
    if m.L:
        spun(m, "slate", [(0, 0.254), (0.052, 0.235), (0.092, 0.052), (0.693, 0.055)], 12)
    else:
        spun(
            m,
            "slate",
            [
                (0, 0.247),
                (0.012, 0.254),
                (0.028, 0.249),
                (0.05, 0.197),
                (0.068, 0.122),
                (0.103, 0.081),
                (0.137, 0.052),
                (0.612, 0.05),
                (0.658, 0.092),
                (0.674, 0.202),
            ],
            18,
        )
        for base in (0.119, 0.588):
            spun(
                m,
                "brass",
                [(base, 0.052), (base + 0.007, 0.061), (base + 0.018, 0.058), (base + 0.022, 0.05)],
                12,
            )
    if circular:
        spun(m, "walnut", [(0.667, 0.28), (0.69, 0.342), (0.711, 0.37), (0.749, 0.37), (0.758, 0.36)], 24)
        if not m.L:
            spun(m, "brass", [(0.709, 0.371), (0.72, 0.371)], 24, caps=False)
    else:
        edge(m, "walnut", 0, 0, 0.79, 0.732, 0.055, [(0.662, 0.044), (0.703, 0), (0.72, 0)])
        if not m.L:
            edge(m, "brass", 0, 0, 0.795, 0.736, 0.05, [(0.702, 0), (0.714, 0)])
        edge(m, "chalk", 0, 0, 0.808, 0.748, 0.046, [(0.718, 0.008), (0.731, 0), (0.752, 0), (0.758, 0.006)])


def chair(m, bent):
    wood = "umber" if bent else "walnut"
    for i in (-1, 1):
        for j in (-1, 1):
            foot = (0.187 * i, 0.19 * j, 0)
            top = (0.145 * i, 0.147 * j, 0.401)
            # Saw both ends parallel to the floor, including the ferrule.
            n = 4 if m.L else 6

            def ring(point, radius):
                return [
                    (point[0] + radius * cos(a * TAU / n), point[1] + radius * sin(a * TAU / n), point[2])
                    for a in range(n)
                ]

            r = 0.015 if bent else 0.018
            m.sweep(wood, ring(foot, r), ring(top, 0.023))
            if not m.L:
                m.sweep(
                    "brass",
                    ring(foot, r + 0.001),
                    ring((foot[0] - 0.002 * i, foot[1] - 0.002 * j, 0.027), r + 0.001),
                )
        if not m.L and not bent:
            m.rail(wood, (i * 0.162, -0.154, 0.198), (i * 0.162, 0.162, 0.198), 0.011, 6)
    if bent:
        spun(m, wood, [(0.362, 0.192), (0.374, 0.214), (0.413, 0.214), (0.43, 0.206)], 20)
        spun(m, "ochre", [(0.427, 0.193), (0.445, 0.191), (0.457, 0.168)], 20)
        # Steam-bent beech loop with a second, inverted hairpin inside.
        for radius, base, rise, thick in [(0.196, 0.674, 0.24, 0.019), (0.122, 0.631, 0.173, 0.012)]:
            if m.L and radius < 0.15:
                continue
            count = 4 if m.L else 10
            path = (
                [(radius * 0.83, 0.146, 0.39)]
                + [
                    (
                        radius * cos(pi * i / count),
                        0.175 + 0.061 * sin(pi * i / count),
                        base + rise * sin(pi * i / count),
                    )
                    for i in range(count + 1)
                ]
                + [(-radius * 0.83, 0.146, 0.39)]
            )
            bend(m, wood, path, thick)
        if not m.L:
            spun(
                m,
                wood,
                [(0.182, 0.198), (0.199, 0.198), (0.199, 0.184), (0.182, 0.184), (0.182, 0.198)],
                16,
                caps=False,
            )
        return
    edge(m, wood, 0, 0, 0.418, 0.422, 0.047, [(0.353, 0.014), (0.414, 0)])
    edge(
        m, "moss", 0, -0.009, 0.432, 0.416, 0.061, [(0.404, 0.018), (0.424, 0), (0.457, 0.004), (0.474, 0.03)]
    )
    # Splayed stiles, two crossing stays and a curved crest rail.
    for s in (-1, 1):
        m.rail(wood, (0.171 * s, 0.169, 0.371), (0.195 * s, 0.214, 0.884), 0.024, 5 if m.L else 8, 0.021)
        m.rail(
            wood,
            (0.161 * s, 0.174 + s * 0.012, 0.467),
            (-0.165 * s, 0.207 + s * 0.012, 0.806),
            0.014,
            4 if m.L else 7,
        )
    n = 3 if m.L else 7
    rings = []
    for i in range(n + 1):
        a = 2 * i / n - 1
        y = 0.237 - 0.035 * a * a
        z = 0.825 - 0.022 * a * a
        rings.append(
            [(0.216 * a, y + v, z + h) for v, h in [(-0.018, 0), (0.018, 0), (0.018, 0.079), (-0.018, 0.079)]]
        )
    loft(m, wood, rings)


def bench(m):
    # Freestanding, channel-backed banquette. A short plinth leaves toe room.
    edge(m, "umber", 0, 0.025, 1.408, 0.443, 0.067, [(0, 0), (0.315, 0)])
    edge(m, "walnut", 0, 0, 1.513, 0.516, 0.074, [(0.208, 0.022), (0.243, 0), (0.34, 0)])
    edge(
        m,
        "oxhide",
        0,
        -0.047,
        1.53,
        0.454,
        0.086,
        [(0.326, 0.033), (0.356, 0.003), (0.411, 0), (0.449, 0.026), (0.457, 0.057)],
    )
    edge(m, "walnut", 0, 0.232, 1.542, 0.113, 0.046, [(0.286, 0), (0.965, 0)])
    count = 3 if m.L else 8
    for i in range(count):
        x = ((i + 0.5) / count - 0.5) * 1.502
        w = 1.49 / count
        rows = (
            [(0.428, 0.0), (0.87, 0.0), (0.948, 0.02)]
            if m.L
            else [(0.419, 0.017), (0.465, 0), (0.857, 0.002), (0.919, 0.008), (0.955, 0.029)]
        )
        edge(m, "oxhide", x, 0.147, w, 0.16, 0.052, rows)
    edge(m, "walnut", 0, 0.188, 1.57, 0.24, 0.058, [(0.956, 0), (0.984, 0), (0.996, 0.018)])
    if not m.L:
        for z, y in ((0.393, -0.272), (0.966, 0.067)):
            m.rail("ochre", (-0.706, y, z), (0.706, y, z), 0.0045, 6)


def bottle(m):
    # Shouldered claret bottle, punt foot, capsule, paper label and neck ring.
    spun(
        m,
        "bottle",
        [
            (0, 0.033),
            (0.009, 0.038),
            (0.184, 0.038),
            (0.201, 0.034),
            (0.22, 0.019),
            (0.235, 0.014),
            (0.289, 0.014),
        ],
        14,
    )
    spun(m, "wine", [(0.263, 0.0145), (0.302, 0.0145), (0.304, 0.016), (0.313, 0.016), (0.315, 0.014)], 14)
    spun(m, "parchment", [(0.042, 0.039), (0.146, 0.039)], 14, caps=False)
    for z, w, r in ((0.053, 0.002, 0.0396), (0.132, 0.003, 0.0396), (0.274, 0.004, 0.0153)):
        spun(m, "ochre", [(z, r), (z + w, r)], 14, caps=False)
    for z, w in ((0.081, 0.031), (0.089, 0.026), (0.11, 0.022)):
        m.pane("umber", -w / 2, w / 2, -0.0392, z, z + 0.003)


def service(m):
    # Nested ceramic profile including the well, rolled lip and foot ring.
    spun(
        m,
        "chalk",
        [(0, 0.073), (0.009, 0.076), (0.022, 0.118), (0.026, 0.119), (0.027, 0.112), (0.013, 0.079)],
        20,
    )
    spun(m, "jade", [(0.026, 0.118), (0.0275, 0.113)], 20, caps=False)
    # Folded napkin, pressed seam, a fork and a knife.
    edge(m, "parchment", 0, -0.006, 0.074, 0.138, 0.011, [(0.016, 0), (0.026, 0), (0.029, 0.002)])
    m.slab("wine", -0.023, -0.007, 0.029, 0.003, 0.126, 0.001)
    for side in (-1, 1):
        x = 0.145 * side
        m.rail("silver", (x, -0.106, 0.006), (x, 0.067, 0.009), 0.006, 6, 0.003)
        if side < 0:
            for i in range(-1, 2):
                m.rail("silver", (x, 0.054, 0.008), (x + 0.007 * i, 0.103, 0.014), 0.002, 4)
        else:
            m.slab("silver", x - 0.005, 0.055, 0.006, 0.013, 0.109, 0.004)
    # A footed water glass. Leave the mouth open.
    x, y = 0.115, 0.128
    spun(
        m,
        "frost",
        [
            (0, 0.031),
            (0.006, 0.029),
            (0.011, 0.005),
            (0.074, 0.004),
            (0.086, 0.027),
            (0.106, 0.039),
            (0.132, 0.04),
            (0.178, 0.032),
            (0.18, 0.03),
            (0.13, 0.037),
            (0.102, 0.033),
        ],
        12,
        x,
        y,
    )
    spun(m, "silver", [(0.176, 0.0325), (0.18, 0.0315)], 12, x, y, caps=False)


def cup(m):
    spun(m, "chalk", [(0, 0.038), (0.011, 0.078), (0.015, 0.078), (0.009, 0.043)], 16)
    spun(
        m,
        "chalk",
        [(0.009, 0.029), (0.017, 0.03), (0.035, 0.042), (0.081, 0.047), (0.083, 0.042), (0.057, 0.04)],
        16,
    )
    spun(m, "umber", [(0.059, 0.04), (0.073, 0.041)], 16)
    spun(m, "ochre", [(0.074, 0.041), (0.075, 0.033)], 16, caps=False)
    bend(
        m,
        "chalk",
        [(0.04, 0.0, 0.031), (0.061, 0.0, 0.035), (0.073, 0, 0.054), (0.066, 0, 0.069), (0.042, 0, 0.07)],
        0.006,
    )


def posy(m):
    spun(m, "jade", [(0, 0.032), (0.014, 0.041), (0.091, 0.048), (0.146, 0.024), (0.161, 0.027)], 12)
    for j in range(5):
        angle = j * 2.4
        x, y = 0.076 * sin(angle), 0.068 * cos(angle)
        z = 0.212 + 0.036 * (j % 3)
        m.rail("moss", (0, 0, 0.146), (x, y, z), 0.003, 4)
        color = ("ochre", "coral", "wine")[j % 3]
        for i in range(4):
            a = i * 1.571
            m.rail(
                color, (x, y, z - 0.011), (x + 0.017 * cos(a), y + 0.017 * sin(a), z + 0.018), 0.007, 5, 0.013
            )
        m.rail("honey", (x, y, z), (x, y, z + 0.019), 0.008, 5)


def pendant(m):
    # Schoolhouse opaline shade, rolled rim and aged brass gallery.
    body = (
        [(0, 0.074), (0.033, 0.17), (0.09, 0.188), (0.172, 0.084)]
        if m.L
        else [
            (0, 0.066),
            (0.01, 0.122),
            (0.039, 0.169),
            (0.067, 0.184),
            (0.09, 0.184),
            (0.114, 0.163),
            (0.146, 0.101),
            (0.171, 0.08),
        ]
    )
    spun(m, "glow", body, 20)
    spun(m, "brass", [(0.166, 0.085), (0.187, 0.087), (0.204, 0.049), (0.228, 0.026), (0.256, 0.021)], 16)
    if not m.L:
        spun(m, "brass", [(0.06, 0.184), (0.069, 0.188), (0.076, 0.186)], 20, caps=False)


def cord(m):
    # Independently scaled to the ceiling, never stretch the shade.
    m.rail("slate", (0, 0, 0), (0, 0, 1), 0.006, 4 if m.L else 8)


def plant_pot(m, finish):
    spun(
        m,
        finish,
        [
            (0, 0.145),
            (0.023, 0.151),
            (0.344, 0.196),
            (0.398, 0.196),
            (0.419, 0.211),
            (0.442, 0.21),
            (0.442, 0.183),
            (0.393, 0.177),
        ],
        20,
    )
    spun(m, "soil", [(0.389, 0.178), (0.404, 0.18)], 16)
    if not m.L:
        spun(m, "umber", [(0.026, 0.15), (0.046, 0.159), (0.068, 0.157)], 20, caps=False)
        spun(m, "lichen", [(0.32, 0.195), (0.325, 0.198), (0.34, 0.197)], 20, caps=False)


def blade(m, base, angle, reach, rise, dip, width, index, stripe=False):
    # Curved, folded laminae. A ridge catches light down the midrib.
    dx, dy = cos(angle), sin(angle)
    x, y, z = base
    last = None
    steps = 2 if m.L else (5 if stripe else 3)
    for j in range(steps + 1):
        t = j / steps
        w = width * (0.035 + 0.965 * (sin(pi * t) ** (0.52 if stripe else 0.83)))
        r = reach * t * (0.33 + 0.67 * t) if stripe else reach * t
        h = rise * t - dip * t * t
        lift = w * 0.29

        def point(u, e):
            f = r + (e * lift if stripe else 0)
            return (x + dx * f - dy * u * w, y + dy * f + dx * u * w, z + h + (0 if stripe else e * lift))

        outer = stripe and not m.L
        row = (
            [point(-1, 0), point(-0.8, 0.22), point(0, 1), point(0.8, 0.22), point(1, 0)]
            if outer
            else [point(-1, 0), point(0, 1), point(1, 0)]
        )
        if last:
            for i in range(len(row) - 1):
                color = ("laurel", "leafShadow", "leafTip")[(index + (i >= len(row) // 2)) % 3]
                if outer and i in (0, 3):
                    color = "lichen"
                face = [last[i], row[i], row[i + 1], last[i + 1]]
                m.quad(color, *face)
                m.quad(color, *reversed(face))
        last = row


def snake(m):
    plant_pot(m, "terracotta")
    for i in range(6 if m.L else 11):
        a = i * 2.4
        k = (i * 5) % 13 / 13
        blade(
            m,
            (0.083 * cos(a), 0.083 * sin(a), 0.398),
            a,
            0.059 + 0.18 * k,
            0.957 - 0.53 * k,
            0.008,
            0.049,
            i,
            True,
        )


def palm(m):
    plant_pot(m, "stoneware")
    for j in range(4 if m.L else 7):
        a = j * 2.4
        reach = 0.28 + 0.2 * (j % 3) / 2
        rise = 1.95 - (j % 3) * 0.28
        drop = 0.74

        def at(t):
            r = 0.054 + t * reach
            return (r * cos(a), r * sin(a), 0.395 + rise * t - drop * t * t)

        for i in range(3):
            m.rail("laurel", at(i / 3), at((i + 1) / 3), 0.009 - 0.002 * i, 4)
        # Pairs of tapering pinnate leaflets droop off the arching rachis.
        count = 3 if m.L else 5
        for k in range(count):
            t = 0.33 + 0.63 * k / count
            for side in (-1, 1):
                blade(
                    m,
                    at(t),
                    a + side * (1.66 - 0.94 * t),
                    0.2 - 0.124 * t,
                    0.24 * (1 - t),
                    0.18,
                    0.036 if m.L else 0.026,
                    j + k,
                )


def fig(m):
    plant_pot(m, "terracotta")
    for j in range(3):
        x, y = 0.177 * cos(2.4 * j), 0.18 * sin(2.4 * j)
        top = 1.67 - 0.252 * j
        m.rail("walnut", (x * 0.18, y * 0.18, 0.38), (x * 0.4, y * 0.4, 0.85), 0.027, 6, 0.018)
        m.rail("walnut", (x * 0.4, y * 0.4, 0.85), (x, y, top), 0.018, 6, 0.008)
        count = 4 if m.L else 7
        for i in range(count):
            a = i * 2.4 + j
            t = (i + 1) / count
            start = (x * (0.4 + 0.6 * t), y * (0.4 + 0.6 * t), 0.85 + (top - 0.85) * t)
            branch = (start[0] + 0.096 * cos(a), start[1] + 0.096 * sin(a), start[2] + 0.071)
            m.rail("moss", start, branch, 0.006, 4)
            blade(m, branch, a, 0.266 - 0.059 * t, 0.229 + 0.103 * t, 0.289, 0.102, i + j)


def host(m):
    # A compact host station with menu folios on the street side.
    edge(m, "umber", 0, 0, 0.56, 0.377, 0.049, [(0, 0), (0.072, 0)])
    edge(m, "walnut", 0, 0, 0.536, 0.341, 0.036, [(0.068, 0), (1.023, 0)])
    edge(m, "umber", 0, 0, 0.608, 0.409, 0.043, [(1.016, 0), (1.059, 0.007)])
    if m.L:
        return
    for k in range(9):
        m.slab("oak", 0.05 * (k - 4), -0.177, 0.151, 0.024, 0.023, 0.764)
    for z in (0.141, 0.934):
        m.slab("brass", 0, -0.186, z, 0.494, 0.016, 0.012)
    for i in range(3):
        m.slab("oxhide", -0.142, 0.017, 1.06 + 0.017 * i, 0.204, 0.281, 0.013)
        m.slab("parchment", -0.142, 0.017, 1.073 + 0.017 * i, 0.199, 0.278, 0.004)
    m.slab("slate", 0.112, 0.089, 1.06, 0.196, 0.117, 0.012)
    m.rail("slate", (0.112, 0.075, 1.067), (0.112, 0.057, 1.17), 0.019)
    m.slab("iron", 0.112, 0.057, 1.16, 0.262, 0.023, 0.169)


def cafe_curtain(m):
    # Low half-curtain, pulled away from both jambs. Keep the centre clear.
    m.rail("brass", (-1.255, 0.143, 0.618), (1.255, 0.143, 0.618), 0.012, 5 if m.L else 9)
    n = 9 if m.L else 27
    for side in (-1, 1):
        for i in range(n):
            x = -1.16 if side < 0 else 0.14
            x += i * 1.02 / n
            a, b = 0.122 + 0.024 * (i % 2), 0.146 - 0.024 * (i % 2)
            h = 0.088 + 0.011 * (i % 3)
            m.quad("linen", (x, a, h), (x + 1.02 / n, b, h), (x + 1.02 / n, b, 0.614), (x, a, 0.614))
        if not m.L:
            for i in range(7):
                m.slab("linen", side * (0.19 + 0.154 * i), 0.145, 0.582, 0.032, 0.022, 0.055)


def models(level):
    objects = {
        "roomHost": host,
        "roomCurtain": cafe_curtain,
        "roomChair": lambda m: chair(m, False),
        "roomBentwood": lambda m: chair(m, True),
        "roomBooth": bench,
        "roomRound": lambda m: table(m, True),
        "roomTable": lambda m: table(m, False),
        "roomPendant": pendant,
        "roomCable": cord,
        "pottedPalm": palm,
        "pottedFig": fig,
        "pottedSnake": snake,
    }
    if level == 0:
        objects.update(roomBottle=bottle, roomService=service, roomPosy=posy, roomCup=cup)
    for name, draw in objects.items():
        m = parts.Mesh(level)
        draw(m)
        yield name, m.finish()
