"""Blender inserts for a 1.26 m display bay. X across, Y in, Z above the sill."""

from math import cos, pi, sin

from parts import Mesh


def turn(m, color, x, y, z, height, radius, top=None):
    m.rail(color, (x, y, z), (x, y, z + height), radius, 6 if m.L else 10, top)


def table(m, height=0.55):
    m.slab("oak", 0, 0.60, 0, 1.1, 0.61, height)
    m.slab("brass", 0, 0.285, height * 0.67, 1.09, 0.022, 0.038)
    m.slab("chalk", 0, 0.6, height, 1.18, 0.68, 0.063)
    return height + 0.063


def rack(m, heights, depth=0.39):
    for x in (-0.56, 0.56):
        m.slab("oak", x, 0.61, 0, 0.042, depth, heights[-1] + 0.28)
    for z in heights:
        m.slab("oak", 0, 0.61, z - 0.045, 1.11, depth, 0.045)
        if not m.L:
            m.slab("brass", 0, 0.61 - depth / 2, z - 0.027, 1.1, 0.012, 0.012)
    return enumerate(heights)


def dim_sum(m):
    # Stacks of bamboo steamers with a flared lip and a woven lid.
    z = table(m)
    for i, n in enumerate((3, 1, 2)):
        x = (i - 1) * 0.358
        for j in range(n):
            h = z + j * 0.122
            turn(m, "honey", x, 0.55, h, 0.116, 0.16)
            turn(m, "oak", x, 0.55, h + 0.098, 0.022, 0.168)
            if not m.L:
                turn(m, "oak", x, 0.55, h + 0.01, 0.016, 0.164)
        top = z + n * 0.122
        if i:
            for a in (0, 2.1, 4.2):
                u, v = x + 0.077 * sin(a), 0.55 + 0.077 * cos(a)
                turn(m, "chalk", u, v, top, 0.065, 0.068, 0.024)
                if not m.L:
                    turn(m, "gold", u, v, top + 0.058, 0.017, 0.019)
        else:
            turn(m, "honey", x, 0.55, top, 0.037, 0.168, 0.143)
            m.slab("oak", x, 0.55, top + 0.037, 0.13, 0.025, 0.033)
    for x in (-0.32, 0.32):
        turn(m, "wine", x, 0.84, 1.26, 0.29, 0.116)
        for z in (1.24, 1.54):
            turn(m, "honey", x, 0.84, z, 0.032, 0.09)
        turn(m, "iron", x, 0.84, 1.57, 0.29, 0.01)


def noodles(m):
    z = table(m, 0.48)
    for x in (-0.31, 0.22):
        turn(m, "indigo", x, 0.51, z, 0.14, 0.083, 0.184)
        turn(m, "chalk", x, 0.51, z + 0.135, 0.028, 0.184)
        turn(m, "honey", x, 0.51, z + 0.163, 0.009, 0.164)
        for k in (-1, 1):
            m.rail("oak", (x, 0.51, z + 0.16), (x + 0.22, 0.55 + k * 0.028, z + 0.46), 0.011)
            if not m.L:
                turn(m, "leaf", x - 0.055, 0.51 + k * 0.05, z + 0.172, 0.019, 0.038)
    for i in range(5):
        x = (i - 2) * 0.166
        turn(m, "wine" if i % 2 else "rust", x, 0.87, z, 0.31, 0.058)
        turn(m, "chalk", x, 0.87, z + 0.078, 0.115, 0.06)
        turn(m, "iron", x, 0.87, z + 0.31, 0.071, 0.033)
    for x in (-0.4, 0, 0.4):
        m.slab("indigo", x, 0.96, 1.23, 0.383, 0.023, 0.52)
        turn(m, "iron", x, 0.96, 1.75, 0.15, 0.012)


def sushi(m):
    z = table(m, 0.42)
    for i in range(2):
        h = z + i * 0.145
        y = 0.423 + i * 0.362
        m.slab("honey", 0, y, z, 1.09, 0.33, h - z + 0.044)
        for j in range(6):
            x = (j - 2.5) * 0.176
            m.slab("chalk", x, y, h + 0.044, 0.12, 0.18, 0.07)
            m.slab(["coral", "rust", "honey"][(j + i) % 3], x, y, h + 0.11, 0.14, 0.216, 0.046)
            if not m.L and j % 2:
                m.slab("iron", x, y, h + 0.044, 0.144, 0.045, 0.116)
    for x in (-0.56, 0.56):
        m.slab("iron", x, 0.30, z, 0.027, 0.04, 0.52)
    m.slab("oak", 0, 0.57, z + 0.51, 1.16, 0.62, 0.052)
    m.slab("glow", 0, 0.284, z + 0.515, 1.09, 0.067, 0.036)


