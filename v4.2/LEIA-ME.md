# The Ancient Mariner — v4.2 para Anycubic Kobra X (PLA)

A v4.2 é a v3.1 preparada para a **Anycubic Kobra X** com bico de 0,4 mm, já fatiada no **Anycubic Slicer Next** com os perfis oficiais da Anycubic.

As peças são as mesmas da v3.1, com a mesma geometria, os mesmos encaixes e as mesmas cavilhas. Muda só a preparação para essa impressora:

- **Perfis oficiais da Kobra X:** impressora "Anycubic Kobra X 0.4 nozzle", processo "0.12mm High Quality" e filamento "Anycubic PLA Matte".
- **Duas placas em vez de uma:** a cabeça numa placa, e corpo, base e cavilhas na outra. Cada impressão fica mais curta, e uma falha não estraga tudo.
- **G-code pronto:** um arquivo por placa, para imprimir direto.
- **Suportes conferidos:** o rosto sai sem suporte. Veja as imagens em `previews/`.

## Arquivos

| Arquivo | Para que serve |
|---|---|
| `AncientMariner_v4.2_KobraX_placa1.gcode` | **Placa 1:** as duas metades da cabeça, pronto para imprimir |
| `AncientMariner_v4.2_KobraX_placa2.gcode` | **Placa 2:** corpo, base e cavilhas, pronto para imprimir |
| `AncientMariner_v4.2_KobraX_projeto.3mf` | Projeto editável para o Slicer Next: 2 placas, configurações por peça, sem fatiar |
| `AncientMariner_v4.2_KobraX_fatiado.3mf` | O mesmo projeto já fatiado, para enviar pelo Slicer Next |
| `01_…` a `04_….stl` | As peças, iguais às da v3.1 |
| `00_visualizacao_montada.stl` | Boneco montado, só para conferir (não é para imprimir) |
| `relatorio_fatiamento_v42.json` | Perfis, ajustes, tempo e filamento de cada placa |
| `previews/` | Miniaturas das placas e posição dos suportes (`suportes_placa*_*.png`) |

## As duas placas

| Placa | Peças | Tempo estimado | Filamento | Camadas |
|---|---|---|---|---|
| 1 | Frente da cabeça (rosto para cima) e trás da cabeça (nuca para cima) | **8 h 04 min** | 90,8 g | 378 (45,6 mm) |
| 2 | Base, corpo (em pé) e 4 cavilhas | **5 h 50 min** | 59,8 g | 656 (78,8 mm) |
| **Total** | | **≈ 13 h 54 min** | **≈ 151 g** | |

Os tempos são a estimativa do Slicer Next no modo normal. Comece pela **placa 2**: ela é mais curta e testa logo os encaixes dos pés e do pescoço, além das cavilhas.

## Configurações

**Comuns às duas placas:** perfil "0.12mm High Quality" da Anycubic, com três mudanças:

| Ajuste | Perfil da Anycubic | v4.2 | Motivo |
|---|---|---|---|
| Paredes | 2 | **3** | Detalhes do cabelo e bordas mais firmes |
| Preenchimento | favo 3D | **giroide** | Mais uniforme em peças orgânicas |
| Costura (seam) | alinhada | **atrás** | Esconde a costura nas costas do corpo |

O restante segue o perfil oficial: camada de 0,12 mm (primeira camada de 0,2 mm), bico a 210 °C (220 °C na primeira camada), mesa texturizada a 60 °C, parede externa a 60 mm/s com aceleração de 2.000 mm/s².

**Por peça:**

| Peça | Suporte | Preenchimento | Paredes | Aba (brim) |
|---|---|---|---|---|
| Frente e trás da cabeça | Árvore (automático), a partir de 30°, pode apoiar no modelo | 15% giroide | 3 | — |
| Corpo | Igual à cabeça | 15% giroide | 3 | **5 mm, só por fora** |
| Base | Nenhum | 20% giroide | 3 | — |
| Cavilhas | Nenhum | 100% | 4 | — |

