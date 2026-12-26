# Kit sketsa kapal musuh (semua faksi): lambung, geladak, tiang, layar, meriam, haluan. Dipakai {skeleton,drowned,pirate}_ship_sketch.py
# y = 0 di garis air, haluan = -z. Ukuran: skeleton_ship_shape.py.
from sketch_kit import *
from skeleton_ship_shape import *
COL.update(wood=(.17, .125, .10), plank=(.27, .21, .16), dark=(.075, .058, .055), void=(.012, .014, .02), navy=(.075, .15, .25), glow=(.25, .80, 1.), aura=(.085, .30, .40), bone=(.74, .68, .54))
mat('glow').node_tree.nodes['Color Ramp'].color_ramp.elements[0].color = (*COL['glow'], 1)

NT = 48
class Ship(Shape):
    flagc = 'navy'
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
        rows = s.sternrows()
        K = 8; vs = [s.S((2 * i / K - 1) * x, y) for x, y, z in rows for i in range(K + 1)]
        mesh(vs, [(j * (K + 1) + i, j * (K + 1) + i + 1, j * (K + 1) + K + 2 + i, j * (K + 1) + K + 1 + i) for j in range(len(rows) - 1) for i in range(K)], 'wood', True, .35)
        for y in s.sternlines(): s.sternbeam(y, .55, .42)
        # linggi, lunas, sirip belakang, daun kemudi
        pts = [s.P(0, 1 - q / 8, 0) for q in range(8)] + [(0, s.keel(q / 40) - .2, s.z(q / 40)) for q in range(0, 11)] + [(0, -s.draft - .2, s.z(.915))]
        pts[0] = (0, pts[0][1] + .7, pts[0][2])
        for p, q in zip(pts, pts[1:]): beam(p, q, .85, .95, 'dark')
        sk = [(0, -s.draft, s.z(.74))] + [(0, s.keel(.74 + .175 * i / 8) + .2, s.z(.74 + .175 * i / 8)) for i in range(9)] + [(0, -s.draft, s.z(.915))]; mesh(sk, [tuple(range(len(sk)))], 'wood', False, .8)
        y1 = s.keel(.955) + .4; r = [(0, -s.draft, s.z(.917)), (0, y1, s.z(.917)), (0, y1, s.z(.965)), (0, -s.draft * .3, s.z(.975)), (0, -s.draft, s.z(.985))]; mesh(r, [tuple(range(5))], 'dark', False, .55)
    win = None   # (bawah, atas) jendela besar; lis buritan tidak memotongnya
    def sternlines(s): return [y for y in [s.rows[-1][1]] + ([s.top(1)] if s.hq else []) + [s.top(1) - s.rail - .5] if not s.win or not s.win[0] - .7 < y < s.win[1] + .5]
    def bigwin(s, y0, y1, frac, nx):   # SATU jendela besar melengkung
        ny = 2; w = lambda y: s.sw(y) * frac; at = lambda u, v, o: s.S(u * w(y0 + (y1 - y0) * v), y0 + (y1 - y0) * v * (1 - .16 * u * u), o); M = 12
        mesh([at(2 * i / M - 1, j / 4, .25) for i in range(M + 1) for j in range(5)], [(i * 5 + j, i * 5 + 5 + j, i * 5 + 6 + j, i * 5 + 1 + j) for i in range(M) for j in range(4)], 'glow', True)
        for j, t in ((0, .5), (1, .2), (ny, .5)):
            for i in range(M): beam(at(2 * i / M - 1, j / ny, .4), at(2 * (i + 1) / M - 1, j / ny, .4), t, t, 'dark')
        for i in range(nx + 1): u = 2 * i / nx - 1; beam(at(u, 0, .4), at(u, 1, .4), .5 if i in (0, nx) else .2, .5 if i in (0, nx) else .2, 'dark')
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
    # ---- hiasan lambung bersama
    def N(s, t, b, side):
        p = V(s.P(t, b, side)); n = (V(s.P(min(t + .01, 1), b, side)) - p).cross(V(s.P(t, min(b + .03, 1.), side)) - V(s.P(t, min(b + .03, 1.) - .06, side))).normalized(); return n if n.x * side > 0 else -n
    def anchor(s, c, k, side=1):   # jangkar berkarat tergantung di sisi haluan, bidangnya sejajar lambung
        c = V(c); a = V((0, 0, 1)); q = lambda z, y, x=0: c + a * z * k + UP * y * k + V((side * x * k, 0, 0)); beam(q(0, 1.9), q(0, -1.9), .42 * k, .42 * k, 'rust'); beam(q(-1.15, 1.25), q(1.15, 1.25), .4 * k, .4 * k, 'dark')
        A = [q(1.75 * math.sin(g), -.35 - 1.55 * math.cos(g)) for g in [-1.25 + 2.5 * i / 8 for i in range(9)]]
        for u, v in zip(A, A[1:]): beam(u, v, .42 * k, .42 * k, 'rust')
        for g, u in ((-1, A[0]), (1, A[-1])): mesh([u + V((side * .1, 0, 0)) + V((0, y * k, g * z * k)) for y, z in ((.75, -.05), (-.35, .55), (-.5, -.6))], [(0, 1, 2)], 'rust', False, .3 * k)
        for i in range(8): u, v = [q(.42 * math.cos(g), 2.3 + .42 * math.sin(g)) for g in (i * .785, i * .785 + .8)]; beam(u, v, .16 * k, .16 * k, 'rust')
        return q(0, 2.7)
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
        cut = s.ragged(nx, tear, .5, 1.3, .3)
        def F(u, v, off=0): a = max(0, 1 - u * u); return W(u * (w0 + (w1 - w0) * v) / 2, y - h * v + h * .10 * a * v, -.8 - off - belly * (.35 + .65 * a) * math.sin(math.pi * min(v * .72 + .04, 1)))
        s.cloth(lambda i, j: F(2 * i / nx - 1, j / ny * cut[i]), nx, ny, holes, (lambda i, j: abs((i + 1) / nx - .5) < .27) if emblem else None)
        e = w0 / 2 + .9; q = .30 + h * .010; cyl(W(-e, y + .25, -.8), W(0, y + .25, -.8), q * .6, 'dark', 8, q); cyl(W(0, y + .25, -.8), W(e, y + .25, -.8), q, 'dark', 8, q * .6)
        for g in (-1, 1): cyl(W(g * e * .85, y + .3, -.8), (0, y + 2.2, zm), .07, 'rope', 5)
        if emblem:
            k = min(w0, h) * .29
            def patch(pts, off, m, N=5):
                cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts); g = []
                fine = [((p[0] * (4 - a) + q[0] * a) / 4, (p[1] * (4 - a) + q[1] * a) / 4) for p, q in zip(pts, pts[1:] + pts[:1]) for a in range(4)]; M = len(fine)
                for a in range(N + 1): g += [F((cx + (p[0] - cx) * a / N) * k * 2 / w0, .43 - (cy + (p[1] - cy) * a / N) * k / h, off) for p in fine]
                mesh(g, [(a * M + i, a * M + (i + 1) % M, a * M + M + (i + 1) % M, a * M + M + i) for a in range(N) for i in range(M)], m, True)
            s.emblem(patch)
    def emblem(s, patch):   # lambang d4: roda kemudi patah, sama dengan yang di punggung Bone Warden
        pol = lambda a, r_: (r_ * math.cos(a), r_ * math.sin(a)); st = math.pi / 6
        for g in range(12):
            if g not in (1, 2): patch([pol(g * st, .62), pol(g * st + st * 1.02, .62), pol(g * st + st * 1.02, .86), pol(g * st, .86)], .5, 'bone', 3)
        for g in range(8):
            a = g * math.pi / 4 + .39; L = .5 if g in (0, 1) else 1.18; w = .075; d = lambda r_, q: (r_ * math.cos(a) - q * math.sin(a), r_ * math.sin(a) + q * math.cos(a)); patch([d(.1, -w), d(L, -w * 1.3), d(L, w * 1.3), d(.1, w)], .58, 'bone', 3)
        patch([pol(g * math.pi / 4, .26) for g in range(8)], .66, 'bone', 3)
    def ragged(s, n, tear, a, b, c): return [1 - (s.r.uniform(tear * a, tear * b) if i % 2 else s.r.uniform(0, tear * c)) for i in range(n + 1)]   # tepi bawah layar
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
        s.sew(vs, tri, ny)
    def sew(s, vs, tri, ny): mesh(vs, list(tri.values()), 'navy', True, .1)   # faksi lain mengganti warna kain di sini
    def side(s, a0, a1, b0, b1, belly, tear=.14, holes=1, spar=False):   # layar samping: a = tepi depan (atas, bawah), b = tepi belakang (atas, bawah)
        r = s.r; a0, a1, b0, b1 = map(V, (a0, a1, b0, b1)); nx, ny = 14, 16
        foot = s.ragged(nx, tear, .5, 1.2, .25); lee = [1 - (r.uniform(tear * .4, tear) if j % 2 else 0) * (j / ny) for j in range(ny + 1)]
        def F(i, j):
            v = j / ny * (1 - (1 - foot[i]) * j / ny); u = i / nx * (1 - (1 - lee[j]) * (i / nx) ** 3); p = (a0 + (a1 - a0) * v) * (1 - u) + (b0 + (b1 - b0) * v) * u
            return p + V((belly * math.sin(math.pi * u) * math.sin(math.pi * (.12 + .78 * v)), 0, 0))
        s.cloth(F, nx, ny, holes)
        if spar: cyl(a0, b0 + (b0 - a0) * .08, .34, 'dark', 8, .2); cyl(a1 - V((0, .3, 0)), b1 + (b1 - a1) * .08 - V((0, .3, 0)), .36, 'dark', 8, .24)
        else: beam(a0, a1, .13, .13, 'rope'); t = clamp((b1.z + 2.5) / s.L + .5); beam(b1, V(s.C(t, 1, 1) if s.hq and t > s.tq else s.P(t, 1, 1)), .1, .1, 'rope')
    def flag(s, t, y, k=1.):
        z = s.z(t); pts = [(0, 0), (0, 2.2), (2.2, 1.95), (4.6, 2.2), (3.5, 1.45), (5, .9), (3.2, .75), (3.6, .05), (1.8, .35)]; mesh([(a * k * .5, y + b * k, z + .3 + a * k * .86) for a, b in pts], [tuple(range(len(pts)))], s.flagc, False, .12)
    def bowsprit(s, l, up, k):
        x, y, z = s.P(0, 1, 0); p = V((0, y - .2, z + l * .22)); q = V((0, y + up, z - l)); s.tip = q; s.nose = V((0, y, z)); cyl(p, q, k * .55, 'plank', 10, k * .28)
        for f in (.42, .72): c = p + (q - p) * f; d = (q - p).normalized() * .22; cyl(c - d, c + d, k * .62, 'iron', 10)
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

