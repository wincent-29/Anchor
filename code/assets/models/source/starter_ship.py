# Model final StarterShip sebagai kit: Hull, Helm (Base + Wheel), Cannon (Base + Barrel), Sail, Barrel. Ukuran dari starter_ship_shape.py.
#   blender --background --python starter_ship.py -- <folder .blend/.glb> <folder kerja berisi tex2/>
#   tex2/ = DockWood, DockTrim, Rock, Grass, Sand, ShipTrim, ShipWood (_Color, _Normal, _Roughness .png)
# Koordinat tiap komponen: Hull relatif Part "Hull" (laut y=-1.8). Helm, Cannon, Sail relatif titik slotnya (SLOT); laras meriam ke -z.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
from common import *
from starter_ship_shape import *
MATS['ShipTrim'] = mat('ShipTrim', 0); MATS['Wood'] = mat('ShipWood', 0)
seam = lambda u, v, band: (u / 16, 1 - (band + min(max(v, .004), .996)) / 8)   # uv papan sampai ke celahnya
ST_IRON, SAIL_A, SAIL_B, GLASS = 0, 1, 2, 3
SLOT = dict(Helm=(0, DECK, HELM), Cannon=(3.85, DECK, CZ), Sail=(0, DECK, MAST), Barrel=(BARREL[0], DECK, BARREL[1]), Figurehead=(0, 5.2, -22.9))
Y_SEA = -1.8; CUT = DECK + .55; LO, HI = CZ - GAP, CZ + GAP   # bukaan meriam

# ---------- bentuk lambung
def wprof(t):
    for (a, b), (c, d) in zip(PROF, PROF[1:]):
        if t <= d + 1e-9: return a + (c - a) * (t - b) / (d - b)
    return PROF[-1][0]
def frac(z, y): return (y - keel(z)) / (sheer(z) - keel(z))
def sx(z, t, inset=0): return max(half(z) * wprof(t) - inset, 0)
def pt(z, t, s, inset=0): return V((s * sx(z, t, inset), keel(z) + (sheer(z) - keel(z)) * t, z))
Z = sorted({-22, -21.9, -21.6, -21, -20.2, -19.2, -18, -16.5, -15, -13.2, -11.4, -9.6, -7.8, -6, -4, -2, 0, 1.6, LO, HI, 8.5, 10.2, 12, 13.8, 15.4, 17})
TS = []
for (a, b), (c, d) in zip(PROF, PROF[1:]): TS += [b, (b + d) / 2]
TS += [1.]
opening = lambda a, b: a >= LO - .01 and b <= HI + .01

def sweep(k, path, W, H, band, g='Wood', ch=.09, side=None):   # balok menerus mengikuti garis, tanpa celah di belokan
    path = [V(p) for p in path]; rings = []; L = 0; x, y = W / 2, H / 2
    P = [(-x + ch, -y), (x - ch, -y), (x, -y + ch), (x, y - ch), (x - ch, y), (-x + ch, y), (-x, y - ch), (-x, -y + ch)]
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        w = V(side) if side else t.cross(V((0, 1, 0))).normalized(); u = w.cross(t).normalized()
        if not side and u.y < 0: u = -u
        if i: L += (p - path[i - 1]).length
        rings.append((p, [p + w * a + u * b for a, b in P], L))
    for (c0, A, u0), (c1, B, u1) in zip(rings, rings[1:]):
        for i in range(8):
            j = (i + 1) % 8; big = (A[i] - A[j]).length > ch * 1.6; a, b = (.06, .94) if big else (.02, .06)
            k.face(g, [A[i], A[j], B[j], B[i]], [k.uv(g, u0, a, band), k.uv(g, u0, b, band), k.uv(g, u1, b, band), k.uv(g, u1, a, band)], (A[i] + A[j]) / 2 - c0)
    for q, (c, A, u) in ((0, rings[0]), (-1, rings[-1])):
        d = path[0] - path[1] if q == 0 else path[-1] - path[-2]
        k.face(g, A, [k.uv(g, p[0] * .4, .5 + p[1] / max(W, H) * .8, band) for p in P], d)
def turned(k, fn, M, c):   # jalankan fn (lathe berporos y) lalu putar & pindahkan
    n = {g: len(f) for g, f in k.f.items()}; fn()
    for g, f in k.f.items(): f[n[g]:] = [([M @ V(p) + V(c) for p in pts], uv, s) for pts, uv, s in f[n[g]:]]
RX = Matrix.Rotation(-math.pi / 2, 3, 'X')   # +y -> -z

