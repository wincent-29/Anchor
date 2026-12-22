# Animasi final Captain's Greatsword: Slash (serangan biasa), Leap (Lion Leap), Sweep (Mastery), Idle (memegang).
#   python captains_greatsword_moves.py [folder lembar cek]   -> ../CaptainsGreatsword{Slash,Leap,Sweep,Idle}.json + .rbxmx
# Beda dari animate.py: tangan ditulis relatif DADA, tangan kiri otomatis di gagang, mata bilah ikut arah tebasan, dan badan bisa salto penuh.
# BEAT sama dengan src/shared/Config/Moves/CaptainsGreatsword.luau. Maju digerakkan kode; tinggi salto ada di animasi (lift).
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); MODELS = os.path.normpath(f'{HERE}/../../models'); sys.path[:0] = [HERE, f'{MODELS}/source']
BLENDER = r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
IN_BLENDER = 'bpy' in sys.modules
TIP, LEFT = 6.9, 1.02    # ujung bilah & pusat tangan kiri dari pusat genggaman tangan kanan (sama dengan captains_greatsword.py)

# Detik sejak tombol ditekan. Hit..HitEnd = hitbox aktif. Sweep dihitung dari tekanan kedua.
BEAT = dict(
    Slash=dict(Coil=.42, Hit=.62, HitEnd=.76, Follow=.92, Dodge=1.05, End=1.40),
    Leap=dict(Crouch=.28, Takeoff=.40, Apex=.62, Open=.80, Hit=.94, Land=.98, Press=1.00, PressEnd=1.50, Dodge=1.45, Rise=1.62, End=1.95),
    Sweep=dict(Coil=.30, Hit=.48, HitEnd=.66, Follow=.82, Dodge=1.00, End=1.35))
LEAP_HEIGHT = 5.0

