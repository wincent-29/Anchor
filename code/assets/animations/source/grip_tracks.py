# Membuat src/shared/Config/GripTracks.luau: kapan tangan kiri memegang gagang di tiap klip, dan di mana (terhadap tangan kanan).
# Dibaca Client/Controllers/GripController (IKControl), supaya tangan kiri tetap menempel di badan avatar apa pun.
# Jalankan setelah klip baru diunggah: python grip_tracks.py   (Asset ID dibaca dari clip_ids.json)
import json, os
import numpy as np
from scipy.spatial.transform import Rotation as R
HERE = os.path.dirname(os.path.abspath(__file__)); IDS = json.load(open(f'{HERE}/clip_ids.json')); OUT = f'{HERE}/../../../src/shared/Config/GripTracks.luau'
def track(n):
    d = json.load(open(f'{HERE}/../{n}.json')); F = d['frames']; W = [{k: np.array(m if len(m) == 3 else [[*m[0][i], m[1][i]] for i in range(3)], float) for k, m in f['W'].items()} for f in F]; t = [f['t'] for f in F]
    rel = [(w['RightHand'][:, :3].T @ w['LeftHand'][:, :3], w['RightHand'][:, :3].T @ (w['LeftHand'][:, 3] - w['RightHand'][:, 3])) for w in W]
    if 'two' in F[0]: two = np.array([f['two'] for f in F])
    else:   # klip lama: memegang = telapak kiri berada di garis gagang
        on = [1. if np.hypot(*(p + (q @ [0, -.158, 0]) - [0, -.158, 0])[:2]) < .22 and abs(p[2]) < 3 else 0. for q, p in rel]; k = np.ones(9) / 9; two = np.clip(np.convolve(np.pad(on, 4, 'edge'), k, 'valid') * 2 - 1, 0, 1)
    if two.max() < .9: return None
    full = [i for i, k in enumerate(two) if k > .98]; p = np.median([rel[i][1] for i in full], 0); q = R.from_matrix([rel[i][0] for i in full]).mean().as_matrix()
    keys = [0]   # sederhanakan jadi garis patah (selisih maks 0,05)
    while keys[-1] < len(t) - 1:
        a = keys[-1]; b = len(t) - 1
        while b > a + 1 and max(abs(two[i] - np.interp(t[i], (t[a], t[b]), (two[a], two[b]))) for i in range(a, b)) > .05: b -= 1
        keys.append(b)
    return p, q, [(t[i], two[i]) for i in keys], max(np.linalg.norm(rel[i][1] - p) for i in full)
rows = []
for n, i in sorted(IDS.items()):
    src = n[:-3] + 'Idle' if n.endswith('Air') else n
    if src.startswith(('DualDagger', 'Tool')): continue
    r = track('BlunderbussShoot_v6' if n == 'BlunderbussAim' else src)
    if r and n == 'BlunderbussAim': r = (r[0], r[1], [(0, 1)], r[3])   # pose siap tembak, ditahan
    if r is None: continue
    p, q, keys, slip = r; print(f'{n:28} geser {slip:.2f}', len(keys), 'titik'); num = lambda v: f'{v:.3f}'.rstrip('0').rstrip('.').replace('-0', '-0') or '0'
    rows.append(f'\t["rbxassetid://{i}"] = {{ -- {n}\n\t\tOffset = CFrame.new({", ".join(num(v) for v in (*p, *q.ravel()))}),\n\t\tKeys = {{ {", ".join(f"{{ {num(a)}, {num(b)} }}" for a, b in keys)} }},\n\t}},')
open(OUT, 'w', newline='\n').write('''--!strict
-- DIBUAT OTOMATIS oleh assets/animations/source/grip_tracks.py. Jangan diedit dengan tangan.
-- Tangan kiri di gagang, per klip animasi: Offset = letaknya terhadap tangan kanan, Keys = { detik klip, bobot 0..1 }.

export type Track = { Offset: CFrame, Keys: { { number } } }

local tracks: { [string]: Track } = {
''' + '\n'.join(rows) + '\n}\n\nreturn tracks\n')
