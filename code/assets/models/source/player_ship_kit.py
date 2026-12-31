# Kit bersama kapal pemain (starter_ship.py, wavebreaker_ship.py) & meriam (ship_cannon.py): bahan, balok menerus, helm, meriam, tong, boneka skala.
# Titik asal komponen = titik slotnya di dek; laras meriam ke -z. Mesin geometri: common.py
import common
from common import *
MATS['ShipTrim'] = mat('ShipTrim', 0); MATS['Wood'] = mat('ShipWood', 0)
seam = lambda u, v, band: (u / 16, 1 - (band + min(max(v, .004), .996)) / 8)   # uv papan sampai ke celahnya
ST_IRON, SAIL_A, SAIL_B, GLASS = 0, 1, 2, 3
# ShipWood: 0-2 lambung, 3-4 dek terang, 5-6 lis gelap, 7 bawah air

def sweep(k, path, W, H, band, g='Wood', ch=.09, side=None):   # balok menerus mengikuti garis, tanpa celah di belokan
    path = [V(p) for p in path]; rings = []; L = 0; x, y = W / 2, H / 2
    P = [(-x + ch, -y), (x - ch, -y), (x, -y + ch), (x, y - ch), (x - ch, y), (-x + ch, y), (-x, y - ch), (-x, -y + ch)]
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        w = V(side) if side else t.cross(V((0, 1, 0))).normalized(); u = w.cross(t).normalized()
        if not side and u.y < 0: u = -u
        if i: L += (p - path[i - 1]).length
        rings.append((p, [p + w * a + u * b for a, b in P], L))
    for (c0, A, u0), (c1, B, u1) in zip(rings, rings[1:]):
        for i in range(8):
            j = (i + 1) % 8; big = (A[i] - A[j]).length > ch * 1.6; a, b = (.06, .94) if big else (.02, .06)
            k.face(g, [A[i], A[j], B[j], B[i]], [k.uv(g, u0, a, band), k.uv(g, u0, b, band), k.uv(g, u1, b, band), k.uv(g, u1, a, band)], (A[i] + A[j]) / 2 - c0)
    for q, (c, A, u) in ((0, rings[0]), (-1, rings[-1])):
        d = path[0] - path[1] if q == 0 else path[-1] - path[-2]
        k.face(g, A, [k.uv(g, p[0] * .4, .5 + p[1] / max(W, H) * .8, band) for p in P], d)
def turned(k, fn, M, c):   # jalankan fn (lathe berporos y) lalu putar & pindahkan
    n = {g: len(f) for g, f in k.f.items()}; fn()
    for g, f in k.f.items(): f[n[g]:] = [([M @ V(p) + V(c) for p in pts], uv, s) for pts, uv, s in f[n[g]:]]
RX = Matrix.Rotation(-math.pi / 2, 3, 'X')   # +y -> -z
RZ = Matrix.Rotation(math.pi / 2, 3, 'Z')   # +y -> -x
def slab(k, pts, x0, x1, band, g='Wood', scale=.62):   # lempeng tegak dari garis tepi (z, y), tebal x0..x1; serat searah z
    n = len(pts); c = sum((V((0, y, z)) for z, y in pts), V((0, 0, 0))) / n; lo = min(y for _, y in pts); ar = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    for x, d in ((x0, -1), (x1, 1)): k.face(g, [V((x, y, z)) for z, y in pts], [k.uv(g, z, .06 + (y - lo) * scale, band) for z, y in pts], V((d, 0, 0)))
    for i in range(n):
        (z0, y0), (z1, y1) = pts[i], pts[(i + 1) % n]; L = math.hypot(z1 - z0, y1 - y0); o = V((0, -(z1 - z0), y1 - y0)) * (1 if ar > 0 else -1); u = z0 + y0
        k.face(g, [V((x0, y0, z0)), V((x1, y0, z0)), V((x1, y1, z1)), V((x0, y1, z1))], [k.uv(g, u, .1, band), k.uv(g, u, .1 + abs(x1 - x0) * .8, band), k.uv(g, u + L, .1 + abs(x1 - x0) * .8, band), k.uv(g, u + L, .1, band)], o)

