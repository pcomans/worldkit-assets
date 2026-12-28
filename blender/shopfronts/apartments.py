"""Apartment kit. Coordinates in metres. Front faces look toward -Y."""

from math import cos, sin, pi, hypot
from collections import defaultdict


class Mesh:
    def __init__(self, level):
        self.geo = defaultdict(lambda: ([], []))
        self.l = level
        self.transform = None

    def face(self, role, *pts):
        v, f = self.geo[role]
        f.append(tuple(range(len(v), len(v) + len(pts))))
        v.extend([self.transform(*p) for p in pts] if self.transform else pts)

    def rect(self, role, a, b, y, z, top):
        self.face(role, (a, y, z), (b, y, z), (b, y, top), (a, y, top))

    def panel(self, role, poly, y, back, rear=True):
        # Extrude a counterclockwise outline in the XZ plane
        front = [(x, y, z) for x, z in poly]
        far = [(x, back, z) for x, z in poly]
        self.face(role, *front)
        if rear:
            self.face(role, *reversed(far))
        for i in range(len(poly)):
            self.face(role, front[i - 1], far[i - 1], far[i], front[i])

    def box(self, role, x, b, y, back, z, top, rear=True):
        self.panel(role, [(x, z), (b, z), (b, top), (x, top)], y, back, rear)

    def section(self, role, path, a=0, b=1, caps=(True, True)):
        # Section in (Y,Z), counterclockwise seen from the right
        for p, q in zip(path, path[1:] + path[:1]):
            self.face(role, (a, *p), (a, *q), (b, *q), (b, *p))
        for end, x, poly in zip(caps, (a, b), (path[::-1], path)):
            if end:
                self.face(role, *[(x, *p) for p in poly])

    def beam(self, role, p, q, r, t=None):
        # Sloping stock in the XZ plane
        a, y, z = p
        b, _, h = q
        s = 0.5 * r / hypot(b - a, h - z)
        u = (h - z) * s
        v = (a - b) * s
        t = (t or r) / 2
        self.panel(
            role,
            [(a + u, z + v), (b + u, h + v), (b - u, h - v), (a - u, z - v)],
            y - t,
            y + t,
        )

    def reveal(self, role, a, b, h, d, z=0, front=0, arched=False):
        loop = [(a, z), (b, z), (b, h), (a, h)]
        for (x, t), (u, v) in zip(loop, loop[1:] + loop[:1]):
            if arched and t == v == h:
                continue
            self.face(role, (x, front, t), (u, front, v), (u, d, v), (x, d, t))

    def frame(self, role, a, b, y, d, z, h, w):
        for x in (a, b - w):
            self.box(role, x, x + w, y, d, z, h, False)
        for t in (z, h - w):
            self.box(role, a + w, b - w, y, d, t, t + w, False)

    def border(self, role, a, b, y, z, h, w):
        for x in (a, b - w):
            self.rect(role, x, x + w, y, z, h)
        for t in (z, h - w):
            self.rect(role, a + w, b - w, y, t, t + w)


def lights(m, c, a, b, z, h, d, divisions):
    """Sashes; the drawn shade is inside the meeting rail."""
    w = c["stile"]
    r = c["rail"]
    t = z + (h - z) * c["split"]
    shade = c.get("shade", 0)
    if shade:
        s = h - (h - z) * shade
        m.rect("shade", a, b, d, s, h)
        m.rect("glass", a, b, d, z, s)
        if not m.l:
            m.box(
                "hem", a + 0.051, b - 0.051, d - 0.012, d + 0.005, s, s + 0.025, False
            )
            if shade > 0.35:
                for j in range(8):
                    t0 = s + 0.082 + j * 0.076
                    m.rect("hem", a, b, d - 0.008, t0, t0 + 0.008)
    else:
        m.rect("glass", a, b, d, z, h)
    if m.l:
        m.border("frame", a, b, d - 0.022, z, h, w)
        m.rect("frame", a + w, b - w, d - 0.033, t, t + r)
        for x in divisions:
            m.rect("frame", x - w * 0.68, x + w * 0.68, d - 0.045, z, h)
        return
    m.frame("frame", a, b, d - 0.081, d + 0.01, z, h, w)
    for x in divisions:
        m.box(
            "frame",
            x - w * 0.68,
            x + w * 0.68,
            d - 0.088,
            d + 0.009,
            z + w,
            h - w,
            False,
        )
    m.box("frame", a + w - 0.012, b - w + 0.012, d - 0.058, d + 0.01, t, t + r, False)
    for left, right in zip([a] + divisions, divisions + [b]):
        for x in (left + w, right - w - 0.019):
            m.box("frame", x, x + 0.019, d - 0.039, d + 0.01, z + w, h - w, False)
        for j in range(1, c.get("panes", 1)):
            x = left + (right - left) * j / c["panes"]
            m.box(
                "frame", x - 0.012, x + 0.012, d - 0.029, d + 0.009, t + r, h - w, False
            )
        if c.get("grid"):
            mid = (h + t) / 2
            m.box(
                "frame",
                left + w - 0.014,
                right - w + 0.014,
                d - 0.034,
                d + 0.01,
                mid,
                mid + 0.022,
                False,
            )
            m.box(
                "frame",
                (left + right) / 2 - 0.013,
                (left + right) / 2 + 0.013,
                d - 0.029,
                d + 0.009,
                z + w,
                t,
                False,
            )


def window(m, c):
    w, h = c["opening"]
    a = -w / 2
    b = w / 2
    d = c["depth"]
    e = c["ear"]
    if m.l == 3:
        m.rect("distant", a, b, -0.032, 0, h)
        return
    if m.l == 2:
        # The pre-cut rectangular hole can be closed right in the wall plane.
        m.rect("distant", a, b, 0, 0, h)
        m.rect("trim", a - e, b + e, -0.074, -0.078, 0.048)
        if c["posts"]:
            m.rect("frame", -0.063, 0.063, -0.03, 0.049, h)
        return
    m.reveal("wall", a, b, h - c.get("rise", 0), d, arched="rise" in c)
    if c.get("rise"):
        arch(m, c, a, b, h, d)
    lights(m, c, a, b, 0, h - c.get("rise", 0), d, [a + w * u for u in c["posts"]])
    if "bars" in c:
        grille(m, c["bars"])
    under, lip, drip = c["sill"]
    m.box("trim", a - e, b + e, -c["out"], 0.016, -under, lip, False)
    if m.l == 0:
        m.box(
            "trim",
            a - e * 0.62,
            b + e * 0.62,
            -c["out"] * 0.73,
            0.012,
            -drip,
            -under,
            False,
        )
    if c.get("head"):
        level, cap, peak = c["hood"]
        m.box("trim", a - 0.09, b + 0.09, -0.064, 0.016, h + 0.008, h + level, False)
        if not m.l:
            m.box("trim", a - 0.13, b + 0.13, -0.11, 0.011, h + level, h + cap, False)
            m.panel(
                "key",
                [
                    (-0.088, h - 0.055),
                    (0.088, h - 0.055),
                    (0.142, h + peak),
                    (-0.142, h + peak),
                ],
                -0.135,
                -0.032,
            )


