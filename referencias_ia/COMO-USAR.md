# Referências para gerar o modelo 3D com IA (imagem → 3D)

Recortes extraídos do `Projeto.png`, com o fundo removido. Cada imagem existe em duas versões: `_fundo_branco.png` e `_transparente.png`. Use a transparente quando o serviço aceitar PNG com transparência; senão, use a de fundo branco.

| Arquivo | O que é | Quando usar |
|---|---|---|
| `01_principal_3-4_colorida` | Vista 3/4 frontal, colorida, com mais detalhe | **Imagem principal** em serviços de imagem única; fonte de cor/textura |
| `02_frente_cinza` | Vista de **frente**, em cinza | Vista "front" em serviços com múltiplas vistas |
| `03_lateral_cinza` | Vista **lateral esquerda do personagem** (rosto virado para a direita da imagem) | Vista "left" em serviços com múltiplas vistas |
| `04_explodida_pecas` | Cabeça e corpo separados, sobre a base | Só como referência de forma; não serve de entrada principal |

## Como gerar

1. **Escolha o serviço:** Meshy, Tripo ou Rodin (Hyper3D) online; Hunyuan3D-2 ou TRELLIS se tiver GPU NVIDIA com memória suficiente.
2. **Entrada:**
   - Multivista: `02` como frente e `03` como esquerda. Se o serviço aceitar mais uma imagem, acrescente `01`.
   - Imagem única: `01`.
3. **Configurações** (os nomes variam de serviço para serviço):
   - **Simetria: DESLIGADA.** O boneco é assimétrico (corda na diagonal, albatroz de um lado, rasgo na calça).
   - **Malha em alta resolução / "high poly"** e **sem otimização para jogos (low poly)**. Quads ou triângulos tanto faz.
   - Textura é opcional: para imprimir, só a forma importa. Se vier com textura, ajuda a conferir as cores.
4. **Gere 2 ou 3 variações** e compare principalmente: rosto (olhos grandes, sobrancelhas tristes), barba, albatroz e corda.
5. **Baixe em GLB, OBJ ou STL** e coloque o arquivo nesta pasta do projeto.

## Depois

Com o arquivo gerado, eu faço a parte de engenharia de impressão: reparo da malha, escala, corte em peças, pino em D no pescoço, pinos na base, alvéolos dos olhos, cabeça oca, contrapeso, verificação e LEIA-ME. É o mesmo processo já aplicado à v2 (`../v2_fonte/build_v2.py`).

## Limitações destes recortes

- As vistas em cinza vêm de miniaturas pequenas do `Projeto.png` (cerca de 170 px de largura) e foram ampliadas 4×. Por isso têm pouca nitidez.
- Na `01`, a borda inferior esquerda da base e algumas pontas do cabelo à esquerda ficaram recortadas: eram da mesma cor do mar ao fundo. O lado direito do cabelo já vinha cortado pela moldura da imagem original. A IA costuma completar essas partes, e a base vou refazer de qualquer forma na etapa de engenharia.
- Não há vista de costas no `Projeto.png`. A IA vai inferir as costas; confira o cabelo atrás.

Recortes gerados por `../v2_fonte/recortar_referencias.py` (Blender).
