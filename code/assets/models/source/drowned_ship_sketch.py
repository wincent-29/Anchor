# Sketsa kapal faksi Drowned d1-d4 (tingkat = jumlah tiang). Blok kasar, bukan aset final. Ukuran sama dengan kapal Skeleton (SPEC).
#   blender --background --python drowned_ship_sketch.py -- <folder render> [nama tampak ...]
# Tema: kapal karam yang naik lagi dari dasar laut. Tiap tingkat mengikuti tokoh Drowned setingkat (rumput laut -> teritip -> ikan laut dalam -> karang & cangkang).
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from enemy_ship_sketch_kit import *
COL.update(wood=(.115, .15, .135), plank=(.23, .235, .17), dark=(.05, .065, .06), sail=(.27, .34, .235), algae=(.11, .19, .10), moss=(.085, .16, .06), kelp=(.075, .15, .03), kelpl=(.16, .24, .05), barn=(.62, .57, .46),
           coral=(.52, .17, .12), corall=(.66, .33, .20), shell=(.36, .115, .085), rust=(.30, .14, .07), skin=(.19, .32, .36), abyss=(.05, .115, .155), abyssl=(.12, .20, .28), tooth=(.75, .70, .55), shirt=(.55, .53, .45))
UP = V((0, 1, 0))
class Drown(Ship):
    flagc = 'algae'
    # ---- kain: tepi bawah bergelombang seperti selaput sirip, bagian bawahnya hijau lumut
    def ragged(s, n, tear, a, b, c):
        out = []; per = 4; amp = [s.r.uniform(.7, 1.5) for _ in range(n // per + 2)]; low = [s.r.uniform(0, .5) for _ in range(n // per + 2)]
        for i in range(n + 1): q = i // per; out.append(1 - tear * (low[q] * .8 + amp[q] * (1 - math.sin(math.pi * (i % per) / per) ** .7) * .6))
        return out
    def sew(s, vs, tri, ny):
        a = {}; ph = s.r.uniform(0, 6)
        for (i, j, k), f in tri.items(): a.setdefault('algae' if j / ny > .70 + .10 * math.sin(i * .9 + ph) + .05 * math.sin(i * 2.3) else 'sail', []).append(f)
        for m, F in a.items():
            use = sorted({v for f in F for v in f}); ix = {v: q for q, v in enumerate(use)}; mesh([vs[v] for v in use], [tuple(ix[v] for v in f) for f in F], m, True, .1)
    def square(s, t, y, h, w0, w1, belly, yaw=38, kelp=2, **k):
        super().square(t, y, h, w0, w1, belly, yaw, **k); c, n = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); e = w0 / 2 + .5
        for i in range(kelp):
            u = (-1, 1, -.45, .5)[i] * e * s.r.uniform(.86, 1.); s.strand((u * c + 1.1 * n, y + .1, s.z(t) + u * n - 1.1 * c), h * s.r.uniform(.42, .72), .42 + h * .018)
    def emblem(s, patch):   # lambang d4: jangkar bermahkota karang
        R = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; pol = lambda a, r_: (r_ * math.cos(a), r_ * math.sin(a) - .05)
        patch(R(-.09, -.95, .09, .62), .5, 'barn', 3); patch(R(-.42, .36, .42, .52), .56, 'barn', 3)
        for g in range(8): a = math.pi * (1.08 + .84 * g / 8); b = a + math.pi * .84 / 8 * 1.03; patch([pol(a, .74), pol(b, .74), pol(b, .95), pol(a, .95)], .56, 'barn', 2)
        for d in (-1, 1): patch([(d * .98, .02), (d * .60, -.22), (d * 1.02, -.42)], .6, 'barn', 3)
        for x, h in ((-.34, .30), (0, .42), (.34, .30)): patch([(x * .7 - .06, .62), (x * .7 + .06, .62), (x + .05, .66 + h), (x - .05, .66 + h)], .56, 'coral', 2)
    # ---- tumbuhan & hewan laut
    def N(s, t, b, side):
        p = V(s.P(t, b, side)); n = (V(s.P(min(t + .01, 1), b, side)) - p).cross(V(s.P(t, min(b + .03, 1.), side)) - V(s.P(t, min(b + .03, 1.) - .06, side))).normalized(); return n if n.x * side > 0 else -n
    def strand(s, p, l, w, m=None):   # helai rumput laut menggantung bebas
        p = V(p); n = max(4, int(l / 1.1)); ph = s.r.uniform(0, 6); a = s.r.uniform(-.5, .5); d = V((math.sin(a), 0, math.cos(a))); vs = []
        for i in range(n + 1):
            f = i / n; c = p + V((0, -l * f, 0)) + d * math.sin(ph + f * 5) * .28 * min(1, f * 4) * w; k = w * (.55 + .45 * math.sin(math.pi * min(1, f * 1.3 + .12))) * (1 - f ** 3 * .95) * .5; vs += [c - d * k, c + d * k]
        mesh(vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], m or s.r.choice(('kelp', 'kelpl')), False, .12)
    def drape(s, t, side, b0, w, b1=1.01, m=None):   # helai rumput laut menempel di lambung dari pagar ke bawah
        n = 9; ph = s.r.uniform(0, 6); vs = []
        for i in range(n + 1):
            f = i / n; b = b1 + (b0 - b1) * f; k = w / s.L * .5 * (1 - f ** 2.5 * .92); c = t + math.sin(ph + f * 5) * .22 * w / s.L; vs += [s.P(c - k, b, side, .5 - .15 * f), s.P(c + k, b, side, .5 - .15 * f)]
        mesh(vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], m or s.r.choice(('kelp', 'kelpl')), False, .15)
    def slime(s, y0, amp):   # lumut di garis air, tepi atasnya tidak rata
        for side in (-1, 1):
            n = 60; ph = s.r.uniform(0, 6); vs = []
            for i in range(n + 1):
                t = .004 + .985 * i / n; y = max(s.keel(t) + .25, y0 + amp * (.5 * math.sin(i * .55 + ph) + .35 * math.sin(i * 1.37) + .25 * (i % 2))); b1 = clamp(s.b(t, y)); vs += [s.P(t, b1 * q, side, .42) for q in (.0, .35, .7, 1)]
            mesh(vs, [(i * 4 + j, i * 4 + 4 + j, i * 4 + 5 + j, i * 4 + 1 + j) for i in range(n) for j in range(3)], 'moss', True)
    def barnacle(s, p, n, r):
        p, n = V(p), V(n); h = r * s.r.uniform(.9, 1.25); lathe(p - n * .25, p + n * h, [(0, r), (h * .7 + .25, r * .68), (h + .25, r * .5)], 'barn', 7); lathe(p + n * (h - .02), p + n * (h + .05), [(0, r * .32), (.05, r * .32)], 'void', 6)
    def cluster(s, t, b, side, n, sx, sy, r):   # gerombol teritip: yang besar di tengah
        put = []
        for d in sorted(s.r.random() ** .5 for _ in range(n * 30)):
            if len(put) >= n: break
            a = s.r.uniform(0, 6.283); x, y = d * math.cos(a) * sx, d * math.sin(a) * sy; q = r * (1.1 - .75 * d) * s.r.uniform(.75, 1.15)
            if all((x - u) ** 2 + (y - v) ** 2 > ((q + w) * .80) ** 2 for u, v, w in put): put.append((x, y, q))
        for x, y, q in put:
            t_ = t + x / s.L; b_ = b + y / (s.top(t) - s.keel(t))
            if 0 < t_ < 1 and .04 < b_ < .99: s.barnacle(s.P(t_, b_, side), s.N(t_, b_, side), q)
    def branch(s, p, d, l, w, m, dep=2):   # karang bercabang
        p, d = V(p), V(d).normalized(); q = p + d * l; cyl(p, q, w, m, 6, w * .72)
        if dep:
            ax = d.cross(V((s.r.uniform(-1, 1), .15, s.r.uniform(-1, 1)))).normalized()
            for g in (-1, 1): s.branch(p + d * l * (.94 if g > 0 else .62), d + ax * g * s.r.uniform(.45, .75) + UP * .18, l * s.r.uniform(.58, .76), w * .7, m, dep - 1)
    def net(s, t0, t1, side, b0, sag=.0, n=9):   # jaring ikan tersampir di pagar
        P = lambda u, v: V(s.P(t0 + (t1 - t0) * u, 1.0 - v * (1. - b0) * (1 - sag * abs(2 * u - 1) ** 1.5), side, .42)); m = max(4, round(n * .8))
        for i in range(n):
            for j in range(m):
                a, b = i / n, (i + 1) / n; c, d = j / m, (j + 1) / m; beam(P(a, c), P(b, d), .13, .13, 'rope'); beam(P(b, c), P(a, d), .13, .13, 'rope')
        for i in range(n): beam(P(i / n, 1), P((i + 1) / n, 1), .22, .22, 'rope')
        for i in range(0, n + 1, 3): q = P(i / n, 1); lathe(q - UP * .55, q + UP * .55, [(0, .2), (.3, .5), (.8, .5), (1.1, .2)], 'corall', 8)
    def anchor(s, c, k, side=1):   # jangkar berkarat tergantung di sisi haluan, bidangnya sejajar lambung
        c = V(c); a = V((0, 0, 1)); q = lambda z, y, x=0: c + a * z * k + UP * y * k + V((side * x * k, 0, 0)); beam(q(0, 1.9), q(0, -1.9), .42 * k, .42 * k, 'rust'); beam(q(-1.15, 1.25), q(1.15, 1.25), .4 * k, .4 * k, 'dark')
        A = [q(1.75 * math.sin(g), -.35 - 1.55 * math.cos(g)) for g in [-1.25 + 2.5 * i / 8 for i in range(9)]]
        for u, v in zip(A, A[1:]): beam(u, v, .42 * k, .42 * k, 'rust')
        for g, u in ((-1, A[0]), (1, A[-1])): mesh([u + V((side * .1, 0, 0)) + V((0, y * k, g * z * k)) for y, z in ((.75, -.05), (-.35, .55), (-.5, -.6))], [(0, 1, 2)], 'rust', False, .3 * k)
        for i in range(8): u, v = [q(.42 * math.cos(g), 2.3 + .42 * math.sin(g)) for g in (i * .785, i * .785 + .8)]; beam(u, v, .16 * k, .16 * k, 'rust')
        return q(0, 2.7)
    # ---- buritan & layar sirip
    def sternlines(s): return [y for y in super().sternlines() if not s.win[0] - .7 < y < s.win[1] + .5]   # lis tidak memotong jendela
    def bigwin(s, y0, y1, frac, nx):   # SATU jendela besar melengkung
        ny = 2; w = lambda y: s.sw(y) * frac; at = lambda u, v, o: s.S(u * w(y0 + (y1 - y0) * v), y0 + (y1 - y0) * v * (1 - .16 * u * u), o); M = 12
        mesh([at(2 * i / M - 1, j / 4, .25) for i in range(M + 1) for j in range(5)], [(i * 5 + j, i * 5 + 5 + j, i * 5 + 6 + j, i * 5 + 1 + j) for i in range(M) for j in range(4)], 'glow', True)
        for j, t in ((0, .5), (1, .2), (ny, .5)):
            for i in range(M): beam(at(2 * i / M - 1, j / ny, .4), at(2 * (i + 1) / M - 1, j / ny, .4), t, t, 'dark')
        for i in range(nx + 1): u = 2 * i / nx - 1; beam(at(u, 0, .4), at(u, 1, .4), .5 if i in (0, nx) else .2, .5 if i in (0, nx) else .2, 'dark')
    def fan(s, o, a0, a1, ls, belly, m='sail'):   # layar sirip: jari-jari kayu menjari dari pangkal tiang, selaput di antaranya. sudut dari tegak ke belakang
        o = V(o); n = len(ls) - 1; per = 4; NX = n * per; NY = 12; r = s.r
        def F(i, j):
            u = i / NX; g = min(int(u * n), n - 1); f = u * n - g; L = ls[g] + (ls[g + 1] - ls[g]) * f; a = math.radians(a0 + (a1 - a0) * u); L *= 1 - .20 * math.sin(math.pi * f) ** .8; v = .06 + .94 * j / NY
            return o + V((belly * math.sin(math.pi * u) * math.sin(math.pi * min(1, v * .85)), math.cos(a) * L * v, math.sin(a) * L * v))
        s.cloth(F, NX, NY, 2)
        for g in range(n + 1):
            pts = [V(F(g * per, j)) for j in range(0, NY + 1, 3)]; pts.append(pts[-1] + (pts[-1] - pts[-2]).normalized() * ls[g] * .07)
            for k, (p, q) in enumerate(zip(pts, pts[1:])): cyl(p, q + (q - p) * .02, .42 * (1 - k * .15), 'dark', 7, .42 * (.85 - k * .15))