# pelvis = geser; hip/waist = (condong, putar kiri+, miring); rh = genggaman kanan relatif dada
# blade = (azimut kanan+, elevasi, putar mata bilah: 0 tegak, 90 mendatar). (190, 40, 0) = (10, 140, 180): arah sama, dipilih supaya jalur antar pose lewat sisi yang benar
# rf/lf = telapak (x, y, z, angkat, putar); flip = putaran salto; lift = tinggi badan dari tanah
P = lambda **k: {**dict(flip=(0,), lift=(0,), head=(0, 0), two=(1,), lh=(-1.5, -1.0, -.35)), **k}
carry = P(pelvis=(0, -.06, 0), hip=(0, -6, 0), waist=(-2, -6, 0), rh=(.8, .4, -1.3), blade=(190, 40, 0), two=(0,), rf=(.65, 0, .3, 0, -18), lf=(-.6, 0, -.25, 0, 6))
wide = dict(rf=(1.0, 0, .75, 0, -45), lf=(-.85, 0, -.85, 0, 0))
# --- serangan biasa: kanan ke kiri
s_coil = P(pelvis=(.15, -.45, .3), hip=(-4, -34, 0), waist=(-4, -34, 0), rh=(.8, .05, -1.5), blade=(150, 14, 70), **wide)
s_hit = P(pelvis=(.05, -.55, .05), hip=(-10, -14, 0), waist=(-8, -10, 0), rh=(.62, .15, -1.5), blade=(62, 4, 88), **wide)
s_mid = P(pelvis=(0, -.6, -.15), hip=(-12, 14, 0), waist=(-10, 22, 0), rh=(.42, .3, -1.6), blade=(0, 0, 90), **wide)
s_end = P(pelvis=(-.1, -.6, -.25), hip=(-10, 38, 0), waist=(-8, 40, 0), rh=(.25, .1, -1.64), blade=(-74, 0, 90), rf=(.9, .1, .85, -28, -20), lf=(-.85, 0, -.85, 0, 10))
s_follow = P(pelvis=(-.15, -.55, -.2), hip=(-6, 42, 0), waist=(-4, 40, 0), rh=(.12, .0, -1.6), blade=(-112, 14, 80), rf=(.9, .15, .8, -35, -10), lf=(-.85, 0, -.85, 0, 14))
# --- Lion Leap
crouch = P(pelvis=(0, -1.05, .25), hip=(-22, -14, 0), waist=(-12, -12, 0), rh=(.85, -.3, -1.4), blade=(-22, 170, 190), rf=(.8, 0, .65, 0, -20), lf=(-.7, 0, -.6, 0, 5), head=(6, 0))
takeoff = P(pelvis=(0, .05, -.2), hip=(-14, 0, 0), waist=(6, 0, 0), rh=(.2, 1.35, -1.2), blade=(0, 118, 180), rf=(.55, .5, .75, -50, 0), lf=(-.55, 1.3, -.8, -10, 0), lift=(.9,), flip=(-25,), head=(4, 0))
tuck = dict(rf=(.55, 1.45, -.85, -20, 0), lf=(-.55, 1.25, -.7, -25, 0))
apex = P(pelvis=(0, 0, 0), hip=(-22, 0, 0), waist=(-14, 0, 0), rh=(.2, 1.35, -1.3), blade=(0, 165, 180), lift=(LEAP_HEIGHT,), flip=(-180,), head=(-30, 0), **tuck)
open_ = P(pelvis=(0, 0, 0), hip=(6, 0, 0), waist=(12, 0, 0), rh=(.2, 1.5, -1.15), blade=(0, 135, 180), rf=(.55, .5, .75, -50, 0), lf=(-.55, .95, -.75, -10, 0), lift=(2.6,), flip=(-325,), head=(-14, 0))
low = dict(rf=(.75, 0, 1.0, 0, -22), lf=(-.75, 0, -1.05, 0, 6))
slam = P(pelvis=(0, -1.1, -.1), hip=(-30, 2, 0), waist=(-18, 0, 0), rh=(.3, .25, -1.6), blade=(0, -15, 180), flip=(-360,), head=(-8, 0), **low)
settle = {**slam, 'pelvis': (0, -1.2, -.05), 'hip': (-32, 2, 0), 'waist': (-20, 0, 0), 'blade': (0, -13, 180)}
rise = P(pelvis=(0, -.6, .1), hip=(-18, -4, 0), waist=(-12, -6, 0), rh=(.45, -.15, -1.55), blade=(22, 24, 190), flip=(-360,), **low)
over = dict(blade=(10, 140, 180))   # pose siaga yang didatangi lewat atas kepala
carry_over = {**carry, **over}; carry2 = {**carry_over, 'flip': (-360,)}; carry3 = {**carry, 'flip': (-360,)}
s_lift = P(pelvis=(-.05, -.3, -.1), hip=(-4, 16, 0), waist=(-3, 10, 0), rh=(.7, .45, -1.5), blade=(0, 84, 150), rf=(.8, .05, .6, -15, -12), lf=(-.75, 0, -.6, 0, 10))
# --- sapuan Mastery: kiri ke kanan, rendah; pinggul ikut berputar
w_coil = P(pelvis=(-.1, -.95, .1), hip=(-10, 44, 0), waist=(-8, 40, 0), rh=(.1, -.3, -1.6), blade=(-128, 2, 90), flip=(-360,), rf=(.8, 0, .95, 0, 0), lf=(-.8, 0, -.95, 0, 20))
w_hit = P(pelvis=(0, -1.0, 0), hip=(-14, 26, 0), waist=(-12, 24, 0), rh=(.3, -.35, -1.62), blade=(-62, -8, 90), flip=(-360,), rf=(.8, 0, .95, 0, -10), lf=(-.8, 0, -.95, 0, 12))
w_mid = P(pelvis=(.05, -1.0, -.05), hip=(-14, 8, 0), waist=(-12, 8, 0), rh=(.5, -.35, -1.6), blade=(12, -9, 90), flip=(-360,), rf=(.85, 0, .95, 0, -28), lf=(-.8, 0, -.95, 0, 0))
w_end = P(pelvis=(.1, -.9, .05), hip=(-10, -28, 0), waist=(-8, -20, 0), rh=(.7, -.25, -1.5), blade=(104, -7, 90), flip=(-360,), rf=(.95, 0, .9, 0, -55), lf=(-.8, .1, -.9, -20, -20))
w_follow = P(pelvis=(.12, -.7, .1), hip=(-6, -38, 0), waist=(-4, -30, 0), rh=(.75, .0, -1.45), blade=(150, 12, 75), flip=(-360,), rf=(.95, 0, .9, 0, -60), lf=(-.8, .15, -.85, -28, -25))

