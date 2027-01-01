# Livery (cat, motif, ornamen lambung) di kapal awal (S), Wavebreaker (W), Tradewind (T), Sovereign (V), & kapal ke-5 / 6 / 7 (F / G / H). Tampilan saja. Aturan: vault Ref_Ship_Livery.
#   blender --background --python ship_livery.py -- <folder hasil> <folder kerja berisi tex2/> <starter|ironbound|navalbrass|gilded> <S|W|T|V|F|G|H> [EXPORT | nama tampak ...]
# SHIP_KITS = folder <Kapal>Kit.blend lain (bawaan: folder models).
# Cat = tekstur Hull_<set> (ship_livery_tex.py) + repaint(): muka Hull_Wood dipindah ke baris lain, sama untuk semua Livery. Ornamen = mesh Livery_Paint bertekstur Set_<set>.
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
A = sys.argv[sys.argv.index('--') + 1:]; NAME, SHIP = A[2], A[3]; BARE = NAME == 'starter'
if BARE: sys.argv[sys.argv.index('--') + 3] = 'ironbound'
from ship_sets_kit import *
P = 'Paint'; S_ = SHIP == 'S'; LD = SHIP in 'TVFGH'; BIG = SHIP in 'FGH'; SEA = -1.8; FIG_AT = (0, 5.2, -22.9 if S_ else -28.6); KS = dict(V=1.2, F=1.35, G=1.5, H=1.65).get(SHIP, 1.); SHIP_ID = dict(S='StarterShip', W='Wavebreaker', T='Tradewind', V='Sovereign', F='Ship5', G='Ship6', H='Ship7')[SHIP]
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
elif LD:   # kapal berdek bawah: ukuran pita & lis sama dengan lowerdeck_ship.py build_hull()
    os.environ['HULL'] = dict(T='3', V='4', F='5', G='6', H='7')[SHIP]
    from lowerdeck_ship_shape import *
    side = lambda z, y, s, out=0.: V(skin(z, y, s, out)) if y <= main(z) else V((s * (skin(z, main(z))[0] + out), y, lean(z, y))) if foretop(z) > main(z) else V(wall(z, y, s, out))   # dinding kabin depan kapal ke-7 tegak di atas lambung
    def aft(x, y, out=0.): return V((x, y, lean(STERN, y) + out))
    top = main; WALE = lambda z: DECK - .65 + lift(z); STRIPE = lambda z: (DECK - .40 - HB + lift(z), DECK - .92 + lift(z))
    ZR = [BOW + .4, BOW + .9] + [BOW + 1.7 + i * 1.3 for i in range(int((STERN - CORNER - BOW - 2.3) / 1.3) + 1)] + [STERN - CORNER * f for f in (1, .65, .38, .18, .03)]; STEMY = (main(BOW) - .6, min(main(BOW) - 1.9, KEEL + 1.3 * (DECK + WALL - KEEL)), DECK + 3.4) * (HULL >= 5) + (DECK + 1.6, DECK - .2, DECK - 1.8, .6); UNDER = lambda z: keel(z) + (main(z) - keel(z)) * .42; y0 = main(BOW)
    STEM = [(0, y0 + 2.5, lean(BOW, y0) - .45)] + [(0, y, lean(BOW, y) - .3) for y in STEMY]; KIT = SHIP_ID + 'Kit'; FIG_AT = FIG
else:
    from wavebreaker_cabin_shape import *
    side = lambda z, y, s, out=0.: V(skin(z, y, s, out)) if y <= main(z) else V(wall(z, y, s, out))
    def aft(x, y, out=0.): return V((x, y, lean(STERN, y) + out))
    top = main; lift = lambda z: .7 * (main(z) - DECK - WALL); ZR = [-25.6 + i * 1.3 for i in range(36)] + [20.4]; WALE = lambda z: 2.95 + lift(z)
    STRIPE = lambda z: (.70 + lift(z), 2.68 + lift(z)); UNDER = lambda z: keel(z) + (main(z) - keel(z)) * .42; y0 = main(BOW)
    STEM = [(0, y0 + 2.5, lean(BOW, y0) - .45)] + [(0, y, lean(BOW, y) - .3) for y in (5.2, 3.4, 1.8, .6)]; KIT = 'WavebreakerKit'

# ---------- rakit kapal dari model yang sudah jadi
def load(kit, names, folder=f'{HERE}/..'):
    with bpy.data.libraries.load(f'{folder}/{kit}.blend') as (a, b): b.objects = [n for n in a.objects if n in names or 'Hull*' in names and n.startswith('Hull')]
    return {o.name.split('.')[0]: o for o in b.objects if o}
def put(o, at=(0, 0, 0), ry=0.): d = bpy.data.objects.new('view', o.data); d.matrix_world = Matrix.Translation((at[0], -at[2], at[1])) @ Matrix.Rotation(ry, 4, 'Z'); bpy.context.scene.collection.objects.link(d); return d
base = load(KIT, ['Hull*', 'Barrel_Wood', 'Barrel_Metal', 'HelmBase_Wood', 'HelmWheel_Wood', 'Sail_Wood', 'Sail_Metal', 'Sail_ShipTrim', 'SideSail_Metal', 'SideSail_ShipTrim'], os.environ.get('SHIP_KITS', f'{HERE}/..'))
hull = [put(base[n]) for n in sorted(base, key=lambda n: n != 'Hull_Wood') if n.startswith('Hull')]   # Hull_Wood paling depan; HullTop_Wood (Ship5: tiang & isi kabin) tidak ikut dicat
if S_: at = dict(Helm=(0, DECK, HELM), Sail=(0, DECK, MAST), Guns=[(s * CANNON_X, DECK, CZ) for s in (-1, 1)], Barrels=[(BARREL[0], DECK + 1.8, BARREL[1])])
elif LD: at = dict(Helm=(0, TY, HELM), Sail=(0, DECK, MASTS[0][0]), Guns=[(s * CANNON_X[z], DECK, z) for z in CANNONS for s in (-1, 1)], Barrels=[(x, y + 1.8, z) for x, y, z in BARRELS])
else: at = dict(Helm=(0, ROOF, HELM), Sail=(0, DECK, MAST[0]), Guns=[(s * CANNON_X[z], DECK, z) for z in CANNONS for s in (-1, 1)], Barrels=[(x, DECK + 1.8, z) for x, z in BARRELS])
if BARE:
    build_cannon(); iron_look(); guns = [o for o in bpy.data.objects if o.name.startswith('Cannon')]; helm = [base[n] for n in base if n.startswith('Helm')]; sail = [base[n] for n in base if n.startswith(('Sail', 'SideSail'))]
