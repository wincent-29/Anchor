# Kit model kapal Skeleton: lambung, buritan, rongga, tulang, tiang, layar, meriam. Dipakai skeleton_ship.py. Bentuk dasar: skeleton_ship_shape.py.
# Bahan: Hull = SkShipWood, Trim = SkShipTrim, Glow / Core / Aura = tanpa tekstur (di game: jendela, lentera, mata / kristal d4 / kristal redup d3).
import os
import common
from common import *
from skeleton_ship_shape import *
MATS.clear()
def _lit(n, c, e):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = e; return m
WOOD_TEX, TRIM_TEX = getattr(common, 'SHIP_TEX', ('SkShipWood', 'SkShipTrim'))   # faksi lain mengisi common.SHIP_TEX sebelum mengimpor kit ini
MATS.update(Hull=mat(WOOD_TEX, 0), Trim=mat(TRIM_TEX, 0), Glow=_lit('Glow', (.16, .62, .85), 1.05), Core=_lit('Core', (.10, .46, .66), .55), Aura=_lit('Aura', (.03, .13, .19), .3))
IRON, SAIL, SAIL2, BONE, BONED, ROPE, VOID, BRASS = range(8)
FRAME, FRAME2, UNDER, LIGHT, LIGHT2 = 5, 6, 7, 3, 4   # baris SkShipWood
YARD = dict(A=1.36, C=1.42, G=1.52, M=1.56)   # layar & palang ikut lebar lambung
UP = V((0, 1, 0)); X = V((1, 0, 0))
class SK(K):
    def uv(s, g, u, v, band): n, l = (8, 16.) if g == 'Hull' else (8, 8.); return (u / l, 1 - (band + min(max(v, .02), .98)) / n)
seam = lambda u, v, band: (u / 16, 1 - (band + min(max(v, .004), .996)) / 8)
def tris(k): return sum(len(f[0]) - 2 for g in k.f.values() for f in g)

# ---------- bentuk dasar
def bar(k, p, q, w, h, band, g='Hull', up=UP, end=1.):   # balok 6 muka tanpa bevel; w menyamping, h searah up
    p, q = V(p), V(q); a = (q - p).normalized(); up = V(up)
    if abs(a.dot(up)) > .95: up = X
    s = a.cross(up).normalized(); u = s.cross(a); L = (q - p).length; u0 = k.r.uniform(0, 8)
    A, B = [[c + (s * i * w / 2 + u * j * h / 2) * e for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for c, e in ((p, 1), (q, end))]
    for i in range(4): j = (i + 1) % 4; k.face(g, [A[i], A[j], B[j], B[i]], [k.uv(g, u0, .08, band), k.uv(g, u0, .92, band), k.uv(g, u0 + L, .92, band), k.uv(g, u0 + L, .08, band)], (A[i] + A[j]) / 2 - p)
    for E, d in ((A, -a), (B, a)): k.face(g, E, [k.uv(g, u0 + x * w, .2 + y * .6, band) for x, y in ((0, 0), (1, 0), (1, 1), (0, 1))], d)
def beam(k, p, q, w, h, band, g='Hull', up=UP, ch=None, end=1.):   # balok ber-bevel
    p, q = V(p), V(q); d = q - p; up = V(up); up = X if abs(d.normalized().dot(up)) > .95 else up; k.box((p + q) / 2, d, d.cross(up), d.length, w, h, band, g, ch=ch, taper=end)
def sweep(k, path, W, H, band, g='Hull', ch=.09, side=None, scale=None, smooth=False):   # balok menerus mengikuti garis; W searah `side`
    path = [V(p) for p in path]; rings = []; L = 0; x, y = W / 2, H / 2
    P = [(-x + ch, -y), (x - ch, -y), (x, -y + ch), (x, y - ch), (x - ch, y), (-x + ch, y), (-x, y - ch), (-x, -y + ch)]
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized(); w = V(side) if side else t.cross(UP).normalized(); w = (w - t * w.dot(t)).normalized(); u = w.cross(t).normalized()
        if not side and u.y < 0: u = -u
        if i: L += (p - path[i - 1]).length
        e = scale[i] if scale else 1; rings.append((p, [p + (w * a + u * b) * e for a, b in P], L))
    for (c0, A, u0), (c1, B, u1) in zip(rings, rings[1:]):
        for i in range(8):
            j = (i + 1) % 8; big = i % 2 == 0; a, b = (.08, .92) if big else (.02, .08)
            k.face(g, [A[i], A[j], B[j], B[i]], [k.uv(g, u0, a, band), k.uv(g, u0, b, band), k.uv(g, u1, b, band), k.uv(g, u1, a, band)], (A[i] + A[j]) / 2 - c0, smooth)
    for q, (c, A, u) in ((0, rings[0]), (-1, rings[-1])): k.face(g, A, [k.uv(g, p[0] * .4, .5 + p[1] / max(W, H) * .8, band) for p in P], path[0] - path[1] if q == 0 else path[-1] - path[-2])
def cyl(k, p, q, prof, band, g='Hull', n=10, smooth=True, vert=True):   # prof = [(jari-jari, jarak 0..1 sepanjang p->q)]
    p, q = V(p), V(q); d = q - p; L = d.length; m = {a: len(f) for a, f in k.f.items()}; k.lathe((0, 0, 0), [(r, f * L) for r, f in prof], n, band, g, smooth, vert)
    R = UP.rotation_difference(d).to_matrix() if d.normalized().y > -.999 else Matrix.Rotation(math.pi, 3, 'X')
    for a, f in k.f.items(): f[m[a]:] = [([R @ V(e) + p for e in pts], uv, s) for pts, uv, s in f[m[a]:]]
rod = lambda k, p, q, r0, r1, band, g='Hull', n=8: cyl(k, p, q, [(0, 0), (r0, 0), (r1, 1), (0, 1)], band, g, n)
def rope(k, pts, r=.08, n=4):
    pts = [V(p) for p in pts]; L = 0; R = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); a = d.cross(UP if abs(d.y) < .9 else X).normalized(); b = d.cross(a); L += (p - pts[i - 1]).length if i else 0
        R.append((p, [p + (a * math.cos(2 * math.pi * q / n) + b * math.sin(2 * math.pi * q / n)) * r for q in range(n)], L))
    for (c, A, u0), (_, B, u1) in zip(R, R[1:]):
        for q in range(n): j = (q + 1) % n; k.face('Trim', [A[q], A[j], B[j], B[q]], [k.uv('Trim', u0 * 1.4, q / n, ROPE), k.uv('Trim', u0 * 1.4, (q + 1) / n, ROPE), k.uv('Trim', u1 * 1.4, (q + 1) / n, ROPE), k.uv('Trim', u1 * 1.4, q / n, ROPE)], (A[q] + A[j]) / 2 - c, True)
def slab(k, pts, w, band, g='Hull'):   # lempeng tegak di x = 0 dari titik (y, z), tebal w
    n = len(pts); c = sum((V((0, y, z)) for y, z in pts), V((0, 0, 0))) / n
    for s in (-1, 1): k.face(g, [V((s * w / 2, y, z)) for y, z in pts], [k.uv(g, z, (y * .7) % 1, band) for y, z in pts], V((s, 0, 0)))
    for i in range(n):
        (y0, z0), (y1, z1) = pts[i], pts[(i + 1) % n]; m = V((0, (y0 + y1) / 2, (z0 + z1) / 2)); k.face(g, [V((-w / 2, y0, z0)), V((w / 2, y0, z0)), V((w / 2, y1, z1)), V((-w / 2, y1, z1))], [k.uv(g, *q, band) for q in ((0, .1), (0, .9), (1, .9), (1, .1))], m - c)
