import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drowned_kit import *
# Tide Warden (d4): miniboss: mahkota karang, tiang berlentera. Bentuk awal dari drowned_sketch.py (sketsa disetujui user). Senjata: SawfishGreatsword.
U, H, T = 'UpperTorso', 'Head', 'LowerTorso'
rad, cos, sin = math.radians, math.cos, math.sin
CUT = (.02, .24, .08, .36, .14, .03, .30, .12, .40, .06, .20)   # sobekan tepi kain
TORSO = [(2.55, -.02, .871, .66), (2.85, -.10, 1.003, .818), (3.2, -.10, 1.056, .845), (3.65, 0, 1.162, .739), (4.0, .06, 1.214, .66), (4.24, .08, .84, .52)]   # y, z tengah, setengah lebar, setengah tebal: sama dengan body() d4

def lerp(L, q):   # L = [(q, nilai...)] urut naik
    if q <= L[0][0]: return L[0][1:]
    for a, b in zip(L, L[1:]):
        if q <= b[0]: u = (q - a[0]) / (b[0] - a[0]); return tuple(i + (j - i) * u for i, j in zip(a[1:], b[1:]))
    return L[-1][1:]
def oval(t, y, a, b, cz=0, e=.75): g = lambda v: math.copysign(abs(v) ** e, v); return V((a * g(cos(rad(t))), y, cz + b * g(sin(rad(t)))))
def coat(t, y, off): cz, a, b = lerp(TORSO, y); return oval(t, y, a + off, b + off, cz)   # permukaan dada + jarak
def flat(f, pts, R, m, part, up, n=6):   # batang pipih: R = (setengah lebar, setengah tebal ke arah up) per titik
    pts = [V(p) for p in pts]; O = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); x = d.cross(V(up)).normalized(); u = x.cross(d); a, b = R[i]; O.append([p + x * a * cos(t) + u * b * sin(t) for t in [2 * math.pi * (k + .5) / n for k in range(n)]])
    f.rings(O, m, part)
def sheet(f, G, m, part, solid): n = len(G[0]); f.mesh([p for r in G for p in r], [(j * n + i, j * n + i + 1, j * n + n + i + 1, j * n + n + i) for j in range(len(G) - 1) for i in range(n - 1)], m, part, solid)   # kain dari kisi titik
def thorn(f, p, u, L, r, part, up=.16, m='corall'): u = V(u).normalized(); f.tube([p - u * .06, p + u * L * .45, p + u * L * .80 + V((0, up * L * .5, 0)), p + u * L + V((0, up * L * 1.3, 0))], [r, r * .72, r * .38, r * .06], m, part, 5)
def reef(f, p, d, L, r, m, k, s, part=H):   # karang: batang melengkung meruncing, cabang berputar mengelilingi batang
    d = V(d).normalized(); s = (s - d * s.dot(d)).normalized(); q = p + d * L * .5 + s * L * .07; e = p + d * L; f.tube([p - d * .05, q, e, e + d * r * .5] if k > 1 else [p - d * .05, q, e], [r, r * .84, r * .70, r * .34] if k > 1 else [r, r * .86, r * .50], m, part, 5 if k > 1 else 4)
    if k > 1:
        w = d.cross(s); s2 = s * .5 + w * .87; UP = V((0, .35, 0)); reef(f, q - s * r * .2, d * .8 - s + UP, L * .52, r * .62, m, 1, w, part)
        reef(f, e - d * r * .3, d + s * .55 + UP, L * .66, r * .70, m, k - 1, s2, part); reef(f, e - d * r * .3, d - s * .60 + w * .25 + UP, L * .52, r * .66, m, 1, s2, part)

