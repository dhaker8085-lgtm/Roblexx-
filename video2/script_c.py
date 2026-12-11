"""Script part C (shark video): stages 5 and 6 and the outro. Game lines are written from the verified logs (game/game5-6.json)."""

GAME5 = [
    [('g5a', .7, "{plan}The plan? {pl:BITE EVERYTHING|A5}Bite everything,"),
     ('g5b', .2, "{pl:BUILD MY OWN ARMY|GRN}and build my own army.{planend}")],
    [('g5c', .6, "{z:full}{s0}E4. {s1}Knight C6. {s2!}{pt}Feeding frenzy, but nothing to bite yet. The Megalodon swims to B1. {s3}Knight F6. {s4}E5. {s5!}{sf:free pawn.}Knight takes E5."),
     ('g5d', .3, "{z:full}{s6!}{pt}Frenzy again. Still nothing close. F4. {s7}Knight C6. {s8}G4. {s9!}{sf:another one.}Knight takes G4. {s10!}{pt}Frenzy. C4. {s11}D6. {s12}F5. {s13}Bishop D7.")],
    [('g5e', .6, "{z:full}{s14!}{pt}Frenzy. The Megalodon moves to C2. {s15}Queen C8. {s16}Then to E4. {s17!}{sf:free pawn.}And the bishop takes F5. Right in front of it."),
     ('g5f', .3, "{z:f5,1.5}{s18!}{pt}Feeding frenzy! The Megalodon {bite}{t:MEGA BITE!|A5|150|top|1.3}{sf:!my bishop?!}bites the bishop. Now it's my great white! {s19}But their queen takes it."),
     ('g5g', .3, "{z:f5,1.5}{s20!}{t:THE QUEEN!!|GOLD|190|botl|1.8}{sf:!WAIT!}So the Megalodon just eats their queen. A normal move!")],
    [('g5h', .6, "{z:full}{s21}Knight E5. {s22!}{pt}Frenzy! {bite}That knight is mine now. {s23!}{sf:remove it.}And D takes E5. They eat their own knight. {s24}H3. {s25}G6."),
     ('g5i', .3, "{z:g6,1.5}{s26!}{pt}Frenzy! {bite}The pawn on G6 becomes a spinner shark. {s27}H takes G6. {s28}The Megalodon swims back to E4. {s29}A5."),
     ('g5j', .3, "{z:e5,1.5}{s30!}{pt}Frenzy! {bite}Now the pawn on E5 is mine. {s31}E6. {s32}F4. {s33!}{sf:defend the king.}Bishop G7. Two squares from my new shark.")],
    [('g5k', .3, "{z:g7,1.5}{s34!}{pt}Feeding frenzy! Stockfish's own pawn {lunge}{t:LEAP!|A1|160|top|1.2}{sf:!WHAT?!}leaps onto its own bishop! {s35}Rook G8. {s36}The Megalodon takes C7."),
     ('g5l', .6, "{z:full}{s37}Knight D8. {s38!}{pt}Frenzy! {bite}That knight is mine. {s39}Rook takes it. {calm}{score}And now, for the first time, {t:WE'RE AHEAD!|GRN|120|top|1.6}we're ahead. {s40}C5. {s41}Rook takes G7. And look {hi:d8 e8|A5|1.6}where the king is."),
     ('g5m', .3, "{z:d8,1.6}{s42!}{pt}Feeding frenzy! {bite}{sf:!...}The Megalodon bites the rook on D8. Now it's my rook, right next to the king. {t:CHECKMATE!|GOLD|190|botl|2.4}Checkmate!")],
]
REP5 = [
    [('e5a', .9, "Stage five. {stamp:WE WON!}We won! {got}We actually beat Stockfish."),
     ('e5b', .25, "Stockfish lost its queen, a rook, two bishops, two knights and three pawns. Six of them were bitten to my side. And the Megalodon {lost}was never caught."),
     ('e5c', .35, "The trick? {note:STOCKFISH'S OWN PIECES BEAT IT|GOLD}Stockfish's own pieces beat it."),
     ('e5d', .3, "Now imagine {note:NEXT: ALL THE SHARKS|GRN}all the sharks at once.")],
]

