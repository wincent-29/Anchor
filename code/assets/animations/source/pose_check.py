# Pemeriksa cacat animasi, di SETIAP bingkai: python pose_check.py [Klip ...]   (tanpa nama = semua klip tool)
#   tembus  = senjata masuk ke badan/kepala/kaki/lengan, atau tangan masuk ke badan/kepala (stud)
#   bilah   = saat ujung bergerak cepat: sudut mata bilah terhadap arah ayunan (0 = memotong, 90 = menampar, 180 = punggung duluan)
#   siku    = saat diam/jalan: lengan atas terangkat dari badan (0 = menggantung, 90 = setinggi bahu)
#   goyah   = saat diam: putaran tangan terhadap dada dibanding bingkai pertama (napas boleh, berpindah pose tidak)
#   sentak  = perubahan kecepatan putar sendi antar bingkai (derajat);  tanah = ujung senjata terdalam di bawah tanah
# Bentuk senjata diambil dari models/<Tool>.glb (contoh titik disimpan di folder sementara; dibuat ulang bila .glb berubah).
import glob, json, os, subprocess, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); MODEL = f'{HERE}/../../models'; BLENDER = r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
TOOLS = ('BoardingAxe', 'BoardingPike', 'Blunderbuss', 'CaptainsGreatsword', 'DualDagger')
EDGE = dict(BoardingAxe='one', CaptainsGreatsword='both', DualDagger='both')   # sisi tajam: -Y saja, atau dua sisi
LIMIT = dict(diam=.13, serang=.17, bahu=.26, lengan=.24, bilah=35, sentak=50, tanah=-.7, siku=60, goyah=12)   # siku = lengan atas terangkat dari badan (derajat) saat Idle/Walk; diam = Idle/Walk; bahu = tempat senjata bersandar; lengan = lengan/tangan ke badan saat menyerang (rapat seperti ketiak)
if 'bpy' in sys.modules or '--dump' in sys.argv:
    import bpy
    src, dst = sys.argv[-2:]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src); g = np.random.default_rng(1); P = []
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        o.data.calc_loop_triangles(); v = np.array([o.matrix_world @ x.co for x in o.data.vertices]); t = v[np.array([x.vertices[:] for x in o.data.loop_triangles])]; a = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)
        k = g.choice(len(t), 700, p=a / a.sum()); r = np.sort(g.random((700, 2)), 1); w = np.c_[r[:, 0], r[:, 1] - r[:, 0], 1 - r[:, 1]]; P.append((t[k] * w[:, :, None]).sum(1)); P.append(v[::max(1, len(v) // 300)])
    P = np.vstack(P); np.save(dst, np.c_[P[:, 0], P[:, 2], -P[:, 1]]); sys.exit()
def points(tool):
    glb = f'{MODEL}/{tool}.glb'; dst = f'{tempfile.gettempdir()}/tool_points_{tool}_{int(os.path.getmtime(glb))}.npy'
    if not os.path.exists(dst): subprocess.run([BLENDER, '--background', '--python', os.path.abspath(__file__), '--', '--dump', glb, dst], capture_output=True)
    P = np.load(dst); return P + ([0, 0, 0] if tool == 'BoardingAxe' else [0, -.158, 0])
_u = np.linspace(-1, 1, 5); _B = np.array([(a, b, c) for a in _u for b in _u for c in _u if max(abs(a), abs(b), abs(c)) == 1])
def depth(P, M, size): q = np.abs((P - M[:, 3]) @ M[:, :3]); return float(np.max(np.min(np.array(size) / 2 - q, axis=1), initial=0))
def check(path, tool):
    d = json.load(open(path)); size = d['size']; P = points(tool); F = d['frames']; per = {}; low = (9, 0); edge = []; prev = None; mid = P[:, 2].min() * .8; dt = 1 / d.get('fps', 60)
    if tool == 'BoardingAxe': mid = -3.3
    for f in F:
        W = {n: np.array(m if len(m) == 3 else [[*m[0][k], m[1][k]] for k in range(3)]) for n, m in f['W'].items()}; t = f['t']
        def hit(k, v):
            if v > .02: per.setdefault(k, []).append((t, v))
        now = {}
        for s in ('Right', 'Left') if tool == 'DualDagger' else ('Right',):
            H = W[s + 'Hand']; w = P @ H[:, :3].T + H[:, 3]; z = w[:, 1].min(); low = min(low, (z, t))
            for n in W:
                if n in (s + 'Hand', s + 'LowerArm') or 'Hand' in n and tool != 'DualDagger': continue
                hit(f'senjata>{n}', depth(w if n != 'LeftLowerArm' else w[P[:, 2] < -.6], W[n], size[n]))
            tip = H[:, :3] @ [0, 0, mid] + H[:, 3]; now[s] = tip
            if prev and tool in EDGE:
                v = (tip - prev[s]) / dt; sp = np.linalg.norm(v); L = H[:, :3].T @ (v / (sp + 1e-9)); L[2] = 0; L /= np.linalg.norm(L) + 1e-9
                if sp > 45: edge.append((t, np.degrees(np.arccos(np.clip(-L[1] if EDGE[tool] == 'one' else abs(L[1]), -1, 1))), sp))
        prev = now
        for s, o in (('Right', 'Left'), ('Left', 'Right')):
            for a in ('LowerArm', 'Hand'):
                b = _B * np.array(size[s + a]) / 2 * .92; b = b @ W[s + a][:, :3].T + W[s + a][:, 3]
                for n in ('UpperTorso', 'LowerTorso', 'Head', o + 'UpperLeg', s + 'UpperLeg') + ((o + 'LowerArm',) if s == 'Right' else ()): hit(f'{s}{a}>{n}', depth(b, W[n], size[n]))
    jerk = (0, '', 0); names = list(F[0]['W']); par = lambda n: n
    G = [{n: np.array(f['W'][n] if len(f['W'][n]) == 3 else [[*f['W'][n][0][k], f['W'][n][1][k]] for k in range(3)])[:, :3] for n in names} for f in F]
    from scipy.spatial.transform import Rotation as R
    for n in names:
        w = np.array([R.from_matrix(a[n].T @ b[n]).as_rotvec(degrees=True) for a, b in zip(G, G[1:])])
        if len(w) > 2: j = np.linalg.norm(np.diff(w, axis=0), axis=1); k = int(j.argmax()); jerk = max(jerk, (float(j[k]), n, F[k + 1]['t']))
    return per, low, edge, jerk
def lift(f, s): U, A = (np.array(f['W'][n])[:, 1] for n in ('UpperTorso', s + 'UpperArm')); return float(np.degrees(np.arccos(np.clip(U @ A, -1, 1))))
def report(path, tool):
    per, low, edge, jerk = check(path, tool); name = os.path.basename(path)[:-5]; bad = []
    for k, v in sorted(per.items(), key=lambda x: -max(b for _, b in x[1])):
        m = max(v, key=lambda x: x[1])
        if m[1] > LIMIT['diam' if 'Idle' in name or 'Walk' in name else 'bahu' if k == 'senjata>RightUpperArm' else 'serang' if k[0] == 's' else 'lengan']: bad.append(f'{k} {m[1]:.2f} @{m[0]:.2f} ({v[0][0]:.2f}-{v[-1][0]:.2f})')
    calm = 'Idle' in name or 'Walk' in name
    if calm:
        for s in ('Right', 'Left'):
            m = max((lift(f, s), f['t']) for f in json.load(open(path))['frames'])
            G = [np.array(f['W']['UpperTorso'])[:, :3].T @ np.array(f['W'][s + 'Hand'])[:, :3] for f in json.load(open(path))['frames']]; g = max(float(np.degrees(np.arccos(np.clip((np.trace(G[0].T @ x) - 1) / 2, -1, 1)))) for x in G)
            if 'Idle' in name and g > LIMIT['goyah']: bad.append(f'goyah {s}: tangan berpindah {g:.0f} derajat saat diam')
            if m[0] > LIMIT['siku']: bad.append(f'siku {s} terangkat {m[0]:.0f} @{m[1]:.2f}')
    if edge and not calm:
        fast = max(edge, key=lambda x: x[2]); m = max((x for x in edge if x[2] > .7 * fast[2]), key=lambda x: x[1])   # hanya saat menebas, bukan saat kembali siaga
        if fast[1] > LIMIT['bilah'] or m[1] > 55: bad.append(f'BILAH saat tercepat {fast[1]:.0f} @{fast[0]:.2f}; terburuk {m[1]:.0f} @{m[0]:.2f}')
    if jerk[0] > LIMIT['sentak']: bad.append(f'sentak {jerk[0]:.0f} {jerk[1]} @{jerk[2]:.2f}')
    if low[0] < LIMIT['tanah']: bad.append(f'tanah {low[0]:.2f} @{low[1]:.2f}')
    print(('LULUS ' if not bad else 'GAGAL ') + name, *bad, sep='\n    ' if bad else ''); return not bad
if __name__ == '__main__':
    want = sys.argv[1:]; ok = []
    for p in sorted(glob.glob(f'{HERE}/../*.json')):
        n = os.path.basename(p)[:-5]; t = next((t for t in TOOLS if n.startswith(t)), None)
        if t and (not want or n in want or t in want): ok.append(report(p, t))
    print(f'{sum(ok)}/{len(ok)} lulus')
