import json
import os
import re
from pathlib import Path

out = Path(os.environ["YSM_OUT"])
assets = Path(__file__).resolve().parent.parent / "assets"
root = out / "avatar"
fox_path = os.environ.get("YSM_FOX", "")


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


cfg = read(out / "avatar.json")
if set(cfg) != set(read(assets / "starter.json")):
    raise ValueError("Check top-level fields against starter.json")
if not isinstance(cfg["name"], str) or not cfg["name"].strip():
    raise ValueError("Missing name")
if cfg["hair"] not in ("bob", "short", "long", "twin") or cfg["outfit"] not in (
    "coat",
    "jacket",
    "skirt",
):
    raise ValueError("Unknown hair or outfit")
if any(type(cfg[k]) != bool for k in ("blush", "glasses")):
    raise ValueError("Blush and glasses must be boolean")
colors = cfg["colors"]
if not set(read(assets / "starter.json")["colors"]) <= colors.keys():
    raise ValueError("Missing colors")
for k, v in colors.items():
    if not re.fullmatch("[a-fA-F0-9]{6}", v):
        raise ValueError("Expected RRGGBB for " + k)

face = cfg["face"]
for key, lo, hi in [
    ("eye_scale", 0.72, 1.12),
    ("mouth_scale", 0.5, 1.6),
    ("brow_degrees", -12, 12),
]:
    if not lo <= face[key] <= hi:
        raise ValueError("Out of range: " + key)
