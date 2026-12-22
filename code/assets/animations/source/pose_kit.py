# Alat animasi bersama untuk semua tool (R15): pose badan + arah senjata -> klip. Dipakai tool_clips.py.
# Sudut derajat. Arah senjata = (yaw, pitch, roll) dunia: yaw 0 = depan, + = kiri; pitch + = naik; roll memutar bilah.
# Tangan ditulis di ruang dada (pusat UpperTorso; bahu di x +-0,97, y 0,6), jadi ikut badan berputar.
#   pel (geser pinggul)  hip, wst (pitch, yaw, roll)  head (pitch, yaw dunia)  rf, lf (x, y, z, yaw, pitch telapak)
#   rh + wd = tangan kanan & senjata.  Tangan kiri: grip = jarak di batang dari tangan kanan (+ ke ujung), atau lh + ld.
#   two = 1 -> kiri memegang batang, 0 -> lh + ld (boleh dibaurkan)
import json, os
import numpy as np
from scipy.spatial.transform import Rotation as R
from pose_fix import solve
from r15 import J, SIZE, HIP_Y, step, eul, rv
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 60
smooth = lambda t: t * t * (3 - 2 * t); line = lambda t: t
out = lambda p: (lambda t: 1 - (1 - t) ** p); inn = lambda p: (lambda t: t ** p)
LEAD = dict(pel=.05, hip=.05, rf=.03, lf=.03, wst=.025)   # badan mendahului senjata

mat = lambda d: d if np.shape(d) == (3, 3) else wrot(d)
def at(K, t, lead=False):
    o = {}
    for n in K[0][1]:
        s = min(max(t + (LEAD.get(n, 0) * min(1, t / .12) if lead else 0), 0), K[-1][0])
        for (a, p, _), (b, q, e) in zip(K, K[1:]):
            if s <= b + 1e-9:
                k = e((s - a) / (b - a))
                if n in ('wd', 'ld') and p[n] is not q[n]: A = mat(p[n]); o[n] = A @ rv(R.from_matrix(A.T @ mat(q[n])).as_rotvec() * k)
                else: o[n] = np.array(p[n], float) * (1 - k) + np.array(q[n], float) * k
                break
    return o
def way(yaw, pitch): y, p = np.radians([yaw, pitch]); return np.array([-np.sin(y) * np.cos(p), np.sin(p), -np.cos(y) * np.cos(p)])
def cut(d, to=None, frm=None, flat=False):   # senjata ke arah d = (yaw, pitch); mata bilah (-Y) menghadap arah ayunan: menuju `to`, atau datang dari `frm`
    a = way(*d); e = way(*to) - a if to else a - way(*frm); e -= a * (a @ e); e /= np.linalg.norm(e); return np.stack([np.cross(-e, -a), -e, -a], 1)

wrot = lambda d: R.from_euler('YXZ', [d[0], d[1], d[2]], degrees=True).as_matrix()
def align(a, b):
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); v = np.cross(a, b); c = a @ b
    if c < -.9999: return R.from_rotvec(np.pi * np.array([0, 0, 1.])).as_matrix()
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)

def leg(pelvis, side, ankle, footrot, pole):   # engsel lutut dari bidang paha-betis, jadi tidak terbalik saat betis terangkat
    hip = pelvis[1] + pelvis[0] @ J[side + 'UpperLeg'][1]; a, b = .92, 1.009; d = ankle - hip; L = np.linalg.norm(d); u = d / L; miss = max(L - (a + b) * .998, 0); L = min(L, (a + b) * .998)
    x = np.cross(np.array([0, 1., 0]), -pole); x -= u * (x @ u); x /= np.linalg.norm(x); f = np.cross(x, u); c = np.clip((a * a + L * L - b * b) / (2 * a * L), -1, 1); knee = hip + u * a * c + f * a * np.sqrt(1 - c * c); foot = hip + u * L
    def frame(top, bot): y = (top - bot) / np.linalg.norm(top - bot); return np.stack([x, y, np.cross(x, y)], 1)
    ul, ll = frame(hip, knee), frame(knee, foot); T = pelvis[0].T @ ul, ul.T @ ll, ll.T @ footrot
    U = step(pelvis, side + 'UpperLeg', T[0]); K = step(U, side + 'LowerLeg', T[1]); return T, (U, K, step(K, side + 'Foot', T[2])), miss

