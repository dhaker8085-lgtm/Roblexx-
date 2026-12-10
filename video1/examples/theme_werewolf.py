"""theme.py of the example video "Chess, But My Pieces Are WEREWOLVES" (copy to theme.py together with
monsters_werewolf.py -> monsters.py and script_*_werewolf.py -> script_*.py). Every key is explained in the moon theme.py."""

TITLE = 'Chess, But My Pieces Are WEREWOLVES'
TOPIC = 'werewolves'
ARMY = 'WEREWOLVES'
ARMY_WORD = 'WEREWOLVES'
ONE = 'WEREWOLF'

NAMES = {1: 'PUPS', 2: 'PROWLERS', 3: 'HOWLERS', 4: 'BRUTES', 5: 'ALPHA', 6: 'WEREWOLF ARMY'}
SHORT = {1: 'PUPS', 2: 'PROWLERS', 3: 'HOWLERS', 4: 'BRUTES', 5: 'ALPHA'}
THE = {i: 'THE ' + n for i, n in NAMES.items()}
SINGLE = {1: 'THE PUPS', 2: 'THE PROWLER', 3: 'THE HOWLER', 4: 'THE BRUTE', 5: 'THE ALPHA'}
POWER = {1: 'LUNGE', 2: 'HUNT', 3: 'HOWL', 4: 'RAMPAGE', 5: 'BITE'}
RULE = {1: 'leaps 2 squares, over anything', 2: 'up to 3 knight bites in a row', 3: 'freezes its diagonals with fear',
        4: 'eats everything in a line', 5: 'bites = it joins my side', 6: ''}
FACT_LABEL = 'WOLF FACT: '
FACT = {1: ('WOLF PUPS', 'are born blind and deaf.', 'eyes open after ~2 weeks'), 2: ('GRAY WOLVES', 'can sprint at about', '55-60 km/h in short bursts'),
        3: ('WOLVES', "don't howl at the moon.", 'they howl to talk.'), 4: ('HUNGRY WOLVES', 'can eat up to 9 kg', 'of meat in one meal'),
        5: ('"ALPHA" WOLVES', 'in the wild, the alpha', 'is usually just mom or dad'), 6: ('SILVER', 'became a werewolf weakness', 'thanks to 1941 "The Wolf Man"')}
POP = dict(hunt='BITE {n}', freeze='FROZEN!', brave='FEAR BROKEN!', turned='BITTEN!')
EATEN = 'HUNTED'
TURNED = 'BITTEN TO MY SIDE'

POWER_TURN = dict(
    name='FULL MOON', flash='FULL MOON!', flash2='BLOOD MOON!', meter='FULL MOON', meter2='BLOOD MOON',
    now='FULL MOON NOW!', next='NEXT MOVE!', soon='IN {n} MOVES',
    icon='phase',
    rule_top='THE MOON IS FULL ON', rule_big='EVERY 3RD MOVE', rule_rest='THE REST: NORMAL CHESS',
    rule_on='WEREWOLVES!', rule_off='normal chess',
    tint=0xFF0A1430, tint_a=.45,
)

WEAKNESS = dict(
    name='SILVER', pawns='SILVER PAWNS', title='SILVER PAWNS!', burn='SILVER BURNS!',
    gets='STOCKFISH GETS...', panel='Stockfish\'s only weapon', panel2='all 8 pawns', left='{n} still on the board',
    col=0xFFC8D0DC, col_light=0xFFF2F6FF,
)

ACC = {1: 0xFF9FB8FF, 2: 0xFFFFB020, 3: 0xFF4FD8FF, 4: 0xFF7CE05A, 5: 0xFFFF7A4A, 6: 0xFFFFC93C}
BGS = {1: (0xFF1A2440, 0xFF070A14), 2: (0xFF3D2A0C, 0xFF120C04), 3: (0xFF0E2C40, 0xFF040C14), 4: (0xFF16341A, 0xFF050F07),
       5: (0xFF3D1030, 0xFF12050E), 6: (0xFF35240A, 0xFF100A14)}
GLOW, GLOW_L = 0xFFFFE9A8, 0xFFFFF7DC        # moonlight
TELL_EYES = (0xFFFFC21A, 0xFFFFD84A)         # yellow wolf eyes
PANEL = 0xFF3A2E5E
GOO = (0xFF8A4A08, 0xFFE89A1A, 0xFFFFD060)
PARTICLES = {1: 'leaves', 2: 'leaves', 3: 'snow', 4: 'leaves', 5: 'embers', 6: 'embers'}

SKY = dict(stars=110, orb='crater', orb_col=0xFFFFF3D0, orb_glow=0xFFFFE9A8, orb_rim=0xFFFFF7DC,
           land='trees', land_col=0xFF0C1310, land_rim=0xFF5A7060, dark=0xFF3A0610)

HOST = dict(name='DR. PAWN', line='locked in the cellar', image='host')

