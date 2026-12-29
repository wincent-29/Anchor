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
HIT = dict(Skeleton=.5, SkeletonGunner=.5, ArmoredSkeleton=.6, ArmoredSkeletonGunner=.5, FogCaptain=.5, FogCaptainArbalest=.5, BoneWarden=.85)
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
def make(keys, loop=False):   # keys = [(detik, pose)] -> daftar matriks bagian per bingkai
    T = np.array([t for t, _ in keys], float); C = [resolved(p) for _, p in keys]; end = T[-1]; n = round(end * FPS); F = []
    cur = {c: PchipInterpolator(T, np.stack([k[c] for k in C])) for c in ('pel', 'hip', 'chest', 'head', 'rh', 'lh', 'rel', 'lel')}; rq = {c: PchipInterpolator(T, quats([k[c] for k in C])) for c in ('wr', 'lr', 'hold')}
    two = np.array([k['grip'] is not None for k in C], float); g = [k['grip'] for k in C]; known = [x for x in g if x is not None] or [0]
    for i in range(len(g)): g[i] = g[i] if g[i] is not None else next((x for x in g[i::-1] if x is not None), known[0])
    grip = PchipInterpolator(T, g); mat = lambda q: Rot.from_quat(q).as_matrix()
    for i in range(n + 1):
        t = min(i / FPS, end); at = lambda c: cur[c](min(t + LEAD.get(c, 0) * min(1, t / .1), end)); feet = {}; s = min(int(np.searchsorted(T, t, 'right')) - 1, len(T) - 2); u = (t - T[s]) / (T[s + 1] - T[s])
        for f, a, b in (('rf', 0, .62), ('lf', .38, 1)):
            p, q = C[s][f], C[s + 1][f]; d = np.hypot(*(q - p)[:2]); other = np.hypot(*(C[s + 1]['lf' if f == 'rf' else 'rf'] - C[s]['lf' if f == 'rf' else 'rf'])[:2]); v = np.clip((u - a) / (b - a), 0, 1) if d > .1 and other > .1 else u
            v = v * v * (3 - 2 * v); feet[f] = p + (q - p) * v; feet[f][3] += min(.2, d * .45) * np.sin(np.pi * v) if max(p[3], q[3]) < .3 else 0
        cr = rot(*at('hip')) @ rot(*at('chest')); w = cr @ mat(rq['wr'](t)); free = cr @ mat(rq['lr'](t)); k = float(two[s] and two[s + 1])
        F.append(frame(dict(pel=at('pel'), hip=at('hip'), chest=at('chest'), head=at('head'), rh=at('rh'), lh=at('lh'), rel=at('rel'), lel=at('lel'), rf=feet['rf'], lf=feet['lf']), w, free, w @ mat(rq['hold'](t)), k, float(grip(t))))
    return F
def frame(p, w, free, held, k, grip):   # satu bingkai: arah kedua tangan sudah pasti
    q = P(**{c: tuple(map(float, v)) for c, v in p.items()}); cr = rot(*q['hip']) @ rot(*q['chest'])
    if not k: return solve(q, w, free)
    def at(g): q['lh'] = tuple(cr.T @ kit.held(w, g) + A(*q['rh'])); return solve(q, w, held)   # tangan kiri di batang
    r = at(grip); lo, hi = min(.45 / max(abs(grip), .45), 1), 1.
    if r[2]['Left']['lepas'] > .4:   # tidak sampai: tangan bergeser di batang mendekati tangan kanan
        for _ in range(7): m = (lo + hi) / 2; lo, hi = (m, hi) if at(grip * m)[2]['Left']['lepas'] < .4 else (lo, m)
        r = at(grip * lo)
    return r
