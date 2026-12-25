"""Kit bersama model Pirate d1-d4 (R15): bentuk dari pirate_sketch.py (disetujui user), alat gambar & solver dari drowned_kit.py, ekspor dari skeleton_kit.py.
   python pirate_d1.py [folder render]   -> ../Pirate_d1.{blend,glb,json} + render & lembar di folder itu
Badan digambar TEGAK DIAM (lengan lurus ke bawah). Depan = -z, satuan rig (tinggi 5,457). Kain = lembar berlipat (folds / drape); hiasan ditempel ke permukaan dengan on() / line() / strap()."""
import math
import drowned_kit as DK
from drowned_kit import *
from pirate_tex import NAMES, GRID
import skeleton_kit as SK
DK.SPECIES, DK.NAMES, DK.GRID, SK.GLOW = 'Pirate', NAMES, GRID, (1, .42, .08, 1)
FAT.update(d1=.86, d2=1.08, d3=.84, d4=1.26); LEAN.update(d1=6, d2=7, d3=4, d4=7); SX.update({t: .94 * k + .10 for t, k in FAT.items()}); HX.update({t: .40 * k for t, k in FAT.items()})
U, H, T = 'UpperTorso', 'Head', 'LowerTorso'; TAU = 2 * math.pi
sgn = lambda v, e: math.copysign(abs(v) ** e, v)
mix = lambda a, b, t: a + (b - a) * t
def noise(i, seed=0): return (math.sin(i * 12.9898 + seed * 78.233) * 43758.5453) % 1
def lerp(P, q):   # P = [(q, nilai)] menaik
    for (a, x), (b, y) in zip(P, P[1:]):
        if q <= b: return x + (y - x) * max(0, q - a) / (b - a)
    return P[-1][1]
def smooth(P, sub=3):   # titik kasar -> lengkung halus (Catmull-Rom)
    P = [V(p) for p in P]; Q = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; o = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for j in range(sub): t = j / sub; o.append((b * 2 + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t * t + (b * 3 - a - c * 3 + d) * t ** 3) / 2)
    return o + [P[-1]]
# ---------- kain
def folds(f, rows, m, part, n=18, e=.78, amp=.02, waves=5, ph=0, grow=1):   # kain melingkar tertutup berlipat; rows = (y, cx, cz, a, b); lipatan membesar ke bawah (grow=0: merata)
    N = len(rows) - 1
    f.rings([[(cx + (a + w) * sgn(math.cos(t), e), y, cz + (b + w) * sgn(math.sin(t), e)) for i in range(n) for t in [TAU * (i + .5) / n] for w in [amp * (j / N if grow else 1) * (math.sin(waves * t + ph + 2.3 * y) + .5 * math.sin((waves + 3) * t - 3 * y))]] for j, (y, cx, cz, a, b) in enumerate(rows)], m, part)
def sheet(f, G, m, part='deco', solid=.05): n = len(G[0]); f.mesh([p for r in G for p in r], [(j * n + i, j * n + i + 1, j * n + n + i + 1, j * n + n + i) for j in range(len(G) - 1) for i in range(n - 1)], m, part, solid)
def drape(f, rows, a0, a1, n, m, part='deco', fold=.05, waves=5, hem=None, solid=.06, ph=0):   # kain terbuka; rows = (y, a, b, cz, sudut buka); hem(i) = naiknya tepi bawah
    G = []
    for j, (y, a, b, cz, op) in enumerate(rows):
        r = []; u = j / (len(rows) - 1)
        for i in range(n + 1): q = math.radians(mix(a0 + op, a1 - op, i / n)); k = 1 + fold * u * math.sin(waves * TAU * i / n + ph); r.append(V((a * k * math.cos(q), y + (hem(i) if hem and j == len(rows) - 1 else 0), cz + b * k * math.sin(q))))
        G.append(r)
    sheet(f, G, m, part, solid); return G
