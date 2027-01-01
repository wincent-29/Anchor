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
# 2 Turtle: tempurung dari atas (hijau laut kusam + gading tua, semi-realistis)
MOSS, SHELL = (80, 95, 62), (45, 57, 40)
f = Flag(MOSS, (68, 82, 54)); f.rect(0, .955, 1, 1, SHELL)
def turtle(f):
    f.poly([(0, 1.03), (.98, 0), (0, -1.03), (-.98, 0)], IVORY, False)
    for s in (-1, 1):   # sirip depan menyapu ke bawah, sirip belakang, ekor
        f.poly([(s * x, y) for x, y in ((.20, .42), (.42, .58), (.62, .56), (.78, .36), (.86, .06), (.74, .20), (.60, .30), (.46, .28), (.32, .18))], SHELL, False)
        f.poly([(s * x, y) for x, y in ((.24, -.32), (.40, -.42), (.52, -.62), (.50, -.76), (.38, -.70), (.26, -.58), (.14, -.46))], SHELL, False)
    f.poly([(-.05, -.5), (.05, -.5), (0, -.80)], SHELL, False)
    f.poly([(-.13, .46), (-.145, .66), (-.10, .80), (0, .90), (.10, .80), (.145, .66), (.13, .46)], SHELL, False)
    f.poly([(0, .60), (.27, .50), (.41, .24), (.43, -.02), (.36, -.32), (.20, -.52), (0, -.62), (-.20, -.52), (-.36, -.32), (-.43, -.02), (-.41, .24), (-.27, .50)], SHELL, False)
    H = [(0, .24), (.19, .12), (.19, -.13), (0, -.25), (-.19, -.13), (-.19, .12)]; E = [(0, .53), (.34, .29), (.33, -.28), (0, -.54), (-.33, -.28), (-.34, .29)]
    f.poly(H, IVORY, False)
    for a, b in zip(H, E): f.stroke([(a[0] * 1.2, a[1] * 1.2), b], .042, .034, IVORY, False)
turtle(f); f.save('turtle')
f = Jib(MOSS, (68, 82, 54)); f.rect(0, .93, 1, 1, SHELL); f.T = (.66, -.24, .46, -1); turtle(f); f.save('jib_turtle')
# 3 Ram
CANVAS, UMBER = (208, 189, 150), (92, 62, 42)   # kanvas gading kusam + cokelat tanah (semi-realistis)
def ram(f, C=CANVAS, R=UMBER):   # kepala domba jantan dari depan; tanduk beruas digambar per sisi supaya bisa dipakai di Jib
    for s in (-1, 1):
        L = []
        for i in range(41): t = i / 40; a = math.radians(140 - 425 * t); r = .37 * (1 - t) + .07; L.append((.41 + r * math.cos(a), .13 + r * 1.06 * math.sin(a), .135 * (1 - .84 * t)))
        A = []; B = []
        for i, (x, y, w) in enumerate(L):
            u, v = L[max(i - 1, 0)], L[min(i + 1, 40)]; dx, dy = v[0] - u[0], v[1] - u[1]; m = math.hypot(dx, dy) or 1; A.append((s * (x - dy / m * w), y + dx / m * w)); B.append((s * (x + dy / m * w), y - dx / m * w))
        f.poly(A + B[::-1], R, False)
        for i in range(3, 33, 3):   # ruas tanduk: takik tipis dari sisi luar
            p, q = A[i], B[i + 1]; g = .50; e = (p[0] + (q[0] - p[0]) * g, p[1] + (q[1] - p[1]) * g); p2 = A[i + 1]; k = .30; f.poly([(p[0] - (q[0] - p[0]) * .05, p[1] - (q[1] - p[1]) * .05), (p[0] + (p2[0] - p[0]) * k, p[1] + (p2[1] - p[1]) * k), e], C, False)
        f.poly([(s * .17, .20), (s * .30, .06), (s * .345, -.10), (s * .24, -.06), (s * .15, .02)], R, False)   # telinga
    f.poly([(0, .52), (.10, .50), (.19, .36), (.205, .16), (.165, -.02), (.12, -.26), (.125, -.44), (.09, -.58), (0, -.63), (-.09, -.58), (-.125, -.44), (-.12, -.26), (-.165, -.02), (-.205, .16), (-.19, .36), (-.10, .50)], R, False)
    for s in (-1, 1):
        f.poly([(s * .07, .10), (s * .16, .165), (s * .155, .125), (s * .10, .085)], C, False); f.poly([(s * .035, -.475), (s * .075, -.43), (s * .085, -.45), (s * .05, -.50)], C, False)   # mata & lubang hidung = goresan pahat
