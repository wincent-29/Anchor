import os, random, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drowned_kit import *
# Barnacled Drowned (d2): papan lambung & bahu teritip. Bentuk awal dari drowned_sketch.py (sketsa disetujui user). Senjata: BollardMaul, IronHarpoon.
U, H, T = 'UpperTorso', 'Head', 'LowerTorso'; TAU = 2 * math.pi

def barn(f, h, r, L=None, n=6, rn=random):   # teritip: kerucut berpelat, bibir tak rata, lubang gelap
    if not h: return
    p, u = V(h[0]), V(h[1]).normalized(); L = L or r * 1.2; x = u.cross(V((0, 0, 1)) if abs(u.z) < .9 else V((1, 0, 0))).normalized(); y = u.cross(x); o = rn.random() * 6; J = [rn.uniform(.86, 1.14) for _ in range(n)]
    ring = lambda d, k, w=1, up=0: [p + u * (d + up * (J[i] - 1)) + (x * math.cos(o + TAU * i / n) + y * math.sin(o + TAU * i / n)) * r * k * (1 + (J[i] - 1) * w) for i in range(n)]
    f.rings([ring(-.05, 1.0), ring(L * .55, .80), ring(L, .54, .6, r * .5)], 'barn', 'deco')
    c = ring(L + .014, .33, .5, r * .5); f.raw().mesh(c + [p + u * (L - .05)], [tuple(range(n))] + [(i, (i + 1) % n, n) for i in range(n)], 'dark', 'deco')
def cluster(f, part, L, rn):   # kelompok: satu besar + anak-anak kecil; L = (sudut, y, jari-jari)
    for d, y, r in L:
        for dd, dy, k in ((0, 0, 1), (r * 88, r * 1.0, .62), (-r * 84, -r * .9, .70), (r * 40, -r * 1.75, .48)): barn(f, f.polar(part, d + dd, y + dy), r * k, r * k * rn.uniform(.9, 1.3), 6 if k > .65 else 5, rn)
def out(f, a, y, off):   # titik di luar badan sejauh off, searah jari-jari
    h = f.polar(U, a, y); r = math.radians(a); d = f.bend((math.cos(r), 0, math.sin(r)), U) - f.bend((0, 0, 0), U); return h[0] + d * off
def upv(f): return f.bend((0, 1, 0), U) - f.bend((0, 0, 0), U)
def kelp(f, part, path, w, m, off=.045):   # helai menempel & berkelok mengikuti permukaan
    f.wrap(part, path, w, m, off, 2)

def strand(f, x, l, w, o, m, y=4.36):   # helai jenggot: berpangkal di dagu, menjuntai & sedikit berkelok, runcing
    p = f.bend((x, y + .03 * math.cos(x * 9), -.57 + .45 * x * x), 'Head'); a = V((x * .8, 0, -1)).normalized(); f.last = H
    f.ribbon([p + a * (o - .02 + .09 * math.sin(min(j, 3) * .55) if j else -.07) + V((0, .05 * (not j), 0)) + V((x * .10 * j / 5 + .035 * math.sin(j * 1.5 + x * 17), -l * j / 5, 0)) for j in range(6)], [a] * 6, w, m, .04)

