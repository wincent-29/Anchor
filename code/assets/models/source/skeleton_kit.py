"""Kit bersama model Skeleton d1-d4 (R15). Tiap tingkat = satu skrip skeleton_<d>.py yang memanggil run(TIER, HEIGHT, build).
   python skeleton_d1.py [folder render]   -> ../Skeleton_d1.{blend,glb,json} + render di folder itu (Blender dipanggil sendiri, maks 2 sekaligus)
Koordinat = satuan rig (tinggi badan 5,457), sumbu Roblox: x kanan badan+, y atas, depan = -z, tanah y=0. Badan digambar TEGAK DIAM: lengan lurus ke bawah.
Ekspor mengalikan semuanya dengan HEIGHT/5,457. Bagian = nama R15 ('Head', 'UpperTorso', 'RightLowerArm', ...) atau 'W:<Senjata>'.
Senjata digambar di ruang genggam: titik asal = pusat genggaman tangan kanan, ujung = -z, mata bilah = -y, tebal = x. Bahan: nama petak di skeleton_tex.py, atau 'glow' (Neon)."""
import json, math, os, subprocess, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); OUT = os.path.normpath(HERE + '/..'); RIG_H = 5.457
try: import bpy, bmesh; from mathutils import Vector as V, Matrix
except ImportError: bpy = None
NAMES = ['bone', 'boned', 'boneo', 'socket', 'rust', 'steel', 'iron', 'black', 'trim', 'cloth', 'navy', 'cape', 'leather', 'wood', 'trouser', 'bronze']
SHX, HIX = 1.06, .50; SPECIES, GRID, GLOW = 'Skeleton', 4, (.12, .62, 1, 1)   # diganti drowned_kit.py untuk spesies lain
PARTS = ['Head', 'UpperTorso', 'LowerTorso'] + [s + p for s in ('Left', 'Right') for p in ('UpperArm', 'LowerArm', 'Hand', 'UpperLeg', 'LowerLeg', 'Foot')]
JOINTS = {'LowerTorso': ('Root', 'HumanoidRootPart', (0, 2.192, 0)), 'UpperTorso': ('Waist', 'LowerTorso', (0, 2.592, 0)), 'Head': ('Neck', 'UpperTorso', (0, 4.29, 0))}   # bagian: (nama sendi, induk, letak diam)
for _s, _x in (('Left', -1), ('Right', 1)):
    JOINTS.update({_s + 'UpperArm': (_s + 'Shoulder', 'UpperTorso', (_x * SHX, 4.04, 0)), _s + 'LowerArm': (_s + 'Elbow', _s + 'UpperArm', (_x * SHX, 3.266, 0)), _s + 'Hand': (_s + 'Wrist', _s + 'LowerArm', (_x * SHX, 2.459, 0)),
                   _s + 'UpperLeg': (_s + 'Hip', 'LowerTorso', (_x * HIX, 2.192, 0)), _s + 'LowerLeg': (_s + 'Knee', _s + 'UpperLeg', (_x * HIX, 1.272, 0)), _s + 'Foot': (_s + 'Ankle', _s + 'LowerLeg', (_x * HIX, .263, 0))})
GRIP = 2.169   # tinggi pusat genggaman saat lengan lurus
sg = lambda a, e: math.copysign(abs(a) ** e, a)

