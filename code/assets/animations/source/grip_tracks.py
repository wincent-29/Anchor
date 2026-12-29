# Membuat src/shared/Config/GripTracks.luau: kapan tangan kiri memegang gagang di tiap klip, dan di mana (terhadap tangan kanan).
# Dibaca Client/Controllers/GripController (IKControl), supaya tangan kiri tetap menempel di badan avatar apa pun.
# Jalankan setelah klip baru diunggah: python grip_tracks.py   (Asset ID dibaca dari clip_ids.json)
import json, os
AIM_AT = 1.2   # = AIM_AT di tool_clips.py
import numpy as np
from scipy.spatial.transform import Rotation as R
from weapons import GRIP, tool_of
HERE = os.path.dirname(os.path.abspath(__file__)); IDS = json.load(open(f'{HERE}/clip_ids.json')); OUT = f'{HERE}/../../../src/shared/Config/GripTracks.luau'
def track(n):
    d = json.load(open(f'{HERE}/../{n}.json')); F = d['frames']
    if 'soft' in d:   # tangan mengikuti gagang (soft_hands.py): cukup jarak kedua tangan di gagang
        g = np.array(d['soft']); m = float(np.median(g)); keys = [0]; t = [f['t'] for f in F]; k = np.array([f['two'] for f in F])
        while keys[-1] < len(t) - 1:
            a = keys[-1]; b = len(t) - 1
            while b > a + 1 and max(abs(v[i] - np.interp(t[i], (t[a], t[b]), (v[a], v[b]))) for i in range(a, b) for v in (g, k)) > .03: b -= 1
            keys.append(b)
        return np.array([0, GRIP[tool_of(n)][1], m]), np.eye(3), [(t[i], k[i], g[i] - m) for i in keys], 0.
    W = [{k: np.array(m if len(m) == 3 else [[*m[0][i], m[1][i]] for i in range(3)], float) for k, m in f['W'].items()} for f in F]; t = [f['t'] for f in F]
    rel = [(w['RightHand'][:, :3].T @ w['LeftHand'][:, :3], w['RightHand'][:, :3].T @ (w['LeftHand'][:, 3] - w['RightHand'][:, 3])) for w in W]
    if 'two' in F[0]: two = np.array([f['two'] for f in F])
    else:   # klip lama: memegang = telapak kiri berada di garis gagang
        on = [1. if np.hypot(*(p + (q @ [0, -.158, 0]) - [0, -.158, 0])[:2]) < .22 and abs(p[2]) < 3 else 0. for q, p in rel]; k = np.ones(9) / 9; two = np.clip(np.convolve(np.pad(on, 4, 'edge'), k, 'valid') * 2 - 1, 0, 1)
    if two.max() < .9: return None
    full = [i for i, k in enumerate(two) if k > .98]; p = np.median([rel[i][1] for i in full], 0); q = R.from_matrix([rel[i][0] for i in full]).mean().as_matrix()
    run = [r[1][2] - p[2] for r in rel]; held = [i for i in range(len(t)) if two[i] > .5]; run = np.interp(range(len(t)), held, [run[i] for i in held])   # geseran tangan kiri di sepanjang gagang (stud); saat lepas: disambung lurus
    keys = [0]   # sederhanakan jadi garis patah (selisih maks 0,05)
    while keys[-1] < len(t) - 1:
        a = keys[-1]; b = len(t) - 1
        while b > a + 1 and max(abs(v[i] - np.interp(t[i], (t[a], t[b]), (v[a], v[b]))) for i in range(a, b) for v in (two, run)) > .05: b -= 1
        keys.append(b)
    if max(abs(run[i]) for i in keys) < .05: run = run * 0
    return p, q, [(t[i], two[i], run[i]) for i in keys], max(np.linalg.norm(rel[i][1] - p - [0, 0, run[i]]) for i in full)
CARRY = json.load(open(f'{HERE}/carry.json'))   # senjata yang disandarkan di bahu: senjatanya ditaruh kode (Hold), supaya letaknya terhadap badan sama di avatar apa pun
from r15 import SIZE
rows = []
for n, i in sorted(IDS.items()):
    src = n[:-3] + 'Idle' if n.endswith('Air') else {'CutlassSlashDash': 'CutlassLunge'}.get(n, n)
    if src.startswith(('DualDagger', 'Tool', 'Bare')) or 'Strafe' in src or 'Diag' in src: continue   # klip kaki saja
    r = track('BlunderbussShoot_v6' if n == 'BlunderbussAim' else src)
    if r and n == 'BlunderbussAim': r = (r[0], r[1], [min(r[2], key=lambda k: abs(k[0] - AIM_AT))], r[3]); r = (*r[:2], [(0, 1, r[2][0][2])], r[3])   # pose siap tembak, ditahan
    if r is None: continue
    hold = CARRY.get(src.removesuffix('Idle').removesuffix('Walk').removesuffix('Sprint'), '') if src.endswith(('Idle', 'Walk', 'Sprint')) else ''
    if hold: w = {k: np.array(m) for k, m in json.load(open(f'{HERE}/../{src}.json'))['frames'][0]['W'].items()}; u, v = w['UpperTorso'], w['Weapon']; h = np.c_[u[:, :3].T @ v[:, :3], u[:, :3].T @ (v[:, 3] - u[:, 3])]; hold = f'Hold = CFrame.new({", ".join(f"{v:.3f}" for v in (*(h[:, 3] / SIZE["UpperTorso"]), *h[:, :3].ravel()))}),'
    p, q, keys, slip = r; print(f'{n:28} geser {slip:.2f}', len(keys), 'titik'); num = lambda v: f'{v:.3f}'.rstrip('0').rstrip('.').replace('-0', '-0') or '0'
    rows.append(f'\t["rbxassetid://{i}"] = {{ -- {n}\n\t\tOffset = CFrame.new({", ".join(num(v) for v in (*p, *q.ravel()))}),\n\t\tKeys = {{ {", ".join("{ " + ", ".join(num(v) for v in ((a, b, c) if abs(c) > .004 else (a, b))) + " }" for a, b, c in keys)} }},{hold and chr(10) + chr(9) * 2 + hold}\n\t}},')
open(OUT, 'w', newline='\n').write('''--!strict
-- DIBUAT OTOMATIS oleh assets/animations/source/grip_tracks.py. Jangan diedit dengan tangan.
-- Tangan kiri di gagang, per klip animasi: Offset = letaknya terhadap tangan kanan, Keys = { detik klip, bobot 0..1, geseran di
-- sepanjang gagang (stud, kosong = 0) }.
-- Klip ber-MoveSet.FreeWeapon: Offset hanya titik di gagang (tangan kiri tidak ikut diputar).
-- Hold = senjata yang disandarkan di bahu: letaknya terhadap UpperTorso (posisi = bagian dari ukuran UpperTorso).

export type Track = { Offset: CFrame, Keys: { { number } }, Hold: CFrame? }

local tracks: { [string]: Track } = {
''' + '\n'.join(rows) + '\n}\n\nreturn tracks\n')
