"""
Ancient Mariner v3.1 (FDM, PLA) - engenharia de impressao sobre a malha esculpida pelo Tripo3D.

Uso:
  blender -b --factory-startup -P build_v31.py -- <entrada.glb> <pasta_saida> [--quick]

Etapas (1-6 iguais a v3, com folgas para PLA):
  1. importa o GLB (metros -> mm), apara o fundo para ficar plano
  2. reduz a malha (decimate) para um tamanho util de STL
  3. corta so o anel do pescoco (z=NECK_Z) e o anel dos pes (z=FEET_Z):
     cabelo e barba que pendem abaixo do corte continuam presos a cabeca
  4. separa base / corpo / cabeca, fecha os cortes com tampas planas
  5. pino em D no pescoco (corpo) + encaixe na cabeca; 2 pinos na base + furos nos pes
  5b. divide a cabeca num plano vertical (y=HEAD_SPLIT_Y) em frente e tras, com furos
      para cavilhas soltas (impressas a parte), posicionadas automaticamente onde ha
      material suficiente dos dois lados
  6. verifica: estanque, sem interferencia, encaixes livres
  7. exporta STL ja deitados na posicao de impressao (face de corte na mesa) + relatorio
"""
import bpy, bmesh, sys, os, json, math
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, OUT = argv[0], argv[1]
QUICK = "--quick" in argv
os.makedirs(OUT, exist_ok=True)

P = dict(
    floor_trim=0.8,          # mm aparados do fundo da base (garante apoio plano)
    target_tris=250_000 if QUICK else 2_000_000,
    neck_z=84.0,             # plano de corte do pescoco
    neck_region=(-16, 13, -16, 7),   # xmin,xmax,ymin,ymax do anel do pescoco
    neck_pin=(-1.2, -4.4),   # centro do pino
    neck_pin_r=4.5, neck_pin_h=8.0, neck_pin_root=4.0, neck_flat=3.3,
    feet_z=13.2,             # plano de corte dos pes
    feet_regions=[(1, 25, -23, 9), (-32, -9, -24, 7)],
    foot_pins=[(11.5, -4.5), (-18.0, -6.0)],
    foot_pin_r=2.5, foot_pin_h=5.0, foot_pin_root=2.0,
    clear=0.30,              # folga radial e de topo nos encaixes (PLA)
    head_split_y=10.0,       # plano vertical que divide a cabeca em frente / tras
    dowel_r=2.0, dowel_len=10.0, dowel_clear=0.25, dowel_n=3,
    dowel_margin=1.6,        # parede minima em volta do furo da cavilha
    dowel_flat=0.4,          # lado reto na cavilha para imprimir deitada sem suporte
)


def log(*a):
    print("[v3.1]", *a, flush=True)


# ----------------------------------------------------------------- utilidades
def mesh_obj(name, bm):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def apply_mods(o):
    bpy.context.view_layer.objects.active = o
    for m in list(o.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)


def boolean(o, cutter, op):
    """booleana com o solver MANIFOLD (rapido); se ele recusar a malha, usa o EXACT"""
    for solver in ("MANIFOLD", "EXACT"):
        m = o.modifiers.new("b", "BOOLEAN")
        m.operation = op
        m.object = cutter
        try:
            m.solver = solver
        except Exception:
            o.modifiers.remove(m); continue
        try:
            apply_mods(o)
            return solver
        except RuntimeError as e:
            log("   booleana", solver, "recusada em", o.name, ":", str(e).strip())
            o.modifiers.remove(m)
    raise RuntimeError("booleana falhou em " + o.name)


def tri_count(o):
    o.data.calc_loop_triangles()
    return len(o.data.loop_triangles)


def stats(o):
    bm = bmesh.new(); bm.from_mesh(o.data)
    nm = sum(1 for e in bm.edges if not e.is_manifold)
    bd = sum(1 for e in bm.edges if e.is_boundary)
    vol = bm.calc_volume(signed=True)
    bm.free()
    co = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    mn, mx = co.min(0), co.max(0)
    return dict(tris=tri_count(o), non_manifold_edges=nm, boundary_edges=bd,
                watertight=(nm == 0 and bd == 0), volume_mm3=round(vol, 1),
                bbox_min=[round(float(x), 2) for x in mn], bbox_max=[round(float(x), 2) for x in mx],
                size_mm=[round(float(x), 2) for x in (mx - mn)])


