# Livery (cat, motif, ornamen lambung) tiga tingkat Bridging di kapal awal (S) & Wavebreaker (W). Tampilan saja. Aturan: vault Ref_Ship_Livery.
#   blender --background --python ship_livery.py -- <folder hasil> <folder kerja berisi tex2/> <starter|ironbound|navalbrass|gilded> <S|W> [EXPORT | nama tampak ...]
# Cat = tekstur Hull_<set> (ship_livery_tex.py) + repaint(): muka Hull_Wood dipindah ke baris lain, sama untuk semua Livery. Ornamen = mesh Livery_Paint bertekstur Set_<set>.
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
A = sys.argv[sys.argv.index('--') + 1:]; NAME, SHIP = A[2], A[3]; BARE = NAME == 'starter'
if BARE: sys.argv[sys.argv.index('--') + 3] = 'ironbound'
from ship_sets_kit import *
P = 'Paint'; S_ = SHIP == 'S'; SEA = -1.8
if S_:
    from starter_ship_shape import *
    def wprof(t):
        for (a, b), (c, d) in zip(PROF, PROF[1:]):
            if t <= d + 1e-9: return a + (c - a) * (t - b) / (d - b)
        return PROF[-1][0]
    def side(z, y, s, out=0.): t = max(0, min(1, (y - keel(z)) / (sheer(z) - keel(z)))); return V((s * (half(z) * wprof(t) + out), y, z))
    def aft(x, y, out=0.): return V((x, y, 17.12 + out))
    top = sheer; ZR = [-21.6 + i * 1.2 for i in range(32)] + [16.9]; WALE = lambda z: keel(z) + (sheer(z) - keel(z)) * .73
    STRIPE = lambda z: (keel(z) + (sheer(z) - keel(z)) * .52, WALE(z) - .3); UNDER = lambda z: keel(z) + (sheer(z) - keel(z)) * .28
    STEM = [(0, sheer(-22) + 1.35, -22.35), (0, 5.5, -22.3), (0, 2.6, -22.2), (0, .8, -21.9)]; KIT = 'StarterShipKit'
else:
    from wavebreaker_cabin_shape import *
    side = lambda z, y, s, out=0.: V(skin(z, y, s, out)) if y <= main(z) else V(wall(z, y, s, out))
    def aft(x, y, out=0.): return V((x, y, lean(STERN, y) + out))
    top = main; lift = lambda z: .7 * (main(z) - DECK - WALL); ZR = [-25.6 + i * 1.3 for i in range(36)] + [20.4]; WALE = lambda z: 2.95 + lift(z)
    STRIPE = lambda z: (.70 + lift(z), 2.68 + lift(z)); UNDER = lambda z: keel(z) + (main(z) - keel(z)) * .42; y0 = main(BOW)
    STEM = [(0, y0 + 2.5, lean(BOW, y0) - .45)] + [(0, y, lean(BOW, y) - .3) for y in (5.2, 3.4, 1.8, .6)]; KIT = 'WavebreakerKit'

# ---------- rakit kapal dari model yang sudah jadi
def load(kit, names):
    with bpy.data.libraries.load(f'{HERE}/../{kit}.blend') as (a, b): b.objects = [n for n in a.objects if n in names]
    return {o.name.split('.')[0]: o for o in b.objects if o}
