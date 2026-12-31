# Sketsa kapal pemain ke-3 & ke-4 (blok kasar, bukan aset final). Ukuran: lowerdeck_ship_shape.py
#   HULL=3 blender --background --python lowerdeck_ship_sketch.py -- <folder render> [nama tampak ...]
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sketch_kit import *
from lowerdeck_ship_shape import *
COL.update(band=(.62, .33, .13), glow=(1., .70, .28), dark=(.10, .055, .035), ai=(.90, .42, .10), canvas=(.80, .70, .50))
mat('glow').node_tree.nodes['Color Ramp'].color_ramp.elements[0].color = (*COL['glow'], 1)
R, H, T, CAB = ROOM, HATCH, STAIR, TOP['cabin']; DOOR = dict(x=3.0, h=6.4)
def box(a, b, m): mesh([(x, y, z) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m)
def chain(ps, w, h, m):
    for p, q in zip(ps, ps[1:]): beam(p, q, w, h, m)
def rail(ps, h):   # tutup pagar di atas tiang persegi
    up = V((0, h, 0)); chain([V(p) + up for p in ps], .85, .42, 'trim'); beam(ps[0], V(ps[0]) + up, .55, .55, 'trim', (0, 0, 1))
    for p, q in zip(ps, ps[1:]):
        p, q = V(p), V(q); n = max(1, round((q - p).length / 2.4))
        for k in range(1, n + 1): c = p + (q - p) * k / n; beam(c, c + up, .55, .55, 'trim', (0, 0, 1))
ZT = [z for z in ZS if z >= Z0]
def shell(s):
    n = len(PROF); vs = [p for z in ZS for p in sect(z, s)]
    mark(mesh(vs, [(i * n + j, i * n + n + j, i * n + n + j + 1, i * n + j + 1) for i in range(len(ZS) - 1) for j in range(n - 1)], 'hull', False, .5))
    lift = lambda z: .7 * (main(z) - DECK - WALL); y0 = DECK - 1.9; edge = lambda z: skin(z, main(z), s)
    chain([skin(z, y0 + lift(z), s, .12) for z in ZS[2:]], .3, 1.25, 'band')
    for y in (y0 + 1.1, y0 - 1.1): chain([skin(z, y + lift(z), s, .16) for z in ZS[2:]], .42, .4, 'trim')
    chain([edge(z) for z in ZS[1:]], .8, .32, 'trim')
    cuts = [ZS[1]] + [q for z in CANNONS for q in (z - 2.0, z + 2.0)] + [Z0]   # pagar terputus di moncong meriam
    for a, b in zip(cuts[::2], cuts[1::2]): rail([edge(z) for z in [a] + [z for z in ZS if a + .6 < z < b - .6] + [b]], RAIL - WALL)
def spine():
    B0 = BOW; bz = [z for z in ZS[1:] if z < MID]
    chain([(0, main(B0) + 2.4, lean(B0, main(B0)) - .5)] + [(0, y, lean(B0, y) - .3) for y in (DECK, 2.2, .4)] + [(0, keel(z) - .3, lean(z, keel(z))) for z in bz + [.64 * STERN]], 1., 1.2, 'trim')
    a = .64 * STERN; b = STERN - .5; beam((0, KEEL - .3, a), (0, KEEL - .3, b), 1., 1., 'trim'); zz = [a + (b - a) * i / 6 for i in range(7)]
    mesh([(0, KEEL, a), (0, KEEL, b)] + [(0, keel(z) + .1, z) for z in zz[::-1]], [tuple(range(9))], 'hull', False, .7)
    mesh([(0, KEEL - .8, b), (0, -1.6, b + .1), (0, .8, b + 1.6), (0, .8, b + 3.8), (0, KEEL - .8, b + 3.4)], [(0, 1, 2, 3, 4)], 'trim', False, .7)
def lamp(x, y, z, k=1.): box((x - .4 * k, y, z - .4 * k), (x + .4 * k, y + k, z + .4 * k), 'glow'); box((x - .55 * k, y + k, z - .55 * k), (x + .55 * k, y + 1.25 * k, z + .55 * k), 'iron')
def pane(q, u0, u1, y0, y1):   # jendela di dinding miring; q(u, y, keluar) -> titik
    P = lambda u, y, d: V(q(u, y, d)); m = max(2, round((u1 - u0) / 1.7)); ym = (y0 + y1) / 2; up = P(u0, y1, 0) - P(u0, y0, 0); w = y1 - y0
    beam(P(u0 - .4, ym, .12), P(u1 + .4, ym, .12), .35, w + .8, 'trim', up); beam(P(u0, ym, .28), P(u1, ym, .28), .35, w, 'glow', up)
    for i in range(1, m): u = u0 + (u1 - u0) * i / m; beam(P(u, y0, .55), P(u, y1, .55), .3, .25, 'trim', P(u1, ym, 0) - P(u0, ym, 0))
    if w > 2: beam(P(u0, ym, .5), P(u1, ym, .5), .25, .2, 'trim', up)
def transom():
    z = STERN; L = [skin(z, keel(z) + (main(z) - keel(z)) * b, -1) for _, b in PROF]; Q = [(-p[0], p[1], p[2]) for p in L]; k = len(L); at = lambda x, y, o=.3: (x, y, lean(z, y) + o)
    mark(mesh(L + Q, [(i, i + 1, i + 1 + k, i + k) for i in range(k - 1)], 'hull', False, .5))
    for y in (DECK - .1, DECK - 2.6): x = skin(z, y)[0]; beam(at(-x, y), at(x, y), .5, .4, 'trim')
    beam(at(-3.8, DECK - 1.35, .35), at(3.8, DECK - 1.35, .35), .3, 1.5, 'deck'); beam(skin(z, main(z), 1), skin(z, main(z), -1), .8, .32, 'trim')
def slabs(y, zs, w, e, holes, sides):   # papan memanjang menerus; holes = (x, z0, z1) lubang tangga di tengah
    lo = holes[0] if holes else 3.; kind = lambda a, b: 'n' if min(w(a), w(b)) < lo + 1 else 'h' if holes and holes[1] <= a and b <= holes[2] else 'w'
    runs = []
    for a, b in zip(zs, zs[1:]):
        k = kind(a, b)
        if runs and runs[-1][0] == k: runs[-1][1].append(b)
        else: runs.append((k, [a, b]))
    for s in sides:
        for k, zz in runs:
            if k == 'n': st = [(0, .5), (.5, 1)]; f = lambda z, q: w(z) * q
            else: st = ([] if k == 'h' else [(-1, -.5), (-.5, 0)]) + [(i / 4, (i + 1) / 4) for i in range(4)]; f = lambda z, q: lo * (1 + q) if q < 0 else lo + (w(z) - lo) * q
            for p, q in st: mesh([(s * f(z, u), y, e(z)) for z in zz for u in (p, q)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(zz) - 1)], 'deck', False, .1)
