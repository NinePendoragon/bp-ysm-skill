"""WineFox human-rig clip sampler and bind-pose retargeting for the local viewer."""

import re
from functools import lru_cache
from math import atan2, copysign, degrees, exp

import numpy as np
import winefox as fox
from preview import R, allfaces, model
from settings import assets, read

template = read(assets / "rig.json")
bones = model["bones"]
owners = np.array(
    [i for i, b in enumerate(bones) for c in b.get("cubes", []) for side in c["uv"]]
)
positions, normals, uvs = zip(*allfaces)
positions = np.array(positions)
normals = np.array(normals)
names = {name: i for i, (name, *_) in enumerate(fox.groups)}
duration = lambda name: fox.animations[name]["length"]
durations = dict(idle=4.0, walk=duration("walk"), attack=2.0, jump=1.5, follow=2.0)
assert duration("jump") == 0.75 and abs(duration("swing_hand") - 37 / 24) < 0.001
zero = np.zeros(3)
one = np.ones(3)
rotflip = np.array([-1, 1, -1])


# Extract only the two empty-hand grounded branches. Never execute expressions from a model.
@lru_cache(None)
def swings(variant):
    tracks = {}
    for a in fox.animations["swing_hand"]["animators"].values():
        if a["name"] not in names:
            continue
        table = []
        for key in a["keyframes"]:
            assert key["channel"] == "rotation" and key["interpolation"] == "catmullrom"
            values = []
            for axis in "xyz":
                expr = key["data_points"][0][axis].replace(" ", "")
                part = re.search(
                    r"v\.qh==" + str(variant) + r"\?\(([-.0-9]+)(?:\+v.random)?\)", expr
                )
                if not part:
                    raise ValueError(expr)
                values.append(float(part[1]))
            table.append([key["time"], *values])
        tracks[a["name"], "rotation"] = np.array(sorted(table))
    return tracks


def sample(table, t, smooth=False):
    if len(table) == 1 or t <= table[0, 0]:
        return table[0, 1:]
    if t >= table[-1, 0]:
        return table[-1, 1:]
    j = int(np.searchsorted(table[:, 0], t))
    u = (t - table[j - 1, 0]) / (table[j, 0] - table[j - 1, 0])
    a, b = table[j - 1, 1:], table[j, 1:]
    if not smooth:
        return a + u * (b - a)
    p, q = table[max(0, j - 2), 1:], table[min(len(table) - 1, j + 1), 1:]
    return a + 0.5 * u * (
        (b - p) + u * (2 * p - 5 * a + 4 * b - q + u * (-p + 3 * a - 3 * b + q))
    )


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def blend(dst, src, w):
    for k in dst.keys() | src.keys():
        default = one if k[1] == "scale" else zero
        dst[k] = dst.get(k, default) * (1 - w) + src.get(k, default) * w


def samples(name, t):
    return {k: sample(tab, t) for k, tab in fox.curves(name).items() if k[0] in names}


def channels(clip, t, ear_time=None):
    if clip == "still":
        return {}
    if clip == "walk":
        values = samples("walk", t)
    else:
        values = samples("idle", t if clip == "idle" else 0)
    if clip in ("attack", "follow"):
        # Entry and return only surround the native one-shot timeline.
        sec = t - 0.208333333
        w = ease(t / 0.208333333) * ease((1.92 - t) / 0.17)
        for key, tab in swings(1 if clip == "attack" else 2).items():
            values[key] = (1 - w) * values.get(key, zero) + w * sample(tab, sec, True)
    if clip == "jump":
        sec = t - 0.25
        length = duration("jump")
        u = min(1.0, max(0.0, sec / length))
        airborne = samples("jump", u * length)
        # Empty hands and standing take-off. Reproduce the vertical-speed expression
        # in the two arm tracks with an offline parabolic world trajectory.
        height = 5.85
        # Use a 1.25-block jump for the speed input to the expression.
        vy = 4 * 1.25 / length * (1 - 2 * u)
        angle = copysign(30 * (1 - exp(-0.1 * abs(vy))), vy)
        for side, s in [("Left", 1), ("Right", -1)]:
            airborne[side + "Arm", "rotation"] = np.array([0, 0, s * (-20 + angle)])
            airborne[side + "ForeArm", "rotation"] = np.array([-80 - angle, 0, 0])
        airborne["DownBody", "rotation"] = zero
        airborne["clothe", "rotation"] = np.array([-7.5, 0, 0])
        blend(values, airborne, ease(sec / 0.145) * ease((length - sec) / 0.145))
        values["Root", "position"] = np.array([0, 4 * height * u * (1 - u), 0])
    # The human rig's ambient ear and blink layers.
    values.update(samples("pre_parallel3", (t + 0.68) % duration("pre_parallel3")))
    if ear_time is None:
        ear_time = t
    if ear_time >= 0:
        values.update(
            samples("pre_parallel0", (ear_time - 0.5) % duration("pre_parallel0"))
        )
    return values


