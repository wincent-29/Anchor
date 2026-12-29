# Animasi Blunderbuss tanpa Blender: pose kunci badan + letak senapan -> klip (2026-12-30, menggantikan versi lama & stage/clips/LongGun/Blunderbuss*).
#   python blunderbuss_moves.py [Klip ...]   -> ../Blunderbuss<Klip>.json + .rbxmx.   Lengan dihitung soft_hands.py: tangan lurus menyusul kayu, pergelangan 0.
# Pose (derajat & stud, sumbu Roblox: x kanan, y atas, -z depan):
#   pel (geser pinggul)  hip, chest, head = (pitch, yaw, roll) terhadap DUNIA; yaw + = kiri, pitch - = condong ke depan
#   lean, hlean = condong tambahan dada & pinggul terhadap DUNIA (- = ke depan, + = ke belakang) walau badan menyerong
#   rf, lf = telapak (x, y, z, yaw, pitch)   gun = letak genggaman kanan di ruang dada   aim = (yaw, pitch, roll) laras terhadap DUNIA
#   grip = jarak tangan kiri di depan tangan kanan   two = 1 memegang kayu, 0 = tangan kiri di `lh` (ruang dada), atau di mulut corong bila muzzle = 1 (gap = stud di depannya)
import json, os, sys
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as R
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import clip_io, soft_hands as soft
from pose_kit import leg
from r15 import J, HIP_Y, SIZE, step, eul
FPS = 60; OFF = np.array([0, -.158, 0]); ARMS = ('UpperTorso', 'Head', *(s + p for s in ('Left', 'Right') for p in ('UpperArm', 'LowerArm', 'Hand')), 'Handle')
P = lambda b, **k: {**b, **k}
# Diam: menyilang rendah di depan perut, moncong ke kiri atas (Ref_Blunderbuss 1)
IDLE = dict(pel=(.04, -.07, 0), hip=(0, -5, 0), chest=(-2, -16, 0), head=(-2, 0, 0), lean=0, hlean=0, rf=(.54, 0, .26, -22, 0), lf=(-.48, 0, -.26, 8, 0), gun=(1.13, -.69, -1.28), aim=(67, 24, 0), grip=1.72, two=1, lh=(-1.4, -.9, -.4), muzzle=0, gap=0)
# Bidik: popor di depan bahu kanan, laras lurus, bahu kiri maju
AIM = P(IDLE, pel=(.03, -.16, .02), hip=(0, -34, 0), chest=(0, -58, 0), head=(-1, -3, 0), lean=-4, hlean=-2, rf=(.6, 0, .78, -52, 0), lf=(-.5, 0, -.72, 6, 0), gun=(1.12, .2, -1.05), aim=(0, 0, 0), grip=1.6)
SHOT = P(AIM, pel=(.03, -.18, .16), chest=(0, -66, 0), head=(3, -5, 0), lean=9, hlean=3, gun=(1.12, .24, -.86), aim=(0, 21, 0))   # puncak sentakan
LOAD = P(IDLE, pel=(.04, -.08, 0), hip=(0, -10, 0), chest=(-4, -25.7, 0), head=(-6, 6, 0), gun=(1.59, -.99, -1.19), aim=(76.8, 31.6, 0), grip=1.75, two=0, muzzle=1)
# Powder Kick: popor dijepit di pinggang, condong maju, meledak, lalu terseret mundur sambil tetap berdiri
BRACE = P(AIM, pel=(.03, -.2, -.22), hip=(0, -32, 0), chest=(0, -52, 0), head=(-3, -3, 0), lean=-13, hlean=-5, rf=(.62, 0, .95, -54, 0), lf=(-.52, 0, -.85, 6, 0), gun=(1.25, -.42, -.68), aim=(0, -2, 0), grip=1.6)
BLAST = P(BRACE, pel=(.03, -.2, .3), chest=(0, -65, 0), head=(5, -6, 0), lean=14, hlean=6, gun=(1.28, -.26, -.51), aim=(0, 38.7, 0), grip=1.67)
SLIDE = P(BRACE, pel=(.03, -.17, .02), chest=(0, -54, 0), head=(-4, -3, 0), lean=-17, hlean=-6, rf=(.64, 0, 1.0, -56, 0), lf=(-.54, 0, -.95, 6, 11), aim=(0, 14, 0))
SHOW = dict(Idle=IDLE, Aim=AIM, Shot=SHOT, Load=LOAD, Brace=BRACE, Blast=BLAST, Slide=SLIDE)   # lembar pose (titik cek 2)
def body(v, fk=None):   # pose -> letak semua bagian kecuali lengan
    W = {}; h, c, d = (v[k] if np.shape(v[k]) == (3, 3) else eul(*v[k]) for k in ('hip', 'chest', 'head')); h, c = eul(float(v['hlean']), 0, 0) @ h, eul(float(v['lean']), 0, 0) @ c; W['LowerTorso'] = step((np.eye(3), np.array([0, HIP_Y, 0])), 'LowerTorso', h, np.array(v['pel'], float)); W['UpperTorso'] = U = step(W['LowerTorso'], 'UpperTorso', h.T @ c); W['Head'] = step(U, 'Head', c.T @ d)
    if fk is not None:
        from gait import joints
        for s in ('Right', 'Left'):
            w = W['LowerTorso']; th, kn, ft = fk[s.lower()]
            for n, r in zip(('UpperLeg', 'LowerLeg', 'Foot'), joints(h, th, kn, ft, fk['wide'] * (1 if s == 'Right' else -1))): w = W[s + n] = step(w, s + n, r)
    else:
        for s, f in (('Right', v['rf']), ('Left', v['lf'])):
            a = np.radians(abs(f[4])); up = .262 * np.cos(a) + .5 * np.sin(a); pole = eul(0, f[3], 0) @ np.array([0, .15, -1.]); _, q, _ = leg(W['LowerTorso'], s, np.array([f[0], f[1] + up, f[2]]), eul(f[4], f[3], 0), pole / np.linalg.norm(pole))
            for n, x in zip(('UpperLeg', 'LowerLeg', 'Foot'), q): W[s + n] = x
    r = eul(v['aim'][1], v['aim'][0], v['aim'][2]); g = U[1] + U[0] @ np.array(v['gun'], float); W['Weapon'] = r, g - r @ OFF
    on = g - r[:, 2] * v['grip'] - r @ OFF; k = float(v['two']); m = float(v['muzzle']); free = (U[1] + U[0] @ np.array(v['lh'], float)) * (1 - m) + (g + r @ np.array([-.1, .05, -3.95 - float(v['gap'])])) * m; W['LeftHand'] = np.eye(3), on * k + free * (1 - k); W['RightHand'] = r, W['Weapon'][1]
    return {n: np.c_[a, b] for n, (a, b) in W.items()}
