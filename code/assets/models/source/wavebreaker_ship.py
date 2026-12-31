# Model final Wavebreaker (kapal pemain kedua) sebagai kit: Hull (lambung, kabin, tangga, tiang), Sail (layar utama), SideSail, Helm, Barrel.
# Meriamnya ShipCannonKit (ship_cannon.py). Ukuran: wavebreaker_cabin_shape.py.
#   blender --background --python wavebreaker_ship.py -- <folder .blend/.glb> <folder kerja berisi tex2/> [CHECK] [nama tampak ...]
# Koordinat: Hull relatif Part "Hull" (laut y=-1.8), haluan = -z. Komponen lain relatif titik slotnya (SLOT).
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from player_ship_kit import *
from wavebreaker_cabin_shape import *
C, T, W, I = CABIN, STAIR, 'Wood', 'ShipTrim'; TOP = ROOF - .4; Z0 = C['z0']; THICK = .5; MZ, MT = MAST; ZB = lean(STERN, DECK)
Z = [BOW, -25.9, -25.6, -25.1, -24.4, -23.4, -22, -20.4, -18.6, -16.8, -15, -13, -11, -9, -7, -5, -2.5, 0, 2.5, 5, Z0, 9.3, 11.2, 13.1, 15, 16.9, 18.7, STERN]
TS = [0, .05, .12, .20, .31, .42, .54, .66, .76, .86, .93, 1]; CS = [i / 5 for i in range(6)]
SLOT = dict(Helm=(0, ROOF, HELM), Sail=(0, DECK, MZ), SideSail=(0, DECK, MZ), Cannons=[(s * CANNON_X[z], DECK, z) for z in CANNONS for s in (-1, 1)], Barrels=[(x, DECK + 1.8, z) for x, z in BARRELS])
def outer(z, b, s, inset=0.): k, t = keel(z), main(z); x, y, q = skin(z, k + (t - k) * b); return V((s * max(x - inset, 0), y, q))
def cab(z, f, s, inset=0.): x, y, q = wall(z, main(z) + (TOP - main(z)) * f); return V((s * (x - inset), y, q))
def quad(k, P, u, v, band, out, smooth=False): k.face(W, P, [seam(a, b, band) for a, b in zip(u, v)], V(out), smooth)
def frame(P, u, y, e=.05):   # sumbu mendatar, tegak, & arah keluar dinding miring P(u, y)
    a = (V(P(u + e, y)) - V(P(u - e, y))).normalized(); w = (V(P(u, y + e)) - V(P(u, y - e))).normalized(); return a, w
def pane(k, P, u0, u1, y0, y1, nx):   # jendela tembus: kusen, kaca, & jeruji menonjol di kedua sisi dinding (P = tengah tebal dinding)
    um, ym = (u0 + u1) / 2, (y0 + y1) / 2; a, w = frame(P, um, ym); c = V(P(um, ym)); L = (V(P(u1, ym)) - V(P(u0, ym))).length; H = y1 - y0
    k.box(c, a, w, L, H, .8, GLASS, I, ch=.02)
    for s in (-1, 1): k.box(c + w * s * (H / 2 + .1), a, w, L + 1.0, .5, 1.74, 6, ch=.06); k.box(c + a * s * (L / 2 + .1), w, a, H, .5, 1.5, 5, ch=.06)
    for i in range(1, nx): k.box(c + a * (L * i / nx - L / 2), w, a, H, .2, 1.26, 6, ch=.03)
    k.box(c, a, w, L, .2, 1.04, 6, ch=.03)
def table(P, n=80):   # setengah lebar menurut z sebenarnya (haluan & buritan condong, jadi z parameter bukan z dunia)
    R = [P(BOW + (STERN - BOW) * i / n) for i in range(n + 1)]
    def f(z):
        if z <= R[0][1]: return 0
        for (a, p), (b, q) in zip(R, R[1:]):
            if z <= q: return a + (b - a) * (z - p) / max(q - p, 1e-6)
        return R[-1][0]
    return f
