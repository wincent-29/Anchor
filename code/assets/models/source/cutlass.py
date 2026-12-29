# Model Cutlass (pedang bajak laut satu tangan, panjang 4,3 stud; 3,6 dinilai user terlalu pendek).  python cutlass.py
# -> ../Cutlass.blend + .glb, ../textures_tools/Cutlass_{Color,Normal,ORM}.png, ../previews/Cutlass.png, ../../ui/tools/Cutlass.png
# Sumbu desain = ruang tangan kanan di Roblox: asal = pusat genggaman, ujung ke -Z, mata tajam ke -Y, punggung ke +Y, tebal di X. 1 unit = 1 stud.
# Konversi ke Blender: (x, y, z) -> (x, -z, y), sama dengan captains_greatsword.py.
import json, math, os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(f'{HERE}/..')
NAME = 'Cutlass'; TEX = f'{ROOT}/textures_tools'; N = 1024
BASE, TIP = -.56, -3.7; GRIP = (-.50, .46); CLIP = .74   # CLIP = mulai meruncing (bagian panjang bilah)
at = lambda z: (BASE - z) / (BASE - TIP)
bend = lambda u: .34 * u * u                              # bilah melengkung ke punggung
def spine(u): return bend(u) + .148 + .012 * math.sin(math.pi * min(1, u / CLIP)) - (0 if u < CLIP else .20 * ((u - CLIP) / (1 - CLIP)) ** 1.5)
def edge(u): e = bend(u) - .155 - .038 * math.sin(math.pi * min(1, u / .95)) ** 1.0; return e if u < CLIP else e + (spine(1) - (bend(1) - .155)) * ((u - CLIP) / (1 - CLIP)) ** 2.6
UV = dict(blade=(8, 8, 1016, 248), leather=(8, 272, 500, 464), brass=(8, 488, 760, 744))

RIM = [(0.0, 0.0), (.3, .012), (.6, .05), (.82, .115), (.96, .19), (1.0, .235)]; CY = -.13   # mangkuk pelindung: (jari-jari, lengkung ke arah tangan), pusatnya di Y
def bowl(y):   # sisi luar mangkuk di garis tengah: pangkal bilah mengikuti lengkung ini supaya tidak melayang
    k = abs(y - CY) / (.47 if y < CY else .36)
    for (a, b), (c, d) in zip(RIM, RIM[1:]):
        if k <= c: return -.655 + b + (d - b) * (k - a) / (c - a)
    return -.42

