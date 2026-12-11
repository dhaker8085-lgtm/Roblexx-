"""theme.py - EVERY theme-specific word, name, colour and number of this video. Write a new one for every video.
The engine (render.py, engine.py, audio.py, make_thumbs.py, make_upload.py ...) reads only this file, monsters.py and the
script files. This video: "Chess, But My Pieces Are MUTANTS...".
Fixed internal kind names (do not rename): pup = pawn, prowler = knight, howler = bishop, brute = rook, alpha = queen,
silver = Stockfish's pawns in the final battle. Stages: 1 pawns, 2 knights, 3 bishops, 4 rooks, 5 queen, 6 all + weakness.
Colours are 0xAARRGGBB. Texts drawn on screen are UPPER CASE where the examples are; keep them short (they are auto-shrunk).
python check.py tells you if a key is missing."""

# ---------------------------------------------------------------- the video
TITLE = 'Chess, But My Pieces Are MUTANTS...'
TOPIC = 'a secret radiation lab'             # used inside sentences ("monsters from ...")
ARMY = 'MUTANT ARMY'                         # the whole army, big titles
ARMY_WORD = 'MUTANTS'                        # plural word: THE MUTANTS, MUTANTS LOST, NEW MUTANTS
ONE = 'MUTANT'                               # singular: WHICH MUTANT WAS BEST?
SF_NAME = 'STOCKFISH 18'                     # the engine name on the Stockfish panel

# ---------------------------------------------------------------- the 5 monsters (key = stage)
NAMES = {1: 'GLOWING RATS', 2: 'TWO-HEADED HOUNDS', 3: 'TOXIC PROPHETS', 4: 'MUTANT BRUTES', 5: 'RADIATION QUEEN', 6: 'MUTANT ARMY'}
SHORT = {1: 'RATS', 2: 'HOUNDS', 3: 'PROPHETS', 4: 'BRUTES', 5: 'THE QUEEN'}
THE = {1: 'THE GLOWING RATS', 2: 'THE TWO-HEADED HOUNDS', 3: 'THE TOXIC PROPHETS', 4: 'THE MUTANT BRUTES', 5: 'THE RADIATION QUEEN',
       6: 'THE MUTANT ARMY'}
SINGLE = {1: 'GLOWING RATS', 2: 'THE HOUND', 3: 'THE PROPHET', 4: 'THE BRUTE', 5: 'THE RADIATION QUEEN'}
POWER = {1: 'SCURRY', 2: 'DOUBLE BITE', 3: 'TOXIC CLOUD', 4: 'SMASH', 5: 'MUTATION'}
RULE = {1: 'scurries 1-2 squares, any direction', 2: 'up to 3 knight bites in a row', 3: 'poisons the first enemy on each diagonal',
        4: 'smashes through everything in a line', 5: 'one touch = it joins my side', 6: ''}
# the stage cards show a real fact behind each monster: (headline, line 1, line 2)
FACT_LABEL = 'LAB FACT: '
FACT = {1: ('RAT TEETH', "a rat's front teeth", 'never stop growing'),
        2: ('TWO HEADS', 'two-headed snakes are real', 'and are found in the wild'),
        3: ('TARDIGRADES', 'tiny tardigrades survive', 'radiation that kills humans'),
        4: ('CHERNOBYL', 'wolves now roam the', 'Chernobyl exclusion zone'),
        5: ('MARIE CURIE', 'her notebooks are still', 'radioactive today'),
        6: ('LEAD', 'thick lead blocks', 'radiation')}
# words that pop up over the board when a power hits ({n} = bite number)
POP = dict(hunt='BITE {n}', freeze='POISONED!', brave='ESCAPED!', turned='MUTATED!')
EATEN = 'EATEN'                              # side panel: Stockfish pieces this stage's monsters ate
TURNED = 'MUTATED TO MY SIDE'                # side panel of stage 5: pieces the queen monster turned

# ---------------------------------------------------------------- the power turn (every 3rd move, from stage 5 every 2nd)
POWER_TURN = dict(
    name='MELTDOWN',
    flash='MELTDOWN!', flash2='TOTAL MELTDOWN!',
    meter='RADIATION LEVEL', meter2='TOTAL MELTDOWN',
    now='MELTDOWN NOW!', next='NEXT MOVE!', soon='IN {n} MOVES',
    icon='orb',
    rule_top='A MELTDOWN COMES', rule_big='EVERY 3RD MOVE', rule_rest='THE REST: NORMAL CHESS',
    rule_on='MELTDOWN!', rule_off='normal chess',
    tint=0xFF061404, tint_a=.55,
)

