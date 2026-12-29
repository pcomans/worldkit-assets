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


def pedestal(m, x):
    if m.L:
        spun(m, "slate", [(0, 0.254), (0.052, 0.235), (0.092, 0.052), (0.693, 0.055)], 12, x)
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
            x,
        )
        for base in (0.119, 0.588):
            spun(
                m,
                "brass",
                [(base, 0.052), (base + 0.007, 0.061), (base + 0.018, 0.058), (base + 0.022, 0.05)],
                12,
                x,
            )


def table(m, circular=False, width=0.808):
    for x in (-0.347, 0.347) if width > 1 else (0,):
        pedestal(m, x)
    if circular:
        spun(m, "walnut", [(0.667, 0.28), (0.69, 0.342), (0.711, 0.37), (0.749, 0.37), (0.758, 0.36)], 24)
        if not m.L:
            spun(m, "brass", [(0.709, 0.371), (0.72, 0.371)], 24, caps=False)
    else:
        edge(m, "walnut", 0, 0, width - 0.018, 0.732, 0.055, [(0.662, 0.044), (0.703, 0), (0.72, 0)])
        if not m.L:
            edge(m, "brass", 0, 0, width - 0.013, 0.736, 0.05, [(0.702, 0), (0.714, 0)])
        edge(m, "chalk", 0, 0, width, 0.748, 0.046, [(0.718, 0.008), (0.731, 0), (0.752, 0), (0.758, 0.006)])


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


def caddy(m):
    """Chrome diner napkin holder and a removable pair of squeeze bottles."""
    edge(m, "iron", 0, 0, 0.336, 0.149, 0.023, [(0, 0.01), (0.008, 0), (0.018, 0.002)])
    edge(m, "silver", -0.091, 0, 0.125, 0.126, 0.022, [(0.017, 0), (0.156, 0), (0.165, 0.008)])
    for sign in (-1, 1):
        m.slab("slate", -0.091, sign * 0.064, 0.053, 0.089, 0.004, 0.091)
        # A fresh folded napkin sticks out through the front slot.
        m.slab("chalk", -0.091, sign * 0.067, 0.06, 0.078, 0.003, 0.077)
        m.quad(
            "chalk",
            (-0.127, sign * 0.068, 0.091),
            (-0.054, sign * 0.068, 0.095),
            (-0.06, sign * 0.084, 0.067),
            (-0.114, sign * 0.082, 0.064),
        )
    for x, y, color in [(0.027, -0.014, "vermilion"), (0.112, 0.015, "ochre")]:
        spun(m, color, [(0.018, 0.031), (0.025, 0.035), (0.134, 0.033), (0.15, 0.02)], 12, x, y)
        spun(m, "chalk", [(0.147, 0.021), (0.164, 0.021), (0.167, 0.011), (0.205, 0.004)], 12, x, y)
    for sign in (-1, 1):
        m.rail("silver", (-0.021, sign * 0.061, 0.071), (0.15, sign * 0.061, 0.071), 0.004, 5)
        m.rail("silver", (0.15, sign * 0.061, 0.071), (0.15, sign * 0.061, 0.014), 0.004, 5)


def tumbler(m):
    # Thick base, flared wall, rolled lip. Opaque inset avoids another
    # layer of transparent draws behind the glass storefront.
    spun(
        m,
        "frost",
        [(0, 0.026), (0.008, 0.032), (0.112, 0.039), (0.115, 0.038), (0.115, 0.035), (0.083, 0.033)],
        16,
    )
    spun(m, "glass", [(0.08, 0.032), (0.084, 0.033)], 16)


def door_mat(m):
    edge(m, "iron", 0, 0, 1.176, 0.697, 0.031, [(0, 0), (0.008, 0.004)])
    edge(m, "moss", 0, 0, 1.124, 0.645, 0.018, [(0.008, 0), (0.013, 0.003)])
    if not m.L:
        for i in range(-7, 8):
            m.slab("slate", 0, i * 0.042, 0.012, 1.09, 0.008, 0.002)


