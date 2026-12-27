# Pemeriksa kolisi: mencoba berdiri di setiap titik yang bisa dicapai pemain (balok Plan) lalu membandingkannya dengan mesh yang terlihat.
#   blender --background --python body_check.py -- <folder kerja> <folder Config> <NamaPlan> <berkas.blend>:x,y,z,yaw ... [semua]
#   Pulau berlantai persegi: tambahkan ground=<lebar>x<dalam> (ukuran di WorldConfig.Map.Prefabs); pulau berlubang tidak perlu.
#   `tulis` = buat balok penutup tonjolan batu (Config/Plans/<Nama>Bulge.luau, dibaca World/IslandLayout), lalu jalankan sekali lagi tanpa `tulis`. Tambah `rapat` = tonjolan dangkal yang lebar ikut ditutup.
# Laporan: TENGGELAM (lantai kolisi lebih rendah / berlubang), MELAYANG (lantai kolisi lebih tinggi), TEMBUS (badan masuk ke mesh; angka sesudah / = berapa stud dalamnya), GAIB (tertahan tanpa ada mesh).
# Benda lunak (rumput laut, lumut, tali) dan tangan/rambut pemain tidak dihitung. Satuan stud, y atas.
import bpy, sys, os, math, collections, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import luau_config
A = sys.argv[sys.argv.index('--') + 1:]; SCR, CONF, NAME = A[:3]; ALL = 'semua' in A
PLAN = luau_config.load(f'{CONF}/Plans/{NAME}Plan.luau')
import re; src = open(f'{CONF}/IslandPlansConfig.luau', encoding='utf8').read(); cut = src.index('NoStand = {'); NOSTAND = set(re.findall(r'(\w+) = true', src[cut:src.index('MinHeight', cut)]))
WRITE = 'tulis' in A; BFILE = f'{CONF}/Plans/{NAME}Bulge.luau'
if not WRITE and os.path.exists(BFILE): PLAN['Blocks'] = PLAN['Blocks'] + [dict(b, Name='Bulge') for b in luau_config.load(BFILE)]
STEP, RAD, TALL, SEA = 1., .95, 5., -4.
SOFT = ('Growth', 'Rig', 'Sails'); SOFT_MAT = ('Sea', 'Fronds', 'Foliage', 'GorgeLeaf', 'BogLeaf', 'Water', 'Ember', 'Moss')   # tidak menahan badan
V_, F_, OWN = [], [], []
for a in A[3:]:
    if '.blend' not in a: continue
    f, p = a.rsplit('.blend:', 1); f, *skip = f.split('-'); x, y, z, yaw = map(float, p.split(','));   # Berkas-Awalan-Awalan.blend = tanpa objek berawalan itu
    M = Matrix.Translation((x, -z, y)) @ Matrix.Rotation(math.radians(yaw), 4, 'Z')
    with bpy.data.libraries.load(f'{f}.blend' if ':' in f else f'{SCR}/{f}.blend') as (s, d): d.objects = list(s.objects)
    for o in d.objects:
        if o.type != 'MESH' or o.name.startswith(SOFT) or (skip and o.name.startswith(tuple(skip))) or (o.name.rsplit('_', 1)[-1].split('.')[0] in SOFT_MAT): continue
        n = len(V_); V_ += [(q.x, q.z, -q.y) for q in ((M @ o.matrix_world) @ v.co for v in o.data.vertices)]; F_ += [[n + i for i in q.vertices] for q in o.data.polygons]; OWN += [o.name.split('.')[0]] * len(o.data.polygons)
T = BVHTree.FromPolygons(V_, F_)
W = max(abs(b['Position'][0]) + max(b['Size'][0], b['Size'][2]) / 2 for b in PLAN['Blocks']) + 6; D = max(abs(b['Position'][2]) + max(b['Size'][0], b['Size'][2]) / 2 for b in PLAN['Blocks']) + 6
NX, NZ = int(W / STEP), int(D / STEP); X, Z = np.meshgrid(np.arange(-NX, NX + 1) * STEP, np.arange(-NZ, NZ + 1) * STEP, indexing='ij')
cells = collections.defaultdict(list); solid = collections.defaultdict(list)
cut = src.index('NoCollide = {'); GHOST = set(re.findall(r'(\w+) = true', src[cut:src.index('}', cut)])); BL = [b for b in PLAN['Blocks'] if b['Name'] not in GHOST]
GONE = next((a[6:].split(',') for a in A[3:] if a.startswith('tanpa=')), ()); BL = [b for b in BL if b['Name'] not in GONE]   # tanpa=Cage,Barricade: penghalang yang hilang saat quest berjalan
for a in A[3:]:
    if a.startswith('ground='): w, d = map(float, a[7:].split('x')); BL.append(dict(Name='Ground', Size=(w, 12, d), Position=(0, -12, 0)))