# ---------------------------------------------------------------- the final-battle weakness (Stockfish's 8 pawns)
WEAKNESS = dict(
    name='LEAD SHIELDING', pawns='LEAD PAWNS', title='LEAD PAWNS!', burn='SHUT DOWN!',
    gets='STOCKFISH GETS...', panel='Stockfish\'s only weapon', panel2='all 8 pawns', left='{n} still on the board',
    col=0xFF9AA6B8, col_light=0xFFDDE4EE,
)

# ---------------------------------------------------------------- colours
ACC = {1: 0xFF7CFF5A, 2: 0xFFFFB347, 3: 0xFFD4FF3A, 4: 0xFF3AF0C8, 5: 0xFFC77DFF, 6: 0xFF9AA6B8}   # accent per stage
BGS = {1: (0xFF10301A, 0xFF030A05), 2: (0xFF302012, 0xFF0A0603), 3: (0xFF263010, 0xFF080A03), 4: (0xFF0E302A, 0xFF030A08),
       5: (0xFF241646, 0xFF06040E), 6: (0xFF20262E, 0xFF06080A)}
GLOW, GLOW_L = 0xFF7CFF3A, 0xFFDDFFC8        # the power-turn glow (titles, meter, flashes) and its light version
TELL_EYES = (0xFF7CFF3A, 0xFFDDFFC8)         # the glowing eyes on "totally normal" pieces: (glow, iris)
PANEL = 0xFF2A4A2E                           # border colour of the side panels
GOO = (0xFF0B2A0A, 0xFF2E9A22, 0xFF9CFF6A)   # the toxic goo of the scene wipes and the top band (dark, mid, light)
PARTICLES = 'embers'

# the sky of the intro, stage cards and outro (2D, drawn by render.night_sky)
SKY = dict(
    stars=0,
    orb='none', orb_col=0xFFFFF3D0, orb_glow=0xFFFFE9A8, orb_rim=0xFFFFF7DC,
    land='none', land_col=0xFF0C0E10, land_rim=0xFF5A5A70,
    dark=0xFF041008,
)

# ---------------------------------------------------------------- people
HOST = dict(name='DR. PAWN', line='hiding behind the lead door', image='host')

# ---------------------------------------------------------------- intro (2D, scene 'intro'; see README_ENGINE.md for the markers)
INTRO = dict(
    hook0='SECTOR 7',
    hook='THE SECRET LAB',
    normal='JUST CHESS PIECES?',
    eyes='THEN THEY OPENED THEIR EYES',
    big='TUBE FIVE',
    transform='I LET THEM OUT',
    army='MUTANTS!',
    powers={1: ('SCURRY!',), 2: ('3 BITES, 1 TURN!',), 3: ('TOXIC CLOUD!', "CAN'T MOVE!"), 4: ('SMASH!',),
            5: ('MUTATED!', 'NOW IT FIGHTS FOR ME!')},
    sf='STOCKFISH 18',
    err=('stockfish.exe', 'Scanning the board', 'Radiation level: 9000%.', 'Requesting a new computer...', ('OK', 'RUN')),
    question=('CAN MUTANTS', 'BEAT STOCKFISH 18?'),
    twist=('BUT IN THE FINAL BATTLE...', 'STOCKFISH BRINGS LEAD SHIELDING!'),
    # the cinematic 3D hook ({k:cold} {k:cold2} {k:earlier} {k:gate} {k:rule} {k:hall} {k:normal} {k:eyes} {k:tube5} {k:big} {k:crack})
    cine=dict(hud1='SECTOR 7 // DAY 3', hud2='STATUS: CONTAINMENT BREACH', breach='SPECIMEN 05 IS OUT', earlier='3 DAYS EARLIER',
              hud3='NEW EMPLOYEE: DR. PAWN', hud4='ACCESS: LEVEL 1', rule='RULE #1: NEVER OPEN TUBE 5', crack='CRACK!'),
    file=('MUTATION FILE', ('LOW', 'MEDIUM', 'HIGH', 'SEVERE', 'CRITICAL'), 'CONTAINMENT BREACH'),
)

