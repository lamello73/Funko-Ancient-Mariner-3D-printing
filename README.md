# Funko Ancient Mariner — impressão 3D

Boneco colecionável estilo cabeção do *Velho Marinheiro* de *The Rime of the Ancient Mariner* (Samuel Taylor Coleridge), preparado para impressão 3D em peças encaixáveis.

## Versão atual: v3.1 (FDM, PLA)

Pasta [`v3.1/`](v3.1/): STLs já orientados para a mesa, arquivo `AncientMariner_v3.1_BambuStudio.3mf` com configurações por peça e o guia completo em [`v3.1/LEIA-ME.md`](v3.1/LEIA-ME.md) (também em Word: `LEIA-ME_v3.1.docx`).

## Estrutura

| Pasta / arquivo | Conteúdo |
|---|---|
| **`v3.1/`** | **Versão atual**, para impressora de filamento: cabeça em duas metades com cavilhas, folgas de 0,30 mm |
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

Os arquivos `.stl`, `.glb` e `.3mf` ficam no **Git LFS**. Para clonar com as malhas: instale o Git LFS e rode `git lfs install` antes do `git clone`.

## Regenerar

Os scripts rodam no Blender 5.3 em modo sem janela, a partir da raiz do projeto. Os comandos estão no LEIA-ME de cada versão.
