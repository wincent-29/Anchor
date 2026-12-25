"""Kit bersama model Drowned d1-d4 (R15): bentuk dari drowned_sketch.py, ekspor & render dari skeleton_kit.py.
   python drowned_d1.py [folder render]   -> ../Drowned_d1.{blend,glb,json} + render & lembar di folder itu (maks 2 Blender sekaligus, antre sendiri)
Badan digambar TEGAK DIAM (lengan lurus ke bawah, tangan kanan mengepal menghadap -z); bungkuk & pose senjata dihitung solve(). Depan = -z, tanah y=0, satuan rig (tinggi 5,457).
Bagian R15 tiap bentuk ditentukan otomatis (Fig.tag): 'Rarm'/'Rleg' dibagi menurut tinggi tengahnya; tempelan ('deco') ikut bagian yang terakhir disentuh polar / ray / bend.
Bentuk yang salah bagian: panggil f.only('UpperTorso') sebelum menggambar, f.only(None) sesudahnya. Senjata: weapon_tools(f), titik asal = genggaman kanan, d = ujung (-z), e = mata (-y)."""
import math, sys
import skeleton_kit as SK
from skeleton_kit import bpy, RIG_H
if bpy: from skeleton_kit import bmesh, V, Matrix
else: V = tuple
from drowned_tex import NAMES, GRID
if bpy: from mathutils.bvhtree import BVHTree
SX = dict(d1=1.14, d2=1.30, d3=.98, d4=1.56); HX = dict(d1=.44, d2=.50, d3=.40, d4=.58)   # letak bahu & pinggul
SHY, ELY, WRY = 3.98, 3.18, 2.36
SPECIES = 'Drowned'; LEAN = dict(d1=13, d2=15, d3=14, d4=15); FAT = dict(d1=1.0, d2=1.14, d3=.84, d4=1.32)

class Back:   # penerus bentuk ke Model milik skeleton_kit
    model = None; part = None; tier = 'd1'
    def r15(s, part, c):
        side = {'R': 'Right', 'L': 'Left'}.get((part or ' ')[0]); k = (part or '')[1:]
        if side and k in ('arm', 'pad'): return side + ('UpperArm' if k == 'pad' or c.y > ELY + .02 else 'LowerArm' if c.y > WRY - .02 else 'Hand')
        if side and k == 'leg': return side + ('UpperLeg' if c.y > 1.30 else 'LowerLeg' if c.y > .30 else 'Foot')
        return {'plank': 'UpperTorso', 'cape': 'UpperTorso', 'pad': 'RightUpperArm'}.get(part, part)
    def mesh(s, vs, fs, m, smooth=False, solid=0):
        vs = [V(v) for v in vs]; c = sum(vs, V((0, 0, 0))) / len(vs)
        if solid: vs, fs = thick(vs, fs, solid)
        s.model.mesh(vs, fs, 'glow' if m == 'glow' else m, s.r15(s.part, c))
    def beam(s, p, q, w, h, m, up=(0, 1, 0)): p, q = V(p), V(q); s.model.box(p, q, w, h, m, s.r15(s.part, (p + q) / 2), up, .16)
K = Back()
def thick(vs, fs, t):   # lembaran -> pelat bertebal t
    N = [V((0, 0, 0)) for _ in vs]; E = {}
    for f in fs:
        n = V((0, 0, 0)); [n := n + (vs[f[i]] - vs[f[0]]).cross(vs[f[i + 1]] - vs[f[0]]) for i in range(1, len(f) - 1)]; n = n.normalized() if n.length > 1e-9 else n
        for i, a in enumerate(f): N[a] = N[a] + n; b = f[(i + 1) % len(f)]; E[(a, b)] = 1
    N = [n.normalized() * t / 2 if n.length > 1e-6 else V((0, t / 2, 0)) for n in N]; o = len(vs)
    return [v + n for v, n in zip(vs, N)] + [v - n for v, n in zip(vs, N)], [tuple(f) for f in fs] + [tuple(o + i for i in f[::-1]) for f in fs] + [(b, a, o + a, o + b) for a, b in E if (b, a) not in E]