def matrix(point, r, d=zero):
    m = np.eye(4)
    m[:3, :3] = r
    m[:3, 3] = point - r @ point + d
    return m


@lru_cache(300)
def source(clip, phase, ear_time=None):
    t = phase % 1 * durations.get(clip, 0)
    values = channels(clip, t, ear_time)
    mats = []
    for name, parent, p, angles in fox.groups:
        r = R(*(angles + values.get((name, "rotation"), zero) * rotflip))
        scale = values.get((name, "scale"))
        if scale is not None:
            r *= np.maximum(0.0001, scale)
        d = values.get((name, "position"), zero)
        if name in ["weixiao", "xiao", "jingya", "kongju"]:
            d = [0, 0, -1]
        m = matrix(p, r, d)
        mats.append(m if parent < 0 else mats[parent] @ m)
    mats = np.array(mats)
    if clip == "walk":
        # Common preview ground for both rigs, preserving all relative joint transforms.
        ymin = min(
            np.min(pts @ (mats[names[k]] @ invbind[names[k]])[1])
            for k, pts in soles.items()
        )
        mats[:, 1, 3] += template["sole"] - ymin
    return mats


def corners(k):
    points = positions[owners == next(i for i, b in enumerate(bones) if b["name"] == k)]
    return np.unique(
        np.array(
            [a + u * x + v * y for a, u, v in points for x in (0, 1) for y in (0, 1)]
        ),
        axis=0,
    )


soles = {
    s + "Foot": np.column_stack((pts, np.ones(len(pts))))
    for s in ("Left", "Right")
    for pts in [corners(s + "Foot")]
}
knees = {s + "Leg": corners(s + "Leg") for s in ("Left", "Right")}
pivots = {b["name"]: np.array(b["pivot"]) for b in bones}
bind = source("still", 0)
invbind = np.linalg.inv(bind)
mapping = {
    "MAllBody": "MAllbody",
    "Skirt": "clothe",
    "FrontSkirt": "FrontClothe",
    "BackSkirt": "BackClothe",
    "TailMiddle": "Tail2",
    "TailTip": "Tail3",
}
for side in ["Left", "Right"]:
    mapping.update(
        {
            side + "Ear": side + "_ear",
            side + "Eye": side + "Eyelid",
            side + "Skirt": side + "Clothe",
            side + "Sleeve": side + "ForeArm",
            side + "Lapel": side + "Clothe",
            side + "BackPanel": "BackClothe",
        }
    )


def pose(clip, phase, ear_time=None):
    # Bake out the reference rig's rest rotations, especially the 18 degree
    # shoulder spread which is already incorporated in the target cubes.
    diff = source(clip, phase, ear_time) @ invbind
    result = {}
    for b in bones:
        name = b["name"]
        ref = mapping.get(name, name)
        if name in ("LeftEar", "RightEar"):
            # Transfer the rest-relative rotation and rotate about the new BP ear root.
            head = diff[names["Head"]]
            r = np.linalg.solve(head[:3, :3], diff[names[ref], :3, :3])
            result[name] = head @ matrix(pivots[name], r)
        elif ref in names:
            result[name] = diff[names[ref]]
        else:
            result[name] = result[b["parent"]]
    if clip in ("walk", "jump"):
        # The slimmer front panel of this outfit needs clearance over the animated knee.
        for k in ("FrontSkirt", "LeftLapel", "RightLapel"):
            if k not in pivots:
                continue
            pivot = pivots[k]
            inv = np.linalg.inv(result[k])
            angle = 0
            for leg, pts in knees.items():
                if k != "FrontSkirt" and not k.startswith(leg[:-3]):
                    continue
                mat = inv @ result[leg]
                local = pts @ mat[:3, :3].T + mat[:3, 3] - pivot
                for x, y, z in local:
                    if y < -5:
                        angle = max(angle, degrees(atan2(-z - 0.72, -y)) - 3)
            result[k] = result[k] @ matrix(pivot, R(min(angle, 23), 0, 0))
    return np.array(list(result.values()))[:, :3, :]


def posed(clip, t, ear_time=None):
    mats = pose(clip, t, ear_time)[owners]
    xyz = positions @ mats[:, :, :3].transpose(0, 2, 1)
    xyz[:, 0] += mats[:, :, 3]
    normal = np.einsum("ijk,ik->ij", mats[:, :, :3], normals)
    normal /= np.linalg.norm(normal, axis=1)[:, None]
    return zip(xyz, normal, uvs)