def deck(s):
    zs = sorted([z for z in ZS if z > BOW + 1] + [H['z0'], H['z1']]); slabs(DECK, zs, lambda z: skin(z, DECK)[0] - .3, lambda z: lean(z, DECK) - (.3 if z == STERN else 0), (H['x'], H['z0'], H['z1']), (s,))
    # bingkai & pagar lubang tangga: terbuka di sisi buritan
    x, a, b = H['x'], H['z0'], H['z1']; box((s * x, DECK, a - .4), (s * (x + .4), DECK + .4, b), 'trim'); box((0, DECK, a - .4), (s * x, DECK + .4, a), 'trim')
    P = [V((s * (x + .2), DECK, z)) for z in (a - .2, (a + b) / 2, b - .2)]; up = V((0, 2.6, 0))
    for p in P: beam(p, p + up, .45, .45, 'trim', (0, 0, 1))
    for h in (1.4, 2.6): beam(P[0] + V((0, h, 0)), P[2] + V((0, h, 0)), .3, .3, 'trim')
    beam(P[0] + up, V((0, DECK + 2.6, a - .2)), .3, .3, 'trim')
def topside(s):   # kabin / geladak buritan naik (separuh)
    t = ROOF - .4; Y = lambda z, f: main(z) + (t - main(z)) * f; ys = (0, 1 / 3, 2 / 3, 1); zs = STERN; w0 = wall(Z0, t)[0] - .1
    mark(mesh([wall(z, Y(z, f), s) for z in ZT for f in ys], [(i * 4 + j, i * 4 + 4 + j, i * 4 + 5 + j, i * 4 + j + 1) for i in range(len(ZT) - 1) for j in range(3)], 'hull', False, .4))
    beam(skin(Z0, DECK, s), wall(Z0, t, s), .8, .8, 'trim', (0, 0, 1)); beam(wall(zs, main(zs), s), wall(zs, t, s), .8, .8, 'trim', (0, 0, 1))
    a = [(k * wall(zs, main(zs) + (t - main(zs)) * f)[0], main(zs) + (t - main(zs)) * f, lean(zs, main(zs) + (t - main(zs)) * f)) for f in ys for k in (0, s)]
    mark(mesh(a, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(3)], 'hull', False, .4))
    if CAB:
        d = DOOR; box((s * d['x'], DECK, Z0), (s * w0, t, Z0 + .4), 'hull'); box((s * d['x'], DECK, Z0 - .2), (s * (d['x'] + .5), DECK + d['h'] + .5, Z0 + .5), 'trim')
        box((0, DECK + d['h'], Z0 - .2), (s * d['x'], DECK + d['h'] + .5, Z0 + .5), 'trim'); box((0, DECK + d['h'] + .5, Z0), (s * d['x'], t, Z0 + .4), 'hull')
        for u in (Z0 + 3.2, Z0 + 9.2): pane(lambda u_, y, o: wall(u_, y, s, o), u, u + 3.8, DECK + 3.0, DECK + 6.0)
    else: box((0, DECK, Z0), (s * w0, t, Z0 + .4), 'hull')
