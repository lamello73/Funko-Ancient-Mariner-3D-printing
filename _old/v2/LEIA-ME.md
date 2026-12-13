# The Ancient Mariner — modelo modular para impressão 3D (v2)

Personagem inspirado em *The Rime of the Ancient Mariner*, de Samuel Taylor Coleridge, no estilo de boneco colecionável com cabeça grande. A v2 substitui a v1 (arquivos na pasta acima), que era uma geometria voxelizada provisória.

![Montagem v2](previews/montagem_q.png)

## O que mudou em relação à v1

| v1 | v2 |
|---|---|
| Superfícies em "escada" de voxel | Superfícies lisas (metaballs + tubos afunilados, remesh de 0,26 mm) |
| Cabeça em forma de caixa, cabelo em bolas | Cabeça no formato Funko; cabelo em mechas onduladas com risca ao meio e franja varrida |
| Olhos exportados na origem (fora do lugar) | Olhos com alvéolos sob medida no rosto e covinha-guia para o brilho |
| Barba/bigode genéricos | Bigode caído destacado, barba em mechas com pontas curvadas, sobrancelhas tristes |
| Pinos sob os pés (ruim para imprimir) | Pinos **na base** e furos nos pés; pino do pescoço em **D** (só encaixa numa posição) |
| Ave e corda coladas sem referência | **Colar de corda + albatroz numa peça só**: o laço passa pelo pescoço antes da cabeça |
| Base maciça | Base com rochas facetadas, fissuras e **bolsão para contrapeso** por baixo |
| — | Calça com barra esfarrapada e rasgos, cinto de corda com nó, dedos dos pés, mãos fechadas |

## Peças

| Arquivo | Peça | Dimensões aprox. (mm) |
|---|---|---|
| `01_base_rochosa.stl` | Base de pedra com 2 pinos Ø5 | 90 × 74 × 17 |
| `02_corpo_pes.stl` | Corpo, braços, calça, pés e pino do pescoço | 63 × 31 × 86 |
| `03_cabeca.stl` | Cabeça, cabelo, barba; alojamento do pescoço e alvéolos dos olhos | 90 × 75 × 78 |
| `04_olho_1.stl` | Olho direito do personagem (lado esquerdo de quem olha) | Ø19 × 4,7 |
| `04_olho_2.stl` | Olho esquerdo do personagem | Ø19 × 4,7 |
| `05_albatroz_corda.stl` | Laço de corda trançada + nó + albatroz pendurado | 31 × 44 × 67 |
| `00_visualizacao_montada.stl` | Tudo montado, só para conferência (não imprimir) | altura total ≈ 156 |

Unidades: **milímetros**. Cada peça está centrada e apoiada em Z = 0. Os dois olhos são espelhados, porque a covinha do brilho fica no quadrante superior **externo** de cada um.

**Escala:** a imagem de referência indica cerca de 10 cm de altura. Para isso, aplique **66 %** em todas as peças no slicer. Atenção: reduzir a escala também reduz as folgas dos encaixes; abaixo de 80 %, alargue os furos com lixa ou broca (ver a seção de geração).

## Encaixes e folgas

- **Pescoço:** pino Ø8 × 10 mm com face plana voltada para a frente; alojamento com 0,25 mm de folga radial. A cabeça só entra na orientação correta.
- **Pés:** pinos Ø5 × 5 mm na base (com chanfro) e furos de 5,5 mm nos pés.
- **Olhos:** discos Ø19 mm com cúpula de 2,2 mm; alvéolos de Ø19,4 mm e 2,6 mm de profundidade. Só a cúpula fica saliente.
- **Corda/albatroz:** a corda fica 0,35 mm afastada do corpo e o albatroz cerca de 1 mm da barriga, para que a peça assente sem forçar. Fixe com um ponto de cola no nó e no dorso da ave.

## Verificação (ver `relatorio_malhas_v2.json`)

- As 6 peças são **fechadas (watertight)**, com **0 arestas não-manifold**.
- A interferência entre as peças montadas é **0 mm³** em todos os pares (cabeça × corpo, corda/ave × corpo, corda/ave × cabeça, olhos × cabeça, corpo × base).
- Centro de massa da montagem (material uniforme e maciço): X ≈ 0, Y ≈ +0,3, Z ≈ 97 mm. Fica praticamente no centro da base: a peça só tomba se inclinada cerca de 20° para frente ou para trás, ou cerca de 24° para os lados.
- **Não foi impresso nem fatiado**: confirme folgas e suportes com uma impressão de teste, de preferência dos encaixes antes da peça inteira.

## Recomendações de impressão

