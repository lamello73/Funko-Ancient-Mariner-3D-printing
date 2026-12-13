# Funko Ancient Mariner — impressão 3D

Boneco colecionável estilo cabeção do *Velho Marinheiro* de *The Rime of the Ancient Mariner* (Samuel Taylor Coleridge), preparado para impressão 3D em peças encaixáveis.

## Versão atual: v3.1 (FDM, PLA)

Pasta [`v3.1/`](v3.1/): STLs já orientados para a mesa, arquivo `AncientMariner_v3.1_BambuStudio.3mf` com configurações por peça e o guia completo em [`v3.1/LEIA-ME.md`](v3.1/LEIA-ME.md) (também em Word: `LEIA-ME_v3.1.docx`).

## Estrutura

| Pasta / arquivo | Conteúdo |
|---|---|
| `v3.1/` | Versão para impressora de filamento: cabeça em duas metades com cavilhas, folgas de 0,30 mm |
| `v3/` | Escultura do Tripo3D com engenharia de encaixes (pinos do pescoço e dos pés) |
| `v3_fonte/` | Scripts do Blender que geram a v3 e a v3.1, as imagens, o 3MF e o documento Word |
| `AncientMariner_v10.glb` | Malha original gerada no Tripo3D (entrada da v3) |
| `Projeto.png`, `Projeto_Trip3D.png` | Conceito do personagem |
| `referencias_ia/` | Imagens de referência para geradores de 3D por IA |
| `comparacao/` | Comparações entre v1 e v2 |
| `_old/` | Versões antigas (v1 procedural e v2) |
| `LEIA-ME.md` | Guia da v1 |

Os arquivos `.stl`, `.glb` e `.3mf` ficam no **Git LFS**. Para clonar com as malhas: instale o Git LFS e rode `git lfs install` antes do `git clone`.

## Regenerar

Os scripts rodam no Blender 5.3 em modo sem janela. Os comandos estão no LEIA-ME de cada versão.
