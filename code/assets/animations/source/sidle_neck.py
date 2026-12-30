# Menulis ulang .rbxmx klip menyamping / menyerong dari .json-nya (tanpa menghitung ulang pose), beserta leher. Pakai: python sidle_neck.py
import json
import numpy as np
from clip_io import HERE, save
from r15 import J
from tool_clips import SIDLED
I = (np.eye(3), np.zeros(3))
for n in [t + s for t in ('Tool', 'CaptainsGreatsword') for s in ('StrafeRight', 'StrafeLeft', 'DiagRight', 'DiagLeft')]:
    F = []
    for f in json.load(open(f'{HERE}/../{n}.json'))['frames']:
        W = {k: (np.array(m)[:, :3], np.array(m)[:, 3]) for k, m in f['W'].items()}
        F.append(dict(t=f['t'], pelvis=f['pelvis'], W=W, T={k: W.get(J[k][0], I)[0].T @ W[k][0] for k in W if k in J}, two=0.))
    save(n, F, True, SIDLED, prio=3); print(n, len(F))
