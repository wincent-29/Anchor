# Sketsa Drowned d1-d4 dari banyak sudut.  python drowned_sketch.py [folder render] [nama tampak ...]  -> ../sketches/Drowned_*.png (memanggil Blender sendiri)
# Satuan & sendi sama dengan skeleton_sketch.py (R15, tinggi 5,457, depan = -z). Badan membungkuk lewat LEAN: hanya pose, model akhirnya tetap tegak.
import math, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
RIG_H = 5.457
ALT = ('serpent', 'saw', 'bell')   # pilihan senjata d4
TIERS = dict(d1=5.0, d2=5.5, d3=6.5, d4=8.0)
GAP = dict(man=11.4, d1=7.0, d2=1.8, d3=-5.2, d4=-14.4)
LEAN = dict(d1=13, d2=15, d3=14, d4=15)
FAT = dict(d1=1.0, d2=1.14, d3=.84, d4=1.32)
COLORS = dict(abyss=(.075, .135, .22), abyssd=(.04, .075, .135), cloak=(.17, .075, .125), skin=(.19, .32, .36), skind=(.10, .19, .23), dark=(.02, .03, .04), glow=(.30, .80, 1), kelp=(.09, .15, .04), kelpl=(.17, .22, .06), barn=(.62, .57, .46), coral=(.52, .17, .12), corall=(.62, .33, .20),
              rust=(.30, .14, .07), iron=(.12, .14, .17), steel=(.30, .35, .39), brass=(.45, .27, .07), patina=(.13, .30, .25), wood=(.20, .11, .055), woodd=(.11, .065, .04), rope=(.45, .34, .19), canvas=(.17, .15, .11), cloth=(.26, .20, .13),
              shirt=(.42, .40, .33), coat=(.045, .10, .115), sail=(.40, .37, .28), shell=(.33, .11, .08), tooth=(.75, .70, .55), man=(.55, .66, .74))

