# TANGAN MENGIKUTI GAGANG (user 2026-12-29: "tangan tidak usah benar2 memegang senjata, cuman ngikutin handlenya aja").
# Senjata punya gerakan sendiri (sendi "Handle" di RightHand), jadi putaran bilah tidak lagi memelintir lengan. Tiap tangan hanya
# menyusul titiknya di gagang: siku jatuh wajar, pergelangan hampir lurus dengan lengan bawah.
# Tangan LURUS dengan lengan bawah (user 2026-12-29: pergelangan tidak dianimasikan). Dipanggil no_wrist.py untuk semua senjata dua tangan.
# Klip jalan & sprint: senjata juga ditenangkan (CALM), karena dulu mengangguk di setiap langkah.
# Bingkai dengan `two` < 1 (mis. mengisi ulang): tangan kiri mengikuti jalurnya sendiri, bukan gagang.
# W['Weapon'] = letak tangan khayal yang memegang senjata dengan kaku; semua alat pemeriksa membaca senjata dari sana.
import os, sys
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation as R
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from arm_solve import arm, box, inside, A1, B1
from pose_check import points
from r15 import SIZE
from weapons import GRIP, GUARD, tool_of
C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)   # Roblox -> Blender
TWIST = 45       # puntiran lengan atas yang masih wajar (derajat)
CALM = dict(bob=.35, sway=1.2)   # senjata saat berjalan: bagian naik-turun badan yang diikuti, dan ayunan pelan sekali per siklus (derajat)
STILL = 40      # senjata diam = tangan ikut diam (pengali biaya gerak siku)
# Klip serangan: (bingkai senjata berhenti, bingkai mulai pulang, pulang lewat putaran terpendek?)
SETTLE = {'BoardingAxeSwing1': (20, 33, False), 'BoardingAxeSwing2': (21, 33, True), 'BoardingAxeSwing3': (23, 42, False), 'BoardingAxeCleaveDown': (49, 63, False),
          'BoardingPikeThrust1': (17, 29, True), 'BoardingPikeSweep': (18, 31, True), 'BoardingPikeThrust2': (23, 41, True), 'BoardingPikeCharge': (65, 83, True)}
LOCK = {'BoardingPikeCharge': (31, 44, 55)}   # senjata dikunci ke dada seperti di bingkai tengah (lari yang diulang: awal & akhir putarannya harus sama)
APART = .8       # jarak terdekat kedua tangan di gagang (stud), supaya lengan bawah tidak berimpit
FAR = dict(Blunderbuss=1.75, BoardingAxe=.92, BoardingPike=2.)   # jarak terjauh: tangan kiri masih sampai tanpa menekuk pergelangan & masih di gagang
PHI = np.radians(np.arange(0, 360, 7.5)); OUT = np.array([0, .12, .24, .36, .46])   # calon putaran siku & geseran bahu (stud)
half = lambda n: np.array((SIZE[n][0], SIZE[n][2], SIZE[n][1])) / 2
deg = lambda M: float(np.degrees(np.arccos(np.clip((np.trace(M) - 1) / 2, -1, 1))))

def limb(side, P, phi, o, push):   # semua calon satu lengan di ruang dada (sumbu Blender)
    x = 1 if side == 'Right' else -1; N = len(phi); S = np.array([.972 * x, 0, .598]) + push[None] * o[:, None]; w = np.repeat(P[None], N, 0); w = w + [0, 0, .1]
    for _ in range(3): U, L, E, far = arm(S, w, phi, x); H = L; w = P + H[:, :, 2] * .132
    U, L, E, far = arm(S, w, phi, x)
    return dict(U=U, L=L, H=H, E=E, far=far, S=S, w=w, cU=S - np.einsum('nij,j->ni', U, np.array([-.501 * x, 0, .419])), cL=E - L[:, :, 2] * .275, cH=w - H[:, :, 2] * .132)