def com(o):
    o.data.calc_loop_triangles()
    n = len(o.data.vertices)
    V = np.empty(n * 3); o.data.vertices.foreach_get("co", V); V = V.reshape(-1, 3)
    T = np.empty(len(o.data.loop_triangles) * 3, dtype=np.int64)
    o.data.loop_triangles.foreach_get("vertices", T); T = T.reshape(-1, 3)
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    v6 = (a * np.cross(b, c)).sum(1)
    return ((a + b + c) * v6[:, None]).sum(0) / (4 * v6.sum()), v6.sum() / 6


def cylinder(name, cx, cy, r, z0, z1, flat=None, seg=64):
    """cilindro vertical; flat = distancia do centro ate o lado plano (frente, -Y)"""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=z1 - z0)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(cx, cy, (z0 + z1) / 2))
    o = mesh_obj(name, bm); bm.free()
    if flat is not None:
        box = cube("flatcut", (cx - r - 1, cx + r + 1), (cy - r - 5, cy - flat), (z0 - 1, z1 + 1))
        boolean(o, box, "DIFFERENCE")
        bpy.data.objects.remove(box)
    return o


def cube(name, xs, ys, zs):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((xs[0] if v.co.x < 0 else xs[1], ys[0] if v.co.y < 0 else ys[1], zs[0] if v.co.z < 0 else zs[1]))
    o = mesh_obj(name, bm); bm.free()
    return o


# ----------------------------------------------------------------- 1. importar
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
src = [o for o in bpy.data.objects if o.type == "MESH"][0]
for o in list(bpy.data.objects):
    if o is not src:
        bpy.data.objects.remove(o)
src.parent = None
bpy.context.view_layer.objects.active = src
src.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
src.data.transform(Matrix.Diagonal((1000.0, 1000.0, 1000.0, 1.0)))  # m -> mm
src.data.materials.clear()
src.data.update()
log("importado", tri_count(src), "tris")

# ----------------------------------------------------------------- 2. reduzir
r = P["target_tris"] / tri_count(src)
if r < 1:
    m = src.modifiers.new("d", "DECIMATE"); m.ratio = r; m.use_collapse_triangulate = True
    apply_mods(src)
log("reduzido", tri_count(src), "tris")


# ----------------------------------------------------------------- 3. cortes
def plane_loops(bm, z):
    """arestas no plano z agrupadas em lacos conectados"""
    eps = 1e-4
    E = [e for e in bm.edges if abs(e.verts[0].co.z - z) < eps and abs(e.verts[1].co.z - z) < eps]
    Es = set(E); seen = set(); loops = []
    for e in E:
        if e in seen: continue
        st = [e]; seen.add(e); grp = []
        while st:
            x = st.pop(); grp.append(x)
            for v in x.verts:
                for f in v.link_edges:
                    if f in Es and f not in seen:
                        seen.add(f); st.append(f)
        loops.append(grp)
    return loops


def loop_info(grp):
    vs = {v for e in grp for v in e.verts}
    xs = [v.co.x for v in vs]; ys = [v.co.y for v in vs]
    return (sum(xs) / len(xs), sum(ys) / len(ys), min(xs), max(xs), min(ys), max(ys))


def fill_holes(bm):
    """fecha cada borda aberta separadamente (as duas bordas de um corte sao coincidentes
    e nao podem ser preenchidas juntas)"""
    bnd = {e for e in bm.edges if e.is_boundary}
    seen = set(); n = 0
    for e in list(bnd):
        if e in seen: continue
        st = [e]; seen.add(e); grp = []
        while st:
            x = st.pop(); grp.append(x)
            for v in x.verts:
                for f in v.link_edges:
                    if f in bnd and f not in seen:
                        seen.add(f); st.append(f)
        bmesh.ops.triangle_fill(bm, edges=grp, use_beauty=True)
        if any(x.is_valid and x.is_boundary for x in grp):
            # laco degenerado (pontos colineares/minusculos): face n-gono e depois triangula
            g2 = [x for x in grp if x.is_valid and x.is_boundary]
            try:
                r_ = bmesh.ops.contextual_create(bm, geom=g2)
                bmesh.ops.triangulate(bm, faces=r_["faces"])
            except Exception:
                vs = list({v for x in g2 for v in x.verts})
                bmesh.ops.remove_doubles(bm, verts=vs, dist=0.05)
        n += 1
    left = sum(1 for e in bm.edges if e.is_boundary)
    assert left == 0, f"{left} arestas de borda sem fechar"
    return n


