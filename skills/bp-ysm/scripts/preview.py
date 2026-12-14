import numpy as np
from PIL import Image, ImageFilter
from settings import read, root

model = read(root / "models/main.json")["minecraft:geometry"][0]
tex = np.array(Image.open(root / "textures/skin.png"))


def R(x, y, z):
    a, b, c = np.deg2rad([x, y, z])
    u, v, w = np.cos([a, b, c])
    i, j, k = np.sin([a, b, c])
    return (
        np.array([[w, -k, 0], [k, w, 0], [0, 0, 1]])
        @ np.array([[v, 0, j], [0, 1, 0], [-j, 0, v]])
        @ np.array([[1, 0, 0], [0, u, -i], [0, i, u]])
    )


# top left, top right and bottom left per face
def faces(source=None):
    for group in (model if source is None else source)["bones"]:
        for box in group.get("cubes", []):
            a, b, c = box.get("rotation", [0, 0, 0])
            r = R(-a, b, -c)
            p = np.array(box.get("pivot", [0, 0, 0]))
            o = np.array(box["origin"])
            d, e, f = box["size"]
            axes = {
                "north": ([0, e, 0], [d, 0, 0], [0, -e, 0]),
                "south": ([d, e, f], [-d, 0, 0], [0, -e, 0]),
                "west": ([d, e, 0], [0, 0, f], [0, -e, 0]),
                "east": ([0, e, f], [0, 0, -f], [0, -e, 0]),
                "up": ([0, e, f], [d, 0, 0], [0, 0, -f]),
                "down": ([0, 0, 0], [d, 0, 0], [0, 0, f]),
            }
            for k, uv in box["uv"].items():
                start, x, y = axes[k]
                a = r @ (o + start - p) + p
                u = r @ x
                v = r @ y
                n = np.cross(u, v)
                n /= np.linalg.norm(n)
                yield np.array([a, u, v]), n, uv


allfaces = list(faces())


def render(
    yaw=0,
    pitch=0,
    density=24,
    aa=2,
    geometry=None,
    frame=38,
    width=24,
    atlas=None,
    camera=0.77,
):
    texels = tex if atlas is None else atlas
    scale = density * aa
    w, h = width * scale, frame * scale
    rgb = np.zeros((h, w, 4), np.uint8)
    depth = np.full((h, w), np.inf, np.float32)
    rot = R(-pitch, 0, 0) @ R(0, yaw, 0)
    for pos, n, uv in allfaces if geometry is None else geometry:
        if (rot @ n)[2] > -0.0001:
            continue
        A, U, V = (pos @ rot.T) * camera * [scale, -scale, 1]
        A += [w / 2, h * 0.958, 0]
        corners = np.array([A, A + U, A + V, A + U + V])
        x0, y0 = np.maximum(0, np.floor(corners[:, :2].min(axis=0)).astype(int))
        x1, y1 = np.minimum([w, h], np.ceil(corners[:, :2].max(axis=0)).astype(int))
        if x0 >= x1 or y0 >= y1:
            continue
        xx = np.arange(x0, x1)[None, :] + 0.5 - A[0]
        yy = np.arange(y0, y1)[:, None] + 0.5 - A[1]
        det = U[0] * V[1] - U[1] * V[0]
        u = (xx * V[1] - yy * V[0]) / det
        v = (yy * U[0] - xx * U[1]) / det
        z = A[2] + U[2] * u + V[2] * v
        reg = np.s_[y0:y1, x0:x1]
        mask = (u >= 0) & (v >= 0) & (u < 1) & (v < 1) & (z < depth[reg])
        if not mask.any():
            continue
        X, Y = uv["uv"]
        W, H = uv["uv_size"]
        pixels = texels[Y + (H * v[mask]).astype(int), X + (W * u[mask]).astype(int)]
        light = 0.81 + 0.18 * abs(n[2]) + 0.17 * n[1] - 0.045 * n[0]
        pixels[:, :3] = np.clip(
            pixels[:, :3] * [light, light, light * 0.84 + 0.16], 0, 255
        )
        pixels[pixels[:, 3] == 0] = rgb[reg][mask][pixels[:, 3] == 0]
        valid = (
            texels[Y + (H * v[mask]).astype(int), X + (W * u[mask]).astype(int), 3] > 0
        )
        rgb[reg][mask] = pixels
        depth[reg][mask] = np.where(valid, z[mask], depth[reg][mask])
    im = Image.fromarray(rgb)
    outline = Image.new("RGBA", im.size, "#33283f")
    outline.putalpha(
        im.getchannel("A").filter(ImageFilter.MaxFilter(round(0.045 * scale) * 2 + 1))
    )
    outline.alpha_composite(im)
    return outline.resize((w // aa, h // aa), Image.Resampling.LANCZOS)