else:
    kit = load(f'ShipSet_{NAME}', ['CannonBarrel_Paint', 'CannonBase_Paint', 'HelmBase_Paint', 'HelmWheel_Paint', 'CannonBarrel_Glow', 'CannonBase_Glow', 'HelmBase_Glow', 'HelmWheel_Glow', 'Figurehead_Glow'] + ([] if LD else [f'Sail{SHIP}_Glow']) + ['Figurehead_Paint', f'Scroll{SHIP}_Paint'] + ([] if LD else ['SailS_Flag', 'SailS_Paint'] if S_ else ['SailW_Flag', 'SailW_Paint', 'JibW_Jib', 'JibW_Paint']))
    if LD: kit.update({n: o for n, o in load(f'SetLD_{NAME}_{SHIP}', [f'Sail{SHIP}_Glow', f'Sail{SHIP}_Flag', f'Sail{SHIP}_Paint', f'Sail{SHIP}_Jib', f'Scroll{SHIP}_Paint'], OUT).items()})
    guns = [kit[n] for n in kit if n.startswith('Cannon')]; helm = [kit[n] for n in kit if n.startswith('Helm')]; sail = [kit[n] for n in kit if n.startswith(('Sail', 'Jib'))]
for o in helm: put(o, at['Helm'])
if not BARE:
    for n in kit:
        if n.startswith(('Figurehead', 'Scroll')): put(kit[n], FIG_AT)
for o in sail: put(o, at['Sail'])
for p in at['Guns']:
    for o in guns: put(o, p, -math.copysign(math.pi / 2, p[0]))
for p in at['Barrels']:
    for n in ('Barrel_Wood', 'Barrel_Metal'): put(base[n], p)

# ---------- cat
if LD: import lowerdeck_ship_shape as LDS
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
        out = abs(side(z, c.y, s).x) - abs(c.x); near = LD and z < BOW + 10; sideface = n.x * s > (.03 if near else .15) and abs(out) < (1.3 if near else .8 if BIG and c.y < lo else .3) and (S_ or c.y < (LDS.foretop(z) - .05 if LD and z < 0 else (TY if LD else ROOF) - .3)); back = n.z > .8 and c.z > aft(0, c.y).z - .06
        if BIG and c.z > aft(0, c.y).z - CORNER - 4 and c.y < TY - .3 and (n.x * s > .15 and abs(out) < 1.3 or n.z > .5 and c.z > aft(0, c.y).z - 1.6): back = True   # sudut buritan membulat: papannya menjauh dari kulit teoretis
        if b < 3 and (sideface or back):
            if S_: t = (c.y - keel(z)) / (sheer(z) - keel(z)); new = 2 if t > .76 else 4 if t > .52 else 1
            else: new = 2 if c.y > WALE(z) - .1 else 1
        elif not S_ and b in (3, 4) and abs(n.y) < .95 and lo - .2 < c.y < hi + .2 and (out < .1 and c.z < aft(0, c.y).z - .06 or BIG and abs(c.x) > 6 and c.z > aft(0, c.y).z - 1.5): new = 4   # F: ujung pita di sudut buritan ikut dicat
        if new != b:
            for l in f.loop_indices: uv[l].uv[1] -= (new - b) / 8
if not BARE:
    m = _hm = mat(f'Hull_{NAME}', 0)
    for o in hull:
        if o.data.name.startswith('Hull_Wood'): repaint(o); o.data.materials[0] = m

# ---------- alat ornamen
k = SK('Livery', 21); sides = (-1, 1)
def normal(z, y, s): a = side(z + .1, y, s) - side(z - .1, y, s); b = side(z, y + .1, s) - side(z, y - .1, s); n = a.cross(b).normalized(); return n if n.x * s > 0 else -n
def rivet(c, n, col, r=.17, h=.12):
    c, n = V(c), V(n).normalized(); a = n.cross(V((0, 1, 0)) if abs(n.y) < .9 else V((1, 0, 0))).normalized(); b = n.cross(a); R = lambda q, d: [c + (a * math.cos(math.pi * i / 3) + b * math.sin(math.pi * i / 3)) * q + n * d for i in range(6)]
    lo, hi = R(r, -.05), R(r * .55, h)
    for i in range(6): j = (i + 1) % 6; k.facet([lo[i], lo[j], hi[j], hi[i]], band(col), lo[i] + lo[j] - c * 2)
    k.facet(hi, band(col), n)
def strap(z, s, y0, y1, col, riv, w=.7, out=.14):   # sabuk tegak mengikuti lengkung lambung
    if SHIP in 'GH':   # lambung lebar: sabuk menaiki papan & lis yang sebenarnya, tidak tenggelam di balik pita
        n = 28; ys = [y0 + (y1 - y0) * i / n for i in range(n + 1)]; B = [max(min(.9, BUMP(z + a, y + e, s)) for a in (-w * .45, 0, w * .45) for e in (-.18, 0, .18)) for y in ys]
        sweep(k, [side(z, y, s, b + .02) for y, b in zip(ys, B)], w, .3, band(col), P, ch=.05, side=(0, 0, 1))
        for i in (1, n - 1): c = side(z, ys[i], s, B[i] + .17); rivet(c, normal(z, ys[i], s), riv)
        return
    ys = [y0 + (y1 - y0) * i / 7 for i in range(8)]; sweep(k, [side(z, y, s, out - .13) for y in ys], w, .3, band(col), P, ch=.05, side=(0, 0, 1))
    for y in (y0 + .3, y1 - .3): rivet(side(z, y, s, out), normal(z, y, s), riv)
