"""Build the rig in Bedrock axes, then derive the mirrored Blockbench document."""

import base64
import copy
import json
import uuid
import zipfile
from math import cos, pi, sin

from art import (
    Image,
    ImageDraw,
    art,
    box,
    disk,
    hair,
    line,
    mirror,
    mix,
    neckline,
    new,
    poly,
    rgb,
    shade,
)
from customize import decorate, paint
from settings import assets, cfg, colors, face, out, read, root

reference = read(assets / "rig.json")
joints = reference["joints"]
for folder in ["models", "textures"]:
    (root / folder).mkdir(parents=True, exist_ok=True)
bones = {}


def bone(key, parent=None, p=(0, 0, 0)):
    b = bones[key] = dict(name=key, pivot=list(p))
    if parent:
        b["parent"] = parent
    return key


def v(*a):
    return [round(x, 5) for x in a]


def cube(b, x, y, z, w, h, l, tex, n=None, rot=0, p=None, **faces):
    r = (0, 0, rot) if type(rot) != tuple else rot
    c = dict(origin=v(x - w / 2, y - h / 2, z - l / 2), size=v(w, h, l), uv={})
    if any(r):
        c.update(pivot=v(*(p or (x, y, z))), rotation=v(-r[0], r[1], -r[2]))
    if n:
        faces["north"] = n
    for side in ["north", "south", "west", "east", "up", "down"]:
        t = faces.get(side, tex)
        if t:
            if t not in art:
                new(t, 3, 3, t)
            c["uv"][side] = t
    bones[b].setdefault("cubes", []).append(c)


bone("Root")
for name, parent, y in [
    ("MAllBody", "Root", 15),
    ("AllBody", "MAllBody", 15),
    ("UpBody", "AllBody", 15),
    ("UpperBody", "UpBody", 15),
    ("AllHead", "UpperBody", 23.42),
    ("MHead", "AllHead", 23.42),
    ("Head", "MHead", 23.42),
    ("Hair", "Head", 36.6404),
    ("Face", "Head", 25),
    ("Arm", "UpperBody", 22.1),
    ("DownBody", "AllBody", 15),
    ("Leg", "DownBody", 15),
    ("Skirt", "DownBody", 16),
]:
    bone(name, parent, (0, y, 0))
bone("ViewLocator", "Head", (0, 33.7, -3.5))
bone("ElytraLocator", "UpperBody", (0, 30, 2.4))
bone("BackpackLocator", "UpperBody", (0, 28.4, 2.25))
lo, hi = reference["face"]
cube(
    "Head",
    *((a + b) * 0.5 for a, b in zip(lo, hi)),
    *(b - a for a, b in zip(lo, hi)),
    "f8d3c3",
    "cheek",
    down="f2c9b7",
)
cube("Face", 0, 32.21, -3.55, 0.99 * face["mouth_scale"], 0.46, 0.021, None, "smile")
bone("Glasses", "Face", (0, 33.72, -3.95))
if cfg["glasses"]:
    cube("Glasses", 0, 33.76, -4.335, 7.58, 4.4, 0.035, None, "round")
H = "Hair"
bones[H]["pivot"][2] = 0.15
# Work in native head units. Keep the broadest layers below the ears.
cube(H, 0, 36.11, 0.52, 9.62, 6.15, 7.97, "flow", "silk0", south="back", up="dfdaef")
cube(H, 0, 39.08, 0.31, 8.1, 2.17, 7.16, "ddd7ef", south="d6cee8", up="ebe4f7")
cube(H, 0, 40.38, 0.15, 5.98, 2.29, 5.63, "dbd6ed", up="eee8fa")
cube(H, 0, 32.5, 2.54, 8.85, 2.64, 3.65, "a499cc", south="back")
for s in (-1, 1):
    m = "M" if s > 0 else ""
    cube(
        H,
        s * 3.07,
        39.55,
        -0.36,
        2.65,
        1.86,
        5.94,
        "d5cfe9",
        "e0daf1",
        rot=-s * 26,
        up="ebe6f8",
    )
    cube(
        H,
        s * 4.3,
        37.94,
        0.48,
        1.55,
        3.43,
        6.31,
        "flow" + m,
        "silk1",
        rot=s * 15,
        up="e3ddf0",
    )
    cube(
        H,
        s * 4.96,
        35.27,
        0.53,
        1.44,
        4.42,
        5.62,
        "flow" + m,
        "silk2",
        rot=-s * 4,
        up=hair,
        down=shade,
    )
    cube(
        H,
        s * 4.38,
        33.03,
        1.58,
        1.77,
        3.68,
        4.28,
        "flow" + m,
        "silk3",
        rot=-s * 15,
        down=shade,
    )
    for x, y, z, w, h, r in [
        (3.23, 36.74, 4.17, 2.76, 5.74, 12),
        (3.5, 33.64, 4.3, 1.96, 4.11, -25),
        (1.67, 32.79, 4.21, 2.31, 3.28, -18),
    ]:
        cube(
            H,
            x * s,
            y,
            z,
            w,
            h,
            1.21,
            "ac9dd0",
            south="flow" + m,
            rot=r * s,
            up=hair,
            down=shade,
        )
