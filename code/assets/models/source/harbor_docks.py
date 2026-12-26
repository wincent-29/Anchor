# Semua bentuk buatan manusia Abandoned Harbor kecuali kapal andalan: dermaga, alun-alun batu, gudang, rumah, derek, bangkai kapal, tumpukan
# komponen curian, dan jejak Drowned. Dibaca dari Config/Plans/AbandonedHarborPlan, jadi mesh = kolisi.
#   blender --background --python harbor_docks.py -- <folder .blend> <folder kerja berisi tex2/> <folder Config> [CHECK]
# Hasil antara: <folder kerja>/HarborDocks.blend, disatukan oleh island_model.py (island_extra_AbandonedHarbor.py).
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from harbor_kit import *
import luau_config
CONF = sys.argv[sys.argv.index('--') + 3]; PLAN = luau_config.load(CONF + '/Plans/AbandonedHarborPlan.luau'); BL = PLAN['Blocks']; KIND = json.load(open(HERE + '/harbor_piles.json')); r = random.Random(4)
KS = {}
def ks(n, p=None):   # satu mesh per wilayah 3 x 3
    if p is not None: n += ('Front', 'Mid', 'Back')[(p[2] > -53) + (p[2] > 53)] + ('Left', 'Center', 'Right')[(p[0] > -62) + (p[0] > 62)]
    if n not in KS: KS[n] = HK(n, sum(map(ord, n)))
    return KS[n]
named = lambda *n: [b for b in BL if b['Name'] in n]
def fr(b): p = b['Position']; w, h, d = b['Size']; return frame((p[0], 0, p[2]), b.get('Yaw') or 0), w, d, p[1], p[1] + h
def within(p, b, pad=0): W, w, d, *_ = fr(b); q = W.R.transposed() @ (V((p[0], 0, p[2])) - V((b['Position'][0], 0, b['Position'][2]))); return abs(q.x) < w / 2 + pad and abs(q.z) < d / 2 + pad
FLOOR_ = named('Dock', 'Quay', 'Stage', 'Dais', 'Shore', 'Terrace'); top = lambda p: max([fr(b)[4] for b in FLOOR_ if within(p, b)] + [-4])
SHIPBOX = dict(Position=(8, 0, -62), Size=(150, 1, 54), Yaw=5)
def stain(k, p):   # papan dermaga: petak-petak lembap mengelompok (derau halus), bukan acak per papan
    f = math.sin(p.x * .071 + 1.3) * math.cos(p.z * .083 - .6) + .55 * math.sin(p.x * .031 - p.z * .047 + 2.) + (.35 if within(p, SHIPBOX, 34) else 0) + k.r.uniform(-.35, .35)
    return ('Dock', 7) if f > .95 else ('Hull', k.r.choice((3, 4, 0))) if f > .72 else wood(k)
wood = lambda k: ('Hull', k.r.choice((3, 4, 0))) if (q := k.r.random()) < .13 else ('Timber', k.r.choice((0, 1, 5))) if q < .20 else ('Dock', k.r.randrange(7))
# ---------- dermaga
PUT = []
def pile(k, p, t, w=1.7):
    if any((p.x - x) ** 2 + (p.z - z) ** 2 < 6 for x, z in PUT): return   # tiang dua dermaga yang berdempetan
    PUT.append((p.x, p.z))
    m = -2.4 + k.r.uniform(-.4, .4); bar(k, (p.x, -14, p.z), (p.x, m, p.z), w * 1.06, w * 1.06, 7, 'Dock', up=X); del k.f['Dock'][-2]   # alasnya di dasar laut
    if t > m: bar(k, (p.x, m, p.z), (p.x, t, p.z), w, w, k.r.choice((2, 5, 6)), 'Dock', up=X); del k.f['Dock'][-2]
    if k.r.random() < .15: barn(k, V((p.x, -2.5, p.z)) + (n := V((k.r.choice((-1, 1)), 0, 0))) * w * .5, 4, 1.0, .42, n)
