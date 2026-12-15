# Vídeo de viagem (globo 3D) — feito só com código

`viagem.mp4` — 1080x1920, 30 fps, 45 s, com a música do vídeo de referência.

- `src/trip.js` — cidades, ordem da rota, veículo de cada trecho e tempos (no ritmo da música).
- `src/main.js` — cena three.js: globo, câmera, rotas, etiquetas, contador de km, tela final.
- `render.mjs` — renderiza quadro a quadro no Chromium (Playwright) e junta com a música via ffmpeg.
- `tools/` — baixa os tiles de satélite/relevo e monta as texturas de `assets/`.

`viagem2.mp4` — segunda viagem (29 idas e voltas a partir de Goiânia), definida em `src/trip2.js`;
gerar com `node render.mjs --trip trip2` (saída em `out/trip2.mp4`).

Para gerar de novo: `npm install && node render.mjs` (saída em `out/video.mp4`).
