"""Kit bersama model Skeleton d1-d4 (R15) — gaya Blocky-Faceted Roblox / Arcane Odyssey (Opsi A):
- Siluet tulang ramping tetap terjaga & kontras dengan Pirate/Drowned, tetapi tengkorak & tulang dibentuk
  blocky-faceted tajam ala Roblox (tanpa sculpt kurva organik/jari spaghetti) + Face Decal 2D & mata Neon biru.
- Bagian berpakaian/berzirah memakai blok R15 tajam + tekstur pakaian UV 2D & mantel A-line berfaset.
- 100% kompatibel dengan enemy_luau.py & EnemyRigs.luau.
"""
import json, math, os, subprocess, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.normpath(HERE + '/..')

try:
    import bpy, bmesh
    from mathutils import Vector as V, Matrix
except ImportError:
    bpy = None
    V = lambda x: x

from skeleton_tex import MAT_NAMES, MATS, mat_rect, face_rect, outfit_rects

RIG_H = 5.20
HR = 0.56
SHY, ELY, WRY, GRIP_Y = 3.82, 3.16, 2.34, 2.16
HIP_Y, KNEE_Y, ANKLE_Y = 2.00, 1.14, 0.30
TAU = 2 * math.pi
GLOW_COL = (0.12, 0.62, 1.0, 1.0)

# Proporsi ramping khas Skeleton per tingkat
SPECS = dict(
    d1=dict(shx=1.18, hix=0.46, tw=1.56, td=0.84, lw=0.72, lean=2),
    d2=dict(shx=1.18, hix=0.48, tw=1.72, td=0.92, lw=0.78, lean=2),
    d3=dict(shx=1.34, hix=0.50, tw=1.84, td=0.96, lw=0.84, lean=0),
    d4=dict(shx=1.44, hix=0.54, tw=1.98, td=1.04, lw=0.90, lean=0),
)

mix = lambda a, b, t: a + (b - a) * t

def thick(vs, fs, t):
    N = [V((0, 0, 0)) for _ in vs]
    E = {}
    for f in fs:
        n = V((0, 0, 0))
        for i in range(1, len(f) - 1):
            n = n + (vs[f[i]] - vs[f[0]]).cross(vs[f[i + 1]] - vs[f[0]])
        if n.length > 1e-9: n.normalize()
        for i, a in enumerate(f):
            N[a] = N[a] + n
            E[(a, f[(i + 1) % len(f)])] = 1
    N = [n.normalized() * (t / 2) if n.length > 1e-6 else V((0, t / 2, 0)) for n in N]
    o = len(vs)
    out_vs = [v + n for v, n in zip(vs, N)] + [v - n for v, n in zip(vs, N)]
    out_fs = [tuple(f) for f in fs] + [tuple(o + i for i in f[::-1]) for f in fs]
    out_fs += [(b, a, o + a, o + b) for a, b in E if (b, a) not in E]
    return out_vs, out_fs

