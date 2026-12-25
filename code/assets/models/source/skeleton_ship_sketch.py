# Sketsa kapal faksi Skeleton d1-d4 (rev 2; tingkat = jumlah tiang). Blok kasar, bukan aset final. Pakai sketch_kit.py
#   blender --background --python skeleton_ship_sketch.py -- <folder render> [nama tampak ...]
# y = 0 di garis air, haluan = -z. Acuan: vault/References/Ref_Ship_Brig_Beam_Reach.md (lambung & buritan melengkung, layar beam reach).
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sketch_kit import *
import random
COL.update(wood=(.17, .125, .10), plank=(.27, .21, .16), dark=(.075, .058, .055), void=(.012, .014, .02), navy=(.075, .15, .25), glow=(.25, .80, 1.), aura=(.085, .30, .40), bone=(.74, .68, .54))
mat('glow').node_tree.nodes['Color Ramp'].color_ramp.elements[0].color = (*COL['glow'], 1)

PROF = [(0, .03), (.07, .34), (.18, .62), (.32, .84), (.46, .97), (.58, 1.), (.76, .97), (1., .88)]   # perut lambung lalu menyempit ke atas
NB, NT = 16, 48
clamp = lambda x: max(0., min(1., x))
def width(b):
    for (p, u), (q, v) in zip(PROF, PROF[1:]):
        if b <= q: return u + (v - u) * (b - p) / (q - p)
    return PROF[-1][1]
