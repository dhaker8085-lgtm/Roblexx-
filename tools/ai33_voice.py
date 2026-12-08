"""ai33.pro narration for Blockverse Shorts (the engine itself only knows edge / eleven / import).
python tools/ai33_voice.py <project> [--ws <WS>] [--voice <ai33 voice id>] [--speed 1.0]
            -> records P/script.txt with ai33.pro, joins the chunks, then runs engine voice.py --engine import
python tools/ai33_voice.py --test "<text>" --out <file.mp3> [--voice ...]
Key: AI33_KEY_FILE env var, else <WS>/.blockverse/ai33_key.txt; in a cloud session the network proxy injects the saved key.
Voice: --voice, else blockverse.json -> voice.voice."""
import os, sys, json, glob, argparse, subprocess, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ap = argparse.ArgumentParser()
ap.add_argument("project", nargs="?")
ap.add_argument("--ws", default=os.getcwd())
ap.add_argument("--voice"); ap.add_argument("--speed", type=float)
ap.add_argument("--test"); ap.add_argument("--out")
ap.add_argument("--max-chars", type=int, default=1200)
a = ap.parse_args()
WS = os.path.abspath(a.ws)
cfg = json.load(open(os.path.join(WS, "blockverse.json")))
voice = a.voice or cfg["voice"].get("voice")
a.speed = a.speed or float(cfg["voice"].get("speed", 1.0))
if not os.environ.get("AI33_KEY_FILE"):
    kf = os.path.join(WS, ".blockverse", "ai33_key.txt")
    if not os.path.exists(kf):  # cloud: the proxy injects the real key into the header
        os.makedirs(os.path.dirname(kf), exist_ok=True); open(kf, "w").write("proxy-injected")
    os.environ["AI33_KEY_FILE"] = kf
import ai33

def say(text, out):
    return ai33.wait(ai33.start(text, voice, a.speed), out)

if a.test:
    say(a.test, a.out); print("TEST OK", a.out); sys.exit()

P = os.path.abspath(a.project)
lines = [l.strip() for l in open(os.path.join(P, "script.txt"), encoding="utf8") if l.strip()]
chunks, cur = [], []
for l in lines:
    if cur and len(" ".join(cur + [l])) > a.max_chars:
        chunks.append(cur); cur = []
    cur.append(l)
if cur: chunks.append(cur)
td = os.path.join(P, "voice", "ai33_chunks"); os.makedirs(td, exist_ok=True)
# ai33 has once returned audio of a different text for a job, so every chunk is checked by ear (Whisper) and re-recorded if wrong
import re, difflib, shutil as _sh
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
from faster_whisper import WhisperModel
_m = WhisperModel("small.en", device="cpu", compute_type="int8") if not _sh.which("nvidia-smi") else WhisperModel("large-v3", device="cuda", compute_type="float16")
norm = lambda t: re.sub(r"[^a-z0-9' ]+", " ", t.lower()).split()
def match(f, text):
    segs, _ = _m.transcribe(f, language="en")
    return difflib.SequenceMatcher(None, norm(text), norm(" ".join(x.text for x in segs))).ratio()
parts = []
for i, c in enumerate(chunks):
    out = os.path.join(td, f"c{i:02d}.mp3"); text = "\n".join(c)
    for k in range(4):
        if not os.path.exists(out):
            print(f"chunk {i+1}/{len(chunks)}: {len(c)} lines" + (f" (retry {k})" if k else ""), flush=True)
            say(text, out)
        r = match(out, text)
        if r >= 0.9: break
        print(f"chunk {i+1}: audio does not match the script (match {r:.0%}) - recording again", flush=True)
        os.remove(out)
    else:
        sys.exit(f"chunk {i+1}: ai33 kept returning wrong audio")
    parts.append(out)
sil = os.path.join(td, "sil.wav")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", "0.35", sil], check=True)
lst = os.path.join(td, "list.txt")
with open(lst, "w") as f:
    for i, p in enumerate(parts):
        if i: f.write(f"file '{sil}'\n")
        f.write(f"file '{p}'\n")
joined = os.path.join(td, "joined.wav")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-ar", "44100", "-ac", "1", joined], check=True)
eng = glob.glob(os.path.expanduser("~/.claude/plugins/**/blockverse-shorts/skills/blockverse-shorts/engine/voice.py"), recursive=True)
eng = sorted(eng, key=os.path.getmtime)[-1]
cmd = [sys.executable, eng, P, "--engine", "import", "--file", joined]
import shutil
if not shutil.which("nvidia-smi"):  # no GPU: skip the 3 GB large-v3 download, use the CPU model
    cmd += ["--model", "small.en"]
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
sys.exit(subprocess.run(cmd).returncode)