class Builder:
    def __init__(s, tier):
        s.tier = tier
        sp = SPECS[tier]
        s.shx, s.hix = sp['shx'], sp['hix']
        s.tw, s.td, s.lw = sp['tw'], sp['td'], sp['lw']
        s.g = {}
        s.weapons = {}
        s.force = None

    def only(s, part): s.force = part
    def _part(s, part): return s.force or part

    def add_mesh(s, vs, fs, mat, part, uvs=None, rect=None, solid=0, smooth_angle=26):
        vs = [V(v) for v in vs]
        if solid:
            vs, fs = thick(vs, fs, solid)
            uvs = None
        p = s._part(part)
        kind = 'glow' if mat == 'glow' else 'tex'
        s.g.setdefault((p, kind), []).append(dict(vs=vs, fs=[tuple(f) for f in fs], mat=mat, uvs=uvs, rect=rect, ang=smooth_angle))

    def weapon(s, name, hold, off=None):
        s.weapons[name] = dict(hold=hold, off=off)
        return 'W:' + name

    def r15_brick(s, cx, y0, y1, sx, sz, part, uv_rect, y_span, mat='navy', bevel=0.04):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        ym, sy = (y0 + y1) / 2, y1 - y0
        for v in bm.verts:
            v.co = V((cx + v.co.x * sx, ym + v.co.y * sy, v.co.z * sz))
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bevel, sx * .15, sy * .15, sz * .15), segments=1, affect='EDGES', clamp_overlap=True)
        bm.verts.ensure_lookup_table()
        vs = [v.co.copy() for v in bm.verts]
        fs, uvs = [], []
        is_dict = isinstance(uv_rect, dict)
        ya, yb = y_span
        for f in bm.faces:
            fs.append(tuple(v.index for v in f.verts))
            n = f.normal
            if is_dict:
                if abs(n.z) >= abs(n.x) and abs(n.z) >= abs(n.y):
                    r = uv_rect['front'] if n.z < 0 else uv_rect['back']
                    fuv = [(mix(r[0], r[2], max(0, min(1, ((cx + sx / 2 - v.co.x) / sx) if n.z < 0 else ((v.co.x - (cx - sx / 2)) / sx)))),
                            mix(r[1], r[3], max(0, min(1, (v.co.y - ya) / (yb - ya))))) for v in f.verts]
                else:
                    r = uv_rect['side']
                    fuv = [(mix(r[0], r[2], max(0, min(1, (v.co.z + sz / 2) / sz))),
                            mix(r[1], r[3], max(0, min(1, (v.co.y - ya) / (yb - ya))))) for v in f.verts]
            else:
                r = uv_rect
                fuv = []
                for v in f.verts:
                    u_loc = (v.co.x - (cx - sx / 2)) / sx if (abs(n.z) >= abs(n.x) and abs(n.z) >= abs(n.y)) else ((v.co.z + sz / 2) / sz if abs(n.x) >= abs(n.y) else 0.5)
                    v_loc = (v.co.y - ya) / (yb - ya)
                    fuv.append((mix(r[0], r[2], max(0, min(1, u_loc))), mix(r[1], r[3], max(0, min(1, v_loc)))))
            uvs.append(fuv)
        bm.free()
        s.add_mesh(vs, fs, mat, part, uvs=uvs, smooth_angle=24)

    def blocky_skull(s, bone_mat='bone'):
        # Tengkorak gaya Roblox Blocky-Faceted: silinder kepala klasik dengan rahang bawah sedikit menyempit,
        # decal wajah tengkorak 2D di depan + mata biru Neon menyala (_Glow).
        prof = [
            (4.08, 0.24, 0.26), (4.12, 0.43, 0.46), (4.36, 0.45, 0.49),
            (4.46, 0.54, 0.54), (4.76, HR, HR), (5.04, HR, HR),
            (5.12, 0.50, 0.50), (5.17, 0.36, 0.36), (5.20, 0.20, 0.20)
        ]
        N = 24
        ang_list = [(-math.pi + TAU * i / N) for i in range(N)]
        vs = [V((-rx * math.sin(a), y, -rz * math.cos(a))) for y, rx, rz in prof for a in ang_list]
        bot_c = len(vs); vs.append(V((0, 4.08, 0)))
        top_c = len(vs); vs.append(V((0, 5.20, 0)))

        frect = face_rect(s.tier)
        brect = mat_rect(bone_mat)
        face_half = math.radians(44)
        fy0, fy1 = 4.12, 5.04
        fs, uvs = [], []

        def is_face(j, i):
            if prof[j][0] < fy0 - 1e-4 or prof[j + 1][0] > fy1 + 1e-4 or i == N - 1:
                return False
            return ang_list[i] >= -face_half - 1e-4 and ang_list[i + 1] <= face_half + 1e-4

        bu, bv = (brect[0] + brect[2]) * 0.5, (brect[1] + brect[3]) * 0.5
        for j in range(len(prof) - 1):
            for i in range(N):
                ni = (i + 1) % N
                q = (j * N + i, j * N + ni, (j + 1) * N + ni, (j + 1) * N + i)
                fs.append(q)
                if is_face(j, i):
                    fuv = []
                    for vi in q:
                        p = vs[vi]
                        a = math.atan2(-p.x, -p.z)
                        fuv.append((mix(frect[0], frect[2], max(0, min(1, (a + face_half) / (2 * face_half)))),
                                    mix(frect[1], frect[3], max(0, min(1, (p.y - fy0) / (fy1 - fy0))))))
                    uvs.append(fuv)
                else:
                    uvs.append([(bu, bv)] * 4)
        top_row = (len(prof) - 1) * N
        for i in range(N):
            ni = (i + 1) % N
            fs.append((bot_c, ni, i)); uvs.append([(bu, bv)] * 3)
            fs.append((top_c, top_row + i, top_row + ni)); uvs.append([(bu, bv)] * 3)
        s.add_mesh(vs, fs, bone_mat, 'Head', uvs=uvs, smooth_angle=48)

        # Mata Neon biru menyala (_Glow) tepat di tengah rongga mata hitam
        for sx in (-1, 1):
            a = math.radians(sx * 17.5)
            cx, cz = -math.sin(a) * (HR + 0.026), -math.cos(a) * (HR + 0.026)
            s.orb((cx, 4.57, cz), 0.058 if s.tier == 'd4' else 0.052, 'glow', 'Head', n=8)

    def rings(s, R, mat, part, caps=(True, True), closed=True, solid=0, rect=None, smooth_angle=26):
        n = len(R[0]); vs = [V(p) for r in R for p in r]; m = n if closed else n - 1
        fs = [(j * n + i, j * n + (i + 1) % n, j * n + n + (i + 1) % n, j * n + n + i) for j in range(len(R) - 1) for i in range(m)]
        if caps[0] and closed: fs.append(tuple(range(n - 1, -1, -1)))
        if caps[1] and closed: fs.append(tuple(range((len(R) - 1) * n, len(R) * n)))
        s.add_mesh(vs, fs, mat, part, rect=rect, solid=solid, smooth_angle=smooth_angle)

    def sheet(s, G, mat, part, solid=0.048, rect=None, smooth_angle=24):
        n = len(G[0]); vs = [V(p) for r in G for p in r]
        fs = [(j * n + i, j * n + i + 1, j * n + n + i + 1, j * n + n + i) for j in range(len(G) - 1) for i in range(n - 1)]
        s.add_mesh(vs, fs, mat, part, rect=rect, solid=solid, smooth_angle=smooth_angle)

    def lathe(s, p, q, prof, mat, part, n=8):
        p, q = V(p), V(q); a = (q - p).normalized()
        u = V((0, 0, 1)) if abs(a.z) < .9 else V((1, 0, 0))
        x = a.cross(u).normalized(); u = x.cross(a)
        s.rings([[p + a * d + (x * math.cos(t) + u * math.sin(t)) * r for t in [TAU * i / n for i in range(n)]] for d, r in prof], mat, part)

    def rod(s, p, q, r, mat, part, n=6, r2=None):
        s.lathe(p, q, [(0, r), ((V(q) - V(p)).length, r if r2 is None else r2)], mat, part, n)

    def bone(s, p, q, r, knob, mat, part, n=6):
        # Tulang blocky-faceted 6 sisi dengan bonggol sendi berfaset tajam
        L = (V(q) - V(p)).length
        k1 = min(0.14, L * 0.18)
        s.lathe(p, q, [(0, knob * 0.72), (k1 * 0.6, knob), (k1 * 1.4, r * 1.05), (L * 0.5, r * 0.92),
                       (L - k1 * 1.4, r * 1.05), (L - k1 * 0.6, knob), (L, knob * 0.72)], mat, part, n)

    def tube(s, pts, r, mat, part, n=6, caps=(True, True)):
        pts = [V(p) for p in pts]; R = []; up = None
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            if up is None: up = V((0, 1, 0)) if abs(d.y) < .9 else V((1, 0, 0))
            x = d.cross(up).normalized(); up = x.cross(d)
            q = r[i] if isinstance(r, list) else r
            a, b = q if isinstance(q, tuple) else (q, q)
            R.append([p + x * a * math.cos(t) + up * b * math.sin(t) for t in [TAU * (k + .5) / n for k in range(n)]])
        s.rings(R, mat, part, caps)

    def box(s, p, q, w, h, mat, part, up=(0, 1, 0), ch=.14, w2=None, h2=None):
        p, q = V(p), V(q); a = (q - p).normalized(); u = V(up)
        if abs(a.dot(u)) > .97: u = V((0, 0, 1)) if abs(a.z) < .9 else V((1, 0, 0))
        x = a.cross(u).normalized(); u = x.cross(a); R = []
        for c, W, H in ((p, w / 2, h / 2), (q, (w2 or w) / 2, (h2 or h) / 2)):
            k = min(W, H) * ch * 2
            R.append([c + x * i + u * j for i, j in ((-W + k, -H), (W - k, -H), (W, -H + k), (W, H - k), (W - k, H), (-W + k, H), (-W, H - k), (-W, -H + k))])
        s.rings(R, mat, part, smooth_angle=22)

    def plate(s, pts, th, mat, part):
        P = [V(p) for p in pts]; n = V((0, 0, 0))
        for i in range(1, len(P) - 1): n = n + (P[i] - P[0]).cross(P[i + 1] - P[0])
        n = n.normalized() * (th / 2) if n.length > 1e-6 else V((0, 0, th / 2))
        s.rings([[p - n for p in P], [p + n for p in P]], mat, part, smooth_angle=22)

    def blade(s, rows, mat, part, x=0):
        s.rings([[(x, a, z), (x + t, a + (b - a) * .35, z), (x + t, a + (b - a) * .65, z),
                  (x, b, z), (x - t, a + (b - a) * .65, z), (x - t, a + (b - a) * .35, z)] for z, a, b, t in rows], mat, part, smooth_angle=20)

    def orb(s, c, r, mat, part, n=8):
        c = V(c)
        s.rings([[c + V((r * math.sin(q) * math.cos(t), r * math.cos(q), r * math.sin(q) * math.sin(t))) for t in [TAU * i / n for i in range(n)]] for q in [math.pi * (.10 + .80 * j / 4) for j in range(5)]], mat, part)

