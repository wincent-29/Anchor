# Animasi Active Skill Cutlass Tier 3 (tahan -> terjang -> tusuk -> pulih). Jalankan: python cutlass_lunge.py
# Hasil: ../CutlassLunge.json (rotasi sendi per frame untuk KeyframeSequence + matriks dunia untuk pratinjau Blender).
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from r15 import *

FPS = 60
BEAT = dict(ChargeStart=.20, Charged=.85, Release=.95, Hit=1.16, HitStopEnd=1.22, Recover=1.50, End=2.0)
DASH = 16.0  # stud; di game digerakkan kode, animasinya sendiri diam di tempat
# Tiap pose: pelvis = geser (x, y, z), hip/waist = (condong, putar, miring) derajat, hand/blade/foot relatif HumanoidRootPart (y dari tanah)
idle = dict(pelvis=(0, -.06, 0), hip=(0, -8, 0), waist=(-3, -4, 0), rh=(1.55, 2.25, -.55), blade=(-.15, .45, -1), lh=(-1.6, 2.3, -.2),
            rf=(.6, 0, .25, 0, -15), lf=(-.55, 0, -.2, 0, 5), head=(0, 0))
coil = dict(pelvis=(.05, -.5, .45), hip=(-8, -38, 0), waist=(-12, -26, 4), rh=(1.15, 2.75, 1.25), blade=(-.05, .1, -1), lh=(-.55, 3.35, -1.75),
            rf=(.75, 0, 1.15, 0, -50), lf=(-.45, 0, -.85, 0, 0), head=(-4, 0))
full = {**coil, 'pelvis': (.08, -.66, .6), 'waist': (-15, -32, 5), 'rh': (1.1, 2.6, 1.5), 'lh': (-.45, 3.2, -1.6)}
dip = {**full, 'pelvis': (.05, -.74, .35), 'hip': (-14, -34, 0), 'rh': (1.1, 2.5, 1.35)}
fly = dict(pelvis=(0, -.35, -.35), hip=(-30, 22, 0), waist=(-12, 24, -4), rh=(.6, 3.2, -3.1), blade=(0, .02, -1), lh=(-1.75, 2.75, 1.05),
           rf=(.5, .42, -1.35, 14, 0), lf=(-.5, .38, 1.55, -58, 10), head=(6, 0))
hit = dict(pelvis=(0, -.62, -.45), hip=(-20, 34, 0), waist=(-14, 30, -5), rh=(.45, 3.1, -3.3), blade=(0, -.02, -1), lh=(-1.7, 3.1, 1.15),
           rf=(.5, 0, -1.5, 0, 0), lf=(-.5, .12, .85, -38, 20), head=(4, 0))
push = {**hit, 'pelvis': (0, -.76, -.55), 'hip': (-24, 38, 0), 'waist': (-17, 34, -6), 'rh': (.4, 2.85, -3.4), 'blade': (0, -.1, -1)}
tired = dict(pelvis=(0, -.5, -.25), hip=(-16, 14, 0), waist=(-20, 8, 3), rh=(1.15, 1.75, -1.35), blade=(.25, -.45, -1), lh=(-1.45, 2.2, -.1),
             rf=(.55, 0, -1.1, 0, -5), lf=(-.55, 0, .65, 0, 15), head=(-12, 0))
out = lambda p: (lambda t: 1 - (1 - t) ** p)
inn = lambda p: (lambda t: t ** p)
smooth = lambda t: t * t * (3 - 2 * t)
back = lambda t: smooth(t) + .16 * np.sin(np.pi * t) * t  # lewat sedikit lalu kembali
B = BEAT
KEYS = [(0, idle, smooth), (B['ChargeStart'], idle, smooth), (.48, coil, back), (B['Charged'], full, smooth), (B['Release'], dip, smooth), (1.03, fly, smooth),
        (1.11, fly, smooth), (B['Hit'], hit, inn(2)), (B['HitStopEnd'], hit, smooth), (1.29, push, out(3)), (B['Recover'], tired, smooth), (1.64, tired, smooth), (B['End'], idle, smooth), (2.3, idle, smooth)]

