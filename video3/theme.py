"""theme.py - EVERY theme-specific word, name, colour and number of this video. Write a new one for every video.
The engine (render.py, engine.py, audio.py, make_thumbs.py, make_upload.py ...) reads only this file, monsters.py and the
script files. Shipped example: "Chess, But My Pieces Are From THE DARK SIDE OF THE MOON".
Fixed internal kind names (do not rename): pup = pawn, prowler = knight, howler = bishop, brute = rook, alpha = queen,
silver = Stockfish's pawns in the final battle. Stages: 1 pawns, 2 knights, 3 bishops, 4 rooks, 5 queen, 6 all + weakness.
Colours are 0xAARRGGBB. Texts drawn on screen are UPPER CASE where the examples are; keep them short (they are auto-shrunk).
python check.py tells you if a key is missing."""

# ---------------------------------------------------------------- the video
TITLE = 'Chess, But My Pieces Are From THE DARK SIDE OF THE MOON'    # main title (titles of the upload pack: UPLOAD below)
TOPIC = 'the dark side of the Moon'          # used inside sentences ("monsters from ...")
ARMY = 'MOON MONSTERS'                       # the whole army, big titles
ARMY_WORD = 'MONSTERS'                       # plural word: THE MONSTERS, MONSTERS LOST, NEW MONSTERS
ONE = 'MONSTER'                              # singular: WHICH MONSTER WAS BEST?

# ---------------------------------------------------------------- the 5 monsters (key = stage)
NAMES = {1: 'CRATER CRAWLERS', 2: 'MOON WORMS', 3: 'SHADOW WALKERS', 4: 'ROCK GOLEMS', 5: 'ECLIPSE', 6: 'MOON MONSTER ARMY'}
SHORT = {1: 'CRAWLERS', 2: 'WORMS', 3: 'SHADOWS', 4: 'GOLEMS', 5: 'ECLIPSE'}          # side panel, outro cards
THE = {1: 'THE CRATER CRAWLERS', 2: 'THE MOON WORMS', 3: 'THE SHADOW WALKERS', 4: 'THE ROCK GOLEMS', 5: 'THE ECLIPSE', 6: 'THE MOON MONSTER ARMY'}
SINGLE = {1: 'CRATER CRAWLERS', 2: 'THE MOON WORM', 3: 'THE SHADOW WALKER', 4: 'THE ROCK GOLEM', 5: 'THE ECLIPSE'}  # intro name banners
POWER = {1: 'MOON JUMP', 2: 'TUNNEL', 3: 'SHADOW GRIP', 4: 'ROLL', 5: 'SWALLOW'}
RULE = {1: 'jumps 1-2 squares, any direction', 2: 'up to 3 knight bites in a row', 3: 'grabs the shadows on its diagonals',
        4: 'rolls over everything in a line', 5: 'swallows = it joins my side', 6: ''}
# the stage cards show a real fact behind each monster: (headline, line 1, line 2)
FACT_LABEL = 'MOON FACT: '
FACT = {1: ('LOW GRAVITY', 'Moon gravity is only about', "1/6 of Earth's"), 2: ('THE FAR SIDE', 'has far more craters and', 'almost no dark plains'),
        3: ('MOON SHADOWS', 'almost no air, so shadows', 'are much darker than on Earth'), 4: ('LUNA 3, 1959', 'took the first photos', 'of the far side'),
        5: ('"DARK" SIDE?', 'it gets as much sunlight', 'as our side. we never see it.'), 6: ('SUNLIGHT', 'the one thing', 'moon monsters fear')}
# words that pop up over the board when a power hits ({n} = bite number)
POP = dict(hunt='BITE {n}', freeze='FROZEN!', brave='GRIP BROKEN!', turned='SWALLOWED!')
EATEN = 'EATEN'                              # side panel: Stockfish pieces this stage's monsters ate
TURNED = 'SWALLOWED TO MY SIDE'              # side panel of stage 5: pieces the queen monster turned

# ---------------------------------------------------------------- the power turn (every 3rd move, from stage 5 every 2nd)
POWER_TURN = dict(
    name='LIGHTS OUT',                       # what it is called
    flash='LIGHTS OUT!', flash2='TOTAL DARKNESS!',      # big word over the board when it starts (normal / every-other-move)
    meter='DARKNESS', meter2='TOTAL DARKNESS',          # label over the countdown icons in the right panel
    now='LIGHTS OUT NOW!', next='NEXT MOVE!', soon='IN {n} MOVES',
    icon='eclipse',                          # countdown icon: 'eclipse' (bright disc goes dark), 'phase' (a moon fills up),
                                             #   'storm' (lightning bolt lights up), 'orb' (ring fills with the glow colour)
    rule_top='THE LIGHTS GO OUT ON', rule_big='EVERY 3RD MOVE', rule_rest='THE REST: NORMAL CHESS',
    rule_on='MONSTERS!', rule_off='normal chess',
    tint=0xFF07051A, tint_a=.58,             # the board darkens with this colour during the power turn
)

