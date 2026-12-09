#!/bin/bash
# Overlay graphics on the rendered frames, then mux voice + music + sfx into the demo mp4.
set -e
cd "$(dirname "$0")"
NF=1440
python3 audio.py
seq 1 60 $NF | xargs -P 4 -I{} sh -c 'python3 overlay.py {} $(( {} + 59 ))'
ffmpeg -y -v error -framerate 24 -i comp/c_%04d.png -i voice_t.wav -i music.wav -i sfx.wav -filter_complex \
 "[1:a]aresample=44100,volume=1.0[v];[2:a]volume=0.12[m];[3:a]volume=0.6[s];[v][m][s]amix=inputs=3:normalize=0,alimiter=limit=0.95[a]" \
 -map 0:v -map "[a]" -t 60.0 -c:v libx264 -crf 21 -preset medium -pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 192k litter_box_demo.mp4
echo done
