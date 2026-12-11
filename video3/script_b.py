"""Script part B (mutant video): stages 1 to 4. Every line was written from the verified game logs (game/moves_1-4.txt)."""

GAME1 = [
    [('g1a', .7, "{plan}The plan? {pl:SNEAK UP CLOSE|GLOW}Sneak up close,"),
     ('g1b', .2, "{pl:THEN SCURRY|A1}then scurry.{planend}")],
    [('g1c', .6, "{z:full}{s0}A4. {s1}Knight C6. {s2}C3. {s3!}{sf:just pawns? easy.}Knight H6. {z:b5,1.25}Now {hi:a4 c6|A1|1.4}look at this."),
     ('g1d', .3, "{z:c6,1.5}{s4!}{pt}Meltdown! The rat on A4 {lunge}scurries two squares, onto the knight! {s5!}{sf:!what was that?}But D takes C6, and it's gone.")],
    [('g1e', .6, "{z:full}{s6}C4. {s7}F6. {s8}B4. {s9!}{sf:attack!}The queen comes out to D6. Two squares from a rat."),
     ('g1f', .3, "{z:d6,1.5}{s10!}{pt}Meltdown! It {lunge}{t:THE QUEEN!!|GOLD|170|top|1.8}{sf:!MY QUEEN?!}scurries right onto the queen! {s11}C takes D6.")],
    [('g1g', .6, "{z:full}{s12}F4. {s13}A5. {s14}C5. {s15}A4. That pawn is running for my side."),
     ('g1h', .3, "{z:h6,1.5}{s16!}{pt}Meltdown! The rat on F4 {lunge}{t:KNIGHT GONE|GOLD|130|top|1.5}eats the other knight. {s17}G takes H6.")],
    [('g1i', .6, "{z:full}{danger}{s18}King D1. {s19}D takes C5. {s20}H4. {s21!}{sf:keep running.}A3. {z:full}{score}I only have pawns, and Stockfish is still {t:13 POINTS AHEAD|RED|110|top|1.6}about thirteen points ahead."),
     ('g1j', .3, "{z:f6,1.5}{s22!}{pt}One more meltdown. {lunge}The rat on H4 eats F6. {s23}E takes F6. {s24}D3. {s25}A2. {s26}King D2. {s27!}{sf:new queen.}And A1 becomes {t:A NEW QUEEN|RED|130|top|1.6}a new queen. {s28}{pt}Meltdown, but no rat can reach anything. E3. {s29!}{sf:good game.}Rook A2. {t:CHECKMATE|RED|170|top|2}Checkmate.")],
]
REP1 = [
    [('e1a', .9, "Stage one. {stamp:FAILED}Failed."),
     ('e1b', .25, "The glowing rats ate {got}the queen, two knights and a pawn. But every rat that attacked {lost}got eaten right back."),
     ('e1c', .35, "The problem? A rat only gets {note:ONE BITE PER SCURRY|GOLD}one bite per scurry."),
     ('e1d', .3, "I need something with {note:NEXT: TWO HEADS|A2}more than one mouth.")],
]

