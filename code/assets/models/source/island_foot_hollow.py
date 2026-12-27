# Dasar laut pulau berlubang (IslandPlansConfig.Hollow): laguna & celah punya dasar pasir sendiri, jadi tidak bisa memakai IslandFoot bersama.
#   blender --background --python island_foot_hollow.py -- <Nama plan> [pratinjau]
# Hasil: IslandFoot<Nama>.glb (ubin Foot_00..: pasir, FootRocks), tekstur textures_island/Foot<Nama>_*.png, dan
# Config/Plans/<Nama>Coast.luau (garis pantai untuk buih, Client/Shore/ShoreFoam). Perakit: generators/IslandFootHollow.luau.
# Koordinat: x, z pulau; tinggi dari permukaan LAUT. Blender: (x, -z, tinggi).
import bpy, bmesh, math, os, sys, random
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import luau_config
NAME = sys.argv[sys.argv.index('--') + 1]; ROOT = os.path.normpath(f'{HERE}/../../..'); OUT = f'{ROOT}/assets/models'; TEX = f'{OUT}/textures_island'; PLANS = f'{ROOT}/src/shared/Config/Plans'
BL = luau_config.load(f'{PLANS}/{NAME}Plan.luau')['Blocks']; bpy.ops.wm.read_factory_settings(use_empty=True)
DEEP = np.array([22, 104, 132]) / 255; BIG = NAME in ('TimberfallChute', 'FloodgateValley', 'PinewatchFort', 'Havenbrook')   # pulau Tipe 3: lebih lebar, satu daratan tanpa laguna
HALF, CELL, TILES = (560, 10, 7) if BIG else (432, 8, 6); COAST = 450 if BIG else 330; N = 1024
COVE = NAME == 'SignalCove'   # pulau Tipe 1 bebas bentuk: ubin rapat, tanpa celah kapal, lereng menutup lempeng pantai -1 & -2
if COVE: HALF, CELL, TILES, COAST = 210, 5, 7, 195
SPAN = HALF * 2.0
# lereng dari tepi pasir / dari kaki tebing: (jarak keluar, tinggi)
BEACH = ((-60, 3.0), (-3, 3.35), (1, 3.4), (9, 2.3), (19, 0), (27, -1.7), (36, -3.6), (48, -6), (60, -8.5), (95, -14), (130, -26), (165, -41), (180, -46), (999, -46))
CLIFF = ((-60, -4), (0, -6.5), (20, -8), (60, -9), (95, -14), (130, -26), (165, -41), (180, -46), (999, -46))
def field(X, Z, names):   # jarak bertanda ke gabungan balok
    D = np.full(X.shape, 1e9)
    for b in BL:
        if b['Name'] not in names: continue
        a = math.radians(b.get('Yaw') or 0); dx, dz = X - b['Position'][0], Z - b['Position'][2]; lx = abs(dx * math.cos(a) - dz * math.sin(a)) - b['Size'][0] / 2; lz = abs(dx * math.sin(a) + dz * math.cos(a)) - b['Size'][2] / 2
        D = np.minimum(D, np.hypot(np.maximum(lx, 0), np.maximum(lz, 0)) + np.minimum(np.maximum(lx, lz), 0))
    return D
R = np.random.default_rng(6)
WAVES = [(R.uniform(0, 6.28), R.uniform(0, 6.28), l) for l in (70, 47, 29, 21)]
def wob(X, Z): return sum(np.sin((X * math.cos(a) + Z * math.sin(a)) * 6.28 / l + p) * l / 70 for a, p, l in WAVES)
def lerp(t, D): return np.interp(D, [q[0] for q in t], [q[1] for q in t])
HARBOR = NAME == 'AbandonedHarbor'   # pelabuhan: tiga pulau kecil di atas dasar datar yang dikeruk; semua tiang & bangkai berdiri di sini
GAPS = () if HARBOR or BIG or COVE or NAME == 'RedtideHold' else (175, 290, 52)   # arah celah kapal: tepi pasirnya curam supaya alurnya lebar
def channel(X, Z):   # jarak ke sumbu celah terdekat
    D = np.full(X.shape, 1e9)
    for az in GAPS: a = math.radians(az); t = X * math.sin(a) - Z * math.cos(a); D = np.minimum(D, np.where(t > 0, abs(X * math.cos(a) + Z * math.sin(a)), 1e9))
    return D