class Model:
    def __init__(s): s.g = {}; s.weapons = {}
    # --- dasar: titik + muka. uv=None -> proyeksi kotak otomatis ke petak bahan
    def mesh(s, vs, fs, mat, part): s.g.setdefault((part, 'glow' if mat == 'glow' else 'tex'), []).append(([V(v) for v in vs], [tuple(f) for f in fs], mat))
    def rings(s, R, mat, part, caps=(True, True), closed=True):   # R = daftar cincin titik yang sama banyak
        n = len(R[0]); vs = [p for r in R for p in r]; m = n if closed else n - 1
        fs = [(j * n + i, j * n + (i + 1) % n, j * n + n + (i + 1) % n, j * n + n + i) for j in range(len(R) - 1) for i in range(m)]
        if caps[0]: fs.append(tuple(range(n)))
        if caps[1]: fs.append(tuple(range((len(R) - 1) * n, len(R) * n)))
        s.mesh(vs, fs, mat, part)
    def loft(s, rows, mat, part, n=12, e=.65, caps=(True, True)):   # rows = (y, cx, cz, setengah lebar x, setengah tebal z); e 1 = elips, .5 = hampir kotak
        s.rings([[(cx + a * sg(math.cos(t), e), y, cz + b * sg(math.sin(t), e)) for t in [2 * math.pi * (i + .5) / n for i in range(n)]] for y, cx, cz, a, b in rows], mat, part, caps)
    def shell(s, rows, th, mat, part, a0=0, a1=360, n=12, e=.65, hem=None):   # kain / pelat melingkar bertebal; sudut 0 = +x, 90 = +z (belakang), 270 = depan; hem(i) = naiknya tepi bawah (baris terakhir)
        full = a1 - a0 >= 360; m = n if full else n + 1; L = []
        for q in (0, -th):
            for k, (y, cx, cz, a, b) in enumerate(rows):
                for i in range(m):
                    t = math.radians(a0 + (a1 - a0) * i / n); dy = hem(i) if hem and k == len(rows) - 1 else 0
                    L.append((cx + (a + q) * sg(math.cos(t), e), y + dy, cz + (b + q) * sg(math.sin(t), e)))
        R = len(rows); o = R * m; fs = []; c = n
        for k in range(R - 1):
            for i in range(c):
                j = (i + 1) % m; p = (k * m + i, k * m + j, k * m + m + j, k * m + m + i); fs += [p, tuple(o + v for v in p[::-1])]
        for i in range(c):
            j = (i + 1) % m; fs += [(i, j, o + j, o + i), ((R - 1) * m + i, (R - 1) * m + j, o + (R - 1) * m + j, o + (R - 1) * m + i)]
        if not full:
            for i in (0, m - 1):
                for k in range(R - 1): fs.append((k * m + i, k * m + m + i, o + k * m + m + i, o + k * m + i))
        s.mesh(L, fs, mat, part)
    def lathe(s, p, q, prof, mat, part, n=10):   # prof = (jarak dari p ke arah q, jari-jari)
        p, q = V(p), V(q); a = (q - p).normalized(); u = V((0, 0, 1)) if abs(a.z) < .9 else V((1, 0, 0)); x = a.cross(u).normalized(); u = x.cross(a)
        s.rings([[p + a * d + (x * math.cos(t) + u * math.sin(t)) * r for t in [2 * math.pi * i / n for i in range(n)]] for d, r in prof], mat, part)
    def rod(s, p, q, r, mat, part, n=8, r2=None): s.lathe(p, q, [(0, r), ((V(q) - V(p)).length, r if r2 is None else r2)], mat, part, n)
    def bone(s, p, q, r, knob, mat, part, n=8): L = (V(q) - V(p)).length; s.lathe(p, q, [(0, knob * .6), (.05, knob * .95), (.13, knob), (.26, r * 1.05), (L * .5, r * .9), (L - .26, r * 1.05), (L - .13, knob), (L - .05, knob * .95), (L, knob * .6)], mat, part, n)
    def tube(s, pts, r, mat, part, n=6, caps=(True, True)):   # pipa sepanjang jalur; r = angka, (lebar, tinggi) pipih, atau daftar per titik
        pts = [V(p) for p in pts]; R = []; up = None
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            if up is None: up = V((0, 1, 0)) if abs(d.y) < .9 else V((1, 0, 0))
            x = d.cross(up).normalized(); up = x.cross(d); q = r[i] if isinstance(r, list) else r; a, b = q if isinstance(q, tuple) else (q, q)
            R.append([p + x * a * math.cos(t) + up * b * math.sin(t) for t in [2 * math.pi * (k + .5) / n for k in range(n)]])
        s.rings(R, mat, part, caps)
    def box(s, p, q, w, h, mat, part, up=(0, 1, 0), ch=.18, w2=None, h2=None):   # balok p->q bersudut serong; w melintang, h searah `up`; w2/h2 = ukuran di ujung q
        p, q = V(p), V(q); a = (q - p).normalized(); u = V(up)
        if abs(a.dot(u)) > .97: u = V((0, 0, 1)) if abs(a.z) < .9 else V((1, 0, 0))
        x = a.cross(u).normalized(); u = x.cross(a); R = []
        for c, W, H in ((p, w / 2, h / 2), (q, (w2 or w) / 2, (h2 or h) / 2)): k = min(W, H) * ch * 2; R.append([c + x * i + u * j for i, j in ((-W + k, -H), (W - k, -H), (W, -H + k), (W, H - k), (W - k, H), (-W + k, H), (-W, H - k), (-W, -H + k))])
        s.rings(R, mat, part)
    def plate(s, pts, th, mat, part):   # poligon datar (urut keliling, cembung atau hampir) ditebalkan simetris
        P = [V(p) for p in pts]; n = V((0, 0, 0)); [n := n + (P[i] - P[0]).cross(P[i + 1] - P[0]) for i in range(1, len(P) - 1)]; n = n.normalized() * th / 2; s.rings([[p - n for p in P], [p + n for p in P]], mat, part)
    def blade(s, rows, mat, part, x=0):   # bilah berpenampang belah ketupat pipih. rows = (z, y mata bawah, y mata atas, setengah tebal) dari pangkal ke ujung
        s.rings([[(x, a, z), (x + t, a + (b - a) * .35, z), (x + t, a + (b - a) * .65, z), (x, b, z), (x - t, a + (b - a) * .65, z), (x - t, a + (b - a) * .35, z)] for z, a, b, t in rows], mat, part)
    def orb(s, c, r, mat, part, n=8, m=5, sz=(1, 1, 1)):
        c = V(c); s.rings([[c + V((r * sz[0] * math.sin(f) * math.cos(t), r * sz[1] * math.cos(f), r * sz[2] * math.sin(f) * math.sin(t))) for t in [2 * math.pi * i / n for i in range(n)]] for f in [math.pi * (.06 + .88 * k / m) for k in range(m + 1)]], mat, part)
    # --- badan tulang lengkap
    def skeleton(s, bone='bone', fat=1.0, ribs=True, sternum=True, feet=True, arms=True, legs=True, hands=True, pelvis=True):
        b, H, U, T = bone, 'Head', 'UpperTorso', 'LowerTorso'
        s.loft([(4.55, 0, -.05, .26, .30), (4.66, 0, -.05, .36, .43), (4.80, 0, -.02, .45, .52), (4.98, 0, .02, .52, .57), (5.16, 0, .04, .525, .575), (5.30, 0, .05, .46, .51), (5.40, 0, .05, .34, .38), (5.457, 0, .05, .14, .17)], b, H, 16, .82)
        for x in (-1, 1):
            c = V((x * .225, 4.90, -.47)); d = V((x * .16, .02, -1)).normalized(); s.lathe(c, c + d, [(0, .19), (.10, .185), (.115, .15), (.075, .135)], b, H, 12); s.lathe(c, c + d, [(0, .16), (.082, .155), (.084, .10)], 'socket', H, 12); s.orb(c + d * .085, .075, 'glow', H, 8, 4, (1, 1, .6))
            s.tube([(x * .05, 5.00, -.61), (x * .24, 5.10, -.60), (x * .46, 5.14, -.42)], [(.045, .05), (.055, .06), (.035, .035)], b, H, 6)            # alis
            s.tube([(x * .20, 4.70, -.52), (x * .40, 4.73, -.38), (x * .50, 4.80, -.08)], [(.05, .055), (.06, .06), (.03, .04)], b, H, 6)              # pipi
            s.tube([(x * .17, 4.36, -.46), (x * .31, 4.39, -.18), (x * .37, 4.62, .06)], [(.07, .08), (.06, .09), (.05, .08)], b, H, 6)                 # rahang
        s.plate([(-.065, 4.67, -.545), (.065, 4.67, -.545), (.03, 4.80, -.585), (-.03, 4.80, -.585)], .06, 'socket', H)
        s.box((0, 4.57, -.12), (0, 4.57, -.53), .40, .13, b, H, ch=.3); s.box((0, 4.35, -.14), (0, 4.35, -.52), .40, .13, b, H, ch=.3); s.box((0, 4.46, -.26), (0, 4.46, -.455), .30, .14, 'socket', H)
        for i in range(4):
            q = (i - 1.5) * .095; z = -.50 + .5 * q * q * 2; s.box((q, 4.52, z), (q, 4.455, z), .075, .06, b, H, (0, 0, 1)); s.box((q, 4.40, z), (q, 4.45, z), .070, .055, b, H, (0, 0, 1))
        for i in range(8): y = 2.66 + i * .213; s.lathe((0, y, .17), (0, y + .17, .17), [(0, .10 * fat), (.03, .15 * fat), (.13, .15 * fat), (.17, .10 * fat)], b, U, 8)
        if ribs:
            for i in range(5):
                y = 3.98 - i * .235; w = (.54, .68, .75, .73, .64)[i]; d = (.36, .43, .47, .46, .40)[i]; drop = .16 + .02 * i; stop = (1 if i < 4 else .72) if sternum else .66
                for x in (-1, 1):
                    A = [math.pi * stop * j / 7 for j in range(8)]; s.tube([(x * (.05 + w * math.sin(a)), y - drop * a / math.pi, .02 + d * math.cos(a) * .95) for a in A], [(.045 * fat, .068 * fat)] * 7 + [(.03 * fat, .045 * fat)], b, U, 6)
            if sternum: s.box((0, 3.96, -.42), (0, 3.02, -.45), .20 * fat, .10, b, U, (0, 0, 1), .3, .11 * fat)
            for x in (-1, 1): s.plate([(x * .24, 4.05, .44), (x * .90, 4.12, .30), (x * .80, 3.85, .42), (x * .40, 3.38, .52)], .08, b, U)
        for x in (-1, 1): s.tube([(x * .05, 4.10, -.34), (x * .45, 4.17, -.32), (x * .98, 4.13, -.02)], [(.07 * fat, .065 * fat), (.055 * fat, .05 * fat), (.08 * fat, .06 * fat)], b, U, 6)
        s.lathe((0, 2.34, .15), (0, 2.68, .17), [(0, .10), (.05, .17 * fat), (.28, .17 * fat), (.34, .11)], b, T, 8)
        if pelvis:
            for x in (-1, 1): s.plate([(x * .06, 2.54, .24), (x * .40, 2.70, .20), (x * .60, 2.66, .06), (x * .62, 2.44, -.12), (x * .44, 2.20, -.10), (x * .14, 2.10, -.16), (x * .06, 2.24, .16)], .15, b, T)
        for S, x in (('Left', -1), ('Right', 1)):
            X = x * SHX
            if arms:
                s.bone((X, 4.13, 0), (X, 3.24, 0), .095 * fat, .165 * fat, b, S + 'UpperArm')
                for o in (-1, 1): s.bone((X + o * .085 * fat, 3.30, 0), (X + o * .07 * fat, 2.44, 0), .055 * fat, .095 * fat, b, S + 'LowerArm', 6)
            if hands:
                s.box((X, 2.48, 0), (X, 2.24, 0), .15 * fat, .36 * fat, b, S + 'Hand', (0, 0, 1), .25, .13 * fat, .40 * fat)   # telapak menghadap ke badan
                for i in range(4): z = (i - 1.5) * .10 * fat; s.tube([(X, 2.25, z), (X - x * .02, 2.12, z), (X - x * .13, 2.02, z), (X - x * .20, 2.08, z)], .042 * fat, b, S + 'Hand', 5)
                s.tube([(X - x * .04, 2.38, -.18 * fat), (X - x * .14, 2.24, -.24 * fat), (X - x * .19, 2.14, -.16)], .045 * fat, b, S + 'Hand', 5)
            if legs:
                L = x * HIX; s.bone((L, 2.26, 0), (L, 1.25, 0), .115 * fat, .185 * fat, b, S + 'UpperLeg'); s.orb((L, 1.29, -.17 * fat), .11 * fat, b, S + 'LowerLeg', 6, 3, (1, 1.15, .6))
                s.bone((L, 1.27, 0), (L, .22, 0), .090 * fat, .155 * fat, b, S + 'LowerLeg'); s.tube([(L + x * .15 * fat, 1.10, .05), (L + x * .15 * fat, .70, .05), (L + x * .11 * fat, .30, .04)], .045 * fat, b, S + 'LowerLeg', 5)
            if feet:
                s.box((L, .13, .26), (L, .12, -.26), .26 * fat, .24, b, S + 'Foot', ch=.3, w2=.36 * fat, h2=.18)
                for i in range(4): t = (i - 1.5) * .10 * fat; s.tube([(L + t, .12, -.24), (L + t * 1.15, .10, -.44), (L + t * 1.25, .05, -.60 + .05 * abs(i - 1.5))], .052 * fat, b, S + 'Foot', 5)
    def weapon(s, name, hold, off=None): s.weapons[name] = dict(hold=hold, off=off); return 'W:' + name   # hold = kunci HOLDS; off = letak tangan kiri di sepanjang senjata (positif = ke arah ujung)