def yard(m, c):
    w, h = c["size"]
    a = -w / 2
    b = w / 2
    p = c["pitch"]
    if m.l == 3:
        f = c.get("far_width", 0.83)
        if f:
            m.rect("courtFar", a * f, b * f, -0.045, 0, h + (c["count"] - 1) * p)
        return
    for i in range(c["count"]):
        z = p * i
        if m.l == 2:
            m.rect("courtGlass", a, b, -0.042, z, z + h)
        elif m.l == 1:
            m.rect("courtGlass", a, b, -0.025, z, z + h)
            m.rect("frame", a, b, -0.04, z + 0.85, z + 0.92)
            m.rect("trim", a - 0.05, b + 0.05, -0.06, z - 0.08, z + 0.05)
        else:
            m.rect("courtGlass" if i % 3 else "glass", a, b, -0.012, z, z + h)
            if (i + c["count"]) % 3 == 1:
                m.rect("shade", a + 0.06, b - 0.06, -0.021, z + h - 0.415, z + h - 0.07)
                m.rect("hem", a + 0.06, b - 0.06, -0.028, z + h - 0.435, z + h - 0.415)
            m.frame("frame", a, b, -0.093, 0.01, z, z + h, 0.075)
            m.box(
                "frame", a + 0.066, b - 0.066, -0.079, 0.01, z + 0.85, z + 0.91, False
            )
            m.box(
                "trim", a - 0.075, b + 0.075, -0.155, 0.009, z - 0.087, z + 0.025, False
            )
            m.box(
                "wall", a - 0.045, b + 0.045, -0.066, 0.009, z + h, z + h + 0.084, False
            )


def moulding(m, c):
    if m.l >= 2:
        if c.get("strip") and (m.l == 2 or c["role"] == "cornice"):
            z, h, d = c["strip"]
            m.rect(c["role"], 0, 1, -d, z, h)
        return
    for role, path in c["fine" if not m.l else "coarse"]:
        m.section(role, [tuple(p) for p in path], caps=c.get("ends", [True, True]))


def console(m, c):
    if m.l >= 2:
        return
    for i in range(c["count"]):
        x = (i - (c["count"] - 1) * 0.5) * c["pitch"]
        m.transform = lambda a, b, z: (a + x, b, z)
        bracket(m, c)
    m.transform = None


def bracket(m, c):
    w = c["width"] / 2
    d = c["depth"]
    h = c["drop"]
    if m.l:
        m.box("key", -w, w, -d, 0.01, -h * 0.7, 0, False)
        return
    m.section(
        "key",
        [
            (-d, -0.09),
            (-d * 0.88, -0.16),
            (-d * 0.54, -0.19),
            (-d * 0.38, -h + 0.05),
            (-d * 0.29, -h),
            (0.01, -h),
            (0.01, -0.048),
            (-d, -0.048),
        ],
        -w,
        w,
    )
    m.box("trim", -w - 0.035, w + 0.035, -d - 0.023, 0.018, -0.048, 0.012, False)
    m.box("trim", -w * 0.7, w * 0.7, -d * 0.4, 0.015, -h - 0.035, -h + 0.022, False)


def lobby(m, c):
    w, h = c["opening"]
    a = -w / 2
    b = w / 2
    d = c["depth"]
    if m.l >= 2:
        m.rect("lobbyGlass", a, b, -0.034 if m.l == 3 else 0, 0, h)
        return
    gated = "rise" in c
    if gated:
        arch(m, c, a, b, h, d)
        h -= c["rise"]
        fanlight(m, c)
    m.reveal("stone", a, b, h, d, arched=gated)
    m.rect("door", a, b, d, 0, h)
    portal = c["surround"]
    if portal:
        m.box("stone", a - 0.24, b + 0.24, -0.16, 0.013, h + 0.007, h + 0.23, False)
    for x in (a - 0.2, b):
        m.box("stone", x + 0.006, x + 0.194, -0.107, 0.011, 0, h + 0.007, False)
    if portal:
        m.box("stone", a - 0.31, b + 0.31, -0.236, 0.02, h + 0.23, h + 0.315, False)
    for x in (a + 0.115, 0.09):
        m.rect("lobbyGlass", x, x + b - 0.205, d - 0.018, *c["glazing"])
    if not gated:
        m.rect("lobbyGlass", a + 0.105, b - 0.105, d - 0.02, 2.24, h - 0.09)
    if m.l:
        return
    for x in (a + 0.115, 0.09):
        m.frame(
            "door", x - 0.03, x + b - 0.175, d - 0.059, d - 0.006, 0.48, 2.05, 0.043
        )
        m.frame("door", x, x + b - 0.205, d - 0.051, d - 0.007, 0.16, 0.4, 0.034)
        m.box(
            "brass",
            x - 0.024,
            x + b - 0.181,
            d - 0.028,
            d - 0.005,
            0.023,
            c["kick"],
            False,
        )
    for s in (-1, 1):
        x = s * 0.066
        m.box("brass", x - 0.017, x + 0.017, d - 0.134, d - 0.1, *c["handle"])
        for z in (0.89, 1.205):
            m.box("brass", x - 0.022, x + 0.022, d - 0.112, d + 0.01, z, z + 0.038)
    # Flush mail slot and lock escutcheon
    m.box("brass", a + 0.274, a + 0.571, d - 0.079, d - 0.019, 0.312, 0.383, False)
    m.rect("iron", a + 0.296, a + 0.549, d - 0.086, 0.339, 0.363)
    m.box("brass", 0.03, 0.105, d - 0.056, d + 0.008, 0.706, 0.791, False)
    m.rect("iron", 0.058, 0.079, d - 0.063, 0.73, 0.759)
    m.box("door", -0.012, 0.012, d - 0.026, d + 0.01, 0.02, 2.14, False)
    m.box("door", a, b, d - 0.09, d + 0.01, 2.138, c["entry_head"], False)
    for i in [] if gated else range(-2, 3):
        m.box(
            "door",
            i * 0.28 - 0.015,
            i * 0.28 + 0.015,
            d - 0.052,
            d + 0.01,
            2.234,
            h - 0.09,
            False,
        )
    if portal:
        m.box("stone", a - 0.32, b + 0.32, -0.214, 0.015, h + 0.315, h + 0.37, False)
    for x in (a - 0.2, b):
        m.box("stone", x - 0.045, x + 0.245, -0.159, 0.017, -0.43, 0.39, False)
        m.box("stone", x - 0.034, x + 0.234, -0.138, 0.009, h - 0.15, h - 0.038, False)
    m.box("brass", b + 0.024, b + 0.176, -0.153, -0.095, 1.08, 1.431)
    for i in range(6):
        z = 1.112 + i * 0.034
        m.box("iron", b + 0.04, b + 0.114, -0.163, -0.151, z, z + 0.021)
        m.box("brass", b + 0.132, b + 0.151, -0.174, -0.15, z, z + 0.019)
    for i in range(4):
        m.rect(
            "iron", b + 0.042, b + 0.155, -0.161, 1.339 + i * 0.017, 1.347 + i * 0.017
        )


