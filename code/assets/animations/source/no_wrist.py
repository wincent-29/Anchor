# TANPA PERGELANGAN (keputusan user 2026-12-29: "kita tidak memakai atau menganimasikan wrist ketika melakukan sesuatu").
# Tangan selalu lurus dengan lengan bawah di SETIAP bingkai; ayunan datang dari torso, bahu, dan siku. Torso boleh bergerak bebas.
# Langkah TERAKHIR sebelum klip diunggah, sesudah stage/build.py & tool_clips.py:
#   python no_wrist.py <folder klip asal> <Tool|Klip> ...    membaca <asal>/<Klip>.json, menulis ../<Klip>.json & .rbxmx (termasuk Air, Aim)
# Folder asal wajib terpisah: klip yang sudah lewat sini tidak boleh diproses dua kali (gerak torso akan berlipat).
# Senjata satu tangan: kaku di tangan dengan satu kemiringan tetap (TILT = Grip di Config). Lengan & torso dicari supaya bilah melewati jalur rancangannya.
# Senjata dua tangan: senjata bersendi sendiri (FreeWeapon), kedua tangan hanya menyusul titiknya di gagang (soft_hands.py).
import json, os, re, sys
for k in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ.setdefault(k, '2')
import numpy as np
import scipy.sparse as sp, scipy.sparse.linalg as spl
from scipy.spatial.transform import Rotation as R
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from clip_io import put, save
from pose_check import points
from r15 import J, SIZE
from weapons import GRIP, GUARD, PAIRED, TILT, tool_of
ONE = ('Cutlass', 'Flintlock', 'DualDagger')
SWAY = {'Cutlass': 1.7, 'BoardingAxe': 1.7}   # gerak torso rancangan "tenang" (sebelum batas torso dihapus) diperbesar: serangan
# Ayunan lebar (user 2026-12-29): sesudah SWAY, torso berputar lagi MEMBAWA kapak & lengan, jadi busurnya melebar tanpa lengan menjangkau lebih jauh.
# Pengali (awal klip, sesudah 0,17 dtk); awal pukulan 3 = akhir pukulan 2. Di bawah 1 = hantaman lebih dangkal (kapak panjang jangan terbenam di tanah).
WIDE = {'BoardingAxeSwing1': (1.55, 1.55), 'BoardingAxeSwing2': (1.55, 1.55), 'BoardingAxeSwing3': (1.55, 1.), 'BoardingAxeCleaveDown': (.84, .84)}
STRIDE = 1.8                                  # sama, untuk jalan & sprint yang ayunan dadanya dulu dipotong separuh
AIM_AT = 1.2   # = grip_tracks.py
PALM = np.array([0, -.158, 0.]); TAU = 2 * np.pi
rot = lambda v: R.from_rotvec(np.reshape(v, (-1, 3))).as_matrix().reshape(*np.shape(v)[:-1], 3, 3)
mv = lambda M, v: np.einsum('...ij,...j->...i', M, v)
tr = lambda M: np.swapaxes(M, -1, -2)
def tilt(tool): return R.from_euler('x', -TILT.get(tool, 0), degrees=True).as_matrix()
def load(p):
    d = json.load(open(p)); d['frames'] = [dict(f, W={n: (np.array([r[:3] for r in m], float), np.array([r[3] for r in m], float)) if len(m) == 3 else tuple(np.array(x, float) for x in m) for n, m in f['W'].items()}) for f in d['frames']]; return d
def weapon(W): return W.get('Weapon', W['RightHand'])
def bodies(F, n): return np.array([f['W'][n][0] for f in F]), np.array([f['W'][n][1] for f in F])

def torso(F, gain, home, carry=False):   # pinggang diputar lebih besar; pinggul, kaki, dan arah kepala tetap. home = putaran pinggang pose diam
    a, b = gain if isinstance(gain, tuple) else (gain, gain)
    for f in F:
        W = f['W']; L, U, H = W['LowerTorso'], W['UpperTorso'], W['Head']; T = L[0].T @ U[0]; d = R.from_matrix(home.T @ T).as_rotvec() * (a + (b - a) * min(1, f['t'] / .17)); U0 = W['UpperTorso']; move(W, home @ R.from_rotvec(d).as_matrix())
        if carry: U1 = W['UpperTorso']; V = W['Weapon']; q = U1[0] @ U0[0].T; W['Weapon'] = q @ V[0], q @ (V[1] - U0[1]) + U1[1]
