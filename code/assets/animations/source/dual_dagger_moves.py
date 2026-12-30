# Rancangan gerak Dual Dagger rev 2 (user 2026-12-30), tanpa Blender: badan dari pose kunci, lengan dari pencari TANPA PERGELANGAN (no_wrist.py).
#   python dual_dagger_moves.py poses              -> ../DualDaggerPoses_v2.json (lembar pose, titik cek 2)
#   python dual_dagger_moves.py sketch <Klip> <keluaran.jpg> [PSD] [tiap n bingkai]   -> gambar cepat di badan avatar
# Sumbu tulisan: (kanan, depan, atas) stud. Tangan (telapak) dari pusat dada; telapak kaki dari titik berdiri. Arah bilah = (yaw, pitch) dunia, yaw + = kiri, pitch + = naik.
import json, os, sys
import numpy as np
import no_wrist as nw
from pose_kit import leg, way, wrot
from r15 import HIP_Y, J, eul, step
# Bahu tidak ikut naik (user 2026-12-30: "bahunya ikutan naik saat menyerang ... goofy"): pangkal lengan boleh bergeser ke depan / samping, tetapi
# hampir tidak ke atas / bawah, dan ujung atas lengan tidak menonjol di atas dada. Hanya untuk Dual Dagger, jadi no_wrist.py tidak diubah.
SHOULDER = dict(up=.03, down=.12, top=.34)   # stud
_terms = nw.terms
def terms(U0, p, x, *a, **k):
    s = 'Right' if x > 0 else 'Left'; U, _, cU, *_ = nw.chain(U0, p, x); y = p[..., 6]; h = np.array(nw.SIZE[s + 'UpperArm']) / 2
    top = cU[..., 1] + np.sqrt((U[..., 1, :] * h) ** 2 + 1e-4).sum(-1) - nw.SIZE['UpperTorso'][1] / 2; m = np.maximum
    return np.concatenate([_terms(U0, p, x, *a, **k), np.stack([12 * m(y - SHOULDER['up'], 0), 8 * m(-y - SHOULDER['down'], 0), 5 * m(top - SHOULDER['top'], 0)], -1)], -1)
nw.terms = terms
TOOL = 'DualDagger'; rb = lambda v: np.array([v[0], v[2], -v[1]], float)
TALL = dict(lf=(-.55, .62, 0, 8, 0), rf=(.6, -.6, 0, -36, 0)); REST = dict(lf=(-.46, .16, 0, 8, 0), rf=(.5, -.12, 0, -14, 0))   # kuda-kuda tegak & berdiri santai (sama dengan stage/stance.py)

def body(p):   # pose badan -> W tanpa lengan. hip & wst = (pitch, yaw, roll); head = (pitch, yaw) dunia; flip = salto ke belakang (derajat), up = tinggi lompatan
    root = (np.eye(3), np.array([0, HIP_Y, 0])); pel = rb(p.get('pel', (0, 0, -.08))); h = eul(*p.get('hip', (0, 0, 0))); W = {'LowerTorso': step(root, 'LowerTorso', h, pel)}
    W['UpperTorso'] = to = step(W['LowerTorso'], 'UpperTorso', eul(*p.get('wst', (0, 0, 0)))); a = p.get('head', (0, 0)); W['Head'] = step(to, 'Head', to[0].T @ eul(a[0], a[1], 0)); miss = 0
    for s, k in (('Right', 'rf'), ('Left', 'lf')):
        f = p.get(k, TALL[k]); pole = eul(0, f[3], 0) @ np.array([0, .15, -1.]); a = np.radians(abs(f[4])); up = .262 * np.cos(a) + .5 * np.sin(a)
        _, c, m = leg(W['LowerTorso'], s, np.array([f[0], f[2] + up, -f[1]]), eul(f[4], f[3], 0), pole / np.linalg.norm(pole)); miss = max(miss, m)
        for n, x in zip(('UpperLeg', 'LowerLeg', 'Foot'), c): W[s + n] = x
    return W, pel, miss
def salto(W, pel, deg, up):   # seluruh badan diputar mengelilingi perut, lalu diangkat
    q = eul(deg, 0, 0); c = np.array([0, HIP_Y - .3, 0]) + [0, pel[1], pel[2]]; W = {n: (q @ r, c + q @ (x - c) + [0, up, 0]) for n, (r, x) in W.items()}
    _, a, b = J['LowerTorso']; return W, W['LowerTorso'][1] - np.array([0, HIP_Y, 0]) - a + W['LowerTorso'][0] @ b
def blade(d, edge):   # arah bilah + arah mata -> putaran model (bilah -Z, mata +-Y)
    z = -way(*d); y = -way(*edge) if len(edge) == 2 else -rb(edge); y = y - z * (y @ z); y /= np.linalg.norm(y); return np.stack([np.cross(y, z), y, z], 1)
def arm(W, side, hand, d, edge, other=None):   # satu pose, dicari dari banyak awal; mata bilah dua sisi, jadi kedua sisi dicoba
    T, t = W['UpperTorso']; best = None; B = {b: ((T.T @ W[b][0])[None], (T.T @ (W[b][1] - t))[None]) for b in nw.BODY}; oth = other and {n: ((T.T @ W['Left' + n][0])[None], (T.T @ (W['Left' + n][1] - t))[None]) for n in ('UpperArm', 'LowerArm', 'Hand')}
    for s in (1, -1):
        M = blade(d, edge) @ np.diag([s, s, 1.]); g = ((T.T @ M)[None], rb(hand)[None], np.array([1.6]), np.array([1.3]), np.array([.55])); U, p, c = nw.track(g, TOOL, side, B, False, oth, K=120)
        if best is None or c < best[2]: best = U, p, c, s
    return best
