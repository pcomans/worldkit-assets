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


def loft_window(level, opened, blind=False):
    """A paired timber sash inside vertical battens. 3.20 m bay, 3.12 m storey."""
    m = parts.Mesh(level)
    # The backing wall behind this insert is cut only for an occupied room.
    for side in (-1, 1):
        m.slab("plaster", side * 1.535, -0.051, 0, 0.13, 0.104, 3.12)
        if level < 2:
            m.slab("chalk", side * 1.535, -0.111, 0, 0.087, 0.023, 3.12)
    # Batten spacing is independent of the spacing of mullions.
    for j in range(-5, 6):
        x = j * 0.263
        spans = [(0.0, 0.57), (2.551, 3.12)] if abs(x) < 1.0 else [(0.0, 3.12)]
        for z, end in spans:
            if level < 2:
                m.slab("plaster", x, -0.016, z, 0.056, 0.034, end - z)
                if not level:
                    m.pane("chalk", x - 0.026, x + 0.005, -0.036, z, end)
            else:
                m.pane("plaster", x - 0.02, x + 0.02, -0.024, z, end)
    if not opened:
        m.pane("glass", -0.842, 0.842, -0.055, 0.661, 2.43)
        for i in (-1, 1):
            x = i * 0.409
            if blind:
                bottom = 1.167 if i == -1 else 1.465
                m.pane("plaster", x - 0.377, x + 0.377, -0.065, bottom, 2.371)
                if level < 2:
                    m.slab("iron", x, -0.071, bottom, 0.754, 0.018, 0.031)
                    if not level:
                        for j in range(1, 10):
                            z = 2.371 - j * 0.121
                            if z > bottom:
                                m.pane("shade", x - 0.376, x + 0.376, -0.067, z, z + 0.018)
            elif level < 2:
                m.pane("shade", x - 0.377, x + 0.377, -0.065, 1.913 if i == 1 else 2.195, 2.371)
    for i in (-1, 1):
        m.slab("chalk", i * 0.899, -0.059, 0.625, 0.142, 0.121, 1.878)
        m.slab("oak", i * 0.815, -0.078, 0.657, 0.061, 0.051, 1.739)
    m.slab("chalk", 0, -0.097, 2.378, 1.995, 0.196, 0.173)
    m.slab("iron", 0, -0.103, 2.546, 2.034, 0.207, 0.027)
    m.slab("plaster", 0, -0.065, 0.48, 1.818, 0.128, 0.133)
    m.slab("chalk", 0, -0.123, 0.57, 2.013, 0.248, 0.124)
    m.slab("chalk", 0, -0.092, 0.664, 0.104, 0.128, 1.746)
    m.slab("chalk", 0, -0.102, 1.512, 1.652, 0.094, 0.073)
    if level < 2:
        for i in (-1, 1):
            m.slab("chalk", i * 0.423, -0.09, 1.568, 0.029, 0.038, 0.844)
        m.slab("chalk", 0, -0.096, 1.967, 1.633, 0.049, 0.029)
        if not level:
            for z in (0.54, 2.414):
                m.slab("slate", 0, -0.132, z, 1.825, 0.041, 0.029)
            for side in (-1, 1):
                m.slab("chalk", side * 0.756, -0.08, 0.371, 0.109, 0.161, 0.157)
    return m.finish()


def loft_vent(level):
    """Battens and a hooded louvre between the window head and the eaves."""
    m = parts.Mesh(level)
    for side in (-1, 1):
        m.slab("plaster", side * 1.535, -0.051, 0, 0.13, 0.104, 1.6)
        if level < 2:
            m.slab("chalk", side * 1.535, -0.111, 0, 0.087, 0.023, 1.6)
    for j in range(-5, 6):
        x = j * 0.263
        if level < 2:
            m.slab("plaster", x, -0.016, 0, 0.056, 0.034, 1.6)
        else:
            m.pane("plaster", x - 0.02, x + 0.02, -0.024, 0, 1.6)
    m.slab("slate", 0, -0.053, 0.454, 1.134, 0.091, 0.536)
    m.slab("chalk", 0, -0.086, 0.392, 1.319, 0.173, 0.073)
    m.slab("chalk", 0, -0.086, 0.982, 1.319, 0.173, 0.073)
    m.slab("iron", 0, -0.106, 1.05, 1.39, 0.214, 0.023)
    for side in (-1, 1):
        m.slab("chalk", side * 0.593, -0.074, 0.45, 0.092, 0.141, 0.55)
    if level < 2:
        for j in range(5):
            m.slab("plaster", 0, -0.126, 0.485 + 0.102 * j, 1.123, 0.087, 0.047)
    return m.finish()


