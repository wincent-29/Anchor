# Model final kapal pemain ke-3 (Tradewind), ke-4 (Sovereign), & ke-5 (Ship5: 3 tiang, geladak depan naik), berdek bawah, sebagai kit: Hull, Sail (semua layar), Helm, Barrel.
# Meriamnya ShipCannonKit (ship_cannon.py). Ukuran: lowerdeck_ship_shape.py. Ship5 punya mesh tambahan HullTop_Wood (tiang, tiang haluan, tangga, isi kabin) supaya tiap mesh < 20.000 segitiga.
#   HULL=3|4|5 blender --background --python lowerdeck_ship.py -- <folder .blend/.glb> <folder kerja berisi tex2/> [CHECK] [NOSHOT] [LAXHOLD] [nama tampak ...]
# LAXHOLD = temuan di interior dek bawah (HoldRoom) hanya dicetak, tidak membatalkan ekspor.
# Koordinat: Hull relatif Part "Hull" (laut y=-1.8), haluan = -z. Komponen lain relatif titik slotnya (SLOT).
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from player_ship_kit import *
from lowerdeck_ship_shape import *
C, T, R, H, I = TOP, STAIR, ROOM, HATCH, 'ShipTrim'; CAB = C['cabin']; TOPY = ROOF - .4; THICK = .5; ZB = lean(STERN, DECK); WO = 'Wood'; KW = W / 10.5; DOOR = dict(x=3.0, h=6.4); KC = W / 15.5   # KC = pengali letak isi kabin
FY = DECK + FORE['h'] if FORE else DECK; FZ = lean(FORE['z1'], FY) if FORE else None; foot = lambda z: FY if FORE and z < FORE['z1'] else DECK   # lantai geladak depan, tepi belakangnya, & lantai di bawah titik z
STEMY = (main(BOW) - .6, KEEL + 1.3 * (DECK + WALL - KEEL), DECK + 3.4) * (HULL == 5) + (DECK + 1.6, DECK - .2, DECK - 1.8, .6)   # tinggi titik linggi; Ship5 lebih tinggi, jadi linggi perlu titik tambahan supaya tetap di depan papan
def railtop(z):   # tinggi tutup pagar lambung. Di geladak depan paling rendah RAIL dari lantainya, lalu turun ke tinggi biasa sebelum celah meriam pertama
    y = main(z) + RAIL - WALL
    if not FORE: return y
    a, b = FORE['z1'] + .2, CANNONS[0] - GUNGAP; return max(y, FY + RAIL if z <= a else y + (max(FY + RAIL, main(a) + RAIL - WALL) - main(a) - RAIL + WALL) * max(0, (b - z) / (b - a)))
Z = [BOW] + [BOW + q for q in (.1, .4, .9, 1.6, 2.6, 4, 5.6, 7.4)]
while Z[-1] + 3 < Z0: Z.append(round(Z[-1] + 2.2, 2))
Z += [Z0] + [round(Z0 + (STERN - CORNER - Z0) * i / 4, 2) for i in range(1, 5)] + [round(STERN - CORNER * (1 - f), 2) for f in (.35, .62, .82, .95, 1)]
ROWS = {z: rows(z) for z in Z}; NR = len(ROWS[BOW]); NC = 6 if CAB else 2; CS = [i / NC for i in range(NC + 1)]
LAMPX = (-(wall(STERN, ROOF)[0] - 1.6), wall(STERN, ROOF)[0] - 1.6) if CAB else (0,)
SLOT = dict(Helm=(0, ROOF, HELM), Sail=(0, DECK, MASTS[0][0]), Cannons=[(s * CANNON_X[z], DECK, z) for z in CANNONS for s in (-1, 1)], Barrels=[(x, y + 1.8, z) for x, y, z in BARRELS])
def outer(z, j, s, inset=0.): x, y, q = skin(z, ROWS[z][j]); return V((s * max(x - inset, 0), y, q))
def cab(z, f, s, inset=0.): x, y, q = wall(z, main(z) + (TOPY - main(z)) * f); return V((s * (x - inset), y, q))
def quad(k, P, u, v, band, out, smooth=False): k.face(WO, P, [seam(a, b, band) for a, b in zip(u, v)], V(out), smooth)
def frame(P, u, y, e=.05): return (V(P(u + e, y)) - V(P(u - e, y))).normalized(), (V(P(u, y + e)) - V(P(u, y - e))).normalized()
def pane(k, P, u0, u1, y0, y1, nx, bar=True):   # jendela tembus: kusen, kaca, & jeruji menonjol di kedua sisi dinding (P = tengah tebal dinding)
    um, ym = (u0 + u1) / 2, (y0 + y1) / 2; a, w = frame(P, um, ym); c = V(P(um, ym)); L = (V(P(u1, ym)) - V(P(u0, ym))).length; h = y1 - y0
    k.box(c, a, w, L, h, .8, GLASS, I, ch=.02)
    for s in (-1, 1): k.box(c + w * s * (h / 2 + .1), a, w, L + 1.0, .5, 1.74, 6, ch=.06); k.box(c + a * s * (L / 2 + .1), w, a, h, .5, 1.5, 5, ch=.06)
    for i in range(1, nx): k.box(c + a * (L * i / nx - L / 2), w, a, h, .2, 1.26, 6, ch=.03)
    if bar: k.box(c, a, w, L, .2, 1.04, 6, ch=.03)
def table(P, n=90):   # setengah lebar menurut z sebenarnya (haluan & buritan condong, jadi z parameter bukan z dunia)
    Q = [P(BOW + (STERN - BOW) * i / n) for i in range(n + 1)]
    def f(z):
        if z <= Q[0][1]: return 0
        for (a, p), (b, q) in zip(Q, Q[1:]):
            if z <= q: return a + (b - a) * (z - p) / max(q - p, 1e-6)
        return Q[-1][0]
    return f
