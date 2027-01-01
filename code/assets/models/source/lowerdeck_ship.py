# Model final kapal pemain ke-3 (Tradewind), ke-4 (Sovereign), ke-5 (Ship5: 3 tiang, geladak depan naik), ke-6 (buritan bertingkat dua), & ke-7 (4 tiang, kabin depan, kamar kapten berbalkon), berdek bawah, sebagai kit: Hull, Sail (semua layar), Helm, Barrel.
# Meriamnya ShipCannonKit (ship_cannon.py). Ukuran: lowerdeck_ship_shape.py. Ship5 punya mesh tambahan HullTop_Wood (tiang, tiang haluan, tangga, isi kabin) supaya tiap mesh < 20.000 segitiga.
# Kapal ke-6 & ke-7 juga punya HullTopDeck_Wood (geladak, sisi dalam dinding, tangga, pagar geladak, balkon). Yang dicat Livery hanya Hull_Wood (kulit luar, dinding luar, muka depan kabin, tepi balkon).
#   HULL=3..7 blender --background --python lowerdeck_ship.py -- <folder .blend/.glb> <folder kerja berisi tex2/> [CHECK] [NOSHOT] [LAXHOLD] [NOHOLD] [nama tampak ...]
# NOHOLD = tanpa interior dek bawah. LAXHOLD = temuan di interior dek bawah (HoldRoom) hanya dicetak, tidak membatalkan ekspor.
# Koordinat: Hull relatif Part "Hull" (laut y=-1.8), haluan = -z. Komponen lain relatif titik slotnya (SLOT).
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from player_ship_kit import *
from lowerdeck_ship_shape import *
C, T, R, H, I = TOP, STAIR, ROOM, HATCH, 'ShipTrim'; CAB = C['cabin']; TOPY = ROOF - .4; THICK = .5; ZB = lean(STERN, DECK); WO = 'Wood'; KW = W / 10.5; DOOR = dict(x=3.0, h=6.4); KC = W / 15.5   # KC = pengali letak isi kabin
BIG, NOHOLD = HULL >= 5, 'NOHOLD' in sys.argv; PC = bool(POOP and POOP['cabin']); PZ = POOP['z0'] if POOP else None; TOP2 = TY - .4; PDOOR = dict(x=2.6, h=6.3); FDOOR = dict(x=2.6, h=6.2); GDH = 6.2   # dinding tingkat atas & tinggi pintu balkon
foot = lambda z: FY if FORE and z < FORE['z1'] else ROOF if z > Z0 else DECK   # lantai geladak depan, tepi belakangnya, & lantai di bawah titik z
STEMY = (main(BOW) - .6, min(main(BOW) - 1.9, KEEL + 1.3 * (DECK + WALL - KEEL)), DECK + 3.4) * BIG + (DECK + 1.6, DECK - .2, DECK - 1.8, .6)   # tinggi titik linggi; Ship5 lebih tinggi, jadi linggi perlu titik tambahan supaya tetap di depan papan
Z = [BOW] + [BOW + q for q in (.1, .4, .9, 1.6, 2.6, 4, 5.6, 7.4)]
while Z[-1] + 3 < Z0: Z.append(round(Z[-1] + ({5: 2.75, 6: 2.5, 7: 2.5}.get(HULL, 2.2)), 2))
Z += [Z0] + [round(Z0 + (STERN - CORNER - Z0) * i / 4, 2) for i in range(1, 5)] + [round(STERN - CORNER * (1 - f), 2) for f in (.35, .62, .82, .95, 1)]
if POOP:   # batas bagian baru jatuh tepat di ruas dinding
    SP = [PZ] + ([GAL['z0'], *GAL['door']] if GAL else []) + ([FORE['z1']] if FCAB else []); Z = sorted([z for z in Z if z in (BOW, Z0, STERN) or all(abs(z - q) > .55 for q in SP)] + SP)
ROWS = {z: rows(z) for z in Z}; NR = len(ROWS[BOW]); NC = 6 if CAB else 2; CS = [i / NC for i in range(NC + 1)]
LAMPX = (-(wall(STERN, TY)[0] - 1.6), wall(STERN, TY)[0] - 1.6) if CAB else (0,)
SLOT = dict(Helm=(0, TY, HELM), Sail=(0, DECK, MASTS[0][0]), Cannons=[(s * CANNON_X[z], DECK, z) for z in CANNONS for s in (-1, 1)], Barrels=[(x, y + 1.8, z) for x, y, z in BARRELS])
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
        runs = [(fr, bk)]; q = i % 4 < 2
        for h in ([] if not hole else hole if isinstance(hole, list) else [hole]):
            if max(abs(x0), abs(x1)) <= h[0] + .01: a_, b_ = runs.pop(); runs += [(a_, flat(h[1])), (flat(h[2]), b_)]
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

if not NOHOLD:
    try: import lowerdeck_hold
    except KeyError as e_:   # denah dek bawah belum mendukung kapal ini
        if e_.args != (HULL,): raise
        NOHOLD = True; print('HoldRoom dilewati: lowerdeck_hold_plan belum mengenal HULL', HULL)
if not NOHOLD: vars(lowerdeck_hold).update({n: v for n, v in globals().items() if not n.startswith('__')}); lower_deck = lowerdeck_hold.lower_deck   # interior dek bawah di berkas sendiri, memakai kit & fungsi berkas ini

def doorwall(k, z, ys, xw, d, h, t=.5, face=-1, kf=None):   # dinding melintang berpintu di tengah: dua muka, kusen. ys = tinggi baris (baris pintu berakhir tepat di ys[i] = ys[0] + .1 + h); face = arah muka depan; kf = mesh muka depannya (ikut dicat Livery)
    n = next(i for i, y in enumerate(ys) if y > ys[0] + .05 + h)
    for j, (a, b) in enumerate(zip(ys, ys[1:])):
        for q, o in ((z, face), (z - face * t, -face)):
            for P in ([(-xw(a), a), (xw(a), a), (xw(b), b), (-xw(b), b)],) if j >= n else ([(-xw(a), a), (-d, a), (-d, b), (-xw(b), b)], [(d, a), (xw(a), a), (xw(b), b), (d, b)]): quad(kf if kf and o == face else k, [V((*p, q)) for p in P], [p[0] + j * 4.3 for p in P], (0, 0, 1, 1), (1, 0, 2)[j % 3], (0, 0, o))
    c = z - face * t / 2; y = ys[0] + .1
    for s in (-1, 1): k.box((s * (d + .1), y + h / 2, c), (0, 1, 0), (1, 0, 0), h + .1, .6, t + .5, 5, ch=.07)
    k.box((0, y + h + .2, c), (1, 0, 0), (0, 1, 0), 2 * d + 1.5, .6, t + .7, 6, ch=.07)
def stairs(k, T, yb, yt, z1, mid=True):   # tangga luar kiri & kanan, pagar tangan di sisi dalam
    n = T['n']; dz = (z1 - T['z0']) / n; dy = (yt - yb) / (n + 1); up = V((0, RAIL, 0))
    for s in (-1, 1):
        a, b = s * T['x0'], s * T['x1']
        for i in range(n): k.box(((a + b) / 2, yb + dy * (i + 1) - .16, T['z0'] + dz * (i + .5)), (1, 0, 0), (0, 0, 1), abs(b - a) - .2, dz + .22, .32, 3 + i % 2, ch=.06)
        for x in (a, b): slab(k, [(T['z0'] - .25, yb), (T['z0'] + .9, yb), (z1 + .1, yt - 1.35), (z1 + .1, yt - .1), (T['z0'] - .25, yb + .85)], x - .2, x + .2, 6)
        p, q = V((a, yb + .4, T['z0'] - .05)), V((a, yt - .3, z1 - .15)); sweep(k, [p + up, q + up], .88, .4, 5)
        for c, e in ((p, .3), (p.lerp(q, .5), .15), (q, 0)) if mid else ((p, .3), (q, 0)): k.beam(c - V((0, e, 0)), c + up, .64, .64, 6, w=(0, 0, 1))
