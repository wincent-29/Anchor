# Pembuat animasi dari daftar pose (dipakai cutlass_lunge.py & magic_moves.py). Pose = pelvis, hip, waist, tangan, arah senjata, telapak, kepala.
# build(nama, beats, panjang, KEYS, getar=fungsi(t, pose), travel=fungsi(t), fast=(mulai, selesai) yang butuh 60 fps) -> ../<nama>.json
import json, os
import numpy as np
from r15 import *
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 60
out = lambda p: (lambda t: 1 - (1 - t) ** p)
inn = lambda p: (lambda t: t ** p)
smooth = lambda t: t * t * (3 - 2 * t)
back = lambda t: smooth(t) + .16 * np.sin(np.pi * t) * t  # lewat sedikit lalu kembali

def blend(KEYS, t):  # KEYS = [(detik, pose, perlambatan menuju pose itu)]
    for (a, p, _), (b, q, e) in zip(KEYS, KEYS[1:]):
        if t <= b + 1e-9: k = e((t - a) / (b - a)); return {n: np.array(p[n], float) * (1 - k) + np.array(q[n], float) * k for n in p}

def smooth_flips(frames, limit=50, pad=5):  # IK kadang melompat ke solusi siku lain dalam 1 frame: ganti lompatannya dengan putaran halus
    for n in frames[0]['T']:
        q = [R.from_quat(f['T'][n]) for f in frames]; bad = [i for i in range(1, len(q)) if np.degrees((q[i - 1].inv() * q[i]).magnitude()) > limit]
        while bad:
            a = b = bad.pop(0)
            while bad and bad[0] - b <= pad: b = bad.pop(0)
            a, b = max(a - pad, 0), min(b + pad, len(q) - 1); d = (q[a].inv() * q[b]).as_rotvec()
            for i in range(a + 1, b): frames[i]['T'][n] = [round(float(x), 5) for x in (q[a] * R.from_rotvec(d * (i - a) / (b - a))).as_quat()]

def build(name, BEAT, LEN, KEYS, getar=None, travel=lambda t: 0, dash=0, fast=None, heal=False):
    frames, worst = [], {'tangan': 0, 'kaki': 0, 'telapak': 9}
    gr, gl = np.array([0, 0, .25, .35, 0, 0, 0]), np.array([0, 0, -.25, .35, 0, 0, 0])
    for i in range(round(LEN * FPS) + 1):
        t = i / FPS; v = blend(KEYS, t); getar and getar(t, v); root = (np.eye(3), np.array([0, HIP_Y, 0])); W, T = {}, {}
        hr = eul(*v['hip']); W['LowerTorso'] = step(root, 'LowerTorso', hr, v['pelvis']); T['LowerTorso'] = hr
        wr = eul(*v['waist']); W['UpperTorso'] = step(W['LowerTorso'], 'UpperTorso', wr); T['UpperTorso'] = wr
        look = eul(v['head'][0], v['head'][1], 0); half = R.from_matrix(W['UpperTorso'][0].T @ look).as_rotvec(); half *= min(1, np.radians(75) / (np.linalg.norm(half) + 1e-9))
        T['Head'] = rv(half); W['Head'] = step(W['UpperTorso'], 'Head', T['Head'])
        bl = v['blade'] / np.linalg.norm(v['blade'])
        for s, h, b in (('Right', v['rh'], bl), ('Left', v['lh'], None)):
            q, c, m = solve_arm(W['UpperTorso'], s, h, b, gr if s == 'Right' else gl)
            if s == 'Right': gr = q; worst['tangan'] = max(worst['tangan'], m)
            else: gl = q
            for n, w, r in zip(('UpperArm', 'LowerArm', 'Hand'), c, (rv(q[:3]), rv([q[3], 0, 0]), rv(q[4:]))): W[s + n], T[s + n] = w, r
        for s, f in (('Right', v['rf']), ('Left', v['lf'])):
            fr = eul(f[3], f[4], 0); ankle = np.array([f[0], f[1], f[2]]) + np.array([0, .262, 0]); pole = fr @ np.array([0, 0, -1.]); pole[1] = .15
            tr, c, m = solve_leg(W['LowerTorso'], s, ankle, fr, pole / np.linalg.norm(pole)); worst['kaki'] = max(worst['kaki'], m)
            for n, w, r in zip(('UpperLeg', 'LowerLeg', 'Foot'), c, tr): W[s + n], T[s + n] = w, r
            sx = np.array(SIZE[s + 'Foot']) / 2; low = min((c[2][1] + c[2][0] @ (sx * np.array(k)))[1] for k in ((a, -1, b) for a in (-1, 1) for b in (-1, 1))); worst['telapak'] = min(worst['telapak'], low)
        z = -travel(t)
        frames.append(dict(t=round(t, 4), travel=round(-z, 3), pelvis=[round(float(x), 4) for x in v['pelvis']],
                           T={n: [round(float(x), 5) for x in R.from_matrix(r).as_quat()] for n, r in T.items()},
                           W={n: [[round(float(x), 5) for x in (*w[0][k], w[1][k] + (z if k == 2 else 0))] for k in range(3)] for n, w in W.items()}))
    if heal: smooth_flips(frames)
    jump = max(np.degrees((R.from_quat(a['T'][n]).inv() * R.from_quat(b['T'][n])).magnitude()) for a, b in zip(frames, frames[1:]) for n in a['T'])
    print(name, 'meleset terjauh (stud):', {k: round(float(v), 3) for k, v in worst.items()}, '| putaran sendi terbesar per frame:', round(jump), 'derajat')
    json.dump(dict(fps=FPS, beats=BEAT, dash=dash, size=SIZE, frames=frames, **(dict(name=name, fast=fast) if fast else {})), open(f'{HERE}/../{name}.json', 'w'))