def planked(k, wd, a, b, peak, y, cols, bands=(3, 4), under=None, hole=None, top=True):   # lantai papan memanjang yang dipotong mengikuti tepi wd(z). cols = batas papan; hole = (x, z0, z1)
    def edge(x, p, q):
        if wd(p) >= x: return p
        for _ in range(40): m = (p + q) / 2; p, q = (m, q) if wd(m) < x else (p, m)
        return q
    for i, (x0, x1) in enumerate(zip(cols, cols[1:])):
        w = x1 - x0; i0, i1 = sorted((abs(x0), abs(x1))); s = 1 if x0 + x1 > 0 else -1
        if x0 * x1 < 0: xs = [x0, 0, x1]; pt = lambda x: x
        else: xs = [i0 + (i1 - i0) * q / 6 for q in range(7)]; pt = lambda x, s=s: s * x
        fr = [(pt(x), edge(abs(x), a, peak)) for x in xs]; bk = [(pt(x), edge(abs(x), b, peak)) for x in xs]; e0, e1 = pt(xs[0]), pt(xs[-1]); flat = lambda z: [(e0, z), (e1, z)]
        runs = [(fr, flat(hole[1])), (flat(hole[2]), bk)] if hole and max(abs(x0), abs(x1)) <= hole[0] + .01 else [(fr, bk)]; q = i % 4 < 2
        for f_, b_ in runs:
            lo, hi = max(p[1] for p in f_), min(p[1] for p in b_); cut = lo + (hi - lo) * (k.r.uniform(.2, .4) if i % 2 else k.r.uniform(.58, .8)); q = not q
            for poly, e in ((f_ + flat(cut)[::-1], q), (flat(cut) + b_[::-1], not q)):
                if top: k.face(WO, [V((x, y, z)) for x, z in poly], [seam(z + i * 2.3, (x - x0) / w, bands[0 if e else 1]) for x, z in poly], V((0, 1, 0)))
                if under is not None: k.face(WO, [V((x, under, z)) for x, z in poly], [seam(z + i * 2.3, (x - x0) / w, 1 if e else 2) for x, z in poly], V((0, -1, 0)))
def columns(half, inner, ni, no): L = [-half + (half - inner) * i / no for i in range(no)]; return L + [-inner + 2 * inner * i / ni for i in range(ni + 1)] + [-x for x in L[::-1]]
def rail(k, pts, h, first=True, last=True, step=2.3):   # pagar tiang: pts = garis kaki, h = tinggi (satu angka atau per titik)
    pts = [V(p) for p in pts]; hs = h if isinstance(h, list) else [h] * len(pts); sweep(k, [p + V((0, e, 0)) for p, e in zip(pts, hs)], .8, .4, 5, ch=.08); L = [0]
    for p, q in zip(pts, pts[1:]): L.append(L[-1] + (q - p).length)
    n = max(1, round(L[-1] / step))
    for i in range(0 if first else 1, n + 1 if last else n):
        d = L[-1] * i / n; j = max(q for q in range(len(pts) - 1) if L[q] <= d + 1e-6); t = (pts[j + 1] - pts[j]).normalized(); c = pts[j] + t * min(max(d - L[j], .42 if i == 0 else 0), L[-1] - L[j] - (.42 if i == n else 0))
        big = i in (0, n); u = (c - pts[j]).dot(t) / (L[j + 1] - L[j]); up = V((0, hs[j] + (hs[j + 1] - hs[j]) * u if hs[j] != hs[j + 1] else hs[j], 0)); k.beam(c - V((0, .1, 0)), c + up, .58 if big else .46, .58 if big else .46, 6, w=V((t.x, 0, t.z)))
def lantern(k, x, y, z, s, stem):   # tergantung: y = pusat kaca, stem = tinggi titik gantung
    k.beam((x, stem, z), (x, y + .8 * s, z), .14, .14, ST_IRON, I, w=(1, 0, 0)); cage(k, x, y, z, s); k.box((x, y, z), (0, 1, 0), (1, 0, 0), 1.16 * s, .78 * s, .78 * s, GLASS, I, ch=.05)

import lowerdeck_hold; vars(lowerdeck_hold).update({n: v for n, v in globals().items() if not n.startswith('__')}); lower_deck = lowerdeck_hold.lower_deck   # interior dek bawah di berkas sendiri, memakai kit & fungsi berkas ini