def between(K, t):   # K = [(detik, pose)]; tiap besaran lewat kurva yang tidak pernah melampaui kuncinya. Kunci boleh hanya berisi sebagian besaran
    o = {}
    for n in K[0][1]:
        k = [(a, np.atleast_1d(np.array(p[n], float))) for a, p in K if n in p]; x = [a for a, _ in k]; y = np.array([b for _, b in k]); v = y[0] if len(x) == 1 else PchipInterpolator(x, y)(np.clip(t, x[0], x[-1])); o[n] = float(v[0]) if len(v) == 1 else v
    return o
def frames(K, end, warp=None):
    F = []
    for i in range(round(end * FPS) + 1):
        t = i / FPS; v = between(K, t); fk = warp(t, v) if warp else None; F.append(dict(t=round(t, 4), two=float(v['two']), pelvis=[float(x) for x in v['pel']], W=body(v, fk)))
    return F
def finish(name, F, loop, ends={}, home=None, prio=None, only=None):   # lengan, lalu simpan
    gap, path = soft.run(name, F, ends, home); I = np.eye(3); G = [dict(f, W={n: (m[:, :3], m[:, 3]) for n, m in f['W'].items()}) for f in F]
    for f in G: f['T'] = {n: (f['W'][J[n][0]][0] if J[n][0] in f['W'] else I).T @ f['W'][n][0] for n in J}
    keep(name, G, loop, gap, prio, only); return path, G