JAG = (.04, .24, .10, .33, .0, .18, .38, .08, .27, .02, .30, .12)
def limb(f, X, y0, y1, P, m, part, k=1, amp=0, waves=4, ph=0, n=12, rows=None):   # selongsong tegak di x=X dari y0 ke y1; P = [(bagian 0..1, jari-jari)]
    N = rows or max(len(P) - 1, 3); Q = sorted({q for q, _ in P} | {i / N for i in range(N + 1)}); amp_ = amp; f.rings([[(X + r * math.cos(t), mix(y0, y1, q), r * math.sin(t)) for i in range(n) for t in [TAU * i / n] for r in [lerp(P, q) * k + amp_ * min(1, q * 4) * math.sin(waves * t + ph + q * 9)]] for q in Q], m, part)
UPA, LOA = [(-.14, .09), (-.06, .19), (.10, .265), (.30, .27), (.60, .235), (1.0, .185), (1.10, .16)], [(-.10, .13), (0, .185), (.25, .232), (.55, .20), (1.0, .145), (1.08, .13)]
SLV = [(-.19, .03), (-.17, .10), (-.12, .165), (-.04, .215), (.08, .262), (.30, .272), (.60, .24), (1.0, .19), (1.10, .17)]
def sleeve(f, J, n, m, which, g=1.3, a=-.19, b=1.05, amp=.018, ph=0):   # lengan baju; g = kelonggaran
    X = J[n][0].x; P, y0, y1 = (SLV, SHY, ELY) if which == 'up' else (LOA, ELY, WRY); Q = [a] + [q for q, _ in P if a < q < b] + [b]
    limb(f, X, mix(y0, y1, a), mix(y0, y1, b), [((q - a) / (b - a), lerp(P, q) * g) for q in Q], m, n + 'arm', f.fat, amp, 4, ph + (n == 'L'), 14, 7)
def band(f, X, y, r, h, m, part, n=14, bev=.02): f.rings([[(X + q * math.cos(t), y + d, q * math.sin(t)) for t in [TAU * i / n for i in range(n)]] for d, q in ((-h / 2, r - bev), (-h / 2 + bev, r), (h / 2 - bev, r), (h / 2, r - bev))], m, part)
def cuffed(f, J, n, m, y0, y1, r0, r1, trim=None):   # manset terbalik / pelindung lengan
    X = J[n][0].x; f.rings([[(X + r * math.cos(t), y, r * math.sin(t)) for t in [TAU * i / 14 for i in range(14)]] for y, r in ((y0, r0 - .05), (y0 + .005, r0), (y1, r1), (y1 - .02, r1 - .05))], m, n + 'arm')
    if trim: band(f, X, y1 + .012 if y1 > y0 else y1, r1 + .022, .06, trim, n + 'arm')
# ---------- penempel permukaan
def on(f, part, x, y, off=.03): h = f.ray(part, (x, y, -3), (x, y, 0)); return h and h[0] + h[1] * off
def line(f, part, L, r, m, off=.02, n=5): P = [p for p in (on(f, part, x, y, off) for x, y in L) if p]; len(P) > 1 and f.tube(P, r, m, 'deco', n)
def strip(f, part, L, m, off=.02, top=None): R = [[V(top[0]), V(top[1])]] if top else []; R += [list(q) for q in ((on(f, part, a, y, off), on(f, part, b, y, off)) for a, b, y in L) if q[0] and q[1]]; sheet(f, R, m, 'deco', .03)
def strap(f, path, w, m, off=.05, sub=6, th=.05, part=U):   # sabuk melintang yang kedua tepinya menempel di badan
    Q = [(mix(a[0], b[0], j / sub), mix(a[1], b[1], j / sub)) for a, b in zip(path, path[1:]) for j in range(sub)] + [path[-1]]; R = []; m_ = .0145 * f.fat
    for i, (a, y) in enumerate(Q):
        p, q = Q[max(i - 1, 0)], Q[min(i + 1, len(Q) - 1)]; t = V(((q[0] - p[0]) * m_, q[1] - p[1], 0)).normalized() * w / 2; e = [f.polar(part, a + g * -t.y / m_, y + g * t.x) for g in (-1, 0, 1)]
        if all(e): R.append([h[0] + h[1] * off for h in e])
    sheet(f, R, m, 'deco', th); return R