def roof(s):   # atap = geladak kemudi, pagar, & tangga luar
    zz = [Z0 - .5] + ZT[1:]; w = lambda z: wall(max(z, Z0), ROOF)[0] + .25; e = lambda z: lean(z, ROOF) + (.3 if z == STERN else 0); slabs(ROOF - .1, zz, w, e, None, (s,))
    chain([(s * w(z), ROOF - .35, e(z)) for z in zz], .45, .8, 'trim'); f, b = zz[0], e(STERN); beam((0, ROOF - .35, f), (s * w(f), ROOF - .35, f), .45, .8, 'trim'); beam((0, ROOF - .35, b), (s * w(STERN), ROOF - .35, b), .45, .8, 'trim')
    q = .35; side = [(s * (w(z) - q), ROOF, e(z) - (q if z == STERN else -q if z == f else 0)) for z in zz]; rail(side + [(0, ROOF, b - q)], RAIL); rail([(0, ROOF, f + q), (s * (T['x0'] - .2), ROOF, f + q)], RAIL)
    # tangga luar kiri & kanan
    n = T['n']; z1 = Z0 - .5; dz = (z1 - T['z0']) / n; dy = (ROOF - DECK) / (n + 1); x0, x1 = s * T['x0'], s * T['x1']; up = V((0, 2.7, 0))
    for i in range(n): z = T['z0'] + i * dz; y = DECK + dy * (i + 1); box((x0, y - (.45 if CAB else y - DECK), z), (x1, y, z + dz + (.2 if i < n - 1 else 0)), 'deck')
    for x in (x0, x1): beam((x, DECK + .3, T['z0'] + .1), (x, ROOF - .5, z1 - .1), .35, .9, 'trim')
    p, q = V((x0, DECK + dy, T['z0'] + .3)), V((x0, ROOF, z1 + .2)); beam(p + up, q + up, .5, .35, 'trim')
    for c in ((p, (p + q) / 2) if CAB else (p,)): beam(c, c + up, .45, .45, 'trim', (0, 0, 1))
def sternwin():
    q = lambda u, y, o: (u, y, lean(STERN, y) + o)
    if CAB: pane(q, -5.4, 5.4, DECK + 2.8, DECK + 6.2)
    else: pane(q, -4.6, 4.6, DECK + .75, DECK + 2.45)
def sternlamp():
    z = lean(STERN, ROOF) - .1
    for x in ((-8, 8) if CAB else (0,)): cyl((x, ROOF + RAIL, z), (x, ROOF + RAIL + .8, z), .2, 'iron', 6); lamp(x, ROOF + RAIL + .8, z, 1.25)
def floor(s):
    x = R['x']; n = 5
    for i in range(n): box((s * x * i / n, FLOOR - .3, R['z0']), (s * x * (i + 1) / n, FLOOR, R['z1']), 'deck')
