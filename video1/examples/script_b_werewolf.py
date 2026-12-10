"""Script part B: stages 1 to 4. Every line was written from the verified game logs (game/game1-4.json, logs/pick*.txt)."""

GAME1 = [
    [('g1a', .7, "{plan}The plan? {pl:WAIT FOR THE MOON|GLOW}Wait for the full moon,"),
     ('g1b', .2, "{pl:THEN LEAP|A1}then leap.{planend}")],
    [('g1c', .6, "{z:full}{s0}Pawn A4. {s1}{sf:free win.}D5. My king {s2}steps to F1. And their bishop {s3!}{sf:nice square.}slides to H3, right in front of a pup."),
     ('g1d', .3, "{z:h3,1.6}And the moon is {s4!}{pt}full! The pup changes, and {lunge}{t:LUNGE!|A1|170|bot|1.3}{sf:!huh?}leaps! Got it!")],
    [('g1e', .6, "{z:full}{s5}Knight C6. {s6}E4. {s7}Takes. {s8}C4. And then Stockfish gets greedy. {s9!}{sf:check.}Queen D3, check."),
     ('g1f', .3, "{z:d3,1.6}Right in front of another pup. {s10!}{pt}Full moon again. Watch this pup. {lunge}{t:THE QUEEN!!|GOLD|190|botl|1.8}{sf:!WHAT?!}The queen is gone!")],
    [('g1g', .6, "{z:full}{s11}They take back. {s12}B4. {s13}E6. {s14}G3. {s15!}{sf:king is safe.}And Stockfish castles."),
     ('g1h', .3, "{z:c6,1.5}{s16!}{pt}Full moon. A pup leaps over a pawn, {lunge}onto the knight. {s17}{sf:fine.}They take it back.")],
    [('g1i', .6, "{z:full}{score}But Stockfish is still about {t:13 POINTS AHEAD|RED|110|top|1.6}thirteen points ahead. {danger}My king {s18}runs, and their pawn {s19}runs too. {s20}King H2. {s21!}{sf:new queen.}{t:NEW QUEEN|RED|120|left|1.4}And it becomes a queen."),
     ('g1j', .3, "{s22!}{pt}One last full moon. One last {lunge}lunge, on a pawn. But it's too late. {s23}Queen F1. {s24}F3. {s25!}{sf:good game.}Rook D2. {t:CHECKMATE|RED|170|botl|2}Checkmate.")],
]
REP1 = [
    [('e1a', .9, "Stage one. {stamp:FAILED}Failed."),
     ('e1b', .25, "The pups ate {got}a bishop, the queen, a knight and a pawn. But we lost {lost}three pups."),
     ('e1c', .35, "The problem? Pups only bite {note:ONE BITE PER FULL MOON|GOLD}once per full moon."),
     ('e1d', .3, "I need something that {note:NEXT: MORE BITES|A2}bites more.")],
]

