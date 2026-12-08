# Channel settings for Blockverse Shorts (`/blockverse-shorts:make`)

These override the skill's defaults for voice and music. Follow them in every Short.

## Voice = AKG (ai33.pro clone `clone_2746410`)
- `blockverse.json` → `voice.engine` = `ai33`, `voice.voice` = `clone_2746410`. The engine's voice.py has no ai33 mode, so at **Step 3**
  run `python tools/ai33_voice.py "<P>" --ws "<WS>"` instead of voice.py. It records script.txt with ai33 (chunks, 0.35 s gaps)
  and then runs the engine's `voice.py --engine import` (same checks: 95-125 s, script match ≥ 97%). A glitch → delete that chunk in
  `P/voice/ai33_chunks/cNN.mp3` and run it again (finished chunks are reused).
- Never use edge / ElevenLabs / any other voice unless the user asks. Never send emotion tags like [excited] to a clone (it reads them out).
- Key: in the cloud the network proxy injects the saved ai33 key (hosts api.ai33.pro + cdn.ai33.pro). On a laptop put it in
  `<WS>/.blockverse/ai33_key.txt` (gitignored). Never print it or commit it.

## Background music = `assets/bg_music.mp3` (the channel's own track)
- At **Step 6**, after `audio.py "<P>"` and before `compose.py "<P>"`, run `python tools/bg_music.py "<P>" --ws "<WS>"`.
  It replaces the code-made music with this track (looped, -16 LUFS, fade in/out). compose.py ducks it under the voice; SFX stay.
- The `music` moods in story.json then do nothing; still fill `sfx`.

## Cloud sessions
- The environment's setup script runs `tools/cloud_setup.sh` (Blender 4.2 as the `bpy` module behind a `blender` wrapper, CPU/EEVEE,
  plus Python deps with `av<16` for faster-whisper). If `blender` is missing, run `bash tools/cloud_setup.sh` once.
- No GPU here: renders are slow (CPU). ai33_voice.py uses the small.en Whisper model on CPU and checks every ai33 chunk by ear.

## Final speed + music mix (matches the user's reference Short: ~217 words/min, music ~3 dB under the voice)
- Voice is recorded at ai33 speed 1.2 (`voice.speed`; ElevenLabs-based voices top out at 1.2).
- After `compose.py "<P>"`, run `python tools/speedup.py "<P>" --ws "<WS>"` (defaults: speed 1.04, music 1.45, light duck 1.5,
  -9 LUFS). The upload files are `P/out/<slug>_fast.mp4` and `<slug>_fast_phone.mp4`. Send the `_fast_phone` copy.
- For a video whose voice was recorded at speed 1.0 use `--speed 1.25`.

## Usage rule (user's standing instruction)
- Blender does all the video work (build, render, frames). Use Claude only for what it is best at: the script/story, shots.py staging,
  fixing check.py blocking shots, the upload text.
- No QA / story-critic agents, no extra subagents. Do a quick self-check of a few sheets instead. Keep Claude usage low (≤ 25%).
- While a render runs, only check in rarely (2-hour background watcher) and reply in 1-2 lines.