def forecabin(k, kf):   # kabin depan kapal ke-7: atapnya geladak, dinding berpintu, tangga panjang kiri & kanan, ranjang susun kru AI
    F = FORE; x0, x1 = F['x0'], F['x1']; ye = [DECK - .1] + [DECK + FDOOR['h'] * i / 4 for i in range(1, 5)] + [FY - .3]; w = {y: table(lambda z, y=y: (skin(z, y)[0] - .2, lean(z, y)))(FZ) for y in ye}
    wd = table(lambda z: (skin(z, FY)[0] - .3, lean(z, FY))); planked(k, wd, lean(BOW, FY) + .3, FZ + .1, FZ, FY, columns(wd(FZ) * .999, 2.6, 3, 7), under=FY - .3)
    doorwall(k, FZ, ye, w.get, FDOOR['x'], FDOOR['h'], face=1, kf=kf)
    x = wd(FZ) - .1; k.beam((-x, FY - .33, FZ + .1), (x, FY - .33, FZ + .1), .9, .58, 6, w=(0, 1, 0))
    for s in (-1, 1): k.beam((s * (FDOOR['x'] + .5), DECK + .12, FZ + .05), (s * (x - .1), DECK + .12, FZ + .05), .5, .16, 5, w=(0, 1, 0)); k.beam((s * (x - .15), DECK + .2, FZ + .08), (s * (x - .15), FY - .6, FZ + .08), .6, .34, 5, w=(1, 0, 0)); rail(k, [(s * (x1 + .35), FY, FZ - .2), (s * (x - .15), FY, FZ - .2)], RAIL - .13)
    rail(k, [(-x0 + .35, FY, FZ - .2), (x0 - .35, FY, FZ - .2)], RAIL - .13)
    stairs_back(k, F, DECK, FY)
    for z in (FZ - 3.4, FZ - 9.6, FZ - 13.4): x = wd(z) - .45; k.beam((-x, FY - .48, z), (x, FY - .48, z), .5, .5, 5, w=(0, 0, 1))   # balok langit-langit
def stairs_back(k, T, yb, yt):   # tangga yang naik ke arah haluan (kaki di buritan): cermin dari stairs()
    n = T['n']; d = T['d']; dz = d / n; dy = (yt - yb) / (n + 1); up = V((0, RAIL, 0)); a_ = FZ + .35; e_ = FZ + d + .35
    for s in (-1, 1):
        a, b = s * T['x0'], s * T['x1']
        for i in range(n): k.box(((a + b) / 2, yb + dy * (n - i) - .16, a_ + dz * (i + .5)), (1, 0, 0), (0, 0, 1), abs(b - a) - .2, dz + .22, .32, 3 + i % 2, ch=.06)
        for x in (a, b): slab(k, [(e_ + .25, yb), (e_ - .9, yb), (a_ + .05, yt - 1.35), (a_ + .05, yt - .1), (e_ + .25, yb + .85)], x - .2, x + .2, 6)
        p, q = V((a, yb + .4, e_ + .05)), V((a, yt - .3, a_ + .2)); sweep(k, [p + up, q + up], .88, .4, 5)
        for c, e in ((p, .3), (p.lerp(q, .5), .15)): k.beam(c - V((0, e, 0)), c + up, .64, .64, 6, w=(0, 0, 1))
def bunks(k):   # dua ranjang susun di tiap sisi kabin depan
    for s in (-1, 1):
        for z in BUNKZ:
            x = s * BUNKX(z)
            for y in (DECK + .75, DECK + 3.7): k.box((x, y, z), (0, 0, 1), (1, 0, 0), 5.0, 2.5, .36, 4, ch=.05); k.box((x, y + .36, z), (0, 0, 1), (1, 0, 0), 4.5, 2.1, .4, SAIL_B, I, ch=.1); k.box((x, y + .7, z - 1.65), (0, 0, 1), (1, 0, 0), .9, 1.7, .36, SAIL_A, I, ch=.1)
            for a in (-1, 1):
                for b in (-1, 1): k.box((x + a * 1.2, DECK + 2.6, z + b * 2.45), (0, 1, 0), (1, 0, 0), 5.1, .36, .36, 6, ch=.04)
BUNKZ = (FZ - 6.3, FZ - 12.0) if FCAB else (); BUNKX = lambda z: min(table(lambda q, y=y: (skin(q, y)[0] - THICK, lean(q, y)))(z - 2.6) for y in (DECK, DECK + 2.5)) - 1.6   # pusat ranjang: rapat dinding
def unlean(z, y):   # z parameter yang z dunianya = z di tinggi y: dinding samping bertemu dinding depan tepat di sudut
    a, b = z - 4, z + 1
    for _ in range(40): m = (a + b) / 2; a, b = (m, b) if lean(m, y) < z else (a, m)
    return (a + b) / 2