def strand(f, P, N, w, m, up=.05, seed=0):   # helai rambut / kain runcing berpunggung
    n = len(P) - 1; R = []
    for i, p in enumerate(P): d = (P[min(i + 1, n)] - P[max(i - 1, 0)]).normalized(); x = d.cross(N[i]).normalized(); t = i / n; q = w / 2 * min(1, .7 + t) * (1 - t ** 3 * .85); R.append([p - x * q * (.85 + .3 * noise(i, seed)), p + N[i] * up * (1 - .6 * t), p + x * q * (.85 + .3 * noise(i, seed + 5)), p - N[i] * up * .5])
    f.rings(R, m, 'deco')
def tail(f, c, L, w, m, n=V((0, 0, -1)) if bpy else None, sway=.05, seed=0):   # ujung selempang menjuntai
    x = V((-n.z, 0, n.x)); P = [V(c) + x * sway * math.sin(i * 1.4 + seed) * min(i, 2) / 2 + n * (.03 + .04 * math.sin(i * .8)) + V((0, -L * i / 6, 0)) for i in range(7)]; R = []
    for i, p in enumerate(P): q = w / 2 * (.55 + .45 * min(1, i / 2.5)); R.append([p - x * q, p - x * q * .35 + n * .05, p + x * q * .4 - n * .0, p + x * q + V((0, .10 * (i == 6), 0))])
    sheet(f, R, m, 'deco', .035)
