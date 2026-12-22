# Kaki pulau (GM-28): lereng pasir dari pantai sampai dasar laut + batu + karang, dipakai semua pulau & Fortress.
#   blender --background --python island_foot.py   -> IslandFoot.glb + .blend, textures_island/Foot_*.png
# Ukuran satuan: pulau 100 x 100 stud (sisi balok "Ground" di +-50); di game X & Z ditarik mengikuti ukuran pulau, tinggi tetap.
# Warna pasir makin dalam makin menyatu dengan warna air (DEEP = WorldConfig.Seabed.Color), jadi tepinya larut sendiri.
# Setelah diimpor: code/assets/generators/IslandFoot.luau. Koordinat Blender: Z = atas, permukaan laut = 0.
import bpy, bmesh, math, os, random
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.normpath(f'{HERE}/..'); TEX = f'{OUT}/textures_island'
exec(compile(open(f'{HERE}/zfight.py', encoding='utf8').read(), 'zfight.py', 'exec'), globals())
bpy.ops.wm.read_factory_settings(use_empty=True)
HALF, SEG, N = 50, 96, 1024
DEEP = np.array([22, 104, 132]) / 255
# (s = jarak dari pusat dibanding setengah lebar pulau, tinggi)
PROFILE = [(.86, 3.5), (1.0, 3.3), (1.06, 2.1), (1.16, 0), (1.26, -1.7), (1.38, -3.1), (1.6, -3.5), (1.85, -4.1), (2.05, -7), (2.25, -14), (2.5, -25), (2.8, -37), (3.05, -44), (3.12, -46)]   # 1.38-1.85 = paparan dangkal yang terlihat dari atas air
SPAN = 2 * HALF * 3.12 * 1.3    # lebar bidang tekstur (stud)
rng = random.Random(11)
PH = [(k, rng.uniform(0, 6.28), rng.uniform(.5, 1) / k ** .6) for k in (2, 3, 5, 7, 11)]
def wobble(a): return sum(w * math.sin(k * a + p) for k, p, w in PH) / 2.2
def spot(s, a):                 # titik (x, y) pada garis jarak s: kotak di dekat pantai, makin jauh makin bulat
    far = min(max((s - 1) / 1.1, 0), 1); p = 14 * (1 - far) ** 2 + 2.4; c, d = math.cos(a), math.sin(a)
    r = HALF * (1 + (s - 1) * (1 + .3 * wobble(a) * min((s - 1) * 6, 1))) if s > 1 else HALF * s
    r /= (abs(c) ** p + abs(d) ** p) ** (1 / p); return r * c, r * d
def height(s):
    for (s0, z0), (s1, z1) in zip(PROFILE, PROFILE[1:]):
        if s <= s1: return z0 + (z1 - z0) * max(s - s0, 0) / (s1 - s0)
    return PROFILE[-1][1]

def finish(name, bm, uv, mat, smooth):
    me = bpy.data.meshes.new(name); bm.normal_update(); bm.to_mesh(me); bm.free(); layer = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        p.use_smooth = smooth
        for l in p.loop_indices: layer.data[l].uv = uv(me.vertices[me.loops[l].vertex_index].co, p.normal)
    me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); me.calc_loop_triangles()
    lo, hi = [[f(v.co[k] for v in me.vertices) for k in range(3)] for f in (min, max)]; c = [(a + b) / 2 for a, b in zip(lo, hi)]
    print(f'\t{name} = Vector3.new({c[0]:.4f}, {c[2]:.4f}, {-c[1]:.4f}), ukuran', [round(b - a, 3) for a, b in zip(lo, hi)], len(me.loop_triangles), 'tris'); return o
def image(name, a):
    im = bpy.data.images.new(name, a.shape[1], a.shape[0]); q = np.ones((*a.shape[:2], 4), np.float32); q[..., :3] = np.clip(a, 0, 1)
    if 'Color' not in name: im.colorspace_settings.name = 'Non-Color'
    im.pixels.foreach_set(q.ravel()); im.filepath_raw = f'{TEX}/{name}.png'; im.file_format = 'PNG'; im.save(); return im
