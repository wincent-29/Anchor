import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from skeleton_kit import *
# Fog Captain (d3): kapten berjubah navy terbuka, topi tricorn, epaulet, lentera di pinggul kiri. Senjata: OfficerSabre, NavalArbalest.
U, T, H, E = 'UpperTorso', 'LowerTorso', 'Head', .65
CHEST = [(4.40, .40, .36, .04, .27), (4.32, .68, .44, .03, .33), (4.18, .855, .52, .02, .38), (3.90, .845, .57, .01, .41), (3.50, .785, .58, 0, .42), (3.05, .70, .55, 0, .41), (2.50, .665, .51, 0, .38)]   # (y, lebar, tebal, cz, setengah bukaan depan)
SKIRT = [(2.68, .705, .55, 0, .36, -.05), (2.36, .735, .57, 0, .38, -.05), (2.02, .775, .61, .01, .41, -.05), (1.70, .84, .66, .03, .45, .02), (1.36, .91, .72, .05, .50, .06), (1.02, .97, .78, .07, .55, .11)]   # + tepi belakang x

def slab(m, A, B, mat, part):   # dua kisi titik (luar, dalam) -> lembaran tertutup
    r, c = len(A), len(A[0]); o = r * c; q = lambda i, j: i * c + j; fs = []
    for i in range(r - 1):
        for j in range(c - 1): p = (q(i, j), q(i, j + 1), q(i + 1, j + 1), q(i + 1, j)); fs += [p, tuple(o + v for v in p[::-1])]
    for j in range(c - 1):
        for i in (0, r - 1): fs.append((q(i, j), q(i, j + 1), o + q(i, j + 1), o + q(i, j)))
    for i in range(r - 1):
        for j in (0, c - 1): fs.append((q(i, j), q(i + 1, j), o + q(i + 1, j), o + q(i, j)))
    m.mesh([p for g in (A, B) for r_ in g for p in r_], fs, mat, part)
def torus(m, R, mat, part):   # daftar cincin yang juga menutup ke cincin pertama
    n, k = len(R[0]), len(R); m.mesh([p for r in R for p in r], [(j * n + i, j * n + (i + 1) % n, (j + 1) % k * n + (i + 1) % n, (j + 1) % k * n + i) for j in range(k) for i in range(n)], mat, part)
def loop(m, pts, r, mat, part, n=5):   # pipa melingkar tertutup
    P = [V(p) for p in pts]; k = len(P); R = []
    for i, p in enumerate(P): d = (P[(i + 1) % k] - P[i - 1]).normalized(); u = V((0, 1, 0)); x = d.cross(u).normalized(); u = x.cross(d); R.append([p + (x * math.cos(t) + u * math.sin(t)) * r for t in [2 * math.pi * j / n for j in range(n)]])
    torus(m, R, mat, part)
def at(t, y, a, b, cz): return (a * sg(math.sin(t), E), y, cz - b * sg(math.cos(t), E))
def ang(x, a): return math.copysign(math.asin(min(1, abs(x) / a) ** (1 / E)), x)
def front(rows, x, y):   # z permukaan depan jubah di (x, y)
    for p, q in zip(rows, rows[1:]):
        if q[0] <= y <= p[0]: k = (p[0] - y) / (p[0] - q[0]); a, b, cz = [p[i] + (q[i] - p[i]) * k for i in (1, 2, 3)]; return cz - b * max(0, 1 - (abs(x) / a) ** (2 / E)) ** (E / 2)

def button(m, p, d, part): m.lathe(p, V(p) + V(d), [(0, .05), (.055, .034)], 'trim', part, 5)

