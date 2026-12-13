"""
The Ancient Mariner - gerador procedural v2 (Blender 5.x, modo background).

Uso:
  blender -b --factory-startup -P build_v2.py -- <pasta_saida>

Convenções: milímetros, Z para cima, frente do boneco = -Y.
Gera STL binários por peça (apoiados em Z=0 para impressão) e um STL da
montagem, além de relatorio_malhas_v2.json com verificações.
"""
import bpy, bmesh, math, random, json, os, sys, time
from mathutils import Vector, Quaternion, Matrix, Euler
from mathutils.bvhtree import BVHTree

ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = ARGV[0] if ARGV else os.path.join(os.path.dirname(__file__), "..")
QUICK = "--quick" in ARGV          # resolução baixa para iterar rápido
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
SC = bpy.context.scene
random.seed(7)

# ---------------------------------------------------------------- parâmetros
P = dict(
    base_top=12.0,          # topo plano da base (sola dos pés)
    neck_top=88.0,          # assento da cabeça
    neck_pin_r=4.0, neck_pin_h=10.0, neck_pin_flat=3.0,
    foot_pin_r=2.5, foot_pin_h=5.0,
    foot_xy=[(-10.0, -3.0), (10.0, -3.0)],
    clear_pin=0.25,         # folga radial pinos/alojamentos
    eye_r=9.5, eye_cyl=2.5, eye_dome=2.2, eye_clear=0.2,
    eye_c=[(-15.5, 115.0), (15.5, 115.0)],   # (x, z) do centro dos olhos
    rope_r=1.9, rope_gap=0.35,
    pocket_r=20.0, pocket_h=6.0,
)
RES = 0.6 if QUICK else 0.32
VOX = 0.6 if QUICK else 0.26

THR = 0.6
def K(s):  # raio visível / raio de influência de uma metaball isolada
    return math.sqrt(1 - (THR / s) ** (1 / 3))

# ---------------------------------------------------------------- utilidades
def link(obj):
    SC.collection.objects.link(obj); return obj

class MB:
    # O Blender limita size_x/y/z dos elementos a 20: tudo é construído em escala F
    # (coordenadas locais reduzidas) e a malha resultante é reescalada por 1/F.
    F = 0.25
    def __init__(self, name, res=RES):
        self.mb = bpy.data.metaballs.new(name)
        self.mb.resolution = res * self.F; self.mb.render_resolution = res * self.F
        self.mb.threshold = THR
        self.obj = link(bpy.data.objects.new(name, self.mb))
    def _e(self, t, c, s, neg):
        e = self.mb.elements.new(type=t); e.co = Vector(c) * self.F; e.stiffness = s
        e.use_negative = neg; return e
    def ball(self, c, R, s=3.0, neg=False):
        e = self._e('BALL', c, s, neg); e.radius = R / K(s) * self.F; return e
    def ell(self, c, semi, s=3.0, rot=(0, 0, 0), neg=False):
        e = self._e('ELLIPSOID', c, s, neg); e.radius = 1 / K(s)
        e.size_x, e.size_y, e.size_z = [a * self.F for a in semi]
        e.rotation = Euler([math.radians(a) for a in rot]).to_quaternion(); return e
    def cap(self, p0, p1, R, s=4.0, neg=False):
        p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
        e = self._e('CAPSULE', (p0 + p1) / 2, s, neg); e.radius = R / K(s) * self.F
        e.size_x = max(d.length / 2, 1e-3) * self.F
        e.rotation = Vector((1, 0, 0)).rotation_difference(d.normalized()) if d.length > 1e-6 else Quaternion()
        return e
    def cube(self, c, half, rnd, s=3.0):
        e = self._e('CUBE', c, s, False); e.radius = rnd / K(s) * self.F
        e.size_x, e.size_y, e.size_z = [(h - rnd) * self.F for h in half]; return e
    def chain(self, pts, radii, s=4.0):
        for i in range(len(pts) - 1):
            self.cap(pts[i], pts[i + 1], (radii[i] + radii[i + 1]) / 2, s)
    def mesh(self, name):
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(self.obj.evaluated_get(dg))
        me.transform(Matrix.Scale(1 / self.F, 4))
        bpy.data.objects.remove(self.obj)
        return link(bpy.data.objects.new(name, me))

def apply_mods(obj):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(obj.evaluated_get(dg))
    obj.modifiers.clear(); old = obj.data; obj.data = me
    bpy.data.meshes.remove(old)
    return obj

def bm_obj(name, bm):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return link(bpy.data.objects.new(name, me))

def join(objs, name):
    bm = bmesh.new()
    for o in objs:
        tmp = bmesh.new(); tmp.from_mesh(o.data); tmp.transform(o.matrix_world)
        me = bpy.data.meshes.new("t"); tmp.to_mesh(me); tmp.free()
        bm.from_mesh(me); bpy.data.meshes.remove(me)
    for o in objs:
        bpy.data.objects.remove(o)
    return bm_obj(name, bm)

