# Chess Monster engine - one video folder

Every file has its exact usage at the top (read it when you use the file). This page is the map.

## Per-video files (write these for every new theme; nothing else needs editing)
| File | What |
|---|---|
| `theme.py` | Every theme word, name, colour and number: TITLE, monster names (NAMES/SHORT/THE/SINGLE), POWER names, RULE lines, FACT cards, POWER_TURN wording + icon, WEAKNESS, colours (ACC, BGS, SKY, PANEL, GOO, PARTICLES), INTRO texts, TEXT (on-screen words), WHISPER_PROMPT (word-alignment hint), UPLOAD (titles, description, tags, chapters), END_QUESTION, THUMB. Each key is explained in the file. Example: the template (moon monsters); second example `examples/theme_werewolf.py`. |
| `monsters.py` | The art. Interface at the top of the file: `KINDS`, `draw()`, `sprite()`, `TOPS`, `EYES`, `weye()`, `THUMB`, `thumb_setup()`. Helpers in `artkit.py`. `python monsters.py` → `tmp/monsters.png`. Second example `examples/monsters_werewolf.py`. |
| `script_a.py` | INTRO, RULES, CARDS, CARD1-6, POW1-6, DEMOS, CTA. |
| `script_b.py` | GAME1-4, REP1-4 (from `game/moves_1..4.txt`). |
| `script_c.py` | GAME5-6, REP5-6, OUTRO (from `game/moves_5..6.txt`). |
| `examples/` | The werewolf theme (theme, monsters, scripts) - a second complete example. |

Fixed internal kind names: pup = pawn monster, prowler = knight, howler = bishop, brute = rook, alpha = queen (boss), silver = Stockfish's pawns carrying the weakness in the final. Stages: 1 pawns, 2 knights, 3 bishops, 4 rooks, 5 queen, 6 everything + weakness. Story arc: lose 1-4, win 5-6.

## Engine files (do not edit per video)
`render.py` (all scenes; marker reference at its top), `engine.py` (board animation), `fx.py` (drawing helpers), `pieces.py` (normal chess pieces), `artkit.py` (monster drawing kit), `audio.py` (music + sfx synthesized, mix), `voice.py` (recording + word alignment with faster-whisper), `tts.py` (voice backend from WORKSPACE/.env: edge / elevenlabs / ai33), `finish.py` (mux + checks), `make_thumbs.py`, `make_upload.py`, `check.py`, `script.py` (joins the script parts), `game/rules.py` (the monster chess rules), `game/find.py`, `game/pick.py`, `game/search_all.py`, `game/test_rules.py`.

## Commands, in order (run inside the video folder)
| Step | Command | Time |
|---|---|---|
| Games (start first, background) | `python game/search_all.py 10 > logs/search.txt 2>&1` (minutes per stage; resumable) | ~1 h |
| Move lists for the script | `python game/pick.py N` → prints + `game/moves_N.txt` | seconds |
| Art preview | `python monsters.py` → `tmp/monsters.png` | seconds |
| Check | `python check.py` (`--art` also draws every monster) | seconds |
| Voice | `python voice.py record` → `voice/timeline.json`, `voice/voice_full.wav` | 5-20 min |
| Timing check | `python render.py check` | seconds |
| Preview sheets | `python render.py sheet qa/sheet1 [scene ids]` | 2-10 min |
| Single frames | `python render.py stills qa/st T1 T2 ...` | seconds |
| Full render (background) | `python render.py full` (`full resume` continues) → `out/silent.mp4` | 3-6x video length |
| Sound | `python audio.py` → `out/mix.wav` | 1-3 min |
| Final video | `python finish.py` → `deliver/<Title>.mp4` + checks | 1-2 min |
| Thumbnails | `python make_thumbs.py` → `deliver/thumbnail_1.jpg/.png`, `deliver/thumbnail_prompts.txt`, `qa/thumb_check.jpg` | 1 min |
| Upload pack | `python make_upload.py` → `deliver/SEO_PACK.txt`, `deliver/captions_en.srt`, `deliver/upload.json` | seconds |

Stockfish: env `STOCKFISH`, else `WORKSPACE/stockfish/**/stockfish*.exe` (the doctor downloads it there), else `stockfish` on PATH. `WORKERS` env = parallel processes for search and render.

## Script markers
The full list is at the top of `render.py` (pop-up words, Stockfish thoughts, camera, highlights, plan card, report stamps, colours, positions, and the named moments `{k:...}` every scene needs). Power-turn cue = `{pt}`; power cues = `{lunge}` `{hunt}` `{howl}` `{rampage}` `{bite}` `{burn}`; game steps = `{sN}` / `{sN!}`.