# Shallow stepped roots, offset fringe tips and a centre lock in front.
cube(H, 0, 39.18, -3.21, 6.65, 1.88, 1.51, "ded8ef", up="eee9f6")
cube(H, 0, 40.08, -2.89, 4.18, 1.54, 1.39, "e4dff4", up="f4eefe")
for s in [-1, 1]:
    cube(
        H,
        s * 2.87,
        39.32,
        -3.41,
        2.01,
        1.81,
        1.13,
        "d3cce9",
        "dcd6f1",
        rot=-s * 21,
        up="e8e2f5",
    )
    cube(
        H,
        s * 2.88,
        39.23,
        3.74,
        2.1,
        1.39,
        1.05,
        "d4cae4",
        south="dfd9f0",
        rot=-s * 22,
        up="e2dcef",
    )
for i, (x, y, z, w, h, r) in enumerate(
    [
        (-3.71, 37.44, -3.48, 1.46, 4.43, 17),
        (-2.39, 37.46, -3.74, 1.77, 4.1, 13),
        (-1.07, 37.12, -3.96, 1.43, 4.19, 12),
        (0.55, 37.23, -4.18, 1.85, 4.44, 9),
        (1.88, 37.64, -3.94, 1.71, 4.02, 17),
        (3.29, 37.55, -3.58, 1.74, 4.49, 19),
    ]
):
    cube(
        H,
        x,
        y,
        z,
        w,
        h,
        1.31,
        "b5a6d8",
        "silk" + str(i % 3),
        rot=r,
        up=hair,
        down=shade,
    )
for x, y, z, w, h, r in [
    (-3.35, 35.59, -4.14, 1.19, 1.39, 20),
    (-1.04, 35.66, -4.52, 1.09, 1.45, 21),
    (0.27, 35.36, -4.8, 1.74, 1.72, 25),
    (2.89, 35.99, -4.2, 0.98, 1.51, 22),
]:
    cube(H, x, y, z, w, h, 0.78, "aa99cf", "b5a6db", rot=r, down=shade)
