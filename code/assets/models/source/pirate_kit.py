"""Kit bersama model Pirate d1-d4 (R15), gaya AVATAR ROBLOX (acuan 4 gambar user, 2026-12-25; vault Ref_Enemy_Roblox_Avatar_Style):
kepala silinder klasik, wajah datar seperti decal, badan gempal & halus, baju ketat, detail dari aksesori tebal (pelindung bahu berlapis, sarung tangan, bot, jubah), warna gelap bergaris tepi.
   python pirate_d1.py [folder render]   -> ../Pirate_d1.{blend,glb,json} + render & lembar di folder itu
Badan digambar TEGAK DIAM. Depan = -z, satuan rig (tinggi 5,457). Semua baju dihitung dari profil badan (prof): tp(f, sudut, y, tebal) = titik di atas permukaan badan; 270 = depan, 0 = kanan."""
import math
import drowned_kit as DK
from drowned_kit import *
from pirate_tex import NAMES, GRID
import skeleton_kit as SK
DK.SPECIES, DK.NAMES, DK.GRID, SK.GLOW = 'Pirate', NAMES, GRID, (1, .42, .08, 1)
FAT.update(d1=.90, d2=1.04, d3=.90, d4=1.14); LEAN.update(d1=5, d2=6, d3=3, d4=5); SX.update({t: 1.24 * k + .02 for t, k in FAT.items()}); HX.update({t: .46 * k for t, k in FAT.items()})
U, H, T = 'UpperTorso', 'Head', 'LowerTorso'; TAU = 2 * math.pi; EB = .58   # EB = kebulatan badan (1 = elips, .3 = kotak)
sgn = lambda v, e: math.copysign(abs(v) ** e, v)
mix = lambda a, b, t: a + (b - a) * t
def lerp(P, q):   # P = [(q, nilai)] menaik
    for (a, x), (b, y) in zip(P, P[1:]):
        if q <= b: return x + (y - x) * max(0, q - a) / (b - a)
    return P[-1][1]
def sm(R, sub=3):   # baris angka kasar -> lengkung halus (Catmull-Rom)
    Q = [R[0]] + list(R) + [R[-1]]; o = []
    for i in range(1, len(Q) - 2):
        for j in range(sub): t = j / sub; o.append(tuple((2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) / 2 for a, b, c, d in zip(*Q[i - 1:i + 3])))
    return o + [tuple(R[-1])]
smooth = lambda P, sub=3: [V(p) for p in sm([tuple(p) for p in P], sub)]
def rg(f, rows, m, part, n=24, e=EB, cx=0, cz=0): f.rings([[(cx + a * sgn(math.cos(t), e), y, cz + b * sgn(math.sin(t), e)) for t in [TAU * i / n for i in range(n)]] for y, a, b in rows], m, part)
def cs(q, e=EB): p = 2 / e; c, d = math.cos(q), math.sin(q); r = (abs(c) ** p + abs(d) ** p) ** (-1 / p); return c * r, d * r
def sheet(f, G, m, part, solid=.05): n = len(G[0]); f.mesh([p for r in G for p in r], [(j * n + i, j * n + i + 1, j * n + n + i + 1, j * n + n + i) for j in range(len(G) - 1) for i in range(n - 1)], m, part, solid)
# ---------- badan
PA = [(.6, 1.02), (1.5, .97), (2.0, .92), (2.3, .87), (2.5, .83), (3.0, .81), (3.5, .87), (3.9, .92), (4.06, .90), (4.16, .80), (4.22, .62), (4.27, .30)]; PB = [(.6, .60), (1.5, .54), (2.0, .49), (2.3, .47), (2.5, .46), (3.0, .46), (3.5, .49), (3.9, .49), (4.06, .46), (4.16, .39), (4.22, .29), (4.27, .15)]
prof = lambda y: (lerp(PA, y), lerp(PB, y))
def tp(f, a, y, o=0): c, d = cs(math.radians(a)); A, B = prof(y); return V(((A * f.fat + o) * c, y, (B * f.fat + o) * d))
def tn(f, a, y): e = 4; u = tp(f, a + e, y) - tp(f, a - e, y); n = u.cross(V((0, 1, 0))).normalized(); return n if n.dot(V((math.cos(math.radians(a)), 0, math.sin(math.radians(a))))) > 0 else -n
def shell(f, ys, a0, a1, o, m, part, n=22, th=.07, flare=0, wave=0, waves=5, hem=None, trim=None, tr=.032, top=False):   # baju mengikuti badan, tepi bergaris; a0..a1 = busur yang tertutup
    G = []; N = len(ys) - 1
    for j, y in enumerate(ys):
        u = j / N; r = [tp(f, mix(a0, a1, i / n), y, o + flare * u * u + wave * u * math.sin(waves * TAU * i / n)) + V((0, hem(i / n) * (j == N) if hem else 0, 0)) for i in range(n + 1)]; G.append(r)
    sheet(f, G, m, part, th)
    if trim:
        if a1 - a0 < 359: [f.tube([r[e] for r in G], tr, trim, part, 5) for e in (0, -1)]
        f.tube(G[-1], tr, trim, part, 5)
        if top: f.tube(G[0], tr, trim, part, 5)
    return G