GAME2 = [
    [('g2a', .7, "{plan}The plan? {pl:GET CLOSE|GLOW}Get close,"),
     ('g2b', .2, "{pl:BITE WITH BOTH HEADS|A2}and bite with both heads.{planend}")],
    [('g2c', .6, "{z:full}{s0}Knight H3. {s1}Knight H6. {s2}The hound runs to G5. {s3!}{sf:just a knight.}D6. And now, {hi:f7 d8 b7|A2|1.6}look."),
     ('g2d', .3, "{z:d8,1.4}{s4!}{pt}Meltdown! It bites {hunt}F7, {hunt}{t:THE QUEEN!!|GOLD|160|top|1.2}{sf:!where did it come from?!}the queen, {hunt}and B7! {s5!}{sf:got it.}But the bishop takes it.")],
    [('g2e', .6, "{z:full}{s6}D3. {s7}Knight A6. {s8}King D1. {s9}Rook B8. {s10}{pt}Meltdown, but my other hound is still at home. H3. {s11!}{sf:free pawn.}Bishop takes G2."),
     ('g2f', .3, "{z:full}{danger}{s12}King D2. {s13}E6. {s14}King E1. {s15}Knight F5. {s16}{pt}Meltdown, nothing in range. E3. {s17}Rook takes B2. {s18}My last hound jumps out to C3. {s19}Rook takes C2.")],
    [('g2g', .6, "{z:full}{s20}The hound runs to B5. {s21}Knight B4. And {hi:c7 e6|A2|1.4}look."),
     ('g2h', .3, "{z:e6,1.4}{s22!}{pt}Meltdown! {hunt}C7, {hunt}E6! {s23!}{sf:check.}But the knight takes D3, check. {s24}King D1. {s25}Rook takes A2. {s26}The hound jumps to G5. {s27!}{sf:mate soon.}Rook takes F2."),
     ('g2i', .3, "{z:f8,1.4}{s28!}{pt}One last meltdown. {hunt}H7, {hunt}{t:BISHOP!|GOLD|140|botl|1.2}and the bishop! {s29!}{sf:good game.}But knight takes E3. {t:CHECKMATE|RED|170|top|2}Checkmate.")],
]
REP2 = [
    [('e2a', .9, "Stage two. {stamp:FAILED}Failed."),
     ('e2b', .25, "The hounds ate {got}the queen, a bishop and five pawns. But one hound {lost}got eaten, and Stockfish ate seven of my pawns."),
     ('e2c', .35, "The problem? They bite a lot, {note:BUT THEY CAN'T STOP ANYONE|GOLD}but they can't stop anyone."),
     ('e2d', .3, "So next, a mutant that {note:NEXT: FREEZE THE ENEMY|A3}freezes the enemy.")],
]

GAME3 = [
    [('g3a', .7, "{plan}The plan? {pl:FIND THE BIG PIECES|GLOW}Find the big pieces,"),
     ('g3b', .2, "{pl:GAS THEM|A3}and gas them.{planend}")],
    [('g3c', .6, "{z:full}{s0}E3. {s1}Knight C6. {s2}G3. {s3}Knight F6. {s4!}{pt}Meltdown, but my prophets are still at home. King D1. {s5}A6."),
     ('g3d', .3, "{z:full}{s6}A prophet comes out to D3. {s7}D6. {s8}F4. {s9!}{sf:develop.}Bishop H3.")],
    [('g3e', .6, "{z:d3,1.35}{s10!}{pt}Meltdown! The prophet {howl}{t:TOXIC CLOUD!|A3|150|top|1.3}breathes out. {t:2 FROZEN|ICE|110|top|1.6}But it only freezes two pawns. {s11}Queen B8. {s12}King E1. {s13}Queen C8. {s14}A3. {s15}Bishop F5."),
     ('g3f', .3, "{z:d3,1.35}{s16!}{pt}Meltdown! {howl}This time the cloud {sf:!can't move!}freezes the bishop, and a pawn. {s17!}{sf:fine.}Knight E4. {s18}The prophet takes it, {t:A KNIGHT!|GOLD|130|bot|1.4}a knight! {s19}Knight D4. {s20}E takes D4, {t:ANOTHER ONE!|GOLD|130|top|1.4}another knight!")],
    [('g3g', .6, "{z:full}{s21!}{sf:unfrozen.}But the bishop wakes up, and eats my prophet. {s22}{pt}Meltdown, and my last prophet never left home. C3. {s23}Queen E6. {s24}D5. {s25}Bishop takes D5, check."),
     ('g3h', .3, "{z:full}{danger}{s26}King F2. {s27}Queen H6. {s28}{pt}Meltdown, still nothing. King E2. {s29}Queen takes H2, check. {s30}King D1. {s31}Bishop E4. {s32}A4. {s33!}{sf:mate in one.}Bishop D3. {s34}{pt}One last meltdown. F5. {s35!}{sf:good game.}Queen G1. {t:CHECKMATE|RED|170|top|2}Checkmate.")],
]
REP3 = [
    [('e3a', .9, "Stage three. {stamp:FAILED}Failed."),
     ('e3b', .25, "A prophet ate {got}a knight, and a pawn ate the other one. But one prophet {lost}got eaten, and the other one never moved."),
     ('e3c', .35, "The problem? The cloud only works if {note:BIG PIECES ARE CLOSE|GOLD}the big pieces are close. Mostly, it froze pawns."),
     ('e3d', .3, "I need something that {note:NEXT: SMASH A WHOLE LINE|A4}smashes a whole line.")],
]

