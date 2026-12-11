"""Script part B (shark video): stages 1 to 4. Every line was written from the verified game logs (game/game1-4.json)."""

GAME1 = [
    [('g1a', .7, "{plan}The plan? {pl:WAIT FOR BLOOD IN THE WATER|GLOW}Wait for blood in the water,"),
     ('g1b', .2, "{pl:THEN LEAP|A1}then leap.{planend}")],
    [('g1c', .6, "{z:full}{s0}H3. {s1}D6. {s2}B4. {s3!}{sf:just pawns? easy.}Knight F6. Now {hi:b4 d6|A1|1.4}look at this."),
     ('g1d', .3, "{z:d6,1.5}{s4!}{pt}Shark attack! The shark on B4 {lunge}leaps two squares, onto D6! {s5!}{sf:!what was that?}But C takes D6, and it's gone.")],
    [('g1e', .6, "{z:full}{s6}C3. {s7!}{sf:attack!}The queen comes out to A5. {s8}My king steps to F1. {s9}H5. The queen is two squares from a shark."),
     ('g1f', .3, "{z:c5,1.5}{s10!}{pt}Shark attack! It {lunge}{t:THE QUEEN!!|GOLD|170|top|1.8}{sf:!MY QUEEN?!}leaps right onto the queen!")],
    [('g1g', .6, "{z:full}{s11}Knight A6. {s12}F4. {s13}Bishop D7. {s14}D3. {s15}Rook C8."),
     ('g1h', .3, "{z:b6,1.5}{s16!}{pt}Shark attack again. The queen eater {lunge}{t:KNIGHT GONE|GOLD|130|top|1.5}eats the knight. {s17}But B takes A6.")],
    [('g1i', .6, "{z:full}{s18}G4. {s19}H takes G4. {s20}H takes G4. {s21!}{sf:free pawn.}Knight takes G4. {score}I only have pawns, and Stockfish is still {t:12 POINTS AHEAD|RED|110|top|1.6}about twelve points ahead."),
     ('g1j', .3, "{z:g4,1.5}{s22!}{pt}One last shark attack. The shark on E2 {lunge}leaps onto the knight. {danger}But look at my king. {s23!}{sf:checkmate soon.}Rook H2. {s24}A3. {s25!}{sf:good game.}Rook C1. {t:CHECKMATE|RED|170|top|2}Checkmate.")],
]
REP1 = [
    [('e1a', .9, "Stage one. {stamp:FAILED}Failed."),
     ('e1b', .25, "The spinner sharks ate {got}the queen, two knights and two pawns. But I lost {lost}four pawns."),
     ('e1c', .35, "The problem? A spinner shark only gets {note:ONE BITE PER LEAP|GOLD}one bite per leap."),
     ('e1d', .3, "I need something that {note:NEXT: MORE BITES|A2}bites more.")],
]