class Fig:
    def __init__(s, h, ox=0, lean=0): s.k = h / RIG_H; s.o = V((ox, 0, 0)); s.a = math.radians(lean); s.parts = {}; s.tree = {}; s.last = 'UpperTorso'; s.force = None
    def bend(s, v, part):   # dada berputar di pinggang; kepala ikut pindah tetapi hampir tegak
        if part and part != 'deco': s.last = part
        v = V(v); r = lambda q, c, a: V((q.x, c.y + (q.y - c.y) * math.cos(a) + (q.z - c.z) * math.sin(a), c.z - (q.y - c.y) * math.sin(a) + (q.z - c.z) * math.cos(a)))
        w = V((0, 2.6, 0)); n = V((0, 4.2, 0))
        if part == 'Head': return r(v, n, s.a * .25) + r(n, w, s.a) - n + V((0, -.06, -.10)) * (s.a > 0)
        return r(v, w, s.a) if part == 'UpperTorso' else v
    def only(s, part): s.force = part
    def tag(s, part): return s.force or (s.last if part in (None, 'deco') else part)
    def P(s, v, part=None): return s.bend(v, part) * s.k + s.o
    def add(s, part, vs, fs): s.parts.setdefault(part, []).append(([V(v) for v in vs], fs)); s.tree.pop(part, None)
    def mesh(s, vs, fs, m, part=None, solid=0): w = [s.P(v, part) for v in vs]; s.add(part, w, fs); K.part = s.tag(part); return K.mesh(w, fs, m, False, solid * s.k)
    def beam(s, p, q, w, h, m, part=None, up=(0, 1, 0)): K.part = s.tag(part); K.beam(s.P(p, part), s.P(q, part), w * s.k, h * s.k, m, up)
    def rod(s, p, q, r, m, part=None, n=8, r2=None): s.lathe(p, q, [(0, r), ((V(q) - V(p)).length, r if r2 is None else r2)], m, part, n)
    def lathe(s, p, q, prof, m, part=None, n=10):
        p, q = V(p), V(q); a = (q - p).normalized(); u = V((0, 0, 1)) if abs(a.z) < .9 else V((1, 0, 0)); x = a.cross(u).normalized(); u = x.cross(a)
        s.rings([[p + a * d + (x * math.cos(t) + u * math.sin(t)) * r for t in [2 * math.pi * i / n for i in range(n)]] for d, r in prof], m, part)
    def rings(s, R, m, part=None, solid=0):
        n = len(R[0]); s.mesh([p for r in R for p in r], [(j * n + i, j * n + (i + 1) % n, j * n + n + (i + 1) % n, j * n + n + i) for j in range(len(R) - 1) for i in range(n)] + [tuple(range(n)), tuple(range((len(R) - 1) * n, len(R) * n))], m, part, solid)
    def loft(s, rows, m, part=None, n=14, e=.75):
        g = lambda a: math.copysign(abs(a) ** e, a); s.rings([[(cx + a * g(math.cos(t)), y, cz + b * g(math.sin(t))) for t in [2 * math.pi * (i + .5) / n for i in range(n)]] for y, cx, cz, a, b in rows], m, part)
    def tube(s, pts, r, m, part=None, n=6):
        pts = [V(p) for p in pts]; R = []; up = None
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            if up is None: up = V((0, 1, 0)) if abs(d.y) < .9 else V((1, 0, 0))
            x = d.cross(up).normalized(); up = x.cross(d); q = r[i] if isinstance(r, list) else r; R.append([p + x * q * math.cos(t) + up * q * math.sin(t) for t in [2 * math.pi * k / n for k in range(n)]])
        s.rings(R, m, part)
    def world(s, v): return (V(v) - s.o) / s.k
    def ray(s, part, o, t):   # permukaan bagian `part` (koordinat rig, sesudah membungkuk) dari titik luar o ke arah t
        s.last = part
        if part not in s.tree:
            vs, fs = [], []
            for a, b in s.parts[part]: fs += [tuple(len(vs) + i for i in f) for f in b]; vs += a
            s.tree[part] = BVHTree.FromPolygons(vs, fs)
        o, t = s.P(o, part), s.P(t, part); d = (t - o).normalized(); h, n, _, _ = s.tree[part].ray_cast(o, d)
        if h is None: return None
        return s.world(h), (n if n.dot(d) < 0 else -n)
    def polar(s, part, deg, y, R=3): a = math.radians(deg); return s.ray(part, (R * math.cos(a), y, R * math.sin(a)), (0, y, 0))   # 270 = depan, 0 = kanan
    def raw(s): return Raw(s)
    def cone(s, h, r, L, m, hole=True):
        if not h: return
        p, n = h; p = p - n * .04; q = p + n * (L + .04); s.raw().lathe(p, q, [(0, r), (L * .6 + .04, r * .78), (L + .04, r * .52)], m, 'deco', 7)
        if hole: s.raw().lathe(q - n * .01, q + n * .012, [(0, r * .34), (.022, r * .34)], 'dark', 'deco', 7)
    def barnacles(s, part, L):   # L = (sudut, y, jari-jari)
        for d, y, r in L:
            for i, (dd, dy, k) in enumerate(((0, 0, 1), (r * 95, r * .7, .62), (-r * 80, -r * 1.0, .72), (r * 30, -r * 1.5, .5))): s.cone(s.polar(part, d + dd, y + dy), r * k, r * k * 1.05, 'barn')
    def ribbon(s, pts, nrm, w, m, solid=.045):   # pita rumput laut: melebar di tengah, runcing di ujung
        n = len(pts) - 1; vs = []
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, n)] - pts[max(i - 1, 0)]).normalized(); x = d.cross(nrm[i]).normalized(); q = w * (1 - .8 * (i / n) ** 3) * (1 + .22 * (i % 2)) / 2; vs += [p - x * q, p + x * q]
        s.raw().mesh(vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], m, 'deco', solid)
    def wrap(s, part, path, w, m, off=.05, sub=3):   # pita mengikuti permukaan badan
        q = [(a[0] + (b[0] - a[0]) * j / sub, a[1] + (b[1] - a[1]) * j / sub) for a, b in zip(path, path[1:]) for j in range(sub)] + [path[-1]]; H = [h for h in (s.polar(part, *p) for p in q) if h]
        if len(H) > 1: s.ribbon([p + n * off for p, n in H], [n for _, n in H], w, m)
    def hang(s, h, L, w, m, out=.10, sway=.07):   # helai yang menggantung dari titik h
        if not h: return
        p, n = h; n = V((n.x, 0, n.z)); n = n.normalized() if n.length > .05 else V((0, 0, -1)); x = V((-n.z, 0, n.x)); pts = []; far = 0
        for i in range(6):
            q = p + x * sway * math.sin(i * 1.7) + V((0, -L * i / 5, 0)); far = max(far, .04 + out * min(i, 2) / 2)
            for part in ('UpperTorso', 'LowerTorso'):
                s.polar(part, 0, 3) if part not in s.tree else 0; hit = s.tree[part].ray_cast(s.P(q + n * 3), -n)[0]
                if hit and (s.world(hit) - q).dot(n) < 1.2: far = max(far, (s.world(hit) - q).dot(n) + .07)
            pts.append(q + n * far)
        s.ribbon(pts, [n] * 6, w, m)
    def coral(s, p, d, L, r, m, depth=3, side=None):   # cabang karang
        p, d = V(p), V(d).normalized(); side = side or d.cross(V((0, 0, 1))).normalized(); q = p + d * L; s.raw().lathe(p - d * .05, q + d * r * .4, [(0, r), (L, r * .78), (L + .05 + r * .4, r * .45)], m, 'deco', 7)
        if depth > 1:
            for i, x in enumerate((.62, -.55)): s.coral(p + d * L * (.62 + .33 * i), d + side * x, L * .68, r * .72, m, depth - 1, side)