class Ship:
    def __init__(s, **k): s.__dict__.update(k); s.r = random.Random(s.seed)
    def z(s, t): return (t - .5) * s.L
    def half(s, t): return s.W * math.sin(min(t / .40, 1) * math.pi / 2) ** .72 * (1 - .32 * clamp((t - .55) / .45) ** 1.8)
    def keel(s, t):   # haluan melengkung naik; buritan terangkat keluar dari air
        return -s.draft + (s.draft + .30 * s.D) * clamp((.25 - t) / .25) ** 2.3 + (s.draft + .34 * s.D) * clamp((t - .76) / .24) ** 1.7
    def top(s, t): return s.D + s.rail + s.rise * clamp((.42 - t) / .42) ** 1.7 + s.stern * clamp((t - .48) / .52) ** 1.9
    def P(s, t, b, side, out=0.):
        u = clamp((t - .70) / .30); w = s.half(t) * width(min(b, 1)) ** (1 + .9 * clamp((.3 - t) / .3) + 1.1 * u); k = s.keel(t)
        z = s.z(t) - s.rb * clamp((.22 - t) / .22) ** 1.3 * clamp(b) ** 1.7 + s.rs * clamp((t - .80) / .20) ** 1.4 * clamp((b - .1) / .9) ** 1.2
        return (side * (w + out), k + (s.top(t) - k) * b, z)
    def b(s, t, y): return (y - s.keel(t)) / (s.top(t) - s.keel(t))
    def ch(s, t):   # tinggi dinding geladak belakang: naik dalam lengkung, bukan kotak
        return s.hq * (.18 + .82 * math.sin(clamp((t - s.tq) / (.34 * (1 - s.tq))) * math.pi / 2)) if s.hq and t >= s.tq - 1e-6 else 0
    def C(s, t, f, side, out=0.):   # titik di dinding geladak belakang, f = 0..1
        x, y, z = s.P(t, 1, 1); h = s.ch(t); return (side * (x * (1 - .07 * f) + out), y + h * f, z + s.hq * .42 * f * clamp((t - .80) / .20) ** 1.4)
    def edge(s, t, y):   # (setengah lebar, z) kulit kapal pada ketinggian y
        b = s.b(t, y)
        if b <= 1 or not s.ch(t): x, _, z = s.P(t, clamp(b), 1); return x, z
        x, _, z = s.C(t, clamp((y - s.top(t)) / s.ch(t)), 1); return x, z
    # ---- lambung
    def shell(s):
        for side in (-1, 1):
            n = NB + 1; vs = [s.P(i / NT, j / NB, side) for i in range(NT + 1) for j in range(n)]
            gone = {(i, j) for j, a, c in s.holes.get(side, []) for i in range(NT) if a <= i / NT < c}
            mark(mesh(vs, [(i * n + j, i * n + n + j, i * n + n + j + 1, i * n + j + 1) for i in range(NT) for j in range(NB) if (i, j) not in gone], 'wood', True, .4))
            for j, a, c in s.holes.get(side, []):   # belakang celah: gelap atau cahaya samar
                for m, o, lo, hi in (('void', -.7, -.15, 1.15),) + ((('aura', -.5, .30, .62),) if s.aura else ()):
                    g = [s.P(a - .01 + (c - a + .03) * i / 8, (j + q) / NB, side, o) for i in range(9) for q in (lo, hi)]
                    mesh(g, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(8)], m)
            for i in range(NT):   # tutup pagar & dua lis yang mengikuti lengkung kapal
                t, u = i / NT, (i + 1) / NT
                if not (s.hq and t >= s.tq): beam(s.P(t, 1.005, side), s.P(u, 1.005, side), .75, .42, 'dark')
                for d, m, h in ((s.rail + .5, 'dark', .5), (s.rail + .5 + .30 * s.D, 'dark', .34)):
                    beam(s.P(t, s.b(t, s.top(t) - d), side, .16), s.P(u, s.b(u, s.top(u) - d), side, .16), .4, h, m)
            for t in s.inner: s.rib(t, side, .06, .97, -.75, s.W * .075)
            if s.hq:
                n = 14; ts = [s.tq + (1 - s.tq) * i / n for i in range(n + 1)]; vs = [s.C(t, f, side) for t in ts for f in (0, .5, 1)]
                mark(mesh(vs, [(i * 3 + j, i * 3 + 3 + j, i * 3 + 4 + j, i * 3 + 1 + j) for i in range(n) for j in (0, 1)], 'plank', True, .4))
                for i in range(n): beam(vs[i * 3 + 2], vs[i * 3 + 5], .8, .45, 'dark'); beam(vs[i * 3], vs[i * 3 + 3], .6, .4, 'dark')
        # buritan: cembung ke belakang dan miring keluar
        rows = [s.P(1, j / NB, 1) for j in range(NB + 1)] + ([s.C(1, f, 1) for f in (.5, 1)] if s.hq else []); s.rows = rows
        K = 8; vs = [s.S((2 * i / K - 1) * x, y) for x, y, z in rows for i in range(K + 1)]
        mesh(vs, [(j * (K + 1) + i, j * (K + 1) + i + 1, j * (K + 1) + K + 2 + i, j * (K + 1) + K + 1 + i) for j in range(len(rows) - 1) for i in range(K)], 'wood', True, .35)
        for y in s.sternlines(): s.sternbeam(y, .55, .42)
        # linggi, lunas, sirip belakang, daun kemudi
        pts = [s.P(0, 1 - q / 8, 0) for q in range(8)] + [(0, s.keel(q / 40) - .2, s.z(q / 40)) for q in range(0, 11)] + [(0, -s.draft - .2, s.z(.915))]
        pts[0] = (0, pts[0][1] + .7, pts[0][2])
        for p, q in zip(pts, pts[1:]): beam(p, q, .85, .95, 'dark')
        sk = [(0, -s.draft, s.z(.74))] + [(0, s.keel(.74 + .175 * i / 8) + .2, s.z(.74 + .175 * i / 8)) for i in range(9)] + [(0, -s.draft, s.z(.915))]; mesh(sk, [tuple(range(len(sk)))], 'wood', False, .8)
        y1 = s.keel(.955) + .4; r = [(0, -s.draft, s.z(.917)), (0, y1, s.z(.917)), (0, y1, s.z(.965)), (0, -s.draft * .3, s.z(.975)), (0, -s.draft, s.z(.985))]; mesh(r, [tuple(range(5))], 'dark', False, .55)
    def S(s, x, y, out=0.):   # titik di permukaan buritan
        R = s.rows; y = max(R[0][1], min(R[-1][1], y))
        for p, q in zip(R, R[1:]):
            if y <= q[1]: f = (y - p[1]) / max(1e-6, q[1] - p[1]); w = p[0] + (q[0] - p[0]) * f; z = p[2] + (q[2] - p[2]) * f; break
        return (x, y, z + out + w * .17 * (1 - (x / max(w, .01)) ** 2))
    def sw(s, y): R = s.rows; return next((p[0] + (q[0] - p[0]) * (y - p[1]) / max(1e-6, q[1] - p[1]) for p, q in zip(R, R[1:]) if p[1] <= y <= q[1] + 1e-6), R[-1][0])
    def sternlines(s): return [s.rows[-1][1]] + ([s.top(1)] if s.hq else []) + [s.top(1) - s.rail - .5]
    def sternbeam(s, y, w, h):
        x = s.sw(y)
        for i in range(8): beam(s.S(-x + x * i / 4, y, .15), s.S(-x + x * (i + 1) / 4, y, .15), w, h, 'dark')
    def windows(s, y, n, w, wh):   # jendela kecil, kaca redup kebiruan mengikuti lengkung buritan
        for i in range(n):
            x = (i - (n - 1) / 2) * (w + .8); a = lambda dx, dy, o: s.S(x + dx, y + dy, o)
            up = tuple(V(a(0, wh / 2, 0)) - V(a(0, -wh / 2, 0))); beam(a(-w / 2 - .22, 0, .05), a(w / 2 + .22, 0, .05), .7, wh + .45, 'dark', up); beam(a(-w / 2, 0, .24), a(w / 2, 0, .24), .6, wh, 'glow', up)
            beam(a(0, -wh / 2, .55), a(0, wh / 2, .55), .14, .14, 'dark', (0, 0, 1)); beam(a(-w / 2, 0, .55), a(w / 2, 0, .55), .14, .14, 'dark', up)
    def rib(s, t, side, b0, b1, out, w, horn=0.):
        N = 9; ps = [V(s.P(t, b0 + (b1 - b0) * i / N, side, out)) for i in range(N + 1)]
        if horn: ps += [ps[-1] + V((side * horn * .16, horn * .5, -.12 * horn)), ps[-1] + V((-side * horn * .10, horn, -.40 * horn))]
        for i, (p, q) in enumerate(zip(ps, ps[1:])):
            k = min(1, .5 + i * .14) * (1 if i < N else (.8 if i == N else .5)); d = (q - p).normalized() * .12; beam(p - d, q + d, w * 1.25 * k, w * k, 'bone', (0, 0, 1))
    def deck(s, y, t0, t1, n=9):
        ts = [t0 + (t1 - t0) * i / 16 for i in range(17)]; E = [s.edge(t, y) for t in ts]
        for i in range(n):
            vs = [(-max(.05, x - .3) + 2 * max(.05, x - .3) * (i + q) / n, y, z) for x, z in E for q in (0, 1)]
            mesh(vs, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(16)], 'plank')
    def bulkhead(s, t, y0, y1):
        w = s.edge(t, y0)[0] - .2; z = s.z(t); beam((-w, (y0 + y1) / 2, z), (w, (y0 + y1) / 2, z), .4, y1 - y0, 'wood'); beam((0, y0, z - .3), (0, y0 + min(4.6, y1 - y0 - .3), z - .3), 2.6, .3, 'dark', (0, 0, 1))
        beam((-w, y1 + .1, z), (w, y1 + .1, z), .6, .35, 'dark')
    def patch(s, side, t, b, n, w):
        for k in range(n):
            e = s.r.uniform(-.012, .012); d = w * s.r.uniform(.8, 1.15) / s.L; q = b + k * 1.25 / (s.top(t) - s.keel(t))
            beam(s.P(t - d + e, q + .015, side, .3), s.P(t + d + e, q - .02, side, .3), .35, .95, 'plank')
            for f in (-.75, .75): x = V(s.P(t + d * f + e, q - .017 * f, side, .42)); beam(x, x + V((side * .18, 0, 0)), .3, .3, 'iron')
    def port(s, t, y, k=1.):
        for side in (-1, 1):
            x, _, z = s.P(t, s.b(t, y), 1); q = lambda a, h=0, d=0: (side * (x + a), y + h, z + d)
            beam(q(-.1, 0, -1.1 * k), q(-.1, 0, 1.1 * k), .8, 2. * k, 'void')
            for d in (-1.15, 1.15): beam(q(.1, -1.05 * k, d * k), q(.1, 1.05 * k, d * k), .5, .32, 'dark', (0, 0, 1))
            for h in (-1.05, 1.05): beam(q(.1, h * k, -1.3 * k), q(.1, h * k, 1.3 * k), .55, .32, 'dark')
            beam(q(.25, 1.25 * k), q(1.6 * k, 1.9 * k), 2.2 * k, .25, 'plank', (0, 1, 0))
            lathe(q(-1.4 * k), q(2.7 * k), [(0, .6 * k), (3.2 * k, .48 * k), (3.3 * k, .65 * k), (3.8 * k, .65 * k), (3.85 * k, .35 * k), (4.1 * k, .3 * k)], 'iron', 12)
    # ---- tiang & layar. Angin dari kiri (beam reach): semua kain menggembung ke kanan (+x)
    def mast(s, t, h, r, y0=None, broken=False):
        z = s.z(t); y0 = s.D if y0 is None else y0; cyl((0, y0 - .4, z), (0, h, z), r, 'plank', 10, r * .5); cyl((0, y0, z), (0, y0 + .8, z), r * 1.5, 'dark', 10)
        for f in (.36, .68): y = y0 + (h - y0) * f; cyl((0, y, z), (0, y + .5, z), r * 1.02, 'iron', 10)
        if broken:
            for a in range(5): q = a * 1.26; c = (math.cos(q) * r * .3, h - .2, z + math.sin(q) * r * .3); cyl(c, (c[0] * 1.2, h + .7 + 1.2 * (a % 2), c[2]), r * .26, 'plank', 5, .03)
    def nest(s, t, y, r):
        z = s.z(t); lathe((0, y, z), (0, y + 1.8, z), [(0, r * .7), (.3, r), (1.8, r * 1.1)], 'wood', 10); cyl((0, y + 1.7, z), (0, y + 2.05, z), r * 1.18, 'dark', 10)
    def shroud(s, t, y, dt=.03):
        for side in (-1, 1):
            ends = [V(s.C(t + dt * (k + .3), 1, side) if s.hq and t > s.tq else s.P(t + dt * (k + .3), 1.0, side)) for k in range(3)]; a = V((side * .3, y, s.z(t)))
            for e in ends: beam(a, e, .13, .13, 'rope')
            for k in range(3, 8): f = k / 8.5; beam(a + (ends[0] - a) * f, a + (ends[2] - a) * f, .1, .1, 'rope')
    def square(s, t, y, h, w0, w1, belly, yaw=38, emblem=False, tear=.2, holes=2):   # layar persegi, tiangnya diputar mengikuti angin
        r = s.r; nx, ny = 24, 12; c, n_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); zm = s.z(t)
        W = lambda x, y_, z: (x * c - z * n_, y_, zm + x * n_ + z * c)
        cut = [1 - (r.uniform(tear * .5, tear * 1.3) if i % 2 else r.uniform(0, tear * .3)) for i in range(nx + 1)]
        def F(u, v, off=0): a = max(0, 1 - u * u); return W(u * (w0 + (w1 - w0) * v) / 2, y - h * v + h * .10 * a * v, -.8 - off - belly * (.35 + .65 * a) * math.sin(math.pi * min(v * .72 + .04, 1)))
        s.cloth(lambda i, j: F(2 * i / nx - 1, j / ny * cut[i]), nx, ny, holes, (lambda i, j: abs((i + 1) / nx - .5) < .27) if emblem else None)
        e = w0 / 2 + .9; q = .30 + h * .010; cyl(W(-e, y + .25, -.8), W(0, y + .25, -.8), q * .6, 'dark', 8, q); cyl(W(0, y + .25, -.8), W(e, y + .25, -.8), q, 'dark', 8, q * .6)
        for g in (-1, 1): cyl(W(g * e * .85, y + .3, -.8), (0, y + 2.2, zm), .07, 'rope', 5)
        if emblem:   # lambang d4: roda kemudi patah, sama dengan yang di punggung Bone Warden
            k = min(w0, h) * .29
            def patch(pts, off, m, N=5):
                cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts); g = []
                fine = [((p[0] * (4 - a) + q[0] * a) / 4, (p[1] * (4 - a) + q[1] * a) / 4) for p, q in zip(pts, pts[1:] + pts[:1]) for a in range(4)]; M = len(fine)
                for a in range(N + 1): g += [F((cx + (p[0] - cx) * a / N) * k * 2 / w0, .43 - (cy + (p[1] - cy) * a / N) * k / h, off) for p in fine]
                mesh(g, [(a * M + i, a * M + (i + 1) % M, a * M + M + (i + 1) % M, a * M + M + i) for a in range(N) for i in range(M)], m, True)
            pol = lambda a, r_: (r_ * math.cos(a), r_ * math.sin(a)); st = math.pi / 6
            for g in range(12):
                if g not in (1, 2): patch([pol(g * st, .62), pol(g * st + st * 1.02, .62), pol(g * st + st * 1.02, .86), pol(g * st, .86)], .5, 'bone', 3)
            for g in range(8):
                a = g * math.pi / 4 + .39; L = .5 if g in (0, 1) else 1.18; w = .075; d = lambda r_, q: (r_ * math.cos(a) - q * math.sin(a), r_ * math.sin(a) + q * math.cos(a)); patch([d(.1, -w), d(L, -w * 1.3), d(L, w * 1.3), d(.1, w)], .58, 'bone', 3)
            patch([pol(g * math.pi / 4, .26) for g in range(8)], .66, 'bone', 3)
    def cloth(s, F, nx, ny, holes, keep=None):
        r = s.r; vs = [F(i, j) for j in range(ny + 1) for i in range(nx + 1)]; n = nx + 1; tri = {}
        for j in range(ny):
            for i in range(nx): a = j * n + i; tri[i, j, 0] = (a, a + 1, a + n + 1); tri[i, j, 1] = (a, a + n + 1, a + n)
        for _ in range(holes):
            for _ in range(50):
                i, j = r.randrange(3, nx - 4), r.randrange(2, ny - 4)
                if not keep or not keep(i, j): break
            for k in range(r.choice((1, 2))):
                for q in ((i + k, j + k, 0), (i + k, j + k, 1), (i + k + 1, j + k, 1), (i + k, j + k + 1, 0)): tri.pop(q, None)
        mesh(vs, list(tri.values()), 'navy', True, .1)
    def side(s, a0, a1, b0, b1, belly, tear=.14, holes=1, spar=False):   # layar samping: a = tepi depan (atas, bawah), b = tepi belakang (atas, bawah)
        r = s.r; a0, a1, b0, b1 = map(V, (a0, a1, b0, b1)); nx, ny = 14, 16
        foot = [1 - (r.uniform(tear * .5, tear * 1.2) if i % 2 else r.uniform(0, tear * .25)) for i in range(nx + 1)]; lee = [1 - (r.uniform(tear * .4, tear) if j % 2 else 0) * (j / ny) for j in range(ny + 1)]
        def F(i, j):
            v = j / ny * (1 - (1 - foot[i]) * j / ny); u = i / nx * (1 - (1 - lee[j]) * (i / nx) ** 3); p = (a0 + (a1 - a0) * v) * (1 - u) + (b0 + (b1 - b0) * v) * u
            return p + V((belly * math.sin(math.pi * u) * math.sin(math.pi * (.12 + .78 * v)), 0, 0))
        s.cloth(F, nx, ny, holes)
        if spar: cyl(a0, b0 + (b0 - a0) * .08, .34, 'dark', 8, .2); cyl(a1 - V((0, .3, 0)), b1 + (b1 - a1) * .08 - V((0, .3, 0)), .36, 'dark', 8, .24)
        else: beam(a0, a1, .13, .13, 'rope'); t = clamp((b1.z + 2.5) / s.L + .5); beam(b1, V(s.C(t, 1, 1) if s.hq and t > s.tq else s.P(t, 1, 1)), .1, .1, 'rope')
    def flag(s, t, y, k=1.):
        z = s.z(t); pts = [(0, 0), (0, 2.2), (2.2, 1.95), (4.6, 2.2), (3.5, 1.45), (5, .9), (3.2, .75), (3.6, .05), (1.8, .35)]; mesh([(a * k * .5, y + b * k, z + .3 + a * k * .86) for a, b in pts], [tuple(range(len(pts)))], 'navy', False, .12)
    def bowsprit(s, l, up, k):
        x, y, z = s.P(0, 1, 0); p = V((0, y - .2, z + l * .22)); q = V((0, y + up, z - l)); s.tip = q; s.nose = V((0, y, z)); cyl(p, q, k * .55, 'plank', 10, k * .28)
        for f in (.42, .72): c = p + (q - p) * f; d = (q - p).normalized() * .22; cyl(c - d, c + d, k * .62, 'iron', 10)
    def stem(s, y, out=0.):   # titik di garis linggi pada ketinggian y
        b = clamp(s.b(0, y)); return V((0, y, s.P(0, b, 0)[2] - out))
    def beak(s, k, m='dark'):   # linggi melengkung ke depan lalu bergelung, menopang tiang haluan
        y = s.nose.y; ps = [s.stem(y - 5.2 * k, .1), s.stem(y - 4. * k, .5 * k), s.stem(y - 3. * k, 1.5 * k)]; o = ps[-1]
        ps += [o + V((0, a * k, b * k)) for a, b in ((.75, -1.25), (1.6, -2.1), (2.3, -2.2), (2.45, -1.65), (2.0, -1.35))]
        for i, (p, q) in enumerate(zip(ps, ps[1:])): d = (q - p).normalized() * .12 * k; w = k * (1.15 - .1 * i); beam(p - d, q + d, w * .8, w, m, (1, 0, 0))
        for side in (-1, 1): beam(s.P(.05, .88, side, .15), ps[3], .3 * k, .4 * k, 'dark'); beam(s.P(.04, .74, side, .15), ps[2], .3 * k, .4 * k, 'dark')
        s.nose2 = ps[4]
    def spine(s, k, y0):   # ruas tulang belakang memanjat linggi dari garis air sampai gelungan haluan
        y1 = s.nose.y - 4.6 * k; n = max(4, round((y1 - y0) / (1.05 * k)))
        for i in range(n):
            f = i / n; g = .8 + .35 * f; a, b = s.stem(y0 + (y1 - y0) * f, .55), s.stem(y0 + (y1 - y0) * (i + .74) / n, .55); beam(a, b, 1.25 * k * g, 1.05 * k * g, 'bone', (1, 0, 0))
            m = (a + b) / 2; beam(m, m + V((0, .25, -1.)) * k * g, .34 * k, .5 * k, 'bone')
            for side in (-1, 1): beam(m, m + V((side * 1.15, .3, .35)) * k * g, .34 * k, .42 * k, 'bone')