def planks(f):   # papan lambung melengkung mengikuti badan; ujungnya patah tak rata
    P = ((219, 239, 'woodd', .075, (4.00, 3.93, 4.03, 3.88), (2.98, 2.88, 2.94, 2.84)), (240, 259, 'wood', .10, (4.06, 4.13, 4.02, 4.10), (2.70, 2.82, 2.74, 2.84)), (260, 281, 'woodd', .08, (3.96, 4.05, 3.90, 4.00), (2.84, 2.76, 2.86, 2.78)),
         (282, 301, 'wood', .105, (4.12, 4.02, 4.14, 4.08), (2.82, 2.70, 2.80, 2.68)), (302, 321, 'woodd', .078, (3.72, 3.92, 3.84, 4.00), (2.86, 2.95, 2.83, 3.00)))
    for a0, a1, m, off, top, bot in P:
        vs = []; R = 5
        for j in range(R + 1):
            for i in range(4): q = j / R; vs.append(out(f, a0 + (a1 - a0) * i / 3, bot[i] + (top[i] - bot[i]) * q, off))
        f.only(U); f.raw().mesh(vs, [(j * 4 + i, j * 4 + i + 1, j * 4 + i + 5, j * 4 + i + 4) for j in range(R) for i in range(3)], m, 'deco', .10); f.only(None)
    for a, y0, y1, w, off in ((251, 4.02, 3.80, 2.4, .158), (292, 2.78, 3.02, 2.6, .163), (231, 3.02, 3.26, 2.0, .133), (268, 3.52, 3.30, 1.6, .138)):   # retakan runcing
        Q = [out(f, a - w / 2, y0, off), out(f, a + w / 2, y0, off), out(f, a + w * .35, (y0 + y1) / 2, off), out(f, a + w * .2, y1, off), out(f, a - w * .3, (y0 + y1) / 2, off)]; f.raw().mesh(Q, [(0, 1, 2, 3, 4)], 'dark', 'deco', .02)
def straps(f):   # pita besi berpaku di atas papan, ujungnya menekuk ke badan dan disambung tali keliling punggung
    up = upv(f)
    for y in (3.14, 3.70):
        A = [204, 212, 217, 222] + list(range(230, 311, 8)) + [318, 323, 328, 336]; vs = []
        for a in A: o = .185 if 218 < a < 322 else .15 if 215 < a < 325 else .07 if 210 < a < 330 else .035; p = out(f, a, y, o); vs += [p - up * .075, p + up * .075]
        f.raw().mesh(vs, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(A) - 1)], 'iron', 'deco', .05)
        for a in (229, 249.5, 270.5, 291.5, 311.5): p = out(f, a, y, .20); q = out(f, a, y, .245); f.raw().lathe(p, q, [(0, .045), ((q - p).length, .026)], 'rust', 'deco', 6)
        for k, dy in ((0, .045), (1, -.045)): f.tube([out(f, (330 + 240 * i / 15) % 360, y + dy + .03 * math.sin(i * .8 + k * 2), .035) for i in range(16)], .044, 'rope', 'deco', 4)
        for a in (207, 333): p = out(f, a, y, .06); f.raw().lathe(p - up * .11, p + up * .11, [(0, .05), (.05, .085), (.17, .085), (.22, .05)], 'rope', 'deco', 6)   # simpul di ujung pita

def shoulder(f, J, rn):   # kerak kapur menempel di bahu, menipis sampai nol di tepinya, lalu teritip
    c = V((J['R'][0].x, 3.86, 0)); N, M = 12, 5; edge = [math.radians((104 if math.cos(TAU * i / N) > -.3 else 64) + (12, -10, 5, -14, 9, -4)[i % 6]) for i in range(N)]; hit = lambda u: f.ray('Rarm', c + u * 3, c)
    dirs = lambda th, a: V((math.sin(th) * math.cos(a), math.cos(th), math.sin(th) * math.sin(a))); R = []
    for j in range(M + 1):
        row = []
        for i in range(N):
            q = .06 + .94 * j / M; u = dirs(edge[i] * q, TAU * i / N); h = hit(u); t = .26 * (1 - q ** 3) + (.035 * math.sin(i * 2.3 + j * 1.9) if 0 < j < M else 0) - (.05 if j == M else 0); row.append(h[0] + u * t)
        R.append(row)
    f.mesh([p for r in R for p in r] + [c], [tuple(range(N))] + [(j * N + i, j * N + (i + 1) % N, j * N + N + (i + 1) % N, j * N + N + i) for j in range(M) for i in range(N)] + [(M * N + i, M * N + (i + 1) % N, M * N + N) for i in range(N)], 'woodd', 'pad')
    S = []   # sebaran acak tanpa tumpang tindih, yang besar dulu
    for r0, r1, m, gap in ((.165, .195, 6, .95), (.115, .15, 20, .84), (.07, .095, 21, .80)):
        t = 0; got = 0
        while got < m and t < 900:
            t += 1; y = rn.uniform(-.22, 1); a = rn.uniform(0, TAU); q = math.sqrt(1 - y * y); u = V((q * math.cos(a), y, q * math.sin(a))); r = rn.uniform(r0, r1)
            if (r > .12 and y < .05) or (u.x < -.45 and y < .52): continue
            h = f.ray('pad', c + u * 3, c)
            if not h or any((h[0] - p).length < (r + s) * gap for p, s in S): continue
            S.append((h[0], r)); got += 1; barn(f, (h[0], h[1] * .6 + u), r, r * rn.uniform(1.0, 1.6 if u.x > -.25 else 1.05), 7 if r > .165 else 6 if r > .12 else 5, rn)
    for a, y, r in ((300, 3.42, .07), (20, 3.40, .085), (80, 3.44, .07), (340, 3.30, .06), (50, 3.28, .055)):   # merambat turun ke lengan
        q = math.radians(a); o = V((c.x, y, 0)); barn(f, f.ray('Rarm', o + V((math.cos(q), 0, math.sin(q))) * 2, o), r, r * 1.1, 5, rn)

