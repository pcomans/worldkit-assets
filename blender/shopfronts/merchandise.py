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
            m.slab(
                ["rust", "coral", "wine", "jade", "indigo"][(i + j) % 5],
                x,
                0.812,
                h + 0.033,
                0.077,
                0.08,
                0.08,
            )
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


def banquet(m):
    # A shared round table, revolving tray, tea service and bentwood chairs.
    turn(m, "oak", 0, 0.56, 0, 0.069, 0.258, 0.14)
    turn(m, "oak", 0, 0.56, 0.069, 0.526, 0.083)
    turn(m, "wine", 0, 0.56, 0.484, 0.154, 0.426, 0.386)
    turn(m, "chalk", 0, 0.56, 0.636, 0.038, 0.398)
    turn(m, "sage", 0, 0.56, 0.675, 0.022, 0.235)
    turn(m, "jade", 0, 0.56, 0.699, 0.113, 0.063, 0.056)
    turn(m, "chalk", 0, 0.56, 0.81, 0.026, 0.051, 0.018)
    for side in (-1, 1):
        x = 0.406 * side
        m.slab("oak", x, 0.561, 0.323, 0.321, 0.376, 0.059)
        m.slab("wine", x, 0.561, 0.382, 0.319, 0.372, 0.057)
        for r in (-1, 1):
            for j in (-1, 1):
                m.slab("oak", x + j * 0.125, 0.56 + r * 0.148, 0, 0.031, 0.032, 0.93 if j == side else 0.33)
        m.slab("oak", side * 0.531, 0.56, 0.818, 0.05, 0.401, 0.13)
    for i in range(4):
        a = i * pi / 2 + pi / 4
        x, y = 0.307 * cos(a), 0.56 + 0.307 * sin(a)
        turn(m, "indigo", x, y, 0.674, 0.056, 0.036, 0.073)
        turn(m, "chalk", x, y, 0.73, 0.011, 0.071)
        if not m.L:
            for r in (-1, 1):
                xx, yy = 0.112 + r * 0.007, 0.115
                m.rail(
                    "oak",
                    (x + xx * cos(a) - yy * sin(a), y + xx * sin(a) + yy * cos(a), 0.677),
                    (x + xx * cos(a) + yy * sin(a), y + xx * sin(a) - yy * cos(a), 0.677),
                    0.004,
                    5,
                )
    if not m.L:
        for x in (-0.263, 0.263):
            turn(m, "brass", x, 0.851, 0.984, 0.086, 0.09)
            turn(m, "wine", x, 0.851, 1.069, 0.172, 0.083, 0.172)
            turn(m, "rust", x, 0.851, 1.241, 0.213, 0.172, 0.083)
            turn(m, "brass", x, 0.851, 1.453, 0.048, 0.09)
            turn(m, "iron", x, 0.851, 1.501, 0.442, 0.011)


def wok(m):
    z = table(m)
    for side in (-1, 1):
        x = side * 0.25
        turn(m, "iron", x, 0.53, z, 0.097, 0.183)
        turn(m, "silver", x, 0.53, z + 0.097, 0.106, 0.095, 0.212)
        turn(m, "iron", x, 0.53, z + 0.202, 0.011, 0.211)
        m.rail("oak", (x, 0.37, z + 0.18), (x + side * 0.165, 0.153, z + 0.242), 0.023, 6)
        if not m.L:
            for i in range(8):
                a = i * 1.91
                turn(
                    m,
                    ["rust", "sage", "honey"][i % 3],
                    x + 0.113 * sin(a),
                    0.53 + 0.113 * cos(a),
                    z + 0.207,
                    0.052,
                    0.044,
                    0.018,
                )
    m.slab("silver", 0, 0.579, 1.443, 1.14, 0.67, 0.13)
    m.slab("glow", 0, 0.241, 1.482, 1.034, 0.019, 0.038)
    m.slab("slate", 0, 0.653, 1.57, 0.71, 0.419, 0.373)


