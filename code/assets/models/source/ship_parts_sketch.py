# Sketsa 18 komponen kapal baru (Sail, Cannon, Helm, Figurehead). Lembar: ship_parts_sheet.py
#   blender --background --python ship_parts_sketch.py -- <folder render> [nama tampak ...]
# Bentuk kapal & komponen awal dipinjam dari starter_ship_sketch.py (bagian fungsi saja, sebelum adegannya dibuat).
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
exec(open(f'{HERE}/starter_ship_sketch.py', encoding='utf8').read().split("grp('hull'); hull()")[0])
import sketch_kit
from mathutils import Matrix
BASE = sketch_kit.B
COL.update(canvas=(.86, .72, .48), blue=(.07, .20, .38), rust=(.50, .13, .05), storm=(.04, .20, .22), glow=(.35, .95, .85), bronze=(.50, .27, .10), copper=(.72, .28, .12), wood2=(.50, .28, .12),
           stone=(.62, .58, .50), horn=(.80, .70, .50), fin=(.10, .27, .42), belly=(.70, .74, .72), shell=(.16, .30, .12), skin=(.36, .48, .20), robe=(.24, .36, .44), face=(.80, .58, .40), black=(.02, .02, .02), flame=(1, .62, .12), scale=(.05, .27, .27))

def at(off=(0, 0, 0)):   # geser semua bentuk berikutnya
    o = V(off); sketch_kit.B = lambda p: BASE(V(p) + o)
def loft(path, rad, m, n=8, side=None, caps=True):   # badan melengkung bersegi: titik + (lebar, tinggi)
    path = [V(p) for p in path]; vs = []; fs = []
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized(); s = V(side or (1, 0, 0)); s = (s - t * s.dot(t)).normalized(); u = s.cross(t); a, b = rad[i]
        for k in range(n): w = 2 * math.pi * (k + .5) / n; vs.append(p + s * math.cos(w) * a + u * math.sin(w) * b)
    for i in range(len(path) - 1):
        for k in range(n): j = (k + 1) % n; fs.append((i * n + k, i * n + j, i * n + n + j, i * n + n + k))
    if caps: fs += [tuple(range(n)), tuple(range((len(path) - 1) * n, len(path) * n))]
    mesh(vs, fs, m)
def plate(pts, m, t=.25): mesh(pts, [tuple(range(len(pts)))], m, False, t)
def hoop(c, r, w, d, m, ax=2, n=20, a0=0, a1=360):   # cincin / busur berpenampang kotak di sumbu ax
    c = V(c); full = a1 - a0 >= 360; vs = []; fs = []; k = n if full else n + 1
    for i in range(k):
        q = math.radians(a0 + (a1 - a0) * i / n)
        for rr, dd in ((r - w / 2, -d / 2), (r + w / 2, -d / 2), (r + w / 2, d / 2), (r - w / 2, d / 2)):
            p = [0, 0, 0]; p[ax] = dd; p[(ax + 1) % 3] = rr * math.cos(q); p[(ax + 2) % 3] = rr * math.sin(q); vs.append(c + V(p))
    for i in range(n):
        j = (i + 1) % k
        for e in range(4): fs.append((i * 4 + e, i * 4 + (e + 1) % 4, j * 4 + (e + 1) % 4, j * 4 + e))
    if not full: fs += [(0, 1, 2, 3), tuple(range(n * 4, n * 4 + 4))]
    mesh(vs, fs, m)
def ball(c, r, m, n=12):
    k = 7; c = V(c); lathe(c - V((0, r, 0)), c + V((0, r, 0)), [(r - r * math.cos(math.pi * i / k), max(.02, r * math.sin(math.pi * i / k))) for i in range(k + 1)], m, n)
def canvas(f, nx, ny, m, a0=0, a1=1, b0=0, b1=1):   # kain dari fungsi (u, v) 0..1
    vs = [f(a0 + (a1 - a0) * i / nx, b0 + (b1 - b0) * j / ny) for j in range(ny + 1) for i in range(nx + 1)]
    mesh(vs, [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)], m, True, .12)