def dcrew(x, y, z, face=0, t=1):   # awak patung Drowned: kulit biru, rambut rumput laut
    q = lambda a, b, c: (x + a * math.cos(face) - c * math.sin(face), y + b, z + a * math.sin(face) + c * math.cos(face)); sk, sh = ('abyss', 'algae') if t == 3 else ('skin', 'shirt' if t == 1 else 'plank')
    for d in (-.5, .5): beam(q(d, 0, 0), q(d, 2, 0), .9, .9, 'dark'); beam(q(d * 3, 3.9, 0), q(d * 3, 2., -.2), .85, .85, sk)
    beam(q(0, 2, 0), q(0, 3.95, 0), 1.95, 1., sh); beam(q(0, 4., 0), q(0, 5.1, 0), 1.15, 1.15, sk); beam(q(0, 4.95, .05), q(0, 5.3, .05), 1.3, 1.3, 'kelp'); beam(q(0, 4., .62), q(0, 5., .62), 1.2, .16, 'kelp')
    for d in (-.27, .27): beam(q(d, 4.5, -.6), q(d, 4.72, -.6), .24, .1, 'glow')

def ellip(c, R, th0, th1, m, tilt=0, nth=9, nph=16):   # setengah kepala: th = sudut dari atas (0) ke bawah (180), ph = depan (-z) memutar ke belakang
    c = V(c); vs = []; ca, sa = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    for i in range(nth + 1):
        a = math.radians(th0 + (th1 - th0) * i / nth)
        for j in range(nph):
            p = 2 * math.pi * j / nph; x, y, z = R[0] * math.sin(a) * math.sin(p), R[1] * math.cos(a), -R[2] * math.sin(a) * math.cos(p); vs.append(c + V((x, y * ca + z * sa, z * ca - y * sa)))
    fs = [(i * nph + j, i * nph + (j + 1) % nph, (i + 1) * nph + (j + 1) % nph, (i + 1) * nph + j) for i in range(nth) for j in range(nph)]; mesh(vs, fs, m, False)
    return lambda th, ph, k=1.: c + V((lambda x, y, z: (x, y * ca + z * sa, z * ca - y * sa))(R[0] * k * math.sin(math.radians(th)) * math.sin(math.radians(ph)), R[1] * k * math.cos(math.radians(th)), -R[2] * k * math.sin(math.radians(th)) * math.cos(math.radians(ph))))
