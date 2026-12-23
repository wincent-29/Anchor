# Penyelesai gerak: mengeluarkan senjata & lengan dari badan di setiap bingkai, tanpa sentakan. Dipanggil pose_kit.clip dan fix_clips.py.
# Masukan = bingkai F (W per bagian: (putar, pusat)). Yang boleh bergeser: genggaman & arah senjata, tangan kiri, letak siku. Badan & kaki tetap.
# 1) edge_roll memutar mata bilah mengikuti arah ayunan. 2) siku awal dicari serentak (Viterbi). 3) Gauss-Newton: tembus -> 0, tetap dekat pose asal, halus.
import numpy as np
from scipy.spatial.transform import Rotation as R
import scipy.sparse as sp, scipy.sparse.linalg as spl
from r15 import J, SIZE
from pose_check import points, EDGE, PAIRED
NP = 14; PAD = .05   # jarak aman (stud)
rot = lambda v: R.from_rotvec(v.reshape(-1, 3)).as_matrix().reshape(*v.shape[:-1], 3, 3)
mv = lambda M, v: np.einsum('...ij,...j->...i', M, v)
def align(a, b):
    v = np.cross(np.broadcast_to(a, b.shape), b); c = (a * b).sum(-1); K = np.zeros((*b.shape[:-1], 3, 3)); K[..., 0, 1], K[..., 0, 2], K[..., 1, 0], K[..., 1, 2], K[..., 2, 0], K[..., 2, 1] = -v[..., 2], v[..., 1], v[..., 2], -v[..., 0], -v[..., 1], v[..., 0]
    return np.eye(3) + K + K @ K / np.maximum(1 + c, 1e-4)[..., None, None]
_g = np.array([(a, b, c) for a in np.linspace(-1, 1, 5) for b in (-1, -.33, .33, 1) for c in np.linspace(-1, 1, 5) if max(abs(a), abs(b), abs(c)) == 1])
def surf(n): return _g * np.array(SIZE[n]) / 2 * .93
def thin(P, n=120):   # titik senjata yang menyebar rata
    i = [int(P[:, 2].argmin())]; d = np.linalg.norm(P - P[i[0]], axis=1)
    for _ in range(n - 1): i.append(int(d.argmax())); d = np.minimum(d, np.linalg.norm(P - P[i[-1]], axis=1))
    return P[i]
def ik(side, g, H, off, s):   # semua di ruang dada; s = putaran siku mengelilingi garis bahu-pergelangan
    x = 1. if side == 'Right' else -1.; S = J[side + 'UpperArm'][1]; wrist = g + mv(H, J[side + 'Hand'][2] - off); d = wrist - S; L = np.linalg.norm(d, axis=-1); D = np.clip(L, .75, 1.655); u = d / np.maximum(L, 1e-6)[..., None]
    c = np.clip((D * D - .251 - .774 ** 2 - .807 ** 2) / (2 * .774 * .807), -.72, 1); q = np.arccos(np.clip(c, -1, 1 - 1e-9)); v = np.stack([np.full_like(c, .501 * x), -.774 - .807 * c, -.807 * np.sin(q)], -1); v /= np.linalg.norm(v, axis=-1, keepdims=True)
    p = np.array([.45 * x, -.25, -.86]); p /= np.linalg.norm(p); U = rot(u * s[..., None]) @ align(p, u) @ np.swapaxes(align(p, v), -1, -2)   # kutub buruk = ke belakang-dalam, tak pernah dipakai
    k = np.zeros((*q.shape, 3)); k[..., 0] = q; lo = U @ rot(k); W = {}
    e = S + mv(U, np.array([.501 * x, -.419, 0])); W['UpperArm'] = U, e; l = e + mv(U, J[side + 'LowerArm'][1]) - mv(lo, J[side + 'LowerArm'][2]); W['LowerArm'] = lo, l
    W['Hand'] = H, l + mv(lo, J[side + 'Hand'][1]) - mv(H, J[side + 'Hand'][2]); return W, L, np.swapaxes(lo, -1, -2) @ H
