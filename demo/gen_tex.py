"""Hand-drawn style flat textures for the toon scene."""
import random, os
from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex')
os.makedirs(OUT, exist_ok=True)
R = random.Random(7)


def floor():
    W = 1024
    im = Image.new('RGB', (W, W), (226, 231, 233))
    d = ImageDraw.Draw(im)
    for _ in range(260):
        x, y = R.randrange(W), R.randrange(W)
        if R.random() < .5:
            r = R.choice([4, 5, 6])
            d.ellipse([x - r, y - r, x + r, y + r], fill=(196, 203, 207))
        else:
            s = 9
            d.polygon([(x, y - s), (x + s, y), (x, y + s), (x - s, y)], outline=(200, 206, 210), width=2)
            d.rectangle([x - 2, y - 2, x + 2, y + 2], fill=(200, 206, 210))
    im.save(f'{OUT}/floor.png')


def wall():
    W = 1024
    im = Image.new('RGB', (W, W), (205, 224, 238))
    d = ImageDraw.Draw(im)
    for _ in range(140):
        x, y = R.randrange(W), R.randrange(W)
        r = R.choice([3, 4, 5])
        d.ellipse([x - r, y - r, x + r, y + r], fill=(190, 211, 228))
    im.save(f'{OUT}/wall.png')


def wood():
    W, H = 1024, 512
    im = Image.new('RGB', (W, H), (228, 192, 140))
    d = ImageDraw.Draw(im)
    n = 4  # planks
    for i in range(n):
        y0 = i * H // n
        shade = R.choice([(228, 192, 140), (224, 186, 132), (232, 198, 148)])
        d.rectangle([0, y0, W, y0 + H // n], fill=shade)
        for _ in range(5):  # grain
            yy = y0 + R.randrange(8, H // n - 8)
            x0 = R.randrange(W)
            d.line([(x0, yy), (x0 + R.randrange(80, 260), yy + R.randrange(-3, 4))], fill=(206, 166, 112), width=2)
        if R.random() < .7:
            x, yy = R.randrange(40, W - 40), y0 + R.randrange(20, H // n - 20)
            d.ellipse([x - 14, yy - 6, x + 14, yy + 6], fill=(210, 168, 114))
        d.line([(0, y0), (W, y0)], fill=(150, 108, 66), width=4)
    im.save(f'{OUT}/wood.png')


def shavings():
    W = 1024
    im = Image.new('RGB', (W, W), (244, 228, 184))
    d = ImageDraw.Draw(im)
    for _ in range(900):
        x, y = R.randrange(W), R.randrange(W)
        L = R.randrange(10, 26)
        dx, dy = R.uniform(-1, 1), R.uniform(-1, 1)
        c = R.choice([(232, 208, 154), (250, 238, 204), (226, 199, 140)])
        d.line([(x, y), (x + dx * L, y + dy * L)], fill=c, width=R.choice([3, 4, 5]))
    im.save(f'{OUT}/shavings.png')


def feedbag():
    W, H = 512, 640
    im = Image.new('RGB', (W, H), (236, 226, 204))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 90], fill=(214, 96, 70))
    d.rectangle([0, H - 70, W, H], fill=(214, 96, 70))
    # simple chick emblem
    d.ellipse([170, 210, 340, 380], fill=(247, 210, 76), outline=(40, 32, 28), width=6)
    d.ellipse([225, 150, 325, 250], fill=(247, 210, 76), outline=(40, 32, 28), width=6)
    d.polygon([(322, 196), (360, 206), (322, 216)], fill=(240, 140, 50), outline=(40, 32, 28))
    d.ellipse([282, 182, 296, 196], fill=(30, 25, 25))
    from PIL import ImageFont
    f = ImageFont.truetype(os.path.join(os.path.dirname(OUT), 'fonts', 'poppins-latin-800-normal.woff'), 64)
    t = 'CHICK FEED'
    w = d.textlength(t, font=f)
    d.text(((W - w) / 2, 430), t, font=f, fill=(60, 45, 35))
    im.save(f'{OUT}/feedbag.png')


for fn in (floor, wall, wood, shavings, feedbag):
    fn()
print('textures ok')