# ---------- SAIL. Titik asal = tiang; y sama dengan kapal (geladak 3,5)
def mast(top=27.5): cyl((0, DECK, 0), (0, top, 0), .72, 'hull', 10, .5)
def sail_starter(): at((0, 0, 0 - MAST)); mainsail(); at()
def sail_lateen():   # segitiga searah kapal, tiang melintang miring
    F, P, C = V((1.0, 12.2, -6.2)), V((1.0, 31, 5.5)), V((1.0, 12.4, 11.2)); d = (P - F).normalized()
    cyl(F - d * 1.2, P + d * 1.0, .42, 'trim', 8, .26)
    def f(u, v):
        a = F + (P - F) * (1 - v); b = C + (P - C) * (1 - v); p = a + (b - a) * u; return (p.x + .45 + 2.6 * math.sin(math.pi * u) * math.sin(math.pi * min(v * .75 + .02, 1)), p.y - .1, p.z + .1)
    for a, b, m in ((.0, .55, 'canvas'), (.55, .75, 'rust'), (.75, 1, 'canvas')): canvas(f, 8, 4, m, b0=max(a, .02), b1=b)
    cyl(C, (4.4, 6.2, 12.5), .09, 'rope', 5); hoop((.5, 21.6, 0), .95, .25, .5, 'iron', 1, 12)
def sail_batten():   # kipas berbilah: tiap bilah lebih miring
    n = 6; L = [V((-6.6 + .25 * i, 11.4 + 2.35 * i, -1.1)) for i in range(n)]; R = [V((8.8 - .10 * i * i, 11.0 + 3.0 * i + .08 * i * i, -1.1)) for i in range(n)]
    for i in range(n):
        d = (R[i] - L[i]).normalized(); cyl(L[i] - d * .5 + V((0, 0, .0)), R[i] + d * .7, .30 if i in (0, n - 1) else .2, 'trim' if i in (0, n - 1) else 'wood2', 7)
    for i in range(n - 1):
        def f(u, v, i=i):
            a = L[i].lerp(R[i], u); b = L[i + 1].lerp(R[i + 1], u); p = a.lerp(b, v); e = math.sin(math.pi * v); p = p + V(((-1.0 * max(0, u - .8) / .2 + .6 * max(0, .2 - u) / .2) * e, 0, -.25 - 1.3 * e * math.sin(math.pi * u) ** .6)); return p
        canvas(f, 8, 4, 'rust')
    for i in range(1, n): cyl(R[i], (4, 5.2, 7), .05, 'rope', 4)
def sail_cloud():   # layar utama lebar + layar atas, bergaris biru, ujung bercabang
    for y0, y1, w0, w1, bel, cut in ((19.0, 11.0, 7.6, 9.0, 2.0, 1.7), (27.0, 20.0, 5.0, 6.7, 1.5, .5)):
        cyl((-w0 - .8, y0 + .3, -.9), (w0 + .8, y0 + .3, -.9), .4, 'trim', 8)
        def f(u, v): s = 2 * u - 1; w = w0 + (w1 - w0) * v; return (s * w, y0 + (y1 - y0) * v + cut * (1 - abs(s)) * v ** 2, -1.15 - bel * (1 - s * s) * math.sin(math.pi * min(v * .8 + .08, 1)))
        for i in range(6): canvas(f, 2, 5, 'blue' if i in (1, 4) else 'sail', i / 6, (i + 1) / 6)
        for s in (-1, 1): cyl((s * w0, y0 + .3, -.9), (0, y0 + 2.0, 0), .07, 'rope', 5)
    plate([(0, 29.6, .3), (0, 28.2, .3), (0, 28.9, 5.2)], 'blue', .12); cyl((0, 27, 0), (0, 30, 0), .16, 'trim', 6)
def sail_storm():   # sayap badai: rusuk memancar, tepi kain bergelombang
    H = V((0, 12.2, -.9)); T = [V((0, 27.6, -.9)), V((5.6, 27.0, -.6)), V((9.6, 22.8, -.2)), V((11.2, 17.2, .3)), V((9.6, 11.6, .8))]
    for s in (-1, 1):
        m = lambda p: V((p.x * s, p.y, p.z))
        for a, b in zip(T, T[1:]):
            def f(u, v):
                r = .06 + .94 * v; p = H.lerp(a, r).lerp(H.lerp(b, r), u); q = p + (H - p) * .17 * math.sin(math.pi * u) * v ** 2; return m(q + V((0, 0, -1.5 * math.sin(math.pi * u) * math.sin(math.pi * v * .85))))
            canvas(f, 6, 5, 'storm', b0=0, b1=.86); canvas(f, 6, 1, 'glow', b0=.86, b1=.91); canvas(f, 6, 1, 'storm', b0=.91, b1=1)
        for t in T[1:]: cyl(m(H), m(t + (t - H).normalized() * .9), .3, 'trim', 7, .1)
    cyl(H - V((0, 0, .3)), H + V((0, 0, .9)), 1.0, 'iron', 10); ball(H + V((0, .0, -.7)), .75, 'glow')

