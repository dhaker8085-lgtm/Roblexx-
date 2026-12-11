"""Script part C (moon video): stages 5 and 6 and the outro. Game lines are written from the verified logs (game/game5-6.json)."""

GAME5 = [
    [('g5a', .7, "{plan}The plan? {pl:SWALLOW EVERYTHING|A5}Swallow everything,"),
     ('g5b', .2, "{pl:BUILD MY OWN ARMY|GRN}and build my own army.{planend}")],
    [('g5c', .6, "{z:full}{s0}C3. {s1}E6. {s2!}{pt}Lights out, but there's nothing to swallow yet. B4. {s3!}{sf:free pawn.}Their bishop takes it. {s4}And I take the bishop back."),
     ('g5d', .3, "{z:full}{s5}Queen H4. {s6}G3. {s7}Queen E7. {s8}My Eclipse floats to B3. {s9}E5. {s10}H3. {s11}Knight C6. {s12}E3. {s13!}{sf:free pawn.}And the knight takes B4. Right next to the Eclipse.")],
    [('g5e', .3, "{z:b4,1.5}{s14!}{pt}Lights out! The Eclipse opens its mouth, and {bite}{t:SWALLOWED!|A5|180|bot|1.2}{sf:!my knight?!}swallows the knight! Now it's my knight. And on my side, a knight is a moon worm."),
     ('g5f', .5, "{z:full}{s15}C6. {s16}The Eclipse moves to A3. {s17!}{sf:nothing to see.}H5. And now, {hi:c6 e7 g8|A2|1.6}look at this."),
     ('g5g', .3, "{z:e7,1.4}{s18!}{pt}Darkness! My new worm goes underground. {hunt}C6, {hunt}{t:THE QUEEN!!|GOLD|180|botl|1.6}{sf:!WHAT?!}the queen, {hunt}and the knight! Stockfish's own knight just ate its own queen!")],
    [('g5h', .6, "{z:full}{s19!}{sf:got it.}The rook takes my worm. {score}But now Stockfish is only {t:4 POINTS AHEAD|GOLD|110|top|1.6}four points ahead. {s20}The Eclipse goes to D6. {s21}F6."),
     ('g5i', .3, "{z:e5,1.5}{s22!}{pt}Lights out. {bite}{t:SWALLOWED!|A5|170|bot|1.2}Pawn E5. Mine. {s23}Rook F8. {s24}D4. {s25}A5. {s26!}{pt}Darkness again. {bite}Pawn D7. Mine too."),
     ('g5j', .3, "{z:full}{s27}The bishop takes it. {s28}My new pawn steps to E6. {s29!}{sf:free pawn.}And the bishop takes that one too. {s30!}{pt}Lights out. {bite}{t:SWALLOWED!|A5|170|bot|1.2}{sf:!not my bishop!}And now the bishop is mine.")],
    [('g5k', .6, "{z:full}{calm}{score}And for the first time in this video, {t:WE'RE WINNING|GRN|130|top|1.8}the score is on our side. {s31}Rook F7. {s32}King E2. {s33!}{sf:attack.}Rook E7."),
     ('g5l', .3, "{z:e7,1.5}{s34!}{pt}Lights out. {bite}{t:SWALLOWED!|A5|180|bot|1.2}{sf:!...}The rook is mine too. {s35}King F8. {s36}My new bishop goes to D5. {s37!}{sf:last rook.}Rook E8."),
     ('g5m', .3, "{z:e7,1.6}{s38!}{pt}My new rook steps away, and {t:CHECK!|RED|150|top|1.2}the Eclipse gives check! {s39}Their last rook blocks. {s40!}{sf:!...}And the Eclipse eats it. {t:CHECKMATE!|GOLD|190|botl|2.4}Checkmate!")],
]
REP5 = [
    [('e5a', .9, "Stage five. {stamp:WE WON!}We won! {got}We actually beat Stockfish."),
     ('e5b', .25, "Stockfish lost its queen, both rooks, both bishops, both knights and three pawns. Five of them got swallowed to my side. And the Eclipse {lost}was never caught."),
     ('e5c', .35, "The trick? {note:STOCKFISH'S OWN PIECES BEAT IT|GOLD}Stockfish's own pieces beat it."),
     ('e5d', .3, "Now imagine {note:NEXT: ALL THE MONSTERS|GRN}all the monsters at once.")],
]