def lantern(c, k=1.):
    x, y, z = c; beam((x, y - .7 * k, z), (x, y + .7 * k, z), 1.05 * k, 1.05 * k, 'glow')
    for h in (-.85, .75): beam((x, y + h * k, z), (x, y + (h + .22) * k, z), 1.4 * k, 1.4 * k, 'iron')
    for a in (-1, 1):
        for b in (-1, 1): beam((x + a * .55 * k, y - .75 * k, z + b * .55 * k), (x + a * .55 * k, y + .8 * k, z + b * .55 * k), .2 * k, .2 * k, 'iron')
    cyl((x, y + .95 * k, z), (x, y + 1.5 * k, z), .5 * k, 'iron', 6, .1)
def sternlamp(s, k):   # satu lentera saja, berdiri di tengah pagar buritan
    a = V(s.S(0, s.rows[-1][1], .1)); b = a + V((0, 1.5 * k, .9 * k)); beam(a, b, .32 * k, .32 * k, 'iron'); lantern(b + V((0, .8 * k, 0)), k)
def crew(x, y, z, face=0, hat=False):
    q = lambda a, b, c: (x + a * math.cos(face) - c * math.sin(face), y + b, z + a * math.sin(face) + c * math.cos(face))
    for d in (-.45, .45): beam(q(d, 0, 0), q(d, 2, 0), .32, .32, 'bone'); beam(q(d * 2.4, 3.9, 0), q(d * 2.8, 2.1, -.3), .28, .28, 'bone')
    beam(q(0, 1.9, 0), q(0, 2.5, 0), 1.3, .8, 'navy'); beam(q(0, 2.6, 0), q(0, 3.9, 0), 1.35, .75, 'bone'); beam(q(-1.2, 3.85, 0), q(1.2, 3.85, 0), .3, .3, 'bone'); beam(q(0, 4.05, 0), q(0, 5, 0), .95, .95, 'bone')
    for d in (-.22, .22): beam(q(d, 4.5, -.4), q(d, 4.72, -.4), .24, .25, 'glow')
    if hat: beam(q(-1, 5.05, 0), q(1, 5.05, 0), 1.3, .3, 'navy'); beam(q(0, 5.1, 0), q(0, 5.6, 0), 1, 1, 'navy')