def pick(f, part): f.last = part
# ---------- badan
def body(f, t, skin, leg, hair, beard=False, mask=False, left_grip=True):
    k = f.fat = FAT[t]; J = {}
    f.loft([(2.50, 0, 0, .50 * k, .36 * k), (2.85, 0, 0, .56 * k, .39 * k), (3.2, 0, 0, .68 * k, .44 * k), (3.65, 0, .02, .84 * k, .48 * k), (4.0, 0, .05, .86 * k, .42 * k), (4.20, 0, .06, .52 * k, .30 * k), (4.32, 0, .03, .27, .26), (4.44, 0, .02, .25, .25)], skin, U, 16)
    folds(f, [(2.68, 0, 0, .56 * k, .42 * k), (2.5, 0, 0, .60 * k, .44 * k), (2.3, 0, 0, .68 * k, .43 * k), (2.12, 0, 0, .66 * k, .38 * k), (2.0, 0, 0, .42 * k, .24 * k)], leg, T, 16, .8, .008)
    f.loft([(4.24, 0, -.18, .15, .18), (4.31, 0, -.17, .27, .31), (4.44, 0, -.12, .385, .42), (4.64, 0, -.05, .46, .49), (4.86, 0, .0, .485, .525), (5.06, 0, .02, .48, .535), (5.24, 0, .04, .44, .50), (5.38, 0, .05, .32, .38), (5.457, 0, .05, .14, .18)], skin, H, 20, .84); f.parts['skull'] = [f.parts[H][0]]
    fr = lambda x, y: f.ray('skull', (x, y, -3), (x, y, 0))[0].z; pick(f, H)
    for x in (-1, 1):   # mata: lensa putih, iris gelap, kelopak atas tebal, alis tegas turun ke tengah
        c, n = f.ray('skull', (x * .20, 4.89, -3), (x * .20, 4.89, 0)); n = V((n.x, n.y * .3, n.z)).normalized(); r_ = n.cross(V((0, 1, 0))).normalized(); u = r_.cross(n); at = lambda q, a, b, o, dx=0: c + r_ * (a * sgn(math.cos(q), .8) + dx) + u * b * sgn(math.sin(q), .9) + n * o; Q = [TAU * i / 12 for i in range(12)]; dx = .018 * (1 if r_.x * x < 0 else -1)
        f.rings([[at(q, .122 * m, .070 * m, o) for q in Q] for m, o in ((1, -.08), (1, .010), (.82, .026))], 'white', H); f.rings([[at(q, .052 * m, .062 * m, o, dx) for q in Q] for m, o in ((1, .0), (1, .036), (.6, .042))], 'pupil', H)
        f.tube([at(q, .136, .070, .018) for q in [math.pi * (-.04 + 1.08 * i / 7) for i in range(8)]], [.020, .032, .040, .044, .044, .040, .032, .020], skin, H, 6); f.tube([at(q, .132, .078, .010) for q in [math.pi * (1.06 + .88 * i / 5) for i in range(6)]], .017, skin, H, 5)
        f.tube([(x * .06, 4.995, fr(x * .06, 4.99) - .045), (x * .18, 5.035, fr(x * .18, 5.03) - .045), (x * .31, 5.085, fr(x * .31, 5.08) - .035), (x * .42, 5.075, fr(x * .42, 5.07) - .01)], [.042, .052, .046, .018], hair, H, 6)
        f.tube([(x * .47, 4.99, .02), (x * .545, 5.01, .07), (x * .56, 4.91, .09), (x * .53, 4.79, .05), (x * .47, 4.74, .01)], [.03, .045, .045, .042, .025], skin, H, 6); f.rings([[(x * (.50 + o), 4.89 + .09 * math.cos(q), .045 + .05 * math.sin(q)) for q in Q[::2]] for o in (-.06, .025)], skin, H)
    if mask: f.tube([(0, 4.985, fr(0, 4.98) + .005), (0, 4.87, fr(0, 4.87) - .040), (0, 4.78, fr(0, 4.78) - .02)], [.045, .048, .03], skin, H, 8)
    else: f.tube([(0, 4.985, fr(0, 4.98) + .005), (0, 4.87, fr(0, 4.87) - .045), (0, 4.75, fr(0, 4.75) - .105), (0, 4.69, fr(0, 4.69) - .035)], [.045, .052, .072, .045], skin, H, 8)
    [None if mask else f.orb_(V((x * .062, 4.715, fr(.06, 4.71) - .03)), .045, skin, H) for x in (-1, 1)]
    if not beard and not mask: M = [i / 3 - 1 for i in range(7)]; [f.tube([(q * w, y - .018 * q * q + s_ * .007 * q, fr(q * w, y) - o) for q in M], [r_ * (1.15 - .6 * q * q) for q in M], m, H, 6) for y, w, r_, o, m, s_ in ((4.552, .16, .021, .008, 'lip', 1), (4.505, .13, .026, .010, 'lip', 1))]
    for n, x in (('R', 1), ('L', -1)):
        X = x * SX[t]; s0, el, wr, g = [V((X, y, 0)) for y in (SHY, ELY, WRY, WRY - .30 * k ** .5)]; J[n] = (s0, el, wr, g); A = n + 'arm'; q_ = lambda a, y, z: (X + x * a * k, y, z * k)
        limb(f, X, mix(SHY, ELY, -.14), mix(SHY, ELY, 1.10), [((q + .14) / 1.24, r) for q, r in UPA], skin, A, k); limb(f, X, mix(ELY, WRY, -.10), mix(ELY, WRY, 1.08), [((q + .10) / 1.18, r) for q, r in LOA], skin, A, k)
        f.rings([[q_(o + a * math.cos(q), y, b * math.sin(q)) for q in [TAU * (i + .5) / 10 for i in range(10)]] for y, o, a, b in ((wr.y + .08, 0, .125, .13), (wr.y - .05, .02, .115, .16), (g.y + .14 * k, .055, .10, .205), (g.y, .085, .085, .21), (g.y - .06 * k, .09, .05, .185))], skin, A)
        d = n == 'R' or left_grip
        for i in range(4):
            z = (i - 1.5) * .104; y = g.y; r_ = (.050, .055, .053, .046)[i] * k
            if d: f.tube([q_(.115, y + .08 * k, z), q_(.165, y - .06 * k, z), q_(.085, y - .175 * k, z), q_(-.065, y - .175 * k, z), q_(-.15, y - .06 * k, z), q_(-.13, y + .05 * k, z)], [r_, r_ * 1.04, r_ * 1.02, r_, r_ * .95, r_ * .75], skin, A, 6)
            else: L_ = (.29, .34, .33, .26)[i] * k; f.tube([q_(.075, y + .02 * k, z), q_(.07, y - L_ * .45, z * 1.05), q_(.02, y - L_ * .8, z * 1.08), q_(-.05, y - L_, z * 1.08)], [r_, r_ * .95, r_ * .88, r_ * .6], skin, A, 6)
        f.tube([q_(.02, wr.y - .06, -.14), q_(-.085, g.y + .13 * k, -.225), q_(-.155, g.y + .05 * k, -.17), q_(-.18, g.y + .02 * k, -.05)] if d else [q_(.03, wr.y - .06, -.13), q_(-.04, g.y + .08 * k, -.24), q_(-.08, g.y - .07 * k, -.27)], [.062 * k, .066 * k, .058 * k, .04 * k][:4 if d else 3], skin, A, 6)
    for n, x in (('R', 1), ('L', -1)):
        h, kn, an = [V((x * HX[t], y, 0)) for y in (2.3, 1.27, .30)]; J[n + 'k'] = (h, kn, an); limb(f, h.x, 2.36, 1.17, [(0, .27), (.12, .325), (.4, .31), (.8, .225), (1, .20)], leg, n + 'leg', k, .010 * k, 3, x, 14, 6)
    return J