def twist(U, x):   # puntiran lengan atas di sekitar tulangnya, dari lengan yang tergantung lurus
    q = R.from_matrix(U).as_quat(); return np.degrees(2 * np.arctan2(q[:, 2] * x, np.abs(q[:, 3]) + 1e-9) * np.sign(q[:, 3] + 1e-12))

def push_of(side, P):   # arah bahu menyusul tangannya
    v = P - np.array([.972 * (1 if side == 'Right' else -1), 0, .598]); v = v * [1, 1, .5]; return v / (np.linalg.norm(v) + 1e-6)

def cost(side, q, body, W, wP, other, calm=False):   # W = titik senjata di ruang dada; wP = letaknya di sepanjang gagang terhadap tangan ini
    x = 1 if side == 'Right' else -1; N = len(q['far']); one = lambda n: (np.repeat(body[n][1][None], N, 0), np.repeat(body[n][0][None], N, 0), half(n)); c = q['far'] * 60
    add = lambda v, tol, w: np.clip(v - tol, 0, None) ** 2 * w
    lo, hd, up = box(q['cL'], q['L'], half(side + 'LowerArm') * .92), box(q['cH'], q['H'], half(side + 'Hand') * .92), box(q['cU'], q['U'], half(side + 'UpperArm') * .92)
    for n in ('UpperTorso', 'LowerTorso', 'Head', 'RightUpperLeg', 'LeftUpperLeg'): b = one(n); b = (*b[:2], b[2] + [0, .1 * (n == 'UpperTorso'), 0]); c = c + add(np.maximum(inside(lo, *b), inside(hd, *b)), .08, 150)
    c = c + add(inside(up, *one('UpperTorso')), .25, 40) + add(inside(up, *one('Head')), .08, 60)
    w = np.repeat(W[None], N, 0); far = np.abs(wP) > .5
    c = c + add(inside(w, q['cU'], q['U'], half(side + 'UpperArm')), .06, 80) + add(inside(w[:, far], q['cL'], q['L'], half(side + 'LowerArm')), .04, 160)
    if other:   # lengan kanan sudah jadi
        for n in ('LowerArm', 'UpperArm'): a = (np.repeat(other['c' + n[0]][None], N, 0), np.repeat(other[n[0]][None], N, 0), half('Right' + n)); c = c + add(np.maximum(inside(lo, *a), inside(hd, *a)), .1, 220)
        a = (np.repeat(other['cH'][None], N, 0), np.repeat(other['H'][None], N, 0), half('RightHand')); c = c + add(inside(lo, *a), .1, 220)
    c = c + add(np.abs(twist(q['U'], x)) / 90, TWIST / 90, 1.5) + add(q['E'][:, 2], .25, 5) + add(-(q['E'][:, 0] * x - .75), 0, 1.5) + add(-q['E'][:, 1], .5, 2) + .25 * np.sum((q['S'] - [.972 * x, 0, .598]) ** 2, 1)
    if calm: c = c + add(.64 - q['U'][:, 2, 2], 0, 25)   # diam & jalan: lengan atas turun (maks 50 derajat dari badan)
    return c

def solve(side, Ps, bodies, Ws, wPs, others, pins, still=None, calm=False):   # jalur termurah yang mulus melewati semua bingkai (Viterbi); pins = {bingkai: (phi, geser)}; still = pengali biaya gerak siku per bingkai
    ph, o = (a.ravel() for a in np.meshgrid(PHI, OUT, indexing='ij')); n = len(Ps); K = []; Es = []
    for i in range(n):
        q = limb(side, Ps[i], ph, o, push_of(side, Ps[i])); K.append(cost(side, q, bodies[i], Ws[i], wPs[i], others[i] if others else None, calm)); Es.append(np.c_[q['E'], q['U'][:, :, 0] * .5])
        if i in pins: a = np.abs(np.angle(np.exp(1j * (ph - pins[i][0])))) + 3 * np.abs(o - pins[i][1]); K[-1] = K[-1] * .01 + a * 200
    D = K[0]; back = []
    for i in range(1, n):   # perpindahan siku antar bingkai dibuat mahal: tidak ada lengan yang berbalik sisi
        t = ((Es[i - 1][:, None] - Es[i][None]) ** 2).sum(2) * 14 * (1 if still is None else still[i - 1]); m = D[:, None] + t; b = m.argmin(0); back.append(b); D = m[b, np.arange(len(b))] + K[i]
    k = [int(D.argmin())]
    for b in back[::-1]: k.append(int(b[k[-1]]))
    k = k[::-1]; p, g = np.unwrap(ph[k]), o[k].copy()
    for i, (a, b) in pins.items(): p[i] = p[i] + np.angle(np.exp(1j * (a - p[i]))); g[i] = b
    w = np.ones(n); s = 2.2; P2, G2 = gaussian_filter1d(p, s, mode='nearest'), gaussian_filter1d(g, s, mode='nearest')
    for i in pins: d = np.exp(-((np.arange(n) - i) / 4.) ** 2); P2 += (p[i] - P2[i]) * d; G2 += (g[i] - G2[i]) * d
    return P2, G2, [K[i][k[i]] for i in range(n)]