# ---------- CANNON. Titik asal = tengah kereta di geladak, laras ke +x
def wheel(x, z, r, w=.42, m='trim'): cyl((x, r, z - w / 2), (x, r, z + w / 2), r, m, 12); cyl((x, r, z - w / 2 - .1), (x, r, z + w / 2 + .1), r * .3, 'iron', 8)
def carriage(x0, x1, hz, y, r=.5):
    for s in (-1, 1):
        z = s * hz; beam((x0, y - .75, z), (x1, y - .75, z), .4, .8, 'hull'); beam((x0 + .9, y - .15, z), (x1, y - .15, z), .4, .5, 'hull'); wheel(x0 + .4, z + s * .42, r); wheel(x1 - .5, z + s * .42, r)
        beam((x1 - 1.15, y + .15, z), (x1 - .4, y + .15, z), .5, .2, 'iron')
    beam((x0 + .4, r, -hz - .3), (x0 + .4, r, hz + .3), .3, .3, 'trim'); beam((x1 - .5, r, -hz - .3), (x1 - .5, r, hz + .3), .3, .3, 'trim')
def gun(x, y, z, prof, m, d=(1, 0, 0)):
    d = V(d).normalized(); p = V((x, y, z)); lathe(p, p + d * prof[-1][0], prof, m, 14); e = p + d * prof[-1][0]; cyl(e - d * .1, e + d * .03, prof[-1][1] * .62, 'black', 12)
def can_starter(): at((-3.9, -DECK, -5)); cannon(1, 5); at()
def can_carronade():   # gemuk, pendek, di atas alas geser
    beam((-2.0, .35, 0), (2.3, .35, 0), 2.4, .5, 'hull'); beam((-1.6, .8, 0), (1.7, .8, 0), 1.5, .45, 'trim')
    for x in (-1.6, 1.8): beam((x, .33, -1.35), (x, .33, 1.35), .4, .62, 'iron')
    for s in (-1, 1): beam((-.55, 1.4, s * 1.12), (1.0, 1.4, s * 1.12), .4, 1.1, 'hull'); cyl((.2, 1.95, s * 1.4), (.2, 1.95, s * .9), .26, 'iron', 8)
    gun(-1.95, 2.0, 0, [(0, .2), (.15, .4), (.4, .35), (.5, .85), (.9, 1.0), (1.0, 1.1), (1.35, 1.1), (1.4, .98), (2.9, .92), (2.95, 1.06), (3.3, 1.06), (3.4, .95), (4.2, 1.12), (4.35, 1.12)], 'iron')
    cyl((-.95, 2.0, 0), (-.6, 2.0, 0), 1.14, 'brass', 14)
def can_culverin():   # panjang, ramping, dua roda besar berjari-jari
    for s in (-1, 1):
        z = s * 1.0; hoop((.4, 1.25, z), 1.12, .26, .3, 'trim', 2, 16); cyl((.4, 1.25, z - .22), (.4, 1.25, z + .22), .28, 'iron', 8)
        for k in range(4): t = math.pi * k / 4; d = V((math.cos(t), math.sin(t), 0)) * 1.05; beam(V((.4, 1.25, z)) - d, V((.4, 1.25, z)) + d, .16, .16, 'hull', (0, 0, 1))
        beam((-2.6, .35, s * .3), (1.2, 1.75, s * .5), .3, .55, 'hull')
    cyl((.4, 1.25, -1.2), (.4, 1.25, 1.2), .18, 'iron', 8); beam((-2.6, .3, -.55), (-2.6, .3, .55), .5, .5, 'trim')
    gun(-1.9, 2.2, 0, [(0, .14), (.12, .3), (.35, .2), (.45, .5), (.6, .62), (.9, .62), (.95, .52), (2.6, .47), (2.65, .58), (2.9, .58), (2.95, .44), (5.0, .37), (5.05, .47), (5.25, .47), (5.3, .34), (7.4, .29), (7.6, .46), (7.85, .46)], 'bronze')
