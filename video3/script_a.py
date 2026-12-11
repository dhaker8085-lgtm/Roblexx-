"""Script part A: intro, rules, stage cards with real Moon facts, power explanations, subscribe break.
Markers are explained at the top of render.py."""

INTRO = [
    [('i1', .3, "There is a side of the Moon that you can {k:hook0}never see from Earth. {k:hook}People call it the dark side."),
     ('i2', .35, "Last night, I landed there, in a crater, {k:normal}and I found a chessboard. {k:eyes}And something was watching it. {k:big}Something big.")],
    [('i3', .45, "{k:transform}So I grabbed every monster up there, {k:change}and turned them into my chess pieces.")],
    [('i4', .4, "{k:pawns}The crater crawlers {k:lunge}jump in any direction, right over anything."),
     ('i5', .4, "{k:knight}The moon worm {k:hunt}tunnels, and bites three times in one turn."),
     ('i6', .4, "{k:bishop}The shadow walker {k:howl2}grabs your shadow, {k:freeze}and you can't move."),
     ('i7', .4, "{k:rook}The rock golem {k:rampage}rolls over everything in a line."),
     ('i8', .4, "{k:queen}And the Eclipse? It {k:bite}swallows a piece whole, {k:turn}and spits it out on my side.")],
    [('i9', .5, "{k:sf}Stockfish took one look at it, {k:err}and tried to call Houston."),
     ('i10', .5, "{k:so}So tonight, we find out. Can the dark side of the Moon {k:beat}beat Stockfish nineteen, the strongest chess engine in the world?"),
     ('i11', .45, "{k:but}But in the final battle, Stockfish brings the one thing these monsters can't stand. {k:silver}Sunlight.")],
]

RULES = [
    [('r1', .1, "Here's how it works. {k:sf}Stockfish can't see monsters."),
     ('r2', .12, "We see {k:monster}a crater crawler."),
     ('r3', .12, "Stockfish sees {k:normal}a normal pawn."),
     ('r4', .35, "{k:meter}And the monsters only wake up in the dark. On {k:third}every third move, the lights go out. {k:wait}The rest of the time, it's just normal chess.")],
    [('r5', .35, "The monsters come in {k:five}five stages. {k:first}Crawlers first. {k:last}The Eclipse last."),
     ('r6', .3, "{k:each}Each stage, I get my {k:king}king, my {k:pawns}pawns, and only the {k:newest}newest monsters."),
     ('r7', .2, "And in the {k:final}final battle, I get {k:all}all of them, at once.")],
]

CARDS = {1: ['danger level: 20%', 'found in: every pawn', 'small. fast. jumps everywhere.'],
         2: ['danger level: 40%', 'found in: both knights', 'it comes from below.'],
         3: ['danger level: 60%', 'found in: both bishops', 'do not let it touch your shadow.'],
         4: ['danger level: 80%', 'found in: both rooks', 'do not stand in a line.'],
         5: ['danger level: 100%', 'found in: the queen', 'it eats light. and pieces.']}

CARD1 = [[('c1a', .5, "{k:stage}Stage one."), ('c1b', .25, "{k:name}The crater crawlers!"),
          ('c1c', .9, "{k:fact}On the Moon, gravity is only about one sixth of Earth's. A small hop here would send you flying up there.")]]
CARD2 = [[('c2a', .5, "{k:stage}Stage two. Watch the ground."), ('c2b', .25, "{k:name}The moon worms!"),
          ('c2c', .9, "{k:fact}The far side of the Moon is covered in far more craters than the side we see, and it has almost none of the big dark plains.")]]
CARD3 = [[('c3a', .5, "{k:stage}Stage three. Stay out of the shadows."), ('c3b', .25, "{k:name}The shadow walkers!"),
          ('c3c', .9, "{k:fact}The Moon has almost no air, so its shadows are much darker than shadows on Earth.")]]
CARD4 = [[('c4a', .5, "{k:stage}Stage four. Don't stand in a line."), ('c4b', .25, "{k:name}The rock golems!"),
          ('c4c', .9, "{k:fact}Nobody saw the far side of the Moon until nineteen fifty-nine, when the Soviet probe Luna 3 took the first photos.")]]
CARD5 = [[('c5a', .5, "{k:stage}Stage five. The boss."), ('c5b', .3, "{k:name}The Eclipse!"),
          ('c5c', .9, "{k:fact}And here's the secret: the dark side isn't really dark. It gets just as much sunlight as our side. We just never see it, because the Moon always shows us the same face."),
          ('c5d', .5, "And from now on, it gets worse. {k:dark}{t:TOTAL DARKNESS|VIOL|100|left|2.2}The lights go out every other move.")]]