def skirt(f, a0, a1, y0, L, seed, n=16):   # kain layar berlipat: lipatan makin dalam ke bawah, tepi robek
    vs = []; C = (.0, .10, .34, .16, .02, .26, .44, .20, .06)
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n); z = (-1) ** i
        for q in (0, .35, .7, 1): y = y0 - (L - C[(i + seed) % 9] * L) * q; w = 1 + .10 * q ** .7 + z * (.012 + .040 * q); g = lambda v: math.copysign(abs(v) ** .85, v); vs.append((.80 * w * g(math.cos(a)), y, -.02 + .635 * w * g(math.sin(a))))
    f.mesh(vs, [(4 * i + j, 4 * i + j + 1, 4 * i + j + 5, 4 * i + j + 4) for i in range(n) for j in range(3)], 'sail', T, .045)
def waist(f):
    skirt(f, 197, 349, 2.66, 1.12, 0); skirt(f, 14, 171, 2.66, 1.10, 4)
    for k, y in enumerate((2.715, 2.625)): f.tube([((.835 + .01 * k) * math.copysign(abs(math.cos(t)) ** .85, math.cos(t)), y + .012 * math.sin(3 * t + k), -.03 + .675 * math.copysign(abs(math.sin(t)) ** .85, math.sin(t))) for t in [TAU * i / 16 for i in range(17)]], .052, 'rope', T, 5)
    x, z = -.50, -.66; f.lathe((x - .10, 2.70, z), (x + .10, 2.64, z), [(0, .06), (.05, .10), (.15, .10), (.21, .06)], 'rope', T, 7)   # simpul & ujung tali
    f.tube([(x - .04, 2.62, z - .06), (x - .08, 2.44, z - .13), (x - .07, 2.24, z - .12), (x - .10, 2.08, z - .13)], .040, 'rope', T, 5); f.tube([(x + .05, 2.62, z - .06), (x + .08, 2.48, z - .13), (x + .07, 2.34, z - .13)], .040, 'rope', T, 5)
def legcuff(f, J, n, seed):   # ujung celana: menyambung dari paha, melewati lutut, tepi robek
    _, kn, an = J[n + 'k']; N = 12; vs = []; C = (0, .10, .02, .17, .05, .13)
    for i in range(N):
        t = TAU * i / N
        for y, r in ((.20, .318), (.02, .338), (-.18, .352), (-.40 + C[(i + seed) % 6], .372)): r += .010 * (-1) ** i; vs.append(kn + V((r * math.cos(t), y, r * math.sin(t))))
    f.only({'R': 'Right', 'L': 'Left'}[n] + 'LowerLeg'); f.mesh(vs, [(4 * i + j, 4 * i + j + 1, 4 * ((i + 1) % N) + j + 1, 4 * ((i + 1) % N) + j) for i in range(N) for j in range(3)], 'cloth', n + 'leg', .04); f.only(None)