def step(m, c):
    if m.l < 2:
        m.box(
            "paving",
            -c["width"] / 2,
            c["width"] / 2,
            -c["depth"],
            0.012,
            -c["height"],
            0,
            False,
        )


def lantern(m, c):
    if m.l >= 2:
        return
    w = c["width"] / 2
    m.box("iron", -w * 0.67, w * 0.67, -0.089, 0.01, 0.022, 0.34, False)
    m.box("bulb", -w + 0.008, w - 0.008, -0.249, -0.083, 0.045, 0.32)
    m.box("iron", -w - 0.028, w + 0.028, -0.277, -0.061, 0.32, 0.38)
    m.box("iron", -w - 0.016, w + 0.016, -0.262, -0.072, 0, 0.045)
    if m.l:
        return
    m.box("iron", -w * 0.75, w * 0.75, -0.23, -0.116, 0.38, 0.412)
    for x in (-w, w - 0.018, -0.008):
        m.box("iron", x, x + 0.018, -0.258, -0.237, 0.044, 0.322)
    m.box("iron", -w - 0.005, w + 0.005, -0.254, -0.082, 0.239, 0.264)


def canopy(m, c):
    if m.l >= 2:
        return
    w = c["width"] / 2
    d = c["depth"]
    h = c["height"]
    m.section(
        "canvas", [(-d, 0), (0.012, 0), (0.012, h), (-0.077, h), (-d, 0.158)], -w, w
    )
    m.box("brass", -w - 0.012, w + 0.012, -d - 0.016, -d + 0.006, 0.029, 0.054)
    if not m.l:
        for s in (-1, 1):
            x = s * (w - 0.075)
            m.section(
                "iron",
                [
                    (-d + 0.07, 0.145),
                    (-0.01, h - 0.061),
                    (0.013, h + 0.012),
                    (-d + 0.07, 0.189),
                ],
                x - 0.02,
                x + 0.02,
            )


def shop(m, c):
    w, h = c["opening"]
    a = -w / 2
    b = w / 2
    d = c["depth"]
    r = c["setback"]
    t = c["transom"]
    mid = w * c["offset"]
    trim = "shop"
    if m.l == 3:
        m.rect("display", a, b, -0.03, 0, h)
        return
    if m.l == 2:
        m.rect("display", a, b, 0, 0, h)
        m.rect(trim, a, b, -0.035, 0, 0.32)
        m.rect(trim, a, b, -0.035, t, h)
        return
    m.reveal(trim, a, b, h, d)
    if "gate" in c:
        gate(m, c["gate"])
    m.rect("upperGlass", a, b, d, t, h)
    m.box(trim, a, b, -0.053, d + 0.01, t - 0.029, t + 0.082, False)
    m.box(trim, a, b, -0.042, d + 0.013, h - 0.089, h, False)
    for i in range(c["lights"] + 1):
        x = a + 0.036 + (w - 0.072) * i / c["lights"]
        m.box(
            trim,
            x - 0.032,
            x + 0.032,
            d - 0.073,
            d + 0.008,
            t + 0.082,
            h - 0.089,
            False,
        )
    # Angle the display cases back to the door.
    for s in (-1, 1):
        x = mid + s * 0.716
        u = mid + s * 0.534
        left, right = sorted([x, s * b])
        m.rect("display", left, right, d, 0.355, t)
        m.box(trim, left, right, -0.029, d + 0.009, 0, 0.355, False)
        if not m.l:
            m.box(
                "shopEdge",
                left - 0.009,
                right + 0.009,
                -0.076,
                d + 0.012,
                0.344,
                0.402,
                False,
            )
            m.frame(
                "shopEdge",
                left + 0.092,
                right - 0.092,
                -0.046,
                -0.022,
                0.071,
                0.284,
                0.026,
            )
            if right - left > 1.5:
                f = (left + right) / 2
                m.box(
                    trim,
                    f - 0.031,
                    f + 0.031,
                    d - 0.081,
                    d + 0.009,
                    0.398,
                    t - 0.025,
                    False,
                )
        for f in (s * (b - 0.045), x + s * 0.038):
            m.box(
                trim, f - 0.044, f + 0.044, -0.041, d + 0.012, 0.003, t - 0.029, False
            )
        for role, z0, z1 in [(trim, 0, 0.355), ("display", 0.355, t)]:
            q = [(u, r, z0), (x, d, z0), (x, d, z1), (u, r, z1)]
            m.face(role, *(q if s > 0 else q[::-1]))
    m.face(
        "paving",
        (mid - 0.716, d, 0),
        (mid + 0.716, d, 0),
        (mid + 0.534, r, 0),
        (mid - 0.534, r, 0),
    )
    m.face(
        trim,
        (mid - 0.716, d, t),
        (mid - 0.534, r, t),
        (mid + 0.534, r, t),
        (mid + 0.716, d, t),
    )
    a0 = mid - 0.534
    b0 = mid + 0.534
    m.rect("lobbyGlass", a0, b0, r, 0, t)
    m.frame(trim, a0, b0, r - 0.09, r + 0.009, 0, t, 0.1)
    m.box(trim, a0 + 0.1, b0 - 0.1, r - 0.071, r + 0.01, 0.1, 0.32, False)
    if m.l:
        return
    m.box("shopEdge", a0 + 0.101, b0 - 0.101, r - 0.083, r - 0.065, 0.036, 0.171, False)
    m.box(trim, a0 + 0.094, b0 - 0.094, r - 0.082, r + 0.011, 0.892, 0.963, False)
    m.box("brass", b0 - 0.155, b0 - 0.125, r - 0.182, r - 0.151, 0.845, 1.343)
    for z in (0.868, 1.276):
        m.box("brass", b0 - 0.162, b0 - 0.117, r - 0.162, r + 0.006, z, z + 0.038)
    m.box("shopEdge", a - 0.04, b + 0.04, -0.075, 0.012, t + 0.068, t + 0.102, False)
    m.box("shopEdge", a - 0.04, b + 0.04, -0.069, 0.018, h - 0.064, h + 0.044, False)
    # The little hanging hours plaque
    m.box("canvas", mid - 0.181, mid + 0.181, r - 0.038, r - 0.012, 1.295, 1.53)
    for i in range(3):
        f = 1.339 + 0.057 * i
        m.rect("letter", mid - 0.102, mid + 0.102, r - 0.048, f, f + 0.012)
    for s in (-1, 1):
        m.beam(
            "brass",
            (mid, r - 0.023 - s * 0.002, 1.74),
            (mid + s * 0.135, r - 0.023, 1.522),
            0.009,
        )