def mould(f, col, z0, z1, h=.2, d=.24, out=.05, skip=1):   # lis memanjang di tinggi f(z); skip = pakai tiap gading ke-n (hemat segitiga)
    near = .3
    if BIG and z1 == ZE: z1 = STERN - .03; near = .04   # kulit membelok tajam di sudut buritan: lis harus sampai ke tiang sudut
    for s in sides: sweep(k, [(V(proud(z, f, s, out)) if LD else side(z, f(z), s, out)) for z in [z0] + [z for z in (sorted({*(q for q in ZR[::skip] if q < STERN - CORNER - .2), *(STERN - CORNER * i / 8 for i in range(1, 9))}) if near < .3 else ZR[::skip]) if z0 + .3 < z < z1 - near] + [z1]], d, h, band(col), P, ch=.04)
def stem(i0, i1, col, w=1.3, d=1.45): sweep(k, stem_at(i0, i1), w * KS, d, band(col), P, ch=.08, side=(1, 0, 0))
def stem_at(y1, y0_, n=5):   # titik linggi haluan menurut tinggi
    def f(y):
        for a, b in zip(STEM, STEM[1:]):
            if y >= b[1]: t = (a[1] - y) / (a[1] - b[1]); return V(a).lerp(V(b), t)
        return V(STEM[-1])
    return [f(y1 + (y0_ - y1) * i / n) for i in range(n + 1)]
YT = STEM[0][1]; ZT = STERN if LD else 17.; ZE = 16.7 if S_ else STERN - .4; ZB = -21.9 if S_ else BOW + (.12 if LD else .2)
LAD = (1, -7.8, -4.6) if S_ else (-1, LADDER - .6, LADDER + 2.8) if LD else (-1, -19.2, -15.8)   # tangga tali: jangan ditimpa
free = lambda z, s: not (s == LAD[0] and LAD[1] < z < LAD[2])
STR = (-15.5, -2.4, 11.5) if S_ else dict(W=(-18.0, -8.3, 2.6), T=(-22.6, -15.0, -5.0, 5.5), V=(-27.2, -18.2, -6.8, 5.5), F=(-36.6, -26.4, -15.9, -5.6, 4.7, 14.8), G=(-38.0, -28.5, -20.0, -11.5, -3.0, 5.5, 13.7), H=(-40.2, -28.4, -20.6, -12.8, -5.0, 2.8, 10.6))[SHIP]
def straps(col, riv, zs=STR):
    global BUMP; BUMP = planks()
    for s in sides:
        for z in zs:
            if free(z, s): strap(z, s, UNDER(z) - .6, top(z) - (.25 if S_ else .1), col, riv)
def bolts(col, y, step=2.4):
    for s in sides:
        z = ZB + 1.5
        while z < ZE - .5:
            if free(z, s): rivet(side(z, y(z), s, .30), normal(z, y(z), s), col, .15, .1)
            z += step
def balcony(col, h=.18):   # lis tipis di muka luar tepi balkon kapal ke-7; mulai sesudah balok ujung depan. Kapal tanpa balkon: tidak ada apa-apa
    if not (LD and GAL): return
    O = [V(b) for _, b in gallery()]; O = [O[0].lerp(O[1], min(.9, .55 / (O[1] - O[0]).length))] + O[1:]; N = []
    for p, q in zip(O, O[1:]): t = (q - p).normalized(); N.append(V((-t.z, 0, t.x)) if V((-t.z, 0, t.x)).dot(V((1, 0, 1))) > 0 else V((t.z, 0, -t.x)))
    N = [N[0]] + [(a + b).normalized() / max(.5, (a + b).normalized().dot(a)) for a, b in zip(N, N[1:])] + [N[-1]]; R = [p + n * .32 + V((0, -.30, 0)) for p, n in zip(O, N)]
    sweep(k, R + [V((-p.x, p.y, p.z)) for p in R[::-1] if p.x > .01], .26, h, band(col), P, ch=.04)
def nameplate(col, t=.24):
    y, w, h, o = (5.3, 5.2, 1.3, .30) if S_ else (DECK - .65 - HB / 2 + lift(STERN), 6.4 * S, 1.45 * S, .20) if LD else (1.95, 6.4, 1.45, .20)
    for q in sides: k.box(aft(0, y + q * (h / 2 + .04), o), (1, 0, 0), (0, 1, 0), w + .56, t, .5, band(col), P, ch=.05); k.box(aft(q * (w / 2 + .04), y, o), (0, 1, 0), (1, 0, 0), h, t, .46, band(col), P, ch=.05)
TILT = .26; CAP = 1.2 if SHIP in 'GH' else .6   # CAP = kenaikan terbesar ornamen di atas kulit teoretis (haluan G & H miring, jadi lebih besar)
def planks():   # permukaan papan sebenarnya: tonjol(z, y, s) = jarak papan terluar dari kulit lambung teoretis
    from mathutils.bvhtree import BVHTree
    o = next(o for o in hull if o.data.materials[0].name.startswith(('ShipWood', 'Hull_'))).data; T = BVHTree.FromPolygons([V((v.co.x, v.co.z, -v.co.y)) for v in o.vertices], [f.vertices for f in o.polygons])
    def f(z, y, s):   # G & H: z sesudah haluan condong; tanpa itu ornamen melayang di haluan
        p = side(z, y, s); h = T.ray_cast(V((s * 40, y, p.z if SHIP in 'GH' else z)), V((-s, 0, 0)))[0]; return (abs(h.x) - abs(p.x) + (TILT * (1 / max(.3, abs(normal(z, y, s).x)) - 1) if SHIP in 'GH' else 0)) if h else 0   # kulit miring: geseran menyamping menipis, jadi ditambah
    return f