def wheel(y, z, k=1.):
    beam((0, y, z), (0, y + 2.4 * k, z), .6, .8, 'dark', (0, 0, 1)); c = V((0, y + 2.6 * k, z + .6)); n = 14
    for i in range(n): a, b = [c + V((math.cos(2 * math.pi * j / n), math.sin(2 * math.pi * j / n), 0)) * 1.4 * k for j in (i, i + 1)]; beam(a, b, .3, .3, 'plank', (0, 0, 1))
    for i in range(8): d = V((math.cos(i * .785 + .39), math.sin(i * .785 + .39), 0)); beam(c, c + d * 2 * k, .2, .2, 'plank', (0, 0, 1))
def jibs(s, t, tops, back, belly):   # layar segitiga depan, berjajar terpisah di tali masing-masing
    z = s.z(t); n = len(tops)
    for i, y in enumerate(tops):
        f = 1 - i * (.72 / n if n > 1 else 0); tack = s.nose + (s.tip - s.nose) * f + V((0, .5, 0)); mastpt = V((0, y, z - .6)); beam(mastpt, tack, .13, .13, 'rope')
        head = mastpt + (tack - mastpt) * (.17 if n > 1 else .12); foot = mastpt + (tack - mastpt) * .97
        clew = V((1.2, foot.y + (y - foot.y) * .03, foot.z + (z - foot.z) * (.72 if n > 1 else .80))); s.side(head, foot, head + V((0, -.3, .25)), clew, belly, holes=i % 2, tear=.11)