UP = V((0, 1, 0))
def ellip(c, R, th0, th1, m, tilt=0, nth=9, nph=16):   # setengah kepala: th = sudut dari atas (0) ke bawah (180), ph = depan (-z) memutar ke belakang
    c = V(c); vs = []; ca, sa = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    for i in range(nth + 1):
        a = math.radians(th0 + (th1 - th0) * i / nth)
        for j in range(nph):
            p = 2 * math.pi * j / nph; x, y, z = R[0] * math.sin(a) * math.sin(p), R[1] * math.cos(a), -R[2] * math.sin(a) * math.cos(p); vs.append(c + V((x, y * ca + z * sa, z * ca - y * sa)))
    fs = [(i * nph + j, i * nph + (j + 1) % nph, (i + 1) * nph + (j + 1) % nph, (i + 1) * nph + j) for i in range(nth) for j in range(nph)]; mesh(vs, fs, m, False)
    return lambda th, ph, k=1.: c + V((lambda x, y, z: (x, y * ca + z * sa, z * ca - y * sa))(R[0] * k * math.sin(math.radians(th)) * math.sin(math.radians(ph)), R[1] * k * math.cos(math.radians(th)), -R[2] * k * math.sin(math.radians(th)) * math.cos(math.radians(ph))))
def spike(p, q, r, m, n=6): cyl(p, q, r, m, n, .03)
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
def ship_views(SH):   # tampak baku kapal d1-d4: samping, depan, perspektif, buritan, haluan
    v = {}
    for n_, h_ in (('A', 30), ('C', 41), ('G', 53), ('M', 64)):
        q_ = SH[n_]
        f_ = [n_, n_ + 's', n_ + 'c']; L_ = q_.L; m_ = (h_ - q_.draft) / 2; span = L_ * 1.75; hh = h_ + q_.draft + 3; zc = -L_ * .08; k_ = L_ / 48
        v[n_ + '_side'] = (f_, (300, m_, zc), (0, m_, zc), (1600, round(1600 * hh / span)), span)
        v[n_ + '_front'] = (f_, (0, m_, -300), (0, m_, 0), (900, 1200), hh)
        v[n_ + '_hero'] = (f_, (62 * k_, 17 * k_, -64 * k_), (0, h_ / 2 - 3, -5 * k_), (1800, 1500), None, 34)
        v[n_ + '_stern'] = ([n_, n_ + 'c'], (24 * k_, 10 * k_, 58 * k_), (0, 6.5 * k_, 17 * k_), (1300, 950), None, 46)
        v[n_ + '_bow'] = ([n_, n_ + 'c'], (24 * k_, 9 * k_, -58 * k_), (0, 5 * k_, -23 * k_), (1300, 950), None, 48)
    return v