# fundo plano: remove tudo abaixo de floor_trim (o fundo do Tripo ondula entre 0 e 0,8 mm).
# As coordenadas originais sao mantidas ate a exportacao (ver TRIM no passo 7).
_box = cube("trim", (-200, 200), (-200, 200), (-50, P["floor_trim"]))
log("fundo aparado com", boolean(src, _box, "DIFFERENCE"))
bpy.data.objects.remove(_box)

bm = bmesh.new(); bm.from_mesh(src.data)
split_report = {}

for tag, z, regions in [("pescoco", P["neck_z"], [P["neck_region"]]), ("pes", P["feet_z"], P["feet_regions"])]:
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5,
                           plane_co=(0, 0, z), plane_no=(0, 0, 1))
    loops = plane_loops(bm, z)
    chosen = []; rep = []
    for g in loops:
        cx, cy, x0, x1, y0, y1 = loop_info(g)
        hit = any(a <= cx <= b and c <= cy <= d for a, b, c, d in regions)
        rep.append(dict(centro=[round(cx, 1), round(cy, 1)], bbox=[round(x0, 1), round(x1, 1), round(y0, 1), round(y1, 1)],
                        arestas=len(g), cortado=hit))
        if hit: chosen += g
    split_report[tag] = rep
    log(tag, "lacos no plano:", len(loops), "cortados:", sum(r["cortado"] for r in rep))
    for r_ in rep: log("   ", r_)
    bmesh.ops.split_edges(bm, edges=chosen)
    log("   tampas:", fill_holes(bm))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])

# separar pecas soltas
bm.verts.ensure_lookup_table()
seen = set(); comps = []
for v in bm.verts:
    if v.index in seen: continue
    st = [v]; seen.add(v.index); grp = []
    while st:
        x = st.pop(); grp.append(x)
        for e in x.link_edges:
            w = e.other_vert(x)
            if w.index not in seen:
                seen.add(w.index); st.append(w)
    comps.append(grp)
comps.sort(key=len, reverse=True)
log("componentes apos corte:", [len(c) for c in comps[:8]], "total", len(comps))


def comp_to_obj(name, verts):
    vs = set(verts)
    faces = {f for v in verts for f in v.link_faces}
    nb = bmesh.new()
    mp = {}
    for v in vs:
        mp[v] = nb.verts.new(v.co)
    for f in faces:
        try:
            nb.faces.new([mp[v] for v in f.verts])
        except ValueError:
            pass
    bmesh.ops.recalc_face_normals(nb, faces=nb.faces[:])
    o = mesh_obj(name, nb); nb.free()
    return o


parts = [comp_to_obj(f"c{i}", c) for i, c in enumerate(comps)]
bm.free()
bpy.data.objects.remove(src)


def zmin(o):
    return min(v.co.z for v in o.data.vertices)


big = [o for o in parts if len(o.data.vertices) > 1000]
small = [o for o in parts if len(o.data.vertices) <= 1000]
assert len(big) == 3, f"esperava 3 pecas grandes, obtive {len(big)}: ha outra ligacao entre cabeca/corpo/base"
fragments = []
for o in small:
    co = [v.co for v in o.data.vertices]
    fr = dict(verts=len(co), z=[round(min(c.z for c in co), 2), round(max(c.z for c in co), 2)],
              xy=[round(sum(c.x for c in co) / len(co), 1), round(sum(c.y for c in co) / len(co), 1)])
    fragments.append(fr)
    log("descartando fragmento solto", fr)
    bpy.data.objects.remove(o)
big.sort(key=zmin)
base, body, head = big
base.name, body.name, head.name = "base", "corpo", "cabeca"
for o in big:
    o.data.name = o.name
