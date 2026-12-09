# Config de um vídeo (`videos/<id>.json`)

Um arquivo por vídeo. Caminhos de arquivo são relativos à pasta `RAW`; a música é relativa a `MUSIC`. Frases (`from`, `to`, `after`, `at`, `until`, `peak`, `hold` do zoom) são trechos do `text` do take, sem se preocupar com maiúsculas, acentos ou pontuação; devem aparecer exatamente nessa ordem de palavras.

## Exemplo completo

```json
{
  "id": "v2",
  "music": "calma.mp3",
  "takes": [
    {
      "file": "VIDEOS/VIDEO 2/IMG_0001.MOV",
      "text": "Já te perguntaram se você estava brava? Muitas vezes a culpa é dessa ruguinha aqui, entre as sobrancelhas.",
      "zoom": {"from": "muitas vezes", "peak": "culpa", "hold": "entre", "scale": 1.8}
    },
    {
      "file": "VIDEOS/VIDEO 2/IMG_0002.MOV",
      "text": "De tanto franzir pra ler, pra olhar o celular, pra se proteger do sol, o músculo fica forte.",
      "breaks": [
        {"after": "pra ler", "hold": 0.9},
        {"after": "o celular", "hold": 0.9},
        {"after": "do sol", "hold": 0.5}
      ]
    },
    {
      "file": "VIDEOS/VIDEO 2/IMG_0003.MOV",
      "text": "Com a toxina botulínica, a gente relaxa esse músculo e o rosto fica mais leve."
    },
    {
      "file": "VIDEOS/VIDEO 2/IMG_0004.MOV",
      "text": "Se seu rosto não está transmitindo leveza, o Botox pode te ajudar."
    }
  ],
  "broll": [
    {"take": 1, "from": "de tanto", "to": "pra ler", "src": "VIDEOS/VIDEO 2/lendo.MOV", "ss": 0.3},
    {"take": 1, "from": "pra olhar", "to": "o celular", "src": "VIDEOS/VIDEO 2/celular.MOV", "ss": 0.3},
    {"take": 1, "from": "pra se", "to": "do sol", "src": "VIDEOS/VIDEO 2/sol.MOV", "ss": 0.2},
    {"take": 2, "from": "com a", "to": "mais leve", "src": "TAKES SOLTOS/aplicando.mov", "ss": 1.0, "zoom": [1.0, 1.08]}
  ],
  "cards": []
}
```

Aqui o take 1 abre com três cenas emendadas (rosto escondido), volta para ela em "o músculo fica forte", e o take 2 é inteiro narrado sobre o vídeo dela aplicando.

## Campos gerais

| Campo | Padrão | Para quê |
|---|---|---|
| `id` | — | Nome da composição e da pasta em `public/`. |
| `music` | — | Arquivo de música (qualquer duração; entra em loop). |
| `musicVol` | 0.27 | Volume da música. Suba ou desça em passos de ~0.05 conforme a editora. |
| `gap` | 0.4 | Pausa (s) a partir da qual o silêncio no meio do take é cortado. Listas faladas devagar podem pedir 0.6–0.8 para não picar. |
| `pre` / `post` | 0.04 / 0.12 | Folga (s) antes do início e depois do fim de cada fala. Aumente `post` se um final de frase vier comido. |
| `maxc` | 30 | Máximo de caracteres por legenda. |
| `tailF` | automático | Quadros depois da última fala. O padrão usa o que sobra do último take (até 2,8 s). |

## Takes

| Campo | Para quê |
|---|---|
| `file` | Vídeo do take de fala. |
| `text` | A fala corrigida, com pontuação. Ponto, interrogação e exclamação definem onde a legenda ganha maiúscula. |
| `from` / `to` | Segundos. Usa só parte do take (ex.: há duas tentativas no mesmo arquivo). |
| `face` / `amp` | Posição do rosto (`"50% 36%"`) e amplitude do zoom contínuo. Detectados sozinhos; informe só para corrigir. Take fechado ≈ 0.09, aberto ≈ 0.17. |
| `breaks` | Lista de `{after, hold}`: força um corte depois da frase e segura `hold` segundos de respiro (só música) antes da próxima. Use para dar tempo a cada cena de apoio. |
| `zoom` | Zoom dirigido: começa a fechar em `from`, chega a `scale` em `peak`, segura até `hold` e afasta até o fim do trecho. Ajuste `peak` para coincidir com o gesto dela. |

## Vídeos de apoio (`broll`) — tela cheia, só vídeo

| Campo | Padrão | Para quê |
|---|---|---|
| `take` | — | Índice do take cuja fala o apoio cobre. |
| `from` / `to` | — | Primeira e última frase cobertas. |
| `src` | — | Vídeo de apoio (foto aqui dá erro de propósito). |
| `ss` | 0 | Segundo do vídeo de apoio onde começar. Escolha olhando a folha de quadros. |
| `zoom` | [1.04, 1.12] | Zoom lento do apoio, do início ao fim. |
| `origin` | 50% 50% | Centro do zoom do apoio; com `zoom` alto serve para reenquadrar. |
| `cropx` | 0.5 | Para apoio horizontal: que parte da largura fica (0 esquerda, 1 direita). |
| `pad` | 0.1 | Sobra (s) depois da última palavra quando o apoio termina no meio de uma fala. |
| `grade` | leve | Filtro de cor do ffmpeg para esse apoio. |

Como o script decide o que mostrar:

- Se `from` é a primeira palavra de um trecho e `to` a última (de um trecho ou de vários seguidos), o rosto fica **escondido** nesses trechos — é o take narrado. Confira no relatório do `conferir.py` ("trechos só narrados").
- Apoios encostados um no outro emendam sem voltar para o rosto.
- Se o apoio termina no meio de uma fala, ele sai em fade e ela reaparece. Evite quando sobrar menos de ~1,5 s de rosto até o próximo corte.
- Para cobrir um take que tem pausa no meio, veja no relatório onde os trechos se dividem e alinhe `from`/`to` a essas divisões.

## Cards (`cards`) — fotos com ela na tela

```json
{"take": 0, "top": 1000, "left": 50, "w": 980, "h": 551, "capTop": "73%",
 "until": "no colar", "hold": 0.3,
 "items": [{"at": "aquela", "src": "FOTOS/acrocordon.jpg"}]}
```

| Campo | Padrão | Para quê |
|---|---|---|
| `items` | — | Cada foto entra em `at` (a palavra que a cita). Várias fotos formam uma fileira. |
| `until` / `hold` | — / 0.25 | Os cards somem depois dessa frase, mais `hold` segundos. |
| `w` / `h` | 228 / 1.25×w | Tamanho de cada card em pixels (tela 1080×1920). Foto única: `w` ~980. Quatro em fileira: 228. |
| `top` / `left` | 1310 / centralizado | Posição. Coloque logo abaixo (ou ao lado) de onde ela aponta. |
| `capTop` | 62.2% | Onde fica a legenda enquanto o card está na tela. |

## Dados gerados

`prep.py` escreve `src/data/<id>.json` e os arquivos em `public/<id>/` (`t0.mp4` vídeo tratado de cada take, `t0.wav` voz, `b0.mp4` apoios, `c0_0.jpg` cards, `music.m4a`). O projeto Remotion registra uma composição por arquivo em `src/data/`.
