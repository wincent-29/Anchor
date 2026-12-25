import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drowned_kit import *
# Drowned (d1): kelasi tenggelam. Bentuk awal dari drowned_sketch.py (sketsa disetujui user). Senjata: SmallAnchor, WoodHarpoon.
# Kain = cloth(): satu lembar berkolom, garis baju memakai lembar yang sama (bukan pita tempelan), lubang & tepi robek menipis ke dalam. Rumput laut = blade(): helai berpunggung, runcing.
U, H, T = 'UpperTorso', 'Head', 'LowerTorso'; TAU = 2 * math.pi; SIDE = dict(R='Right', L='Left')
sgn = lambda v, e: math.copysign(abs(v) ** e, v)
def noise(i, seed=0): return (math.sin(i * 12.9898 + seed * 78.233) * 43758.5453) % 1   # acak tetap 0..1
def lerp(rows, y):   # rows menurun menurut y -> nilai kolom lain di tinggi y
    y = min(max(y, rows[-1][0]), rows[0][0])
    for a, b in zip(rows, rows[1:]):
        if y >= b[0]: k = (a[0] - y) / (a[0] - b[0]); return [p + (q - p) * k for p, q in zip(a[1:], b[1:])]

def cloth(f, part, pos, N, bands, holes=()):
    """pos(i, j, q) = titik kolom i baris j (q 0 luar, 1 dalam); bands = (baris awal, akhir, bahan, dua sisi?); holes = (kolom, baris, setengah lebar, setengah tinggi) dalam sel."""
    gone = {((c + a) % N, r + b) for c, r, w, h in holes for a in range(-w, w) for b in range(-h, h)}; top, end = bands[0][0], bands[-1][1]
    pull = {((c + a * w) % N, r + b * h): (c, r) for c, r, w, h in holes for a in (-1, 1) for b in (-1, 1)}
    def at(i, j, q):
        p = V(pos(i, j, q)); k = pull.get((i, j))
        return p if not k else p + (V(pos(k[0] % N, k[1], q)) - p) * (.40 + .15 * noise(i + j))
    for j0, j1, m, two in bands:
        vs, ix, fs = [], {}, []
        def v(i, j, q):
            c = (i % N, j, q)
            if c not in ix: ix[c] = len(vs); vs.append(at(*c))
            return ix[c]
        for j in range(j0, j1):
            for i in range(N):
                if (i, j) in gone: continue
                fs.append((v(i, j, 0), v(i + 1, j, 0), v(i + 1, j + 1, 0), v(i, j + 1, 0)))
                if two: fs.append((v(i, j, 1), v(i, j + 1, 1), v(i + 1, j + 1, 1), v(i + 1, j, 1)))
                for a, b, c in (((i, j), (i + 1, j), (i, j - 1)), ((i, j + 1), (i + 1, j + 1), (i, j + 1)), ((i, j), (i, j + 1), ((i - 1) % N, j)), ((i + 1, j), (i + 1, j + 1), ((i + 1) % N, j))):
                    if c in gone or c[1] < top or c[1] >= end: fs.append((v(*a, 0), v(*b, 0), v(*b, 1), v(*a, 1)))
        f.mesh(vs, fs, m, part)

def blade(f, pts, nrm, w, m, seed=0, up=.045, root=.55):   # helai rumput laut: penampang segitiga berpunggung, tepi berombak, ujung runcing
    n = len(pts) - 1; R = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, n)] - pts[max(i - 1, 0)]).normalized(); x = d.cross(nrm[i]).normalized(); t = i / n; q = w / 2 * min(1, root + 2.2 * t) * (1 - t ** 3 * .92)
        l, r = q * (.82 + .36 * noise(i, seed)), q * (.82 + .36 * noise(i, seed + 5)); R.append([p - x * l, p + nrm[i] * up * (1 - .7 * t), p + x * r])
    f.rings(R, m, 'deco')

def push(f, q, n, gap):   # keluarkan titik q ke arah n sampai di luar badan
    far = 0
    for part in (U, T):
        if part not in f.tree: f.polar(part, 0, 3.4 if part == U else 2.5)
        hit = f.tree[part].ray_cast(f.P(q + n * 3), -n)[0]
        if hit: far = max(far, (f.world(hit) - q).dot(n) + gap)
    return q + n * far if far < 1.3 else q

