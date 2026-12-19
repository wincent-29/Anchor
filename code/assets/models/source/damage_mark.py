# Tanda kerusakan tingkat 1-5, SATU bentuk untuk semua bahan (kayu, batu, plester, genteng). Tumbuh dari benih yang sama,
# jadi tingkat 5 = tingkat 4 yang melebar. Tiap tanda = satu bidang hasil potongan (tanpa permukaan bertumpuk), dua bagian:
#   Dark = retak & lubang, warna netral gelap;  Edge = bibir pucat tembus pandang, jadi warnanya ikut bahan di bawahnya.
#   blender --background --python damage_mark.py -- export            -> DamageMarks.glb + .blend, mencetak pusat mesh
#   blender --background --python damage_mark.py -- <folder tekstur Fortress> <folder hasil render>
# Setelah diimpor: code/assets/generators/DamageMarks.luau. Di game: Server/World/DamageMark.
# Koordinat: permukaan = bidang XY, keluar = +Z, 1 unit = 1 stud pada skala 1. Ukuran per komponen = skala (SCALE).
import bpy, math, random, sys, os
from mathutils import Vector as V
from mathutils.geometry import delaunay_2d_cdt
HERE = os.path.dirname(os.path.abspath(__file__)); LEVELS = 5; LIFT = .1
SCALE = dict(ship=.45, wall=1.35)

def ccw(p):
    a = sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))
    return p if a > 0 else p[::-1]
def walk(p, ang, length, step, wob, rnd):
    p = V(p); out = [p.copy()]; n = max(2, round(length / step))
    for i in range(n): a = ang + rnd.uniform(-wob, wob); p = p + V((math.cos(a), math.sin(a))) * length / n; out.append(p.copy())
    return out

class Mark:
    def __init__(s): s.polys = []
    def poly(s, tag, pts): s.polys.append((tag, ccw([V(p) for p in pts])))
    def crack(s, path, w0, e=.06):   # pita meruncing; bibir hanya di tepi bawah supaya terbaca sebagai celah
        n = len(path) - 1; L, R, RO, LO = [], [], [], []
        for i, p in enumerate(path):
            t = (path[min(i + 1, n)] - path[max(i - 1, 0)]).normalized(); q = V((-t.y, t.x)); f = i / n; w = w0 * (1 - f) ** .8 / 2; k = e * (1 - .7 * f)
            L.append(p + q * w); R.append(p - q * w); LO.append(p + q * (w + (k if q.y < 0 else 0))); RO.append(p - q * (w + (k if q.y > 0 else 0)))
        s.poly('crack', L[:-1] + [path[-1]] + R[:-1][::-1]); s.poly('edge', LO[:-1] + [path[-1]] + RO[:-1][::-1])
    def faces(s):   # -> titik 2D, [(wajah, bahan)]
        vs, fs, tags = [], [], []
        for tag, p in s.polys: fs.append(list(range(len(vs), len(vs) + len(p)))); vs += p; tags.append(tag)
        ov, _, of, _, _, ids = delaunay_2d_cdt(vs, [], fs, 1, 1e-4, True); G = ('Shade', 'Step', 'Deep', 'Edge'); faces = []
        for f, i in zip(of, ids):
            T = {tags[j] for j in i}
            k = ('Deep' if 'deep' in T else 'Shade' if 'lit' not in T else 'Step') if 'hole' in T else 'Shade' if 'crack' in T else 'Edge' if T & {'edge', 'rim'} else None
            if k: faces.append((f, G.index(k)))
        return ov, faces
    def mesh(s, name):
        G = ('Shade', 'Step', 'Deep', 'Edge'); ov, faces = s.faces(); me = bpy.data.meshes.new(name); me.from_pydata([(*v, LIFT) for v in ov], [], [f for f, _ in faces])
        for g in G: me.materials.append(flat(g))
        for p, (_, i) in zip(me.polygons, faces): p.material_index = i
        o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.visible_shadow = False; return o