def solve(p):
    W, pel, miss = body(p); info = []
    sol = {}
    for side, k in (('Left', 'l'), ('Right', 'r')):
        hand, d, edge = p[k]; U, q, c, s = arm(W, side, hand, d, edge, side == 'Right'); f = dict(W=W); nw.apply([f], side, U, q, TOOL); sol[side] = q
        L, H = W[side + 'LowerArm'], W[side + 'Hand']; V = H[0] @ nw.tilt(TOOL); a = np.degrees(np.arccos(np.clip(-V[:, 2] @ way(*d), -1, 1))); T, t = W['UpperTorso']; g = T.T @ (H[1] + H[0] @ nw.PALM - t) - rb(hand); info.append(f'{side[0]}: arah {a:3.0f} telapak {np.linalg.norm(g):.2f} bahu {np.linalg.norm(q[0, 5:8]):.2f} siku {np.degrees(q[0, 3]):3.0f}')
    if 'flip' in p: W, pel = salto(W, pel, p['flip'], p.get('up', 0))
    return dict(W=W, pelvis=[float(x) for x in pel], two=0.), ' | '.join(info) + f' | kaki {miss:.2f}'
def store(name, F, loop=False):
    from clip_io import save
    nw.ghost(F, TOOL); I = (np.eye(3), np.zeros(3))
    for f in F: f['T'] = {n: f['W'].get(J[n][0], I)[0].T @ f['W'][n][0] for n in f['W'] if n in J}
    save(name, F, loop)

# ---------------- Pose kunci (titik cek 2). Isi: (telapak, arah bilah, arah mata bilah)
POSES = [
    ('Idle', dict(REST, pel=(0, 0, -.04), hip=(0, -3, 0), wst=(-1, -2, 0), r=((1.55, .3, -1.2), (-22, -27), (0, 0, -1)), l=((-1.55, .3, -1.2), (22, -27), (0, 0, -1)))),
    ('Tarik 1', dict(hip=(0, -14, 0), wst=(2, -26, 0), r=((1.95, -.05, .5), (-105, 45), (30, 0)), l=((-1.1, 1.45, -.05), (12, 22), (0, 0, 1)))),
    ('KENA 1', dict(hip=(-1, 10, 0), wst=(-6, 18, 0), r=((.25, 1.72, -.1), (64, -8), (154, -25)), l=((-1.8, -.6, -.6), (158, -4), (0, 0, -1)))),
    ('Akhir 1', dict(hip=(-1, 15, 0), wst=(-7, 28, 0), r=((-.1, 1.5, -.45), (92, -18), (180, -20)), l=((-1.95, -.1, .45), (110, 42), (-30, 0)))),
    ('KENA 2', dict(hip=(-1, -8, 0), wst=(-6, -14, 0), r=((.15, 1.35, -1.25), (80, -18), (0, 0, -1)), l=((-.2, 1.85, .5), (-66, 2), (-156, -20)))),
    ('Silang (akhir 2)', dict(hip=(-1, -10, 0), wst=(-7, -14, 0), r=((.15, 1.35, -1.25), (78, -14), (0, 0, -1)), l=((-.05, 1.85, .5), (-86, 0), (-176, 0)))),
    ('KENA 3', dict(hip=(0, 0, 0), wst=(1, 0, 0), r=((1.5, 1.45, -.2), (-32, 0), (-122, 0)), l=((-1.5, 1.45, .1), (32, 6), (122, 0)))),
    ('Terbuka (akhir 3)', dict(hip=(1, 0, 0), wst=(5, 0, 0), r=((2.3, .35, -.05), (-88, 8), (180, 0)), l=((-2.3, .35, .1), (88, 12), (180, 0)))),
    ('Skill: buka', dict(hip=(2, 0, 0), wst=(8, 0, 0), r=((1.85, .1, 1.0), (-70, 58), (20, -20)), l=((-1.85, .1, 1.0), (70, 58), (-20, -20)))),
    ('Skill: KENA X', dict(hip=(-3, 0, 0), wst=(-12, 0, 0), r=((.0, 1.55, -.6), (66, 8), (150, -45)), l=((.0, 1.6, .5), (-66, 14), (-150, -45)))),
    ('Skill: salto', dict(flip=170, up=2.3, pel=(0, 0, -.1), hip=(0, 0, 0), wst=(-14, 0, 0), head=(-14, 0), lf=(-.5, .75, 1.1, 0, -20), rf=(.5, .7, 1.05, 0, -20), r=((2.1, .5, -.3), (-62, -8), (0, 0, -1)), l=((-2.1, .5, -.3), (62, -8), (0, 0, -1)))),
    ('Skill: siap', dict(hip=(-2, -14, 0), wst=(-8, -20, 0), r=((2.1, -.6, -.52), (-120, 6), (0, 0, -1)), l=((-1.15, 1.5, 0), (8, 20), (0, 0, 1)))),
    ('Pounce: melesat', dict(pel=(0, .15, -.12), up=.35, flip=0, hip=(-22, 4, 0), wst=(-14, 4, 0), head=(-4, 0), lf=(-.5, 1.15, .1, 4, 18), rf=(.55, -1.25, .2, -10, -50), r=((1.9, 1.0, .05), (-62, 2), (-152, 0)), l=((-1.9, 1.0, .2), (62, 6), (152, 0)))),
    ('Pounce: akhir', dict(pel=(0, .05, -.12), hip=(-4, 6, 0), wst=(-8, 8, 0), lf=(-.6, .8, 0, 8, 0), rf=(.62, -.75, 0, -30, -10), r=((1.95, -.9, -.72), (-132, 2), (0, 0, -1)), l=((-1.95, -.9, -.66), (132, 5), (0, 0, -1)))),
]
def poses():
    from multiprocessing import Pool
    with Pool(5) as q: G = q.map(solve, [p for _, p in POSES], 1)
    F = []
    for i, ((n, _), (f, s)) in enumerate(zip(POSES, G)): f['t'] = float(i); F.append(f); print(f'{i:2} {n:20} {s}')
    store('DualDaggerPoses_v2', F)