def counter_base(m, height):
    # One module with a recessed plinth, inset walnut face and a curved
    # stainless lip. Leave 18 cm from its edge to the shallow display glass.
    m.slab("iron", 0, 0.54, 0, 1.109, 0.534, 0.147)
    edge(m, "umber", 0, 0.519, 1.194, 0.621, 0.032, [(0.103, 0.019), (0.136, 0), (height - 0.032, 0)])
    m.slab("walnut", 0, 0.204, 0.166, 1.115, 0.018, height - 0.27)
    if not m.L:
        for i in range(-6, 7):
            m.slab("oak", i * 0.085, 0.19, 0.165, 0.022, 0.011, height - 0.27)
    edge(
        m, "silver", 0, 0.506, 1.2, 0.677, 0.027, [(height - 0.043, 0), (height - 0.008, 0), (height, 0.008)]
    )


def takeaway_bag(m, x, y, z, height, size=1):
    """Gusseted paper bag with a folded rim, ticket and two twisted handles."""
    w, d = 0.163 * size, 0.126 * size
    h = z + height
    edge(m, "peach", x, y, w, d, 0.014, [(z, 0), (h - 0.02, 0.002), (h, 0.009)])
    if m.L:
        return
    edge(m, "umber", x, y, w - 0.027, d - 0.027, 0.008, [(h, 0), (h + 0.003, 0)])
    m.slab("chalk", x + 0.019, y - d / 2, h - 0.129, 0.058, 0.006, 0.119)
    m.slab("slate", x + 0.019, y - d / 2 - 0.003, h - 0.048, 0.043, 0.002, 0.013)
    for side in (-1, 1):
        b = y + side * d * 0.287
        handle = [
            (x + a * size, b, h + c)
            for a, c in [
                (-0.037, 0),
                (-0.035, 0.054),
                (-0.022, 0.068),
                (0.021, 0.068),
                (0.034, 0.054),
                (0.037, 0),
            ]
        ]
        bend(m, "linen", handle, 0.0047, n=4)


def handoff(m):
    """Open pickup shelves. Leave space between orders and room to reach in."""
    for x in (-0.698, 0.698):
        for y in (-0.196, 0.196):
            edge(m, "iron", x, y, 0.04, 0.04, 0.009, [(0, 0), (1.26, 0)])
        if not m.L:
            for z in (0.654, 1.109):
                m.rail("slate", (x, -0.202, z), (x, 0.205, z), 0.009, 6)
    for z in (0.106, 0.489, 0.928, 1.246):
        edge(m, "walnut", 0, 0, 1.464, 0.487, 0.029, [(z, 0.006), (z + 0.032, 0)])
        m.slab("umber", 0, 0.224, z + 0.023, 1.449, 0.023, 0.056)
    m.slab("slate", 0, 0.217, 0.123, 1.414, 0.019, 1.126)
    takeaway_bag(m, -0.463, -0.061, 0.521, 0.297, 1.39)
    takeaway_bag(m, 0.332, 0.012, 0.521, 0.257, 1.18)
    takeaway_bag(m, 0.551, -0.082, 0.521, 0.228)
    # Paper cartons at the upper collection point.
    for i in range(1 if m.L else 3):
        z = 0.96 + 0.064 * i
        edge(
            m,
            "parchment",
            -0.164,
            -0.043,
            0.284,
            0.198,
            0.023,
            [(z, 0.018), (z + 0.046, 0), (z + 0.064, 0.009)],
        )
    if not m.L:
        for z in (0.473, 0.917):
            for i in (-1, 0, 1):
                m.slab("chalk", i * 0.449, -0.246, z, 0.144, 0.009, 0.049)


