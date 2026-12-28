# Render ikon HUD Main Game dari geometri prosedural (gaya sama dengan render_icons.py):
#   blender --background --factory-startup --python render_hud_icons.py -- <folder output> [ShipWheel Cutlass ...]
# Ikon datar dirancang di bidang XY dengan Z ke arah penonton, lalu didirikan oleh FRONT.
import bpy, bmesh, math, sys, os, random
from contextlib import contextmanager
from mathutils import Vector, Matrix

ARGS = sys.argv[sys.argv.index('--') + 1:]
OUT = os.path.abspath(ARGS[0]); os.makedirs(OUT, exist_ok=True)
rad, pi = math.radians, math.pi
HONEY, WOOD, DARK, GOLD = '#B87A3D', '#8B5A30', '#5E3A20', '#D8A23C'
RED, PARCH, IRON, STEEL = '#A32626', '#F5E5C2', '#55555A', '#AEB4BA'
LEAD, INK, SAND, CLOTH = '#85878E', '#2A1A10', '#DDBB82', '#F7EEDC'

for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc = bpy.context.scene
objs, stack, mats = [], [Matrix.Identity(4)], {}


# ---------- Material ----------
def hexlin(h, k=1.0):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(min(1, (x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) * k) for x in c) + (1,)


def mat(col, grain=None, rough=.75):
    """grain: sumbu serat kayu 'x'/'y'/'z'; None = bercak kuas lembut."""
    key = (col, grain, rough)
    if key in mats: return mats[key]
    m = bpy.data.materials.new('M'); m.use_nodes = True; nt = m.node_tree
    p = nt.nodes['Principled BSDF']; p.inputs['Roughness'].default_value = rough
    p.inputs['Specular IOR Level'].default_value = .5 if rough < .6 else .15
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    no = nt.nodes.new('ShaderNodeTexNoise'); cr = nt.nodes.new('ShaderNodeValToRGB')
    s = {None: (2, 2, 2), 'x': (.8, 11, 11), 'y': (11, .8, 11), 'z': (11, 11, .8)}[grain]
    mp.inputs['Scale'].default_value = s; no.inputs['Scale'].default_value = 1.3; no.inputs['Detail'].default_value = 2
    a, b = (.72, 1.18) if grain else (.86, 1.1)
    cr.color_ramp.elements[0].position = .3; cr.color_ramp.elements[1].position = .7
    cr.color_ramp.elements[0].color = hexlin(col, a); cr.color_ramp.elements[1].color = hexlin(col, b)
    L = nt.links.new
    L(tc.outputs['Object'], mp.inputs[0]); L(mp.outputs[0], no.inputs['Vector']); L(no.outputs[0], cr.inputs[0]); L(cr.outputs[0], p.inputs['Base Color'])
    mats[key] = m
    return m


def metal(col): return mat(col, None, .56)   # kusam: kilap plastik terbaca kartun (revisi user 2026-12-28)


ol = bpy.data.materials.new('Outline'); ol.use_nodes = True
nt = ol.node_tree; nt.nodes.clear(); em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (.045, .024, .011, 1)
nt.links.new(em.outputs[0], nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])
ol.use_backface_culling = True; ol.use_backface_culling_shadow = True


# ---------- Bentuk dasar ----------
@contextmanager
def at(*ms):
    m = stack[-1]
    for x in ms: m = m @ x
    stack.append(m); yield; stack.pop()


def T(x=0, y=0, z=0): return Matrix.Translation((x, y, z))
def R(deg, ax='Z'): return Matrix.Rotation(rad(deg), 4, ax)
def S(x, y=None, z=None): return Matrix.Diagonal((x, x if y is None else y, x if z is None else z, 1))


FRONT = R(90, 'X')


def add(verts, faces, m, bevel=0, line=True, smooth=40):
    """line=False: tanpa garis tepi (hiasan kecil di atas permukaan)."""
    me = bpy.data.meshes.new('m'); W = stack[-1]
    me.from_pydata([Vector(v) for v in verts], [], faces)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.set_sharp_from_angle(angle=rad(smooth))
    me.materials.append(m)
    o = bpy.data.objects.new('o', me); o.matrix_world = W; sc.collection.objects.link(o)
    if bevel:
        b = o.modifiers.new('B', 'BEVEL'); b.width = bevel; b.segments = 2; b.limit_method = 'ANGLE'; b.angle_limit = rad(35)
    o['line'] = line; objs.append(o)
    return o