BASIN = ((-60, -9.2), (0, -9.2), (30, -9.6), (60, -13), (95, -24), (130, -39), (150, -46), (999, -46))   # kedalaman dari tepi dermaga ke laut
def harbor(X, Z):
    s = field(X, Z, ('Shore',)) + np.clip(wob(X, Z), -2, 2) * .6; d = field(X, Z, ('Dock', 'Stage', 'Quay', 'Shore', 'Hull', 'ShipHold')); h = np.maximum(lerp(BEACH, s * 1.7), lerp(BASIN, d)); return h + np.where(h < -4, wob(X * 1.7, Z * 1.7) * .3, 0)
def cove(X, Z):   # tepi lapis atas tetap berbibir; lempeng rendah tertutup pasir >= 0,2 stud, jadi tidak ada serpihan
    global BL
    keep = BL; part = {}
    for y in (0, -1, -2): BL = [b for b in keep if b['Name'] == 'Shore' and abs(b['Position'][1] + b['Size'][1] - y) < .05]; part[y] = field(X, Z, ('Shore',))
    BL = keep; w = np.clip(wob(X, Z), -2, 2); h = lerp(BEACH, part[0] * 1.8 + w * np.clip(part[0] / 8, 0, 1))
    for y, lift in ((-1, .3), (-2, .4)): h = np.maximum(h, lerp(((-99, 4 + y + lift), (3.5, 4 + y + lift), (8, 1.2), (13, -.8), (20, -3), (32, -6.5), (60, -20), (95, -60), (999, -60)), part[y] + w * .4 * np.clip(part[y] / 8, 0, 1)))
    return np.minimum(h, 3.45) + np.where(h < -4, wob(X * 1.7, Z * 1.7) * .3, 0)
def height(X, Z):
    if HARBOR: return harbor(X, Z)
    if COVE: return cove(X, Z)
    s = field(X, Z, ('Shore',)); s = s * np.maximum(np.interp(np.hypot(X, Z), (100, 155), (1.7, 1)), np.interp(channel(X, Z), (45, 85), (2.6, 1))) + np.clip(wob(X, Z), -2, 2) * 1.6 * np.clip(s / 8, 0, 1);   # di laguna lebih curam, supaya kapal tetap leluasa
    c = field(X, Z, ('Terrace',)); h = np.maximum(lerp(BEACH, s), lerp(CLIFF, c)); return h + np.where(h < -4, wob(X * 1.7, Z * 1.7) * .35, 0)
# ===== tekstur dari atas =====
def noise(cells, n=N):
    g = R.uniform(-1, 1, (cells + 1, cells + 1)); t = np.linspace(0, cells, n, endpoint=False); i = t.astype(int); f = t - i; f = f * f * (3 - 2 * f)
    a = g[i][:, i] * (1 - f)[None] + g[i][:, i + 1] * f[None]; b = g[i + 1][:, i] * (1 - f)[None] + g[i + 1][:, i + 1] * f[None]; return a * (1 - f)[:, None] + b * f[:, None]
axis = (np.arange(N) + .5) / N * SPAN - SPAN / 2; X, Y = np.meshgrid(axis, axis); H = height(X, -Y)
ease = lambda lo, hi, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - lo) / (hi - lo), 0, 1))
rip = np.sin((X * .5 + Y * .86) * .8 + noise(24) * 5); blot = noise(14) * .5 + noise(34) * .32 + noise(80) * .18
col = np.array([.87, .785, .60]) * (1 + .05 * noise(60) + .03 * noise(256))[..., None]; col *= (1 - .14 * ease(1.4, .1, H))[..., None]; col *= (1 + .05 * rip * ease(-.5, -3, H))[..., None]
weed = ease(.16, .4, blot) * ease(-4, -7, H) * .7; col = col * (1 - weed[..., None]) + np.array([.27, .42, .36]) * weed[..., None]
deep = ease(-5, -30, H); col = col * (1 - deep[..., None]) + DEEP * deep[..., None]
h = rip * .12 * ease(-.5, -3, H) + noise(256) * .12; gy, gx = np.gradient(h); nrm = np.dstack([-gx * 1.5, -gy * 1.5, np.ones_like(h)]); nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
def image(name, a):
    im = bpy.data.images.new(name, N, N); q = np.ones((N, N, 4), np.float32); q[..., :3] = np.clip(a, 0, 1)
    if 'Color' not in name: im.colorspace_settings.name = 'Non-Color'
    im.pixels.foreach_set(q.ravel()); im.filepath_raw = f'{TEX}/{name}.png'; im.file_format = 'PNG'; im.save(); return im
