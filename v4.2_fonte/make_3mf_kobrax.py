"""
v4.2: projeto para a Anycubic Kobra X (bico 0,4 mm, PLA fosco) no Anycubic Slicer Next.

  blender -b --factory-startup -P make_3mf_kobrax.py -- <pasta_v3.1> <pasta_v4.2>

1. Copia os STL da v3.1 (a geometria nao muda).
2. O proprio Slicer Next monta o projeto pela linha de comando, com os perfis oficiais
   (Kobra X 0.4 + 0.12mm High Quality + Anycubic PLA Matte). Assim o 3MF fica no formato nativo dele.
3. Edita esse 3MF: posicoes das pecas, 2 placas, configuracoes por peca e 3 ajustes globais.
4. Fatia o projeto pela linha de comando: 3MF fatiado + um G-code por placa + relatorio.
"""
import bpy, sys, os, math, zipfile, json, shutil, subprocess, tempfile, re
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, D = os.path.abspath(argv[0]), os.path.abspath(argv[1])
os.makedirs(D, exist_ok=True)

SLICER = r"C:\Program Files\AnycubicSlicerNext\AnycubicSlicerNext.exe"
PROF = r"C:\Program Files\AnycubicSlicerNext\resources\profiles\Anycubic"
MACHINE = PROF + r"\machine\Anycubic Kobra X 0.4 nozzle.json"
PROCESS = PROF + r"\process\0.12mm High Quality @Anycubic Kobra X 0.4 nozzle.json"
FILAMENT = PROF + r"\filament\Anycubic PLA Matte @Anycubic Kobra X 0.4 nozzle.json"
BED = 260.0
STRIDE = BED * 1.2            # distancia entre placas no espaco do projeto (2 placas = 2 colunas)
PROJ = os.path.join(D, "AncientMariner_v4.2_KobraX_projeto.3mf")
SLICED = os.path.join(D, "AncientMariner_v4.2_KobraX_fatiado.3mf")

# mudancas globais sobre o perfil "0.12mm High Quality" (o resto fica como a Anycubic definiu)
GLOBAL = {"wall_loops": "3", "sparse_infill_pattern": "gyroid", "seam_position": "back"}

# configuracoes por peca
SUP = {"enable_support": "1", "support_type": "tree(auto)", "support_on_build_plate_only": "0",
       "support_threshold_angle": "30"}
PLATES = [
    ("Placa 1 - Cabeca", [
        ("03a_cabeca_frente.stl", "03a Cabeca frente (rosto para cima)", (72, 130), {**SUP}),
        ("03b_cabeca_tras.stl", "03b Cabeca tras (nuca para cima)", (188, 130), {**SUP}),
    ]),
    ("Placa 2 - Corpo, base e cavilhas", [
        ("01_base_rochosa.stl", "01 Base rochosa", (52, 130), {"enable_support": "0", "sparse_infill_density": "20%"}),
        ("02_corpo_corda_albatroz.stl", "02 Corpo, corda e albatroz", (132, 130),
         {**SUP, "brim_type": "outer_only", "brim_width": "5"}),
        ("04_cavilhas_cabeca_x4.stl", "04 Cavilhas x4", (215, 130),
         {"enable_support": "0", "sparse_infill_density": "100%", "wall_loops": "4"}),
    ]),
]
STLS = ["00_visualizacao_montada.stl", "01_base_rochosa.stl", "02_corpo_corda_albatroz.stl",
        "03a_cabeca_frente.stl", "03b_cabeca_tras.stl", "04_cavilhas_cabeca_x4.stl"]


def run_slicer(args, cwd):
    r = subprocess.run([SLICER] + args, cwd=cwd, capture_output=True, text=True, timeout=3600)
    log = (r.stdout or "") + (r.stderr or "")
    for ln in log.splitlines():
        if re.search(r"\[(error|warning)\]", ln) and "exclude triangles" not in ln:
            print("    slicer:", ln[-200:], flush=True)
    return r.returncode


def esc(s):
    return s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;").replace(">", "&gt;")


# 1. STLs
for f in STLS:
    dst = os.path.join(D, f)
    if not os.path.exists(dst) or os.path.getsize(dst) != os.path.getsize(os.path.join(SRC, f)):
        shutil.copy2(os.path.join(SRC, f), dst)