def pen(P, M, size, box):   # P titik di bagian M (putar, pusat) -> kedalaman di kotak box
    w = np.einsum('...ij,kj->...ki', M[0], P) + M[1][..., None, :] - box[1][..., None, :]; q = np.abs(np.einsum('...ki,...ij->...kj', w, box[0])); d = np.maximum((np.array(size) / 2 + PAD - q).min(-1), 0)
    return np.stack([d.max(-1), 1.5 * np.sqrt((d * d).mean(-1))], -1)
def d2(n, loop):
    r = [(i, i - 1, i + 1) for i in range(1, n - 1)]
    if loop: r += [(0, n - 2, 1)]
    A = sp.lil_matrix((len(r) + (1 if loop else 0), n))
    for k, (i, a, b) in enumerate(r): A[k, i] = -2; A[k, a] += 1; A[k, b] += 1
    if loop: A[len(r), 0], A[len(r), n - 1] = 3, -3
    return A.tocsr()

def edge_roll(H, tip, tool, fps, loop, pinned=0):   # H = putar tangan (dunia); hasil: putaran tambahan (rad) di sumbu senjata
    n = len(H); v = np.gradient(tip, axis=0) * fps; spd = np.linalg.norm(v, axis=1); L = np.einsum('nji,nj->ni', H, v); cross = np.hypot(L[:, 0], L[:, 1]); phi = np.arctan2(-L[:, 0], -L[:, 1])*-1   # putar -Y ke arah gerak
    if EDGE[tool] == 'both': phi = (phi + np.pi / 2) % np.pi - np.pi / 2
    strike = np.clip((spd / spd.max() - .4) / .2, 0, 1)   # mata bilah hanya mengikuti gerak saat MENEBAS; di jalan pulang ia membuat senjata berputar-putar
    w = np.clip((cross - 12) / 16, 0, 1) ** 2 * 120 * strike * (np.abs(phi) < 1.3); D = d2(n, loop); base = np.zeros(n)
    for _ in range(4):   # bila dua sisi / putaran penuh: pilih cabang terdekat dengan hasil halus
        A = sp.diags(w + .8 + 200 * pinned) + 60 * D.T @ D; base = spl.spsolve(A.tocsc(), w * phi); step_ = np.pi if EDGE[tool] == 'both' else 2 * np.pi; phi = phi + np.round((base - phi) / step_) * step_
    return base

