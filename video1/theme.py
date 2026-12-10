"""theme.py - EVERY theme-specific word, name, colour and number of this video. Write a new one for every video.
The engine (render.py, engine.py, audio.py, make_thumbs.py, make_upload.py ...) reads only this file, monsters.py and the
script files. This video: "Chess, But My Pieces Are SPIDERS...".
Fixed internal kind names (do not rename): pup = pawn, prowler = knight, howler = bishop, brute = rook, alpha = queen,
silver = Stockfish's pawns in the final battle. Stages: 1 pawns, 2 knights, 3 bishops, 4 rooks, 5 queen, 6 all + weakness.
Colours are 0xAARRGGBB. Texts drawn on screen are UPPER CASE where the examples are; keep them short (they are auto-shrunk).
python check.py tells you if a key is missing."""

# ---------------------------------------------------------------- the video
TITLE = 'Chess, But My Pieces Are SPIDERS...'
TOPIC = 'the attic'                          # used inside sentences ("monsters from ...")
ARMY = 'SPIDER ARMY'                         # the whole army, big titles
ARMY_WORD = 'SPIDERS'                        # plural word: THE SPIDERS, SPIDERS LOST, NEW SPIDERS
ONE = 'SPIDER'                               # singular: WHICH SPIDER WAS BEST?

# ---------------------------------------------------------------- the 5 monsters (key = stage)
NAMES = {1: 'JUMPING SPIDERS', 2: 'TRAPDOOR SPIDERS', 3: 'BLACK WIDOWS', 4: 'TARANTULAS', 5: 'GOLIATH QUEEN', 6: 'SPIDER ARMY'}
SHORT = {1: 'JUMPERS', 2: 'TRAPDOORS', 3: 'WIDOWS', 4: 'TARANTULAS', 5: 'GOLIATH'}
THE = {1: 'THE JUMPING SPIDERS', 2: 'THE TRAPDOOR SPIDERS', 3: 'THE BLACK WIDOWS', 4: 'THE TARANTULAS', 5: 'THE GOLIATH QUEEN',
       6: 'THE SPIDER ARMY'}
SINGLE = {1: 'JUMPING SPIDERS', 2: 'THE TRAPDOOR SPIDER', 3: 'THE BLACK WIDOW', 4: 'THE TARANTULA', 5: 'THE GOLIATH QUEEN'}
POWER = {1: 'POUNCE', 2: 'AMBUSH', 3: 'WEB TRAP', 4: 'STAMPEDE', 5: 'VENOM'}
RULE = {1: 'pounces 1-2 squares, any direction', 2: 'up to 3 knight bites in a row', 3: 'webs the first enemy on each diagonal',
        4: 'stampedes over everything in a line', 5: 'one bite = it joins my side', 6: ''}
# the stage cards show a real fact behind each monster: (headline, line 1, line 2)
FACT_LABEL = 'SPIDER FACT: '
FACT = {1: ('HYDRAULIC LEGS', 'jumping spiders jump with', 'blood pressure, not muscles'),
        2: ('THE TRAPDOOR', 'it hides under a silk door', 'and grabs prey in a flash'),
        3: ('SPIDER SILK', 'is stronger than steel', 'of the same weight'),
        4: ('LONG LIFE', 'some female tarantulas', 'live more than 25 years'),
        5: ('GOLIATH BIRDEATER', 'the heaviest spider on Earth,', 'legs up to 30 cm across'),
        6: ('BUG SPRAY', 'the one thing', 'every spider fears')}
# words that pop up over the board when a power hits ({n} = bite number)
POP = dict(hunt='BITE {n}', freeze='WEBBED!', brave='WEB BROKEN!', turned='BITTEN!')
EATEN = 'EATEN'                              # side panel: Stockfish pieces this stage's monsters ate
TURNED = 'BITTEN TO MY SIDE'                 # side panel of stage 5: pieces the queen monster turned

# ---------------------------------------------------------------- the power turn (every 3rd move, from stage 5 every 2nd)
POWER_TURN = dict(
    name='FEEDING TIME',
    flash='FEEDING TIME!', flash2='FEEDING FRENZY!',
    meter='HUNGER', meter2='FEEDING FRENZY',
    now='FEEDING TIME NOW!', next='NEXT MOVE!', soon='IN {n} MOVES',
    icon='orb',
    rule_top='FEEDING TIME COMES', rule_big='EVERY 3RD MOVE', rule_rest='THE REST: NORMAL CHESS',
    rule_on='SPIDERS!', rule_off='normal chess',
    tint=0xFF12040A, tint_a=.55,
)