def dock(b, stage=False):
    W, w, d, y0, y1 = fr(b); c = b['Position']; k = ks('Pier', c); along = w >= d; L, D = (w, d) if along else (d, w); at = (lambda u, y, v: W(u, y, v)) if along else (lambda u, y, v: W(v, y, u))   # u = memanjang, v = melintang
    n = max(2, round(L / 2.9)); s = L / n; rows = max(1, round(D / 25)); e = D / rows
    for i in range(n):
        off = k.r.uniform(-2.2, 2.2) if rows > 1 else 0; cuts = [-D / 2] + [-D / 2 + e * j + off for j in range(1, rows)] + [D / 2]
        for j, (a, q) in enumerate(zip(cuts, cuts[1:])):
            a += (k.r.uniform(-.5, .25) if k.r.random() > .12 else 1.0) if j == 0 else .04; q -= (k.r.uniform(-.5, .25) if k.r.random() > .12 else 1.0) if j == rows - 1 else .04; u = -L / 2 + s * (i + .5); g, band = stain(k, at(u, 0, (a + q) / 2)); y = y1 - .2 + k.r.uniform(-.035, .02); t = k.r.uniform(-.05, .05); h_ = .62 if stage else .42; bar(k, at(u + t, y + .21 - h_ / 2, a), at(u - t, y + .21 - h_ / 2, q), s - .13, h_, band, g)
    for v in [-D / 2 + 1.1 + (D - 2.2) * i / max(1, round(D / 13)) for i in range(max(1, round(D / 13)) + 1)]: bar(k, at(-L / 2 + .3, y1 - .85, v), at(L / 2 - .3, y1 - .85, v), .95, 1.05, 5, 'Dock')
    m = max(1, round(L / (9 if stage else 15)))
    for i in range(m + 1):
        for g in (-1, 1):
            p = at(-L / 2 + 1.2 + (L - 2.4) * i / m, 0, g * (D / 2 + .55)); own = [q for q in FLOOR_ if q is not b and within(p, q, .9)]
            if own or within(p, SHIPBOX, 1): continue
            if any(within(p, q, 1.2) for q in named('DockRamp', 'LoftRamp')): continue
            pile(k, p, y1 + .85 + k.r.uniform(-.25, .1))
            if k.r.random() < .20 and not stage: a = p + V((0, y1 + .1, 0)); rope(k, [a + (W.X if along else W.Z) * 1.0 * math.cos(q) + (W.Z if along else W.X) * 1.0 * math.sin(q) + UP * .05 * q for q in [i_ * 1.25 for i_ in range(9)]], .18, 3)
        if rows > 1 and i < m:
            for v in range(1, rows): p = at(-L / 2 + 1.2 + (L - 2.4) * (i + .5) / m, 0, -D / 2 + e * v); (None if any(q is not b and within(p, q, .9) for q in FLOOR_) else pile(k, p, y1 - 1.4))
for b in named('Dock'): dock(b)
for b in named('Stage'): dock(b, True)
def slope(b, trestle=False):
    W, w, d, y0, y1 = fr(b); k = ks('Pier', b['Position']); n = max(2, round(d / 2.3)); P = lambda x, f, y=0: W(x, y0 + (y1 - y0) * f + y, -d / 2 + d * f); dr = (P(0, 1) - P(0, 0)).normalized(); up = dr.cross(W.X); up = up if up.y > 0 else -up
    for i in range(n): f = (i + .5) / n; g, band = wood(k); c = P(0, f) - up * .12; e = k.r.uniform(-.15, .35); bar(k, c - W.X * (w / 2 + e), c + W.X * (w / 2 + k.r.uniform(-.15, .35)), dr.length * d / n * 1.05, .4, band, g, up=up)
    for i in range(1, n, 2): c = P(0, i / n) + up * .16; bar(k, c - W.X * w * .4, c + W.X * w * .4, .3, .24, 6, 'Dock', up=up)
    for x in (-1, 1): beam(k, P(x * (w / 2 - .6), .0) - up * .75, P(x * (w / 2 - .6), .985) - up * .75, .8, .9, 5, 'Dock')
    if trestle:
        for f in (.2, .4, .6, .8, .97):
            for x in (-1, 1): bar(k, P(x * (w / 2 + .1), f, 3.4), W(x * (w / 2 + .1), y0 - .3, -d / 2 + d * f), .8, .8, 6, 'Dock', up=X)
            if f > .3: bar(k, W(-w / 2, y0 + .5, -d / 2 + d * f + .2), P(w / 2, f, -1.6) + W.Z * .2, .5, .5, 5, 'Dock')
        for x in (-1, 1): beam(k, P(x * (w / 2 + .1), .03, 3.2), P(x * (w / 2 + .1), 1, 3.2), .5, .5, 6, 'Dock')
for b in named('DockRamp'): slope(b)
for b in named('LoftRamp'): slope(b, True)
for b in named('Loft'):   # panggung muat setinggi pagar kapal
    W, w, d, y0, y1 = fr(b); k = ks('Loft'); n = round(w / 2.4)
    for i in range(n): g, band = wood(k); x = -w / 2 + w * (i + .5) / n; bar(k, W(x, y1 - .2, -d / 2 - k.r.uniform(0, .3)), W(x, y1 - .2, d / 2 + k.r.uniform(-.1, .5)), w / n - .12, .42, band, g)
    for z in (-1, 0, 1): beam(k, W(-w / 2 + .3, y0 + .15, z * (d / 2 - 1)), W(w / 2 - .3, y0 + .15, z * (d / 2 - 1)), 1., 1.1, 5, 'Dock')
    for x in (-1, 0, 1):
        for z in (-1, 1): p = W(x * (w / 2 - 1), 0, z * (d / 2 - 1)); beam(k, V((p.x, 1.8, p.z)), V((p.x, y0 + .1, p.z)), 1.4, 1.4, 6, 'Dock')
        if x: bar(k, W(x * (w / 2 - 1), 3, -d / 2 + 1.6), W(x * (w / 2 - 1), y0 - 1, d / 2 - 1.6), .6, .6, 5, 'Dock')
    for x0, x1, z in ((-w / 2 + .3, w / 2 - .3, d / 2 - .4),):
        beam(k, W(x0, y1 + 3.1, z), W(x1, y1 + 3.1, z), .5, .5, 6, 'Dock')
        for i in range(6): x = x0 + (x1 - x0) * i / 5; bar(k, W(x, y1, z), W(x, y1 + 2.95, z), .55, .55, 5, 'Dock', up=X)
