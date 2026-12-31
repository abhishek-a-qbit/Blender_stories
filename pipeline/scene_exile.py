"""Test scene: Kaen walks away from the keep into the snow.

Proof-of-concept for the visual style: moody, simple geometry, strong
lighting and fog doing the heavy lifting instead of detailed assets.

Run:
  tools/blender-4.5.18-windows-x64/blender.exe -b -P pipeline/scene_exile.py
"""

import bpy
import math
import os
import random

random.seed(7)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "renders")

# ---------- clean scene ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ---------- render settings ----------
scene.render.engine = 'BLENDER_EEVEE_NEXT'
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = os.path.join(OUT, "exile_test.png")
scene.render.film_transparent = False
# colors: filmic-ish contrast
scene.view_settings.look = 'AgX - Medium High Contrast'

# ---------- world: cold night sky ----------
world = bpy.data.worlds.new("World")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.012, 0.018, 0.035, 1.0)  # deep blue night
bg.inputs[1].default_value = 1.0

# ---------- ground: snow plane ----------
def add_mat(name, color, rough=0.9, metallic=0.0, emission=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metallic
    if emission:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = 5.0
    return m

snow_mat = add_mat("snow", (0.75, 0.82, 0.95), rough=0.85)
rock_mat = add_mat("rock", (0.08, 0.09, 0.11), rough=0.95)
keep_mat = add_mat("keep_stone", (0.05, 0.05, 0.07), rough=0.9)
cloak_mat = add_mat("cloak", (0.09, 0.07, 0.05), rough=0.95)
warm_window = add_mat("window", (0.1, 0.05, 0.02), emission=(1.0, 0.45, 0.1))

bpy.ops.mesh.primitive_plane_add(size=200)
ground = bpy.context.object
ground.data.materials.append(snow_mat)

# gentle bumps in the snow
import bmesh
bm = bmesh.new()
bm.from_mesh(ground.data)
for v in bm.verts:
    x, y = v.co.x, v.co.y
    v.co.z = 0.35 * math.sin(x * 0.15) * math.cos(y * 0.12) + random.uniform(-0.05, 0.05)
bm.to_mesh(ground.data)
bm.free()

# ---------- distant mountains: low cones with noise ----------
for i in range(14):
    ang = random.uniform(0, math.pi * 2)
    dist = random.uniform(45, 90)
    x, y = math.cos(ang) * dist, math.sin(ang) * dist
    h = random.uniform(15, 40)
    r = random.uniform(10, 22)
    bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=r, radius2=0, depth=h,
                                    location=(x, y, h / 2 - 2),
                                    rotation=(0, 0, random.uniform(0, 3)))
    mnt = bpy.context.object
    mnt.data.materials.append(rock_mat)

# ---------- the keep (behind the figure): silhouette tower with lit windows ----------
def add_keep(x, y, scale=1.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, 4 * scale))
    tower = bpy.context.object
    tower.scale = (3.0 * scale, 3.0 * scale, 4.0 * scale)
    tower.data.materials.append(keep_mat)
    # crenellated top
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, 8.4 * scale))
    top = bpy.context.object
    top.scale = (3.6 * scale, 3.6 * scale, 0.5 * scale)
    top.data.materials.append(keep_mat)
    # lit windows
    for wx, wy, wz in [(0, -3.01, 5.5), (-1.2, -3.01, 3.5), (1.4, -3.01, 4.2)]:
        bpy.ops.mesh.primitive_cube_add(size=0.35 * scale,
            location=(x + wx * scale, y + wy * scale, wz * scale))
        win = bpy.context.object
        win.scale = (1, 0.2, 2.5)
        win.data.materials.append(warm_window)
    # second smaller tower
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=1.8 * scale, depth=11 * scale,
        location=(x + 4.5 * scale, y + 1, 5.5 * scale))
    t2 = bpy.context.object
    t2.data.materials.append(keep_mat)
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=2.4 * scale, depth=3.5 * scale,
        location=(x + 4.5 * scale, y + 1, 12.5 * scale))
    roof = bpy.context.object
    roof.data.materials.append(keep_mat)

add_keep(-6, 22, 1.0)

