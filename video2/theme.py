"""theme.py - EVERY theme-specific word, name, colour and number of this video. Write a new one for every video.
The engine (render.py, engine.py, audio.py, make_thumbs.py, make_upload.py ...) reads only this file, monsters.py and the
script files. This video: "Chess, But My Pieces Are SHARKS...".
Fixed internal kind names (do not rename): pup = pawn, prowler = knight, howler = bishop, brute = rook, alpha = queen,
silver = Stockfish's pawns in the final battle. Stages: 1 pawns, 2 knights, 3 bishops, 4 rooks, 5 queen, 6 all + weakness.
Colours are 0xAARRGGBB. Texts drawn on screen are UPPER CASE where the examples are; keep them short (they are auto-shrunk).
python check.py tells you if a key is missing."""

# ---------------------------------------------------------------- the video
TITLE = 'Chess, But My Pieces Are SHARKS...'
TOPIC = 'the bottom of the ocean'            # used inside sentences ("monsters from ...")
ARMY = 'SHARK ARMY'                          # the whole army, big titles
ARMY_WORD = 'SHARKS'                         # plural word: THE SHARKS, SHARKS LOST, NEW SHARKS
ONE = 'SHARK'                                # singular: WHICH SHARK WAS BEST?
SF_NAME = 'STOCKFISH 18'                     # the engine name on the Stockfish panel

# ---------------------------------------------------------------- the 5 monsters (key = stage)
NAMES = {1: 'SPINNER SHARKS', 2: 'HAMMERHEADS', 3: 'GREAT WHITES', 4: 'TIGER SHARKS', 5: 'THE MEGALODON', 6: 'SHARK ARMY'}
SHORT = {1: 'SPINNERS', 2: 'HAMMERHEADS', 3: 'GREAT WHITES', 4: 'TIGERS', 5: 'MEGALODON'}
THE = {1: 'THE SPINNER SHARKS', 2: 'THE HAMMERHEADS', 3: 'THE GREAT WHITES', 4: 'THE TIGER SHARKS', 5: 'THE MEGALODON',
       6: 'THE SHARK ARMY'}
SINGLE = {1: 'SPINNER SHARKS', 2: 'THE HAMMERHEAD', 3: 'THE GREAT WHITE', 4: 'THE TIGER SHARK', 5: 'THE MEGALODON'}
POWER = {1: 'LEAP', 2: 'CHAIN STRIKE', 3: 'TERROR', 4: 'TORPEDO', 5: 'MEGA BITE'}
RULE = {1: 'leaps 1-2 squares, any direction', 2: 'up to 3 knight bites in a row', 3: 'freezes the first enemy on each diagonal',
        4: 'torpedoes through everything in a line', 5: 'one bite = it joins my side', 6: ''}
# the stage cards show a real fact behind each monster: (headline, line 1, line 2)
FACT_LABEL = 'SHARK FACT: '
FACT = {1: ('THE SPINNER', 'spinner sharks leap out of', 'the water and spin in the air'),
        2: ('WIDE HEAD', 'a hammerhead\'s wide head', 'lets it see almost all around'),
        3: ('SIXTH SENSE', 'great whites can feel the', 'tiny electric fields of prey'),
        4: ('EATS ANYTHING', 'tiger sharks have swallowed', 'tires and license plates'),
        5: ('MEGALODON', 'up to 18 m long, with teeth', 'bigger than your hand'),
        6: ('DRY LAND', 'the one place', 'no shark can follow')}
# words that pop up over the board when a power hits ({n} = bite number)
POP = dict(hunt='STRIKE {n}', freeze='FROZEN!', brave='ESCAPED!', turned='NOW A SHARK!')
EATEN = 'EATEN'                              # side panel: Stockfish pieces this stage's monsters ate
TURNED = 'BITTEN TO MY SIDE'                 # side panel of stage 5: pieces the queen monster turned

# ---------------------------------------------------------------- the power turn (every 3rd move, from stage 5 every 2nd)
POWER_TURN = dict(
    name='SHARK ATTACK',
    flash='SHARK ATTACK!', flash2='FEEDING FRENZY!',
    meter='BLOOD IN THE WATER', meter2='FEEDING FRENZY',
    now='SHARK ATTACK NOW!', next='NEXT MOVE!', soon='IN {n} MOVES',
    icon='orb',
    rule_top='SHARK ATTACK COMES', rule_big='EVERY 3RD MOVE', rule_rest='THE REST: NORMAL CHESS',
    rule_on='SHARKS!', rule_off='normal chess',
    tint=0xFF140408, tint_a=.55,
)

