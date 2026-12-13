# Funko Ancient Mariner — impressão 3D

Boneco colecionável estilo cabeção do *Velho Marinheiro* de *The Rime of the Ancient Mariner* (Samuel Taylor Coleridge), preparado para impressão 3D em peças encaixáveis.

## Versões atuais

| Para imprimir em… | Pasta | O que tem |
|---|---|---|
| **Anycubic Kobra X** (bico 0,4, PLA) | [`v4.2/`](v4.2/) | G-code pronto em 2 placas e projeto para o Anycubic Slicer Next. Guia: [`v4.2/LEIA-ME.md`](v4.2/LEIA-ME.md) |
| Outras impressoras FDM / Bambu Lab | [`v3.1/`](v3.1/) | STLs orientados para a mesa e 3MF para o Bambu Studio. Guia: [`v3.1/LEIA-ME.md`](v3.1/LEIA-ME.md) (também em Word: `LEIA-ME_v3.1.docx`) |

As duas usam as mesmas peças: cabeça em duas metades com cavilhas, folgas de 0,30 mm. Montagem e pintura estão no guia da v3.1.

## Estrutura

| Pasta / arquivo | Conteúdo |
|---|---|
| **`v4.2/`** | Versão para a **Kobra X**: G-code das 2 placas, projeto 3MF do Slicer Next, imagens dos suportes |
| `v4.2_fonte/` | Gera a v4.2 pelo Anycubic Slicer Next (`make_3mf_kobrax.py`) e as imagens dos suportes (`render_suportes.py`) |
| **`v3.1/`** | Versão para impressora de filamento em geral, com 3MF para o Bambu Studio |
| `v3.1_fonte/` | Scripts que geram a v3.1: malhas (`build_v31.py`), imagens (`render_v31.py`), 3MF do Bambu Studio (`make_3mf_bambu.py`) e o LEIA-ME em Word (`md_para_html.py` + `html_para_word.ps1`) |
| `AncientMariner_v10.glb` | Malha original gerada no Tripo3D (entrada da v3 e da v3.1) |
| `Projeto.png`, `Projeto_Trip3D.png` | Conceito do personagem |
| `referencias_ia/` | Imagens de referência para geradores de 3D por IA |
| `comparacao/` | Comparações entre v1 e v2 |
| `LEIA-ME.md` | Guia da v1 |
| `_old/` | Versões anteriores e scripts |
| `_old/v3/` | Escultura do Tripo3D com encaixes de pescoço e pés, cabeça inteira |
| `_old/v3/v3_fonte/` | Scripts do Blender que geram a v3 e suas imagens |
| `_old/v2/`, `_old/v2_fonte/` | v2 procedural e seus scripts |
| `_old/*.stl` | v1 procedural |

Os arquivos `.stl`, `.glb`, `.3mf` e `.gcode` ficam no **Git LFS**. Para clonar com as malhas: instale o Git LFS e rode `git lfs install` antes do `git clone`.

## Regenerar

Os scripts rodam no Blender 5.3 em modo sem janela, a partir da raiz do projeto. A v4.2 também precisa do Anycubic Slicer Next instalado. Os comandos estão no LEIA-ME de cada versão.
