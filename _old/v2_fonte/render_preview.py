import bpy, sys, os, math
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
src_dir, out_prefix = argv[0], argv[1]
files = argv[2:]

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
cols = [(0.85,0.75,0.6,1),(0.6,0.6,0.62,1),(0.9,0.7,0.55,1),(0.2,0.2,0.2,1),(0.2,0.2,0.2,1),(0.95,0.95,0.9,1),(0.7,0.55,0.3,1),(0.5,0.4,0.3,1)]
objs = []
for i, f in enumerate(files):
    bpy.ops.wm.stl_import(filepath=os.path.join(src_dir, f))
    o = bpy.context.selected_objects[0]
    m = bpy.data.materials.new(f)
    m.diffuse_color = cols[0 if os.environ.get("UNIFORME") else i % len(cols)]
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = cols[0 if os.environ.get("UNIFORME") else i % len(cols)]
    o.data.materials.append(m)
    objs.append(o)

mn = Vector((1e9,)*3); mx = Vector((-1e9,)*3)
for o in objs:
    for v in o.bound_box:
        w = o.matrix_world @ Vector(v)
        mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
c = (mn + mx) / 2
size = max(mx - mn)

world = bpy.data.worlds.new("w"); scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.25,0.27,0.3,1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.6
for rot, e in [((math.radians(50), 0, math.radians(-30)), 3.0), ((math.radians(60), 0, math.radians(140)), 1.5), ((math.radians(80), 0, math.radians(10)), 1.6)]:
    ld = bpy.data.lights.new("s", "SUN"); ld.energy = e
    lo = bpy.data.objects.new("s", ld); lo.rotation_euler = rot
    scene.collection.objects.link(lo)

cam_d = bpy.data.cameras.new("c"); cam_d.type = "ORTHO"; cam_d.ortho_scale = size * 1.1
cam = bpy.data.objects.new("c", cam_d); scene.collection.objects.link(cam); scene.camera = cam
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x = 700; scene.render.resolution_y = 800
scene.render.film_transparent = False

# STL: assume -Y is front (face direction)
views = {"front": (0, -1, 0), "side": (1, 0, 0), "back": (0, 1, 0), "q": (0.7, -0.7, 0.35)}
for name, d in views.items():
    d = Vector(d).normalized()
    cam.location = c + d * size * 3
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = f"{out_prefix}_{name}.png"
    bpy.ops.render.render(write_still=True)
# close-ups
cam_d.ortho_scale = size * 0.55
for name, d, zc in [("head", (0.25, -1, 0.1), 0.72), ("torso", (0.35, -1, 0.05), 0.33)]:
    d = Vector(d).normalized(); tgt = Vector((c.x, c.y, mn.z + (mx.z - mn.z) * zc))
    cam.location = tgt + d * size * 3
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = f"{out_prefix}_{name}.png"
    bpy.ops.render.render(write_still=True)