def keep(name, G, loop, gap=None, prio=None, only=None):
    clip_io.save(name, G, loop, None, prio, SIZE, gap); p = f'{HERE}/../{name}.json'; d = json.load(open(p)); d['locked'] = True; clip_io.put(p, json.dumps(d))
    if only: clip_io.save(name, G, loop, only, prio, SIZE, gap)

def poses():   # tiap pose kunci satu berkas sementara (dihitung sendiri-sendiri), untuk pose_views / pose_check
    import tempfile; out = {}
    for k, v in SHOW.items():
        F = [dict(t=t, two=1., pelvis=[float(x) for x in v['pel']], W=body(P(v, two=v['two']))) for t in (0, 1 / 60, 2 / 60)]
        for f in F: f['two'] = 1. if v['two'] else 0.
        if not v['two']: held = body(P(v, two=1)); [f.update(two=0.) for f in F]
        n = 'Blunderbuss' + k + ('' if k == 'Idle' else 'Pose'); f0 = [dict(f) for f in F]; f0 = f0 if v['two'] else [dict(f0[0], two=1., W={k_: m.copy() for k_, m in held.items()})] + f0   # bingkai pertama memegang kayu: dibutuhkan pengukur jarak tangan
        soft.run('BlunderbussPose' + k if k != 'Idle' else n, f0); F = f0[-3:]
        p = f'{tempfile.gettempdir()}/{n}.json'; json.dump(dict(name=n, fps=60, size=SIZE, locked=True, frames=[dict(f, W={a: np.round(m, 4).tolist() for a, m in f['W'].items()}) for f in F]), open(p, 'w')); out[k] = p
    return out
# ===== Klip =====
AIR = P(AIM, hip=(0, 0, 0), chest=(0, -62, 0), hlean=0, gun=(1.24, 0, -1.14), grip=1.45, rf=IDLE['rf'], lf=IDLE['lf'], pel=IDLE['pel'])   # membidik sambil terangkat: hanya badan atas, pinggulnya lurus
MOVE = dict(Walk=dict(sway=.45, gun=(0, 0, 0), aim=(0, 0, 0)), Sprint=dict(sway=.4, gun=(.05, .15, -.02), aim=(-4.6, 6.6, 0)))   # sway = bagian ayunan dada; gun/aim = beda dari pose diam
def breathe(T=3.2, amp=1.2):
    def f(t, v): b = np.sin(2 * np.pi * t / T); v['lean'] = v['lean'] + amp * b; v['pel'] = v['pel'] + np.array([0, .018 * b, 0]); v['gun'] = v['gun'] + np.array([0, .02 * b, 0])
    return f
def stride(kind):
    from gait import gait_of
    g, m = gait_of(kind.lower()), MOVE[kind]
    def f(t, v):
        q = g.at(t); h = eul(*q['hip']); v['pel'], v['head'] = q['pel'], np.array([q['head'][0], q['head'][1] * m['sway'], 0]); v['chest'] = eul(0, IDLE['chest'][1], 0) @ h @ eul(*(q['wst'] * [1, m['sway'], 1])); v['hip'] = h
        v['gun'] = np.array(IDLE['gun']) + m['gun']; v['aim'] = np.array(IDLE['aim'], float) + m['aim']; return q
    return g.T, f
