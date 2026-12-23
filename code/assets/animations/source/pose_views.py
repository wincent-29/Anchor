# Lembar WAJIB sebelum melapor pose senjata: satu render, kolom = belakang, belakang-kanan, kanan, depan, ATAS. Badan avatar pemain (RIG=doll = boneka).
# python pose_views.py <keluaran.png> <piksel per kotak> <Klip|berkas.json>[@detik] ...
# Tampak atas: kepala di tengah, depan = ke atas gambar. Cacat "pedang menyamping" (user 2026-12-23) hanya jelas dari sini.
import json, os, subprocess, sys, tempfile
import numpy as np
from rigs import retarget
from pose_check import TOOLS
HERE = os.path.dirname(os.path.abspath(__file__)); BLENDER = r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
VIEWS = (0, -45, -90, 180, 'atas')
def turn(v):
    a = np.radians(90 if v == 'atas' else v); c, s = np.cos(a), np.sin(a)
    return (np.array([[1, 0, 0], [0, c, -s], [0, s, c]]), np.array([0, 3.2, 3.2])) if v == 'atas' else (np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]), np.zeros(3))
def main(out, px, *clips):
    D = tempfile.mkdtemp(); rows = []; tool = None
    for i, c in enumerate(clips):
        p, _, t = c.partition('@'); d = json.load(open(p if p.endswith('.json') else f'{HERE}/../{p}.json')); f = min(d['frames'], key=lambda f: abs(f['t'] - float(t or 0))); d = dict(d, frames=[f])
        if os.environ.get('RIG') != 'doll': d = retarget(d)
        tool = tool or next(k for k in TOOLS if d['name'].startswith(k)); F = []
        for k, v in enumerate(VIEWS):
            M, o = turn(v); F.append(dict(d['frames'][0], t=float(k), W={n: np.c_[M @ np.array(m)[:, :3], M @ np.array(m)[:, 3] + (o - [0, 0, 3.2] if v == 'atas' else o)].tolist() for n, m in d['frames'][0]['W'].items()}))
        n = f'{i}_' + os.path.basename(p).replace('.json', '') + t; json.dump(dict(d, frames=F), open(f'{D}/{n}.json', 'w')); rows.append(n + ':' + ','.join(map(str, range(len(VIEWS)))))
    r = subprocess.run([BLENDER, '--background', '--python-exit-code', '1', '--python', f'{HERE}/pose_sheet.py', '--', out, tool, '0', *rows], env=dict(os.environ, CLIPDIR=D, PX=str(px)), capture_output=True, text=True); print(r.stderr[-800:] if r.returncode else 'ok')
if __name__ == '__main__': main(*sys.argv[1:])