def hat(m):
    P = [(0, -.80, 5.19, 0, -.87, 5.58), (.13, -.79, 5.19, .13, -.875, 5.62), (.21, -.775, 5.19, .20, -.885, 5.80), (.29, -.75, 5.195, .235, -.885, 6.02), (.44, -.69, 5.20, .44, -.845, 5.91), (.66, -.57, 5.22, .76, -.71, 5.68), (.88, -.36, 5.26, 1.03, -.44, 5.56),
         (1.01, -.08, 5.31, 1.20, -.08, 5.45), (.98, .20, 5.28, 1.11, .25, 5.50), (.82, .46, 5.23, .91, .57, 5.68), (.58, .66, 5.20, .64, .80, 5.82), (.30, .77, 5.19, .32, .93, 5.91), (0, .80, 5.19, 0, .97, 5.94)]
    P += [(-a, b, c, -d, e, f) for a, b, c, d, e, f in P[-2:0:-1]]; th = .055; R = []
    for a, b, c, d, e, f in P:
        t = math.atan2(b, a); i = (.47 * math.cos(t), .04 + .50 * math.sin(t)); o = V((a, 0, b)).normalized() * th
        mid = ((a + d) / 2 + o.x * .9, c + (f - c) * .45, (b + e) / 2 + o.z * .9)   # tepi sedikit menggembung
        R.append([(i[0], 5.215, i[1]), (a, c, b), mid, (d, f, e), (d - o.x, f, e - o.z), (a - o.x * 1.3, c + th, b - o.z * 1.3), (i[0], 5.29, i[1])])
    torus(m, R, 'navy', H); loop(m, [(a[3] - o.x / 2, a[5] + .01, a[4] - o.z / 2) for a in P for o in [V((a[0], 0, a[1])).normalized() * th]], .042, 'trim', H, 4)
    m.loft([(5.24, 0, .04, .555, .61), (5.50, 0, .05, .54, .59), (5.72, 0, .06, .44, .49), (5.83, 0, .06, .20, .24)], 'navy', H, 14, .85)
    c = V((-.60, 5.60, -.80)); d = V((-.45, .28, -1)).normalized(); m.lathe(c, c + d, [(0, .13), (.05, .13), (.075, .09)], 'trim', H, 8); m.orb(c + d * .08, .05, 'cloth', H, 6, 3)

def coat(m):
    n = 16; A, B = [], []
    for y, a, b, cz, o in CHEST:
        t = ang(o, a); L = [t + (2 * math.pi - 2 * t) * i / n for i in range(n + 1)]; A.append([at(q, y, a, b, cz) for q in L]); B.append([at(q, y - .03 * (y > 4.2), a - .05, b - .05, cz) for q in L])
    slab(m, A, B, 'navy', U)
    C = [(4.34, .41, .37, .05, .29), (4.52, .51, .48, .05, .37), (4.71, .63, .62, .05, .47)]; A, B = [], []   # kerah tegak
    for k, (y, a, b, cz, o) in enumerate(C):
        t = ang(o, a); L = [t + (2 * math.pi - 2 * t) * i / 12 for i in range(13)]; up = [(.07 if j in (0, 12) else .02 if j in (1, 11) else 0) * (k == 2) for j in range(13)]; A.append([at(q, y + u, a, b, cz) for q, u in zip(L, up)]); B.append([at(q, y + u, a - .055, b - .055, cz) for q, u in zip(L, up)])
    slab(m, A, B, 'navy', U); mid = lambda i, j: (V(A[i][j]) + V(B[i][j])) / 2
    m.tube([mid(0, 0), mid(1, 0)] + [mid(2, j) for j in range(13)] + [mid(1, 12), mid(0, 12)], .036, 'trim', U, 4)
    LAP = [(4.29, .33, .49), (4.10, .375, .66), (3.97, .39, .72), (3.82, .40, .63), (3.40, .415, .57), (2.80, .39, .46)]   # kerah lipat dada: (y, tepi dalam, tepi luar)
    for x in (-1, 1):
        A, B = [], []
        for y, i, o in LAP: X = [i - .02 + (o - i + .02) * j / 3 for j in range(4)]; Z = [front(CHEST, q, y) for q in X]; A.append([(x * q, y, z - .060) for q, z in zip(X, Z)]); B.append([(x * q, y, z + .012) for q, z in zip(X, Z)])
        slab(m, A, B, 'cloth', U); m.tube([V(r[-1]) + V((x * .008, 0, .012)) for r in A], .030, 'trim', U, 4); m.tube([V(r[0]) + V((0, 0, .02)) for r in A] + [(x * .36, 2.52, -.50)], .030, 'trim', U, 4)
        for y in (3.72, 3.42, 3.12): q = .55 if y > 3.6 else .52 if y > 3.3 else .475; button(m, (x * q, y, front(CHEST, q, y) - .045), (0, 0, -1), U)
        # rok jubah: dua belahan, bertumpuk di belakang lalu terbelah
        n = 9; hem = [.0, -.10, .10, -.04, .05, -.13, .02, .12, -.06, .03, -.05, .08] if x > 0 else [-.05, .07, -.08, .11, -.02, .05, -.12, .01, .09, -.09, .04, -.03]; A, B = [], []
        for k, (y, a, b, cz, o, bk) in enumerate(SKIRT):
            s = 0 if x > 0 else .035 * (bk < 0); f = ang(o, a); e = math.pi - ang(bk, a); L = [f + (e - f) * j / n for j in range(n + 1)]; P = []
            for q, w in ((A, 0), (B, .05)): q.append([(x * p[0], p[1] + (hem[j] if k == 5 else 0), p[2] - (s * max(0, (j - n + 2) / 2))) for j, p in enumerate(at(r, y, a - w, b - w, cz) for r in L)])
        slab(m, A, B, 'navy', T); m.tube([(V(A[k][0]) + V(B[k][0])) / 2 - V((0, 0, .01)) for k in range(6)], .034, 'trim', T, 4)
        for k in range(2): y = 2.32 - k * .24; q = .50; button(m, (x * q, y, front(SKIRT, q, y) + .02), (0, 0, -1), T) if x > 0 else None
    # sabuk
    L = [2 * math.pi * (i + .5) / 14 for i in range(14)]; torus(m, [[at(q, y, a, b, 0) for q in L] for y, a, b in ((2.75, .765, .61), (2.51, .775, .62), (2.51, .69, .53), (2.75, .69, .53))], 'leather', T)
    m.box((0, 2.63, -.60), (0, 2.63, -.665), .34, .30, 'trim', T, ch=.12); m.box((0, 2.63, -.655), (0, 2.63, -.69), .20, .16, 'leather', T, ch=.12); m.box((0, 2.63, -.68), (0, 2.63, -.715), .045, .22, 'trim', T, ch=.1)
    m.tube([(-.46, 2.50, -.40), (-.34, 2.47, -.47), (0, 2.40, -.50), (.32, 2.31, -.50), (.50, 2.25, -.40)], (.03, .062), 'leather', T, 6)   # sabuk kedua yang miring

