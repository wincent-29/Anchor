# Badan kedua untuk pemeriksaan: avatar pemain sungguhan (rig_avatar.json, dibaca dari Play 2026-12-23), bukan boneka R15.
# Klip hanya menyimpan putaran sendi, jadi di badan lain letak tangan bergeser (sampai 0,57 stud). retarget() menghitung
# persis yang terlihat di game, termasuk tangan kiri yang ditarik ke gagang oleh IKControl (Client/Controllers/GripController).
import json, os
import numpy as np
from scipy.spatial.transform import Rotation as R
HERE = os.path.dirname(os.path.abspath(__file__))
_d = json.load(open(f'{HERE}/rig_avatar.json')); SIZE = {k: tuple(v) for k, v in _d['S'].items() if k != 'HumanoidRootPart'}; HIP_Y = _d['hip'] + 1
J = {j['n']: (j['p'], np.array(j['a'][:3]), np.array(j['b'][:3])) for j in _d['J']}
from r15 import SIZE as _R15
from clip_io import HOLDER, LOOSE, detach
ORDER = ['LowerTorso', 'UpperTorso', 'Head', *(s + p for s in ('Left', 'Right') for p in ('UpperArm', 'LowerArm', 'Hand', 'UpperLeg', 'LowerLeg', 'Foot'))]
OLD_HIP = 3.192
RATIO = np.array(SIZE['UpperTorso']) / np.array(_R15['UpperTorso'])   # pose memikul: tangan kanan di letak rancangan terhadap dada, ikut besar dada (GripTracks.Hold)
CARRY = json.load(open(f'{HERE}/carry.json'))
def holds(d): return d['name'].replace('Sprint', 'Walk')[:-4] in CARRY and d['name'].endswith(('Idle', 'Walk', 'Sprint'))

def reach(W, side, goal, Rh):   # dua ruas: pergelangan ke tujuan, siku tetap sebidang
    U, L, H = (side + p for p in ('UpperArm', 'LowerArm', 'Hand')); ut = W['UpperTorso']; S = W[U][1] + W[U][0] @ J[U][2]   # bahu, termasuk geserannya
    wrist = goal + Rh @ J[H][2]; e0 = W[U][1] + W[U][0] @ J[L][1]; w0 = W[L][1] + W[L][0] @ J[H][1]
    a = np.linalg.norm(e0 - S); b = np.linalg.norm(w0 - e0); d = wrist - S; D = np.linalg.norm(d); miss = max(D - (a + b) * .999, 0); D = min(D, (a + b) * .999); u = d / np.linalg.norm(d)
    n = e0 - S; n = n - u * (n @ u); n /= np.linalg.norm(n) + 1e-9; c = (a * a + D * D - b * b) / (2 * a * D); e = S + u * a * c + n * a * np.sqrt(max(1 - c * c, 0)); w = S + u * D
    def turn(M, v, t):
        v, t = v / np.linalg.norm(v), t / np.linalg.norm(t); x = np.cross(v, t); s = np.linalg.norm(x); return M if s < 1e-9 else R.from_rotvec(x / s * np.arctan2(s, v @ t)).as_matrix() @ M
    Ru = turn(W[U][0], e0 - S, e - S); Rl = turn(W[L][0], w0 - e0, w - e)
    W[U] = Ru, S - Ru @ J[U][2]; W[L] = Rl, e - Rl @ J[L][2]; W[H] = Rh, w - Rh @ J[H][2]; return miss

def stiff(W, side): L = W[side + 'LowerArm']; _, a, b = J[side + 'Hand']; W[side + 'Hand'] = L[0], L[1] + L[0] @ (a - b)   # tangan lurus dengan lengan bawah
def retarget(d):   # isi .json klip -> isi yang sama di badan avatar; 'miss' = jarak tangan kiri yang tidak sampai ke gagang
    out = dict(d, size=SIZE, frames=[]); worst = (0, 0)
    for f in d['frames']:
        A = {n: np.array(m if len(m) == 3 else [[*m[0][k], m[1][k]] for k in range(3)], float) for n, m in f['W'].items()}; W = {'HumanoidRootPart': (np.eye(3), np.array([0, HIP_Y, 0]))}
        for n in ORDER:
            p, a, b = J[n]; T = (A[p][:, :3].T if p in A else np.eye(3)) @ A[n][:, :3]; c = a + (np.array(f['pelvis'], float) * HIP_Y / OLD_HIP if n == 'LowerTorso' else detach({k: (A[k][:, :3], A[k][:, 3]) for k in (HOLDER[n], n)}, n) if n in LOOSE else 0)
            r = W[p][0] @ T; W[n] = r, W[p][1] + W[p][0] @ c - r @ b
        carry = holds(d) and 'Weapon' in A   # GripTracks.Hold: SENJATA ditaruh di letak rancangannya terhadap dada, tangan kanan menyusul titiknya di gagang
        if carry: U, u = A['UpperTorso'][:, :3], A['UpperTorso'][:, 3]; T, v = W['UpperTorso']; held = T @ U.T @ A['Weapon'][:, :3], v + T @ (U.T @ (A['Weapon'][:, 3] - u) * RATIO); at = held[1] + held[0] @ (A['Weapon'][:, :3].T @ (A['RightHand'][:, 3] - A['Weapon'][:, 3])); m = max(reach(W, 'Right', at, W['RightLowerArm'][0]) for _ in range(4)); stiff(W, 'Right'); worst = max(worst, (m, f['t']))
        soft = 'Weapon' in A   # senjata di sendi sendiri: ikut tangan kanan, tangan kiri menyusul titiknya di gagang tanpa memutar pergelangan
        if 'WeaponLeft' in A: Q, H = A['WeaponLeft'], A['LeftHand']; r = W['LeftHand'][0] @ H[:, :3].T; W['WeaponLeft'] = r @ Q[:, :3], W['LeftHand'][1] + r @ (Q[:, 3] - H[:, 3])
        if soft: V = A['Weapon']; H = A['RightHand']; r = W['RightHand'][0] @ H[:, :3].T; W['Weapon'] = r @ V[:, :3], W['RightHand'][1] + r @ (V[:, 3] - H[:, 3])
        if carry: W['Weapon'] = held
        k = f.get('two', 0)
        if k > .01:   # sasaran = letak tangan kiri terhadap tangan kanan di rancangan
            Q, q = A['RightHand'][:, :3], A['RightHand'][:, 3]; goal = W['RightHand'][1] + W['RightHand'][0] @ (Q.T @ (A['LeftHand'][:, 3] - q)); Rh = W['RightHand'][0] @ Q.T @ A['LeftHand'][:, :3]
            if soft: goal = W['Weapon'][1] + W['Weapon'][0] @ (V[:, :3].T @ (A['LeftHand'][:, 3] - V[:, 3])); Rh = W['LeftHand'][0]
            m = max(reach(W, 'Left', W['LeftHand'][1] * (1 - k) + goal * k, W['LeftLowerArm'][0] if d.get('locked') else Rh) for _ in range(4 if d.get('locked') else 1)); d.get('locked') and stiff(W, 'Left'); worst = max(worst, (m * k, f['t']))
        W.pop('HumanoidRootPart'); g = dict(f, W={n: [[*map(float, r[i]), float(c[i])] for i in range(3)] for n, (r, c) in W.items()}); out['frames'].append(g)
    out['miss'] = worst; return out