# ---------- klip
def upright(I, X, rh=(.3, -.4, -2.), pitch=50):   # pedang dua tangan berpindah sisi: ditegakkan dulu supaya pangkal gagang tidak masuk dada
    a, b = (solve(q)[0]['RightHand'][:3, :3] for q in (I, X)); m = a @ Rot.from_rotvec(Rot.from_matrix(a.T @ b).as_rotvec() / 2).as_matrix(); d = -m[:, 2]; y = np.degrees(np.arctan2(-d[0], -d[2])); return {**mixp(I, X, .5), 'rh': rh, 'rel': X['rel'], 'lel': X['lel'], '_R': kit.arc(d, kit.way(np.clip(y, -40, 40), pitch)) @ m}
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
def gait(I, two, T, run):   # siklus: telapak kanan mendarat di fase 0, kiri di 0,5
    v = REF['Chase' if run else 'Walk']; duty = .36 if run else .58; L = min(v * duty * T, 1.95); up = .62 if run else .24; n = 16; K = []; ih, ic = A(*I['hip']), A(*I['chest']); lean = -13 if run else -6; arm = .6 if run else .36
    def foot(ph, x):
        ph %= 1
        if ph < duty: u = ph / duty; roll = max(0, (u - .72) / .28); return (x, -L * .46 + L * u, 0, .1 * roll, (1 - u * 5) * 9 if u < .2 else -26 * roll)
        u = (ph - duty) / (1 - duty); s = u * u * (3 - 2 * u); lift = up * np.sin(np.pi * min(u * 1.12, 1)) ** .9 if u < .893 else 0
        return (x, L * .54 - L * s, 0, .1 * (1 - u) + lift, -26 * (1 - u) - lift * (62 if run else 45) * (1 - s) + 9 * s)
    for i in range(n + 1):
        f = i / n; c, s2 = np.cos(2 * np.pi * f), np.cos(4 * np.pi * (f - .1)); yaw = 7 * c; cy = -(18 if run else 12) * c; side = .05 * np.cos(2 * np.pi * (f - duty / 2)); d = (I['d'][0] + yaw + cy, max(I['d'][1] + 2.5 * np.cos(4 * np.pi * (f - .2)), -60)); edge = I['edge'] and (I['edge'][0] + yaw + cy, I['edge'][1])
        r = (0, 0, min(arm * .2 * c, 0)) if two else (0, 0, arm * .55 * c); K.append((T * f, P(I, calm=False, pel=(side, (-.13 if run else -.06) - (.07 if run else .035) * s2, 0), hip=(lean * .4, ih[1] + yaw, -2 * np.cos(2 * np.pi * (f - duty / 2))), chest=(lean * .6 - 1.5 * s2, ic[1] + cy, 2 * np.cos(2 * np.pi * (f - duty / 2))), head=(-3 + s2, 0),
            rh=tuple(A(*I['rh']) + A(0, 0, r[2] - (.08 if two else 0))), lh=tuple(A(*I['lh']) + A(0, abs(c) * arm * .25, -arm * c)), d=d, edge=edge, rf=foot(f, .5), lf=foot(f + .5, -.5), **({} if two else dict(rel=(.15, -.4, 1), lel=(-.15, -.4, 1))))))
    return K