def poop(k, dk, tk):   # tingkat kedua buritan: dinding, geladak kemudi teratas, tangga; kapal ke-7: kamar kapten & balkon
    zz = [z for z in Z if z >= PZ]; nr = 5 if PC else 2; ys = [TOPY] + ([ROOF + GDH * i / 3 for i in range(1, 4)] + [TOP2] if PC else [TOPY + (TOP2 - TOPY) * i / 2 for i in (1, 2)]); nr = len(ys) - 1; BD = (2, 1, 0)
    gap = lambda a, j: GAL and GAL['door'][0] - .01 <= a < GAL['door'][1] - .01 and j < 3; P_ = lambda z, y, s, o=0.: V(wall(unlean(PZ, y) if z == PZ else z, y, s, o))
    for s in (-1, 1):
        for a, b in zip(zz, zz[1:]):
            for j, (c, d) in enumerate(zip(ys, ys[1:])):
                if gap(a, j): continue
                quad(k, [P_(a, c, s), P_(b, c, s), P_(b, d, s), P_(a, d, s)], [z + j * 4.1 for z in (a, b, b, a)], (0, 0, 1, 1), BD[j % 3], (s, 0, 0), True)
                if PC: quad(dk, [P_(a, c, s, -THICK), P_(b, c, s, -THICK), P_(b, d, s, -THICK), P_(a, d, s, -THICK)], [z + j * 5 for z in (a, b, b, a)], (0, 0, 1, 1), BD[(j + 1) % 3], (-s, 0, 0), True)
        k.beam(P_(PZ, ROOF + .1, s, -.12), P_(PZ, TOP2, s, -.12), .7, .85, 6, w=(0, 0, 1))
    B = lambda x, y, o=0.: V((x, y, lean(STERN, y) + o))
    for j, (c, d) in enumerate(zip(ys, ys[1:])):
        for o, q, g in ((0, 1, k), (-THICK, -1, dk))[:2 if PC else 1]: a, b = wall(STERN, c)[0], wall(STERN, d)[0]; quad(g, [B(-a, c, o), B(a, c, o), B(b, d, o), B(-b, d, o)], [e + j * 5 for e in (-a, a, b, -b)], (0, 0, 1, 1), BD[(j + (o != 0)) % 3], (0, 0, q))
    xw = lambda y: P_(PZ, y, 1)[0] - .2
    if PC: doorwall(dk, PZ, [ROOF - .1] + [ROOF + PDOOR['h'] * i / 4 for i in range(1, 5)] + [TOP2], xw, PDOOR['x'], PDOOR['h'], kf=k)
    else:
        for j, (c, d) in enumerate(zip([ROOF - .1, (ROOF + TOP2) / 2], [(ROOF + TOP2) / 2, TOP2])): quad(k, [V(p) for p in ((-xw(c), c, PZ), (xw(c), c, PZ), (xw(d), d, PZ), (-xw(d), d, PZ))], [e + j * 4.3 for e in (-xw(c), xw(c), xw(d), -xw(d))], (0, 0, 1, 1), 1 - j, (0, 0, -1))
        for s in (-1, 1):
            for p in (1.9, POOP['x0'] - .5): dk.beam((s * p, ROOF + .1, PZ - .08), (s * p, TY - .7, PZ - .08), .5, .54, 5, w=(1, 0, 0))
    wr = table(lambda z: (wall(max(z, PZ), TY)[0] + .1, lean(z, TY))); zf, zb = PZ - .5, lean(STERN, TY) + .1; planked(dk, wr, zf, zb, lean(PZ, TY), TY, columns(wr(lean(PZ, TY)) * .999, 2.6, 3, 7), under=TY - .3)
    R_ = [V((wr(lean(z, TY)), TY - .2, lean(z, TY) + (.1 if z == STERN else 0))) for z in zz]; R_ = [V((R_[0].x, TY - .2, zf))] + R_; mir = lambda L: [V((-p.x, p.y, p.z)) for p in L]; sweep(dk, R_, .5, .9, 5); sweep(dk, mir(R_), .5, .9, 5)
    for z in (zf, zb): x = (R_[0].x if z == zf else wr(z)) + (.36 if z == zf else .4); dk.beam((-x, TY - .33, z), (x, TY - .33, z), .9, .5, 6, w=(0, 1, 0))
    if PC:
        for z in CBEAM: x = wr(z) - .6; dk.beam((-x, TY - .5, z), (x, TY - .5, z), .5, .5, 5, w=(0, 0, 1))
    q = V((0, .24, 0)); Rr = [p + q - V((.36, 0, 0)) for p in R_]; f = zf + .16; x0, x1 = POOP['x0'], POOP['x1']; Rr[0].z = f
    rail(dk, [(-x0 + .35, TY, f), (x0 - .35, TY, f)], RAIL - .13); rail(dk, Rr, RAIL); rail(dk, mir(Rr), RAIL); rail(dk, [(Rr[-1].x, TY, zb - .16), (-Rr[-1].x, TY, zb - .16)], RAIL - .13, False, False)
    for s in (-1, 1): rail(dk, [(s * (x1 + .35), TY, f), (s * (Rr[0].x - .3), TY, f)], RAIL - .13, True, False)
    stairs(dk, dict(POOP, z0=PZ - .5 - POOP['d']), ROOF, TY, zf - .3, PC)
    if not PC: return
    pane(k, lambda u, y: B(-u, y, -THICK / 2), -7.6, 7.6, ROOF + 1.9, ROOF + 6.1, 8)
    for s in (-1, 1): pane(k, lambda u, y: wall(u, y, s, -THICK / 2), PZ + .75, GAL['z0'] - .35, ROOF + 2.6, ROOF + 5.4, 2)
    captain(tk); balcony(k, dk)
CBEAM = [lean(PZ, TY) + 2.6 + i * 3.85 for i in range(5)] if PC else ()
def captain(k):   # kamar kapten: ranjang di dinding depan, meja & kursi di depan jendela buritan, lentera
    y = ROOF; z = CAP['bed'][1]; x = CAP['bed'][0]; lantern(k, -8.5, TY - 1.9, min(CBEAM, key=lambda q: abs(q - CAP['desk'])), .9, TY - .7)
    k.box((x, y + .75, z), (1, 0, 0), (0, 0, 1), 7.4, 3.6, 1.3, 5, ch=.08); k.box((x, y + 1.62, z), (1, 0, 0), (0, 0, 1), 7.0, 3.2, .5, SAIL_B, I, ch=.12); k.box((x - 2.6, y + 2.05, z), (1, 0, 0), (0, 0, 1), 1.4, 2.6, .5, SAIL_A, I, ch=.14); k.box((x - 3.85, y + 1.6, z), (0, 1, 0), (0, 0, 1), 3.0, 3.8, .4, 6, ch=.07)
    z = CAP['desk']; k.box((0, y + 2.75, z), (1, 0, 0), (0, 0, 1), 7.0, 3.2, .36, 3, ch=.07)
    for s in (-1, 1): k.box((s * 2.5, y + 1.3, z), (0, 1, 0), (1, 0, 0), 2.6, 1.3, 2.6, 5, ch=.06); [k.box((s * 2.5, y + .8 + i * .95, z - 1.36), (1, 0, 0), (0, 1, 0), 1.0, .72, .16, 4, ch=.04) for i in range(2)]
    k.box((.3, y + 3.02, z), (1, 0, 0), (0, 0, 1), 3.0, 2.0, .24, SAIL_A, I, ch=.03); k.lathe((-2.5, y + 2.91, z + .3), [(0, 0), (.3, 0), (.3, .1), (.15, .14), (.15, .7), (0, .74)], 8, SAIL_A, I)
    z = CAP['chair']; k.box((0, y + 1.6, z), (1, 0, 0), (0, 0, 1), 1.9, 1.8, .3, 4, ch=.06); k.box((0, y + 3.0, z + .8), (1, 0, 0), (0, 1, 0), 1.9, 2.4, .28, 5, ch=.06)
    for a in (-1, 1):
        for b in (-1, 1): k.box((a * .75, y + .72, z + b * .7), (0, 1, 0), (1, 0, 0), 1.45, .28, .28, 6, ch=.04)
