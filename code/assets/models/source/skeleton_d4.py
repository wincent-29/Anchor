import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from skeleton_kit import *
# Bone Warden (d4, miniboss, 8 stud): zirah besi hitam terbelah, inti kabut, roda kemudi patah di punggung, claymore menyala.  python skeleton_d4.py [folder render]
H, U, T = 'Head', 'UpperTorso', 'LowerTorso'
CUT = (.02, .34, .11, .46, .20, .05, .39, .14, .28, .0, .43, .09, .31, .17, .50, .06, .24)   # sobekan kain tak beraturan
ang = lambda x, a, e: math.degrees(math.acos(min(1, (x / a) ** (1 / e))))   # sudut elips-kotak tempat lebarnya = x
def oval(y, cx, cz, a, b, t, e=.65): t = math.radians(t); return V((cx + a * sg(math.cos(t), e), y, cz + b * sg(math.sin(t), e)))
def sheet(m, P, th, mat, part, ref=(0, 0), closed=False):   # lembaran bertebal dari kisi titik P[baris][kolom]; ditebalkan ke arah sumbu tegak ref (x, z)
    R, n = len(P), len(P[0]); out = [p for r in P for p in r]; inn = []
    for i in range(R):
        for j in range(n):
            a = P[i][(j + 1) % n if closed else min(j + 1, n - 1)] - P[i][(j - 1) % n if closed else max(j - 1, 0)]; b = P[min(i + 1, R - 1)][j] - P[max(i - 1, 0)][j]
            q = a.cross(b).normalized(); p = P[i][j]; c = V((p.x - ref[0], .01, p.z - ref[1])); inn.append(p - q * (th if q.dot(c) > 0 else -th))
    c = n if closed else n - 1; o = R * n; fs = []
    for i in range(R - 1):
        for j in range(c): k = (j + 1) % n; f = (i * n + j, i * n + k, i * n + n + k, i * n + n + j); fs += [f, tuple(o + v for v in f[::-1])]
    for j in range(c):
        for r in (0, (R - 1) * n): k = (j + 1) % n; fs.append((r + j, r + k, o + r + k, o + r + j))
    if not closed: fs += [(i * n + j, i * n + n + j, o + i * n + n + j, o + i * n + j) for i in range(R - 1) for j in (0, n - 1)]
    m.mesh(out + inn, fs, mat, part)
def hoop(m, pts, c, w, h, mat, part, axis=(0, 1, 0), closed=True, ch=.3):   # gelang berpenampang balok serong: w = tebal keluar dari c, h = tinggi searah axis
    A = V(axis); c = V(c); R = []; k = min(w, h) * ch
    for p in pts: d = V(p) - c; d = (d - A * d.dot(A)).normalized(); R.append([V(p) + d * i + A * j for i, j in (((-w / 2, -h / 2), (w / 2 - k, -h / 2), (w / 2, -h / 2 + k), (w / 2, h / 2 - k), (w / 2 - k, h / 2), (-w / 2, h / 2)) if ch else ((-w / 2, -h / 2), (w / 2, -h / 2 + h * .12), (w / 2, h / 2 - h * .12), (-w / 2, h / 2)))])
    m.rings(R + R[:1] if closed else R, mat, part, (not closed,) * 2)