log("pecas:", [(o.name, round(zmin(o), 1)) for o in big])

# ----------------------------------------------------------------- 5. encaixes
nx, ny = P["neck_pin"]; zc = P["neck_z"]; c = P["clear"]
pin = cylinder("pin_neck", nx, ny, P["neck_pin_r"], zc - P["neck_pin_root"], zc + P["neck_pin_h"], flat=P["neck_flat"])
boolean(body, pin, "UNION")
sock = cylinder("sock_neck", nx, ny, P["neck_pin_r"] + c, zc - 1, zc + P["neck_pin_h"] + c * 2, flat=P["neck_flat"] + c)
boolean(head, sock, "DIFFERENCE")
for o in (pin, sock): bpy.data.objects.remove(o)

zf = P["feet_z"]
for i, (px, py) in enumerate(P["foot_pins"]):
    fp = cylinder(f"pin_foot{i}", px, py, P["foot_pin_r"], zf - P["foot_pin_root"], zf + P["foot_pin_h"])
    boolean(base, fp, "UNION")
    fh = cylinder(f"hole_foot{i}", px, py, P["foot_pin_r"] + c, zf - 1, zf + P["foot_pin_h"] + c * 2)
    boolean(body, fh, "DIFFERENCE")
    for o in (fp, fh): bpy.data.objects.remove(o)
log("encaixes prontos")

# ----------------------------------------------------------------- 5b. cabeca em 2 metades
YS = P["head_split_y"]; DR = P["dowel_r"]; DH = P["dowel_len"] / 2 + 0.4   # profundidade de cada furo
HR = DR + P["dowel_clear"]


def dowel_sites(obj):
    """pontos (x,z) no plano y=YS com material dos dois lados para o furo + parede"""
    tree = BVHTree.FromObject(obj, bpy.context.evaluated_depsgraph_get())
    need = DH + P["dowel_margin"]; rr = HR + P["dowel_margin"]

    def solid(x, z):
        for d in (Vector((0, -1, 0)), Vector((0, 1, 0))):
            h = tree.ray_cast(Vector((x, YS, z)), d)
            if h[0] is None or h[1].dot(d) <= 0 or h[3] < need:   # normal na mesma direcao = estamos dentro
                return False
        return True

    ok = []
    s = stats(obj)
    for x in np.arange(s["bbox_min"][0], s["bbox_max"][0], 1.0):
        for z in np.arange(s["bbox_min"][2], s["bbox_max"][2], 1.0):
            if all(solid(x + rr * math.cos(a), z + rr * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 13)) and solid(x, z):
                ok.append(Vector((float(x), float(z))))
    assert len(ok) >= P["dowel_n"], "sem area suficiente para as cavilhas no plano da cabeca"
    cen = sum(ok, Vector((0, 0))) / len(ok)
    pick = [max(ok, key=lambda p: (p - cen).length)]
    while len(pick) < P["dowel_n"]:
        pick.append(max(ok, key=lambda p: min((p - q).length for q in pick)))
    return pick, len(ok)


sites, nsites = dowel_sites(head)
log("cavilhas em (x,z):", [tuple(round(a, 1) for a in p) for p in sites], "de", nsites, "pontos validos")


def ycyl(name, x, z, r, y0, y1, seg=48):
    o = cylinder(name, 0, 0, r, y0, y1, seg=seg)       # cilindro em Z ...
    o.data.transform(Matrix.Translation((x, 0, 0)) @ Matrix.Translation((0, 0, z)) @ Matrix.Rotation(-math.pi / 2, 4, "X"))
    return o                                           # ... deitado ao longo de Y (Z->Y)


halves = {}
for side, yr in (("cabeca_frente", (-200, YS)), ("cabeca_tras", (YS, 200))):
    h = head.copy(); h.data = head.data.copy(); h.name = side; h.data.name = side
    bpy.context.scene.collection.objects.link(h)
    box = cube("half", (-200, 200), yr, (-50, 300))
    boolean(h, box, "INTERSECT"); bpy.data.objects.remove(box)
    halves[side] = h
