# Animasi Boarding Axe: 3 pukulan beruntun, Active Skill "Cleave Down", dan Idle memegang (hanya badan atas & tangan kanan).
#   python boarding_axe_moves.py [Nama ...] -> ../BoardingAxe<Nama>.json + .rbxmx + ../previews/BoardingAxe_sheet.png;  'check' = periksa saja
# Pose = format cutlass_lunge.py + `edge` = arah mata kapak (-Y tangan). Kapak perlu arah mata; solve_arm di r15.py hanya mengenal arah gagang.
import json, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from animate import *
import r15
HOLD = np.zeros(3)   # letak pusat genggam di tangan: tepat di tengah telapak supaya gagang benar-benar terbungkus (Cutlass: -0.158)
BLENDER = r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'

# Detik dari awal tiap klip. Lock = bidikan dikunci, Chain = pukulan berikutnya boleh mulai, Dodge = boleh menghindar.
BEAT = dict(Swing1=dict(Wind=.36, Lock=.37, Hit=.50, HitEnd=.60, Chain=.80, Dodge=.95, End=1.25),
            Swing2=dict(Wind=.26, Lock=.27, Hit=.40, HitEnd=.50, Chain=.70, Dodge=.90, End=1.15),
            Swing3=dict(Wind=.46, Lock=.40, Hit=.60, HitEnd=.72, Dodge=1.15, End=1.60),
            CleaveDown=dict(Lift=.25, Raised=.60, Lock=.60, Release=.70, Hit=.80, HitEnd=.88, Stuck=1.12, Dodge=1.30, End=1.70))

idle = dict(pelvis=(0, -.08, 0), hip=(0, -10, 0), waist=(-3, -6, 0), rh=(1.55, 2.6, -.8), blade=(-.12, .9, -.6), edge=(0, -.6, -.9), lh=(-1.55, 2.4, -.45),
            rf=(.65, 0, .4, 0, -20), lf=(-.55, 0, -.35, 0, 5), head=(0, 0))
P = lambda **k: {**idle, **k}
lunge = dict(rf=(.65, .1, 1.05, -38, -15), lf=(-.5, 0, -1.2, 0, 0)); back = dict(rf=(.75, 0, .95, 0, -45), lf=(-.5, 0, -.65, 0, 0))
# Pukulan 1: bacokan miring, kanan atas ke kiri bawah
wind1 = P(pelvis=(.08, -.25, .25), hip=(-2, -24, 0), waist=(2, -24, 3), rh=(1.7, 4.75, .35), blade=(.25, 1, .55), edge=(-.2, .5, -.9), lh=(-.6, 3.5, -1.6), **back)
mid1 = P(pelvis=(0, -.4, -.3), hip=(-12, 10, 0), waist=(-8, 14, -3), rh=(.6, 3.45, -2.35), blade=(-.1, .15, -1), edge=(-.75, -.65, 0), lh=(-1.75, 2.9, .4), head=(2, 0), **lunge)
hit1 = {**mid1, 'hip': (-10, 0, 0), 'waist': (-6, 2, -2), 'rh': (1.4, 4.0, -1.85), 'blade': (.55, .5, -.75), 'edge': (-.6, -.5, -.6), 'lh': (-1.7, 3.0, -.1)}
end1 = P(pelvis=(0, -.5, -.3), hip=(-16, 28, 0), waist=(-14, 26, -5), rh=(-.45, 2.65, -2.2), blade=(-1, -.2, -.25), edge=(.3, -.35, .9), lh=(-.9, 2.3, 1.3), head=(2, 0), **lunge)
# Pukulan 2: ayunan balik kiri ke kanan, duri di punggung kapak yang memimpin
wind2 = P(pelvis=(-.05, -.4, -.1), hip=(-8, 32, 0), waist=(-6, 30, 0), rh=(-.5, 3.2, -2.1), blade=(-1, .3, .15), edge=(.15, -.1, 1), lh=(-.9, 2.4, 1.3), **lunge)
mid2 = P(pelvis=(0, -.35, -.25), hip=(-8, 6, 0), waist=(-4, 2, 0), rh=(.8, 3.6, -2.3), blade=(.05, .1, -1), edge=(-1, .1, 0), lh=(-1.8, 3.0, .1), **lunge)
hit2 = {**mid2, 'hip': (-8, 18, 0), 'waist': (-4, 14, 0), 'rh': (.05, 3.45, -2.35), 'blade': (-.75, .2, -.7), 'edge': (-.7, 0, .75), 'lh': (-1.6, 2.7, .8)}
end2 = P(pelvis=(.05, -.3, -.05), hip=(-4, -18, 0), waist=(-2, -20, 3), rh=(2.05, 3.7, -.75), blade=(1, .25, -.1), edge=(-.1, 0, -1), lh=(-1.25, 3.2, -1.2), **lunge)
# Pukulan 3 (berat): seluruh badan berputar, sapuan mendatar kanan ke kiri sambil melangkah
wind3 = P(pelvis=(.12, -.6, .4), hip=(-6, -36, 0), waist=(-4, -34, 4), rh=(1.95, 3.65, 1.2), blade=(.75, .35, .75), edge=(.75, 0, -.75), lh=(-.2, 3.5, -1.6), **back)
mid3 = P(pelvis=(0, -.72, -.45), hip=(-18, 16, 0), waist=(-12, 20, -4), rh=(.75, 3.1, -2.75), blade=(.05, 0, -1), edge=(-1, -.1, 0), lh=(-1.7, 3.2, .8), head=(4, 0),
         rf=(.7, .16, 1.1, -44, -15), lf=(-.5, 0, -1.5, 0, 0))