def box(sx, sy, sz, m, bevel=.04, **k):
    v = [(x * sx / 2, y * sy / 2, z * sz / 2) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    return add(v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, bevel, **k)


def lathe(prof, m, seg=28, closed=False, **k):
    """prof [(r, z)] diputar pada Z; closed = penampang cincin tertutup."""
    v, f, n = [], [], len(prof)
    for i in range(seg):
        a = 2 * pi * i / seg
        v += [(r * math.cos(a), r * math.sin(a), z) for r, z in prof]
    for i in range(seg):
        j = (i + 1) % seg
        for q in range(n if closed else n - 1):
            w = (q + 1) % n; face = [i * n + q, j * n + q, j * n + w, i * n + w]
            if prof[q][0] < 1e-6: face = [i * n + q, j * n + w, i * n + w]; v[j * n + q] = v[i * n + q]
            elif prof[w][0] < 1e-6: face = [i * n + q, j * n + q, i * n + w]
            f.append(face)
    return add(v, f, m, **k)


def cyl(r, h, m, seg=28, b=.03, **k):
    return lathe([(0, 0), (r - b, 0), (r, b), (r, h - b), (r - b, h), (0, h)], m, seg, **k)


def ring(ro, ri, h, m, seg=40, b=.03, **k):
    return lathe([(ro - b, 0), (ro, b), (ro, h - b), (ro - b, h), (ri + b, h), (ri, h - b), (ri, b), (ri + b, 0)], m, seg, closed=True, **k)


def ball(r, m, seg=24, **k):
    n = seg // 2
    return lathe([(r * math.sin(pi * i / n), -r * math.cos(pi * i / n)) for i in range(n + 1)], m, seg, **k)


def plate(poly, h, m, bevel=.03, **k):
    n = len(poly); v = [(x, y, 0) for x, y in poly] + [(x, y, h) for x, y in poly]
    f = [list(range(n))[::-1], list(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    return add(v, f, m, bevel, **k)


def tube(path, radii, m, seg=10, loop=False, up=(0, 0, 1), **k):
    P = [Vector(p) for p in path]; n = len(P); v, f = [], []
    if not hasattr(radii, '__len__'): radii = [radii] * n
    for i, p in enumerate(P):
        t = (P[(i + 1) % n] - P[i - 1]) if loop or 0 < i < n - 1 else (P[1] - P[0] if i == 0 else P[-1] - P[-2])
        t.normalize(); s = t.cross(Vector(up)); s = s.normalized() if s.length > 1e-4 else Vector((1, 0, 0)); u = s.cross(t)
        v += [p + radii[i] * (math.cos(2 * pi * j / seg) * s + math.sin(2 * pi * j / seg) * u) for j in range(seg)]
    for i in range(n if loop else n - 1):
        for j in range(seg):
            a, b = i * seg, ((i + 1) % n) * seg; q = (j + 1) % seg
            f.append((a + j, a + q, b + q, b + j))
    if not loop: f += [list(range(seg)), list(range((n - 1) * seg, n * seg))]
    return add(v, f, m, **k)


def arc(r, a0, a1, n, cx=0, cy=0): return [(cx + r * math.cos(rad(a0 + (a1 - a0) * i / n)), cy + r * math.sin(rad(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
def flat(pts, z=0): return [(x, y, z) for x, y in pts]


def bez(ps, n=12):
    out = []
    for i in range(n + 1):
        q = [Vector(p) for p in ps]; t = i / n
        while len(q) > 1: q = [a.lerp(b, t) for a, b in zip(q, q[1:])]
        out.append(tuple(q[0]))
    return out


# ---------- Ikon ----------
def ship_wheel():
    with at(FRONT):
        for i in range(8):
            with at(R(i * 45)):
                with at(T(.52, 0, .1)): box(.8, .17, .14, mat(WOOD, 'x'))
                with at(T(.9, 0, .2), R(90, 'Y')): lathe([(0, 0), (.085, 0), (.085, .2), (.15, .26), (.165, .42), (.14, .6), (.08, .68), (0, .69)], mat(DARK, 'z'), 14)
        with at(T(0, 0, .3)): ring(1.04, .7, .26, mat(HONEY), 48, .06)
        for i in range(8):
            with at(R(i * 45), T(.87, 0, .56)): cyl(.075, .05, metal(GOLD), 14, .02, line=False)
        with at(T(0, 0, .32)): cyl(.36, .2, mat(DARK), 28, .05)
        with at(T(0, 0, .53)): lathe([(0, 0), (.24, 0), (.24, .06), (.16, .15), (0, .18)], metal(GOLD), 24)


def ship_wheel_rim():
    with at(FRONT):
        for i in range(8):
            with at(R(i * 45)):
                with at(T(.93, 0, .0), R(90, 'Y')):
                    lathe([(0, 0), (.036, 0), (.036, .09), (.056, .11), (.066, .17), (.056, .245), (.03, .28), (0, .284)], mat(DARK, 'z'), 14)
        with at(T(0, 0, .12)): ring(1.0, .9, .1, mat(HONEY), 96, .022)
        for i in range(8):
            with at(R(i * 45), T(0, 0, .225)):     # sabuk kuningan mengikuti lengkung pelek
                a = arc(1.008, -3.6, 3.6, 6) + arc(.892, 3.6, -3.6, 6)
                plate(a, .03, metal(GOLD), .006)
                with at(T(.95, 0, .03)): cyl(.018, .015, mat(WOOD), 12, .005, line=False)
            for d in (15, 30):
                with at(R(i * 45 + d), T(.95, 0, .22)): cyl(.016, .015, metal(GOLD), 12, .005, line=False)


def cutlass(thick=1.0):
    """Datar: gagang di asal, bilah ke +X, melengkung ke +Y."""
    spine = bez([(0, .17, 0), (.8, .1, 0), (1.55, .16, 0), (2.25, .72, 0)], 12)
    edge = bez([(0, -.19, 0), (.9, -.4, 0), (2.2, -.52, 0), (2.25, .72, 0)], 14)
    w = thick
    plate([(x, y * w) for x, y, _ in spine] + [(x, y * w) for x, y, _ in edge[-2::-1]], .12, metal(STEEL), .035)
    # sisi tajam yang lebih terang
    inner = [(x, y + .13 * (1 - (i / 14) ** 5)) for i, (x, y, _) in enumerate(edge)]
    a = [(x, (y + .035) * w) for x, y, _ in edge[1:-1]] + [(x, y * w) for x, y in inner[-2:0:-1]]
    plate(a, .125, metal('#E6EAEC'), 0, line=False)
    with at(T(-.62, 0, .06), R(90, 'Y')): lathe([(0, 0), (.1, 0), (.14, .2), (.12, .4), (.14, .6), (0, .6)], mat(DARK), 14)
    for x in (-.45, -.3, -.15):
        with at(T(x, 0, .06), R(90, 'Y')): cyl(.15, .04, metal(GOLD), 14, .01, line=False)
    tube(flat([(x, y) for x, y, _ in bez([(0, -.3, 0), (-.08, -.68, 0), (-.68, -.62, 0), (-.72, -.02, 0)], 12)], .06), .068, metal(GOLD), 10)
    with at(T(-.02, -.02, .06), R(90, 'X'), T(0, 0, -.36)): lathe([(0, 0), (.09, .02), (.1, .1), (.075, .2), (.1, .36), (.075, .52), (.1, .62), (.09, .7), (0, .72)], metal(GOLD), 14)
    with at(T(-.74, 0, .06)): ball(.15, metal(GOLD), 16)


def icon_cutlass():
    with at(FRONT, R(36)): cutlass(1.25)


def shovel():
    with at(FRONT, R(45)):           # gagang ke kanan atas, daun ke kiri bawah
        with at(T(-.35, 0, .1), R(90, 'Y')): lathe([(0, 0), (.12, 0), (.12, 1.75), (0, 1.75)], mat(HONEY, 'z'), 14)
        with at(T(1.4, 0, .1)):      # pegangan D
            tube([(0, 0, 0), (.12, .22, 0), (.38, .3, 0)], .075, metal(IRON), 10)
            tube([(0, 0, 0), (.12, -.22, 0), (.38, -.3, 0)], .075, metal(IRON), 10)
            with at(T(.4, .38, 0), R(90, 'X')): lathe([(0, 0), (.1, .02), (.12, .1), (.12, .66), (.1, .74), (0, .76)], mat(WOOD, 'z'), 14)
        half = [(-.32, .16), (-.36, .44), (-.5, .5), (-1.0, .47), (-1.28, .3), (-1.5, .0)]
        plate(half + [(x, -y) for x, y in half[-2::-1]], .12, metal(STEEL), .04)
        with at(T(0, 0, .1)): plate([(-.3, .1), (-1.1, 0), (-.3, -.1)], .06, metal('#D5DADD'), .02, line=False)
        with at(T(-.62, 0, .12), R(90, 'Y')): lathe([(0, 0), (.08, .02), (.15, .25), (.15, .55), (0, .56)], metal(IRON), 14)


def flintlock():
    def curve(ps, n=10): return [(x, y) for x, y, _ in bez([(a, b, 0) for a, b in ps], n)]
    with at(FRONT, R(8)):
        grip = curve([(-.8, .16), (-1.2, .04), (-1.4, -.4), (-1.5, -.95)])
        back = curve([(-1.06, -1.02), (-.98, -.5), (-.75, -.26), (-.3, -.2)])
        with at(T(0, 0, -.16)): plate([(1.2, .06), (1.2, .24), (-.5, .24)] + grip + back + [(1.0, -.12)], .32, mat(HONEY, 'x'), .05)
        with at(T(-.6, .32, 0), R(90, 'Y')): lathe([(0, 0), (.19, 0), (.2, .1), (.16, 1.95), (.23, 2.03), (.23, 2.22), (.13, 2.24), (.12, 2.15), (0, 2.15)], metal('#6A6C75'), 22)
        for x in (.45, 1.0):
            with at(T(x, .3, 0), R(90, 'Y')): cyl(.235, .14, metal(GOLD), 22, .02)
        with at(T(-1.28, -1.02, 0), S(1.1, .75, 1)): ball(.29, metal(GOLD), 20)
        tube(flat(curve([(-.62, -.22), (-.6, -.72), (.06, -.72), (.12, -.14)], 14)), .06, metal(GOLD), 10)
        tube(flat(curve([(-.3, -.16), (-.2, -.34), (-.34, -.46)], 6)), .055, metal(IRON), 8)
        with at(T(0, 0, .16)): plate([(-.82, .06), (-.78, .16), (-.08, .2), (.0, .02), (-.2, -.1), (-.66, -.08)], .05, metal(GOLD), .02)
        with at(T(0, 0, .21)):       # pelatuk batu api, melengkung ke depan
            tube(flat(curve([(-.55, .06), (-.95, .42), (-.72, .82), (-.38, .72)], 12)), [.1] * 9 + [.105, .11, .115, .12], metal('#6A6C75'), 10)


def wood():
    def plank(x, z, yaw, col):
        with at(T(x, 0, z), R(yaw)):
            box(.66, 2.3, .3, mat(col, 'y'), .035)
            for s in (-1, 1):
                with at(T(0, s * 1.15, 0)): box(.56, .012, .2, mat('#E3B777'), 0, line=False)
                with at(T(.05, s * 1.158, -.01)): box(.32, .006, .03, mat(HONEY), 0, line=False)
                with at(T(-.06, s * 1.158, .05)): box(.26, .006, .025, mat(HONEY), 0, line=False)
    plank(-.38, 0, 3, HONEY); plank(.38, 0, -2, '#AD6F36'); plank(.02, .32, 9, '#C98B4B')


def food():   # paha daging bertulang: pisang bertumpuk terbaca seperti sayap di ukuran kecil
    with at(FRONT, R(-42)):
        meat = bez([(-.26, -.6, 0), (-.7, .1, 0), (-1.5, 1.7, 0), (0, 1.75, 0)], 20)
        side = [(p[0], p[1]) for p in meat]
        plate(side + [(-x, y) for x, y in reversed(side[:-1])], .1, mat(HONEY), 0)
        bone = [(-.17, -.72), (-.17, -1.3)] + arc(.27, 60, 270, 12, -.25, -1.52)[1:] + arc(.27, 270, 480, 12, .25, -1.52)[:-1] + [(.17, -1.3), (.17, -.72)]
        plate(bone, .1, mat(CLOTH), 0)


def cannonball():
    m = mat('#4A4B52', None, .62)
    for x, z, y in ((-.6, 0, 0), (.6, 0, 0), (0, 1.0, -.12)):
        with at(T(x, y, z)): ball(.62, m, 32)


def bullet():
    L = mat('#A65F2E')
    lathe([(0, 0), (.62, 0), (.86, .16), (.95, .5), (.84, .9), (.6, 1.18), (.54, 1.28), (.7, 1.5), (.62, 1.52), (.5, 1.34), (0, 1.3)], L, 26)
    with at(T(0, 0, 1.2)): lathe([(.56, 0), (.64, .05), (.64, .12), (.56, .17)], mat(GOLD), 26)
    with at(T(-.2, -.6, 1.26)):
        tube([(0, 0, 0), (-.08, -.22, -.12), (-.1, -.3, -.42)], .05, mat(GOLD), 8); tube([(0, 0, 0), (.14, -.22, -.1), (.2, -.32, -.32)], .05, mat(GOLD), 8)
    lead = mat(LEAD, None, .62)
    def shot(x, y, z, r=.27):
        with at(T(x, y, z)): ball(r, lead, 20)
    for x, y, z in ((-.3, -.15, 1.52), (.28, -.2, 1.52), (0, .25, 1.6), (0, -.1, 1.82)): shot(x, y, z, .28)
    for x, y in ((.85, -.75), (.25, -1.15), (1.25, -.25)): shot(x, y, .28, .3)


def chest():
    W, D, H = 2.1, 1.3, .85
    with at(T(0, 0, H / 2)): box(W, D, H, mat(HONEY, 'x'), .04)
    for z in (.3, .56):
        with at(T(0, -D / 2, z)): box(W - .1, .02, .025, mat(DARK), 0, line=False)
        with at(T(W / 2, 0, z)): box(.02, D - .1, .025, mat(DARK), 0, line=False)
    def lid(r, w, m, x=0, **k):
        with at(T(x - w / 2, 0, H + .03), R(90), R(90, 'X')): plate([(px, py * .85) for px, py in arc(r, 0, 180, 14)], w, m, .03, **k)
    lid(D / 2, W, mat('#A5682F', 'z'))
    for x in (-.78, .78):
        lid(D / 2 + .06, .24, metal(GOLD), x)
        with at(T(x, 0, H / 2 - .01)): box(.24, D + .12, H + .04, metal(GOLD), .03)
        for z in (.18, .62):
            with at(T(x, -D / 2 - .06, z), FRONT): cyl(.05, .04, mat(WOOD), 10, .01, line=False)
    with at(T(0, 0, H)): box(W + .1, D + .1, .13, metal(GOLD), .03)
    with at(T(0, -D / 2 - .05, H - .06), FRONT): plate([(-.2, .26), (.2, .26), (.2, -.12), (0, -.28), (-.2, -.12)], .12, metal('#EBC060'), .03)
    with at(T(0, -D / 2 - .175, H - .02), FRONT): cyl(.065, .015, mat(INK), 14, .005, line=False)
    with at(T(0, -D / 2 - .18, H - .12)): box(.055, .02, .16, mat(INK), 0, line=False)


def star(ro, ri, n=5): return [((ro if i % 2 == 0 else ri) * math.sin(pi * i / n), (ro if i % 2 == 0 else ri) * math.cos(pi * i / n)) for i in range(2 * n)]


def coin(face=False):
    cyl(.7, .2, metal('#E0A934'), 32, .035)
    with at(T(0, 0, .19)): ring(.68, .55, .05, metal('#F2C65A'), 32, .015, line=False)
    if face:
        with at(T(0, 0, .19)): 
            for k in (0, 90):   # salib keping perak Spanyol, pengganti bintang
                with at(R(k)): plate([(-.1, -.44), (.1, -.44), (.055, 0), (.1, .44), (-.1, .44), (-.055, 0)], .06, metal('#E3BB62'), .015, line=False)


def gold_coin():
    for i, (x, y) in enumerate(((0, 0), (.07, .03), (-.05, 0), (.04, -.04), (-.02, .02))):
        with at(T(x + .2, y, i * .215)): coin(i == 4)
    with at(T(-.62, -.98, .72), R(-14), R(76, 'X')): coin(True)


def compass():
    with at(T(0, .92, .2), R(76, 'X'), T(0, .92, -.06)):   # tutup terbuka
        cyl(.95, .14, metal(GOLD), 40, .04)
        with at(T(0, 0, .135)): cyl(.76, .02, metal('#B98528'), 36, .005, line=False)
    with at(T(0, .93, .2), R(90, 'Y'), T(0, 0, -.25)): cyl(.12, .5, metal('#B98528'), 14, .02)
    lathe([(0, 0), (.8, 0), (.98, .12), (1.0, .3), (.94, .34), (0, .34)], metal(GOLD), 40)
    with at(T(0, 0, .3)): ring(1.0, .8, .12, metal('#EBBB55'), 40, .04)
    with at(T(0, 0, .335)): cyl(.8, .02, mat(PARCH), 40, .002, line=False)
    for i in range(8):
        with at(R(i * 45), T(.66, 0, .36)): box(.18 if i % 2 == 0 else .1, .055, .012, mat(DARK), 0, line=False)
    with at(T(0, 0, .42), R(-32)):
        plate([(-.15, 0), (0, .62), (.15, 0)], .06, mat('#C22A24'), .012)
        plate([(-.15, 0), (0, -.62), (.15, 0)], .06, mat(IRON), .012)
        with at(T(0, 0, .06)): cyl(.09, .05, metal(GOLD), 14, .02)


def cannon_barrel():
    I = metal('#5C5D65')
    lathe([(0, -.3), (.08, -.28), (.11, -.2), (.07, -.12), (.07, -.06), (.24, -.04), (.33, .05), (.33, .2), (.3, .24), (.29, .9), (.25, .95), (.21, 1.85), (.29, 1.93), (.3, 2.1), (.24, 2.16), (.14, 2.16), (.13, 2.05), (0, 2.05)], I, 24)
    for z, r in ((.2, .345), (.88, .315), (1.8, .25)):
        with at(T(0, 0, z)): cyl(r, .12, metal(GOLD), 24, .025)
    with at(T(0, 0, 2.152)): cyl(.15, .012, mat(INK), 18, .003, line=False)


def crossed_cannons():
    for s, z in ((1, 0), (-1, .72)):
        with at(FRONT, T(0, .1, z), R(-s * 47), T(0, -.95, 0), R(-82, 'X')): cannon_barrel()
    with at(FRONT, T(0, -.72, 1.3)):
        ball(.42, mat('#4A4B52', None, .62), 28)


def slash_dash():
    def streak(r, w, a0, a1, z, m, line=True, peak=.35):
        """Sabetan: ekor runcing panjang di a0, kepala tebal dekat a1."""
        n = 30; o, i = [], []
        for k in range(n + 1):
            t = k / n; a = rad(a0 + (a1 - a0) * t); ww = .045 + w * math.sin(pi * t ** (1 / peak * .5))
            o.append((r * math.cos(a), r * math.sin(a) * .86)); i.append(((r - ww) * math.cos(a), (r - ww) * math.sin(a) * .86))
        with at(T(0, 0, z)): plate(o + i[::-1], .1, m, 0, line=line)
    with at(FRONT, R(18)):
        g = metal('#F0B53A')
        streak(1.55, .5, -205, 22, 0, g); streak(1.46, .2, -165, 8, .11, mat('#FFE9A0'), False)
        streak(1.86, .16, -172, -58, 0, g)
    with at(FRONT, T(-.42, -.22, .5), R(40), S(.98)): cutlass(1.3)


def crew_hat():
    C = mat('#5C402B'); seg = 72; prof = []; trim = []
    def corner(a):                                   # 1 di tiga sudut, 0 di tengah sisi
        return max(0, math.cos(1.5 * ((a + pi / 3) % (2 * pi / 3) - pi / 3))) ** 2.2
    v, f = [], []
    for i in range(seg):
        a = 2 * pi * i / seg; c = corner(a); rf = .84 + .46 * c; h = .92 - .62 * c; z = .1 * c
        P = [(.6, 0), (rf - .1, z - .02), (rf + .02, z + .1), (rf + .1, z + h), (rf + .02, z + h + .02), (rf - .1, z + .16), (.6, .12)]
        v += [(r * math.cos(a), r * math.sin(a), q) for r, q in P]
        trim.append(((rf + .06) * math.cos(a), (rf + .06) * math.sin(a), z + h + .01))
    n = 7
    for i in range(seg):
        for q in range(n): f.append((i * n + q, ((i + 1) % seg) * n + q, ((i + 1) % seg) * n + (q + 1) % n, i * n + (q + 1) % n))
    with at(R(-90 - 22)):
        add(v, f, C, smooth=60); tube(trim, .065, metal(GOLD), 8, loop=True)
        lathe([(0, 0), (.68, 0), (.7, .4), (.66, .85), (.52, 1.08), (.27, 1.18), (0, 1.2)], mat('#6B4A32'), 30)
    # lencana kuningan di sisi depan
    with at(R(-90 + 38), T(.97, 0, .5), R(82, 'Y')): cyl(.2, .07, metal('#F0C256'), 20, .03)


def heart():
    def shape():
        out = []
        for i in range(72):
            t = 2 * pi * i / 72
            out.append((16 * math.sin(t) ** 3 / 13, (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 13 + .16))
        return out
    pts = shape(); n, K = len(pts), 10; v, f = [], []
    for k in range(K):
        s = 1 - k / K; v += [(x * s, y * s, .55 * math.sqrt(1 - s * s)) for x, y in pts]
    v += [(0, 0, .55), (0, 0, -.1)]; top, bot = len(v) - 2, len(v) - 1
    for k in range(K - 1):
        for i in range(n): f.append((k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i))
    for i in range(n): f += [((K - 1) * n + i, (K - 1) * n + (i + 1) % n, top), ((i + 1) % n, i, bot)]
    with at(FRONT):
        with at(T(0, 0, .42)): add(v, f, mat('#A8262A', None, .72), smooth=180)


def fort_tower():
    st = mat(SAND); st2 = mat('#C79F66')
    lathe([(0, 0), (1.0, 0), (1.0, .16), (.88, .22), (.74, 1.55), (0, 1.55)], st, 30)
    with at(T(0, 0, 1.5)): lathe([(0, 0), (.74, 0), (.96, .2), (.96, .46), (0, .46)], st2, 30)
    for i in range(8):
        with at(R(i * 45 + 18), T(.8, 0, 2.08)): box(.32, .4, .36, st, .04)
    r = random.Random(4)                              # batu bata tersebar
    for z, a in ((.42, -44), (.62, 38), (.95, -36), (1.28, 30), (1.3, -14), (.38, 62), (1.0, 62), (.72, -70)):
        rr = .88 - .14 * (z - .22) / 1.33
        with at(R(a), T(0, -rr + .015, z), R(-6, 'X')): box(.26, .06, .13, st2, .02, line=False)
    with at(T(0, -.83, 0), R(-6, 'X'), FRONT): plate([(-.25, .1), (-.25, .52)] + arc(.25, 180, 0, 10, 0, .52)[1:] + [(.25, .1)], .1, mat(DARK, 'y'), .02)
    with at(T(.0, -.76, 1.18), R(-6, 'X')): box(.15, .1, .34, mat(INK), .03)
    with at(T(0, 0, 1.9)): cyl(.055, 1.35, mat(WOOD), 10, .01)
    with at(T(0, 0, 3.24)): ball(.1, metal(GOLD), 14)
    # bendera berombak
    n = 10; v, f = [], []
    for i in range(n + 1):
        x = .06 + 1.05 * i / n; y = -.12 * math.sin(i / n * 2 * pi); hh = .33 - .03 * i / n
        z = 2.82 + .05 * math.sin(i / n * 5)
        v += [(x, y - .03, z - hh), (x, y + .03, z - hh), (x, y + .03, z + hh), (x, y - .03, z + hh)]
    for i in range(n):
        for q in range(4): f.append((i * 4 + q, i * 4 + 4 + q, i * 4 + 4 + (q + 1) % 4, i * 4 + (q + 1) % 4))
    f += [(0, 1, 2, 3), (n * 4, n * 4 + 1, n * 4 + 2, n * 4 + 3)]
    add(v, f, mat('#B82A28'))


def hammer():   # palu tukang kapal: kepala besi persegi, gagang kayu
    with at(FRONT, R(-42)):
        lathe_path = [(0, -1.5, 0), (0, -.6, 0), (0, .3, 0), (0, 1.05, 0)]
        tube(lathe_path, [.17, .13, .12, .14], mat(HONEY, 'y'), 14)
        with at(T(0, .86, 0)):
            box(.62, .5, .5, metal('#6A6B72'), .05)
            with at(T(-.62, 0, 0)): box(.66, .4, .4, metal('#6A6B72'), .04)
            with at(T(-1.0, 0, 0)): box(.24, .56, .56, metal(STEEL), .06)
            plate([(.28, .24), (.95, .03), (.95, -.05), (.28, -.24)], .3, metal('#6A6B72'), .03)


def ship_cannon():   # meriam geladak di kereta kayu beroda
    with at(R(-90, 'Z'), T(0, 0, .62), R(-78, 'X'), T(0, 0, -.8)): cannon_barrel()
    with at(T(0, 0, .3)): box(1.7, .62, .26, mat(WOOD, 'x'), .04)
    for y in (-.36, .36):
        with at(T(-.1, y, .52)): box(1.3, .14, .34, mat(HONEY, 'x'), .04)
        for x in (-.55, .55):
            with at(T(x, y * 1.45, .2), R(90, 'X'), T(0, 0, -.07)): cyl(.26, .16, mat(DARK), 24, .03)
            with at(T(x, y * 1.45 - .1, .2), R(90, 'X')): cyl(.08, .05, metal(GOLD), 14, .01)


def side_ship():   # kapal bertiang dua dari samping
    with at(FRONT):
        plate([(-1.55, .35), (-1.45, -.15), (-1.1, -.62), (.95, -.62), (1.35, -.2), (1.75, .5), (1.2, .22), (-.75, .12), (-.8, .4)], .3, mat(WOOD), 0)
        for x, w, rows in ((-.62, .56, ((.36, 1.02), (1.14, 1.62))), (.42, .7, ((.36, 1.16), (1.28, 1.86)))):
            for n, (a, b) in enumerate(rows):   # layar menggembung ke depan
                s = w * (1 - n * .24); k = [i / 12 for i in range(13)]
                plate([(x - s * .62 + .2 * math.sin(pi * u), a + (b - a) * u) for u in k] + [(x + s * .62 + .26 * math.sin(pi * u), b - (b - a) * u) for u in k], .1, mat(CLOTH), 0)
            top = rows[1][1]; plate([(x - .04, top + .08), (x + .04, top + .08), (x + .04, top + .34), (x - .04, top + .34)], .1, mat(CLOTH), 0)
        plate([(1.2, .5), (1.95, .72), (1.28, 1.6)], .1, mat(CLOTH), 0)


def barrel():
    r = lambda z: .78 + .2 * math.cos(z * 1.15)
    for a, b in ((-1.15, -.92), (-.78, -.34), (-.2, .2), (.34, .78), (.92, 1.15)):
        with at(T(0, 0, 0)): lathe([(0, a)] + [(r(a + (b - a) * k / 6), a + (b - a) * k / 6) for k in range(7)] + [(0, b)], mat(WOOD), 40)


def bust():   # kepala bajak laut berbandana, tanpa wajah
    with at(FRONT):
        plate([(-1.35, -1.5), (-1.25, -.85), (-.75, -.5), (-.3, -.42), (0, -.72), (.3, -.42), (.75, -.5), (1.25, -.85), (1.35, -1.5)], .1, mat(RED), 0)
        plate([(-.62, .5), (.62, .5), (.62, .1), (.48, -.18), (.2, -.36), (-.2, -.36), (-.48, -.18), (-.62, .1)], .1, mat(PARCH), 0)
        plate([(-.7, .5)] + arc(.7, 180, 0, 20, 0, .62) + [(.7, .5)], .1, mat(DARK), 0)
        plate([(.74, .72), (1.3, .98), (1.18, .62), (1.34, .28), (.74, .5)], .1, mat(DARK), 0)


def bag():   # ransel kulit: badan, tutup, dua gesper, gulungan alas tidur di atas
    rr = lambda x0, y0, x1, y1, r: arc(r, 180, 270, 8, x0 + r, y0 + r) + arc(r, 270, 360, 8, x1 - r, y0 + r) + arc(r, 0, 90, 8, x1 - r, y1 - r) + arc(r, 90, 180, 8, x0 + r, y1 - r)
    with at(FRONT):
        plate(rr(-1.0, -1.35, 1.0, .75, .32), .1, mat(WOOD), 0)
        for s in (-1, 1):
            with at(T(0, 0, -.2)): plate(rr(min(s * 1.05, s * 1.42), -1.15, max(s * 1.05, s * 1.42), -.1, .15), .1, mat(WOOD), 0)
        plate(rr(-1.25, .88, 1.25, 1.42, .26), .1, mat(CLOTH), 0)
        with at(T(0, 0, .15)): plate([(-1.08, .72), (-1.08, .1)] + arc(1.7, 231, 309, 16, 0, 1.42) + [(1.08, .1), (1.08, .72)], .1, mat(HONEY), 0)
        for s in (-1, 1):
            with at(T(s * .5, -.18, .3)): plate(rr(-.13, -.42, .13, .3, .06), .1, mat(GOLD), 0)


def weapon(name):   # sisi terlebar menghadap kamera, ujung ke kanan atas
    old = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../models', name + '.glb'))
    bpy.context.view_layer.update(); new = [o for o in bpy.data.objects if o not in old and o.type == 'MESH']
    pts = [o.matrix_world @ v.co for o in new for v in o.data.vertices]
    size = [max(p[i] for p in pts) - min(p[i] for p in pts) for i in range(3)]; thin, mid, long = sorted(range(3), key=lambda i: size[i])
    M = Matrix.Identity(4)
    for row, axis in enumerate((mid, long, thin)): M[row] = [1 if c == axis else 0 for c in range(3)] + [0]
    for o in new:
        o.parent = None; base = R(-45) @ S(1, -1, 1) @ M @ o.matrix_world; o.matrix_world = base; o['line'] = True; objs.append(o)
        if name == 'DualDagger':   # sepasang, bersilang
            twin = bpy.data.objects.new('twin', o.data.copy()); twin.matrix_world = T(0, 0, -2) @ S(-1, 1, 1) @ base; twin['line'] = True; sc.collection.objects.link(twin); objs.append(twin)


F, SIDE = (0, -1, 0), (0, -1, .12)
ICONS = {  # nama: (pembuat, arah kamera)
    'ShipWheel': (ship_wheel, F), 'Cutlass': (icon_cutlass, F), 'Shovel': (shovel, F), 'Flintlock': (flintlock, F),
    'Wood': (wood, (-.75, -1, .75)), 'Food': (food, F), 'Cannonball': (cannonball, F), 'Bullet': (bullet, SIDE),
    'Chest': (chest, SIDE), 'GoldCoin': (gold_coin, (.1, -1, .5)), 'Compass': (compass, (-.05, -.6, 1)),
    'CrossedCannons': (crossed_cannons, F), 'SlashDash': (slash_dash, F), 'CrewHat': (crew_hat, (0, -1, .2)),
    'Heart': (heart, F), 'Portrait': (bust, F), 'FortTower': (fort_tower, SIDE), 'Hammer': (hammer, F), 'Bag': (bag, F),
    # senjata: siluet model game-nya sendiri
    **{n: ((lambda n=n: weapon(n)), (0, 0, 1)) for n in ('Blunderbuss', 'BoardingAxe', 'BoardingPike', 'CaptainsGreatsword', 'DualDagger')},
    'ShipCannon': (ship_cannon, SIDE), 'Ship': (side_ship, F), 'Barrel': (barrel, F),
}

# ---------- Render ----------
# Keluarannya bukan ikon jadi, tetapi peta bagian (<nama>.id.png): tiap bahan satu warna rata. glyphs.py menjadikannya siluet.
sc.render.engine = 'CYCLES'; sc.cycles.samples = 1; sc.cycles.use_denoising = False; sc.render.filter_size = .01; sc.render.dither_intensity = 0
sc.render.film_transparent = True; sc.view_settings.view_transform = 'Raw'
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
sc.render.resolution_x = sc.render.resolution_y = 1024; sc.render.resolution_percentage = 100
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); cam.data.type = 'ORTHO'; sc.collection.objects.link(cam); sc.camera = cam
flats = []
def flat_mat(i):
    while len(flats) <= i:
        k = len(flats) + 1; m = bpy.data.materials.new('ID'); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); e = n.nodes.new('ShaderNodeEmission')
        e.inputs[0].default_value = ((k * 67 % 251) / 255, (k * 113 % 241) / 255, (k * 29 % 239) / 255, 1); n.links.new(e.outputs[0], n.nodes.new('ShaderNodeOutputMaterial').inputs[0]); flats.append(m)
    return flats[i]


for name in (ARGS[1:] or ICONS):
    build, d = ICONS[name]; build()
    for i, o in enumerate(objs):
        if not o['line']: o.hide_render = True; continue     # hiasan kecil dibuang: ikon harus terbaca di 30 piksel
        o.data.materials.clear(); o.data.materials.append(flat_mat(i))
    bpy.context.view_layer.update()
    rot = (-Vector(d)).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); inv = rot.inverted(); dg = bpy.context.evaluated_depsgraph_get(); q = []
    for o in objs:
        if not o.hide_render: e = o.evaluated_get(dg); me = e.to_mesh(); q += [inv @ e.matrix_world @ v.co for v in me.vertices]; e.to_mesh_clear()
    b = [(min(p[i] for p in q), max(p[i] for p in q)) for i in range(3)]
    cam.matrix_world = rot @ Matrix.Translation(((b[0][0] + b[0][1]) / 2, (b[1][0] + b[1][1]) / 2, b[2][1] + 5))
    cam.data.clip_end = 100; cam.data.ortho_scale = max(b[0][1] - b[0][0], b[1][1] - b[1][0]) / .94
    sc.render.filepath = os.path.join(OUT, name + '.id.png'); bpy.ops.render.render(write_still=True)
    for o in objs: bpy.data.objects.remove(o)
    objs.clear(); print('RENDERED', name)
