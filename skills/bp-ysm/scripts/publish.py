import base64
import json
from html import escape

import numpy as np
from PIL import Image
from preview import allfaces, model, render, root, tex
from settings import assets, cfg, fox_path, out

if fox_path:
    import ear_clock
    from motion import bones, durations, owners, pose
else:
    bones = model["bones"]
    owners = np.array(
        [i for i, b in enumerate(bones) for c in b.get("cubes", []) for _ in c["uv"]]
    )
    durations = {"still": 1 / 48}

    def pose(*args):
        return np.tile(np.eye(4)[:3], (len(bones), 1, 1))


vertices = []
for (a, u, v), n, uv in allfaces:
    x, y = uv["uv"]
    w, h = uv["uv_size"]
    light = 0.81 + 0.18 * abs(n[2]) + 0.17 * n[1] - 0.045 * n[0]
    for i, j in [(0, 0), (1, 0), (1, 1), (0, 0), (1, 1), (0, 1)]:
        vertices.extend(
            [
                *list(a + u * i + v * j),
                (x + w * i) / tex.shape[1],
                (y + h * j) / tex.shape[0],
                light,
            ]
        )
html = (assets / "view.html").read_text(encoding="utf8")
html = html.replace(
    "__FOCUS__", json.dumps({b["name"]: i for i, b in enumerate(bones)})
)
# Each vertex belongs to exactly one bone. Poses are 3x4 affine transforms.
tracks = {}
for name, seconds in durations.items():
    frames = round(seconds * 48)
    m = np.stack([pose(name, k / frames, -1) for k in range(frames)])
    assert np.isfinite(m).all()
    tracks[name] = dict(
        duration=seconds,
        count=frames,
        raw=base64.b64encode(m.astype("<f4").tobytes()).decode("ascii"),
    )
html = html.replace("__TRACKS__", json.dumps(tracks)).replace(
    "__INDEX__", json.dumps(owners.tolist())
)
html = html.replace(
    "__DATA__", json.dumps(np.round(vertices, 6).tolist(), separators=(",", ":"))
).replace(
    "__PNG__",
    "data:image/png;base64,"
    + base64.b64encode((root / "textures/skin.png").read_bytes()).decode("ascii"),
)
if fox_path:
    html = ear_clock.inject(html, [ear_clock.overlay(False)]).replace(
        "__INFO__", "魔法酒狐 · 星屑海螺 · CC BY-NC-SA 4.0"
    )
else:
    html = (
        html.replace(
            "<script>", "<script>let elapsedLoops=0; function advancePhase(){}"
        )
        .replace(
            "</style>", "nav,footer div:last-child{display:none!important}</style>"
        )
        .replace("playing=true", "playing=false")
        .replace("__INFO__", "静态模型 · 拖动旋转")
    )
html = html.replace("__TITLE__", escape(cfg["name"]))
(out / "view.html").write_text(html, encoding="utf8")

board = Image.new("RGB", (1440, 720), "#eeedf5")
for i, angle in enumerate([0, 35, 90, 180]):
    im = render(angle, 0, 18, 2, width=20, frame=40)
    board.paste(im, (360 * i, 0), im)
board.save(out / "preview.png")