bone("Eyes", "Face", (0, 33.7, -3.55))
bone("EyeBrow", "Eyes")
for s, side in [(-1, "Right"), (1, "Left")]:
    m = "M" if s > 0 else ""
    eye_x, eye_y, _ = joints[side + "EyePublic"]
    b = bone(side + "Eye", "Eyes", (eye_x, eye_y, -3.55))
    cube(
        b,
        s * 2.25,
        eye_y,
        -3.528,
        1.98 * face["eye_scale"],
        2 * face["eye_scale"],
        0.045,
        None,
        "white" + m,
    )
    cube(
        b,
        eye_x,
        eye_y,
        -3.587,
        1.27 * face["eye_scale"],
        1.93 * face["eye_scale"],
        0.06,
        None,
        "ruby",
    )
    # The low step at the outer corner and the brow form a single dark silhouette.
    brow = bone(side + "Eyebrow", "EyeBrow")
    axis = joints[brow]
    cube(
        brow,
        2.26 * s,
        35.035,
        -3.704,
        2.04,
        0.96,
        0.24,
        "61526b",
        "brow",
        rot=s * face["brow_degrees"],
        p=axis,
    )
    cube(
        brow,
        3.7 * s,
        34.55,
        -4.087,
        1.02,
        0.93,
        0.41,
        "61526b",
        "brow",
        rot=s * face["brow_degrees"],
        p=axis,
    )
    if cfg["glasses"]:
        cube("Glasses", 3.64 * s, 33.84, -3.44, 0.135, 0.135, 1.86, "b5856b")
    sidehair = bone(side + "SideHair", H, (4.28 * s, 38.02, -2.94))
    ear = bone(side + "Ear", H, (4.44 * s, 39.39, -1.65))
    for x, y, z, w, h, l, r in [
        (4.3, 36.6, -2.46, 1.56, 3.48, 2.56, 11),
        (4.86, 34.1, -2.14, 1.43, 3.72, 2.5, 3),
        (4.11, 35, -3.32, 1.05, 2.68, 1.34, 5),
    ]:
        cube(sidehair, s * x, y, z, w, h, l, "flow" + m, rot=s * r, up=hair, down=shade)
    if cfg["hair"] != "short":
        cube(sidehair, s * 4.66, 31.55, -2.33, 1.33, 2.65, 2.19, "tip" + m, rot=-9 * s)
        cube(sidehair, s * 3.93, 32.12, -3.4, 1.05, 3.35, 1.38, "flow" + m, rot=-6 * s)
    if cfg["hair"] in ("bob", "long"):
        cube(
            H,
            s * 3.62,
            32.74,
            1.31,
            2.4,
            4.24,
            5.09,
            "flow" + m,
            rot=-8 * s,
            down=shade,
        )
    if cfg["hair"] == "twin":
        cube(
            sidehair, s * 5.16, 36.06, 2.84, 2.1, 1.6, 2.3, colors["accent"], rot=s * 14
        )
        cube(sidehair, s * 6.03, 30.6, 3.62, 2.46, 10.69, 2.57, "silk1", rot=s * 8)
        cube(sidehair, s * 6.31, 24.42, 3.84, 1.82, 3.9, 2.21, "tip" + m, rot=-s * 18)
if cfg["hair"] == "long":
    cube(H, 0, 26.29, 3.82, 8.19, 12.75, 2.35, "flow", south="back", down=shade)
    for s in [-1, 1]:
        cube(H, 3.4 * s, 21.76, 3.84, 2.2, 5.88, 2.43, "tip", rot=-7 * s)
B = "UpperBody"
cube("AllHead", 0, 31.72, 0, 2.97, 2.08, 2.97, "neck")
coat, lining, accent, metal, legs, boots = [
    colors[k] for k in ("coat", "lining", "accent", "metal", "legs", "boots")
]
dark = mix(coat, "12101f", 0.37)
d = new("sleeve", 24, 48, coat)
poly(d, dark, (0, 0), (8, 31), (15, 39), (4, 36), (8, 48), (0, 48))
poly(d, mix(coat, lining, 0.13), (20, 0), (23, 0), (23, 40), (18, 24))
line(d, dark, (8, 12), (23, 4), w=2)
mirror("sleeve")
d = new("boot", 24, 32, boots)
poly(d, mix(boots, "170f23", 0.25), (0, 0), (6, 20), (18, 26), (0, 22))
for y in (9, 16):
    line(d, mix(boots, "ffe8dd", 0.15), (2, y), (22, y + 1), w=2)
    box(d, metal, 15, y, 18, y + 3)
mirror("boot")
d = new("panel", 28, 58, coat)
poly(d, dark, (0, 0), (6, 0), (13, 54), (0, 54))
line(d, accent, (3, 0), (6, 57))
line(d, metal, (0, 51), (27, 51))
mirror("panel")

d = new("front", 72, 72, coat)
for s in [-1, 1]:

    def point(x, y):
        return (int(36 + s * x - 0.5), y)

    poly(
        d,
        dark,
        point(35, 6),
        point(35, 71),
        point(23, 71),
        point(30, 36),
        point(23, 28),
    )
    line(d, lining, point(18, 0), point(0, 21), w=6)
    line(d, accent, point(22, 0), point(0, 26), w=3)
for x in range(72):
    for y in range(18):
        dist = abs(x - 35.5) + y * 0.91
        if dist < 15:
            d.point((x, y), rgb(neckline(dist * 6.36 / 72)))
line(d, lining, (35, 26), (35, 71), w=2)
for y in (33, 46, 59):
    disk(d, metal, 39, y, 2)
d = new("shoulder", 72, 48, coat)
for x in range(72):
    dist = abs(x - 35.5)
    if dist < 15:
        box(d, neckline(dist * 6.36 / 72), x, 7, x, 47)
    elif dist < 21:
        box(d, lining, x, 7, x, 47)
