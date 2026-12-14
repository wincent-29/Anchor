# Kit sketsa umum untuk SEMUA konten (kapal, pulau, musuh, tool): blok kasar berskala -> gambar garis Freestyle.
# Alur: vault/Architecture/Content_Workflow.md. Contoh pemakaian: starter_ship_sketch.py
#   blender --background --python <konten>_sketch.py -- <folder render> [nama tampak ...]
# Koordinat Roblox: x kanan+, y atas, z; depan = -z. 1 unit = 1 stud.
import bpy, bmesh, math, sys
from mathutils import Vector as V
OUT = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
B = lambda p: V((p[0], -p[2], p[1]))
COL = dict(hull=(.36, .19, .09), deck=(.60, .39, .21), trim=(.17, .085, .04), sail=(1, .98, .93), iron=(.16, .17, .19), rope=(.62, .50, .32),
           slot=(.85, .12, .03), brass=(.72, .52, .2), man=(.55, .66, .74), rock=(.50, .40, .26), grass=(.10, .24, .05), sand=(.75, .60, .36),
           bone=(.80, .75, .62), cloth=(.30, .05, .04), water=(.20, .48, .62))   # tambah warna bahan baru di sini
MATS = {}
def mat(n):
    if n in MATS: return MATS[n]
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    d = nt.nodes.new('ShaderNodeBsdfDiffuse'); s = nt.nodes.new('ShaderNodeShaderToRGB'); r = nt.nodes.new('ShaderNodeValToRGB')
    e = nt.nodes.new('ShaderNodeEmission'); o = nt.nodes.new('ShaderNodeOutputMaterial')
    c = COL[n]; r.color_ramp.interpolation = 'CONSTANT'
    r.color_ramp.elements[0].color = (*[q * (.78 if n == 'sail' else .6) for q in c], 1); r.color_ramp.elements[1].color = (*c, 1); r.color_ramp.elements[1].position = .22
    k = nt.links.new; k(d.outputs[0], s.inputs[0]); k(s.outputs[0], r.inputs[0]); k(r.outputs[0], e.inputs[0]); k(e.outputs[0], o.inputs[0])
    MATS[n] = m; return m
def mark(o):   # garis sambungan papan lambung (searah kapal)
    a = o.data.attributes.new('freestyle_edge', 'BOOLEAN', 'EDGE')
    for e in o.data.edges:
        p, q = [o.data.vertices[i].co for i in e.vertices]; a.data[e.index].value = abs(p.y - q.y) > .4
GROUP = None; GROUPS = {}
def grp(n):
    global GROUP
    GROUP = bpy.data.collections.new(n); sc.collection.children.link(GROUP); GROUPS[n] = GROUP
def mesh(vs, fs, m, smooth=False, solid=0):
    me = bpy.data.meshes.new('m'); me.from_pydata([B(v) for v in vs], [], fs)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    me.materials.append(mat(m)); o = bpy.data.objects.new('o', me); GROUP.objects.link(o)
    for p in me.polygons: p.use_smooth = smooth
    if solid:
        q = o.modifiers.new('s', 'SOLIDIFY'); q.thickness = solid; q.offset = 0
    return o
def beam(p, q, w, h, m, up=(0, 1, 0)):
    p, q = V(p), V(q); a = (q - p).normalized(); u = V(up)
    if abs(a.dot(u)) > .95: u = V((1, 0, 0))
    s = a.cross(u).normalized(); u = s.cross(a); vs = []
    for e in (p, q):
        for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)): vs.append(e + s * i * w / 2 + u * j * h / 2)
    mesh(vs, [(0, 1, 2, 3), (4, 5, 6, 7)] + [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)], m)
def lathe(p, q, prof, m, n=12):   # prof = [(jarak, jari-jari)]
    p, q = V(p), V(q); a = (q - p).normalized(); u = V((0, 1, 0)) if abs(a.y) < .9 else V((1, 0, 0))
    s = a.cross(u).normalized(); u = s.cross(a); vs = []; fs = []
    for d, r in prof:
        for i in range(n):
            t = 2 * math.pi * i / n; vs.append(p + a * d + (s * math.cos(t) + u * math.sin(t)) * r)
    for k in range(len(prof) - 1):
        for i in range(n): j = (i + 1) % n; fs.append((k * n + i, k * n + j, k * n + n + j, k * n + n + i))
    fs += [tuple(range(n)), tuple(range((len(prof) - 1) * n, len(prof) * n))]
    mesh(vs, fs, m, False)
