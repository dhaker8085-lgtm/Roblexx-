"""Redo P/voice/vo.words.json + lines.json when voice.py's Whisper skipped parts (empty start times).
python tools/realign.py <P>   (transcribes vo.wav without a prompt, maps script words onto recognised words)"""
import sys, os, json, re, difflib
from faster_whisper import WhisperModel
P = sys.argv[1]; V = os.path.join(P, "voice")
lines = [l.strip() for l in open(os.path.join(P, "script.txt")) if l.strip()]
m = WhisperModel("small.en", device="cpu", compute_type="int8")
segs, _ = m.transcribe(os.path.join(V, "vo.wav"), language="en", word_timestamps=True)
segs = list(segs)
json.dump([{"start": s.start, "end": s.end, "text": s.text.strip(),
            "words": [{"w": w.word.strip(), "s": round(w.start, 2), "e": round(w.end, 2)} for w in s.words]} for s in segs],
          open(os.path.join(V, "vo.words.json"), "w"), indent=1)
rec = [w for s in segs for w in s.words]
norm = lambda x: re.sub(r"[^a-z0-9]", "", x.lower())
sw = [(i, norm(w)) for i, l in enumerate(lines) for w in l.split()]
sm = difflib.SequenceMatcher(None, [w for _, w in sw], [norm(w.word) for w in rec], autojunk=False)
idx = {}
for a, b, n in sm.get_matching_blocks():
    for k in range(n): idx[a + k] = b + k
out, k0 = [], 0
for li, l in enumerate(lines):
    ks = [k for k, (i, _) in enumerate(sw) if i == li]
    hit = [idx[k] for k in ks if k in idx]
    st = rec[hit[0]].start if hit else (out[-1]["end"] if out else 0.0)
    en = rec[hit[-1]].end if hit else st
    out.append({"line": li + 1, "text": l, "start": round(st if li else 0.0, 2), "end": round(en, 2)})
json.dump(out, open(os.path.join(V, "lines.json"), "w"), indent=1)
print("match", round(sm.ratio() * 100, 1), "%"); print([o["start"] for o in out])