def foredeck(k):   # geladak depan naik: lantai, dinding tegak, pagar bercelah untuk dua tangga pendek
    F = FORE; x0, x1, n, d = F['x0'], F['x1'], F['n'], F['d']; ye = [DECK - .1, DECK + F['h'] / 2, FY - .3]; w = [table(lambda z, y=y: (skin(z, y)[0] - .2, lean(z, y)))(FZ) for y in ye]
    wd = table(lambda z: (skin(z, FY)[0] - .3, lean(z, FY))); planked(k, wd, lean(BOW, FY) + .3, FZ + .1, FZ, FY, columns(wd(FZ) * .999, 2.6, 3, 6))
    for j, (a, b) in enumerate(zip(ye, ye[1:])): quad(k, [V(p) for p in ((-w[j], a, FZ), (w[j], a, FZ), (w[j + 1], b, FZ), (-w[j + 1], b, FZ))], [-w[j] + j * 4.3, w[j] + j * 4.3, w[j + 1] + j * 4.3, -w[j + 1] + j * 4.3], (0, 0, 1, 1), (1, 0)[j], (0, 0, 1))
    x = wd(FZ) - .1; k.beam((-x, FY - .33, FZ + .1), (x, FY - .33, FZ + .1), .9, .5, 6, w=(0, 1, 0)); k.beam((-x + .1, DECK + .12, FZ + .05), (x - .1, DECK + .12, FZ + .05), .5, .36, 5, w=(0, 1, 0))
    for s in (-1, 1):
        for p in (1.9, x0 - .5, x1 + .5): k.beam((s * p, DECK + .2, FZ + .08), (s * p, FY - .85, FZ + .08), .5, .54, 5, w=(1, 0, 0))
        rail(k, [(s * (x1 + .35), FY, FZ - .2), (s * (x - .15), FY, FZ - .2)], RAIL - .13)
        dy, dz = F['h'] / (n + 1), d / n; c = s * (x0 + x1) / 2
        for i in range(n): k.box((c, DECK + dy * (n - i) - .16, FZ + .35 + dz * (i + .5) - .1), (1, 0, 0), (0, 0, 1), x1 - x0 - .2, dz + .2, .32, 3 + i % 2, ch=.06)
        for p in (x0, x1): slab(k, [(FZ + .36, DECK), (FZ + d + .55, DECK), (FZ + d + .55, DECK + .75), (FZ + .75, FY - .05), (FZ + .36, FY - .05)], s * p - .2, s * p + .2, 6)
    rail(k, [(-x0 + .35, FY, FZ - .2), (x0 - .35, FY, FZ - .2)], RAIL - .13)