# ---------- alun-alun batu
for b in named('Quay'):
    W, w, d, y0, y1 = fr(b); k = ks('Quay'); solid(k, W, (0, (y1 - 1.0 - 14) / 2, 0), (w - .6, y1 - 1.0 + 14, d - .6), 'Stone', .3); nx, nz = 6, 4; X_ = [-w / 2 + w * i / nx for i in range(nx + 1)]; Z_ = [-d / 2 + d * i / nz for i in range(nz + 1)]
    for i in range(nx):
        for j in range(nz): e = k.r.uniform(-.05, .03); solid(k, W, ((X_[i] + X_[i + 1]) / 2, y1 - .7 + e, (Z_[j] + Z_[j + 1]) / 2), (w / nx - .1, 1.4, d / nz - .1), 'Paving', .16)
    for i in range(9):   # tiang tambat besi
        for g in (-1, 1): p = W(-w / 2 + 5 + (w - 10) * i / 8, y1, g * (d / 2 - 1.8)); (cyl(k, p - UP * .2, p + UP * .9, [(.62, 0), (.5, .55), (.85, .7), (.8, 1), (0, 1)], BONED, 'Trim', 8), note(W.yaw, [p + V((x, y, z)) for x in (-.7, .7) for y in (-.2, .9) for z in (-.7, .7)], 'bollard')) if i % 2 else None
    for i in range(5):   # retak & batu tepi yang lepas
        p = W(k.r.uniform(-.45, .45) * w, y1 + .22, k.r.choice((-1, 1)) * d * k.r.uniform(.36, .46)); solid(k, frame(p, k.r.uniform(0, 90)), (0, 0, 0), (k.r.uniform(1.6, 2.6), .8, k.r.uniform(1.2, 1.8)), 'Stone', .18)
for b in named('Dais'): W, w, d, y0, y1 = fr(b); k = ks('Quay'); solid(k, W, (0, y1 - .5, 0), (w, 1.0, d), 'Paving', .2); [solid(k, W, (a * (w / 2 - 1), y1 + .1, c * (d / 2 - 1)), (1.6, 1.1, 1.6), 'Stone', .16) for a in (-1, 1) for c in (-1, 1)]
# ---------- bangunan
OFFICE = (-141, 101)
for b in named('HouseWall'):
    W, w, d, y0, y1 = fr(b); p = b['Position']; k = ks('House', p); along = w >= d; L = max(w, d); at = (lambda u, y, v: W(u, y, v)) if along else (lambda u, y, v: W(v, y, u)); office = math.dist((p[0], p[2]), OFFICE) < 16; y0 += .4; H = y1 - y0
    if office:   # rumah Harbormaster: plester kusam, rangka kayu
        solid(k, W, (0, (y0 - .4 + y1) / 2, 0), (w - .3, y1 - y0 + .4, d - .3) , 'Plaster', .06); solid(k, W, (0, y0 + .6, 0), (w + .25, 1.6, d + .25), 'Stone', .12)
    else:
        n = max(1, round(L / 1.75)); s = L / n
        for i in range(n):
            g, band = wood(k); u = -L / 2 + s * (i + .5); h = y1 + (k.r.uniform(-.2, .3) if k.r.random() > .16 else -k.r.uniform(1.2, 3.4)); bar(k, at(u, y0 - .2, 0), at(u + k.r.uniform(-.03, .03), h, 0), .48, s - .09, band, g, up=(at(1, 0, 0) - at(0, 0, 0)))
    for u in ([-L / 2 + .35, L / 2 - .35] if L > 2.4 else [0]): wi = named('HouseWall').index(b) % 3; beam(k, at(u, y0 - .08 - .12 * wi, 0), at(u, y1 + .12 + (.17 if along else -.08) + .11 * wi, 0), 1.35 if office else 1.3, 1.35 if office else 1.3, 6, 'Dock')
    for y in ((.72,) if office else (.12, .62)):
        for v in (-1, 1): L > 2.4 and bar(k, at(-L / 2 + .9, y0 + H * y, v * (.56 if office else .34)), at(L / 2 - .9, y0 + H * y, v * (.56 if office else .34)), .36, .75, 5, 'Dock')
    ty = y1 - .1 + (.17 if along else -.08) + .11 * (named('HouseWall').index(b) % 3); beam(k, at(-L / 2, ty, 0), at(L / 2, ty, 0), 1.1, .9, 5, 'Dock')
    if L > 9 and not (office and False):   # jendela gelap berpapan silang
        for v in (-1, 1):
            q = v * (.7 if office else .32); c = at(0, y0 + H * .42, q); nrm = (at(0, 0, v) - at(0, 0, 0)); sd = at(1, 0, 0) - at(0, 0, 0); k.box(c, sd, UP, 3., 2.7, .3, VOID, 'Trim', ch=.02)
            for e in (-1, 1): bar(k, c + sd * e * 1.6 - UP * 1.6 + nrm * .1, c + sd * e * 1.6 + UP * 1.6 + nrm * .1, .5, .5, 6, 'Dock', up=nrm); bar(k, c + UP * e * 1.5 - sd * 1.35 + nrm * .02, c + UP * e * 1.5 + sd * 1.35 + nrm * .02, .4, .44, 6, 'Dock')
            bar(k, c - sd * 1.9 - UP * .9 + nrm * .42, c + sd * 1.9 + UP * .7 + nrm * .42, .22, .65, k.r.choice((0, 3)), 'Hull' if k.r.random() < .5 else 'Timber')