# ---------------------------------------------------------------- the final-battle weakness (Stockfish's 8 pawns)
WEAKNESS = dict(
    name='SUNLIGHT', pawns='SUN PAWNS', title='SUN PAWNS!', burn='SUNBURN!',
    gets='STOCKFISH GETS...', panel='Stockfish\'s only weapon', panel2='all 8 pawns', left='{n} still on the board',
    col=0xFFFFC93C, col_light=0xFFFFE6A0,    # its colour (titles, glow) and a light version (small text)
)

# ---------------------------------------------------------------- colours
ACC = {1: 0xFF6FE8FF, 2: 0xFFB6F05A, 3: 0xFFB48CFF, 4: 0xFFFFA040, 5: 0xFFFF6AD5, 6: 0xFFFFC93C}   # accent per stage
BGS = {1: (0xFF14283C, 0xFF04070E), 2: (0xFF1A2A16, 0xFF05080A), 3: (0xFF22163C, 0xFF06040E), 4: (0xFF2C2016, 0xFF0A0706),
       5: (0xFF341030, 0xFF0C040C), 6: (0xFF262040, 0xFF08060E)}                                # backdrop (centre, edge)
GLOW, GLOW_L = 0xFFC9B8FF, 0xFFEDE6FF        # the power-turn glow (titles, meter, flashes) and its light version
TELL_EYES = (0xFF7FF4FF, 0xFF9CF6FF)         # the glowing eyes on "totally normal" pieces: (glow, iris)
PANEL = 0xFF3A2E5E                           # border colour of the side panels
GOO = (0xFF8A4A08, 0xFFE89A1A, 0xFFFFD060)   # the goo of the scene wipes and the top band (dark, mid, light)
PARTICLES = 'dust'                           # backdrop particles: 'dust' 'leaves' 'embers' 'snow' 'bubbles' 'sparks' (or {stage: style})

# the sky of the intro, stage cards and outro (2D, drawn by render.night_sky)
SKY = dict(
    stars=130,
    orb='planet',                            # 'crater' (pale cratered disc), 'planet' (with continents), 'sun', 'ringed', 'none'
    orb_col=0xFF2C6FD0, orb_glow=0xFF4A8CFF, orb_rim=0xFF9CC8FF,
    land='craters',                          # horizon: 'craters' 'hills' 'trees' (pines) 'city' 'spikes' 'dunes' 'none'
    land_col=0xFF15161F, land_rim=0xFF8A90A0,
    dark=0xFF0A0614,                         # the sky tint when the power turn is extra strong (total darkness)
)

# ---------------------------------------------------------------- people
HOST = dict(name='DR. PAWN', line='back on Earth', image='host')    # bottom-right panel (art/cut/<image>.png)

# ---------------------------------------------------------------- intro (2D, scene 'intro'; see README_ENGINE.md for the markers)
INTRO = dict(
    hook0='NEVER SEEN FROM EARTH',           # at {k:hook0} (optional)
    hook='THE DARK SIDE',                    # at {k:hook}  big title over the rumbling chess box (optional)
    normal='A CHESSBOARD?!',                 # at {k:normal} the box opens: 5 normal pieces
    eyes='SOMETHING IS WATCHING',            # at {k:eyes}  their eyes light up
    big='SOMETHING BIG',                     # at {k:big}   giant eyes in the dark (optional)
    transform='I GRABBED THEM ALL',          # at {k:transform} (optional)
    army='MOON MONSTERS!',                   # at {k:change} they turn into the 5 monsters
    powers={1: ('MOON JUMP!',), 2: ('3 BITES, 1 TURN!',), 3: ('SHADOW GRIP!', "CAN'T MOVE!"), 4: ('ROLL!',),
            5: ('SWALLOWED!', 'NOW IT FIGHTS FOR ME!')},             # power words in the 5 monster shots
    sf='STOCKFISH 19',                       # at {k:sf} (optional gag)
    err=('stockfish.exe', 'Calling Houston', 'Houston, we have a problem.', 'Reason: saw THE ECLIPSE', ('OK', 'PANIC')),  # at {k:err}
    question=('CAN THE DARK SIDE OF THE MOON', 'BEAT STOCKFISH 19?'),   # at {k:so} / {k:beat}
    twist=('BUT IN THE FINAL BATTLE...', 'STOCKFISH BRINGS SUNLIGHT!'),  # at {k:but} / {k:silver}
)