def fin(f, J, n, k):   # sirip lengan: duri + selaput yang melengkung di antaranya
    _, el, wr, _ = J[n]; a = wr - el; b = V((0, 0, 1)); S = [(.04, .02, .26), (.22, .16, .50), (.42, .24, .60), (.62, .20, .50), (.82, .10, .34)]; f.only({'R': 'Right', 'L': 'Left'}[n] + 'LowerArm')
    B = [el + a * q + b * r0 * k for q, r0, _ in S]; E = [el + a * (q - .10) + b * r1 * k for q, _, r1 in S]; vs = []
    for i in range(5):
        vs += [B[i], B[i] + (E[i] - B[i]) * .93]
        if i < 4: vs += [(B[i] + B[i + 1]) / 2, (E[i] + E[i + 1]) / 2 * .62 + (B[i] + B[i + 1]) / 2 * .38]
    f.mesh(vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(8)], 'skind', n + 'arm', .035)
    for p, q in zip(B, E): f.lathe(p, q, [(0, .042), ((q - p).length, .012)], 'skin', n + 'arm', 5)
    f.only(None)

def outfit(f, t):
    k = FAT[t]; J = body(f, t); rn = random.Random(7)
    for i, n in enumerate('RL'): fin(f, J, n, k); legcuff(f, J, n, i * 2)
    planks(f); straps(f); waist(f); shoulder(f, J, rn)
    cluster(f, H, [(38, 5.18, .13), (72, 5.00, .12), (110, 4.75, .10)], rn); barn(f, f.polar(H, 322, 5.20), .085, None, 6, rn); cluster(f, U, [(58, 4.02, .15), (98, 3.92, .13), (118, 3.44, .14), (66, 3.42, .12), (88, 2.98, .11)], rn)
    for x, l, w, o, m in ((-.27, .42, .19, .0, 'kelp'), (-.09, .60, .19, .0, 'kelp'), (.10, .66, .19, .0, 'kelp'), (.28, .46, .19, .0, 'kelp'),   # lapis dalam pendek, lapis luar helai panjang terpisah
        (-.41, .44, .11, .05, 'kelpl'), (-.31, .72, .13, .08, 'kelp'), (-.17, .90, .13, .10, 'kelpl'), (-.01, 1.08, .14, .11, 'kelp'), (.13, .84, .13, .10, 'kelpl'), (.27, .96, .13, .08, 'kelp'), (.40, .52, .11, .05, 'kelpl')): strand(f, x, l, w, o, m)
    hair(f, [(130, .55), (155, .7), (180, .6), (205, .45)])
    for d, l, w in ((62, .30, .17), (92, .42, .18), (112, .34, .16)): kelp(f, H, [(d, 5.36), (d + 4, 5.36 - l * .5), (d - 3, 5.36 - l)], w, 'kelp' if d % 4 else 'kelpl', .05)
    kelp(f, U, [(126, 3.90), (132, 3.75), (127, 3.45), (133, 3.15), (128, 2.82)], .20, 'kelp', .11); kelp(f, U, [(48, 3.80), (43, 3.55), (50, 3.25), (45, 2.95)], .18, 'kelpl', .11); kelp(f, U, [(146, 3.74), (151, 3.52), (145, 3.28)], .15, 'kelpl', .11)

def ridge(f, p, P, c, th, m):   # mata tombak: punggung di tengah, tepi tajam. P = (a, b) keliling, c = titik punggung
    n = len(P); f.mesh([p(a, b) for a, b in P] + [p(*c, th), p(*c, -th)], [(i, (i + 1) % n, n) for i in range(n)] + [((i + 1) % n, i, n + 1) for i in range(n)], m, 'wpn')
def coil(f, p, a0, a1, r, h, n, turns, m='rope'):   # lilitan tali: satu badan bergelombang
    d = (a1 - a0) / turns; f.lathe(p(a0), p(a1), [(0, r)] + [q for i in range(turns) for q in ((d * (i + .5), r + h), (d * (i + 1), r + (.012 if i < turns - 1 else 0)))], m, 'wpn', n)