smooth = lambda t: t * t * (3 - 2 * t); line = lambda t: t; inn = lambda t: t ** 1.6; out = lambda t: 1 - (1 - t) ** 2
def keys():
    s, l, w = BEAT['Slash'], BEAT['Leap'], BEAT['Sweep']; m = lambda b: (b['Hit'] + b['HitEnd']) / 2
    breath = {**carry, 'rh': (.8, .45, -1.29), 'blade': (190, 41.5, 0)}
    return dict(
        Slash=[(0, carry, smooth), (s['Coil'], s_coil, smooth), (s['Hit'], s_hit, inn), (m(s), s_mid, line), (s['HitEnd'], s_end, line), (s['Follow'], s_follow, out), (1.14, s_lift, smooth), (s['End'], carry_over, smooth)],
        Leap=[(0, carry_over, smooth), (l['Crouch'], crouch, smooth), (l['Takeoff'], takeoff, inn), (l['Apex'], apex, line), (l['Open'], open_, line), (l['Land'], slam, inn), (l['PressEnd'], settle, out), (l['Rise'], rise, smooth), (l['End'], carry2, smooth)],
        Sweep=[(0, settle, smooth), (w['Coil'], w_coil, smooth), (w['Hit'], w_hit, inn), (m(w), w_mid, line), (w['HitEnd'], w_end, line), (w['Follow'], w_follow, out), (w['End'], carry3, smooth)],
        Idle=[(0, carry, smooth), (1.6, breath, smooth), (3.2, carry, smooth)])

