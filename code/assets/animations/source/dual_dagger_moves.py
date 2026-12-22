# Animasi final Dual Dagger: Idle, SlashR, SlashL, CrosscutVault, Pounce. Jalankan: python dual_dagger_moves.py [lembar.png]
# Hasil: ../DualDagger<Nama>.json + .rbxmx. Semua klip diam di tempat; maju/mundur = Motion di src/shared/Config/Moves/DualDagger.luau
# (angka BEAT di sini & di sana harus sama). Tinggi salto ada di animasi. Alat bersama: r15.py & animate.py.
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from animate import *
line = lambda t: t; A = lambda *v: np.array(v, float)

HOP, PIVOT, TIP = 2.7, A(0, 2.75, 0), 3.32        # tinggi salto, titik putarnya, jarak ujung bilah dari genggaman (stud)
BEATS = dict(
    Idle=dict(End=2.6), SlashR=dict(Wind=.19, Hit=.33, HitEnd=.40, Recover=.58, End=.85), SlashL=dict(Wind=.09, Hit=.26, HitEnd=.33, Recover=.52, End=.80),
    CrosscutVault=dict(Open=.22, Cross=.36, CrossEnd=.43, Launch=.50, Apex=.71, Land=.92, Ready=1.10, Expire=2.0, End=2.3),
    Pounce=dict(Dart=.11, Rip=.20, DashEnd=.34, Skid=.50, Rise=.74, End=1.06))

# Pose: rh/lh = letak genggaman, rb/lb = arah ujung bilah, flip = putaran salto (derajat, + = ke belakang); sisanya sama dengan cutlass_lunge.py.
def P(base=None, **k): return {**(base or {}), **k}
def mirror(p, **k):
    x = lambda v: (-v[0], *v[1:]); f = lambda v: (-v[0], v[1], v[2], v[3], -v[4]); y = lambda v: (v[0], -v[1], -v[2])
    return {**dict(pelvis=x(p['pelvis']), hip=y(p['hip']), waist=y(p['waist']), rh=x(p['lh']), lh=x(p['rh']), rb=x(p['lb']), lb=x(p['rb']), rf=f(p['lf']), lf=f(p['rf']), head=(p['head'][0], -p['head'][1]), flip=p['flip']), **k}
STAND = dict(pelvis=(0, 0, 0), hip=(0, 0, 0), rf=(.5, 0, 0, 0, 0), lf=(-.5, 0, 0, 0, 0), head=(0, 0), flip=(0,))
# Dari kamera belakang badan menutupi bilah yang menunjuk lurus ke depan, jadi saat siaga bilah dibuka ke luar.
idle = P(waist=(-5, -7, 0), rh=(1.95, 2.8, -.85), rb=(.42, .5, -.85), lh=(-1.8, 3.05, -1.15), lb=(-.42, .62, -.8), **STAND)
breath = P(idle, waist=(-3, -7, 0), rh=(1.98, 2.88, -.83), lh=(-1.83, 3.13, -1.12), rb=(.42, .54, -.85), lb=(-.42, .66, -.8))