def planked(k, wd, a, b, peak, y, n, bands=(3, 4), under=None):   # lantai papan memanjang yang dipotong mengikuti tepi wd(z); under = juga langit-langit setinggi itu
    def edge(x, p, q):
        if wd(p) >= x: return p
        for _ in range(40): m = (p + q) / 2; p, q = (m, q) if wd(m) < x else (p, m)
        return q
    mx = wd(peak) * .999; w = 2 * mx / n
    for i in range(n):
        x0, x1 = -mx + w * i, -mx + w * (i + 1); i0, i1 = sorted((abs(x0), abs(x1))); s = 1 if x0 + x1 > 0 else -1; N = 6; xs = [i0 + (i1 - i0) * q / N for q in range(N + 1)]
        fr = [(s * x, edge(x, a, peak)) for x in xs]; bk = [(s * x, edge(x, b, peak)) for x in xs]; lo, hi = max(q[1] for q in fr), min(q[1] for q in bk); cut = lo + (hi - lo) * (k.r.uniform(.2, .4) if i % 2 else k.r.uniform(.58, .8)); q = i % 4 < 2
        for poly, e in ((fr + [(s * i1, cut), (s * i0, cut)], q), ([(s * i0, cut), (s * i1, cut)] + bk[::-1], not q)):
            U = [seam(z + i * 2.3, (x - x0) / w, bands[0 if e else 1]) for x, z in poly]; k.face(W, [V((x, y, z)) for x, z in poly], U, V((0, 1, 0)))
            if under is not None: k.face(W, [V((x, under, z)) for x, z in poly], [seam(z + i * 2.3, (x - x0) / w, 1 if e else 2) for x, z in poly], V((0, -1, 0)))
def rail(k, pts, h, first=True, last=True, step=2.3):   # pagar tiang: pts = garis kaki
    pts = [V(p) for p in pts]; up = V((0, h, 0)); sweep(k, [p + up for p in pts], .8, .4, 5, ch=.08); L = [0]
    for p, q in zip(pts, pts[1:]): L.append(L[-1] + (q - p).length)
    n = max(1, round(L[-1] / step))
    for i in range(0 if first else 1, n + 1 if last else n):
        d = L[-1] * i / n; j = max(q for q in range(len(pts) - 1) if L[q] <= d + 1e-6); t = (pts[j + 1] - pts[j]).normalized(); c = pts[j] + t * min(max(d - L[j], .42 if i == 0 else 0), L[-1] - L[j] - (.42 if i == n else 0))
        big = i in (0, n); k.beam(c - V((0, .1, 0)), c + up, .58 if big else .46, .58 if big else .46, 6, w=V((t.x, 0, t.z)))

