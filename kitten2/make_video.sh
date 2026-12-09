#!/bin/bash
# Overlay graphics on the rendered frames, then mux voice + music + sfx into the final mp4.
set -e
cd "$(dirname "$0")"
NF=4062
python3 audio.py
seq 1 120 $NF | xargs -P 4 -I{} sh -c 'python3 overlay.py {} $(( {} + 119 ))'
ffmpeg -y -v error -framerate 24 -i comp/c_%04d.png -i voice_t.wav -i music.wav -i sfx.wav -filter_complex \
 "[1:a]aresample=44100,volume=1.0[v];[2:a]volume=0.11[m];[3:a]volume=0.6[s];[v][m][s]amix=inputs=3:normalize=0,alimiter=limit=0.95[a]" \
 -map 0:v -map "[a]" -t 169.2 -c:v libx264 -crf 19 -preset medium -pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 192k kitten_nesting_box_v2.mp4
echo done