def spike(p, q, r, m, n=6): cyl(p, q, r, m, n, .03)
def angler(s, y, k):   # kepala ikan laut dalam: separuh belakang terbenam di haluan, rahang bawah maju
    c = s.stem(y, -.35 * k); g = ellip(c, (1.12 * k, 1.05 * k, 1.5 * k), 0, 92, 'abyss', 14); j = ellip(c + V((0, -.40 * k, -.10 * k)), (1.14 * k, .78 * k, 1.55 * k), 98, 180, 'abyss', -12)
    ellip(c + V((0, -.12 * k, .1 * k)), (.98 * k, .60 * k, 1.28 * k), 0, 180, 'void')
    for i in range(-5, 6):   # gigi panjang, tidak seragam
        ph = i * 15; h = (.62, .40)[i % 2] * k * (1.15 - abs(i) * .07); a = V(j(98, ph, .95)); spike(a - UP * .06 * k, a + V((0, h, -.05 * k)), .10 * k, 'tooth')
        if i < 5: a = V(g(92, ph + 7.5, .95)); spike(a + UP * .06 * k, a - V((0, h * .72, .05 * k)), .085 * k, 'tooth')
    for d in (-1, 1):
        e = V(g(56, d * 48, .98)); n = (e - c).normalized(); lathe(e - n * .1 * k, e + n * .12 * k, [(0, .34 * k), (.22 * k, .27 * k)], 'dark', 10); lathe(e + n * .10 * k, e + n * .2 * k, [(0, .2 * k), (.1 * k, .15 * k)], 'glow', 10)
        root = V(s.P(.022, .60, d, .1)); N_ = s.N(.05, .60, d); D = [(V((d * .35, u, 1.)).normalized() + N_ * .5).normalized() * l * k * 1.45 for u, l in ((.75, 1.15), (.45, .95), (.15, 1.45), (-.15, 1.), (-.45, 1.2))]   # sirip dada mekar dari kulit haluan
        for w in D[::2]: spike(root, root + w * 1.08, .13 * k, 'abyssl')
        mesh([root] + [root + w for w in D], [(0, i, i + 1) for i in range(1, 5)], 'abyssl', False, .14)
    a = V(g(20, 0, .97)); P = [a, a + V((0, .55, -.55)) * k, a + V((0, .75, -1.35)) * k, a + V((0, .5, -2.1)) * k, a + V((0, .02, -2.5)) * k]   # umpan = satu-satunya lentera
    for i, (p, q) in enumerate(zip(P, P[1:])): cyl(p, q + (q - p) * .04, (.17 - .025 * i) * k, 'abyssl', 7, (.145 - .025 * i) * k)
    o = P[-1] - UP * .34 * k; lathe(o + UP * .45 * k, o - UP * .5 * k, [(0, .10 * k), (.2 * k, .22 * k), (.5 * k, .36 * k), (.75 * k, .24 * k), (.95 * k, .05 * k)], 'glow', 10); lathe(o + UP * .5 * k, o + UP * .24 * k, [(0, .1 * k), (.26 * k, .27 * k)], 'dark', 8)
    return o, c
