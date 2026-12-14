"""Custom cubes and per-face pixel art are data. Never execute a downloaded project."""

import math
import re

from art import art, mix, rgb
from PIL import Image
from settings import cfg, colors, out


def triple(a):
    if (
        not isinstance(a, list)
        or len(a) != 3
        or not all(isinstance(x, (float, int)) and math.isfinite(x) for x in a)
    ):
        raise ValueError(f"Expected x,y,z: {a}")
    return tuple(a)


def decorate(bones, bone, cube):
    workspace = out.parent.parent
    for key, rel in cfg["textures"].items():
        f = (workspace / rel).resolve()
        if not f.is_relative_to(workspace) or f.suffix.lower() != ".png":
            raise ValueError("Use project-local PNGs")
        with Image.open(f) as im:
            if max(im.size) > 256:
                raise ValueError("Custom textures must fit 256x256")
            art["@" + key] = im.convert("RGBA")

    def color(value):
        if value is None:
            return None
        if value in colors:
            return colors[value]
        if value in art and value.startswith("@"):
            return value
        if re.fullmatch("[a-fA-F0-9]{6}", value):
            return value
        raise ValueError("Unknown color or texture: " + value)

    for group in cfg["clear"]:
        bones[group].pop("cubes", None)
    for part in cfg["parts"]:
        if part.keys() - {
            "bone",
            "center",
            "size",
            "color",
            "rotate",
            "pivot",
            "faces",
            "parent",
        }:
            raise ValueError(f"Unexpected field: {part}")
        g = part["bone"]
        if not isinstance(g, str) or not re.fullmatch(r"[\w.-]{1,64}", g):
            raise ValueError("Invalid bone name")
        if g not in bones:
            if part.get("parent") not in bones:
                raise ValueError("New part requires an existing parent: " + g)
            bone(g, part["parent"], triple(part.get("pivot", part["center"])))
        elif "parent" in part and bones[g].get("parent") != part["parent"]:
            raise ValueError("Cannot reparent " + g)
        faces = {k: color(v) for k, v in part.get("faces", {}).items()}
        if faces.keys() - {"north", "south", "east", "west", "up", "down"}:
            raise ValueError("Unknown face")
        angle = part.get("rotate", 0)
        if not isinstance(angle, list):
            angle = [0, 0, angle]
        size = triple(part["size"])
        if min(size) <= 0:
            raise ValueError("Cube dimensions must be positive")
        cube(
            g,
            *triple(part["center"]),
            *size,
            color(part["color"]),
            rot=triple(angle),
            p=triple(part.get("pivot", part["center"])),
            **faces,
        )
        if not bones[g]["cubes"][-1]["uv"]:
            raise ValueError("Invisible cube")


def paint():
    # Preserve the luminance steps of the pixel art while changing the base palette.
    def remap(c, base, ref):
        level = sum(c) / sum(rgb(ref))
        return (
            mix(base, "fff9f2", min(1, (level - 1) * 2))
            if level > 1
            else mix("171427", base, level**1.55)
        )

    for key, im in art.items():
        if key.startswith("@"):
            continue
        for y in range(im.height):
            for x in range(im.width):
                *c, a = im.getpixel((x, y))
                if not a:
                    continue
                if key.startswith(("silk", "flow", "tip", "back", "brow")) or key in (
                    "d5cfe8",
                    "837cb1",
                    "dfdaef",
                    "ddd7ef",
                    "d6cee8",
                    "ebe4f7",
                    "dbd6ed",
                    "eee8fa",
                    "a499cc",
                    "d5cfe9",
                    "e0daf1",
                    "ebe6f8",
                    "e3ddf0",
                    "ac9dd0",
                    "ded8ef",
                    "eee9f6",
                    "e4dff4",
                    "f4eefe",
                    "d3cce9",
                    "dcd6f1",
                    "e8e2f5",
                    "d4cae4",
                    "dfd9f0",
                    "e2dcef",
                    "b5a6d8",
                    "b5a6db",
                    "aa99cf",
                    "61526b",
                ):
                    c = remap(c, colors["hair"], "d0c6e3")
                elif key == "ruby" and c[1] < 190:
                    c = remap(c, colors["eyes"], "dd3e52")
                elif (
                    key.startswith(
                        (
                            "cheek",
                            "finger",
                            "palm",
                            "knuckles",
                            "handEdge",
                            "wrist",
                            "thumb",
                            "neck",
                        )
                    )
                    or key
                    in (
                        "f8d3c3",
                        "f2c9b7",
                        "ffdfc8",
                        "ffcfb7",
                        "ffc5b0",
                        "f7beae",
                        "ffceb5",
                        "efa493",
                    )
                    or (
                        key in ("front", "shoulder")
                        and abs(x - 35.5) + (0.91 * y if key == "front" else 0) < 15
                        and (key == "front" or y >= 7)
                    )
                ):
                    c = tuple(
                        min(255, round(u * v / w))
                        for u, v, w in zip(c, rgb(colors["skin"]), rgb("ffe4d3"))
                    )
                im.putpixel((x, y), (*c, a))