def can_twin():   # dua laras ramping di satu kereta
    carriage(-1.7, 1.5, 1.12, 1.55, .48); beam((-1.4, 1.05, 0), (1.2, 1.05, 0), 1.9, .3, 'hull')
    for s in (-1, 1): gun(-1.8, 1.95, s * .53, [(0, .12), (.12, .26), (.35, .18), (.45, .44), (.7, .5), (.8, .5), (.85, .43), (4.3, .35), (4.35, .46), (4.65, .46)], 'iron')
    for x in (-.4, 1.5): beam((x, 1.95, -1.1), (x, 1.95, 1.1), .32, 1.12, 'brass')
def can_mortar():   # kuali di alas bundar, laras mendongak
    cyl((0, 0, 0), (0, .45, 0), 2.0, 'trim', 14); cyl((0, .45, 0), (0, .95, 0), 1.75, 'hull', 14); cyl((0, .6, 0), (0, .8, 0), 1.82, 'iron', 14)
    for s in (-1, 1): plate([(-1.2, .95, s * 1.15), (1.2, .95, s * 1.15), (.6, 2.5, s * 1.15), (-.5, 2.5, s * 1.15)], 'hull', .4); cyl((0, 2.0, s * 1.45), (0, 2.0, s * .8), .32, 'iron', 8)
    gun(-.75, 1.3, 0, [(0, .5), (.25, .82), (1.0, .95), (1.05, 1.05), (1.35, 1.05), (1.4, .95), (2.5, .95), (2.55, 1.16), (3.0, 1.16)], 'iron', (.62, .8, 0))
    for x, z in ((-1.35, .0),): ball((x - .1, 1.35, z), .38, 'iron')
def can_storm():   # laras berlilit tembaga, garpu petir di mulut, bola badai di belakang
    carriage(-1.7, 1.5, 1.0, 1.55, .5)
    gun(-1.3, 2.0, 0, [(0, .55), (.2, .68), (.9, .68), (1.0, .5), (3.7, .44), (3.75, .62), (4.1, .62)], 'iron')
    for i in range(5): hoop((-.1 + i * .5, 2.0, 0), .66, .24, .24, 'copper', 0, 14)
    ball((-1.75, 2.05, 0), .62, 'glow'); hoop((-1.75, 2.05, 0), .74, .16, .22, 'copper', 2, 14)
    for a in (90, 210, 330): t = math.radians(a); d = V((0, math.sin(t), math.cos(t))); c = V((2.6, 2.0, 0)); beam(c + d * .55, c + d * .95 + V((.7, 0, 0)), .2, .2, 'copper'); beam(c + d * .95 + V((.6, 0, 0)), c + d * .5 + V((1.7, 0, 0)), .2, .2, 'copper')
    ball((3.7, 2.0, 0), .34, 'glow', 8)

# ---------- HELM. Titik asal = lantai, juru mudi di +z
def post(h=3.1, w=.55, z=.1, m='trim'):
    for d in (-w, w): beam((d, 0, z), (d, h, z), .35, .9, m, (0, 0, 1))
    beam((-w - .5, .2, z), (w + .5, .2, z), 1.8, .4, m)
def ship_wheel(c, R=1.42, n=8, rim='hull', sp='hull', grip='hull', hub='hull', rot=.39, L=2.1, d=.34):
    c = V(c); hoop(c, R, .36, d, rim); cyl(c - V((0, 0, .3)), c + V((0, 0, .3)), .42, hub, 10)
    for i in range(n): t = 2 * math.pi * i / n + rot; e = V((math.cos(t), math.sin(t), 0)); beam(c + e * .3, c + e * (R + .1), .2, .2, sp, (0, 0, 1)); beam(c + e * (R + .1), c + e * L, .27, .27, grip, (0, 0, 1))
