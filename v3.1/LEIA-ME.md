# The Ancient Mariner — v3.1 para impressão FDM (PLA)

Esta é a mesma escultura da v3, feita no Tripo3D, adaptada para impressora de filamento:

- **Folgas maiores** nos encaixes: 0,30 mm, contra 0,25 mm na v3.
- **Cabeça dividida em frente e trás**, unidas por 3 cavilhas. Cada metade imprime deitada sobre a face de corte, com o rosto para cima e **sem suporte nenhum no rosto**. A área que precisa de suporte cai cerca de 75%: de ~4.450 mm² com a cabeça inteira para ~1.120 mm² somando as duas metades.
- **STLs já na posição de impressão:** é só abrir no fatiador e fatiar.

Material recomendado: **PLA fosco (matte)**. Evite PLA silk e PETG para esta peça.

## Arquivos

| Arquivo | Peça | Na mesa (L × P × A) | Área em balanço* |
|---|---|---|---:|
| `01_base_rochosa.stl` | Base de pedra, com 2 pinos para os pés | 80 × 75 × 17 mm | ~0 mm² |
| `02_corpo_corda_albatroz.stl` | Corpo, corda e albatroz, em pé sobre os pés | 59 × 43 × 79 mm | 660 mm² |
| `03a_cabeca_frente.stl` | Frente da cabeça (rosto, barba e encaixe do pescoço), de rosto para cima | 96 × 71 × 46 mm | 880 mm² |
| `03b_cabeca_tras.stl` | Trás da cabeça (cabelo da nuca), de nuca para cima | 92 × 74 × 32 mm | 240 mm² |
| `04_cavilhas_cabeca_x4.stl` | 4 cavilhas Ø 4 × 10 mm (3 + 1 reserva), deitadas | — | 0 |
| `00_visualizacao_montada.stl` | Boneco montado, só para conferir (não é para imprimir) | 97 × 83 × 149 mm | — |
| `AncientMariner_v3.1_BambuStudio.3mf` | Todas as peças numa placa de 256 mm, com configurações por peça (veja abaixo) | — | — |
| `relatorio_malhas_v31.json` | Medidas, verificações e parâmetros | | |
| `previews/` | Imagens: montagem, explodida, cabeça aberta, peças na mesa | | |

\* A "área em balanço" é a soma das superfícies viradas para baixo com mais de 45°, já na posição de impressão. Ela dá uma ideia de quanto suporte cada peça vai precisar.

Unidades em milímetros. A altura montada é **149,2 mm**.

## Arquivo pronto para o Bambu Studio

`AncientMariner_v3.1_BambuStudio.3mf` (24 MB) traz as 5 peças já arrumadas numa placa de **256 × 256 mm** (X1, P1 e A1), deitadas na posição de impressão. Cada peça leva as próprias configurações:

| Peça | Suporte | Preenchimento | Paredes | Borda (brim) |
|---|---|---|---|---|
| Frente e trás da cabeça | Árvore (automático) | 15% giroide | 3 | — |
| Corpo | Árvore (automático) | 15% giroide | 3 | 4 mm, só por fora |
| Base | Nenhum | 20% giroide | 3 | — |
| Cavilhas | Nenhum | 100% | 4 | — |

**Como usar:**

1. Antes de abrir o arquivo, selecione no Bambu Studio a **sua impressora**, o **filamento PLA** e um processo de **0,12 mm** (por exemplo "0.12mm Fine" ou "High Quality"). O 3MF não carrega perfil de impressora, para servir em qualquer modelo de 256 mm.
2. Abra o 3MF. Se aparecer um aviso de que o arquivo "não é da Bambu Lab" ou que só a geometria foi carregada, é normal: as peças e as posições vêm do arquivo.
3. **Confira as configurações por peça:** na lista de objetos, cada peça deve mostrar um ícone de configuração própria. Se não aparecer, aplique os valores da tabela acima. O mais importante é ligar o suporte em árvore na cabeça e no corpo.
4. Pinte o bloqueador de suporte sobre o rosto (03a), se o fatiador colocar algum suporte ali, e fatie.

Imprimir tudo numa placa só dá uma impressão longa. Você também pode mover peças para outras placas no próprio Bambu Studio e imprimir uma de cada vez, começando por um teste de encaixe. Na **A1 mini** (180 × 180 mm) as peças não cabem juntas: distribua-as em 2 ou 3 placas, porque cada peça sozinha cabe.

