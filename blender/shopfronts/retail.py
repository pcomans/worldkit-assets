"""Shared shop fittings, in metres above the sill. Y points into the shop."""

from math import cos, pi, sin

from furniture import bend, edge, loft, spun, terminal


def platform(m, x, y, width, depth, height):
    """Timber trestle, with a bullnose edge and a pair of bent steel legs."""
    for u in (x - width * 0.41, x + width * 0.41):
        front, rear = y - depth * 0.39, y + depth * 0.39
        bend(
            m,
            "iron",
            [
                (u, front, height - 0.035),
                (u, front, 0.046),
                (u, front + 0.028, 0.016),
                (u, rear - 0.028, 0.016),
                (u, rear, 0.046),
                (u, rear, height - 0.035),
            ],
            0.016,
            (1, 0, 0),
        )
        if not m.L:
            m.slab("walnut", u, y, height - 0.094, 0.056, depth * 0.86, 0.054)
    m.slab("walnut", x, y, height - 0.112, width * 0.83, 0.048, 0.076)
    edge(
        m,
        "walnut",
        x,
        y,
        width,
        depth,
        0.036,
        [(height - 0.046, 0.009), (height - 0.038, 0), (height - 0.007, 0), (height, 0.008)],
    )


def carrier(m, x, y, z, w, height, finish):
    """Open paper carrier with the folds tucked into the side gussets."""
    d = w * 0.31
    for side in (-1, 1):
        u = x + side * w / 2
        v = y + side * d
        a, b, c = x - side * w / 2, u - side * w * 0.105, z + height
        m.quad(finish, (a, v, z), (a, v, c), (u, v, c), (u, v, z))
        m.quad(finish, (u, v, z), (u, v, c), (b, y, c), (u, y, z))
        m.quad(finish, (u, y, z), (b, y, c), (u, 2 * y - v, c), (u, 2 * y - v, z))
        if not m.L or side < 0:
            bend(
                m,
                "walnut",
                [
                    (x + dx * w, v + side * 0.004, c + dz * w)
                    for dx, dz in [
                        (-0.206, -0.072),
                        (-0.204, 0.169),
                        (-0.122, 0.256),
                        (0.119, 0.256),
                        (0.204, 0.17),
                        (0.205, -0.072),
                    ]
                ],
                0.006,
                n=4,
            )
    m.slab("walnut", x, y, z, w, 2 * d, 0.008)
    if not m.L:
        m.pane("chalk", x - w * 0.247, x + w * 0.247, y - d - 0.002, z + height * 0.34, z + height * 0.528)


def tin(m, x, y, z, size, height, color):
    spun(m, color, [(z, size * 0.93), (z + 0.008, size), (z + height, size)], 14, x, y)
    if not m.L:
        spun(
            m,
            "brass",
            [
                (z + height - 0.024, size * 1.04),
                (z + height - 0.003, size * 1.04),
                (z + height + 0.002, size * 0.97),
            ],
            14,
            x,
            y,
        )
        m.pane(
            "chalk", x - size * 0.51, x + size * 0.51, y - size - 0.002, z + height * 0.39, z + height * 0.62
        )