cube(B, 0, 27.76, 0, 6.36, 6.56, 4.24, coat, "front", up="shoulder")
cube("UpBody", 0, 22.68, 0, 6.49, 4.31, 4.37, coat)
cube("UpBody", 0, 23.52, 0, 6.83, 1.33, 4.59, boots)
cube("UpBody", 0, 23.52, -2.38, 1.54, 1.07, 0.27, metal)
cube("UpBody", 0, 23.52, -2.57, 0.93, 0.54, 0.17, boots)
for s in [-1, 1]:
    cube(B, 0.84 * s, 28.13, -2.34, 1.56, 0.83, 0.44, accent, rot=s * 18)
    cube(B, 0.61 * s, 26.92, -2.31, 0.65, 2.08, 0.24, accent, rot=s * 14)
cube(B, 0, 28.13, -2.63, 0.75, 0.75, 0.34, metal, rot=45)
cube("Skirt", 0, 19.52, 0, 7.53, 2.45, 4.22, legs)
bone("FrontSkirt", "Skirt", (0, 20.1, -2.25))
bone("BackSkirt", "Skirt", (0, 20.1, 2.25))
if cfg["outfit"] == "skirt":
    for z, b in [(-2.42, "FrontSkirt"), (2.42, "BackSkirt")]:
        cube(b, 0, 17.6, z, 8.34, 6.44, 0.67, coat)
        cube(b, 0, 14.51, z, 8.38, 0.44, 0.71, accent)
for s, side in [(-1, "Right"), (1, "Left")]:
    m = "M" if s < 0 else ""
    panel = bone(side + "Lapel", "Skirt", (3 * s, 20, -2.13))
    if cfg["outfit"] != "jacket":
        length = 8.9 if cfg["outfit"] == "coat" else 6.53
        cube(
            panel, 3.79 * s, 20.8 - length / 2, 0.1, 1.27, length, 5.1, coat, rot=s * 5
        )
        cube(
            panel,
            3.79 * s,
            20.8 - length / 2,
            -2.48,
            0.25,
            length,
            0.17,
            metal,
            rot=s * 5,
        )
        cube(panel, 4.13 * s, 21.1 - length, 0.11, 1.34, 0.5, 5.24, accent, rot=s * 5)
        if cfg["outfit"] == "coat":
            cube(
                "BackSkirt",
                s * 1.98,
                16.33,
                2.62,
                3.99,
                9.04,
                0.64,
                coat,
                south="panel" + m,
                rot=s * 5,
            )
            cube(
                "BackSkirt", 2.37 * s, 12.01, 2.62, 4.03, 0.44, 0.68, lining, rot=s * 5
            )
    thigh = bone(side + "Leg", "Leg")
    shin = bone(side + "LowerLeg", thigh)
    foot = bone(side + "Foot", shin)
    x = joints[foot][0]
    cube(thigh, x, 15.46, 0, 3.43, 9.2, 3.92, legs)
    cube(shin, x, 7.02, 0.02, 3.42, 8.59, 3.88, legs)
    cube(shin, x, 5.16, 0.04, 3.59, 5.64, 4.01, boots, "boot" + m)
    cube(shin, x, 7.7, 0.04, 3.72, 0.54, 4.16, metal)
    cube(foot, x, 1.8, -0.88, 3.7, 2.26, 5.85, boots)
    cube(foot, x, 0.48, -0.94, 3.89, 0.76, 6.08, "261d30")
    cube(foot, x, 1.41, -3.81, 3.73, 0.36, 0.2, lining)
    # Bake the reference shoulder angle into each sleeve and use world-space pivots.
    arm = bone(side + "Arm", "Arm")
    fore = bone(side + "ForeArm", arm)
    hand = bone(side + "Hand", fore)
    bone(side + "HandLocator", hand)
    pivot = joints[arm]

    def sleeve(b, x, y, z, w, h, l, t, n=None, **kw):
        cube(
            b, s * x, y, z, w, h, l, t, n, rot=s * reference["arm_angle"], p=pivot, **kw
        )

    sleeve(arm, 3.58, 27.05, 0, 3.24, 7.09, 3.65, coat, "sleeve" + m, up=lining)
    sleeve(arm, 3.58, 28.35, 0, 3.34, 0.6, 3.74, accent)
    sleeve(fore, 3.49, 21.06, 0, 3.35, 6.37, 3.68, coat, "sleeve" + m)
    drape = bone(side + "Sleeve", fore, (s * 6.32, 20.72, 1.88))
    sleeve(drape, 3.49, 18.31, 0, 3.69, 1.54, 3.92, lining)
    sleeve(drape, 3.49, 18.69, 0, 3.73, 0.35, 3.97, accent)
    # Inner palms face the coat, with the thumb resting along the front edge.
    outer, inner = ("west", "east") if s > 0 else ("east", "west")
    sleeve(hand, 3.53, 17.24, 0.05, 1.93, 1.47, 2.11, "wrist" + m, down="ffdfc8")
    sleeve(
        hand,
        3.53,
        16.31,
        0.05,
        2.11,
        1.95,
        2.41,
        "handEdge" + m,
        up="ffcfb7",
        down="ffc5b0",
        **{outer: "knuckles" + m, inner: "palm" + m, "south": "knuckles" + m},
    )
    sleeve(
        hand,
        3.50,
        15.38,
        0.05,
        1.98,
        1.08,
        2.33,
        "fingerEdge" + m,
        down="f7beae",
        **{outer: "finger" + m, inner: "finger" + m},
    )
    sleeve(
        hand, 2.89, 16.19, -1.15, 0.89, 1.26, 0.75, "ffceb5", "thumb" + m, down="efa493"
    )