def melee(f):
    p, plate, ring, grip, anchor, crust, sect, spike, d, e, s, g, W = weapon_tools(f); rn = random.Random(3); L = 2.15
    # d2: tiang tambat kapal bergagang; sumbu kepala searah mata (-y)
    f.lathe(p(-1.35), p(2.62), [(0, .085), (1.4, .092), (2.6, .085), (3.0, .10), (3.97, .10)], 'wood', W, 8); f.lathe(p(-1.47), p(-1.27), [(0, .10), (.03, .135), (.17, .135), (.20, .105)], 'iron', W, 8); coil(f, p, -1.15, .36, .090, .048, 7, 11)
    f.lathe(p(L, -.79), p(L, .79), [(0, .34), (.05, .42), (.13, .455), (.27, .455), (.36, .42), (.46, .335), (1.12, .335), (1.22, .42), (1.31, .455), (1.45, .455), (1.53, .42), (1.58, .34)], 'iron', W, 12)
    for b in (-.325, .115):   # lilitan tali tambat, tiga putaran
        f.lathe(p(L, b), p(L, b + .21), [(0, .33), (.035, .378), (.07, .345), (.105, .384), (.14, .345), (.175, .378), (.21, .33)], 'rope', W, 10)
    f.lathe(p(L - .43), p(L - .30), [(0, .125), (.13, .15)], 'iron', W, 8); f.lathe(p(L + .30), p(L + .42), [(0, .15), (.12, .125)], 'iron', W, 8)   # leher besi di kedua sisi lubang gagang
    for b, q, r in ((.60, 78, .12), (.68, 112, .075), (.50, 60, .07), (-.60, 100, .11), (-.52, 70, .07), (-.58, 262, .12), (-.68, 290, .07), (.58, 285, .10), (.62, 5, .12), (.66, 32, .07), (-.62, 350, .10)):
        t = math.radians(q); u = d * math.cos(t) + s * math.sin(t); barn(f, (p(L, b) + u * .44, u), r, r * 1.05, 6 if r > .1 else 5, rn)

def ranged(f):
    p, plate, ring, grip, anchor, crust, sect, spike, d, e, s, g, W = weapon_tools(f); rn = random.Random(5)
    f.lathe(p(-2.1), p(1.95), [(0, .058), (.15, .072), (2.0, .074), (4.05, .066)], 'wood', W, 7); f.lathe(p(1.60), p(3.0), [(0, .094), (.32, .090), (.42, .056), (1.4, .035)], 'iron', W, 7); coil(f, p, -.27, .29, .072, .026, 7, 5)
    ridge(f, p, [(3.42, 0), (2.62, .235), (2.80, .06), (2.80, -.06), (2.62, -.235)], (2.86, 0), .062, 'iron'); ridge(f, p, [(2.66, .02), (2.16, .20), (2.33, .05), (2.33, -.05), (2.16, -.20), (2.66, -.02)], (2.42, 0), .072, 'iron')
    coil(f, p, 1.36, 1.64, .070, .036, 7, 3); coil(f, p, -1.98, -1.56, .062, .040, 7, 4)
    f.tube([p(1.40, .02, .085), p(.95, .02, .092), p(.45, .03, .095), p(.05, .02, .115), p(-.40, .03, .10), p(-1.0, 0, .098), p(-1.62, .02, .085)], .026, 'rope', W, 5)   # tali harpun di sepanjang gagang
    f.tube([p(-1.70, -.07), p(-1.68, -.19, .02), p(-1.73, -.30, .04), p(-1.84, -.35, .05), p(-1.95, -.31, .04), p(-1.99, -.20, .02), p(-1.94, -.08)], .030, 'rope', W, 5)   # simpul lasso di pangkal
    for a, q, r in ((1.82, 60, .065), (1.72, 170, .055), (.98, 250, .05)): t = math.radians(q); u = e * math.cos(t) + s * math.sin(t); barn(f, (p(a) + u * .07, u), r, r * 1.1, 5, rn)

HOLDS['melee'] = dict(rh=(.48, 3.31, -1.95), d=(.88, .54, -.12), e=(.72, -.08, -.12), poles=dict(L=(-1.22, -1.1, .36), R=(1.34, -.32, .22)))
HOLDS['throw'] = THROW
if __name__ == '__main__': run('d2', 5.5, outfit, dict(BollardMaul=(melee, 'melee', -0.73), IronHarpoon=(ranged, 'throw', None)))