# ---------------------------------------------------------------- the final-battle weakness (Stockfish's 8 pawns)
WEAKNESS = dict(
    name='BUG SPRAY', pawns='SPRAY PAWNS', title='BUG SPRAY PAWNS!', burn='SPRAYED!',
    gets='STOCKFISH GETS...', panel='Stockfish\'s only weapon', panel2='all 8 pawns', left='{n} still on the board',
    col=0xFFB8F04A, col_light=0xFFE4FFB8,
)

# ---------------------------------------------------------------- colours
ACC = {1: 0xFF5FE0FF, 2: 0xFFFFB347, 3: 0xFFFF4A5A, 4: 0xFFFF8A3C, 5: 0xFFC77DFF, 6: 0xFFB8F04A}   # accent per stage
BGS = {1: (0xFF14283A, 0xFF04070E), 2: (0xFF2A2014, 0xFF0A0706), 3: (0xFF341018, 0xFF0C0406), 4: (0xFF2E1C12, 0xFF0A0605),
       5: (0xFF2A1440, 0xFF08040E), 6: (0xFF1E2A14, 0xFF060A04)}
GLOW, GLOW_L = 0xFFFF4D5E, 0xFFFFD2D6        # the power-turn glow (titles, meter, flashes) and its light version
TELL_EYES = (0xFFFF3B4A, 0xFFFF9AA2)         # the glowing eyes on "totally normal" pieces: (glow, iris)
PANEL = 0xFF4A2436                           # border colour of the side panels
GOO = (0xFF3A0E4A, 0xFF7A2A9A, 0xFFC07AE0)   # the venom goo of the scene wipes and the top band (dark, mid, light)
PARTICLES = {1: 'dust', 2: 'dust', 3: 'dust', 4: 'dust', 5: 'embers', 6: 'embers'}

# the sky of the intro, stage cards and outro (2D, drawn by render.night_sky)
SKY = dict(
    stars=110,
    orb='crater', orb_col=0xFFFFF3D0, orb_glow=0xFFFFE9A8, orb_rim=0xFFFFF7DC,
    land='trees', land_col=0xFF0C0E10, land_rim=0xFF5A5A70,
    dark=0xFF2A0610,
)

# ---------------------------------------------------------------- people
HOST = dict(name='DR. PAWN', line='hiding downstairs', image='host')

# ---------------------------------------------------------------- intro (2D, scene 'intro'; see README_ENGINE.md for the markers)
INTRO = dict(
    hook0='NOBODY GOES UP THERE',
    hook='THE ATTIC',
    normal='A CHESSBOARD?!',
    eyes='EIGHT EYES OPENED',
    big='SOMETHING BIG',
    transform='I KEPT THEM ALL',
    army='SPIDERS!',
    powers={1: ('POUNCE!',), 2: ('3 BITES, 1 TURN!',), 3: ('WEB TRAP!', "CAN'T MOVE!"), 4: ('STAMPEDE!',),
            5: ('BITTEN!', 'NOW IT FIGHTS FOR ME!')},
    sf='STOCKFISH 18',
    err=('stockfish.exe', 'Scanning the board', 'Error: piece has 8 legs.', 'Reason: saw THE GOLIATH QUEEN', ('OK', 'SCREAM')),
    question=('CAN SPIDERS', 'BEAT STOCKFISH 18?'),
    twist=('BUT IN THE FINAL BATTLE...', 'STOCKFISH BRINGS BUG SPRAY!'),
)

# ---------------------------------------------------------------- texts of the other scenes
TEXT = dict(
    # rules
    we_see='WE SEE', we_see_big='SPIDERS', sf_sees='STOCKFISH SEES', scan='SPIDERS FOUND: 0', scan2='NORMAL PAWN. 100% SAFE.',
    just='JUST A PAWN', stages='5 STAGES', first='FIRST', last='LAST', final='THE FINAL BATTLE', all='ALL 5 AT ONCE',
    each='EVERY STAGE, I GET...', king='MY KING', pawns='MY PAWNS', newest='NEW SPIDERS',
    # mission report after every game
    report='MISSION REPORT', ate='MY SPIDERS ATE', sf_lost='STOCKFISH LOST', lost='SPIDERS LOST', none_lost='NONE! {who} SURVIVED',
    every_one='EVERY ONE', nothing='NOTHING...',
    # side panel, final battle
    the_army='THE SPIDERS', we_lost='WE LOST', gone='ENEMIES GONE',
    # outro / CTA
    won='WE BEAT STOCKFISH 18!', best='WHICH SPIDER WAS BEST?', subscribe='SUBSCRIBE', subscribed='SUBSCRIBED',
)

