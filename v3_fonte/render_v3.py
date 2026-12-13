"""
Previas da v3.
  blender -b --factory-startup -P render_v3.py -- <pasta_v3>
Gera <pasta_v3>/previews/*.png: montagem (4 vistas + 3/4), explodida, e detalhes dos encaixes.
"""
import bpy, sys, os, json, math
from mathutils import Vector

D = sys.argv[sys.argv.index("--") + 1]
OUT = os.path.join(D, "previews"); os.makedirs(OUT, exist_ok=True)
rep = json.load(open(os.path.join(D, "relatorio_malhas_v3.json"), encoding="utf-8"))
trim = rep["parametros"]["floor_trim"]

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
PARTS = [("base", "01_base_rochosa.stl", (0.42, 0.42, 0.44, 1)),
         ("corpo", "02_corpo_corda_albatroz.stl", (0.86, 0.70, 0.55, 1)),
         ("cabeca", "03_cabeca.stl", (0.80, 0.74, 0.66, 1))]
objs = {}
for name, f, col in PARTS:
    bpy.ops.wm.stl_import(filepath=os.path.join(D, f))
    o = bpy.context.selected_objects[0]; o.name = name
    off = rep["pecas"][name]["deslocamento_aplicado_no_stl"]
    o.location = (-off[0], -off[1], -off[2])       # volta para a posicao montada (fundo da base em Z=0)
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = col; b.inputs["Roughness"].default_value = 0.55
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth() if False else None
    objs[name] = o

w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.25, 0.27, 0.3, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
for rot, e in [((50, 0, -30), 3.0), ((60, 0, 140), 1.5), ((80, 0, 10), 1.6)]:
    ld = bpy.data.lights.new("s", "SUN"); ld.energy = e
    lo = bpy.data.objects.new("s", ld); lo.rotation_euler = [math.radians(a) for a in rot]
    sc.collection.objects.link(lo)
cd = bpy.data.cameras.new("c"); cd.type = "ORTHO"
cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam
sc.render.engine = "BLENDER_EEVEE"
sc.view_settings.view_transform = "Standard"


def bounds(os_):
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(v) for o in os_ for v in o.bound_box]
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return mn, mx


def shot(fname, d, target, scale, res=(700, 800)):
    sc.render.resolution_x, sc.render.resolution_y = res
    cd.ortho_scale = scale
    d = Vector(d).normalized()
    cam.location = target + d * 400
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    cd.clip_end = 1000
    sc.render.filepath = os.path.join(OUT, fname)
    bpy.ops.render.render(write_still=True)


def show(names):
    for n, o in objs.items():
        o.hide_render = n not in names


# montagem
show(objs)
mn, mx = bounds(objs.values()); c = (mn + mx) / 2; s = max(mx - mn) * 1.1
for n, d in [("frente", (0, -1, 0)), ("lado", (1, 0, 0)), ("costas", (0, 1, 0)), ("3-4", (0.7, -0.7, 0.35))]:
    shot(f"montagem_{n}.png", d, c, s)

# explodida
objs["cabeca"].location.z += 30; objs["corpo"].location.z += 14
mn, mx = bounds(objs.values()); c = (mn + mx) / 2
shot("explodida_3-4.png", (0.75, -0.65, 0.25), c, max(mx - mn) * 1.05, (700, 900))
shot("explodida_lado.png", (1, 0, 0), c, max(mx - mn) * 1.05, (700, 900))
objs["cabeca"].location.z -= 30; objs["corpo"].location.z -= 14

# detalhes dos encaixes (luz extra vinda de baixo para as vistas inferiores)
ld = bpy.data.lights.new("baixo", "SUN"); ld.energy = 0.0
low = bpy.data.objects.new("baixo", ld); low.rotation_euler = (math.radians(180), 0, 0); sc.collection.objects.link(low)
nz = rep["parametros"]["neck_z"] - trim; px, py = rep["parametros"]["neck_pin"]
show(["corpo"]); shot("encaixe_pino_pescoco.png", (0.3, -0.6, 0.75), Vector((px, py, nz)), 45, (700, 600))
show(["cabeca"]); ld.energy = 3.0; shot("encaixe_cabeca_por_baixo.png", (0.05, -0.12, -1), Vector((0, 3, nz)), 110, (700, 600))
ld.energy = 0.0; show(["base"]); mn, mx = bounds([objs["base"]]); shot("encaixe_base_pinos.png", (0.2, -0.7, 0.8), (mn + mx) / 2, 95, (700, 600))
ld.energy = 3.0; show(["corpo"]); shot("encaixe_pes_por_baixo.png", (0.05, -0.12, -1), Vector((-3, -7, 12.4)), 70, (700, 600))
print("PREVIEWS OK")

# comparacao com o conceito (camera em perspectiva, parecida com a do Projeto_renderisado.png)
_root = os.path.dirname(os.path.abspath(D))
CONCEITO = next((os.path.join(_root, f) for f in ("Projeto_Trip3D.png", "Projeto_renderisado.png") if os.path.exists(os.path.join(_root, f))), "")
if os.path.exists(CONCEITO):
    import numpy as np
    ld.energy = 0.0; show(objs)
    cd.type = "PERSP"; cd.lens = 98
    sc.render.resolution_x = sc.render.resolution_y = 1024
    cam.location = Vector((0, -520, 118)); tgt = Vector((0, 0, 72))
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.film_transparent = True
    tmp = os.path.join(OUT, "_persp.png"); sc.render.filepath = tmp
    bpy.ops.render.render(write_still=True)
    a = bpy.data.images.load(CONCEITO); b = bpy.data.images.load(tmp)
    def arr(im, w, h):
        if tuple(im.size) != (w, h): im.scale(w, h)
        x = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)
        if im.channels == 4 and x[..., 3].min() < 1:   # compoe sobre branco
            x[..., :3] = x[..., :3] * x[..., 3:4] + (1 - x[..., 3:4]); x[..., 3] = 1
        return x
    A = arr(a, 1024, 1024); B = arr(b, 1024, 1024)
    M = np.concatenate([A, np.ones((1024, 24, 4), np.float32), B], 1)
    out = bpy.data.images.new("cmp", M.shape[1], M.shape[0]); out.pixels.foreach_set(M.ravel())
    out.filepath_raw = os.path.join(OUT, "comparacao_conceito_vs_v3.png"); out.file_format = "PNG"; out.save()
    os.remove(tmp)
    print("COMPARACAO OK")