def crests(col, wide, rise=.62, out=.11, z0=None, z1=None, stern=False, shapes=None):   # shapes = pengganti bentuk T, dipakai bergiliran (bawaan: ombak)
    """Puncak ombak ukiran di pita lambung: naik dari tepi bawah pita, condong ke buritan (kapal melaju). Muka depan mengikuti lengkung lambung."""
    T = [(0, 0), (.16, .05), (.32, .17), (.46, .37), (.57, .66), (.65, 1), (.71, .62), (.78, .33), (.88, .11), (1, 0)]; b = band(col)   # (bagian lebar, bagian tinggi); cekung = lekuk ombak, bukan gigi
    def comb(at, a0, a1, lo, hi, n, d, skip=lambda a: False):   # at(a, y, out) -> titik; a = posisi sepanjang pita
        w = (a1 - a0) / n
        for i in range(n):
            if skip(a0 + (i + .5) * w): continue
            Q = [(a0 + (i + u) * w, h) for u, h in (shapes[i % len(shapes)] if shapes else T)]; base = lambda a: lo(a) - .16; tip = lambda a, h: lo(a) + .1 + (hi(a) - lo(a)) * rise * h
            F = [(at(a, base(a), out), at(a, tip(a, h), out), at(a, base(a), -.12), at(a, tip(a, h), -.12)) for a, h in Q]
            n_ = 6 if SHIP in 'GH' else 1; M = [[at(a, base(a) + (tip(a, h) - base(a)) * j / n_, out) for j in range(n_ + 1)] for a, h in Q]   # G & H: muka dibagi ke atas supaya mengikuti tumpang tindih papan, tidak terpotong olehnya
            for i_, (p, q) in enumerate(zip(F, F[1:])):
                m = (p[0] + q[1]) / 2; u_, v_ = M[i_], M[i_ + 1]
                for j in range(n_): k.facet([u_[j], v_[j], v_[j + 1], u_[j + 1]], b, d(m))
                e = q[1] - p[1]; up = V((0, 1, 0)); k.facet([p[1], q[1], q[3], p[3]], b, up); k.facet([p[0], q[0], q[2], p[2]], b, -up)
            for p, s_ in ((F[0], -1), (F[-1], 1)): k.facet([p[0], p[1], p[3], p[2]], b, (F[-1][0] - F[0][0]) * s_)
    z0, z1 = z0 or ZB + 1.2, z1 or ZE + .1; bump = planks()
    def skin_(z, y, o, s):   # muka depan = di atas papan tertinggi di sekitar titik itu; belakangnya terbenam
        return side(z, y, s, o if o < 0 else o + max(0, *(min(CAP, bump(z + e, y + g, s)) for e in (-.25, 0, .25) for g in (-.2, 0, .2))))
    for s in sides: comb(lambda z, y, o, s=s: skin_(z, y, o, s), z0, z1, lambda z: STRIPE(z)[0], lambda z: STRIPE(z)[1], round((z1 - z0) / wide), lambda m, s=s: V((s, 0, 0)), lambda z, s=s: not free(z, s))
    if stern:
        lo, hi = STRIPE(ZT); x = abs(side(ZT, lo, 1).x) - .4
        for s in sides: comb(lambda a, y, o, s=s: aft(s * a, y, o + .06), .75, x, lambda a: lo, lambda a: hi, max(2, round((x - .75) / wide)), lambda m: V((0, 0, 1)))
def ramcurls(col, step, hgt=.80, out=.11, z0=None, z1=None, stern=False):
    """Pasangan tanduk domba ukiran dangkal di pita lambung: dua gulungan tumbuh dari satu pangkal, membuka ke kiri & kanan."""
    b = band(col); bump = planks(); z0, z1 = z0 or ZB + 1.2, z1 or ZE + .1; n = 16; H = []
    for i in range(n + 1):   # tanduk satuan: (menyamping, naik) dalam tinggi pita; pangkal di bawah tengah, melengkung keluar lalu menggulung ke dalam
        t = i / n; a = math.radians(196 - 455 * t); r = .40 * (1 - t) + .09; H.append((.56 + r * 1.12 * math.cos(a), .56 + r * math.sin(a), .165 * (1 - .78 * t)))
    H = [(.085, .0, .09), (.10, .24, .15)] + H[1:]
    def pair(at, c, lo, hi, d, hgt=hgt):   # at(a, y, out) -> titik
        h = (hi - lo) * hgt; y0 = lo + (hi - lo) * (1 - hgt) / 2
        for s_ in (-1, 1):
            R = []
            for i, (x, y, w) in enumerate(H):
                u, v = H[max(i - 1, 0)], H[min(i + 1, len(H) - 1)]; dx, dy = v[0] - u[0], v[1] - u[1]; m = math.hypot(dx, dy); nx, ny = -dy / m * w, dx / m * w
                R.append([at(c + s_ * (x + q * nx) * h, y0 + (y + q * ny) * h, o) for q, o in ((1.15, -.12), (0, out + .10), (-1.15, -.12))])   # punggung tengah lebih tinggi = tanduk membulat
            for p, q in zip(R, R[1:]):
                m = sum(p + q, V((0, 0, 0))) / 6 - d(p[1]) * .4
                for j in range(2): e = [p[j], q[j], q[j + 1], p[j + 1]]; k.facet(e, b, sum(e, V((0, 0, 0))) / 4 - m)
            for e, f in ((R[0], R[1]), (R[-1], R[-2])): k.facet(e, b, e[1] - f[1])
    def skin_(z, y, o, s): return side(z, y, s, o if o < 0 else o + max(0, *(min(CAP, bump(z + e, y + g, s)) for e in (-.2, 0, .2) for g in (-.15, 0, .15))))
    N = round((z1 - z0) / step); w = (z1 - z0) / N
    for s in sides:
        for i in range(N):
            z = z0 + (i + .5) * w; lo, hi = STRIPE(z)
            if all(free(z + e, s) for e in (-1.1, 0, 1.1)): pair(lambda a, y, o, s=s: skin_(a, y, o, s), z, lo, hi, lambda p, s=s: V((s, 0, 0)))
    if stern:
        lo, hi = STRIPE(ZT); x = abs(side(ZT, lo, 1).x)
        for s in sides: pair(lambda a, y, o: aft(a, y, o + .06), s * (x + 1.0) / 2, lo, hi, lambda p: V((0, 0, 1)), .50)
