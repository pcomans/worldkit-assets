"""Reusable storefront joinery. X across, Y into the shop, Z up, metres."""

import math
from functools import lru_cache
from collections import defaultdict
from math import sin, cos, pi


class Mesh:
    def __init__(self, level):
        self.L = level
        self.groups = defaultdict(lambda: ([], []))

    def add(self, role, verts, faces):
        v, f = self.groups[role]
        n = len(v)
        v.extend(verts)
        f.extend(tuple(i + n for i in face) for face in faces)

    def quad(self, role, *points):
        self.add(role, points, [(0, 1, 2, 3)])

    def pane(self, role, a, b, y, z, t):
        self.quad(role, (a, y, z), (b, y, z), (b, y, t), (a, y, t))

    def box(self, role, a, b, y, d, z, t, omit=""):
        # Omit internal faces where two profiles share a joint.
        verts = [(x, v, h) for h in (z, t) for v in (y, d) for x in (a, b)]
        faces = [
            (0, 2, 3, 1),
            (4, 5, 7, 6),
            (0, 1, 5, 4),
            (2, 6, 7, 3),
            (0, 4, 6, 2),
            (1, 3, 7, 5),
        ]
        self.add(role, verts, [f for key, f in zip("btfnlr", faces) if key not in omit])

    def slab(self, role, x, y, z, w, d, h):
        self.box(role, x - w / 2, x + w / 2, y - d / 2, y + d / 2, z, z + h)

    def sweep(self, role, ring, other, ends=True):
        n = len(ring)
        faces = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
        if ends:
            faces += [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
        self.add(role, ring + other, faces)

    def rail(self, role, a, b, r, n=8, end=None):
        # Tapered circular sections between arbitrary endpoints
        d = [v - u for u, v in zip(a, b)]
        h = math.hypot(*d)
        x, y, z = [q / h for q in d]
        w = math.hypot(x, y)
        u = (-y / w, x / w, 0) if w else (1, 0, 0)
        v = (-z * u[1], z * u[0], x * u[1] - y * u[0])

        def ring(p, s):
            return [
                tuple(
                    q + s * (j * cos(2 * pi * i / n) + k * sin(2 * pi * i / n))
                    for q, j, k in zip(p, u, v)
                )
                for i in range(n)
            ]

        self.sweep(role, ring(a, r), ring(b, end if end is not None else r))

    def channel(self, role, points, margin):
        # Counterclockwise profile in Y,Z
        self.sweep(
            role,
            [(margin, y, z) for y, z in points],
            [(1 - margin, y, z) for y, z in points],
        )

    def finish(self):
        return [(role, v, f) for role, (v, f) in self.groups.items() if f]


@lru_cache(maxsize=256)
def ink(body, spacing, resolution, font="OpenSans-SemiBold.ttf"):
    import bpy
    from export_building import lettering

    material = bpy.data.materials.get("Ink") or bpy.data.materials.new("Ink")
    ob = lettering(
        body,
        font=f"~/.worldkit-cache/fonts/{font}",
        material=material,
        height=1,
        depth=1,
        spacing=spacing,
        resolution=resolution,
    )
    mesh = ob.data
    try:
        return [tuple(v.co) for v in mesh.vertices], [
            tuple(p.vertices) for p in mesh.polygons
        ]
    finally:
        bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.meshes.remove(mesh)


def words(m, r, body, tracking, width, height, x, y, z, depth):
    vertices, faces = ink(body, tracking, 3 if not m.L else 1)
    size = min(height, width / (2 * max(a for a, b, c in vertices)))
    m.add(
        r,
        [
            (x + a * size, y - c * depth, z + height / 2 + b * size)
            for a, b, c in vertices
        ],
        faces,
    )


def sign(m, c):
    if m.L < 2:
        words(m, "ink", c["text"], 1.05, c["width"], 0.43, 0, -0.161, -0.215, 0.039)


def profile(m, c):
    if m.L >= 2:
        for role, out, z, t in c.get("flat", []):
            m.pane(role, 0, 1, -out, z, t)
        return
    for i, (role, points) in enumerate(c["sections"]):
        m.channel(role, points, i * 0.0016)


def well(m, r, w, h, d, front=0):
    a, b = -w / 2, w / 2
    m.quad(r, (a, front, 0), (a, d, 0), (a, d, h), (a, front, h))
    m.quad(r, (b, d, 0), (b, front, 0), (b, front, h), (b, d, h))
    m.quad(r, (a, front, 0), (b, front, 0), (b, d, 0), (a, d, 0))
    m.quad(r, (a, d, h), (b, d, h), (b, front, h), (a, front, h))


def light(m, c):
    w, h = c["opening"]
    a, b = -w / 2, w / 2
    l = m.L
    d = c["depth"]
    bar = c["stile"]
    tr = h - c["transom"]
    n = c["lights"]
    if l >= 2:
        y = 0.048 if l == 2 else -0.02
        m.pane("farGlass", a, b, y, 0, h)
        if l == 2:
            m.pane("frame", a - 0.041, a + 0.052, -0.014, 0, h)
            m.pane("frame", b - 0.052, b + 0.041, -0.014, 0, h)
            m.pane("frame", a, b, -0.027, -0.305, 0.016)
            well(m, "frame", w, h, y)
            m.pane("frame", a - 0.03, b + 0.03, -0.05, -0.072, 0.064)
            m.pane("transom", a, b, -0.01, tr, h - 0.03)
            m.pane("frame", a, b, -0.02, tr - 0.035, tr + 0.035)
            for i in range(1, n):
                m.pane(
                    "frame",
                    a + w * i / n - 0.029,
                    a + w * i / n + 0.029,
                    -0.021,
                    0.03,
                    tr - 0.025,
                )
        return
    well(m, "liner", w, h, d)
    m.pane("glazing", a, b, 0.064, 0.056, tr - 0.012)
    m.pane("back", a, b, d, 0, h)
    if not l:
        m.pane("liner", a + 0.012, b - 0.012, d - 0.016, 0.02, tr * 0.308)
        m.box(
            "wood", a + 0.02, b - 0.02, d - 0.085, d - 0.009, tr * 0.3, tr * 0.3 + 0.048
        )
        for i in range(1, n + 1):
            x = a + w * (i - 0.5) / n
            m.slab("liner", x, d - 0.031, tr * 0.331, 0.081, 0.056, tr * 0.672)
    m.pane("transom", a + 0.01, b - 0.01, 0.119, tr - 0.012, h - 0.01)
    for i in range(2):
        x = [a, b][i]
        m.box("frame", x - bar * 0.48, x + bar * 0.52, -0.057, 0.15, -0.014, h + 0.018)
        if not l:
            m.slab("edge", x, -0.062, 0.018, bar * 0.47, 0.016, h - 0.022)
    for z, t in [(0.04, 0.088), (tr, 0.095), (h - 0.024, 0.078)]:
        m.box("frame", a + 0.016, b - 0.016, -0.046, 0.138, z - t / 2, z + t / 2)
        if not l:
            m.box("edge", a + 0.039, b - 0.039, -0.059, -0.036, z - 0.018, z + 0.016)
    # Slender mullions in the transom and on the glass
    k = c["divisions"]
    for i in range(1, k):
        x = a + w * i / k
        m.slab("frame", x, 0.05, tr + 0.025, 0.033, 0.12, h - tr - 0.071)
    for i in range(1, n):
        x = a + w * i / n
        m.slab("frame", x, 0.025, 0.052, 0.054, 0.134, tr - 0.074)
        if not l:
            m.slab("edge", x, -0.044, 0.078, 0.021, 0.016, tr - 0.113)
    m.box("sill", a - 0.065, b + 0.065, -0.146, 0.103, -0.085, 0.013)
    m.box("frame", a - 0.041, b + 0.041, -0.059, 0.013, -0.337, -0.076)
    if not l:
        # Inset panels in the bulkhead, and a bead just under the glass
        for j in range(n):
            x = a + (j + 0.5) * w / n
            m.slab("edge", x, -0.061, -0.305, w / n - 0.078, 0.027, 0.179)
            m.slab("frame", x, -0.079, -0.281, w / n - 0.13, 0.023, 0.132)
        m.box("sill", a - 0.05, b + 0.05, -0.095, 0.017, -0.374, -0.317)
    if not l:
        m.box("frame", a - 0.047, b + 0.047, -0.112, 0.01, -0.124, -0.078)
        m.box("pin", a + 0.046, b - 0.046, -0.061, 0.035, 0.106, 0.123)
        for i in range(c["lamps"]):
            x = w * ((i + 0.5) / c["lamps"] - 0.5)
            m.rail("metal", (x, 0.48, h - 0.01), (x, 0.48, tr - 0.12), 0.013)
            m.rail("lamp", (x, 0.48, tr - 0.10), (x, 0.48, tr - 0.204), 0.051, 12, 0.14)
            m.rail(
                "glow", (x, 0.48, tr - 0.202), (x, 0.48, tr - 0.237), 0.127, 12, 0.109
            )


def entry(m, c):
    w, h = c["opening"]
    a, b = -w / 2, w / 2
    d = c["depth"]
    dw = c["leaf"] / 2
    top = c["head"]
    l = m.L
    if l >= 2:
        m.pane("doorShade", a, b, 0 if l == 2 else -0.015, 0, h)
        if l == 2:
            m.pane("door", -dw, dw, -0.036, 0, top)
            m.pane("doorShade", 0.10 - dw, dw - 0.10, -0.05, 0.36, top - 0.1)
            m.pane("transom", a, b, -0.034, top + 0.1, h - 0.046)
        return
    # Recess with splayed returns, terrazzo threshold and full glazed door
    rear = c.get("room_depth", d + 0.09)
    well(m, "liner", w, h, rear)
    m.pane("back", a, b, rear, 0, h)
    m.box("paving", a - 0.023, b + 0.023, -0.236, d + 0.028, -c["drop"], 0.016)
    m.box("metal", -dw - 0.01, dw + 0.01, d - 0.192, d + 0.019, 0.014, 0.043)
    m.pane("glazing" if "room_depth" in c else "glass", -dw, dw, d, 0.12, top + 0.012)
    for i in (-1, 1):
        x1, x2 = i * (b - 0.032), i * (dw + 0.045)

        def cheek(r, y, z, t):
            A, B = (x1, 0.03 - y), (x2, d - y)
            if i > 0:
                A, B = B, A
            m.quad(r, (*A, z), (*B, z), (*B, t), (*A, t))

        cheek("transom", 0, 0.06, top + 0.04)
        cheek("base", 0.018, 0.012, 0.37)
        if not l:
            for z in [0.34, 0.42, top - 0.058]:
                cheek("edge", 0.037, z, z + 0.035)
        m.slab("frame", i * b, 0.027, -0.01, 0.133, 0.206, h + 0.026)
        m.slab("frame", x2, d - 0.022, 0.009, 0.097, 0.16, top + 0.08)
        m.slab("door", i * (dw - 0.044), d - 0.061, 0.034, 0.096, 0.105, top - 0.012)
        if not l:
            m.slab("edge", i * b, -0.078, 0.04, 0.056, 0.024, h - 0.055)
            m.slab("pin", i * (dw - 0.098), d - 0.084, 0.30, 0.014, 0.031, top - 0.40)
    m.pane("transom", a, b, 0.121, top + 0.025, h)
    if h - top > 1.02:
        m.slab("frame", 0, 0.034, h - 0.51, w - 0.028, 0.125, 0.078)
    m.box("frame", a + 0.017, b - 0.017, -0.051, 0.182, h - 0.067, h + 0.02)
    for i in [-1, 1]:
        m.slab("frame", w * i / 6, 0.042, top + 0.052, 0.04, 0.154, h - top - 0.11)
    m.box("frame", a + 0.01, b - 0.01, -0.071, d + 0.034, top + 0.018, top + 0.111)
    for z, t in [(0.03, 0.32), (top - 0.112, top + 0.027), (1.0, 1.069)]:
        m.box("door", -dw + 0.03, dw - 0.03, d - 0.104, d + 0.007, z, t)
    m.box("metal", -dw + 0.05, dw - 0.05, d - 0.125, d - 0.089, 0.053, 0.194)
    if l == 1:
        m.slab("metal", dw - 0.157, d - 0.144, 0.871, 0.04, 0.071, 0.474)
        m.slab("fascia", 0, d - 0.05, 1.445, 0.401, 0.048, 0.191)
    if not l:
        x = dw - 0.157
        for z in [0.88, 1.34]:
            m.rail("metal", (x, d - 0.194, z), (x, d - 0.012, z), 0.023, 10)
        m.rail("metal", (x, d - 0.18, 0.846), (x, d - 0.18, 1.373), 0.022, 12)
        m.rail(
            "pin",
            (dw - 0.053, d - 0.11, 0.724),
            (dw - 0.053, d - 0.138, 0.724),
            0.029,
            12,
        )
        if c["notice"] == "open":
            m.slab("base", 0, d - 0.067, 1.434, 0.445, 0.033, 0.206)
            m.slab("fascia", 0, d - 0.094, 1.45, 0.411, 0.024, 0.171)
            words(m, "ink", "OPEN", 1.11, 0.316, 0.092, 0, d - 0.113, 1.488, 0.01)
            for i in [-1, 1]:
                m.rail(
                    "pin",
                    (i * 0.176, d - 0.053, 1.632),
                    (0, d - 0.044, 1.816),
                    0.005,
                    6,
                )
        elif c["notice"]:
            m.slab("paper", 0, d - 0.035, 1.351, 0.294, 0.025, 0.383)
            words(m, "black", "HOURS", 1.12, 0.221, 0.046, 0, d - 0.056, 1.633, 0.014)
            for i in range(5):
                for j in [-1, 1]:
                    m.slab(
                        "black",
                        j * 0.058,
                        d - 0.052,
                        1.425 + i * 0.039,
                        0.094,
                        0.014,
                        0.012,
                    )
        m.slab("glow", 0, d * 0.48, top + 0.004, 0.45, 0.113, 0.026)
        # Hinge plates, door closer, pull plate and a small notice
        for z in (0.296, 1.096, 1.91):
            m.slab("metal", -dw + 0.058, d - 0.124, z, 0.066, 0.025, 0.124)
        m.slab("metal", -0.216, d - 0.129, top - 0.116, 0.32, 0.068, 0.088)
        m.slab("brass", dw - 0.153, d - 0.108, 0.886, 0.068, 0.033, 0.425)
        m.slab("paper", -0.313, d - 0.032, 1.177, 0.15, 0.024, 0.203)
        for j in range(5):
            m.slab(
                "black",
                -0.313,
                d - 0.05,
                1.214 + j * 0.031,
                0.117 - 0.008 * (j % 3),
                0.014,
                0.011,
            )
        for j in range(1, 6):
            x = a + w * j / 6
            m.slab("metal", x, d * 0.34 - 0.147, 0.013, 0.009, d * 0.69 + 0.139, 0.01)


def sash(m, c):
    w, h = c["opening"]
    a, b = -w / 2, w / 2
    l = m.L
    d = c["depth"]
    if l >= 2:
        m.pane("upperGlass", a, b, 0 if l == 2 else -0.018, 0, h)
        if l == 2:
            m.pane("trim", a - 0.08, b + 0.08, -0.079, -0.09, 0.038)
            m.pane("trim", a, b, -0.035, h * 0.53 - 0.036, h * 0.53 + 0.036)
        return
    well(m, "trim", w, h, d)
    m.pane("upperGlass", a, b, d, 0, h)
    m.pane("blind", a + 0.048, b - 0.048, d - 0.008, h - 0.321, h - 0.037)
    if not l:
        for i in range(4):
            m.slab(
                "mullion", 0, d - 0.023, h - 0.309 + 0.062 * i, w - 0.113, 0.034, 0.014
            )
    for x in (a, b):
        m.slab("trim", x, 0.033, -0.012, 0.123, 0.19, h + 0.038)
    for z in (0.046, h * 0.535, h - 0.037):
        m.box("trim", a + 0.026, b - 0.026, -0.038, d - 0.012, z - 0.041, z + 0.041)
    m.box("stone", a - 0.111, b + 0.111, -0.156, 0.015, -0.108, 0.017)
    if not l:
        m.box("stone", a - 0.086, b + 0.086, -0.084, 0.014, h + 0.006, h + 0.088)
        m.box(
            "mullion",
            a + 0.06,
            b - 0.06,
            0.052,
            d - 0.015,
            h * 0.535 - 0.063,
            h * 0.535 - 0.03,
        )
        for x in (a + 0.067, b - 0.067):
            m.slab("mullion", x, 0.078, 0.083, 0.022, 0.096, h - 0.155)


# A display is a piece of furniture on a 1.22 m module. Its origin sits on
# the inside sill. Nothing here depends on the reveal width or lot seed.
def display(m, c):
    l = m.L
    if l >= 2:
        if l == 2:
            if c["trade"] == "restaurant":
                m.pane("seat", -0.547, 0.547, 0.022, 0.018, 0.504)
                m.pane("cream", -0.317, 0.317, 0.01, 0.326, 0.415)
                m.pane("black", -0.238, 0.234, 0.036, 0.857, 1.29)
                return
            r = c["distant"]
            for i in range(c["bars"]):
                z = 0.179 + i * 0.319
                m.pane(r, -0.49, 0.49, 0.024, z, z + c["thickness"])
        return
    use = c["trade"]
    alt = c["variant"]
    w = c["width"]
    s = m.slab
    tube = m.rail

    def post(r, x, y, z, t, radius, n=9):
        tube(r, (x, y, z), (x, y, t), radius, n)

    def bottle(x, y, z, h, r, body, label):
        # Turned profile shares rings between the glass, label and cap.
        z -= 0.006

        def circle(t, radius):
            return [
                (x + radius * cos(i * pi / 3), y + radius * sin(i * pi / 3), z + t * h)
                for i in range(6)
            ]

        lower = circle(0, r)
        m.add(body, lower, [(5, 4, 3, 2, 1, 0)])
        for role, t, radius in [
            (body, 0.16, r),
            (label, 0.51, r),
            (body, 0.71, r),
            (body, 0.825, r * 0.41),
            (body, 0.94, r * 0.41),
            ("gold", 1.02, r * 0.456),
        ]:
            upper = circle(t, radius)
            m.sweep(role, lower, upper, False)
            lower = upper
        m.add("gold", lower, [(0, 1, 2, 3, 4, 5)])

    def seat(x, y, z, sign):
        s("wood", x, y, z, 0.303, 0.325, 0.051)
        s("seat", x + sign * 0.14, y, z + 0.025, 0.044, 0.324, 0.374)
        if not l:
            for a in (-0.116, 0.116):
                for b in (-0.114, 0.114):
                    s("wood", x + a, y + b, 0, 0.034, 0.036, z + 0.014)
            s("gold", x + sign * 0.141, y, z + 0.359, 0.056, 0.348, 0.029)

    def board(x, y, z, b, h, ink="cream"):
        s("wood", x, y, z, b, 0.049, h)
        s("black", x, y - 0.027, z + 0.027, b - 0.053, 0.024, h - 0.054)
        if l:
            return
        for i in range(5):
            length = (b - 0.14) * [0.69, 0.56, 0.78, 0.48, 0.63][i]
            s(
                ink,
                x - b / 2 + 0.064 + length / 2,
                y - 0.045,
                z + h * (0.80 - 0.14 * i),
                length,
                0.013,
                0.012,
            )
            s(
                "gold",
                x + b / 2 - 0.08,
                y - 0.049,
                z + h * (0.80 - 0.14 * i),
                0.042,
                0.014,
                0.015,
            )

    def fixture(x, y, z):
        post("brass", x, y, 0, z, 0.035)
        post("brass", x, y, 0.002, 0.033, 0.154)

    def racks(rows, bottom, step):
        for x in (-w * 0.474, w * 0.474):
            s("wood", x, 0.682, 0, 0.042, 0.476, bottom + step * (rows - 1) + 0.08)
        for j in range(rows):
            z = bottom + step * j
            s("wood", 0, 0.683, z - 0.043, w - 0.056, 0.434, 0.051)
            if not l:
                s("gold", 0, 0.459, z - 0.036, w - 0.021, 0.015, 0.021)
                for x in [-0.34, 0, 0.34]:
                    s("paper", x, 0.446, z - 0.053, 0.107, 0.018, 0.045)
            yield j, z

    product = ["item", "cream", "gold", "red", "paper", "leaf", "seat"]
    if use == "checkout":
        s("metal", 0, 0.57, 0.02, w, 0.59, 0.54)
        s("black", 0, 0.57, 0.56, w, 0.56, 0.04)
        s("chrome", -0.28, 0.57, 0.60, 0.068, 0.065, 0.397)
        s("black", -0.28, 0.56, 0.94, 0.431, 0.09, 0.262)
        s("screen", -0.28, 0.508, 0.96, 0.396, 0.026, 0.219)
        for i in range(3):
            s("red", 0.22, 0.59, 0.6 + 0.046 * i, 0.56, 0.37, 0.164)
            if not l:
                for j in range(8):
                    s(
                        "black",
                        0.012 + 0.058 * j,
                        0.401,
                        0.63 + 0.046 * i,
                        0.027,
                        0.011,
                        0.079,
                    )
    elif use == "pickup":
        s("wood", 0, 0.596, 0, w, 0.66, 0.55)
        s("chrome", 0, 0.582, 0.55, w + 0.013, 0.71, 0.053)
        for i in [-1, 1]:
            s("metal", 0.276 * i, 0.615, 0.6, 0.09, 0.093, 0.516)
            s("black", 0.276 * i, 0.588, 0.89, 0.456, 0.109, 0.341)
            s("screen", 0.276 * i, 0.523, 0.914, 0.407, 0.023, 0.292)
            if not l:
                for j in range(3):
                    s(
                        "paper",
                        0.276 * i,
                        0.509,
                        0.98 + j * 0.077,
                        0.312 - j * 0.05,
                        0.012,
                        0.02,
                    )
                s("gold", 0.276 * i, 0.348, 0.61, 0.19, 0.16, 0.21)
                s("paper", 0.276 * i, 0.348, 0.82, 0.186, 0.077, 0.043)
    elif use in ("pizza", "thai", "indian", "bubble_tea"):
        s("wood", 0, 0.59, 0, w, 0.61, 0.53)
        s("counter", 0, 0.59, 0.53, w + 0.016, 0.65, 0.05)
        if use == "bubble_tea":
            for i in range(4):
                x = (i - 1.5) * 0.255
                post("black", x, 0.74, 0.58, 0.65, 0.111)
                post(product[i], x, 0.74, 0.65, 1.09, 0.101)
                post("chrome", x, 0.74, 1.09, 1.13, 0.112)
                tube("cream", (x, 0.41, 0.58), (x, 0.41, 0.79), 0.061, 12, 0.082)
                post("item", x, 0.41, 0.79, 0.807, 0.085)
                tube("red", (x, 0.41, 0.79), (x + 0.041, 0.41, 0.91), 0.013)
                if not l:
                    for j in range(5):
                        a = (j - 2) * 0.46
                        post(
                            "black",
                            x + 0.063 * sin(a),
                            0.41 - 0.063 * cos(a),
                            0.591,
                            0.616,
                            0.014,
                        )
        elif use == "pizza":
            s("black", 0, 0.696, 0.58, 1.07, 0.398, 0.68)
            for h in [0.61, 0.92]:
                s("chrome", 0, 0.493, h, 1.049, 0.061, 0.286)
                s("black", -0.06, 0.454, h + 0.065, 0.811, 0.036, 0.139)
                s("orange", -0.06, 0.433, h + 0.076, 0.78, 0.021, 0.047)
                s("metal", -0.06, 0.394, h + 0.219, 0.771, 0.069, 0.033)
                post("red", 0.44, 0.449, h + 0.121, h + 0.167, 0.034)
            for j in range(5):
                s("cream", -0.241, 0.334, 0.58 + j * 0.041, 0.48, 0.216, 0.037)
        else:
            for i in range(3):
                x = (i - 1) * 0.35
                if use == "indian":
                    post("brass", x, 0.59, 0.58, 0.65, 0.098)
                    tube("orange", (x, 0.59, 0.65), (x, 0.59, 0.84), 0.101, 12, 0.153)
                    post("gold", x, 0.59, 0.84, 0.861, 0.162)
                    tube("brass", (x, 0.59, 0.861), (x, 0.59, 0.939), 0.15, 12, 0.035)
                    post("black", x, 0.59, 0.939, 0.978, 0.03)
                else:
                    for j in range(4):
                        tube(
                            "ceramic",
                            (x, 0.57, 0.58 + j * 0.054),
                            (x, 0.57, 0.69 + j * 0.054),
                            0.075,
                            12,
                            0.142,
                        )
                    post("green", x, 0.57, 0.832, 0.857, 0.122)
                    for j in range(3):
                        tube(
                            "leaf",
                            (x, 0.57, 0.85),
                            (x + 0.07 * (j - 1), 0.56, 1.01 - 0.04 * abs(j - 1)),
                            0.012,
                            7,
                            0.038,
                        )
            for i in range(6):
                bottle((i - 2.5) * 0.163, 0.86, 0.58, 0.54, 0.052, "green", "paper")
    elif use == "restaurant" or (use == "cafe" and alt):
        if l:
            s("gold", 0.026, 0.485, 0.402, 0.077, 0.091, 0.211)
        if alt or not l:
            if alt:
                board(-0.017, 0.83, 0.836, 0.666, 0.622)
            else:
                for i in (-1, 1):
                    s("brass", 0.334 * i, 0.86, 0.81, 0.353, 0.059, 0.55)
                    s("green", 0.334 * i, 0.824, 0.837, 0.305, 0.022, 0.491)
                    for j in range(3):
                        s(
                            "cream",
                            0.334 * i,
                            0.806,
                            0.961 + j * 0.06,
                            0.176 - 0.041 * j,
                            0.023,
                            0.013,
                        )
        # Timber banquette, cloth, individual place settings and a bottle
        s("seat", 0, 0.807, 0.009, w, 0.17, 0.523)
        s("wood", 0, 0.808, 0.504, w + 0.008, 0.209, 0.04)
        fixture(0, 0.514, 0.34)
        s("wood", 0, 0.515, 0.339, 0.612, 0.48, 0.058)
        s("cream", 0, 0.503, 0.383, 0.628, 0.502, 0.034)
        for i in [-1, 1]:
            seat(0.44 * i, 0.51, 0.103, i)
            if not l:
                post("paper", i * 0.183, 0.472, 0.414, 0.437, 0.098, 12)
                tube(
                    "glass",
                    (0.206 * i, 0.637, 0.415),
                    (0.206 * i, 0.637, 0.545),
                    0.029,
                    8,
                    0.044,
                )
                post("brass", 0.206 * i, 0.637, 0.531, 0.548, 0.046, 8)
        if not l:
            bottle(0, 0.60, 0.412, 0.321, 0.042, "green", "cream")
            post("gold", -0.034, 0.358, 0.414, 0.523, 0.038)
            for j in range(5):
                tube(
                    "leaf",
                    (-0.034, 0.358, 0.50),
                    (-0.035 + 0.039 * (j - 2), 0.358, 0.677 - 0.028 * abs(2 - j)),
                    0.008,
                    5,
                    0.019,
                )
            post("red", -0.034, 0.358, 0.63, 0.695, 0.042)
    elif use == "cafe":
        s("wood", 0, 0.57, 0, w, 0.55, 0.59)
        s("cream", 0, 0.568, 0.581, w + 0.017, 0.601, 0.047)
        s("chrome", -0.179, 0.55, 0.637, 0.705, 0.347, 0.102)
        s("red", -0.18, 0.55, 0.728, 0.678, 0.322, 0.269)
        s("chrome", -0.178, 0.55, 0.949, 0.697, 0.329, 0.058)
        s("black", -0.18, 0.388, 0.753, 0.54, 0.041, 0.114)
        board(0.23, 0.863, 0.954, 0.695, 0.506)
        post("black", 0.351, 0.45, 0.609, 0.85, 0.101)
        tube("metal", (0.351, 0.45, 0.829), (0.351, 0.45, 1.053), 0.049, 8, 0.13)
        post("black", 0.351, 0.45, 1.039, 1.066, 0.14)
        if not l:
            for i in range(4):
                x = -0.407 + i * 0.15
                post("cream", x, 0.514, 1.003, 1.085, 0.052)
                post("gold", x, 0.514, 1.068, 1.087, 0.058)
                tube("chrome", (x, 0.368, 0.80), (x, 0.301, 0.80), 0.023, 9)
            for j in range(5):
                tube(
                    "paper",
                    (0.214, 0.325, 0.627 + 0.037 * j),
                    (0.214, 0.325, 0.72 + 0.037 * j),
                    0.044,
                    8,
                    0.056,
                )
    elif use == "bar" and alt:
        board(-0.18, 0.781, 0.604, 0.752, 0.858)
        if not l:
            for j in range(3):
                z = 0.532 + 0.323 * j
                s("wood", 0.374, 0.725, z, 0.387, 0.284, 0.048)
                for i in [0, 1]:
                    bottle(
                        0.296 + 0.147 * i,
                        0.68,
                        z + 0.044,
                        0.244,
                        0.052,
                        "green" if i else "item",
                        "gold",
                    )
        s("wood", 0, 0.514, 0.321, w, 0.512, 0.073)
        fixture(0, 0.48, 0.34)
        for i in (-1, 1):
            post("seat", i * 0.314, 0.271, 0.095, 0.182, 0.143, 12)
            post("brass", i * 0.314, 0.271, 0, 0.109, 0.03)
            if not l:
                bottle(0.328 * i, 0.476, 0.39, 0.283, 0.039, "green", "gold")
                tube(
                    "cream",
                    (0.214 * i, 0.493, 0.389),
                    (0.214 * i, 0.493, 0.553),
                    0.037,
                    9,
                    0.053,
                )
    elif use == "bar":
        for j, z in racks(c["rows"], 0.44, 0.375):
            if l:
                for i in range(5):
                    s(
                        product[(i + j + alt) % 7],
                        (i - 2) * 0.2,
                        0.59,
                        z,
                        0.139,
                        0.112,
                        0.253,
                    )
            else:
                for i in range(8):
                    code = (j * 3 + i * 5 + alt) % 7
                    bottle(
                        (i - 3.5) * 0.13,
                        0.598,
                        z,
                        0.248 + 0.026 * (code % 4),
                        0.041 + 0.006 * (code % 3),
                        ["green", "red", "wood", "black", "green", "gold", "item"][
                            code
                        ],
                        ["paper", "gold", "cream"][code % 3],
                    )
        s("wood", 0, 0.378, 0.296, w, 0.345, 0.078)
        s("brass", 0, 0.206, 0.345, w - 0.041, 0.019, 0.026)
        for i in [-1, 1]:
            post("seat", i * 0.319, 0.245, 0.087, 0.152, 0.141, 12)
            post("chrome", i * 0.319, 0.245, 0, 0.101, 0.029)
    elif use == "grocery" and alt:
        for j, z in racks(3, 0.19, 0.355):
            if l:
                s("gold", 0, 0.547, z, 0.99, 0.211, 0.253)
            else:
                for i in range(7):
                    r = ["green", "gold", "red"][(j + i // 3) % 3]
                    bottle((i - 3) * 0.15, 0.593, z, 0.283, 0.058, r, "cream")
    elif use == "grocery":
        # Three rising trays. Keep a row of hand-written price cards on the lip.
        for j in range(c["rows"]):
            y = 0.315 + j * 0.237
            z = 0.126 + 0.307 * j
            s("wood", 0, y, 0, w, 0.229, z)
            s("gold", 0, y - 0.109, z - 0.056, w - 0.014, 0.027, 0.046)
            for i in range(3):
                r = ["red", "leaf", "orange", "gold", "green", "item"][
                    (i + 2 * j + alt * 3) % 6
                ]
                x = (i - 1) * 0.381
                if l:
                    s(r, x, y, z - 0.02, 0.34, 0.183, 0.146)
                else:
                    for k in range(5):
                        xx = x + 0.119 * ((k % 3) - 1) + 0.055 * (k >= 3)
                        yy = y - 0.035 + 0.078 * (k >= 3)
                        zz = (
                            z
                            + 0.039
                            + 0.085 * (k >= 3)
                            + 0.009 * (k % 2)
                            + 0.007 * (i % 2)
                        )
                        tube(
                            r,
                            (xx, yy, zz - 0.065),
                            (xx, yy, zz + 0.009),
                            0.041,
                            7,
                            0.076,
                        )
                        tube(
                            r,
                            (xx, yy, zz + 0.004),
                            (xx, yy, zz + 0.071),
                            0.075,
                            7,
                            0.036,
                        )
                    s("paper", x, y - 0.136, z - 0.1, 0.126, 0.03, 0.092)
                    s("black", x, y - 0.156, z - 0.059, 0.078, 0.014, 0.021)
        if not l:
            for x in [-0.584, 0.584]:
                s("wood", x, 0.612, -0.009, 0.033, 0.637, 0.91)
    elif use == "clothing":
        if alt:
            for x in [-0.52, 0.52]:
                post("brass", x, 0.571, 0, 1.53, 0.019)
            tube("brass", (-0.551, 0.571, 1.51), (0.551, 0.571, 1.51), 0.025)
            for i in range(7):
                x = (i - 3) * 0.132
                r = product[(i + 2) % 7]
                s(
                    r,
                    x,
                    0.573,
                    0.342 + 0.127 * (i % 3),
                    0.102,
                    0.449,
                    0.923 - 0.132 * (i % 3),
                )
                if not l:
                    for side in [-1, 1]:
                        tube(
                            r,
                            (x, 0.571, 1.324),
                            (x, 0.57 + 0.234 * side, 1.196),
                            0.053,
                            7,
                            0.069,
                        )
                    post("brass", x, 0.571, 1.306, 1.509, 0.011)
        else:
            # Two turned dress forms on stands
            for i in [-1, 1]:
                x = 0.285 * i
                fixture(x, 0.54, 0.62)
                r = "item" if i > 0 else "garment"

                def form(t, a):
                    return [
                        (
                            x + a * cos(2 * pi * k / 12),
                            0.535 + 0.58 * a * sin(2 * pi * k / 12),
                            t,
                        )
                        for k in range(12)
                    ]

                profile = [
                    (0.27 if i > 0 else 0.475, 0.244),
                    (0.826, 0.124),
                    (1.064, 0.191),
                    (1.213, 0.222),
                    (1.302, 0.072),
                ]
                for j in range(len(profile) - 1):
                    m.sweep(r, form(*profile[j]), form(*profile[j + 1]), False)
                last = form(*profile[-1])
                m.add(r, last, [tuple(range(len(last)))])
                post("wood", x, 0.535, 1.296, 1.426, 0.06)
                if not l:
                    post("gold", x, 0.535, 1.397, 1.448, 0.042)
                    m.sweep("brass", form(0.804, 0.141), form(0.862, 0.142))
                    for a in [-1, 1]:
                        tube(
                            r,
                            (x + 0.159 * a, 0.535, 1.173),
                            (x + 0.237 * a, 0.535, 1.01),
                            0.065,
                            9,
                            0.052,
                        )
    elif use == "bank" and alt:
        s("wood", 0, 0.538, 0, 1.018, 0.395, 0.361)
        s("counter", 0, 0.552, 0.324, w, 0.566, 0.089)
        s("chrome", -0.12, 0.589, 0.408, 0.058, 0.068, 0.228)
        s("black", -0.12, 0.611, 0.54, 0.536, 0.076, 0.312)
        s("metal", -0.12, 0.57, 0.563, 0.483, 0.035, 0.261)
        if not l:
            s("cream", 0.261, 0.395, 0.404, 0.267, 0.188, 0.071)
            s("accent", 0.261, 0.39, 0.467, 0.268, 0.19, 0.019)
            for i in range(8):
                s("metal", 0, 0.883, 1.027 + 0.066 * i, 1.126, 0.112, 0.031)
    elif use == "bank":
        s("counter", 0, 0.626, 0.012, w, 0.534, 1.474)
        s("accent", 0, 0.357, 1.153, w + 0.006, 0.22, 0.291)
        s("chrome", 0, 0.325, 0.16, 0.88, 0.134, 0.949)
        s("black", -0.093, 0.255, 0.691, 0.54, 0.047, 0.342)
        s("screen", -0.095, 0.225, 0.735, 0.436, 0.026, 0.247)
        s("black", 0, 0.243, 0.314, 0.363, 0.035, 0.078)
        s("metal", 0, 0.277, 0.537, 0.732, 0.234, 0.069)
        if not l:
            words(m, "paper", "ATM", 1.17, 0.468, 0.157, 0, 0.231, 1.221, 0.019)
            s("leaf", 0.29, 0.229, 0.846, 0.127, 0.062, 0.041)
            s("gold", 0.29, 0.228, 0.753, 0.115, 0.064, 0.029)
            for j in range(3):
                for x in [-0.317, 0.129]:
                    s("paper", x, 0.199, 0.767 + j * 0.08, 0.029, 0.041, 0.043)
    elif use == "hairdresser":
        s("gold", 0, 0.804, 0.564, 0.882, 0.103, 0.942)
        s("mirror", 0, 0.75, 0.604, 0.80, 0.034, 0.858)
        s("wood", 0, 0.721, 0.511, w, 0.334, 0.072)
        fixture(0, 0.39, 0.236)
        s("seat", 0, 0.388, 0.227, 0.471, 0.383, 0.107)
        s("seat", 0, 0.25, 0.298, 0.48, 0.13, 0.474)
        post("chrome", 0, 0.259, 0.756, 0.881, 0.026)
        s("seat", 0, 0.255, 0.836, 0.264, 0.143, 0.152)
        if not l:
            for i in [-1, 1]:
                for j in range(5):
                    tube(
                        "glow",
                        (i * 0.43, 0.761, 0.687 + j * 0.18),
                        (i * 0.43, 0.684, 0.687 + j * 0.18),
                        0.032,
                        10,
                    )
                s("metal", i * 0.264, 0.382, 0.331, 0.039, 0.059, 0.227)
                s("black", i * 0.265, 0.39, 0.513, 0.068, 0.272, 0.044)
                bottle(0.306 * i, 0.643, 0.577, 0.198, 0.042, "red", "gold")
    elif use == "laundry":
        for j in range(c["rows"]):
            z = 0.025 + 0.743 * j
            s("metal", 0, 0.599, z, w, 0.617, 0.73)
            for i in [-1, 1]:
                x = 0.295 * i
                s("paper", x, 0.284, z + 0.018, 0.563, 0.059, 0.678)
                s("chrome", x, 0.247, z + 0.552, 0.528, 0.043, 0.117)
                tube("black", (x, 0.259, z + 0.286), (x, 0.199, z + 0.286), 0.244, 16)
                tube("metal", (x, 0.202, z + 0.286), (x, 0.168, z + 0.286), 0.216, 16)
                tube("glass", (x, 0.169, z + 0.286), (x, 0.139, z + 0.286), 0.178, 16)
                if not l:
                    tube(
                        "black",
                        (x + 0.138, 0.244, z + 0.611),
                        (x + 0.138, 0.197, z + 0.611),
                        0.045,
                        10,
                    )
                    s("accent", x - 0.12, 0.216, z + 0.569, 0.189, 0.023, 0.075)
                    s("green", x, 0.217, z + 0.597, 0.026, 0.025, 0.034)
                    s("cream", x + 0.204, 0.168, z + 0.261, 0.068, 0.063, 0.113)
    elif use == "bakery" and alt:
        # Stacked iced cakes behind a low service counter
        s("wood", 0, 0.58, 0.01, w, 0.536, 0.443)
        s("paper", 0, 0.578, 0.426, w + 0.009, 0.566, 0.056)
        for i in [-1, 1]:
            x = 0.275 * i
            post("chrome", x, 0.553, 0.47, 0.617, 0.057)
            post("paper", x, 0.553, 0.607, 0.638, 0.241, 14)
            post("gold", x, 0.553, 0.625, 0.811, 0.205, 14)
            post("cream", x, 0.553, 0.786, 0.837, 0.213, 14)
            if i == 1:
                post("red", x, 0.553, 0.833, 0.982, 0.146, 14)
                post("cream", x, 0.553, 0.952, 1.008, 0.159, 14)
            if not l:
                for k in range(8):
                    r = 0.167 if i < 0 else 0.118
                    h = 0.834 if i < 0 else 1.003
                    post(
                        "red",
                        x + r * cos(k * pi / 4),
                        0.553 + r * sin(k * pi / 4),
                        h,
                        h + 0.041,
                        0.025,
                        6,
                    )
        board(-0.18, 0.837, 0.885, 0.691, 0.577)
    elif use == "bakery":
        for j, z in racks(c["rows"], 0.141, 0.332):
            if l:
                s("gold", 0, 0.57, z + 0.006, w * 0.8, 0.171, 0.112)
            elif j == c["rows"] - 1:
                for i in range(9):
                    x = (i - 4) * 0.108
                    tube(
                        "gold",
                        (x, 0.56, z),
                        (x * 1.06, 0.666, z + 0.453 - 0.042 * (i % 3)),
                        0.065,
                        8,
                        0.045,
                    )
                    for k in range(3):
                        tube(
                            "cream",
                            (x - 0.02, 0.527 + 0.023 * k, z + 0.141 + 0.073 * k),
                            (x + 0.038, 0.535 + 0.021 * k, z + 0.17 + 0.073 * k),
                            0.009,
                            5,
                        )
                s("wood", 0, 0.475, z, 0.979, 0.047, 0.126)
            else:
                for i in range(4):
                    x = (i - 1.5) * 0.267
                    tube(
                        "gold" if (i + j + alt) % 3 else "orange",
                        (x, 0.724, z + 0.077),
                        (x, 0.503, z + 0.078),
                        0.117,
                        10,
                        0.09,
                    )
                    for k in [-1, 0, 1]:
                        tube(
                            "cream",
                            (x - 0.05, 0.571 + 0.064 * k, z + 0.16),
                            (x + 0.052, 0.54 + 0.064 * k, z + 0.16),
                            0.009,
                            6,
                        )
    elif use == "gym":
        if alt:
            for i in [-1, 1]:
                s("chrome", i * 0.418, 0.61, 0, 0.051, 0.144, 1.16)
            for j in range(3):
                z = 0.257 + 0.37 * j
                s("black", 0, 0.526, z, w, 0.25, 0.055)
                for x in [-0.34, 0, 0.34]:
                    tube(
                        "chrome",
                        (x - 0.096, 0.512, z + 0.143),
                        (x + 0.096, 0.512, z + 0.143),
                        0.021,
                        6,
                    )
                    for i in [-1, 1]:
                        tube(
                            "seat",
                            (x + i * 0.082, 0.512, z + 0.143),
                            (x + i * 0.143, 0.512, z + 0.143),
                            0.087,
                            8,
                        )
        else:
            s("black", 0, 0.51, 0.04, 1.109, 0.568, 0.12)
            s("chrome", 0, 0.225, 0.037, 1.155, 0.077, 0.124)
            for y in [0.235, 0.749]:
                tube("metal", (0.455, y, 0.102), (0.287, y, 0.986), 0.048, 7)
                tube("black", (0.313, y, 0.81), (-0.177, y, 0.819), 0.034, 8)
            s("black", 0.306, 0.49, 0.937, 0.214, 0.657, 0.16)
            s("metal", 0, 0.552, 0.023, 1.153, 0.547, 0.061)
            s("seat", 0.306, 0.481, 1.061, 0.193, 0.647, 0.065)
            if not l:
                for y in (0.235, 0.749):
                    tube("red", (-0.214, y, 0.819), (-0.064, y, 0.815), 0.036, 8)
                s("paper", 0, 0.183, 0.064, 0.321, 0.016, 0.057)
            s("red", 0.313, 0.153, 0.968, 0.123, 0.021, 0.069)
    else:
        # Retail stock, with different box rhythms for prescriptions and dry goods
        med = use == "pharmacy"
        for j, z in racks(c["rows"], 0.134, 0.334):
            count = (8 if med else 6) if not l else 4
            for i in range(count):
                k = (i * i + j + alt * 3 + i * j) % 7
                r = ("paper" if i % 3 else "cream") if med else product[k]
                x = (i - (count - 1) / 2) * (w - 0.138) / count
                h = 0.146 + 0.018 * k
                b = (w - 0.167) / count
                s(r, x, 0.617, z, b, 0.239, h)
                if not l:
                    s(
                        ("accent" if i % 2 else "leaf") if med else "gold",
                        x,
                        0.494,
                        z + 0.042,
                        b * 0.93,
                        0.022,
                        0.048,
                    )
                    s("ink", x, 0.496, z + h - 0.044, b * 0.72, 0.018, 0.014)


def awning(m, c):
    w = c["width"]
    d = c["depth"]
    h = c["fall"]
    turn = c["skirt"]
    stripes = c["stripes"]
    hood = c["hood"]
    l = m.L
    if l == 3 and not stripes:
        m.pane("cloth", -w / 2, w / 2, -d, -h - turn, -h)
        m.quad(
            "cloth",
            (-w / 2, -d, -h),
            (w / 2, -d, -h),
            (w / 2, -0.018, 0),
            (-w / 2, -0.018, 0),
        )
        return
    n = 3 if l == 3 else c["panels"] if stripes or l == 0 else 1

    def path(t):
        if hood:
            return (-0.078 - (d - 0.078) * sin(t * pi / 2), -h * (1 - cos(t * pi / 2)))
        return (-0.078 - (d - 0.078) * t, -h * t)

    segments = (6 if not l else 3) if hood else 1
    dense = c["scallops"] and not l
    for j in range(n):
        role = "stripe" if stripes and j % 2 else "cloth"
        a, b = w * (j / n - 0.5), w * ((j + 1) / n - 0.5)
        for i in range(segments):
            y0, z0 = path(i / segments)
            y1, z1 = path((i + 1) / segments)
            m.quad(role, (a, y1, z1), (b, y1, z1), (b, y0, z0), (a, y0, z0))
            if l < 2:
                m.quad(
                    role,
                    (a, y0, z0 - 0.022),
                    (b, y0, z0 - 0.022),
                    (b, y1, z1 - 0.022),
                    (a, y1, z1 - 0.022),
                )
            if j == 0 or j == n - 1:
                for x in [-w / 2, w / 2] if n == 1 else ([a] if j == 0 else [b]):
                    A = [
                        (x, y1, -h - 0.028),
                        (x, y0, -h - 0.028),
                        (x, y0, z0),
                        (x, y1, z1),
                    ]
                    m.quad("cloth", *(A if x > 0 else A[::-1]))
        # Cloth valance with bound hem
        steps = 6 if dense else 1

        def point(i):
            return (
                a + (b - a) * i / steps,
                -h - turn - (0.066 * sin(pi * i / steps) if dense else 0),
            )

        for i in range(steps):
            x, z = point(i)
            X, Z = point(i + 1)
            m.quad(role, (x, -d, z), (X, -d, Z), (X, -d, -h), (x, -d, -h))
            if l < 2:
                m.quad(
                    role,
                    (X, -d + 0.021, Z),
                    (x, -d + 0.021, z),
                    (x, -d + 0.021, -h - 0.011),
                    (X, -d + 0.021, -h - 0.011),
                )
                m.quad(
                    role, (x, -d + 0.021, z), (X, -d + 0.021, Z), (X, -d, Z), (x, -d, z)
                )
            if not l:
                m.quad(
                    "binding",
                    (x, -d - 0.009, z + 0.012),
                    (X, -d - 0.009, Z + 0.012),
                    (X, -d - 0.009, Z + 0.032),
                    (x, -d - 0.009, z + 0.032),
                )
        if not l and not stripes and j > 0:
            m.rail(
                "binding",
                (a, -d + 0.015, -h - 0.013),
                (a, -d + 0.015, -h - turn + 0.014),
                0.008,
                5,
            )
    if l < 2:
        for i in [-1, 1]:
            x = i * (w / 2 - 0.007)
            pts = [
                (x, -d, -h),
                (x, -d + 0.021, -h - 0.022),
                (x, -d + 0.021, -h - turn),
                (x, -d, -h - turn),
            ]
            m.quad("cloth", *(pts if i < 0 else pts[::-1]))
        m.box("frame", -w / 2 + 0.012, w / 2 - 0.012, -0.126, 0.015, -0.086, 0.007)
        m.rail(
            "metal",
            (-w / 2 + 0.014, -d + 0.041, -h - 0.04),
            (w / 2 - 0.014, -d + 0.041, -h - 0.04),
            0.024,
            6,
        )
        for i in [-1, 1]:
            x = i * (w / 2 - 0.05)
            m.rail(
                "frame", (x, -0.023, -h - 0.113), (x, -d + 0.04, -h - 0.043), 0.021, 6
            )
            if not l:
                m.rail(
                    "metal",
                    (x, -0.082, -h - 0.39),
                    (x, -d * 0.81, -h - 0.061),
                    0.012,
                    6,
                )
                m.slab("frame", x, -0.065, -h - 0.426, 0.072, 0.126, 0.108)


def shutter(m, c):
    l = m.L
    w, h = c["size"]
    a, b = -w / 2, w / 2
    if l >= 2:
        if c["type"] == "roller":
            m.pane("shutter", a, b, -0.159, h * 0.5, h)
        return
    if c["type"] == "roller":
        m.box("frame", a - 0.027, b + 0.027, -0.221, -0.016, h - 0.138, h + 0.039)
        m.box("shutter", a, b, -0.152, -0.09, h * 0.5, h - 0.095)
        for x in (a, b):
            m.slab("frame", x, -0.119, 0.03, 0.062, 0.141, h - 0.076)
        m.box(
            "black",
            a + 0.017,
            b - 0.017,
            -0.168,
            -0.103,
            h * 0.5 - 0.043,
            h * 0.5 + 0.02,
        )
        if not l:
            for i in range(1, int((h * 0.5 - 0.138) / 0.063)):
                z = h * 0.5 + i * 0.063
                m.box("metal", a + 0.025, b - 0.025, -0.16, -0.134, z, z + 0.013)
    elif not l:
        # folding security grille, stacked at one jamb
        for x in (a, a + 0.289):
            m.slab("black", x, -0.113, 0.042, 0.026, 0.064, h - 0.052)
        count = round(h / 0.17)
        for j in range(count - 1):
            z = 0.061 + j * (h - 0.08) / count
            for i in [-1, 1]:
                m.rail(
                    "frame",
                    (a + (0.289 if i > 0 else 0), -0.106 + i * 0.017, z),
                    (
                        a + (0.289 if i < 0 else 0),
                        -0.106 + i * 0.017,
                        z + (h - 0.08) * 2 / count,
                    ),
                    0.012,
                    6,
                )
        m.box("black", a - 0.031, b + 0.031, -0.151, -0.037, h - 0.038, h + 0.028)


def neck(m, c):
    if m.L > 1:
        return
    r = c["radius"]
    points = [
        (0, -0.143, 0),
        (0, -0.365, 0),
        (0, -0.443, 0.054),
        (0, -0.526, 0.123),
        (0, -0.62, 0.132),
        (0, -0.697, 0.077),
        (0, -0.715, -0.027),
    ]
    if m.L:
        points = points[::2]
    for a, b in zip(points, points[1:]):
        m.rail("black", a, b, 0.017, 6)
    m.rail("frame", (0, -0.147, 0), (0, -0.235, 0), 0.074, 10)
    m.rail("black", (0, -0.716, 0.005), (0, -0.716, -0.082), 0.053, 9, 0.064)
    m.rail("lamp", (0, -0.716, -0.075), (0, -0.716, -0.184), 0.064, 12, r)
    m.rail("glow", (0, -0.716, -0.181), (0, -0.716, -0.205), r * 0.93, 12, r * 0.81)


def blade(m, c):
    if m.L >= 2:
        return
    r = c["radius"]
    y = -c["arm"] * 0.62
    m.rail("frame", (0, y, 0), (0, -0.124, 0), 0.031, 8)
    m.rail("black", (0, -0.08, 0.36), (0, -c["arm"], 0.36), 0.025, 8)
    m.slab("frame", 0, -0.126, -0.084, 0.118, 0.24, 0.56)
    for i in [-1, 1]:
        m.slab("black", 0, y + i * 0.129, 0.224, 0.029, 0.03, 0.139)
    m.rail("frame", (-0.073, y, 0), (0.073, y, 0), r, 12 if m.L else 24)
    for i in [-1, 1]:
        if m.L:
            continue
        m.rail("pin", (i * 0.072, y, 0), (i * 0.082, y, 0), r - 0.015, 24)
        m.rail("fascia", (i * 0.081, y, 0), (i * 0.096, y, 0), r - 0.034, 24)
        if m.L:
            continue

        # Pictograms, constructed as pieces of the projecting sign
        def line(a, b, c, d, size=0.014):
            m.rail("ink", (i * 0.107, y + a * i, b), (i * 0.107, y + c * i, d), size, 7)

        def ring(a, b, rad):
            for j in range(14):
                k = pi / 7 * j
                line(
                    a + rad * cos(k),
                    b + rad * sin(k),
                    a + rad * cos(k + pi / 7),
                    b + rad * sin(k + pi / 7),
                    0.012,
                )

        t = c["trade"]
        if t == "bar":
            line(-0.123, 0.103, 0.123, 0.103)
            line(-0.123, 0.103, 0, -0.018)
            line(0.123, 0.103, 0, -0.018)
            line(0, -0.018, 0, -0.138)
            line(-0.069, -0.138, 0.069, -0.138)
        elif t == "clothing":
            line(-0.162, -0.073, 0.162, -0.073)
            line(-0.162, -0.073, 0, 0.021)
            line(0.162, -0.073, 0, 0.021)
            line(0, 0.021, 0, 0.067)
            line(0, 0.067, 0.047, 0.11)
            line(0.047, 0.11, 0, 0.148)
            line(0, 0.148, -0.044, 0.12)
        elif t == "pharmacy":
            line(-0.128, 0, 0.128, 0, 0.049)
            line(0, -0.128, 0, 0.128, 0.048)
        elif t == "hairdresser":
            for j in [-1, 1]:
                ring(0.064 * j, -0.091, 0.046)
                line(0.035 * j, -0.058, -0.101 * j, 0.148)
        elif t == "bank":
            line(-0.15, 0.069, 0.15, 0.069)
            line(-0.15, 0.069, 0, 0.139)
            line(0, 0.139, 0.15, 0.069)
            for j in range(-1, 2):
                line(j * 0.085, 0.041, j * 0.085, -0.083, 0.02)
            line(-0.145, -0.119, 0.145, -0.119)
        elif t == "laundry":
            ring(0, -0.038, 0.106)
            line(-0.078, 0.012, 0.058, -0.079)
            line(-0.135, 0.105, 0.135, 0.105)
        elif t == "gym":
            line(-0.15, 0, 0.15, 0, 0.024)
            for j in [-1, 1]:
                line(j * 0.093, -0.1, j * 0.093, 0.1, 0.028)
                line(j * 0.147, -0.063, j * 0.147, 0.063, 0.022)
        elif t == "cafe":
            line(-0.127, -0.12, 0.127, -0.12)
            line(-0.106, 0.038, 0.074, 0.038)
            line(-0.106, 0.038, -0.077, -0.078)
            line(0.074, 0.038, 0.047, -0.078)
            line(-0.077, -0.078, 0.047, -0.078)
            ring(0.103, -0.003, 0.04)
            for j in [-1, 1]:
                line(j * 0.044 - 0.025, 0.082, j * 0.044, 0.152, 0.01)
        elif t == "restaurant":
            for j in [-1, 1]:
                line(0.062 * j, -0.147, 0.062 * j, 0.084)
            for j in range(3):
                line(-0.095 + j * 0.033, 0.047, -0.095 + j * 0.033, 0.143, 0.01)
            line(-0.095, 0.047, -0.029, 0.047)
            line(0.077, 0.017, 0.077, 0.144, 0.03)
        elif t == "bakery":
            line(0, -0.167, 0, 0.14)
            for j in range(3):
                for k in [-1, 1]:
                    line(0, -0.072 + 0.057 * j, 0.082 * k, -0.014 + 0.057 * j, 0.019)
        else:
            line(-0.106, -0.116, 0.106, -0.116)
            for j in [-1, 1]:
                line(0.106 * j, -0.116, 0.132 * j, 0.045)
            line(-0.132, 0.045, 0.132, 0.045)
            line(-0.064, 0.045, -0.032, 0.126)
            line(-0.032, 0.126, 0.032, 0.126)
            line(0.032, 0.126, 0.064, 0.045)


def planter(m, c):
    if m.L >= 2:
        return
    y = -0.358
    r = c["radius"]
    h = c["height"]
    m.rail("pot", (0, y, -0.08), (0, y, h), r * 0.718, 12, r)
    m.rail("ceramic", (0, y, h - 0.091), (0, y, h - 0.012), r * 1.038, 12, r * 1.066)
    m.rail("earth", (0, y, h - 0.005), (0, y, h + 0.014), r * 0.91, 12)
    # Pointed sword leaves with a crease and returning underside
    for i in range(c["leaves"] if not m.L else 8):
        a = i * 2.4
        u, v = cos(a), sin(a)
        k = (i * 19 % 29) / 29
        tip = 0.238 - 0.159 * k
        top = h + 0.312 + k * 0.49

        def pt(d, b, z):
            return (u * d - v * b, y + v * d + u * b, z)

        p = pt(0.044, 0, h)
        q = pt(tip, 0, top)
        L = pt(0.068 + k * 0.03, -0.041, h + 0.242)
        R = pt(0.068 + k * 0.03, 0.041, h + 0.242)
        mid = pt(0.103 + k * 0.03, 0, h + 0.221)
        m.add(
            ["leaf", "green", "sage"][i % 3],
            [p, L, R, mid, q],
            [(0, 3, 1), (3, 4, 1), (0, 2, 3), (3, 2, 4), (0, 1, 2), (2, 1, 4)],
        )


def menu(m, c):
    if m.L > 1:
        return
    w = c["width"]
    # Wall display with wood frame and a tiny peaked rain cap
    m.slab("brass", 0, -0.114, -0.192, 0.039, 0.045, 0.204)
    m.slab("wood", 0, -0.134, 0.0, w, 0.171, 0.779)
    m.slab("brass", 0, -0.193, 0.024, w - 0.04, 0.092, 0.73)
    m.slab("black", 0, -0.239, 0.042, w - 0.064, 0.036, 0.699)
    m.slab("frame", 0, -0.172, 0.759, w + 0.055, 0.315, 0.048)
    if m.L:
        return
    words(m, "cream", "MENU", 1.1, 0.286, 0.067, 0, -0.268, 0.595, 0.013)
    for i in range(8):
        x = -w * 0.342
        length = (w - 0.242) * [0.74, 0.64, 0.83, 0.91, 0.75, 0.93, 0.62, 0.78][i]
        z = 0.521 - i * 0.057
        m.slab("cream", x + length / 2, -0.261, z, length, 0.012, 0.012)
        m.slab("gold", -x - 0.021, -0.261, z, 0.052, 0.013, 0.013)
    m.slab("gold", 0, -0.263, 0.565, w - 0.151, 0.014, 0.011)


def pier(m, c):
    if m.L > 1:
        return
    w, h = c["width"], c["height"]
    m.slab("pier", 0, -0.053, -0.241, w, 0.129, h + 0.244)
    m.slab("sill", 0, -0.072, h - 0.153, w + 0.07, 0.186, 0.144)
    m.slab("pier", 0, -0.081, -0.235, w + 0.042, 0.197, 0.664)
    if not m.L:
        m.slab("edge", 0, -0.104, 0.41, w + 0.053, 0.201, 0.047)
        m.slab("sill", 0, -0.112, h - 0.087, w + 0.095, 0.158, 0.053)
        for i in [-1, 0, 1]:
            m.slab("edge", i * w * 0.26, -0.117, 0.529, 0.018, 0.038, h - 0.717)


def step(m, c):
    if m.L < 3:
        w = c["width"] / 2
        m.box("paving", -w, w, -c["depth"], -0.19, -c["height"], 0)
        if not m.L:
            m.box(
                "metal",
                -w + 0.034,
                w - 0.034,
                -c["depth"] + 0.025,
                -c["depth"] + 0.055,
                -0.011,
                0.007,
            )


MAKERS = {
    "profile": profile,
    "light": light,
    "entry": entry,
    "sash": sash,
    "sign": sign,
    "display": display,
    "awning": awning,
    "neck": neck,
    "shutter": shutter,
    "blade": blade,
    "planter": planter,
    "pier": pier,
    "menu": menu,
    "step": step,
}


def make(name, config, level):
    """Build a part in its local frame. Its catalogue key never determines its geometry."""
    m = Mesh(level)
    MAKERS[config["kind"]](m, config)
    return m.finish()