def build_helm():
    k = K('HelmBase', 3)
    k.box((0, .2, .1), (0, 0, 1), (1, 0, 0), 2., 2., .4, 5)
    for s in (-1, 1): k.beam((s * .52, .3, .1), (s * .52, 3.5, .1), .9, .34, 6, w=(0, 0, 1))
    k.box((0, 2.2, .1), (1, 0, 0), (0, 0, 1), .8, .6, .35, 5, ch=.04); k.done()
    k = K('HelmWheel', 4); c = V((0, 3.1, 1.0)); M = Matrix.Rotation(math.pi / 2, 3, 'X')
    turned(k, lambda: k.lathe((0, 0, 0), [(0, -1.35), (.2, -1.35), (.2, -.28), (.46, -.28), (.46, .2), (.3, .3), (0, .3)], 10, 5, 'Wood', False), M, c)
    n = 16; R = (1.2, 1.6)
    for i in range(n):
        a, b = [2 * math.pi * q / n for q in (i, i + 1)]; p = lambda r, t, z: c + V((r * math.cos(t), r * math.sin(t), z)); m = V((math.cos((a + b) / 2), math.sin((a + b) / 2), 0)); L = 2 * math.pi * 1.4 / n
        for r0, z0, r1, z1, o in ((R[0], .21, R[1], .21, V((0, 0, 1))), (R[0], -.21, R[1], -.21, V((0, 0, -1))), (R[1], -.21, R[1], .21, m), (R[0], -.21, R[0], .21, -m)):
            k.face('Wood', [p(r0, a, z0), p(r0, b, z0), p(r1, b, z1), p(r1, a, z1)], [k.uv('Wood', i * L, .1, 3), k.uv('Wood', i * L + L, .1, 3), k.uv('Wood', i * L + L, .7, 3), k.uv('Wood', i * L, .7, 3)], o)
    for i in range(8):
        t = math.pi * i / 4 + math.pi / 8; d = V((math.cos(t), math.sin(t), 0)); k.beam(c + d * .35, c + d * 2.15, .2, .2, 1, w=(0, 0, 1)); k.beam(c + d * 1.68, c + d * 2.2, .44, .44, 5, w=(0, 0, 1))
    k.done()

AXIS, MUZZLE = 2.3, -4.55   # tinggi poros laras & letak mulutnya
def build_cannon(name='Cannon'):   # meriam kapal level 1: laras besi tuang di kereta bertangga 4 roda; titik asal = tengah kereta di lantai
    k = K(name + 'Base', 5); g = 'ShipTrim'
    cheek = [(-1.85, .66), (-1.85, 1.8), (-1.6, 2.16), (-.5, 2.16), (-.5, 1.8), (.3, 1.8), (.3, 1.44), (1.05, 1.44), (1.05, 1.08), (1.8, 1.08), (1.8, .66), (.62, .66), (.36, .86), (-.42, .86), (-.68, .66)]
    for s in (-1, 1):
        slab(k, cheek, s * .88, s * 1.32, 0)
        for z, r in ((-1.15, .62), (1.15, .54)):   # roda balok bulat, pelek timbul, poros & pasak besi
            turned(k, lambda: k.lathe((0, 0, 0), [(0, -.21), (r - .06, -.21), (r, -.15), (r, .15), (r - .06, .21), (0, .21)], 14, 5, 'Wood', False), RZ, (s * 1.66, r, z))
            turned(k, lambda: k.lathe((0, 0, 0), [(.2, -.34), (.2, .34), (0, .34)], 8, ST_IRON, g, False), RZ @ Matrix.Rotation(0 if s < 0 else math.pi, 3, 'X'), (s * 1.7, r, z))
        # pelat pengikat trunnion + baut
        k.box((s * 1.1, 2.24, -1.1), (0, 0, 1), (1, 0, 0), 1.12, .5, .2, ST_IRON, g, ch=.04)
        turned(k, lambda: k.lathe((0, 0, 0), [(.26, -.24), (.4, -.24), (.4, .24), (.26, .24)], 12, ST_IRON, g), RZ, (s * 1.1, 2.24, -1.1))
        for z, y in ((-1.5, 1.2), (-.1, 1.2), (.72, 1.16)): k.box((s * 1.36, y, z), (0, 1, 0), (0, 0, 1), .24, .24, .2, ST_IRON, g, ch=.05)
        # cincin tali di pipi kereta
        turned(k, lambda: k.lathe((0, 0, 0), [(.12, -.14), (.24, 0), (.12, .14), (.12, -.14)], 8, ST_IRON, g), RZ, (s * 1.46, .98, 1.5))
    k.beam((-1.6, .62, -1.15), (1.6, .62, -1.15), .5, .46, 6); k.beam((-1.6, .54, 1.15), (1.6, .54, 1.15), .46, .4, 6)
    k.box((0, 1.3, -1.45), (1, 0, 0), (0, 1, 0), 2.0, .8, .4, 6, ch=.04)   # balok melintang depan
    k.box((0, .98, .62), (0, 0, 1), (1, 0, 0), 2.1, 1.1, .26, 2, ch=.04)   # alas pasak
    slab(k, [(.5, 1.06), (1.95, 1.06), (1.95, 1.46), (.5, 1.22)], -.38, .38, 3); k.beam((0, 1.26, 1.9), (0, 1.26, 2.3), .2, .2, 5, w=(1, 0, 0))   # pasak penyetel
    k.done()
    k = K(name + 'Barrel', 6)
    prof = [(0, 0), (.16, .02), (.27, .13), (.29, .26), (.2, .42), (.17, .52), (.3, .6), (.62, .68), (.86, .78),   # kancing & muka belakang
            (.98, .8), (1.0, .88), (1.0, 1.02), (.95, 1.06), (.92, 1.08), (.86, 2.5),   # cincin dasar, ruas pertama
            (.93, 2.52), (.93, 2.7), (.83, 2.74), (.77, 3.7),   # cincin penguat, ruas kedua
            (.84, 3.72), (.84, 3.9), (.71, 3.95), (.585, 5.75),   # cincin kedua, leher
            (.66, 5.78), (.66, 5.88), (.57, 5.92), (.62, 6.2), (.77, 6.46), (.79, 6.56), (.7, 6.65),   # cincin mulut & mulut mengembang
            (.4, 6.65), (.36, 6.6), (.36, 5.7), (0, 5.7)]
    turned(k, lambda: k.lathe((0, 0, 0), prof, 24, ST_IRON, g), RX, (0, AXIS, 2.1))
    turned(k, lambda: k.lathe((0, 0, 0), [(0, -1.42), (.29, -1.42), (.29, 1.42), (0, 1.42)], 12, ST_IRON, g), RZ, (0, AXIS - .06, -1.1))
    k.box((0, AXIS + .95, .72), (0, 0, 1), (1, 0, 0), .42, .3, .22, ST_IRON, g, ch=.04)   # lubang sulut
    k.done()

