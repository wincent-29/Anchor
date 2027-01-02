# Model Dual Dagger rev 2: naval dirk lurus, dua mata, ramping (SATU belati; perakit menggandakannya ke tangan kiri). Acuan: vault Ref_Dual_Dagger. Jalankan:
#   blender --background --python dual_dagger.py -- <folder sementara>
# Hasil: ../DualDagger.{blend,glb}, ../textures_tools/DualDagger_{Color,Normal,ORM}.png, ../../ui/tools/DualDagger.png,
#        <folder>/model_*.png (tampak cek).
# Sumbu tulisan di file ini = ruang tangan Roblox: -Z ujung bilah, +Y atas, titik asal pusat genggaman, 1 unit = 1 stud.
# Ke Blender: (x, y, z) -> (x, -z, y). Ekspor glTF Y-up mengembalikannya persis ke (x, y, z).
import bpy, math, os, sys
import numpy as np
from mathutils import Vector as V
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.normpath(f'{HERE}/..'); TMP = sys.argv[sys.argv.index('--') + 1]
exec(open(f'{HERE}/zfight.py', encoding='utf8').read())
NAME = 'DualDagger'; TIP, HILT, POMMEL = -3.36, -.58, .56
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; B = lambda p: (p[0], -p[2], p[1])

# ---------- tekstur: satu atlas. v 0..0,5 baja | 0,5..0,68 kuningan | 0,68..0,94 kayu gagang | 0,94..1 tidak dipakai
N = 1024; rng = np.random.default_rng(7)
def noise(h, w, sy, sx):   # derau halus berulang, -1..1
    fy, fx = np.fft.fftfreq(h)[:, None], np.fft.rfftfreq(w)[None]; q = np.fft.irfft2(np.fft.rfft2(rng.standard_normal((h, w))) * np.exp(-2 * math.pi ** 2 * ((fy * sy) ** 2 + (fx * sx) ** 2)), (h, w)); return q / (np.abs(q).max() + 1e-9)
col, rough, metal, hgt = np.zeros((N, N, 3)), np.zeros((N, N)), np.zeros((N, N)), np.zeros((N, N))
def band(a, b, c, r, m, h): col[a:b], rough[a:b], metal[a:b], hgt[a:b] = np.clip(c, 0, 255) / 255, r, m, h
rgb = lambda *c: np.array(c, float)
h, w = 512, N; v, u = np.mgrid[0:h, 0:w]; v = v / h; u = u / w; side = np.minimum(v, 1 - v) * 2   # side 0 = mata bilah, 1 = tengah
flow = np.sin((side * 9 + noise(h, w, 26, 120) * 2.2) * math.pi); grain = noise(h, w, 1.1, 70); cloud = noise(h, w, 40, 90)
edge = np.clip(1 - side / .2, 0, 1); edge = edge * edge * (3 - 2 * edge); root = np.clip(1 - u / .14, 0, 1)
band(0, 512, rgb(136, 137, 138) + (flow * 2.6 + grain * 5 + cloud * 7)[..., None] + (edge * 44)[..., None] - (root * 16)[..., None], np.clip(.43 + cloud * .07 + grain * .04 - edge * .1 + root * .08, .2, 1), 1, grain * .35 + flow * .12 * (1 - edge))
h = 184; c = noise(h, w, 22, 30); g = noise(h, w, 2, 6); band(512, 696, rgb(121, 98, 63) + (c * 14 + g * 4)[..., None] * rgb(1, .95, .8), np.clip(.56 - c * .08, .2, 1), 1, g * .5 + c * .4)
h = 268; long = noise(h, w, 1.6, 90); vein = noise(h, w, 5, 160); c = noise(h, w, 40, 60)                                  # kayu gelap: serat memanjang, kontras rendah
band(696, 964, rgb(80, 57, 44) + (long * 9 + vein * 11 + c * 6)[..., None] * rgb(1, .84, .74), np.clip(.62 - c * .05 + long * .04, 0, 1), 0, long * .8 + vein * .6)
gx, gy = (np.roll(hgt, -1, 1) - np.roll(hgt, 1, 1)) / 2, (np.roll(hgt, -1, 0) - np.roll(hgt, 1, 0)) / 2
for a in (0, 512, 696): gy[a] = gy[(a - 1) % N] = 0
n = np.dstack([-gx * .55, -gy * .55, np.ones((N, N))]); n /= np.linalg.norm(n, axis=2, keepdims=True)
os.makedirs(f'{OUT}/textures_tools', exist_ok=True); IM = {}
for k, a in (('Color', col), ('Normal', n * .5 + .5), ('ORM', np.dstack([np.ones((N, N)), rough, metal]))):
    i = bpy.data.images.new(f'{NAME}_{k}', N, N, alpha=False); i.colorspace_settings.name = 'sRGB' if k == 'Color' else 'Non-Color'
    i.pixels = np.dstack([a, np.ones((N, N))]).astype('f4').ravel(); i.filepath_raw = f'{OUT}/textures_tools/{NAME}_{k}.png'; i.file_format = 'PNG'; i.save(); IM[k] = i
