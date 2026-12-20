# Monolith Beacon (GM-06): menara suar batu polos, 3 balok bertumpuk dengan celah di antaranya + cincin gelombang cahaya.
#   blender --background --python monolith.py   -> Monolith.glb + .blend, mencetak pusat mesh (CENTERS di perakit)
# Celah bercahaya, bara, dan kolisi adalah Part dari BeaconConfig.Shape; angkanya diulang di GAME di bawah untuk zfight.
# Setelah diimpor: code/assets/generators/Monolith.luau. Koordinat Blender: Z = atas, 1 unit = 1 stud, kaki = titik asal.
import bpy, bmesh, math, os
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.normpath(f'{HERE}/..')
exec(compile(open(f'{HERE}/zfight.py', encoding='utf8').read(), 'zfight.py', 'exec'), globals())
bpy.ops.wm.read_factory_settings(use_empty=True)
TILE = 16        # stud per ulangan tekstur
RING = 10        # jari-jari cincin di file; di game ukurannya ditarik BeaconWave
# (alas z, puncak z, lebar alas, lebar puncak, bevel)
BLOCKS = [(-.5, 1.5, 12, 11.6, .22), (1.3, 3.0, 9.4, 9.0, .22), (3.4, 9.8, 7.0, 6.4, .22), (10.2, 16.2, 6.2, 5.6, .22), (16.6, 21.6, 5.4, 4.9, .22)]
# (nama, pusat y, ukuran xyz) Part yang terlihat di game
GAME = [('Glow1', 3.2, (6.3, .6, 6.3)), ('Glow2', 10.0, (5.7, .6, 5.7)), ('Glow3', 16.4, (5.0, .6, 5.0)), ('Glow4', 21.8, (4.5, .6, 4.5)), ('Coal', 24.0, (4.4, .6, 4.4)), ('Beacon', 12.2, (4, 22.4, 4))]

def square(w, z): return [(sx * w / 2, sy * w / 2, z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
def solid(bm, rings, bevel):     # susunan cincin persegi dari bawah ke atas, tertutup di kedua ujung
    R = [[bm.verts.new(p) for p in r] for r in rings]; F = [bm.faces.new(R[0][::-1]), bm.faces.new(R[-1])]
    for a, b in zip(R, R[1:]): F += [bm.faces.new((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i])) for i in range(4)]
    bmesh.ops.recalc_face_normals(bm, faces=F)
    bmesh.ops.bevel(bm, geom=list({e for f in F for e in f.edges}), offset=bevel, segments=2, profile=.6, affect='EDGES')
def finish(name, bm, smooth=False):
    me = bpy.data.meshes.new(name); bm.normal_update(); bm.to_mesh(me); bm.free(); uv = me.uv_layers.new(name='UVMap')
    for p in me.polygons:        # proyeksi kotak; tiap sisi digeser supaya tidak kembar
        a = max(range(3), key=lambda k: abs(p.normal[k])); s = (a * 2 + (p.normal[a] > 0)) * .37; p.use_smooth = smooth
        for l in p.loop_indices:
            v = me.vertices[me.loops[l].vertex_index].co; q = [(v.y, v.z), (v.x, v.z), (v.x, v.y)][a]; uv.data[l].uv = (q[0] / TILE + s, q[1] / TILE + s * .5)
    m = bpy.data.materials.new(name); m.use_nodes = True; me.materials.append(m)
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    lo, hi = [[f(v.co[k] for v in me.vertices) for k in range(3)] for f in (min, max)]; c = [(a + b) / 2 for a, b in zip(lo, hi)]; me.calc_loop_triangles()
    print(f'\t{name} = Vector3.new({c[0]:.4f}, {c[2]:.4f}, {-c[1]:.4f}), ukuran', [round(b - a, 3) for a, b in zip(lo, hi)], len(me.loop_triangles), 'tris'); return o

bm = bmesh.new()
for z0, z1, w0, w1, b in BLOCKS: solid(bm, [square(w0, z0), square(w1, z1)], b)
# kepala: melebar, lalu bibir tungku rata dengan lubang di tengah
solid(bm, [square(5.2, 22.0), square(6.8, 23.8), square(6.8, 24.8), square(4.8, 24.8), square(4.8, 23.6)], .14)
stone = finish('MonolithStone', bm)

bm = bmesh.new(); N = 64          # cincin: irisan segitiga landai, sisi luar tegak
P = [(RING, 0), (RING, 1), (RING * .9, 0)]
V = [[bm.verts.new((r * math.cos(2 * math.pi * i / N), r * math.sin(2 * math.pi * i / N), z)) for r, z in P] for i in range(N)]
for i in range(N):
    for k in range(3): bm.faces.new((V[i][k], V[(i + 1) % N][k], V[(i + 1) % N][(k + 1) % 3], V[i][(k + 1) % 3]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
ring = finish('MonolithRing', bm, True)

zcheck([stone], [game_box(n, (0, y, 0), s) for n, y, s in GAME])
print('PEMERIKSAAN LOLOS')
ring.location.x = 30
bpy.ops.export_scene.gltf(filepath=f'{OUT}/Monolith.glb', export_format='GLB', export_materials='EXPORT'); bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/Monolith.blend')
