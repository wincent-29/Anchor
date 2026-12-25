# Sketsa Skeleton d1-d4 (blok kasar berskala).  python skeleton_sketch.py [folder render]  -> ../sketches/Skeleton_*.png (memanggil Blender sendiri)
# Tubuh digambar di ukuran R15 bawaan (tinggi 5,457 stud, sendi dari animations/source/r15.py) lalu diskala ke tinggi tiap tingkat. Depan = -z.
import math, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
RIG_H = 5.457
TIERS = dict(d1=5.0, d2=5.5, d3=6.0, d4=8.0)
GAP = dict(man=10.6, d1=6.2, d2=1.2, d3=-6.0, d4=-14.6)   # letak di barisan
COLORS = dict(bone=(.80, .72, .54), boned=(.50, .43, .30), boneo=(.60, .56, .47), dark=(.02, .025, .035), glow=(.30, .80, 1), rust=(.33, .16, .08), steel=(.36, .41, .46), iron=(.12, .14, .17),
              bronze=(.09, .27, .21), trim=(.45, .27, .07), cloth=(.10, .17, .27), cape=(.05, .10, .15), wood=(.22, .11, .05), black=(.045, .06, .085), man=(.55, .66, .74))
PARTS = {'Head': (0, 1.5, 0), 'UpperTorso': (0, .65, 0), 'LowerTorso': (0, 0, 0)}
for _s, _x in (('L', -1), ('R', 1)):
    PARTS.update({_s + 'UA': (.8 * _x, .55, 0), _s + 'LA': (1.0 * _x, 0, 0), _s + 'H': (1.2 * _x, -.55, 0), _s + 'UL': (.45 * _x, -.55, 0), _s + 'LL': (.55 * _x, -1.05, 0), _s + 'F': (.65 * _x, -1.5, 0)})