# ---------------------------------------------------------------- the final-battle weakness (Stockfish's 8 pawns)
WEAKNESS = dict(
    name='DRY LAND', pawns='SAND PAWNS', title='SAND PAWNS!', burn='BEACHED!',
    gets='STOCKFISH GETS...', panel='Stockfish\'s only weapon', panel2='all 8 pawns', left='{n} still on the board',
    col=0xFFF2C46A, col_light=0xFFFFE9B8,
)

# ---------------------------------------------------------------- colours
ACC = {1: 0xFF5FE0FF, 2: 0xFFFFB347, 3: 0xFFFF4A5A, 4: 0xFFFFD23C, 5: 0xFFC77DFF, 6: 0xFFF2C46A}   # accent per stage
BGS = {1: (0xFF0C2E44, 0xFF02080E), 2: (0xFF123040, 0xFF03090C), 3: (0xFF2A1420, 0xFF0A0408), 4: (0xFF243018, 0xFF070A05),
       5: (0xFF221846, 0xFF06040E), 6: (0xFF2E2A16, 0xFF0A0804)}
GLOW, GLOW_L = 0xFFFF4D5E, 0xFFFFD2D6        # the power-turn glow (titles, meter, flashes) and its light version
TELL_EYES = (0xFFFF3B4A, 0xFFFF9AA2)         # the glowing eyes on "totally normal" pieces: (glow, iris)
PANEL = 0xFF1E4260                           # border colour of the side panels
GOO = (0xFF04263C, 0xFF0E6488, 0xFF5CC8E8)   # the sea water of the scene wipes and the top band (dark, mid, light)
PARTICLES = 'bubbles'

# the sky of the intro, stage cards and outro (2D, drawn by render.night_sky)
SKY = dict(
    stars=70,
    orb='none', orb_col=0xFFFFF3D0, orb_glow=0xFFFFE9A8, orb_rim=0xFFFFF7DC,
    land='none', land_col=0xFF0C0E10, land_rim=0xFF5A5A70,
    dark=0xFF03182A,
)

# ---------------------------------------------------------------- people
HOST = dict(name='DR. PAWN', line='hiding on the boat', image='host')

# ---------------------------------------------------------------- intro (2D, scene 'intro'; see README_ENGINE.md for the markers)
INTRO = dict(
    hook0='A FISHING NET',
    hook='FROM THE OCEAN FLOOR',
    normal='A CHESSBOARD?!',
    eyes='A FIN CAME UP',
    big='A BIG ONE',
    transform='I KEPT THEM ALL',
    army='SHARKS!',
    powers={1: ('LEAP!',), 2: ('3 STRIKES, 1 TURN!',), 3: ('TERROR!', "CAN'T MOVE!"), 4: ('TORPEDO!',),
            5: ('BITTEN!', 'NOW IT FIGHTS FOR ME!')},
    sf='STOCKFISH 18',
    err=('stockfish.exe', 'Scanning the board', 'Error: piece has fins.', 'Reason: saw THE MEGALODON', ('OK', 'SWIM')),
    question=('CAN SHARKS', 'BEAT STOCKFISH 18?'),
    twist=('BUT IN THE FINAL BATTLE...', 'STOCKFISH BRINGS DRY LAND!'),
    # the threat file of the hook ({k:file}, rows at {k:f1}..{k:f5}, stamp at {k:classified}): header, 5 levels, stamp
    file=('SHARK THREAT FILE', ('LOW', 'MEDIUM', 'HIGH', 'SEVERE', 'EXTREME'), 'CLASSIFIED'),
)

# ---------------------------------------------------------------- texts of the other scenes
TEXT = dict(
    # rules
    we_see='WE SEE', we_see_big='SHARKS', sf_sees='STOCKFISH SEES', scan='SHARKS FOUND: 0', scan2='NORMAL PAWN. 100% SAFE.',
    just='JUST A PAWN', stages='5 STAGES', first='FIRST', last='LAST', final='THE FINAL BATTLE', all='ALL 5 AT ONCE',
    each='EVERY STAGE, I GET...', king='MY KING', pawns='MY PAWNS', newest='NEW SHARKS',
    # mission report after every game
    report='ATTACK REPORT', ate='MY SHARKS ATE', sf_lost='STOCKFISH LOST', lost='SHARKS LOST', none_lost='NONE! {who} SURVIVED',
    every_one='EVERY ONE', nothing='NOTHING...',
    # side panel, final battle
    the_army='THE SHARKS', we_lost='WE LOST', gone='ENEMIES GONE',
    # outro / CTA
    won='WE BEAT STOCKFISH 18!', best='WHICH SHARK WAS BEST?', subscribe='SUBSCRIBE', subscribed='SUBSCRIBED',
)

