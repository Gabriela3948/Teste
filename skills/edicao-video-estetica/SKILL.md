---
name: edicao-video-estetica
description: Edita Reels verticais (9:16) para clínicas e profissionais de estética a partir de takes brutos — cortes colados na fala, zoom lento no rosto, legendas, vídeos de procedimento por cima da narração, fotos em card, música e voz natural — usando ffmpeg, faster-whisper e Remotion. Use esta skill SEMPRE que pedirem para editar, montar, cortar, legendar ou finalizar vídeos de estética, harmonização, botox, tratamento capilar, dermato, biomédica, esteticista ou clínica; quando mandarem uma pasta (Drive ou local) com "takes", "takes soltos", "vídeo 1, vídeo 2…", "brutos" ou "gravações" de uma profissional falando para a câmera; ou quando pedirem "edita os reels da doutora", "monta os vídeos do mês", "corta os silêncios e coloca legenda", mesmo sem citar Remotion.
---

# Edição de Reels para estética

Monta vídeos curtos de uma profissional de estética falando para a câmera, no padrão que agências entregam para Instagram: fala sem respiro morto, zoom que respira, legenda discreta, vídeo de procedimento cobrindo trechos narrados, música de fundo.

O conteúdo desta skill vem de rodadas reais de revisão com uma editora. Cada regra abaixo existe porque a versão sem ela foi reprovada — por isso cada uma traz o motivo. Quando a pasta do cliente tiver vídeos já editados de referência, eles mandam no estilo; as regras daqui são o padrão para o que a referência não disser.

## Visão do fluxo

1. Baixar o material e mapear o que existe (takes de fala, takes de apoio, banco de procedimentos, referências editadas).
2. Transcrever com tempo por palavra (`scripts/transcrever.py`).
3. Ver os takes (folhas de quadros) e decidir a montagem de cada vídeo.
4. Escrever um config por vídeo (`videos/<id>.json`, formato em `references/config.md`).
5. Preparar e renderizar (`scripts/render.sh`), conferir (`scripts/conferir.py`), entregar com nome claro.
6. Aplicar as correções da editora e repetir só os vídeos afetados.

Priorize o vídeo que a pessoa pedir primeiro e entregue-o antes de tocar os outros: o retorno dela sobre o primeiro quase sempre vale para todos, e renderizar sete vídeos errados custa meia hora.

## 1. Material

- Drive: o conector costuma ter limite de tamanho por arquivo. Para vídeos grandes, peça para a pessoa liberar a pasta para "qualquer pessoa com o link", baixe com `curl -L "https://drive.usercontent.google.com/download?id=<ID>&export=download&confirm=t"` e avise quando ela puder voltar para restrito.
- Liste **todas** as pastas antes de montar: a pasta do próprio vídeo, takes soltos, banco de procedimentos, banco de imagens. O material certo quase sempre já existe; a reclamação mais comum é "tem isso no Drive e você não usou".
- Guarde tudo numa pasta `RAW` espelhando a estrutura do Drive. Os configs usam caminhos relativos a ela.
- Se houver vídeos já editados, extraia quadros deles e anote: posição e tamanho da legenda, quanto de zoom, cor, duração típica, como entram os vídeos de apoio.

## 2. Transcrição

```bash
pip install faster-whisper numpy opencv-python-headless==4.10.0.84
RAW=/caminho/raw TR=/caminho/tr python3 scripts/transcrever.py
```

A transcrição serve para duas coisas: saber o que é dito em cada take (e montar a ordem do roteiro) e ancorar legendas e vídeos de apoio em palavras. **Não serve para decidir onde cortar** — veja a regra 1.

No config, escreva o texto de cada take corrigido à mão (pontuação, nomes de procedimentos, palavras que o Whisper errou). O script transfere os tempos da transcrição para o seu texto. Termos técnicos e palavras parecidas ("gola"/"argola", "sessão"/"seção") saem errados com frequência; na dúvida, pergunte à editora em vez de adivinhar.

## 3. Ver antes de montar

Gere uma folha de quadros de cada take e de cada vídeo de apoio (`ffmpeg -i take.mov -vf "fps=1,scale=150:-2,tile=12x1" -frames:v 1 folha.png`) e olhe. É assim que se descobre:

- quais takes são **fala para a câmera** e quais são **apoio** (ela lendo, no celular, no espelho, aplicando);
- takes gravados **só para narrar**: enquadramento diferente dos outros (mais fechado, improvisado) ou fala que descreve o procedimento ("a gente aplica…", "nós fazemos…"). Esses entram como áudio sobre vídeo dela fazendo o procedimento;
- gestos que pedem algo na tela: ela **aponta para um lado ou para baixo** (é onde a imagem deve aparecer) ou **marca um ponto do rosto** (pede zoom).

## 4. Regras de montagem

