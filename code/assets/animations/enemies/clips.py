"""Pose kunci -> klip musuh.  python clips.py [EnemyId ...]   -> clips/<EnemyId>/<Klip>.json (untuk film.py & pemeriksa) + ../../../build/enemy_anims/<EnemyId>_<Klip>.rbxmx
Senjata & tangan diinterpolasi terhadap DADA, jadi ikut badan berputar; telapak yang pindah melangkah bergantian, tidak meluncur.
Titik kena tiap serangan = HIT (dtk di klip); Config/EnemyAnimationsConfig menyamakannya dengan AttackWindup."""
import json, os, sys
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as Rot
import kit
from kit import A, ENEMIES, J, MODELS, P, load, rot, solve
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30; OUT = os.path.normpath(f'{HERE}/../../../build/enemy_anims')
HIT = dict(Skeleton=.5, SkeletonGunner=.5, ArmoredSkeleton=.6, ArmoredSkeletonGunner=.5, FogCaptain=.5, FogCaptainArbalest=.5, BoneWarden=.85,
           Drowned=.65, DrownedHarpooner=.6, BarnacledDrowned=.75, BarnacledHarpooner=.6, AbyssalDrowned=.6, AbyssalHarpooner=.6, TideWarden=.9,
           Pirate=.42, PirateGunner=.42, Marauder=.42, MarauderGunner=.45, Corsair=.42, CorsairGunner=.42, BroadsideCaptain=.75)
STYLE = dict(Skeleton=dict(roll=2, lift=1, swing=1, lean=0, sway=.05), Drowned=dict(roll=4.5, lift=.75, swing=.8, lean=-4, sway=.09), Pirate=dict(roll=1.5, lift=1.1, swing=1.15, lean=1, sway=.03))   # Drowned terhuyung berat, Pirate ringan & tegap
species = lambda e: ENEMIES[e][0].split('_')[0]
REF = dict(Walk=4.8, Chase=12.)   # kecepatan badan (satuan rig / dtk) yang cocok dengan langkahnya
LEAD = dict(pel=.05, hip=.05, chest=.025)   # badan mendahului senjata

def resolved(p):   # pose -> kanal yang bisa diinterpolasi
    W, G, _ = solve(p, p.get('_R')); cr = W['UpperTorso'][:3, :3]; rh, lh = W['RightHand'][:3, :3], W['LeftHand'][:3, :3]; mid = kit.go(W['UpperTorso'], (0, kit.SHY, 0)); L = kit.go(W['LeftHand'], (-kit.SHX, kit.GRIPY, 0))
    return dict(pel=A(*p['pel']), hip=A(*p['hip']), chest=A(*p['chest']), head=A(*p['head']), rh=A(*p['rh']), lh=cr.T @ (L - mid), rel=kit.unit(A(*p['rel'])), lel=kit.unit(A(*p['lel'])), rf=A(*p['rf']), lf=A(*p['lf']),
                wr=cr.T @ rh, lr=cr.T @ lh, on=cr.T @ rh, hold=rh.T @ lh, grip=p['grip'])
def quats(M):
    q = Rot.from_matrix(np.stack(M)).as_quat()
    for i in range(1, len(q)): q[i] *= 1 if q[i] @ q[i - 1] >= 0 else -1
    return q