print("[v4.2] STLs copiados", flush=True)

# 2. projeto nativo montado pelo Slicer Next
tmp = tempfile.mkdtemp(prefix="kx_")
files = [f for _, parts in PLATES for f, *_ in parts]
code = run_slicer(["--load-settings", MACHINE + ";" + PROCESS, "--load-filaments", FILAMENT, "--arrange", "1",
                   "--outputdir", tmp, "--export-3mf", "base.3mf"] + [os.path.join(D, f) for f in files], tmp)
assert code == 0 and os.path.exists(os.path.join(tmp, "base.3mf")), f"Slicer Next falhou ao montar o projeto ({code})"
zin = zipfile.ZipFile(os.path.join(tmp, "base.3mf"))
data = {n: zin.read(n) for n in zin.namelist()}
zin.close()
model = data["3D/3dmodel.model"].decode("utf-8")
cfg = data["Metadata/model_settings.config"].decode("utf-8")
settings = json.loads(data["Metadata/project_settings.config"])
print("[v4.2] perfil:", settings["printer_settings_id"], "|", settings["print_settings_id"], "|",
      settings["filament_settings_id"], flush=True)

# 3a. ajustes globais
for k, v in GLOBAL.items():
    assert k in settings, k
    settings[k] = v
diff = settings.get("different_settings_to_system", ["", "", ""])
diff[0] = ";".join(sorted(GLOBAL))
settings["different_settings_to_system"] = diff

# 3b. objeto de cada arquivo (pelo nome que o Slicer Next deu)
obj_of = {}
for m in re.finditer(r'<object id="(\d+)">\s*<metadata key="name" value="([^"]+)"/>', cfg):
    obj_of[m.group(2)] = m.group(1)
assert all(f in obj_of for f in files), obj_of

# cabecalho nativo da placa (traz filament_map_mode e filament_maps; sem eles o Slicer Next trava ao fatiar)
plate_head = re.search(r"  <plate>\n(.*?)    <model_instance>", cfg, re.S).group(1)
plate_head = re.sub(r'\s*<metadata key="(plater_id|plater_name|locked|thumbnail_file|gcode_file)" value="[^"]*"/>', "", plate_head)
plate_head = plate_head.strip("\n") + "\n" if plate_head.strip() else ""
plates_xml, ident = [], 200
for pi, (pname, parts) in enumerate(PLATES):
    inst = []
    for fname, name, (cx, cy), pcfg in parts:
        oid = obj_of[fname]
        # posicao: sem rotacao, centro da peca em (cx, cy) da placa pi (o Slicer Next centra a malha na origem do objeto)
        model, n = re.subn(rf'(<item objectid="{oid}"[^>]*transform=")[^"]*(")',
                           rf"\g<1>1 0 0 0 1 0 0 0 1 {pi * STRIDE + cx:.3f} {cy:.3f} 0\g<2>", model)
        assert n == 1, fname
        # nome e configuracoes por peca
        meta = f'    <metadata key="name" value="{esc(name)}"/>\n    <metadata key="extruder" value="1"/>\n'
        meta += "".join(f'    <metadata key="{k}" value="{esc(v)}"/>\n' for k, v in pcfg.items())
        cfg, n = re.subn(rf'(<object id="{oid}">\n)\s*<metadata key="name" value="[^"]*"/>\n\s*<metadata key="extruder" value="1"/>\n',
                         lambda m: m.group(1) + meta, cfg)
        assert n == 1, fname
        ident += 1
        inst.append(f'    <model_instance>\n      <metadata key="object_id" value="{oid}"/>\n'
                    f'      <metadata key="instance_id" value="0"/>\n      <metadata key="identify_id" value="{ident}"/>\n'
                    f'    </model_instance>\n')
    # nome da placa vazio: com nome, a linha de comando do Slicer Next 2.0.0.7 trava ao abrir o projeto
    plates_xml.append(f'  <plate>\n    <metadata key="plater_id" value="{pi + 1}"/>\n'
                      f'    <metadata key="plater_name" value=""/>\n    <metadata key="locked" value="false"/>\n'
                      + plate_head +
                      f'    <metadata key="thumbnail_file" value="Metadata/plate_{pi + 1}.png"/>\n' + "".join(inst) + "  </plate>\n")