hit3 = {**mid3, 'hip': (-16, 2, 0), 'waist': (-10, 4, -2), 'rh': (1.75, 3.3, -2.1), 'blade': (.8, .05, -.6), 'edge': (-.6, 0, -.8), 'lh': (-1.7, 3.2, .3)}
end3 = {**mid3, 'pelvis': (0, -.82, -.4), 'hip': (-18, 40, 0), 'waist': (-12, 38, -5), 'rh': (-.55, 3.05, -2.4), 'blade': (-1, -.02, .3), 'edge': (.3, -.1, 1), 'lh': (-.5, 2.4, 1.4)}
# Cleave Down: tegak meninggi pelan, tangan kiri membidik, lalu seluruh badan jatuh ke bacokan lurus
lift = P(pelvis=(.02, -.22, .1), hip=(-4, -14, 0), waist=(-4, -12, 0), rh=(1.6, 3.7, -1.0), blade=(0, 1, -.2), edge=(0, -.2, -1), lh=(-1.2, 3.0, -1.2), **back)
raised = P(pelvis=(.04, .02, .15), hip=(4, -16, 0), waist=(9, -16, 0), rh=(1.35, 5.28, -.25), blade=(-.05, 1, .3), edge=(0, .3, -1), lh=(-1.0, 4.3, -1.9), head=(4, 0),
           rf=(.7, 0, .6, 0, -40), lf=(-.5, .3, -.6, 14, 0))
coil = {**raised, 'pelvis': (.05, -.06, .28), 'hip': (6, -20, 0), 'waist': (13, -18, 0), 'rh': (1.5, 5.0, 0), 'blade': (-.05, .75, .9), 'edge': (0, .9, -.75), 'lf': (-.5, .42, -.75, 16, 0)}
over = P(pelvis=(0, -.25, -.2), hip=(-14, -4, 0), waist=(-8, -4, 0), rh=(1.25, 4.95, -1.6), blade=(0, 1, -.45), edge=(0, -.45, -1), lh=(-1.6, 3.6, -.6), rf=(.65, .1, 1.05, -38, -15), lf=(-.5, .15, -1.2, 6, 0))
chop = P(pelvis=(0, -.7, -.45), hip=(-26, 6, 0), waist=(-20, 8, 0), rh=(.75, 3.0, -2.5), blade=(-.03, -.05, -1), edge=(0, -1, .05), lh=(-1.75, 3.1, .5), head=(-2, 0),
         rf=(.7, .16, 1.1, -44, -15), lf=(-.5, 0, -1.5, 0, 0))