def pose(t):
    for (a, p, _), (b, q, e) in zip(KEYS, KEYS[1:]):
        if t <= b + 1e-9:
            k = e((t - a) / (b - a)); v = {n: np.array(p[n], float) * (1 - k) + np.array(q[n], float) * k for n in p}; break
    if B['ChargeStart'] + .3 < t < B['Release']:                      # otot bergetar makin kuat selama ditahan
        g = (t - .5) / .45; v['rh'] += np.array([0, np.sin(t * 95), np.cos(t * 81)]) * .03 * g; v['waist'][2] += np.sin(t * 88) * .7 * g
    return v
def travel(t):
    if t <= B['Release'] + .01: return 0.
    if t <= B['Hit']: return DASH * .94 * (1 - (1 - (t - .96) / (B['Hit'] - .96)) ** 1.35)
    if t <= B['HitStopEnd']: return DASH * .94
    return DASH * (.94 + .06 * (1 - (1 - min((t - B['HitStopEnd']) / .22, 1)) ** 3))

frames, worst = [], {'tangan': 0, 'kaki': 0, 'telapak': 9}
gr, gl = np.array([0, 0, .25, .35, 0, 0, 0]), np.array([0, 0, -.25, .35, 0, 0, 0])
for i in range(int(2.3 * FPS) + 1):
    t = i / FPS; v = pose(t); root = (np.eye(3), np.array([0, HIP_Y, 0])); W, T = {}, {}
    hr = eul(*v['hip']); W['LowerTorso'] = step(root, 'LowerTorso', hr, v['pelvis']); T['LowerTorso'] = hr
    wr = eul(*v['waist']); W['UpperTorso'] = step(W['LowerTorso'], 'UpperTorso', wr); T['UpperTorso'] = wr
    look = eul(v['head'][0], v['head'][1], 0); half = R.from_matrix(W['UpperTorso'][0].T @ look).as_rotvec(); half *= min(1, np.radians(75) / (np.linalg.norm(half) + 1e-9))
    T['Head'] = rv(half); W['Head'] = step(W['UpperTorso'], 'Head', T['Head'])
    bl = v['blade'] / np.linalg.norm(v['blade'])
    for s, h, b in (('Right', v['rh'], bl), ('Left', v['lh'], None)):
        q, c, m = solve_arm(W['UpperTorso'], s, h, b, gr if s == 'Right' else gl)
        if s == 'Right': gr = q; worst['tangan'] = max(worst['tangan'], m)
        else: gl = q
        for n, w, r in zip(('UpperArm', 'LowerArm', 'Hand'), c, (rv(q[:3]), rv([q[3], 0, 0]), rv(q[4:]))): W[s + n], T[s + n] = w, r
    for s, f in (('Right', v['rf']), ('Left', v['lf'])):
        fr = eul(f[3], f[4], 0); ankle = np.array([f[0], f[1], f[2]]) + np.array([0, .262, 0]); pole = fr @ np.array([0, 0, -1.]); pole[1] = .15
        tr, c, m = solve_leg(W['LowerTorso'], s, ankle, fr, pole / np.linalg.norm(pole)); worst['kaki'] = max(worst['kaki'], m)
        for n, w, r in zip(('UpperLeg', 'LowerLeg', 'Foot'), c, tr): W[s + n], T[s + n] = w, r
        sx = np.array(SIZE[s + 'Foot']) / 2; low = min((c[2][1] + c[2][0] @ (sx * np.array(k)))[1] for k in ((a, -1, b) for a in (-1, 1) for b in (-1, 1))); worst['telapak'] = min(worst['telapak'], low)
    z = -travel(t)
    frames.append(dict(t=round(t, 4), travel=round(-z, 3), pelvis=[round(float(x), 4) for x in v['pelvis']],
                       T={n: [round(float(x), 5) for x in R.from_matrix(r).as_quat()] for n, r in T.items()},
                       W={n: [[round(float(x), 5) for x in (*w[0][k], w[1][k] + (z if k == 2 else 0))] for k in range(3)] for n, w in W.items()}))
jump = max(np.degrees((R.from_quat(a['T'][n]).inv() * R.from_quat(b['T'][n])).magnitude()) for a, b in zip(frames, frames[1:]) for n in a['T'])
print('meleset terjauh (stud):', {k: round(float(v), 3) for k, v in worst.items()}, '| putaran sendi terbesar per frame:', round(jump), 'derajat')
json.dump(dict(fps=FPS, beats=BEAT, dash=DASH, size=SIZE, frames=frames), open(f'{HERE}/../CutlassLunge.json', 'w'))