def material(name, color, normal, rough=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Metallic'].default_value = 0
    def tex(im): n = t.nodes.new('ShaderNodeTexImage'); n.image = im; return n.outputs[0]
    t.links.new(tex(color), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .95
    if rough: t.links.new(tex(rough), b.inputs['Roughness'])
    n = t.nodes.new('ShaderNodeNormalMap'); t.links.new(tex(normal), n.inputs['Color']); t.links.new(n.outputs[0], b.inputs['Normal']); return m

# ===== Tekstur: satu gambar dari atas, warna mengikuti kedalaman =====
R = np.random.default_rng(4)
def noise(cells):               # derau halus (interpolasi kosinus), -1..1
    g = R.uniform(-1, 1, (cells + 1, cells + 1)); t = np.linspace(0, cells, N, endpoint=False); i = t.astype(int); f = t - i; f = f * f * (3 - 2 * f)
    a = g[i][:, i] * (1 - f)[None] + g[i][:, i + 1] * f[None]; b = g[i + 1][:, i] * (1 - f)[None] + g[i + 1][:, i + 1] * f[None]
    return a * (1 - f)[:, None] + b * f[:, None]
axis = (np.arange(N) + .5) / N * SPAN - SPAN / 2; X, Y = np.meshgrid(axis, axis); A = np.arctan2(Y, X); D = np.hypot(X, Y)
S = np.linspace(1, 3.12, 80); angles = np.linspace(-math.pi, math.pi, 361)
reach = np.array([[math.hypot(*spot(s, a)) for a in angles] for s in S]); Z = np.full((N, N), 3.4); found = np.zeros((N, N), bool)
near = np.stack([np.interp(A, angles, r) for r in reach])
for k in range(len(S) - 1):
    m = (D >= near[k]) & (D < near[k + 1]); f = (D[m] - near[k][m]) / (near[k + 1][m] - near[k][m]); Z[m] = [height(S[k] + (S[k + 1] - S[k]) * q) for q in f]
Z[D >= near[-1]] = -46
ease = lambda lo, hi, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - lo) / (hi - lo), 0, 1))
blot = noise(9) * .5 + noise(22) * .32 + noise(54) * .18
ripple = np.sin((X * .5 + Y * .86) * 1.15 + noise(14) * 5)
SAND = np.array([.85, .765, .585]); WEED = np.array([.27, .40, .33])
col = SAND * (1 + .05 * noise(40) + .025 * noise(256))[..., None]
col *= (1 - .14 * ease(1.6, .2, Z))[..., None]                                  # pasir basah di garis air
col *= (1 + .045 * ripple * ease(-.5, -3, Z))[..., None]                        # riak pasir di bawah air
weed = ease(.1, .34, blot) * ease(-2, -3.6, Z) * .8; col = col * (1 - weed[..., None]) + WEED * weed[..., None]
deep = ease(1.5, -20, Z) ** .9; col = col * (1 - deep[..., None]) + DEEP * deep[..., None]
h = ripple * .12 * ease(-.5, -3, Z) + noise(256) * .12; gy, gx = np.gradient(h); nrm = np.dstack([-gx * 1.5, -gy * 1.5, np.ones_like(h)]); nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
sand = material('Foot', image('Foot_Color', col), image('Foot_Normal', nrm * .5 + .5))   # tanpa peta roughness: gagal tampil di Studio
def load(n): im = bpy.data.images.load(f'{TEX}/{n}.png'); im.colorspace_settings.name = 'sRGB' if 'Color' in n else 'Non-Color'; return im
rock = material('Rock', load('Rock_Color'), load('Rock_Normal'), load('Rock_Roughness'))

# ===== Lereng =====
bm = bmesh.new(); rings = []
for s, z in PROFILE:
    ring = []
    for i in range(SEG):
        a = 2 * math.pi * i / SEG; x, y = spot(s, a); bump = wobble(a * 2 + s * 5) * (.25 if 1.35 < s < 1.9 else .9 if s > 1.9 else 0); ring.append(bm.verts.new((x, y, z + bump)))
    rings.append(ring)
bm.faces.new(rings[0])
for a, b in zip(rings, rings[1:]):
    for i in range(SEG): j = (i + 1) % SEG; bm.faces.new((a[i], b[i], b[j], a[j]))
bm.faces.new(rings[-1][::-1])
slope = finish('FootSand', bm, lambda v, n: (v.x / SPAN + .5, v.y / SPAN + .5), sand, True)
# Normal di bagian bawah dibuat makin tegak supaya cahayanya sama dengan lantai laut: tepinya tidak terlihat sebagai garis.
flat = lambda z: min(max((-14 - z) / 22, 0), 1)
slope.data.normals_split_custom_set_from_vertices([tuple(v.normal.lerp(Vector((0, 0, 1)), flat(v.co.z)).normalized()) for v in slope.data.vertices])

