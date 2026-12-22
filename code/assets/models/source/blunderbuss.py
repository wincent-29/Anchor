# Blunderbuss angkatan laut abad ke-18: model final. Jalankan: python blunderbuss.py [cepat]   (memanggil Blender sendiri; "cepat" = tanpa ekspor)
# Hasil: ../Blunderbuss.glb + .blend, ../previews/Blunderbuss.png, ../../ui/tools/Blunderbuss.png
# SUMBU: angka di file ini = ruang Handle Roblox (x kanan, y atas, -z = moncong), titik asal = pusat genggaman tangan kanan, 1 unit = 1 stud.
#   Blender = (x, -z, y); glTF mengembalikannya tepat ke (x, y, z) Roblox.
# Dipakai juga oleh ../../animations/source/blunderbuss_moves.py: STOCK, BARREL, AXIS, FORE, MUZZLE.
import json, math, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); MODELS = os.path.normpath(f'{HERE}/..'); BLENDER = r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
AXIS = .34; MUZZLE = (0, AXIS, -3.75); FORE = (0, .08, -1.12); BUTT = 1.25
# kayu: (z, atas, bawah, setengah lebar)
STOCK = [(1.22, .03, -.64, .145), (1.05, .055, -.585, .15), (.8, .09, -.47, .147), (.55, .13, -.335, .138), (.32, .16, -.225, .128), (.1, .17, -.165, .125), (-.1, .185, -.155, .138), (-.26, .235, -.15, .168),
         (-.42, .305, -.145, .186), (-.7, .335, -.13, .19), (-1.0, .335, -.105, .188), (-1.3, .33, -.065, .176), (-1.65, .325, -.02, .163), (-2.0, .32, .025, .153)]
# laras: (z, jari-jari); 8 sisi sampai OCT, lalu bulat, corong melebar halus
BARREL = [(-.5, .15), (-.53, .178), (-1.12, .168), (-1.14, .186), (-1.2, .186), (-1.22, .160), (-1.8, .148), (-2.3, .143), (-2.33, .160), (-2.39, .160), (-2.42, .144), (-2.7, .152), (-3.0, .178), (-3.25, .22), (-3.46, .275), (-3.61, .332), (-3.66, .375), (-3.71, .392), (-3.75, .38)]
BORE = [(-3.75, .335), (-3.6, .29), (-3.4, .215), (-2.8, .10)]; OCT = -1.13
POINTS = [(x * w, y, z) for z, t, b, w in STOCK for x in (-1, 0, 1) for y in (t, (t + b) / 2, b)] + [(r * math.cos(a), AXIS + r * math.sin(a), z) for z, r in BARREL for a in [k * math.pi / 4 for k in range(8)]]   # titik permukaan untuk memeriksa tembus badan