M = bpy.data.materials.new(NAME); M.use_nodes = True; nt = M.node_tree; bs = nt.nodes['Principled BSDF']; L = nt.links.new; T = {}
for k, i in IM.items(): T[k] = nt.nodes.new('ShaderNodeTexImage'); T[k].image = i
sep, nm = nt.nodes.new('ShaderNodeSeparateColor'), nt.nodes.new('ShaderNodeNormalMap')
L(T['Color'].outputs[0], bs.inputs['Base Color']); L(T['ORM'].outputs[0], sep.inputs[0]); L(sep.outputs[1], bs.inputs['Roughness']); L(sep.outputs[2], bs.inputs['Metallic']); L(T['Normal'].outputs[0], nm.inputs[1]); L(nm.outputs[0], bs.inputs['Normal'])

# ---------- bentuk
vs, fs, uvs = [], [], []
def skin(rings, UV, closed=True, cap=(True, True)):   # rings = daftar cincin titik; UV(i, j) untuk cincin i & titik j (j boleh = n)
    b = len(vs); n = len(rings[0]); [vs.extend(r) for r in rings]
    for i in range(len(rings) - 1):
        for j in range(n if closed else n - 1):
            k = (j + 1) % n; fs.append((b + i * n + j, b + i * n + k, b + i * n + n + k, b + i * n + n + j)); uvs.append((UV(i, j), UV(i, j + 1), UV(i + 1, j + 1), UV(i + 1, j)))
    for on, i in zip(cap, (0, len(rings) - 1)):
        if on: q = list(range(n)); q = q[::-1] if i == 0 else q; fs.append(tuple(b + i * n + j for j in q)); uvs.append(tuple(UV(i, j) for j in q))
def zone(a, b): return lambda s, t: (s, a + .006 + (b - a - .012) * t)
STEEL, BRASS, WOOD = zone(0, .5), zone(.5, .68), zone(.68, .941)
# Bilah dirk: dua mata, ±10 kali lebih panjang daripada lebarnya, meruncing pelan lalu melengkung ke ujung, parit di tengah sampai 58% panjangnya
st = [0, .03, .1, .2, .3, .42, .52, .58, .64, .7, .76, .82, .87, .91, .945, .97, .988, 1]; R = []; LEN = HILT - TIP
def wid(k): return (.15 - .045 * k) * (1 - max(0, (k - .6) / .4) ** 2.7) + .002
def fuller(k): return max(0, min(1, (.58 - k) / .08)) * min(1, max(0, (k - .015) / .04))
for k in st:
    w_ = wid(k); t = .055 * (1 - .4 * k) * min(1, w_ / .08 + .12); f = fuller(k); z = HILT - LEN * k
    half = [(0, -w_), (t * .5, -w_ * .72), (t, -w_ * .3), (t * (1 - .55 * f), 0), (t, w_ * .3), (t * .5, w_ * .72), (0, w_)]
    R.append([(x, y, z) for x, y in half] + [(-x, y, z) for x, y in half[-2:0:-1]])