def make(keys, loop=False, e=None):   # keys = [(detik, pose)] -> daftar matriks bagian per bingkai
    T = np.array([t for t, _ in keys], float); C = [resolved(p) for _, p in keys]; end = T[-1]; n = round(end * FPS); F = []
    cur = {c: PchipInterpolator(T, np.stack([k[c] for k in C])) for c in ('pel', 'hip', 'chest', 'head', 'rh', 'lh', 'rel', 'lel')}; rq = {c: PchipInterpolator(T, quats([k[c] for k in C])) for c in ('wr', 'lr', 'hold')}
    two = np.array([k['grip'] is not None for k in C], float); g = [k['grip'] for k in C]; known = [x for x in g if x is not None] or [0]
    for i in range(len(g)): g[i] = g[i] if g[i] is not None else next((x for x in g[i::-1] if x is not None), known[0])
    grip = PchipInterpolator(T, g); mat = lambda q: Rot.from_quat(q).as_matrix()
    push = np.zeros((n + 1, 2))   # (maju dari dada, naik dari tanah) per bingkai: hanya badan balok
    def shot(i):
        t = min(i / FPS, end); at = lambda c: cur[c](min(t + LEAD.get(c, 0) * min(1, t / .1), end)); feet = {}; s = min(int(np.searchsorted(T, t, 'right')) - 1, len(T) - 2); u = (t - T[s]) / (T[s + 1] - T[s])
        for f, a, b in (('rf', 0, .62), ('lf', .38, 1)):
            p, q = C[s][f], C[s + 1][f]; d = np.hypot(*(q - p)[:2]); other = np.hypot(*(C[s + 1]['lf' if f == 'rf' else 'rf'] - C[s]['lf' if f == 'rf' else 'rf'])[:2]); v = np.clip((u - a) / (b - a), 0, 1) if d > .1 and other > .1 else u
            v = v * v * (3 - 2 * v); feet[f] = p + (q - p) * v; feet[f][3] += min(.2, d * .45) * np.sin(np.pi * v) if max(p[3], q[3]) < .3 else 0
        cr = rot(*at('hip')) @ rot(*at('chest')); w = cr @ mat(rq['wr'](t)); free = cr @ mat(rq['lr'](t)); k = float(two[s] and two[s + 1])
        off = A(0, 0, -push[i][0]) + cr.T @ A(0, push[i][1], 0)
        return frame(dict(pel=at('pel'), hip=at('hip'), chest=at('chest'), head=at('head'), rh=at('rh') + off, lh=at('lh'), rel=at('rel'), lel=at('lel'), rf=feet['rf'], lf=feet['lf']), w, free, w @ mat(rq['hold'](t)), k, float(grip(t)))
    F = [shot(i) for i in range(n + 1)]
    if kit.BLOCKY and e:
        import solid
        for _ in range(3):
            need = np.zeros_like(push)
            for i, (W, G, _i) in enumerate(F):
                D = solid.depth(e, W, G, kit.off(W)); need[i] = max([0] + [v - .1 for q, v in D.items() if q in ('senjata>UpperTorso', 'senjata>LowerTorso')] + [v - .2 for q, v in D.items() if 'LowerArm>UpperTorso' in q or 'LowerArm>LowerTorso' in q]), D.get('senjata di bawah tanah', 0)
            if need.max() < .03: break
            w = np.exp(-.5 * (np.arange(-6, 7) / 2.5) ** 2); need = np.stack([np.max([np.pad(need[:, c], 6)[j:j + n + 1] * w[j] for j in range(13)], 0) for c in (0, 1)], 1); push = np.minimum(push + need, (.6, .8)); F = [shot(i) for i in range(n + 1)]
        F = steady(F)
    return F
def steady(F, rate=13.):   # lengan & kaki balok: puntiran di sumbunya sendiri paling banyak `rate` derajat per bingkai (tanpa ini berbalik mendadak saat lengan tegak ke atas)
    for S in ('Right', 'Left'):
        for n in ('UpperArm', 'LowerArm', 'UpperLeg', 'LowerLeg'):
            p = S + n; j = J[p][2]; prev = None
            for W, _, _i in F:
                R = W[p][:3, :3]
                if prev is not None:
                    T = kit.arc(prev[:, 1], R[:, 1]) @ prev; ax = R[:, 1]; d = np.degrees(np.arctan2(np.cross(T[:, 2], R[:, 2]) @ ax, T[:, 2] @ R[:, 2]))
                    if abs(d) > rate: R = Rot.from_rotvec(ax * np.radians(np.sign(d) * rate)).as_matrix() @ T; W[p] = kit.around(R, kit.go(W[p], j), j)
                prev = R
    return F