class Raw:   # menggambar tanpa dibungkukkan (titiknya sudah berasal dari pose)
    def __init__(s, f): s.f = f
    def mesh(s, vs, fs, m, part=None, solid=0): return s.f.mesh(vs, fs, m, 'deco', solid)
    def lathe(s, *a): return s.f.lathe(*a[:4], 'deco', *a[5:])
def ik(a, c, l1, l2, pole):
    a, c = V(a), V(c); d = c - a; L = min(d.length, (l1 + l2) * .998); over = d.length - L; u = d.normalized(); a = a + u * over
    f = V(pole); f = (f - u * f.dot(u)).normalized(); x = (l1 * l1 + L * L - l2 * l2) / (2 * L); return a, a + u * x + f * math.sqrt(max(l1 * l1 - x * x, 0)), c, over
# ---------- badan
def body(f, t, grips=dict(R=(0, 0, -1), L=(0, 0, -1)), skin='skin'):
    k = FAT[t]; U, H, T = 'UpperTorso', 'Head', 'LowerTorso'; J = {}; slim = t == 'd3'; skin = 'abyss' if slim else skin; web = 'abyssd' if slim else 'skind'; leg = dict(d3='woodd', d4='coat').get(t, 'cloth')
    f.loft([(2.50, 0, 0, .44, .32), (2.85, 0, -.01, .47, .34), (3.2, 0, 0, .60, .42), (3.65, 0, .03, .78, .47), (4.0, 0, .07, .82, .42), (4.22, 0, .08, .52, .32), (4.36, 0, .06, .24, .24)] if slim else [(2.55, 0, -.02, .66 * k, .50 * k), (2.85, 0, -.10, .76 * k, .62 * k), (3.2, 0, -.10, .80 * k, .64 * k), (3.65, 0, 0, .88 * k, .56 * k), (4.0, 0, .06, .92 * k, .50 * k), (4.22, 0, .08, .62 * k, .38 * k), (4.36, 0, .06, .30, .28)], skin, U)
    f.loft([(2.15, 0, 0, .56 * k, .40 * k), (2.4, 0, 0, .68 * k, .48 * k), (2.68, 0, -.02, .68 * k, .52 * k)], leg, T)
    f.loft([(4.24, 0, -.12, .28, .28), (4.34, 0, -.13, .41, .42), (4.50, 0, -.11, .49, .50), (4.68, 0, -.06, .525, .52), (4.86, 0, -.01, .515, .52), (5.04, 0, .02, .505, .54), (5.22, 0, .04, .46, .51), (5.37, 0, .05, .34, .40), (5.457, 0, .05, .15, .20)], skin, H, 18, .82)
    front = lambda x, y: f.ray(H, (x, y, -3), (x, y, 0))[0].z
    for x in (-1, 1):   # mata: rongga gelap, kelopak tebal, bola menyala di dalam; alis turun ke tengah
        c = V((x * .215, 4.90, front(x * .215, 4.90))); d = V((x * .26, .03, -1)).normalized(); u = V((0, 1, 0)); r_ = d.cross(u).normalized(); u = r_.cross(d); at = lambda q, a, b, o: c + r_ * a * math.cos(q) + u * b * math.sin(q) + d * o; Q = [2 * math.pi * i / 12 for i in range(12)]
        f.rings([[at(q, .165, .125, o) for q in Q] for o in (-.12, .012)], 'dark', H); f.tube([at(q, .170, .130, .012) for q in Q + Q[:1]], .042, web, H, 6)
        f.rings([[at(q, .092 * m, .074 * m, o) for q in Q] for m, o in ((1, .0), (.96, .035), (.6, .058))], 'glow', H)
        f.tube([(x * .015, 4.985, front(0, 4.98) - .055), (x * .16, 5.045, front(x * .16, 5.04) - .050), (x * .32, 5.095, front(x * .32, 5.09) - .035), (x * .45, 5.09, front(x * .45, 5.09) + .02)], [.060, .080, .070, .030], skin, H, 8)
        f.tube([(x * .20, 4.70, front(x * .20, 4.70) + .01), (x * .36, 4.735, front(x * .36, 4.735) + .01), (x * .47, 4.80, front(x * .47, 4.80) + .02)], [.045, .062, .025], skin, H, 7)   # tulang pipi
        if not slim:   # sirip telinga: selaput + tiga duri
            E_ = [(x * .47, 4.62, .02), (x * .72, 4.50, .17), (x * .665, 4.70, .13), (x * .87, 4.84, .23), (x * .70, 4.95, .15), (x * .76, 5.17, .21), (x * .47, 5.02, .04)]; f.mesh(E_, [tuple(range(7))], web, H, .035)
            for i in (1, 3, 5): f.tube([(x * .46, 4.70 + .07 * i / 2, .03), (V((x * .46, 4.70 + .07 * i / 2, .03)) + V(E_[i])) / 2 + V((0, .015, .01)), V(E_[i]) * 1.01], [.040, .030, .008], skin, H, 6)
    f.tube([(0, 4.99, front(0, 4.99) + .01), (0, 4.88, front(0, 4.88) - .035), (0, 4.775, front(0, 4.775) - .065), (0, 4.725, front(0, 4.73) - .01)], [.045, .055, .082, .05], skin, H, 8)   # hidung pesek
    M = [i / 5 - 1 for i in range(11)]; lip = lambda y, dy, o, w: [(q * w, y - dy * q * q, front(q * w, y - dy * q * q) - o) for q in M]   # mulut melengkung turun, gigi bawah mencuat
    up, lo = lip(4.605, .075, .012, .30), lip(4.475, .030, .030, .31); n_ = len(M)
    f.mesh([V(q) + V((0, 0, o)) for o in (-.004, .10) for L_ in (up, lo) for q in L_], [(i, i + 1, n_ + i + 1, n_ + i) for i in range(n_ - 1)] + [(2 * n_ + i, 3 * n_ + i, 3 * n_ + i + 1, 2 * n_ + i + 1) for i in range(n_ - 1)] + [(i, 2 * n_ + i, 2 * n_ + i + 1, i + 1) for i in range(n_ - 1)] + [(n_ + i, n_ + i + 1, 3 * n_ + i + 1, 3 * n_ + i) for i in range(n_ - 1)] + [(0, n_, 3 * n_, 2 * n_), (n_ - 1, 3 * n_ - 1, 4 * n_ - 1, 2 * n_ - 1)], 'dark', H)
    f.tube(up, [.020 + .020 * (1 - q * q) for q in M], web, H, 6); f.tube(lo, [.030 + .032 * (1 - q * q) for q in M], skin, H, 7)
    for x, h, r_ in ((-.215, .135, .034), (.225, .115, .032), (.055, .075, .028), (-.075, .060, .026)): z = front(x, 4.50) - .035; f.lathe((x, 4.475, z), (x * .97, 4.49 + h, z - .012), [(0, r_), (h * .55, r_ * .86), (h + .015, r_ * .28)], 'tooth', H, 6)
    for n, x in (('R', 1), ('L', -1)):   # lengan panjang, lengan bawah besar
        d = grips[n]; fore = V((0, -1, 0)); X = x * SX[t]; s0, el, wr, g = [V((X, y, 0)) for y in (SHY, ELY, WRY, WRY - .30 * k ** .5)]
        J[n] = (s0, el, wr, g); A = n + 'arm'; q = el - s0
        f.lathe(s0 + (s0 - el).normalized() * .12, el, [(-.12, .10 * k), (-.04, .22 * k), (.08, .31 * k), (.22, .335 * k), (.42, .30 * k), (.72, .22 * k), (q.length + .12, .21 * k)], skin, A, 12)
        f.lathe(el - fore * .12, wr, [(0, .14 * k), (.10, .22 * k), (.42, .31 * k), (.72, .27 * k), ((wr - el).length + .12, .20 * k)], skin, A)
        q_ = lambda a, y, z: (X + x * a * k, y, z * k); f.rings([[q_(o + a * math.cos(q), y, b * math.sin(q)) for q in [2 * math.pi * (i + .5) / 10 for i in range(10)]] for y, o, a, b in ((wr.y + .10, 0, .15, .16), (wr.y - .04, .02, .145, .19), (g.y + .16 * k, .06, .125, .245), (g.y + .02 * k, .09, .105, .25), (g.y - .06 * k, .10, .06, .22))] , skin, A)
        for i in range(4):   # jari melingkari gagang (kepalan) atau terbuka lemas
            z = (i - 1.5) * .122; y = g.y; r_ = (.060, .066, .064, .056)[i] * k
            if d: f.tube([q_(.13, y + .10 * k, z), q_(.185, y - .07 * k, z), q_(.09, y - .205 * k, z), q_(-.08, y - .20 * k, z), q_(-.175, y - .07 * k, z), q_(-.155, y + .06 * k, z)], [r_, r_ * 1.04, r_ * 1.02, r_, r_ * .95, r_ * .75], skin, A, 7)
            else: L_ = (.34, .40, .39, .31)[i] * k; f.tube([q_(.09, y + .02 * k, z), q_(.085, y - L_ * .45, z * 1.10), q_(.03, y - L_ * .8, z * 1.16), q_(-.06, y - L_, z * 1.16)], [r_, r_ * .95, r_ * .85, r_ * .5], skin, A, 7)
        if d: f.tube([q_(.02, wr.y - .06, -.17), q_(-.10, g.y + .15 * k, -.27), q_(-.185, g.y + .06 * k, -.20), q_(-.215, g.y + .02 * k, -.06)], [.075 * k, .078 * k, .068 * k, .045 * k], skin, A, 7)
        else:
            f.tube([q_(.03, wr.y - .06, -.15), q_(-.05, g.y + .10 * k, -.29), q_(-.10, g.y - .08 * k, -.33)], [.07 * k, .068 * k, .04 * k], skin, A, 7)
            for i in range(3): z0, z1 = (i - 1.5) * .122, (i - .5) * .122; f.mesh([q_(.09, g.y + .02 * k, z0), q_(.09, g.y + .02 * k, z1), q_(.05, g.y - .22 * k, z1 * 1.12), q_(.05, g.y - .22 * k, z0 * 1.12)], [(0, 1, 2, 3)], web, A, .03)
    for n, x in (('R', 1), ('L', -1)):   # kaki pendek tebal, telapak lebar
        h, kn, an = [V((x * HX[t], y, 0)) for y in (2.3, 1.27, .30)]; J[n + 'k'] = (h, kn, an); A = n + 'leg'
        f.lathe(h, kn, [(0, .36 * k), (.4, .34 * k), ((kn - h).length, .25 * k)], leg, A); f.lathe(kn, an, [(0, .23 * k), (.35, .26 * k), ((an - kn).length, .17 * k)], skin, A)
        X = an.x; f.rings([[(X + w * k * math.copysign(abs(math.cos(q)) ** .8, math.cos(q)), (lo + hi) / 2 + (hi - lo) / 2 * math.copysign(abs(math.sin(q)) ** .8, math.sin(q)), z) for q in [2 * math.pi * (i + .5) / 10 for i in range(10)]] for z, w, lo, hi in ((.27, .08, .07, .20), (.20, .15, .02, .32), (.02, .175, .01, .44), (-.16, .19, .01, .34), (-.32, .22, .01, .22), (-.40, .20, .03, .15))], skin, A)
        P = [((i - 1.5) * .125 * k, (i - 1.5) * .205 * k + x * .03, (-.66, -.76, -.74, -.62)[i]) for i in range(4)]
        for a, b, z in P: f.tube([(X + a, .11, -.28), (X + (a + b) / 2, .115, z * .72), (X + b * .95, .075, z + .06), (X + b, .055, z)], [.085 * k, .078 * k, .062 * k, .035 * k], skin, A, 7)
        for (a0, b0, z0), (a1, b1, z1) in zip(P, P[1:]): f.mesh([(X + a0, .085, -.30), (X + a1, .085, -.30), (X + b1 * .96, .055, z1 + .09), (X + (b0 + b1) / 2, .055, (z0 + z1) / 2 + .20), (X + b0 * .96, .055, z0 + .09)], [(0, 1, 2, 3, 4)], web, A, .03)
    return J