def move(W, T):   # T = putaran pinggang baru. Lengan bebas ikut dada
    L, U, H = W['LowerTorso'], W['UpperTorso'], W['Head']; _, a, b = J['UpperTorso']; r = L[0] @ T; c = L[1] + L[0] @ a - r @ b
    for n in W:
        if any(k in n for k in ('Arm', 'Hand')): W[n] = r @ U[0].T @ W[n][0], r @ (U[0].T @ (W[n][1] - U[1])) + c
    _, a, b = J['Head']; W['UpperTorso'] = r, c; W['Head'] = H[0], c + r @ a - H[0] @ b

def straight(W, side):   # tangan lurus dengan lengan bawah, lengan tidak bergerak
    L = W[side + 'LowerArm']; _, a, b = J[side + 'Hand']; W[side + 'Hand'] = L[0], L[1] + L[0] @ (a - b)

_u = np.linspace(-1, 1, 3); BOX = np.array([(a, b, c) for a in _u for b in _u for c in _u if (a, b, c) != (0, 0, 0)])
def sink(P, box, size):   # titik (…,k,3) -> kedalaman di kotak (stud)
    q = np.abs(np.einsum('...ki,...ij->...kj', P - box[1][..., None, :], box[0])); return np.maximum((np.array(size) / 2 - q).min(-1), 0).max(-1)
# ---- satu lengan memegang kaku. Angka per bingkai: 0-2 bahu (putar kecil), 3 siku, 4 puntir lengan bawah, 5-7 geseran bahu
def chain(U0, p, x):   # semua di ruang dada
    s = 'Right' if x > 0 else 'Left'; U = U0 @ rot(p[..., :3]); z = np.zeros(p.shape[:-1])
    L = U @ rot(np.stack([p[..., 3], z, z], -1)) @ rot(np.stack([z, p[..., 4], z], -1)); S = J[s + 'UpperArm'][1] + p[..., 5:8]
    cU = S - mv(U, J[s + 'UpperArm'][2]); e = cU + mv(U, J[s + 'LowerArm'][1]); cL = e - mv(L, J[s + 'LowerArm'][2]); cH = cL + mv(L, J[s + 'Hand'][1] - J[s + 'Hand'][2]); return U, L, cU, cL, cH, e
MOST = .45
def terms(U0, p, x, goal, B, P, G, tool, calm, other=None):   # -> (…, m) sisa. goal = (arah, telapak, bobot arah, bobot letak, bobot mata bilah)
    s = 'Right' if x > 0 else 'Left'; U, L, cU, cL, cH, e = chain(U0, p, x); V = L @ G; g = cH + mv(L, PALM); r = []; Rw, gw, wd, wp, we = goal
    add = lambda v, w: r.append((v * np.reshape(w, np.shape(w) + (1,) * (v.ndim - np.ndim(w))) if np.ndim(w) else v * w).reshape(*p.shape[:-1], -1))
    k = (None,) * (p.ndim - 2); at = lambda a: a[(slice(None), *k)] if k else a
    add(V[..., :, 2] - at(Rw)[..., :, 2], at(wd)); add(g - at(gw), at(wp)); add(V[..., :, 1] - at(Rw)[..., :, 1], at(we))
    low = mv(L[..., None, :, :], BOX * np.array(SIZE[s + 'LowerArm']) / 2 * .92) + cL[..., None, :]; hd = mv(L[..., None, :, :], BOX * np.array(SIZE[s + 'Hand']) / 2 * .92) + cH[..., None, :]; up = mv(U[..., None, :, :], BOX * np.array(SIZE[s + 'UpperArm']) / 2 * .92) + cU[..., None, :]
    gun = mv(V[..., None, :, :], P - PALM) + g[..., None, :]; D = []
    for n in B:
        b = tuple(at(v) for v in B[n]); D += [4 * np.maximum(sink(gun, b, SIZE[n]) - .02, 0), 4 * np.maximum(np.maximum(sink(low, b, SIZE[n]), sink(hd, b, SIZE[n])) - .06, 0)]
        if n in ('UpperTorso', 'Head'): D.append(3 * np.maximum(sink(up, b, SIZE[n]) - (.2 if n == 'UpperTorso' else .04), 0))
    D.append(3 * np.maximum(sink(gun, (U, cU), SIZE[s + 'UpperArm']) - .04, 0)); D.append(4 * np.maximum(sink(gun[..., P[:, 2] < -.9, :], (L, cL), SIZE[s + 'LowerArm']) - .04, 0))
    if other:
        for n in ('LowerArm', 'UpperArm', 'Hand'): D.append(3 * np.maximum(np.maximum(sink(low, tuple(at(v) for v in other[n]), SIZE['Left' + n]), sink(gun, tuple(at(v) for v in other[n]), SIZE['Left' + n])) - .06, 0))
    q, t = p[..., 3], p[..., 4]; o = np.linalg.norm(p[..., 5:8] + 1e-9, axis=-1)
    D += [6 * np.maximum(.05 - q, 0), 6 * np.maximum(q - 2.25, 0), .22 * t, 3 * np.maximum(np.abs(t) - 1.2, 0), 14 * np.maximum(o - MOST, 0), (.9 if calm else .35) * o, (.55 if calm else .12) * (1 - U[..., 1, 1]), 2 * np.maximum(.55 - e[..., 0] * x, 0), 1.2 * np.maximum(-U[..., 1, 1], 0)]
    r.append(np.stack(D, -1)); return np.concatenate(r, -1)