def settle(F, skip=(), most=45., win=5):   # sendi yang berbalik mendadak (lutut saat bangkit, pergelangan saat ganti sisi): putarannya dilewatkan halus di sekitar sentakan itu
    from scipy.spatial.transform import Slerp
    order = ['LowerTorso', 'UpperTorso', 'Head', *(s_ + p for s_ in ('Right', 'Left') for p in ('UpperArm', 'LowerArm', 'Hand', 'UpperLeg', 'LowerLeg', 'Foot'))]; n = len(F); inv = np.linalg.inv
    off = {p: np.block([[np.eye(3), A(*J[p][2])[:, None]], [np.zeros((1, 3)), 1]]) for p in order}
    rel = {p: [inv(off[p]) @ inv(W[J[p][1]]) @ W[p] @ off[p] for W, _, _i in F] for p in order}; ang = lambda a, b: np.degrees(np.arccos(np.clip((np.trace(a[:3, :3].T @ b[:3, :3]) - 1) / 2, -1, 1)))
    for _ in range(12):
        worst = max(((float(j), p, i + 1) for p in order[3:] if p not in skip for v in [[ang(a, b) for a, b in zip(rel[p], rel[p][1:])]] for i, j in enumerate(np.abs(np.diff(v)))), default=(0, '', 0))
        if worst[0] <= most: break
        _j, p, i = worst; lo, hi = max(i - win, 0), min(i + win, n - 1); a, b = rel[p][lo], rel[p][hi]; go_ = Slerp([0, 1], Rot.from_matrix([a[:3, :3], b[:3, :3]]))
        for m in range(lo + 1, hi):
            u = (m - lo) / (hi - lo); u = u * u * (3 - 2 * u); M = np.eye(4); M[:3, :3] = go_(u).as_matrix(); M[:3, 3] = a[:3, 3] * (1 - u) + b[:3, 3] * u; rel[p][m] = M
    out = []
    for i, (W, G, f) in enumerate(F):
        V = {**W}
        for p in order[3:]: V[p] = V[J[p][1]] @ off[p] @ rel[p][i] @ inv(off[p])
        out.append((V, V['RightHand'] @ inv(W['RightHand']) @ G, f))
    return out
def afloat(e, F):   # jatuh / bangkit: lengan kanan & senjatanya diangkat secukupnya supaya tidak masuk tanah
    import solid
    need = np.array([solid.depth(e, W, G, kit.off(W)).get('senjata di bawah tanah', 0) for W, G, _ in F]); w = np.exp(-.5 * (np.arange(-4, 5) / 2) ** 2); up = np.minimum(np.max([np.pad(need, 4)[j:j + len(F)] * w[j] for j in range(9)], 0), .5); o = []
    for (W, G, f), u in zip(F, up):
        L = np.eye(4); L[1, 3] = u; o.append(({q: L @ M if q in ('RightLowerArm', 'RightHand') else M for q, M in W.items()}, L @ G, f)); L2 = np.eye(4); L2[1, 3] = u / 2; o[-1][0]['RightUpperArm'] = L2 @ W['RightUpperArm']
    B = solid.boxes(ENEMIES[e][0]); pts = {n: np.array([(x, y, z) for lo, hi in B[n] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]) for n in B}; w2 = np.exp(-.5 * (np.arange(-3, 4) / 1.5) ** 2)
    for c in (('RightUpperLeg', 'RightLowerLeg', 'RightFoot'), ('LeftUpperLeg', 'LeftLowerLeg', 'LeftFoot'), ('LeftUpperArm', 'LeftLowerArm', 'LeftHand')):   # kaki & lengan kiri juga tidak masuk tanah
        n_ = np.array([max(0, *(-(pts[q] @ W[q][:3, :3].T + W[q][:3, 3])[:, 1].min() for q in c if q in pts)) for W, _, _f in o]); u_ = np.max([np.pad(n_, 3)[j:j + len(o)] * w2[j] for j in range(7)], 0)
        for (W, _, _f), u in zip(o, u_):
            for q in c: W[q] = W[q].copy(); W[q][1, 3] += u * (.5 if 'Upper' in q else 1)
    return o