# ---------- pose peraga (juga dipakai mannequin di game). rh/lh = pusat genggaman, d = arah ujung senjata
HOLDS = dict(onehand=dict(rh=(1.36, 2.42, -.72), d=(.18, .42, -.89), lh=(-1.24, 2.22, -.12)), halberd=dict(rh=(.84, 2.52, -.72), d=(-.55, .81, -.20)), claymore=dict(rh=(.86, 2.76, -.84), d=(.80, -.56, -.20)), gun=dict(rh=(.66, 3.42, -.60), d=(-.26, .02, -1)))
def solve(w):   # -> {bagian: Matrix 4x4 dunia (satuan rig) yang memindahkan geometri diam ke pose}, letak & arah senjata
    h = HOLDS[w['hold']] if w else dict(rh=(1.10, 2.20, -.10), d=(0, -.1, -1), lh=(-1.10, 2.20, -.10)); d = V(h['d']).normalized(); W = {'HumanoidRootPart': Matrix(), 'LowerTorso': Matrix(), 'UpperTorso': Matrix(), 'Head': Matrix()}; miss = 0
    def frame(y, z): y = V(y).normalized(); z = V(z); z = (z - y * z.dot(y)).normalized(); x = y.cross(z); return Matrix((x, y, z)).transposed()
    def put(part, R, at): W[part] = Matrix.Translation(at) @ R.to_4x4() @ Matrix.Translation(-V(JOINTS[part][2]))
    lh = V(h['lh']) if 'lh' in h else V(h['rh']) + d * w['off']; ld = V((0, -.1, -1)).normalized() if 'lh' in h else d
    for S, x, g, a in (('Right', 1, V(h['rh']), d), ('Left', -1, lh, ld)):
        sh = V((x * SHX, 4.04, 0)); fore = V((0, -1, 0)); l1, l2 = .774, .807
        for _ in range(12):
            up = -fore; up = (up - a * up.dot(a)); up = up.normalized() if up.length > .15 else V((0, 0, 1)); wr = g + up * .29
            v = wr - sh; L = min(v.length, (l1 + l2) * .999); over = v.length - L; u = v.normalized(); wr2 = sh + u * L; f = V((x * .55, -.35, .9)); f = (f - u * f.dot(u)).normalized(); c = (l1 * l1 + L * L - l2 * l2) / (2 * L); el = sh + u * c + f * math.sqrt(max(l1 * l1 - c * c, 0)); fore = (wr2 - el).normalized()
        miss = max(miss, over); s0 = sh + u * over   # lengan boleh lepas dari badan (aturan user): sisanya menggeser pangkal lengan
        el += u * over; hz = f if abs(f.z) > .2 else V((0, 0, 1))
        put(S + 'UpperArm', frame(s0 - el, V((0, 0, 1)) if abs((s0 - el).normalized().z) < .8 else V((0, 1, 0))), s0); put(S + 'LowerArm', frame(el - wr, V((0, 0, 1)) if abs((el - wr).normalized().z) < .8 else V((0, 1, 0))), el); put(S + 'Hand', frame(up, -a), wr)
    for S, x, deg in (('Right', 1, -7), ('Left', -1, 7)):
        R = Matrix.Rotation(math.radians(deg), 3, 'X') @ Matrix.Rotation(math.radians(x * 3), 3, 'Z'); hip = V(JOINTS[S + 'UpperLeg'][2]); put(S + 'UpperLeg', R, hip); W[S + 'LowerLeg'] = W[S + 'UpperLeg'].copy(); put(S + 'Foot', Matrix.Identity(3), W[S + 'LowerLeg'] @ V(JOINTS[S + 'Foot'][2]))
    G = W['RightHand'] @ Matrix.Translation((SHX, GRIP, 0)); return W, G, miss