def sketch(clip, out, cams='PSD', every=1, a=0, b=9999):
    sys.path.insert(0, f'{nw.HERE}/../stage'); import sketch as sk; from rigs import retarget
    d = json.load(open(f'{nw.HERE}/../{clip}.json')); d = retarget(d)
    for i, f in enumerate(d['frames']):   # pengecat menggambar bilah lurus di tangan; dipinjami kerangka senjata yang sudah miring
        for s, w in (('RightHand', 'Weapon'), ('LeftHand', 'WeaponLeft')): f['W'][s] = f['W'].pop(w)
    sk.CAM.update(P=((.0, -9.5, 5.2), (0, 2, 3.0)), A=((0, .6, 13), (0, .61, 3)), F=((0, 10, 4), (0, 0, 3))); sk.sheet(d, cams, out, int(every), int(a), int(b), cols=min(8, len(d['frames'])), w=290, h=250)
# ---------------- Klip. Kunci = (detik, pose). Pose diambil dari POSES; yang ditulis di sini hanya selisihnya.
#   python dual_dagger_moves.py clips   -> semua klip Dual Dagger (urut: yang belakangan dikunci ke ujung klip sebelumnya)
FPS = 60; GAP = .32   # jarak antar pukulan = CancelAt di Config
P_ = dict(POSES); K = lambda n, **k: {**P_[n], **k}; IDLE = P_['Idle']
D0 = dict(pel=(0, 0, -.08), hip=(0, 0, 0), wst=(0, 0, 0), head=(0, 0), lf=TALL['lf'], rf=TALL['rf'], flip=(0,), up=(0,), r=None, l=None)
def edge(e): return way(*e) if len(e) == 2 else rb(e)
def drift(p, k=1.): return dict(p, wst=tuple(np.array(p.get('wst', (0, 0, 0))) * (1 + .12 * k)), pel=(0, .03 * k, -.12), r=((np.array(p['r'][0]) + [0, 0, -.06 * k]), (p['r'][1][0] * (1 + .05 * k), p['r'][1][1] - 3 * k), p['r'][2]), l=((np.array(p['l'][0]) + [0, 0, -.06 * k]), (p['l'][1][0] * (1 + .05 * k), p['l'][1][1] - 3 * k), p['l'][2]))   # pose akhir tetap hidup: ayunan masih mengalir sedikit
def mixed(p, q, k):   # campuran dua pose; mata bilah ikut yang lebih dekat
    f = lambda a, b: tuple(np.array(a, float) * (1 - k) + np.array(b, float) * k); o = {n: f(np.atleast_1d(p.get(n, D0[n])), np.atleast_1d(q.get(n, D0[n]))) for n in ('pel', 'hip', 'wst', 'head', 'lf', 'rf')}
    for n in 'rl': o[n] = f(p[n][0], q[n][0]), f(p[n][1], q[n][1]), (q if k > .5 else p)[n][2]
    return o
