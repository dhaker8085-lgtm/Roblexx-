"""Script part B (moon video): stages 1 to 4. Every line was written from the verified game logs (game/game1-4.json)."""

GAME1 = [
    [('g1a', .7, "{plan}The plan? {pl:WAIT FOR THE DARK|GLOW}Wait for the dark,"),
     ('g1b', .2, "{pl:THEN JUMP|A1}then jump.{planend}")],
    [('g1c', .6, "{z:full}{s0}F3. {s1}E5. My king {s2}steps to F1. And Stockfish brings {s3!}{sf:check soon.}its queen out to H4. Right in front of a crawler."),
     ('g1d', .3, "{z:h4,1.6}And the lights {s4!}{pt}go out! The crawler wakes up, and {lunge}{t:THE QUEEN!!|GOLD|190|botl|1.8}{sf:!WHAT?!}jumps on the queen! On move three!")],
    [('g1e', .6, "{z:full}{s5}D5. {s6}G4. {s7}H5. {s8}C4. {s9!}{sf:free pawn.}And they take on G4."),
     ('g1f', .3, "{z:g4,1.5}{s10!}{pt}Darkness! A crawler {lunge}jumps two squares, and takes it right back.")],
    [('g1g', .6, "{z:full}{s11}D takes C4. {s12}King E2. {s13!}{sf:got the jumper.}Rook takes H4. They finally caught the queen eater. {s14}B4. {s15}And en passant."),
     ('g1h', .3, "{z:h4,1.5}{s16!}{pt}Lights out. And the crawler on G4 {lunge}{t:SIDEWAYS!|A1|160|bot|1.3}jumps sideways, {t:ROOK GONE|GOLD|130|top|1.5}onto the rook!")],
    [('g1i', .6, "{z:full}{score}But I only have pawns, and Stockfish is still {t:16 POINTS AHEAD|RED|110|top|1.6}sixteen points ahead. {danger}{s17!}{sf:new queen soon.}B takes A2. {s18}F4. {s19}Bishop G4, check. {s20}King F2. {s21}E takes F4."),
     ('g1j', .3, "{s22!}{pt}One last darkness. The crawler {lunge}eats the bishop. But it's too late. {s23!}{t:NEW QUEEN|RED|120|left|1.4}A new queen. {s24}King G2. {s25}Knight C6. {s26}King H3. {s27!}{sf:good game.}Queen H1. {t:CHECKMATE|RED|170|botl|2}Checkmate.")],
]
REP1 = [
    [('e1a', .9, "Stage one. {stamp:FAILED}Failed."),
     ('e1b', .25, "The crawlers ate {got}the queen, a rook, a bishop and a pawn. But I lost {lost}six crawlers."),
     ('e1c', .35, "The problem? A crawler only gets {note:ONE BITE PER JUMP|GOLD}one bite per jump."),
     ('e1d', .3, "I need something that {note:NEXT: MORE BITES|A2}bites more.")],
]

GAME2 = [
    [('g2a', .7, "{plan}The plan? {pl:HIDE IN THE LIGHT|GLOW}Hide in the light,"),
     ('g2b', .2, "{pl:TUNNEL IN THE DARK|A2}and tunnel in the dark.{planend}")],
    [('g2c', .6, "{z:full}{s0}Knight C3. {s1}E5. {s2}Knight F3. {s3!}{sf:solid.}Knight C6. And now, {hi:e5 c6 d8|A2|1.6}look at this."),
     ('g2d', .3, "{z:c6,1.4}{s4!}{pt}Lights out! The worm goes underground. It bites {hunt}E5, {hunt}the knight, {hunt}{t:THE QUEEN!!|GOLD|180|botl|1.7}{sf:!where did it come from?!}and the queen!")],
    [('g2e', .6, "{z:full}{s5!}{sf:got it.}The king takes it. {s6}G3. {s7}Bishop D6. {s8}A3. {s9}F6. {s10}Lights out, but there's nothing to bite. My other worm moves to D5. {s11}B6."),
     ('g2f', .3, "{z:full}{s12}E4. {s13}G5. {s14}B4. {s15!}{sf:pawn attack.}A5. And now, {hi:c7 a8 b6|A2|1.6}look.")],
    [('g2g', .6, "{z:b6,1.4}{s16!}{pt}Darkness! {hunt}C7, {hunt}{t:THE ROOK!|GOLD|150|botl|1.4}the rook, {hunt}B6! Three more bites!"),
     ('g2h', .3, "{z:full}{s17}A takes B4. {s18}The worm grabs D7. {s19}B takes A3. {s20}King D1. {s21!}{sf:new queen soon.}A2. {score}And Stockfish is still {t:14 POINTS AHEAD|RED|110|top|1.6}fourteen points ahead.")],
    [('g2i', .6, "{z:f6,1.4}{s22!}{pt}Lights out! {hunt}F6, {hunt}H7, {hunt}G5! Nine bites with one worm!"),
     ('g2j', .3, "{z:full}{danger}But look at my king. {s23!}{sf:check.}Bishop G4, check. {s24}F3. {s25!}{t:NEW QUEEN|RED|120|left|1.4}New queen, check. {s26}King E2. {s27}Rook takes H2, check. {s28}King E3. {s29}Bishop C5, check. {s30}King D3. {s31!}{sf:good game.}Queen D4. {t:CHECKMATE|RED|170|botl|2}Checkmate.")],
]
REP2 = [
    [('e2a', .9, "Stage two. {stamp:FAILED}Failed."),
     ('e2b', .25, "Ten pieces! {got}The queen, a rook, a knight and seven pawns. But one worm {lost}got eaten, and my king had nowhere to hide."),
     ('e2c', .35, "The problem? Worms bite a lot, {note:BUT THEY CAN'T STOP ANYONE|GOLD}but they can't stop anyone."),
     ('e2d', .3, "So next, a monster that {note:NEXT: FREEZE THE ENEMY|A3}stops the enemy from moving.")],
]