def same_side(K):   # bilah dua sisi: pilih sisi terdekat dengan pose sebelumnya supaya pedang tidak berputar percuma
    o = []; last = {}
    for t, p, e in K:
        p = dict(p)
        for n in ('wd', 'ld'):
            m = mat(p[n]); m = max((m, m @ rv([0, 0, np.pi])), key=lambda x: np.trace(last.get(n, m).T @ x)); p[n] = last[n] = m
        o.append((t, p, e))
    return o

def clip(name, K, off=(0, -.158, 0), lead=False, warp=None, loop=False, tool=None, roll=True, pin=(False, False), elbow=None, carry=None):
    off = np.array(off, float); F = []; twos = []; bad = dict(kaki=0, tanah=9); end = K[-1][0]; n = round(end * FPS) + 1
    if lead and tool in ('CaptainsGreatsword', 'DualDagger'): K = same_side(K)
    V = [at(K, i / FPS, lead) for i in range(n)]
    if lead:   # lembutkan sambungan antar pose (+-2 bingkai)
        ks = np.exp(-np.arange(-3, 4) ** 2 / 2.4); ks /= ks.sum(); near = lambda i: [(w / sum(ks[3 - r:4 + r]), i + j) for r in [min(3, i, n - 1 - i)] for w, j in zip(ks[3 - r:4 + r], range(-r, r + 1))]   # ujung klip tidak ikut bergeser
        V = [{k: R.from_matrix([mat(V[j][k]) for _, j in near(i)]).mean([w for w, _ in near(i)]).as_matrix() if k in ('wd', 'ld') else sum(w * V[j][k] for w, j in near(i)) for k in V[i]} for i in range(n)]
    hold = next((i for i, v in enumerate(V) if v['two'][0] > .99), None); rel = None
    for i, v in [*([(hold, V[hold])] if hold else []), *enumerate(V)]:   # bingkai memegang pertama dihitung dulu: menentukan putaran tangan kiri
        t = i / FPS; warp and warp(t, v); W, T = {}, {}; root = (np.eye(3), np.array([0, HIP_Y, 0]))
        h = eul(*v['hip']); W['LowerTorso'] = step(root, 'LowerTorso', h, v['pel']); T['LowerTorso'] = h
        w = eul(*v['wst']); W['UpperTorso'] = to = step(W['LowerTorso'], 'UpperTorso', w); T['UpperTorso'] = w
        hd = R.from_matrix(to[0].T @ eul(v['head'][0], v['head'][1], 0)).as_rotvec(); hd *= min(1, np.radians(70) / (np.linalg.norm(hd) + 1e-9)); T['Head'] = rv(hd); W['Head'] = step(to, 'Head', T['Head'])
        Rh = mat(v['wd']); g = to[1] + to[0] @ v['rh']; W['RightHand'] = Rh, g - Rh @ off; k = float(v['two'][0]); lg = to[1] + to[0] @ v['lh']; on = g - Rh[:, 2] * v['grip'][0]
        def palm(p):   # telapak searah lengan bawah, jari ke depan
            d = p - to[1] - to[0] @ J['LeftUpperArm'][1] + to[0] @ [.2, .3, .45]; d /= np.linalg.norm(d); x = to[0][:, 0] - d * (d @ to[0][:, 0]); x /= np.linalg.norm(x); return np.stack([x, -d, np.cross(x, -d)], 1)
        lr = mat(v['ld']) if tool == 'DualDagger' else palm(lg)
        if k > 0:   # tangan kiri menempel di batang: putaran terhadap batang dipilih sekali, lalu tetap
            if rel is None: rel = max((rv([0, 0, np.radians(a)]) for a in range(0, 360, 10)), key=lambda m: np.trace(palm(on).T @ Rh @ m))
            lr = lr @ rv(R.from_matrix(lr.T @ Rh @ rel).as_rotvec() * k); lg = lg * (1 - k) + on * k
        W['LeftHand'] = lr, lg - lr @ off
        if hold and len(F) == 0 and i == hold and not twos: twos.append(None); continue
        for s, f in (('Right', v['rf']), ('Left', v['lf'])):
            fr = eul(f[4], f[3], 0); pole = eul(0, f[3], 0) @ np.array([0, .15, -1.]); tr, c, m = leg(W['LowerTorso'], s, np.array([f[0], f[1] + .262, f[2]]), fr, pole / np.linalg.norm(pole)); bad['kaki'] = max(bad['kaki'], m)
            for n, x, r in zip(('UpperLeg', 'LowerLeg', 'Foot'), c, tr): W[s + n], T[s + n] = x, r
            z = np.array(SIZE[s + 'Foot']) / 2; bad['tanah'] = min(bad['tanah'], min((c[2][1] + c[2][0] @ (z * np.array(q)))[1] for q in ((a, -1, b) for a in (-1, 1) for b in (-1, 1))))
        if 'flip' in v and abs(v['flip'][0]) > 1e-6:   # salto: seluruh badan diputar mengelilingi pinggang
            q = eul(v['flip'][0], 0, 0); c = np.array([0, HIP_Y - .3 + v['pel'][1], v['pel'][2]]); W = {n: (q @ r_, c + q @ (p_ - c)) for n, (r_, p_) in W.items()}; T['LowerTorso'] = W['LowerTorso'][0]
            _, c0, c1 = J['LowerTorso']; v['pel'] = W['LowerTorso'][1] - np.array([0, HIP_Y, 0]) - c0 + W['LowerTorso'][0] @ c1
        twos.append(k); F.append(dict(t=round(t, 4), pelvis=[round(float(x), 4) for x in v['pel']], T=T, W=W))
    if carry:
        for f, k in zip(F, [k for k in twos if k is not None]): f['two'] = float(k)
    if carry:   # senjata dua tangan yang dibawa: lengan + senjata satu kesatuan yang menempel di dada, hanya berayun di sumbu kedua bahu (tidak mungkin bergetar)
        arms, swing = carry; s = J['RightUpperArm'][1] * [0, 1, 1]
        for f in F:
            q = eul(swing(f['t']), 0, 0); ur, uc = f['W']['UpperTorso']
            for n, (r, c) in arms.items(): f['W'][n] = ur @ q @ r, uc + ur @ (s + q @ (c - s))
            for n in arms: f['T'][n] = f['W'][J[n][0]][0].T @ f['W'][n][0]
        print(name, 'dibawa'); save(name, F, loop); return F
    for f, k in zip(F, [k for k in twos if k is not None]): f['two'] = float(k)
    drift = solve(F, tool, [k for k in twos if k is not None], off, FPS, loop, roll and lead, pin=pin, elbow=elbow)   # keluarkan senjata & lengan dari badan, putar mata bilah
    turn = 0
    for a, b in zip(F, F[1:]):
        for p in a['T']: turn = max(turn, np.degrees((R.from_matrix(a['T'][p]).inv() * R.from_matrix(b['T'][p])).magnitude()))
    print(f'{name:28s}', 'meleset', {k: round(float(v), 2) for k, v in bad.items()}, 'putaran/frame', round(turn), drift, flush=True); save(name, F, loop); return F