A1, K1, E1, K2, E2, K3, E3, A4, K4, FL, RD, DS, DE = (P_[n] for n in ('Tarik 1', 'KENA 1', 'Akhir 1', 'KENA 2', 'Silang (akhir 2)', 'KENA 3', 'Terbuka (akhir 3)', 'Skill: buka', 'Skill: KENA X', 'Skill: salto', 'Skill: siap', 'Pounce: melesat', 'Pounce: akhir'))
low = lambda p, d, **k: dict(p, pel=(0, k.pop('fwd', 0), d), **k)
OUT = dict(IDLE, wst=(-3, -6, 0), pel=(0, 0, -.07), lf=TALL['lf'], rf=TALL['rf'], r=((1.45, 1.25, -.95), (0, -22), (0, 0, -1)), l=((-1.45, 1.35, -.3), (0, -4), (0, 0, -1)))   # dari silang pulang ke diam: dibuka ke depan dulu supaya kedua bilah tidak beradu
K2 = dict(K2, wst=(-6, -20, 0)); E2 = dict(E2, wst=(-7, -24, 0)); SIDES = dict(Slash1=(-1, 1), CrosscutVault_v8=(1, 1)); nw.EVERY = 2
CHOP = dict(K4, wst=(-2, 0, 0), r=((1.15, 1.75, .2), (2, 26), (100, -60)), l=((-1.15, 1.75, .8), (-2, 40), (-100, -60))); K4 = dict(K4, r=((.3, 1.95, -.7), (54, 4), (150, -45)), l=((-.15, 1.8, .55), (-58, 12), (-150, -45)))   # menyilang jauh di depan dada, kiri di atas
CLIPS = dict(
    Slash1=dict(keys=[(0, mixed(IDLE, A1, .35)), (.075, A1), (.15, K1), (.21, E1), (GAP, drift(E1, .6)), (.42, drift(E1)), (.75, IDLE)], step=(.44, .7), end='Idle'),
    Slash2=dict(keys=[(0, drift(E1, .6)), (.06, dict(drift(E1), l=((-2.05, -.25, .55), (122, 46), (-30, 0)))), (.15, K2), (.21, E2), (GAP, drift(E2, .6)), (.4, drift(E2)), (.58, OUT), (.85, IDLE)], start=('Slash1', GAP), step=(.5, .8), end='Idle'),
    Slash3=dict(keys=[(0, drift(E2, .6)), (.07, dict(drift(E2), wst=(-12, 0, 0))), (.15, K3), (.21, E3), (GAP, drift(E3, .6)), (.44, drift(E3)), (.8, IDLE)], start=('Slash2', GAP), step=(.46, .74), end='Idle'),
    CrosscutVault_v8=dict(keys=[(0, mixed(IDLE, A4, .12)), (.11, A4), (.15, dict(A4, wst=(10, 0, 0))), (.185, CHOP), (.22, K4), (.265, dict(K4, wst=(-16, 0, 0), r=((.3, 1.95, -.8), (64, 0), (150, -45)), l=((-.1, 1.85, .6), (-74, 8), (-150, -45)))), (.31, dict(mixed(K4, FL, .45), pel=(0, -.05, -.26), wst=(-6, 0, 0), head=(0, 0), lf=TALL['lf'], rf=TALL['rf'])),
        (.38, dict(FL, wst=(4, 0, 0), head=(-4, 0), lf=(-.5, .35, .35, 0, -34), rf=(.5, .1, .3, 0, -40))), (.5, dict(FL, pel=(0, 0, -.05))), (.6, dict(FL, pel=(0, 0, -.05))), (.7, dict(mixed(FL, RD, .5), pel=(0, 0, 0), wst=(-8, -6, 0), head=(-6, 0), lf=(-.55, .6, .25, 4, 0), rf=(.58, -.35, .2, -20, -10))), (.76, low(RD, -.12)), (.82, low(RD, -.27, wst=(-12, -22, 0))), (.94, RD), (1.3, drift(RD, .5)), (1.68, RD), (2.05, IDLE)],
        flip=[(.31, 0), (.38, 38), (.44, 100), (.5, 170), (.6, 275), (.68, 336), (.76, 360)], air=(.31, .76, 2.3), step=(1.72, 2.0), end='Idle', hold=.95),
    Pounce_v8=dict(keys=[(0, RD), (.05, dict(mixed(RD, DS, .3), pel=(0, .1, -.24), lf=TALL['lf'], rf=(.6, -.6, .05, -30, -24))), (.11, dict(DS, r=((1.55, 1.45, .1), (-34, 2), (-124, 0)), l=((-1.55, 1.45, .2), (34, 6), (124, 0)))), (.19, DS), (.28, dict(mixed(DS, DE, .7), lf=(-.58, 1.0, .12, 6, 14), rf=(.6, -1.0, .1, -20, -36))), (.35, low(DE, -.24)), (.5, DE), (.6, drift(DE, .5)), (.8, mixed(drift(DE, .5), IDLE, .6)), (.95, IDLE)], air=(.06, .33, .35), start=('CrosscutVault_v8', .95), step=(.62, .9), end='Idle'))
def curve(ts, V, t):
    from scipy.interpolate import PchipInterpolator
    return PchipInterpolator(ts, np.array([np.atleast_1d(np.array(v, float)) for v in V]), axis=0)(np.clip(t, ts[0], ts[-1]))
def frames(c):   # -> badan tiap bingkai + sasaran kedua tangan
    ks = c['keys']; ts = [a for a, _ in ks]; n = round(ts[-1] * FPS) + 1; t = np.arange(n) / FPS; ahead = np.minimum(t / .1, 1) * np.clip((ts[-1] - t) / .1, 0, 1)
    ch = {k: curve(ts, [p.get(k, D0[k]) for _, p in ks], t + ahead * dict(hip=.03, wst=.018, pel=.02).get(k, 0)) for k in ('pel', 'hip', 'wst', 'head', 'lf', 'rf')}
    if 'step' in c:   # kembali berdiri santai: kaki dilangkahkan bergantian, bukan digeser
        a, b = c['step']; m = (a + b) / 2
        for k, (u, v) in (('lf', (a, m + .02)), ('rf', (m - .02, b))): i0 = np.array(c.get(k + '0', TALL[k]), float); w = np.clip((t - u) / (v - u), 0, 1); s = (w * w * (3 - 2 * w))[:, None]; q = i0 * (1 - s) + np.array(REST[k]) * s; q[:, 2] += .12 * np.sin(np.pi * w); ch[k] = np.where((t >= u - 1e-6)[:, None], q, np.where((t >= a - .12)[:, None], i0, ch[k]))
    F = []
    for i in range(n): p = {k: v[i] for k, v in ch.items()}; W, pel, miss = body(p); F.append(dict(t=float(t[i]), W=W, pelvis=pel, two=0., miss=miss))
    G = {}
    for s, k in (('Right', 'r'), ('Left', 'l')):
        hand = curve(ts, [p[k][0] for _, p in ks], t); d = curve(ts, [p[k][1] for _, p in ks], t); D = np.array([way(*x) for x in d]); T = np.array([f['W']['UpperTorso'][0] for f in F]); tt = np.array([f['W']['UpperTorso'][1] for f in F])
        tip = tt + np.einsum('nij,nj->ni', T, np.array([rb(x) for x in hand])) + D * 3.2; v = np.gradient(tip, axis=0) * FPS; sp = np.linalg.norm(v, axis=1); fast = np.clip((sp / sp.max() - .25) / .35, 0, 1) if sp.max() > 20 else sp * 0
        base = curve(ts, [edge(p[k][2]) for _, p in ks], t); E = []; last = base[0]
        for i in range(n):   # mata bilah menghadap arah ayunannya; dua mata, jadi pilih sisi yang tidak memutar bilah
            e = v[i] / (sp[i] + 1e-6); e = e if e @ last > 0 else -e; q = base[i] / (np.linalg.norm(base[i]) + 1e-9); q = q if q @ last > 0 else -q; x = e * fast[i] + q * (1 - fast[i]) * .5 + last * .25; x -= D[i] * (x @ D[i]); last = x / (np.linalg.norm(x) + 1e-9); E.append(last)
        y = -np.array(E); z = -D; M = np.stack([np.cross(y, z), y, z], -1); w = np.convolve(np.pad(fast, 2, 'edge'), np.ones(5) / 5, 'valid')
        G[k] = np.einsum('nji,njk->nik', T, M), np.array([rb(x) for x in hand]), 1.2 + 1.2 * w, .8 + .5 * w, .2 + 1.4 * w
    return F, G