def drop(f, h, L, w, m, seed=0, n=6):   # helai menggantung lurus ke bawah dari titik h
    p, k = h; k = V((k.x, 0, k.z)).normalized(); x = V((-k.z, 0, k.x)); P = [push(f, p + x * (.05 * math.sin(i * 1.3 + seed) * i / n + .03 * math.sin(i * 2.1)) + k * .05 * min(i, 1) + V((0, -L * i / n, 0)), k, .05) for i in range(n + 1)]
    f.only(U); blade(f, P, [k] * (n + 1), w, m, seed); f.only(None)

TILT, BACK = Fig(RIG_H, 0, LEAN['d1']), Fig(RIG_H, 0, -LEAN['d1'])
def clear(f, q, k): o = BACK.bend(TILT.bend(q, H), U); return q + k * max((push(f, o - V((0, dy, 0)), k, .09) - o).dot(k) for dy in (0, .12, .24))   # titik milik kepala, dijauhkan dari dada pada pose membungkuk
def lock(f, deg, y0, y1, w, m, seed=0, off=.05, n=6):   # rambut: menyusuri kepala, lalu jatuh di luar leher & punggung
    a = math.radians(deg); k = V((math.cos(a), 0, math.sin(a))); x = V((-k.z, 0, k.x)); P, N = [], []; c = None
    for i in range(n + 1):
        y = y0 + (y1 - y0) * i / n; h = f.polar('skull', deg, y) if y > 4.60 else None
        if h: c = h[0] + h[1] * (off if i else .0); nn = V((h[1].x, h[1].y * .5, h[1].z)).normalized()
        else: c = c + V((0, (y1 - y0) / n, 0)) - k * .03; nn = k
        q = c + x * .035 * math.sin(i * 1.15 + seed * 1.7) * min(1, i / 2); P.append(clear(f, q, V((k.x * .3, 0, k.z)).normalized()) if y < 4.7 and k.z > .6 else q); N.append(nn)
    f.only(H); blade(f, P, N, w, m, seed, .055, .8); f.only(None)

def cord(f, pts, r, m, part, nrm, turns, n=4):   # tali dua untai terpilin
    for s in (0, math.pi): f.tube([V(p) + V(k) * r * .8 * math.cos(s + TAU * turns * i / (len(pts) - 1)) + V((0, 1, 0)) * r * .8 * math.sin(s + TAU * turns * i / (len(pts) - 1)) for i, (p, k) in enumerate(zip(pts, nrm))], r, m, part, n)

def shirt(f):
    rows = [(4.22, .08, .64, .40), (4.0, .06, .92, .50), (3.65, 0, .88, .56), (3.2, -.10, .80, .64), (2.85, -.10, .78, .63), (2.5, -.10, .77, .62)]
    Y = [4.20, 4.06, 3.875, 3.765, 3.67, 3.575, 3.465, 3.37, 3.275, 3.165, 3.05]; N = 28; tear = {2: .16, 6: .10, 9: .21, 14: .14, 19: .20, 22: .08, 25: .14}
    def pos(i, j, q):
        t = TAU * i / N; hemy = 2.77 + .05 * noise(i, 3) + tear.get(i, 0) + .07 * max(0, -math.sin(t)); y = hemy if j == 12 else (Y[10] + hemy) / 2 if j == 11 else Y[j] + (.012 * math.sin(3 * t + j) if 0 < j < 10 else 0)
        if j == 0: y -= .10 * max(0, -math.sin(t)) ** 3 + .03 * noise(i, 9)
        low = max(0, (3.5 - y) / .7); cz, a, b = lerp(rows, y); o = .052 + low * (.028 * math.sin(5 * t + 1) + .016 * math.sin(9 * t)) + .012 * math.sin(4 * t + 5 * y) + .03 * low - (.045 if q else 0)
        if q and j < 10: o = -.02
        return ((a + o) * sgn(math.cos(t), .75), y, cz + (b + o) * sgn(math.sin(t), .75))
    cloth(f, U, pos, N, [(0, 2, 'shirt', 0), (2, 3, 'coat', 0), (3, 5, 'shirt', 0), (5, 6, 'coat', 0), (6, 8, 'shirt', 0), (8, 9, 'coat', 0), (9, 12, 'shirt', 1)], [(24, 7, 1, 1), (18, 8, 1, 1), (10, 8, 1, 1)])

