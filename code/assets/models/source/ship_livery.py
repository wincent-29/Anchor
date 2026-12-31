# Livery (cat, motif, ornamen lambung) tiga tingkat Bridging di kapal awal (S) & Wavebreaker (W). Tampilan saja. Aturan: vault Ref_Ship_Livery.
#   blender --background --python ship_livery.py -- <folder hasil> <folder kerja berisi tex2/> <starter|ironbound|navalbrass|gilded> <S|W> [nama tampak ...]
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
    kit = load(f'ShipSet_{NAME}', ['CannonBarrel_Paint', 'CannonBase_Paint', 'HelmBase_Paint', 'HelmWheel_Paint'] + (['SailS_Flag', 'SailS_Paint'] if S_ else ['SailW_Flag', 'SailW_Paint', 'JibW_Jib', 'JibW_Paint']))
    guns = [kit[n] for n in kit if n.startswith('Cannon')]; helm = [kit[n] for n in kit if n.startswith('Helm')]; sail = [kit[n] for n in kit if n.startswith(('Sail', 'Jib'))]
for o in helm: put(o, at['Helm'])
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
def ribbon(F, pts, w, h, col):   # pita ukir berpunggung di permukaan F(u, v, out); w = lebar tiap titik
    R = []
    for i, (u, v) in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]; du, dv = b[0] - a[0], b[1] - a[1]; L = math.hypot(du, dv) or 1; n = (-dv / L * w[i] / 2, du / L * w[i] / 2)
        l, r = (u + n[0], v + n[1]), (u - n[0], v - n[1]); R.append([F(*l, -.08), F(*l, h * .45), F(u, v, h), F(*r, h * .45), F(*r, -.08)])
    for A_, B_ in zip(R, R[1:]):
        c = (A_[0] + A_[4] + B_[0] + B_[4]) / 4
        for i in range(4): q = [A_[i], A_[i + 1], B_[i + 1], B_[i]]; k.facet(q, band(col), sum(q, V((0, 0, 0))) / 4 - c)
    for E, o in ((R[0], R[1]), (R[-1], R[-2])): k.facet(E, band(col), E[2] - o[2])
def curl(c, r, a0, sg, turns=1.25, n=18, tail=()):   # volut: masuk melingkar ke pusat
    return list(tail) + [(c[0] + math.cos(a0 + sg * turns * 2 * math.pi * i / n) * r * (1 - .82 * i / n), c[1] + math.sin(a0 + sg * turns * 2 * math.pi * i / n) * r * (1 - .82 * i / n)) for i in range(n + 1)]
def vine(F, L, H, n, col, h=.26):   # sulur besar: batang bergelombang, satu volut + satu daun per gelombang. u 0..L, v -H/2..H/2, pangkal tebal di u=0
    A_ = H * .2; D = L / n; wave = lambda u: A_ * math.sin(u / D * math.pi); M = n * 8
    ribbon(F, [(L * i / M, wave(L * i / M)) for i in range(M + 1)], [H * (.25 - .17 * i / M) for i in range(M + 1)], h, col)
    for i in range(n):
        sg = 1 if i % 2 == 0 else -1; q = 1 - .22 * i / n; r = H * .3 * q; u = D * (i + .56); c = (u, -sg * (H * .47 - r)); a0 = math.pi * .8 * sg; N = 16
        C = curl(c, r, a0, sg, 1.15, N); u0 = D * (i + .02); st = (u0, wave(u0)); mid = ((st[0] + C[0][0]) / 2 - D * .02, (st[1] + C[0][1]) / 2 - sg * H * .05)
        ribbon(F, [st, mid] + C, [H * .1, H * .15 * q] + [H * (.17 - .06 * t / N) * q for t in range(N + 1)], h * .92, col)
        p = (D * (i + .42), wave(D * (i + .42))); e = (p[0] + D * .5, p[1] + sg * H * .24); ribbon(F, [p, (p[0] + D * .14, p[1] + sg * H * .17), (p[0] + D * .33, p[1] + sg * H * .24), e], [H * .06, H * .2 * q, H * .13 * q, H * .02], h * .8, col)