def ring(f, y, h, o, m, part, tilt=0, bev=.02): f.rings([[tp(f, a, y, o + q) + V((0, d + tilt * math.cos(math.radians(a)), 0)) for a in range(0, 360, 15)] for d, q in ((-h / 2, -.06), (-h / 2, -bev), (-h / 2 + bev, 0), (h / 2 - bev, 0), (h / 2, -bev), (h / 2, -.06))], m, part)   # sabuk / lilitan
def strap(f, path, w, m, o=.07, part=U, sub=3, th=.05): Q = sm(path, sub); sheet(f, [[tp(f, a, y + g * w / 2, o) for g in (-1, -.4, .4, 1)] for a, y in Q], m, part, th)
def button(f, a, y, r, m, o, part=U, L=.05): p, n = tp(f, a, y, o), tn(f, a, y); f.lathe(p - n * .03, p + n * L, [(0, r), (.03 + L * .5, r * .95), (.03 + L * .85, r * .7), (.03 + L, r * .25)], m, part, 12)
def buckle(f, y, w, h, m, o, part=T, a=270, r=.034): p, n = tp(f, a, y, o + .03), tn(f, a, y); x = n.cross(V((0, 1, 0))).normalized(); q = lambda i, j: p + x * i * w / 2 + V((0, j * h / 2, 0)); f.tube([q(-.7, -1), q(-1, -.6), q(-1, .6), q(-.7, 1), q(.7, 1), q(1, .6), q(1, -.6), q(.7, -1), q(-.7, -1)], r, m, part, 7); f.tube([q(0, 0), q(1, 0)], r * .7, m, part, 6)
HR = .53
def body(f, t, skin, pants, hair, torso=None, arm=None, fore=None, hand=None, puff=0, mouth=True):   # torso / arm / fore / hand = bahan bila tertutup baju; puff = celana mengembung
    k = f.fat = FAT[t]; J = {}; ys = [2.50, 2.7, 3.0, 3.25, 3.5, 3.75, 3.9, 4.0, 4.06, 4.12, 4.16, 4.19, 4.22, 4.25, 4.27]
    f.rings([[tp(f, a, y) for a in range(0, 360, 12)] for y in ys], torso or skin, U); rg(f, [(4.10, .27, .27), (4.40, .27, .27)], skin, U, 20, 1)
    rg(f, sm([(2.02, .50 * k, .30 * k), (2.07, .72 * k, .42 * k), (2.2, .86 * k, .46 * k), (2.45, .84 * k, .455 * k), (2.72, .78 * k, .43 * k)], 2), pants, T)
    rg(f, sm([(4.285, .24, .24), (4.295, .40, .40), (4.345, .495, .495), (4.45, HR, HR), (4.9, HR, HR), (5.29, HR, HR), (5.39, .495, .495), (5.445, .40, .40), (5.457, .24, .24)], 2), skin, H, 30, 1)
    face(f, hair, mouth)
    for n, x in (('R', 1), ('L', -1)):
        X = x * SX[t]; s0, el, wr, g = [V((X, y, 0)) for y in (SHY, ELY, WRY, WRY - .30 * k ** .5)]; J[n] = (s0, el, wr, g); A = n + 'arm'
        rg(f, [(y, r * k, r * k) for y, r in sm([(4.235, .10), (4.215, .21), (4.14, .30), (3.95, .35), (3.6, .345), (3.25, .315), (3.13, .27), (3.08, .18)], 2)], arm or skin, A, 20, .7, X)
        rg(f, [(y, r * k, r * k) for y, r in sm([(3.29, .18), (3.23, .26), (3.05, .315), (2.75, .315), (2.45, .275), (2.32, .22)], 2)], fore or skin, A, 20, .7, X); fist(f, X, x, wr, g, hand or skin, A)
        L = x * HX[t]; J[n + 'k'] = (V((L, 2.3, 0)), V((L, 1.27, 0)), V((L, .30, 0))); p = puff
        rg(f, [(y, r * k, r * k) for y, r in sm([(2.40, .24), (2.32, .36), (2.1, .41 + p * .3), (1.7, .41 + p), (1.4, .40 + p), (1.24, .37 + p * .7), (1.17, .27)], 2)], pants, n + 'leg', 20, .72, L)
    return J