def local(F, names): return {b: nw.local(F, b) for b in names}
ARMS3 = ('UpperArm', 'LowerArm', 'Hand')
def solve_clip(name, c, done):
    F, G = frames(c); n = len(F); sol = {}; B = local(F, nw.BODY); pins = {'Left': {}, 'Right': {}}
    for side in pins:
        if 'start' in c: s, t = c['start']; q = done[s][side]; i = round(t * FPS); pins[side][0] = q[0][i], q[1][i]
        if c.get('end'): q = done['Idle'][side]; pins[side][n - 1] = q[0][0], q[1][0]
    for side in ('Left', 'Right'):
        oth = {a: nw.local(F, 'Left' + a) for a in ARMS3} if side == 'Right' else None; best = None
        for s in (SIDES[name][side == 'Right'],) if name in SIDES else (1, -1) if 0 not in pins[side] else (0,):
            g = G[side[0].lower()]; g = list(g)
            if s == 0:   # sisi mata bilah mengikuti pose yang dikunci di awal
                U, p = pins[side][0]; V = nw.chain(U[None], p[None], 1 if side == 'Right' else -1)[1][0] @ nw.tilt(TOOL); s = 1 if V[:, 1] @ g[0][0][:, 1] >= 0 else -1
            g[0] = g[0] @ np.diag([s, s, 1.])
            pin = dict(pins[side]); r = nw.track(tuple(g), TOOL, side, B, False, oth, pin, talk=f'{name} {s:+d}', K=28)
            if best is None or r[2] < best[2]: best = r
        sol[side] = best[:2]; nw.apply(F, side, *best[:2], TOOL)
    if 'flip' in c or 'air' in c:
        t = np.arange(n) / FPS; a, b, h = c['air']; u = np.clip((t - a) / (b - a), 0, 1); up = 4 * h * u * (1 - u); fl = curve([0, *[x for x, _ in c['flip']], 9], [0, *[y for _, y in c['flip']], 360], t)[:, 0] if 'flip' in c else t * 0
        for f, y, q in zip(F, up, fl): f['W'], f['pelvis'] = salto(f['W'], np.array(f['pelvis']), q, y)
    print(f'{name}: kaki {max(f.pop("miss") for f in F):.2f}', flush=True); store(TOOL + name, F); return sol
def idle():
    F = []; T = 3.2; n = round(T * FPS) + 1; t = np.arange(n) / FPS; b = lambda lag=0.: np.sin(2 * np.pi * t / T - lag); p = IDLE
    W, pel, _ = body(p); hand = {}
    for side, k in (('Left', 'l'), ('Right', 'r')):
        best = min((arm(W, side, *(p[k][0], p[k][1], p[k][2]), side == 'Right') for _ in (0,)), key=lambda r: r[2]); hand[side] = best[0], best[1]; nw.apply([dict(W=W)], side, best[0], best[1], TOOL)
    for i in range(n):
        q = dict(p, wst=np.array(p['wst']) + [1.3 * b()[i], 0, .4 * b(.6)[i]], pel=np.array(p['pel']) + [0, 0, .018 * b()[i]]); W, pel, _ = body(q); F.append(dict(t=float(t[i]), W=W, pelvis=pel, two=0.))
    out = {}
    for side in hand:
        U = np.repeat(hand[side][0], n, 0); q = np.repeat(hand[side][1], n, 0); q[:, 0] += np.radians(1.2) * (b(.5) - b(.5)[0]); q[:, 3] += np.radians(1.6) * (b(.9) - b(.9)[0]); nw.apply(F, side, U, q, TOOL); out[side] = U @ nw.rot(q[:, :3]), np.c_[q[:, :3] * 0, q[:, 3:]]
    store(TOOL + 'Idle', F, True); I = json.load(open(f'{nw.HERE}/../{TOOL}Idle.json'))
    from clip_io import save
    save(TOOL + 'Air', F, True, tuple(s + a for s in ('Left', 'Right') for a in ARMS3)); return out