for i, p in enumerate(sites):
    hole = ycyl(f"furo{i}", p.x, p.y, HR, YS - DH, YS + DH)
    for h in halves.values():
        boolean(h, hole, "DIFFERENCE")
    bpy.data.objects.remove(hole)
bpy.data.objects.remove(head)
head_f, head_b = halves["cabeca_frente"], halves["cabeca_tras"]

# cavilhas na posicao montada (para verificar) e, depois, deitadas para impressao
dowels = []
for i, p in enumerate(sites):
    d = ycyl(f"cavilha{i}", p.x, p.y, DR, YS - P["dowel_len"] / 2, YS + P["dowel_len"] / 2)
    dowels.append(d)
big = [base, body, head_f, head_b]
log("cabeca dividida em y =", YS)

# ----------------------------------------------------------------- 6. verificar
report = dict(fonte=os.path.basename(SRC), versao="3.1 FDM", parametros=P, lacos_de_corte=split_report,
              cavilhas_xz=[[round(p.x, 2), round(p.y, 2)] for p in sites], pontos_validos_cavilha=nsites,
              pecas={}, interferencias_mm3={}, fragmentos_descartados=fragments,
              nota_coordenadas="medidas no sistema original do GLB; no STL montado tudo desce floor_trim mm (fundo em Z=0)")
for o in big + dowels[:1]:
    report["pecas"][o.name] = stats(o)
    log(o.name, report["pecas"][o.name])


def inter_vol(a, b):
    tmp = a.copy(); tmp.data = a.data.copy()
    bpy.context.scene.collection.objects.link(tmp)
    boolean(tmp, b, "INTERSECT")
    bmv = bmesh.new(); bmv.from_mesh(tmp.data); v = abs(bmv.calc_volume()); bmv.free()
    bpy.data.objects.remove(tmp)
    return round(v, 3)


pairs = [(head_f, head_b), (head_f, body), (head_b, body), (body, base), (head_f, base), (head_b, base)]
pairs += [(d, h) for d in dowels for h in (head_f, head_b)]
for a, b in pairs:
    report["interferencias_mm3"][f"{a.name} x {b.name}"] = inter_vol(a, b)
log("interferencias", report["interferencias_mm3"])


def vertical_clearance(upper, lower, step=0.5):
    """menor folga vertical entre o ponto mais baixo de 'upper' e o mais alto de 'lower'
    em cada coluna XY: >= 0 significa que 'upper' sai/entra na vertical sem colidir"""
    tu = BVHTree.FromObject(upper, bpy.context.evaluated_depsgraph_get())
    tl = BVHTree.FromObject(lower, bpy.context.evaluated_depsgraph_get())
    su, sl = stats(upper), stats(lower)
    x0 = max(su["bbox_min"][0], sl["bbox_min"][0]); x1 = min(su["bbox_max"][0], sl["bbox_max"][0])
    y0 = max(su["bbox_min"][1], sl["bbox_min"][1]); y1 = min(su["bbox_max"][1], sl["bbox_max"][1])
    worst = (1e9, None)
    for x in np.arange(x0, x1, step):
        for y in np.arange(y0, y1, step):
            hu = tu.ray_cast(Vector((x, y, -10)), Vector((0, 0, 1)))
            hl = tl.ray_cast(Vector((x, y, 400)), Vector((0, 0, -1)))
            if hu[0] is None or hl[0] is None: continue
            g = hu[0].z - hl[0].z
            if g < worst[0]: worst = (g, (round(float(x), 1), round(float(y), 1)))
    if worst[1] is None:
        return 'sem sobreposicao em planta'
    return round(worst[0], 3), worst[1]


report["folga_vertical_min_mm"] = {
    "cabeca (frente) sobre corpo": vertical_clearance(head_f, body),
    "cabeca (tras) sobre corpo": vertical_clearance(head_b, body),
    "corpo sobre base": vertical_clearance(body, base),
}
log("folga vertical", report["folga_vertical_min_mm"])

allc = []; tv = 0
for o in big:
    cm, v = com(o); allc.append(cm * v); tv += v
