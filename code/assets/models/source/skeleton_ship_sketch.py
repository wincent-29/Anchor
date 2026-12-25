# Sketsa kapal faksi Skeleton: Sloop, Brigantine, Galleon (blok kasar, bukan aset final). Pakai sketch_kit.py
#   blender --background --python skeleton_ship_sketch.py -- <folder render> [nama tampak ...]
# y = 0 di garis air, haluan = -z. Acuan: Silent Mary (rusuk terbuka, layar berumbai), Sea of Thieves (rahang di haluan, layar tua).
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sketch_kit import *
import random
COL.update(wood=(.17, .125, .10), plank=(.27, .21, .16), dark=(.075, .058, .055), void=(.012, .014, .02), navy=(.075, .15, .25), glow=(.25, .80, 1.), bone=(.74, .68, .54))
mat('glow').node_tree.nodes['Color Ramp'].color_ramp.elements[0].color = (*COL['glow'], 1)

PROF = [(0, .03), (.07, .34), (.18, .60), (.32, .80), (.48, .93), (.64, 1.), (.80, 1.), (1., .96)]
NB, NT = 11, 44
def width(b):
    for (p, u), (q, v) in zip(PROF, PROF[1:]):
        if b <= q: return u + (v - u) * (b - p) / (q - p)
    return PROF[-1][1]