def build():
    import sketch_kit as K
    from mathutils import Vector as V
    from mathutils.bvhtree import BVHTree
    K.COL.update(COLORS)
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
    # ---------- badan
    def body(f, t, grips, poles={}, skin='skin'):
        k = FAT[t]; U, H, T = 'UpperTorso', 'Head', 'LowerTorso'; J = {}; slim = t == 'd3'; skin = 'abyss' if slim else skin; web = 'abyssd' if slim else 'skind'; leg = dict(d3='woodd', d4='coat').get(t, 'cloth')
        f.loft([(2.50, 0, 0, .44, .32), (2.85, 0, -.01, .47, .34), (3.2, 0, 0, .60, .42), (3.65, 0, .03, .78, .47), (4.0, 0, .07, .82, .42), (4.22, 0, .08, .52, .32), (4.36, 0, .06, .24, .24)] if slim else [(2.55, 0, -.02, .66 * k, .50 * k), (2.85, 0, -.10, .76 * k, .62 * k), (3.2, 0, -.10, .80 * k, .64 * k), (3.65, 0, 0, .88 * k, .56 * k), (4.0, 0, .06, .92 * k, .50 * k), (4.22, 0, .08, .62 * k, .38 * k), (4.36, 0, .06, .30, .28)], skin, U)
        f.loft([(2.15, 0, 0, .56 * k, .40 * k), (2.4, 0, 0, .68 * k, .48 * k), (2.68, 0, -.02, .68 * k, .52 * k)], leg, T)
        if True:
            f.loft([(4.26, 0, -.12, .30, .32), (4.40, 0, -.10, .45, .46), (4.68, 0, -.04, .52, .53), (5.02, 0, .02, .50, .54), (5.28, 0, .04, .42, .47), (5.457, 0, .05, .18, .22)], skin, H)
            for x in (-1, 1):
                f.beam((x * .22, 4.92, -.40), (x * .22, 4.92, -.565), .27, .19, 'dark', H); f.beam((x * .215, 4.905, -.5), (x * .215, 4.905, -.60), .15, .11, 'glow', H)
                f.mesh([(x * .02, 5.00, -.53), (x * .44, 5.09, -.44), (x * .44, 5.20, -.36), (x * .02, 5.12, -.50), (x * .02, 4.97, -.68), (x * .42, 5.06, -.60), (x * .42, 5.15, -.50), (x * .02, 5.09, -.62)], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], skin, H)   # alis tebal turun ke tengah
                if not slim: f.mesh([(x * .47, 4.62, .02), (x * .74, 4.52, .16), (x * .66, 4.74, .12), (x * .88, 4.86, .22), (x * .68, 4.95, .14), (x * .76, 5.16, .20), (x * .47, 5.02, .04)], [tuple(range(7))], web, H, .05)   # sirip telinga
            f.mesh([(-.09, 4.72, -.54), (.09, 4.72, -.54), (.05, 4.96, -.52), (-.05, 4.96, -.52), (0, 4.71, -.70), (0, 4.94, -.60)], [(0, 1, 4), (0, 4, 5, 3), (1, 2, 5, 4), (2, 3, 5), (0, 3, 2, 1)], skin, H)
            f.beam((0, 4.55, -.40), (0, 4.55, -.575), .54, .15, 'dark', H); f.beam((0, 4.44, -.30), (0, 4.44, -.62), .60, .11, skin, H)
            for x, h in ((-.18, .12), (.19, .10), (.03, .06)): f.beam((x, 4.47, -.575), (x, 4.49 + h, -.575), .09, .06, 'tooth', H)
        for n, x in (('R', 1), ('L', -1)):   # lengan panjang, lengan bawah besar
            g, d = grips[n]; g = V(g); sh = f.bend((x * 1.02 * (1 + (k - 1) * .8), 3.98, .06), U); fore = V((0, -1, 0)); pole = poles.get(n, (x * .7, -.2, .9))
            for _ in range(8): s0, el, wr, over = ik(sh, g - fore * .30 * k ** .5, .80, .82, pole); fore = (wr - el).normalized()
            if over > .02: print('LEPAS', t, n, round(over, 2))
            J[n] = (s0, el, wr, g); A = n + 'arm'; q = el - s0
            f.lathe(s0 + (s0 - el).normalized() * .12, el, [(-.12, .10 * k), (-.04, .22 * k), (.08, .31 * k), (.22, .335 * k), (.42, .30 * k), (.72, .22 * k), (q.length + .12, .21 * k)], skin, A, 12)
            f.lathe(el - fore * .12, wr, [(0, .14 * k), (.10, .22 * k), (.42, .31 * k), (.72, .27 * k), ((wr - el).length + .12, .20 * k)], skin, A)
            if d:   # kepalan menggenggam
                d = V(d).normalized(); up = (fore - d * fore.dot(d)); up = up.normalized() if up.length > .1 else V((0, 0, 1)); side = d.cross(up)
                f.beam(wr - fore * .05, g + up * .02, .34 * k, .30 * k, skin, A, d)
                for i in range(4): c = g + d * (i - 1.5) * .125 * k; f.beam(c - up * .19 * k, c + up * .19 * k, .115 * k, .40 * k, skin, A, side)
                f.beam(g - up * .10 + side * x * -.22 * k + d * -.05, g + up * .12 + side * x * -.22 * k + d * .26, .13 * k, .12 * k, skin, A)
            else:   # telapak berselaput
                f.beam(wr - fore * .05, wr + fore * .28 * k, .36 * k, .20 * k, skin, A, (1, 0, 0)); z = V((0, 0, 1)); z = (z - fore * z.dot(fore)).normalized()
                for i in range(4): b = wr + fore * .26 * k + z * (i - 1.5) * .105 * k; m = b + fore * .17 * k; f.beam(b, m, .10 * k, .11 * k, skin, A, z); f.beam(m, m + fore * .15 * k + V((-x * .08, 0, 0)), .08 * k, .09 * k, web, A, z)
                b = wr + fore * .10 * k - z * .20 * k; f.beam(b, b + fore * .22 * k - z * .10 * k, .10 * k, .11 * k, skin, A)
        for n, x in (('R', 1), ('L', -1)):   # kaki pendek tebal, telapak lebar
            h = V((x * .40 * k, 2.3, 0)); an = V((x * .52 * k, .30, .16 if n == 'R' else -.16)); _, kn, an, _ = ik(h, an, 1.02, 1.04, (x * .25, 0, -1)); J[n + 'k'] = (h, kn, an); A = n + 'leg'
            f.lathe(h, kn, [(0, .36 * k), (.4, .34 * k), ((kn - h).length, .25 * k)], leg, A); f.lathe(kn, an, [(0, .23 * k), (.35, .26 * k), ((an - kn).length, .17 * k)], skin, A)
            if True:
                f.beam(an + V((0, -.12, .24)), an + V((0, -.15, -.30)), .34 * k, .26, skin, A)
                T3 = [an + V((x * .06 + (i - 1) * .25 * k, -.24, -.72 + .07 * abs(i - 1))) for i in range(3)]
                for i, q in enumerate(T3): f.lathe(an + V(((i - 1) * .11 * k, -.17, -.22)), q, [(0, .11 * k), ((q - an).length * .75, .085 * k)], skin, A, 6)
                f.mesh([an + V((-.17 * k, -.22, -.2)), an + V((.17 * k, -.22, -.2)), T3[2] + V((0, -.02, .12)), (T3[1] + T3[2]) / 2 + V((0, -.02, .22)), T3[1] + V((0, -.02, .1)), (T3[0] + T3[1]) / 2 + V((0, -.02, .22)), T3[0] + V((0, -.02, .12))], [tuple(range(7))], web, A, .05)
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
    # ---------- senjata: g = pusat genggaman kanan, d = arah kepala senjata, e = bidang lengan jangkar
    def weapon(f, g, d, e, kind):
        g = V(g); d = V(d).normalized(); e = V(e); e = (e - d * e.dot(d)).normalized(); s = d.cross(e); p = lambda a, b=0, c=0: g + d * a + e * b + s * c; W = 'wpn'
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
        if kind == 'kedge':   # d1: jangkar sekoci, satu tangan
            f.rod(p(-.42), p(1.75), .075, 'rust', W, 8); ring(-.58, .16, .045, 'rust'); grip(-.28, .30, .10); f.rod(p(.46, 0, -.42), p(.46, 0, .42), .065, 'wood', W, 7); anchor(1.75, .62, .085, 'rust', fl=.24); crust([(1.2, .06, 0, .07), (1.32, 0, .06, .055), (.8, 0, -.06, .06)])
            f.ribbon([p(1.45, .05), p(1.40, .05) + V((.05, -.2, -.04)), p(1.40, .05) + V((-.02, -.42, -.04)), p(1.40, .05) + V((.04, -.62, -.04))], [V((0, 0, -1))] * 4, .14, 'kelp')
        if kind == 'maul':   # d2: tiang tambat kapal bergagang
            f.rod(p(-1.35), p(2.35), .095, 'wood', W, 8); f.rod(p(-1.45), p(-1.28), .15, 'iron', W, 8); grip(-1.15, .35, .125); L = 2.15
            f.lathe(p(L, -.78), p(L, .78), [(0, .40), (.10, .46), (.34, .46), (.42, .36), (1.14, .36), (1.22, .46), (1.46, .46), (1.56, .40)], 'iron', W, 12)
            for b in (-.27, .16): f.lathe(p(L, b), p(L, b + .12), [(0, .40), (.12, .40)], 'rope', W, 12)
            f.rod(p(2.2), p(2.66), .13, 'rust', W, 8)
            for b, c, r in ((.62, .44, .13), (.50, .45, .09), (.74, .43, .08), (-.58, .45, .12), (-.70, .43, .08), (-.52, -.45, .12), (.60, -.45, .13), (.70, -.43, .08)): f.cone((p(L + .05 * (r > .1), b, c), s * (1 if c > 0 else -1)), r, r, 'barn')
            for b, r in ((.6, .13), (-.62, .12), (.72, .08)): f.cone((p(L + .45, b), d), r, r, 'barn')
        if kind == 'scythe':   # d3: lengan jangkar patah diikat ke gagang kayu apung = sabit
            f.tube([p(-1.75, .03), p(-.9, -.03), p(0, 0), p(1.1, .05), p(2.1, 0), p(2.95, 0)], [.075, .085, .085, .085, .09, .075], 'wood', W, 8); grip(-1.0, .32, .115)
            plate([(3.02, -.34), (3.20, .05), (3.16, .60), (2.95, 1.15), (2.58, 1.62), (2.02, 1.98), (2.30, 1.52), (2.52, 1.05), (2.64, .58), (2.62, .05), (2.70, -.34)], .13, 'rust'); plate([(3.06, .10), (3.03, .58), (2.84, 1.08), (2.50, 1.50), (2.72, 1.08), (2.84, .58), (2.84, .10)], .19, 'iron')
            plate([(2.78, 1.36), (3.02, 1.74), (2.52, 1.66)], .12, 'rust')   # kait telapak jangkar
            for a in (2.50, 2.62, 2.74, 2.86): f.rod(p(a - .05, -.03), p(a + .05, .03), .165, 'rope', W, 8)
            f.tube([p(2.48, -.12), p(3.0, .16)], .05, 'rope', W, 5); f.tube([p(3.0, -.14), p(2.5, .16)], .05, 'rope', W, 5); crust([(3.02, -.02, .14, .09), (2.9, .2, -.14, .08)])
            for a, b, l in ((2.45, -.10, .8), (2.55, .10, .55), (2.70, 1.1, .5)): f.ribbon([p(a, b) + V((.05 * math.sin(i * 1.8 + a), -l * i / 5, -.06)) for i in range(6)], [V((0, 0, -1))] * 6, .12, 'kelp')
        def sect(R, m, n=8):   # potongan sepanjang senjata: (a, b bawah, b atas, setengah lebar)
            f.rings([[p(a, (lo + hi) / 2 + (hi - lo) / 2 * math.sin(t), w * math.copysign(abs(math.cos(t)) ** .7, math.cos(t))) for t in [2 * math.pi * (i + .5) / n for i in range(n)]] for a, lo, hi, w in R], m, W)
        def spike(q, u, L, r, m): f.lathe(q - u * .04, q + u * L, [(0, r), (L * .55, r * .62), (L + .04, r * .08)], m, W, 6)
        if kind in ('serpent', 'saw', 'bell'): f.rod(p(-1.30), p(-1.08), .24, 'brass', W, 10); grip(-1.0, .40, .175)
        if kind == 'serpent':   # A: patung haluan ular laut di ujung patahan tiang
            f.rod(p(-1.1), p(1.35), .14, 'wood', W, 9); [f.rod(p(a), p(a + .13), .215, 'brass', W, 10) for a in (.46, 1.0)]
            f.tube([p(1.10, 0), p(1.40, -.05), p(1.72, -.14), p(2.02, -.06), p(2.30, .14)], [.20, .27, .33, .37, .40], 'wood', W, 9)
            for a, b, r_ in ((1.42, -.05, .30), (1.76, -.13, .36)): f.rod(p(a - .05, b), p(a + .05, b), r_, 'brass', W, 10)
            sect([(2.05, -.12, .52, .36), (2.35, .04, .78, .47), (2.70, .16, .84, .46), (3.05, .22, .68, .34), (3.45, .26, .60, .28), (3.72, .30, .58, .20), (3.80, .36, .50, .10)], 'wood', 10)
            sect([(2.05, -.42, .10, .34), (2.40, -.56, -.12, .38), (2.80, -.66, -.38, .31), (3.20, -.70, -.50, .23), (3.44, -.68, -.56, .12)], 'wood', 10)
            f.lathe(p(2.25, -.02), p(3.0, -.10), [(0, .20), (.25, .25), (.55, .17), (.80, .04)], 'glow', W, 8)   # kabut menyala di rahang
            for c in (-1, 1):
                sect_ = [p(2.42, .66, c * .44), p(2.72, .74, c * .47), p(3.02, .60, c * .34)]; f.tube(sect_, [.07, .10, .05], 'brass', W, 6)   # alis
                f.lathe(p(2.74, .56, c * .36), p(2.74, .56, c * .50), [(0, .13), (.10, .12), (.14, .06)], 'glow', W, 8); f.lathe(p(3.62, .50, c * .14), p(3.62, .54, c * .21), [(0, .05), (.07, .05)], 'dark', W, 6)
                for a, b, L in ((3.62, .32, .20), (3.36, .27, .28), (3.10, .24, .20), (2.86, .20, .16)): spike(p(a, b, c * (.17 if a > 3.5 else .24)), -e, L, .055, 'tooth')
                for a, b, L in ((3.30, -.54, .17), (3.04, -.46, .21), (2.78, -.38, .16)): spike(p(a, b, c * .20), e, L, .05, 'tooth')
                f.tube([p(2.38, .66, c * .26), p(2.05, .92, c * .40), p(1.68, 1.02, c * .52), p(1.34, .94, c * .62)], [.13, .11, .08, .015], 'corall', W, 7)   # tanduk karang
                f.mesh([p(a, b, c * w_) for a, b, w_ in ((2.30, .30, .44), (2.02, .52, .80), (2.08, .26, .72), (1.80, .22, .90), (1.98, .02, .70), (1.86, -.22, .76), (2.24, -.20, .40))], [tuple(range(7))], 'patina', W, .06)   # insang sirip
            for a, b, h in ((2.10, .50, .40), (1.82, .22, .40), (1.52, .20, .34), (1.26, .18, .26)): f.mesh([p(a + .16, b), p(a - .16, b - .06), p(a - .26, b + h)], [(0, 1, 2)], 'patina', W, .07)
            crust([(1.60, -.36, 0, .13), (1.48, -.28, .12, .10)])
            for q, l in ((p(3.0, -.66), .55), (p(2.75, -.64), .8), (p(2.3, -.5), .6)): f.ribbon([q + V((.05 * math.sin(i * 1.8), -l * i / 4, 0)) for i in range(5)], [V((0, 0, -1))] * 5, .15, 'kelp')
        if kind == 'saw':   # B: moncong hiu gergaji raksasa jadi pedang besar
            f.rod(p(-1.1), p(.5), .13, 'wood', W, 8)
            sect([(.62, -.30, .30, .16), (1.0, -.34, .34, .15), (3.2, -.24, .24, .11), (3.95, -.20, .20, .09), (4.12, -.10, .10, .05)], 'barn', 8); sect([(.8, -.09, .09, .19), (3.6, -.05, .05, .125)], 'woodd', 6)
            for i in range(8):
                a = .98 + i * .39; h = .34 - .010 * i
                for c in (-1, 1): L = .40 - .022 * i; f.mesh([p(a - .11, c * (h - .05)), p(a + .11, c * (h - .05)), p(a + .13, c * (h + L))], [(0, 1, 2)], 'tooth', W, .11)
            for i in range(5): [f.mesh([p(1.2 + i * .5 + u, b, c * (.195 - .013 * i)) for u, b in ((-.12, 0), (0, .075), (.12, 0), (0, -.075))], [(0, 1, 2, 3)], 'glow', W, .03) for c in (-1, 1)]
            for c in (-1, 1): f.tube([p(.56, 0), p(.54, c * .36), p(.66, c * .66), p(.98, c * .84)], [.17, .16, .13, .02], 'shell', W, 8); f.tube([p(.66, c * .52), p(.92, c * .54), p(1.06, c * .66)], [.09, .06, .01], 'shell', W, 6)   # pelindung = capit kepiting
            f.rod(p(.40), p(.66), .24, 'brass', W, 10); crust([(1.05, .20, .12, .10), (1.15, -.15, -.12, .11)])
        if kind == 'bell':   # C: lonceng kapal jadi godam
            f.rod(p(-1.1), p(2.9), .14, 'wood', W, 9); [f.rod(p(a), p(a + .13), .21, 'iron', W, 10) for a in (.46, 1.35)]; L = 2.45
            f.lathe(p(L, .42), p(L, -1.0), [(0, .16), (.08, .40), (.22, .52), (.62, .58), (.95, .70), (1.16, .88), (1.28, .90), (1.29, .80), (1.10, .72)], 'brass', W, 16); f.lathe(p(L, .06), p(L, -1.0), [(0, .60), (.10, .605)], 'patina', W, 16); f.lathe(p(L, -.55), p(L, -1.0), [(0, .745), (.09, .80)], 'patina', W, 16)
            f.lathe(p(L, -.66), p(L, -.73), [(0, .70), (.07, .715)], 'glow', W, 16); f.lathe(p(L, -.72), p(L, -1.16), [(0, .07), (.14, .08), (.22, .19), (.34, .17), (.40, .08)], 'iron', W, 9)
            f.lathe(p(L, .36), p(L, 1.02), [(0, .30), (.10, .36), (.52, .40), (.60, .34)], 'wood', W, 10); [f.rod(p(L, b), p(L, b + .10), .43, 'iron', W, 10) for b in (.50, .78)]; f.beam(p(L - .24, .40), p(L + .24, .40), .30, .30, 'iron', W, e)
            crust([(L - .50, -.20, .20, .13), (L + .38, -.10, -.42, .13)]); chain(f, [p(1.55), p(1.8, .30), p(L - .1, .72)], .09)
        if kind == 'great':   # d4: jangkar utama kapal
            f.rod(p(-1.15), p(3.05), .15, 'iron', W, 8); ring(-1.42, .28, .08, 'iron'); grip(-.98, .36, .185); f.beam(p(.72, 0, -.72), p(.72, 0, .72), .28, .28, 'wood', W, d); [f.beam(p(.72, 0, c - .05), p(.72, 0, c + .05), .33, .33, 'brass', W, d) for c in (-.52, .52)]
            anchor(3.05, 1.35, .20, 'iron', fl=.56, top=76); [f.rod(p(a), p(a + .14), .21, 'brass', W, 8) for a in (1.15, 2.15)]
            for a in (1.42, 1.66, 1.90): [plate_(f, p, a, c, W) for c in (-.155, .155)]   # guratan kabut menyala di batang
            crust([(2.5, .15, 0, .14), (2.62, 0, .16, .11), (2.45, 0, -.16, .12)]); chain(f, [p(-1.62), p(-1.75) + V((-.1, -.35, -.05)), p(-1.70) + V((-.16, -.95, 0)), p(-1.70) + V((-.10, -1.55, .05))], .15)
        if kind.startswith('harpoon'):
            t = int(kind[-1]); m = {1: 'rust', 2: 'iron', 3: 'patina'}[t]; w = {1: .065, 2: .075, 3: .085}[t]; f.rod(p(-2.1), p(2.0), w, 'wood' if t < 3 else 'woodd', W, 7); f.rod(p(1.75), p(2.7), w * 1.15, m, W, 7, w * .7); grip(-.25, .28, w + .03)
            if t == 1: plate([(3.15, 0), (2.62, .20), (2.70, .05), (2.62, 0), (2.70, -.05), (2.62, -.20)], .07, m)
            if t == 2: plate([(3.3, 0), (2.55, .27), (2.68, .07), (2.68, -.07), (2.55, -.27)], .08, m); plate([(2.55, 0), (2.1, .22), (2.2, .05), (2.2, -.05), (2.1, -.22)], .08, m); f.rod(p(1.60), p(1.76), .13, 'rope', W, 8); crust([(1.9, .08, 0, .08), (1.3, 0, .07, .07)])
            if t == 3:
                f.beam(p(2.45, -.42), p(2.45, .42), .13, .13, 'brass', W, d)
                for b, l in ((-.40, 3.15), (0, 3.45), (.40, 3.15)): plate([(l, b), (l - .38, b + .13), (l - .30, b + .045), (2.45, b + .045), (2.45, b - .045), (l - .30, b - .045), (l - .38, b - .13)], .09, m)
                f.rod(p(1.65), p(1.85), .15, 'brass', W, 8)
            if t < 3: f.tube([p(-1.95) + V((0, -.02, 0)), p(-2.0) + V((.1, -.35, .02)), p(-1.8) + V((.16, -.75, .05)), p(-1.5) + V((.1, -1.0, .1))], .035, 'rope', W, 5)
    def plate_(f, p, a, c, W): f.mesh([p(a + u, b, c * 1.02) for u, b in ((-.08, 0), (0, .07), (.08, 0), (0, -.07))], [(0, 1, 2, 3)], 'glow', W, .03)
    # ---------- pose
    HOLD = dict(d1=dict(kind='kedge', rh=(1.30, 2.45, -1.05), d=(.34, .86, -.42), e=(1, -.3, .15)), d2=dict(kind='maul', rh=(.62, 3.10, -1.36), d=(.52, .80, -.20), e=(.82, -.5, 0), off=-.78, pole=(-1, -.1, -.1)), d3=dict(kind='scythe', rh=(.46, 3.02, -1.12), d=(.56, .80, -.20), e=(.82, -.56, 0), off=-.78, pole=(-1, -.2, .1)), d4=dict(kind='saw', rh=(1.0, 2.80, -1.22), d=(.82, -.36, -.20), e=(.4, .9, 0), off=-.90))
    def figure(t, ox=0, mode='hold', kind=None):   # mode: hold / bare / throw
        f = Fig(TIERS[t], ox, LEAN[t]); k = FAT[t]; h = HOLD[t]; U, H, T = 'UpperTorso', 'Head', 'LowerTorso'; poles = {}; w = None
        rest = lambda x: ((x * 1.30 * k ** .7, 2.12, -.42), None)
        if mode == 'bare': g = dict(R=rest(1), L=rest(-1))
        elif mode == 'throw': d = V((-.10, .02 if t != 'd3' else .20, -1)); g = dict(R=((1.62 * k ** .5, 5.12 if t != 'd3' else 5.42, .12), d), L=((-.95, 3.72, -1.75), None)); poles = dict(R=(1, -.6, .3), L=(-1, -.5, .2)); w = ('harpoon' + t[1], d, (1, .3, 0))
        else:
            d = V(h['d']).normalized(); g = dict(R=(h['rh'], d), L=(V(h['rh']) + d * h['off'], d) if 'off' in h else rest(-1)); poles = dict(L=h['pole']) if 'pole' in h else {}; w = (kind or h['kind'], d, h['e'])
        J = body(f, t, g, poles)
        if w: weapon(f, g['R'][0], w[1], w[2], w[0])
        if t == 'd1':   # kelasi yang tenggelam
            for n in 'RL': armfin(f, J, n); cuff(f, J, n, 'cloth', -.05, .55, .30)
            f.loft([(2.95, 0, -.10, .81, .67), (3.2, 0, -.10, .84, .68), (3.65, 0, 0, .92, .60), (4.0, 0, .06, .96, .54), (4.16, 0, .07, .76, .46)], 'shirt', U); hem(f, 3.0, 2.72, .82, .68, 'shirt', U, 2, cz=-.10, flare=1.02, n=20)
            for y, a, b, z in ((3.22, .855, .695, -.10), (3.52, .905, .635, -.03), (3.82, .95, .58, .03)): f.loft([(y - .055, 0, z, a, b), (y + .055, 0, z, a + .005, b)], 'coat', U)   # garis baju pelaut
            belt(f, 'rope', 1.0, buckle='rope'); hair(f, [(200, .75), (225, .5), (315, .45), (340, .8), (0, .95), (25, 1.0), (50, 1.15), (75, 1.0), (100, 1.2), (125, 1.0), (150, 1.15), (175, .9)])
            f.wrap(U, [(216, 4.12), (236, 4.0), (262, 3.6), (292, 3.15), (318, 2.95)], .20, 'kelp', .08); f.wrap(U, [(128, 4.05), (100, 3.6), (70, 3.2), (40, 2.95)], .20, 'kelp', .08); f.hang(f.polar(U, 318, 3.0), .75, .18, 'kelpl'); f.hang(f.polar(U, 245, 3.85), .55, .14, 'kelpl'); f.hang(f.polar(U, 70, 3.25), .8, .16, 'kelpl')
            f.barnacles(H, [(352, 4.72, .085)]); f.barnacles(U, [(205, 3.75, .11), (60, 3.85, .10)])
        if t == 'd2':   # papan lambung & teritip
            for n in 'RL': armfin(f, J, n, k=1.1); cuff(f, J, n, 'cloth', -.05, .45, .34)
            for i, (a, y0, y1) in enumerate(((228, 2.95, 4.08), (249, 2.78, 4.14), (270, 2.86, 4.06), (291, 2.74, 4.14), (312, 2.92, 4.04))):   # papan lambung kapal di dada
                A, B, M = f.polar(U, a, y0 + .1), f.polar(U, a, y1 - .1), f.polar(U, a, (y0 + y1) / 2); nn = (A[1] + B[1]).normalized(); q = max(0, max((M[0] - (A[0] + B[0]) / 2).dot(nn), 0)); u = (B[0] - A[0]).normalized(); f.beam(A[0] + nn * (q + .07) - u * .1, B[0] + nn * (q + .07) + u * .1, .35, .11, 'wood' if i % 2 else 'woodd', 'plank', nn)
            for y in (3.12, 3.72): chain_band(f, U, y, 214, 326, .15, 'iron')
            for y in (3.12, 3.72): chain_band(f, U, y, 324, 576, .13, 'rope', .05)
            hem(f, 2.66, 1.45, .80, .62, 'sail', T, 1, 20, 160, 10); hem(f, 2.66, 1.7, .80, .62, 'sail', T, 4, 200, 340, 10); belt(f, 'rope', 1.13, buckle='iron')
            sh = J['R'][0]; f.raw(); c = V((sh.x + .08, sh.y + .10, sh.z)); f.rings([[c + V((R * math.cos(q) * (1 if math.cos(q) > 0 else .8), y, R * 1.0 * math.sin(q))) for q in [2 * math.pi * i / 12 for i in range(12)]] for y, R in ((-.42, .66), (-.10, .64), (.18, .52), (.36, .30), (.42, .10))], 'woodd', 'pad')   # bahu kanan = bongkah teritip
            import random; rn = random.Random(4)
            for i in range(64):   # sebaran merata (spiral), ukuran acak
                y = 1 - (i + .5) / 64 * 1.35; a = i * 2.39996; q = math.sqrt(max(0, 1 - y * y)); u = V((q * math.cos(a), y, q * math.sin(a)))
                if u.x < -.55: continue
                hit = f.ray('pad', c + u * 2, c); big = rn.random() < .3; rr = rn.uniform(.15, .20) if big else rn.uniform(.08, .12); hit and f.cone((hit[0], (hit[1] + u).normalized()), rr, rr * rn.uniform(1.1, 1.7), 'barn')
            f.barnacles(H, [(35, 5.22, .13), (75, 5.05, .12), (10, 4.85, .09), (330, 5.28, .09)]); f.barnacles(U, [(60, 4.0, .15), (95, 3.9, .13), (120, 3.55, .14), (70, 3.45, .12), (85, 3.05, .11)])
            beard(f, [(-.34, .62), (-.20, .85), (-.05, 1.0), (.10, .92), (.24, .8), (.36, .6)]); hair(f, [(130, .55), (155, .7), (180, .6), (205, .45)])
            f.hang(f.polar(U, 120, 3.95), 1.3, .20, 'kelp'); f.hang(f.polar(U, 55, 3.7), 1.2, .18, 'kelpl')
        if t == 'd3':   # pemburu palung: ramping, tudung sobek, umpan menyala di dahi, tanpa zirah
            def cloth(rows, a0, a1, m, part, n=20, cut_=(), solid=.05):   # rows = (y, setengah lebar, setengah tebal, cz, sudut buka tambahan)
                vs = []
                for j, (y, a, b, cz, op) in enumerate(rows):
                    for i in range(n + 1): q = math.radians(a0 + op + (a1 - a0 - 2 * op) * i / n); vs.append((a * math.cos(q), y + (cut_[i % len(cut_)] if cut_ and j == len(rows) - 1 else 0), cz + b * math.sin(q)))
                f.mesh(vs, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(len(rows) - 1) for i in range(n)], m, part, solid)
            JAG = (.05, .42, .12, .55, .0, .30, .62, .10, .38, .02, .50, .20)
            # tudung lancip + selendang bahu
            cloth([(5.98, .03, .04, .52, -48), (5.90, .20, .26, .32, -44), (5.68, .46, .52, .10, -24), (5.40, .63, .70, -.02, -6), (5.05, .69, .74, -.04, 0), (4.65, .69, .70, -.02, 0), (4.30, .60, .60, .02, 2)], 318, 582, 'cloak', H, 20)
            cloth([(4.38, .54, .46, .05, -14), (4.24, .92, .58, .06, -6), (4.02, 1.22, .66, .06, 0), (3.60, 1.34, .74, .10, 3), (2.95, 1.40, .84, .16, 6)], 330, 570, 'cloak', U, 24, JAG)
            f.tube([f.bend(q, U) for q in ((-.52, 4.32, -.34), (-.22, 4.20, -.46), (.06, 4.14, -.50), (.30, 4.20, -.45), (.54, 4.32, -.32))], .06, 'rope', 'deco'); q = f.bend((.04, 4.10, -.55), U); f.lathe(q, q + V((0, -.02, -.10)), [(0, .16), (.06, .15), (.10, .07)], 'corall', 'deco', 9)   # tali pengikat + kerang
            # umpan menyala di dahi
            L = [f.bend(q, H) for q in ((0, 5.28, -.46), (0, 5.66, -.70), (.02, 6.02, -.98), (.05, 6.14, -1.32), (.07, 5.98, -1.58), (.08, 5.80, -1.64))]; f.tube(L, [.085, .07, .055, .045, .04, .035], 'abyss', 'deco', 7); o = L[-1]; f.lathe(o + V((0, .10, 0)), o - V((0, .34, 0)), [(0, .05), (.09, .14), (.22, .18), (.35, .14), (.43, .04)], 'glow', 'deco', 9)
            for a in (0, 120, 240): q = math.radians(a); f.tube([o + V((.05 * math.cos(q), .06, .05 * math.sin(q))), o + V((.20 * math.cos(q), -.08, .20 * math.sin(q))), o + V((.17 * math.cos(q), -.30, .17 * math.sin(q)))], [.03, .035, .01], 'abyssd', 'deco', 5)
            # sirip punggung menembus selendang
            F_ = [(4.18, .50, .45), (3.92, .62, .92), (3.62, .62, 1.12), (3.30, .56, 1.08), (2.98, .46, .88), (2.72, .40, .60)]; B_ = [f.bend((0, y, z), U) for y, z, _ in F_]; E_ = [b + (f.bend((0, 1, 2.0), U) - f.bend((0, 0, 0), U)).normalized() * l for b, (_, _, l) in zip(B_, F_)]
            for i in range(5): f.mesh([B_[i], E_[i], (E_[i] + E_[i + 1]) / 2 * .72 + (B_[i] + B_[i + 1]) / 2 * .28, E_[i + 1], B_[i + 1]], [tuple(range(5))], 'abyssd', 'deco', .04)
            for b, e in zip(B_, E_): f.lathe(b, e + (e - b) * .08, [(0, .065), ((e - b).length * 1.08, .015)], 'corall', 'deco', 6)
            # insang & titik cahaya di kulit
            for x in (-1, 1):
                for i in range(3): H_ = [h for h in (f.polar(U, 270 + x * a, 3.62 - i * .19 + dy) for a, dy in ((30, -.04), (42, .02), (54, .10))) if h]; f.tube([q + n * .012 for q, n in H_], [.012, .034, .012], 'glow', 'deco', 5)
                for a, y, r_ in ((8, 3.05, .045), (11, 2.86, .035), (12, 3.95, .04), (24, 3.92, .035)): h = f.polar(U, 270 + x * a, y); h and f.raw().lathe(h[0] - h[1] * .01, h[0] + h[1] * .03, [(0, r_), (.04, r_ * .7)], 'glow', 'deco', 7)
                for a, y in ((36, 4.70), (44, 4.60), (30, 4.60)): h = f.polar(H, 270 + x * a, y); h and f.raw().lathe(h[0] - h[1] * .01, h[0] + h[1] * .025, [(0, .035), (.035, .025)], 'glow', 'deco', 6)
            for n in 'RL':
                s0, el, wr, _ = J[n]; a = (wr - el).normalized(); armfin(f, J, n, 'abyssd', 1.35)
                for i, q in enumerate((.40, .48, .56, .64, .72)): c = el + a * q; f.lathe(c - a * .045 + V((0, .01 * (i % 2), 0)), c + a * .045, [(0, .285 - .022 * i), (.09, .28 - .022 * i)], 'sail' if i != 2 else 'rope', n + 'arm', 10)   # balutan kain
                b = (el - s0).normalized(); d_ = b.cross(V((0, 0, 1))).normalized() * (1 if n == 'L' else -1)
                for q in (.42, .54, .66): h = f.ray(n + 'arm', s0 + b * q + V((0, 0, -2)), s0 + b * q); h and f.raw().lathe(h[0] - h[1] * .01, h[0] + h[1] * .03, [(0, .04), (.04, .028)], 'glow', 'deco', 6)
                cuff(f, J, n, 'woodd', -.06, .40, .27); _, kn, an = J[n + 'k']; v = an - kn
                for i, q in enumerate((.52, .60, .68, .76, .84)): c = kn + v * q; f.lathe(c - v * .036, c + v * .036, [(0, .222 - .009 * i), (v.length * .072, .218 - .009 * i)], 'sail' if i % 2 == 0 else 'rope', n + 'leg', 9)
            # pinggang: lilitan tali, kain panjang sobek, jaring ikan berpelampung di pinggul kiri
            for i, y in enumerate((2.52, 2.62, 2.72)): f.loft([(y - .05, 0, -.01, .60, .47), (y + .05, 0, -.01, .60, .47)], 'rope' if i != 1 else 'woodd', T)
            hem(f, 2.60, .72, .62, .50, 'cloak', T, 1, 12, 168, 14, 1.30, .05); hem(f, 2.60, 1.15, .61, .50, 'cloak', T, 3, 252, 290, 5, 1.15, .05)
            S_ = lambda a, v: V(((.64 + .20 * v) * math.cos(math.radians(a)), 2.60 - 1.30 * v - .18 * math.sin(math.radians((a - 130) * 1.6)) * v, (.52 + .20 * v) * math.sin(math.radians(a))))
            for i in range(-4, 9):
                for sg in (1, -1):
                    Q = [(130 + (i + sg * v * 4) * 13, v) for v in (0, .25, .5, .75, 1)]; Q = [S_(*q) for q in Q if 128 <= q[0] <= 236]
                    if len(Q) > 1: f.tube(Q, .020, 'rope', T, 4)
            f.tube([S_(a, 1) for a in range(130, 236, 13)], .035, 'rope', T, 5); [f.lathe(S_(a, 1) + V((0, .09, 0)), S_(a, 1) - V((0, .09, 0)), [(0, .06), (.05, .10), (.13, .10), (.18, .06)], 'wood', T, 8) for a in (143, 169, 195, 221)]
            f.barnacles(U, [(205, 3.35, .08)])
            for x, l, m in ((-.9, 1.0, 'kelp'), (.75, 1.3, 'kelp'), (-.45, 1.2, 'kelpl')): c = f.bend((x, 3.66, (.10 + .75 * math.sqrt(max(0, 1 - (x / 1.34) ** 2)) + .25)), U); f.ribbon([c + V((.05 * math.sin(i * 1.7), -l * i / 6, max(.05, .14 * i / 6))) for i in range(7)], [V((x * .4, 0, 1)).normalized()] * 7, .15, m)
        if t == 'd4':   # raksasa karang: tiang patah berlentera, mahkota karang, bahu cangkang kepiting
            for n in 'RL':
                armfin(f, J, n, 'skind', 1.5); _, el, wr, _ = J[n]; a = (wr - el).normalized(); f.lathe(el + a * .50, wr, [(0, .43), (.05, .45), ((wr - el).length - .5, .34)], 'brass', n + 'arm', 12)
                x = 1 if n == 'R' else -1; s0 = J[n][0]; c = s0 + V((x * .12, .12, 0))   # bahu cangkang berduri
                for y0, z in ((-.42, .98), (-.10, .80), (.18, .58)):   # tiga lapis bertumpuk seperti punggung lobster, tiap lapis berbibir terang
                    for m, L_ in (('shell', ((-.02, .70, .04), (.10, .70, .03), (.24, .60, .01), (.36, .40, -.02))), ('corall', ((-.08, .73, .05), (-.01, .74, .05)))):
                        f.rings([[c + V((R * z * 1.05 * math.cos(q) + x * o + x * .30 * (y0 + y), y0 + y - .32 * x * (R * z * math.cos(q) + x * o), R * z * math.sin(q))) for q in [2 * math.pi * j / 14 for j in range(14)]] for y, R, o in L_], m, n + 'pad')
                for dg, y, L in ((-75, -.30, .30), (-38, -.30, .38), (0, -.30, .42), (38, -.30, .38), (75, -.30, .30), (-50, .02, .34), (0, .02, .44), (50, .02, .34), (0, .32, .44)):
                    q = math.radians(dg); u = V((x * math.cos(q), 0, math.sin(q))); hit = f.ray(n + 'pad', c + u * 2 + V((0, y, 0)), c + V((0, y, 0))); u = (u + V((0, .55, 0))).normalized()
                    if hit: f.lathe(hit[0] - u * .08, hit[0] + u * L, [(0, .13), (L * .5, .085), (L + .08, .012)], 'corall', 'deco', 7)
                _, kn, an = J[n + 'k']; cuff(f, J, n, 'coat', -.05, .62, .42)
            # mantel laksamana lapuk, terbuka di depan
            for x in (-1, 1):   # kerah & sisi depan mantel menempel di permukaan dada
                A = [(f.polar(U, 270 + x * a, y), f.polar(U, 270 + x * b, y)) for y, a, b in ((4.10, 24, 66), (3.75, 26, 62), (3.4, 30, 62), (3.05, 33, 62), (2.70, 35, 62))]; vs = [h[0] + h[1] * .12 for q in A for h in q]
                f.raw().mesh(vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(4)], 'coat', 'deco', .10); f.tube([v + V((0, 0, -.05)) for v in vs[::2]], .055, 'brass', 'deco')
            f.loft([(2.62, 0, .10, 1.04, .62), (3.1, 0, .10, 1.16, .70), (3.6, 0, .12, 1.24, .66), (4.0, 0, .14, 1.22, .58), (4.2, 0, .14, .90, .46)], 'coat', U)
            hem(f, 2.72, .75, .98, .72, 'coat', T, 2, -52, 232, 20, 1.28, .07); hem(f, 2.68, 1.55, .92, .74, 'sail', T, 5, 238, 302, 6, 1.1); belt(f, 'woodd', 1.36, 2.70, .28, 'brass')
            chainwrap(f, U, [(222, 4.0), (245, 3.6), (270, 3.2), (298, 2.95), (325, 2.8)], .14, .12); chainwrap(f, U, [(135, 4.0), (110, 3.6), (80, 3.2), (50, 2.95), (35, 2.8)], .14, .12)
            beard(f, [(-.40, .8), (-.28, 1.15), (-.14, 1.45), (0, 1.6), (.14, 1.4), (.28, 1.2), (.40, .75)], .19); hair(f, [(20, .8), (45, 1.0), (70, .9), (110, .95), (135, 1.0), (160, .8)], w=.22)
            f.loft([(5.08, 0, .02, .56, .60), (5.24, 0, .03, .55, .59)], 'brass', H)
            for i, (a, L, m) in enumerate(((270, .30, 'corall'), (238, .36, 'coral'), (302, .36, 'coral'), (200, .44, 'coral'), (340, .44, 'coral'), (150, .30, 'corall'), (30, .30, 'corall'))):   # mahkota karang
                p, n = f.polar(H, a, 5.2); u = V((math.cos(math.radians(a)), 0, math.sin(math.radians(a)))); f.coral(p + V((0, .04, 0)) - u * .02, V((0, 1, 0)) + u * .42, L, .10, m, 3 if L > .32 else 2, V((-u.z, 0, u.x)))
            # tiang kapal patah di punggung, melengkung ke depan kepala dengan lentera menyala
            B = lambda *q: f.bend(q, U); c0, c1 = B(-.55, 2.7, 1.02), B(-1.02, 6.55, .72); f.lathe(c0, c1, [(0, .21), ((c1 - c0).length * .97, .15), ((c1 - c0).length, .06)], 'wood', 'deco', 9)
            for q in (.22, .55, .82): v = c0 + (c1 - c0) * q; w_ = (c1 - c0).normalized(); f.lathe(v - w_ * .09, v + w_ * .09, [(0, .235), (.18, .235)], 'iron' if q != .55 else 'rope', 'deco', 9)
            y0 = c0 + (c1 - c0) * .88; a_, b_ = y0 + V((1.75, .25, .50)), y0 + V((-1.0, -.10, -1.25)); f.lathe(a_, b_, [(0, .07), (.8, .12), ((b_ - a_).length - .1, .08), ((b_ - a_).length, .03)], 'woodd', 'deco', 8)   # palang layar
            l = b_ + (a_ - b_) * .07; chain(f, [l, l - V((0, .48, 0))], .075); o = l - V((0, .98, 0)); f.lathe(o + V((0, .50, 0)), o + V((0, .30, 0)), [(0, .05), (.08, .20), (.20, .27)], 'brass', 'deco', 8); f.lathe(o + V((0, .30, 0)), o - V((0, .16, 0)), [(0, .19), (.23, .22), (.46, .19)], 'glow', 'deco', 8); f.lathe(o - V((0, .16, 0)), o - V((0, .28, 0)), [(0, .27), (.12, .20)], 'brass', 'deco', 8)
            for i in range(4): q = math.pi / 4 + i * math.pi / 2; u = V((math.cos(q) * .235, 0, math.sin(q) * .235)); f.rod(o + u + V((0, .32, 0)), o + u - V((0, .18, 0)), .03, 'brass', 'deco', 5)
            u = (b_ - a_).normalized(); q0, q1 = a_ + u * .12 - V((0, .20, 0)), a_ + u * 1.75 - V((0, .20, 0))   # layar tergulung di palang, sobekannya menjuntai di ujung
            f.tube([q0 + (q1 - q0) * i / 8 + V((0, -.03 * (i % 2), 0)) for i in range(9)], [.08, .17, .19, .15, .19, .20, .15, .17, .07], 'sail', 'deco', 8)
            for i in (3, 6): v = q0 + (q1 - q0) * i / 8; f.lathe(v - u * .05, v + u * .05, [(0, .215), (.10, .215)], 'rope', 'deco', 8)
            for i, (q, L) in enumerate(((.10, 1.0), (.24, 1.5), (.40, .8))): v = q0 + (q1 - q0) * q; w_ = V((0, 0, 1)); f.ribbon([v + V((.05 * math.sin(j * 1.6 + i), -L * j / 5, .05 * j)) for j in range(6)], [w_] * 6, .26, 'sail')
            f.barnacles(U, [(75, 3.6, .19), (100, 3.05, .17), (55, 3.2, .14)]); f.barnacles(H, [(350, 4.75, .10)]); [f.barnacles(n + 'pad', []) for n in 'RL']
            f.hang(f.polar(U, 60, 3.9), 1.9, .24, 'kelp'); f.hang(f.polar(U, 85, 3.95), 1.5, .2, 'kelpl'); f.hang((c0 + (c1 - c0) * .8, V((-1, 0, .3))), 1.3, .2, 'kelp', .22)
        return f
    def chain_band(f, part, y, a0, a1, w, m, off=.20):   # pita datar melingkari badan
        H_ = [h for h in (f.polar(part, a0 + (a1 - a0) * i / 14, y) for i in range(15)) if h]; pts = [p + n * off for p, n in H_]; up = f.bend((0, 1, 0), part) - f.bend((0, 0, 0), part); vs = []
        for p in pts: vs += [p - up * w / 2, p + up * w / 2]
        f.mesh(vs, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(pts) - 1)], m, 'deco', .06)
    PT = {'g0': (0, 0, 0)}; K.grp('line'); K.man(GAP['man'], 0); PT['manB'] = (GAP['man'], 0, 0)
    for t in TIERS: figure(t, GAP[t]); PT[t + 'B'] = (GAP[t], 0, 0)
    for t in TIERS:
        K.grp(t); figure(t); K.grp(t + 'b'); figure(t, mode='bare')
        if t != 'd4': K.grp(t + 'r'); figure(t, mode='throw')
        K.grp(t + 'w'); F0 = Fig(TIERS[t]); weapon(F0, (0, 0, 0), (1, 0, 0), (0, 1, 0), HOLD[t]['kind'])
        if t != 'd4': K.grp(t + 'h'); weapon(Fig(TIERS[t]), (0, 0, 0), (1, 0, 0), (0, 1, 0), 'harpoon' + t[1])
    for q in ALT: K.grp('a_' + q); figure('d4', kind=q); K.grp('w_' + q); weapon(Fig(TIERS['d4']), (0, 0, 0), (1, 0, 0), (0, 1, 0), q)
    K.studio(PT); V_ = dict(line=(['line'], (-3.2, 5.2, -60), (-3.2, 5.2, 0), (2500, 1000), 36), back=(['line'], (-3.2, 5.2, 60), (-3.2, 5.2, 0), (2500, 1000), 36))
    for t, h in TIERS.items():
        big = t == 'd4'; c = h * (.62 if big else .60 if t == 'd3' else .52); S = h * (1.62 if big else 1.50 if t == 'd3' else 1.30); sz = (900, 1000)
        for n, p in (('front', (0, c, -60)), ('left', (60, c, 0)), ('back', (0, c, 60)), ('right', (-60, c, 0))): V_[f'{t}_{n}'] = ([t + 'b'], p, (0, c, 0), sz, S)
        V_[t + '_q'] = ([t], (-h * 1.0, h * .85, -h * 2.05), (h * (.10 if t < 'd3' else .18), h * (.60 if big else .54), 0), (1200, 1100), None, 50 if not big else 42); V_[t + '_qb'] = ([t], (h * 1.25, h * 1.0, h * 1.95), (h * .06, h * (.60 if big else .52), 0), (1200, 1100), None, 50 if not big else 42)
        V_[t + '_face'] = ([t + 'b'], (-h * .42, h * .96, -h * 1.0), (0, h * (.88 if big else .93 if t == 'd3' else .84), -h * .06), (900, 900), None, 62 if t != 'd3' else 54)
        V_[t + '_w'] = ([t + 'w'], (h * .17, 0, -40), (h * .17, 0, 0), (1200, 1000), h * 1.6); V_[t + '_wt'] = ([t + 'w'], (h * .17, 40, .01), (h * .17, 0, 0), (1200, 1000), h * 1.6)
        if not big: V_[t + '_r'] = ([t + 'r'], (h * 1.95, h * .55, -h * 1.45), (0, h * .56, -h * .10), (1400, 1100), None, 42); V_[t + '_h'] = ([t + 'h'], (h * .12, 0, -40), (h * .12, 0, 0), (1200, 700), h * 1.5)
    V_['d4_hold'] = (['d4'], (0, 4.96, -60), (0, 4.96, 0), (1200, 1000), 14); V_['d4_lamp'] = (['d4b'], (-9, 9.2, -13), (-1.0, 7.9, 0), (900, 900), None, 70)
    for q in ALT: h = 8; V_['a_' + q] = (['a_' + q], (-h * 1.0, h * .85, -h * 2.05), (h * .18, h * .60, 0), (1200, 1100), None, 42); V_['af_' + q] = (['a_' + q], (0, 4.96, -60), (0, 4.96, 0), (1200, 1000), 15); V_['aw_' + q] = (['w_' + q], (h * .17, 0, -40), (h * .17, 0, 0), (1200, 1000), h * 1.6); V_['at_' + q] = (['w_' + q], (h * 1.15, h * (.4 if q != 'bell' else -.62), -h * 1.45), (h * .20, 0, 0), (1200, 1000), None, 50)
    if sys.argv[-1] == '?': print('NAMA', list(V_)); return
    K.run(V_)