def build_hull():
    k = K('Hull', 11); tk = K('HullTop', 13) if FORE else k; cz = [z for z in Z if z >= Z0]; zr = [z for z in Z if z >= BOW + .09]; zw = [z for z in Z if z >= BOW + .09]; hb = HB; up_ = lift(STERN)
    for s in (-1, 1):
        for a, b in zip(Z, Z[1:]):
            for j in range(NR - 1):   # kulit luar
                t0, t1 = j, j + 1
                P = [outer(a, t0, s), outer(b, t0, s), outer(b, t1, s), outer(a, t1, s)]; o = V((s, -1 if j < 5 else 0, -1 if a < MID else 1 if a > STERN - CORNER else 0))
                quad(k, P, [z + j * 3.7 for z in (a, b, b, a)], (0, 0, 1, 1), 7 if j < 5 else (0, 2, 1)[j % 3], o, True)
            if b > Z0 and not CAB: continue   # kolong geladak buritan tertutup
            rows = [((FY if FORE and b < FORE['z1'] - .5 else DECK) - .1, None)] + ([(None, 0.)] if b <= Z0 else [(None, f) for f in CS])   # dinding dalam sampai tutup pagar / atap
            def inn(z, r): y, f = r; q = skin(z, y) if f is None else wall(z, main(z) + (TOPY - main(z)) * f); return V((s * max(q[0] - THICK, 0), q[1], q[2]))
            for r, (p, q) in enumerate(zip(rows, rows[1:])): quad(k, [inn(a, p), inn(b, p), inn(b, q), inn(a, q)], (a + r * 5, b + r * 5, b + r * 5, a + r * 5), (0, 0, 1, 1), (2, 0, 1)[r % 3], (-s, 0, 0), True)
        for a, b in zip(cz, cz[1:]):   # dinding luar kabin / geladak buritan
            for r, (f0, f1) in enumerate(zip(CS, CS[1:])): quad(k, [cab(a, f0, s), cab(b, f0, s), cab(b, f1, s), cab(a, f1, s)], [z + r * 4.1 for z in (a, b, b, a)], (0, 0, 1, 1), (1, 0, 2)[r % 3], (s, 0, 0), True)
        sweep(k, [skin(z, main(z) + .06, s, -.28) for z in zr if z <= Z0], 1.1, .4, 5); sweep(k, [skin(z, main(z), s, .02) for z in cz], .5, .42, 5)
        nose = lambda f: [(s * .25, f(BOW), lean(BOW, f(BOW)) - .1)] if HULL == 5 else []   # ujung lis & pita masuk ke linggi, tidak menggantung
        for y in (DECK - .65, DECK - .65 - hb): sweep(k, nose(lambda q: y + lift(q)) + [proud(z, lambda q: y + lift(q), s, .06) for z in zw], .5, .42, 6)
        [sweep(k, nose(lambda q: DECK - .65 - hb * f + lift(q)) + [proud(z, lambda q: DECK - .65 - hb * f + lift(q), s, -.04 + (.16 * max(0, min(1, (BOW + 14 - z) / 9)) if HULL == 5 else 0)) for z in zw], .4, .35 * hb, b, ch=.07) for f, b in ((.324, 4), (.676, 3))]   # pita kayu terang
        at = lambda z: V(skin(z, main(z), s, -.3)) + V((0, .2, 0)); g = [BOW + .3] + [e for z in CANNONS for e in (z - GUNGAP, z + GUNGAP)] + [Z0 - .75]
        for a, b in zip(g[::2], g[1::2]): q = [a] + sorted([z for z in Z if a + .4 < z < b - .4] + ([FORE['z1'] + .2] if FORE and a < FORE['z1'] < b else [])) + [b]; rail(k, [at(z) for z in q], [railtop(z) - main(z) - .2 for z in q] if FORE else RAIL - WALL - .2)
        k.beam(V(skin(Z0, DECK - 1.2, s, -.12)), V(wall(Z0, TOPY, s, -.12)), 1.3, .85, 6, w=(0, 0, 1)); k.beam(V(wall(STERN, main(STERN) - .2, s, -.1)), V(wall(STERN, TOPY, s, -.1)), .8, .8, 6, w=(0, 0, 1))   # tiang sudut
        sweep(k, [outer(STERN, t, s, -.16) for t in range(2, NR)], .6, .55, 6, side=(0, 0, 1))
        if CAB: [pane(k, lambda u, y: wall(u, y, s, -THICK / 2), u, u + 3.8, DECK + 3.6, DECK + 6.2, 3) for u in (Z0 + 2.0, Z0 + 7.6)]
    # buritan & dinding belakang kabin
    rows = [(*[outer(STERN, t, 1) for t in q], (0, 2, 1)[j % 3] if j >= 5 else 7) for j, q in enumerate(zip(range(NR), range(1, NR)))] + [(*[cab(STERN, f, 1) for f in q], (1, 0, 2)[j % 3]) for j, q in enumerate(zip(CS, CS[1:]))]; m = lambda p: V((-p.x, p.y, p.z))
    for j, (p, q, bd) in enumerate(rows):
        P = [m(p), p, q, m(q)]; quad(k, P, [c.x + j * 5 for c in P], (0, 0, 1, 1), bd, (0, 0, 1))
        if CAB and q.y > DECK: f = max(0, (DECK - .1 - p.y) / (q.y - p.y)); P = [c - V((0, 0, THICK)) for c in (m(p.lerp(q, f)), p.lerp(q, f), q, m(q))]; quad(k, P, [c.x + j * 5 for c in P], (f, f, 1, 1), bd, (0, 0, -1))
    B = lambda x, y, o=0.: V((x, y, lean(STERN, y) + o)); yl = DECK - .65 - hb + up_; yw = DECK - .65 + up_   # lis buritan bertemu lis samping
    for y, bd in ((main(STERN), 5), (yw, 6), (yl, 6)): x = skin(STERN, y)[0] + .1; k.beam(B(-x, y, .08), B(x, y, .08), .68, .5, bd, w=(0, 1, 0))
    if CAB: pane(k, lambda u, y: B(-u, y, -THICK / 2), -5.4 * KC, 5.4 * KC, main(STERN) + .75, main(STERN) + 3.4, 6)
    else: pane(k, lambda u, y: B(-u, y, -THICK / 2), -4.2, 4.2, yw + .5, main(STERN) - .8, 5, False)
    k.box(B(0, (yw + yl) / 2, .12), (1, 0, 0), (0, 1, 0), 6.4 * S, 1.45 * S, .4, 3, ch=.07)   # papan nama
    # dinding depan kabin + pintu, atau dinding tegak geladak buritan
    xw = lambda y: (skin(Z0, y) if y < main(Z0) else wall(Z0, y))[0] - .2; d = DOOR['x']
    if CAB:
        ys = [DECK - .1] + [DECK + DOOR['h'] * i / 5 for i in range(1, 6)] + [DECK + (DOOR['h'] + TOPY - DECK) / 2, TOPY]
        for j, (a, b) in enumerate(zip(ys, ys[1:])):
            for z, n in ((Z0, -1), (Z0 + .5, 1)):
                for P in ([(-xw(a), a), (xw(a), a), (xw(b), b), (-xw(b), b)],) if j >= 5 else ([(-xw(a), a), (-d, a), (-d, b), (-xw(b), b)], [(d, a), (xw(a), a), (xw(b), b), (d, b)]): quad(k, [V((*p, z)) for p in P], [p[0] + j * 4.3 for p in P], (0, 0, 1, 1), (1, 0, 2)[j % 3], (0, 0, n))
        for s in (-1, 1): k.box((s * (d + .1), DECK + DOOR['h'] / 2, Z0 + .25), (0, 1, 0), (1, 0, 0), DOOR['h'] + .1, .6, 1.0, 5, ch=.07)
        k.box((0, DECK + DOOR['h'] + .2, Z0 + .25), (1, 0, 0), (0, 1, 0), 2 * d + 1.5, .6, 1.2, 6, ch=.07)
    else:
        ys = [DECK - .1, DECK + 1.0, DECK + 2.0, TOPY]
        for j, (a, b) in enumerate(zip(ys, ys[1:])): P = [(-xw(a), a), (xw(a), a), (xw(b), b), (-xw(b), b)]; quad(k, [V((*p, Z0)) for p in P], [p[0] + j * 4.3 for p in P], (0, 0, 1, 1), (1, 0, 2)[j % 3], (0, 0, -1))
    # geladak & geladak kemudi
    wd = table(lambda z: (skin(z, DECK)[0] - .3, lean(z, DECK))); planked(k, wd, FZ - .6 if FORE else lean(BOW, DECK) + .3, ZB - .3 if CAB else Z0 + .2, MID, DECK, columns(wd(MID) * .999, H['x'], 3, {3: 6, 4: 7, 5: 8}[HULL]), hole=(H['x'], H['z0'], H['z1']))
    wr = table(lambda z: (wall(max(z, Z0), ROOF)[0] + .1, lean(z, ROOF))); zf, zb = Z0 - .5, lean(STERN, ROOF) + .1; planked(k, wr, zf, zb, Z0, ROOF, columns(wr(Z0) * .999, 2.6, 3, {3: 5, 4: 7, 5: 8}[HULL]), under=ROOF - .3)
    zz = [zf] + cz[1:]; rim = lambda s: [V((s * wr(lean(z, ROOF)), ROOF - .2, lean(z, ROOF) + (.1 if z == STERN else 0))) for z in zz]
    for s in (-1, 1): sweep(k, rim(s), .5, .9, 5)
    for z in (zf, zb): x = wr(z) + (.2 if z == zf else .34); k.beam((-x, ROOF - .33, z), (x, ROOF - .33, z), .9, .5, 6, w=(0, 1, 0))
    if CAB:
        for i in range(5): z = Z0 + 2.4 + (STERN - Z0 - 2.4) * i / 5 + .4; x = wr(z) - .6; k.beam((-x, ROOF - .62, z), (x, ROOF - .62, z), .5, .5, 5, w=(0, 0, 1))   # balok langit-langit
    q = V((0, .24, 0)); Rr = [p + q - V((.36, 0, 0)) for p in rim(1)]; L = [V((-p.x, p.y, p.z)) for p in Rr]; f = Rr[0].z + .16
    rail(k, [(-T['x0'] + .35, ROOF, f), (T['x0'] - .35, ROOF, f)], RAIL - .13); rail(k, Rr, RAIL); rail(k, L, RAIL); rail(k, [(Rr[-1].x, ROOF, zb - .16), (-Rr[-1].x, ROOF, zb - .16)], RAIL - .13, False, False)
    if FORE: foredeck(k)
    # tangga luar kiri & kanan
    n = T['n']; z1 = zf - .3; dz = (z1 - T['z0']) / n; dy = (ROOF - DECK) / (n + 1); up = V((0, RAIL, 0))
    for s in (-1, 1):
        a, b = s * T['x0'], s * T['x1']
        for i in range(n): k.box(((a + b) / 2, DECK + dy * (i + 1) - .16, T['z0'] + dz * (i + .5)), (1, 0, 0), (0, 0, 1), abs(b - a) - .2, dz + .22, .32, 3 + i % 2, ch=.06)
        for x in (a, b): slab(k, [(T['z0'] - .25, DECK), (T['z0'] + .9, DECK), (z1 + .1, ROOF - 1.35), (z1 + .1, ROOF - .1), (T['z0'] - .25, DECK + .85)], x - .2, x + .2, 6)
        p, q = V((a, DECK + .4, T['z0'] - .05)), V((a, ROOF - .3, z1 - .15)); sweep(k, [p + up, q + up], .88, .4, 5)
        for c, e in ((p, .3), (p.lerp(q, .5), .15), (q, 0)) if CAB else ((p, .3), (q, 0)): k.beam(c - V((0, e, 0)), c + up, .64, .64, 6, w=(0, 0, 1))
    # linggi, lunas, ganjal buritan, daun kemudi
    y0 = main(BOW); zs = STERN - .6; za = .64 * STERN; sweep(k, [(0, y0 + 2.5, lean(BOW, y0) - .45)] + [(0, y, lean(BOW, y) - .3) for y in STEMY] + [(0, keel(z) - .25, lean(z, keel(z))) for z in Z if BOW + .8 < z < .5 * BOW] + [(0, KEEL - .25, zs)], 1.0 * S, 1.2, 5, side=(1, 0, 0))
    sweep(k, [(0, y, lean(BOW, y) + (1.2 if HULL == 5 else 1.0)) for y in [DECK - .2 + (y0 - .1 - DECK) * i / 5 for i in range(6)]], (1.0 if HULL == 5 else 1.5) * S, 1.5, 5, side=(1, 0, 0))   # linggi dalam: menutup pertemuan dinding di haluan
    zq = [za + (zs + .2 - za) * i / 8 for i in range(9)]; slab(k, [(z, keel(z) + .25) for z in zq] + [(zs + .25, KEEL), (za, KEEL)], -.32, .32, 7)
    g = zs + .45; slab(k, [(g, KEEL - .75), (g, -2.2), (g + 1.35, 1.0), (g + 2.3, 1.0), (g + 2.9, -1.4), (g + 3.1, KEEL - .75)], -.36, .36, 6)
    for y in (KEEL + 1.7, KEEL + 3.6): k.box((0, y, g + .35), (0, 0, 1), (1, 0, 0), 2.6, 1.0, .4, ST_IRON, I, ch=.05)
    # tiang, gelang besi, keranjang pengintai, tangga tali tiang
    for i, (mz, mt) in enumerate(MASTS):
        q = KW ** .7; sy, sh = SAILS[i][:2]; fy = foot(mz); rr = lambda y: q * (.95 - .5 * (y - fy) / (mt - fy))
        tk.lathe((0, 0, mz), [(1.0 * q, fy - .2), (rr(14), 14), (rr(sy - 5), sy - 5), (rr(mt), mt - .3), (rr(mt) - .15, mt), (0, mt)], 12, 1, WO, True, True); tk.lathe((0, 0, mz), [(1.6 * q, fy - .1), (1.6 * q, fy + .6), (1.35 * q, fy + .9), (.9 * q, fy + .9)], 12, 5, WO, False, True)
        for y in (sy - sh * .82, sy - sh * .3): k.lathe((0, y, mz), [(rr(y) - .1, 0), (rr(y) + .2, .03), (rr(y) + .2, .5), (rr(y) - .1, .53)], 12, ST_IRON, I)
        if i == NEST:   # keranjang pengintai (hiasan)
            y, r = sy + 2.2, rr(sy + 2.2); tk.lathe((0, y, mz), [(r - .1, 0), (1.5, 0), (2.5, .55), (2.75, 2.3), (2.5, 2.3), (2.3, .75), (r - .1, .75)], 12, 1, WO, False, True); tk.lathe((0, y + 2.25, mz), [(2.45, 0), (2.95, 0), (2.95, .34), (2.45, .34), (2.45, 0)], 12, 5, WO, False)
        yt = sy - 3.6
        for s in (-1, 1):
            E = [V(skin(z, main(z) + RAIL - WALL, s, -.2)) + V((0, railtop(z) - main(z) - RAIL + WALL, 0)) for z in SHROUDS[i]]; a = [V((s * .62, yt, mz + z)) for z in (-.3, 0, .3)]
            for e, c in zip(E, a): k.rope([c, e], .11, 5); tk.box(e + (c - e).normalized() * .5, c - e, (0, 0, 1), 1.0, .48, .42, 5, ch=.06)
            for j in range(2, 18): f = j / 20; k.rope([E[0].lerp(a[0], f), E[1].lerp(a[1], f), E[2].lerp(a[2], f)], .07, 4)
    # tiang haluan & dudukannya, tali antar tiang
    p, q = V((0, y0 + 1.0, BOW + 3.4)), V((0, *SPRIT)); d = q - p; M = V((0, 1, 0)).rotation_difference(d).to_matrix(); n = d.length; e = KW ** .7
    turned(tk, lambda: tk.lathe((0, 0, 0), [(0, 0), (.75 * e, 0), (.68 * e, n * .4), (.4 * e, n), (0, n)], 10, 1, WO, True, True), M, p)
    for f in (.2, .58, .9): r = e * (.75 - .36 * f); turned(k, lambda: k.lathe((0, n * f, 0), [(r - .1, 0), (r + .2, .03), (r + .2, .45), (r - .1, .48)], 10, ST_IRON, I), M, p)
    z = BOW + 3.3; k.beam((-.95 * e, y0 + .7, z), (.95 * e, y0 + .7, z), .9, 1.0, 6, w=(0, 0, 1)); k.beam((0, FY - .1, z), (0, y0 + .5, z), 1.3, .6, 5, w=(1, 0, 0))
    k.rope([q - d.normalized() * .5 + V((0, .35, 0)), (0, MASTS[0][1] - 1.4, MASTS[0][0] - .3)], .12, 6); [k.rope([(0, a[1] - 2.4, a[0] + .3), (0, b[1] - 2.4, b[0] - .3)], .12, 6) for a, b in zip(MASTS, MASTS[1:])]
    # tangga tali di sisi port
    zl = (LADDER, LADDER + 2.2); top = lambda z: V(skin(z, main(z), -1, -.3)) + V((0, RAIL - WALL + .3, 0)); yy = main(LADDER)
    for z in zl: k.rope([top(z), V(skin(z, main(z) + RAIL - WALL, -1, .70))] + [skin(z, yy - .8 - i * 1.6, -1, .70) for i in range(round((yy + 2.4) / 1.6))], .12, 5)
    for i in range(int((yy + 1.6) / 1.12)): y = yy - .7 - i * 1.12; tk.beam(skin(zl[0] - .25, y, -1, .73), skin(zl[1] + .25, y, -1, .73), .32, .24, 3)
    # lentera buritan
    for x in LAMPX: k.beam((x, ROOF + RAIL, zb - .1), (x, ROOF + RAIL + 1.05, zb - .1), .26, .26, ST_IRON, I, w=(1, 0, 0)); cage(k, x, ROOF + RAIL + 1.65, zb - .1, 1.0); k.box((x, ROOF + RAIL + 1.65, zb - .1), (0, 1, 0), (1, 0, 0), 1.16, .8, .8, GLASS, I, ch=.05)
    if CAB:   # isi kabin: meja peta, ranjang kapten, lentera
        y = DECK; zc = Z0 + 9.2; lantern(k, 0, ROOF - 2.1, Z0 + 2.4 + (STERN - Z0 - 2.4) * 2 / 5 + .4, .9, ROOF - .8)
        xt = -6.2 * KC; tk.box((xt, y + 2.55, zc), (0, 0, 1), (1, 0, 0), 6.2, 4.2, .36, 3, ch=.07); [tk.box((xt + a * 1.6, y + 1.2, zc + b * 2.5), (0, 1, 0), (1, 0, 0), 2.4, .45, .45, 6, ch=.05) for a in (-1, 1) for b in (-1, 1)]
        tk.box((xt, y + 2.82, zc), (0, 0, 1), (1, 0, 0), 3.8, 2.7, .24, SAIL_A, I, ch=.03)
        x = 9.2 * KC; tk.box((x, y + .75, zc), (0, 0, 1), (1, 0, 0), 7.4, 3.6, 1.3, 5, ch=.08); tk.box((x, y + 1.62, zc), (0, 0, 1), (1, 0, 0), 7.0, 3.2, .5, SAIL_B, I, ch=.12); tk.box((x, y + 2.05, zc + 2.6), (0, 0, 1), (1, 0, 0), 1.4, 2.6, .5, SAIL_A, I, ch=.14); tk.box((x, y + 1.6, zc + 3.85), (0, 1, 0), (1, 0, 0), 3.0, 3.8, .4, 6, ch=.07)
    if tk is not k:   # hanya kayunya yang dipisah; besi, tali, & kain tetap satu mesh dengan Hull
        for g, f in tk.f.items():
            if g != 'Wood': k.f[g] += f; tk.f[g] = []
        tk.done()
    k.done(); k = K('HoldRoom', 12); lower_deck(k); k.done()