def fist(f, X, x, wr, g, m, A):   # kepalan gemuk: telapak + 4 jari + jempol
    k = f.fat; q = lambda a, y, z: V((X + x * a * k, y, z * k)); y = g.y
    f.rings([[q(o + a * sgn(math.cos(t), .7), yy, b * sgn(math.sin(t), .7)) for t in [TAU * i / 18 for i in range(18)]] for yy, o, a, b in sm([(wr.y + .10, 0, .20, .20), (wr.y - .02, .01, .225, .235), (y + .10 * k, .05, .20, .27), (y - .04 * k, .06, .17, .27), (y - .12 * k, .06, .10, .23)], 2)], m, A)
    for i in range(4): z = (i - 1.5) * .132; r = (.068, .073, .072, .064)[i] * k; f.tube(smooth([q(.16, y + .12 * k, z), q(.235, y - .06 * k, z), q(.12, y - .205 * k, z), q(-.08, y - .20 * k, z), q(-.20, y - .07 * k, z), q(-.16, y + .06 * k, z)], 2), [r * v for v in (.6, .95, 1, 1, 1, 1, 1, 1, 1, .9, .55)][::1], m, A, 7)
    f.tube(smooth([q(.02, wr.y - .02, -.20), q(-.12, y + .16 * k, -.29), q(-.225, y + .04 * k, -.23), q(-.235, y - .03 * k, -.08)], 2), [v * k for v in (.05, .08, .088, .088, .085, .075, .045)], m, A, 7)
def fz(x, o=0, r=HR): return -math.sqrt(max(r * r - x * x, .01)) - o
def decal(f, xs, lo, hi, m, o=.0, th=.06):   # gambar datar menempel di muka silinder: kolom x dengan batas bawah & atas
    sheet(f, [[(x, h(x), fz(x, o)) for x in xs] for h in (lo, hi)], m, H, th)
def face(f, hair, mouth=True, eye=4.90):   # mata oval kecil, alis tajam, mulut segaris (seperti face decal Roblox)
    for s in (-1, 1):
        c, a, b = s * .165, .058, .098; xs = [c + a * math.sin(math.pi * (i / 10 - .5)) * .995 for i in range(11)]; w = lambda x: b * math.sqrt(max(1 - ((x - c) / a) ** 2, .003)); decal(f, xs, lambda x: eye - w(x), lambda x: eye + w(x), 'pupil')
        c2 = c + .016; xs = [c2 + .017 * math.sin(math.pi * (i / 6 - .5)) * .99 for i in range(7)]; w2 = lambda x: .024 * math.sqrt(max(1 - ((x - c2) / .017) ** 2, .01)); decal(f, xs, lambda x: eye + .042 - w2(x), lambda x: eye + .042 + w2(x), 'white', .024, .05)
        xs = [s * (.045 + .265 * i / 8) for i in range(9)]; u = lambda x: (abs(x) - .045) / .265; mid = lambda x: eye + .098 + .125 * u(x) - .075 * u(x) ** 3; h = lambda x: .038 * (1 - .75 * u(x) ** 2); decal(f, xs, lambda x: mid(x) - h(x), lambda x: mid(x) + h(x), hair, .012, .07)
    if mouth: xs = [-.13 + .26 * i / 10 for i in range(11)]; mid = lambda x: 4.60 - 2.6 * (x + .01) ** 2; decal(f, xs, lambda x: mid(x) - .014, lambda x: mid(x) + .014, 'pupil')