# ---------- tiga tingkat Bridging
# Sengaja sederhana (user 2026-12-31): cat penuh, ukiran, jendela meriam, & puncak emas disimpan untuk set tematik.
def ironbound(): straps('iron_forged', 'iron_rivet'); stem(YT - 2.6, YT - 3.2, 'iron_forged')
def navalbrass(): mould(lambda z: WALE(z) + .42, 'bronze', ZB, ZE, .18); stem(YT - 2.6, YT - 3.2, 'bronze'); balcony('bronze', .14)
def gilded(): mould(lambda z: WALE(z) + .42, 'gold_satin', ZB, ZE, .18); stem(YT - 2.6, YT - 3.2, 'gold_satin'); balcony('gold_satin', .14); nameplate('gold_satin', .18)
# ---------- set tematik (boleh cat penuh & motif)
def marlin():
    crests('navy', 3.1 if S_ else 3.3 * KS, stern=S_); mould(lambda z: WALE(z) + .42, 'steel', ZB, ZE, .2); bolts('steel', lambda z: WALE(z) - .02, 4.8)
    stem(YT - 2.6, YT - 3.2, 'steel'); balcony('steel'); nameplate('steel', .2)
def ram():
    ramcurls('umber_dark', 4.3 if S_ else 4.6 * KS, stern=S_); mould(lambda z: WALE(z) + .42, 'brass_old', ZB, ZE, .2); mould(lambda z: WALE(z) + .64, 'umber_dark', ZB, ZE, .24, .16, .03); bolts('brass_old', lambda z: WALE(z) - .02, 4.8)
    stem(YT - 2.6, YT - 3.2, 'brass_old'); balcony('brass_old'); nameplate('umber_dark', .24)   # garis gelap memisahkan kuningan dari cat oker
def shells(col, wide, out=.12, stern=False):   # satu warna: bingkai perunggu di tiap sisik terlalu mewah
    """Deret sisik tempurung segi enam di tengah pita lambung, sudutnya bertemu; tepi miring & muka menggembung tipis, mengikuti papan."""
    bump = planks(); z0, z1 = ZB + 1.2, ZE + .1; n = round((z1 - z0) / wide); w = (z1 - z0) / n; H = [(math.cos(math.pi * i / 3), math.sin(math.pi * i / 3)) for i in range(6)]
    def skin_(z, y, s): return side(z, y, s, out + max(0, *(min(CAP, bump(z + e, y + g, s)) for e in (-.25, 0, .25) for g in (-.2, 0, .2))))
    def one(at, a, lo, hi, d, b):   # at(a, y) -> titik di atas papan; tinggi sisik mengikuti lebar pita
        r = w * .47; c = (lo(a) + hi(a)) / 2; h = lambda q: (hi(q) - lo(q)) * .40 / .866
        def ring(g, o): P = [at(a + r * g * x, (lo(a + r * g * x) + hi(a + r * g * x)) / 2 + h(a + r * g * x) * g * y) for x, y in H]; return [p + d * o for p in P]
        A, B, top = ring(1, -.30), ring(.94, 0), at(a, c) + d * .12; o = top - d * 2
        for i in range(6): j = (i + 1) % 6; k.facet([A[i], A[j], B[j], B[i]], band(col), (B[i] + B[j]) / 2 - top + d * .02); k.facet([B[i], B[j], top], band(col), d)
    for s in sides:
        for i in range(n):
            a = z0 + (i + .5) * w
            if free(a, s): one(lambda z, y, s=s: skin_(z, y, s), a, lambda z: STRIPE(z)[0], lambda z: STRIPE(z)[1], V((s, 0, 0)), s)
    if stern:
        lo, hi = STRIPE(ZT); x = abs(side(ZT, lo, 1).x) - .4; m = max(1, int((x - .75) / w))
        for s in sides:
            for i in range(m): one(lambda a, y: aft(a, y, .17), s * (.75 + (x - .75) * (i + .5) / m), lambda a: lo, lambda a: hi, V((0, 0, 1)), 1)
def turtle():
    shells('sea_green', 1.9 if S_ else 2.1 * KS, stern=S_); mould(lambda z: WALE(z) + .42, 'shell_bronze', ZB, ZE, .2); bolts('shell_bronze', lambda z: WALE(z) - .02, 4.8)
    stem(YT - 2.6, YT - 3.2, 'shell_bronze'); balcony('shell_bronze'); nameplate('shell_bronze', .2)
def shark():   # celah gelap runcing dari bawah menyisakan deretan gigi gading yang menggantung dari satu garis gusi merah tua
    gap = lambda h, c: [(0, 0), (c * .55, .42 * h), (c, h), (1 - (1 - c) * .55, .42 * h), (1, 0)]
    crests('shark_deep', 1.95 if S_ else 2.2 * KS, rise=.80, stern=S_, shapes=[gap(1., .5), gap(.84, .46), gap(.94, .54), gap(.78, .5)])
    mould(lambda z: STRIPE(z)[1] - (.24 if S_ else .20), 'shark_red', ZB + .3, ZE, .17, .34, .08)
    mould(lambda z: WALE(z) + .42, 'shark_steel', ZB, ZE, .2); bolts('shark_steel', lambda z: WALE(z) - .02, 4.8)
    stem(YT - 2.6, YT - 3.2, 'shark_steel'); balcony('shark_steel'); nameplate('shark_steel', .2)