cfg = re.sub(r"\s*<plate>.*?</plate>", "", cfg, flags=re.S)
cfg = cfg.replace("  <assemble>", "".join(plates_xml) + "  <assemble>") if "<assemble>" in cfg else cfg.replace("</config>", "".join(plates_xml) + "</config>")


# 3c. miniaturas das placas (Blender)
def thumbnail(parts, path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    mat = bpy.data.materials.new("m"); mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.85, 0.78, 0.68, 1)
    for fname, name, (cx, cy), pcfg in parts:
        bpy.ops.wm.stl_import(filepath=os.path.join(D, fname))
        o = bpy.context.selected_objects[0]
        bb = [Vector(v) for v in o.bound_box]
        o.location = (cx - (min(b.x for b in bb) + max(b.x for b in bb)) / 2,
                      cy - (min(b.y for b in bb) + max(b.y for b in bb)) / 2, -min(b.z for b in bb))
        o.data.materials.append(mat)
        print("[v4.2]   ", name, [round(max(b[i] for b in bb) - min(b[i] for b in bb), 1) for i in range(3)], flush=True)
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
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)


prev = os.path.join(D, "previews"); os.makedirs(prev, exist_ok=True)
thumbs = []
for pi, (pname, parts) in enumerate(PLATES):
    print("[v4.2]", pname, flush=True)
    p = os.path.join(prev, f"placa_{pi + 1}.png"); thumbnail(parts, p); thumbs.append(p)

# 3d. grava o projeto
data["3D/3dmodel.model"] = model.encode("utf-8")
data["Metadata/model_settings.config"] = cfg.encode("utf-8")
data["Metadata/project_settings.config"] = json.dumps(settings, indent=4).encode("utf-8")
with zipfile.ZipFile(PROJ, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for n, b in data.items():
        z.writestr(n, b)
    for i, p in enumerate(thumbs):
        z.write(p, f"Metadata/plate_{i + 1}.png")
print("[v4.2] projeto", os.path.basename(PROJ), round(os.path.getsize(PROJ) / 1e6, 1), "MB", flush=True)

# 4. fatiar
out = tempfile.mkdtemp(prefix="kx_out_")
code = run_slicer(["--slice", "0", "--outputdir", out, "--export-3mf", "fatiado.3mf", PROJ], out)
print("[v4.2] slicer exit", code, sorted(os.listdir(out)), flush=True)
assert code == 0, "falha ao fatiar"
shutil.move(os.path.join(out, "fatiado.3mf"), SLICED)


def gcode_stats(path):
    st = {}
    with open(path, encoding="utf-8", errors="ignore") as f:
        for ln in f:
            m = re.match(r"; (total layer number|max_z_height): ([\d.]+)", ln)
            if m: st[m.group(1)] = float(m.group(2))
            m = re.match(r"; estimated printing time \(normal mode\) = (.*)", ln)
            if m: st["tempo"] = m.group(1).strip()
            m = re.match(r"; total filament used \[g\] = ([\d.]+)", ln)
            if m: st["filamento_g"] = float(m.group(1))
            m = re.match(r"; filament used \[m\] = ([\d.]+)", ln)
            if m: st["filamento_m"] = float(m.group(1))
    return st


report = {"placas": []}
for pi, (pname, parts) in enumerate(PLATES):
    nome = os.path.join(D, f"AncientMariner_v4.2_KobraX_placa{pi + 1}.gcode")
    shutil.move(os.path.join(out, f"plate_{pi + 1}.gcode"), nome)
    st = gcode_stats(nome)
    report["placas"].append({"placa": pi + 1, "nome": pname, "pecas": [p[1] for p in parts], "gcode": os.path.basename(nome), **st})
    print("[v4.2]", pname, st, flush=True)
report["perfil"] = {"impressora": settings["printer_settings_id"], "processo": settings["print_settings_id"],
                    "filamento": settings["filament_settings_id"], "mudancas_globais": GLOBAL}
report["por_peca"] = {name: c for _, parts in PLATES for _, name, _, c in parts}
report["slicer"] = "AnycubicSlicerNext " + settings.get("version", "")
json.dump(report, open(os.path.join(D, "relatorio_fatiamento_v42.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)
shutil.rmtree(tmp, ignore_errors=True); shutil.rmtree(out, ignore_errors=True)
print("[v4.2] OK", flush=True)
