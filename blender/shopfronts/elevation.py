"""Shared envelope pieces. X along the wall, Y inward, Z above the sill."""

from math import cos, pi, sin

import parts


def roof(level, left):
    # A pair of right triangles, independently scalable from the foot
    # of a mapped triangle's altitude. Both upward, no mirrored normals.
    m = parts.Mesh(level)
    x = -1 if left else 1
    m.add("slate", [(0, 0, 0), (x, 0, 0), (0, 1, 0)], [(1, 0, 2) if left else (0, 1, 2)])
    return m.finish()


def fanlight(level):
    # Segmental masonry arch, 1.19 m opening. Dress the head of the sash.
    m = parts.Mesh(level)
    n = [11, 7, 3][level]

    def point(i, r, y):
        t = (i / n - 0.5) * 1.52
        return (r * sin(t), y, 0.94 + r * cos(t))

    for i in range(n):
        radius = 1.06 if i == n // 2 else 0.997
        m.quad(
            "stone",
            point(i, 0.87, -0.056),
            point(i + 1, 0.87, -0.056),
            point(i + 1, radius, -0.056),
            point(i, radius, -0.056),
        )
        if level < 2:
            m.quad(
                "oak",
                point(i + 1, 0.87, -0.056),
                point(i, 0.87, -0.056),
                point(i, 0.87, 0.099),
                point(i + 1, 0.87, 0.099),
            )
        if not level:
            m.rail("plaster", point(i, 0.87, -0.063), point(i, radius, -0.063), 0.009, 5)
    return m.finish()


def blind(level, open_side):
    m = parts.Mesh(level)
    y = 0.127
    if open_side:
        for side in (-1, 1):
            x = 0.43 * side
            m.pane("plaster", x - 0.095, x + 0.095, y, 0.109, 1.69)
            if not level:
                for k in (-1, 0, 1):
                    m.slab("chalk", x + k * 0.056, y, 0.112, 0.021, 0.032, 1.57)
        if not level:
            m.slab("rust", -0.193, -0.06, 0.015, 0.241, 0.175, 0.165)
            for i in range(7):
                a = 2 * pi * i / 7
                m.rail(
                    "leaf" if i % 2 else "sage",
                    (-0.193, -0.06, 0.144),
                    (-0.193 + 0.129 * sin(a), -0.06 + 0.089 * cos(a), 0.28 + 0.097 * (i % 3)),
                    0.01,
                    5,
                    0.042,
                )
    else:
        m.pane("plaster", -0.53, 0.53, y, 0.696, 1.634)
        m.slab("chalk", 0, y - 0.013, 0.67, 1.075, 0.036, 0.059)
        if not level:
            for i in range(11):
                m.slab("chalk", 0, y - 0.011, 0.731 + i * 0.074, 1.05, 0.021, 0.026)
    return m.finish()


def lamp(level):
    m = parts.Mesh(level)
    m.slab("iron", 0, -0.039, 0.025, 0.11, 0.115, 0.149)
    m.rail("iron", (0, -0.079, 0.135), (0, -0.382, 0.203), 0.025, 7)
    m.rail("iron", (0, -0.382, 0.204), (0, -0.436, 0.105), 0.025, 7)
    m.rail("iron", (0, -0.431, 0.127), (0, -0.434, 0.0), 0.061, 10, 0.169)
    m.rail("glow", (0, -0.43, 0.012), (0, -0.419, -0.038), 0.152, 10, 0.116)
    return m.finish()


def marquee(level):
    """Box awning with a rolled top, welt and translucent-looking diffuser."""
    m = parts.Mesh(level)
    m.box("cloth", -1.2475, 1.2475, -0.873, 0.0, -0.26, 0.0, "n")
    m.box("binding", -1.248, 1.248, -0.884, -0.848, -0.247, -0.211)
    if level < 2:
        m.slab("glow", 0.0, -0.675, -0.274, 2.21, 0.13, 0.019)
        for x in (-1.12, 1.12):
            m.rail("iron", (x, -0.806, -0.252), (x, -0.008, -0.52), 0.02)
        if not level:
            m.rail("iron", (-1.248, -0.866, -0.019), (1.248, -0.866, -0.019), 0.025)
    return m.finish()