def lower(s):   # dinding dek bawah (separuh)
    x = R['x']
    box((s * x, FLOOR, R['z0']), (s * (x + .3), CEIL, R['z1']), 'hull')
    for z in (R['z0'], R['z1']): box((0, FLOOR, z - (.3 if z < 0 else 0)), (s * x, CEIL, z + (.3 if z > 0 else 0)), 'hull')
    L = R['z1'] - R['z0']; m = round(L / 7); zz = [R['z0'] + .4 + (L - .8) * i / m for i in range(m + 1)]
    for z in zz: box((s * (x - .5), FLOOR, z - .35), (s * x, CEIL, z + .35), 'trim')
    for y in (FLOOR + 3, FLOOR + 6): beam((s * (x - .02), y, R['z0']), (s * (x - .02), y, R['z1']), .1, .12, 'trim')
    for z in (zz[1], zz[-2]): lamp(s * (x - .95), FLOOR + 5.6, z, .9)
def furnish():
    x, y = R['x'], FLOOR
    for hx in HAMMOCKS:   # tempat tidur gantung = satu per kru AI
        z0, z1 = (R['z1'] - 9.5, R['z1'] - 1.4) if HULL == 4 else (R['z1'] - 9, R['z1'] - 1.2)
        for z in (z0, z1): cyl((hx, y, z), (hx, y + 6.4, z), .28, 'trim', 6)
        n = 8; F = lambda u, v: (hx + v * 1.25 * math.sin(math.pi * u) ** .5, y + 4.9 - 2.0 * math.sin(math.pi * u) + .45 * v * v, z0 + .3 + (z1 - z0 - .6) * u)
        mesh([F(.06 + .88 * i / n, v) for i in range(n + 1) for v in (-1, 0, 1)], [(3 * i + j, 3 * i + j + 1, 3 * i + j + 4, 3 * i + j + 3) for i in range(n) for j in (0, 1)], 'canvas', True, .14)
        for u, z in ((.06, z0), (.94, z1)):
            for v in (-1, 0, 1): cyl((hx, y + 5.2, z), F(u, v), .06, 'rope', 4)
    if HULL == 4:   # meja & bangku kru di depan tangga naik
        box((-2.6, y + 2.3, 9.4), (2.6, y + 2.7, 15.4), 'deck'); [box((a - .25, y, z), (a + .25, y + 2.3, z + .5), 'trim') for a in (-2, 2) for z in (10, 14.4)]
        for a in (-4.1, 4.1): box((a - .7, y + 1.2, 9.6), (a + .7, y + 1.6, 15.2), 'deck'); [box((a - .5, y, z), (a + .5, y + 1.2, z + .4), 'trim') for z in (10.2, 14.2)]
    e = 1 if HULL == 3 else -1; cx = x - 1.8; z = R['z0'] + (13 if HULL == 3 else 12)   # peti & rak peluru
    box((cx - 1.2, y, z), (cx + 1.1, y + 2.2, z + 2.4), 'band'); box((cx - 1.0, y, z + 2.7), (cx + 1.1, y + 2.0, z + 4.9), 'band'); box((cx - .9, y + 2.2, z + .3), (cx + .8, y + 3.7, z + 1.9), 'band')
    z = R['z0'] + (9 if HULL == 3 else 13); box((-x + .5, y, z), (-x + 2.4, y + .9, z + 5), 'trim')
    for i in range(4): lathe((-x + 1.45, y + .8, z + .7 + i * 1.2), (-x + 1.45, y + 2., z + .7 + i * 1.2), [(0, .2), (.2, .5), (.6, .6), (1., .5), (1.2, .15)], 'iron', 8)
def companion(s=0):   # tangga ke dek bawah; s=-1: separuh kiri (potongan)
    dy, dz = (DECK - FLOOR) / (STEPS + 1), (H['z1'] - H['z0']) / STEPS; x = H['x'] - .15; x1 = x if s == 0 else 0
    for i in range(STEPS): z = H['z0'] + i * dz; y = FLOOR + dy * (i + 1); box((-x, y - .45, z), (x1, y, z + dz + .25), 'deck')
    for a in (-x,) + ((x1,) if s == 0 else ()): beam((a, FLOOR + .3, H['z0'] - .1), (a, DECK - .3, H['z1'] + .1), .3, 1.1, 'trim')