# ---- serangan biasa: hanya badan atas (kaki tetap memakai animasi jalan). Tangan yang menunggu sudah terangkat untuk tebasan berikutnya.
windR = P(idle, waist=(1, -42, 4), rh=(2.05, 4.75, .55), rb=(.45, .95, .3), lh=(-1.35, 3.3, -1.45), lb=(-.35, .7, -.8))
hitR = P(idle, waist=(-14, 16, -3), rh=(1.0, 3.6, -1.95), rb=(-.12, .12, -1), lh=(-2.05, 3.4, -.1), lb=(-.6, .6, -.6))
endR = P(idle, waist=(-18, 42, -6), rh=(-.45, 2.75, -1.75), rb=(-.9, -.22, -.55), lh=(-2.2, 4.1, .55), lb=(-.6, .85, .1))
sinkR = P(endR, waist=(-15, 36, -5), rh=(-.2, 2.75, -1.8), rb=(-.75, -.1, -.75), lh=(-2.2, 3.7, .2), lb=(-.6, .75, -.35))
chainL = P(endR, waist=(-12, 40, -4), rh=(.35, 2.95, -1.85), rb=(-.35, .1, -1), lh=(-2.05, 4.75, .55), lb=(-.45, .95, .3))
hitL, endL, sinkL = mirror(hitR), mirror(endR), mirror(sinkR)
r, l = BEATS['SlashR'], BEATS['SlashL']
SLASHR = [(0, idle, smooth), (r['Wind'], windR, smooth), (r['Hit'], hitR, inn(1.7)), (r['HitEnd'], endR, line), (r['Recover'], sinkR, out(2)), (r['End'], idle, smooth)]
SLASHL = [(0, endR, smooth), (l['Wind'], chainL, smooth), (l['Hit'], hitL, inn(1.7)), (l['HitEnd'], endL, line), (l['Recover'], sinkL, out(2)), (l['End'], idle, smooth)]

# ---- Crosscut Vault: buka -> bilah menyilang X lalu ditarik turun -> salto -> jongkok siap (ditahan) -> berdiri bila tidak ditekan lagi
FEET = dict(rf=(.75, .2, .75, -32, -28), lf=(-.6, 0, -.6, 0, 6))
open_ = P(pelvis=(0, -.5, .2), hip=(2, 0, 0), waist=(10, 0, 0), rh=(2.55, 4.4, .05), rb=(.75, .8, .1), lh=(-2.55, 4.4, .05), lb=(-.75, .8, .1), head=(0, 0), flip=(0,), **FEET)
wide = P(open_, pelvis=(0, -.5, -.1), hip=(-8, 0, 0), waist=(0, 0, 0), rh=(1.95, 4.45, -1.35), rb=(.05, .85, -.6), lh=(-1.95, 4.3, -1.35), lb=(-.05, .85, -.6))
cross = P(open_, pelvis=(0, -.5, -.35), hip=(-16, 0, 0), waist=(-10, 0, 0), rh=(.72, 3.95, -2.2), rb=(-.72, .5, -.62), lh=(-.72, 3.65, -2.3), lb=(.72, .5, -.62))
crossEnd = P(cross, pelvis=(0, -.64, -.4), hip=(-20, 0, 0), waist=(-14, 0, 0), rh=(.62, 2.75, -2.2), rb=(-.85, -.18, -.62), lh=(-.62, 2.4, -2.2), lb=(.85, -.18, -.62))
launch = P(open_, pelvis=(0, -.05, .1), hip=(12, 0, 0), waist=(12, 0, 0), rh=(1.85, 3.55, -.7), rb=(.35, .6, -.75), lh=(-1.85, 3.45, -.7), lb=(-.35, .6, -.75), rf=(.6, .12, -.1, -34, -8), lf=(-.6, .12, -.35, -34, 8), head=(14, 0), flip=(14,))
tuck = P(open_, pelvis=(0, 0, 0), hip=(-10, 0, 0), waist=(-24, 0, 0), rh=(2.7, 3.6, -.75), rb=(1, .1, -.35), lh=(-2.7, 3.6, -.75), lb=(-1, .1, -.35), rf=(.55, 1.2, -.75, -25, 0), lf=(-.55, 1.2, -.75, -25, 0), head=(-20, 0), flip=(186,))
reach = P(tuck, waist=(-14, 0, 0), rf=(.7, .5, -.1, -14, -12), lf=(-.7, .5, -.6, -10, 8), rh=(2.65, 3.35, -.4), lh=(-2.65, 3.35, -.4), rb=(1, .3, -.1), lb=(-1, .3, -.1), flip=(300,))
LOW = dict(rf=(1.0, .3, 1.0, -44, -36), lf=(-.85, 0, -.75, 0, 12))
land = P(open_, pelvis=(0, -1.0, .1), hip=(-28, 0, 0), waist=(-14, 0, 0), rh=(2.5, 3.0, -.35), rb=(.85, .35, .1), lh=(-2.5, 3.0, -.35), lb=(-.85, .35, .1), flip=(360,), **LOW)
ready = P(land, pelvis=(0, -.9, .3), hip=(-32, 0, 0), waist=(-16, 0, 0), rh=(2.25, 2.5, -.15), rb=(.62, .34, -.78), lh=(-2.25, 2.5, -.15), lb=(-.62, .34, -.78))
sway = P(ready, pelvis=(0, -.96, .33), waist=(-18, 0, 0), rh=(2.27, 2.42, -.12), lh=(-2.27, 2.42, -.12))
stand = P(idle, flip=(360,))
v = BEATS['CrosscutVault']
VAULT = [(0, idle, smooth), (v['Open'], open_, smooth), (.30, wide, inn(1.5)), (v['Cross'], cross, line), (v['CrossEnd'], crossEnd, line), (v['Launch'], launch, smooth), (v['Apex'], tuck, line), (.83, reach, line), (v['Land'], land, line),
         (v['Ready'], ready, out(2)), (1.4, sway, smooth), (1.7, ready, smooth), (v['Expire'], sway, smooth), (v['End'], stand, smooth)]