def build_hull():
    k = K('Hull', 11); W = 'Wood'
    for s in (-1, 1):
        bands = [(0, 2, 1)[j % 3] for j in range(len(TS))]
        for a, b in zip(Z, Z[1:]):
            top = [frac(z, CUT) if opening(a, b) else 1. for z in (a, b)]
            for j, (t0, t1) in enumerate(zip(TS, TS[1:])):
                q = [min(t0, top[0]), min(t0, top[1]), min(t1, top[1]), min(t1, top[0])]
                if q[3] - q[0] < 1e-4 and q[2] - q[1] < 1e-4: continue
                vv = lambda t: (t - t0) / (t1 - t0); band = 7 if t1 <= .29 else bands[j]   # papan bawah air lebih gelap
                P = [pt(a, q[0], s), pt(b, q[1], s), pt(b, q[2], s), pt(a, q[3], s)]; c = V((0, DECK, (a + b) / 2)); o = sum(P, V((0, 0, 0))) / 4 - c; o.z = 0
                k.face(W, P, [seam(z + j * 3.7, vv(t), band) for z, t in zip((a, b, b, a), q)], o if o.length > .05 else V((s, 0, 0)), True)
            # dinding dalam pagar
            t0 = [frac(z, DECK - .1) for z in (a, b)]; ym = [[CUT if opening(a, b) else DECK + (sheer(z) - DECK) * f for f in ((1,) if opening(a, b) else (.5, 1.))] for z in (a, b)]
            lo = [DECK - .1] * 2
            for r in range(len(ym[0])):
                hi = [ym[0][r], ym[1][r]]; P = [pt(a, frac(a, lo[0]), s, .5), pt(b, frac(b, lo[1]), s, .5), pt(b, frac(b, hi[1]), s, .5), pt(a, frac(a, hi[0]), s, .5)]
                k.face(W, P, [seam(z + r * 5, v, (2, 0)[r]) for z, v in ((a, 0), (b, 0), (b, 1), (a, 1))], V((-s, 0, 0)), True); lo = hi
        # tutup pagar (terpotong di bukaan), ambang & tiang bukaan, lis lambung
        rail = lambda zs: [V((s * sx(z, 1, .22), sheer(z) + .12, z)) for z in zs]
        sweep(k, rail([z for z in Z if -21.6 <= z <= LO]), 1.0, .42, 5); sweep(k, rail([z for z in Z if z >= HI]), 1.0, .42, 5)
        sill = lambda z: V((s * (sx(z, frac(z, CUT)) - .25), CUT + .06, z)); k.beam(sill(LO), sill(HI), 1.0, .3, 6)
        for z in (LO, HI): x = s * (sx(z, 1) - .24); k.beam((x, DECK - .1, z), (x, sheer(z) + .42, z), .85, .8, 6, w=(0, 0, 1))
        sweep(k, [pt(z, .73, s, -.1) for z in Z if z >= -21.6], .4, .6, 6)
        for z in (-17, -13.5, -10, -6.5, -2.5, .6, 9.3, 13.2): x = s * (sx(z, .9) - .62); k.beam((x, DECK - .05, z), (x, sheer(z), z), .5, .45, 5, w=(0, 0, 1))
    # buritan rata: papan melintang, luar & dalam
    for j, (t0, t1) in enumerate(zip(TS, TS[1:])):
        for inner in (0, 1):
            z = 17 - .5 * inner; u0 = max(t0, frac(17, DECK - .1)) if inner else t0
            if u0 >= t1: continue
            P = [pt(17, u0, -1), pt(17, u0, 1), pt(17, t1, 1), pt(17, t1, -1)]
            for p in P: p.z = z + .12 * (1 - inner)
            k.face(W, P, [seam(p.x + j * 5, v, 7 if t1 <= .29 and not inner else (0, 2, 1)[j % 3]) for p, v in zip(P, (0, 0, 1, 1))], V((0, 0, -1 if inner else 1)))
    sweep(k, [(-sx(17, 1) - .2, sheer(17) + .14, 16.95), (0, sheer(17) + .14, 16.95), (sx(17, 1) + .2, sheer(17) + .14, 16.95)], 1.05, .46, 5)
    for s in (-1, 1): sweep(k, [pt(17, t, s, .12) + V((0, 0, .2)) for t in TS[1:]], .5, .4, 6, side=(0, 0, 1))
    # dek: papan lurus memanjang yang mengikuti bentuk lambung
    wd = lambda z: sx(z, frac(z, DECK), .25); ZF = [-21.8 + i * .4 for i in range(45)]
    def edge(x, a, b):   # z tempat lebar dek = x di antara a (sempit) dan b (lebar)
        if wd(a) >= x: return a
        for _ in range(40): m = (a + b) / 2; a, b = (m, b) if wd(m) < x else (a, m)
        return b
    n = 8; mx = max(wd(z) for z in Z); w = 2 * mx / n
    for i in range(n):
        x0, x1 = -mx + w * i, -mx + w * (i + 1); i0, i1 = sorted((abs(x0), abs(x1))); s = 1 if x0 + x1 > 0 else -1; N = 6
        xs = [i0 + (i1 - i0) * q / N * .999 for q in range(N + 1)]; front = [(s * x, edge(x, -21.9, -4)) for x in xs]; back = [(s * x, edge(x, 17, -4)) for x in xs]
        cut = k.r.uniform(-9, -2) if i % 2 else k.r.uniform(2, 9); bd = (3, 4) if i % 4 < 2 else (4, 3)
        for poly, b in ((front + [(s * i1, min(cut, back[-1][1])), (s * i0, cut)], bd[0]), ([(s * i0, cut), (s * i1, min(cut, back[-1][1]))] + back[::-1], bd[1])):
            P = [V((x, DECK, z)) for x, z in poly]; k.face(W, P, [seam(p.z + i * 2.3, (p.x - x0) / w, b) for p in P], V((0, 1, 0)))
    # linggi haluan + lunas
    sweep(k, [(0, sheer(-22) + 1.35, -22.35), (0, 5.5, -22.3), (0, 2.6, -22.2), (0, .8, -21.9)] + [(0, keel(z) - .2, z) for z in (-20.6, -19.2, -17.6, -16, -14, -12)] + [(0, -5.2, 17.3)], 1.0, 1.15, 5, side=(1, 0, 0))
    # daun kemudi + engsel
    for j, (z, b) in enumerate(((17.95, 5), (18.75, 6))): k.beam((0, -5 + j * .5, z), (0, 4.6 - j * 1.6, z), .55, .8, b, w=(1, 0, 0))
    for y in (-3.2, .2, 2.6): k.box((0, y, 18.1), (0, 0, 1), (1, 0, 0), 2., .85, .4, ST_IRON, 'ShipTrim', ch=.05)
    # papan nama + lentera
    k.box((0, 5.3, 17.35), (1, 0, 0), (0, 1, 0), 5.2, 1.3, .3, 3, ch=.06)
    k.beam((3.5, 6.7, 17.1), (3.5, 6.7, 18.0), .2, .2, ST_IRON, 'ShipTrim'); cage(k, 3.5, 5.75, 17.95, .62)
    k.box((3.5, 5.75, 17.95), (0, 1, 0), (1, 0, 0), .7, .5, .5, GLASS, 'ShipTrim', ch=.04)
    # tangga tali starboard
    zl = (-7.3, -5.1); ox = lambda z, y: sx(z, min(max(frac(z, y), 0), 1)) + .42
    for z in zl: k.rope([(sx(z, 1) - .1, sheer(z) + .42, z)] + [(ox(z, y), y, z) for y in (5.6, 4, 2, 0, -1.6, -3)], .12, 5)
    for y in (5, 3.7, 2.4, 1.1, -.2, -1.5, -2.8): m = -6.2; k.beam((ox(m, y), y, zl[0] - .25), (ox(m, y), y, zl[1] + .25), .3, .24, 1)
    # tiang
    k.lathe((0, 0, MAST), [(.8, DECK - .2), (.72, 12), (.55, 27.4), (.42, 27.7), (0, 27.7)], 10, 3, W, True, True)
    k.lathe((0, 0, MAST), [(1.3, DECK), (1.3, DECK + .55), (1.1, DECK + .8), (.8, DECK + .8)], 10, 5, W, False, True)
    for y, r in ((11.6, .74), (23.6, .61)): k.lathe((0, y, MAST), [(r, 0), (r + .13, .03), (r + .13, .5), (r, .53)], 10, ST_IRON, 'ShipTrim')
    k.done()