stuck = {**chop, 'pelvis': (0, -1.0, -.4), 'hip': (-32, 8, 0), 'waist': (-26, 10, 0), 'rh': (.7, 1.95, -3.0), 'blade': (-.03, -.12, -1), 'edge': (0, -1, .12), 'lh': (-1.75, 2.5, .3), 'head': (-10, 0)}
line = lambda t: t
def keys(b, *k): return [(0, k[0], smooth), (b['Wind'], k[1], smooth), (b['Hit'], k[2], inn(1.6)), ((b['Hit'] + b['HitEnd']) / 2, k[3], line), (b['HitEnd'], k[4], line), (b.get('Chain', b['HitEnd'] + .2), {**k[4], 'pelvis': np.add(k[4]['pelvis'], (0, -.06, .04)), 'rh': np.add(k[4]['rh'], (0, -.08, .1)), 'waist': np.multiply(k[4]['waist'], 1.06)}, out(2)), (b['End'], idle, smooth)]
SWINGS = dict(Swing1=keys(BEAT['Swing1'], idle, wind1, hit1, mid1, end1), Swing2=keys(BEAT['Swing2'], end1, wind2, hit2, mid2, end2), Swing3=keys(BEAT['Swing3'], end2, wind3, hit3, mid3, end3))
C = BEAT['CleaveDown']; CLEAVE = [(0, idle, smooth), (C['Lift'], lift, smooth), (C['Raised'], raised, out(2.2)), (C['Release'], coil, smooth), (C['Hit'] - .045, over, inn(1.4)), (C['Hit'], chop, line),
                                 (C['HitEnd'], stuck, out(1.5)), (C['Stuck'], stuck, smooth), (C['End'], idle, smooth)]

norm = lambda v: np.array(v, float) / np.linalg.norm(v)
def solve_axe(torso, hand, blade, edge, guess, near=0):   # = r15.solve_arm kanan + arah mata kapak
    blade = norm(blade); edge = np.array(edge, float); edge = norm(edge - blade * (edge @ blade)); rest = np.array([0, 0, .25, .35, 0, 0, 0])
    def chain(q):
        ua = step(torso, 'RightUpperArm', rv(q[:3])); la = step(ua, 'RightLowerArm', rv([q[3], 0, 0])); return ua, la, step(la, 'RightHand', rv(q[4:]))
    def err(q):
        _, la, h = chain(q)
        return np.concatenate([(h[1] + h[0] @ HOLD - hand) * 4, (-h[0][:, 2] - blade) * 2.5, (-h[0][:, 1] - edge) * 1.6, [min(q[3], 0) * 6, max(q[3] - 2.4, 0) * 6],
                               [min((torso[0].T @ (la[1] - torso[1]))[0] - .75, 0) * 3], (q - rest) * np.array([.1, .12, .12, .05, .22, .22, .22]), (q - guess) * .06])
    best = min((least_squares(err, g, max_nfev=200) for g in (guess, rest, rest + [1.5, 0, 0, .3, 0, 0, 0], rest + [2.6, 0, 0, .3, 0, 0, 0], rest + [1.5, 1.2, 0, .3, 0, 0, 0], rest + [1.5, -1.2, 0, .3, 0, 0, 0])), key=lambda s: s.cost + .3 * ((s.x - guess) ** 2).sum() * near)
    c = chain(best.x); return best.x, c, np.linalg.norm(c[2][1] + c[2][0] @ HOLD - hand)

def pose(v, guess=None, left=None):   # pose -> matriks dunia tiap bagian badan; dipakai juga oleh boarding_axe_sketch.py
    v = {k: np.array(q, float) for k, q in v.items()}; W = {}; rest = np.array([0, 0, .25, .35, 0, 0, 0]); miss = {}
    W['LowerTorso'] = step((np.eye(3), np.array([0, HIP_Y, 0])), 'LowerTorso', eul(*v['hip']), v['pelvis']); W['UpperTorso'] = step(W['LowerTorso'], 'UpperTorso', eul(*v['waist']))
    half = R.from_matrix(W['UpperTorso'][0].T @ eul(v['head'][0], v['head'][1], 0)).as_rotvec(); half *= min(1, np.radians(75) / (np.linalg.norm(half) + 1e-9)); W['Head'] = step(W['UpperTorso'], 'Head', rv(half))
    q, c, miss['tangan kanan'] = solve_axe(W['UpperTorso'], v['rh'], v['blade'], v['edge'], rest if guess is None else guess, guess is not None); W.update(zip(('RightUpperArm', 'RightLowerArm', 'RightHand'), c))
    l, c, miss['tangan kiri'] = solve_arm(W['UpperTorso'], 'Left', v['lh'], None, rest * [1, 1, -1, 1, 1, 1, 1] if left is None else left); pose.left = l; W.update(zip(('LeftUpperArm', 'LeftLowerArm', 'LeftHand'), c))
    for s, f in (('Right', v['rf']), ('Left', v['lf'])):
        fr = eul(f[3], f[4], 0); pole = fr @ np.array([0, 0, -1.]); pole[1] = .15
        _, c, miss['kaki ' + s] = solve_leg(W['LowerTorso'], s, f[:3] + [0, .262, 0], fr, norm(pole)); W.update(zip((s + 'UpperLeg', s + 'LowerLeg', s + 'Foot'), c))
    return W, q, miss
