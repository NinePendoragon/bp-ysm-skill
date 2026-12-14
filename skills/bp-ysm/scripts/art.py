"""Base pixel-art swatches. All RGB values are in display space."""

from PIL import Image, ImageDraw, ImageOps
from settings import cfg


def rgb(x):
    return tuple(bytes.fromhex(x)) if type(x) == str else x


def mix(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(rgb(a), rgb(b)))


hair = "d5cfe8"
lilac = "a898cd"
shade = "837cb1"
pearl = "fff2df"
night = "1c2335"
ink = "101322"
violet = "494697"
grass = "b7bc39"
gold = "d5a555"
plum = "48204c"
art = {}


def new(key, w, h, c):
    im = Image.new("RGBA", (w, h), rgb(c))
    art[key] = im
    return ImageDraw.Draw(im)


def poly(d, c, *points):
    d.polygon(points, fill=rgb(c))


def box(d, c, *r):
    d.rectangle(r, fill=rgb(c))


def line(d, c, *points, w=1):
    d.line(points, fill=rgb(c), width=w)


def disk(d, c, x, y, r):
    d.ellipse((x - r, y - r, x + r, y + r), fill=rgb(c))


def bands(d, w, *pairs):
    y = 0
    for k, c in pairs:
        box(d, c, 0, y, w, k)
        y = k + 1


def mirror(key):
    art[key + "M"] = ImageOps.mirror(art[key])


d = new("back", 48, 38, "c8c3e3")
for j in range(7):
    x = j * 8
    poly(d, "aca2d5", (x - 8, 25), (24, 12), (x, 30))
poly(d, "9a90c6", (0, 18), (13, 24), (24, 19), (34, 25), (47, 17), (47, 38), (0, 38))
poly(d, "8389b9", (0, 29), (12, 32), (33, 31), (47, 23), (47, 38), (0, 38))
skin = "ffe4d3"
neckshade = "eec0b1"
neckmid = "f8d2bf"


# Use distance from the centreline in model units across the three UV islands.
def neckline(distance):
    return "fad9c8" if distance > 1.06 else skin


# Paint makeup in head space so it sits just under the eyes, above the rims.
d = new("cheek", 84, 84, "ffeddf")
for j in range(84):
    for i in range(84):
        x = abs((i + 0.5) / 12 - 3.5)
        y = 38.7 - (j + 0.5) / 12
        c = "ffeddf"
        if x > 3.23:
            c = "ffddcf"
        if y > 35.1:
            c = "ffd5c6"
        if y > 35.55:
            c = "f7bdb7"
        if y < 31.86:
            c = "ffe2d3"
        if y > 33.15 and x > 3.0:
            c = mix(c, "cc717f", 0.38)
        if 34.46 < y < 34.85 and x > 1.35:
            c = "eeaaa3"
        r = ((x - 2.46) / 1.10) ** 2 + ((y - 32.56 - 0.06 * (x - 2.46)) / 0.41) ** 2
        if cfg["blush"] and r < 1.26:
            c = mix(
                c,
                "ff8386",
                0.12 if r > 1 else 0.24 if r > 0.57 else 0.39 if r > 0.2 else 0.51,
            )
        d.point((i, j), rgb(c))
for x in (8, 12, 16) if cfg["blush"] else ():
    for i, j in [(x, 74), (x + 1, 73)]:
        for u in [i, 83 - i]:
            d.point((u, j), rgb("ef8f8f"))
# Symmetric even-width mouth. Explicit pairs avoid line rasterisation bias.
d = new("smile", 16, 7, (0, 0, 0, 0))
for x, y, c in [(4, 3, "e7a09d"), (5, 3, "de9292"), (6, 4, "d98689"), (7, 4, "d98689")]:
    for u in (x, 15 - x):
        d.point((u, y), rgb(c))
d = new("round", 108, 58, (0, 0, 0, 0))
for x in [23, 84]:
    d.ellipse((x - 21, 7, x + 21, 48), outline=rgb("9a7060"), width=2)
    d.arc((x - 21, 7, x + 21, 48), 10, 166, fill=rgb("ce9370"), width=2)
    line(d, "ffe29f", (x - 16, 16), (x - 11, 11), w=2)
line(d, "855b48", (44, 26), (49, 23), (58, 23), (63, 26), w=2)
line(d, "91614a", (0, 24), (4, 24), w=2)
line(d, "91614a", (103, 24), (107, 24), w=2)
# Both eyes reflect the same light. Mirror the eye makeup only.
d = new("ruby", 18, 26, "53152e")
bands(
    d,
    18,
    (4, "35132a"),
    (8, "59132b"),
    (12, "8b152d"),
    (17, "af142e"),
    (21, "de2a3f"),
    (25, "f86358"),
)
for x in [0, 17]:
    line(d, "41142a", (x, 0), (x, 17))
    line(d, "891937", (x, 18), (x, 23))
for i in [1, 16]:
    line(d, "71122c", (i, 7), (i, 15))