def awning(m, c):
    if m.l >= 2:
        return
    w = c["width"] / 2
    d = c["depth"]
    h = c["height"]
    k = c["stripes"] if not m.l else 1
    p = [
        (-d, 0),
        (-d + 0.036, 0),
        (-d + 0.036, 0.134),
        (0.015, h - 0.043),
        (0.015, h),
        (-d, 0.17),
    ]
    for i in range(k):
        a = -w + 2 * w * i / k
        b = -w + 2 * w * (i + 1) / k
        m.section("canvas" if i % 2 == 0 else "stripe", p, a, b, [i == 0, i == k - 1])
    m.box("letter", -w - 0.008, w + 0.008, -d - 0.012, -d + 0.021, 0.017, 0.039)
    if not m.l:
        for a in (-w + 0.047, w - 0.077):
            m.box("iron", a, a + 0.031, -d + 0.018, 0.01, 0.141, 0.175)
            m.section(
                "iron",
                [
                    (-d + 0.072, 0.151),
                    (0.01, h - 0.11),
                    (0.01, h - 0.045),
                    (-d + 0.072, 0.185),
                ],
                a + 0.006,
                a + 0.026,
            )


def garage(m, c):
    w, h = c["opening"]
    a = -w / 2
    b = w / 2
    d = c["depth"]
    if m.l >= 2:
        m.rect("garage", a, b, -0.031 if m.l == 3 else 0, 0, h)
        return
    m.reveal("stone", a, b, h, d)
    m.rect("garage", a, b, d, 0, h)
    if m.l >= 2:
        return
    m.box("stone", a - 0.116, b + 0.116, -0.088, 0.014, h + 0.008, h + 0.16, False)
    for i in range(c["rows"]):
        z = i * h / c["rows"]
        m.rect("flash", a, b, d - 0.015, z, z + 0.022)
        for j in range(c["cols"]):
            x = a + j * w / c["cols"]
            u = x + w / c["cols"]
            if not m.l:
                m.frame(
                    "garage",
                    x + 0.058,
                    u - 0.058,
                    d - 0.052,
                    d + 0.015,
                    z + 0.053,
                    z + h / c["rows"] - 0.053,
                    0.034,
                )
            if i == c["rows"] - 2:
                m.rect(
                    "glass",
                    x + 0.093,
                    u - 0.093,
                    d - 0.017,
                    z + 0.087,
                    z + h / c["rows"] - 0.087,
                )
    if not m.l:
        m.box("iron", -0.123, 0.123, d - 0.095, d + 0.01, 0.814, 0.849)
        m.box("iron", a, b, d - 0.037, d + 0.006, 0.012, 0.069, False)


def grille(m, c):
    w, h = c["size"]
    a = -w / 2
    b = w / 2
    if m.l >= 2:
        return
    for z in (0.22, h - 0.19):
        m.box("iron", a, b, -0.102, -0.074, z, z + 0.039)
        for x in (a, b - 0.034):
            m.box("iron", x + 0.006, x + 0.028, -0.088, 0.016, z - 0.023, z + 0.062)
    n = c["bars"] if not m.l else 5
    for j in range(n):
        x = a + (j + 1) * w / (n + 1)
        m.box("iron", x - 0.013, x + 0.013, -0.121, -0.096, 0.05, h - 0.016)
        if not m.l:
            m.box("iron", x - 0.026, x + 0.026, -0.132, -0.081, h - 0.31, h - 0.253)


def arch(m, c, a, b, h, d):
    # The rectangular structural opening is infilled down to the arch.
    r = (b - a) * 0.5
    rise = c["rise"]
    z = h - rise
    w = c["band"]
    N = 12 if m.l == 0 else 6

    def point(i, t=0):
        f = i * pi / N
        return (-(r + t) * cos(f), z + (rise + t) * sin(f))

    for i in range(N):
        p, q = point(i), point(i + 1)
        strip = [p, q]
        if i + 1 != N // 2:
            strip.append((q[0], h))
        if i != N // 2:
            strip.append((p[0], h))
        m.face("wall", *[(x, 0, t) for x, t in strip])
        m.face(
            "wall", (p[0], 0, p[1]), (p[0], d, p[1]), (q[0], d, q[1]), (q[0], 0, q[1])
        )
        P = [p, q, point(i + 1, w), point(i, w)]
        if m.l:
            m.panel("trim", P, -0.065, 0.008, False)
            continue
        m.panel("trim", P, -0.095 if i % 2 else -0.084, 0.009, False)
        m.panel(
            "frame",
            [point(i, -0.052), point(i + 1, -0.052), q, p],
            d - 0.073,
            d + 0.009,
            False,
        )
        if i in (3, 6, 9):
            m.beam(
                "frame",
                (0, d - 0.034 + 0.002 * (i - 6), z),
                (p[0], d - 0.034, p[1]),
                0.033,
            )
    if not m.l:
        m.panel(
            "key",
            [
                (-0.085, h - 0.087),
                (0.085, h - 0.087),
                (0.142, h + w + 0.076),
                (-0.142, h + w + 0.076),
            ],
            -0.142,
            -0.012,
        )
        for x in (a - 0.17, b - 0.026):
            m.box("trim", x, x + 0.196, -0.124, 0.01, z - 0.073, z + 0.012, False)
    # Radial fill ends exactly at the curved frame.
    for j in range(N):
        p = point(j)
        q = point(j + 1)
        m.face("glass", (0, d, z), (q[0], d, q[1]), (p[0], d, p[1]))


