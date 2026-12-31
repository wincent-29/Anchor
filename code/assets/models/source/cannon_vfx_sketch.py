# Sketsa VFX meriam 10 set: semburan moncong, jejak, & bentuk peluru. Lembar: cannon_vfx_sheet.py
#   blender --background --python cannon_vfx_sketch.py -- <folder render> [set ...]
# Meriam = sketsa terkunci (ship_sets_sketch.py) x 1,25. Peluru dirancang di titik nol, terbang ke +x, badan inti r = 1,2 (CombatConfig.Cannonball.Radius).
import sys, os, random
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ship_sets_sketch.py'), encoding='utf8').read().split("want = sys.argv")[0])
# nama: (warna linear, pancaran 0..1, tembus 0..1)
FX = dict(fire0=((1, .74, .26), .75, 1), fire1=((1, .27, .02), .5, .55), fire2=((.62, .06, .01), .4, .42), smoke=((.62, .59, .55), .06, .93), smoke2=((.20, .18, .17), .02, .95),
          foam=((.80, .93, 1), .28, 1), aqua=((.06, .36, .78), .22, .92), mist=((.62, .80, .92), .2, .4), shock=((.95, .78, .52), .3, .42), dust=((.52, .36, .20), .08, .93), sand=((.80, .62, .38), .12, .92),
          moss=((.30, .42, .22), .08, .93), jadeg=((.24, .52, .18), .18, 1), feather=((.90, .88, .82), .25, 1), goldg=((1, .52, .07), .42, 1), redg=((.68, .035, .03), .32, 1),
          warm=((1, .36, .05), .8, .36), warm2=((1, .62, .16), .95, .85), arc=((.55, 1, .93), 1, 1), arc2=((.06, .75, .66), .9, .38), cloud=((.05, .16, .19), .03, .95),
          lilac=((.55, .30, 1), .85, .34), lilac2=((.85, .72, 1), 1, 1), night=((.12, .06, .30), .15, .92))
def fxmat(n):
    if n not in FX or n in MATS: return newmat(n)
    c, e, a = FX[n]; m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    for k, v in (('Base Color', (*c, 1)), ('Emission Color', (*c, 1)), ('Emission Strength', e), ('Alpha', a), ('Roughness', .95)): b.inputs[k].default_value = v
    MATS[n] = m; return m
sketch_kit.mat = fxmat; mat = fxmat
R = random.Random(7); pi = math.pi
MZ = V(((BX + 5.34) * 1.25, BY * 1.25, 0)); END = V((25.5, 5.6, 0))
def path(t): return V((MZ.x + 1 + (END.x - MZ.x - 1) * t, MZ.y + (END.y - MZ.y) * t + 1.7 * math.sin(pi * t * .9), 0))   # 0 = moncong, 1 = peluru
def tang(t): return (path(min(t + .01, 1.01)) - path(t - .01)).normalized()
def around(t, a, r):   # titik di sekeliling lintasan
    d = tang(t); u = V((0, 0, 1)); w = u.cross(d); return path(t) + (w * math.cos(a) + u * math.sin(a)) * r
def rot(a): return V((0, math.cos(a), math.sin(a)))
def puff(c, r, m, sq=(1, 1, 1)):   # gumpalan asap bersegi
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1); ph = [R.uniform(0, 6) for _ in range(3)]; vs = []
    for v in bm.verts: q = v.co; k = 1 + .16 * math.sin(3.1 * q.x + ph[0]) + .16 * math.sin(3.7 * q.y + ph[1]) + .12 * math.sin(4.1 * q.z + ph[2]); vs.append(V(c) + V((q.x * sq[0], q.y * sq[1], q.z * sq[2])) * r * k)
    fs = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); mesh(vs, fs, m)
def flame(b, d, L, w, m, bend=(0, 0, 0), n=6):   # lidah: gemuk di pangkal, runcing di ujung
    b, d, k = V(b), V(d).normalized(), V(bend); P = [b + d * L * t + k * t * t for t in (0, .18, .4, .65, .85, 1)]; side = (0, 0, 1) if abs(d.z) < .8 else (0, 1, 0)
    loft(P, [(w * q, w * q) for q in (.45, .95, 1, .62, .28, .02)], m, n, side)
def ribbon(P, W, m, up=None):   # pita tipis: titik + lebar
    P = [V(p) for p in P]; vs = []
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); s = V(up[i] if isinstance(up, list) else (up or (0, 1, 0))); s = (s - t * s.dot(t)).normalized(); vs += [p - s * W[i] / 2, p + s * W[i] / 2]
    mesh(vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(P) - 1)], m, False, .07)
