#!/bin/bash
# Renderiza os quatro videos em out/. Opcional: BROWSER=/caminho/do/chrome-headless-shell
cd "$(dirname "$0")/.."
mkdir -p out
for c in ${@:-AfterMovie Cartorio Recepcao Casal}; do
  npx remotion render src/index.ts "$c" "out/$c.mp4" ${BROWSER:+--browser-executable="$BROWSER"} \
    --audio-bitrate=256k --log=error || exit 1
  echo "ok $c"
done
