"""Junta renders da v1 e da v2 lado a lado (Blender + numpy).
Uso: blender -b --factory-startup -P comparar.py -- <pasta_v1_prefixo> <pasta_v2_prefixo> <saida_prefixo>
"""
import bpy, sys, numpy as np

a = sys.argv[sys.argv.index("--") + 1:]
p1, p2, out = a[0], a[1], a[2]
VIEWS = {"front": "frente", "side": "lado", "back": "costas", "q": "3-4", "head": "cabeca", "torso": "tronco"}

def load(path):
    im = bpy.data.images.load(path)
    w, h = im.size
    px = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)
    bpy.data.images.remove(im)
    return px

def label(h, w, text):
    """Faixa de título renderizada com o texto embutido do Blender."""
    sc = bpy.data.scenes.new("lbl")
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.film_transparent = False
    world = bpy.data.worlds.new("lw"); sc.world = world; world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.08, 0.08, 0.1, 1)
    cu = bpy.data.curves.new("t", 'FONT'); cu.body = text; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.size = 1.0
    ob = bpy.data.objects.new("t", cu); sc.collection.objects.link(ob)
    mat = bpy.data.materials.new("m"); mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (1, 0.85, 0.55, 1); em.inputs[1].default_value = 3
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], o.inputs[0])
    cu.materials.append(mat)
    cd = bpy.data.cameras.new("c"); cd.type = 'ORTHO'; cd.ortho_scale = w / h * 1.6 if w > h else 1.6
    cam = bpy.data.objects.new("c", cd); cam.location = (0, 0, 5); sc.collection.objects.link(cam); sc.camera = cam
    sc.render.filepath = out + "_tmp_label.png"
    bpy.ops.render.render(write_still=True, scene=sc.name)
    px = load(out + "_tmp_label.png")
    bpy.data.scenes.remove(sc)
    return px

for v, nome in VIEWS.items():
    i1, i2 = load(f"{p1}_{v}.png"), load(f"{p2}_{v}.png")
    h, w = i1.shape[:2]
    gap = np.ones((h, 12, 4), np.float32); gap[..., :3] = 0.08
    top = np.concatenate([label(70, w, "v1"), np.tile(gap[:70], (1, 1, 1)), label(70, w, "v2")], axis=1)
    img = np.concatenate([i1, gap, i2], axis=1)
    full = np.concatenate([img, top], axis=0)   # pixels do Blender começam embaixo: faixa no topo
    H, W = full.shape[:2]
    im = bpy.data.images.new(f"cmp_{v}", W, H, alpha=True)
    im.pixels = full.ravel()
    im.filepath_raw = f"{out}_{nome}.png"; im.file_format = 'PNG'; im.save()
    print("salvo", im.filepath_raw)

import os
try:
    os.remove(out + "_tmp_label.png")
except OSError:
    pass