if not IN_BLENDER:
    import numpy as np
    from r15 import *
    from r15 import R
    PIVOT = np.array([0, 2.9, 0])
    def blade_axes(az, el, roll):   # arah bilah + arah mata bilah
        a, e, r = np.radians([az, el, roll]); d = np.array([np.sin(a) * np.cos(e), np.sin(e), -np.cos(a) * np.cos(e)])
        up = np.array([-np.sin(a) * np.sin(e), np.cos(e), np.cos(a) * np.sin(e)]); side = np.array([np.cos(a), 0, np.sin(a)]); return d, up * np.cos(r) + side * np.sin(r)
    BL = np.array([[x, y, z] for z in np.linspace(-6.6, -1.0, 13) for y in (-.27, 0, .27) for x in (-.1, .1)] + [[0, y, -.7] for y in (-1.2, -.6, 0, .6, 1.2)] + [[0, 0, z] for z in (1.7, 2.1)]) + GRIP
    def depth(W, pts):   # seberapa dalam titik senjata masuk ke kotak badan
        r = []
        for n, (Rm, p) in W.items(): q = (pts - p) @ Rm; r.append(np.maximum(0, (np.array(SIZE[n]) / 2 - np.abs(q)).min(1)))
        return np.array(r)
    def chain(torso, side, q):
        ua = step(torso, side + 'UpperArm', rv(q[:3])); la = step(ua, side + 'LowerArm', rv([q[3], 0, 0])); return ua, la, step(la, side + 'Hand', rv(q[4:]))
    def arms(torso, body, rh, lh, two, d, edge, guesses, signs=(1, -1), prev=None, pull=None):   # kedua lengan dihitung bersama: genggaman kanan boleh bergeser sedikit supaya kiri tetap sampai
        rest = np.array([.4, 0, .15, .6, 0, 0, 0, .4, 0, -.15, .6, 0, 0, 0]); best = None
        for sg in signs:
            def err(q):
                A, B = chain(torso, 'Right', q[:7]), chain(torso, 'Left', q[7:]); h, k = A[2], B[2]; g = h[1] + h[0] @ GRIP; gl = k[1] + k[0] @ GRIP
                e = [(g - rh) * 2, (-h[0][:, 2] - d) * 6, (gl - (lh * (1 - two) + (g + h[0][:, 2] * LEFT) * two)) * 12, (k[0][:, 2] - h[0][:, 2]) * 3 * two, (h[0][:, 1] - sg * edge) * (1.5 if pull is None else 1.5 * max(0, 1 - pull[1]))]
                for x, la in ((1, A[1]), (-1, B[1])):
                    for c in (la[1], la[1] + la[0] @ np.array([0, .27, 0])): p = torso[0].T @ (c - torso[1]); e.append([3 * max(0, min(1.42 - p[0] * x, .95 + p[2]))])
                for w in (h, k): p = torso[0].T @ (w[1] - torso[1]); e.append([5 * max(0, min(1.4 - abs(p[0]), .95 + p[2], 1.0 - p[1]))])   # telapak di luar dada
                for u in (q[:7], q[7:]): e.append([min(u[3], 0) * 6, max(u[3] - 2.3, 0) * 6, max(np.linalg.norm(u[4:]) - 1.4, 0) * 2])
                e.append(depth({**body, 'RightUpperArm': A[0], 'LeftUpperArm': B[0]}, h[1] + BL @ h[0].T).max(0) * 10); e.append((q - rest) * .1); prev is not None and e.append((q - prev) * .9); pull is not None and e.append((q - pull[0]) * pull[1]); return np.concatenate([np.atleast_1d(v) for v in e])
            for g in guesses:
                r = least_squares(err, g, max_nfev=60)
                if best is None or r.cost < best[0].cost: best = r, sg
        q = best[0].x; return q, best[1], chain(torso, 'Right', q[:7]), chain(torso, 'Left', q[7:])
    START = [np.array(g, float) for g in ((.5, 0, .2, .8, 0, 0, 0), (1.4, 0, .4, .6, .3, 0, 0), (1.3, .8, -.3, .8, 0, .5, 0), (1.3, -.8, .3, .8, 0, -.5, 0), (2.4, 0, .3, .8, 0, 0, 0))]
    START = [np.r_[g, g * [1, -1, -1, 1, 1, -1, -1]] for g in START]
    def solve_leg(pelvis, side, ankle, footrot, pole):   # seperti r15.solve_leg, tetapi poros lutut diambil dari bidang kaki supaya tidak berbalik saat lutut tertekuk penuh
        _, c0, _ = J[side + 'UpperLeg']; hip = pelvis[1] + pelvis[0] @ c0; a, b = .92, 1.009; d = ankle - hip; L = np.linalg.norm(d); miss = max(L - (a + b) * .999, 0); u = d / L; L = np.clip(L, .45, (a + b) * .999)
        f = pole - u * (pole @ u); f /= np.linalg.norm(f); x = np.cross(u, f); c = (a * a + L * L - b * b) / (2 * a * L); knee = hip + u * a * c + f * a * np.sqrt(max(1 - c * c, 0)); foot = hip + u * L
        def frame(p, q): y = (p - q) / np.linalg.norm(p - q); return np.stack([x, y, np.cross(x, y)], 1)
        ul, ll = frame(hip, knee), frame(knee, foot); U = step(pelvis, side + 'UpperLeg', pelvis[0].T @ ul); Lw = step(U, side + 'LowerLeg', ul.T @ ll); return None, (U, Lw, step(Lw, side + 'Foot', ll.T @ footrot)), miss
    def torso_of(v):
        W = {}; root = (np.eye(3), np.array([0, HIP_Y, 0])); W['LowerTorso'] = step(root, 'LowerTorso', eul(*v['hip']), v['pelvis']); W['UpperTorso'] = step(W['LowerTorso'], 'UpperTorso', eul(*v['waist'])); return W
    def place(v, p): return eul(v['flip'][0], 0, 0) @ (p - PIVOT) + PIVOT + [0, v['lift'][0], 0]
    def aim(v):   # ujung bilah menurut pose, tanpa IK (untuk jejak titik di lembar)
        v = {k: np.array(q, float) for k, q in v.items()}; t = torso_of(v)['UpperTorso']; return place(v, t[1] + t[0] @ v['rh'] + blade_axes(*v['blade'])[0] * TIP)
    def solve(v, guess=None, smooth_time=False, signs=(1, -1), pull=None):   # pose -> matriks dunia tiap bagian badan + laporan meleset
        v = {k: np.array(q, float) for k, q in v.items()}; W = torso_of(v); t = W['UpperTorso']
        half = R.from_matrix(t[0].T @ eul(v['head'][0], v['head'][1], 0)).as_rotvec(); half *= min(1, np.radians(70) / (np.linalg.norm(half) + 1e-9)); W['Head'] = step(t, 'Head', rv(half))
        m3 = 0
        for s in ('Right', 'Left'):
            f = v[s[0].lower() + 'f']; fr = eul(f[3], f[4], 0); pole = fr @ np.array([0, 0, -1.]); pole[1] = .15
            _, c, m = solve_leg(W['LowerTorso'], s, f[:3] + [0, .262, 0], fr, pole / np.linalg.norm(pole)); m3 = max(m3, m)
            for n, w in zip(('UpperLeg', 'LowerLeg', 'Foot'), c): W[s + n] = w
        d, edge = blade_axes(*v['blade']); two = float(v['two'][0]); rh = t[1] + t[0] @ v['rh']
        q, sg, A, B = arms(t, dict(W), rh, t[1] + t[0] @ v['lh'], two, d, edge, [guess[0]] if guess else START, (guess[1],) if guess else signs, guess[0] if guess and smooth_time else None, pull); h, k = A[2], B[2]
        pts = h[1] + BL @ h[0].T; dp = depth({**W, 'RightUpperArm': A[0], 'LeftUpperArm': B[0], 'LeftLowerArm': B[1]}, pts); names = [*W, 'RightUpperArm', 'LeftUpperArm', 'LeftLowerArm']
        g = h[1] + h[0] @ GRIP; m1 = np.linalg.norm(g - rh); m2 = np.linalg.norm(k[1] + k[0] @ GRIP - (g + h[0][:, 2] * LEFT)); ax = float(np.degrees(np.arccos(np.clip(k[0][:, 2] @ h[0][:, 2], -1, 1))))
        for s, c in (('Right', A), ('Left', B)):
            for n, w in zip(('UpperArm', 'LowerArm', 'Hand'), c): W[s + n] = w
        F = eul(v['flip'][0], 0, 0); W = {n: (F @ r, place(v, p)) for n, (r, p) in W.items()}; h = W['RightHand']
        low = min((W[s + 'Foot'][1] + W[s + 'Foot'][0] @ (np.array(SIZE[s + 'Foot']) / 2 * [a, -1, b]))[1] for s in ('Left', 'Right') for a in (-1, 1) for b in (-1, 1))
        return dict(W={n: np.c_[r, p].tolist() for n, (r, p) in W.items()}, tip=(h[1] + h[0] @ (GRIP - [0, 0, TIP])).tolist(),
                    miss=[round(float(x), 2) for x in (m1, m2, m3)], T=locals_of(W, v), axis=round(ax), foot=round(float(low), 2), two=two,
                    pierce={n: round(float(x), 2) for n, x in zip(names, dp.max(1)) if x > .05}), (q, sg)
    PARENT = {n: J[n][0] for n in J}
    def locals_of(W, v):   # putaran sendi (isi Pose.CFrame) dari matriks dunia yang sudah disalto
        T = {n: (W[p][0].T if p in W else np.eye(3)) @ W[n][0] for n, p in PARENT.items()}; _, c0, c1 = J['LowerTorso']; r, p = W['LowerTorso']
        return dict(rot={n: [round(float(x), 5) for x in R.from_matrix(m).as_quat()] for n, m in T.items()}, pelvis=[round(float(x), 4) for x in p - [0, HIP_Y, 0] - c0 + r @ c1])
    def at(K, t):
        for (a, p, _), (b, q, e) in zip(K, K[1:]):
            if t <= b + 1e-9: k = e(max(0, t - a) / (b - a)); return {n: np.array(p[n], float) * (1 - k) + np.array(q[n], float) * k for n in p}
        return K[-1][1]