def lantern(m):
    c = (-.50, -.83); y = 1.52; p = lambda q: (c[0], q, c[1])
    m.tube([(-.50, 2.56, -.595), (-.50, 2.44, -.655), (-.50, 2.30, -.80)], (.055, .022), 'leather', T, 6)
    loop(m, [(c[0] + .075 * math.cos(t), 2.33 + .075 * math.sin(t), c[1] - .01) for t in [2 * math.pi * i / 6 for i in range(6)]], .02, 'trim', T, 4)
    m.lathe(p(y), p(y + 1), [(0, .10), (.05, .205), (.115, .215), (.15, .16)], 'trim', T, 8); m.lathe(p(y), p(y + 1), [(.13, .125), (.47, .125)], 'glow', T, 8)
    m.lathe(p(y), p(y + 1), [(.45, .17), (.48, .235), (.53, .225), (.66, .09), (.72, .085), (.75, .04)], 'trim', T, 8)
    for i in range(4): t = math.pi * (i + .5) / 2; a, b = c[0] + .165 * math.cos(t), c[1] + .165 * math.sin(t); m.rod((a, y + .10, b), (a, y + .49, b), .024, 'trim', T, 4)

def limbs(m):
    m.loft([(2.62, 0, 0, .60, .42), (2.38, 0, 0, .61, .40), (2.16, 0, 0, .46, .27), (2.04, 0, 0, .24, .18)], 'trouser', T, 12, .75)
    for S, x in (('Left', -1), ('Right', 1)):
        X, L = x * SHX, x * HIX; ua, la, ul, ll, ft = [S + p for p in ('UpperArm', 'LowerArm', 'UpperLeg', 'LowerLeg', 'Foot')]
        m.loft([(4.28, X, 0, .10, .12), (4.23, X, 0, .19, .21), (4.08, X, 0, .235, .26), (3.80, X, 0, .225, .245), (3.18, X, 0, .195, .215)], 'navy', ua, 10, .85)
        m.loft([(3.43, X, 0, .10, .11), (3.31, X, 0, .168, .187), (3.15, X, 0, .184, .203), (2.60, X, 0, .195, .21)], 'navy', la, 10, .85)
        m.shell([(2.98, X, 0, .262, .285), (2.55, X, 0, .235, .255)], .055, 'navy', la, n=10, e=.85); loop(m, [(X + .245 * sg(math.cos(t), .85), 2.985, .268 * sg(math.sin(t), .85)) for t in [2 * math.pi * i / 10 for i in range(10)]], .030, 'trim', la, 4)
        for z in (-.10, .10): button(m, (X + x * .225, 2.80, z), (x, 0, 0), la)
        m.rod((X, 2.64, 0), (X, 2.42, 0), .085, 'bone', la, 6, .075)
        # epaulet: bantalan lonjong + rumbai berlipit
        n = 14; A, B = [], []
        for y, s in ((4.35, .95), (4.02, 1.07)):
            for q, w in ((A, 0), (B, .06)): q.append([(X + x * (.02 + (.285 * s + (.03 if j % 2 else -.03) * (y < 4.3) - w) * math.cos(t)), y + (.03 * (j % 2) if y < 4.1 else 0), (.31 * s + (.03 if j % 2 else -.03) * (y < 4.3) - w) * math.sin(t)) for j in range(n + 1) for t in [math.radians(-115 + 230 * j / n)]])
        slab(m, A, B, 'trim', ua); m.loft([(4.32, X + x * .02, 0, .27, .30), (4.375, X + x * .02, 0, .31, .335), (4.42, X + x * .02, 0, .29, .315), (4.46, X, 0, .15, .17)], 'trim', ua, 10, .9)
        # celana, lutut, sepatu bot
        m.loft([(2.36, x * .40, 0, .22, .28), (2.05, x * .44, 0, .245, .29), (1.70, x * .48, 0, .225, .265), (1.36, L, -.01, .20, .235), (1.18, L, -.01, .215, .245), (1.06, L, 0, .19, .21)], 'trouser', ul, 10, .8)
        m.loft([(1.36, L, 0, .09, .10), (1.28, L, 0, .165, .18), (1.10, L, 0, .17, .185), (.90, L, 0, .165, .18)], 'trouser', ll, 8, .85)
        m.loft([(.98, L, 0, .215, .235), (.45, L, .01, .17, .19), (.18, L, .01, .15, .165)], 'leather', ll, 10, .85)
        m.shell([(1.03, L, 0, .235, .26), (.95, L, 0, .275, .30), (.70, L, 0, .295, .325)], .05, 'leather', ll, n=8, e=.85, hem=lambda i: (.14 if i % 8 == 6 else -.02 if i % 8 in (5, 7) else .01 * (i % 3)))
        m.loft([(.44, L, .02, .185, .205), (.35, L, .02, .205, .225), (.12, L, .02, .17, .205)], 'leather', ft, 10, .85)
        R = [[(L + a * w, lo + (hi - lo) * b, z) for a, b in ((-1, 0), (1, 0), (1.04, .5), (.6, .92), (0, 1), (-.6, .92), (-1.04, .5))] for z, w, lo, hi in ((.26, .11, .06, .28), (.18, .165, .05, .40), (-.08, .17, .05, .42), (-.24, .175, .05, .30), (-.44, .185, .05, .235), (-.58, .15, .05, .20), (-.66, .07, .06, .14))]; m.rings(R, 'leather', ft)
        F = [(.10, .29), (.19, .20), (.18, -.05), (.205, -.42), (.165, -.62), (.07, -.71)]; F = F + [(-a, b) for a, b in F[::-1]]; m.rings([[(L + a, y, b) for a, b in F] for y in (0, .075)], 'socket', ft)