cm = sum(allc) / tv
report["centro_de_massa_montado_mm"] = [round(float(cm[0]), 2), round(float(cm[1]), 2), round(float(cm[2]) - P["floor_trim"], 2)]
report["volume_total_mm3"] = round(float(tv), 1)
report["altura_montada_mm"] = round(max(v.co.z for o in (head_f, head_b) for v in o.data.vertices) - P["floor_trim"], 2)

# ----------------------------------------------------------------- 7. exportar


def overhang_area(o, ang=45.0):
    """area (mm2) virada para baixo alem de 'ang' graus, fora da mesa: estimativa de quanto suporte a peca pede"""
    lim = -math.sin(math.radians(ang))
    a = 0.0
    for f in o.data.polygons:
        if f.normal.z < lim and f.center.z > 0.3:
            a += f.area
    return round(a)


def export(objs, fname):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.wm.stl_export(filepath=os.path.join(OUT, fname), export_selected_objects=True, apply_modifiers=True)


TRIM = Matrix.Translation((0, 0, -P["floor_trim"]))
for o in big + dowels:
    o.data.transform(TRIM)
export(big + dowels, "00_visualizacao_montada.stl")

# posicao de impressao: base e corpo como estao; metades da cabeca com a face de corte na mesa
ROT = {
    "base": Matrix.Identity(4),
    "corpo": Matrix.Identity(4),
    "cabeca_frente": Matrix.Rotation(-math.pi / 2, 4, "X"),   # +Y (face de corte) vira -Z: rosto para cima
    "cabeca_tras": Matrix.Rotation(math.pi / 2, 4, "X"),      # -Y (face de corte) vira -Z: nuca para cima
}
FILES = {"base": "01_base_rochosa.stl", "corpo": "02_corpo_corda_albatroz.stl",
         "cabeca_frente": "03a_cabeca_frente.stl", "cabeca_tras": "03b_cabeca_tras.stl"}
report["stl_para_montado"] = {}
for o in big:
    R = ROT[o.name]
    o.data.transform(R)
    s = stats(o)
    off = Vector((-(s["bbox_min"][0] + s["bbox_max"][0]) / 2, -(s["bbox_min"][1] + s["bbox_max"][1]) / 2, -s["bbox_min"][2]))
    o.data.transform(Matrix.Translation(off))
    M = (Matrix.Translation(off) @ R).inverted()      # STL -> posicao montada (fundo da base em Z=0)
    report["stl_para_montado"][o.name] = [[round(M[i][j], 6) for j in range(4)] for i in range(4)]
    report["pecas"][o.name]["tamanho_na_mesa_mm"] = stats(o)["size_mm"]
    report["pecas"][o.name]["area_em_balanco_mm2"] = overhang_area(o)
    log(o.name, "na mesa:", stats(o)["size_mm"], "balanco mm2:", report["pecas"][o.name]["area_em_balanco_mm2"])
    export([o], FILES[o.name])

# cavilhas: deitadas ao longo de X, com um lado reto apoiado na mesa, lado a lado
bm = bmesh.new()
for i in range(P["dowel_n"] + 1):                     # +1 de reserva
    tmp = bmesh.new()
    bmesh.ops.create_cone(tmp, cap_ends=True, segments=48, radius1=DR, radius2=DR, depth=P["dowel_len"])
    bmesh.ops.rotate(tmp, verts=tmp.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, "Y"))
    bmesh.ops.translate(tmp, verts=tmp.verts, vec=(0, i * (2 * DR + 4), DR))
    me = bpy.data.meshes.new("t"); tmp.to_mesh(me); bm.from_mesh(me); bpy.data.meshes.remove(me); tmp.free()
pins = mesh_obj("cavilhas", bm); bm.free()
flat = cube("flat", (-50, 50), (-50, 50), (-5, P["dowel_flat"]))
boolean(pins, flat, "DIFFERENCE"); bpy.data.objects.remove(flat)
pins.data.transform(Matrix.Translation((0, 0, -P["dowel_flat"])))
report["pecas"]["cavilhas"] = stats(pins)
export([pins], "04_cavilhas_cabeca_x4.stl")

with open(os.path.join(OUT, "relatorio_malhas_v31.json"), "w", encoding="utf-8") as f:
    json.dump(report, f, ensure_ascii=False, indent=2, default=float)
log("FIM")