def manes(col, step, out=.07, stern=False):
    """Surai singa mengalir ke buritan: ikal S besar & kecil berselang, tumbuh bersambung dari tepi bawah pita, meruncing, berpunggung rendah."""
    b = band(col); bump = planks(); z0, z1 = ZB + 1.2, ZE - .1; N = round((z1 - z0) / step); w = (z1 - z0) / (N + .28)
    BIG = [((0, 0), (.50, 0)), ((.07, .30), (.50, .20)), ((.24, .58), (.60, .40)), ((.55, .75), (.80, .56)), ((.90, .82), (1.02, .70)), ((1.28, .90), (1.28, .90))]   # (tepi depan, tepi belakang) dalam (langkah, tinggi pita)
    LOW = [((.50, 0), (.97, 0)), ((.59, .17), (.92, .13)), ((.74, .31), (.93, .23)), ((.93, .42), (1.01, .36)), ((1.12, .55), (1.12, .55))]
    def lock(at, c, S, g, d, lo, hi, n):   # at(a, y, out) -> titik; g = arah buritan; n = jumlah ruas
        def pt(t, j):   # Catmull-Rom supaya tepinya melengkung, bukan patah
            x = t * (len(S) - 1); i = min(int(x), len(S) - 2); u = x - i; p = [S[max(0, min(len(S) - 1, i + e))][j] for e in (-1, 0, 1, 2)]
            return [.5 * (2 * p[1][q] + (p[2][q] - p[0][q]) * u + (2 * p[0][q] - 5 * p[1][q] + 4 * p[2][q] - p[3][q]) * u * u + (3 * p[1][q] - p[0][q] - 3 * p[2][q] + p[3][q]) * u ** 3) for q in (0, 1)]
        M = lambda x, y, o: at(c + g * x * w, lo(c + g * x * w) + .10 + (hi(c + g * x * w) - lo(c + g * x * w) - .10) * y, o); R = []   # +.10 = tumbuh dari atas lis bawah, jangan menutupinya
        for i in range(n + 1):
            f, r = pt(i / n, 0), pt(i / n, 1); m = [f[q] * .55 + r[q] * .45 for q in (0, 1)]; h = out + .13 * (1 - i / n) ** .5; R.append([M(*f, -.12), M(*f, out), M(*m, h), M(*r, out), M(*r, -.12)])
        for i, (p, q) in enumerate(zip(R, R[1:])):
            c_ = (p[0] + p[4] + q[0] + q[4]) / 4 - d * .6
            for j in range(4):
                for e in ([p[j], q[j], q[j + 1]], [p[j], q[j + 1], p[j + 1]]):
                    if (e[1] - e[0]).cross(e[2] - e[0]).length > 1e-4: k.facet(e, b, d if j in (1, 2) else sum(e, V((0, 0, 0))) / 3 - c_)
    def skin_(z, y, o, s): return side(z, y, s, o if o < 0 else o + max(0, *(min(CAP, bump(z + e, y + g, s)) for e in (-.2, 0, .2) for g in (-.15, 0, .15))))
    def row(at, c, n, g, d, lo, hi, ok=lambda a: True):
        for i in range(n):
            for S, m in ((BIG, 7), (LOW, 5)):
                a0, a1 = S[0][0][0], S[-1][0][0]
                if all(ok(c + g * w * (i + a0 + (a1 - a0) * q / 6)) for q in range(7)): lock(at, c + g * w * i, S, g, d, lo, hi, m)
    for s in sides: row(lambda a, y, o, s=s: skin_(a, y, o, s), z0, N, 1, V((s, 0, 0)), lambda a: STRIPE(a)[0], lambda a: STRIPE(a)[1], lambda a, s=s: free(a, s))
    if stern:
        lo, hi = STRIPE(ZT); x = abs(side(ZT, lo, 1).x) - .4; w = (x - .4) / 1.28
        for s in sides: row(lambda a, y, o: aft(a, y, o + .06), s * .4, 1, s, V((0, 0, 1)), lambda a: lo, lambda a: hi)
LOW = (.14, .04)   # lis bawah (keluar, naik) di kapal ke-6 & ke-7; kapal lain -.02
def lion():
    manes('lion_maroon', 4.4 if S_ else 4.8 * KS, .09 if SHIP == 'G' else .07, stern=S_); mould(lambda z: WALE(z) + .42, 'lion_gold', ZB, ZE, .22, skip=1 if SHIP in 'GH' else 2); mould(lambda z: STRIPE(z)[0] + (LOW[1] if SHIP in 'GH' else -.02), 'lion_gold', ZB, ZE, .15, .2 if S_ else .3, .03 if S_ else LOW[0] if SHIP in 'GH' else .14, skip=2); bolts('lion_gold', lambda z: WALE(z) - .02, 4.8)
    stem(YT - 2.6, YT - 3.2, 'lion_gold'); balcony('lion_gold'); nameplate('lion_gold', .2)
def feathers(col, tip, cover, step, out=.10, z0=None):
    """Hamparan bulu sayap menerus di pita, menyapu ke buritan: baris bulu terbang lebar saling menindih seperti genting + jalur bulu penutup di tepi atas. step = jarak antarbulu, z0 = mulai."""
    bump = planks(); z0 = z0 or ZB + 1.2
    def B(z, s, lo, hi): return max(0, *(min(CAP, bump(z + e, lo(z) + (hi(z) - lo(z)) * h, s)) for e in (-.2, 0, .2) for h in (.1, .3, .5, .7, .9)))   # papan terluar setinggi pita: satu angka per z supaya tindihan tetap rata
    def slab(at, a0, end, L, h0, h1, wd, o, rise, c0, c1, lo, hi, d, g, cap):   # satu bulu: tepi atas rendah (tertindih tetangga di belakangnya), punggung, tepi bawah terangkat; end = batas a (dipotong lurus)
        A = lambda a: min(a * g, end) * g; H = hi(a0) - lo(a0); m = math.hypot(L, (h0 - h1) * H); nx, ny = g * (h0 - h1) * H / m, L / m; R = []
        def pt(t, q, z): a = A(a0 + g * L * t + nx * q * wd); return at(a, min(hi(a) + .02, lo(a) + (h0 + (h1 - h0) * t) * (hi(a) - lo(a)) + ny * q * wd), z if z < 0 else z * min(1, (end - a * g) / .5) - .12 * (a * g > end - .01))   # menipis masuk ke papan di batasnya
        for t, u, l in ((0, .5, .5), (.68, .5, .5), (.86, .42, .30)): R.append([pt(t, u, o), pt(t, -.12, o + rise * .82), pt(t, -l, o + rise), pt(t, -l, -.12)])
        e = [pt(1, .16, o + rise * .5), pt(1, .16, -.12)]; dn = V((0, -1, 0))
        for i, (p, q) in enumerate(zip(R, R[1:])):
            for j, n in ((0, d), (1, d), (2, dn)): k.facet([p[j], q[j], q[j + 1], p[j + 1]], band(c1 if i else c0), n)
        r = R[-1]; k.facet([r[0], r[1], e[0]], band(c1), d); k.facet([r[1], r[2], e[0]], band(c1), d); k.facet([r[2], r[3], e[1], e[0]], band(c1), dn)
        if cap: k.facet(R[0], band(c0), R[0][1] - R[1][1])
    def run(at, a0, a1, lo, hi, d, g=1):   # a0..a1 = bentang pangkal bulu menurut arah sapuan
        n = max(1, round((a1 - a0) / step)); w = (a1 - a0) / n
        for i in range(n):
            a = g * (a0 + i * w); H = hi(a) - lo(a); slab(at, a, a1, step * 1.8, .92, .28, H * .46, out, .24, col, tip, lo, hi, d, g, i == 0)
            slab(at, a - g * .1, a1, step * (1.12 if SHIP in 'GH' else 1.3), 1., .90, H * .26, out + .24, .14, cover, cover, lo, hi, d, g, True)
    lo, hi = (lambda a: STRIPE(a)[0]), (lambda a: STRIPE(a)[1])
    for s in sides:
        at = lambda a, y, o, s=s: side(a, y, s, o if o < 0 else o + B(a, s, lo, hi))
        for a0, a1 in ([(z0, LAD[1]), (LAD[2], ZE + .1)] if s == LAD[0] else [(z0, ZE + .1)]):
            if a1 - a0 > step * 2: run(at, a0, a1, lo, hi, V((s, 0, 0)))