def sawram(s, y, l, k):   # tanduk hiu gergaji dari linggi, dijepit capit karang (seperti pedang Tide Warden)
    a = s.stem(y, -2.2); d = V((0, .13, -1)).normalized(); u = V((0, 1, .13)).normalized(); q = lambda f, h: a + d * f + u * h; h0, h1 = 1.25 * k, .72 * k
    o = [q(0, -h0), q(l * .95, -h1), q(l, -h1 * .4), q(l, h1 * .4), q(l * .95, h1), q(0, h0)]; mesh(o, [tuple(range(6))], 'barn', False, .95 * k); beam(q(3.5, 0), q(l * .88, 0), 1.08 * k, .28 * k, 'dark', u)
    n = 9
    for i in range(n):
        f = 4.6 + (l - 6.) * i / (n - 1); h = h0 + (h1 - h0) * f / l
        for g in (-1, 1): p = q(f, g * h * .9); spike(p, p + u * g * (1.75 - i * .07) * k + d * .55 * k, .40 * k, 'tooth', 4)
    for i in range(4): c = q(l * (.36 + .15 * i), 0); lathe(c - V((.62 * k, 0, 0)), c + V((.62 * k, 0, 0)), [(0, .3 * k), (1.24 * k, .3 * k)], 'glow', 4)
    for g in (-1, 1):   # capit penjepit atas & bawah
        P = [q(1.4, g * 1.1 * k), q(2.6, g * 2.3 * k), q(4.2, g * 3.1 * k), q(6., g * 3.0 * k), q(7.4, g * 2.2 * k)]
        for i, (p, e) in enumerate(zip(P, P[1:])): beam(p, e + (e - p) * .06, (1.7 - .3 * i) * k, (1.35 - .27 * i) * k, 'shell', u)
        spike(P[2], P[2] + u * g * 1.3 * k - d * .4 * k, .35 * k, 'corall'); spike(P[-1], P[-1] + d * 1.2 * k - u * g * .7 * k, .32 * k, 'shell')
    return q(l * .6, 0)