def remesh(obj, vox=VOX, smooth_iters=0):
    m = obj.modifiers.new("r", 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = vox; m.adaptivity = 0.0
    apply_mods(obj)
    if smooth_iters:
        s = obj.modifiers.new("s", 'CORRECTIVE_SMOOTH'); s.iterations = smooth_iters
        s.smooth_type = 'SIMPLE'; s.use_only_smooth = True; s.factor = 0.5
        apply_mods(obj)
    return obj

def decimate(obj, max_faces):   # max_faces = triângulos
    n = sum(len(p.vertices) - 2 for p in obj.data.polygons)
    if n > max_faces:
        m = obj.modifiers.new("d", 'DECIMATE'); m.ratio = max_faces / n
        apply_mods(obj)
    return obj

def boolean(obj, other, op, remove=True):
    m = obj.modifiers.new("b", 'BOOLEAN'); m.operation = op; m.object = other
    try:
        m.solver = 'MANIFOLD'
    except Exception:
        m.solver = 'EXACT'
    apply_mods(obj)
    if remove:
        bpy.data.objects.remove(other)
    return obj

def lathe(name, prof, segs=96, mat=Matrix()):
    """Sólido de revolução em torno de Z. prof = [(r,z)...] começando e terminando em r=0."""
    bm = bmesh.new()
    rings = []
    for (r, z) in prof:
        if r < 1e-9:
            rings.append([bm.verts.new((0, 0, z))])
        else:
            rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / segs), r * math.sin(2 * math.pi * i / segs), z))
                          for i in range(segs)])
    for a, b in zip(rings[:-1], rings[1:]):
        if len(a) == 1 and len(b) == 1:
            continue
        for i in range(segs):
            j = (i + 1) % segs
            if len(a) == 1:
                bm.faces.new((a[0], b[j], b[i]))
            elif len(b) == 1:
                bm.faces.new((a[i], a[j], b[0]))
            else:
                bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.transform(mat)
    return bm_obj(name, bm)

def box(name, mn, mx):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    c = [(a + b) / 2 for a, b in zip(mn, mx)]; s = [b - a for a, b in zip(mn, mx)]
    bm.transform(Matrix.Translation(c) @ Matrix.Diagonal((*s, 1)))
    return bm_obj(name, bm)

def sphere(name, c, r, segs=48):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=segs // 2, radius=r)
    bm.transform(Matrix.Translation(c)); return bm_obj(name, bm)

def tube(name, pts, r, cyclic=False, res=3):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = r; cu.bevel_resolution = res; cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts):
        p.co = (*q, 1)
    sp.use_cyclic_u = cyclic
    o = link(bpy.data.objects.new(name, cu))
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    bpy.data.objects.remove(o)
    return link(bpy.data.objects.new(name, me))

def catmull(pts, step=0.8, closed=False):
    pts = [Vector(p) for p in pts]; n = len(pts); out = []
    segs = n if closed else n - 1
    for i in range(segs):
        p0 = pts[(i - 1) % n] if (closed or i > 0) else pts[0]
        p1 = pts[i]; p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if (closed or i + 2 < n) else pts[-1]
        m = max(2, int((p2 - p1).length / step))
        for k in range(m):
            t = k / m; t2 = t * t; t3 = t2 * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    if not closed:
        out.append(pts[-1])
    return out

def taper(pts, radii, step=0.7, name="mecha"):
    """Tubo suave (Catmull-Rom) com raio interpolado ao longo do comprimento."""
    sm = catmull(pts, step=step)
    # parâmetro por comprimento acumulado dos pontos de controle e das amostras
    def cum(ps):
        L = [0.0]
        for a, b in zip(ps[:-1], ps[1:]):
            L.append(L[-1] + (Vector(b) - Vector(a)).length)
        return [l / L[-1] for l in L]
    uc, us = cum(pts), cum(sm)
    def rad(u):
        for i in range(len(uc) - 1):
            if u <= uc[i + 1] + 1e-9:
                t = (u - uc[i]) / max(uc[i + 1] - uc[i], 1e-9)
                return radii[i] + (radii[i + 1] - radii[i]) * (t * t * (3 - 2 * t))
        return radii[-1]
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = 1.0; cu.bevel_resolution = 4; cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); sp.points.add(len(sm) - 1)
    for p, q, u in zip(sp.points, sm, us):
        p.co = (*q, 1); p.radius = rad(u)
    o = link(bpy.data.objects.new(name, cu))
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    bpy.data.objects.remove(o)
    obj = link(bpy.data.objects.new(name, me))
    # pontas arredondadas
    for q, r in ((sm[0], radii[0]), (sm[-1], radii[-1])):
        if r > 0.5:
            obj = join([obj, sphere("ponta", q, r * 0.98, 24)], name)
    return obj

def mesh_stats(obj):
    bm = bmesh.new(); bm.from_mesh(obj.data)
    nm_e = sum(1 for e in bm.edges if not e.is_manifold)
    nm_v = sum(1 for v in bm.verts if not v.is_manifold)
    vol = bm.calc_volume(signed=True)
    # centróide volumétrico (tetraedros a partir da origem)
    bm_t = bm.copy(); bmesh.ops.triangulate(bm_t, faces=bm_t.faces)
    cx = Vector(); vt = 0.0
    for f in bm_t.faces:
        a, b, c = (v.co for v in f.verts)
        v6 = a.dot(b.cross(c)); vt += v6; cx += v6 * (a + b + c) / 4
    cen = cx / vt if abs(vt) > 1e-9 else Vector()
    shells = len(bmesh.ops.find_adjacent_mesh_islands(bm, faces=bm.faces)["island_faces"]) if hasattr(bmesh.ops, "find_adjacent_mesh_islands") else None
    bm_t.free()
    mn = Vector([min(v.co[i] for v in bm.verts) for i in range(3)])
    mx = Vector([max(v.co[i] for v in bm.verts) for i in range(3)])
    r = dict(triangles=sum(len(f.verts) - 2 for f in bm.faces), non_manifold_edges=nm_e,
             non_manifold_verts=nm_v, watertight=(nm_e == 0), volume_mm3=round(vol, 1),
             centroid_mm=[round(c, 2) for c in cen],
             bounds_mm=[[round(c, 2) for c in mn], [round(c, 2) for c in mx]])
    bm.free(); return r