def timber_eave(level):
    """Metal drip edge, wood soffit and rafter tails on a 3.2 m run."""
    m = parts.Mesh(level)
    m.box("plaster", 0, 3.2, -0.522, 0.001, -0.178, -0.062)
    m.box("chalk", 0, 3.2, -0.597, -0.515, -0.201, -0.023)
    m.box("slate", 0, 3.2, -0.627, 0.001, -0.061, 0.0)
    if level < 2:
        m.box("iron", 0, 3.2, -0.632, -0.608, -0.074, -0.024)
        m.box("plaster", 0, 3.2, -0.063, 0.001, -0.259, -0.123)
        for j in range(4):
            x = (j + 0.5) * 0.8
            m.slab("chalk", x, -0.262, -0.34, 0.132, 0.525, 0.192)
            m.slab("plaster", x, -0.163, -0.388, 0.115, 0.283, 0.051)
            if not level:
                m.slab("slate", x, -0.518, -0.293, 0.044, 0.018, 0.052)
    return m.finish()


def timber_gallery(level, end):
    """Repeat between end returns. The balcony is decorative, like a fire escape."""
    m = parts.Mesh(level)
    if end:
        m.slab("oak", 0.062, -0.51, -0.197, 0.124, 1.0, 0.184)
        m.slab("oak", 0.062, -0.503, 0.958, 0.124, 1.0, 0.119)
        m.slab("iron", 0.062, -0.514, 1.071, 0.124, 1.03, 0.042)
        if level < 2:
            for j in range(5):
                m.slab("oak", 0.064, -0.1 - j * 0.179, -0.003, 0.059, 0.065, 0.979)
        return m.finish()
    m.box("shade", 0, 2.4, -1.002, 0.001, -0.171, -0.042)
    m.box("oak", 0, 2.4, -1.046, -0.937, -0.214, 0.014)
    m.box("brass", 0, 2.4, -1.053, -1.011, -0.054, -0.024)
    m.box("oak", 0, 2.4, -0.979, -0.813, 0.083, 0.148)
    m.box("oak", 0, 2.4, -0.995, -0.822, 0.933, 1.035)
    m.box("slate", 0, 2.4, -1.018, -0.803, 1.031, 1.083)
    for side in (0.071, 2.329):
        m.slab("oak", side, -0.902, -0.133, 0.14, 0.163, 1.222)
        m.slab("slate", side, -0.902, 1.063, 0.142, 0.168, 0.078)
        if level < 2:
            m.slab("oak", side, -0.433, -0.302, 0.128, 0.862, 0.158)
            if not level:
                for z in (0.17, 0.793):
                    m.rail("brass", (side, -0.969, z), (side, -1.005, z), 0.018, 6)
    n = 11 if level < 2 else 6
    for j in range(n):
        x = 0.139 + (j + 0.5) * 2.122 / n
        if level == 2:
            m.pane("oak", x - 0.044, x + 0.044, -0.914, 0.119, 0.954)
        else:
            m.slab("oak", x, -0.898, 0.116, 0.061, 0.071, 0.837)
            if not level:
                m.slab("brass", x, -0.935, 0.19, 0.018, 0.013, 0.649)
    if level < 2:
        for j in range(5):
            m.box("oak", 0, 2.4, -0.187 - j * 0.182, -0.01 - j * 0.182, -0.052, 0.0)
    return m.finish()