def build_helm():
    k = K('HelmBase', 3)
    k.box((0, .2, .1), (0, 0, 1), (1, 0, 0), 2., 2., .4, 5)
    for s in (-1, 1): k.beam((s * .52, .3, .1), (s * .52, 3.5, .1), .9, .34, 6, w=(0, 0, 1))
    k.box((0, 2.2, .1), (1, 0, 0), (0, 0, 1), .8, .6, .35, 5, ch=.04); k.done()
    k = K('HelmWheel', 4); c = V((0, 3.1, 1.0)); M = Matrix.Rotation(math.pi / 2, 3, 'X')
    turned(k, lambda: k.lathe((0, 0, 0), [(0, -1.35), (.2, -1.35), (.2, -.28), (.46, -.28), (.46, .2), (.3, .3), (0, .3)], 10, 5, 'Wood', False), M, c)
    n = 16; R = (1.2, 1.6)
    for i in range(n):
        a, b = [2 * math.pi * q / n for q in (i, i + 1)]; p = lambda r, t, z: c + V((r * math.cos(t), r * math.sin(t), z)); m = V((math.cos((a + b) / 2), math.sin((a + b) / 2), 0)); L = 2 * math.pi * 1.4 / n
        for r0, z0, r1, z1, o in ((R[0], .17, R[1], .17, V((0, 0, 1))), (R[0], -.17, R[1], -.17, V((0, 0, -1))), (R[1], -.17, R[1], .17, m), (R[0], -.17, R[0], .17, -m)):
            k.face('Wood', [p(r0, a, z0), p(r0, b, z0), p(r1, b, z1), p(r1, a, z1)], [k.uv('Wood', i * L, .1, 3), k.uv('Wood', i * L + L, .1, 3), k.uv('Wood', i * L + L, .7, 3), k.uv('Wood', i * L, .7, 3)], o)
    for i in range(8):
        t = math.pi * i / 4 + math.pi / 8; d = V((math.cos(t), math.sin(t), 0)); k.beam(c + d * .35, c + d * 2.15, .2, .2, 1, w=(0, 0, 1)); k.beam(c + d * 1.68, c + d * 2.2, .3, .3, 5, w=(0, 0, 1))
    k.done()