def bolt(p, q, m, w=.16, k=7, j=.7):   # kilat patah-patah
    p, q = V(p), V(q); P = [p.lerp(q, i / k) + V((R.uniform(-.3, .3), R.uniform(-j, j), R.uniform(-j, j))) * (0 < i < k) for i in range(k + 1)]
    for i, (a, b) in enumerate(zip(P, P[1:])): beam(a, b, w * (1 - .6 * i / k), w * (1 - .6 * i / k), m, (0, 0, 1))
    return P
def bits(c, sp, n, m, r=(.08, .2), bias=(0, 0, 0)):   # serpihan kecil
    for _ in range(n): q = V(c) + V([R.gauss(bias[i], sp[i]) for i in range(3)]); s = R.uniform(*r); lathe(q - V((s * 1.5, 0, 0)), q + V((s * 1.5, 0, 0)), [(0, .01), (s * 1.5, s), (s * 3, .01)], m, 4)
def hexa(c, nrm, r, m, t=.16):
    n = V(nrm).normalized(); u = n.cross(V((0, 0, 1)) if abs(n.z) < .9 else V((1, 0, 0))).normalized(); w = n.cross(u); plate([V(c) + (u * math.cos(pi * i / 3) + w * math.sin(pi * i / 3)) * r for i in range(6)], m, t)
def star(c, r, m, k=.3, t=.12): plate([V(c) + V((math.sin(pi * i / 4), math.cos(pi * i / 4), 0)) * (r if i % 2 == 0 else r * k) for i in range(8)], m, t)
def moonarc(c, r, m, ang=0, t=.3):   # sabit menghadap samping (sumbu z), punggung ke arah ang
    n = 20; O = []; I = []
    for i in range(n + 1): a = ang + math.radians(-125 + 250 * i / n); O.append(V(c) + V((math.cos(a), math.sin(a), 0)) * r); I.append(O[-1] - (V((math.cos(ang), math.sin(ang), 0)) * math.cos((i / n - .5) * pi) * .62 * r) - (O[-1] - V(c)) * .02)
    mesh(O + I, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], m, False, t)
def flash(c0='fire0', c1='fire1', s=1, smoke='smoke', n=7):   # letusan mesiu dasar: inti + lidah pendek + asap di belakangnya
    flame(MZ - V((.3, 0, 0)), (1, 0, 0), 4.2 * s, .75 * s, c0)
    for i in range(6): a = 2 * pi * i / 6 + .3; flame(MZ, V((1, 0, 0)) + rot(a) * R.uniform(.45, .8), R.uniform(1.8, 2.9) * s, .34 * s, c1)
    for i in range(n): a = 2 * pi * i / n + .5; puff(MZ + V((R.uniform(-.2, 1.2), 0, 0)) + rot(a) * R.uniform(1.5, 2.1) * s, R.uniform(.6, 1.05) * s, smoke)
def place(T, fn): old = sketch_kit.B; sketch_kit.B = lambda p: BASE(T @ V(p)); fn(); sketch_kit.B = old
core = lambda m, r=1.2: ball((0, 0, 0), r, m, 16)

# ---------- MARLIN: air. Mahkota cipratan, dua pita air berpilin, bola berparuh
def b_marlin():
    core('blue'); lathe((1.0, 0, 0), (4.0, 0, 0), [(0, .42), (.5, .3), (3, .02)], 'steel', 8); plate([(-.9, .7, 0), (-1.0, 2.1, 0), (-.3, 1.9, 0), (.6, 1.1, 0)], 'navy', .16)
    for s in (-1, 1): plate([(-1.0, 0, 0), (-2.4, s * 1.5, 0), (-1.8, s * .3, 0)], 'navy', .18); plate([(.1, -.3, s * 1.0), (-1.5, -.7, s * 2.1), (-.8, -.3, s * 1.0)], 'blue', .12); ball((.75, .45, s * .78), .2, 'white', 8); ball((.85, .47, s * .9), .11, 'black', 8)
    cyl((-.12, 0, 0), (.1, 0, 0), 1.25, 'steel', 18)
def m_marlin():
    flash(s=.7, n=4)
    for i in range(16): a = 2 * pi * i / 16; L = R.uniform(2.2, 4.4); flame(MZ + rot(a) * .7 + V((.1, 0, 0)), V((.75, 0, 0)) + rot(a), L, .34, 'aqua' if i % 2 else 'foam', V((-.5, -.7, 0)))
    for i in range(9): a = 2 * pi * i / 9; flame(MZ + V((.6, 0, 0)), V((1.9, 0, 0)) + rot(a), R.uniform(3, 4.6), .24, 'foam' if i % 2 else 'aqua')
    bits(MZ, (1.6, 1.5, 1.5), 34, 'foam', (.09, .22), (3.4, .3, 0))