def draw_body(W, size):   # dipanggil di Blender; dipakai juga oleh captains_greatsword_sketch.py
    from sketch_kit import mesh
    for n, m in W.items():
        c = 'skin' if n in ('Head', 'LeftHand', 'RightHand') else 'boot' if 'Foot' in n else 'pants' if 'Leg' in n or n == 'LowerTorso' else 'armR' if n.startswith('Right') and 'Arm' in n else 'man'
        s = [q / 2 - .01 for q in size[n]]; vs = [[sum(m[i][k] * (a, b_, c_)[k] * s[k] for k in range(3)) + m[i][3] for i in range(3)] for a in (-1, 1) for b_ in (-1, 1) for c_ in (-1, 1)]
        mesh(vs, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], c)
        if n == 'Head':   # mata, supaya arah wajah terbaca
            for x in (-.25, .25):
                vs = [[sum(m[i][k] * p[k] for k in range(3)) + m[i][3] for i in range(3)] for p in ((x - .07, 0, -.6), (x + .07, 0, -.6), (x + .07, .26, -.6), (x - .07, .26, -.6))]; mesh(vs, [(0, 1, 2, 3)], 'eye')

FPS = 60; SIGN = int(os.environ.get('SIGN', 1))   # sisi tangan terhadap mata bilah
def mix_to(frames, ids, weight, goal):   # sendi dibaurkan ke pose `goal` seberat weight(i): akhir gerak = Idle persis, awal Sweep = pose Leap persis
    for i in ids:
        f = frames[i]; k = weight(i); T = {n: R.from_quat(q) * R.from_rotvec((R.from_quat(q).inv() * R.from_quat(goal['T'][n])).as_rotvec() * k) for n, q in f['T'].items()}
        repose(f, T, np.array(f['pelvis']) * (1 - k) + np.array(goal['pelvis']) * k)