def pastries(m):
    for j, z in rack(m, [0.27, 0.61, 0.95], 0.61):
        m.slab("chalk", 0, 0.54, z, 1.02, 0.38, 0.024)
        for i in range(4):
            x = (i - 1.5) * 0.25
            turn(m, "honey", x, 0.49, z + 0.022, 0.10, 0.078, 0.112)
            turn(m, ["chalk", "coral", "oak"][(i + j) % 3], x, 0.49, z + 0.122, 0.064, 0.102, 0.031)
            if not m.L:
                turn(m, "wine", x, 0.49, z + 0.18, 0.034, 0.023, 0.014)
    m.slab("brass", 0, 0.61, 1.24, 1.16, 0.60, 0.063)
    m.slab("glow", 0, 0.315, 1.225, 1.1, 0.049, 0.045)


def tea(m):
    for j, z in rack(m, [0.22, 0.62, 1.02]):
        for i in range(5):
            x = (i - 2) * 0.21
            turn(m, ["jade", "wine", "indigo"][(i + j) % 3], x, 0.57, z, 0.265, 0.09)
            turn(m, "brass", x, 0.57, z + 0.261, 0.039, 0.095)
            if not m.L:
                m.slab("honey", x, 0.481, z + 0.079, 0.071, 0.012, 0.119)


def produce(m):
    for j in range(3):
        y, z = 0.34 + 0.225 * j, 0.08 + 0.25 * j
        m.slab("oak", 0, y, 0, 1.15, 0.223, z + 0.077)
        m.slab("honey", 0, y - 0.116, z, 1.16, 0.025, 0.112)
        for i in range(7):
            x = (i - 3) * 0.156
            turn(m, ["rust", "sage", "honey"][j], x, y, z + 0.073, 0.128, 0.079, 0.058)
            if not m.L:
                turn(m, "leaf", x, y, z + 0.197, 0.028, 0.023, 0.01)
        m.slab("chalk", 0.32, y - 0.14, z + 0.018, 0.175, 0.011, 0.09)
    m.slab("jade", 0, 0.96, 1.19, 1.16, 0.055, 0.23)


def fresh(m):
    z = table(m, 0.37)
    m.slab("indigo", 0, 0.275, z - 0.24, 1.124, 0.042, 0.126)
    for i in range(6):
        x = (i - 2.5) * 0.173
        y = 0.37 + 0.044 * (i % 2)
        m.rail("slate", (x, y, z + 0.07), (x, y + 0.32, z + 0.126), 0.079, 8, 0.038)
        m.rail("chalk", (x, y + 0.32, z + 0.126), (x, y + 0.42, z + 0.147), 0.032, 6, 0.08)
        if not m.L:
            turn(m, "iron", x, y + 0.02, z + 0.13, 0.02, 0.015)
    for i in (-1, 1):
        turn(m, "iron", i * 0.55, 0.29, z, 0.56, 0.015)
    m.slab("glow", 0, 0.58, z + 0.55, 1.17, 0.61, 0.044)


def bottles(m):
    for j, z in rack(m, [0.09, 0.58, 1.07]):
        count = 5 if m.L else 7
        for i in range(count):
            x, y = (i - (count - 1) / 2) / count, 0.54
            color = ["wine", "jade", "honey"][(j + 2 * i) % 3]
            turn(m, color, x, y, z, 0.252, 0.058)
            if not m.L:
                turn(m, "chalk", x, y, z + 0.034, 0.125, 0.06)
            turn(m, color, x, y, z + 0.252, 0.054, 0.058, 0.022)
            turn(m, "brass", x, y, z + 0.306, 0.079, 0.022)