# ================= d1 SLOOP: 1 tiang
A = Ship(seed=4, L=30, W=5, D=4.4, rail=2., draft=3.4, rise=2.2, stern=2., rb=2.4, rs=2.6, hq=0, tq=1, aura=False, inner=(.30, .345, .39), holes={1: [(6, .29, .37), (7, .27, .42), (8, .31, .40)], -1: [(7, .56, .66), (8, .54, .62)]})
grp('A'); A.shell(); A.deck(A.D, .05, 1); [A.port(t, A.D + .55, .78) for t in (.50, .69)]; A.mast(.42, 29, .62); A.patch(1, .60, .42, 2, 1.8); A.patch(-1, .40, .46, 2, 1.8)
A.bowsprit(8.5, 3.4, .75); A.beak(.62); A.windows(A.top(1) - 1.5, 2, 1.2, 1.1); sternlamp(A, .75); wheel(A.D, A.z(.88), .9); A.shroud(.42, 20, .04); A.flag(.42, 26.6, .7)
grp('As'); A.square(.42, 26, 5.2, 7.5, 10, 1.3, tear=.25, holes=1); A.square(.42, 20, 9.6, 10.5, 12.5, 2.2); jibs(A, .42, (22,), .22, 2.2)
grp('Ac'); crew(-1.2, A.D, A.z(.86)); crew(1.4, A.D, A.z(.27), .4)

