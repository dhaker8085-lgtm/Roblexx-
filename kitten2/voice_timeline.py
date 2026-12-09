"""Fit each narration sentence to the reference video's sentence start times -> voice_t.wav, words_t.json"""
import json, re, subprocess, os
REF = [0.0, 4.4, 10.5, 12.5, 15.4, 21.0, 22.4, 25.9, 28.9, 32.8, 37.3, 39.1, 40.7, 44.7, 46.3, 50.0, 52.1, 54.7, 58.7, 60.9,
       62.9, 65.3, 67.8, 71.0, 73.3, 74.8, 75.8, 78.4, 80.5, 82.2, 87.9, 92.2, 96.3, 97.9, 98.9, 102.4, 105.8, 109.5, 110.7, 113.5,
       117.8, 121.5, 123.3, 125.9, 129.2, 131.6, 134.6, 135.9, 140.3, 145.4, 151.4, 154.2, 158.9, 160.9, 163.7, 167.3]
END = 168.2
raw = [w for w in json.load(open('words_raw.json'))[0]['words'] if w['type'] == 'word']
sents, cur = [], []
for w in raw:
    cur.append(w)
    if re.search(r'[.?!]$', w['text']) or w['text'] == 'open,':
        sents.append(cur); cur = []
if cur: sents.append(cur)
assert len(sents) == len(REF), (len(sents), len(REF))
words, parts, prev_end = [], [], 0.0
for i, s in enumerate(sents):
    a, b = s[0]['start'] - 0.03, s[-1]['end'] + 0.05
    d = b - a
    nxt = REF[i + 1] if i + 1 < len(REF) else END
    start = max(REF[i] + 0.1, prev_end + 0.06)
    slot = nxt + 0.1 - start - 0.08
    tempo = min(1.22, max(1.0, d / slot)) if slot > 0 else 1.22
    parts.append((a, b, tempo, start))
    for w in s:
        words.append(dict(w=w['text'], s=round(start + (w['start'] - a) / tempo, 3), e=round(start + (w['end'] - a) / tempo, 3), sent=i))
    prev_end = start + d / tempo
    print(i, f'{REF[i]:6.1f} -> {start:6.2f} tempo {tempo:.2f} end {prev_end:6.2f}')
dur = max(prev_end + 1.0, END)
fc, ins = [], []
for k, (a, b, tempo, st) in enumerate(parts):
    fc.append(f'[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,atempo={tempo:.3f},adelay={int(st * 1000)}|{int(st * 1000)}[p{k}]')
    ins.append(f'[p{k}]')
fc.append(''.join(ins) + f'amix=inputs={len(parts)}:normalize=0,apad,atrim=0:{dur:.2f}[o]')
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', 'voice.mp3', '-filter_complex', ';'.join(fc), '-map', '[o]', '-ar', '44100', 'voice_t.wav'], check=True)
json.dump(dict(words=words, duration=round(dur, 2)), open('words_t.json', 'w'))
print('dur', dur)