def _build(tier, height, fn, out):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.unit_settings.scale_length = 1; k = height / RIG_H; M = Model(); fn(M); C = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    T = f'{OUT}/textures_{SPECIES.lower()}/{SPECIES}_'; m = bpy.data.materials.new(SPECIES); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; ln = nt.links.new
    def img(t, nc): i = nt.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(f'{T}{t}.png'); i.image.colorspace_settings.name = 'Non-Color' if nc else 'sRGB'; return i
    ln(img('Color', 0).outputs[0], b.inputs['Base Color']); q = nt.nodes.new('ShaderNodeSeparateColor'); ln(img('ORM', 1).outputs[0], q.inputs[0]); ln(q.outputs[1], b.inputs['Roughness']); ln(q.outputs[2], b.inputs['Metallic']); q = nt.nodes.new('ShaderNodeNormalMap'); ln(img('Normal', 1).outputs[0], q.inputs['Color']); ln(q.outputs[0], b.inputs['Normal'])
    gm = bpy.data.materials.new('Glow'); gm.use_nodes = True; e = gm.node_tree.nodes['Principled BSDF']; e.inputs['Base Color'].default_value = e.inputs['Emission Color'].default_value = GLOW; e.inputs['Emission Strength'].default_value = 2.2
    fold = lambda t: abs((t / 1.6) % 2 - 1) * .92 + .04; objs = {}; info = {}
    for (part, kind), L in M.g.items():   # satu mesh per bagian; geometri senjata relatif genggaman, bagian lain relatif rig
        bm = bmesh.new(); ul = bm.loops.layers.uv.new('UVMap')
        for vs, fs, mt in L:
            t = bmesh.new(); vv = [t.verts.new(p) for p in vs]
            for f in fs:
                try: t.faces.new([vv[i] for i in f])
                except ValueError: pass
            bmesh.ops.remove_doubles(t, verts=t.verts, dist=1e-4); bmesh.ops.recalc_face_normals(t, faces=t.faces); bmesh.ops.triangulate(t, faces=[f for f in t.faces if len(f.verts) > 4]); t.faces.ensure_lookup_table(); mp = {}; cx = NAMES.index(mt) if mt != 'glow' else 0; seed = (len(mp) * .37 + sum(vs[0]) * .61) % 3
            for f in t.faces:
                n = f.normal; ax = max(range(3), key=lambda i: abs(n[i])); u, w = [(2, 1), (0, 2), (0, 1)][ax]; nf = bm.faces.new([mp.setdefault(v.index if v.index >= 0 else id(v), bm.verts.new(v.co)) for v in f.verts] if False else [mp[v] if v in mp else mp.setdefault(v, bm.verts.new(v.co)) for v in f.verts])
                for l in nf.loops: p = l.vert.co; l[ul].uv = ((cx % GRID + fold(p[u] + seed)) / GRID, 1 - (cx // GRID + fold(p[w] + seed * .7)) / GRID)
            t.free()
        bmesh.ops.triangulate(bm, faces=bm.faces)
        for x in bm.edges: x.smooth = len(x.link_faces) == 2 and x.calc_face_angle(0) < math.radians(42)
        for f in bm.faces: f.smooth = True
        bm.transform(C @ Matrix.Scale(k, 4)); name = (part if not part.startswith('W:') else 'Wpn_' + part[2:]) + ('_Glow' if kind == 'glow' else ''); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(gm if kind == 'glow' else m); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); objs[name] = (o, part)
        P = [C.inverted() @ v.co for v in me.vertices]; lo, hi = [[f(p[i] for p in P) for i in range(3)] for f in (min, max)]; info[name] = dict(tris=len(me.polygons), size=[round(b_ - a, 4) for a, b_ in zip(lo, hi)], center=[round((a + b_) / 2, 4) for a, b_ in zip(lo, hi)])
    body = sum(v['tris'] for n, v in info.items() if not n.startswith('Wpn_')); print('TRIS badan', body, {n: v['tris'] for n, v in info.items()}); print('TINGGI (tanpa senjata)', round(max(v['center'][1] + v['size'][1] / 2 for n, v in info.items() if not n.startswith('Wpn_')), 2), 'KAKI', round(min(v['center'][1] - v['size'][1] / 2 for n, v in info.items() if not n.startswith('Wpn_')), 3))
    exec(compile(open(f'{HERE}/zfight.py', encoding='utf8').read(), 'zfight.py', 'exec'), globals()); bpy.context.view_layer.update()
    S = Matrix.Scale(k, 4); poses = {}
    # periksa permukaan bertumpuk: badan bersama, lalu tiap senjata sendiri. Celah diperkecil karena lapisan pakaian tipis
    bad = 0
    for G in [[o for n, (o, p) in objs.items() if not p.startswith('W:')]] + [[o for n, (o, p) in objs.items() if p == 'W:' + w + q] for w in M.weapons for q in ('', '_Off')]:
        r = zfind(G, gap=.02); bad += len(r); [print('ZFIGHT', q) for q in r[:12]]
    print('ZFIGHT total', bad)
    for w, d in M.weapons.items():
        W, G, miss = solve(d); D = {}
        for p, (jn, par, at) in JOINTS.items(): A = W[par].inverted() @ W[p]; J = Matrix.Translation(-V(at)) @ A @ Matrix.Translation(V(at)); D[jn] = [round(x, 5) for x in (*(J.translation * k), *[J[i][j] for i in range(3) for j in range(3)])]   # CFrame Roblox di kerangka sendi: C0 * ini
        poses[w] = D; tip = min((o.data.vertices[i].co[1] * -1 for n, (o, p) in objs.items() if p == 'W:' + w for i in [0]), default=0)
        low = min((C.inverted() @ (C @ S @ G @ S.inverted() @ C.inverted() @ v.co))[1] for n, (o, p) in objs.items() if p == 'W:' + w for v in o.data.vertices); print('SENJATA', w, 'lengan lepas', round(miss, 2), 'titik terendah', round(low, 2))
    json.dump(dict(tier=tier, height=height, k=k, meshes=info, joints={p: [j, par, [round(c * k, 5) for c in at]] for p, (j, par, at) in JOINTS.items()}, root=[0, round(3.192 * k, 5), 0], grip=[round(c * k, 5) for c in (SHX, GRIP, 0)], weapons={w: dict(hold=d['hold'], off=d['off'] and round(d['off'] * k, 4), pose=poses[w]) for w, d in M.weapons.items()}), open(f'{OUT}/{SPECIES}_{tier}.json', 'w'), indent=1)
    F = Matrix.Rotation(math.pi, 4, 'Z')   # importir Roblox memutar 180 derajat: putar dulu, supaya MeshPart berorientasi nol
    for o, _ in objs.values(): o.matrix_world = F
    bpy.context.view_layer.update(); bpy.ops.export_scene.gltf(filepath=f'{OUT}/{SPECIES}_{tier}.glb', export_format='GLB', export_apply=True)
    for o, _ in objs.values(): o.matrix_world = Matrix()
    bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/{SPECIES}_{tier}.blend')
    # ---------- render
    sc.render.engine = 'BLENDER_EEVEE'; sc.view_settings.view_transform = 'Standard'; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.62, .70, .80, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
    for rot, en, col in (((.75, .35, .5), 2.6, (1, .95, .86)), ((-.9, -.5, 0), .7, (.7, .85, 1))): l = bpy.data.lights.new('s', 'SUN'); l.energy = en; l.color = col; o = bpy.data.objects.new('s', l); o.rotation_euler = rot; sc.collection.objects.link(o)
    bpy.ops.mesh.primitive_plane_add(size=200); g = bpy.context.object; gm2 = bpy.data.materials.new('g'); gm2.use_nodes = True; gm2.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.42, .40, .36, 1); gm2.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1; gm2.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0; g.data.materials.append(gm2)
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; h = height
    def shot(name, w, pos, tgt, size=(800, 1000), lens=60, only=None):
        W, G, _ = solve(M.weapons.get(w)); GL = W['LeftHand'] @ Matrix.Translation((-SHX, GRIP, 0))   # 'W:<Senjata>_Off' = senjata kedua di tangan kiri
        for n, (o, p) in objs.items():
            wp = p.startswith('W:'); o.hide_render = (p not in (f'W:{w}', f'W:{w}_Off', f'W:{w}_Bolt')) if wp else bool(only); o.matrix_world = C @ S @ (GL if p.endswith('_Off') else G if wp else W[p]) @ S.inverted() @ C.inverted()
            if only and wp: o.matrix_world = C @ Matrix.Translation((0, h * (.36 if p.endswith('_Off') else .5), 0)) @ C.inverted()
        P, Q = [C @ V(v) for v in (pos, tgt)]; cam.location = P; cam.rotation_euler = (Q - P).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens; sc.render.resolution_x, sc.render.resolution_y = size; sc.render.filepath = f'{out}/{tier}_{name}.png'; bpy.ops.render.render(write_still=True)
    ws = list(M.weapons); a = ws[0] if ws else None; t = (0, h * .55, 0)
    shot('front', None, (0, h * .6, -h * 2.6), t); shot('q', None, (-h * 1.3, h * .85, -h * 2.2), t); shot('side', None, (h * 2.6, h * .6, 0), t); shot('back', None, (h * .9, h * .85, h * 2.4), t); shot('face', None, (-h * .28, h * .98, -h * .75), (0, h * .88, 0), (800, 800))
    for i, w in enumerate(ws):
        shot(f'hold{i + 1}', w, (-h * 1.2, h * .8, -h * 2.1), (h * .12, h * .55, 0), (1100, 1000), 50); shot(f'hold{i + 1}b', w, (h * 1.4, h * .7, -h * 1.9), (h * .08, h * .55, 0), (1100, 1000), 50)
        z = [v for n, v in info.items() if n == 'Wpn_' + w][0]; c = z['center']; L = max(z['size']); shot(f'wpn{i + 1}', w, (L * 2.2, h * .5 + c[1] + L * .35, c[2]), (c[0], h * .5 + c[1], c[2]), (1300, 600), 65, True)

