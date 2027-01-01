# Kit bersama MODEL FINAL 10 set komponen kapal. Sketsa terkunci: vault Ref_Ship_Sets. Dipakai ship_sets_{sail,cannon,helm,figurehead}.py lewat ship_set.py.
# Tiap modul: build(name) membuat mesh komponen (Obj "<Bagian>_<Bahan>"), titik asal = titik slotnya, haluan -z, y ke atas, 1 unit = 1 stud.
# Bahan: 'Paint' = tekstur Set_<set> (8 baris; nama warna -> baris lewat band()), 'Flag' = kain layar utama (uv 0..1), 'Jib' = kain side sail (uv 0..1).
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import player_ship_kit
from player_ship_kit import *
from ship_sets_tex import BANDS
SET = sys.argv[sys.argv.index('--') + 3]; TX_SET = os.path.join(HERE, '..', 'textures_ship_sets')
def _mat(tex):
    import shutil
    for s in ('Color', 'Normal', 'Roughness'): shutil.copy(f'{TX_SET}/{tex}_{s}.png', common.TX)
    return mat(tex, 0)
MATS['Paint'] = _mat(f'Set_{SET}'); MATS['Flag'] = _mat(f'Flag_{SET}')
if os.path.exists(f'{TX_SET}/Jib_{SET}_Color.png'): MATS['Jib'] = _mat(f'Jib_{SET}')
# Bagian menyala (Tingkat III ke atas): nama warna GLOW[set] di fungsi mana pun -> mesh terpisah "<Bagian>_Glow" tanpa tekstur; di game jadi Neon (Config.ShipAura).
GLOW = dict(bull=('ember', (1, .17, .02)), lantern=('amber', (1, .50, .12))); GB = 8
def _glow(c):
    m = bpy.data.materials.new(f'Glow_{SET}'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = 1.1; return m
if SET in GLOW: MATS['Glow'] = _glow(GLOW[SET][1])
def band(c): return GB if SET in GLOW and c == GLOW[SET][0] else BANDS[SET].index(c)
class SK(K):   # K dengan uv untuk 'Paint' (8 baris, 16 stud) + muka bersegi. Semua fungsi K (box, beam, lathe, face) & turned/slab/sweep bisa dipakai dengan g='Paint' dan band=band('blue')
    def face(s, g, pts, uv, out=None, smooth=False):
        if uv[0] is None: g, uv = 'Glow', [(0, 0)] * len(pts)
        super().face(g, pts, uv, out, smooth)
    def uv(s, g, u, v, b):
        if g == 'Paint' and b == GB: return None
        if g == 'Paint': return (u / 16, 1 - (b + min(max(v, .02), .98)) / 8)
        return super().uv(g, u, v, b)
    def facet(s, pts, b, out=None, smooth=False):   # poligon bebas: proyeksi datar, tetap di tengah baris (tanpa garis tepi)
        pts = [V(p) for p in pts]; n = V((0, 0, 0))
        for i in range(1, len(pts) - 1): n += (pts[i] - pts[0]).cross(pts[i + 1] - pts[0])
        if n.length < 1e-9: return
        n.normalize(); u = V((0, 0, 1)) - n * n.z; u = u.normalized() if u.length > .2 else V((1, 0, 0)); w = n.cross(u); A = [(p.dot(u), p.dot(w)) for p in pts]
        lo, hi = min(q[1] for q in A), max(q[1] for q in A); f = min(.5, .8 / max(hi - lo, 1e-6)); m = (lo + hi) / 2; s.face('Paint', pts, [s.uv('Paint', a, .5 + (c - m) * f, b) for a, c in A], out, smooth)
    def solid(s, vs, fs, b, smooth=False):   # mesh tertutup: b = satu baris atau fungsi(tengah muka, normal) -> baris
        vs = [V(p) for p in vs]
        for f in fs:
            P = [vs[i] for i in f]
            if callable(b): c = sum(P, V((0, 0, 0))) / len(P); n = (P[1] - P[0]).cross(P[2] - P[0]); q = b(c, n.normalized() if n.length > 1e-9 else n)
            else: q = b
            s.facet(P, q, None, smooth)
def scute(k, P, N, c, n, col, h=.14, rise=.07, lip=.2, sink=.06, rim=None):   # sisik tempurung: P = titik tepi di permukaan alas, N = normalnya, c & n = pusat; bertepi miring lalu menggembung ke puncak
    P = [V(p) for p in P]; N = [V(q).normalized() for q in N]; c, n = V(c), V(n).normalized(); m = len(P); lo = [p - q * sink for p, q in zip(P, N)]; at = lambda t, z: [p.lerp(c, t) + q.lerp(n, t) * z for p, q in zip(P, N)]
    hi, inn, top = at(lip * .3, h * .8), at(lip, h + rise * .35), c + n * (h + rise); a, b = band(rim or col), band(col); o = c - n * 1.5
    for i in range(m):
        j = (i + 1) % m
        for Q, q in (([lo[i], lo[j], hi[j], hi[i]], a), ([hi[i], hi[j], inn[j], inn[i]], a), ([inn[i], inn[j], top], b)): w = sum(Q, V((0, 0, 0))) / len(Q); k.facet(Q, q, (w - c) if Q[0] is lo[i] else w - o)
def fang(k, p, d, o, L, w, t, col, lean=.12, sink=.22):   # gigi hiu: bilah segitiga berpunggung, pangkal terbenam sink x L di gusi. p = titik gusi, d = arah ujung, o = arah luar, w & t = setengah lebar & tebal
    p, d = V(p), V(d).normalized(); o = V(o); o = (o - d * o.dot(d)).normalized(); s = d.cross(o); b = band(col); R = []
    for h, g in ((-sink, .92), (.10, 1.), (.55, .62)): c = p + d * L * h - o * lean * L * max(h, 0) ** 2; R.append((c, [c + s * w * g, c + o * t * g, c - s * w * g, c - o * t * .7 * g]))
    e = p + d * L - o * lean * L
    for (c0, A), (c1, B) in zip(R, R[1:]):
        for i in range(4): j = (i + 1) % 4; q = [A[i], A[j], B[j], B[i]]; k.facet(q, b, sum(q, V((0, 0, 0))) / 4 - (c0 + c1) / 2)
    c, A = R[-1]
    for i in range(4): j = (i + 1) % 4; k.facet([A[i], A[j], e], b, (A[i] + A[j]) / 2 - c)
    k.facet(R[0][1], b, -d)
def horncurl(c, r0, r1, a0, turns, x0, x1, n=40, s=1, ease=1.):   # garis tengah tanduk domba: spiral di bidang (z, y) sekeliling c, menjauh ke samping dari x0 ke x1. a0 = sudut pangkal (0 = buritan, 90 = atas), berputar atas -> belakang -> bawah -> depan
    out = []
    for i in range(n + 1): t = i / n; a = math.radians(a0 - 360 * turns * t); r = r0 * (r1 / r0) ** (t ** ease); out.append(V((s * (x0 + (x1 - x0) * math.sin(t * math.pi / 2)), c[1] + r * math.sin(a), c[0] + r * math.cos(a))))
    return out
def ramhorn(k, path, w0, w1, col, ridges=13, n=8, cut=.11, flat=.86, tip=None):   # tanduk domba beruas: penampang bersegi berpunggung, tiap ruas menebal lalu turun tajam; w0 -> w1 = setengah tebal pangkal -> ujung
    P = [V(p) for p in path]; L = [0]
    for a, b in zip(P, P[1:]): L.append(L[-1] + (b - a).length)
    def at(d):
        for i in range(len(P) - 1):
            if d <= L[i + 1] or i == len(P) - 2: return P[i].lerp(P[i + 1], (d - L[i]) / (L[i + 1] - L[i]))
    m = sum(P, V((0, 0, 0))) / len(P); S = []; f = lambda t: 1 - (1 - t) ** 1.35   # ruas makin rapat ke ujung
    for i in range(ridges): S += [(f(i / ridges), 1 - cut), (f((i + .62) / ridges), 1.)]
    S.append((1., .55)); R = []
    for t, q in S:
        d = t * L[-1]; e = .02 * L[-1]; p = at(d); g = (at(min(d + e, L[-1])) - at(max(d - e, 0))).normalized(); u = V((1, 0, 0)); u = (u - g * u.dot(g)).normalized(); o = u.cross(g); o = o if o.dot(p - m) > 0 else -o; w = (w0 + (w1 - w0) * t ** .9) * q
        R.append((p, [p + (u * math.cos(2 * math.pi * j / n + math.pi / 2) * flat + o * math.sin(2 * math.pi * j / n + math.pi / 2) * (1.1 if j == 0 else 1)) * w for j in range(n)]))
    b = band(col); bt = band(tip or col)
    for i, ((p, A), (q, B)) in enumerate(zip(R, R[1:])):
        for j in range(n): z = (j + 1) % n; v = .44 + .12 * abs(2 * j / n - 1); c = bt if i >= len(R) - 5 else b; k.face('Paint', [A[j], A[z], B[z], B[j]], [k.uv('Paint', S[i][0] * 3, v, c)] * 2 + [k.uv('Paint', S[i + 1][0] * 3, v, c)] * 2, (A[j] + A[z] + B[z] + B[j]) / 4 - (p + q) / 2)
    k.facet(R[0][1], b, P[0] - P[1]); k.facet(R[-1][1], bt, P[-1] - P[-2])
def surai(k, path, outs, w, h, col, both=False, groove=True, base=.45):   # seikat surai ukiran: pita melengkung berpunggung (groove = dua punggung + alur tengah), menipis ke titik terakhir path. outs = arah keluar (satu atau per titik), w & h = setengah lebar & tinggi per titik (tanpa ujung), both = dua sisi
    P = [V(p) for p in path]; n = len(P); O = [V(o) for o in outs] if isinstance(outs[0], (tuple, list, V)) else [V(outs)] * n; b = band(col); R = []
    S = [(-1, 0), (-.5, 1), (.05, .55), (.55, 1), (1, 0)] if groove else [(-1, 0), (.12, 1), (1, 0)]; S += [(.55, -1), (.05, -.55), (-.5, -1)] if both and groove else [(.12, -1)] if both else [(0, -base)]; m = len(S)
    for i in range(n - 1):
        t = (P[i + 1] - P[max(i - 1, 0)]).normalized(); o = (O[i] - t * O[i].dot(t)).normalized(); s = t.cross(o); R.append([P[i] + s * x * w[i] + o * y * h[i] for x, y in S])
    for i in range(n - 1):
        for j in range(m):
            z = (j + 1) % m; q = [R[i][j], R[i][z]] + ([R[i + 1][z], R[i + 1][j]] if i < n - 2 else [P[-1]]); c = P[i].lerp(P[i + 1], .5 if len(q) == 4 else .3)
            for f in ([q[:3], [q[0], q[2], q[3]]] if len(q) == 4 else [q]): k.facet(f, b, sum(f, V((0, 0, 0))) / 3 - c)
    k.facet(R[0], b, P[0] - P[1])
def plume(k, P, O, w, col, tip=None, h=.09, e=.06, roll=0., cut=.76, lag=.45, up=(0, 1, 0), root=.62):
    """Bulu ukiran: bilah berpunggung mengikuti titik P (pangkal -> ujung), alas datar tebal e. O = arah luar (satu atau per titik P), w = setengah lebar, tip = warna selubung ujung mulai `cut`,
    roll = kemiringan sirap (derajat): sisi `up` terbenam, sisi bawah terangkat, sehingga bulu berderet bertumpang tanpa sebidang."""
    P = [V(p) for p in P]; O = [V(o) for o in O] if isinstance(O[0], (tuple, list, V)) else [V(O)] * len(P); L = [0]; up = V(up); a = math.radians(roll); R = []
    for p, q in zip(P, P[1:]): L.append(L[-1] + (q - p).length)
    def at(t):
        d = t * L[-1]
        for i in range(len(P) - 1):
            if d <= L[i + 1] or i == len(P) - 2: u = (d - L[i]) / (L[i + 1] - L[i]); return P[i].lerp(P[i + 1], u), O[i].lerp(O[i + 1], u)
    S = [(0, root), (.24, .90 if root > .5 else .30 + root), (.5, 1 if root > .5 else .90), (cut, .94), (cut + (1 - cut) * .55, .64), (1, 0)]
    for t, c in S:
        p, o = at(t); g = (at(min(t + .04, 1))[0] - at(max(t - .04, 0))[0]).normalized(); o = (o - g * o.dot(g)).normalized(); s = g.cross(o); s = s if s.dot(up) > 0 else -s; s, o = s * math.cos(a) - o * math.sin(a), o * math.cos(a) + s * math.sin(a)
        b = g * (lag * w * c); R.append((p, o, s, [p + s * w * c - b, p + o * h * (.35 + .65 * c), p - s * w * c - b, p - s * w * c - b - o * e, p + s * w * c - b - o * e]))
    R[-1] = (*R[-1][:3], [R[-1][0]] * 3 + [R[-1][0] - R[-1][1] * e] * 2); b0, b1 = band(col), band(tip or col)
    for i, ((p, o, s, A), (q, _, _, B)) in enumerate(zip(R, R[1:])):
        c = b1 if i >= 3 else b0; last = i == len(R) - 2
        for j, d in ((0, o + s * .4), (1, o - s * .4), (2, -s), (3, -o), (4, s)): z = (j + 1) % 5; Q = [A[j], A[z], B[z]] + ([] if last and j not in (2, 4) else [B[j]]); k.facet(Q, c, d)
    p, o, s, A = R[0]; k.facet(A, b0, P[0] - P[1])
# ---------- retakan membara & lentera (Tingkat III)
def fissure(seed, L, amp, w, n=8, branch=3):   # satu retakan di bidang (u, v), u 0..L: berkelok tak beraturan, menebal-menipis, bercabang miring ke depan. Hasil [(titik, lebar)]
    import random; r = random.Random(seed); S = []; u = [0]; n = round(n * 1.5); ph = r.uniform(0, 6.3); fr = r.uniform(.55, .8)
    for i in range(n): u.append(u[-1] + r.uniform(.45, 1.55))
    P = [(q / u[-1] * L, amp * max(-1, min(1, .75 * math.sin(ph + i * fr) + r.uniform(-.48, .48)))) for i, q in enumerate(u)]
    S.append((P, [w * (math.sin(math.pi * (.05 + .90 * i / n)) ** .8) * r.choice((.55, .8, 1.0, 1.45)) for i in range(n + 1)]))
    for i in sorted(r.sample(range(1, n - 1), min(branch, n - 2))):
        x, y = P[i]; d = 1 if y > P[i + 1][1] else -1; g = r.choice((-1, 1, 1)); l = amp * r.uniform(1.1, 1.9); a = math.radians(r.uniform(38, 62)); Q = [(x, y)]; W = [S[0][1][i] * .85]
        for j in range(3): b = a + math.radians(r.uniform(-32, 32)); Q.append((Q[-1][0] + g * math.cos(b) * l / 3, Q[-1][1] + d * math.sin(b) * l / 3)); W.append(w * (.6, .42, 0)[j])
        S.append((Q, W))
    return S
def vein(k, at, strand, col, h=.05, lip=None, seg=.25):   # pahat satu garis retakan di permukaan at(u, v) -> (titik, normal): punggung segitiga; lip = warna tepi hangus
    (Q, W) = strand; P = []
    for (a, b), (v, w) in zip(zip(Q, Q[1:]), zip(W, W[1:])):
        m = max(1, int(math.dist(a, b) / seg + .7)); P += [((a[0] + (b[0] - a[0]) * i / m, a[1] + (b[1] - a[1]) * i / m), v + (w - v) * i / m) for i in range(m)]
    P.append((Q[-1], W[-1])); H = [(at(*q), w) for q, w in P]; H = [(V(p[0]), V(p[1]).normalized(), w) for p, w in H if p and p[0] is not None]
    if len(H) < 2: return
    top = max(w for *_, w in H)
    for c, g, z in ([(lip, 2.1, .45)] if lip else []) + [(col, 1., 1.)]:
        R = []
        for i, (p, n, w) in enumerate(H):
            t = H[min(i + 1, len(H) - 1)][0] - H[max(i - 1, 0)][0]; s = t.cross(n)
            if s.length < 1e-6: s = V((0, 1, 0)).cross(n)
            s.normalize(); w = max(w, .012) * g; R.append((p - s * w - n * .03, p + n * h * z * (.35 + .65 * w / (top * g)), p + s * w - n * .03, s, n))
        for a, b in zip(R, R[1:]):
            for i in (0, 1): k.facet([a[i], a[i + 1], b[i + 1]], band(c), a[4] + a[3] * (2 * i - 1)); k.facet([a[i], b[i + 1], b[i]], band(c), a[4] + a[3] * (2 * i - 1))
def cracks(k, at, strands, col='ember', h=.05, lip=None, seg=.25):
    for s in strands: vein(k, at, s, col, h, lip, seg)
def hoop(k, c, r, t, u, w, col, n=12, a0=0., a1=360.):   # cincin berpenampang belah ketupat di bidang (u, w), setengah tebal t
    c, u, w = V(c), V(u).normalized(), V(w).normalized(); x = u.cross(w).normalized(); full = a1 - a0 >= 360; R = []
    for i in range(n if full else n + 1): a = math.radians(a0 + (a1 - a0) * i / n); e = u * math.cos(a) + w * math.sin(a); p = c + e * r; R.append((p, [p + e * t, p + x * t, p - e * t, p - x * t]))
    for i in range(n):
        (p, A), (q, B) = R[i], R[(i + 1) % len(R)]
        for j in range(4): z = (j + 1) % 4; Q = [A[j], A[z], B[z], B[j]]; k.facet(Q, band(col), sum(Q, V((0, 0, 0))) / 4 - (p + q) / 2)
    if not full: k.facet(R[0][1], band(col), R[0][0] - R[1][0]); k.facet(R[-1][1], band(col), R[-1][0] - R[-2][0])
def lamp(k, c, s, metal, glass, n=6, ring=True):   # lentera segi n: c = tengah kaca, s = tinggi kaca. Gantungan di c + 1.22 s
    c = V(c); L = lambda prof, col: k.lathe(c, [(r * s, y * s) for r, y in prof], n, band(col), 'Paint', False)
    L([(.33, -.5), (.38, -.1), (.33, .5)], glass); L([(0, -.74), (.22, -.74), (.30, -.66), (.50, -.60), (.50, -.48), (0, -.48)], metal); L([(0, .48), (.52, .48), (.54, .55), (.30, .78), (.17, .84), (.17, .95), (.08, 1.02), (0, 1.02)], metal)
    for i in range(n): a = 2 * math.pi * i / n; e = V((math.cos(a), 0, math.sin(a))) * .435 * s; k.beam(c + e + V((0, -.5 * s, 0)), c + e + V((0, .5 * s, 0)), .09 * s, .09 * s, band(metal), 'Paint', w=e, ch=.015 * s)
    if ring: hoop(k, c + V((0, 1.12 * s, 0)), .15 * s, .035 * s, (1, 0, 0), (0, 1, 0), metal, 8)
def tris(prefix=''): return sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(prefix))
# ---------- pratinjau: enam sudut yang SAMA dengan lembar sketsa + gambar utama. Hasil <SCR>/<slot>_{main,q1,q2,front,back,side,top}.png -> ship_sets_compare.py
FWD = dict(sail=(0, 0, -1), cannon=(0, 0, -1), helm=(0, 0, 1), figurehead=(0, 0, -1))
def six(slot, prefix, main=None, res=(640, 640), extra=()):   # prefix = awalan nama objek yang tampil; main = (posisi, sasaran, lensa); extra = [(nama, posisi, sasaran, lensa)]
    obs = [o for o in bpy.data.objects if o.type == 'MESH']; on = [o for o in obs if o.name.startswith(prefix)]
    for o in obs: o.hide_render = o not in on and not o.name.startswith('Preview')
    P = [o.matrix_world @ v.co for o in on for v in o.data.vertices]; lo = [min(p[i] for p in P) for i in range(3)]; hi = [max(p[i] for p in P) for i in range(3)]; c = V(((lo[0] + hi[0]) / 2, (lo[2] + hi[2]) / 2, -(lo[1] + hi[1]) / 2)); D = max(hi[i] - lo[i] for i in range(3))
    print(f'UKURAN {slot}: lebar {hi[0] - lo[0]:.2f} tinggi {hi[2] - lo[2]:.2f} panjang {hi[1] - lo[1]:.2f} | y {lo[2]:.2f}..{hi[2]:.2f} z {-hi[1]:.2f}..{-lo[1]:.2f} | tris {tris(prefix)}')
    F = V(FWD[slot]); R = F.cross(V((0, 1, 0))); up = V((0, .45, 0)); far = D * 9; L = 36 * 9 / 1.12
    A = dict(q1=F * .85 + R * .75 + up, q2=-F * .85 + R * .75 + up, front=F, back=-F, side=R, top=V((0, 1, 0)) - F * .001); cams = [(n, c + d.normalized() * far, c, L) for n, d in A.items()]
    if main: cams.insert(0, ('main', *main))
    cams += list(extra); sc = bpy.context.scene
    for i, (n, p, t, f) in enumerate(cams):
        if i == 0 and not sc.camera: shots(f'{slot}_{n}_', [(tuple(p), tuple(t), f)], None, res, (-.75, .6, 0)); os.replace(f'{SCR}/{slot}_{n}_0.png', f'{SCR}/{slot}_{n}.png'); continue
        cam = sc.camera; p, t = [V((q[0], -q[2], q[1])) for q in (p, t)]; cam.location = p; cam.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = f; sc.render.filepath = f'{SCR}/{slot}_{n}.png'; bpy.ops.render.render(write_still=True)