def _orb(s, c, r, m, part, n=8): s.rings([[V(c) + V((r * math.sin(q) * math.cos(t), r * math.cos(q), r * math.sin(q) * math.sin(t))) for t in [TAU * i / n for i in range(n)]] for q in [math.pi * (.05 + .9 * j / 5) for j in range(6)]], m, part)
Fig.orb_ = _orb
SHIN = [(0, .19), (.25, .222), (.5, .205), (1, .125)]
def shin(f, J, n, m, g=1.0, a=-.06, b=1.0, amp=.0): X = J[n + 'k'][0].x; limb(f, X, mix(1.27, .30, a), mix(1.27, .30, b), [(i / 6, lerp(SHIN, max(0, mix(a, b, i / 6))) * g) for i in range(7)], m, n + 'leg', f.fat, amp, 4, X, 14, 6)
def foot(f, X, rows, m, part, n=14, e=.8): f.rings([[(X + w * sgn(math.cos(q), e), mix(lo, hi, .5 + .5 * sgn(math.sin(q), e)), z) for q in [TAU * (i + .5) / n for i in range(n)]] for z, w, lo, hi in rows], m, part)
def barefoot(f, J, n, m):
    k, x = f.fat, 1 if n == 'R' else -1; X = J[n + 'k'][0].x; foot(f, X, [(.24, .07 * k, .05, .20), (.17, .125 * k, .01, .34), (.02, .135 * k, .0, .44), (-.15, .145 * k, .0, .30), (-.32, .165 * k, .0, .19), (-.42, .155 * k, .015, .13)], m, n + 'leg')
    for i in range(5): z = -.56 + (.0, .015, .04, .075, .12)[i]; a = X + x * (i * .068 - .135) * k; r = (.052, .040, .038, .035, .032)[i] * k ** .5; f.tube([(a * 1.0, .075, -.36), (a, .07, z + .06), (a, .045, z)], [r, r * 1.05, r * .7], m, n + 'leg', 6)
def boot(f, J, n, m, top=1.0, cup=1.45, fold='leatherl', sole='black', strapm=None):   # bot: betis + telapak + bibir terlipat; top = tinggi bibir (y)
    k = f.fat; X = J[n + 'k'][0].x; P = [(0, .232), (.35, .225), (.75, .175), (1, .172)]; limb(f, X, top, .30, P, m, n + 'leg', k, .008, 3, X, 14, 6)
    f.rings([[(X + r * k * math.cos(t), y + .015 * math.sin(3 * t), r * k * math.sin(t)) for t in [TAU * i / 16 for i in range(16)]] for y, r in ((top - .17, .235), (top - .19, .21 * cup), (top - .02, .225 * cup), (top + .10, .215 * cup), (top + .11, .215 * cup - .05), (top - .02, .16))], fold, n + 'leg')
    foot(f, X, [(.24, .10 * k, .075, .22), (.18, .165 * k, .075, .38), (.02, .182 * k, .075, .47), (-.14, .185 * k, .075, .38), (-.34, .19 * k, .075, .245), (-.52, .165 * k, .075, .20), (-.62, .09 * k, .08, .14)], m, n + 'leg'); foot(f, X, [(.27, .10 * k, .0, .085), (.21, .19 * k, .0, .085), (-.02, .185 * k, .0, .085), (-.34, .212 * k, .0, .085), (-.54, .185 * k, .0, .085), (-.66, .09 * k, .0, .085)], sole, n + 'leg')
    f.only({'R': 'Right', 'L': 'Left'}[n] + 'Foot'); f.tube([(X + .20 * k * math.cos(q), .33 + .03 * math.sin(q), -.02 + .24 * math.sin(q)) for q in [TAU * i / 14 for i in range(15)]], (.030), strapm or fold, n + 'leg', 5); f.beam((X, .345, -.24), (X, .345, -.295), .11, .10, 'iron', n + 'leg'); f.only(None)