def armfin(f, J, n, m='skind', k=1):   # sirip di belakang lengan bawah
    _, el, wr, _ = J[n]; a = wr - el; b = V((0, 0, 1)) if abs(a.normalized().z) < .8 else V((0, 1, 0)); b = (b - a.normalized() * b.dot(a.normalized())).normalized()
    f.mesh([el + a * q + b * (.14 + r) * k for q, r in ((.02, 0), (.0, .34), (.28, .22), (.32, .40), (.58, .20), (.64, .32), (.88, 0))], [tuple(range(7))], m, n + 'arm', .05)
def hem(f, y0, y1, w, d, m, part, seed=0, a0=0, a1=360, n=16, flare=1.12, solid=.05, cz=0, deep=1):   # kain melingkar bertepi robek
    vs = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n); cut = (.0, .30, .08, .42, .16, .36, .02)[(i * 3 + seed) % 7] * deep
        for y, k in ((y0, 1), (y1 + cut, flare)): vs.append((w * k * math.cos(a), y, cz + d * k * math.sin(a)))
    f.mesh(vs, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], m, part, solid)
def cuff(f, J, n, m, a, b, r, tears=True):   # celana di tulang kering, tepi robek
    _, kn, an = J[n + 'k']; v = an - kn; p, q = kn + v * a, kn + v * b; N = 10
    R = [[c + V((rr * math.cos(t), (0 if j == 0 or not tears else (.18, 0, .10, .24, .03)[i % 5]), rr * math.sin(t))) for i, t in enumerate(2 * math.pi * i / N for i in range(N))] for j, (c, rr) in enumerate(((p, r), (q, r * 1.12)))]; f.rings(R, m, n + 'leg')
