# Pose diam berubah, serangannya tidak: ujung klip serangan dibaurkan ke lengan <Tool>Idle.json yang baru. Tebasannya tidak tersentuh.
# python rejoin.py   -> DualDagger<Nama>_v7 dari _v6. Hanya ujung yang memang berawal / berakhir di pose diam (kombo & jurus yang mulai di udara tidak).
import json, os
import numpy as np
from scipy.spatial.transform import Rotation as R, Slerp
import clip_io
from r15 import J, step, HIP_Y
HERE = os.path.dirname(os.path.abspath(__file__)); ARMS = [s + k for s in ('Right', 'Left') for k in ('UpperArm', 'LowerArm', 'Hand')]
# detik pembauran di (awal, akhir); 0 = ujung itu bukan pose diam
JOBS = dict(SlashR=(0, .34), SlashL=(0, .24), CrosscutVault=(.22, .24), Pounce=(0, .24))   # SlashR: FadeIn 0,07 di game sudah menutup awalnya; dibaurkan malah jadi sentakan
def local(W): return {n: (W[J[n][0]][0].T if J[n][0] in W else np.eye(3)) @ W[n][0] for n in W}
def load(n): d = json.load(open(f'{HERE}/../{n}.json')); return d, [{k: (np.array(m)[:, :3], np.array(m)[:, 3]) for k, m in f['W'].items()} for f in d['frames']]
def ease(x): x = np.clip(x, 0, 1); return x * x * x * (x * (6 * x - 15) + 10)
if __name__ == '__main__':
    goal = local(load('DualDaggerIdle')[1][0])
    for name, (start, stop) in JOBS.items():
        d, Ws = load(f'DualDagger{name}_v6'); end = d['frames'][-1]['t']; F = []
        for f, W in zip(d['frames'], Ws):
            t = f['t']; w = max(ease(1 - t / start) if start else 0, ease(1 - (end - t) / stop)); T = local(W)
            for n in ARMS if w > 0 else (): T[n] = Slerp([0, 1], R.from_matrix([T[n], goal[n]]))(w).as_matrix(); W[n] = step(W[J[n][0]], n, T[n])
            F.append(dict(t=t, two=f['two'], pelvis=f['pelvis'], W=W, T=T))
        clip_io.save(f'DualDagger{name}_v7', F, False, size=d['size']); print(name, len(F))