# ---------- ekspor: 1 tingkat = 2 mesh (Dark, Edge). Koordinat Roblox: X = keluar dari permukaan, Y = atas, Z = -x desain.
BANDS = ((30, 26, 24), (66, 58, 52), (40, 35, 32))
def swatch(path):   # 3 pita warna gelap + bintik lembut
    n = 256; r = random.Random(1); im = bpy.data.images.new('DamageMark_Color', n, n); g = [[r.uniform(-1, 1) for _ in range(n // 8)] for _ in range(n // 8)]; px = []
    for y in range(n):
        for x in range(n):
            a, b = x / 8, y / 8; i, j = int(a), int(b); u, v = a - i, b - j; q = lambda i, j: g[j % 32][i % 32]
            k = 1 + .09 * ((q(i, j) * (1 - u) + q(i + 1, j) * u) * (1 - v) + (q(i, j + 1) * (1 - u) + q(i + 1, j + 1) * u) * v); px += [c / 255 * k for c in BANDS[min(y * 3 // n, 2)]] + [1]
    im.pixels = px; im.filepath_raw = path; im.file_format = 'PNG'; im.save(); return im
def export():
    import json; exec(compile(open(f'{HERE}/zfight.py', encoding='utf8').read(), 'zfight.py', 'exec'), globals())
    bpy.ops.wm.read_factory_settings(use_empty=True); OUT = os.path.normpath(f'{HERE}/..')
    dark = bpy.data.materials.new('DamageDark'); dark.use_nodes = True; nt = dark.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 1
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = swatch(f'{bpy.app.tempdir}DamageMark_Color.png'); nt.links.new(t.outputs[0], b.inputs['Base Color'])
    pale = bpy.data.materials.new('DamageEdge'); pale.use_nodes = True; pale.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = lin(TONE['Edge'][0])
    C, objs = {}, []
    for lv in range(1, LEVELS + 1):
        ov, faces = mark(lv).faces(); edge = {(a, b): i for i, (f, _) in enumerate(faces) for a, b in zip(f, f[1:] + f[:1])}
        for part in ('Dark', 'Edge'):
            vs, fs, uv = [], [], []
            def add(P, band):
                fs.append(list(range(len(vs), len(vs) + len(P))))
                for x, y, z in P: vs.append((z, x, y)); uv.append((x / 6, (band + .15 + .7 * ((y / 12 + .5) % 1)) / 3))
            for i, (f, g) in enumerate(faces):
                if (g == 3) != (part == 'Edge'): continue
                add([(*ov[v], LIFT) for v in f], g % 3)
                for a, b in zip(f, f[1:] + f[:1]):     # sisi luar turun sampai ke permukaan
                    if (b, a) not in edge: add([(*ov[b], LIFT), (*ov[a], LIFT), (*ov[a], 0), (*ov[b], 0)], g % 3)
            n = f'Mark{lv}_{part}'; me = bpy.data.meshes.new(n); me.from_pydata(vs, [], fs); u = me.uv_layers.new(name='UVMap')
            for l, q in zip(u.data, uv): l.uv = q
            me.materials.append(dark if part == 'Dark' else pale); o = bpy.data.objects.new(n, me); bpy.context.collection.objects.link(o); objs.append(o)
            lo, hi = [[f(v[k] for v in vs) for k in range(3)] for f in (min, max)]; c = [(a + b) / 2 for a, b in zip(lo, hi)]; C[n] = [round(q, 4) for q in (c[0], c[2], -c[1])]
            o.location.y = lv * 10; print(n, len(fs), 'ukuran', [round(b - a, 3) for a, b in zip(lo, hi)])
    bpy.context.view_layer.update(); zcheck(objs)
    for n, c in C.items(): print(f'\t{n} = Vector3.new({c[0]}, {c[1]}, {c[2]}),')
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/DamageMarks.glb', export_format='GLB'); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/DamageMarks.blend')

def mark(level):
    m = Mark(); rnd = random.Random(23); N = 19; R = (0, .3, .68, 1.1, 1.55)[level - 1]
    ang = [2 * math.pi * (i + rnd.uniform(-.3, .3)) / N for i in range(N)]; jag = [rnd.choice((.55, .75, 1.0, 1.25, 1.5)) * rnd.uniform(.92, 1.08) for _ in range(N)]
    jo = [rnd.uniform(.04, .34) for _ in range(N)]; ji = [rnd.uniform(.5, .74) for _ in range(N)]
    at = lambda a, r: V((math.cos(a) * r * 1.12, math.sin(a) * r * .95))
    if R:
        H = [at(a, R * j) for a, j in zip(ang, jag)]; m.poly('hole', H); m.poly('lit', [p + V((.05, -.1 - .05 * R)) for p in H])
        m.poly('rim', [at(a, R * j + o * (.5 + .12 * level)) for a, j, o in zip(ang, jag, jo)])
        if level > 2: m.poly('deep', [at(a, R * j * k) + V((.02, -.06 * R)) for a, j, k in zip(ang, jag, ji)])
    top = sorted(range(N), key=lambda i: -jag[i]); arms = []      # retak keluar dari sudut lubang yang paling menonjol
    for gap in (4, 2, 1):
        for i in top:
            if i not in arms and all(min((i - j) % N, (j - i) % N) >= gap for j in arms): arms.append(i)
    reach = (1.35, 1.5, 1.8, 2.1, 2.4)[level - 1]
    for n, i in enumerate(arms[:(3, 5, 6, 8, 9)[level - 1]]):
        r = random.Random(100 + i); a = ang[i]; k = 1 if n < 5 else .7; L = reach * r.uniform(.75, 1.15) * k; w = (.17, .17, .19, .21, .23)[level - 1] * k
        p = walk(at(a, R * jag[i] * .9) if R else (0, 0), a, L, .36, .6, r); m.crack(p, w)
        for b, (f, sd) in enumerate(((.35, 1), (.6, -1))):
            if level > b + (n > 2): m.crack(walk(p[max(1, int(len(p) * f))], a + sd * r.uniform(.6, 1.0), L * r.uniform(.3, .5), .24, .4, r), w * .55)
    return m

TONE = dict(Shade=((30, 26, 24), 1), Step=((66, 58, 52), 1), Deep=((40, 35, 32), 1), Edge=((255, 246, 228), .42))   # warna RGB, ketebalan
lin = lambda c: [(x / 255) / 12.92 if x < 10.3 else ((x / 255 + .055) / 1.055) ** 2.4 for x in c] + [1]
def flat(g):
    if g in bpy.data.materials: return bpy.data.materials[g]
    m = bpy.data.materials.new(g); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = lin(TONE[g][0]); b.inputs['Alpha'].default_value = TONE[g][1]; b.inputs['Roughness'].default_value = 1; return m
def surface(path):
    n = os.path.basename(path)
    if n in bpy.data.materials: return bpy.data.materials[n]
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .95
    def img(s): i = nt.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(f'{path}_{s}.png'); return i
    nt.links.new(img('Color').outputs[0], b.inputs['Base Color']); t = img('Normal'); t.image.colorspace_settings.name = 'Non-Color'
    q = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(t.outputs[0], q.inputs[1]); nt.links.new(q.outputs[0], b.inputs['Normal']); return m

if __name__ == '__main__' and sys.argv[-1] == 'export': export()
elif __name__ == '__main__':
    FORT, OUT = sys.argv[sys.argv.index('--') + 1:][:2]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    SHIP, STONE = f'{HERE}/../textures_ship/ShipWood', f'{FORT}/FortMossStone'
    def quad(x0, y0, x1, y1, mat, uv, z=0):
        P = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; me = bpy.data.meshes.new('bg'); me.from_pydata([(*p, z) for p in P], [], [(0, 1, 2, 3)]); u = me.uv_layers.new()
        for l, p in zip(u.data, P): l.uv = uv(*p)
        me.materials.append(mat); sc.collection.objects.link(bpy.data.objects.new('bg', me))
    def planks(x0, y0, x1, y1, w):
        for r in range(round((y1 - y0) / w)): b = y0 + r * w; q = (r * 5) % 3; quad(x0, b, x1, b + w, surface(SHIP), lambda x, y: (x / 16 + r * .37, 1 - (q + (y - b) / w) / 8))
    tile = lambda k: (lambda x, y: (x / k, y / k))
    M = [mark(i + 1) for i in range(LEVELS)]
    def put(level, x, y, s=1, rot=0):
        o = M[level - 1].mesh(f'DamageMark{level}'); o.location = (x, y, LIFT * (1 - s)); o.scale = (s, s, s); o.rotation_euler.z = rot; return o
    for i in range(5):
        o = put(i + 1, (i - 2) * 7.4, 0); put(i + 1, (i - 2) * 7.4, 100); print(o.name, len(o.data.polygons), [round(d, 2) for d in o.dimensions])
    planks(-19, -5, 19, 5, 1); quad(-19, 95, 19, 105, surface(STONE), tile(16))
    for i, t in enumerate(('Plaster', 'RoofTile', 'DockWood', 'FortPaving')): x = (i - 1.5) * 9.25; quad(x - 4.5, 195, x + 4.5, 205, surface(f'{FORT}/{t}'), tile(8)); put(4, x, 200)
    planks(-19, 295.5, -2.3, 304.5, .9); quad(-1.7, 295.5, 19, 304.5, surface(STONE), tile(16))      # perbandingan ukuran, skala sama
    put(2, -15, 300.4, SCALE['ship']); put(5, -10.5, 300.4, SCALE['ship']); put(2, 2.6, 300, SCALE['wall']); put(5, 12, 300.2, SCALE['wall'])
    man = flat('Shade')
    for x in (-5, 6.4):                       # siluet pemain 5 stud
        for a, b, c, d in ((-1, 0, -.04, 2), (.04, 0, 1, 2), (-1, 2.05, 1, 4), (-2, 2.05, -1.05, 4), (1.05, 2.05, 2, 4), (-.6, 4.05, .6, 5.2)): quad(x + a, 295.6 + b, x + c, 295.6 + d, man, tile(1), .3)
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 3.4; sun.rotation_euler = (math.radians(-35), math.radians(-28), 0); sc.collection.objects.link(sun)
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.75, .85, 1, 1); b.inputs[1].default_value = .65
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = 37
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 40; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = 2600
    for n, y, h in (('wood', 0, 540), ('stone', 100, 540), ('other', 200, 560), ('size', 300, 630)):
        cam.location = (0, y, 30); sc.render.resolution_y = h; sc.render.filepath = f'{OUT}/{n}.png'; bpy.ops.render.render(write_still=True)