def helm_starter(): at((0, -DECK, -HELM)); helm(); at()
def helm_iron():
    post(); C = V((0, 3.1, .95)); cyl(C - V((0, 0, 1.1)), C, .42, 'iron', 10); ship_wheel(C, 1.5, 8, 'hull', 'hull', 'trim', 'iron', L=2.25, d=.42)
    hoop(C, 1.74, .16, .56, 'iron', 2, 20)
    for i in range(4): t = math.pi / 2 * i; e = V((math.cos(t), math.sin(t), 0)); beam(C + e * 1.2, C + e * 1.8, .75, .56, 'iron', (0, 0, 1))
    for d in (-.55, .55): beam((d, .4, .1), (d, 1.0, .1), .5, 1.05, 'iron', (0, 0, 1))
def helm_twin():
    for z in (-.95, .95): beam((-.95, .2, z), (.95, .2, z), .5, .4, 'trim'); beam((0, .2, z), (0, 3.3, z), .75, .4, 'trim', (0, 0, 1))
    beam((0, .2, -1.6), (0, .2, 1.6), .9, .4, 'trim'); cyl((0, 3.1, -1.7), (0, 3.1, 1.7), .34, 'hull', 10); cyl((0, 3.1, -.6), (0, 3.1, .6), .62, 'wood2', 12)
    for i in range(4): cyl((0, 3.1, -.5 + i * .27), (0, 3.1, -.36 + i * .27), .7, 'rope', 12)
    for z in (-1.65, 1.65): ship_wheel((0, 3.1, z), 1.42, 8, 'wood2', 'hull', 'trim', 'brass')
def helm_gunner():   # poros = mulut meriam, gagang = peluru, bidik kuningan di atas
    post(3.0); C = V((0, 3.1, .95)); lathe(C - V((0, 0, 1.5)), C + V((0, 0, .5)), [(0, .3), (.3, .62), (.6, .55), (1.6, .48), (1.7, .66), (2.0, .66)], 'iron', 12); cyl(C + V((0, 0, .4)), C + V((0, 0, .53)), .4, 'black', 12)
    hoop(C, 1.42, .34, .34, 'wood2')
    for i in range(6):
        t = math.pi * i / 3; e = V((math.cos(t), math.sin(t), 0)); beam(C + e * .6, C + e * 2.0, .22, .22, 'hull', (0, 0, 1)); ball(C + e * 2.15, .3, 'iron', 8); beam(C + e * 1.2, C + e * 1.64, .42, .44, 'brass', (0, 0, 1))
    cyl((0, 3.5, -.2), (0, 4.75, -.2), .15, 'brass', 8); hoop((0, 5.2, -.2), .45, .14, .18, 'brass', 2, 14); beam((0, 4.75, -.2), (0, 5.65, -.2), .09, .09, 'brass'); beam((-.45, 5.2, -.2), (.45, 5.2, -.2), .09, .09, 'brass')
def helm_storm():   # bola badai di tengah tiga busur, jari-jari berbentuk kilat
    C = V((0, 3.2, .8)); cyl((0, 0, 0), (0, .4, 0), 1.2, 'trim', 6); loft([(0, .4, 0), (0, 1.4, -.35), (0, 2.6, -.5), (0, 3.2, -.2)], [(.6, .6), (.34, .4), (.34, .4), (.45, .45)], 'iron', 6); cyl((0, 3.2, -.3), (0, 3.2, .4), .3, 'copper', 8)
    ball(C, .62, 'glow'); hoop(C, .74, .16, .3, 'copper', 2, 14)
    for a in (90, 210, 330):
        hoop(C, 1.65, .34, .34, 'iron', 2, 8, a - 47, a + 47); t = math.radians(a); e = V((math.cos(t), math.sin(t), 0)); s = V((-e.y, e.x, 0))
        plate([C + e * a + s * b for a, b in ((.66, -.02), (1.22, .30), (1.16, .04), (1.60, .06), (1.04, -.32), (1.10, -.06))], 'copper', .24)
        for b in (-30, 0, 30): w = math.radians(a + b); g = V((math.cos(w), math.sin(w), 0)); beam(C + g * 1.8, C + g * 2.3, .26, .26, 'copper', (0, 0, 1))