def garage_bay(level, door):
    """A sectional door or corrugated shutter between shared column tracks."""
    m = parts.Mesh(level)
    for sign in (-1, 1):
        x = sign * 1.643
        m.slab("slate", x, 0.51, 0, 0.114, 1.119, 2.80)
        m.slab("silver", x, 0.032, 0, 0.034, 0.28, 2.799)
    m.slab("shade", 0, 0.541, 0, 3.23, 1.09, 0.031)
    m.slab("shade", 0, 0.541, 2.719, 3.23, 1.09, 0.081)
    m.slab("iron", 0, 0.094, 2.557, 3.347, 0.244, 0.183)
    m.slab("silver", 0, 0.027, 2.617, 3.383, 0.247, 0.137)
    if door != "sectional":
        # A rolled shutter leaves the unit deep enough to see the workbench.
        # A low safety chain keeps the display behind the line of collision.
        lifted = door == "lift"
        foot = 2.095 if lifted else 0.031
        m.slab("slate", 0, 0.141, foot, 3.211, 0.122, 2.559 - foot)
        rows = (4 if lifted else 23) if not level else (2 if lifted else 10)
        step = (2.552 - foot) / rows
        for j in range(rows):
            z = foot + step * j
            m.slab("silver", 0, 0.077, z + 0.013, 3.197, 0.026, step - 0.019)
            if not level:
                m.pane("iron", -1.588, 1.588, 0.061, z + 0.009, z + 0.017)
        m.slab("iron", 0, 0.054, foot, 3.215, 0.123, 0.067)
        m.slab("silver", 0, -0.014, foot + 0.023, 3.177, 0.028, 0.031)
        if lifted:
            m.slab("glow", 0, 0.758, 2.591, 2.117, 0.079, 0.052)
            for sign in (-1, 1):
                x = 1.389 * sign
                m.slab("iron", x, 0.064, 0.026, 0.281, 0.23, 0.093)
                m.rail("honey", (x, 0.063, 0.116), (x, 0.063, 0.891), 0.082)
                for z in (0.441, 0.712):
                    m.rail("slate", (x, 0.063, z), (x, 0.063, z + 0.104), 0.087)

            def point(j):
                return (1.39 * j / 8, 0.058, 0.541 + 0.193 * (j / 8) ** 2)

            for j in range(-8, 8):
                m.rail("honey" if j % 2 else "iron", point(j), point(j + 1), 0.017, 5)
        else:
            for x in (-1.01, 1.01):
                m.slab("iron", x, 0.024, 0.361, 0.321, 0.113, 0.07)
                m.slab("silver", x, -0.044, 0.38, 0.271, 0.036, 0.037)
            m.slab("slate", 0, 0.018, 0.048, 0.081, 0.134, 0.204)
            m.slab("brass", 0, -0.054, 0.072, 0.093, 0.067, 0.081)
        return m.finish()

    for j in range(5):
        z = 0.031 + j * 0.509
        glazed = j in (2, 3)
        m.slab("iron", 0, 0.106, z, 3.21, 0.126, 0.055)
        m.slab("silver", 0, 0.102, z + 0.009, 3.19, 0.142, 0.021)
        if glazed:
            m.pane("glazing", -1.591, 1.591, 0.108, z + 0.051, z + 0.509)
        else:
            m.slab("slate", 0, 0.144, z + 0.052, 3.207, 0.084, 0.457)
        for i in range(4):
            x = (i - 1.5) * 0.793
            if not glazed:
                m.slab("silver", x, 0.097, z + 0.118, 0.677, 0.055, 0.317)
                if not level:
                    m.pane("slate", x - 0.298, x + 0.298, 0.067, z + 0.151, z + 0.389)
            if i < 3:
                m.slab("iron", x + 0.397, 0.118, z + 0.048, 0.051, 0.144, 0.461)
            if not level and j != 4:
                m.slab("silver", x + 0.309, 0.046, z + 0.454, 0.053, 0.054, 0.104)
    m.slab("iron", 0, 0.02, 0.674, 0.351, 0.082, 0.079)
    m.slab("silver", 0, -0.042, 0.697, 0.276, 0.109, 0.035)
    m.slab("glow", 0, 0.76, 2.604, 2.767, 0.087, 0.044)
    return m.finish()