def trousers(f):
    N, M = 18, 14
    def hip(i, j): t = TAU * i / N; y, a, b = [(2.66, .715, .545), (2.52, .76, .54), (2.36, .80, .50), (2.18, .79, .46), (2.02, .62, .37), (1.95, .35, .20)][j]; o = .012 * math.sin(5 * t + j); return ((a + o) * sgn(math.cos(t), .8), y, -.02 * (y > 2.4) + (b + o) * sgn(math.sin(t), .8))
    f.rings([[hip(i, j) for i in range(N)] for j in range(6)], 'cloth', T)
    for S, x in (('Right', 1), ('Left', -1)):
        X = x * HX['d1']; tear = {2: .22, 6: .12, 9: .27, 12: .08} if x > 0 else {1: .10, 4: .25, 8: .08, 11: .20}
        def thigh(i, j, q):
            t = TAU * i / M; y, r = [(2.34, .27), (2.16, .355), (1.92, .372), (1.70, .358), (1.52, .345), (1.36, .322), (1.22, .295)][j]; r += .014 * math.sin(3 * t + 7 * y + x) + .012 * (j == 4) * math.cos(t * 2 + j) - (.04 if q else 0)
            return (X + r * math.cos(t), y + .02 * math.sin(t * 2 + x) * (j > 4), r * math.sin(t))
        def shin(i, j, q):
            t = TAU * i / M; hy = .70 + .06 * noise(i, 4 + x) + tear.get(i, 0); y, r = [(1.38, .262), (1.27, .278), (1.16, .296), (1.05, .304), (max(.96, hy + .06), .306), (max((.96 + hy) / 2, hy + .03), .312), (hy, .325)][j]
            r += .010 * math.sin(4 * t + 6 * y) + (.016 * math.sin(5 * t + x) if j > 4 else 0) - (.035 if q else 0); return (X + r * math.cos(t), y, -.01 + r * math.sin(t))
        f.only(S + 'UpperLeg'); cloth(f, S[0] + 'leg', thigh, M, [(0, 6, 'cloth', 0)])
        if x > 0:   # tambalan layar di paha kanan
            A = [math.radians(d) for d in (232, 254, 276, 296)]; P = [(X + (r + .035) * math.cos(a), y - .04 * (i == 3 and y > 1.9), (r + .035) * math.sin(a)) for y, r in ((1.94, .372), (1.80, .366), (1.64, .354)) for i, a in enumerate(A)]; f.mesh(P, [(4 * j + i, 4 * j + i + 1, 4 * j + i + 5, 4 * j + i + 4) for j in (0, 1) for i in range(3)], 'sail', 'Rleg', .03)
        f.only(S + 'LowerLeg'); cloth(f, S[0] + 'leg', shin, M, [(0, 4, 'cloth', 0), (4, 6, 'cloth', 1)], [(11, 3, 1, 1)] if x < 0 else [])
        f.only(None)

def ropebelt(f):
    f.only(T); z = -.70; go = lambda t, y, g: ((.765 + g) * sgn(math.cos(t), .8), y, -.04 + (.605 + g) * sgn(math.sin(t), .8))
    L = [TAU * i / 34 - math.pi / 2 for i in range(35)]; cord(f, [go(t, 2.70 + .02 * math.cos(t), 0) for t in L], .046, 'rope', T, [(math.cos(t), 0, math.sin(t)) for t in L], 9, 4)
    f.tube([go(TAU * i / 24 - math.pi / 2, 2.575 - .025 * math.cos(TAU * i / 24), .0) for i in range(25)], .052, 'rope', T, 4)
    # simpul: dua lilitan bersilang + dua ujung menjuntai berurai
    f.tube([(-.13, 2.74, z + .03), (-.05, 2.70, z - .05), (.06, 2.58, z - .05), (.13, 2.53, z + .03)], .058, 'rope', T, 6); f.tube([(.12, 2.75, z + .03), (.05, 2.69, z - .10), (-.05, 2.59, z - .10), (-.12, 2.53, z + .03)], .056, 'rope', T, 6)
    for x, l in ((-.07, .44), (.08, .32)): f.tube([(x * .6, 2.60, z - .05), (x * 1.2, 2.50, z - .07), (x * 1.6, 2.50 - l * .5, z - .02), (x * 1.5, 2.50 - l + .07, z), (x * 1.5, 2.50 - l + .03, z), (x * 1.7, 2.50 - l - .09, z)], [.045, .045, .042, .042, .058, .03], 'rope', T, 5)
    f.only(None)