# ---------- figure: cloaked silhouette (hooded, walking away) ----------
def add_figure(x, y, z=0.5):
    # body under cloak: cone-ish cloak
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.55, radius2=0.28,
                                    depth=1.7, location=(x, y, z + 0.85))
    cloak = bpy.context.object
    cloak.data.materials.append(cloak_mat)
    bpy.ops.object.shade_smooth()
    # shoulders: wide flattened sphere under the hood
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.33, location=(x, y, z + 1.52))
    sh = bpy.context.object
    sh.scale = (1.15, 0.9, 0.55)
    sh.data.materials.append(cloak_mat)
    bpy.ops.object.shade_smooth()
    # hood
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.26, location=(x, y - 0.03, z + 1.78))
    hood = bpy.context.object
    hood.scale = (1, 1.05, 1.15)
    hood.data.materials.append(cloak_mat)
    bpy.ops.object.shade_smooth()
    return cloak

fig = add_figure(0, 6)

# ---------- pine trees scattered ----------
def add_pine(x, y, h):
    bpy.ops.mesh.primitive_cone_add(vertices=7, radius1=h * 0.28, depth=h * 0.75,
                                    location=(x, y, h * 0.62))
    tree = bpy.context.object
    tree.data.materials.append(add_mat(f"pine{x}{y}", (0.02, 0.05, 0.04), rough=0.95))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.12, depth=h * 0.4,
                                        location=(x, y, h * 0.2))
    trunk = bpy.context.object
    trunk.data.materials.append(keep_mat)

for i in range(20):
    x = random.uniform(-30, 30)
    y = random.uniform(8, 40)
    if abs(x) < 4 and y < 15:
        continue
    add_pine(x, y, random.uniform(3, 7))
# a few near trees to frame the shot
add_pine(-7, 0, 6)
add_pine(8.5, 2, 5)

# ---------- moonlight ----------
bpy.ops.object.light_add(type='SUN', location=(0, -20, 30))
sun = bpy.context.object
sun.rotation_euler = (math.radians(50), 0, math.radians(15))
sun.data.energy = 2.2
sun.data.color = (0.65, 0.75, 1.0)
sun.data.angle = math.radians(20)

# warm glow from keep behind figure — rim/backlight motivation
bpy.ops.object.light_add(type='POINT', location=(-6, 18, 6))
pl = bpy.context.object
pl.data.energy = 800
pl.data.color = (1.0, 0.55, 0.2)
pl.data.shadow_soft_size = 3.0

# cool rim light on the figure from the keep side, to carve him out of the dark
bpy.ops.object.light_add(type='POINT', location=(2.5, 9, 4.5))
rl = bpy.context.object
rl.data.energy = 120
rl.data.color = (0.55, 0.7, 1.0)
rl.data.shadow_soft_size = 1.0

# ---------- volumetric fog ----------
bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 15, 15))
fogbox = bpy.context.object
fogbox.scale = (60, 40, 25)
fogmat = bpy.data.materials.new("fog")
fogmat.use_nodes = True
nt = fogmat.node_tree
nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputMaterial")
vol = nt.nodes.new("ShaderNodeVolumePrincipled")
vol.inputs["Density"].default_value = 0.012
vol.inputs["Color"].default_value = (0.35, 0.45, 0.65, 1.0)
vol.inputs["Anisotropy"].default_value = 0.3
nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
fogbox.data.materials.append(fogmat)
# hide the cube surface
fogbox.display_type = 'WIRE'

# ---------- camera ----------
bpy.ops.object.camera_add(location=(0.5, -4, 1.6))
cam = bpy.context.object
cam.rotation_euler = (math.radians(88), 0, math.radians(2))
cam.data.lens = 50
scene.camera = cam

# ---------- snow particles: simple icosphere streaks ----------
snowflake_mat = add_mat("snowflake", (0.9, 0.95, 1.0), rough=0.4)
bpy.ops.mesh.primitive_ico_sphere_add(radius=0.012, subdivisions=1, location=(0, 0, -5))
flake_proto = bpy.context.object
flake_proto.data.materials.append(snowflake_mat)

for i in range(400):
    ob = flake_proto.copy()
    ob.data = flake_proto.data
    bpy.context.collection.objects.link(ob)
    # keep flakes out of the camera's immediate foreground (y in -4..0 is close-up)
    fy = random.uniform(0.5, 20)
    ob.location = (random.uniform(-12, 12), fy, random.uniform(0, 9))

flake_proto.location = (0, 0, -50)  # hide proto below ground

# ---------- render ----------
os.makedirs(OUT, exist_ok=True)
if os.environ.get("SKIP_RENDER") != "1":
    bpy.ops.render.render(write_still=True)
    print("RENDER_DONE", scene.render.filepath)