# ---------- 1. Kerangka Tulang Blocky-Faceted R15
def build_skeleton(b, bone='bone', fat=1.0, ribs=True, sternum=True, broken_ribs=False, pelvis=True,
                   bone_arms=('Left', 'Right'), bone_legs=('Left', 'Right'),
                   cloth_arms=(), cloth_legs=(), show_neck=True):
    b.blocky_skull(bone)
    # Leher & tulang belakang berfaset
    if show_neck:
        b.bone((0, 3.88, 0.04), (0, 4.16, 0.02), 0.13 * fat, 0.16 * fat, bone, 'UpperTorso', 6)
    if ribs:
        for i in range(6):
            y = 2.54 + i * 0.24
            b.box((0, y, 0.16), (0, y + 0.17, 0.16), 0.24 * fat, 0.22 * fat, bone, 'UpperTorso', up=(0, 0, 1), ch=0.18)
        # Tulang selangka blocky
        for sx in (-1, 1):
            b.box((sx * 0.08, 3.84, -0.24), (sx * (b.shx - 0.12), 3.86, 0.02), 0.14 * fat, 0.12 * fat, bone, 'UpperTorso', up=(0, 1, 0))
        # 4 pasang rusuk berfaset tajam (gaya Roblox blocky skeleton)
        for i in range(4):
            y = 3.70 - i * 0.26
            w = (0.58, 0.70, 0.68, 0.58)[i] * (b.tw / 1.64)
            d = (0.34, 0.40, 0.39, 0.34)[i] * (b.td / 0.86)
            for sx in (-1, 1):
                if broken_ribs:
                    gap_x = 0.28 + 0.05 * (i % 2)
                    pts = [(sx * 0.10, y + 0.02, 0.20), (sx * w * 0.86, y, 0.18), (sx * w, y - 0.03, -0.06), (sx * w * 0.82, y - 0.06, -d), (sx * gap_x, y - 0.07, -d + 0.02)]
                    b.tube(pts, [(0.055 * fat, 0.075 * fat)] * 4 + [(0.032 * fat, 0.045 * fat)], bone, 'UpperTorso', 4)
                else:
                    pts = [(sx * 0.10, y + 0.02, 0.20), (sx * w * 0.88, y, 0.18), (sx * w, y - 0.03, -0.06), (sx * w * 0.78, y - 0.05, -d), (sx * (0.09 if i < 3 else 0.26), y - 0.06, -d - 0.02)]
                    b.tube(pts, (0.052 * fat, 0.074 * fat), bone, 'UpperTorso', 4)
        if sternum and not broken_ribs:
            b.box((0, 3.74, -0.40 * (b.td / 0.86)), (0, 2.94, -0.42 * (b.td / 0.86)), 0.22 * fat, 0.12 * fat, bone, 'UpperTorso', up=(0, 0, 1), w2=0.14 * fat)

    if pelvis:
        b.box((0, 2.38, 0.14), (0, 2.04, 0.12), 0.26 * fat, 0.22 * fat, bone, 'LowerTorso', up=(0, 0, 1))
        b.box((-0.62 * (b.tw / 1.64), 2.24, 0.0), (0.62 * (b.tw / 1.64), 2.24, 0.0), 0.42 * fat, 0.40 * fat, bone, 'LowerTorso', up=(0, 1, 0), ch=0.22)

    rects = outfit_rects(b.tier)
    for side, sx in (('Left', -1), ('Right', 1)):
        X, LX = sx * b.shx, sx * b.hix
        if side in bone_arms:
            b.bone((X, 3.92, 0), (X, 3.14, 0), 0.115 * fat, 0.185 * fat, bone, side + 'UpperArm', 6)
            for o in (-1, 1):
                b.bone((X + o * 0.08 * fat, 3.20, 0), (X + o * 0.065 * fat, 2.34, 0), 0.062 * fat, 0.095 * fat, bone, side + 'LowerArm', 6)
            # Tangan tulang blocky tajam (telapak + genggaman balok, bukan 4 jari spaghetti!)
            b.box((X, 2.38, 0), (X, 2.12, 0), 0.18 * fat, 0.34 * fat, bone, side + 'Hand', up=(0, 0, 1), ch=0.20)
            b.box((X - sx * 0.06, 2.14, 0), (X - sx * 0.14, 1.98, 0), 0.14 * fat, 0.30 * fat, bone, side + 'Hand', up=(0, 0, 1), ch=0.18)
            b.box((X - sx * 0.08, 2.26, -0.18 * fat), (X - sx * 0.16, 2.12, -0.14 * fat), 0.10 * fat, 0.10 * fat, bone, side + 'Hand', up=(0, 0, 1))
        elif side in cloth_arms:
            b.r15_brick(X, 3.165, 4.00, b.lw, b.lw, side + 'UpperArm', rects['arm'], (2.00, 4.00))
            b.r15_brick(X, 2.345, 3.16, b.lw, b.lw, side + 'LowerArm', rects['arm'], (2.00, 4.00))
            # Tangan tulang tetap terlihat mencuat dari ujung manset/gauntlet
            b.box((X, 2.36, 0), (X, 2.10, 0), 0.22 * fat, 0.36 * fat, bone, side + 'Hand', up=(0, 0, 1), ch=0.20)
            b.box((X - sx * 0.07, 2.12, 0), (X - sx * 0.15, 1.96, 0), 0.16 * fat, 0.32 * fat, bone, side + 'Hand', up=(0, 0, 1), ch=0.18)

        if side in bone_legs:
            b.bone((LX, 2.06, 0), (LX, 1.12, 0), 0.13 * fat, 0.20 * fat, bone, side + 'UpperLeg', 6)
            b.box((LX, 1.24, -0.15 * fat), (LX, 1.04, -0.15 * fat), 0.20 * fat, 0.10 * fat, bone, side + 'LowerLeg', up=(0, 0, 1), ch=0.25)
            b.bone((LX, 1.14, 0), (LX, 0.24, 0), 0.105 * fat, 0.165 * fat, bone, side + 'LowerLeg', 6)
            # Kaki tulang blocky rata tepat di y = 0.0
            b.box((LX, 0.14, 0.22), (LX, 0.14, -0.26), 0.30 * fat, 0.28, bone, side + 'Foot', up=(0, 1, 0), ch=0.22, w2=0.38 * fat, h2=0.22)
            b.box((LX, 0.09, -0.24), (LX, 0.09, -0.50), 0.36 * fat, 0.18, bone, side + 'Foot', up=(0, 1, 0), ch=0.20, w2=0.34 * fat, h2=0.14)
        elif side in cloth_legs:
            b.r15_brick(LX, 1.145, 2.00, b.lw, b.lw, side + 'UpperLeg', rects['leg'], (0.00, 2.00))
            b.r15_brick(LX, 0.305, 1.14, b.lw, b.lw, side + 'LowerLeg', rects['leg'], (0.00, 2.00))
            b.r15_brick(LX, 0.00,  0.30, b.lw, b.lw, side + 'Foot',     rects['leg'], (0.00, 2.00))