def put(path, text):   # tulis utuh lalu ganti nama; diulang bila berkas sedang dibaca program lain (Rojo, antivirus)
    import time
    for k in range(20):
        try: open(path + '.tmp', 'w').write(text); os.replace(path + '.tmp', path); return
        except OSError: time.sleep(.15)
    raise OSError(path)
KIDS = {'HumanoidRootPart': ['LowerTorso'], 'LowerTorso': ['UpperTorso', 'LeftUpperLeg', 'RightUpperLeg'], 'UpperTorso': ['Head', 'LeftUpperArm', 'RightUpperArm']}
for s in ('Left', 'Right'): KIDS.update({s + 'UpperArm': [s + 'LowerArm'], s + 'LowerArm': [s + 'Hand'], s + 'UpperLeg': [s + 'LowerLeg'], s + 'LowerLeg': [s + 'Foot']})
def save(name, F, loop, only=None, prio=None):   # .json (untuk lembar cek) + .rbxmx (untuk diunggah). only = sendi yang digerakkan
    if only is None: put(f'{HERE}/../{name}.json', json.dumps(dict(name=name, fps=FPS, size=SIZE, frames=[dict(t=f['t'], two=round(f.get('two', 0), 3), pelvis=[float(x) for x in f['pelvis']], W={n: [[round(float(x), 4) for x in (*w[0][k], w[1][k])] for k in range(3)] for n, w in f['W'].items()}) for f in F])))
    uid = 0
    def item(cls, props, kids=''): nonlocal uid; uid += 1; return f'<Item class="{cls}" referent="R{uid}"><Properties>{props}</Properties>{kids}</Item>'
    def pose(f, n):
        on = n != 'HumanoidRootPart' and (only is None or n in only); m = (f['T'][n] if on else np.eye(3)).ravel(); p = f['pelvis'] if on and n == 'LowerTorso' else (0, 0, 0)
        cf = ''.join(f'<{k}>{v:.5f}</{k}>' for k, v in zip(('X', 'Y', 'Z', *(f'R{i}{j}' for i in range(3) for j in range(3))), (*p, *m)))
        return item('Pose', f'<string name="Name">{n}</string><CoordinateFrame name="CFrame">{cf}</CoordinateFrame><token name="EasingStyle">0</token><token name="EasingDirection">0</token><float name="Weight">{int(on)}</float>', ''.join(pose(f, k) for k in KIDS.get(n, [])))
    gap = 2 if not loop or F[-1]['t'] < 1 else 6; keep = [f for i, f in enumerate(F) if i % gap == 0 or i == len(F) - 1 or not loop and .2 < f['t'] < .95]
    seq = item('KeyframeSequence', f'<string name="Name">{name}</string><bool name="Loop">{str(loop).lower()}</bool><token name="Priority">{prio or (2 if loop else 4)}</token>', ''.join(item('Keyframe', f'<string name="Name">Keyframe</string><float name="Time">{f["t"]:.5f}</float>', pose(f, 'HumanoidRootPart')) for f in keep))
    put(f'{HERE}/../{name}.rbxmx', f'<roblox version="4">{seq}</roblox>')

