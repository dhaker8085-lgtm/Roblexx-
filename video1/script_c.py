"""Script part C (spider video): stages 5 and 6 and the outro. Game lines are written from the verified logs (game/game5-6.json)."""

GAME5 = [
    [('g5a', .7, "{plan}The plan? {pl:BITE EVERYTHING|A5}Bite everything,"),
     ('g5b', .2, "{pl:BUILD MY OWN ARMY|GRN}and build my own army.{planend}")],
    [('g5c', .6, "{z:full}{s0}The Goliath Queen crawls to A1. {s1}D6. {s2!}{pt}Feeding frenzy, but nothing to bite yet. E4. {s3}Knight H6. {s4}She moves to C1. {s5}Knight C6."),
     ('g5d', .3, "{z:full}{s6!}{pt}Frenzy again. Still nothing. B4. {s7}Rook G8. {s8}G4. {s9!}{sf:free pawn.}Bishop takes G4. {s10!}{pt}Frenzy. D4. {s11!}{sf:another one.}Knight takes D4. {s12}And the queen climbs to F4. Right next to that bishop.")],
    [('g5e', .3, "{z:g4,1.5}{s13}F6. {s14!}{pt}Feeding time! The Goliath Queen {bite}{t:BITTEN!|A5|180|bot|1.2}{sf:!my bishop?!}bites the bishop. Now it's my black widow!"),
     ('g5f', .5, "{z:full}{s15!}{sf:got it.}The knight takes it back. {s16}C3. {s17!}{sf:centre knight.}And the knight jumps to E5. Next to the queen again."),
     ('g5g', .3, "{z:e5,1.5}{s18!}{pt}Frenzy! {bite}{t:BITTEN!|A5|170|bot|1.2}The knight is mine. {s19!}{sf:check.}Knight C2, check. {s20}King F1. {s21}And F takes E5. They eat their own knight.")],
    [('g5h', .6, "{z:e5,1.5}{s22!}{pt}Frenzy again, so she {bite}{t:BITTEN!|A5|170|bot|1.2}bites pawn E5. Now it's a jumping spider. {s23}Queen D7. {s24}King G1. {s25!}{sf:attack.}And their queen comes to E6. Right next to my new spider."),
     ('g5i', .3, "{z:e6,1.6}{s26!}{pt}Feeding time! The jumping spider {lunge}{t:THE QUEEN!!|GOLD|190|botl|1.8}{sf:!WHAT?!}pounces on the queen! Stockfish's own pawn just ate its own queen!")],
    [('g5j', .6, "{z:full}{calm}{score}And now Stockfish is only {t:3 POINTS AHEAD|GOLD|110|top|1.6}about three points ahead. {s27!}{sf:king safety.}It castles long. {s28}My queen goes to F7. {s29}Rook H8."),
     ('g5k', .3, "{z:f8,1.5}{s30!}{pt}Feeding time! {bite}The bishop on F8 is mine. {s31}The rook takes it. {s32}So my queen takes E7. {s33!}{sf:defend.}Rook F6. And look {hi:e7 d8 c8|A5|1.6}where the king is hiding."),
     ('g5l', .3, "{z:d8,1.6}{s34!}{pt}Feeding time! {bite}{t:BITTEN!|A5|180|bot|1.4}{sf:!...}She bites the rook on D8. Now it's my rook, right next to the king. {t:CHECKMATE!|GOLD|190|botl|2.4}Checkmate!")],
]
REP5 = [
    [('e5a', .9, "Stage five. {stamp:WE WON!}We won! {got}We actually beat Stockfish."),
     ('e5b', .25, "Stockfish lost its queen, a rook, two bishops, a knight and two pawns. Five of them were bitten to my side. And the Goliath Queen {lost}was never caught."),
     ('e5c', .35, "The trick? {note:STOCKFISH'S OWN PIECES BEAT IT|GOLD}Stockfish's own pieces beat it."),
     ('e5d', .3, "Now imagine {note:NEXT: ALL THE SPIDERS|GRN}all the spiders at once.")],
]