def slab():   # muka potongan di x = 0
    b = STERN + (1.5 if CAB else 1.2)
    for z0, z1, y0, y1 in ((R['z0'] - .3, R['z1'] + .3, FLOOR - .5, FLOOR), (BOW + 1.5, H['z0'], CEIL, DECK), (H['z1'], b, CEIL, DECK), (Z0 - .5, b + .6, ROOF - .5, ROOF)): box((-.25, y0, z0), (.02, y1, z1), 'dark')
    for z in (R['z0'], R['z1']): box((-.25, FLOOR, z - .3), (.02, CEIL, z + .3), 'dark')
    box((-.25, DECK, STERN + .9), (.02, ROOF, STERN + 1.4), 'dark')
    box((-.25, DECK + (DOOR['h'] if CAB else 0), Z0 - .1), (.02, ROOF, Z0 + .5), 'dark')
def cabinroom():
    if not CAB: return
    y = DECK; box((-6.8, y + 2.4, 21), (-1.2, y + 2.8, 27), 'deck'); [box((a - .3, y, z - .3), (a + .3, y + 2.4, z + .3), 'trim') for a in (-6.3, -1.7) for z in (21.6, 26.4)]
    box((-6, y + 2.82, 22), (-2, y + 2.86, 26), 'sail'); box((-5, y + 2.87, 23), (-3.6, y + 2.9, 24.4), 'band')   # meja peta
    box((8.6, y, 21), (12.4, y + 1.5, 28.5), 'trim'); box((8.8, y + 1.5, 21.2), (12.2, y + 2.1, 28.3), 'canvas'); box((8.9, y + 2.1, 26.4), (12.1, y + 2.7, 28.2), 'sail')   # ranjang kapten
    box((3.5, y, 29), (7, y + 2, 31), 'band'); lamp(0, ROOF - 2.2, 24)
def mast(i):
    z, t = MASTS[i]; k = W / 12.5; cyl((0, DECK, z), (0, t, z), 1.05 * k, 'hull', 8, .55 * k); cyl((0, DECK, z), (0, DECK + .9, z), 1.55 * k, 'trim', 8); y0, h = SAILS[i][:2]; a = y0 - 5
    for y in (y0 - h * .75, y0 - h * .3, y0 + 3.6): cyl((0, y, z), (0, y + .55, z), 1.02 * k, 'iron', 8)
    if i == (0 if HULL == 3 else 1): c = y0 + 1.6; lathe((0, c, z), (0, c + 2.2, z), [(0, 1.5), (.4, 2.4), (2.2, 2.7)], 'hull', 8); cyl((0, c + 2.1, z), (0, c + 2.5, z), 2.9, 'trim', 8)
    for s in (-1, 1):   # tangga tali tiang (hiasan)
        E = [V(skin(z + d, main(z + d) + RAIL - WALL, s)) for d in ((2.6, 4.4, 6.2) if i == 0 else (-2.6, -.8, 1.0))]; p = V((s * .5, a, z))
        if i == 1 and HULL == 3: E = [V(skin(z + d, main(z + d) + RAIL - WALL, s)) for d in (-5, -3.2, -1.4)]
        for e in E: beam(p, e, .14, .14, 'rope')
        for q in range(2, 12): f = q / 12; beam(p + (E[0] - p) * f, p + (E[2] - p) * f, .1, .1, 'rope')
def stub(i): z = MASTS[i][0]; k = W / 12.5; cyl((0, FLOOR, z), (0, CEIL, z), 1.1 * k, 'hull', 8); cyl((0, FLOOR, z), (0, FLOOR + .8, z), 1.6 * k, 'trim', 8)
def stubup(i): z = MASTS[i][0]; k = W / 12.5; cyl((0, DECK, z), (0, ROOF + 5, z), 1.05 * k, 'hull', 8); cyl((0, DECK, z), (0, DECK + .9, z), 1.55 * k, 'trim', 8)
def square(i):
    z = MASTS[i][0]; y, h, w0, w1 = SAILS[i]; r = .45 * W / 12.5; cyl((-w0 / 2 - .9, y + .3, z - 1.4), (w0 / 2 + .9, y + .3, z - 1.4), r, 'trim', 8); nx, ny = 8, 5; bel = h * .165
    F = lambda u, v: (u * (w0 + (w1 - w0) * v) / 2, y - h * v + 1.5 * (1 - u * u) * v ** 3, z - 1.6 - bel * (1 - u * u) * math.sin(math.pi * min(v * .8 + .08, 1)))
    mesh([F(2 * a / nx - 1, j / ny) for j in range(ny + 1) for a in range(nx + 1)], [(j * 9 + a, j * 9 + a + 1, j * 9 + a + 10, j * 9 + a + 9) for j in range(ny) for a in range(nx)], 'sail', True, .12)
    for s in (-1, 1): cyl((s * w0 * .46, y + .4, z - 1.3), (0, y + 4, z), .1, 'rope', 5); q = min(z + 7.5, Z0 - 1); cyl(F(s, 1), skin(q, main(q) + 1.7, s), .1, 'rope', 5)