def cap(f):   # rambut di ubun-ubun: tepi bergerigi tak rata, bergelombang seperti helai yang tersisir
    N = 24; R = []
    for s in (0, .34, .68):
        r = []
        for i in range(N): a = 360 * i / N; lo = 5.16 + .13 * max(0, -math.sin(math.radians(a))) ** .5 - .07 * (i % 2) - .05 * noise(i, 2); h = f.polar('skull', a, lo + (5.41 - lo) * s); r.append(h[0] + V((h[1].x, max(h[1].y, 0), h[1].z)) * (.045 + .035 * (i % 2)) * (.6 if s == 0 else 1))
        R.append(r)
    c = sum(R[-1], V((0, 0, 0))) / N; top = V((0, 5.515, .05))
    for k, dy in ((.62, .75), (.22, 1)): R.append([V((c.x + (p.x - c.x) * k, p.y + (top.y - p.y) * dy, c.z + (p.z - c.z) * k)) for p in R[2]])
    R.insert(0, [p - V((p.x - c.x, 0, p.z - c.z)).normalized() * .10 for p in R[0]]); f.rings(R, 'kelp', H)

def sash(f):   # selempang rumput laut: melingkar penuh lewat bahu kiri & pinggul kanan
    f.polar(U, 0, 3.5); tree = f.tree[U]; P = []
    for d, y in ((300, 3.18), (285, 3.40), (270, 3.60), (254, 3.80), (240, 3.98)): P.append(f.polar(U, d, y))
    for i in range(5):   # naik lewat bahu kiri
        a = math.radians(48 + 21 * i); c = V((-.47 - .07 * math.sin(a), 3.80, .05)); o = V((0, math.sin(a), -math.cos(a))); h, m, _, _ = tree.ray_cast(f.P(c + o * 2), -o); P.append((f.world(h), m if m.dot(o) > 0 else -m))
    for d, y in ((126, 3.98), (112, 3.76), (96, 3.52), (78, 3.32), (58, 3.14), (36, 3.02), (12, 2.95), (346, 2.94), (324, 3.02)): P.append(f.polar(U, d, y))
    n = len(P); L, M, R = [], [], []; F = []
    for i, (p, k) in enumerate(P):
        x = (P[(i + 1) % n][0] - P[i - 1][0]).normalized().cross(k).normalized(); M.append(p + k * .10)
        for E, s in ((L, -1), (R, 1)): e = p + x * s * (.085 + .045 * noise(i, s + 3)); h = tree.ray_cast(f.P(e + k * .5), -k)[0]; E.append((f.world(h) if h and (f.world(h) - e).length < .3 else e) + k * .042)
    for a in range(n): b = (a + 1) % n; F += [(a, b, n + b, n + a), (n + a, n + b, 2 * n + b, 2 * n + a), (2 * n + a, 2 * n + b, b, a)]
    f.only(U); f.mesh(L + M + R, F, 'kelp', 'deco'); f.only(None)

def fin(f, J, n):   # sirip lengan: tiga duri + selaput cekung di antaranya
    _, el, wr, _ = J[n]; a = wr - el; b = V((0, 0, 1)); S = [(.02, .10, -.10), (.16, .47, -.02), (.42, .43, .23), (.66, .35, .51), (.95, .12, .93)]; f.only(SIDE[n] + 'LowerArm')
    B = [el + a * q + b * .10 for q, _, _ in S]; E = [el + a * u + b * (.12 + r) for _, r, u in S]; O = []
    for i in range(5): O += [E[i]] + ([(E[i] + E[i + 1]) / 2 * .62 + (B[i] + B[i + 1]) / 2 * .38] if i < 4 else [])
    f.mesh(O + B, [t for i in range(4) for t in ((2 * i, 2 * i + 1, 9 + i), (2 * i + 1, 9 + i + 1, 9 + i), (2 * i + 1, 2 * i + 2, 9 + i + 1))], 'skind', n + 'arm', .035)
    for i in (1, 2, 3): l = (E[i] - B[i]).length; f.lathe(B[i], E[i], [(0, .055), (l * .6, .038), (l + .05, .008)], 'skind', n + 'arm', 5)
    f.only(None)