def build_barrel():   # titik asal = tengah tong
    k = K('Barrel', 1); barrel(k, (0, 0, 0), False); k.done()

def iron_look():   # pratinjau saja: warna besi laras di game = SurfaceAppearance.Color, bukan tekstur
    src = MATS['ShipTrim'].copy(); src.name = 'IronLook'; nt = src.node_tree; b = nt.nodes['Principled BSDF']; l = b.inputs['Base Color'].links[0]; m = nt.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = 'MULTIPLY'; m.inputs[0].default_value = 1
    nt.links.new(l.from_socket, m.inputs[6]); m.inputs[7].default_value = (.46, .36, .28, 1); nt.links.new(m.outputs[2], b.inputs['Base Color'])
    hull = src.copy(); hull.node_tree.nodes[m.name].inputs[7].default_value = (.68, .55, .43, 1)
    for o in bpy.data.objects:
        if o.name == 'Hull_ShipTrim': o.data.materials[0] = hull
        if o.type == 'MESH' and o.name.startswith('Cannon') and o.name.endswith('ShipTrim'): o.data.materials[0] = src
def man(k, x, y, z):   # pemain 5 stud sebagai skala
    for d in (-.5, .5): k.box((x + d, y + 1, z), (0, 1, 0), (1, 0, 0), 2, .95, .95, GLASS, 'ShipTrim')
    k.box((x, y + 3, z), (0, 1, 0), (1, 0, 0), 2, 2, 1, SAIL_A, 'ShipTrim'); k.box((x, y + 4.6, z), (0, 1, 0), (1, 0, 0), 1.1, 1.1, 1.1, GLASS, 'ShipTrim')
    for d in (-1.5, 1.5): k.box((x + d, y + 3, z), (0, 1, 0), (1, 0, 0), 2, .95, .95, GLASS, 'ShipTrim')
def checks(names=None, holes=(), stop=True):   # aturan vault: tanpa permukaan bertumpuk & tanpa lubang
    here = os.path.dirname(os.path.abspath(__file__)); env = globals()
    for f in ('zfight', 'see_through'): exec(open(f'{here}/{f}.py', encoding='utf8').read(), env)
    obs = [o for o in bpy.data.objects if o.type == 'MESH']; r = [q for n in (names or ('',)) for q in env['zcheck']([o for o in obs if o.name.startswith(n)], stop=stop)]   # komponen bertitik asal sendiri diperiksa terpisah
    return r, env['see_through'](obs, groups=('Wood', 'ShipTrim', 'Metal'), rays=60000) if holes else 0
