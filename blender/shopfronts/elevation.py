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


def street_bay(level):
    """Three distant lights, sill and transom. The trim behind supplies the piers."""
    m = parts.Mesh(level)
    for j in range(3):
        a, b = j / 3 + 0.014, (j + 1) / 3 - 0.014
        m.pane("glass", a, b, -0.014, 0.094, 0.972)
        m.pane("shade", a, b, -0.022, 0.809, 0.941)
        m.pane("iron", a, b, -0.038, 0.782, 0.823)
        m.pane("slate", a, b, -0.033, 0.076, 0.111)
        m.pane("iron", a + 0.142, a + 0.156, -0.03, 0.109, 0.788)
    return m.finish()


def belt(level):
    """Continuous stepped cornice. Scale the metre run, keep the section fixed."""
    m = parts.Mesh(level)
    for paint, z, h, depth in [
        ("slate", 0, 0.067, 0.179),
        ("plaster", 0.067, 0.166, 0.22),
        ("chalk", 0.233, 0.087, 0.321),
        ("slate", 0.32, 0.036, 0.29),
    ]:
        if level == 2:
            m.pane(paint, 0, 1, -depth, z, z + h)
        else:
            m.box(paint, 0, 1, -depth, 0, z, z + h, "n")
    return m.finish()


