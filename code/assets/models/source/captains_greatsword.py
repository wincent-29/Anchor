# Model final Captain's Greatsword (claymore / zweihander kapten).  python captains_greatsword.py
# -> ../CaptainsGreatsword.blend + .glb, ../textures_tools/CaptainsGreatsword_{Color,Normal,ORM}.png, ../previews/CaptainsGreatsword.png, ../../ui/tools/CaptainsGreatsword.png
# Sumbu desain = ruang tangan kanan di Roblox: asal = pusat genggaman, ujung bilah ke -Z, lebar bilah di Y, tebal di X. 1 unit = 1 stud.
# Konversi ke Blender: (x, y, z) -> (x, -z, y); ekspor glTF (Y atas) mengembalikannya ke (x, y, z). Importir Roblox memutar 180 derajat di Y (Asset_Pipeline D).
import json, math, os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(f'{HERE}/..'); sys.path[:0] = [HERE, os.path.normpath(f'{HERE}/../../animations/source')]
NAME = 'CaptainsGreatsword'; TEX = f'{ROOT}/textures_tools'; N = 1024
TIP, LUG, POINT = -6.9, -1.72, -6.0       # ujung, taji ricasso, mulai meruncing
GRIP = (-.50, 1.64); RISER = .52
def half_width(z):       # setengah lebar bilah
    if z > -1.5: return .235
    if z > -1.9: return .235 + .065 * min(1, (-1.5 - z) / .4)
    if z > POINT: return .30 - .085 * ((-1.9 - z) / (-1.9 - POINT))
    u = (POINT - z) / (POINT - TIP); return .215 * max(0, 1 - u ** 1.9)
def half_thick(z): return .082 - .034 * min(1, (-.7 - z) / 5.3) if z > POINT else .048 - .040 * (POINT - z) / (POINT - TIP)
FULLER = (-.40, -5.1)   # alur tengah: dari pangkal, menyempit lalu habis di dekat ujung
def fuller(z): a = min(1, max(0, (FULLER[0] - z) / .35)); b = min(1, max(0, (z - FULLER[1]) / 2.2)); s = lambda t: t * t * (3 - 2 * t); return s(a) * s(b)
# Atlas (piksel, asal kiri atas): x0, y0, x1, y1
UV = dict(blade=(8, 8, 1016, 208), leather=(8, 232, 760, 424), brass=(8, 448, 760, 704), seal=(792, 232, 1016, 456)); BY = 200 / .68   # piksel per stud melintang bilah