# ---- Pounce: mulai dari pose siap -> badan hampir rata, dua ujung di depan -> bilah robek keluar -> meluncur berhenti
STRIDE = dict(rf=(.5, .75, 1.4, -62, 0), lf=(-.5, .4, 1.0, -50, 0))
R0 = P(ready, flip=(0,))
dart = P(R0, pelvis=(0, -.5, -.5), hip=(-46, 0, 0), waist=(-12, 0, 0), rh=(1.2, 3.25, -2.7), rb=(.22, .2, -1), lh=(-1.2, 3.25, -2.7), lb=(-.22, .2, -1), head=(4, 0), **STRIDE)
rip = P(dart, pelvis=(0, -.6, -.45), hip=(-40, 0, 0), waist=(-6, 0, 0), rh=(2.45, 3.1, -1.75), rb=(.95, .08, -.35), lh=(-2.45, 3.1, -1.75), lb=(-.95, .08, -.35))
stop = P(R0, pelvis=(0, -.92, -.15), hip=(-26, 0, 0), waist=(-8, 0, 0), rh=(2.55, 3.0, -.75), rb=(.95, .2, .15), lh=(-2.55, 3.0, -.75), lb=(-.95, .2, .15), head=(-4, 0), rf=(.9, .3, 1.15, -46, -20), lf=(-.75, 0, -1.1, 0, 5))
skid = P(stop, pelvis=(0, -1.0, -.05), waist=(-14, 0, 0), rh=(2.5, 2.7, -.65), lh=(-2.5, 2.7, -.65), rb=(.9, .15, -.15), lb=(-.9, .15, -.15), head=(-10, 0))
p = BEATS['Pounce']
POUNCE = [(0, R0, smooth), (.05, P(R0, pelvis=(0, -1.02, .38)), smooth), (p['Dart'], dart, inn(1.4)), (.14, dart, line), (p['Rip'], rip, line), (p['DashEnd'], stop, out(2)), (p['Skid'], skid, smooth), (p['Rise'], P(skid, waist=(-11, 0, 0), pelvis=(0, -.9, -.05)), smooth), (p['End'], idle, smooth)]

clamp = lambda x: max(0., min(1., x)); unit = lambda q: q / (np.linalg.norm(q) + 1e-12)
def hop(t): k = clamp((t - v['Launch']) / (v['Land'] - v['Launch'])); return HOP * 4 * k * (1 - k)