def t_marlin():
    n = 60
    for k, m in ((0, 'aqua'), (pi, 'foam')): ribbon([around(.12 + .85 * i / n, k + i * .30, 1.0 * (.35 + .65 * i / n)) for i in range(n + 1)], [.12 + .62 * i / n for i in range(n + 1)], m, [tang(.12 + .85 * i / n) for i in range(n + 1)])
    loft([path(.35 + .62 * i / 8) for i in range(9)], [(.05 + .05 * i, .05 + .05 * i) for i in range(9)], 'foam', 6, (0, 0, 1))
    for _ in range(34): t = R.uniform(.15, .95); bits(around(t, R.uniform(0, 6), R.uniform(.7, 1.6)) - V((0, .5, 0)), (.1, .1, .1), 1, 'foam', (.07, .17))
# ---------- IRONSHELL: tempurung. Cincin asap tebal, sisik segi enam terlempar, gumpalan berat
def b_turtle():
    core('bronze', 1.14); g = (1 + 5 ** .5) / 2
    for v in [(0, a, b * g) for a in (-1, 1) for b in (-1, 1)] + [(a, b * g, 0) for a in (-1, 1) for b in (-1, 1)] + [(b * g, 0, a) for a in (-1, 1) for b in (-1, 1)]: q = V(v).normalized(); hexa(q * 1.16, q, .58, 'jade', .3)
def m_turtle():
    flash(s=.85, n=0)
    for i in range(13): a = 2 * pi * i / 13; puff(MZ + V((1.6, 0, 0)) + rot(a) * 2.6, R.uniform(.75, 1.0), 'moss' if i % 3 else 'smoke')
    for i in range(9): a = 2 * pi * i / 9 + .2; q = rot(a) + V((.55, 0, 0)); hexa(MZ + V((1.4, 0, 0)) + q * R.uniform(3.3, 4.4), q + V((0, R.uniform(-.5, .5), .5)), R.uniform(.34, .6), 'jadeg' if i % 2 else 'bronze', .2)
def t_turtle():
    for i in range(16): t = .1 + .74 * i / 15; puff(around(t, i * 2.4, .55 * t), .2 + .42 * t * R.uniform(.7, 1.2), 'smoke' if i % 4 else 'moss')
    for ring_ in range(5):   # cincin sisik: tempurung yang terkelupas, makin renggang ke belakang
        t = .26 + .62 * ring_ / 4; rr = 1.75 - .35 * t
        for i in range(6): a = 2 * pi * i / 6 + ring_ * .5; q = around(t + R.uniform(-.012, .012), a, rr); hexa(q, q - path(t) + tang(t) * .35, (.28 + .44 * t) * R.uniform(.8, 1.05), 'jadeg' if (i + ring_) % 3 else 'bronze', .16)
# ---------- RAMHORN: serudukan. Dua ikal debu seperti tanduk, gelombang kejut melengkung
def b_ram():
    core('iron'); cyl((-.16, 0, 0), (.16, 0, 0), 1.27, 'brass', 18); plate([(1.05, .55, -.5), (1.05, .55, .5), (1.32, 0, .4), (1.2, -.5, 0), (1.32, 0, -.4)], 'brass', .3)
    for s in (-1, 1): spiral((-.1, .35, s * 1.25), 1.15, .42, 'horn', s, 1.4, 2, .7)
def m_ram():
    flash(s=.8, n=5, smoke='sand')
    for s in (-1, 1): spiral((MZ.x + 1.7, MZ.y + .5, s * 1.9), 2.7, .85, 'sand', s, 1.45, 2, .5)
    for x, r in ((3.6, 1.7), (4.6, 2.35)): hoop(MZ + V((x, 0, 0)), r, .28, .2, 'foam', 0, 22)
    bits(MZ, (1.3, 1.6, 1.6), 20, 'dust', (.12, .3), (2.5, 0, 0))
def t_ram():
    n = 18   # gelang kejut miring: udara yang diseruduk, bukan mangkuk utuh (mirip kap lampu)
    for i in range(6):
        t = .30 + .60 * i / 5; rr = .7 + 1.75 * t; vs = []
        for q in (.70, .80, .90, 1): c = path(max(.02, t + .05 - .055 * q * q)); d = tang(t); u = V((0, 0, 1)); w = u.cross(d); vs += [c + (w * math.cos(2 * pi * a / n) + u * math.sin(2 * pi * a / n)) * rr * q for a in range(n)]
        mesh(vs, [(a + n * b, (a + 1) % n + n * b, (a + 1) % n + n * b + n, a + n * b + n) for b in range(3) for a in range(n)], 'shock', False, .06); ribbon(vs[-n:] + [vs[-n]], [.22] * (n + 1), 'sand' if i % 2 else 'foam', tang(t))
    for i in range(12): t = .14 + .72 * i / 11; puff(around(t, R.uniform(0, 6), .3), .22 + .5 * t, 'dust')
