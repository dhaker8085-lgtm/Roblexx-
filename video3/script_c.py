"""Script part C (mutant video): stages 5 and 6 and the outro. Game lines are written from the verified logs (game/moves_5-6.txt)."""

GAME5 = [
    [('g5a', .7, "{plan}The plan? {pl:BITE EVERYTHING|A5}Bite everything,"),
     ('g5b', .2, "{pl:BUILD MY OWN ARMY|GRN}and build my own army.{planend}")],
    [('g5c', .6, "{z:full}{s0}B3. {s1}D6. {s2!}{pt}Meltdown, but nothing to bite yet. A4. {s3}Knight F6. {s4}G4. {s5}H5. {s6!}{pt}Meltdown again. D3. {s7!}{sf:free pawn.}Bishop takes G4."),
     ('g5d', .3, "{z:full}{s8}The Radiation Queen comes out to B1. {s9}Knight D7. {s10!}{pt}Meltdown. Queen C1. {s11}Rook H6. {s12}Queen G5. {s13!}{sf:attack the queen.}Rook G6. Right next to her.")],
    [('g5e', .3, "{z:g6,1.5}{s14!}{pt}Meltdown! The queen {bite}{t:MUTATED!|A5|150|top|1.3}{sf:!my rook?!}bites the rook. Now it's my brute! {s15}E6. {s16}It eats G7. {s17}Queen E7. And {hi:f7 e7 d7 a7|A4|1.6}look at that row."),
     ('g5f', .3, "{z:d7,1.3}{s18!}{pt}Meltdown! Stockfish's own rook smashes {rampage}F7, {rampage}{t:THE QUEEN!!|GOLD|180|botl|1.6}{sf:!WAIT!}the queen, {rampage}the knight, {rampage}C7, {rampage}B7, {rampage}A7! {t:6 IN ONE RUN!|A4|130|top|1.4}Six in one run! {s19}The other rook takes it.")],
    [('g5g', .6, "{z:full}{calm}{score}And now, for the first time, {t:WE'RE AHEAD!|GRN|120|top|1.6}we're ahead. {s20}My queen eats the knight on F6. {s21}Bishop G7. {s22!}{pt}Meltdown! {bite}That bishop is mine now. {s23}Rook F7. {s24}Queen G6. {s25}Bishop F5."),
     ('g5h', .3, "{z:f5,1.5}{s26!}{pt}Meltdown! {bite}The other bishop mutates too. {s27}E takes F5. They eat their own bishop. {s28}Queen E6, check. {s29!}{sf:block.}Rook E7."),
     ('g5i', .3, "{z:e7,1.5}{s30!}{pt}Meltdown! {bite}{t:MUTATED!|A5|150|top|1.3}{sf:!...}The last rook is mine. {s31}King D8. {s32}My new bishop goes to H6. {s33}D5. {s34!}{pt}Meltdown, but she doesn't even need it. The Radiation Queen lands on D7. {t:CHECKMATE!|GOLD|190|botl|3.2}Checkmate!")],
]
REP5 = [
    [('e5a', .9, "Stage five. {stamp:WE WON!}We won! {got}We actually beat Stockfish."),
     ('e5b', .25, "Stockfish lost its queen, two rooks, two bishops, two knights and five pawns. Four of them were mutated to my side. And the Radiation Queen {lost}was never caught."),
     ('e5c', .35, "The trick? {note:STOCKFISH'S OWN PIECES BEAT IT|GOLD}Stockfish's own pieces beat it."),
     ('e5d', .3, "Now imagine {note:NEXT: ALL THE MUTANTS|GRN}all the mutants at once.")],
]