f = Flag(CANVAS, (196, 175, 136)); f.rect(0, 0, .13, 1, UMBER); f.rect(.87, 0, 1, 1, UMBER)
for x in (.142, .853): f.rect(x, 0, x + .005, 1, UMBER)
ram(f); f.save('ram')
f = Jib(CANVAS, (196, 175, 136)); f.rect(0, .87, 1, 1, UMBER); f.rect(0, .853, 1, .859, UMBER); f.T = (.60, -.27, .42, 1); ram(f); f.save('jib_ram')
# 4 Shark: tulang rahang menganga (kanvas abu gunmetal + gading tua, garis merah tua; semi-realistis)
SLATE, SLATE_D, JAWBONE, GUM = (92, 83, 72), (64, 57, 50), (208, 196, 168), (112, 40, 36)
def shark(f):   # dua busur rahang bersendi di sudut mulut; gigi runcing bersisi cembung, ukurannya tak seragam
    for s in (-1, 1):
        q = lambda *P: [(s * x, y) for x, y in P]
        up = [(0, .74), (.045, .81), (.22, .78), (.46, .66), (.63, .42), (.70, .12), (.66, -.06), (.55, -.02), (.55, .14), (.48, .36), (.34, .51), (.17, .58), (0, .60)]
        lo = [(0, -.71), (.04, -.77), (.20, -.74), (.42, -.62), (.58, -.40), (.67, -.12), (.56, -.10), (.46, -.32), (.33, -.47), (.16, -.55), (0, -.56)]
        for P in (up, lo): f.poly(q(*P), JAWBONE, False)
        for (x, y), (e, g), w in (((.10, .60), (.09, .20), .092), ((.285, .55), (.235, .25), .085), ((.44, .40), (.355, .17), .07), ((.525, .22), (.43, .09), .05), ((.10, -.57), (.09, -.25), .085), ((.27, -.51), (.225, -.27), .08), ((.42, -.36), (.35, -.19), .065), ((.51, -.20), (.44, -.11), .042)):
            dx, dy = e - x, g - y; m = math.hypot(dx, dy); nx, ny = -dy / m * w, dx / m * w; mid = lambda k: (x + dx * .5 + nx * k, y + dy * .5 + ny * k); f.poly(q((x + nx, y + ny), mid(.66), (e, g), mid(-.66), (x - nx, y - ny)), JAWBONE, False)
f = Flag(SLATE, SLATE_D); shark(f); f.save('shark')
f = Jib(SLATE, SLATE_D); f.rect(0, .90, 1, 1, SLATE_D); f.rect(0, .885, 1, .897, GUM); f.T = (.62, -.26, .42, 1); shark(f); f.save('jib_shark')
# 5 Eagle: elang laut terbentang, bulu berlapis (kanvas hitam arang hangat + gading tua, kuningan tua; semi-realistis)
COAL, COAL_D, PLUME, OLDBRASS = (52, 47, 44), (38, 34, 32), (208, 195, 164), (150, 117, 66)
def eagle(f, C=COAL):
    mix = lambda a, b, t: tuple(a[i] + (b[i] - a[i]) * t for i in (0, 1))
    def feather(a, b, w, bow=0., r=.60):   # bulu: pangkal a, ujung b, terlebar di r, ujung membulat runcing; bow = lengkung
        dx, dy = b[0] - a[0], b[1] - a[1]; m = math.hypot(dx, dy); nx, ny = -dy / m, dx / m; A, B = [], []
        for t, g in ((0, .55), (.3, .86), (r, 1), (.80, .86), (.93, .48), (1, 0)): c = mix(a, b, t); e = bow * math.sin(math.pi * t); c = (c[0] + nx * e, c[1] + ny * e); A.append((c[0] + nx * w * g, c[1] + ny * w * g)); B.append((c[0] - nx * w * g, c[1] - ny * w * g))
        f.poly(A + B[::-1], PLUME, False)
    for s in (-1, 1):
        q = lambda x, y: (s * x, y)
        root = [(.50, .47), (.50, .42), (.47, .36), (.43, .30), (.38, .25), (.33, .20), (.27, .16), (.21, .12), (.16, .08)]   # bulu terbang: mengipas dari ujung sayap ke badan
        tip = [(1.0, .80), (1.0, .55), (.95, .32), (.86, .12), (.74, -.03), (.60, -.14), (.47, -.21), (.34, -.26), (.22, -.30)]
        for i, (a, b) in enumerate(zip(root, tip)): feather(q(*a), q(*b), .050 if i < 4 else .054, s * (.03 if i < 4 else .015))
        f.poly([q(*p) for p in ((.06, .30), (.20, .44), (.40, .57), (.56, .60), (.64, .56), (.62, .47), (.55, .38), (.47, .30), (.37, .21), (.26, .13), (.16, .06), (.08, .0))], PLUME, False)   # lengan sayap
        for p0, p1, p2 in (((.13, .235), (.33, .40), (.585, .475)), ((.12, .13), (.28, .245), (.47, .36))): f.stroke([q(*p) for p in (p0, p1, p2)], .010, .016, C, False)   # garis pahat antarlapis
    f.poly([(-.13, .34), (.13, .34), (.165, .12), (.14, -.14), (.075, -.36), (-.075, -.36), (-.14, -.14), (-.165, .12)], PLUME, False)
    for x, l in ((-.24, .78), (-.125, .87), (0, .91), (.125, .87), (.24, .78)): feather((x * .28, -.34), (x, -l), .052)   # ekor
    for s in (-1, 1): f.stroke([(s * .10, -.26), (s * .19, -.40), (s * .20, -.47)], .055, .035, OLDBRASS, False); [f.stroke([(s * .20, -.46), (s * (.20 + e), -.55), (s * (.20 + e * 1.1), -.60)], .034, .008, OLDBRASS, False) for e in (-.055, .01, .075)]   # cakar
    f.poly([(-.125, .30), (-.115, .50), (-.075, .63), (.0, .705), (.09, .715), (.165, .675), (.19, .60), (.165, .52), (.125, .44), (.13, .30)], PLUME, False)   # kepala menoleh
    f.poly([(.155, .675), (.235, .672), (.305, .625), (.328, .545), (.312, .455), (.268, .53), (.215, .545), (.165, .535)], OLDBRASS, False)   # paruh berkait
    f.poly([(.055, .635), (.175, .605), (.165, .585), (.115, .583)], C, False)   # mata sipit di bawah alis
    for x, y in ((-.075, .33), (0, .27), (.075, .33)): f.stroke([(x - .035, y + .07), (x, y), (x + .035, y + .07)], .010, .010, C, False)   # bulu leher
