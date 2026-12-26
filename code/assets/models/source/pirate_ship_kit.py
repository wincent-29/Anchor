# Kit model kapal Pirate: tambalan layar, cat terkelupas, pelat besi & kulit berpaku, kait serbu, papan penyeberangan, mata kapak, burung pemangsa, banteng, bendera rampasan.
# Lambung, geladak, tiang, layar, meriam, & jangkar memakai skeleton_ship_kit.py. Dipakai pirate_ship.py.
# Arahan user: gagah & seram, tanpa kemewahan (tanpa emas, kuningan, ukiran). Bahan tambahan: Gear = PiShipGear.
import common
common.SHIP_TEX = ('PiShipWood', 'PiShipTrim')
from skeleton_ship_kit import *
from skeleton_ship_kit import _lit
MATS['Gear'] = mat('PiShipGear', 0); bpy.data.materials.remove(MATS['Glow']); MATS['Glow'] = _lit('Glow', (.95, .42, .10), 1.05)   # jendela & lentera kuning hangat
MIX, CANVAS, RUST, SOOT = SAIL2, BONE, BONED, BRASS   # baris PiShipTrim
STEEL, HIDE, BLACK, FEATHER, FEATHERL, BEAST, PAINT, BLUE = range(8)   # baris PiShipGear
def tube(k, P, R, band, g='Gear', flat=1., side=None):   # batang melengkung meruncing bersegi delapan; flat = kepipihan arah `side`
    r = max(R); sweep(k, P, 2 * r * flat, 2 * r, band, g, ch=.58 * r * min(1, flat), side=side, scale=[q / r for q in R], smooth=False)
def rivet(k, p, n, r=.2, band=STEEL, g='Gear'): p, n = V(p), V(n); cyl(k, p - n * .06, p + n * r * .75, [(r, 0), (r * .55, 1), (0, 1)], band, g, 5, False)
def loft(k, R, q, band, g='Gear'):   # balok bertingkat bersudut tumpul: (z, y, setengah lebar, setengah tinggi); q = pemeta titik lokal
    F = ((-1, -1, .72, 1), (1, -1, .72, 1), (1, -1, 1, .55), (1, 1, 1, .55), (1, 1, .72, 1), (-1, 1, .72, 1), (-1, 1, 1, .55), (-1, -1, 1, .55)); A = [[q(a * w * e, h + b * t * f, z) for a, b, e, f in F] for z, h, w, t in R]; C = [q(0, h, z) for z, h, w, t in R]; L = 0
    for i in range(len(R) - 1):
        d = (C[i + 1] - C[i]).length
        for j in range(8): n = (j + 1) % 8; a, b = (.05, .95) if (A[i][j] - A[i][n]).length > .5 else (.3, .7); k.face(g, [A[i][j], A[i][n], A[i + 1][n], A[i + 1][j]], [k.uv(g, L, a, band), k.uv(g, L, b, band), k.uv(g, L + d, b, band), k.uv(g, L + d, a, band)], (A[i][j] + A[i][n]) / 2 - C[i])
        L += d
    for P, d in ((A[0], C[0] - C[1]), (A[-1], C[-1] - C[-2])): k.face(g, P, [k.uv(g, a * e, .5 + b * f * .4, band) for a, b, e, f in F], d)

