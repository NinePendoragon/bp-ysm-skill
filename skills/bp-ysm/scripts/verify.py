"""Check content, hierarchy, atlas, project to geometry correspondence."""

import base64
import math
import zipfile
from pathlib import Path

from PIL import Image
from settings import out, read
from settings import root as r

if not __debug__:
    raise RuntimeError("Verification requires Python assertions enabled")
doc = read(r / "ysm.json")
assert doc["spec"] == 2
player = doc["files"]["player"]
png = r / player["texture"][0]
atlas = Image.open(png)
with zipfile.ZipFile(out / "avatar.zip") as z:
    assert z.testzip() is None
    assert set(z.namelist()) == {
        "ysm.json",
        *player["model"].values(),
        *player["texture"],
    }
    for path in z.namelist():
        assert z.read(path) == (r / path).read_bytes()
bb = read(out / "avatar.bbmodel")
assert base64.b64decode(bb["textures"][0]["source"].split(",")[1]) == png.read_bytes()
el = {e["uuid"]: e for e in bb["elements"]}


def collect(objs):
    for o in objs:
        if isinstance(o, dict):
            yield o["name"], [el[i] for i in o["children"] if type(i) == str]
            yield from collect(o["children"])


groups = dict(collect(bb["outliner"]))


def same(a, b):
    assert all(math.isclose(i, j, abs_tol=1e-5) for i, j in zip(a, b)), (a, b)


for k, file in player["model"].items():
    geo = read(r / file)["minecraft:geometry"][0]
    desc = geo["description"]
    assert atlas.size == (desc["texture_width"], desc["texture_height"])
    names = set()
    count = 0
    for b in geo["bones"]:
        key = b["name"]
        if "parent" in b:
            assert b["parent"] in names
        assert key not in names
        names.add(key)
        for i, c in enumerate(b.get("cubes", [])):
            count += 1
            assert min(c["size"]) > 0 and c["uv"]
            assert all(
                math.isfinite(q)
                for prop in ("size", "origin", "rotation", "pivot")
                for q in c.get(prop, [])
            )
            for side, u in c["uv"].items():
                x, y = u["uv"]
                w, h = u["uv_size"]
                assert 0 <= x < x + w <= atlas.width and 0 <= y < y + h <= atlas.height
                assert atlas.crop((x, y, x + w, y + h)).getbbox()
            if k == "main":
                e = groups[key][i]
                x, y, z = e["from"]
                X, Y, Z = e["to"]
                same([-X, y, z], c["origin"])
                same([X - x, Y - y, Z - z], c["size"])
                a, beta, g = e["rotation"]
                same([-a, -beta, g], c.get("rotation", [0] * 3))
                for side, f in e["faces"].items():
                    if f["texture"] == None:
                        assert side not in c["uv"]
                        continue
                    a, t, l, bottom = f["uv"]
                    if side in ("up", "down"):
                        a, t, l, bottom = l, bottom, a, t
                    same(
                        [a, t, l - a, bottom - t],
                        c["uv"][side]["uv"] + c["uv"][side]["uv_size"],
                    )
    if k == "main":
        assert count == len(el) == len(bb["elements"]) and names == set(groups)
    assert {"RightHandLocator", "LeftHandLocator"} <= names
    print(k, len(names), "groups", count, "cubes OK")

assert set(doc["files"]["player"]["model"]) == {"arm", "main"}
rig = read(Path(__file__).resolve().parent.parent / "assets/rig.json")
bones = {
    b["name"]: b for b in read(r / "models/main.json")["minecraft:geometry"][0]["bones"]
}
for k, pivot in rig["joints"].items():
    if k.endswith("EyePublic"):
        continue
    same(bones[k]["pivot"], pivot)
print("Atlas, YSM archive, fixed joints and Blockbench geometry agree.")