- **Resina (preferida):** camada de 0,03–0,05 mm.
  - **Cabeça:** é a peça mais pesada (≈ 287 cm³ se maciça). **Esvazie no slicer** com parede de 2,5–3 mm e faça **2 furos de drenagem** sob a barba ou na nuca, perto da base do cabelo. Incline a cabeça cerca de 30–45° para trás, com os suportes na nuca e no alto do cabelo, nunca no rosto.
  - **Corpo:** de pé, com suportes leves sob os braços, os farrapos da calça e os dedos.
  - **Albatroz + corda:** deitado de costas (a ave virada para cima), com suportes finos ao longo da corda.
  - **Olhos:** com a face plana na placa, sem suportes.
- **FDM:** bico de 0,4 mm (ou 0,2 mm para os olhos e a ave), camada de 0,08–0,12 mm, 3 paredes, 10–15 % de preenchimento na cabeça e 15–20 % no resto. Use suportes orgânicos no cabelo, na barba e na corda. A peça corda + ave é a mais delicada em FDM: a corda tem cerca de 3,8 mm de diâmetro.
- **Base:** sempre com o fundo plano na placa. Os pinos crescem para cima e não precisam de suporte.

### Contrapeso

O fundo da base tem um bolsão de Ø40 × 6 mm. Para mais estabilidade, preencha-o com arruelas de aço ou chumbinho de pesca fixados com epóxi, ou com massa epóxi pura. Depois cole um feltro.

## Montagem

1. Faça o encaixe a seco dos pés nos pinos da base e do pino do pescoço na cabeça. Se necessário, lixe os pinos (grão 400); não force.
2. Aplique primer e pinte todas as peças separadas (ver a especificação abaixo).
3. **Passe o laço de corda pelo pino do pescoço**, deixando-o apoiado nos ombros com o nó sobre o peito, à direita de quem olha. Fixe com pontos de cola no nó e no dorso do albatroz.
4. Cole os olhos nos alvéolos (cianoacrilato gel ou epóxi), com a covinha do brilho para cima e para fora.
5. Cole a cabeça no pino em D e o corpo nos pinos da base.
6. Aplique verniz fosco no geral e **verniz brilhante só nos olhos**.

## Especificação de pintura

As cores são referências aproximadas (Vallejo Model Color).

| Elemento | Cor | Referência |
|---|---|---|
| Pele | Bege quente, sombras castanhas | 70.955 Flat Flesh; luzes 70.815 Basic Skin Tone |
| Cabelo | Castanho acinzentado | 70.872 Chocolate Brown + 70.992 Neutral Grey |
| Sobrancelhas | Castanho escuro | 70.822 German C. Black Brown |
| Barba e bigode | Cinza médio quente | 70.992 Neutral Grey + 70.822 (sombras) |
| Calça | Cinza esverdeado desgastado | 70.866 Grey Green + 70.862 Black Grey |
| Corda (colar e cinto) | Sisal envelhecido | 70.847 Dark Sand, lavado em castanho |
| Albatroz, penas | Branco marfim sujo | 70.951 White + lavado 70.988 Khaki |
| Albatroz, bico | Ocre amarelado | 70.913 Yellow Ochre |
| Base | Cinza basalto, dry-brush claro | 70.869 Basalt Grey + 70.992 Neutral Grey |
| Olhos | Preto profundo | 70.950 Black |

**O *glittering eye*:** pinte o olho de preto quase puro. Preencha a **covinha modelada** (quadrante superior externo) com branco e acrescente um reflexo âmbar discreto (70.913) na borda inferior. Finalize com verniz brilhante só nos olhos.

## Geração e ajustes (pasta `../v2_fonte`)

Todo o modelo é gerado por `build_v2.py` no Blender (testado na versão 5.3), em cerca de 1 minuto:

```
blender -b --factory-startup -P build_v2.py -- <pasta_saida>
```

Acrescente `--quick` para gerar uma prévia em baixa resolução. As folgas e as dimensões dos encaixes ficam no dicionário `P`, no topo do script (`clear_pin`, `eye_clear`, `neck_pin_r` etc.). Ajuste-as conforme o resultado da impressão de teste e gere de novo. `render_preview.py` produz as imagens da pasta `previews/`.

## Limitações conhecidas

- Continua sendo uma escultura **procedural**, sem escultura digital à mão. Rugas, textura fina de penas e fios de cabelo individuais ficam para um refinamento manual (por exemplo, sculpt no Blender ou ZBrush a partir destes STL).
- A barba é uma peça única com a cabeça; as pontas mais finas (≈ 1,4 mm) podem quebrar em FDM.
- A corda do colar é fina para FDM; em resina, manuseie com cuidado antes da cura final.