def bay(m, c):
    h = c["pitch"]
    w = c["width"] / 2
    mid = c["front"] / 2
    d = c["depth"]
    top = c["lid"]
    foot = c["foot"]
    z = c["sill"]
    t = z + c["height"]
    path = [(-w, 0.008), (-mid, -d), (mid, -d), (w, 0.008)]
    if m.l == 3:
        if foot:
            m.rect("bay", -w, w, -0.022, 0, h * c.get("floors", 1))
        m.rect("distant", -mid - 0.21, mid + 0.21, -0.048, z, t)
        return
    if foot:
        m.face("trim", *[(x, y, 0) for x, y in path[::-1]])
    if top:
        m.face("flash", *[(x, y, h) for x, y in path])
    for i, ((x, y), (u, v)) in enumerate(zip(path, path[1:])):
        L = hypot(u - x, v - y)
        C = (u - x) / L
        S = (v - y) / L
        m.transform = lambda a, b, t: (x + C * a - S * b, y + S * a + C * b, t)
        margin = 0.154 if i == 1 else 0.116
        if m.l == 2:
            m.rect("bay", 0, L, 0, 0, h)
            m.rect("distant", margin, L - margin, -0.034, z, t)
            continue
        m.rect("bay", 0, L, 0, 0, z)
        m.rect("bay", 0, L, 0, t, h)
        m.rect("bay", 0, margin, 0, z, t)
        m.rect("bay", L - margin, L, 0, z, t)
        m.reveal("trim", margin, L - margin, t, 0.101, z)
        lights(m, c, margin, L - margin, z, t, 0.101, [])
        m.box(
            "trim",
            margin - 0.048,
            L - margin + 0.048,
            -0.095,
            0.018,
            z - 0.081,
            z + 0.012,
            False,
        )
        m.box("trim", 0.005, 0.081, -0.038, 0.024, 0.003, h - 0.003, False)
        if m.l:
            continue
        m.box("trim", L - 0.081, L - 0.005, -0.039, 0.021, 0.005, h - 0.005, False)
        m.box(
            "trim",
            margin - 0.033,
            L - margin + 0.033,
            -0.062,
            0.011,
            t + 0.007,
            t + 0.061,
            False,
        )
        m.box("key", 0.007, L - 0.007, -0.052, 0.017, 0.061, 0.097, False)
        m.box("trim", 0.01, L - 0.01, -0.069, 0.009, h - 0.135, h - 0.066, False)
        if i == 1:
            m.frame("trim", 0.196, L - 0.196, -0.054, 0.01, 0.164, 0.53, 0.038)
            x0 = L / 2
            m.panel(
                "trim",
                [(x0 - 0.176, 0.347), (x0, 0.209), (x0 + 0.176, 0.347), (x0, 0.484)],
                -0.071,
                0.012,
                False,
            )
            m.panel(
                "key",
                [(x0 - 0.115, 0.347), (x0, 0.26), (x0 + 0.115, 0.347), (x0, 0.434)],
                -0.091,
                -0.053,
                False,
            )
            for a in (0.295, L - 0.552):
                m.box("trim", a, a + 0.257, -0.047, 0.008, 0.32, 0.38, False)
        if top:
            m.box("trim", 0.014, L - 0.014, -0.093, 0.018, h - 0.065, h, False)
    m.transform = None
    if foot and not m.l:
        for s in (-1, 1):
            x = s * mid * 0.79
            m.section(
                "trim",
                [
                    (-d + 0.12, -0.111),
                    (-0.43, -0.166),
                    (-0.184, -0.371),
                    (0.013, -0.371),
                    (0.013, 0.012),
                    (-d + 0.12, 0.012),
                ],
                x - 0.121,
                x + 0.121,
            )


def landing(m, c):
    # Keep an open slot on the street side for the flight from below.
    w = c["width"] / 2
    d = c["depth"]
    h = c["rail"]
    step = c["bars"]
    r = c["slot"] / 2
    if m.l == 3:
        return
    if m.l == 2:
        m.rect("steel", -w, w, -d, -0.136, 0.05)
        m.rect("steel", -w, w, -d, h - 0.059, h)
        for x in (-w, w - 0.068):
            m.rect("steel", x, x + 0.068, -d, 0.05, h - 0.059)
        return

    def stock(a, b, y, f, z, t):
        m.box("steel", a, b, y, f, z, t)

    stock(-w, w, -d, -d + 0.083, -0.116, 0)
    stock(-w, w, -0.59, -0.515, -0.104, -0.009)
    stock(-w, w, -0.11, 0.017, -0.095, -0.005)
    for x in (-w, w - 0.064):
        stock(x + 0.011, x + 0.053, -d + 0.083, -0.076, -0.103, -0.004)
    for z in (0.048, h - 0.044):
        stock(-w - 0.007, w + 0.007, -d - 0.012, -d + 0.042, z, z + 0.043)
        for x in (-w, w - 0.048):
            stock(x, x + 0.048, -d + 0.041, 0.013, z - 0.006, z + 0.036)
    for j in range(step + 1):
        x = (2 * w - 0.044) * j / step - w + 0.022
        if not m.l or j % 3 == 0 or j == step:
            a = 0.02 if j in (0, step) else 0.011
            stock(
                x - a + 0.002, x + a - 0.002, -d + 0.007, -d + 0.033, -0.026, h - 0.028
            )
    if m.l:
        return
    stock(-w, w, -d - 0.017, -d + 0.018, h - 0.174, h - 0.148)
    for s in (-1, 1):
        x = (w - 0.034) * s
        for i in range(1, 8):
            y = -d * i / 8
            stock(x - 0.013, x + 0.013, y, y + 0.028, -0.032, h - 0.02)
        for y in (-d + 0.042, -0.089):
            stock(x - 0.031, x + 0.031, y, y + 0.038, -0.058, h - 0.013)
        m.section(
            "steel",
            [
                (-d + 0.168, -0.12),
                (0.012, -0.728),
                (0.012, -0.638),
                (-d + 0.168, -0.067),
            ],
            x - 0.028,
            x + 0.028,
        )
        stock(x - 0.072, x + 0.072, -0.065, 0.018, -0.776, -0.573)
    for j in range(c["grates"]):
        x = (2 * w - 0.16) * (j + 0.5) / c["grates"] - w + 0.08
        stock(
            x - 0.024,
            x + 0.024,
            -d + 0.066 if c["base"] or abs(x) > r else -0.569,
            -0.071,
            -0.049,
            -0.012,
        )