UP_ARM = {s: A(.501 * x, -.774, 0) for s, x in (('Right', 1), ('Left', -1))}; UL, FL = np.linalg.norm(UP_ARM['Right']), .807
def arm(torso, side, grip, blade, prev):
    """IK lengan pasti (bukan pencarian): telapak menghadap bahu, siku ke bawah-luar. Tangan & bilah tepat, dan pose yang sama selalu memberi hasil yang sama."""
    x = 1 if side == 'Right' else -1; b = unit(blade); S = torso[1] + torso[0] @ A(.972 * x, .598, 0)
    up = unit(unit(S - grip) + (0 if prev is None else .5 * prev)); up = unit(up - b * (up @ b)); H = np.stack([np.cross(up, -b), up, -b], 1); wrist = grip + up * .29
    d = wrist - S; D = np.linalg.norm(d); miss = max(0, D - (UL + FL) * .995); D = min(D, (UL + FL) * .995); D = max(D, .45); u = unit(d)
    pole = torso[0] @ A(.75 * x, -.75, .3); f = unit(pole - u * (pole @ u)); c = np.clip((UL ** 2 + D * D - FL ** 2) / (2 * UL * D), -1, 1); elbow = S + u * UL * c + f * UL * np.sqrt(1 - c * c)
    wr = S + u * D; e, fo = unit(elbow - S), unit(wr - elbow)
    a = unit(UP_ARM[side]); q = R.align_vectors([e], [a])[0].as_matrix(); k = R.from_rotvec                                    # putar lengan atas sampai siku menekuk ke depan (sumbu X)
    g = q.T @ fo; best = min((abs((k(a * w).as_matrix().T @ g)[0]) + (2 if (k(a * w).as_matrix().T @ g)[2] > .02 else 0) + .02 * abs(w), w) for w in np.linspace(-np.pi, np.pi, 181))[1]
    from scipy.optimize import minimize_scalar
    best = minimize_scalar(lambda w: (k(a * w).as_matrix().T @ g)[0] ** 2, bounds=(best - .035, best + .035), method='bounded').x
    U = q @ k(a * best).as_matrix(); y = -fo; xa = U[:, 0] - y * (U[:, 0] @ y); xa = unit(xa); Lw = np.stack([xa, y, np.cross(xa, y)], 1)
    T = (torso[0].T @ U, U.T @ Lw, Lw.T @ H); W = [torso]
    for n, r_ in zip(('UpperArm', 'LowerArm', 'Hand'), T): W.append(step(W[-1], side + n, r_))
    return T, W[1:], miss, up

def leg(pelvis, side, ankle, footrot, pole):   # seperti r15.solve_leg, tetapi lutut = engsel tetap sehingga tidak berbalik saat betis mendatar
    hip = pelvis[1] + pelvis[0] @ J[side + 'UpperLeg'][1]; a, b = .92, 1.009; d = ankle - hip; D = np.linalg.norm(d); miss = max(D - (a + b) * .999, 0); D = min(D, (a + b) * .999); u = unit(d); f = unit(pole - u * (pole @ u))
    c = (a * a + D * D - b * b) / (2 * a * D); knee = hip + u * a * c + f * a * np.sqrt(max(1 - c * c, 0)); foot = hip + u * D; x = np.cross(u, f)
    def fr(top, bot): y = unit(top - bot); return np.stack([x, y, np.cross(x, y)], 1)
    ul, ll = fr(hip, knee), fr(knee, foot); T = (pelvis[0].T @ ul, ul.T @ ll, ll.T @ footrot); W = [pelvis]
    for n, q in zip(('UpperLeg', 'LowerLeg', 'Foot'), T): W.append(step(W[-1], side + n, q))
    return T, W[1:], miss