def cyl(p, q, r, m, n=10, r2=None): L = (V(q) - V(p)).length; lathe(p, q, [(0, r), (L, r if r2 is None else r2)], m, n)
def ring(c, ax, r):   # penanda slot
    c = V(c); n = 20; a = {'y': (V((1, 0, 0)), V((0, 0, 1))), 'z': (V((1, 0, 0)), V((0, 1, 0)))}[ax]
    for i in range(0, n, 2):
        p, q = [c + (a[0] * math.cos(2 * math.pi * k / n) + a[1] * math.sin(2 * math.pi * k / n)) * r for k in (i, i + 1)]; beam(p, q, .3, .12, 'slot')
def man(x, z, y=0):   # karakter 5 stud sebagai skala
    for d in (-.5, .5): beam((x + d, y, z), (x + d, y + 2, z), .95, .95, 'man')
    beam((x, y + 2, z), (x, y + 4, z), 2, 1, 'man'); beam((x, y + 4.05, z), (x, y + 5.1, z), 1.1, 1.1, 'man')
    for d in (-1.5, 1.5): beam((x + d, y + 2, z), (x + d, y + 4, z), .95, .95, 'man')

# ---------- kamera & render
XY = {}; PTS = {}   # PTS = titik 3D yang bisa diberi label di lembar (sketch_sheet.py)
from bpy_extras.object_utils import world_to_camera_view as wc
import json
def studio(points):
    global cam
    PTS.update(points)
    sc.render.engine = 'BLENDER_EEVEE'; sc.view_settings.view_transform = 'Standard'; sc.render.film_transparent = True
    sc.render.use_freestyle = True; sc.render.line_thickness_mode = 'ABSOLUTE'
    ls = sc.view_layers[0].freestyle_settings; ls.crease_angle = math.radians(140)
    L = ls.linesets[0] if len(ls.linesets) else ls.linesets.new('l')
    L.select_edge_mark = True; L.select_silhouette = L.select_border = L.select_crease = True
    if L.linestyle is None: L.linestyle = bpy.data.linestyles.new('ink')
    L.linestyle.color = (.07, .05, .04); L.linestyle.thickness = 2.2
    W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True
    sl = bpy.data.lights.new('s', 'SUN'); sl.energy = 3; so = bpy.data.objects.new('s', sl); so.rotation_euler = (-.75, .55, 0); sc.collection.objects.link(so)
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_end = 2000
def rec(name):
    bpy.context.view_layer.update(); XY[name] = {k: [round(q, 4) for q in wc(sc, cam, B(v))[:2]] for k, v in PTS.items()}; json.dump(XY, open(f'{OUT}/xy.json', 'w'))
def show(groups):
    for g in GROUPS: GROUPS[g].hide_render = g not in groups
def shot(name, groups, pos, tgt, size, ortho=None, lens=50):
    show(groups); P, Q = B(pos), B(tgt); cam.location = P; cam.rotation_euler = (Q - P).to_track_quat('-Z', 'Y').to_euler()
    cam.data.type = 'ORTHO' if ortho else 'PERSP'
    if ortho: cam.data.ortho_scale = ortho
    cam.data.lens = lens; sc.render.resolution_x, sc.render.resolution_y = size; sc.render.filepath = f'{OUT}/{name}.png'; rec(name); bpy.ops.render.render(write_still=True)
def top(name, groups, z, scale, size):   # denah tegak lurus, depan (-z) ke kiri
    show(groups); cam.location = B((0, 200, z)); cam.rotation_euler = (0, 0, -math.pi / 2); cam.data.type = 'ORTHO'; cam.data.ortho_scale = scale
    sc.render.resolution_x, sc.render.resolution_y = size; sc.render.filepath = f'{OUT}/{name}.png'; rec(name); bpy.ops.render.render(write_still=True)
def run(views):
    only = sys.argv[sys.argv.index('--') + 2:]
    for n, a in views.items():
        if not only or n in only: shot(n, *a)
