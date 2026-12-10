"""Script part C (spider video): stages 5 and 6 and the outro. Game lines are written from the verified logs (game/game5-6.json)."""

GAME5 = [
    [('g5a', .7, "{plan}The plan? {pl:BITE EVERYTHING|A5}Bite everything,"),
     ('g5b', .2, "{pl:BUILD MY OWN ARMY|GRN}and build my own army.{planend}")],
    [('g5c', .6, "{z:full}{s0}The Goliath Queen crawls to A1. {s1}D6. {s2!}{pt}Feeding frenzy, but nothing to bite yet. E4. {s3}Knight H6. {s4}She moves to C1. {s5}Knight C6."),
     ('g5d', .3, "{z:full}{s6!}{pt}Frenzy again. Still nothing. B4. {s7}Rook G8. {s8}G4. {s9!}{sf:free pawn.}Bishop takes G4. {s10!}{pt}D4. {s11!}{sf:another one.}Knight takes D4. {s12}And the queen climbs to F4. Right next to that bishop.")],
    [('g5e', .3, "{z:g4,1.5}{s13}F6. {s14!}{pt}Feeding time! The Goliath Queen {bite}{t:BITTEN!|A5|180|bot|1.2}{sf:!my bishop?!}bites the bishop. Now it's my black widow!"),
     ('g5f', .5, "{z:full}{s15!}{sf:got it.}The knight takes it back. {s16}C3. {s17!}{sf:centre knight.}And the knight jumps to E5. Next to the queen again."),
     ('g5g', .3, "{z:e5,1.5}{s18!}{pt}Bite! {bite}{t:BITTEN!|A5|170|bot|1.2}The knight is mine. {s19!}{sf:check.}Knight C2, check. {s20}King F1. {s21}And F takes E5. They eat their own knight.")],
    [('g5h', .6, "{z:e5,1.5}{s22!}{pt}So she bites again. {bite}{t:BITTEN!|A5|170|bot|1.2}Pawn E5. Now it's a jumping spider. {s23}Queen D7. {s24}King G1. {s25!}{sf:attack.}And their queen comes to E6. Right next to my new spider."),
     ('g5i', .3, "{z:e6,1.6}{s26!}{pt}Feeding time! The jumping spider {lunge}{t:THE QUEEN!!|GOLD|190|botl|1.8}{sf:!WHAT?!}pounces on the queen! Stockfish's own pawn just ate its own queen!")],
    [('g5j', .6, "{z:full}{calm}{score}And now Stockfish is only {t:3 POINTS AHEAD|GOLD|110|top|1.6}about three points ahead. {s27!}{sf:king safety.}It castles long. {s28}My queen goes to F7. {s29}Rook H8."),
     ('g5k', .3, "{z:f8,1.5}{s30!}{pt}Bite! {bite}The bishop on F8 is mine. {s31}The rook takes it. {s32}So my queen takes E7. {s33!}{sf:defend.}Rook F6. And look {hi:e7 d8 c8|A5|1.6}where the king is hiding."),
     ('g5l', .3, "{z:d8,1.6}{s34!}{pt}Feeding time! {bite}{t:BITTEN!|A5|180|bot|1.4}{sf:!...}She bites the rook on D8. Now it's my rook, right next to the king. {t:CHECKMATE!|GOLD|190|botl|2.4}Checkmate!")],
]
REP5 = [
    [('e5a', .9, "Stage five. {stamp:WE WON!}We won! {got}We actually beat Stockfish."),
     ('e5b', .25, "Stockfish lost its queen, a rook, two bishops, a knight and two pawns. Five of them were bitten to my side. And the Goliath Queen {lost}was never caught."),
     ('e5c', .35, "The trick? {note:STOCKFISH'S OWN PIECES BEAT IT|GOLD}Stockfish's own pieces beat it."),
     ('e5d', .3, "Now imagine {note:NEXT: ALL THE SPIDERS|GRN}all the spiders at once.")],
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
    [('o1', .5, "{k:which}So, which spider was the best? The {k:n1}jumping spiders, the {k:n2}trapdoor spiders, the {k:n3}black widows, the {k:n4}tarantulas, or {k:n5}the Goliath Queen? Tell me in the comments."),
     ('o2', .3, "And {k:sub}subscribe, so you don't miss the next one. {k:growl}Wait. Why is there a web on my camera?")],
]
