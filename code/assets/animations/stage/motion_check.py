# Mengukur RASA gerak (bukan cacat; cacat = source/pose_check.py). python stage/motion_check.py <Klip|berkas.json> ...
# Patokan: video ekspektasi user (vault Ref_Expectation_Slash) + Combat_Feel_Rules 2. Angka lulus tetap harus dilihat videonya.
import json, os, sys
import numpy as np
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
def measure(d, reach=2.8):
    F = [dict(f, W={**f['W'], 'RightHand': f['W'].get('Weapon', f['W']['RightHand'])}) for f in d['frames']]; fps = d.get('fps', 60); M = {n: np.array([np.array(f['W'][n], float) if len(f['W'][n]) == 3 else np.array([[*f['W'][n][0][k], f['W'][n][1][k]] for k in range(3)]) for f in F]) for n in ('RightHand', 'UpperTorso', 'LowerTorso', 'Head')}
    tip = M['RightHand'][:, :, :3] @ [0, 0, -reach] + M['RightHand'][:, :, 3]; v = np.linalg.norm(np.gradient(tip, axis=0), axis=1) * fps; k = int(v.argmax()); on = v > .5 * v[k]; a = b = k
    while a > 0 and on[a - 1]: a -= 1
    while b < len(v) - 1 and on[b + 1]: b += 1
    turn = lambda n: np.r_[0, [np.degrees(np.arccos(np.clip((np.trace(x.T @ y) - 1) / 2, -1, 1))) for x, y in zip(M[n][:, :, :3], M[n][1:, :, :3])]] * fps
    win = slice(max(0, k - 14), min(len(v), k + 10)); lead = lambda n: (k - win.start - int(turn(n)[win].argmax())) / fps
    u = lambda t: t / (np.linalg.norm(t, axis=-1, keepdims=True) + 1e-9); D = -M['RightHand'][:, :, 2]; e = min(b + 5, len(v) - 1); h = e
    while h < len(v) - 1 and np.degrees(np.arccos(np.clip(D[e] @ D[h + 1], -1, 1))) < 14: h += 1
    s = max(0, a - 10); drift = lambda x, y: float(np.linalg.norm(np.diff(tip[x:y + 1], axis=0), axis=1).sum() / max((y - x) / fps, 1e-9))
    arc = np.degrees(np.arccos(np.clip((D[a:b + 1][:-1] * D[a:b + 1][1:]).sum(1), -1, 1))).sum()
    yaw = lambda n: np.ptp(np.degrees(np.unwrap(np.arctan2(M[n][:, 0, 2], M[n][:, 2, 2])))); tilt = lambda n: float(np.degrees(np.arccos(np.clip(M[n][:, 1, 1], -1, 1))).max())
    return dict(kepala=max(yaw('Head'), tilt('Head')), torso=yaw('UpperTorso'), condong=tilt('UpperTorso'), ayunan=(b - a + 1) / fps, puncak=v[k], kontras=v[k] / max(np.median(v[s:max(a - 2, s + 1)]), 1), busur=arc, pinggul_dulu=lead('LowerTorso'), dada_dulu=lead('UpperTorso'), tahan=(h - e) / fps, hidup=drift(e, h) if h > e else 0, turun=float(M['LowerTorso'][0, 1, 3] - M['LowerTorso'][:, 1, 3].min()), kena=k / fps)
# Kepala menatap depan (user 2026-12-29). Batas gerak torso DIHAPUS user di hari yang sama: torso boleh ikut mengayun.
RULE = dict(kepala=('kepala menoleh / miring (derajat)', 0, 12), torso=('torso berputar bolak-balik (derajat; tanpa batas atas)', 15, 999), condong=('torso condong (derajat; hanya info)', 0, 999), ayunan=('lama ayunan cepat (dtk)', .05, .17), kontras=('puncak dibanding pose tahan (kali)', 6, 999), busur=('busur saat cepat (derajat)', 100, 360), pinggul_dulu=('pinggul mendahului senjata (dtk)', .015, .15), dada_dulu=('dada mendahului senjata (dtk)', .0, .12), tahan=('pose akhir ditahan (dtk)', .15, .6), hidup=('gerak saat ditahan (stud/dtk; 0 = beku)', .4, 6), turun=('badan merendah (stud)', .4, 2))
if __name__ == '__main__':
    for n in sys.argv[1:]:
        m = measure(json.load(open(n if n.endswith('.json') else f'{A}/{n}.json'))); print('RASA', os.path.basename(n), f"kena di {m['kena']:.2f} dtk, ujung {m['puncak']:.0f} stud/dtk")
        for k, (t, lo, hi) in RULE.items(): print('  ', 'ok  ' if lo <= m[k] <= hi else 'LEMAH', f'{t}: {m[k]:.2f}  (patokan {lo}-{hi})')