class Pirate(Model):
    patches = 0; ports = ()
    # ---- kain: utuh, tepi bawah terkikis, bagian bawah berjelaga, tambalan kain layar
    def ragged(s, r, n, tear, a, b, c): ph = r.uniform(0, 6); return [tear * (.30 + .24 * math.sin(i * .9 + ph) + (r.uniform(.4, .9) if r.random() < .2 else 0)) for i in range(n + 1)]
    def band(s, i, j, nx, ny):
        if ny == 2: return VOID   # bendera puncak hitam
        p = (ny - 1) // 2 - j // 2; return SOOT if p == 0 and nx > 10 else MIX if p == (1 if nx > 10 else 0) else SAIL
    def cloth(s, k, F, nx, ny, gone=(), flip=1, **o):
        G, N = Model.cloth(s, k, F, nx, ny, gone, flip, **o); used = {(i, j) for i, j, _ in gone}
        for _ in range(s.patches if ny > 2 else 0):
            for _ in range(60):
                w, h = k.r.choice(((2, 1), (3, 1), (2, 2)) if nx > 10 else ((2, 1), (1, 2), (2, 2))); i = k.r.choice((k.r.randrange(1, nx // 3), k.r.randrange(nx * 2 // 3 - 1, nx - w))); j = k.r.randrange(1, ny - h - 1)
                C = {(i + a, j + b) for a in range(w) for b in range(h)}; ring = {(i + a, j + b) for a in range(-1, w + 1) for b in range(-1, h + 1)}
                if not ring & used: break
            else: continue
            used |= C; P = lambda a, b, e: G[a][b] + N[a][b] * e
            for a, b in C:
                for T in (((a, b), (a + 1, b), (a + 1, b + 1)), ((a, b), (a + 1, b + 1), (a, b + 1))):
                    for sg in (1, -1): k.face('Trim', [P(*t, .17 * sg) for t in T], [k.uv('Trim', (t[0] - i) * .8, .1 + .8 * (t[1] - j) / h, CANVAS) for t in T], sum((N[t[0]][t[1]] for t in T), V((0, 0, 0))) * sg, True)
            m = sum((G[a][b] for a, b in ((i, j), (i + w, j), (i + w, j + h), (i, j + h))), V((0, 0, 0))) / 4; E = [(i + a, j) for a in range(w)] + [(i + w, j + b) for b in range(h)] + [(i + w - a, j + h) for a in range(w)] + [(i, j + h - b) for b in range(h)]
            for p, q in zip(E, E[1:] + E[:1]): k.face('Trim', [P(*p, .17), P(*q, .17), P(*q, -.17), P(*p, -.17)], [k.uv('Trim', x, y, CANVAS) for x, y in ((0, .1), (.6, .1), (.6, .2), (0, .2))], (G[p[0]][p[1]] + G[q[0]][q[1]]) / 2 - m)
        return G, N
    def emblem(s, quad, pol):   # d4: dua meriam bersilang, dicat kasar
        for g, o in ((-1, .30), (1, .46)):
            a = math.radians(90 - g * 47); d = lambda r_, q: (r_ * math.cos(a) - q * math.sin(a), r_ * math.sin(a) + q * math.cos(a)); part = lambda x0, x1, w0, w1, m: quad(d(x0, -w0), d(x1, -w1), d(x1, w1), d(x0, w0), o, m)
            part(-.94, .86, .20, .135, 5); part(.86, 1.10, .22, .22, 1); part(-1.08, -.94, .26, .26, 1); part(-1.28, -1.08, .09, .09, 1)
    # ---- lambung
    def port(s, k, c, t, y, z=1.): s.ports = (*s.ports, (t, y, z)); Model.port(s, k, c, t, y, z)
    def paintband(s, k, t0=.012, t1=.985):   # pita cat merah terkelupas di antara dua lis; terputus di lubang meriam. Dipanggil setelah semua port()
        d0, d1 = s.rail + .5, s.rail + .5 + .30 * s.D - dict(M=.4, G=.55).get(s.key, 0); hits = [(t - (1.05 * z + .26) / s.L, t + (1.05 * z + .26) / s.L) for t, y, z in s.ports if s.top(t) - d1 < y + 1.05 * z and s.top(t) - d0 > y - 1.05 * z]
        runs = []; a = t0
        for p, q in sorted(hits):
            if p > a: runs.append((a, p))
            a = max(a, q)
        runs.append((a, t1))
        for sd in (-1, 1):
            for a, b in runs:
                T = sorted({a, b} | {t for t in s.ts if a + .001 < t < b - .001}); T = sorted(set(T) | {(p + q) / 2 for p, q in zip(T, T[1:])}); R = 3; at = lambda t, f: s.Q(t, s.b(t, s.top(t) - d1 + (d1 - d0) * f), sd, .15)
                for p, q in zip(T, T[1:]):
                    for r in range(R): k.face('Gear', [at(p, r / R), at(q, r / R), at(q, (r + 1) / R), at(p, (r + 1) / R)], [k.uv('Gear', s.z(t), .04 + .92 * f, PAINT) for t, f in ((p, r / R), (q, r / R), (q, (r + 1) / R), (p, (r + 1) / R))], s.N((p + q) / 2, s.b(p, s.top(p) - d0), sd), True)
    def plate(s, k, sd, t0, t1, b0, b1, out, band, g, wav=0., step=1.7, nu=6, nv=4, rv=.2):   # lempeng tebal mengikuti kulit lambung + paku di tepinya
        ph = k.r.uniform(0, 6); lo = lambda u: b0 + wav * abs(math.sin(ph + u * 5)); at = lambda u, v, o=out: s.Q(t0 + (t1 - t0) * u, lo(u) + (b1 - lo(u)) * v, sd, o); nn = s.N((t0 + t1) / 2, (b0 + b1) / 2, sd); W, H = (t1 - t0) * s.L, (b1 - b0) * (s.top(t0) - s.keel(t0)); u0 = k.r.uniform(0, 6); U = lambda i, j: k.uv(g, u0 + W * i / nu, .05 + .9 * j / nv, band)
        grid(k, lambda i, j: at(i / nu, j / nv), nu, nv, band, g, nn, U); E = [(i, 0) for i in range(nu)] + [(nu, j) for j in range(nv)] + [(nu - i, nv) for i in range(nu)] + [(0, nv - j) for j in range(nv)]; m = at(.5, .5)
        for p, q in zip(E, E[1:] + E[:1]): A, B = [(x / nu, y / nv) for x, y in (p, q)]; k.face(g, [at(*A), at(*B), at(*B, -.05), at(*A, -.05)], [k.uv(g, x, y, band) for x, y in ((0, .3), (1, .3), (1, .6), (0, .6))], (at(*A) + at(*B)) / 2 - m)
        if rv:
            c, q = max(2, round(W / step)), max(1, round(H / step))
            for u, v in {(round((i + .5) / c, 3), f) for i in range(c) for f in (.12, .88)} | {(f, round((j + .5) / q, 3)) for j in range(q) for f in (.07, .93)}: rivet(k, at(u, v), s.N(t0 + (t1 - t0) * u, lo(u) + (b1 - lo(u)) * v, sd), rv)
    def stakes(s, k, T, b, l, w):   # pancang runcing penolak penyerbu
        for t in T:
            for g in (-1, 1): p = s.Q(t, b, g, -.5); d = V((g, .42, -.30)).normalized(); cyl(k, p, p + d * l * .74, [(w, 0), (w * .86, 1), (0, 1)], LIGHT2, n=7); cyl(k, p + d * l * .66, p + d * l * 1.06, [(0, 0), (w * 1.2, 0), (w * 1.02, .3), (0, 1)], IRON, 'Trim', 7, False)
    def grapple(s, k, sd, t, drop, c=1.):   # kait serbu tergantung di pagar + gulungan talinya
        y = s.top(t) - drop; P = [s.Q(t, 1.04, sd, -.75) + UP * .22, s.Q(t, 1.03, sd, .50) + UP * .12]; n = 5; P += [s.Q(t, s.b(t, s.top(t) - drop * i / n), sd, .62) for i in range(1, n + 1)]; rope(k, P, .11 * c, 4); e = P[-1]
        cyl(k, e + UP * .3 * c, e - UP * 1.5 * c, [(0, 0), (.16 * c, 0), (.27 * c, .15), (.2 * c, 1), (0, 1)], STEEL, 'Gear', 7); o = e - UP * 1.4 * c
        for d in (V((0, 0, 1)), V((0, 0, -1)), V((sd, 0, 0))): tube(k, [o + UP * .15 * c, o + (d * .55 - UP * .28) * c, o + (d * 1.05 + UP * .05) * c, o + (d * 1.22 + UP * .55) * c, o + (d * 1.18 + UP * 1.05) * c], [.17 * c, .19 * c, .17 * c, .12 * c, .02], STEEL, side=d.cross(UP))
        m = s.Q(t + 1.25 / s.L, .93, sd, .55); nn = s.N(t, .9, sd); z = UP.cross(nn).normalized(); u = nn.cross(z)
        for r_, h in ((.92, 0), (.62, .1)): rope(k, [m + nn * h + (z * math.cos(a) + u * math.sin(a)) * r_ * c for a in [i * math.pi / 5 for i in range(11)]], .15 * c, 5)
    def gangway(s, k, sd, t0, t1, b, h):   # papan penyeberangan terikat di sisi buritan, ujungnya bercakar besi
        n = 6; up = (s.Q(t0, b + .06, sd) - s.Q(t0, b - .06, sd)).normalized(); at = lambda u, v, o=0.: s.Q(t0 + (t1 - t0) * u, b + (v - .5) * h / (s.top(t0) - s.keel(t0)), sd, .72 + o)
        for j in range(3): sweep(k, [at(i / n, (j + .5) / 3) for i in range(n + 1)], h / 3 - .16, .36, LIGHT + j % 2, side=up, ch=.05)
        for u in (.06, .28, .5, .72, .94): sweep(k, [at(u, -.05, .26), at(u, .5, .26), at(u, 1.05, .26)], .42, .30, FRAME2, side=(0, 0, 1), ch=.05)
        for v in (.17, .83): p = at(0, v, .05); a = V((sd, 0, 0)); tube(k, [p + V((0, 0, .62)), p - V((0, 0, .5)), p - V((0, 0, 1.4)) + a * .35, p - V((0, 0, 1.75)) + a * 1.05, p - V((0, 0, 1.6)) + a * 1.75], [.23, .25, .23, .17, .02], IRON, 'Trim', side=UP)
        for u in (.17, .83): rope(k, [at(u, -.12, -.1), at(u, -.1, .5), at(u, .5, .56), at(u, 1.08, .5), s.Q(t0 + (t1 - t0) * u, .985, sd, .45), s.Q(t0 + (t1 - t0) * u, 1.02, sd, -.2) + UP * .1], .11, 4)
    def cutter(s, k, y0, y1, c):   # mata kapak besi di linggi (seperti kapak Marauder)
        ym, h = (y0 + y1) / 2, (y1 - y0) / 2; zm = s.stem(ym).z; f = lambda z, y: (ym + y * h, zm - z * c); E = [f(2.5, 1.18), f(3.05, .62), f(3.25, 0), f(3.0, -.62), f(2.3, -1.12)]; I = [(y + (ym - y) * .10, z + .85 * c) for y, z in E]
        slab(k, [(y1, s.stem(y1).z + .4), f(1.1, .80)] + [(y, z - .12) for y, z in I] + [f(.95, -.80), (y0, s.stem(y0).z + .4)], .78, IRON, 'Trim')
        T = lambda p, x: V((x, p[0], p[1])); L = 0
        for i in range(4):
            d = math.dist(E[i], E[i + 1])
            for g in (-1, 1): k.face('Gear', [T(I[i], g * .54), T(I[i + 1], g * .54), T(E[i + 1], g * .05), T(E[i], g * .05)], [k.uv('Gear', *u, STEEL) for u in ((L, .1), (L + d, .1), (L + d, .9), (L, .9))], V((g, 0, 0)))
            k.face('Gear', [T(E[i], -.05), T(E[i + 1], -.05), T(E[i + 1], .05), T(E[i], .05)], [k.uv('Gear', *u, STEEL) for u in ((L, .8), (L + d, .8), (L + d, .9), (L, .9))], V((0, 0, -1))); k.face('Gear', [T(I[i], -.54), T(I[i + 1], -.54), T(I[i + 1], .54), T(I[i], .54)], [k.uv('Gear', *u, STEEL) for u in ((L, .1), (L + d, .1), (L + d, .3), (L, .3))], V((0, 0, 1))); L += d
        for i, d in ((0, UP), (4, -UP)): k.face('Gear', [T(I[i], -.54), T(I[i], .54), T(E[i], .05), T(E[i], -.05)], [k.uv('Gear', *u, STEEL) for u in ((0, .1), (1, .1), (1, .9), (0, .9))], d)
        for y in (.24, -.52):   # pengikat besi memeluk haluan
            yy = ym + y * h
            for g in (-1, 1):
                sweep(k, [V((g * .46, yy, s.stem(yy).z - .9 * c)), V((g * .62, yy, s.stem(yy, .15).z))] + [s.Q(t, s.b(t, yy), g, .22) for t in (.018, .03, .045, .06, .073, .085)], .84, .34, IRON, 'Trim', side=UP, ch=.07)
                for p, n in ((V((g * .60, yy, s.stem(yy).z - .5 * c)), V((g, 0, 0))), (s.Q(.03, s.b(.03, yy), g, .36), s.N(.03, s.b(.03, yy), g)), (s.Q(.072, s.b(.072, yy), g, .38), s.N(.072, s.b(.072, yy), g))): rivet(k, p, n, .24)
    # ---- kepala haluan
    def raptor(s, k, y, c):   # burung pemangsa hitam: separuh belakang terbenam di haluan, paruh besi terbuka
        m = SK('tmp', 5); o = s.stem(y, -.30 * c); q = lambda x, h, z: o + V((x, h, -z)) * c; g = shell(m, o, (.98 * c, 1. * c, 1.35 * c), 0, 180, 8, FEATHER, 'Gear', 9, 18)
        tube(m, [q(0, .12, .85), q(0, .20, 1.55), q(0, .08, 2.15), q(0, -.30, 2.53), q(0, -.92, 2.58)], [.66 * c, .56 * c, .42 * c, .25 * c, .03], STEEL, flat=.82, side=X)
        tube(m, [q(0, -.52, .80), q(0, -.66, 1.40), q(0, -.80, 1.95)], [.42 * c, .28 * c, .03], STEEL, flat=.95, side=X); tube(m, [q(0, -.27, .9), q(0, -.36, 1.75)], [.34 * c, .12 * c], PAINT, side=X)
        for d in (-1, 1):
            e, n = q(d * .74, .28, .98), V((d * .88, .05, -.47)).normalized(); cyl(m, e, e + n * .34 * c, [(.25 * c, 0), (.23 * c, .7), (.17 * c, 1), (0, 1)], CANVAS, 'Trim', 10); cyl(m, e + n * .28 * c, e + n * .40 * c, [(.10 * c, 0), (.08 * c, 1), (0, 1)], VOID, 'Trim', 8)
            tube(m, [q(d * .98, 1.0, .10), q(d * 1.02, .76, .70), q(d * .74, .44, 1.40), q(d * .34, .30, 1.75)], [.16 * c, .29 * c, .26 * c, .06 * c], FEATHER, side=UP)   # alis menukik = marah
        s.embed(k, m)
        for i in range(5):   # jambul tersapu ke belakang, rebah di kulit haluan
            for d in (-1, 1):
                a = V(g(30 + i * 25, d * (82 + i * 5), .92)); w = V((d * .80, .55 - i * .24, 1.0)).normalized(); P = [a, a + w * .8 * c, a + w * 1.45 * c + UP * .05 * c]
                for p in P[1:]: p.z = min(p.z, s.skin(p.x, p.y) + .1) - .12 * (i + 1)
                tube(k, P, [.24 * c, .20 * c, .02], (FEATHER, FEATHERL)[i % 2], flat=.7)
    def wing(s, k, sd):   # sayap menyapu ke belakang di kulit lambung; tiap bulu = prisma berpunggung, ujungnya terangkat
        def quill(t0, b0, t1, b1, w, o, band, lift):
            n = 6; R = []
            for i in range(n + 1):
                f = i / n; h = w * (.55 + .45 * math.sin(min(1, f * 1.6 + .15) * math.pi / 2)) * (1 - max(0, f - .70) / .30 * .93); t = t0 + (t1 - t0) * f; b = min(b0 + (b1 - b0) * f + .05 * math.sin(math.pi * f), .985 - h); z = o + lift * f ** 2; R.append([s.Q(t, b - h, sd, z + .30), s.Q(t, b, sd, z + .25), s.Q(t, b + h, sd, z)])
            nn = s.N(t0, b0, sd); L = (t1 - t0) * s.L
            for i in range(n):
                for a, b, v0, v1, d in ((0, 1, .02, .5, nn - UP * .3), (1, 2, .5, .98, nn + UP * .3), (2, 0, .3, .7, -nn)): k.face('Gear', [R[i][a], R[i][b], R[i + 1][b], R[i + 1][a]], [k.uv('Gear', L * u / n, v, band) for u, v in ((i, v0), (i, v1), (i + 1, v1), (i + 1, v0))], d)
            for A, d in ((R[0], V((0, 0, -1))), (R[-1], V((0, 0, 1)))): k.face('Gear', A, [k.uv('Gear', 0, v, band) for v in (.1, .5, .9)], d)
        for i in range(8): quill(.055 + .004 * i, .90 - .052 * i, .385 - .026 * i, .93 - .073 * i, .037, .30 + .06 * (7 - i), FEATHER, 1.2)
        for i in range(7): quill(.045 + .004 * i, .89 - .052 * i, .235 - .012 * i, .92 - .062 * i, .035, .88 + .06 * (6 - i), FEATHERL, .7)
        for i in range(6): quill(.035 + .003 * i, .88 - .056 * i, .135 - .006 * i, .90 - .06 * i, .037, 1.45 + .06 * (5 - i), FEATHER, .4)
        tube(k, [s.Q(t, b, sd, o) for t, b, o in ((.012, .60, .5), (.022, .74, 1.2), (.045, .87, 2.0), (.09, .945, 2.1), (.15, .965, 1.5))], [.5, .75, .8, .6, .12], FEATHER)
    def bull(s, k, y, c):   # kepala banteng kayu gelap berpelat besi, menggeram, bercincin hidung (user: tanpa meriam di mulut)
        m = SK('tmp', 5); o = s.stem(y, -.25 * c); q = lambda x, h, z: o + V((x, h, -z)) * c; shell(m, o, (1.12 * c, 1.12 * c, 1.25 * c), 0, 180, 5, BEAST, 'Gear', 8, 16)
        loft(m, [(.25, .56, 1.12, .72), (.95, .42, .92, .66), (1.70, .16, .72, .54), (2.10, .06, .90, .56), (2.50, .00, .80, .42)], q, BEAST)   # moncong atas melebar di hidung
        loft(m, [(.25, -.92, .92, .34), (1.2, -1.06, .72, .24), (1.95, -1.00, .70, .20), (2.2, -.92, .54, .13)], q, BEAST)   # rahang bawah
        loft(m, [(.3, -.62, .74, .30), (1.75, -.66, .50, .24)], q, VOID, 'Trim')   # rongga mulut
        loft(m, [(.15, 1.18, .84, .22), (.95, 1.06, .60, .16), (1.75, .69, .34, .13), (1.98, .60, .12, .08)], q, STEEL)   # pelat dahi meruncing ke hidung
        for d in (-1, 1):
            for z, h in ((.42, 1.36), (.78, 1.27), (1.2, 1.09)): rivet(m, q(d * .32, h - .04, z), (0, 1, 0), .11 * c, IRON, 'Trim')
            e, n = q(d * .90, .66, 1.0), V((d * .88, .06, -.47)).normalized(); cyl(m, e - n * .1 * c, e + n * .32 * c, [(.27 * c, 0), (.25 * c, .75), (.15 * c, 1), (0, 1)], PAINT, 'Gear', 9)
            tube(m, [q(d * 1.20, 1.24, .30), q(d * 1.18, 1.04, .90), q(d * .92, .72, 1.45), q(d * .68, .56, 1.72)], [.16 * c, .25 * c, .19 * c, .04 * c], FRAME, 'Hull', side=UP)   # alis menukik
            e = q(d * .82, .10, 2.24); n = V((d * .9, 0, -.44)).normalized(); cyl(m, e - n * .1 * c, e + n * .14 * c, [(.20 * c, 0), (.17 * c, 1), (0, 1)], VOID, 'Trim', 8)   # lubang hidung
            for z in (.95, 1.45, 1.92): p = q(d * .58, -.90, z); cyl(m, p, p + V((d * .02, .44, 0)) * c, [(.14 * c, 0), (.10 * c, .5), (0, 1)], CANVAS, 'Trim', 6, False)
            for z in (1.2, 1.7): p = q(d * .60, -.28, z); cyl(m, p, p - V((0, .40, 0)) * c, [(.12 * c, 0), (.08 * c, .5), (0, 1)], CANVAS, 'Trim', 6, False)
        s.embed(k, m)
        for d in (-1, 1):
            tube(k, [q(d * .70, .86, .05), q(d * 1.60, 1.16, .0), q(d * 2.10, 1.18, .22), q(d * 2.50, 1.27, .75), q(d * 2.68, 1.44, 1.42), q(d * 2.43, 2.00, 2.25)], [.50 * c, .47 * c, .42 * c, .34 * c, .24 * c, .03], CANVAS, 'Trim')   # tanduk ke depan
            tube(k, [q(d * .80, .89, .05), q(d * 1.28, 1.06, .02)], [.60 * c, .58 * c], IRON, 'Trim'); tube(k, [q(d * 2.60, 1.36, 1.10), q(d * 2.69, 1.46, 1.45), q(d * 2.40, 2.06, 2.38)], [.335 * c, .275 * c, .03], STEEL)
        sweep(k, [q(.42 * math.sin(a), -.48 - .42 * math.cos(a), 2.52) for a in [i * math.pi / 7 for i in range(15)]], .15 * c, .15 * c, IRON, 'Trim', side=(0, 0, 1), ch=.04 * c)   # cincin hidung
    # ---- d4: bendera rampasan
    def trophy(s, k, rg, x, l, lean, bands, c):   # tiang miring di pagar buritan, kain dua warna tercabik; bands = ((g, baris atas), (g, baris bawah))
        a = V(s.S(x, s.rows[-1][1], -.25)) + UP * .1; d = V((lean, 1, .34)).normalized(); b = a + d * l; cyl(rg, a, b, [(0, 0), (.27 * c, 0), (.17 * c, 1), (0, 1)], LIGHT2, n=8); cyl(rg, b - d * .2, b + d * 1.5 * c, [(0, 0), (.17 * c, 0), (.34 * c, .3), (0, 1)], IRON, 'Trim', 5, False)
        o = b - d * .5; w = V((.42, -.10, .9)).normalized(); nx = 9; W, H = 6.4 * c, 4.3 * c; cut = [max(.58, 1 - (.10 + (.42 if i % 3 == 1 else .06) * k.r.uniform(.7, 1.2) + .28 * i / nx)) for i in range(nx + 1)]; wave = lambda f: V((1, 0, -.4)) * math.sin(f * 6 + x) * .45 * c * f
        def F(i, j): f = i / nx; h = (.10 * f, .28 + .03 * f, .46, .46 + (cut[i] - .46) * .5, cut[i])[j]; return o + w * W * f * (1 - .10 * (i % 2) * (j == 4)) + wave(f) - d * H * h
        for (g, bd), J in zip(bands, (0, 2)): keep, s.band = s.band, lambda i, j, nx, ny, bd=bd: bd; Model.cloth(s, k, lambda i, j, J=J: F(i, j + J), nx, 2, g=g, hem=bd); s.band = keep
        for h in (.02, .5, .92): p = o - d * H * h * .9; rope(rg, [p - w * .25 * c, p + w * .3 * c], .1 * c, 4)
def barrel_(k, x, y, z, c):   # tong & peti muatan di geladak
    cyl(k, (x, y, z), (x, y + 2.4 * c, z), [(0, 0), (.76 * c, 0), (.95 * c, .3), (.95 * c, .7), (.76 * c, 1), (.66 * c, 1), (.66 * c, .95), (0, .95)], LIGHT, n=10)
    for f in (.16, .74): cyl(k, (x, y + 2.4 * c * f, z), (x, y + 2.4 * c * (f + .10), z), [(.8 * c, 0), (1.04 * c, .05), (1.04 * c, .95), (.8 * c, 1)], IRON, 'Trim', 10, vert=False)
def crate_(k, x, y, z, c):
    y -= .14
    k.box((x, y + 1.05 * c, z), UP, X, 1.6 * c, 1.8 * c, 1.8 * c, LIGHT2, 'Hull', ch=.05)
    for a in (-1, 1):
        for b in (-1, 1): bar(k, (x + a * .88 * c, y, z + b * .88 * c), (x + a * .88 * c, y + 1.98 * c, z + b * .88 * c), .36 * c, .36 * c, FRAME2, up=(0, 0, 1))
        for h in (.16, 1.84): bar(k, (x - .7 * c, y + h * c, z + a * .92 * c), (x + .7 * c, y + h * c, z + a * .92 * c), .26 * c, .3 * c, FRAME2); bar(k, (x + a * .92 * c, y + h * c, z - .7 * c), (x + a * .92 * c, y + h * c, z + .7 * c), .26 * c, .3 * c, FRAME2)
