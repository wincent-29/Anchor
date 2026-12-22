# Boarding Axe final: python boarding_axe.py [preview] -> ../BoardingAxe.{blend,glb}, ../textures_tools/BoardingAxe_*.png, ../previews/BoardingAxe.png, ../../ui/tools/BoardingAxe.png
# Sumbu tulis = ruang Handle Roblox: asal = pusat genggaman, -Z = kepala, mata kapak = -Y, duri = +Y. Ke Blender: (x, -z, y); ekspor glTF (Y atas)
# mengembalikannya ke (x, y, z) yang sama. Importir Roblox memutar mesh 180 derajat di Y: pasang dengan CFrame.Angles(0, math.pi, 0).
import json, math, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.normpath(f'{HERE}/..'); TEX = f'{OUT}/textures_tools'; NAME = 'BoardingAxe'
try: import bpy
except ImportError: bpy = None
HEAD, TIP, END = -3.55, -4.02, .72                       # pusat kepala, ujung gagang, pangkal gagang
HORN, BEARD, EDGE, BULGE = -4.14, -2.68, -1.24, .17      # mata kapak: sudut depan, janggut, kedalaman, lengkung
SPIKE = 1.12

def bez(p, q, r, t): return [a * (1 - t) ** 2 + 2 * b * t * (1 - t) + c * t * t for a, b, c in zip(p, q, r)]
def blade_point(r, s):   # (z, y) bilah: r 0 = rumah kepala, 1 = mata; s 0 = sisi depan, 1 = janggut
    T = bez((-3.77, -.16), (-3.74, -.72), (HORN, EDGE), r); B = bez((-3.33, -.16), (-3.36, -.95), (BEARD, EDGE - .05), r)
    return T[0] + (B[0] - T[0]) * s, T[1] + (B[1] - T[1]) * s - BULGE * r ** 3 * math.sin(math.pi * s)
def curve(z):   # gagang agak melengkung: punggung naik tipis di tengah, pangkal menukik supaya tidak lepas dari tangan
    return .085 * math.sin(math.pi * z / HEAD) if HEAD < z < 0 else -.1 * max(0, (z - .3) / (END - .3)) ** 2