def dup(obj, name):
    o = link(bpy.data.objects.new(name, obj.data.copy())); o.matrix_world = obj.matrix_world.copy(); return o

T0 = time.time()
def log(*a):
    print(f"[{time.time() - T0:7.1f}s]", *a, flush=True)

# =================================================================== CORPO
TATTERS = []
def build_body():
    m = MB("Body")
    for sx in (-1, 1):
        # calça larga (coxa até abaixo do joelho)
        m.cap((sx * 8.5, 0.5, 45), (sx * 9.6, 0.0, 29), 9.0, s=3)
        m.ell((sx * 9.8, -0.4, 27.0), (10.0, 9.6, 3.2), s=4)                 # barra
        for a in (20, 75, 130, 200, 255, 320):                              # farrapos da barra
            ar = math.radians(a + (0 if sx > 0 else 25)); cx_, cy_ = math.cos(ar), math.sin(ar)
            L = random.uniform(4.0, 6.5)
            TATTERS.append(taper([(sx * 9.8 + cx_ * 8.4, -0.4 + cy_ * 8.0, 26.5), (sx * 9.8 + cx_ * 8.9, -0.4 + cy_ * 8.5, 24.0),
                                  (sx * 9.8 + cx_ * 8.7, -0.4 + cy_ * 8.3, 26.0 - L)], [2.6, 1.9, 0.6]))
        m.cap((sx * 9.8, -0.6, 26), (sx * 10.0, -1.4, 17.5), 5.6, s=3)      # canela
        m.ell((sx * 10.2, -5.0, 15.0), (7.0, 11.2, 4.4), s=3)               # pé
        m.ball((sx * 10.0, 3.0, 15.2), 4.6, s=4)                             # calcanhar
        for dx, R in [(-4.4, 2.6), (-1.3, 2.1), (1.3, 1.95), (3.6, 1.8), (5.6, 1.6)]:   # dedos (dedão para dentro)
            m.ball((sx * (10.2 + dx), -15.0 + abs(dx) * 0.35, 13.6), R, s=4)
        m.ball((sx * 10.0, -0.5, 18.0), 4.6, s=4)                            # tornozelo
        # braços
        m.ball((sx * 19.5, 0.5, 74.0), 7.6, s=3)                            # ombro
        m.cap((sx * 21.5, 0.5, 72.5), (sx * 25.5, -0.5, 59.0), 5.7, s=4)    # braço
        m.cap((sx * 25.5, -0.5, 59.0), (sx * 25.0, -2.5, 47.5), 5.0, s=4)   # antebraço
        m.ball((sx * 25.0, -3.0, 43.5), 5.9, s=4)                            # punho fechado
        m.ball((sx * 22.6, -7.0, 45.5), 2.3, s=4)                            # polegar
        for k in range(4):                                                   # nós dos dedos
            m.ball((sx * (25.0 - 1.2), -6.6 - 0.2 * k, 46.2 - 2.0 * k), 1.6, s=4)
        # peitoral e bíceps
        m.ell((sx * 7.8, -9.6, 68.0), (7.6, 3.8, 5.4), s=3)
        m.ell((sx * 24.0, -2.5, 65.5), (4.0, 4.0, 5.5), s=4)
    # tronco
    m.ell((0, 0.5, 46.0), (18.0, 11.0, 8.5), s=3)       # quadril
    m.ell((0, -1.5, 55.0), (16.0, 11.5, 10.0), s=3)     # barriga
    m.ell((0, -0.5, 66.0), (19.0, 11.5, 13.0), s=3)     # peito
    m.ell((0, 1.0, 76.0), (15.5, 8.5, 5.5), s=3)        # trapézio
    m.cap((0, 0.5, 76.0), (0, 0.5, 83.0), 7.2, s=3)     # pescoço
    for z in (57.5, 52.5):                               # abdômen discreto
        for sx in (-1, 1):
            m.ell((sx * 4.2, -11.2, z), (3.6, 2.0, 2.2), s=4)
    m.ball((0, -12.6, 50.0), 1.1, s=4, neg=True)        # umbigo
    m.cap((0, -12.3, 61.0), (0, -12.0, 49.5), 0.9, s=4, neg=True)   # linha alba
    # corda-cinto
    for i in range(80):
        a = 2 * math.pi * i / 80
        m.ball((math.cos(a) * 18.6, 0.5 + math.sin(a) * 12.0, 48.8 + 0.35 * math.sin(3 * a)), 1.9, s=4)
    m.ball((-8.0, -12.3, 48.4), 2.8, s=4)               # nó do cinto
    m.chain([(-8.0, -12.6, 47.5), (-8.8, -13.0, 43.5), (-9.4, -12.8, 40.0)], [1.6, 1.5, 1.4])
    m.chain([(-7.4, -12.6, 47.5), (-6.4, -13.0, 43.8), (-6.0, -12.6, 41.2)], [1.6, 1.5, 1.4])
    # rasgos na calça
    m.ell((-9.5, -9.4, 35.5), (3.4, 2.0, 3.8), s=4, neg=True)
    m.ell((10.5, -8.8, 30.5), (2.4, 1.6, 2.2), s=4, neg=True)
    body = join([m.mesh("corpo_mb")] + TATTERS, "02_corpo_pes")
    return body