def shoulder(f, J, n):   # bahu cangkang kepiting: tempurung membulat di pusat sendi (aman saat lengan berputar) + dua ruas di bawahnya, terbuka ke arah badan
    x = 1 if n == 'R' else -1; c = J[n][0] + V((x * .02, .02, 0)); P = n + 'pad'; N = 16; ti = rad(16); fw = rad(12)   # fw: tempurung condong ke depan, jadi tetap menutup bahu saat lengan memegang senjata
    def at(ph, th, r=1.0):
        o = cos(ph); rx = .76 if o > 0 else .50; k = r * (1 + .035 * sin(3 * ph + 1) * sin(th) + .02 * sin(5 * ph) * sin(2 * th)); a, b, z = rx * o * sin(th) * k, .70 * cos(th) * k, .84 * sin(ph) * sin(th) * k
        b, z = b * cos(fw) + z * sin(fw), z * cos(fw) - b * sin(fw); return c + V((x * (a * cos(ti) + b * sin(ti)), b * cos(ti) - a * sin(ti), z))
    A = [2 * math.pi * i / N for i in range(N)]; rim = lambda ph: rad(86 + 10 * cos(ph))
    f.rings([[at(p, rim(p) * q, r) for p in A] for q, r in ((.08, 1), (.32, 1.01), (.60, 1), (.86, 1.02))] + [[at(p, rim(p), 1.02 if i % 2 else 1.10) for i, p in enumerate(A)], [at(p, rim(p) * 1.02, .90) for p in A]], 'shell', P)
    f.tube([at(p, rim(p) * .90, 1.035) for p in A + A[:1]], .035, 'corall', P, 4)   # bibir terang tempurung
    for j, (y0, y1, r0, r1) in enumerate(((-.02, -.36, .56, .68), (-.26, -.56, .50, .60))):   # ruas seperti ekor lobster
        B = [rad(-118 + 236 * i / 11) for i in range(12)]; q = lambda p, y, r: c + V((x * r * cos(p) * 1.04, y - .10 * cos(p), r * 1.10 * sin(p)))
        sheet(f, [[q(p, y0 + (y1 - y0) * v, r0 + (r1 - r0) * v ** .6) for p in B] for v in (0, 1)], 'shell', P, .07); f.tube([q(p, y1, r1 + .01) for p in B], .046, 'corall', P, 4)
        for d, L in (((-52, .20), (0, .26), (52, .20)) if j == 0 else ()): p = q(rad(d), (y0 + y1) / 2 - .06, r1 - .02); u = V((x * cos(rad(d)), 0, sin(rad(d)))); thorn(f, p, u + V((0, .1, 0)), L, .075, P)
    for d, h, L, r in ((-78, .84, .32, .10), (-42, .82, .46, .12), (0, .80, .56, .135), (42, .82, .46, .12), (78, .84, .32, .10), (0, .42, .36, .10)):
        p = at(rad(d), rim(rad(d)) * h); u = (p - c); thorn(f, p, V((u.x, max(u.y, 0) * .6 + .16, u.z)), L, r, P)

def hull(P):   # selubung cembung 2D (x, z)
    P = sorted(set((round(p[0], 5), round(p[1], 5)) for p in P)); L = []
    for S in (P, P[::-1]):
        Q = []
        for p in S:
            while len(Q) > 1 and (Q[-1][0] - Q[-2][0]) * (p[1] - Q[-2][1]) - (Q[-1][1] - Q[-2][1]) * (p[0] - Q[-2][0]) <= 0: Q.pop()
            Q.append(p)
        L += Q[:-1]
    return L
def loop(f, y0, tilt, ph, c0, c1, rm, off, n):   # jalur tertutup yang mengencang mengelilingi badan DAN tiang: [(titik, arah luar)]
    Y = lambda t: y0 + tilt * cos(t - rad(ph)); P = []
    for i in range(48):
        t = 2 * math.pi * i / 48; h = f.polar(U, math.degrees(t), Y(t))
        if h: P.append((h[0].x, h[0].z))
    q = c0 + (c1 - c0) * ((Y(rad(122)) - c0.y) / (c1.y - c0.y)); P += [(q.x + rm * cos(a), q.z + rm * sin(a)) for a in [2 * math.pi * i / 12 for i in range(12)]]
    h = [V((a, 0, b)) for a, b in hull(P)]; E = list(zip(h, h[1:] + h[:1])); S = sum((b - a).length for a, b in E); out = []
    for i in range(n):
        s = S * i / n
        for a, b in E:
            if s <= (b - a).length: break
            s -= (b - a).length
        out.append(a + (b - a) * (s / max((b - a).length, 1e-6)))
    R = []
    for i, p in enumerate(out): d = out[(i + 1) % n] - out[i - 1]; u = V((d.z, 0, -d.x)).normalized(); u = u if u.dot(p) > 0 else -u; R.append((V((p.x, Y(math.atan2(p.z, p.x)), p.z)) + u * off, u))
    return R