box(d, "56132d", 4, 3, 13, 15)
box(d, "56132d", 6, 16, 11, 17)
box(d, "2f1126", 6, 2, 11, 14)
box(d, "361027", 7, 15, 10, 15)
box(d, "e63544", 3, 17, 4, 20)
box(d, "fa5054", 12, 19, 14, 21)
box(d, "ff976e", 10, 22, 13, 23)
line(d, "ffbe89", (6, 23), (9, 23))
box(d, "ffdfc3", 12, 6, 14, 8)
box(d, "fffefa", 11, 6, 13, 8)
box(d, "fffefa", 12, 5, 13, 8)
d.point((13, 9), rgb("ffcebb"))
box(d, "fff2e6", 3, 16, 5, 18)
box(d, "fffcf2", 4, 16, 5, 17)
d.point((3, 18), rgb("ff9994"))
d.point((6, 15), rgb("ffa596"))
d = new("white", 22, 22, "fffaf4")
bands(d, 22, (2, "633548"), (4, "cb8d91"), (6, "ecd0d1"), (8, "f9eae5"))
poly(d, "ad5665", (0, 0), (4, 0), (2, 4), (0, 9))
line(d, "eda59c", (0, 9), (0, 18), (3, 21), (6, 21))
line(d, "fab5a9", (1, 19), (4, 20))
line(d, "ffdbcc", (17, 21), (21, 20))
mirror("white")
d = new("brow", 18, 8, "61526b")
bands(d, 18, (1, "75617f"), (5, "61526b"), (7, "4a364e"))
d = new("neck", 20, 16, neckshade)
for x in range(20):
    distance = abs(x - 9.5) * 2.97 / 20
    for y in range(9, 16):
        # Keep the short chin shadow clear of the V where the two lapels cross.
        c = (
            neckshade
            if y == 9 and distance < 0.9
            else neckmid
            if y <= 10
            else neckline(distance)
        )
        d.point((x, y), rgb(c))
d = new("wrist", 18, 14, "ffddcb")
bands(d, 18, (3, "c98482"), (6, "eaa69d"), (9, "f8c3ad"), (13, "ffddcb"))
poly(d, "ffebd6", (9, 9), (17, 6), (17, 13), (8, 13))
mirror("wrist")
for i in range(4):
    d = new("silk" + str(i), 7, 13, hair)
    bands(
        d,
        7,
        (2, "e3d9f1"),
        (5, "d8d1ed"),
        (7, "cdc5e6"),
        (10, "b7abdd"),
        (12, "9f92ce"),
    )
    box(d, "f6ecff", 1, 4, 3, 4)
    box(d, "f6ecff", 4, 3, 5, 3)
    if i % 2:
        box(d, "c3b8e1", 0, 6, 1, 9)
    if i == 2:
        box(d, "ede8ff", 1, 3, 2, 4)
    poly(d, "c5b9e1", (0, 0), (1, 0), (0, 7))
    poly(d, "a899d4", (0, 8), (1, 10), (2, 12), (0, 12))
    if i == 3:
        bands(d, 7, (4, "c1b6e2"), (8, "a39acc"), (11, "9292c7"), (12, "b2a5db"))
    mirror("silk" + str(i))
# Keep reflected light inside the lock, with a cooler edge and a narrow shine.
for key, base, edge, light in [
    ("flow", "c5bce4", "a69bd0", "e4dff6"),
    ("tip", "b4a8db", "918ac2", "d6c8eb"),
]:
    d = new(key, 10, 22, base)
    poly(d, edge, (0, 0), (2, 0), (1, 13), (3, 21), (0, 21))
    poly(d, light, (6, 0), (9, 0), (9, 5), (7, 15), (6, 12))
    poly(d, "aca1d5", (3, 18), (7, 19), (9, 16), (9, 21), (3, 21))
    if key == "tip":
        box(d, "8c83b7", 0, 20, 9, 21)
    mirror(key)
for i in range(3):
    key = "silk" + str(i)
    d = ImageDraw.Draw(art[key])
    box(d, "eee8fb", 1, 3, 3, 4)
    box(d, "fff9ff", 2, 3, 3, 4)
    box(d, "f7f2ff", 4, 3, 5, 3)
    if i == 1:
        box(d, "e6def6", 4, 4, 5, 5)
    mirror(key)
# Palm and back have different knuckle, finger and sleeve shadows.
for name, base, edge, high in [
    ("knuckles", "ffe4d1", "f2b3a2", "fff1df"),
    ("palm", "ffd0bd", "ec9e96", "ffe0c7"),
    ("handEdge", "ffdfcc", "f4b1a3", "ffeedc"),
]:
    d = new(name, 24, 26, base)
    poly(d, edge, (0, 0), (23, 0), (23, 2), (4, 5), (1, 22), (0, 24))
    poly(d, high, (10, 6), (21, 4), (21, 13), (15, 16), (7, 13))
    box(d, "f9cab6", 0, 25, 23, 25)
    if name == "palm":
        line(d, "e8a49a", (4, 8), (8, 13), (13, 14))
        line(d, "f2b099", (9, 17), (19, 14))
    if name != "handEdge":
        for j in [5, 11, 17]:
            line(d, "f7bcaf", (j, 21), (j, 25))
            box(d, "ffeedd" if name == "knuckles" else "ffdcca", j + 2, 17, j + 4, 19)
    else:
        poly(d, "f7b7a4", (0, 3), (13, 10), (10, 15), (0, 20))
    mirror(name)
d = new("finger", 24, 9, "ffddc9")
box(d, "ffcdb6", 0, 5, 23, 8)
box(d, "efa297", 0, 8, 23, 8)
for j in (0, 6, 12, 18):
    box(d, "f4b5a7", j, 2, j, 8)
    box(d, "ffe9d8", j + 2, 2, j + 4, 3)
    box(d, "ffc8b8", j + 1, 3, j + 4, 5)
mirror("finger")
d = new("fingerEdge", 18, 10, "ffe1ca")
box(d, "ffc8b4", 0, 7, 17, 9)
box(d, "f8b5a3", 0, 9, 17, 9)
box(d, "ffd0b7", 0, 0, 2, 7)
box(d, "ffecd6", 9, 1, 15, 5)
mirror("fingerEdge")
d = new("thumb", 9, 14, "ffe0ca")
poly(d, "f4ae9e", (0, 0), (2, 6), (8, 13), (0, 13))
box(d, "ffcabd", 3, 6, 7, 10)
box(d, "fff0dc", 4, 6, 6, 7)
mirror("thumb")