GAME2 = [
    [('g2a', .7, "{plan}The plan? {pl:HIDE IN THE DAY|GLOW}Hide in the day,"),
     ('g2b', .2, "{pl:HUNT AT NIGHT|A2}and hunt at night.{planend}")],
    [('g2c', .6, "{z:full}{s0}C4. {s1}E5. {s2}Knight F3. {s3!}{sf:solid.}C6. And now, {hi:e5 f7 d8|A2|1.6}look at this."),
     ('g2d', .3, "{z:f7,1.4}{s4!}{pt}Full moon! The prowler goes hunting. It bites {hunt}E5, {hunt}F7, {hunt}{t:THE QUEEN!!|GOLD|180|botl|1.7}{sf:!what was that?!}and bites the queen!")],
    [('g2e', .6, "{z:full}{s5}H6. {s6}C5. {s7}Bishop takes. {s8}F3. {s9!}{sf:knight to the side.}Knight A6. Wait for it."),
     ('g2f', .3, "{z:c5,1.4}{s10!}{pt}Full moon again! Here it comes. {hunt}B7, {hunt}C5, {hunt}A6! {t:3 MORE!|A2|170|bot|1.4}Three more bites!")],
    [('g2g', .6, "{z:full}{s11!}{sf:finally.}The bishop gets it back. {s12}B3. {s13}Bishop B5. {s14}My other prowler comes out. {s15!}{sf:nothing to fear.}H5."),
     ('g2h', .3, "{z:b5,1.4}{s16!}{pt}And again! The second prowler. {hunt}Bishop, {hunt}pawn, {hunt}pawn! But it lands next to a pawn, {s17!}{sf:got it.}and gets eaten.")],
    [('g2i', .6, "{z:full}{score}Nine bites in three full moons. And Stockfish is still {t:8 POINTS AHEAD|RED|110|top|1.6}eight points ahead. Because now, I have no prowlers left. {s18}King D1. {danger}{s19}Rook takes A2. {s20}E3. {s21}King D7."),
     ('g2j', .3, "{s22!}{sf:no wolves left.}Full moon. But nobody is left to change. {ff:1}{s23}Rook takes G2. {s24}King C1. {s25}Rook takes H2. {s26}E4. {s27}H4. {s28}King D1. {s29}Rook H5. {s30}King C1. {s31}Rook G5."),
     ('g2k', .3, "{ff:0}{s32}King D1. {s33!}{sf:good game.}Rook G1. {t:CHECKMATE|RED|170|botl|2}Checkmate.")],
]
REP2 = [
    [('e2a', .9, "Stage two. {stamp:FAILED}Failed."),
     ('e2b', .25, "Nine bites! {got}The queen, two bishops, a knight, and five pawns. But both prowlers {lost}got eaten."),
     ('e2c', .35, "The problem? Every time they hunt, {note:THEY LAND IN DANGER|GOLD}they land right next to the enemy."),
     ('e2d', .3, "So next, a werewolf that {note:NEXT: ATTACK FROM FAR AWAY|A3}attacks from far away.")],
]

GAME3 = [
    [('g3a', .7, "{plan}The plan? {pl:FREEZE THEIR QUEEN|ICE}Freeze their queen,"),
     ('g3b', .2, "{pl:THEN EAT WHAT'S STUCK|A3}then eat whatever is stuck.{planend}")],
    [('g3c', .6, "{z:full}{s0}D4. {s1}E5. {s2}C4. {s3}D5. {s4!}{pt}Full moon, but my howlers are stuck behind the pawns. {s5}Takes E4. {s6}D5."),
     ('g3d', .3, "{s7!}{sf:check.}Bishop B4, check. {s8}My howler blocks, on D2. {s9!}{sf:free bishop.}{hi:g5 d2|RED|1.6}And their queen comes to G5, to eat it.")],
    [('g3e', .3, "{z:d2,1.4}{s10!}{pt}Full moon! The howler {howl}{t:HOWL!|A3|170|bot|1.2}{sf:!can't move!}howls. The queen and the bishop are frozen! {s11}So Stockfish pushes a pawn instead."),
     ('g3f', .3, "{s12!}And my howler {t:FROZEN = FOOD|ICE|130|top|1.6}eats the frozen bishop.")],
    [('g3g', .6, "{z:full}{score}But Stockfish is still about {t:16 POINTS AHEAD|RED|110|top|1.6}sixteen points ahead. {danger}{s13!}{sf:check.}Takes F2, check. {s14}King D1. {s15}Check. {s16}King C2. {s17}Check. {s18}King D1."),
     ('g3h', .3, "{s19!}{sf:wake up, queen.}And now the queen wakes up. {ff:1}{s20}King C1. {s21}Check. {s22}King D1. {s23}Check. {s24}King D2. {s25}Check. {s26}King D1."),
     ('g3i', .3, "{ff:0}{s27!}{sf:attack the bishop.}{hi:a5 b4|RED|1.6}Then a pawn comes to A5, to eat my howler.")],
    [('g3j', .3, "{z:b4,1.4}{s28!}{pt}Full moon! My howler {howl}{t:HOWL!|A3|170|bot|1.2}{sf:!too scared.}howls again. The pawn is frozen. {s29}Check. {s30}King C2. {s31}Check. {s32}King D1."),
     ('g3k', .3, "But fear only lasts {t:2 MOVES|ICE|120|top|1.4}two moves. {s33!}{sf:finally.}The pawn wakes up, and eats my howler."),
     ('g3l', .3, "{z:full}{s34}King E2. {s35}Rook takes A2. {s36}H3. {s37}Rook takes B2, check. {s38}King D1. {s39!}{sf:good game.}Queen D2. {t:CHECKMATE|RED|170|botl|2}Checkmate.")],
]
REP3 = [
    [('e3a', .9, "Stage three. {stamp:FAILED}Failed."),
     ('e3b', .25, "The howlers froze three pieces, but only ate {got}one bishop. And we lost {lost}a howler."),
     ('e3c', .35, "The problem? Freezing is not eating. {note:FROZEN PIECES WAKE UP|GOLD}Frozen pieces wake up."),
     ('e3d', .3, "I need something that {note:NEXT: EATS EVERYTHING|A4}eats everything in its way.")],
]