def rack(m):
    """Wire stand. Change the seams and fullness across the rows of packets."""
    for x in (-0.324, 0.324):
        path = [(x, -0.234, 0.017), (x, 0.171, 0.017), (x, 0.19, 0.046), (x, 0.19, 1.573)]
        bend(m, "iron", path, 0.017, (1, 0, 0))
        # Levelling pads contact the floor even at the coarser bend resolution.
        for y in (-0.182, 0.141):
            m.slab("iron", x, y, 0, 0.052, 0.07, 0.022)
        m.rail("slate", (x, -0.192, 0.063), (x, -0.118, 1.442), 0.011, 5)
    m.slab("umber", 0, 0.19, 1.456, 0.67, 0.035, 0.122)
    for j in range(4):
        z = 0.138 + j * 0.334
        y = -0.095 + j * 0.022
        m.slab("iron", 0, y + 0.088, z - 0.025, 0.694, 0.325, 0.025)
        m.rail("silver", (-0.344, y - 0.086, z + 0.052), (0.344, y - 0.086, z + 0.052), 0.008, 5)
        for i in range(3):
            if i == 1 and j == 1:
                continue
            x = (i - 1) * 0.208
            h = 0.262 + ((i + j) % 3) * 0.014
            color = ("honey", "indigo", "vermilion", "jade", "ochre")[(j + int(i == 2)) % 5]
            rings = []
            for u, half, depth in [
                (0, 0.085, 0.012),
                (0.21, 0.092, 0.062),
                (0.82, 0.082, 0.051),
                (1, 0.09, 0.009),
            ]:
                mid = y + u * 0.085
                rings.append(
                    [
                        (x + a * half, mid + b * depth, z + u * h)
                        for a, b in [(1, 0), (0.73, 0.86), (-0.75, 1), (-1, 0), (-0.77, -0.92), (0.71, -1)]
                    ]
                )
            loft(m, color, rings)
            if not m.L:
                m.slab("linen", x, y + 0.086, z + h - 0.009, 0.18, 0.023, 0.014)
                m.rail("parchment", (x, y - 0.032, z + h * 0.52), (x, y - 0.007, z + h * 0.52), 0.051, 8)
                m.slab("wine", x, y - 0.037, z + h * 0.49, 0.096, 0.009, 0.026)


def notices(m):
    # Pinboard made directly on the inside of the glass. Graphic layout
    # only, without invented offers, health grades, hours or marks.
    for i, (x, z, w, h, color) in enumerate(
        [
            (-0.148, 0.093, 0.348, 0.465, "parchment"),
            (0.158, 0.315, 0.226, 0.303, "chalk"),
            (0.17, 0, 0.236, 0.272, "peach"),
        ]
    ):
        y = -i * 0.001
        a, b = x - w / 2, x + w / 2
        m.pane(color, a, b, y, z, z + h)
        m.pane(("wine", "indigo", "moss")[i], a + 0.015, b - 0.015, y - 0.002, z + h * 0.639, z + h - 0.021)
        for side in (-1, 1):
            u = x + side * (w * 0.5 - 0.013)
            v = z + h - 0.013
            m.quad(
                "linen",
                (u, y - 0.006, v - 0.026),
                (u + 0.025, y - 0.006, v - 0.017),
                (u, y - 0.006, v + 0.026),
                (u - 0.025, y - 0.006, v + 0.017),
            )
        for line in range(5):
            t = z + h * (0.553 - line * 0.096)
            m.pane("slate", a + 0.028, b - (0.042 + 0.026 * ((line + i) % 3)), y - 0.003, t, t + 0.009)
        if not i:
            for j in range(7):
                u = a + 0.014 + j * 0.045
                m.pane("chalk", u, u + 0.04, y - 0.004, z - 0.052, z + 0.03)


def terminal(m):
    counter_base(m, 0.949)
    # Cast stand with a glass terminal, customer read-out and card reader.
    edge(m, "iron", 0.123, 0.579, 0.306, 0.227, 0.023, [(0.949, 0), (0.969, 0.012)])
    m.rail("slate", (0.123, 0.579, 0.962), (0.123, 0.545, 1.166), 0.037, 7)
    m.slab("iron", 0.123, 0.544, 1.126, 0.356, 0.066, 0.185)
    m.slab("glass", 0.123, 0.509, 1.16, 0.238, 0.009, 0.104)
    m.slab("iron", 0.237, 0.286, 0.948, 0.094, 0.087, 0.088)
    m.rail("slate", (0.175, 0.286, 1.035), (0.299, 0.286, 1.035), 0.078, 6)
    m.slab("glass", 0.237, 0.209, 1.037, 0.104, 0.02, 0.054)


