"""Recorta vistas de referência do Projeto.png e remove o fundo (Blender + numpy).
Uso: blender -b --factory-startup -P recortar_referencias.py -- <Projeto.png> <pasta_saida>
Coordenadas em pixels do Projeto.png (1536 x 1024), origem no canto superior esquerdo.
Saída: PNG quadrado com fundo transparente, boneco centralizado e ampliado.
"""
import bpy, sys, os, numpy as np

a = sys.argv[sys.argv.index("--") + 1:]
src, out = a[0], a[1]
os.makedirs(out, exist_ok=True)
im = bpy.data.images.load(src)
W, H = im.size
assert (W, H) == (1536, 1024), (W, H)
PX = np.array(im.pixels[:], dtype=np.float32).reshape(H, W, 4)[::-1].copy()   # linha 0 = topo

def grow(seed, allowed):
    """Preenchimento por inundação (vizinhança 4) restrito a 'allowed'."""
    cur = seed & allowed
    while True:
        nb = cur.copy()
        nb[1:] |= cur[:-1]; nb[:-1] |= cur[1:]; nb[:, 1:] |= cur[:, :-1]; nb[:, :-1] |= cur[:, 1:]
        nb &= allowed
        if (nb == cur).all():
            return cur
        cur = nb

def components(mask):
    """Lista de componentes conectados (máscaras) de 'mask'."""
    out, rem = [], mask.copy()
    while rem.any():
        ys, xs = np.nonzero(rem)
        seed = np.zeros_like(rem); seed[ys[0], xs[0]] = True
        c = grow(seed, rem); rem &= ~c; out.append(c)
    return out

def mask_figure(crop, bg_rule, force_bg=None):
    r, g, b = crop[..., 0], crop[..., 1], crop[..., 2]
    bgish = bg_rule(r, g, b)
    border = np.zeros_like(bgish); border[0] = border[-1] = True; border[:, 0] = border[:, -1] = True
    fg = ~grow(border, bgish)
    # mantém as peças grandes (boneco; na vista explodida, cabeça e corpo) e descarta textos/molduras
    comps = components(fg)
    big = max(c.sum() for c in comps)
    fg = np.zeros_like(fg)
    for c in comps:
        if c.sum() >= 0.05 * big:
            fg |= c
    # fecha só buracos pequenos (olhos escuros, sombras); vãos entre braços e pernas ficam abertos
    for hole in components(~fg & ~grow(border, ~fg)):
        if hole.sum() < 0.004 * fg.size:
            fg |= hole
    if force_bg is not None:
        fg &= ~force_bg(r, g, b)
    return fg

def lum(r, g, b):
    return 0.3 * r + 0.59 * g + 0.11 * b

JOBS = {   # nome: (caixa x0,y0,x1,y1 ; ampliação ; regra de fundo)
    # fundo do mar/céu: azulado ou muito escuro
    "01_principal_3-4_colorida": ((180, 30, 590, 798), 2, lambda r, g, b: (b > r + 0.015) | (lum(r, g, b) < 0.035)),
    # vistas em cinza sobre azul-marinho quase preto
    "02_frente_cinza": ((1190, 58, 1362, 300), 4, lambda r, g, b: lum(r, g, b) < 0.10),
    "03_lateral_cinza": ((1368, 58, 1510, 300), 4, lambda r, g, b: lum(r, g, b) < 0.10),
    "04_explodida_pecas": ((606, 86, 832, 552), 2, lambda r, g, b: (lum(r, g, b) < 0.10) | (b > r + 0.25)),
}
FORCE_BG = {
    "04_explodida_pecas": lambda r, g, b: (b > r + 0.2) | (r > b + 0.12),   # seta azul; miniaturas marrons e filete dourado
}

def save(arr, path, k):
    """Salva ampliado k vezes; arr em RGBA não pré-multiplicado."""
    h, w = arr.shape[:2]
    img = bpy.data.images.new(os.path.basename(path), w, h, alpha=True)
    img.alpha_mode = 'STRAIGHT'
    img.pixels = arr[::-1].ravel()
    img.scale(w * k, h * k)
    sc = bpy.context.scene
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA' if arr[..., 3].min() < 1 else 'RGB'
    img.save_render(path, scene=sc)
    bpy.data.images.remove(img)

for name, ((x0, y0, x1, y1), k, rule) in JOBS.items():
    crop = PX[y0:y1, x0:x1].copy()
    m = mask_figure(crop, rule, FORCE_BG.get(name)).astype(np.float32)
    ms = m.copy()      # borda suave de 1 px
    ms[1:-1, 1:-1] = (m[1:-1, 1:-1] * 4 + m[:-2, 1:-1] + m[2:, 1:-1] + m[1:-1, :-2] + m[1:-1, 2:]) / 8
    crop[..., 3] = ms
    ys, xs = np.nonzero(m > 0.5)
    crop = crop[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = crop.shape[:2]; s = int(max(h, w) * 1.12)
    sq = np.zeros((s, s, 4), np.float32); sq[..., :3] = 1.0
    oy, ox = (s - h) // 2, (s - w) // 2
    sq[oy:oy + h, ox:ox + w] = crop
    al = sq[..., 3:4]
    white = sq.copy(); white[..., :3] = sq[..., :3] * al + (1 - al); white[..., 3] = 1.0
    trans = sq.copy(); trans[..., :3] = np.where(al > 0, sq[..., :3], 1.0)
    save(white, os.path.join(out, name + "_fundo_branco.png"), k)
    save(trans, os.path.join(out, name + "_transparente.png"), k)
    print("salvo", name, s * k)
