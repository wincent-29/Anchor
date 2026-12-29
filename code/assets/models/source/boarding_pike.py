# Model final Boarding Pike (tombak naval).  python boarding_pike.py [tex|model|preview]   (tanpa argumen = semua)
#   tex: ../textures_boarding_pike/*.png · model: ../BoardingPike.{blend,glb} · preview: ../previews/BoardingPike.png + ../../ui/tools/BoardingPike.png
# Ruang tangan kanan = ruang Roblox: x kanan, y atas, mata ke -Z; titik asal = pusat genggaman. Ke Blender: (x, -z, y);
# pengekspor glTF (Y atas) mengembalikannya persis ke ruang tangan. Preview butuh ../../animations/BoardingPikeIdle.json.
import json, math, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.normpath(f'{HERE}/..'); TEX = f'{OUT}/textures_boarding_pike'; NAME = 'BoardingPike'
BLENDER = r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
TIP, BUTT = 8.0, 1.5
# Wilayah atlas 1024: (x0, y0, x1, y1) piksel dari kiri atas
RECT = dict(wood=(0, 0, 1024, 256), blade=(0, 256, 512, 512), iron=(512, 256, 1024, 512), leather=(0, 512, 512, 704), cord=(512, 512, 1024, 704), cloth=(0, 704, 512, 1024), iron2=(512, 704, 1024, 1024))
UP = .5   # besi & kain digeser mundur sejauh ini supaya mata tombak lebih panjang (rev 2, 2026-12-30)
Z = dict(wood=(BUTT, -5.4), leather=(.62, -.62), cord=(-1.55, -2.5), iron=(-3.4, -5.9), butt=(BUTT, 1.0))   # bentang z tiap bahan
clip = lambda t, a=0, b=1: np.clip(t, a, b)
def sm(a, b, x): t = clip((x - a) / (b - a)); return t * t * (3 - 2 * t)

