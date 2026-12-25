"""Kit bersama model Pirate d1-d4 (R15) — gaya Blocky Roblox / Arcane Odyssey:
- Proporsi R15 Blocky Roblox asli (torso 2x2x1, lengan & kaki 1x2x1 tajam ber-bevel tipis, kepala silinder klasik 1.16x1.16, tanpa jempol terpisah & tanpa sepatu kotak besar).
- Wajah = Face Decal 2D pada UV depan kepala (tanpa mesh menonjol).
- Pakaian dasar = UV pakaian 2D (Classic Shirt/Pants) + aksesori 3D tajam/faceted (tanpa pauldron cincin berlapis, tanpa pipa berlebihan, rambut & jenggot faceted UGC).
- 100% kompatibel dengan enemy_luau.py & EnemyRigs.luau.
   python pirate_d1.py [folder render]   -> ../Pirate_d1.{blend,glb,json} + lembar render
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

from pirate_tex import NAMES, MATERIALS, mat_rect, face_rect, outfit_rects

RIG_H = 5.20
HR = 0.58           # jari-jari kepala silinder klasik Roblox (diameter 1.16, tinggi 1.16)
HEAD_Y0, HEAD_Y1 = 4.04, 5.20
SHY, ELY, WRY, GRIP_Y = 3.80, 3.16, 2.34, 2.16
HIP_Y, KNEE_Y, ANKLE_Y = 2.00, 1.14, 0.30
TAU = 2 * math.pi
GLOW_COL = (1.0, 0.44, 0.10, 1.0)

# Variasi lebar halus per tier (proporsi ramping-tegap R15/R6 Roblox ala Arcane Odyssey; ukuran besar datang dari skala height)
WIDTH = dict(d1=0.92, d2=0.98, d3=0.90, d4=1.00)
LEAN = dict(d1=4, d2=5, d3=3, d4=4)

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
        if n.length > 1e-9:
            n.normalize()
        for i, a in enumerate(f):
            N[a] = N[a] + n
            b = f[(i + 1) % len(f)]
            E[(a, b)] = 1
    N = [n.normalized() * (t / 2) if n.length > 1e-6 else V((0, t / 2, 0)) for n in N]
    o = len(vs)
    out_vs = [v + n for v, n in zip(vs, N)] + [v - n for v, n in zip(vs, N)]
    out_fs = [tuple(f) for f in fs] + [tuple(o + i for i in f[::-1]) for f in fs]
    out_fs += [(b, a, o + a, o + b) for a, b in E if (b, a) not in E]
    return out_vs, out_fs

# ---------- Pengumpul geometri per bagian R15 dengan dukungan explicit UV per face
class Builder:
    def __init__(s, tier):
        s.tier = tier
        s.w = WIDTH[tier]
        s.shx = 1.49 * s.w
        s.hix = 0.54 * s.w
        s.tw = 2.00 * s.w     # lebar torso
        s.td = 1.00 * s.w     # tebal torso
        s.lw = 0.94 * s.w     # lebar lengan / kaki (celah mikro bersih antar kaki agar cuff bebas z-fight)
        s.g = {}              # (part, kind) -> list of dict(vs, fs, mat, uvs, rect, box_uv)
        s.weapons = {}
        s.force = None

    def only(s, part):
        s.force = part

    def _part(s, part):
        return s.force or part

    def add_mesh(s, vs, fs, mat, part, uvs=None, rect=None, solid=0, smooth_angle=35):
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

    # --- Balok Roblox R15 ber-bevel tajam + explicit UV (Classic Shirt/Pants)
    def r15_brick(s, cx, y0, y1, sx, sz, part, uv_mode, y_span, bevel=0.042):
        # uv_mode: dict(front=rect, back=rect, side=rect) atau satu rect (untuk lengan/kaki)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        ym = (y0 + y1) / 2
        sy = y1 - y0
        for v in bm.verts:
            v.co = V((cx + v.co.x * sx, ym + v.co.y * sy, v.co.z * sz))
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bevel, sx * .15, sy * .15, sz * .15), segments=1, affect='EDGES', clamp_overlap=True)
        bm.verts.ensure_lookup_table()
        vs = [v.co.copy() for v in bm.verts]
        fs = []
        uvs = []
        is_dict = isinstance(uv_mode, dict)
        ya, yb = y_span
        for f in bm.faces:
            idx = [v.index for v in f.verts]
            fs.append(tuple(idx))
            n = f.normal
            if is_dict:
                if abs(n.z) >= abs(n.x) and abs(n.z) >= abs(n.y):
                    r = uv_mode['front'] if n.z < 0 else uv_mode['back']
                    fuv = []
                    for v in f.verts:
                        u_loc = (cx + sx / 2 - v.co.x) / sx if n.z < 0 else (v.co.x - (cx - sx / 2)) / sx
                        v_loc = (v.co.y - ya) / (yb - ya)
                        fuv.append((mix(r[0], r[2], max(0, min(1, u_loc))), mix(r[1], r[3], max(0, min(1, v_loc)))))
                elif abs(n.x) >= abs(n.y):
                    r = uv_mode['side']
                    fuv = []
                    for v in f.verts:
                        u_loc = (v.co.z + sz / 2) / sz
                        v_loc = (v.co.y - ya) / (yb - ya)
                        fuv.append((mix(r[0], r[2], max(0, min(1, u_loc))), mix(r[1], r[3], max(0, min(1, v_loc)))))
                else:
                    r = uv_mode['side']
                    v_edge = 0.96 if n.y > 0 else 0.04
                    fuv = [(mix(r[0], r[2], 0.5), mix(r[1], r[3], v_edge)) for _ in f.verts]
            else:
                r = uv_mode
                fuv = []
                for v in f.verts:
                    if abs(n.z) >= abs(n.x) and abs(n.z) >= abs(n.y):
                        u_loc = (v.co.x - (cx - sx / 2)) / sx
                    elif abs(n.x) >= abs(n.y):
                        u_loc = (v.co.z + sz / 2) / sz
                    else:
                        u_loc = 0.5
                    v_loc = (v.co.y - ya) / (yb - ya)
                    fuv.append((mix(r[0], r[2], max(0, min(1, u_loc))), mix(r[1], r[3], max(0, min(1, v_loc)))))
            uvs.append(fuv)
        bm.free()
        s.add_mesh(vs, fs, 'linen', part, uvs=uvs, smooth_angle=25)

    # --- Kepala Silinder Klasik Roblox dengan Face Decal 2D di sisi depan (-z)
    def roblox_head(s, skin_mat):
        # Profil silinder klasik Roblox (diameter 1.16, tinggi 1.16, bevel atas-bawah halus)
        prof = [
            (4.04, 0.24), (4.06, 0.42), (4.11, 0.53), (4.18, HR),
            (4.36, HR), (4.62, HR), (4.88, HR), (5.06, HR),
            (5.13, 0.53), (5.18, 0.42), (5.20, 0.24)
        ]
        N = 32
        # Sudut dimulai dari depan (-z): ang = 0 di (0, -r), ang negatif di +x (kanan karakter = kiri layar)
        ang_list = [(-math.pi + TAU * i / N) for i in range(N)]
        vs = []
        for y, r in prof:
            for a in ang_list:
                # a = 0 -> (0, -r) [depan -z]; a = -pi/2 -> (+r, 0) [kanan]; a = +pi/2 -> (-r, 0) [kiri]
                vs.append(V((-r * math.sin(a), y, -r * math.cos(a))))
        # Tutup bawah & atas
        bot_c = len(vs); vs.append(V((0, 4.04, 0)))
        top_c = len(vs); vs.append(V((0, 5.20, 0)))

        frect = face_rect(s.tier)
        srect = mat_rect(skin_mat)
        # Batas busur wajah pada silinder: +/- 44 derajat di depan (-z), y = 4.18 .. 5.06
        face_half = math.radians(44)
        fy0, fy1 = 4.18, 5.06
        fs, uvs = [], []

        def is_face_quad(j, i):
            y_lo, y_hi = prof[j][0], prof[j + 1][0]
            if y_lo < fy0 - 1e-4 or y_hi > fy1 + 1e-4:
                return False
            a0 = ang_list[i]
            a1 = ang_list[(i + 1) % N]
            if i == N - 1:
                return False
            return a0 >= -face_half - 1e-4 and a1 <= face_half + 1e-4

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
                        u_loc = (a + face_half) / (2 * face_half)
                        v_loc = (p.y - fy0) / (fy1 - fy0)
                        fuv.append((mix(frect[0], frect[2], max(0, min(1, u_loc))),
                                    mix(frect[1], frect[3], max(0, min(1, v_loc)))))
                    uvs.append(fuv)
                else:
                    # Kulit seragam tanpa jahitan
                    su = (srect[0] + srect[2]) * 0.5
                    sv = (srect[1] + srect[3]) * 0.5
                    uvs.append([(su, sv)] * 4)

        su, sv = (srect[0] + srect[2]) * 0.5, (srect[1] + srect[3]) * 0.5
        for i in range(N):
            ni = (i + 1) % N
            fs.append((bot_c, ni, i)); uvs.append([(su, sv)] * 3)
            top_row = (len(prof) - 1) * N
            fs.append((top_c, top_row + i, top_row + ni)); uvs.append([(su, sv)] * 3)
        s.add_mesh(vs, fs, skin_mat, 'Head', uvs=uvs, smooth_angle=55)

    # --- Primitif bersih untuk aksesori & senjata
    def rings(s, R, mat, part, caps=(True, True), closed=True, solid=0, rect=None, smooth_angle=35):
        n = len(R[0])
        vs = [V(p) for r in R for p in r]
        m = n if closed else n - 1
        fs = [(j * n + i, j * n + (i + 1) % n, j * n + n + (i + 1) % n, j * n + n + i) for j in range(len(R) - 1) for i in range(m)]
        if caps[0] and closed: fs.append(tuple(range(n - 1, -1, -1)))
        if caps[1] and closed: fs.append(tuple(range((len(R) - 1) * n, len(R) * n)))
        s.add_mesh(vs, fs, mat, part, rect=rect, solid=solid, smooth_angle=smooth_angle)

    def sheet(s, G, mat, part, solid=0.045, rect=None, smooth_angle=32):
        n = len(G[0])
        vs = [V(p) for r in G for p in r]
        fs = [(j * n + i, j * n + i + 1, j * n + n + i + 1, j * n + n + i) for j in range(len(G) - 1) for i in range(n - 1)]
        s.add_mesh(vs, fs, mat, part, rect=rect, solid=solid, smooth_angle=smooth_angle)

    def sheet_uv(s, G, part, rect, solid=0.048, smooth_angle=32):
        # Lembaran bertebal dengan UV panel mantel (atas=v1, bawah=v0) agar trim emas di tekstur muncul bersih di bawah!
        nr, nc = len(G), len(G[0])
        vs_mid = [V(p) for r in G for p in r]
        fs_mid = [(j * nc + i, j * nc + i + 1, j * nc + nc + i + 1, j * nc + nc + i) for j in range(nr - 1) for i in range(nc - 1)]
        vs, fs = thick(vs_mid, fs_mid, solid)
        o = len(vs_mid)
        uvs = []
        for f in fs:
            fuv = []
            for vi in f:
                base = vi if vi < o else vi - o
                j, i = base // nc, base % nc
                u_loc = i / max(1, nc - 1)
                v_loc = 1.0 - j / max(1, nr - 1)
                fuv.append((mix(rect[0], rect[2], u_loc), mix(rect[1], rect[3], v_loc)))
            uvs.append(fuv)
        s.add_mesh(vs, fs, 'red', part, uvs=uvs, smooth_angle=smooth_angle)

    def lathe(s, p, q, prof, mat, part, n=10):
        p, q = V(p), V(q)
        a = (q - p).normalized()
        u = V((0, 0, 1)) if abs(a.z) < .9 else V((1, 0, 0))
        x = a.cross(u).normalized()
        u = x.cross(a)
        s.rings([[p + a * d + (x * math.cos(t) + u * math.sin(t)) * r for t in [TAU * i / n for i in range(n)]] for d, r in prof], mat, part)

    def tube(s, pts, r, mat, part, n=6, caps=(True, True)):
        pts = [V(p) for p in pts]
        R = []
        up = None
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            if up is None:
                up = V((0, 1, 0)) if abs(d.y) < .9 else V((1, 0, 0))
            x = d.cross(up).normalized()
            up = x.cross(d)
            q = r[i] if isinstance(r, list) else r
            a, b = q if isinstance(q, tuple) else (q, q)
            R.append([p + x * a * math.cos(t) + up * b * math.sin(t) for t in [TAU * (k + .5) / n for k in range(n)]])
        s.rings(R, mat, part, caps)

    def box(s, p, q, w, h, mat, part, up=(0, 1, 0), ch=.14, w2=None, h2=None):
        p, q = V(p), V(q)
        a = (q - p).normalized()
        u = V(up)
        if abs(a.dot(u)) > .97:
            u = V((0, 0, 1)) if abs(a.z) < .9 else V((1, 0, 0))
        x = a.cross(u).normalized()
        u = x.cross(a)
        R = []
        for c, W, H in ((p, w / 2, h / 2), (q, (w2 or w) / 2, (h2 or h) / 2)):
            k = min(W, H) * ch * 2
            R.append([c + x * i + u * j for i, j in ((-W + k, -H), (W - k, -H), (W, -H + k), (W, H - k), (W - k, H), (-W + k, H), (-W, H - k), (-W, -H + k))])
        s.rings(R, mat, part, smooth_angle=25)

    def orb(s, c, r, mat, part, n=10):
        c = V(c)
        s.rings([[c + V((r * math.sin(q) * math.cos(t), r * math.cos(q), r * math.sin(q) * math.sin(t))) for t in [TAU * i / n for i in range(n)]] for q in [math.pi * (.06 + .88 * j / 6) for j in range(7)]], mat, part)

# ---------- 1. Badan Blocky R15 Roblox (bersih & 100% UV-mapped)
def build_body(b, skin, peg_left=False):
    rects = outfit_rects(b.tier)
    t_uv = dict(front=rects['front'], back=rects['back'], side=rects['side'])
    # Torso (Lower + Upper nyambung satu tekstur 2.00..4.00)
    b.r15_brick(0, 2.005, 2.50, b.tw, b.td, 'LowerTorso', t_uv, (2.00, 4.00))
    b.r15_brick(0, 2.505, 4.00, b.tw, b.td, 'UpperTorso', t_uv, (2.00, 4.00))
    # Leher tipis di dalam sambungan kepala
    b.lathe((0, 3.96, 0), (0, 4.14, 0), [(0, 0.25), (0.18, 0.25)], skin, 'UpperTorso', 14)
    # Kepala Silinder Klasik Roblox dengan Face Decal 2D
    b.roblox_head(skin)
    # Lengan R15 (Upper + Lower + Hand bersih tanpa jempol mencuat!)
    for side, sx in (('Right', 1), ('Left', -1)):
        X = sx * b.shx
        b.r15_brick(X, 3.165, 4.00, b.lw, b.lw, side + 'UpperArm', rects['arm'], (2.00, 4.00))
        b.r15_brick(X, 2.345, 3.16, b.lw, b.lw, side + 'LowerArm', rects['arm'], (2.00, 4.00))
        b.r15_brick(X, 2.00, 2.34, b.lw, b.lw, side + 'Hand', rects['arm'], (2.00, 4.00))
    # Kaki R15 (Upper + Lower + Foot lurus bersih seperti avatar Roblox!)
    for side, sx in (('Right', 1), ('Left', -1)):
        X = sx * b.hix
        b.r15_brick(X, 1.14, 2.00, b.lw, b.lw, side + 'UpperLeg', rects['leg'], (0.00, 2.00))
        if peg_left and side == 'Left':
            # Kaki kayu kapten (proporsional, berikat besi, ujung mantap di y=0)
            b.lathe((X, 1.14, 0), (X, 0.30, 0), [(0, 0.36), (0.06, 0.38), (0.20, 0.32), (0.50, 0.20), (0.84, 0.16)], 'wood', 'LeftLowerLeg', 14)
            b.lathe((X, 1.04, 0), (X, 0.90, 0), [(0, 0.40), (0.14, 0.38)], 'iron', 'LeftLowerLeg', 14)
            b.lathe((X, 0.30, 0), (X, 0.00, 0), [(0, 0.17), (0.14, 0.19), (0.16, 0.24), (0.30, 0.22)], 'iron', 'LeftFoot', 14)
        else:
            b.r15_brick(X, 0.305, 1.135, b.lw, b.lw, side + 'LowerLeg', rects['leg'], (0.00, 2.00))
            b.r15_brick(X, 0.00, 0.30, b.lw, b.lw, side + 'Foot', rects['leg'], (0.00, 2.00))

# ---------- 2. Helper Aksesori 3D Tajam (Gaya Arcane Odyssey / UGC — anti sosis & anti pipa!)

def hair_spike(b, pts, widths, th, mat, part='Head'):
    # Helai rambut berbentuk prisma belah ketupat tajam (faceted UGC hair clump, BUKAN tabung bulat sosis!)
    pts = [V(p) for p in pts]
    R = []
    n = len(pts) - 1
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, n)] - pts[max(i - 1, 0)]).normalized()
        # Arah luar menjauhi sumbu pusat kepala (0, y, 0)
        out = V((p.x, 0, p.z))
        out = out.normalized() if out.length > 0.05 else V((0, 0, 1))
        side = d.cross(out)
        side = side.normalized() if side.length > 0.05 else V((1, 0, 0))
        out = side.cross(d).normalized()
        w = widths[i]
        t = th[i] if isinstance(th, (list, tuple)) else th * (1 - 0.7 * (i / n))
        # Penampang belah ketupat 4 titik (sisi tajam kiri/kanan + punggung luar tegas)
        R.append([p + side * w, p + out * t, p - side * w, p - out * t * 0.55])
    b.rings(R, mat, part, smooth_angle=28)

def stylized_hair(b, mat, back_len=0.58, bangs=True, sideburns=True, y_top=5.06, has_cap=True, back_out=0.04):
    # Kubah dasar rambut (skip saat memakai bandana agar tidak menembus atas bandana!)
    if has_cap:
        R_cap = HR + 0.048
        rows = []
        for y, r_mul, back_shift in ((y_top - 0.08, 1.00, 0.02), (y_top + 0.08, 1.02, 0.02), (5.20, 0.86, 0.01), (5.26, 0.50, 0.0)):
            row = []
            for i in range(16):
                a = TAU * i / 16
                dy = 0.08 * max(0, -math.cos(a)) if y < 5.14 else 0
                row.append(V((-R_cap * r_mul * math.sin(a), y + dy, -R_cap * r_mul * math.cos(a) + back_shift)))
            rows.append(row)
        b.rings(rows, mat, 'Head', smooth_angle=32)

    # Lapisan helaian rambut belakang & samping rapat menyatu (menutup kepala belakang tanpa celah)
    y_start = 4.92 if not has_cap else 5.02
    angles_deg = [180, 158, -158, 136, -136, 114, -114, 92, -92]
    for deg in angles_deg:
        a = math.radians(deg)
        ux, uz = -math.sin(a), -math.cos(a)
        is_back = abs(deg) > 125
        L = back_len * (1.06 if is_back else 0.78)
        w0 = 0.23 if is_back else 0.17
        ro = back_out if is_back else 0.03
        pts = [
            (ux * (HR + ro), y_start, uz * (HR + ro)),
            (ux * (HR + ro + 0.05), y_start - L * 0.36, uz * (HR + ro + 0.05)),
            (ux * (HR + ro + 0.07), y_start - L * 0.72, uz * (HR + ro + 0.07)),
            (ux * (HR + ro + 0.10), y_start - L, uz * (HR + ro + 0.10)),
        ]
        hair_spike(b, pts, [w0 * 0.90, w0 * 1.08, w0 * 0.76, 0.02], [0.06, 0.075, 0.05, 0.015], mat)

    if bangs:
        # Poni miring runcing menyamping ala Arcane Odyssey (keluar dari bawah bandana/topi)
        y_b = 4.94 if not has_cap else 5.08
        for sx, ang0, L, w in ((-1, -34, 0.30, 0.14), (-1, -14, 0.24, 0.13), (1, 20, 0.26, 0.13), (1, 38, 0.30, 0.13)):
            a0 = math.radians(ang0)
            a1 = math.radians(ang0 + sx * 16)
            pts = [
                (-math.sin(a0) * (HR + 0.03), y_b, -math.cos(a0) * (HR + 0.03)),
                (-math.sin((a0 + a1) / 2) * (HR + 0.075), y_b - L * 0.45, -math.cos((a0 + a1) / 2) * (HR + 0.075)),
                (-math.sin(a1) * (HR + 0.085), y_b - L, -math.cos(a1) * (HR + 0.085)),
            ]
            hair_spike(b, pts, [w * 0.80, w * 0.88, 0.018], [0.045, 0.055, 0.015], mat)

    if sideburns:
        for sx in (-1, 1):
            a = math.radians(sx * 68)
            ux, uz = -math.sin(a), -math.cos(a)
            pts = [
                (ux * (HR + 0.025), 4.88, uz * (HR + 0.025)),
                (ux * (HR + 0.055), 4.58, uz * (HR + 0.055)),
                (ux * (HR + 0.045), 4.34, uz * (HR + 0.045)),
            ]
            hair_spike(b, pts, [0.095, 0.085, 0.02], [0.04, 0.04, 0.015], mat)

def stylized_beard(b, mat, length=0.52, braided=False, trim='brass'):
    # Jenggot gagah di rahang & dagu (mulai di bawah mulut y=4.34 agar pipi, mata, dan bekas luka terbuka jelas!)
    R0 = HR + 0.045
    N = 14
    angs = [math.radians(-76 + 152 * i / N) for i in range(N + 1)]
    G = []
    for row_t, y_off, out_off, tip_drop in (
        (0.0, 0.00, 0.00, 0.00),
        (0.35, -0.14, 0.045, 0.12),
        (0.70, -0.28, 0.065, 0.30),
        (1.00, -0.36, 0.015, length),
    ):
        r = []
        for a in angs:
            ca = math.cos(a)
            # Di tengah (ca=1) mulai rendah di bawah bibir (4.35); naik di cambang pipi (4.60)
            y = 4.35 + (1 - ca) ** 1.3 * 0.26 * (1 - row_t * 0.75) + y_off - tip_drop * (ca ** 1.6)
            rad = R0 + out_off * (ca ** 1.2) - (0.08 * row_t * (1 - ca))
            r.append(V((-rad * math.sin(a), y, -rad * math.cos(a))))
        G.append(r)
    b.sheet(G, mat, 'Head', solid=0.065, smooth_angle=26)

    if not braided:
        for sx, dx, L in ((0, 0.0, length + 0.12), (-1, -0.20, length * 0.78), (1, 0.20, length * 0.78)):
            z0 = -math.sqrt(max(HR * HR - dx * dx, 0.04)) - 0.05
            pts = [(dx, 4.26, z0), (dx * 0.94, 4.26 - L * 0.48, z0 - 0.08), (dx * 0.62, 4.26 - L, z0 - 0.02)]
            hair_spike(b, pts, [0.21 if sx == 0 else 0.14, 0.17 if sx == 0 else 0.12, 0.02], [0.075, 0.065, 0.02], mat)
    else:
        # Jenggot kepang dua kapten (d4): 2 kepangan tajam menjuntai dari dagu + cincin emas & pita merah
        for sx in (-1, 1):
            pts = smooth([
                (sx * 0.15, 4.12, -HR - 0.07),
                (sx * 0.18, 3.82, -HR - 0.13),
                (sx * 0.20, 3.52, -HR - 0.13),
                (sx * 0.18, 3.22, -HR - 0.09),
            ], 2)
            hair_spike(b, pts, [0.135, 0.145, 0.125, 0.135, 0.115, 0.095, 0.025], [0.09, 0.09, 0.085, 0.085, 0.075, 0.06, 0.02], mat)
            for idx, cm in ((2, trim), (5, 'redl')):
                p0 = pts[idx]
                b.lathe(p0 + V((0, 0.045, 0)), p0 - V((0, 0.045, 0)), [(0, 0.115), (0.02, 0.145), (0.07, 0.145), (0.09, 0.115)], cm, 'Head', 10)

    # Kumis melengkung tajam tepat di atas bibir (y=4.44, terbuka rapi di bawah hidung)
    for sx in (-1, 1):
        pts = [
            (sx * 0.02, 4.45, -HR - 0.06),
            (sx * 0.17, 4.46, -HR - 0.08),
            (sx * 0.32, 4.38, -HR - 0.03),
            (sx * 0.42, 4.28, -HR + 0.06),
        ]
        hair_spike(b, pts, [0.055, 0.072, 0.060, 0.015], [0.042, 0.052, 0.042, 0.012], mat)

def bandana(b, mat, tilt_deg=6, side=1):
    # Bandana pas di dahi (tipis, sedikit miring agar berkarakter, ekor kain berbentuk pita segitiga tajam!)
    M = Matrix.Translation((0, 4.96, 0)) @ Matrix.Rotation(math.radians(tilt_deg), 4, 'Z') @ Matrix.Translation((0, -4.96, 0))
    R0 = HR + 0.052
    rows = []
    for y, r in ((4.90, R0), (4.94, R0 + 0.025), (5.06, R0 + 0.015), (5.16, 0.56), (5.23, 0.40), (5.26, 0.14)):
        rows.append([M @ V((-r * math.sin(TAU * i / 20), y, -r * math.cos(TAU * i / 20))) for i in range(20)])
    b.rings(rows, mat, 'Head', smooth_angle=35)
    # Pita lipatan dahi tipis tegas
    brow = []
    for y, r in ((4.88, R0 + 0.01), (4.91, R0 + 0.045), (5.01, R0 + 0.042), (5.04, R0 + 0.01)):
        brow.append([M @ V((-r * math.sin(TAU * i / 20), y, -r * math.cos(TAU * i / 20))) for i in range(20)])
    b.rings(brow, mat, 'Head', smooth_angle=26)
    # Simpul & 2 ekor pita segitiga tajam di belakang kanan/kiri
    knot = M @ V((side * 0.22, 4.94, HR + 0.08))
    b.box(knot - V((0.06, 0, 0)), knot + V((0.06, 0, 0)), 0.13, 0.13, mat, 'Head')
    for dx, L, w in ((-0.08, 0.58, 0.11), (0.12, 0.44, 0.095)):
        pts = [knot, knot + V((dx * 0.6, -L * 0.4, 0.06)), knot + V((dx * 1.5, -L, 0.10))]
        hair_spike(b, pts, [w * 0.7, w * 1.1, 0.015], [0.025, 0.028, 0.01], mat)

def face_mask(b, mat):
    # Masker kain segitiga untuk d3 Corsair (melengkung tajam di batang hidung, tali belakang tipis di dalam rambut)
    R0 = HR + 0.056
    N = 16
    angs = [math.radians(-92 + 184 * i / N) for i in range(N + 1)]
    G = []
    for t, y_base, nose_up, drop_c, out in ((0.0, 4.51, 0.065, 0.0, 0.0), (0.45, 4.36, 0.0, 0.06, 0.04), (1.0, 4.18, 0.0, 0.24, 0.065)):
        r = []
        for a in angs:
            ca = max(0, math.cos(a))
            y = y_base + nose_up * (ca ** 2.2) - drop_c * (ca ** 1.4)
            rad = R0 + out * ca
            r.append(V((-rad * math.sin(a), y, -rad * math.cos(a))))
        G.append(r)
    b.sheet(G, mat, 'Head', solid=0.040, smooth_angle=26)
    # Tali belakang masuk sedikit di bawah permukaan rambut belakang agar tidak menembus rambut d3_back
    b.rings([[V((-(HR + 0.015) * math.sin(TAU * i / 18), y, -(HR + 0.015) * math.cos(TAU * i / 18))) for i in range(18)] for y in (4.42, 4.50)], mat, 'Head')

def pirate_hat(b, mat, trim, band, brim_r=0.72, style='cavalier', tilt_z=-7, tilt_x=5, y=5.06):
    # Topi bajak laut bergaya Arcane Odyssey: miring gagah (*jaunty tilt*), tepi tajam & tipis (tanpa pipa gendut!)
    M = Matrix.Translation((0, y, 0)) @ Matrix.Rotation(math.radians(tilt_z), 4, 'Z') @ Matrix.Rotation(math.radians(tilt_x), 4, 'X') @ Matrix.Translation((0, -y, 0))
    N = 28
    # 1. Pinggiran topi (brim) — tipis tegas, berlipat tajam sesuai gaya
    rows = []
    for q in (0.0, 0.35, 0.72, 1.0):
        r = []
        for i in range(N):
            a = TAU * i / N  # a=0 di depan (-z), a=pi/2 di kiri (-x), a=-pi/2 di kanan (+x)
            if style == 'cavalier':
                # Sisi kanan (+x, a = -pi/2) terlipat naik tajam ke atas!
                lift = max(0, math.cos(a + math.pi / 2)) ** 1.4
                rad = 0.54 + q * brim_r * (1 - 0.42 * lift)
                yy = y + lift * 0.56 * (q ** 1.15) - 0.08 * q * q * (1 - lift)
            else:
                # Bicorn/Tricorn kapten (d4): bagian depan & belakang terangkat tegas membentuk siluet segitiga lebar!
                front = max(0, math.cos(a)) ** 1.3
                back = max(0, math.cos(a - math.pi)) ** 1.4
                side_w = abs(math.sin(a)) ** 1.2
                rad = 0.55 + q * brim_r * (0.92 + 0.36 * side_w - 0.30 * front)
                yy = y + (front * 0.64 + back * 0.42) * (q ** 1.1) - 0.06 * side_w * q * q
            r.append(M @ V((-rad * math.sin(a), yy, -rad * math.cos(a))))
        rows.append(r)
    # Badan brim utama (q=0..0.72) + strip tepi tipis terintegrasi (q=0.72..1.0) memakai warna trim!
    def ring_strip(r0, r1, m_name):
        vs = r0 + r1
        fs = [(i, (i + 1) % N, N + (i + 1) % N, N + i) for i in range(N)]
        b.add_mesh(vs, fs, m_name, 'Head', solid=0.055, smooth_angle=28)
    ring_strip(rows[0], rows[1], mat)
    ring_strip(rows[1], rows[2], mat)
    ring_strip(rows[2], rows[3], trim)

    # 2. Mahkota topi (sedikit mengerucut rapi)
    crown_h = 0.46 if style == 'cavalier' else 0.50
    c_rows = []
    for yy, rad in ((y - 0.04, 0.56), (y + 0.14, 0.58), (y + crown_h * 0.85, 0.51), (y + crown_h, 0.40), (y + crown_h + 0.02, 0.12)):
        c_rows.append([M @ V((-rad * math.sin(TAU * i / 20), yy, -rad * math.cos(TAU * i / 20))) for i in range(20)])
    b.rings(c_rows, mat, 'Head', smooth_angle=32)

    # 3. Pita topi tipis
    if band:
        b_rows = []
        for yy, rad in ((y + 0.03, 0.585), (y + 0.15, 0.595)):
            b_rows.append([M @ V((-rad * math.sin(TAU * i / 20), yy, -rad * math.cos(TAU * i / 20))) for i in range(20)])
        b.rings(b_rows, band, 'Head', smooth_angle=26)
    return M, rows

def feather_sharp(b, M, origin, direction, length, mat, w=0.20):
    # Bulu topi tajam bergaya stylized (siluet melengkung pipih seperti daun runcing, bukan sosis!)
    o = V(origin)
    d = V(direction).normalized()
    up = V((0, 1, 0))
    pts = []
    ws = []
    n = 8
    for i in range(n + 1):
        t = i / n
        p = o + d * (length * (0.20 * t + 0.80 * t * t)) + up * (length * (0.65 * math.sin(t * 2.2) - 0.18 * t * t))
        pts.append(M @ p)
        ws.append(max(0.015, w * math.sin(math.pi * min(1, t * 0.92 + 0.06)) ** 0.75))
    hair_spike(b, pts, ws, [0.028] * n + [0.01], mat, 'Head')

def shirt_collar(b, mat, y=3.98, open_v=True):
    # Kerah lipat tipis di atas bahu (memeluk leher dengan celah aman di atas torso)
    tw, td = b.tw / 2, b.td / 2
    for sx in (-1, 1):
        pts = [
            [(sx * 0.14, y + 0.02, 0.28), (sx * 0.34, y + 0.02, 0.22), (sx * 0.42, y + 0.02, -0.10), (sx * 0.24, y + 0.02, -0.34)],
            [(sx * 0.16, y + 0.14, 0.36), (sx * 0.48, y + 0.10, 0.28), (sx * 0.56, y + 0.08, -0.14), (sx * 0.36, y + 0.06, -0.46 if open_v else -0.34)],
        ]
        b.sheet(pts, mat, 'UpperTorso', solid=0.04, smooth_angle=24)

def belt_block(b, y, h, out, mat, part='LowerTorso', buckle_mat=None):
    # Sabuk pas mengelilingi balok torso dengan bevel bersih (jarak aman >= 0.05 stud dari torso!)
    hw, hd = b.tw / 2 + out, b.td / 2 + out
    k = 0.07
    ring = [
        (-hw + k, -hd), (hw - k, -hd), (hw, -hd + k), (hw, hd - k),
        (hw - k, hd), (-hw + k, hd), (-hw, hd - k), (-hw, -hd + k)
    ]
    rows = [[(x, yy, z) for x, z in ring] for yy in (y - h / 2, y + h / 2)]
    b.rings(rows, mat, part, smooth_angle=25)
    if buckle_mat:
        bw, bh, bz = 0.28, h * 1.15, -hd - 0.045
        # Gesper kotak berlubang 4 batang (tajam & bersih)
        b.box((-bw / 2, y + bh / 2, bz), (bw / 2, y + bh / 2, bz), 0.055, 0.055, buckle_mat, part)
        b.box((-bw / 2, y - bh / 2, bz), (bw / 2, y - bh / 2, bz), 0.055, 0.055, buckle_mat, part)
        b.box((-bw / 2, y - bh / 2, bz), (-bw / 2, y + bh / 2, bz), 0.055, 0.055, buckle_mat, part)
        b.box((bw / 2, y - bh / 2, bz), (bw / 2, y + bh / 2, bz), 0.055, 0.055, buckle_mat, part)

def sash_tails(b, mat, y=2.24, side=-1):
    # Simpul & 2 ekor pita selempang segitiga tajam jatuh di samping pinggul
    x0 = side * (b.tw / 2 - 0.22)
    z0 = -b.td / 2 - 0.09
    b.box((x0 - 0.08, y, z0), (x0 + 0.08, y, z0), 0.14, 0.14, mat, 'LowerTorso')
    for dx, L, w in ((-0.10, 0.72, 0.12), (0.09, 0.54, 0.10)):
        pts = [(x0, y, z0), (x0 + dx * 0.7, y - L * 0.45, z0 - 0.04), (x0 + dx * 1.3, y - L, z0 - 0.02)]
        hair_spike(b, pts, [w * 0.75, w * 1.0, 0.02], [0.026, 0.028, 0.01], mat, 'LowerTorso')

def diagonal_strap(b, mat, out=0.095, w=0.17, dir_sign=1):
    # Selempang kulit / tali menyilang dada & punggung mulus di atas permukaan torso (tanpa tenggelam!)
    hw, hd = b.tw / 2 + out, b.td / 2 + out
    # Sisi depan (lembaran miring di -hd)
    for z_sign in (-1, 1):
        z = z_sign * hd
        p0 = V((dir_sign * hw * 0.72, 4.02, z))
        p1 = V((-dir_sign * hw * 0.96, 2.58, z))
        b.box(p0, p1, w, 0.045, mat, 'UpperTorso', up=(0, 0, z_sign))
    # Sambungan bahu atas (y = 4.04)
    b.box((dir_sign * hw * 0.72, 4.04, -hd), (dir_sign * hw * 0.72, 4.04, hd), w, 0.045, mat, 'UpperTorso', up=(0, 1, 0))
    # Sambungan pinggul samping
    b.box((-dir_sign * hw, 2.58, -hd), (-dir_sign * hw, 2.58, hd), w, 0.045, mat, 'UpperTorso', up=(-dir_sign, 0, 0))

def limb_cuff(b, side, is_leg, y0, y1, out, mat, trim=None):
    # Lipatan cuff tipis mengikuti balok lengan/kaki; bebas z-fight antar kaki & dengan strip trim!
    sx = 1 if side == 'Right' else -1
    X = sx * (b.hix if is_leg else b.shx)
    part = side + (('LowerLeg' if y0 < 1.1 else 'UpperLeg') if is_leg else ('LowerArm' if y0 < 3.1 else 'UpperArm'))
    h = b.lw / 2 + out
    k = 0.045
    ring = [
        (X - h + k, -h), (X + h - k, -h), (X + h, -h + k), (X + h, h - k),
        (X + h - k, h), (X - h + k, h), (X - h, h - k), (X - h, -h + k)
    ]
    y_main_top = (y1 - 0.065) if trim else y1
    b.rings([[(x, y0, z) for x, z in ring], [(x, y_main_top, z) for x, z in ring]], mat, part, smooth_angle=25)
    if trim:
        ht = h + 0.022
        rt = [
            (X - ht + k, -ht), (X + ht - k, -ht), (X + ht, -ht + k), (X + ht, ht - k),
            (X + ht - k, ht), (X - ht + k, ht), (X - ht, ht - k), (X - ht, -ht + k)
        ]
        b.rings([[(x, y_main_top + 0.005, z) for x, z in rt], [(x, y1 + 0.025, z) for x, z in rt]], trim, part, smooth_angle=25)

def leather_shoulder(b, side='Right', mat='leatherd', trim='brass'):
    # Pelindung bahu kulit tunggal asimetris tajam (membungkus penuh atas & sisi luar bahu, gaya AO!)
    sx = 1 if side == 'Right' else -1
    X = sx * b.shx
    h = b.lw / 2 + 0.065
    part = side + 'UpperArm'
    # Kubah bahu tajam dari sisi dalam lengan (atas bahu) melengkung turun ke sisi luar lengan
    G = []
    for x_off, y, z_scale in (
        (-0.34, 4.10, 0.86),
        (0.14, 4.14, 1.02),
        (h + 0.14, 3.96, 1.06),
        (h + 0.18, 3.66, 1.04),
        (h + 0.10, 3.38, 0.94),
    ):
        row = []
        for t in (-1.0, -0.5, 0.0, 0.5, 1.0):
            pz = h * z_scale * t
            py = y - 0.04 * (t * t)
            px = X + sx * (x_off - 0.04 * (t * t) * (1 if x_off > 0 else 0))
            row.append(V((px, py, pz)))
        G.append(row)
    b.sheet(G, mat, part, solid=0.065, smooth_angle=28)
    # 3 paku baja rapi di sisi luar pelindung bahu
    for tz in (-0.52, 0.0, 0.52):
        p = V((X + sx * (h + 0.18), 3.68, h * 0.96 * tz))
        b.lathe(p, p + V((sx * 0.065, 0, 0)), [(0, 0.045), (0.04, 0.042), (0.065, 0.015)], trim, part, 7)

def epaulette(b, side, mat='redd', trim='gold'):
    # Epaulette kapten bajak laut gagah & jelas terlihat di atas kedua bahu + rumbai emas tegas
    sx = 1 if side == 'Right' else -1
    X = sx * b.shx
    part = side + 'UpperArm'
    p_in = V((X - sx * (b.lw / 2 - 0.04), 4.12, 0))
    p_out = V((X + sx * (b.lw / 2 + 0.24), 4.10, 0))
    b.box(p_in, p_out, 0.54, 0.085, mat, part, up=(0, 1, 0), ch=0.16, w2=0.72, h2=0.095)
    # Trim emas di pinggir luar epaulette
    b.box(p_out - V((sx * 0.14, 0.01, 0)), p_out + V((sx * 0.08, -0.02, 0)), 0.78, 0.11, trim, part, up=(0, 1, 0), ch=0.18)
    # 6 rumbai emas rapi menggantung di ujung bahu
    for i in range(6):
        z = (i - 2.5) * 0.125
        p0 = V((X + sx * (b.lw / 2 + 0.24), 4.06, z))
        b.box(p0, p0 + V((sx * 0.05, -0.32, 0)), 0.082, 0.082, trim, part, up=(0, 0, 1), ch=0.18)

def open_coat(b, mat, lining, collar_h=0.38, hem_y=1.05, flare=0.24, lapel_trim=None, use_coat_uv=True):
    # Mantel / Jaket terbuka bergaya Arcane Odyssey:
    # Panel atas di UpperTorso (kerah tinggi tajam + lapel V-shape menyudut) + ekor mantel A-line terbelah di LowerTorso!
    # TANPA pipa melingkari semua tepi & TANPA gelombang sinus kaku!
    hw, hd = b.tw / 2 + 0.065, b.td / 2 + 0.065
    gap_front = b.tw * 0.24
    c_rect = outfit_rects(b.tier)['coat']

    # 1. Badan mantel atas (UpperTorso, y = 4.00 .. 2.52), melingkari sisi kiri, belakang, dan kanan
    def ring_pts(y, fl, open_x):
        # Urutan: tepi depan kanan (+x) -> sudut depan kanan -> sudut belakang kanan -> sudut belakang kiri -> sudut depan kiri -> tepi depan kiri (-x)
        w = hw + fl
        d = hd + fl * 0.85
        return [
            V((open_x, y, -d)),
            V((w, y, -d * 0.92)),
            V((w, y, d * 0.92)),
            V((0, y, d + fl * 0.2)),
            V((-w, y, d * 0.92)),
            V((-w, y, -d * 0.92)),
            V((-open_x, y, -d)),
        ]
    G_up = [ring_pts(4.00, 0.0, gap_front), ring_pts(3.30, 0.01, gap_front * 0.92), ring_pts(2.54, 0.02, gap_front * 0.95)]
    b.sheet(G_up, mat, 'UpperTorso', solid=0.055, smooth_angle=24)

    # 2. Ekor mantel bawah (LowerTorso, y = 2.50 .. hem_y) terbelah di belakang agar siluet dinamis & tidak seperti tong!
    for sx in (1, -1):
        G_lo = []
        for j, (y, fl) in enumerate(((2.50, 0.02), (mix(2.50, hem_y, 0.5), flare * 0.48), (hem_y, flare))):
            w = hw + fl
            d = hd + fl * 0.85
            ox = gap_front * (0.95 + 0.35 * (j / 2))
            G_lo.append([
                V((sx * ox, y, -d)),
                V((sx * w, y, -d * 0.90)),
                V((sx * w, y, d * 0.88)),
                V((sx * 0.14, y, d + fl * 0.22)),
            ] if sx > 0 else [
                V((sx * 0.14, y, d + fl * 0.22)),
                V((sx * w, y, d * 0.88)),
                V((sx * w, y, -d * 0.90)),
                V((sx * ox, y, -d)),
            ])
        if use_coat_uv:
            b.sheet_uv(G_lo, 'LowerTorso', c_rect, solid=0.055, smooth_angle=24)
        else:
            b.sheet(G_lo, mat, 'LowerTorso', solid=0.055, smooth_angle=24)

    # 3. Kerah tinggi berdiri tajam di belakang & samping leher (ikonik kapten/corsair AO!)
    if collar_h > 0:
        G_col = []
        for t, (y, rad_x, rad_z) in enumerate(((3.98, 0.46, 0.38), (3.98 + collar_h, 0.64, 0.56))):
            row = []
            for a_deg in (-110, -75, -35, 0, 35, 75, 110):
                a = math.radians(a_deg)
                row.append(V((rad_x * math.sin(a), y, rad_z * math.cos(a) + 0.08)))
            G_col.append(row)
        b.sheet(G_col, lining, 'UpperTorso', solid=0.05, smooth_angle=24)

    # 4. Lapel V-shape menyudut tajam di dada kiri & kanan
    for sx in (-1, 1):
        lap = [
            [V((sx * gap_front, 4.00, -hd - 0.04)), V((sx * (gap_front + 0.30), 3.92, -hd - 0.05))],
            [V((sx * gap_front * 0.96, 3.60, -hd - 0.05)), V((sx * (gap_front + 0.38), 3.62, -hd - 0.06))],
            [V((sx * gap_front * 0.92, 3.16, -hd - 0.04)), V((sx * (gap_front + 0.10), 3.18, -hd - 0.04))],
        ]
        b.sheet(lap, lining, 'UpperTorso', solid=0.045, smooth_angle=24)
        if lapel_trim:
            # Garis trim pipih tipis di tepi luar lapel (1 strip bersih, bukan pipa di seluruh badan!)
            b.box(lap[0][1], lap[1][1], 0.045, 0.045, lapel_trim, 'UpperTorso')
            b.box(lap[1][1], lap[2][1], 0.045, 0.045, lapel_trim, 'UpperTorso')

def half_cape(b, mat, trim='gold'):
    # Jubah pendek asimetris di bahu kiri saja (d3 Corsair) — lipatan tajam 3 faset, bukan papan datar!
    hw, hd = b.tw / 2, b.td / 2
    G = []
    for j, (y, z_back, x_in, x_out) in enumerate((
        (4.02, hd + 0.08, -0.10, -hw - 0.56),
        (3.25, hd + 0.22, -0.18, -hw - 0.68),
        (2.35, hd + 0.38, -0.22, -hw - 0.74),
        (1.45, hd + 0.54, -0.24, -hw - 0.80),
    )):
        # 5 titik melengkung mengelilingi bahu kiri ke punggung dengan lipatan tajam
        G.append([
            V((x_in, y, z_back)),
            V((mix(x_in, x_out, 0.35), y - 0.04 * j, z_back + 0.08)),
            V((mix(x_in, x_out, 0.68), y - 0.02 * j, z_back - 0.04)),
            V((x_out, y - 0.06 * j, z_back - 0.22)),
            V((x_out + 0.12, y - 0.08 * j, -hd * 0.45)),
        ])
    b.sheet_uv(G, 'UpperTorso', outfit_rects(b.tier)['coat'], solid=0.048, smooth_angle=26)
    # Gesper bahu kuningan
    b.orb((-hw * 0.55, 3.92, -hd - 0.08), 0.085, trim, 'UpperTorso', 8)

# ---------- 3. Alat & Senjata Bersama (tajam, bersih, proporsional di genggaman balok)
def weapon_tools(b):
    g = V((0, 0, 0)); d = V((0, 0, -1)); e = V((0, -1, 0)); s = d.cross(e)
    p = lambda a, b_=0, c=0: g + d * a + e * b_ + s * c
    W = b._part('wpn')
    def grip(a0, a1, r, m='rope', st=0.11):
        n = max(2, round((a1 - a0) / st)); h = (a1 - a0) / n
        b.lathe(p(a0), p(a1), [(0, r * .82)] + [q for i in range(n) for q in ((h * (i + .5), r), (h * (i + 1), r * .86))], m, W, 10)
    def edge(rows, m='steel', me=None):
        b.rings([[p(a, b0, t * .75), p(a, mix(b0, b1, .60), t), p(a, mix(b0, b1, .62), 0) if me else p(a, b1, .004), p(a, mix(b0, b1, .60), -t), p(a, b0, -t * .75)] for a, b0, b1, t in rows], m, W, smooth_angle=25)
        if me:
            b.rings([[p(a, mix(b0, b1, .58), t * .99), p(a, b1, .004), p(a, b1, -.004), p(a, mix(b0, b1, .58), -t * .99)] for a, b0, b1, t in rows], me, W, smooth_angle=25)
    return p, grip, edge, W

GC = 0.41
def aim(A, c=GC):
    A = V(A).normalized(); u = V((0, 1, 0)); u = (u - A * u.dot(A)).normalized(); s = math.sqrt(1 - c * c)
    return tuple(A * c + u * s), tuple(A * s - u * c)

def gunframe(p, c=GC, at=(-.05, -.12)):
    s = math.sqrt(1 - c * c)
    return lambda a, b=0, z=0: p((a - at[0]) * c + (b - at[1]) * s, (a - at[0]) * s - (b - at[1]) * c, z)

def pistol(b, q, part=None):
    W = part or b._part('wpn')
    X = q(0, 1) - q(0, 0)
    b.tube(smooth([q(.32, .12), q(.06, .10), q(-.06, -.02), q(-.12, -.20), q(-.165, -.36)], 2), [.068, .076, .080, .078, .072, .066, .064, .068, .076], 'wood', W, 8)
    b.lathe(q(-.15, -.31), q(-.185, -.45), [(0, .080), (.05, .098), (.10, .094), (.145, .04)], 'brass', W, 9)
    b.box(q(.20, .105), q(.98, .125), .11, .11, 'wood', W, X)
    b.lathe(q(.08, .20), q(1.22, .20), [(0, .045), (.02, .076), (.35, .068), (1.0, .054), (1.03, .070), (1.10, .070), (1.14, .050)], 'steel', W, 10)
    b.lathe(q(1.20, .20), q(1.228, .20), [(0, .035), (.028, .035)], 'pupil', W, 8)
    for a in (.52, .86):
        b.lathe(q(a, .165), q(a + .07, .165), [(0, .086), (.07, .086)], 'brass', W, 9)
    b.box(q(.0, .135, .075), q(.34, .145, .075), .05, .10, 'brass', W, X)
    b.tube([q(.07, .16, .085), q(.0, .27, .085), q(.03, .35, .08), q(.11, .33, .08)], [.028, .030, .034, .026], 'iron', W, 6)
    b.tube(smooth([q(.24, .055), q(.22, -.06), q(.08, -.115), q(-.045, -.07)], 2), .018, 'brass', W, 5)

def pistol_weapon(b):
    p, *_ = weapon_tools(b)
    pistol(b, gunframe(p))

# ---------- 4. Rig R15, Solver IK Pose, Z-Fight Check, Ekspor & Render
HOLDS = {}

def make_joints(tier):
    w = WIDTH[tier]
    shx, hix = 1.49 * w, 0.54 * w
    J = {
        'LowerTorso': ('Root', 'HumanoidRootPart', (0, 2.00, 0)),
        'UpperTorso': ('Waist', 'LowerTorso', (0, 2.50, 0)),
        'Head': ('Neck', 'UpperTorso', (0, 4.04, 0)),
    }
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
    a, c = V(a), V(c)
    d = c - a
    L = min(d.length, (l1 + l2) * .998)
    over = max(0.0, d.length - L)
    u = d.normalized() if d.length > 1e-6 else V((0, -1, 0))
    a = a + u * over
    f = V(pole)
    f = (f - u * f.dot(u))
    f = f.normalized() if f.length > 1e-6 else V((0, 0, 1))
    x = (l1 * l1 + L * L - l2 * l2) / max(2 * L, 1e-6)
    return a, a + u * x + f * math.sqrt(max(l1 * l1 - x * x, 0)), c, over

def make_solver(tier, J):
    shx = 1.49 * WIDTH[tier]
    lean = math.radians(LEAN[tier])
    reach = WRY - GRIP_Y

    def solve(w):
        W = {'HumanoidRootPart': Matrix(), 'LowerTorso': Matrix()}
        # Sedikit condong ke depan yang wajar untuk kuda-kuda sigap
        waist = V((0, 2.50, 0))
        R_torso = Matrix.Rotation(-lean, 4, 'X')
        W['UpperTorso'] = Matrix.Translation(waist) @ R_torso @ Matrix.Translation(-waist)
        neck = V((0, 4.04, 0))
        R_head = Matrix.Rotation(lean * 0.75, 4, 'X')
        W['Head'] = W['UpperTorso'] @ Matrix.Translation(neck) @ R_head @ Matrix.Translation(-neck)

        h = HOLDS[w['hold']] if w else dict(rh=(shx + .06, 2.16, -.10), d=(0, -.1, -1), lh=(-shx - .06, 2.16, -.10))
        d = V(h['d']).normalized()
        P = h.get('poles', {})
        miss = 0.0

        def frame(y, z):
            y = V(y).normalized()
            z = V(z)
            z = (z - y * z.dot(y))
            z = z.normalized() if z.length > 1e-6 else y.orthogonal().normalized()
            x = y.cross(z)
            return Matrix((x, y, z)).transposed()

        def put(part, R, at):
            W[part] = Matrix.Translation(at) @ R.to_4x4() @ Matrix.Translation(-V(J[part][2]))

        lh = V(h['lh']) if 'lh' in h else V(h['rh']) + d * w['off']
        ld = V(h.get('ld', (0, -.1, -1))).normalized() if 'lh' in h else d
        l1, l2 = SHY - ELY, ELY - WRY

        for S, x, g, ax in (('Right', 1, V(h['rh']), d), ('Left', -1, lh, ld)):
            sh = W['UpperTorso'] @ V((x * shx, SHY, 0))
            fore = V((0, -1, 0))
            E_ = h.get('e') if S == 'Right' or 'lh' not in h else h.get('le')
            pole = V(P.get(S[0], (x * .7, -.2, .9)))
            for _ in range(12):
                up = -fore if E_ is None else -V(E_)
                up = up - ax * up.dot(ax)
                up = up.normalized() if up.length > .15 else V((0, 0, 1))
                wr = g + up * reach
                s0, el, wr, over = ik(sh, wr, l1, l2, pole)
                fore = (wr - el).normalized()
            miss = max(miss, over)
            fz = lambda v: V((0, 0, 1)) if abs(v.normalized().z) < .8 else V((0, 1, 0))
            put(S + 'UpperArm', frame(s0 - el, fz(s0 - el)), s0)
            put(S + 'LowerArm', frame(el - wr, fz(el - wr)), el)
            put(S + 'Hand', frame(up, -ax), wr)

        for S, x, deg in (('Right', 1, -5), ('Left', -1, 5)):
            R = Matrix.Rotation(math.radians(deg), 3, 'X') @ Matrix.Rotation(math.radians(x * 2), 3, 'Z')
            put(S + 'UpperLeg', R, V(J[S + 'UpperLeg'][2]))
            W[S + 'LowerLeg'] = W[S + 'UpperLeg'].copy()
            put(S + 'Foot', Matrix.Identity(3), W[S + 'LowerLeg'] @ V(J[S + 'Foot'][2]))

        G = W['RightHand'] @ Matrix.Translation((shx, GRIP_Y, 0))
        return W, G, miss

    return solve

def _build(tier, height, outfit_fn, weapons, out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.scale_length = 1.0
    k = height / RIG_H
    C = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))

    b = Builder(tier)
    outfit_fn(b)
    for wname, spec in weapons.items():
        fn, hold, off, *left = spec
        wtag = b.weapon(wname, hold, off)
        b.only(wtag); fn(b)
        for lfn in left:
            b.only(wtag + '_Off'); lfn(b)
        b.only(None)

    # Material PBR bersama
    T = f'{OUT}/textures_pirate/Pirate_'
    m = bpy.data.materials.new('Pirate')
    m.use_nodes = True
    nt = m.node_tree; bsdf = nt.nodes['Principled BSDF']; ln = nt.links.new
    def img(tag, nc):
        i = nt.nodes.new('ShaderNodeTexImage')
        i.image = bpy.data.images.load(f'{T}{tag}.png')
        i.image.colorspace_settings.name = 'Non-Color' if nc else 'sRGB'
        return i
    ln(img('Color', 0).outputs[0], bsdf.inputs['Base Color'])
    sep = nt.nodes.new('ShaderNodeSeparateColor')
    ln(img('ORM', 1).outputs[0], sep.inputs[0])
    ln(sep.outputs[1], bsdf.inputs['Roughness'])
    ln(sep.outputs[2], bsdf.inputs['Metallic'])
    nrm = nt.nodes.new('ShaderNodeNormalMap')
    ln(img('Normal', 1).outputs[0], nrm.inputs['Color'])
    ln(nrm.outputs[0], bsdf.inputs['Normal'])

    gm = bpy.data.materials.new('Glow')
    gm.use_nodes = True
    eg = gm.node_tree.nodes['Principled BSDF']
    eg.inputs['Base Color'].default_value = eg.inputs['Emission Color'].default_value = GLOW_COL
    eg.inputs['Emission Strength'].default_value = 2.2

    fold = lambda t: abs((t / 1.4) % 2 - 1) * .90 + .05
    objs = {}; info = {}

    for (part, kind), chunks in b.g.items():
        bm = bmesh.new()
        ul = bm.loops.layers.uv.new('UVMap')
        for ch in chunks:
            t = bmesh.new()
            vv = [t.verts.new(p) for p in ch['vs']]
            created_faces = []
            for fi, f in enumerate(ch['fs']):
                try:
                    face = t.faces.new([vv[i] for i in f])
                    created_faces.append((face, fi))
                except ValueError:
                    pass
            bmesh.ops.recalc_face_normals(t, faces=t.faces)
            r_box = ch['rect'] or (mat_rect(ch['mat']) if ch['mat'] != 'glow' else (0, 0, 0.1, 0.1))
            seed = (sum(ch['vs'][0]) * 0.61) % 3
            mp = {}
            for face, fi in created_faces:
                n = face.normal
                ax = max(range(3), key=lambda i: abs(n[i]))
                u_ax, v_ax = [(2, 1), (0, 2), (0, 1)][ax]
                verts_orig = list(face.verts)
                nf = bm.faces.new([mp[v] if v in mp else mp.setdefault(v, bm.verts.new(v.co)) for v in verts_orig])
                if ch['uvs'] is not None:
                    fuv = ch['uvs'][fi]
                    for lp, uv in zip(nf.loops, fuv):
                        lp[ul].uv = uv
                else:
                    for lp in nf.loops:
                        p = lp.vert.co
                        lp[ul].uv = (mix(r_box[0], r_box[2], fold(p[u_ax] + seed)),
                                     mix(r_box[1], r_box[3], fold(p[v_ax] + seed * 0.7)))
            t.free()

        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        for e in bm.edges:
            e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < math.radians(34)
        for f in bm.faces:
            f.smooth = True
        bm.transform(C @ Matrix.Scale(k, 4))

        name = (part if not part.startswith('W:') else 'Wpn_' + part[2:]) + ('_Glow' if kind == 'glow' else '')
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me); bm.free()
        me.materials.append(gm if kind == 'glow' else m)
        o = bpy.data.objects.new(name, me)
        sc.collection.objects.link(o)
        objs[name] = (o, part)

        P = [C.inverted() @ v.co for v in me.vertices]
        lo = [min(p[i] for p in P) for i in range(3)]
        hi = [max(p[i] for p in P) for i in range(3)]
        info[name] = dict(tris=len(me.polygons), size=[round(hi[i] - lo[i], 4) for i in range(3)], center=[round((lo[i] + hi[i]) / 2, 4) for i in range(3)])

    body_tris = sum(v['tris'] for n, v in info.items() if not n.startswith('Wpn_'))
    print('TRIS badan', body_tris, {n: v['tris'] for n, v in info.items()})
    print('TINGGI (tanpa senjata)', round(max(v['center'][1] + v['size'][1] / 2 for n, v in info.items() if not n.startswith('Wpn_')), 2),
          'KAKI', round(min(v['center'][1] - v['size'][1] / 2 for n, v in info.items() if not n.startswith('Wpn_')), 3))

    # Z-fight check
    exec(compile(open(f'{HERE}/zfight.py', encoding='utf8').read(), 'zfight.py', 'exec'), globals())
    bpy.context.view_layer.update()
    bad = 0
    for G in [[o for n, (o, p) in objs.items() if not p.startswith('W:')]] + [[o for n, (o, p) in objs.items() if p == 'W:' + w + q] for w in b.weapons for q in ('', '_Off')]:
        if not G: continue
        r = zfind(G, gap=0.02)
        bad += len(r)
        for q in r[:10]: print('ZFIGHT', q)
    print('ZFIGHT total', bad)

    J = make_joints(tier)
    solve = make_solver(tier, J)
    S = Matrix.Scale(k, 4)
    poses = {}
    for w, d in b.weapons.items():
        W, G, miss = solve(d)
        D = {}
        for p, (jn, par, at) in J.items():
            A = W[par].inverted() @ W[p]
            JM = Matrix.Translation(-V(at)) @ A @ Matrix.Translation(V(at))
            D[jn] = [round(x, 5) for x in (*(JM.translation * k), *[JM[i][j] for i in range(3) for j in range(3)])]
        poses[w] = D
        low = min((C.inverted() @ (C @ S @ G @ S.inverted() @ C.inverted() @ v.co))[1] for n, (o, p) in objs.items() if p == 'W:' + w for v in o.data.vertices)
        print('SENJATA', w, 'lengan lepas', round(miss, 2), 'titik terendah', round(low, 2))

    json.dump(dict(
        tier=tier, height=height, k=k, meshes=info,
        joints={p: [j, par, [round(c * k, 5) for c in at]] for p, (j, par, at) in J.items()},
        root=[0, round(3.00 * k, 5), 0],
        grip=[round(c * k, 5) for c in (b.shx, GRIP_Y, 0)],
        weapons={w: dict(hold=d['hold'], off=d['off'] and round(d['off'] * k, 4), pose=poses[w]) for w, d in b.weapons.items()},
    ), open(f'{OUT}/Pirate_{tier}.json', 'w'), indent=1)

    F = Matrix.Rotation(math.pi, 4, 'Z')
    for o, _ in objs.values(): o.matrix_world = F
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/Pirate_{tier}.glb', export_format='GLB', export_apply=True)
    for o, _ in objs.values(): o.matrix_world = Matrix()
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/Pirate_{tier}.blend')

    # ---------- Render preview (termasuk close-up kepala & pose senjata)
    sc.render.engine = 'BLENDER_EEVEE'
    sc.view_settings.view_transform = 'Standard'
    w_bg = bpy.data.worlds.new('w')
    sc.world = w_bg; w_bg.use_nodes = True
    w_bg.node_tree.nodes['Background'].inputs[0].default_value = (.64, .74, .86, 1)
    w_bg.node_tree.nodes['Background'].inputs[1].default_value = .82
    for rot, en, col in (((.70, .32, .48), 2.5, (1, .96, .88)), ((-.85, -.5, 0), .85, (.75, .88, 1))):
        l = bpy.data.lights.new('s', 'SUN'); l.energy = en; l.color = col
        o = bpy.data.objects.new('s', l); o.rotation_euler = rot; sc.collection.objects.link(o)
    bpy.ops.mesh.primitive_plane_add(size=200)
    g = bpy.context.object; gm2 = bpy.data.materials.new('g'); gm2.use_nodes = True
    gm2.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.44, .42, .38, 1)
    gm2.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1
    gm2.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0
    g.data.materials.append(gm2)

    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam
    h = height
    def shot(name, wname, pos, tgt, size=(800, 1000), lens=60):
        W, G, _ = solve(b.weapons.get(wname))
        GL = W['LeftHand'] @ Matrix.Translation((-b.shx, GRIP_Y, 0))
        for n, (o, p) in objs.items():
            wp = p.startswith('W:')
            o.hide_render = (p not in (f'W:{wname}', f'W:{wname}_Off')) if wp else False
            o.matrix_world = C @ S @ (GL if p.endswith('_Off') else G if wp else W[p]) @ S.inverted() @ C.inverted()
        P, Q = [C @ V(v) for v in (pos, tgt)]
        cam.location = P; cam.rotation_euler = (Q - P).to_track_quat('-Z', 'Y').to_euler()
        cam.data.lens = lens; sc.render.resolution_x, sc.render.resolution_y = size
        sc.render.filepath = f'{out}/{tier}_{name}.png'
        bpy.ops.render.render(write_still=True)

    ws = list(b.weapons)
    t = (0, h * .54, 0)
    shot('front', None, (0, h * .58, -h * 2.55), t)
    shot('q', None, (-h * 1.25, h * .80, -h * 2.20), t)
    shot('back', None, (h * 1.05, h * .80, h * 2.35), t)
    shot('face', None, (-h * .24, h * .92, -h * .85), (0, h * .86, 0), (760, 760))
    for i, wname in enumerate(ws):
        shot(f'hold{i + 1}', wname, (-h * 1.25, h * .78, -h * 2.15), (h * .10, h * .54, 0), (960, 960), 52)

def _sheet(tier, out):
    from PIL import Image
    f = sorted(q for q in os.listdir(out) if q.startswith(tier + '_') and q.endswith('.png') and 'sheet' not in q)
    A = [Image.open(f'{out}/{n}').convert('RGB') for n in f]
    A = [a.resize((round(a.width * 600 / a.height), 600)) for a in A]
    R = [[]]
    for a in A:
        if sum(b.width for b in R[-1]) + a.width > 2400: R.append([])
        R[-1].append(a)
    im = Image.new('RGB', (max(sum(b.width for b in r) for r in R), 600 * len(R)))
    for j, r in enumerate(R):
        x = 0
        for a in r: im.paste(a, (x, 600 * j)); x += a.width
    im.save(f'{out}/{tier}_sheet.png')
    print('LEMBAR', f'{out}/{tier}_sheet.png', f)

def run(tier, height, outfit_fn, weapons):
    if bpy:
        return _build(tier, height, outfit_fn, weapons, sys.argv[sys.argv.index('--') + 1])
    import msvcrt
    out = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else tempfile.mkdtemp()
    os.makedirs(out, exist_ok=True)
    for q in os.listdir(out):
        if q.startswith(tier + '_'): os.remove(f'{out}/{q}')
    lock = None
    while lock is None:
        for i in (0, 1):
            fh = open(f'{tempfile.gettempdir()}/skeleton_blender_{i}.lock', 'w')
            try:
                msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1); lock = fh; break
            except OSError:
                fh.close()
        else:
            time.sleep(1)
    r = subprocess.run([
        r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe',
        '--background', '--python-exit-code', '1', '--python', os.path.abspath(sys.argv[0]), '--', out
    ], capture_output=True, text=True, encoding='utf8', errors='replace')
    lock.close()
    print('\n'.join(q for q in r.stdout.splitlines() if q.split(' ')[0] in ('TRIS', 'TINGGI', 'ZFIGHT', 'SENJATA')))
    if r.returncode:
        print(r.stdout[-1500:], r.stderr[-3000:])
        sys.exit(1)
    _sheet(tier, out)