GAME4 = [
    [('g4a', .7, "{plan}The plan? {pl:OPEN A LINE|A4}Open a line,"),
     ('g4b', .2, "{pl:THEN CHARGE|GRN}then charge.{planend}")],
    [('g4c', .6, "{z:full}{s0}D4. {s1}D5. {s2}King F1. {s3}Bishop F5. {s4!}{pt}Full moon, but no open lines yet. {s5}E6. {s6}E3. {s7}Takes C4."),
     ('g4d', .3, "{s8!}A3. {s9!}{sf:free pawn.}And Stockfish takes it. Now look at {hi:a3 a7 a8|A4|1.6}this line.")],
    [('g4e', .3, "{z:a5,1.3}{s10!}{pt}Full moon! The brute charges. {rampage}Bishop, {rampage}pawn, {rampage}{t:RAMPAGE!|A4|180|bot|1.4}{sf:!what?!}rook! All gone!")],
    [('g4f', .6, "{z:full}{s11}King E7. {s12}King G1. {s13}Knight H6. {s14}King F1. {s15!}{sf:queen to the middle.}Queen D5. And now, my brute is on {hi:b8 h8|A4|1.6}the back rank."),
     ('g4g', .3, "{z:d8,1.3}{s16!}{pt}Full moon! Charge again! {rampage}Knight, {rampage}{t:2 MORE!|A4|150|bot|1.3}{sf:!again?!}and the rook! The whole back rank!")],
    [('g4h', .6, "{z:full}{score}Five pieces eaten. And Stockfish is still {t:10 POINTS AHEAD|RED|110|top|1.6}ten points ahead. {s17}Queen A5. {s18}G4. {s19}Knight takes. {s20}Rook C8. {danger}{s21!}{sf:I see checkmate.}Queen D2. Uh oh."),
     ('g4i', .3, "{z:c6,1.3}{s22!}{pt}One more full moon, one more rampage. {rampage}Two {rampage}pawns. But my king is wide open. {s23!}{sf:good game.}Queen takes F2. {t:CHECKMATE|RED|170|botl|2}Checkmate.")],
]
REP4 = [
    [('e4a', .9, "Stage four. {stamp:FAILED}Failed."),
     ('e4b', .25, "The brutes ate {got}seven pieces, including both rooks. And not one brute {lost}died."),
     ('e4c', .35, "The problem? While they were busy eating, {note:NOBODY GUARDED MY KING|GOLD}nobody guarded my king."),
     ('e4d', .3, "Time for the boss. {note:NEXT: THE ALPHA|A5}The alpha.")],
]