CAP = dict(bed=(-8.0, PZ + 2.6), desk=lean(STERN, ROOF) - 6.0, chair=lean(STERN, ROOF) - 3.1) if PC else {}
def balcony(k, dk):   # balkon melingkari buritan (ala Galleon Sea of Thieves): lantai, tepi, pagar, siku lengkung, kusen pintu
    G = [(V(a), V(b)) for a, b in gallery()]; L = [0]; w = GAL['w']
    for (_, p), (_, q) in zip(G, G[1:]): L.append(L[-1] + (q - p).length)
    for s in (-1, 1):
        m = lambda p: V((s * p.x, p.y, p.z)); at = lambda i, f, y=0.: m(G[i][0].lerp(G[i][1], f)) + V((0, y, 0)); F_ = [.035, .28, .52, .76, .99]
        for j, (f0, f1) in enumerate(zip(F_, F_[1:])):
            for i in range(len(G) - 1):
                for y, n in ((0., 1), (-.4, -1)):
                    P = [at(i, f0, y), at(i + 1, f0, y), at(i + 1, f1, y), at(i, f1, y)]; u = [L[i] + j * 3.1, L[i + 1] + j * 3.1]
                    if (P[0] - P[1]).length < 1e-3: P, U, vv = [P[0], P[2], P[3]], [u[0], u[1], u[0]], (0, 1, 1)
                    else: U, vv = [u[0], u[1], u[1], u[0]], (0, 0, 1, 1)
                    quad(dk, P, U, vv, 3 + j % 2 if n > 0 else 1, (0, n, 0))
        O = [m(b) for _, b in G]; sweep(k, [p + V((0, -.3, 0)) for p in O], .5, .86, 5)
        a, b = at(0, .03), at(0, 1.); k.beam(a + V((0, -.18, -.1)), b + V((s * .36, -.18, -.1)), .84, .5, 6, w=(0, 1, 0))
        K_ = [at(i, .955) for i in range(len(G))]; rail(dk, [at(0, .06) + V((0, 0, .14)), K_[0] + V((0, 0, .14))], RAIL - .13, True, False); rail(dk, K_, RAIL, True, False, 2.1)
        for p, e in braces(s):   # siku lengkung: kakinya menempel di dinding pada tiap tinggi
            u_ = V((e.z, 0, -e.x)); sweep(dk, [p + e * (lambda r: r + (w - r) * q)(reach(p, e, ROOF + y)) + V((0, y, 0)) for q, y in ((.93, -.68), (.7, -1.0), (.42, -1.55), (.2, -2.3), (.05, -3.2), (0, -3.8))], .62, .66, 5, side=u_); dk.beam(p - e * .2 + V((0, -.72, 0)), p + e * (w - .2) + V((0, -.72, 0)), .36, .42, 6, w=u_)
        z0, z1 = GAL['door']; c = lambda u, y: V(wall(u, y, s, -THICK / 2))   # kusen pintu balkon (tanpa daun)
        for u in (z0, z1): a, b = c(u, ROOF), c(u, ROOF + GDH); t = (c(u + .1, ROOF) - c(u - .1, ROOF)).normalized(); dk.beam(a, b + V((0, .1, 0)), .6, 1.0, 5, w=t)
        a, b = c(z0, ROOF + GDH + .2), c(z1, ROOF + GDH + .2); t = (b - a).normalized(); dk.beam(a - t * .65, b + t * .65, .6, 1.2, 6, w=(0, 1, 0))
def braces(s):   # (titik di dinding, arah keluar) tiap siku satu sisi: dua di lambung, satu di sudut, dua di buritan (di luar & tepat di jeruji jendela bawah)
    G = [(V(a), V(b)) for a, b in gallery()]; L = [0]; out = []
    for (_, p), (_, q) in zip(G, G[1:]): L.append(L[-1] + (q - p).length)
    def at(d): i = max(j for j in range(len(L) - 1) if L[j] <= d); t = (d - L[i]) / (L[i + 1] - L[i]); return G[i][0].lerp(G[i + 1][0], t), G[i][1].lerp(G[i + 1][1], t)
    for d in (.045 * L[-1], .28 * L[-1], .52 * L[-1], L[-1] - 5.4 * KC - 1.3, L[-1] - 1.8 * KC): p, o = at(d); e = (o - p).normalized(); out.append((V((s * p.x, p.y, p.z)), V((s * e.x, 0, e.z))))
    return out
def reach(p, e, y):   # jarak dari p ke dinding sebenarnya di tinggi y, searah e
    q = [wall(z, y) if y > main(z) else skin(z, y) for z in Z if z >= GAL['z0'] - 4]; q = [(a[0], a[2]) for a in q] + [(0, lean(STERN, y))]; q = [(-x, z) for x, z in q[::-1]] + q; best = 0
    for (x0, z0), (x1, z1) in zip(q, q[1:]):
        dx, dz = x1 - x0, z1 - z0; n = e.x * dz - e.z * dx
        if abs(n) < 1e-9: continue
        t = ((x0 - p.x) * dz - (z0 - p.z) * dx) / n; u = ((x0 - p.x) * e.z - (z0 - p.z) * e.x) / n
        if -1e-6 <= u <= 1 + 1e-6 and abs(t) < 4: best = t
    return best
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