f = Flag(COAL, COAL_D); f.rect(0, 0, 1, .10, OLDBRASS); f.rect(0, .113, 1, .119, OLDBRASS); eagle(f); f.save('eagle')
f = Jib(COAL, COAL_D); f.rect(0, .90, 1, 1, OLDBRASS); f.rect(0, .880, 1, .888, OLDBRASS); f.T = (.62, -.27, .42, -1); eagle(f); f.save('jib_eagle')
# 6 Lion: kepala singa heraldik bersurai lidah surya (marun kusam + emas tua, semi-realistis)
MAROON, MAROON2, OLDGOLD = (112, 40, 38), (92, 32, 31), (184, 144, 80)
def lion(f, C=MAROON, Y=OLDGOLD):
    for i in range(16):   # surai: lidah berlekuk S, panjang-pendek bergantian
        t = 2 * math.pi * (i + .5) / 16; r = .86 if i % 2 else .68; w = .17 if i % 2 else .15; A = []; B = []
        for j in range(13):
            q = j / 12; d = .37 + (r - .37) * q; a = t + .13 * math.sin(q * 4.2) ; z = w * (1 - q) ** .8 * (.8 + .5 * math.sin(q * 3)) / d * .55
            A.append((d * math.sin(a - z), .03 + d * 1.08 * math.cos(a - z))); B.append((d * math.sin(a + z), .03 + d * 1.08 * math.cos(a + z)))
        f.poly(A + B[::-1], Y, False)
    H = [(0, .37), (.10, .35), (.17, .39), (.255, .36), (.27, .26), (.235, .17), (.25, .06), (.20, -.04), (.165, -.10), (.17, -.22), (.11, -.32), (0, -.37)]; f.poly(H + [(-x, y) for x, y in H[::-1]], Y, False)   # wajah + telinga
    for s in (-1, 1):
        f.poly([(s * x, y) for x, y in ((.055, .115), (.12, .175), (.215, .20), (.205, .155), (.165, .115), (.10, .10))], C, False)   # mata sempit di bawah alis tegas
        f.poly([(s * x, y) for x, y in ((.045, .24), (.12, .275), (.20, .275), (.12, .25))], C, False)   # kerut dahi
        f.poly([(s * x, y) for x, y in ((.012, -.155), (.06, -.20), (.125, -.165), (.135, -.19), (.065, -.235), (.012, -.195))], C, False)   # garis bibir
        f.poly([(s * x, y) for x, y in ((.075, -.02), (.065, .07), (.085, .07), (.10, -.03))], C, False)   # sisi batang hidung
    f.poly([(-.08, -.05), (.08, -.05), (.05, -.115), (.012, -.14), (.012, -.19), (-.012, -.19), (-.012, -.14), (-.05, -.115)], C, False)
