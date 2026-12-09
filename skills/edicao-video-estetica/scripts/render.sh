#!/bin/bash
# prepara e renderiza os vídeos indicados. uso (na pasta do projeto): RAW=... TR=... MUSIC=... render.sh v1 v2 ...
# Rode em segundo plano e espere pela linha ALLDONE no log: cada vídeo leva alguns minutos.
HERE="$(cd "$(dirname "$0")" && pwd)"; mkdir -p out
BROWSER=${CHROME:-/opt/pw-browsers/chromium}; [ -e "$BROWSER" ] && BX="--browser-executable=$BROWSER" || BX=""
for v in "$@"; do
  python3 "$HERE/prep.py" videos/$v.json > out/$v.prep.txt 2>&1 || { echo "PREP FAIL $v"; tail -3 out/$v.prep.txt; continue; }
  npx remotion render src/index.tsx $v out/$v.mp4 $BX --audio-bitrate=192k --log=error > out/$v.log 2>&1 && echo "OK $v" || echo "RENDER FAIL $v"
done
echo ALLDONE
