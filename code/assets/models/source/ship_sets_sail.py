# Sail 10 set: SailS_* (kapal awal), SailW_* (Wavebreaker), JibW_* (side sail Wavebreaker). Titik asal = SailSlot (kaki tiang di dek), haluan -z.
# Potongan layar sama untuk semua set (user); set baru = satu baris di LOOK. Hiasan khas (lentera, tanduk, bulan) ditambahkan lewat EXTRA[set](k, kapal).
from ship_sets_kit import *
import starter_ship_shape as A_, wavebreaker_cabin_shape as W_
CHECK = ('SailS', 'SailW', 'JibW'); FWD['sailW'] = FWD['jib'] = (0, 0, -1)
def _jag(seed, amp, n=49, step=4):   # tepi bawah sobek, sama dengan jag() di sketsa
    import random; r = random.Random(seed); k = [r.random() ** 1.5 * amp if i % 2 else r.random() * amp * .15 for i in range(n // step + 2)]; return [k[i // step] + (k[i // step + 1] - k[i // step]) * (i % step) / step for i in range(n)]
LOOK = dict(   # yard = palang, tip = ujung & gelang, top = panji, hem = tepi bawah (49 angka potongan 0..1, None = utuh)
    marlin=dict(yard='trim', tip='steel', top='white', hem=None),
    ram=dict(yard='umber_dark', tip='brass_old', top='umber', hem=None, pole='umber_dark', rope='rope_tan'),
    turtle=dict(yard='trim', tip='shell_bronze', top='sea_green', hem=None),
    eagle=dict(yard='eagle_soot', tip='eagle_brass', top='eagle_ivory', pole='eagle_soot', hem=[(.105, .125, .11, .09, .012, 0, .022, .03)[i % 8] * (1, .72, 1.15, .85, 1.1, .68, 1)[i // 8] for i in range(49)]),   # tepi bawah sobek tak seragam
    shark=dict(yard='trim', tip='shark_steel', top='shark_red', hem=_jag(4, .17)),
    ironbound=dict(yard='oak', tip='iron_forged', top='cream', hem=None, pole='wood_dark', rope='rope'),
    navalbrass=dict(yard='oak', tip='brass', top='cream', hem=None, pole='wood_dark', rope='rope'),
    gilded=dict(yard='walnut_dark', tip='gold_plate', top='navy_deep', hem=None, pole='walnut_dark', rope='rope_dark'),
)
def _bridging_sail_extra(ring_col, center_col=None, spire_col=None):
    def fn(k, s_):
        f, y, z, r = (s_[q] for q in ('f', 'y', 'z', 'r')); w0 = s_['w'][0]
        # Gelang penguat tambahan pada yardarm (terpisah bersih dari ikatan tali & gelang bawaan)
        for s in (-1, 1):
            b = .28 * f; spun(k, (s * w0 * .60 - b / 2, y, z), (1, 0, 0), [(r, 0), (r + .14, 0), (r + .14, b), (r, b)], ring_col, 8)
        if center_col:
            b = .80 * f; spun(k, (-b / 2, y, z), (1, 0, 0), [(r, 0), (r + .16, 0), (r + .16, b), (r, b)], center_col, 8)
        if spire_col:
            yt, _ = s_['top']; h = 3.2 * f
            spun(k, (0, yt + h + .38 * f, 0), (0, 1, 0), [(.12 * f, 0), (.09 * f, .45 * f), (.02 * f, 1.05 * f), (0, 1.05 * f)], spire_col, 8)
    return fn
def _turtle_sail(k, s_):   # selongsong segi enam di tengah palang
    f, y, z, r = (s_[q] for q in ('f', 'y', 'z', 'r')); b = .5 * f
    spun(k, (-b, y, z), (1, 0, 0), [(r, 0), (r + .16, 0), (r + .22, .12 * f), (r + .22, 2 * b - .12 * f), (r + .16, 2 * b), (r, 2 * b)], 'shell_bronze', 6)
def _shark_sail(k, s_):   # selongsong baja di tengah palang + sepasang gelang luar
    _bridging_sail_extra('shark_steel')(k, s_); f, y, z, r = (s_[q] for q in ('f', 'y', 'z', 'r')); b = .55 * f
    spun(k, (-b, y, z), (1, 0, 0), [(r, 0), (r + .12, 0), (r + .20, .14 * f), (r + .20, 2 * b - .14 * f), (r + .12, 2 * b), (r, 2 * b)], 'shark_gun', 8)
EXTRA = dict(
    shark=_shark_sail,
    turtle=_turtle_sail,
    ironbound=_bridging_sail_extra('iron_dark', 'iron_forged'),
    navalbrass=_bridging_sail_extra('bronze', 'brass'),
    gilded=_bridging_sail_extra('gold_satin', 'gold_plate', 'gold_plate'),
)
LOOK['lion'] = dict(yard='lion_maroon', tip='lion_gold', top='lion_gold', hem=None, pole='lion_mane', rope='lion_ivory')
def _lion_sail(k, s_):   # selongsong emas beralur marun di tengah palang
    f, y, z, r = (s_[q] for q in ('f', 'y', 'z', 'r')); b = .52 * f; g = .10 * f
    spun(k, (-b, y, z), (1, 0, 0), [(r, 0), (r + .15, 0), (r + .22, g), (r + .22, b - g * 2), (r + .12, b - g)], 'lion_gold', 10); spun(k, (-g, y, z), (1, 0, 0), [(r + .12, 0), (r + .12, 2 * g)], 'lion_maroon_dark', 10)
    spun(k, (g, y, z), (1, 0, 0), [(r + .12, 0), (r + .22, g), (r + .22, b - 2 * g), (r + .15, b - g), (r, b - g)], 'lion_gold', 10)
EXTRA['lion'] = _lion_sail
LOOK['bull'] = dict(yard='bull_dark', tip='bull_iron', top='bull_red', pole='bull_dark', hem=_jag(11, .26, step=3))
LOOK['lantern'] = dict(yard='lan_navy', tip='lan_brass', top='lan_brass', pole='lan_deep', rope='lan_ivory', hem=None)
def cloth_at(s_):   # titik lambang (x, y) -> (titik kain, normal ke haluan)
    def f(x, y, e=.02):
        u, v = -x * .7833, .49 - .42 * y; p = s_['cloth'](u, v)[0]; a = s_['cloth'](u + e, v)[0] - s_['cloth'](u - e, v)[0]; b = s_['cloth'](u, v + e)[0] - s_['cloth'](u, v - e)[0]; n = a.cross(b).normalized(); return p, n if n.z < 0 else -n
    return f
def decal(k, s_, poly, col, off=.17):   # bentuk lambang tertutup, mengikuti lengkung kain di kedua sisinya
    at = cloth_at(s_); bm = bmesh.new(); bm.faces.new([bm.verts.new((x, y, 0)) for x, y in poly]); g = lambda: bm.verts[:] + bm.edges[:] + bm.faces[:]
    for i in range(-12, 13): bmesh.ops.bisect_plane(bm, geom=g(), plane_co=(i / 9.4, 0, 0), plane_no=(1, 0, 0)); bmesh.ops.bisect_plane(bm, geom=g(), plane_co=(0, i / 9.4, 0), plane_no=(0, 1, 0))
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    for t in bm.faces:
        for s in (1, -1): Q = [at(v.co.x, v.co.y) for v in t.verts]; k.facet([p + n * off * s_['f'] * s for p, n in Q], band(col), Q[0][1] * s)
    bm.free()
def _bull_sail(k, s_):   # tanduk berujung bara di palang, tepi sobek yang masih terbakar, mata & retakan menyala di lambang
    import random; from ship_sets_figurehead import loft; from ship_sets_emblem import BULL_EYES, BULL_CRACKS
    _bridging_sail_extra('bull_iron', 'bull_iron')(k, s_); f, y, z, r, e = (s_[q] for q in ('f', 'y', 'z', 'r', 'end')); S = s_['cloth']
    for s in (-1, 1):
        P = [V((s * (e + a * f), y + b * f, z)) for a, b in ((.55, 0), (1.15, .06), (1.75, .36), (2.2, .92), (2.38, 1.6))]; loft(k, P[:4], [(.40 * f,) * 2, (.38 * f,) * 2, (.30 * f,) * 2, (.19 * f,) * 2], 'bull_horn', 8, up=(0, 0, 1)); loft(k, P[3:], [(.17 * f,) * 2, (.02, .02)], 'ember', 8, up=(0, 0, 1))
    R = random.Random(5); i = 0
    while i < 48:   # bara di tepi bawah: potongan tak seragam, bukan garis penuh
        j = min(48, i + R.randint(3, 8)); tube(k, [S(2 * q / 48 - 1, 1)[0] - V((0, .06 * f, 0)) for q in range(i, j + 1)], max(.22, R.uniform(.17, .20) * f), 'ember', 5); i = j + R.choice((0, 1, 1, 2))
    for p in BULL_EYES: decal(k, s_, p, 'ember')
    at = cloth_at(s_); m = abs(at(1, 0)[0].x - at(0, 0)[0].x)   # stud per satuan lambang
    for p in BULL_CRACKS:
        n = len(p); W = [.020 * (1.1 - .75 * q / (n - 1)) * m for q in range(n)]
        for s in (1, -1): vein(k, lambda u, v: (lambda a: (a[0] + a[1] * s * .13 * f, a[1] * s))(at(u, v)), (p, W), 'ember', .05 * f, seg=.06)
def _lantern_sail(k, s_):   # lentera gantung di kedua ujung palang, nyala & sinar lambang, selongsong kuningan
    from ship_sets_emblem import LANTERN_RAYS, LANTERN_FLAME
    _bridging_sail_extra('lan_brass', 'lan_brass')(k, s_); f, y, z, r, e = (s_[q] for q in ('f', 'y', 'z', 'r', 'end'))
    for s in (-1, 1): x = s * (e + .72 * f); hoop(k, (x, y - r * 1.5, z), .26 * f, .05 * f, (0, 1, 0), (0, 0, 1), 'lan_brass', 8); lamp(k, (x, y - r * 1.5 - 1.72 * f, z), 1.25 * f, 'lan_brass', 'amber')
    for p in LANTERN_RAYS + [LANTERN_FLAME]: decal(k, s_, p, 'amber')
EXTRA.update(bull=_bull_sail, lantern=_lantern_sail)
def _ship(mod, z):   # titik kapal -> relatif SailSlot
    return lambda x, y, q: V((x, y - mod.DECK, q - z))
sh = _ship(A_, A_.MAST); wh = _ship(W_, W_.MAST[0])
SHIPS = dict(   # y = palang, z = palang di depan tiang, top = puncak tiang Hull & jari-jarinya, f = pengali tebal
    S=dict(y=25 - A_.DECK, z=-.98, r=.42, end=8.3, w=(7.8, 8.5), drop=.3, h=13.2, arch=1.0, belly=2.2, top=(27.7 - A_.DECK, .42), f=1.,
           clew=lambda s: sh(s * (A_.half(1.5) * .985 - .2), A_.sheer(1.5) + .3, 1.5)),
    W=dict(y=35.35 - W_.DECK, z=-1.27, r=.5, end=12.1, w=(11.5, 13.), drop=.35, h=18.2, arch=1.4, belly=3.0, top=(43. - W_.DECK, .4), f=1.2,
           clew=lambda s: sh_w(s)))
def sh_w(s): return wh(*W_.skin(-.6, W_.main(-.6) + W_.RAIL - W_.WALL + .1, s, -.3))
def tube(k, pts, r, c='rope', n=5):   # tali / batang bundar menerus dalam bahan Paint
    pts = [V(p) for p in pts]; L = 0; R = []; b = band(c)
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); a = d.cross(V((0, 1, 0)) if abs(d.y) < .9 else V((1, 0, 0))).normalized(); e = d.cross(a)
        if i: L += (p - pts[i - 1]).length
        R.append((p, [p + (a * math.cos(2 * math.pi * q / n) + e * math.sin(2 * math.pi * q / n)) * r for q in range(n)], L))
    for (c0, P, u0), (c1, Q, u1) in zip(R, R[1:]):
        for q in range(n): j = (q + 1) % n; v0, v1 = .1 + .8 * q / n, .1 + .8 * (q + 1) / n; k.face('Paint', [P[q], P[j], Q[j], Q[q]], [k.uv('Paint', u0, v0, b), k.uv('Paint', u0, v1, b), k.uv('Paint', u1, v1, b), k.uv('Paint', u1, v0, b)], (P[q] + P[j]) / 2 - c0, True)
    for (c0, P, _), d in ((R[0], pts[0] - pts[1]), (R[-1], pts[-1] - pts[-2])): k.facet(P, b, d)
def spun(k, c, d, prof, col, n=10, along=False):   # lathe bersegi berporos arah d; prof = (jari-jari, jarak dari c)
    turned(k, lambda: k.lathe((0, 0, 0), prof, n, band(col), 'Paint', False, along), V((0, 1, 0)).rotation_difference(V(d).normalized()).to_matrix(), c)
def knob(k, c, r, col, n=8): spun(k, c, (0, 1, 0), [(r * math.sin(math.pi * i / 5), -r * math.cos(math.pi * i / 5)) for i in range(6)], col, n)
def fabric(k, g, P, F, U, t=.05):   # kain dua sisi dari titik P[kunci], muka F, uv U; normal halus, tepinya ditutup
    N = {q: V((0, 0, 0)) for q in P}; E = {}
    for f in F:
        n = (P[f[1]] - P[f[0]]).cross(P[f[2]] - P[f[0]]); n = n + (P[f[2]] - P[f[0]]).cross(P[f[3]] - P[f[0]]) if len(f) == 4 else n
        for q in f: N[q] += n
        for a, b in zip(f, f[1:] + f[:1]): E[(a, b)] = E.get((a, b), 0) + 1
    N = {q: n.normalized() * t for q, n in N.items()}
    for f in F:
        n = sum((N[q] for q in f), V((0, 0, 0)))
        for d in (1, -1): k.face(g, [P[q] + N[q] * d for q in f], [U[q] for q in f], n * d, True)
    for a, b in E:
        if (b, a) not in E:
            m = (P[b] - P[a]).cross(N[a]); k.face(g, [P[a] + N[a], P[b] + N[b], P[b] - N[b], P[a] - N[a]], [U[a], U[b], U[b], U[a]], m)
def pennant(k, top, z, f, col, tip, pole='trim'):   # selubung puncak tiang, tiang panji, bola, panji bercabang ke buritan
    y, r = top; b = band(col); spun(k, (0, y, z), (0, 1, 0), [(r + .02, -.2), (r + .16, -.2), (r + .16, .12), (.22 * f, .26), (0, .26)], tip, 8)
    h = 3.2 * f; spun(k, (0, y, z), (0, 1, 0), [(.16 * f, .1), (.13 * f, h)], pole, 6, True); knob(k, (0, y + h + .16 * f, z), .3 * f, tip)
    q = lambda x, a, c: V((x * f, y + h + (c - 30.8) * f, z + a * f)); P = dict(A=q(0, .1, 30.4), B=q(0, .1, 28.6), C=q(.2, 2.6, 29.1), G=q(.2, 2.6, 30.26), D=q(-.12, 5.2, 28.7), E=q(.05, 3.9, 29.5), F=q(-.12, 5.4, 30.1)); o = V((.06, 0, 0))
    for t in ('ABCG', 'GCE', 'CDE', 'GEF'):
        for d in (1, -1): k.face('Paint', [P[e] + o * d for e in t], [k.uv('Paint', P[e].z, .2 + .6 * (P[e].y - P['B'].y) / (1.8 * f), b) for e in t], o * d)
    ring = 'BCDEFGA'   # berlawanan arah jarum jam di bidang (z, y): sisi luar = (dy, -dz)
    for a, e in zip(ring, ring[1:] + ring[0]): k.facet([P[a] + o, P[e] + o, P[e] - o, P[a] - o], b, V((0, P[a].z - P[e].z, P[e].y - P[a].y)))
def mainsail(kind, look):
    s_ = SHIPS[kind]; f, y, z, r, e = (s_[q] for q in ('f', 'y', 'z', 'r', 'end')); w0, w1 = s_['w']; tip = look['tip']; hem = look['hem']; rope = look.get('rope', 'rope'); pole = look.get('pole', 'trim'); k = SK('Sail' + kind, 8)
    spun(k, (-e, y, z), (1, 0, 0), [(r, 0), (r, 2 * e)], look['yard'], 8, True)
    for s in (-1, 1):
        spun(k, (s * (e - .1), y, z), (s, 0, 0), [(0, 0), (r * 1.24, 0), (r * 1.43, .28 * f), (r * 1.19, .5 * f), (r * 1.48, .82 * f), (r * .3, 1.28 * f), (0, 1.28 * f)], tip)
        b = .3 * f; spun(k, (s * w0 * .327 - b / 2, y, z), (1, 0, 0), [(r, 0), (r + .13, 0), (r + .13, b), (r, b)], tip, 8)
        d = V((1, s * .42, 0)).normalized(); b = .46 * f; spun(k, V((s * w0 * .71, y, z)) - d * b / 2, d, [(r * .9, 0), (r + .2, 0), (r + .2, b), (r * .9, b)], tip, 8)
    nx, ny = (48 if hem else 24), 12
    def S(u, v):
        q = (u + 1) / 2; cut = hem[round(q * (len(hem) - 1))] if hem else 0; v = v * (1 - cut * v ** 3); bow = s_['belly'] * (1 - u * u) * math.sin(math.pi * (.03 + .85 * v)) + .12 * f * abs(math.sin(6 * math.pi * q)) * min(1, v * 5)
        return V((u * (w0 + (w1 - w0) * v), y - s_['drop'] - s_['h'] * v + s_['arch'] * (1 - u * u) * v ** 3, z - .16 - bow)), (1 - q, 1 - v)
    s_['cloth'] = S
    G = {(i, j): S(2 * i / nx - 1, j / ny) for i in range(nx + 1) for j in range(ny + 1)}
    fabric(k, 'Flag', {q: a for q, (a, _) in G.items()}, [((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)) for i in range(nx) for j in range(ny)], {q: a for q, (_, a) in G.items()})
    o = .075 * f; at = lambda i, j: G[i, j][0] + V((-o if i == 0 else o if i == nx else 0, -o if j == ny and not hem else 0, 0))   # tali duduk di luar tepi kain, tidak menumpuk di atasnya
    edge = [at(0, j) for j in range(ny + 1)] + ([at(i, ny) for i in range(1, nx + 1)] if not hem else []); right = [at(nx, j) for j in range(ny, -1, -1)]
    if hem: tube(k, edge, .08 * f, rope); tube(k, right, .08 * f, rope)
    else: tube(k, edge + right[1:], .08 * f, rope)
    for i in range(6): x = w0 * (-.833 + i / 3); spun(k, (x - .09 * f, y, z), (1, 0, 0), [(r, 0), (r + .13, 0), (r + .13, .18 * f), (r, .18 * f)], rope, 8)   # ikatan kain di tengah tiap lajur
    yt, rt = s_['top']; spun(k, (0, yt - .95, 0), (0, 1, 0), [(rt, 0), (rt + .24, 0), (rt + .24, .3), (rt, .3)], rope, 8)   # lilitan tali di tiang
    for s in (-1, 1): tube(k, [(s * e * .96, y + r * .8, z), (s * (rt + .1), yt - .8, -.1)], .08 * f, rope); c = G[nx if s > 0 else 0, ny][0]; tube(k, [c, s_['clew'](s)], .08 * f, rope); knob(k, c, .17 * f, tip, 6)
    pennant(k, s_['top'], 0, f, look['top'], tip, pole); return k
def triangle(name, look, H, B, A, lines, flip=False, w=1.):   # layar segitiga: H puncak, B ujung jauh, A sudut di tiang; lines = tali tambahan; flip = gambar dibalik (layar buritan)
    k = SK(name, 9); rope = look.get('rope', 'rope'); n = 14; P = {}; U = {}; F = []; lo = min(H.z, B.z, A.z); hi = max(H.z, B.z, A.z); y0 = min(B.y, A.y)
    for i in range(n + 1):
        for j in range(n + 1 - i): a, b = j / n, i / n; g = 1 - a - b; p = H * a + B * b + A * g; u = (p.z - lo) / (hi - lo); U[i, j] = (1 - u if flip else u, (p.y - y0) / (H.y - y0)); P[i, j] = p + V((-28 * a * b * g * w, 0, 0))
    for i in range(n):
        for j in range(n - i): F.append(((i, j), (i + 1, j), (i, j + 1))); F += [((i + 1, j), (i + 1, j + 1), (i, j + 1))] if i + j < n - 1 else []
    fabric(k, 'Jib', P, F, U, .06); m = (H + B + A) / 3
    for p, q, r in ((H, B, .13), (B, A, .1), (A, H, .1)):   # tali tepi, digeser keluar sebesar jari-jarinya
        d = q - p; o = V((0, d.z, -d.y)).normalized(); o = o if o.dot(p - m) > 0 else -o; tube(k, [e + o * r * .95 for e in (p, q)], r, rope)
    for a, b, r in lines: tube(k, [a, b], r, rope)
    for p in (H, B, A): knob(k, p, .24, look['tip'], 6)
    return k
def sidesail(look):
    H, B, A = [wh(*p) for p in W_.JIB]; MZ, MT = W_.MAST
    return triangle('JibW', look, H, B, A, [(H, wh(0, MT - 4.6, MZ - .4), .1), (B, B + V((0, -.55, -.6)), .13)] + [(A, wh(*W_.skin(-15.6, W_.main(-15.6) + W_.RAIL - W_.WALL + .1, s, -.3)), .1) for s in (-1, 1)])
def build(name):
    look = LOOK[name]
    for kind in 'SW': k = mainsail(kind, look); EXTRA.get(name, lambda *a: 0)(k, SHIPS[kind]); k.done()
    sidesail(look).done()
def on_ship(kit, parts, slot, views):   # layar terpasang di Hull aslinya (pratinjau saja)
    sc = bpy.context.scene; d = os.path.join(HERE, '..', kit + '.blend')
    with bpy.data.libraries.load(d) as (a, b): b.objects = [n for n in a.objects if n.startswith('Hull_')]
    for o in bpy.data.objects: o.hide_render = o.type == 'MESH'
    for o in b.objects: sc.collection.objects.link(o); o.hide_render = False
    for o in list(bpy.data.objects):
        if o.name.startswith(parts): q = bpy.data.objects.new('View', o.data); q.location = (slot[0], -slot[2], slot[1]); sc.collection.objects.link(q)
    cam = sc.camera; sc.render.resolution_x, sc.render.resolution_y = 1000, 1000
    for n, p, t, f in views: p, t = [V((q[0], -q[2], q[1])) for q in (p, t)]; cam.location = p; cam.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = f; sc.render.filepath = f'{SCR}/sail_ship_{n}.png'; bpy.ops.render.render(write_still=True)
    for o in b.objects: o.hide_render = True
def preview(name):
    six('sail', 'SailS', ((17, 19.5, -46), (0, 16.6, 0), 74)); six('sailW', 'SailW', ((22, 24, -62), (0, 24, 0), 74)); six('jib', 'JibW', ((-40, 22, -40), (0, 19, -19), 60))
    on_ship('StarterShipKit', ('SailS',), (0, A_.DECK, A_.MAST), [('S1', (44, 22, -52), (0, 13, -3), 42), ('S2', (-40, 24, 46), (0, 14, -2), 42), ('S3', (9, 33, -16), (0, 27, -2), 50)])
    on_ship('WavebreakerKit', ('SailW', 'JibW'), (0, W_.DECK, W_.MAST[0]), [('W1', (-66, 28, -62), (0, 20, -9), 42), ('W2', (62, 30, 56), (0, 20, -6), 42), ('W3', (14, 48, -28), (0, 41, -8), 50), ('W4', (95, 20, -14), (0, 21, -14), 58)])