def shin(f, J, n, m, r=.33): X = J[n + 'k'][0].x; k = f.fat; rg(f, [(1.33, .22 * k, .22 * k), (1.25, r * k, r * k), (.6, r * k, r * k), (.33, r * .9 * k, r * .9 * k)], m, n + 'leg', 20, .72, X)
def boot(f, J, n, m, top=1.05, trim='leatherl', sole='black', straps=(), r=.37):   # bot gemuk membulat: betis, bibir, telapak, sol tebal
    k = f.fat; X = J[n + 'k'][0].x; A = n + 'leg'; rg(f, [(y, q * k, q * k) for y, q in sm([(top, r + .035), (top - .12, r + .03), (.62, r - .02), (.42, r - .015), (.28, r)], 2)], m, A, 22, .72, X)
    rg(f, [(top - .13, (r + .02) * k, (r + .02) * k), (top - .11, (r + .075) * k, (r + .075) * k), (top + .02, (r + .09) * k, (r + .09) * k), (top + .045, (r + .06) * k, (r + .06) * k), (top + .02, (r - .02) * k, (r - .02) * k)], trim, A, 22, .72, X)
    def last(R, m_, e=.75): f.rings([[(X + w * k * sgn(math.cos(q), e), mix(lo, hi, .5 + .5 * sgn(math.sin(q), e)), z * k) for q in [TAU * i / 22 for i in range(22)]] for z, w, lo, hi in sm(R, 2)], m_, A)
    f.only({'R': 'Right', 'L': 'Left'}[n] + 'Foot'); last([(.40, .20, .08, .22), (.36, .33, .06, .36), (.15, .375, .05, .48), (-.12, .385, .05, .47), (-.42, .40, .05, .36), (-.62, .36, .06, .29), (-.72, .22, .08, .20)], m)
    rg(f, [(0, 0, 0)] and [(0.0, .385 * k, .545 * k), (.03, .425 * k, .585 * k), (.10, .425 * k, .585 * k), (.125, .385 * k, .545 * k)], sole, A, 26, .72, X, -.155 * k); f.only(None)
    for y in straps: rg(f, [(y - .055, (r - .02) * k, (r - .02) * k), (y - .045, (r + .035) * k, (r + .035) * k), (y + .045, (r + .035) * k, (r + .035) * k), (y + .055, (r - .02) * k, (r - .02) * k)], trim, A, 22, .72, X); f.beam((X, y, -(r + .02) * k), (X, y, -(r + .085) * k), .15, .15, 'brass', A)
# ---------- lengan
def cyl(f, X, rows, m, A, n=18, e=.72): rg(f, [(y, r * f.fat, r * f.fat) for y, r in rows], m, A, n, e, X)
def cuff(f, J, n, y0, y1, r0, r1, m, trim=None):   # manset / sarung lengan berbibir
    X = J[n][0].x; A = n + 'arm'; cyl(f, X, [(y0, r0 - .06), (y0 + .01, r0 - .015), (y0 + .04, r0)] + [(mix(y0, y1, i / 4), mix(r0, r1, (i / 4) ** 1.5)) for i in (1, 2, 3)] + [(y1, r1), (y1 + .015, r1 - .03), (y1 - .03, r1 - .08)], m, A)
    if trim: cyl(f, X, [(y1 - .035, r1 - .02), (y1 - .02, r1 + .03), (y1 + .03, r1 + .03), (y1 + .045, r1 - .02)], trim, A)
def sleeve(f, J, n, y0, y1, m, puff=.05, pf=0):   # lengan baju membulat dari bahu sampai y1
    X = J[n][0].x; R = [(4.27, .10), (4.25, .25), (4.16, .35 + puff * .6), (3.9, .36 + puff), (3.5, .35 + puff), (3.22, .33 + puff * .6)]; cyl(f, X, sm([r for r in R if r[0] > y1 + .08] + [(y1 + .04, .345 + puff * .5), (y1, .30)], 2), m, n + 'arm', 22, .75)