def build_hull():
    k = K('Hull', 11); cz = [z for z in Z if z >= Z0]
    for s in (-1, 1):
        for a, b in zip(Z, Z[1:]):
            for j, (t0, t1) in enumerate(zip(TS, TS[1:])):   # kulit luar
                P = [outer(a, t0, s), outer(b, t0, s), outer(b, t1, s), outer(a, t1, s)]; o = sum(P, V((0, 0, 0))) / 4 - V((0, DECK, (a + b) / 2)); o.z = 0
                quad(k, P, [z + j * 3.7 for z in (a, b, b, a)], (0, 0, 1, 1), 7 if t1 <= .43 else (0, 2, 1)[j % 3], o if o.length > .05 else (s, 0, 0), True)
            i0 = [skin(z, DECK - .1)[0] for z in (a, b)]   # dinding dalam sampai tutup pagar / atap
            rows = [(DECK - .1, None)] + ([(None, 0.)] if b <= Z0 else [(None, f) for f in CS])
            def inn(z, r): y, f = r; q = skin(z, y) if f is None else wall(z, main(z) + (TOP - main(z)) * f); return V((s * max(q[0] - THICK, 0), q[1], q[2]))
            for r, (p, q) in enumerate(zip(rows, rows[1:])):
                P = [inn(a, p), inn(b, p), inn(b, q), inn(a, q)]; quad(k, P, (a + r * 5, b + r * 5, b + r * 5, a + r * 5), (0, 0, 1, 1), (2, 0, 1)[r % 3], (-s, 0, 0), True)
        for a, b in zip(cz, cz[1:]):   # dinding luar kabin
            for r, (f0, f1) in enumerate(zip(CS, CS[1:])): quad(k, [cab(a, f0, s), cab(b, f0, s), cab(b, f1, s), cab(a, f1, s)], [z + r * 4.1 for z in (a, b, b, a)], (0, 0, 1, 1), (1, 0, 2)[r % 3], (s, 0, 0), True)
        zr = [z for z in Z if z >= -25.9]; lift = lambda z: .7 * (main(z) - DECK - WALL)
        sweep(k, [skin(z, main(z) + .06, s, -.28) for z in zr if z <= Z0], 1.1, .4, 5); sweep(k, [skin(z, main(z), s, .02) for z in cz], .5, .42, 5)
        for y, h, o, bd in ((2.95, .42, .06, 6), (.45, .42, .06, 6)): sweep(k, [skin(z, y + lift(z), s, o) for z in zr], .5, h, bd)
        [sweep(k, [skin(z, y + lift(z), s, -.04) for z in zr], .4, .86, 4 - i, ch=.07) for i, y in enumerate((2.14, 1.26))]   # pita kayu terang
        at = lambda z: V(skin(z, main(z), s, -.3)) + V((0, .2, 0)); g = [-25.7] + [e for z in CANNONS for e in (z - GUNGAP, z + GUNGAP)] + [Z0 - .4]
        for a, b in zip(g[::2], g[1::2]): rail(k, [at(z) for z in [a] + [z for z in Z if a + .4 < z < b - .4] + [b]], RAIL - WALL - .2)
        # tiang sudut kabin
        k.beam(V(skin(Z0, DECK - 1.2, s, -.12)), V(wall(Z0, TOP, s, -.12)), 1.3, .85, 6, w=(0, 0, 1)); k.beam(V(wall(STERN, main(STERN) - .2, s, -.1)), V(wall(STERN, TOP, s, -.1)), .8, .8, 6, w=(0, 0, 1))
        sweep(k, [outer(STERN, t, s, -.16) for t in TS[1:]], .6, .55, 6, side=(0, 0, 1))
        pane(k, lambda u, y: wall(u, y, s, -THICK / 2), 11.4, 15.8, DECK + 2.8, DECK + 5.4, 3)
    # buritan & dinding belakang kabin, luar dalam
    zi = lambda y: lean(STERN, y) - THICK
    rows = [(*[outer(STERN, t, 1) for t in q], (0, 2, 1)[j % 3] if q[1] > .43 else 7) for j, q in enumerate(zip(TS, TS[1:]))] + [(*[cab(STERN, f, 1) for f in q], (1, 0, 2)[j % 3]) for j, q in enumerate(zip(CS, CS[1:]))]
    m = lambda p: V((-p.x, p.y, p.z))
    for j, (p, q, bd) in enumerate(rows):
        P = [m(p), p, q, m(q)]; quad(k, P, [c.x + j * 5 for c in P], (0, 0, 1, 1), bd, (0, 0, 1))
        if q.y > DECK:
            f = max(0, (DECK - .1 - p.y) / (q.y - p.y)); P = [c - V((0, 0, THICK)) for c in (m(p.lerp(q, f)), p.lerp(q, f), q, m(q))]; quad(k, P, [c.x + j * 5 for c in P], (f, f, 1, 1), bd, (0, 0, -1))
    B = lambda x, y, o=0.: V((x, y, lean(STERN, y) + o))
    for y, bd in ((main(STERN), 5), (3.1, 6), (.75, 6)): x = skin(STERN, y)[0] + .1; k.beam(B(-x, y, .08), B(x, y, .08), .5, .5, bd, w=(0, 1, 0))
    pane(k, lambda u, y: B(-u, y, -THICK / 2), -4., 4., DECK + 2.8, DECK + 5.5, 5)
    k.box(B(0, 1.95, .12), (1, 0, 0), (0, 1, 0), 6.4, 1.45, .4, 3, ch=.07)   # papan nama
    # dinding depan kabin + pintu
    ys = [DECK - .1, DECK + 1.2, DECK + 2.4, DECK + 3.6, DECK + 4.8, DECK + DOOR['h'], TOP]; xw = lambda y: (skin(Z0, y) if y < main(Z0) else wall(Z0, y))[0] - .2; d = DOOR['x']
    for j, (a, b) in enumerate(zip(ys, ys[1:])):
        for z, n in ((Z0, -1), (Z0 + .5, 1)):
            for P in ([(-xw(a), a), (xw(a), a), (xw(b), b), (-xw(b), b)],) if j == 5 else ([(-xw(a), a), (-d, a), (-d, b), (-xw(b), b)], [(d, a), (xw(a), a), (xw(b), b), (d, b)]): quad(k, [V((*p, z)) for p in P], [p[0] + j * 4.3 for p in P], (0, 0, 1, 1), (1, 0, 2)[j % 3], (0, 0, n))
    for s in (-1, 1): k.box((s * (d + .1), DECK + d / 2 + 1.75, Z0 + .25), (0, 1, 0), (1, 0, 0), DOOR['h'] + .1, .6, 1.0, 5, ch=.07)
    k.box((0, DECK + DOOR['h'] + .2, Z0 + .25), (1, 0, 0), (0, 1, 0), 2 * d + 1.5, .6, 1.2, 6, ch=.07)
    # geladak & atap kabin
    wd = table(lambda z: (skin(z, DECK)[0] - .3, lean(z, DECK))); planked(k, wd, lean(BOW, DECK) + .3, ZB - .3, -5, DECK, 12)
    wr = table(lambda z: (wall(max(z, Z0), ROOF)[0] + .1, lean(z, ROOF))); zf, zb = Z0 - .5, lean(STERN, ROOF) + .1; planked(k, wr, zf, zb, Z0, ROOF, 10, under=ROOF - .3)
    zz = [zf] + [z for z in cz[1:]]; rim = lambda s: [V((s * wr(lean(z, ROOF)), ROOF - .2, lean(z, ROOF) + (.1 if z == STERN else 0))) for z in zz]
    for s in (-1, 1): sweep(k, rim(s), .5, .9, 5)
    for z in (zf, zb): x = wr(z) + .2; k.beam((-x, ROOF - .33, z), (x, ROOF - .33, z), .9, .5, 6, w=(0, 1, 0))
    for z in (10, 13, 16, 19): x = wr(z) - .55; k.beam((-x, ROOF - .62, z), (x, ROOF - .62, z), .5, .5, 5, w=(0, 0, 1))   # balok langit-langit
    q = V((0, .24, 0)); R = [p + q - V((.16, 0, 0)) for p in rim(1)]; L = [V((-p.x, p.y, p.z)) for p in R]; f = R[0].z + .16
    rail(k, [(T['x1'] + .35, ROOF, f), (R[0].x - .1, ROOF, f)], RAIL - .13, last=False); rail(k, R, RAIL); rail(k, L, RAIL); rail(k, [(R[-1].x, ROOF, zb - .16), (-R[-1].x, ROOF, zb - .16)], RAIL - .13, False, False)
    # tangga luar
    a, b, n = T['x0'], T['x1'], T['n']; z1 = zf - .3; dz = (z1 - T['z0']) / n; dy = (ROOF - DECK) / (n + 1); up = V((0, RAIL, 0))
    for i in range(n): k.box(((a + b) / 2, DECK + dy * (i + 1) - .16, T['z0'] + dz * (i + .5)), (1, 0, 0), (0, 0, 1), b - a - .2, dz + .22, .32, 3 + i % 2, ch=.06)
    for x in (a, b): slab(k, [(T['z0'] - .25, DECK), (T['z0'] + .9, DECK), (z1 + .1, ROOF - 1.35), (z1 + .1, ROOF - .1), (T['z0'] - .25, DECK + .85)], x - .2, x + .2, 6)
    p, q = V((b, DECK + .4, T['z0'] - .05)), V((b, ROOF - .3, z1 - .15)); sweep(k, [p + up, q + up], .88, .4, 5)
    for c, e in ((p, 0), (p.lerp(q, .5), .15), (q, 0)): k.beam(c - V((0, e, 0)), c + up, .64, .64, 6, w=(0, 0, 1))
    # linggi, lunas, ganjal buritan, daun kemudi
    y0 = main(BOW); sweep(k, [(0, y0 + 2.5, lean(BOW, y0) - .45)] + [(0, y, lean(BOW, y) - .3) for y in (5.2, 3.4, 1.8, .6)] + [(0, keel(z) - .25, lean(z, keel(z))) for z in (-25.1, -23.4, -22, -20.4, -18.6, -16.8, -15, -13, -11, -9)] + [(0, KEEL - .25, 19.9)], 1.0, 1.2, 5, side=(1, 0, 0))
    zs = [7, 9.3, 11.2, 13.1, 15, 16.9, 18.7, 20.1]; slab(k, [(z, keel(z) + .25) for z in zs] + [(20.15, KEEL), (7, KEEL)], -.32, .32, 7)
    slab(k, [(20.35, KEEL - .75), (20.35, -2.2), (21.7, 1.3), (22.5, 1.3), (23.1, -1.2), (23.3, KEEL - .75)], -.36, .36, 6)
    for y, z in ((-4.4, 20.7), (-2.6, 20.7)): k.box((0, y, z), (0, 0, 1), (1, 0, 0), 2.6, 1.0, .4, ST_IRON, I, ch=.05)
    # tiang utama, gelang besi, tiang haluan
    k.lathe((0, 0, MZ), [(1.0, DECK - .2), (.95, 14), (.78, 30), (.55, MT - .3), (.4, MT), (0, MT)], 12, 1, W, True, True); k.lathe((0, 0, MZ), [(1.6, DECK - .1), (1.6, DECK + .6), (1.35, DECK + .9), (.9, DECK + .9)], 12, 5, W, False, True)
    for y, r in ((14.2, .95), (26, .83), (36.6, .67)): k.lathe((0, y, MZ), [(r - .1, 0), (r + .2, .03), (r + .2, .5), (r - .1, .53)], 12, ST_IRON, I)
    p, q = V((0, y0 + 1.0, -22.6)), V((0, 12.7, -41)); d = q - p; R_ = V((0, 1, 0)).rotation_difference(d).to_matrix(); n = d.length
    turned(k, lambda: k.lathe((0, 0, 0), [(0, 0), (.75, 0), (.68, n * .4), (.4, n), (0, n)], 10, 1, W, True, True), R_, p)
    for f in (.2, .58, .9): r = .73 - .36 * f; turned(k, lambda: k.lathe((0, n * f, 0), [(r - .1, 0), (r + .2, .03), (r + .2, .45), (r - .1, .48)], 10, ST_IRON, I), R_, p)
    k.beam((-.9, y0 + .75, -22.7), (.9, y0 + .75, -22.7), .9, 1.0, 6, w=(0, 0, 1)); k.beam((0, DECK - .1, -22.7), (0, y0 + .6, -22.7), 1.3, .6, 5, w=(1, 0, 0))   # dudukan tiang haluan di geladak
    k.rope([q - d.normalized() * .5 + V((0, .35, 0)), (0, MT - 1.4, MZ - .3)], .12, 6)
    for s in (-1, 1):   # tali tiang + anak tangganya
        E = [V(skin(z, main(z) + RAIL - WALL, s, -.1)) for z in (-10.2, -8.3, -6.4)]; a = [V((s * .6, 33.2, MZ + z)) for z in (-.3, 0, .3)]
        for e, c in zip(E, a): k.rope([c, e], .11, 5); k.box(e + (c - e).normalized() * .5, c - e, (0, 0, 1), 1.0, .42, .34, 5, ch=.06)
        for j in range(2, 17): f = j / 19; k.rope([E[0].lerp(a[0], f), E[1].lerp(a[1], f), E[2].lerp(a[2], f)], .07, 4)
    # tangga tali di sisi port
    zl = (-18.6, -16.4); top = lambda z: V(skin(z, main(z), -1, -.3)) + V((0, RAIL - WALL + .3, 0))
    for z in zl: k.rope([top(z), V(skin(z, main(z) + RAIL - WALL, -1, .42))] + [skin(z, y, -1, .42) for y in (5, 3.4, 1.8, .2, -1.4, -3.)], .12, 5)
    for i in range(8): y = 5.2 - i * 1.12; k.beam(skin(zl[0] - .25, y, -1, .45), skin(zl[1] + .25, y, -1, .45), .32, .24, 3)
    # lentera buritan & kabin, bangku
    k.beam((0, ROOF + RAIL, zb - .1), (0, ROOF + RAIL + 1.05, zb - .1), .26, .26, ST_IRON, I, w=(1, 0, 0)); cage(k, 0, ROOF + RAIL + 1.65, zb - .1, 1.0); k.box((0, ROOF + RAIL + 1.65, zb - .1), (0, 1, 0), (1, 0, 0), 1.16, .8, .8, GLASS, I, ch=.05)
    k.beam((0, ROOF - .9, 13), (0, ROOF - 1.3, 13), .14, .14, ST_IRON, I, w=(1, 0, 0)); cage(k, 0, ROOF - 1.95, 13, .8); k.box((0, ROOF - 1.95, 13), (0, 1, 0), (1, 0, 0), .92, .62, .62, GLASS, I, ch=.05)
    k.box((7.5, DECK + 1.45, 11.9), (0, 0, 1), (1, 0, 0), 5.2, 1.7, .34, 3, ch=.06)
    for z in (9.9, 13.9): k.box((7.5, DECK + .65, z), (0, 1, 0), (1, 0, 0), 1.3, 1.3, .4, 5, ch=.05)
    k.done()

