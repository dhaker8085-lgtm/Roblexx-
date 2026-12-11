"""Script part C: stage 5, the final battle, reports and the outro. Every line was written from the verified game logs."""

GAME5 = [
    [('g5a', .7, "{plan}The plan? {pl:BITE EVERYTHING|A5}Bite everything,"),
     ('g5b', .2, "{pl:BUILD MY OWN ARMY|GRN}and build my own army.{planend}")],
    [('g5c', .6, "{z:full}{s0}Pawn A3. {s1}D5. {s2!}{pt}Blood moon, but nothing to bite yet. {s3}E5. My alpha {s4}goes to B3. {s5!}{sf:free pawn.}And their bishop takes A3."),
     ('g5d', .3, "{z:a3,1.5}{s6!}{pt}Blood moon! The alpha turns, and {bite}{t:BITE!|A5|180|bot|1.2}{sf:!my bishop?!}bites! That bishop is mine now. And it's a howler.")],
    [('g5e', .6, "{z:full}{s7}Knight C6. {s8}F3. {s9!}{sf:check.}Queen H4, check. {s10!}{pt}My king steps aside. {s11}Queen takes H2. My alpha {s12}takes D5. {s13!}{sf:queen back.}Queen H4."),
     ('g5f', .3, "{z:c6,1.5}{s14!}{pt}Blood moon! The alpha turns, and {bite}{t:BITE!|A5|180|bot|1.2}{sf:!not again!}bites the knight! Now it's a prowler.")],
    [('g5g', .6, "{z:full}{s15}Queen F6. And now, my bitten bishop does something crazy. {s16!}It walks right into the queen. {s17!}{sf:free bishop.}And Stockfish takes it."),
     ('g5h', .3, "{z:e7,1.4}It was a trap. {s18!}{pt}Blood moon! My bitten knight goes hunting. {hunt}{t:THE QUEEN!!|GOLD|180|botl|1.6}{sf:!WHAT?!}The queen, {hunt}the bishop, {hunt}and a pawn!")],
    [('g5i', .6, "{z:full}{calm}{s19}{sf:it's even.}The rook takes back. {score}And for the first time in this video, {t:WE'RE WINNING|GRN|130|top|1.8}the score is on our side. {s20}Check. {s21}King D8. {s22!}{pt}Check again. {s23}King E8. {s24}Takes E5, check. {s25}Knight E7."),
     ('g5j', .3, "{s26!}{pt}Queen takes C7. {s27}Rook A8. {s28}King F2. {s29!}{sf:I'll defend.}And the rook comes to D8, to defend."),
     ('g5k', .3, "{z:d8,1.6}Big mistake. {s30!}{pt}Blood moon. The alpha {bite}{t:BITE!|A5|190|bot|1.2}bites the rook. And now, Stockfish's own rook {t:CHECKMATE!|GOLD|180|botl|2.2}{sf:!...}gives checkmate!")],
]
REP5 = [
    [('e5a', .9, "Stage five. {stamp:WE WON!}We won! We actually beat Stockfish."),
     ('e5b', .25, "{got}Six pieces eaten, three bitten to my side, and the alpha {lost}survived."),
     ('e5c', .35, "And the last bite {note:THE CHECKMATE WAS A BITE|GOLD}was the checkmate."),
     ('e5d', .3, "Now imagine the {note:NEXT: THE WHOLE PACK|GRN}whole pack.")],
]

GAME6 = [
    [('g6a', .7, "{plan}The plan? {pl:DON'T TOUCH THE SILVER|SIL}Don't touch the silver,"),
     ('g6b', .2, "{pl:EAT EVERYTHING ELSE|GRN}and eat everything else.{planend}")],
    [('g6c', .6, "{z:full}{s0}Knight C3. {s1!}{sf:normal opening.}D5. And the blood moon is already up."),
     ('g6d', .3, "{z:c7,1.3}{s2!}{pt}My prowler can't help it. {hunt}D5, {hunt}C7, {hunt}{t:THE ROOK!|A2|150|bot|1.2}the rook! But two of those were {burn}{sf:!heh.}silver. It burns."),
     ('g6e', .3, "{z:full}My plan lasted {t:ONE MOVE|RED|120|top|1.5}one move. {s3}Knight C6. {s4}D4. {s5!}{sf:free pawn.}And their queen takes D4.")],
    [('g6f', .3, "{z:d4,1.5}{s6!}{pt}Blood moon! The pup on B2 {lunge}{t:THE QUEEN!!|GOLD|180|botl|1.6}{sf:!no!}leaps onto the queen!"),
     ('g6g', .5, "{z:full}{s7}Knight F6. {s8}Bishop E3. {s9}E5. {s10!}{pt}Blood moon. Another pup, {lunge}{t:LUNGE!|A1|160|bot|1.2}{sf:!again?!}another knight.")],
    [('g6h', .5, "{z:full}{s11}E4. My alpha {s12}goes to D5. {s13!}{sf:attack her.}Bishop E6. {s14!}{pt}Blood moon. She turns, and {bite}{t:BITE!|A5|170|bot|1.2}bites the other knight. But wait."),
     ('g6i', .3, "{z:d5,1.5}{danger}{s15!}{sf:got her.}The bishop takes {t:THE ALPHA!|RED|150|top|1.5}my alpha. {s16}Knight H3. {s17!}And the bishop eats the bitten knight too.")],
    [('g6j', .5, "{z:h8,1.5}{calm}{s18!}{pt}But remember that pup on F6? It turns, and {lunge}{t:NEW QUEEN!|GOLD|170|botl|1.6}{sf:!what?!}leaps onto the rook, on the last row. And becomes a queen!"),
     ('g6k', .5, "{z:full}{score}{s19}Bishop D5. {s20}Knight F4. {s21}Bishop C6. {s22!}{pt}Bishop C5. {s23!}{sf:!this is lost.}And Stockfish sees it. {t:WE'RE WINNING|GRN|130|top|1.8}It's losing.")],
    [('g6l', .5, "{ff:1}{s24}Queen takes F8. {s25}King C7. {s26!}{pt}Rook D1. {s27}Pawn B6. {s28}Check. {s29}Bishop blocks. {s30!}{pt}Takes, check. {s31}King B8. {s32}Knight H5. {s33}Pawn A6."),
     ('g6m', .3, "{ff:0}{z:b6,1.4}{s34!}{pt}And one last howl, just for fun. {howl}{t:HOWL!|A3|160|bot|1.2}Frozen. {s35}E3. {s36}Queen E7. {s37}Takes F2, check. {s38!}{pt}I take back. {s39}G6. {s40!}Rook D3."),
     ('g6n', .3, "{s41!}{sf:!...}It takes my knight. And {s42!}{pt}rook D8. {t:CHECKMATE!|GOLD|190|botl|2.4}Checkmate!")],
]
REP6 = [
    [('e6a', .9, "{stamp:WE WON!}We did it. We beat Stockfish nineteen. With werewolves."),
     ('e6b', .25, "Stockfish lost {got}nine pieces. We lost {lost}two pups, both prowlers, and the alpha."),
     ('e6c', .35, "And the silver? {note:SILVER GOT ONE WEREWOLF|SIL}It only got one werewolf. On move two.")],
]

OUTRO = [
    [('o1', .5, "{k:which}So, which werewolf was the best? The {k:n1}pups, the {k:n2}prowlers, the {k:n3}howlers, the {k:n4}brutes, or {k:n5}the alpha? Tell me in the comments."),
     ('o2', .3, "And {k:sub}subscribe, so you don't miss the next one. {k:growl}Wait. Is that another full moon?")],
]