def pauldron(f, J, n, m, trim, L=3, r=.43, y=4.12, step=.27, studs=None):   # pelindung bahu berlapis: kubah + lempeng bertumpuk, tiap tepi bergaris
    x = 1 if n == 'R' else -1; X = J[n][0].x + x * .045; f.only({'R': 'Right', 'L': 'Left'}[n] + 'UpperArm'); A = n + 'arm'
    for i in reversed(range(L)):
        q = r + .035 * (L - 1 - i) - .02 * i; b = y - step * (i + .55); R = [(b, q - .07), (b, q + .03), (b + step * .5, q + .02), (b + step * 1.02, q - .04), (b + step * 1.06, q - .12)] if i else sm([(b, q - .05), (b + .02, q + .035), (y + .02, q), (y + .17, q * .80), (y + .25, q * .52), (y + .275, q * .16)], 2)
        cyl(f, X, R, m, A, 20, .8); cyl(f, X, [(b - .035, q - .02), (b - .025, q + .055), (b + .025, q + .055), (b + .035, q - .02)], trim, A, 16, .8)
        if studs and i < L: [f.lathe((X + q * f.fat * cs(math.radians(a), .8)[0], b + step * .42, q * f.fat * cs(math.radians(a), .8)[1]), (X + (q + .09) * f.fat * cs(math.radians(a), .8)[0], b + step * .42, (q + .09) * f.fat * cs(math.radians(a), .8)[1]), [(0, .05), (.04, .045), (.075, .015)], studs, A, 9) for a in [(-90 + j * 45) if x > 0 else (90 + j * 45) for j in range(5)]]
    f.only(None)
# ---------- kepala
def dome(f, m, y=5.12, r=.565, knot=None, L=.6):   # ikat kepala: kubah halus + pita dahi + simpul & dua ekor
    tl = lambda t: -.05 * math.sin(t); R = sm([(y, r - .01), (y + .16, r), (5.40, r - .035), (5.52, .42), (5.575, .24), (5.59, .06)], 3)
    f.rings([[(q * math.cos(t), yy + tl(t) * (yy < 5.3), q * math.sin(t)) for t in [TAU * i / 26 for i in range(26)]] for yy, q in R], m, H); f.rings([[((r + o) * math.cos(t), y + d + tl(t), (r + o) * math.sin(t)) for t in [TAU * i / 26 for i in range(26)]] for d, o in ((-.075, -.05), (-.07, .02), (-.04, .04), (.07, .04), (.10, .02), (.10, -.05))], m, H)
    c = V((.16 * (knot or 1), y - .02, r + .05)); orb(f, c, .115, m, H)
    for dx, l in ((-.08, L), (.10, L * .75)): P = smooth([c + V((dx * q * 1.6, -l * q, .05 * math.sin(3 * q) + .02)) for q in (0, .3, .65, 1)], 2); ribbon(f, P, V((0, 0, 1)), [.07, .10, .12, .13, .13, .12, .05], .035, m, H)
def ribbon(f, P, nrm, W, th, m, part):   # pita / helai pipih berpenampang elips; W = setengah lebar per titik
    n = len(P) - 1; R = []; N = V(nrm)
    for i, p in enumerate(P): d = (P[min(i + 1, n)] - P[max(i - 1, 0)]).normalized(); x = d.cross(N).normalized(); u = x.cross(d); R.append([p + x * W[i] * math.cos(t) + u * min(th, W[i]) * math.sin(t) for t in [TAU * j / 8 for j in range(8)]])
    f.rings(R, m, part)
def orb(f, c, r, m, part, n=10): f.rings([[V(c) + V((r * math.sin(q) * math.cos(t), r * math.cos(q), r * math.sin(q) * math.sin(t))) for t in [TAU * i / n for i in range(n)]] for q in [math.pi * (.04 + .92 * j / 7) for j in range(8)]], m, part)
Fig.orb_ = lambda f, c, r, m, part: orb(f, c, r, m, part, 10)
def lock(f, a, y, L, r, m, out=.03, curl=.10, R=HR):   # gumpal rambut gemuk meruncing
    q = math.radians(a); d = V((math.cos(q), 0, math.sin(q))); P = smooth([d * (R - .02) + V((0, y + .05, 0)), d * (R + out) + V((0, y - L * .35, 0)), d * (R + out + .01) + V((0, y - L * .72, 0)), d * (R + out + curl) + V((0, y - L, 0))], 2); f.tube(P, [r * v for v in (.55, .9, 1, .98, .85, .55, .12)], m, H, 8)