def register(m):
    terminal(m)
    # Nested paper cups, folded takeaway bags and a short stack of menus.
    for i in range(2):
        x = -0.471 + 0.181 * i
        top = 1.22 - i * 0.046
        takeaway_bag(m, x, 0.624, 0.949, top - 0.949)
    for x, n in [(-0.361, 4), (-0.24, 2)]:
        z = 1.044 + n * 0.014
        spun(m, "chalk", [(0.949, 0.031), (1.04, 0.044), (z, 0.046)], 12, x, 0.319)
        if not m.L:
            for i in range(n):
                spun(m, "parchment", [(z - i * 0.014, 0.047), (z - i * 0.014 + 0.005, 0.047)], 12, x, 0.319)
    if not m.L:
        m.slab("linen", 0.431, 0.517, 0.949, 0.206, 0.282, 0.029)
        m.slab("chalk", 0.432, 0.519, 0.978, 0.201, 0.28, 0.002)
        m.slab("wine", 0.431, 0.581, 0.98, 0.158, 0.075, 0.002)


def chilled_case(m):
    # Counter-height cabinet with a curved sneeze guard. The frame is an
    # extrusion following the same profile as the glass.
    counter_base(m, 0.78)
    profile = [(0.213, 0.773), (0.213, 1.051), (0.24, 1.157), (0.313, 1.254), (0.45, 1.295), (0.806, 1.295)]
    for side in (-1, 1):
        x = side * 0.575
        bend(m, "slate", [(x, y, z) for y, z in profile], 0.019, (1, 0, 0))
        m.rail("slate", (x, 0.806, 0.78), (x, 0.806, 1.3), 0.016, 6)
    for (a, b), (c, d) in zip(profile, profile[1:]):
        m.quad("glazing", (-0.575, a, b), (0.575, a, b), (0.575, c, d), (-0.575, c, d))
    m.slab("silver", 0, 0.728, 1.283, 1.164, 0.173, 0.027)


def pastry_case(m):
    chilled_case(m)
    for row, z in enumerate((0.812, 1.061)):
        y = 0.512 + row * 0.055
        m.slab("slate", 0, y, z - 0.026, 1.16, 0.404, 0.026)
        for sign in (-1, 1):
            edge(m, "silver", sign * 0.277, y, 0.526, 0.357, 0.03, [(z, 0.019), (z + 0.027, 0)])
            if not m.L:
                m.slab("parchment", sign * 0.277, y - 0.207, z - 0.009, 0.123, 0.018, 0.063)
            for i in range(3):
                x = sign * (0.104 + i * 0.171)
                h = z + 0.03
                color = ("ochre", "peach", "honey", "umber")[row * 2 + int(sign > 0)]
                if row:
                    spun(m, color, [(h, 0.065), (h + 0.032, 0.074), (h + 0.071, 0.043)], 10, x, y - 0.055)
                else:
                    edge(m, color, x, y, 0.143, 0.284, 0.019, [(h, 0), (h + 0.071, 0.013)])