GAME6 = [
    [('g6a', .7, "{plan}The plan? {pl:DON'T TOUCH THE SPRAY PAWNS|SIL}Don't touch the spray pawns,"),
     ('g6b', .2, "{pl:EAT EVERYTHING ELSE|GRN}and eat everything else.{planend}")],
    [('g6c', .6, "{z:full}{s0}C3. {s1!}{sf:normal opening.}E5. {s2!}{pt}Feeding frenzy already, but nothing is close. Knight H3. {s3}D5. {s4}B3. {s5}Knight C6."),
     ('g6d', .3, "{z:full}{s6!}{pt}Frenzy again. My black widow comes out to A3. {s7!}{sf:trade.}And their bishop takes her. {s8}My trapdoor spider takes back. {s9!}{sf:another one.}And their other bishop takes my other trapdoor spider on H3.")],
    [('g6e', .3, "{z:h3,1.5}{s10!}{pt}Feeding time! The jumping spider on H2 {lunge}{t:POUNCE!|A1|160|bot|1.2}{sf:!again?!}pounces on that bishop."),
     ('g6f', .5, "{z:full}{s11}Queen D6. {s12}My trapdoor spider sneaks to B5. {s13!}{sf:safe now.}Queen E7. And now, {hi:a7 c6 e7|A2|1.6}look.")],
    [('g6g', .3, "{z:c6,1.4}{s14!}{pt}Feeding time! {hunt}A7, {hunt}the knight, {hunt}{t:THE QUEEN!!|GOLD|180|botl|1.6}{sf:!NO!}and the queen! But A7 was a {burn}{sf:!heh.}spray pawn. My spider gets sprayed."),
     ('g6h', .5, "{z:full}{score}Still worth it. Now we're {t:7 POINTS AHEAD|GRN|110|top|1.6}about seven points ahead. {s15}Knight F6. {s16}Rook C1. {s17!}{sf:free pawn.}Rook takes A2.")],
    [('g6i', .3, "{z:a2,1.5}{s18!}{pt}Feeding time! The jumping spider on B3 {lunge}{t:THE ROOK!|GOLD|160|botl|1.4}eats the rook! {s19}Stockfish castles. {s20}Rook G1. {s21}Rook A8."),
     ('g6j', .5, "{z:full}{s22!}{pt}Feeding time. G4. {s23}Rook takes A2. {s24}Rook C2. {s25}Rook back to A8. {s26!}{pt}Feeding time, and my spider on C3 can't resist. It {lunge}pounces on E5. A {burn}{sf:!heh.}spray pawn. Sprayed.")],
    [('g6k', .5, "{z:full}{s27}D4. {s28}My rook takes C7. A normal move, so it's safe. {s29!}{sf:push.}D3. And now, look at {hi:f7 g7 h7|A4|1.6}that row."),
     ('g6l', .3, "{z:g7,1.3}{s30!}{pt}Feeding time! The tarantula stampedes. {rampage}F7, {rampage}G7, {rampage}{t:STAMPEDE!|A4|170|bot|1.4}H7! But all three were spray pawns. {burn}{sf:!heh heh.}Sprayed.")],
    [('g6m', .5, "{z:full}{s31}Knight D5. {s32}E takes D3. {s33!}{sf:check.}Rook E8, check. {s34!}{pt}Feeding time, but I have to block. Bishop E2. {s35}Knight F4. {s36}The Goliath Queen crawls to A4. {s37}Rook F8."),
     ('g6n', .3, "{z:f4,1.5}{s38!}{pt}Feeding time! The jumping spider on G4 {lunge}{t:POUNCE!|A1|160|bot|1.2}eats the knight. {s39!}{sf:!this is lost.}King F7. And Stockfish sees it. {t:MATE IS COMING|GRN|130|top|1.8}Checkmate is coming.")],
    [('g6o', .5, "{z:full}{s40!}{t:CHECK!|A5|130|bot|1.2}Queen D7, check. {s41}King F6. {s42!}{pt}Feeding time. My rook goes to G7. {s43}B6. {s44}Bishop G4. {s45!}{sf:!check!}Rook E8, check."),
     ('g6p', .3, "{z:e8,1.6}{s46!}{pt}Feeding time! The Goliath Queen {bite}{t:BITTEN!|A5|180|bot|1.3}{sf:!...}bites the rook. Now it's mine. {s47}B5. {s48!}And the new rook slides to F8. {t:CHECKMATE!|GOLD|190|botl|2.4}Checkmate!")],
]
REP6 = [
    [('e6a', .9, "{stamp:WE WON!}We did it. {got}We beat Stockfish eighteen. With spiders from my attic."),
     ('e6b', .25, "Stockfish lost fourteen pieces, including the queen. We lost {lost}seven spiders."),
     ('e6c', .35, "And the bug spray? {note:THE SPRAY GOT 3 SPIDERS|SIL}It got three of my spiders. But it wasn't enough.")],
]

OUTRO = [
    [('o1', .5, "{k:which}So, which spider was the best? The {k:n1}jumping spiders, the {k:n2}trapdoor spiders, the {k:n3}black widows, the {k:n4}tarantulas, or {k:n5}the Goliath Queen? Tell me in the comments."),
     ('o2', .3, "And {k:sub}subscribe, so you don't miss the next one. {k:growl}Wait. Why is there a web on my camera?")],
]