SEG = [(.0, z) for z in np.linspace(-.8, -TIP, 14)]
def pierce(W):   # bagian bilah yang masuk ke badan (kecuali tangan & lengan bawahnya sendiri): (dalam, sisi, bagian)
    m = (0, '', '')
    for s in ('Right', 'Left'):
        r_, p_ = W[s + 'Hand']
        for y_ in (-.17, .17):
            for _, z in SEG:
                g = r_ @ A(0, -.158 + y_ * min(1, (z + TIP) / .8), z) + p_
                for n, (q, c) in W.items():
                    if n in (s + 'Hand', s + 'LowerArm'): continue
                    e = (np.array(SIZE[n]) / 2 - np.abs(q.T @ (g - c))).min(); m = max(m, (float(e), s, n))
    return m

UPPER = ['UpperTorso'] + [s + n for s in ('Right', 'Left') for n in ('UpperArm', 'LowerArm', 'Hand')]
def make(name, KEYS, hop=lambda t: 0, fast=(0, 9), only=None, loop=False):
    BEAT = BEATS[name]; frames = []; prev = dict(Right=None, Left=None); W0 = dict(tangan=0, kaki=0, telapak=9, betis=9, bilah_lantai=9); bad = {}
    for i in range(round(BEAT['End'] * FPS) + 1):
        t = i / FPS; k = blend(KEYS, min(t, BEAT['End'])); root = (np.eye(3), A(0, HIP_Y, 0)); W, T = {}, {}
        T['LowerTorso'] = eul(*k['hip']); W['LowerTorso'] = step(root, 'LowerTorso', T['LowerTorso'], k['pelvis'])
        T['UpperTorso'] = eul(*k['waist']); W['UpperTorso'] = step(W['LowerTorso'], 'UpperTorso', T['UpperTorso'])
        look = eul(k['head'][0], k['head'][1], 0); h = R.from_matrix(W['UpperTorso'][0].T @ look).as_rotvec(); h *= min(1, np.radians(75) / (np.linalg.norm(h) + 1e-9)); T['Head'] = rv(h); W['Head'] = step(W['UpperTorso'], 'Head', T['Head'])
        for s, g, b in (('Right', k['rh'], k['rb']), ('Left', k['lh'], k['lb'])):
            for _ in range(1 if prev[s] is not None else 12): tr, c, m, prev[s] = arm(W['UpperTorso'], s, g, b, prev[s])
            W0['tangan'] = max(W0['tangan'], m)
            if m > .1: print('   tangan kurang', s, round(t, 2), round(float(m), 2))
            for n, w, r_ in zip(('UpperArm', 'LowerArm', 'Hand'), c, tr): W[s + n], T[s + n] = w, r_
        for s, f in (('Right', k['rf']), ('Left', k['lf'])):
            fr = eul(f[3], f[4], 0); pole = eul(0, f[4], 0) @ A(0, .15, -1)
            tr, c, m = leg(W['LowerTorso'], s, A(f[0], f[1] + .262, f[2]), fr, unit(pole)); W0['kaki'] = max(W0['kaki'], m)
            for n, w, r_ in zip(('UpperLeg', 'LowerLeg', 'Foot'), c, tr): W[s + n], T[s + n] = w, r_
        F = eul(k['flip'][0], 0, 0); W = {n: (F @ r_, F @ (p_ - PIVOT) + PIVOT + A(0, hop(t), 0)) for n, (r_, p_) in W.items()}   # salto: seluruh pose diputar di tengah badan
        r_, p_ = W['LowerTorso']; _, c0, c1 = J['LowerTorso']; T['LowerTorso'] = r_; off = p_ - root[1] - c0 + r_ @ c1
        low = lambda n: float((W[n][1] - np.abs(W[n][0]) @ (np.array(SIZE[n]) / 2))[1])
        W0['telapak'] = min(W0['telapak'], low('RightFoot'), low('LeftFoot')); W0['betis'] = min(W0['betis'], low('RightLowerLeg'), low('LeftLowerLeg'))
        for s in ('Right', 'Left'): W0['bilah_lantai'] = min(W0['bilah_lantai'], float((W[s + 'Hand'][0] @ A(0, -.158, -TIP) + W[s + 'Hand'][1])[1]))
        e, s, n = pierce(W)
        if e > .04: bad.setdefault((s, n), []).append((round(t, 3), round(e, 2)))
        frames.append(dict(t=round(t, 4), travel=0, pelvis=[round(float(q), 4) for q in off], T={n: [round(float(q), 5) for q in R.from_matrix(r_).as_quat()] for n, r_ in T.items()},
                           W={n: [[round(float(q), 5) for q in (*w[0][j], w[1][j])] for j in range(3)] for n, w in W.items()}))
    j = sorted(((round(float(np.degrees((R.from_quat(a['T'][n]).inv() * R.from_quat(b['T'][n])).magnitude()))), n, b['t']) for a, b in zip(frames, frames[1:]) for n in a['T']), reverse=True)[:3]
    print(name, {q: round(float(z), 2) for q, z in W0.items()}, '| putaran per bingkai', j); [print('   MENEMBUS', a, b[0], '-', b[-1], len(b), 'bingkai, terdalam', max(q for _, q in b)) for a, b in bad.items()]
    json.dump(dict(name='DualDagger' + name, fps=FPS, beats=BEAT, dash=0, fast=list(fast), size=SIZE, frames=frames), open(f'{HERE}/../DualDagger{name}.json', 'w')); rbxmx(name, frames, fast, only, loop); return frames