def in_blender():
    import bpy, bmesh; from mathutils import Vector as V, Matrix, noise
    args = sys.argv[sys.argv.index('--') + 1:]; TMP, FAST = args[0], 'cepat' in args; B = lambda p: V((p[0], -p[2], p[1]))
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.unit_settings.scale_length = 1; exec(compile(open(f'{HERE}/zfight.py', encoding='utf8').read(), 'zfight.py', 'exec'), globals())
    made = []
    def new(vs, fs, m, sharp=38, bevel=0):
        me = bpy.data.meshes.new(m); me.from_pydata([B(v) for v in vs], [], fs); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if bevel: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .7], offset=bevel, segments=1, profile=.6, affect='EDGES', clamp_overlap=True)
        for f in bm.faces: f.smooth = True
        for e in bm.edges: e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(sharp))
        bm.to_mesh(me); bm.free(); me.materials.append(MAT[m]); o = bpy.data.objects.new(m, me); sc.collection.objects.link(o); made.append(o); return o
    def loft(rings, m, caps=(True, True), closed=False, **k):   # rings = daftar cincin titik
        n = len(rings[0]); vs = [p for r in rings for p in r]; R = len(rings); fs = [(a * n + i, a * n + (i + 1) % n, (a + 1) % R * n + (i + 1) % n, (a + 1) % R * n + i) for a in range(R if closed else R - 1) for i in range(n)]
        if caps[0] and not closed: fs.append(tuple(range(n)))
        if caps[1] and not closed: fs.append(tuple(range((R - 1) * n, R * n)))
        return new(vs, fs, m, **k)
    def oval(z, t, b, w, n=14, e=2.5, grow=0):   # penampang kayu: elips gemuk
        c, h = (t + b) / 2, (t - b) / 2 + grow; w += grow; f = lambda v: math.copysign(abs(v) ** (2 / e), v); return [(w * f(math.cos(2 * math.pi * (i + .5) / n)), c + h * f(math.sin(2 * math.pi * (i + .5) / n)), z) for i in range(n)]
    def curve(tab, z):   # interpolasi halus tabel STOCK
        for i in range(len(tab) - 1):
            a, b = tab[i], tab[i + 1]
            if a[0] >= z >= b[0]:
                p, q = tab[max(i - 1, 0)], tab[min(i + 2, len(tab) - 1)]; t = (z - a[0]) / (b[0] - a[0]); return [.5 * (2 * a[k] + (b[k] - p[k]) * t + (2 * p[k] - 5 * a[k] + 4 * b[k] - q[k]) * t * t + (3 * a[k] - p[k] - 3 * b[k] + q[k]) * t ** 3) for k in (1, 2, 3)]
        return tab[-1][1:]
    def turned(prof, m, n=24, y=AXIS, oct_to=None, caps=(True, True), x=0, **k):
        R = []
        for z, r in prof:
            o = oct_to is not None and z > oct_to; c = []
            for i in range(n): a = 2 * math.pi * i / n + math.pi / 8; q = r * (math.cos(math.pi / 8) / math.cos((a + math.pi / 8) % (math.pi / 4) - math.pi / 8) * 1.04 if o else 1); c.append((x + q * math.cos(a), y + q * math.sin(a), z))
            R.append(c)
        return loft(R, m, caps, **k)
    def plate(out, x0, x1, m, bevel=.012, **k):   # garis tepi (z, y) ditebalkan di sumbu x
        n = len(out); return new([(x0, y, z) for z, y in out] + [(x1, y, z) for z, y in out], [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], m, bevel=bevel, **k)
    def smooth(pts, n=4, loop=True):   # Catmull-Rom 2D
        L = len(pts); g = lambda i: pts[i % L] if loop else pts[min(max(i, 0), L - 1)]; o = []
        for i in range(L if loop else L - 1):
            p, a, b, q = (g(i + j) for j in (-1, 0, 1, 2))
            for s in range(n): t = s / n; o.append(tuple(.5 * (2 * a[k] + (b[k] - p[k]) * t + (2 * p[k] - 5 * a[k] + 4 * b[k] - q[k]) * t * t + (3 * a[k] - p[k] - 3 * b[k] + q[k]) * t ** 3) for k in range(len(a))))
        return o if loop else o + [tuple(pts[-1])]
    def ribbon(path, m, x=0, **k):   # path = (z, y, setengah lebar x, setengah tebal)
        R = []
        for i, (z, y, w, h) in enumerate(path):
            a, b = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]; d = math.hypot(b[0] - a[0], b[1] - a[1]); nz, ny = -(b[1] - a[1]) / d * h, (b[0] - a[0]) / d * h
            R.append([(x - w, y + ny * .55, z + nz * .55), (x - w * .6, y + ny, z + nz), (x + w * .6, y + ny, z + nz), (x + w, y + ny * .55, z + nz * .55), (x + w, y - ny * .55, z - nz * .55), (x + w * .6, y - ny, z - nz), (x - w * .6, y - ny, z - nz), (x - w, y - ny * .55, z - nz * .55)])
        return loft(R, m, **k)
    def screw(z, y, x0, x1, r, m='steel', n=8): return loft([[(x, y + q * math.sin(2 * math.pi * i / n), z + q * math.cos(2 * math.pi * i / n)) for i in range(n)] for x, q in ((x0, r), (x1 - math.copysign(.01, x1 - x0), r), (x1, r * .7))], m)

    # ---------- bahan prosedural (dipanggang ke satu atlas)
    MAT = {}
    def material(name, dark, light, rough, metal, grain, wear, bump):
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links.new; bs = N['Principled BSDF']; out = N['Material Output']; tc = N.new('ShaderNodeTexCoord')
        def mth(op, a, b=0, clamp=True):
            q = N.new('ShaderNodeMath'); q.operation = op; q.use_clamp = clamp
            for i, v in enumerate((a, b)): (L(v, q.inputs[i]) if hasattr(v, 'links') else setattr(q.inputs[i], 'default_value', v))
            return q.outputs[0]
        def noise_(scale, det, dist=0, s=grain): mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = s; L(tc.outputs['Object'], mp.inputs[0]); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = det; n.inputs['Distortion'].default_value = dist; L(mp.outputs[0], n.inputs['Vector']); return n.outputs[0]
        def ramp(v, lo, hi): q = N.new('ShaderNodeMapRange'); q.inputs[1].default_value, q.inputs[2].default_value = lo, hi; L(v, q.inputs[0]); return q.outputs[0]
        def blend(f, a, b, mode='MIX'):
            q = N.new('ShaderNodeMix'); q.data_type = 'RGBA'; q.blend_type = mode
            for i, v in ((0, f), (6, a), (7, b)): (L(v, q.inputs[i]) if hasattr(v, 'links') else setattr(q.inputs[i], 'default_value', v))
            return q.outputs[2]
        rgb = lambda c: (*[(v / 255) ** 2.2 for v in c], 1)
        g = noise_(3, 6, .6); big = noise_(1.6, 3, 0, (1, 1, 1)); geo = N.new('ShaderNodeNewGeometry'); edge = ramp(geo.outputs['Pointiness'], .515, .58); ao = N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .16; ao.samples = 16
        dirt = ramp(ao.outputs['AO'], .35, 1); c = blend(ramp(g, .33, .68), rgb(dark), rgb(light)); c = blend(mth('MULTIPLY', ramp(big, .42, .7), .28), c, rgb([v * .72 for v in dark])); worn = mth('MULTIPLY', edge, wear)
        c = blend(worn, c, rgb([min(255, v * 1.32 + 10) for v in light])); c = blend(mth('MULTIPLY', mth('SUBTRACT', 1, dirt), .62), c, rgb([v * .42 for v in dark])); r = mth('ADD', mth('SUBTRACT', rough, mth('MULTIPLY', worn, .14)), mth('MULTIPLY', ramp(g, .3, .7), .12)); r = mth('ADD', r, mth('MULTIPLY', mth('SUBTRACT', 1, dirt), .15))
        bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .02; L(g, bp.inputs['Height']); L(bp.outputs[0], bs.inputs['Normal']); L(c, bs.inputs['Base Color']); L(r, bs.inputs['Roughness']); bs.inputs['Metallic'].default_value = metal
        em = N.new('ShaderNodeEmission'); m['src'] = 1; MAT[name] = m; SRC[name] = dict(nt=nt, em=em, out=out, bs=bs, color=c, rough=r, metal=metal)
    SRC = {}
    material('wood', (74, 46, 30), (112, 73, 46), .56, 0, (9, .8, 9), .45, .35); material('steel', (76, 76, 77), (92, 92, 92), .46, 1, (4, 3, 4), .7, .08)
    material('brass', (116, 88, 47), (150, 118, 66), .42, 1, (4, 3, 4), .75, .10); material('dark', (30, 28, 27), (44, 41, 39), .8, 0, (5, 5, 5), .3, .3)

    # ---------- kayu
    zs = [1.22, 1.1, .9, .7, .52, .36, .2, .05, -.1, -.24, -.38, -.55, -.85, -1.2, -1.6, -2.0]
    loft([oval(z, *curve(STOCK, z)) for z in zs], 'wood', sharp=60)
    # ---------- laras + corong
    turned(BARREL + BORE, 'steel', 24, oct_to=OCT, caps=(True, False), sharp=30); turned([(-2.81, .101), (-2.8, .101)], 'dark', 24)
    loft([[(x * w, y, z) for x, y in ((-1, AXIS + .06), (-1, AXIS + .155 + h), (-.6, AXIS + .175 + h), (.6, AXIS + .175 + h), (1, AXIS + .155 + h), (1, AXIS + .06))] for z, w, h in ((-.56, .075, 0), (-.46, .075, 0))], 'steel')
    ribbon([(-.47, .435, .06, .05), (-.40, .345, .06, .035), (-.28, .25, .05, .022), (-.14, .205, .035, .018), (-.06, .19, .012, .012)], 'steel')   # ekor pangkal laras
    # ---------- kuningan: pelat popor, tutup ujung kayu, cincin tongkat pengisi, pelindung pelatuk, pelat kiri
    bt = curve(STOCK, 1.22); loft([oval(1.205, *bt, grow=.012), oval(1.235, *bt, grow=.016), oval(1.25, *bt, grow=.004), oval(1.254, *bt, grow=-.05)], 'brass')
    ribbon([(1.215, .04, .05, .016), (1.05, .06, .045, .016), (.92, .077, .03, .016), (.85, .085, .01, .01)], 'brass')
    ft = curve(STOCK, -2.0); loft([oval(-1.9, *curve(STOCK, -1.9), grow=.012), oval(-2.0, *ft, grow=.014), oval(-2.05, *ft, grow=0), oval(-2.06, *ft, grow=-.03)], 'brass')
    turned([(-2.0, .042), (-2.62, .038), (-2.64, .052), (-2.72, .056), (-2.76, .04)], 'wood', 10, y=.125); turned([(-2.36, .062), (-2.38, .07), (-2.48, .07), (-2.5, .062)], 'brass', 12, y=.128)
    guard = smooth([(.1, -.168), (-.04, -.166), (-.13, -.2), (-.2, -.32), (-.32, -.385), (-.5, -.385), (-.62, -.31), (-.68, -.185), (-.78, -.135), (-.95, -.112)], 2, False)
    ribbon([(z, y, .06 if -.7 < z < -.12 else .045, .016) for z, y in guard], 'brass')
    plate(smooth([(-.36, .1), (-.46, .17), (-.62, .14), (-.78, .17), (-.92, .1), (-.78, .06), (-.62, .09), (-.46, .05)], 3), -.165, -.206, 'brass')
    for z in (-.45, -.79): screw(z, .11, -.19, -.222, .027)
    # ---------- kunci batu api (sisi kanan)
    plate(smooth([(-.2, .1), (-.28, .185), (-.44, .215), (-.7, .225), (-.95, .215), (-1.03, .13), (-.95, .045), (-.7, .02), (-.44, .015), (-.28, .04)], 3), .13, .215, 'steel', .014)
    pan = [[(.235 + .062 * w * math.cos(2 * math.pi * i / 12), .2 + h, -.71 + .085 * w * math.sin(2 * math.pi * i / 12)) for i in range(12)] for h, w in ((-.045, .55), (0, .95), (.04, 1.05), (.05, .95))]; loft(pan, 'brass')
    plate([(-.67, .265), (-.80, .262), (-.845, .285), (-.835, .36), (-.80, .46), (-.785, .535), (-.76, .54), (-.765, .46), (-.79, .37), (-.795, .305), (-.67, .295)], .19, .29, 'steel', .008)   # tutup mangkuk
    ribbon([(-.99, .13, .025, .014), (-.92, .19, .025, .014), (-.86, .235, .025, .014), (-.82, .25, .025, .014)], 'steel', x=.238)
    for z, y in ((-.3, .11), (-.93, .12)): screw(z, y, .2, .234, .03)
    ribbon([(-.38, -.13, .02, .02), (-.4, -.2, .02, .02), (-.38, -.27, .022, .016), (-.33, -.33, .024, .012)], 'steel')   # pelatuk jari
    body = list(made); made.clear()
    # ---------- pelatuk batu api: mesh terpisah, poros di (0,26; 0,13; -0,46)
    plate(smooth([(-.50, .085), (-.42, .075), (-.385, .13), (-.40, .2), (-.35, .27), (-.335, .35), (-.37, .43), (-.43, .47), (-.44, .52), (-.40, .60), (-.445, .60), (-.49, .53), (-.60, .515), (-.61, .47), (-.49, .45), (-.44, .41), (-.415, .35), (-.43, .29), (-.49, .22), (-.525, .15)], 2), .222, .292, 'steel', .012)
    screw(-.455, .135, .285, .318, .036); plate([(-.47, .505), (-.60, .5), (-.615, .535), (-.6, .565), (-.47, .565)], .215, .3, 'steel', .01)
    plate([(-.5, .478), (-.645, .482), (-.665, .492), (-.645, .506), (-.5, .51)], .225, .289, 'dark', .003); loft([[(.257 + r * math.cos(2 * math.pi * i / 8), y, -.545 + r * math.sin(2 * math.pi * i / 8)) for i in range(8)] for y, r in ((.55, .022), (.6, .022), (.605, .038), (.635, .038), (.64, .025))], 'steel')
    hammer = list(made)
    def join(objs, name):
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); o = bpy.context.object; o.name = o.data.name = name; md = o.modifiers.new('t', 'TRIANGULATE'); bpy.ops.object.modifier_apply(modifier='t'); return o
    zcheck(body + hammer, gap=.02); P = [join(body, 'BlunderbussBody'), join(hammer, 'BlunderbussHammer')]
    for o in P: print(o.name, len(o.data.polygons), 'tris')
    print('TOTAL', sum(len(o.data.polygons) for o in P), 'tris')
    # ---------- UV bersama + panggang
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in P]; bpy.context.view_layer.objects.active = P[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=.004, area_weight=.3); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, margin=.004); bpy.ops.object.mode_set(mode='OBJECT')
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.cycles.device = 'CPU'; sc.render.bake.margin = 6; S = 1024; img = {}
    def bake(kind):
        im = bpy.data.images.new(f'Blunderbuss_{kind}', S, S, alpha=False); im.colorspace_settings.name = 'sRGB' if kind == 'Color' else 'Non-Color'; img[kind] = im
        for m in SRC.values():
            t = m['nt'].nodes.get('T') or m['nt'].nodes.new('ShaderNodeTexImage'); t.name = 'T'; t.image = im; m['nt'].nodes.active = t; L = m['nt'].links
            if kind == 'Normal': L.new(m['bs'].outputs[0], m['out'].inputs[0]); continue
            for l in list(m['em'].inputs[0].links): L.remove(l)
            if kind == 'Metallic': m['em'].inputs[0].default_value = (*[m['metal']] * 3, 1)
            else: L.new(m['color' if kind == 'Color' else 'rough'], m['em'].inputs[0])
            L.new(m['em'].outputs[0], m['out'].inputs[0])
        bpy.ops.object.bake(type='NORMAL' if kind == 'Normal' else 'EMIT'); im.filepath_raw = f'{TEX}/Blunderbuss_{kind}.png'; im.file_format = 'PNG'; im.save(); im.pack()
    TEX = f'{MODELS}/textures_blunderbuss'; os.makedirs(TEX, exist_ok=True)
    for k in ('Color', 'Normal', 'Roughness', 'Metallic'): bake(k)
    F = bpy.data.materials.new('Blunderbuss'); F.use_nodes = True; nt = F.node_tree; b = nt.nodes['Principled BSDF']
    def tx(k): t = nt.nodes.new('ShaderNodeTexImage'); t.image = img[k]; return t.outputs[0]
    nt.links.new(tx('Color'), b.inputs['Base Color']); nt.links.new(tx('Roughness'), b.inputs['Roughness']); nt.links.new(tx('Metallic'), b.inputs['Metallic']); nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tx('Normal'), nm.inputs['Color']); nt.links.new(nm.outputs[0], b.inputs['Normal'])
    for o in P: o.data.materials.clear(); o.data.materials.append(F); [setattr(p, 'material_index', 0) for p in o.data.polygons]
    info = {}
    for o in P:
        c = [(v.co.x, v.co.z, -v.co.y) for v in o.data.vertices]; lo, hi = [[f(p[i] for p in c) for i in range(3)] for f in (min, max)]; info[o.name] = dict(size=[round(h - l, 4) for l, h in zip(lo, hi)], center=[round((h + l) / 2, 4) for l, h in zip(lo, hi)], tris=len(o.data.polygons))
    json.dump(info, open(f'{TMP}/info.json', 'w')); print(info)
    for m in list(bpy.data.materials):
        if m is not F: bpy.data.materials.remove(m)
    bpy.ops.export_scene.gltf(filepath=f'{MODELS}/Blunderbuss.glb', export_format='GLB', export_apply=True, export_tangents=False); bpy.ops.wm.save_as_mainfile(filepath=f'{MODELS}/Blunderbuss.blend')
    # ---------- gambar cek + ikon
    sc.render.film_transparent = True; sc.cycles.samples = 48; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'Standard'; W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; bg = W.node_tree.nodes['Background']; bg.inputs[0].default_value = (.62, .74, .9, 1); bg.inputs[1].default_value = .9
    for e, r, col in ((3.6, (.7, .35, .5), (1, .94, .84)), (1.6, (1.1, -.4, 2.9), (.8, .88, 1))): l = bpy.data.lights.new('s', 'SUN'); l.energy = e; l.color = col; l.angle = .15; q = bpy.data.objects.new('s', l); q.rotation_euler = r; sc.collection.objects.link(q)
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam
    def shot(n, pos, tgt, size, ortho=None, lens=50, roll=0):
        a, t = B(pos), B(tgt); cam.location = a; cam.rotation_euler = ((t - a).to_track_quat('-Z', 'Y').to_matrix() @ Matrix.Rotation(roll, 3, 'Z')).to_euler(); cam.data.type = 'ORTHO' if ortho else 'PERSP'
        if ortho: cam.data.ortho_scale = ortho
        cam.data.lens = lens; sc.render.resolution_x, sc.render.resolution_y = size; sc.render.filepath = f'{TMP}/{n}.png'; bpy.ops.render.render(write_still=True)
    shot('right', (20, 0, -1.25), (0, 0, -1.25), (1800, 520), 5.3); shot('left', (-20, 0, -1.25), (0, 0, -1.25), (1800, 520), 5.3); shot('lock', (2.6, 1.5, -1.7), (.1, .15, -.55), (900, 640), None, 62); shot('hero', (3.4, 1.9, -6.2), (0, .05, -1.5), (900, 640), None, 58)
    shot('icon', (12, 5, -7.5), (0, .02, -1.25), (512, 512), 4.55, roll=math.radians(-38)); skin = {}
    if not os.path.exists(f'{TMP}/poses.json'): return
    d = json.load(open(f'{TMP}/poses.json'))
    def cm(n, c): m = bpy.data.materials.new(n); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (*c, 1); return m
    col = dict(Head=cm('a', (.62, .42, .29)), Hand=cm('b', (.62, .42, .29)), Foot=cm('c', (.07, .05, .04)), LowerLeg=cm('d', (.07, .05, .04)), UpperLeg=cm('e', (.12, .15, .22)), LowerTorso=cm('f', (.3, .05, .05)), UpperTorso=cm('g', (.62, .58, .48)), Arm=cm('h', (.62, .58, .48))); C = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    for n, s in d['size'].items():
        bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = n; o.data.transform(Matrix.Diagonal((s[0], s[2], s[1], 1))); k = o.modifiers.new('b', 'BEVEL'); k.width = .1; k.segments = 3; bpy.ops.object.shade_smooth(); o.data.materials.append(next(v for q, v in col.items() if q in n))
    CI = C.inverted(); fm = lambda M: C @ Matrix((*M, (0, 0, 0, 1))) @ CI
    for f, fr in d['frames'].items():
        for n, M in fr['W'].items(): bpy.data.objects[n].matrix_world = fm(M)
        for o in P: o.matrix_world = fm(fr['gun'])
        shot('p_' + f, (16, 6, -13), (0, 2.75, -.9), (760, 700), 7.4); shot('b_' + f, (.7, 8.6, 11.5), (.7, 2.6, -1.5), (1120, 630), None, 34)