GAME2 = [
    [('g2a', .7, "{plan}The plan? {pl:SWIM IN CLOSE|GLOW}Swim in close,"),
     ('g2b', .2, "{pl:CHAIN STRIKE|A2}and chain strike.{planend}")],
    [('g2c', .6, "{z:full}{s0}Knight C3. {s1}Knight H6. {s2}The hammerhead swims to D5. {s3!}{sf:kick it out.}C6. And now, {hi:e7 c6 d8|A2|1.6}look at this."),
     ('g2d', .3, "{z:c6,1.4}{s4!}{pt}Shark attack! It bites {hunt}E7, {hunt}C6, {hunt}{t:THE QUEEN!!|GOLD|180|botl|1.2}{sf:!where did it come from?!}and the queen! {s5!}{sf:got it.}The king takes it.")],
    [('g2e', .6, "{z:full}{s6}My other hammerhead waits on H3. {s7}Bishop D6. {s8}It swims to G5. {s9!}{sf:develop.}Knight C6. And {hi:f7 d6 c8|A2|1.6}look."),
     ('g2f', .3, "{z:d6,1.4}{s10!}{pt}Shark attack! {hunt}F7, {hunt}{t:BISHOP!|GOLD|140|botl|1.2}the bishop, {hunt}{t:BISHOP!!|GOLD|160|botl|1.4}{sf:!not again!}and the other bishop! {s11}But the rook takes it.")],
    [('g2g', .6, "{z:full}{score}Six pieces eaten, and Stockfish is still {t:9 POINTS AHEAD|RED|110|top|1.6}about nine points ahead. {s12}G3. {s13}Rook E8. {s14}B3. {s15}Knight B4. {s16}{pt}Shark attack, but I have no sharks left. A4. {s17}Rook takes C2."),
     ('g2h', .3, "{danger}{s18}E3. {s19}Rook E6. {s20}F3. {s21!}{sf:mate in three.}Rook D6. {s22}{pt}Another shark attack, with nobody to attack. D4. {s23}Knight F5. {s24}King D1. {s25}Knight takes E3, check. {s26}King E1. {s27!}{sf:good game.}Knight D3. {t:CHECKMATE|RED|170|top|2}Checkmate.")],
]
REP2 = [
    [('e2a', .9, "Stage two. {stamp:FAILED}Failed."),
     ('e2b', .25, "Six pieces! {got}The queen, both bishops and three pawns. But both hammerheads {lost}got eaten, right after they struck."),
     ('e2c', .35, "The problem? They bite a lot, {note:BUT THEY CAN'T STOP ANYONE|GOLD}but they can't stop anyone."),
     ('e2d', .3, "So next, a shark that {note:NEXT: FREEZE THE ENEMY|A3}scares the enemy stiff.")],
]

GAME3 = [
    [('g3a', .7, "{plan}The plan? {pl:FIND THE BIG PIECES|GLOW}Find the big pieces,"),
     ('g3b', .2, "{pl:CIRCLE THEM|A3}and circle them.{planend}")],
    [('g3c', .6, "{z:full}{s0}B3. {s1}Knight C6. {s2}C4. {s3}Knight F6. {s4!}{pt}Shark attack, but my great whites are still at home. H4. {s5}D6."),
     ('g3d', .3, "{z:full}{s6}F3. {s7}H5. {s8}A3. {s9}Bishop D7. {s10}{pt}Another shark attack, and still nothing in range. B4. {s11!}{sf:patience.}Queen C8.")],
    [('g3e', .6, "{z:full}{s12}E3. {s13}A6. {s14}G4. {s15}H takes G4. {s16}{pt}Shark attack, still nothing. B5. {s17}G takes F3. {s18}B takes C6, {t:A KNIGHT!|GOLD|130|top|1.4}a knight! {s19}Bishop takes C6."),
     ('g3f', .3, "{z:full}{s20}D3. {s21!}{sf:open the file.}Rook takes H4. {s22}{pt}Shark attack, but I have to run. King D2. {danger}{s23}Rook H2, check. {s24}King E1. {s25}F2, check. {s26}King E2. {s27!}{sf:new queen soon.}Bishop F3, check.")],
    [('g3g', .6, "{z:full}{s28}{pt}Another shark attack, still running. King D2. {s29}C5. {s30}A4. {s31}Knight D7. {s32}Finally, a great white comes out, to E2. {s33!}{sf:new queen.}And the pawn on F2 becomes {t:A NEW QUEEN|RED|130|top|1.6}a new queen."),
     ('g3h', .3, "{z:e2,1.35}{s34!}{pt}Shark attack! The great white {howl}{t:TERROR!|A3|160|top|1.3}circles. {t:2 FROZEN!|ICE|110|top|1.6}{sf:!can't move!}The bishop and the new queen are frozen!"),
     ('g3i', .5, "{z:full}{s35!}{sf:the rook is fine.}But the rook was not in its line. Rook takes E2, check. {s36}King C3. {s37}Queen C6. {s38}King B3. {s39}Queen B6, check. {s40}{pt}Shark attack, nothing in range. King C3. {s41!}{sf:good game.}And the frozen queen wakes up. Queen takes C1. {t:CHECKMATE|RED|170|top|2}Checkmate.")],
]
REP3 = [
    [('e3a', .9, "Stage three. {stamp:FAILED}Failed."),
     ('e3b', .25, "The great whites ate {got}nothing. A pawn ate a knight. And I lost {lost}both great whites."),
     ('e3c', .35, "The problem? Fear only works if {note:BIG PIECES IN ITS LINE|GOLD}the big pieces are in its line. And it came out way too late."),
     ('e3d', .3, "I need something that {note:NEXT: EATS A WHOLE LINE|A4}eats a whole line.")],
]