def flight(m, c):
    if m.l == 3:
        return
    r = c["run"] / 2
    h = c["pitch"]
    y = -c["depth"]
    b = c["breadth"] / 2
    s = 1 if c["right"] else -1
    if m.l == 2:
        m.face(
            "steel",
            (-s * r - 0.064, y, 0),
            (-s * r + 0.064, y, 0),
            (s * r + 0.064, y, h),
            (s * r - 0.064, y, h),
        )
        return
    for v in (y - b, y + b):
        m.beam("steel", (-s * r, v, -0.059), (s * r, v, h - 0.059), 0.099, 0.048)
        m.beam("steel", (-s * r, v, 0.793), (s * r, v, h + 0.793), 0.037)
        for j in range(5 if not m.l else 2):
            t = j / (4 if not m.l else 1)
            x = s * r * (2 * t - 1)
            m.box(
                "steel",
                x - 0.017,
                x + 0.017,
                v - 0.016,
                v + 0.016,
                t * h - 0.038,
                t * h + 0.797,
            )
    n = c["treads"]
    for i in range(1, n):
        t = i / n
        x = s * r * (2 * t - 1)
        z = t * h
        m.box("steel", x - 0.097, x + 0.097, y - b - 0.007, y + b + 0.007, z - 0.039, z)


def ladder(m, c):
    if m.l == 3:
        return
    w = c["width"] / 2
    d = c["depth"]
    h = c["height"]
    if m.l == 2:
        for x in (c["x"] - w, c["x"] + w):
            m.rect("steel", x - 0.028, x + 0.028, -d, 0, h)
        m.rect("steel", c["x"] - w, c["x"] + w, -d, h - 0.249, h - 0.184)
        return
    for x in (c["x"] - w, c["x"] + w):
        m.box("steel", x - 0.026, x + 0.026, -d, -d + 0.047, 0, h)
        m.box("steel", x - 0.019, x + 0.019, -d + 0.025, 0.015, h - 1.45, h - 1.395)
        m.box(
            "steel", x - 0.023, x + 0.023, -d + 0.036, -d + 0.51, h - 0.054, h + 0.006
        )
    for j in range(1, c["rungs"], 2 if m.l else 1):
        z = j * h / c["rungs"]
        m.box("steel", c["x"] - w, c["x"] + w, -d + 0.009, -d + 0.041, z, z + 0.034)


def drum(m, role, x, y, z, r, h, n, upper=None):
    lo = []
    hi = []
    for i in range(n):
        a = 2 * pi * i / n
        u = cos(a)
        v = sin(a)
        t = r if upper is None else upper
        lo.append((x + r * u, y + r * v, z))
        hi.append((x + t * u, y + t * v, z + h))
    m.face(role, *lo[::-1])
    m.face(role, *hi)
    for i in range(n):
        m.face(role, lo[i - 1], lo[i], hi[i], hi[i - 1])


def headhouse(m, c):
    w = c["width"] / 2
    y = c["offset"]
    b = y + c["length"]
    h = c["height"]
    m.box("pent", -w, w, y, b, -0.045, h)
    if m.l >= 2:
        return
    m.box("flash", -w - 0.13, w + 0.13, y - 0.13, b + 0.13, h - 0.025, h + 0.127)
    m.box("roofDoor", -0.95, 0.132, y - 0.081, y + 0.02, 0.029, 2.18, False)
    m.box("iron", 0.537, 1.033, y - 0.082, y + 0.017, 1.36, 1.94, False)
    if not m.l:
        m.frame("flash", -0.979, 0.161, y - 0.134, y - 0.057, 0.019, 2.206, 0.066)
        m.box("iron", -0.091, 0.017, y - 0.181, y - 0.074, 0.967, 1.015)
        for z in (0.28, 1.84):
            m.box("iron", -0.955, -0.892, y - 0.157, y - 0.062, z, z + 0.112)
        for j in range(7):
            m.box(
                "flash",
                0.53,
                1.04,
                y - 0.121,
                y - 0.06,
                1.407 + 0.074 * j,
                1.441 + 0.074 * j,
            )
        m.box("paving", -1.051, 0.195, y - 0.34, y + 0.014, -0.052, 0.083)
        m.box("flash", -w - 0.041, w + 0.041, y - 0.041, b + 0.041, -0.04, 0.15)
        drum(m, "flash", 0.61, b - 0.53, h + 0.1, 0.123, 0.6, 12)
        drum(m, "iron", 0.61, b - 0.53, h + 0.682, 0.204, 0.102, 12, 0.142)


def vents(m, c):
    if m.l >= 3:
        return
    for x, y, r, h in c["stacks"]:
        if m.l == 2:
            if h > 1:
                m.box("flash", x - r, x + r, y - r, y + r, -0.025, h)
            continue
        m.box(
            "flash",
            x - r - 0.101,
            x + r + 0.101,
            y - r - 0.105,
            y + r + 0.105,
            -0.042,
            0.216,
        )
        drum(m, "flash", x, y, 0.195, r, h - 0.206, 10 if not m.l else 6)
        drum(m, "iron", x, y, h - 0.02, r * 1.22, 0.16, 10 if not m.l else 6, r * 0.8)
        if not m.l:
            drum(m, "flash", x, y, h + 0.127, r * 1.56, 0.092, 12, r * 0.96)
            drum(m, "iron", x, y, 0.292, r * 1.074, 0.04, 12)