def cloth(k, S, nu, nv, band, uv):   # kain dua sisi; S(i, j) titik, None = di luar layar
    P = {(i, j): S(i, j) for i in range(nu + 1) for j in range(nv + 1)}
    def N(i, j):
        n = V((0, 0, 0))
        for (a, b), (c, d) in (((1, 0), (0, 1)), ((0, 1), (-1, 0)), ((-1, 0), (0, -1)), ((0, -1), (1, 0))):
            p, q = P.get((i + a, j + b)), P.get((i + c, j + d))
            if p and q: n += (p - P[i, j]).cross(q - P[i, j])
        return n.normalized() * .06
    for i in range(nu):
        for j in range(nv):
            c = [q for q in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)) if P[q]]
            for q in ([c] if len(c) == 4 else [c] if len(c) == 3 else []):
                n = (P[q[1]] - P[q[0]]).cross(P[q[2]] - P[q[0]]).normalized(); U = [uv(k, *e, band(i, j)) for e in q]; sg = 1 if N(*q[0]).dot(n) > 0 else -1
                for d in (1, -1): k.face(I, [P[e] + N(*e) * d for e in q], U, n * d * sg, True)
def shifted(k, o):
    for f in k.f.values(): f[:] = [([p - V(o) for p in pts], uv, s) for pts, uv, s in f]