# ---------- 2. Aksesori Faceted Umum
def waist_belt(b, y=2.24, h=0.24, out=0.06, mat='leather', buckle='iron', part='LowerTorso', oval=False):
    hw, hd = b.tw / 2 + out, b.td / 2 + out
    if oval:
        N = 12
        ring = [(hw * math.cos(TAU * i / N), hd * math.sin(TAU * i / N)) for i in range(N)]
    else:
        k = 0.09
        ring = [(-hw + k, -hd), (hw - k, -hd), (hw, -hd + k), (hw, hd - k), (hw - k, hd), (-hw + k, hd), (-hw, hd - k), (-hw, -hd + k)]
    b.rings([[(x, y - h / 2, z) for x, z in ring], [(x, y + h / 2, z) for x, z in ring]], mat, part)
    b.box((-0.17, y, -hd - 0.045), (0.17, y, -hd - 0.045), h + 0.05, 0.07, buckle, part, up=(0, 0, -1))
    b.box((-0.09, y, -hd - 0.09), (0.09, y, -hd - 0.09), h * 0.56, 0.045, mat, part, up=(0, 0, -1))

def tattered_skirt(b, y_top=2.24, y_bot=1.18, mat='cloth', patch_mat=None, part='LowerTorso'):
    # Rok kain sobek faceted (12 sisi berlipat tajam, memeluk pinggul & panggul)
    N = 12
    hw, hd = b.tw / 2 - 0.04, b.td / 2 - 0.02
    jags = [0.0, 0.14, -0.06, 0.22, 0.04, 0.16, -0.04, 0.28, 0.02, 0.18, -0.06, 0.12]
    R = []
    for k, (y, sc) in enumerate(((y_top, 1.0), (mix(y_top, y_bot, 0.5), 1.08), (y_bot, 1.18))):
        row = []
        for i in range(N):
            a = TAU * i / N
            dy = jags[i] if k == 2 else 0.0
            row.append(V((hw * sc * math.cos(a), y + dy, hd * sc * math.sin(a))))
        R.append(row)
    b.rings(R, mat, part, caps=(False, False), closed=True, solid=0.05)
    if patch_mat:
        b.box((-0.42, mix(y_top, y_bot, 0.52), -hd * 1.12 - 0.05), (-0.14, mix(y_top, y_bot, 0.52), -hd * 1.12 - 0.05), 0.34, 0.05, patch_mat, part, up=(0, 0, -1))

