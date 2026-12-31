# Sketsa Wavebreaker versi KABIN (blok kasar, bukan aset final). Ukuran: wavebreaker_cabin_shape.py
#   blender --background --python wavebreaker_cabin_sketch.py -- <folder render> [nama tampak ...]
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sketch_kit import *
from wavebreaker_cabin_shape import *
COL.update(band=(.62, .33, .13), glow=(1., .70, .28), sail2=(.16, .36, .42))
mat('glow').node_tree.nodes['Color Ramp'].color_ramp.elements[0].color = (*COL['glow'], 1)
C, T = CABIN, STAIR
box = lambda a, b, m: mesh([(x, y, z) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m)
def chain(ps, w, h, m):
    for p, q in zip(ps, ps[1:]): beam(p, q, w, h, m)
def rail(ps, h, skip=(), first=0):   # tutup pagar di atas tiang-tiang persegi; skip = z yang tiangnya dilewati (moncong meriam)
    up = V((0, h, 0)); chain([V(p) + up for p in ps], .8, .4, 'trim')
    for i, (p, q) in enumerate(zip(ps, ps[1:])):
        p, q = V(p), V(q); n = max(1, round((q - p).length / 2.4))
        for k in range(first if i == 0 else 1, n + 1):
            c = p + (q - p) * k / n
            if all(abs(c.z - z) > 1.1 for z in skip): beam(c, c + up, .5, .5, 'trim', (0, 0, 1))
def shell(s):
    n = len(PROF); vs = [p for z in ZS for p in sect(z, s)]
    mark(mesh(vs, [(i * n + j, i * n + n + j, i * n + n + j + 1, i * n + j + 1) for i in range(len(ZS) - 1) for j in range(n - 1)], 'hull', False, .5))
    lift = lambda z: .7 * (main(z) - DECK - WALL)
    chain([skin(z, 1.7 + lift(z), s, .12) for z in ZS[2:]], .3, 1.1, 'band')
    for y in (2.75, .65): chain([skin(z, y + lift(z), s, .16) for z in ZS[2:]], .4, .36, 'trim')
    ps = [skin(z, main(z), s) for z in ZS[1:]]; chain(ps, .75, .3, 'trim'); rail([p for p, z in zip(ps, ZS[1:]) if z <= C['z0']], RAIL - WALL, CANNONS)
def spine():
    chain([(0, main(BOW) + 2.3, lean(BOW, main(BOW)) - .5)] + [(0, y, lean(BOW, y) - .3) for y in (4, 2, .4)] + [(0, keel(z) - .3, lean(z, keel(z))) for z in (-25.7, -24.7, -22.5, -20, -17, -14, -10, 7)], .9, 1.1, 'trim')
    beam((0, KEEL - .3, 7), (0, KEEL - .3, 20.1), .9, .9, 'trim'); mesh([(0, KEEL, 7), (0, KEEL, 20.25), (0, keel(19.9) + .3, 20.4), (0, keel(16), 16), (0, keel(12), 12)], [(0, 1, 2, 3, 4)], 'hull', False, .7)
    mesh([(0, KEEL - .7, 20.0), (0, -1.6, 20.2), (0, 1.0, 21.5), (0, 1.0, 23.3), (0, KEEL - .7, 22.9)], [(0, 1, 2, 3, 4)], 'trim', False, .6)
def transom():
    z = STERN; L = [skin(z, keel(z) + (main(z) - keel(z)) * b, -1) for _, b in PROF]; R = [(-p[0], p[1], p[2]) for p in L]; k = len(L)
    mark(mesh(L + R, [(i, i + 1, i + 1 + k, i + k) for i in range(k - 1)], 'hull', False, .5)); at = lambda x, y, o=.3: (x, y, lean(z, y) + o)
    for y in (3.4, 1.3): x = skin(z, y)[0]; beam(at(-x, y), at(x, y), .5, .36, 'trim')
    beam(at(-3.2, 2.35, .35), at(3.2, 2.35, .35), .3, 1.3, 'deck')
    a, b = skin(z, main(z), 1), skin(z, main(z), -1); beam(a, b, .75, .3, 'trim')
def deck():
    zs = [z for z in ZS if z > -25]; n = 9; w = lambda z: skin(z, DECK)[0] - .3; e = lambda z: lean(z, DECK) - (.3 if z == STERN else 0)
    for i in range(n): mesh([(w(z) * (2 * q / n - 1), DECK, e(z)) for z in zs for q in (i, i + 1)], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(zs) - 1)], 'deck', False, .1)