def tank(m, c):
    r = c["radius"]
    y = c["offset"]
    z = c["stand"]
    h = c["height"]
    if m.l == 3:
        # Five-sided outline and pointed lid.
        ring = [
            (r * cos(i * 2 * pi / 5), y + r * sin(i * 2 * pi / 5)) for i in range(5)
        ]
        for i, p in enumerate(ring):
            q = ring[i - 1]
            m.face("tank", (*q, z), (*p, z), (*p, z + h), (*q, z + h))
            m.face("roofDoor", (*q, z + h), (*p, z + h), (0, y, z + h + 0.61))
        m.face("iron", *[(x, u, z) for x, u in ring[::-1]])
        # Triangular posts terminate inside the drum and the membrane.
        for x in (-r * 0.58, r * 0.58):
            post = [(x - 0.087, y - 0.061), (x + 0.087, y - 0.061), (x, y + 0.086)]
            for i, p in enumerate(post):
                q = post[i - 1]
                m.face(
                    "iron", (*q, -0.021), (*p, -0.021), (*p, z + 0.02), (*q, z + 0.02)
                )
        return
    n = [24, 16, 8][m.l]
    drum(m, "tank", 0, y, z, r, h, n)
    drum(m, "roofDoor", 0, y, z + h - 0.016, r + 0.116, 0.61, n, 0.235)
    for x in (-r * 0.61, r * 0.61):
        for v in (y - 0.87, y + 0.87):
            m.box("iron", x - 0.072, x + 0.072, v - 0.072, v + 0.072, -0.048, z + 0.036)
    if m.l == 2:
        return
    for v in (y - 0.87, y + 0.87):
        m.box("iron", -r * 0.89, r * 0.89, v - 0.13, v + 0.13, z - 0.17, z + 0.026)
        m.beam("iron", (-r * 0.61, v, 0.11), (r * 0.61, v, z - 0.077), 0.078)
        m.beam(
            "iron",
            (r * 0.61, v + 0.085, 0.11),
            (-r * 0.61, v + 0.085, z - 0.077),
            0.078,
        )
    for i in range(c["hoops"]):
        drum(
            m,
            "iron",
            0,
            y,
            z + 0.205 + (h - 0.41) * i / (c["hoops"] - 1),
            r + 0.023,
            0.055,
            n,
        )
    if not m.l:
        drum(m, "iron", 0, y, z + h + 0.567, 0.156, 0.209, 12)
        drum(m, "flash", 0, y, z + h + 0.757, 0.237, 0.105, 12, 0.09)
        drum(m, "roofDoor", 0, y - r - 0.171, -0.035, 0.064, z + h, 10)
        for x in (-0.625, -0.21):
            m.box(
                "iron",
                x - 0.022,
                x + 0.022,
                y - r - 0.234,
                y - r - 0.185,
                -0.03,
                z + h + 0.331,
            )
            for t in (0.59, z + 0.38, z + h - 0.21):
                m.box(
                    "iron",
                    x - 0.017,
                    x + 0.017,
                    y - r - 0.186,
                    y - r + 0.49,
                    t,
                    t + 0.044,
                )
        for i in range(17):
            t = 0.208 + i * 0.295
            m.box("iron", -0.617, -0.215, y - r - 0.226, y - r - 0.196, t, t + 0.025)


def crest(m, c):
    w = c["width"] / 2
    h = c["height"]
    d = c["depth"]
    p = [
        (-w, 0.24),
        (w, 0.24),
        (w, 0.46),
        (w * 0.64, 0.46),
        (w * 0.64, 0.654),
        (w * 0.36, 0.654),
        (0, h),
        (-w * 0.36, 0.654),
        (-w * 0.64, 0.654),
        (-w * 0.64, 0.46),
        (-w, 0.46),
    ]
    if m.l >= 2:
        if m.l == 3:
            m.face("stone", (-w, -d, 0.233), (w, -d, 0.233), (0, -d, h))
        else:
            m.panel(
                "stone",
                [(-w, 0.218), (w, 0.218), (w, 0.537), (0, h), (-w, 0.537)],
                -d,
                0.207,
            )
        return
    m.panel("stone", p, -d, 0.207)
    if not m.l:
        for (x, z), (u, t) in zip(p[2:10], p[3:11]):
            if u != x:
                m.beam(
                    "trim",
                    (x + 0.018, x * 0.002, z),
                    (u - 0.018, 0, t),
                    0.079,
                    2 * d + 0.16,
                )
        m.panel(
            "key",
            [(0, 0.417), (0.212, 0.58), (0, 0.743), (-0.212, 0.58)],
            -d - 0.031,
            -d + 0.012,
            False,
        )
        for s in (-1, 1):
            x = s * w * 0.352
            m.box(
                "cornice",
                x - 0.419,
                x + 0.419,
                -d - 0.047,
                -d + 0.018,
                0.423,
                0.509,
                False,
            )


def spandrel(m, c):
    w = c["width"] / 2
    h = c["height"]
    if m.l >= 2:
        return
    m.box("panel", -w + 0.009, w - 0.009, -0.058, 0.017, 0.008, h - 0.008, False)
    if m.l:
        m.border("trim", -w, w, -0.075, 0, h, 0.046)
        return
    m.frame("trim", -w, w, -0.097, -0.043, 0, h, 0.044)
    for s in (-1, 1):
        x = (w - 0.178) * s
        m.box("key", x - 0.062, x + 0.062, -0.104, -0.049, h - 0.229, h - 0.103, False)
        m.box("trim", x - 0.035, x + 0.035, -0.117, -0.064, h - 0.203, h - 0.132, False)
        for j in range(5):
            a = j / 5
            b = (j + 1) / 5
            m.beam(
                "trim",
                (x * a, -0.091 - 0.002 * j + 0.002 * s, 0.164 + 0.228 * a * a),
                (x * b, -0.091, 0.164 + 0.228 * b * b),
                0.048,
                0.075,
            )
    m.panel(
        "trim",
        [(-0.086, 0.293), (0, 0.227), (0.086, 0.293), (0, 0.369)],
        -0.111,
        -0.051,
        False,
    )


def shaft(m, c):
    if m.l >= 2:
        return
    w = c["width"] / 2
    h = c["height"]
    m.box("trim", -w, w, -0.099, 0.015, 0, h, False)
    m.box("key", -w - 0.075, w + 0.075, -0.154, 0.015, h - 0.175, h + 0.013, False)
    if not m.l:
        m.box("trim", -w - 0.055, w + 0.055, -0.152, 0.017, -0.008, 0.163, False)
        for x in (-w + 0.032, w - 0.062):
            m.box("trim", x, x + 0.03, -0.126, -0.089, 0.155, h - 0.163)
        m.box("trim", -w - 0.088, w + 0.088, -0.188, 0.013, h - 0.064, h + 0.021, False)


def drain(m, c):
    if m.l >= 2:
        return
    h = c["length"]
    r = c["radius"]
    if m.l == 1:
        m.box("pipe", -r, r, -0.14, 0.012, -h, 0, False)
        return
    drum(m, "pipe", 0, -0.096, -h, r, h, 10)
    for i in range(c["clamps"]):
        z = -0.32 - i * (h - 0.92) / c["clamps"]
        m.box("iron", -0.093, 0.093, -0.085, 0.02, z, z + 0.045, False)
        drum(m, "pipe", 0, -0.096, z - 0.017, r + 0.014, 0.079, 10)
    m.box("flash", -0.136, 0.136, -0.173, 0.015, -0.205, 0.049, False)
    m.box("pipe", -0.153, 0.153, -0.191, 0.021, -0.027, 0.064, False)


def airbrick(m, c):
    if m.l >= 2:
        return
    w = c["width"] / 2
    h = c["height"]
    m.box("iron", -w, w, -0.034, 0.01, 0.007, h - 0.007, False)
    if m.l:
        return
    m.frame("flash", -w - 0.007, w + 0.007, -0.064, -0.028, 0, h, 0.027)
    for j in range(c["slats"]):
        z = (j + 1) * h / (c["slats"] + 1)
        m.box("pipe", -w + 0.027, w - 0.027, -0.072, -0.027, z, z + 0.016, False)
    m.box("flash", -0.018, 0.018, -0.078, -0.026, 0.026, h - 0.026, False)