STEP = 1e-4; EVERY = 4
def wrap(U0, p): U = U0 @ rot(p[..., :3]); q = p.copy(); q[..., :3] = 0; return U, q
def starts(goal, G, x, K, rng, B, P, tool, calm, other):   # K awal acak per bingkai, tiap bingkai diselesaikan sendiri
    n = len(goal[0]); U = R.random(n * K, random_state=int(rng.integers(1 << 30))).as_matrix().reshape(n, K, 3, 3); p = np.zeros((n, K, 8)); p[..., 3] = rng.uniform(.1, 2, (n, K)); p[..., 4] = rng.uniform(-.8, .8, (n, K)); lam = np.full((n, K), .5)
    f = lambda U, p: terms(U, p, x, goal, B, P, G, tool, calm, other)
    r = f(U, p); c = (r * r).sum(-1)
    for _ in range(16):
        Jc = np.stack([(f(U, p + np.eye(8)[i] * STEP) - r) / STEP for i in range(8)], -1); A = np.einsum('...mi,...mj->...ij', Jc, Jc); b = np.einsum('...mi,...m->...i', Jc, r)
        d = -np.linalg.solve(A + (lam[..., None, None] + 1e-3) * np.eye(8), b[..., None])[..., 0]; m = np.linalg.norm(d, axis=-1, keepdims=True); d *= np.minimum(1, .7 / (m + 1e-9)); U2, p2 = wrap(U, p + d); r2 = f(U2, p2); c2 = (r2 * r2).sum(-1); ok = c2 < c
        U = np.where(ok[..., None, None], U2, U); p = np.where(ok[..., None], p2, p); r = np.where(ok[..., None], r2, r); c = np.where(ok, c2, c); lam = np.where(ok, lam * .4, lam * 4).clip(1e-6, 1e4)
    return U, p, c
def shape(U0, p, x):   # yang harus halus dari bingkai ke bingkai
    U, L, *_, e = chain(U0, p, x); return np.concatenate([e, U[..., :, 0] * .6, L[..., :, 1] * .8, L[..., :, 0] * .5, p[..., 5:8]], -1)
