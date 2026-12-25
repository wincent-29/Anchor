"""Kit bersama model Drowned d1-d4 (R15) — gaya Blocky Roblox / Arcane Odyssey:
- Badan R15 Blocky Roblox tajam berbevel tipis (sedikit lebih kekar & membungkuk dibanding Pirate, d3 ramping), tanpa jari organik & tanpa hidung/bibir 3D bulat.
- Kepala silinder klasik Roblox + Face Decal 2D ramah anak + mata biru-toska menyala (_Glow Neon).
- Pakaian dasar UV 2D + aksesori 3D faceted (rumput laut, teritip, papan lambung, tudung tajam, mahkota karang, cangkang bahu, mantel laksamana A-line, tiang lentera).
- 100% kompatibel dengan enemy_luau.py & EnemyRigs.luau.
"""
import json, math, os, random, subprocess, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.normpath(HERE + '/..')

try:
    import bpy, bmesh
    from mathutils import Vector as V, Matrix
except ImportError:
    bpy = None
    V = lambda x: x

from drowned_tex import NAMES, MATERIALS, mat_rect, face_rect, outfit_rects

RIG_H = 5.20
HR = 0.58
SHY, ELY, WRY, GRIP_Y = 3.80, 3.16, 2.34, 2.16
HIP_Y, KNEE_Y, ANKLE_Y = 2.00, 1.14, 0.30
TAU = 2 * math.pi
GLOW_COL = (0.28, 0.84, 0.86, 1.0)

# Proporsi R15 blocky khas Drowned: d1-d2 kekar, d3 pemburu palung ramping, d4 miniboss gagah
WIDTH = dict(d1=0.98, d2=1.06, d3=0.88, d4=1.08)
LEAN = dict(d1=9, d2=11, d3=10, d4=10)

mix = lambda a, b, t: a + (b - a) * t

def sm(R, sub=2):
    Q = [R[0]] + list(R) + [R[-1]]
    o = []
    for i in range(1, len(Q) - 2):
        for j in range(sub):
            t = j / sub
            o.append(tuple(
                (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) / 2
                for a, b, c, d in zip(*Q[i - 1:i + 3])
            ))
    return o + [tuple(R[-1])]