def calm(frames, limit=55, pad=5):   # IK kadang pindah solusi dalam 1 frame: seluruh lengan diganti putaran halus melintasi lompatan itu
    arm = [s + p for s in ('Left', 'Right') for p in ('UpperArm', 'LowerArm', 'Hand')]
    i = 1
    while i < len(frames):
        if max(np.degrees((R.from_quat(frames[i - 1]['T'][n]).inv() * R.from_quat(frames[i]['T'][n])).magnitude()) for n in arm) > limit:
            a, b = max(i - 1 - pad, 0), min(i + pad, len(frames) - 1); A = {n: R.from_quat(frames[a]['T'][n]) for n in arm}; D = {n: (A[n].inv() * R.from_quat(frames[b]['T'][n])).as_rotvec() for n in arm}
            for j in range(a + 1, b): f = frames[j]; repose(f, {n: A[n] * R.from_rotvec(D[n] * (j - a) / (b - a)) if n in D else R.from_quat(q) for n, q in f['T'].items()}, np.array(f['pelvis']))
            i = b
        i += 1
def repose(f, T, pel):   # sendi -> matriks dunia + laporan
        W = {}
        for n in ['LowerTorso', 'UpperTorso', 'Head'] + [s + p for s in ('Left', 'Right') for p in ('UpperArm', 'LowerArm', 'Hand', 'UpperLeg', 'LowerLeg', 'Foot')]:
            p = J[n][0]; W[n] = step(W.get(p, (np.eye(3), np.array([0, HIP_Y, 0]))), n, T[n].as_matrix(), pel if n == 'LowerTorso' else np.zeros(3))
        h = W['RightHand']; use = [n for n in W if n not in ('RightHand', 'RightLowerArm')]; dp = depth({n: W[n] for n in use}, h[1] + BL @ h[0].T).max(1)
        low = min((W[s + 'Foot'][1] + W[s + 'Foot'][0] @ (np.array(SIZE[s + 'Foot']) / 2 * [x, -1, z]))[1] for s in ('Left', 'Right') for x in (-1, 1) for z in (-1, 1))
        f.update(pelvis=[round(float(x), 4) for x in pel], T={n: [round(float(x), 5) for x in q.as_quat()] for n, q in T.items()}, W={n: np.c_[w[0], w[1]].round(5).tolist() for n, w in W.items()}, tip=(h[1] + h[0] @ (GRIP - [0, 0, TIP])).tolist(),
                 m=dict(miss=[0, float(np.linalg.norm(W['LeftHand'][1] + W['LeftHand'][0] @ GRIP - (h[1] + h[0] @ (GRIP + [0, 0, LEFT])))), 0], axis=0, two=f['m']['two'], foot=float(low), pierce={n: round(float(x), 2) for n, x in zip(use, dp) if x > .05}))
