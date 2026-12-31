#!/bin/sh
# Renders the 30-second vertical trailer from the mod's own files (not gameplay). Run ./build.sh in the repo root first.
# Needs moderngl with EGL, fonttools, brotli, scipy, Pillow and ffmpeg. About 20 minutes on two CPU cores.
set -e
cd "$(dirname "$0")"; PY=${PYTHON:-python3}
$PY -c "
import os
from fontTools.ttLib import TTFont
os.makedirs('../build/fonts',exist_ok=True)
for w in (300,400,500):
    f=TTFont(f'../site/fonts/jost-latin-{w}-normal.woff2');f.flavor=None;f.save(f'../build/fonts/Jost-{w}.ttf')"
[ "$1" = preview ] && exec $PY reel.py p preview.png a:3.5 b:9 c:3.3 d:2
$PY reel.py r a b c d; $PY snd.py
for k in a b c d; do echo "file s_$k.mp4"; done > list.txt
mkdir -p ../dist
ffmpeg -y -v error -f concat -i list.txt -i snd.wav -map 0:v -map 1:a -c:v libx264 -b:v 13M -maxrate 20M -bufsize 26M -pix_fmt yuv420p -af volume=-1.8dB -c:a aac -b:a 256k -movflags +faststart ../dist/Hat-Man-reel.mp4