def material(name, color, normal, rough=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Metallic'].default_value = 0; b.inputs['Roughness'].default_value = .95
    def tex(im): n = t.nodes.new('ShaderNodeTexImage'); n.image = im; return n.outputs[0]
    t.links.new(tex(color), b.inputs['Base Color'])
    if rough: t.links.new(tex(rough), b.inputs['Roughness'])
    n = t.nodes.new('ShaderNodeNormalMap'); t.links.new(tex(normal), n.inputs['Color']); t.links.new(n.outputs[0], b.inputs['Normal']); return m
sand = material('Foot', image(f'Foot{NAME}_Color', col), image(f'Foot{NAME}_Normal', nrm * .5 + .5))
def load(n): im = bpy.data.images.load(f'{TEX}/{n}.png'); im.colorspace_settings.name = 'sRGB' if 'Color' in n else 'Non-Color'; return im
rock = material('Rock', load('Rock_Color'), load('Rock_Normal'), load('Rock_Roughness'))
# ===== ubin lereng: dipecah supaya kolisi tiap bagian tetap mengikuti cekungan laguna =====
n = 2 * HALF // CELL; g = np.arange(n + 1) * CELL - HALF; GX, GZ = np.meshgrid(g, g, indexing='ij'); GH = height(GX, GZ); dx, dz = np.gradient(GH, CELL); step = n // TILES; total = 0
def add(name, me, mat):
    me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); c = np.array([(v.co.x, v.co.z, -v.co.y) for v in me.vertices]); lo, hi = c.min(0), c.max(0); m = (lo + hi) / 2
    print(f'\t{{ "{name}", Vector3.new({m[0]:.3f}, {m[1]:.3f}, {m[2]:.3f}) }}, -- ukuran', [round(float(q), 2) for q in hi - lo], len(me.polygons)); return o
for ti in range(TILES):
    for tj in range(TILES):
        I0, J0 = ti * step, tj * step; ids = {}; co = []; no = []; fa = []
        def v(i, j):
            if (i, j) not in ids: ids[i, j] = len(co); co.append((float(g[i]), -float(g[j]), float(GH[i, j]))); q = np.array([-dx[i, j], dz[i, j], 1.]); f = min(max((-14 - GH[i, j]) / 22, 0), 1); q = q / np.linalg.norm(q) * (1 - f) + np.array([0, 0, 1.]) * f; no.append(tuple(q / np.linalg.norm(q)))
            return ids[i, j]
        for i in range(I0, I0 + step):
            for j in range(J0, J0 + step):
                if max(GH[i, j], GH[i + 1, j], GH[i, j + 1], GH[i + 1, j + 1]) < -44.5: continue
                a, b, c, d = v(i, j), v(i + 1, j), v(i + 1, j + 1), v(i, j + 1); fa += [(a, c, b), (a, d, c)] if (i + j) % 2 else [(a, d, b), (b, d, c)]
        if not fa: continue
        me = bpy.data.meshes.new(f'Foot_{ti}{tj}'); me.from_pydata(co, [], fa); uv = me.uv_layers.new(name='UVMap')
        for p in me.polygons:
            p.use_smooth = True
            for l in p.loop_indices: q = me.vertices[me.loops[l].vertex_index].co; uv.data[l].uv = (q.x / SPAN + .5, q.y / SPAN + .5)
        me.normals_split_custom_set_from_vertices(no); add(me.name, me, sand); total += len(fa)