# ---------------------------------------------------------------- texts of the other scenes
TEXT = dict(
    # rules
    we_see='WE SEE', we_see_big='MUTANTS', sf_sees='STOCKFISH SEES', scan='MUTANTS FOUND: 0', scan2='NORMAL PAWN. 100% SAFE.',
    just='JUST A PAWN', stages='5 STAGES', first='FIRST', last='LAST', final='THE FINAL BATTLE', all='ALL 5 AT ONCE',
    each='EVERY STAGE, I GET...', king='MY KING', pawns='MY PAWNS', newest='NEW MUTANTS',
    # mission report after every game
    report='LAB REPORT', ate='MY MUTANTS ATE', sf_lost='STOCKFISH LOST', lost='MUTANTS LOST', none_lost='NONE! {who} SURVIVED',
    every_one='EVERY ONE', nothing='NOTHING...',
    # side panel, final battle
    the_army='THE MUTANTS', we_lost='WE LOST', gone='ENEMIES GONE',
    # outro / CTA
    won='WE BEAT STOCKFISH 18!', best='WHICH MUTANT WAS BEST?', subscribe='SUBSCRIBE', subscribed='SUBSCRIBED',
)

# ---------------------------------------------------------------- game rules that differ per theme
RULESET = dict(jump_any_direction=True)      # glowing rats scurry 1-2 squares in any direction

# ---------------------------------------------------------------- the voice (alignment hint for the speech recogniser)
WHISPER_PROMPT = ('A chess video about mutants in a secret lab. Glowing rats, two-headed hounds, toxic prophets, mutant brutes, '
                  'the radiation queen, meltdown, lead shielding, Stockfish, pawn, knight, bishop, rook, queen, king.')

# ---------------------------------------------------------------- upload pack (make_upload.py) - no links, no channel names
UPLOAD = dict(
    titles=['Chess, But My Pieces Are MUTANTS...',
            'I Opened Tube Five in a Secret Lab...',
            'Can MUTANTS Beat Stockfish 18?'],
    hook="Can an army of radioactive mutants beat Stockfish 18, the strongest chess engine in the world? ☢️♟️",
    story="In this modded chess challenge, I got a job at a secret radiation lab, and the chess pieces in the containment tubes "
          "turned into MUTANTS. Every one of them has a superpower. I unlock one mutant per round, and in the final round the "
          "whole mutant army attacks Stockfish at once. Stockfish can't see any of their powers. It thinks it's playing a "
          "normal game of chess.",
    stakes="Scurrying rats, double bites, toxic clouds, smashing brutes, a Radiation Queen that mutates anything she touches... "
           "is it enough to beat an engine that never makes a mistake? From stage 5 it's a TOTAL MELTDOWN, and in the final "
           "battle every one of Stockfish's pawns is made of LEAD. Watch to the end to see who wins the war. \U0001F608",
    army_head='☢️ THE MUTANT ARMY',
    lines={1: ('\U0001F400', 'Glowing rats (pawns)', 'SCURRY, 1 or 2 squares in any direction, over anything'),
           2: ('\U0001F415', 'Two-headed hounds (knights)', 'DOUBLE BITE, up to three bites in one turn'),
           3: ('☠️', 'Toxic prophets (bishops)', "TOXIC CLOUD, enemies on its diagonals can't move for two moves"),
           4: ('\U0001F4AA', 'Mutant brutes (rooks)', 'SMASH down a line, eating everything in the way'),
           5: ('\U0001F451', 'The Radiation Queen (queen)', 'one touch, and the piece MUTATES to my side'),
           6: ('\U0001F6E1️', "Stockfish's lead pawns", 'eat one with a power, and the mutant shuts down')},
    question='Which mutant was the strongest? Tell me in the comments! And what army should fight Stockfish next?',
    chapters={'intro': 'Tube five in the secret lab', 'rules': 'The rules: every 3rd move is a meltdown',
              1: 'The glowing rats', 2: 'The two-headed hounds', 3: 'The toxic prophets', 4: 'The mutant brutes',
              5: 'The Radiation Queen (and the total meltdown)', 6: 'FINAL BATTLE: mutants vs lead shielding',
              'outro': 'Which mutant was best?'},
    tags=['mutants', 'stockfish', 'chess', 'chess but', 'army chess', 'chess memes', 'chess but my pieces are',
          'chess but my pieces are mutants', 'mutant chess', 'radiation', 'secret lab', 'stockfish 18', 'chess vs stockfish',
          'modded chess', 'chess variants', 'funny chess', 'chess animation', 'area 51'],
    hashtags='#stockfish #chess #chessvariants',
    emoji='☢️',
)
END_QUESTION = 'Which mutant was the best?'       # end screen / pinned comment question

# ---------------------------------------------------------------- thumbnails (make_thumbs.py + AI image prompts)
THUMB = dict(
    accent=0xFF7CFF3A,
    monster='a pale white two-headed mutant hound monster with glowing toxic-green veins, two snarling heads with sharp teeth '
            'and furious glowing green eyes, dripping green goo',
    accent_word='toxic green',
    extra='a few drops of glowing green goo and radioactive sparks flying around',
)
