"""Script part A: intro, rules, stage cards with real wolf facts, power explanations, subscribe break.
Markers are explained at the top of render.py."""

INTRO = [
    [('i1', .35, "Last night was a full moon. And something {k:hook}howled inside my chess set."),
     ('i2', .4, "This morning, my pieces looked {k:normal}totally normal. {k:eyes}Except for their eyes."),
     ('i3', .45, "{k:transform}Every third move, the full moon comes out, {k:change}and my pieces turn into werewolves.")],
    [('i4', .5, "{k:pawns}The pawns {k:lunge}leap over anything."),
     ('i5', .45, "{k:knight}The knight bites {k:hunt}three times in one turn."),
     ('i6', .45, "{k:bishop}The bishop {k:howl2}howls, and the enemy {k:freeze}freezes in fear."),
     ('i7', .45, "{k:rook}The rook {k:rampage}eats everything in a line."),
     ('i8', .45, "{k:queen}And the queen? One {k:bite}bite, and {k:turn}you're on my side.")],
    [('i9', .6, "{k:so}Can five kinds of werewolves {k:beat}beat Stockfish nineteen, the strongest chess engine in the world?"),
     ('i10', .45, "{k:but}But in the final battle, Stockfish brings {k:silver}silver.")],
]

RULES = [
    [('r1', .1, "Here's the trick. {k:sf}Stockfish can't see werewolves."),
     ('r2', .12, "We see {k:monster}a werewolf."),
     ('r3', .12, "Stockfish sees {k:normal}a normal pawn."),
     ('r4', .35, "{k:meter}And the moon is only full on {k:third}every third move. {k:wait}The rest of the time, it's just normal chess.")],
    [('r5', .35, "The werewolves come in {k:five}five stages. {k:first}Pups first. {k:last}The alpha last."),
     ('r6', .3, "{k:each}Each stage, I get my {k:king}king, my {k:pawns}pawns, and only the {k:newest}newest werewolves."),
     ('r7', .2, "And in the {k:final}final battle, I get {k:all}all of them, at once.")],
]

CARDS = {1: ['werewolf level: 20%', 'found in: every pawn', 'small. hungry. bouncy.'],
         2: ['werewolf level: 40%', 'found in: both knights', 'never stops at one bite.'],
         3: ['werewolf level: 60%', 'found in: both bishops', 'you will hear it first.'],
         4: ['werewolf level: 80%', 'found in: both rooks', 'do not stand in a line.'],
         5: ['werewolf level: 100%', 'found in: the queen', 'one bite. you are hers.']}

CARD1 = [[('c1a', .5, "{k:stage}Stage one."), ('c1b', .25, "{k:name}The pups!"),
          ('c1c', .9, "{k:fact}Real wolf pups are born blind and deaf. Their eyes open after about two weeks. These ones can see just fine.")]]
CARD2 = [[('c2a', .5, "{k:stage}Stage two. Lock your doors."), ('c2b', .25, "{k:name}The prowlers!"),
          ('c2c', .9, "{k:fact}A real gray wolf can sprint at about fifty-five to sixty kilometres per hour, but only in short bursts.")]]
CARD3 = [[('c3a', .5, "{k:stage}Stage three. Listen."), ('c3b', .25, "{k:name}The howlers!"),
          ('c3c', .9, "{k:fact}Fun fact: real wolves don't howl at the moon. They howl to talk to each other, and the sound carries for kilometres.")]]
CARD4 = [[('c4a', .5, "{k:stage}Stage four. Don't stand in a line."), ('c4b', .25, "{k:name}The brutes!"),
          ('c4c', .9, "{k:fact}A hungry wolf can eat up to nine kilograms of meat in one meal. That's a lot of chess pieces.")]]
CARD5 = [[('c5a', .5, "{k:stage}Stage five. The boss."), ('c5b', .3, "{k:name}The alpha!"),
          ('c5c', .9, "{k:fact}Real wolf packs don't really have a scary alpha. A wild pack is a family, and the leaders are usually just mom and dad."),
          ('c5d', .5, "And from now on, the moon turns red. {k:dark}{t:BLOOD MOON|RED|150|top|2.2}A blood moon rises every other move.")]]
CARD6 = [[('c6a', .6, "Everybody is here. Eight {k:m1}pups, two {k:m2}prowlers, two {k:m3}howlers, two {k:m4}brutes, and the {k:all}alpha."),
          ('c6b', .6, "{k:dark}Under the blood moon. This is the {k:name}final battle."),
          ('c6c', 1.2, "{k:silver}But Stockfish came prepared. All eight of its pawns are {k:burn}pure silver.")]]