def links(f, L, r):   # rantai rebah di permukaan: mata rantai miring berselang +-38 derajat
    n = len(L)
    for i in range(n):
        (a, u), (b, _) = L[i], L[(i + 1) % n]; d = b - a; h = d.length * .70; d = d.normalized(); w = d.cross(u).normalized(); q = rad(38 if i % 2 else -38); s = w * cos(q) + u * sin(q); c = (a + b) / 2
        f.tube([c + d * h * i_ + s * r * j_ for i_, j_ in ((-1, 0), (-.55, .85), (.55, .85), (1, 0), (.55, -.85), (-.55, -.85), (-1, 0))], r * .35, 'iron', U, 4)

def outfit(f, t):
    J = body(f, t); lean = rad(LEAN[t]); DN = V((0, -cos(lean), -sin(lean)))   # arah jatuh yang tegak lurus tanah sesudah dada membungkuk
    # ---- lengan & kaki
    for n in 'RL':
        shoulder(f, J, n); _, el, wr, _ = J[n]; A = n + 'arm'; x = 1 if n == 'R' else -1
        f.mesh([(el.x, el.y + y, z) for y, z in ((.16, .26), (.12, .54), (-.02, .46), (-.10, .64), (-.22, .49), (-.32, .57), (-.42, .34))], [tuple(range(7))], 'skind', A, .06)   # sirip siku
        a = (wr - el).normalized(); L = (wr - el).length; f.lathe(el + a * .44, wr, [(0, .40), (.02, .475), (.07, .475), (.09, .435), (L - .60, .385), (L - .58, .42), (L - .53, .42), (L - .51, .36)], 'brass', A, 12)
        cuff(f, J, n, 'coat', -.05, .62, .42)
    # ---- mantel laksamana: satu lembar terbuka di depan, kerah tegak, kelepak, rok berlipit yang jatuh lurus
    OPEN = [(2.60, 40), (3.2, 38), (3.65, 31), (4.24, 17)]; op = lambda y: lerp(OPEN, y)[0]; Ys = (4.24, 4.0, 3.65, 3.2, 2.85, 2.60)
    sheet(f, [[coat(t, y, .11 + .045 * max(0, sin(rad(t)))) for t in [270 + op(y) + (360 - 2 * op(y)) * i / 20 for i in range(21)]] for y in Ys], 'coat', U, .07)
    sheet(f, [[oval(-28 + 236 * i / 12, y, a, b, .10) for i in range(13)] for y, a, b in ((4.10, .98, .62), (4.32, .98, .76), (4.52, 1.04, .90))], 'coat', U, .08)
    f.tube([oval(-28 + 236 * i / 12, 4.54, 1.04, .90, .10) for i in range(13)], .05, 'brass', U, 5)
    for x in (-1, 1):
        E = [coat(270 + x * op(y), y, .14) for y in (4.24, 4.0, 3.65, 3.2, 2.85, 2.62)]; f.tube(E, .05, 'brass', U, 5)
        W = ((4.16, 45), (4.0, 38), (3.72, 31), (3.45, 17), (3.22, 3)); G = [[coat(270 + x * (op(y) + w * v), y, .245 + .03 * v) for v in (0, .5, 1)] for y, w in W]; sheet(f, G, 'coat', U, .06); f.tube([g[-1] for g in G], .042, 'brass', U, 5)
        for y in (3.12, 2.92): p = coat(270 + x * (op(y) + 11), y, .125); u = (p - V((0, y, 0))).normalized(); f.lathe(p, p + u * .09, [(0, .085), (.05, .085), (.09, .04)], 'brass', U, 8)
    def rok(i, v, n=28):
        o = 30 + 5 * v; t = 270 + o + (360 - 2 * o) * i / n; y = 2.74 + (.88 - 2.74) * v; amp = .075 * min(v * 1.6, 1) * (1 if 0 < i < n else 0); k = 1 + amp * (1 if i % 4 in (0, 1) else -1)
        if v == 1: y += CUT[(i * 4) % 11] + max(0, .55 - .30 * abs(i - n / 2)) * .9
        return oval(t, y, (.97 + .23 * v) * k, (.78 + .22 * v) * k, -.02 + .05 * v)
    sheet(f, [[rok(i, v) for i in range(29)] for v in (0, .3, 1)], 'coat', T, .06)
    for i in (0, 28): f.tube([rok(i, v) + V((0, 0, -.02)) for v in (0, .28, .62, .97)], .045, 'brass', T, 5)
    sheet(f, [[oval(270 + 27 * (i / 4 - 1), 2.70 - v * 1.22 + (CUT[(i * 3 + 1) % 11] * .9 if v == 1 else 0), .80 + .10 * v, .80 + .10 * v + .035 * (i % 2) * v, -.03) for i in range(9)] for v in (0, .5, 1)], 'sail', T, .05)
    f.loft([(2.56, 0, -.04, 1.03, .84), (2.60, 0, -.04, 1.07, .88), (2.80, 0, -.04, 1.08, .89), (2.84, 0, -.04, 1.04, .85)], 'woodd', T, 14)
    z = -.93; f.beam((0, 2.70, z + .06), (0, 2.70, z - .07), .46, .40, 'brass', T); f.beam((0, 2.70, z), (0, 2.70, z - .10), .27, .21, 'woodd', T); f.beam((.06, 2.70, z), (.06, 2.70, z - .135), .05, .30, 'brass', T)
    # ---- tiang kapal patah, terikat ke badan oleh tali & rantai yang melingkari keduanya
    c0, c1 = V((-.56, 2.72, 1.10)), V((-1.02, 6.40, .80)); w = (c1 - c0).normalized(); L = (c1 - c0).length; f.lathe(c0, c1, [(0, .17), (.05, .215), (L * .5, .19), (L, .155)], 'wood', U, 9)
    for a, r, h in ((40, .07, .34), (150, .06, .20), (265, .065, .26)): u = V((cos(rad(a)), 0, sin(rad(a)))) * .07; f.lathe(c1 + u - w * .06, c1 + u * .9 + w * h, [(0, r), (h * .5, r * .8), (h + .06, .012)], 'wood', U, 5)   # ujung patah
    for q, m in ((.10, 'iron'), (.62, 'iron'), (.80, 'rope')): v = c0 + w * L * q; f.lathe(v - w * .08, v + w * .08, [(0, .215), (.03, .245), (.13, .245), (.16, .215)], m, U, 9)
    for y0, ph in ((3.78, 100), (3.66, 100)): P = [p for p, _ in loop(f, y0, .16, ph, c0, c1, .20, .04, 21)]; f.tube(P + P[:1], .06, 'rope', U, 4)
    links(f, loop(f, 3.12, .28, 160, c0, c1, .21, .085, 20), .145)
    # palang, layar tergulung, lentera
    y0 = c0 + w * L * .90 + V((0, 0, -.12)); a_, b_ = y0 + V((1.75, .28, .46)), y0 + V((-1.02, .04, -1.20)); u = (b_ - a_).normalized(); B = (b_ - a_).length; f.lathe(a_, b_, [(0, .06), (.7, .11), (B * .62, .115), (B - .1, .075), (B, .04)], 'woodd', U, 8)
    for s in (-1, 1):   # ikatan silang palang di tiang
        e = (w + u * s * .9).normalized(); k = w.cross(u).normalized(); g = e.cross(k).normalized(); c = y0 + V((0, 0, .085)); f.tube([c + g * .235 * cos(q) + k * .215 * sin(q) for q in [2 * math.pi * i / 10 for i in range(11)]], .045, 'rope', U, 5)
    side = u.cross(DN).normalized(); q0, q1 = a_ + u * .10 + DN * .19, a_ + u * 1.62 + DN * .19; ax = q1 - q0
    f.tube([q0 + ax * i / 10 for i in range(11)], [.07, .15, .20, .145, .19, .21, .15, .20, .19, .13, .05], 'sail', U, 7)
    for i in (3, 6): v = q0 + ax * i / 10 - DN * .06; f.lathe(v - u * .04, v + u * .04, [(0, .20), (.04, .235), (.08, .20)], 'rope', U, 8)
    for s0, wd, Lk in ((.10, .52, 1.15), (.52, .38, .72)):   # sobekan layar: lembar berlipat yang jatuh lurus
        sheet(f, [[q0 + ax * s0 + u * wd * (i / 5) * (1 - .34 * v) + DN * (.10 + (Lk - CUT[(i * 3 + 2) % 11] * 1.25 * (Lk / 1.15)) * v) + side * .035 * sin(i * 1.9 + s0 * 9) for i in range(6)] for v in (0, .5, 1)], 'sail', U, .045)
    l = b_ - u * .16 + DN * .07; chain(f, [l, l + DN * .26], .07); o = l + DN * .28; at = lambda q: o + DN * q
    f.lathe(at(0), at(.30), [(0, .03), (.05, .06), (.10, .07), (.14, .19), (.24, .29), (.28, .29), (.30, .22)], 'brass', U, 8); f.lathe(at(.29), at(.72), [(0, .15), (.10, .19), (.32, .19), (.43, .15)], 'glow', U, 8); f.lathe(at(.71), at(.84), [(0, .22), (.02, .28), (.08, .28), (.13, .16)], 'brass', U, 8)
    k = V((1, 0, 0)); g = DN.cross(k).normalized()
    for i in range(4): q = math.pi / 4 + i * math.pi / 2; v = (k * cos(q) + g * sin(q)) * .235; f.rod(at(.27) + v, at(.73) + v, .028, 'brass', U, 5)
    # ---- jenggot rumput laut: tiga lapis helai tebal, jatuh di depan perut
    def helai(x, y, z, L, wd, m, lay, i):
        P = []
        for j in range(6):
            v = j / 5; yy = y - L * v; xx = x * (1 - .25 * v) + .045 * sin(j * 1.5 + i * 2.1) * v; h = f.ray(U, (xx, yy, -3), (xx, yy, 0)); zz = z - .16 * sin(min(v * 2.2, 1.57)); P.append((xx, yy, min(zz, h[0].z - .20 + .13 * (4.2 - yy)) - lay * min(v * 4, 1) if h else zz - lay * min(v * 4, 1)))
        for j in range(1, 5): P[j] = (P[j][0], P[j][1], min(P[j][2], (P[j - 1][2] + P[j + 1][2]) / 2))
        flat(f, P, [(wd * a, .05 * b) for a, b in ((.75, .9), (1.02, 1.3), (1.02, 1.3), (.82, 1.1), (.52, .9), (.06, .3))], m, H, (x * .7, 0, -1), 5)
    dagu = lambda x: -.12 - .47 * math.sqrt(max(1 - (x / .47) ** 2, 0))
    for i, (x, L) in enumerate(((-.40, .80), (-.25, 1.08), (-.08, 1.17), (.09, 1.22), (.26, 1.04), (.41, .84))): helai(x, 4.38, dagu(x), L, .125, 'kelp', 0, i)
    for i, (x, L) in enumerate(((-.33, .62), (-.17, .86), (0, .94), (.18, .82), (.34, .58))): helai(x, 4.405, dagu(x) - .02, L, .11, 'kelpl' if i % 2 else 'kelp', .075, i + 7)
    for x in (-1, 1): helai(x * .47, 4.62, -.22, .62, .10, 'kelp', 0, 3 + x); helai(x * .49, 4.60, -.02, .50, .09, 'kelpl', 0, 5 + x)
    hair(f, [(20, .62), (48, .70), (75, .66), (105, .72), (132, .68), (160, .62)], w=.24)
    # ---- mahkota karang di gelang kuningan
    f.loft([(5.10, 0, .02, .53, .575), (5.13, 0, .02, .56, .605), (5.25, 0, .03, .56, .605), (5.28, 0, .03, .53, .575)], 'brass', H, 18)
    for i, (a, L, r, m, k) in enumerate(((270, .26, .085, 'corall', 2), (242, .34, .10, 'coral', 3), (298, .33, .10, 'coral', 3), (212, .40, .11, 'coral', 3), (328, .42, .11, 'coral', 3), (182, .28, .085, 'corall', 2), (358, .28, .085, 'corall', 2), (145, .30, .09, 'coral', 2), (35, .30, .09, 'coral', 2), (90, .26, .08, 'corall', 2))):
        p = oval(a, 5.26, .51, .555, .03); u = V((cos(rad(a)), 0, sin(rad(a)))); s = V((-u.z, 0, u.x)) * (1 if i % 2 else -1); reef(f, p, V((0, 1, 0)) + u * .34, L, r, m, k, s)
    for a in (256, 284, 228, 312): p = oval(a, 5.19, .56, .605, .03); u = V((cos(rad(a)), 0, sin(rad(a)))); f.lathe(p - u * .02, p + u * .05, [(0, .055), (.04, .045), (.07, .015)], 'tooth', H, 7)
    # ---- teritip & rumput laut di punggung
    T4 = [(f.polar(U, 62 + a, 3.42 + y), r) for a, y, r in ((0, 0, .13), (9, .09, .10), (-8, -.09, .105), (4, -.17, .085))]; [f.cone((h[0] + h[1] * .02, h[1]), r * 1.15, r * 1.05, 'barn', False) for h, r in T4]; [f.hang((h[0] + h[1] * .05, h[1]), L, w_, m, .03) for h, L, w_, m in ((f.polar(U, 38, 3.50), 1.2, .22, 'kelp'), (f.polar(U, 90, 3.56), .9, .18, 'kelpl'))]