def plates(s, side, T, b0, k):   # lempeng cangkang kepiting menindih seperti genting di bahu haluan, berduri
    for i, (t0, t1) in reversed(list(enumerate(zip(T, T[1:])))):
        o = .9 - .12 * i; n, m = 6, 9; lo = b0 + .055 * i
        def at(u, v, x=0): v_ = lo + (1.02 - lo) * v; return s.P(t0 + (t1 - t0) * 1.2 * u + .022 * math.sin(math.pi * v), v_ - .07 * math.sin(math.pi * u) * (1 - v), side, o + x + 1.05 * k * math.sin(math.pi * v) ** .6 * (.25 + .75 * u) - .5 * (1 - u))
        mesh([at(a / n, b / m) for a in range(n + 1) for b in range(m + 1)], [(a * (m + 1) + b, (a + 1) * (m + 1) + b, (a + 1) * (m + 1) + b + 1, a * (m + 1) + b + 1) for a in range(n) for b in range(m)], 'shell', True, .5)
        for b in range(m): beam(at(1, b / m, .15), at(1, (b + 1) / m, .15), .6, .75, 'corall')
        for v, l in ((.30, 2.6), (.58, 3.8), (.86, 3.2)): p = V(at(.66, v, -.2)); nn = s.N(t0 + (t1 - t0) * .7, lo + (1 - lo) * v, side); spike(p, p + nn * l * k + V((0, .9, 1.1)) * k, .72 * k, 'corall')
def slab_fin(s, T, h, side=0):   # sirip punggung di atas pagar buritan (dua sisi)
    for sd in (-1, 1):
        R = [V(s.C(t, 1, sd)) for t in T]; tips = [r + V((sd * .5, h_, h_ * .55)) for r, h_ in zip(R, h)]
        for r, q in zip(R, tips): spike(r - UP * .3, r + (q - r) * 1.12, .30, 'abyssl')
        for i in range(len(T) - 1): mid = (tips[i] + tips[i + 1]) / 2 * .62 + (R[i] + R[i + 1]) / 2 * .38; mesh([R[i], R[i + 1], tips[i + 1], mid, tips[i]], [(0, 1, 2, 3, 4)], 'abyss', False, .12)

# ================= d1 SLOOP (Drowned: kelasi berambut rumput laut, bersenjata jangkar)
A = Drown(**SPEC['A'], win=(5.35, 7.75), aura=False, inner=(.60, .64), holes={1: [(7, .60, .68), (8, .58, .66)], -1: [(7, .26, .36), (8, .28, .39)]}); z = A.z(.42)
grp('A'); A.shell(); A.slime(1., .8); A.deck(A.D, .05, 1); [A.port(t, A.D + .55, .78) for t in (.50, .69)]; A.mast(.42, 29, .62); A.patch(1, .40, .50, 2, 1.8)
A.bowsprit(8.5, 3.4, .75); A.beak(.62); A.bigwin(5.35, 7.75, .60, 4); sternlamp(A, .75); wheel(A.D, A.z(.88), .9); A.shroud(.42, 20, .04)
p_ = A.P(.17, .52, 1, .75); e_ = A.anchor(p_, .92); beam(e_, A.P(.17, 1.01, 1, .3), .2, .2, 'rope')
for t_, b_, w_ in ((.27, .60, 1.), (.315, .45, 1.3), (.35, .66, .9), (.59, .70, .9), (.79, .55, 1.2), (.83, .68, .9)): A.drape(t_, 1, b_, w_); A.drape(1.06 - t_, -1, b_, w_)
A.cluster(.73, .42, 1, 7, 1.6, .9, .36); A.cluster(.30, .40, -1, 7, 1.6, .9, .36)
for f_, l_ in ((.25, 2.6), (.42, 1.8)): A.strand(A.nose + (A.tip - A.nose) * f_, l_, .7)
grp('As'); A.flag(.42, 26.6, .7); A.square(.42, 26, 5.2, 7.5, 10, 1.3, tear=.25, holes=1); A.square(.42, 20, 9.6, 10.5, 12.5, 2.2, kelp=3); A.side((0, 18.6, z + .8), (0, A.D + 5.4, z + .8), (1.2, 23.6, z + 8.6), (2.2, A.D + 6.6, z + 13.6), 1.7, spar=True, holes=1); jibs(A, .42, (22,), .22, 2.2)
grp('Ac'); dcrew(-1.2, A.D, A.z(.83)); dcrew(1.6, A.D, A.z(.22), .4)