# ================= d2 BRIGANTINE: 2 tiang, layar samping besar di belakang
C = Ship(seed=11, L=44, W=7, D=5.8, rail=2.4, draft=4.8, rise=3., stern=2.8, rb=3.6, rs=3.6, hq=2.6, tq=.74, aura=False, inner=(.50, .54, .58), holes={1: [(6, .51, .56), (7, .48, .60), (8, .50, .57)], -1: [(7, .52, .62), (8, .50, .58)]})
grp('C'); C.shell(); C.deck(C.D, .05, .74); QC = C.top(.80) + .5; C.deck(QC, .74, 1); C.bulkhead(.74, C.D, QC); [C.port(t, C.D + .5, .9) for t in (.42, .545, .67)]
for t_, h_ in ((.17, 1.6), (.235, 1.9), (.30, 1.6)):
    for g_ in (-1, 1): C.rib(t_, g_, .12, 1.0, .42, .7, h_)
C.mast(.30, 39, .82); C.mast(.62, 40, .82); C.nest(.62, 28.5, 1.5); C.bowsprit(13, 5.4, 1.); C.beak(.92, 'bone'); C.windows(C.top(1) + .2, 3, 1.5, 1.7); sternlamp(C, 1.); wheel(QC, C.z(.88)); C.patch(1, .82, .56, 2, 2.4)
C.shroud(.30, 27, .03); C.shroud(.62, 28, .03); C.flag(.62, 37, .95); C.flag(.30, 36.2, .8)
grp('Cs'); C.square(.30, 35.4, 7, 9.5, 12.5, 1.6, tear=.26); C.square(.30, 27.4, 12, 13, 15.5, 2.6); C.square(.62, 36.4, 7, 9.5, 12, 1.6, tear=.26, holes=1)
z_ = C.z(.62); C.side((0, 26.5, z_ + .9), (0, QC + 5.4, z_ + .9), (1.2, 32.5, z_ + 12), (2.6, QC + 6.8, z_ + 18.5), 2., spar=True, holes=2); jibs(C, .30, (30, 24), .19, 2.8)
grp('Cc'); crew(-1.5, QC, C.z(.865), 0, True); crew(2.4, C.D, C.z(.46), .5); crew(-2.6, C.D, C.z(.56), -.6)