def build_sails():
    k = K('Sail', 8); y, h, w0, w1, yz = 35, 18.2, 23, 26, MZ - 1.25
    def rod(p, q, r0, r1, b): p, q = V(p), V(q); d = q - p; turned(k, lambda: k.lathe((0, 0, 0), [(0, 0), (r0, 0), (r1, d.length / 2), (r0, d.length), (0, d.length)], 10, b, W, True, True), V((0, 1, 0)).rotation_difference(d).to_matrix(), p)
    rod((-w0 / 2 - 1, y + .35, yz), (w0 / 2 + 1, y + .35, yz), .3, .5, 6); nx, ny, rows = 14, 14, 7
    F = lambda u, v: V((u * (w0 + (w1 - w0) * v) / 2, y - h * v + 1.4 * (1 - u * u) * v ** 3, yz - .3 - 3.0 * (1 - u * u) * math.sin(math.pi * min(v * .8 + .08, 1))))
    cloth(k, lambda i, j: F(2 * i / nx - 1, j / ny), nx, ny, lambda i, j: (SAIL_A, j), lambda k, i, j, b: k.uv(I, (2 * i / nx - 1) * 10 + b[1] // 2 * 3, .03 + .94 * (j - b[1] // 2 * 2) / 2, SAIL_A + b[1] // 2 % 2))
    k.rope([F(-1, i / 8) for i in range(9)] + [F(i / 6 - 1, 1) for i in range(1, 13)] + [F(1, 1 - i / 8) for i in range(1, 9)], .12, 5)
    for i in range(11): k.box((-10.5 + 2.1 * i, y + .28, yz), (0, 1, 0), (1, 0, 0), 1.16, .18, 1.2, ROPE, 'Metal', ch=.02)
    for s in (-1, 1): k.rope([(s * (w0 / 2 + .4), y + .8, yz), (s * .4, y + 4.2, MZ - .2)], .1, 5); k.rope([F(s, 1), V(skin(-.6, main(-.6) + RAIL - WALL + .1, s, -.3))], .1, 5)
    shifted(k, SLOT['Sail']); k.done()
    k = K('SideSail', 9); H, B, A = [V(p) for p in JIB]; n = 14; bow = lambda a, b, g: V((-2.6 * 6.75 * a * b * g * 1.6, 0, 0))   # puncak, ujung tiang haluan, sudut belakang bawah
    J = lambda i, j: None if i + j > n else (lambda a, b: H * a + B * b + A * (1 - a - b) + bow(a, b, 1 - a - b))(j / n, i / n)
    def fold(i, j): return j
    cloth(k, J, n, n, lambda i, j: j, lambda k, i, j, b: k.uv(I, i * 1.7 + b // 2 * 3, .03 + .94 * (j - b // 2 * 2) / 2, SAIL_A + b // 2 % 2))
    # baris segitiga terakhir di tepi miring
    k.rope([H, B, A, H], .12, 5); e = (B - H).normalized()
    k.rope([H, (0, MT - 4.6, MZ - .4)], .1, 5); k.rope([B, B + V((0, -.55, -.6))], .12, 5)
    for s in (-1, 1): k.rope([A, V(skin(-15.6, main(-15.6) + RAIL - WALL + .1, s, -.3))], .1, 5)
    shifted(k, SLOT['SideSail']); k.done()

build_hull(); build_sails(); build_helm(); build_barrel(); VIEW = dict(
    hero=((-62, 30, -58), (0, 15, -8), 38, (1500, 1300)), hero2=((66, 20, -44), (0, 15, -7), 38, (1500, 1300)), aft=((-46, 30, 58), (0, 12, -3), 36, (1500, 1300)), side=((-150, 16, -9), (0, 16, -9), 62, (1500, 1200)),
    stern=((14, 12, 58), (0, 6.5, 20), 50, (1200, 900)), deck=((-15, 27, -34), (.5, 6, 3), 36, (1300, 950)), cannon=((-20, 9.5, -14), (-8.6, 5.2, -8), 42, (1300, 950)), gun=((3, 9.5, -14.5), (8.2, 5.2, -10.5), 34, (1300, 950)),
    room=((-6.5, 9.4, 8.6), (2.5, 5.8, 20), 20, (1300, 950)), door=((3.5, 10, -8), (-1, 8.5, 8), 26, (1300, 950)), helm=((5, 18, 24), (0, 13, 8), 34, (1300, 950)), bow=((-19, 11, -48), (0, 7, -24), 40, (1300, 950)), ladder=((-34, 6, -30), (-7, 3, -16), 46, (1300, 950)), top=((70, 95, -8), (0, 3, -8), 72, (1300, 950)))
TRY = 'CHECK' in sys.argv; ZR, _ = checks(('Hull', 'Sail', 'SideSail', 'Helm', 'Barrel'), holes=True, stop=not TRY)
if 'LIST' in sys.argv:
    seen = []
    for q in ZR:
        a = (round(q[4].x), round(q[4].z), round(-q[4].y), round(q[5].x), round(q[5].z), round(-q[5].y))
        if a not in seen: seen.append(a); print('Z', q[0], q[1], f'{q[2]:.3f} luas {q[3]:.2f} di ({q[4].x:.2f}, {q[4].z:.2f}, {-q[4].y:.2f}) arah ({q[5].x:.1f}, {q[5].z:.1f}, {-q[5].y:.1f})')
    sys.exit()
if not TRY: export('WavebreakerKit'); json.dump(SLOT, open(f'{common.SCR}/Wavebreaker_slots.json', 'w'))
# ---------- rakitan untuk pratinjau (tidak ikut diekspor)
build_cannon(); iron_look(); src = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
def place(prefix, at, ry=0):
    for n, o in src.items():
        if n.startswith(prefix): d = bpy.data.objects.new('view', o.data); d.matrix_world = Matrix.Translation((at[0], -at[2], at[1])) @ Matrix.Rotation(ry, 4, 'Z'); bpy.context.scene.collection.objects.link(d)
for n in ('Helm', 'Sail', 'SideSail'): place(n, SLOT[n])
for p in SLOT['Cannons']: place('Cannon', p, -math.pi / 2 * (1 if p[0] > 0 else -1))
for p in SLOT['Barrels']: place('Barrel', p)
for n, o in src.items(): o.hide_render = not n.startswith('Hull')
b = K('PreviewMan', 1); man(b, 0, ROOF, 13.2); man(b, -2.4, DECK, -17); man(b, 3.2, DECK, 1.5); man(b, -3, DECK, 17); b.done(); l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'POINT')); l.data.energy = 900; l.data.color = (1, .72, .42); l.data.shadow_soft_size = .4; l.location = (0, -14.6, ROOF - 2); bpy.context.scene.collection.objects.link(l)   # cahaya lentera kabin
for i, n in enumerate([a for a in sys.argv if a in VIEW] or VIEW):
    p, t, f, res = VIEW[n]
    if i == 0: shots(f'wb_{n}_', [(p, t, f)], SEA, res, (-.75, .6, 0)); os.replace(f'{SCR}/wb_{n}_0.png', f'{SCR}/wb_{n}.png')
    else: sc = bpy.context.scene; cam = sc.camera; P, Q = V((p[0], -p[2], p[1])), V((t[0], -t[2], t[1])); cam.location = P; cam.rotation_euler = (Q - P).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = f; sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = f'{SCR}/wb_{n}.png'; bpy.ops.render.render(write_still=True)
