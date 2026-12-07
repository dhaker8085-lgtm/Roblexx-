"""Use the channel's own background track instead of the engine's code-made music.
python tools/bg_music.py <project> [--ws <WS>]
Run AFTER engine audio.py (it writes P/audio/music.wav with the exact video length) and BEFORE compose.py.
Replaces P/audio/music.wav with blockverse.json -> bg_music (looped if the video is longer), 48 kHz stereo,
loudness-normalised, 1 s fade-in and 2 s fade-out. compose.py then ducks it under the voice as usual."""
import os, sys, json, wave, argparse, subprocess
ap = argparse.ArgumentParser(); ap.add_argument("project"); ap.add_argument("--ws", default=os.getcwd()); a = ap.parse_args()
P, WS = os.path.abspath(a.project), os.path.abspath(a.ws)
cfg = json.load(open(os.path.join(WS, "blockverse.json")))
src = os.path.join(WS, cfg.get("bg_music", "assets/bg_music.mp3"))
lvl = cfg.get("bg_music_lufs", -16)
mw = os.path.join(P, "audio", "music.wav")
if not os.path.exists(mw): sys.exit("run engine audio.py first (it sets the video length)")
with wave.open(mw) as w: dur = w.getnframes() / w.getframerate()
tmp = mw + ".tmp.wav"
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-stream_loop", "-1", "-i", src, "-t", f"{dur:.3f}",
                "-af", f"loudnorm=I={lvl}:TP=-2:LRA=11,afade=t=in:d=1,afade=t=out:st={max(0, dur - 2):.3f}:d=2",
                "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", tmp], check=True)
os.replace(tmp, mw)
print("BG MUSIC OK", os.path.basename(src), f"{dur:.2f}s")