def textures():
    from PIL import Image
    rng = np.random.default_rng(11); os.makedirs(TEX, exist_ok=True)
    C = np.zeros((1024, 1024, 3)); H = np.zeros((1024, 1024)); G = np.ones((1024, 1024)); M = np.zeros((1024, 1024))
    def noise(h, w, sy, sx):
        n = rng.standard_normal((h, w)); fy, fx = np.fft.fftfreq(h)[:, None], np.fft.fftfreq(w)[None]
        r = np.fft.ifft2(np.fft.fft2(n) * np.exp(-2 * np.pi ** 2 * ((fy * sy) ** 2 + (fx * sx) ** 2))).real; return (r - r.mean()) / r.std()
    def put(n, col, h, r, m): x0, y0, x1, y1 = RECT[n]; C[y0:y1, x0:x1] = col; H[y0:y1, x0:x1] = h; G[y0:y1, x0:x1] = r; M[y0:y1, x0:x1] = m
    def grid(n): x0, y0, x1, y1 = RECT[n]; w, h = x1 - x0, y1 - y0; return h, w, (np.arange(h)[:, None] + .5) / h, (np.arange(w)[None] + .5) / w
    # kayu ash: serat panjang, kusam oleh tangan di sekitar genggaman, gelap di dekat besi
    h, w, v, u = grid('wood'); fib, fine, blot = noise(h, w, 1.6, 90), noise(h, w, .7, 22), noise(h, w, 30, 70)
    ring = np.sin(2 * np.pi * (v * 9 + noise(h, w, 14, 160) * .35)); z = Z['wood'][0] + (Z['wood'][1] - Z['wood'][0]) * u
    t = 1 + .055 * ring + .06 * fib + .03 * fine + .05 * blot; hand = np.exp(-((z + 1.05) / .8) ** 2) + np.exp(-((z - .9) / .3) ** 2); soot = sm(-4.4, -5.2, z)
    crack = sm(1.9, 2.6, noise(h, w, 1.1, 60)); col = np.array([.415, .315, .215]) * t[..., None] * (1 - .20 * hand - .22 * soot - .25 * crack)[..., None]
    put('wood', col, .22 * ring + .30 * fib + .15 * fine - 1.0 * crack, .74 + .04 * fib - .14 * hand, 0)
    # baja: tepi terasah terang, tulang tengah, alur tempa melintang samar
    h, w, v, u = grid('blade'); a = abs(v - .5) * 2; forge, scr, blot = noise(h, w, 16, 9), noise(h, w, .8, 26), noise(h, w, 34, 40); wav = noise(1, w, 1, 9) * .03
    edge = sm(.76 + wav, .84 + wav, a); ridge = np.exp(-(a / .06) ** 2); pit = sm(1.6, 2.6, noise(h, w, 2.2, 2.2))
    lum = .41 + .012 * forge + .012 * scr + .022 * blot + .12 * edge + .035 * ridge - .035 * pit * (1 - edge)
    put('blade', lum[..., None] * np.array([.97, 1.0, 1.035]), .5 * forge * (1 - edge) + .1 * scr + .5 * sm(.70, .84, a) * -1 - .12 * pit, .47 + .03 * blot - .11 * edge + .08 * pit, .85)
    # besi tempa: lebih gelap, bekas palu, karat tipis
    for n in ('iron', 'iron2'):
        h, w, v, u = grid(n); dent, fine, blot = noise(h, w, 11, 13), noise(h, w, 1, 1), noise(h, w, 28, 30); rust = (sm(.7, 2.2, blot + .25 * fine) * .42)[..., None]
        put(n, (.225 + .014 * dent + .008 * fine + .015 * blot)[..., None] * np.array([1, 1.0, 1.02]) * (1 - rust) + rust * np.array([.30, .205, .145]), .9 * dent + .12 * fine, .6 + .03 * dent + .16 * rust[..., 0], .75 - .45 * rust[..., 0])
    # kulit: pita dililit miring, sambungan tipis
    h, w, v, u = grid('leather'); s = (u * 8 + v) % 1; seam = 1 - sm(0, .10, np.minimum(s, 1 - s)); gr, blot = noise(h, w, 2, 2), noise(h, w, 24, 24)
    put('leather', np.array([.205, .135, .088]) * (1 + .05 * gr + .09 * blot + .10 * sm(.3, .1, abs(s - .5)) - .42 * seam)[..., None], .25 * gr - 1.6 * seam + .5 * np.sin(np.pi * s), .7 + .03 * gr + .1 * seam, 0)
    # tali: lilitan rapat, tiap untai berpilin
    h, w, v, u = grid('cord'); s = (u * 26 + v) % 1; prof = np.sin(np.pi * s); twist = np.sin(2 * np.pi * (v * 22 + s * .9)); gr, blot = noise(h, w, 1, 1), noise(h, w, 26, 40)
    put('cord', np.array([.43, .365, .265]) * (.62 + .40 * prof ** .7 + .05 * twist * prof + .03 * gr + .07 * blot)[..., None], 2.4 * prof + .4 * twist * prof, .9, 0)
    # kain merah usang: tenunan, pudar, noda gelap di ujung bawah
    h, w, v, u = grid('cloth'); weave = np.sin(u * w * np.pi / 3) * np.sin(v * h * np.pi / 3); blot, streak = noise(h, w, 26, 26), noise(h, w, 4, 40)
    put('cloth', np.array([.36, .125, .10]) * (1 + .04 * weave + .10 * blot + .07 * streak - .30 * sm(.7, 1, u))[..., None] + .02 * sm(0, 2, blot)[..., None], .3 * weave + .5 * streak, .94, 0)
    gy, gx = (np.roll(H, -1, 0) - np.roll(H, 1, 0)), (np.roll(H, -1, 1) - np.roll(H, 1, 1)); N = np.dstack([-gx * .55, gy * .55, np.ones_like(H)]); N /= np.linalg.norm(N, axis=2, keepdims=True)
    im = lambda a: Image.fromarray(np.uint8(clip(a) * 255 + .5)); im(clip(C)).save(f'{TEX}/Color.png'); im(N * .5 + .5).save(f'{TEX}/Normal.png'); im(np.dstack([np.ones_like(G), clip(G), clip(M)])).save(f'{TEX}/ORM.png')