def lamp(x, y, z): box((x - .4, y, z - .4), (x + .4, y + 1, z + .4), 'glow'); box((x - .55, y + 1, z - .55), (x + .55, y + 1.25, z + .55), 'iron')
def window(x0, x1, y0, y1, face, ax):   # jendela menonjol tipis di dinding; ax = sumbu arah dinding menghadap
    f = lambda u, y, d: (u, y, face + d) if ax == 'z' else (face + d, y, u); s = 1 if face > 0 else -1
    box(f(x0 - .35, y0 - .35, 0), f(x1 + .35, y1 + .35, s * .25), 'trim'); box(f(x0, y0, s * .1), f(x1, y1, s * .35), 'glow'); m = round((x1 - x0) / 1.6)
    for i in range(1, m): u = x0 + (x1 - x0) * i / m; box(f(u - .1, y0, s * .2), f(u + .1, y1, s * .45), 'trim')
    box(f(x0, (y0 + y1) / 2 - .1, s * .2), f(x1, (y0 + y1) / 2 + .1, s * .45), 'trim')
def pane(q, u0, u1, y0, y1):   # jendela di dinding miring; q(u, y, keluar) -> titik
    P = lambda u, y, d: V(q(u, y, d)); m = round((u1 - u0) / 1.7); ym = (y0 + y1) / 2; up = P(u0, y1, 0) - P(u0, y0, 0); w = y1 - y0
    beam(P(u0 - .4, ym, .12), P(u1 + .4, ym, .12), .35, w + .8, 'trim', up); beam(P(u0, ym, .28), P(u1, ym, .28), .35, w, 'glow', up)
    for i in range(1, m): u = u0 + (u1 - u0) * i / m; beam(P(u, y0, .55), P(u, y1, .55), .3, .25, 'trim', P(u1, ym, 0) - P(u0, ym, 0))
    beam(P(u0, ym, .5), P(u1, ym, .5), .25, .2, 'trim', up)
CZ = [z for z in ZS if z >= C['z0']]
def cabin():
    z0, d, zs = C['z0'], DOOR, STERN; top = ROOF - .4
    for s in (-1, 1):
        ys = [0, 1 / 3, 2 / 3, 1]; Y = lambda z, f: main(z) + (top - main(z)) * f
        mark(mesh([wall(z, Y(z, f), s) for z in CZ for f in ys], [(i * 4 + j, i * 4 + 4 + j, i * 4 + 5 + j, i * 4 + j + 1) for i in range(len(CZ) - 1) for j in range(3)], 'hull', False, .4))
        w = wall(z0, top)[0] - .1; box((s * d['x'], DECK, z0), (s * w, top, z0 + .4), 'hull')
        beam(skin(z0, DECK, s), wall(z0, top, s), .7, .7, 'trim', (0, 0, 1)); beam(wall(zs, main(zs), s), wall(zs, top, s), .7, .7, 'trim', (0, 0, 1))
        box((s * d['x'], DECK, z0 - .2), (s * (d['x'] + .45), DECK + d['h'] + .45, z0 + .5), 'trim')
        pane(lambda u, y, o: wall(u, y, s, o), 11.6, 15.6, DECK + 2.7, DECK + 5.4)
    box((-d['x'], DECK + d['h'], z0 - .2), (d['x'], DECK + d['h'] + .45, z0 + .5), 'trim'); box((-d['x'], DECK + d['h'] + .45, z0), (d['x'], top, z0 + .4), 'hull')
    a = [wall(zs, main(zs) + (top - main(zs)) * f, s) for f in (0, 1 / 3, 2 / 3, 1) for s in (-1, 1)]; mark(mesh(a, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(3)], 'hull', False, .4))
    pane(lambda u, y, o: (u, y, lean(zs, y) + o), -3.6, 3.6, DECK + 2.7, DECK + 5.5)