DCOL = lambda w: columns(w, H['x'], 3, {3: 6, 4: 7, 5: 8}.get(HULL, 9)) if not HATCH2 else (lambda L: sorted(L + [-HATCH2['x'], HATCH2['x']]))([x for x in columns(w, H['x'], 3, 10)])
def build_hull():
    k = K('Hull', 11); tk = K('HullTop', 13) if FORE else k; dk = K('HullTopDeck', 14) if POOP else k; cz = [z for z in Z if z >= Z0]; zr = [z for z in Z if z >= BOW + .09]; zw = [z for z in Z if z >= BOW + .09]; hb = HB; up_ = lift(STERN)
    for s in (-1, 1):
        for a, b in zip(Z, Z[1:]):
            for j in range(NR - 1):   # kulit luar
                t0, t1 = j, j + 1
                P = [outer(a, t0, s), outer(b, t0, s), outer(b, t1, s), outer(a, t1, s)]; o = V((s, -1 if j < 5 else 0, -1 if a < MID else 1 if a > STERN - CORNER else 0))
                quad(k, P, [z + j * 3.7 for z in (a, b, b, a)], (0, 0, 1, 1), 7 if j < 5 else (0, 2, 1)[j % 3], o, True)
            if b > Z0 and not CAB: continue   # kolong geladak buritan tertutup
            if FCAB and b <= FORE['z1']:   # kabin depan: dinding luar sampai atapnya, sisi dalam di bawah & di atas geladak atap
                sk = lambda z, y, d=0.: (lambda q: V((s * max(q[0] - d, 0), q[1], q[2])))(skin(z, y)); ya, yb = main(a), main(b); lo = [DECK - .1, DECK + 2.3, DECK + 4.7, FY - .2]
                if max(ya, yb) < FY: [quad(k, [sk(a, ya + (FY - ya) * f), sk(b, yb + (FY - yb) * f), sk(b, yb + (FY - yb) * g), sk(a, ya + (FY - ya) * g)], (a, b, b, a), (0, 0, 1, 1), 2 * (f > 0), (s, 0, 0), True) for f, g in ((0, .5), (.5, 1))]
                elif min(ya, yb) < FY: quad(k, [sk(a, ya), sk(b, yb), sk(b, FY), sk(a, max(ya, FY))][:3 if ya >= FY else 4], (a, b, b, a)[:3 if ya >= FY else 4], (0, 0, 1, 1), 0, (s, 0, 0), True)
                for r, (p, q) in enumerate(zip(lo, lo[1:])): quad(dk, [sk(a, p, THICK), sk(b, p, THICK), sk(b, q, THICK), sk(a, q, THICK)], (a + r * 5, b + r * 5, b + r * 5, a + r * 5), (0, 0, 1, 1), (2, 0, 1)[r], (-s, 0, 0), True)
                if max(ya, yb) > FY + .02: quad(dk, [sk(a, FY - .1, THICK), sk(b, FY - .1, THICK), sk(b, max(yb, FY), THICK), sk(a, max(ya, FY), THICK)], (a, b, b, a), (0, 0, 1, 1), 1, (-s, 0, 0), True)
                continue
            rows = [((FY if FORE and b < FORE['z1'] - .5 else DECK) - .1, None)] + ([(None, 0.)] if b <= Z0 else [(None, f) for f in CS])   # dinding dalam sampai tutup pagar / atap
            def inn(z, r): y, f = r; q = skin(z, y) if f is None else wall(z, main(z) + (TOPY - main(z)) * f); return V((s * max(q[0] - THICK, 0), q[1], q[2]))
            for r, (p, q) in enumerate(zip(rows, rows[1:])): quad(dk, [inn(a, p), inn(b, p), inn(b, q), inn(a, q)], (a + r * 5, b + r * 5, b + r * 5, a + r * 5), (0, 0, 1, 1), (2, 0, 1)[r % 3], (-s, 0, 0), True)
        for a, b in zip(cz, cz[1:]):   # dinding luar kabin / geladak buritan
            for r, (f0, f1) in enumerate(zip(CS, CS[1:])): quad(k, [cab(a, f0, s), cab(b, f0, s), cab(b, f1, s), cab(a, f1, s)], [z + r * 4.1 for z in (a, b, b, a)], (0, 0, 1, 1), (1, 0, 2)[r % 3], (s, 0, 0), True)
        if FCAB: sweep(k, [skin(z, foretop(z) + .06, s, -.28) for z in zr if z <= FORE['z1']], 1.1, .4, 5); sweep(k, [skin(z, min(main(z), foretop(z) - .46), s, .14) for z in [z for z in zr if z <= FORE['z1']][::-2][::-1]], .26, .42, 5); k.beam(V(skin(FORE['z1'], main(FORE['z1']) - .6, s, -.1)), V(skin(FORE['z1'], FY - .2, s, -.1)), 1.4, .8, 6, w=(0, 0, 1))
        sweep(k, [skin(z, main(z) + .06, s, -.28) for z in zr if (FORE['z1'] if FCAB else BOW) <= z <= Z0], 1.1, .4, 5); sweep(k, [skin(z, main(z), s, .02) for z in cz], .5, .42, 5)
        nose = lambda f: [(s * .25, f(BOW), lean(BOW, f(BOW)) - .1)] if BIG else []   # ujung lis & pita masuk ke linggi, tidak menggantung
        for y in (DECK - .65, DECK - .65 - hb): sweep(k, nose(lambda q: y + lift(q)) + [proud(z, lambda q: y + lift(q), s, .06) for z in zw], .5, .42, 6)
        [sweep(k, nose(lambda q: DECK - .65 - hb * f + lift(q)) + [proud(z, lambda q: DECK - .65 - hb * f + lift(q), s, -.04 + (.16 * max(0, min(1, (BOW + 14 - z) / 9)) if BIG else 0)) for z in zw], .4, .35 * hb, b, ch=.07) for f, b in ((.324, 4), (.676, 3))]   # pita kayu terang
        at = lambda z: V(skin(z, main(z), s, -.3)) + V((0, .2, 0))
        if FCAB: q = [BOW + .3] + [z for z in Z if BOW + .7 < z < FORE['z1'] - .8] + [FORE['z1'] - .35]; rail(k, [V(skin(z, foretop(z), s, -.3)) + V((0, .2, 0)) for z in q], [railtop(z) - foretop(z) - .2 for z in q])
        g = [FORE['z1'] + .75 if FCAB else BOW + .3] + [e for z in CANNONS for e in (z - GUNGAP, z + GUNGAP)] + [Z0 - .75]
        for a, b in zip(g[::2], g[1::2]): q = [a] + sorted([z for z in Z if a + .4 < z < b - .4] + ([FORE['z1'] + .2] if FORE and not FCAB and a < FORE['z1'] < b else [])) + [b]; rail(k, [at(z) for z in q], [railtop(z) - main(z) - .2 for z in q] if FORE else RAIL - WALL - .2)
        k.beam(V(skin(Z0, DECK - 1.2, s, -.12)), V(wall(Z0, TOPY, s, -.12)), 1.3, .85, 6, w=(0, 0, 1))   # tiang sudut
        if POOP: sweep(k, [wall(STERN, main(STERN) - .2 + (TY - .6 - main(STERN)) * i / 10, s, -.1) for i in range(11)], .74, .8, 6, side=(0, 0, 1))
        else: k.beam(V(wall(STERN, main(STERN) - .2, s, -.1)), V(wall(STERN, TOPY, s, -.1)), .8, .8, 6, w=(0, 0, 1))
        if POOP:   # tiang sudut dalam kabin: menutup ujung lis & tiang luar yang tembus
            for a, b in ((DECK - .05, ROOF - .35),) + (((ROOF - .05, TY - .35),) if PC else ()): sweep(dk, [(lambda q: V((s * (q[0] - .95), y, lean(STERN, y) - .95)))(skin(STERN, y) if y < main(STERN) else wall(STERN, y)) for y in [a + (b - a) * i / 8 for i in range(9)]], 1.3, 1.3, 5, side=(0, 0, 1))
        sweep(k, [outer(STERN, t, s, -.16) for t in range(2, NR)], .6, .55, 6, side=(0, 0, 1))
        if FCAB: pane(k, lambda u, y: skin(u, y, s, -THICK / 2), FORE['z1'] - 4.0, FORE['z1'] - 1.2, FY - 2.3, FY - .95, 3, False)
        if CAB: [pane(k, lambda u, y: wall(u, y, s, -THICK / 2), u, u + 3.8, DECK + 3.6, DECK + 6.2, 3) for u in (Z0 + 2.0, Z0 + 7.6)]
    # buritan & dinding belakang kabin
    rows = [(*[outer(STERN, t, 1) for t in q], (0, 2, 1)[j % 3] if j >= 5 else 7) for j, q in enumerate(zip(range(NR), range(1, NR)))] + [(*[cab(STERN, f, 1) for f in q], (1, 0, 2)[j % 3]) for j, q in enumerate(zip(CS, CS[1:]))]; m = lambda p: V((-p.x, p.y, p.z))
    for j, (p, q, bd) in enumerate(rows):
        P = [m(p), p, q, m(q)]; quad(k, P, [c.x + j * 5 for c in P], (0, 0, 1, 1), bd, (0, 0, 1))
        if CAB and q.y > DECK: f = max(0, (DECK - .1 - p.y) / (q.y - p.y)); P = [c - V((0, 0, THICK)) for c in (m(p.lerp(q, f)), p.lerp(q, f), q, m(q))]; quad(dk, P, [c.x + j * 5 for c in P], (f, f, 1, 1), bd, (0, 0, -1))
    B = lambda x, y, o=0.: V((x, y, lean(STERN, y) + o)); yl = DECK - .65 - hb + up_; yw = DECK - .65 + up_   # lis buritan bertemu lis samping
    for y, bd in ((main(STERN), 5), (yw, 6), (yl, 6)): x = skin(STERN, y)[0] + .1; k.beam(B(-x, y, .08), B(x, y, .08), .68, .5, bd, w=(0, 1, 0))
    if CAB: pane(k, lambda u, y: B(-u, y, -THICK / 2), -5.4 * KC, 5.4 * KC, main(STERN) + .75, main(STERN) + (3.4 if not GAL else 3.15), 6)
    else: pane(k, lambda u, y: B(-u, y, -THICK / 2), -4.2, 4.2, yw + .5, main(STERN) - .8, 5, False)
    ym = (yw + yl) / 2; k.box(B(0, ym, .12), (1, 0, 0), B(0, ym + .5) - B(0, ym - .5) if POOP else (0, 1, 0), 6.4 * S, 1.45 * S, .4, 3, ch=.07)   # papan nama
    # dinding depan kabin + pintu, atau dinding tegak geladak buritan
    xw = lambda y: (skin(Z0, y) if y < main(Z0) else wall(Z0, y))[0] - .2; d = DOOR['x']
    if CAB:
        ys = [DECK - .1] + [DECK + DOOR['h'] * i / 5 for i in range(1, 6)] + [DECK + (DOOR['h'] + TOPY - DECK) / 2, TOPY]
        for j, (a, b) in enumerate(zip(ys, ys[1:])):
            for z, n in ((Z0, -1), (Z0 + .5, 1)):
                for P in ([(-xw(a), a), (xw(a), a), (xw(b), b), (-xw(b), b)],) if j >= 5 else ([(-xw(a), a), (-d, a), (-d, b), (-xw(b), b)], [(d, a), (xw(a), a), (xw(b), b), (d, b)]): quad(k if n < 0 else dk, [V((*p, z)) for p in P], [p[0] + j * 4.3 for p in P], (0, 0, 1, 1), (1, 0, 2)[j % 3], (0, 0, n))
        for s in (-1, 1): dk.box((s * (d + .1), DECK + DOOR['h'] / 2, Z0 + .25), (0, 1, 0), (1, 0, 0), DOOR['h'] + .1, .6, 1.0, 5, ch=.07)
        dk.box((0, DECK + DOOR['h'] + .2, Z0 + .25), (1, 0, 0), (0, 1, 0), 2 * d + 1.5, .6, 1.2, 6, ch=.07)
    else:
        ys = [DECK - .1, DECK + 1.0, DECK + 2.0, TOPY]
        for j, (a, b) in enumerate(zip(ys, ys[1:])): P = [(-xw(a), a), (xw(a), a), (xw(b), b), (-xw(b), b)]; quad(dk, [V((*p, Z0)) for p in P], [p[0] + j * 4.3 for p in P], (0, 0, 1, 1), (1, 0, 2)[j % 3], (0, 0, -1))
    # geladak & geladak kemudi
    wd = table(lambda z: (skin(z, DECK)[0] - .3, lean(z, DECK))); planked(dk, wd, FZ - .6 if FORE and not FCAB else lean(BOW, DECK) + .3, ZB - .3 if CAB else Z0 + .2, MID, DECK, DCOL(wd(MID) * .999), hole=[(h['x'], h['z0'], h['z1']) for h in (H, HATCH2) if h])
    wr = table(lambda z: (wall(max(z, Z0), ROOF)[0] + .1, lean(z, ROOF))); zf, zb = Z0 - .5, lean(STERN, ROOF) + .1; planked(dk, wr, zf, zb, Z0, ROOF, columns(wr(Z0) * .999, 2.6, 3, {3: 5, 4: 7, 5: 8}.get(HULL, HULL + 2)), under=ROOF - .3)
    zz = [zf] + cz[1:]; rim = lambda s: [V((s * wr(lean(z, ROOF)), ROOF - .2, lean(z, ROOF) + (.1 if z == STERN else 0))) for z in zz]
    if POOP:
        for s in (-1, 1): r = [p for p in rim(s) if p.z < lean(PZ, ROOF) - .05]; c = V((s * wr(lean(PZ, ROOF)), ROOF - .2, lean(PZ, ROOF))); sweep(dk, r + [c], .5, .9, 5); low = V((0, -.24, 0)); sweep(dk, [p + low for p in [c] + rim(s)[len(r) + 1:]], .5, .56, 5)   # di bawah tingkat atas lebih rendah: ambang pintu balkon rata
    else:
        for s in (-1, 1): sweep(k, rim(s), .5, .9, 5)
    for z in (zf,) if POOP else (zf, zb): x = wr(z) + (.2 if z == zf else .34); dk.beam((-x, ROOF - .33, z), (x, ROOF - .33, z), .9, .5, 6, w=(0, 1, 0))
    if CAB:
        for i in range(5): z = Z0 + 2.4 + (STERN - Z0 - 2.4) * i / 5 + .4; x = wr(z) - .6; yb = ROOF - (.5 if POOP else .62); dk.beam((-x, yb, z), (x, yb, z), .5, .5, 5, w=(0, 0, 1))   # balok langit-langit
    q = V((0, .24, 0)); Rr = [p + q - V((.36, 0, 0)) for p in rim(1)]; L = [V((-p.x, p.y, p.z)) for p in Rr]; f = Rr[0].z + .16
    if POOP:   # pagar geladak tengah berhenti di dinding tingkat atas
        e = lean(PZ, ROOF) - .45; x = wr(e) - .36; keep = [p for p in Rr if p.z < e - .8] + [V((x, ROOF + .04, e))]; rail(dk, keep, RAIL); rail(dk, [V((-p.x, p.y, p.z)) for p in keep], RAIL); rail(dk, [(-T['x0'] + .35, ROOF, f), (T['x0'] - .35, ROOF, f)], RAIL - .13)
        for s in (-1, 1): rail(dk, [(s * (T['x1'] + .35), ROOF, f), (s * (Rr[0].x - .3), ROOF, f)], RAIL - .13, True, False)
        poop(k, dk, tk)
    else: rail(k, [(-T['x0'] + .35, ROOF, f), (T['x0'] - .35, ROOF, f)], RAIL - .13); rail(k, Rr, RAIL); rail(k, L, RAIL); rail(k, [(Rr[-1].x, ROOF, zb - .16), (-Rr[-1].x, ROOF, zb - .16)], RAIL - .13, False, False)
    if FCAB: forecabin(dk, k); bunks(tk); lantern(tk, 9, FY - 1.8, FZ - 2.6, .8, FY - .75)   # di tepi: di tengah ruangan menutupi kamera pemain
    elif FORE: foredeck(dk)
    # tangga luar kiri & kanan
    stairs(dk, T, DECK, ROOF, zf - .3, CAB)
    # linggi, lunas, ganjal buritan, daun kemudi
    y0 = main(BOW); zs = STERN - .6; za = .64 * STERN; sweep(k, [(0, y0 + 2.5, lean(BOW, y0) - .45)] + [(0, y, lean(BOW, y) - .3) for y in STEMY] + [(0, keel(z) - .25, lean(z, keel(z))) for z in Z if BOW + .8 < z < .5 * BOW] + [(0, KEEL - .25, zs)], 1.0 * S, 1.2, 5, side=(1, 0, 0))
    sweep(k, [(0, y, lean(BOW, y) + (1.2 if BIG else 1.0)) for y in [DECK - .2 + (y0 - .1 - DECK) * i / 5 for i in range(6)]], (1.0 if BIG else 1.5) * S, 1.5, 5, side=(1, 0, 0))   # linggi dalam: menutup pertemuan dinding di haluan
    zq = [za + (zs + .2 - za) * i / 8 for i in range(9)]; slab(k, [(z, keel(z) + .25) for z in zq] + [(zs + .25, KEEL), (za, KEEL)], -.32, .32, 7)
    g = zs + .45; slab(k, [(g, KEEL - .75), (g, -2.2), (g + 1.35, 1.0), (g + 2.3, 1.0), (g + 2.9, -1.4), (g + 3.1, KEEL - .75)], -.36, .36, 6)
    for y in (KEEL + 1.7, KEEL + 3.6): k.box((0, y, g + .35), (0, 0, 1), (1, 0, 0), 2.6, 1.0, .4, ST_IRON, I, ch=.05)
    # tiang, gelang besi, keranjang pengintai, tangga tali tiang
    for i, (mz, mt) in enumerate(MASTS):
        q = KW ** .7; sy, sh = SAILS[i][:2]; fy = foot(mz); ym = max(14, fy + 2) if POOP else 14; rr = lambda y: q * (.95 - .5 * (y - fy) / (mt - fy))
        tk.lathe((0, 0, mz), [(1.0 * q, fy - .2), (rr(ym), ym), (rr(sy - 5), sy - 5), (rr(mt), mt - .3), (rr(mt) - .15, mt), (0, mt)], 12, 1, WO, True, True); tk.lathe((0, 0, mz), [(1.6 * q, fy - .1), (1.6 * q, fy + .6), (1.35 * q, fy + .9), (.9 * q, fy + .9)], 12, 5, WO, False, True)
        if fy > DECK + 5: tk.lathe((0, 0, mz), [(1.0 * q, DECK - .2), (1.0 * q, fy - .25)], 12, 1, WO, True, True); tk.lathe((0, 0, mz), [(1.45 * q, DECK - .1), (1.45 * q, DECK + .5), (1.2 * q, DECK + .75), (.9 * q, DECK + .75)], 12, 5, WO, False, True)   # menembus kabin
        for y in (sy - sh * .82, sy - sh * .3): k.lathe((0, y, mz), [(rr(y) - .1, 0), (rr(y) + .2, .03), (rr(y) + .2, .5), (rr(y) - .1, .53)], 12, ST_IRON, I)
        if i == NEST:   # keranjang pengintai (hiasan)
            y, r = sy + 2.2, rr(sy + 2.2); tk.lathe((0, y, mz), [(r - .1, 0), (1.5, 0), (2.5, .55), (2.75, 2.3), (2.5, 2.3), (2.3, .75), (r - .1, .75)], 12, 1, WO, False, True); tk.lathe((0, y + 2.25, mz), [(2.45, 0), (2.95, 0), (2.95, .34), (2.45, .34), (2.45, 0)], 12, 5, WO, False)
        yt = sy - 3.6
        for s in (-1, 1):
            E = [V(skin(z, main(z) + RAIL - WALL, s, -.2)) + V((0, railtop(z) - main(z) - RAIL + WALL, 0)) for z in SHROUDS[i]] if mz < Z0 else [V(wall(z, ROOF, s, -.26)) + V((0, RAIL + .1, 0)) for z in SHROUDS[i]]; a = [V((s * .62, yt, mz + z)) for z in (-.3, 0, .3)]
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
    for z in zl: k.rope([top(z), V(skin(z, main(z) + RAIL - WALL, -1, .70))] + [skin(z, yy - .8 - i * 1.6, -1, .70) for i in range(round((yy + .6 - SEA) / 1.6))], .12, 5)
    for i in range(int((yy - .2 - SEA) / 1.12)): y = yy - .7 - i * 1.12; tk.beam(skin(zl[0] - .25, y, -1, .73), skin(zl[1] + .25, y, -1, .73), .32, .24, 3)
    # lentera buritan
    zl_ = lean(STERN, TY)
    for x in LAMPX: k.beam((x, TY + RAIL, zl_), (x, TY + RAIL + 1.05, zl_), .26, .26, ST_IRON, I, w=(1, 0, 0)); cage(k, x, TY + RAIL + 1.65, zl_, 1.0); k.box((x, TY + RAIL + 1.65, zl_), (0, 1, 0), (1, 0, 0), 1.16, .8, .8, GLASS, I, ch=.05)
    if CAB:   # isi kabin: meja peta, ranjang kapten, lentera
        y = DECK; zc = Z0 + 9.2; lantern(k, 0, ROOF - 2.1, Z0 + 2.4 + (STERN - Z0 - 2.4) * 2 / 5 + .4, .9, ROOF - .8)
        xt = -6.2 * KC; tk.box((xt, y + 2.55, zc), (0, 0, 1), (1, 0, 0), 6.2, 4.2, .36, 3, ch=.07); [tk.box((xt + a * 1.6, y + 1.2, zc + b * 2.5), (0, 1, 0), (1, 0, 0), 2.4, .45, .45, 6, ch=.05) for a in (-1, 1) for b in (-1, 1)]
        tk.box((xt, y + 2.82, zc), (0, 0, 1), (1, 0, 0), 3.8, 2.7, .24, SAIL_A, I, ch=.03)
        x = 9.2 * KC
        if PC: [crate(tk, x + d, y + .22, zc + e, c_) for d, e, c_ in ((.3, -2.2, 2.6), (.6, 1.2, 2.2))]   # ranjangnya di kamar kapten
        else: tk.box((x, y + .75, zc), (0, 0, 1), (1, 0, 0), 7.4, 3.6, 1.3, 5, ch=.08); tk.box((x, y + 1.62, zc), (0, 0, 1), (1, 0, 0), 7.0, 3.2, .5, SAIL_B, I, ch=.12); tk.box((x, y + 2.05, zc + 2.6), (0, 0, 1), (1, 0, 0), 1.4, 2.6, .5, SAIL_A, I, ch=.14); tk.box((x, y + 1.6, zc + 3.85), (0, 1, 0), (1, 0, 0), 3.0, 3.8, .4, 6, ch=.07)
    if dk is not k:
        for g, f in dk.f.items():
            if g != 'Wood': k.f[g] += f; dk.f[g] = []
        dk.done()
    if tk is not k:   # hanya kayunya yang dipisah; besi, tali, & kain tetap satu mesh dengan Hull
        for g, f in tk.f.items():
            if g != 'Wood': k.f[g] += f; tk.f[g] = []
        tk.done()
    k.done()
    if not NOHOLD: k = K('HoldRoom', 12); lower_deck(k); k.done()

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
        for s in (-1, 1): z = CLEWS[i]; k.rope([(s * (w0 / 2 + .4), y + .8, yz), (s * .4, y + 5.6, mz - .2)], .1, 5); k.rope([F(s, 1), V(skin(z, main(z) + RAIL - WALL + .1, s, -.3)) if z < Z0 else V(wall(z, ROOF, s, -.3)) + V((0, RAIL + .2, 0))], .1, 5)
    H_, B, A = [V(p) for p in JIB]; tri(k, H_, B, A, KW); mz, mt = MASTS[0]; k.rope([H_, (0, mt - 4.6, mz - .4)], .1, 5); k.rope([B, B + V((0, -.55, -.6))], .12, 5); z = JIB[2][2] - .9
    for s in (-1, 1): k.rope([A, V(skin(z, main(z) + RAIL - WALL + .1, s, -.3))], .1, 5)
    if BACK:   # back sail: dari tiang belakang ke atas buritan, bertumpu di bom
        H_, B, A = [V(p) for p in BACK]; mz, mt = MASTS[-1]; tri(k, H_, B, A, KW * .9); e = (B - A).normalized(); dn = V((0, -.62, 0))
        rod(k, A - e * 1.5 + dn, B + e * 1.0 + dn, .3, .46, 6); [k.box(A.lerp(B, f) + dn * .62, V((0, 1, 0)), (0, 0, 1), 1.2, .2, 1.1, ROPE, 'Metal', ch=.02) for f in (.06, .5, .95)]
        k.rope([H_, (0, mt - 8.2, mz + .45)], .1, 5); [k.rope([B + dn * 1.5, (s * 5.5, TY + RAIL + .1, lean(STERN, TY) - .1)], .1, 5) for s in (-1, 1)]; k.rope([B + e * .7, (0, mt - 5.5, mz + .4)], .1, 5)
    for f in k.f.values(): f[:] = [([p - V(SLOT['Sail']) for p in pts], uv, s) for pts, uv, s in f]
    k.done()