# ================= d3 GALLEON: 3 tiang, celah cahaya samar
G = Ship(seed=23, L=60, W=9, D=7.8, rail=2.6, draft=6.2, rise=3.8, stern=4., rb=5., rs=5., hq=4.4, tq=.70, aura=True, inner=(), holes={1: [(8, .335, .40), (9, .44, .50), (7, .47, .52)], -1: [(8, .42, .48), (9, .34, .39), (7, .52, .56)]})
grp('G'); G.shell(); G.deck(G.D, .05, .70); QG = G.top(.76) + 1.8; G.deck(QG, .70, 1); G.bulkhead(.70, G.D, QG); [G.port(t, G.D - 1.7, .98) for t in (.555, .635, .715, .795, .87)]
for i_, t_ in enumerate((.16, .22, .28, .34, .40)):
    for g_ in (-1, 1): G.rib(t_, g_, .10, 1.0, .48, .85, (1.8, 2.2, 2.4, 2.2, 1.8)[i_])
G.mast(.25, 47, 1.02); G.mast(.51, 52, 1.12); G.mast(.79, 43, .9, QG); G.nest(.51, 36, 1.9); G.bowsprit(17, 7., 1.3); G.beak(1.2, 'bone'); G.spine(1.0, .8); G.windows(G.top(1) + .8, 4, 1.7, 2.1); sternlamp(G, 1.35); wheel(QG, G.z(.90), 1.1); G.patch(-1, .62, .40, 2, 2.6); G.patch(1, .92, .62, 2, 2.4)
for t_, y_ in ((.25, 33), (.51, 36), (.79, 31)): G.shroud(t_, y_, .024)
G.flag(.51, 48.6, 1.2); G.flag(.25, 44, 1.); G.flag(.79, 40.2, .9)
grp('Gs')
for t_, top_, k_ in ((.25, 43.4, .92), (.51, 48, 1.)): G.square(t_, top_, 6 * k_, 9.5 * k_, 12 * k_, 1.4, tear=.28, holes=1); G.square(t_, top_ - 7.4 * k_, 9.5 * k_, 13 * k_, 16 * k_, 2.2); G.square(t_, top_ - 18.6 * k_, 12.5 * k_, 17 * k_, 19.5 * k_, 2.9, holes=3)
G.square(.79, 39.6, 7, 9, 11.5, 1.5, tear=.26, holes=1); z_ = G.z(.79); G.side((0, 30.4, z_ + 1), (0, QG + 5.6, z_ + 1), (1.4, 36.5, z_ + 11.5), (2.8, QG + 7, z_ + 18.5), 2.2, spar=True, holes=2)
jibs(G, .25, (39, 32, 25), .15, 3.2); z_, y_ = G.z(.79), G.z(.51); G.side((0, 34, z_ - 1), (0, 19.5, y_ + 3), (0, 33.6, z_ - .8), (1.8, 20, z_ - 2), 1.8)
grp('Gc'); crew(-1.8, QG, G.z(.885), 0, True); crew(3.6, G.D, G.z(.43), .6); crew(-3.6, G.D, G.z(.36), -.5); crew(2.6, G.D, G.z(.6), .4)

# ================= d4 MAN O' WAR: 4 tiang, dua geladak meriam
M = Ship(seed=37, L=80, W=11.5, D=11, rail=2.8, draft=7.6, rise=5., stern=5.4, rb=6.5, rs=6.8, hq=6., tq=.68, aura=True, inner=(), holes={1: [(7, .33, .385), (8, .41, .475), (7, .50, .55), (8, .27, .31), (6, .43, .48)], -1: [(7, .40, .46), (8, .32, .37), (7, .52, .57), (8, .48, .53), (6, .35, .39)]})
grp('M'); M.shell(); M.deck(M.D, .05, .68); QM = M.top(.74) + 2.8; M.deck(QM, .68, 1); M.bulkhead(.68, M.D, QM)
for t in (.585, .655, .725, .795): M.port(t, M.D - 4.6, 1.05)
for t in (.62, .69, .76): M.port(t, M.D - 1.1, .95)
for i_, t_ in enumerate((.29, .335, .38, .425, .47, .515, .56)):
    for g_ in (-1, 1): M.rib(t_, g_, .08, 1.0, .5, 1., (2.2, 2.6, 2.9, 3., 2.9, 2.6, 2.2)[i_])
