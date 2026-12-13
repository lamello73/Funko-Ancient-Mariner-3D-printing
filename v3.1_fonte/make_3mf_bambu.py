"""
Gera um 3MF para o Bambu Studio com as pecas da v3.1 arrumadas numa placa de 256 x 256 mm
(X1 / P1 / A1) e configuracoes por peca (suporte, preenchimento, paredes, borda).

  blender -b --factory-startup -P make_3mf_bambu.py -- <pasta_v3.1> [saida.3mf]

Estrutura escrita (conforme bbs_3mf.cpp do Bambu Studio):
  [Content_Types].xml, _rels/.rels, 3D/3dmodel.model (malhas embutidas),
  Metadata/model_settings.config (nome + configuracoes de cada objeto, 1 placa),
  Metadata/plate_1.png (miniatura).
Nao inclui Metadata/project_settings.config (perfil completo de impressora): o Bambu Studio
abre com a impressora/filamento/processo que estiverem selecionados no momento.
"""
import bpy, bmesh, sys, os, math, zipfile, io, datetime
import numpy as np
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:]
D = argv[0]
OUT = argv[1] if len(argv) > 1 else os.path.join(D, "AncientMariner_v3.1_BambuStudio.3mf")
BED = 256.0

# (arquivo, nome no Bambu, centro XY na placa, configuracoes por objeto)
SUP = {"enable_support": "1", "support_type": "tree(auto)"}
INF = {"sparse_infill_density": "15%", "sparse_infill_pattern": "gyroid", "wall_loops": "3"}
PARTS = [
    ("03a_cabeca_frente.stl", "03a Cabeca frente (rosto para cima)", (62, 190), {**SUP, **INF}),
    ("03b_cabeca_tras.stl", "03b Cabeca tras (nuca para cima)", (176, 190), {**SUP, **INF}),
    ("01_base_rochosa.stl", "01 Base rochosa", (62, 82), {"enable_support": "0", "sparse_infill_density": "20%",
                                                         "sparse_infill_pattern": "gyroid", "wall_loops": "3"}),
    ("02_corpo_corda_albatroz.stl", "02 Corpo, corda e albatroz", (160, 82),
     {**SUP, **INF, "brim_type": "outer_only", "brim_width": "4"}),
    ("04_cavilhas_cabeca_x4.stl", "04 Cavilhas x4", (224, 82), {"enable_support": "0", "sparse_infill_density": "100%",
                                                              "wall_loops": "4"}),
]