RF = named('ShedRoof')
for a, b in zip(RF[::2], RF[1::2]):   # atap papan; gudang: ujungnya tinggal kasau
    W, w, d, y0, y1 = fr(a); W2, *_ = fr(b); k = ks('Roof', a['Position']); big = w > 30; n = round(w / 2.7)
    for F_, sg in ((W, 1), (W2, 1)):
        P = lambda x, f, y=0: F_(x, y0 + (y1 - y0) * f + y, -d / 2 + d * f); up = (P(0, 1) - P(0, 0)).cross(F_.X).normalized(); up = up if up.y > 0 else -up
        for j, (f0, f1) in enumerate(((-.05, .37), (.32, .70), (.65, 1.01))):
            for i in range(n):
                if k.r.random() < (.10 if big else .05): continue
                x = -w / 2 + w * (i + .5) / n + .12 * (j - 1); g, band = wood(k); o = up * (.35 + .24 * j + .05 * (i % 2)); bar(k, P(x, f0 + k.r.uniform(-.03, .03)) + o, P(x + k.r.uniform(-.06, .06), f1) + o - up * .10, w / n - .13, .30, band, g, up=up)
        lo, hi = (-w / 2 + .5, w / 2 - .5 + (19 if big else 0)); lo, hi = (lo, hi) if F_ is W else (-hi, -lo); m = round((hi - lo) / 5)
        for i in range(m + 1): x = lo + (hi - lo) * i / m; beam(k, F_(x, y0 - .15, -d / 2 + .3), F_(x, y1 - .15, d / 2 - .1), .6, .7, 6, 'Dock')
    o = (V(a['Position']) + V(b['Position'])) / 2; ridge = lambda x, y: V((o.x, y, o.z)) + W.X * x; beam(k, ridge(-w / 2 - .3, y1 + 1.02), ridge(w / 2 + .2, y1 + 1.02), 1.5, .5, 5, 'Hull'); big and beam(k, ridge(-w / 2 + .5, y1 - .5), ridge(w / 2 + 19, y1 - .5), .9, .9, 6, 'Dock')
for b in named('Post'): W, w, d, y0, y1 = fr(b); k = ks('House', b['Position']); beam(k, W(0, y0, 0), W(0, y1, 0), 1.7, 1.7, 5, 'Dock'); solid(k, W, (0, y0 + .75, 0), (2.4, 1.1, 2.4), 'Stone', .12); bar(k, W(-3.4, y1 + .1, 0), W(3.4, y1 + .1, 0), 1., .8, 6, 'Dock')
# ---------- tiang lentera Drowned & derek
for i, b in enumerate(named('LampPost')):
    W, w, d, y0, y1 = fr(b); y0 += .2; W = frame(W(0, 0, 0), i * 67); k = ks('Lamps', b['Position']); sweep(k, [W(0, y0, 0), W(.1, y0 + 4, .1), W(-.1, y1 - .8, 0)], 1.1, 1.1, 5, 'Hull', ch=.14, scale=[1.2, 1, .8]); sweep(k, [W(-.1, y1 - 1.2, 0), W(1.2, y1 + .1, 0), W(2.6, y1 + .2, 0), W(3.4, y1 - .5, 0)], .55, .55, ABYSSL, 'Sea', ch=.08, scale=[1, .9, .75, .5]); lamp(k, W(3.3, y1 - 2.4, 0), .95); rope(k, [W(3.3, y1 - .9, 0), W(3.3, y1 - .4, 0)], .1, 4); barn(k, W(0, y0 + .42, .3), 5, 1.5, .55); kelp(k, W(1.4, y1 + .1, .1), 2.6, .7)