def drinks_fridge(m):
    """Slim reach-in with a compressor grille, door pull and rows of soft drinks."""
    edge(m, "iron", 0, 0.407, 0.738, 0.683, 0.028, [(0, 0.013), (0.046, 0), (1.909, 0), (1.92, 0.01)])
    m.slab("silver", 0, 0.057, 0.208, 0.674, 0.024, 1.534)
    m.slab("glass", 0, 0.038, 0.246, 0.613, 0.017, 1.45)
    m.slab("chalk", 0, 0.057, 1.765, 0.672, 0.021, 0.121)
    if not m.L:
        for i in range(4):
            m.slab("slate", 0, 0.057, 0.049 + i * 0.032, 0.631, 0.026, 0.014)
    for row in range(5):
        z = 0.274 + row * 0.279
        m.slab("silver", 0, -0.018, z, 0.613, 0.108, 0.018)
        for i in range(5):
            x = (i - 2) * 0.113
            color = ("jade", "wine", "ochre", "frost", "indigo")[(row + (i + 1) // 3) % 5]
            h = z + 0.018
            if m.L:
                m.slab(color, x, -0.019, h, 0.084, 0.074, 0.179)
            else:
                spun(
                    m,
                    color,
                    [(h, 0.04), (h + 0.141, 0.042), (h + 0.176, 0.021), (h + 0.21, 0.018)],
                    9,
                    x,
                    -0.019,
                )
                spun(m, "parchment", [(h + 0.059, 0.043), (h + 0.108, 0.043)], 9, x, -0.019, False)
    for side in (-1, 1):
        m.slab("iron", side * 0.332, -0.032, 0.219, 0.043, 0.15, 1.505)
    m.pane("glazing", -0.325, 0.325, -0.085, 0.233, 1.716)
    bend(
        m,
        "silver",
        [(0.288, -0.073, 0.897), (0.288, -0.159, 0.929), (0.288, -0.159, 1.278), (0.288, -0.073, 1.307)],
        0.014,
        (1, 0, 0),
    )


def window_ledge(m):
    """Two places at the glass, with a low stretcher for bags and feet."""
    edge(m, "walnut", 0, 0, 1.676, 0.454, 0.034, [(0.966, 0.014), (0.977, 0), (1.023, 0), (1.032, 0.008)])
    for x in [-0.689, 0.689]:
        # Braced cast shoe, bolted down at the back of the ledge.
        edge(m, "iron", x, -0.106, 0.123, 0.189, 0.024, [(0, 0), (0.024, 0.009)])
        m.rail("iron", (x, -0.13, 0.023), (x, -0.13, 0.983), 0.031, 6 if m.L else 10)
        m.slab("iron", x, -0.009, 0.927, 0.058, 0.387, 0.045)
        m.rail("iron", (x, -0.13, 0.647), (x, 0.148, 0.944), 0.02, 5 if m.L else 8)
        m.rail("iron", (x, -0.13, 0.276), (x, 0.123, 0.301), 0.021, 6)
        if not m.L:
            spun(m, "brass", [(0.039, 0.037), (0.082, 0.037)], 12, x, -0.13)
            m.slab("slate", x, 0.029, 0.025, 0.04, 0.066, 0.012)
    m.rail("brass", (-0.729, 0.124, 0.297), (0.729, 0.124, 0.297), 0.021, 6 if m.L else 10)


def counter_stool(m):
    """A pressed seat on four splayed legs with a curved steel foot ring."""
    spun(m, "walnut", [(0.69, 0.153), (0.719, 0.184), (0.756, 0.184), (0.764, 0.17), (0.757, 0.13)], 24)
    for i in range(4):
        a = TAU * (i + 0.5) / 4
        x, y = cos(a), sin(a)
        spun(m, "iron", [(0, 0.021), (0.028, 0.022)], 9, 0.249 * x, 0.249 * y)
        m.rail(
            "walnut",
            (x * 0.249, y * 0.249, 0.019),
            (x * 0.117, y * 0.117, 0.712),
            0.016,
            5 if m.L else 8,
            0.026,
        )
    # Rolled band, open at its centre.
    spun(
        m,
        "brass",
        [(0.249, 0.204), (0.249, 0.216), (0.273, 0.216), (0.273, 0.204), (0.249, 0.204)],
        24,
        caps=False,
    )


def cold_cup(m):
    """A single sealed drink on a customer's ledge."""
    spun(m, "linen", [(0, 0.033), (0.01, 0.037), (0.152, 0.048)], 16)
    spun(m, "frost", [(0.151, 0.048), (0.157, 0.052), (0.167, 0.05), (0.17, 0.045)], 16)
    m.rail("jade", (0, 0, 0.169), (0.016, -0.017, 0.247), 0.006, 6)
    for i in range(12):
        x, y = 0.034 * cos(TAU * i / 12), 0.034 * sin(TAU * i / 12)
        z = 0.015 + 0.009 * (i % 2)
        spun(m, "soil", [(z - 0.007, 0.005), (z, 0.007), (z + 0.006, 0.004)], 7, x, y)


def napkins(m):
    """Paper napkins under a spring clip, and a crock of wrapped straws."""
    edge(m, "iron", -0.058, 0, 0.214, 0.154, 0.016, [(0, 0), (0.126, 0), (0.142, 0.011)])
    edge(m, "silver", -0.058, 0, 0.185, 0.079, 0.024, [(0.142, 0), (0.147, 0.003)])
    m.slab("linen", -0.039, -0.008, 0.146, 0.122, 0.033, 0.049)
    spun(m, "stoneware", [(0, 0.051), (0.021, 0.054), (0.126, 0.054), (0.137, 0.06)], 12, 0.122, 0)
    for i in range(9):
        a = TAU * i / 9
        r = 0.038 + i % 2 * 0.023
        m.rail(
            "parchment" if i % 3 else "chalk",
            (0.122 + 0.018 * cos(a), 0.018 * sin(a), 0.129),
            (0.122 + r * cos(a), r * sin(a), 0.234 + (i % 4) * 0.011),
            0.009,
            5,
        )


def ice_cream_case(m):
    """A dipping cabinet. Flavours stay inside the refrigerated well."""
    chilled_case(m)
    m.slab("slate", 0, 0.5, 0.78, 1.155, 0.551, 0.062)
    for j in range(2):
        y, z = 0.375 + 0.249 * j, 0.842 + 0.054 * j
        if j:
            m.slab("iron", 0, y, z - 0.054, 1.14, 0.243, 0.054)
        for i in range(5):
            x = (i - 2) * 0.223
            edge(m, "silver", x, y, 0.216, 0.231, 0.025, [(z, 0.012), (z + 0.046, 0)])
            color = ("linen", "oxhide", "chalk", "peach", "lichen", "honey", "walnut")[(i + 3 * j) % 7]
            edge(
                m,
                color,
                x,
                y,
                0.188,
                0.216,
                0.049,
                [(z + 0.043, 0), (z + 0.069 + 0.007 * ((j + i) % 3), 0.028)],
            )
            if not m.L:
                m.slab("parchment", x, y - 0.119, z + 0.017, 0.111, 0.009, 0.047)


def cone_stand(m):
    # Nested cones sit in a round stand above the staff side of the guard.
    m.slab("walnut", 0, 0, 0, 0.349, 0.127, 0.023)
    for i in range(3):
        h = 0.192 - (i % 2) * 0.048
        x = -0.121 + i * 0.121
        spun(m, "silver", [(0.023, 0.038), (0.08, 0.043)], 10, x, 0)
        spun(m, "ochre", [(0.077, 0.034), (h - 0.046, 0.049), (h, 0.051)], 12, x, 0)
        if not m.L:
            for r in range(3):
                z = h - r * 0.018
                spun(m, "peach", [(z - 0.007, 0.052), (z, 0.052)], 10, x, 0, False)


def paper_cups(m, x, y, height, count):
    """Nested sleeves on the machine, or ready for takeaway on a counter."""
    top = height + 0.086 + count * 0.014
    spun(m, "chalk", [(height, 0.034), (height + 0.086, 0.046), (top, 0.047)], 12, x, y)
    if not m.L:
        for j in range(count):
            h = top - 0.014 * j
            spun(m, "linen", [(h - 0.005, 0.048), (h, 0.048)], 12, x, y, False)


def espresso_bar(m):
    """An enamel two-group machine, steam wand and a burr grinder."""
    counter_base(m, 0.902)
    edge(m, "slate", -0.148, 0.506, 0.778, 0.553, 0.06, [(0.902, 0.012), (0.929, 0), (0.98, 0)])
    edge(m, "silver", -0.145, 0.683, 0.704, 0.206, 0.046, [(0.976, 0), (1.35, 0)])
    edge(m, "wine", -0.15, 0.526, 0.767, 0.506, 0.074, [(1.221, 0.029), (1.263, 0), (1.413, 0), (1.45, 0.034)])
    m.slab("silver", -0.151, 0.272, 1.286, 0.627, 0.021, 0.063)
    for x in (-0.341, -0.047):
        spun(m, "silver", [(1.153, 0.052), (1.163, 0.082), (1.229, 0.083)], 14, x, 0.411)
        m.rail("iron", (x, 0.376, 1.17), (x + 0.094, 0.218, 1.165), 0.021, 7)
        spun(m, "chalk", [(0.98, 0.031), (1.039, 0.053), (1.061, 0.054)], 12, x, 0.406)
        if not m.L:
            m.rail("iron", (x, 0.281, 1.316), (x, 0.253, 1.316), 0.044, 12)
            m.rail("parchment", (x, 0.25, 1.316), (x, 0.247, 1.316), 0.035, 12)
            m.rail("iron", (x, 0.245, 1.317), (x + 0.018, 0.245, 1.332), 0.003, 5)
    bend(
        m,
        "silver",
        [(0.137, 0.43, 1.23), (0.16, 0.43, 1.155), (0.221, 0.43, 1.11), (0.221, 0.43, 1.031)],
        0.009,
    )
    for i in range(4):
        paper_cups(m, -0.41 + i * 0.157, 0.497, 1.45, i % 2 + 1)
    spun(m, "iron", [(0.902, 0.122), (0.957, 0.133), (1.21, 0.095), (1.308, 0.121)], 16, 0.389, 0.574)
    spun(m, "bottle", [(1.307, 0.055), (1.385, 0.141), (1.559, 0.15)], 16, 0.389, 0.574)
    spun(m, "slate", [(1.559, 0.155), (1.58, 0.151)], 16, 0.389, 0.574)
    m.rail("silver", (0.389, 0.527, 1.265), (0.389, 0.382, 1.192), 0.038, 8, 0.025)


def brew_bar(m):
    """Two insulated urns and a cup sealer with film threaded over the head."""
    counter_base(m, 0.902)
    for i, x in enumerate((-0.437, -0.127)):
        spun(m, "iron", [(0.902, 0.117), (0.94, 0.136), (1.125, 0.106)], 16, x, 0.584)
        spun(m, ("silver", "frost")[i], [(1.122, 0.13), (1.501, 0.139)], 20, x, 0.584)
        spun(m, "iron", [(1.49, 0.144), (1.513, 0.143), (1.535, 0.084)], 16, x, 0.584)
        m.rail("silver", (x, 0.481, 1.159), (x, 0.366, 1.159), 0.019, 7)
        m.rail("iron", (x, 0.37, 1.122), (x, 0.37, 1.176), 0.02, 6)
        if not m.L:
            bend(
                m,
                "iron",
                [
                    (x - 0.045, 0.59, 1.53),
                    (x - 0.045, 0.59, 1.579),
                    (x + 0.045, 0.59, 1.579),
                    (x + 0.045, 0.59, 1.53),
                ],
                0.011,
            )
            m.slab("parchment", x, 0.447, 1.28, 0.127, 0.014, 0.068)
            m.slab("wine", x, 0.375, 1.165, 0.042, 0.02, 0.063)
    edge(m, "slate", 0.329, 0.546, 0.323, 0.427, 0.029, [(0.902, 0.014), (0.931, 0), (0.982, 0)])
    edge(m, "jade", 0.329, 0.68, 0.29, 0.159, 0.028, [(0.964, 0), (1.41, 0)])
    edge(m, "jade", 0.329, 0.548, 0.309, 0.426, 0.043, [(1.224, 0), (1.395, 0), (1.413, 0.017)])
    m.slab("glass", 0.318, 0.334, 1.269, 0.181, 0.012, 0.072)
    spun(m, "silver", [(0.979, 0.083), (1.01, 0.081)], 12, 0.33, 0.438)
    for x, radius in [(0.247, 0.079), (0.443, 0.044)]:
        m.slab("silver", x, 0.599, 1.411, 0.025, 0.096, 0.132)
        m.rail("linen", (x, 0.422, 1.518), (x, 0.543, 1.518), radius, 8 if m.L else 16)
        m.rail("iron", (x, 0.407, 1.518), (x, 0.59, 1.518), 0.023, 7)
    paper_cups(m, 0.063, 0.343, 0.902, 6)


def juice_bar(m):
    """A pair of lidded blenders. Keep the fruit in a shallow work tray."""
    counter_base(m, 0.902)
    for j, x in enumerate([-0.437, -0.149]):
        edge(m, "slate", x, 0.552, 0.243, 0.306, 0.044, [(0.902, 0), (0.948, 0), (1.067, 0.022)])
        m.slab("iron", x, 0.404, 0.939, 0.147, 0.037, 0.074)
        h = 1.409 - 0.055 * j
        edge(m, "frost", x, 0.548, 0.202, 0.206, 0.05, [(1.066, 0.039), (h, 0)])
        edge(m, "iron", x, 0.548, 0.216, 0.217, 0.036, [(h, 0), (h + 0.04, 0.005)])
        spun(m, "slate", [(h + 0.04, 0.051), (h + 0.067, 0.041)], 10, x, 0.548)
        bend(
            m,
            "silver",
            [
                (x + 0.09, 0.546, h - 0.028),
                (x + 0.141, 0.546, h - 0.058),
                (x + 0.128, 0.546, 1.158),
                (x + 0.072, 0.546, 1.143),
            ],
            0.017,
        )
    edge(m, "stoneware", 0.315, 0.491, 0.449, 0.289, 0.057, [(0.902, 0.037), (0.963, 0)])
    for i in range(7 if not m.L else 4):
        x = 0.153 + 0.104 * (i % 4) + 0.042 * (i // 4)
        y = 0.44 + 0.098 * (i // 4)
        spun(m, ("sage", "honey", "ochre")[i % 3], [(0.956, 0.029), (0.997, 0.052), (1.044, 0.027)], 10, x, y)
    paper_cups(m, 0.405, 0.716, 0.902, 8)
    paper_cups(m, 0.27, 0.716, 0.902, 4)


def models(level):
    objects = {
        "roomHost": host,
        "roomCurtain": cafe_curtain,
        "roomChair": lambda m: chair(m, False),
        "roomBentwood": lambda m: chair(m, True),
        "roomBooth": bench,
        "roomRound": lambda m: table(m, True),
        "roomTable": table,
        "roomFamily": lambda m: table(m, width=1.34),
        "roomMat": door_mat,
        "roomRack": rack,
        "roomHandoff": handoff,
        "roomCase": pastry_case,
        "roomDip": ice_cream_case,
        "roomCones": cone_stand,
        "roomLedge": window_ledge,
        "roomPerch": counter_stool,
        "roomInfuser": brew_bar,
        "roomEspresso": espresso_bar,
        "stock-juice": juice_bar,
        "roomCooler": drinks_fridge,
        "stock-orders": register,
        "roomPendant": pendant,
        "roomCable": cord,
        "pottedPalm": palm,
        "pottedFig": fig,
        "pottedSnake": snake,
    }
    if level == 0:
        objects.update(
            roomStraws=napkins,
            roomColdCup=cold_cup,
            roomCaddy=caddy,
            roomTumbler=tumbler,
            roomBottle=bottle,
            roomService=service,
            roomPosy=posy,
            roomCup=cup,
            roomNotice=notices,
        )
    for name, draw in objects.items():
        m = parts.Mesh(level)
        draw(m)
        # Only stock inserts use the shop window as their datum. The loose
        # counters pivot on their own footprints, flush with the register.
        if name in ("roomCase", "roomCooler", "roomInfuser", "roomDip", "roomEspresso"):
            center = 0.407 if name == "roomCooler" else 0.506
            for vertices, _ in m.groups.values():
                vertices[:] = [(x, y - center, z) for x, y, z in vertices]
        yield name, m.finish()