def build_cannon():   # titik asal = tengah kereta di lantai, laras ke -z
    k = K('CannonBase', 5)
    for s in (-1, 1):
        k.box((s * .72, .85, 0), (0, 0, 1), (0, 1, 0), 2.7, .75, .42, 0, ch=.05); k.box((s * .72, 1.45, -.35), (0, 0, 1), (0, 1, 0), 1.9, .5, .42, 1, ch=.05)
        for z in (-.95, .95): turned(k, lambda: k.lathe((0, 0, 0), [(0, -.2), (.45, -.2), (.45, .2), (0, .2)], 12, 5, 'Wood', False), Matrix.Rotation(math.pi / 2, 3, 'Z'), (s * 1.12, .45, z))
    for z in (-.95, .95): k.beam((-1.1, .45, z), (1.1, .45, z), .28, .28, 6)
    k.box((0, .75, .3), (1, 0, 0), (0, 0, 1), 1.1, 1.8, .25, 2, ch=.03); k.done()
    k = K('CannonBarrel', 6); g = 'ShipTrim'
    prof = [(0, 0), (.2, .03), (.24, .22), (.14, .36), (.3, .44), (.7, .58), (.7, .72), (.64, .76), (.6, 2.1), (.7, 2.15), (.7, 2.4), (.56, 2.45), (.45, 4.15), (.6, 4.25), (.62, 4.6), (.54, 4.75), (.33, 4.75), (.33, 4.1), (0, 4.1)]
    turned(k, lambda: k.lathe((0, 0, 0), prof, 14, ST_IRON, g), RX, (0, 1.85, 1.45))
    turned(k, lambda: k.lathe((0, 0, 0), [(0, -1), (.2, -1), (.2, 1), (0, 1)], 8, ST_IRON, g), Matrix.Rotation(math.pi / 2, 3, 'Z'), (0, 1.75, -.35)); k.done()