def track(goal, tool, side, B, calm, other=None, pins={}, loop=False, talk='', K=24):   # -> (U0, p) seluruh klip
    x = 1 if side == 'Right' else -1; G = tilt(tool); P = POINTS[tool]; rng = np.random.default_rng(3); n = len(goal[0]); full = goal, B, other, n; at = sorted({*range(0, n, EVERY), n - 1, *pins}); pick = lambda t: tuple(v[at] for v in t); goal, B, other = pick(goal), {k: pick(v) for k, v in B.items()}, other and {k: pick(v) for k, v in other.items()}; pins = {at.index(i): v for i, v in pins.items()}; n = len(at)
    f = lambda U, p: terms(U, p, x, goal, B, P, G, tool, calm, other)
    U, p, c = starts(goal, G, x, K, rng, B, P, tool, calm, other)
    for i, (u, q) in pins.items(): U[i, :], p[i, :] = u, q; c[i] = 0   # bingkai kunci tiap EVERY; sisanya disisipkan, lalu semuanya dihaluskan bersama
    Y = shape(U, p, x); D = c[0]; back = []
    for i in range(1, n): t = ((Y[i - 1][:, None] - Y[i][None]) ** 2).sum(-1) * 14; m = D[:, None] + t; b = m.argmin(0); back.append(b); D = m[b, np.arange(K)] + c[i]
    k = [int(D.argmin())]
    for b in back[::-1]: k.append(int(b[k[-1]]))
    k = k[::-1]; U, p = U[np.arange(n), k], p[np.arange(n), k]
    if n == 1: r = f(U, p); return U, p, float((r * r).sum())
    from scipy.spatial.transform import Slerp
    goal, B, other, n = full; pins = {at[i]: v for i, v in pins.items()}; U = Slerp(at, R.from_matrix(U))(np.arange(n)).as_matrix(); p = np.stack([np.interp(np.arange(n), at, p[:, i]) for i in range(8)], 1)
    # Gauss-Newton serentak: kehalusan = percepatan bentuk lengan
    rows = [(i, i - 1, i + 1) for i in range(1, n - 1)] + ([(0, n - 2, 1)] if loop else []); S = sp.lil_matrix((len(rows), n))
    for a, (i, h, j) in enumerate(rows): S[a, i], S[a, h], S[a, j] = -2, 1, 1
    S = S.tocsr(); my = shape(U, p, x).shape[-1]; v = np.convolve(np.pad(goal[2] / goal[2].max(), 2, 'edge'), np.ones(5) / 5, 'valid'); W2 = [6 - 4.9 * np.clip(v[i] * 2 - 1, 0, 1) for i, *_ in rows]; SS = sp.kron(sp.diags(W2) @ S, sp.eye(my)).tocsr(); pw = np.zeros(n)   # saat menebas hampir bebas supaya hentakannya tidak tumpul
    for i in pins: pw[i] = 60
    ref = shape(U, p, x); lam = .05; cost = lambda U, p: (f(U, p) ** 2).sum() + ((SS @ shape(U, p, x).ravel()) ** 2).sum() + ((pw[:, None] * (shape(U, p, x) - ref)) ** 2).sum(); c = cost(U, p)
    for it in range(40):
        r, y = f(U, p), shape(U, p, x); Jr = np.stack([(f(U, p + np.eye(8)[i] * STEP) - r) / STEP for i in range(8)], -1); Jy = np.stack([(shape(U, p + np.eye(8)[i] * STEP, x) - y) / STEP for i in range(8)], -1)
        bl = lambda M: sp.block_diag(list(M), 'csr'); Y_ = bl(Jy); A = bl(np.einsum('nmi,nmj->nij', Jr, Jr) + np.einsum('n,nmi,nmj->nij', pw ** 2, Jy, Jy)); E = SS @ Y_; b = np.einsum('nmi,nm->ni', Jr, r).ravel() + np.einsum('n,nmi,nm->ni', pw ** 2, Jy, y - ref).ravel() + E.T @ (SS @ y.ravel()); A = A + E.T @ E
        for _ in range(8):
            d = -spl.spsolve((A + lam * sp.eye(n * 8)).tocsc(), b).reshape(n, 8); d *= np.minimum(1, .5 / (np.linalg.norm(d, axis=1, keepdims=True) + 1e-9)); U2, p2 = wrap(U, p + d); c2 = cost(U2, p2)
            if c2 < c: break
            lam *= 5
        else: break
        done = c - c2 < 1e-3 * c; U, p, c = U2, p2, c2; lam *= .3
        if done: break
    if talk: V = chain(U, p, x)[1] @ G; a = np.degrees(np.arccos(np.clip((V[:, :, 2] * goal[0][:, :, 2]).sum(-1), -1, 1))); g = chain(U, p, x)[4] + mv(chain(U, p, x)[1], PALM); q = np.linalg.norm(g - goal[1], axis=1); w = goal[2] > .8 * goal[2].max(); print(f'{talk:28} {side:5} arah {a[w].mean():3.0f}/{a[w].max():3.0f}  telapak {q[w].mean():.2f}/{q[w].max():.2f}  bahu {np.linalg.norm(p[:, 5:8], axis=1).max():.2f}  siku {np.degrees(p[:, 3].min()):.0f}-{np.degrees(p[:, 3].max()):.0f}  puntir {np.degrees(np.abs(p[:, 4]).max()):.0f}', flush=True)
    return U, p, c