def textures():
    import numpy as np
    from scipy.ndimage import gaussian_filter as G
    from PIL import Image
    os.makedirs(TEX, exist_ok=True); rng = np.random.default_rng(7); yy, xx = np.mgrid[0:N, 0:N].astype(float)
    noise = lambda sx, sy: (lambda a: a / a.std())(G(rng.normal(size=(N, N)), (sy, sx), mode='wrap'))
    col = np.zeros((N, N, 3)); col[:] = (112, 92, 60); hgt = np.zeros((N, N)); rough = np.full((N, N), .5); metal = np.zeros((N, N))
    def put(k, c, h, r, m, pad=10):
        x0, y0, x1, y1 = UV[k]; s = np.s_[max(0, y0 - pad):y1 + pad, max(0, x0 - pad):x1 + pad]; col[s] = np.clip(c, 0, 255)[s]; hgt[s] = h[s]; rough[s] = np.clip(r, .2, .95)[s]; metal[s] = m
    # baja: gosokan searah bilah, tepi terasah lebih terang, alur sedikit lebih gelap, noda usia lembut
    x0, y0, x1, y1 = UV['blade']; z = -.62 + (xx - x0) / (x1 - x0) * (TIP + .62); y = np.abs(yy - (y0 + y1) / 2) / BY; w = np.vectorize(half_width)(np.clip(z[0], TIP, -.62))[None, :]; f = y / np.maximum(w, .02)
    fine, blot = noise(26, .7), noise(34, 14); step = lambda a, b, v: np.clip((v - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((v - a) / (b - a), 0, 1))
    edge = step(.80, .88, f) * step(-1.6, -2.1, z); fk = np.vectorize(fuller)(z[0])[None, :]; ful = fk * (1 - step(.7, 1.15, f / np.maximum(.26 * fk ** .5, .01))); base = 1 + .012 * fine + .03 * blot
    c = np.array([124, 128, 134.])[None, None] * (base * (1 + .20 * edge - .13 * ful - .10 * step(-1.7, -.8, z)))[..., None]; c += np.clip(blot - .9, 0, 2)[..., None] * np.array([3, -3, -9.]) * (1 - edge)[..., None]
    nick = G((rng.random((N, N)) > .9998) * 1., (2.2, 1.2)) * edge; put('blade', c, .09 * fine - 34 * nick, .44 + .05 * blot - .10 * edge + .05 * ful, .6)
    # kulit: lilitan spiral tipis, tepi lilitan gelap, bagian yang sering digenggam lebih terang
    x0, y0, x1, y1 = UV['leather']; u = (xx - x0) / (x1 - x0) * (GRIP[1] - GRIP[0]); v = (yy - y0) / (y1 - y0); p = (u / .135 + v) % 1; bump = np.sin(np.pi * p) ** .55; grain = noise(2.2, 2.2); big = noise(26, 26)
    c = np.array([92, 44, 36.])[None, None] * ((.70 + .32 * bump) * (1 + .03 * grain + .07 * big))[..., None]; put('leather', c, 5.5 * bump + .35 * grain, .74 + .04 * big - .06 * bump, 0)
    # kuningan tua
    b1, b2 = noise(40, 40), noise(2, 2); c = np.array([148, 116, 66.])[None, None] * (1 + .06 * b1 + .015 * b2)[..., None]; c -= np.clip(b1 - .6, 0, 2)[..., None] * np.array([14, 8, 3.]); put('brass', c, .25 * b2, .46 + .05 * b1, .7)
    # medali: mawar kompas sebagai ukiran dangkal
    x0, y0, x1, y1 = UV['seal']; dx, dy = xx - (x0 + x1) / 2, yy - (y0 + y1) / 2; r = np.hypot(dx, dy) / ((x1 - x0) / 2); a = np.arctan2(dy, dx)
    star = np.maximum(.70 / (1 + 5.5 * np.abs(np.sin(2 * a)) ** .8), .42 / (1 + 6 * np.abs(np.sin(2 * (a + np.pi / 4))) ** .8)); cut = np.clip((star - r) * 26, 0, 1); rim = np.exp(-((r - .82) / .035) ** 2); cut = G(np.maximum(cut, rim), 1.3)
    put('seal', np.array([150, 118, 68.])[None, None] * ((1 + .05 * b1) * (1 - .36 * cut))[..., None], -5 * cut + .2 * b2, .46 + .16 * cut, .7)
    gy, gx = np.gradient(G(hgt, .7)); nx, ny = -gx * .55, gy * .55; n = np.dstack([nx, ny, np.ones_like(nx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    save = lambda k, a: Image.fromarray(np.clip(a, 0, 255).astype('uint8')).save(f'{TEX}/{NAME}_{k}.png')
    save('Color', col); save('Normal', (n * .5 + .5) * 255); save('ORM', np.dstack([np.ones((N, N)), rough, metal]) * 255)

def blender_pass(tmp):
    import bpy, bmesh
    from mathutils import Matrix, Vector as V
    exec(compile(open(f'{HERE}/zfight.py', encoding='utf8').read(), 'zfight.py', 'exec'), globals())
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; C = lambda p: V((p[0], -p[2], p[1]))
    img = lambda k, data: (lambda i: (setattr(i.colorspace_settings, 'name', 'Non-Color') if data else None, i)[1])(bpy.data.images.load(f'{TEX}/{NAME}_{k}.png'))
    m = bpy.data.materials.new(NAME); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; ln = nt.links.new
    def tex(k, data): t = nt.nodes.new('ShaderNodeTexImage'); t.image = img(k, data); return t
    ln(tex('Color', 0).outputs[0], b.inputs['Base Color']); sp = nt.nodes.new('ShaderNodeSeparateColor'); ln(tex('ORM', 1).outputs[0], sp.inputs[0]); ln(sp.outputs[1], b.inputs['Roughness']); ln(sp.outputs[2], b.inputs['Metallic'])
    nm = nt.nodes.new('ShaderNodeNormalMap'); ln(tex('Normal', 1).outputs[0], nm.inputs['Color']); ln(nm.outputs[0], b.inputs['Normal'])
    class Mesh:
        def __init__(s): s.v, s.f, s.uv = [], [], []
        def face(s, pts, uvs): i = len(s.v); s.v += [C(p) for p in pts]; s.f.append(list(range(i, i + len(pts)))); s.uv.append(uvs)
        def loft(s, rings, uvs, cap0=None, cap1=None):   # rings = daftar cincin titik (tertutup); uvs[i][j] dengan satu kolom sambungan tambahan
            n = len(rings[0])
            for i in range(len(rings) - 1):
                for j in range(n):
                    k = (j + 1) % n; q = [(rings[i][j], uvs[i][j]), (rings[i][k], uvs[i][j + 1]), (rings[i + 1][k], uvs[i + 1][j + 1]), (rings[i + 1][j], uvs[i + 1][j])]
                    keep = [a for x, a in enumerate(q) if (V(a[0]) - V(q[x - 1][0])).length > 1e-5]
                    if len(keep) > 2: s.face([a[0] for a in keep], [a[1] for a in keep])
            for r, u in ((rings[0], cap0), (rings[-1], cap1)):
                if u: s.face(r, u(r))
        def build(s, name, angle):
            me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f); l = me.uv_layers.new(name='UVMap')
            for p, us in zip(me.polygons, s.uv):
                for li, u in zip(p.loop_indices, us): l.data[li].uv = (u[0] / N, 1 - u[1] / N)
            bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(me); bm.free()
            me.materials.append(m); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(angle)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
    x0, y0, x1, y1 = UV['blade']; ub = lambda y, z: (x0 + (z + .62) / (TIP + .62) * (x1 - x0), (y0 + y1) / 2 + y * BY)
    # --- bilah
    B = Mesh(); zs = [-.62, -.9, -1.2, -1.5, -1.62, -1.76, -1.9, -2.05, -2.2, -2.35, -2.9, -3.5, -4.0, -4.3, -4.6, -4.9, -5.3, -5.7, -6.0, -6.2, -6.4, -6.56, -6.7, -6.8, -6.87]; rings = []; uvs = []
    for z in zs:
        w, t, k = half_width(z), half_thick(z), fuller(z); blunt = max(0, min(1, (z + 2.0) / .3)); sec = [(1, .05 + .45 * blunt), (.84, .42 + .4 * blunt), (.34, 1), (max(.03, .26 * k ** .5), 1.05 - .12 * k), (0, 1.12 - .60 * k)]
        r = [(t * f, w * y, z) for y, f in sec] + [(t * f, -w * y, z) for y, f in sec[-2::-1]] + [(-t * f, -w * y, z) for y, f in sec] + [(-t * f, w * y, z) for y, f in sec[-2::-1]]
        rings.append(r); uvs.append([ub(p[1], p[2]) for p in r] + [ub(r[0][1], z)])
    tip = [(0, 0, TIP)] * len(rings[0]); B.loft(rings + [tip], uvs + [[ub(0, TIP)] * (len(tip) + 1)], cap0=lambda r: [ub(p[1], p[2]) for p in r])
    for s in (1, -1):   # taji ricasso (parierhaken)
        prof = [(-1.50, .20, .20, .055), (-1.60, .20, .36, .05), (-1.70, .20, .44, .034), (-1.80, .21, .50, .008), (-1.88, .21, .39, .03), (-1.98, .22, .27, .035)]; R = []; U = []
        for z, a, c, t in prof: r = [(t, s * a, z), (t * .5, s * c, z), (-t * .5, s * c, z), (-t, s * a, z)]; R.append(r); U.append([ub(p[1] * .6, p[2]) for p in r] + [ub(r[0][1] * .6, z)])
        B.loft(R, U, cap0=lambda r: [ub(p[1] * .6, p[2]) for p in r], cap1=lambda r: [ub(p[1] * .6, p[2]) for p in r])
    # --- kuningan: pelindung melengkung ke arah bilah, cincin, pommel
    H = Mesh(); bx0, by0, bx1, by1 = UV['brass']; ubr = lambda s, a: (bx0 + (s * 150) % (bx1 - bx0 - 420), by0 + a * (by1 - by0))
    def tube(path, n=12):   # path = [(pusat, sumbu1, r1, sumbu2, r2, panjang)]
        R = []; U = []
        for c, e1, r1, e2, r2, d in path:
            R.append([tuple(V(c) + V(e1) * math.cos(a) * r1 + V(e2) * math.sin(a) * r2) for a in (2 * math.pi * i / n for i in range(n))]); U.append([(bx0 + 10 + d * 150, by0 + i / n * (by1 - by0)) for i in range(n + 1)])
        cap = lambda r: [(bx0 + 60 + 30 * math.cos(2 * math.pi * i / n), by0 + 60 + 30 * math.sin(2 * math.pi * i / n)) for i in range(n)]
        H.loft(R, U, cap, cap)
    for s in (1, -1):
        path = []; pts = [(y, -.62 - .30 * (y / 1.30) ** 2.4) for y in (0, .10, .20, .32, .5, .7, .9, 1.06, 1.18, 1.25, 1.32, 1.38, 1.42)]
        for i, (y, z) in enumerate(pts):
            a, c = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]; d = V((0, c[0] - a[0], c[1] - a[1])).normalized(); q = V((0, -d.z, d.y))
            k = max(0, 1 - y / .34); core = k * k * (3 - 2 * k); rx, rz = .066 - .018 * y / 1.3 + .085 * core, .084 - .026 * y / 1.3 + .075 * core
            if y > 1.1: g = {1.18: (.055, .066), 1.25: (.082, .092), 1.32: (.090, .100), 1.38: (.070, .078), 1.42: (.030, .034)}[y]; rx, rz = g
            path.append(((0, s * y, z), (1, 0, 0), rx, (0, s * q.y, q.z), rz, y))
        tube(path)
    def turn(prof, n=16, sy=1):   # bubutan sepanjang Z: [(z, r)]; sy = pipih di Y
        d = 0; path = []
        for i, (z, r) in enumerate(prof): d += 0 if not i else math.hypot(z - prof[i - 1][0], r - prof[i - 1][1]); path.append(((0, 0, z), (1, 0, 0), r, (0, 1, 0), r * sy, d))
        tube(path, n)
    turn([(-.52, .150), (-.50, .176), (-.42, .182), (-.36, .172), (-.34, .150)]); turn([(RISER - .055, .158), (RISER - .035, .180), (RISER + .035, .180), (RISER + .055, .158)])
    turn([(1.55, .130), (1.57, .158), (1.64, .164), (1.67, .150), (1.70, .118), (1.75, .128), (1.82, .176), (1.90, .205), (1.97, .205), (2.03, .172), (2.06, .10), (2.065, .062), (2.11, .056), (2.125, .03)])
    sx0, sy0, sx1, sy1 = UV['seal']; 
    for s in (1, -1):   # medali kompas kecil di pangkal
        n = 24; ring = lambda x, r: [(s * x, r * math.cos(2 * math.pi * i / n), -.62 + r * math.sin(2 * math.pi * i / n)) for i in range(n)]; us = lambda p: ((sx0 + sx1) / 2 + (p[2] + .62) / .175 * 108 * s, (sy0 + sy1) / 2 - p[1] / .175 * 108); R = [ring(.09, .170), ring(.172, .170), ring(.188, .152)]
        H.loft(R, [[us(p) for p in r] + [us(r[0])] for r in R], None, lambda r: [us(p) for p in r])
    # --- gagang kulit
    L = Mesh(); lx0, ly0, lx1, ly1 = UV['leather']; n = 14; R = []; U = []
    for i in range(12):
        z = GRIP[0] + (GRIP[1] - GRIP[0]) * i / 11; r = .150 - .030 * max(0, (z - RISER) / 1.12) + (.010 * math.sin(math.pi * min(1, max(0, (z + .5) / 1.02)))); R.append([(r * .94 * math.cos(2 * math.pi * j / n), r * math.sin(2 * math.pi * j / n), z) for j in range(n)]); U.append([(lx0 + (lx1 - lx0) * i / 11, ly0 + (ly1 - ly0) * j / n) for j in range(n + 1)])
    L.loft(R, U)
    objs = [B.build('Blade', 24), H.build('Hilt', 42), L.build('Grip', 60)]; info = {}
    for o in objs: o.data.calc_loop_triangles(); vs = [(v.co.x, v.co.z, -v.co.y) for v in o.data.vertices]; lo, hi = [min(p[i] for p in vs) for i in range(3)], [max(p[i] for p in vs) for i in range(3)]; info[o.name] = dict(tris=len(o.data.loop_triangles), size=[round(b - a, 3) for a, b in zip(lo, hi)], center=[round((a + b) / 2, 3) for a, b in zip(lo, hi)])
    print('MESH', json.dumps(info)); zcheck(objs)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]
    bpy.ops.wm.save_as_mainfile(filepath=f'{ROOT}/{NAME}.blend', compress=True); bpy.ops.export_scene.gltf(filepath=f'{ROOT}/{NAME}.glb', use_selection=True, export_apply=True, export_yup=True, export_tangents=True)
    # ---------- gambar cek & ikon
    sc.render.engine = 'BLENDER_EEVEE'; sc.view_settings.view_transform = 'Standard'; sc.render.film_transparent = True; W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.62, .72, .82, 1); W.node_tree.nodes['Background'].inputs[1].default_value = .85
    for e, r, c in ((3.2, (.7, .5, .3), (1, .95, .86)), (1.2, (1.0, -.7, 2.2), (.8, .9, 1))): l = bpy.data.lights.new('s', 'SUN'); l.energy = e; l.color = c; o = bpy.data.objects.new('s', l); o.rotation_euler = r; sc.collection.objects.link(o)
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam
    def shot(path, pos, tgt, size, ortho=None, roll=0, lens=50):
        P, Q = C(pos), C(tgt); cam.location = P; cam.rotation_euler = ((Q - P).to_track_quat('-Z', 'Y').to_matrix() @ Matrix.Rotation(roll, 3, 'Z')).to_euler(); cam.data.type = 'ORTHO' if ortho else 'PERSP'; cam.data.lens = lens
        if ortho: cam.data.ortho_scale = ortho
        sc.render.resolution_x, sc.render.resolution_y = size; sc.render.filepath = path; bpy.ops.render.render(write_still=True)
    mid = (0, 0, (TIP + 2.12) / 2); shot(f'{tmp}/side.png', (30, 0, mid[2]), mid, (1800, 580), 9.6)
    shot(f'{tmp}/hilt.png', (4.2, 2.6, -3.4), (0, 0, -.35), (900, 640), None); shot(f'{tmp}/tip.png', (4.5, 2.2, -8.5), (0, 0, -5.4), (900, 640), None)
    e = bpy.data.lights.new('k', 'SUN'); e.energy = 1.6; o = bpy.data.objects.new('k', e); o.rotation_euler = (1.35, 0, 1.2); sc.collection.objects.link(o)
    shot(f'{tmp}/icon.png', (30, 9, mid[2] - 5), mid, (512, 512), 6.75, roll=math.radians(-47)); bpy.data.objects.remove(o)
    man = {}
    for n, c in dict(skin=(.55, .36, .23), shirt=(.62, .58, .48), pants=(.10, .12, .17), boot=(.07, .045, .03)).items(): q = bpy.data.materials.new(n); q.use_nodes = True; q.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*c, 1); q.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .85; man[n] = q
    for i, (clip, t, cp) in enumerate((('Idle', 0, (13, 6, -9)), ('Idle', 0, (3, 9, 15)), ('Slash', .69, (11, 8, -11)), ('Leap', 1.1, (15, 5, -6)))):
        d = json.load(open(f'{ROOT}/../animations/{NAME}{clip}.json')); f = min(d['frames'], key=lambda f: abs(f['t'] - t)); tmpo = []
        for n, w in f['W'].items():
            s = [q / 2 for q in d['size'][n]]; M = Matrix([*w, (0, 0, 0, 1)]); vs = [C(M @ V((a * s[0], b_ * s[1], c * s[2]))) for a in (-1, 1) for b_ in (-1, 1) for c in (-1, 1)]; me = bpy.data.meshes.new(n); me.from_pydata(vs, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
            o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); tmpo.append(o); k = o.modifiers.new('b', 'BEVEL'); k.width = .07; k.segments = 3; me.materials.append(man['skin' if n in ('Head', 'LeftHand', 'RightHand') else 'boot' if 'Foot' in n else 'pants' if 'Leg' in n or n == 'LowerTorso' else 'shirt'])
        A = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))); g = A @ Matrix([*f['W']['RightHand'], (0, 0, 0, 1)]) @ Matrix.Translation((0, -.158, 0)) @ A.inverted()
        for o in objs: o.matrix_world = g
        ps = [w[k][3] for w in f['W'].values() for k in (2,)]; shot(f'{tmp}/man{i}.png', cp, (0, 3.6 if i < 2 else 2.6, 0 if i < 2 else -2.2), (700, 620), None, lens=48 if i < 2 else 42); [bpy.data.objects.remove(o) for o in tmpo]