def frame(p, w, free, held, k, grip):   # satu bingkai: arah kedua tangan sudah pasti
    q = P(**{c: tuple(map(float, v)) for c, v in p.items()}); cr = rot(*q['hip']) @ rot(*q['chest'])
    if kit.BLOCKY:   # kaki tidak sampai (jatuh / bangkit): telapaknya yang mendekat, pangkal pahanya tetap di pinggul
        for _ in range(3):
            W, _g, f = solve(q, w, free); far = [(c, S) for c, S in (('rf', 'Right'), ('lf', 'Left')) if f[S + 'Leg']['lepas'] > .16]
            if not far: break
            for c, S in far: u = kit.unit(kit.go(W[S + 'Foot'], J[S + 'Foot'][2]) - kit.go(W['LowerTorso'], J[S + 'UpperLeg'][2])) * (f[S + 'Leg']['lepas'] - .14); v = list(q[c]); q[c] = (v[0] - u[0], v[1] - u[2], v[2], max(v[3] - u[1], 0), v[4])
    if not k: return solve(q, w, free)
    def at(g): q['lh'] = tuple(cr.T @ kit.held(w, g) + A(*q['rh'])); return solve(q, w, held)   # tangan kiri di batang
    r = at(grip)
    if kit.BLOCKY: return r   # bahu lebar: menggeser tangan ke dalam justru menjauhkannya
    lo, hi = min(.45 / max(abs(grip), .45), 1), 1.
    if r[2]['Left']['lepas'] > .4:   # tidak sampai: tangan bergeser di batang mendekati tangan kanan
        for _ in range(7): m = (lo + hi) / 2; lo, hi = (m, hi) if at(grip * m)[2]['Left']['lepas'] < .4 else (lo, m)
        r = at(grip * lo)
    return r
# ---------- klip
def upright(I, X, rh=None, pitch=50):   # pedang dua tangan berpindah sisi: ditegakkan dulu supaya pangkal gagang tidak masuk dada
    rh = rh or ((.5, -.65, -1.5) if kit.BLOCKY else (.3, -.4, -2.)); a, b = (solve(q)[0]['RightHand'][:3, :3] for q in (I, X)); m = a @ Rot.from_rotvec(Rot.from_matrix(a.T @ b).as_rotvec() / 2).as_matrix(); d = -m[:, 2]; y = np.degrees(np.arctan2(-d[0], -d[2])); return {**mixp(I, X, .5), 'rh': rh, 'rel': X['rel'], 'lel': X['lel'], '_R': kit.arc(d, kit.way(np.clip(y, -40, 40), pitch)) @ m}
def across(I, X):   # pedang satu tangan menyeberang badan: lewat DEPAN dada, bukan menembusnya
    if (I['grip'] or 0) < 0 and X['rh'][0] < .3 or X['slam'] and (I['grip'] or 0) < 0: return upright(I, X)
    if I['grip'] is not None or X['rh'][0] > .3: return None
    return P(mixp(I, X, .5), rh=(.75, -1.15, -1.5), d=(35, -22), edge=None, lh=X['lh'], rel=(.8, -.6, .3))
def attack(I, hit, windup, strike, end, mid=None, heavy=False):
    tail = [(hit + .12, end), (hit + (.42 if heavy else .28), end), (hit + (1.05 if heavy else .8), I)]
    back = across(I, end); tail[2:2] = [(hit + .5, back)] if back else []; go_ = across(I, windup)
    return [(0, I), *([(hit * .27, go_)] if go_ else []), (hit * .6, windup), (hit * .72, windup), *([(hit - .06, mid)] if mid else []), (hit, strike), *tail]