def service(m, c):
    w, h = c["opening"]
    a = -w / 2
    b = w / 2
    d = c["depth"]
    if m.l >= 2:
        m.rect("roofDoor", a, b, 0 if m.l == 2 else -0.03, 0, h)
        return
    m.reveal("base", a, b, h, d)
    m.rect("roofDoor", a, b, d, 0, h)
    m.frame("iron", a, b, d - 0.081, d + 0.015, 0, h, 0.071)
    m.box("stone", a - 0.107, b + 0.107, -0.098, 0.01, h + 0.007, h + 0.149, False)
    if m.l:
        return
    for z in (0.301, 1.487):
        m.frame("iron", a + 0.174, b - 0.174, d - 0.036, d + 0.013, z, z + 0.36, 0.029)
        for j in range(6):
            q = z + 0.058 + j * 0.046
            m.box(
                "flash", a + 0.215, b - 0.215, d - 0.028, d + 0.017, q, q + 0.017, False
            )
    m.box("flash", a + 0.094, a + 0.17, d - 0.054, d + 0.012, 0.891, 1.113, False)
    m.box("iron", a + 0.11, a + 0.264, d - 0.108, d - 0.047, 1.008, 1.044)


def apron(m, c):
    if m.l > 1:
        return
    w = c["width"] / 2
    m.section(
        "paving",
        [(-c["depth"], -0.192), (0.01, -0.192), (0.01, 0), (-c["depth"], -0.146)],
        -w,
        w,
    )


def juliet(m, c):
    if m.l >= 2:
        return
    w = c["width"] / 2
    d = c["depth"]
    h = c["height"]
    m.box("trim", -w - 0.042, w + 0.042, -d - 0.028, 0.013, -0.091, 0.011, False)
    for z in (0.064, h):
        m.box("iron", -w, w, -d, -d + 0.047, z, z + 0.041)
        for x in (-w, w - 0.036):
            m.box("iron", x + 0.006, x + 0.03, -d + 0.046, 0.012, z + 0.005, z + 0.045)
    n = c["count"] if not m.l else 8
    for j in range(n + 1):
        x = (w - 0.016) * (2 * j / n - 1)
        m.box("iron", x - 0.013, x + 0.013, -d + 0.013, -d + 0.037, 0.007, h + 0.022)
    if m.l:
        return
    m.box("iron", -w, w, -d - 0.009, -d + 0.014, h - 0.208, h - 0.177)
    for i in range(n // 2):
        x = (w - 0.016) * ((i + 0.5) * 4 / n - 1)
        for s in (-1, 1):
            for r in (-1, 1):
                m.beam(
                    "iron",
                    (x, -d + 0.001 + 0.002 * (s + 2 * r), h - 0.094 + r * 0.088),
                    (x + s * 0.108, -d + 0.001, h - 0.094),
                    0.021,
                )
    for s in (-1, 1):
        x = (w - 0.079) * s
        m.section(
            "iron",
            [
                (-d + 0.073, -0.105),
                (0.011, -0.361),
                (0.011, -0.294),
                (-d + 0.073, -0.055),
            ],
            x - 0.027,
            x + 0.027,
        )
        m.box(
            "iron",
            x - 0.022,
            x + 0.022,
            -d * 0.535,
            -d * 0.535 + 0.041,
            0.079,
            h + 0.017,
        )


def gate(m, c):
    # Two folding leaves with the pivot plates picked out in lighter metal.
    if m.l > 0:
        return
    w = c["width"] / 2
    h = c["height"]
    n = c["bays"]
    for k in range(n + 1):
        x = (w - 0.024) * (2 * k / n - 1)
        m.box("security", x - 0.018, x + 0.018, -0.127, -0.098, 0, h)
        for j in range(c["tiers"]):
            z = j * h / c["tiers"]
            if k < n:
                for sign in (0, 1):
                    y = -0.146 - 0.02 * sign - 0.002 * (k % 2 + 2 * (j % 2))
                    m.beam(
                        "security",
                        (x, y, z + sign * h / c["tiers"]),
                        (x + 2 * (w - 0.024) / n, y, z + (1 - sign) * h / c["tiers"]),
                        0.018,
                        0.016,
                    )
    m.box("iron", -w - 0.006, w + 0.006, -0.192, 0.014, h, h + 0.059, False)
    m.box("security", -w + 0.007, w - 0.007, -0.187, -0.019, -0.008, 0.049)


def fanlight(m, c):
    # Dark wrought iron in front of a recessed vestibule, bars in two hinged leaves
    a = -c["opening"][0] / 2
    b = -a
    y = 0.132
    h = c["opening"][1] - c["rise"]
    m.box("iron", a, b, y - 0.045, y + 0.011, h - 0.066, h + 0.028, False)
    for x in (a + 0.034, 0, b - 0.034):
        m.box("iron", x - 0.028, x + 0.028, y - 0.027, y + 0.026, 0.02, h - 0.051)
    if m.l:
        return
    for k in range(-6, 7):
        x = k * 0.124
        if k:
            m.box("iron", x - 0.011, x + 0.011, y - 0.009, y + 0.015, 0.054, h - 0.024)
    for z in (0.093, 0.276, 1.008, 1.947):
        m.box("iron", a, b, y - 0.021, y + 0.024, z, z + 0.044)
    for x in (-0.42, 0.42):
        for sign in (-1, 1):
            for v in (-1, 1):
                m.beam(
                    "iron",
                    (x, y - 0.021 + 0.002 * (sign + 2 * v), 1.509 + v * 0.428),
                    (x + sign * 0.296, y - 0.021, 1.509),
                    0.026,
                )
    m.box("brass", -0.073, 0.073, y - 0.046, y - 0.013, 0.957, 1.163)
    m.box("iron", -0.043, 0.043, y - 0.061, y - 0.025, 1.084, 1.102)


MAKERS = {
    f.__name__: f
    for f in (
        window,
        yard,
        moulding,
        console,
        lobby,
        step,
        lantern,
        canopy,
        shop,
        awning,
        garage,
        bay,
        landing,
        flight,
        ladder,
        headhouse,
        vents,
        tank,
        crest,
        spandrel,
        shaft,
        drain,
        airbrick,
        service,
        apron,
        juliet,
    )
}


def make(name, config, level):
    """Build one reusable local mesh, batching geometry by paint role."""
    m = Mesh(level)
    MAKERS[config["kind"]](m, config)
    return [(role, vertices, faces) for role, (vertices, faces) in m.geo.items()]