def put(o, at=(0, 0, 0), ry=0.): d = bpy.data.objects.new('view', o.data); d.matrix_world = Matrix.Translation((at[0], -at[2], at[1])) @ Matrix.Rotation(ry, 4, 'Z'); bpy.context.scene.collection.objects.link(d); return d
base = load(KIT, ['Hull_Wood', 'Hull_Metal', 'Hull_ShipTrim', 'Barrel_Wood', 'Barrel_Metal', 'HelmBase_Wood', 'HelmWheel_Wood', 'Sail_Wood', 'Sail_Metal', 'Sail_ShipTrim', 'SideSail_Metal', 'SideSail_ShipTrim'])
hull = [put(o) for n, o in base.items() if n.startswith('Hull')]
if S_: at = dict(Helm=(0, DECK, HELM), Sail=(0, DECK, MAST), Guns=[(s * CANNON_X, DECK, CZ) for s in (-1, 1)], Barrels=[(BARREL[0], DECK + 1.8, BARREL[1])])
else: at = dict(Helm=(0, ROOF, HELM), Sail=(0, DECK, MAST[0]), Guns=[(s * CANNON_X[z], DECK, z) for z in CANNONS for s in (-1, 1)], Barrels=[(x, DECK + 1.8, z) for x, z in BARRELS])
if BARE:
    build_cannon(); iron_look(); guns = [o for o in bpy.data.objects if o.name.startswith('Cannon')]; helm = [base[n] for n in base if n.startswith('Helm')]; sail = [base[n] for n in base if n.startswith(('Sail', 'SideSail'))]
else:
    kit = load(f'ShipSet_{NAME}', ['CannonBarrel_Paint', 'CannonBase_Paint', 'HelmBase_Paint', 'HelmWheel_Paint'] + ['Figurehead_Paint', f'Scroll{SHIP}_Paint'] + (['SailS_Flag', 'SailS_Paint'] if S_ else ['SailW_Flag', 'SailW_Paint', 'JibW_Jib', 'JibW_Paint']))
    guns = [kit[n] for n in kit if n.startswith('Cannon')]; helm = [kit[n] for n in kit if n.startswith('Helm')]; sail = [kit[n] for n in kit if n.startswith(('Sail', 'Jib'))]
for o in helm: put(o, at['Helm'])
if not BARE:
    for n in kit:
        if n.startswith(('Figurehead', 'Scroll')): put(kit[n], (0, 5.2, -22.9 if S_ else -28.6))
for o in sail: put(o, at['Sail'])
for p in at['Guns']:
    for o in guns: put(o, p, -math.copysign(math.pi / 2, p[0]))
for p in at['Barrels']:
    for n in ('Barrel_Wood', 'Barrel_Metal'): put(base[n], p)

# ---------- cat
def repaint(o):   # muka luar lambung -> baris 1 (bawah), 4 (pita), 2 (atas & kabin); kayu lain -> 0; geladak -> 3
    me = o.data = o.data.copy(); uv = me.uv_layers[0].data
    zp = lambda z, y: z
    if not S_:
        def zp(z, y):   # z parameter dari z dunia (haluan & buritan condong)
            a, b = BOW, STERN
            for _ in range(24):
                m = (a + b) / 2
                if lean(m, y) < z: a = m
                else: b = m
            return (a + b) / 2
    for f in me.polygons:
        vs = [uv[l].uv[1] for l in f.loop_indices]; b = int((1 - sum(vs) / len(vs)) * 8); c = V((0, 0, 0))
        for i in f.vertices: q = me.vertices[i].co; c += V((q.x, q.z, -q.y)) / len(f.vertices)
        n = V((f.normal.x, f.normal.z, -f.normal.y)); z = zp(c.z, c.y); s = 1 if c.x > 0 else -1; new = {1: 0, 2: 0, 4: 3}.get(b, b); lo, hi = STRIPE(z)
        out = abs(side(z, c.y, s).x) - abs(c.x); sideface = n.x * s > .15 and abs(out) < .3 and (S_ or c.y < ROOF - .3); back = n.z > .8 and c.z > aft(0, c.y).z - .06
        if b < 3 and (sideface or back):
            if S_: t = (c.y - keel(z)) / (sheer(z) - keel(z)); new = 2 if t > .76 else 4 if t > .52 else 1
            else: new = 2 if c.y > WALE(z) - .1 else 1
        elif not S_ and b in (3, 4) and out < .1 and abs(n.y) < .95 and lo - .2 < c.y < hi + .2 and c.z < aft(0, c.y).z - .06: new = 4
        if new != b:
            for l in f.loop_indices: uv[l].uv[1] -= (new - b) / 8