def mixp(a, b, u):   # pose tengah sederhana (tanpa senjata berputar)
    return P(a, **{c: tuple(A(*a[c]) * (1 - u) + A(*b[c]) * u) for c in ('pel', 'hip', 'chest', 'head', 'rh', 'rf', 'lf')})
def idle(I, T=2.8):   # napas: dada & tangan naik-turun, badan sedikit berpindah tumpuan
    n = 8; K = []
    for i in range(n + 1):
        a = 2 * np.pi * i / n; s, c = np.sin(a), np.sin(a - .7); add = lambda c_, *d: tuple(A(*I[c_]) + A(*d))
        K.append((T * i / n, P(I, pel=add('pel', .015 * np.sin(a), .014 * s - .014, 0), chest=add('chest', 1.3 * s, .8 * np.sin(a), 0), head=(I['head'][0] + 1.2 * c, I['head'][1] + 2.5 * np.sin(a)), rh=add('rh', 0, .03 * c, 0), lh=add('lh', 0, .03 * c, 0))))
    return K
def gait(I, two, T, run, y=STYLE['Skeleton']):   # siklus: telapak kanan mendarat di fase 0, kiri di 0,5
    v = REF['Chase' if run else 'Walk']; duty = .36 if run else .58; L = min(v * duty * T, 1.95); up = (.62 if run else .24) * y['lift']; n = 16; K = []; ih, ic = A(*I['hip']), A(*I['chest']); lean = (-13 if run else -6) + y['lean']; arm = (.6 if run else .36) * y['swing']; X = J['RightUpperLeg'][2][0]
    def foot(ph, x):
        ph %= 1
        if ph < duty: u = ph / duty; roll = max(0, (u - .72) / .28); return (x, -L * .46 + L * u, 0, .1 * roll, (1 - u * 5) * 9 if u < .2 else -26 * roll)
        u = (ph - duty) / (1 - duty); s = u * u * (3 - 2 * u); lift = up * np.sin(np.pi * min(u * 1.12, 1)) ** .9 if u < .893 else 0
        return (x, L * .54 - L * s, 0, .1 * (1 - u) + lift, -26 * (1 - u) - lift * (62 if run else 45) * (1 - s) + 9 * s)
    for i in range(n + 1):
        f = i / n; c, s2 = np.cos(2 * np.pi * f), np.cos(4 * np.pi * (f - .1)); yaw = 7 * c; cy = -(18 if run else 12) * c; side = y['sway'] * np.cos(2 * np.pi * (f - duty / 2)); d = (I['d'][0] + yaw + cy, max(I['d'][1] + 2.5 * np.cos(4 * np.pi * (f - .2)), -60)); edge = I['edge'] and (I['edge'][0] + yaw + cy, I['edge'][1])
        r = (0, 0, min(arm * .2 * c, 0)) if two else (0, 0, arm * .55 * c); K.append((T * f, P(I, calm=False, pel=(side, (-.13 if run else -.06) - (.07 if run else .035) * s2, 0), hip=(lean * .4, ih[1] + yaw, -y['roll'] * np.cos(2 * np.pi * (f - duty / 2))), chest=(lean * .6 - 1.5 * s2, ic[1] + cy, y['roll'] * np.cos(2 * np.pi * (f - duty / 2))), head=(-3 + s2, 0),
            rh=tuple(A(*I['rh']) + A(0, 0, r[2] - (.08 if two else 0))), lh=tuple(A(*I['lh']) + A(0, abs(c) * arm * .25, -arm * c)), d=d, edge=edge, rf=foot(f, X), lf=foot(f + .5, -X), **({} if two else dict(rel=(.15, -.4, 1), lel=(-.15, -.4, 1))))))
    return K