def melee(f):
    p, plate, ring, grip, anchor, crust, sect, spike, d, e, s, g, W = weapon_tools(f)
    # B: moncong hiu gergaji raksasa jadi pedang besar. Pangkal kuningan, gagang berlilit tali miring
    f.lathe(p(-1.40), p(-1.10), [(0, .07), (.04, .16), (.13, .215), (.21, .20), (.25, .14), (.30, .16)], 'brass', W, 8); f.rod(p(-1.14), p(.50), .115, 'woodd', W, 6)
    N = 8; f.rings([[p(-1.09 + 1.47 * j / (2 * N) + .035 * cos(q), (.128 if j % 2 == 0 else .172) * sin(q), (.128 if j % 2 == 0 else .172) * cos(q)) for q in [2 * math.pi * i / 8 for i in range(8)]] for j in range(2 * N + 1)], 'rope', W)
    f.lathe(p(.36), p(.70), [(0, .17), (.04, .22), (.12, .20), (.22, .20), (.30, .25), (.34, .21)], 'brass', W, 8)
    # tulang pipih: rusuk tengah tebal, tepi tipis, ujung membulat
    w = lambda a: lerp([(.60, .23), (.95, .27), (2.5, .215), (4.2, .165), (4.55, .145)], a)[0]
    f.rings([[p(a, b * q, c * h) for b, c in ((-1, .25), (-.45, 1), (.45, 1), (1, .25), (1, -.25), (.45, -1), (-.45, -1), (-1, -.25))] for a, q, h in ((.60, w(.6), .12), (.95, w(.95), .125), (2.5, w(2.5), .10), (4.2, w(4.2), .075), (4.55, .145, .065), (4.72, .10, .05), (4.80, .04, .03))], 'barn', W)
    for i in range(10):   # gigi: pipih, berakar di tulang, sedikit condong ke ujung, makin pendek; dua sisi berselang
        for c in (-1, 1):
            a = 1.06 + i * .378 + (.07 if c > 0 else 0); q = w(a); h = .34 - .016 * i; R = lambda a, b, u, t: [p(a - u, c * b, 0), p(a, c * b, t), p(a + u, c * b, 0), p(a, c * b, -t)]
            f.rings([R(a, q - .06, .085, .055), R(a + .025, q + h * .45, .055, .036), R(a + .085, q + h, .008, .006)], 'tooth', W)
    for c in (-1, 1):   # alur kabut tipis di rusuk tengah
        z = lambda a: lerp([(.95, .125), (2.5, .10), (4.2, .075)], a)[0]; q = (1.0, 2.4, 3.9); f.mesh([p(a, b, c * (z(a) + .004)) for a, h in zip(q, (.02, .046, .012)) for b in (-h, h)], [(0, 1, 3, 2), (2, 3, 5, 4)], 'woodd', W, .02)
        for a0, a1 in ((1.06, 1.80), (1.88, 2.50), (2.58, 3.18), (3.26, 3.82)): m = (a0 + a1) / 2; f.mesh([p(a, b, c * (z(a) + .022)) for a, b in ((a0, 0), (m, -.027), (a1, 0), (m, .027))], [(0, 1, 2, 3)], 'glow', W, .02)
    for c in (-1, 1):   # pelindung = capit kepiting: lengan, telapak gembung, dua jari melengkung ke arah ujung
        flat(f, [p(.52, c * .10), p(.50, c * .30), p(.52, c * .46), p(.62, c * .62), p(.76, c * .72)], [(.09, .09), (.085, .085), (.13, .11), (.17, .125), (.13, .10)], 'shell', W, s, 8)
        flat(f, [p(.70, c * .74), p(.92, c * .86), p(1.14, c * .84), p(1.32, c * .70)], [(.11, .09), (.095, .075), (.06, .05), (.01, .01)], 'shell', W, s, 6); flat(f, [p(.70, c * .60), p(.88, c * .58), p(1.02, c * .61), p(1.14, c * .68)], [(.07, .07), (.055, .055), (.035, .035), (.008, .008)], 'corall', W, s, 6)
    crust([(.84, .12, .12, .07)])

HOLDS['melee'] = dict(rh=(.42, 2.66, -1.42), d=(.90, -.30, -.14), e=(-.30, -.90, .0))
run('d4', 8.0, outfit, dict(SawfishGreatsword=(melee, 'melee', -.68)))