for key in joints:
    if key in bones:
        bones[key]["pivot"] = v(*joints[key])
bones["Leg"]["pivot"] = list(joints["DownBody"])
decorate(bones, bone, cube)
# Project the fringe onto the forehead in head space. Exclude articulated locks.
mask = Image.new("1", art["cheek"].size)
for c in bones["Hair"]["cubes"]:
    x, y, z = c["origin"]
    w, h, l = c["size"]
    if z >= lo[2]:
        continue
    px, py, _ = c.get("pivot", c["origin"])
    a = -c.get("rotation", [0, 0, 0])[2] * pi / 180

    def shadow(x, y):
        dx = x - px
        dy = y - py
        u = px + dx * cos(a) - dy * sin(a) + 0.04
        v = py + dy * cos(a) + dx * sin(a) - 0.09 - (lo[2] - z) * 0.11
        return (
            round((u - lo[0]) * mask.width / (hi[0] - lo[0]) - 0.5),
            round((hi[1] - v) * mask.height / (hi[1] - lo[1]) - 0.5),
        )

    ImageDraw.Draw(mask).polygon(
        [shadow(x + i * w, y + j * h) for i, j in [(0, 0), (0, 1), (1, 1), (1, 0)]],
        fill=1,
    )
art["cheek"].paste("#f4bcb4", mask=mask)
paint()
# Dump individually editable face swatches before packing. Keep them out of the zip.
for key, tex in cfg["overrides"].items():
    if key not in art or not tex.startswith("@") or tex not in art:
        raise ValueError("Unknown swatch or PNG for " + key)
    art[key] = art[tex]
swatches = out / "swatches"
swatches.mkdir(exist_ok=True)
for key in (
    "cheek",
    "smile",
    "ruby",
    "brow",
    "front",
    "shoulder",
    "neck",
    "sleeve",
    "sleeveM",
    "palm",
    "knuckles",
    "boot",
    "bootM",
    "panel",
    "panelM",
):
    art[key].save(swatches / (key + ".png"))
# Pack each painted swatch once, with one pixel of edge bleed
S = 512
atlas = Image.new("RGBA", (S, S))
uv = {}
heights = [0] * S
used = {t for b in bones.values() for c in b.get("cubes", []) for t in c["uv"].values()}
for name, im in sorted(
    [(k, im) for k, im in art.items() if k in used], key=lambda kv: -kv[1].height
):
    w, l = im.size
    y, x = min((max(heights[x : x + w + 2]), x) for x in range(S - w - 1))
    if y + l + 2 > S:
        raise ValueError("Atlas overflow: reduce texture dimensions")
    for dx in (0, 2, 1):
        for dy in (0, 2, 1):
            atlas.paste(im, (x + dx, y + dy))
    uv[name] = dict(uv=[x + 1, y + 1], uv_size=[w, l])
    heights[x : x + w + 2] = [y + l + 2] * (w + 2)
png = root / "textures/skin.png"
atlas.save(png)
for b in bones.values():
    for c in b.get("cubes", []):
        c["uv"] = {k: uv[t] for k, t in c["uv"].items()}


def save(f, v):
    f.write_text(json.dumps(v, ensure_ascii=False, indent=1), encoding="utf8")