# ---------- dari sini di dalam Blender
def build():
    import bpy, bmesh
    from mathutils import Vector
    exec(compile(open(f'{HERE}/zfight.py', encoding='utf8').read(), 'zfight.py', 'exec'), globals()); bpy.ops.wm.read_factory_settings(use_empty=True)
    m = bpy.data.materials.new('BoardingPike'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    def img(n, data): t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{TEX}/{n}.png'); t.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return t.outputs['Color']
    sep, nm = nt.nodes.new('ShaderNodeSeparateColor'), nt.nodes.new('ShaderNodeNormalMap'); L = nt.links.new
    L(img('Color', 0), b.inputs['Base Color']); L(img('ORM', 1), sep.inputs[0]); L(sep.outputs[1], b.inputs['Roughness']); L(sep.outputs[2], b.inputs['Metallic']); L(img('Normal', 1), nm.inputs['Color']); L(nm.outputs[0], b.inputs['Normal'])
    class Part:
        def __init__(s): s.v, s.f, s.uv, s.sm = [], [], [], []
        def face(s, pts, uv, rect, smooth=True):
            x0, y0, x1, y1 = RECT[rect]; i = len(s.v); s.v += pts; s.f.append(tuple(range(i, i + len(pts)))); s.sm.append(smooth)
            s.uv.append([((x0 + 3 + clip(a) * (x1 - x0 - 6)) / 1024, 1 - (y0 + 3 + clip(c) * (y1 - y0 - 6)) / 1024) for a, c in uv])
        def loft(s, rings, mats, spans, smooth=True, caps=(True, True), start=0):   # rings: daftar titik xyz berjumlah sama
            n = len(rings[0]); mid = lambda r: tuple(np.mean(r, 0))
            for k in range(len(rings) - 1):
                (a0, a1) = spans[k]; mt = mats[k]
                for i in range(n):
                    j = (i + 1) % n; q = [rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]]
                    if np.linalg.norm(np.subtract(q[0], q[1])) + np.linalg.norm(np.subtract(q[2], q[3])) < 2e-4: continue
                    s.face(q, [(a0, i / n), (a0, (i + 1) / n), (a1, (i + 1) / n), (a1, i / n)], mt, smooth)
            for r, on, mt in ((rings[0][::-1], caps[0], mats[0]), (rings[-1], caps[1], mats[-1])):
                if on: c = np.mean(r, 0); s.face([tuple(p) for p in r], [(.5 + (p[0] - c[0]) * .6, .5 + (p[1] - c[1]) * .6) for p in r], mt, False)
        def make(s, name):
            me = bpy.data.meshes.new(name); me.from_pydata([(p[0], -p[2], p[1]) for p in s.v], [], s.f); uv = me.uv_layers.new(name='UVMap')
            for p, q, sh in zip(me.polygons, s.uv, s.sm):
                p.use_smooth = sh
                for l, c in zip(p.loop_indices, q): uv.data[l].uv = c
            bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            for e in bm.edges: e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(42))
            bm.to_mesh(me); bm.free(); me.materials.append(m); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.calc_loop_triangles(); print(name, len(me.loop_triangles), 'tris'); return o
    sc = bpy.context.scene; wood, metal = Part(), Part(); N = 16; rng = np.random.default_rng(3)
    # Kulit luar batang = SATU permukaan bertingkat (tidak ada lapisan bertumpuk): kayu, kulit, tali, kain
    shaft = lambda z: float(np.interp(z, [-5.7, -4.0, -1, 1.5], [.080, .092, .106, .110]))
    ring = lambda z, r, wob=0: [((r + wob * math.sin(i * 2.4 + z * 9)) * math.cos(2 * math.pi * i / N), (r + wob * math.sin(i * 2.4 + z * 9)) * math.sin(2 * math.pi * i / N), z) for i in range(N)]
    st = [(1.14, 0, 'wood')]; add = lambda z, d, mt, w=0: st.append((z, d, mt, w))
    for z0, z1, d, mt, w, step in ((.62, -.62, .02, 'leather', .002, .31), (-1.55, -2.5, .02, 'cord', .002, .32), (-4.08 + UP, -4.3 + UP, .03, 'cloth', .008, .055)):
        add(z0, 0, mt); add(z0 - .02, d, mt, w); n = max(1, round((z0 - z1 - .04) / step))
        for i in range(1, n + 1): add(z0 - .02 + (z1 - z0 + .04) * i / n, d + (.012 * math.sin(i * 2.6) if mt == 'cloth' else 0), mt, w)
        add(z1, 0, 'wood')
    add(-4.42 + UP, 0, 'wood'); st = [(*q, 0)[:4] for q in st]; rs = [ring(z, shaft(z) + d, w) for z, d, _, w in st]
    def U(mt, z): a, c = {**Z, 'cloth': (-3.95 + UP, -4.45 + UP)}[mt]; return (z - a) / (c - a)
    wood.loft(rs, [q[2] for q in st[:-1]], [(U(p[2], p[0]), U(p[2], q[0])) for p, q in zip(st, st[1:])], caps=(False, False))
    # dua ujung kain tipis yang terkulai ke bawah-belakang, ujungnya sobek
    for s, L_, W_ in ((-1, .95, .20), (1, .68, .17)):
        n, k = 7, 5; g = np.zeros((n + 1, k, 3))
        for i in range(n + 1):
            t = i / n
            for j in range(k):
                c = (j / (k - 1) - .5) * W_ * (1 - .22 * t); rag = (.10 * (j % 2) + .05 * rng.random()) * (i == n)
                g[i, j] = (s * (.055 + .13 * t) + c, -.108 - .03 * math.cos(c * 9) - (L_ - rag) * (.50 * t + .28 * t * t) + .022 * math.sin(j * 1.9 + t * 7 + s), -4.19 + UP + (L_ - rag) * (.62 * t - .10 * t * t) + .025 * math.sin(t * 6 + j))
        d = np.array([0, .011, .008]); q = lambda i, j, e: tuple(g[i, j] + e * d)
        for e in (1, -1):
            for i in range(n):
                for j in range(k - 1): wood.face([q(i, j, e), q(i + 1, j, e), q(i + 1, j + 1, e), q(i, j + 1, e)][::e], [(.1 + .9 * i / n, j / (k - 1)), (.1 + .9 * (i + 1) / n, j / (k - 1)), (.1 + .9 * (i + 1) / n, (j + 1) / (k - 1)), (.1 + .9 * i / n, (j + 1) / (k - 1))][::e], 'cloth')
        rim = [(i, 0) for i in range(n)] + [(n, j) for j in range(k - 1)] + [(i, k - 1) for i in range(n, 0, -1)] + [(0, j) for j in range(k - 1, 0, -1)]
        for a, c in zip(rim, rim[1:] + rim[:1]): wood.face([q(*a, 1), q(*c, 1), q(*c, -1), q(*a, -1)], [(.5, .1), (.52, .1), (.52, .12), (.5, .12)], 'cloth')
    # Besi: soket panjang + dua bilah penguat (langet) di atas & bawah batang, satu permukaan dengan kayu di antaranya
    H_ = math.radians(36); base = sorted({round(a, 6) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)} - {round(math.pi / 2, 6), round(3 * math.pi / 2, 6)})
    prof = [(a, 0) for a in base if not any(abs(a - c) < H_ + .05 for c in (math.pi / 2, 3 * math.pi / 2))]
    for c in (math.pi / 2, 3 * math.pi / 2): prof += [(c - H_, 0), (c - H_ + 1e-4, 1), (c - H_ / 2, 1), (c, 1), (c + H_ / 2, 1), (c + H_ - 1e-4, 1), (c + H_, 0)]
    prof.sort(); lang = lambda z, up: [((shaft(z) + (.026 if e else 0) * up) * math.cos(a), (shaft(z) + (.026 if e else 0) * up) * math.sin(a), z) for a, e in prof]
    zs = [(-4.42, 0), (-4.44, 1), (-4.7, 1), (-5.0, 1), (-5.3, 1), (-5.56, 1)]; zs = [(z + UP, e) for z, e in zs]; rs = [lang(*q) for q in zs]; n = len(prof)
    for k in range(len(rs) - 1):
        for i in range(n):
            j = (i + 1) % n; iron = prof[i][1] or prof[j][1]; P = metal if iron else wood; mt = 'iron' if iron else 'wood'; f = [rs[k][i], rs[k][j], rs[k + 1][j], rs[k + 1][i]]
            P.face(f, [(U(mt, p[2]), (i + o) / n) for p, o in zip(f, (0, 1, 1, 0))], mt)
    for z in (-4.62 + UP, -5.0 + UP, -5.38 + UP):   # paku keling
        for s in (1, -1):
            r0 = shaft(z) + .024; metal.loft([[(r * math.cos(a), s * (r0 + h), z + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)] for r, h in ((.036, 0), (.030, .014), (.014, .021))], ['iron2'] * 2, [(.1, .12), (.12, .14)], caps=(False, True))
    so = [(-5.56, shaft(-5.56 + UP)), (-5.565, .124), (-5.60, .131), (-5.68, .131), (-5.72, .120), (-5.95, .112), (-6.2, .098), (-6.36, .088), (-6.52, .078)]; so = [(z + UP, q) for z, q in so]
    metal.loft([ring(*q) for q in so], ['iron'] * 8, [(U('iron', a[0]), U('iron', c[0])) for a, c in zip(so, so[1:])], caps=(True, True))
    # palang kecil ramping, ujungnya sedikit melengkung ke depan
    for s in (1, -1):
        R_ = []
        for t in np.linspace(0, 1, 6):
            x, w, h = .06 + .34 * t, .070 - .040 * t, .052 - .027 * t; z = -6.0 + UP - .15 * t * t; R_.append([(s * x, h * math.sin(a) * (1 if abs(math.sin(a)) < .8 else .95), z + w * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 10, endpoint=False)])
        x = R_[-1]; c = np.mean(x, 0); R_.append([tuple(c + (np.array(p) - c) * .5 + np.array([s * .022, 0, -.004])) for p in x]); metal.loft(R_, ['iron2'] * 6, [(.2 + .1 * i, .3 + .1 * i) for i in range(6)])
    # mata daun ramping: tulang tengah, sisi cekung, tepi terasah
    z0, z1 = -6.40 + UP, -TIP; S = []
    for t in (0, .06, .13, .21, .30, .40, .52, .64, .76, .87, .95, 1):
        w = float(np.interp(t, [0, .06, .13, .21, .30, .40, .52, .64, .76, .87, .95, 1], [.062, .085, .140, .196, .228, .232, .214, .182, .137, .083, .036, .003])); h = float(np.interp(t, [0, .13, .4, .8, 1], [.078, .078, .068, .042, .004]))
        S.append((z0 + (z1 - z0) * t, w, h, t))
    for (za, wa, ha, ta), (zb, wb, hb, tb) in zip(S, S[1:]):
        for s in (1, -1):       # atas / bawah
            for x in (1, -1):   # kanan / kiri
                for (e0, d0), (e1, d1) in (((0, 1), (.42, .40)), ((.42, .40), (.80, .16)), ((.80, .16), (1, .004))):
                    p = [(x * e0 * wa, s * d0 * ha, za), (x * e1 * wa, s * d1 * ha, za), (x * e1 * wb, s * d1 * hb, zb), (x * e0 * wb, s * d0 * hb, zb)]
                    metal.face(p, [(ta, .5 + x * e0 * .48), (ta, .5 + x * e1 * .48), (tb, .5 + x * e1 * .48), (tb, .5 + x * e0 * .48)], 'blade')
    # pangkal: selongsong besi berujung tumpul
    bt = [(1.14, .108), (1.145, .126), (1.17, .132), (1.24, .132), (1.27, .124), (1.38, .116), (1.45, .097), (1.485, .063), (BUTT, .025)]; metal.loft([ring(z, r) for z, r in bt], ['iron2'] * 8, [(i / 8, (i + 1) / 8) for i in range(8)], caps=(True, True))
    A, B_ = wood.make('PikeShaft'), metal.make('PikeMetal')
    for o in (A, B_): c = [(min(v.co[k] for v in o.data.vertices) + max(v.co[k] for v in o.data.vertices)) / 2 for k in range(3)]; s = [max(v.co[k] for v in o.data.vertices) - min(v.co[k] for v in o.data.vertices) for k in range(3)]; print('PUSAT', o.name, [round(q, 4) for q in (c[0], c[2], -c[1])], 'UKURAN', [round(q, 4) for q in (s[0], s[2], s[1])])
    zcheck([A, B_]); print('PEMERIKSAAN LOLOS')
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/{NAME}.glb', export_format='GLB'); bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/{NAME}.blend')