POW1 = [
    [('p1a', 2.2, "{k:a}{z:e4,1.62,.7}In the day, a pup {t:MOVES LIKE A PAWN|WHITE|92}moves like a normal pawn."),
     ('p1b', .15, "But on a {k:a0}full moon, it can {k:a1}{t:LUNGE!|A1|170|bot|1.3}lunge:"),
     ('p1c', .2, "{t:2 SQUARES, STRAIGHT OR DIAGONAL|WHITE|80|top|2.2}two squares forward, straight or diagonal, {k:a2}jumping right over anything in the way.")],
]
POW2 = [
    [('p2a', 2.2, "{k:a}{z:d5,1.4,.7}The prowler {t:MOVES LIKE A KNIGHT|WHITE|92|bot}moves like a knight."),
     ('p2b', .15, "But on a {k:a0}full moon, it can {t:HUNT!|A2|170|bot|1.3}hunt:"),
     ('p2c', .2, "{k:a1}bite, {k:a2}bite, {k:a3}bite. {t:UP TO 3 BITES IN 1 TURN|GOLD|96|top|2}Up to three knight jumps in one turn, eating on every one.")],
]
POW3 = [
    [('p3a', 2.2, "{k:a}{z:d4,1.35,.7}The howler {t:MOVES LIKE A BISHOP|WHITE|92|bot}moves like a bishop."),
     ('p3b', .15, "But on a {k:a0}full moon, it can {k:a1}{t:HOWL!|A3|170|bot|1.3}howl."),
     ('p3c', .3, "The first enemy it sees on every diagonal {t:FROZEN FOR 2 MOVES|ICE|100|top|2}is frozen in fear, for two moves."),
     ('p3d', .3, "Stockfish wants to {hi:f6|RED|1.6}move its queen. {k:b}It can't. {k:b1}Too scared.")],
]
POW4 = [
    [('p4a', 2.2, "{k:a}{z:a4,1.4,.7}The brute {t:MOVES LIKE A ROOK|WHITE|92|bot}moves like a rook."),
     ('p4b', .15, "But on a {k:a0}full moon, it can {t:RAMPAGE!|A4|170|bot|1.3}rampage:"),
     ('p4c', .2, "it charges down a line, and {k:a1}eats {k:a2}every {k:a3}enemy in the way.")],
]
POW5 = [
    [('p5a', 2.2, "{k:a}{z:d5,1.4,.7}The alpha moves like a queen. But on a {k:a0}full moon, she can {k:a1}{t:BITE!|A5|180|bot|1.3}bite."),
     ('p5b', .3, "Whatever she bites {t:JOINS MY SIDE|GOLD|130|top|2}joins my side, and becomes a werewolf too."),
     ('p5c', .4, "That rook is a brute now. It even gets {t:ITS OWN POWER|A4|100|top|1.8}its own power.")],
]
POW6 = [
    [('p6a', 2.2, "{k:a}{z:e4,1.5,.7}Here's how the silver works. {t:EVERY PAWN = SILVER|SIL|110|top|1.8}Every one of Stockfish's pawns is silver."),
     ('p6b', .15, "If a werewolf uses its power on one, {k:a1}{t:IT BURNS!|RED|150|bot|1.6}it burns."),
     ('p6c', .5, "{k:b}In the day, my pieces are just pieces, so a normal capture {k:b1}{t:DAY = SAFE|GRN|120|top|1.6}is safe.")],
]

# short examples for the power scenes, played with the real rules (who, action): w = me, b = Stockfish
# n = my moves made before the example (with the 3-move cycle, n=2 means the first move is a power turn)
DEMOS = {
    1: [dict(at='a', fen='4k3/8/8/4r3/4p3/4P3/8/K7 w - - 0 1', kinds=dict(e3='pup'),
             steps=[('a1', 'w', ('lunge', 'e3-e5'), dict(off=-.1, pt=['a0'], lunge=['a2']))])],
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
    [('s1', .7, "Quick break! Two werewolves are still {t:2 WEREWOLVES ARE STILL HIDING|GOLD|86|top|4.6}hiding, and one of them is the alpha. After that, it's the whole pack, against {t:THEN: SILVER|SIL|90|top2|2.2}silver."),
     ('s2', .3, "If you want to see that, hit {k:sub}subscribe. It's free, and it only bites on a full moon.")],
]