# ---------- pakaian bersama
def sash(f, m, g=1.0, L=.95, x=-.42, y0=2.44, y1=2.76):   # selempang pinggang: lilitan miring + simpul + dua ekor
    k = f.fat * g; h = (y1 - y0) / 3
    for i in range(3):
        z = .012 * (i % 2); f.rings([[((.655 + z + o) * k * sgn(math.cos(t), .8), y0 + h * (i + .5) + d + .022 * math.sin(t + i * 2), (.485 + z + o) * k * sgn(math.sin(t), .8)) for t in [TAU * j / 20 for j in range(20)]] for d, o in ((-h * .62, -.05), (-h * .30, .012), (h * .30, .012), (h * .62, -.05))], m, T)
    a = math.atan2(-.485, x); c = V((x * k, (y0 + y1) / 2, -.51 * k * (1 - abs(x) ** 3 * .6))); pick(f, T); f.orb_(c, .125, m, T); f.tube([c + V((-.13, .06, .02)), c + V((-.02, .11, -.06)), c + V((.12, -.02, .0))], [.03, .06, .03], m, T, 6)
    for dx, l, w, s in ((-.06, L, .24, 0), (.10, L * .74, .20, 2)): pick(f, T); tail(f, c + V((dx, -.03, -.02)), l, w, m, seed=s)
def headwrap(f, m, tails=.75, side=1, y=5.10):   # ikat kepala: kubah berlipat, pita dahi, simpul & dua ekor
    f.rings([[((a + .016 * math.sin(5 * t + y_ * 12)) * sgn(math.cos(t), .88), y_ + .03 * math.sin(t) * (y_ < 5.2), cz + (b + .016 * math.sin(5 * t + y_ * 12)) * sgn(math.sin(t), .88)) for t in [TAU * i / 22 for i in range(22)]] for y_, cz, a, b in ((y + .04, .01, .46, .50), (y + .05, .01, .525, .575), (5.27, .035, .515, .565), (5.40, .05, .43, .48), (5.50, .06, .28, .32), (5.545, .06, .08, .10))], m, H)
    f.rings([[((.505 + o) * math.copysign(abs(math.cos(t)) ** .88, math.cos(t)), y + d + .035 * math.sin(t), .005 + (.555 + o) * math.copysign(abs(math.sin(t)) ** .88, math.sin(t))) for t in [TAU * i / 22 for i in range(22)]] for d, o in ((-.055, -.02), (-.04, .035), (.03, .05), (.09, .04), (.10, -.01))], m, H)
    pick(f, H); c = V((side * .18, y + .05, .63)); f.orb_(c, .10, m, H); n = V((side * .12, 0, 1)).normalized()
    for dx, l, w, s in ((-.09, tails, .20, 1), (.10, tails * .76, .17, 3)): pick(f, H); tail(f, c + V((dx, -.02, .0)), l, w, m, n, .05, s)
def locks(f, L, m, w=.17, y=5.0, out=.05, neck=.0):   # rambut: menyusuri tengkorak lalu jatuh; (sudut, panjang)
    for i, (d, l) in enumerate(L):
        a = math.radians(d); k = V((math.cos(a), 0, math.sin(a))); x = V((-k.z, 0, k.x)); h = f.polar('skull', d, y); pick(f, H); c = h[0]; P = [c + k * (out + .035 * math.sin(j * .9)) + x * .035 * math.sin(j * 1.5 + i) + V((0, .06 - l * j / 5, 0)) + k * neck * j / 5 for j in range(6)]; strand(f, P, [k] * 6, w * (.9 + .25 * noise(i)), m, .055, i)