def inside():
    lamp(0, DECK + 5.3, 18.6); box((6.6, DECK + 1.3, 9.4), (8.2, DECK + 1.7, 14.4), 'deck'); [box((6.8, DECK, z), (8.0, DECK + 1.3, z + .4), 'trim') for z in (9.8, 13.6)]
def roof():
    y, n = ROOF, 8; zz = [C['z0'] - .5] + CZ[1:]; w = lambda z: wall(max(z, C['z0']), y)[0] + .25; e = lambda z: lean(z, y) + (.3 if z == STERN else 0)
    for i in range(n): mesh([(w(z) * (2 * q / n - 1), y - .2, e(z)) for z in zz for q in (i, i + 1)], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(zz) - 1)], 'deck', False, .4)
    for s in (-1, 1): chain([(s * w(z), y - .3, e(z)) for z in zz], .4, .8, 'trim')
    f, b = zz[0], e(STERN); beam((-w(f), y - .3, f), (w(f), y - .3, f), .4, .8, 'trim'); beam((-w(STERN), y - .3, b), (w(STERN), y - .3, b), .4, .8, 'trim')
    q = .3; R = [(w(z) - q, y, e(z) - (q if z == STERN else -q if z == f else 0)) for z in zz]; L = [(-a, b_, c) for a, b_, c in R][::-1]
    rail([(T['x1'] + .1, y, f + q)] + R + L, RAIL)
def stairs():
    a, b, n = T['x0'], T['x1'], T['n']; z1 = C['z0'] - .5; dz = (z1 - T['z0']) / n; dy = (ROOF - DECK) / (n + 1); up = V((0, 2.7, 0))
    for i in range(n): z = T['z0'] + i * dz; y = DECK + dy * (i + 1); box((a, y - .4, z), (b, y, z + dz + (.2 if i < n - 1 else 0)), 'deck')
    for x in (a, b): beam((x, DECK + .3, T['z0'] + .1), (x, ROOF - .6, z1 - .2), .3, .9, 'trim')
    p, q = V((b, DECK + dy, T['z0'] + .3)), V((b, ROOF, z1 + .2)); beam(p + up, q + up, .5, .35, 'trim')
    for c in (p, (p + q) / 2): beam(c, c + up, .4, .4, 'trim', (0, 0, 1))
def mast():
    z, t = MAST; cyl((0, DECK, z), (0, t, z), 1.0, 'hull', 8, .55); cyl((0, DECK, z), (0, DECK + .9, z), 1.5, 'trim', 8)
    for y in (14.5, 26, 36.5): cyl((0, y, z), (0, y + .5, z), 1.0, 'iron', 8)
    for s in (-1, 1):   # tangga tali tiang (hiasan)
        E = [V(skin(q, main(q) + RAIL - WALL, s)) for q in (-10, -8.2, -6.4)]; a = V((s * .5, 33, z))
        for e in E: beam(a, e, .13, .13, 'rope')
        for k in range(2, 10): f = k / 10; beam(a + (E[0] - a) * f, a + (E[2] - a) * f, .1, .1, 'rope')
    p, q = V((0, main(BOW) + .9, -23.5)), V((0, 12.6, -41)); cyl(p, q, .7, 'hull', 8, .4); cyl(q, (0, t - 2.5, z), .1, 'rope', 5)
    for f in (.45, .8): c = p + (q - p) * f; cyl(c, c + (q - p).normalized() * .5, .72, 'iron', 8)
