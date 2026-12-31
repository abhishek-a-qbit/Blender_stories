"""Animation test: 4-second version of the exile shot.

Camera slowly dollies in, figure walks away from camera toward the keep,
snow falls. Renders frames to renders/anim/ then we assemble with ffmpeg.

Run:
  tools/blender-4.5.18-windows-x64/blender.exe -b -P pipeline/anim_exile_test.py
"""

import bpy
import math
import os
import random
import runpy

# Build the same scene by executing the still script but skipping its render.
# Simplest: import logic duplicated — instead, we exec scene file with a flag.
# scene_exile.py renders at the end; here we re-implement animation on top by
# exec'ing it would render a still first. To keep it simple we just copy the
# scene construction: use runpy with a patched bpy? Overkill — instead:
# this script assumes scene_exile.py is refactored later. For the POC we
# exec scene_exile.py but with RENDER disabled via env var.

os.environ["SKIP_RENDER"] = "1"
ns = runpy.run_path(os.path.join(os.path.dirname(__file__), "scene_exile.py"))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "renders", "anim")
os.makedirs(OUT, exist_ok=True)

scene = bpy.context.scene
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = os.path.join(OUT, "frame_")
scene.render.engine = 'BLENDER_EEVEE_NEXT'

FPS = 24
DURATION = 4
scene.render.fps = FPS
scene.frame_start = 1
scene.frame_end = FPS * DURATION

cam = scene.camera
# dolly in: camera moves forward (toward the keep, +y) slowly
start_y = -4.0
end_y = -1.5
scene.frame_set(1)
cam.location.y = start_y
cam.keyframe_insert("location", frame=1)
scene.frame_set(scene.frame_end)
cam.location.y = end_y
cam.keyframe_insert("location", frame=scene.frame_end)

# figure walks away (away from camera = +y): move all cloak parts together
cloak_parts = [ob for ob in bpy.data.objects
               if ob.type == 'MESH' and ob.data.materials
               and len(ob.data.materials) and ob.data.materials[0].name == "cloak"]
for part in cloak_parts:
    y0 = part.location.y
    scene.frame_set(1)
    part.location.y = y0
    part.keyframe_insert("location", frame=1)
    scene.frame_set(scene.frame_end)
    part.location.y = y0 + 2.5
    part.keyframe_insert("location", frame=scene.frame_end)

# snow falls: shift all flake copies down and loop
flakes = [ob for ob in bpy.data.objects if ob.type == 'MESH' and ob.data.materials
          and len(ob.data.materials) and ob.data.materials[0].name == "snowflake"
          and ob.location.z > -10]
for fl in flakes:
    z0 = fl.location.z
    scene.frame_set(1)
    fl.location.z = z0
    fl.keyframe_insert("location", frame=1)
    scene.frame_set(scene.frame_end)
    fl.location.z = z0 - 4.0
    fl.keyframe_insert("location", frame=scene.frame_end)

# linear interpolation for everything
for ob in bpy.data.objects:
    if ob.animation_data and ob.animation_data.action:
        for fc in ob.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'

bpy.ops.render.render(animation=True)
print("ANIM_DONE")
