#!/bin/bash
# Overlay graphics on the rendered frames, then mux voice + music + sfx into the final mp4.
set -e
cd "$(dirname "$0")"
NF=3800
python3 audio.py
seq 1 100 $NF | xargs -P 4 -I{} sh -c 'python3 overlay.py {} $(( {} + 99 ))'
ffmpeg -y -v error -framerate 24 -i comp/c_%04d.png -i voice_t.wav -i music.wav -i sfx.wav -filter_complex \
 "[1:a]aresample=44100,volume=1.0[v];[2:a]volume=0.11[m];[3:a]volume=0.6[s];[v][m][s]amix=inputs=3:normalize=0,alimiter=limit=0.95[a]" \
 -map 0:v -map "[a]" -t 158.3 -c:v libx264 -crf 19 -preset medium -pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 192k kittens_nesting_box.mp4
echo done