GAME6 = [
    [('g6a', .7, "{plan}The plan? {pl:STAY AWAY FROM LEAD|SIL}Stay away from lead,"),
     ('g6b', .2, "{pl:EAT EVERYTHING ELSE|GRN}and eat everything else.{planend}")],
    [('g6c', .6, "{z:full}{s0}A hound jumps to C3. {s1!}{sf:normal opening.}D5. And {hi:d5 c7 a8|A2|1.6}look."),
     ('g6d', .3, "{z:c7,1.4}{s2!}{pt}Meltdown already! {hunt}D5, {hunt}C7, {hunt}{t:THE ROOK!|GOLD|160|botl|1.4}{sf:!stop!}the rook! But two of those bites were lead. {burn}{sf:!heh.}The lead kicks in, and on A8 it shuts down.")],
    [('g6e', .6, "{z:full}{score}Still worth it. Now we're {t:3 POINTS AHEAD|GRN|110|top|1.6}about three points ahead. {s3}E5. {s4}D3. {s5}Knight C6. {s6!}{pt}Meltdown. C3. {s7}Knight F6. {s8}My other hound jumps to F3. {s9}Bishop C5. And {hi:e5 c6 d8|A2|1.6}look."),
     ('g6f', .3, "{z:c6,1.4}{s10!}{pt}Meltdown! {hunt}E5, {hunt}the knight, {hunt}{t:THE QUEEN!!|GOLD|180|botl|1.6}{sf:!NO!}the queen! But E5 was lead. {burn}Shut down.")],
    [('g6g', .6, "{z:full}{s11}Stockfish castles. {s12}F3. {s13}Bishop F5. And {hi:c3 c5|A1|1.4}look at C5."),
     ('g6h', .3, "{z:c5,1.5}{s14!}{pt}Meltdown! The rat on C3 {lunge}{t:BISHOP!|GOLD|140|top|1.2}eats the bishop. {s15}Knight D7. {s16}Queen D2. {s17}Knight takes C5."),
     ('g6i', .3, "{z:f5,1.5}{s18!}{pt}Meltdown! The rat on D3 {lunge}{t:BISHOP!!|GOLD|160|top|1.2}{sf:!not again!}eats the other bishop. {s19}Rook E8. {s20}The Radiation Queen goes to D5. {s21}B6.")],
    [('g6j', .3, "{z:c5,1.5}{s22!}{pt}Meltdown! {bite}{t:MUTATED!|A5|150|top|1.3}The knight is mine. {s23!}{sf:remove it.}B takes C5. {score}Now we're {t:11 POINTS AHEAD|GRN|110|top|1.6}about eleven points ahead."),
     ('g6k', .6, "{z:full}{s24}A3. {s25}A5. {s26}{pt}Meltdown, nothing to bite. A brute steps to A2. {s27}H5. {s28}The queen takes C5. {s29}A4. {s30}{pt}Meltdown. Queen A5. {s31}Rook C8."),
     ('g6l', .3, "{z:full}{s32}A prophet comes out to F4. {s33}G5. {s34}{pt}Meltdown. It just takes G5, a normal move, so the lead can't hurt it. {s35}H4. {s36}The queen takes A4. {s37}F6.")],
    [('g6m', .3, "{z:g5,1.4}{s38!}{pt}Meltdown! The prophet {howl}{t:TOXIC CLOUD!|A3|150|top|1.3}{sf:!can't move!}freezes two pawns. {s39}Rook F8. {s40}The queen slides to D7. {s41!}{sf:hide.}King H8."),
     ('g6n', .3, "{z:h4,1.5}{s42!}{pt}Meltdown! My rat {lunge}eats H4. A lead pawn. {burn}{sf:!heh.}Shut down. But look. {s43!}{sf:...}King G8. The H file is wide open."),
     ('g6o', .3, "{z:h7,1.5}{s44!}The Radiation Queen flies to H7. {t:CHECKMATE!|GOLD|190|botl|3.2}Checkmate!")],
]
REP6 = [
    [('e6a', .9, "{stamp:WE WON!}We did it. {got}We beat Stockfish eighteen. With mutants from a secret lab."),
     ('e6b', .25, "Stockfish lost thirteen pieces, including the queen. We lost {lost}four."),
     ('e6c', .35, "And the lead? {note:LEAD SHUT DOWN 3 MUTANTS|SIL}It shut down three of my mutants. But it wasn't enough.")],
]

OUTRO = [
    [('o1', .5, "{k:which}So, which mutant was the best? The {k:n1}glowing rats, the {k:n2}two-headed hounds, the {k:n3}toxic prophets, the {k:n4}mutant brutes, or {k:n5}the Radiation Queen? Tell me in the comments."),
     ('o2', .3, "And {k:sub}subscribe, so you don't miss the next one. {k:growl}Wait. Why is tube six glowing?")],
]