# ---------- FIGUREHEAD. Titik asal = muka linggi haluan, depan = -z. Bagian belakang masuk ke haluan
def fig_marlin():
    P = [(0, -2.6, 1.6), (0, -1.9, -.2), (0, -.9, -1.9), (0, .35, -3.4), (0, 1.35, -4.6), (0, 1.9, -5.4)]; R = [(.5, .6), (.8, 1.05), (.88, 1.25), (.78, 1.08), (.52, .68), (.24, .28)]
    loft(P, R, 'fin'); cyl((0, 1.85, -5.2), (0, 3.7, -8.4), .24, 'horn', 7, .04)
    loft([V(p) + V((0, -.36, -.2)) for p in P[1:5]], [(a * .9, b * .8) for a, b in R[1:5]], 'belly')
    plate([(0, -.2, -.6), (0, 2.6, -.9), (0, 2.1, -1.9), (0, 1.7, -2.7), (0, 1.0, -3.0), (0, .3, -2.2)], 'blue', .22)
    for s in (-1, 1): plate([(s * .7, -.6, -2.6), (s * 1.0, -1.0, -1.6), (s * 2.7, -2.2, -.3), (s * 2.0, -1.3, -1.7)], 'blue', .2); ball((s * .55, 1.0, -3.9), .2, 'black', 8)
def fig_turtle():
    loft([(0, -.9, 1.2), (0, -.4, .2), (0, .25, -1.3), (0, .7, -2.7), (0, .85, -3.4)], [(1.2, .7), (1.95, 1.05), (2.1, 1.15), (1.5, .85), (.8, .5)], 'shell', 10)
    loft([(0, -1.1, 1.0), (0, -.75, .1), (0, -.1, -1.4), (0, .4, -2.9), (0, .6, -3.6)], [(1.25, .5), (2.1, .55), (2.25, .55), (1.6, .5), (.7, .4)], 'horn', 10)
    for z, y, w in ((-.15, .8, .75), (-1.35, 1.35, .85), (-2.45, 1.52, .6)): a = V((0, y, z)); d = V((0, .35, -1)).normalized(); plate([a + V((w * math.cos(math.pi * i / 3), 0, 0)) + d * w * .72 * math.sin(math.pi * i / 3) for i in range(6)], 'skin', .3)
    loft([(0, .5, -3.0), (0, 1.0, -4.0), (0, 1.45, -4.8), (0, 1.45, -5.7), (0, 1.25, -6.2)], [(.5, .45), (.55, .5), (.8, .72), (.72, .6), (.35, .3)], 'skin', 8)
    for s in (-1, 1): ball((s * .68, 1.7, -5.1), .2, 'black', 8); plate([(s * 1.5, .1, -2.3), (s * 2.9, .3, -2.9), (s * 4.3, -.9, -1.6), (s * 4.6, -2.0, .2), (s * 3.3, -1.3, -.6), (s * 1.8, -.3, -1.1)], 'skin', .35)
def fig_ram():
    loft([(0, -2.3, 1.2), (0, -1.0, -.3), (0, .5, -1.4), (0, 1.5, -2.2)], [(1.0, 1.1), (1.25, 1.45), (1.15, 1.3), (.95, 1.0)], 'wood2', 8)
    loft([(0, 2.0, -1.3), (0, 1.75, -2.3), (0, 1.0, -3.2), (0, .45, -3.8)], [(.95, .95), (1.08, 1.05), (.92, .88), (.78, .7)], 'wood2', 8); loft([(0, .5, -3.7), (0, .2, -4.02)], [(.84, .74), (.62, .5)], 'horn', 8)
    for s in (-1, 1): ball((s * .3, .5, -4.02), .13, 'black', 6)
    for s in (-1, 1):
        n = 13; P = []; R = []
        for i in range(n): t = math.radians(100 - 36 * i); r = 1.45 * (1 - i / 17); P.append((s * (.95 + .11 * i), 1.35 + r * math.sin(t), -1.5 - r * math.cos(t) * -1.0)); q = .52 * (1 - i / 15); R.append((q, q))
        loft(P, R, 'horn', 7); ball((s * .92, 1.75, -2.75), .22, 'black', 8); plate([(s * .8, 1.2, -1.9), (s * 1.0, .7, -2.2), (s * 1.9, .1, -2.3)], 'hull', .25)
    for z, y in ((-.55, -.75), (-1.35, .4)): loft([(0, y, z), (0, y + .22, z - .2)], [(1.38, 1.55), (1.38, 1.5)], 'brass', 8)