def backdrop(level, kind):
    """A layer at the back of a glazed well, behind the moveable display."""
    m = parts.Mesh(level)

    def panel(paint, x, z, w, h, y=1.048):
        m.pane(paint, x - w / 2, x + w / 2, y, z, z + h)

    def shelf(z):
        m.slab("oak", 0, 1.017, z - 0.046, 2.48, 0.122, 0.046)
        if not level:
            m.slab("glow", 0, 1.003, z - 0.059, 2.286, 0.029, 0.014)

    panel(
        {"Cafe": "oak", "Dining": "wine", "Studio": "plaster", "Shop": "indigo"}[kind],
        0,
        0,
        2.54,
        2.27,
        1.068,
    )
    if kind == "Dining":
        # A rhythm of wood wainscot, framed prints and brass picture lights.
        panel("oak", 0, 0, 2.54, 0.79)
        m.slab("brass", 0, 1.031, 0.775, 2.53, 0.052, 0.021)
        for i, x in enumerate((-0.752, 0, 0.752)):
            panel("brass", x, 1.04, 0.56, 0.796)
            panel("chalk", x, 1.06, 0.52, 0.756, 1.043)
            panel("jade", x, 1.116, 0.41, 0.644, 1.038)
            if level == 0:
                m.rail("honey", (x, 1.035, 1.552), (x, 1.030, 1.552), 0.159, 16)
                for k in range(4):
                    panel("oak", x, 1.12 + (3 - k) * 0.05, 0.405, 0.047, 1.026 - k * 0.002)
                m.slab("glow", x, 0.976, 1.902, 0.407, 0.088, 0.031)
    elif kind == "Cafe":
        panel("brass", 0, 1.192, 2.23, 0.852)
        panel("iron", 0, 1.219, 2.182, 0.797, 1.039)
        for i in (-1, 0, 1):
            x = i * 0.693
            panel("honey", x, 1.874, 0.293, 0.057, 1.032)
            for j in range(3 if level else 6):
                w = 0.298 + 0.039 * ((2 * i + 3 * j) % 4)
                z = 1.749 - j * 0.087
                panel("chalk", x - 0.271 + w / 2, z, w, 0.026, 1.026)
                if not level:
                    panel("chalk", x + 0.226, z, 0.075, 0.022, 1.026)
        shelf(0.91)
        for k in range(13):
            m.slab(
                "chalk" if k % 3 else "jade",
                (k - 6) * 0.174,
                1.013,
                0.91,
                0.115,
                0.112,
                0.134 + (k % 4) * 0.023,
            )
    elif kind == "Studio":
        for x in (-0.64, 0.64):
            panel("brass", x, 0.492, 0.868, 1.478)
            panel("silver", x, 0.53, 0.788, 1.395, 1.037)
            panel("glass", x, 0.552, 0.736, 1.328, 1.029)
            for sign in (-1, 1):
                m.slab("glow", x + sign * 0.523, 1.013, 0.83, 0.052, 0.068, 0.911)
            if level == 0:
                for j in range(4):
                    m.slab(
                        "chalk" if j % 2 else "coral",
                        x - 0.204 + 0.107 * j,
                        1.009,
                        0.718,
                        0.082,
                        0.071,
                        0.184 + (j % 3) * 0.049,
                    )
        shelf(0.718)
    else:
        for j, z in enumerate((0.84, 1.243, 1.657)):
            shelf(z)
            for k in range(14):
                x = (k - 6.5) * 0.172
                w = 0.137 if k % 3 else 0.112
                height = 0.201 + ((j * 5 + k * k) % 7) * 0.022
                paint = ("chalk", "jade", "honey", "coral", "oak")[(k // 2 + j * 3) % 5]
                m.slab(paint, x, 1.012, z, w, 0.11, height)
                if level == 0:
                    panel("chalk", x, z + 0.077, w * 0.62, height * 0.30, 0.954)
    return m.finish()


def directory(level):
    """Brass surround and a recessed, charcoal letter board. Origin at the bottom centre."""
    m = parts.Mesh(level)
    m.slab("brass", 0, -0.019, 0, 1, 0.042, 1)
    m.slab("iron", 0, -0.044, 0.027, 0.943, 0.027, 0.946)
    m.slab("brass", 0, -0.058, 0.017, 1.023, 0.044, 0.024)
    m.slab("iron", 0, -0.062, 0.983, 1.043, 0.138, 0.039)
    m.slab("glow", 0, -0.102, 0.971, 0.886, 0.049, 0.016)
    if not level:
        for sign in (-1, 1):
            for z in (0.073, 0.933):
                x = 0.461 * sign
                m.rail("brass", (x, -0.049, z), (x, -0.066, z), 0.009, 7)
    return m.finish()


def sign_rail(level):
    """A unit wide enamel plaque mounted just outside a window."""
    m = parts.Mesh(level)
    m.slab("iron", 0, -0.013, 0, 1, 0.041, 1)
    for z in (0, 0.938):
        m.slab("brass", 0, -0.032, z, 1.018, 0.023, 0.064)
    if not level:
        for sign in (-1, 1):
            x = sign * 0.463
            m.slab("iron", x, 0.069, 0.105, 0.036, 0.163, 0.796)
    return m.finish()


def suite_well(level):
    """Wall returns and lit ceiling in a one by one opening, real depth."""
    m = parts.Mesh(level)
    parts.well(m, "plaster", 1, 1, 1.24)
    m.pane("shade", -0.5, 0.5, 1.24, 0, 1)
    m.slab("glow", 0, 0.508, 0.95, 0.457, 0.272, 0.029)
    return m.finish()


def glazed(groups):
    return [("glazing" if role in ("glass", "upperGlass") else role, v, f) for role, v, f in groups]


def door(level, config, name):
    """Add a room beyond the actual glass leaf, clear of the splayed cheeks."""
    m = parts.Mesh(level)
    parts.entry(m, dict(config, room_depth=1.295))
    if level >= 2:
        return m.finish()
    m.pane("plaster", -0.792, 0.792, 1.283, 0.73, 2.73)
    m.slab("oak", 0, 1.221, 0.738, 1.554, 0.131, 0.07)
    m.slab("glow", 0, 1.194, 2.07, 0.83, 0.116, 0.06)
    # The view from the pavement changes with the depth of the entrance.
    if name == "lightDoor":
        for sx in (-1, 1):
            x = sx * 0.36
            m.slab("brass", x, 1.238, 0.992, 0.574, 0.058, 0.864)
            m.pane("green" if sx > 0 else "wine", x - 0.246, x + 0.246, 1.197, 1.038, 1.82)
            m.rail("honey", (x, 1.199, 1.533), (x, 1.164, 1.533), 0.183, 12)
            m.slab("chalk", x, 1.184, 1.174, 0.263, 0.038, 0.026)
        m.slab("oak", 0.572, 1.084, 0.043, 0.425, 0.34, 0.97)
        m.slab("silver", 0.572, 1.084, 1.013, 0.474, 0.358, 0.069)
    else:
        for j in range(2 if level else 3):
            z = 0.92 + j * 0.364
            m.slab("oak", 0, 1.139, z - 0.04, 1.492, 0.21, 0.041)
            for k in range(9):
                x = (k - 4) * 0.153
                color = ("jade", "honey", "chalk", "wine", "iron")[(j * 5 + k * 3 + (k % 3) * j) % 5]
                h = 0.152 + ((3 * k + 2 * j) % 4) * 0.033
                m.slab(color, x, 1.143, z, 0.123, 0.134, h)
                if not level:
                    m.slab("chalk", x, 1.073, z + h * 0.3, 0.083, 0.011, 0.054)
    return m.finish()


def bay_drapes(level, groups):
    """Curtains behind the projecting centre light, with a real sill and plants."""
    m = parts.Mesh(level)
    for role, v, f in glazed(groups):
        m.add(role, v, f)
    m.pane("shade", -1.665, 1.665, -0.062, 0.654, 2.7)
    m.slab("oak", 0, -0.394, 0.675, 1.89, 0.63, 0.086)
    for side in (-1, 1):
        x = side * 0.72
        m.pane("plaster", x - 0.182, x + 0.182, -0.757, 0.799, 2.604)
        if not level:
            for j in (-1, 0, 1):
                m.slab("chalk", x + 0.098 * j, -0.77, 0.799, 0.057, 0.039, 1.802)
    m.slab("rust", -0.339, -0.551, 0.761, 0.284, 0.171, 0.201)
    for i in range(5):
        m.rail(
            "leaf" if i % 2 else "sage",
            (-0.339, -0.544, 0.916),
            (-0.339 + (i - 2) * 0.103, -0.531, 1.088 + (i % 3) * 0.083),
            0.018,
            5,
            0.049,
        )
    return m.finish()
