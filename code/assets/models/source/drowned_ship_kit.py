# Kit model kapal Drowned: rumput laut, lumut, teritip, karang, jaring, jangkar, kepala ikan laut dalam, sirip, cangkang, tanduk hiu gergaji.
# Lambung, geladak, tiang, layar, & meriam memakai skeleton_ship_kit.py; hanya tekstur dan bentuk kainnya yang berbeda. Dipakai drowned_ship.py.
# Bahan tambahan: Sea = DrShipSea (tumbuhan & hewan laut).
import common
common.SHIP_TEX = ('DrShipWood', 'DrShipTrim')
from skeleton_ship_kit import *
MATS['Sea'] = mat('DrShipSea', 0)
MIX, BARN, RUST, ALGAE = SAIL2, BONE, BONED, BRASS; TOOTH = BARN   # baris DrShipTrim
KELP, KELPL, MOSS, CORAL, CORALL, SHELL, ABYSS, ABYSSL = range(8)   # baris DrShipSea
spike = lambda k, p, q, r, band, g='Sea', n=5: cyl(k, p, q, [(r * .9, 0), (r * .62, .45), (0, 1)], band, g, n)
def web(k, root, tips, band, th=.07, g='Sea'):   # selaput sirip dua sisi dari pangkal ke deretan ujung
    root = V(root); tips = [V(t) for t in tips]
    for i, (a, b) in enumerate(zip(tips, tips[1:])):
        n = (a - root).cross(b - root).normalized() * th; U = [k.uv(g, 0, .5, band), k.uv(g, (a - root).length * .5, .1, band), k.uv(g, (b - root).length * .5, .9, band)]
        for s in (-1, 1): k.face(g, [p + n * s for p in (root, a, b)], U, n * s)
        E = [(a, b)] + ([(root, a)] if i == 0 else []) + ([(b, root)] if i == len(tips) - 2 else [])
        for p, q in E: k.face(g, [p + n, q + n, q - n, p - n], [k.uv(g, x, y, band) for x, y in ((0, .4), (1, .4), (1, .6), (0, .6))], (p + q) / 2 - (root + a + b) / 3)
