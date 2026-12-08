#!/bin/bash
# prepara e renderiza os vídeos indicados (padrão: todos)
cd "$(dirname "$0")/.."; mkdir -p out
for v in ${@:-v1 v2 v3 v4 v5 v6 v7}; do
  python3 scripts/prep.py videos/$v.json > out/$v.prep.txt 2>&1 || { echo "PREP FAIL $v"; continue; }
  npx remotion render src/index.tsx $v out/$v.mp4 --browser-executable=/opt/pw-browsers/chromium --audio-bitrate=192k --log=error > out/$v.log 2>&1 && echo "OK $v" || echo "RENDER FAIL $v"
done
echo ALLDONE