**Mesa móvel:** a Kobra X move a mesa para frente e para trás, como a Bambu A1. O corpo é alto (79 mm) e se apoia em pés pequenos, por isso leva aba de 5 mm. O perfil oficial já usa velocidade e aceleração moderadas na parede externa. Se o corpo balançar ou soltar da mesa, reduza a velocidade no próprio painel da impressora durante a impressão.

## Onde ficam os suportes

Conferi a posição de cada suporte direto no G-code. As imagens estão em `previews/suportes_placa1_*.png` e `previews/suportes_placa2_*.png`, com o suporte em vermelho.

- **Frente da cabeça:** suportes só nas mechas de cabelo da borda e sob a ponta da barba. **Rosto, olhos e testa ficam livres.**
- **Trás da cabeça:** poucos suportes, nas mechas da borda superior.
- **Corpo:** suportes sob o albatroz, os braços e a borda rasgada da calça. Remova com calma perto do bico da ave.
- **Base e cavilhas:** sem suporte.

## Como imprimir

**Opção A, direto pelo G-code:**
1. Copie `AncientMariner_v4.2_KobraX_placa2.gcode` para o pen drive da impressora, ou envie pelo Slicer Next ou pelo app da Anycubic.
2. Na Kobra X, escolha o arquivo. Se ela perguntar qual compartimento de filamento usar, escolha o que tem o PLA fosco.
3. Depois que a placa 2 der certo, imprima a placa 1.

**Opção B, pelo projeto (para ajustar antes):**
1. No Anycubic Slicer Next, abra `AncientMariner_v4.2_KobraX_projeto.3mf`. A impressora, o filamento e o processo já vêm no arquivo.
2. Confira as duas placas. As placas vêm **sem nome** de propósito, porque com nome a linha de comando do Slicer Next 2.0.0.7 trava. A placa 1 é a cabeça, e a placa 2 é corpo, base e cavilhas. Você pode dar nome a elas no programa.
3. Se quiser, faça os ajustes opcionais descritos abaixo.
4. Fatie e envie.

**Ajustes opcionais:**
- **Altura de camada adaptativa:** na frente da cabeça, selecione a peça e use "Altura de camada variável" → "Adaptativa". A testa e as bochechas ficam mais lisas. O tempo aumenta.
- **Bico de 0,25 mm:** se o Rodrigo tiver esse bico, troque a impressora para "Anycubic Kobra X 0.25 nozzle" só na placa 1. O cabelo e o rosto ficam bem mais definidos, mas a impressão leva várias vezes mais tempo.

O arquivo `…_fatiado.3mf` já vem fatiado: basta abrir no Slicer Next e enviar.

## Encaixes, montagem e pintura

As peças são as mesmas da v3.1. Consulte [`../v3.1/LEIA-ME.md`](../v3.1/LEIA-ME.md) para os encaixes (folga de 0,30 mm, pino em D no pescoço, cavilhas de Ø 4 × 10 mm), a ordem de montagem e a tabela de cores.

## Verificação

- **Fatiado** no Anycubic Slicer Next 2.0.0.7 pela linha de comando, com os perfis oficiais. As duas placas fatiaram sem erro.
- **No G-code:** conferi impressora, processo, filamento, as 3 paredes, o giroide e a costura atrás. Conferi também em que peça cai cada suporte e cada aba.
- **Ainda não testado:** nada foi impresso, e o projeto não foi aberto na janela do Slicer Next. As folgas são valores típicos para PLA. Se o encaixe ficar justo, lixe o pino.

## Regenerar

Rode a partir da raiz do projeto. É preciso ter o Blender 5.3 e o Anycubic Slicer Next instalados.

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P v4.2_fonte\make_3mf_kobrax.py -- v3.1 v4.2
```
```powershell
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P v4.2_fonte\render_suportes.py -- v4.2
```

O primeiro comando refaz tudo em cerca de 5 minutos: copia os STLs da v3.1, faz o Slicer Next montar o projeto, aplica as placas e as configurações e fatia. O segundo refaz as imagens dos suportes.

As placas, as posições e as configurações ficam em `PLATES`, `SUP` e `GLOBAL`, no começo do `make_3mf_kobrax.py`.
