"""Script part A: intro (with the threat-file hook), rules, stage cards with real shark facts, power explanations,
subscribe break. Markers are explained at the top of render.py."""

INTRO = [
    [('i1', .3, "Last week, a fishing boat pulled something strange {k:hook0}out of the ocean. {k:hook}From the very bottom."),
     ('i2', .35, "{k:normal}An old chessboard. {k:eyes}Then a fin came up out of the water. {k:big}And then a really big one.")],
    [('i3', .45, "{k:transform}So I kept every shark on that board, {k:change}and turned them into my chess pieces.")],
    [('i4', .4, "{k:pawns}The spinner sharks {k:lunge}leap in any direction, right over anything."),
     ('i5', .4, "{k:knight}The hammerhead {k:hunt}strikes three times in one turn."),
     ('i6', .4, "{k:bishop}When the great white {k:howl2}circles, {k:freeze}nobody dares to move."),
     ('i7', .4, "{k:rook}The tiger shark {k:rampage}torpedoes through everything in a line."),
     ('i8', .4, "{k:queen}And the Megalodon? One {k:bite}bite, {k:turn}and your piece fights for me.")],
    [('i9', .5, "{k:sf}Stockfish took one look at the board, {k:err}and crashed. Error: piece has fins."),
     ('i9b', .45, "{k:file}So I made a threat file. Spinner sharks, {k:f1}low. Hammerheads, {k:f2}medium. Great whites, {k:f3}high. "
                  "Tiger sharks, {k:f4}severe. And the Megalodon? {k:f5}Extreme. {k:classified}Classified."),
     ('i10', .5, "{k:so}So tonight, we find out. Can sharks {k:beat}beat Stockfish eighteen, one of the strongest chess engines in the world?"),
     ('i11', .45, "{k:but}But in the final battle, Stockfish brings the one thing every shark fears. {k:silver}Dry land.")],
]

RULES = [
    [('r1', .1, "Here's how it works. {k:sf}Stockfish can't see sharks."),
     ('r2', .12, "We see {k:monster}a spinner shark."),
     ('r3', .12, "Stockfish sees {k:normal}a normal pawn."),
     ('r4', .35, "{k:meter}And the sharks only attack when there's blood in the water. On {k:third}every third move, it's a shark attack. {k:wait}The rest of the time, it's just normal chess.")],
    [('r5', .35, "The sharks come in {k:five}five stages. {k:first}Spinner sharks first. {k:last}The Megalodon last."),
     ('r6', .3, "{k:each}Each stage, I get my {k:king}king, my {k:pawns}pawns, and only the {k:newest}newest sharks."),
     ('r7', .2, "And in the {k:final}final battle, I get {k:all}all of them, at once.")],
]

CARDS = {1: ['threat level: low', 'found in: every pawn', 'small. fast. flies out of the water.'],
         2: ['threat level: medium', 'found in: both knights', 'it sees you from every side.'],
         3: ['threat level: high', 'found in: both bishops', 'when it circles, freeze.'],
         4: ['threat level: severe', 'found in: both rooks', 'do not stand in a line.'],
         5: ['threat level: extreme', 'found in: the queen', 'one bite. you swim for her now.']}

CARD1 = [[('c1a', .5, "{k:stage}Stage one."), ('c1b', .25, "{k:name}The spinner sharks!"),
          ('c1c', .9, "{k:fact}Spinner sharks shoot straight up through a school of fish, spinning as they go. They're so fast they fly right out of the water.")]]
CARD2 = [[('c2a', .5, "{k:stage}Stage two. Look around you."), ('c2b', .25, "{k:name}The hammerheads!"),
          ('c2c', .9, "{k:fact}A hammerhead's wide head puts its eyes far apart, so it can see almost all the way around itself. You can't sneak up on it.")]]
