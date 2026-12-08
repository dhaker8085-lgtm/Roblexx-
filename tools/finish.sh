#!/bin/bash
# After all frames exist: denoise frames, compose, speed/music mix, final sheets.  bash tools/finish.sh <P>
set -e
P=$1; E=$(ls -d /root/.claude/plugins/synced/*/blockverse-shorts/skills/blockverse-shorts/engine | head -1)
N=$(ls $P/frames | wc -l); mkdir -p $P/frames_dn
ffmpeg -v error -y -framerate 30 -i $P/frames/f%05d.png -vf "hqdn3d=5:4:7:7" -start_number 1 $P/frames_dn/f%05d.png
[ $(ls $P/frames_dn | wc -l) -eq $N ]
mv $P/frames $P/frames_raw && mv $P/frames_dn $P/frames
python3 $E/compose.py $P | tail -1
python3 tools/speedup.py $P --ws . | tail -1
python3 $E/sheets.py final $P $P/out/$(basename $P)_fast.mp4 1.0 | tail -2