def jib():
    h, k, c = [V(p) for p in JIB]; n = 7; vs = []; ix = {}; fs = []
    for i in range(n + 1):
        for j in range(n + 1 - i): a, b = i / n, j / n; g = 1 - a - b; ix[i, j] = len(vs); vs.append(h * a + k * b + c * g + V((-28 * a * b * g * W / 12.5, 0, 0)))
    for i in range(n):
        for j in range(n - i):
            fs.append((ix[i, j], ix[i + 1, j], ix[i, j + 1]))
            if i + j < n - 1: fs.append((ix[i + 1, j], ix[i + 1, j + 1], ix[i, j + 1]))
    mesh(vs, fs, 'sail', True, .12); (z, t) = MASTS[0]; cyl(h, (0, t - 4, z - .3), .1, 'rope', 5)
    for s in (-1, 1): q = JIB[2][2] - 1; cyl(c, skin(q, main(q) + 1.7, s), .1, 'rope', 5)
def sprit():
    k = W / 12.5; p, q = V((0, main(BOW) + .9, BOW + 3)), V((0, *SPRIT)); cyl(p, q, .78 * k, 'hull', 8, .42 * k)
    for f in (.4, .75): c = p + (q - p) * f; cyl(c, c + (q - p).normalized() * .55, .8 * k, 'iron', 8)
def stays(): (za, ta), (zb, tb) = MASTS; cyl((0, *SPRIT), (0, ta - 3, za), .1, 'rope', 5); cyl((0, ta - 3, za), (0, tb - 4, zb), .1, 'rope', 5)
def cannon(s, z):   # ukuran meriam level 1 rev 2 (1,3x sketsa lama)
    k = 1.3; w = min(skin(z + d, DECK)[0] for d in (-2, 2)) - .6 - 5.2 * k; o = lambda x, y, dz=0: (s * (w + x * k), DECK + y * k, z + dz * k)
    lathe(o(2.4, 1.6), o(7.3, 1.6), [(a * k, b * k) for a, b in [(0, .2), (.15, .42), (.45, .3), (.6, .72), (2.2, .64), (2.5, .74), (2.55, .56), (4.3, .46), (4.35, .62), (4.8, .62), (4.85, .34)]], 'iron', 8)
    for d in (-.75, .75):
        beam(o(2.6, .75, d), o(5.1, .75, d), .4 * k, .7 * k, 'hull'); beam(o(3.4, 1.25, d), o(5.1, 1.25, d), .4 * k, .6 * k, 'hull')
        for x in (3., 4.8): cyl(o(x, .42, d - .2), o(x, .42, d + .2), .42 * k, 'trim', 8)
def helm():
    y, z = ROOF, HELM; box((-.9, y, z - .7), (.9, y + .35, z + .8), 'trim')
    for d in (-.5, .5): beam((d, y, z), (d, y + 3.1, z), .35, .9, 'trim', (0, 0, 1))
    c = V((0, y + 3.1, z + .85)); cyl(c - V((0, 0, 1)), c + V((0, 0, .3)), .42, 'hull', 8); n = 12; P = lambda j: c + V((math.cos(2 * math.pi * j / n), math.sin(2 * math.pi * j / n), 0)) * 1.45
    for i in range(n): beam(P(i), P(i + 1), .35, .35, 'hull', (0, 0, 1))
    for i in range(8): t = math.pi * i / 4 + .39; d = V((math.cos(t), math.sin(t), 0)); beam(c + d * .3, c + d * 2.1, .2, .2, 'hull', (0, 0, 1))
def barrel(x, z, y):
    lathe((x, y, z), (x, y + 3.3, z), [(0, .95), (.5, 1.12), (1.65, 1.27), (2.8, 1.12), (3.3, .95)], 'hull', 8)
    for h in (.45, 2.65): cyl((x, y + h, z), (x, y + h + .25, z), 1.17, 'iron', 8)
