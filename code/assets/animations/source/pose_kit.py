# Alat animasi bersama untuk semua tool (R15): pose badan + arah senjata -> klip. Dipakai tool_clips.py.
# Sudut derajat. Arah senjata = (yaw, pitch, roll) dunia: yaw 0 = depan, + = kiri; pitch + = naik; roll memutar bilah.
# Tangan ditulis di ruang dada (pusat UpperTorso; bahu di x +-0,97, y 0,6), jadi ikut badan berputar.
#   pel (geser pinggul)  hip, wst (pitch, yaw, roll)  head (pitch, yaw dunia)  rf, lf (x, y, z, yaw, pitch telapak)
#   rh + wd = tangan kanan & senjata.  Tangan kiri: grip = jarak di batang dari tangan kanan (+ ke ujung), atau lh + ld.
#   two = 1 -> kiri memegang batang, 0 -> lh + ld (boleh dibaurkan)
import json, os
import numpy as np
from scipy.spatial.transform import Rotation as R
from r15 import J, SIZE, HIP_Y, step, eul, rv
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 60
smooth = lambda t: t * t * (3 - 2 * t); line = lambda t: t
out = lambda p: (lambda t: 1 - (1 - t) ** p); inn = lambda p: (lambda t: t ** p)
SWIV = np.radians(np.arange(0, 360, 6)); LEAD = dict(pel=.05, hip=.05, rf=.03, lf=.03, wst=.025)   # badan mendahului senjata

def at(K, t, lead=False):
    o = {}
    for n in K[0][1]:
        s = min(max(t + (LEAD.get(n, 0) if lead else 0), 0), K[-1][0])
        for (a, p, _), (b, q, e) in zip(K, K[1:]):
            if s <= b + 1e-9: k = e((s - a) / (b - a)); o[n] = np.array(p[n], float) * (1 - k) + np.array(q[n], float) * k; break
    return o

wrot = lambda d: R.from_euler('YXZ', [d[0], d[1], d[2]], degrees=True).as_matrix()
def align(a, b):
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); v = np.cross(a, b); c = a @ b
    if c < -.9999: return R.from_rotvec(np.pi * np.array([0, 0, 1.])).as_matrix()
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)

def arm(torso, side, grip, Rh, off, prev, rolls=(0,)):   # IK pasti: siku dipilih yang paling alami & sambung dengan bingkai lalu
    x = 1 if side == 'Right' else -1; S = torso[1] + torso[0] @ J[side + 'UpperArm'][1]; best = None
    for ro in rolls:
        H = Rh @ rv([0, 0, np.radians(ro)]); wrist = grip - H @ off + H @ J[side + 'Hand'][2]; d = wrist - S; L = np.linalg.norm(d); D = min(max(L, .75), 1.655)
        c = np.clip((D * D - .251 - .774 ** 2 - .807 ** 2) / (2 * .774 * .807), -.72, 1); q = np.arccos(c)
        v = np.array([.501 * x, -.774 - .807 * c, -.807 * np.sin(q)]); A = align(v, d); u = d / L; miss = abs(L - D)
        for s in SWIV:
            U = R.from_rotvec(u * s).as_matrix() @ A; e = S + U @ np.array([.501 * x, -.774, 0]); eb = torso[0].T @ (e - torso[1]); mid = torso[0].T @ (S + U @ np.array([.501 * x, -.42, 0]) - torso[1])
            la = U @ rv([q, 0, 0]); w = la.T @ H; wa = np.arccos(np.clip((np.trace(w) - 1) / 2, -1, 1))
            cost = (wa / .9) ** 2 * .5 + max(1.35 - eb[0] * x, 0) ** 2 * 3 * (abs(eb[2]) < .9) + max(1.3 - mid[0] * x, 0) ** 2 * 3 * (abs(mid[2]) < .8) + .35 * (eb[1] + 1) + .25 * abs(eb[2] - .1) + (max(wa - 1.45, 0) * 3) ** 2
            up = torso[0].T @ U; cost += .3 * (1 - up[1, 1])
            if prev is not None: cost += 1.6 * (3 - np.trace(prev[0].T @ up)) + .8 * (3 - np.trace(prev[1].T @ w))
            if best is None or cost < best[0]: best = (cost, up, q, w, miss)
    _, up, q, w, miss = best; ua = step(torso, side + 'UpperArm', up); la = step(ua, side + 'LowerArm', rv([q, 0, 0])); h = step(la, side + 'Hand', w)
    return (up, rv([q, 0, 0]), w), (ua, la, h), miss, (up, w)

