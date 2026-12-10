"""Script part B (spider video): stages 1 to 4. Every line was written from the verified game logs (game/game1-4.json)."""

GAME1 = [
    [('g1a', .7, "{plan}The plan? {pl:WAIT FOR FEEDING TIME|GLOW}Wait for feeding time,"),
     ('g1b', .2, "{pl:THEN POUNCE|A1}then pounce.{planend}")],
    [('g1c', .6, "{z:full}{s0}F4. {s1}D6. {s2}B3. {s3!}{sf:just pawns? easy.}And Stockfish pushes H5. Now {hi:f4 d6|A1|1.4}look at this."),
     ('g1d', .3, "{z:d6,1.5}{s4!}{pt}Feeding time! The spider on F4 {lunge}pounces two squares, onto D6! {s5!}{sf:!what was that?}But C takes D6, and it's gone.")],
    [('g1e', .6, "{z:full}{s6}E3. {s7}Rook H7. {s8}C3. {s9!}{sf:attack!}And the queen comes out to A5. Two squares from a spider."),
     ('g1f', .3, "{z:a5,1.6}{s10!}{pt}Feeding time! It {lunge}{t:THE QUEEN!!|GOLD|190|botl|1.8}{sf:!MY QUEEN?!}pounces on the queen!")],
    [('g1g', .6, "{z:full}{s11}Knight A6. {s12}G4. {s13!}{sf:free pawn.}Bishop takes G4. {s14}H4. {s15}Rook C8."),
     ('g1h', .3, "{z:g4,1.5}{s16!}{pt}Feeding time again. The spider on H4 {lunge}{t:BISHOP GONE|GOLD|130|top|1.5}eats the bishop. {s17}But H takes G4.")],
    [('g1i', .6, "{z:full}{score}I only have pawns, and Stockfish is still {t:12 POINTS AHEAD|RED|110|top|1.6}about twelve points ahead. {s18}King F1. {s19}G5. {s20}E4. {s21}Bishop G7."),
     ('g1j', .3, "{z:a6,1.5}{s22!}{pt}One last feeding time. The queen eater {lunge}grabs the knight on A6. {danger}But look at my king. {s23!}{sf:checkmate soon.}Rook H2. {s24}A4. {s25!}{sf:good game.}Rook C1. {t:CHECKMATE|RED|170|botl|2}Checkmate.")],
]
REP1 = [
    [('e1a', .9, "Stage one. {stamp:FAILED}Failed."),
     ('e1b', .25, "The jumping spiders ate {got}the queen, a bishop, a knight and a pawn. But I lost {lost}three spiders."),
     ('e1c', .35, "The problem? A jumping spider only gets {note:ONE BITE PER POUNCE|GOLD}one bite per pounce."),
     ('e1d', .3, "I need something that {note:NEXT: MORE BITES|A2}bites more.")],
]