def eagle():   # buritan dibiarkan pita polos: motifnya tertutup daun kemudi
    feathers('eagle_soot', 'eagle_brass', 'eagle_char', 1.6 if S_ else 1.9 * KS, z0=-19.4 if S_ else BOW + (2.0 if SHIP == 'F' else 1.7)); mould(lambda z: WALE(z) + .42, 'eagle_brass', ZB, ZE, .22); bolts('eagle_brass', lambda z: WALE(z) - .02, 4.8)
    stem(YT - 2.6, YT - 3.2, 'eagle_brass'); balcony('eagle_brass'); nameplate('eagle_brass', .2)
def embers(stern=False):
    """Retakan bara bersambung di sepanjang pita, bercabang, tepinya hangus; menonjol tipis di atas papan."""
    bump = planks(); z0, z1 = ZB + 1.2, ZE - .2; n = round((z1 - z0) / (6.2 if S_ else 6.8 * KS)); w = (z1 - z0) / n; kw = 1 if S_ else KS ** .6
    def skin_(z, y, s): return side(z, y, s, (.12 if SHIP in 'GH' else .03) + max(0, *(min(CAP, bump(z + e, y + g, s)) for e in (-.2, 0, .2) for g in (-.15, 0, .15))))
    for s in sides:
        for i in range(n):
            a = z0 + i * w; lo, hi = STRIPE(a + w / 2); H = hi - lo
            def at(u, v, a=a, s=s):
                z = max(ZB + .3, min(ZE, a + u)); lo, hi = STRIPE(z); y = max(lo - .1, min(hi + .25, (lo + hi) / 2 + v)); return (skin_(z, y, s), normal(z, y, s)) if free(z, s) else None
            cracks(k, at, fissure((240 if SHIP == 'H' else 200) + i * 2 + (s > 0), w * 1.02, H * .30, .115 * kw, 8, 4), h=.09, lip='bull_dark', seg=.45)
    if stern:
        lo, hi = STRIPE(ZT)
        for s in sides: x = abs(side(ZT, lo, 1).x) - .5; cracks(k, lambda u, v, s=s: (aft(s * (.8 + u), max(lo, min(hi + .2, (lo + hi) / 2 + v)), .10), V((0, 0, 1))), fissure(300 + s, x - .8, (hi - lo) * .28, .10, 5, 3), h=.09, lip='bull_dark', seg=.4)
def bull():
    embers(stern=S_); mould(lambda z: WALE(z) + .42, 'bull_iron', ZB, ZE, .24); bolts('bull_bronze', lambda z: WALE(z) - .02, 4.8)
    stem(YT - 2.6, YT - 3.2, 'bull_iron'); balcony('bull_iron'); nameplate('bull_iron', .2)
def windows(step, stern=False):
    """Deret jendela lancip berkaca menyala di pita: bingkai kuningan tebal, kaca masuk ke dalam, satu palang tegak."""
    bump = planks(); z0, z1 = ZB + (3.4 if S_ else 1.3), ZE - .1; n = round((z1 - z0) / step); w = (z1 - z0) / n; b = band('lan_brass'); g = band('amber')
    O = [(-1, 0), (1, 0), (1, .56), (.80, .76), (.45, .91), (0, 1), (-.45, .91), (-.80, .76), (-1, .56)]
    def one(at, a, lo, hi, d):   # at(a, y, out) -> titik
        H = (hi - lo) * .80; y0 = lo + (hi - lo) * .10; r = H * .36; t = min(.16, H * .13); P = lambda x, y, o: at(a + x, y0 + y, o)
        A = [(x * r, y * H) for x, y in O]; I = [(x * (r - t), t + y * (H - 2.3 * t)) for x, y in O]; c = P(0, H / 2, .15)
        for i in range(len(O)):
            j = (i + 1) % len(O); q = lambda R, i, o: P(*R[i], o); m = (q(A, i, .15) + q(A, j, .15)) / 2
            k.facet([q(A, i, .26), q(A, j, .26), q(I, j, .30), q(I, i, .30)], b, d); k.facet([q(A, i, -.15), q(A, j, -.15), q(A, j, .26), q(A, i, .26)], b, m - c); k.facet([q(I, i, .13), q(I, j, .13), q(I, j, .30), q(I, i, .30)], b, c - m)
            k.facet([q(I, i, .14), q(I, j, .14), P(0, H * .48, .14)], g, d)
        k.beam(P(0, t, .17), P(0, H - 1.4 * t, .17), .24, .45 * t, b, P_, w=d, ch=.01)
    for s in sides:
        for i in range(n):
            a = z0 + (i + .5) * w; lo, hi = STRIPE(a)
            if not all(free(a + e, s) for e in (-.7, .7)): continue
            B = max(0, *(min(CAP, bump(a + e, lo + (hi - lo) * h, s)) for e in (-.5, -.25, 0, .25, .5) for h in (.1, .3, .5, .7, .9)))   # satu angka per jendela supaya kacanya rata
            one(lambda z, y, o, s=s: side(z, y, s, o if o < 0 else o + B), a, lo, hi, normal(a, (lo + hi) / 2, s))
            e = a + w / 2; l, h = STRIPE(e)
            if i < n - 1 and free(e, s): y = (l + h) / 2; rivet(side(e, y, s, max(0, min(CAP, bump(e, y, s))) + .03), normal(e, y, s), 'lan_brass', .17, .13)
    if stern:
        lo, hi = STRIPE(ZT); x = abs(side(ZT, lo, 1).x) - .5
        for s in sides:
            for i in range(2): one(lambda a, y, o: aft(a, y, o + .05), s * (1.1 + (x - 1.1) * (i + .5) / 2), lo, hi, V((0, 0, 1)))