1. **Corte pela voz real, não pela transcrição.** O Whisper marca o início da primeira palavra até meio segundo antes do som e o fim depois. Cortar por ele deixa o rosto parado antes e depois de cada fala, que foi a reclamação mais repetida. `prep.py` mede a energia do áudio e cola o corte no início e no fim reais da fala (com ~0,04 s antes e ~0,12 s depois), também nas pausas internas maiores que 0,4 s.
2. **Só a voz dela.** Contagem do cinegrafista ("3, 2, 1"), "pode ir", risada antes de começar: tudo fora. O script descarta som antes da primeira palavra do roteiro, mas confira os inícios.
3. **Não cortar o fim de frase.** A última sílaba costuma sair baixinha ("…a marca fica"). O script procura o fim com um limiar mais sensível até o fim da palavra na transcrição; se a editora apontar um final comido, aumente `post` no config.
4. **O último take é a exceção:** deixe seguir depois da fala até quase o fim da gravação (o sorriso), com a música saindo em fade. Fim seco logo após a última palavra foi reprovado.
5. **Sem aparições de 1 segundo.** Não volte para o rosto dela entre dois vídeos de apoio, e não repita o mesmo apoio em dois pontos do vídeo. Vai-e-volta rápido foi descrito como "salada" e "horroroso".
6. **Take narrado = rosto escondido o take inteiro.** Cubra do primeiro ao último som com vídeo dela fazendo o procedimento, usado uma vez só.
7. **Sequência de cenas (ler, celular, sol…):** corte o áudio em cada item e dê cerca de 1 s de respiro depois de cada um (`breaks` com `hold`) para a cena ter tempo; uma cena emenda na outra, sem rosto no meio. Manipular o ritmo do áudio para servir à imagem é bem-vindo.
8. **Só material da própria profissional em procedimentos.** Vídeo de banco com outra pessoa aplicando não entra; é melhor deixar ela falando. Banco de imagens serve para detalhe sem profissional (pele, textura) e para fotos em card.
9. **Foto nunca em tela cheia.** Tela cheia é só vídeo. Foto entra como card com ela na tela, embaixo ou ao lado de onde ela aponta. Uma foto sozinha ocupa a largura quase toda; uma lista de itens vira uma fileira de cards que entram um a um, no tempo de cada palavra. A foto tem que ser exatamente da condição citada (verruga não é acrocórdon).
10. **Zoom lento e contínuo.** Aproxima do rosto e afasta devagar durante o vídeo todo (o script detecta o rosto de cada take e ajusta a amplitude ao enquadramento). Zoom sutil demais foi lido como "não tem zoom". Quando ela marca um ponto do rosto, use o zoom dirigido (`zoom` no take): fecha durante a fala, chega ao máximo junto com o gesto, segura e afasta devagar.
11. **Legenda:** pequena, branca, centralizada a ~70% da altura, uma linha curta por vez, minúsculas com **maiúscula no início de cada frase**. Coloque a fonte da marca em `public/fonts/caption.otf` se houver. Quando houver card, desloque a legenda (`capTop`) para não brigar com a imagem.
12. **Voz natural.** Redutor de ruído, gate e de-esser deixaram a voz "robotizada, com eco" e foram reprovados. O tratamento é só corte de grave, um toque de presença, compressão leve e volume nivelado por ganho fixo. Se a gravação for realmente ruidosa, mostre um trecho tratado à editora antes de aplicar em tudo.
13. **Música audível.** Um fundo que mal se ouve deixa o vídeo "cru e seco". O padrão (`musicVol` 0.27, música a −16 LUFS, voz a −15) foi o aprovado; a música entra e sai em fade.
14. **Cor:** leve ganho de brilho, contraste e saturação nos takes (já embutido). Se houver referência editada, aproxime dela.

## 5. Projeto, render e conferência

```bash
cp -r assets/remotion meu-projeto && cd meu-projeto && npm install && mkdir -p videos
# escreva videos/v1.json … (references/config.md)
RAW=/caminho/raw TR=/caminho/tr MUSIC=/caminho/musicas bash <skill>/scripts/render.sh v1 > render.log 2>&1 &
```

- Cada vídeo leva alguns minutos. Rode em segundo plano e espere pela linha `ALLDONE` no log; não dispare outro render enquanto um roda.
- `prep.py` reaproveita arquivos já gerados em `public/<id>/`. Ao trocar a fonte de um vídeo de apoio ou o tratamento, apague os `b*.mp4`, `t*.mp4` ou `t*.wav` correspondentes.
- Depois de cada render: `python3 <skill>/scripts/conferir.py v1`. Leia o relatório (silêncios na voz, trechos curtos com rosto, trechos narrados) e **abra a folha de quadros**. Confira especificamente os pontos que a editora pediu.
- Você não ouve o resultado. Meça o que dá (pausas, níveis) e diga com franqueza que voz e volume da música precisam do ouvido dela.
- Entregue com nome legível ("VIDEO 1 - Tema.mp4") e, a cada rodada, diga por vídeo o que mudou e o que ficou pendente (material que não foi encontrado, foto que pode não servir).

## 6. Lidando com a revisão

- A editora costuma comentar por áudio, numerando os vídeos de cabeça; às vezes troca o número. Identifique o vídeo pelo conteúdo que ela descreve ("o da bolinha de pele"), não só pelo número.
- "O terceiro take", "o penúltimo take": conte os takes de fala na ordem do roteiro e confirme pelo que ela cita da fala.
- Quando ela disser que algo "continua igual", verifique se ela viu a versão nova antes de mexer de novo; diga qual versão cada arquivo é.
- Uma correção de princípio (corte, áudio, zoom, final) vale para todos os vídeos, mesmo que ela só tenha citado um.
- Se ela afirma que um material existe e você não acha, liste o que há na pasta e diga exatamente o que falta, em vez de substituir por banco.

## Arquivos

- `scripts/transcrever.py` — transcrição com tempo por palavra.
- `scripts/prep.py` — gera proxies, voz, cortes, legendas, apoio, cards e zoom para um config.
- `scripts/render.sh` — prepara e renderiza uma lista de vídeos.
- `scripts/conferir.py` — relatório de cortes e silêncios + folha de quadros.
- `assets/remotion/` — projeto Remotion pronto (composição `Reel`).
- `references/config.md` — todos os campos do config, com exemplo completo. Leia antes de escrever o primeiro config.