def solve(F, tool, two, off, fps=60, loop=False, roll=True, iters=26, talk=False, pin=(False, False), elbow=None):
    pinned = np.zeros(len(F)); pinned[0], pinned[-1] = pin   # pin: ujung klip = pose diam, tidak boleh digeser
    """F: daftar dict(W=...). two: 0..1 per bingkai (kiri menempel di senjata). Mengisi ulang W & T lengan di tempat."""
    n = len(F); off = np.array(off, float); two = np.array(two, float); dag = tool in PAIRED; C = R.from_matrix
    ut = np.array([f['W']['UpperTorso'][0] for f in F]), np.array([f['W']['UpperTorso'][1] for f in F]); inv = np.swapaxes(ut[0], -1, -2)
    loc = lambda p: (inv @ np.array([f['W'][p][0] for f in F]), mv(inv, np.array([f['W'][p][1] for f in F]) - ut[1]))
    body = {p: loc(p) for p in F[0]['W'] if 'Arm' not in p and 'Hand' not in p}; hr, hl = loc('RightHand'), loc('LeftHand'); P = points(tool); z = P[:, 2].min(); tipl = np.array([0, 0, -2.5 if tool == 'BoardingAxe' else z * .8])
    if roll and tool in EDGE:
        for H, side in ((hr, 'r'), (hl, 'l')) if dag else ((hr, 'r'),):
            W = ut[0] @ H[0]; b = edge_roll(W, ut[1] + mv(ut[0], H[1] + mv(H[0], tipl)), tool, fps, loop, pinned); g = H[1] + mv(H[0], off); H[0][:] = H[0] @ rot(np.c_[0 * b, 0 * b, b]); H[1][:] = g - mv(H[0], off)
    P = thin(P); gr = hr[1] + mv(hr[0], off); gl = hl[1] + mv(hl[0], off); along = np.einsum('ni,ni->n', gr - gl, hr[0][:, :, 2])
    grip2 = two > .5; med = np.median(along[two > .99]) if (two > .99).any() else 0; far = P[P[:, 2] < -.55]
    rel = np.swapaxes(hr[0], -1, -2) @ hl[0]   # putaran tangan kiri terhadap senjata (hanya berarti saat memegang)
    floor = inv[:, :, 1], -mv(inv, ut[1])      # arah atas dunia & titik tanah di ruang dada
    X = body; bx = lambda p, m: tuple(a[:, None] if m else a for a in X[p])
    legs = [s + q for s in ('Right', 'Left') for q in ('UpperLeg', 'LowerLeg')]
    def pose(p, right=True):   # p: (n, k, NP)
        e = lambda a: a[:, None]; Hr = rot(p[..., 3:6]) @ e(hr[0]); G = e(gr) + p[..., :3]; W = {}
        a, Lr, wr = ik('Right', G, Hr, off, p[..., 6]); W.update({('Right' + k): v for k, v in a.items()})
        k = e(two)[..., None]; on = G - Hr[..., :, 2] * (e(along) + p[..., 7])[..., None]; r_ = np.zeros((*p.shape[:-1], 3)); r_[..., 2] = p[..., 10]; Ho = Hr @ rot(r_) @ e(rel)
        fr = e(gl) + p[..., 7:10]; Gl = on * k + fr * (1 - k); free = rot(p[..., 10:13]) @ e(hl[0]); kk = k[..., 0]
        Hl = np.where((kk > .999)[..., None, None], Ho, np.where((kk < .001)[..., None, None], free, free @ rot(C((np.swapaxes(free, -1, -2) @ Ho).reshape(-1, 3, 3)).as_rotvec().reshape(*p.shape[:-1], 3) * k)))
        a, Ll, wl = ik('Left', Gl, Hl, off, p[..., 13]); W.update({('Left' + k): v for k, v in a.items()}); return W, Lr, Ll, wr, wl
    RC = [0, 1, 2, 3, 4, 5, 6, NP]   # tangan kanan hanya bergantung pada 7 angka pertama (kolom NP = tanpa geser)
    e_two = two[:, None] * (tool != 'BoardingPike')   # batang tombak panjang: boleh meluncur
    def res(p):
        W, Lr, Ll, wr, wl = pose(p); full = p.shape[1] == NP + 1; one = lambda w: (w[0][:, RC], w[1][:, RC]) if full else w
        def grow(v):
            if not full: return v
            o = np.repeat(v[:, -1:], NP + 1, 1); o[:, RC] = v; return o
        B = {q: bx(q, 1) for q in X}; r = []; add = lambda w, v: r.append(w * v.reshape(*p.shape[:2], -1))
        def gun(H, own, side):
            solo = side > 0; Hs = one(H) if solo else H; gr_ = grow if solo else lambda v: v
            for q in ('UpperTorso', 'LowerTorso', 'Head', *legs): add(5, gr_(pen(P, Hs, SIZE[q], B[q])))
            for q in own: add(4, grow(pen(P, Hs, SIZE[q], one(W[q]))) if solo and q == 'RightUpperArm' else pen(P if 'Lower' not in q else far, H, SIZE[q], W[q]))
            tip = np.einsum('nkij,pj->nkpi', H[0], P[::3]) + H[1][..., None, :]; add(3, np.maximum(.02 - ((tip - floor[1][:, None, None]) * floor[0][:, None, None]).sum(-1).min(-1) - allow[:, None], 0))
        gun((W['RightHand'][0], W['RightHand'][1]), ('RightUpperArm', 'LeftUpperArm', 'LeftLowerArm'), 1)
        if dag: gun(W['LeftHand'], ('LeftUpperArm', 'RightUpperArm', 'RightLowerArm'), -1)
        for s in ('Right', 'Left'):
            for a in ('LowerArm', 'Hand'):
                for q in ('UpperTorso', 'LowerTorso', 'Head', 'RightUpperLeg', 'LeftUpperLeg'): add(3.2, grow(pen(surf(s + a), one(W[s + a]), SIZE[q], B[q])) if s == 'Right' else pen(surf(s + a), W[s + a], SIZE[q], B[q]))
            add(2.5, pen(surf(s + 'UpperArm'), W[s + 'UpperArm'], SIZE['Head'], B['Head'])); add(1.6, np.maximum(pen(surf(s + 'UpperArm'), W[s + 'UpperArm'], SIZE['UpperTorso'], B['UpperTorso']) - .16, 0))
        add(2.6, pen(surf('RightLowerArm'), W['RightLowerArm'], SIZE['LeftLowerArm'], W['LeftLowerArm'])); add(2.6, pen(surf('RightHand'), W['RightHand'], SIZE['LeftLowerArm'], W['LeftLowerArm'])); add(2.6, pen(surf('LeftHand'), W['LeftHand'], SIZE['RightLowerArm'], W['RightLowerArm']))
        for L, w, s, x in ((Lr, wr, 'Right', 1), (Ll, wl, 'Left', -1)):
            add(9, np.maximum(L - 1.64, 0)); add(9, np.maximum(.8 - L, 0)); wa = np.arccos(np.clip((np.trace(w, axis1=-2, axis2=-1) - 1) / 2, -1, 1 - 1e-7)); add(.9, np.maximum(wa - 1.75, 0)); add(.07, wa)
            if s == 'Left': add(14, e_two * np.maximum(np.abs(p[..., 7]) - .1, 0))   # tangan kiri tidak boleh meluncur melewati ujung gagang
            eb = W[s + 'LowerArm'][1]; add(.13, eb[..., 1] + 1); add(.5, np.maximum(.75 - eb[..., 0] * x, 0) * (np.abs(eb[..., 2]) < .8)); add(.6 if loop else .10, 1 - W[s + 'UpperArm'][0][..., 1, 1])   # diam & jalan: siku harus turun
        return np.concatenate(r, -1)
    w0 = P @ np.swapaxes(ut[0] @ hr[0], -1, -2)[:, :, :]; low = (np.einsum('nij,pj->npi', ut[0] @ hr[0], P) + (ut[1] + mv(ut[0], hr[1]))[:, None])[..., 1].min(1); allow = np.clip(-low, 0, .45)   # bilah menancap boleh masuk tanah sebanyak rancangannya
    # siku awal: 48 pilihan per bingkai, jalur termurah
    p = np.zeros((n, NP)); S = np.linspace(-np.pi, np.pi, 48, endpoint=False); q = np.repeat(p[:, None], 48, 1); q[..., 6] = S; q[..., 13] = S; W, Lr, Ll, wr, wl = pose(q)
    for s, col, w in (('Right', 6, wr), ('Left', 13, wl)):
        c = np.zeros((n, 48)); eb = W[s + 'LowerArm'][1]; x = 1 if s == 'Right' else -1; B = {k: bx(k, 1) for k in X}
        for a in ('LowerArm', 'UpperArm'):
            for k in ('UpperTorso', 'Head'): c += 14 * np.maximum(pen(surf(s + a), W[s + a], SIZE[k], B[k])[..., 0] - .1, 0) ** 2
        c += .35 * (eb[..., 1] + 1) + 3 * np.maximum(.8 - eb[..., 0] * x, 0) ** 2 + (3 if loop else .35) * (1 - W[s + 'UpperArm'][0][..., 1, 1]); wa = np.arccos(np.clip((np.trace(w, axis1=-2, axis2=-1) - 1) / 2, -1, 1)); c += .15 * wa + 2 * np.maximum(wa - 1.7, 0) ** 2
        c += 6 * np.maximum(pen(P, W['RightHand'], SIZE[s + 'UpperArm'], W[s + 'UpperArm'])[..., 0], 0) ** 2
        if elbow is not None:
            for i in np.nonzero(pinned)[0]: c[i] += 40 * (3 - np.einsum('kij,ij->k', W[s + 'UpperArm'][0][i], elbow[s]))   # mulai dari siku pose diam
        dd = np.abs(S[:, None] - S[None]); dd = np.minimum(dd, 2 * np.pi - dd); tr = 9 * dd ** 2 + 20 * np.maximum(dd - .3, 0) ** 2; V = c[0].copy(); bk = []
        for i in range(1, n): m = V[:, None] + tr; bk.append(m.argmin(0)); V = m.min(0) + c[i]
        k = int(V.argmin()); path = [k]
        for b in bk[::-1]: k = int(b[k]); path.append(k)
        p[:, col] = np.unwrap(S[path[::-1]])
        if elbow is not None:   # ujung klip: siku persis seperti pose diam
            fine = np.linspace(-np.pi, np.pi, 1440, endpoint=False)
            for i in np.nonzero(pinned)[0]:
                q = np.zeros((n, 1440, NP)); q[..., col] = fine; Z = (hr, gr) if s == 'Right' else (hl, gl); a = ik(s, np.repeat(Z[1][i][None], 1440, 0), np.repeat(Z[0][0][i][None], 1440, 0), off, fine)[0]['UpperArm'][0]
                v = fine[np.einsum('kij,ij->k', a, elbow[s]).argmax()]; near = p[i, col]; p[i, col] = v + np.round((near - v) / (2 * np.pi)) * 2 * np.pi
    p0 = np.zeros((n, NP)); p0[:, (6, 13)] = p[:, (6, 13)]
    D = d2(n, loop); reg = np.array([.4, .4, .4, .5, .5, .9, 0, .2, .45, .45, .3, .3, .3, 0]); sm = np.array([9, 9, 9, 7, 7, 7, 5, 8, 8, 8, 4, 4, 4, 5.]); eps = 1e-3; lam = .3
    Dm = [D.T @ D * float(a * a) for a in sm]; Rg = sp.block_diag([sp.diags(np.full(n, reg[k] ** 2) + 900 * pinned) + Dm[k] for k in range(NP)], format='csc'); perm = np.arange(n * NP).reshape(NP, n)
    cost = lambda p: float((res(p[:, None]) ** 2).sum() + (reg ** 2 * p * p).sum() + 900 * (pinned[:, None] * (p - p0) ** 2).sum() + sum((sm[k] * (D @ p[:, k])) ** 2 @ np.ones(D.shape[0]) for k in range(NP))); cur = cost(p)
    for it in range(iters):
        q = np.repeat(p[:, None], NP + 1, 1); q[:, np.arange(NP), np.arange(NP)] += eps; r = res(q); r0 = r[:, NP]; Jm = (r[:, :NP] - r0[:, None]) / eps
        N = np.einsum('nar,nbr->nab', Jm, Jm); g = np.einsum('nar,nr->na', Jm, r0).T.ravel(); rows, cols, vals = [], [], []
        for a in range(NP):
            for b in range(NP): rows.append(perm[a]); cols.append(perm[b]); vals.append(N[:, a, b])
        A = sp.csc_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(n * NP, n * NP)) + Rg; g = g + Rg @ p.T.ravel() - 900 * (pinned[:, None] * p0).T.ravel()
        for _ in range(4):
            dx = spl.spsolve((A + lam * sp.identity(n * NP)).tocsc(), -g).reshape(NP, n).T; dx = np.clip(dx, -.35, .35); new = cost(p + dx)
            if new < cur: break
            lam *= 5
        else: break
        done = cur - new < 8e-4 * cur; p = p + dx; cur = new; lam = max(lam * .3, 1e-3)
        if done and it > 6: break
    W, *_ = pose(p[:, None])
    for i, f in enumerate(F):
        for s in ('Right', 'Left'):
            for a in ('UpperArm', 'LowerArm', 'Hand'): M, c = W[s + a][0][i, 0], W[s + a][1][i, 0]; f['W'][s + a] = ut[0][i] @ M, ut[1][i] + ut[0][i] @ c
        f['T'] = {k: f['W'][J[k][0]][0].T @ f['W'][k][0] if J[k][0] in f['W'] else f['W'][k][0] for k in f['W']}
    if talk: print('  biaya', round(cur, 2), 'putaran', it + 1, 'geser maks', np.abs(p[:, :6]).max(0).round(2), np.abs(p[:, 7:13]).max(0).round(2))
    tilt = np.degrees(np.linalg.norm(p[:, 3:5], axis=1)); hand = np.linalg.norm(p[:, :3], axis=1); i, j = int(tilt.argmax()), int(hand.argmax())
    return f'melenceng: arah {tilt[i]:.0f} @{i / fps:.2f}, tangan {hand[j]:.2f} @{j / fps:.2f}' + ('  <- POSE ASALNYA SALAH, perbaiki' if tilt[i] > 30 or hand[j] > .9 else '')
