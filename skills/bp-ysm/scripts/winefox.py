"""Read numeric rig channels only. Do not evaluate Molang."""

from functools import lru_cache
from pathlib import Path

import numpy as np
from settings import fox_path, read

doc = read(Path(fox_path))
animations = {a["name"]: a for a in doc["animations"]}
groups = []
flip = np.array([-1, 1, 1])


def visit(g, parent=-1, part="main"):
    name = g["name"]
    if name in (
        "FOX",
        "Mask",
        "Elytra",
        "mofazhang",
        "mofazhang3",
        "ysmGlowdamofazhen2",
    ) or not g.get("visibility", True):
        return
    if name in ["witchcap", "weixiao", "xiao", "jingya", "kongju"]:
        part = name
    i = len(groups)
    groups.append(
        (
            name,
            parent,
            np.array(g["origin"]) * flip,
            np.array(g.get("rotation", [0, 0, 0])) * [1, -1, -1],
        )
    )
    for child in g["children"]:
        if isinstance(child, dict):
            visit(child, i, part)
            continue


visit(next(b for b in doc["outliner"] if b.get("name") == "MRoot"))


@lru_cache(None)
def curves(clip):
    # Select head-up, no hunger condition. Other procedural tracks require YSM.
    out = {}
    for v in animations[clip]["animators"].values():
        for k in v.get("keyframes", []):
            try:
                xyz = [float(str(k["data_points"][0][d]).split(":")[-1]) for d in "xyz"]
            except (ValueError, KeyError):
                continue
            out.setdefault((v["name"], k["channel"]), []).append([k["time"], *xyz])
    return {key: np.array(sorted(val)) for key, val in out.items()}