# =================================================================== CABEÇA
def hair_lock(phi_deg, z_start, z_end, out0, out1, R0, R1, wave=2.0, n=7, ex=34.0, ey=28.5, cy=-1.0, flick=0.0):
    """Mecha que nasce no alto da cabeça e desce pela lateral, ondulando; ponta pode virar para fora."""
    phi = math.radians(phi_deg)
    t_dir = Vector((math.cos(phi), -math.sin(phi), 0))   # tangente horizontal
    n_dir = Vector((math.sin(phi), math.cos(phi), 0))     # normal horizontal (para fora)
    pts, rr = [], []
    z0, a_top, ua = 129.0, z_start - 129.0, 0.38   # arco sobre o topo até ua, depois desce reto
    for i in range(n):
        u = i / (n - 1)
        if u <= ua:
            th = (0.12 + 0.88 * u / ua) * math.pi / 2
            rad = math.sin(th) ** 0.6
            z = z0 + a_top * math.cos(th) ** 0.6
        else:
            rad = 1.0
            z = z0 + (z_end - z0) * (u - ua) / (1 - ua)
        off = out0 + (out1 - out0) * u + flick * max(0.0, u - 0.75) * 4
        p = Vector((math.sin(phi) * (ex * rad + off), cy + math.cos(phi) * (ey * rad + off), z))
        p += t_dir * wave * math.sin(u * math.pi * 1.7 + phi * 1.3) * min(1.0, u * 3)
        pts.append(p); rr.append(R0 + (R1 - R0) * u ** 2.2)
    return taper(pts, rr)

def build_head():
    m = MB("Head")
    m.cube((0, -1.0, 118.0), (33.5, 27.5, 27.0), 11.0, s=3)        # crânio/face
    m.ell((0, -6.0, 95.0), (22.0, 19.0, 8.0), s=3)                 # mandíbula / assento
    m.ell((0, -29.5, 107.5), (3.6, 3.3, 4.6), s=4)                 # nariz
    m.ell((0, -29.0, 105.0), (5.0, 2.6, 2.4), s=4)                 # aletas do nariz
    for sx in (-1, 1):
        # sobrancelhas tristes (ponta interna mais alta)
        m.chain([(sx * 6.8, -29.4, 131.2), (sx * 13.0, -29.6, 130.0), (sx * 19.0, -29.4, 128.0), (sx * 24.5, -28.6, 125.4)],
                [3.0, 2.8, 2.5, 1.9], s=4)
        m.cap((sx * 3.4, -28.9, 134.0), (sx * 5.5, -28.9, 131.5), 0.9, s=4)   # vincos de preocupação
        m.cap((sx * 30.0, -15.0, 116.0), (sx * 27.5, -21.0, 99.0), 6.0, s=3)  # costeletas
        m.ell((sx * 18.0, -24.0, 99.0), (9.0, 6.0, 7.0), s=3)                 # bochechas da barba
        m.ell((sx * 13.0, -29.0, 94.0), (5.0, 3.6, 5.0), s=3)                 # preenche sob a ponta do bigode
        m.chain([(sx * 0.5, -31.2, 103.0), (sx * 6.0, -33.0, 101.6), (sx * 11.0, -32.8, 98.6), (sx * 14.4, -31.2, 94.0),
                 (sx * 15.4, -30.0, 90.0)], [2.9, 3.5, 3.1, 2.1, 1.2], s=4)          # bigode caído
    # barba: massa base
    m.ell((0, -25.0, 94.5), (25.5, 9.5, 13.0), s=3)
    m.ell((0, -26.0, 87.5), (16.0, 7.0, 6.5), s=3)
    # cabelo: casco (topo + nuca)
    m.ell((0, 1.5, 138.0), (31.0, 26.5, 10.5), s=3)
    m.ell((0, 13.0, 119.0), (35.0, 16.5, 25.0), s=3)
    head = m.mesh("cabeca_base")
    locks = []
    random.seed(21)
    # barba: mechas afuniladas em duas camadas, pontas curvadas para os lados
    for row, (yy, zt, R0) in enumerate([(-31.0, 78.5, 4.3), (-27.0, 81.0, 4.0)]):
        xs = [-19.5, -13.0, -6.5, 0, 6.5, 13.0, 19.5] if row == 0 else [-23.0, -16.3, -9.8, -3.3, 3.3, 9.8, 16.3, 23.0]
        for x in xs:
            sgn = 1 if x > 0 else (-1 if x < 0 else random.choice((-1, 1)))
            tip_z = zt + (abs(x) * 0.45) ** 1.15 + random.uniform(-1.0, 1.0)
            curl = sgn * random.uniform(1.0, 2.6)
            H = 97.5 - tip_z                      # caminho sempre descendente (evita autointerseção do tubo)
            locks.append(taper([(x * 0.95, yy + 2.5, 97.5), (x * 1.0, yy - 0.4, tip_z + H * 0.62),
                                (x * 0.95 + curl * 0.6, yy - 0.6, tip_z + H * 0.32), (x * 0.9 + curl * 1.6, yy + 0.6, tip_z + H * 0.1),
                                (x * 0.9 + curl * 2.4, yy + 1.8, tip_z)],
                               [R0, R0 * 0.95, R0 * 0.7, R0 * 0.38, 0.7]))
    # mechas onduladas do cabelo (duas camadas)
    for layer, (dphi, dz, out, R) in enumerate([(0, 0, 2.5, 6.4), (6, 4, 0.0, 5.8)]):
        for phi in range(-124 + dphi, 125, 12):
            back = math.cos(math.radians(phi))
            z_end = 93.0 + (1 - back) * 5.0 + random.uniform(-2, 2) + dz
            if abs(phi) > 104:
                z_end = 103.0 + random.uniform(-2, 2)
            locks.append(hair_lock(phi, 148.5 + random.uniform(-1.0, 1.0) - layer * 1.5, z_end, out + 1.0, out + 4.0 + layer,
                                   R, 3.4, wave=2.4 + random.uniform(-0.6, 0.6), n=12, flick=random.uniform(0.0, 0.8)))
    # franja: risca ao meio, mechas varridas para as têmporas em S
    for sx in (-1, 1):
        for k, (z0, y0, R0) in enumerate([(150.5, -12.0, 5.2), (151.5, -5.0, 5.0), (151.0, 3.0, 4.8)]):
            dx = 4.0 * k
            locks.append(taper([(sx * (1.5 + dx * 0.5), y0, z0), (sx * (9.0 + dx), -26.0 + k * 5.0, 145.5 - k),
                                (sx * (19.0 + dx * 0.8), -29.5 + k * 4.0, 140.0 - k * 1.5),
                                (sx * (28.0 + dx * 0.5), -28.0 + k * 4.0, 133.5 - k * 2), (sx * (33.5 + dx * 0.3), -23.0 + k * 3.5, 127.0 - k * 3)],
                               [R0, R0 * 0.95, R0 * 0.8, R0 * 0.55, 1.6]))
    head = join([head] + locks, "03_cabeca")
    return head