POINTS = {}
def prepare(tool): Q = points(tool) - np.array(GRIP[tool]) + PALM if False else points(tool); i = [int(Q[:, 2].argmin())]; d = np.linalg.norm(Q - Q[i[0]], axis=1); [(i.append(int(d.argmax())), d.__setitem__(slice(None), np.minimum(d, np.linalg.norm(Q - Q[i[-1]], axis=1)))) for _ in range(40)]; POINTS[tool] = Q[i]
def local(F, n): U, u = bodies(F, 'UpperTorso'); A, a = bodies(F, n); return tr(U) @ A, mv(tr(U), a - u)
def goals(F, side, tool, calm):   # sasaran bilah di ruang dada; bobot naik saat bilah cepat / senjata membidik
    A, a = local(F, side + 'Hand'); g = a + mv(A, PALM); n = len(F)
    Ww = np.array([f['W'][side + 'Hand'][0] for f in F]); wv = np.array([f['W'][side + 'Hand'][1] for f in F]); reach = POINTS[tool][:, 2].min() * .8; tip = wv + Ww @ [0, 0, reach]; w = np.full(n, 1.)
    if not calm and n > 3:
        v = np.linalg.norm(np.gradient(tip, axis=0), axis=1) * 60; fast = np.clip((v / max(v.max(), 1) - .3) / .3, 0, 1); k = np.ones(5) / 5; fast = np.convolve(np.pad(fast, 2, 'edge'), k, 'valid'); w = .7 + .8 * fast
    aim = (-Ww[:, 2, 2] < -.96) if tool == 'Flintlock' else np.zeros(n, bool); w = np.where(aim, 2.2, w); return A, g, w * 1.5, w * .8, np.where(aim, .5, .25 + 2 * np.clip((w - 1) / .4, 0, 1) if tool != 'Flintlock' else .12)
BODY = ('UpperTorso', 'LowerTorso', 'Head', 'RightUpperLeg', 'LeftUpperLeg', 'RightLowerLeg', 'LeftLowerLeg')
def apply(F, side, U, p, tool):
    x = 1 if side == 'Right' else -1; Uu, L, cU, cL, cH, _ = chain(U, p, x); G = tilt(tool)
    for i, f in enumerate(F):
        T, t = f['W']['UpperTorso']; put = lambda n, r, c: f['W'].__setitem__(n, (T @ r, T @ c + t)); put(side + 'UpperArm', Uu[i], cU[i]); put(side + 'LowerArm', L[i], cL[i]); put(side + 'Hand', L[i], cH[i])
def ghost(F, tool):   # letak tangan khayal yang memegang model tanpa kemiringan: dibaca semua alat pemeriksa
    G = tilt(tool)
    for f in F:
        for s, n in (('Right', 'Weapon'), *((('Left', 'WeaponLeft'),) if tool in PAIRED else ())): H, h = f['W'][s + 'Hand']; f['W'][n] = H @ G, h + H @ (PALM - G @ PALM)

def header(p):   # sifat klip dibaca dari .rbxmx lama supaya tidak berubah
    s = open(p).read(); one = s.split('class="Keyframe"')[1]; on = [a for a, b in re.findall(r'<string name="Name">(\w+)</string><CoordinateFrame.*?<float name="Weight">(\d)', one) if b == '1']
    return re.search(r'name="Loop">(\w+)', s)[1] == 'true', int(re.search(r'name="Priority">(\d)', s)[1]), on