# ===== batu besar di dasar, tidak di jalur kapal =====
rng = random.Random(3); bm = bmesh.new(); used = []
hh = lambda x, z: float(height(np.array([[x]]), np.array([[z]]))[0, 0])
LAND = [b for b in BL if b['Name'] in ('Hull', 'ShipHold', 'Quay')] if HARBOR else []; tries = 0
while len(used) < 46 and tries < 40000:
    x, z = rng.uniform(-COAST, COAST), rng.uniform(10 - COAST, COAST - 10); y = hh(x, z); s = rng.uniform(4, 8) if y > -9 else rng.uniform(7, 15)
    tries += 1
    if LAND and float(field(np.array([[x]]), np.array([[z]]), ('Hull', 'ShipHold', 'Quay'))[0, 0]) < s: continue   # tidak menembus lambung & alun-alun
    if not -30 < y < -2.5 or (y > -12 and y + s * .8 > -5.5) or any(math.dist((x, z), q[:2]) < q[2] + s for q in used): continue
    used.append((x, z, s)); M = __import__('mathutils').Matrix; V = __import__('mathutils').Vector; T = M.Translation((x, -z, y + s * .1)) @ M.Rotation(rng.uniform(0, 6.28), 4, 'Z') @ M.Rotation(rng.uniform(-.3, .3), 4, 'X')
    P = [bm.verts.new(T @ V((a * s / 2 * rng.uniform(.7, 1.15) * (.75 if c > 0 else 1), b * s / 2 * rng.uniform(.6, 1) * (.75 if c > 0 else 1), c * s * .4 * rng.uniform(.8, 1.1)))) for c in (-1, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    F = [bm.faces.new([P[i] for i in f]) for f in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]; bmesh.ops.bevel(bm, geom=list({e for f in F for e in f.edges}), offset=s * .08, segments=1, affect='EDGES')
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bmesh.ops.triangulate(bm, faces=bm.faces[:]); me = bpy.data.meshes.new('FootRocks'); bm.normal_update(); bm.to_mesh(me); uv = me.uv_layers.new(name='UVMap')
for p in me.polygons:
    a = max(range(3), key=lambda k: abs(p.normal[k]))
    for l in p.loop_indices: q = me.vertices[me.loops[l].vertex_index].co; uv.data[l].uv = tuple(q[k] / 16 for k in range(3) if k != a)
add('FootRocks', me, rock); print('UKURAN total', total)
# ===== garis pantai untuk buih: tepi pasir, urut per lingkaran =====
st = 3; ax = np.arange(-COAST, COAST + 1, st).astype(float); AX, AZ = np.meshgrid(ax, ax, indexing='ij'); D = 1.6 - height(AX, AZ); seg = {}
def cut(i, j, k, l): a, b = D[i, j], D[k, l]; t = a / (a - b); return (round(ax[i] + (ax[k] - ax[i]) * t, 3), round(ax[j] + (ax[l] - ax[j]) * t, 3))
for i in range(len(ax) - 1):
    for j in range(len(ax) - 1):
        q = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)); e = [cut(*q[m], *q[(m + 1) % 4]) for m in range(4) if (D[q[m]] < 0) != (D[q[(m + 1) % 4]] < 0)]
        for m in range(0, len(e) - 1, 2): seg.setdefault(e[m], []).append(e[m + 1]); seg.setdefault(e[m + 1], []).append(e[m])
loops = []; left = set(seg)
while left:
    p = next(iter(left)); L = [p]; left.discard(p)
    while True:
        q = [c for c in seg[L[-1]] if c in left]
        if not q: break
        L.append(q[0]); left.discard(q[0])
    if len(L) * st > 60: loops.append(L)
out = ['-- Garis pantai pulau berlubang untuk buih (Client/Shore/ShoreFoam). Dibuat otomatis oleh source/island_foot_hollow.py; jangan diedit.', '-- Tiap baris = satu lingkaran: { x, z, arah keluar x, arah keluar z } relatif pusat pulau.', 'return {']; cnt = 0
f1 = lambda x, z: -hh(x, z)
for L in loops:
    q = L[::max(1, round(10 / st / .78))]; row = []
    for x, z in q:
        gx, gz = f1(x + 2, z) - f1(x - 2, z), f1(x, z + 2) - f1(x, z - 2); m = math.hypot(gx, gz) or 1; row.append(f'{{ {x:.1f}, {z:.1f}, {gx / m:.2f}, {gz / m:.2f} }}')
    cnt += len(q); out.append('\t{\n\t\t' + ',\n\t\t'.join(row) + ',\n\t},')
out.append('} :: { { { number } } }'); open(f'{PLANS}/{NAME}Coast.luau', 'w', encoding='utf8', newline='\n').write('--!strict\n' + '\n'.join(out) + '\n'); print('UKURAN pantai', len(loops), 'lingkaran', cnt, 'titik')
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/IslandFoot{NAME}.blend'); bpy.ops.export_scene.gltf(filepath=f'{OUT}/IslandFoot{NAME}.glb', export_format='GLB', export_apply=True)
HARBOR or print('UKURAN dalam laguna', [round(hh(0, z), 1) for z in range(-60, 230, 20)])
# lebar alur kapal (dasar < -4,5) di tiap celah, diukur tegak lurus arah celahnya; paling sempit yang menentukan
for az in GAPS:
    a = math.radians(az); u = (math.sin(a), -math.cos(a)); worst = None
    for r in range(60, 260, 10):
        q = np.arange(-60, 61, 2.); h = height(u[0] * r - u[1] * q, u[1] * r + u[0] * q) < -4.5; best = run = 0; mid = 0
        for i, k in enumerate(h):
            run = run + 1 if k else 0
            if run > best: best, mid = run, q[i] - run
        if worst is None or best * 2 < worst[0]: worst = (best * 2, r, float(mid))
    print('UKURAN alur', az, 'tersempit', worst[0], 'stud di r', worst[1], 'geser', worst[2])