def belt(f, m, k, y=2.66, h=.2, buckle='rust'): f.loft([(y - h / 2, 0, -.03, .75 * k, .60 * k), (y + h / 2, 0, -.05, .77 * k, .63 * k)], m, 'LowerTorso'); f.beam((0, y, -.60 * k), (0, y, -.76 * k), .32, .28, buckle, 'LowerTorso')
def hair(f, L, m2='kelpl', w=.17, cap=True, y=5.36):   # rambut rumput laut: (sudut, panjang)
    for i, (d, l) in enumerate(L):
        h = f.polar('Head', d, y)
        if h: p, n = h; pts = [p + V((0, .06, 0)) - n * .12, p + n * .06]; a = V((n.x, 0, n.z)).normalized(); pts += [p + a * (.12 + .05 * j) + V((0, -l * j / 4, 0)) + V((-a.z, 0, a.x)) * .05 * math.sin(j * 2 + i) for j in range(1, 5)]; f.ribbon(pts, [V((0, 1, 0)), n] + [a] * 4, w, m2 if i % 3 == 0 else 'kelp')
    if cap: f.loft([(5.30, 0, .05, .45, .50), (5.42, 0, .05, .36, .41), (5.51, 0, .05, .16, .2)], 'kelp', 'Head')
def beard(f, L, w=.15, y=4.42):
    for i, (x, l) in enumerate(L):
        p = f.bend((x, y, -.60 + .25 * x * x), 'Head'); a = V((x * .5, 0, -1)).normalized(); f.ribbon([p + a * (.05 + .10 * math.sin(j * .7)) + V((.05 * math.sin(j * 1.9 + i), -l * j / 5, 0)) for j in range(6)], [a] * 6, w, 'kelpl' if i % 3 == 1 else 'kelp')
