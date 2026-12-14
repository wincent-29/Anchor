# Sketsa StarterShip (blok kasar, bukan aset final). Pakai kit umum sketch_kit.py
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sketch_kit import *
from starter_ship_shape import *
def hull():
    for s in (-1, 1):
        vs = []; fs = []; n = len(PROF)
        for z in ZS: vs += sect(z, s)
        for i in range(len(ZS) - 1):
            for j in range(n - 1): fs.append((i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1))
        # bukaan meriam: potong bagian atas pagar di antara CZ +- GAP
        g = ZS.index(CZ - GAP); fs.remove((g * n + 4, (g + 1) * n + 4, (g + 1) * n + 5, g * n + 5))
        a, b = vs[g * n + 4], vs[(g + 1) * n + 4]; c, d = vs[g * n + 5], vs[(g + 1) * n + 5]; y = DECK + .55
        f = lambda p, q: tuple(p[i] + (q[i] - p[i]) * max(0, (y - p[1]) / (q[1] - p[1])) for i in range(3))
        i0 = len(vs); vs += [a, b, f(b, d), f(a, c)]
        if y > a[1]: fs.append((i0, i0 + 1, i0 + 2, i0 + 3))
        o = mesh(vs, fs, 'hull', True, .5)
        mark(o)
        # bingkai bukaan
        for e in (vs[i0 + 2], vs[i0 + 3]):
            z = e[2]; beam((e[0], DECK, z), (e[0], sheer(z) + .25, z), .75, .55, 'trim')
        beam(vs[i0 + 3], vs[i0 + 2], .95, .35, 'trim')
        # tutup pagar & lis lambung (garis air gelap)
        for i in range(len(ZS) - 1):
            if i == g: continue
            p, q = vs[i * n + 5], vs[(i + 1) * n + 5]; beam((p[0], p[1] + .1, p[2]), (q[0], q[1] + .1, q[2]), .95, .4, 'trim')
        for i in range(len(ZS) - 1):
            lis = lambda z: (s * (half(z) + .12), keel(z) + (sheer(z) - keel(z)) * .72, z)
            beam(lis(ZS[i]), lis(ZS[i + 1]), .35, .55, 'trim')
        # rusuk pagar dalam
        for z in (-15, -11, -7.5, 0, 9, 14):
            x = s * (half(z) - .45); beam((x, DECK, z), (x, sheer(z), z), .4, .5, 'trim')
    # buritan rata
    L = sect(17, -1); R = sect(17, 1); vs = L + R[::-1]; mesh(vs, [tuple(range(len(vs)))], 'hull', False, .5)
    beam((-half(17), sheer(17) + .1, 17), (half(17), sheer(17) + .1, 17), .95, .45, 'trim')
    # dek: papan memanjang
    n = 8
    for i in range(n):
        vs = []; zs = [z for z in ZS if z >= -21.5]
        for z in zs: w = half(z) - .25; vs += [(-w + 2 * w * i / n, DECK, z), (-w + 2 * w * (i + 1) / n, DECK, z)]
        mesh(vs, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(zs) - 1)], 'deck')
    # linggi haluan & lunas
    pts = [(0, sheer(-22) + 1.2, -22.3), (0, 3, -22.3), (0, .3, -22)] + [(0, keel(z) - .25, z) for z in (-20.4, -18.5, -16, -13, -10)] + [(0, -5.25, 17.2)]
    for p, q in zip(pts, pts[1:]): beam(p, q, .9, 1.1, 'trim')
    # daun kemudi
    beam((0, -5, 18), (0, 4.6, 18), .5, 1.6, 'trim', (0, 0, 1))
    for y in (-3, 1, 3.6): beam((0, y, 16.9), (0, y, 18.9), .75, .35, 'iron')
    # papan nama & lentera
    beam((-2.4, 4.6, 17.4), (2.4, 4.6, 17.4), .3, 1.1, 'deck'); cyl((3.6, 4.2, 17.8), (3.6, 5.4, 17.8), .4, 'brass', 6)
    # tangga tali starboard (kanan)
    for z in (-7.2, -5.2): beam((half(z) + .55, sheer(z), z), (half(z) + .35, -2.6, z), .16, .16, 'rope')
    for k in range(6): y = 5 - k * 1.35; beam((half(-6.2) + .5, y, -7.5), (half(-6.2) + .5, y, -4.9), .22, .22, 'deck')
    # tiang & selongsong
    cyl((0, DECK - .5, MAST), (0, 27.5, MAST), .75, 'hull', 10, .5); cyl((0, DECK, MAST), (0, DECK + .8, MAST), 1.15, 'trim', 10)
    for y in (12, 24): cyl((0, y, MAST), (0, y + .5, MAST), .85, 'iron', 10)
