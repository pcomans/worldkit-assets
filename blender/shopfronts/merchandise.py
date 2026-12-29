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


def medallion(m, paint, x, y, z, radius, depth=0.019):
    """A front-facing roundel, centred on its outer face."""
    m.rail(paint, (x, y, z), (x, y + depth, z), radius, 8 if m.L else 16)


def silhouette(m, paint, x, y, z, points, depth):
    """Extrude a counterclockwise XZ outline from the back toward the glass."""
    rear, front = [[(x + u, d, z + v) for u, v in points] for d in (y + depth, y)]
    m.sweep(paint, rear, front)


def motors(m):
    # Tread, sidewall, recessed rim, five spokes and hub. A second wheel
    # lies in the stack at the side of the tyre stand.
    m.slab("iron", 0, 0.59, 0, 1.12, 0.67, 0.195)
    m.slab("rust", 0, 0.236, 0.115, 1.09, 0.052, 0.048)
    for i in range(3):
        z = 0.195 + i * 0.219
        turn(m, "iron", 0.261, 0.615, z, 0.206, 0.305)
        if not m.L:
            turn(m, "slate", 0.261, 0.615, z + 0.058, 0.014, 0.309)
    for x, y, z, r in [(-0.264, 0.21, 0.513, 0.316), (0.211, 0.357, 1.118, 0.278)]:
        medallion(m, "iron", x, y, z, r, 0.218)
        medallion(m, "silver", x, y - 0.008, z, 0.72 * r)
        medallion(m, "shade", x, y - 0.018, z, 0.62 * r)
        for i in range(5):
            a = 2 * pi * i / 5
            m.rail(
                "silver",
                (x, y - 0.031, z),
                (x + r * 0.66 * sin(a), y - 0.031, z + r * 0.66 * cos(a)),
                0.035,
                5,
                0.022,
            )
        medallion(m, "slate", x, y - 0.058, z, 0.16 * r)
        if not m.L:
            medallion(m, "silver", x, y - 0.074, z, 0.075 * r)


def storage(m):
    m.slab("silver", 0, 0.881, 0, 1.17, 0.081, 2.047)
    for j in range(8 if m.L else 16):
        m.pane("slate", -0.54, 0.54, 0.838, 0.021 + 0.125 * j, 0.037 + 0.125 * j)
    for x in (-0.552, 0.552):
        m.slab("ochre", x, 0.828, 0, 0.069, 0.127, 2.087)
    m.slab("ochre", 0, 0.803, 1.942, 1.154, 0.131, 0.141)
    for i, (x, y, z, w) in enumerate(
        [(-0.265, 0.52, 0, 0.52), (-0.206, 0.563, 0.52, 0.41), (0.27, 0.47, 0, 0.485)]
    ):
        m.slab("oak" if i == 0 else "peach", x, y, z, w, w, w)
        m.slab("honey", x, y - w / 2 - 0.005, z + w * 0.69, 0.078, 0.022, w * 0.31)
        m.slab("honey", x, y, z + w, 0.078, w, 0.007)
        if not m.L:
            m.pane("chalk", x - w * 0.39, x + 0.016, y - w / 2 - 0.006, z + w * 0.15, z + w * 0.45)


def listings(m):
    # Cable-mounted light boxes. Each little listing has a different
    # roofline, picture size, garden and pair of description bars.
    for x in (-0.527, -0.031, 0.031, 0.527):
        m.slab("silver", x, 0.504, 0, 0.012, 0.018, 2.146)
    for i in range(2):
        x = (i - 0.5) * 0.557
        for j in range(3):
            z = 0.36 + j * 0.54
            m.slab("indigo", x, 0.501, z, 0.52, 0.056, 0.424)
            m.slab("chalk", x, 0.467, z + 0.013, 0.493, 0.038, 0.395)
            m.pane("silver", x - 0.218, x + 0.218, 0.445, z + 0.119, z + 0.38)
            m.pane("green", x - 0.218, x + 0.218, 0.442, z + 0.119, z + 0.169)
            if m.L:
                continue
            a = x + (j - i - 0.5) * 0.039
            top = z + 0.279 + (i - j) * 0.023
            m.pane("plaster" if i == j else "chalk", a - 0.124, a + 0.128, 0.439, z + 0.149, top)
            m.add(
                "wine" if not i else "slate",
                [(a - 0.153, 0.436, top), (a + 0.156, 0.436, top), (a, 0.436, top + 0.071)],
                [(0, 1, 2)],
            )
            m.pane("shade", a - 0.023, a + 0.023, 0.432, z + 0.15, z + 0.227)
            m.pane("iron", x - 0.21, x + 0.097, 0.441, z + 0.071, z + 0.089)
            m.pane("slate", x - 0.21, x + 0.011, 0.441, z + 0.044, z + 0.057)


def cinema(m):
    # Deco ticket kiosk with a pass-through, speaking grille and bulbs.
    m.slab("wine", 0, 0.552, 0, 0.94, 0.571, 0.734)
    for i in range(7):
        m.slab("brass", (i - 3) * 0.144, 0.261, 0.049, 0.021, 0.041, 0.657)
    m.slab("brass", 0, 0.492, 0.737, 1.06, 0.686, 0.068)
    for x in (-0.457, 0.457):
        m.slab("brass", x, 0.426, 0.806, 0.05, 0.064, 0.937)
    m.pane("glazing", -0.44, 0.44, 0.429, 0.951, 1.7)
    medallion(m, "brass", 0, 0.381, 1.232, 0.133, 0.051)
    medallion(m, "shade", 0, 0.373, 1.232, 0.098)
    if not m.L:
        for i in (-2, -1, 0, 1, 2):
            m.slab("brass", i * 0.031, 0.361, 1.129, 0.009, 0.019, 0.205)
    for j, w in enumerate((1.057, 1.151, 0.888)):
        m.slab("brass" if j != 1 else "wine", 0, 0.507, 1.68 + j * 0.102, w, 0.651, 0.102)
    for i in range(-4, 5):
        medallion(m, "glow", i * 0.119, 0.158, 1.831, 0.032, 0.032)


def arcade(m):
    profile = [
        (-0.32, 0),
        (0.32, 0),
        (0.32, 1.878),
        (-0.273, 1.878),
        (-0.282, 1.704),
        (-0.158, 1.49),
        (-0.266, 1.064),
        (-0.361, 1.043),
        (-0.361, 0.913),
        (-0.274, 0.817),
    ]
    a = [(-0.461, 0.56 + y, z) for y, z in profile]
    m.sweep("indigo", a, [(0.461, y, z) for _, y, z in a])
    m.slab("honey", 0, 0.251, 1.708, 0.893, 0.083, 0.161)
    m.slab("iron", 0, 0.332, 1.05, 0.833, 0.128, 0.586)
    m.slab("glass", 0, 0.255, 1.107, 0.704, 0.041, 0.466)
    for j in range(4):
        x = (j - 1.5) * 0.141
        m.pane(("coral", "honey", "sage", "silver")[j], x - 0.051, x + 0.051, 0.23, 1.38, 1.487)
        if not m.L:
            m.pane("jade", x - 0.051, x + 0.051, 0.23, 1.296, 1.359)
    m.slab("honey", 0, 0.229, 0.929, 0.891, 0.166, 0.084)
    turn(m, "iron", -0.257, 0.208, 1.013, 0.129, 0.019)
    turn(m, "rust", -0.257, 0.208, 1.113, 0.064, 0.047)
    for i in range(3):
        turn(m, ("rust", "chalk", "indigo")[i], 0.086 + i * 0.116, 0.211, 1.043, 0.021, 0.045)
    m.slab("iron", 0, 0.261, 0.394, 0.328, 0.083, 0.292)
    m.slab("silver", 0, 0.219, 0.526, 0.166, 0.028, 0.032)


def tattoo(m):
    # Blackwork flash board and an adjustable vinyl chair with a separate
    # headrest, arm pad, foot plate and a pivoting task lamp.
    m.slab("oak", 0, 0.879, 0.986, 1.142, 0.073, 1.073)
    for i in range(3):
        for j in range(2):
            x = (i - 1) * 0.363
            z = 1.272 + 0.494 * j
            m.pane("plaster", x - 0.158, x + 0.158, 0.832, z - 0.226, z + 0.226)
            medallion(m, "iron", x, 0.804, z, 0.122)
            medallion(m, "wine" if i == j else "honey", x, 0.786, z, 0.083)
            if not m.L:
                m.quad(
                    "shade",
                    (x - 0.027, 0.774, z + 0.012),
                    (x + 0.006, 0.774, z - 0.023),
                    (x + 0.081, 0.774, z + 0.169),
                    (x + 0.032, 0.774, z + 0.111),
                )
    turn(m, "iron", 0, 0.518, 0, 0.063, 0.26)
    turn(m, "silver", 0, 0.518, 0.063, 0.424, 0.074)
    m.slab("iron", 0, 0.514, 0.482, 0.616, 0.461, 0.117)
    m.slab("iron", 0.28, 0.514, 0.578, 0.19, 0.447, 0.396)
    m.slab("silver", 0.328, 0.51, 0.962, 0.041, 0.061, 0.145)
    m.slab("iron", 0.352, 0.51, 1.053, 0.164, 0.297, 0.162)
    m.slab("iron", -0.402, 0.508, 0.38, 0.329, 0.428, 0.113)
    for x in (-0.07, 0.177):
        m.slab("silver", x, 0.259, 0.497, 0.029, 0.04, 0.261)
    m.slab("iron", 0.047, 0.258, 0.731, 0.438, 0.146, 0.076)
    m.rail("silver", (-0.492, 0.678, 0), (-0.492, 0.678, 1.049), 0.018)
    m.rail("silver", (-0.492, 0.678, 1.049), (-0.232, 0.419, 1.143), 0.021)
    turn(m, "glow", -0.232, 0.419, 1.061, 0.071, 0.116, 0.058)