# ===== Siklus lari 16 stud/dtk (WalkSpeed bawaan) =====
CYCLE = .62
_K = np.array([(0, -1.25, .05, 14), (.12, -.2, 0, 0), (.27, 1.2, .16, -28), (.36, 1.4, .6, -66), (.52, .55, .82, -56), (.70, -.95, .58, -14), (.86, -1.6, .42, 14)])   # fase, z, y, pitch telapak
from scipy.interpolate import CubicSpline
_P = np.vstack([_K, [1, *_K[0, 1:]]]); _S = CubicSpline(_P[:, 0], _P[:, 1:], bc_type='periodic')
def gait(t, v, lean=-13, arm=.55, sway=1.0):   # menimpa kaki & pinggul; dada mengayun berlawanan. arm = besar ayunan tangan kiri/kanan
    p = t / CYCLE % 1; c, s = np.cos(2 * np.pi * p), np.sin(2 * np.pi * p)
    for n, o, x in (('rf', 0, .36), ('lf', .5, -.36)): z, y, a = _S((p + o) % 1); v[n] = np.array([x, max(y, 0), z, 0, a])
    b = -np.cos(4 * np.pi * (p - .12)); v['pel'] = np.array([.05 * np.sin(2 * np.pi * (p + .1)), -.42 + .14 * b, 0]); v['hip'] = np.array([lean * .45, 9 * c, 3 * s])
    v['wst'] = v['wst'] + np.array([lean * .55, -20 * c * sway, -3 * s]); v['head'] = np.array([-2., 0]); return c, s, b