def beard(f, m, L, r=.135, mus=True):   # brewok: cangkang halus di rahang + gumpal jenggot gemuk (x, panjang) + kumis
    N = 24; vs = []; R_ = HR + .035; top = lambda a: 4.60 + .30 * abs(math.cos(a)) ** 4
    for q, w in ((0, -.02), (.12, .02), (.5, .035), (.85, .0), (1, -.12)):
        for i in range(N + 1): a = math.radians(182 + 176 * i / N); y = mix(top(a), 4.24, q); vs.append(((R_ + w) * math.cos(a), y, (R_ + w) * math.sin(a)))
    f.mesh(vs, [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(4) for i in range(N)], m, H, .07)
    for x, l in L: z = fz(x, .0); P = smooth([(x * .92, 4.50, z + .02), (x, 4.50 - l * .35, z - .05), (x * .96, 4.50 - l * .7, z - .04), (x * .80, 4.50 - l, z + .02)], 2); f.tube(P, [r * v for v in (.6, .95, 1.05, 1.05, .9, .6, .14)], m, H, 8)
    if mus: [f.tube(smooth([(s * .0, 4.655, fz(0, .05)), (s * .13, 4.67, fz(.13, .07)), (s * .27, 4.60, fz(.27, .07)), (s * .37, 4.48, fz(.37, .06))], 2), [.050, .066, .075, .075, .066, .048, .014], m, H, 8) for s in (-1, 1)]
def hat(f, m, trim, R, pin, lift, crown=.42, y=5.20, band=None):   # topi lebar, satu sisi pinggirannya terlipat ke atas (sudut pin)
    N = 34; rows = []
    for q in (0, .15, .35, .6, .82, 1):
        r = []
        for i in range(N): a = TAU * i / N; c = max(0, math.cos(a - math.radians(pin))) ** 1.5; s = q * R; r.append(V((math.cos(a) * (.50 + s * (1 - .60 * c)), y + c * lift * q ** 1.25 - .10 * q * q * (1 - c), math.sin(a) * (.50 + s * (1 - .60 * c)))))
        rows.append(r)
    f.mesh([p for r in rows for p in r], [(j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i) for j in range(5) for i in range(N)], m, H, .075); f.tube(rows[-1] + rows[-1][:1], .048, trim, H, 6)
    rg(f, sm([(y - .07, .545, .545), (y + .06, .57, .57), (y + .24, .56, .56), (y + crown * .84, .50, .50), (y + crown * .97, .38, .38), (y + crown, .12, .12)], 3), m, H, 26, 1)
    if band: rg(f, [(y + .045, .54, .54), (y + .055, .60, .60), (y + .17, .597, .597), (y + .18, .54, .54)], band, H, 26, 1)
    return rows
def plume(f, p, D, L, m, w=.17):   # bulu topi halus berbentuk daun melengkung
    p = V(p); D = V(D).normalized(); s = V((0, 1, 0)); n = 16; side = D.cross(s); C = [p + D * L * (.25 * q + .75 * q * q) + s * L * (.62 * math.sin(q * 2.35) - .22 * q * q) for q in [i / n for i in range(n + 1)]]
    ribbon(f, C, side, [max(.02, w * math.sin(math.pi * min(1, i / n * .93 + .05)) ** .8 * (1.15 - .3 * i / n)) for i in range(n + 1)], .045, m, H); [f.tube([c + side * g * .05 for c in C[1:-1]], [.020 * (1 - .7 * i / n) for i in range(n - 1)], 'linend', H, 6) for g in (-1, 1)]
def patch(f, s, m='black'):
    xs = [s * .165 + .125 * math.sin(math.pi * (i / 10 - .5)) for i in range(11)]; c = s * .165; w = lambda x: math.sqrt(max(1 - ((x - c) / .126) ** 2, .02)); decal(f, xs, lambda x: 4.89 - .135 * w(x), lambda x: 4.93 + .055 * w(x), m, .045, .09)
    tl = lambda a: 4.95 + .07 * math.cos(a) * -s * 1.0; f.tube([((HR + .012) * math.cos(a), tl(a), (HR + .012) * math.sin(a)) for a in [TAU * i / 26 for i in range(27)]], .026, m, H, 5)
def cape(f, y0, y1, w0, w1, z0, z1, m, lining, trim, x0=0, waves=3.5):   # jubah punggung halus: luar + lapisan dalam + garis tepi
    G = []; n = 18
    for j in range(8): u = j / 7; w = mix(w0, w1, u ** .8); G.append([V((x0 + w * (2 * i / n - 1), mix(y0, y1, u) - .10 * (abs(2 * i / n - 1) ** 2) * (1 - u) * 1.2, mix(z0, z1, u ** 1.3) - .16 * abs(2 * i / n - 1) ** 3 * (1 - .4 * u) + .055 * u * math.sin(waves * TAU * i / n))) for i in range(n + 1)])
    sheet(f, G, m, U, .05); sheet(f, [[p + V((0, .0, -.05)) for p in r] for r in G], lining, U, .04); f.tube([r[0] for r in G] + G[-1][1:-1] + [r[-1] for r in G[::-1]], .036, trim, U, 5); return G