def compose(tmp):
    from PIL import Image
    W = Image.new('RGB', (1840, 1920), (188, 196, 200)); P = lambda n, x, y, w: (lambda a: W.paste(a, (x, y), a))((lambda a: a.resize((w, round(a.height * w / a.width)), Image.LANCZOS))(Image.open(f'{tmp}/{n}.png').convert('RGBA')))
    P('side', 20, 10, 1800); P('hilt', 20, 580, 890); P('tip', 930, 580, 890); [P(f'man{i}', 20 + 450 * i, 1200, 450) for i in range(4)]; os.makedirs(f'{ROOT}/previews', exist_ok=True)
    a = Image.open(f'{tmp}/icon.png').convert('RGBA'); a = a.crop(a.getbbox()); s = max(a.size); q = Image.new('RGBA', (s + 12, s + 12)); q.paste(a, ((s + 12 - a.width) // 2, (s + 12 - a.height) // 2)); ic = q.resize((256, 256), Image.LANCZOS); os.makedirs(f'{ROOT}/../ui/tools', exist_ok=True); ic.save(f'{ROOT}/../ui/tools/{NAME}.png')
    W.paste(ic, (40, 1630), ic); d = Image.new('RGB', (256, 256), (60, 40, 28)); d.paste(ic, (0, 0), ic); W.paste(d, (340, 1630)); W.paste(d.resize((64, 64), Image.LANCZOS), (640, 1630)); W.crop((0, 0, 1840, 1910)).save(f'{ROOT}/previews/{NAME}.png')

if __name__ == '__main__':
    if 'bpy' in sys.modules: blender_pass(sys.argv[sys.argv.index('--') + 1])
    else:
        import subprocess; textures()
        with tempfile.TemporaryDirectory() as tmp:
            r = subprocess.run([r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe', '--background', '--python-exit-code', '1', '--python', os.path.abspath(__file__), '--', tmp], capture_output=True, text=True, errors='replace'); out = r.stdout + r.stderr
            print('\n'.join(l for l in out.splitlines() if l.startswith(('MESH', 'ZFIGHT', '   ', 'GAGAL')))[:3000]); r.returncode and sys.exit(out[-2500:]); compose(tmp)