def shoes(m):
    for j, z in rack(m, [0.17, 0.58, 0.99], 0.49):
        for i in (-1, 1):
            x = i * 0.256
            color = ["indigo", "rust", "honey"][(i + j) % 3]
            m.slab("chalk", x, 0.54, z, 0.386, 0.158, 0.044)
            m.slab(color, x, 0.54, z + 0.044, 0.367, 0.149, 0.068)
            m.slab(color, x - 0.071, 0.54, z + 0.109, 0.213, 0.147, 0.079)
            if not m.L:
                for k in range(3):
                    u = x + 0.067 - k * 0.043
                    m.rail("chalk", (u, 0.461, z + 0.104), (u - 0.047, 0.461, z + 0.154), 0.009, 5)


def jewels(m):
    z = table(m, 0.39)
    for i in (-1, 0, 1):
        x = i * 0.363
        h = 0.36 if i else 0.5
        m.slab("indigo", x, 0.56, z, 0.305, 0.209, h)
        turn(m, "indigo", x, 0.56, z + h, 0.12, 0.125, 0.083)
        for s in (-1, 1):
            m.rail("brass", (x, 0.44, z + h * 0.4), (x + s * 0.118, 0.44, z + h), 0.011, 6)
        m.rail("honey", (x, 0.422, z + h * 0.39), (x, 0.451, z + h * 0.39), 0.033, 6)
    for x in (-0.552, 0.552):
        turn(m, "brass", x, 0.28, z, 0.894, 0.015)
    m.slab("brass", 0, 0.57, z + 0.89, 1.155, 0.61, 0.054)


def accessories(m):
    for j, z in rack(m, [0.13, 0.64, 1.15]):
        for i in (-1, 0, 1):
            x = i * 0.346
            h = 0.17 + 0.042 * ((j + i) % 3)
            role = ["coral", "jade", "honey"][(j - i) % 3]
            m.slab(role, x, 0.55, z, 0.259, 0.19, h)
            m.slab("chalk", x, 0.546, z, 0.042, 0.209, h + 0.022)
            if not m.L:
                for s in (-1, 1):
                    m.rail("brass", (x, 0.5, z + h), (x + s * 0.079, 0.5, z + h + 0.059), 0.021)


def books(m):
    for j, z in rack(m, [0.09, 0.471, 0.852, 1.233]):
        n = 6 if m.L else 13
        for i in range(n):
            x, k = (i - (n - 1) / 2) * 1.034 / n, (i * i + 3 * i + j * 4) % 7
            h, w = 0.211 + k * 0.017, 0.97 / n
            m.slab(["wine", "brass", "jade", "coral", "chalk", "indigo", "sage"][k], x, 0.57, z, w, 0.25, h)
            if not m.L:
                m.slab("chalk", x, 0.443, z + h - 0.058, w * 0.7, 0.014, 0.031)


def bouquet(m, x, y, z, height, flowering):
    turn(m, "rust" if flowering else "sage", x, y, z, 0.29, 0.105, 0.164)
    turn(m, "honey", x, y, z + 0.24, 0.049, 0.17)
    for j in range(5 if m.L else 11):
        a = j * 2.4
        u, v = cos(a), sin(a)
        crown = (x + 0.143 * u, y + 0.125 * v, z + 0.31 + height * (0.6 + (j % 4) * 0.13))
        m.rail("leaf" if j % 2 else "sage", (x, y, z + 0.215), crown, 0.015, 4, 0.028 if flowering else 0.071)
        if flowering:
            turn(m, ["coral", "honey", "chalk"][j % 3], *crown, 0.087, 0.041, 0.085)
            if not m.L:
                turn(m, "wine", *crown[:2], crown[2] + 0.085, 0.027, 0.036)


def flowers(m):
    for j in range(2):
        for i in (-1, 0, 1):
            if i and j:
                continue
            x, y, z = i * 0.362, 0.375 + j * 0.42, (0.29 if i else 0.09) + j * 0.57
            m.slab("oak", x, y, 0, 0.33, 0.32, z)
            bouquet(m, x, y, z, 0.31 + 0.163 * j, True)


def plants(m):
    for i in (-1, 1):
        x, z = i * 0.244, 0.21 if i > 0 else 0.48
        m.slab("oak", x, 0.53, 0, 0.35, 0.35, z)
        bouquet(m, x, 0.53, z, z + 0.22, False)


def phones(m):
    z = table(m)
    for i in range(4):
        x = (i - 1.5) * 0.264
        m.slab("chalk", x, 0.49, z, 0.14, 0.16, 0.087)
        m.slab("iron", x, 0.51, z + 0.052, 0.137, 0.04, 0.245)
        m.slab(["indigo", "glow", "jade", "coral"][i], x, 0.488, z + 0.07, 0.114, 0.018, 0.211)
    m.slab("indigo", 0, 0.93, 0.81, 1.095, 0.065, 0.787)
    for i in range(3):
        m.slab("glow", (i - 1) * 0.298, 0.88, 0.95, 0.187, 0.044, 0.42)