INTRO = dict(
    hook='AWOOOOO!',
    normal='TOTALLY NORMAL',
    eyes='EXCEPT...',
    transform='EVERY 3RD MOVE...',
    army='WEREWOLVES!',
    powers={1: ('LUNGE!',), 2: ('3 BITES, 1 TURN!',), 3: ('HOWL!', 'FROZEN IN FEAR!'), 4: ('RAMPAGE!',), 5: ('BITE!', 'NOW IT FIGHTS FOR ME!')},
    sf='STOCKFISH 19',
    err=('stockfish.exe', 'Scanning for werewolves', 'No werewolves found.', 'Reason: it is not a full moon', ('OK', 'RUN')),
    question=('CAN 5 WEREWOLVES', 'BEAT STOCKFISH 19?'),
    twist=('BUT IN THE FINAL BATTLE...', 'STOCKFISH BRINGS SILVER!'),
)

TEXT = dict(
    we_see='WE SEE', we_see_big='WEREWOLVES', sf_sees='STOCKFISH SEES', scan='WEREWOLVES FOUND: 0', scan2='NORMAL PAWN. 100% SAFE.',
    just='JUST A PAWN', stages='5 STAGES', first='FIRST', last='LAST', final='THE FINAL BATTLE', all='ALL 5 AT ONCE',
    each='EVERY STAGE, I GET...', king='MY KING', pawns='MY PAWNS', newest='NEW WEREWOLVES',
    report='HUNT REPORT', ate='WE HUNTED', sf_lost='STOCKFISH LOST', lost='WEREWOLVES LOST', none_lost='NONE! {who} SURVIVED',
    every_one='EVERY ONE', nothing='NOTHING...',
    the_army='THE WEREWOLVES', we_lost='WE LOST', gone='ENEMIES GONE',
    won='WE BEAT STOCKFISH 19!', best='WHICH WEREWOLF WAS BEST?', subscribe='SUBSCRIBE', subscribed='SUBSCRIBED',
)

RULESET = dict(jump_any_direction=False)     # the pups only leap forward

WHISPER_PROMPT = ('A chess video about werewolves. Pups, prowlers, howlers, brutes, the alpha, full moon, blood moon, silver, '
                  'Stockfish, pawn, knight, bishop, rook, queen, king.')

UPLOAD = dict(
    titles=['Chess, But My Pieces Are WEREWOLVES...', 'Every Full Moon, My Chess Pieces Turn Into Werewolves',
            'Can 5 Kinds of WEREWOLVES Beat Stockfish 19?'],
    hook="Chess, but my pieces are WEREWOLVES! \U0001F315 Every third move the moon is full, and my pieces turn into werewolves "
         "with real powers. Can pups, prowlers, howlers, brutes and the alpha beat Stockfish 19, one of the strongest chess "
         "engines in the world?",
    story="Last night something howled inside my chess set. This morning my pieces looked totally normal... except for their "
          "eyes. Stockfish can't see werewolves. On its screen, this is just a normal game of chess... until a little pawn "
          "leaps onto its queen. \U0001F631",
    stakes="Each stage unlocks a new werewolf. From stage 5 there is a BLOOD MOON every other move. And in the final battle "
           "every werewolf fights at once, but all of Stockfish's pawns are made of SILVER. Who wins?",
    army_head='\U0001F43A THE WEREWOLVES',
    lines={1: ('\U0001F43E', 'Pups (pawns)', 'LUNGE, leap two squares forward, right over anything'),
           2: ('\U0001F43A', 'Prowlers (knights)', 'HUNT, up to three bites in one turn'),
           3: ('\U0001F315', 'Howlers (bishops)', 'HOWL, enemies on its diagonals freeze in fear for two moves'),
           4: ('\U0001F4AA', 'Brutes (rooks)', 'RAMPAGE down a line, eating everything in the way'),
           5: ('\U0001F451', 'The alpha (queen)', 'BITE a piece, and it turns into a werewolf on my side'),
           6: ('\U0001FA99', "Stockfish's silver pawns", 'use a power on one, and the werewolf burns')},
    question='Which werewolf was the best? And what should my pieces turn into next?',
    chapters={'intro': 'Something howled inside my chess set', 'rules': 'The rules: every 3rd move is a full moon',
              1: 'The pups', 2: 'The prowlers', 3: 'The howlers', 4: 'The brutes', 5: 'The alpha (and the blood moon)',
              6: 'FINAL BATTLE: werewolves vs silver', 'outro': 'Which werewolf was best?'},
    tags=['chess but my pieces are', 'chess but', 'werewolf chess', 'werewolves', 'chess monsters', 'monster chess', 'modded chess',
          'chess with powers', 'chess vs stockfish', 'can stockfish be beaten', 'stockfish 19', 'stockfish', 'full moon',
          'chess army', 'chess variants', 'funny chess', 'chess animation', 'chess challenge', 'chess'],
    hashtags='#chess #stockfish #werewolf',
    emoji='\U0001F43A',
)
END_QUESTION = 'Which werewolf was the best?'

THUMB = dict(
    accent=0xFFFF5A3A,
    monster='a big white-furred cartoon werewolf (the "alpha") with a long snout, pointed ears, angry orange eyes and a wide '
            'mouth full of sharp white fangs',
    accent_word='orange-red',
    extra='a huge full moon low in the dark sky behind the board',
)
