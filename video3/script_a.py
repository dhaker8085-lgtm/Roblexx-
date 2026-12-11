"""Script part A: the cinematic 3D intro hook (breach flash-forward, 3 days earlier, the lab, tube five), rules,
stage cards with real lab facts, power explanations, subscribe break. Markers are explained at the top of render.py."""

INTRO = [
    [('i0', .2, "{k:cold}Alarm. Sector seven. {k:cold2}Specimen five is out."),
     ('i0b', .25, "{k:earlier}Three days earlier."),
     ('i1', .3, "{k:gate}I got a job at a secret lab. There was only {k:rule}one rule. Never open tube five."),
     ('i2', .35, "{k:hall}Inside, there were five glass tubes. {k:normal}And in every tube, a chess piece. {k:eyes}Then they opened their eyes."),
     ('i3', .35, "{k:tube5}And tube five? {k:big}It was watching me. {k:crack}Then the glass cracked.")],
    [('i3b', .45, "{k:change}By morning, every piece in that lab was a mutant.")],
    [('i4', .4, "{k:pawns}Glowing rats {k:lunge}scurry in any direction, right over anything."),
     ('i5', .4, "{k:knight}The two-headed hound {k:hunt}bites three times in one turn."),
     ('i6', .4, "{k:bishop}When the toxic prophet {k:howl2}breathes, {k:freeze}nobody can move."),
     ('i7', .4, "{k:rook}The mutant brute {k:rampage}smashes through everything in a line."),
     ('i8', .4, "{k:queen}And the Radiation Queen? One {k:bite}touch, {k:turn}and your piece mutates to my side.")],
    [('i9', .5, "{k:sf}I plugged in Stockfish to test them. {k:err}It asked for a new computer."),
     ('i9b', .45, "{k:file}Here's the mutation file. Glowing rats, {k:f1}low. Hounds, {k:f2}medium. Prophets, {k:f3}high. "
                  "Brutes, {k:f4}severe. And the queen? {k:f5}Critical. {k:classified}Containment breach."),
     ('i10', .5, "{k:so}So tonight, we find out. Can mutants {k:beat}beat Stockfish eighteen, one of the strongest chess engines in the world?"),
     ('i11', .45, "{k:but}But in the final battle, Stockfish brings the one thing every mutant fears. {k:silver}Lead shielding.")],
]

RULES = [
    [('r1', .1, "Here's how it works. {k:sf}Stockfish can't see mutants."),
     ('r2', .12, "We see {k:monster}a glowing rat."),
     ('r3', .12, "Stockfish sees {k:normal}a normal pawn."),
     ('r4', .35, "{k:meter}And the mutants only wake up when the radiation spikes. On {k:third}every third move, it's a meltdown. {k:wait}The rest of the time, it's just normal chess.")],
    [('r5', .35, "The mutants come in {k:five}five stages. {k:first}Glowing rats first. {k:last}The Radiation Queen last."),
     ('r6', .3, "{k:each}Each stage, I get my {k:king}king, my {k:pawns}pawns, and only the {k:newest}newest mutants."),
     ('r7', .2, "And in the {k:final}final battle, I get {k:all}all of them, at once.")],
]

CARDS = {1: ['mutation level: low', 'found in: every pawn', 'small. fast. glows in the dark.'],
         2: ['mutation level: medium', 'found in: both knights', 'two heads. twice the bites.'],
         3: ['mutation level: high', 'found in: both bishops', 'do not breathe the cloud.'],
         4: ['mutation level: severe', 'found in: both rooks', 'do not stand in a line.'],
         5: ['mutation level: critical', 'found in: the queen', 'one touch. you are hers now.']}

CARD1 = [[('c1a', .5, "{k:stage}Stage one."), ('c1b', .25, "{k:name}The glowing rats!"),
          ('c1c', .9, "{k:fact}A rat's front teeth never stop growing. It has to keep chewing on things, just to keep them short.")]]
CARD2 = [[('c2a', .5, "{k:stage}Stage two. Count the heads."), ('c2b', .25, "{k:name}The two-headed hounds!"),
          ('c2c', .9, "{k:fact}Two-headed animals are real. Two-headed snakes have been found in the wild, and each head can have its own mind.")]]
CARD3 = [[('c3a', .5, "{k:stage}Stage three. Hold your breath."), ('c3b', .25, "{k:name}The toxic prophets!"),
          ('c3c', .9, "{k:fact}Tiny animals called tardigrades can survive doses of radiation that would kill a human many times over.")]]
CARD4 = [[('c4a', .5, "{k:stage}Stage four. Don't stand in a line."), ('c4b', .25, "{k:name}The mutant brutes!"),
          ('c4c', .9, "{k:fact}Nobody lives in the Chernobyl exclusion zone anymore. But wolves do. Lots of them.")]]
