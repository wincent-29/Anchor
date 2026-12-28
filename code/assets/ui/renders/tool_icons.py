# Ikon tool dari model 3D (latar transparan). Satu tool per proses supaya bisa dijalankan bersamaan:
#   blender --background --python renders/tool_icons.py -- BoardingAxe
# Tool yang belum punya .glb (Cutlass, Shovel, Flintlock) dibentuk di sini; ganti dengan .glb-nya bila modelnya sudah ada.
import bpy, bmesh, math, os, sys
from mathutils import Matrix, Vector

UI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS = os.path.join(os.path.dirname(UI), 'models')
NAME = sys.argv[-1]
# sumbu pandang, putaran, bagian (sepanjang tool) yang mengisi bingkai, ruang kosong
VIEW = {
    'Blunderbuss': ('X', 14, (-1.25, 3.75), 1.16), 'BoardingAxe': ('X', 16, (1.0, 4.14), 1.14),
    'BoardingPike': ('Z', 18, (4.3, 8.05), 1.1), 'CaptainsGreatsword': ('X', 16, (-2.2, 3.2), 1.12),
    'DualDagger': ('X', 16, (-1.22, 3.32), 1.16), 'Cutlass': ('X', 14, (-9, 9), 1.16),
    'Shovel': ('X', 20, (-9, 9), 1.16), 'Flintlock': ('X', 12, (-9, 9), 1.16),
}
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


# ---------- Bentuk sederhana: Y = panjang, Z = lebar, X = tebal ----------
def material(color, metal, rough, grain=False):
    m = bpy.data.materials.new('M'); m.use_nodes = True
    t = m.node_tree; p = t.nodes['Principled BSDF']
    p.inputs['Metallic'].default_value = metal; p.inputs['Roughness'].default_value = rough
    c = t.nodes.new('ShaderNodeTexCoord'); g = t.nodes.new('ShaderNodeMapping')
    g.inputs['Scale'].default_value = (14, 1.2, 14) if grain else (4, 4, 4)
    n = t.nodes.new('ShaderNodeTexNoise'); r = t.nodes.new('ShaderNodeValToRGB')
    for e, k in zip(r.color_ramp.elements, (.62, 1.25) if grain else (.82, 1.12)):
        e.color = tuple(min(1, (int(color[i:i + 2], 16) / 255) ** 2.2 * k) for i in (0, 2, 4)) + (1,)
    t.links.new(c.outputs['Object'], g.inputs[0]); t.links.new(g.outputs[0], n.inputs[0])
    t.links.new(n.outputs[0], r.inputs[0]); t.links.new(r.outputs[0], p.inputs['Base Color'])
    return m


def finish(bm, m, bevel=0., smooth=True):
    me = bpy.data.meshes.new('P'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me)
    for f in me.polygons: f.use_smooth = smooth
    o = bpy.data.objects.new('P', me); sc.collection.objects.link(o); me.materials.append(m)
    if bevel:
        b = o.modifiers.new('B', 'BEVEL'); b.width = bevel; b.segments = 3; b.limit_method = 'ANGLE'
        o.modifiers.new('N', 'WEIGHTED_NORMAL')
    return o


def plate(poly, t, m, bevel=.02):
    bm = bmesh.new()
    a, b = [[bm.verts.new((s * t / 2, y, z)) for y, z in poly] for s in (-1, 1)]
    bm.faces.new(a); bm.faces.new(b[::-1])
    for i in range(len(poly)): bm.faces.new((a[i], a[i - 1], b[i - 1], b[i]))
    return finish(bm, m, bevel, False)


def blade(rows, m):
    """rows: (punggung, garis tengah, mata, tebal): penampang belah ketupat, jadi mata pedangnya terlihat."""
    bm = bmesh.new(); prev = None
    for back, mid, edge, t in rows:
        r = [bm.verts.new(v) for v in ((0, *back), (t / 2, *mid), (0, *edge), (-t / 2, *mid))]
        if prev:
            for i in range(4): bm.faces.new((prev[i], prev[i - 1], r[i - 1], r[i]))
        prev = r
    bmesh.ops.holes_fill(bm, edges=bm.edges); return finish(bm, m, 0, False)