# =================================================================== ALBATROZ + CORDA
BIRD_C = Vector((6.5, -21.2, 52.5))
KNOT = Vector((4.0, -16.4, 65.0))

def build_bird(m):
    """Albatroz morto pendurado pelas patas: cauda em cima, cabeça e bico para baixo. Devolve tubos extras."""
    bx, by, bz = BIRD_C
    tubes = []
    m.ell((bx, by, bz + 1.0), (7.0, 6.4, 12.5), s=3)               # corpo
    m.ell((bx, by - 1.4, bz - 7.0), (6.2, 5.6, 6.2), s=3)          # peito (embaixo)
    m.ell((bx, by + 2.0, bz + 15.5), (4.2, 2.2, 4.0), s=4)          # cauda
    for sx in (-1, 1):
        # asas dobradas, levemente abertas na parte de baixo (ave sem vida)
        m.ell((bx + sx * 6.0, by + 1.2, bz + 2.0), (2.2, 6.2, 14.0), s=4, rot=(0, sx * 10, 0))
        # rémiges primárias passando da cauda (pontas para cima)
        for j in range(3):
            tubes.append(taper([(bx + sx * (6.2 - j * 0.9), by + 2.4 + j * 0.9, bz + 6.0 + j),
                                (bx + sx * (5.4 - j * 1.0), by + 3.0 + j * 0.8, bz + 15.0 + j * 0.6),
                                (bx + sx * (3.8 - j * 1.0), by + 3.2 + j * 0.6, bz + 21.0 - j * 1.4)],
                               [1.9, 1.5, 0.6]))
        # coberteiras: degraus suaves sobre a asa
        for j, dz in enumerate((-6.0, -0.5, 5.0)):
            m.ell((bx + sx * (7.9 + j * 0.1), by + 0.4 - j * 0.6, bz + dz), (0.9, 4.8 - j * 0.6, 3.6), s=4, rot=(0, sx * 10, 0))
        # patas subindo até o nó, com membranas
        tubes.append(taper([(bx + sx * 2.0, by + 0.6, bz + 12.0), (bx + sx * 1.6, by - 0.6, bz + 14.5),
                            (KNOT.x + sx * 0.9, KNOT.y - 1.8, KNOT.z - 1.0)], [1.5, 1.2, 1.1]))
        m.ell((KNOT.x + sx * 1.9, KNOT.y - 2.4, KNOT.z + 0.4), (2.0, 0.9, 1.1), s=4)
    # pescoço longo pendendo, cabeça, bico em gancho
    hc = Vector((bx - 1.8, by - 3.8, bz - 23.0))
    tubes.append(taper([(bx, by - 1.2, bz - 9.0), (bx - 0.4, by - 2.6, bz - 14.0), (bx - 1.2, by - 3.4, bz - 18.5), hc],
                       [3.8, 3.0, 2.7, 2.8]))
    m.ell(hc, (3.8, 4.4, 4.0), s=3)
    m.ell(hc + Vector((0, -1.6, -1.2)), (2.6, 3.0, 2.6), s=4)
    tubes.append(taper([hc + Vector((0.0, -3.2, -1.2)), hc + Vector((0.2, -5.0, -5.5)), hc + Vector((0.4, -5.9, -10.0)),
                        hc + Vector((0.5, -5.4, -11.6)), hc + Vector((0.5, -4.6, -11.9))], [1.9, 1.5, 1.0, 0.8, 0.55]))
    for sx in (-1, 1):
        m.ball(hc + Vector((sx * 3.5, -1.4, 0.6)), 0.85, s=4, neg=True)   # olhos fechados (covinhas)
    # nó da corda e laço nas patas
    m.ball(KNOT, 2.9, s=4)
    m.ball(KNOT + Vector((1.6, -0.8, -1.6)), 2.3, s=4)
    m.ball(KNOT + Vector((-1.4, -0.6, 1.2)), 2.1, s=4)
    for i in range(18):
        a = 2 * math.pi * i / 18
        m.ball((bx + math.cos(a) * 3.4, by + 0.9 + math.sin(a) * 2.2, bz + 13.4), 1.2, s=4)
    return tubes