def bones(m):   # ganti sebagian tulang kit: buang yang tertutup jubah / topi supaya hemat segitiga
    h = m.g[(H, 'tex')]; assert len(h) == 23, 'urutan tulang kepala di kit berubah'; m.g[(H, 'tex')] = h[3:6] + h[8:-8]; m.g.pop((U, 'tex')); m.g.pop((T, 'tex'))
    m.loft([(4.55, 0, -.05, .26, .30), (4.66, 0, -.05, .36, .43), (4.80, 0, -.02, .45, .52), (4.98, 0, .02, .52, .57), (5.16, 0, .04, .525, .575), (5.28, 0, .05, .47, .52)], 'bone', H, 14, .82)
    for x in (-1, 1): c = V((x * .225, 4.90, -.47)); d = V((x * .16, .02, -1)).normalized(); m.lathe(c, c + d, [(0, .19), (.10, .185), (.115, .15), (.04, .13)], 'bone', H, 10); m.lathe(c, c + d, [(.045, .15), (.084, .15)], 'socket', H, 10)   # rongga mata
    for i in range(4):
        q = (i - 1.5) * .095; z = -.50 + q * q
        for y0, y1, w, d in ((4.455, 4.53, .037, .03), (4.39, 4.452, .034, .027)): m.rings([[(q - w, y, z - d), (q + w, y, z - d), (q + w, y, z + d), (q - w, y, z + d)] for y in (y0, y1)], 'bone', H)
    for i in range(5):   # rusuk: naik dari tengah ke samping, hanya bagian depan yang terlihat
        y = 3.96 - i * .225; w = (.47, .57, .62, .60, .54)[i]; d = (.43, .455, .465, .455, .43)[i]; drop = (.24, .31, .36, .40, .42)[i]; s0, s1 = .38, (.97, .97, .97, .93, .76)[i]
        for x in (-1, 1): m.tube([(x * (.05 + w * math.sin(a)), y + .03 - drop * max(0, a / math.pi - .55) * 1.5, .02 + d * math.cos(a) * .95) for a in [math.pi * (s0 + (s1 - s0) * j / 4) for j in range(5)]], [(.040, .062)] * 4 + [(.032, .045)], 'bone', U, 5)
    m.box((0, 3.98, -.42), (0, 3.02, -.45), .17, .10, 'bone', U, (0, 0, 1), .3, .10); m.rod((0, 2.98, .16), (0, 4.10, .16), .10, 'bone', U, 6)
    for x in (-1, 1): m.tube([(x * .06, 4.10, -.36), (x * .34, 4.17, -.34), (x * .60, 4.14, -.26)], [(.06, .06), (.05, .045), (.05, .045)], 'bone', U, 5)
    for y in (2.60, 2.80, 3.0, 4.08): m.lathe((0, y, .15), (0, y + 1, .15), [(0, .11), (.04, .17), (.12, .17), (.17, .11)], 'bone', U, 6)
    m.lathe((0, 4.27, .15), (0, 4.62, .12), [(0, .11), (.06, .15), (.16, .15), (.34, .12)], 'bone', H, 8)