def leg(pelvis, side, ankle, footrot, pole):   # engsel lutut dari bidang paha-betis, jadi tidak terbalik saat betis terangkat
    hip = pelvis[1] + pelvis[0] @ J[side + 'UpperLeg'][1]; a, b = .92, 1.009; d = ankle - hip; L = np.linalg.norm(d); u = d / L; miss = max(L - (a + b) * .998, 0); L = min(L, (a + b) * .998)
    x = np.cross(np.array([0, 1., 0]), -pole); x -= u * (x @ u); x /= np.linalg.norm(x); f = np.cross(x, u); c = np.clip((a * a + L * L - b * b) / (2 * a * L), -1, 1); knee = hip + u * a * c + f * a * np.sqrt(1 - c * c); foot = hip + u * L
    def frame(top, bot): y = (top - bot) / np.linalg.norm(top - bot); return np.stack([x, y, np.cross(x, y)], 1)
    ul, ll = frame(hip, knee), frame(knee, foot); T = pelvis[0].T @ ul, ul.T @ ll, ll.T @ footrot
    U = step(pelvis, side + 'UpperLeg', T[0]); K = step(U, side + 'LowerLeg', T[1]); return T, (U, K, step(K, side + 'Foot', T[2])), miss

def clip(name, K, off=(0, -.158, 0), lead=False, warp=None, loop=False, length=0):
    off = np.array(off, float); F = []; pr = pl = pg = None; tip = 9; bad = dict(kanan=0, kiri=0, kaki=0, tanah=9); end = K[-1][0]
    for i in range(round(end * FPS) + 1):
        t = i / FPS; v = at(K, t, lead); warp and warp(t, v); W, T = {}, {}; root = (np.eye(3), np.array([0, HIP_Y, 0]))
        h = eul(*v['hip']); W['LowerTorso'] = step(root, 'LowerTorso', h, v['pel']); T['LowerTorso'] = h
        w = eul(*v['wst']); W['UpperTorso'] = to = step(W['LowerTorso'], 'UpperTorso', w); T['UpperTorso'] = w
        hd = R.from_matrix(to[0].T @ eul(v['head'][0], v['head'][1], 0)).as_rotvec(); hd *= min(1, np.radians(70) / (np.linalg.norm(hd) + 1e-9)); T['Head'] = rv(hd); W['Head'] = step(to, 'Head', T['Head'])
        Rh = wrot(v['wd']); g = to[1] + to[0] @ v['rh']; a, c, m, pr = arm(to, 'Right', g, Rh, off, pr); bad['kanan'] = max(bad['kanan'], m)
        for n, x, r in zip(('UpperArm', 'LowerArm', 'Hand'), c, a): W['Right' + n], T['Right' + n] = x, r
        hold = c[2][1] + c[2][0] @ off; k = float(v['two'][0]); lg = to[1] + to[0] @ v['lh']; lr = wrot(v['ld'])
        if k > .001:   # tangan kiri di batang; saat berpindah, letak & putarannya dibaurkan
            on = hold - Rh[:, 2] * v['grip'][0]; a, c, m, pg = arm(to, 'Left', on, Rh, off, pg, range(-180, 180, 30 if pg is None else 15))
            if k < .999: lr = lr @ rv(R.from_matrix(lr.T @ c[2][0]).as_rotvec() * k); lg = lg * (1 - k) + on * k; a, c, m, pl = arm(to, 'Left', lg, lr, off, pl)
            else: pl = pg
        else: a, c, m, pl = arm(to, 'Left', lg, lr, off, pl); pg = None
        if length: tip = min(tip, (hold - Rh[:, 2] * length)[1])
        bad['kiri'] = max(bad['kiri'], m)
        for n, x, r in zip(('UpperArm', 'LowerArm', 'Hand'), c, a): W['Left' + n], T['Left' + n] = x, r
        for s, f in (('Right', v['rf']), ('Left', v['lf'])):
            fr = eul(f[4], f[3], 0); pole = eul(0, f[3], 0) @ np.array([0, .15, -1.]); tr, c, m = leg(W['LowerTorso'], s, np.array([f[0], f[1] + .262, f[2]]), fr, pole / np.linalg.norm(pole)); bad['kaki'] = max(bad['kaki'], m)
            for n, x, r in zip(('UpperLeg', 'LowerLeg', 'Foot'), c, tr): W[s + n], T[s + n] = x, r
            z = np.array(SIZE[s + 'Foot']) / 2; bad['tanah'] = min(bad['tanah'], min((c[2][1] + c[2][0] @ (z * np.array(q)))[1] for q in ((a, -1, b) for a in (-1, 1) for b in (-1, 1))))
        F.append(dict(t=round(t, 4), pelvis=[round(float(x), 4) for x in v['pel']], T=T, W=W))
    # haluskan perpindahan siku (IK memilih per 6 derajat); klip berulang disambung melingkar
    n = len(F)
    for p in ('RightUpperArm', 'RightLowerArm', 'RightHand', 'LeftUpperArm', 'LeftLowerArm', 'LeftHand'):
        q = np.array([R.from_matrix(f['T'][p]).as_quat() for f in F])
        for i in range(1, n):
            if q[i] @ q[i - 1] < 0: q[i] = -q[i]
        ks = np.exp(-np.arange(-3, 4) ** 2 / 3.); ks /= ks.sum(); m = n - 1
        s = np.array([sum(w * q[(i + j) % m if loop else min(max(i + j, 0), n - 1)] * np.sign(q[(i + j) % m if loop else min(max(i + j, 0), n - 1)] @ q[i]) for w, j in zip(ks, range(-3, 4))) for i in range(n)])
        for f, a in zip(F, s): f['T'][p] = R.from_quat(a / np.linalg.norm(a)).as_matrix()
    turn = 0
    for f in F:
        for p in ('UpperArm', 'LowerArm', 'Hand'):
            for s in ('Right', 'Left'): f['W'][s + p] = step(f['W']['UpperTorso'] if p == 'UpperArm' else f['W'][s + ('UpperArm' if p == 'LowerArm' else 'LowerArm')], s + p, f['T'][s + p])
    for a, b in zip(F, F[1:]):
        for p in a['T']: turn = max(turn, np.degrees((R.from_matrix(a['T'][p]).inv() * R.from_matrix(b['T'][p])).magnitude()))
    print(f'{name:28s}', 'meleset', {k: round(float(v), 2) for k, v in bad.items()}, 'putaran/frame', round(turn), f'ujung terendah {tip:.2f}' if length else ''); save(name, F, loop); return F