build_hull(); build_sails(); build_helm(); build_barrel(); w = W / 10.5; mid = DECK - 3; VIEW = dict(
    hero=((-78 * w, 36 * w, -78 * w), (0, 16 * w, -8), 52, (1500, 1300)), hero2=((82 * w, 26 * w, -56 * w), (0, 17 * w, -8), 50, (1500, 1300)), aft=((-58 * w, 36 * w, 72 * w), (0, 14 * w, 0), 44, (1500, 1300)), side=((-190 * w, 18 * w, -10), (0, 18 * w, -10), 62, (1500, 1200)),
    stern=((17 * w, 12 * w, 62 * w), (0, 8, STERN), 50, (1200, 900)), deck=((-14, 30, BOW - 6), (.5, 5, 2), 32, (1300, 950)), hatch=((9, 14.5, H['z1'] + 11), (0, 2, H['z0'] + 3), 28, (1300, 950)),
    low1=((R['x'] - 3.4, FLOOR + 6.4, R['z1'] - 1.4), (-2.5, FLOOR + 3.2, R['z0'] + 4), 18, (1300, 950)), low2=((-2.5, FLOOR + 6.2, R['z0'] + 1.6), (2.5, FLOOR + 3.4, R['z1'] - 4), 18, (1300, 950)),
    helm=((6, TY + 8, lean(STERN, TY) - 1), (0, TY + 1, 0), 30, (1300, 950)), bow=((-24 * w, 13, BOW * 1.75), (0, 8, BOW + 2), 40, (1300, 950)), top=((75 * w, 110 * w, -8), (0, 3, -8), 66, (1300, 950)))