def square(m):   # layar utama
    z, y, h, w0, w1 = MAST[0], 35, 18.2, 23, 26; cyl((-w0 / 2 - .8, y + .3, z - 1.1), (w0 / 2 + .8, y + .3, z - 1.1), .45, 'trim', 8); nx, ny = 8, 5
    F = lambda u, v: (u * (w0 + (w1 - w0) * v) / 2, y - h * v + 1.3 * (1 - u * u) * v ** 3, z - 1.3 - 3.0 * (1 - u * u) * math.sin(math.pi * min(v * .8 + .08, 1)))
    mesh([F(2 * i / nx - 1, j / ny) for j in range(ny + 1) for i in range(nx + 1)], [(j * 9 + i, j * 9 + i + 1, j * 9 + i + 10, j * 9 + i + 9) for j in range(ny) for i in range(nx)], m, True, .12)
    for s in (-1, 1): cyl((s * w0 * .46, y + .4, z - 1.), (0, y + 3.5, z), .09, 'rope', 5); cyl(F(s, 1), skin(-1.2, main(-1.2) + 1.7, s), .09, 'rope', 5)
def side(m):   # side sail: segitiga dari tiang ke tiang haluan, menyatu dengan haluan (user rev 2)
    h, k, c = [V(p) for p in JIB]; n = 7; vs = []; ix = {}; fs = []
    for i in range(n + 1):
        for j in range(n + 1 - i):
            a, b = i / n, j / n; g = 1 - a - b; ix[i, j] = len(vs); vs.append(h * a + k * b + c * g + V((-2.6 * 6.75 * a * b * g * 1.6, 0, 0)))
    for i in range(n):
        for j in range(n - i):
            fs.append((ix[i, j], ix[i + 1, j], ix[i, j + 1]))
            if i + j < n - 1: fs.append((ix[i + 1, j], ix[i + 1, j + 1], ix[i, j + 1]))
    mesh(vs, fs, m, True, .12); cyl(h, (0, 40, MAST[0] - .3), .1, 'rope', 5)
    for s in (-1, 1): cyl(c, skin(-15.8, main(-15.8) + 1.7, s), .09, 'rope', 5)
def cannon(s, z):
    w = skin(z, DECK)[0] - 5.9; o = lambda x, y, dz=0: (s * (x + w), DECK + y, z + dz)
    lathe(o(2.4, 1.75), o(7.3, 1.75), [(0, .2), (.15, .42), (.45, .3), (.6, .72), (2.2, .64), (2.5, .74), (2.55, .56), (4.3, .46), (4.35, .62), (4.8, .62), (4.85, .34)], 'iron', 8)
    for d in (-.75, .75):
        beam(o(2.6, .75, d), o(5.1, .75, d), .4, .7, 'hull'); beam(o(3.4, 1.35, d), o(5.1, 1.35, d), .4, .6, 'hull')
        for x in (3., 4.8): cyl(o(x, .42, d - .2), o(x, .42, d + .2), .42, 'trim', 8)
def helm():
    y, z = ROOF, HELM; box((-.9, y, z - .7), (.9, y + .35, z + .8), 'trim')
    for d in (-.5, .5): beam((d, y, z), (d, y + 3.1, z), .35, .9, 'trim', (0, 0, 1))
    c = V((0, y + 3.1, z + .85)); cyl(c - V((0, 0, 1)), c + V((0, 0, .3)), .42, 'hull', 8); n = 12; P = lambda j: c + V((math.cos(2 * math.pi * j / n), math.sin(2 * math.pi * j / n), 0)) * 1.45
    for i in range(n): beam(P(i), P(i + 1), .35, .35, 'hull', (0, 0, 1))
    for i in range(8): t = math.pi * i / 4 + .39; d = V((math.cos(t), math.sin(t), 0)); beam(c + d * .3, c + d * 2.1, .2, .2, 'hull', (0, 0, 1))
def barrel(x, z):
    lathe((x, DECK, z), (x, DECK + 3.3, z), [(0, .95), (.5, 1.12), (1.65, 1.27), (2.8, 1.12), (3.3, .95)], 'hull', 8)
    for h in (.45, 2.65): cyl((x, DECK + h, z), (x, DECK + h + .25, z), 1.17, 'iron', 8)