def tube(path, m, seg=14, flat=1.):
    """path: (y, z, jari-jari)."""
    bm = bmesh.new(); prev = None
    for i, (y, z, r) in enumerate(path):
        a, b = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
        t = Vector((b[0] - a[0], b[1] - a[1])); t = t.normalized() if t.length > 1e-6 else Vector((1, 0))
        loop = [bm.verts.new((r * flat * math.cos(q), y - t.y * r * math.sin(q), z + t.x * r * math.sin(q)))
                for q in (2 * math.pi * k / seg for k in range(seg))]
        if prev:
            for k in range(seg): bm.faces.new((prev[k - 1], prev[k], loop[k], loop[k - 1]))
        prev = loop
    bmesh.ops.holes_fill(bm, edges=bm.edges); return finish(bm, m)


def curve(p, n=24):
    out = []
    for i in range(n + 1):
        t = i / n; k = (1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3
        out.append(tuple(sum(k[j] * p[j][q] for j in range(4)) for q in range(2)))
    return out


def wraps(a, b, r, n, m):
    for i in range(n): y = a + (b - a) * i / (n - 1); tube([(y - .045, 0, r * .8), (y - .02, 0, r), (y + .02, 0, r), (y + .045, 0, r * .8)], m)


def build():
    steel, dark = material('6d747c', .35, .42), material('4c5157', .6, .42)
    brass, oak = material('b88a3c', .7, .36), material('7c4f2f', 0, .6, True)
    leather = material('5b3326', 0, .7)
    if NAME == 'Cutlass':
        back = curve([(.15, .2), (1.6, .12), (3.0, .32), (4.15, 1.05)])
        edge = curve([(.15, -.24), (1.7, -.42), (3.35, -.3), (4.15, 1.05)])
        blade([(b, (b[0] * .62 + e[0] * .38, b[1] * .62 + e[1] * .38), e, .15 * (1 - (i / 24) ** 3 * .9))
               for i, (b, e) in enumerate(zip(back, edge))], steel)
        tube([(-1.0, 0, .13), (-.5, 0, .155), (.05, 0, .13)], leather); wraps(-.88, -.08, .165, 7, material('8a5a3c', 0, .6))
        tube([(-1.22, 0, .05), (-1.18, 0, .16), (-1.06, 0, .19), (-.96, 0, .1)], brass)
        tube([(.02, z, .07) for z in (-.42, 0, .36)] + [(.1, .5, .1), (.14, .58, .03)], brass)
        plate([(.0, -.5), (.16, -.44), (.16, .3), (.0, .34)], .5, brass, .05)
        tube([(y, z, .062) for y, z in curve([(.04, -.44), (-.35, -.82), (-1.1, -.62), (-1.1, -.12)])], brass, 12, 2.2)
    elif NAME == 'Shovel':
        tube([(-.1, 0, .09), (1.5, 0, .1), (3.0, 0, .1)], oak)
        tube([(-.35, 0, .02), (-.3, 0, .13), (.35, 0, .125), (.5, 0, .105)], dark)
        blade_poly = [(-.2, -.16), (-.28, -.58), (-1.25, -.6), (-1.7, -.36), (-1.95, 0), (-1.7, .36), (-1.25, .6), (-.28, .58), (-.2, .16)]
        plate(blade_poly, .07, steel, .03)
        plate([(-.1, -.1), (-1.25, -.03), (-1.25, .03), (-.1, .1)], .17, steel, .05)
        for s in (-1, 1):
            plate([(-.24, s * .14), (-.24, s * .6), (-.32, s * .6), (-.32, s * .14)], .2, dark, .03)
            tube([(y, s * z, .06) for y, z in curve([(2.85, .02), (3.1, .1), (3.15, .36), (3.5, .36)])], dark)
        tube([(3.5, z, r) for z, r in ((-.47, .04), (-.44, .1), (0, .115), (.44, .1), (.47, .04))], oak)
    else:
        tube([(.05, .2, .17), (.5, .2, .165), (1.6, .21, .125), (2.55, .22, .11), (2.62, .22, .15), (2.78, .22, .16)], dark)
        for y, r in ((.95, .165), (1.75, .14)): tube([(y - .06, .2, r), (y + .06, .2, r)], brass)
        top = curve([(2.15, .12), (1.2, .12), (.5, .2), (-.05, .16)], 12) + curve([(-.05, .16), (-.45, .1), (-.75, -.35), (-.95, -.95)], 12)
        low = curve([(-.62, -1.1), (-.45, -.55), (-.2, -.22), (.2, -.16)], 12) + curve([(.2, -.16), (.9, -.12), (1.6, -.08), (2.15, .02)], 12)
        plate(top + low, .27, oak, .07)
        tube([(-1.02, -1.16, .05), (-.97, -1.12, .2), (-.86, -1.02, .24), (-.74, -.92, .2)], brass)
        plate([(-.12, .2), (.75, .2), (.75, -.02), (.3, -.07), (-.12, .0)], .33, steel, .03)
        tube([(y, z, .045) for y, z in curve([(.62, -.1), (.55, -.55), (.0, -.6), (-.12, -.2)])], brass, 10, 1.8)
        tube([(y, z, .04) for y, z in curve([(.28, -.1), (.2, -.25), (.24, -.36), (.32, -.42)])], dark)
        for o in (tube([(y, z, r) for (y, z), r in zip(curve([(.02, .05), (-.2, .3), (-.2, .62), (.12, .6)], 8), (.09, .09, .085, .08, .075, .07, .075, .09, .1))], dark),
                  plate([(.42, .2), (.62, .2), (.5, .56), (.42, .56)], .16, dark, .03)): o.location.x = .16


if os.path.exists(f'{MODELS}/{NAME}.glb'): bpy.ops.import_scene.gltf(filepath=f'{MODELS}/{NAME}.glb')
else: build()
bpy.context.view_layer.update()
axis, roll, (start, stop), space = VIEW[NAME]
B = Matrix(((0, 1, 0), (0, 0, 1), (1, 0, 0)) if axis == 'X' else ((0, 1, 0), (-1, 0, 0), (0, 0, 1))).to_4x4()
B = Matrix.Rotation(math.radians(roll), 4, 'X') @ B
parts = [(o, B @ o.matrix_world) for o in bpy.data.objects if o.type == 'MESH']
for o, _ in parts: o.parent = None
twins = []
if NAME == 'DualDagger':
    for o, m in parts:
        d = o.copy(); sc.collection.objects.link(d); twins.append((d, m))
mid = (max(start, -2) + min(stop, 3)) / 2 if start < -8 else (start + stop) / 2
R = Matrix.Rotation(math.radians(45), 4, 'Z') @ Matrix.Translation((-mid, 0, .25))
for o, m in parts: o.matrix_world = R @ m
R = Matrix.Rotation(math.pi, 4, 'Y') @ Matrix.Rotation(math.radians(45), 4, 'Z') @ Matrix.Translation((-mid, 0, .25))
for o, m in twins: o.matrix_world = R @ m

w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes['Background'].inputs; bg[0].default_value = (.75, .8, .9, 1); bg[1].default_value = 1.1
for loc, energy, size, color in (((-6, 7, 8), 2300, 4, (1, .93, .82)), ((7, -3, 5), 700, 5, (.7, .82, 1)), ((3, 6, -5), 1500, 3, (1, .9, .75))):
    l = bpy.data.lights.new('L', 'AREA'); l.energy, l.size, l.color = energy, size, color
    o = bpy.data.objects.new('L', l); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
bpy.context.view_layer.update()
P = [o.matrix_world @ v.co for o, m in parts + twins for v in o.data.vertices if start - .01 <= (m @ v.co).x <= stop + .01]
x0, x1, y0, y1 = min(p.x for p in P), max(p.x for p in P), min(p.y for p in P), max(p.y for p in P)
cam = bpy.data.objects.new('C', bpy.data.cameras.new('C')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.location = ((x0 + x1) / 2, (y0 + y1) / 2, 30); cam.data.ortho_scale = max(x1 - x0, y1 - y0) * space
r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = 40; sc.cycles.use_denoising = True
r.film_transparent = True; r.resolution_x = r.resolution_y = 512; sc.view_settings.view_transform = 'Standard'
r.filepath = f'{UI}/tool_icons/{NAME}.png'; bpy.ops.render.render(write_still=True)