def weapon(W): return W.get('Weapon', W['RightHand'])

def steady(F, W):   # jalan & sprint: arah senjata tetap terhadap dunia, letaknya mengikuti dada dengan naik-turun yang diredam
    V = [weapon(w) for w in W]; U = [w['UpperTorso'] for w in W]; c = np.array([u[:, 3] for u in U]); mid = c.mean(0); r = np.mean([v[:, 3] - u[:, 3] for v, u in zip(V, U)], 0); M = R.from_matrix([v[:, :3] for v in V]).mean().as_matrix(); T = F[-1]['t']
    for f, w, u in zip(F, W, U):
        a = CALM['sway'] * np.sin(2 * np.pi * f['t'] / T - .6); at = mid + (u[:, 3] - mid) * [1, CALM['bob'], 1] + r; w['Weapon'] = np.c_[R.from_euler('YXZ', [a, a * .5, 0], degrees=True).as_matrix() @ M, at]

ease = lambda x: x * x * x * (x * (6 * x - 15) + 10)
def settle(W, stop, free, spin):   # sesudah kena: letak senjata terhadap dada langsung ke tempat tahannya lalu pulang, tanpa goyang bolak-balik
    n = len(W) - 1; U = [w['UpperTorso'] for w in W]; P = [u[:, :3].T @ (weapon(w)[:, 3] - u[:, 3]) for u, w in zip(U, W)]; M = [u[:, :3].T @ weapon(w)[:, :3] for u, w in zip(U, W)]
    a, b = R.from_matrix(M[free]), R.from_matrix(M[n]); v = (a.inv() * b).as_rotvec()
    for k in range(stop, n + 1):
        A, B = (stop, free) if k <= free else (free, n); s = ease((k - A) / (B - A)); p = P[A] + (P[B] - P[A]) * s; m = (a * R.from_rotvec(v * s)).as_matrix() if spin and k > free else M[k]
        W[k]['Weapon'] = np.c_[U[k][:, :3] @ m, U[k][:, :3] @ p + U[k][:, 3]]