def fig_keeper():   # penjaga lentera: jubah menyapu ke haluan, kepala silinder & mata titik
    loft([(0, -4.2, 1.8), (0, -2.8, .5), (0, -1.0, -.6), (0, .7, -1.5), (0, 1.7, -1.9)], [(.7, .5), (1.35, 1.0), (1.15, .95), (.95, .75), (.7, .55)], 'robe', 8)
    H = V((0, 2.75, -2.3)); cyl(H - V((0, .62, 0)), H + V((0, .58, 0)), .68, 'face', 12)
    loft([H + V((0, -.75, 1.25)), H + V((0, .15, .95)), H + V((0, .35, .2)), H + V((0, .2, -.42))], [(.75, .7), (1.05, 1.1), (1.1, 1.15), (1.02, 1.05)], 'robe', 8, caps=False)
    loft([H + V((0, -1.1, .75)), H + V((0, -.7, .1))], [(1.15, .8), (1.0, .8)], 'robe', 8)
    for s in (-1, 1): ball(H + V((s * .25, .0, -.66)), .12, 'black', 6); beam((s * 1.05, 1.2, -1.7), (s * .85, .35, -3.0), .62, .62, 'robe'); beam((s * .85, .35, -3.0), (s * .22, .75, -4.2), .52, .52, 'robe'); beam((s * .3, .7, -4.05), (s * .12, .85, -4.5), .4, .4, 'face')
    L = V((0, .15, -4.7)); cyl(L + V((0, .72, 0)), L + V((0, .98, 0)), .5, 'brass', 6, .15); cyl(L - V((0, .6, 0)), L + V((0, .72, 0)), .4, 'flame', 6); cyl(L - V((0, .82, 0)), L - V((0, .58, 0)), .52, 'brass', 6)
    for a in range(3): t = math.radians(120 * a + 30); e = V((math.cos(t) * .46, 0, math.sin(t) * .46)); beam(L + e - V((0, .6, 0)), L + e + V((0, .75, 0)), .1, .1, 'brass')
def fig_serpent():   # naga laut badai: leher tebal merapat ke haluan
    loft([(0, -4.0, 1.4), (0, -2.6, -.6), (0, -.9, -1.5), (0, .8, -1.5), (0, 2.2, -1.5), (0, 3.0, -2.3)], [(.9, 1.0), (1.15, 1.2), (1.15, 1.2), (1.05, 1.1), (.95, 1.0), (.8, .8)], 'scale', 8)
    loft([(0, 3.1, -1.5), (0, 3.15, -2.6), (0, 2.85, -3.8), (0, 2.6, -5.0), (0, 2.5, -5.4)], [(.7, .6), (1.05, .72), (.82, .5), (.6, .4), (.35, .25)], 'scale', 8); loft([(0, 2.4, -2.3), (0, 2.0, -3.4), (0, 1.75, -4.8)], [(.8, .3), (.65, .25), (.4, .18)], 'scale', 8)
    for y, z in ((-2.7, -1.75), (-1.7, -2.45), (-.6, -2.7), (.5, -2.65), (1.5, -2.5)): beam((-.55, y, z + .12), (.55, y, z + .12), .3, .34, 'glow', (0, 1, 0))
    ball((0, 2.25, -3.9), .36, 'glow', 8)
    for s in (-1, 1):
        ball((s * .88, 3.35, -3.0), .2, 'glow', 8); loft([(s * .6, 3.6, -2.2), (s * .95, 4.4, -1.3), (s * 1.0, 4.9, -.1)], [(.25, .25), (.2, .2), (.05, .05)], 'copper', 6, (1, 0, 0))
        plate([(s * .85, 3.2, -2.0), (s * 2.3, 4.0, -.9), (s * 2.0, 2.9, -.7), (s * 2.3, 1.9, -.4), (s * .9, 2.0, -1.4)], 'storm', .2)
        for i in range(3): beam((s * .5, 2.55 - .05 * i, -4.9 + i * .5), (s * .5, 2.2, -4.9 + i * .5), .13, .13, 'horn')