def sheet(tmp):
    from PIL import Image, ImageDraw, ImageFont
    S = Image.new('RGB', (1800, 2400), (206, 211, 214)); y = 20
    for n in ('right', 'left'): im = Image.open(f'{tmp}/{n}.png'); S.paste(im, (0, y), im); y += 470
    for i, n in enumerate(('lock', 'hero')): im = Image.open(f'{tmp}/{n}.png'); S.paste(im, (i * 900, y), im)
    y += 640
    for i, n in enumerate(('p_Idle', 'b_Aim')):
        p = f'{tmp}/{n}.png'
        if os.path.exists(p): im = Image.open(p); im = im.resize((round(im.width * 1.0), im.height)); S.paste(im, (i * 680, y), im)
    p = f'{tmp}/p_Aim.png'; ic = Image.open(f'{tmp}/icon.png').convert('RGBA'); bb = ic.getbbox(); ic = ic.crop(bb); k = 244 / max(ic.size); ic = ic.resize((round(ic.width * k), round(ic.height * k)), Image.LANCZOS); I = Image.new('RGBA', (256, 256)); I.paste(ic, ((256 - ic.width) // 2, (256 - ic.height) // 2)); os.makedirs(f'{MODELS}/../ui/tools', exist_ok=True); I.save(f'{MODELS}/../ui/tools/Blunderbuss.png')
    S.paste(I, (1530, y + 330), I); os.makedirs(f'{MODELS}/previews', exist_ok=True); S.crop((0, 0, 1800, y + 710)).save(f'{MODELS}/previews/Blunderbuss.png')
if __name__ == '__main__':
    if '--background' in sys.argv: in_blender()
    else:
        with tempfile.TemporaryDirectory() as tmp:
            try: sys.path.insert(0, f'{HERE}/../../animations/source'); import blunderbuss_moves as mv; mv.dump(tmp, ('Idle', 'Aim'))
            except Exception as e: print('tanpa karakter:', e)
            r = subprocess.run([BLENDER, '--background', '--python-exit-code', '1', '--python', __file__, '--', tmp], capture_output=True, text=True); print('\n'.join(l for l in r.stdout.splitlines() if any(k in l for k in ('ZFIGHT', 'jarak', 'tris', 'Error', 'GAGAL'))))
            if r.returncode: sys.exit(r.stdout[-1500:] + r.stderr[-3000:])
            sheet(tmp)
            if os.path.exists(f'{tmp}/info.json'): print(open(f'{tmp}/info.json').read())