def chain(f, pts, r=.10, m='iron'):   # mata rantai berselang tegak lurus
    pts = [V(p) for p in pts]; L = [(b - a).length for a, b in zip(pts, pts[1:])]; n = max(2, round(sum(L) / (r * 2.7)))
    def at(q):
        for a, b, l in zip(pts, pts[1:], L):
            if q <= l: return a + (b - a) * q / l
            q -= l
        return pts[-1]
    for i in range(n):
        a, b = at(sum(L) * i / n), at(sum(L) * (i + 1) / n); d = (b - a).normalized(); s = d.cross(V((0, 1, 0)) if abs(d.y) < .8 else V((1, 0, 0))).normalized(); s = s if i % 2 else d.cross(s); c = (a + b) / 2; h = (b - a).length * .66
        f.tube([c + d * h * math.cos(t) + s * r * .85 * math.sin(t) for t in [2 * math.pi * j / 8 for j in range(9)]], r * .34, m, 'deco', 5)
def chainwrap(f, part, path, r, off=.09, sub=4): q = [(a[0] + (b[0] - a[0]) * j / sub, a[1] + (b[1] - a[1]) * j / sub) for a, b in zip(path, path[1:]) for j in range(sub)] + [path[-1]]; H = [h for h in (f.polar(part, *p) for p in q) if h]; chain(f, [p + n * off for p, n in H], r)
def chain_band(f, part, y, a0, a1, w, m, off=.20):   # pita datar melingkari badan
    H_ = [h for h in (f.polar(part, a0 + (a1 - a0) * i / 14, y) for i in range(15)) if h]; pts = [p + n * off for p, n in H_]; up = f.bend((0, 1, 0), part) - f.bend((0, 0, 0), part); vs = []
    for p in pts: vs += [p - up * w / 2, p + up * w / 2]
    f.mesh(vs, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(pts) - 1)], m, 'deco', .06)