def build():
    import sketch_kit as K
    from mathutils import Vector as V
    K.COL.update(COLORS)
    class Fig:
        def __init__(s, h, ox=0, split=0): s.k = h / RIG_H; s.o = V((ox, 1.9 * split, 0)); s.split = split
        def P(s, v, part): return (V(v) + V(PARTS.get(part, (0, 0, 0))) * s.split) * s.k + s.o
        def beam(s, p, q, w, h, m, part=None, up=(0, 1, 0)): K.beam(s.P(p, part), s.P(q, part), w * s.k, h * s.k, m, up)
        def rod(s, p, q, r, m, part=None, n=8, knob=0):
            L = (V(q) - V(p)).length; pr = [(0, r), (L, r)]
            if knob: pr = [(0, knob * .7), (.07, knob), (.2, r), (L - .2, r), (L - .07, knob), (L, knob * .7)]
            K.lathe(s.P(p, part), s.P(q, part), [(a * s.k, b * s.k) for a, b in pr], m, n)
        def mesh(s, vs, fs, m, part=None, solid=0): return K.mesh([s.P(v, part) for v in vs], fs, m, False, solid * s.k)
        def loft(s, rows, m, part=None, n=12, e=.65):   # rows = (y, cx, cz, setengah lebar, setengah tebal); penampang kotak membulat
            vs = []; sg = lambda a: math.copysign(abs(a) ** e, a)
            for y, cx, cz, a, b in rows:
                for i in range(n): t = 2 * math.pi * (i + .5) / n; vs.append((cx + a * sg(math.cos(t)), y, cz + b * sg(math.sin(t))))
            R = len(rows); s.mesh(vs, [(j * n + i, j * n + (i + 1) % n, j * n + n + (i + 1) % n, j * n + n + i) for j in range(R - 1) for i in range(n)] + [tuple(range(n)), tuple(range((R - 1) * n, R * n))], m, part)
    def ik(a, c, l1, l2, pole):
        a, c = V(a), V(c); d = c - a; L = min(d.length, (l1 + l2) * .998); u = d.normalized(); c = a + u * L
        f = V(pole); f = (f - u * f.dot(u)).normalized(); x = (l1 * l1 + L * L - l2 * l2) / (2 * L); return a + u * x + f * math.sqrt(max(l1 * l1 - x * x, 0)), c
    def skeleton(f, tier, rh=(1.3, 2.62, -.75), lh=(-1.35, 2.5, -.15), stance=.0, bone='bone', ribs=True):
        t = int(tier[1]); fat = {1: 1, 2: 1.05, 3: 1.12, 4: 1.3}[t]
        # tengkorak
        H = 'Head'
        f.loft([(4.52, 0, -.10, .30, .34), (4.72, 0, -.06, .42, .46), (4.98, 0, .02, .52, .56), (5.25, 0, .04, .50, .54), (5.40, 0, .05, .36, .40), (5.457, 0, .05, .16, .2)], bone, H)
        for x in (-1, 1):
            f.beam((x * .21, 4.90, -.42), (x * .21, 4.90, -.60), .27, .25, 'dark', H); f.beam((x * .21, 4.89, -.55), (x * .21, 4.89, -.625), .12, .12, 'glow', H)
            f.beam((x * .05, 5.06, -.56), (x * .42, 5.10, -.50), .12, .09, bone, H)   # alis tulang
            f.beam((x * .30, 4.68, -.44), (x * .46, 4.76, -.20), .12, .12, bone, H)   # pipi
        f.mesh([(-.07, 4.66, -.555), (.07, 4.66, -.555), (0, 4.80, -.60)], [(0, 1, 2)], 'dark', H, .03)
        f.beam((0, 4.55, -.10), (0, 4.55, -.50), .50, .12, bone, H); f.beam((-.20, 4.47, -.485), (.20, 4.47, -.485), .05, .035, 'dark', H)
        f.beam((0, 4.36, -.05), (0, 4.36, -.47), .46, .15, bone, H)                    # rahang
        for x in (-1, 1): f.beam((x * .27, 4.36, -.08), (x * .32, 4.66, .02), .10, .18, bone, H)
        for x in (-.15, -.05, .05, .15): f.beam((x, 4.44, -.50), (x, 4.53, -.50), .07, .05, 'boned', H)
        # tulang belakang, rusuk, bahu
        U = 'UpperTorso'
        for i in range(8): y = 2.72 + i * .215; f.rod((0, y, .17), (0, y + .15, .17), .15 * fat, bone, U, 8)
        if ribs:
            for i in range(5):
                y = 3.98 - i * .235; w = (.56, .70, .76, .74, .64)[i] * (1 if t < 4 else 1.06); d = (.36, .43, .47, .46, .40)[i]; drop = .16 + .02 * i; stop = (1 if i < 4 else .72) if t < 4 else .66
                for x in (-1, 1):
                    q = [(x * w * math.sin(a), y - drop * a / math.pi, .02 + d * math.cos(a) * .95) for a in [math.pi * stop * j / 6 for j in range(7)]]
                    q = [(p[0] if 0 < j < 6 or stop < 1 else x * .05, p[1], p[2]) for j, p in enumerate(q)]
                    for a, b in zip(q, q[1:]): f.beam(a, b, .085 * fat, .135 * fat, bone, U)
            if t < 4: f.beam((0, 3.94, -.42), (0, 3.02, -.44), .20, .09, bone, U, (0, 0, 1))
        for x in (-1, 1):
            f.beam((x * .06, 4.12, -.34), (x * 1.0, 4.14, -.02), .13, .13, bone, U)
            if ribs: f.mesh([(x * .25, 4.05, .42), (x * .92, 4.12, .30), (x * .42, 3.35, .50)], [(0, 1, 2)], bone, U, .1)
        # panggul
        T = 'LowerTorso'
        f.rod((0, 2.36, .15), (0, 2.66, .17), .17 * fat, bone, T)
        for x in (-1, 1): f.mesh([(x * .08, 2.52, .24), (x * .62, 2.70, .12), (x * .72, 2.50, -.16), (x * .50, 2.22, -.10), (x * .10, 2.12, -.18), (x * .06, 2.25, .22)], [(0, 1, 2, 3, 4, 5)], bone, T, .16)
        # lengan
        J = {}
        for n, x, hnd in (('R', 1, rh), ('L', -1, lh)):
            sh = V((x * 1.06, 4.04, 0)); print('LEPAS', tier, n, round((V(hnd) - sh).length - 1.58, 2)) if (V(hnd) - sh).length > 1.59 else 0; el, wr = ik(sh, hnd, .774, .807, (x * .55, -.2, 1)); J[n] = (sh, el, wr)
            f.rod(sh, el, .10 * fat, bone, n + 'UA', 8, .17 * fat); a = (wr - el).normalized(); sd = a.cross(V((0, 0, 1))); sd = (sd if sd.length > .2 else a.cross(V((1, 0, 0)))).normalized() * .085 * fat
            for q in (-1, 1): f.rod(el + sd * q, wr + sd * q * .8, .06 * fat, bone, n + 'LA', 6)
            f.rod(el - a * .1, el + a * .1, .15 * fat, bone, n + 'LA', 8); f.beam(wr - a * .03, wr + a * .22, .30 * fat, .16 * fat, bone, n + 'H', (0, 0, 1))
            for i in range(4):
                b = wr + a * .22 + V((0, 0, 1)).cross(a) * (i - 1.5) * .085; m = b + a * .14 + V((-x * .02, 0, -.05)); f.beam(b, m, .06, .07, bone, n + 'H'); f.beam(m, m + a * .07 + V((-x * .09, 0, -.06)), .055, .06, bone, n + 'H')
        # kaki
        for n, x in (('R', 1), ('L', -1)):
            hip = V((x * .47, 2.24, 0)); an = V((x * (.58 + stance), .27, .22 if n == 'R' else -.2)); kn, an = ik(hip, an, .95, 1.02, (x * .15, 0, -1)); J[n + 'k'] = (hip, kn, an)
            f.rod(hip, kn, .12 * fat, bone, n + 'UL', 8, .19 * fat); f.beam(kn + V((0, .11, -.14)), kn + V((0, -.11, -.14)), .20 * fat, .12, bone, n + 'LL', (0, 0, 1))
            f.rod(kn, an, .095 * fat, bone, n + 'LL', 8, .15 * fat); f.rod(kn + V((x * .13, -.1, .06)), an + V((x * .10, .1, .04)), .05, bone, n + 'LL', 6)
            f.beam(an + V((0, -.13, .2)), an + V((0, -.13, -.32)), .28 * fat, .22, bone, n + 'F')
            for i in range(3): f.beam(an + V(((i - 1) * .13 * fat, -.18, -.30)), an + V(((i - 1) * .16 * fat, -.205, -.62)), .10 * fat, .12, bone, n + 'F')
        return J
    def rag(f, y0, y1, w, d, m, part, seed=0, a0=0, a1=2 * math.pi, n=14, flare=1.12, solid=.05, cz=0):   # kain melingkar bertepi robek
        vs = []
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n; cut = (.0, .30, .08, .42, .16, .36, .02)[(i * 3 + seed) % 7]
            for y, k in ((y0, 1), (y1 + cut, flare)): vs.append((w * k * math.cos(a), y, cz + d * k * math.sin(a)))
        f.mesh(vs, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], m, part, solid)
    def cape(f, m, y0, y1, w0, w1, seed=0, z=.55, out=.45):
        n = 10; R = 5; vs = []
        for j in range(R + 1):
            for i in range(n + 1):
                u = i / n * 2 - 1; v = j / R; cut = (.05, .55, .15, .8, .3, .1, .65)[(i * 2 + seed) % 7] if j == R else 0
                vs.append((u * (w0 + (w1 - w0) * v), y0 + (y1 - y0) * v + cut, z + out * v + .07 * (i % 2) * v - .18 * abs(u) ** 3))
        f.mesh(vs, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(R) for i in range(n)], m, 'UpperTorso', .06)
    def pauldron(f, x, m, tr, sz=1.0, part=None):
        part = part or ('RUA' if x > 0 else 'LUA')
        for i, (dx, y, w, h) in enumerate(((0, 4.10, .46, .36), (.13, 3.86, .42, .26), (.2, 3.66, .36, .22))):
            cx = x * (1.12 + dx * .8); f.loft([(y - h * .5 * sz, cx, 0, w * sz, .52 * sz), (y + h * .25 * sz, cx - x * .03, 0, w * .93 * sz, .47 * sz), (y + h * .7 * sz, cx - x * .12, 0, w * .5 * sz, .28 * sz)], tr if i == 2 else m, part)
    def cuirass(f, m, tr, w=1.0):
        U = 'UpperTorso'; f.loft([(2.86, 0, .02, .66 * w, .47 * w), (3.15, 0, 0, .72 * w, .53 * w), (3.65, 0, -.02, .90 * w, .60 * w), (4.02, 0, 0, .86 * w, .54 * w), (4.20, 0, .03, .55 * w, .38 * w)], m, U)
        f.loft([(2.78, 0, .02, .71 * w, .52 * w), (2.92, 0, .02, .71 * w, .52 * w)], tr, U); f.loft([(4.17, 0, .03, .50 * w, .37 * w), (4.27, 0, .03, .47 * w, .35 * w)], tr, U)
    def greave(f, J, m, tr, fat=1):
        for n in 'RL':
            _, kn, an = J[n + 'k']; f.rod(kn + (an - kn) * .12, kn + (an - kn) * .84, .25 * fat, m, n + 'LL', 10); f.rod(kn + (an - kn) * .80, kn + (an - kn) * .90, .28 * fat, tr, n + 'LL', 10)
            f.beam(an + V((0, -.02, .1)), an + V((0, -.11, -.60)), .40 * fat, .22, m, n + 'F'); f.beam(an + V((0, .02, -.18)), an + V((0, -.02, -.34)), .42 * fat, .26, tr, n + 'F')
            f.beam(kn + V((0, .20, -.20)), kn + V((0, -.22, -.24)), .36 * fat, .14, tr, n + 'LL', (0, 0, 1))
    def vambrace(f, J, m, tr, side='RL', fat=1):
        for n in side:
            _, el, wr = J[n]; f.rod(el + (wr - el) * .2, el + (wr - el) * .85, .22 * fat, m, n + 'LA', 10); f.rod(el + (wr - el) * .82, el + (wr - el) * .92, .25 * fat, tr, n + 'LA', 10)
    # senjata: g = genggaman, d = arah bilah, e = arah mata bilah
    def weapon(f, g, d, e, kind):
        g = V(g); d = V(d).normalized(); e = V(e); e = (e - d * e.dot(d)).normalized(); s = d.cross(e); p = lambda a, b=0, c=0: g + d * a + e * b + s * c
        def plate(out, th, m): n = len(out); f.mesh([p(a, b, c) for c in (-th / 2, th / 2) for a, b in out], [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], m)
        box = lambda a0, a1, w, h, m, b=0: f.beam(p(a0, b), p(a1, b), w, h, m, None, e)
        if kind == 'rusty':
            plate([(.25, -.13), (1.3, -.12), (2.3, -.02), (2.75, .20), (2.35, .22), (2.02, .15), (1.9, .24), (1.2, .16), (.25, .14)], .09, 'rust'); box(.18, .27, .16, .62, 'iron'); box(-.42, .2, .13, .13, 'wood'); box(-.5, -.4, .2, .2, 'iron')
        if kind == 'broad':
            plate([(.28, -.22), (2.5, -.25), (3.15, .0), (2.5, .25), (1.7, .24), (1.6, .17), (1.5, .24), (.28, .22)], .10, 'steel'); plate([(.3, -.06), (2.5, -.06), (2.5, .06), (.3, .06)], .15, 'iron'); box(.18, .30, .2, .95, 'iron'); box(-.45, .2, .14, .14, 'wood'); box(-.58, -.42, .24, .24, 'iron')
        if kind == 'great':
            plate([(.4, -.24), (.75, -.34), (3.7, -.26), (4.4, 0), (3.7, .26), (.75, .34), (.4, .24)], .13, 'bronze'); plate([(.4, -.08), (3.6, -.07), (3.6, .07), (.4, .08)], .19, 'trim'); box(.26, .42, .24, 1.35, 'trim'); box(-1.1, .3, .16, .16, 'wood'); box(-1.3, -1.06, .30, .30, 'trim')
        if kind == 'keel':
            plate([(.55, -.30), (1.0, -.46), (3.1, -.50), (3.75, -.32), (4.05, .10), (3.7, .52), (2.9, .50), (2.8, .36), (2.65, .50), (1.7, .46), (1.6, .34), (1.45, .46), (.55, .32)], .20, 'black')
            plate([(.55, -.16), (3.5, -.18), (3.6, .18), (.55, .16)], .32, 'wood')
            for a in (.95, 1.75, 2.55, 3.2): plate([(a, -.36), (a + .16, -.36), (a + .16, .36), (a, .36)], .37, 'iron')
            box(.32, .56, .36, 1.2, 'iron'); box(-1.05, .35, .18, .18, 'wood'); box(-1.3, -1.02, .34, .34, 'iron')
        if kind.startswith('musket'):
            m, w = {'musket1': ('rust', 'wood'), 'musket2': ('steel', 'wood'), 'musket3': ('trim', 'black')}[kind]
            f.rod(p(.1, -.10), p(3.3, -.10), .075, m, None, 8); f.rod(p(3.1, -.10), p(3.4, -.10), .12, m, None, 8); plate([(-.1, -.02), (2.5, -.03), (2.5, .10), (.3, .14), (-.1, .16), (-1.05, .46), (-1.1, .08), (-.4, -.05)], .17, w)
            box(.10, .42, .24, .12, 'iron', -.02); box(.05, .13, .1, .24, 'iron', -.20)
            for a in (1.0, 1.9): box(a, a + .1, .24, .30, m if m != 'rust' else 'iron', -.03)
            if kind == 'musket3': plate([(3.0, .02), (3.3, .02), (4.3, .06), (3.3, .12), (3.0, .12)], .06, 'steel')
    POSE = dict(d1=dict(rh=(1.35, 2.72, -.85)), d2=dict(rh=(1.4, 2.75, -.85)), d3=dict(rh=(1.02, 2.72, -.86), lh=(-.02, 3.16, -.80), stance=.12), d4=dict(rh=(1.12, 2.62, -.68), lh=(-.02, 3.12, -.76), stance=.14))
    SWORD = dict(d1=('rusty', (.28, .5, -1)), d2=('broad', (.3, .55, -1)), d3=('great', (.48, .85, -.12)), d4=('keel', None))
    AIM = dict(rh=(.75, 3.55, -.62), lh=(.12, 3.62, -1.38))
    def figure(tier, ox=0, split=0, ranged=False, arm=True, wpn=True):
        f = Fig(TIERS[tier], ox, split); pose = dict(POSE[tier])
        if ranged: pose.update(AIM, stance=.08)
        if split or not wpn: pose = dict(rh=(1.12, 2.46, -.06), lh=(-1.12, 2.46, -.06))
        J = skeleton(f, tier, **pose, bone='boneo' if tier in ('d3',) else 'bone', ribs=not (arm and tier in ('d2', 'd3')))
        if arm:
            if tier == 'd1':
                rag(f, 2.68, 1.55, .66, .40, 'cloth', 'LowerTorso', 1); f.loft([(2.60, 0, 0, .70, .44), (2.76, 0, 0, .70, .44)], 'wood', 'LowerTorso'); f.beam((0, 2.68, -.42), (0, 2.68, -.50), .24, .22, 'rust', 'LowerTorso')
                f.mesh([(-.95, 4.22, -.28), (-.62, 4.24, -.36), (.52, 2.95, -.60), (.30, 2.76, -.58)], [(0, 1, 2, 3)], 'cloth', 'UpperTorso', .05); f.mesh([(-.95, 4.22, .32), (-.62, 4.24, .40), (.52, 2.95, .58), (.30, 2.76, .56)], [(0, 1, 2, 3)], 'cloth', 'UpperTorso', .05)
                f.mesh([(-.95, 4.22, -.28), (-.62, 4.24, -.36), (-.62, 4.24, .40), (-.95, 4.22, .32)], [(0, 1, 2, 3)], 'cloth', 'UpperTorso', .05)
            if tier == 'd2':
                cuirass(f, 'steel', 'iron', .98); pauldron(f, -1, 'steel', 'iron', 1.0); rag(f, 2.70, 1.62, .68, .42, 'cloth', 'LowerTorso', 2); f.loft([(2.58, 0, 0, .72, .46), (2.78, 0, 0, .72, .46)], 'wood', 'LowerTorso')
                f.loft([(5.10, 0, .02, .84, .92), (5.17, 0, .02, .84, .92)], 'iron', 'Head'); f.loft([(5.15, 0, .03, .60, .66), (5.38, 0, .04, .56, .62), (5.56, 0, .05, .36, .42), (5.64, 0, .05, .10, .3)], 'steel', 'Head'); f.beam((0, 5.62, -.40), (0, 5.62, .48), .08, .2, 'iron', 'Head')
                vambrace(f, J, 'steel', 'iron', 'L')
            if tier == 'd3':
                cuirass(f, 'bronze', 'trim', 1.05); [pauldron(f, x, 'bronze', 'trim', 1.12) for x in (-1, 1)]; vambrace(f, J, 'bronze', 'trim'); greave(f, J, 'bronze', 'trim')
                for i in range(7):   # rok pelat
                    a = math.pi * (1.08 + .84 * i / 6); f.beam((.70 * math.cos(a), 2.72, .46 * math.sin(a)), (.86 * math.cos(a), 1.92, .62 * math.sin(a)), .26, .08, 'bronze' if i % 2 else 'trim', 'LowerTorso', (math.cos(a), 0, math.sin(a)))
                rag(f, 2.68, 1.45, .70, .46, 'cape', 'LowerTorso', 3, .1, math.pi - .1); f.loft([(2.60, 0, 0, .76, .50), (2.80, 0, 0, .76, .50)], 'trim', 'LowerTorso')
                f.loft([(5.08, 0, .04, .60, .66), (5.32, 0, .05, .57, .63), (5.55, 0, .06, .38, .46), (5.64, 0, .06, .14, .24)], 'bronze', 'Head'); f.loft([(5.05, 0, .04, .63, .69), (5.14, 0, .04, .63, .69)], 'trim', 'Head')
                for x in (-1, 1): f.mesh([(x * .60, 5.1, -.36), (x * .60, 5.1, .50), (x * .52, 4.42, .40), (x * .46, 4.34, -.40), (x * .52, 4.7, -.50)], [(0, 1, 2, 3, 4)], 'bronze', 'Head', .09)
                f.beam((0, 5.12, -.66), (0, 4.76, -.68), .10, .08, 'trim', 'Head', (0, 0, 1))
                c = [(math.cos(a), math.sin(a)) for a in [math.pi * (-.12 + 1.0 * i / 8) for i in range(9)]]; f.mesh([(0, 5.10 + .50 * q, .05 + .62 * p) for p, q in c] + [(0, 5.12 + (.86 if i % 2 else .80) * q, .08 + .95 * p) for i, (p, q) in enumerate(c)], [(i, i + 1, i + 10, i + 9) for i in range(8)], 'cape', 'Head', .16)
                cape(f, 'cape', 4.12, .55, .80, 1.15, 1)
            if tier == 'd4':
                U = 'UpperTorso'; f.loft([(3.22, 0, .02, .30, .24), (3.55, 0, .02, .36, .28), (3.85, 0, .02, .26, .22)], 'glow', U)   # inti kabut di dalam rusuk
                for x in (-1, 1):   # pelat dada terbelah: rusuk & inti terlihat di tengah
                    f.mesh([(x * .36, 4.12, -.50), (x * .98, 4.12, -.34), (x * 1.02, 3.5, -.40), (x * .84, 2.86, -.34), (x * .50, 2.92, -.52), (x * .46, 3.5, -.62)], [(0, 1, 2, 3, 4, 5)], 'black', U, .12)
                    f.mesh([(x * .98, 4.12, -.34), (x * 1.02, 3.5, -.40), (x * .84, 2.86, -.34), (x * .84, 2.86, .42), (x * 1.02, 3.5, .52), (x * .98, 4.12, .46)], [(0, 1, 4, 5), (1, 2, 3, 4)], 'black', U, .12)
                    pauldron(f, x, 'black', 'trim', 1.38)
                f.mesh([(-.98, 4.12, .46), (.98, 4.12, .46), (1.02, 3.5, .56), (.84, 2.86, .46), (-.84, 2.86, .46), (-1.02, 3.5, .56)], [(0, 1, 2, 3, 4, 5)], 'black', U, .12)
                vambrace(f, J, 'black', 'trim', 'RL', 1.35); greave(f, J, 'black', 'trim', 1.3)
                for i in range(7):
                    a = math.pi * (1.05 + .90 * i / 6); f.beam((.76 * math.cos(a), 2.74, .50 * math.sin(a)), (1.0 * math.cos(a), 1.72 + .12 * (i % 2), .74 * math.sin(a)), .32, .10, 'black' if i % 2 else 'iron', 'LowerTorso', (math.cos(a), 0, math.sin(a)))
                f.loft([(2.58, 0, 0, .84, .56), (2.84, 0, 0, .84, .56)], 'trim', 'LowerTorso'); rag(f, 2.66, 1.2, .78, .52, 'cape', 'LowerTorso', 3, .1, math.pi - .1)
                f.loft([(5.08, 0, .04, .62, .68), (5.30, 0, .05, .60, .66), (5.457, 0, .06, .46, .52)], 'black', 'Head'); f.loft([(5.05, 0, .04, .66, .72), (5.17, 0, .04, .66, .72)], 'trim', 'Head')
                for i in range(9):   # mahkota paku kapal
                    a = math.pi * (1.5 + (i - 4) * .17); h = .62 - .07 * abs(i - 4); f.mesh([(.66 * math.cos(a - .13), 5.12, .04 + .72 * math.sin(a - .13)), (.66 * math.cos(a + .13), 5.12, .04 + .72 * math.sin(a + .13)), (.74 * math.cos(a), 5.12 + h, .04 + .80 * math.sin(a))], [(0, 1, 2)], 'iron', 'Head', .10)
                for x in (-1, 1): f.mesh([(x * .62, 5.1, -.30), (x * .62, 5.1, .52), (x * .54, 4.36, .40), (x * .50, 4.24, -.42), (x * .54, 4.7, -.46)], [(0, 1, 2, 3, 4)], 'black', 'Head', .10)
                c = V((0, 4.35, .98)); R = 1.75; at = lambda a, r: c + V((r * math.sin(a), r * math.cos(a), 0))   # roda kemudi patah di punggung
                for i in range(24):
                    if i in (3, 4, 5): continue
                    a, b = 2 * math.pi * i / 24, 2 * math.pi * (i + 1.02) / 24; f.beam(at(a, R), at(b, R), .20, .24, 'wood', U, (0, 0, 1)); f.beam(at(a, R), at(b, R), .26, .10, 'trim', U, (0, 0, 1))
                for i in range(8):
                    a = 2 * math.pi * (i + .5) / 8; end = 1.2 if i == 1 else 2.35
                    f.rod(at(a, .25), at(a, min(end, 1.75)), .085, 'wood', U, 7)
                    if end > 2: f.rod(at(a, 1.72), at(a, end), .12, 'wood', U, 7, .15)
                f.rod(c - V((0, 0, .22)), c + V((0, 0, .16)), .36, 'trim', U, 12); f.beam((0, 4.0, .5), c, .4, .4, 'iron', U)
                cape(f, 'cape', 4.0, .35, .85, 1.35, 4, .62, .42)
        if wpn and not split:
            _, _, wr = J['R']
            if ranged:
                g = V(pose['rh']) + V((-.05, .02, -.22)); weapon(f, g, V(pose['lh']) + V((.12, .08, -.5)) - g + V((0, 0, -1.5)), (0, -1, 0), 'musket' + tier[1])
            else:
                kind, d = SWORD[tier]; el = J['R'][1]; g = wr + (wr - el).normalized() * .26
                if tier == 'd3': l = J['L'][2] + (J['L'][2] - J['L'][1]).normalized() * .24; d = g - l
                if tier == 'd4': l = J['L'][2] + (J['L'][2] - J['L'][1]).normalized() * .24; d = g - l; d = V((d.x, d.y, d.z)).normalized()
                L = dict(rusty=2.75, broad=3.15, great=4.4, keel=4.05)[kind]; print('UJUNG', tier, [round(q * f.k, 2) for q in g + V(d).normalized() * L], 'arah', [round(q, 2) for q in V(d).normalized()])
                weapon(f, g, d, (1, 0, 0) if tier != 'd4' else (.6, .8, 0), kind)
        return f
    PT = {'g0': (0, 0, 0)}
    K.grp('line'); K.man(GAP['man'], 0)
    for t in TIERS: figure(t, GAP[t]); PT[t + 'B'] = (GAP[t], 0, 0); PT[t + 'T'] = (GAP[t], TIERS[t], 0)
    PT['manB'] = (GAP['man'], 0, 0); PT['manT'] = (GAP['man'], 5.1, 0)
    for t in TIERS: K.grp(t); figure(t)
    for t in ('d1', 'd2', 'd3'): K.grp(t + 'r'); figure(t, ranged=True)
    K.grp('d4n'); figure('d4', wpn=False)
    K.grp('split'); figure('d1', split=1, arm=False); K.grp('bare'); figure('d1', arm=False, wpn=False)
    K.grp('blades')
    for i, k in enumerate(('rusty', 'broad', 'great', 'keel')): weapon(Fig([5, 5.5, 6, 8][i], 0), (0, -[0, 1.4, 2.9, 4.9][i] * RIG_H / [5, 5.5, 6, 8][i], 0), (1, 0, 0), (0, -1, 0), k)
    K.grp('guns')
    for i in range(3): weapon(Fig([5, 5.5, 6][i], 0), (0, -1.6 * i * RIG_H / [5, 5.5, 6][i], 0), (1, 0, 0), (0, -1, 0), f'musket{i + 1}')
    K.studio(PT)
    V_ = dict(line=(['line'], (-3.6, 5, -60), (-3.6, 5, 0), (2500, 960), 34))
    V_['back'] = (['line'], (-3.6, 5, 60), (-3.6, 5, 0), (2500, 960), 34)
    for t, h in TIERS.items():
        V_[t + 'p'] = ([t], (-h * .95 , h * .80, -h * 1.95), (h * (.17 if t < 'd3' else .24), h * (.52 if t < 'd4' else .58), 0), (1100, 1000), None, 56 if t < 'd3' else 50); V_[t + 's'] = ([t], (40, h * .52, 0), (0, h * .52, 0), (800, 800), h * 1.6)
        if t != 'd4': V_[t + 'r'] = ([t + 'r'], (-h * 1.35, h * .8, -h * 1.45), (h * .05, h * .52, -h * .32), (1000, 860), None, 46)
    V_['d4n'] = (['d4n'], (0, 4.9, -60), (0, 4.9, 0), (900, 1000), 11)
    V_['split'] = (['split'], (0, 4.35, -40), (0, 4.35, 0), (900, 1000), 9.6); V_['bare'] = (['bare'], (0, 2.6, -40), (0, 2.6, 0), (600, 900), 6.4)
    V_['blades'] = (['blades'], (2, -2.5, -40), (2, -2.5, 0), (1100, 860), 9.6); V_['guns'] = (['guns'], (1.6, -1.6, -40), (1.6, -1.6, 0), (1000, 800), 7)
    K.run(V_)