def reel(e):   # semua klip satu musuh: nama -> (kunci, berulang, bagian yang digerakkan)
    S = load(e); I = S['Idle']; h = HIT[e]; two = I['grip'] is not None; heavy = e in ('BoneWarden', 'BarnacledDrowned', 'TideWarden', 'BroadsideCaptain', 'AbyssalDrowned'); sp = species(e); y = STYLE[sp]; o = dict(Idle=(idle(I, 3.4 if heavy else 2.8), 1), Walk=(gait(I, two, .62, 0, y), 1), Chase=(gait(I, two, .5, 1, y), 1))
    for n in ('Attack1', 'Attack2', 'Attack3'):
        if n + '_Hit' in S: o[n] = (attack(I, h, S[n + '_Windup'], S[n + '_Hit'], S[n + '_End'], heavy=S[n + '_Hit']['slam'] or heavy and e != 'AbyssalDrowned'), 0)
    if 'Aim' in S:
        o['Bash'] = (attack(I, h, S['Bash_Windup'], S['Bash_Hit'], S['Bash_Hit']), 0); A_ = S['Aim']; sway = lambda y: P(A_, chest=(A_['chest'][0] + y, A_['chest'][1], A_['chest'][2]))
        o['Aim'] = ([(0, A_), (.7, sway(.8)), (1.4, A_), (2.1, sway(-.6)), (2.8, A_)], 1); o['Shoot'] = ([(0, A_), (.06, S['Shoot']), (.16, S['Shoot']), (.5, A_)], 0)
        if 'Shoot2' in S: o['Shoot2'] = ([(0, A_), (.06, S['Shoot2']), (.16, S['Shoot2']), (.5, A_)], 0)
        R = S['Reload']; pull = P(R, grip=R['grip'] - .45) if R['grip'] is not None else P(R, lh=(R['lh'][0], R['lh'][1] - .35, R['lh'][2] + .3)); o['Reload'] = ([(0, A_), (.2, P(mixp(A_, R, .4), **dict(rh=(.42, -.7, -1.2) if 'Crossbow' in ENEMIES[e][1] else (.5, -.75, -1.35)))), (.45, R), (.8, pull), (1.1, R), (1.45, pull), (1.75, R), (2.2, A_)], 0)
    if 'Harpoon' in ENEMIES[e][1] or 'Trident' in ENEMIES[e][1]:   # dilempar: ayunan ke depan, lalu tangan kosong mengambil yang baru dari balik bahu
        T_ = S['Shoot']; low = P(T_, chest=(-12, 24, 0), rh=(.9, -.9, -1.2), d=(10, -30)); o['Shoot'] = ([(0, A_), (.09, T_), (.2, low), (.34, low), (.6, P(R, chest=(-2, -8, 0)))], 0)
        reach = P(R, rh=(R['rh'][0], R['rh'][1] + .1, R['rh'][2] + .12)); o['Reload'] = ([(0, low), (.45, P(mixp(low, R, .5), rh=(1.75, -.7, -.6))), (.9, R), (1.2, reach), (1.55, R), (2.2, A_)], 0)
    o['Hit'] = ([(0, I), (.09, S['Hit']), (.16, S['Hit']), (.4, I)], 0); o['Stagger'] = ([(0, I), (.16, S['Stagger']), (.4, P(S['Stagger'], head=(4, 0))), (.8, I)], 0)
    K = P(S['Rise_1'], head=(-24, 6), d=(S['Rise_1']['d'][0], S['Rise_1']['d'][1] + (16 if heavy else 0)))
    o['Death'] = ([(0, I), (.3, S['Death_1']), (.62, K), (1.05, S['Death_2']), (1.3, S['Death_2'])], 0); o['Rise'] = ([(0, S['Death_2']), (.15, S['Death_2']), (.65, S['Rise_1']), (1.0, S['Rise_2']), (1.35, I)], 0)
    if 'Bomb' in S:   # Raiders: berlutut, membanting bom asap, hilang di balik asapnya. Muncul = berdiri dari berlutut
        B, D = S['Bomb'], S['Death_2']; o['Death'] = ([(0, I), (.28, S['Death_1']), (.52, B), (.64, B), (.76, D), (1.3, D)], 0); o['Rise'] = ([(0, S['Rise_1']), (.3, S['Rise_1']), (.8, S['Rise_2']), (1.35, I)], 0)
    return o