def port(z, s, frame, w=1.5, h=1.08):   # jendela meriam semu: papan gelap berbingkai
    lo, hi = STRIPE(z); y = (lo + hi) / 2; a = (side(z + .4, y, s) - side(z - .4, y, s)).normalized(); u = (side(z, y + .3, s) - side(z, y - .3, s)).normalized(); c = side(z, y, s, 0); d = normal(z, y, s) * (.0 if S_ else .16)
    k.box(c + d, a, u, w, h, .36, band('black'), P, ch=.04)
    for q in sides: k.box(c + d + u * q * (h / 2 + .06), a, u, w + .44, .2, .56, band(frame), P, ch=.04); k.box(c + d + a * q * (w / 2 + .06), u, a, h, .2, .52, band(frame), P, ch=.04)
def stem(i0, i1, col, w=1.3, d=1.45): sweep(k, [V(STEM[0]).lerp(V(STEM[-1]), 0) if False else p for p in stem_at(i0, i1)], w, d, band(col), P, ch=.08, side=(1, 0, 0))
def stem_at(y1, y0_, n=5):   # titik linggi haluan menurut tinggi
    def f(y):
        for a, b in zip(STEM, STEM[1:]):
            if y >= b[1]: t = (a[1] - y) / (a[1] - b[1]); return V(a).lerp(V(b), t)
        return V(STEM[-1])
    return [f(y1 + (y0_ - y1) * i / n) for i in range(n + 1)]