INFO = dict(
    d1=('d1 · Drowned', 'Kelasi yang tenggelam · 5 stud · polos, tanpa zirah', ['Kulit biru kusam, badan gembung, bungkuk', 'Rambut rumput laut menutupi tengkuk', 'Baju garis pelaut sobek, celana compang-camping', 'Tangan & kaki berselaput, sirip di lengan'], 'Jangkar sekoci berkarat, satu tangan', 'Harpun kayu, mata berkarat'),
    d2=('d2 · Barnacled Drowned', 'Ditumbuhi teritip · 5,5 stud · zirah sebagian', ['Dada dilapisi papan lambung kapal + tali', 'Bahu kanan bongkah teritip', 'Teritip menjalar ke kepala & punggung', 'Jenggot rumput laut, kain layar sobek'], 'Palu dari tiang tambat kapal, dua tangan', 'Harpun besi berkait ganda'),
    d3=('d3 · Abyssal Drowned', 'Pemburu dari palung laut · 6,5 stud · ramping, tanpa zirah', ['Tudung lancip sobek, umpan menyala di dahi', 'Kulit gelap, insang & titik cahaya', 'Sirip punggung, balutan kain di tangan & kaki', 'Jaring ikan berpelampung di pinggul kiri'], 'Sabit dari lengan jangkar patah, dua tangan', 'Trisula kuningan kehijauan'),
    d4=('d4 · Tide Warden', 'Miniboss · 8 stud · pasangan Bone Warden', ['Tiang kapal patah di punggung, lentera menggantung', 'Mahkota karang, jenggot rumput laut panjang', 'Bahu cangkang kepiting berduri', 'Mantel laksamana lapuk, dililit rantai'], 'Sawfish Greatsword: moncong hiu gergaji (dipilih user), dua tangan', None))