UPPER = {'UpperTorso', 'Head', *(s + p for s in ('Left', 'Right') for p in ('UpperArm', 'LowerArm', 'Hand'))}
KIDS = {}
kit.use('Skeleton')
for _n, (_, _p, _a) in J.items(): KIDS.setdefault(_p, []).append(_n)   # susunan sendi sama di semua musuh
def rbxmx(name, F, loop, k, only, path):
    uid = [0]; tr = lambda v: np.block([[np.eye(3), A(*v)[:, None]], [np.zeros((1, 3)), 1]])
    def item(c, props, kids=''): uid[0] += 1; return f'<Item class="{c}" referent="R{uid[0]}"><Properties>{props}</Properties>{kids}</Item>'
    def pose(W, n):
        if n == 'HumanoidRootPart': M, on = np.eye(4), 0
        else: a = J[n][2]; M = tr(-A(*a)) @ np.linalg.inv(W[J[n][1]]) @ W[n] @ tr(a); on = int(not only or n in only)
        M = M if on else np.eye(4); cf = ''.join(f'<{t}>{v:.5g}</{t}>' for t, v in zip(('X', 'Y', 'Z', *(f'R{i}{j}' for i in range(3) for j in range(3))), (*(M[:3, 3] * k), *M[:3, :3].ravel())))
        return item('Pose', f'<string name="Name">{n}</string><CoordinateFrame name="CFrame">{cf}</CoordinateFrame><token name="EasingStyle">0</token><token name="EasingDirection">0</token><float name="Weight">{on}</float>', ''.join(pose(W, c) for c in KIDS.get(n, [])))
    body = ''.join(item('Keyframe', f'<string name="Name">Keyframe</string><float name="Time">{t:.5f}</float>', pose(W, 'HumanoidRootPart')) for t, W in F)
    os.makedirs(os.path.dirname(path), exist_ok=True); open(path, 'w').write(f'<roblox version="4">{item("KeyframeSequence", f"""<string name="Name">{name}</string><bool name="Loop">{str(bool(loop)).lower()}</bool><token name="Priority">{0 if loop else 2}</token>""", body)}</roblox>')
def tidy(e, o):   # badan balok: pose lewat (pedang dua tangan ditegakkan) ikut diselaraskan seperti pose kunci
    ang = lambda v: (float(np.degrees(np.arctan2(-v[0], -v[2]))), float(np.degrees(np.arcsin(np.clip(v[1], -1, 1))))); poses = {}
    for n, (K, _) in o.items():
        for i, (t, p) in enumerate(K):
            if '_R' in p: R = p['_R']; poses[f'~{n}_{i}'] = {**{c: tuple(map(float, v)) if isinstance(v, tuple) else v for c, v in p.items() if c != '_R'}, 'd': ang(-R[:, 2]), 'edge': ang(-R[:, 1]), 'calm': False, 'slam': False}
    if poses:
        import solid
        for q, p in solid.refine(e, poses).items(): n, i = q[1:].rsplit('_', 1); o[n][0][int(i)] = (o[n][0][int(i)][0], p)
    return o