def run(name, F, ends={}, home=None):   # F = bingkai (W: 3x4), diubah di tempat. ends = {bingkai: ((phi, geser) kanan, kiri)} dari klip yang menyambung; home = pose diam (jalan & sprint) -> jarak tangan per bingkai, jalur siku
    W = [f['W'] for f in F]; tool = tool_of(name); wp = points(tool); wp = wp[np.random.default_rng(2).choice(len(wp), min(260, len(wp)), replace=False)]; calm = name.endswith(('Idle', 'Walk', 'Sprint')); axis = np.array([0, GRIP[tool][1], 0]); n = len(F)
    for w in W: w.setdefault('Weapon', w['RightHand'].copy())
    if name in SETTLE: settle(W, *SETTLE[name])
    if name in LOCK:
        a, m, b = LOCK[name]; U = W[m]['UpperTorso']; V = W[m]['Weapon']; M, P = U[:, :3].T @ V[:, :3], U[:, :3].T @ (V[:, 3] - U[:, 3])
        for i in range(max(0, a - 7), min(len(W), b + 8)):
            t = ease(min(1, max(0, 1 - max(a - i, i - b, 0) / 7))); u = W[i]['UpperTorso']; v = W[i]['Weapon']; q = R.from_matrix(u[:, :3].T @ v[:, :3]); d = (q.inv() * R.from_matrix(M)).as_rotvec(); p = u[:, :3].T @ (v[:, 3] - u[:, 3]); W[i]['Weapon'] = np.c_[u[:, :3] @ (q * R.from_rotvec(d * t)).as_matrix(), u[:, :3] @ (p + (P - p) * t) + u[:, 3]]
    two = np.array([f.get('two', 1.) for f in F]); held = np.flatnonzero(two > .9); gap = np.array([float((w['Weapon'][:, :3].T @ (w['LeftHand'][:, 3] - w['Weapon'][:, 3]))[2]) for w in W]); gap = np.interp(np.arange(n), held, gap[held]); side = np.sign(np.median(gap)); gap = side * np.clip(side * gap, APART, FAR.get(tool, 9))   # - = tangan kiri di DEPAN tangan kanan (senapan)
    if name.endswith(('Walk', 'Sprint')): tool in GUARD or steady(F, W); gap[:] = gap.mean()
    rel = lambda w, k: (C @ w['UpperTorso'][:, :3].T @ w[k][:, :3] @ C.T, C @ (w['UpperTorso'][:, :3].T @ (w[k][:, 3] - w['UpperTorso'][:, 3])))
    Vs = [rel(w, 'Weapon') for w in W]; free = [rel(w, 'LeftHand')[1] for w in W]; bodies = [{k: rel(w, k) for k in ('UpperTorso', 'LowerTorso', 'Head', 'RightUpperLeg', 'LeftUpperLeg')} for w in W]; Ws = [(wp @ C.T) @ r.T + p for r, p in Vs]; out = {}; others = None
    still = [1 + STILL * max(0, 1 - (deg(a[0].T @ b[0]) + 60 * np.linalg.norm(b[1] - a[1])) / 9) for a, b in zip(Vs, Vs[1:])]
    for s, k in (('Right', 0), ('Left', 1)):
        Ps = [p + r @ (C @ axis) - r[:, 1] * (gap[i] if k else 0) for i, (r, p) in enumerate(Vs)]; along = [-wp[:, 2] + (gap[i] if k else 0) for i in range(n)]
        if k: Ps = [P * t + q * (1 - t) for P, q, t in zip(Ps, free, two)]
        pins = {i: home[k] for i in range(n)} if home else {i: e[k] for i, e in ends.items()}
        if calm and not home:   # pose diam: satu lengan untuk semua napasnya
            p, g, c = solve(s, Ps[:1], bodies[:1], Ws[:1], along[:1], others[:1] if others else None, {}, calm=True); p, g = np.full(n, p[0]), np.full(n, g[0])
        else: p, g, c = solve(s, Ps, bodies, Ws, along, others, pins, still)
        Q = [limb(s, Ps[i], p[i:i + 1], g[i:i + 1], push_of(s, Ps[i])) for i in range(n)]; one = [{a: v[0] for a, v in q.items()} for q in Q]; others = one if s == 'Right' else others; out[s] = (p, g)
        for w, q in zip(W, one):
            T = w['UpperTorso']
            for a, b in (('U', 'UpperArm'), ('L', 'LowerArm'), ('H', 'Hand')): w[s + b] = np.c_[T[:, :3] @ C.T @ q[a] @ C, T[:, :3] @ (C.T @ q['c' + a]) + T[:, 3]]
        m = int(np.argmax(c)); print(f'{name:28} {s:5} biaya terbesar {max(c):.2f} @{F[min(m, n - 1)]["t"]:.2f}  tidak sampai {max(float(q["far"][0]) for q in Q):.2f}', flush=True)
    return [float(v) for v in gap], [tuple((out[s][0][i], out[s][1][i]) for s in ('Right', 'Left')) for i in range(n)]