def sheets(D, dst):
    sys.argv = ['', D, dst]; from sketch_sheet import Sheet, INK, RED, MUTE, SM, T as F, H2
    s = Sheet(2600, 2420, 'Drowned 0 · Barisan', 'Satu skala untuk semua. Tinggi dihitung saat berdiri tegak sampai ubun-ubun; di gambar badannya membungkuk. Mahkota, karang, dan tiang menambah di atasnya.')
    for n, y, t in (('line', 190, 'Depan'), ('back', 1310, 'Belakang')):
        o = s.pic(n, 50, y, 2500); s.cap(60, y + 10, t); g = s.pt('g0', o)[1]; s.d.line([(60, g), (2540, g)], fill=MUTE, width=2)
        for k, a, b in (('man', 'Pemain (skala)', '5 stud'), ('d1', 'd1 Drowned', '5 stud'), ('d2', 'd2 Barnacled Drowned', '5,5 stud'), ('d3', 'd3 Abyssal Drowned', '6,5 stud'), ('d4', 'd4 Tide Warden (miniboss)', '8 stud')): x = s.pt(k + 'B', o)[0]; s.d.text((x, g + 22), a, INK, F, anchor='ma'); s.d.text((x, g + 56), b, RED, F, anchor='ma')
    s.im.save(f'{dst}/Drowned_0_Barisan.png')
    from PIL import Image
    def crop(n): a = Image.open(f'{D}/{n}.png').convert('RGBA'); return a.crop(a.getchannel('A').point(lambda v: 255 * (v > 8)).getbbox())
    def fit(s, n, x, y, w, h, k=None): a = crop(n) if isinstance(n, str) else n; k = k or min(w / a.width, h / a.height); a = a.resize((round(a.width * k), round(a.height * k)), Image.LANCZOS); s.im.paste(a, (round(x + (w - a.width) / 2), round(y + h - a.height)), a)
    for t, (a, b, L, w, h) in INFO.items():
        s = Sheet(2600, 3020, a, b); O = [crop(f'{t}_{n}') for n in ('front', 'left', 'back', 'right')]; k = min(700 / max(q.height for q in O), 600 / max(q.width for q in O))   # empat sisi berskala sama
        for i, c in enumerate(('Depan', 'Sisi kanan', 'Belakang', 'Sisi kiri')): s.cap(70 + 630 * i, 170, c); fit(s, O[i], 45 + 630 * i, 230, 600, 700, k)
        s.cap(70, 990, 'Serong depan'); fit(s, t + '_q', 50, 1050, 900, 900); s.cap(1000, 990, 'Serong belakang'); fit(s, t + '_qb', 980, 1050, 880, 900); s.cap(1930, 990, 'Kepala dari dekat'); fit(s, t + '_face', 1900, 1050, 660, 660)
        for i, q in enumerate(L): s.d.text((1930, 1745 + i * 38), '•  ' + q, INK, SM)
        s.cap(70, 2030, 'Senjata', w); fit(s, t + '_w', 60, 2120, 800, 450); fit(s, t + '_wt', 60, 2620, 800, 330); s.d.text((70, 2585), 'Dari atas', MUTE, SM)
        if h: s.cap(1000, 2030, 'Versi pelempar', h); fit(s, t + '_h', 960, 2280, 700, 320); fit(s, t + '_r', 1720, 2080, 840, 880)
        else: s.cap(1000, 2030, 'Memegang senjata, dari depan', 'Tanpa versi pelempar: miniboss hanya satu bentuk, seperti Bone Warden.'); fit(s, t + '_hold', 980, 2130, 880, 820); s.cap(1930, 2030, 'Lentera & tiang dari dekat'); fit(s, t + '_lamp', 1900, 2130, 660, 660)
        s.im.save(f'{dst}/Drowned_{t[1]}_{dict(d1="Drowned", d2="Barnacled", d3="Abyssal", d4="TideWarden")[t]}.png')

    s = Sheet(2600, 2560, 'd4 · Tide Warden: pilihan senjata', 'Badan sama, hanya senjatanya yang berbeda. Semua dipegang dua tangan.')
    for i, (q, a, b) in enumerate((('serpent', 'A · Sea Serpent Figurehead', 'Patung haluan kapal berbentuk ular laut.\nSerangan khusus: rahangnya menyemburkan kabut.'), ('saw', 'B · Sawfish Greatsword', 'Moncong hiu gergaji raksasa, pelindungnya capit kepiting.\nSerangan khusus: tebasan memutar yang lebar.'), ('bell', 'C · Drowned Bell', 'Lonceng kapal jadi godam, ada kabut di dalamnya.\nSerangan khusus: hantaman berdentang + gelombang kejut.'))):
        x = 50 + 850 * i; s.cap(x + 20, 175, a, b); fit(s, 'a_' + q, x, 320, 810, 800); fit(s, 'aw_' + q, x + 30, 1180, 750, 480); fit(s, 'at_' + q, x + 60, 1730, 690, 380); fit(s, 'af_' + q, x + 150, 2140, 500, 380)
    s.im.save(f'{dst}/Drowned_4b_Pilihan_Senjata.png')