def cloth(k, S_, nu, nv, band, uv):   # kain dua sisi; S_(i, j) titik, None = di luar layar
    P = {(i, j): S_(i, j) for i in range(nu + 1) for j in range(nv + 1)}
    def N(i, j):
        n = V((0, 0, 0))
        for (a, b), (c, d) in (((1, 0), (0, 1)), ((0, 1), (-1, 0)), ((-1, 0), (0, -1)), ((0, -1), (1, 0))):
            p, q = P.get((i + a, j + b)), P.get((i + c, j + d))
            if p and q: n += (p - P[i, j]).cross(q - P[i, j])
        return n.normalized() * .06
    for i in range(nu):
        for j in range(nv):
            c = [q for q in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)) if P[q]]
            if len(c) >= 3:
                n = (P[c[1]] - P[c[0]]).cross(P[c[2]] - P[c[0]]).normalized(); U = [uv(k, *e, band(i, j)) for e in c]; sg = 1 if N(*c[0]).dot(n) > 0 else -1
                for d in (1, -1): k.face(I, [P[e] + N(*e) * d for e in c], U, n * d * sg, True)
def rod(k, p, q, r0, r1, b): p, q = V(p), V(q); d = q - p; turned(k, lambda: k.lathe((0, 0, 0), [(0, 0), (r0, 0), (r1, d.length / 2), (r0, d.length), (0, d.length)], 10, b, WO, True, True), V((0, 1, 0)).rotation_difference(d).to_matrix(), p)
def tri(k, H_, B, A, belly):   # layar segitiga: puncak, ujung, sudut di tiang
    n = 14; J = lambda i, j: None if i + j > n else (lambda a, b: H_ * a + B * b + A * (1 - a - b) + V((-28 * a * b * (1 - a - b) * belly, 0, 0)))(j / n, i / n)
    cloth(k, J, n, n, lambda i, j: j, lambda k, i, j, b: k.uv(I, i * 1.7 + b // 2 * 3, .03 + .94 * (j - b // 2 * 2) / 2, SAIL_A + b // 2 % 2)); m = (H_ + B + A) / 3
    for p, q in ((H_, B), (B, A), (A, H_)): d = q - p; o = V((0, d.z, -d.y)).normalized(); o = o if o.dot(p - m) > 0 else -o; k.rope([e + o * .13 for e in (p, q)], .14, 5)   # tali tepi di luar kain
def build_sails():
    k = K('Sail', 8)
    for i, (mz, mt) in enumerate(MASTS):
        y, h, w0, w1 = SAILS[i]; yz = mz - 1.4; r = .5 * KW ** .7
        rod(k, (-w0 / 2 - 1, y + .35, yz), (w0 / 2 + 1, y + .35, yz), r * .6, r, 6); nx, ny = 14, 14
        F = lambda u, v: V((u * (w0 + (w1 - w0) * v) / 2, y - h * v + 1.5 * (1 - u * u) * v ** 3, yz - .3 - h * .165 * (1 - u * u) * math.sin(math.pi * min(v * .8 + .08, 1))))
        cloth(k, lambda i, j: F(2 * i / nx - 1, j / ny), nx, ny, lambda i, j: (SAIL_A, j), lambda k, i, j, b: k.uv(I, (2 * i / nx - 1) * w0 * .43 + b[1] // 2 * 3, .03 + .94 * (j - b[1] // 2 * 2) / 2, SAIL_A + b[1] // 2 % 2))
        k.rope([F(-1, i / 8) for i in range(9)] + [F(i / 6 - 1, 1) for i in range(1, 13)] + [F(1, 1 - i / 8) for i in range(1, 9)], .22, 5); n = round(w0 / 2.1)
        for j in range(n): k.box((w0 * .92 * (j / (n - 1) - .5), y + .28, yz), (0, 1, 0), (1, 0, 0), 2 * r + .3, .18, 2 * r + .34, ROPE, 'Metal', ch=.02)
        for s in (-1, 1): z = CLEWS[i]; k.rope([(s * (w0 / 2 + .4), y + .8, yz), (s * .4, y + 5.6, mz - .2)], .1, 5); k.rope([F(s, 1), V(skin(z, main(z) + RAIL - WALL + .1, s, -.3))], .1, 5)
    H_, B, A = [V(p) for p in JIB]; tri(k, H_, B, A, KW); mz, mt = MASTS[0]; k.rope([H_, (0, mt - 4.6, mz - .4)], .1, 5); k.rope([B, B + V((0, -.55, -.6))], .12, 5); z = JIB[2][2] - .9
    for s in (-1, 1): k.rope([A, V(skin(z, main(z) + RAIL - WALL + .1, s, -.3))], .1, 5)
    if BACK:   # back sail: dari tiang belakang ke atas buritan, bertumpu di bom
        H_, B, A = [V(p) for p in BACK]; mz, mt = MASTS[-1]; tri(k, H_, B, A, KW * .9); e = (B - A).normalized(); dn = V((0, -.62, 0))
        rod(k, A - e * 1.5 + dn, B + e * 1.0 + dn, .3, .46, 6); [k.box(A.lerp(B, f) + dn * .62, V((0, 1, 0)), (0, 0, 1), 1.2, .2, 1.1, ROPE, 'Metal', ch=.02) for f in (.06, .5, .95)]
        k.rope([H_, (0, mt - 8.2, mz + .45)], .1, 5); [k.rope([B + dn * 1.5, (s * 5.5, ROOF + RAIL + .1, lean(STERN, ROOF) - .1)], .1, 5) for s in (-1, 1)]; k.rope([B + e * .7, (0, mt - 5.5, mz + .4)], .1, 5)
    for f in k.f.values(): f[:] = [([p - V(SLOT['Sail']) for p in pts], uv, s) for pts, uv, s in f]
    k.done()

build_hull(); build_sails(); build_helm(); build_barrel(); w = W / 10.5; mid = DECK - 3; VIEW = dict(
    hero=((-78 * w, 36 * w, -78 * w), (0, 16 * w, -8), 52, (1500, 1300)), hero2=((82 * w, 26 * w, -56 * w), (0, 17 * w, -8), 50, (1500, 1300)), aft=((-58 * w, 36 * w, 72 * w), (0, 14 * w, 0), 44, (1500, 1300)), side=((-190 * w, 18 * w, -10), (0, 18 * w, -10), 62, (1500, 1200)),
    stern=((17 * w, 12 * w, 62 * w), (0, 8, STERN), 50, (1200, 900)), deck=((-14, 30, BOW - 6), (.5, 5, 2), 32, (1300, 950)), hatch=((9, 14.5, H['z1'] + 11), (0, 2, H['z0'] + 3), 28, (1300, 950)),
    low1=((R['x'] - 3.4, FLOOR + 6.4, R['z1'] - 1.4), (-2.5, FLOOR + 3.2, R['z0'] + 4), 18, (1300, 950)), low2=((-2.5, FLOOR + 6.2, R['z0'] + 1.6), (2.5, FLOOR + 3.4, R['z1'] - 4), 18, (1300, 950)),
    helm=((6, ROOF + 8, lean(STERN, ROOF) - 1), (0, ROOF + 1, 0), 30, (1300, 950)), bow=((-24 * w, 13, BOW * 1.75), (0, 8, BOW + 2), 40, (1300, 950)), top=((75 * w, 110 * w, -8), (0, 3, -8), 66, (1300, 950)))
if FORE: VIEW.update(fore=((11, FY + 11, FZ + 17), (-1, FY - 1, FZ - 5), 26, (1300, 950)), fore2=((-10, FY + 7, BOW + 1), (2, FY - 2, FZ + 8), 24, (1300, 950)), stem=((-9, 11, BOW - 17), (0, 7.5, BOW - 3), 50, (1300, 950)), front=((6, 16, BOW - 120), (0, 22, 0), 50, (1200, 1100)))
if CAB: VIEW['room'] = ((-11.5 * KC, DECK + 6.6, Z0 + 1.6), (3, DECK + 2.6, STERN - 2), 19, (1300, 950))
TRY = 'CHECK' in sys.argv; LAX = TRY or 'LAXHOLD' in sys.argv; ZR, _ = checks(('Hull', 'Sail', 'Helm', 'Barrel'), holes=True, stop=not TRY); ZR += checks(('HoldRoom',), stop=not LAX)[0]
if TRY:
    seen = []
    for q in ZR:
        a = (q[0], q[1], round(q[4].x), round(q[4].z), round(-q[4].y))
        if a not in seen and len(seen) < 60: seen.append(a); print('Z', q[0], q[1], f'{q[2]:.3f} luas {q[3]:.2f} di ({q[4].x:.2f}, {q[4].z:.2f}, {-q[4].y:.2f}) arah ({q[5].x:.1f}, {q[5].z:.1f}, {-q[5].y:.1f})')
else:
    export(f'{ID}Kit')
    if HULL == 5 and not os.path.samefile(SCR, OUT): import shutil; shutil.copy(f'{SCR}/{ID}Kit.json', OUT)
if 'NOSHOT' in sys.argv: sys.exit()
# ---------- rakitan untuk pratinjau (tidak ikut diekspor)
build_cannon(); iron_look(); src = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
def place(prefix, at, ry=0):
    for n, o in src.items():
        if n.startswith(prefix): d = bpy.data.objects.new('view', o.data); d.matrix_world = Matrix.Translation((at[0], -at[2], at[1])) @ Matrix.Rotation(ry, 4, 'Z'); bpy.context.scene.collection.objects.link(d)
for n in ('Helm', 'Sail'): place(n, SLOT[n])
for p in SLOT['Cannons']: place('Cannon', p, -math.pi / 2 * (1 if p[0] > 0 else -1))
for p in SLOT['Barrels']: place('Barrel', p)
for n, o in src.items(): o.hide_render = not n.startswith(('Hull', 'HoldRoom'))
b = K('PreviewMan', 1); man(b, 0, ROOF, HELM + 2.8); man(b, -4.5, DECK, CANNONS[0] - 3); man(b, 4.6, DECK, CANNONS[2] - 5); man(b, -4.0, floor(R['z0'] + 8), R['z0'] + 8); man(b, 4.8, FLOOR, 5)
if CAB: man(b, -.5, DECK, Z0 + 5.5)
if FORE: man(b, -4.5, FY, FZ - 3); man(b, 7.2, DECK + 2.4, FZ + 1)
b.done()
def glow(x, y, z, e=700): l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'POINT')); l.data.energy = e; l.data.color = (1, .72, .42); l.data.shadow_soft_size = .4; l.location = (x, -z, y); bpy.context.scene.collection.objects.link(l)
[glow(s * (inner(z, CEIL)[0] - 3), CEIL - 2.4, z) for s in (-1, 1) for z in (R['z0'] + 6, R['z1'] - 6)]
if CAB: glow(0, ROOF - 3, 23, 1100)
sc = bpy.context.scene
for i, n in enumerate([a for a in sys.argv if a in VIEW] or VIEW):
    p, t, f, res = VIEW[n]; low = n.startswith('low')
    if i == 0: shots(f'ld_{n}_', [(p, t, f)], SEA, res, (-.75, .6, 0)); os.replace(f'{SCR}/ld_{n}_0.png', f'{SCR}/ld_{n}.png'); sea = bpy.context.scene.objects.get('Plane')
    if i or low:
        for o in sc.objects:
            if o.name.startswith('Plane'): o.hide_render = low   # laut disembunyikan di dek bawah, sama seperti di game
        cam = sc.camera; P, Q = V((p[0], -p[2], p[1])), V((t[0], -t[2], t[1])); cam.location = P; cam.rotation_euler = (Q - P).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = f; sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = f'{SCR}/ld_{n}.png'; bpy.ops.render.render(write_still=True)
