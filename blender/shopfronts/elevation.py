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
        m.quad("stone", point(i, 0.87, -0.056), point(i + 1, 0.87, -0.056),
               point(i + 1, radius, -0.056), point(i, radius, -0.056))
        if level < 2:
            m.quad("oak", point(i + 1, 0.87, -0.056), point(i, 0.87, -0.056),
                   point(i, 0.87, 0.099), point(i + 1, 0.87, 0.099))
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
                m.rail("leaf" if i % 2 else "sage", (-0.193, -0.06, 0.144),
                       (-0.193 + 0.129 * sin(a), -0.06 + 0.089 * cos(a), 0.28 + 0.097 * (i % 3)), 0.01, 5, 0.042)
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
