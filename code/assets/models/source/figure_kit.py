# Kit tokoh bersama untuk sketsa musuh (dipakai drowned_sketch.py & pirate_sketch.py; hanya di dalam Blender).
# Fig = tokoh berskala di rig R15 (tinggi 5,457, depan = -z), badan boleh membungkuk; ik = lengan/kaki; hem/cuff = kain robek; chain* = rantai & pita.
import math
import sketch_kit as K
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
RIG_H = 5.457
class Fig:
    def __init__(s, h, ox=0, lean=0): s.k = h / RIG_H; s.o = V((ox, 0, 0)); s.a = math.radians(lean); s.parts = {}; s.tree = {}
    def bend(s, v, part):   # dada berputar di pinggang; kepala ikut pindah tetapi hampir tegak
        v = V(v); r = lambda q, c, a: V((q.x, c.y + (q.y - c.y) * math.cos(a) + (q.z - c.z) * math.sin(a), c.z - (q.y - c.y) * math.sin(a) + (q.z - c.z) * math.cos(a)))
        w = V((0, 2.6, 0)); n = V((0, 4.2, 0))
        if part == 'Head': return r(v, n, s.a * .25) + r(n, w, s.a) - n + V((0, -.06, -.10)) * (s.a > 0)
        return r(v, w, s.a) if part == 'UpperTorso' else v
    def P(s, v, part=None): return s.bend(v, part) * s.k + s.o
    def add(s, part, vs, fs): s.parts.setdefault(part, []).append(([V(v) for v in vs], fs)); s.tree.pop(part, None)
    def mesh(s, vs, fs, m, part=None, solid=0): w = [s.P(v, part) for v in vs]; s.add(part, w, fs); return K.mesh(w, fs, m, False, solid * s.k)
    def beam(s, p, q, w, h, m, part=None, up=(0, 1, 0)): K.beam(s.P(p, part), s.P(q, part), w * s.k, h * s.k, m, up)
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
def hem(f, y0, y1, w, d, m, part, seed=0, a0=0, a1=360, n=16, flare=1.12, solid=.05, cz=0, deep=1):   # kain melingkar bertepi robek
    vs = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n); cut = (.0, .30, .08, .42, .16, .36, .02)[(i * 3 + seed) % 7] * deep
        for y, k in ((y0, 1), (y1 + cut, flare)): vs.append((w * k * math.cos(a), y, cz + d * k * math.sin(a)))
    f.mesh(vs, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], m, part, solid)
def cuff(f, J, n, m, a, b, r, tears=True):   # celana di tulang kering, tepi robek
    _, kn, an = J[n + 'k']; v = an - kn; p, q = kn + v * a, kn + v * b; N = 10
    R = [[c + V((rr * math.cos(t), (0 if j == 0 or not tears else (.18, 0, .10, .24, .03)[i % 5]), rr * math.sin(t))) for i, t in enumerate(2 * math.pi * i / N for i in range(N))] for j, (c, rr) in enumerate(((p, r), (q, r * 1.12)))]; f.rings(R, m, n + 'leg')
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