def build(name, K, start=None, cont=None, back=None, goal=None):
    import time; length = K[-1][0]; frames = []; g = start; bad = []; worst = [0, 0, 0, 0, 0, 9, 9]
    for i in range(round(length * FPS) + 1):
        t = i / FPS; v = at(K, t); p, g = solve(v, g, smooth_time=i > 0 or bool(cont), pull=(np.array(goal['q']), .9 * smooth((t - back) / (length - back))) if back and t > back else None)
        frames.append(dict(t=round(t, 4), travel=0, pelvis=p['T']['pelvis'], T=p['T']['rot'], W={n: [[round(x, 5) for x in r] for r in w] for n, w in p['W'].items()}, tip=p['tip'], q=[float(x) for x in g[0]], m=p))
    if cont: n = 9; mix_to(frames, range(n), lambda i: 1 - smooth(i / n), cont)
    if back: n0 = round((back + (length - back) * (.2 if cont else .5)) * FPS); N = len(frames) - 1 - n0; mix_to(frames, range(n0 + 1, n0 + N + 1), lambda i: smooth((i - n0) / N), goal)
    calm(frames)
    for f in frames:
        p, t = f['m'], f['t']; two = p['two'] > .99
        m = p['miss']; worst[1] = max(worst[1], m[1] if two else 0); worst[2] = max(worst[2], m[2]); worst[3] = max(worst[3], p['axis'] if two else 0); worst[5] = min(worst[5], p['foot']); worst[6] = min(worst[6], f['tip'][1])
        for n, x in p['pierce'].items(): bad.append((round(t, 2), n, x))
    deg = lambda a, b, n: np.degrees((R.from_quat(a['T'][n]).inv() * R.from_quat(b['T'][n])).magnitude())
    jump = sorted(((round(deg(a, b, n)), n, a['t']) for a, b in zip(frames, frames[1:]) for n in a['T']), reverse=True)[:3]
    print(name, f'{length:.2f} dtk | tangan kiri lepas {worst[1]:.2f} sumbu {worst[3]} | kaki {worst[2]:.2f} telapak terendah {worst[5]:.2f} | ujung bilah terendah {worst[6]:.2f} | putaran/frame', jump)
    deep = {}
    for t, n, x in bad: deep[n] = max(deep.get(n, (0, 0)), (x, t))
    print('   tembus terdalam (stud, detik):', deep); return frames, g

KIDS = {'HumanoidRootPart': ['LowerTorso'], 'LowerTorso': ['UpperTorso', 'LeftUpperLeg', 'RightUpperLeg'], 'UpperTorso': ['Head', 'LeftUpperArm', 'RightUpperArm']}
for s_ in ('Left', 'Right'): KIDS.update({s_ + 'UpperArm': [s_ + 'LowerArm'], s_ + 'LowerArm': [s_ + 'Hand'], s_ + 'UpperLeg': [s_ + 'LowerLeg'], s_ + 'LowerLeg': [s_ + 'Foot']})
def rbxmx(name, frames, fast, only=None, loop=False):   # sama dengan to_rbxmx.py + Weight per sendi & Loop; fast = (dari, sampai) yang disimpan 60 fps
    uid = [0]
    def item(cls, props, kids=''): uid[0] += 1; return f'<Item class="{cls}" referent="R{uid[0]}"><Properties>{props}</Properties>{kids}</Item>'
    def pose(fr, part):
        use = part != 'HumanoidRootPart' and (only is None or part in only); m = R.from_quat(fr['T'][part] if use else [0, 0, 0, 1]).as_matrix().ravel(); p = fr['pelvis'] if use and part == 'LowerTorso' else (0, 0, 0)
        cf = ''.join(f'<{k}>{v:.5f}</{k}>' for k, v in zip(('X', 'Y', 'Z', *(f'R{i}{j}' for i in range(3) for j in range(3))), (*p, *m)))
        return item('Pose', f'<string name="Name">{part}</string><CoordinateFrame name="CFrame">{cf}</CoordinateFrame><token name="EasingStyle">0</token><token name="EasingDirection">0</token><float name="Weight">{int(use)}</float>', ''.join(pose(fr, k) for k in KIDS.get(part, [])))
    step_ = 6 if loop else 2; keep = [f for i, f in enumerate(frames) if i % step_ == 0 or fast[0] <= f['t'] <= fast[1] or i == len(frames) - 1]
    ks = ''.join(item('Keyframe', f'<string name="Name">Keyframe</string><float name="Time">{f["t"]:.5f}</float>', pose(f, 'HumanoidRootPart')) for f in keep)
    open(f'{HERE}/../{name}.rbxmx', 'w').write('<roblox version="4">' + item('KeyframeSequence', f'<string name="Name">{name}</string><bool name="Loop">{str(loop).lower()}</bool><token name="Priority">{2 if loop else 4}</token>', ks) + '</roblox>')