def dry_goods(m, tall):
    # Vary the silhouettes. The open island leaves standing eye level clear.
    if not tall:
        platform(m, 0, 0.553, 1.157, 0.647, 0.674)
        carrier(m, -0.324, 0.715, 0.674, 0.338, 0.379, "peach")
        carrier(m, -0.402, 0.393, 0.674, 0.235, 0.252, "green")
        for i in range(3):
            tin(m, 0.026, 0.569, 0.674 + i * 0.125, 0.168 - i * 0.013, 0.123, ("oxhide", "peach", "oxhide")[i])
        for i in range(4):
            m.slab(("slate", "peach")[i % 2], 0.371 + 0.009 * i, 0.513, 0.674 + i * 0.051, 0.291, 0.38, 0.051)
        if not m.L:
            m.slab("chalk", 0.386, 0.513, 0.674, 0.079, 0.385, 0.209)
            m.slab("iron", -0.027, 0.241, 0.604, 0.157, 0.032, 0.098)
            m.pane("chalk", -0.093, 0.039, 0.223, 0.617, 0.689)
        return
    for x in (-0.563, 0.563):
        bend(
            m,
            "iron",
            [
                (x, 0.443, 0),
                (x, 0.443, 1.399),
                (x, 0.482, 1.441),
                (x, 0.806, 1.441),
                (x, 0.844, 1.399),
                (x, 0.844, 0),
            ],
            0.019,
            (1, 0, 0),
        )
    for i, z in enumerate((0.18, 0.616, 1.055, 1.441)):
        m.slab("walnut", 0, 0.645, z - 0.035, 1.109, 0.414, 0.035)
        if i in (0, 2):
            for j in range(4):
                carrier(
                    m,
                    0.265 * (j - 1.5),
                    0.648,
                    z,
                    0.224,
                    0.274 if i else 0.316,
                    "peach" if j + i < 3 else "slate",
                )
        else:
            for j in range(5):
                if i == 3 and j > 2:
                    continue
                tin(
                    m, 0.214 * (j - 2), 0.617, z, 0.095, 0.195 + 0.071 * (j // 2), "green" if j < 3 else "peach"
                )
        if not m.L:
            m.slab("brass", 0, 0.431, z - 0.027, 1.087, 0.017, 0.023)
            m.pane("chalk", 0.116, 0.248, 0.417, z - 0.065, z + 0.014)


def lamps(m):
    """A standing lamp and two table lamps in a lighting or resale shop."""
    platform(m, 0.216, 0.505, 0.715, 0.506, 0.611)
    for x, y, foot, top, r, body in [
        (-0.344, 0.697, 0, 1.764, 0.246, "walnut"),
        (0.054, 0.611, 0.611, 1.309, 0.177, "stoneware"),
        (0.403, 0.408, 0.611, 1.085, 0.139, "green"),
    ]:
        spun(m, "brass", [(foot, r * 0.66), (foot + 0.026, r * 0.66), (foot + 0.047, r * 0.45)], 18, x, y)
        spun(m, "brass", [(foot + 0.044, 0.016), (top - 0.054, 0.012)], 10, x, y)
        if foot == 0:
            spun(m, body, [(0.04, 0.056), (0.15, 0.039), (0.719, 0.029), (1.301, 0.02)], 12, x, y)
        else:
            spun(
                m,
                body,
                [
                    (foot + dz * r, rad * r)
                    for dz, rad in [
                        (0.24, 0.424),
                        (0.39, 0.575),
                        (0.72, 0.659),
                        (1.08, 0.639),
                        (1.36, 0.419),
                        (1.54, 0.261),
                        (1.82, 0.212),
                    ]
                ],
                18,
                x,
                y,
            )
        h = top - 1.21 * r
        crown = r * (0.58 if x < 0.1 else 0.91)
        spun(m, "linen", [(h, r), (top, crown)], 24, x, y, caps=False)
        if not m.L:
            for z, radius in [(h, r), (top - 0.008, crown)]:
                spun(m, "brass", [(z, radius + 0.002), (z + 0.009, radius + 0.002)], 24, x, y, caps=False)
        spun(m, "chalk", [(h + 0.013, r * 0.97), (h + 0.023, r * 0.96)], 24, x, y)


def editions(m):
    """Open shelves of boxed miniatures with a loose model on a stand."""
    platform(m, 0, 0.568, 1.174, 0.758, 0.587)
    m.slab("walnut", 0, 0.747, 0.587, 1.132, 0.307, 0.214)
    # Inset printed fronts and plain card surrounds. No branded likenesses.
    for i, color in enumerate(("wine", "wine", "indigo", "iron", "indigo")):
        x = 0.219 * (i - 2)
        top = 1.15 + 0.089 * (i // 2 == 1)
        m.slab(color, x, 0.737, 0.801, 0.208, 0.213, top - 0.801)
        m.pane("shade", x - 0.087, x + 0.087, 0.629, 0.859, top - 0.032)
        m.pane("chalk", x - 0.076, x + 0.068, 0.628, 0.819, 0.843)
        if not m.L:
            m.slab("silver", x, 0.604, 0.892, 0.079, 0.062, 0.145)
            edge(m, "peach", x, 0.601, 0.131, 0.089, 0.039, [(1.034, 0.012), (1.05, 0), (1.113, 0.009)])
            m.pane(color, x - 0.043, x + 0.043, 0.554, 1.057, 1.084)
    for i in range(3):
        x = -0.424 + 0.274 * i
        z = 0.587
        for j in range(4 - i):
            m.slab(("indigo", "peach", "wine")[i], x + 0.004 * j, 0.394, z, 0.238, 0.306, 0.056)
            if not m.L:
                m.pane("chalk", x - 0.079, x + 0.041, 0.237, z + 0.015, z + 0.039)
            z += 0.056
    x, y = 0.363, 0.411
    spun(m, "iron", [(0.587, 0.142), (0.607, 0.142), (0.617, 0.128)], 18, x, y)
    spun(
        m,
        "silver",
        [(0.617, 0.045), (0.686, 0.031), (0.788, 0.079), (0.907, 0.068), (0.988, 0.038), (1.022, 0.006)],
        18,
        x,
        y,
    )
    for side in (-1, 1):
        m.rail("wine", (x + side * 0.115, y, 0.617), (x + side * 0.053, y, 0.794), 0.02, 6, 0.036)
    m.rail("indigo", (x, y - 0.059, 0.866), (x, y - 0.079, 0.866), 0.044, 10)


def reception(m):
    """A visitor ledge, a lower work surface and the back of a monitor."""
    edge(m, "walnut", 0, 0.656, 1.087, 0.448, 0.065, [(0, 0), (0.739, 0)])
    edge(m, "stoneware", 0, 0.683, 1.181, 0.604, 0.051, [(0.739, 0), (0.784, 0.007)])
    edge(m, "walnut", -0.181, 0.477, 0.746, 0.118, 0.042, [(0.784, 0), (0.989, 0)])
    edge(m, "stoneware", -0.181, 0.477, 0.822, 0.223, 0.046, [(0.989, 0), (1.023, 0.005)])
    m.slab("brass", 0, 0.429, 0.188, 1.037, 0.018, 0.024)
    m.slab("slate", -0.114, 0.806, 0.784, 0.228, 0.162, 0.022)
    m.slab("slate", -0.114, 0.806, 0.805, 0.065, 0.041, 0.224)
    edge(
        m, "iron", -0.114, 0.782, 0.517, 0.048, 0.021, [(0.945, 0.008), (0.958, 0), (1.253, 0), (1.266, 0.008)]
    )
    for i in range(3):
        m.slab(("chalk", "green", "chalk")[i], 0.374, 0.718 + 0.011 * i, 0.784 + 0.024 * i, 0.232, 0.318, 0.024)
    if not m.L:
        for j in range(11):
            m.slab("umber", -0.449 + 0.0898 * j, 0.428, 0.221, 0.013, 0.022, 0.508)
        # Business card holder and a small visitor bell.
        m.slab("brass", 0.382, 0.467, 0.784, 0.167, 0.102, 0.064)
        m.slab("chalk", 0.382, 0.467, 0.847, 0.145, 0.061, 0.046)
        spun(
            m,
            "brass",
            [(1.023, 0.059), (1.031, 0.062), (1.047, 0.047), (1.07, 0.03), (1.076, 0.011), (1.092, 0.012)],
            14,
            -0.311,
            0.477,
        )


def garment_rail(m):
    """Tubular clothes rail. Each garment falls over a hanger into a fluted hem."""
    for x in (-0.534, 0.534):
        m.rail("iron", (x, 0.291, 0.046), (x, 0.877, 0.046), 0.019, 6)
        m.rail("brass", (x, 0.584, 0.042), (x, 0.584, 1.519), 0.019, 7)
        for y in (0.317, 0.851):
            m.rail("iron", (x - 0.016, y, 0.03), (x + 0.016, y, 0.03), 0.03, 7)
    m.rail("brass", (-0.57, 0.584, 1.51), (0.57, 0.584, 1.51), 0.021, 7)
    for i, (color, hem) in enumerate(
        [
            ("moss", 0.284),
            ("oxhide", 0.312),
            ("linen", 0.513),
            ("linen", 0.536),
            ("indigo", 0.476),
            ("moss", 0.386),
            ("linen", 0.417),
        ]
    ):
        garment(m, i, color, hem)


def garment(m, i, color, hem):
    x = (i - 3) * 0.119 + (-0.032 if i < 3 else 0.032)
    lean = (i % 3 - 1) * 0.033
    n = 6 if m.L else 12

    def ring(z, wide, drop, shoulder=0):
        points = []
        for k in range(n):
            t = k * 2 * pi / n
            x0 = x + lean * (1.354 - z)
            flute = 1 + 0.16 * cos(5 * t + i)
            points.append(
                (
                    x0 + wide * flute * cos(t),
                    0.584 + drop * sin(t),
                    z - shoulder * abs(sin(t)) + 0.008 * sin(3 * t + i),
                )
            )
        return points

    loft(
        m,
        color,
        [
            ring(hem, 0.057, 0.253),
            ring(0.891, 0.045, 0.211),
            ring(1.158, 0.059, 0.245),
            ring(1.345, 0.046, 0.241, 0.103),
            ring(1.372, 0.039, 0.072),
        ],
    )
    if m.L:
        m.rail("brass", (x, 0.584, 1.366), (x, 0.584, 1.518), 0.009, 4)
    else:
        bend(
            m,
            "brass",
            [
                (x, 0.584, 1.35),
                (x, 0.584, 1.429),
                (x, 0.549, 1.469),
                (x, 0.55, 1.517),
                (x, 0.578, 1.543),
                (x, 0.614, 1.524),
                (x, 0.62, 1.501),
            ],
            0.006,
            (1, 0, 0),
            n=4,
        )
        for sign in (-1, 1):
            m.rail(
                color,
                (x, 0.584 + sign * 0.191, 1.211),
                (x + lean * 0.4, 0.584 + sign * 0.267, hem * 0.4 + 0.487),
                0.057,
                6,
                0.032,
            )


def records(m):
    """Three open flip bins of sleeved LPs on a low stand."""
    platform(m, 0, 0.615, 1.158, 0.612, 0.712)
    for i in range(4):
        m.slab("walnut", (i - 1.5) * 0.37, 0.615, 0.712, 0.021, 0.612, 0.195)
    m.slab("walnut", 0, 0.31, 0.712, 1.138, 0.022, 0.116)
    colors = ("green", "peach", "indigo", "wine", "chalk")
    for i in range(3):
        x = (i - 1) * 0.37
        for j in range(3 if m.L else 8):
            y = 0.381 + j * (0.171 if m.L else 0.059)
            z = 0.718 + 0.032 * (j % 2)
            m.slab(colors[(2 * i + j) % 5], x, y, z, 0.318, 0.047, 0.317)
        # Divider tabs above the jackets and labels on the front lip.
        m.slab("peach", x + 0.037 * (i - 1), 0.718, 0.827, 0.146, 0.014, 0.293)
        m.pane("chalk", x - 0.077, x + 0.077, 0.297, 0.741, 0.802)
        if not m.L:
            m.pane("chalk", x - 0.13, x + 0.092, 0.355, 0.973, 0.999)
            if i == 1:
                m.pane("brass", x - 0.094, x + 0.112, 0.355, 0.854, 0.904)
            else:
                m.rail("brass" if i else "peach", (x, 0.355, 0.898), (x, 0.35, 0.898), 0.063, 10)


def checkout(m):
    terminal(m)
    carrier(m, -0.344, 0.676, 0.949, 0.271, 0.289, "peach")
    m.slab("iron", -0.331, 0.299, 0.949, 0.262, 0.172, 0.036)
    m.slab("glass", -0.331, 0.299, 0.984, 0.209, 0.131, 0.006)
    # Receipt printer with a short roll rather than a pile of shopping baskets.
    edge(m, "iron", 0.435, 0.634, 0.157, 0.209, 0.025, [(0.949, 0), (1.08, 0), (1.102, 0.014)])
    if not m.L:
        m.slab("slate", 0.435, 0.591, 1.102, 0.124, 0.037, 0.009)
        m.slab("chalk", 0.435, 0.593, 1.111, 0.082, 0.008, 0.048)