GAME4 = [
    [('g4a', .7, "{plan}The plan? {pl:FIND AN OPEN LINE|GLOW}Find an open line,"),
     ('g4b', .2, "{pl:THEN TORPEDO|A4}then torpedo.{planend}")],
    [('g4c', .6, "{z:full}{s0}A4. {s1}Knight C6. {s2}I castle. {s3}A5. {s4}{pt}Shark attack, but no open line yet. B3. {s5}Knight H6."),
     ('g4d', .3, "{z:full}{s6}A tiger shark slides to D1. {s7}B6. {s8}The other one to B1. {s9!}{sf:develop.}Bishop B7. {s10}{pt}Shark attack, still no line. F4. {s11}F6.")],
    [('g4e', .6, "{z:full}{s12}E3. {s13!}{sf:safe spot.}The queen hides on B8. {s14}B4. {s15!}{sf:free pawn.}A takes B4. And now, {hi:b4 b6 b7 b8|A4|1.6}look up that line."),
     ('g4f', .3, "{z:b6,1.3}{s16!}{pt}Shark attack! The tiger shark torpedoes. {rampage}B4, {rampage}B6, {rampage}the bishop, {rampage}{t:THE QUEEN!!|GOLD|150|botr|1.6}{sf:!STOP!}and the queen! {t:4 IN ONE RUN!|A4|130|top|1.4}Four in one run! {s17!}{sf:got it.}But the rook takes it.")],
    [('g4g', .6, "{z:full}{s18}F5. {s19}Knight takes F5. {s20}C3. {s21}E6. {s22}{pt}Shark attack, no line yet, so my last tiger shark lines up on E1. {s23}Knight E5. {s24}King H1. {s25}Knight C4. {s26}D4. {s27!}{sf:free pawn.}Knight takes E3. And {hi:e3 e6|A4|1.4}look."),
     ('g4h', .3, "{z:e3,1.3}{s28!}{pt}Shark attack! {rampage}The knight, {rampage}E6! {s29!}{sf:got it.}But D takes E6. {score}And Stockfish is still {t:10 POINTS AHEAD|RED|110|top|1.6}about ten points ahead.")],
    [('g4i', .6, "{z:full}{danger}{s30}G3. {s31}Rook G8. {s32}H3. {s33!}{sf:mate in three.}Rook B2. {s34}{pt}Shark attack, with no sharks. H4. {s35}Bishop D6."),
     ('g4j', .3, "{s36}H5. {s37}Knight E3. {s38}G4. {s39!}{sf:good game.}Rook B1. {t:CHECKMATE|RED|170|top|2}Checkmate.")],
]
REP4 = [
    [('e4a', .9, "Stage four. {stamp:FAILED}Failed."),
     ('e4b', .25, "The tiger sharks ate {got}six pieces, including the queen. But both of them {lost}got caught."),
     ('e4c', .35, "The problem? Every time they eat, {note:STOCKFISH EATS THEM BACK|GOLD}Stockfish eats them right back."),
     ('e4d', .3, "I need pieces that can't be eaten back, because {note:NEXT: THE MEGALODON|A5}they work for me now.")],
]