def textures():
    import numpy as np
    from scipy.ndimage import gaussian_filter as G
    from PIL import Image
    os.makedirs(TEX, exist_ok=True); rng = np.random.default_rng(11); yy, xx = np.mgrid[0:N, 0:N].astype(float)
    noise = lambda sx, sy: (lambda a: a / a.std())(G(rng.normal(size=(N, N)), (sy, sx), mode='wrap')); sm = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
    col = np.zeros((N, N, 3)); col[:] = (112, 92, 60); hgt = np.zeros((N, N)); rough = np.full((N, N), .5); metal = np.zeros((N, N))
    def put(k, c, h, r, m, pad=10):
        x0, y0, x1, y1 = UV[k]; s = np.s_[max(0, y0 - pad):y1 + pad, max(0, x0 - pad):x1 + pad]; col[s] = np.clip(c, 0, 255)[s]; hgt[s] = h[s]; rough[s] = np.clip(r, .2, .95)[s]; metal[s] = m
    x0, y0, x1, y1 = UV['blade']; u = (xx - x0) / (x1 - x0); f = (yy - y0) / (y1 - y0)   # f: 0 = punggung, 1 = mata tajam
    fine, blot = noise(26, .7), noise(34, 14); hone = sm(.80, .86, f); ful = sm(.13, .2, f) * (1 - sm(.36, .43, f)) * (1 - sm(.6, .72, u))
    c = np.array([122, 126, 131.])[None, None] * (1 + .012 * fine + .035 * blot + .22 * hone - .15 * ful - .12 * (1 - sm(0, .12, u)))[..., None]; c += np.clip(blot - .8, 0, 2)[..., None] * np.array([5, -3, -11.]) * (1 - hone)[..., None]
    nick = G((rng.random((N, N)) > .9997) * 1., (2.6, 1.6)) * sm(.9, .95, f); put('blade', c, .09 * fine - 5 * ful - 30 * nick, .45 + .05 * blot - .1 * hone + .05 * ful, .6)
    x0, y0, x1, y1 = UV['leather']; p = ((xx - x0) / (x1 - x0) * (GRIP[1] - GRIP[0]) / .125 + (yy - y0) / (y1 - y0)) % 1; bump = np.sin(np.pi * p) ** .55; grain, big = noise(2.2, 2.2), noise(26, 26)
    put('leather', np.array([70, 48, 36.])[None, None] * ((.70 + .32 * bump) * (1 + .03 * grain + .07 * big))[..., None], 5.5 * bump + .35 * grain, .76 + .04 * big - .06 * bump, 0)
    b1, b2 = noise(40, 40), noise(2, 2); c = np.array([118, 100, 70.])[None, None] * (1 + .06 * b1 + .015 * b2)[..., None]; c -= np.clip(b1 - .5, 0, 2)[..., None] * np.array([16, 9, 3.]); put('brass', c, .25 * b2, .48 + .05 * b1, .7)
    gy, gx = np.gradient(G(hgt, .7)); nx, ny = -gx * .55, gy * .55; n = np.dstack([nx, ny, np.ones_like(nx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    save = lambda k, a: Image.fromarray(np.clip(a, 0, 255).astype('uint8')).save(f'{TEX}/{NAME}_{k}.png')
    save('Color', col); save('Normal', (n * .5 + .5) * 255); save('ORM', np.dstack([np.ones((N, N)), rough, metal]) * 255)

def blender_pass(tmp):
    import bpy, bmesh
    from mathutils import Matrix, Vector as V
    exec(compile(open(f'{HERE}/zfight.py', encoding='utf8').read(), 'zfight.py', 'exec'), globals())
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; C = lambda p: V((p[0], -p[2], p[1]))
    m = bpy.data.materials.new(NAME); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; ln = nt.links.new
    def tex(k, data):
        i = bpy.data.images.load(f'{TEX}/{NAME}_{k}.png'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = i
        if data: i.colorspace_settings.name = 'Non-Color'
        return t
    ln(tex('Color', 0).outputs[0], b.inputs['Base Color']); sp = nt.nodes.new('ShaderNodeSeparateColor'); ln(tex('ORM', 1).outputs[0], sp.inputs[0]); ln(sp.outputs[1], b.inputs['Roughness']); ln(sp.outputs[2], b.inputs['Metallic'])
    nm = nt.nodes.new('ShaderNodeNormalMap'); ln(tex('Normal', 1).outputs[0], nm.inputs['Color']); ln(nm.outputs[0], b.inputs['Normal'])
    class Mesh:
        def __init__(s): s.v, s.f, s.uv = [], [], []
        def face(s, q):   # q = [(titik, uv)]; titik kembar dibuang
            q = [a for i, a in enumerate(q) if (V(a[0]) - V(q[i - 1][0])).length > 1e-5]
            if len(q) > 2: i = len(s.v); s.v += [C(a[0]) for a in q]; s.f.append(list(range(i, i + len(q)))); s.uv.append([a[1] for a in q])
        def loft(s, R, U, caps=True):
            n = len(R[0])
            for i in range(len(R) - 1):
                for j in range(n): k = (j + 1) % n; s.face([(R[i][j], U[i][j]), (R[i][k], U[i][j + 1]), (R[i + 1][k], U[i + 1][j + 1]), (R[i + 1][j], U[i + 1][j])])
            for r, u in ((R[0], U[0]), (R[-1], U[-1])) if caps else (): s.face(list(zip(r, u)))
        def build(s, name, angle):
            me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f); l = me.uv_layers.new(name='UVMap')
            for p, us in zip(me.polygons, s.uv):
                for li, u in zip(p.loop_indices, us): l.data[li].uv = (u[0] / N, 1 - u[1] / N)
            bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(me); bm.free()
            me.materials.append(m); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(angle)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
    # --- bilah: baji satu sisi tajam, alur di dekat punggung
    B = Mesh(); x0, y0, x1, y1 = UV['blade']; R, U = [], []
    for u in (.0225, .06, .14, .24, .34, .44, .54, .62, .68, .74, .79, .84, .88, .92, .95, .975, .993):
        v = max(0, u); a, e = spine(v), edge(v); t = .052 * (1 - .55 * v) * (1 if v < .9 else .55 + .45 * (1 - v) / .1); k = max(0, min(1, (.68 - v) / .1)); sec = [(0, .8), (.12, 1), (.17, 1 - .38 * k), (.38, 1 - .38 * k), (.44, .98), (.82, .55), (1, .04)]
        z = BASE + (TIP - BASE) * u; zb = lambda f: bowl(a + (e - a) * f) + .025 if u < .05 else z; r = [(t * w, a + (e - a) * f, zb(f), f) for f, w in sec] + [(-t * w, a + (e - a) * f, zb(f), f) for f, w in sec[::-1]]; ub = lambda f: (x0 + max(0, u) * (x1 - x0), y0 + f * (y1 - y0)); R.append([p[:3] for p in r]); U.append([ub(p[3]) for p in r] + [ub(0)])
    B.loft(R, U); q = [(0, spine(1), TIP)] * len(R[0]); B.loft([R[-1], q], [U[-1], [(x1, y0 + .5 * (y1 - y0))] * (len(q) + 1)], caps=False)
    # --- kuningan tua: mangkuk, busur jari, cincin, pommel
    H = Mesh(); bx0, by0, bx1, by1 = UV['brass']; H.s = 0
    def tube(path, n=10):   # [(pusat, sumbu1, r1, sumbu2, r2)]
        R, U, d = [], [], 0
        for i, (c, e1, r1, e2, r2) in enumerate(path):
            d += (V(c) - V(path[i - 1][0])).length if i else 0; R.append([tuple(V(c) + V(e1) * math.cos(a) * r1 + V(e2) * math.sin(a) * r2) for a in (2 * math.pi * j / n for j in range(n))]); U.append([(bx0 + 10 + d * 150, by0 + j / n * (by1 - by0)) for j in range(n + 1)])
        H.loft(R, U)
    def turn(prof, n=22, y=0, sx=1): tube([((0, y, z), (1, 0, 0), r * sx, (0, 1, 0), r) for z, r in prof], n)
    n = 40; cy = CY; rim = RIM   # mangkuk: elips (lebar .36, tinggi .46) melengkung ke arah tangan
    pt = lambda a, r, z: (.37 * r * math.cos(a), cy + (.47 if math.sin(a) < 0 else .36) * r * math.sin(a), z)
    ring = lambda k, d, z: [pt(2 * math.pi * j / n, k, z) for j in range(n)]
    P = [ring(max(.02, k), 0, -.655 + h) for k, h in rim] + [ring(1.04, 0, -.655 + .25), ring(1.03, 0, -.655 + .285), ring(.97, 0, -.655 + .285)] + [ring(max(.02, k * .93), 0, -.655 + h + .05) for k, h in rim[::-1]]
    H.loft(P, [[(bx0 + 200 + p[0] * 300, by0 + 128 + (p[1] - cy) * 240) for p in (*r, r[0])] for r in P])
    path = []; raw = [(-.545, -.40), (-.55, -.34), (-.565, -.22), (-.575, -.08), (-.565, .08), (-.53, .22), (-.45, .35), (-.33, .45), (-.18, .505), (-.06, .52)]   # busur jari (y, z)
    def smooth(P, k=3):   # Catmull-Rom
        Q = []
        for i in range(len(P) - 1):
            a, b_, c, d = (V((*P[max(0, min(len(P) - 1, i + j))], 0)) for j in (-1, 0, 1, 2))
            for t in (j / k for j in range(k)): q = .5 * (2 * b_ + (c - a) * t + (2 * a - 5 * b_ + 4 * c - d) * t * t + (3 * b_ - a - 3 * c + d) * t ** 3); Q.append((q.x, q.y))
        return Q + [P[-1]]
    pts = smooth(raw)
    for i, (y, z) in enumerate(pts): a, c = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]; d = V((0, c[0] - a[0], c[1] - a[1])).normalized(); w = .115 - .05 * math.sin(math.pi * i / (len(pts) - 1) * .9); path.append(((0, y, z), (1, 0, 0), w, (0, -d.z, d.y), .032))
    tube(path, 8)
    turn([(-.60, .07), (-.54, .10), (-.525, .145), (-.485, .15), (-.47, .13)], sx=.85); turn([(.40, .122), (.415, .142), (.46, .145), (.475, .12), (.50, .118), (.53, .15), (.565, .158), (.59, .135), (.60, .07)], sx=.9)
    L = Mesh(); lx0, ly0, lx1, ly1 = UV['leather']; R, U = [], []
    for i in range(10): s = i / 9; z = GRIP[0] + (GRIP[1] - GRIP[0]) * s; r = .118 + .018 * math.sin(math.pi * s); R.append([(r * .85 * math.cos(2 * math.pi * j / 14), r * math.sin(2 * math.pi * j / 14), z) for j in range(14)]); U.append([(lx0 + (lx1 - lx0) * s, ly0 + (ly1 - ly0) * j / 14) for j in range(15)])
    L.loft(R, U)
    objs = [B.build('Blade', 24), H.build('Hilt', 42), L.build('Grip', 60)]; info = {}
    for o in objs: o.data.calc_loop_triangles(); vs = [(v.co.x, v.co.z, -v.co.y) for v in o.data.vertices]; lo, hi = [min(p[i] for p in vs) for i in range(3)], [max(p[i] for p in vs) for i in range(3)]; info[o.name] = dict(tris=len(o.data.loop_triangles), size=[round(b - a, 3) for a, b in zip(lo, hi)], center=[round((a + b) / 2, 3) for a, b in zip(lo, hi)])
    print('MESH', json.dumps(info)); zcheck(objs)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]
    bpy.ops.wm.save_as_mainfile(filepath=f'{ROOT}/{NAME}.blend', compress=True); bpy.ops.export_scene.gltf(filepath=f'{ROOT}/{NAME}.glb', use_selection=True, export_apply=True, export_yup=True, export_tangents=True)
    sc.render.engine = 'BLENDER_EEVEE'; sc.view_settings.view_transform = 'Standard'; sc.render.film_transparent = True; W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.62, .72, .82, 1); W.node_tree.nodes['Background'].inputs[1].default_value = .85
    for e, r, c in ((3.2, (.7, .5, .3), (1, .95, .86)), (1.2, (1.0, -.7, 2.2), (.8, .9, 1))): l = bpy.data.lights.new('s', 'SUN'); l.energy = e; l.color = c; o = bpy.data.objects.new('s', l); o.rotation_euler = r; sc.collection.objects.link(o)
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam
    def shot(path, pos, tgt, size, ortho=None, roll=0):
        P, Q = C(pos), C(tgt); cam.location = P; cam.rotation_euler = ((Q - P).to_track_quat('-Z', 'Y').to_matrix() @ Matrix.Rotation(roll, 3, 'Z')).to_euler(); cam.data.type = 'ORTHO' if ortho else 'PERSP'
        if ortho: cam.data.ortho_scale = ortho
        sc.render.resolution_x, sc.render.resolution_y = size; sc.render.filepath = path; bpy.ops.render.render(write_still=True)
    mid = (0, .0, -1.55); shot(f'{tmp}/side.png', (30, 0, -1.55), mid, (1800, 700), 4.7); shot(f'{tmp}/hilt.png', (2.0, .9, -2.0), (0, -.1, -.1), (900, 640)); shot(f'{tmp}/back.png', (1.7, .8, 1.9), (0, -.1, -.2), (900, 640)); shot(f'{tmp}/icon.png', (30, 9, -6), mid, (512, 512), 4.6, roll=math.radians(-47))

