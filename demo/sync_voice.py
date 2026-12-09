"""Fit a new narration onto the animation timeline (words_river.json), sentence by sentence.
python3 sync_voice.py RAW_AUDIO RAW_WORDS_JSON  -> voice.wav + words.json"""
import json, subprocess, sys
raw, rw = sys.argv[1], sys.argv[2]
old = json.load(open('words_river.json')); new = json.load(open(rw))
assert len(old) == len(new), (len(old), len(new))
def sents(w):
    out, st = [], 0
    for i, x in enumerate(w):
        if x['w'].endswith('.'): out.append((st, i)); st = i + 1
    return out
S = sents(old); assert S == sents(new)
filt, labels, words = [], [], []
for k, (a, b) in enumerate(S):
    ns, ne = new[a]['s'] - 0.06, new[b]['e'] + 0.12
    os_, oe = old[a]['s'] - 0.06, old[b]['e'] + 0.12
    tempo = (ne - ns) / (oe - os_); print('sentence', k, 'tempo', round(tempo, 3))
    filt.append(f"[0:a]atrim={ns:.3f}:{ne:.3f},asetpts=PTS-STARTPTS,atempo={tempo:.4f},afade=t=in:d=0.03,adelay={int(os_*1000)}:all=1[s{k}]")
    labels.append(f"[s{k}]")
    for i in range(a, b + 1):
        words.append({'w': new[i]['w'], 's': round(os_ + (new[i]['s'] - ns) / tempo, 3), 'e': round(os_ + (new[i]['e'] - ns) / tempo, 3)})
fc = ';'.join(filt) + ';' + ''.join(labels) + f"amix=inputs={len(S)}:normalize=0[out]"
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', raw, '-filter_complex', fc, '-map', '[out]', '-ar', '44100', '-ac', '1', 'voice.wav'], check=True)
json.dump(words, open('words.json', 'w'))