CARD3 = [[('c3a', .5, "{k:stage}Stage three. Don't move."), ('c3b', .25, "{k:name}The great whites!"),
          ('c3c', .9, "{k:fact}Great whites can feel the tiny electric signals that every living animal gives off. You can hide from its eyes, but not from that.")]]
CARD4 = [[('c4a', .5, "{k:stage}Stage four. Don't stand in a line."), ('c4b', .25, "{k:name}The tiger sharks!"),
          ('c4c', .9, "{k:fact}Tiger sharks eat almost anything. Scientists have found tires, license plates and cans inside their stomachs.")]]
CARD5 = [[('c5a', .5, "{k:stage}Stage five. The boss."), ('c5b', .3, "{k:name}The Megalodon!"),
          ('c5c', .9, "{k:fact}The Megalodon was real. It lived millions of years ago, it was up to about eighteen meters long, and its teeth were as big as your hand."),
          ('c5d', .5, "And from now on, it gets worse. {k:dark}{t:FEEDING FRENZY|VIOL|100|top|2.2}A shark attack comes every other move.")]]
CARD6 = [[('c6a', .6, "Everybody is here. Eight {k:m1}spinner sharks, two {k:m2}hammerheads, two {k:m3}great whites, two {k:m4}tiger sharks, and the {k:all}Megalodon."),
          ('c6b', .6, "{k:dark}In a feeding frenzy. This is the {k:name}final battle."),
          ('c6c', 1.2, "{k:silver}But Stockfish came prepared. All eight of its pawns are {k:burn}standing on dry land.")]]

POW1 = [
    [('p1a', 2.2, "{k:a}{z:e4,1.62,.7}Normally, a spinner shark {t:MOVES LIKE A PAWN|WHITE|92}moves like a normal pawn."),
     ('p1b', .15, "But in a {k:a0}shark attack, it can {k:a1}{t:LEAP!|A1|170|bot|1.3}leap."),
     ('p1c', .2, "{t:1 OR 2 SQUARES, ANY DIRECTION|WHITE|80|top|2.2}One or two squares in any direction, {k:a2}right over anything in the way.")],
]
POW2 = [
    [('p2a', 2.2, "{k:a}{z:e5,1.25,.7}The hammerhead {t:MOVES LIKE A KNIGHT|WHITE|92|top}moves like a knight."),
     ('p2b', .15, "But in a {k:a0}shark attack, it can {t:CHAIN STRIKE!|A2|160|top|1.3}chain strike:"),
     ('p2c', .2, "{k:a1}bite, {k:a2}bite, {k:a3}bite. {t:UP TO 3 BITES IN 1 TURN|GOLD|96|bot|2}Up to three knight jumps in one turn, eating on every one.")],
]
POW3 = [
    [('p3a', 2.2, "{k:a}{z:d4,1.35,.7}The great white {t:MOVES LIKE A BISHOP|WHITE|92|top}moves like a bishop."),
     ('p3b', .15, "But in a {k:a0}shark attack, it {k:a1}{t:TERROR!|A3|170|bot|1.3}starts to circle."),
     ('p3c', .3, "The first enemy it sees on every diagonal {t:FROZEN FOR 2 MOVES|ICE|100|bot|2}is too scared to move, for two moves."),
     ('p3d', .3, "Stockfish wants to {hi:f6|RED|1.6}move its queen. {k:b}It can't. {k:b1}{t:THE KING MOVES INSTEAD|WHITE|80|bot|1.6}It's frozen in fear.")],
]
POW4 = [
    [('p4a', 2.2, "{k:a}{z:full}The tiger shark {t:MOVES LIKE A ROOK|WHITE|92|bot}moves like a rook."),
     ('p4b', .15, "But in a {k:a0}shark attack, it can {t:TORPEDO!|A4|170|top|1.3}torpedo:"),
     ('p4c', .2, "full speed in a straight line, and it {k:a1}eats {k:a2}every {k:a3}enemy in the way.")],
]
POW5 = [
    [('p5a', 2.2, "{k:a}{z:d5,1.2,.7}The Megalodon moves like a queen. But in a {k:a0}shark attack, it can {k:a1}{t:MEGA BITE!|A5|170|bot|1.3}bite."),
     ('p5b', .3, "Whatever it bites {t:JOINS MY SIDE|GOLD|130|top|2}joins my side, as a shark."),
     ('p5c', .4, "That rook is a tiger shark now. It even gets {t:ITS OWN POWER|A4|100|top|1.8}its own power.")],
]
POW6 = [
    [('p6a', 2.2, "{k:a}{z:e4,1.5,.7}Here's how dry land works. {t:EVERY PAWN = DRY LAND|SIL|100|top|1.8}Every one of Stockfish's pawns is standing on sand."),
     ('p6b', .15, "If a shark uses its power on one, {k:a1}{t:BEACHED!|RED|150|bot|1.6}it gets beached."),
     ('p6c', .5, "{k:b}But outside a shark attack, my pieces are just pieces, so a normal capture {k:b1}{t:NORMAL MOVE = SAFE|GRN|120|top|1.6}is safe.")],
]