def who(x, z, y, m='man'):
    for d in (-.5, .5): beam((x + d, y, z), (x + d, y + 2, z), .95, .95, m)
    beam((x, y + 2, z), (x, y + 4, z), 2, 1, m); beam((x, y + 4.05, z), (x, y + 5.1, z), 1.1, 1.1, m)
    for d in (-1.5, 1.5): beam((x + d, y + 2, z), (x + d, y + 4, z), .95, .95, m)
def ladder(s):
    a, b = LADDER, LADDER + 2.2
    for z in (a, b): chain([skin(z, y, s, .4) for y in (main(z) + 1.7, 2.4, .4, -1, -3)], .17, .17, 'rope')
    for k in range(9): y = main(a) + .6 - k * 1.1; beam(skin(a - .3, y, s, .45), skin(b + .3, y, s, .45), .24, .24, 'deck')

for n, s in (('L', -1), ('R', 1)):
    grp('hull' + n); shell(s); grp('deck' + n); deck(s); grp('top' + n); topside(s); grp('roof' + n); roof(s); grp('floor' + n); floor(s); grp('low' + n); lower(s); grp('can' + n); [cannon(s, z) for z in CANNONS]; grp('bt' + n); [barrel(x, z, DECK) for x, z in TOPBARRELS if x * s > 0]
for n, f in (('spine', spine), ('transom', transom), ('win', sternwin), ('lamp', sternlamp), ('furn', furnish), ('cab', cabinroom), ('stairs', companion), ('stairsL', lambda: companion(-1)), ('slab', slab), ('masts', lambda: [mast(0), mast(1)]), ('stubs', lambda: [stub(0), stub(1)]), ('stubup', lambda: [stubup(0), stubup(1)]),
             ('sails', lambda: [square(0), square(1), jib(), stays()]), ('sprit', sprit), ('helm', helm), ('barlow', lambda: [barrel(x, z, FLOOR) for x, z in LOWBARRELS]), ('ladder', lambda: ladder(-1))): grp(n); f()
cz = CANNONS; grp('crew'); who(0, HELM + 3.6, ROOF); who(-5.2, -4 if HULL == 3 else -11.5, DECK); who(3.6, cz[0] - 2, DECK); who(4.6, MASTS[1][0] - 1.5, DECK)
[who(x, z, DECK, 'ai') for x, z in (((-4.4, cz[1] - 5),) if HULL == 3 else ((-5.4, cz[1] - 4.5), (7.6, 9.5)))]
grp('cutcrew'); who(-1.2, HELM + 3.6, ROOF); who(-4.4, -9.5 if HULL == 3 else -14, FLOOR); who(-4.6, cz[0] + 4, DECK); who(-4.5, 5.2 if HULL == 3 else 10.5, DECK)
grp('cutai'); [who(x, z, FLOOR, 'ai') for x, z in (((5.4, 1.8),) if HULL == 3 else ((-5.6, 2.4), (6.6, -2.5)))]