def head(b):   # sama dengan IslandLayout.headroom
    top = b['Position'][1] + b['Size'][1]; reach = max(b['Size'][0], b['Size'][2]) / 2; room = 40
    for o in BL:   # sama dengan IslandLayout.underDeck
        if o['Name'] == 'UpperDeck' and o['Position'][1] <= top < o['Position'][1] + o['Size'][1]:
            a = math.radians(o.get('Yaw') or 0); q = math.radians((b.get('Yaw') or 0) - (o.get('Yaw') or 0)); u, v = abs(math.cos(q)) / 2, abs(math.sin(q)) / 2; dx, dz = b['Position'][0] - o['Position'][0], b['Position'][2] - o['Position'][2]
            if abs(dx * math.cos(a) - dz * math.sin(a)) < o['Size'][0] / 2 + b['Size'][0] * u + b['Size'][2] * v and abs(dx * math.sin(a) + dz * math.cos(a)) < o['Size'][2] / 2 + b['Size'][0] * v + b['Size'][2] * u: return 0
    for o in BL:
        if o['Position'][1] > top:
            a = math.radians(o.get('Yaw') or 0); dx, dz = b['Position'][0] - o['Position'][0], b['Position'][2] - o['Position'][2]
            if abs(dx * math.cos(a) - dz * math.sin(a)) < o['Size'][0] / 2 + reach and abs(dx * math.sin(a) + dz * math.cos(a)) < o['Size'][2] / 2 + reach: room = min(room, o['Position'][1] - top)
    return room
for q, b in enumerate(BL):
    a = math.radians(b.get('Yaw') or 0); w, h, d = b['Size']; dx, dz = X - b['Position'][0], Z - b['Position'][2]; lx = dx * math.cos(a) - dz * math.sin(a); lz = dx * math.sin(a) + dz * math.cos(a); y = b['Position'][1]
    gap = np.hypot(np.maximum(abs(lx) - w / 2, 0), np.maximum(abs(lz) - d / 2, 0)); sh = b.get('Shape')
    f = np.clip(np.minimum(lx / w + .5, .5 - lz / d) if sh == 'Corner' else (lz / d + .5) if sh else np.ones(X.shape), 0, 1); rise = min(h, y + h); top = y + h * f
    lid = head(b) if b['Name'] in NOSTAND and rise >= 5 else 0
    for i, j in zip(*np.nonzero(gap < RAD)):
        solid[i, j].append((y, float(top[i, j]) + lid, q))
        if gap[i, j] < .35 and not lid: cells[i, j].append((float(top[i, j]), q))
def free(c, h): return not any(y0 < h + TALL - .1 and y1 > h + 1.15 for y0, y1, _ in solid.get(c, ()))
def stands(c):
    L = [(h, q) for h, q in cells.get(c, ()) if h > SEA]
    if not any(y0 < SEA - 1 and y1 > SEA for y0, y1, _ in solid.get(c, ())): L.append((SEA, -1))
    out = []
    for h, q in sorted(L, reverse=True):
        if free(c, h) and not any(0 < g - h <= 1.2 for g, _ in L): out.append((h, q))   # lantai yang tertutup lantai sedikit lebih tinggi tidak dipijak
    return out
S = {}; get = lambda c: S.get(c) or S.setdefault(c, stands(c))
bx, by, bz = PLAN['Places']['Beacon']['Position']; s0 = (round(bx / STEP) + NX, round((bz - 9) / STEP) + NZ); s0 = min((c for u in range(-9, 10) for v in range(-9, 10) if get(c := (s0[0] + u, s0[1] + v))), key=lambda c: (c[0] - s0[0]) ** 2 + (c[1] - s0[1]) ** 2 + abs(get(c)[0][0] - by) * 40); todo = [(s0, *q) for q in get(s0)[:1]]; seen = {(s0, round(todo[0][1], 2)): todo[0][2]}; walls = {}
while todo:
    c, h, _ = todo.pop()
    for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        n = (c[0] + u, c[1] + v)
        if not (0 <= n[0] <= 2 * NX and 0 <= n[1] <= 2 * NZ): continue
        for g, q in get(n):
            if g - h <= 7.2 and (g >= h - 1.2 or free(n, h)) and (g <= h + 1.2 or free(c, g)) and (n, round(g, 2)) not in seen: seen[n, round(g, 2)] = q; todo.append((n, g, q))
        if h > SEA + .5:
            for y0, y1, q in solid.get(n, ()):
                if y0 < h + TALL - .5 and y1 > h + 2.4 and not BL[q].get('Shape'): walls.setdefault((n, round(h)), q)