def sheets(D, dst):
    sys.argv = ['', D, dst]; from sketch_sheet import Sheet, INK, RED, MUTE, SM, T as F, H2
    TX = lambda s, x, y, L: [s.d.multiline_text((x, y + i * 40), '•  ' + t, INK, F) for i, t in enumerate(L)]
    s = Sheet(2600, 2330, 'Skeleton 1 · Barisan', 'Satu skala untuk semua. Tinggi dihitung sampai ubun-ubun; helm, jambul, mahkota, dan roda menambah di atasnya.')
    for n, y, t in (('line', 190, 'Depan'), ('back', 1270, 'Belakang')):
        o = s.pic(n, 50, y, 2500); s.cap(60, y + 10, t); g = s.pt('g0', o)[1]; s.d.line([(60, g), (2540, g)], fill=MUTE, width=2)
        if n == 'line':
            for k, a, b in (('man', 'Pemain (skala)', '5 stud'), ('d1', 'd1 Skeleton', '5 stud'), ('d2', 'd2 Armored Skeleton', '5,5 stud'), ('d3', 'd3 Ancient Skeleton', '6 stud'), ('d4', 'd4 Bone Warden (miniboss)', '8 stud')):
                x = s.pt(k + 'B', o)[0]; s.d.text((x, g + 22), a, INK, F, anchor='ma'); s.d.text((x, g + 56), b, RED, F, anchor='ma')
    s.im.save(f'{dst}/Skeleton_1_Barisan.png')
    s = Sheet(2600, 2460, 'Skeleton 2 · Tiap tingkat', 'Kanan: tampak samping. Skala tiap gambar disesuaikan, jadi jangan dibandingkan antar tingkat.')
    I = (('d1', 'd1 Skeleton · 5 stud', ['Tulang polos, tanpa zirah', 'Celana & selempang pelaut sobek', 'Pedang berkarat, satu tangan']), ('d2', 'd2 Armored Skeleton · 5,5 stud', ['Helm besi bertepi lebar', 'Pelat dada, satu pelindung bahu kiri', 'Pedang lebar, satu tangan']),
         ('d3', 'd3 Ancient Skeleton · 6 stud', ['Zirah perunggu kehijauan penuh', 'Helm berjambul, jubah robek', 'Pedang besar, dua tangan']), ('d4', 'd4 Bone Warden · 8 stud', ['Roda kemudi patah di punggung', 'Dada terbuka: inti kabut menyala', 'Bilah dari lunas kapal, dua tangan']))
    for i, (k, t, L) in enumerate(I):
        x, y = 40 + 1280 * (i % 2), 180 + 1140 * (i // 2); s.pic(k + 'p', x - 10, y + 50, 840); s.pic(k + 's', x + 760, y + 210, 500) if k != 'd4' else (s.pic('d4s', x + 830, y + 20, 440), s.pic('d4n', x + 830, y + 470, 440), s.d.text((x + 1050, y + 975), 'Tanpa senjata: inti kabut di dada', MUTE, SM, anchor='ma')); s.cap(x + 20, y, t); TX(s, x + 40, y + 850, L)
    s.im.save(f'{dst}/Skeleton_2_Tingkat.png')
    s = Sheet(2600, 2180, 'Skeleton 3 · Penembak, senjata, & bagian R15', 'Penembak memakai badan dan zirah yang sama, hanya senjatanya yang diganti. d4 tidak punya versi penembak.')
    for i, t in enumerate(('d1 · musket tua berkarat', 'd2 · musket baja', 'd3 · musket hias berbayonet')): s.pic(f'd{i + 1}r', 10 + 850 * i, 250, 880); s.cap(70 + 850 * i, 175, t)
    s.cap(60, 1130, 'Pedang (skala sama)', 'd1, d2, d3, d4 dari atas'); s.pic('blades', 40, 1230, 940); s.cap(1010, 1130, 'Musket (skala sama)', 'd1, d2, d3 dari atas'); s.pic('guns', 990, 1250, 760)
    s.cap(1830, 1130, 'Badan dasar = 15 bagian R15', 'Dipakai semua tingkat; zirah ditempel di atasnya.'); s.pic('split', 1780, 1220, 800)
    s.im.save(f'{dst}/Skeleton_3_Senjata_dan_Rig.png')

if __name__ == '__main__':
    if 'bpy' in sys.modules: build()
    else:   # dua Blender sekaligus (batas user), hasilnya digabung
        import json; out = sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp(); only = sys.argv[2:]
        N = only or ['line', 'back', 'split', 'blades', 'guns', 'd1p', 'd1s', 'd1r', 'd2p', 'd2s', 'd2r', 'd3p', 'd3s', 'd3r', 'd4p', 'd4s', 'd4n']; P = []
        for i in range(2):
            if N[i::2]: d = f'{out}/_{i}'; os.makedirs(d, exist_ok=True); P.append((d, subprocess.Popen([r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe', '--background', '--python-exit-code', '1', '--python', os.path.abspath(__file__), '--', d] + N[i::2], stdout=subprocess.PIPE, text=True)))
        XY = json.load(open(f'{out}/xy.json')) if os.path.exists(f'{out}/xy.json') else {}
        for d, p in P:
            log = p.communicate()[0]; print('\n'.join(q for q in log.splitlines() if 'UJUNG' in q or 'Error' in q)); assert p.returncode == 0, log[-2000:]
            XY.update(json.load(open(f'{d}/xy.json'))); [os.replace(f'{d}/{q}', f'{out}/{q}') for q in os.listdir(d) if q.endswith('.png')]
        json.dump(XY, open(f'{out}/xy.json', 'w')); sheets(out, os.path.normpath(f'{HERE}/../sketches'))