if __name__ == '__main__':
    if 'bpy' in sys.modules: build()
    else:   # dua Blender sekaligus (batas user), hasilnya digabung
        import json; out = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else tempfile.mkdtemp(); os.makedirs(out, exist_ok=True); P = []
        N = sys.argv[2:] or ['line', 'back'] + [f'{t}_{v}' for t in TIERS for v in ('front', 'left', 'back', 'right', 'q', 'qb', 'face', 'w', 'wt', 'r', 'h') if not (t == 'd4' and v in 'rh')] + ['d4_hold', 'd4_lamp'] + [f'{v}_{q}' for q in ALT for v in ('a', 'af', 'aw', 'at')]
        for i in range(2):
            if N[i::2]: d = f'{out}/_{i}'; os.makedirs(d, exist_ok=True); P.append((d, subprocess.Popen([r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe', '--background', '--python-exit-code', '1', '--python', os.path.abspath(__file__), '--', d] + N[i::2], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf8', errors='replace')))
        XY = json.load(open(f'{out}/xy.json')) if os.path.exists(f'{out}/xy.json') else {}
        for d, p in P:
            log = p.communicate()[0]; print('\n'.join(sorted({q for q in log.splitlines() if 'LEPAS' in q}))); assert p.returncode == 0, log[-2500:]
            XY.update(json.load(open(f'{d}/xy.json'))); [os.replace(f'{d}/{q}', f'{out}/{q}') for q in os.listdir(d) if q.endswith('.png')]
        json.dump(XY, open(f'{out}/xy.json', 'w'))
        if all(os.path.exists(f'{out}/{t}_{v}.png') for t in TIERS for v in ('front', 'w', 'qb')) and os.path.exists(f'{out}/back.png'): sheets(out, os.path.normpath(f'{HERE}/../sketches'))