cross = [0, .14, .35, .5, .65, .86, 1, .86, .65, .5, .35, .14, 0]
skin(R, lambda i, j: STEEL(st[i], cross[j]))
def lathe(prof, rx, ry, Z, n=18, z0=None):   # prof = [(z, pengali jari-jari)]
    a = [2 * math.pi * j / n for j in range(n)]; z0, z1 = prof[0][0], prof[-1][0]
    skin([[(math.sin(q) * rx * r, -math.cos(q) * ry * r, z) for q in a] for z, r in prof], lambda i, j: Z((prof[i][0] - z0) / (z1 - z0) * (1 if Z is WOOD else .35), j / n))
def tube(path, rad, Z, n=8, scale=.3):
    P = [V(p) for p in path]; rings = []; d = 0; D = [0]
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); s = t.cross(V((1, 0, 0))).normalized(); x = s.cross(t); r = rad[i]
        rings.append([tuple(p + (x * math.cos(2 * math.pi * j / n) + s * math.sin(2 * math.pi * j / n)) * r) for j in range(n)]); D.append(D[-1] + ((P[i + 1] - p).length if i + 1 < len(P) else 0))
    skin(rings, lambda i, j: Z(D[i] * scale, j / n))
def curve(P, m):   # Catmull-Rom
    P = [V(p) for p in P]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; o = []
    for i in range(1, len(P) - 2):
        for k in range(m): t = k / m; a, b, c, d = P[i - 1:i + 3]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return o + [P[-2]]
def oct(prof, rx, ry, Z, cut=.42):   # seperti lathe, tetapi bersegi delapan (sisi datar di X & Y); prof = [(z, pengali)]
    q = [(-1, -cut), (-1, cut), (-cut, 1), (cut, 1), (1, cut), (1, -cut), (cut, -1), (-cut, -1)]; z0, z1 = prof[0][0], prof[-1][0]
    skin([[(x * rx * r, y * ry * r, z) for x, y in q] for z, r in prof], lambda i, j: Z((prof[i][0] - z0) / (z1 - z0) * (1 if Z is WOOD else .3), j / 8))
lathe([(-.636, .8), (-.628, .92), (-.606, 1), (-.545, 1), (-.52, .92), (-.512, .74)], .1, .212, BRASS, 28)                   # cangkang kecil di tengah pelindung
for s in (1, -1):                                                                                                         # lengan pelindung pendek, sedikit condong ke bilah, ujung bulat pipih
    c = curve([(0, s * .1, -.566), (0, s * .2, -.571), (0, s * .29, -.585), (0, s * .36, -.606)], 3); m = len(c) - 1; tube(c, [.05 - .012 * math.sin(math.pi * i / m) + .001 * i / m for i in range(m + 1)], BRASS, 14)
    e, d = V(c[-1]), (V(c[-1]) - V(c[-2])).normalized(); tube([e + d * (.018 - .056 * math.cos(math.pi * i / 8)) for i in range(9)], [.056 * math.sin(math.pi * (.06 + .88 * i / 8)) for i in range(9)], BRASS, 16)
