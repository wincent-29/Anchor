# Alat bersama model senjata api (dipakai flintlock.py; disalin dari blunderbuss.py, yang ikut memakainya saat dibuat ulang).
# Hanya di dalam Blender. SUMBU = ruang Handle Roblox (x kanan, y atas, -z = moncong), 1 unit = 1 stud; Blender = (x, -z, y).
import json, math, os
import bpy, bmesh
from mathutils import Vector as V, Matrix
MODELS = os.path.normpath(f'{os.path.dirname(os.path.abspath(__file__))}/..'); B = lambda p: V((p[0], -p[2], p[1]))
def scene(): bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.unit_settings.scale_length = 1; return s
sc = scene()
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
def turned(prof, m, n=24, y=0, oct_to=None, caps=(True, True), x=0, **k):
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

def join(objs, name):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); o = bpy.context.object; o.name = o.data.name = name; md = o.modifiers.new('t', 'TRIANGULATE'); bpy.ops.object.modifier_apply(modifier='t'); return o

def finish(P, name):   # satu atlas untuk semua mesh -> textures_tools/<name>_*.png, lalu .glb + .blend
    # ---------- UV bersama + panggang
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in P]; bpy.context.view_layer.objects.active = P[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=.004, area_weight=.3); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, margin=.004); bpy.ops.object.mode_set(mode='OBJECT')
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.cycles.device = 'CPU'; sc.render.bake.margin = 6; S = 1024; img = {}
    def bake(kind):
        im = bpy.data.images.new(f'{name}_{kind}', S, S, alpha=False); im.colorspace_settings.name = 'sRGB' if kind == 'Color' else 'Non-Color'; img[kind] = im
        for m in SRC.values():
            t = m['nt'].nodes.get('T') or m['nt'].nodes.new('ShaderNodeTexImage'); t.name = 'T'; t.image = im; m['nt'].nodes.active = t; L = m['nt'].links
            if kind == 'Normal': L.new(m['bs'].outputs[0], m['out'].inputs[0]); continue
            for l in list(m['em'].inputs[0].links): L.remove(l)
            if kind == 'Metallic': m['em'].inputs[0].default_value = (*[m['metal']] * 3, 1)
            else: L.new(m['color' if kind == 'Color' else 'rough'], m['em'].inputs[0])
            L.new(m['em'].outputs[0], m['out'].inputs[0])
        bpy.ops.object.bake(type='NORMAL' if kind == 'Normal' else 'EMIT'); im.filepath_raw = f'{TEX}/{name}_{kind}.png'; im.file_format = 'PNG'; im.save(); im.pack()
    TEX = f'{MODELS}/textures_tools'; os.makedirs(TEX, exist_ok=True)
    for k in ('Color', 'Normal', 'Roughness', 'Metallic'): bake(k)
    F = bpy.data.materials.new(name); F.use_nodes = True; nt = F.node_tree; b = nt.nodes['Principled BSDF']
    def tx(k): t = nt.nodes.new('ShaderNodeTexImage'); t.image = img[k]; return t.outputs[0]
    nt.links.new(tx('Color'), b.inputs['Base Color']); nt.links.new(tx('Roughness'), b.inputs['Roughness']); nt.links.new(tx('Metallic'), b.inputs['Metallic']); nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tx('Normal'), nm.inputs['Color']); nt.links.new(nm.outputs[0], b.inputs['Normal'])
    for o in P: o.data.materials.clear(); o.data.materials.append(F); [setattr(p, 'material_index', 0) for p in o.data.polygons]
    info = {}
    for o in P:
        c = [(v.co.x, v.co.z, -v.co.y) for v in o.data.vertices]; lo, hi = [[f(p[i] for p in c) for i in range(3)] for f in (min, max)]; info[o.name] = dict(size=[round(h - l, 4) for l, h in zip(lo, hi)], center=[round((h + l) / 2, 4) for l, h in zip(lo, hi)], tris=len(o.data.polygons))
    print('MESH', json.dumps(info))
    for m in list(bpy.data.materials):
        if m is not F: bpy.data.materials.remove(m)
    bpy.ops.export_scene.gltf(filepath=f'{MODELS}/{name}.glb', export_format='GLB', export_apply=True, export_tangents=False); bpy.ops.wm.save_as_mainfile(filepath=f'{MODELS}/{name}.blend'); return info