def outfit(f, t):
    J = body(f, t, dict(R=(0, 0, -1), L=None))
    for n in 'RL': fin(f, J, n)
    f.parts['skull'] = [f.parts[H][0]]   # tengkorak saja, supaya rambut tidak menyusuri sirip telinga
    shirt(f); trousers(f); ropebelt(f); sash(f); cap(f)
    for i, (d, y1, w) in enumerate(((318, 4.72, .13), (333, 4.50, .16), (27, 4.56, .15), (43, 4.34, .18), (60, 3.92, .18), (77, 3.98, .20), (93, 3.76, .19), (110, 3.94, .19), (126, 4.02, .18), (142, 4.42, .18), (157, 4.60, .15), (210, 4.62, .15))): lock(f, d, 5.30, y1, w, ('kelp', 'kelpl', 'kelp', 'kelp', 'kelpl')[i % 5], i)
    for d, y, l, w, m, sd in ((306, 3.08, .72, .17, 'kelpl', 1), (322, 3.02, .48, .13, 'kelp', 4), (258, 3.76, .42, .12, 'kelpl', 2), (70, 3.24, .66, .15, 'kelpl', 3)): drop(f, f.polar(U, d, y), l, w, m, sd)
    for part, L in ((H, ((352, 4.72, .085), (345, 4.62, .055))), (U, ((205, 3.75, .11), (213, 3.86, .065))), (U, ((60, 3.85, .10), (69, 3.78, .06)))):   # teritip berkelompok
        for d, y, r in L: f.cone(f.polar(part, d, y), r, r * 1.05, 'barn')
    for o, r in (((-2.4, 4.10, -.5), .085), ((-2.4, 3.98, -.72), .055)): f.cone(f.ray('Larm', o, (-SX['d1'], o[1] - .04, 0)), r, r * 1.05, 'barn')

def wound(f, p, W, a0, a1, r, n, m='rope'):   # lilitan tali: satu batang bergelombang
    L = [(0, r * .8)]; h = (a1 - a0) / n
    for i in range(n): L += [(h * (i + .5), r), (h * (i + 1), r * .84)]
    f.lathe(p(a0), p(a1), L, m, W, 8)
def down(hold): return (SK.solve(dict(hold=hold, off=None))[1].to_3x3().inverted() @ V((0, -1, 0))).normalized()   # arah bawah dunia di ruang senjata