# ================= d2 BRIGANTINE (Barnacled: bahu kanan bongkah teritip, jenggot rumput laut)
C = Drown(**SPEC['C'], win=(9.2, 12.5), aura=False, inner=(.50, .54), holes={1: [(6, .49, .55), (7, .47, .58)], -1: [(7, .52, .62), (8, .50, .58)]}); z = C.z(.62)
grp('C'); C.shell(); C.slime(1.3, 1.); C.deck(C.D, .05, .74); QC = C.top(.80) + .5; C.deck(QC, .74, 1); C.bulkhead(.74, C.D, QC); [C.port(t, C.D + .5, .9) for t in (.42, .545, .67)]
C.mast(.30, 39, .82); C.mast(.62, 40, .82); C.nest(.62, 28.5, 1.5); C.bowsprit(13, 5.4, 1.); C.beak(.92); C.bigwin(9.2, 12.5, .66, 5); sternlamp(C, 1.); wheel(QC, C.z(.88)); C.patch(-1, .30, .56, 2, 2.4)
C.shroud(.30, 27, .03); C.shroud(.62, 28, .03)
C.cluster(.205, .66, 1, 46, 5.2, 3.1, 1.25); C.cluster(.33, .36, 1, 12, 3, 1.3, .6); C.cluster(.70, .34, 1, 12, 3, 1.2, .6); C.cluster(.12, .40, -1, 10, 2.4, 1.3, .6); C.cluster(.60, .36, -1, 14, 3.4, 1.3, .65)
C.net(.76, .95, 1, .52, .25, 10); C.net(.34, .47, -1, .5, .25, 9)
for i_ in range(9):   # jenggot rumput laut di bawah gelungan haluan
    f_ = i_ / 8; o_ = V(C.nose2) + (V((0, C.nose.y - .6, C.nose.z)) - V(C.nose2)) * f_; C.strand(o_ + V((((i_ % 3) - 1) * .7, 0, -.4)), 6.4 - 1.2 * abs(i_ - 3) * .6, 1.1)
for t_, b_, w_ in ((.335, .55, 1.3), (.37, .70, 1.1), (.605, .60, 1.3), (.72, .62, 1.2)): C.drape(t_, 1, b_, w_)
for t_, b_, w_ in ((.14, .55, 1.4), (.20, .68, 1.1), (.25, .5, 1.4), (.74, .55, 1.4), (.80, .68, 1.1)): C.drape(t_, -1, b_, w_)
grp('Cs'); C.flag(.62, 37, .95); C.flag(.30, 36.2, .8); C.square(.30, 35.4, 7, 9.5, 12.5, 1.6, tear=.24); C.square(.30, 27.4, 12, 13, 15.5, 2.6, kelp=4); C.square(.62, 36.4, 7, 9.5, 12, 1.6, tear=.24, holes=1)
C.side((0, 26.5, z + .9), (0, QC + 5.4, z + .9), (1.2, 32.5, z + 12), (2.6, QC + 6.8, z + 18.5), 2., spar=True, holes=2); jibs(C, .30, (30, 24), .19, 2.8); y_ = C.z(.30); C.side((0, 27, z - 1.1), (0, 15.5, y_ + 3), (0, 26.6, z - .9), (1.8, 16, z - 2), 1.8)
for d_ in (.2, .5, .85): C.strand((2.6 * d_, QC + 5. + 1.4 * d_, z + .9 + 17.6 * d_), 2.4 + d_, .8)
grp('Cc'); dcrew(-1.6, QC, C.z(.85), 0, 2); dcrew(2.6, C.D, C.z(.46), .5); dcrew(-2.8, C.D, C.z(.38), -.6)

# ================= d3 GALLEON (Abyssal: ikan laut dalam berumpan, sirip punggung, titik cahaya)
G = Drown(**SPEC['G'], win=(12.6, 17.2), aura=False, inner=(), holes={}); z = G.z(.79); y_ = G.z(.51)
COL.update(deep=(.075, .115, .14)); grp('G'); G.shell(); G.slime(1.6, 1.2); G.deck(G.D, .05, .70); QG = G.top(.76) + 1.8; G.deck(QG, .70, 1); G.bulkhead(.70, G.D, QG); [G.port(t, G.D - 1.7, .98) for t in (.555, .635, .715, .795, .87)]
G.mast(.25, 47, 1.02); G.mast(.51, 52, 1.12); G.mast(.79, 43, .9, QG); G.nest(.51, 30.6, 1.9); G.bowsprit(17, 7., 1.3); G.bigwin(12.6, 17.2, .68, 6); wheel(QG, G.z(.90), 1.1)
lure, gc = angler(G, G.nose.y - 5.2, 4.1)
slab_fin(G, (.80, .85, .90, .95, 1.), (3.2, 4.6, 5.4, 5., 3.6))
for i_ in range(9):   # titik cahaya berjajar seperti gurat sisi ikan, mengecil ke belakang
    t_ = .13 + i_ * .043; b_ = .60 + .05 * math.sin(i_ * .8); r_ = .52 - i_ * .03
    for g_ in (-1, 1): n_ = G.N(t_, b_, g_); q_ = V(G.P(t_, b_, g_)); lathe(q_ - n_ * .1, q_ + n_ * .28, [(0, r_ * 1.5), (.38, r_ * 1.25)], 'abyss', 8); lathe(q_ + n_ * .24, q_ + n_ * .42, [(0, r_ * .8), (.18, r_ * .6)], 'glow', 8)