def open_coat_panels(b, mat='navy', trim='gold', collar_h=0.38, hem_y=0.78, flare=0.26, open_w=0.40):
    # Mantel A-line terbuka berfaset tajam ala Arcane Odyssey: punggung penuh + 2 sayap depan, memperlihatkan tulang rusuk!
    hw, hd = b.tw / 2 + 0.08, b.td / 2 + 0.08
    # UpperTorso: panel kiri, belakang, kanan + kerah tegak
    for sx in (-1, 1):
        G_f = [
            [V((sx * open_w, 3.96, -hd - 0.03)), V((sx * hw, 3.96, -hd)), V((sx * (hw + 0.02), 3.96, 0.0)), V((sx * hw, 3.96, hd))],
            [V((sx * open_w, 3.24, -hd - 0.03)), V((sx * hw, 3.24, -hd)), V((sx * (hw + 0.02), 3.24, 0.0)), V((sx * hw, 3.24, hd))],
            [V((sx * open_w, 2.50, -hd - 0.03)), V((sx * hw, 2.50, -hd)), V((sx * (hw + 0.02), 2.50, 0.0)), V((sx * hw, 2.50, hd))],
        ]
        b.sheet(G_f, mat, 'UpperTorso', solid=0.06)
        if trim:
            b.box((sx * open_w, 3.94, -hd - 0.075), (sx * open_w, 2.52, -hd - 0.075), 0.08, 0.05, trim, 'UpperTorso', up=(0, 0, -1))
        # Sayap bawah mantel (LowerTorso) mekar A-line
        G_s = [
            [V((sx * (open_w + 0.02), 2.48, -hd - 0.02)), V((sx * (hw + 0.02), 2.48, -hd)), V((sx * (hw + 0.04), 2.48, 0.0)), V((sx * (hw + 0.02), 2.48, hd))],
            [V((sx * (open_w + 0.14), mix(2.48, hem_y, 0.5), -hd - 0.07)), V((sx * (hw + flare * 0.55), mix(2.48, hem_y, 0.5), -hd - flare * 0.35)),
             V((sx * (hw + flare * 0.65), mix(2.48, hem_y, 0.5), 0.0)), V((sx * (hw + flare * 0.55), mix(2.48, hem_y, 0.5), hd + flare * 0.45))],
            [V((sx * (open_w + 0.24), hem_y, -hd - 0.12)), V((sx * (hw + flare), hem_y, -hd - flare * 0.65)),
             V((sx * (hw + flare * 1.1), hem_y, 0.0)), V((sx * (hw + flare), hem_y, hd + flare * 0.85))],
        ]
        b.sheet(G_s, mat, 'LowerTorso', solid=0.058)
        if trim:
            b.box((sx * (open_w + 0.02), 2.46, -hd - 0.065), (sx * (open_w + 0.24), hem_y + 0.02, -hd - 0.165), 0.08, 0.05, trim, 'LowerTorso', up=(0, 0, -1))
    # Panel belakang atas & bawah
    G_bu = [[V((x, y, hd + 0.02)) for x in (-hw, 0.0, hw)] for y in (3.96, 3.24, 2.50)]
    b.sheet(G_bu, mat, 'UpperTorso', solid=0.06)
    G_bl = [
        [V((x, 2.48, hd + 0.02)) for x in (-hw - 0.02, 0.0, hw + 0.02)],
        [V((x, mix(2.48, hem_y, 0.5), hd + flare * 0.48)) for x in (-hw - flare * 0.55, 0.0, hw + flare * 0.55)],
        [V((x, hem_y, hd + flare * 0.88)) for x in (-hw - flare, 0.0, hw + flare)],
    ]
    b.sheet(G_bl, mat, 'LowerTorso', solid=0.058)
    # Kerah tegak tinggi di belakang leher
    if collar_h > 0:
        G_c = [
            [V((-0.56, 3.92, -0.36)), V((-0.62, 3.92, 0.10)), V((0.0, 3.92, hd + 0.04)), V((0.62, 3.92, 0.10)), V((0.56, 3.92, -0.36))],
            [V((-0.66, 3.92 + collar_h, -0.44)), V((-0.74, 3.92 + collar_h, 0.14)), V((0.0, 3.92 + collar_h + 0.08, hd + 0.16)), V((0.74, 3.92 + collar_h, 0.14)), V((0.66, 3.92 + collar_h, -0.44))],
        ]
        b.sheet(G_c, mat, 'UpperTorso', solid=0.055)