if not BARE:
    m = _hm = mat(f'Hull_{NAME}', 0)
    for o in hull:
        if o.data.materials[0].name.startswith('ShipWood'): repaint(o); o.data.materials[0] = m

# ---------- alat ornamen
k = SK('Livery', 21); sides = (-1, 1)
def normal(z, y, s): a = side(z + .1, y, s) - side(z - .1, y, s); b = side(z, y + .1, s) - side(z, y - .1, s); n = a.cross(b).normalized(); return n if n.x * s > 0 else -n
def rivet(c, n, col, r=.17, h=.12):
    c, n = V(c), V(n).normalized(); a = n.cross(V((0, 1, 0)) if abs(n.y) < .9 else V((1, 0, 0))).normalized(); b = n.cross(a); R = lambda q, d: [c + (a * math.cos(math.pi * i / 3) + b * math.sin(math.pi * i / 3)) * q + n * d for i in range(6)]
    lo, hi = R(r, -.05), R(r * .55, h)
    for i in range(6): j = (i + 1) % 6; k.facet([lo[i], lo[j], hi[j], hi[i]], band(col), lo[i] + lo[j] - c * 2)
    k.facet(hi, band(col), n)
def strap(z, s, y0, y1, col, riv, w=.7, out=.14):   # sabuk tegak mengikuti lengkung lambung
    ys = [y0 + (y1 - y0) * i / 7 for i in range(8)]; sweep(k, [side(z, y, s, out - .13) for y in ys], w, .3, band(col), P, ch=.05, side=(0, 0, 1))
    for y in (y0 + .3, y1 - .3): rivet(side(z, y, s, out), normal(z, y, s), riv)
def mould(f, col, z0, z1, h=.2, d=.24, out=.05):   # lis memanjang di tinggi f(z)
    for s in sides: sweep(k, [side(z, f(z), s, out) for z in [z0] + [z for z in ZR if z0 + .3 < z < z1 - .3] + [z1]], d, h, band(col), P, ch=.04)
def stem(i0, i1, col, w=1.3, d=1.45): sweep(k, stem_at(i0, i1), w, d, band(col), P, ch=.08, side=(1, 0, 0))
def stem_at(y1, y0_, n=5):   # titik linggi haluan menurut tinggi
    def f(y):
        for a, b in zip(STEM, STEM[1:]):
            if y >= b[1]: t = (a[1] - y) / (a[1] - b[1]); return V(a).lerp(V(b), t)
        return V(STEM[-1])
    return [f(y1 + (y0_ - y1) * i / n) for i in range(n + 1)]
YT = STEM[0][1]; ZE = 16.7 if S_ else 20.1; ZB = -21.9 if S_ else -25.8
LAD = (1, -7.8, -4.6) if S_ else (-1, -19.2, -15.8)   # tangga tali: jangan ditimpa
free = lambda z, s: not (s == LAD[0] and LAD[1] < z < LAD[2])
STR = (-15.5, -2.4, 11.5) if S_ else (-18.0, -8.3, 2.6)
def straps(col, riv, zs=STR):
    for s in sides:
        for z in zs:
            if free(z, s): strap(z, s, UNDER(z) - .6, top(z) - (.25 if S_ else .1), col, riv)
def bolts(col, y, step=2.4):
    for s in sides:
        z = ZB + 1.5
        while z < ZE - .5:
            if free(z, s): rivet(side(z, y(z), s, .30), normal(z, y(z), s), col, .15, .1)
            z += step