CARD6 = [[('c6a', .6, "Everybody is here. Eight {k:m1}crawlers, two {k:m2}worms, two {k:m3}shadow walkers, two {k:m4}golems, and the {k:all}Eclipse."),
          ('c6b', .6, "{k:dark}In total darkness. This is the {k:name}final battle."),
          ('c6c', 1.2, "{k:silver}But Stockfish came prepared. All eight of its pawns are {k:burn}full of sunlight.")]]

POW1 = [
    [('p1a', 2.2, "{k:a}{z:e4,1.62,.7}In the light, a crawler {t:MOVES LIKE A PAWN|WHITE|92}moves like a normal pawn."),
     ('p1b', .15, "But in the {k:a0}dark, it can {k:a1}{t:MOON JUMP!|A1|170|bot|1.3}moon jump."),
     ('p1c', .2, "{t:1 OR 2 SQUARES, ANY DIRECTION|WHITE|80|top|2.2}Low gravity. One or two squares in any direction, {k:a2}right over anything in the way.")],
]
POW2 = [
    [('p2a', 2.2, "{k:a}{z:d5,1.4,.7}The moon worm {t:MOVES LIKE A KNIGHT|WHITE|92|bot}moves like a knight."),
     ('p2b', .15, "But in the {k:a0}dark, it can {t:TUNNEL!|A2|170|bot|1.3}tunnel:"),
     ('p2c', .2, "{k:a1}bite, {k:a2}bite, {k:a3}bite. {t:UP TO 3 BITES IN 1 TURN|GOLD|96|top|2}Up to three knight jumps in one turn, eating on every one.")],
]
POW3 = [
    [('p3a', 2.2, "{k:a}{z:d4,1.35,.7}The shadow walker {t:MOVES LIKE A BISHOP|WHITE|92|bot}moves like a bishop."),
     ('p3b', .15, "But in the {k:a0}dark, it can {k:a1}{t:SHADOW GRIP!|A3|160|bot|1.3}grab shadows."),
     ('p3c', .3, "The first enemy it sees on every diagonal {t:FROZEN FOR 2 MOVES|ICE|100|top|2}can't move, for two moves."),
     ('p3d', .3, "Stockfish wants to {hi:f6|RED|1.6}move its queen. {k:b}It can't. {k:b1}Its shadow is stuck.")],
]
POW4 = [
    [('p4a', 2.2, "{k:a}{z:a4,1.4,.7}The rock golem {t:MOVES LIKE A ROOK|WHITE|92|bot}moves like a rook."),
     ('p4b', .15, "But in the {k:a0}dark, it can {t:ROLL!|A4|170|bot|1.3}roll:"),
     ('p4c', .2, "it curls into a boulder, and {k:a1}flattens {k:a2}every {k:a3}enemy in the way.")],
]
POW5 = [
    [('p5a', 2.2, "{k:a}{z:d5,1.4,.7}The Eclipse moves like a queen. But in the {k:a0}dark, it can {k:a1}{t:SWALLOW!|A5|170|bot|1.3}swallow."),
     ('p5b', .3, "Whatever it swallows {t:JOINS MY SIDE|GOLD|130|top|2}comes back out on my side, as a monster."),
     ('p5c', .4, "That rook is a rock golem now. It even gets {t:ITS OWN POWER|A4|100|top|1.8}its own power.")],
]
POW6 = [
    [('p6a', 2.2, "{k:a}{z:e4,1.5,.7}Here's how the sunlight works. {t:EVERY PAWN = SUNLIGHT|SIL|100|top|1.8}Every one of Stockfish's pawns is full of it."),
     ('p6b', .15, "If a monster uses its power on one, {k:a1}{t:IT BURNS!|RED|150|bot|1.6}it burns."),
     ('p6c', .5, "{k:b}In the light, my pieces are just pieces, so a normal capture {k:b1}{t:LIGHT = SAFE|GRN|120|top|1.6}is safe.")],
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
    [('s1', .7, "Quick break! Two monsters are still {t:2 MONSTERS ARE STILL HIDING|GOLD|86|top|4.6}hiding, and one of them is the Eclipse. After that, it's all of them, against {t:THEN: SUNLIGHT|SIL|90|top2|2.2}sunlight."),
     ('s2', .3, "If you want to see that, hit {k:sub}subscribe. It's free, and it only bites in the dark.")],
]