def ticket_canopy(level):
    """Stepped metal theatre marquee. The broad front leaves room for type."""
    m = parts.Mesh(level)

    def tier(paint, width, reach, z, height):
        # Rounded leading shoulders return into the sides of the canopy.
        a = width * 0.5
        arc = [
            (a - 0.248 + 0.248 * sin(i * pi / 8), -reach + 0.248 - 0.248 * cos(i * pi / 8)) for i in range(5)
        ]
        ring = arc + [(a, 0), (-a, 0)] + [(-x, y) for x, y in reversed(arc)]
        m.sweep(paint, [(x, y, z) for x, y in ring], [(x, y, z + height) for x, y in ring])

    tier("shade", 3.932, 1.478, 0.011, 0.072)
    tier("wine", 4.0, 1.53, 0.079, 0.089)
    tier("indigo", 3.902, 1.443, 0.168, 0.464)
    tier("wine", 4.0, 1.531, 0.631, 0.086)
    if level < 2:
        tier("brass", 3.987, 1.537, 0.075, 0.037)
        tier("brass", 3.993, 1.534, 0.688, 0.038)
        for i in range(-11, 12):
            m.rail("glow", (0.149 * i, -1.541, 0.143), (0.149 * i, -1.566, 0.143), 0.023, 6)
        for i in (-1, 0, 1):
            m.slab("glow", i * 1.149, -0.785, 0.0, 0.611, 0.091, 0.011)
        if not level:
            for sign in (-1, 1):
                for i in range(7):
                    m.slab("glow", sign * 1.973, -0.194 - i * 0.159, 0.117, 0.05, 0.044, 0.041)
                for i, h in enumerate((0.258, 0.338, 0.418, 0.498)):
                    m.slab("brass", sign * 1.955, -0.739, h, 0.021, 0.791 - i * 0.11, 0.024)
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
        {
            "Cafe": "oak",
            "Dining": "wine",
            "Lunch": "plaster",
            "Studio": "plaster",
            "Study": "plaster",
            "Shop": "umber",
            "Slats": "shade",
            "Drapes": "shade",
            "Hearth": "plaster",
            "Cellar": "shade",
            "Atelier": "plaster",
            "Gallery": "plaster",
            "Workshop": "oak",
            "Kitchen": "silver",
            "Stage": "iron",
        }[kind],
        0,
        0,
        2.54,
        2.27,
        1.068,
    )
    if kind == "Slats":
        # A quiet break between focal pieces, with grazing light on wood.
        for j in range(10 if level else 19):
            x = -1.177 + j * (0.261 if level else 0.13)
            panel("soffit", x, 0, 0.092 if level else 0.048, 2.264)
        panel("plaster", 0, 0.118, 2.38, 0.66, 1.035)
        m.slab("brass", 0, 1.017, 0.776, 2.4, 0.072, 0.031)
        m.slab("glow", 0, 1.027, 2.119, 2.352, 0.059, 0.025)
    elif kind == "Drapes":
        for i in range(13):
            x = (i - 6) * 0.187
            panel("plaster" if i % 2 else "chalk", x, 0.14, 0.183, 2.04, 1.043 - (i % 2) * 0.014)
            if not level:
                panel("peach", x - 0.075, 0.14, 0.025, 2.04, 1.019)
        m.slab("brass", 0, 1.017, 2.138, 2.51, 0.122, 0.044)
        m.slab("oak", 0, 1.027, 0.076, 2.443, 0.126, 0.051)
    elif kind == "Hearth":
        panel("slate", 0, 0.031, 2.51, 0.75)
        panel("chalk", 0, 0.782, 2.51, 1.453)
        panel("silver", 0, 1.095, 2.51, 0.637, 1.031)
        m.slab("oak", 0, 1.021, 0.796, 2.50, 0.111, 0.102)
        m.slab("glow", 0, 1.001, 1.758, 2.41, 0.071, 0.033)
        for i, x in enumerate((-0.917, -0.31, 0.31, 0.917)):
            panel("jade" if i % 2 else "slate", x, 1.838, 0.56, 0.377, 1.028)
            if not level:
                panel("brass", x + 0.195, 1.888, 0.101, 0.025, 1.021)
                for j in range(3):
                    y = 0.947 + j * 0.041
                    panel("plaster", x, y, 0.416, 0.037, 1.024)
                    panel("iron", x, y, 0.302, 0.011, 1.016)
    elif kind == "Cellar":
        panel("shade", 0, 0, 2.53, 2.21)
        for i, z in enumerate((0.722, 1.222, 1.723)):
            shelf(z)
            for j in range(12):
                x = (j - 5.5) * 0.199
                c = ("green", "ochre", "wine", "jade")[(i * 2 + j // 3) % 4]
                if (i + j * 7) % 11 == 0:
                    continue
                h = 0.227 + (j % 3) * 0.046
                panel(c, x, z, 0.121, h, 1.025)
                panel(c, x, z + h, 0.047, 0.103, 1.026)
                if not level:
                    panel("plaster" if j % 2 else "peach", x, z + h * 0.26, 0.106, h * 0.439, 1.021)
                    panel("honey", x, z + h + 0.074, 0.051, 0.025, 1.018)
    elif kind == "Atelier":
        # A rail of clothes behind the mannequins. The gap in the rail
        # exposes the warmly lit fitting-room wall behind the window.
        panel("oak", 0, 0.0, 2.54, 0.19)
        for x in (-1.10, 1.10):
            m.slab("brass", x, 1.00, 0.18, 0.024, 0.04, 1.87)
        m.slab("brass", 0, 1.017, 1.88, 2.32, 0.054, 0.035)
        for i in range(9):
            x = (i - 4) * 0.212 + (-0.12 if i < 4 else 0.12)
            c = ("shade", "wine", "rust", "peach", "chalk", "chalk", "indigo", "jade", "indigo")[i]
            bottom = 0.51 + ((i * 3) % 5) * 0.123
            panel("iron", x, 1.74, 0.017, 0.15, 1.025)
            m.quad(
                c,
                (x - 0.105, 1.014, bottom),
                (x + 0.093, 1.014, bottom),
                (x + 0.075, 1.014, 1.725),
                (x - 0.034, 1.014, 1.785),
            )
            if not level:
                panel("shade", x + 0.076, bottom + 0.023, 0.014, 1.635 - bottom, 1.009)
                panel("oak", x, 1.719, 0.194, 0.023, 1.01)
        shelf(2.057)
    elif kind == "Gallery":
        # Quiet plaster recess with vertical oak fluting, a pooled light,
        # and an asymmetric, framed abstract print.
        for i in range(7 if not level else 4):
            panel("oak", -1.195 + i * (0.077 if not level else 0.142), 0, 0.047 if not level else 0.081, 2.27)
        panel("brass", 0.48, 0.705, 0.852, 1.217)
        panel("chalk", 0.48, 0.732, 0.79, 1.163, 1.038)
        panel("green", 0.48, 0.805, 0.641, 0.451, 1.028)
        m.rail("ochre", (0.58, 1.023, 1.5), (0.58, 1.017, 1.5), 0.198, 10 if level else 22)
        if not level:
            m.rail("honey", (0.356, 1.013, 1.505), (0.356, 1.007, 1.505), 0.116, 16)
            panel("slate", 0.346, 0.975, 0.069, 0.464, 0.995)
        m.slab("glow", 0.48, 1.009, 2.003, 0.574, 0.062, 0.026)
    elif kind == "Workshop":
        panel("slate", 0, 0.794, 2.48, 1.27)
        for i in range(7 if not level else 4):
            panel("iron", 0, 0.897 + i * (0.171 if not level else 0.311), 2.48, 0.025, 1.037)
        panel("wine", 0, 0, 2.48, 0.82)
        for i in range(3):
            x = i * 0.818 - 0.818
            panel("iron", x, 0.05, 0.775, 0.693, 1.037)
            for k in range(3):
                panel("slate", x, 0.064 + k * 0.227, 0.755, 0.204, 1.029)
                panel("silver", x, 0.207 + k * 0.227, 0.40, 0.021, 1.021)
        shelf(0.845)
        for i in range(7):
            x = -0.94 + i * 0.146
            h = 0.595 - i * 0.043
            panel("silver", x, 1.82 - h, 0.052, h, 1.028)
            panel("rust" if i % 3 else "honey", x, 1.82 - h, 0.072, h * 0.35, 1.020)
            if not level:
                panel("silver", x, 1.776, 0.124, 0.057, 1.016)
        panel("oak", 0.795, 1.077, 0.491, 0.313, 1.019)
        panel("brass", 0.795, 1.217, 0.426, 0.037, 1.011)
        m.slab("glow", 0, 1.009, 2.023, 1.91, 0.05, 0.035)
    elif kind == "Kitchen":
        panel("chalk", 0, 0.72, 2.53, 1.33)
        for i in range(7):
            panel("plaster", 0, 0.76 + i * 0.187, 2.53, 0.014, 1.042)
            if not level:
                for j in range(-3, 3):
                    panel("plaster", (j + 0.5 * (i % 2)) * 0.378, 0.76 + i * 0.187, 0.01, 0.186, 1.042)
        shelf(0.94)
        m.slab("silver", 0, 1.009, 1.944, 2.41, 0.055, 0.029)
        for i in range(5):
            x = (i - 2) * 0.395
            z = 1.41 + (i % 3) * 0.08
            panel("iron", x, z, 0.044, 1.956 - z, 1.016)
            m.rail(
                "ochre" if i % 2 else "shade",
                (x, 1.03, z),
                (x, 0.997, z),
                0.162 - i * 0.011,
                8 if level else 14,
            )
            if not level:
                m.rail("oak" if i % 2 else "iron", (x, 0.996, z), (x, 0.99, z), 0.128 - i * 0.011, 14)
        m.slab("slate", 0, 1.012, 2.06, 2.5, 0.096, 0.102)
        m.slab("glow", 0, 1.001, 2.044, 2.31, 0.037, 0.016)
    elif kind == "Stage":
        # Heavy curtain folds on both sides of a lit alcove.
        panel("shade", 0, 0, 2.48, 2.211)
        for sign in (-1, 1):
            for i in range(7 if not level else 4):
                x = sign * (1.25 - i * (0.096 if not level else 0.181))
                m.quad(
                    "wine" if i % 2 else "rust",
                    (x - 0.058, 1.023, 0),
                    (x + 0.058, 1.023, 0),
                    (x * 0.81 + 0.071, 1.023, 2.22),
                    (x * 0.81 - 0.071, 1.023, 2.22),
                )
            panel("brass", sign * 0.878, 0.965, 0.641, 0.065, 1.012)
            m.slab("glow", sign * 0.425, 1.012, 1.331, 0.055, 0.06, 0.357)
        m.slab("brass", 0, 1.009, 2.106, 2.54, 0.05, 0.052)
    elif kind == "Lunch":
        # A framed ink landscape, above a washable wood dado.
        panel("walnut", 0, 0, 2.54, 0.771)
        m.slab("umber", 0, 1.032, 0.759, 2.54, 0.059, 0.056)
        panel("umber", 0, 1.103, 1.766, 0.796)
        panel("chalk", 0, 1.133, 1.706, 0.736, 1.04)
        panel("peach", 0, 1.202, 1.552, 0.593, 1.036)
        if not level:
            m.rail("parchment", (0.343, 1.034, 1.607), (0.343, 1.03, 1.607), 0.135, 18)
        for i, (color, heights) in enumerate(
            [
                ("sage", [0.32, 0.47, 0.33, 0.284, 0.29, 0.34, 0.287, 0.43, 0.378]),
                ("moss", [0.311, 0.275, 0.226, 0.279, 0.189, 0.14, 0.16, 0.224, 0.309]),
                ("jade", [0.083, 0.16, 0.115, 0.07, 0.114, 0.096, 0.139, 0.159, 0.163]),
            ]
        ):
            y = 1.026 - i * 0.005
            for j, (a, b) in enumerate(zip(heights, heights[1:])):
                x = -0.776 + 0.194 * j
                m.quad(
                    color, (x, y, 1.202), (x + 0.194, y, 1.202), (x + 0.194, y, 1.202 + b), (x, y, 1.202 + a)
                )
    elif kind == "Dining":
        # A rhythm of wood wainscot, framed prints and brass picture lights.
        panel("oak", 0, 0, 2.54, 0.79)
        m.slab("brass", 0, 1.031, 0.775, 2.53, 0.052, 0.021)
        for i, x in enumerate((-0.752, 0, 0.752)):
            panel("brass", x, 1.04, 0.56, 0.796)
            panel("chalk", x, 1.06, 0.52, 0.756, 1.043)
            panel(("jade", "indigo", "moss")[i], x, 1.116, 0.41, 0.644, 1.038)
            if level == 0:
                cx = x + (i - 1) * 0.058
                high = 1.575 - i * 0.041
                m.rail(
                    ("peach", "honey", "coral")[i],
                    (cx, 1.035, high),
                    (cx, 1.030, high),
                    0.106 + 0.036 * (i == 1),
                    16,
                )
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
    elif kind == "Study":
        # Shallow shelving beside a pair of framed sheets and a library light.
        panel("oak", 0, 0, 2.518, 0.747)
        panel("brass", 0, 0.733, 2.503, 0.028, 1.028)
        panel("shade", -0.666, 0.778, 1.103, 1.432, 1.04)
        for row in range(4):
            z = 0.8 + 0.337 * row
            m.slab("oak", -0.666, 1.005, z, 1.088, 0.097, 0.047)
            n = 5 if level else 9
            for j in range(n):
                x = -1.164 + (0.5 + j) * 0.988 / n
                h = 0.204 + (j % 3) * 0.024
                panel(
                    ("wine", "indigo", "jade", "oak")[(j // 3 + row) % 4], x, z + 0.047, 0.895 / n, h, 0.991
                )
                if not level:
                    panel("parchment", x, z + h - 0.024, 0.072, 0.028, 0.982)
        for x, h in ((0.273, 1.061), (0.841, 1.288)):
            panel("brass", x, h, 0.508, 0.701, 1.036)
            panel("shade", x, h + 0.024, 0.463, 0.656, 1.022)
            panel("parchment", x, h + 0.068, 0.371, 0.565, 1.013)
            panel("plaster", x, h + 0.241, 0.279, 0.292, 1.003)
        m.slab("brass", 0.51, 1.01, 2.087, 0.935, 0.085, 0.07)
        m.slab("glow", 0.51, 1.006, 2.045, 0.84, 0.076, 0.045)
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
    elif kind == "Shop":
        # Separate bays of boxed stock and small hanging packs. Leave room
        # above the counter and for a little of the wall between categories.
        panel("walnut", 0, 0, 2.54, 0.702)
        shelf(0.749)
        for j, x in enumerate((-0.831, 0.016, 0.844)):
            for row in range(3):
                if j == 2 and row == 2:
                    continue
                bottom = 0.85 + row * 0.395 + 0.04 * (j == 1)
                m.slab("walnut", x, 1.01, bottom - 0.031, 0.765, 0.111, 0.031)
                count = (3, 4, 2)[(2 * row + j) % 3]
                for k in range(count):
                    if j == 0 and row == 2 and k == count - 1:
                        continue
                    size = 0.706 / count
                    u = x + (k - (count - 1) * 0.5) * size
                    paint = ("chalk", "peach", "moss", "slate", "rust")[(row + 2 * j + k // 3) % 5]
                    h = 0.179 + 0.048 * ((j + 2 * row + k // 2) % 3)
                    m.slab(paint, u, 1.011, bottom, size * 0.918, 0.106, h)
                    if not level:
                        panel(
                            "shade" if paint in ("chalk", "peach") else "chalk",
                            u,
                            bottom + h * 0.59,
                            size * 0.57,
                            0.034,
                            0.956,
                        )
                if not level and j != 1:
                    panel("chalk", x + 0.176, bottom - 0.047, 0.097, 0.064, 0.948)
            panel("umber", x, 1.97, 0.763, 0.143)
        for x in (-1.239, -0.406, 0.419, 1.238):
            m.slab("walnut", x, 1.012, 0, 0.041, 0.111, 2.196)
        m.slab("glow", 0, 1.004, 2.137, 2.414, 0.071, 0.029)
    else:
        raise ValueError("Unknown display wall " + kind)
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