def melee(f):
    p, plate, ring, grip, anchor, crust, sect, spike, d, e, s, g, W = weapon_tools(f)
    # d1: jangkar sekoci, satu tangan
    f.rod(p(-.44), p(1.74), .062, 'rust', W, 8, .082); f.lathe(p(-.50), p(-.36), [(0, .05), (.03, .085), (.11, .085), (.14, .06)], 'rust', W, 6); ring(-.60, .15, .034, 'rust'); wound(f, p, W, -.27, .29, .092, 4)
    f.lathe(p(.47, 0, -.52), p(.47, 0, .52), [(0, .040), (.03, .055), (.40, .075), (.64, .075), (1.01, .055), (1.04, .040)], 'wood', W, 8)   # balok melintang + gelang
    for c in (-.36, .30): f.lathe(p(.47, 0, c), p(.47, 0, c + .06), [(0, .083), (.06, .083)], 'rust', W, 6)
    f.lathe(p(.37), p(.57), [(0, .075), (.03, .105), (.17, .105), (.20, .08)], 'rust', W, 6)
    L, C, end = 1.80, .70, math.radians(72); O8 = ((1, -.5), (1, .5), (.4, 1), (-.4, 1), (-1, .5), (-1, -.5), (-.4, -1), (.4, -1))
    for x in (1, -1):
        at = lambda a, r=C: (L - C + r * math.cos(a), x * r * math.sin(a)); R = []
        for i in range(6): a = end * i / 5; h, w = .088 - .045 * i / 5, .078 - .034 * i / 5; R.append([p(*at(a, C + h * u), w * v) for u, v in O8])   # lengan: persegi tumpul, menipis ke ujung
        R.append([p(*at(end + .13, C + .014 * u), .014 * v) for u, v in O8]); f.rings(R, 'rust', W)
        a0 = end - .20; b = V(at(a0, C - .062) + (0,)); t = V((-math.sin(a0), x * math.cos(a0), 0)); k = V((-math.cos(a0), -x * math.sin(a0), 0)); q = lambda u, w, h: p(*(b + t * u + k * h)[:2], w)   # telapak: sekop runcing di sisi dalam lengan, menghadap cincin
        O = [(.185, 0), (.10, .115), (-.06, .165), (-.17, .13), (-.20, 0), (-.17, -.13), (-.06, -.165), (.10, -.115)]; m = len(O)
        f.mesh([q(u, w, h) for h in (-.012, .018) for u, w in O] + [q(-.03, 0, .048), q(-.03, 0, -.03)], [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)] + [(m + i, m + (i + 1) % m, 2 * m) for i in range(m)] + [((i + 1) % m, i, 2 * m + 1) for i in range(m)], 'rust', W)
    f.lathe(p(L - .22), p(L + .20), [(0, .085), (.10, .125), (.26, .12), (.42, .02)], 'rust', W, 8)
    crust([(1.2, .07, 0, .065), (1.31, 0, .065, .05), (.82, 0, -.062, .055)])
    g0 = down('melee'); f.lathe(p(1.44), p(1.53), [(0, .088), (.02, .112), (.07, .112), (.09, .09)], 'kelp', W, 6)   # rumput laut tersangkut, menjuntai menurut arah bawah saat dipegang
    for o, l, m, sd in ((V((.10, -.03, 0)), .55, 'kelp', 1), (V((-.02, -.115, 0)), .38, 'kelpl', 2)): k = (o - g0 * o.dot(g0)).normalized(); blade(f, [p(1.485) + o * (.75 if i == 0 else 1.15) + g0 * l * i / 5 + k.cross(g0) * .025 * math.sin(i * 1.6 + sd) for i in range(6)], [k] * 6, .12, m, sd, .025)

def ranged(f):
    p, plate, ring, grip, anchor, crust, sect, spike, d, e, s, g, W = weapon_tools(f)
    f.lathe(p(-2.1), p(1.95), [(0, .045), (.03, .062), (1.2, .068), (2.6, .066), (4.05, .056)], 'wood', W, 8); wound(f, p, W, -.27, .29, .088, 5)
    f.lathe(p(1.62), p(2.86), [(0, .070), (.03, .084), (.10, .084), (.13, .074), (.42, .062), (.50, .040), (1.24, .034)], 'rust', W, 8); wound(f, p, W, 1.46, 1.63, .078, 2)   # soket besi + ikatan
    th = .042; vs = [p(3.22), p(2.62, .20), p(2.62, -.20), p(2.76, .035), p(2.76, -.035), p(2.80, 0, th), p(2.80, 0, -th), p(2.70, .16), p(2.70, -.16)]   # mata berkait, berpunggung
    f.mesh(vs, [q for c in (5, 6) for q in ((0, 7, c), (7, 1, c), (1, 3, c), (0, 8, c), (8, 2, c), (2, 4, c))] + [(3, 5, 4, 6)], 'rust', W)
    g0 = down('throw'); wound(f, p, W, -1.98, -1.80, .086, 2); k = g0.cross(d).normalized(); o = p(-1.89) + g0 * .07   # tali pangkal: menjuntai menurut arah bawah saat dilempar
    f.tube([o + g0 * a + d * b + k * c for a, b, c in ((-.02, 0, 0), (.10, .02, 0), (.28, .07, .02), (.47, .08, .05), (.64, .02, .05), (.80, -.05, .02), (.86, -.06, .02), (.92, -.06, .02), (1.02, -.07, .02))], [.032, .030, .030, .030, .030, .030, .055, .034, .045], 'rope', W, 6)

HOLDS['melee'] = dict(rh=(1.30, 2.45, -1.05), d=(.34, .86, -.42), lh=(-1.30, 2.12, -.42))
HOLDS['throw'] = THROW
run('d1', 5.0, outfit, dict(SmallAnchor=(melee, 'melee', None), WoodHarpoon=(ranged, 'throw', None)))