def rope_path(body):
    bvh = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
    ctrl = [(0, 9.5, 81.5), (8.5, 6.5, 81.0), (12.5, 0.0, 80.0), (11.0, -7.0, 77.0), (8.0, -11.5, 71.5), tuple(KNOT),
            (-1.0, -14.0, 69.5), (-6.5, -12.5, 74.5), (-11.5, -7.0, 79.0), (-13.0, 0.0, 80.5), (-8.5, 6.5, 81.3)]
    pts = catmull(ctrl, step=0.6, closed=True)
    off = P["rope_r"] + P["rope_gap"]
    for it in range(6):
        new = []
        for p in pts:
            loc, nrm, _, d = bvh.find_nearest(p)
            q = loc + nrm.normalized() * off
            if (p - KNOT).length < 4.0:
                q = p.lerp(q, (p - KNOT).length / 4.0)
            new.append(q)
        n = len(new)
        pts = [(new[(i - 1) % n] + new[i] * 2 + new[(i + 1) % n]) / 4 for i in range(n)]
    return pts

def rope_strands(path, closed=True):
    """3 pernas helicoidais em torno do caminho, mais alma central."""
    n = len(path); objs = []
    # comprimento acumulado
    L = [0.0]
    for i in range(1, n + (1 if closed else 0)):
        L.append(L[-1] + (path[i % n] - path[i - 1]).length)
    total = L[-1]
    period = 6.5
    turns = max(1, round(total / period))
    # referencial por transporte paralelo
    tang = [(path[(i + 1) % n] - path[i - 1]).normalized() for i in range(n)]
    ref = tang[0].orthogonal().normalized(); frames = []
    for t in tang:
        ref = (ref - t * ref.dot(t)).normalized(); frames.append((ref.copy(), t.cross(ref)))
    # corrige o giro de fechamento
    a0, b0 = frames[0]; an, bn = frames[-1]
    twist = math.atan2(an.dot(b0), an.dot(a0))
    rr = P["rope_r"]
    for k in range(3):
        pts = []
        for i, p in enumerate(path):
            u, v = frames[i]
            ang = 2 * math.pi * (turns * L[i] / total + k / 3) - twist * L[i] / total
            pts.append(p + (u * math.cos(ang) + v * math.sin(ang)) * rr * 0.48)
        objs.append(tube(f"perna{k}", pts, rr * 0.55, cyclic=closed))
    objs.append(tube("alma", path, rr * 0.7, cyclic=closed))
    return objs