def compose(tmp):
    from PIL import Image
    W = Image.new('RGB', (1840, 1360), (188, 196, 200)); P = lambda n, x, y, w: (lambda a: W.paste(a, (x, y), a))((lambda a: a.resize((w, round(a.height * w / a.width)), Image.LANCZOS))(Image.open(f'{tmp}/{n}.png').convert('RGBA')))
    P('side', 20, 0, 1800); P('hilt', 20, 710, 890); P('back', 930, 710, 890); a = Image.open(f'{tmp}/icon.png').convert('RGBA'); a = a.crop(a.getbbox()); s = max(a.size) + 12; q = Image.new('RGBA', (s, s)); q.paste(a, ((s - a.width) // 2, (s - a.height) // 2)); ic = q.resize((256, 256), Image.LANCZOS); ic.save(f'{ROOT}/../ui/tools/{NAME}.png'); W.save(f'{ROOT}/previews/{NAME}.png')

if __name__ == '__main__':
    if 'bpy' in sys.modules: blender_pass(sys.argv[sys.argv.index('--') + 1])
    else:
        import subprocess; textures()
        with tempfile.TemporaryDirectory() as tmp:
            r = subprocess.run([r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe', '--background', '--python-exit-code', '1', '--python', os.path.abspath(__file__), '--', tmp], capture_output=True, text=True, errors='replace'); out = r.stdout + r.stderr
            print('\n'.join(l for l in out.splitlines() if l.startswith(('MESH', 'ZFIGHT', '   ', 'GAGAL')))[:3000]); r.returncode and sys.exit(out[-2500:]); compose(tmp)