def beauty(m):
    # Salon retail fixture. Keep one product line together on each step,
    # from low jars to amber pumps and tall cartons in the back.
    for j in range(3):
        z = 0.471 + j * 0.175
        y = 0.308 + 0.217 * j
        m.slab("walnut", 0, y, 0.068, 1.157, 0.216, z - 0.088)
        m.slab("linen", 0, y, z - 0.021, 1.17, 0.22, 0.021)
        m.slab("brass", 0, y - 0.11, z - 0.042, 1.158, 0.011, 0.014)
        n = 4 if m.L else 6
        for i in range(n):
            x = (i - (n - 1) * 0.5) * 1.043 / n
            if j == 0:
                c = "stoneware" if i < n // 2 else "linen"
                m.rail(c, (x, y, z), (x, y, z + 0.089), 0.067, 6 if m.L else 9, 0.074)
                m.rail("umber", (x, y, z + 0.089), (x, y, z + 0.112), 0.074, 6 if m.L else 9)
            elif j == 1:
                h = z + 0.173
                m.rail("bottle", (x, y, z), (x, y, h), 0.052, 6 if m.L else 9)
                m.rail("bottle", (x, y, h), (x, y, h + 0.03), 0.052, 6 if m.L else 9, 0.021)
                m.rail("iron", (x, y, h + 0.03), (x, y, h + 0.084), 0.021, 6)
                if not m.L:
                    m.pane("parchment", x - 0.033, x + 0.033, y - 0.053, z + 0.037, h - 0.034)
                    m.slab("iron", x - 0.019, y, h + 0.081, 0.092, 0.025, 0.017)
            else:
                h = 0.279 if i < n // 2 else 0.231
                m.slab("moss" if i < n // 2 else "oxhide", x, y, z, 0.117, 0.11, h)
                m.pane("parchment", x - 0.043, x + 0.043, y - 0.056, z + 0.102, z + 0.174)
    m.slab("umber", 0, 0.525, 0, 1.092, 0.578, 0.069)


def spa(m):
    # A stack of rolled towels, a flared stone basin, pebbles and a sprig.
    z = table(m, 0.544)
    turn(m, "plaster", 0.241, 0.609, z, 0.219, 0.131, 0.293)
    turn(m, "shade", 0.241, 0.609, z + 0.211, 0.015, 0.267)
    for x, h in [(-0.396, 0), (-0.192, 0), (-0.295, 0.172)]:
        medallion(m, "chalk", x, 0.345, z + 0.102 + h, 0.101, 0.472)
        if not m.L:
            medallion(m, "plaster", x, 0.34, z + 0.102 + h, 0.056)
            medallion(m, "chalk", x, 0.335, z + 0.102 + h, 0.038)
    for i in range(3):
        turn(
            m,
            "slate" if i != 1 else "iron",
            0.224 + 0.026 * (i % 2),
            0.564,
            z + 0.226 + 0.074 * i,
            0.076,
            0.133 - i * 0.02,
            0.114 - i * 0.019,
        )
    bouquet(m, -0.303, 0.757, z + 0.359, 0.508, True)


def yoga(m):
    # Rolled mats with cotton straps and two stacks of cork blocks.
    m.slab("oak", 0, 0.601, 0, 1.156, 0.687, 0.171)
    for i in range(5):
        x = (i - 2) * 0.199
        h = 0.818 + (i % 3) * 0.14
        turn(m, ("wine", "jade", "indigo", "sage", "jade")[i], x, 0.758, 0.173, h, 0.093)
        turn(m, "peach", x, 0.758, 0.221 + 0.66 * h, 0.063, 0.097)
        if not m.L:
            turn(m, "shade", x, 0.758, 0.172 + h, 0.006, 0.051)
    for j in range(3):
        m.slab("peach", -0.278, 0.438, 0.17 + j * 0.124, 0.423, 0.23, 0.119)
    medallion(m, "jade", 0.252, 0.309, 0.365, 0.194, 0.349)
    medallion(m, "plaster", 0.252, 0.298, 0.365, 0.15)
    medallion(m, "jade", 0.252, 0.289, 0.365, 0.114)


def herbal(m):
    # Dark glass apothecary jars on a pair of restrained illuminated plinths.
    for j, (x, w, h) in enumerate([(-0.247, 0.657, 0.676), (0.329, 0.428, 0.938)]):
        m.slab("shade", x, 0.61, 0, w, 0.556, h)
        m.slab("glow", x, 0.61, h - 0.042, w + 0.016, 0.572, 0.021)
        m.slab("brass", x, 0.61, h, w + 0.026, 0.586, 0.018)
        for i in range(3 - j):
            u = x + (i - 1 + j / 2) * 0.191
            k = 0.152 + (j + i % 2) * 0.063
            turn(m, "green" if i % 2 else "oak", u, 0.57, h + 0.018, k, 0.08)
            turn(m, "chalk", u, 0.57, h + 0.043, k * 0.503, 0.082)
            turn(m, "brass", u, 0.57, h + 0.018 + k, 0.041, 0.078)
    bouquet(m, -0.372, 0.781, 0.694, 0.454, False)


def humidor(m):
    # Humidor trays with lighter bands around each row of tightly packed tubes.
    for j, z in rack(m, (0.388, 0.792, 1.196, 1.60), 0.523):
        for k in (-1, 1):
            x = k * 0.276
            m.slab("shade", x, 0.639, z, 0.524, 0.407, 0.21)
            for i in range(4 if m.L else 7):
                u = x + (i - (1.5 if m.L else 3)) * (0.118 if m.L else 0.069)
                m.pane(
                    "ochre" if (j + k) % 3 == 0 else "oak", u - 0.027, u + 0.027, 0.432, z + 0.013, z + 0.206
                )
            m.slab("honey" if j % 2 else "wine", x, 0.424, z + 0.14, 0.501, 0.021, 0.034)
            if not m.L:
                m.slab("brass", x, 0.372, z + 0.022, 0.522, 0.025, 0.034)


def paint(m):
    z = table(m, 0.422)
    for i, c in enumerate(("rust", "ochre", "honey", "sage", "jade", "indigo")):
        x = (i - 2.5) * 0.185
        for j in range(5):
            m.pane(
                c if j % 2 == 0 else ("peach", "chalk", "plaster", "slate")[j // 2],
                x - 0.09,
                x + 0.09,
                0.863,
                z + 0.628 + j * 0.17,
                z + 0.788 + j * 0.17,
            )
    for i in range(3):
        x = (i - 1) * 0.366
        for j in range(2 if i == 0 else 1):
            bottom = z + j * 0.355
            turn(m, "silver", x, 0.528, bottom, 0.349, 0.161)
            turn(m, ("indigo", "green", "wine")[(i + j) % 3], x, 0.528, bottom + 0.029, 0.286, 0.165)
            if not m.L:
                medallion(m, "chalk", x, 0.346, bottom + 0.164, 0.075)
                m.slab("silver", x, 0.511, bottom + 0.357, 0.143, 0.041, 0.018)


def kitchen(m):
    # Cabinet run with a contrasting worktop, sink and arched mixer tap.
    m.slab("shade", 0, 0.57, 0, 1.103, 0.574, 0.728)
    for i in range(3):
        x = (i - 1) * 0.37
        m.slab("jade", x, 0.273, 0.053, 0.351, 0.056, 0.667)
        m.slab("brass", x, 0.221, 0.593, 0.193, 0.067, 0.029)
        m.slab("chalk", x, 0.826, 1.364, 0.354, 0.244, 0.576)
        m.slab("brass", x, 0.683, 1.426, 0.172, 0.061, 0.022)
        if not m.L:
            m.pane("green", x - 0.141, x + 0.141, 0.243, 0.097, 0.55)
            m.pane("plaster", x - 0.142, x + 0.142, 0.701, 1.518, 1.894)
    m.slab("plaster", 0, 0.573, 0.716, 1.19, 0.723, 0.055)
    m.slab("shade", 0.04, 0.533, 0.771, 0.458, 0.324, 0.008)
    turn(m, "silver", 0.229, 0.773, 0.772, 0.274, 0.021)
    m.rail("silver", (0.229, 0.773, 1.046), (0.091, 0.561, 1.046), 0.022)
    turn(m, "silver", 0.091, 0.561, 0.987, 0.076, 0.022)
    turn(m, "oak", -0.365, 0.616, 0.771, 0.237, 0.091, 0.117)


def guitar(m):
    # Paired acoustic bodies cut to a waist, with wood necks, sound holes,
    # bridge pins, fingerboards and tuning pegs on a low stand.
    m.slab("iron", 0, 0.62, 0, 1.17, 0.491, 0.153)
    half = [
        (0, 0),
        (0.139, 0.015),
        (0.205, 0.085),
        (0.229, 0.195),
        (0.201, 0.275),
        (0.147, 0.355),
        (0.163, 0.437),
        (0.179, 0.519),
        (0.139, 0.605),
        (0.057, 0.634),
    ]
    body = half + [(-x, z) for x, z in half[-1:0:-1]]
    for i, x in enumerate((-0.274, 0.274)):
        y = 0.408
        z = 0.153 + i * 0.19
        if i:
            m.slab("oak", x, 0.561, 0.153, 0.446, 0.32, 0.19)
        silhouette(m, "honey" if i else "ochre", x, y, z, body, 0.193)
        medallion(m, "brass", x, y - 0.017, z + 0.376, 0.083)
        medallion(m, "shade", x, y - 0.031, z + 0.376, 0.069)
        m.slab("iron", x, y - 0.013, z + 0.452, 0.084, 0.071, 0.715)
        m.slab("shade", x, y - 0.019, z + 0.196, 0.179, 0.059, 0.039)
        m.slab("oak", x, y, z + 1.165, 0.108, 0.071, 0.182)
        if not m.L:
            for j in range(3):
                m.slab("silver", x, y, z + 1.199 + 0.055 * j, 0.182, 0.028, 0.017)
                m.slab("chalk", x + 0.022 * (j - 1), y - 0.055, z + 0.215, 0.004, 0.006, 0.979)
            for j in range(8):
                m.pane("silver", x - 0.042, x + 0.042, y - 0.051, z + 0.527 + j * 0.08, z + 0.533 + j * 0.08)


def toys(m):
    # Bears with inset ears beside a small engine and stack of blocks.
    for j, z in rack(m, (0.191, 0.792, 1.414)):
        if j == 1:
            m.slab("rust", 0, 0.536, z + 0.118, 0.744, 0.251, 0.156)
            m.slab("indigo", 0.235, 0.536, z + 0.272, 0.238, 0.264, 0.183)
            m.slab("honey", 0.235, 0.536, z + 0.455, 0.297, 0.312, 0.054)
            turn(m, "jade", -0.204, 0.558, z + 0.266, 0.169, 0.044, 0.081)
            for x in (-0.248, 0, 0.249):
                medallion(m, "shade", x, 0.378, z + 0.1, 0.093)
                if not m.L:
                    medallion(m, "honey", x, 0.355, z + 0.10, 0.031)
            continue
        x = 0.228 if not j else -0.23
        c = "honey" if j else "peach"
        medallion(m, c, x, 0.481, z + 0.159, 0.152, 0.194)
        for sign in (-1, 1):
            medallion(m, c, x + 0.128 * sign, 0.49, z + 0.473, 0.064, 0.087)
        medallion(m, c, x, 0.431, z + 0.366, 0.162, 0.175)
        medallion(m, "chalk", x, 0.411, z + 0.321, 0.071)
        medallion(m, "shade", x, 0.398, z + 0.342, 0.025)
        for sign in (-1, 1):
            medallion(m, "iron", x + 0.065 * sign, 0.416, z + 0.389, 0.018)
        for i in range(3):
            m.slab(("coral", "jade", "indigo")[i], -x, 0.557, z + 0.148 * i, 0.386 - 0.096 * i, 0.191, 0.14)


def luggage(m):
    for i, (x, z, w, c) in enumerate(
        [(-0.251, 0, 0.594, "indigo"), (0.312, 0, 0.491, "rust"), (-0.227, 0.949, 0.484, "oak")]
    ):
        y = 0.523 if i != 1 else 0.402
        h = 0.9 if i == 0 else 0.665
        for sign in (-1, 1):
            medallion(m, "iron", x + sign * w * 0.349, y - 0.127, z + 0.049, 0.045, 0.097)
            m.slab("silver", x + sign * 0.114, y + 0.136, z + h, 0.018, 0.038, 0.282)
            m.slab("brass", x + sign * w * 0.313, y - 0.17, z + 0.082, 0.024, 0.041, h - 0.042)
        m.slab(c, x, y, z + 0.067, w, 0.339, h - 0.027)
        m.slab("iron", x, y + 0.136, z + h + 0.254, 0.256, 0.05, 0.045)
        m.slab("plaster", x, y - 0.181, z + h * 0.76, 0.146, 0.037, 0.06)
        if not m.L:
            for j in range(-2, 3):
                m.slab(
                    "shade" if i == 2 else "slate",
                    x + j * 0.054,
                    y - 0.174,
                    z + 0.17,
                    0.021,
                    0.022,
                    h * 0.461,
                )


def tailor(m):
    # A pair of dress forms, with a full skirt on the lower one and lapels
    # and an open collar on the waistcoat.
    for j, x in enumerate((-0.266, 0.282)):
        z = 0.872 + j * 0.269
        turn(m, "shade", x, 0.572, 0, 0.043, 0.195)
        turn(m, "brass", x, 0.572, 0.043, z, 0.024)
        c = "slate" if j else "wine"
        turn(m, c, x, 0.572, z, 0.422, 0.124, 0.215)
        turn(m, c, x, 0.572, z + 0.422, 0.086, 0.215, 0.074)
        turn(m, "peach", x, 0.572, z + 0.49, 0.137, 0.068, 0.055)
        turn(m, "brass", x, 0.572, z + 0.624, 0.055, 0.038, 0.018)
        turn(m, c, x, 0.572, z - (0.207 if j else 0.615), 0.207 if j else 0.615, 0.186 if j else 0.268, 0.124)
        turn(m, "brass" if not j else "iron", x, 0.572, z, 0.038, 0.133, 0.14)
        m.add(
            "chalk",
            [(x - 0.082, 0.36, z + 0.455), (x, 0.393, z + 0.215), (x + 0.082, 0.36, z + 0.455)],
            [(0, 1, 2)],
        )
        if not m.L:
            for sign in (-1, 1):
                m.rail(
                    "indigo" if j else "peach",
                    (x + sign * 0.122, 0.376, z + 0.459),
                    (x, 0.394, z + 0.189),
                    0.032,
                    4,
                    0.012,
                )
            for k in range(3):
                medallion(m, "brass", x, 0.401 - k * 0.009, z + 0.066 + k * 0.052, 0.012)


def rolls(m):
    for i in range(6):
        x = (i - 2.5) * 0.18
        h = 1.066 + (i * 5 % 7) * 0.125
        c = ("jade", "honey", "chalk", "plaster", "wine", "indigo")[i]
        turn(m, c, x, 0.731, 0, h, 0.089)
        turn(m, "oak", x, 0.731, h, 0.042, 0.044)
        if not m.L:
            turn(m, "silver", x, 0.731, h * 0.848, 0.055, 0.09)
    for j, n in enumerate((4, 3, 2)):
        for i in range(n):
            x = (i - 0.5 * (n - 1)) * 0.274
            z = 0.138 + 0.241 * j
            medallion(m, ("rust", "peach", "indigo", "silver")[(i + j) % 4], x, 0.218, z, 0.134, 0.386)
            medallion(m, "shade", x, 0.206, z, 0.047)


def bolts(m):
    # Draper's rack. The oval spines of the folded cloth face the aisle.
    # Stagger their edges and leave the occasional gap for a bolt in use.
    m.slab("umber", 0, 0.827, 0.035, 1.14, 0.028, 1.816)
    for side in (-1, 1):
        m.slab("walnut", side * 0.581, 0.509, 0, 0.038, 0.667, 1.905)
    for j in range(5):
        z = 0.086 + j * 0.441
        m.slab("oak", 0, 0.497, z, 1.142, 0.658, 0.034)
        if not m.L:
            m.pane("brass", -0.562, 0.562, 0.167, z + 0.019, z + 0.027)
    shades = ("moss", "linen", "jade", "indigo", "oxhide", "peach", "wine", "chalk")
    for j in range(4):
        for i in range(3):
            n = 2 if m.L else 3 + int((j + 2 * i) % 4 != 1)
            for k in range(n):
                x = (i - 1) * 0.372 + 0.008 * ((i + 5 * k + j) % 3 - 1)
                y = 0.201 + 0.019 * ((k + 2 * j + i) % 4)
                h = 0.166 if m.L else 0.091
                z = 0.12 + j * 0.441 + k * h
                c = shades[(5 * j + 2 * k + i) % len(shades)]
                if m.L:
                    m.slab(c, x, y + 0.252, z, 0.34, 0.504, h - 0.008)
                    continue
                profile = ((0.023, 0), (0.54, 0), (0.54, h), (0.023, h), (0, 0.069), (0, 0.022))
                m.sweep(c, *[[(x + s, y + d, z + v) for d, v in profile] for s in (-0.171, 0.171)])
                if (i + k + j) % 3 == 1:
                    m.pane("parchment", x + 0.065, x + 0.128, y - 0.002, z + 0.018, z + 0.054)


def cutting(m):
    # Cutting bench with a length of cloth spilling over its near edge.
    # The cut edge curls and falls in loose folds beneath the work surface.
    for x in (-0.51, 0.51):
        for y in (0.248, 0.912):
            m.slab("walnut", x, y, 0, 0.079, 0.079, 0.851)
    m.slab("oak", 0, 0.58, 0.18, 1.018, 0.609, 0.039)
    m.slab("walnut", 0, 0.58, 0.76, 1.116, 0.726, 0.094)
    m.slab("oak", 0, 0.58, 0.85, 1.207, 0.836, 0.067)
    m.rail("moss", (-0.516, 0.752, 1.004), (0.184, 0.752, 1.004), 0.084, 6 if m.L else 12)
    m.rail("linen", (-0.538, 0.752, 1.004), (0.206, 0.752, 1.004), 0.033, 6)
    n = 4 if m.L else 16
    strips = []
    for i in range(n + 1):
        u = i / n
        x = -0.514 + u * 0.696
        wave = sin(24 * u + 0.73) * 0.022
        hem = 0.457 + 0.074 * u + wave * 0.72
        strips.append([
            (x, 0.768, 0.921), (x, 0.175, 0.921), (x, 0.151, 0.898),
            (x, 0.129 + wave, hem + 0.062), (x, 0.128 + wave, hem + 0.043),
            (x, 0.126 + wave, hem),
        ])
    for a, b in zip(strips, strips[1:]):
        for j in range(5):
            m.quad("linen" if j == 3 else "moss", a[j], a[j + 1], b[j + 1], b[j])
    if m.L:
        return
    # Tape along the edge and spools of thread on the free end.
    m.slab("parchment", 0.344, 0.57, 0.919, 0.041, 0.763, 0.004)
    for i in range(12):
        m.slab("umber", 0.335, 0.218 + i * 0.062, 0.923, 0.019, 0.006, 0.002)
    for j, c in enumerate(("oxhide", "indigo", "linen")):
        y = 0.56 + 0.132 * j
        turn(m, "walnut", 0.47, y, 0.917, 0.159, 0.031)
        turn(m, c, 0.47, y, 0.931, 0.129, 0.052, 0.044)


def linens(m):
    m.slab("oak", 0, 0.928, 0, 1.149, 0.085, 1.214)
    for i in range(-2, 3):
        m.slab("plaster", i * 0.214, 0.881, 0.503, 0.199, 0.071, 0.658)
    m.slab("shade", 0, 0.564, 0, 1.158, 0.82, 0.422)
    m.slab("chalk", 0, 0.531, 0.407, 1.154, 0.809, 0.181)
    for x in (-0.271, 0.271):
        m.slab("chalk", x, 0.756, 0.574, 0.495, 0.267, 0.223)
        m.slab("peach", x, 0.582, 0.587, 0.373, 0.149, 0.153)
    m.slab("indigo", 0, 0.317, 0.514, 1.191, 0.443, 0.127)
    m.slab("jade", 0, 0.104, 0.203, 1.185, 0.041, 0.382)
    for i in range(3):
        m.pane("plaster", -0.587, 0.587, 0.081, 0.239 + 0.042 * i, 0.26 + 0.042 * i)


def catch(m):
    # A stack of white plates beside a chilled display, with a tapered
    # whole fish, a separate tail and lemon slices in the serving dish.
    z = table(m, 0.592)
    for i in range(3):
        turn(m, "chalk", -0.349, 0.624, z + i * 0.057, 0.049, 0.143, 0.181)
    turn(m, "silver", 0.191, 0.572, z, 0.122, 0.203, 0.316)
    turn(m, "chalk", 0.191, 0.572, z + 0.119, 0.021, 0.299)
    m.rail("jade", (-0.091, 0.507, z + 0.204), (0.147, 0.507, z + 0.204), 0.023, 7, 0.092)
    m.rail("silver", (0.147, 0.507, z + 0.204), (0.388, 0.507, z + 0.204), 0.092, 7, 0.043)
    silhouette(m, "indigo", 0, 0.488, z + 0.204, [(-0.184, -0.075), (-0.059, 0), (-0.184, 0.068)], 0.038)
    medallion(m, "shade", 0.299, 0.428, z + 0.228, 0.014)
    for x in (0.069, 0.232):
        medallion(m, "honey", x, 0.335, z + 0.186, 0.049)
    for i in range(2):
        turn(m, "green", 0.111 + i * 0.24, 0.831, z + 0.128, 0.299 + i * 0.096, 0.074, 0.056)
        turn(m, "green", 0.111 + i * 0.24, 0.831, z + 0.419 + i * 0.096, 0.161, 0.033)
        turn(m, "plaster", 0.111 + i * 0.24, 0.831, z + 0.218, 0.153, 0.076)


def grill(m):
    # Countertop charbroiler and a copper extraction hood with a dark lip.
    z = table(m, 0.611)
    m.slab("slate", 0, 0.607, z, 1.083, 0.593, 0.157)
    m.slab("rust", 0, 0.606, z + 0.159, 1.052, 0.551, 0.046)
    for i in range(12 if not m.L else 6):
        x = (i - (5.5 if not m.L else 2.5)) * (0.089 if not m.L else 0.178)
        m.slab("iron", x, 0.606, z + 0.201, 0.051, 0.58, 0.032)
    for i in (-1, 0, 1):
        medallion(m, "iron", i * 0.319, 0.264, z + 0.081, 0.051, 0.063)
        for j in (0, 1):
            m.slab("oak" if not j else "ochre", i * 0.308, 0.47 + j * 0.234, z + 0.234, 0.249, 0.167, 0.073)
            if not m.L:
                for k in (-1, 0, 1):
                    m.slab("shade", i * 0.308 + k * 0.07, 0.47 + j * 0.234, z + 0.307, 0.015, 0.153, 0.005)
    m.slab("iron", 0, 0.617, 1.603, 1.132, 0.588, 0.11)
    m.sweep(
        "ochre",
        [(x * 0.566, 0.617 + y * 0.294, 1.71) for x, y in [(-1, -1), (1, -1), (1, 1), (-1, 1)]],
        [(x * 0.249, 0.678 + y * 0.211, 2.061) for x, y in [(-1, -1), (1, -1), (1, 1), (-1, 1)]],
    )
    m.slab("glow", 0, 0.381, 1.584, 0.936, 0.052, 0.029)


def rotisserie(m):
    z = table(m, 0.439)
    m.slab("iron", 0, 0.827, z, 1.121, 0.091, 1.064)
    for x in (-0.538, 0.538):
        m.slab("silver", x, 0.638, z, 0.081, 0.569, 1.081)
        m.slab("glow", x * 0.891, 0.733, z + 0.057, 0.032, 0.039, 0.957)
    m.slab("silver", 0, 0.63, z + 1.022, 1.157, 0.614, 0.124)
    for j in range(3):
        h = z + 0.196 + j * 0.327
        m.rail("silver", (-0.539, 0.568, h), (0.539, 0.568, h), 0.019, 6)
        for i in range(3):
            x = (i - 1) * 0.323
            m.rail(
                "honey" if i == j else "ochre",
                (x - 0.113, 0.569, h),
                (x + 0.113, 0.569, h),
                0.084,
                6 if m.L else 10,
                0.128,
            )
            if not m.L:
                m.rail("oak", (x - 0.138, 0.415, h + 0.03), (x + 0.011, 0.473, h), 0.024, 5, 0.076)
    m.pane("glazing", -0.504, 0.504, 0.391, z + 0.043, z + 1.012)


def cheese(m):
    z = table(m, 0.56)
    for i, (x, h, c) in enumerate([(-0.266, 2, "honey"), (0.277, 3, "chalk")]):
        for k in range(h):
            u = z + k * 0.163
            r = 0.229 - 0.021 * k
            turn(m, c, x, 0.619, u, 0.16, r)
            turn(m, "wine" if not i else "jade", x, 0.619, u + 0.068, 0.056, r + 0.003)
            if not m.L:
                medallion(m, "plaster", x, 0.612 - r, u + 0.078, 0.051)
        # Little price cards on wire stands.
        top = z + h * 0.163
        turn(m, "iron", x, 0.651, top, 0.219, 0.009)
        m.slab("iron", x, 0.624, top + 0.123, 0.224, 0.034, 0.142)
        if not m.L:
            m.pane("chalk", x - 0.069, x + 0.068, 0.606, top + 0.191, top + 0.213)


def sweets(m):
    z = table(m, 0.382)
    for j, w in enumerate((1.152, 0.984, 0.796)):
        h = z + 0.239 * j
        y = 0.36 + 0.238 * j
        m.slab("peach", 0, y, z, w, 0.217, h - z + 0.121)
        m.slab("brass", 0, y - 0.101, h + 0.064, w, 0.041, 0.023)
        for i in range(7 - j):
            x = (i - (6 - j) / 2) * 0.151
            c = ("honey", "wine", "jade", "coral", "oak")[(i + 2 * j) % 5]
            turn(m, c, x, y, h + 0.121, 0.091, 0.055, 0.069)
            if not m.L:
                turn(m, "chalk", x, y, h + 0.211, 0.051, 0.065, 0.024)
    for j in range(5):
        x = 0.19 * (j - 2)
        h = 1.421 + 0.141 * (j % 2)
        turn(m, "chalk", x, 0.928, 0.962, h - 0.962, 0.013)
        medallion(m, "coral" if j % 2 else "honey", x, 0.884, h, 0.105, 0.071)
        if not m.L:
            medallion(m, "chalk", x, 0.864, h, 0.061)


def paper(m):
    # Tiered print racks, different coloured covers and pictorial inserts.
    for j in range(4):
        y = 0.293 + j * 0.148
        z = 0.162 + j * 0.378
        m.slab("shade", 0, y + 0.079, 0, 1.148, 0.136, z + 0.317)
        for i in range(3):
            x = (i - 1) * 0.369
            c = ("jade", "wine", "plaster", "honey", "indigo")[(i + j * 2) % 5]
            m.slab(c, x, y, z, 0.331, 0.052, 0.423)
            m.pane("chalk", x - 0.141, x + 0.091, y - 0.032, z + 0.334, z + 0.389)
            if not m.L:
                m.pane("peach", x - 0.131, x + 0.126, y - 0.032, z + 0.117, z + 0.289)
                m.pane("iron", x - 0.122, x + 0.078, y - 0.034, z + 0.079, z + 0.093)
        m.slab("brass", 0, y - 0.056, z + 0.061, 1.15, 0.038, 0.034)


def upholstered(m, x, y, z, w, d, h, finish):
    # Sewn cushions with clipped corners.
    r = min(0.053, h * 0.28)
    silhouette(
        m,
        finish,
        x,
        y - d / 2,
        z,
        [
            (-w / 2 + r, 0),
            (w / 2 - r, 0),
            (w / 2, r),
            (w / 2, h - r),
            (w / 2 - r, h),
            (-w / 2 + r, h),
            (-w / 2, h - r),
            (-w / 2, r),
        ],
        d,
    )


def waiting(m):
    # Linked seats with a magazine and a folding privacy screen.
    m.slab("iron", 0, 0.586, 0.298, 1.138, 0.112, 0.087)
    for i in (-1, 1):
        x = i * 0.284
        m.slab("silver", i * 0.428, 0.59, 0.042, 0.063, 0.092, 0.278)
        m.slab("iron", i * 0.428, 0.59, 0, 0.085, 0.568, 0.053)
        upholstered(m, x, 0.529, 0.375, 0.508, 0.48, 0.092, "green")
        upholstered(m, x, 0.763, 0.463, 0.494, 0.083, 0.409, "green")
        if not m.L:
            m.slab("silver", i * 0.547, 0.586, 0.307, 0.032, 0.041, 0.246)
            m.slab("oak", i * 0.547, 0.546, 0.548, 0.052, 0.303, 0.037)
            m.slab("plaster", x, 0.713, 0.487, 0.43, 0.022, 0.016)
    m.slab("parchment", 0.243, 0.481, 0.467, 0.217, 0.306, 0.029)
    m.slab("indigo", 0.231, 0.49, 0.495, 0.213, 0.291, 0.014)
    for i in range(3):
        x = -0.301 + 0.249 * i
        m.slab("silver", x, 0.969, 0.04, 0.246, 0.061, 1.71)
        m.slab("chalk", x, 0.925, 0.08, 0.221, 0.028, 1.65)
        if not m.L:
            m.slab("seafoam", x, 0.905, 1.287, 0.217, 0.016, 0.082)


def rehab(m):
    # Split treatment bench, bolsters and exercise equipment.
    for i in (-1, 1):
        m.slab("oak", 0, 0.609 + i * 0.321, 0.034, 0.834, 0.068, 0.079)
        for j in (-1, 1):
            m.slab("oak", j * 0.355, 0.609 + i * 0.321, 0, 0.066, 0.072, 0.512)
        m.rail("silver", (-0.341, 0.609 + i * 0.321, 0.108), (0.341, 0.609 + i * 0.321, 0.506), 0.022, 6)
    upholstered(m, 0, 0.489, 0.493, 0.842, 0.712, 0.131, "seafoam")
    upholstered(m, 0, 0.954, 0.493, 0.842, 0.211, 0.131, "seafoam")
    medallion(m, "chalk", -0.204, 0.257, 0.72, 0.095, 0.531)
    medallion(m, "chalk", 0.01, 0.263, 0.72, 0.095, 0.531)
    if not m.L:
        for x in (-0.204, 0.01):
            medallion(m, "plaster", x, 0.247, 0.72, 0.056)
    # Wall bars and compact hand weights.
    for x in (-0.437, 0.437):
        m.slab("oak", x, 1.056, 0, 0.067, 0.059, 1.924)
    for j in range(7):
        m.rail("honey", (-0.417, 1.045, 0.788 + j * 0.167), (0.417, 1.045, 0.788 + j * 0.167), 0.026, 7)
    for j in range(2):
        z = 0.692 + j * 0.127
        m.rail("silver", (0.202, 0.472, z), (0.357, 0.472, z), 0.021, 6)
        for x in (0.167, 0.341):
            m.rail("jade", (x, 0.472, z), (x + 0.05, 0.472, z), 0.071, 6)


def vet(m):
    # Low walk-on scale at check-in. An animal carrier belongs with its owner.
    reception(m)
    m.slab("slate", 0, 0.224, 0, 0.81, 0.256, 0.042)
    m.slab("silver", 0, 0.224, 0.042, 0.797, 0.254, 0.009)
    if not m.L:
        m.slab("iron", 0, 0.224, 0.051, 0.741, 0.231, 0.007)
        for i in range(6):
            m.slab("slate", 0, 0.135 + i * 0.035, 0.058, 0.699, 0.009, 0.002)


def consult(m):
    # A reading chair with timber arms and a brass floor lamp.
    for side in (-1, 1):
        for y in (0.312, 0.899):
            m.slab("oak", -0.171 + side * 0.318, y, 0, 0.057, 0.059, 0.524)
        m.slab("oak", -0.171 + side * 0.318, 0.619, 0.509, 0.086, 0.702, 0.061)
    upholstered(m, -0.171, 0.568, 0.235, 0.606, 0.612, 0.149, "peach")
    upholstered(m, -0.171, 0.873, 0.352, 0.625, 0.141, 0.659, "peach")
    upholstered(m, -0.117, 0.745, 0.383, 0.376, 0.108, 0.373, "wine")
    turn(m, "iron", 0.362, 0.75, 0, 0.045, 0.167)
    turn(m, "brass", 0.362, 0.75, 0.039, 1.382, 0.023)
    turn(m, "parchment", 0.362, 0.75, 1.278, 0.273, 0.235, 0.154)
    turn(m, "chalk", 0.362, 0.75, 1.258, 0.021, 0.236)
    turn(m, "oak", 0.385, 0.339, 0, 0.477, 0.08)
    turn(m, "oak", 0.385, 0.339, 0.468, 0.043, 0.206)
    turn(m, "jade", 0.403, 0.344, 0.511, 0.155, 0.063, 0.083)


def drafts(m):
    # Sectional model with roof monitors, a pin-up board and drawing tubes.
    for x in (-0.494, 0.238):
        for sign in (-1, 1):
            m.rail("oak", (x, 0.581 + sign * 0.313, 0.02), (x, 0.581, 0.68), 0.034, 5)
    m.slab("oak", -0.107, 0.593, 0.63, 0.984, 0.713, 0.064)
    m.slab("sage", -0.107, 0.593, 0.69, 0.963, 0.691, 0.02)
    m.slab("chalk", -0.113, 0.535, 0.709, 0.825, 0.47, 0.049)
    for i in range(3):
        x = -0.37 + i * 0.237
        h = 0.149 + (i % 2) * 0.085
        m.slab("plaster", x, 0.572, 0.754, 0.218, 0.328, h)
        silhouette(m, "chalk", x, 0.393, 0.753 + h, [(-0.122, 0), (0.122, 0), (0.092, 0.111)], 0.348)
        if not m.L:
            m.slab("glass", x, 0.398, 0.803, 0.13, 0.021, 0.069)
    m.slab("oak", -0.063, 1.023, 0, 0.976, 0.065, 1.84)
    m.slab("chalk", -0.062, 0.981, 1.179, 0.853, 0.029, 0.589)
    if not m.L:
        for k in range(5):
            m.slab("slate", -0.328 + k * 0.143, 0.959, 1.232, 0.015, 0.016, 0.426)
        for k in range(3):
            m.slab("slate", -0.045, 0.955, 1.23 + 0.184 * k, 0.631, 0.016, 0.012)
    turn(m, "iron", 0.475, 0.487, 0, 0.592, 0.136)
    for i in range(3):
        x = 0.474 + 0.068 * cos(i * 2.095)
        y = 0.481 + 0.068 * sin(i * 2.095)
        turn(m, ("chalk", "parchment", "silver")[i], x, y, 0.59, 0.488 + 0.145 * i, 0.052)


def archive(m):
    # Law reports and card-index drawers.
    m.slab("shade", 0, 0.71, 0, 1.089, 0.42, 1.681)
    for row, z in rack(m, [0.094, 0.542, 0.926, 1.31, 1.694], 0.474):
        if row == 0:
            for i in range(3):
                x = (i - 1) * 0.362
                m.slab("oak", x, 0.493, z, 0.351, 0.289, 0.374)
                m.slab("brass", x, 0.337, z + 0.169, 0.127, 0.031, 0.058)
        elif row < 4:
            for j in range(9 if not m.L else 5):
                w = 0.115 if not m.L else 0.206
                x = -0.517 + (j + 0.5) * w
                h = 0.268 + 0.022 * ((row + j // 3) % 3)
                m.slab(("wine", "green", "indigo")[(row + j // 4) % 3], x, 0.456, z, w - 0.009, 0.219, h)
                m.slab("parchment", x, 0.341, z + h * 0.67, w * 0.76, 0.015, 0.049)
                if not m.L:
                    m.slab("brass", x, 0.341, z + 0.041, w * 0.95, 0.017, 0.012)
    m.slab("oak", 0, 0.606, 1.89, 1.21, 0.51, 0.089)


def shared(m):
    # Bench desk with two screens, coffee and a desk divider.
    for x in (-0.486, 0.486):
        m.slab("iron", x, 0.63, 0, 0.047, 0.504, 0.698)
    m.slab("oak", 0, 0.604, 0.658, 1.177, 0.727, 0.055)
    m.slab("seafoam", 0, 0.963, 0.711, 1.135, 0.052, 0.678)
    for i in (-1, 1):
        monitor(m, i * 0.271, 0.713, 0.483)
    m.slab("silver", 0, 0.46, 0.718, 0.031, 0.324, 0.29)
    if not m.L:
        turn(m, "rust", -0.023, 0.231, 0.714, 0.128, 0.047, 0.063)
        for i in range(4):
            m.slab("plaster", 0.398, 0.853, 0.788 + i * 0.139, 0.216, 0.052, 0.096)


def classroom(m):
    # Map board, a globe on a stand and an open exercise book.
    m.slab("oak", 0, 0.974, 0, 1.133, 0.089, 1.816)
    m.slab("green", 0, 0.909, 0.917, 1.058, 0.053, 0.829)
    m.slab("chalk", 0, 0.874, 0.942, 1.08, 0.059, 0.033)
    if not m.L:
        for i in range(4):
            m.slab(
                "plaster", -0.082 + (i % 2) * 0.135, 0.876, 1.638 - i * 0.116, 0.621 - i * 0.06, 0.018, 0.019
            )
    z = table(m, 0.542)
    turn(m, "brass", -0.292, 0.612, z, 0.091, 0.113, 0.039)
    sphere(m, "glass", -0.292, 0.612, z + 0.271, 0.188)
    turn(m, "brass", -0.292, 0.612, z + 0.445, 0.032, 0.024)
    for s in (-1, 1):
        m.slab("parchment", 0.207 + s * 0.109, 0.494, z, 0.211, 0.288, 0.045)
        m.slab("plaster", 0.207 + s * 0.109, 0.494, z + 0.044, 0.197, 0.265, 0.009)


def sphere(m, paint, x, y, z, r):
    n = 3 if m.L else 6
    for i in range(n):
        a = i * pi / n
        b = (i + 1) * pi / n
        turn(
            m,
            paint,
            x,
            y,
            z - r * cos(a),
            r * (cos(a) - cos(b)),
            max(0.001, r * sin(a)),
            max(0.001, r * sin(b)),
        )


def playroom(m):
    # Low cubbies with fabric bins, a stacker and wooden blocks.
    for j, z in rack(m, [0.045, 0.411, 0.778]):
        if j > 1:
            break
        for i in range(3):
            x = (i - 1) * 0.343
            m.slab(("seafoam", "peach", "ochre", "indigo")[(i + j) % 4], x, 0.568, z, 0.318, 0.319, 0.282)
            m.slab("parchment", x, 0.407, z + 0.165, 0.146, 0.022, 0.046)
    turn(m, "oak", -0.216, 0.57, 0.778, 0.589, 0.032)
    for i in range(5):
        turn(
            m,
            ("jade", "honey", "rust", "seafoam", "indigo")[i],
            -0.216,
            0.57,
            0.778 + i * 0.103,
            0.098,
            0.201 - i * 0.025,
        )
    for i in range(3):
        w = 0.117 - i * 0.018
        m.slab("oak", 0.242, 0.589, 0.778 + 0.119 * i, w * 2, 0.206, 0.116)
        m.slab("coral" if i % 2 else "chalk", 0.242, 0.473, 0.797 + 0.119 * i, w, 0.031, 0.061)


def sparring(m):
    # Heavy bag on a steel cantilever with tie-down straps, pads and a rolled mat.
    m.slab("iron", 0.025, 0.989, 0, 0.119, 0.121, 2.13)
    m.slab("iron", -0.067, 0.748, 2.041, 0.31, 0.61, 0.083)
    m.rail("silver", (-0.061, 0.961, 1.626), (-0.108, 0.474, 2.049), 0.031, 6)
    for i in (-1, 1):
        m.rail("brass", (-0.173, 0.511, 2.051), (-0.173 + i * 0.183, 0.511, 1.652), 0.019, 5)
    turn(m, "wine", -0.173, 0.511, 0.306, 1.365, 0.247)
    for z in (0.377, 1.442):
        turn(m, "iron", -0.173, 0.511, z, 0.123, 0.253)
    turn(m, "chalk", -0.173, 0.511, 1.362, 0.055, 0.252)
    turn(m, "indigo", 0.379, 0.797, 0, 0.958, 0.161)
    turn(m, "plaster", 0.379, 0.797, 0.549, 0.057, 0.166)
    for i in range(3):
        upholstered(m, 0.354, 0.39, 0.148 * i, 0.386, 0.297, 0.148, "iron" if i == 1 else "rust")


def tripod(m, x, y, z):
    for i in range(3):
        a = i * 2 * pi / 3 + 0.491
        m.rail("iron", (x + cos(a) * 0.259, y + sin(a) * 0.259, 0.016), (x, y, z * 0.755), 0.024, 6)
    turn(m, "silver", x, y, z * 0.69, z * 0.31, 0.029)
    m.slab("iron", x, y, z - 0.029, 0.191, 0.127, 0.052)


def camera(m):
    # A portrait camera, barrel lens and bevelled softbox on separate tripods.
    tripod(m, -0.276, 0.453, 1.117)
    m.slab("slate", -0.276, 0.46, 1.125, 0.391, 0.219, 0.239)
    m.slab("iron", -0.318, 0.459, 1.36, 0.183, 0.157, 0.066)
    medallion(m, "iron", -0.247, 0.164, 1.242, 0.134, 0.24)
    medallion(m, "silver", -0.247, 0.156, 1.242, 0.138, 0.044)
    medallion(m, "glass", -0.247, 0.151, 1.242, 0.107)
    if not m.L:
        medallion(m, "seafoam", -0.277, 0.143, 1.29, 0.038)
        turn(m, "silver", -0.144, 0.469, 1.361, 0.038, 0.046)
    tripod(m, 0.255, 0.719, 1.421)
    medallion(m, "iron", 0.255, 0.573, 1.702, 0.351, 0.313)
    medallion(m, "parchment", 0.255, 0.555, 1.702, 0.323, 0.024)
    if not m.L:
        medallion(m, "chalk", 0.255, 0.542, 1.702, 0.283)


def exhibit(m):
    # A raised display plinth with a bronze vessel, label block and hood lighting.
    m.slab("slate", 0, 0.6, 0, 0.906, 0.673, 0.088)
    m.slab("plaster", 0, 0.6, 0.082, 0.859, 0.641, 0.543)
    m.slab("oak", 0, 0.6, 0.617, 1.042, 0.797, 0.085)
    for x in (-0.493, 0.493):
        for y in (0.24, 0.96):
            m.slab("brass", x, y, 0.7, 0.041, 0.039, 1.128)
    m.slab("iron", 0, 0.6, 1.81, 1.044, 0.792, 0.074)
    m.slab("parchment", 0, 0.527, 1.783, 0.717, 0.304, 0.031)
    turn(m, "shade", 0, 0.625, 0.7, 0.061, 0.206)
    for z, h, r, top, paint in [
        (0.756, 0.102, 0.151, 0.117, "brass"),
        (0.854, 0.31, 0.114, 0.283, "green"),
        (1.161, 0.192, 0.283, 0.112, "jade"),
        (1.35, 0.113, 0.112, 0.117, "green"),
        (1.461, 0.054, 0.119, 0.167, "brass"),
    ]:
        turn(m, paint, 0, 0.625, z, h, r, top)
    if not m.L:
        for i in (-1, 1):
            m.rail("brass", (i * 0.131, 0.628, 1.411), (i * 0.321, 0.627, 1.36), 0.027, 6)
            m.rail("brass", (i * 0.321, 0.627, 1.36), (i * 0.261, 0.628, 1.179), 0.027, 6)
        m.slab("chalk", 0.261, 0.298, 0.7, 0.279, 0.101, 0.117)


def pumps(m):
    # Brass beer engine with turned handles, tap badges and a polished drip tray.
    z = table(m, 0.697)
    for x in (-0.349, 0.349):
        turn(m, "brass", x, 0.707, z, 0.522, 0.057)
        turn(m, "brass", x, 0.707, z, 0.068, 0.091)
    m.rail("brass", (-0.407, 0.701, z + 0.514), (0.407, 0.701, z + 0.514), 0.077, 10)
    m.slab("silver", 0, 0.432, z, 0.926, 0.244, 0.036)
    for i, paint in enumerate(("wine", "jade", "indigo", "oak")):
        x = (i - 1.5) * 0.215
        medallion(m, "brass", x, 0.503, z + 0.522, 0.049, 0.166)
        turn(m, "iron", x, 0.531, z + 0.302, 0.214, 0.023)
        turn(m, "oak", x, 0.554, z + 0.548, 0.273, 0.026, 0.051)
        medallion(m, "brass", x, 0.443, z + 0.687, 0.088, 0.098)
        medallion(m, paint, x, 0.434, z + 0.687, 0.073)
        if not m.L:
            medallion(m, "parchment", x, 0.425, z + 0.687, 0.037)
            m.slab("slate", x, 0.423, z + 0.035, 0.131, 0.167, 0.009)
    for x in (-0.46, 0.463):
        turn(m, "silver", x, 0.611, z, 0.204, 0.056, 0.083)


def curio(m):
    # An astronomical dial and a crystal ball on a draped table.
    z = table(m)
    m.slab("indigo", 0, 0.624, z, 1.156, 0.662, 0.037)
    m.slab("indigo", 0, 0.299, 0.098, 1.154, 0.054, z - 0.067)
    turn(m, "brass", -0.126, 0.517, z + 0.032, 0.11, 0.202, 0.122)
    sphere(m, "seafoam", -0.126, 0.517, z + 0.326, 0.21)
    m.slab("oak", 0.154, 0.953, 0.005, 0.13, 0.087, 1.444)
    medallion(m, "brass", 0.154, 0.877, 1.433, 0.41, 0.071)
    medallion(m, "indigo", 0.154, 0.863, 1.433, 0.36)
    for j in range(12 if not m.L else 6):
        a = j * pi / (6 if not m.L else 3)
        medallion(m, "parchment", 0.154 + 0.305 * cos(a), 0.846, 1.433 + 0.305 * sin(a), 0.024)
    medallion(m, "honey", 0.154, 0.825, 1.433, 0.126, 0.037)
    medallion(m, "indigo", 0.187, 0.807, 1.461, 0.108, 0.04)
    for j in range(3):
        turn(m, "parchment", 0.283 + j * 0.085, 0.424, z + 0.034, 0.136 + 0.039 * j, 0.032)


def booth(m):
    # Ticket counter with a pass-through slot, round talk grille and a fan of leaflets.
    z = table(m, 0.727)
    for x in (-0.546, 0.546):
        m.slab("brass", x, 0.591, z, 0.051, 0.078, 1.251)
    m.slab("wine", 0, 0.593, 1.846, 1.15, 0.101, 0.206)
    m.slab("silver", 0, 0.596, z + 0.161, 1.054, 0.054, 0.036)
    medallion(m, "brass", 0, 0.543, 1.334, 0.178, 0.071)
    medallion(m, "slate", 0, 0.522, 1.334, 0.139, 0.026)
    if not m.L:
        for i in range(-2, 3):
            m.slab("brass", 0, 0.504, 1.327 + i * 0.043, 0.234 - abs(i) * 0.033, 0.031, 0.017)
    for i in range(5):
        m.slab(
            ("jade", "parchment", "rust", "seafoam", "honey")[i],
            -0.431 + i * 0.061,
            0.398,
            z,
            0.06,
            0.135,
            0.237 - i % 2 * 0.046,
        )
    m.slab("oak", -0.301, 0.315, z, 0.366, 0.063, 0.084)


def postcards(m):
    # Freestanding postcard carousel, souvenir globes and a hanging canvas bag.
    turn(m, "iron", -0.211, 0.554, 0, 0.058, 0.282)
    turn(m, "brass", -0.211, 0.554, 0.047, 1.811, 0.037)
    medallion(m, "iron", -0.211, 0.501, 1.749, 0.133, 0.094)
    medallion(m, "honey", -0.211, 0.493, 1.749, 0.104)
    for j in range(5 if not m.L else 4):
        z = 0.29 + j * (0.263 if not m.L else 0.306)
        width = 0.653
        turn(m, "shade", -0.211, 0.53, z, 0.027, 0.312)
        for i in (-1, 0, 1):
            x = -0.211 + i * 0.218
            m.slab("parchment", x, 0.341, z + 0.026, 0.211, 0.092, 0.213)
            m.slab(
                ("jade", "coral", "indigo", "seafoam", "sage")[(2 * j + i) % 5],
                x,
                0.288,
                z + 0.04,
                0.191,
                0.019,
                0.179,
            )
            if not m.L:
                medallion(m, "honey", x + 0.039, 0.273, z + 0.17, 0.03)
                silhouette(
                    m,
                    "green" if i else "ochre",
                    x,
                    0.266,
                    z + 0.047,
                    [(-0.094, 0), (0.094, 0), (0.094, 0.042), (-0.027, 0.103), (-0.094, 0.039)],
                    0.015,
                )
        m.slab("brass", -0.211, 0.258, z + 0.036, width, 0.023, 0.029)
    m.slab("oak", 0.358, 0.59, 0, 0.409, 0.477, 0.298)
    m.slab("plaster", 0.358, 0.589, 0.293, 0.442, 0.505, 0.053)
    turn(m, "rust", 0.353, 0.533, 0.343, 0.094, 0.168, 0.129)
    sphere(m, "seafoam", 0.353, 0.533, 0.57, 0.183)
    m.slab("oak", 0.359, 0.864, 0, 0.046, 0.054, 1.367)
    m.slab("oak", 0.359, 0.81, 1.348, 0.246, 0.181, 0.044)
    m.slab("parchment", 0.354, 0.691, 0.763, 0.393, 0.118, 0.381)
    for i in (-1, 1):
        m.rail("oak", (0.355 + i * 0.118, 0.643, 1.108), (0.355 + i * 0.087, 0.733, 1.383), 0.018, 5)
    medallion(m, "jade", 0.354, 0.612, 0.965, 0.12, 0.031)
    if not m.L:
        medallion(m, "honey", 0.32, 0.584, 1.009, 0.051, 0.032)


def press(m):
    # Hand press with a screw, handle, platen and piles of stock.
    z = table(m)
    for x in (-0.399, 0.399):
        m.slab("green", x, 0.637, z, 0.094, 0.347, 0.89)
    m.slab("green", 0, 0.638, z + 0.822, 0.92, 0.384, 0.109)
    m.slab("iron", 0, 0.625, z, 0.814, 0.523, 0.056)
    m.slab("green", 0, 0.626, z + 0.461, 0.706, 0.482, 0.092)
    turn(m, "brass", 0, 0.606, z + 0.546, 0.709, 0.056)
    m.rail("iron", (-0.407, 0.606, z + 1.216), (0.407, 0.606, z + 1.216), 0.034, 7)
    for x in (-0.426, 0.426):
        sphere(m, "oak", x, 0.606, z + 1.216, 0.059)
    for j in range(5):
        m.slab(
            "parchment" if j % 2 else "plaster",
            0.018 * (j % 2),
            0.559,
            z + 0.056 + j * 0.051,
            0.599,
            0.446,
            0.049,
        )
    if not m.L:
        for j in range(7):
            turn(m, "silver", 0, 0.606, z + 0.574 + j * 0.036, 0.013, 0.061)


def coldcase(m):
    # Lit upright fridge with a drop-in compressor and several drink sizes.
    m.slab("glass", 0, 0.713, 0, 1.081, 0.568, 1.917)
    m.slab("iron", 0, 0.448, 0, 1.131, 0.257, 0.265)
    m.slab("silver", 0, 0.602, 1.812, 1.16, 0.63, 0.206)
    m.slab("parchment", 0, 0.274, 1.855, 1.051, 0.04, 0.119)
    for j in range(4):
        z = 0.266 + 0.381 * j
        m.slab("silver", 0, 0.433, z, 1.112, 0.329, 0.03)
        n = 6 if not m.L else 4
        step = 1.026 / n
        for i in range(n):
            x = (i - (n - 1) / 2) * step
            paint = ("jade", "honey", "coral", "seafoam", "wine", "plaster", "indigo")[(j * 2 + i // 2) % 7]
            h = 0.229 + 0.017 * ((i // 2 + j) % 3)
            if m.L:
                m.slab(paint, x, 0.357, z + 0.031, step * 0.875, 0.164, h)
            else:
                turn(m, paint, x, 0.379, z + 0.03, h, 0.073, 0.065)
                turn(m, "parchment", x, 0.379, z + 0.097, 0.089, 0.074)
                turn(m, "silver", x, 0.379, z + 0.027 + h, 0.045, 0.062, 0.036)
    for x in (-0.541, 0, 0.541):
        m.slab("iron", x, 0.254, 0.254, 0.046, 0.09, 1.577)
    if not m.L:
        m.slab("silver", 0.054, 0.199, 0.873, 0.028, 0.088, 0.369)
        for i in range(5):
            m.slab("slate", 0, 0.307, 0.053 + 0.037 * i, 0.97, 0.032, 0.016)


def bowl(m, x, y, z, r, food):
    turn(m, "chalk", x, y, z, r * 0.542, r * 0.52, r)
    turn(m, food, x, y, z + r * 0.541, r * 0.153, r * 0.94, r * 0.63)
    if not m.L:
        for j in range(4):
            a = j * 1.57
            turn(
                m,
                "sage" if j % 2 else "parchment",
                x + 0.411 * r * cos(a),
                y + 0.475 * r * sin(a),
                z + 0.671 * r,
                0.156 * r,
                0.156 * r,
            )


def banchan(m):
    # Sizzling stone pot on a trivet, rice, pickles, small dishes and metal chopsticks.
    z = table(m, 0.481)
    turn(m, "oak", -0.087, 0.667, z, 0.056, 0.224)
    turn(m, "iron", -0.087, 0.667, z + 0.055, 0.162, 0.146, 0.217)
    turn(m, "rust", -0.087, 0.667, z + 0.216, 0.041, 0.201)
    turn(m, "parchment", -0.073, 0.664, z + 0.251, 0.032, 0.108)
    turn(m, "honey", -0.068, 0.663, z + 0.282, 0.029, 0.067, 0.049)
    for j, (x, y) in enumerate(
        [(-0.381, 0.736), (-0.419, 0.473), (-0.182, 0.376), (0.076, 0.394), (0.29, 0.513)]
    ):
        bowl(m, x, y, z, 0.113, ("parchment", "jade", "rust", "sage", "ochre")[j])
    turn(m, "silver", 0.311, 0.754, z, 0.143, 0.112, 0.127)
    turn(m, "chalk", 0.311, 0.754, z + 0.141, 0.036, 0.122, 0.074)
    for x in (0.479, 0.514):
        m.rail("silver", (x, 0.36, z + 0.012), (x, 0.809, z + 0.012), 0.011, 6)


def spit(m):
    # Rotating vertical grill in a three-sided steel hood.
    z = table(m, 0.517)
    m.slab("silver", -0.146, 0.805, z, 0.748, 0.149, 1.231)
    m.slab("iron", -0.146, 0.592, z + 1.186, 0.787, 0.592, 0.085)
    m.slab("iron", -0.146, 0.608, z, 0.78, 0.591, 0.063)
    for j in range(5):
        m.slab("rust", -0.132, 0.71, z + 0.124 + j * 0.196, 0.652, 0.06, 0.164)
    turn(m, "silver", -0.148, 0.493, z + 0.06, 1.135, 0.029)
    for i in range(9):
        r = 0.127 + i * 0.012
        turn(m, ("oak", "ochre", "peach")[i % 3], -0.148, 0.493, z + 0.146 + i * 0.103, 0.105, r, r + 0.019)
    for j in range(6):
        turn(m, "parchment" if j % 2 else "honey", 0.372, 0.621, z + 0.055 * j, 0.054, 0.176)


def brunch(m):
    # A griddle stack with butter and fruit, a coffee service and a syrup flask.
    z = table(m, 0.486)
    turn(m, "chalk", -0.13, 0.467, z, 0.047, 0.191, 0.269)
    for j in range(5):
        x = -0.127 + 0.012 * cos(j * 1.53)
        turn(m, "honey", x, 0.477, z + 0.044 + j * 0.047, 0.047, 0.173)
        turn(m, "ochre", x, 0.477, z + 0.079 + j * 0.047, 0.014, 0.167)
    m.slab("parchment", -0.149, 0.48, z + 0.282, 0.092, 0.114, 0.049)
    for j in range(3):
        sphere(m, "wine", 0.072, 0.407 + 0.068 * j, z + 0.074, 0.038)
    turn(m, "slate", -0.369, 0.765, z, 0.034, 0.179)
    turn(m, "seafoam", -0.369, 0.765, z + 0.031, 0.184, 0.095, 0.127)
    turn(m, "shade", -0.369, 0.765, z + 0.214, 0.009, 0.114)
    medallion(m, "seafoam", -0.495, 0.742, z + 0.144, 0.071, 0.046)
    turn(m, "oak", 0.329, 0.731, z, 0.261, 0.123, 0.102)
    turn(m, "silver", 0.329, 0.731, z + 0.257, 0.086, 0.103, 0.064)
    m.slab("iron", 0.371, 0.731, z + 0.339, 0.197, 0.093, 0.043)
    if not m.L:
        bowl(m, 0.331, 0.399, z, 0.148, "coral")


def simmer(m):
    # Twin broth pan on a portable burner, ladle, greens and stacked plates.
    z = table(m, 0.46)
    m.slab("iron", -0.118, 0.601, z, 0.632, 0.541, 0.116)
    medallion(m, "silver", 0.076, 0.282, z + 0.054, 0.049, 0.056)
    turn(m, "silver", -0.118, 0.594, z + 0.116, 0.166, 0.22, 0.29)
    turn(m, "rust", -0.118, 0.594, z + 0.28, 0.026, 0.264)
    for x in (-0.42, 0.179):
        m.slab("iron", x, 0.604, z + 0.209, 0.121, 0.077, 0.036)
    m.slab("silver", -0.121, 0.596, z + 0.301, 0.018, 0.554, 0.024)
    for j in range(6):
        a = j * 1.047
        turn(
            m,
            ("parchment", "sage", "coral")[j % 3],
            -0.121 + 0.172 * cos(a),
            0.591 + 0.155 * sin(a),
            z + 0.306,
            0.049,
            0.066,
        )
    m.rail("silver", (-0.264, 0.681, z + 0.31), (-0.439, 0.801, z + 0.744), 0.017, 6)
    for i in range(4):
        turn(m, "chalk", 0.386, 0.652, z + 0.061 * i, 0.044, 0.123, 0.171)
    bowl(m, 0.347, 0.365, z, 0.122, "sage")


def salad(m):
    # Stainless inserts under a sneeze guard, prep bowls and a paper tub dispenser.
    z = table(m)
    for x in (-0.54, 0.54):
        m.slab("silver", x, 0.584, z, 0.037, 0.042, 0.769)
    m.slab("silver", 0, 0.567, z + 0.747, 1.153, 0.316, 0.052)
    m.slab("parchment", 0, 0.417, z + 0.702, 0.873, 0.066, 0.05)
    for j in range(2):
        for i in range(3):
            x = -0.374 + 0.264 * i
            y = 0.429 + 0.297 * j
            h = z + 0.145 * j
            m.slab("silver", x, y, z, 0.255, 0.28, 0.106 + 0.145 * j)
            turn(
                m,
                ("sage", "coral", "green", "honey", "wine", "seafoam")[j * 3 + i],
                x,
                y,
                h + 0.101,
                0.071,
                0.124,
                0.081,
            )
            if not m.L:
                for s in (-1, 1):
                    turn(m, "parchment" if j else "green", x + s * 0.063, y - 0.031, h + 0.154, 0.046, 0.041)
    for j in range(6):
        turn(m, "chalk" if j % 2 else "parchment", 0.384, 0.576, z + 0.071 * j, 0.097, 0.084, 0.123)


DISPLAYS = [
    postcards,
    press,
    coldcase,
    banchan,
    spit,
    brunch,
    simmer,
    salad,
    sparring,
    camera,
    exhibit,
    pumps,
    curio,
    booth,
    waiting,
    rehab,
    vet,
    consult,
    drafts,
    archive,
    shared,
    classroom,
    playroom,
    motors,
    storage,
    listings,
    cinema,
    arcade,
    tattoo,
    beauty,
    spa,
    yoga,
    herbal,
    humidor,
    paint,
    kitchen,
    guitar,
    toys,
    luggage,
    tailor,
    rolls,
    bolts,
    cutting,
    linens,
    catch,
    grill,
    rotisserie,
    cheese,
    sweets,
    paper,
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