smooth = lambda P, sub=2: [V(p) for p in sm([tuple(p) for p in P], sub)]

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
        s.w = WIDTH[tier]
        s.shx = 1.49 * s.w
        s.hix = 0.54 * s.w
        s.tw = 2.00 * s.w
        s.td = 1.02 * s.w
        s.lw = 0.94 * s.w
        s.g = {}
        s.weapons = {}
        s.force = None

    def only(s, part): s.force = part
    def _part(s, part): return s.force or part

    def add_mesh(s, vs, fs, mat, part, uvs=None, rect=None, solid=0, smooth_angle=34):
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

    def r15_brick(s, cx, y0, y1, sx, sz, part, uv_mode, y_span, bevel=0.042):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        ym, sy = (y0 + y1) / 2, y1 - y0
        for v in bm.verts:
            v.co = V((cx + v.co.x * sx, ym + v.co.y * sy, v.co.z * sz))
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bevel, sx * .15, sy * .15, sz * .15), segments=1, affect='EDGES', clamp_overlap=True)
        bm.verts.ensure_lookup_table()
        vs = [v.co.copy() for v in bm.verts]
        fs, uvs = [], []
        is_dict = isinstance(uv_mode, dict)
        ya, yb = y_span
        for f in bm.faces:
            fs.append(tuple(v.index for v in f.verts))
            n = f.normal
            if is_dict:
                if abs(n.z) >= abs(n.x) and abs(n.z) >= abs(n.y):
                    r = uv_mode['front'] if n.z < 0 else uv_mode['back']
                    fuv = [(mix(r[0], r[2], max(0, min(1, ((cx + sx / 2 - v.co.x) / sx) if n.z < 0 else ((v.co.x - (cx - sx / 2)) / sx)))),
                            mix(r[1], r[3], max(0, min(1, (v.co.y - ya) / (yb - ya))))) for v in f.verts]
                elif abs(n.x) >= abs(n.y):
                    r = uv_mode['side']
                    fuv = [(mix(r[0], r[2], max(0, min(1, (v.co.z + sz / 2) / sz))),
                            mix(r[1], r[3], max(0, min(1, (v.co.y - ya) / (yb - ya))))) for v in f.verts]
                else:
                    r = uv_mode['side']
                    v_edge = 0.96 if n.y > 0 else 0.04
                    fuv = [(mix(r[0], r[2], 0.5), mix(r[1], r[3], v_edge)) for _ in f.verts]
            else:
                r = uv_mode
                fuv = []
                for v in f.verts:
                    u_loc = (v.co.x - (cx - sx / 2)) / sx if (abs(n.z) >= abs(n.x) and abs(n.z) >= abs(n.y)) else ((v.co.z + sz / 2) / sz if abs(n.x) >= abs(n.y) else 0.5)
                    v_loc = (v.co.y - ya) / (yb - ya)
                    fuv.append((mix(r[0], r[2], max(0, min(1, u_loc))), mix(r[1], r[3], max(0, min(1, v_loc)))))
            uvs.append(fuv)
        bm.free()
        s.add_mesh(vs, fs, 'skin', part, uvs=uvs, smooth_angle=25)

    def roblox_head(s, skin_mat):
        prof = [
            (4.04, 0.24), (4.06, 0.42), (4.11, 0.53), (4.18, HR),
            (4.36, HR), (4.62, HR), (4.88, HR), (5.06, HR),
            (5.13, 0.53), (5.18, 0.42), (5.20, 0.24)
        ]
        N = 32
        ang_list = [(-math.pi + TAU * i / N) for i in range(N)]
        vs = [V((-r * math.sin(a), y, -r * math.cos(a))) for y, r in prof for a in ang_list]
        bot_c = len(vs); vs.append(V((0, 4.04, 0)))
        top_c = len(vs); vs.append(V((0, 5.20, 0)))

        frect = face_rect(s.tier)
        srect = mat_rect(skin_mat)
        face_half = math.radians(44)
        fy0, fy1 = 4.18, 5.06
        fs, uvs = [], []

        def is_face_quad(j, i):
            if prof[j][0] < fy0 - 1e-4 or prof[j + 1][0] > fy1 + 1e-4 or i == N - 1:
                return False
            return ang_list[i] >= -face_half - 1e-4 and ang_list[i + 1] <= face_half + 1e-4

        su, sv = (srect[0] + srect[2]) * 0.5, (srect[1] + srect[3]) * 0.5
        for j in range(len(prof) - 1):
            for i in range(N):
                ni = (i + 1) % N
                q = (j * N + i, j * N + ni, (j + 1) * N + ni, (j + 1) * N + i)
                fs.append(q)
                if is_face_quad(j, i):
                    fuv = []
                    for vi in q:
                        p = vs[vi]
                        a = math.atan2(-p.x, -p.z)
                        fuv.append((mix(frect[0], frect[2], max(0, min(1, (a + face_half) / (2 * face_half)))),
                                    mix(frect[1], frect[3], max(0, min(1, (p.y - fy0) / (fy1 - fy0))))))
                    uvs.append(fuv)
                else:
                    uvs.append([(su, sv)] * 4)
        top_row = (len(prof) - 1) * N
        for i in range(N):
            ni = (i + 1) % N
            fs.append((bot_c, ni, i)); uvs.append([(su, sv)] * 3)
            fs.append((top_c, top_row + i, top_row + ni)); uvs.append([(su, sv)] * 3)
        s.add_mesh(vs, fs, skin_mat, 'Head', uvs=uvs, smooth_angle=55)

        # Titik mata _Glow Neon tipis tepat di posisi pupil Face Decal (menyalakan mata di kabut — ciri The Fog!)
        for sx in (-1, 1):
            a = math.radians(sx * 17.5)
            cx, cz = -math.sin(a) * (HR + 0.025), -math.cos(a) * (HR + 0.025)
            s.orb((cx, 4.67, cz), 0.055 if s.tier != 'd3' else 0.048, 'glow', 'Head', n=8)

    def rings(s, R, mat, part, caps=(True, True), closed=True, solid=0, rect=None, smooth_angle=34):
        n = len(R[0]); vs = [V(p) for r in R for p in r]; m = n if closed else n - 1
        fs = [(j * n + i, j * n + (i + 1) % n, j * n + n + (i + 1) % n, j * n + n + i) for j in range(len(R) - 1) for i in range(m)]
        if caps[0] and closed: fs.append(tuple(range(n - 1, -1, -1)))
        if caps[1] and closed: fs.append(tuple(range((len(R) - 1) * n, len(R) * n)))
        s.add_mesh(vs, fs, mat, part, rect=rect, solid=solid, smooth_angle=smooth_angle)

    def sheet(s, G, mat, part, solid=0.048, rect=None, smooth_angle=30):
        n = len(G[0]); vs = [V(p) for r in G for p in r]
        fs = [(j * n + i, j * n + i + 1, j * n + n + i + 1, j * n + n + i) for j in range(len(G) - 1) for i in range(n - 1)]
        s.add_mesh(vs, fs, mat, part, rect=rect, solid=solid, smooth_angle=smooth_angle)

    def sheet_uv(s, G, part, rect, solid=0.048, smooth_angle=28):
        nr, nc = len(G), len(G[0])
        vs_mid = [V(p) for r in G for p in r]
        fs_mid = [(j * nc + i, j * nc + i + 1, j * nc + nc + i + 1, j * nc + nc + i) for j in range(nr - 1) for i in range(nc - 1)]
        vs, fs = thick(vs_mid, fs_mid, solid)
        o = len(vs_mid); uvs = []
        for f in fs:
            uvs.append([(mix(rect[0], rect[2], (vi if vi < o else vi - o) % nc / max(1, nc - 1)),
                         mix(rect[1], rect[3], 1.0 - (vi if vi < o else vi - o) // nc / max(1, nr - 1))) for vi in f])
        s.add_mesh(vs, fs, 'coat', part, uvs=uvs, smooth_angle=smooth_angle)

    def lathe(s, p, q, prof, mat, part, n=10):
        p, q = V(p), V(q); a = (q - p).normalized()
        u = V((0, 0, 1)) if abs(a.z) < .9 else V((1, 0, 0))
        x = a.cross(u).normalized(); u = x.cross(a)
        s.rings([[p + a * d + (x * math.cos(t) + u * math.sin(t)) * r for t in [TAU * i / n for i in range(n)]] for d, r in prof], mat, part)

    def rod(s, p, q, r, mat, part, n=8, r2=None):
        s.lathe(p, q, [(0, r), ((V(q) - V(p)).length, r if r2 is None else r2)], mat, part, n)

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
        s.rings(R, mat, part, smooth_angle=25)

    def plate(s, pts, th, mat, part):
        P = [V(p) for p in pts]; n = V((0, 0, 0))
        for i in range(1, len(P) - 1): n = n + (P[i] - P[0]).cross(P[i + 1] - P[0])
        n = n.normalized() * (th / 2) if n.length > 1e-6 else V((0, 0, th / 2))
        s.rings([[p - n for p in P], [p + n for p in P]], mat, part, smooth_angle=24)

    def orb(s, c, r, mat, part, n=8):
        c = V(c)
        s.rings([[c + V((r * math.sin(q) * math.cos(t), r * math.cos(q), r * math.sin(q) * math.sin(t))) for t in [TAU * i / n for i in range(n)]] for q in [math.pi * (.08 + .84 * j / 5) for j in range(6)]], mat, part)

# ---------- 1. Badan Blocky R15 Drowned
def build_body(b, skin='skin', ear_fins=True, arm_fins=True):
    rects = outfit_rects(b.tier)
    t_uv = dict(front=rects['front'], back=rects['back'], side=rects['side'])
    b.r15_brick(0, 2.005, 2.50, b.tw, b.td, 'LowerTorso', t_uv, (2.00, 4.00))
    b.r15_brick(0, 2.505, 4.00, b.tw, b.td, 'UpperTorso', t_uv, (2.00, 4.00))
    b.lathe((0, 3.96, 0), (0, 4.14, 0), [(0, 0.27), (0.18, 0.27)], skin, 'UpperTorso', 12)
    b.roblox_head(skin)
    for side, sx in (('Right', 1), ('Left', -1)):
        X = sx * b.shx
        b.r15_brick(X, 3.165, 4.00, b.lw, b.lw, side + 'UpperArm', rects['arm'], (2.00, 4.00))
        b.r15_brick(X, 2.345, 3.16, b.lw, b.lw, side + 'LowerArm', rects['arm'], (2.00, 4.00))
        b.r15_brick(X, 2.00, 2.34, b.lw, b.lw, side + 'Hand', rects['arm'], (2.00, 4.00))
        if arm_fins:
            # Sirip siku segitiga tajam berfaset (gaya Roblox/AO, bukan selaput organik)
            b.plate([(X, 3.10, b.lw / 2 + 0.02), (X, 2.98, b.lw / 2 + 0.34), (X, 2.74, b.lw / 2 + 0.24), (X, 2.52, b.lw / 2 + 0.02)], 0.055, 'abyssd' if skin == 'abyss' else 'skind', side + 'LowerArm')
    for side, sx in (('Right', 1), ('Left', -1)):
        X = sx * b.hix
        b.r15_brick(X, 1.14, 2.00, b.lw, b.lw, side + 'UpperLeg', rects['leg'], (0.00, 2.00))
        b.r15_brick(X, 0.305, 1.135, b.lw, b.lw, side + 'LowerLeg', rects['leg'], (0.00, 2.00))
        b.r15_brick(X, 0.00, 0.30, b.lw, b.lw, side + 'Foot', rects['leg'], (0.00, 2.00))
    if ear_fins:
        for sx in (-1, 1):
            b.plate([
                (sx * (HR - 0.02), 4.46, 0.04), (sx * (HR + 0.26), 4.44, 0.16),
                (sx * (HR + 0.18), 4.62, 0.12), (sx * (HR + 0.30), 4.78, 0.18),
                (sx * (HR + 0.14), 4.90, 0.10), (sx * (HR - 0.02), 4.86, 0.04)
            ], 0.048, 'skind', 'Head')

# ---------- 2. Aksesori Faceted Drowned (rumput laut, teritip, karang, tudung, mantel)
def blade_clump(b, pts, widths, th, mat, part='Head'):
    pts = [V(p) for p in pts]; R = []; n = len(pts) - 1
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, n)] - pts[max(i - 1, 0)]).normalized()
        out = V((p.x, 0, p.z))
        out = out.normalized() if out.length > 0.05 else V((0, 0, 1))
        side = d.cross(out); side = side.normalized() if side.length > 0.05 else V((1, 0, 0))
        out = side.cross(d).normalized()
        w = widths[i]; t = th[i] if isinstance(th, (list, tuple)) else th * (1 - 0.7 * (i / n))
        R.append([p + side * w, p + out * t, p - side * w, p - out * t * 0.55])
    b.rings(R, mat, part, smooth_angle=26)

def kelp_hair(b, back_len=0.62, bangs=True, has_cap=True):
    if has_cap:
        R_cap = HR + 0.048
        rows = [[V((-R_cap * rm * math.sin(TAU * i / 16), y + (0.07 * max(0, -math.cos(TAU * i / 16)) if y < 5.14 else 0), -R_cap * rm * math.cos(TAU * i / 16) + 0.02)) for i in range(16)]
                for y, rm in ((4.98, 1.00), (5.12, 1.02), (5.20, 0.86), (5.26, 0.48))]
        b.rings(rows, 'kelp', 'Head', smooth_angle=30)
    angles_deg = [180, 154, -154, 128, -128, 102, -102]
    for idx, deg in enumerate(angles_deg):
        a = math.radians(deg); ux, uz = -math.sin(a), -math.cos(a)
        L = back_len * (1.05 if abs(deg) > 130 else 0.78)
        w0 = 0.22 if abs(deg) > 130 else 0.17
        pts = [(ux * (HR + 0.03), 5.02, uz * (HR + 0.03)), (ux * (HR + 0.08), 5.02 - L * 0.38, uz * (HR + 0.08)),
               (ux * (HR + 0.11), 5.02 - L * 0.74, uz * (HR + 0.11)), (ux * (HR + 0.14), 5.02 - L, uz * (HR + 0.14))]
        blade_clump(b, pts, [w0 * 0.85, w0 * 1.05, w0 * 0.72, 0.02], [0.055, 0.07, 0.045, 0.015], 'kelpl' if idx % 3 == 1 else 'kelp', 'Head')
    if bangs:
        for sx, ang0, L, w in ((-1, -30, 0.34, 0.14), (-1, -8, 0.26, 0.12), (1, 22, 0.30, 0.13)):
            a0, a1 = math.radians(ang0), math.radians(ang0 + sx * 14)
            pts = [(-math.sin(a0) * (HR + 0.03), 5.10, -math.cos(a0) * (HR + 0.03)),
                   (-math.sin((a0 + a1) / 2) * (HR + 0.075), 5.10 - L * 0.5, -math.cos((a0 + a1) / 2) * (HR + 0.075)),
                   (-math.sin(a1) * (HR + 0.085), 5.10 - L, -math.cos(a1) * (HR + 0.085))]
            blade_clump(b, pts, [w * 0.8, w * 0.9, 0.018], [0.045, 0.055, 0.015], 'kelpl' if sx > 0 else 'kelp', 'Head')

def kelp_beard(b, length=0.68):
    # Jenggot rumput laut faceted tajam mulai di bawah mulut (y=4.30) agar mata menyala & taring tetap terbaca jelas!
    for i, (dx, L, m) in enumerate(((-0.30, length * 0.65, 'kelp'), (-0.15, length * 0.92, 'kelpl'), (0.0, length, 'kelp'), (0.15, length * 0.88, 'kelpl'), (0.30, length * 0.62, 'kelp'))):
        z0 = -math.sqrt(max(HR * HR - dx * dx, 0.04)) - 0.05
        pts = [(dx, 4.30, z0), (dx * 0.96, 4.30 - L * 0.42, z0 - 0.08), (dx * 0.85, 4.30 - L * 0.78, z0 - 0.07), (dx * 0.68, 4.30 - L, z0 - 0.02)]
        blade_clump(b, pts, [0.14, 0.16, 0.12, 0.02], [0.055, 0.065, 0.045, 0.015], m, 'Head')

def barnacle(b, pos, normal, r, L=None, part='UpperTorso'):
    p, u = V(pos), V(normal).normalized()
    L = L or r * 1.15
    b.lathe(p - u * 0.03, p + u * L, [(0, r), (L * 0.6, r * 0.78), (L + 0.03, r * 0.48)], 'barn', part, 6)
    b.lathe(p + u * (L - 0.01), p + u * (L + 0.015), [(0, r * 0.30), (0.025, r * 0.28)], 'dark', part, 6)

def rope_belt(b, y=2.24, out=0.06, part='LowerTorso'):
    hw, hd = b.tw / 2 + out, b.td / 2 + out
    k = 0.07
    ring = [(-hw + k, -hd), (hw - k, -hd), (hw, -hd + k), (hw, hd - k), (hw - k, hd), (-hw + k, hd), (-hw, hd - k), (-hw, -hd + k)]
    b.rings([[(x, y - 0.11, z) for x, z in ring], [(x, y + 0.11, z) for x, z in ring]], 'rope', part, smooth_angle=28)
    # Simpul & 2 ujung tali di depan kiri
    x0, z0 = -0.34, -hd - 0.06
    b.box((x0 - 0.08, y, z0), (x0 + 0.08, y, z0), 0.14, 0.14, 'rope', part)
    for dx, L in ((-0.07, 0.50), (0.08, 0.36)):
        blade_clump(b, [(x0, y, z0), (x0 + dx, y - L * 0.5, z0 - 0.03), (x0 + dx * 1.4, y - L, z0 - 0.01)], [0.06, 0.055, 0.02], [0.04, 0.035, 0.015], 'rope', part)

def diagonal_strap(b, mat, out=0.095, w=0.17, dir_sign=1):
    hw, hd = b.tw / 2 + out, b.td / 2 + out
    for z_sign in (-1, 1):
        z = z_sign * hd
        b.box((dir_sign * hw * 0.72, 4.02, z), (-dir_sign * hw * 0.96, 2.58, z), w, 0.048, mat, 'UpperTorso', up=(0, 0, z_sign))
    b.box((dir_sign * hw * 0.72, 4.04, -hd), (dir_sign * hw * 0.72, 4.04, hd), w, 0.048, mat, 'UpperTorso', up=(0, 1, 0))
    b.box((-dir_sign * hw, 2.58, -hd), (-dir_sign * hw, 2.58, hd), w, 0.048, mat, 'UpperTorso', up=(-dir_sign, 0, 0))

def torn_skirt(b, mat, y0=2.30, hem_y=1.35, out=0.07, flare=0.16):
    # Kain layar/rok sobek tajam di depan & belakang pinggul (faceted, bebas z-fight)
    hw, hd = b.tw / 2 + out, b.td / 2 + out
    cut = (0.0, 0.24, 0.06, 0.30, 0.10, 0.22, 0.04)
    for z_sign in (-1, 1):
        G = []
        for j, (y, fl) in enumerate(((y0, 0.0), (mix(y0, hem_y, 0.5), flare * 0.45), (hem_y, flare))):
            w = hw * 0.86 + fl * 0.5
            z = z_sign * (hd + fl)
            G.append([V((mix(-w, w, i / 6), y + (cut[i] if j == 2 else 0), z + z_sign * 0.03 * ((i % 2) * 2 - 1) * (j / 2))) for i in range(7)])
        b.sheet(G, mat, 'LowerTorso', solid=0.045, smooth_angle=24)

def open_coat(b, mat, collar_h=0.40, hem_y=0.76, flare=0.28):
    hw, hd = b.tw / 2 + 0.068, b.td / 2 + 0.068
    gap_front = b.tw * 0.25
    c_rect = outfit_rects(b.tier)['coat']
    def ring_pts(y, fl, ox):
        w, d = hw + fl, hd + fl * 0.85
        return [V((ox, y, -d)), V((w, y, -d * 0.92)), V((w, y, d * 0.92)), V((0, y, d + fl * 0.2)), V((-w, y, d * 0.92)), V((-w, y, -d * 0.92)), V((-ox, y, -d))]
    b.sheet([ring_pts(4.00, 0.0, gap_front), ring_pts(3.30, 0.01, gap_front * 0.92), ring_pts(2.54, 0.02, gap_front * 0.95)], mat, 'UpperTorso', solid=0.055, smooth_angle=24)
    cut = (0.0, 0.18, 0.06, 0.24)
    for sx in (1, -1):
        G_lo = []
        for j, (y, fl) in enumerate(((2.50, 0.02), (mix(2.50, hem_y, 0.5), flare * 0.48), (hem_y, flare))):
            w, d = hw + fl, hd + fl * 0.85
            ox = gap_front * (0.95 + 0.35 * (j / 2))
            row = [V((sx * ox, y + (cut[0] if j == 2 else 0), -d)), V((sx * w, y + (cut[1] if j == 2 else 0), -d * 0.90)),
                   V((sx * w, y + (cut[2] if j == 2 else 0), d * 0.88)), V((sx * 0.14, y + (cut[3] if j == 2 else 0), d + fl * 0.22))]
            G_lo.append(row if sx > 0 else row[::-1])
        b.sheet_uv(G_lo, 'LowerTorso', c_rect, solid=0.055, smooth_angle=24)
    if collar_h > 0:
        G_col = [[V((rx * math.sin(math.radians(a)), y, rz * math.cos(math.radians(a)) + 0.08)) for a in (-110, -70, -30, 0, 30, 70, 110)]
                 for y, rx, rz in ((3.98, 0.50, 0.40), (3.98 + collar_h, 0.68, 0.58))]
        b.sheet(G_col, mat, 'UpperTorso', solid=0.05, smooth_angle=24)
    for sx in (-1, 1):
        lap = [[V((sx * gap_front, 4.00, -hd - 0.04)), V((sx * (gap_front + 0.30), 3.92, -hd - 0.05))],
               [V((sx * gap_front * 0.96, 3.60, -hd - 0.05)), V((sx * (gap_front + 0.38), 3.62, -hd - 0.06))],
               [V((sx * gap_front * 0.92, 3.16, -hd - 0.04)), V((sx * (gap_front + 0.10), 3.18, -hd - 0.04))]]
        b.sheet(lap, mat, 'UpperTorso', solid=0.045, smooth_angle=24)
        b.box(lap[0][1], lap[1][1], 0.045, 0.045, 'brass', 'UpperTorso')
        b.box(lap[1][1], lap[2][1], 0.045, 0.045, 'brass', 'UpperTorso')

# ---------- 3. Alat Senjata
def weapon_tools(b):
    g = V((0, 0, 0)); d = V((0, 0, -1)); e = V((0, -1, 0)); s = d.cross(e)
    p = lambda a, b_=0, c=0: g + d * a + e * b_ + s * c
    W = b._part('wpn')
    def coil(a0, a1, r, n=6, m='rope'):
        h = (a1 - a0) / n
        b.lathe(p(a0), p(a1), [(0, r * .78)] + [q for i in range(n) for q in ((h * (i + .5), r), (h * (i + 1), r * .82))], m, W, 8)
    def plate2d(out, th, m):
        b.plate([p(a, b_) for a, b_ in out], th, m, W)
    return p, coil, plate2d, d, e, s, W

# ---------- 4. Rig R15, Solver IK, Z-Fight, Ekspor & Render
HOLDS = {}
THROW = dict(rh=(1.62, 4.78, .08), d=(-.08, .06, -1), lh=(-1.20, 3.45, -1.25), poles=dict(R=(1, -.5, .3), L=(-1, -.5, .3)))

def make_joints(tier):
    w = WIDTH[tier]; shx, hix = 1.49 * w, 0.54 * w
    J = {'LowerTorso': ('Root', 'HumanoidRootPart', (0, 2.00, 0)), 'UpperTorso': ('Waist', 'LowerTorso', (0, 2.50, 0)), 'Head': ('Neck', 'UpperTorso', (0, 4.04, 0))}
    for s, x in (('Left', -1), ('Right', 1)):
        J.update({
            s + 'UpperArm': (s + 'Shoulder', 'UpperTorso', (x * shx, SHY, 0)),
            s + 'LowerArm': (s + 'Elbow', s + 'UpperArm', (x * shx, ELY, 0)),
            s + 'Hand': (s + 'Wrist', s + 'LowerArm', (x * shx, WRY, 0)),
            s + 'UpperLeg': (s + 'Hip', 'LowerTorso', (x * hix, HIP_Y, 0)),
            s + 'LowerLeg': (s + 'Knee', s + 'UpperLeg', (x * hix, KNEE_Y, 0)),
            s + 'Foot': (s + 'Ankle', s + 'LowerLeg', (x * hix, ANKLE_Y, 0)),
        })
    return J

def ik(a, c, l1, l2, pole):
    a, c = V(a), V(c); d = c - a; L = min(d.length, (l1 + l2) * .998); over = max(0.0, d.length - L)
    u = d.normalized() if d.length > 1e-6 else V((0, -1, 0)); a = a + u * over
    f = V(pole); f = f - u * f.dot(u); f = f.normalized() if f.length > 1e-6 else V((0, 0, 1))
    x = (l1 * l1 + L * L - l2 * l2) / max(2 * L, 1e-6)
    return a, a + u * x + f * math.sqrt(max(l1 * l1 - x * x, 0)), c, over

def make_solver(tier, J):
    shx = 1.49 * WIDTH[tier]; lean = math.radians(LEAN[tier]); reach = WRY - GRIP_Y
    def solve(w):
        W = {'HumanoidRootPart': Matrix(), 'LowerTorso': Matrix()}
        waist = V((0, 2.50, 0))
        W['UpperTorso'] = Matrix.Translation(waist) @ Matrix.Rotation(-lean, 4, 'X') @ Matrix.Translation(-waist)
        neck = V((0, 4.04, 0))
        W['Head'] = W['UpperTorso'] @ Matrix.Translation(neck) @ Matrix.Rotation(lean * 0.72, 4, 'X') @ Matrix.Translation(-neck)

        h = HOLDS[w['hold']] if w else dict(rh=(shx + .06, 2.16, -.10), d=(0, -.1, -1), lh=(-shx - .06, 2.16, -.10))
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
            E_ = h.get('e') if S == 'Right' or 'lh' not in h else h.get('le')
            pole = V(P.get(S[0], (x * .7, -.2, .9)))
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

def _build(tier, height, outfit_fn, weapons, out):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.unit_settings.scale_length = 1.0
    k = height / RIG_H; C = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    b = Builder(tier); outfit_fn(b)
    for wname, spec in weapons.items():
        fn, hold, off, *left = spec
        wtag = b.weapon(wname, hold, off); b.only(wtag); fn(b)
        for lfn in left: b.only(wtag + '_Off'); lfn(b)
        b.only(None)

    T = f'{OUT}/textures_drowned/Drowned_'
    m = bpy.data.materials.new('Drowned'); m.use_nodes = True; nt = m.node_tree; bsdf = nt.nodes['Principled BSDF']; ln = nt.links.new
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
        for e in bm.edges: e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < math.radians(34)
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
    ), open(f'{OUT}/Drowned_{tier}.json', 'w'), indent=1)

    F = Matrix.Rotation(math.pi, 4, 'Z')
    for o, _ in objs.values(): o.matrix_world = F
    bpy.context.view_layer.update(); bpy.ops.export_scene.gltf(filepath=f'{OUT}/Drowned_{tier}.glb', export_format='GLB', export_apply=True)
    for o, _ in objs.values(): o.matrix_world = Matrix()
    bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/Drowned_{tier}.blend')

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

def run(tier, height, outfit_fn, weapons):
    if bpy: return _build(tier, height, outfit_fn, weapons, sys.argv[sys.argv.index('--') + 1])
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