# =================================================================== BASE
def build_base():
    top = P["base_top"]
    m = MB("Rock", 0.5 if not QUICK else 0.8)
    m.ell((0, 0, 3.0), (43.5, 34.5, 11.0), s=3)
    slab = remesh(m.mesh("slab"), 0.4 if not QUICK else 0.8)
    boolean(slab, box("c1", (-60, -60, -20), (60, 60, 0)), 'DIFFERENCE')
    boolean(slab, box("c2", (-60, -60, top), (60, 60, 40)), 'DIFFERENCE')
    # pedras facetadas na borda (cubos arredondados girados ao acaso)
    m2 = MB("Lumps", 0.4 if not QUICK else 0.8)
    random.seed(11)
    for i in range(22):
        a = 2 * math.pi * i / 22 + random.uniform(-0.1, 0.1)
        f = random.uniform(0.84, 0.97)
        x, y = math.cos(a) * 41.0 * f, math.sin(a) * 32.5 * f
        if abs(x) < 22 and -20 < y < 11:
            continue
        sz = random.uniform(3.2, 5.8)
        front = (y < -22 and abs(x) < 24)
        zc = random.uniform(8.0, 11.5) if not front else random.uniform(5.0, 8.0)
        e = m2.cube((x, y, zc), (sz * random.uniform(1.0, 1.5), sz * random.uniform(0.8, 1.2), sz * random.uniform(0.6, 0.9)),
                    min(1.6, sz * 0.4), s=4)
        e.rotation = Euler((random.uniform(-0.35, 0.35), random.uniform(-0.35, 0.35), a + random.uniform(-0.6, 0.6))).to_quaternion()
    lumps = remesh(m2.mesh("lumps"), 0.4 if not QUICK else 0.8)
    tex = bpy.data.textures.new("rock", 'VORONOI'); tex.noise_scale = 3.0; tex.distance_metric = 'DISTANCE'
    d = lumps.modifiers.new("d", 'DISPLACE'); d.texture = tex; d.strength = 1.6; d.mid_level = 0.5
    apply_mods(lumps)
    remesh(lumps, 0.4 if not QUICK else 0.8)
    boolean(lumps, box("c3", (-60, -60, -20), (60, 60, 0.6)), 'DIFFERENCE')
    base = join([slab, lumps], "01_base_rochosa")
    remesh(base, 0.3 if not QUICK else 0.6)
    boolean(base, box("c4", (-60, -60, -20), (60, 60, 0)), 'DIFFERENCE')
    # garante platô plano para os pés
    boolean(base, box("c5", (-21, -19, top), (21, 10, 40)), 'DIFFERENCE')
    # fissuras decorativas no platô (fora da área dos pés)
    for (p0, p1) in [((-34, -2), (-23, 3)), ((22, -13), (33, -18)), ((-5, 16), (6, 22))]:
        a, b = Vector((*p0, top)), Vector((*p1, top))
        d = b - a; c = (a + b) / 2
        bx_ = box("crk", (-d.length / 2, -0.45, -0.8), (d.length / 2, 0.45, 0.8))
        bx_.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(math.atan2(d.y, d.x), 4, 'Z') @ Matrix.Rotation(math.radians(45), 4, 'X')
        apply_transform(bx_)
        boolean(base, bx_, 'DIFFERENCE')
    # bolsão de contrapeso por baixo
    pocket = lathe("pocket", [(0, -1), (P["pocket_r"], -1), (P["pocket_r"], P["pocket_h"] - 1.0),
                               (P["pocket_r"] - 1.0, P["pocket_h"]), (0, P["pocket_h"])])
    boolean(base, pocket, 'DIFFERENCE')
    # pinos dos pés (na base)
    r, h = P["foot_pin_r"], P["foot_pin_h"]
    for (x, y) in P["foot_xy"]:
        pin = lathe("pin", [(0, top - 1.0), (r, top - 1.0), (r, top + h - 0.6), (r - 0.6, top + h), (0, top + h)],
                    mat=Matrix.Translation((x, y, 0)))
        boolean(base, pin, 'UNION')
    return base

def apply_transform(o):
    o.data.transform(o.matrix_world); o.matrix_world = Matrix(); return o

# =================================================================== OLHOS
def eye_profile(r, hc, hd, z0=0.0):
    Rs = (r * r + hd * hd) / (2 * hd); zc = hc + hd - Rs
    prof = [(0, z0), (r - 0.4, z0), (r, z0 + 0.4), (r, hc)]
    a_end = math.asin(r / Rs)
    for i in range(1, 25):
        a = a_end * (1 - i / 24)
        prof.append((Rs * math.sin(a), zc + Rs * math.cos(a)))
    return prof

def build_eye(name, sx):
    r, hc, hd = P["eye_r"], P["eye_cyl"], P["eye_dome"]
    eye = lathe(name, eye_profile(r, hc, hd), segs=128)
    # covinha-guia do brilho ("glittering eye") no quadrante superior externo
    Rs = (r * r + hd * hd) / (2 * hd); zc = hc + hd - Rs
    lx, ly = sx * 0.40 * r, 0.42 * r
    lz = zc + math.sqrt(Rs * Rs - lx * lx - ly * ly)
    boolean(eye, sphere("dim", (lx, ly, lz + 0.9), 1.6, 32), 'DIFFERENCE')
    return eye

def eye_world_matrix(x, z, y_base):
    # local +Z (frente do olho) -> mundo -Y ; local +Y -> mundo +Z
    return Matrix.Translation((x, y_base, z)) @ Matrix.Rotation(math.radians(90), 4, 'X')

# =================================================================== MAIN
report = {"parametros": P, "pecas": {}}

log("corpo...")
body = build_body()
remesh(body, VOX)
decimate(body, 380000)
nt = P["neck_top"]
boolean(body, box("cutlow", (-60, -60, -20), (60, 60, P["base_top"])), 'DIFFERENCE')
boolean(body, box("cuthigh", (-15, -15, nt), (15, 15, 120)), 'DIFFERENCE')
# pino do pescoço em "D" (face plana para a frente = orientação única)
r, h, fl = P["neck_pin_r"], P["neck_pin_h"], P["neck_pin_flat"]
pin = lathe("neckpin", [(0, nt - 1.0), (r, nt - 1.0), (r, nt + h - 0.7), (r - 0.7, nt + h), (0, nt + h)])
boolean(pin, box("dflat", (-10, -10, nt - 5), (10, -fl, nt + h + 5)), 'DIFFERENCE')
boolean(body, pin, 'UNION')
# alojamentos dos pinos dos pés
c = P["clear_pin"]
for (x, y) in P["foot_xy"]:
    hole = lathe("fh", [(0, P["base_top"] - 2), (P["foot_pin_r"] + c, P["base_top"] - 2),
                        (P["foot_pin_r"] + c, P["base_top"] + P["foot_pin_h"] + 0.6), (0, P["base_top"] + P["foot_pin_h"] + 1.6)],
                 mat=Matrix.Translation((x, y, 0)))
    boolean(body, hole, 'DIFFERENCE')

