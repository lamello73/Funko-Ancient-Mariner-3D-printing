"""
Converte o LEIA-ME.md (subconjunto de Markdown usado no projeto) em HTML simples para o Word importar.
  blender -b --factory-startup --python md_para_html.py -- <entrada.md> <saida.html>
Suporta: # titulos, paragrafos, listas -/1., tabelas |, blocos ```, **negrito**, `codigo`, \\*.
Marcadores [[IMG:arquivo|legenda]] em linha propria viram paragrafos marcadores (o Word insere a imagem).
"""
import sys, re, html

argv = sys.argv[sys.argv.index("--") + 1:]
src, dst = argv[0], argv[1]
lines = open(src, encoding="utf-8").read().splitlines()
TITLE = next((l[2:].strip() for l in lines if l.startswith("# ")), "LEIA-ME")


def inline(t):
    t = t.replace("\\*", "\x00")
    t = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", t)      # link vira so o texto (antes de separar o codigo)
    parts = re.split(r"(`[^`]+`)", t)
    out = []
    for p in parts:
        if p.startswith("`") and p.endswith("`") and len(p) > 1:
            out.append('<code>' + html.escape(p[1:-1]) + '</code>')
        else:
            p = html.escape(p)
            p = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", p)
            p = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1", p)
            out.append(p)
    return "".join(out).replace("\x00", "*")


body = []; i = 0
while i < len(lines):
    ln = lines[i]
    if not ln.strip():
        i += 1; continue
    if ln.startswith("[[IMG:"):
        body.append(f'<p class="img">{html.escape(ln.strip())}</p>'); i += 1; continue
    m = re.match(r"^(#{1,4})\s+(.*)", ln)
    if m:
        n = len(m.group(1)); body.append(f"<h{n}>{inline(m.group(2))}</h{n}>"); i += 1; continue
    if ln.startswith("```"):
        i += 1; code = []
        while i < len(lines) and not lines[i].startswith("```"):
            code.append(html.escape(lines[i])); i += 1
        i += 1
        body.append("<pre>" + "\n".join(code) + "</pre>"); continue
    if ln.startswith("|"):
        rows = []
        while i < len(lines) and lines[i].startswith("|"):
            cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
            if not all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
                rows.append(cells)
            i += 1
        t = ['<table>']
        for r, cells in enumerate(rows):
            tag = "th" if r == 0 else "td"
            t.append("<tr>" + "".join(f"<{tag}>{inline(c)}</{tag}>" for c in cells) + "</tr>")
        t.append("</table>")
        body.append("".join(t)); continue
    if re.match(r"^\s*[-*]\s+", ln):
        items = []
        while i < len(lines) and re.match(r"^\s*[-*]\s+", lines[i]):
            items.append(inline(re.sub(r"^\s*[-*]\s+", "", lines[i]))); i += 1
        body.append("<ul>" + "".join(f"<li>{x}</li>" for x in items) + "</ul>"); continue
    if re.match(r"^\d+\.\s+", ln):
        items = []
        while i < len(lines) and re.match(r"^\d+\.\s+", lines[i]):
            items.append(inline(re.sub(r"^\d+\.\s+", "", lines[i]))); i += 1
        body.append("<ol>" + "".join(f"<li>{x}</li>" for x in items) + "</ol>"); continue
    para = []
    while i < len(lines) and lines[i].strip() and not re.match(r"^(#|\||```|\s*[-*]\s|\d+\.\s|\[\[IMG:)", lines[i]):
        para.append(lines[i].strip()); i += 1
    body.append("<p>" + inline(" ".join(para)) + "</p>")

css = """
body { font-family: Calibri, sans-serif; font-size: 11pt; }
h1 { font-family: Calibri, sans-serif; font-size: 20pt; color: #1F3864; }
h2 { font-family: Calibri, sans-serif; font-size: 15pt; color: #2E5597; }
h3 { font-family: Calibri, sans-serif; font-size: 12.5pt; color: #2E5597; }
table { border-collapse: collapse; }
th, td { border: 1px solid #A6A6A6; padding: 3pt 5pt; font-size: 10pt; vertical-align: top; }
th { background: #DCE4F2; font-weight: bold; }
code { font-family: Consolas, monospace; font-size: 10pt; }
pre { font-family: Consolas, monospace; font-size: 9pt; background: #F2F2F2; }
"""
doc = ('<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><title>' + html.escape(TITLE) + '</title>'
       f"<style>{css}</style></head><body>\n" + "\n".join(body) + "\n</body></html>")
open(dst, "w", encoding="utf-8").write(doc)
print("HTML OK", len(body), "blocos")