def grid(k, F, nu, nv, band, g, out, uvf=None, smooth=True):   # permukaan F(i, j)
    for i in range(nu):
        for j in range(nv): c = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)); k.face(g, [V(F(*q)) for q in c], [uvf(*q) if uvf else k.uv(g, q[0] * .8, q[1] / nv, band) for q in c], out, smooth)

class Model(Shape):
    def __init__(s, key, holes, depth, NT=44):
        Shape.__init__(s, **SPEC[key]); s.key = key; s.k = K_[key]; s.sternrows(); s.nc = max(1, round(s.hq / 1.25)); s.holes = holes; s.depth = depth; s.slots = dict(Crew=[], Muzzle=[], Lantern=[], Window=[], Core=[])
        cut = {q for L in holes.values() for _, a, b in L for q in (a, b)}
        s.ts = sorted({0, .006, .016, s.tq, 1} | cut | {i / NT for i in range(1, NT) if min((abs(i / NT - c) for c in cut | {s.tq}), default=1) > .006})
        s.QD = (s.top(.80 if key == 'C' else .76 if key == 'G' else .74) + dict(C=.5, G=1.8, M=2.8)[key]) if s.hq else s.D
    def H(s, y): return y * s.k['y']   # tinggi (dari air) & jarak tiang satuan rev 3 -> ukuran sekarang
    def Z(s, z): return z * s.k['z']
    def total(s, t, castle): return s.top(t) + (s.ch(t) if castle else 0)
    # ---- kulit luar, dinding dalam pagar, tutup pagar, lis
    def hull(s, k):
        ts = s.ts; nt = len(ts); mid = lambda a, b: V((0, s.D * .55, s.z((a + b) / 2)))
        for sd in (-1, 1):
            H = s.holes.get(sd, []); gone = {(i, j) for j, a, b in H for i in range(nt - 1) if a - 1e-6 <= ts[i] and ts[i + 1] <= b + 1e-6}
            for i in range(nt - 1):
                a, b = ts[i], ts[i + 1]
                for j in range(NB):
                    if (i, j) in gone: continue
                    c = ((a, j), (b, j), (b, j + 1), (a, j + 1)); P = [V(s.P(t, q / NB, sd)) for t, q in c]; o = sum(P, V((0, 0, 0))) / 4 - mid(a, b); o.z = 0
                    y = P[0].y + P[2].y; band = UNDER if y < .1 else (0, 2, 1)[(j * 2 + (i + j * 3) // 9) % 3]; k.face('Hull', P, [seam(s.z(t) + j * 3.7, q - j, band) for t, q in c], o if a > .3 and o.length > .05 else V((sd, 0, -.7)), True)
                castle = s.hq and a >= s.tq - 1e-6
                if castle:
                    for m in range(s.nc): f, g = m / s.nc, (m + 1) / s.nc; c = ((a, f), (b, f), (b, g), (a, g)); k.face('Hull', [V(s.C(t, q, sd)) for t, q in c], [seam(s.z(t) + m * 4.3, (q - f) * s.nc, (2, 0, 1)[m % 3]) for t, q in c], V((sd, .1, 0)), True)
                if True:   # sisi dalam pagar; di haluan yang tumpul digeser ke belakang supaya tidak menempel kulit luar
                    y0 = (s.QD if castle else s.D) - .12
                    for r in range(2):
                        def q(t, f): h = s.total(t, castle); lo = min(y0, h - .1); y = lo + (max(h, y0) - lo) * f; x, z = s.edge(t, y) if castle or t < s.tq - 1e-6 or y > s.top(t) else (s.P(t, s.b(t, y), 1)[0], s.P(t, s.b(t, y), 1)[2]); return V((sd * max(0, x - .45), y, z + .4 * clamp((.03 - t) / .03)))
                        c = ((a, r / 2), (b, r / 2), (b, r / 2 + .5), (a, r / 2 + .5)); k.face('Hull', [q(*e) for e in c], [seam(s.z(t) + r * 5, (f - r / 2) * 2, (2, 0)[r]) for t, f in c], V((-sd, 0, 0)), True)
                        if min(s.total(t, castle) for t in (a, b)) < y0: k.face('Hull', [q(*e) + V((sd * .06, 0, 0)) for e in c], [seam(s.z(t) + r * 5, (f - r / 2) * 2, (2, 0)[r]) for t, f in c], V((sd, 0, 0)), True)   # lengkung depan geladak belakang lebih rendah dari lantainya: sisi luar juga terlihat
            cap = lambda F, T: [V(F(t)) + V((-sd * .2, .1, 0)) for t in T]
            nose = [.0008, .0025]; low = nose + [t for t in ts if .006 <= t <= s.tq + 1e-6]; sweep(k, cap(lambda t: s.P(t, 1, sd), low), .95, .44, FRAME)
            if s.hq:
                up = [t for t in ts if t >= s.tq - 1e-6]; sweep(k, cap(lambda t: s.C(t, 1, sd), up), .95, .44, FRAME); x, y, z = s.P(s.tq, 1, sd); beam(k, (x - sd * .2, s.D - .2, z), (x - sd * .2, y + s.ch(s.tq) + .55, z), 1.6, .8, FRAME2, up=(0, 0, 1))
            for d, w, h in ((s.rail + .5, .52, .56), (s.rail + .5 + .30 * s.D - dict(M=.4, G=.55).get(s.key, 0), .44, .38)): sweep(k, [s.P(t, s.b(t, s.top(t) - d), sd, .04) for t in nose + [t for t in ts if t >= .006]], w, h, FRAME2)
            if H: s.niche(k, sd, H, gone)
        # linggi, lunas, sirip, daun kemudi
        ps = [s.stem(s.top(0) + .9, 0)] + [V(s.P(0, 1 - q / 6, 0)) for q in range(6)] + [V((0, s.keel(q / 40) - .15, s.z(q / 40))) for q in range(0, 11)] + [V((0, -s.draft - .15, s.z(.902)))]; ps[0].z = ps[1].z - .15; sweep(k, ps, 1., 1.1, FRAME, side=X)
        slab(k, [(-s.draft - .3, s.z(.74))] + [(s.keel(.74 + .175 * i / 6) + .5, s.z(.74 + .175 * i / 6)) for i in range(7)] + [(-s.draft - .3, s.z(.911))], .7, UNDER)
        y1 = s.keel(.955) + .5; slab(k, [(-s.draft, s.z(.924)), (y1, s.z(.924)), (y1, s.z(.965)), (-s.draft * .3, s.z(.976)), (-s.draft, s.z(.986))], .45, FRAME2)
        for f in (.25, .75): y = -s.draft + (y1 + s.draft) * f - .3; bar(k, (0, y, s.z(.905)), (0, y, s.z(.952)), .95, .3, IRON, 'Trim')
        s.stern_wall(k)
    def niche(s, k, sd, H, gone):   # rongga di balik papan bolong: tebal papan, kulit dalam, dinding gelap
        ts = s.ts; J0, J1 = min(h[0] for h in H), max(h[0] for h in H) + 1; T0, T1 = min(h[1] for h in H), max(h[2] for h in H); I = [i for i in range(len(ts) - 1) if T0 - 1e-6 <= ts[i] and ts[i + 1] <= T1 + 1e-6]; d = -s.depth; e = -.38
        Q = lambda t, j, o: V(s.P(t, j / NB, sd, o)); vu = lambda u, v: k.uv('Trim', u, v, VOID)
        for i in I:
            a, b = ts[i], ts[i + 1]; zz = (s.z(a), s.z(b))
            for j in range(J0, J1):
                k.face('Trim', [Q(a, j, d), Q(b, j, d), Q(b, j + 1, d), Q(a, j + 1, d)], [vu(zz[0], .1), vu(zz[1], .1), vu(zz[1], .9), vu(zz[0], .9)], V((sd, 0, 0)), True)
                if (i, j) not in gone: k.face('Hull', [Q(a, j, e), Q(b, j, e), Q(b, j + 1, e), Q(a, j + 1, e)], [seam(z, v, UNDER) for z, v in ((zz[0], 0), (zz[1], 0), (zz[1], 1), (zz[0], 1))], V((-sd, 0, 0)), True); continue
                for (di, dj), (p, q), n in (((-1, 0), ((a, j), (a, j + 1)), (0, 0, 1)), ((1, 0), ((b, j), (b, j + 1)), (0, 0, -1)), ((0, -1), ((a, j), (b, j)), (0, 1, 0)), ((0, 1), ((a, j + 1), (b, j + 1)), (0, -1, 0))):
                    if (i + di, j + dj) in gone: continue
                    k.face('Hull', [Q(*p, 0), Q(*q, 0), Q(*q, e), Q(*p, e)], [seam(p[0] * s.L, .1, FRAME2), seam(q[0] * s.L + (.8 if di else 0), .1, FRAME2), seam(q[0] * s.L + (.8 if di else 0), .5, FRAME2), seam(p[0] * s.L, .5, FRAME2)], V(n))
            for j, n in ((J0, 1), (J1, -1)): k.face('Trim', [Q(a, j, e), Q(b, j, e), Q(b, j, d), Q(a, j, d)], [vu(zz[0], .1), vu(zz[1], .1), vu(zz[1], .9), vu(zz[0], .9)], V((0, n, 0)))
        for t, n in ((T0, 1), (T1, -1)):
            for j in range(J0, J1): k.face('Trim', [Q(t, j, e), Q(t, j + 1, e), Q(t, j + 1, d), Q(t, j, d)], [vu(0, .1), vu(0, .9), vu(2, .9), vu(2, .1)], V((0, 0, n)))
    def stern_wall(s, k):   # buritan cembung: papan melintang, sisi dalam, lis, tiang sudut
        R = s.rows[:NB + 1] + [s.C(1, (m + 1) / s.nc, 1) for m in range(s.nc if s.hq else 0)]; N = 8
        for j, (p, q) in enumerate(zip(R, R[1:])):
            band = UNDER if q[1] < .3 else (0, 2, 1)[j % 3]
            for i in range(N): a, b = 2 * i / N - 1, 2 * (i + 1) / N - 1; c = ((a, p, 0), (b, p, 0), (b, q, 1), (a, q, 1)); k.face('Hull', [V(s.S(u * r[0], r[1])) for u, r, _ in c], [seam(u * r[0] + j * 5, v, band) for u, r, v in c], V((0, -.1, 1)), True)
        y0, y1 = s.QD - .1, R[-1][1]; q = lambda u, f: V(s.S(u * (s.sw(y0 + (y1 - y0) * f) - .45), y0 + (y1 - y0) * f, -.5))
        for f in (0, .5):
            for i in range(N): a, b = 2 * i / N - 1, 2 * (i + 1) / N - 1; c = ((a, f), (b, f), (b, f + .5), (a, f + .5)); k.face('Hull', [q(*e) for e in c], [seam(e[0] * 6, (e[1] - f) * 2, 0) for e in c], V((0, 0, -1)), True)
        ze = s.edge(1, s.QD)[1] - 1.   # buritan cembung: lantai diteruskan sampai dinding dalamnya
        for i in range(N): A, B = q(2 * i / N - 1, 0), q(2 * (i + 1) / N - 1, 0); P = [V((p.x, s.QD - .14, z)) for p, z in ((A, ze), (B, ze), (B, B.z + .2), (A, A.z + .2))]; k.face('Hull', P, [seam(p.z, .5, LIGHT) for p in P], UP)
        w = R[-1][0] + .25; sweep(k, [V(s.S(w * i / 5, y1, -.18 if abs(i) < 5 else .1)) + V((0, .16, 0)) for i in range(-5, 6)], 1.05, .5, FRAME, side=(0, 0, 1))
        for sd in (-1, 1): sweep(k, [V((sd * (r[0] + .02), r[1], r[2] + .02)) for r in R], .62, .62 if sd < 0 else .86, FRAME2, side=X)
    def window(s, k, y0, y1, frac, nx, arch=.18):   # SATU jendela besar melengkung di buritan
        y0, y1 = y0 * s.k['w'], y1 * s.k['w']
        ym = (y0 + y1) / 2; hw = s.sw(y0) * frac; H = y1 - y0; top = lambda u: y1 - arch * H * u * u; F = lambda u, v, o: V(s.S(u * hw, y0 + (top(u) - y0) * v, o)); n = (F(0, 1, 0) - F(0, 0, 0)).cross(V((-1, 0, 0))).normalized(); n = n if n.z > 0 else -n
        grid(k, lambda i, j: F(i / 5 - 1, j / 2, .14), 10, 2, 0, 'Glow', n)
        path = [F(i / 5, 0, .16) for i in range(0, 6)] + [F(1, .5, .16)] + [F(1 - i / 5, 1, .16) for i in range(0, 11)] + [F(-1, .5, .16)] + [F(-1 + i / 5, 0, .16) for i in range(0, 6)]; e = .34 + H * .035; sweep(k, path, .9, e, FRAME, side=n)
        for i in range(1, nx): u = 2 * i / nx - 1; sweep(k, [F(u, v, .16) for v in (0, .5, 1)], .62, .17 + H * .012, FRAME2, side=n, ch=.04)
        for v in ((.36, .7) if H > 4 else (.52,)): sweep(k, [F(i / 5, v, .20) for i in range(-5, 6)], .2, .15 + H * .01, FRAME2, side=n, ch=.03)
        sweep(k, [V(s.S(hw * 1.12 * i / 5, y0 - e * .5 - .2, .28)) for i in range(-5, 6)], 1.1, .4, FRAME, side=n); s.slots['Window'].append(tuple(F(0, .5, 1.5)))
    # ---- geladak
    def deck(s, k, y, t0, t1, w=1.5):
        tab = []
        for i in range(61): t = t0 + (t1 - t0) * i / 60; x, z = s.edge(t, y); tab.append((z, max(0, x - .3)))
        mx = max(h for _, h in tab); n = 2 * round(mx / w); w = 2 * mx / n
        def cross(x, L):
            for (za, a), (zb, b) in zip(L, L[1:]):
                if a >= x: return za
                if b >= x: return za + (zb - za) * (x - a) / (b - a)
            return L[-1][0]
        pk = max(range(61), key=lambda i: tab[i][1])
        for i in range(n):
            x0, x1 = -mx + w * i, -mx + w * (i + 1); s_ = 1 if x0 + x1 > 0 else -1; a, b = sorted((abs(x0), abs(x1))); xs = [a + (b - a) * q / 6 * .999 for q in range(7)]
            fr = [(s_ * x, cross(x, tab[:pk + 1])) for x in xs]; bk = [(s_ * x, cross(x, tab[pk:][::-1])) for x in xs]; lo, hi = max(z for _, z in fr), min(z for _, z in bk); m = lo + (hi - lo) * k.r.uniform(.3, .7)
            for poly, bd in ((fr + [(s_ * b, m), (s_ * a, m)], 3 + i % 2), ([(s_ * a, m), (s_ * b, m)] + bk[::-1], 4 - i % 2)): k.face('Hull', [V((x, y, z)) for x, z in poly], [seam(z + i * 2.3, (x - x0) / w, bd) for x, z in poly], UP)
    def bulkhead(s, k):   # dinding depan geladak belakang + pintu, tangga, pagar
        t, y0, y1 = s.tq, s.D, s.QD; z = s.z(t) + .25; hw = lambda y: s.edge(t, min(y, s.top(t)))[0] - .5; n = max(2, round((y1 - y0) / 1.1))
        for j in range(n): a, b = y0 + (y1 - y0) * j / n, y0 + (y1 - y0) * (j + 1) / n; P = [V((-hw(a), a, z)), V((hw(a), a, z)), V((hw(b), b, z)), V((-hw(b), b, z))]; k.face('Hull', P, [seam(p.x + j * 5, v, j % 3) for p, v in zip(P, (0, 0, 1, 1))], V((0, 0, -1)))
        h = min(4.4, y1 - y0 - .55); beam(k, (0, y0 - .1, z), (0, y0 + h, z), 2.4, .5, UNDER, up=(0, 0, 1)); w = hw(y1) - .1
        for x in (-1.35, 1.35): beam(k, (x, y0 - .1, z - .1), (x, y0 + h + .2, z - .1), .4, .75, FRAME, up=(0, 0, 1))
        beam(k, (-1.7, y0 + h + .15, z - .12), (1.7, y0 + h + .15, z - .12), .95, .4, FRAME2); beam(k, (.45 - w, y1 - .02, z - .1), (w - .45, y1 - .02, z - .1), .78, .55, FRAME)
        for x in [w * q for q in (-.86, -.58, -.26, .26, .58, .86)]: bar(k, (x, y1 + .1, z), (x, y1 + 2.3, z), .3, .3, FRAME2, up=(0, 0, 1))
        for q in (-1, 1): beam(k, (q * w * .24, y1 + 2.4, z), (q * w, y1 + 2.4, z), .5, .3, FRAME)
        x = w * .62; m = max(3, round((y1 - y0) / 1.1)); L = (y1 - y0) * .8
        for g in (-.9, .9): bar(k, (x + g, y0, z - L - .5), (x + g, y1 - .3, z - .7), .22, .5, FRAME)
        for i in range(m): f = (i + .6) / m; bar(k, (x - .8, y0 + (y1 - y0) * f - .15, z - .6 - L * (1 - f)), (x + .8, y0 + (y1 - y0) * f - .15, z - .6 - L * (1 - f)), .7, .18, LIGHT)
    def hatch(s, k, t, w, l):
        w, l = w * s.k['x'], l * s.k['z']; y, z = s.D, s.z(t); k.face('Trim', [V((a * w / 2, y + .12, z + b * l / 2)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [k.uv('Trim', a, b, VOID) for a, b in ((0, .1), (1, .1), (1, .9), (0, .9))], UP)
        for q in (-1, 1): beam(k, (q * w / 2, y + .2, z - l / 2 - .2), (q * w / 2, y + .2, z + l / 2 + .2), .45, .84, FRAME); beam(k, (-w / 2 + .2, y + .16, z + q * l / 2), (w / 2 - .2, y + .18, z + q * l / 2), .42, .62, FRAME2)
        for i in range(1, 4): bar(k, (-w / 2 + w * i / 4, y + .2, z - l / 2), (-w / 2 + w * i / 4, y + .2, z + l / 2), .16, .34, LIGHT2); bar(k, (-w / 2, y + .16, z - l / 2 + l * i / 4), (w / 2, y + .16, z - l / 2 + l * i / 4), .16, .2, LIGHT2)
    def wheel(s, k, t, c=1.):
        y, z = s.QD, s.z(t); beam(k, (0, y, z), (0, y + 2.9 * c, z), .5, .9, FRAME, up=(0, 0, 1)); o = V((0, y + 2.7 * c, z + .75)); rod(k, o - V((0, 0, .7)), o + V((0, 0, .3)), .34 * c, .34 * c, FRAME2)
        sweep(k, [o + V((math.cos(2 * math.pi * i / 14), math.sin(2 * math.pi * i / 14), 0)) * 1.4 * c for i in range(15)], .42, .4, LIGHT2, side=(0, 0, 1), ch=.05)
        for i in range(8): d = V((math.cos(i * math.pi / 4 + .39), math.sin(i * math.pi / 4 + .39), 0)); bar(k, o + d * .2, o + d * 2.15 * c, .17, .17, FRAME, up=(0, 0, 1))
    def patch(s, k, sd, t, y, n, w):   # papan tambalan dipaku, mengikuti lengkung lambung
        y *= s.k['c']
        for j in range(n):
            e = k.r.uniform(-.8, .8) / s.L; d = w * k.r.uniform(.8, 1.15) / s.L; yy = y + j * 1.25; tl = k.r.uniform(-.12, .12); f = lambda q, o: V(s.P(t + e + d * q, s.b(t + e + d * q, yy + tl * q), sd, o)); up = V(s.P(t, s.b(t, yy + .5), sd)) - V(s.P(t, s.b(t, yy - .5), sd))
            sweep(k, [f(q, .12) for q in (-1, 0, 1)], .95, .5, LIGHT + j % 2, side=up, ch=.05)
            for q in (-.8, .8): a, b = f(q, .3), f(q, .52); bar(k, a, b, .26, .26, IRON, 'Trim')
    # ---- tulang
    def rib(s, k, t, sd, b0, w, horn, out=.36, b1=1., m=BONE):
        w, horn = w * s.k['c'], horn * s.k['c']; N = 8; ps = [V(s.P(t, b0 + (b1 - b0) * i / N, sd, out)) for i in range(N + 1)]; sc = [.55 + .45 * min(1, i / 3.5) for i in range(N + 1)]
        if horn: ps += [ps[-1] + V((sd * horn * .10, horn * .5, -.10 * horn)), ps[-1] + V((-sd * horn * .08, horn, -.38 * horn))]; sc += [.82, .3]
        sweep(k, ps, w * 1.05, w * 1.3, m, 'Trim', ch=w * .24, side=(1, 0, 0), scale=sc)
        for i in (3, 6): p, d = ps[i], (ps[i + 1] - ps[i - 1]).normalized() * w * .2; sweep(k, [p - d, p + d], w * 1.05 + .24, w * 1.3 + .24, BONED, 'Trim', ch=w * .24, side=(1, 0, 0))   # ruas sendi
    def beak(s, k, c, bone):   # d1-d2: linggi melengkung ke depan lalu bergelung
        c *= s.k['c']; y = s.top(0); band, g = (BONE, 'Trim') if bone else (FRAME2, 'Hull'); o = s.stem(y - 3. * c, 1.5 * c)
        ps = [s.stem(y - 5.4 * c, .1), s.stem(y - 4.2 * c, .55 * c)] + [o + V((0, a * c, b * c)) for a, b in ((0, 0), (.7, -1.15), (1.5, -2.0), (2.25, -2.35), (2.75, -2.05), (2.7, -1.5), (2.25, -1.4))]
        sweep(k, ps, max(1.5, 1.5 * c), 1.2 * c, band, g, ch=.2 * c, side=X, scale=[.85, .95, 1, .94, .86, .76, .66, .56, .42])
    def neck(s, k, c, y0, y1):   # d3-d4: tulang belakang memanjat linggi lalu hilang di bawah rahang kepala haluan
        c *= s.k['c']; ps = [s.stem(y0 + (y1 - y0) * i / 10, .62) for i in range(11)]
        L = [0]
        for p, q in zip(ps, ps[1:]): L.append(L[-1] + (q - p).length)
        def at(d):
            for i in range(len(ps) - 1):
                if d <= L[i + 1]: f = (d - L[i]) / (L[i + 1] - L[i]); return ps[i].lerp(ps[i + 1], f), (ps[i + 1] - ps[i]).normalized()
            return ps[-1], (ps[-1] - ps[-2]).normalized()
        sweep(k, ps, .5, .7 * c, BONED, 'Trim', ch=.1, side=X); n = round(L[-1] / (1.12 * c))
        for i in range(n):
            f = (i + .5) / n; g = c * (.82 + .3 * f); p, d = at(L[-1] * f); u = X.cross(d).normalized(); u = u if u.z < 0 else -u; h = L[-1] / n * .36
            beam(k, p - d * h, p + d * h, 1.4 * g, 1.1 * g, BONE, 'Trim', up=u, ch=.2 * g)
            bar(k, p + u * .45 * g, p + u * 1.2 * g + d * .3 * g, .3 * g, .5 * g, BONE, 'Trim', up=d, end=.45)
            for sd in (-1, 1): bar(k, p + X * sd * .5 * g, p + X * sd * 1.25 * g + d * .25 * g - u * .3 * g, .36 * g, .42 * g, BONE, 'Trim', up=d, end=.5)
    def core(s, k, sd, t0, y, c, g, n):   # inti kabut: gugusan kristal mengipas di atas ruas tulang, di dalam rongga lambung
        c, y = c * s.k['c'], y * s.k['c']
        for dz, h, r, l in ((0, 2.6, 1.15, 0), (-1.75, 2.15, .95, -.75), (1.8, 2.05, .95, .8), (-3.5, 1.5, .8, -1.05), (3.5, 1.6, .8, 1.05), (-5.2, 1., .62, -.8), (5.3, 1.05, .62, .85))[:n]:
            t = t0 + dz * c / s.L; x = s.P(t, s.b(t, y + h * c), 1)[0] - (2.1 if n > 5 else 1.5); shard(k, (sd * x, y + h * c, s.z(t)), h * c, r * c, (0, l * c), g)
        for i in range(-n // 2, n // 2 + 1):
            t = t0 + i * 1.55 * c / s.L; x = s.P(t, s.b(t, y), 1)[0] - (1.15 if n > 5 else .85); q = V((sd * x, y + .1 * c, s.z(t))); beam(k, q - V((0, 0, .55 * c)), q + V((0, 0, .55 * c)), .9 * c, .9 * c, BONED, 'Trim'); bar(k, q, q + V((0, 1.05 * c, .15 * c)), .34 * c, .5 * c, BONED, 'Trim', up=(0, 0, 1), end=.5)
    # ---- hiasan lambung bersama
    # ---- titik di kulit lambung: tepat pada muka bidang mesh, digeser sejauh o searah tegak lurusnya
    def N(s, t, b, sd):
        t = clamp(t); b = max(.03, min(b, .97)); p = V(s.P(min(t, .99), b, sd)); n = (V(s.P(min(t, .99) + .008, b, sd)) - p).cross(V(s.P(min(t, .99), b + .03, sd)) - p).normalized(); return n if n.x * sd > 0 else -n
    def Q(s, t, b, sd, o=0.):
        i = next((i for i in range(len(s.ts) - 2) if t <= s.ts[i + 1]), len(s.ts) - 2); a, c = s.ts[i], s.ts[i + 1]; j = max(0, min(int(b * NB), NB - 1)); f, g = (t - a) / (c - a), b * NB - j; P = lambda u, v: V(s.P(u, v / NB, sd))
        return (P(a, j) * (1 - f) + P(c, j) * f) * (1 - g) + (P(a, j + 1) * (1 - f) + P(c, j + 1) * f) * g + (s.N(t, b, sd) * o if o else V((0, 0, 0)))
    def anchor(s, k, c, a, sd):   # jangkar berkarat tergantung di haluan, bidangnya sejajar kulit lambung
        o = s.Q(*c, sd, .95); n = s.N(*c, sd); z = V((0, 1, 0)).cross(n).normalized(); u = n.cross(z).normalized(); u = u if u.y > 0 else -u; q = lambda x, y: o + z * x * a + u * y * a
        sweep(k, [q(0, 1.95), q(0, -1.75)], .44 * a, .44 * a, BONED, 'Trim', side=z); sweep(k, [q(-1.2, 1.25), q(1.2, 1.25)], .82 * a, .56 * a, FRAME, side=n)
        sweep(k, [q(1.75 * math.sin(g), -.3 - 1.55 * math.cos(g)) for g in [-1.25 + 2.5 * i / 10 for i in range(11)]], .54 * a, .46 * a, BONED, 'Trim', side=n)
        for g in (-1, 1): e = q(g * 1.66, -.72); d = z * g * .30 + u * .95; sweep(k, [e - d * .75 * a, e + d * .15 * a, e + d * .95 * a], 1.05 * a, .3 * a, BONED, 'Trim', side=n, scale=[.75, 1, .12], ch=.06)
        rope(k, [q(.40 * math.cos(g), 2.28 + .40 * math.sin(g)) for g in [i * math.pi / 4 for i in range(9)]], .11 * a, 5); rope(k, [q(0, 2.6), s.Q(c[0], 1.04, sd, .42), s.Q(c[0], 1.05, sd, -.8)], .13, 5)
    def embed(s, k, tmp):   # pindahkan muka dari `tmp`; yang sudah di dalam lambung dibuang supaya tidak muncul di geladak depan
        for g, fs in tmp.f.items():
            for pts, uv, sm in fs:
                Z = [s.skin(p.x, p.y) for p in pts]
                if all(p.z > z + .1 for p, z in zip(pts, Z)): continue
                k.f[g].append(([V((p.x, p.y, min(p.z, z + .5))) for p, z in zip(pts, Z)], uv, sm))
    # ---- meriam
    def port(s, k, c, t, y, z=1.):   # y dihitung dari geladak
        z *= s.k['g']; y = s.D + (y - s.D) * s.k['g']
        for sd in (-1, 1):
            q = lambda o, h=0, d=0: V(s.P(t + d / s.L, s.b(t + d / s.L, y + h), sd, o)); w = 1.05 * z; k.face('Trim', [q(.19, a * w, b * w) for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1))], [k.uv('Trim', a, b, VOID) for a, b in ((0, .1), (1, .1), (1, .9), (0, .9))], V((sd, 0, 0)))
            for d in (-1, 1): beam(k, q(.2, -w - .02, d * (w + .12)), q(.2, w + .02, d * (w + .12)), .34, .74, FRAME, up=X, ch=.05); beam(k, q(.24, d * (w + .1), -w - .55), q(.24, d * (w + .1), w + .55), .9, .3, FRAME2, ch=.05)
            a = q(.45, w + .3); bar(k, a, a + V((sd * 1.35 * z, .6 * z, 0)), 2.1 * w, .2, LIGHT); m = q(0); p = V((m.x - sd * 1.3 * z, m.y, m.z)); e = V((m.x + sd * 2.75 * z, m.y + .05, m.z)); r = lambda *f: [(a * z, b) for a, b in f]
            cyl(c, p, e, r((0, 0), (.2, 0), (.24, .04), (.6, .08), (.62, .3), (.55, .36), (.46, .84), (.62, .88), (.62, .97), (.52, 1), (.33, 1), (.33, .86), (0, .86)), IRON, 'Trim', 12, vert=False); s.slots['Muzzle'].append(tuple(e))
            if y - z > s.D - 1:   # kereta terlihat di dek
                x = m.x - sd * 1.5 * z
                for d in (-.5, .5): beam(c, (x - sd * .9 * z, s.D + .55, m.z + d * z), (x + sd * .75 * z, s.D + .55, m.z + d * z), .3, .75, FRAME)
                bar(c, (x - sd * .5 * z, s.D + .3, m.z - .85 * z), (x - sd * .5 * z, s.D + .3, m.z + .85 * z), .3, .3, FRAME2)
    # ---- tiang, tali, layar. Angin dari kiri: semua kain menggembung ke kanan (+x)
    def mast(s, k, t, h, r, broken=False):
        h, r = s.H(h), r * s.k['c']; s.mh[t] = h; z = s.z(t); y0 = s.QD if s.hq and t > s.tq else s.D; H = h - y0; cyl(k, (0, y0 - .3, z), (0, h, z), [(r, 0), (r * .9, .5), (r * .55, .995), (0 if not broken else r * .5, 1)], LIGHT2, n=10); cyl(k, (0, y0 - .02, z), (0, y0 + .9, z), [(r * 1.55, 0), (r * 1.55, .6), (r * 1.25, 1), (r * .9, 1)], FRAME, n=10, smooth=False)
        for f in (.34, .66): y = y0 + H * f; R = r * (1 - .2 * f * 1.4); cyl(k, (0, y, z), (0, y + .55, z), [(R * .9, 0), (R + .14 + .04 * (s.k['c'] > 1), .05), (R + .14 + .04 * (s.k['c'] > 1), .95), (R * .9, 1)], IRON, 'Trim', 10, vert=False)
        if broken:
            for a in range(5): q = a * 1.257; c = V((math.cos(q) * r * .3, h - .5, z + math.sin(q) * r * .3)); bar(k, c, c + V((math.cos(q) * .12, 1.1 + 1. * (a % 2) + .3 * a % .5, math.sin(q) * .12)), r * .42, r * .3, LIGHT, up=(0, 0, 1), end=.15)
    def nest(s, k, t, y, r):
        y, r = s.H(y), r * s.k['c']; cyl(k, (0, y, s.z(t)), (0, y + 1.9, s.z(t)), [(0, 0), (r * .72, 0), (r, .16), (r * 1.1, 1), (r * .95, 1), (r * .86, .22), (0, .22)], 0, n=10, smooth=False, vert=False); cyl(k, (0, y + 1.75, s.z(t)), (0, y + 2.15, s.z(t)), [(r * .9, 0), (r * 1.22, 0), (r * 1.22, 1), (r * .9, 1), (r * .9, 0)], FRAME, n=10, smooth=False, vert=False)
    def rail_pt(s, t, sd): return V(s.C(t, 1, sd) if s.hq and t > s.tq else s.P(t, 1., sd)) + V((-sd * .15, .25, 0))
    def shroud(s, k, t, y, dt):
        y = s.H(y)
        for sd in (-1, 1):
            E = [s.rail_pt(t + dt * (q + .3), sd) for q in range(3)]; a = V((sd * .35, y, s.z(t)))
            for e in E: rope(k, [a, e], .085, 4); beam(k, e - V((0, .12, 0)), e + V((0, .4, 0)), .34, .34, FRAME2, up=(0, 0, 1))
            n = max(4, round((a - E[1]).length / 2.6))
            for q in range(2, n): f = q / n; rope(k, [a + (e - a) * f for e in E], .06, 3)
    def band(s, i, j, nx, ny): return SAIL + (j // 2) % 2
    def ragged(s, r, n, tear, a, b, c): return [(r.uniform(tear * a, tear * b) if i % 2 else r.uniform(0, tear * c)) for i in range(n + 1)]   # tepi bawah layar
    def cloth(s, k, F, nx, ny, gone=(), flip=1, g='Trim', hem=SAIL):   # kain dua sisi; F(i, j) titik, panel mendatar bergantian
        G = [[V(F(i, j)) for j in range(ny + 1)] for i in range(nx + 1)]
        def nrm(i, j): a = G[min(i + 1, nx)][j] - G[max(i - 1, 0)][j]; b = G[i][min(j + 1, ny)] - G[i][max(j - 1, 0)]; n = a.cross(b); return n.normalized() * flip if n.length > 1e-6 else V((0, 0, 0))
        N = [[nrm(i, j) for j in range(ny + 1)] for i in range(nx + 1)]; W = max((G[nx][j] - G[0][j]).length for j in range(ny + 1)); E = {}
        for i in range(nx):
            for j in range(ny):
                for q, T in enumerate((((i, j), (i + 1, j), (i + 1, j + 1)), ((i, j), (i + 1, j + 1), (i, j + 1)))):
                    if (i, j, q) in gone: continue
                    if (G[T[1][0]][T[1][1]] - G[T[0][0]][T[0][1]]).cross(G[T[2][0]][T[2][1]] - G[T[0][0]][T[0][1]]).length < 1e-4: continue
                    band = s.band(i, j, nx, ny); U = [k.uv(g, a / nx * W + (j // 2) * 3, .03 + .94 * (b - j // 2 * 2) / 2, band) for a, b in T]; n = sum((N[a][b] for a, b in T), V((0, 0, 0)))
                    for a, b, o in ((T[0], T[1], T[2]), (T[1], T[2], T[0]), (T[2], T[0], T[1])): E.setdefault(frozenset((a, b)), []).append((a, b, o))
                    for sg in (1, -1): k.face(g, [G[a][b] + N[a][b] * sg * .035 for a, b in T], U, n * sg, True)
        for L in E.values():   # tepi kain ditutup supaya celah di antara dua sisinya tidak terlihat
            if len(L) > 1: continue
            (a, b), (c, d), (e, f) = L[0]; p, q, m, n = G[a][b], G[c][d], N[a][b] * .035, N[c][d] * .035
            if (p - q).length > .02 and min(m.length, n.length) > .01: k.face(g, [p + m, q + n, q - n, p - m], [k.uv(g, a, .03, hem), k.uv(g, a + .5, .03, hem), k.uv(g, a + .5, .06, hem), k.uv(g, a, .06, hem)], (p + q) / 2 - G[e][f])
        return G, N
    def tears(s, k, nx, ny, n, keep=None):
        out = set()
        for _ in range(n):
            for _ in range(40):
                i, j = k.r.randrange(2, nx - 3), k.r.randrange(1, ny - 2)
                if not keep or not keep(i, j): break
            out |= {(i, j, 0), (i, j, 1), (i + 1, j + 1, 1)} if k.r.random() < .5 else {(i, j, 1), (i, j + 1, 0), (i, j + 1, 1)} if j + 1 < ny - 1 else {(i, j, 0)}
        return out
    def square(s, k, rg, t, y, h, w0, w1, belly, tear=.2, holes=2, emblem=False, yaw=38):
        nx, ny = 18, 6 if h < 9 else 8; y, h = s.H(y), s.H(h); w0, w1, belly = w0 * YARD[s.key] * s.k['x'], w1 * YARD[s.key] * s.k['x'], belly * 1.15 * s.k['c']; c, n_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); zm = s.z(t); W = lambda x, y_, z: V((x * c - z * n_, y_, zm + x * n_ + z * c)); r = k.r
        cut = s.ragged(r, nx, tear, .55, 1.25, .25)
        def Fv(u, v, off=0): a = max(0, 1 - u * u); return W(u * (w0 + (w1 - w0) * v) / 2, y - h * v + h * .10 * a * v, -.95 - off - belly * (.35 + .65 * a) * math.sin(math.pi * min(v * .72 + .04, 1)))
        def F(i, j): v = j / ny; return Fv(2 * i / nx - 1, v - cut[i] * clamp((j - ny * .5) / (ny * .5)) ** 1.5)
        s.cloth(k, F, nx, ny, s.tears(k, nx, ny, holes, (lambda i, j: abs((i + .8) / nx - .5) < .3) if emblem else None))
        e = w0 / 2 + .9; q = .30 + h * .010; cyl(rg, W(-e, y + .28, -.95), W(e, y + .28, -.95), [(0, 0), (q * .6, 0), (q, .5), (q * .6, 1), (0, 1)], FRAME2, n=8)
        m = 7 if w0 > 12 * s.k['x'] else 5
        for i in range(m): x = (i / (m - 1) * 2 - 1) * w0 * .46; bar(rg, W(x - .12, y + .2, -.95), W(x + .12, y + .2, -.95), q * 2 + .3, q * 2 + .26, ROPE, 'Trim')
        for g in (-1, 1): rope(rg, [W(g * e * .85, y + .45, -.95), (0, min(y + 2.4, s.mh.get(t, 1e9) - .3), zm)], .075, 3)
        beam(rg, W(0, y + .28, -.95), W(0, y + .28, .3), .45, .45, IRON, 'Trim')
        if emblem:
            R = min(w0, h) * .29; pol = lambda a, r_: (r_ * math.cos(a), r_ * math.sin(a)); st = math.pi / 8; mp = lambda p, o: Fv(p[0] * R * 2 / w0, .43 - p[1] * R / h, o)
            def quad(a, b, c_, d, o, m=3, band=BONE, g='Trim'):   # dua sisi: dari samping punggungnya terlihat
                grid(k, lambda i, j: mp(((a[0] * (1 - i / m) + b[0] * i / m) * (1 - j) + (d[0] * (1 - i / m) + c_[0] * i / m) * j, (a[1] * (1 - i / m) + b[1] * i / m) * (1 - j) + (d[1] * (1 - i / m) + c_[1] * i / m) * j), o), m, 1, band, g, W(0, 0, -1) - W(0, 0, 0))
                grid(k, lambda i, j: mp(((a[0] * (1 - i / m) + b[0] * i / m) * (1 - j) + (d[0] * (1 - i / m) + c_[0] * i / m) * j, (a[1] * (1 - i / m) + b[1] * i / m) * (1 - j) + (d[1] * (1 - i / m) + c_[1] * i / m) * j), o - .06), m, 1, band, g, W(0, 0, 1) - W(0, 0, 0))
            s.emblem(quad, pol)
    def emblem(s, quad, pol):   # d4: roda kemudi patah, sama dengan di punggung Bone Warden
        st = math.pi / 8
        for g in range(16):
            if g not in (1, 2, 3): quad(pol(g * st, .64), pol(g * st + st, .64), pol(g * st + st, .88), pol(g * st, .88), .30, 1)
        for g in range(8):
            a = g * math.pi / 4 + .39; L = .5 if g in (0, 1) else 1.18; w = .08; d = lambda r_, q_: (r_ * math.cos(a) - q_ * math.sin(a), r_ * math.sin(a) + q_ * math.cos(a)); quad(d(.1, -w), d(L, -w * 1.3), d(L, w * 1.3), d(.1, w), .44, 4)
        for g in range(4): a = g * math.pi / 2; quad(pol(a, .28), pol(a + math.pi / 4, .28), pol(a + math.pi / 2, .28), (0, 0), .60, 1)
    def side(s, k, rg, a0, a1, b0, b1, belly, tear=.14, holes=1, spar=False):
        belly *= s.k['c']; a0, a1, b0, b1 = map(V, (a0, a1, b0, b1)); nx, ny = 10, 10; r = k.r
        foot = s.ragged(r, nx, tear, .5, 1.2, .25); lee = [(r.uniform(tear * .4, tear) if j % 2 else 0) for j in range(ny + 1)]; foot[nx] = lee[ny] = 0; foot[nx - 1] *= .5   # sudut tempat tali tetap utuh
        def F(i, j): v = j / ny; v -= foot[i] * clamp((v - .6) / .4) ** 1.5; u = i / nx; u -= lee[j] * clamp((u - .6) / .4) ** 1.5 * v; p = (a0 + (a1 - a0) * v) * (1 - u) + (b0 + (b1 - b0) * v) * u; return p + V((belly * math.sin(math.pi * u) * math.sin(math.pi * (.12 + .78 * v)), 0, 0))
        s.cloth(k, F, nx, ny, s.tears(k, nx, ny, holes))
        if spar:
            for p, q, e in ((a0 + V((0, .3, -.4)), b0 + V((0, .3, 0)), .08), (a1 - V((0, .45, .4)), b1 - V((0, .45, 0)), .1)): cyl(rg, p, q + (q - p) * e, [(0, 0), (.34, 0), (.36, .3), (.22, 1), (0, 1)], FRAME2, n=8)
        else: rope(rg, [b1, s.rail_pt(clamp((b1.z + 2.5) / s.L + .5), 1)], .075, 3)
    def bowsprit(s, k, l, up, c):
        l, up, c = s.Z(l), s.H(up), c * s.k['c']
        x, y, z = s.P(0, 1, 0); s.nose = V((0, y, z)); p, q = V((0, y - .1, z + l * .24)), V((0, y + up, z - l)); s.tip = q; s.sprit = lambda d: p.y + (q.y - p.y) * (d + l * .24) / (l * 1.24); cyl(k, p, q, [(0, 0), (c * .58, 0), (c * .5, .4), (c * .3, 1), (0, 1)], LIGHT2, n=10)
        for f in (.42, .72): m = p + (q - p) * f; d = (q - p).normalized() * .25; cyl(k, m - d, m + d, [(c * .4, 0), (c * .5 + .13, .05), (c * .5 + .13, .95), (c * .4, 1)], IRON, 'Trim', 10, vert=False)
        for sd in (-1, 1): beam(k, s.P(.03, 1, sd, -.3), s.P(.03, 1, 0) + V((0, .6, 0)) if 0 else V((sd * .25 * c, y + .55 * c, s.P(.03, 1, 0)[2])), .5 * c, .4 * c, FRAME)
    def jibs(s, k, rg, t, tops, belly):
        z = s.z(t); n = len(tops); tops = [s.H(y) for y in tops]
        for i, y in enumerate(tops):
            f = 1 - i * (.72 / n if n > 1 else 0); tack = s.nose + (s.tip - s.nose) * f + V((0, .45, 0)); mp = V((0, y, z - .7)); rope(rg, [mp, tack], .085, 4); lo = V((0, -.24, .1)); head = mp + (tack - mp) * (.17 if n > 1 else .12) + lo; foot = mp + (tack - mp) * .97 + lo
            clew = V((1.2, foot.y + (y - foot.y) * .03, foot.z + (z - foot.z) * (.72 if n > 1 else .80))); s.side(k, rg, head, foot, head + V((0, -.3, .25)), clew, belly, holes=i % 2, tear=.11)
    def flag(s, k, t, y, c):
        y, c = s.H(y), c * s.k['c']
        z = s.z(t); d = V((.5, 0, .86)); F = lambda i, j: V((0, y + 2.2 * c - 2.0 * c * j / 2 * (1 - .12 * i), z)) + d * (.25 + i * .95 * c * (1 - .28 * (j == 1) * (i == 5) - .1 * (j == 2))) + V((.86, 0, -.5)) * .3 * c * math.sin(i * 1.3)
        s.cloth(k, F, 5, 2)
    def lantern(s, k, c):   # satu lentera di tengah pagar buritan
        c *= s.k['c']; a = V(s.S(0, s.rows[-1][1], -.1)) + V((0, .3, 0)); m = a + V((0, 1.5 * c, .9 * c)); beam(k, a, m, .36 * c, .36 * c, IRON, 'Trim'); s.lamp(k, m + V((0, .95 * c, 0)), c)
    def lamp(s, k, o, c):   # badan lentera, pusat kacanya di o
        o = V(o); x, y, z = o
        k.box((x, y, z), UP, X, 1.35 * c, 1. * c, 1. * c, 0, 'Glow', ch=.05)
        for h, w, t_ in ((-.8, 1.75, .24), (.78, 1.7, .2)): k.box((x, y + h * c, z), UP, X, t_ * c, w * c, w * c, IRON, 'Trim', ch=.05)
        for a_ in (-1, 1):
            for b in (-1, 1): bar(k, (x + a_ * .56 * c, y - .75 * c, z + b * .56 * c), (x + a_ * .56 * c, y + .75 * c, z + b * .56 * c), .2 * c, .2 * c, IRON, 'Trim', up=(0, 0, 1))
        cyl(k, (x, y + .86 * c, z), (x, y + 1.6 * c, z), [(1.02 * c, 0), (.3 * c, .7), (.16 * c, 1), (0, 1)], IRON, 'Trim', 4, False, False); s.slots['Lantern'].append(tuple(o))
def shell(k, at, R, th0, th1, tilt, band, g, nt=7, np_=20, flip=1):   # potongan bola gepeng: th = sudut dari atas, ph = dari depan (-z)
    at = V(at); ca, sa = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    def f(th, ph, e=1.): a, p = math.radians(th), math.radians(ph); X_, Y, Z = R[0] * e * math.sin(a) * math.sin(p), R[1] * e * math.cos(a), -R[2] * e * math.sin(a) * math.cos(p); return at + V((X_, Y * ca + Z * sa, Z * ca - Y * sa))
    for i in range(nt):
        for j in range(np_):
            P = [f(th0 + (th1 - th0) * a / nt, 360 * b / np_) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]; m = sum(P, V((0, 0, 0))) / 4
            if (P[0] - P[3]).length < 1e-4: P = P[:3]
            elif (P[1] - P[2]).length < 1e-4: P = [P[0], P[1], P[3]]
            k.face(g, P, [k.uv(g, (j + (a in (2, 3))) * .55, (i + (a in (1, 2))) / nt, band) for a in range(len(P))], (m - at) * flip, True)
    return f
def shard(k, c, h, r, lean, g): c = V(c); l = V((lean[0], 0, lean[1])); cyl(k, c - UP * h - l, c + UP * h + l, [(0, 0), (r, .4), (r * .85, .66), (0, 1)], 0, g, 6, False)
# kepala haluan = kepala Skeleton yang sudah disetujui, tekstur atlasnya dipetakan ke baris SkShipTrim
CELL = dict(zip(range(16), (BONE, BONED, BONE, VOID, BRASS, IRON, IRON, IRON, BRASS, SAIL, SAIL, SAIL, ROPE, ROPE, SAIL, BRASS)))
def figurehead(k, s, tier, at, c, tilt=0, flat=.72):   # `at` = tengah tengkorak; separuh belakangnya terbenam di haluan. flat = kepipihan depan-belakang
    c *= s.k['c']
    with bpy.data.libraries.load(f'{os.path.dirname(os.path.abspath(__file__))}/../Skeleton_d{tier}.blend') as (a, b): b.objects = [n for n in a.objects if n in ('Head', 'Head_Glow')]
    obs = {o.name.split('.')[0]: o for o in b.objects}; P = [o.matrix_world @ v.co for o in (obs['Head'],) for v in o.data.vertices]; lo, hi = [[f(p[i] for p in P) for i in range(3)] for f in (min, max)]
    T = Matrix.Rotation(math.radians(tilt), 3, 'X'); org = V((0, lo[1] * .55 + hi[1] * .45, lo[2] * .62 + hi[2] * .38)); conv = lambda q: V(at) + T @ (V((q.x, q.z - org.z, -(q.y - org.y) * flat)) * c)
    # bagian kecil digeser sedikit: jarak antarmukanya cukup untuk kepala 1 stud, tetapi bertumpuk setelah diperbesar
    me = obs['Head'].data; par = list(range(len(me.vertices))); mv = {}; G = {}
    def fd(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for e in me.edges: par[fd(e.vertices[0])] = fd(e.vertices[1])
    for v in me.vertices: G.setdefault(fd(v.index), []).append(v.index)
    for L in G.values():
        Q = [conv(obs['Head'].matrix_world @ me.vertices[i].co) for i in L]; w, h = [max(q[a] for q in Q) - min(q[a] for q in Q) for a in (0, 1)]
        d = V((0, 0, -.15)) if len(L) == 36 else V((0, -.07, .05)) if len(L) == 8 and h < .12 * c and w > .2 * c else None if len(L) == 8 and h > .12 * c else V((0, 0, -.2)) if len(L) == 16 and w < .12 * c else V((0, 0, .06)) if len(L) == 76 else V((0, 0, 0))   # rongga mata, hidung, & gigi maju; alas duri mahkota turun; lis tudung mundur
        d = d * s.k['c'] if d is not None else d
        m = sum(Q, V((0, 0, 0))) / len(Q); e = -.08 if len(L) == 36 else 0   # rongga mata juga dikecilkan sedikit dari cincinnya
        for i, q in zip(L, Q): mv[i] = d + V(((q.x - m.x) * e, (q.y - m.y) * e, 0)) if d is not None else V((q.x * .15, 0, -.12))   # hidung dilebarkan
    for n, o in obs.items():
        me = o.data; ul = me.uv_layers.active
        for p in me.polygons:
            pts = [conv(o.matrix_world @ me.vertices[i].co) + (mv[i] if n == 'Head' else V((0, 0, -.15))) for i in p.vertices]
            Z = [s.skin(q.x, q.y) for q in pts]
            if all(q.z > z + .1 for q, z in zip(pts, Z)): continue   # sudah di dalam lambung: tidak boleh muncul di geladak depan
            for q, z in zip(pts, Z): q.z = min(q.z, z + .12)
            if n == 'Head':
                U = [ul.data[l].uv for l in p.loop_indices]; cu, cv = sum(u.x for u in U) / len(U) % 1, sum(u.y for u in U) / len(U) % 1; ci, cj = int(cu * 4), int((1 - cv) * 4); band = CELL[cj * 4 + ci]
                k.face('Trim', pts, [k.uv('Trim', (u.x * 4 - ci) * .6, (1 - u.y) * 4 - cj, band) for u in U], None, p.use_smooth)
            else: k.face('Glow', pts, [(0, 0)] * len(pts), None)
    return conv(V((0, hi[1], hi[2]))), (hi[2] - lo[2]) * c