# ---------- 3. Sendi R15 & Pose IK
def make_joints(tier):
    sp = SPECS[tier]; shx, hix = sp['shx'], sp['hix']
    J = {'LowerTorso': ('Root', 'HumanoidRootPart', (0, HIP_Y, 0)),
         'UpperTorso': ('Waist', 'LowerTorso', (0, 2.50, 0)),
         'Head': ('Neck', 'UpperTorso', (0, 4.00, 0))}
    for s, x in (('Left', -1), ('Right', 1)):
        J.update({
            s + 'UpperArm': (s + 'Shoulder', 'UpperTorso', (x * shx, SHY, 0)),
            s + 'LowerArm': (s + 'Elbow',    s + 'UpperArm', (x * shx, ELY, 0)),
            s + 'Hand':     (s + 'Wrist',    s + 'LowerArm', (x * shx, WRY, 0)),
            s + 'UpperLeg': (s + 'Hip',      'LowerTorso', (x * hix, HIP_Y, 0)),
            s + 'LowerLeg': (s + 'Knee',     s + 'UpperLeg', (x * hix, KNEE_Y, 0)),
            s + 'Foot':     (s + 'Ankle',    s + 'LowerLeg', (x * hix, ANKLE_Y, 0)),
        })
    return J

HOLDS = dict(
    onehand=dict(rh=(1.32, 2.38, -.68), d=(.16, .38, -.90), lh=(-1.24, 2.18, -.12)),
    pole=dict(rh=(0.82, 2.48, -1.06), d=(-.62, .68, -.20), poles=dict(R=(1, -.1, .8), L=(-1, -.2, .5))),
    heavy=dict(rh=(0.84, 2.66, -1.04), d=(.76, -.44, -.16), poles=dict(R=(1, -.2, .7), L=(-1, -.2, .4))),
    gun=dict(rh=(0.74, 3.24, -.64), d=(-.28, .02, -1), e=(-.10, -1, 0), poles=dict(R=(1, .1, .5), L=(-.6, -.5, .6))),
)

def ik(sh, wr, l1, l2, pole):
    v = wr - sh; L = min(v.length, (l1 + l2) * .999); over = v.length - L
    u = v.normalized() if v.length > 1e-6 else V((0, -1, 0)); s0 = sh + u * over
    f = pole - u * pole.dot(u); f = f.normalized() if f.length > 1e-6 else V((0, 0, 1))
    c = (l1 * l1 + L * L - l2 * l2) / (2 * L)
    return s0, s0 + u * c + f * math.sqrt(max(l1 * l1 - c * c, 0)), wr, over

def make_solver(tier, J):
    sp = SPECS[tier]; shx = sp['shx']; lean = math.radians(sp['lean']); reach = WRY - GRIP_Y
    def solve(w):
        W = {'HumanoidRootPart': Matrix(), 'LowerTorso': Matrix()}
        waist = V(J['UpperTorso'][2])
        W['UpperTorso'] = Matrix.Translation(waist) @ Matrix.Rotation(-lean, 4, 'X') @ Matrix.Translation(-waist)
        neck = V(J['Head'][2])
        W['Head'] = W['UpperTorso'] @ Matrix.Translation(neck) @ Matrix.Rotation(lean * 0.7, 4, 'X') @ Matrix.Translation(-neck)

        h = HOLDS[w['hold']] if w else dict(rh=(shx + .04, 2.16, -.10), d=(0, -.1, -1), lh=(-shx - .04, 2.16, -.10))
        d = V(h['d']).normalized(); P = h.get('poles', {}); miss = 0.0
        def frame(y, z):
            y = V(y).normalized(); z = V(z); z = z - y * z.dot(y)
            z = z.normalized() if z.length > 1e-6 else y.orthogonal().normalized()
            return Matrix((y.cross(z), y, z)).transposed()
        def put(part, R, at): W[part] = Matrix.Translation(at) @ R.to_4x4() @ Matrix.Translation(-V(J[part][2]))

        lh = V(h['lh']) if 'lh' in h else V(h['rh']) + d * w['off']
        ld = V(h.get('ld', (0, -.1, -1))).normalized() if 'lh' in h else d
        l1, l2 = SHY - ELY, ELY - WRY
        for S, x, g, ax in (('Right', 1, V(h['rh']), d), ('Left', -1, lh, ld)):
            sh = W['UpperTorso'] @ V((x * shx, SHY, 0)); fore = V((0, -1, 0))
            E_ = h.get('e') if (S == 'Right' or 'lh' not in h) else h.get('le')
            pole = V(P.get(S[0], (x * .65, -.25, .9)))
            for _ in range(12):
                up = -fore if E_ is None else -V(E_); up = up - ax * up.dot(ax)
                up = up.normalized() if up.length > .15 else V((0, 0, 1))
                wr = g + up * reach; s0, el, wr, over = ik(sh, wr, l1, l2, pole); fore = (wr - el).normalized()
            miss = max(miss, over); fz = lambda v: V((0, 0, 1)) if abs(v.normalized().z) < .8 else V((0, 1, 0))
            put(S + 'UpperArm', frame(s0 - el, fz(s0 - el)), s0); put(S + 'LowerArm', frame(el - wr, fz(el - wr)), el); put(S + 'Hand', frame(up, -ax), wr)
        for S, x, deg in (('Right', 1, -6), ('Left', -1, 6)):
            R = Matrix.Rotation(math.radians(deg), 3, 'X') @ Matrix.Rotation(math.radians(x * 2), 3, 'Z')
            put(S + 'UpperLeg', R, V(J[S + 'UpperLeg'][2])); W[S + 'LowerLeg'] = W[S + 'UpperLeg'].copy()
            put(S + 'Foot', Matrix.Identity(3), W[S + 'LowerLeg'] @ V(J[S + 'Foot'][2]))
        return W, W['RightHand'] @ Matrix.Translation((shx, GRIP_Y, 0)), miss
    return solve