# ---------------------------------------------------------------- texts of the other scenes
TEXT = dict(
    # rules
    we_see='WE SEE', we_see_big='MOON MONSTERS', sf_sees='STOCKFISH SEES', scan='MONSTERS FOUND: 0', scan2='NORMAL PAWN. 100% SAFE.',
    just='JUST A PAWN', stages='5 STAGES', first='FIRST', last='LAST', final='THE FINAL BATTLE', all='ALL 5 AT ONCE',
    each='EVERY STAGE, I GET...', king='MY KING', pawns='MY PAWNS', newest='NEW MONSTERS',
    # mission report after every game
    report='MISSION REPORT', ate='MY MONSTERS ATE', sf_lost='STOCKFISH LOST', lost='MONSTERS LOST', none_lost='NONE! {who} SURVIVED',
    every_one='EVERY ONE', nothing='NOTHING...',
    # side panel, final battle
    the_army='THE MONSTERS', we_lost='WE LOST', gone='ENEMIES GONE',
    # outro / CTA
    won='WE BEAT STOCKFISH 19!', best='WHICH MONSTER WAS BEST?', subscribe='SUBSCRIBE', subscribed='SUBSCRIBED',
)

# ---------------------------------------------------------------- game rules that differ per theme
RULESET = dict(jump_any_direction=True)      # pawn monster power: True = 1-2 squares in any direction, False = only forward

# ---------------------------------------------------------------- the voice (alignment hint for the speech recogniser)
WHISPER_PROMPT = ('A chess video about monsters from the dark side of the Moon. Crater crawlers, moon worms, shadow walkers, '
                  'rock golems, the Eclipse, sunlight, Stockfish, pawn, knight, bishop, rook, queen, king.')

# ---------------------------------------------------------------- upload pack (make_upload.py) - no links, no channel names
UPLOAD = dict(
    titles=['Chess, But My Pieces Are From THE DARK SIDE OF THE MOON...',
            'I Found a Chessboard on the Dark Side of the Moon...',
            'Can DARK SIDE OF THE MOON Monsters Beat Stockfish 19?'],
    hook="Chess, but my pieces are monsters from the DARK SIDE OF THE MOON! \U0001F311 Every third move the lights go out, and my "
         "pieces wake up as moon monsters with real powers. Can crater crawlers, moon worms, shadow walkers, rock golems and the "
         "Eclipse beat Stockfish 19, one of the strongest chess engines in the world?",
    story="There is a side of the Moon you can never see from Earth. I landed there, in a crater, and found a chessboard... and "
          "something was watching it. Stockfish can't see monsters. On its screen, this is just a normal game of chess... until a "
          "little pawn jumps onto its queen. \U0001F631",
    stakes="Each stage unlocks a new monster. From stage 5, the lights go out every other move: TOTAL DARKNESS. And in the final "
           "battle, every monster fights at once, but all of Stockfish's pawns are full of SUNLIGHT. Who wins?",
    army_head='\U0001F311 THE MOON MONSTERS',
    lines={1: ('\U0001F577', 'Crater crawlers (pawns)', 'MOON JUMP, 1 or 2 squares in any direction, over anything'),
           2: ('\U0001FAB1', 'Moon worms (knights)', 'TUNNEL, up to three bites in one turn'),
           3: ('\U0001F464', 'Shadow walkers (bishops)', "SHADOW GRIP, enemies on its diagonals can't move for two moves"),
           4: ('\U0001FAA8', 'Rock golems (rooks)', 'ROLL down a line, flattening everything in the way'),
           5: ('\U0001F318', 'The Eclipse (queen)', 'SWALLOW a piece, and it comes back out on my side'),
           6: ('☀️', "Stockfish's sun pawns", 'use a power on one, and the monster burns')},
    question='Which moon monster was the best? And what should my pieces turn into next?',
    chapters={'intro': 'I found a chessboard on the dark side of the Moon', 'rules': 'The rules: every 3rd move, the lights go out',
              1: 'The crater crawlers', 2: 'The moon worms', 3: 'The shadow walkers', 4: 'The rock golems',
              5: 'The Eclipse (and total darkness)', 6: 'FINAL BATTLE: moon monsters vs sunlight', 'outro': 'Which monster was best?'},
    tags=['chess but my pieces are', 'chess but', 'dark side of the moon', 'moon monsters', 'moon chess', 'chess monsters',
          'monster chess', 'modded chess', 'chess with powers', 'chess vs stockfish', 'can stockfish be beaten', 'stockfish 19',
          'stockfish', 'chess army', 'chess variants', 'funny chess', 'chess animation', 'chess challenge', 'eclipse', 'chess'],
    hashtags='#chess #stockfish #moon',
    emoji='\U0001F311',
)
END_QUESTION = 'Which moon monster was the best?'      # end screen / pinned comment question

# ---------------------------------------------------------------- thumbnails (make_thumbs.py + AI image prompts)
THUMB = dict(
    accent=0xFF7FF4FF,                       # the one glow colour (behind the monster, eyes)
    monster='a chalk-white moon-rock creature (a "crater crawler") with small craters on its round stone body, spindly legs '
            'with claws, two big glowing cyan eyes and a wide mouth full of sharp white fangs',
    accent_word='cyan',
    extra='a small blue Earth glowing in the top-right corner of the dark sky',
)