#   lengan jalan & sprint: letak telapak (kanan, depan, atas) di belakang -> di depan, arah bilah di belakang -> di depan
STRIDES = dict(Walk=(((1.55, -.35, -1.0), (1.45, 1.0, -.8)), ((-26, -34), (-16, -22))), Sprint=(((1.7, -1.25, -.75), (1.75, -.55, -.95)), ((-158, -4), (-150, -14))))
def stride(kind):
    from gait import gait_of
    from pose_kit import joints
    g = gait_of(kind.lower()); n = round(g.T * FPS) + 1; F = []; t = np.arange(n) / FPS; (h0, h1), (d0, d1) = STRIDES[kind]
    for x in t:
        q = g.at(x); W, _, _ = body(dict(REST)); root = (np.eye(3), np.array([0, HIP_Y, 0])); h = eul(*q['hip']); W = {'LowerTorso': step(root, 'LowerTorso', h, q['pel'])}; W['UpperTorso'] = to = step(W['LowerTorso'], 'UpperTorso', eul(*q['wst'])); W['Head'] = step(to, 'Head', to[0].T @ eul(*q['head'], 0))
        for s, k in (('Right', 1), ('Left', -1)):
            w = W['LowerTorso']
            for m, r in zip(('UpperLeg', 'LowerLeg', 'Foot'), joints(h, *q[s.lower()], q['wide'] * k, 0)): w = step(w, s + m, r); W[s + m] = w
        F.append(dict(t=float(x), W=W, pelvis=q['pel'], two=0.))
    B = local(F, nw.BODY)
    for side, o, k in (('Left', 0., -1), ('Right', .5, 1)):   # kaki kanan di depan = tangan kiri di depan
        c = lambda lag: ((np.cos(2 * np.pi * (t / g.T + o - lag)) + 1) / 2)[:, None]; w = c(.02); hand = np.array(h0) * (1 - w) + np.array(h1) * w; w = c(.07); d = np.array(d0) * (1 - w) + np.array(d1) * w; T = np.array([f['W']['UpperTorso'][0] for f in F]); best = None
        for s in (1, -1):
            M = np.array([blade((a * (1 if k > 0 else -1), b), (0, 0, -1)) @ np.diag([s, s, 1.]) for a, b in d]); G = np.einsum('nji,njk->nik', T, M), np.array([rb(x * [k, 1, 1]) for x in hand]), np.full(n, 1.5), np.full(n, .9), np.full(n, .25)
            r = nw.track(G, TOOL, side, B, False, None, {}, True, f'{kind} {s:+d}', K=40)
            if best is None or r[2] < best[2]: best = r
        U, q = best[:2]; U[-1], q[-1] = U[0], q[0]; nw.apply(F, side, U, q, TOOL)
    store(TOOL + kind, F, True)
def chain_(names, done):
    for n in names: done[n] = solve_clip(n, CLIPS[n], done)
def clips(*want):
    from multiprocessing import Process
    done = {'Idle': idle()}; jobs = [(chain_, (('Slash1', 'Slash2', 'Slash3'), done)), (chain_, (('CrosscutVault_v8', 'Pounce_v8'), done)), (stride, ('Walk',)), (stride, ('Sprint',))]; pick = dict(slash=0, skill=1, walk=2, sprint=3)
    ps = [Process(target=f, args=a) for f, a in ([jobs[pick[w]] for w in want] or jobs)]; [p.start() for p in ps]; [p.join() for p in ps]; sys.exit(any(p.exitcode for p in ps))