def beard(f, m, L, w=.17):   # cambang di sisi, dagu penuh, kumis melengkung, helai jenggot (x, panjang)
    N = 20; vs = []
    for q, a, b, cz in ((0, .490, .53, .0), (.10, .515, .56, .0), (.40, .505, .55, -.03), (.70, .455, .50, -.10), (.90, .36, .42, -.16), (1, .20, .26, -.20)):
        for i in range(N + 1): t = math.radians(170 + 200 * i / N); y = 4.56 + .34 * abs(math.cos(t)) ** 3; o = .010 * math.sin(i * 2.1); vs.append(((a + o) * sgn(math.cos(t), .84), y + (4.20 - y) * q, cz + (b + o) * sgn(math.sin(t), .84)))
    f.mesh(vs, [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(5) for i in range(N)], m, H, .06); f.loft([(4.14, 0, -.40, .14, .12), (4.26, 0, -.38, .27, .22), (4.44, 0, -.34, .30, .26)], m, H, 12)
    for x in (-1, 1): f.tube(smooth([(x * .015, 4.645, -.625), (x * .13, 4.665, -.655), (x * .27, 4.59, -.60), (x * .36, 4.46, -.54), (x * .42, 4.40, -.50)], 2), [.045, .062, .075, .082, .078, .068, .052, .036, .014], m, H, 7)
    f.tube([(-.10, 4.545, -.605), (0, 4.555, -.63), (.10, 4.545, -.605)], [.012, .024, .012], 'lip', H, 5)
    for i, (x, l) in enumerate(L):
        a = V((x * .9, 0, -1)).normalized()
        for j, (dz, s) in enumerate(((0, 1), (.10, .80))): pick(f, H); c = V((x * (1 - .12 * j), 4.44 - .05 * j, -.62 + .60 * x * x + dz)); strand(f, [c + a * (.02 + .045 * math.sin(q * .75)) + V((-x * .16 * q / 5 + .02 * math.sin(q * 1.8 + i), -l * s * q / 5, 0)) for q in range(6)], [a] * 6, w, m, .06, i + 7 * j)
def patch(f, x):
    pick(f, H); c, n = f.ray('skull', (x * .20, 4.89, -3), (x * .20, 4.89, 0)); r_ = n.cross(V((0, 1, 0))).normalized(); u = r_.cross(n); O = [(-.155, .10), (0, .125), (.155, .10), (.15, -.04), (.08, -.13), (0, -.155), (-.08, -.13), (-.15, -.04)]
    pick(f, H); f.rings([[c + r_ * a * m + u * b * m + n * o for a, b in O] for m, o in ((1, .0), (1, .060), (.6, .095))], 'leatherd', H)
    for a0, a1, y0, y1 in ((270 + x * 34, 270 + x * 178, 4.97, 5.08), (270 + x * 6, 270 - x * 178, 4.97, 5.08)): P = [h[0] + h[1] * (.075 if i < 4 else .035) for i in range(11) for h in [f.polar('skull', mix(a0, a1, i / 10), mix(y0, y1, min(1, i / 5)))]]; pick(f, H); f.tube(P, .024, 'leatherd', 'deco', 5)
def hat(f, m, trim, R, pin, lift, crown=.40, y=5.16):   # topi lebar, satu sisi pinggirannya dilipat ke atas (sudut pin); hasil = baris cincin pinggiran
    N = 32; rows = []
    for q in (0, .2, .45, .72, 1):
        r = []
        for i in range(N): a = TAU * i / N; c = max(0, math.cos(a - math.radians(pin))) ** 1.6; s = q * (R + .04 * math.sin(3 * a)); r.append(V((math.cos(a) * (.49 + s * (1 - .62 * c)), y + c * lift * q ** 1.2 - .11 * q * q * (1 - c) + .015 * math.sin(5 * a) * q, .02 + math.sin(a) * (.55 + s * (1 - .62 * c)))))
        rows.append(r)
    f.mesh([p for r in rows for p in r], [(j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i) for j in range(4) for i in range(N)], m, H, .06); f.tube(rows[-1] + rows[-1][:1], .042, trim, H, 6)
    ring = lambda y_, cz, a, b, d=0: [(a * sgn(math.cos(t), .9), y_ - d * max(0, math.cos(t - math.pi / 2)) , cz + b * sgn(math.sin(t), .9)) for t in [TAU * i / 22 for i in range(22)]]
    f.rings([ring(y - .05, .02, .515, .57), ring(y + .10, .03, .525, .575), ring(y + crown * .7, .05, .49, .54), ring(y + crown * .93, .055, .43, .48), ring(y + crown, .06, .31, .36), ring(y + crown - .02, .06, .12, .15)], m, H); f.rings([ring(y + .035, .025, .50, .55), ring(y + .045, .025, .553, .605), ring(y + .155, .032, .548, .60), ring(y + .165, .032, .50, .55)], trim if trim != 'brass' else 'redd', H)
    return rows