if FORE: VIEW.update(fore=((11, FY + 11, FZ + 17), (-1, FY - 1, FZ - 5), 26, (1300, 950)), fore2=((-10, FY + 7, BOW + 1), (2, FY - 2, FZ + 8), 24, (1300, 950)), stem=((-9, 11, BOW - 17), (0, 7.5, BOW - 3), 50, (1300, 950)), front=((6, 16, BOW - 120), (0, 22, 0), 50, (1200, 1100)))
if CAB: VIEW['room'] = ((-11.5 * KC, DECK + 6.6, Z0 + 1.6), (3, DECK + 2.6, STERN - 2), 19, (1300, 950))
if POOP: VIEW.update(poop=((15, TY + 9, Z0 - 13), (0, ROOF + 2, PZ + 2), 26, (1300, 950)))
if BIG: VIEW.update(corner=((3, DECK + 5, STERN - 7), (13, DECK + 2.5, STERN + 4), 18, (1300, 950)), quarter=((38, TY + 7, STERN + 42), (4, ROOF - 2, STERN - 4), 46, (1300, 950)), under=((26, -.6, STERN + 34), (0, ROOF - 4, STERN), 42, (1300, 950)))
if PC: VIEW.update(captain=((-9.5, ROOF + 6.2, PZ + 2.6), (3, ROOF + 2.2, STERN + 4), 18, (1300, 950)), captain2=((9, ROOF + 6.2, lean(STERN, ROOF) - 1.5), (-4, ROOF + 2.2, PZ), 18, (1300, 950)), balcony=((24, ROOF + 9, STERN - 9), (13, ROOF + .5, STERN + 7), 24, (1300, 950)))
if FCAB: VIEW.update(fcab=((-8, DECK + 5.4, FZ - .9), (2, DECK + 2.2, BOW + 3), 18, (1300, 950)), fcab2=((-3.4, DECK + 5.4, FZ - 13.5), (1, DECK + 2.6, FZ), 18, (1300, 950)), fdoor=((9, DECK + 8, FZ + 20), (0, DECK + 4, FZ), 26, (1300, 950)))
TRY = 'CHECK' in sys.argv; LAX = TRY or 'LAXHOLD' in sys.argv; ZR, _ = checks(('Hull', 'Sail', 'Helm', 'Barrel'), holes=True, stop=not TRY); ZR += [] if NOHOLD else checks(('HoldRoom',), stop=not LAX)[0]
if TRY:
    print('SEGITIGA', {o.name: len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'}); seen = []
    for q in ZR:
        a = (q[0], q[1], round(q[4].x), round(q[4].z), round(-q[4].y))
        if a not in seen and len(seen) < 60: seen.append(a); print('Z', q[0], q[1], f'{q[2]:.3f} luas {q[3]:.2f} di ({q[4].x:.2f}, {q[4].z:.2f}, {-q[4].y:.2f}) arah ({q[5].x:.1f}, {q[5].z:.1f}, {-q[5].y:.1f})')
else:
    export(f'{ID}Kit')
    if BIG and not os.path.samefile(SCR, OUT): import shutil; shutil.copy(f'{SCR}/{ID}Kit.json', OUT)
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
b = K('PreviewMan', 1); man(b, 0, TY, HELM + 2.8); man(b, -4.5, DECK, CANNONS[0] - 3); man(b, 4.6, DECK, CANNONS[2] - 5); None if NOHOLD else (man(b, 0, floor(R['z0'] + 9), R['z0'] + 9), man(b, 4.8, FLOOR, 5))
if CAB: man(b, *((3.8, DECK, Z0 + 8) if HATCH2 else (-.5, DECK, Z0 + 5.5)))
if FORE: man(b, -4.5, FY, FZ - 3); man(b, *((7.0, DECK + FORE['h'] / 8 * 4, FZ + .35 + FORE['d'] / 7 * 3.5) if FCAB else (7.2, DECK + 2.4, FZ + 1)))
b.done()
def glow(x, y, z, e=700): l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'POINT')); l.data.energy = e; l.data.color = (1, .72, .42); l.data.shadow_soft_size = .4; l.location = (x, -z, y); bpy.context.scene.collection.objects.link(l)
[glow(s * (inner(z, CEIL)[0] - 3), CEIL - 2.4, z) for s in (-1, 1) for z in (R['z0'] + 6, R['z1'] - 6)]
if CAB: glow(5 if HATCH2 else 0, ROOF - 3, 23, 1100)
if PC: glow(-4, ROOF - 2.6, Z0 + 4, 700); glow(-3, ROOF - 3, Z0 + 15, 700); glow(0, TY - 3, CBEAM[1], 900); glow(0, TY - 3.4, CBEAM[3], 500)
if FCAB: glow(4.4, FY - 3.2, FZ - 3.4, 700); glow(-3.4, FY - 2, FZ - 11, 500)
sc = bpy.context.scene
for i, n in enumerate([a for a in sys.argv if a in VIEW] or VIEW):
    p, t, f, res = VIEW[n]; low = n.startswith('low')
    if i == 0: shots(f'ld_{n}_', [(p, t, f)], SEA, res, (-.75, .6, 0)); os.replace(f'{SCR}/ld_{n}_0.png', f'{SCR}/ld_{n}.png'); sea = bpy.context.scene.objects.get('Plane')
    if i or low:
        for o in sc.objects:
            if o.name.startswith('Plane'): o.hide_render = low   # laut disembunyikan di dek bawah, sama seperti di game
        cam = sc.camera; P, Q = V((p[0], -p[2], p[1])), V((t[0], -t[2], t[1])); cam.location = P; cam.rotation_euler = (Q - P).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = f; sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = f'{SCR}/ld_{n}.png'; bpy.ops.render.render(write_still=True)