def run(e):
    k = json.load(open(f'{MODELS}/{ENEMIES[e][0]}.json'))['k']; os.makedirs(f'{HERE}/clips/{e}', exist_ok=True)
    for n, (K, loop) in (tidy(e, reel(e)) if kit.use(e) or kit.BLOCKY else reel(e)).items():
        R = make(K, loop, e); R = settle(R, [q for q in J if 'Right' in q and 'Leg' not in q] if n.startswith('Attack') or n == 'Bash' else ()) if kit.BLOCKY and n != 'Shoot' else R; R = afloat(e, R) if kit.BLOCKY and n in ('Death', 'Rise') else R; F = [(i / FPS if i < len(R) - 1 else K[-1][0], W) for i, (W, G, info) in enumerate(R)]
        worst = {}
        for i, (W, G, info) in enumerate(R):
            for s in ('Right', 'Left'):
                for c, v in ((s + ' lengan lepas', info[s]['lepas']), (s + ' kaki lepas', info[s + 'Leg']['lepas'])): worst[c] = max(worst.get(c, (0, 0)), (v, i / FPS))
        ang = lambda a, b: np.degrees(np.arccos(np.clip((np.trace(a[:3, :3].T @ b[:3, :3]) - 1) / 2, -1, 1))); V = {p: np.array([ang(a[1][p], b[1][p]) for a, b in zip(F, F[1:])]) for p in J}; jerk = max((float(np.abs(np.diff(v)).max()) if len(v) > 1 else 0, p, int(np.abs(np.diff(v)).argmax()) / FPS) for p, v in V.items())
        hits = {}
        if kit.BLOCKY:
            import solid
            for i, (W, G, _) in enumerate(R):
                for q, v in solid.depth(e, W, G, kit.off(W)).items():
                    if n in ('Shoot', 'Reload') and 'senjata' in q and ('Harpoon' in ENEMIES[e][1] or 'Trident' in ENEMIES[e][1]): continue   # senjatanya sudah terlempar
                    if v > (.2 if 'senjata' in q else .32): a = hits.setdefault(q, [0, 0, 0]); a[2] += 1; a[:2] = max(a[:2], [v, i / FPS])
        lim = .75 if kit.BLOCKY else .5; bad = [f'{c} {v:.2f}@{t:.2f}' for c, (v, t) in worst.items() if v > (lim if 'lengan' in c else .3)] + ([f'sentak {jerk[0]:.0f} {jerk[1]}@{jerk[2]:.2f}'] if jerk[0] > 45 else []) + [f'tembus {q} {v:.2f}@{t:.2f} ({c}f)' for q, (v, t, c) in hits.items()]; print(('ok      ' if not bad else 'PERIKSA ') + f'{e}/{n}', *bad)
        json.dump([dict(t=round(t, 4), W={p: np.round(W[p], 4).tolist() for p in J}, G=np.round(G, 4).tolist(), GL=np.round(kit.off(W), 4).tolist()) for (t, W), (_, G, _) in zip(F, R)], open(f'{HERE}/clips/{e}/{n}.json', 'w')); rbxmx(f'{e}_{n}', F, loop, k, UPPER if n in ('Hit', 'Reload') else None, f'{OUT}/{e}_{n}.rbxmx')
def bundle(*only, n=2):   # semua klip jadi n berkas model: diunggah sekali, lalu tiap klip dijadikan aset Animation dari dalam Studio (upload.luau)
    fs = sorted(f for f in os.listdir(OUT) if f.endswith('.rbxmx') and not f.startswith('_') and (not only or f.split('_')[0] in only))
    for i in range(n):
        body = ''.join(open(f'{OUT}/{f}').read().replace('<roblox version="4">', '').replace('</roblox>', '').replace('referent="R', f'referent="K{j}_') for j, f in enumerate(fs[i::n])); open(f'{OUT}/_bundle{i + 1}.rbxmx', 'w').write(f'<roblox version="4"><Item class="Folder" referent="F"><Properties><string name="Name">EnemyClips{i + 1}</string></Properties>{body}</Item></roblox>')
if __name__ == '__main__' and sys.argv[1:2] == ['bundle']: bundle(*sys.argv[2:], n=3 if len(sys.argv) > 9 else 2)   # bundle [EnemyId ...] = hanya musuh itu
elif __name__ == '__main__': [run(e) for e in (sys.argv[1:] or ENEMIES)]