def write(name, d, src, F=None, file=None, only=None):
    F = F or d['frames']; I = (np.eye(3), np.zeros(3)); loop, prio, on = header(f'{src}/{file or name}.rbxmx'); G = []
    for f in F: W = f['W']; G.append(dict(t=f['t'], two=f.get('two', 0.), pelvis=f['pelvis'], W=W, T={n: W.get(J[n][0], I)[0].T @ W[n][0] for n in W if n in J}))
    part = None if len(on) >= 15 else tuple(on) + (('Handle',) if 'RightHand' in on else ()); tool = tool_of(name)
    save(file or name, G, loop, part, prio, d.get('size'), d.get('soft'))
    path = f'{HERE}/../{name}.json'
    if file and part is None: os.replace(f'{HERE}/../{file}.json', path)
    if part is None or name.endswith('AimWalk'):
        if part is not None: save(name, G, loop, None, prio, d.get('size'), d.get('soft')); save(name, G, loop, part, prio, d.get('size'), d.get('soft'))
        n = json.load(open(path)); n.update({k: v for k, v in d.items() if k not in n}); n['locked'] = True; put(path, json.dumps(n))
LIVE = {t: v for t, v in dict(
    Cutlass=('Idle', 'Walk', 'Sprint', 'Slash1', 'Slash2', 'Slash3', 'Lunge'), Flintlock=('Idle', 'Aim', 'AimWalk', 'Walk', 'Sprint', 'Shoot_v1', 'RicochetShot_v1'), DualDagger=('Idle', 'Walk', 'Sprint', 'SlashR_v7', 'SlashL_v7', 'CrosscutVault_v7', 'Pounce_v7'),
    BoardingAxe=('Idle', 'Walk', 'Sprint', 'Swing1', 'Swing2', 'Swing3', 'CleaveDown'), BoardingPike=('Idle', 'Walk', 'Sprint', 'Thrust1', 'Sweep', 'Thrust2', 'Charge'), CaptainsGreatsword=('Idle', 'Walk', 'Sprint', 'Slash_v8', 'Slash2_v8', 'Slash3_v9', 'Leap_v9', 'Sweep_v9'),
    Blunderbuss=('Idle', 'Walk', 'Sprint', 'Shoot_v6', 'PowderKick_v6'), Bare=('Walk', 'Sprint')).items()}
def same(F, G, side='RightHand'):   # bingkai G yang senjatanya persis di tempat yang sama terhadap dada -> (selisih, nomor)
    a, b = local(F, side); c, e = local(G, side); m = np.linalg.norm(c - a[0], axis=(1, 2)) + np.linalg.norm(e - b[0], axis=1); i = int(m.argmin()); return float(m[i]), i
def one_hand(tool, src, want):
    prepare(tool); sides = ('Right', 'Left') if tool in PAIRED else ('Right',); raw = {}; done = {}
    for c in LIVE[tool]:
        n = tool + c; d = load(f'{src}/{n}.json'); F = d['frames']; raw[n] = load(f'{src}/{n}.json')['frames']; calm = c in ('Idle', 'Aim', 'AimWalk'); idle = raw[tool + 'Idle'][0]['W']; home = idle['LowerTorso'][0].T @ idle['UpperTorso'][0]
        if c in ('Walk', 'Sprint'):   # lengan yang mengayun: sudah dari sendi, cukup diluruskan
            if tool != 'DualDagger': m = R.from_matrix([f['W']['LowerTorso'][0].T @ f['W']['UpperTorso'][0] for f in F]).mean().as_matrix(); torso(F, STRIDE, m)
            for f in F: straight(f['W'], 'Right'); straight(f['W'], 'Left')
        else:
            if tool in SWAY and c.startswith('Slash'):   # bilah tetap melewati tempat yang sama di dunia; dada yang mengantarnya
                keep = [{s: f['W'][s + 'Hand'] for s in sides} for f in F]; torso(F, SWAY[tool], home)
                for f, k in zip(F, keep):
                    for s in sides: f['W'][s + 'Hand'] = k[s]
            for f in F:
                if tool not in PAIRED: straight(f['W'], 'Left')
            B = {b: local(F, b) for b in BODY}; oth = None if tool in PAIRED else {a: local(F, 'Left' + a) for a in ('UpperArm', 'LowerArm', 'Hand')}; sol = {}
            for s in sides:
                g = goals(F, s, tool, calm); pins = {}
                if calm:
                    z = tuple(v[:1] for v in g); near = (tool + 'Aim') in done and c == 'AimWalk'; U, p, k = track(z, tool, s, {a: (v[0][:1], v[1][:1]) for a, v in B.items()}, True, oth and {a: (v[0][:1], v[1][:1]) for a, v in oth.items()}, talk=n, K=160)
                    if near: U, p = (v[:1] for v in done[tool + 'Aim'][s])
                    U, p = np.repeat(U, len(F), 0), np.repeat(p, len(F), 0)
                else:
                    for i in (0, len(F) - 1):   # ujung klip = pose klip lain (diam, membidik, pukulan sebelumnya): ikut hasil klip itu
                        best = min(((*same(raw[n][i:i + 1], raw[o], s + 'Hand'), o) for o in done if o != n), default=(9,))
                        if best[0] < .06: pins[i] = tuple(v[best[1]] for v in done[best[2]][s])
                        elif i: print('   ', n, s, 'ujung', i, 'tidak menyambung', round(best[0], 2))
                    U, p, k = track(g, tool, s, B, False, oth, pins, talk=n)
                sol[s] = (U, p)
            for s in sides: apply(F, s, *sol[s], tool)
            done[n] = sol
        ghost(F, tool)
        if not want or n in want or tool in want:
            write(n, d, src, file='CutlassSlashDash' if n == 'CutlassLunge' else None)
            if c == 'Idle': write(tool + 'Air', d, src)