for t_, y0_ in ((.25, 33), (.51, 36), (.79, 31)): G.shroud(t_, y0_, .024)
for t_, b_, w_ in ((.30, .70, 1.5), (.35, .55, 1.8), (.40, .72, 1.4), (.48, .66, 1.5)):
    for g_ in (-1, 1): G.drape(t_ + .01 * g_, g_, b_, w_)
G.net(.17, .28, 1, .70, .3, 6); G.cluster(.60, .30, 1, 14, 5, 1.4, .7); G.cluster(.40, .32, -1, 14, 5, 1.4, .7)
grp('Gs'); G.flag(.51, 48.6, 1.2); G.flag(.25, 44, 1.); G.flag(.79, 40.2, .9)
for t_, top_, k_ in ((.25, 43.4, .92), (.51, 48, 1.)): G.square(t_, top_, 6 * k_, 9.5 * k_, 12 * k_, 1.4, tear=.24, holes=1); G.square(t_, top_ - 7.4 * k_, 9.5 * k_, 13 * k_, 16 * k_, 2.2); G.square(t_, top_ - 18.6 * k_, 12.5 * k_, 17 * k_, 19.5 * k_, 2.9, holes=3, kelp=4)
G.square(.79, 39.6, 7, 9, 11.5, 1.5, tear=.24, holes=1); G.fan((0, QG + 5., z + 1.1), 12, 84, (15, 19.5, 21.5, 21, 18.5), 2.2)
jibs(G, .25, (39, 32, 25), .15, 3.2); G.side((0, 34, z - 1), (0, 19.5, y_ + 3), (0, 33.6, z - .8), (1.8, 20, z - 2), 1.8)
grp('Gc'); dcrew(-1.8, QG, G.z(.875), 0, 3); dcrew(3.9, G.D, G.z(.43), .6); dcrew(-3.9, G.D, G.z(.36), -.5, 2); dcrew(3.2, G.D, G.z(.6), .4)

# ================= d4 MAN O' WAR (Tide Warden: mahkota karang, cangkang berduri, pedang hiu gergaji, tiang patah berlentera)
M = Drown(**SPEC['M'], win=(16.6, 23.2), aura=False, inner=(), holes={1: [(7, .37, .46), (8, .35, .50), (9, .38, .47)], -1: [(7, .37, .46), (8, .35, .49), (9, .39, .47)]}); z = M.z(.85); y_ = M.z(.65)
grp('M'); M.shell(); M.slime(2., 1.5); M.deck(M.D, .05, .68); QM = M.top(.74) + 2.8; M.deck(QM, .68, 1); M.bulkhead(.68, M.D, QM)
for t in (.60, .665, .73, .795): M.port(t, M.D - 4.6, 1.02)
for t in (.632, .697, .762): M.port(t, M.D - 1.2, .92)
M.mast(.21, 56, 1.2); M.mast(.43, 63, 1.35); M.mast(.65, 57, 1.2); M.mast(.85, 41, .95, QM, True); M.nest(.43, 37.4, 2.2); M.nest(.21, 32.4, 1.9); M.bowsprit(22, 9, 1.6); M.bigwin(16.6, 23.2, .70, 7); wheel(QM, M.z(.925), 1.2)
ram = sawram(M, 6.6, 19, 1.2)
for g_ in (-1, 1):
    plates(M, g_, (.03, .085, .145, .21, .275), .46, 1.)
    for t_, l_ in ((.385, 3.), (.42, 3.8), (.455, 2.8)): q_ = V(M.P(t_, .50, g_, -.6)); M.branch(q_, M.N(t_, .5, g_) + UP * .55 + V((0, 0, (t_ - .42) * 14)), l_, .55, 'coral' if t_ == .42 else 'corall')
    for t_, l_ in ((.80, 2.2), (.86, 2.9), (.92, 3.5), (.98, 4.2)): M.branch(V(M.C(t_, 1, g_)) - UP * .4, (g_ * .35, 1, .30), l_, .60, 'coral' if t_ in (.86, .98) else 'corall')
    M.cluster(.53, .28, g_, 18, 5, 1.8, .9)
    for t_, b_, w_ in ((.30, .60, 2.), (.335, .72, 1.6), (.50, .66, 1.8), (.545, .55, 2.1), (.575, .70, 1.5)): M.drape(t_, g_, b_, w_)