def brick(m, p, q, w, h, mat, part, up=(0, 1, 0), w2=None, h2=None):   # balok 12 segitiga untuk bagian kecil
    p, q = V(p), V(q); a = (q - p).normalized(); u = V(up); u = u if abs(a.dot(u)) < .97 else V((0, 0, 1)) if abs(a.z) < .9 else V((1, 0, 0)); x = a.cross(u).normalized(); u = x.cross(a)
    m.rings([[c + x * i * W / 2 + u * j * h_ / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for c, W, h_ in ((p, w, h), (q, w2 or w, h2 or h))], mat, part)
class Lite(Model):   # rangka kit dengan ruas lebih sedikit (sebagian besar tertutup zirah)
    def bone(s, p, q, r, knob, mat, part, n=8): L = (V(q) - V(p)).length; Model.lathe(s, p, q, [(0, knob * .75), (.11, knob * 1.05), (.27, r), (L - .27, r), (L - .11, knob * 1.05), (L, knob * .75)], mat, part, 6 if n > 6 else 5)
    def lathe(s, p, q, prof, mat, part, n=10): part == U and V(p).y < 2.8 or Model.lathe(s, p, q, prof if part == H else [prof[0], (.085, .20), prof[-1]] if part == U else prof, mat, part, 12 if part == H else 6)
    def loft(s, rows, mat, part, n=12, e=.65, caps=(True, True)): Model.loft(s, rows, mat, part, 14, e, caps)
    def tube(s, pts, r, mat, part, n=6, caps=(True, True)): Model.tube(s, pts, r, mat, part, 6 if part == H else 4 if 'Hand' in part or 'Foot' in part else 5, caps)
    def orb(s, c, r, mat, part, n=8, m=5, sz=(1, 1, 1)):   # tempurung lutut dilewati: tertutup pelat
        if part == H: Model.orb(s, c, r, mat, part, 8, 3, sz)
    def box(s, p, q, w, h, mat, part, up=(0, 1, 0), ch=.18, w2=None, h2=None): brick(s, p, q, w, h, mat, part, up, w2, h2) if w < .1 else Model.box(s, p, q, w, h, mat, part, up, ch, w2, h2)
def splinter(m, p, d, side, w, mat, part, L):   # patahan kayu: serpihan runcing tak sama panjang. side = arah lebar, L = [(geser, panjang, tebal)]
    p, d, s = V(p), V(d).normalized(), V(side).normalized(); q = d.cross(s)
    for i, (o, l, t) in enumerate(L): b = p + s * o * w + q * ((i % 2) * 2 - 1) * w * .12; brick(m, b - d * .10, b + d * l + s * (o * .25 * w), t, t * 1.25, mat, part, s, .018, .02)

def body(m):
    k = Lite(); k.skeleton(fat=1.3, ribs=False, sternum=False, pelvis=False); m.g.update(k.g)
    for S in ('LeftFoot', 'RightFoot'): m.g[S, 'tex'] = [([V((p.x, max(p.y, 0), p.z)) for p in vs], fs, mt) for vs, fs, mt in m.g[S, 'tex']]   # jari kit turun sedikit di bawah tanah
    for i in range(5):   # rusuk sendiri: lebih ramping (muat di zirah), ujungnya patah tak sama di kiri-kanan inti
        y = 3.98 - i * .235; w = (.50, .62, .68, .66, .58)[i]; d = (.36, .43, .46, .45, .40)[i]; drop = .16 + .02 * i
        for x in (-1, 1):
            st = ((.80, .86, .83, .87, .76), (.84, .80, .87, .78, .84))[x > 0][i]; A = [math.pi * st * j / 5 for j in range(6)]
            m.tube([(x * (.05 + w * math.sin(a)), y - drop * a / math.pi, .02 + d * math.cos(a) * .95) for a in A], [(.056, .088)] * 4 + [(.052, .080), (.032, .048)], 'bone', U, 4)
    m.loft([(3.10, .01, -.20, .05, .04), (3.24, 0, -.20, .18, .10), (3.46, 0, -.20, .27, .135), (3.68, 0, -.20, .24, .13), (3.86, .01, -.20, .13, .08), (3.98, .03, -.20, .03, .025)], 'glow', U, 8, .9)   # inti kabut
    cuirass(m); wheel(m); cape(m); helm(m); hips(m)
    for S, x in (('Left', -1), ('Right', 1)): arm(m, S, x); leg(m, S, x)

def cuirass(m):
    rows = [(4.16, .60, .46), (3.95, .74, .55), (3.62, .83, .59), (3.30, .80, .585), (3.00, .725, .54), (2.80, .69, .50)]; gap = dict(R=(.34, .43, .50, .47, .37, .27), L=(.37, .47, .46, .51, .33, .30)); P = []; n = 12
    for k, (y, a, b) in enumerate(rows):
        t0, t1 = -ang(gap['R'][k], a, .65), 180 + ang(gap['L'][k], a, .65); r = []
        for j in range(n + 1): t = t0 + (t1 - t0) * j / n; p = oval(y, 0, .02, a, b, t); p.y -= .16 * abs(math.cos(math.radians(t))) ** 2 if k == 0 else 0; r.append(p)
        P.append(r)
    sheet(m, P, .055, 'black', U)
    for j in (0, n): m.tube([P[k][j] + V((0, .02 if k == 0 else 0, -.012)) for k in range(5)] + [P[5][j] + V((0, .03, -.012))], (.038, .048), 'trim', U, 5)   # tepi belahan

def wheel(m):
    c = V((0, 4.35, 1.02)); R = 1.75; at = lambda deg, r, z=0: c + V((r * math.sin(math.radians(deg)), r * math.cos(math.radians(deg)), z)); Z = (0, 0, 1)
    A = [93 + i * (360 + 39 - 93) / 20 for i in range(21)]; hoop(m, [at(a, R) for a in A], c, .21, .21, 'wood', U, Z, False, .22)
    B = [101 + i * (360 + 31 - 101) / 19 for i in range(20)]; hoop(m, [at(a, R) for a in B], c, .085, .27, 'trim', U, Z, False, 0)
    for a, s, L in ((93, -1, [(-.36, .30, .08), (-.05, .15, .07), (.33, .22, .085)]), (39, 1, [(-.35, .17, .08), (.0, .34, .085), (.36, .12, .07)])): splinter(m, at(a, R), (at(a + s, R) - at(a, R)), at(a, 1) - c, .21, 'wood', U, L)
    for i in range(8):
        a = 22.5 + 45 * i
        if i == 1:
            m.lathe(at(a, .24), at(a, 1), [(0, .075), (.18, .075), (.26, .115), (.36, .08), (.80, .085)], 'wood', U, 6); splinter(m, at(a, 1.03), at(a, 1) - c, Z, .15, 'wood', U, [(-.30, .20, .06), (.05, .36, .065), (.36, .13, .055)]); continue
        m.lathe(at(a, .24), at(a, 1), [(0, .08), (.24, .12), (.38, .08), (1.10, .125), (1.19, .08), (1.44, .08)], 'wood', U, 6)
        L = (0, -.03, .02, 0, -.05, .03, 0, .02)[i]; m.lathe(at(a, 1.83), at(a, 3), [(0, .08), (.07, .08), (.14, .125), (.29, .10), (.47 + L, .13), (.57 + L, .075)], 'wood', U, 6)
    m.lathe(c - V((0, 0, .17)), c + V((0, 0, .3)), [(0, .30), (.05, .36), (.29, .36), (.34, .30), (.36, .17), (.45, .12)], 'trim', U, 10)
    m.box((0, 3.90, .53), (0, 4.28, .93), .30, .20, 'iron', U, (0, 1, 0), .2, .34, .24)   # penyangga roda ke pelat punggung
    for x in (-1, 1): m.box((x * .10, 3.98, .60), (x * .50, 4.02, .555), .15, .08, 'iron', U, (0, 0, 1), .2, .11, .07)

def cape(m):
    ys = (4.0, 3.55, 2.85, 2.05, 1.45, .95, .30); zs = (.665, .70, .73, .765, .86, .97, 1.10); ws = (.66, .77, .85, .95, 1.04, 1.12, 1.18); n = 14; P = []
    fold = (0, .7, -.5, .4, -.9, .2, .9, -.3, -1, .5, .8, -.6, .1, 1, -.4, .5, 0); us = [(-1 + 2 * (j + (.0, .22, -.18, .10, -.25, .20, 0)[j % 7] * (0 < j < n)) / n) for j in range(n + 1)]
    for i, (y, z, w) in enumerate(zip(ys, zs, ws)):
        v = (0, .13, .32, .55, .72, .86, 1)[i]; P.append([V((u * w, y + (.10 * abs(u) ** 2 if i == 0 else 0) + (CUT[(j * 5 + 3) % 17] * 1.25 + .12 * abs(u) if i == 6 else (.10 * CUT[j] if i == 5 else 0)), z + fold[j] * (.018 + .085 * max(0, v - .25)) - (.17 + .10 * v) * abs(u) ** 3)) for j, u in enumerate(us)])
    sheet(m, P, .05, 'cape', U, (0, -1))
    for x in (-1, 1): p = P[0][7 + x * 5]; m.lathe(p + V((-x * .02, -.10, -.10)), p + V((x * .02, -.10, .10)), [(0, .10), (.10, .13), (.135, .13), (.17, .07)], 'trim', U, 6)   # kancing jubah

def helm(m):
    m.loft([(5.10, 0, .04, .58, .64), (5.36, 0, .05, .605, .665), (5.53, 0, .06, .49, .55), (5.63, 0, .06, .24, .28)], 'black', H, 14, .82)
    hoop(m, [oval(5.255, 0, .04, .625, .69, 360 * i / 16, .82) for i in range(16)], (0, 5.255, .04), .10, .17, 'trim', H, ch=0)
    N = [(270, .74, 0), (243, .50, .05), (300, .60, -.04), (216, .62, -.06), (330, .40, .08), (190, .44, .04), (355, .58, -.07), (160, .52, .06), (25, .36, -.03), (125, .42, .0), (62, .50, .07)]
    for t, h, k in N:   # mahkota paku kapal, panjang & miringnya tak sama
        o = oval(0, 0, 0, 1, 1, t, 1); p = oval(5.26, 0, .04, .655, .72, t, .82); s = V((-o.z, 0, o.x)); q = p + o * .05 + V((0, h * .55, 0)); m.tube([p - V((0, .16, 0)) + o * .015, p + V((0, .05, 0)) + o * .015, q, q + o * .05 + s * k + V((0, h * .45, 0))], [(.075, .075), (.075, .075), (.058, .058), (.012, .012)], 'iron', H, 4)
        brick(m, p - V((0, .125, 0)) + o * .025, p - V((0, .18, 0)) + o * .025, .16, .16, 'iron', H, o)   # kepala paku
    P = []; T0 = [-41, -26, -8, 12, 35, 60, 90, 120, 145, 168, 188, 206, 221]; lo = [4.27, 4.32, 4.40, 4.46, 4.46, 4.38, 4.35, 4.38, 4.46, 4.46, 4.40, 4.32, 4.27]
    for k in range(4): v = k / 3; P.append([oval(5.17 + (l - 5.17) * v, 0, .04 + .02 * v, .615 - .03 * v * v, .675 - .03 * v, t + (1 if t < 90 else -1) * (0, 5, 3, -5)[k] * (abs(t - 90) > 120), .82) for t, l in zip(T0, lo)])
    sheet(m, P, .05, 'black', H, (0, .04))
    m.tube([P[k][0] for k in range(4)] + [P[3][j] for j in range(1, 12)] + [P[k][12] for k in (3, 2, 1, 0)], (.038, .038), 'trim', H, 4)

def hips(m):
    hoop(m, [oval(2.72, 0, .01, .775, .55, 360 * i / 16) for i in range(16)], (0, 2.72, 0), .09, .25, 'trim', T, ch=.35)
    P = [[oval(y + (CUT[(j * 3 + 1) % 17] * .8 + .34 * max(0, -math.sin(math.radians(18 * j))) ** .5 if k == 2 else 0), 0, .01, a + .016 * (-1) ** j * k, b + .03 * (-1) ** j * k, 360 * j / 20) for j in range(20)] for k, (y, a, b) in enumerate(((2.70, .73, .50), (1.90, .76, .62), (1.12, .79, .68)))]; sheet(m, P, .045, 'cape', T, closed=True)
    for i, (t, L, w) in enumerate(((270, .92, .30), (243, .80, .30), (297, .86, .30), (212, .90, .30), (328, .78, .30), (150, .84, .32), (30, .90, .32), (112, .80, .30), (68, .88, .30))):   # pelat pinggul
        a, b = [oval(2.72 - q, 0, .01, *r, t) for q, r in ((0, (.80, .575)), (L, (.865, .79 if t > 180 else .69)))]; o = V((b.x - a.x, 0, b.z - a.z)); g = V((-math.sin(math.radians(t)) * 1.0, 0, math.cos(math.radians(t)) * .85)).normalized()
        mat = 'black' if i % 2 or i > 6 else 'iron'; q = b - a; f = lambda u, v: a + q * v + g * u * w
        m.plate([f(-.42, 0), f(.42, 0), f(.54, .55), f(.50, .86), f(.06 * (-1) ** i, 1), f(-.50, .84), f(-.54, .55)], .07, mat, T)
        n = g.cross(q).normalized(); n = n if n.dot(a) > 0 else -n; brick(m, f(-.55, .32), f(.55, .32), .075, .125, 'trim', T, n)
    m.lathe((0, 2.72, -.56), (0, 2.72, -1), [(0, .20), (.08, .20), (.115, .16)], 'trim', T, 10); m.lathe((0, 2.72, -.62), (0, 2.72, -1), [(0, .11), (.07, .11), (.10, .06)], 'black', T, 8)

def arm(m, S, x):
    A, L = S + 'UpperArm', S + 'LowerArm'; X = x * SHX; c = x * 1.27; out = lambda t: math.cos(math.radians(t)) * x   # out: 1 = sisi luar bahu
    def lay(rows, ts, closed): return [[(lambda p: p - V((0, .20 * (p.x - c) * x + (.0 if k < len(rows) - 1 else -.13 * max(0, -out(t))), 0)))(oval(y, c + x * dx, 0, a, b, t, .72)) for t in ts] for k, (y, dx, a, b) in enumerate(rows)]
    N = [360 * i / 12 for i in range(12)]; P = lay([(4.70, -.06, .10, .10), (4.63, -.04, .32, .33), (4.27, .02, .54, .57), (4.06, .04, .57, .60)], N, True); sheet(m, P, .06, 'black', A, (c, 0), True); hoop(m, P[-1], (c, 0, 0), .10, .11, 'trim', A, ch=0)
    brick(m, (c - x * .06, 4.66, 0), (c - x * .06, 4.755, 0), .22, .22, 'trim', A, (0, 0, 1), .15, .15)
    ts = [(-118 + 236 * i / 9) + (0 if x > 0 else 180) for i in range(10)]; Q = lay([(4.14, .03, .50, .53), (3.92, .07, .52, .54), (3.70, .10, .52, .53)], ts, False); sheet(m, Q, .055, 'black', A, (c, 0)); hoop(m, Q[-1], (c, 0, 0), .09, .10, 'trim', A, closed=False, ch=0)
    c = X + x * .03; m.lathe((c, 3.10, 0), (c, 2, 0), [(0, .255), (.05, .27), (.25, .275), (.47, .225)], 'black', L, 10)
    for y, r, h in ((3.07, .275, .09), (2.63, .235, .10)): hoop(m, [(c + r * math.cos(t), y, r * math.sin(t)) for t in [2 * math.pi * i / 10 for i in range(10)]], (c, y, 0), .07, h, 'trim', L, ch=0)

def leg(m, S, x):
    L, F = S + 'LowerLeg', S + 'Foot'; X = x * HIX; c = X + x * .03
    m.lathe((c, 1.06, 0), (c, 0, 0), [(0, .285), (.08, .305), (.28, .315), (.52, .275), (.66, .285)], 'black', L, 10)
    for y, r, h in ((.99, .305, .09), (.44, .285, .10)): hoop(m, [(c + r * math.cos(t), y, r * math.sin(t)) for t in [2 * math.pi * i / 10 for i in range(10)]], (c, y, 0), .07, h, 'trim', L, ch=0)
    W = ((1.54, .15, -.25, .07), (1.36, .27, -.255, .15), (1.10, .26, -.29, .13), (.84, .07, -.345, .05)); sheet(m, [[V((X + w * u, y - .03 * abs(u), z - b * (1 - abs(u)))) for u in (-1, 0, 1)] for y, w, z, b in W], .06, 'trim', L, (X, .6))   # pelat lutut
    G = [[V((X + w * u, max(.05, h * (1 - abs(u) ** 5)), z)) for u in (-1, -.78, -.35, .35, .78, 1)] for z, w, h in ((.30, .235, .34), (.08, .27, .37), (-.16, .29, .355), (-.40, .34, .25))]
    P = [q for r in G for q in r]; n = 6; I = [p + V(((X - p.x) * .10, -.045 if p.y > .06 else 0, 0)) for p in P]; o = len(P); fs = []
    for i in range(3):
        for j in range(n - 1): f = (i * n + j, i * n + j + 1, i * n + n + j + 1, i * n + n + j); fs += [f, tuple(o + v for v in f[::-1])]
        fs += [(i * n + j, i * n + n + j, o + i * n + n + j, o + i * n + j) for j in (0, n - 1)]
    for r in (0, 3 * n): fs += [(r + j, r + j + 1, o + r + j + 1, o + r + j) for j in range(n - 1)]
    m.mesh(P + I, fs, 'black', F); m.tube([G[3][j] + V((0, .01, 0)) for j in range(6)], (.038, .038), 'trim', F, 4)

def claymore(m):
    w = m.weapon('GlowingClaymore', 'claymore', -.95); hw = lambda z: .15 - .06 * (-z - .5) / 2.95
    s = [-.56, -1.4, -2.4, -3.42]; m.blade([(z, -hw(z), hw(z), .017) for z in s] + [(-3.62, -.052, .052, .015), (-3.76, -.008, .008, .006)], 'glow', w)   # tepi menyala: lempeng tipis yang menonjol di kedua mata bilah
    m.blade([(-.30, -.115, .115, .048), (-.50, -.115, .115, .048), (-.62, -hw(-.6) + .028, hw(-.6) - .028, .046)] + [(z, -hw(z) + .028, hw(z) - .028, .044) for z in s[1:]] + [(-3.58, -.032, .032, .034), (-3.68, -.006, .006, .02)], 'steel', w)
    F = [(-.66, .008)]; z = -.74
    for i in range(6): F += [(z, .026), (z - .30, .024), (z - .36, .052), (z - .42, .024)]; z -= .42
    F += [(z - .16, .006)]; m.rings([[(a * .064, b * h, z) for a, b in ((1, -1), (1, 1), (-1, 1), (-1, -1))] for z, h in F], 'glow', w)   # alur rune
    m.box((0, 0, -.19), (0, 0, -.40), .17, .20, 'iron', w, (0, 1, 0), .2, .14, .26)
    for y in (-1, 1):
        m.tube([(0, y * .04, -.27), (0, y * .24, -.35), (0, y * .43, -.475)], [(.062, .062), (.050, .050), (.040, .040)], 'iron', w, 6); d = V((0, y * .19, -.125)).normalized(); q = V((0, y * .43, -.475)) + d * .10; e = V((0, -d.z, d.y))
        for a, b in ((-1, 0), (1, 0), (0, 1), (0, -1)): o = q + d * a * .064 + e * b * .064; hoop(m, [o + V((0, .046 * math.cos(t), .046 * math.sin(t))) for t in [2 * math.pi * (i + .5) / 6 for i in range(6)]], o, .036, .06 if a else .08, 'trim', w, (1, 0, 0), ch=0)
    n = 7; m.lathe((0, 0, -.22), (0, 0, 2), [(0, .070)] + [(.07 + i * 1.35 / n, .068 if i % 2 else .080) for i in range(n + 1)] + [(1.50, .062)], 'leather', w, 6)
    for z in (-.17, .475, 1.20): m.lathe((0, 0, z - .035), (0, 0, z + .035), [(0, .098), (.07, .098)], 'trim', w, 8)
    m.lathe((-.085, 0, 1.345), (1, 0, 1.345), [(0, .07), (.05, .13), (.12, .13), (.17, .07)], 'iron', w, 10); m.rod((0, 0, 1.44), (0, 0, 1.52), .045, 'trim', w, 6)

def pose():   # pose peraga d4 saja: di pose kit lengan kiri menembus zirah dada. Siku kiri keluar, pangkal lengan kiri maju (lengan boleh lepas), pedang sedikit lebih ke depan
    import inspect, skeleton_kit as K; src = inspect.getsource(solve); HOLDS['claymore'] = dict(rh=(.74, 2.76, -1.0), d=(.80, -.56, .08))
    for a, b in (('V((x * .55, -.35, .9))', '(V((-1, -.3, .1)) if x < 0 else V((x * .55, -.35, .9)))'), ('V((x * SHX, 4.04, 0))', 'V((x * SHX, 4.04, 0)) + V((min(x, 0) * .08, 0, min(x, 0) * .36))')): assert a in src; src = src.replace(a, b)
    exec(src, K.__dict__)
def build(m): body(m); claymore(m); pose()
run('d4', 8.0, build)