def _build(tier, height, build_fn, out):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.unit_settings.scale_length = 1.0
    k = height / RIG_H; C = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    b = Builder(tier); build_fn(b)

    T = f'{OUT}/textures_skeleton/Skeleton_'
    m = bpy.data.materials.new('Skeleton'); m.use_nodes = True; nt = m.node_tree; bsdf = nt.nodes['Principled BSDF']; ln = nt.links.new
    def img(tag, nc):
        i = nt.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(f'{T}{tag}.png')
        i.image.colorspace_settings.name = 'Non-Color' if nc else 'sRGB'; return i
    ln(img('Color', 0).outputs[0], bsdf.inputs['Base Color'])
    sep = nt.nodes.new('ShaderNodeSeparateColor'); ln(img('ORM', 1).outputs[0], sep.inputs[0])
    ln(sep.outputs[1], bsdf.inputs['Roughness']); ln(sep.outputs[2], bsdf.inputs['Metallic'])
    nrm = nt.nodes.new('ShaderNodeNormalMap'); ln(img('Normal', 1).outputs[0], nrm.inputs['Color']); ln(nrm.outputs[0], bsdf.inputs['Normal'])

    gm = bpy.data.materials.new('Glow'); gm.use_nodes = True; eg = gm.node_tree.nodes['Principled BSDF']
    eg.inputs['Base Color'].default_value = eg.inputs['Emission Color'].default_value = GLOW_COL
    eg.inputs['Emission Strength'].default_value = 2.4

    fold = lambda t: abs((t / 1.4) % 2 - 1) * .90 + .05; objs = {}; info = {}
    for (part, kind), chunks in b.g.items():
        bm = bmesh.new(); ul = bm.loops.layers.uv.new('UVMap')
        for ch in chunks:
            t = bmesh.new(); vv = [t.verts.new(p) for p in ch['vs']]; created = []
            for fi, f in enumerate(ch['fs']):
                try: created.append((t.faces.new([vv[i] for i in f]), fi))
                except ValueError: pass
            bmesh.ops.recalc_face_normals(t, faces=t.faces)
            r_box = ch['rect'] or (mat_rect(ch['mat']) if ch['mat'] != 'glow' else (0, 0, 0.1, 0.1))
            seed = (sum(ch['vs'][0]) * 0.61) % 3; mp = {}
            for face, fi in created:
                n = face.normal; ax = max(range(3), key=lambda i: abs(n[i])); u_ax, v_ax = [(2, 1), (0, 2), (0, 1)][ax]
                nf = bm.faces.new([mp[v] if v in mp else mp.setdefault(v, bm.verts.new(v.co)) for v in face.verts])
                if ch['uvs'] is not None:
                    for lp, uv in zip(nf.loops, ch['uvs'][fi]): lp[ul].uv = uv
                else:
                    for lp in nf.loops:
                        p = lp.vert.co
                        lp[ul].uv = (mix(r_box[0], r_box[2], fold(p[u_ax] + seed)), mix(r_box[1], r_box[3], fold(p[v_ax] + seed * 0.7)))
            t.free()
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.triangulate(bm, faces=bm.faces)
        for e in bm.edges: e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < math.radians(32)
        for f in bm.faces: f.smooth = True
        bm.transform(C @ Matrix.Scale(k, 4))
        name = (part if not part.startswith('W:') else 'Wpn_' + part[2:]) + ('_Glow' if kind == 'glow' else '')
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(gm if kind == 'glow' else m)
        o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); objs[name] = (o, part)
        P = [C.inverted() @ v.co for v in me.vertices]
        lo = [min(p[i] for p in P) for i in range(3)]; hi = [max(p[i] for p in P) for i in range(3)]
        info[name] = dict(tris=len(me.polygons), size=[round(hi[i] - lo[i], 4) for i in range(3)], center=[round((lo[i] + hi[i]) / 2, 4) for i in range(3)])

    body_tris = sum(v['tris'] for n, v in info.items() if not n.startswith('Wpn_'))
    print('TRIS badan', body_tris, {n: v['tris'] for n, v in info.items()})
    print('TINGGI (tanpa senjata)', round(max(v['center'][1] + v['size'][1] / 2 for n, v in info.items() if not n.startswith('Wpn_')), 2),
          'KAKI', round(min(v['center'][1] - v['size'][1] / 2 for n, v in info.items() if not n.startswith('Wpn_')), 3))

    exec(compile(open(f'{HERE}/zfight.py', encoding='utf8').read(), 'zfight.py', 'exec'), globals()); bpy.context.view_layer.update()
    bad = 0
    for G in [[o for n, (o, p) in objs.items() if not p.startswith('W:')]] + [[o for n, (o, p) in objs.items() if p == 'W:' + w + q] for w in b.weapons for q in ('', '_Off')]:
        if not G: continue
        r = zfind(G, gap=0.02); bad += len(r)
        for q in r[:8]: print('ZFIGHT', q)
    print('ZFIGHT total', bad)

    J = make_joints(tier); solve = make_solver(tier, J); S = Matrix.Scale(k, 4); poses = {}
    for w, d in b.weapons.items():
        W, G, miss = solve(d); D = {}
        for p, (jn, par, at) in J.items():
            A = W[par].inverted() @ W[p]; JM = Matrix.Translation(-V(at)) @ A @ Matrix.Translation(V(at))
            D[jn] = [round(x, 5) for x in (*(JM.translation * k), *[JM[i][j] for i in range(3) for j in range(3)])]
        poses[w] = D
        low = min((C.inverted() @ (C @ S @ G @ S.inverted() @ C.inverted() @ v.co))[1] for n, (o, p) in objs.items() if p == 'W:' + w for v in o.data.vertices)
        print('SENJATA', w, 'lengan lepas', round(miss, 2), 'titik terendah', round(low, 2))

    json.dump(dict(
        tier=tier, height=height, k=k, meshes=info,
        joints={p: [j, par, [round(c * k, 5) for c in at]] for p, (j, par, at) in J.items()},
        root=[0, round(3.00 * k, 5), 0], grip=[round(c * k, 5) for c in (b.shx, GRIP_Y, 0)],
        weapons={w: dict(hold=d['hold'], off=d['off'] and round(d['off'] * k, 4), pose=poses[w]) for w, d in b.weapons.items()},
    ), open(f'{OUT}/Skeleton_{tier}.json', 'w'), indent=1)

    F = Matrix.Rotation(math.pi, 4, 'Z')
    for o, _ in objs.values(): o.matrix_world = F
    bpy.context.view_layer.update(); bpy.ops.export_scene.gltf(filepath=f'{OUT}/Skeleton_{tier}.glb', export_format='GLB', export_apply=True)
    for o, _ in objs.values(): o.matrix_world = Matrix()
    bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/Skeleton_{tier}.blend')

    sc.render.engine = 'BLENDER_EEVEE'; sc.view_settings.view_transform = 'Standard'
    w_bg = bpy.data.worlds.new('w'); sc.world = w_bg; w_bg.use_nodes = True
    w_bg.node_tree.nodes['Background'].inputs[0].default_value = (.62, .72, .82, 1); w_bg.node_tree.nodes['Background'].inputs[1].default_value = .82
    for rot, en, col in (((.70, .32, .48), 2.5, (1, .96, .88)), ((-.85, -.5, 0), .85, (.75, .88, 1))):
        l = bpy.data.lights.new('s', 'SUN'); l.energy = en; l.color = col; o = bpy.data.objects.new('s', l); o.rotation_euler = rot; sc.collection.objects.link(o)
    bpy.ops.mesh.primitive_plane_add(size=200); g = bpy.context.object; gm2 = bpy.data.materials.new('g'); gm2.use_nodes = True
    gm2.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.44, .42, .38, 1); gm2.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1; gm2.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0; g.data.materials.append(gm2)
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; h = height
    def shot(name, wname, pos, tgt, size=(800, 1000), lens=60):
        W, G, _ = solve(b.weapons.get(wname)); GL = W['LeftHand'] @ Matrix.Translation((-b.shx, GRIP_Y, 0))
        for n, (o, p) in objs.items():
            wp = p.startswith('W:'); o.hide_render = (p not in (f'W:{wname}', f'W:{wname}_Off')) if wp else False
            o.matrix_world = C @ S @ (GL if p.endswith('_Off') else G if wp else W[p]) @ S.inverted() @ C.inverted()
        P, Q = [C @ V(v) for v in (pos, tgt)]; cam.location = P; cam.rotation_euler = (Q - P).to_track_quat('-Z', 'Y').to_euler()
        cam.data.lens = lens; sc.render.resolution_x, sc.render.resolution_y = size; sc.render.filepath = f'{out}/{tier}_{name}.png'; bpy.ops.render.render(write_still=True)
    ws = list(b.weapons); t = (0, h * .54, 0)
    shot('front', None, (0, h * .58, -h * 2.55), t); shot('back', None, (h * 1.05, h * .80, h * 2.35), t); shot('face', None, (-h * .24, h * .92, -h * .85), (0, h * .86, 0), (760, 760))
    for i, wname in enumerate(ws): shot(f'hold{i + 1}', wname, (-h * 1.25, h * .78, -h * 2.15), (h * .10, h * .54, 0), (960, 960), 52)