def load_mesh(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.stl_import(filepath=path)
    o = bpy.context.selected_objects[0]
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    nm = sum(1 for e in bm.edges if not e.is_manifold)
    bm.verts.ensure_lookup_table()
    V = np.array([v.co[:] for v in bm.verts], dtype=np.float64)
    T = np.array([[v.index for v in f.verts] for f in bm.faces], dtype=np.int64)
    bm.free()
    return V, T, nm


def mesh_xml(V, T):
    out = io.StringIO()
    out.write("   <mesh>\n    <vertices>\n")
    out.write("".join('     <vertex x="%.4f" y="%.4f" z="%.4f"/>\n' % tuple(v) for v in V))
    out.write("    </vertices>\n    <triangles>\n")
    out.write("".join('     <triangle v1="%d" v2="%d" v3="%d"/>\n' % tuple(t) for t in T))
    out.write("    </triangles>\n   </mesh>\n")
    return out.getvalue()


def esc(s):
    return s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;").replace(">", "&gt;")


objects_xml, items_xml, cfg_xml, inst_xml, report = [], [], [], [], []
for oid, (fname, name, (cx, cy), cfg) in enumerate(PARTS, start=1):
    V, T, nm = load_mesh(os.path.join(D, fname))
    mn, mx = V.min(0), V.max(0)
    V = V - np.array([(mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2, mn[2]])   # centrado, apoiado em z=0
    size = mx - mn
    x0, x1, y0, y1 = cx - size[0] / 2, cx + size[0] / 2, cy - size[1] / 2, cy + size[1] / 2
    assert 2 <= x0 and x1 <= BED - 2 and 2 <= y0 and y1 <= BED - 2, f"{name} fora da placa"
    report.append((name, [round(float(s), 1) for s in size], len(T), nm, (round(x0, 1), round(x1, 1), round(y0, 1), round(y1, 1))))
    print("[3mf]", report[-1], flush=True)
    objects_xml.append(f'  <object id="{oid}" type="model">\n' + mesh_xml(V, T) + "  </object>\n")
    items_xml.append(f'  <item objectid="{oid}" transform="1 0 0 0 1 0 0 0 1 {cx:.3f} {cy:.3f} 0" printable="1"/>\n')
    meta = [f'    <metadata key="name" value="{esc(name)}"/>\n', '    <metadata key="extruder" value="1"/>\n']
    meta += [f'    <metadata key="{k}" value="{esc(v)}"/>\n' for k, v in cfg.items()]
    meta.append(f'    <metadata face_count="{len(T)}"/>\n')
    cfg_xml.append(f'  <object id="{oid}">\n' + "".join(meta) + "  </object>\n")
    inst_xml.append(f'    <model_instance>\n      <metadata key="object_id" value="{oid}"/>\n'
                    f'      <metadata key="instance_id" value="0"/>\n      <metadata key="identify_id" value="{100 + oid}"/>\n'
                    f'    </model_instance>\n')

# miniatura: vista de cima das pecas na placa
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
mat = bpy.data.materials.new("m"); mat.use_nodes = True
mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.85, 0.78, 0.68, 1)
for fname, name, (cx, cy), cfg in PARTS:
    bpy.ops.wm.stl_import(filepath=os.path.join(D, fname))
    o = bpy.context.selected_objects[0]
    bb = [Vector(v) for v in o.bound_box]
    o.location = (cx - (min(b.x for b in bb) + max(b.x for b in bb)) / 2, cy - (min(b.y for b in bb) + max(b.y for b in bb)) / 2, -min(b.z for b in bb))
    o.data.materials.append(mat)
bpy.ops.mesh.primitive_plane_add(size=BED, location=(BED / 2, BED / 2, -0.05))
pm = bpy.data.materials.new("p"); pm.use_nodes = True
pm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.12, 0.12, 0.13, 1)
bpy.context.object.data.materials.append(pm)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.3, 0.32, 0.35, 1)
ld = bpy.data.lights.new("s", "SUN"); ld.energy = 3.5
lo = bpy.data.objects.new("s", ld); lo.rotation_euler = (math.radians(35), 0, math.radians(-25)); sc.collection.objects.link(lo)
cd = bpy.data.cameras.new("c"); cd.type = "ORTHO"; cd.ortho_scale = BED * 1.05
cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam
d = Vector((0, -0.45, 1)).normalized(); t = Vector((BED / 2, BED / 2, 20))
cam.location = t + d * 500; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); cd.clip_end = 2000
sc.render.engine = "BLENDER_EEVEE"; sc.view_settings.view_transform = "Standard"
sc.render.resolution_x = sc.render.resolution_y = 512
thumb = os.path.join(os.path.dirname(OUT), "_plate_1.png")
sc.render.filepath = thumb; bpy.ops.render.render(write_still=True)

today = datetime.date.today().isoformat()
model = ('<?xml version="1.0" encoding="UTF-8"?>\n'
         '<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
         'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021">\n'
         ' <metadata name="Application">BambuStudio-02.00.00.00</metadata>\n'
         ' <metadata name="BambuStudio:3mfVersion">1</metadata>\n'
         f' <metadata name="CreationDate">{today}</metadata>\n'
         f' <metadata name="ModificationDate">{today}</metadata>\n'
         ' <metadata name="Title">The Ancient Mariner v3.1 (FDM)</metadata>\n'
         ' <metadata name="Description">Boneco estilo cabecudo inspirado em The Rime of the Ancient Mariner. Escultura Tripo3D, engenharia v3.1 para PLA.</metadata>\n'
         ' <resources>\n' + "".join(objects_xml) + ' </resources>\n'
         ' <build>\n' + "".join(items_xml) + ' </build>\n</model>\n')
config = ('<?xml version="1.0" encoding="UTF-8"?>\n<config>\n' + "".join(cfg_xml) +
          '  <plate>\n    <metadata key="plater_id" value="1"/>\n    <metadata key="plater_name" value="Ancient Mariner v3.1"/>\n'
          '    <metadata key="locked" value="false"/>\n    <metadata key="thumbnail_file" value="Metadata/plate_1.png"/>\n'
          + "".join(inst_xml) + '  </plate>\n</config>\n')
content_types = ('<?xml version="1.0" encoding="UTF-8"?>\n'
                 '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
                 ' <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
                 ' <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n'
                 ' <Default Extension="png" ContentType="image/png"/>\n'
                 ' <Default Extension="gcode" ContentType="text/x.gcode"/>\n'
                 '</Types>')
rels = ('<?xml version="1.0" encoding="UTF-8"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
        ' <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n'
        ' <Relationship Target="/Metadata/plate_1.png" Id="rel-2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/thumbnail"/>\n'
        '</Relationships>')

with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    z.writestr("[Content_Types].xml", content_types)
    z.writestr("_rels/.rels", rels)
    z.writestr("3D/3dmodel.model", model)
    z.writestr("Metadata/model_settings.config", config)
    z.write(thumb, "Metadata/plate_1.png")
os.remove(thumb)
print("[3mf] OK", OUT, round(os.path.getsize(OUT) / 1e6, 1), "MB", flush=True)