class Drown(Model):
    # ---- kain: tepi bawah bergelombang seperti selaput sirip, sepertiga bawahnya berlumut
    def ragged(s, r, n, tear, a, b, c):
        per = 3; amp = [r.uniform(.6, 1.3) for _ in range(n // per + 2)]; low = [r.uniform(0, .45) for _ in range(n // per + 2)]
        return [tear * (low[i // per] + amp[i // per] * (1 - math.sin(math.pi * (i % per) / per)) * .8) for i in range(n + 1)]
    def band(s, i, j, nx, ny): p = (ny - 1) // 2 - j // 2; return ALGAE if p == 0 else MIX if p == 1 else SAIL
    def emblem(s, quad, pol):   # d4: jangkar bermahkota karang
        q = lambda x0, y0, x1, y1, o, m=3, **k: quad((x0, y0), (x1, y0), (x1, y1), (x0, y1), o, m, **k); low = lambda a, r_: (pol(a, r_)[0], pol(a, r_)[1] - .05)
        q(-.10, -.92, .10, .62, .30, 1); q(-.44, .34, .44, .52, .44, 4)
        for i in range(8): a = math.pi * (1.08 + .84 * i / 8); b = a + math.pi * .84 / 8; quad(low(a, .74), low(b, .74), low(b, .96), low(a, .96), .44, 1)
        for d in (-1, 1): quad((d * .98, .06), (d * .56, -.20), (d * 1.0, -.44), (d * 1.0, -.44), .60, 1)
        for x, h in ((-.32, .30), (0, .44), (.32, .30)): q(x * .8 - .07, .60, x * .8 + .07, .66 + h, .56, 1, band=CORAL, g='Sea')
    # ---- titik di kulit lambung: tepat pada muka bidang mesh, digeser sejauh o searah tegak lurusnya
    def N(s, t, b, sd):
        t = clamp(t); b = max(.03, min(b, .97)); p = V(s.P(min(t, .99), b, sd)); n = (V(s.P(min(t, .99) + .008, b, sd)) - p).cross(V(s.P(min(t, .99), b + .03, sd)) - p).normalized(); return n if n.x * sd > 0 else -n
    def Q(s, t, b, sd, o=0.):
        i = next((i for i in range(len(s.ts) - 2) if t <= s.ts[i + 1]), len(s.ts) - 2); a, c = s.ts[i], s.ts[i + 1]; j = max(0, min(int(b * NB), NB - 1)); f, g = (t - a) / (c - a), b * NB - j; P = lambda u, v: V(s.P(u, v / NB, sd))
        return (P(a, j) * (1 - f) + P(c, j) * f) * (1 - g) + (P(a, j + 1) * (1 - f) + P(c, j + 1) * f) * g + (s.N(t, b, sd) * o if o else V((0, 0, 0)))
    def slime(s, k, y0, amp):   # lumut di garis air, tepi atasnya tidak rata; berhenti di bawah papan bolong
        for sd in (-1, 1):
            T = []; ph = k.r.uniform(0, 6)
            for a, b in zip(s.ts, s.ts[1:]):
                if a >= .016 and b <= .985: T += [a, (a + b) / 2]
            T.append(next(t for t in reversed(s.ts) if t <= .985)); C = []
            for i, t in enumerate(T):
                y = y0 + amp * (.55 * math.sin(i * .37 + ph) + .35 * math.sin(i * .93) + k.r.uniform(-.3, .3)); hi = min([s.b(t, y)] + [j / NB - .012 for j, a, b in s.holes.get(sd, []) if a - .012 < t < b + .012]); lo = s.b(t, max(s.keel(t) + .3, y0 - amp - 1.7 + k.r.uniform(-.3, .3)))
                C.append((t, lo, hi) if hi - lo > .012 else None)
            for A, B in zip(C, C[1:]):
                if not A or not B: continue
                R = 3; at = lambda c, f, o: s.Q(c[0], c[1] + (c[2] - c[1]) * f, sd, o); u = lambda c, f: k.uv('Sea', s.z(c[0]), .05 + .9 * f, MOSS); n = s.N((A[0] + B[0]) / 2, (A[2] + B[2]) / 2, sd)
                for r in range(R): k.face('Sea', [at(A, r / R, .17), at(B, r / R, .17), at(B, (r + 1) / R, .17), at(A, (r + 1) / R, .17)], [u(A, r / R), u(B, r / R), u(B, (r + 1) / R), u(A, (r + 1) / R)], n, True)
                k.face('Sea', [at(A, 1, .17), at(B, 1, .17), at(B, 1, -.04), at(A, 1, -.04)], [u(A, .8), u(B, .8), u(B, 1), u(A, 1)], UP)
            for i, c in enumerate(C):   # ujung lumut ditutup
                for o_, d in ((i - 1, -1), (i + 1, 1)):
                    if c and not (0 <= o_ < len(C) and C[o_]):
                        for r in range(3): P = [s.Q(c[0], c[1] + (c[2] - c[1]) * f / 3, sd, o) for f, o in ((r, .17), (r + 1, .17), (r + 1, -.04), (r, -.04))]; k.face('Sea', P, [k.uv('Sea', x, y, MOSS) for x, y in ((0, .1), (0, .9), (1, .9), (1, .1))], V((0, 0, d)))
    def yard(s, t, y, w0, u, yaw=38):   # titik di palang layar persegi, u = -1..1
        a = math.radians(yaw); e = (w0 * YARD[s.key] / 2 + .9) * u; return V((e * math.cos(a) + .95 * math.sin(a), y + .15, s.z(t) + e * math.sin(a) - .95 * math.cos(a)))
    def strand(s, k, p, l, w, band=None):   # helai rumput laut menggantung bebas
        p = V(p); n = max(5, min(7, round(l / .9))); ph = k.r.uniform(0, 6); a = k.r.uniform(-.7, .7); d = V((math.cos(a), 0, math.sin(a))); path = [p - UP * l * i / n + d * math.sin(ph + i * 1.25) * .34 * w * min(1, i) for i in range(n + 1)]
        sweep(k, path, w, .16, k.r.choice((KELP, KELPL)) if band is None else band, 'Sea', ch=.05, side=d, scale=[.7] + [1 - .5 * (i / n) ** 2 + .10 * math.sin(i * 2.4 + ph) for i in range(1, n)] + [.14])
    def drape(s, k, t, sd, b0, w, band=None):   # helai tebal tersampir di pagar lalu menempel di lambung
        n = 7; ph = k.r.uniform(0, 6); band = k.r.choice((KELP, KELPL)) if band is None else band; R = []; top = 1 + .42 / (s.top(t) - s.keel(t)); L = 0
        for i in range(n + 1):
            f = i / n; b = top + (b0 - top) * f; h = w / s.L * .5 * (1 - f ** 2.6 * .9); c = t + math.sin(ph + f * 4.5) * .20 * w / s.L * min(1, f * 3); q = lambda x, o: s.Q(c + h * x, b, sd, o); R.append(([q(-1, .02), q(-.86, .44), q(0, .56), q(.86, .44), q(1, .02)], (1 - f) * 0 + f * (s.top(t) - s.keel(t)) * (top - b0)))
        n_ = s.N(t, .8, sd); D = [V((0, 0, -1)), n_, n_, V((0, 0, 1))]; vv = (0, .12, .5, .88, 1)
        for (A, u0), (B, u1) in zip(R, R[1:]):
            for j in range(4): k.face('Sea', [A[j], A[j + 1], B[j + 1], B[j]], [k.uv('Sea', u0, vv[j], band), k.uv('Sea', u0, vv[j + 1], band), k.uv('Sea', u1, vv[j + 1], band), k.uv('Sea', u1, vv[j], band)], D[j])
        A = R[0][0]; I = [p - n_ * 1.15 + UP * .02 for p in A[1:4]]
        for j in range(2): k.face('Sea', [A[j + 1], A[j + 2], I[j + 1], I[j]], [k.uv('Sea', x, y, band) for x, y in ((0, vv[j + 1]), (0, vv[j + 2]), (1, vv[j + 2]), (1, vv[j + 1]))], UP)
        for e, i, m, d in ((0, 1, 0, -1), (4, 3, 2, 1)): k.face('Sea', [A[e], A[i], I[m]], [k.uv('Sea', x, y, band) for x, y in ((0, 0), (0, .1), (1, .1))], V((0, 0, d)))
        B = R[-1][0]; k.face('Sea', B, [k.uv('Sea', 0, v, band) for v in vv], -UP)
    def barnacle(s, k, p, n, r):
        h = r * k.r.uniform(.85, 1.2); p, n = V(p) - n * .22, V(n); H = h + .22; cyl(k, p, p + n * H, [(r, 0), (r * .56, 1), (r * .36, 1)], BARN, 'Trim', 6, False); cyl(k, p + n * (H - .02 - h * .45), p + n * H, [(r * .36, 1), (0, 0)], VOID, 'Trim', 6, False)
    def cluster(s, k, t, b, sd, n, sx, sy, r):
        put = []
        for d in sorted(k.r.random() ** .5 for _ in range(n * 30)):
            if len(put) >= n: break
            a = k.r.uniform(0, 6.283); x, y = d * math.cos(a) * sx, d * math.sin(a) * sy; q = r * (1.1 - .75 * d) * k.r.uniform(.75, 1.15)
            if all((x - u) ** 2 + (y - v) ** 2 > ((q + w) * .84) ** 2 for u, v, w in put): put.append((x, y, q))
        for x, y, q in put:
            t_ = t + x / s.L; b_ = b + y / (s.top(t) - s.keel(t))
            if .02 < t_ < .98 and .04 < b_ < .96: s.barnacle(k, s.Q(t_, b_, sd, .1), (s.N(t_, b_, sd) + V([k.r.uniform(-.14, .14) for _ in range(3)])).normalized(), q)
    def branch(s, k, p, d, l, w, m, dep=2):   # karang bercabang
        p, d = V(p), V(d).normalized(); q = p + d * l; cyl(k, p, q, [(0, 0), (w, 0), (w * .74, .94), (w * .42, 1), (0, 1)], m, 'Sea', 6)
        if dep:
            ax = d.cross(V((k.r.uniform(-1, 1), .15, k.r.uniform(-1, 1)))).normalized()
            for g in (-1, 1): s.branch(k, p + d * l * (.90 if g > 0 else .60), d + ax * g * k.r.uniform(.45, .75) + UP * .18, l * k.r.uniform(.58, .76), w * .70, m, dep - 1)
    def net(s, k, t0, t1, sd, b0, n):   # jaring ikan berpelampung tersampir di pagar
        P = lambda u, v: s.Q(t0 + (t1 - t0) * u, 1.0 - v * (1. - b0) * (1 - .3 * abs(2 * u - 1) ** 1.6), sd, .46); m = max(4, round(n * .8))
        for g in (0, 1):
            for c in range(-m, n + 1):   # tali miring menerus, dua arah
                pts = [P((x if g == 0 else n - x) / n, y / m) for y in range(m + 1) for x in (c + y,) if 0 <= x <= n]
                if len(pts) > 1: rope(k, pts, .07, 3)
        rope(k, [P(i / n, 1) for i in range(n + 1)], .12, 4); rope(k, [P(i / n, 0) + UP * .12 for i in range(n + 1)], .12, 4)
        for i in range(0, n + 1, 2 if n < 7 else 3): q = P(i / n, 1); cyl(k, q - UP * .5, q + UP * .5, [(0, 0), (.24, 0), (.46, .3), (.46, .7), (.24, 1), (0, 1)], CORALL, 'Sea', 8)
    def anchor(s, k, c, a, sd):   # jangkar berkarat tergantung di haluan, bidangnya sejajar kulit lambung
        o = s.Q(*c, sd, .95); n = s.N(*c, sd); z = V((0, 1, 0)).cross(n).normalized(); u = n.cross(z).normalized(); u = u if u.y > 0 else -u; q = lambda x, y: o + z * x * a + u * y * a
        sweep(k, [q(0, 1.95), q(0, -1.75)], .44 * a, .44 * a, RUST, 'Trim', side=z); sweep(k, [q(-1.2, 1.25), q(1.2, 1.25)], .82 * a, .56 * a, FRAME, side=n)
        sweep(k, [q(1.75 * math.sin(g), -.3 - 1.55 * math.cos(g)) for g in [-1.25 + 2.5 * i / 10 for i in range(11)]], .54 * a, .46 * a, RUST, 'Trim', side=n)
        for g in (-1, 1): e = q(g * 1.66, -.72); d = z * g * .30 + u * .95; sweep(k, [e - d * .75 * a, e + d * .15 * a, e + d * .95 * a], 1.05 * a, .3 * a, RUST, 'Trim', side=n, scale=[.75, 1, .12], ch=.06)
        rope(k, [q(.40 * math.cos(g), 2.28 + .40 * math.sin(g)) for g in [i * math.pi / 4 for i in range(9)]], .11 * a, 5); rope(k, [q(0, 2.6), s.Q(c[0], 1.04, sd, .42), s.Q(c[0], 1.05, sd, -.8)], .13, 5)
    # ---- d3: sirip
    def fan(s, k, rg, o, a0, a1, ls, belly):   # layar sirip: jari-jari menjari dari pangkal tiang; sudut dihitung dari tegak ke belakang
        o = V(o); n = len(ls) - 1; per = 4; nx, ny = n * per, 9
        def F(i, j):
            u = i / nx; g = min(int(u * n), n - 1); f = u * n - g; a = math.radians(a0 + (a1 - a0) * u); L = (ls[g] + (ls[g + 1] - ls[g]) * f) * (1 - .22 * math.sin(math.pi * f) ** .8 * clamp(j / ny * 2 - .6)); v = .07 + .93 * j / ny
            return o + V((belly * math.sin(math.pi * u) * math.sin(math.pi * min(1, v * .85)), math.cos(a) * L * v, math.sin(a) * L * v))
        s.cloth(k, F, nx, ny, s.tears(k, nx, ny, 2))
        for g in range(n + 1):
            P = [V(F(g * per, j)) for j in range(0, ny + 1, 3)]; P.append(P[-1] + (P[-1] - P[-2]).normalized() * ls[g] * .07); sweep(rg, P, .62, .62, FRAME2, ch=.14, scale=[1, .92, .8, .62, .22])
    def crest(s, k, T, H):   # sirip punggung di atas pagar buritan, dua sisi
        for sd in (-1, 1):
            R = [V(s.C(t, 1, sd)) + V((-sd * .2, .1, 0)) for t in T]; E = [r + V((sd * h * .16, h, h * .55)) for r, h in zip(R, H)]
            for r, e in zip(R, E): sweep(k, [r - UP * .1, r.lerp(e, .55), r + (e - r) * 1.14], .46, .46, ABYSSL, 'Sea', ch=.1, scale=[1, .75, .15])
            for i in range(len(T) - 1): m = (E[i] + E[i + 1]) * .5 * .66 + (R[i] + R[i + 1]) * .5 * .34; web(k, R[i] + UP * .1, [E[i], m, R[i + 1] + UP * .1], ABYSS); web(k, m, [E[i + 1], R[i + 1] + UP * .1], ABYSS)
    def dots(s, k, T, b, r0, r1):   # gurat sisi: titik cahaya redup mengecil ke belakang
        for sd in (-1, 1):
            for i, t in enumerate(T):
                r = r0 + (r1 - r0) * i / (len(T) - 1); q = s.Q(t, b(i), sd); n = s.N(t, b(i), sd); cyl(k, q - n * .1, q + n * .34, [(r * 1.55, 0), (r * 1.35, 1), (r * .95, 1), (r * .95, .4)], ABYSS, 'Sea', 8); cyl(k, q, q + n * .30, [(r * .97, .5), (r * .6, 1), (0, 1)], 0, 'Core', 8)
    # ---- d3: kepala ikan laut dalam. Separuh belakangnya terbenam di haluan
    def embed(s, k, tmp):   # pindahkan muka dari `tmp`; yang sudah di dalam lambung dibuang supaya tidak muncul di geladak depan
        for g, fs in tmp.f.items():
            for pts, uv, sm in fs:
                Z = [s.skin(p.x, p.y) for p in pts]
                if all(p.z > z + .1 for p, z in zip(pts, Z)): continue
                k.f[g].append(([V((p.x, p.y, min(p.z, z + .5))) for p, z in zip(pts, Z)], uv, sm))
    def angler(s, k, y, c):
        tmp = SK('tmp', 5); o = s.stem(y, -.35 * c)
        def shell(at, R, th0, th1, tilt, band, g='Sea', nt=7, np_=20, flip=1):
            at = V(at); ca, sa = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
            def f(th, ph, e=1.): a, p = math.radians(th), math.radians(ph); X_, Y, Z = R[0] * e * math.sin(a) * math.sin(p), R[1] * e * math.cos(a), -R[2] * e * math.sin(a) * math.cos(p); return at + V((X_, Y * ca + Z * sa, Z * ca - Y * sa))
            for i in range(nt):
                for j in range(np_):
                    P = [f(th0 + (th1 - th0) * a / nt, 360 * b / np_) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]; m = sum(P, V((0, 0, 0))) / 4
                    if (P[0] - P[3]).length < 1e-4: P = P[:3]
                    elif (P[1] - P[2]).length < 1e-4: P = [P[0], P[1], P[3]]
                    tmp.face(g, P, [tmp.uv(g, (j + (a in (2, 3))) * .55, (i + (a in (1, 2))) / nt, band) for a in range(len(P))], (m - at) * flip, True)
            return f
        up, dn = (1.12 * c, 1.05 * c, 1.5 * c), (1.14 * c, .80 * c, 1.56 * c); od = o + V((0, -.40 * c, -.10 * c)); g = shell(o, up, 0, 92, 14, ABYSS); j = shell(od, dn, 97, 180, -12, ABYSS, nt=5); e = .84
        gi = shell(o, tuple(r * e for r in up), 40, 92, 14, VOID, 'Trim', 3, 20, -1); ji = shell(od, tuple(r * e for r in dn), 97, 150, -12, VOID, 'Trim', 3, 20, -1); shell(o + V((0, -.12 * c, .35 * c)), (.80 * c, .60 * c, .95 * c), 0, 180, 0, VOID, 'Trim', 5, 12)
        for f, fi, th in ((g, gi, 92), (j, ji, 97)):   # bibir tebal
            sweep(tmp, [(f(th, p) + fi(th, p)) / 2 for p in range(-110, 111, 11)], .17 * c, .13 * c, ABYSSL, 'Sea', ch=.03 * c)
        for i in range(-5, 6):   # gigi panjang tidak seragam
            ph = i * 15; h = (.64, .42)[i % 2] * c * (1.15 - abs(i) * .07); a = j(97, ph, .92); cyl(tmp, a - UP * .05 * c, a + V((0, h, -.05 * c)), [(.105 * c, 0), (.075 * c, .5), (0, 1)], TOOTH, 'Trim', 5)
            if i < 5: a = g(92, ph + 7.5, .92); cyl(tmp, a + UP * .05 * c, a - V((0, h * .70, .05 * c)), [(.09 * c, 0), (.062 * c, .5), (0, 1)], TOOTH, 'Trim', 5)
        for d in (-1, 1):
            q = g(56, d * 47); n = (q - o).normalized(); cyl(tmp, q - n * .12 * c, q + n * .13 * c, [(.35 * c, 0), (.33 * c, .8), (.27 * c, 1), (.22 * c, 1)], ABYSSL, 'Sea', 12); cyl(tmp, q, q + n * .11 * c, [(.225 * c, 0), (.225 * c, 1), (0, 1)], VOID, 'Trim', 12); cyl(tmp, q + n * .08 * c, q + n * .17 * c, [(.155 * c, 0), (.12 * c, 1), (0, 1)], 0, 'Glow', 10)
            sweep(tmp, [g(47, d * 16, 1.02), g(40, d * 36, 1.07), g(41, d * 62, 1.05), g(50, d * 84, 1.0)], .28 * c, .20 * c, ABYSSL, 'Sea', ch=.05 * c, side=UP, scale=[.7, 1, .9, .4])   # alis galak
        for i, th in enumerate((8, -10, -28)): p = o + V((0, math.cos(math.radians(th + 14)) * up[1] * .97, math.sin(math.radians(-th - 14)) * 0 - math.sin(math.radians(th)) * up[2])); spike(tmp, p, p + V((0, .55, .30)) * c * (1 - .12 * i), .12 * c, ABYSSL)
        s.embed(k, tmp)
        for d in (-1, 1):   # sirip dada mekar dari kulit haluan
            r = s.Q(.020, .60, d, -.1); n = s.N(.05, .60, d); D = [(V((d * .35, u, 1.)).normalized() + n * .55).normalized() * l * c * 1.45 for u, l in ((.75, 1.15), (.45, .92), (.15, 1.45), (-.15, .98), (-.45, 1.2))]; web(k, r, [r + w for w in D], ABYSS, .06)
            for w in D[::2]: spike(k, r, r + w * 1.08, .12 * c, ABYSSL)
        a = g(22, 0, .96); P = [a] + [a + V((0, y_, z_)) * c for y_, z_ in ((.36, -.26), (.62, -.68), (.72, -1.18), (.62, -1.72), (.34, -2.16), (.02, -2.42))]; sweep(k, P, .34 * c, .34 * c, ABYSSL, 'Sea', ch=.09 * c, side=X, scale=[1, .86, .76, .68, .6, .52, .44])   # umpan = satu-satunya lentera
        q = P[-1] - UP * .42 * c; cyl(k, q + UP * .40 * c, q - UP * .50 * c, [(0, 0), (.20 * c, .12), (.36 * c, .5), (.25 * c, .78), (0, 1)], 0, 'Glow', 10); cyl(k, q + UP * .16 * c, q + UP * .50 * c, [(0, 0), (.33 * c, 0), (.25 * c, .55), (.10 * c, 1), (0, 1)], ABYSS, 'Sea', 10); s.slots['Lantern'].append(tuple(q))
    # ---- d4
    def saw(s, k, y, l, c):   # tanduk hiu gergaji menancap di linggi, dijepit capit kepiting (seperti pedang Tide Warden)
        a = s.stem(y, -2.2); d = V((0, .13, -1)).normalized(); u = V((0, 1, .13)).normalized(); q = lambda f, h=0, x=0: a + d * f + u * h + X * x; w = lambda f: 1 - .42 * f / l
        sweep(k, [q(0), q(l * .5), q(l * .95), q(l)], 1.05 * c, 2.5 * c, BARN, 'Trim', ch=.34 * c, side=X, scale=[1, w(l * .5), w(l * .95), .34]); sweep(k, [q(3.2), q(l * .88)], 1.36 * c, .34 * c, FRAME, side=X, scale=[1, w(l * .88)], ch=.05)
        for i in range(9):
            f = 4.6 + (l - 6.) * i / 8; h = 1.25 * c * w(f)
            for g in (-1, 1): p = q(f, g * h * .82); cyl(k, p, p + u * g * (1.95 - i * .07) * c + d * .55 * c, [(.44 * c, 0), (.30 * c, .45), (0, 1)], TOOTH, 'Trim', 4, False)
        for i in range(4): f = l * (.36 + .145 * i); r = .30 * c * w(f); cyl(k, q(f, 0, -.80 * c * w(f)), q(f, 0, .80 * c * w(f)), [(0, 0), (r, .06), (r, .94), (0, 1)], 0, 'Core', 4, False)
        for g in (-1, 1):
            P = [q(1.2, g * 1.0 * c), q(2.6, g * 2.1 * c), q(4.2, g * 2.9 * c), q(5.9, g * 2.95 * c), q(7.4, g * 2.3 * c), q(8.5, g * 1.5 * c)]; sweep(k, P, 1.9 * c, 1.5 * c, SHELL, 'Sea', ch=.3 * c, side=X, scale=[1, 1.02, .92, .74, .48, .12])
            for i, h in ((1, .9), (2, 1.3), (3, 1.0)): p = P[i] + u * g * .35 * c; spike(k, p, p + u * g * (h + .4) * c - d * .35 * c, .34 * c, CORALL)
    def plates(s, k, sd, T, b0, c):   # lempeng cangkang kepiting menindih di bahu haluan, berduri
        m = 9; n = 5
        for i, (t0, t1) in enumerate(zip(T, T[1:])):
            o = 1.0 - .07 * i; lo = b0 + .055 * i; dt = t1 - t0; E = 1.22 if i < len(T) - 2 else 1.1
            def at(u, v, x=0.): b = lo + (1 + (.28 - .12 * i) / (s.top(t0) - s.keel(t0)) - lo) * v - .07 * math.sin(math.pi * u) * (1 - v); return s.Q(t0 + dt * E * u + .022 * math.sin(math.pi * v), b, sd, (o + 1.0 * c * math.sin(math.pi * v) ** .6 * (.25 + .75 * u) - .55 * (1 - u)) * x + (1 - x) * -.1)
            nn = s.N(t0 + dt * .6, .75, sd); U = lambda a, b: k.uv('Sea', a / n * dt * s.L * .8 + i * 2.2, .04 + .92 * b / m, SHELL)
            grid(k, lambda a, b: at(a / n, b / m, 1), n, m, SHELL, 'Sea', nn, U)
            for b in range(m):   # sisi depan & belakang ditutup sampai kulit lambung
                for uu, dr in (((0, V((0, 0, -1))),) if i == 0 else ()) + ((1, V((0, 0, 1))),): k.face('Sea', [at(uu, b / m, 1), at(uu, (b + 1) / m, 1), at(uu, (b + 1) / m, 0), at(uu, b / m, 0)], [U(0, b), U(0, b + 1), U(1, b + 1), U(1, b)], dr)
            for a in range(n):
                for vv, dr in ((0, -UP), (1, UP)): k.face('Sea', [at(a / n, vv, 1), at((a + 1) / n, vv, 1), at((a + 1) / n, vv, 0), at(a / n, vv, 0)], [U(a, 0), U(a + 1, 0), U(a + 1, 1), U(a, 1)], dr)
            sweep(k, [at(1, b / m, 1) for b in range(m + 1)], .62, .72, CORALL, 'Sea', ch=.12, side=nn)
            for v, l in ((.24, 2.5), (.52, 3.6), (.80, 3.0)): p = at(.62, v, 1); e = s.N(t0 + dt * .7, lo + (1 - lo) * v, sd); spike(k, p - e * .4, p + e * l * c + V((0, .9, 1.0)) * c, .72 * c, CORALL, n=6)
    def gallows(s, k, h, c):   # tiang patah berpalang miring dengan satu lentera besar
        z = s.z(.85); a, b = V((-3.5, h - 1.4, z - 1.2)), V((7.6, h + 1.2, z + 5.)); cyl(k, a, b, [(0, 0), (.34, 0), (.5, .3), (.40, 1), (0, 1)], FRAME2, n=8); o = a.lerp(b, .93); rope(k, [o, o - UP * (2.4 * c - .2 - .85 * c + 1.0)], .15, 5); rope(k, [a.lerp(b, .62), (0, s.mh[.85] - .8, z)], .1, 4)
        for q in (-.35, .35): p = V((0, h - .55 + q, z)); beam(k, p - V((1.1, .26, .62)), p + V((1.1, .26, .62)), 1.5, .24, ROPE, 'Trim')
        s.lamp(k, o - UP * (2.4 * c), c)