bad = collections.defaultdict(list); P = lambda c, y: Vector(((c[0] - NX) * STEP, y, (c[1] - NZ) * STEP))
for (c, h), q in seen.items():
    if h < SEA + .5: continue
    p = P(c, h); hit = T.ray_cast(p + Vector((0, 1.9, 0)), Vector((0, -1, 0)), 30); name = BL[q]['Name']
    if hit[0] is None: gap = 30
    else: gap = h - hit[0].y
    if gap > .7:   # melayang: cek apakah ada mesh di dekat kaki
        if T.find_nearest(p, 1.1)[0] is None: bad['MELAYANG', name].append((p, gap))
    if gap < -.95: bad['TENGGELAM', OWN[hit[2]]].append((p, -gap))
    worst = None
    for e in (1.5, 2.7, 4.1):
        r = T.find_nearest(p + Vector((0, e, 0)), .72)
        if r[0] is not None and r[0].y > h + 1.2 and r[3] < .55 and (worst is None or r[3] < worst[0]): worst = (r[3], OWN[r[2]])
    if worst: bad['TEMBUS', worst[1]].append((p, .95 - worst[0]))
for (c, h), q in walls.items():
    p = P(c, h)
    if all(T.find_nearest(p + Vector((0, e, 0)), 2.3)[0] is None for e in (1.2, 2.6, 4.2)): bad['GAIB', BL[q]['Name']].append((p, 1))
# kedalaman: berapa stud badan bisa masuk dari titik terdekat yang masih bersih (bukan sekadar tersentuh)
hurt = {(round(p.x), round(p.z), round(p.y)) for (k, n), L in bad.items() if k == 'TEMBUS' for p, _ in L}; clean = collections.defaultdict(list)
for (c, h), _ in seen.items():
    p = P(c, h); q = (round(p.x), round(p.z), round(p.y))
    if q not in hurt: clean[q[0], q[1]].append(h)
def depth(p):
    for r in range(1, 9):
        if any(math.hypot(u, v) <= r and any(abs(h - p.y) < 2.5 for h in clean.get((round(p.x) + u, round(p.z) + v), ())) for u in range(-r, r + 1) for v in range(-r, r + 1)): return r
    return 9
for (k, n), L in bad.items():
    if k == 'TEMBUS': bad[k, n] = [(p, float(depth(p))) for p, _ in L]