# short examples for the power scenes, played with the real rules (who, action): w = me, b = Stockfish
# n = my moves made before the example (with the 3-move cycle, n=2 means the first move is a power turn)
DEMOS = {
    1: [dict(at='a', fen='4k3/8/8/8/2rpP3/8/8/K7 w - - 0 1', kinds=dict(e4='pup'),
             steps=[('a1', 'w', ('lunge', 'e4-c4'), dict(off=-.1, pt=['a0'], lunge=['a2']))])],
    2: [dict(at='a', fen='k5r1/8/5n2/3p4/8/2N5/8/K7 w - - 0 1', kinds=dict(c3='prowler'),
             steps=[('a1', 'w', ('hunt', 'c3-d5-f6-g8'), dict(off=-.6, pt=['a0'], hunt=['a1', 'a2', 'a3']))])],
    3: [dict(at='a', fen='4k3/8/5q2/8/3B4/8/1n6/K7 w - - 0 1', kinds=dict(d4='howler'),
             steps=[('a1', 'w', ('howl', 'd4'), dict(off=-.5, pt=['a0'], howl=['a1'])),
                    ('b', 'b', 'e8d7', dict(off=.2))])],
    4: [dict(at='a', fen='4k3/r7/8/n7/p7/8/8/R5K1 w - - 0 1', kinds=dict(a1='brute'),
             steps=[('a1', 'w', ('rampage', 'a1-a7'), dict(off=-.6, pt=['a0'], rampage=['a1', 'a2', 'a3']))])],
    5: [dict(at='a', fen='4k3/8/8/3r4/3Q4/8/8/K7 w - - 0 1', kinds=dict(d4='alpha'),
             steps=[('a1', 'w', ('bite', 'd4-d5'), dict(off=-.6, pt=['a0'], bite=['a1']))])],
    6: [dict(at='a', fen='4k3/8/8/4p3/8/4P3/8/K7 w - - 0 1', kinds=dict(e3='pup'), silver=True, n=1, cycle=2,
             steps=[('a1', 'w', ('lunge', 'e3-e5'), dict(off=-.9, lunge=['a1']))]),
        dict(at='b', fen='4k3/8/8/3p4/4P3/8/8/K7 w - - 0 1', kinds=dict(e4='pup'), silver=True, n=0, cycle=2,
             steps=[('b1', 'w', ('move', 'e4d5'), dict(off=-.3))])],
}

CTA = [
    [('s1', .7, "Quick break! Two sharks are still {t:2 SHARKS ARE STILL HIDING|GOLD|86|top|4.6}hiding in the deep, and one of them is the Megalodon. After that, it's all of them, against {t:THEN: DRY LAND|SIL|90|top2|2.2}dry land."),
     ('s2', .3, "If you want to see that, hit {k:sub}subscribe. It's free, and it only bites during a shark attack.")],
]