def nameplate(col, t=.24):
    y, w, h, o = (5.3, 5.2, 1.3, .30) if S_ else (1.95, 6.4, 1.45, .20)
    for q in sides: k.box(aft(0, y + q * (h / 2 + .04), o), (1, 0, 0), (0, 1, 0), w + .56, t, .5, band(col), P, ch=.05); k.box(aft(q * (w / 2 + .04), y, o), (0, 1, 0), (1, 0, 0), h, t, .46, band(col), P, ch=.05)
def planks():   # permukaan papan sebenarnya: tonjol(z, y, s) = jarak papan terluar dari kulit lambung teoretis
    from mathutils.bvhtree import BVHTree
    o = next(o for o in hull if o.data.materials[0].name.startswith(('ShipWood', 'Hull_'))).data; T = BVHTree.FromPolygons([V((v.co.x, v.co.z, -v.co.y)) for v in o.vertices], [f.vertices for f in o.polygons])
    def f(z, y, s): h = T.ray_cast(V((s * 40, y, z)), V((-s, 0, 0)))[0]; return abs(h.x) - abs(side(z, y, s).x) if h else 0
    return f
def crests(col, wide, rise=.62, out=.11, z0=None, z1=None, stern=False):
    """Puncak ombak ukiran di pita lambung: naik dari tepi bawah pita, condong ke buritan (kapal melaju). Muka depan mengikuti lengkung lambung."""
    T = [(0, 0), (.16, .05), (.32, .17), (.46, .37), (.57, .66), (.65, 1), (.71, .62), (.78, .33), (.88, .11), (1, 0)]; b = band(col)   # (bagian lebar, bagian tinggi); cekung = lekuk ombak, bukan gigi
    def comb(at, a0, a1, lo, hi, n, d, skip=lambda a: False):   # at(a, y, out) -> titik; a = posisi sepanjang pita
        w = (a1 - a0) / n
        for i in range(n):
            if skip(a0 + (i + .5) * w): continue
            Q = [(a0 + (i + u) * w, h) for u, h in T]; base = lambda a: lo(a) - .16; tip = lambda a, h: lo(a) + .1 + (hi(a) - lo(a)) * rise * h
            F = [(at(a, base(a), out), at(a, tip(a, h), out), at(a, base(a), -.12), at(a, tip(a, h), -.12)) for a, h in Q]
            for p, q in zip(F, F[1:]):
                m = (p[0] + q[1]) / 2; k.facet([p[0], q[0], q[1], p[1]], b, d(m)); e = q[1] - p[1]; up = V((0, 1, 0)); k.facet([p[1], q[1], q[3], p[3]], b, up); k.facet([p[0], q[0], q[2], p[2]], b, -up)
            for p, s_ in ((F[0], -1), (F[-1], 1)): k.facet([p[0], p[1], p[3], p[2]], b, (F[-1][0] - F[0][0]) * s_)
    z0, z1 = z0 or ZB + 1.2, z1 or ZE + .1; bump = planks()
    def skin_(z, y, o, s):   # muka depan = di atas papan tertinggi di sekitar titik itu; belakangnya terbenam
        return side(z, y, s, o if o < 0 else o + max(0, *(min(.6, bump(z + e, y + g, s)) for e in (-.25, 0, .25) for g in (-.2, 0, .2))))
    for s in sides: comb(lambda z, y, o, s=s: skin_(z, y, o, s), z0, z1, lambda z: STRIPE(z)[0], lambda z: STRIPE(z)[1], round((z1 - z0) / wide), lambda m, s=s: V((s, 0, 0)), lambda z, s=s: not free(z, s))
    if stern:
        lo, hi = STRIPE(17.); x = abs(side(17., lo, 1).x) - .4
        for s in sides: comb(lambda a, y, o, s=s: aft(s * a, y, o + .06), .75, x, lambda a: lo, lambda a: hi, max(2, round((x - .75) / wide)), lambda m: V((0, 0, 1)))