def workbench(m):
    z = table(m, 0.43)
    m.slab("honey", 0, 0.91, z, 1.12, 0.077, 1.008)
    for i in range(5):
        x = (i - 2) * 0.205
        h = 0.75 - 0.135 * (i % 2)
        m.slab("iron", x, 0.84, h, 0.037, 0.043, 0.513)
        m.slab("wine", x, 0.84, h, 0.071, 0.067, 0.155)
        m.slab("slate", x, 0.84, h + 0.483, 0.144, 0.064, 0.083)
    m.slab("rust", -0.214, 0.44, z, 0.43, 0.26, 0.172)
    m.slab("iron", -0.214, 0.44, z + 0.164, 0.443, 0.265, 0.047)


def reception(m):
    z = table(m, 0.51)
    m.slab("iron", -0.18, 0.6, z, 0.084, 0.104, 0.21)
    m.slab("slate", -0.18, 0.60, z + 0.12, 0.59, 0.084, 0.39)
    m.slab("iron", -0.18, 0.55, z + 0.156, 0.491, 0.031, 0.307)
    for i in range(3):
        m.slab(["chalk", "indigo", "chalk"][i], 0.36, 0.51, z + i * 0.06, 0.27, 0.29, 0.052)
    for x in (-0.29, 0.29):
        m.slab("oak", x, 1, 1.13, 0.42, 0.036, 0.42)
        m.slab("chalk", x, 0.978, 1.16, 0.36, 0.016, 0.36)
        m.slab("jade", x, 0.966, 1.28, 0.24, 0.01, 0.087)


def nails(m):
    z = table(m, 0.41)
    for x in (-0.38, 0.38):
        m.slab("coral", x, 0.52, z, 0.26, 0.22, 0.122)
    for j in range(4):
        h = z + 0.28 + j * 0.217
        m.slab("chalk", 0, 0.843, h, 1.14, 0.24, 0.033)
        for i in range(5 if m.L else 9):
            x = (i - (2 if m.L else 4)) * (0.207 if m.L else 0.121)
            m.slab(["rust", "coral", "wine", "jade", "indigo"][(i + j) % 5], x, 0.812, h + 0.033, 0.077, 0.08, 0.08)
            if not m.L:
                turn(m, "iron", x, 0.81, h + 0.113, 0.073, 0.024)


def salon(m):
    for x in (-0.297, 0.297):
        turn(m, "brass", x, 0.6, 0, 0.32, 0.105, 0.044)
        m.slab("coral", x, 0.6, 0.316, 0.49, 0.424, 0.114)
        m.slab("wine", x, 0.78, 0.361, 0.49, 0.107, 0.491)
        m.slab("brass", x, 0.996, 0.841, 0.482, 0.04, 0.809)
        m.slab("glass", x, 0.97, 0.878, 0.423, 0.042, 0.734)
        if not m.L:
            for i in (-1, 1):
                m.slab("glow", x + i * 0.228, 0.946, 0.881, 0.028, 0.055, 0.71)


def glasses(m):
    for j, z in rack(m, [0.26, 0.6, 0.94, 1.28]):
        for i in (-1, 0, 1):
            x = i * 0.351
            turn(m, "chalk", x, 0.55, z, 0.136, 0.051, 0.015)
            m.slab("iron", x, 0.491, z + 0.127, 0.274, 0.028, 0.026)
            for side in (-1, 1):
                u = x + side * 0.069
                m.rail("indigo" if j % 2 else "oak", (u, 0.479, z + 0.099), (u, 0.515, z + 0.099), 0.059, 8)
                if not m.L:
                    m.rail("glass", (u, 0.474, z + 0.099), (u, 0.487, z + 0.099), 0.046, 8)


DISPLAYS = [dim_sum, noodles, sushi, pastries, tea, produce, fresh, bottles, shoes, jewels,
            accessories, books, flowers, plants, phones, workbench, reception, nails, salon, glasses]


def make(level):
    for draw in DISPLAYS:
        m = Mesh(level)
        draw(m)
        yield "stock-" + draw.__name__, m.finish()
