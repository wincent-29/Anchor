# Pose diam berubah, serangannya tidak: ujung klip serangan dibaurkan ke lengan <Tool>Idle.json yang baru. Tebasannya tidak tersentuh.
# python rejoin.py [Tool]   -> DualDagger<Nama>_v7 dari _v6, CaptainsGreatsword<Nama>_v8 dari _v7. Hanya ujung yang memang berawal / berakhir di pose diam (kombo & jurus yang mulai di udara tidak).
import json, os, sys
import numpy as np
from scipy.spatial.transform import Rotation as R, Slerp
import clip_io
from r15 import J, step, HIP_Y
HERE = os.path.dirname(os.path.abspath(__file__)); ARMS = [s + k for s in ('Right', 'Left') for k in ('UpperArm', 'LowerArm', 'Hand')]
# detik pembauran di (awal, akhir); 0 = ujung itu bukan pose diam
# Pedang besar: seluruh badan dibaurkan (kuda-kuda diamnya ikut berubah); kedua tangan tetap di gagang.
JOBS = dict(
    DualDagger=('_v6', '_v7', dict(SlashR=(0, .34), SlashL=(0, .24), CrosscutVault=(.22, .24), Pounce=(0, .24))),   # SlashR: FadeIn 0,07 di game sudah menutup awalnya; dibaurkan malah jadi sentakan
    CaptainsGreatsword=('_v7', '_v8', dict(Slash=(.40, .42), Slash2=(0, .26))))   # Slash3, Leap, Sweep v9 dibuat di stage/ langsung dari & ke pose diam ini, jadi tidak dibaurkan
def local(W): return {n: (W[J[n][0]][0].T if J[n][0] in W else np.eye(3)) @ W[n][0] for n in W}
def load(n): d = json.load(open(f'{HERE}/../{n}.json')); return d, [{k: (np.array(m)[:, :3], np.array(m)[:, 3]) for k, m in f['W'].items()} for f in d['frames']]
def ease(x): x = np.clip(x, 0, 1); return x * x * x * (x * (6 * x - 15) + 10)
def rejoin(tool):
    src, dst, clips = JOBS[tool]; whole = tool == 'CaptainsGreatsword'; g, G = load(tool + 'Idle'); goal = local(G[0]); rest = np.array(g['frames'][0]['pelvis'], float)
    for name, (start, stop) in clips.items():
        d, Ws = load(f'{tool}{name}{src}'); end = d['frames'][-1]['t']; F = []
        for f, W in zip(d['frames'], Ws):
            t = f['t']; w = max(ease(1 - t / start) if start else 0, ease(1 - (end - t) / stop)); T = local(W); pel = np.array(f['pelvis'], float)
            if w > 0 and whole:
                pel = pel * (1 - w) + rest * w; off = {n: clip_io.detach(W, n) * (1 - w) + clip_io.detach(G[0], n) * w for n in clip_io.SHOULDER}; T = {n: Slerp([0, 1], R.from_matrix([T[n], goal[n]]))(w).as_matrix() for n in T}; W = {'HumanoidRootPart': (np.eye(3), np.array([0, HIP_Y, 0]))}
                for n in J: W[n] = step(W[J[n][0]], n, T[n], pel if n == 'LowerTorso' else off.get(n, np.zeros(3)))
                W.pop('HumanoidRootPart')
            elif w > 0:
                for n in ARMS: T[n] = Slerp([0, 1], R.from_matrix([T[n], goal[n]]))(w).as_matrix(); W[n] = step(W[J[n][0]], n, T[n])
            F.append(dict(t=t, two=f['two'], pelvis=pel, W=W, T=T))
        clip_io.save(f'{tool}{name}{dst}', F, False, size=d['size']); print(tool, name, len(F))
if __name__ == '__main__':
    for tool in sys.argv[1:] or JOBS: rejoin(tool)