KIDS = {'HumanoidRootPart': ['LowerTorso'], 'LowerTorso': ['UpperTorso', 'LeftUpperLeg', 'RightUpperLeg'], 'UpperTorso': ['Head', 'LeftUpperArm', 'RightUpperArm']}
for s in ('Left', 'Right'): KIDS.update({s + 'UpperArm': [s + 'LowerArm'], s + 'LowerArm': [s + 'Hand'], s + 'UpperLeg': [s + 'LowerLeg'], s + 'LowerLeg': [s + 'Foot']})
def rbxmx(name, frames, fast, only, loop):   # sama dengan to_rbxmx.py, ditambah Weight 0 untuk sendi di luar `only`
    uid = [0]
    def item(cls, props, kids=''): uid[0] += 1; return f'<Item class="{cls}" referent="R{uid[0]}"><Properties>{props}</Properties>{kids}</Item>'
    def pose(fr, part):
        root = part == 'HumanoidRootPart'; m = R.from_quat(fr['T'][part] if not root else [0, 0, 0, 1]).as_matrix().ravel(); pos = fr['pelvis'] if part == 'LowerTorso' else (0, 0, 0); w = 0 if root or (only and part not in only) else 1
        cf = ''.join(f'<{k}>{q:.5f}</{k}>' for k, q in zip(('X', 'Y', 'Z', *(f'R{i}{j}' for i in range(3) for j in range(3))), (*pos, *m)))
        return item('Pose', f'<string name="Name">{part}</string><CoordinateFrame name="CFrame">{cf}</CoordinateFrame><token name="EasingStyle">0</token><token name="EasingDirection">0</token><float name="Weight">{w}</float>', ''.join(pose(fr, k) for k in KIDS.get(part, [])))
    keep = [f for i, f in enumerate(frames) if i % (6 if loop else 2) == 0 or (fast[0] - .02 <= f['t'] <= fast[1] + .02 and not loop) or i == len(frames) - 1]
    body = ''.join(item('Keyframe', f'<string name="Name">Keyframe</string><float name="Time">{f["t"]:.5f}</float>', pose(f, 'HumanoidRootPart')) for f in keep)
    seq = item('KeyframeSequence', f'<string name="Name">DualDagger{name}</string><bool name="Loop">{"true" if loop else "false"}</bool><token name="Priority">{2 if loop else 4}</token>', body)
    open(f'{HERE}/../DualDagger{name}.rbxmx', 'w').write(f'<roblox version="4">{seq}</roblox>')