GAME4 = [
    [('g4a', .7, "{plan}The plan? {pl:FIND AN OPEN LINE|GLOW}Find an open line,"),
     ('g4b', .2, "{pl:THEN SMASH|A4}then smash.{planend}")],
    [('g4c', .6, "{z:full}{s0}A brute steps to C1. {s1}Knight H6. {s2}G4. {s3}Knight C6. {s4}{pt}Meltdown, but no open line yet. E3. {s5}Rook G8."),
     ('g4d', .3, "{z:full}{s6}B3. {s7!}{sf:free pawn.}Knight takes G4. {s8}E4. {s9}D6. {s10}{pt}Meltdown, still no line. A3. {s11}E5.")],
    [('g4e', .6, "{z:full}{s12}H3. {s13}Knight F6. {s14}The brute moves to D1. {s15!}{sf:another pawn.}Knight takes E4. {s16}{pt}Meltdown, no line. King F1. {s17}Knight takes F2. {s18}My king takes the knight. {s19!}{sf:check!}Queen H4, check."),
     ('g4f', .3, "{z:full}{s20}King F1. {s21!}{sf:check again.}Bishop takes H3, check. And now, {hi:h3 h4 h7|A4|1.6}look up that line."),
     ('g4g', .3, "{z:h4,1.3}{s22!}{pt}Meltdown! The brute on H1 smashes. {rampage}The bishop, {rampage}{t:THE QUEEN!!|GOLD|130|top|1.6}{sf:!STOP!}the queen, {rampage}and H7! {t:3 IN ONE RUN!|A4|130|top|1.4}Three in one run!")],
    [('g4h', .6, "{z:full}{calm}{s23}King E7. {s24}The other brute goes to E1. {s25}King E6. {s26}King F2. {s27}Rook B8. And {hi:g7 f7 c7 b7 a7|A4|1.6}look at that row."),
     ('g4i', .3, "{z:c7,1.3}{s28!}{pt}Meltdown! {rampage}G7, {rampage}F7, {rampage}C7, {rampage}B7, {rampage}{t:5 PAWNS!|A4|150|top|1.4}A7! {s29!}{sf:got it.}But the knight takes it."),
     ('g4j', .3, "{z:full}{s30}My last brute takes E5, check. {s31!}{sf:got it.}D takes E5. {score}And Stockfish is still {t:8 POINTS AHEAD|RED|110|top|1.6}about eight points ahead.")],
    [('g4k', .6, "{z:full}{danger}{s32}B4. {s33}Bishop H6. {s34}{pt}Meltdown, with no brutes left. C3. {s35}E4. {s36}King E1. {s37}Rook G1, check. {s38}King E2."),
     ('g4l', .3, "{s39!}{sf:mate in one.}Rook G8. {s40}{pt}One last meltdown, but it's too late. King F2. {s41!}{sf:good game.}Rook G2. {t:CHECKMATE|RED|170|top|2}Checkmate.")],
]
REP4 = [
    [('e4a', .9, "Stage four. {stamp:FAILED}Failed."),
     ('e4b', .25, "The brutes ate {got}nine pieces, including the queen. But both of them {lost}got caught."),
     ('e4c', .35, "The problem? Every time they smash, {note:STOCKFISH EATS THEM BACK|GOLD}Stockfish eats them right back."),
     ('e4d', .3, "I need pieces that can't be eaten back, because {note:NEXT: THE RADIATION QUEEN|A5}they join my side.")],
]