GAME6 = [
    [('g6a', .7, "{plan}The plan? {pl:STAY OFF DRY LAND|SIL}Stay off dry land,"),
     ('g6b', .2, "{pl:EAT EVERYTHING ELSE|GRN}and eat everything else.{planend}")],
    [('g6c', .6, "{z:full}{s0}Hammerhead to F3. {s1!}{sf:normal opening.}Knight F6. {s2!}{pt}Feeding frenzy already. My other hammerhead goes to A3. {s3}C5. {s4}Knight G5. {s5}D5. And now, {hi:f7 d8 b7|A2|1.6}look."),
     ('g6d', .3, "{z:d8,1.4}{s6!}{pt}Feeding frenzy! {hunt}F7, {hunt}{t:THE QUEEN!!|GOLD|180|botl|1.6}{sf:!NO!}the queen, {hunt}B7! But B7 was a {burn}{sf:!heh.}sand pawn. My hammerhead is beached.")],
    [('g6e', .6, "{z:full}{score}Still worth it. Now we're {t:5 POINTS AHEAD|GRN|110|top|1.6}about five points ahead. {s7}E5. {s8}D3. {s9}C4. {s10!}{pt}Frenzy. F3. {s11}Bishop C5. {s12}G3. {s13}Stockfish castles."),
     ('g6f', .3, "{z:c4,1.5}{s14!}{pt}Shark attack, and my spinner on A2 can't resist. It {lunge}leaps onto C4. A {burn}{sf:!heh.}sand pawn. Beached.")],
    [('g6g', .6, "{z:full}{s15}Knight C6. {s16}My last hammerhead swims to B5. {s17}Rook B8. And now, {hi:a7 c6 b8|A2|1.6}look."),
     ('g6h', .3, "{z:c6,1.4}{s18!}{pt}Feeding frenzy! {hunt}A7, {hunt}the knight, {hunt}{t:THE ROOK!|GOLD|160|botl|1.4}{sf:!stop!}and the rook! But A7 was sand too. {burn}Beached.")],
    [('g6i', .6, "{z:full}{s19}King H8. {s20}F4. {s21}E takes F4. {s22!}{pt}Frenzy, but my great white just takes it back. No power, so the sand can't hurt it. {s23}Knight G4. {s24}B3. {s25!}{sf:check!}Bishop F2, check."),
     ('g6j', .3, "{z:f2,1.5}{s26!}{pt}Feeding frenzy! The spinner on H2 {lunge}{t:LEAP!|A1|160|top|1.2}eats the bishop. {s27}Knight takes F2. {s28}E3. {s29!}{sf:free rook.}And the knight grabs my tiger shark in the corner.")],
    [('g6k', .6, "{z:full}{s30!}{pt}Frenzy. B4. {s31}D4. {s32}The Megalodon rises to F3. {s33!}{sf:escape.}And the knight jumps back to F2. Right next to it."),
     ('g6l', .3, "{z:f2,1.5}{s34!}{pt}Feeding frenzy! {bite}{t:MEGA BITE!|A5|150|top|1.3}That knight is mine now. {s35}Bishop D7. {s36}My last tiger shark goes to A8. {s37!}{sf:block.}Bishop E8. And {hi:a8 e8 f8|A4|1.6}look at that row.")],
    [('g6m', .3, "{z:e8,1.3}{s38!}{pt}Feeding frenzy! The tiger shark torpedoes. {rampage}The bishop, {rampage}{t:THE ROOK!|GOLD|160|bot|1.4}{sf:!...}the rook, and it lands on F8, staring down the king. {t:CHECKMATE!|GOLD|190|botl|2.4}Checkmate!")],
]
REP6 = [
    [('e6a', .9, "{stamp:WE WON!}We did it. {got}We beat Stockfish eighteen. With sharks from the bottom of the ocean."),
     ('e6b', .25, "Stockfish lost twelve pieces, including the queen. We lost {lost}six."),
     ('e6c', .35, "And dry land? {note:DRY LAND GOT 3 SHARKS|SIL}It beached three of my sharks. But it wasn't enough.")],
]

OUTRO = [
    [('o1', .5, "{k:which}So, which shark was the best? The {k:n1}spinner sharks, the {k:n2}hammerheads, the {k:n3}great whites, the {k:n4}tiger sharks, or {k:n5}the Megalodon? Tell me in the comments."),
     ('o2', .3, "And {k:sub}subscribe, so you don't miss the next one. {k:growl}Wait. What's that fin in the water?")],
]