f = Flag(MAROON, MAROON2)
for a, b, c, d in ((0, 0, 1, .05), (0, .945, 1, 1), (0, 0, .042, 1), (.958, 0, 1, 1)): f.rect(a, b, c, d, OLDGOLD)
lion(f); f.save('lion')
f = Jib(MAROON, MAROON2); f.rect(0, .90, 1, 1, OLDGOLD); f.rect(0, .878, 1, .885, OLDGOLD); f.T = (.63, -.26, .50, 1); lion(f); f.save('jib_lion')
# 7 Lantern: lentera kapal kuningan memancar (kanvas biru malam kusam + kuningan tua; semi-realistis). Nyala & sinarnya ditimpa mesh Glow dari ship_sets_emblem.py
from ship_sets_emblem import LANTERN_RAYS, LANTERN_FLAME, BULL_EYES, BULL_CRACKS
NIGHT, NIGHT_D, LAMP = (42, 56, 76), (27, 37, 54), (162, 124, 66)
def lantern(f, C=NIGHT_D, Y=LAMP, G=(214, 160, 78)):
    for p in LANTERN_RAYS: f.poly(p, G, False)
    f.poly([(-.30, .24), (-.25, .33), (-.11, .44), (-.07, .50), (.07, .50), (.11, .44), (.25, .33), (.30, .24)], Y, False)   # atap
    f.stroke([(-.085, .49), (-.10, .60), (0, .68), (.10, .60), (.085, .49)], .035, .035, Y, False)
    f.poly([(-.23, .225), (.23, .225), (.255, -.28), (-.255, -.28)], Y, False); f.poly([(-.185, .19), (.185, .19), (.205, -.25), (-.205, -.25)], C, False)   # badan & kaca
    f.poly([(-.32, -.295), (.32, -.295), (.30, -.36), (.20, -.43), (-.20, -.43), (-.30, -.36)], Y, False)
    for s in (-1, 1): f.poly([(s * .085, .19), (s * .105, .19), (s * .118, -.25), (s * .096, -.25)], Y, False)
    f.poly(LANTERN_FLAME, G, False)
f = Flag(NIGHT, NIGHT_D); f.halo(0, -.02, .46, (150, 104, 52), .55); f.rect(0, .945, 1, 1, LAMP); f.rect(0, .925, 1, .932, LAMP); lantern(f); f.save('lantern', .4)
f = Jib(NIGHT, NIGHT_D); f.rect(0, .90, 1, 1, LAMP); f.rect(0, .878, 1, .885, LAMP); f.T = (.63, -.26, .46, 1); lantern(f); f.save('jib_lantern', .4)
# 8 Bull: kepala banteng dari depan, tanduk lebar (kanvas arang hangus membara dari bawah; semi-realistis). Mata & retakan ditimpa mesh Glow
ASH, SCORCH, EMB = (50, 42, 38), (96, 34, 20), (176, 78, 34)
def bull(f, C=ASH, E=EMB):
    f.stroke([(.13, .30), (.40, .27), (.68, .36), (.86, .60), (.80, .94)], .21, .012, E)   # tanduk
    f.poly([(.20, .17), (.34, .20), (.50, .12), (.53, .04), (.40, .02), (.24, .06)], E)   # telinga
    H = [(0, .44), (.10, .42), (.21, .36), (.25, .22), (.235, .06), (.19, -.10), (.15, -.28), (.165, -.42), (.19, -.52), (.15, -.62), (.07, -.67), (0, -.675)]; f.poly(H + [(-x, y) for x, y in H[::-1]], E, False)
    for s in (-1, 1):
        q = lambda *P: [(s * x, y) for x, y in P]
        f.poly(q((.055, .035), (.13, .10), (.215, .125), (.20, .065), (.15, .02), (.09, .008)), C, False)   # mata di bawah alis
        f.poly(q((.045, .165), (.14, .215), (.215, .215), (.13, .185)), C, False)   # kerut alis
        f.poly(q((.055, -.455), (.12, -.43), (.135, -.50), (.085, -.525)), C, False)   # lubang hidung
        f.poly(q((.085, -.06), (.075, -.33), (.095, -.33), (.115, -.06)), C, False)   # sisi batang hidung
    for p in BULL_CRACKS: f.stroke(p, .030, .012, C, False, 1)
f = Flag(ASH, SCORCH); f.halo(0, -1.15, .55, (190, 82, 30), .55); bull(f); f.save('bull', .5)
f = Jib(ASH, SCORCH); f.rect(0, .92, 1, 1, (58, 24, 18)); f.T = (.62, -.24, .42, 1); bull(f); f.save('jib_bull', .5)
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
