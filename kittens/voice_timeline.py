"""Insert pauses between story beats -> voice.wav + words_t.json (final timeline)."""
import json, subprocess
w = json.load(open('words.json'))
sents, st = [], 0
for i, x in enumerate(w):
    if x['w'][-1] in '.?':
        sents.append((st, i)); st = i + 1
print(len(sents), 'sentences')
GAP = {4: .6, 7: 1.4, 8: 1.0, 9: 1.2, 11: .8, 12: 1.0, 15: .8, 16: .4, 17: 1.0, 20: 1.2, 21: .8, 24: 1.2, 26: 1.0,
       27: .6, 28: 1.0, 30: 1.4, 31: 1.0, 32: .4, 33: 1.4}
TAIL = 2.5
filt, labels, out = [], [], []
shift = 0.4
for k, (a, b) in enumerate(sents):
    shift += GAP.get(k, 0)
    s0 = w[a]['s'] - 0.08
    s1 = (w[b + 1]['s'] - 0.08) if b + 1 < len(w) else w[b]['e'] + 0.4
    filt.append(f"[0:a]atrim={s0:.3f}:{s1:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,adelay={int((s0 + shift) * 1000)}:all=1[s{k}]")
    labels.append(f"[s{k}]")
    for i in range(a, b + 1):
        out.append({'w': w[i]['w'], 's': round(w[i]['s'] + shift, 3), 'e': round(w[i]['e'] + shift, 3), 'sent': k})
fc = ';'.join(filt) + ';' + ''.join(labels) + f"amix=inputs={len(sents)}:normalize=0[out]"
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', 'voice.mp3', '-filter_complex', fc, '-map', '[out]', '-ar', '44100', '-ac', '1', 'voice_t.wav'], check=True)
total = out[-1]['e'] + TAIL
json.dump({'words': out, 'duration': round(total, 2)}, open('words_t.json', 'w'))
print('duration', round(total, 2))
for k, (a, b) in enumerate(sents):
    print(k, out[a]['s'], ' '.join(x['w'] for x in out[a:b + 1])[:70])
