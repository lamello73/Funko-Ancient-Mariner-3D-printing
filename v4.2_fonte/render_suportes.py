"""
Desenha os suportes do G-code sobre as pecas (vista de cima e 3/4), para conferir onde o fatiador pos suporte.
  blender -b --factory-startup -P render_suportes.py -- <pasta_v4.2>
Gera previews/suportes_placa1.png e previews/suportes_placa2.png.
"""
import bpy, bmesh, sys, os, re, math
from mathutils import Vector

D = os.path.abspath(sys.argv[sys.argv.index("--") + 1:][0])
PLATES = {1: [("03a_cabeca_frente.stl", (72, 130)), ("03b_cabeca_tras.stl", (188, 130))],
          2: [("01_base_rochosa.stl", (52, 130)), ("02_corpo_corda_albatroz.stl", (132, 130)), ("04_cavilhas_cabeca_x4.stl", (215, 130))]}


def support_points(gcode, step=3):
    pts, z, t, x, y, n = [], 0.0, "", 0.0, 0.0, 0
    rx, ry = re.compile(r"X(-?[\d.]+)"), re.compile(r"Y(-?[\d.]+)")
    with open(gcode, encoding="utf-8", errors="ignore") as f:
        for ln in f:
            if ln.startswith(";Z:"): z = float(ln[3:])
            elif ln.startswith(";TYPE:"): t = ln
            elif ln.startswith("G1 "):
                m = rx.search(ln); x = float(m.group(1)) if m else x
                m = ry.search(ln); y = float(m.group(1)) if m else y
                if "Support" in t and " E" in ln:
                    n += 1
                    if n % step == 0: pts.append((x, y, z))
    return pts


for pl, parts in PLATES.items():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    mat = bpy.data.materials.new("m"); mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.85, 0.78, 0.68, 1)
    bsdf.inputs["Alpha"].default_value = 0.55; mat.blend_method = "BLEND" if hasattr(mat, "blend_method") else None
    for fname, (cx, cy) in parts:
        bpy.ops.wm.stl_import(filepath=os.path.join(D, fname))
        o = bpy.context.selected_objects[0]
        bb = [Vector(v) for v in o.bound_box]
        o.location = (cx - (min(b.x for b in bb) + max(b.x for b in bb)) / 2,
                      cy - (min(b.y for b in bb) + max(b.y for b in bb)) / 2, -min(b.z for b in bb))
        o.data.materials.append(mat)
    pts = support_points(os.path.join(D, f"AncientMariner_v4.2_KobraX_placa{pl}.gcode"))
    me = bpy.data.meshes.new("sup"); me.from_pydata(pts, [], []); so = bpy.data.objects.new("sup", me)
    sc.collection.objects.link(so)
    # pontos viram pequenos cubos vermelhos (geometry nodes)
    gn = so.modifiers.new("gn", "NODES")
    ng = bpy.data.node_groups.new("pts", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    gi = ng.nodes.new("NodeGroupInput"); go = ng.nodes.new("NodeGroupOutput")
    inst = ng.nodes.new("GeometryNodeInstanceOnPoints"); cube = ng.nodes.new("GeometryNodeMeshCube")
    cube.inputs["Size"].default_value = (0.6, 0.6, 0.6)
    real = ng.nodes.new("GeometryNodeRealizeInstances"); setm = ng.nodes.new("GeometryNodeSetMaterial")
    red = bpy.data.materials.new("r"); red.use_nodes = True
    red.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.9, 0.12, 0.08, 1)
    setm.inputs["Material"].default_value = red
    L = ng.links
    L.new(gi.outputs[0], inst.inputs["Points"]); L.new(cube.outputs[0], inst.inputs["Instance"])
    L.new(inst.outputs[0], real.inputs[0]); L.new(real.outputs[0], setm.inputs[0]); L.new(setm.outputs[0], go.inputs[0])
    gn.node_group = ng
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.3, 0.32, 0.35, 1)
    ld = bpy.data.lights.new("s", "SUN"); ld.energy = 3.5
    lo = bpy.data.objects.new("s", ld); lo.rotation_euler = (math.radians(30), 0, math.radians(-25)); sc.collection.objects.link(lo)
    xs = [c[0] for _, c in parts]
    tx = (min(xs) + max(xs)) / 2
    sc.render.engine = "BLENDER_EEVEE"; sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x, sc.render.resolution_y = 1400, 700
    for tag, d in (("cima", Vector((0, -0.001, 1))), ("34", Vector((0, -0.8, 0.75)))):
        cd = bpy.data.cameras.new("c" + tag); cd.type = "ORTHO"; cd.ortho_scale = (max(xs) - min(xs)) + 120
        cam = bpy.data.objects.new("c" + tag, cd); sc.collection.objects.link(cam); sc.camera = cam
        t = Vector((tx, 130, 20)); dn = d.normalized()
        cam.location = t + dn * 400; cam.rotation_euler = (-dn).to_track_quat("-Z", "Y").to_euler(); cd.clip_end = 2000
        sc.render.filepath = os.path.join(D, "previews", f"suportes_placa{pl}_{tag}.png")
        bpy.ops.render.render(write_still=True)
    print("[suportes] placa", pl, len(pts), "pontos", flush=True)