AXE = [(0, 0, z) for z in (.72, -.8, -1.4, -2, -2.6, -3.2, -4.02)] + [(0, y, z) for y, z in ((-.5, -3.75), (-.5, -3.35), (-1.24, -4.1), (-1.4, -3.4), (-1.25, -2.7), (1.1, -3.25), (.7, -3.55))]   # titik uji di model jadi
def axe_points(W, pts=AXE): r, p = W['RightHand']; return [p + r @ (HOLD + np.array(q)) for q in pts]

def breathe(t, v):   # Idle: napas pelan, kapak ikut naik turun sedikit
    k = np.sin(2 * np.pi * t / 2.4); v['rh'] += [0, .035 * k, 0]; v['waist'][0] += .8 * k; v['blade'] += [0, 0, .02 * k]
def strain(t, v):   # Cleave: otot bergetar saat menahan, lalu kapak bergetar sesaat setelah berhenti
    if C['Raised'] - .1 < t < C['Release']: v['rh'] += np.array([0, np.sin(t * 95), np.cos(t * 81)]) * .02
    if t > C['HitEnd']: v['rh'][1] += .07 * np.exp(-(t - C['HitEnd']) * 14) * np.sin((t - C['HitEnd']) * 70)
still = {**idle, 'pelvis': (0, 0, 0), 'hip': (0, 0, 0), 'waist': (0, -8, 0)}
half3 = P(pelvis=(0, -.4, -.2), hip=(-8, 14, 0), waist=(-6, 14, 0), rh=(.7, 2.9, -2.1), blade=(-.45, .5, -.85), edge=(-.2, -.6, -.4), lh=(-1.3, 2.4, .5), **lunge); SWINGS['Swing3'].insert(-1, (BEAT['Swing3']['Dodge'] + .05, half3, smooth))
CLIPS = dict(**{n: (k, BEAT[n], None) for n, k in SWINGS.items()}, CleaveDown=(CLEAVE, BEAT['CleaveDown'], strain), Idle=([(0, still, smooth), (2.4, still, smooth)], dict(End=2.4), breathe))
HELD = ('UpperTorso', 'RightUpperArm', 'RightLowerArm', 'RightHand')   # sendi yang digerakkan Idle; sisanya Weight 0 supaya jalan bawaan tetap tampil
PARENT = {n: p for n, (p, _, _) in J.items()}

def clip(name):
    KEYS, beat, extra = CLIPS[name]; L = KEYS[-1][0]; frames = []; g = l = None; worst = {}; hits = {}; low = 9; sole = 9
    for i in range(round(L * FPS) + 1):
        t = i / FPS; v = blend(KEYS, min(t, L)); v = {k: np.array(q, float) for k, q in v.items()}; extra and extra(t, v)
        W, g, m = pose(v, g, l); l = pose.left; h = W['RightHand'][0]; m['arah gagang'] = np.degrees(np.arccos(np.clip(-h[:, 2] @ norm(v['blade']), -1, 1)))
        for k, x in m.items(): worst[k] = max(worst.get(k, (0, 0)), (round(float(x), 2), round(t, 2)))
        for q, p in zip(AXE, axe_points(W)):
            low = min(low, p[1])
            for n, (r, c) in W.items():
                if n not in ('RightHand', 'RightLowerArm') and (np.abs(r.T @ (p - c)) < np.array(SIZE[n]) / 2 - .03).all(): hits.setdefault((n, q[1:]), []).append(round(t, 2))
        for s in ('Right', 'Left'): r, c = W[s + 'Foot']; sole = min(sole, min((c + r @ (np.array(SIZE[s + 'Foot']) / 2 * (a, -1, b)))[1] for a in (-1, 1) for b in (-1, 1)))
        W['HumanoidRootPart'] = (np.eye(3), np.array([0, HIP_Y, 0]))
        frames.append(dict(t=round(t, 4), travel=0, pelvis=[round(float(x), 4) for x in v['pelvis']], T={n: [round(float(x), 5) for x in R.from_matrix(W[p][0].T @ W[n][0]).as_quat()] for n, p in PARENT.items()},
                           W={n: [[round(float(x), 5) for x in (*W[n][0][k], W[n][1][k])] for k in range(3)] for n in PARENT}))
    smooth_flips(frames, 40)
    turn = max((np.degrees((R.from_quat(a['T'][n]).inv() * R.from_quat(b['T'][n])).magnitude()), a['t'], n) for a, b in zip(frames, frames[1:]) for n in a['T'])
    print(f'{name}: meleset (stud, detik) {worst}\n   kapak terendah {low:.2f} | telapak terendah {sole:.2f} | putaran terbesar per frame {turn[0]:.0f} derajat di {turn[1]:.2f} ({turn[2]})\n   menembus', {k: (min(x), max(x)) for k, x in hits.items()})
    return dict(fps=FPS, beats=beat, dash=0, size=SIZE, frames=frames, name=f'BoardingAxe{name}', fast=(beat.get('Wind', beat.get('Release', 9)) - .05, beat.get('HitEnd', 9) + .12))

