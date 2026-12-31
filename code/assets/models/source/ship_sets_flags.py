# Tekstur layar 10 set komponen kapal (warna dasar + satu lambang besar). python ship_sets_flags.py <folder hasil>
import sys, math, random, os
from PIL import Image, ImageDraw, ImageFilter, ImageChops
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); W, H = 1200, 1000; Q = 2
def P(x, y): return ((W / 2 + x * 470) * Q, (H * .49 - y * 420) * Q)   # x -1..1, y -1..1 (atas +)
class Flag:
    def __init__(s, c0, c1=None):
        s.im = Image.new('RGB', (W * Q, H * Q), c0)
        if c1: g = Image.linear_gradient('L').resize((W * Q, H * Q)); s.im = Image.composite(Image.new('RGB', s.im.size, c1), s.im, g.point(lambda v: int(255 * (v / 255) ** 1.6)))
        s.d = ImageDraw.Draw(s.im)
    def poly(s, pts, c, both=True):
        s.d.polygon([P(*p) for p in pts], fill=c)
        if both: s.d.polygon([P(-x, y) for x, y in pts], fill=c)
    def stroke(s, pts, w0, w1, c, both=True, n=14):   # garis menebal -> menipis, lewat titik (Catmull-Rom)
        q = [pts[0]] + list(pts) + [pts[-1]]; L = []
        for i in range(1, len(q) - 2):
            for k in range(n):
                t = k / n; a, b, d, e = q[i - 1:i + 3]; L.append(tuple(.5 * (2 * b[j] + (d[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * d[j] - e[j]) * t * t + (3 * b[j] - a[j] - 3 * d[j] + e[j]) * t ** 3) for j in (0, 1)))
        L.append(pts[-1]); A = []; B = []
        for i, p in enumerate(L):
            u, v = L[max(i - 1, 0)], L[min(i + 1, len(L) - 1)]; dx, dy = v[0] - u[0], v[1] - u[1]; m = math.hypot(dx, dy) or 1; w = (w0 + (w1 - w0) * i / (len(L) - 1)) / 2; A.append((p[0] - dy / m * w, p[1] + dx / m * w)); B.append((p[0] + dy / m * w, p[1] - dx / m * w))
        s.poly(A + B[::-1], c, both)
    def disc(s, x, y, r, c, ry=None): a = P(x - r, y + (ry or r * 1.12)); b = P(x + r, y - (ry or r * 1.12)); s.d.ellipse([a, b], fill=c)
    def rect(s, x0, y0, x1, y1, c): s.d.rectangle([x0 * W * Q, y0 * H * Q, x1 * W * Q, y1 * H * Q], fill=c)
    def star(s, x, y, r, c, n=4, k=.32): s.d.polygon([P(x + (r if i % 2 == 0 else r * k) * math.sin(math.pi * i / n), y + (r if i % 2 == 0 else r * k) * 1.12 * math.cos(math.pi * i / n)) for i in range(2 * n)], fill=c)
    def halo(s, x, y, r, c, a=.8):
        m = Image.new('L', (W, H), 0); p = P(x, y); ImageDraw.Draw(m).ellipse([p[0] / Q - r * 470, p[1] / Q - r * 470, p[0] / Q + r * 470, p[1] / Q + r * 470], fill=int(255 * a)); m = m.filter(ImageFilter.GaussianBlur(r * 200)).resize(s.im.size); s.im.paste(Image.new('RGB', s.im.size, c), (0, 0), m); s.d = ImageDraw.Draw(s.im)
    def save(s, n, wear=.5):
        im = s.im.resize((W, H), Image.LANCZOS); random.seed(n); m = Image.effect_noise((W // 6, H // 6), 90).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(2)).point(lambda v: 255 if v > 205 else 0)
        dk = im.point(lambda v: int(v * .84)); im = Image.composite(dk, im, m.point(lambda v: int(v * wear))); d = ImageDraw.Draw(im, 'RGBA')
        for i in range(1, 6): x = W * i / 6; d.line([(x, 0), (x, H)], fill=(0, 0, 0, 70), width=5); d.line([(x + 5, 0), (x + 5, H)], fill=(255, 255, 255, 28), width=3)
        d.rectangle([0, 0, W, 16], fill=(0, 0, 0, 60)); im.save(f'{OUT}/{n}.png')
WHITE, CREAM = (240, 236, 222), (228, 208, 164)
class Jib(Flag):   # side sail: gambar menutup kotak segitiganya (kiri = haluan, kanan = tiang); lambang kecil di bagian lebar, menghadap haluan
    T = (0, 0, 1, 1)
    def poly(s, pts, c, both=True): x, y, k, m = s.T; super().poly([(x + m * k * a, y + k * b) for a, b in pts], c, False)
    def disc(s, a, b, r, c, ry=None): x, y, k, m = s.T; super().disc(x + m * k * a, y + k * b, r * k, c, ry and ry * k)
def jib(name, c0, c1, emblem, teeth=11, at=(.62, -.27, .42, -1)):   # c1 = tepi bawah bergerigi ombak
    f = Jib(c0); f.rect(0, .87, 1, 1, c1); w = W / 470 / teeth
    for i in range(teeth): x = -W / 940 + i * w; f.poly([(x, -.895), (x + w / 2, -.76), (x + w, -.895)], c1)
    f.T = at; emblem(f); f.save('jib_' + name)
# 1 Marlin: ikan layar melompat di atas ombak (kanvas biru laut kusam + cat gading, semi-realistis)
SEA, IVORY = (38, 70, 98), (214, 204, 180)
f = Flag(SEA, (30, 57, 82)); f.rect(0, .80, 1, 1, IVORY)
for i in range(-3, 4): f.poly([(i * .34 - .17, -.72), (i * .34, -.52), (i * .34 + .17, -.72)], IVORY, False)
def marlin(f):
    WHITE = IVORY
    f.stroke([(-.62, -.42), (-.30, .02), (.12, .30), (.44, .40)], .10, .34, WHITE, False); f.poly([(.36, .56), (.58, .50), (.96, .80), (.62, .36), (.40, .22)], WHITE, False)
    f.poly([(-.40, .10), (-.42, .62), (-.12, .78), (.12, .66), (.36, .54), (.10, .28)], WHITE, False); f.poly([(-.58, -.34), (-.92, -.30), (-.70, -.44), (-.64, -.74), (-.48, -.44)], WHITE, False); f.poly([(.06, .14), (.10, -.26), (.30, .20)], WHITE, False); f.disc(.48, .44, .035, SEA)
marlin(f); f.save('marlin'); jib('marlin', SEA, IVORY, marlin)
# 2 Turtle: tempurung dari atas
f = Flag((52, 98, 62)); f.poly([(0, 1.05), (.98, 0), (0, -1.05), (-.98, 0)], CREAM, False); G = (36, 72, 46)
f.disc(0, 0, .43, G, .56); f.poly([(0, .22), (.2, .1), (.2, -.12), (0, -.24), (-.2, -.12), (-.2, .1)], CREAM, False)
for a, b in (((0, .26), (0, .52)), ((.23, .12), (.36, .30)), ((.23, -.14), (.36, -.32)), ((0, -.28), (0, -.52))): f.stroke([a, b], .05, .05, CREAM)
f.poly([(-.12, .54), (-.1, .78), (0, .88), (.1, .78), (.12, .54)], G, False); f.poly([(.34, .40), (.62, .50), (.80, .24), (.58, .30), (.42, .20)], G); f.poly([(.32, -.38), (.50, -.56), (.46, -.70), (.28, -.52)], G); f.save('turtle')
# 3 Ram
f = Flag(CREAM); R = (112, 58, 30); f.rect(0, 0, .13, 1, R); f.rect(.87, 0, 1, 1, R)
f.poly([(0, .46), (.20, .40), (.22, .10), (.13, -.44), (.08, -.60), (0, -.64), (-.08, -.60), (-.13, -.44), (-.22, .10), (-.20, .40)], R, False)
f.stroke([(.10, .46), (.40, .62), (.66, .34), (.60, -.10), (.36, -.16), (.30, .10), (.44, .16)], .24, .06, R); f.poly([(.07, .06), (.17, .16), (.16, .02)], CREAM); f.poly([(.03, -.50), (.09, -.42), (.08, -.52)], CREAM); f.save('ram')
# 4 Shark: rahang menganga
f = Flag((60, 82, 96), (32, 46, 58)); f.stroke([(0, .74), (.44, .60), (.62, .10), (.46, -.44), (0, -.66)], .20, .20, WHITE)
for x, y, l in ((.0, .64, .42), (.20, .58, .38), (.37, .42, .30)): f.poly([(x - .10, y), (x + .10, y - .02), (x * .86, y - l)], WHITE)
for x, y, l in ((.0, -.56, .32), (.19, -.50, .30), (.36, -.36, .26)): f.poly([(x - .10, y), (x + .10, y + .02), (x * .86, y + l)], WHITE)
f.save('shark')
# 5 Eagle: sayap terbentang
f = Flag((34, 38, 48)); f.rect(0, 0, 1, .10, (196, 152, 64)); 
f.poly([(.08, .30), (.34, .52), (.62, .66), (.96, .70), (.84, .52), (.92, .46), (.78, .32), (.84, .24), (.69, .12), (.73, .03), (.56, -.06), (.58, -.16), (.40, -.18), (.24, -.22), (.10, -.30)], WHITE)
for a, b in (((.30, .26), (.80, .50)), ((.28, .12), (.72, .30)), ((.24, -.02), (.60, .10))): f.stroke([a, b], .035, .012, (34, 38, 48))
f.poly([(-.15, .34), (.15, .34), (.17, -.24), (.10, -.44), (.26, -.84), (.08, -.74), (0, -.90), (-.08, -.74), (-.26, -.84), (-.10, -.44), (-.17, -.24)], WHITE, False); f.poly([(-.15, .30), (-.12, .62), (.02, .72), (.14, .64), (.15, .30)], WHITE, False); f.poly([(.10, .64), (.32, .56), (.30, .38), (.22, .46), (.10, .46)], (222, 170, 64), False); f.disc(.05, .57, .025, (34, 38, 48)); f.save('eagle')
# 6 Lion
f = Flag((150, 28, 34)); Y = (232, 178, 70)
for a, b, c, d in ((0, 0, 1, .055), (0, .945, 1, 1), (0, 0, .045, 1), (.955, 0, 1, 1)): f.rect(a, b, c, d, Y)
for i in range(16): t = math.pi * (i + .5) / 8; r = .78 if i % 2 else .66; f.poly([(.30 * math.sin(t - .24), .05 + .36 * math.cos(t - .24)), (r * math.sin(t + .05), .02 + r * 1.05 * math.cos(t + .05)), (.30 * math.sin(t + .24), .05 + .36 * math.cos(t + .24))], Y, False)
f.disc(0, .04, .33, (150, 28, 34), .40); f.poly([(0, .36), (.20, .30), (.26, .10), (.14, -.02), (.16, -.20), (0, -.32), (-.16, -.20), (-.14, -.02), (-.26, .10), (-.20, .30)], Y, False); f.poly([(.06, .10), (.18, .17), (.16, .08)], (90, 14, 20)); f.poly([(-.08, -.08), (.08, -.08), (0, -.17)], (90, 14, 20), False); f.save('lion')
# 7 Lantern
f = Flag((24, 44, 74), (14, 26, 48)); f.halo(0, -.02, .50, (255, 176, 64), .85); L = (255, 206, 96); K = (20, 32, 54)
for i in range(12):
    t = math.pi * i / 6 + math.pi / 12; f.stroke([(.52 * math.sin(t), -.02 + .56 * math.cos(t)), (.86 * math.sin(t), -.02 + .90 * math.cos(t))], .07, .015, L, False)
f.poly([(-.26, .30), (0, .52), (.26, .30)], K, False); f.poly([(-.21, .28), (.21, .28), (.25, -.30), (-.25, -.30)], K, False); f.poly([(-.30, -.30), (.30, -.30), (.24, -.44), (-.24, -.44)], K, False); f.stroke([(-.10, .46), (0, .70), (.10, .46)], .05, .05, K, False)
f.poly([(0, .22), (.12, -.02), (.08, -.20), (0, -.25), (-.08, -.20), (-.12, -.02)], L, False); f.save('lantern', .3)
# 8 Bull
f = Flag((30, 24, 26), (112, 26, 12)); f.halo(0, -1.15, .7, (255, 110, 24), .8); E = (255, 122, 30)
f.stroke([(.16, .30), (.52, .28), (.84, .46), (.80, .92)], .24, .02, E); f.poly([(0, .42), (.24, .36), (.24, .04), (.16, -.34), (.20, -.52), (0, -.68), (-.20, -.52), (-.16, -.34), (-.24, .04), (-.24, .36)], E, False); f.poly([(.24, .22), (.46, .12), (.26, .06)], E)
f.poly([(.05, .02), (.17, .12), (.16, -.02)], (30, 20, 20)); f.poly([(.03, -.46), (.12, -.42), (.09, -.52)], (30, 20, 20)); f.save('bull', .3)
# 9 Storm: ular laut melingkari petir
f = Flag((12, 46, 56), (10, 26, 42)); C = (96, 246, 226); f.halo(0, 0, .5, (30, 150, 150), .6)
f.poly([(.12, .98), (-.34, .02), (-.02, .06), (-.16, -.98), (.36, .16), (.04, .12)], C, False); D = (28, 120, 124)
f.stroke([(-.10, -.74), (-.62, -.56), (-.52, -.16), (.10, -.08), (.62, .10), (.56, .50), (.16, .62)], .05, .20, D, False); f.stroke([(-.10, -.74), (-.62, -.56), (-.52, -.16), (.10, -.08), (.62, .10), (.56, .50), (.16, .62)], .01, .06, C, False)
f.poly([(.30, .74), (.02, .78), (-.36, .62), (-.12, .60), (-.32, .48), (.02, .48), (.26, .50)], D, False); f.poly([(.24, .72), (.56, .92), (.36, .62)], D, False); f.disc(.04, .68, .03, C); f.save('storm', .25)
# 10 Moontide: sabit, bintang, ombak
f = Flag((44, 26, 92), (96, 44, 150)); M = (214, 178, 255); f.halo(0, .16, .55, (150, 96, 230), .7)
f.disc(0, .20, .52, M); im = f.im; f.disc(.20, .30, .43, (72, 42, 134)); f.star(.24, .30, .26, M); f.star(-.70, .66, .11, M); f.star(.72, .74, .14, M); f.star(.80, -.04, .08, M); f.star(-.80, .02, .08, M)
for r, y in ((0, -.52), (1, -.74)):
    for i in range(-3, 4): x = i * .32 + r * .16; f.stroke([(x - .17, y - .06), (x - .03, y + .09), (x + .08, y + .06), (x + .06, y - .01)], .075, .02, M, False)
f.save('moon', .2)

# ---------- TIER BRIDGING (Ironbound, Naval Brass, Gilded) — realistis, tanpa lambang kartun
def _bridging_border(f, thick, col, inner=None, top_only=False):
    f.rect(0, 1 - thick, 1, 1, col)
    f.rect(0, 0, 1, thick * .75, col)
    if not top_only:
        f.rect(0, 0, thick * .65, 1, col); f.rect(1 - thick * .65, 0, 1, 1, col)
    if inner:
        t2 = thick * 1.45; w2 = .012
        f.rect(thick * .65, 1 - t2 - w2, 1 - thick * .65, 1 - t2, inner)
        f.rect(thick * .65, thick * .75 + .022, 1 - thick * .65, thick * .75 + .022 + w2, inner)
        f.rect(thick * .65 + .022, thick * .75 + .022, thick * .65 + .022 + w2 * .85, 1 - t2, inner)
        f.rect(1 - thick * .65 - .022 - w2 * .85, thick * .75 + .022, 1 - thick * .65 - .022, 1 - t2, inner)

# Bridging I: Ironbound (kanvas krem hangat tebal + sabuk reefing tengah + jahitan rapi)
f = Flag((216, 200, 172), (196, 178, 148))
f.rect(0, .465, 1, .505, (176, 158, 130))   # sabuk reefing tengah
f.rect(0, .462, 1, .468, (132, 116, 92)); f.rect(0, .502, 1, .508, (132, 116, 92))
f.rect(0, .96, 1, 1, (174, 156, 128)); f.rect(0, 0, 1, .035, (174, 156, 128))
for i in range(1, 6):
    x = -1.0 + 2.0 * i / 6
    f.disc(x, .03, .016, (108, 92, 70))   # simpul reefing
f.save('ironbound', .45)
j = Jib((216, 200, 172), (196, 178, 148))
j.rect(0, .54, 1, .575, (176, 158, 130)); j.rect(0, .95, 1, 1, (174, 156, 128))
j.save('jib_ironbound', .4)

# Bridging II: Naval Brass (kanvas terang bersih + lis kuningan satin rapi + grommet atas)
f = Flag((230, 222, 204), (214, 204, 184))
f.rect(0, .475, 1, .498, (202, 192, 170))
_bridging_border(f, .055, (178, 138, 64))
f.rect(0, .942, 1, .948, (118, 88, 40)); f.rect(0, .040, 1, .045, (118, 88, 40))
for i in range(7):
    x = -.88 + 1.76 * i / 6
    f.disc(x, 1.07, .016, (132, 98, 42))
f.save('navalbrass', .30)
j = Jib((230, 222, 204), (214, 204, 184))
j.rect(0, .92, 1, 1, (178, 138, 64)); j.rect(0, .915, 1, .922, (118, 88, 40))
j.save('jib_navalbrass', .28)

# Bridging III: Gilded (kanvas navy gelap + lis emas ganda + jahitan benang emas halus)
f = Flag((26, 42, 72), (18, 28, 50))
_bridging_border(f, .058, (204, 158, 62), inner=(196, 150, 58))
f.rect(0, .478, 1, .494, (36, 54, 88))
f.rect(0, .484, 1, .488, (172, 132, 54))
for i in range(1, 6):
    x0 = i / 6 - .002; f.rect(x0, .06, x0 + .004, .91, (162, 124, 52))
f.save('gilded', .18)
j = Jib((26, 42, 72), (18, 28, 50))
j.rect(0, .915, 1, 1, (204, 158, 62)); j.rect(0, .875, 1, .890, (196, 150, 58))
j.save('jib_gilded', .18)