def reach(p): i, j = round(p[0] / STEP) + NX, round(p[2] / STEP) + NZ; return any(((i + u, j + v), round(h, 2)) in seen for u in range(-2, 3) for v in range(-2, 3) for h, _ in get((i + u, j + v)) if abs(h - p[1]) < 2)
def cover(C):   # satu kotak untuk kumpulan titik C; None bila akan menutup tempat yang bersih
    if len(C) < 3: return
    nr = Vector((0, 0, 0))   # arah keluar batu = menuju titik bersih terdekat
    for p in C:
        for u in range(-4, 5):
            for v in range(-4, 5):
                if (u or v) and any(abs(h - p.y) < 2.5 for h in clean.get((round(p.x) + u, round(p.z) + v), ())): nr += Vector((u, 0, v)) / (u * u + v * v)
    if nr.length < .01: return
    nr.normalize(); t = Vector((nr.z, 0, -nr.x)); lo = min(p.y for p in C); tops = []
    for p in C: r = T.ray_cast(p - nr * .4 + Vector((0, 8, 0)), Vector((0, -1, 0)), 8); tops.append(r[0].y if r[0] is not None else p.y + 8)
    top = sorted(tops)[len(tops) // 2]; top = max(p.y for p in C) + 8 if top > lo + 5 else top
    H_ = [h for p in C for u in range(-3, 4) for v in range(-3, 4) for h in clean.get((round(p.x) + u, round(p.z) + v), ()) if h > lo + 2]; top = min([top] + [h - .1 for h in H_])   # tidak menyembul di lantai atasnya
    if top - lo < 2: return
    a0, a1 = min(p.dot(t) for p in C) - .3, max(p.dot(t) for p in C) + .3; b1 = max(p.dot(nr) for p in C) - .4; b0 = min(p.dot(nr) for p in C) - (1.6 if 'rapat' in A else 1.)
    for _ in range(4):
        over = sum(1 for (x, z), H in clean.items() if a0 - .5 < x * t.x + z * t.z < a1 + .5 and b0 - .5 < x * nr.x + z * nr.z < b1 + .5 and any(lo - 1.5 < h < top - 1.2 for h in H))
        if over <= .3 * len(C) and b1 - b0 >= .8: c = t * (a0 + a1) / 2 + nr * (b0 + b1) / 2; return (a1 - a0, top - lo + .5, b1 - b0, c.x, lo - .5, c.z, math.degrees(math.atan2(-t.z, t.x)))
        b1 -= .5
if WRITE:   # tonjolan: potong tiap 6 stud, kotak searah normal batunya, muka tepat di permukaan mesh
    pts = [(p, d) for (k, n), L in bad.items() if k == 'TEMBUS' and not n.endswith('Grass') for p, d in L]; left = list(pts); out = []
    while left:
        near = [left.pop()]; i = 0
        while i < len(near):
            a = near[i][0]; i += 1; hit = [q for q in left if abs(q[0].x - a.x) <= 1.6 and abs(q[0].z - a.z) <= 1.6 and abs(q[0].y - a.y) < 3]; near += hit; left = [q for q in left if q not in hit]
        if (len(near) < 5 or max(d for _, d in near) < 2) and not ('rapat' in A and len(near) > 8): continue   # `rapat`: gerombolan > 8 titik ikut ditutup walau dangkal
        for q in range(2):   # potongan 6 stud dulu; sisanya yang gagal (lengkung) dicoba lagi 3 stud
            rest = [p for p, _ in near] if q == 0 else again; again = []
            while rest:
                s = max(rest, key=lambda p: (p - rest[0]).length); C = [p for p in rest if (p - s).length <= (6, 3.2)[q]]; rest = [p for p in rest if p not in C]; b = cover(C)
                if b: out.append(b)
                else: again += C
    if out:
        with open(BFILE, 'w', encoding='utf8', newline='\n') as f:
            f.write('--!strict\n-- Dibuat source/body_check.py (jangan diubah dengan tangan): kolisi tambahan di batu yang menonjol melewati balok Plan.\n-- Position = titik tengah ALAS, relatif pusat permukaan tanah.\n\nreturn {\n')
            for w, h, d, x, y, z, a in out: f.write(f'\t{{ Size = Vector3.new({w:.2f}, {h:.2f}, {d:.2f}), Position = Vector3.new({x:.2f}, {y:.2f}, {z:.2f}), Yaw = {a:.1f} }},\n')
            f.write('}\n')
    print('KOLISI TULIS', len(out), 'balok')
for g in ('Tool', 'Container', 'Mark', 'Guard', 'Enemy', 'FogSpawn', 'ShipEnemy', 'ShipBoss', 'ShipLoot'):
    for k, v in (PLAN.get(g) or {}).items():
        if not reach(v['Position']): print('KOLISI TITIK', g, k, v['Position'], 'tidak terjangkau')
tot = collections.Counter()
for g in ('Tool', 'Container', 'Mark', 'Guard', 'Enemy', 'FogSpawn', 'ShipEnemy', 'ShipBoss', 'ShipLoot'):   # titik isi tidak boleh di dalam balok
    for k, v in (PLAN.get(g) or {}).items():
        x, y, z = v['Position']; c = (round(x / STEP) + NX, round(z / STEP) + NZ); hit = [BL[q]['Name'] for y0, y1, q in solid.get(c, ()) if y0 < y + 3 and y1 > y + 1.15]
        if hit: print('KOLISI TITIK', g, k, (x, y, z), 'terhalang', set(hit))
for (k, n), L in sorted(bad.items()):
    L = [(tuple(p), d) for p, d in L]; left = dict(L); G = []
    while left:
        s = [left.popitem()]; g = list(s)
        while s:
            (x, y, z), _ = s.pop()
            for o in [o for o in left if abs(o[0] - x) <= 1.6 and abs(o[2] - z) <= 1.6 and abs(o[1] - y) < 3]: e = (o, left.pop(o)); s.append(e); g.append(e)
        G.append(g)
    G = [g for g in G if len(g) >= 2]; G.sort(key=len, reverse=True); tot[k] += len(G)
    if G: print('KOLISI', k, n, f'{len(G)} tempat, {sum(map(len, G))} titik:', ' '.join('({:.0f},{:.1f},{:.0f})x{}/{:.1f}'.format(*[sum(p[i] for p, _ in g) / len(g) for i in range(3)], len(g), max(d for _, d in g)) for g in G[:None if ALL else 14]))
print('KOLISI JUMLAH', dict(tot), 'dari', len(seen), 'titik pijak')