GAME2 = [
    [('g2a', .7, "{plan}The plan? {pl:HIDE UNDERGROUND|GLOW}Hide underground,"),
     ('g2b', .2, "{pl:AMBUSH AT FEEDING TIME|A2}and ambush at feeding time.{planend}")],
    [('g2c', .6, "{z:full}{s0}D3. {s1}D5. My king {s2}steps to D1. {s3!}{sf:what is that king doing?}H5. {s4!}{pt}Feeding time, but nothing is close yet. Knight A3. {s5}C6."),
     ('g2d', .3, "{z:full}{s6}C4. {s7}D4. {s8}The trapdoor spider sneaks to B5. {s9!}{sf:develop.}Knight H6. And now, {hi:a7 c6 d8|A2|1.6}look at this.")],
    [('g2e', .3, "{z:c6,1.4}{s10!}{pt}Feeding time! The trapdoor opens. It bites {hunt}A7, {hunt}C6, {hunt}{t:THE QUEEN!!|GOLD|180|botl|1.7}{sf:!where did it come from?!}and the queen!"),
     ('g2f', .5, "{z:full}{s11!}{sf:got it.}The king takes it. {s12}B4. {s13}E5. {s14}My other spider hides on F3. {s15!}{sf:free pawn.}Bishop takes B4. And now, {hi:e5 f7 h8|A2|1.6}look.")],
    [('g2g', .3, "{z:f7,1.4}{s16!}{pt}Feeding time! {hunt}E5, {hunt}F7, {hunt}{t:THE ROOK!|GOLD|150|botl|1.4}{sf:!not again!}and the rook! Three more bites!"),
     ('g2h', .5, "{z:full}{s17}Rook takes A2. {s18!}{t:CHECK!|A2|130|bot|1.2}Knight F7, check. {s19!}{sf:got the biter.}Knight takes F7. {score}And Stockfish is still {t:10 POINTS AHEAD|RED|110|top|1.6}about ten points ahead.")],
    [('g2i', .6, "{z:full}{danger}{s20}F3. {s21!}{sf:mate in four.}Bishop D7. {s22!}{pt}Feeding time, but I have no spiders left. E4. {s23}Bishop A4, check."),
     ('g2j', .3, "{s24}King C1. {s25}Rook A1, check. {s26}King B2. {s27!}{sf:good game.}Bishop C3. {t:CHECKMATE|RED|170|botl|2}Checkmate.")],
]
REP2 = [
    [('e2a', .9, "Stage two. {stamp:FAILED}Failed."),
     ('e2b', .25, "Six pieces! {got}The queen, a rook and four pawns. But both trapdoor spiders {lost}got eaten, and my king had nowhere to hide."),
     ('e2c', .35, "The problem? They bite a lot, {note:BUT THEY CAN'T STOP ANYONE|GOLD}but they can't stop anyone."),
     ('e2d', .3, "So next, a spider that {note:NEXT: STOP THE ENEMY|A3}stops the enemy from moving.")],
]

GAME3 = [
    [('g3a', .7, "{plan}The plan? {pl:FIND THE BIG PIECES|GLOW}Find the big pieces,"),
     ('g3b', .2, "{pl:WEB THEM UP|A3}and web them up.{planend}")],
    [('g3c', .6, "{z:full}{s0}E3. {s1}Knight C6. {s2}A4. {s3}Knight F6. {s4!}{pt}Feeding time, but my black widow is still at home. She comes out to E2. {s5}Rook G8."),
     ('g3d', .3, "{z:full}{s6}The widow climbs to B5. {s7!}{sf:jump in.}Knight B4. {s8}D4. {s9!}{sf:block her.}And C6. Right in her line.")],
    [('g3e', .3, "{z:c6,1.4}{s10!}{pt}Feeding time! The black widow {howl}{t:WEB TRAP!|A3|160|bot|1.3}shoots her web. {t:PAWN STUCK|ICE|110|top|1.6}{sf:!sticky!}The pawn is stuck."),
     ('g3f', .5, "{z:full}But that's only a pawn. {s11!}{sf:check. fork.}Knight takes C2, check. {s12}King E2. {s13}D5. {s14}B4. {s15!}{sf:free pawn.}Knight takes B4.")],
    [('g3g', .3, "{z:c6,1.4}{s16!}{pt}Feeding time. {howl}Another web, on the same little pawn. {s17}Queen D6. {s18!}{t:CHECK!|A3|130|bot|1.2}So the widow eats it, check. {s19!}{sf:got the spider.}And the knight eats the widow."),
     ('g3h', .5, "{z:full}{score}Stockfish is {t:13 POINTS AHEAD|RED|110|top|1.6}thirteen points ahead. {danger}{s20}G3. {s21!}{sf:check.}Bishop G4, check. {s22!}{pt}Feeding time, and no spiders left. King D2.")],
    [('g3i', .6, "{s23}Queen B4, check. {s24}King C2. {s25}Knight takes D4, check. {s26}King D3. {s27!}{sf:good game.}Bishop E2. {t:CHECKMATE|RED|170|botl|2}Checkmate.")],
]
REP3 = [
    [('e3a', .9, "Stage three. {stamp:FAILED}Failed."),
     ('e3b', .25, "The black widows ate {got}one pawn. One. And I lost {lost}a widow."),
     ('e3c', .35, "The problem? A web only works if {note:THE BIG PIECES ARE IN HER LINE|GOLD}the big pieces are in her line. Stockfish never let them."),
     ('e3d', .3, "I need something that {note:NEXT: EATS A WHOLE LINE|A4}eats a whole line.")],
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
