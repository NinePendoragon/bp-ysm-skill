"""Exercise both styles and local PNG overrides in a clean user workspace."""

import json
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from PIL import Image

root = Path(__file__).resolve().parents[1]


def run(*args):
    subprocess.run(
        [sys.executable, root / "skills/bp-ysm/scripts/bp.py", *args], check=True
    )


def pixels(p):
    return Image.open(p).convert("RGBA").tobytes()


with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp) / "蓝色 协议"
    run("init", work)
    run("build", work)
    a = work / "build/v001"
    run("check", a)
    for name in ["neck", "shoulder", "smile"]:
        im = Image.open(a / "swatches" / f"{name}.png")
        assert im.tobytes() == im.transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes()
    with zipfile.ZipFile(a / "avatar.zip") as z:
        assert set(z.namelist()) == {
            "models/main.json",
            "models/arm.json",
            "textures/skin.png",
            "ysm.json",
        }
    original = (a / "avatar.bbmodel").read_bytes()
    cfg = json.loads((root / "examples/night.json").read_text(encoding="utf8"))
    cfg["textures"]["badge"] = "badge.png"
    cfg["overrides"]["boot"] = "@badge"
    cfg["parts"].append(
        dict(
            bone="Bracelet",
            parent="RightHand",
            center=[-7, 17, -1],
            size=[1, 0.5, 1],
            color="accent",
            faces={"north": "@badge"},
        )
    )
    Image.new("RGB", (8, 8), "gold").save(work / "badge.png")
    (work / "avatar.json").write_text(json.dumps(cfg), encoding="utf8")
    run("build", work)
    b = work / "build/v002"
    assert (
        original
        == (a / "avatar.bbmodel").read_bytes()
        != (b / "avatar.bbmodel").read_bytes()
    )
    assert pixels(a / "preview.png") != pixels(b / "preview.png")
    assert pixels(b / "swatches/boot.png") == pixels(work / "badge.png")
    for k in ("arm", "main"):
        geo = json.loads((b / "avatar/models" / f"{k}.json").read_text())[
            "minecraft:geometry"
        ][0]
        assert any(bone["name"] == "Bracelet" for bone in geo["bones"])
    assert "data:image/png;base64," in (b / "view.html").read_text(encoding="utf8")
    print("Passed")