def export(name, d):
    out = os.path.normpath(f'{HERE}/../BoardingAxe{name}'); json.dump(d, open(out + '.json', 'w')); subprocess.run([sys.executable, f'{HERE}/to_rbxmx.py', out + '.json', out + '.rbxmx'], check=True)
    if name == 'Idle':
        x = open(out + '.rbxmx').read().replace('<bool name="Loop">false', '<bool name="Loop">true'); parts = x.split('<string name="Name">')
        for i, q in enumerate(parts):
            if q.split('<')[0] in PARENT and q.split('<')[0] not in HELD: parts[i] = q.replace('<float name="Weight">1<', '<float name="Weight">0<', 1)
        open(out + '.rbxmx', 'w').write('<string name="Name">'.join(parts))

def sheet(clips):   # lembar siluet: 12 bingkai per klip, rapat di sekitar kena
    from PIL import Image, ImageDraw
    Z, K = 230, 24; im = Image.new('RGB', (12 * Z, len(clips) * Z), (38, 40, 52)); c, s = np.cos(.65), np.sin(.65); cam = np.array([[-s, 0, -c], [-c * .3, 1, s * .3], [c, .3, -s]])   # dari kanan depan
    box = lambda m, h, o=(0, 0, 0): [(m[:, :3] @ (np.array(o) + np.array(h) * v) + m[:, 3]) for v in ((a, b, e) for a in (-1, 1) for b in (-1, 1) for e in (-1, 1))]
    for row, (n, d) in enumerate(clips.items()):
        F, b = d['frames'], d['beats']; L = F[-1]['t']; T = np.linspace(0, L, 12) if 'Hit' not in b else [0, *np.linspace(.12, b['Hit'] - .1, 4), b['Hit'] - .045, b['Hit'], (b['Hit'] + b['HitEnd']) / 2, b['HitEnd'], b['HitEnd'] + .15, (b['HitEnd'] + L) / 2 + .1, L]
        for i, t in enumerate(T):
            f = F[round(t * FPS)]; D = ImageDraw.Draw(im); o = np.array([i * Z + Z * .5, row * Z + Z - 28]); q = []
            H = np.array(f['W']['RightHand']); axe = [((.12, .15, 2.37), (0, 0, -1.65), (150, 100, 60)), ((.06, .55, .32), (0, -.7, -3.5), (170, 175, 185)), ((.03, .12, .74), (0, -1.28, -3.4), (240, 245, 250)), ((.06, .45, .12), (0, .7, -3.45), (170, 175, 185))]
            for P, col in [(box(np.array(m), np.array(SIZE[k]) / 2), (110, 150, 235) if 'Right' in k else (205, 210, 225)) for k, m in f['W'].items()] + [(box(H, h, at), col) for h, at, col in axe]:
                P = np.array(P); C_ = P.mean(0)
                for j in ((0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)):
                    V = P[list(j)]; nn = V.mean(0) - C_; nn = cam @ (nn / np.linalg.norm(nn))
                    if nn[2] > 0: q.append(((cam @ V.mean(0))[2], (cam @ V.T).T, tuple(int(x * (.5 + .5 * max(0, nn @ np.array([-.4, .7, .6])))) for x in col)))
            for _, V, col in sorted(q, key=lambda x: x[0]): D.polygon([tuple(o + np.array([p[0], -p[1]]) * K) for p in V], fill=col)
            D.text((i * Z + 5, row * Z + 5), f"{n} {f['t']:.2f}", fill='yellow')
    im.save(f'{HERE}/../previews/BoardingAxe_sheet.png')

if __name__ == '__main__':
    only = [a for a in sys.argv[1:] if a != 'check']; made = {n: clip(n) for n in only or CLIPS}
    if 'check' not in sys.argv: [export(n, d) for n, d in made.items()]
    sheet(made)