def build_sail():   # titik asal = kaki tiang di dek
    k = K('Sail', 8); Y = -DECK; yz = -.95
    def rod(p, q, r0, r1, b):
        p, q = V(p), V(q); d = q - p; turned(k, lambda: k.lathe((0, 0, 0), [(0, 0), (r0, 0), (r1, d.length / 2), (r0, d.length), (0, d.length)], 8, b, 'Wood', True, True), V((0, 1, 0)).rotation_difference(d).to_matrix(), p)
    rod((-8.7, 25 + Y, yz), (8.7, 25 + Y, yz), .26, .42, 6)
    nx, rows = 12, 6; nyr = 2
    def S(u, v): return V((u * (7.8 + .7 * v), 24.7 + Y - 13.2 * v + (1 - u * u) * v ** 3, yz - .25 - 2.2 * (1 - u * u) * math.sin(math.pi * min(v * .8 + .08, 1))))
    def SN(u, v):   # normal per titik, supaya kotak-kotak kain menyatu halus
        e = .01; n = (S(u + e, v) - S(u - e, v)).cross(S(u, v + e) - S(u, v - e)).normalized(); return n if n.z < 0 else -n
    for r in range(rows):
        for q in range(nyr):
            v0, v1 = [(r + (q + e) / nyr) / rows for e in (0, 1)]; w0, w1 = [.03 + .94 * (q + e) / nyr for e in (0, 1)]
            for i in range(nx):
                a, b = [2 * e / nx - 1 for e in (i, i + 1)]; C = ((a, v0), (b, v0), (b, v1), (a, v1)); P = [S(*c) for c in C]; O = [SN(*c) * .05 for c in C]; band = SAIL_A + r % 2
                U = [k.uv('ShipTrim', u * 8 + r * 3, w, band) for u, w in ((a, w0), (b, w0), (b, w1), (a, w1))]; N_ = (P[1] - P[0]).cross(P[3] - P[0]).normalized(); N_ = N_ if N_.z < 0 else -N_
                k.face('ShipTrim', [p + o for p, o in zip(P, O)], U, N_, True); k.face('ShipTrim', [p - o for p, o in zip(P, O)], U, -N_, True)
    edge_ = [S(-1, i / 8) for i in range(9)] + [S(i / 6 - 1, 1) for i in range(1, 13)] + [S(1, 1 - i / 8) for i in range(1, 9)]; k.rope(edge_, .1, 5)   # tali tepi layar
    for i in range(9): x = -7.4 + i * 1.85; k.box((x, 24.95 + Y, yz), (0, 1, 0), (1, 0, 0), .95, .16, .98, ROPE, 'Metal', ch=.02)   # ikatan layar ke palang
    for s in (-1, 1):
        k.rope([(s * 8.3, 25.3 + Y, yz), (s * .35, 27.3 + Y, -.1)], .09, 5); c = S(s, 1); k.rope([c, (s * (sx(1.5, 1) - .2), sheer(1.5) + .3 + Y, 1.5 - MAST)], .09, 5)
    k.done()

def build_barrel():   # titik asal = tengah tong
    k = K('Barrel', 1); barrel(k, (0, 0, 0), False); k.done()

build_hull(); build_helm(); build_cannon(); build_sail(); build_barrel()
export('StarterShipKit')
json.dump(SLOT, open(f'{common.SCR}/StarterShip_slots.json', 'w'))

# ---------- rakitan untuk pratinjau (tidak ikut diekspor)
src = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
def place(prefix, at, ry=0):
    for n, o in src.items():
        if n.startswith(prefix):
            d = bpy.data.objects.new('view', o.data); d.matrix_world = Matrix.Translation((at[0], -at[2], at[1])) @ Matrix.Rotation(ry, 4, 'Z'); bpy.context.scene.collection.objects.link(d)
place('Helm', SLOT['Helm']); place('Sail', SLOT['Sail'])
for s in (-1, 1): place('Cannon', (s * 3.85, DECK, CZ), -s * math.pi / 2)
for n, o in src.items(): o.hide_render = not n.startswith('Hull')
place('Barrel', (BARREL[0], DECK + 1.8, BARREL[1])); b = K('PreviewMan', 1)
for x, z in ((-2.6, 14.2), (-.5, -7)):   # pemain 5 stud sebagai skala
    for d in (-.5, .5): b.box((x + d, DECK + 1, z), (0, 1, 0), (1, 0, 0), 2, .95, .95, GLASS, 'ShipTrim')
    b.box((x, DECK + 3, z), (0, 1, 0), (1, 0, 0), 2, 2, 1, SAIL_A, 'ShipTrim'); b.box((x, DECK + 4.6, z), (0, 1, 0), (1, 0, 0), 1.1, 1.1, 1.1, GLASS, 'ShipTrim')
    for d in (-1.5, 1.5): b.box((x + d, DECK + 3, z), (0, 1, 0), (1, 0, 0), 2, .95, .95, GLASS, 'ShipTrim')
b.done()
shots('final', [((46, 25, -52), (0, 8.5, -3), 34), ((-40, 22, 50), (0, 8.5, -2), 34), ((15, 24, 33), (0, 4, 0), 30), ((9, 9, 12), (4.2, 4.6, 5), 40), ((5, 9, 19), (0, 6, 11.5), 42), ((70, 10, -3), (0, 10.5, -3), 42)], Y_SEA, (1400, 1000), (-.75, .6, 0))