for b, (jib, turn, load) in zip(named('Crane'), ((34, 150, 'spar'), (22, 200, 'cannon'), (20, 20, 'none'))):
    W, w, d, y0, y1 = fr(b); y0 = top(b['Position']) - .22; W = frame(W(0, 0, 0), turn); k = ks('Crane', b['Position']); H = y1 - y0; q = w * .5
    for x in (-1, 1):
        for z in (-1, 1): beam(k, W(x * q, y0, z * q), W(x * q * .35, y1, z * q * .35), .32 * w, .32 * w, 6, 'Dock')
    for j in range(4):
        f0, f1 = .08 + .22 * j, .30 + .22 * j; e = lambda f: q * (1 - .65 * f)
        for sx, sz, tx, tz in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)): bar(k, W(sx * e(f0), y0 + H * f0, sz * e(f0)), W(tx * e(f1), y0 + H * f1, tz * e(f1)), .16 * w, .16 * w, 5, 'Dock')
    a, t = W(0, y0 + H * .52, 0), W(0, y1 + 3.5, -jib); beam(k, a + (a - t).normalized() * 2, t, .3 * w, .34 * w, 5, 'Dock', end=.6); beam(k, W(0, y1 - .3, 1), W(0, y1 + .9, -1), 1.6, 1.4, 6, 'Dock'); rope(k, [W(0, y1 + .9, 0), t], .2, 5); rope(k, [W(0, y1 + .9, 0), W(0, y0 + 1, q + 3)], .2, 5)
    c = a.lerp(W(0, y0 + 4, 0), .75); cyl(k, c - W.X * 1.8, c + W.X * 1.8, [(0, 0), (1.5, 0), (1.5, .1), (.8, .1), (.8, .9), (1.5, .9), (1.5, 1), (0, 1)], 3, 'Timber', 10, False)
    h = t - UP * (H * (.30 if load != 'none' else .5)); rope(k, [t, h], .17, 5); cyl(k, h + UP * .3, h - UP * 1.0, [(0, 0), (.55, 0), (.7, .5), (.4, 1), (0, 1)], IRON, 'Trim', 8)
    if load == 'spar':
        for g in (-1, 1): rope(k, [h - UP, h - UP * 5 + W.X * g * 6], .14, 4)
        cyl(k, h - UP * 5.2 - W.X * 15, h - UP * 4.8 + W.X * 13, [(0, 0), (.9, 0), (1., .4), (.7, 1), (0, 1)], 3, 'Timber', 9)
    if load == 'cannon': f = frame(h - UP * 4.4, turn + 30); cannon(k, f, 1.2, False); [rope(k, [h - UP, f(0, 1.4, z)], .12, 4) for z in (-1.8, 1.4)]
