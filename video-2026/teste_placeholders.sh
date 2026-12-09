#!/bin/bash
# Gera 70 clipes verticais de mentira (numerados) para testar o render.
out=${1:-tmp/placeholders}; mkdir -p "$out"
for i in $(seq -w 1 70); do
  d=$(( 3 + (10#$i % 4) * 3 ))
  hue=$(( 10#$i * 37 % 360 ))
  ffmpeg -v error -y -f lavfi -i "testsrc2=s=1080x1920:r=30:d=$d,hue=h=$hue,drawtext=text='$i':fontsize=420:fontcolor=white:borderw=12:x=(w-tw)/2:y=(h-th)/2" \
    -c:v libx264 -preset ultrafast -crf 23 -pix_fmt yuv420p "$out/clipe_$i.mp4"
done