SAILS = dict(starter=sail_starter, lateen=sail_lateen, batten=sail_batten, cloud=sail_cloud, storm=sail_storm)
CANS = dict(starter=can_starter, carronade=can_carronade, culverin=can_culverin, twin=can_twin, mortar=can_mortar, storm=can_storm)
HELMS = dict(starter=helm_starter, iron=helm_iron, twin=helm_twin, gunner=helm_gunner, storm=helm_storm)
FIGS = dict(marlin=fig_marlin, turtle=fig_turtle, ram=fig_ram, keeper=fig_keeper, serpent=fig_serpent)
_b = sketch_kit.B
def put(off, fn, mir=False):   # pasang di kapal; semua fungsi komponen memakai at() di dalamnya, jadi ditumpuk di sini
    global at; old = at; o = V(off); s = -1 if mir else 1
    def nat(p=(0, 0, 0)): q = V(p); sketch_kit.B = lambda v: BASE(V(((V(v) + q).x * s, (V(v) + q).y, (V(v) + q).z)) + o)
    at = nat; at(); fn(); at = old; at()
grp('hull'); hull()
grp('barrel'); barrel(*BARREL)
grp('mast'); mast()
grp('man'); man(-2.6, 14.4, DECK); man(-.5, -6.5, DECK)
grp('s_man'); man(-4.5, 3, DECK)
grp('c_man'); man(-3.9, 0)
grp('h_man'); man(-3.2, .4)
grp('f_man'); man(-4.6, 0, -4)
grp('stem'); beam((0, -4.3, .6), (0, 3.4, .1), .9, 1.1, 'trim'); [plate([(s * .1, -4.0, .5), (s * .1, 3.1, .1), (s * 2.7, 2.7, 3.0), (s * 2.3, -3.6, 3.4)], 'hull', .4) for s in (-1, 1)]
for k, f in SAILS.items(): grp('s_' + k); f(); grp('S_' + k); put((0, 0, MAST), f)
for k, f in CANS.items(): grp('c_' + k); f(); grp('C_' + k); [put((s * 3.9, DECK, CZ), f, s < 0) for s in (1, -1)]
for k, f in HELMS.items(): grp('h_' + k); f(); grp('H_' + k); put((0, DECK, HELM), f)
for k, f in FIGS.items(): grp('f_' + k); f(); grp('F_' + k); put((0, 5.2, -22.7), f)

studio(dict(o=(0, 0, 0)))
W = {}
for k in SAILS:
    W['s_' + k] = (['s_' + k, 'mast', 's_man'], (46, 20, -22) if k == 'lateen' else (27, 23, -44), (0, 17, 1), (800, 900), None, 56); W['ks_' + k] = (['hull', 'barrel', 'man', 'S_' + k, 'C_starter', 'H_starter'], (64, 20, -30) if k == 'lateen' else (46, 27, -52), (0, 11, -2), (900, 950), None, 38)
for k in CANS:
    W['c_' + k] = (['c_' + k, 'c_man'], (11, 8, 13), (0, 2, 0), (900, 700), None, 52); W['cs_' + k] = (['c_' + k], (0, 2.4, 60), (.6, 2.4, 0), (900, 500), 12); W['kc_' + k] = (['hull', 'barrel', 'C_' + k, 'H_starter'], (27, 22, 27), (1.5, 3, 4), (900, 700), None, 62)
for k in HELMS:
    W['h_' + k] = (['h_' + k, 'h_man'], (5.5, 6.5, 12), (-1, 2.9, 0), (900, 800), None, 52); W['hs_' + k] = (['h_' + k], (0, 3.2, 40), (0, 3.2, 0), (600, 700), 8.4); W['kh_' + k] = (['hull', 'H_' + k, 'C_starter', 'barrel'], (10, 17, 33), (0, 5, 8), (900, 700), None, 60)
for k in FIGS:
    W['f_' + k] = (['f_' + k, 'stem', 'f_man'], (12, 5, -17), (0, .1, -2.2), (900, 850), None, 50); W['fs_' + k] = (['f_' + k, 'stem'], (60, 0, -2.2), (0, 0, -2.2), (800, 700), 13.5); W['kf_' + k] = (['hull', 'mast', 'F_' + k, 'S_starter', 'C_starter'], (30, 11, -50), (0, 5.5, -14), (900, 800), None, 60)
run(W)