def dressed_stone(level, kind, rows, m, relief):
    """Three recessed windows in a carved stone frame.

    The fluted pier carries through each floor. At a classical arcade the
    columns line up below the rectangular lights of the higher storeys.
    """
    high = rows * 3.5
    fluted = kind == "fluted"
    for i in range(4):
        x = 3.2 * i
        half = 0.391 if fluted else 0.308
        relief("plaster", max(0, x - half), min(9.6, x + half), 0, high, 0.196)
        if level < 2:
            relief("chalk", max(0, x - half * 0.74), min(9.6, x + half * 0.74), 0, high, 0.243)
            for side in (-1, 1):
                if not 0 < x + 0.13 * side < 9.6:
                    continue
                if fluted:
                    u = x + side * 0.156
                    relief("plaster", u - 0.047, u + 0.047, 0, high, 0.297)
                    if not level:
                        u = x + side * 0.078
                        m.pane("plaster", u - 0.012, u + 0.012, -0.25, 0, high)
                else:
                    for z in (0, high - 0.174):
                        a, b = sorted((x, x + side * 0.405))
                        relief("plaster", a, b, z, z + 0.174, 0.278)
    for j in range(rows):
        z = 3.5 * j
        for i in range(3):
            x = i * 3.2 + 1.6
            a, b = x - 0.904, x + 0.904
            sill = z + 0.46
            # One round-headed stage, with plain windows above it.
            arch = not fluted and j == 0
            head = z + (2.337 if arch else 2.978)
            relief("plaster", a - 0.085, b + 0.085, sill - 0.126, sill, 0.152)
            m.pane("glass", a, b, -0.045, sill, head)
            if fluted:
                # A dark bronze spandrel broken by symmetric stepped ribs.
                m.pane("iron", a, b, -0.05, head, z + 3.5)
                if level < 2:
                    for k in range(-2, 3):
                        u = x + k * 0.214
                        relief(
                            "brass" if not k else "slate",
                            u - 0.061,
                            u + 0.061,
                            head + 0.032,
                            z + 3.47 - abs(k) * 0.116,
                            0.079,
                        )
            elif arch:
                n = 14 if not level else 8 if level == 1 else 5

                def arc(k, r, d):
                    angle = pi * k / n
                    return (x + r * cos(angle), -d, head + r * 0.888 * sin(angle))

                for k in range(n):
                    m.add(
                        "glass",
                        [(x, -0.045, head), arc(k, 0.904, 0.045), arc(k + 1, 0.904, 0.045)],
                        [(0, 1, 2)],
                    )
                    m.quad(
                        "chalk",
                        arc(k, 0.904, 0.15),
                        arc(k, 1.094, 0.15),
                        arc(k + 1, 1.094, 0.15),
                        arc(k + 1, 0.904, 0.15),
                    )
                    if level < 2:
                        m.quad(
                            "plaster",
                            arc(k, 0.904, 0.15),
                            arc(k + 1, 0.904, 0.15),
                            arc(k + 1, 0.904, 0.044),
                            arc(k, 0.904, 0.044),
                        )
                        if k in (n // 2, n // 4, 3 * n // 4):
                            m.rail("iron", (x, -0.069, head), arc(k, 0.88, 0.069), 0.025, 4)
                if level < 2:
                    relief("plaster", x - 0.099, x + 0.099, head + 0.744, head + 1.077, 0.184)
            else:
                relief("chalk", a - 0.12, b + 0.12, head, head + 0.177, 0.205)
            if level < 2:
                for u in (a - 0.083, b):
                    relief("chalk" if arch else "plaster", u, u + 0.083, sill, head, 0.15)
                relief("iron", a, b, head - 0.085, head, 0.092)
                for u in (x - 0.379, x + 0.379) if fluted else (x,):
                    relief("iron", u - 0.032, u + 0.032, sill, head - 0.085, 0.087)
                h = head - 0.72
                m.pane("iron", a, b, -0.076, h, h + 0.06)
                if (2 * i + j) % 3 != 0:
                    m.pane(
                        "slate", a, x - (0.398 if fluted else 0.03), -0.057, h + 0.13 * (i + j), head - 0.1
                    )
    return m.finish()


def upper_storeys(level, kind, rows):
    """A bank of three upper bays on a 3.2 m grid, rising 3.5 m per floor.

    The kit holds one row and one three-row section per treatment. Side
    piers belong inside the module so two copies form a single mullion.
    The wall below supplies the spandrel colour on the masonry scheme.
    """
    m = parts.Mesh(level)

    def relief(role, a, b, z, h, depth):
        if level == 2:
            m.pane(role, a, b, -depth, z, h)
        else:
            m.box(role, a, b, -depth, -0.004, z, h, "n")

    if kind in ("arcade", "fluted"):
        return dressed_stone(level, kind, rows, m, relief)
    high = rows * 3.5
    period = kind == "pier"
    dark = kind == "ribbon"
    if period:
        for i in range(4):
            x = i * 3.2
            relief("plaster", max(0, x - 0.185), min(9.6, x + 0.185), 0, high, 0.214)
            if not level:
                for side in (-1, 1):
                    a = x + side * 0.121
                    if 0 < a < 9.6:
                        m.pane("chalk", a - 0.03, a + 0.03, -0.219, 0, high)
    else:
        m.pane("slate", 0, 9.6, -0.018, 0, high)
    for j in range(rows):
        z = j * 3.5
        sill = z + (0.64 if period else 0.52 if dark else 0.32)
        head = z + (2.99 if period else 3.2 if dark else 3.3)
        if not period:
            m.pane("glass", 0, 9.6, -0.039, sill, head)
            relief("silver" if dark else "plaster", 0, 9.6, z, z + (0.09 if dark else 0.27), 0.171)
            if level < 2:
                m.pane("iron", 0, 9.6, -0.048, head - 0.15, head)
                m.pane("silver", 0, 9.6, -0.054, head - 0.16, head - 0.13)
        for i in range(3):
            x = i * 3.2
            if period:
                m.pane("glass", x + 0.43, x + 2.77, -0.045, sill, head)
                relief("chalk", x + 0.35, x + 2.85, sill - 0.14, sill, 0.188)
                if level < 2:
                    relief("plaster", x + 0.23, x + 2.97, head, head + 0.18, 0.113)
                    m.pane("iron", x + 0.43, x + 2.77, -0.062, head - 0.65, head - 0.58)
                    for u in (1.18, 1.96):
                        relief("iron", x + u, x + u + 0.065, sill, head, 0.092)
            else:
                if not dark:
                    relief("plaster", x, x + 0.191, z + 0.27, z + 3.5, 0.227)
                if level < 2:
                    if dark:
                        relief("iron", x, x + 0.055, z, z + 3.5, 0.181)
                    relief("silver" if dark else "iron", x + 1.585, x + 1.645, sill, head, 0.109)
            if level < 2 and (i + j * 2) % 3 != 1:
                # A roller shade and a strip of reflected light behind
                # the projecting trim. Light and dark openings alternate.
                a, b = (0.46, 1.18) if period else (0.21, 1.585)
                h = head - (0.44 if (i + j) % 2 else 1.31)
                m.pane("slate", x + a, x + b, -0.051, h, head - 0.17)
                if not level:
                    m.pane("silver", x + a, x + b, -0.054, h, h + 0.028)
                    m.pane("iron", x + a, x + b, -0.054, sill, sill + 0.062)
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


def lantern(level):
    """Two enamel faces, 0.75 m from the wall. The player sets bracket height."""
    m = parts.Mesh(level)
    m.slab("iron", 0, -0.043, -0.471, 0.118, 0.091, 0.964)
    for z in (-0.395, 0.415):
        m.slab("iron", 0, -0.223, z, 0.058, 0.445, 0.057)
    m.slab("wine", 0, -0.75, -0.715, 0.146, 0.633, 1.43)
    for z in (-0.74, 0.674):
        m.slab("brass", 0, -0.75, z, 0.189, 0.66, 0.066)
    for y in (-0.45, -1.052):
        m.slab("iron", 0, y, -0.707, 0.16, 0.034, 1.414)
        if not level:
            for x in (-0.075, 0.075):
                m.slab("brass", x, y + (0.035 if y < -0.75 else -0.035), -0.661, 0.011, 0.01, 1.322)
    return m.finish()


def tent(level):
    """A high, steep canvas with a printable slope and a second line on the drop."""
    m = parts.Mesh(level)
    for sign in (-1, 1):
        side = [
            (2 * sign, y, z) for y, z in [(0, 0), (-0.38, 0), (-0.88, -0.78), (-0.88, -1.145), (0, -1.145)]
        ]
        m.add("cloth", side, [(0, 1, 2, 3, 4) if sign > 0 else (4, 3, 2, 1, 0)])
    m.quad("cloth", (-2, -0.38, 0), (2, -0.38, 0), (2, 0, 0), (-2, 0, 0))
    # Wind the fall up towards the building. The exposed underside is dark.
    m.quad("cloth", (-2, -0.88, -0.78), (2, -0.88, -0.78), (2, -0.38, 0), (-2, -0.38, 0))
    m.pane("cloth", -2, 2, -0.88, -1.145, -0.78)
    m.quad("shade", (-2, 0, -1.145), (2, 0, -1.145), (2, -0.88, -1.145), (-2, -0.88, -1.145))
    for z in (-1.145, -0.795):
        m.pane("binding", -2, 2, -0.889, z, z + 0.018)
    if level < 2:
        for x in (-1.91, 1.91):
            m.rail("binding", (x, -0.89, -0.776), (x, -0.38, 0), 0.014, 6)
            m.slab("iron", x, -0.442, -1.163, 0.038, 0.855, 0.023)
        if not level:
            m.slab("glow", 0, -0.356, -1.165, 2.26, 0.09, 0.02)
            m.rail("iron", (-2, -0.875, -1.145), (2, -0.875, -1.145), 0.023)
    return m.finish()


def scroll(level):
    """Flourish below the arc of a hand-lettered show window."""
    m = parts.Mesh(level)
    for side in (-1, 1):
        for j in range(8):

            def point(i, h):
                return (side * (0.08 + 0.098 * i), 0, -0.238 + 0.02 * sin(i * 0.735) + h * (1 - i / 10))

            path = [point(j, -0.012), point(j + 1, -0.012), point(j + 1, 0.012), point(j, 0.012)]
            m.quad("brass", *(path if side > 0 else reversed(path)))
    m.quad("brass", (-0.057, 0, -0.238), (0, 0, -0.284), (0.057, 0, -0.238), (0, 0, -0.192))
    return m.finish()


def shop_pier(level):
    """Stone pilaster and kick plate between groups of shop windows."""
    m = parts.Mesh(level)
    m.slab("plaster", 0, -0.045, 0, 0.38, 0.19, 3)
    m.slab("slate", 0, -0.075, 0, 0.43, 0.25, 0.357)
    m.slab("plaster", 0, -0.079, 0.357, 0.422, 0.238, 0.072)
    m.slab("plaster", 0, -0.073, 2.9, 0.45, 0.24, 0.1)
    m.slab("slate", 0, -0.09, 2.845, 0.409, 0.183, 0.055)
    if not level:
        for x in (-0.128, 0.128):
            m.slab("chalk", x, -0.14, 0.43, 0.034, 0.052, 2.415)
    return m.finish()


def screen(level):
    """Roller shade inside an otherwise open display bay, above a dark toe kick."""
    m = parts.Mesh(level)
    m.pane("shade", -1.26, 1.26, 0.704, 0.012, 2.51)
    m.pane("plaster", -1.236, 1.236, 0.358, 0.292, 2.3)
    m.slab("oak", 0, 0.348, 0.264, 2.453, 0.074, 0.039)
    if not level:
        for x in (-1.127, 1.127):
            m.pane("chalk", x - 0.012, x + 0.012, 0.351, 0.292, 2.3)
        m.rail("brass", (1.17, 0.285, 2.141), (1.17, 0.285, 0.54), 0.009, 5)
        m.rail("oak", (1.17, 0.285, 0.54), (1.17, 0.285, 0.439), 0.017, 6, 0.032)
    return m.finish()


def hanging(level):
    """A two-sided enamel blade, hung on a cast bracket. Pivot at the wall."""
    m = parts.Mesh(level)
    m.slab("iron", 0, -0.037, 0.17, 0.134, 0.076, 0.45)
    m.slab("iron", 0, -0.783, 0.46, 0.061, 1.56, 0.061)
    m.rail("iron", (0, -0.057, 0.224), (0, -0.51, 0.475), 0.023, 7)
    for y in (-0.48, -1.20):
        m.rail("brass", (0, y, 0.287), (0, y, 0.464), 0.017, 7)
    # Faces at +/- 44 mm. Leave space for two instances of the same lettering.
    m.slab("iron", 0, -0.84, -0.293, 0.088, 1.24, 0.586)
    for z in (-0.289, 0.261):
        m.slab("brass", 0, -0.84, z, 0.1, 1.26, 0.028)
    if not level:
        for y in (-0.234, -1.446):
            m.slab("brass", 0, y, -0.272, 0.092, 0.019, 0.544)
        m.rail("brass", (0, -1.541, 0.49), (0, -1.619, 0.49), 0.047)
    return m.finish()


def decal(level):
    """A pair of pinstripes with a lozenge on each end, applied to glass."""
    m = parts.Mesh(level)
    for z in (-0.251, 0.251):
        m.pane("brass", -0.81, 0.81, 0, z - 0.009, z + 0.009)
        for x in (-0.87, 0.87):
            m.quad("brass", (x - 0.044, 0, z), (x, 0, z - 0.031), (x + 0.044, 0, z), (x, 0, z + 0.031))
    return m.finish()


def frame_board(level):
    """Built-up shop joinery. Face at 52 mm, centred on the lintel."""
    m = parts.Mesh(level)
    m.slab("plaster", 0, -0.026, -0.288, 2.74, 0.052, 0.576)
    for z in (-0.31, 0.263):
        m.slab("iron", 0, -0.048, z, 2.86, 0.112, 0.047)
    for x in (-1.37, 1.37):
        m.slab("iron", x, -0.046, -0.267, 0.063, 0.094, 0.534)
    if not level:
        for z in (-0.244, 0.23):
            m.slab("brass", 0, -0.057, z, 2.67, 0.018, 0.014)
        for x in (-1.295, 1.295):
            m.rail("brass", (x, -0.064, 0), (x, -0.075, 0), 0.023)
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