def geo(which, items):
    desc = dict(
        identifier="geometry.avatar." + which,
        texture_width=S,
        texture_height=S,
        visible_bounds_width=4,
        visible_bounds_height=5,
        visible_bounds_offset=[0, 1, 0],
    )
    save(
        root / ("models/" + which + ".json"),
        {
            "format_version": "1.12.0",
            "minecraft:geometry": [dict(description=desc, bones=list(items))],
        },
    )


geo("main", bones.values())
arms = []
for side, s in [("Left", 1), ("Right", -1)]:
    # Include user-defined objects attached to any arm descendant.
    descendants = {side + "Arm"}
    for key in bones:
        if bones[key].get("parent") in descendants:
            descendants.add(key)
        if key not in descendants:
            continue
        b = copy.deepcopy(bones[key])
        if key == side + "Arm":
            del b["parent"]
        for pos in [b["pivot"]] + [
            c[k] for c in b.get("cubes", []) for k in ["origin", "pivot"] if k in c
        ]:
            pos[0] = round(pos[0] - 3.03 * s, 5)
        arms.append(b)
geo("arm", arms)
save(
    root / "ysm.json",
    dict(
        spec=2,
        metadata=dict(name=cfg["name"], tips="BP YSM"),
        properties=dict(height_scale=0.7, width_scale=0.7, default_texture="skin"),
        files=dict(
            player=dict(
                model=dict(main="models/main.json", arm="models/arm.json"),
                texture=["textures/skin.png"],
            )
        ),
    ),
)
with zipfile.ZipFile(out / "avatar.zip", "w", compression=zipfile.ZIP_DEFLATED) as z:
    for rel in ("ysm.json", "models/main.json", "models/arm.json", "textures/skin.png"):
        z.write(root / rel, rel)
print(
    len(bones),
    "bones",
    sum(len(b.get("cubes", [])) for b in bones.values()),
    "boxes",
    max(heights),
    "rows",
)


# Blockbench 4.10 project with embedded bitmap, no external asset paths.
def uid(key):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "avatar/" + key))


def mirror_x(p):
    return v(-p[0], p[1], p[2])


def project():
    elements = []
    outliner = []
    groups = {}
    for key, b in bones.items():
        children = groups[key] = []
        parent = groups[b["parent"]] if "parent" in b else outliner
        parent.append(
            dict(
                name=key,
                origin=mirror_x(b["pivot"]),
                uuid=uid(key),
                children=children,
                export=True,
                isOpen=False,
                visibility=True,
            )
        )
        for i, c in enumerate(b.get("cubes", [])):
            name = f"{key}_{i + 1:02}"
            children.append(uid(name))
            x, y, z = c["origin"]
            w, h, d = c["size"]
            rx, ry, rz = c.get("rotation", [0, 0, 0])
            record = {
                "from": v(-x - w, y, z),
                "to": v(-x, y + h, z + d),
                "origin": mirror_x(c.get("pivot", b["pivot"])),
            }
            fs = {}
            for k in ("north", "south", "west", "east", "up", "down"):
                if k not in c["uv"]:
                    fs[k] = dict(uv=[0, 0, 0, 0], texture=None)
                    continue
                u = c["uv"][k]
                a, t = u["uv"]
                l, r = u["uv_size"]
                fs[k] = dict(
                    uv=[a, t, a + l, t + r]
                    if k not in ("up", "down")
                    else [a + l, t + r, a, t],
                    texture=0,
                )
            elements.append(
                dict(
                    record,
                    name=name,
                    type="cube",
                    box_uv=False,
                    autouv=0,
                    uuid=uid(name),
                    rotation=v(-rx, -ry, rz),
                    faces=fs,
                )
            )
    image = "data:image/png;base64," + base64.b64encode(png.read_bytes()).decode(
        "ascii"
    )
    return dict(
        meta=dict(format_version="4.10", model_format="bedrock", box_uv=False),
        name=cfg["name"],
        model_identifier="avatar.main",
        visible_box=[4, 5, 1],
        resolution=dict(width=S, height=S),
        elements=elements,
        outliner=outliner,
        textures=[
            dict(
                name=png.name,
                id="0",
                uuid=uid("png"),
                width=S,
                height=S,
                uv_width=S,
                uv_height=S,
                internal=True,
                visible=True,
                source=image,
            )
        ],
    )


save(out / "avatar.bbmodel", project())