# ---------- senjata
def tools(f):   # -> p(sepanjang, ke mata, samping), grip, edge
    p, plate, ring, *_ = weapon_tools(f); W = 'wpn'
    def grip(a0, a1, r, m='rope', st=.11): n = max(2, round((a1 - a0) / st)); h = (a1 - a0) / n; f.lathe(p(a0), p(a1), [(0, r * .8)] + [q for i in range(n) for q in ((h * (i + .5), r), (h * (i + 1), r * .84))], m, W, 10)
    def edge(rows, m='steel', me=None):   # bilah: (a, punggung, mata, setengah tebal); mata menipis; me = bahan sisi asahan
        f.rings([[p(a, b0, t * .75), p(a, mix(b0, b1, .60), t), p(a, mix(b0, b1, .62), 0) if me else p(a, b1, .004), p(a, mix(b0, b1, .60), -t), p(a, b0, -t * .75)] if me else [p(a, b0, t * .75), p(a, mix(b0, b1, .60), t), p(a, b1, .005), p(a, b1, -.005), p(a, mix(b0, b1, .60), -t), p(a, b0, -t * .75)] for a, b0, b1, t in rows], m, W)
        if me: f.rings([[p(a, mix(b0, b1, .58), t * .99), p(a, b1, .004), p(a, b1, -.004), p(a, mix(b0, b1, .58), -t * .99)] for a, b0, b1, t in rows], me, W)
    return p, plate, grip, edge
GC = .41   # kosinus sudut gagang pistol terhadap laras
def aim(A, c=GC): A = V(A).normalized(); u = V((0, 1, 0)); u = (u - A * u.dot(A)).normalized(); s = math.sqrt(1 - c * c); return tuple(A * c + u * s), tuple(A * s - u * c)   # arah laras -> (d, e) untuk HOLDS
def gunframe(p, c=GC, at=(-.05, -.12)): s = math.sqrt(1 - c * c); return lambda a, b=0, z=0: p((a - at[0]) * c + (b - at[1]) * s, (a - at[0]) * s - (b - at[1]) * c, z)   # koordinat pistol (sepanjang laras, atas, samping) -> ruang genggam
def pistol(f, q, W='wpn', full=True):   # q(a, b, c): a = arah laras, b = atas; hulu di sekitar (-.05, -.12)
    X = q(0, 1) - q(0, 0); f.tube(smooth([q(.32, .12), q(.06, .10), q(-.06, -.02), q(-.12, -.20), q(-.165, -.36)], 2), [.070, .078, .082, .080, .074, .068, .066, .070, .078], 'wood', W, 8); f.lathe(q(-.15, -.31), q(-.185, -.45), [(0, .082), (.05, .100), (.10, .095), (.145, .04)], 'brass', W, 9); f.beam(q(.20, .105), q(.98, .125), .115, .115, 'wood', W, X)
    f.lathe(q(.08, .20), q(1.22, .20), [(0, .045), (.02, .078), (.35, .070), (1.0, .055), (1.03, .072), (1.10, .072), (1.14, .050)], 'steel', W, 10); f.lathe(q(1.2, .20), q(1.228, .20), [(0, .036), (.028, .036)], 'pupil', W, 8); [f.lathe(q(a, .165), q(a + .07, .165), [(0, .088), (.07, .088)], 'brass', W, 9) for a in (.52, .86)]
    f.beam(q(.0, .135, .075), q(.34, .145, .075), .05, .10, 'brass', W, X); f.tube([q(.07, .16, .085), q(-.0, .27, .085), q(.03, .35, .08), q(.11, .33, .08)], [.028, .030, .034, .026], 'iron', W, 6); f.beam(q(.20, .17, .08), q(.25, .27, .08), .05, .06, 'steel', W, X); f.tube(smooth([q(.24, .055), q(.22, -.06), q(.08, -.115), q(-.045, -.07)], 2), .018, 'brass', W, 5); f.tube([q(.09, .04), q(.10, -.03), q(.06, -.08)], .014, 'iron', W, 5)
def pistol_weapon(f): p, *_ = tools(f); pistol(f, gunframe(p))