def two_hand(tool, src, want):
    import soft_hands as soft
    raw, done = {}, {}
    for c in LIVE[tool]:
        n = tool + c; d = load(f'{src}/{n}.json'); F = d['frames']; idle = None
        for f in F: f['W'].setdefault('Weapon', f['W']['RightHand']); f.setdefault('two', 1.)
        raw[n] = [dict(W={k: f['W'][k] for k in ('UpperTorso', 'Weapon')}) for f in F]
        T = [f['W']['LowerTorso'][0].T @ f['W']['UpperTorso'][0] for f in F]
        if tool in GUARD and c in ('Idle', 'Walk', 'Sprint'):
            for f in F: V = f['W']['Weapon']; f['W']['Weapon'] = V[0], V[1] - [0, .12, 0]   # bilah benar-benar bersandar di bahu
        if c == 'Idle': home = T[0]
        elif c in ('Walk', 'Sprint'): tool != 'CaptainsGreatsword' and torso(F, 1.4 if tool == 'BoardingPike' else STRIDE, R.from_matrix(T).mean().as_matrix())
        elif tool in SWAY: torso(F, SWAY[tool], home); torso(F, WIDE.get(n, 1.), home, True)
        ends = {}
        for i in (0, len(F) - 1) if c not in ('Idle', 'Walk', 'Sprint') else ():
            best = min(((*same(raw[n][i:i + 1], raw[o], 'Weapon'), o) for o in done), default=(9,))
            if best[0] < .08: ends[i] = done[best[2]][best[1]]
            else: print('   ', n, 'ujung', i, 'tidak menyambung', round(best[0], 2))
        for f in F: f['W'] = {k: np.c_[v] for k, v in f['W'].items()}
        gap, path = soft.run(n, F, ends, done[tool + 'Idle'][0] if c in ('Walk', 'Sprint') else None); done[n] = path if c not in ('Walk', 'Sprint') else []; d['soft'] = gap
        if not done[n]: del done[n]
        for f in F: f['W'] = {k: (v[:, :3], v[:, 3]) for k, v in f['W'].items()}
        write(n, d, src)
        if c == 'Idle': write(tool + 'Air', d, src)
        if n == 'BlunderbussShoot_v6':   # membidik = pose siap tembak klip Shoot, ditahan
            f = min(F, key=lambda f: abs(f['t'] - AIM_AT)); write('BlunderbussAim', {k: v for k, v in d.items() if k != 'soft'}, src, [dict(f, t=t) for t in (0, .5, 1.)])
if __name__ == '__main__':
    src, *want = sys.argv[1:]
    for t in ONE:
        if any(w.startswith(t) for w in want): one_hand(t, src, want)
    for t in LIVE:
        if t not in ONE and t != 'Bare' and t in want: two_hand(t, src, want)
    if 'Bare' in want:   # tangan kosong: tangan ikut lurus juga
        for c in LIVE['Bare']:
            d = load(f'{src}/Bare{c}.json'); [straight(f['W'], s) for f in d['frames'] for s in ('Right', 'Left')]; write('Bare' + c, d, src)