KIDS = {'HumanoidRootPart': ['LowerTorso'], 'LowerTorso': ['UpperTorso', 'LeftUpperLeg', 'RightUpperLeg'], 'UpperTorso': ['Head', 'LeftUpperArm', 'RightUpperArm']}
for s in ('Left', 'Right'): KIDS.update({s + 'UpperArm': [s + 'LowerArm'], s + 'LowerArm': [s + 'Hand'], s + 'UpperLeg': [s + 'LowerLeg'], s + 'LowerLeg': [s + 'Foot']})
def save(name, F, loop, only=None, prio=None):   # .json (untuk lembar cek) + .rbxmx (untuk diunggah). only = sendi yang digerakkan
    if only is None: json.dump(dict(name=name, fps=FPS, size=SIZE, frames=[dict(t=f['t'], W={n: [[round(float(x), 4) for x in (*w[0][k], w[1][k])] for k in range(3)] for n, w in f['W'].items()}) for f in F]), open(f'{HERE}/../{name}.json', 'w'))
    uid = 0
    def item(cls, props, kids=''): nonlocal uid; uid += 1; return f'<Item class="{cls}" referent="R{uid}"><Properties>{props}</Properties>{kids}</Item>'
    def pose(f, n):
        on = n != 'HumanoidRootPart' and (only is None or n in only); m = (f['T'][n] if on else np.eye(3)).ravel(); p = f['pelvis'] if on and n == 'LowerTorso' else (0, 0, 0)
        cf = ''.join(f'<{k}>{v:.5f}</{k}>' for k, v in zip(('X', 'Y', 'Z', *(f'R{i}{j}' for i in range(3) for j in range(3))), (*p, *m)))
        return item('Pose', f'<string name="Name">{n}</string><CoordinateFrame name="CFrame">{cf}</CoordinateFrame><token name="EasingStyle">0</token><token name="EasingDirection">0</token><float name="Weight">{int(on)}</float>', ''.join(pose(f, k) for k in KIDS.get(n, [])))
    gap = 2 if not loop or F[-1]['t'] < 1 else 6; keep = [f for i, f in enumerate(F) if i % gap == 0 or i == len(F) - 1 or not loop and .2 < f['t'] < .95]
    seq = item('KeyframeSequence', f'<string name="Name">{name}</string><bool name="Loop">{str(loop).lower()}</bool><token name="Priority">{prio or (2 if loop else 4)}</token>', ''.join(item('Keyframe', f'<string name="Name">Keyframe</string><float name="Time">{f["t"]:.5f}</float>', pose(f, 'HumanoidRootPart')) for f in keep))
    open(f'{HERE}/../{name}.rbxmx', 'w').write(f'<roblox version="4">{seq}</roblox>')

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