def mainsail():
    cyl((-8.6, 25, MAST - .9), (8.6, 25, MAST - .9), .42, 'trim', 8)
    nx, ny = 8, 5; vs = []; fs = []
    for j in range(ny + 1):
        v = j / ny; w = 7.8 + .7 * v
        for i in range(nx + 1):
            u = 2 * i / nx - 1; belly = 2.2 * (1 - u * u) * math.sin(math.pi * min(v * .8 + .08, 1))
            vs.append((u * w, 24.7 - 13.2 * v + 1.0 * (1 - u * u) * v ** 3, MAST - 1.1 - belly))
    for j in range(ny):
        for i in range(nx): a = j * (nx + 1) + i; fs.append((a, a + 1, a + nx + 2, a + nx + 1))
    mesh(vs, fs, 'sail', True, .12)
    for s in (-1, 1):
        cyl((s * 8.3, 25, MAST - .9), (0, 27.2, MAST), .09, 'rope', 5)
def sheets(): [cyl((s * 8.5, 11.5, MAST - 1.1), (s * half(2) * .97, sheer(2), 2), .09, 'rope', 5) for s in (-1, 1)]
def cannon(s, z):
    o = lambda x, y, dz=0: (s * x, DECK + y, z + dz)
    cyl_ = [(0, .2), (.15, .42), (.45, .3), (.6, .72), (2.2, .64), (2.25, .74), (2.5, .74), (2.55, .56), (4.3, .46), (4.35, .62), (4.7, .62), (4.75, .34)]
    lathe(o(2.4, 1.75), o(7.15, 1.75), cyl_, 'iron', 12)
    for d in (-.75, .75):
        beam(o(2.6, .75, d), o(5.1, .75, d), .4, .7, 'hull'); beam(o(3.4, 1.35, d), o(5.1, 1.35, d), .4, .6, 'hull')
        for x in (3., 4.8): cyl(o(x, .42, d - .22 + (d > 0) * .25), o(x, .42, d + .22 + (d > 0) * .0 + (d < 0) * -.25 + .2), .42, 'trim', 10)
    cyl(o(4.2, 1.7, -.95), o(4.2, 1.7, .95), .2, 'iron', 8)
def helm(z=HELM):
    for d in (-.8, .8): beam((d * .55, DECK, z + .1), (d * .55, DECK + 3.1, z + .1), .35, .9, 'trim', (0, 0, 1))
    beam((-.9, DECK + .2, z + .1), (.9, DECK + .2, z + .1), 1.8, .4, 'trim'); c = V((0, DECK + 3.1, z + .95)); cyl(c - V((0, 0, 1.1)), c + V((0, 0, .3)), .42, 'hull', 10)
    n = 16; vs = []; fs = []
    for i in range(n):
        t = 2 * math.pi * i / n
        for r, q in ((1.25, -.16), (1.6, -.16), (1.6, .16), (1.25, .16)): vs.append(c + V((r * math.cos(t), r * math.sin(t), q)))
        for k in range(4): j = (i + 1) % n; fs.append((i * 4 + k, i * 4 + (k + 1) % 4, j * 4 + (k + 1) % 4, j * 4 + k))
    mesh(vs, fs, 'hull')
    for i in range(8): t = math.pi * i / 4 + .39; d = V((math.cos(t), math.sin(t), 0)); beam(c + d * .3, c + d * 2.1, .2, .2, 'hull', (0, 0, 1))