log("cabeça...")
head = build_head()
remesh(head, VOX, smooth_iters=3)
decimate(head, 520000)
# assento plano sobre o pescoço + alojamento em D
seat = lathe("seat", [(0, 60), (10.5, 60), (10.5, nt), (0, nt)])
boolean(head, seat, 'DIFFERENCE')
sock = lathe("sock", [(0, nt - 1), (r + c, nt - 1), (r + c, nt + h + 0.5), (r + c - 1.0, nt + h + 1.5), (0, nt + h + 1.5)])
boolean(sock, box("dflat2", (-10, -10, nt - 5), (10, -fl - c, nt + h + 5)), 'DIFFERENCE')
boolean(head, sock, 'DIFFERENCE')
# alvéolos dos olhos: mede a superfície do rosto e aprofunda eye_cyl
bvh = BVHTree.FromObject(head, bpy.context.evaluated_depsgraph_get())
eye_mats = []
for (x, z) in P["eye_c"]:
    hit = bvh.ray_cast(Vector((x, -80, z)), Vector((0, 1, 0)))
    yface = hit[0].y
    y_base = yface + P["eye_cyl"] + 0.1            # olho fica 0,1 mm abaixo da borda; só a cúpula aparece
    M = eye_world_matrix(x, z, y_base)
    eye_mats.append(M)
    rr_ = P["eye_r"] + P["eye_clear"]
    sk = lathe("eyesock", [(0, -0.01), (rr_, -0.01), (rr_, 12.0), (0, 12.0)], mat=M)
    boolean(head, sk, 'DIFFERENCE')
    report.setdefault("olhos_y_face", []).append(round(yface, 2))

log("albatroz + corda...")
rp = rope_path(body)
mb = MB("Bird", RES * 0.8)
bird_tubes = build_bird(mb)
bird = mb.mesh("bird")
strands = rope_strands(rp, closed=True)
bird = join([bird] + bird_tubes + strands, "05_albatroz_corda")
remesh(bird, VOX * 0.8)
decimate(bird, 200000)
# afasta a corda/ave do corpo (folga mínima garantida)
body_off = dup(body, "body_off")
s = body_off.modifiers.new("sol", 'DISPLACE'); s.strength = 0.25; s.mid_level = 0.0
apply_mods(body_off)
boolean(bird, body_off, 'DIFFERENCE')

log("base...")
base = build_base()
decimate(base, 240000)

log("olhos...")
eyes = [build_eye("04_olho_1", -1), build_eye("04_olho_2", +1)]

# =================================================================== VERIFICAÇÕES
parts = {"01_base_rochosa": base, "02_corpo_pes": body, "03_cabeca": head,
         "04_olho_1": eyes[0], "04_olho_2": eyes[1], "05_albatroz_corda": bird}
placed = {}
for k, o in parts.items():
    placed[k] = o
eye_assembled = []
for e, M in zip(eyes, eye_mats):
    d = dup(e, e.name + "_mont"); d.data.transform(M); eye_assembled.append(d)

def inter_vol(a, b):
    x = dup(a, "ia"); y = dup(b, "ib")
    boolean(x, y, 'INTERSECT')
    v = abs(mesh_stats(x)["volume_mm3"]) if len(x.data.polygons) else 0.0
    bpy.data.objects.remove(x); return round(v, 2)

log("interferências...")
report["interferencias_mm3"] = {
    "cabeca x corpo": inter_vol(head, body),
    "albatroz_corda x corpo": inter_vol(bird, body),
    "albatroz_corda x cabeca": inter_vol(bird, head),
    "olho1 x cabeca": inter_vol(eye_assembled[0], head),
    "olho2 x cabeca": inter_vol(eye_assembled[1], head),
    "corpo x base": inter_vol(body, base),
}

tot_v = 0.0; tot_m = Vector()
for k, o in list(parts.items()) + [("olho1_mont", eye_assembled[0]), ("olho2_mont", eye_assembled[1])]:
    st = mesh_stats(o)
    if not k.endswith("_mont"):
        report["pecas"][k] = st
    if k.startswith("04_"):
        continue
    v = st["volume_mm3"]; tot_v += v; tot_m += Vector(st["centroid_mm"]) * v
com = tot_m / tot_v
report["montagem"] = {"volume_total_mm3": round(tot_v, 1), "centro_de_massa_mm": [round(c, 2) for c in com],
                      "altura_total_mm": round(max(mesh_stats(head)["bounds_mm"][1][2], 0), 1)}

# =================================================================== EXPORTAÇÃO
def export(objs, path):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.wm.stl_export(filepath=path, export_selected_objects=True, ascii_format=False, apply_modifiers=True)

log("exportando montagem...")
export([base, body, head, bird] + eye_assembled, os.path.join(OUT, "00_visualizacao_montada.stl"))
for d in eye_assembled:
    bpy.data.objects.remove(d)

# peças individuais: centralizadas em XY e apoiadas em Z=0
for k, o in parts.items():
    st = mesh_stats(o)
    (mn, mx) = st["bounds_mm"]
    t = Matrix.Translation((-(mn[0] + mx[0]) / 2, -(mn[1] + mx[1]) / 2, -mn[2]))
    o.data.transform(t)
    export([o], os.path.join(OUT, k + ".stl"))
    o.data.transform(t.inverted())

with open(os.path.join(OUT, "relatorio_malhas_v2.json"), "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2, ensure_ascii=False)
log("OK", json.dumps(report["interferencias_mm3"]), json.dumps(report["montagem"]))
