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