# ===== Batu: balok besar yang tertanam, beberapa muncul di atas air =====
bm = bmesh.new()
def boulder(x, y, z, size):
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rng.uniform(0, 6.28), 4, 'Z') @ Matrix.Rotation(rng.uniform(-.3, .3), 4, 'X')
    q = [size * rng.uniform(.8, 1.25), size * rng.uniform(.65, 1), size * rng.uniform(.6, .85)]
    V = [bm.verts.new(M @ Vector((sx * q[0] / 2 * (rng.uniform(.6, .85) if sz > 0 else 1), sy * q[1] / 2 * (rng.uniform(.6, .85) if sz > 0 else 1), sz * q[2] / 2 * rng.uniform(.85, 1.1)))) for sz in (-1, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    F = [bm.faces.new([V[i] for i in f]) for f in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
    bmesh.ops.bevel(bm, geom=list({e for f in F for e in f.edges}), offset=size * .07, segments=1, affect='EDGES')
used = []
def free(x, y, r):
    if any(math.hypot(x - a, y - b) < r + c for a, b, c in used): return False
    used.append((x, y, r)); return True
for lo, hi, big, small, count, lift in ((1.12, 1.25, 9, 4, 12, .12), (1.36, 1.9, 6, 2.5, 22, -.12), (1.95, 2.75, 15, 7, 14, 0)):
    made = 0
    while made < count:
        s, a, size = rng.uniform(lo, hi), rng.uniform(0, 6.28), rng.uniform(small, big); x, y = spot(s, a)
        if free(x, y, size * .75): boulder(x, y, height(s) + size * lift, size); made += 1
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
def box(v, n): a = max(range(3), key=lambda k: abs(n[k])); q = [(v.y, v.z), (v.x, v.z), (v.x, v.y)][a]; return q[0] / 16 + a * .37, q[1] / 16
rocks = finish('FootRocks', bm, box, rock, False)

# ===== Karang: gerombol cabang tumpul =====
bm = bmesh.new(); made = 0
while made < 15:
    s, a = rng.uniform(1.4, 2.05), rng.uniform(0, 6.28); x, y = spot(s, a)
    if not free(x, y, 3): continue
    made += 1
    for k in range(6):
        t = k * 1.05 + rng.uniform(-.2, .2); lean = rng.uniform(.25, .6); L = rng.uniform(1.2, 2.3); d = Vector((math.cos(t) * lean, math.sin(t) * lean, 1)).normalized(); foot = Vector((x, y, height(s) - 1.6)) + Vector((d.x, d.y, 0)) * 1.4
        side = d.orthogonal().normalized(); up = d.cross(side); R2 = [[bm.verts.new(foot + d * (L + 1.6) * h + (side * math.cos(i * 1.2566) + up * math.sin(i * 1.2566)) * r) for i in range(5)] for h, r in ((0, .75), (.8, .5), (1, .25))]
        bm.faces.new(R2[0][::-1]); bm.faces.new(R2[-1])
        for p, q in zip(R2, R2[1:]):
            for i in range(5): bm.faces.new((p[i], p[(i + 1) % 5], q[(i + 1) % 5], q[i]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); coral = finish('FootCoral', bm, box, rock, False)

zcheck([slope, rocks, coral], [game_box('Ground', (0, -3, 0), (100, 14, 100)), game_box('Seabed', (0, -42, 0), (700, 4, 700))])
print('PEMERIKSAAN LOLOS')
bpy.ops.export_scene.gltf(filepath=f'{OUT}/IslandFoot.glb', export_format='GLB', export_materials='EXPORT'); bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/IslandFoot.blend')
# Pratinjau
import sys
if '--' in sys.argv:
    sc = bpy.context.scene; bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -3)); bpy.context.object.scale = (100, 100, 14)
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); cam.location = (150, -190, 130); cam.rotation_euler = (Vector((0, 0, -12)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.clip_end = 2000
    sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sc.collection.objects.link(sun); sun.data.energy = 3; sun.rotation_euler = (.6, .3, 0); sc.camera = cam
    sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.color_type = 'TEXTURE'; sc.render.resolution_x, sc.render.resolution_y = 1100, 700; sc.render.filepath = sys.argv[-1]; bpy.ops.render.render(write_still=True)