lathe([(-.53, .9), (-.515, 1.04), (-.475, 1.04), (-.46, .94)], .108, .132, BRASS)                                          # cincin depan
g = 10; oct([(-.49 + .92 * i / g, .82 + .2 * math.sin(math.pi * (i / g) ** 1.25)) for i in range(g + 1)], .112, .142, WOOD)   # gagang kayu bersegi, gembung ke arah kelingking
def girth(z): return .82 + .2 * math.sin(math.pi * max(0, (z + .49) / .92) ** 1.25)
for z in (-.24, -.02, .2): k = girth(z); oct([(z - .026, k * .98), (z - .014, k * 1.1), (z + .014, k * 1.1), (z + .026, k * .98)], .112, .142, BRASS)   # tiga simpai kuningan
oct([(.4, .9), (.415, 1.1), (.445, 1.2), (.5, 1.2), (.535, 1.06), (POMMEL, .7)], .118, .142, BRASS)                         # pommel topi datar bersegi
me = bpy.data.meshes.new(NAME); me.from_pydata([B(p) for p in vs], [], fs); uv = me.uv_layers.new(name='UVMap'); [setattr(uv.data[i], 'uv', q) for i, q in enumerate(q for f in uvs for q in f)]
me.materials.append(M); ob = bpy.data.objects.new(NAME, me); S.collection.objects.link(ob)
import bmesh
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
for p in me.polygons: p.use_smooth = True
me.set_sharp_from_angle(angle=math.radians(38)); me.update(); bpy.context.view_layer.update()
zcheck([ob]); me.calc_loop_triangles(); print('TRIS', len(me.loop_triangles), 'ukuran', [round(q, 3) for q in ob.dimensions])
bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
bpy.ops.export_scene.gltf(filepath=f'{OUT}/{NAME}.glb', export_format='GLB', use_selection=True, export_tangents=False); bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/{NAME}.blend')

# ---------- render cek & ikon
def light(rot, e, c): l = bpy.data.lights.new('s', 'SUN'); l.energy = e; l.color = c; l.angle = .3; o = bpy.data.objects.new('s', l); o.rotation_euler = [math.radians(q) for q in rot]; S.collection.objects.link(o)
light((40, 25, 0), 3.2, (1, .95, .86)); light((-60, 160, 0), 1.2, (.75, .85, 1))
W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.62, .7, .78, 1); W.node_tree.nodes['Background'].inputs[1].default_value = .8
S.render.engine = 'BLENDER_EEVEE'; S.eevee.taa_render_samples = 64; S.view_settings.view_transform = 'Standard'; S.render.film_transparent = True
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera = cam; cam.data.type = 'ORTHO'
def shot(path, pos, tgt, size, scale, roll=0):
    P, Q = V(B(pos)), V(B(tgt)); cam.location = P; q = (Q - P).to_track_quat('-Z', 'Y'); cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = q @ __import__('mathutils').Quaternion((0, 0, 1), roll)
    cam.data.ortho_scale = scale; S.render.resolution_x, S.render.resolution_y = size; S.render.filepath = path; bpy.ops.render.render(write_still=True)
shot(f'{TMP}/model_side.png', (20, 0, -1.4), (0, 0, -1.4), (1600, 420), 4.3); shot(f'{TMP}/model_top.png', (0, 20, -1.4001), (0, 0, -1.4), (1600, 420), 4.3, math.pi / 2)
shot(f'{TMP}/model_hilt.png', (9, 5, -9), (0, 0, -.1), (1100, 800), 1.7); shot(f'{TMP}/model_persp.png', (12, 7, -10), (0, 0, -1.2), (1100, 800), 3.6)
# ikon: dua belati bersilang, dari model yang sama
C = Matrix.Translation((0, 0, 0)); ob.matrix_world = Matrix.Translation(V(B((0, .0, 0)))) ; d = ob.copy(); S.collection.objects.link(d)
def lay(o, ang, x): o.matrix_world = Matrix.Translation(V((x, 0, 0))) @ Matrix.Rotation(ang, 4, 'X') @ Matrix.Translation(V((0, -1.4, 0)))
lay(ob, math.radians(45), .12); lay(d, math.radians(135), -.12); d.scale = d.scale
os.makedirs(f'{OUT}/../ui/tools', exist_ok=True); cam.data.ortho_scale = 3.5; shot(f'{OUT}/../ui/tools/{NAME}.png', (20, .0, 0), (0, .0, 0), (256, 256), 3.2)
