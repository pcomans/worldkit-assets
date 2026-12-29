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


def marquee(level):
    """Box awning with a rolled top, welt and translucent-looking diffuser."""
    m = parts.Mesh(level)
    m.box("cloth", -1.2475, 1.2475, -0.873, 0., -0.26, 0., "n")
    m.box("binding", -1.248, 1.248, -0.884, -0.848, -0.247, -0.211)
    if level < 2:
        m.slab("glow", 0., -0.675, -0.274, 2.21, 0.13, 0.019)
        for x in (-1.12, 1.12):
            m.rail("iron", (x, -0.806, -0.252), (x, -0.008, -0.52), 0.02)
        if not level:
            m.rail("iron", (-1.248, -0.866, -0.019), (1.248, -0.866, -0.019), 0.025)
    return m.finish()


def backdrop(level, kind):
    """A layer at the back of a glazed well, behind the moveable display."""
    m = parts.Mesh(level)
    def panel(paint, x, z, w, h, y=1.048):
        m.pane(paint, x - w/2, x + w/2, y, z, z+h)

    def shelf(z):
        m.slab("oak", 0, 1.017, z-0.046, 2.48, 0.122, 0.046)
        if not level:
            m.slab("glow", 0, 1.003, z-0.059, 2.286, 0.029, 0.014)

    panel({"Cafe":"oak", "Dining":"wine", "Studio":"plaster", "Shop":"indigo"}[kind],
          0, 0, 2.54, 2.27, 1.068)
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
                    panel("oak", x, 1.12 + (3-k)*0.05, 0.405, 0.047, 1.026-k*0.002)
                m.slab("glow", x, 0.976, 1.902, 0.407, 0.088, 0.031)
    elif kind == "Cafe":
        panel("brass", 0, 1.192, 2.23, 0.852)
        panel("iron", 0, 1.219, 2.182, 0.797, 1.039)
        for i in (-1, 0, 1):
            x = i * 0.693
            panel("honey", x, 1.874, 0.293, 0.057, 1.032)
            for j in range(3 if level else 6):
                w = 0.298 + 0.039 * ((2*i+3*j) % 4)
                z = 1.749 - j * 0.087
                panel("chalk", x-0.271+w/2, z, w, 0.026, 1.026)
                if not level:
                    panel("chalk", x+0.226, z, 0.075, 0.022, 1.026)
        shelf(0.91)
        for k in range(13):
            m.slab("chalk" if k % 3 else "jade", (k-6)*0.174, 1.013, 0.91,
                   0.115, 0.112, 0.134 + (k % 4)*0.023)
    elif kind == "Studio":
        for x in (-0.64, 0.64):
            panel("brass", x, 0.492, 0.868, 1.478)
            panel("silver", x, 0.53, 0.788, 1.395, 1.037)
            panel("glass", x, 0.552, 0.736, 1.328, 1.029)
            for sign in (-1, 1):
                m.slab("glow", x+sign*0.523, 1.013, 0.83, 0.052, 0.068, 0.911)
            if level == 0:
                for j in range(4):
                    m.slab("chalk" if j%2 else "coral", x-0.204+0.107*j,
                           1.009, 0.718, 0.082, 0.071, 0.184+(j%3)*0.049)
        shelf(0.718)
    else:
        for j, z in enumerate((0.84, 1.243, 1.657)):
            shelf(z)
            for k in range(14):
                x = (k-6.5)*0.172
                w = 0.137 if k%3 else 0.112
                height = 0.201+((j*5+k*k)%7)*0.022
                paint = ("chalk","jade","honey","coral","oak")[(k//2+j*3)%5]
                m.slab(paint, x, 1.012, z, w, 0.11, height)
                if level == 0:
                    panel("chalk", x, z+0.077, w*0.62, height*0.30, 0.954)
    return m.finish()
