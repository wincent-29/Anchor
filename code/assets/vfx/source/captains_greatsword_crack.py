# Retakan tanah untuk bantingan Lion Leap: python captains_greatsword_crack.py -> ../CaptainsGreatswordCrack.png (256 px, tembus pandang)
import math, os, random
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); N, K = 256, 4; S = N * K; rnd = random.Random(11); im = Image.new('L', (S, S)); d = ImageDraw.Draw(im); C = S / 2
def crack(x, y, a, length, w, depth=0):
    n = max(3, int(length / 26))
    for i in range(n):
        f = 1 - i / n; a += rnd.uniform(-.42, .42); nx, ny = x + math.cos(a) * length / n, y + math.sin(a) * length / n; r = w * f ** .8 + 1.2
        d.line([(x, y), (nx, ny)], fill=255, width=round(r)); d.ellipse([nx - r / 2, ny - r / 2, nx + r / 2, ny + r / 2], fill=255); x, y = nx, ny
        if depth < 2 and i and rnd.random() < .34: crack(x, y, a + rnd.choice((-1, 1)) * rnd.uniform(.5, 1.0), length * f * .5, w * f * .6, depth + 1)
for i in range(9): crack(C, C, i * 2 * math.pi / 9 + rnd.uniform(-.2, .2), S * rnd.uniform(.28, .45), 20)
line = im.resize((N, N), Image.LANCZOS); pit = Image.new('L', (N, N)); ImageDraw.Draw(pit).ellipse([N * .36, N * .36, N * .64, N * .64], fill=150); pit = pit.filter(ImageFilter.GaussianBlur(16)); lip = line.filter(ImageFilter.GaussianBlur(3)).point(lambda v: min(255, int(v * .5)))
out = Image.new('RGBA', (N, N), (58, 46, 36, 0)); px = out.load(); L, P, B = line.load(), pit.load(), lip.load()
for y in range(N):
    for x in range(N):
        e = max(0, min(1, (N * .49 - math.hypot(x - N / 2, y - N / 2)) / 10)); px[x, y] = (52, 41, 33, int(max(L[x, y] * .92, P[x, y] * .55, B[x, y] * .6) * e))
out.save(f'{HERE}/../CaptainsGreatswordCrack.png')