def sabre(m):
    w = m.weapon('OfficerSabre', 'onehand'); c = lambda z: .40 * (max(0, -z - .3) / 2.8) ** 2 - .05 * math.sin(math.pi * min(1, max(0, -z - .3) / 2.0))
    m.blade([(z, c(z) - a, c(z) + b, t) for z, a, b, t in ((-.26, .10, .10, .036), (-.7, .10, .10, .035), (-1.1, .10, .098, .034), (-1.5, .10, .095, .032), (-1.9, .102, .09, .030), (-2.25, .105, .082, .027), (-2.55, .10, .072, .024), (-2.8, .078, .062, .020), (-2.98, .042, .052, .014), (-3.12, -.022, .034, .005))], 'steel', w)
    m.rod((0, .03, .30), (0, 0, -.27), .062, 'leather', w, 8, .056)
    for z in (-.14, 0, .14): m.lathe((0, .015 + z * .05, z), (0, .015 + z * .05, z + 1), [(0, .068), (.03, .068)], 'socket', w, 8)
    m.lathe((0, .03, .27), (0, .035, 1), [(0, .06), (.04, .095), (.11, .10), (.16, .06)], 'trim', w, 8)
    m.tube([(0, .02, .36), (0, -.13, .35), (0, -.26, .24), (0, -.31, .05), (0, -.29, -.13), (0, -.20, -.26), (0, -.08, -.29), (0, .10, -.29), (0, .20, -.33), (0, .25, -.42), (0, .22, -.48)], [(.035, .026), (.045, .026), (.055, .026), (.065, .026), (.08, .028), (.10, .032), (.12, .04), (.09, .04), (.05, .035), (.035, .03), (.045, .04)], 'trim', w, 6)