def barrel(x, z):
    lathe((x, DECK, z), (x, DECK + 3.3, z), [(0, .95), (.5, 1.12), (1.65, 1.27), (2.8, 1.12), (3.3, .95)], 'hull', 12)
    for y, r in ((.45, 1.16), (2.65, 1.16)): cyl((x, DECK + y, z), (x, DECK + y + .25, z), r, 'iron', 12)

grp('hull'); hull()
grp('main'); mainsail()
grp('sheets'); sheets()
grp('cannons'); [cannon(s, CZ) for s in (-1, 1)]
grp('cannon1'); cannon(1, CZ)
grp('helm'); helm()
grp('barrel'); barrel(*BARREL)
grp('slots')
for s in (-1, 1): ring((s * 3.6, DECK + .1, CZ), 'y', 1.9)
ring((BARREL[0], DECK + .1, BARREL[1]), 'y', 1.4); ring((0, DECK + .1, HELM + .3), 'y', 1.5); ring((0, 5.2, -23), 'z', 1.25)
grp('man'); man(-2.6, 14.2, DECK); man(-.5, -6.5, DECK)

studio(dict(cannonR=(5.5, 5.6, CZ), cannonL=(-5.5, 5.6, CZ), helm=(0, 7, HELM + 1), mast=(0, 18, MAST), masttop=(0, 9, MAST), main=(5.5, 20, MAST - 2), barrel=(BARREL[0], 5.5, BARREL[1]),
            fig=(0, 5.2, -23.2), ladder=(half(-6.2) + .5, 2, -6.2), name=(0, 4.6, 17.6), rudder=(0, 0, 19), slotCR=(3.6, 3.6, CZ), slotCL=(-3.6, 3.6, CZ), slotH=(0, 3.6, HELM), slotB=(BARREL[0], 3.6, BARREL[1]), man=(-2.6, 8, 14.2),
            sea0=(0, -1.8, -40), bow=(0, 0, -22.6), stern=(0, 0, 17), keel=(0, -5.2, 0), L=(-6.4, 0, 0), R=(6.4, 0, 0)))
full = ['hull', 'main', 'sheets', 'cannons', 'helm', 'barrel', 'man']
run({
 'side': (full, (200, 11, -2.5), (0, 11, -2.5), (1500, 1050), 56),
 'front': (full, (0, 11, -200), (0, 11, 0), (760, 1050), 39.2),
 'rear': (full, (0, 11, 200), (0, 11, 0), (760, 1050), 39.2),
 'hero': (full, (46, 27, -52), (0, 8.5, -4), (1700, 1250), None, 39),
 'empty': (['hull', 'slots'], (24, 46, -38), (0, 4, -3), (1500, 1100), None, 44),
 'deck': (['hull', 'cannons', 'helm', 'barrel', 'man'], (24, 36, 42), (0, 2.5, 2), (1500, 1100), None, 37),
 'p_helm': (['helm'], (7, 10.5, 21), (0, 5.9, 11.3), (700, 600), None, 56),
 'p_cannon': (['cannon1'], (13, 10, 14), (4.7, 4.9, 5), (700, 600), None, 62),
 'p_main': (['main'], (26, 22, -42), (0, 17.5, -2.5), (700, 600), None, 62),
 'p_hull': (['hull'], (40, 22, -50), (0, 8, -3), (700, 600), None, 50),
 'p_barrel': (['barrel'], (11, 10, -20), (3.5, 5.1, -10), (700, 600), None, 85),
})
top('top', ('hull', 'cannons', 'helm', 'barrel'), -2.2, 46, (1500, 560))
