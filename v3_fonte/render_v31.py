"""
Previas da v3.1 (FDM).
  blender -b --factory-startup -P render_v31.py -- <pasta_v3.1>
Gera <pasta>/previews/*.png: montagem, explodida, cabeca aberta, pecas na mesa e encaixes.
"""
import bpy, bmesh, sys, os, json, math
from mathutils import Vector, Matrix

D = sys.argv[sys.argv.index("--") + 1]
OUT = os.path.join(D, "previews"); os.makedirs(OUT, exist_ok=True)
rep = json.load(open(os.path.join(D, "relatorio_malhas_v31.json"), encoding="utf-8"))
P = rep["parametros"]; trim = P["floor_trim"]

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
PARTS = [("base", "01_base_rochosa.stl", (0.42, 0.42, 0.44, 1)),
         ("corpo", "02_corpo_corda_albatroz.stl", (0.86, 0.70, 0.55, 1)),
         ("cabeca_frente", "03a_cabeca_frente.stl", (0.82, 0.76, 0.68, 1)),
         ("cabeca_tras", "03b_cabeca_tras.stl", (0.62, 0.52, 0.42, 1))]


def material(name, col):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = col; b.inputs["Roughness"].default_value = 0.55
    return m


objs = {}; MONT = {}
for name, f, col in PARTS:
    bpy.ops.wm.stl_import(filepath=os.path.join(D, f))
    o = bpy.context.selected_objects[0]; o.name = name
    o.data.materials.append(material(name, col))
    MONT[name] = Matrix(rep["stl_para_montado"][name])
    objs[name] = o

# cavilhas na posicao montada (so para as previas)
dmat = material("cavilha", (0.85, 0.15, 0.1, 1))
for i, (x, z) in enumerate(rep["cavilhas_xz"]):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=P["dowel_r"], radius2=P["dowel_r"], depth=P["dowel_len"])
    me = bpy.data.meshes.new(f"cav{i}"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(f"cav{i}", me); sc.collection.objects.link(o); me.materials.append(dmat)
    MONT[o.name] = Matrix.Translation((x, P["head_split_y"], z - trim)) @ Matrix.Rotation(-math.pi / 2, 4, "X")
    objs[o.name] = o
DOW = [n for n in objs if n.startswith("cav")]


def place(offsets=None):
    offsets = offsets or {}
    for n, o in objs.items():
        o.matrix_world = Matrix.Translation(offsets.get(n, (0, 0, 0))) @ MONT[n]
    bpy.context.view_layer.update()


w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.25, 0.27, 0.3, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
for rot, e in [((50, 0, -30), 3.0), ((60, 0, 140), 1.5), ((80, 0, 10), 1.6)]:
    ld = bpy.data.lights.new("s", "SUN"); ld.energy = e
    lo = bpy.data.objects.new("s", ld); lo.rotation_euler = [math.radians(a) for a in rot]
    sc.collection.objects.link(lo)
cd = bpy.data.cameras.new("c"); cd.type = "ORTHO"; cd.clip_end = 2000
cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam
sc.render.engine = "BLENDER_EEVEE"
sc.view_settings.view_transform = "Standard"


def bounds(names):
    pts = [objs[n].matrix_world @ Vector(v) for n in names for v in objs[n].bound_box]
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return mn, mx


def show(names):
    for n, o in objs.items():
        o.hide_render = n not in names


def shot(fname, d, names, res=(700, 800), pad=1.1, target=None, scale=None):
    show(names)
    mn, mx = bounds(names)
    sc.render.resolution_x, sc.render.resolution_y = res
    cd.ortho_scale = scale or max(mx - mn) * pad
    d = Vector(d).normalized(); t = target or (mn + mx) / 2
    cam.location = t + d * 600
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(OUT, fname)
    bpy.ops.render.render(write_still=True)


MAIN = ["base", "corpo", "cabeca_frente", "cabeca_tras"]
place()
for n, d in [("frente", (0, -1, 0)), ("lado", (1, 0, 0)), ("costas", (0, 1, 0)), ("3-4", (0.7, -0.7, 0.35))]:
    shot(f"montagem_{n}.png", d, MAIN)

# explodida: metades da cabeca abertas para frente/tras, cavilhas no meio
ex = {"cabeca_frente": (0, -22, 34), "cabeca_tras": (0, 22, 34), "corpo": (0, 0, 14)}
ex.update({n: (0, 0, 34) for n in DOW})
place(ex)
shot("explodida_3-4.png", (0.8, -0.45, 0.3), MAIN + DOW, (800, 900), 1.05)
shot("explodida_lado.png", (1, 0, 0.05), MAIN + DOW, (800, 900), 1.05)

# cabeca aberta: as duas faces de colagem com os furos das cavilhas
place({"cabeca_frente": (-55, 0, 0), "cabeca_tras": (55, 0, 0)})
objs["cabeca_frente"].matrix_world = Matrix.Translation((-55, 0, 0)) @ Matrix.Rotation(math.pi, 4, "Z") @ MONT["cabeca_frente"]   # face de corte (+Y) virada para a camera
objs["cabeca_tras"].matrix_world = Matrix.Translation((55, 0, 0)) @ MONT["cabeca_tras"]
bpy.context.view_layer.update()
shot("cabeca_aberta_faces_de_colagem.png", (0, -1, 0.15), ["cabeca_frente", "cabeca_tras"], (1000, 600), 1.05)

# pecas como vao na mesa (STL sem transformacao), lado a lado
for n, o in objs.items():
    o.matrix_world = Matrix.Identity(4)
bpy.ops.wm.stl_import(filepath=os.path.join(D, "04_cavilhas_cabeca_x4.stl"))
cv = bpy.context.selected_objects[0]; cv.name = "cavilhas"; cv.data.materials.append(dmat); objs["cavilhas"] = cv; MONT["cavilhas"] = Matrix.Identity(4)
lay = {"base": (-95, 45), "corpo": (-20, 45), "cabeca_frente": (60, 45), "cabeca_tras": (60, -45), "cavilhas": (-20, -40)}
for n, (x, y) in lay.items():
    objs[n].matrix_world = Matrix.Translation((x, y, 0))
bpy.context.view_layer.update()
plate = bpy.data.meshes.new("mesa"); bmp = bmesh.new()
bmesh.ops.create_grid(bmp, x_segments=1, y_segments=1, size=125); bmp.to_mesh(plate); bmp.free()
po = bpy.data.objects.new("mesa", plate); sc.collection.objects.link(po); plate.materials.append(material("mesa", (0.15, 0.15, 0.17, 1)))
po.location = (-15, 0, -0.05); objs["mesa"] = po; MONT["mesa"] = Matrix.Identity(4)
shot("pecas_na_mesa.png", (0.3, -0.6, 0.8), list(lay) + ["mesa"], (1100, 850), 1.08)

# detalhe: pino do pescoco
po.hide_render = True
place()
nz = P["neck_z"] - trim; px, py = P["neck_pin"]
shot("encaixe_pino_pescoco.png", (0.3, -0.6, 0.75), ["corpo"], (700, 600), target=Vector((px, py, nz)), scale=45)
print("PREVIEWS OK")