# ---------- tiga tingkat Bridging
# Sengaja sederhana (user 2026-12-31): cat penuh, ukiran, jendela meriam, & puncak emas disimpan untuk set tematik.
def ironbound(): straps('iron_forged', 'iron_rivet'); stem(YT - 2.6, YT - 3.2, 'iron_forged')
def navalbrass(): mould(lambda z: WALE(z) + .42, 'bronze', ZB, ZE, .18); stem(YT - 2.6, YT - 3.2, 'bronze')
def gilded(): mould(lambda z: WALE(z) + .42, 'gold_satin', ZB, ZE, .18); stem(YT - 2.6, YT - 3.2, 'gold_satin'); nameplate('gold_satin', .18)
# ---------- set tematik (boleh cat penuh & motif)
def marlin():
    crests('navy', 3.1 if S_ else 3.3, stern=S_); mould(lambda z: WALE(z) + .42, 'steel', ZB, ZE, .2); bolts('steel', lambda z: WALE(z) - .02, 4.8)
    stem(YT - 2.6, YT - 3.2, 'steel'); nameplate('steel', .2)
if not BARE:
    globals()[NAME](); k.done(); print('LIVERY tris', tris('Livery'))
    for o in [o for o in bpy.data.objects if o.name.startswith('Livery')]: r, _ = checks(('Livery',), stop=False); print('ZFIGHT', len(r)); break

if 'EXPORT' in A:   # satu .glb per Livery per kapal: LiveryHull (lambung dicat, pengganti Hull_Wood) + LiveryTrim (ornamen). Perakit: generators/ShipLivery.luau
    if r: sys.exit('GAGAL: masih ada permukaan bertumpuk')
    keep = [next(o for o in hull if o.data.materials[0] == m)] + [o for o in bpy.data.objects if o.name.startswith('Livery')]
    for o in [o for o in bpy.data.objects if o not in keep]: bpy.data.objects.remove(o)
    for o, n in zip(keep, ('LiveryHull', 'LiveryTrim')): o.name = o.data.name = n
    bpy.context.view_layer.update(); bpy.ops.outliner.orphans_purge(do_recursive=True); export(f'Livery_{NAME}_' + ('StarterShip' if S_ else 'Wavebreaker')); sys.exit()
VIEW = dict(S=dict(hero=((44, 13, -46), (0, 12, -2.5), 50, (1200, 1000)), aft=((31, 13, 44), (0, 7.5, 3), 36, (1200, 1000)), bow=((21, 8, -33), (2, 3.6, -14), 42, (1200, 800)), stern=((9, 7.5, 37), (0, 3.4, 16), 48, (1200, 800)), side=((62, 6, -2.5), (0, 3.2, -2.5), 52, (1600, 520))),
            W=dict(hero=((56, 16, -66), (0, 19, -9), 48, (1200, 1000)), aft=((42, 17, 56), (0, 12, -1), 38, (1200, 1000)), bow=((27, 9, -47), (3, 4.2, -17), 44, (1200, 800)), stern=((13, 10, 52), (0, 5.4, 19), 44, (1200, 800)), side=((80, 7, -3), (0, 5, -3), 50, (1600, 620))))[SHIP]
if BARE: iron_look()
for o in bpy.data.objects: o.hide_render = o.type == 'MESH' and not o.name.startswith(('view', 'Livery'))
for i, n in enumerate([a for a in A[4:] if a in VIEW] or VIEW):
    p, t, f, res = VIEW[n]; fn = f'livery_{SHIP}_{NAME}_{n}'
    if i == 0: shots(fn, [(p, t, f)], SEA, res, (.85, .55, .5)); os.replace(f'{SCR}/{fn}0.png', f'{SCR}/{fn}.png')
    else: sc = bpy.context.scene; cam = sc.camera; a, b = V((p[0], -p[2], p[1])), V((t[0], -t[2], t[1])); cam.location = a; cam.rotation_euler = (b - a).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = f; sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = f'{SCR}/{fn}.png'; bpy.ops.render.render(write_still=True)
