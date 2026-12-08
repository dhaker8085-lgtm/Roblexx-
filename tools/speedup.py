"""Faster, punchier copy of a finished Short: whole video + voice + sfx sped up, louder background music.
python tools/speedup.py <P> [--ws WS] [--speed 1.12] [--music 0.7]
Reads P/out/<slug>.mp4 (captions already burned in), P/voice/vo.wav, P/audio/sfx.wav and blockverse.json -> bg_music.
Writes P/out/<slug>_fast.mp4 + <slug>_fast_phone.mp4. Music is NOT sped up (same tune), only looped and ducked lightly."""
import argparse, json, os, subprocess
ap = argparse.ArgumentParser(); ap.add_argument("P"); ap.add_argument("--ws", default=".")
ap.add_argument("--speed", type=float, default=1.04); ap.add_argument("--music", type=float, default=1.45); ap.add_argument("--duck", type=float, default=1.5); ap.add_argument("--lufs", type=float, default=-9)
a = ap.parse_args(); P = os.path.abspath(a.P); slug = os.path.basename(P.rstrip("/"))
cfg = json.load(open(os.path.join(a.ws, "blockverse.json")))
bg = os.path.join(a.ws, cfg.get("bg_music", "assets/bg_music.mp3"))
src = os.path.join(P, "out", f"{slug}.mp4")
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src])) / a.speed
s = a.speed
out = os.path.join(P, "out", f"{slug}_fast.mp4")
af = (f"[1:a]aresample=48000,pan=stereo|c0=c0|c1=c0,atempo={s},asplit=2[vo][sc];"
      f"[3:a]aresample=48000,loudnorm=I=-16,volume={a.music},afade=t=in:d=0.8,afade=t=out:st={dur - 2:.2f}:d=2[mu];"
      f"[mu][sc]sidechaincompress=threshold=0.05:ratio={a.duck}:attack=20:release=300[mud];"
      f"[2:a]atempo={s},volume=0.55[fx];[vo][mud][fx]amix=inputs=3:normalize=0:duration=first,"
      f"alimiter=limit=0.95,loudnorm=I={a.lufs}:TP=-1.0:LRA=11[a]")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-i", os.path.join(P, "voice", "vo.wav"),
                "-i", os.path.join(P, "audio", "sfx.wav"), "-stream_loop", "-1", "-i", bg,
                "-filter_complex", f"[0:v]setpts=PTS/{s},fps=30[v];" + af, "-map", "[v]", "-map", "[a]",
                "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-c:a", "aac", "-b:a", "256k",
                "-t", f"{dur:.3f}", "-movflags", "+faststart", out], check=True)
phone = out.replace(".mp4", "_phone.mp4")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", out, "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                "-maxrate", "10M", "-bufsize", "20M", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", phone], check=True)
print("FAST OK", out, phone, f"{dur:.1f}s")