def sheet(name, frames, folder, times=None, cols=8, yaw=.85, S=250):   # lembar siluet polos untuk dicek mata
    from PIL import Image, ImageDraw
    n = 16; W = Image.new('RGB', (cols * S, -(-n // cols) * S), (38, 40, 52)); c, s = np.cos(yaw), np.sin(yaw); cam = np.array([[c, 0, s], [-s * .3, 1, c * .3], [-s, -.3, c]]); Z = 17
    for k in range(n):
        f = frames[round(k / (n - 1) * (len(frames) - 1))]; D = ImageDraw.Draw(W); o = np.array([k % cols * S + S / 2, k // cols * S + S - 55]); faces = []; w = {q: np.array(m) for q, m in f['W'].items()}
        h = w['RightHand']; g = h[:, :3] @ GRIP + h[:, 3]; parts = [(m[:, :3], m[:, 3], np.array(SIZE[q]) / 2, (120, 160, 235) if 'Right' in q else (235, 200, 160) if q == 'Head' else (205, 210, 225)) for q, m in w.items()]
        for z0, z1, y, x, col in ((-TIP, -.7, .27, .06, (240, 240, 250)), (-.8, -.6, 1.25, .08, (240, 190, 70)), (-.6, 2.1, .14, .14, (190, 50, 40))): parts.append((h[:, :3], g + h[:, :3] @ np.array([0, 0, (z0 + z1) / 2]), np.array([x, y, (z1 - z0) / 2]), col))
        for M, p, hf, col in parts:
            for ax in range(3):
                for sg in (-1, 1):
                    a, b = [x for x in range(3) if x != ax]; V = []
                    for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)): v = np.zeros(3); v[ax] = sg; v[a] = i; v[b] = j; V.append(cam @ (M @ (v * hf) + p))
                    nn = cam @ (M[:, ax] * sg); nn[2] > 0 and faces.append((np.mean(V, 0)[2], V, nn, col))
        D.line([tuple(o + np.array([x, 0])) for x in (-100, 100)], fill=(90, 90, 100))
        for _, V, nn, col in sorted(faces, key=lambda x: x[0]): L = .45 + .5 * max(0, nn @ np.array([-.4, .7, .6])); D.polygon([tuple(o + np.array([v[0], -v[1]]) * Z) for v in V], fill=tuple(int(x * L) for x in col), outline=(30, 30, 40))
        D.text((k % cols * S + 5, k // cols * S + 5), f"{name} {f['t']:.2f}", fill='yellow')
    W.save(f'{folder}/{name}.png')

def run_blender(script, folder): 
    r = subprocess.run([BLENDER, '--background', '--python-exit-code', '1', '--python', script, '--', folder], capture_output=True, text=True, errors='replace')
    if r.returncode: sys.exit((r.stdout + r.stderr)[-3000:])

if __name__ == '__main__':
    KEYS = keys(); B = BEAT; done = {}
    _, first = solve(at(KEYS['Idle'], 0), signs=(SIGN,))
    for n in ('Idle', 'Slash', 'Leap', 'Sweep'):
        start = first
        if n == 'Sweep': start = (np.array(done['Leap'][round(1.2 * FPS)]['q']), SIGN)   # lanjutan pose menancap di Leap
        done[n], _ = build(n, KEYS[n], start, done['Leap'][round(1.2 * FPS)] if n == 'Sweep' else None, dict(Slash=.98, Leap=1.58, Sweep=.86).get(n), done['Idle'][0] if n != 'Idle' else None)
        fast = dict(Idle=(9, 9), Slash=(0.5, .95), Leap=(.36, 1.05), Sweep=(.36, .85))[n]; name = f'CaptainsGreatsword{n}'
        if n in ('Idle', 'Slash'): continue   # klip ini sekarang dibuat tool_clips.py; di sini hanya jadi pose awal
        rbxmx(name, done[n], fast, ('RightUpperArm', 'RightLowerArm', 'RightHand') if n == 'Idle' else None, n == 'Idle')
        json.dump(dict(name=name, fps=FPS, beats=BEAT.get(n, {}), size=SIZE, frames=[{k: f[k] for k in ('t', 'travel', 'pelvis', 'T', 'W')} for f in done[n]]), open(f'{HERE}/../{name}.json', 'w'))
        if len(sys.argv) > 1: sheet(name, done[n], sys.argv[1])