Para gerar o 3MF de novo:

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P _old\v3\v3_fonte\make_3mf_bambu.py -- v3.1
```

## Encaixes

| Encaixe | Medida | Folga |
|---|---|---|
| Pescoço (corpo → cabeça) | Pino em **D** de Ø 9 × 8 mm no corpo. O furo fica na metade da frente da cabeça. O lado reto do D fica para a frente, então a cabeça só entra numa posição. | 0,30 mm |
| Pés (base → corpo) | 2 pinos de Ø 5 × 5 mm na base e furos nos pés | 0,30 mm |
| Metades da cabeça | 3 cavilhas soltas de Ø 4 × 10 mm. Os furos têm Ø 4,5 mm e 5,4 mm de profundidade de cada lado. Um fica à esquerda, um à direita e um no alto, todos em pontos com pelo menos 1,6 mm de parede em volta. | 0,25 mm |

**Detalhe útil:** na posição de impressão, o furo do pescoço fica deitado, e o lado reto do D fica justamente no "teto" desse furo. Como é uma face plana, a impressora faz uma ponte limpa e o furo não deforma. Os furos das cavilhas ficam na vertical e saem redondos.

## Verificação (feita pelo gerador)

- **Malhas fechadas:** as 4 peças e as cavilhas são estanques (watertight), com 0 arestas não-manifold.
- **Interferência:** 0 mm³ entre todas as peças, e entre cada cavilha e as duas metades da cabeça.
- **Montagem:** a cabeça desce sobre o corpo, e o corpo sobre a base, sem esbarrar. Elas só se tocam no plano do corte.
- **Centro de massa:** fica sobre o meio da base, a 87 mm de altura. O boneco fica em pé sozinho.

**Ainda não testado:** nada foi fatiado nem impresso.

## Configuração de impressão (PLA)

| Item | Cabeça (2 metades) e corpo | Base | Cavilhas |
|---|---|---|---|
| Bico | 0,2 mm, se tiver (o cabelo e o rosto ficam bem melhores); senão 0,4 mm | 0,4 mm | 0,4 mm |
| Altura de camada | 0,08 a 0,12 mm, de preferência com **altura de camada variável/adaptativa** | 0,16 a 0,20 mm | 0,12 mm |
| Paredes | 3 | 3 | 3 a 4 (100% de preenchimento) |
| Preenchimento | 10 a 15% (giroide) | 15 a 20% | 100% |
| Suportes | Em árvore (tree/organic); distância em Z de 1 camada; contato pequeno | Nenhum | Nenhum |
| Velocidade | Parede externa a 30–50 mm/s; ventilação a 100% | Normal | Normal |
| Aderência | Aba (brim) de 3 a 5 mm no corpo, porque os pés são pequenos | — | — |

**Dicas por peça:**
- **Frente da cabeça:** o rosto fica para cima e não leva suporte. Use o **bloqueador de suporte** (support blocker) ou pinte "sem suporte" sobre o rosto e os olhos, se o fatiador insistir em pôr algum. Com a altura de camada adaptativa, a testa e as bochechas ficam sem degraus aparentes.
- **Trás da cabeça:** o cabelo fica para cima; pede pouco suporte, só nas mechas laterais.
- **Corpo:** fica em pé sobre os pés. Os suportes vão sob o albatroz, os braços e a borda rasgada da calça. Remova com calma na região do bico da ave.
- **Teste de encaixe:** antes das peças grandes, imprima um teste. Por exemplo, corte no fatiador só o topo do corpo (acima de ~75 mm) e uma fatia da frente da cabeça com o furo do pescoço. Se ficar justo, lixe o pino. Se ficar folgado, use mais cola.

## Montagem

1. **Cavilhas:** encaixe a seco nas duas metades da cabeça. Se ficarem duras, lixe as cavilhas, não os furos.
2. **Cabeça:** cole as duas metades com as cavilhas, usando cianoacrilato (Super Bonder) ou epóxi. Pressione até a cola pegar.
3. **Emenda:** a linha de junção passa por trás das orelhas, dentro do cabelo. Preencha com massa (massa plástica, massa epóxi ou massa para modelismo), lixe e, se quiser, risque com estilete para continuar os fios do cabelo por cima.
4. **Encaixe a seco:** corpo na base e cabeça no pino do pescoço, com o lado reto para a frente.
5. **Primer:** cinza ou branco, de preferência em spray. Lixe de leve as linhas de camada no rosto antes do primer, ou use primer de enchimento (filler primer).
6. **Pintura:** pinte as peças separadas (tabela abaixo).
7. **Colagem final:** cole o corpo na base. Para a cabeça, cole ou deixe solta para girar.
8. **Acabamento:** verniz fosco em tudo, **menos nos olhos**, que levam verniz brilhante.

## Pintura (referência: `Projeto_Trip3D.png`)

| Área | Cor |
|---|---|
| Pele (rosto, tronco, braços, pés e as "pegadas" planas na base) | Pele bronzeada com sombra marrom-avermelhada |
| Cabelo, barba e sobrancelhas | Castanho escuro, com luz em castanho médio (pincel seco) |
| Olhos | Castanho bem escuro, quase preto, com um ponto branco de brilho e verniz brilhante |
| Calça rasgada | Cinza-marrom escuro, com as bordas rasgadas mais claras |
| Corda e cinto de corda | Ocre ou cânhamo, com lavagem marrom |
| Albatroz | Branco quebrado; pontas das asas em cinza; bico amarelo-alaranjado |
| Base | Cinza-pedra escuro com pincel seco cinza-claro |

## Regenerar

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P _old\v3\v3_fonte\build_v31.py -- AncientMariner_v10.glb v3.1
```
```powershell
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P _old\v3\v3_fonte\render_v31.py -- v3.1
```

O primeiro comando gera tudo (cerca de 10 minutos; com `--quick` no final faz um teste rápido). O segundo refaz as imagens de prévia.

Os parâmetros ficam no dicionário `P`, no começo do `build_v31.py`:
- `clear`: folga dos encaixes do pescoço e dos pés.
- `head_split_y`: posição do corte da cabeça.
- `dowel_r`, `dowel_len` e `dowel_clear`: medidas e folga das cavilhas.
- `target_tris`: nível de detalhe da malha.

As cavilhas são reposicionadas automaticamente se o corte mudar.

## Limitações

- **Detalhes muito finos:** as pontas de mecha de cabelo mais finas, menores que ~0,8 mm, podem sumir com bico de 0,4 mm.
- **Costas e cabelo de trás:** foram inventados pelo Tripo, porque o conceito não tinha vista de trás.
- **Olhos:** são discos rasos; o efeito dos olhos grandes e brilhantes vem da pintura e do verniz.
- **Não testado:** nada foi impresso. As folgas são valores típicos para PLA; podem precisar de lixa ou de ajuste em `clear`.