P_ = P
def lantern():
    windows(2.5 if S_ else 2.9 * KS, stern=S_); mould(lambda z: WALE(z) + .42, 'lan_brass', ZB, ZE, .22, skip=1 if SHIP in 'GH' else 2); mould(lambda z: STRIPE(z)[0] + (LOW[1] if SHIP in 'GH' else -.02), 'lan_brass', ZB, ZE, .15, .2 if S_ else .3, .03 if S_ else LOW[0] if SHIP in 'GH' else .14, skip=2); bolts('lan_brass', lambda z: WALE(z) - .02, 4.8)
    stem(YT - 2.6, YT - 3.2, 'lan_brass'); balcony('lan_brass'); nameplate('lan_brass', .2)
if not BARE:
    globals()[NAME](); k.done(); print('LIVERY tris', tris('Livery'))
    for o in [o for o in bpy.data.objects if o.name.startswith('Livery')]: r, _ = checks(('Livery',), stop=False); print('ZFIGHT', len(r)); break
    if BIG:   # ornamen terhadap lambung kit: tidak boleh sebidang dengan papan, siku, kusen, atau tepi balkon
        import zfight as Z_; bpy.context.view_layer.update(); liv = [o for o in bpy.data.objects if o.name.startswith('Livery')]; q = [x for x in Z_.zfind(liv + hull) if ('Livery' in x[0]) != ('Livery' in x[1])]
        print('ZHULL', len(q), *[f'| {x[2]:.3f} luas {x[3]:.2f} di ({x[4].x:.1f}, {x[4].z:.1f}, {-x[4].y:.1f}) arah ({x[5].x:.1f}, {x[5].z:.1f}, {-x[5].y:.1f})' for x in sorted(q, key=lambda x: -x[3])[:8]])

if 'EXPORT' in A:   # satu .glb per Livery per kapal: LiveryHull (lambung dicat, pengganti Hull_Wood) + LiveryTrim (ornamen). Perakit: generators/ShipLivery.luau
    if r or SHIP in 'GH' and q: sys.exit('GAGAL: masih ada permukaan bertumpuk')
    keep = [next(o for o in hull if o.data.materials[0] == m)] + [bpy.data.objects[n] for n in ('Livery_Paint', 'Livery_Glow') if n in bpy.data.objects]
    for o in [o for o in bpy.data.objects if o not in keep]: bpy.data.objects.remove(o)
    for o, n in zip(keep, ('LiveryHull', 'LiveryTrim', 'LiveryGlow')): o.name = o.data.name = n
    bpy.context.view_layer.update(); bpy.ops.outliner.orphans_purge(do_recursive=True); export(f'Livery_{NAME}_' + SHIP_ID); sys.exit()
VIEW = dict(S=dict(hero=((44, 13, -46), (0, 12, -2.5), 50, (1200, 1000)), aft=((31, 13, 44), (0, 7.5, 3), 36, (1200, 1000)), bow=((21, 8, -33), (2, 3.6, -14), 42, (1200, 800)), stern=((9, 7.5, 37), (0, 3.4, 16), 48, (1200, 800)), side=((62, 6, -2.5), (0, 3.2, -2.5), 52, (1600, 520))),
            W=dict(hero=((56, 16, -66), (0, 19, -9), 48, (1200, 1000)), aft=((42, 17, 56), (0, 12, -1), 38, (1200, 1000)), bow=((27, 9, -47), (3, 4.2, -17), 44, (1200, 800)), stern=((13, 10, 52), (0, 5.4, 19), 44, (1200, 800)), side=((80, 7, -3), (0, 5, -3), 50, (1600, 620)))).get(SHIP)
if LD:   # sudut Wavebreaker, dijauhkan menurut panjang lambungnya
    e = (STERN - BOW) / 46.5; p = lambda x, y, z: (x * e, y * e, z * e)
    VIEW = dict(hero=(p(56, 16, -66), p(0, 19, -9), 48, (1200, 1000)), aft=(p(42, 17, 56), p(0, 12, -1), 38, (1200, 1000)), bow=(p(27, 9, -47), p(3, 4.2, -17), 44, (1200, 800)), stern=(p(13, 10, 52), p(0, 5.4, 19), 44, (1200, 800)), side=(p(80, 7, -3), p(0, 5, -3), 50, (1600, 620)),
                port=(p(-52, 15, -40), p(0, 4, -4), 44, (1200, 800)), nose=(p(13, 6, -36), p(1, 3.2, -24.5), 50, (1200, 800)))
    if BIG: VIEW.update(quarter=((46, 15, STERN + 20), (10, 9, STERN - 12), 50, (1200, 900)), under=((34, 3, STERN + 16), (11, 11, STERN - 6), 45, (1200, 800)), fore=((40, 17, BOW - 8), (10, 10, BOW + 16), 46, (1200, 800)))   # kabin dua tingkat & balkon, siku balkon dari bawah, kabin depan
if BARE: iron_look()
for o in bpy.data.objects: o.hide_render = o.type == 'MESH' and not o.name.startswith(('view', 'Livery'))
for i, n in enumerate([a for a in A[4:] if a in VIEW] or VIEW):
    p, t, f, res = VIEW[n]; fn = f'livery_{SHIP}_{NAME}_{n}'
    if i == 0: shots(fn, [(p, t, f)], SEA, res, (.85, .55, .5)); os.replace(f'{SCR}/{fn}0.png', f'{SCR}/{fn}.png')
    else: sc = bpy.context.scene; cam = sc.camera; a, b = V((p[0], -p[2], p[1])), V((t[0], -t[2], t[1])); cam.location = a; cam.rotation_euler = (b - a).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = f; sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = f'{SCR}/{fn}.png'; bpy.ops.render.render(write_still=True)