def _sheet(tier, out):   # semua render jadi satu gambar
    from PIL import Image
    f = sorted(q for q in os.listdir(out) if q.startswith(tier + '_') and q.endswith('.png') and 'sheet' not in q); A = [Image.open(f'{out}/{n}').convert('RGB') for n in f]; A = [a.resize((round(a.width * 640 / a.height), 640)) for a in A]; R = [[]]
    for a in A:
        if sum(b.width for b in R[-1]) + a.width > 2700: R.append([])
        R[-1].append(a)
    im = Image.new('RGB', (max(sum(b.width for b in r) for r in R), 640 * len(R)))
    for j, r in enumerate(R):
        x = 0
        for a in r: im.paste(a, (x, 640 * j)); x += a.width
    im.save(f'{out}/{tier}_sheet.png'); print('LEMBAR', f'{out}/{tier}_sheet.png', f)

def run(tier, height, fn):
    if bpy: return _build(tier, height, fn, sys.argv[sys.argv.index('--') + 1])
    import msvcrt; out = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else tempfile.mkdtemp(); os.makedirs(out, exist_ok=True); [os.remove(f'{out}/{q}') for q in os.listdir(out) if q.startswith(tier + '_')]; lock = None
    while lock is None:   # batas user: paling banyak 2 Blender sekaligus
        for i in (0, 1):
            fh = open(f'{tempfile.gettempdir()}/skeleton_blender_{i}.lock', 'w')
            try: msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1); lock = fh; break
            except OSError: fh.close()
        else: time.sleep(1)
    r = subprocess.run([r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe', '--background', '--python-exit-code', '1', '--python', os.path.abspath(sys.argv[0]), '--', out], capture_output=True, text=True, encoding='utf8', errors='replace'); lock.close()
    print('\n'.join(q for q in r.stdout.splitlines() if q.split(' ')[0] in ('TRIS', 'TINGGI', 'ZFIGHT', 'SENJATA')))
    if r.returncode: print(r.stdout[-1500:], r.stderr[-3000:]); sys.exit(1)
    _sheet(tier, out)