def stage(D):   # render mentah untuk preview & ikon
    import bpy
    from mathutils import Matrix, Vector
    bpy.ops.wm.open_mainfile(filepath=f'{OUT}/{NAME}.blend'); sc = bpy.context.scene; pike = [bpy.data.objects[n] for n in ('PikeShaft', 'PikeMetal')]; Bz = lambda p: Vector((p[0], -p[2], p[1])); C = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    sc.render.engine = 'BLENDER_EEVEE'; sc.view_settings.view_transform = 'Standard'; sc.render.film_transparent = True; sc.eevee.taa_render_samples = 48
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.62, .70, .80, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .9
    for e, r, c in ((3.2, (.7, .35, .3), (1, .95, .86)), (1.2, (1.1, -.3, 3.4), (.8, .9, 1))): l = bpy.data.lights.new('l', 'SUN'); l.energy = e; l.color = c; o = bpy.data.objects.new('l', l); o.rotation_euler = r; sc.collection.objects.link(o)
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam
    def shot(n, pos, tgt, size, ortho=None, lens=50, roll=0):
        P, Q = Bz(pos), Bz(tgt); cam.location = P; cam.rotation_euler = ((Q - P).to_track_quat('-Z', 'Y') @ Matrix.Rotation(roll, 4, 'Z').to_quaternion()).to_euler(); cam.data.type = 'ORTHO' if ortho else 'PERSP'
        if ortho: cam.data.ortho_scale = ortho
        cam.data.lens = lens; sc.render.resolution_x, sc.render.resolution_y = size; sc.render.filepath = f'{D}/{n}.png'; bpy.ops.render.render(write_still=True)
    mid = (BUTT - TIP) / 2; shot('top', (.001, 30, mid), (0, 0, mid), (300, 2000), 9.9); shot('side', (30, 0, mid), (0, 0, mid), (2000, 300), 9.9); shot('head', (3.2, 2.6, -8.2), (0, -.1, -6.0), (1100, 700), None, 60); shot('grip', (3.4, 2.2, 1.4), (0, -.05, -.4), (1100, 700), None, 60)
    # ikon: batang dimampatkan (hanya untuk gambar kecil), mata & soket tetap ukuran asli
    saved = []
    for o in pike:
        for v in o.data.vertices:
            saved.append((v, v.co.copy())); z = -v.co.y; v.co.y = -(z if z < -4 else -4 + (z + 4) * .32); v.co.x *= 1.25; v.co.z *= 1.25
    shot('icon', (2.65, 6, -5.03), (.25, 0, -4.95), (512, 512), 5.4, roll=math.radians(-45 + 0)); [setattr(v, 'co', c) for v, c in saved]
    J = json.load(open(f'{OUT}/../animations/{NAME}Idle.json')); f = J['frames'][0]; col = dict(skin=(.55, .36, .25), shirt=(.45, .47, .46), pants=(.12, .14, .18), boot=(.09, .06, .045)); mats = {}
    for k, c in col.items(): m = bpy.data.materials.new(k); m.use_nodes = True; q = m.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value = (*c, 1); q.inputs['Roughness'].default_value = .85; mats[k] = m
    for n, W in f['W'].items():
        if n == 'Weapon': continue   # senjata bersendi sendiri (FreeWeapon)
        x, y, z = np.array(J['size'][n]) / 2; me = bpy.data.meshes.new(n); me.from_pydata([(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)], [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); o = bpy.data.objects.new(n, me); sc.collection.objects.link(o)
        me.materials.append(mats['skin' if n == 'Head' or 'Hand' in n else 'boot' if 'Foot' in n else 'pants' if 'Leg' in n or n == 'LowerTorso' else 'shirt']); o.matrix_world = C @ Matrix((*W, (0, 0, 0, 1))); k = o.modifiers.new('b', 'BEVEL'); k.width = .07; k.segments = 3
    G = C @ (Matrix((*f['W']['Weapon'], (0, 0, 0, 1))) if 'Weapon' in f['W'] else Matrix((*f['W']['RightHand'], (0, 0, 0, 1))) @ Matrix.Translation((0, -.158, 0))) @ C.inverted()
    for o in pike: o.matrix_world = G
    shot('held', (11, 6.5, -10), (0, 3.1, -1.8), (1000, 900), None, 50); shot('held_cam', (4.2, 9.5, 13), (0, 2.9, -2), (1000, 900), None, 50)

def compose(D):
    from PIL import Image, ImageDraw, ImageFont
    W = Image.new('RGB', (2060, 2260), (214, 208, 196)); T = ImageDraw.Draw(W); F = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 26)
    def pic(n, x, y, w, t, rot=0): a = Image.open(f'{D}/{n}.png').convert('RGBA'); a = a.rotate(rot, expand=True) if rot else a; a = a.resize((w, round(a.height * w / a.width)), Image.LANCZOS); W.paste(a, (x, y), a); T.text((x + 10, y + 6), t, (50, 40, 30), F)
    pic('top', 30, 20, 2000, 'Atas', -90); pic('side', 30, 270, 2000, 'Samping'); pic('head', 20, 560, 1010, 'Mata, soket, langet, palang, kain'); pic('grip', 1040, 560, 1010, 'Genggaman'); pic('held', 20, 1260, 1010, 'Dipegang'); pic('held_cam', 1040, 1260, 1010, 'Kamera pemain')
    ic = Image.open(f'{D}/icon.png').convert('RGBA'); bx = ic.getbbox(); ic = ic.crop(bx); k = 244 / max(ic.size); ic = ic.resize((round(ic.width * k), round(ic.height * k)), Image.LANCZOS); I = Image.new('RGBA', (256, 256)); I.paste(ic, ((256 - ic.width) // 2, (256 - ic.height) // 2)); os.makedirs(f'{OUT}/../ui/tools', exist_ok=True); I.save(f'{OUT}/../ui/tools/{NAME}.png'); W.paste(I, (900, 1990), I)
    os.makedirs(f'{OUT}/previews', exist_ok=True); W.save(f'{OUT}/previews/{NAME}.png')

def blender(*a):
    r = subprocess.run([BLENDER, '--background', '--python-exit-code', '1', '--python', os.path.abspath(__file__), '--', *a], capture_output=True, text=True, errors='replace'); print('\n'.join(l for l in r.stdout.splitlines() if any(k in l for k in ('tris', 'PUSAT', 'ZFIGHT', 'jarak', 'LOLOS', 'GAGAL', 'Error'))))
    if r.returncode: sys.exit((r.stdout + r.stderr)[-2500:])
if __name__ == '__main__' and '--' in sys.argv: a = sys.argv[sys.argv.index('--') + 1:]; build() if a[0] == 'model' else stage(a[1])
elif __name__ == '__main__':
    import tempfile
    do = sys.argv[1:] or ['tex', 'model', 'preview']
    if 'tex' in do: textures()
    if 'model' in do: blender('model')
    if 'preview' in do:
        with tempfile.TemporaryDirectory() as D: blender('preview', D); compose(D)