# ---------- REEFSHARK: gigitan. Rahang bergigi menganga, deretan sirip membelah buih
def b_shark():
    loft([(-1.7, 0, 0), (-1.0, .05, 0), (0, .15, 0), (1.0, .38, 0), (1.9, .55, 0), (2.4, .55, 0)], [(.35, .4), (.95, 1.0), (1.2, 1.12), (1.05, .8), (.62, .42), (.12, .1)], 'grey', 12, (0, 0, 1))
    loft([(-.9, -.35, 0), (.1, -.75, 0), (1.0, -.95, 0), (1.6, -.95, 0)], [(.7, .5), (.95, .5), (.75, .3), (.3, .12)], 'belly', 10, (0, 0, 1)); loft([(.3, -.3, 0), (1.0, -.3, 0), (1.55, -.2, 0)], [(.85, .42), (.78, .42), (.4, .3)], 'red', 10, (0, 0, 1))
    for i in range(9): a = -1.25 + 2.5 * i / 8; x, z = .75 + 1.2 * math.cos(a), .82 * math.sin(a); cone((x, .02, z), (0, -1, 0), .5, .16, 'white', 4); cone((x - .25, -.85, z * .85), (0, 1, 0), .42, .14, 'white', 4)
    plate([(-.7, .9, 0), (-1.5, 2.5, 0), (-.7, 2.2, 0), (.6, 1.1, 0)], 'grey', .2); [plate([(-1.4, .1, 0), (-2.9, s * 1.5 + .2, 0), (-2.1, .1, 0)], 'grey', .2) for s in (-1, 1)]
    for s in (-1, 1): plate([(.2, -.3, s * 1.0), (-1.2, -.8, s * 2.3), (-.7, -.35, s * 1.0)], 'grey', .16); ball((1.25, .72, s * .82), .15, 'black', 8)
def m_shark():
    flash('fire0', 'redg', .8, n=4)
    for s in (-1, 1):   # rahang atas & bawah
        for i in range(9): a = -1.3 + 2.6 * i / 8; c = MZ + V((1.0 + 2.1 * math.cos(a), s * 2.9 - s * .9 * (1 - math.cos(a)), 2.7 * math.sin(a))); cone(c, (.45, -s, 0), 1.75, .46, 'feather', 5)
        P = [MZ + V((.8 + 2.1 * math.cos(a), s * 3.05 - s * .9 * (1 - math.cos(a)), 2.7 * math.sin(a))) for a in [-1.45 + 2.9 * i / 16 for i in range(17)]]; loft(P, [(.3, .3)] * 17, 'redg', 6, (0, 1, 0))
    for i in range(10): a = 2 * pi * i / 10; puff(MZ + V((.1, 0, 0)) + rot(a) * 2.1, R.uniform(.4, .7), 'mist')
def t_shark():
    for i in range(7): t = .22 + .63 * i / 6; h = .7 + 1.5 * t; p = path(t); d = tang(t); u = V((-d.y, d.x, 0)); plate([p + u * .3 - d * .5 * h, p + u * h * 1.15 - d * .85 * h, p + u * h * .95 - d * .3 * h, p + u * .3 + d * .75 * h], 'steel' if i % 2 else 'grey', .14)
    for s in (-1, 1): n = 22; ribbon([path(.98 - .86 * i / n) + V((0, -.35, s * (.7 + 1.9 * (i / n) ** .8))) for i in range(n + 1)], [.75 * (1 - i / n) ** .6 + .05 for i in range(n + 1)], 'foam', V((0, 1, 0)))
    for _ in range(40): t = R.uniform(.12, .92); bits(path(t) + V((0, -.4, R.choice((-1, 1)) * (.7 + 2 * (1 - t)))), (.2, .25, .2), 1, 'foam', (.08, .2))
# ---------- SEA EAGLE: kepak. Sepasang sayap bulu membuka, dua garis ujung sayap, bulu rontok
def b_eagle():
    core('dark'); lathe((.85, .1, 0), (2.5, -.35, 0), [(0, .62), (.7, .5), (1.3, .26), (1.75, .03)], 'gold', 8); ball((.35, .45, 0), 1.0, 'white', 12)
    for s in (-1, 1): ball((1.05, .72, s * .62), .16, 'amber', 8); feathers((.2, .1, s * .95), (-1, .62, s * .55), 58, 3.4, 6, 'white', 'gold', .12, .66, V((-.35, -.35, s)).normalized())
    feathers((-.9, 0, 0), (-1, 0, 0), 60, 1.6, 4, 'dark', 'gold', .12, .5, (0, 1, 0))