CARD5 = [[('c5a', .5, "{k:stage}Stage five. The boss."), ('c5b', .3, "{k:name}The Radiation Queen!"),
          ('c5c', .9, "{k:fact}Marie Curie studied radiation more than a hundred years ago. Her notebooks are still radioactive, so they're kept in lead boxes."),
          ('c5d', .5, "And from now on, it gets worse. {k:dark}{t:TOTAL MELTDOWN|VIOL|100|top|2.2}A meltdown comes every other move.")]]
CARD6 = [[('c6a', .6, "Everybody is here. Eight {k:m1}glowing rats, two {k:m2}hounds, two {k:m3}prophets, two {k:m4}brutes, and the {k:all}Radiation Queen."),
          ('c6b', .6, "{k:dark}In a total meltdown. This is the {k:name}final battle."),
          ('c6c', 1.2, "{k:silver}But Stockfish came prepared. All eight of its pawns are {k:burn}made of lead.")]]

POW1 = [
    [('p1a', 2.2, "{k:a}{z:e4,1.62,.7}Normally, a glowing rat {t:MOVES LIKE A PAWN|WHITE|92}moves like a normal pawn."),
     ('p1b', .15, "But in a {k:a0}meltdown, it can {k:a1}{t:SCURRY!|A1|170|bot|1.3}scurry."),
     ('p1c', .2, "{t:1 OR 2 SQUARES, ANY DIRECTION|WHITE|80|top|2.2}One or two squares in any direction, {k:a2}right over anything in the way.")],
]
POW2 = [
    [('p2a', 2.2, "{k:a}{z:e5,1.25,.7}The two-headed hound {t:MOVES LIKE A KNIGHT|WHITE|92|top}moves like a knight."),
     ('p2b', .15, "But in a {k:a0}meltdown, it can {t:DOUBLE BITE!|A2|160|top|1.3}double bite:"),
     ('p2c', .2, "{k:a1}bite, {k:a2}bite, {k:a3}bite. {t:UP TO 3 BITES IN 1 TURN|GOLD|96|bot|2}Up to three knight jumps in one turn, eating on every one.")],
]
POW3 = [
    [('p3a', 2.2, "{k:a}{z:d4,1.35,.7}The toxic prophet {t:MOVES LIKE A BISHOP|WHITE|92|top}moves like a bishop."),
     ('p3b', .15, "But in a {k:a0}meltdown, it {k:a1}{t:TOXIC CLOUD!|A3|170|bot|1.3}breathes out a toxic cloud."),
     ('p3c', .3, "The first enemy it sees on every diagonal {t:POISONED FOR 2 MOVES|ICE|100|bot|2}can't move, for two moves."),
     ('p3d', .3, "Stockfish wants to {hi:f6|RED|1.6}move its queen. {k:b}It can't. {k:b1}{t:THE KING MOVES INSTEAD|WHITE|80|bot|1.6}It's poisoned.")],
]
POW4 = [
    [('p4a', 2.2, "{k:a}{z:full}The mutant brute {t:MOVES LIKE A ROOK|WHITE|92|bot}moves like a rook."),
     ('p4b', .15, "But in a {k:a0}meltdown, it can {t:SMASH!|A4|170|top|1.3}smash:"),
     ('p4c', .2, "it charges in a straight line, and it {k:a1}flattens {k:a2}every {k:a3}enemy in the way.")],
]
POW5 = [
    [('p5a', 2.2, "{k:a}{z:d5,1.2,.7}The Radiation Queen moves like a queen. But in a {k:a0}meltdown, she can {k:a1}{t:MUTATE!|A5|170|bot|1.3}mutate."),
     ('p5b', .3, "Whatever she touches {t:JOINS MY SIDE|GOLD|130|top|2}joins my side, as a mutant."),
     ('p5c', .4, "That rook is a mutant brute now. It even gets {t:ITS OWN POWER|A4|100|top|1.8}its own power.")],
]
POW6 = [
    [('p6a', 2.2, "{k:a}{z:e4,1.5,.7}Here's how lead shielding works. {t:EVERY PAWN = LEAD|SIL|100|top|1.8}Every one of Stockfish's pawns is made of lead."),
     ('p6b', .15, "If a mutant uses its power on one, {k:a1}{t:SHUT DOWN!|RED|150|bot|1.6}the lead shuts it down."),
     ('p6c', .5, "{k:b}But outside a meltdown, my pieces are just pieces, so a normal capture {k:b1}{t:NORMAL MOVE = SAFE|GRN|120|top|1.6}is safe.")],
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
    [('s1', .7, "Quick break! Two mutants are still {t:2 MUTANTS ARE STILL IN THEIR TUBES|GOLD|86|top|4.6}in their tubes, and one of them is the Radiation Queen. After that, it's all of them, against {t:THEN: LEAD SHIELDING|SIL|90|top2|2.2}lead shielding."),
     ('s2', .3, "If you want to see that, hit {k:sub}subscribe. It's free, and it doesn't glow in the dark.")],
]