# ---------- tumpukan hasil panen
def heap(kind, W, w, d, y):
    p = W(0, 0, 0); k = ks('Salvage', p); L, D = max(w, d), min(w, d); T = frame(W(0, y, 0), W.yaw + (0 if w >= d else 90)); q = k.r
    if kind == 'spars': spars(k, T, L * .98, 3, .98)
    if kind == 'boards': boards(k, T, L * .92, D * .92, 9); anchor(k, frame(T(L * .3, 4.0, 0), 80), .1) if 0 else None
    if kind == 'sails':
        for i in range(3): sailroll(k, frame(T(0, 0, (i - 1) * 2.75), T.yaw + q.uniform(-3, 3)), L * .9, 1.3, i == 1)
        for i in range(2): sailroll(k, frame(T(.3, 2.3, (i - .5) * 2.75), T.yaw + q.uniform(-3, 3)), L * .84, 1.25, i == 0)
    if kind == 'cannons':
        n = max(2, int(L // 3.6))
        for i in range(n): cannon(k, frame(T((i - (n - 1) / 2) * 3.5, 0, 0), T.yaw + q.uniform(-6, 6)), 1.3)
        for x in (-1, 1): bar(k, T(x * .3 * L, 4.6, -1.2), T(x * .3 * L - 1, 4.6, 1.4), .4, .4, 5, 'Timber') if 0 else None
    if kind == 'crates':
        crate(k, frame(T(-2.15, 0, -1.3), T.yaw + 5), 4.); crate(k, frame(T(2.15, 0, -1.1), T.yaw - 7), 3.7, 'RedWood', 1); crate(k, frame(T(-.6, 0, 3.0), T.yaw + 12), 3.6); crate(k, frame(T(-1.6, 4.13, -1.1), T.yaw + 9), 2.7, 'RedWood'); barrel(k, frame(T(3.1, 0, 2.7), 0), 1.3, 3.4)
    if kind == 'wheels':
        for i in range(3): wheel(k, T((i - 1) * 3.1, 3.7, (i - 1) * .5), T.R @ V((.25 * (i - 1), .22, 1)), 2.35, ('Timber', 'RedWood', 'Timber')[i])
        bar(k, T(-L * .45, 2.4, 1.6), T(L * .45, 2.4, 1.6), .6, .6, 6, 'Timber'); [bar(k, T(x * L * .42, 0, 2.2), T(x * L * .42, 5.4, 1.2), .6, .6, 5, 'Timber', up=X) for x in (-1, 1)]; slab_ = boards(k, frame(T(0, 0, -1.8), T.yaw), L * .7, 3, 2)
    if kind == 'anchors':
        n = max(2, int(L // 4.4))
        for i in range(n): anchor(k, frame(T((i - (n - 1) / 2) * 4.3, -.15, .5 * (-1) ** i), T.yaw + 60 + q.uniform(-14, 14)), .95)
        bar(k, T(-L * .47, 3.5, 0), T(L * .47, 3.5, 0), .55, .55, 6, 'Timber'); [bar(k, T(x * L * .46, 0, z), T(x * L * .46, 4.1, -z * .2), .5, .5, 5, 'Timber', up=X) for x in (-1, 1) for z in (-1.8, 1.8)]
    if kind == 'nets':   # rak jaring ikan tua
        for x in (-1, 1): [bar(k, T(x * L * .44, 0, z), T(x * L * .44, 6., 0), .5, .5, 5, 'Dock', up=X) for z in (-2.4, 2.4)]
        bar(k, T(-L * .5, 5.8, 0), T(L * .5, 5.8, 0), .5, .5, 6, 'Dock'); N = 7
        for g in (-1, 1):
            Pn = lambda u, v: T((u - .5) * L * .84, 5.7 - 5.0 * v, g * (.2 + 2.2 * v) + .4 * math.sin(u * 7 + g) * v)
            for i in range(N + 1): rope(k, [Pn(i / N, 0), Pn(min(1, max(0, i / N + .12 * g)), .55), Pn(i / N, 1)], .07, 3); rope(k, [Pn(0, i / N), Pn(.5, i / N), Pn(1, i / N)], .07, 3)
    if kind in ('spars', 'crates', 'cannons'): barn(k, T(L * .42, 0, -D * .52), 6, 1.2, .5)
for (p, kind), b in zip(KIND, named('Salvage')): W, w, d, y0, y1 = fr(b); assert math.dist(p, b['Position']) < .1; heap(kind, W, w, d, y0 + .4)
# ---------- bangkai kapal: makin ke belakang makin tinggal gading (bagiannya sudah dipanen)
def carcass(key, sc, M, g, strip, seed, t0=0., t1=1., masts=(), nt=12):
    s = Shape(**SPEC[key]); q = random.Random(seed); s.sternrows(); tmp = HK('tmp', seed); T = [t0 + (t1 - t0) * i / nt for i in range(nt + 1)]; NR = 8; P = lambda t, b, sd, o=0.: V(s.P(t, b, sd, o)); mid = lambda t: V((0, s.D * .5, s.z(t)))
    for sd in (-1, 1):
        for i, t in enumerate(T):
            if t < .03: continue
            bt = 1.05 if strip(t, 1) < .6 else q.uniform(.55, 1.08); pts = [P(t, b, sd, -.72) for b in (.09, .26, .52, .78, 1.) if b < bt] + [P(t, min(bt, 1), sd, -.72) + UP * max(0, bt - 1) * 14]
            pts = [p for i, p in enumerate(pts) if i == 0 or (p - pts[i - 1]).length > 1.1]; len(pts) > 1 and ribbon(tmp, [p + V((0, 0, .07 * sd)) for p in pts], .62, .60, 5, g, (0, 0, 1))
        have = {(i, j) for i, (a, c) in enumerate(zip(T, T[1:])) for j in range(NR) if q.random() >= strip((a + c) / 2, (j + .5) / NR)}
        for j in range(NR):
            for i, (a, c) in enumerate(zip(T, T[1:])):
                if (i, j) not in have: continue
                f0, f1 = j / NR, (j + 1) / NR; O = [P(a, f0, sd), P(c, f0, sd), P(c, f1, sd), P(a, f1, sd)]; n = (O[1] - O[0]).cross(O[3] - O[0]).normalized(); m = sum(O, V()) / 4; n = n if n.dot(m - mid((a + c) / 2)) > 0 else -n; I_ = [p - n * (.32 if j else .14) for p in O]; bd = (0, 1, 2)[(j * 2 + int(a * 9)) % 3]; U = [tmp.uv(g, s.z(t), v, bd) for t, v in ((a, .04), (c, .04), (c, .96), (a, .96))]
                tmp.face(g, O, U, n); tmp.face(g, I_, U, -n)
                for u, v, nb in ((0, 1, (i, j - 1)), (1, 2, (i + 1, j)), (2, 3, (i, j + 1)), (3, 0, (i - 1, j))): nb in have or tmp.face(g, [O[u], O[v], I_[v], I_[u]], [U[u], U[v], U[v], U[u]], (O[u] + O[v]) / 2 - m)
    if t0 < .05: sweep(tmp, [s.stem(s.top(0) + .8)] + [V(s.P(0, 1 - i / 5, 0)) for i in range(5)] + [V((0, s.keel(i / 30) - .15, s.z(i / 30))) for i in range(1, 9)], .95, 1.1, 5, g, side=X)
    bar(tmp, (0, s.keel(max(t0, .27)) - .2, s.z(max(t0, .27)) - 1), (0, -s.draft - .2, s.z(min(t1, .78))), .9, 1., 6, g)
    if t1 > .9:   # rangka buritan: dua tiang sudut + palang
        Y = [s.keel(1) + 1.0 + (s.top(1) - s.keel(1) - 1.2) * f for f in (0, .35, .68, 1)]
        for y in Y: bar(tmp, s.S(-s.sw(y) + .1, y, -.2), s.S(s.sw(y) - .1, y, -.2), .5, .8, 5, g)
        for sd in (-1, 1): ribbon(tmp, [s.S(sd * (s.sw(u) - .15), u, .1) for u in Y], .75, .75, 6, g, (0, 0, 1))
    for i, t in enumerate(T[1:-1]):
        if i % 2 == 0: x = s.edge(t, s.D)[0] - .3; bar(tmp, (-x, s.D - .5, s.z(t)), (x if q.random() > .3 else x * q.uniform(-.2, .5), s.D - .5, s.z(t)), .55, .6, 6, g)
    for t, h, lean in masts: z = s.z(t); cyl(tmp, (0, -s.draft + .5, z), (lean, h, z + lean * .4), [(0, 0), (.85, 0), (.7, .97), (.35, 1), (0, 1)], 3, g, 9)
    for _ in range(7): t = q.uniform(t0 + .05, t1 - .05); sd = q.choice((-1, 1)); b = q.uniform(.3, .7); n = (P(t, b, sd) - mid(t)).normalized(); strip(t, b) < .12 and barn(tmp, P(t, b, sd), 5, 1.7, .6, n)
    for t in (t0 + .2, t0 + .45, t0 + .62): p = P(t, 1, q.choice((-1, 1)), .3); kelp(tmp, p, 5, 1.1); kelp(tmp, p + V((0, 0, 1.3)), 3.6, 1.)
    c = M @ V((0, 0, 0)); k = ks('Wreck', c)
    for g_, fs in tmp.f.items(): k.f[g_] += [([M @ (p * sc) for p in pts], uv, sm) for pts, uv, sm in fs]
def mat_at(b, y, roll=0, pitch=0, turn=0): p = b['Position']; return Matrix.Translation((p[0], y, p[2])) @ Matrix.Rotation(math.radians((b.get('Yaw') or 0) + turn), 4, 'Y') @ Matrix.Rotation(math.radians(roll), 4, 'Z') @ Matrix.Rotation(math.radians(pitch), 4, 'X')
more = lambda a, e=0.: (lambda t, b: clamp((t - a) * 2.6 + (b - .45) * .9 + e))   # makin ke buritan & makin ke atas makin habis
less = lambda a, e=0.: (lambda t, b: clamp((a - t) * 2.6 + (b - .45) * .9 + e))
WRECKS = (dict(key='C', sc=1.28, y=-4.6, roll=13.3, pitch=2.2, g='RedWood', strip=more(.42), masts=((.30, 26, 2.),)), dict(key='A', sc=1.05, y=-4.4, roll=-10, pitch=-24, g='Timber', strip=more(.3), t1=.55),
          dict(key='A', sc=1.22, y=6.6, roll=0, pitch=0, g='Timber', strip=lambda t, b: clamp((b - .30) * 2.2 + .12)), dict(key='A', sc=1.15, y=-5, roll=24, pitch=0, g='RedWood', strip=less(.55), masts=((.42, 17, -3.),)),
          dict(key='C', sc=1.0, y=-5.4, roll=-26, pitch=6, g='Timber', strip=more(.5, .05), masts=((.30, 24, 1.5),)), dict(key='A', sc=1., y=-4, roll=12, pitch=26, g='RedWood', strip=less(.8), t0=.45),
          dict(key='C', sc=.95, y=-5.2, roll=20, pitch=-5, g='Timber', strip=less(.45), masts=((.62, 22, -2.),)), dict(key='A', sc=1., y=-4.2, roll=-16, pitch=-22, g='Timber', strip=more(.34), t1=.62))
HB = named('Hull'); assert len(HB) == len(WRECKS)
for i, (b, w) in enumerate(zip(HB, WRECKS)): w = dict(w); y, ro, pi_ = w.pop('y'), w.pop('roll'), w.pop('pitch'); carcass(M=mat_at(b, y, ro, pi_, 180 if i in (3,) else 0), seed=30 + i, **w)
W, w, d, y0, y1 = fr(HB[2]); k = ks('Wreck', HB[2]['Position'])   # penyangga kapal yang dibongkar di dermaga timur
for z in (-15, -7, 1, 9, 16):
    beam(k, W(-7.5, 1.9, z), W(7.5, 1.9, z), 1.3, 1.1, 5, 'Dock')
    for x in (-1, 1): bar(k, W(x * 10.6, 1.4, z), W(x * 7.6, 9.4, z), .8, .8, 6, 'Dock', up=X)
# ---------- sisa dermaga runtuh di sela kawasan: tiang miring & papan menggantung
for x, z, yaw, n in ((-66, 4, 80, 4), (-4, 8, 75, 2), (52, 24, -70, 4), (82, 22, 10, 4), (-58, 116, 30, 3), (-62, -52, 60, 4), (178, -112, 20, 3), (84, 139, 60, 4), (-20, -134, 5, 4), (-176, 20, 80, 4)):
    W = frame((x, 0, z), yaw); k = ks('Ruin', (x, 0, z))
    for i in range(n):
        for g in (-1, 1):
            if k.r.random() < .16: continue
            a = W(i * 6 - n * 3, -14, g * 3.4); t = W(i * 6 - n * 3 + k.r.uniform(-1.4, 1.4), k.r.uniform(-1.6, 3.6), g * 3.4 + k.r.uniform(-1., 1.)); bar(k, a, a.lerp(t, .72), 1.5, 1.5, 7, 'Dock', up=X); bar(k, a.lerp(t, .72), t, 1.42, 1.42, 6, 'Dock', up=X); t.y > -2.6 and note(0, [t + V((x, y, z)) for x in (-.7, .7) for y in (-4, .1) for z in (-.7, .7)], 'ruin'); k.r.random() < .4 and barn(k, a.lerp(t, .80) + V((.7, 0, 0)), 4, .9, .42, (1, 0, 0))
        if i and k.r.random() < .8: bar(k, W(i * 6 - n * 3 - 6.5, k.r.uniform(-3.4, .6), k.r.uniform(-2, 2)), W(i * 6 - n * 3 + 1, k.r.uniform(-2.6, 1.6), k.r.uniform(-2, 2)), 2.2, .4, k.r.randrange(5), 'Dock')
# ---------- jejak Drowned: rumput laut di tepi, genangan, teritip, karang
PADS = []; open_ = [b for b in named('Dock') if min(b['Size'][0], b['Size'][2]) > 13]; BUSY = [b for b in BL if b['Name'] in ('Salvage', 'HouseWall', 'LampPost', 'Crane', 'Hull', 'Post', 'DockRamp', 'LoftRamp')]
for b in open_ + named('Quay'):
    W, w, d, y0, y1 = fr(b); k = ks('Growth', b['Position'])
    for _ in range(round((w + d) / 13)):   # helai menggantung di tepi
        s_ = k.r.choice((-1, 1)); lng = k.r.random() < w / (w + d); u = k.r.uniform(-.47, .47); p = W(u * w, 0, s_ * (d / 2 + .5)) if lng else W(s_ * (w / 2 + .5), 0, u * d)
        if any(q is not b and within(p, q, 1) for q in FLOOR_) or within(p, SHIPBOX, 3): continue
        for i in range(k.r.choice((2, 3))): q = p + (W.X if lng else W.Z) * (i * 1.25 + k.r.uniform(-.2, .2)); kelp(k, V((q.x, y1 - .1, q.z)), k.r.uniform(2.4, 4.8), k.r.uniform(.9, 1.3))
    for i in range(round(w * d / 700)):   # genangan lumut & teritip di lantai
        p = W(k.r.uniform(-.45, .45) * w, 0, k.r.uniform(-.44, .44) * d); R = k.r.uniform(1.8, 3.6)
        if any(q is not b and within(p, q, R + .4) for q in FLOOR_ if fr(q)[4] > -1.9) or any(within(p, q, R + .5) for q in BUSY): continue
        if any((p.x - x) ** 2 + (p.z - z) ** 2 < (1.3 * (R + e)) ** 2 for x, z, e in PADS): continue
        PADS.append((p.x, p.z, R)); p.y = y1 + .02; slimepad(k, p, R, .15); i % 3 == 0 and barn(k, p + V((R * .2, .1, 0)), 6, 1.2, .6)
for x, z in ((-58, 26), (31, 32), (-66, 88), (24, 92), (-120, -70), (-152, 34), (170, 14), (118, -86), (152, 98), (70, 40), (84, -96), (-34, -92), (-60, -22), (54, 136), (-68, 124)):   # karang di tepi & sudut
    p = V((x, top((x, 0, z)), z)); k = ks('Growth', p)
    if p.y < -3 or any(within(p, q, 2) for q in BUSY): continue
    for i in range(3): a = i * 2.1 + x; coral(k, p + V((math.cos(a) * 1.1, -.2, math.sin(a) * 1.1)), (math.cos(a) * .4, 1, math.sin(a) * .4), k.r.uniform(1.8, 3.0), .48, CORAL if i % 2 else CORALL, 2)
    barn(k, p, 8, 2.4, .6)
W = frame((-141, 0, 101), -7); k = ks('HouseBackLeft'); k.box(W(-7, 5.7, 3.8), W.X, W.Z, 7, 3.2, .4, 3, 'Timber', ch=.08); [bar(k, W(-7 + x * 3, 3, 3.8 + z * 1.2), W(-7 + x * 3, 5.5, 3.8 + z * 1.2), .4, .4, 6, 'Timber', up=X) for x in (-1, 1) for z in (-1, 1)]; k.box(W(-7, 6.02, 3.7), W.X, W.Z, 4.4, 2.2, .2, BARN, 'Trim', ch=.03); note(-7, [W(-7 + a * 3.5, h, 3.8 + b * 1.6) for a in (-1, 1) for b in (-1, 1) for h in (3, 5.9)], 'table'); chest(k, frame(W(-8.6, 3.0, -5.2), 83), .9); barrel(k, frame(W(8.4, 3.0, 5.6)), 1.2, 3.2); crate(k, frame(W(5, 3., 5.4), 5), 2.8)
SV = named('Salvage'); json.dump([q for q in SOLIDS if not any(within(q['c'], b, -.3) for b in SV) and q['c'][1] < 12], open(HERE + '/harbor_docks_solids.json', 'w'))
for k in KS.values():   # alas tiang di dasar laut tidak pernah terlihat
    for g in k.f: k.f[g] = [f for f in k.f[g] if max(p.y for p in f[0]) > -13]
merge_kits(list(KS.values())); OBS = [o for o in bpy.data.objects if o.type == 'MESH']; C = {}
for f in ('zfight', 'znudge'): exec(open(f'{HERE}/{f}.py', encoding='utf8').read())
settle(OBS)
for o in OBS: n = ''.join(c for c in o.name.split('_')[0]); C[n.rstrip()] = C.get(n, 0) + len(o.data.polygons)
A = {}
for n, c in C.items():
    q = n
    for e in ('Left', 'Center', 'Right', 'Front', 'Mid', 'Back'): q = q.replace(e, '')
    A[q] = A.get(q, 0) + c
print('TRIS', sum(C.values()), A)
json.dump([[round(c, 2) for c in p] for p in G_.slots['Lantern']], open(f'{SCR}/HarborDocks_lamps.json', 'w'))
bpy.ops.wm.save_as_mainfile(filepath=f'{SCR}/HarborDocks.blend')
