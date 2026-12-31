# Sketsa 10 set komponen kapal (Sail, Cannon, Helm, Figurehead). Lembar: ship_sets_sheet.py, tekstur layar: ship_sets_flags.py
#   blender --background --python ship_sets_sketch.py -- <folder render> <nama tampak ...>   (tekstur layar: ../textures_ship_sets). Lembar sudut: a_<slot>_<set>, ship_sets_angles.py
# Aturan (user 2026-12-31): bentuk dasar tiap slot SAMA; yang naik adalah warna, lambang, hiasan, lalu aura. Acuan: Ref_Ship_Cosmetics.
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
exec(open(f'{HERE}/starter_ship_sketch.py', encoding='utf8').read().split("grp('hull'); hull()")[0])
import sketch_kit
from mathutils import Matrix
BASE = sketch_kit.B; FLAGS = os.path.join(HERE, '..', 'textures_ship_sets')
COL.update(wood2=(.50, .28, .12), copper=(.72, .28, .12), horn=(.78, .68, .48), black=(.012, .012, .016), white=(.82, .80, .74), navy=(.045, .10, .24), blue=(.06, .22, .46), green=(.07, .20, .09), jade=(.20, .38, .16),
           bronze=(.42, .23, .08), steel=(.36, .42, .48), grey=(.17, .23, .28), belly=(.66, .68, .66), red=(.42, .025, .03), gold=(.80, .46, .08), dark=(.03, .028, .032), char=(.055, .045, .045), teal=(.03, .20, .21), deep=(.02, .07, .10),
           violet=(.17, .07, .38), silver=(.56, .54, .68), skin=(.76, .52, .36), hair=(.38, .13, .04), robe=(.10, .22, .36), brown=(.30, .14, .06), amber=(1, .55, .12), ember=(1, .20, .015), glow=(.12, .93, .78), moon=(.62, .38, 1))