for x_, l_ in ((-.5, 4.4), (0, 5.2), (.5, 4.4)): M.branch(V(M.S(x_ * M.sw(M.rows[-1][1]), M.rows[-1][1], 0)) - UP * .4, (x_ * .5, 1, .35), l_, .68, 'coral' if x_ == 0 else 'corall')
a_ = V((-3.5, 36.4, z - 1.2)); c_ = V((7.6, 39., z + 5.)); cyl(a_, c_, .5, 'dark', 8, .4); o_ = a_ + (c_ - a_) * .93; beam(o_, o_ - UP * 1.6, .25, .25, 'iron'); lantern(o_ - UP * 4.1, 1.8)   # satu lentera besar di tiang patah
for t_, y0_ in ((.21, 40), (.43, 45), (.65, 41), (.85, 34)): M.shroud(t_, y0_, .02)
grp('Ms'); M.flag(.43, 59, 1.5); M.flag(.21, 52.6, 1.2); M.flag(.65, 53.6, 1.2)
for t_, top_, k_ in ((.21, 52, 1.0), (.43, 58.6, 1.12), (.65, 53, 1.0)):
    M.square(t_, top_, 6.6 * k_, 10 * k_, 13 * k_, 1.6, tear=.24, holes=1); M.square(t_, top_ - 8 * k_, 10.4 * k_, 14 * k_, 17 * k_, 2.4); M.square(t_, top_ - 20.4 * k_, (13.4 if t_ < .6 else 10) * k_, 18 * k_, 20.5 * k_, 3.2, holes=2, emblem=t_ == .43, kelp=4)
M.side((0, 35, z + 1), (0, QM + 6.6, z + 1), (1.6, 43, z + 13), (3.2, QM + 9.4, z + 20.5), 2.2, spar=True, holes=1, tear=.13)
jibs(M, .21, (47, 39, 31), .12, 3.8); M.side((0, 37, z - 1), (0, 25, y_ + 3.4), (0, 36.6, z - .8), (1.8, 26, z - 2), 1.8)
grp('Mc'); dcrew(-2.2, QM, M.z(.90), 0, 3); dcrew(4.8, M.D, M.z(.36), .6); dcrew(-4.8, M.D, M.z(.31), -.5, 2); dcrew(4.4, M.D, M.z(.55), .4); dcrew(4, QM, M.z(.76), .3, 2); dcrew(0, 37.8, M.z(.43) - 1.3)

SH = dict(A=A, C=C, G=G, M=M); pts = {'sea0': (0, 0, 0)}
for n_, q_ in SH.items(): pts.update({n_ + 'bow': q_.P(0, 1, 0), n_ + 'stern': (0, 0, q_.P(1, 1, 0)[2]), n_ + 'L': (-q_.W, 0, 0), n_ + 'R': (q_.W, 0, 0), n_ + 'win': q_.S(q_.W * .3, q_.top(1) - .5, .4), n_ + 'slime': q_.P(.5, q_.b(.5, .5), 1), n_ + 'sail': (3, 0, 0)})
pts.update(Aanchor=tuple(p_), Akelp=A.P(.315, .72, 1, .5), Aalgae=(2, 11.5, A.z(.42) + 1.5), Cbarn=C.P(.205, .66, 1, 1), Cbeard=tuple(V(C.nose2) - UP * 3.), Cnet=C.P(.86, .75, 1, .5), Gface=tuple(gc + V((3, .5, -2.5))), Glure=tuple(lure), Gfan=(2.4, QG + 15, G.z(.79) + 11), Gdots=G.P(.30, .64, 1, .4), Gfin=tuple(V(G.C(.95, 1, 1)) + V((.3, 3, 1.5))),
           Mram=tuple(ram), Mplate=M.P(.17, .55, 1, 1), Mcoral=tuple(V(M.C(.98, 1, 1)) + V((1, 4, 1.4))), Mlamp=tuple(o_ - UP * 4.1), Mhole=M.P(.42, .56, 1, 2), Memb=(4, 30, M.z(.43) - 3))
studio(pts); sc.view_layers[0].freestyle_settings.linesets[0].linestyle.thickness = 1.7
v = {}
for n_, q_, h_ in (('A', A, 30), ('C', C, 41), ('G', G, 53), ('M', M, 64)):
    f_ = [n_, n_ + 's', n_ + 'c']; L_ = q_.L; m_ = (h_ - q_.draft) / 2; span = L_ * 1.75; hh = h_ + q_.draft + 3; zc = -L_ * .08; k_ = L_ / 48
    v[n_ + '_side'] = (f_, (300, m_, zc), (0, m_, zc), (1600, round(1600 * hh / span)), span)
    v[n_ + '_front'] = (f_, (0, m_, -300), (0, m_, 0), (900, 1200), hh)
    v[n_ + '_hero'] = (f_, (62 * k_, 17 * k_, -64 * k_), (0, h_ / 2 - 3, -5 * k_), (1800, 1500), None, 34)
    v[n_ + '_stern'] = ([n_, n_ + 'c'], (24 * k_, 10 * k_, 58 * k_), (0, 6.5 * k_, 17 * k_), (1300, 950), None, 46)
    v[n_ + '_bow'] = ([n_, n_ + 'c'], (24 * k_, 9 * k_, -58 * k_), (0, 5 * k_, -23 * k_), (1300, 950), None, 48)
run(v)