def m_eagle():
    flash('fire0', 'goldg', .85, n=5)
    for s in (-1, 1):
        for i in range(7): k = i / 6; d = V((1.05 - 1.15 * k, .22 + 1.0 * k, s * .55)).normalized(); L = 6.4 - 2.0 * abs(k - .4); b = MZ + V((.4, .2, s * .7)); u = V((d.y, -d.x, 0)).normalized(); plate([b, b + d * L * .5 + u * .45, b + d * L * .86 + u * .33, b + d * L, b + d * L * .8 - u * .22, b + d * L * .4 - u * .2], 'feather' if i % 3 else 'goldg', .1)
def t_eagle():
    for s in (-1, 1): n = 24; ribbon([path(.97 - .85 * i / n) + V((0, .1 + .2 * math.sin(i * .5), s * (2.5 - .5 * i / n))) for i in range(n + 1)], [.42 * (1 - i / n) + .04 for i in range(n + 1)], 'goldg', V((0, 1, 0)))
    n = 16; ribbon([path(.95 - .6 * i / n) for i in range(n + 1)], [.8 * (1 - i / n) + .03 for i in range(n + 1)], 'feather', V((0, 1, 0)))
    for i in range(13): t = .14 + .74 * i / 12; p = around(t, i * 2.4, R.uniform(.5, 2.0)); d = V((R.uniform(.5, 1), R.uniform(-.7, .5), R.uniform(-.4, .4))).normalized(); u = V((-d.y, d.x, 0)).normalized(); L = R.uniform(.9, 1.5); plate([p, p + d * L * .5 + u * .22, p + d * L, p + d * L * .5 - u * .2], 'feather' if i % 3 else 'goldg', .07)
# ---------- LIONHEART: auman. Surai api berlapis, cincin auman, lidah merah-emas
def b_lion():
    core('red', 1.1)
    for r, L, n, x, m in ((.95, 1.7, 12, .15, 'gold'), (.75, 1.35, 10, -.45, 'red'), (.8, 1.0, 11, .6, 'gold')):
        for i in range(n): a = 2 * pi * (i + (x > .3) * .5) / n; cone(V((x, 0, 0)) + rot(a) * r, rot(a) - V((.85, 0, 0)), L * (1 + .18 * (i % 2)), .3, m, 5)
    lathe((.3, 0, 0), (1.5, 0, 0), [(0, 1.02), (.6, .98), (1.0, .72), (1.2, .3)], 'gold', 10)   # wajah: moncong, hidung, mata, alis, rahang menganga
    beam((1.1, -.02, 0), (2.15, -.12, 0), .82, .5, 'gold'); beam((1.95, .12, 0), (2.25, .08, 0), .46, .26, 'dark'); beam((1.0, -.62, 0), (1.85, -.82, 0), .7, .24, 'gold'); beam((1.05, -.42, 0), (1.75, -.5, 0), .6, .2, 'red')
    for z in (-1, 1): ball((1.32, .38, z * .5), .17, 'amber', 8); beam((1.1, .68, z * .75), (1.52, .52, z * .28), .22, .16, 'red'); cone((1.95, -.32, z * .3), (0, -1, 0), .38, .1, 'white', 4); ball((.55, .95, z * .75), .3, 'gold', 8)
def m_lion():
    flash(s=.8, n=0)
    for r, L, n, x, m, f in ((1.2, 3.1, 17, .4, 'redg', .45), (.9, 2.6, 15, 1.0, 'goldg', .85), (.5, 2.4, 11, 1.5, 'fire0', 1.5)):
        for i in range(n): a = 2 * pi * i / n + x; flame(MZ + V((x, 0, 0)) + rot(a) * r, rot(a) + V((f, 0, 0)), L * R.uniform(.78, 1.2), .36, m)
    for x, r in ((4.4, 1.5), (5.5, 2.1), (6.6, 2.7)): hoop(MZ + V((x, 0, 0)), r, .2, .16, 'goldg', 0, 26)
def t_lion():
    for k in range(3):   # tiga panji api bergerigi
        n = 26; a = 2 * pi * k / 3; ribbon([around(.96 - .78 * i / n, a + .07 * i, .45 + .35 * math.sin(i * .45 + k)) for i in range(n + 1)], [max(.05, (1 - i / n) * (1.25 if i % 3 == 0 else .8)) for i in range(n + 1)], ('redg', 'goldg', 'fire1')[k], [around(.96 - .78 * i / n, a + .07 * i, 1) - path(.96 - .78 * i / n) for i in range(n + 1)])
    for i in range(13): t = .3 + .6 * i / 12; q = around(t, i * 2.5, .7); flame(q, (q - path(t)) - tang(t) * 1.8, .7 + 1.3 * t, .2, 'goldg' if i % 2 else 'redg')
    bits(path(.5), (4.5, .8, .8), 26, 'goldg', (.07, .16))