def arbalest(m):
    w = m.weapon('NavalArbalest', 'gun', .85)
    sec = lambda x, y, z, a, b: [(x + i * a, y + j * b, z) for i, j in ((-.6, -1), (.6, -1), (1, -.6), (1, .6), (.6, 1), (-.6, 1), (-1, .6), (-1, -.6))]
    m.rings([sec(*r) for r in ((.09, -.20, .94, .075, .20), (.07, -.17, .55, .07, .145), (.03, -.07, .24, .06, .075), (0, 0, .10, .055, .07), (0, 0, -.13, .055, .075), (0, .05, -.32, .08, .125), (0, .05, -.62, .08, .12), (0, .06, -.80, .062, .085), (0, .06, -1.02, .065, .085), (0, .05, -1.25, .085, .115), (0, .06, -2.18, .08, .10))], 'wood', w)
    m.rings([sec(*r) for r in ((.09, -.20, .92, .088, .215), (.092, -.203, 1.0, .080, .20))], 'iron', w)
    for x in (-1, 1):   # sisipan bercat biru
        m.plate([(x * .083, -.02, -1.32), (x * .083, .10, -1.42), (x * .083, .10, -1.70), (x * .083, -.01, -1.78)], .06, 'cloth', w); m.plate([(x * .078, .0, -.36), (x * .078, .12, -.34), (x * .078, .12, -.58), (x * .078, .02, -.60)], .06, 'cloth', w)
        m.plate([(.076 + x * .068, -.24, .62), (.076 + x * .068, -.09, .58), (.085 + x * .068, -.11, .80), (.085 + x * .068, -.29, .82)], .055, 'cloth', w)
        m.tube([(0, .10, -2.04), (x * .22, .10, -2.05), (x * .50, .10, -1.98), (x * .74, .10, -1.84), (x * .92, .10, -1.63), (x * .98, .10, -1.55)], [(.055, .085), (.055, .085), (.048, .07), (.04, .055), (.032, .042), (.055, .055)], 'steel', w, 6)
        m.tube([(x * .93, .125, -1.60), (0, .19, -.62)], .016, 'boneo', w, 4)
        m.tube([(x * .06, .04, -2.12), (x * .15, .02, -2.26), (x * .16, .01, -2.44), (x * .09, .0, -2.55), (0, 0, -2.58)], .030, 'iron', w, 5)
    m.rings([sec(0, .07, -1.94, .105, .135), sec(0, .07, -2.14, .105, .135)], 'iron', w); m.box((0, .185, -.64), (0, .185, -1.92), .07, .05, 'iron', w, ch=.1); m.box((0, .17, -.44), (0, .17, -.64), .10, .13, 'iron', w, ch=.25)
    m.tube([(0, -.04, -.44), (0, -.16, -.40), (0, -.27, -.26), (0, -.29, .02), (0, -.33, .22), (0, -.40, .32)], (.028, .024), 'iron', w, 6)
    b = w + '_Bolt'; m.rod((0, .235, -.66), (0, .235, -2.36), .024, 'boneo', b, 6); q = .235; m.mesh([(.10, q, -2.32), (0, q + .045, -2.36), (-.10, q, -2.32), (0, q - .045, -2.36), (0, q, -2.72), (0, q, -2.40 + .10)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)], 'glow', b)
    for x in (-1, 1): m.plate([(x * .02, q, -.72), (x * .075, q, -.70), (x * .075, q, -.92), (x * .02, q, -1.0)], .018, 'cloth', b)   # anak panah = bagian terpisah (skeleton_crossbow.py)

def build(m):
    m.skeleton(ribs=False, sternum=False, legs=False, feet=False, arms=False, pelvis=False)
    bones(m); limbs(m); coat(m); lantern(m); hat(m); sabre(m); arbalest(m)
def fix_gun():   # kit: tangan kanan (dan senjatanya) terbalik saat membidik. Kunci punggung tangan ke atas; sama dengan skeleton_d1.py
    import inspect, skeleton_kit as K
    s = inspect.getsource(K.solve); g = "(S == 'Right' and w and w['hold'] == 'gun')"; l = "(w and w['hold'] == 'gun')"   # tangan kiri menopang dari bawah, supaya lengannya tidak menabrak busur
    for a, b in (('up = -fore;', f'up = V((.12, 1, 0)) if {g} else V((-.60, -.80, 0)) if {l} else -fore;'), ("V(h['rh']) + d * w['off']", "V(h['rh']) + d * w['off'] + V((-.05, -.08, 0)) * (w['hold'] == 'gun')"), ('f = V((x * .55, -.35, .9));', f'f = V((1, .1, .35)) if {g} else V((x * .55, -.35, .9));')):
        assert s.count(a) == 1, 'solve di kit berubah: periksa lagi apakah fix_gun masih perlu'; s = s.replace(a, b)
    exec(s, K.__dict__); K.HOLDS['gun'] = dict(rh=(.70, 3.44, -.50), d=(-.28, .02, -1)); base = K.solve; done = []
    def solve(w):   # sekali saja, sebelum ekspor: putar serat kayu & baja supaya memanjang searah senjata (kit: melintang)
        if not done:
            for n in ('Wpn_NavalArbalest', 'Wpn_NavalArbalest_Bolt', 'Wpn_OfficerSabre'):
                for l in bpy.data.objects[n].data.uv_layers[0].data:
                    u, v = l.uv[0] * 4, (1 - l.uv[1]) * 4; a, b = int(u), int(v)
                    if NAMES[b * 4 + a] in ('wood', 'steel'): l.uv = ((a + v - b) / 4, 1 - (b + u - a) / 4)
            done.append(1)
        return base(w)
    K.solve = solve
if bpy: fix_gun()
run('d3', 6.5, build)
