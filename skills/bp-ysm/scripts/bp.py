"""Create an editable character brief, build into a fresh revision, or check an export."""

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"


def run(script, **env):
    subprocess.run(
        [sys.executable, "-B", str(HERE / script)],
        env={**os.environ, **env},
        check=True,
    )


def reference(args):
    blender = args.blender or shutil.which("blender")
    if not blender:
        raise SystemExit("Pass --blender with the path to Blender.")
    if not 128 <= args.size <= 4096:
        raise SystemExit("Choose --size between 128 and 4096")
    if not args.blend.is_file():
        raise SystemExit("Missing .blend file")
    folder = args.workspace / "refs"
    if folder.exists():
        raise SystemExit("refs already exists. Use another workspace to preserve it.")
    subprocess.run(
        [
            str(blender),
            "--background",
            "--factory-startup",
            "--disable-autoexec",
            str(args.blend.resolve()),
            "--python-exit-code",
            "1",
            "--python",
            str(HERE / "reference.py"),
            "--",
            str(folder),
            args.mesh,
            str(args.size),
        ],
        check=True,
    )
    palette(folder)


def palette(folder):
    from collections import Counter

    from PIL import Image

    report = {}
    for f in sorted(folder.glob("*.png")):
        im = Image.open(f).convert("RGBA")
        im.thumbnail((320, 320))
        colors = Counter(
            (r // 16 * 16 + 8, g // 16 * 16 + 8, b // 16 * 16 + 8)
            for r, g, b, a in (
                im.get_flattened_data()
                if hasattr(im, "get_flattened_data")
                else im.getdata()
            )
            if a > 200
        )
        if not colors:
            raise ValueError(f"Empty reference render: {f}")
        report[f.stem] = ["%02x%02x%02x" % c for c, n in colors.most_common(18)]
    (folder / "palette.json").write_text(json.dumps(report, indent=2), encoding="utf-8")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    for action in ["init", "refs", "build", "check"]:
        q = sub.add_parser(action)
        q.add_argument(
            "workspace", type=Path, help="For check, pass the specific build directory"
        )
        if action == "refs":
            q.add_argument("--blend", type=Path, required=True)
            q.add_argument("--blender", type=Path)
            q.add_argument("--mesh", default="Character")
            q.add_argument("--size", type=int, default=1280)
        if action == "build":
            q.add_argument(
                "--winefox",
                type=Path,
                help="Optional local Magic WineFox .bbmodel for motion previews",
            )
    args = p.parse_args()
    root = args.workspace = args.workspace.resolve()
    if args.cmd == "init":
        root.mkdir(exist_ok=True, parents=True)
        with (root / "avatar.json").open("x", encoding="utf8") as f:
            f.write((ASSETS / "starter.json").read_text(encoding="utf8"))
        print(root / "avatar.json")
    elif args.cmd == "refs":
        reference(args)
    elif args.cmd == "check":
        run("verify.py", YSM_OUT=str(root))
    else:
        if not (root / "avatar.json").is_file():
            p.error("Run init first")
        if args.winefox and not args.winefox.is_file():
            p.error("Missing --winefox file")
        for i in range(1, 10000):
            dest = root / "build" / f"v{i:03d}"
            try:
                dest.mkdir(parents=True)
            except FileExistsError:
                continue
            break
        else:
            raise SystemExit("Too many revisions")
        env = dict(
            YSM_OUT=str(dest),
            YSM_FOX=str(args.winefox.resolve()) if args.winefox else "",
        )
        shutil.copyfile(root / "avatar.json", dest / "avatar.json")
        for script in ["build.py", "verify.py", "publish.py"]:
            run(script, **env)
        print(dest)


if __name__ == "__main__":
    main()