for n, f in (('hull', lambda: (shell(-1), shell(1), spine(), transom(), deck())), ('cabin', cabin), ('inside', inside), ('roof', roof), ('stairs', stairs), ('mast', mast), ('square', lambda: square('sail')), ('side', lambda: side('sail')),
             ('square2', lambda: square('sail2')), ('side2', lambda: side('sail2')), ('cannons', lambda: [cannon(s, z) for s in (-1, 1) for z in CANNONS]), ('helm', helm), ('barrels', lambda: [barrel(*b) for b in BARRELS])): grp(n); f()
grp('ladder'); [chain([skin(z, y, -1, .4) for y in (main(z) + 1.6, 2, -1, -3)], .16, .16, 'rope') for z in (-18.4, -16.4)]
for k in range(8): y = 5.2 - k * 1.1; p, q = skin(-18.7, y, -1, .45), skin(-16.1, y, -1, .45); beam(p, q, .22, .22, 'deck')
grp('crew'); man(0, 13.4, ROOF); man(-3.2, -17, DECK); man(4.6, 3, DECK)
grp('increw'); man(-1, 12, DECK)
grp('lamp'); zl = lean(STERN, ROOF) + .1; cyl((0, ROOF + RAIL, zl), (0, ROOF + RAIL + .7, zl), .2, 'iron', 6); lamp(0, ROOF + RAIL + .7, zl)
zt = MAST[0]
studio(dict(sea0=(0, SEA, -60), bow=(0, 0, lean(BOW, main(BOW))), stern=(0, 0, lean(STERN, main(STERN))), keel=(0, KEEL - .7, 0), L=(-10.5, 0, 0), R=(10.5, 0, 0), main=(-7, 27, zt - 2.5), mainb=(-6, 22, zt - 2), side=(0, 18, -23), mast=(0, 41, zt), helm=(0, ROOF + 3.4, HELM + 1), roof=(-4, ROOF, 15), sprit=(0, 11, -37),
    cabin=(-9.5, 7, 9.5), stair=(-7, 7.4, 3), stairtop=(-7.3, ROOF, 5), door=(0, DECK + 4, 7.5), cannonR=(10.6, 5.4, CANNONS[1]), ladder=(-9, 0, -17.4), window=(0, DECK + 4, 22.5), name=(0, 2.4, 22), barrel=(BARRELS[1][0], DECK + 3, BARRELS[1][1]), barrelR=(BARRELS[0][0], DECK + 3, BARRELS[0][1]),
    fig=(0, 6.5, -26.8), bench=(7.4, DECK + 1.7, 12)))
base = ['hull', 'cabin', 'inside', 'roof', 'stairs', 'mast', 'cannons', 'helm', 'barrels', 'ladder', 'lamp']; full = base + ['square', 'side', 'crew']; H = ((-64, 32, -56), (0, 15.5, -8), (1900, 1700), None, 35); A = ((-86, 30, -24), (0, 16, -8), (1900, 1500), None, 40)
run({
 'side': (full, (-300, 18, -9), (0, 18, -9), (1800, 1500), 74),
 'front': (full, (0, 18, -300), (0, 18, 0), (800, 1500), 60),
 'rear': (full, (0, 18, 300), (0, 18, 0), (800, 1500), 60),
 'hero': (full, *H),
 'aft': (full, (-50, 35, 60), (0, 15, -5), (1800, 1700), None, 34),
 'deck': ([g for g in base if g != 'mast'] + ['crew'], (-19, 32, -33), (.5, 6.5, 4), (1600, 1200), None, 42),
 'room': (['hull', 'cabin', 'inside', 'stairs', 'barrels', 'increw'], (-7, 44, -20), (0, 4, 10), (1500, 1100), None, 47),
 'sail1': (base + ['square'], *A), 'sail2': (base + ['square', 'side'], *A), 'sail3': (base + ['square2', 'side2'], *A),
})
if len(sys.argv) <= sys.argv.index('--') + 2: top('top', ['hull', 'cabin', 'roof', 'stairs', 'mast', 'cannons', 'helm', 'ladder', 'lamp'], -9.5, 66, (1900, 720))