def reel(e):   # semua klip satu musuh: nama -> (kunci, berulang, bagian yang digerakkan)
    S = load(e); I = S['Idle']; h = HIT[e]; two = I['grip'] is not None; heavy = e == 'BoneWarden'; o = dict(Idle=(idle(I, 3.4 if heavy else 2.8), 1), Walk=(gait(I, two, .62, 0), 1), Chase=(gait(I, two, .5, 1), 1))
    for n in ('Attack1', 'Attack2', 'Attack3'):
        if n + '_Hit' in S: o[n] = (attack(I, h, S[n + '_Windup'], S[n + '_Hit'], S[n + '_End'], heavy=S[n + '_Hit']['slam'] or heavy), 0)
    if 'Aim' in S:
        o['Bash'] = (attack(I, h, S['Bash_Windup'], S['Bash_Hit'], S['Bash_Hit']), 0); A_ = S['Aim']; sway = lambda y: P(A_, chest=(A_['chest'][0] + y, A_['chest'][1], A_['chest'][2]))
        o['Aim'] = ([(0, A_), (.7, sway(.8)), (1.4, A_), (2.1, sway(-.6)), (2.8, A_)], 1); o['Shoot'] = ([(0, A_), (.06, S['Shoot']), (.16, S['Shoot']), (.5, A_)], 0)
        R = S['Reload']; pull = P(R, grip=R['grip'] - .45) if R['grip'] is not None else P(R, lh=(R['lh'][0], R['lh'][1] - .35, R['lh'][2] + .3)); o['Reload'] = ([(0, A_), (.2, P(mixp(A_, R, .4), **dict(rh=(.42, -.7, -1.2) if 'Crossbow' in ENEMIES[e][1] else (.5, -.75, -1.35)))), (.45, R), (.8, pull), (1.1, R), (1.45, pull), (1.75, R), (2.2, A_)], 0)
    o['Hit'] = ([(0, I), (.09, S['Hit']), (.16, S['Hit']), (.4, I)], 0); o['Stagger'] = ([(0, I), (.16, S['Stagger']), (.4, P(S['Stagger'], head=(4, 0))), (.8, I)], 0)
    K = P(S['Rise_1'], head=(-24, 6), d=(S['Rise_1']['d'][0], S['Rise_1']['d'][1] + (16 if heavy else 0)))
    o['Death'] = ([(0, I), (.3, S['Death_1']), (.62, K), (1.05, S['Death_2']), (1.3, S['Death_2'])], 0); o['Rise'] = ([(0, S['Death_2']), (.15, S['Death_2']), (.65, S['Rise_1']), (1.0, S['Rise_2']), (1.35, I)], 0); return o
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
def run(e):
    k = json.load(open(f'{MODELS}/{ENEMIES[e][0]}.json'))['k']; os.makedirs(f'{HERE}/clips/{e}', exist_ok=True)
    for n, (K, loop) in reel(e).items():
        R = make(K, loop); F = [(i / FPS if i < len(R) - 1 else K[-1][0], W) for i, (W, G, info) in enumerate(R)]
        worst = {}
        for i, (W, G, info) in enumerate(R):
            for s in ('Right', 'Left'):
                for c, v in ((s + ' lengan lepas', info[s]['lepas']), (s + ' kaki lepas', info[s + 'Leg']['lepas'])): worst[c] = max(worst.get(c, (0, 0)), (v, i / FPS))
        ang = lambda a, b: np.degrees(np.arccos(np.clip((np.trace(a[:3, :3].T @ b[:3, :3]) - 1) / 2, -1, 1))); V = {p: np.array([ang(a[1][p], b[1][p]) for a, b in zip(F, F[1:])]) for p in J}; jerk = max((float(np.abs(np.diff(v)).max()) if len(v) > 1 else 0, p, int(np.abs(np.diff(v)).argmax()) / FPS) for p, v in V.items())
        bad = [f'{c} {v:.2f}@{t:.2f}' for c, (v, t) in worst.items() if v > (.5 if 'lengan' in c else .3)] + ([f'sentak {jerk[0]:.0f} {jerk[1]}@{jerk[2]:.2f}'] if jerk[0] > 45 else []); print(('ok      ' if not bad else 'PERIKSA ') + f'{e}/{n}', *bad)
        json.dump([dict(t=round(t, 4), W={p: np.round(W[p], 4).tolist() for p in J}, G=np.round(G, 4).tolist(), GL=np.round(kit.off(W), 4).tolist()) for (t, W), (_, G, _) in zip(F, R)], open(f'{HERE}/clips/{e}/{n}.json', 'w')); rbxmx(f'{e}_{n}', F, loop, k, UPPER if n in ('Hit', 'Reload') else None, f'{OUT}/{e}_{n}.rbxmx')
def bundle(*only, n=2):   # semua klip jadi n berkas model: diunggah sekali, lalu tiap klip dijadikan aset Animation dari dalam Studio (upload.luau)
    fs = sorted(f for f in os.listdir(OUT) if f.endswith('.rbxmx') and not f.startswith('_') and (not only or f.split('_')[0] in only))
    for i in range(n):
        body = ''.join(open(f'{OUT}/{f}').read().replace('<roblox version="4">', '').replace('</roblox>', '').replace('referent="R', f'referent="K{j}_') for j, f in enumerate(fs[i::n])); open(f'{OUT}/_bundle{i + 1}.rbxmx', 'w').write(f'<roblox version="4"><Item class="Folder" referent="F"><Properties><string name="Name">EnemyClips{i + 1}</string></Properties>{body}</Item></roblox>')
if __name__ == '__main__' and sys.argv[1:2] == ['bundle']: bundle(*sys.argv[2:])   # bundle [EnemyId ...] = hanya musuh itu
elif __name__ == '__main__': [run(e) for e in (sys.argv[1:] or ENEMIES)]