def tacos(m):
    z = table(m)
    for n in range(2):
        h = z + n * 0.164
        y = 0.437 + n * 0.287
        m.slab("jade", 0, y, z, 1.068, 0.256, h - z + 0.046)
        for i in range(5):
            x = (i - 2) * 0.208
            m.slab("rust", x, y, h + 0.046, 0.124, 0.199, 0.08)
            for side in (-1, 1):
                u = x + side * 0.053
                m.rail("honey", (u - 0.012, y, h + 0.099), (u + 0.012, y, h + 0.099), 0.107, 9)
            if not m.L:
                for r in (-1, 0, 1):
                    turn(m, "sage", x, y + 0.048 * r, h + 0.126, 0.044, 0.035)
    for i in range(3):
        x = 0.371 * (i - 1)
        turn(m, ("honey", "rust", "jade")[i], x, 0.884, z + 0.183, 0.395, 0.115)
        turn(m, "silver", x, 0.884, z + 0.576, 0.033, 0.117)
        turn(m, "silver", x, 0.884, z + 0.609, 0.041, 0.028)
        turn(m, "chalk", x, 0.884, z + 0.256, 0.088, 0.119)


def sandwich(m):
    z = table(m)
    for j in range(3):
        y = 0.399 + 0.192 * j
        h = z + j * 0.135
        m.slab("silver", 0, y, z, 1.142, 0.194, 0.027 + h - z)
        for i in [-1, 1]:
            x = i * 0.283
            for paint, k, r in [
                ("honey", 0.076, 0.051),
                ("jade", 0.126, 0.036),
                ("coral", 0.154, 0.023),
                ("honey", 0.196, 0.058),
            ]:
                m.rail(paint, (x - 0.232, y, h + k), (x + 0.232, y, h + k), r, 6 if m.L else 10)
    for x in (-0.548, 0.548):
        m.slab("iron", x, 0.417, z, 0.039, 0.035, 0.709)
    m.slab("glow", 0, 0.422, z + 0.674, 1.082, 0.051, 0.026)
    m.slab("jade", 0, 0.624, z + 0.698, 1.147, 0.539, 0.062)


def burgers(m):
    z = table(m)
    for x in (-0.319, 0.233):
        turn(m, "chalk", x, 0.488, z, 0.033, 0.216)
        for j, (paint, radius) in enumerate(
            [("honey", 0.138), ("oak", 0.147), ("sage", 0.163), ("rust", 0.14), ("honey", 0.149)]
        ):
            turn(m, paint, x, 0.488, z + 0.032 + j * 0.046, 0.046, radius, 0.104 if j == 4 else radius)
        turn(m, "vermilion", x + 0.143, 0.773, z, 0.274, 0.091, 0.119)
        turn(m, "chalk", x + 0.143, 0.773, z + 0.27, 0.023, 0.133)
        turn(m, "vermilion", x + 0.143, 0.773, z + 0.293, 0.176, 0.01)
        if not m.L:
            m.slab("rust", x - 0.077, 0.747, z, 0.15, 0.113, 0.134)
            for i in range(5):
                u = x - 0.077 + (i - 2) * 0.026
                m.rail(
                    "honey",
                    (u, 0.747, z + 0.096),
                    (u + (i - 2) * 0.018, 0.747, z + 0.229 + (i % 3) * 0.028),
                    0.016,
                    4,
                )


