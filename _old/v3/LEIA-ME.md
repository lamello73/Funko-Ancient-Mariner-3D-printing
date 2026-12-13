# The Ancient Mariner — v3 (escultura Tripo3D + engenharia de impressão)

A escultura vem do Tripo3D: `AncientMariner_v10.glb`, gerado a partir das referências do `Projeto.png` e do `Projeto_Trip3D.png`. Sobre ela foi feita a parte de impressão: redução da malha, divisão em peças, encaixes e verificação. A forma do boneco não foi alterada, exceto nos pontos de corte e nos pinos.

## Arquivos

| Arquivo | Peça | Tamanho (L × P × A) | Triângulos | Volume maciço |
|---|---|---|---:|---:|
| `01_base_rochosa.stl` | Base de pedra, com 2 pinos para os pés | 80,1 × 74,5 × 17,4 mm | 208 mil | 50,3 cm³ |
| `02_corpo_corda_albatroz.stl` | Corpo, pés, corda e albatroz numa peça só, com pino do pescoço | 58,7 × 43,2 × 78,8 mm | 561 mil | 53,9 cm³ |
| `03_cabeca.stl` | Cabeça, cabelo e barba, com encaixe do pescoço | 97,2 × 77,2 × 74,2 mm | 1,15 milhão | 244,4 cm³ |
| `00_visualizacao_montada.stl` | As 3 peças montadas, só para conferir (não é para imprimir) | 97,2 × 83,4 × 149,2 mm | — | — |
| `relatorio_malhas_v3.json` | Medidas, verificações e parâmetros | | | |
| `previews/` | Imagens: montagem, vista explodida, encaixes e comparação com o conceito | | | |

- **Unidades e orientação:** milímetros; Z para cima; a frente do boneco olha para −Y.
- **Posição das peças:** cada STL de peça está centrado em XY e apoiado em Z = 0, na mesma orientação do boneco montado.
- **Altura montada:** 149,2 mm. O fundo da base foi aplainado em 0,8 mm porque o original era ondulado.

## Onde estão os cortes

- **Pescoço (Z = 83,2 mm no boneco montado).** Foi cortado só o anel do pescoço. A barba e o cabelo que descem abaixo desse plano continuam presos à cabeça, como num Funko de verdade: a cabeça "veste" os ombros. Eles não encostam no corpo, e a cabeça entra e sai na vertical sem colidir (isso foi verificado).
- **Pés (Z = 12,4 mm).** Foi cortado o anel de cada pé, logo acima da rocha. Na base fica uma "pegada" plana de cerca de 1 mm de altura sob cada pé: pinte da cor da pele.

## Encaixes

| Encaixe | Pino | Furo | Folga |
|---|---|---|---|
| Pescoço (corpo → cabeça) | Ø 9 mm, 8 mm de altura, em forma de **D**: o lado reto fica na frente e só entra numa posição | Ø 9,5 mm, 8,5 mm de profundidade | 0,25 mm no raio e no topo |
| Pés (base → corpo) | 2 pinos Ø 5 mm, 5 mm de altura, saindo da base | Ø 5,5 mm, 5,5 mm de profundidade em cada pé | 0,25 mm |

Os dois pinos dos pés já impedem a rotação. A folga de 0,25 mm é boa para resina. Em FDM pode ficar justa: lixe o pino ou aumente `clear` no gerador.

## Verificação (feita pelo gerador)

- **Malhas fechadas:** as 3 peças são estanques (watertight), com 0 arestas não-manifold e 0 bordas abertas.
- **Interferência:** o volume de interferência entre cada par de peças é 0 mm³ (cabeça × corpo, corpo × base, cabeça × base).
- **Montagem vertical:** a cabeça desce sobre o corpo, e o corpo sobre a base, sem esbarrar. Elas só se tocam no plano do corte.
- **Centro de massa:** fica em X ≈ −0,9 e Y ≈ 0, bem dentro da base, a cerca de 87 mm de altura. O boneco fica em pé sozinho.

**Ainda não testado:** nada foi fatiado nem impresso. Faça um teste de encaixe antes da peça final: por exemplo, imprima só o topo do corpo e uma fatia da cabeça.

## Impressão

### Resina (recomendado)