up = lambda f, y: (f[0], y, *f[2:])
mid = lambda a, b, y: tuple(((np.array(a) + np.array(b)) / 2 * [1, 0, 1, 1, 1] + [0, y, 0, 0, 0]).tolist())
# Tembak: meletus di 0,06; laras melompat 21 derajat, rata lagi di +-0,34; isi ulang 0,58-1,0; siaga 1,24 (AimAt 1,15 di Config)
SHOOT = [(0, P(AIM, muzzle=1, gap=-2.35)), (.06, P(AIM, lean=-5, muzzle=1, gap=-2.35)), (.1, P(SHOT, muzzle=1, gap=-2.35)), (.17, P(SHOT, aim=(0, 18, 0), muzzle=1, gap=-2.35)), (.34, P(AIM, pel=(.03, -.15, .06), lean=0, gun=(1.12, .12, -1.0), aim=(3, 2, 0), muzzle=1, gap=-2.35)), (.38, dict(two=1, muzzle=1, gap=-2.35)),
    (.44, dict(rf=mid(AIM['rf'], IDLE['rf'], .12), lf=AIM['lf'])), (.46, dict(two=0, gap=-1.9, gun=(1.3, -.5, -1.35), aim=(35, 14, 0), chest=(-3, -42, 0))), (.5, dict(lf=mid(AIM['lf'], IDLE['lf'], .12), rf=IDLE['rf'])), (.6, P(LOAD, gap=.3)), (.74, P(LOAD, gap=.02, aim=(76.8, 30, 0))), (.84, P(LOAD, gap=.02, aim=(76.8, 34.5, 0), gun=(1.59, -.93, -1.19))),
    (.9, P(LOAD, gap=.04, aim=(76.8, 30.5, 0), gun=(1.59, -1.02, -1.19))), (.98, P(LOAD, gap=.1)), (1.08, dict(gun=(1.35, -.8, -1.4), aim=(71, 27, 0), chest=(-3, -20, 0))), (1.13, dict(two=0, muzzle=1, gap=-2.1)), (1.2, dict(two=1, muzzle=1, gap=-2.23)), (1.24, P(IDLE, muzzle=1, gap=-2.23)), (1.5, P(IDLE, muzzle=1, gap=-2.23))]
# Powder Kick: ancang-ancang 0-0,34, meletus 0,34, terseret sampai 0,94, siaga 1,28. Badan tegak terus
KICK = [(0, IDLE), (.07, dict(lf=mid(IDLE['lf'], BRACE['lf'], .16), rf=IDLE['rf'])), (.11, dict(gun=(1.11, -.46, -1.25), aim=(38, 10.6, 0), grip=1.65, chest=(-2, -34, 0))), (.15, dict(rf=mid(IDLE['rf'], BRACE['rf'], .12), lf=BRACE['lf'])), (.22, P(BRACE, lean=-9, pel=(.03, -.17, -.12))), (.34, BRACE), (.39, BLAST), (.48, P(BLAST, aim=(0, 33, 0), lean=11)),
    (.68, SLIDE), (.92, P(SLIDE, lean=-13, aim=(0, 9, 0))), (1.02, dict(rf=mid(SLIDE['rf'], IDLE['rf'], .12), lf=SLIDE['lf'])), (1.07, dict(gun=(1.16, -.54, -1.38), aim=(38, 11.4, 0), grip=1.75, chest=(-2, -36.5, 0))), (1.12, dict(lf=mid(SLIDE['lf'], IDLE['lf'], .12), rf=IDLE['rf'])), (1.28, IDLE), (1.35, IDLE)]
def hold(name, pose, loop, only=None, prio=None):   # pose yang hanya bernapas: lengannya dihitung sekali
    T = 3.2; one = frames([(0, pose), (.05, pose)], .05); at = (soft.run(name + 'Pose', one)[1])[0]; F = frames([(0, pose), (T, pose)], T, breathe(T)); finish(name, F, loop, home=at, only=only, prio=prio); return at
def build(want):
    ok = lambda n: not want or n in want
    F = frames([(0, IDLE), (3.2, IDLE)], 3.2, breathe()); path, G = finish('BlunderbussIdle', F, True); home = path[0]; keep('BlunderbussAir', G, True, only=ARMS); os.remove(f'{HERE}/../BlunderbussAir.json')
    for k in ('Walk', 'Sprint'):
        if ok(k): T, w = stride(k); finish('Blunderbuss' + k, frames([(0, IDLE), (T, IDLE)], T, w), True, home=home)
    if ok('Aim') or ok('Shoot'): aim = hold('BlunderbussAim', AIM, True, prio=3)
    if ok('AimWalk'): hold('BlunderbussAimWalk', AIR, True, ARMS, 3)
    if ok('Shoot'): finish('BlunderbussShoot_v7', frames(SHOOT, 1.5), False, {0: aim, 90: home})
    if ok('PowderKick'): finish('BlunderbussPowderKick_v7', frames(KICK, 1.35), False, {0: home, 81: home})
if __name__ == '__main__':
    if sys.argv[1:2] == ['pose']: print(json.dumps(poses()))
    else: build(sys.argv[1:])