# ---------------------------------------------------------------- game rules that differ per theme
RULESET = dict(jump_any_direction=True)      # jumping spiders pounce 1-2 squares in any direction

# ---------------------------------------------------------------- the voice (alignment hint for the speech recogniser)
WHISPER_PROMPT = ('A chess video about spiders. Jumping spiders, trapdoor spiders, black widows, tarantulas, the Goliath Queen, '
                  'feeding time, bug spray, Stockfish, pawn, knight, bishop, rook, queen, king.')

# ---------------------------------------------------------------- upload pack (make_upload.py) - no links, no channel names
UPLOAD = dict(
    titles=['Chess, But My Pieces Are SPIDERS...',
            'I Found a Chessboard Full of Spiders in the Attic...',
            'Can SPIDERS Beat Stockfish 18?'],
    hook="Chess, but my pieces are SPIDERS! \U0001F577️ Every third move it is FEEDING TIME, and my pieces wake up as spiders "
         "with real powers. Can jumping spiders, trapdoor spiders, black widows, tarantulas and the Goliath Queen beat "
         "Stockfish 18, one of the strongest chess engines in the world?",
    story="Nobody goes up to the attic. I did, and under the cobwebs I found an old chessboard... and eight little eyes opened. "
          "Stockfish can't see spiders. On its screen, this is just a normal game of chess... until a little pawn pounces on its "
          "queen. \U0001F631",
    stakes="Each stage unlocks a new spider. From stage 5, feeding time comes every other move: FEEDING FRENZY. And in the final "
           "battle, every spider fights at once, but all of Stockfish's pawns are loaded with BUG SPRAY. Who wins?",
    army_head='\U0001F577️ THE SPIDER ARMY',
    lines={1: ('\U0001F998', 'Jumping spiders (pawns)', 'POUNCE, 1 or 2 squares in any direction, over anything'),
           2: ('\U0001F6AA', 'Trapdoor spiders (knights)', 'AMBUSH, up to three bites in one turn'),
           3: ('\U0001F578️', 'Black widows (bishops)', "WEB TRAP, enemies on its diagonals can't move for two moves"),
           4: ('\U0001F43E', 'Tarantulas (rooks)', 'STAMPEDE down a line, eating everything in the way'),
           5: ('\U0001F451', 'The Goliath Queen (queen)', 'one VENOM bite, and the piece fights for me'),
           6: ('\U0001F9F4', "Stockfish's bug spray pawns", 'use a power on one, and the spider is sprayed')},
    question='Which spider was the best? And what should my pieces turn into next?',
    chapters={'intro': 'I found a chessboard full of spiders', 'rules': 'The rules: every 3rd move is feeding time',
              1: 'The jumping spiders', 2: 'The trapdoor spiders', 3: 'The black widows', 4: 'The tarantulas',
              5: 'The Goliath Queen (and the feeding frenzy)', 6: 'FINAL BATTLE: spiders vs bug spray', 'outro': 'Which spider was best?'},
    tags=['chess but my pieces are', 'chess but', 'chess but my pieces are spiders', 'spiders', 'spider chess', 'chess monsters',
          'monster chess', 'modded chess', 'chess with powers', 'chess vs stockfish', 'can stockfish be beaten', 'stockfish 18',
          'stockfish', 'chess army', 'chess variants', 'funny chess', 'chess animation', 'chess challenge', 'tarantula', 'chess'],
    hashtags='#chess #stockfish #spiders',
    emoji='\U0001F577️',
)
END_QUESTION = 'Which spider was the best?'      # end screen / pinned comment question

# ---------------------------------------------------------------- thumbnails (make_thumbs.py + AI image prompts)
THUMB = dict(
    accent=0xFFFF3B4A,
    monster='a chalk-white hairy tarantula-like spider monster with a big round fuzzy body, eight thick bent hairy legs with '
            'dark tips, a cluster of eight glowing red eyes (two huge ones in front), and huge curved white fangs (chelicerae) '
            'around a wide open dark red mouth',
    accent_word='red',
    extra='a few torn cobwebs hanging in the top corners',
)
