#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")" && mkdir -p out build
python3 audio.py
/opt/blender/blender -b --python-exit-code 1 -P scene.py -a
ffmpeg -y -framerate 24 -i build/f%04d.png -i build/audio.wav \
  -c:v libx264 -preset fast -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k out/final.mp4
rm -rf build
ls -l out/final.mp4
