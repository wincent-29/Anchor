# Membersihkan klip jurus yang dibuat <tool>_moves.py (tembus, arah bilah) memakai pose_fix: python fix_clips.py [Klip ...]
# Jalankan SESUDAH <tool>_moves.py; hasilnya menimpa .json + .rbxmx klip itu.
import json, os, sys
for k in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[k] = '1'
import numpy as np
from pose_kit import HERE, FPS, J, save, solve
CLIPS = dict(BlunderbussShoot='Blunderbuss', BlunderbussPowderKick='Blunderbuss', BoardingPikeCharge='BoardingPike', DualDaggerCrosscutVault='DualDagger', DualDaggerPounce='DualDagger')
def fix(n):
    tool = CLIPS[n]; d = json.load(open(f'{HERE}/../{n}.json')); off = np.array([0, -.158, 0]); F = []; two = []
    for f in d['frames']:
        W = {p: (np.array([r[:3] for r in m], float), np.array([r[3] for r in m], float)) if len(m) == 3 else (np.array(m[0], float), np.array(m[1], float)) for p, m in f['W'].items()}; W = {p: (np.linalg.svd(r)[0] @ np.linalg.svd(r)[2], c) for p, (r, c) in W.items()}
        a, b = (W[s + 'Hand'][1] + W[s + 'Hand'][0] @ off for s in ('Right', 'Left')); x = a - b; z = W['RightHand'][0][:, 2]; two.append(1. if tool != 'DualDagger' and np.linalg.norm(x - z * (x @ z)) < .22 and abs(x @ z) < 3 else 0.)
        F.append(dict(t=f['t'], pelvis=f['pelvis'], W=W))
    k = np.ones(9) / 9; two = np.clip(np.convolve(np.pad(two, 4, 'edge'), k, 'valid') * 2 - 1, 0, 1)   # hanya "memegang" bila mantap
    for f, k_ in zip(F, two): f['two'] = float(k_)
    drift = solve(F, tool, two, off, FPS, False, True); save(n, F, False); print(n, 'memegang', round(float(two.mean()), 2), drift)
if __name__ == '__main__':
    from multiprocessing import Pool
    with Pool(7) as pool: pool.map(fix, sys.argv[1:] or list(CLIPS), 1)
