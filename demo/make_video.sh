#!/bin/bash
# Overlay graphics on the rendered frames, then mux voice + music + sfx into the final mp4.
set -e
cd "$(dirname "$0")"
seq 1 765 | xargs -P 4 -I{} python3 overlay.py {} {}
ffmpeg -y -v error -framerate 30 -i comp/c_%04d.png -i voice.wav -i music.wav -i sfx.wav -filter_complex \
 "[1:a]aresample=44100,volume=1.0[v];[2:a]volume=0.12[m];[3:a]volume=0.55[s];[v][m][s]amix=inputs=3:normalize=0,alimiter=limit=0.95[a]" \
 -map 0:v -map "[a]" -t 25.5 -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 192k baby_chicks_demo.mp4
echo done