GAME3 = [
    [('g3a', .7, "{plan}The plan? {pl:FIND THE BIG PIECES|GLOW}Find the big pieces,"),
     ('g3b', .2, "{pl:GRAB THEIR SHADOWS|A3}and grab their shadows.{planend}")],
    [('g3c', .6, "{z:full}{s0}H3. {s1}E5. {s2}G4. {s3}D5. {s4}Lights out, but my shadow walkers are still stuck at home. {s5}D4. {s6}C3."),
     ('g3d', .3, "{z:full}{s7}D takes E3. {s8}I take back. {s9!}{sf:free pawn.}Bishop takes G4. {s10}And my pawn takes the bishop.")],
    [('g3e', .6, "{z:full}{s11}E4. {s12}B4. {s13}H5. {s14}Takes. {s15!}{sf:open file.}Rook takes H5. {score}Stockfish is {t:17 POINTS AHEAD|RED|110|top|1.6}seventeen points ahead. {s16}Lights out, and a walker comes out to C4. But there's nothing to grab."),
     ('g3f', .3, "{z:full}{danger}{s17!}{sf:check.}Rook H1, check. {s18}The walker has to run back and block. {s19}Knight C6. {s20}Bishop A3. {s21!}{sf:winning.}And the queen comes to D3.")],
    [('g3g', .6, "{z:d3,1.5}{s22!}{pt}Lights out! The shadow walker {howl}{t:SHADOW GRIP!|A3|160|bot|1.3}grabs the queen's shadow! {t:QUEEN FROZEN|ICE|120|top|1.6}{sf:!I can't move?!}The queen can't move!"),
     ('g3h', .3, "{s23!}{sf:I don't need her.}But Stockfish doesn't need the queen. Rook takes F1. {t:CHECKMATE|RED|170|botl|2}Checkmate.")],
]
REP3 = [
    [('e3a', .9, "Stage three. {stamp:FAILED}Failed."),
     ('e3b', .25, "The shadow walkers froze {got}the queen, but they never ate a thing. And one of them {lost}got eaten."),
     ('e3c', .35, "The problem? {note:FREEZING IS NOT EATING|GOLD}Freezing is not eating."),
     ('e3d', .3, "So next, a monster that {note:NEXT: CRUSH EVERYTHING|A4}crushes everything in its way.")],
]

GAME4 = [
    [('g4a', .7, "{plan}The plan? {pl:OPEN A LINE|GLOW}Open a line,"),
     ('g4b', .2, "{pl:THEN ROLL|A4}then roll.{planend}")],
    [('g4c', .6, "{z:full}{s0}C4. {s1}E5. {s2}Rook C1. {s3}C5. {s4!}{pt}Lights out, but there are no open lines yet. F4. {s5}Bishop E7."),
     ('g4d', .3, "{z:full}So I give away {s6!}a pawn on H4. {s7!}{sf:free pawn. check.}Bishop takes, check. {s8}King D1. {s9}Queen E7. And now, {hi:h4 h7 h8|A4|1.6}this line is open.")],
    [('g4e', .3, "{z:h7,1.3}{s10!}{pt}Lights out! The golem rolls. {rampage}The bishop, {rampage}a pawn, {rampage}{t:THE ROOK!|GOLD|160|botl|1.4}{sf:!what?!}and the rook!"),
     ('g4f', .5, "{z:full}{s11}King F8. {s12}A3. {s13}E takes F4. {s14!}My golem steps back to H7. {s15!}{sf:develop.}Knight C6. And now, look at {hi:g7 f7 e7 d7 b7 a7|A4|1.6}that row.")],
    [('g4g', .3, "{z:e7,1.2}{s16!}{pt}Lights out! The golem rolls down the whole row. {rampage}G7, {rampage}F7, {rampage}{t:THE QUEEN!!|GOLD|180|botl|1.6}{sf:!STOP!}the queen, {rampage}D7, {rampage}B7, {rampage}{t:6 IN ONE ROLL!|A4|160|bot|1.6}A7! Six pieces in one move!"),
     ('g4h', .5, "{z:full}{s17!}{sf:got it.}But the rook takes my golem. {score}And Stockfish is still {t:7 POINTS AHEAD|RED|110|top|1.6}seven points ahead.")],
    [('g4i', .6, "{z:full}{danger}{s18}D4. {s19}Knight takes. {s20}G4. {s21}Bishop takes. {s22!}{pt}Lights out, but my other golem has no open line. King E1. {s23}Rook E7. {s24}Rook A1."),
     ('g4j', .3, "{s25!}{sf:check.}Rook takes E2, check. {s26}King D1. {s27}F3. {s28!}{pt}Lights out, and nothing to roll over. King C1. {s29}Bishop F5. {s30}A4. {s31}Knight B3, check. {s32}King D1. {s33!}{sf:good game.}Bishop C2. {t:CHECKMATE|RED|170|botl|2}Checkmate.")],
]
REP4 = [
    [('e4a', .9, "Stage four. {stamp:FAILED}Failed."),
     ('e4b', .25, "The golems ate {got}nine pieces, including the queen and a rook. But one golem {lost}got caught."),
     ('e4c', .35, "The problem? While they were rolling, {note:NOBODY GUARDED MY KING|GOLD}nobody guarded my king."),
     ('e4d', .3, "Time for the boss. {note:NEXT: THE ECLIPSE|A5}The Eclipse.")],
]