def pasta(m):
    z = table(m)
    for x in (-0.491, 0.491):
        m.slab("oak", x, 0.741, z, 0.041, 0.079, 0.93)
    m.rail("oak", (-0.558, 0.741, z + 0.873), (0.558, 0.741, z + 0.873), 0.037)
    n = 13 if m.L else 25
    for i in range(n):
        x = (i - (n - 1) / 2) * (0.892 / n)
        h = 0.474 + ((i * 7) % 11) * 0.025
        m.slab("sage" if i < n // 3 else "honey", x, 0.703, z + 0.903 - h, 0.718 / n, 0.047, h)
    for i in (-1, 0, 1):
        x = 0.347 * i
        turn(m, "chalk", x, 0.437, z, 0.07, 0.077, 0.151)
        turn(m, "honey", x, 0.437, z + 0.07, 0.091, 0.134, 0.086)
        turn(m, "rust", x, 0.437, z + 0.16, 0.041, 0.074)


def espresso(m):
    z = table(m)
    m.slab("iron", -0.141, 0.634, z, 0.743, 0.515, 0.097)
    m.slab("silver", -0.141, 0.756, z + 0.09, 0.71, 0.241, 0.46)
    m.slab("vermilion", -0.141, 0.556, z + 0.398, 0.756, 0.493, 0.217)
    m.slab("brass", -0.141, 0.304, z + 0.426, 0.71, 0.026, 0.039)
    for x in (-0.338, 0.061):
        turn(m, "silver", x, 0.488, z + 0.333, 0.081, 0.089)
        m.rail("iron", (x, 0.45, z + 0.361), (x + 0.129, 0.22, z + 0.361), 0.025)
        turn(m, "chalk", x, 0.476, z + 0.096, 0.124, 0.054, 0.086)
        if not m.L:
            m.rail("chalk", (x, 0.262, z + 0.532), (x, 0.312, z + 0.532), 0.061, 14)
            m.rail("iron", (x, 0.254, z + 0.53), (x + 0.028, 0.254, z + 0.562), 0.007, 5)
    for j in range(5):
        turn(m, "chalk", j * 0.131 - 0.401, 0.474, z + 0.616, 0.099, 0.059, 0.044)
    turn(m, "iron", 0.431, 0.649, z, 0.512, 0.119)
    turn(m, "oak", 0.431, 0.649, z + 0.511, 0.27, 0.066, 0.139)
    turn(m, "silver", 0.431, 0.649, z + 0.78, 0.041, 0.149)


def scoops(m):
    m.slab("seafoam", 0, 0.617, 0, 1.152, 0.64, 0.49)
    for j in range(2):
        y = 0.447 + j * 0.308
        z = 0.49 + 0.148 * j
        m.slab("silver", 0, y, 0.49, 1.16, 0.326, z - 0.459)
        for i in range(5):
            x = (i - 2) * 0.221
            paint = ("coral", "honey", "sage", "chalk", "oak")[(j * 3 + i) % 5]
            m.slab("iron", x, y, z + 0.031, 0.21, 0.277, 0.024)
            turn(m, paint, x, y, z + 0.054, 0.081, 0.101, 0.063)
            if not m.L:
                turn(m, paint, x, y - 0.067, z + 0.055, 0.068, 0.069, 0.036)
    for x in (-0.549, 0.549):
        m.slab("silver", x, 0.472, 0.47, 0.041, 0.051, 0.579)
    m.slab("coral", 0, 0.58, 1.037, 1.171, 0.671, 0.067)
    m.slab("glow", 0, 0.341, 1.01, 1.05, 0.063, 0.033)
    for i in (-1, 0, 1):
        x = i * 0.293
        turn(m, "honey", x, 0.497, 1.104, 0.25, 0.027, 0.097)
        turn(m, ["coral", "chalk", "sage"][i + 1], x, 0.497, 1.35, 0.128, 0.122, 0.063)


def gallery(m):
    # Tripod easel, shelf, frame and a small abstract print.
    for x in (-0.451, 0.451):
        m.rail("oak", (x, 0.433, 0.02), (0, 0.619, 1.799), 0.036, 6)
    m.rail("oak", (0, 0.933, 0.031), (0, 0.613, 1.746), 0.028, 6)
    m.slab("oak", 0, 0.463, 0.48, 1.122, 0.181, 0.063)
    m.slab("brass", 0, 0.47, 0.542, 0.984, 0.067, 1.078)
    m.pane("chalk", -0.472, 0.472, 0.434, 0.563, 1.599)
    m.pane("indigo", -0.409, 0.409, 0.429, 0.627, 1.528)
    m.rail("coral", (0.11, 0.419, 1.244), (0.11, 0.427, 1.244), 0.213, 10 if m.L else 24)
    m.quad(
        "jade", (-0.409, 0.413, 0.627), (0.409, 0.413, 0.627), (0.409, 0.413, 0.77), (-0.409, 0.413, 1.204)
    )
    m.quad(
        "honey", (-0.409, 0.408, 0.627), (0.409, 0.408, 0.627), (0.409, 0.408, 1.087), (-0.409, 0.408, 0.691)
    )
    m.slab("iron", 0, 0.524, 1.594, 0.147, 0.216, 0.062)


def pottery(m):
    for row, z in rack(m, [0.176, 0.594, 1.012]):
        for k in (-1, 0, 1):
            x = k * 0.346
            kind = (k + row) % 3
            color = ("chalk", "jade", "rust")[kind]
            d = (0.098, 0.146, 0.112)[kind]
            h = (0.218, 0.121, 0.177)[kind]
            turn(m, color, x, 0.59, z, h, 0.072, d)
            turn(m, color, x, 0.59, z + h, 0.059, d, 0.049)
            turn(m, color, x, 0.59, z + h + 0.058, 0.082, 0.049, 0.053)
            if not m.L:
                turn(m, "brass", x, 0.59, z + h + 0.134, 0.019, 0.059)
                turn(m, "iron", x, 0.59, z + h + 0.153, 0.003, 0.047)


def bicycle(m):
    # Spoked rims in the window plane, double diamond frame and a kickstand.
    n = 10 if m.L else 20
    for x in (-0.357, 0.357):

        def p(j):
            a = j * 2 * pi / n
            return (x + 0.221 * cos(a), 0.57, 0.243 + 0.221 * sin(a))

        for j in range(n):
            m.rail("iron", p(j), p(j + 1), 0.022, 5)
            if not m.L and j % 2 == 0:
                m.rail("silver", (x, 0.57, 0.243), p(j), 0.004, 4)
        m.rail("silver", (x, 0.527, 0.243), (x, 0.615, 0.243), 0.029, 6)
    rear = (-0.357, 0.243)
    pedal = (-0.062, 0.208)
    stem = (-0.144, 0.561)
    handle = (0.242, 0.55)
    for a, b in [
        (rear, stem),
        (rear, pedal),
        (pedal, handle),
        (stem, handle),
        (stem, pedal),
        ((0.357, 0.243), handle),
    ]:
        m.rail("vermilion", (a[0], 0.54, a[1]), (b[0], 0.54, b[1]), 0.016, 6)
    m.rail("silver", (-0.125, 0.54, 0.51), (-0.162, 0.54, 0.639), 0.014)
    m.slab("iron", -0.164, 0.54, 0.632, 0.178, 0.112, 0.049)
    m.rail("silver", (0.242, 0.54, 0.55), (0.244, 0.54, 0.732), 0.016)
    m.rail("iron", (0.244, 0.335, 0.732), (0.244, 0.74, 0.732), 0.021)
    m.rail("silver", (-0.061, 0.485, 0.205), (-0.061, 0.543, 0.205), 0.061, 9)
    m.rail("iron", (-0.061, 0.54, 0.205), (-0.14, 0.376, 0.009), 0.009, 5)


def sofa(m):
    for x in (-0.461, 0.461):
        for y in (0.361, 0.832):
            m.slab("oak", x, y, 0, 0.061, 0.062, 0.19)
    m.slab("jade", 0, 0.599, 0.181, 1.107, 0.673, 0.168)
    for side in (-1, 1):
        x = side * 0.222
        m.slab("seafoam", x, 0.515, 0.349, 0.427, 0.493, 0.119)
        m.slab("jade", x, 0.817, 0.345, 0.43, 0.22, 0.578)
        m.slab("jade", side * 0.509, 0.596, 0.349, 0.113, 0.669, 0.321)
        m.slab("honey" if side == 1 else "coral", x, 0.642, 0.472, 0.304, 0.119, 0.296)
        if not m.L:
            m.slab("chalk", x, 0.58, 0.608, 0.291, 0.01, 0.02)


def pet(m):
    # Food bins and a climbing stand with a hide, scratching post and ball.
    for i in (-1, 0, 1):
        x = -0.345
        z = 0.309 * (i + 1)
        m.slab(["honey", "coral", "jade"][i + 1], x, 0.492, z, 0.371, 0.331, 0.259)
        m.slab("chalk", x, 0.316, z + 0.062, 0.198, 0.029, 0.103)
        m.slab("oak", x, 0.486, z + 0.258, 0.383, 0.347, 0.051)
    m.slab("plaster", 0.231, 0.603, 0, 0.606, 0.554, 0.084)
    turn(m, "honey", 0.131, 0.633, 0.082, 1.172, 0.068)
    m.slab("plaster", 0.232, 0.578, 0.462, 0.511, 0.432, 0.385)
    m.rail("shade", (0.232, 0.35, 0.635), (0.232, 0.371, 0.635), 0.131, 12)
    turn(m, "plaster", 0.131, 0.627, 1.23, 0.068, 0.276)
    turn(m, "iron", 0.311, 0.522, 1.045, 0.197, 0.007)
    turn(m, "coral", 0.311, 0.522, 0.967, 0.079, 0.055)


def clinic(m):
    # Padded examination table, height adjustment and articulated task lamp.
    m.slab("silver", 0, 0.613, 0, 0.71, 0.502, 0.11)
    m.slab("chalk", 0, 0.609, 0.109, 0.32, 0.316, 0.389)
    m.slab("jade", 0.132, 0.579, 0.493, 0.799, 0.502, 0.116)
    cushion = [(-0.314, 0.328, 0.54), (-0.211, 0.328, 0.54), (-0.211, 0.83, 0.54), (-0.314, 0.83, 0.54)]
    m.sweep("jade", cushion, [(x - 0.195, y, z + 0.416) for x, y, z in cushion])
    m.slab("chalk", -0.41, 0.566, 0.916, 0.205, 0.381, 0.129)
    turn(m, "silver", 0.401, 0.914, 0, 1.118, 0.044)
    m.rail("silver", (0.401, 0.914, 1.118), (0.186, 0.743, 1.602), 0.027)
    m.rail("silver", (0.186, 0.743, 1.602), (-0.15, 0.481, 1.541), 0.019)
    turn(m, "chalk", -0.15, 0.481, 1.458, 0.103, 0.162, 0.114)
    turn(m, "glow", -0.15, 0.481, 1.447, 0.016, 0.148)


def mail(m):
    m.slab("indigo", 0, 0.631, 0, 1.103, 0.393, 1.605)
    for i in range(4):
        for j in range(6):
            x, z = (i - 1.5) * 0.258, 0.229 + j * 0.218
            m.slab("silver" if j < 5 else "honey", x, 0.423, z, 0.239, 0.031, 0.205)
            m.slab("iron", x, 0.405, z + 0.132, 0.15, 0.016, 0.028)
            if not m.L:
                m.slab("chalk", x, 0.398, z + 0.051, 0.11, 0.013, 0.049)
                m.rail("brass", (x + 0.085, 0.37, z + 0.073), (x + 0.085, 0.421, z + 0.073), 0.019, 6)


def lodging(m):
    # Brass luggage trolley with an arched handle and different suitcases.
    for x in (-0.472, 0.472):
        m.rail("iron", (x, 0.376, 0.076), (x, 0.449, 0.076), 0.075, 10)
        m.rail("brass", (x, 0.599, 0.155), (x, 0.599, 1.204), 0.026)
    m.slab("wine", 0, 0.6, 0.147, 1.067, 0.603, 0.093)
    for i in range(10):

        def pt(k):
            return (0.472 * cos(k * pi / 10), 0.599, 1.204 + 0.438 * sin(k * pi / 10))

        m.rail("brass", pt(i), pt(i + 1), 0.026, 6)
    m.rail("brass", (-0.468, 0.599, 1.139), (0.468, 0.599, 1.139), 0.022, 6)
    for j, (x, w, z, h) in enumerate(
        [(-0.193, 0.605, 0.24, 0.311), (-0.183, 0.502, 0.552, 0.269), (0.314, 0.344, 0.24, 0.667)]
    ):
        m.slab(["indigo", "oak", "rust"][j], x, 0.599, z, w, 0.401, h)
        m.slab("iron", x, 0.599, z + h, 0.159, 0.06, 0.057)
        for r in (-1, 1):
            m.slab("honey", x + r * w * 0.321, 0.393, z, 0.029, 0.03, h)


def billiards(m):
    for x in (-0.413, 0.413):
        for y in (0.361, 0.811):
            turn(m, "oak", x, y, 0, 0.527, 0.05, 0.089)
    m.slab("oak", 0, 0.584, 0.526, 1.16, 0.656, 0.159)
    m.slab("jade", 0, 0.584, 0.676, 1.067, 0.578, 0.024)
    for x in (-0.511, 0, 0.511):
        for y in (0.316, 0.854):
            turn(m, "iron", x, y, 0.701, 0.016, 0.039)
    for j in range(4):
        for k in range(j + 1):
            turn(
                m,
                ["coral", "chalk", "honey", "indigo"][(j + k) % 4],
                0.116 + 0.059 * j,
                0.57 + 0.066 * (k - j * 0.5),
                0.7,
                0.06,
                0.032,
            )
    turn(m, "chalk", -0.289, 0.612, 0.7, 0.06, 0.032)
    m.rail("honey", (-0.517, 0.262, 0.752), (0.443, 0.427, 0.725), 0.016, 6, 0.007)
    turn(m, "glow", 0, 0.582, 1.245, 0.022, 0.219)
    turn(m, "jade", 0, 0.582, 1.265, 0.168, 0.249, 0.071)
    turn(m, "iron", 0, 0.582, 1.427, 0.46, 0.012)


def monitor(m, x, z, w):
    m.slab("iron", x, 0.623, z, w * 0.44, 0.202, 0.032)
    m.slab("silver", x, 0.655, z + 0.03, w * 0.102, 0.061, w * 0.32)
    m.slab("iron", x, 0.612, z + w * 0.198, w, 0.063, w * 0.62)
    m.slab("indigo", x, 0.577, z + w * 0.232, w * 0.931, 0.012, w * 0.55)
    if not m.L:
        m.slab("seafoam", x - 0.157 * w, 0.569, z + w * 0.343, w * 0.491, 0.018, w * 0.39)
    m.slab("silver", x, 0.322, z, w * 0.712, 0.164, 0.024)


def desks(m):
    m.slab("oak", 0, 0.606, 0.639, 1.14, 0.643, 0.061)
    for x in (-0.519, 0.486):
        m.slab("oak", x, 0.598, 0, 0.076, 0.54, 0.641)
    for i in range(3):
        m.slab("chalk", 0.341, 0.604, 0.109 + i * 0.176, 0.328, 0.504, 0.162)
        m.slab("iron", 0.341, 0.345, 0.199 + i * 0.176, 0.121, 0.03, 0.019)
    monitor(m, -0.073, 0.701, 0.655)
    for i in range(4):
        m.slab("wine" if i % 2 else "chalk", 0.405, 0.516, 0.701 + i * 0.042, 0.213, 0.321, 0.042)
    turn(m, "jade", -0.461, 0.42, 0.7, 0.162, 0.062, 0.078)
    if not m.L:
        for x in range(4):
            m.rail("honey", (-0.461, 0.42, 0.783), (-0.502 + x * 0.025, 0.42, 0.961), 0.009, 5)


def computers(m):
    z = table(m)
    for x in (-0.283, 0.283):
        monitor(m, x, z, 0.502)
    m.slab("indigo", 0, 0.832, 1.21, 0.82, 0.071, 0.494)
    m.slab("silver", 0, 0.788, 1.226, 0.792, 0.026, 0.452)
    if not m.L:
        for i in range(4):
            m.slab("jade", 0, 0.771, 1.259 + 0.095 * i, 0.57 - i * 0.076, 0.009, 0.064)


def records(m):
    for row, z in rack(m, [0.293, 0.691, 1.103]):
        for i in range(3):
            x = (i - 1) * 0.342
            m.slab(["honey", "jade", "coral", "chalk"][(row * 3 + i) % 4], x, 0.591, z, 0.311, 0.079, 0.321)
            m.rail("iron", (x, 0.521, z + 0.159), (x, 0.556, z + 0.159), 0.138, 9 if m.L else 16)
            m.rail("chalk", (x, 0.51, z + 0.159), (x, 0.529, z + 0.159), 0.044, 8)


DISPLAYS = [
    dim_sum,
    noodles,
    sushi,
    pastries,
    tea,
    produce,
    fresh,
    bottles,
    shoes,
    jewels,
    accessories,
    books,
    flowers,
    plants,
    phones,
    workbench,
    reception,
    nails,
    salon,
    glasses,
    banquet,
    wok,
    tacos,
    sandwich,
    burgers,
    pasta,
    espresso,
    scoops,
    gallery,
    pottery,
    bicycle,
    sofa,
    pet,
    clinic,
    lodging,
    mail,
    billiards,
    desks,
    records,
    computers,
]


def make(level):
    for draw in DISPLAYS:
        m = Mesh(level)
        draw(m)
        yield "stock-" + draw.__name__, m.finish()
