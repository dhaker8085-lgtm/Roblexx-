#!/bin/bash
# build + look + check for one Blockverse project: bash tools/bcl.sh <P>
E=$(ls -d /root/.claude/plugins/synced/*/blockverse-shorts/skills/blockverse-shorts/engine | head -1)
blender -b --factory-startup -P $E/build.py -- --project "$1" --mascot mascot.json 2>&1 | grep -E "BUILD|Error|Traceback|shots.py|extra.py" | head -8
blender -b "$1/build/short.blend" -P tools/look.py 2>&1 | grep -E "LOOK OK|look:"
blender -b "$1/build/short.blend" -P $E/check.py -- --project "$1" 2>&1 | tail -1
awk '/^S[0-9]+/{h=$0} /BLOCKING (HIDDEN|OUT|EMPTY|BLOCKED)/{print substr(h,1,24) " | " $0}' "$1/qa/check.txt" | sed 's/  */ /g'