def _sheet(tier, out):
    from PIL import Image
    f = sorted(q for q in os.listdir(out) if q.startswith(tier + '_') and q.endswith('.png') and 'sheet' not in q)
    A = [Image.open(f'{out}/{n}').convert('RGB') for n in f]; A = [a.resize((round(a.width * 600 / a.height), 600)) for a in A]; R = [[]]
    for a in A:
        if sum(b.width for b in R[-1]) + a.width > 2400: R.append([])
        R[-1].append(a)
    im = Image.new('RGB', (max(sum(b.width for b in r) for r in R), 600 * len(R)))
    for j, r in enumerate(R):
        x = 0
        for a in r: im.paste(a, (x, 600 * j)); x += a.width
    im.save(f'{out}/{tier}_sheet.png'); print('LEMBAR', f'{out}/{tier}_sheet.png', f)

def run(tier, height, build_fn):
    if bpy: return _build(tier, height, build_fn, sys.argv[sys.argv.index('--') + 1])
    import msvcrt; out = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else tempfile.mkdtemp(); os.makedirs(out, exist_ok=True)
    for q in os.listdir(out):
        if q.startswith(tier + '_'): os.remove(f'{out}/{q}')
    lock = None
    while lock is None:
        for i in (0, 1):
            fh = open(f'{tempfile.gettempdir()}/skeleton_blender_{i}.lock', 'w')
            try: msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1); lock = fh; break
            except OSError: fh.close()
        else: time.sleep(1)
    r = subprocess.run([r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe', '--background', '--python-exit-code', '1', '--python', os.path.abspath(sys.argv[0]), '--', out], capture_output=True, text=True, encoding='utf8', errors='replace'); lock.close()
    print('\n'.join(q for q in r.stdout.splitlines() if q.split(' ')[0] in ('TRIS', 'TINGGI', 'ZFIGHT', 'SENJATA')))
    if r.returncode: print(r.stdout[-1500:], r.stderr[-3000:]); sys.exit(1)
    _sheet(tier, out)