NOTE = {'Idle': 'Santai, dua belati menggantung', 'Tarik 1': 'Kanan ditarik, siap menebas', 'KENA 1': 'Kanan menebas ke kiri', 'Akhir 1': 'Kanan selesai, kiri sudah siap', 'KENA 2': 'Kiri menyusul ke kanan', 'Silang (akhir 2)': 'Dua lengan menyilang', 'KENA 3': 'Dua bilah membuka ke luar', 'Terbuka (akhir 3)': 'Penutup: terbuka lebar', 'Skill: buka': 'Dua belati diangkat', 'Skill: KENA X': 'Tebasan silang X', 'Skill: salto': 'Salto mundur, lutut ditarik', 'Skill: siap': 'Mendarat berdiri, siap menerjang', 'Pounce: melesat': 'Menerjang, bilah menyapu', 'Pounce: akhir': 'Berdiri tegak lewat musuh'}
def card(out, tmp):   # lembar untuk user: tiap pose dari belakang (kamera pemain), samping, depan; render Blender, badan avatar
    import subprocess; from rigs import retarget; from pose_views import BLENDER, turn; from PIL import Image, ImageDraw, ImageFont
    d = retarget(json.load(open(f'{nw.HERE}/../DualDaggerPoses_v2.json'))); V = (0, -90, 180); px = 330; ch = round(px * 8.6 / 8.2); jobs = [range(0, 7), range(7, 14)]; pr = []
    for j, ids in enumerate(jobs):
        rows = []
        for i in ids:
            F = []
            for k in range(6):   # kolom ganjil dikosongkan supaya bilah tidak masuk ke gambar sebelahnya
                M, _ = turn(V[k // 2]); lift = 0 if k % 2 == 0 else 9999; F.append(dict(d['frames'][i], t=float(k), W={n: np.c_[M @ np.array(m)[:, :3], M @ np.array(m)[:, 3] + [0, lift, 0]].tolist() for n, m in d['frames'][i]['W'].items()}))
            json.dump(dict(d, frames=F), open(f'{tmp}/p{i}.json', 'w')); rows.append(f'p{i}:0,1,2,3,4,5')
        r = subprocess.run([BLENDER, '--background', '--python-exit-code', '1', '--python', f'{nw.HERE}/pose_sheet.py', '--', f'{tmp}/s{j}.png', TOOL, '0', *rows], env=dict(os.environ, CLIPDIR=tmp, PX=str(px), LABEL='0'), capture_output=True, text=True); r.returncode and sys.exit(r.stderr[-900:])
    font = lambda s, b: ImageFont.truetype('C:/Windows/Fonts/' + ('segoeuib' if b else 'segoeui') + '.ttf', s); w = 440; W = 3 * w; H = ch + 62; S = Image.new('RGB', (2 * W + 20, 7 * (H + 14)), (244, 245, 246)); D = ImageDraw.Draw(S)
    for i, (n, _) in enumerate(POSES):
        im = Image.open(f'{tmp}/s{i // 7}.png').convert('RGB'); c = Image.new('RGB', (W, ch), im.getpixel((2, 2))); y = i % 7
        for k in range(3): x = 2 * k * im.width / 6 + im.width / 12; b = im.crop((round(max(x - w / 2, 0)), y * im.height // 7, round(x + w / 2), (y + 1) * im.height // 7)); c.paste(b, (k * w + (w - b.width), 0))
        X, Y = (i // 7) * (W + 20), y * (H + 14); S.paste(c.resize((W, ch)), (X, Y + 62)); D.text((X + 14, Y + 4), n, font=font(26, 1), fill=(30, 34, 40)); D.text((X + 14, Y + 34), NOTE[n], font=font(19, 0), fill=(80, 86, 94))
    S.resize((S.width * 3 // 4, S.height * 3 // 4), Image.LANCZOS).save(out)
def bahu(*names):   # bahu ikut naik? pangkal lengan > 0,06 stud atau ujung atas lengan > 0,45 stud di atas dada = GAGAL
    for c in names or ('Idle', 'Walk', 'Sprint', *CLIPS):
        c = c.replace(TOOL, ''); F = nw.load(f'{nw.HERE}/../{TOOL}{c}.json')['frames']; o = []
        for s in ('Right', 'Left'):
            A, a = nw.local(F, s + 'UpperArm'); up = (a + nw.mv(A, J[s + 'UpperArm'][2]) - J[s + 'UpperArm'][1])[:, 1]; top = a[:, 1] + (np.abs(A[:, 1]) * np.array(nw.SIZE[s + 'UpperArm']) / 2).sum(1) - nw.SIZE['UpperTorso'][1] / 2; o.append((up.max(), top.max()))
        print(('GAGAL' if max(u for u, _ in o) > .06 or max(t for _, t in o) > .45 else 'LULUS') + f' bahu {c:17}', ' '.join(f'naik {u:+.2f} puncak {t:.2f}' for u, t in o))
def clash(clip):   # yang tidak diperiksa pose_check: kedua bilah & kedua lengan saling menembus (stud), di boneka & avatar
    from rigs import retarget; from pose_check import points
    P = points(TOOL); d0 = json.load(open(f'{nw.HERE}/../{clip}.json')); g = np.linspace(-1, 1, 5); X = np.array([(a, b, c) for a in g for b in g for c in g])
    for lab, d in (('boneka', d0), ('avatar', retarget(d0))):
        S = d['size']; worst = {}
        for f in d['frames']:
            W = {n: (np.array(m)[:, :3], np.array(m)[:, 3]) for n, m in f['W'].items()}; put = lambda k, v: worst.__setitem__(k, max(worst.get(k, (0, 0)), (round(float(v), 2), f['t'])))
            for a, b in (('Weapon', 'Left'), ('WeaponLeft', 'Right')):
                Q = P @ W[a][0].T + W[a][1]
                for n in ('UpperArm', 'LowerArm', 'Hand'): put('bilah>lengan', nw.sink(Q, W[b + n], S[b + n]))
            for n in ('UpperArm', 'LowerArm', 'Hand'):
                Q = X * np.array(S['Right' + n]) / 2 @ W['Right' + n][0].T + W['Right' + n][1]
                for m in ('UpperArm', 'LowerArm', 'Hand'): put('lengan>lengan', nw.sink(Q, W['Left' + m], S['Left' + m]))
            A, a = W['Weapon']; q = (P @ W['WeaponLeft'][0].T + W['WeaponLeft'][1] - a) @ A; near = (np.abs(q[:, 0]) < .06) & (np.abs(q[:, 1]) < .12) & (q[:, 2] < -.6) & (q[:, 2] > -3.3); put('bilah>bilah', near.any())
        print(f'{clip} {lab}:', worst)
def timing():   # waktu di Config harus cocok dengan klipnya
    import re
    T = open(f'{nw.HERE}/../../../src/shared/Config/Moves/DualDagger.luau', encoding='utf8').read(); ok = True
    for n in ('Slash1', 'Slash2', 'Slash3', 'CrosscutVault', 'Pounce'):
        d = json.load(open(f'{nw.HERE}/../{TOOL}{n}{"" if n[0] == "S" else "_v8"}.json')); F = d['frames']; m = re.search(n + r' = slash\("[^"]*", ([\d.]+)', T) or re.search(r'\t\t' + n + r' = \{\n\t\t\tAnimation.*?Length = ([\d.]+)', T, re.S)
        hit = re.search(r'From = ([\d.]+),\s*To = ([\d.]+),\s*Shape', T[T.index('local function slash') if n[0] == 'S' else T.index('\t\t' + n + ' = {\n\t\t\tAnimation'):]); a, b = map(float, hit.groups()); best = {}
        for w in ('Weapon', 'WeaponLeft'): M = np.array([f['W'][w] for f in F]); C = np.array([f['W']['UpperTorso'] for f in F])[:, :, 3]; v = np.linalg.norm(np.gradient(M[:, :, :3] @ [0, 0, -3.2] + M[:, :, 3] - C, axis=0), axis=1) * FPS; best[w] = (F[int(v[:24].argmax())]['t'], round(float(v[:24].max())))
        good = abs(F[-1]['t'] - float(m[1])) < .01; ok &= good; print(f"{n:14} panjang klip {F[-1]['t']:.2f} Config {m[1]} {'cocok' if good else 'BEDA'} | kena {a}-{b} | puncak ayunan kanan {best['Weapon']} kiri {best['WeaponLeft']}")
    for a, t, b in (('Slash1', GAP, 'Slash2'), ('Slash2', GAP, 'Slash3'), ('CrosscutVault_v8', .95, 'Pounce_v8')):
        A, B = (json.load(open(f'{nw.HERE}/../{TOOL}{x}.json'))['frames'] for x in (a, b)); P, Q = A[round(t * FPS)]['W'], B[0]['W']; w = max(P, key=lambda k: np.abs(np.array(P[k]) - np.array(Q[k])).max()); e = np.abs(np.array(P[w]) - np.array(Q[w])).max(); ok &= bool(e < .15); print(f'sambungan {a} -> {b}: selisih terbesar {e:.3f} ({w})')
    print('WAKTU', 'cocok' if ok else 'SALAH')
#   Film: gerak berurutan seperti di game (tanpa perpindahan badan), model asli, badan avatar.
REEL = [('Idle', 0, .4), ('Slash1', 0, GAP), ('Slash2', 0, GAP), ('Slash3', 0, GAP), ('Slash1', 0, GAP), ('Slash2', 0, GAP), ('Slash3', 0, .8), ('CrosscutVault_v8', 0, .95), ('Pounce_v8', 0, .95), ('Walk', 0, 1.2), ('Sprint', 0, .92)]; FADE = .07
def film(out, tmp, yaw='35', every=2):
    import subprocess; from rigs import retarget; from pose_views import BLENDER; from clip_io import HOLDER, LOOSE, detach; from scipy.spatial.transform import Rotation as R, Slerp; from PIL import Image, ImageDraw, ImageFont
    I = (np.eye(3), np.zeros(3)); seq = []; names = []; last = None
    def loc(f): W = {n: (np.array(m)[:, :3], np.array(m)[:, 3]) for n, m in f['W'].items() if n in J}; return {n: W.get(J[n][0], I)[0].T @ W[n][0] for n in W}, {n: detach(W, n) for n in LOOSE}, np.array(f['pelvis'])
    for n, a, b in REEL:
        F = json.load(open(f'{nw.HERE}/../{TOOL}{n}.json'))['frames']; k = len(F) - 1; base = last
        for i in range(round((b - a) * FPS)):
            T, D, p = loc(F[(round(a * FPS) + i) % k]); w = min(1, i / FPS / FADE) if base else 1
            if w < 1: T = {m: Slerp([0, 1], R.from_matrix([base[0][m], T[m]]))(w).as_matrix() for m in T}; D = {m: base[1][m] * (1 - w) + D[m] * w for m in D}; p = base[2] * (1 - w) + p * w
            W = {'HumanoidRootPart': (np.eye(3), np.array([0, HIP_Y, 0]))}
            for m in J: W[m] = step(W[J[m][0]], m, T[m], p if m == 'LowerTorso' else D.get(m, np.zeros(3)))
            W.pop('HumanoidRootPart'); f = dict(W=W); nw.ghost([f], TOOL); cur = T, D, p; seq.append(dict(t=0., two=0., pelvis=[float(x) for x in p], W={m: np.c_[r, c].tolist() for m, (r, c) in f['W'].items()})); names.append(n.split('_')[0])
        last = cur
    d = json.load(open(f'{nw.HERE}/../{TOOL}Idle.json')); d['frames'] = seq[::every]; names = names[::every]; d = retarget(d); G = d['frames']; cols = 4; per = 28; img = []; away = {n: (np.array(m) + [[0, 0, 0, 0], [0, 0, 0, 9999], [0, 0, 0, 0]]).tolist() for n, m in G[0]['W'].items()}
    for j in range(0, len(G), per):
        rows = []
        for r in range(j, min(j + per, len(G)), cols): json.dump(dict(d, frames=[dict(f or G[0], t=float(k), W=f['W'] if f else away) for k, f in enumerate([None, *[x for g in G[r:r + cols] for x in (g, None)]])]), open(f'{tmp}/f{r}.json', 'w')); rows.append(f'f{r}:' + ','.join(map(str, range(2 * cols + 1))))   # kolom selang-seling kosong supaya bilah tidak masuk ke gambar sebelahnya
        x = subprocess.run([BLENDER, '--background', '--python-exit-code', '1', '--python', f'{nw.HERE}/pose_sheet.py', '--', f'{tmp}/film.png', TOOL, yaw, *rows], env=dict(os.environ, CLIPDIR=tmp, PX='330', LABEL='0'), capture_output=True, text=True); x.returncode and sys.exit(x.stderr[-900:])
        im = Image.open(f'{tmp}/film.png').convert('RGB'); cw, ch = im.width / (2 * cols + 1), im.height / len(rows); m = (len(rows) - 1) / 2; top = lambda r: round((m + (r - m) * np.cos(.15)) * ch); img += [im.crop((round((2 * c + .5) * cw), top(r), round((2 * c + 2.5) * cw), top(r) + round(ch))) for r in range(len(rows)) for c in range(cols)]
    img = img[:len(G)]; font = ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf', 17)
    for i, n in zip(img, names): ImageDraw.Draw(i).text((8, 6), n, font=font, fill=(30, 34, 40))
    size = img[0].size; img = [i.resize(size) for i in img]
    for k, i in enumerate(img): i.crop((0, 0, i.width // 2 * 2, i.height // 2 * 2)).save(f'{tmp}/v{k:04}.png')
    for path, rate in ((out + '.mp4', FPS / every), (out + '_slow.mp4', FPS / every / 4)): subprocess.run([os.environ.get('FFMPEG', os.environ['LOCALAPPDATA'] + '/hermes/tools/ffmpeg-9.0.1-win32-x64/bin/ffmpeg.exe'), '-y', '-loglevel', 'error', '-framerate', str(rate), '-i', f'{tmp}/v%04d.png', '-frames:v', str(len(img) if rate > 20 else len(img) * 4), '-r', '30', '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', path], check=True)
    s = img[::2]; c = 12; sheet = Image.new('RGB', (c * 170, -(-len(s) // c) * 90)); [sheet.paste(i.resize((170, 90)), (k % c * 170, k // c * 90)) for k, i in enumerate(s)]; sheet.save(f'{tmp}/film.jpg'); print(len(img), 'gambar')
nw.prepare(TOOL)
if __name__ == '__main__':
    {'poses': poses, 'sketch': sketch, 'clash': clash, 'bahu': bahu, 'card': card, 'clips': clips, 'timing': timing, 'film': film}[sys.argv[1]](*sys.argv[2:])