def sheet(path, clips, S=270):   # lembar bingkai untuk dicek mata: atas = samping-depan, bawah = kamera belakang
    from PIL import Image, ImageDraw
    cols = 12; im = Image.new('RGB', (cols * S, 2 * S * len(clips)), (40, 42, 52)); D = ImageDraw.Draw(im)
    def view(a, b): c, s_, d, e = np.cos(a), np.sin(a), np.cos(b), np.sin(b); return np.array([[1, 0, 0], [0, d, -e], [0, e, d]]) @ np.array([[c, 0, -s_], [0, 1, 0], [s_, 0, c]])
    for row, (F, ts) in enumerate(clips):
        for i, t in enumerate(ts):
            f = F[min(round(t * FPS), len(F) - 1)]
            for vi, cam in enumerate((view(math.pi - .95, .2), view(0, .35))):
                ox, oy = i * S + S / 2, (row * 2 + vi) * S + S - 42; faces = []
                def box(M_, h, colr):
                    for ax in range(3):
                        for sg in (-1, 1):
                            a, b = [q for q in range(3) if q != ax]; V_ = []
                            for m, n_ in ((-1, -1), (1, -1), (1, 1), (-1, 1)): q = np.zeros(3); q[ax] = sg; q[a] = m; q[b] = n_; V_.append(cam @ (M_[:, :3] @ (q * h) + M_[:, 3]))
                            V_ = np.array(V_); nn = cam @ (M_[:, ax] * sg)
                            if nn[2] > 0: faces.append((V_[:, 2].mean(), V_, .5 + .5 * max(0, nn @ A(-.3, .75, .55)), colr))
                for n_, m in f['W'].items(): box(np.array(m), np.array(SIZE[n_]) / 2, (225, 205, 180) if n_ == 'Head' else (130, 165, 235) if 'Right' in n_ else (215, 170, 130) if 'Left' in n_ else (190, 195, 205))
                for s_ in ('Right', 'Left'):
                    H = np.array(f['W'][s_ + 'Hand'])
                    for z0, z1, hh, w_, colr in ((-.6, -TIP * .5, .2, .06, (240, 245, 250)), (-TIP * .5, -TIP, .12, .05, (255, 255, 255)), (.9, -.6, .14, .12, (150, 90, 50)), (-.55, -.7, .5, .08, (225, 170, 60))): M_ = H.copy(); M_[:, 3] = H[:, :3] @ A(0, -.158, (z0 + z1) / 2) + H[:, 3]; box(M_, A(w_, hh, abs(z1 - z0) / 2), colr)
                for _, V_, L_, c_ in sorted(faces, key=lambda q: q[0]): D.polygon([(ox + q[0] * 25, oy - q[1] * 25) for q in V_], fill=tuple(int(q * L_) for q in c_), outline=(30, 32, 40))
            D.text((i * S + 6, row * 2 * S + 6), f'{t:.2f}', fill='yellow')
    im.save(path)
if __name__ == '__main__':
    import math
    i_ = make('Idle', [(0, idle, smooth), (1.3, breath, smooth), (2.6, idle, smooth)], only=UPPER, loop=True)
    a = make('SlashR', SLASHR, fast=(.15, .45), only=UPPER + ['Head']); b = make('SlashL', SLASHL, fast=(.05, .38), only=UPPER + ['Head'])
    c = make('CrosscutVault', VAULT, hop, fast=(.18, 1.0)); d = make('Pounce', POUNCE, fast=(0, .4))
    if len(sys.argv) > 1: sheet(sys.argv[1], [(a, (0, .1, .19, .25, .3, .33, .37, .4, .5, .6, .7, .85)), (b, (0, .05, .09, .17, .22, .26, .3, .33, .42, .52, .65, .8)), (c, (0, .22, .3, .36, .43, .5, .6, .71, .83, .92, 1.1, 2.4)), (d, (0, .05, .08, .11, .14, .17, .2, .27, .34, .5, .8, 1.06))])