YT = STEM[0][1]; ZE = 16.7 if S_ else 20.1; ZB = -21.9 if S_ else -25.8
LAD = (1, -7.8, -4.6) if S_ else (-1, -19.2, -15.8)   # tangga tali: jangan ditimpa
free = lambda z, s: not (s == LAD[0] and LAD[1] < z < LAD[2])
STR = (-17.5, -12.5, -2.4, 9.6, 14.6) if S_ else (-21.5, -14.6, -8.3, .6, 6.0)
PORTS = (-15.0, -10.4, -5.6, -.8, 4.0, 8.8, 13.4) if S_ else (-20.0, -14.2, -8.4, -2.6, 3.2, 11.4, 16.4)
def cap(col, h):   # tutup linggi haluan + puncak limas
    stem(YT - .02, YT - h, col); c = V(STEM[0]); T = [c + V((x * .8, .12, z * .86)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; Bt = [p - V((0, .3, 0)) for p in T]; top_ = c + V((0, .75, 0))
    for i in range(4): j = (i + 1) % 4; m_ = (T[i] + T[j]) / 2 - c; k.facet([T[i], T[j], top_], band(col), m_ + V((0, .5, 0))); m_.y = 0; k.facet([Bt[i], Bt[j], T[j], T[i]], band(col), m_)
    k.facet(Bt, band(col), V((0, -1, 0)))
def windows(col):   # bingkai emas di luar kusen jendela kabin (Wavebreaker)
    if S_: return
    y0_, y1_ = DECK + 2.8, DECK + 5.4
    for s in sides:
        for y in (y0_ - .45, y1_ + .45): sweep(k, [side(z, y, s, .3) for z in (10.7, 13.6, 16.5)], 1., .26, band(col), P, ch=.04)
    for y in (y0_ - .45, y1_ + .55): k.beam(aft(-4.7, y, .3), aft(4.7, y, .3), .26, 1., band(col), P, w=(0, 1, 0), ch=.04)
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
def corners(col, riv):   # gelang logam yang memeluk tiang sudut buritan
    for s in sides:
        for y in ((5.0, 3.0, 1.0) if S_ else (9.3, 4.35, 1.75)):
            z0 = 17.12 if S_ else aft(0, y).z; x = abs(side(16.9 if S_ else STERN - .1, y, s).x); o = .5 if S_ else .42
            k.box((s * (x + o - .6), y, z0 + o - .6), (1, 0, 0), (0, 0, 1), 1.2, 1.2, .6, band(col), P, ch=.06); rivet((s * (x + o - .6), y, z0 + o), (0, 0, 1), riv, .18, .12); rivet((s * (x + o), y, z0 + o - .6), (s, 0, 0), riv, .18, .12)
def sternvine(col):
    y, x0, L, H = (2.75, 1.05, 3.45, 2.1) if S_ else (4.35, .35, 7.3, 2.0)
    for s in sides: vine(lambda u, v, o: aft(s * (x0 + u), y + v, o), L, H, 2 if S_ else 3, col)

# ---------- tiga tingkat
def ironbound():
    straps('iron_forged', 'iron_rivet'); corners('iron_forged', 'iron_rivet'); bolts('iron_rivet', WALE)
    for a, b in ((YT - .4, YT - 1.1), (YT - 2.6, YT - 3.2), (1.9, 1.3)): stem(a, b, 'iron_forged')
    nameplate('iron_dark')
def navalbrass():
    mould(lambda z: WALE(z) + .42, 'brass', ZB, ZE); mould(lambda z: STRIPE(z)[0] - (.02 if S_ else -.12), 'brass', ZB, ZE, out=.05 if S_ else .32)
    for s in sides:
        for z in PORTS:
            if free(z, s): port(z, s, 'brass')
    corners('brass', 'bronze'); cap('brass', 1.1); stem(YT - 2.6, YT - 3.1, 'brass'); nameplate('brass')
def gilded():
    for o in (.42, ): mould(lambda z: WALE(z) + o, 'gold_plate', ZB, ZE, .24)
    lo = lambda z: STRIPE(z)[0] - (.02 if S_ else -.12); mould(lo, 'gold_plate', ZB, ZE, .24, out=.05 if S_ else .32); mould(lambda z: lo(z) - .5, 'gold_satin', ZB, ZE, .13, out=.05)
    for s in sides:
        for z in PORTS:
            if free(z, s): port(z, s, 'gold_plate')
        if S_:
            U = lambda z: WALE(z) + .5 + (top(z) - WALE(z) - .6) * .5
            vine(lambda u, v, o: side(-20.9 + u, U(-20.9 + u) + v, s, o), 10.4, 1.95, 4, 'gold_plate'); vine(lambda u, v, o: side(16.2 - u, U(16.2 - u) + v, s, o), 7.9, 1.9, 3, 'gold_plate')
        else:
            U = lambda z: WALE(z) + .52 + (main(z) - WALE(z) - .72) * .5
            vine(lambda u, v, o: side(-24.9 + u, U(-24.9 + u) + v * (1 - .012 * u), s, o), 5.4 if s < 0 else 12, 1.3, 3 if s < 0 else 6, 'gold_plate')
    cap('gold_plate', 1.1); stem(YT - 1.7, YT - 2.0, 'gold_plate'); stem(YT - 3.4, YT - 4.3, 'gold_plate'); windows('gold_plate'); nameplate('gold_plate'); sternvine('gold_plate')
if not BARE:
    globals()[NAME](); k.done(); print('LIVERY tris', tris('Livery'))
    for o in [o for o in bpy.data.objects if o.name.startswith('Livery')]: r, _ = checks(('Livery',), stop=False); print('ZFIGHT', len(r)); break

VIEW = dict(S=dict(hero=((44, 13, -46), (0, 12, -2.5), 50, (1200, 1000)), aft=((31, 13, 44), (0, 7.5, 3), 36, (1200, 1000)), bow=((21, 8, -33), (2, 3.6, -14), 42, (1200, 800)), stern=((9, 7.5, 37), (0, 3.4, 16), 48, (1200, 800)), side=((62, 6, -2.5), (0, 3.2, -2.5), 52, (1600, 520))),
            W=dict(hero=((56, 16, -66), (0, 19, -9), 48, (1200, 1000)), aft=((42, 17, 56), (0, 12, -1), 38, (1200, 1000)), bow=((27, 9, -47), (3, 4.2, -17), 44, (1200, 800)), stern=((13, 10, 52), (0, 5.4, 19), 44, (1200, 800)), side=((80, 7, -3), (0, 5, -3), 50, (1600, 620))))[SHIP]
if BARE: iron_look()
for o in bpy.data.objects: o.hide_render = o.type == 'MESH' and not o.name.startswith(('view', 'Livery'))
for i, n in enumerate([a for a in A[4:] if a in VIEW] or VIEW):
    p, t, f, res = VIEW[n]; fn = f'livery_{SHIP}_{NAME}_{n}'
    if i == 0: shots(fn, [(p, t, f)], SEA, res, (.85, .55, .5)); os.replace(f'{SCR}/{fn}0.png', f'{SCR}/{fn}.png')
    else: sc = bpy.context.scene; cam = sc.camera; a, b = V((p[0], -p[2], p[1])), V((t[0], -t[2], t[1])); cam.location = a; cam.rotation_euler = (b - a).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = f; sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = f'{SCR}/{fn}.png'; bpy.ops.render.render(write_still=True)