1. **Cabeça: deixe oca.** Ela é 70% do volume total (244 cm³ maciça). Use a função de esvaziar do fatiador (Lychee, Chitubox ou PrusaSlicer) com parede de **2,5 a 3 mm**. Faça **2 furos de drenagem de Ø 3 a 4 mm na face plana do pescoço**, ao lado do encaixe; eles ficam escondidos depois de montado. Sem esvaziar, gasta muito mais resina e a peça pode rachar.
2. **Corpo:** pode ser maciço (54 cm³) ou oco com parede de 2,5 mm e furos sob os pés. Os furos dos pinos já servem de dreno.
3. **Base:** maciça, para dar peso embaixo.
4. **Orientação:** incline as peças 30 a 45° e não coloque suportes no rosto, nos olhos nem na frente do albatroz. Para a cabeça, prefira o lado de trás e de baixo (nuca e cabelo) virado para a plataforma.
5. **Tamanho:** a cabeça mede 97 × 77 × 74 mm. Confira se, inclinada, ela cabe na área do seu equipamento.

### FDM (alternativa)

- **Bico e camada:** bico de 0,4 mm com camada de 0,08 a 0,12 mm. Com bico de 0,2 mm os cabelos, a corda e as penas ficam bem melhores.
- **Base:** imprime sem suporte (fundo plano, pinos para cima).
- **Corpo:** em pé sobre os pés, que são planos. Use suportes em árvore sob os braços e o albatroz.
- **Cabeça:** o cabelo e a barba ficam abaixo do pescoço, então ela não apoia plana. Use suportes em árvore, ou imprima de rosto para cima, inclinada.
- **Preenchimento:** 10 a 15% para a cabeça e 3 paredes.

## Montagem

1. Encaixe a seco: corpo na base e cabeça no pescoço, com o lado reto do pino em D para a frente.
2. Ajuste com lixa fina se estiver justo, sem forçar: a cabeça é grande e o pescoço é a parte mais fina.
3. Aplique primer e pinte as peças separadas (veja a tabela abaixo).
4. Cole o corpo na base: cianoacrilato para resina, ou epóxi.
5. Cole a cabeça. Se quiser que ela gire, cole só a base e deixe o pescoço solto.
6. Aplique verniz fosco em tudo, **exceto nos olhos**, que levam verniz brilhante.

## Pintura (referência: `Projeto_Trip3D.png`)

| Área | Cor |
|---|---|
| Pele (rosto, tronco, braços, pés e as "pegadas" na base) | Pele bronzeada com sombra marrom-avermelhada |
| Cabelo, barba e sobrancelhas | Castanho escuro, com luz em castanho médio (pincel seco) |
| Olhos | Castanho bem escuro, quase preto, com um ponto branco de brilho e verniz brilhante. No modelo, os olhos são discos rasos: a pintura é que dá o efeito. |
| Calça rasgada | Cinza-marrom escuro, com as bordas rasgadas mais claras |
| Corda e cinto de corda | Ocre ou cânhamo, com lavagem marrom |
| Albatroz | Branco quebrado; pontas das asas em cinza; bico amarelo-alaranjado |
| Base | Cinza-pedra escuro com pincel seco cinza-claro |

## Regenerar

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P _old\v3\v3_fonte\build_v3.py -- AncientMariner_v10.glb _old\v3
```
```powershell
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P _old\v3\v3_fonte\build_v3.py -- AncientMariner_v10.glb _old\v3 --quick
```
```powershell
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P _old\v3\v3_fonte\render_v3.py -- _old\v3
```

O primeiro comando gera tudo (leva cerca de 5 a 10 minutos). O segundo, com `--quick`, é um teste rápido com malha leve. O terceiro refaz as imagens de prévia.

Os parâmetros ficam no dicionário `P`, no começo do `build_v3.py`:
- `target_tris`: nível de detalhe. O GLB original tem 5 milhões de triângulos; a v3 usa 2 milhões.
- `neck_z` e `feet_z`: altura dos cortes.
- `neck_pin_*` e `foot_pin*`: medidas dos pinos.
- `clear`: folga dos encaixes.

Se um novo GLB do Tripo tiver outra proporção, confira primeiro onde ficam o pescoço e os pés: o gerador avisa se o corte não separar as peças.

## Limitações

- **Costas inventadas:** a escultura é da IA, e o conceito não tinha vista de trás. O cabelo e as costas foram inventados pelo Tripo.
- **Superfícies sob a barba:** as partes escondidas embaixo da barba (topo do peito e pescoço) são lisas e simplificadas. Não aparecem com o boneco montado.
- **Redução da malha:** de 5 para 2 milhões de triângulos. Em 150 mm de altura a diferença é invisível na impressão. Se quiser a malha cheia, ajuste `target_tris`.
- **Sem cor:** o GLB foi exportado sem textura, então as cores vêm só da pintura.