# ---------- LANTERN MAIDEN: cahaya. Kelopak hangat, untaian lentera kecil yang melayang naik
def b_lantern():
    cyl((-.95, 0, 0), (.95, 0, 0), .92, 'amber', 6)
    for x in (-1.1, .85): cyl((x, 0, 0), (x + .25, 0, 0), 1.22, 'gold', 6)
    for i in range(6): a = 2 * pi * i / 6 + pi / 6 * 0; beam(V((-1, 0, 0)) + rot(a) * 1.05, V((1, 0, 0)) + rot(a) * 1.05, .17, .17, 'gold')
    lathe((1.1, 0, 0), (2.2, 0, 0), [(0, 1.05), (.55, .5), (1.1, .06)], 'navy', 6); lathe((-1.1, 0, 0), (-1.7, 0, 0), [(0, .9), (.6, .3)], 'navy', 6); hoop((-2.0, 0, 0), .4, .14, .16, 'gold', 2, 12)
def tiny(c, k):
    c = V(c); lathe(c - V((0, .36 * k, 0)), c + V((0, .36 * k, 0)), [(0, .2 * k), (.72 * k, .32 * k)], 'amber', 6); cyl(c + V((0, -.46 * k, 0)), c + V((0, -.34 * k, 0)), .27 * k, 'gold', 6)
    cone(c + V((0, .36 * k, 0)), (0, 1, 0), .42 * k, .48 * k, 'gold', 6); hoop(c + V((0, .9 * k, 0)), .13 * k, .06 * k, .06 * k, 'gold', 2, 8)
def m_lantern():
    flash('warm2', 'amber', .75, n=0)
    for i in range(8): a = 2 * pi * i / 8; d = rot(a) + V((.75, 0, 0)); flame(MZ + V((.5, 0, 0)) + rot(a) * .6, d, 3.9, .95, 'warm', V((1.0, 0, 0)), 8); flame(MZ + V((.6, 0, 0)) + rot(a) * .5, d, 2.7, .36, 'warm2', V((.6, 0, 0)))
    hoop(MZ + V((2.3, 0, 0)), 3.4, .12, .12, 'amber', 0, 30); bits(MZ, (1.8, 1.7, 1.7), 34, 'warm2', (.08, .18), (3, .9, 0))
def t_lantern():
    loft([path(.12 + .84 * i / 14) for i in range(15)], [(.1 + .062 * i, .1 + .062 * i) for i in range(15)], 'warm', 10, (0, 0, 1)); loft([path(.3 + .66 * i / 10) for i in range(11)], [(.04 + .032 * i, .04 + .032 * i) for i in range(11)], 'warm2', 8, (0, 0, 1))
    for i in range(6): t = .16 + .66 * i / 5; tiny(path(t) + V((0, 1.5 + 1.9 * (1 - t), (-1) ** i * .9)), .75 + .6 * t)
    for _ in range(46): t = R.uniform(.12, .95); bits(path(t) + V((0, abs(R.gauss(.2, 1.1)), R.gauss(0, .7))), (.1, .1, .1), 1, 'warm2', (.06, .15))
# ---------- EMBER BULL: amukan. Dua tanduk api, asap arang tebal, ekor api berlapis
def b_bull():
    core('char')
    for i in range(7): a = 2 * pi * i / 7; P = [V((x, 0, 0)) + rot(a + j) * (math.sqrt(max(0, 1.23 ** 2 - x * x))) for x, j in ((1.0, 0), (.6, .25), (.2, -.12), (-.35, .2), (-.85, -.1))]; crack(P, 'ember', .16)
    for s in (-1, 1): loft([(.1, .25, s * .95), (.1, .45, s * 1.75), (.7, .75, s * 2.25), (1.9, 1.0, s * 2.05)], [(.42, .42), (.38, .38), (.27, .27), (.03, .03)], 'horn', 8, (0, 1, 0))
def m_bull():
    for i in range(10): a = 2 * pi * i / 10; puff(MZ + V((R.uniform(-.2, 1.6), 0, 0)) + rot(a) * R.uniform(2.0, 2.7), R.uniform(.9, 1.4), 'smoke2')
    for L, w, m, x in ((6.8, 1.75, 'fire2', 0), (6.0, 1.25, 'fire1', .3), (5.0, .72, 'fire0', .7)): flame(MZ + V((x, 0, 0)), (1, 0, 0), L, w, m, n=8)
    for s in (-1, 1):   # tanduk api
        for w, m, o in ((.85, 'fire2', 0), (.55, 'fire1', .1)): loft([MZ + V(q) + V((o, 0, 0)) for q in ((.8, .4, s * .8), (1.3, 1.0, s * 2.6), (2.8, 2.0, s * 3.7), (5.2, 3.1, s * 3.3))], [(w, w), (w * .95, w * .95), (w * .65, w * .65), (.03, .03)], m, 8, (0, 1, 0))
    bits(MZ, (1.9, 1.8, 1.8), 40, 'fire1', (.08, .2), (4, .6, 0))