def plume(f, p, D, L, m, w=.30):   # bulu topi: helai berlapis di kedua sisi tangkai
    p = V(p); D = V(D).normalized(); s = V((0, 1, 0)); n = 16; side = D.cross(s); C = [p + D * L * (.25 * q + .75 * q * q) + s * L * (.62 * math.sin(q * 2.35) - .22 * q * q) for q in [i / n for i in range(n + 1)]]; pick(f, H); f.tube(C, [.028 * (1 - .7 * i / n) for i in range(n + 1)], 'linend', 'deco', 5)
    for sg_, r in ((-1, 1), (1, .72)):   # satu daun per sisi, tepinya sedikit bergerigi
        vs = []
        for i, c in enumerate(C):
            q = i / n; d = (C[min(i + 1, n)] - C[max(i - 1, 0)]).normalized(); x = d.cross(side).normalized(); h = w * (.16 + .84 * math.sin(math.pi * min(1, q * .96 + .02)) ** .7) * (1 - .5 * q) * (1.08 if i % 2 else .90); vs += [c + side * sg_ * .004, c + x * sg_ * h * r * .55 - d * h * .16 + side * .035, c + x * sg_ * h * r - d * h * .42]
        f.mesh(vs, [(3 * i + a, 3 * i + a + 1, 3 * i + a + 4, 3 * i + a + 3) for i in range(n) for a in (0, 1)], m, 'deco', .028)
def neckline(f, skin, w0, w1, y1, trim, lace, r=.034, lacey=()):   # bukaan dada bertali
    k = f.fat; YS = [mix(4.10, y1, i / 5) for i in range(6)]; wd = lambda y: mix(w1, w0, max(0, (y - y1) / (4.10 - y1))); top = [V((x * (w0 + .01), 4.225, -.235 * k - .02)) for x in (-1, 1)]
    pick(f, U); strip(f, U, [(-wd(y), wd(y), y) for y in YS], skin, .012, top); T_ = {x: [V((x * (w0 + .03), 4.235, -.22 * k))] + [p for p in (on(f, U, x * (wd(y) + .02), y, .02) for y in YS) if p] for x in (-1, 1)}; pick(f, U); [f.tube(P, r, trim, 'deco', 6) for P in T_.values()]
    for y in lacey: pick(f, U); line(f, U, [(-wd(y) - .01, y + .035), (0, y), (wd(y) + .01, y - .035)], .018, lace, .045); line(f, U, [(-wd(y) - .01, y - .035), (0, y), (wd(y) + .01, y + .035)], .018, lace, .055)
def buckle(f, c, w, h, m, r=.028, part=T): c = V(c); f.tube([c + V((a * w / 2, b * h / 2, 0)) for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1), (-1, -1))], r, m, part, 5); f.rod(c + V((0, 0, .0)), c + V((w * .48, 0, -.012)), r * .7, m, part, 5)
def beltloop(f, m, y, h, a, b, part=T, e=.8): f.rings([[((a + o) * sgn(math.cos(t), e), y + d, (b + o) * sgn(math.sin(t), e)) for t in [TAU * i / 20 for i in range(20)]] for d, o in ((-h / 2, -.05), (-h / 2 + .012, 0), (h / 2 - .012, 0), (h / 2, -.05))], m, part)
def stud(f, h, r, m, L=.05): h and f.raw().lathe(h[0] - h[1] * .02, h[0] + h[1] * L, [(0, r), (L * .6 + .02, r * .8), (L + .02, r * .25)], m, 'deco', 7)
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