GLOW = ('amber', 'ember', 'glow', 'moon'); SHINY = ('steel', 'iron', 'brass', 'gold', 'bronze', 'copper', 'silver')
def newmat(n):   # bahan berpencahayaan halus; bahan menyala = warna rata supaya lembar bisa menambah aura
    if n in MATS: return MATS[n]
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; tex = n.startswith('flag_')
    if n in GLOW:
        nt.nodes.clear(); e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*COL[n], 1); o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0])
    elif tex:
        i = nt.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(os.path.join(FLAGS, n[5:] + '.png')); nt.links.new(i.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .9
        nt.links.new(i.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .45 if n[5:] in ('lantern', 'bull', 'storm', 'moon') else .12
    else:
        b.inputs['Base Color'].default_value = (*COL[n], 1); b.inputs['Roughness'].default_value = .34 if n in SHINY else .75; b.inputs['Metallic'].default_value = .25 if n in SHINY else 0
    MATS[n] = m; return m
sketch_kit.mat = newmat; mat = newmat
def mark(o): pass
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

# ---------- SAIL: potongan sama untuk semua set; hanya kain, tepi bawah, dan ujung tiang yang berganti
def flag(name, hem=None, tip='trim', yard='trim', top=None):
    cyl((-8.6, 25, -.9), (8.6, 25, -.9), .42, yard, 10); nx, ny = 48, 18; vs = []; uv = []
    for s in (-1, 1): lathe((s * 8.3, 25, -.9), (s * 9.5, 25, -.9), [(0, .52), (.25, .6), (.5, .5), (.8, .62), (1.2, .12)], tip, 10); cyl((s * 8.3, 25, -.9), (0, 27.2, 0), .09, 'rope', 5); cyl((s * 5.4, 24.55, -.9), (s * 5.7, 25.45, -.9), .5, tip, 10)
    for s in (-1, 1): cyl((s * 2.4, 25, -.9), (s * 2.7, 25, -.9), .52, tip, 10)
    if top: plate([(0, 30.4, .2), (0, 28.6, .2), (0, 29.1, 2.6), (0, 28.7, 5.2), (0, 29.5, 3.9), (0, 30.1, 5.4)], top, .14); cyl((0, 27, 0), (0, 30.8, 0), .17, 'trim', 6); ball((0, 30.9, 0), .3, tip, 8)
    for j in range(ny + 1):
        v = j / ny; w = 7.8 + .7 * v
        for i in range(nx + 1):
            q = i / nx; u = 2 * q - 1; cut = hem[round(q * (len(hem) - 1))] if hem else 0; vv = v * (1 - cut * v ** 3); belly = 2.2 * (1 - u * u) * math.sin(math.pi * min(vv * .8 + .08, 1)) + .12 * abs(math.sin(math.pi * q * 6))
            vs.append((u * w, 24.7 - 13.2 * vv + 1.0 * (1 - u * u) * vv ** 3, -1.1 - belly)); uv.append((1 - q, 1 - vv))
    fs = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
    me = bpy.data.meshes.new('flag'); me.from_pydata([sketch_kit.B(p) for p in vs], [], fs); L = me.uv_layers.new()
    for l in me.loops: L.data[l.index].uv = uv[l.vertex_index]
    me.materials.append(newmat('flag_' + name)); o = bpy.data.objects.new('flag', me); sketch_kit.GROUP.objects.link(o)
    for p in me.polygons: p.use_smooth = True
def jag(seed, amp, n=49, step=4):   # tepi sobek: gigi tajam tak beraturan
    import random; r = random.Random(seed); k = [r.random() ** 1.5 * amp if i % 2 else r.random() * amp * .15 for i in range(n // step + 2)]; return [k[i // step] + (k[i // step + 1] - k[i // step]) * (i % step) / step for i in range(n)]
def sail_starter(): at((0, 0, -MAST)); mainsail(); at()
def sail_marlin(): flag('marlin', None, 'steel', top='white')
def sail_turtle(): flag('turtle', None, 'bronze', top='green')
def sail_ram(): flag('ram', None, 'brass', top='brown')
def sail_shark(): flag('shark', jag(4, .17), 'steel', top='red')
def sail_eagle(): flag('eagle', [(.10 if (i // 4) % 2 else 0) for i in range(49)], 'gold', top='white')
def sail_lion(): flag('lion', None, 'gold', 'red', 'gold')
def sail_lantern():
    flag('lantern', None, 'gold', 'navy', 'gold')
    for s in (-1, 1): lamp((s * 7.6, 23.2, -2.0), 1.0)
def sail_bull(): flag('bull', jag(11, .26, step=3), 'char', 'dark', 'red'); [cone((s * 9.3, 25, -.9), (s * 1.0, .2, 0), 1.0, .42, 'ember') for s in (-1, 1)]
def sail_storm():
    flag('storm', jag(5, .20, step=6), 'copper', 'deep', 'teal'); [ball((s * 9.6, 25, -.9), .5, 'glow') for s in (-1, 1)]
def sail_moon(): flag('moon', [.12 * abs(math.sin(math.pi * i / 8)) for i in range(49)], 'silver', 'violet', 'violet'); [crescent((s * 9.9, 25.1, -.9), .75, 'moon', 2) for s in (-1, 1)]
def cone(p, d, L, r, m, n=8): p, d = V(p), V(d).normalized(); lathe(p, p + d * L, [(0, r), (L * .55, r * .62), (L, .02)], m, n)
def lamp(c, k=1.):
    c = V(c); q = lambda y: c + V((0, y * k, 0)); cyl(q(.75), q(1.2), .62 * k, 'gold', 6, .14 * k); cyl(q(-.55), q(.75), .44 * k, 'amber', 6); cyl(q(-.8), q(-.52), .62 * k, 'gold', 6); hoop(q(1.35), .2 * k, .08 * k, .1 * k, 'gold', 2, 8)
    for a in range(3): t = math.radians(120 * a + 30); e = V((math.cos(t), 0, math.sin(t))) * .5 * k; beam(q(-.55) + e, q(.78) + e, .11 * k, .11 * k, 'gold')
def crescent(c, r, m, ax=0, t=.24, rot=.5):   # sabit tegak lurus sumbu ax
    c = V(c); O = [(r * math.cos(a), r * math.sin(a)) for a in [rot + math.radians(40 + 280 * i / 18) for i in range(19)]]; I = [(.24 * r * math.cos(rot) + .80 * r * math.cos(a), .24 * r * math.sin(rot) + .80 * r * math.sin(a)) for a in [rot + math.radians(52 + 256 * i / 18) for i in range(19)]]
    pt = lambda a, b: c + (V((0, b, a)) if ax == 0 else V((a, b, 0))); vs = [pt(*p) for p in O] + [pt(*p) for p in I]; mesh(vs, [(i, i + 1, 19 + i + 1, 19 + i) for i in range(18)], m, False, t)

# ---------- CANNON: laras & kereta sama untuk semua set. Titik asal = tengah kereta di geladak, laras ke +x
CHEEK = [(-2.0, .62), (-2.0, 1.15), (-1.35, 1.15), (-1.35, 1.6), (-.65, 1.6), (-.65, 2.05), (.2, 2.05), (.45, 2.3), (1.25, 2.3), (1.5, 1.9), (1.6, .62)]
GUNP = [(0, .14), (.12, .3), (.32, .2), (.42, .62), (.5, .84), (.85, .84), (.9, .72), (2.2, .64), (4.6, .52), (4.7, .60), (5.0, .72), (5.3, .72)]
def rad(x): return .72 - (x - .9) * .054   # jari-jari laras di x (dari pangkal)
BX, BY = -2.25, 2.35
def body(barrel='iron', band='iron', wood='hull', trim='trim', hub='iron', mouth='black'):
    for s in (-1, 1):
        plate([(x, y, s * .95) for x, y in CHEEK], wood, .42); plate([(x * .93 - .02, .74 + (y - .62) * .78, s * 1.19) for x, y in CHEEK], trim, .1)
        for x, r in ((-1.45, .5), (1.05, .56)): cyl((x, r, s * 1.1), (x, r, s * 1.55), r, trim, 14); cyl((x, r, s * 1.55), (x, r, s * 1.66), r * .5, hub, 10)
        cyl((.8, 2.32, s * .7), (.8, 2.32, s * 1.28), .3, hub, 10); beam((.35, 2.6, s * .98), (1.25, 2.6, s * .98), .5, .16, hub)
    beam((-1.7, .85, 0), (1.3, .85, 0), 1.6, .35, wood); beam((-1.3, 1.45, 0), (-.5, 1.6, 0), 1.0, .4, trim)
    lathe((BX, BY, 0), (BX + 5.3, BY, 0), GUNP, barrel, 20); cyl((BX + 5.2, BY, 0), (BX + 5.33, BY, 0), .46, mouth, 16)
    for x, w in ((.95, .22), (2.3, .26), (3.6, .2)): cyl((BX + x, BY, 0), (BX + x + w, BY, 0), rad(x) + .09, band, 20)
    cyl((BX + 4.95, BY, 0), (BX + 5.31, BY, 0), .78, band, 20); cyl((BX + 5.3, BY, 0), (BX + 5.34, BY, 0), .5, mouth, 16)
def can_starter(): body()
def can_marlin():
    body('blue', 'steel', 'white', 'navy', 'steel'); plate([(BX + 1.3, BY + .5, 0), (BX + 1.1, BY + 1.75, 0), (BX + 1.8, BY + 1.45, 0), (BX + 2.5, BY + 1.15, 0), (BX + 3.3, BY + .55, 0)], 'steel', .16)
    for s in (-1, 1): plate([(-1.7, .95, s * 1.32), (-.9, 1.5, s * 1.32), (-.2, 1.1, s * 1.32), (.5, 1.75, s * 1.32), (1.3, 1.2, s * 1.32), (1.3, .85, s * 1.32), (-1.7, .8, s * 1.32)], 'blue', .16)
def can_turtle():
    body('bronze', 'iron', 'green', 'trim', 'bronze')
    for x in (1.35, 2.85):   # sisik tempurung
        for a in (-60, 0, 60): t = math.radians(a); n = V((0, math.cos(t), math.sin(t))); u = V((0, -math.sin(t), math.cos(t))); c = V((BX + x + .3, BY, 0)) + n * (rad(x) + .06); plate([c + V((.42 * math.cos(math.pi * i / 3), 0, 0)) + u * .36 * math.sin(math.pi * i / 3) for i in range(6)], 'jade', .22)
    for s in (-1, 1): [beam((x, .7, s * 1.24), (x, y, s * 1.24), .4, .14, 'bronze', (1, 0, 0)) for x, y in ((-1.8, 1.1), (1.4, 2.0))]
def spiral(c, r, w, m, s=1, turns=1.5, ax=2, rise=.35, start=100):   # tanduk domba beruas
    c = V(c); n = 22; P = []; R = []
    for i in range(n): k = i / (n - 1); t = math.radians(start - 360 * turns * k); q = r * (1 - .72 * k); a, b = q * math.cos(t), q * math.sin(t); P.append(c + (V((a, b, s * rise * k)) if ax == 2 else V((s * rise * k, b, a)))); z = w * (1 - .75 * k) * (1.0 if i % 2 else .84); R.append((z, z))
    loft(P, R, m, 8, (0, 0, 1) if ax == 2 else (1, 0, 0))
def can_ram():
    body('iron', 'brass', 'brown', 'wood2', 'brass')
    for s in (-1, 1): spiral((-.2, 1.72, s * 1.42), .82, .34, 'horn', s, 1.45)
    cone((BX + .1, BY, 0), (-1, 0, 0), .5, .34, 'brass')
def can_shark():
    body('grey', 'steel', 'deep', 'grey', 'steel', 'red'); plate([(BX + 1.2, BY + .5, 0), (BX + .7, BY + 1.7, 0), (BX + 1.5, BY + 1.45, 0), (BX + 2.5, BY + .55, 0)], 'grey', .2)
    for i in range(10): t = math.pi * i / 5; e = V((0, math.cos(t), math.sin(t))); cone(V((BX + 5.2, BY, 0)) + e * .66, V((1, 0, 0)) - e * .35, .62, .17, 'white', 5)
    for s in (-1, 1): plate([(-1.4, 1.5, s * 1.25), (-.4, 1.6, s * 1.25), (-1.9, .9, s * 2.1)], 'grey', .16); [beam((BX + 3.0 + i * .2, BY + .28, s * (rad(3) - .02)), (BX + 2.9 + i * .2, BY - .3, s * (rad(3) - .02)), .07, .1, 'black') for i in range(3)]
def feathers(base, d, spread, L, n, m, tip, t=.12, w=.4, nrm=(0, 0, 1)):   # deret bulu dari pangkal
    d = V(d).normalized(); nr = V(nrm)
    for i in range(n):
        k = i / max(1, n - 1); q = Matrix.Rotation(math.radians(spread * (k - .5)), 3, nr) @ d; b = V(base) + nr * .05 * i; u = nr.cross(q).normalized(); l = L * (1 - .45 * k); P = [b - u * w * .3, b + q * l * .55 - u * w * .5, b + q * l * .86 - u * w * .3, b + q * l, b + q * l * .86 + u * w * .3, b + q * l * .55 + u * w * .5, b + u * w * .3]; plate(P, m, t); plate([b + q * l * .74 - u * w * .44 + nr * .02, b + q * l * .86 - u * w * .32 + nr * .02, b + q * l * 1.02 + nr * .02, b + q * l * .86 + u * w * .32 + nr * .02, b + q * l * .74 + u * w * .44 + nr * .02], tip, t + .03)
def can_eagle():
    body('dark', 'gold', 'white', 'dark', 'gold')
    for s in (-1, 1): feathers((1.3, 1.85, s * 1.36), (-1, .30, 0), 58 * 1, 3.0, 5, 'white', 'gold', .1, .62, (0, 0, s))
    lathe((BX + 4.4, BY + .55, 0), (BX + 5.75, BY + .45, 0), [(0, .3), (.7, .36), (1.35, .05)], 'gold', 6)
def can_lion():
    body('gold', 'red', 'red', 'gold', 'gold')
    for r, L, n, x in ((.70, .75, 12, 4.75), (.66, .60, 12, 4.35)):
        for i in range(n): t = 2 * math.pi * (i + (x < 4.5) * .5) / n; e = V((0, math.cos(t), math.sin(t))); cone(V((BX + x, BY, 0)) + e * r, e - V((.75, 0, 0)), L, .24, 'gold', 5)
    for s in (-1, 1): cyl((-.35, 1.35, s * 1.2), (-.35, 1.35, s * 1.38), .48, 'red', 12); [cone((-.35 + .42 * math.cos(math.pi * i / 4), 1.35 + .42 * math.sin(math.pi * i / 4), s * 1.32), (math.cos(math.pi * i / 4), math.sin(math.pi * i / 4), 0), .34, .13, 'gold', 5) for i in range(8)]
def can_lantern():
    body('navy', 'gold', 'robe', 'navy', 'gold', 'amber')
    for i in range(6): t = math.pi * i / 3; e = V((0, math.cos(t), math.sin(t))); beam(V((BX + 1.35, BY, 0)) + e * .70, V((BX + 2.15, BY, 0)) + e * .67, .28, .12, 'amber', e)
    for s in (-1, 1): beam((-1.6, 1.6, s * 1.2), (-1.6, 2.6, s * 1.35), .14, .14, 'gold'); beam((-1.6, 2.6, s * 1.35), (-1.6, 2.6, s * 1.75), .12, .12, 'gold'); lamp((-1.6, 1.85, s * 1.75), .5)
def crack(P, m='ember', w=.1):
    for a, b in zip(P, P[1:]): beam(a, b, w, w, m, (0, 0, 1))
def on(x, a, o=.02): t = math.radians(a); return V((BX + x, BY + math.cos(t) * (rad(x) + o), math.sin(t) * (rad(x) + o)))   # titik di kulit laras
def can_bull():
    body('char', 'dark', 'dark', 'char', 'ember', 'ember')
    for a0 in (-70, 15, 95): crack([on(1.25, a0), on(1.7, a0 + 22), on(2.0, a0 + 4), on(2.6, a0 + 26), on(3.0, a0 + 8), on(3.5, a0 + 20)], w=.12); crack([on(2.0, a0 + 4), on(2.2, a0 - 18)], w=.09)
    for s in (-1, 1): loft([(BX + 4.7, BY + .15, s * .6), (BX + 4.6, BY + .35, s * 1.25), (BX + 5.1, BY + .75, s * 1.65), (BX + 5.8, BY + 1.15, s * 1.5)], [(.3, .3), (.27, .27), (.19, .19), (.03, .03)], 'horn', 8, (0, 1, 0)); crack([(-1.7, .95, s * 1.27), (-1.0, 1.3, s * 1.27), (-.4, 1.0, s * 1.27), (.2, 1.6, s * 1.27), (.9, 1.3, s * 1.27)], w=.12)
def can_storm():
    body('deep', 'copper', 'teal', 'deep', 'copper', 'glow')
    for i in range(5): hoop((BX + 2.75 + i * .17, BY, 0), .66, .12, .11, 'glow' if i % 2 else 'copper', 0, 18)
    ball((BX + .1, BY, 0), .5, 'glow'); hoop((BX + .1, BY, 0), .56, .14, .16, 'copper', 2, 14)
    for s in (-1, 1): crack([(-1.7, 1.0, s * 1.28), (-.9, 1.4, s * 1.28), (-1.0, 1.0, s * 1.28), (.1, 1.75, s * 1.28), (0, 1.2, s * 1.28), (1.3, 1.9, s * 1.28)], 'glow', .12)
    for a in (0, 120, 240): t = math.radians(a); e = V((0, math.cos(t), math.sin(t))); c = V((BX + 5.0, BY, 0)); loft([c + e * .72, c + e * 1.05 + V((.5, 0, 0)), c + e * .62 + V((1.15, 0, 0))], [(.16, .16), (.13, .13), (.03, .03)], 'copper', 6, (0, -math.sin(t), math.cos(t)))
def can_moon():
    body('silver', 'violet', 'violet', 'silver', 'moon', 'moon'); crescent((BX + 1.5, BY + 1.15, 0), .72, 'moon', 0, .2) if False else None
    c = V((BX + 5.15, BY, 0)); n = 18; O = [c + V((0, 1.18 * math.cos(math.radians(-140 + 280 * i / n)) , 1.18 * math.sin(math.radians(-140 + 280 * i / n)))) for i in range(n + 1)]; I = [c + V((0, .06 + .84 * math.cos(math.radians(-140 + 280 * i / n)) - .16, .84 * math.sin(math.radians(-140 + 280 * i / n)))) for i in range(n + 1)]; mesh(O + I, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], 'silver', False, .3)
    for x, h, a in ((1.4, .9, 0), (1.9, 1.15, -18), (2.0, .8, 22), (1.2, .7, -30), (1.3, .7, 34)): t = math.radians(a); e = V((-.35, math.cos(t), math.sin(t))); cone(on(x, a, -.1), e, h, .2, 'moon', 5)
    for s in (-1, 1): [plate([(x + (r if i % 2 == 0 else r * .35) * math.sin(math.pi * i / 4), y + (r if i % 2 == 0 else r * .35) * math.cos(math.pi * i / 4), s * 1.27) for i in range(8)], 'moon', .1) for x, y, r in ((-.2, 1.35, .5), (-1.3, 1.0, .26), (.95, 1.45, .3))]

# ---------- HELM. Titik asal = lantai, juru mudi di +z
def post(h=3.1, w=.55, z=.1, m='trim'):
    for d in (-w, w): beam((d, 0, z), (d, h, z), .35, .9, m, (0, 0, 1))
    beam((-w - .5, .2, z), (w + .5, .2, z), 1.8, .4, m)
def ship_wheel(c, R=1.42, n=8, rim='hull', sp='hull', grip='hull', hub='hull', rot=.39, L=2.1, d=.34):
    c = V(c); hoop(c, R, .36, d, rim); cyl(c - V((0, 0, .3)), c + V((0, 0, .3)), .42, hub, 10)
    for i in range(n): t = 2 * math.pi * i / n + rot; e = V((math.cos(t), math.sin(t), 0)); beam(c + e * .3, c + e * (R + .1), .2, .2, sp, (0, 0, 1)); beam(c + e * (R + .1), c + e * L, .27, .27, grip, (0, 0, 1))
def wheel_starter(): at((0, -DECK, -HELM)); helm(); at()
def wheel_turtle():
    post(m='green'); C = V((0, 3.1, .95)); cyl(C - V((0, 0, 1.1)), C, .42, 'bronze', 10); ship_wheel(C, 1.5, 8, 'green', 'hull', 'green', 'bronze', L=2.25, d=.42)
    hoop(C, 1.74, .16, .56, 'bronze', 2, 20)
    for i in range(4): t = math.pi / 2 * i; e = V((math.cos(t), math.sin(t), 0)); beam(C + e * 1.2, C + e * 1.8, .75, .56, 'bronze', (0, 0, 1))
    for d in (-.55, .55): beam((d, .4, .1), (d, 1.0, .1), .5, 1.05, 'bronze', (0, 0, 1))
def wheel_ram():
    for z in (-.95, .95): beam((-.95, .2, z), (.95, .2, z), .5, .4, 'trim'); beam((0, .2, z), (0, 3.3, z), .75, .4, 'trim', (0, 0, 1))
    beam((0, .2, -1.6), (0, .2, 1.6), .9, .4, 'trim'); cyl((0, 3.1, -1.7), (0, 3.1, 1.7), .34, 'hull', 10); cyl((0, 3.1, -.6), (0, 3.1, .6), .62, 'wood2', 12)
    for i in range(4): cyl((0, 3.1, -.5 + i * .27), (0, 3.1, -.36 + i * .27), .7, 'rope', 12)
    for z in (-1.65, 1.65): ship_wheel((0, 3.1, z), 1.42, 8, 'wood2', 'hull', 'trim', 'brass')
def wheel_eagle():   # poros = mulut meriam, gagang = peluru, bidik kuningan di atas
    post(3.0, m='dark'); C = V((0, 3.1, .95)); lathe(C - V((0, 0, 1.5)), C + V((0, 0, .5)), [(0, .3), (.3, .62), (.6, .55), (1.6, .48), (1.7, .66), (2.0, .66)], 'iron', 12); cyl(C + V((0, 0, .4)), C + V((0, 0, .53)), .4, 'black', 12)
    hoop(C, 1.42, .34, .34, 'white')
    for i in range(6):
        t = math.pi * i / 3; e = V((math.cos(t), math.sin(t), 0)); beam(C + e * .6, C + e * 2.0, .22, .22, 'dark', (0, 0, 1)); ball(C + e * 2.15, .3, 'iron', 8); beam(C + e * 1.2, C + e * 1.64, .42, .44, 'gold', (0, 0, 1))
    cyl((0, 3.5, -.2), (0, 4.75, -.2), .15, 'gold', 8); hoop((0, 5.2, -.2), .45, .14, .18, 'gold', 2, 14); beam((0, 4.75, -.2), (0, 5.65, -.2), .09, .09, 'gold'); beam((-.45, 5.2, -.2), (.45, 5.2, -.2), .09, .09, 'gold')
def wheel_storm():   # bola badai di tengah tiga busur, jari-jari berbentuk kilat
    C = V((0, 3.2, .8)); cyl((0, 0, 0), (0, .4, 0), 1.2, 'teal', 6); loft([(0, .4, 0), (0, 1.4, -.35), (0, 2.6, -.5), (0, 3.2, -.2)], [(.6, .6), (.34, .4), (.34, .4), (.45, .45)], 'deep', 6); cyl((0, 3.2, -.3), (0, 3.2, .4), .3, 'copper', 8)
    ball(C, .62, 'glow'); hoop(C, .74, .16, .3, 'copper', 2, 14)
    for a in (90, 210, 330):
        hoop(C, 1.65, .34, .34, 'deep', 2, 8, a - 47, a + 47); t = math.radians(a); e = V((math.cos(t), math.sin(t), 0)); s = V((-e.y, e.x, 0))
        plate([C + e * a + s * b for a, b in ((.66, -.02), (1.22, .30), (1.16, .04), (1.60, .06), (1.04, -.32), (1.10, -.06))], 'copper', .24)
        for b in (-30, 0, 30): w = math.radians(a + b); g = V((math.cos(w), math.sin(w), 0)); beam(C + g * 1.8, C + g * 2.3, .26, .26, 'copper', (0, 0, 1))


def plat(m='trim', m2='iron'):   # alas bersama
    beam((0, .2, -.95), (0, .2, 1.15), 2.9, .4, m); [beam((s * 1.2, .43, -.95), (s * 1.2, .43, 1.15), .45, .12, m2) for s in (-1, 1)]
def rimdeco(C, R, n, fn, a0=0):
    for i in range(n): t = 2 * math.pi * i / n + a0; fn(V(C) + V((math.cos(t), math.sin(t), 0)) * R, V((math.cos(t), math.sin(t), 0)))
C0 = (0, 3.1, .95)
def star2(c, r, m, z=.1, n=4, k=.35): plate([V(c) + V(((r if i % 2 == 0 else r * k) * math.sin(math.pi * i / n), (r if i % 2 == 0 else r * k) * math.cos(math.pi * i / n), z)) for i in range(2 * n)], m, .12)
def wheel_marlin():
    post(m='navy'); ship_wheel(C0, 1.45, 8, 'white', 'navy', 'blue', 'steel', L=2.2); hoop(C0, 1.72, .14, .42, 'steel', 2, 24)
    def f(p, e): u = V((-e.y, e.x, 0)); plate([p, p + e * .55 + u * .15, p + e * .75 - u * .35, p - u * .55], 'blue', .16)
    rimdeco(C0, 1.74, 8, f, .75)
def wheel_shark():
    post(m='deep'); ship_wheel(C0, 1.5, 8, 'grey', 'deep', 'steel', 'steel', L=2.25, d=.4); rimdeco(C0, 1.4, 16, lambda p, e: cone(p + V((0, 0, .12)), -e, .5, .15, 'white', 5), .2); hoop(C0, 1.5, .2, .46, 'red', 2, 24); plate([(-.5, 3.4, -.2), (.5, 3.4, -.2), (.15, 6.0, -.35), (-.15, 5.9, -.35)], 'grey', .3) if False else None
def wheel_lion():
    post(m='red'); ship_wheel(C0, 1.42, 8, 'red', 'gold', 'red', 'gold', L=2.2); rimdeco(C0, 1.55, 16, lambda p, e: cone(p, e + V((-e.y, e.x, 0)) * .25, .55, .2, 'gold', 5), .2); hoop(C0, 1.42, .14, .42, 'gold', 2, 24)
    c = V(C0) + V((0, 0, .32)); plate([c + V(p) for p in ((0, .62, 0), (.36, .5, 0), (.46, .16, 0), (.26, -.06, 0), (.28, -.36, 0), (0, -.56, 0), (-.28, -.36, 0), (-.26, -.06, 0), (-.46, .16, 0), (-.36, .5, 0))], 'gold', .3); [plate([c + V((s * x, y, .17)) for x, y in ((.09, .10), (.33, .27), (.29, .10))], 'black', .08) for s in (-1, 1)]; [plate([c + V((s * x, y, 0)) for x, y in ((.24, .5), (.42, .78), (.52, .36))], 'gold', .26) for s in (-1, 1)]; plate([c + V(p) for p in ((-.07, .3, .17), (.07, .3, .17), (.1, -.1, .17), (-.1, -.1, .17))], 'red', .08); plate([c + V(p) for p in ((-.12, -.12, .17), (.12, -.12, .17), (0, -.27, .17))], 'red', .08)
def wheel_lantern():
    post(m='navy'); C = V(C0); hoop(C, 1.45, .36, .34, 'navy', 2, 24); hoop(C, 1.68, .13, .44, 'gold', 2, 24); hoop(C, 1.24, .1, .44, 'gold', 2, 24); cyl(C - V((0, 0, .7)), C + V((0, 0, .12)), .56, 'amber', 6); hoop(C + V((0, 0, .1)), .62, .15, .3, 'gold', 2, 6)
    for i in range(8): t = math.pi * i / 4 + .39; e = V((math.cos(t), math.sin(t), 0)); beam(C + e * .6, C + e * 1.3, .15, .2, 'gold', (0, 0, 1)); beam(C + e * 1.7, C + e * 2.25, .25, .25, 'gold', (0, 0, 1))
    for i in range(8): t = math.pi * i / 4 + .78; e = V((math.cos(t), math.sin(t), 0)); u = V((-e.y, e.x, 0)); plate([C + e * .74 - u * .12, C + e * 1.16 - u * .28, C + e * 1.16 + u * .28, C + e * .74 + u * .12], 'amber', .1)
def wheel_bull():
    post(m='dark'); C = V(C0); ship_wheel(C, 1.5, 8, 'char', 'dark', 'dark', 'ember', L=2.2, d=.42); hoop(C, 1.76, .16, .5, 'dark', 2, 24)
    for i in range(8): t = math.pi * i / 4 + .1; a = [C + V((math.cos(t + k * .13) * r, math.sin(t + k * .13) * r, .24)) for k, r in enumerate((1.34, 1.6, 1.42, 1.64))]; crack(a, w=.1)
    for s in (-1, 1): loft([C + V((s * 1.2, 1.25, 0)), C + V((s * 2.0, 1.45, 0)), C + V((s * 2.45, 2.1, .1)), C + V((s * 2.25, 2.95, .2))], [(.36, .36), (.32, .32), (.2, .2), (.03, .03)], 'horn', 8, (0, 0, 1))
def wheel_moon():
    post(m='violet'); C = V(C0); ship_wheel(C, 1.45, 8, 'violet', 'silver', 'silver', 'silver', L=2.2); hoop(C, 1.7, .13, .42, 'silver', 2, 24); crescent(C + V((0, 0, .3)), 1.05, 'moon', 2, .2, .6); star2(C + V((.3, .2, .3)), .42, 'moon')
    rimdeco(C, 2.32, 8, lambda p, e: ball(p, .19, 'moon', 8), .39)

# ---------- FIGUREHEAD: patung menerjang ke depan, menyambung ke ukiran yang menyapu lambung. Titik asal = muka linggi, depan = -z
def el(c, r, pitch=0, yaw=0): return ('e', c, r, pitch, yaw)          # gumpalan lonjong; pitch + = depan naik
def tap(path, r): return ('t', path, r)                               # anggota badan meruncing: titik + jari-jari
def mir(*parts):                                                       # salin ke kiri & kanan
    o = []
    for p in parts:
        o.append(p); f = lambda q: (-q[0], q[1], q[2]); o.append(('e', f(p[1]), p[2], p[3], -p[4]) if p[0] == 'e' else ('t', [f(q) for q in p[1]], p[2]))
    return o
def sculpt(m, parts, vox=.13, tris=900, smooth=3):   # satukan gumpalan -> haluskan -> beri segi seperti ukiran kayu
    bm = bmesh.new()
    def blob(c, M): bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.03, matrix=Matrix.Translation(c) @ M.to_4x4())
    for p in parts:
        if p[0] == 'e': _, c, r, a, y = p; blob(V(c), Matrix.Rotation(math.radians(y), 3, 'Y') @ Matrix.Rotation(math.radians(a), 3, 'X') @ Matrix.Diagonal(V(r)))
        else:
            P = [V(q) for q in p[1]]; R = p[2]
            for (a, b), (r0, r1) in zip(zip(P, P[1:]), zip(R, R[1:])):
                n = max(2, int((b - a).length / max(.08, max(r0, r1) * .24)) + 1)
                for i in range(n + 1): k = i / n; r = r0 + (r1 - r0) * k; r = r if isinstance(r, float) or isinstance(r, int) else r; blob(a.lerp(b, k), Matrix.Diagonal(V((r, r, r))))
    me = bpy.data.meshes.new('s'); bm.to_mesh(me); bm.free()
    for v in me.vertices: v.co = sketch_kit.B(v.co)
    o = bpy.data.objects.new('s', me); sketch_kit.GROUP.objects.link(o); q = o.modifiers.new('r', 'REMESH'); q.mode = 'VOXEL'; q.voxel_size = vox; q = o.modifiers.new('s', 'SMOOTH'); q.factor = .5; q.iterations = smooth
    hid = [c for c in bpy.data.collections if c.hide_viewport]; dg = bpy.context.evaluated_depsgraph_get(); n = len(o.evaluated_get(dg).data.polygons); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, tris / max(1, 2 * n)); dg.update(); nm = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = nm; nm.materials.clear(); nm.materials.append(newmat(m))
    for f in nm.polygons: f.use_smooth = False
def side(z): return half(-22.7 + max(z, .9)) + .12       # setengah lebar haluan di z
def eyes(x, y, z, r, m='amber', brow=None, pupil=True):
    for s in (-1, 1):
        ball((s * x, y, z), r, m, 10)
        if pupil: ball((s * (x + r * .72), y, z - r * .55), r * .42, 'black', 8)
        if brow: loft([(s * (x + r * .5), y + r * .75, z - r * 1.5), (s * (x + r * .65), y + r * 1.35, z), (s * (x + r * .2), y + r * 1.9, z + r * 1.9)], [(r * .5, r * .4), (r * .6, r * .45), (r * .25, r * .2)], brow, 6)
def scroll(m, m2, wave=False):   # ukiran menyapu ke belakang mengikuti lambung, + kaki patung bergelung
    loft([(0, -4.6, 1.6), (0, -3.5, .2), (0, -2.2, -.7), (0, -1.0, -1.0)], [(.55, .5), (.85, .7), (1.05, .8), (.9, .7)], m, 8); spiral((0, -4.35, .15), .62, .34, m2, 0, 1.2, 0, 0, 40)
    for s in (-1, 1):
        for y0, y1, L, w, mm in ((-1.3, -.2, 5.6, .52, m), (-2.3, -2.0, 4.4, .46, m2), (-3.1, -3.6, 3.0, .38, m)):
            P = []; R = []; n = 9
            for i in range(n): k = i / (n - 1); z = -.6 + L * k; P.append((s * (side(z) - .04 if z > .2 else .75 + .2 * k), y0 + (y1 - y0) * k + .30 * math.sin(k * 5.5) + 1.1 * max(0, k - .6) ** 1.3 / .3, z)); r = w * math.sin(math.pi * (.30 + .70 * k)) ** .8 + .02; R.append((.10 + r * .3, r))
            loft(P, R, mm, 6)
def teeth(P, d, L, r, m='white'):
    for p in P: cone(p, d, L, r, m, 5)
def fig_marlin():
    scroll('navy', 'white'); B = [(0, -3.2, .6), (0, -2.1, -1.0), (0, -.7, -2.4), (0, .8, -3.6), (0, 1.7, -4.4)]
    sculpt('blue', [tap(B, [.55, .95, 1.15, .92, .6]), el((0, 1.75, -4.5), (.55, .55, .8), 35), el((0, .2, -3.2), (.95, 1.25, 1.1), 40)], tris=700)
    sculpt('white', [tap([(0, -2.3, -1.45), (0, -1.1, -3.0), (0, .4, -4.15), (0, 1.2, -4.75)], [.62, .82, .66, .32])], tris=350)
    loft([(0, 1.95, -4.9), (0, 2.9, -6.6), (0, 4.0, -8.6)], [(.26, .26), (.17, .17), (.02, .02)], 'white', 8); loft([(0, 1.35, -4.9), (0, 1.75, -5.8)], [(.24, .14), (.03, .03)], 'white', 6)
    F = [(0, 1.9, -3.5), (0, 4.1, -2.5), (0, 3.6, -1.9), (0, 3.7, -1.4), (0, 2.8, -1.0), (0, 2.7, -.5), (0, 1.6, -.4), (0, .6, -.6), (0, .6, -2.4)]; plate(F, 'navy', .2)
    for a, b in ((F[1], (0, 1.4, -2.9)), (F[3], (0, .9, -2.0)), (F[5], (0, .6, -1.2))): beam(b, a, .3, .12, 'blue')
    for s in (-1, 1): plate([(s * .8, -.4, -2.6), (s * 1.2, -.7, -1.7), (s * 2.4, -1.2, .5), (s * 2.9, -.6, 1.4), (s * 2.0, .1, -.8)], 'navy', .2); plate([(s * .9, -.1, -3.0), (s * 1.0, .9, -2.6), (s * 1.02, .8, -2.35), (s * .98, -.3, -2.6)], 'navy', .08)
    eyes(.56, 1.75, -4.1, .24, 'white')
def fig_turtle():
    scroll('brown', 'bronze'); sculpt('green', [el((0, -.35, -1.5), (2.0, 1.45, 2.25), 28)], tris=260, smooth=1); sculpt('horn', [el((0, -.95, -1.75), (1.8, 1.2, 2.2), 28), tap([(0, -.4, -3.2), (0, -1.9, -2.2)], [.9, .9])], tris=300)
    M = Matrix.Rotation(math.radians(28), 3, 'X'); E = V((2.0, 1.45, 2.25)); C = V((0, -.35, -1.5))
    for az, lat, q in [(0, 90, .74)] + [(60 * i, 48, .66) for i in range(6)] + [(60 * i + 30, 20, .5) for i in range(6)]:
        a, b = math.radians(az), math.radians(lat); d = V((math.cos(b) * math.sin(a), math.sin(b), -math.cos(b) * math.cos(a))); pt = V([d[i] * E[i] for i in range(3)]); n = V([d[i] / E[i] for i in range(3)]).normalized(); u = n.cross(V((0, 0, 1)) if abs(n.z) < .9 else V((1, 0, 0))).normalized(); v = n.cross(u); plate([C + M @ (pt + n * .02 + u * q * math.cos(math.pi * i / 3 + .52) + v * q * math.sin(math.pi * i / 3 + .52)) for i in range(6)], 'bronze', .34)
    sculpt('jade', [tap([(0, -.1, -3.2), (0, .8, -4.0), (0, 1.75, -4.5)], [.72, .62, .6]), el((0, 2.0, -4.9), (.86, .74, 1.05), 12), el((0, 1.75, -5.6), (.55, .48, .6), 0)] + mir(tap([(1.2, -.7, -3.0), (2.4, .1, -3.7), (3.5, .6, -3.2), (4.2, .2, -2.2)], [.6, .62, .46, .12]), tap([(1.3, -1.9, -.9), (2.2, -2.5, -.4), (2.8, -2.7, .8)], [.45, .42, .12])), tris=900)
    plate([(-.36, 1.8, -5.98), (.36, 1.8, -5.98), (.24, 1.3, -6.14), (0, 1.12, -6.2), (-.24, 1.3, -6.14)], 'horn', .42); eyes(.72, 2.25, -5.25, .24, 'amber', 'jade')
def fig_ram():
    scroll('brown', 'brass'); sculpt('brown', [tap([(0, -2.6, -.2), (0, -1.0, -1.6), (0, .6, -2.4), (0, 1.7, -2.8)], [1.0, 1.35, 1.1, .9]), el((0, 1.85, -3.2), (.92, .85, 1.0), -18), tap([(0, 1.7, -3.7), (0, .95, -4.75)], [.72, .52])] + mir(tap([(.8, -1.3, -2.2), (1.15, -.9, -3.6), (1.05, -2.0, -4.2)], [.55, .42, .28]), tap([(.75, 1.9, -2.6), (1.55, 1.35, -2.4)], [.24, .1])), tris=1000)
    import random; r = random.Random(3); sculpt('horn', [el((1.12 * math.cos(a) * (1 - .12 * k), -.9 + .5 * k + .55 * math.sin(a), -1.75 - .28 * k - .62 * math.sin(a) * .5 - .45 * abs(math.sin(a))), (.44, .44, .44)) for k in range(4) for a in [2 * math.pi * (i + .5 * k) / 11 for i in range(11)]], .11, 1100, 1)
    sculpt('horn', [el((0, .85, -4.85), (.46, .38, .34))], .09, 90)
    for s in (-1, 1): spiral((s * .98, 1.55, -2.45), 1.22, .52, 'white', s, 1.5, 0, .55, 95); ball((s * .2, .95, -5.16), .1, 'black', 6); beam((s * 1.05, -2.35, -4.2), (s * 1.05, -2.0, -4.2), .62, .62, 'dark')
    eyes(.74, 1.95, -3.75, .2, 'amber', 'brown')
def fig_shark():
    scroll('deep', 'steel'); sculpt('grey', [tap([(0, -3.4, .8), (0, -2.0, -.7), (0, -.4, -2.0), (0, .9, -3.0)], [.6, 1.15, 1.45, 1.35]), el((0, 1.75, -4.1), (1.2, .85, 1.7), 34), tap([(0, 2.2, -4.7), (0, 2.75, -5.7)], [.85, .34]), el((0, .35, -2.9), (1.4, 1.3, 1.2), 20)], tris=900)
    sculpt('belly', [tap([(0, -2.6, -1.0), (0, -1.0, -2.6), (0, -.25, -3.5)], [.85, 1.15, 1.02]), tap([(0, -.25, -3.5), (0, -.35, -4.7)], [.95, .55])], tris=420); sculpt('red', [el((0, .72, -3.9), (.92, .85, 1.1), 10)], .12, 160)
    for y, z, q, a, d in ((1.35, -4.0, 1.02, 1.55, -1), (.05, -3.9, .86, 1.0, 1)):
        for i in range(11): t = math.pi * i / 10; cone((q * math.cos(t), y + (.62 if d < 0 else -.18) * math.sin(t), z - a * math.sin(t)), (0, d, -.12), .58 if d < 0 else .48, .19, 'white', 4)
    plate([(0, 1.0, -1.7), (0, 3.6, -.7), (0, 3.3, -.2), (0, 1.9, -.3), (0, .6, -.2)], 'grey', .3)
    for s in (-1, 1): plate([(s * 1.2, -.9, -2.4), (s * 3.3, -1.4, -1.5), (s * 3.7, -1.9, -.4), (s * 2.6, -1.8, -.6), (s * 1.2, -1.7, -1.0)], 'grey', .26); [beam((s * 1.44, .5 - .1 * i, -2.35 + .42 * i), (s * 1.38, -.6 - .1 * i, -2.15 + .42 * i), .09, .1, 'black') for i in range(3)]
    eyes(1.02, 1.85, -3.75, .2, 'amber', 'grey')
def fig_eagle():
    scroll('dark', 'gold'); sculpt('dark', [tap([(0, -2.6, .0), (0, -1.2, -1.4), (0, .2, -2.3), (0, 1.0, -2.7)], [.85, 1.25, 1.05, .85])], tris=420)
    sculpt('white', [tap([(0, .6, -2.5), (0, 1.8, -3.2)], [.95, .8]), el((0, 2.15, -3.6), (.82, .78, 1.0), 8)] + [tap([(1.0 * math.cos(a), .75 + .25 * math.sin(a), -2.55 - .75 * abs(math.sin(a))), (1.22 * math.cos(a), -.15, -2.45 - .95 * abs(math.sin(a)))], [.3, .06]) for a in [math.pi * i / 6 + math.pi for i in range(7)]], .1, 900, 2)
    loft([(0, 2.3, -4.15), (0, 2.3, -4.75), (0, 1.98, -5.15), (0, 1.45, -5.2)], [(.44, .44), (.38, .36), (.22, .24), (.03, .03)], 'gold', 8); loft([(0, 1.82, -4.1), (0, 1.62, -4.72)], [(.32, .16), (.06, .06)], 'gold', 6); eyes(.66, 2.35, -3.95, .19, 'amber', 'white')
    for s in (-1, 1):   # sayap menyapu ke belakang di sisi lambung
        for row, (L, y, z0, c, tip) in enumerate(((7.2, 1.3, -.6, 'dark', 'gold'), (5.2, 1.25, -1.1, 'white', 'white'), (3.2, 1.2, -1.5, 'dark', 'dark'))):
            for i in range(6):
                k = i / 5; l = L * (1 - .42 * k); a = V((s * (1.15 + .1 * row), y - .42 * i, z0)); zz = z0 + l * .9; b = V((s * (max(1.3, side(zz)) + .35 + .14 * row), y + .9 - .95 * i * (1 if row < 2 else .7) * .75, zz)); d = b - a; u = V((0, 1, 0)); w = .38; o = V((s * .02 * i, 0, 0)); plate([a + u * w * .5 + o, a + d * .7 + u * w + o, b + o, a + d * .75 - u * w + o, a - u * w * .5 + o], c, .16)
                if row == 0: plate([a + d * .80 + u * w * .75 + o * 1.5, b + o * 1.5 + d.normalized() * .1, a + d * .82 - u * w * .75 + o * 1.5], tip, .2)
        sculpt('gold', [tap([(s * .6, -1.6, -1.9), (s * .7, -2.3, -2.4)], [.34, .24])] + [tap([(s * .7, -2.3, -2.4), (s * (.7 + x), -2.35, -3.0), (s * (.7 + x), -2.85, -3.25)], [.2, .17, .05]) for x in (-.32, 0, .32)], .08, 260, 1)
def fig_lion():
    scroll('red', 'gold'); sculpt('gold', [tap([(0, -2.7, -.1), (0, -1.2, -1.5), (0, .4, -2.3)], [1.0, 1.35, 1.2]), el((0, 1.5, -3.2), (1.0, 1.0, 1.0)), el((0, 1.25, -4.15), (.62, .48, .75), -4), el((0, .55, -3.75), (.52, .3, .72), -22), el((0, 1.9, -3.95), (.36, .42, .5), -30)] + mir(tap([(.95, -1.0, -2.1), (1.35, -.7, -3.5), (1.25, -1.2, -4.4)], [.58, .46, .5]), el((.85, 2.35, -2.9), (.28, .32, .18))), tris=1100)
    P = []
    for k, (n, r0, L, y, z, w) in enumerate(((11, .95, 1.15, 1.4, -2.85, .38), (13, 1.05, 1.6, 1.15, -2.3, .42), (13, 1.05, 1.75, .6, -1.7, .42))):
        for i in range(n): t = 2 * math.pi * (i + .5 * (k % 2)) / n; e = V((math.cos(t), math.sin(t) * 1.05, 0)); a = V((0, y, z)) + e * r0; P.append(tap([a, a + e * L * .55 + V((0, 0, .15)), a + e * L * .85 + V((0, -.12, .85 + .3 * k))], [w, w * .8, .08]))
    sculpt('brown', P, .11, 2200, 1); sculpt('red', [el((0, .88, -3.95), (.42, .3, .62), -10)], .09, 90); sculpt('dark', [el((0, 1.52, -4.78), (.3, .2, .2))], .07, 60)
    teeth([(-.34, 1.0, -4.62), (.34, 1.0, -4.62)], (0, -1, 0), .36, .1); teeth([(-.28, .62, -4.25), (.28, .62, -4.25)], (0, 1, 0), .36, .11); eyes(.46, 1.9, -3.98, .17, 'amber', 'gold')
    for s in (-1, 1): teeth([(s * (1.25 + x), -1.45, -4.75) for x in (-.26, 0, .26)], (0, -.6, -1), .32, .1)
def fig_lantern():   # perempuan pembawa lentera, rambut & jubah menyapu ke belakang
    scroll('navy', 'gold'); sculpt('robe', [tap([(0, -3.6, .4), (0, -2.3, -.7), (0, -1.1, -1.6), (0, -.1, -2.1)], [.75, 1.15, 1.0, .72]), tap([(0, -.1, -2.1), (0, .95, -2.55)], [.72, .78])] + mir(tap([(.5, -1.6, -1.6), (1.1, -2.7, -.2), (1.5, -3.2, 1.4)], [.6, .5, .12]), tap([(.7, 1.1, -2.5), (1.15, .5, -2.9)], [.36, .32]), tap([(.75, -.6, -1.4), (1.5, -1.0, .2), (2.2, -.7, 1.9)], [.45, .4, .1])), tris=1300)
    sculpt('skin', [tap([(0, 1.35, -2.65), (0, 1.9, -2.8)], [.36, .33]), el((0, 2.45, -3.05), (.62, .74, .64), 0), tap([(1.1, .55, -2.95), (.95, 1.25, -4.1), (.55, 2.0, -4.95)], [.3, .26, .22]), tap([(-1.1, .55, -2.95), (-.75, .1, -3.55), (.0, .35, -3.7)], [.3, .26, .24]), el((0, 2.35, -3.68), (.11, .15, .14))], .09, 800, 2)
    H = [el((0, 2.75, -2.75), (.78, .72, .74))]
    for s in (-1, 1):
        for i in range(5): H.append(tap([(s * (.3 + .1 * i), 3.05 - .3 * i, -2.7), (s * (.72 + .16 * i), 2.9 - .42 * i, -1.6), (s * (.95 + .22 * i), 3.0 - .5 * i, -.4), (s * (1.0 + .25 * i), 2.6 - .45 * i, .6)], [.42, .4, .3, .06]))
    sculpt('hair', H, .1, 1300, 1); hoop((0, 3.0, -2.95), .74, .16, .18, 'gold', 1, 16); star_z((0, 3.12, -3.72), .3, 'amber'); hoop((0, -.12, -2.1), .8, .2, .3, 'gold', 1, 14)
    for s in (-1, 1): ball((s * .25, 2.52, -3.62), .1, 'black', 8); beam((s * .13, 2.72, -3.66), (s * .4, 2.76, -3.55), .1, .06, 'hair')
    beam((-.14, 2.12, -3.66), (.14, 2.12, -3.66), .09, .07, 'red'); lamp((.5, 1.0, -5.15), .95)
def star_z(c, r, m): plate([V(c) + V(((r if i % 2 == 0 else r * .4) * math.sin(math.pi * i / 4), (r if i % 2 == 0 else r * .4) * math.cos(math.pi * i / 4), 0)) for i in range(8)], m, .14)
def fig_bull():
    scroll('dark', 'char'); sculpt('char', [tap([(0, -3.0, .0), (0, -1.4, -1.4), (0, .3, -2.0)], [1.1, 1.6, 1.55]), el((0, 1.4, -1.9), (1.35, 1.0, 1.2), 20), el((0, .75, -3.35), (1.05, 1.0, 1.0), -25), tap([(0, .5, -3.9), (0, -.35, -4.7)], [.78, .6]), el((0, -.5, -4.85), (.62, .46, .4), -30)] + mir(tap([(1.0, -1.5, -2.2), (1.5, -1.0, -3.7), (1.35, -2.2, -4.3)], [.7, .5, .34]), tap([(.95, .95, -3.0), (1.8, .7, -2.8)], [.28, .1])), tris=1300)
    for s in (-1, 1):
        loft([(s * .75, 1.35, -3.1), (s * 1.8, 1.55, -3.15), (s * 2.6, 1.95, -3.7), (s * 2.7, 2.7, -4.7)], [(.42, .42), (.38, .38), (.28, .28), (.17, .17)], 'horn', 8, (0, 1, 0)); loft([(s * 2.7, 2.65, -4.62), (s * 2.45, 3.25, -5.6)], [(.18, .18), (.02, .02)], 'ember', 8, (0, 1, 0))
        ball((s * .27, -.42, -5.16), .13, 'ember', 8); beam((s * 1.35, -2.75, -4.35), (s * 1.35, -2.25, -4.3), .78, .78, 'dark'); ball((s * .82, .95, -3.98), .19, 'ember', 8)
        crack([(s * 1.57, -.2, -1.6), (s * 1.57, .4, -2.1), (s * 1.48, .5, -1.4), (s * 1.30, 1.3, -1.8), (s * 1.0, 2.05, -1.5)], w=.1); crack([(s * 1.60, -.5, -1.8), (s * 1.57, -1.2, -1.5), (s * 1.42, -1.6, -1.6), (s * 1.22, -2.3, -.9)], w=.1)
    crack([(0, 1.78, -3.5), (.25, 1.45, -4.0), (-.12, 1.1, -4.18), (.1, .6, -4.55)], w=.1); hoop((0, -.98, -5.1), .36, .12, .12, 'gold', 2, 14)
    for i in range(6): cone((0, 2.35 - .16 * i * i * .4, -2.2 + .45 * i), (0, 1, .7), .8 - .06 * i, .24, 'ember', 5)
def fig_storm():
    scroll('deep', 'copper'); sculpt('teal', [tap([(0, -3.8, 1.0), (0, -2.7, -.9), (0, -1.2, -1.7), (0, .4, -1.7), (0, 1.6, -2.1), (0, 2.1, -2.8)], [.8, 1.2, 1.25, 1.15, 1.0, .9]), el((0, 2.35, -3.3), (.95, .72, 1.1), 8), tap([(0, 2.4, -3.9), (0, 2.35, -5.3)], [.7, .44]), tap([(0, 1.5, -3.1), (0, .85, -4.2), (0, .85, -4.9)], [.66, .45, .26])] + mir(el((.42, 2.75, -5.2), (.2, .18, .24))), tris=1500)
    for i in range(7): k = i / 6; y = -2.9 + 4.2 * k; z = -1.55 - 1.25 * math.sin(math.pi * min(1, k * .8 + .12)) - .1 * k; beam((-.66, y, z + .10), (.66, y, z + .10), .3, .5, 'copper', (0, 1, 0))
    for s in (-1, 1):
        loft([(s * .5, 2.9, -2.9), (s * .95, 3.7, -2.0), (s * 1.15, 4.0, -.8), (s * .95, 4.7, .1)], [(.3, .3), (.24, .24), (.16, .16), (.02, .02)], 'copper', 8)
        for j, (y0, z0) in enumerate(((2.3, -2.6), (1.0, -1.7))):   # sirip telinga & leher
            R = [V((s * .8, y0 + .3, z0)), V((s * 2.2, y0 + 1.3, z0 + 1.7)), V((s * 1.9, y0 + .75, z0 + 1.5)), V((s * 2.5, y0 + .3, z0 + 1.9)), V((s * 2.0, y0 - .1, z0 + 1.5)), V((s * 2.2, y0 - .8, z0 + 1.6)), V((s * .9, y0 - .5, z0 + .3))]; plate(R, 'deep', .16); [beam(R[0], R[q], .12, .2, 'glow') for q in (1, 3, 5)]
        teeth([(s * (.52 - .04 * i), 2.05 - .02 * i, -4.0 - .38 * i) for i in range(4)], (0, -1, -.1), .42, .11); teeth([(s * .3, 1.1, -4.5), (s * .22, 1.0, -4.85)], (0, 1, -.1), .34, .09); ball((s * .5, 2.86, -5.42), .07, 'black', 6)
        crack([(s * 1.24, -1.9, -1.5), (s * 1.3, -1.2, -1.9), (s * 1.26, -1.0, -1.4), (s * 1.2, -.1, -1.9), (s * 1.18, .0, -1.4), (s * 1.0, 1.0, -1.7)], 'glow', .1)
    eyes(.78, 2.72, -3.75, .21, 'glow', 'teal', False); ball((0, 1.6, -4.35), .42, 'glow', 10)
    for i in range(5): plate([(0, 3.1 - .75 * i - .1 * i * i * .2, -2.5 + .42 * i), (0, 3.9 - .8 * i, -1.5 + .5 * i), (0, 2.4 - .75 * i, -1.6 + .4 * i)], 'glow', .12)
def fig_moon():   # kuda laut (hippocamp): surai cahaya bulan
    scroll('violet', 'silver'); sculpt('silver', [tap([(0, -3.2, .3), (0, -1.6, -1.3), (0, -.2, -1.8), (0, 1.2, -2.0), (0, 2.2, -2.5)], [.85, 1.3, 1.1, .82, .68]), el((0, 2.45, -3.0), (.62, .72, .8), -30), tap([(0, 2.3, -3.4), (0, 1.35, -4.45)], [.52, .36]), el((0, 1.22, -4.6), (.38, .34, .36))] + mir(tap([(.75, -1.5, -2.1), (1.15, -.5, -3.5), (1.0, -1.5, -4.2)], [.55, .38, .22]), tap([(.34, 3.0, -2.7), (.42, 3.65, -2.7)], [.22, .06])), .11, 1500)
    M = []
    for i in range(9): k = i / 8; y = 3.1 - 3.6 * k; z = -2.35 + .75 * k + .25 * math.sin(4 * k); M.append(tap([(0, y, z), ((-1) ** i * .4, y + .35, z + 1.1), ((-1) ** i * .75, y - .1, z + 2.0 + .3 * math.sin(i))], [.4, .33, .05]))
    sculpt('moon', M + [tap([(0, 3.15, -2.9), (0, 2.85, -3.7)], [.28, .08])], .1, 1100, 1)
    for s in (-1, 1):
        plate([(s * 1.05, -.9, -4.1), (s * 1.7, -1.3, -3.6), (s * 1.5, -1.9, -3.9), (s * 1.75, -2.5, -4.1), (s * 1.0, -1.9, -4.5)], 'violet', .18); ball((s * .2, 1.25, -4.93), .07, 'black', 6)
        R = [V((s * 1.0, -.6, -1.4)), V((s * 2.4, .9, .8)), V((s * 2.3, .2, .8)), V((s * 2.9, -.1, 1.6)), V((s * 2.4, -.7, 1.0)), V((s * 2.6, -1.4, 1.4)), V((s * 1.2, -1.6, -.8))]; plate(R, 'violet', .18); [beam(R[0], R[q], .12, .2, 'moon') for q in (1, 3, 5)]
    eyes(.5, 2.55, -3.25, .17, 'moon', 'silver', False); star_z((0, 2.75, -3.75), .34, 'moon'); crescent((0, 1.7, -1.1), 2.35, 'moon', 2, .2, math.pi / 2)

SETS = 'marlin turtle ram shark eagle lion lantern bull storm moon'.split()
def put(off, fn, mr=False):
    global at; old = at; o = V(off); s = -1 if mr else 1
    def nat(p=(0, 0, 0)): q = V(p); sketch_kit.B = lambda v: BASE(V(((V(v) + q).x * s, (V(v) + q).y, (V(v) + q).z)) + o)
    at = nat; at(); fn(); at = old; at()
want = sys.argv[sys.argv.index('--') + 2:]; need = lambda *n: any(q in want for q in n); g = globals()
grp('hull'); hull(); grp('barrel'); barrel(*BARREL); grp('mast'); cyl((0, DECK, 0), (0, 27.5, 0), .72, 'hull', 12, .5)
grp('man'); man(-2.6, 14.4, DECK); man(-.5, -6.5, DECK); W = {}
for k in ['starter'] + SETS:
    F = f'fig_{k}' in g
    if need('s_' + k): grp('s_' + k); g['sail_' + k]()
    if need('c_' + k): grp('c_' + k); g['can_' + k]()
    if need('h_' + k): grp('h_' + k); g['wheel_' + k]()
    if need('k_' + k): grp('S_' + k); put((0, 0, MAST), g['sail_' + k]); grp('C_' + k); [put((s * 3.9, DECK, CZ), g['can_' + k], s < 0) for s in (1, -1)]; grp('H_' + k); put((0, DECK, HELM), g['wheel_' + k])
    if F and need('f_' + k, 'g_' + k, 'k_' + k): grp('F_' + k); put((0, 5.6, -22.7), g['fig_' + k])
    W['s_' + k] = (['s_' + k, 'mast'], (17, 23, -46), (0, 19.5, 0), (760, 800), None, 74); W['c_' + k] = (['c_' + k], (9, 6.2, 12), (.5, 1.75, 0), (900, 700), None, 62); W['h_' + k] = (['h_' + k], (3.6, 4.9, 12), (0, 2.95, .4), (760, 800), None, 66)
    W['f_' + k] = (['hull', 'F_' + k], (15, 8.0, -39), (.5, 5.2, -25.0), (900, 860), None, 62); W['g_' + k] = (['hull', 'F_' + k], (31, 6.5, -27), (0, 5.2, -24.6), (900, 760), None, 62)
    W['k_' + k] = (['hull', 'barrel', 'man', 'S_' + k, 'C_' + k, 'H_' + k] + (['F_' + k] if F else []), (43, 17, -50), (0, 11.0, -4), (1000, 1050), None, 44)
studio(dict(o=(0, 0, 0)))
ls = sc.view_layers[0].freestyle_settings.linesets[0].linestyle; ls.thickness = 1.3; ls.color = (.02, .018, .02); sc.view_layers[0].freestyle_settings.crease_angle = math.radians(115)
nt = sc.world.node_tree; bg = nt.nodes['Background'] if 'Background' in nt.nodes else nt.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value = (.50, .60, .75, 1); bg.inputs[1].default_value = .5; bpy.data.lights['s'].energy = 2.3
for n, e, r, c in (('fill', .8, (-1.2, -.9, 0), (.8, .9, 1)), ('rim', 1.1, (.9, .3, 0), (1, .85, .7))): q = bpy.data.lights.new(n, 'SUN'); q.energy = e; q.color = c; o = bpy.data.objects.new(n, q); o.rotation_euler = r; sc.collection.objects.link(o)
run({k: v for k, v in W.items() if k in want})
# ---------- banyak sudut: a_<slot>_<set> (lembar: ship_sets_angles.py). Ukuran & palet ikut dicatat. BLEND = simpan salinan geometri ke <folder render>
FWD = dict(s=(0, 0, -1), c=(1, 0, 0), h=(0, 0, 1), f=(0, 0, -1)); FN = dict(s='sail_', c='can_', h='wheel_', f='fig_'); INFO = {}
srgb = lambda v: round(255 * (12.92 * v if v <= .0031308 else 1.055 * v ** (1 / 2.4) - .055))
for n in [q for q in want if q.startswith('a_')]:
    _, k, e = n.split('_'); grp(n); g[FN[k] + e](); bpy.context.view_layer.update(); obs = list(GROUPS[n].objects); dg = bpy.context.evaluated_depsgraph_get(); P = []; M = []
    for o in obs:
        ev = o.evaluated_get(dg); me = ev.to_mesh(); P += [o.matrix_world @ v.co for v in me.vertices]; ev.to_mesh_clear(); m = o.data.materials[0].name; M.append(m) if m not in M else None
    lo = [min(q[i] for q in P) for i in range(3)]; hi = [max(q[i] for q in P) for i in range(3)]; d = [hi[i] - lo[i] for i in range(3)]; c = V(((lo[0] + hi[0]) / 2, (lo[2] + hi[2]) / 2, -(lo[1] + hi[1]) / 2))
    F = V(FWD[k]); R = F.cross(V((0, 1, 0))); span = 1.08 * max(d); wx, wz = (d[0], d[1]) if k != 'c' else (d[1], d[0])
    INFO[n] = dict(w=round(wx, 1), h=round(d[2], 1), l=round(wz, 1), pal=[(m, '#%02X%02X%02X' % tuple(srgb(x) for x in COL[m][:3])) for m in M if m in COL])
    if 'BLEND' in want: continue
    for v, q in dict(q1=F * .85 + R * .75 + V((0, .45, 0)), q2=-F * .85 + R * .75 + V((0, .45, 0)), front=F, back=-F, side=R, top=V((0, 1, 0)) - F * .001).items(): shot(n + '_' + v, [n], c + V(q).normalized() * 80, c, (640, 640), span * (1.12 if v[0] == 'q' else 1))
if INFO: json.dump(INFO, open(f'{OUT}/info.json', 'w'))
if 'BLEND' in want: bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(f'{OUT}/ShipSets_Sketch.blend'), compress=True)