def t_bull():
    for i in range(13): t = .1 + .62 * i / 12; puff(around(t, R.uniform(0, 6), .5) + V((0, .9 * (1 - t), 0)), .45 + .75 * t, 'smoke2')
    d = -tang(.95)
    for L, w, m, n in ((9.5, .8, 'fire2', 7), (7.0, .6, 'fire1', 6), (4.6, .42, 'fire0', 5)):
        for i in range(n): a = 2 * pi * i / n + L; q = rot(a) * w * .95; flame(path(.965) + q, d + rot(a) * R.uniform(.02, .13), L * R.uniform(.7, 1.05), w, m, V((0, .6, 0)))
    for _ in range(38): t = R.uniform(.1, .9); bits(path(t) - V((0, abs(R.gauss(.3, .9)), R.gauss(0, .8))), (.1, .1, .1), 1, 'fire1', (.07, .17))
# ---------- STORMCALLER: petir. Kilat bercabang, awan badai kecil, tiga kilat memilin inti
def b_storm():
    ball((0, 0, 0), .95, 'glow', 14)
    for k in range(3): a = 2 * pi * k / 3 + pi / 2 * 0; e = rot(a); loft([V((-1.3, 0, 0)) + e * .25, V((-.9, 0, 0)) + e * 1.15, V((.2, 0, 0)) + e * 1.5, V((1.3, 0, 0)) + e * 1.05, V((2.1, 0, 0)) + e * .3], [(.22, .22), (.28, .28), (.24, .24), (.17, .17), (.02, .02)], 'copper', 6, e.cross(V((1, 0, 0))))
    cyl((-1.55, 0, 0), (-1.05, 0, 0), .5, 'copper', 10); hoop((0, 0, 0), 1.28, .16, .2, 'deep', 0, 20)
    for i in range(5): a = 1.3 * i; bolt(rot(a) * .9, V((R.uniform(-.7, .9), 0, 0)) + rot(a + .7) * 2.1, 'arc', .11, 4, .25)
def m_storm():
    for i in range(9): a = 2 * pi * i / 9; puff(MZ + V((R.uniform(-.3, .8), 0, 0)) + rot(a) * R.uniform(1.8, 2.3), R.uniform(.7, 1.1), 'cloud')
    ball(MZ + V((.9, 0, 0)), 1.25, 'arc', 12); puff(MZ + V((1.0, 0, 0)), 1.9, 'arc2')
    for i in range(8):
        a = 2 * pi * i / 8 + .25; d = (rot(a) + V((R.uniform(.7, 1.5), 0, 0))).normalized(); P = bolt(MZ + V((1, 0, 0)) + d * .9, MZ + V((1, 0, 0)) + d * R.uniform(4.6, 6.2), 'arc', .32, 7, .6)
        for j in (3, 5): bolt(P[j], P[j] + (d + rot(a + R.choice((-1, 1)) * 1.2) * .9).normalized() * 1.8, 'arc', .17, 4, .3)
    for x, r in ((2.6, 1.9), (3.7, 2.6)): hoop(MZ + V((x, 0, 0)), r, .13, .13, 'glow', 0, 26)
def t_storm():
    loft([path(.1 + .87 * i / 14) for i in range(15)], [(.08 + .065 * i, .08 + .065 * i) for i in range(15)], 'arc2', 10, (0, 0, 1))
    for k in range(3):
        n = 26; P = [around(.1 + .86 * i / n, 2 * pi * k / 3 + i * .42 + R.uniform(-.5, .5), (.35 + 1.0 * i / n) * R.uniform(.55, 1.25)) for i in range(n + 1)]
        for i in range(n): w = .07 + .17 * i / n; beam(P[i], P[i + 1], w, w, 'arc' if k else 'glow', (0, 0, 1))
        for i in range(5, n, 5): bolt(P[i], P[i] + (P[i] - path(.1 + .86 * i / n)).normalized() * 1.5 - V((.7, 0, 0)), 'arc', .1, 4, .3)
    for i in range(8): t = .1 + .4 * i / 7; puff(around(t, R.uniform(0, 6), .5), .3 + .5 * t, 'cloud')
