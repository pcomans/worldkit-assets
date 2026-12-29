"""Fittings for a single room behind multiple street openings. X right, Y in, Z up."""

import furniture
import parts
from merchandise import medallion, turn

# In metres. Fit the shell to the lot. Keep the carcases, soft furnishings
# and place settings at human scale, independent of the number of windows.
WIDTH, HEIGHT, DEPTH = 7.0, 3.0, 5.8


def shell(m):
    a, b = -WIDTH / 2, WIDTH / 2
    h, d = HEIGHT, DEPTH
    m.quad("parquet", (a, 0, 0), (b, 0, 0), (b, d, 0), (a, d, 0))
    m.quad("soffit", (a, d, h), (b, d, h), (b, 0, h), (a, 0, h))
    m.pane("umber", a, b, d, 0, h)
    m.quad("stucco", (a, 0, 0), (a, d, 0), (a, d, h), (a, 0, h))
    m.quad("stucco", (b, d, 0), (b, 0, 0), (b, 0, h), (b, d, h))
    for sign in (-1, 1):
        x = sign * b
        m.slab("walnut", x - sign * 0.009, d / 2, 0, 0.016, d, 0.89)
        for z, height in ((0.01, 0.133), (0.871, 0.061), (2.856, 0.125)):
            m.slab("umber", x - sign * 0.029, d / 2, z, 0.054, d, height)
        if not m.L:
            for i in range(11):
                m.slab("oak", x - sign * 0.026, (i + 0.5) * d / 11, 0.14, 0.027, 0.038, 0.72)
            m.slab("brass", x - sign * 0.058, d / 2, 0.866, 0.01, d, 0.016)
    if m.L:
        return
    # A continuous plank floor behind the frames. Interruptions line
    # up with a plank edge even when the whole room is stretched.
    for i in range(28):
        x = a + i * 0.25
        m.pane("umber", x, x + 0.25, 0, -0.016, 0)
        m.quad("umber", (x, 0, 0.002), (x + 0.006, 0, 0.002), (x + 0.006, d, 0.002), (x, d, 0.002))
        for j in range(2):
            y = 0.19 + ((i * 19) % 17) * 0.144 + j * 2.88
            m.quad(
                "umber",
                (x, y, 0.002),
                (x + 0.25, y, 0.002),
                (x + 0.25, y + 0.008, 0.002),
                (x, y + 0.008, 0.002),
            )


def venetian(m):
    # Diffuse strip, two sight lines through the film and a rail. The
    # unobscured upper part still shows the wall behind it.
    for a, b in ((0.065, 0.283), (0.314, 1.027), (1.065, 1.145), (1.19, 1.225)):
        m.pane("frost", -1.234, 1.234, 0.087, a, b)
    if not m.L:
        for k in range(9):
            z = 0.345 + k * 0.078
            m.pane("silver", -1.234, 1.234, 0.082, z, z + 0.008)
        for x in (-1.174, 1.174):
            m.slab("iron", x, 0.096, 0.053, 0.016, 0.011, 1.193)


def closed(m):
    # Acoustic lining, dark transom, kick plate and a narrow brass rail.
    # Posters can be mounted directly on the centre panel.
    m.pane("midnight", -1.27, 1.27, 0.193, 0, 2.59)
    m.slab("iron", 0, 0.175, 0, 2.54, 0.033, 2.19)
    m.slab("glass", 0, 0.144, 2.123, 2.54, 0.019, 0.467)
    m.slab("walnut", 0, 0.139, 0, 2.54, 0.035, 0.436)
    for z in (0.42, 2.103):
        m.slab("brass", 0, 0.109, z, 2.54, 0.029, 0.024)
    for x in (-1.222, 1.222):
        m.slab("slate", x, 0.107, 0.019, 0.094, 0.077, 2.554)
    if not m.L:
        for i in range(25):
            m.slab("umber", (i - 12) * 0.096, 0.148, 0.454, 0.009, 0.015, 1.63)
        for x in (-0.795, 0, 0.795):
            m.slab("walnut", x, 0.085, 2.122, 0.04, 0.084, 0.471)


def vestibule(m):
    # A pair of heavy, mostly solid door leaves and narrow vision lights.
    parts.well(m, "umber", 1.65, 3.13, 0.398)
    m.pane("iron", -0.825, 0.825, 0.393, 0, 3.13)
    m.slab("slate", 0, 0.205, 0.001, 1.65, 0.419, 0.035)
    m.pane("glass", -0.75, 0.75, 0.123, 2.46, 3.06)
    for x in (-0.786, 0.786):
        m.slab("iron", x, 0.038, 0.0, 0.101, 0.215, 3.132)
    for x in (-0.27, 0.27):
        m.slab("iron", x, 0.068, 2.46, 0.041, 0.139, 0.622)
    m.slab("iron", 0, 0.077, 2.39, 1.625, 0.221, 0.07)
    for s in (-1, 1):
        x = 0.393 * s
        m.slab("walnut", x, 0.307, 0.036, 0.77, 0.109, 2.363)
        m.slab("iron", x, 0.247, 0.101, 0.687, 0.037, 2.193)
        m.slab("brass", x, 0.221, 0.045, 0.701, 0.021, 0.149)
        m.slab("slate", x, 0.231, 1.09, 0.387, 0.057, 1.034)
        m.pane("glass", x - 0.157, x + 0.157, 0.197, 1.14, 2.08)
        if not m.L:
            for z in (0.881, 1.329):
                m.rail("brass", (s * 0.142, 0.146, z), (s * 0.142, 0.26, z), 0.017, 8)
            turn(m, "brass", s * 0.142, 0.138, 0.828, 0.544, 0.023)
            m.slab("brass", x, 0.194, 1.884, 0.321, 0.011, 0.014)
            if s > 0:
                m.slab("plaster", x, 0.183, 1.31, 0.233, 0.012, 0.298)
                for i in range(5):
                    m.slab("iron", x, 0.174, 1.378 + i * 0.034, 0.146 - 0.025 * (i % 2), 0.01, 0.01)