# ---------- tekstur (satu atlas 1024): kepala | kayu | kulit, baja polos, kuningan
def textures():
    import numpy as np
    N = 1024; rng = np.random.default_rng(7)
    def noise(h, w, fy, fx):   # derau halus; f = banyak gelombang per sisi
        F = np.fft.rfft2(rng.standard_normal((h, w))); ky, kx = np.meshgrid(np.fft.fftfreq(h) * h, np.fft.rfftfreq(w) * w, indexing='ij')
        n = np.fft.irfft2(F * np.exp(-(ky / fy) ** 2 - (kx / fx) ** 2), (h, w)); return n / np.abs(n).max()
    step = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
    C, H, Rg, Mt = np.zeros((N, N, 3)), np.zeros((N, N)), np.zeros((N, N)), np.zeros((N, N)); mix = lambda a, b, k: np.array(a) * (1 - k[..., None]) + np.array(b) * k[..., None]
    V, U = np.meshgrid((np.arange(N) + .5) / N, (np.arange(N) + .5) / N, indexing='ij')
    STEEL, DARK, BRIGHT = (.47, .49, .52), (.345, .355, .38), (.76, .78, .80)
    # kepala: proyeksi samping (y -> u, z -> v)
    y, z = head_yz(U, V); s = np.linspace(0, 1, 200); e = np.array([blade_point(1, q) for q in s]); edge = np.interp(z, e[:, 0], e[:, 1]); d = y - edge
    forge, dent, streak = noise(N, N, 5, 5), noise(N, N, 26, 26), noise(N, N, 300, 6)
    k = np.clip(.42 * step(np.abs(y), .75, .12) + .28 * forge + .16 * dent + .1, 0, 1); c = mix(STEEL, DARK, k); wob = .19 + .03 * noise(N, N, 12, 12)
    g = step(d, wob + .035, wob - .02); c = c * (1 - g[..., None]) + (np.array(BRIGHT) * (1 + .07 * streak[..., None])) * g[..., None]
    tip = step(y, .55, 1.1) * .4; c = mix(c, BRIGHT, tip) if False else c * (1 - tip[..., None]) + np.array(BRIGHT) * tip[..., None]
    h = .2 * dent * (1 - g) + .25 * forge + .06 * streak * g - .3 * g; ro = .50 + .1 * k - .15 * g + .05 * dent
    m = V >= .375; C[m], H[m], Rg[m], Mt[m] = c[m], h[m], ro[m], .75
    # kayu: serat memanjang di u, usang di dekat kepala & genggaman
    gr, lo, fine = noise(N, N, 60, 5), noise(N, N, 14, 3), noise(N, N, 260, 9); k = np.clip(.5 + .42 * lo + .3 * gr + .18 * fine, 0, 1); c = mix((.40, .275, .175), (.245, .16, .10), k)
    c = c * (1 - .25 * step(U, .16, .02)[..., None]); m = (V >= .19) & (V < .375); C[m], H[m], Rg[m] = c[m], (.5 * gr + .4 * fine)[m], (.72 + .08 * k)[m]
    # kulit: lilitan miring tipis
    a = (U * 26 + V / .185 * 1.0) % 1; seam = np.exp(-(np.minimum(a, 1 - a) / .085) ** 2); k = np.clip(.5 + .5 * noise(N, N, 30, 30) + .5 * seam, 0, 1); c = mix((.36, .25, .175), (.19, .125, .085), k)
    m = (V < .185) & (U < .5); C[m], H[m], Rg[m] = c[m], (-1.6 * seam + .25 * noise(N, N, 90, 90))[m], (.70 + .1 * k)[m]
    k = np.clip(.5 + .45 * noise(N, N, 22, 22) + .15 * dent, 0, 1); m = (V < .185) & (U >= .5) & (U < .75); C[m], H[m], Rg[m], Mt[m] = mix(STEEL, DARK, k)[m], (.2 * dent)[m], (.5 + .1 * k)[m], .75
    m = (V < .185) & (U >= .75); C[m], H[m], Rg[m], Mt[m] = mix((.47, .37, .22), (.33, .25, .15), k)[m], (.3 * dent)[m], (.48 + .1 * k)[m], .75
    gx, gy = np.gradient(H, axis=1) * 5, np.gradient(H, axis=0) * 5; n = np.dstack([-gx, -gy, np.ones_like(H)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    os.makedirs(TEX, exist_ok=True); r = {}
    for t, a in (('Color', C), ('Normal', n * .5 + .5), ('Roughness', np.repeat(Rg[..., None], 3, 2)), ('Metallic', np.repeat(Mt[..., None], 3, 2)), ('ORM', np.dstack([np.ones_like(Rg), Rg, Mt]))):
        im = bpy.data.images.new(f'{NAME}_{t}', N, N, alpha=False); im.colorspace_settings.name = 'sRGB' if t == 'Color' else 'Non-Color'
        im.pixels = np.dstack([np.clip(a, 0, 1), np.ones((N, N))]).astype('f4').ravel(); im.filepath_raw = f'{TEX}/{NAME}_{t}.png'; im.file_format = 'PNG'; im.save(); r[t] = im
    return r
S = 1 / 2.62                                             # uv per stud di daerah kepala
def head_uv(y, z): return (y + 1.45) * S, .385 + (z - HORN + .03) * S
def head_yz(u, v): return u / S - 1.45, (v - .385) / S + HORN - .03
STRIP = lambda u0, u1, v0, v1: (lambda a, b: (u0 + (u1 - u0) * a, v0 + (v1 - v0) * b))
WOOD, HIDE, IRON, BRASS = STRIP(.01, .99, .197, .368), STRIP(.01, .49, .008, .178), STRIP(.51, .74, .008, .178), STRIP(.76, .99, .008, .178)

def build():
    from mathutils import Vector as V
    exec(compile(open(f'{HERE}/zfight.py', encoding='utf8').read(), 'zfight.py', 'exec'), globals())
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.unit_settings.scale_length = 1; T = textures()
    m = bpy.data.materials.new(NAME); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; k = nt.links.new
    def img(t): i = nt.nodes.new('ShaderNodeTexImage'); i.image = T[t]; return i
    k(img('Color').outputs[0], b.inputs['Base Color']); q = nt.nodes.new('ShaderNodeSeparateColor'); k(img('ORM').outputs[0], q.inputs[0]); k(q.outputs[1], b.inputs['Roughness']); k(q.outputs[2], b.inputs['Metallic'])
    q = nt.nodes.new('ShaderNodeNormalMap'); k(img('Normal').outputs[0], q.inputs['Color']); k(q.outputs[0], b.inputs['Normal'])
    PART = {}
    def loft(part, rings, uv, caps=(True, True)):   # rings = cincin titik (x, y, z); uv(i, j, titik) per sudut
        P = PART.setdefault(part, ([], [], [])); vs, fs, us = P; o = len(vs); n = len(rings[0]); [vs.extend(r) for r in rings]
        for i in range(len(rings) - 1):
            for j in range(n):
                q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; fs.append([o + a * n + c % n for a, c in q]); us.append([uv(a, c, rings[a][c % n]) for a, c in q])
        for i, on in ((0, caps[0]), (len(rings) - 1, caps[1])):
            if on: fs.append([o + i * n + j for j in range(n)]); c = [sum(p[a] for p in rings[i]) / n for a in range(3)]; us.append([tuple(x * .98 + y * .02 for x, y in zip(uv(i, j, rings[i][j]), uv(i, 0, rings[i][0]))) for j in range(n)])
    def tube(part, prof, n, uv, off=.5, caps=(True, True)):   # prof = [(z, rx, ry)] mengikuti lengkung gagang
        L = prof[-1][0] - prof[0][0]
        loft(part, [[(rx * math.cos(2 * math.pi * (j + off) / n), curve(z) + ry * math.sin(2 * math.pi * (j + off) / n), z) for j in range(n)] for z, rx, ry in prof], lambda i, j, p: uv((prof[i][0] - prof[0][0]) / L, .04 + .92 * abs(2 * j / n - 1)), caps)
    side = lambda i, j, p: head_uv(p[1], p[2])
    # bilah: penampang lensa tipis, menebal di rumah kepala, tepi terasah
    N = 12; rows = [(0, .15), (.08, .125), (.2, .088), (.36, .066), (.52, .055), (.68, .047), (.80, .040), (.865, .034), (.94, .017), (1, .004)]; R = []
    for r, w in rows:
        P = [blade_point(r, j / N) for j in range(N + 1)]; x = [w * (1 - .5 * abs(2 * j / N - 1) ** 5) for j in range(N + 1)]
        R.append([(x[j], P[j][1], P[j][0]) for j in range(N + 1)] + [(-x[j], P[j][1], P[j][0]) for j in range(N, -1, -1)])
    loft('Head', R, side)
    # duri: penampang delapan sisi, melengkung ke arah tangan
    R = []
    for t in (0, .08, .2, .38, .56, .74, .9, 1):
        z, y = bez((HEAD - .02, .16), (HEAD - .06, .72), (HEAD + .3, SPIKE), t); w = .125 * (1 - t) ** .75 + .008; h = .155 * (1 - t) ** .8 + .008; dz, dy = [2 * (1 - t) * (b_ - a_) + 2 * t * (c_ - b_) for a_, b_, c_ in zip((HEAD - .02, .16), (HEAD - .06, .72), (HEAD + .3, SPIKE))]; l = math.hypot(dz, dy); dz, dy = dz / l, dy / l
        R.append([(w * math.cos(a), y - dz * h * math.sin(a), z + dy * h * math.sin(a)) for a in [math.pi / 4 * (j + .5) for j in range(8)]])
    loft('Head', R, side)
    # rumah kepala membulat + dua lidah besi + paku kuningan
    tube('Head', [(z, x, y) for z, x, y in ((-3.87, .125, .16), (-3.875, .165, .2), (-3.85, .182, .222), (-3.7, .19, .24), (-3.4, .19, .24), (-3.25, .182, .222), (-3.225, .165, .2), (-3.23, .125, .16))], 20, IRON)
    for s in (-1, 1):
        R = []
        for z, w, x in ((-3.4, .085, .175), (-3.2, .085, .172), (-2.9, .075, .166), (-2.6, .066, .163), (-2.42, .06, .16), (-2.36, .035, .15)):
            c = curve(z); R.append([(s * a, c + b_, z) for a, b_ in ((.09, -w), (x - .02, -w), (x, -w * .6), (x + .004, 0), (x, w * .6), (x - .02, w), (.09, w))])
        loft('Head', R, lambda i, j, p: IRON((p[2] + 3.4) / 1.1, .5 + p[1]))
        for z in (-3.04, -2.6):
            c = curve(z); R = [[(s * x, c + r * math.sin(math.pi / 4 * j), z + r * math.cos(math.pi / 4 * j)) for j in range(8)] for x, r in ((.14, .042), (.178, .042), (.19, .032), (.196, .012))]
            loft('Head', R, lambda i, j, p: BRASS(.5 + p[1], .5 + (p[2] - z) * 3))
    # gagang kayu: dua ruas yang bertemu di dalam lilitan
    tube('Haft', [(TIP, .085, .12), (TIP + .03, .11, .145), (-3.6, .115, .15), (-3.0, .118, .155), (-2.5, .122, .162), (-2.0, .122, .164), (-1.5, .118, .158), (-1.0, .112, .148), (-.66, .106, .138), (-.4, .1, .125)], 14, STRIP(.01, .8, .197, .368))
    tube('Haft', [(.2, .1, .125), (.36, .11, .14), (.46, .12, .155), (.56, .137, .178), (.64, .143, .186), (.69, .132, .17), (END, .1, .13)], 14, STRIP(.81, .99, .197, .368))
    # lilitan kulit setipis telapak + ikatan tali di kedua ujung dan di bawah lidah besi
    tube('Grip', [(-.66, .108, .141), (-.64, .124, .155)] + [(-.55 + i * .115, .127, .156) for i in range(9)] + [(.42, .13, .16), (.44, .112, .143)], 16, HIDE)
    for z0, n, rx, ry in ((-.735, 3, .112, .146), (.445, 2, .12, .155), (-2.3, 5, .124, .165)):
        for i in range(n):
            z = z0 + i * .042; tube('Grip', [(z - .021, rx - .01, ry - .01), (z - .012, rx + .014, ry + .014), (z + .012, rx + .014, ry + .014), (z + .021, rx - .01, ry - .01)], 14, STRIP(.02, .07, .008, .178))
    objs = []
    for n, (vs, fs, us) in PART.items():
        me = bpy.data.meshes.new(f'{NAME}_{n}'); me.from_pydata([(x, -z, y) for x, y, z in vs], [], fs); u = me.uv_layers.new(name='UVMap')
        for p, q in zip(me.polygons, us):
            for l, a in zip(p.loop_indices, q): u.data[l].uv = a
        me.materials.append(m); o = bpy.data.objects.new(me.name, me); bpy.context.collection.objects.link(o); objs.append(o)
        import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        for e in bm.edges: e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < math.radians(38)
        for f in bm.faces: f.smooth = True
        bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); lo, hi = [[f(v.co[a] for v in me.vertices) for a in range(3)] for f in (min, max)]
        lo, hi = (lo[0], lo[2], -hi[1]), (hi[0], hi[2], -lo[1]); print('MESH', json.dumps(dict(name=o.name, tris=len(me.polygons), size=[round(b_ - a, 4) for a, b_ in zip(lo, hi)], center=[round((a + b_) / 2, 4) for a, b_ in zip(lo, hi)])))
    bpy.context.view_layer.update(); zcheck(objs); return objs

def render(objs, tmp):
    from mathutils import Matrix, Vector as V
    sc = bpy.context.scene; B = lambda p: V((p[0], -p[2], p[1])); sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'Standard'; sc.render.film_transparent = True
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; g = nt.nodes['Background']; g.inputs[1].default_value = 1; sky = nt.nodes.new('ShaderNodeValToRGB'); tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ')
    sky.color_ramp.elements[0].color = (.30, .27, .23, 1); sky.color_ramp.elements[1].color = (.75, .84, .95, 1); sky.color_ramp.elements[0].position = .0; nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs[2], sky.inputs[0]); nt.links.new(sky.outputs[0], g.inputs[0])
    sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 3; sun.data.angle = .1; sun.data.color = (1, .95, .86); sc.collection.objects.link(sun); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam
    def shot(name, pos, tgt, size, ortho=None, lens=50, roll=0, light=(-.6, .5, 0)):
        P, Q = B(pos), B(tgt); cam.location = P; cam.matrix_world = Matrix.Translation(P) @ (Q - P).to_track_quat('-Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(roll, 4, 'Z'); cam.data.type = 'ORTHO' if ortho else 'PERSP'; cam.data.lens = lens
        if ortho: cam.data.ortho_scale = ortho
        sun.matrix_world = cam.matrix_world @ Matrix.Rotation(light[0], 4, 'X') @ Matrix.Rotation(light[1], 4, 'Y'); sc.render.resolution_x, sc.render.resolution_y = size; sc.render.filepath = f'{tmp}/{name}.png'; bpy.ops.render.render(write_still=True)
    mid = (0, -.05, -1.72); shot('side', (30, -.05, -1.72), mid, (1500, 800), 5.2); shot('head', (4.6, 2.0, -7.1), (0, -.1, -3.3), (900, 800), None, 64); shot('grip', (3.5, 1.4, 1.6), (0, 0, -.3), (900, 600), None, 80)
    shot('icon', (30, 6, -1.72), (0, -.1, -1.78), (700, 700), 5.6, roll=math.radians(-45), light=(-.5, -.4, 0))
    J = json.load(open(f'{tmp}/pose.json')); r, p = J['W']['RightHand']; M = Matrix(((*r[0], p[0]), (*r[1], p[1]), (*r[2], p[2]), (0, 0, 0, 1))); C = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    for o in objs: o.matrix_world = C @ M @ C.inverted()
    def flat(n, c): m = bpy.data.materials.new(n); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*c, 1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .9; return m
    skin, shirt, dark = flat('skin', (.6, .38, .25)), flat('shirt', (.55, .5, .4)), flat('pants', (.1, .13, .2))
    for n, (r, p) in J['W'].items():
        bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; s_ = J['size'][n]; M = Matrix(((*r[0], p[0]), (*r[1], p[1]), (*r[2], p[2]), (0, 0, 0, 1))); o.matrix_world = C @ M @ C.inverted() @ Matrix.Diagonal((s_[0], s_[2], s_[1], 1))
        o.data.materials.append(skin if n in ('Head', 'LeftHand', 'RightHand') else dark if 'Leg' in n or 'Foot' in n or n == 'LowerTorso' else shirt)
    shot('held', (18, 7, -13), (.5, 3.2, -1), (800, 900), None, 90); shot('cam', (3, 9.6, 12.5), (.6, 3.6, -1), (800, 900), None, 60)

if __name__ == '__main__' and bpy:
    objs = build(); tmp = sys.argv[-1]
    if 'preview' not in sys.argv:
        bpy.ops.export_scene.gltf(filepath=f'{OUT}/{NAME}.glb', export_format='GLB', export_apply=True); bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/{NAME}.blend')
    render(objs, tmp)
elif __name__ == '__main__':
    sys.path.insert(0, f'{HERE}/../../animations/source'); sys.dont_write_bytecode = True; import boarding_axe_moves as M; from PIL import Image; W = M.pose(M.idle)[0]
    with tempfile.TemporaryDirectory() as tmp:
        json.dump(dict(size=M.SIZE, W={n: [m.tolist(), p.tolist()] for n, (m, p) in W.items()}), open(f'{tmp}/pose.json', 'w'))
        r = subprocess.run([M.BLENDER, '--background', '--python-exit-code', '1', '--python', os.path.abspath(__file__), '--', *sys.argv[1:], tmp], capture_output=True, text=True); print('\n'.join(l for l in (r.stdout + r.stderr).splitlines() if l.startswith(('MESH', 'ZFIGHT', '   ', 'GAGAL', 'Trace', 'Error')) or 'Error' in l)); r.check_returncode()
        A = lambda n: Image.open(f'{tmp}/{n}.png').convert('RGBA'); s = Image.new('RGBA', (2300, 1540), (206, 200, 188, 255))
        for n, at in (('side', (0, 0)), ('head', (1450, 0)), ('grip', (0, 820)), ('held', (850, 680)), ('cam', (1550, 680))): i = A(n); s.paste(i, at, i)
        s.convert('RGB').save(f'{OUT}/previews/{NAME}.png'); i = A('icon'); i = i.crop(i.getbbox()); k = 244 / max(i.size); i = i.resize((round(i.width * k), round(i.height * k)), Image.LANCZOS); o = Image.new('RGBA', (256, 256)); o.paste(i, ((256 - i.width) // 2, (256 - i.height) // 2)); os.makedirs(f'{OUT}/../ui/tools', exist_ok=True); o.save(f'{OUT}/../ui/tools/{NAME}.png')