M.mast(.21, 56, 1.2); M.mast(.43, 63, 1.35); M.mast(.65, 57, 1.2); M.mast(.85, 41, .95, QM, True); M.nest(.43, 45, 2.2); M.nest(.21, 40, 1.9); M.bowsprit(22, 9, 1.6); M.beak(1.6, 'bone'); M.spine(1.3, .8)
M.windows(M.top(1) - 4.6, 4, 1.8, 2.1); M.windows(M.top(1) + 2, 5, 1.8, 2.6); sternlamp(M, 1.8); wheel(QM, M.z(.925), 1.2); M.patch(1, .90, .42, 3, 3); M.patch(-1, .62, .34, 2, 3)
for t_, y_ in ((.21, 40), (.43, 45), (.65, 41), (.85, 34)): M.shroud(t_, y_, .02)
M.flag(.43, 59, 1.5); M.flag(.21, 52.6, 1.2); M.flag(.65, 53.6, 1.2)
grp('Ms')
for t_, top_, k_ in ((.21, 52, 1.0), (.43, 58.6, 1.12), (.65, 53, 1.0)):
    M.square(t_, top_, 6.6 * k_, 10 * k_, 13 * k_, 1.6, tear=.28, holes=1); M.square(t_, top_ - 8 * k_, 10.4 * k_, 14 * k_, 17 * k_, 2.4); M.square(t_, top_ - 20.4 * k_, (13.4 if t_ < .6 else 10) * k_, 18 * k_, 20.5 * k_, 3.2, holes=2, emblem=t_ == .43)
z_ = M.z(.85); M.side((0, 36, z_ + 1), (0, QM + 6.6, z_ + 1), (1.6, 43.5, z_ + 13), (3.2, QM + 9.4, z_ + 20.5), 2.6, spar=True, holes=2, tear=.13)
jibs(M, .21, (47, 39, 31), .12, 3.8); y_ = M.z(.65); M.side((0, 37, z_ - 1), (0, 25, y_ + 3.4), (0, 36.6, z_ - .8), (1.8, 26, z_ - 2), 1.8)
grp('Mc'); crew(-2.2, QM, M.z(.91), 0, True); crew(4.4, M.D, M.z(.36), .6); crew(-4.4, M.D, M.z(.31), -.5); crew(3.4, M.D, M.z(.55), .4); crew(4, QM, M.z(.76), .3); crew(0, 45.4, M.z(.43) - 1.3)
grp('man'); man(0, 0)

SH = dict(A=A, C=C, G=G, M=M); pts = {'sea0': (0, 0, 0)}
for n_, q_ in SH.items(): pts.update({n_ + 'bow': q_.P(0, 1, 0), n_ + 'stern': (0, 0, q_.P(1, 1, 0)[2]), n_ + 'L': (-q_.W, 0, 0), n_ + 'R': (q_.W, 0, 0), n_ + 'lamp': tuple(V(q_.S(0, q_.rows[-1][1])) + V((0, 2, 1))), n_ + 'win': q_.S(q_.W * .3, q_.top(1) + (q_.hq * .2 if q_.hq else -1.5), .4),
                                       n_ + 'counter': q_.P(.95, .35, 1), n_ + 'nose': tuple(q_.nose2)})
pts.update(Ajib=(1.5, A.top(0) + 7.5, A.z(.1)), Cjib=(2, C.top(0) + 8, C.z(.06)), Cgaff=(2.6, 21, C.z(.84)), Crib=C.P(.30, .5, 1, .6), Ahole=A.P(.35, .47, 1), Cbone=C.P(.235, .5, 1, .6),
           Gjib=(2, G.top(0) + 10, G.z(.03)), Ggaff=(2.8, 27, G.z(.92)), Gaura=G.P(.47, .59, 1), Mjib=(2, M.top(0) + 13, M.z(.0)), Mgaff=(3, 33, M.z(.98)), Maura=M.P(.44, .53, 1), Mspine=tuple(M.stem(5, 1.4)), Gspine=tuple(G.stem(4, 1.2)), Mwheel=(4, 28, M.z(.43) - 4), Mrib=M.P(.425, .3, 1, .6))
studio(pts); sc.view_layers[0].freestyle_settings.linesets[0].linestyle.thickness = 1.7
v = {}
for n_, q_, h_ in (('A', A, 30), ('C', C, 41), ('G', G, 53), ('M', M, 64)):
    f_ = [n_, n_ + 's', n_ + 'c']; L_ = q_.L; m_ = (h_ - q_.draft) / 2; span = L_ * 1.75; hh = h_ + q_.draft + 3; zc = -L_ * .08; k_ = L_ / 48
    v[n_ + '_side'] = (f_, (300, m_, zc), (0, m_, zc), (1600, round(1600 * hh / span)), span)
    v[n_ + '_front'] = (f_, (0, m_, -300), (0, m_, 0), (900, 1200), hh); v[n_ + '_rear'] = ([n_, n_ + 'c'], (0, m_, 300), (0, m_, 0), (900, 1200), hh)
    v[n_ + '_hero'] = (f_, (62 * k_, 17 * k_, -64 * k_), (0, h_ / 2 - 3, -5 * k_), (1800, 1500), None, 34)
    v[n_ + '_back'] = (f_, (44 * k_, 20 * k_, 74 * k_), (0, h_ / 2 - 3, 0), (1500, 1400), None, 34)
    v[n_ + '_stern'] = ([n_, n_ + 'c'], (24 * k_, 10 * k_, 58 * k_), (0, 5 * k_, 17 * k_), (1300, 950), None, 50)
    v[n_ + '_bow'] = ([n_, n_ + 'c'], (24 * k_, 12 * k_, -58 * k_), (0, 6 * k_, -21 * k_), (1300, 950), None, 50)
run(v)