# ---------------------------------------------------------------- game rules that differ per theme
RULESET = dict(jump_any_direction=True)      # spinner sharks leap 1-2 squares in any direction

# ---------------------------------------------------------------- the voice (alignment hint for the speech recogniser)
WHISPER_PROMPT = ('A chess video about sharks. Spinner sharks, hammerheads, great whites, tiger sharks, the Megalodon, '
                  'shark attack, feeding frenzy, dry land, beached, Stockfish, pawn, knight, bishop, rook, queen, king.')

# ---------------------------------------------------------------- upload pack (make_upload.py) - no links, no channel names
UPLOAD = dict(
    titles=['Chess, But My Pieces Are SHARKS...',
            'I Found a Chessboard at the Bottom of the Ocean...',
            'Can SHARKS Beat Stockfish 18?'],
    hook="Can an army of sharks beat Stockfish 18, the strongest chess engine in the world? \U0001F988♟️",
    story="In this modded chess challenge, a fishing net pulled an old chessboard up from the bottom of the ocean, and my "
          "pieces turned into SHARKS. Every one of them has a superpower. I unlock one shark per round, and in the final round "
          "the whole shark army attacks Stockfish at once. Stockfish can't see any of their powers. It thinks it's playing a "
          "normal game of chess.",
    stakes="Leaps, chain strikes, terror, torpedoes, a Megalodon bite... is it enough to beat an engine that never makes a "
           "mistake? From stage 5 it's a FEEDING FRENZY, and in the final battle every one of Stockfish's pawns is standing on "
           "DRY LAND. Watch to the end to see who wins the war, and play the shark gambit with me. \U0001F608",
    army_head='\U0001F988 THE SHARK ARMY',
    lines={1: ('\U0001F300', 'Spinner sharks (pawns)', 'LEAP, 1 or 2 squares in any direction, over anything'),
           2: ('\U0001F528', 'Hammerheads (knights)', 'CHAIN STRIKE, up to three bites in one turn'),
           3: ('\U0001F440', 'Great whites (bishops)', "TERROR, enemies on its diagonals can't move for two moves"),
           4: ('\U0001F42F', 'Tiger sharks (rooks)', 'TORPEDO down a line, eating everything in the way'),
           5: ('\U0001F451', 'The Megalodon (queen)', 'one MEGA BITE, and the piece fights for me'),
           6: ('\U0001F3D6️', "Stockfish's sand pawns", 'eat one with a power, and the shark is beached')},
    question='Which shark was the strongest? Tell me in the comments! And what army should fight Stockfish next?',
    chapters={'intro': 'A chessboard from the bottom of the ocean', 'rules': 'The rules: every 3rd move is a shark attack',
              1: 'The spinner sharks', 2: 'The hammerheads', 3: 'The great whites', 4: 'The tiger sharks',
              5: 'The Megalodon (and the feeding frenzy)', 6: 'FINAL BATTLE: sharks vs dry land', 'outro': 'Which shark was best?'},
    tags=['sharks', 'stockfish', 'chess', 'shark gambit', 'chess but', 'army chess', 'chess memes',
          'chess but my pieces are', 'chess but my pieces are sharks', 'shark chess', 'megalodon', 'stockfish 18',
          'chess vs stockfish', 'modded chess', 'chess variants', 'great white shark', 'hammerhead', 'funny chess',
          'chess animation'],
    hashtags='#stockfish #chess #chessvariants',
    emoji='\U0001F988',
)
END_QUESTION = 'Which shark was the best?'       # end screen / pinned comment question

# ---------------------------------------------------------------- thumbnails (make_thumbs.py + AI image prompts)
THUMB = dict(
    accent=0xFFFF3B4A,
    monster='a chalk-white great white shark monster bursting forward with a pointed snout, a scarred white body, a tall '
            'jagged dorsal fin, small furious glowing red eyes and a huge wide-open jaw with rows of jagged white triangle teeth '
            'and a dark red mouth',
    accent_word='red',
    extra='a few splashes of sea water and small bubbles flying around',
)