GAME6 = [
    [('g6a', .7, "{plan}The plan? {pl:DON'T TOUCH THE SUN PAWNS|SIL}Don't touch the sun pawns,"),
     ('g6b', .2, "{pl:EAT EVERYTHING ELSE|GRN}and eat everything else.{planend}")],
    [('g6c', .6, "{z:full}{s0}Knight C3. {s1!}{sf:normal opening.}D5. And it's already dark."),
     ('g6d', .3, "{z:c7,1.3}{s2!}{pt}My worm can't help it. {hunt}D5, {hunt}C7, {hunt}{t:THE ROOK!|A2|150|bot|1.2}the rook! But two of those were {burn}{sf:!heh.}sun pawns. It burns."),
     ('g6e', .3, "{z:full}My plan lasted {t:ONE MOVE|RED|120|top|1.5}one move. {s3}Knight C6. {s4}D4. {s5!}{sf:free pawn.}And their queen takes D4.")],
    [('g6f', .3, "{z:d4,1.5}{s6!}{pt}Total darkness! The crawler on F2 {lunge}{t:THE QUEEN!!|GOLD|180|botl|1.6}{sf:!no!}jumps onto the queen!"),
     ('g6g', .5, "{z:full}{s7}Bishop G4. {s8}D5. {s9}Knight B4. {s10!}{pt}Darkness. Another crawler {lunge}{t:MOON JUMP!|A1|160|bot|1.2}{sf:!again?!}jumps on the bishop.")],
    [('g6h', .5, "{z:full}{s11}E5. {s12}A3. {s13}Knight A6. {s14!}{pt}Lights out. The crawler on D5 {lunge}jumps on E5. But that was a {burn}{sf:!heh.}sun pawn. Burned."),
     ('g6i', .3, "{z:full}{s15}Knight C7. My shadow walker {s16}goes to C4. {s17}Bishop C5. {s18!}{pt}Darkness. {lunge}{t:MOON JUMP!|A1|160|bot|1.2}Another crawler eats the bishop.")],
    [('g6j', .5, "{z:full}{score}{s19}Knight F6. My golem {s20}takes A7. {s21!}{sf:king safety.}And Stockfish castles. Now look at {hi:b7 c7 f7 g7|A4|1.6}this row."),
     ('g6k', .3, "{z:c7,1.3}{s22!}{pt}Total darkness! The golem rolls. {rampage}B7, {rampage}the knight, {rampage}F7, {rampage}{t:ROLL!|A4|180|bot|1.4}{sf:!stop it!}G7! But those were sun pawns. {burn}It burns too.")],
    [('g6l', .5, "{z:full}{s23}Rook F7. {s24}My other shadow walker goes to H6. {s25!}{sf:!this is lost.}Knight E8. And Stockfish sees it. {t:MATE IS COMING|GRN|130|top|1.8}Checkmate is coming."),
     ('g6m', .3, "{z:f7,1.4}{s26!}{pt}Lights out. The shadow walker {howl}{t:SHADOW GRIP!|A3|160|bot|1.2}grabs the rook's shadow. {s27}Knight D6. {s28}The Eclipse eats it. {s29}King H8. {s30!}{pt}And one more {howl}shadow grip, just to be sure."),
     ('g6n', .3, "{s31!}{sf:!...}King G8. {s32!}And the Eclipse flies to B8. {t:CHECKMATE!|GOLD|190|botl|2.4}Checkmate!")],
]
REP6 = [
    [('e6a', .9, "{stamp:WE WON!}We did it. {got}We beat Stockfish nineteen. With monsters from the dark side of the Moon."),
     ('e6b', .25, "Stockfish lost thirteen pieces, including the queen. We lost {lost}a worm, two crawlers and a golem."),
     ('e6c', .35, "And the sunlight? {note:THE SUN BURNED 3 MONSTERS|SIL}It burned three of my monsters. But it wasn't enough.")],
]

OUTRO = [
    [('o1', .5, "{k:which}So, which moon monster was the best? The {k:n1}crater crawlers, the {k:n2}moon worms, the {k:n3}shadow walkers, the {k:n4}rock golems, or {k:n5}the Eclipse? Tell me in the comments."),
     ('o2', .3, "And {k:sub}subscribe, so you don't miss the next one. {k:growl}Wait. Why did the lights just go out?")],
]
