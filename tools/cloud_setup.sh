#!/bin/bash
# Cloud container setup for Blockverse Shorts (Blender 4.2 as the bpy module + a `blender` CLI wrapper, Python deps).
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
DEBIAN_FRONTEND=noninteractive apt-get install -y -qq libegl1 libegl-mesa0 libgl1-mesa-dri libxkbcommon0 libsm6 libxi6 libxxf86vm1 libxfixes3 libxrender1 ffmpeg >/dev/null
[ -x /opt/bpyenv/bin/python ] || uv venv -q -p /usr/bin/python3.11 /opt/bpyenv
uv pip install -q -p /opt/bpyenv/bin/python bpy==4.2.0 numpy pillow
mkdir -p /opt/bpyenv/wrap && cp "$DIR/blender_cli.py" /opt/bpyenv/wrap/blender_cli.py
printf '#!/bin/sh\nexec /opt/bpyenv/bin/python /opt/bpyenv/wrap/blender_cli.py "$@"\n' > /usr/local/bin/blender
chmod +x /usr/local/bin/blender
pip install -q pillow numpy requests edge-tts faster-whisper "av>=12,<16" yt-dlp
blender --version