class Ship:
    def __init__(s, **k): s.__dict__.update(k); s.r = random.Random(s.seed)
    def z(s, t): return (t - .5) * s.L
    def half(s, t):
        w = s.W * math.sin(min(t / .42, 1) * math.pi / 2) ** .72
        return w * (1 - .2 * max(0, (t - .55) / .45) ** 2)
    def keel(s, t): return -s.draft + (s.draft + .35 * s.D) * max(0, (.27 - t) / .27) ** 2.3
    def top(s, t): return s.D + s.rail + s.rise * max(0, (.4 - t) / .4) ** 1.7 + .12 * s.D * max(0, (t - .6) / .4) ** 1.6
    def P(s, t, b, side, out=0.):
        w = s.half(t) * width(min(b, 1)) ** (1 + .9 * max(0, (.3 - t) / .3)); k = s.keel(t)
        return (side * (w + out), k + (s.top(t) - k) * b, s.z(t))
    def b(s, t, y): return (y - s.keel(t)) / (s.top(t) - s.keel(t))
    # ---- lambung
    def shell(s):
        for side in (-1, 1):
            vs = [s.P(i / NT, j / NB, side) for i in range(NT + 1) for j in range(NB + 1)]; n = NB + 1
            gone = {(i, j) for j, a, c in s.holes.get(side, []) for i in range(NT) if a <= i / NT < c}
            fs = [(i * n + j, i * n + n + j, i * n + n + j + 1, i * n + j + 1) for i in range(NT) for j in range(NB) if (i, j) not in gone]
            mark(mesh(vs, fs, 'wood', True, .4))
            for i in range(NT):   # tutup pagar & lis
                t, u = i / NT, (i + 1) / NT
                beam(s.P(t, 1.01, side), s.P(u, 1.01, side), .8, .45, 'dark')
                b1, b2 = s.b(t, s.top(t) - s.rail - .5), s.b(u, s.top(u) - s.rail - .5)
                if b1 < 1: beam(s.P(t, b1, side, .2), s.P(u, b2, side, .2), .4, .55, 'dark')
            for t in s.inner:   # rusuk dalam yang terlihat dari lubang
                s.rib(t, side, .06, .97, -.75, s.W * .075, 'bone')
            if s.hq: s.castle(side, s.tq, 1., s.hq)
            if s.hf: s.castle(side, .0, s.tf, s.hf)
        # buritan rata
        e = [s.P(1, j / NB, 1) for j in range(NB + 1)]
        if s.hq: e.append((e[-1][0] * .93, e[-1][1] + s.hq, e[-1][2] + s.hq * .16))
        v = [(-x, y, z) for x, y, z in e] + e[::-1]; mesh(v, [tuple(range(len(v)))], 'wood', False, .4)
        x, y, z = e[-1]; beam((-x - .4, y, z), (x + .4, y, z), .9, .6, 'dark')
        # linggi & lunas
        pts = [(0, s.top(0) + .9, s.z(0) - .5)] + [(0, s.keel(q / 40) - .2, s.z(q / 40) - .4 * (q == 0)) for q in range(0, 13)] + [(0, -s.draft - .2, s.z(1) + .2)]
        for p, q in zip(pts, pts[1:]): beam(p, q, .9, 1., 'dark')
        beam((0, -s.draft, s.z(1) + .9), (0, s.D * .75, s.z(1) + .9), .5, 1.5, 'dark', (0, 0, 1))
    def hold(s, t0, t1):   # sekat gelap di tengah lambung: lubang tidak tembus pandang
        ts = [t0 + (t1 - t0) * i / 12 for i in range(13)]; vs = []
        for t in ts: vs += [(0, s.keel(t) + .3, s.z(t)), (0, s.D - .2, s.z(t))]
        mesh(vs, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(12)], 'void')
    def patch(s, side, t, b, n, w):   # papan tambalan dipaku miring
        for k in range(n):
            e = s.r.uniform(-.012, .012); d = w * s.r.uniform(.8, 1.15) / s.L; q = b + k * 1.25 / (s.top(t) - s.keel(t))
            beam(s.P(t - d + e, q + .015, side, .3), s.P(t + d + e, q - .02, side, .3), .35, .95, 'plank')
            for f in (-.75, .75): x = V(s.P(t + d * f + e, q - .017 * f, side, .42)); beam(x, x + V((side * .18, 0, 0)), .3, .3, 'iron')
    def castle(s, side, t0, t1, h):   # geladak naik: dinding tambahan di atas pagar
        n = 10; ts = [t0 + (t1 - t0) * i / n for i in range(n + 1)]; vs = []
        for t in ts:
            x, y, z = s.P(t, 1, side); lean = h * .16 * (t - t0) / (t1 - t0) if t1 == 1 else 0
            vs += [(x, y, z), (x * .965, y + h / 2, z + lean / 2), (x * .93, y + h, z + lean)]
        mark(mesh(vs, [(i * 3 + j, i * 3 + 3 + j, i * 3 + 4 + j, i * 3 + 1 + j) for i in range(n) for j in (0, 1)], 'plank', True, .4))
        for i in range(n): beam(vs[i * 3 + 2], vs[i * 3 + 5], .85, .5, 'dark')
        a, c = (vs[0], vs[2]) if t1 == 1 else (vs[-3], vs[-1]); beam(a, c, .7, .9, 'dark', (0, 0, 1))
    def rib(s, t, side, b0, b1, out, w, m='bone', horn=0.):   # tulang rusuk mengikuti lambung; horn = ujungnya mencuat ke atas
        N = 9; ps = [V(s.P(t, b0 + (b1 - b0) * i / N, side, out)) for i in range(N + 1)]
        if horn: ps += [ps[-1] + V((side * horn * .22, horn * .5, -.12 * horn)), ps[-1] + V((-side * horn * .08, horn, -.42 * horn))]
        for i, (p, q) in enumerate(zip(ps, ps[1:])):
            k = min(1, .5 + i * .14) * (1 if i < N else (.8 if i == N else .5)); d = (q - p).normalized() * .12; beam(p - d, q + d, w * 1.25 * k, w * k, m, (0, 0, 1))
        return ps[-1]
    def deck(s, y, t0, t1, n=9):
        ts = [t0 + (t1 - t0) * i / 16 for i in range(17)]
        for i in range(n):
            vs = []
            for t in ts:
                w = max(.05, abs(s.P(t, min(1, s.b(t, y)), 1)[0]) - .3); vs += [(-w + 2 * w * i / n, y, s.z(t)), (-w + 2 * w * (i + 1) / n, y, s.z(t))]
            mesh(vs, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(16)], 'plank')
    def bulkhead(s, t, y0, y1):
        w = abs(s.P(t, .95, 1)[0]) - .2; z = s.z(t); beam((-w, (y0 + y1) / 2, z), (w, (y0 + y1) / 2, z), .4, y1 - y0, 'wood')
        f = z - .3 if t > .5 else z + .3
        beam((0, y0, f), (0, y0 + min(4.6, y1 - y0 - .3), f), 2.6, .3, 'dark', (0, 0, 1))
        for q in (-1, 1): lantern((q * 2.4, y0 + min(4.2, y1 - y0 - .6), f - .3 if t > .5 else f + .3), .55)
    # ---- meriam di lubang tembak
    def port(s, t, y, k=1.):
        for side in (-1, 1):
            x = abs(s.P(t, s.b(t, y), 1)[0]); z = s.z(t); q = lambda a, h=0, d=0: (side * (x + a), y + h, z + d)
            beam(q(-.1, 0, -1.15 * k), q(-.1, 0, 1.15 * k), .8, 2.1 * k, 'void')
            for d in (-1.2, 1.2): beam(q(.1, -1.1 * k, d * k), q(.1, 1.1 * k, d * k), .5, .35, 'dark', (0, 0, 1))
            for h in (-1.1, 1.1): beam(q(.1, h * k, -1.35 * k), q(.1, h * k, 1.35 * k), .55, .35, 'dark')
            beam(q(.25, 1.3 * k), q(1.7 * k, 2. * k), 2.3 * k, .25, 'plank', (0, 1, 0))
            lathe(q(-1.4 * k), q(3. * k), [(0, .62 * k), (3.5 * k, .5 * k), (3.6 * k, .68 * k), (4.1 * k, .68 * k), (4.15 * k, .36 * k), (4.4 * k, .3 * k)], 'iron', 12)
    # ---- tiang & layar
    def mast(s, t, h, r, y0=None, broken=False):
        z = s.z(t); y0 = s.D if y0 is None else y0; cyl((0, y0 - .4, z), (0, h, z), r, 'plank', 10, r * .62); cyl((0, y0, z), (0, y0 + .8, z), r * 1.5, 'dark', 10)
        if broken:   # patahan runcing, ujungnya menggantung di tali
            for a in range(5): q = a * 1.26; c = (math.cos(q) * r * .4, h - .2, z + math.sin(q) * r * .4); cyl(c, (c[0] * 1.2, h + .8 + 1.3 * (a % 2), c[2]), r * .3, 'plank', 5, .03)
        return z
    def nest(s, t, y, r):
        z = s.z(t); lathe((0, y, z), (0, y + 2, z), [(0, r * .7), (.3, r), (2, r * 1.1)], 'wood', 10); cyl((0, y + 1.9, z), (0, y + 2.25, z), r * 1.18, 'dark', 10)
    def shroud(s, t, y, dt=.05):
        for side in (-1, 1):
            ends = [V(s.P(t + dt * (k + .4), 1.02, side)) for k in range(3)]; a = V((side * .3, y, s.z(t)))
            for e in ends: beam(a, e, .13, .13, 'rope')
            for k in range(2, 8): f = k / 8.5; beam(a + (ends[0] - a) * f, a + (ends[2] - a) * f, .1, .1, 'rope')
    def sail(s, z, y, h, w0, w1, belly, emblem=False, tear=.3, holes=5, tilt=0.):
        r = s.r; nx, ny = 26, 12; tl = math.tan(math.radians(tilt))
        cut = [1 - (r.uniform(tear * .55, tear * 1.25) if i % 2 else r.uniform(0, tear * .28)) for i in range(nx + 1)]
        if emblem: cut = [max(c, .74) for c in cut]
        def S(u, v, off=0): a = max(0, 1 - u * u); return (u * (w0 + (w1 - w0) * v) / 2, y - h * v + .5 * a * v - tl * u * w0 / 2, z - .7 - off - belly * a * math.sin(math.pi * min(v * .75 + .1, 1)))
        vs = [S(2 * i / nx - 1, j / ny * cut[i]) for j in range(ny + 1) for i in range(nx + 1)]; n = nx + 1; tri = {}
        for j in range(ny):
            for i in range(nx): a = j * n + i; tri[i, j, 0] = (a, a + 1, a + n + 1); tri[i, j, 1] = (a, a + n + 1, a + n)
        for _ in range(holes):   # sobekan: jajar genjang miring
            while True:
                i, j = r.randrange(2, nx - 4), r.randrange(2, ny - 4)
                if not emblem or abs((i + 1) / nx - .5) > .27: break
            for k in range(r.choice((2, 3))):
                for q in ((i + k, j + k, 0), (i + k, j + k, 1), (i + k + 1, j + k, 1), (i + k, j + k + 1, 0)): tri.pop(q, None)
        mesh(vs, list(tri.values()), 'navy', True, .1)
        e = w0 / 2 + 1; cyl((-e, y + .25 + tl * e, z - .75), (e, y + .25 - tl * e, z - .75), .36 + h * .008, 'dark', 8)
        for q in (-1, 1):
            cyl((q * e * .9, y + .3 - q * tl * e * .9, z - .7), (0, y + 2.4, z), .08, 'rope', 5)
        if emblem:   # tengkorak di layar
            cu, cv, k = 0, .40, min(w0, h) * .30
            def patch(pts, off, m, N=5):
                cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts); g = []
                fine = [((p[0] * (4 - a) + q[0] * a) / 4, (p[1] * (4 - a) + q[1] * a) / 4) for p, q in zip(pts, pts[1:] + pts[:1]) for a in range(4)]; M = len(fine)
                for a in range(N + 1):
                    for p in fine: g.append(S(cu + (cx + (p[0] - cx) * a / N) * k * 2 / w0, cv - (cy + (p[1] - cy) * a / N) * k / h, off))
                mesh(g, [(a * M + i, a * M + (i + 1) % M, a * M + M + (i + 1) % M, a * M + M + i) for a in range(N) for i in range(M)], m, True)
            patch([(-.55, 1), (.55, 1), (1, .5), (1, -.1), (.62, -.42), (.62, -.95), (-.62, -.95), (-.62, -.42), (-1, -.1), (-1, .5)], .22, 'bone')
            for q in (-1, 1): patch([(q * .2, .3), (q * .72, .48), (q * .76, 0), (q * .3, -.08)], .36, 'void')
            patch([(0, -.08), (.15, -.38), (-.15, -.38)], .36, 'void')
            for q in (-.3, 0, .3): patch([(q - .045, -.6), (q + .045, -.6), (q + .045, -.95), (q - .045, -.95)], .36, 'void')
    def stay(s, a, b, n, k):   # tali depan dengan sisa kain yang tinggal sobekan
        a, b = V(a), V(b); beam(a, b, .15, .15, 'rope'); d = b - a
        for i in range(n):
            f = .34 + .5 * i / n + s.r.uniform(0, .1); w = s.r.uniform(.07, .2); p, q = a + d * f, a + d * (f + w); h = k * s.r.uniform(.6, 1.6); m = (p + q) / 2
            mesh([p, q, q + V((.3, -h * .45, 0)), m + V((.5, -h * .62, .2)), m + V((.6, -h, .5)), p + V((.3, -h * .55, .1))], [(0, 1, 2, 3), (0, 3, 4, 5)], 'navy', False, .1)
    def flag(s, t, y, k=1.):
        z = s.z(t); pts = [(0, 0), (0, 2.2), (2.2, 1.95), (4.6, 2.2), (3.5, 1.45), (5, .9), (3.2, .75), (3.6, .05), (1.8, .35)]
        mesh([(.0, y + b * k, z + .3 + a * k) for a, b in pts], [tuple(range(len(pts)))], 'navy', False, .12)
    def sterndeco(s, rows):
        h = s.top(1) + s.hq; z = lambda y: s.z(1) + .3 + (max(0, y - s.top(1)) * .16)
        for y, n, w, wh in rows:
            for i in range(n):
                x = (i - (n - 1) / 2) * (w + .75)
                beam((x - w / 2 - .25, y, z(y)), (x + w / 2 + .25, y, z(y)), .35, wh + .5, 'dark'); beam((x - w / 2, y, z(y) + .2), (x + w / 2, y, z(y) + .2), .35, wh, 'glow')
                beam((x, y - wh / 2, z(y) + .42), (x, y + wh / 2, z(y) + .42), .14, .14, 'dark', (0, 0, 1)); beam((x - w / 2, y, z(y) + .42), (x + w / 2, y, z(y) + .42), .14, .14, 'dark')
    def spine(s, p, q, k):   # cucur (bowsprit) = ruas tulang belakang
        p, q = V(p), V(q); d = q - p; n = max(5, round(d.length / (k * 1.5))); cyl(p - d * .12, q, k * .38, 'dark', 8, k * .2)
        for i in range(n):
            f = i / n; g = 1 - .5 * f; c = p + d * f; u = d.normalized(); beam(c, c + u * k * .85 * g, k * 1.25 * g, k * 1.25 * g, 'bone')
            up = u.cross(V((1, 0, 0))); up = up if up.y > 0 else -up; beam(c + u * k * .4 * g, c + u * k * .7 * g + up * k * 1.35 * g, k * .28, k * .4 * g, 'bone')