def print_card(m, x, z, w, h, paper, ink, variant, y=0.104):
    """Original geometric bills and printed bands on stock paper."""
    m.slab(paper, x, y, z, w, 0.012, h)

    def line(v, frac, hh, c):
        m.slab(c, x, y - 0.011, z + h * v, w * frac, 0.006, h * hh)

    if variant % 3 == 0:
        medallion(m, ink, x, y - 0.017, z + h * 0.57, w * 0.354, 0.009)
        line(0.376, 0.66, 0.041, "chalk")
    elif variant % 3 == 1:
        for i in range(6):
            line(0.29 + i * 0.079, 0.39 + (0.29 if i % 2 else 0.045 * i), 0.05, ink)
    else:
        medallion(m, ink, x - w * 0.103, y - 0.017, z + h * 0.555, w * 0.286, 0.008)
        medallion(m, "honey", x + w * 0.119, y - 0.022, z + h * 0.471, w * 0.198, 0.007)
    line(0.844, 0.74, 0.063, ink)
    if not m.L:
        for i in range(3):
            line(0.079 + i * 0.044, 0.37 + (0.223 if i == 2 else 0), 0.012, ink)
        for k in [-1, 1]:
            m.slab("plaster", x + k * w * 0.351, y - 0.011, z + h * 0.959, 0.067, 0.009, 0.03)


def mounted(m, key):
    if key == "nightlife":
        print_card(m, -0.288, 0.716, 0.336, 0.519, "ochre", "midnight", 2)
        print_card(m, 0.094, 0.655, 0.373, 0.582, "wine", "parchment", 0)
        print_card(m, 0.384, 0.812, 0.157, 0.26, "plaster", "slate", 1)
    elif key == "flyers":
        print_card(m, -0.139, 0.625, 0.46, 0.706, "midnight", "coral", 1)
        print_card(m, 0.258, 0.738, 0.271, 0.411, "plaster", "jade", 2)
    elif key == "playbills":
        m.slab("brass", 0, 0.151, 0.326, 0.84, 0.059, 1.27)
        m.slab("iron", 0, 0.121, 0.344, 0.79, 0.031, 1.224)
        print_card(m, 0, 0.382, 0.718, 1.149, "jade", "parchment", 0)
    elif key == "session":
        m.slab("walnut", 0, 0.141, 0.546, 1.092, 0.044, 0.788)
        m.slab("iron", 0, 0.111, 0.58, 1.016, 0.019, 0.723)
        for k in range(16):
            h = 0.102 + ((k * 7) % 5) * 0.095
            m.slab("honey", (k - 7.5) * 0.054, 0.096, 0.935 - h / 2, 0.026, 0.011, h)
    elif key == "portraits":
        for x, z, w, h in ((-0.275, 0.561, 0.48, 0.646), (0.254, 0.608, 0.435, 0.603)):
            m.slab("oak", x, 0.144, z - 0.04, w + 0.08, 0.057, h + 0.102)
            m.slab("chalk", x, 0.113, z - 0.019, w + 0.039, 0.019, h + 0.046)
            m.slab("midnight", x, 0.097, z, w, 0.012, h)
            medallion(m, "plaster", x, 0.086, z + h * 0.613, w * 0.193, 0.008)
            m.slab("slate", x, 0.092, z + 0.022, w * 0.76, 0.014, h * 0.301)


def make(level, shop):
    window = parts.Mesh(level)
    parts.light(window, dict(shop["wide4-2"], through=True, lamps=0))
    yield "roomGlass", window.finish()
    entry = parts.Mesh(level)
    parts.entry(
        entry, dict(shop["shallow2"], leaf=1.21, notice="hours", head=2.38, depth=0.425, through=True)
    )
    yield "roomDoor", entry.finish()
    for key, draw in (
        ("roomShell", shell),
        ("venueBay", closed),
        ("venueDoor", vestibule),
        ("privacy", venetian),
    ):
        m = parts.Mesh(level)
        draw(m)
        yield key, m.finish()
    yield from furniture.models(level)
    for key in ("nightlife", "flyers", "playbills", "session", "portraits"):
        m = parts.Mesh(level)
        mounted(m, key)
        yield "stock-" + key, m.finish()