def plate_(f, p, a, c, W): f.mesh([p(a + u, b, c * 1.02) for u, b in ((-.08, 0), (0, .07), (.08, 0), (0, -.07))], [(0, 1, 2, 3)], 'glow', W, .03)
# ---------- senjata
def weapon_tools(f):   # alat menggambar senjata; pakai: p, plate, ring, grip, anchor, crust, sect, spike, d, e, s, g, W = weapon_tools(f)
    f.force = 'wpn'; g = V((0, 0, 0)); d = V((0, 0, -1)); e = V((0, -1, 0)); s = d.cross(e); p = lambda a, b=0, c=0: g + d * a + e * b + s * c; W = 'wpn'
    def plate(out, th, m): n = len(out); f.mesh([p(a, b, c) for c in (-th / 2, th / 2) for a, b in out], [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], m, W)
    def ring(a, r, th, m): f.tube([p(a + r * math.cos(t), r * math.sin(t)) for t in [2 * math.pi * j / 12 for j in range(13)]], th, m, W, 6)
    def grip(a0, a1, r, m='rope'):
        n = round((a1 - a0) / .12)
        for i in range(n): a = a0 + (a1 - a0) * i / n; f.rod(p(a), p(a + .105), r, m, W, 8)
    def anchor(L, R, th, m, sides=(1, -1), fl=.36, top=78, broken=()):
        for x in (1, -1):
            end = math.radians(top if x not in broken else 26); A = [end * i / 7 for i in range(8)]; c = [p(L - R * .92 * (1 - math.cos(a)), x * R * math.sin(a)) for a in A]; f.tube(c, [th * (1.25 - .55 * i / 7) for i in range(8)], m, W, 6)
            if x in broken: continue
            a = end; q = V((L - R * .92 * (1 - math.cos(a)), x * R * math.sin(a), 0)); tn = V((-.92 * math.sin(a), x * math.cos(a), 0)).normalized(); nn = V((tn.y, -tn.x, 0)) * x   # telapak jangkar: pelat runcing di ujung lengan
            V2 = lambda u, w, h: p(*(q + tn * u + nn * h)[:2], w); f.mesh([V2(fl * 1.15, 0, h) if i == 0 else V2(u, w, h) for h in (-.05, .06) for i, (u, w) in enumerate(((0, 0), (0, fl * .80), (-fl * .85, fl * .62), (-fl * .85, -fl * .62), (0, -fl * .80)))], [(0, 1, 2, 3, 4), (5, 6, 7, 8, 9)] + [(i, (i + 1) % 5, (i + 1) % 5 + 5, i + 5) for i in range(5)], m, W)
        f.lathe(p(L - .28 * R), p(L + .30 * R), [(0, th * 1.1), (.28 * R, th * 1.6), (.42 * R, th * 1.2), (.58 * R, th * .25)], m, W, 8)
    def crust(L):
        for a, b, c, r in L: v = (e * b + s * c).normalized(); f.cone((p(a) + v * abs(max(b, c, key=abs)), v), r, r, 'barn')
    def sect(R, m, n=8):   # potongan sepanjang senjata: (a, b bawah, b atas, setengah lebar)
        f.rings([[p(a, (lo + hi) / 2 + (hi - lo) / 2 * math.sin(t), w * math.copysign(abs(math.cos(t)) ** .7, math.cos(t))) for t in [2 * math.pi * (i + .5) / n for i in range(n)]] for a, lo, hi, w in R], m, W)
    def spike(q, u, L, r, m): f.lathe(q - u * .04, q + u * L, [(0, r), (L * .55, r * .62), (L + .04, r * .08)], m, W, 6)
    return p, plate, ring, grip, anchor, crust, sect, spike, d, e, s, g, W