def lantern(c, k=1.):
    x, y, z = c
    beam((x, y - .7 * k, z), (x, y + .7 * k, z), 1.05 * k, 1.05 * k, 'glow')
    for h in (-.85, .75): beam((x, y + h * k, z), (x, y + (h + .22) * k, z), 1.4 * k, 1.4 * k, 'iron')
    for a in (-1, 1):
        for b in (-1, 1): beam((x + a * .55 * k, y - .75 * k, z + b * .55 * k), (x + a * .55 * k, y + .8 * k, z + b * .55 * k), .2 * k, .2 * k, 'iron')
    cyl((x, y + .95 * k, z), (x, y + 1.5 * k, z), .5 * k, 'iron', 6, .1)
def post(a, b, k):   # tiang lentera melengkung dari tulang
    a, b = V(a), V(b); m = (a + b) / 2 + V((0, (b - a).length * .28, 0)); beam(a, m, .4 * k, .4 * k, 'bone'); beam(m, b, .32 * k, .32 * k, 'bone'); lantern(b - V((0, 1.3 * k, 0)), k)
def skull(c, k, jaw=20, pitch=0):   # kepala haluan, menghadap -z
    ca, sa = math.cos(math.radians(pitch)), math.sin(math.radians(pitch)); c = V(c)
    f = lambda x, y, z: tuple(c + V((x, y * ca - z * sa, y * sa + z * ca)) * k)
    def ring8(w, lo, hi, z, h=.36): e = (hi - lo) * h; return [f(w, lo + e, z), f(w, hi - e, z), f(w * .6, hi, z), f(-w * .6, hi, z), f(-w, hi - e, z), f(-w, lo + e, z), f(-w * .7, lo, z), f(w * .7, lo, z)]
    R = [ring8(.74, .02, 1.35, -1.02), ring8(.98, -.1, 1.62, -.66), ring8(1.08, -.12, 1.78, .3), ring8(.98, 0, 1.6, 1.), ring8(.6, .3, 1.15, 1.45)]; vs = sum(R, [])
    mesh(vs, [(a * 8 + i, a * 8 + (i + 1) % 8, a * 8 + 8 + (i + 1) % 8, a * 8 + 8 + i) for a in range(4) for i in range(8)] + [tuple(range(8)), tuple(range(32, 40))], 'bone')
    def box(x0, x1, y0, y1, z0, z1, m): mesh([f(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], [(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)], m)
    def prism(pts, z0, z1, m): n = len(pts); mesh([f(x, y, z) for z in (z0, z1) for x, y in pts], [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m)
    box(-.6, .6, -.5, .15, -1.16, .2, 'bone')
    for q in (-1, 1):
        prism([(q * .16, .38), (q * .3, .86), (q * .72, 1.0), (q * .74, .5), (q * .5, .3)], -1.12, -.8, 'void'); prism([(q * .32, .5), (q * .36, .74), (q * .6, .8), (q * .6, .54)], -1.18, -.9, 'glow')
        beam(f(q * .1, .84, -1.12), f(q * .86, 1.2, -.98), .22 * k, .2 * k, 'bone'); beam(f(q * 1.04, .22, -.1), f(q * .66, .1, -1.06), .2 * k, .34 * k, 'bone')
    prism([(0, .36), (.13, .08), (-.13, .08)], -1.24, -1., 'void')
    for i in range(6): x = -.5 + i * .2; box(x - .085, x + .085, -.76, -.48, -1.14, -.94, 'bone')
    a = math.radians(jaw); h = (0, -.12, .35)   # rahang bawah berengsel di belakang
    def g(x, y, z): dz, dy = z - h[2], y - h[1]; return f(x, h[1] + dy * math.cos(a) + dz * math.sin(a), h[2] + dz * math.cos(a) - dy * math.sin(a))
    for q in (-1, 1): beam(g(q * .84, .3, .3), g(q * .78, -.95, .15), .2 * k, .72 * k, 'bone'); beam(g(q * .78, -.78, .42), g(q * .56, -.92, -1.05), .22 * k, .5 * k, 'bone')
    beam(g(-.66, -.93, -1.02), g(.66, -.93, -1.02), .34 * k, .52 * k, 'bone')
    for i in range(5): x = -.4 + i * .2; beam(g(x, -.8, -1.04), g(x, -.55, -1.04), .16 * k, .16 * k, 'bone', (0, 0, 1))
def crew(x, y, z, face=0, hat=False):
    q = lambda a, b, c: (x + a * math.cos(face) - c * math.sin(face), y + b, z + a * math.sin(face) + c * math.cos(face))
    for d in (-.45, .45): beam(q(d, 0, 0), q(d, 2, 0), .32, .32, 'bone'); beam(q(d * 2.4, 3.9, 0), q(d * 2.8, 2.1, -.3), .28, .28, 'bone')
    beam(q(0, 1.9, 0), q(0, 2.5, 0), 1.3, .8, 'navy'); beam(q(0, 2.6, 0), q(0, 3.9, 0), 1.35, .75, 'bone'); beam(q(-1.2, 3.85, 0), q(1.2, 3.85, 0), .3, .3, 'bone'); beam(q(0, 4.05, 0), q(0, 5, 0), .95, .95, 'bone')
    for d in (-.22, .22): beam(q(d, 4.5, -.4), q(d, 4.72, -.4), .24, .25, 'glow')
    if hat: beam(q(-1, 5.05, 0), q(1, 5.05, 0), 1.3, .3, 'navy'); beam(q(0, 5.1, 0), q(0, 5.6, 0), 1, 1, 'navy')
def wheel(y, z, k=1.):
    beam((0, y, z), (0, y + 2.4 * k, z), .6, .8, 'dark', (0, 0, 1)); c = V((0, y + 2.6 * k, z + .6)); n = 14
    for i in range(n): a, b = [c + V((math.cos(2 * math.pi * j / n), math.sin(2 * math.pi * j / n), 0)) * 1.4 * k for j in (i, i + 1)]; beam(a, b, .3, .3, 'plank', (0, 0, 1))
    for i in range(8): d = V((math.cos(i * .785 + .39), math.sin(i * .785 + .39), 0)); beam(c, c + d * 2 * k, .2, .2, 'bone', (0, 0, 1))

# ================= SLOOP: kapal lapuk dengan rahang kecil
A = Ship(seed=4, L=30, W=5, D=4.6, rail=2.2, draft=3.6, rise=2.6, hq=0, hf=0, tq=1, tf=0, inner=(.30, .36, .42, .74, .80),
         holes={1: [(5, .27, .43), (6, .30, .45), (7, .28, .38), (5, .71, .82), (4, .74, .79)], -1: [(5, .60, .72), (6, .57, .75), (7, .62, .70), (6, .22, .33), (5, .25, .31)]})
grp('A'); A.shell(); A.hold(.12, .95); A.patch(1, .60, .36, 2, 1.9); A.patch(-1, .42, .40, 3, 1.8); A.deck(A.D, .03, 1); [A.port(t, A.D + .75, .82) for t in (.52, .72)] ; A.mast(.44, 26.5, .62)
A.spine((0, A.top(0) - .2, A.z(0) + 1), (0, A.top(0) + 3.2, A.z(0) - 6.5), .75); skull((0, 4.9, A.z(0) - 1.1), 1.5, 24)
A.sterndeco([(5.2, 2, 1.5, 1.5)]); post((3, A.top(1), A.z(1)), (3.9, A.top(1) + 2.1, A.z(1) + 2.2), .8); wheel(A.D, A.z(.88), .9)
for s_ in (-1, 1): beam(A.P(.62, 1.02, s_), (s_ * 5.6, 11.4, A.z(.44) - .8), .13, .13, 'rope')
A.shroud(.44, 21.5, .045); A.flag(.44, 24.2, .75)
grp('As'); A.sail(A.z(.44), 23, 12.5, 11, 12.6, 1.9, True); A.stay((0, 24, A.z(.44) - .4), (0, A.top(0) + 3, A.z(0) - 6), 2, 2.4)
grp('Ac'); crew(-1.6, A.D, A.z(.87)); crew(1.4, A.D, A.z(.24), .4)

# ================= BRIGANTINE: rusuk raksasa mulai mencengkeram lambung
C = Ship(seed=11, L=48, W=7.5, D=6.2, rail=2.6, draft=5, rise=3.4, hq=3.6, hf=0, tq=.74, tf=0, inner=(.52, .58, .64),
         holes={1: [(4, .50, .62), (5, .52, .68), (6, .55, .64), (7, .56, .61)], -1: [(4, .54, .66), (5, .50, .63), (6, .53, .59)]})
grp('C'); C.shell(); C.hold(.12, .97); C.patch(1, .80, .42, 3, 2.6); C.patch(-1, .78, .30, 2, 2.6); C.deck(C.D, .03, .74); C.deck(C.top(.87) + C.hq - 2.4, .74, 1); C.bulkhead(.74, C.D, C.top(.74) + C.hq - 2)
for t_ in (.40, .53, .66): C.port(t_, C.D + .6, .95)
for t_, h_ in ((.12, 2.6), (.19, 3.0), (.26, 3.2), (.33, 2.8)):
    for s_ in (-1, 1): C.rib(t_, s_, .1, 1.04, .45, .85, 'bone', h_)
C.mast(.30, 38, .85); C.mast(.62, 34, .8); C.nest(.30, 28.6, 1.7)
C.spine((0, C.top(0) - .4, C.z(0) + 1.5), (0, C.top(0) + 5, C.z(0) - 9.5), 1.05); skull((0, 6.6, C.z(0) - 1.7), 2.5, 28)
C.sterndeco([(8.6, 3, 2, 2.2)])
for s_ in (-1, 1): post((s_ * 5, C.top(1) + C.hq, C.z(1) + .5), (s_ * 6, C.top(1) + C.hq + 3, C.z(1) + 3), 1.05)
wheel(C.top(.87) + C.hq - 2.4, C.z(.88)); C.shroud(.30, 27, .035); C.shroud(.62, 26, .035); C.flag(.30, 35.4, 1); C.flag(.62, 31.6, .8)
grp('Cs'); C.sail(C.z(.30), 27.4, 13.2, 15, 17, 2.4, True); C.sail(C.z(.30), 35, 5.6, 10, 12.5, 1.2, tear=.5, holes=2)
C.sail(C.z(.62), 29.5, 13, 13.5, 15.5, 2.2, tear=.5, holes=7, tilt=5); C.stay((0, 29, C.z(.30) - .5), (0, C.top(0) + 4.8, C.z(0) - 9), 2, 3.4)
grp('Cc'); crew(-1.8, C.top(.87) + C.hq - 2.4, C.z(.87), 0, True); crew(2.4, C.D, C.z(.46), .5); crew(-2.6, C.D, C.z(.56), -.6); crew(.0, 28.9, C.z(.30) - .9)

# ================= GALLEON: kapal di dalam rangka, inti kabut menyala di rongga dada
G = Ship(seed=23, L=68, W=10, D=9, rail=2.8, draft=7, rise=4, hq=7, hf=3.2, tq=.70, tf=.17, inner=(.70, .745, .79),
         holes={1: [(4, .29, .46), (5, .22, .54), (6, .25, .49), (7, .21, .52), (8, .33, .42), (4, .70, .78), (5, .67, .80), (6, .72, .76)], -1: [(4, .25, .48), (5, .28, .53), (6, .21, .50), (7, .27, .47), (8, .30, .41), (5, .74, .84), (4, .77, .82)]})
grp('G'); G.shell(); G.hold(.12, .97); G.patch(1, .90, .34, 3, 3); G.patch(-1, .63, .30, 3, 3); G.patch(1, .60, .22, 2, 2.6); G.deck(G.D, .14, .70); G.deck(G.top(.1) + 1, .02, .17); G.deck(G.top(.85) + G.hq - 2.5, .70, 1); G.bulkhead(.70, G.D, G.top(.70) + G.hq - 2.2); G.bulkhead(.17, G.D, G.top(.17) + 1)
for t_ in (.565, .64, .715, .79, .865): G.port(t_, G.D - 2.6, 1.05)
for i_, t_ in enumerate((.09, .15, .21, .27, .33, .39, .45, .51)):
    for s_ in (-1, 1): G.rib(t_, s_, .06, 1.03, .55, 1.05, 'bone', (3.6, 4.2, 4.6, 4.8, 4.6, 4.2, 3.6, 2.8)[i_])
for i_ in range(11): z_ = G.z(.22 + i_ * .033); beam((0, .9, z_), (0, .9, z_ + 1.5), 1.9, 1.7, 'bone')   # tulang belakang di dalam lambung
def shard(c, h, r, lean=(0, 0)): x, y, z = c; lathe((x - lean[0], y - h, z - lean[1]), (x + lean[0], y + h, z + lean[1]), [(0, .05), (h * .75, r), (h * 1.3, r * .9), (2 * h, .05)], 'glow', 6)
for q_ in (-1, 1):   # inti kabut: gugusan kristal menyala di rongga dada
    for t_, y_, h_, r_, l_ in ((.385, 2.6, 4.2, 1.9, 0), (.345, 1.2, 2.7, 1.2, -1.1), (.428, 1.3, 2.9, 1.25, 1.2), (.305, .2, 1.6, .8, -.9), (.47, .3, 1.8, .85, 1)): shard((q_ * 2.4, y_ + 2.6, G.z(t_)), h_, r_, (q_ * .5, l_))
G.mast(.24, 50, 1.15); G.mast(.52, 55, 1.25); G.mast(.82, 33, .95, G.top(.85) + G.hq - 2.5, True); G.nest(.52, 41, 2.2)
G.spine((0, G.top(0) + 1.4, G.z(0) + 2), (0, G.top(0) + 9.5, G.z(0) - 13), 1.5); skull((0, 8.6, G.z(0) - 2.6), 4.1, 36); lantern((0, 5.6, G.z(0) - 4.6), 1.5)
G.sterndeco([(9.5, 4, 2.1, 2.6), (15.2, 3, 2.4, 3.0)])
for x_ in (-7, 0, 7): post((x_, G.top(1) + G.hq, G.z(1) + 1), (x_ * 1.12, G.top(1) + G.hq + (5 if x_ == 0 else 3.4), G.z(1) + 4), 1.5 if x_ == 0 else 1.2)
wheel(G.top(.85) + G.hq - 2.5, G.z(.89), 1.15); G.shroud(.24, 36, .028); G.shroud(.52, 40, .028); G.flag(.52, 51.6, 1.4); G.flag(.24, 47, 1.1)
beam((-6.5, 30, G.z(.82) - .8), (5.5, 24.5, G.z(.82) - .8), .6, .6, 'dark')
grp('Gs'); G.sail(G.z(.24), 35, 15.5, 19, 22, 2.8, True); G.sail(G.z(.24), 46.5, 9, 13.5, 17, 1.8, tear=.45, holes=3)
G.sail(G.z(.52), 39.6, 17.5, 21, 24, 3.2, tear=.42, holes=7); G.sail(G.z(.52), 51, 8.6, 14, 18, 1.8, tear=.45, holes=3)
G.stay((0, 37, G.z(.24) - .6), (0, G.top(0) + 9, G.z(0) - 12), 3, 4.4)
grp('Gc'); qy_ = G.top(.85) + G.hq - 2.5; crew(-2.2, qy_, G.z(.885), 0, True); crew(4, G.D, G.z(.42), .6); crew(-4, G.D, G.z(.36), -.5); crew(3, G.D, G.z(.6), .4); crew(0, 41.4, G.z(.52) - 1.2); crew(3.5, qy_, G.z(.75), .3)
grp('man'); man(0, 0)

SH = dict(A=A, C=C, G=G); pts = {'sea0': (0, 0, 0)}
for n_, q_ in SH.items(): pts.update({n_ + 'bow': (0, 0, q_.z(0)), n_ + 'stern': (0, 0, q_.z(1)), n_ + 'keel': (0, -q_.draft, 0), n_ + 'L': (-q_.W, 0, 0), n_ + 'R': (q_.W, 0, 0)})
pts.update(Askull=(1.6, 5.8, A.z(0) - 1.5), Ahole=(4.4, 2.9, A.z(.36)), Agun=(7, A.D + .75, A.z(.52)), Asail=(-4.6, 19.5, A.z(.44) - 2), Alamp=(3.9, A.top(1) + 1.2, A.z(1) + 2.2),
           Cskull=(2.7, 8, C.z(0) - 2), Crib=(8, 2.5, C.z(.33)), Cgun=(10, C.D + .6, C.z(.66)), Cspine=(0, C.top(0) + 3.6, C.z(0) - 6.6), Clamp=(6, C.top(1) + C.hq + 2, C.z(1) + 3), Cq=(6.6, C.top(.85) + C.hq * .5, C.z(.85)), Csail=(5.5, 21, C.z(.62) - 2), Chole=(7.2, 3.2, C.z(.58)),
           Gskull=(4.3, 11, G.z(0) - 3), Gcore=(4, 5.2, G.z(.385)), Grib=(9.4, G.top(.33) + 3, G.z(.33) - 1), Ggun=(13, G.D - 2.6, G.z(.715)), Gmast=(0, 34, G.z(.82)), Glamp=(0, G.top(1) + G.hq + 4, G.z(1) + 4), Gwin=(3, 15.2, G.z(1) + 1.4), Gspine=(0, G.top(0) + 6.6, G.z(0) - 8), Gcab=(8.5, G.top(.85) + 4, G.z(.85)))
studio(pts); sc.view_layers[0].freestyle_settings.linesets[0].linestyle.thickness = 1.8
v = {}
for n_, q_, h_ in (('A', A, 28), ('C', C, 40), ('G', G, 57)):
    f_ = [n_, n_ + 's', n_ + 'c']; L_ = q_.L; m_ = (h_ - q_.draft) / 2; span = L_ * 1.62; hh = h_ + q_.draft + 3; zc = -L_ * .06
    v[n_ + '_side'] = (f_, (300, m_, zc), (0, m_, zc), (1500, round(1500 * hh / span)), span)
    fw = max(hh, 1) ; v[n_ + '_front'] = (f_, (0, m_, -300), (0, m_, 0), (900, 1200), hh); v[n_ + '_rear'] = (f_, (0, m_, 300), (0, m_, 0), (900, 1200), hh)
    k_ = L_ / 48
    v[n_ + '_hero'] = (f_, ((66, 50)[n_ != 'G'] * k_, 17 * k_, (-54, -70)[n_ != 'G'] * k_), (0, (h_ / 2 - 3), -5 * k_), (1700, 1500), None, 36)
    v[n_ + '_back'] = (f_, (48 * k_, 26 * k_, 66 * k_), (0, (h_ / 2 - 3), 0), (1500, 1300), None, 34)
    v[n_ + '_bow'] = ([n_, n_ + 'c'], (17 * k_, 12 * k_, -48 * k_), (0, 6.5 * k_, -19 * k_), (1300, 950), None, 48)
v['man'] = (['man'], (300, 2.5, 0), (0, 2.5, 0), (120, 180), 6)
run(v)