zm, zn = MASTS[0][0], MASTS[1][0]; hx = HAMMOCKS[0]; zh = R['z1'] - 5.2
studio(dict(sea0=(0, SEA, -60), bow=(0, 0, lean(BOW, main(BOW))), stern=(0, 0, lean(STERN, main(STERN))), keel=(0, KEEL - .7, 0), L=(-W, 0, 0), R=(W, 0, 0), main0=(-9, SAILS[0][0] - 8, zm - 3.4), main1=(-7, SAILS[1][0] - 7, zn - 3), jib=(0, JIB[1][1] + 6, JIB[2][2] - 7), sprit=(0, SPRIT[0] - 1.4, SPRIT[1] + 6),
    helm=(0, ROOF + 3.6, HELM + 1), roof=(-5, ROOF, STERN - 4), stairL=(-(T['x0'] + 1.8), DECK + (ROOF - DECK) * .55, (T['z0'] + Z0) / 2), stairR=(T['x0'] + 1.8, DECK + (ROOF - DECK) * .55, (T['z0'] + Z0) / 2), hatch=(0, DECK - 1.5, (H['z0'] + H['z1']) / 2), door=(0, DECK + 4, Z0), ladder=(-W * .8, .5, LADDER + 1),
    canL=(-W, DECK + 2, cz[1]), canR=(W, DECK + 2, cz[1]), bt=(TOPBARRELS[1][0], DECK + 2.4, TOPBARRELS[1][1]), btR=(TOPBARRELS[0][0], DECK + 2.4, TOPBARRELS[0][1]), bl=(LOWBARRELS[1][0], FLOOR + 2, LOWBARRELS[1][1]), blR=(LOWBARRELS[0][0], FLOOR + 2.5, LOWBARRELS[0][1]), ham=(hx, FLOOR + 3.2, zh), hamR=(HAMMOCKS[-1], FLOOR + 3.2, zh),
    step=(-1.2, (DECK + FLOOR) / 2, (H['z0'] + H['z1']) / 2 - .6), r0=(0, FLOOR, R['z0']), r1=(0, FLOOR, R['z1']), floor=(0, FLOOR, 0), ceil=(0, CEIL, 0), rx0=(-R['x'], 0, 0), rx1=(R['x'], 0, 0), map=(-4, DECK + 3, 24), bed=(10.5, DECK + 2.4, 25), cabin=(-W * .9, DECK + 6.8, Z0 + 1.4), crate=(R['x'] - 1.8, FLOOR + 3, R['z0'] + 13), balls=(-R['x'] + 1.4, FLOOR + 1.6, R['z0'] + (11.5 if HULL == 3 else 15.5)), table=(0, FLOOR + 2.7, 12.4), win=(0, DECK + (4.5 if CAB else 1.6), STERN + 1.4)))
both = lambda *g: [a + b for a in g for b in 'LR']
base = both('hull', 'deck', 'top', 'roof', 'floor', 'can', 'bt', 'low') + ['spine', 'transom', 'win', 'lamp', 'stairs', 'helm', 'ladder', 'sprit', 'furn', 'barlow', 'stubs']; full = base + ['masts', 'sails', 'crew']; q = W / 12.5
span = -SPRIT[1] + STERN + 8; zc = (SPRIT[1] + STERN) / 2; hgt = max(t for _, t in MASTS) - KEEL + 3; yc = (max(t for _, t in MASTS) + KEEL) / 2
cut = ['hullL', 'deckL', 'topL', 'roofL', 'floorL', 'lowL', 'canL', 'btL', 'spine', 'transom', 'win', 'lamp', 'stairsL', 'slab', 'helm', 'stubs', 'stubup', 'furn', 'cab', 'barlow', 'cutcrew', 'cutai']
clen = STERN - BOW + 12
P = lambda x, y, z, k=1.: tuple(a * q * k for a in (x, y, z))
run({
 'side': (full, (-300, yc, zc), (0, yc, zc), (2000, round(2000 * max(hgt / span, .1))), span),
 'front': (full, (0, yc, -300), (0, yc, 0), (1000, 1600), hgt),
 'rear': (full, (0, yc, 300), (0, yc, 0), (1000, 1600), hgt),
 'hero': (full, P(-78, 36, -78), (0, 13 * q, -8 * q), (2000, 1700), None, 35),
 'aft': (full, P(-58, 42, 74), (0, 14 * q, -4), (1800, 1700), None, 33),
 'deck': (base + ['stubup', 'crew'], P(-28, 52, -52), (.5, 2, 0), (1900, 1500), None, 37),
 'cut': (cut, (300, 3, (BOW + STERN) / 2 + 1), (0, 3, (BOW + STERN) / 2 + 1), (2200, 900), clen),
 'cabin': (both('hull', 'deck', 'top') + ['spine', 'transom', 'cab'], (-9, 47, -14), (0, DECK + 1, 20), (1500, 1200), None, 44),
 'room': (['hullL', 'lowL', 'floorL', 'floorR', 'stairs', 'stubs', 'furn', 'barlow', 'cutai'], (R['x'] * 2.8, 37 * q, -21 * q), (0, FLOOR + 1.5, (R['z0'] + R['z1']) / 2), (1900, 1400), None, 38),
})
if len(sys.argv) <= sys.argv.index('--') + 2 or 'top' in sys.argv:
    top('top', base + ['masts'], (SPRIT[1] + STERN) / 2, span, (2000, 900)); top('plan', both('low', 'floor') + ['stairs', 'stubs', 'furn', 'barlow'], (R['z0'] + R['z1']) / 2, R['z1'] - R['z0'] + 3, (1800, 900))
