# Pemeriksa cacat animasi, di SETIAP bingkai: python pose_check.py [Klip ...]   (tanpa nama = semua klip tool)
#   tembus  = senjata masuk ke badan/kepala/kaki/lengan, atau tangan masuk ke badan/kepala (stud)
#   bilah   = saat ujung bergerak cepat: sudut mata bilah terhadap arah ayunan (0 = memotong, 90 = menampar, 180 = punggung duluan)
#   siku    = saat diam/jalan: lengan atas terangkat dari badan (0 = menggantung, 90 = setinggi bahu)
#   pelindung = pelindung tangan pedang yang disandarkan ikut lewat ke belakang bahu (di belakang garis tengahnya)
#   arah = bilah yang dipikul menyerong dari lurus ke belakang, dilihat dari atas (+ = ke kanan)
#   melayang = bilah yang disandarkan tidak menyentuh bahu
#   goyah   = saat diam: putaran tangan terhadap dada dibanding bingkai pertama (napas boleh, berpindah pose tidak)
#   sentak  = perubahan kecepatan putar sendi antar bingkai (derajat);  tanah = ujung senjata terdalam di bawah tanah
#   gagang  = tangan kiri melewati ujung gagang (memegang udara) atau menumpuk di tangan kanan
#   lepas   = tangan kiri tidak sampai ke gagang di badan avatar;  pulang = senjata berputar-putar sebelum kembali diam
#   tumpu   = lutut kaki tumpu & turunnya pinggul saat MENYERANG, dihitung seperti yang terlihat di game (serangan ber-Walk ditegakkan kode)
#   LIHAT   = bukan gagal: pergelangan menekuk dalam saat menyerang; buka gambarnya di detik itu, tanya "tangannya patah atau tidak?"
# Tiap klip diperiksa di DUA badan: boneka R15 (r15.py) dan avatar pemain (rigs.py).
# Bentuk senjata diambil dari models/<Tool>.glb (contoh titik disimpan di folder sementara; dibuat ulang bila .glb berubah).
import glob, json, os, subprocess, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); MODEL = f'{HERE}/../../models'; BLENDER = r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
sys.path.insert(0, HERE)   # Python bawaan Blender tidak menambahkan folder ini sendiri
from weapons import TOOLS, GRIP, EDGE, TWO, GUARD, MID, PAIRED, SLAM, STANCE, walks, LED   # bentuk & genggaman senjata: satu tempat, weapons.py
BACK = 15   # senjata yang dipikul: bilah maks menyerong sejauh ini (derajat, dilihat dari ATAS) dari lurus ke belakang. User 2026-12-23: "terlalu menyamping, kalo secara realistis pasti gaenak"
# Hantaman dari atas kepala: bilah jatuh TEGAK LURUS di tengah badan (user 2026-12-23: "miring, ga sesuai dengan orang waktu ngayun kebawah"; klip lama 20-28 derajat ke kanan)
STRAIGHT = dict(arah=8, ujung=1., jalur=2.2, dada=30)   # arah bilah & letak ujung saat menghantam, simpangan ujung selama turun (stud), puntiran dada (derajat)
LIMIT = dict(diam=.13, rapat=.2, serang=.17, bahu=.26, lengan=.32, bilah=35, sentak=50, tanah=-.7, siku=60, goyah=12)   # siku = lengan atas terangkat dari badan (derajat) saat Idle/Walk; diam = Idle/Walk; bahu = tempat senjata bersandar; lengan = lengan/tangan ke badan saat menyerang (rapat seperti ketiak)
if 'bpy' in sys.modules or '--dump' in sys.argv:
    import bpy
    src, dst = sys.argv[-2:]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src); g = np.random.default_rng(1); P = []
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        o.data.calc_loop_triangles(); v = np.array([o.matrix_world @ x.co for x in o.data.vertices]); t = v[np.array([x.vertices[:] for x in o.data.loop_triangles])]; a = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)
        k = g.choice(len(t), 700, p=a / a.sum()); r = np.sort(g.random((700, 2)), 1); w = np.c_[r[:, 0], r[:, 1] - r[:, 0], 1 - r[:, 1]]; P.append((t[k] * w[:, :, None]).sum(1)); P.append(v[::max(1, len(v) // 300)])
    P = np.vstack(P); np.save(dst, np.c_[P[:, 0], P[:, 2], -P[:, 1]]); sys.exit()
def points(tool):
    if tool == 'Bare': return np.array([(x, y - .158, z) for x in (-.08, .08) for y in (-.08, .08) for z in (.3, 0, -.4, -.8)])   # tanpa senjata: gagang pendek saja
    glb = f'{MODEL}/{tool}.glb'; dst = f'{tempfile.gettempdir()}/tool_points_{tool}_{int(os.path.getmtime(glb))}.npy'
    if not os.path.exists(dst): subprocess.run([BLENDER, '--background', '--python', os.path.abspath(__file__), '--', '--dump', glb, dst], capture_output=True)
    return np.load(dst) + GRIP[tool]
_u = np.linspace(-1, 1, 5); _B = np.array([(a, b, c) for a in _u for b in _u for c in _u if max(abs(a), abs(b), abs(c)) == 1])
def depth(P, M, size): q = np.abs((P - M[:, 3]) @ M[:, :3]); return float(np.max(np.min(np.array(size) / 2 - q, axis=1), initial=0))
def front(W):   # letak tangan kiri di sepanjang senjata bila di depan tangan kanan; 9 = tidak
    if 'Weapon' not in W: return 9
    z = float((W['Weapon'][:, :3].T @ (W['LeftHand'][:, 3] - W['Weapon'][:, 3]))[2]); return z if z < -.5 else 9
def check(d, tool):
    size = d['size']; P = points(tool); F = d['frames']; per = {}; low = (9, 0); edge = []; prev = None; mid = P[:, 2].min() * .8; dt = 1 / d.get('fps', 60)
    mid = MID.get(tool, mid)
    for f in F:
        W = {n: np.array(m if len(m) == 3 else [[*m[0][k], m[1][k]] for k in range(3)]) for n, m in f['W'].items()}; t = f['t']
        def hit(k, v):
            if v > .02: per.setdefault(k, []).append((t, v))
        now = {}
        for s in ('Right', 'Left') if tool in PAIRED else ('Right',):
            H = W.get('Weapon' if s == 'Right' else 'WeaponLeft', W[s + 'Hand']); w = P @ H[:, :3].T + H[:, 3]; z = w[:, 1].min(); low = min(low, (z, t))
            for n in W:
                if n.startswith('Weapon') or n in (s + 'Hand', s + 'LowerArm') or 'Hand' in n and tool not in PAIRED: continue
                hit(f'senjata>{n}', depth(w if n != 'LeftLowerArm' else w[(P[:, 2] < -.6) & (np.abs(P[:, 2] - front(W)) > .7)], W[n], size[n]))   # di sekitar tangan kiri yang memegang di DEPAN (tombak), gagang memang menyentuh lengan bawah
            tip = H[:, :3] @ [0, 0, mid] + H[:, 3]; now[s] = tip
            if prev and tool in EDGE:
                v = (tip - prev[s]) / dt; sp = np.linalg.norm(v); L = H[:, :3].T @ (v / (sp + 1e-9)); L[2] = 0; L /= np.linalg.norm(L) + 1e-9
                if sp > 45: edge.append((t, np.degrees(np.arccos(np.clip(-L[1] if EDGE[tool] == 'one' else abs(L[1]), -1, 1))), sp))
        prev = now
        for s, o in (('Right', 'Left'), ('Left', 'Right')):
            for a in ('LowerArm', 'Hand'):
                b = _B * np.array(size[s + a]) / 2 * .92; b = b @ W[s + a][:, :3].T + W[s + a][:, 3]
                for n in ('UpperTorso', 'LowerTorso', 'Head', o + 'UpperLeg', s + 'UpperLeg') + ((o + 'LowerArm',) if s == 'Right' else ()): hit(f'{s}{a}>{n}', depth(b, W[n], size[n]))
    jerk = (0, '', 0); names = [n for n in F[0]['W'] if not n.startswith('Weapon')]; par = lambda n: n
    G = [{n: np.array(f['W'][n] if len(f['W'][n]) == 3 else [[*f['W'][n][0][k], f['W'][n][1][k]] for k in range(3)])[:, :3] for n in names} for f in F]
    from scipy.spatial.transform import Rotation as R
    for n in names:
        w = np.array([R.from_matrix(a[n].T @ b[n]).as_rotvec(degrees=True) for a, b in zip(G, G[1:])])
        if len(w) > 2: j = np.linalg.norm(np.diff(w, axis=0), axis=1); k = int(j.argmax()); jerk = max(jerk, (float(j[k]), n, F[k + 1]['t']))
    return per, low, edge, jerk
def held(f): return np.array(f['W'].get('Weapon', f['W']['RightHand']))   # letak tangan khayal yang memegang senjata
def is_calm(n): return any(k in n for k in ('Idle', 'Walk', 'Sprint', 'Strafe', 'Diag'))
def bend(f, s): U, A = (np.array(f['W'][s + n])[:, 1] for n in ('UpperLeg', 'LowerLeg')); return float(np.degrees(np.arccos(np.clip(U @ A, -1, 1))))
# lutut = tekukan (0 = lurus): (rata-rata, terbesar). Revisi user 2026-12-23: kaki yang terlalu menekuk terlihat seperti orang jongkok, dan lolos
#   karena tidak pernah diukur. pinggul = turunnya pinggul dari pose berdiri (stud). Serangan ber-Walk ditegakkan kode (AttackStepSimulation).
# lengan yang mengayun bebas: tangan harus menyambung lengan bawah (animasi asli Roblox 0-40 derajat; BareWalk lama 77 = terkulai)
SWUNG = tuple(t + k for t in ('Bare', 'DualDagger') for k in ('Walk', 'Sprint')) + ('DualDaggerIdle',); WRIST = 40
def wrist(f, s): A, H = (np.array(f['W'][s + n])[:, :3] for n in ('LowerArm', 'Hand')); return float(np.degrees(2 * np.arcsin(np.clip(np.linalg.norm(A - H) / 8 ** .5, 0, 1))))
KNEE = dict(Idle=(35, 45, .2), Walk=(62, 105, .35), Sprint=(75, 130, .4))
# Serangan SELALU tegak, termasuk skill & charge (user 2026-12-23). Batas = combo greatsword yang dipilih user sebagai patokan (43, 62, 0,20) + sedikit ruang.
#   rata & p90 = tekukan lutut kaki tumpu; p90 memberi ruang redaman sesaat waktu mendarat. turun = pinggul rata-rata (stud). Hanya bingkai yang menapak.
FIGHT = dict(rata=50, p90=65, turun=.3); GROUNDED = .2; BENT = 100
def stand(d, straight):   # straight = ditegakkan AttackStepSimulation saat diam; rumusnya harus sama dengan di sana
    from r15 import J
    a, b = (float(np.linalg.norm(J['Right' + n][1] - J['Right' + m][2])) for n, m in (('LowerLeg', 'UpperLeg'), ('Foot', 'LowerLeg'))); out = []
    for f in d['frames']:
        W = {n: np.array(f['W'][n]) for n in ('LowerTorso', 'RightFoot', 'LeftFoot')}; at = lambda n, o: W[n][:, :3] @ o + W[n][:, 3]; S = ('Right', 'Left'); drop = np.array(f['pelvis'], float)
        hip = {s: at('LowerTorso', J[s + 'UpperLeg'][1]) for s in S}; ankle = {s: at(s + 'Foot', J[s + 'Foot'][2]) for s in S}; low = {s: W[s + 'Foot'][1, 3] - np.abs(W[s + 'Foot'][1, :3]) @ np.array(d['size'][s + 'Foot']) / 2 for s in S}
        if straight:
            half = np.clip((ankle['Right'][2] - ankle['Left'][2]) / 2, -STANCE['Spread'], STANCE['Spread']); ankle['Right'][2], ankle['Left'][2] = half, -half; rise = max(-drop[1], 0) * (1 - STANCE['KeepCrouch'])
            for s in S: hip[s] = hip[s] - drop * [1, 0, 1] * (1 - STANCE['KeepLunge']); w = (ankle[s] - hip[s]) * [1, 0, 1]; rise = min(rise, max(ankle[s][1] + np.sqrt(max(((a + b) * STANCE['MaxStretch']) ** 2 - w @ w, 0)) - hip[s][1], 0))
            for s in S: hip[s] = hip[s] + [0, rise, 0]
            drop = drop + [0, rise, 0]
        s = min(low, key=low.get)
        if low[s] < GROUNDED: out.append((180 - np.degrees(np.arccos(np.clip((a * a + b * b - min(np.linalg.norm(ankle[s] - hip[s]), a + b) ** 2) / (2 * a * b), -1, 1))), -drop[1], f['t']))
    return np.array(out)
def fold(f, s): A, H = (np.array(f['W'][s + n])[:, 1] for n in ('LowerArm', 'Hand')); return float(np.degrees(np.arccos(np.clip(A @ H, -1, 1))))   # tekukan saja, tanpa puntiran
def lift(f, s): U, A = (np.array(f['W'][n])[:, 1] for n in ('UpperTorso', s + 'UpperArm')); return float(np.degrees(np.arccos(np.clip(U @ A, -1, 1))))
def grip(f): A, B = np.array(f['W'].get('Weapon', f['W']['RightHand'])), np.array(f['W']['LeftHand']); o = np.array([0, 0 if 'Weapon' in f['W'] else -.158, 0]); return float((A[:, :3].T @ (B[:, 3] + B[:, :3] @ o - A[:, 3]))[2])   # jarak tangan kiri di belakang tangan kanan
def spin(d):   # sesudah tebasan: total putaran senjata (terhadap dada) sampai kembali diam vs putaran paling pendek
    A = [np.array(f['W']['UpperTorso'])[:, :3].T @ np.array(f['W'].get('Weapon', f['W']['RightHand']))[:, :3] for f in d['frames']]; ang = lambda a, b: float(np.degrees(np.arccos(np.clip((np.trace(a.T @ b) - 1) / 2, -1, 1))))
    w = [ang(np.array(a['W'].get('Weapon', a['W']['RightHand']))[:, :3], np.array(b['W'].get('Weapon', b['W']['RightHand']))[:, :3]) for a, b in zip(d['frames'], d['frames'][1:])]; k = int(np.argmax(w)) + 4; return (sum(ang(a, b) for a, b in zip(A[k:], A[k + 1:])), ang(A[k], A[-1])) if k < len(A) - 2 else (0, 0)
SPIN = ('Swing', 'Cleave', 'Slash', 'Thrust', 'Sweep')   # klip yang jalan pulangnya diperiksa
def slam(d, reach):   # -> (arah, ujung, jalur, dada) terburuk; hantaman = bilah pertama kali mendatar sesudah ayunan tercepat
    H = np.array([np.array(f['W'].get('Weapon', f['W']['RightHand'])) for f in d['frames']]); D = -H[:, :3, 2]; tip = H[:, :3, 3] + D * reach; v = np.linalg.norm(np.diff(tip, axis=0), axis=1); down = np.r_[0, -np.diff(tip[:, 1])]; k = int(down.argmax())
    while k < len(D) - 1 and D[k, 1] > .1: k += 1
    n = round(.25 * d.get('fps', 60)); a = k
    while a > 0 and D[a, 1] < .85 and D[a, 2] < 0: a -= 1
    big = lambda x: float(x[np.abs(x).argmax()]); T = np.array([np.array(f['W']['UpperTorso']) for f in d['frames'][k:k + n]]); return big(np.degrees(np.arctan2(D[k:k + n, 0], -D[k:k + n, 2]))), big(tip[k:k + n, 0]), big(tip[a:k + 1, 0]), big(np.degrees(np.arctan2(T[:, 0, 2], T[:, 2, 2])))
# Badan memimpin, limb lepas (user 2026-12-24). copot = geseran pangkal lengan/kaki; tertinggal = tebasan sudah selesai tetapi
#   senjata belum melewati arah dada (badan berputar mengikuti senjata, bukan sebaliknya: kapak v7 tertinggal 77 derajat)
BODY = dict(copot=.5, tertinggal=0)
def body(d, slam_):   # -> daftar cacat
    from clip_io import LOOSE, detach
    out = []; W = [{n: (np.array(m)[:, :3], np.array(m)[:, 3]) for n, m in f['W'].items()} for f in d['frames']]; T = [f['t'] for f in d['frames']]
    g = max((float(np.linalg.norm(detach(w, n))), n, t) for w, t in zip(W, T) for n in LOOSE)
    if g[0] > BODY['copot']: out.append(f"limb copot: {g[1]} bergeser {g[0]:.2f} (maks {BODY['copot']}) @{g[2]:.2f}")
    if not slam_ and 'Thrust' not in d['name']:   # tusukan lurus tidak punya busur
        yaw = lambda v: np.degrees(np.arctan2(-v[0], -v[2])); A = np.unwrap([yaw(-w.get('Weapon', w['RightHand'])[0][:, 2]) for w in W], period=360); C = np.unwrap([yaw(-w['UpperTorso'][0][:, 2]) for w in W], period=360); v = np.gradient(A); i = int(np.abs(v).argmax()); s = np.sign(v[i]); j = i
        while j < len(v) - 1 and v[j] * s > .15 * abs(v[i]): j += 1
        lag = float(((A[j] - C[j]) * s + 180) % 360 - 180)
        if lag < BODY['tertinggal']: out.append(f'badan tidak memimpin: senjata tertinggal {-lag:.0f} derajat dari dada di akhir ayunan @{T[j]:.2f}')
    return out
def report(path, tool, rig='boneka'):
    d = json.load(open(path)); avatar = rig == 'avatar'
    if avatar: from rigs import retarget; d = retarget(d)
    more = .14 if avatar else 0   # badan avatar tidak dipakai saat merancang: boleh sedikit lebih rapat
    per, low, edge, jerk = check(d, tool); name = os.path.basename(path)[:-5]; bad = []
    if avatar and d['miss'][0] > .15: bad.append(f"lepas: tangan kiri {d['miss'][0]:.2f} stud dari gagang @{d['miss'][1]:.2f}")
    if not avatar and tool in TWO:   # tangan kiri harus berada DI gagang, bukan melewati ujungnya
        end = points(tool)[:, 2].max(); g = [(grip(f), f['t']) for f in d['frames'] if f.get('two', 0) > .9]
        if g and max(g)[0] > end - .2: bad.append(f'gagang: tangan kiri {max(g)[0]:.2f} di belakang tangan kanan @{max(g)[1]:.2f}, gagang habis di {end:.2f}')
        if g and min(abs(x) for x, _ in g) < .42: bad.append('gagang: kedua tangan bertumpuk')
    if not avatar and any(k in name for k in SPIN):
        a, b = spin(d)
        if a > 1.35 * b + 110: bad.append(f'pulang: senjata berputar {a:.0f} derajat, terpendek {b:.0f}')
    for k, v in sorted(per.items(), key=lambda x: -max(b for _, b in x[1])):
        m = max(v, key=lambda x: x[1])
        if m[1] > LIMIT['bahu' if tool in GUARD and k in ('senjata>RightUpperArm', 'RightLowerArm>UpperTorso') and (is_calm(name)) else 'diam' if (is_calm(name)) and k[0] == 's' else 'rapat' if is_calm(name) else 'bahu' if k == 'senjata>RightUpperArm' else 'serang' if k[0] == 's' else 'lengan'] + more: bad.append(f'{k} {m[1]:.2f} @{m[0]:.2f} ({v[0][0]:.2f}-{v[-1][0]:.2f})')
    calm = is_calm(name)
    if d.get('locked'):   # pergelangan tidak dianimasikan (user 2026-12-29)
        m = max((wrist(f, s), f['t'], s) for f in d['frames'] for s in ('Right', 'Left'))
        if m[0] > 1: bad.append(f'pergelangan {m[2]} bergerak {m[0]:.1f} derajat @{m[1]:.2f} (harus 0)')
    if name.startswith(SLAM):
        for k, x in zip(STRAIGHT, slam(d, -points(tool)[:, 2].min())):
            if abs(x) > STRAIGHT[k]: bad.append(f'hantaman miring: {k} {x:.1f} (maks {STRAIGHT[k]}, + = kanan)')
    if name in SWUNG:
        m = max((wrist(f, s), f['t'], s) for f in d['frames'] for s in ('Right', 'Left'))
        if m[0] > WRIST: bad.append(f'pergelangan {m[2]} terkulai {m[0]:.0f} (maks {WRIST}) @{m[1]:.2f}')
    for k, (mean, most, drop) in KNEE.items():
        if name.endswith(k):
            B = [(bend(f, s), f['t']) for f in d['frames'] for s in ('Right', 'Left')]; m = max(B); a = np.mean([b for b, _ in B]); h = -min(f['pelvis'][1] for f in d['frames'])
            if a > mean or m[0] > most: bad.append(f'lutut rata-rata {a:.0f} (maks {mean}), terbesar {m[0]:.0f} (maks {most}) @{m[1]:.2f}')
            if h > drop: bad.append(f'pinggul turun {h:.2f} stud (maks {drop})')
    look = []
    if not avatar and not calm and 'Air' not in name and 'Aim' not in name and tool != 'Bare':
        if any(k in name for k in SPIN + ('Leap',)): (bad if tool in LED else look).extend(('' if tool in LED else 'LIHAT ') + x for x in body(d, name.startswith(SLAM)))
        X = stand(d, walks().get(name.split('_v')[0], False))
        if len(X):
            got = dict(rata=X[:, 0].mean(), p90=np.percentile(X[:, 0], 90), turun=X[:, 1].mean()); top = X[X[:, 0].argmax()]
            if any(got[k] > FIGHT[k] for k in FIGHT): bad.append(f"tumpu: jongkok saat menyerang, lutut rata-rata {got['rata']:.0f} (maks {FIGHT['rata']}), p90 {got['p90']:.0f} (maks {FIGHT['p90']}), pinggul turun {got['turun']:.2f} (maks {FIGHT['turun']}); terdalam {top[0]:.0f} @{top[2]:.2f}")
        for s in ('Right', 'Left'):
            m = max((fold(f, s), f['t']) for f in d['frames'])
            if m[0] > BENT: look.append(f'LIHAT pergelangan {s} menekuk {m[0]:.0f} @{m[1]:.2f}')
    if calm:
        if tool in GUARD:   # senjata yang bersandar di bahu: pelindung tangannya di depan bahu, bukan melintang di tengkuk
            P = points(tool); P = P[(P[:, 2] < GUARD[tool][0]) & (P[:, 2] > GUARD[tool][1])]; Q = lambda f: ((P @ held(f)[:, :3].T + held(f)[:, 3]) - np.array(f['W']['UpperTorso'])[:, 3]) @ np.array(f['W']['UpperTorso'])[:, :3]; m = max((float(max((z for x, _, z in Q(f) if x < .85), default=-1)), f['t']) for f in d['frames'])   # hanya di sekitar leher; ujung di luar bahu tidak mengganggu
            if m[0] > -.1 + 1.3 * more: bad.append(f'pelindung {m[0] + .5:.2f} stud melewati dada depan @{m[1]:.2f}: harus di depan bahu')
            Y = [float(np.degrees(np.arctan2(*(-held(f)[:, 2])[[0, 2]]))) for f in d['frames']]; y = max(Y, key=abs) if 'Idle' in name else float(np.mean(Y))
            if abs(y) > BACK: bad.append(f'arah: bilah menyerong {y:.0f} derajat dari lurus ke belakang (maks {BACK})')
            B = points(tool); B = B[B[:, 2] < GUARD[tool][1] + .05]; w = (0, 0)   # bilahnya bersandar, bukan melayang di atas bahu
            for f in d['frames'][::6]:
                H = held(f); p = B @ H[:, :3].T + H[:, 3]; g = min(float(np.linalg.norm(np.maximum(np.abs((p - np.array(f['W'][n])[:, 3]) @ np.array(f['W'][n])[:, :3]) - np.array(d['size'][n]) / 2, 0), axis=1).min()) for n in ('UpperTorso', 'RightUpperArm')); w = max(w, (g, f['t']))
            if w[0] > .4: bad.append(f'melayang: bilah {w[0]:.2f} stud dari bahu @{w[1]:.2f}')
        for s in ('Right', 'Left'):
            m = max((lift(f, s), f['t']) for f in d['frames'])
            G = [np.array(f['W']['UpperTorso'])[:, :3].T @ np.array(f['W'][s + 'Hand'])[:, :3] for f in d['frames']]; g = max(float(np.degrees(np.arccos(np.clip((np.trace(G[0].T @ x) - 1) / 2, -1, 1)))) for x in G)
            if 'Idle' in name and g > LIMIT['goyah']: bad.append(f'goyah {s}: tangan berpindah {g:.0f} derajat saat diam')
            if m[0] > LIMIT['siku'] + (5 if (s == 'Left' and tool in TWO) or tool in GUARD else 0): bad.append(f'siku {s} terangkat {m[0]:.0f} @{m[1]:.2f}')
    if edge and not calm:
        fast = max(edge, key=lambda x: x[2]); m = max((x for x in edge if x[2] > .7 * fast[2]), key=lambda x: x[1])   # hanya saat menebas, bukan saat kembali siaga
        if fast[1] > LIMIT['bilah'] + (7 if EDGE[tool] == 'both' else 0) or m[1] > 55: bad.append(f'BILAH saat tercepat {fast[1]:.0f} @{fast[0]:.2f}; terburuk {m[1]:.0f} @{m[0]:.2f}')
    if jerk[0] > LIMIT['sentak']: bad.append(f'sentak {jerk[0]:.0f} {jerk[1]} @{jerk[2]:.2f}')
    if low[0] < LIMIT['tanah'] - more: bad.append(f'tanah {low[0]:.2f} @{low[1]:.2f}')
    print(('LULUS ' if not bad else 'GAGAL ') + name + (' [avatar]' if avatar else ''), *bad, *look, sep='\n    ' if bad or look else ''); return not bad
if __name__ == '__main__':
    want = sys.argv[1:]; ok = []
    for p in sorted(glob.glob(f'{HERE}/../*.json')):
        n = os.path.basename(p)[:-5]; t = next((t for t in (*TOOLS, 'Bare') if n.startswith(t)), None)
        if t and (not want or n in want or t in want): ok += [report(p, t), report(p, t, 'avatar')]
    print(f'{sum(ok)}/{len(ok)} lulus')