# ---------- MOONTIDE: pasang bulan. Sabit raksasa, bayangan sabit mengecil, debu bintang
def b_moon():
    moonarc((0, 0, 0), 1.75, 'silver', 0, .55); moonarc((.06, 0, 0), 1.5, 'moon', 0, .66); ball((-.35, 0, 0), .62, 'lilac2', 12)
    [star((-.35, 0, s * .1), 1.25, 'moon', .22, .1) for s in (0,)]; hoop((-.35, 0, 0), 1.0, .1, .1, 'silver', 1, 20)
def m_moon():
    for i in range(7): a = 2 * pi * i / 7; puff(MZ + V((-.1, 0, 0)) + rot(a) * 1.7, R.uniform(.5, .85), 'night')
    ball(MZ + V((.7, 0, 0)), 1.0, 'lilac2', 12)
    for r, x, m, t in ((3.9, 1.2, 'lilac', .35), (3.2, 1.4, 'moon', .3), (2.3, 1.2, 'lilac2', .25)): moonarc(MZ + V((x, 0, 0)), r, m, 0, t)
    for i in range(9): a = 2 * pi * i / 9; flame(MZ + V((.8, 0, 0)), V((1.0, 0, 0)) + rot(a) * .9, R.uniform(2.6, 3.8), .2, 'lilac2')
    for _ in range(18): star(MZ + V((R.gauss(3.4, 1.9), R.gauss(0, 2.1), R.gauss(0, 1.8))), R.uniform(.22, .62), 'lilac2', .25, .07)
def t_moon():
    loft([path(.1 + .86 * i / 14) for i in range(15)], [(.06 + .055 * i, .06 + .055 * i) for i in range(15)], 'lilac', 10, (0, 0, 1))
    for i in range(6): t = .24 + .60 * i / 5; d = tang(t); moonarc(path(t), .55 + 1.25 * t, 'moon' if i % 2 else 'lilac2', math.atan2(d.y, d.x), .16)
    for _ in range(34): t = R.uniform(.08, .95); star(around(t, R.uniform(0, 6), R.uniform(.5, 1.9)), R.uniform(.13, .4), 'lilac2', .25, .06)

want = sys.argv[sys.argv.index('--') + 2:] or SETS
studio(dict(o=(0, 0, 0)))
L = sc.view_layers[0].freestyle_settings.linesets[0]; L.linestyle.thickness = 1.3; L.linestyle.color = (.02, .018, .02); sc.view_layers[0].freestyle_settings.crease_angle = math.radians(115)
nofx = bpy.data.collections.new('NoLine'); sc.collection.children.link(nofx); L.select_by_collection = True; L.collection = nofx; L.collection_negation = 'EXCLUSIVE'
bg = sc.world.node_tree.nodes.get('Background') or sc.world.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value = (.55, .66, .82, 1)
SUNS = [bpy.data.lights['s']]
for n, e, r, c in (('fill', .8, (-1.2, -.9, 0), (.8, .9, 1)), ('rim', 1.1, (.9, .3, 0), (1, .85, .7))): q = bpy.data.lights.new(n, 'SUN'); q.energy = e; q.color = c; o = bpy.data.objects.new(n, q); o.rotation_euler = r; sc.collection.objects.link(o); SUNS.append(q)
sc.eevee.taa_render_samples = 48; g = globals(); D = tang(.99); TILT = Matrix.Translation(END) @ Matrix.Rotation(math.atan2(D.y, D.x), 4, 'Z')
def both(name, *a):   # gambar biasa + gambar pancaran saja (lampu mati) untuk aura di lembar
    for s, e in zip(SUNS, (2.3, .8, 1.1)): s.energy = e
    bg.inputs[1].default_value = .55; sc.render.use_freestyle = True; shot(name, *a)
    for s in SUNS: s.energy = 0
    bg.inputs[1].default_value = 0; sc.render.use_freestyle = False; shot(name + '_g', *a)
for k in want:
    R.seed(k); grp('c_' + k); place(Matrix.Scale(1.25, 4), g['can_' + k]); grp('p_' + k); place(TILT, g['b_' + k]); grp('i_' + k); g['b_' + k]()
    grp('x_' + k); g['m_' + k](); g['t_' + k](); [nofx.objects.unlink(o) for o in list(nofx.objects)]; [nofx.objects.link(o) for o in GROUPS['x_' + k].objects]
    nofx.hide_render = False; both('v_' + k, ['c_' + k, 'p_' + k, 'x_' + k], (31, 14, 43), (14.6, 3.9, 0), (1640, 660), None, 54)
    nofx.hide_render = True; both('b_' + k, ['i_' + k], (13, 6.5, 14), (0, .15, 0), (560, 560), 6.6)
