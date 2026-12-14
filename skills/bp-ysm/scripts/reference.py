"""Run inside Blender in background mode, never save the source file."""

import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

folder, mesh_name, resolution = sys.argv[sys.argv.index("--") + 1 :]
dest = Path(folder)
dest.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
mesh = scene.objects.get(mesh_name)
if mesh is None or mesh.type != "MESH":
    raise ValueError(
        "Choose --mesh from " + str([o.name for o in scene.objects if o.type == "MESH"])
    )
for obj in scene.objects:
    if obj.type == "ARMATURE":
        obj.data.pose_position = "REST"
    if obj.type == "MESH":
        obj.hide_render = obj != mesh
    if obj.type in ("CURVE", "FONT", "VOLUME", "META", "SURFACE"):
        obj.hide_render = True
for modifier in mesh.modifiers:
    if modifier.type == "NODES":
        modifier.show_viewport = modifier.show_render = False
bpy.context.view_layer.update()
points = [mesh.matrix_world @ Vector(v) for v in mesh.bound_box]
lo, hi = [Vector(fn(p[k] for p in points) for k in range(3)) for fn in [min, max]]
height = hi.z - lo.z
if height <= 0:
    raise ValueError("Empty mesh")
center = (lo + hi) / 2
camera = bpy.data.cameras.new("Reference")
cam = bpy.data.objects.new("Reference", camera)
scene.collection.objects.link(cam)
scene.camera = cam
camera.type = "ORTHO"
camera.ortho_scale = max(height, math.hypot(hi.x - lo.x, hi.y - lo.y)) * 1.08
camera.clip_start = height * 0.01
camera.clip_end = height * 10
scene.render.resolution_x = scene.render.resolution_y = int(resolution)
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.film_transparent = True
scene.render.use_border = False
scene.render.use_compositing = False
scene.render.use_sequencer = False
if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
    scene.eevee.taa_render_samples = 6
for degrees, name in [(0, "front"), (35, "three-quarter"), (90, "side"), (180, "back")]:
    a = math.radians(degrees)
    cam.location = center + Vector((math.sin(a), -math.cos(a), 0)) * height * 3
    cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = str(dest / (name + ".png"))
    bpy.ops.render.render(write_still=True)
(dest / "materials.json").write_text(
    json.dumps(
        [m.name for m in mesh.data.materials if m], ensure_ascii=False, indent=2
    ),
    encoding="utf8",
)
