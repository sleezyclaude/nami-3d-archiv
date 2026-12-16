#!/bin/bash
# F22 Fertigstellung: bash f22_finish.sh <render_ohne_ton.mp4> <outdir>  -> nami_22_blender.mp4 (mit Text) + _ohne_text.mp4
set -e; H=$(cd "$(dirname "$0")" && pwd); IN=$1; OUT=$2; mkdir -p "$OUT"
python3 "$H/f22_audio.py" /tmp/f22_mix.wav
ffmpeg -loglevel error -y -i /tmp/f22_mix.wav -af "alimiter=limit=0.89:level=false,loudnorm=I=-15:TP=-1.0:LRA=11" -ar 48000 /tmp/f22_mix_n.wav
ffmpeg -loglevel error -y -i "$IN" -i /tmp/f22_mix_n.wav -map 0:v -map 1:a -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -shortest "$OUT/nami_22_blender_ohne_text.mp4"
ffmpeg -loglevel error -y -i "$OUT/nami_22_blender_ohne_text.mp4" -vf "ass=$H/f22_captions.ass:fontsdir=/usr/share/fonts/opentype/inter" -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a copy "$OUT/nami_22_blender.mp4"
ls -la "$OUT"