# ---------- pose peraga: rh = genggaman kanan, d = arah ujung, off = letak tangan kiri di senjata, e = arah mata (opsional), lh = tangan kiri bebas, pole = arah siku
HOLDS = {}
THROW = dict(rh=(1.62, 5.12, .12), d=(-.10, .02, -1), lh=(-.95, 3.72, -1.60), poles=dict(R=(1, -.6, .3), L=(-1, -.5, .2)))
def solver(t):
    k = FAT[t]; reach = .30 * k ** .5
    def solve(w):
        J = SK.JOINTS; bend = Fig(RIG_H, 0, LEAN[t]).bend; a = math.radians(LEAN[t]); W = {'HumanoidRootPart': Matrix(), 'LowerTorso': Matrix()}; miss = 0
        def rot(q): return Matrix.Rotation(-q, 4, 'X')   # bungkuk ke depan (-z)
        def mat(part): o = bend((0, 0, 0), part); c = [bend(v, part) - o for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]; return Matrix.Translation(o) @ Matrix((c[0], c[1], c[2])).transposed().to_4x4()
        W['UpperTorso'], W['Head'] = mat('UpperTorso'), mat('Head')
        h = HOLDS[w['hold']] if w else dict(rh=(SX[t] + .16, 2.12, -.42), d=(0, -.1, -1), lh=(-SX[t] - .16, 2.12, -.42)); d = V(h['d']).normalized(); P = h.get('poles', {})
        def frame(y, z): y = V(y).normalized(); z = V(z); z = (z - y * z.dot(y)).normalized(); x = y.cross(z); return Matrix((x, y, z)).transposed()
        def put(part, R, at): W[part] = Matrix.Translation(at) @ R.to_4x4() @ Matrix.Translation(-V(J[part][2]))
        lh = V(h['lh']) if 'lh' in h else V(h['rh']) + d * w['off']; ld = V(h.get('ld', (0, -.1, -1))).normalized() if 'lh' in h else d   # ld / le = arah & mata senjata tangan kiri
        for S, x, g, ax in (('Right', 1, V(h['rh']), d), ('Left', -1, lh, ld)):
            sh = W['UpperTorso'] @ V((x * SX[t], SHY, 0)); fore = V((0, -1, 0)); E_ = h.get('e') if S == 'Right' or 'lh' not in h else h.get('le'); pole = V(P.get(S[0], (x * .7, -.2, .9))); l1, l2 = SHY - ELY, ELY - WRY
            for _ in range(12):
                up = -fore if E_ is None else -V(E_); up = up - ax * up.dot(ax); up = up.normalized() if up.length > .15 else V((0, 0, 1)); wr = g + up * reach
                s0, el, wr, over = ik(sh, wr, l1, l2, pole); fore = (wr - el).normalized()
            miss = max(miss, over); fz = lambda v: V((0, 0, 1)) if abs(v.normalized().z) < .8 else V((0, 1, 0))
            put(S + 'UpperArm', frame(s0 - el, fz(s0 - el)), s0); put(S + 'LowerArm', frame(el - wr, fz(el - wr)), el); put(S + 'Hand', frame(up, -ax), wr)
        for S, x, deg in (('Right', 1, -7), ('Left', -1, 7)):
            R = Matrix.Rotation(math.radians(deg), 3, 'X') @ Matrix.Rotation(math.radians(x * 3), 3, 'Z'); put(S + 'UpperLeg', R, V(J[S + 'UpperLeg'][2])); W[S + 'LowerLeg'] = W[S + 'UpperLeg'].copy(); put(S + 'Foot', Matrix.Identity(3), W[S + 'LowerLeg'] @ V(J[S + 'Foot'][2]))
        return W, W['RightHand'] @ Matrix.Translation((SK.SHX, SK.GRIP, 0)), miss
    return solve

def run(t, height, outfit, weapons):   # weapons = {nama: (fungsi(f), hold, off[, fungsi senjata tangan kiri])}
    k = FAT[t]; SK.SPECIES = SPECIES; SK.NAMES = NAMES; SK.GRID = GRID; SK.SHX = SX[t]; SK.GRIP = WRY - .30 * k ** .5
    for S, x in (('Left', -1), ('Right', 1)):
        for part, y, X in (('UpperArm', SHY, SX), ('LowerArm', ELY, SX), ('Hand', WRY, SX), ('UpperLeg', 2.20, HX), ('LowerLeg', 1.27, HX), ('Foot', .30, HX)): n, par, _ = SK.JOINTS[S + part]; SK.JOINTS[S + part] = (n, par, (x * X[t], y, 0))
    SK.solve = solver(t)
    def build(m):
        K.model = m; K.tier = t; f = Fig(RIG_H); outfit(f, t)
        for n, (fn, hold, off, *left) in weapons.items():
            w = m.weapon(n, hold, off); old = K.r15
            for fn_, w_ in [(fn, w)] + [(q, w + '_Off') for q in left]: K.r15 = lambda part, c, w=w_: w; fn_(Fig(RIG_H))
            K.r15 = old
    SK.run(t, height, build)
